"""anime_fx_sakuga.py — Researched Sakuga Anime VFX in Warm Grainy Crayon Palette.

Production SVG visual effects module for Kit v30.0.0 (`kit_v30.0.0_sakuga_anime_fx_studio`).
Implements 5 classic Sakuga anime VFX authentically adapted into the warm grainy
Shin-chan / Indian storybook crayon palette — anchored on deep warm sepia-charcoal
ink (`#2e252c`) and glowing warm ivory (`#f7e9c6`) for high-contrast cel punch,
with zero pure black, zero pure white, zero neon RGB, and zero cold cyan.

Exported API:
  - `SAKUGA_FX_NAMES`
  - `yutapon_debris_cubes(w=1280, h=720, cx=640.0, cy=480.0, phase=0.5, count=14, scale=1.0, style="sandstone", uid=None) -> str`
  - `ukiyoe_brushwork_slash(w=1280, h=720, cx=640.0, cy=360.0, phase=0.5, element="agni_flame", angle_deg=-18.0, radius=240.0, scale=1.0, uid=None) -> str`
  - `sakuga_polarity_impact_frame(w=1280, h=720, cx=640.0, cy=360.0, phase=0.5, intensity=1.0, uid=None) -> str`
  - `kaneda_light_trails(w=1280, h=720, start_xy=(180.0, 500.0), end_xy=(1100.0, 220.0), phase=0.5, ribbons=5, style="divine_gold", uid=None) -> str`
  - `domain_mandala_expansion(w=1280, h=720, cx=640.0, cy=360.0, phase=0.5, style="vedic_gold", uid=None) -> str`
  - `render_sakuga_fx_catalog_sheet(width=1920, height=1080) -> str`
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Dict, List, Optional, Sequence, Tuple

__version__ = "30.0.0"

SAKUGA_FX_NAMES: Tuple[str, ...] = (
    "yutapon_debris_cubes",
    "ukiyoe_brushwork_slash",
    "sakuga_polarity_impact_frame",
    "kaneda_light_trails",
    "domain_mandala_expansion",
)

__all__ = [
    "__version__",
    "SAKUGA_FX_NAMES",
    "yutapon_debris_cubes",
    "ukiyoe_brushwork_slash",
    "sakuga_polarity_impact_frame",
    "kaneda_light_trails",
    "domain_mandala_expansion",
    "render_sakuga_fx_catalog_sheet",
    "ghibli_fire_cloud_dust_bloom",
    "YUTAPON_STYLES",
    "UKIYOE_ELEMENTS",
    "KANEDA_STYLES",
    "MANDALA_STYLES",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Sakuga Palette (100% strict warm-crayon gamut)
# ---------------------------------------------------------------------------

INK_SEPIA_CHARCOAL = "#2e252c"
INK_WARM_DARK = "#2a1d14"
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
INK_UMBER = "#3a2820"
GLOW_IVORY = "#f7e9c6"
PARCHMENT_WARM = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
IVORY_CORE = "#faf2dc"
SAFFRON_GOLD = "#f6d47a"
AMBER_GOLD = "#e89a38"
TEMPLE_GOLD = "#e0b44a"
DEEP_GOLD = "#9c6b1c"
CRIMSON_VERMILION = "#b83238"
DEEP_CRIMSON = "#7c2028"
SAFFRON_FLAME = "#d96b27"
WARM_OCHRE = "#c88e4b"
TERRACOTTA_SHADE = "#b85d3b"
DEEP_TERRACOTTA = "#8f3b26"
CLOUD_WARM_MID = "#e6c896"

YUTAPON_STYLES: Dict[str, Dict[str, str]] = {
    "sandstone": {
        "lit": "#ead8b6",
        "mid": "#c9b089",
        "shade": "#997b56",
        "deep": "#6e5338",
        "dust_core": "#f7e9c6",
        "dust_mid": "#e2cfa8",
        "dust_edge": "#b89c72",
        "streak": "#f4ead6",
        "spark": "#e89a38",
        "ink": "#2e252c",
    },
    "basalt": {
        "lit": "#877c8f",
        "mid": "#62576b",
        "shade": "#463c4f",
        "deep": "#312838",
        "dust_core": "#efe2c6",
        "dust_mid": "#b3a598",
        "dust_edge": "#75697a",
        "streak": "#f7e9c6",
        "spark": "#e0b44a",
        "ink": "#2e252c",
    },
    "terracotta": {
        "lit": "#e8a882",
        "mid": "#c9744f",
        "shade": "#994c32",
        "deep": "#6b3120",
        "dust_core": "#f7e9c6",
        "dust_mid": "#dfb595",
        "dust_edge": "#b06c4c",
        "streak": "#faf2dc",
        "spark": "#e89a38",
        "ink": "#2e252c",
    },
    "obsidian_plum": {
        "lit": "#735d82",
        "mid": "#523f61",
        "shade": "#3a2a47",
        "deep": "#271c33",
        "dust_core": "#f4ead6",
        "dust_mid": "#a68eb0",
        "dust_edge": "#5d486b",
        "streak": "#f7e9c6",
        "spark": "#d96b27",
        "ink": "#2e252c",
    },
    "divine_gold": {
        "lit": "#f2d68a",
        "mid": "#d9a946",
        "shade": "#a87924",
        "deep": "#755116",
        "dust_core": "#faf2dc",
        "dust_mid": "#ebd094",
        "dust_edge": "#b98a3c",
        "streak": "#f7e9c6",
        "spark": "#b83238",
        "ink": "#2e252c",
    },
}

UKIYOE_ELEMENTS: Dict[str, Dict[str, str]] = {
    "agni_flame": {
        "outer": "#9e2a26",
        "primary": "#cc4529",
        "mid": "#e89234",
        "highlight": "#f2c86b",
        "core": "#f7e9c6",
        "accent": "#d95c26",
        "spark": "#faf2dc",
        "ink": "#2e252c",
    },
    "jal_wave": {
        # Warm indigo-slate + warm parchment foam (zero cold cyan!)
        "outer": "#2c3550",
        "primary": "#3e4a6b",
        "mid": "#5a688a",
        "highlight": "#9aa4bc",
        "core": "#f7e9c6",
        "accent": "#efe2c6",
        "spark": "#f4ead6",
        "ink": "#2e252c",
    },
    "vajra_bolt": {
        "outer": "#48528a",
        "primary": "#c8962c",
        "mid": "#e0b44a",
        "highlight": "#f2d479",
        "core": "#f7e9c6",
        "accent": "#6a76a8",
        "spark": "#faf2dc",
        "ink": "#2e252c",
    },
    "vayu_gale": {
        "outer": "#365442",
        "primary": "#4e755c",
        "mid": "#759c7e",
        "highlight": "#bdd1b4",
        "core": "#f7e9c6",
        "accent": "#d9c498",
        "spark": "#f4ead6",
        "ink": "#2e252c",
    },
}

KANEDA_STYLES: Dict[str, Dict[str, str]] = {
    "divine_gold": {
        "glow": "#e89a38",
        "band_a": "#d96b27",
        "band_b": "#e0b44a",
        "band_c": "#b83238",
        "core": "#f7e9c6",
        "spark": "#faf2dc",
        "ink": "#2e252c",
    },
    "agni_crimson": {
        "glow": "#cc4529",
        "band_a": "#a32934",
        "band_b": "#d96b27",
        "band_c": "#e8a13a",
        "core": "#f7e9c6",
        "spark": "#f4ead6",
        "ink": "#2e252c",
    },
    "indra_amber": {
        "glow": "#e0b44a",
        "band_a": "#c88a28",
        "band_b": "#e8b848",
        "band_c": "#5a688a",
        "core": "#f7e9c6",
        "spark": "#faf2dc",
        "ink": "#2e252c",
    },
    "shiva_plum": {
        "glow": "#8a5c9e",
        "band_a": "#543b6e",
        "band_b": "#b86b82",
        "band_c": "#e0b44a",
        "core": "#f7e9c6",
        "spark": "#f4ead6",
        "ink": "#2e252c",
    },
}

MANDALA_STYLES: Dict[str, Dict[str, str]] = {
    "vedic_gold": {
        "dome_in": "#f7e9c6",
        "dome_mid": "#e0b44a",
        "dome_out": "#9c6b1c",
        "ring_primary": "#e0b44a",
        "ring_secondary": "#d96b27",
        "petal_fill": "#f2d68a",
        "petal_shade": "#c88a2c",
        "pillar": "#f7e9c6",
        "pillar_edge": "#e89a38",
        "ember": "#faf2dc",
        "ink": "#2e252c",
    },
    "rudra_crimson": {
        "dome_in": "#f7e9c6",
        "dome_mid": "#c94236",
        "dome_out": "#6e1f26",
        "ring_primary": "#d96b27",
        "ring_secondary": "#b83238",
        "petal_fill": "#e5896b",
        "petal_shade": "#9e2a26",
        "pillar": "#f7e9c6",
        "pillar_edge": "#d95c26",
        "ember": "#f2c86b",
        "ink": "#2e252c",
    },
    "cosmic_indigo": {
        "dome_in": "#f7e9c6",
        "dome_mid": "#5a688a",
        "dome_out": "#2a1f45",
        "ring_primary": "#e0b44a",
        "ring_secondary": "#7d8ab0",
        "petal_fill": "#9aa4bc",
        "petal_shade": "#3e4a6b",
        "pillar": "#f7e9c6",
        "pillar_edge": "#b88cc8",
        "ember": "#f4ead6",
        "ink": "#2e252c",
    },
    "soma_ivory": {
        "dome_in": "#faf2dc",
        "dome_mid": "#e8d2a6",
        "dome_out": "#9e8560",
        "ring_primary": "#f7e9c6",
        "ring_secondary": "#c8a04a",
        "petal_fill": "#f4ead6",
        "petal_shade": "#c9b089",
        "pillar": "#faf2dc",
        "pillar_edge": "#e0b44a",
        "ember": "#f7e9c6",
        "ink": "#2e252c",
    },
}

# ---------------------------------------------------------------------------
# Monotonic UID Generator & Finite-Float Guards
# ---------------------------------------------------------------------------

_SAKUGA_UID_SEQ = itertools.count(1)
_SAFE_UID_RE = re.compile(r"[^a-zA-Z0-9_-]+")


def _next_uid(uid: Optional[str], prefix: str) -> str:
    """Return a guaranteed SVG-safe unique prefix; auto-increments when uid is None."""
    if uid is None:
        return f"{prefix}_{next(_SAKUGA_UID_SEQ)}"
    raw = str(uid).strip()
    if not raw:
        return f"{prefix}_{next(_SAKUGA_UID_SEQ)}"
    cleaned = _SAFE_UID_RE.sub("_", raw).strip("_")
    if not cleaned:
        return f"{prefix}_{next(_SAKUGA_UID_SEQ)}"
    if cleaned[0].isdigit() or cleaned[0] in "-.":
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _fin(val: object, default: float = 0.0) -> float:
    """Return a finite float, falling back to `default` on NaN, inf, or invalid input."""
    try:
        f = float(val)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return float(default)
    return f if math.isfinite(f) else float(default)


def _fin_int(val: object, default: int = 0, lo: int = 0, hi: int = 10000) -> int:
    """Return a clamped finite integer."""
    f = _fin(val, float(default))
    iv = int(round(f))
    if iv < lo:
        return lo
    if iv > hi:
        return hi
    return iv


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _clamp01(v: float) -> float:
    return _clamp(_fin(v, 0.0), 0.0, 1.0)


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


def _fmt(v: float) -> str:
    """Format a finite coordinate cleanly to 2 decimal places."""
    fv = _fin(v, 0.0)
    return f"{fv:.2f}"


def _pts_str(pts: Sequence[Tuple[float, float]]) -> str:
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)


def _safe_xy(pair: object, default_x: float, default_y: float) -> Tuple[float, float]:
    try:
        seq = list(pair)  # type: ignore[arg-type]
        if len(seq) >= 2:
            return _fin(seq[0], default_x), _fin(seq[1], default_y)
    except TypeError:
        pass
    return float(default_x), float(default_y)


def _tapered_needle_pts(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    belly_u: float = 0.28,
) -> List[Tuple[float, float]]:
    """Build a dynamic 4-point tapered anime speed needle from (x0,y0) to (x1,y1)."""
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        return [(x0, y0), (x0 + 1.0, y0), (x1, y1), (x0, y0 + 1.0)]
    nx = -dy / dist
    ny = dx / dist
    bx = x0 + dx * belly_u
    by = y0 + dy * belly_u
    return [
        (x0, y0),
        (bx + nx * half_w, by + ny * half_w),
        (x1, y1),
        (bx - nx * half_w, by - ny * half_w),
    ]


def _norm_view(view: object, default: str = "3/4") -> str:
    """Normalize camera view token to one of ('front', '3/4', 'side')."""
    v = str(view).strip().lower()
    if v in ("front", "3/4", "side"):
        return v
    return default


def _boil_tick(phase: float, boil_hz: float = 12.0, cycle_s: float = 3.0) -> int:
    """Quantize phase into discrete 12 Hz on-twos hand-drawn sakuga boil ticks."""
    p = _clamp01(_fin(phase, 0.5))
    hz = _clamp(_fin(boil_hz, 12.0), 1.0, 24.0)
    return int(math.floor(p * hz * max(0.5, _fin(cycle_s, 3.0))))


def _boil_jitter(idx: int, tick: int, seed: int = 1) -> float:
    """Deterministic [-1.0, 1.0] hand-drawn boil jitter stepped cleanly on twos."""
    return (_hash01(idx * 31 + tick * 17, seed) - 0.5) * 2.0


def _annular_wedge_pts(
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    a0: float,
    a1: float,
    steps: int = 10,
) -> List[Tuple[float, float]]:
    """Build a razor-sharp hard-edged annular geometric sector polygon."""
    ri = max(1.0, _fin(r_in, 10.0))
    ro = max(ri + 1.0, _fin(r_out, 20.0))
    n = max(2, int(steps))
    outer: List[Tuple[float, float]] = []
    inner: List[Tuple[float, float]] = []
    for i in range(n + 1):
        u = i / float(n)
        a = a0 + (a1 - a0) * u
        ca, sa = math.cos(a), math.sin(a)
        outer.append((cx + ca * ro, cy + sa * ro))
        inner.append((cx + ca * ri, cy + sa * ri))
    inner.reverse()
    return outer + inner


def _build_variable_ink_arc_polygon(
    cx: float,
    cy: float,
    radius: float,
    start_rad: float,
    end_rad: float,
    max_half_w: float,
    ink_outer_bias: float = 1.32,
    ink_inner_bias: float = 0.92,
    steps: int = 44,
    wobble_amp: float = 4.5,
    wobble_freq: float = 4.2,
    boil_tick: int = 0,
    boil_amp: float = 2.2,
) -> List[Tuple[float, float]]:
    """Calligraphic variable-weight warm-sepia ink taper envelope with 12 Hz boil.

    Swells thick along the outer cutting pressure belly (u ~ 0.55..0.76) and
    whips into razor-sharp tapered ink needles at both entry tail and leading tip.
    """
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    phase_boil = (boil_tick % 12) * 0.57
    for i in range(steps + 1):
        u = i / float(steps)
        ang = start_rad + (end_rad - start_rad) * u
        # Asymmetric calligraphy pressure: needle entry -> bold outer pressure -> whip tip
        pressure = (math.sin(math.pi * (u ** 0.72)) ** 1.08)
        swell = 0.72 + 0.58 * math.sin(math.pi * _clamp01((u - 0.14) / 0.76))
        wob = wobble_amp * math.sin(u * math.tau * wobble_freq + phase_boil) * pressure
        bj = boil_amp * math.sin(u * math.tau * 7.0 + boil_tick * 1.37) * pressure
        hw_o = max_half_w * pressure * ink_outer_bias * (0.78 + 0.34 * swell)
        hw_i = max_half_w * pressure * ink_inner_bias
        r_o = radius + hw_o + wob + bj
        r_i = max(3.5, radius - hw_i + wob * 0.42 - bj * 0.35)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_pts.append((cx + ca * r_o, cy + sa * r_o))
        inner_pts.append((cx + ca * r_i, cy + sa * r_i))
    inner_pts.reverse()
    return outer_pts + inner_pts


def _build_variable_ink_ribbon_polygon(
    pts: Sequence[Tuple[float, float]],
    head_half_w: float,
    tail_half_w: float = 0.35,
    shadow_bias: float = 0.38,
    boil_tick: int = 0,
    boil_amp: float = 1.4,
) -> List[Tuple[float, float]]:
    """Variable-weight warm-sepia ink contour envelope along a Bezier ribbon with 12 Hz boil."""
    n = len(pts)
    if n < 2:
        return []
    left_side: List[Tuple[float, float]] = []
    right_side: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        seg_l = math.hypot(dx, dy)
        nx, ny = (0.0, -1.0) if seg_l < 1e-6 else (-dy / seg_l, dx / seg_l)
        # Tapered calligraphic ink weight: razor tail -> bold shadow belly -> sharp leading bevel
        belly = math.sin(math.pi * (u ** 0.80))
        base_w = tail_half_w + (head_half_w - tail_half_w) * (u ** 0.88)
        if u > 0.90:
            base_w *= 1.0 - 0.36 * ((u - 0.90) / 0.10)
        bj = boil_amp * math.sin(u * math.tau * 5.0 + boil_tick * 1.61) * belly
        w_top = max(0.25, base_w * (0.86 + 0.18 * belly) + bj * 0.45)
        w_bot = max(0.30, base_w * (1.0 + shadow_bias * (0.45 + 0.55 * belly)) - bj * 0.45)
        left_side.append((x + nx * w_top, y + ny * w_top))
        right_side.append((x - nx * w_bot, y - ny * w_bot))
    right_side.reverse()
    return left_side + right_side


def _splatter_mote_svg(
    cx: float,
    cy: float,
    r: float,
    ang_deg: float,
    fill: str,
    ink: str,
    opacity: float = 0.90,
    stretch: float = 2.1,
) -> str:
    """Painterly teardrop ink-splatter or glowing ember mote."""
    rx = max(1.2, r * stretch)
    ry = max(0.9, r * 0.72)
    d = (
        f"M {_fmt(rx)},0 "
        f"Q {_fmt(rx * 0.25)},{_fmt(-ry)} {_fmt(-rx * 0.65)},0 "
        f"Q {_fmt(rx * 0.25)},{_fmt(ry)} {_fmt(rx)},0 Z"
    )
    return (
        f'<path d="{d}" transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(ang_deg)})" '
        f'fill="{fill}" stroke="{ink}" stroke-width="{_fmt(max(0.7, r * 0.30))}" '
        f'stroke-linejoin="round" opacity="{_fmt(_clamp01(opacity))}"/>'
    )


def _spark_star4_pts(
    cx: float, cy: float, r_out: float, r_in: float, rot_deg: float = 0.0
) -> List[Tuple[float, float]]:
    """Crisp 4-point anime flash/mantra sparkle polygon."""
    pts: List[Tuple[float, float]] = []
    for i in range(8):
        ang = math.radians(rot_deg + i * 45.0)
        rr = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    return pts


def _concave_star_path_d(
    cx: float,
    cy: float,
    radii: Sequence[float],
    waist_r: float,
    rot_deg: float = 0.0,
) -> str:
    """Build a razor-sharp Studio Trigger / Gainax concave-waisted star SVG path."""
    n = len(radii)
    if n < 3:
        return ""
    step = math.tau / float(n)
    rot_rad = math.radians(rot_deg)
    cmds: List[str] = []
    for i in range(n):
        a0 = rot_rad + i * step
        a_mid = rot_rad + (i + 0.5) * step
        a1 = rot_rad + (i + 1) * step
        r0 = max(1.0, radii[i])
        r1 = max(1.0, radii[(i + 1) % n])
        x0 = cx + math.cos(a0) * r0
        y0 = cy + math.sin(a0) * r0
        wx = cx + math.cos(a_mid) * max(0.5, waist_r)
        wy = cy + math.sin(a_mid) * max(0.5, waist_r)
        x1 = cx + math.cos(a1) * r1
        y1 = cy + math.sin(a1) * r1
        if i == 0:
            cmds.append(f"M {_fmt(x0)},{_fmt(y0)}")
        cmds.append(f"Q {_fmt(wx)},{_fmt(wy)} {_fmt(x1)},{_fmt(y1)}")
    cmds.append("Z")
    return " ".join(cmds)


def _trigger_star_glint_svg(
    cx: float,
    cy: float,
    r_major: float,
    rot_deg: float = 0.0,
    points: int = 8,
    sc: float = 1.0,
    opacity: float = 1.0,
    ink: str = INK_WARM_DARK,
    spike_col: str = SAFFRON_GOLD,
    core_col: str = IVORY_CORE,
    with_ring: bool = True,
) -> str:
    """Studio Trigger / Gainax 4-point or 8-point sakuga peak-impact star-glint.

    Uses warm-ivory core (#faf2dc), saffron-gold spikes (#f6d47a), and crisp
    warm-ink outer edges (#2a1d14) with zero pure black or pure white.
    """
    r_m = max(4.0, _fin(r_major, 36.0))
    scf = _clamp(_fin(sc, 1.0), 0.2, 5.0)
    op = _clamp01(opacity)
    n_pts = 8 if points >= 8 else 4
    out: List[str] = [f'<g opacity="{_fmt(op)}">']

    # Optional crisp Trigger shock-halo ring + micro-axis needles
    if with_ring:
        ring_r = r_m * 0.42
        out.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(ring_r)}" '
            f'fill="none" stroke="{ink}" stroke-width="{_fmt(2.2 * scf)}" '
            f'stroke-dasharray="{_fmt(ring_r * 0.9)} {_fmt(ring_r * 0.35)}" opacity="0.72"/>'
        )
        out.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(ring_r * 0.94)}" '
            f'fill="none" stroke="{spike_col}" stroke-width="{_fmt(1.3 * scf)}" '
            f'stroke-dasharray="{_fmt(ring_r * 0.85)} {_fmt(ring_r * 0.40)}" opacity="0.86"/>'
        )

    # Outer saffron-gold concave star with crisp warm-ink (#2a1d14) outer edge
    if n_pts == 8:
        outer_radii = [
            r_m * 1.28, r_m * 0.52,
            r_m * 1.04, r_m * 0.48,
            r_m * 1.28, r_m * 0.52,
            r_m * 1.04, r_m * 0.48,
        ]
        waist_out = r_m * 0.085
    else:
        outer_radii = [r_m * 1.18, r_m * 0.92, r_m * 1.18, r_m * 0.92]
        waist_out = r_m * 0.095

    d_out = _concave_star_path_d(cx, cy, outer_radii, waist_out, rot_deg=rot_deg)
    out.append(
        f'<path d="{d_out}" fill="{spike_col}" stroke="{ink}" '
        f'stroke-width="{_fmt(max(1.1, 1.9 * scf))}" stroke-linejoin="round"/>'
    )

    # Secondary 4-point warm-ivory (#faf2dc) razor-sharp inner flash
    inner_radii = [r_m * 0.92, r_m * 0.72, r_m * 0.92, r_m * 0.72]
    d_in = _concave_star_path_d(cx, cy, inner_radii, r_m * 0.075, rot_deg=rot_deg)
    out.append(
        f'<path d="{d_in}" fill="{core_col}" stroke="{spike_col}" '
        f'stroke-width="{_fmt(max(0.7, 0.9 * scf))}" stroke-linejoin="round"/>'
    )

    # Blazing warm-ivory core eye
    out.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(max(1.8, r_m * 0.11))}" '
        f'fill="{core_col}"/>'
    )

    # Crisp diagonal Trigger micro-glints for 8-point hero impacts
    if n_pts == 8 and r_m >= 22.0:
        for gi in range(4):
            ga = math.radians(rot_deg + 45.0 + gi * 90.0)
            gr = r_m * (0.74 + 0.14 * (gi % 2))
            gx = cx + math.cos(ga) * gr
            gy = cy + math.sin(ga) * gr
            mr = max(3.5, r_m * 0.16)
            md = _concave_star_path_d(gx, gy, [mr, mr * 0.72, mr, mr * 0.72], mr * 0.18, rot_deg=rot_deg + 45.0)
            out.append(
                f'<path d="{md}" fill="{core_col}" stroke="{ink}" '
                f'stroke-width="{_fmt(max(0.8, 1.0 * scf))}" opacity="0.90"/>'
            )

    out.append("</g>")
    return "".join(out)


def _trigger_smear_crescent_svg(
    cx: float,
    cy: float,
    radius: float,
    start_rad: float,
    end_rad: float,
    max_hw: float,
    sc: float = 1.0,
    core_col: str = IVORY_CORE,
    mid_col: str = SAFFRON_GOLD,
    ink: str = INK_WARM_DARK,
    opacity: float = 0.92,
) -> str:
    """Razor-tapered Studio Trigger sakuga smear crescent with warm-ink edge."""
    steps = 28
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    core_out: List[Tuple[float, float]] = []
    core_in: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / float(steps)
        ang = start_rad + (end_rad - start_rad) * u
        # Asymmetric whip profile: razor start, sharp belly near leading 68%, needle tip
        prof = (math.sin(math.pi * (u ** 0.72)) ** 1.35)
        hw = max_hw * prof
        r_o = radius + hw
        r_i = max(3.0, radius - hw * 0.45)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_pts.append((cx + ca * r_o, cy + sa * r_o))
        inner_pts.append((cx + ca * r_i, cy + sa * r_i))
        core_out.append((cx + ca * (radius + hw * 0.76), cy + sa * (radius + hw * 0.76)))
        core_in.append((cx + ca * max(3.0, radius + hw * 0.08), cy + sa * max(3.0, radius + hw * 0.08)))
    inner_pts.reverse()
    core_in.reverse()
    scf = _clamp(_fin(sc, 1.0), 0.2, 5.0)
    return (
        f'<g opacity="{_fmt(_clamp01(opacity))}">'
        f'<polygon points="{_pts_str(outer_pts + inner_pts)}" fill="{mid_col}" '
        f'stroke="{ink}" stroke-width="{_fmt(max(1.2, 1.9 * scf))}" stroke-linejoin="round"/>'
        f'<polygon points="{_pts_str(core_out + core_in)}" fill="{core_col}" opacity="0.96"/>'
        f'</g>'
    )


def _scalloped_cloud_puff_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    lobes: int = 7,
    seed: int = 1,
    fill_base: str = GLOW_IVORY,
    fill_mid: str = CLOUD_WARM_MID,
    fill_ochre: str = WARM_OCHRE,
    fill_terra: str = TERRACOTTA_SHADE,
    ink: str = INK_WARM_DARK,
    sc: float = 1.0,
    opacity: float = 0.96,
) -> str:
    """Hand-drawn Ghibli / Shin-chan organic scalloped cloud puff with internal ochre/terracotta shadow crescents."""
    n = max(5, min(12, int(lobes)))
    rxf = max(8.0, _fin(rx, 42.0))
    ryf = max(6.0, _fin(ry, 32.0))
    scf = _clamp(_fin(sc, 1.0), 0.2, 5.0)

    def _scallop_path(ox: float, oy: float, sx_r: float, sy_r: float, bulge: float, s_off: int) -> str:
        pts_v: List[Tuple[float, float]] = []
        for i in range(n):
            a = (i / float(n)) * math.tau + (_hash01(i + s_off, seed * 7 + 3) - 0.5) * 0.20
            rad_j = 0.86 + 0.26 * _hash01(i + s_off, seed * 11 + 5)
            pts_v.append((ox + math.cos(a) * sx_r * rad_j, oy + math.sin(a) * sy_r * rad_j))
        cmds: List[str] = [f"M {_fmt(pts_v[0][0])},{_fmt(pts_v[0][1])}"]
        for i in range(n):
            p0 = pts_v[i]
            p1 = pts_v[(i + 1) % n]
            mx = (p0[0] + p1[0]) * 0.5
            my = (p0[1] + p1[1]) * 0.5
            dx = mx - ox
            dy = my - oy
            dl = math.hypot(dx, dy)
            if dl < 1e-4:
                dx, dy, dl = 1.0, 0.0, 1.0
            out_scale = bulge * (0.85 + 0.35 * _hash01(i, seed * 17 + 9))
            ctrl_x = mx + (dx / dl) * (min(sx_r, sy_r) * out_scale)
            ctrl_y = my + (dy / dl) * (min(sx_r, sy_r) * out_scale)
            cmds.append(f"Q {_fmt(ctrl_x)},{_fmt(ctrl_y)} {_fmt(p1[0])},{_fmt(p1[1])}")
        cmds.append("Z")
        return " ".join(cmds)

    d_outer = _scallop_path(cx, cy, rxf, ryf, 0.44, 0)
    # Internal warm-ochre shadow crescent shifted down-right (away from upper-left warm key light)
    sh_cx = cx + rxf * 0.14
    sh_cy = cy + ryf * 0.18
    sh_path = (
        f"M {_fmt(cx - rxf * 0.68)},{_fmt(cy + ryf * 0.14)} "
        f"Q {_fmt(cx - rxf * 0.18)},{_fmt(cy + ryf * 0.62)} {_fmt(cx + rxf * 0.52)},{_fmt(cy + ryf * 0.42)} "
        f"Q {_fmt(cx + rxf * 0.86)},{_fmt(cy + ryf * 0.12)} {_fmt(cx + rxf * 0.64)},{_fmt(cy - ryf * 0.34)} "
        f"Q {_fmt(cx + rxf * 0.36)},{_fmt(cy + ryf * 0.24)} {_fmt(cx - rxf * 0.16)},{_fmt(cy + ryf * 0.28)} "
        f"Q {_fmt(cx - rxf * 0.48)},{_fmt(cy + ryf * 0.26)} {_fmt(cx - rxf * 0.68)},{_fmt(cy + ryf * 0.14)} Z"
    )
    # Deeper terracotta rim shadow crescent tucked along bottom-right belly
    tr_path = (
        f"M {_fmt(cx - rxf * 0.44)},{_fmt(cy + ryf * 0.44)} "
        f"Q {_fmt(cx + rxf * 0.12)},{_fmt(cy + ryf * 0.80)} {_fmt(cx + rxf * 0.66)},{_fmt(cy + ryf * 0.38)} "
        f"Q {_fmt(cx + rxf * 0.32)},{_fmt(cy + ryf * 0.52)} {_fmt(cx - rxf * 0.08)},{_fmt(cy + ryf * 0.50)} "
        f"Q {_fmt(cx - rxf * 0.30)},{_fmt(cy + ryf * 0.48)} {_fmt(cx - rxf * 0.44)},{_fmt(cy + ryf * 0.44)} Z"
    )
    # Upper-left sunlit warm-ivory crown highlight billow
    hi_path = (
        f"M {_fmt(cx - rxf * 0.64)},{_fmt(cy - ryf * 0.08)} "
        f"Q {_fmt(cx - rxf * 0.52)},{_fmt(cy - ryf * 0.72)} {_fmt(cx + rxf * 0.08)},{_fmt(cy - ryf * 0.64)} "
        f"Q {_fmt(cx - rxf * 0.22)},{_fmt(cy - ryf * 0.34)} {_fmt(cx - rxf * 0.44)},{_fmt(cy - ryf * 0.06)} Z"
    )
    # Hand-drawn internal billow curl lines (Ghibli cloud fold strokes)
    fold_a = (
        f"M {_fmt(cx - rxf * 0.36)},{_fmt(cy - ryf * 0.06)} "
        f"Q {_fmt(cx - rxf * 0.08)},{_fmt(cy - ryf * 0.28)} {_fmt(cx + rxf * 0.22)},{_fmt(cy - ryf * 0.04)}"
    )
    fold_b = (
        f"M {_fmt(sh_cx - rxf * 0.24)},{_fmt(sh_cy + ryf * 0.06)} "
        f"Q {_fmt(sh_cx + rxf * 0.08)},{_fmt(sh_cy + ryf * 0.24)} {_fmt(sh_cx + rxf * 0.34)},{_fmt(sh_cy - ryf * 0.02)}"
    )

    return (
        f'<g opacity="{_fmt(_clamp01(opacity))}">'
        f'<path d="{d_outer}" fill="{fill_base}" stroke="{ink}" '
        f'stroke-width="{_fmt(max(1.3, 2.1 * scf))}" stroke-linejoin="round"/>'
        f'<path d="{sh_path}" fill="{fill_ochre}" opacity="0.78"/>'
        f'<path d="{tr_path}" fill="{fill_terra}" opacity="0.68"/>'
        f'<path d="{hi_path}" fill="{IVORY_CORE}" opacity="0.88"/>'
        f'<path d="{fold_a}" fill="none" stroke="{ink}" stroke-width="{_fmt(max(0.9, 1.35 * scf))}" '
        f'stroke-linecap="round" opacity="0.48"/>'
        f'<path d="{fold_b}" fill="none" stroke="{fill_mid}" stroke-width="{_fmt(max(1.0, 1.5 * scf))}" '
        f'stroke-linecap="round" opacity="0.65"/>'
        f'</g>'
    )


def _ghibli_billowing_bloom_svg(
    cx: float,
    cy: float,
    radius: float,
    phase: float,
    sc: float,
    pal: Dict[str, str],
    view: str = "3/4",
    seed: int = 1,
    include_fire_core: bool = True,
    fade: float = 1.0,
) -> str:
    """Layered Ghibli / Shin-chan hand-drawn billowing fire, cloud & dust bloom across front/3/4/side views."""
    v = str(view).strip().lower()
    if v not in ("front", "3/4", "side"):
        v = "3/4"
    p = _clamp01(phase)
    burst = _ease_out_cubic(p)
    scf = _clamp(_fin(sc, 1.0), 0.2, 5.0)
    rad = max(24.0, _fin(radius, 180.0)) * (0.58 + 0.55 * burst)
    ink = INK_WARM_DARK
    parts: List[str] = [f'<g data-bloom-view="{v}" opacity="{_fmt(_clamp01(fade))}">']

    # Determine puff anchor layout by view
    puffs_back: List[Tuple[float, float, float, float, int]] = []
    puffs_front: List[Tuple[float, float, float, float, int]] = []

    if v == "front":
        # Symmetrical radial billowing crown & ground-hugging dust ring
        for i in range(7):
            ang = -math.pi * (0.06 + 0.88 * (i / 6.0))
            dist = rad * (0.52 + 0.28 * _hash01(i, seed * 29 + 1))
            px = cx + math.cos(ang) * dist * 1.18
            py = cy + math.sin(ang) * dist * 0.72 - 10.0 * scf * burst
            rx = rad * (0.28 + 0.14 * _hash01(i, seed * 31 + 2))
            ry = rx * (0.76 + 0.16 * _hash01(i, seed * 37 + 3))
            puffs_back.append((px, py, rx, ry, 7 + (i % 3)))
        for i in range(4):
            t_x = (i / 3.0) - 0.5
            px = cx + t_x * rad * 1.35
            py = cy - (18.0 + 34.0 * (1.0 - abs(t_x) * 1.3)) * scf * burst
            rx = rad * (0.26 + 0.10 * (1.0 - abs(t_x)))
            ry = rx * 0.78
            puffs_front.append((px, py, rx, ry, 6 + (i % 2)))
    elif v == "side":
        # Directional horizontal billowing jet/wake with trailing plumes
        for i in range(7):
            u_s = i / 6.0
            px = cx - rad * 0.65 + u_s * rad * 1.75
            py = cy - (16.0 + 88.0 * (u_s ** 0.85) + 22.0 * _hash01(i, seed * 41 + 1)) * scf * burst
            rx = rad * (0.24 + 0.18 * (1.0 - 0.45 * u_s))
            ry = rx * (0.72 + 0.20 * _hash01(i, seed * 43 + 2))
            puffs_back.append((px, py, rx, ry, 7 + (i % 2)))
        for i in range(4):
            u_s = i / 3.0
            px = cx - rad * 0.35 + u_s * rad * 1.10
            py = cy - (8.0 + 46.0 * u_s) * scf * burst
            rx = rad * (0.24 + 0.08 * _hash01(i, seed * 47 + 3))
            ry = rx * 0.74
            puffs_front.append((px, py, rx, ry, 6 + (i % 3)))
    else:
        # 3/4 isometric billowing dome with layered depth
        for i in range(7):
            t_x = (i / 6.0) - 0.5
            px = cx + t_x * rad * 1.65 + (_hash01(i, seed * 53 + 1) - 0.5) * 26.0 * scf
            py = cy - (24.0 + 78.0 * (1.0 - abs(t_x) * 1.15) * burst + 26.0 * _hash01(i, seed * 59 + 2)) * scf
            rx = rad * (0.26 + 0.14 * (1.0 - abs(t_x) * 0.6))
            ry = rx * (0.78 + 0.16 * _hash01(i, seed * 61 + 3))
            puffs_back.append((px, py, rx, ry, 7 + (i % 3)))
        for i in range(4):
            t_x = (i / 3.0) - 0.5
            px = cx + t_x * rad * 1.25
            py = cy - (10.0 + 32.0 * (1.0 - abs(t_x) * 1.2) * burst) * scf
            rx = rad * (0.23 + 0.10 * (1.0 - abs(t_x)))
            ry = rx * 0.72
            puffs_front.append((px, py, rx, ry, 6 + (i % 2)))

    # 1. Back billowing dust/cloud puffs (warmer ochre/parchment shadow depth)
    for idx, (px, py, rx, ry, lobes) in enumerate(puffs_back):
        parts.append(
            _scalloped_cloud_puff_svg(
                px, py, rx, ry, lobes=lobes, seed=seed * 13 + idx,
                fill_base=pal.get("dust_mid", CLOUD_WARM_MID),
                fill_mid=pal.get("dust_core", GLOW_IVORY),
                fill_ochre=WARM_OCHRE,
                fill_terra=TERRACOTTA_SHADE,
                ink=ink, sc=scf, opacity=0.90,
            )
        )

    # 2. Inner Ghibli billowing fire/ember core puffs (saffron-gold -> flame -> terracotta)
    if include_fire_core:
        n_fire = 3
        for fi in range(n_fire):
            ft = (fi - 1.0) * 0.42
            fx = cx + ft * rad * (0.75 if v != "side" else 0.95)
            fy = cy - (38.0 + 54.0 * (1.0 - abs(ft)) * burst) * scf
            frx = rad * (0.28 - 0.04 * abs(ft))
            fry = frx * (0.98 + 0.16 * (1.0 - abs(ft)))
            parts.append(
                _scalloped_cloud_puff_svg(
                    fx, fy, frx, fry, lobes=8, seed=seed * 23 + fi + 5,
                    fill_base=SAFFRON_GOLD,
                    fill_mid=IVORY_CORE,
                    fill_ochre=SAFFRON_FLAME,
                    fill_terra=DEEP_TERRACOTTA,
                    ink=ink, sc=scf * 0.95, opacity=0.92,
                )
            )

    # 3. Foreground sunlit scalloped cloud/dust puffs
    for idx, (px, py, rx, ry, lobes) in enumerate(puffs_front):
        parts.append(
            _scalloped_cloud_puff_svg(
                px, py, rx, ry, lobes=lobes, seed=seed * 19 + idx + 20,
                fill_base=pal.get("dust_core", GLOW_IVORY),
                fill_mid=CLOUD_WARM_MID,
                fill_ochre=WARM_OCHRE,
                fill_terra=TERRACOTTA_SHADE,
                ink=ink, sc=scf, opacity=0.94,
            )
        )

    # 4. Rising hand-drawn ash sparks & glowing warm embers drifting upward
    for ai in range(18):
        u_a = _hash01(ai, seed * 71 + 7)
        spread_x = (u_a - 0.5) * rad * (2.1 if v != "side" else 2.3)
        if v == "side":
            spread_x += rad * 0.35 * p
        rise_y = (32.0 + 185.0 * _hash01(ai, seed * 73 + 11) * (0.35 + 0.85 * p)) * scf
        drift_x = math.sin(p * math.tau + ai * 1.3) * 14.0 * scf
        ax = cx + spread_x + drift_x
        ay = cy - rise_y
        ar = (2.4 + 3.8 * _hash01(ai, seed * 79 + 13)) * scf
        if ai % 3 == 0:
            # Tiny warm-ivory / saffron ember spark
            col_a = IVORY_CORE if ai % 6 == 0 else SAFFRON_GOLD
            parts.append(
                _splatter_mote_svg(ax, ay, ar, -90.0 + (u_a - 0.5) * 42.0,
                                   fill=col_a, ink=ink, opacity=0.92, stretch=1.9)
            )
        else:
            # Curving terracotta/warm-ink rising ash fleck
            col_a = TERRACOTTA_SHADE if ai % 2 == 0 else WARM_OCHRE
            ang_a = -82.0 + (u_a - 0.5) * 55.0 + p * 25.0
            parts.append(
                f'<ellipse cx="{_fmt(ax)}" cy="{_fmt(ay)}" rx="{_fmt(ar * 1.45)}" ry="{_fmt(ar * 0.58)}" '
                f'transform="rotate({_fmt(ang_a)},{_fmt(ax)},{_fmt(ay)})" '
                f'fill="{col_a}" stroke="{ink}" stroke-width="{_fmt(0.8 * scf)}" opacity="0.82"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def ghibli_fire_cloud_dust_bloom(
    w: int = 1280,
    h: int = 720,
    cx: float = 640.0,
    cy: float = 480.0,
    phase: float = 0.5,
    scale: float = 1.0,
    view: str = "3/4",
    style: str = "terracotta",
    include_fire_core: bool = True,
    uid: Optional[str] = None,
) -> str:
    """Standalone Ghibli/Shin-chan hand-drawn billowing fire, cloud & dust bloom."""
    u = _next_uid(uid, "ghibli_bloom")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    cxf = _fin(cx, wf * 0.5)
    cyf = _fin(cy, hf * 0.66)
    p = _clamp01(_fin(phase, 0.5))
    sc = _clamp(_fin(scale, 1.0), 0.1, 6.0)
    pal = YUTAPON_STYLES.get(str(style).lower(), YUTAPON_STYLES["terracotta"])
    fade = 1.0 if p < 0.80 else _clamp01((1.0 - p) / 0.20)
    bloom_svg = _ghibli_billowing_bloom_svg(
        cxf, cyf, 195.0 * sc, p, sc, pal, view=view, seed=11,
        include_fire_core=include_fire_core, fade=1.0,
    )
    return (
        f'<g id="{u}_root" data-sakuga-fx="ghibli_fire_cloud_dust_bloom" opacity="{_fmt(fade)}">'
        f'<defs><clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath></defs>'
        f'<g clip-path="url(#{u}_clip)">{bloom_svg}</g></g>'
    )


# ---------------------------------------------------------------------------
# 3D Isometric Cube Projection Helper (for Yutapon Debris Cubes)
# ---------------------------------------------------------------------------

_CUBE_VERTS: Tuple[Tuple[float, float, float], ...] = (
    (-1.0, -1.0, -1.0),
    (1.0, -1.0, -1.0),
    (1.0, 1.0, -1.0),
    (-1.0, 1.0, -1.0),
    (-1.0, -1.0, 1.0),
    (1.0, -1.0, 1.0),
    (1.0, 1.0, 1.0),
    (-1.0, 1.0, 1.0),
)

# 6 faces with outward CCW vertex winding in right-handed (+x right, +y down, +z viewer)
_CUBE_FACES: Tuple[Tuple[int, int, int, int], ...] = (
    (4, 5, 6, 7),  # front (+z)
    (1, 0, 3, 2),  # back (-z)
    (0, 1, 5, 4),  # top (-y)
    (3, 2, 6, 7),  # bottom (+y) -> reversed below to keep outward normal
    (1, 2, 6, 5),  # right (+x)
    (0, 4, 7, 3),  # left (-x)
)

_CUBE_NORMALS: Tuple[Tuple[float, float, float], ...] = (
    (0.0, 0.0, 1.0),
    (0.0, 0.0, -1.0),
    (0.0, -1.0, 0.0),
    (0.0, 1.0, 0.0),
    (1.0, 0.0, 0.0),
    (-1.0, 0.0, 0.0),
)


def _rot3d(
    x: float, y: float, z: float, rx: float, ry: float, rz: float
) -> Tuple[float, float, float]:
    # Rotate around X
    cx, sx = math.cos(rx), math.sin(rx)
    y1 = y * cx - z * sx
    z1 = y * sx + z * cx
    # Rotate around Y
    cy, sy = math.cos(ry), math.sin(ry)
    x2 = x * cy + z1 * sy
    z2 = -x * sy + z1 * cy
    # Rotate around Z
    cz, sz = math.cos(rz), math.sin(rz)
    x3 = x2 * cz - y1 * sz
    y3 = x2 * sz + y1 * cz
    return x3, y3, z2


# ---------------------------------------------------------------------------
# 1. YUTAPON DEBRIS CUBES
# ---------------------------------------------------------------------------

def yutapon_debris_cubes(
    w: int = 1280,
    h: int = 720,
    cx: float = 640.0,
    cy: float = 480.0,
    phase: float = 0.5,
    count: int = 14,
    scale: float = 1.0,
    style: str = "sandstone",
    uid: Optional[str] = None,
    view: str = "3/4",
) -> str:
    """Yutaka Nakamura-inspired 2.5D isometric tumbling debris cubes blasting outward (v64 upgraded).

    Features 3-tier Nakamura scale hierarchy (distant background chips, midground
    tumbling blocks, foreground hero slabs), crisp 2-step cel-shaded ground drop
    shadows & self-shadow bevel planes, sunlit ivory rim edges, hand-drawn
    sepia-charcoal ink contours, kinetic motion streaks, and Ghibli dust blooms.
    """
    u = _next_uid(uid, "yutapon")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    cxf = _fin(cx, wf * 0.5)
    cyf = _fin(cy, hf * 0.66)
    p = _clamp01(_fin(phase, 0.5))
    n_cubes = _fin_int(count, 14, 0, 80)
    sc = _clamp(_fin(scale, 1.0), 0.1, 6.0)
    v = _norm_view(view, "3/4")
    pal = YUTAPON_STYLES.get(str(style).lower(), YUTAPON_STYLES["sandstone"])

    burst = _ease_out_cubic(p)
    fade = 1.0 if p < 0.78 else _clamp01((1.0 - p) / 0.22)
    dust_alpha = _clamp(0.88 * (1.0 - 0.52 * p), 0.18, 0.90)

    parts: List[str] = [
        f'<g id="{u}_root" data-sakuga-fx="yutapon_debris_cubes" data-view="{v}" opacity="{_fmt(fade)}">',
        "<defs>",
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath>',
        f'<radialGradient id="{u}_dust_grad" cx="46%" cy="40%" r="58%">',
        f'<stop offset="0%" stop-color="{pal["dust_core"]}" stop-opacity="0.92"/>',
        f'<stop offset="55%" stop-color="{pal["dust_mid"]}" stop-opacity="0.72"/>',
        f'<stop offset="100%" stop-color="{pal["dust_edge"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        f'<radialGradient id="{u}_crater_grad" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{pal["ink"]}" stop-opacity="0.72"/>',
        f'<stop offset="58%" stop-color="{pal["deep"]}" stop-opacity="0.45"/>',
        f'<stop offset="100%" stop-color="{pal["shade"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_clip)">',
    ]

    # Ground shock crater & jagged fracture cracks
    crater_rx = (95.0 + 180.0 * burst) * sc * (1.12 if v == "side" else 1.0)
    crater_ry = crater_rx * (0.24 if v == "side" else 0.28)
    parts.append(
        f'<ellipse cx="{_fmt(cxf)}" cy="{_fmt(cyf)}" rx="{_fmt(crater_rx)}" '
        f'ry="{_fmt(crater_ry)}" fill="url(#{u}_crater_grad)"/>'
    )
    # Crisp cel-shaded inner crater shadow ring
    parts.append(
        f'<ellipse cx="{_fmt(cxf + 6.0 * sc)}" cy="{_fmt(cyf + 3.0 * sc)}" '
        f'rx="{_fmt(crater_rx * 0.62)}" ry="{_fmt(crater_ry * 0.60)}" '
        f'fill="{pal["deep"]}" opacity="{_fmt(0.46 * fade)}"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(cxf)}" cy="{_fmt(cyf)}" rx="{_fmt(crater_rx * 0.90)}" '
        f'ry="{_fmt(crater_ry * 0.86)}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-dasharray="14 8 5 9" '
        f'stroke-linecap="round" opacity="{_fmt(0.72 * fade)}"/>'
    )

    for ci in range(8):
        ang = (ci / 8.0) * math.tau + (_hash01(ci, 11) - 0.5) * 0.35
        r_len = (78.0 + 140.0 * _hash01(ci, 19)) * burst * sc
        mid_r = r_len * 0.52
        jitter = (_hash01(ci, 23) - 0.5) * 0.24
        x1 = cxf + math.cos(ang + jitter) * mid_r
        y1 = cyf + math.sin(ang + jitter) * mid_r * 0.34
        x2 = cxf + math.cos(ang) * r_len
        y2 = cyf + math.sin(ang) * r_len * 0.34
        parts.append(
            f'<polyline points="{_fmt(cxf)},{_fmt(cyf)} {_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt((2.6 - 0.9 * _hash01(ci, 29)) * sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.80"/>'
        )

    # Pre-compute 3-tier scale hierarchy descriptors sorted strictly back-to-front:
    # tier 0 = distant small chips (~35%), tier 1 = midground blocks (~40%), tier 2 = foreground hero slabs (~25%)
    cube_specs: List[Tuple[int, float, int, float, float, float, float, float, float, float, float, float, float, float, float]] = []
    for i in range(n_cubes):
        rank_u = (i + 0.5) / float(max(1, n_cubes))
        if rank_u < 0.36:
            tier = 0
            depth = 0.08 + 0.24 * _hash01(i, 7)
            tier_sz_mult = 0.44 + 0.18 * _hash01(i, 113)
            vy_mult = 1.24
            spread_mult = 1.22
        elif rank_u < 0.74:
            tier = 1
            depth = 0.38 + 0.32 * _hash01(i, 7)
            tier_sz_mult = 0.86 + 0.30 * _hash01(i, 113)
            vy_mult = 1.00
            spread_mult = 1.00
        else:
            tier = 2
            depth = 0.74 + 0.26 * _hash01(i, 7)
            tier_sz_mult = 1.42 + 0.48 * _hash01(i, 113)
            vy_mult = 0.82
            spread_mult = 1.12 if v == "front" else 0.96

        spread = (_hash01(i, 101) - 0.5) * 2.0
        if v == "side":
            spread = -0.25 + 1.25 * _hash01(i, 101)
        vx = spread * (140.0 + 235.0 * _hash01(i, 103)) * spread_mult * sc
        vy = (165.0 + 265.0 * _hash01(i, 107)) * vy_mult * sc
        grav = (210.0 + 145.0 * _hash01(i, 109)) * sc

        px = cxf + vx * (0.18 + 0.96 * burst)
        # Foreground hero slabs sit slightly lower on screen for camera depth
        ground_y = cyf + (depth - 0.42) * (54.0 if v == "front" else 42.0) * sc
        py = ground_y - vy * p + 0.5 * grav * (p * p)
        if py > ground_y + 12.0 * sc:
            py = ground_y + 12.0 * sc

        p_prev = max(0.0, p - 0.13)
        burst_prev = _ease_out_cubic(p_prev)
        px0 = cxf + vx * (0.18 + 0.96 * burst_prev)
        py0 = ground_y - vy * p_prev + 0.5 * grav * (p_prev * p_prev)

        base_sz = (24.0 * tier_sz_mult) * sc
        sx_r = base_sz * (0.82 + 0.54 * _hash01(i, 127))
        sy_r = base_sz * (0.66 + 0.48 * _hash01(i, 131))
        sz_r = base_sz * (0.74 + 0.52 * _hash01(i, 137))

        cube_specs.append((tier, depth, i, px, py, px0, py0, ground_y, base_sz, sx_r, sy_r, sz_r, spread, vy, grav))

    cube_specs.sort(key=lambda item: (item[0], item[1]))

    # 1. Crisp Cel-Shaded Ground Drop Shadows (2-step cel umbra + penumbra projected down-right from upper-left key)
    parts.append(f'<g id="{u}_cel_shadows">')
    for tier, depth, i, px, py, px0, py0, ground_y, base_sz, sx_r, sy_r, sz_r, spread, _, _ in cube_specs:
        alt = max(0.0, ground_y - py)
        alt_atten = _clamp(1.0 - alt / (420.0 * sc), 0.34, 1.0)
        sh_x = px + alt * (0.34 if v == "side" else 0.24) + base_sz * 0.22
        sh_y = ground_y + base_sz * 0.12
        sh_rx = max(4.0, (sx_r * 1.18 + sz_r * 0.35) * (0.68 + 0.32 * alt_atten))
        sh_ry = max(2.2, sh_rx * (0.28 if v == "side" else 0.34))
        sh_op = _clamp((0.46 + 0.28 * (tier / 2.0)) * alt_atten * fade, 0.16, 0.78)
        # Outer crisp cel-shaded drop shadow silhouette (no soft blur!)
        parts.append(
            f'<ellipse cx="{_fmt(sh_x)}" cy="{_fmt(sh_y)}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
            f'fill="{pal["deep"]}" opacity="{_fmt(sh_op)}"/>'
        )
        # Inner darker warm-sepia umbra core for crisp 2-step anime cel grounding
        parts.append(
            f'<ellipse cx="{_fmt(sh_x - sh_rx * 0.08)}" cy="{_fmt(sh_y)}" '
            f'rx="{_fmt(sh_rx * 0.62)}" ry="{_fmt(sh_ry * 0.58)}" '
            f'fill="{pal["ink"]}" opacity="{_fmt(sh_op * 0.78)}"/>'
        )
    parts.append("</g>")

    # 2. Ghibli / Shin-chan hand-drawn billowing fire, cloud & dust blooms (view-aware: front/3/4/side)
    parts.append(
        _ghibli_billowing_bloom_svg(
            cxf, cyf - 8.0 * sc, 188.0 * sc, p, sc, pal,
            view=v, seed=7, include_fire_core=True, fade=dust_alpha,
        )
    )

    # Light direction normalized: upper-left-front warm key light
    lx, ly, lz = -0.36, -0.78, 0.51

    # 3. Render 3-tier tumbling cubes back-to-front with crisp cel-shaded self-shadows & rim bevels
    for tier, depth, i, px, py, px0, py0, ground_y, base_sz, sx_r, sy_r, sz_r, spread, _, _ in cube_specs:
        rx = 0.48 + (_hash01(i, 139) * 2.4) + p * (2.6 + 2.8 * _hash01(i, 149))
        ry = 0.62 + (_hash01(i, 151) * 2.4) + p * (3.1 + 2.4 * _hash01(i, 157))
        rz = (_hash01(i, 163) - 0.5) * 1.6 + p * (1.8 * spread)

        # Kinetic tapered motion streak behind cube
        dx_s = px - px0
        dy_s = py - py0
        dist_s = math.hypot(dx_s, dy_s)
        if dist_s > 4.0:
            nx_s = -dy_s / dist_s
            ny_s = dx_s / dist_s
            hw = min(base_sz * 0.44, (13.0 if tier == 2 else 8.5) * sc)
            streak_pts = [
                (px0, py0),
                (px + nx_s * hw, py + ny_s * hw),
                (px - nx_s * hw, py - ny_s * hw),
            ]
            parts.append(
                f'<polygon points="{_pts_str(streak_pts)}" fill="{pal["streak"]}" '
                f'opacity="{_fmt((0.46 if tier >= 1 else 0.32) * (1.0 - 0.35 * p))}"/>'
            )
            parts.append(
                f'<line x1="{_fmt(px0)}" y1="{_fmt(py0)}" x2="{_fmt(px)}" y2="{_fmt(py)}" '
                f'stroke="{pal["ink"]}" stroke-width="{_fmt((1.6 if tier == 2 else 1.1) * sc)}" '
                f'stroke-linecap="round" opacity="0.38"/>'
            )

        # Project 8 vertices
        proj_verts: List[Tuple[float, float, float]] = []
        for vx0, vy0, vz0 in _CUBE_VERTS:
            rxv, ryv, rzv = _rot3d(vx0 * sx_r, vy0 * sy_r, vz0 * sz_r, rx, ry, rz)
            proj_verts.append((px + rxv, py + ryv, rzv))

        # Crisp cel-shaded offset drop shadow behind foreground hero slabs (creates crisp depth pop over dust)
        if tier == 2:
            sh_dx = 4.2 * sc
            sh_dy = 5.2 * sc
            for f_idx, face in enumerate(_CUBE_FACES):
                nx0, ny0, nz0 = _CUBE_NORMALS[f_idx]
                _, _, rnz = _rot3d(nx0, ny0, nz0, rx, ry, rz)
                if rnz <= 0.02:
                    continue
                sh_pts = [(proj_verts[vi][0] + sh_dx, proj_verts[vi][1] + sh_dy) for vi in face]
                parts.append(
                    f'<polygon points="{_pts_str(sh_pts)}" fill="{pal["ink"]}" opacity="0.28"/>'
                )

        # Backface cull & shade visible faces
        visible_faces: List[Tuple[float, List[Tuple[float, float]], str, bool, float]] = []
        for f_idx, face in enumerate(_CUBE_FACES):
            nx0, ny0, nz0 = _CUBE_NORMALS[f_idx]
            rnx, rny, rnz = _rot3d(nx0, ny0, nz0, rx, ry, rz)
            if rnz <= 0.02:
                continue
            pts2d = [(proj_verts[vi][0], proj_verts[vi][1]) for vi in face]
            avg_z = sum(proj_verts[vi][2] for vi in face) * 0.25
            ndotl = rnx * lx + rny * ly + rnz * lz
            if ndotl > 0.34:
                fill_c = pal["lit"]
                is_shadow = False
            elif ndotl > -0.10:
                fill_c = pal["mid"]
                is_shadow = False
            elif ndotl > -0.45:
                fill_c = pal["shade"]
                is_shadow = True
            else:
                fill_c = pal["deep"]
                is_shadow = True
            visible_faces.append((avg_z, pts2d, fill_c, is_shadow, ndotl))

        visible_faces.sort(key=lambda item: item[0])
        stroke_w = _clamp((1.25 if tier == 0 else (2.15 if tier == 1 else 3.25)) * sc, 1.0, 4.4)

        for _, pts2d, fill_c, is_shadow, ndotl in visible_faces:
            parts.append(
                f'<polygon points="{_pts_str(pts2d)}" fill="{fill_c}" '
                f'stroke="{pal["ink"]}" stroke-width="{_fmt(stroke_w)}" '
                f'stroke-linejoin="round"/>'
            )
            # Crisp 2-tone cel shadow bevel band along lower half of mid/shadow faces
            if tier >= 1 and ndotl <= 0.34:
                p0, p1, p2, p3 = pts2d[0], pts2d[1], pts2d[2], pts2d[3]
                m03 = (p0[0] * 0.42 + p3[0] * 0.58, p0[1] * 0.42 + p3[1] * 0.58)
                m12 = (p1[0] * 0.42 + p2[0] * 0.58, p1[1] * 0.42 + p2[1] * 0.58)
                cel_col = pal["deep"] if is_shadow else pal["shade"]
                parts.append(
                    f'<polygon points="{_pts_str([m03, m12, p2, p3])}" fill="{cel_col}" opacity="0.52"/>'
                )
            # Sunlit warm-ivory top-edge highlight on lit faces of mid & foreground hero slabs
            if tier >= 1 and ndotl > 0.34:
                p0, p1 = pts2d[0], pts2d[1]
                parts.append(
                    f'<line x1="{_fmt(p0[0])}" y1="{_fmt(p0[1])}" x2="{_fmt(p1[0])}" y2="{_fmt(p1[1])}" '
                    f'stroke="{IVORY_CORE}" stroke-width="{_fmt((1.8 if tier == 2 else 1.2) * sc)}" '
                    f'stroke-linecap="round" opacity="0.86"/>'
                )
            # Crayon cross-hatch accent on shadow faces
            if is_shadow and base_sz > 14.0 * sc:
                mx0 = (pts2d[0][0] + pts2d[1][0]) * 0.5
                my0 = (pts2d[0][1] + pts2d[1][1]) * 0.5
                mx1 = (pts2d[2][0] + pts2d[3][0]) * 0.5
                my1 = (pts2d[2][1] + pts2d[3][1]) * 0.5
                parts.append(
                    f'<line x1="{_fmt(mx0)}" y1="{_fmt(my0)}" x2="{_fmt(mx1)}" y2="{_fmt(my1)}" '
                    f'stroke="{pal["ink"]}" stroke-width="{_fmt(1.15 * sc)}" '
                    f'stroke-linecap="round" opacity="0.42"/>'
                )

    # Foreground crisp pebble shards & warm impact sparks
    for si in range(max(6, n_cubes // 2)):
        ang = -math.pi * (0.12 + 0.76 * _hash01(si, 211))
        rad = (65.0 + 235.0 * _hash01(si, 223)) * burst * sc
        sx = cxf + math.cos(ang) * rad
        sy = cyf + math.sin(ang) * rad * 0.85
        r_sp = (2.4 + 3.6 * _hash01(si, 227)) * sc
        sp_col = pal["spark"] if si % 2 == 0 else pal["dust_core"]
        parts.append(
            f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(r_sp)}" '
            f'fill="{sp_col}" stroke="{pal["ink"]}" stroke-width="{_fmt(1.1 * sc)}" '
            f'opacity="{_fmt(0.86 * fade)}"/>'
        )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. UKIYO-E BRUSHWORK SLASH
# ---------------------------------------------------------------------------

def _build_tapered_arc_polygon(
    cx: float,
    cy: float,
    radius: float,
    start_rad: float,
    end_rad: float,
    max_half_w: float,
    steps: int = 36,
    wobble_amp: float = 0.0,
    wobble_freq: float = 5.0,
) -> List[Tuple[float, float]]:
    """Generate a closed calligraphic crescent polygon with razor-tapered ends."""
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / float(steps)
        ang = start_rad + (end_rad - start_rad) * u
        # Asymmetric brush pressure: fuller near leading 65%, razor whip at tail & tip
        profile = math.sin(math.pi * (u ** 0.78)) ** 1.15
        wob = wobble_amp * math.sin(u * math.tau * wobble_freq) * profile
        hw = max_half_w * profile
        r_out = radius + hw + wob
        r_in = max(4.0, radius - hw * 0.78 + wob * 0.45)
        ca, sa = math.cos(ang), math.sin(ang)
        outer_pts.append((cx + ca * r_out, cy + sa * r_out))
        inner_pts.append((cx + ca * r_in, cy + sa * r_in))
    inner_pts.reverse()
    return outer_pts + inner_pts


def ukiyoe_brushwork_slash(
    w: int = 1280,
    h: int = 720,
    cx: float = 640.0,
    cy: float = 360.0,
    phase: float = 0.5,
    element: str = "agni_flame",
    angle_deg: float = -18.0,
    radius: float = 240.0,
    scale: float = 1.0,
    uid: Optional[str] = None,
    view: str = "3/4",
    boil_hz: float = 12.0,
    facing: int = 1,
) -> str:
    """Demon Slayer / ukiyo-e calligraphic brushwork elemental slash arc (v64 upgraded).

    Supports `element` in ("agni_flame", "jal_wave", "vajra_bolt", "vayu_gale") and
    `view` in ("front", "3/4", "side"). Features 12 Hz on-twos hand-drawn line boil,
    variable-weight warm-sepia ink tapers, 3-layer warm-crayon luminosity (#faf2dc
    blazing core -> gold/saffron mid-ribbon -> burnt-vermilion/umber outer rim),
    dry-brush bristle streaks, dynamic tapered anime speed needles, and ukiyo-e motifs.
    """
    u = _next_uid(uid, "ukiyoe")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    cxf = _fin(cx, wf * 0.5)
    cyf = _fin(cy, hf * 0.5)
    p = _clamp01(_fin(phase, 0.5))
    ang_deg = _fin(angle_deg, -18.0)
    sc = _clamp(_fin(scale, 1.0), 0.15, 5.0)
    rad = _clamp(_fin(radius, 240.0), 24.0, 2000.0) * sc
    v = _norm_view(view, "3/4")
    tick = _boil_tick(p, boil_hz=boil_hz)
    elem_key = str(element).lower()
    if elem_key not in UKIYOE_ELEMENTS:
        elem_key = "agni_flame"
    pal = UKIYOE_ELEMENTS[elem_key]

    sweep_open = _ease_out_cubic(min(1.0, p * 1.45))
    tail_chase = _ease_out_quad(max(0.0, (p - 0.35) / 0.65))
    fade = 1.0 if p < 0.80 else _clamp01((1.0 - p) / 0.20)

    start_rad = math.radians(-142.0 + 72.0 * tail_chase)
    end_rad = math.radians(-110.0 + 225.0 * sweep_open)
    if end_rad - start_rad < 0.28:
        end_rad = start_rad + 0.28

    band_hw = rad * 0.25
    vsx, vsy = (1.0, 1.0) if v == "front" else ((1.12, 0.80) if v == "side" else (1.03, 0.96))

    parts: List[str] = [
        f'<g id="{u}_root" data-sakuga-fx="ukiyoe_brushwork_slash" data-element="{elem_key}" '
        f'data-view="{v}" data-boil-tick="{tick}" opacity="{_fmt(fade)}">',
        "<defs>",
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath>',
        f'<linearGradient id="{u}_rim_grad" x1="0%" y1="100%" x2="100%" y2="0%">',
        f'<stop offset="0%" stop-color="{INK_UMBER}" stop-opacity="0.72"/>',
        f'<stop offset="45%" stop-color="{pal["outer"]}" stop-opacity="0.94"/>',
        f'<stop offset="100%" stop-color="{pal["primary"]}" stop-opacity="0.96"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_body_grad" x1="0%" y1="100%" x2="100%" y2="0%">',
        f'<stop offset="0%" stop-color="{pal["outer"]}" stop-opacity="0.86"/>',
        f'<stop offset="42%" stop-color="{pal["primary"]}" stop-opacity="0.96"/>',
        f'<stop offset="78%" stop-color="{pal["mid"]}" stop-opacity="0.98"/>',
        f'<stop offset="100%" stop-color="{IVORY_CORE}" stop-opacity="0.98"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_core_grad" x1="0%" y1="85%" x2="100%" y2="15%">',
        f'<stop offset="0%" stop-color="{pal["highlight"]}" stop-opacity="0.72"/>',
        f'<stop offset="45%" stop-color="{IVORY_CORE}" stop-opacity="0.98"/>',
        f'<stop offset="100%" stop-color="{IVORY_CORE}" stop-opacity="1.0"/>',
        "</linearGradient>",
        f'<radialGradient id="{u}_aura_bloom" cx="50%" cy="50%" r="54%">',
        f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="0.34"/>',
        f'<stop offset="48%" stop-color="{pal["mid"]}" stop-opacity="0.22"/>',
        f'<stop offset="78%" stop-color="{pal["outer"]}" stop-opacity="0.10"/>',
        f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        f'<radialGradient id="{u}_tip_flare" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="0.98"/>',
        f'<stop offset="42%" stop-color="{pal["highlight"]}" stop-opacity="0.72"/>',
        f'<stop offset="78%" stop-color="{pal["primary"]}" stop-opacity="0.28"/>',
        f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_clip)">',
    ]
    facing_i = -1 if int(facing) < 0 else 1
    if facing_i < 0:
        parts.append(f'<g transform="translate({2.0 * cxf:.2f} 0) scale(-1 1)">')
    parts.append(
        f'<g transform="translate({_fmt(cxf)},{_fmt(cyf)}) rotate({_fmt(ang_deg)}) scale({_fmt(vsx)},{_fmt(vsy)})">'
    )

    # 0. Soft feathered luminous aura wash behind the slash arc
    mid_ang = 0.5 * (start_rad + end_rad)
    parts.append(
        f'<circle cx="{_fmt(math.cos(mid_ang) * rad * 0.72)}" cy="{_fmt(math.sin(mid_ang) * rad * 0.72)}" '
        f'r="{_fmt(rad * 1.15)}" fill="url(#{u}_aura_bloom)"/>'
    )

    # 1. Layer 1 (Outer): Feathered burnt-vermilion rim + variable-weight 12 Hz boiling warm-sepia ink envelope
    outer_wash_poly = _build_variable_ink_arc_polygon(
        0.0, 0.0, rad + band_hw * 0.10, start_rad - 0.04, end_rad + 0.02, band_hw * 1.15,
        ink_outer_bias=1.34, ink_inner_bias=0.92, steps=44,
        wobble_amp=5.8 * sc, wobble_freq=4.5, boil_tick=tick, boil_amp=2.6 * sc,
    )
    parts.append(
        f'<polygon points="{_pts_str(outer_wash_poly)}" fill="url(#{u}_rim_grad)" opacity="0.46"/>'
    )
    ink_poly = _build_variable_ink_arc_polygon(
        0.0, 0.0, rad, start_rad - 0.02, end_rad + 0.03, band_hw * 1.02,
        ink_outer_bias=1.36, ink_inner_bias=0.94, steps=48,
        wobble_amp=5.0 * sc, wobble_freq=4.0, boil_tick=tick, boil_amp=2.4 * sc,
    )
    parts.append(
        f'<polygon points="{_pts_str(ink_poly)}" fill="{INK_SEPIA_CHARCOAL}" opacity="0.96"/>'
    )

    # 2. Layer 2 (Mid): Blazing saffron / gold / elemental primary brushwork ribbon (boil-coupled)
    body_poly = _build_variable_ink_arc_polygon(
        0.0, 0.0, rad, start_rad + 0.02, end_rad - 0.01, band_hw * 0.88,
        ink_outer_bias=1.08, ink_inner_bias=0.84, steps=44,
        wobble_amp=4.2 * sc, wobble_freq=4.2, boil_tick=tick, boil_amp=1.8 * sc,
    )
    parts.append(
        f'<polygon points="{_pts_str(body_poly)}" fill="url(#{u}_body_grad)"/>'
    )
    mid_poly = _build_tapered_arc_polygon(
        0.0, 0.0, rad + band_hw * 0.14, start_rad + 0.07, end_rad, band_hw * 0.56,
        steps=38, wobble_amp=3.4 * sc, wobble_freq=5.5,
    )
    parts.append(
        f'<polygon points="{_pts_str(mid_poly)}" fill="{pal["highlight"]}" opacity="0.82"/>'
    )

    # 3. Layer 3 (Core): Blazing warm-ivory (#faf2dc) incandescent calligraphic core whip
    core_poly = _build_variable_ink_arc_polygon(
        0.0, 0.0, rad + band_hw * 0.06, start_rad + 0.12, end_rad + 0.01, band_hw * 0.28,
        ink_outer_bias=1.05, ink_inner_bias=0.82, steps=36,
        wobble_amp=1.8 * sc, wobble_freq=6.0, boil_tick=tick, boil_amp=1.0 * sc,
    )
    parts.append(
        f'<polygon points="{_pts_str(core_poly)}" fill="url(#{u}_core_grad)" opacity="0.98"/>'
    )

    # 4. Calligraphic 12 Hz boiling dry-brush warm-sepia ink tapers & bristle streaks
    for bi in range(6):
        boil_off = _boil_jitter(bi, tick, seed=409)
        r_b = rad + band_hw * (-0.86 + bi * 0.39) + boil_off * 2.6 * sc
        a0 = start_rad + (end_rad - start_rad) * (0.03 + 0.06 * bi + 0.015 * boil_off)
        a1 = end_rad - (end_rad - start_rad) * (0.018 * (5 - bi)) + 0.02 * boil_off
        if a1 > a0 + 0.15:
            is_ink_taper = bi in (0, 1, 5)
            hw_b = (3.4 if bi == 5 else (2.6 if is_ink_taper else 2.2)) * sc
            b_poly = _build_variable_ink_arc_polygon(
                0.0, 0.0, r_b, a0, a1, hw_b,
                ink_outer_bias=1.35 if is_ink_taper else 1.0,
                ink_inner_bias=0.72,
                steps=26, wobble_amp=2.2 * sc, wobble_freq=6.2,
                boil_tick=tick + bi, boil_amp=1.3 * sc,
            )
            b_col = INK_WARM_DARK if bi == 5 else (INK_SEPIA_CHARCOAL if is_ink_taper else (IVORY_CORE if bi in (2, 3) else pal["mid"]))
            parts.append(
                f'<polygon points="{_pts_str(b_poly)}" fill="{b_col}" opacity="{_fmt(0.88 if is_ink_taper else 0.78)}"/>'
            )

    # 5. Dynamic tapered anime speed needles streaming tangentially off the sweep (12 Hz boil)
    for ni in range(12):
        bj = _boil_jitter(ni, tick, seed=419)
        u_n = _clamp(0.12 + 0.82 * (ni / 11.0) + bj * 0.025, 0.06, 0.98)
        ang = start_rad + (end_rad - start_rad) * u_n
        r_n = rad + band_hw * (0.98 + 0.88 * _hash01(ni, 41) + bj * 0.10) * (1.0 if ni % 3 != 0 else -0.94)
        bx = math.cos(ang) * r_n
        by = math.sin(ang) * r_n
        tx = -math.sin(ang)
        ty = math.cos(ang)
        n_len = (36.0 + 52.0 * _hash01(ni, 43)) * (0.92 + 0.16 * abs(bj)) * sc
        n_hw = (1.5 + 2.4 * _hash01(ni, 47)) * sc
        n_pts = _tapered_needle_pts(
            bx - tx * n_len * 0.45, by - ty * n_len * 0.45,
            bx + tx * n_len * 0.55, by + ty * n_len * 0.55, n_hw, belly_u=0.32,
        )
        n_col = INK_SEPIA_CHARCOAL if ni % 3 == 2 else (IVORY_CORE if ni % 3 == 0 else pal["highlight"])
        parts.append(
            f'<polygon points="{_pts_str(n_pts)}" fill="{n_col}" opacity="{_fmt(0.88 * fade)}"/>'
        )

    # 6. Element-specific ukiyo-e motifs along the arc (12 Hz boil-modulated)
    n_motifs = 9
    for mi in range(n_motifs):
        bj_m = _boil_jitter(mi, tick, seed=431)
        u_m = 0.10 + 0.82 * (mi / float(max(1, n_motifs - 1)))
        ang = start_rad + (end_rad - start_rad) * u_m + bj_m * 0.018
        prof = math.sin(math.pi * (u_m ** 0.78))
        r_edge = rad + band_hw * (0.62 + 0.30 * (mi % 2)) * prof
        bx = math.cos(ang) * r_edge
        by = math.sin(ang) * r_edge
        tx = -math.sin(ang)
        ty = math.cos(ang)
        rx_n = math.cos(ang)
        ry_n = math.sin(ang)

        if elem_key == "agni_flame":
            f_len = (38.0 + 44.0 * _hash01(mi, 31)) * (0.45 + 0.75 * prof) * (1.0 + 0.10 * bj_m) * sc
            f_w = (14.0 + 11.0 * _hash01(mi, 37)) * (0.45 + 0.75 * prof) * sc
            p0 = (bx - tx * f_w * 1.1, by - ty * f_w * 1.1)
            c1 = (bx + rx_n * f_len * 0.48 - tx * f_w * 0.35, by + ry_n * f_len * 0.48 - ty * f_w * 0.35)
            c2 = (bx + rx_n * f_len * 0.92 + tx * f_len * 0.25, by + ry_n * f_len * 0.92 + ty * f_len * 0.25)
            tip = (bx + rx_n * f_len * 0.78 + tx * f_len * 0.88, by + ry_n * f_len * 0.78 + ty * f_len * 0.88)
            c3 = (bx + rx_n * f_len * 0.30 + tx * f_len * 0.48, by + ry_n * f_len * 0.30 + ty * f_len * 0.48)
            p_end = (bx + tx * f_w * 0.95, by + ty * f_w * 0.95)
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} C {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])} '
                f'{_fmt(tip[0])},{_fmt(tip[1])} Q {_fmt(c3[0])},{_fmt(c3[1])} {_fmt(p_end[0])},{_fmt(p_end[1])} Z" '
                f'fill="{pal["primary"] if mi % 2 == 0 else pal["outer"]}" '
                f'stroke="{INK_SEPIA_CHARCOAL}" stroke-width="{_fmt((2.1 + 0.5 * prof) * sc)}" stroke-linejoin="round" opacity="0.94"/>'
            )
            tip_m = (bx + rx_n * f_len * 0.56 + tx * f_len * 0.60, by + ry_n * f_len * 0.56 + ty * f_len * 0.60)
            parts.append(
                f'<path d="M {_fmt(bx - tx * f_w * 0.45)},{_fmt(by - ty * f_w * 0.45)} '
                f'Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(tip_m[0])},{_fmt(tip_m[1])} '
                f'Q {_fmt(bx + rx_n * f_len * 0.20 + tx * f_len * 0.28)},{_fmt(by + ry_n * f_len * 0.20 + ty * f_len * 0.28)} '
                f'{_fmt(bx + tx * f_w * 0.40)},{_fmt(by + ty * f_w * 0.40)} Z" '
                f'fill="{pal["mid"]}" opacity="0.94"/>'
            )
            parts.append(
                f'<path d="M {_fmt(bx)},{_fmt(by)} Q {_fmt(c1[0])},{_fmt(c1[1])} '
                f'{_fmt(bx + rx_n * f_len * 0.42 + tx * f_len * 0.36)},{_fmt(by + ry_n * f_len * 0.42 + ty * f_len * 0.36)}" '
                f'fill="none" stroke="{IVORY_CORE}" stroke-width="{_fmt(2.2 * sc)}" stroke-linecap="round"/>'
            )

        elif elem_key == "jal_wave":
            curl_r = (20.0 + 22.0 * _hash01(mi, 53)) * (0.5 + 0.7 * prof) * (1.0 + 0.08 * bj_m) * sc
            cx_w = bx + rx_n * curl_r * 0.72 + tx * curl_r * 0.42
            cy_w = by + ry_n * curl_r * 0.72 + ty * curl_r * 0.42
            tip_x = cx_w + tx * curl_r * 0.95 - rx_n * curl_r * 0.28
            tip_y = cy_w + ty * curl_r * 0.95 - ry_n * curl_r * 0.28
            parts.append(
                f'<path d="M {_fmt(bx - tx * curl_r * 0.65)},{_fmt(by - ty * curl_r * 0.65)} '
                f'Q {_fmt(cx_w + rx_n * curl_r * 0.90)},{_fmt(cy_w + ry_n * curl_r * 0.90)} '
                f'{_fmt(tip_x)},{_fmt(tip_y)} '
                f'Q {_fmt(cx_w)},{_fmt(cy_w)} '
                f'{_fmt(bx + tx * curl_r * 0.40)},{_fmt(by + ty * curl_r * 0.40)} Z" '
                f'fill="{IVORY_CORE}" stroke="{INK_SEPIA_CHARCOAL}" '
                f'stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<circle cx="{_fmt(cx_w - rx_n * curl_r * 0.20)}" cy="{_fmt(cy_w - ry_n * curl_r * 0.20)}" '
                f'r="{_fmt(max(2.4, curl_r * 0.26))}" fill="{pal["accent"]}" '
                f'stroke="{INK_SEPIA_CHARCOAL}" stroke-width="{_fmt(1.4 * sc)}"/>'
            )

        elif elem_key == "vajra_bolt":
            z_len = (40.0 + 46.0 * _hash01(mi, 61)) * (0.45 + 0.75 * prof) * (1.0 + 0.12 * bj_m) * sc
            z1 = (bx + rx_n * z_len * 0.32 - tx * z_len * (0.24 + 0.06 * bj_m), by + ry_n * z_len * 0.32 - ty * z_len * (0.24 + 0.06 * bj_m))
            z2 = (bx + rx_n * z_len * 0.66 + tx * z_len * (0.26 - 0.05 * bj_m), by + ry_n * z_len * 0.66 + ty * z_len * (0.26 - 0.05 * bj_m))
            z3 = (bx + rx_n * z_len * 1.15 - tx * z_len * 0.14, by + ry_n * z_len * 1.15 - ty * z_len * 0.14)
            pts_z = [(bx, by), z1, z2, z3]
            f_dir = 1.0 if mi % 2 == 0 else -1.0
            fb1 = (z1[0] + rx_n * z_len * 0.32 + tx * f_dir * z_len * 0.36,
                   z1[1] + ry_n * z_len * 0.32 + ty * f_dir * z_len * 0.36)
            fb2 = (fb1[0] + rx_n * z_len * 0.26 + tx * f_dir * z_len * 0.18,
                   fb1[1] + ry_n * z_len * 0.26 + ty * f_dir * z_len * 0.18)
            pts_fb = [z1, fb1, fb2]
            for stroke_c, sw_m, op_m in ((INK_SEPIA_CHARCOAL, 6.0, 0.84), (AMBER_GOLD, 4.0, 0.92), (IVORY_CORE, 2.0, 0.98)):
                parts.append(
                    f'<polyline points="{_pts_str(pts_z)}" fill="none" stroke="{stroke_c}" '
                    f'stroke-width="{_fmt(sw_m * sc)}" stroke-linecap="round" stroke-linejoin="miter" opacity="{_fmt(op_m)}"/>'
                )
            for stroke_c, sw_m, op_m in ((INK_SEPIA_CHARCOAL, 3.6, 0.74), (AMBER_GOLD, 2.3, 0.88), (IVORY_CORE, 1.1, 0.96)):
                parts.append(
                    f'<polyline points="{_pts_str(pts_fb)}" fill="none" stroke="{stroke_c}" '
                    f'stroke-width="{_fmt(sw_m * sc)}" stroke-linecap="round" stroke-linejoin="miter" opacity="{_fmt(op_m)}"/>'
                )

        else:
            g_len = (36.0 + 34.0 * _hash01(mi, 71)) * (0.5 + 0.7 * prof) * (1.0 + 0.08 * bj_m) * sc
            c1 = (bx + rx_n * g_len * 0.6 + tx * g_len * 0.35, by + ry_n * g_len * 0.6 + ty * g_len * 0.35)
            c2 = (bx + rx_n * g_len * 0.98 - tx * g_len * 0.18, by + ry_n * g_len * 0.98 - ty * g_len * 0.18)
            parts.append(
                f'<path d="M {_fmt(bx - tx * 12.0 * sc)},{_fmt(by - ty * 12.0 * sc)} '
                f'Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])}" '
                f'fill="none" stroke="{INK_SEPIA_CHARCOAL}" stroke-width="{_fmt(3.8 * sc)}" stroke-linecap="round"/>'
            )
            parts.append(
                f'<path d="M {_fmt(bx - tx * 12.0 * sc)},{_fmt(by - ty * 12.0 * sc)} '
                f'Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])}" '
                f'fill="none" stroke="{IVORY_CORE}" stroke-width="{_fmt(1.8 * sc)}" stroke-linecap="round"/>'
            )

    # 7. Painterly ink-splatter & elongated glowing ember motes trailing the arc (12 Hz boil)
    for si in range(24):
        bj_s = _boil_jitter(si, tick, seed=443)
        u_s = _clamp(_hash01(si, 83) + bj_s * 0.02, 0.0, 1.0)
        ang = start_rad + (end_rad - start_rad) * u_s
        r_off = rad + (band_hw * (1.05 + 1.45 * _hash01(si, 89) + bj_s * 0.12)) * (1.0 if si % 3 != 0 else -0.88)
        sx = math.cos(ang) * r_off
        sy = math.sin(ang) * r_off
        sr = (2.2 + 4.2 * _hash01(si, 97)) * sc
        tang_deg = math.degrees(ang) + 86.0 + (_hash01(si, 101) - 0.5) * 26.0
        col_s = IVORY_CORE if si % 4 == 0 else (pal["highlight"] if si % 4 == 1 else (pal["primary"] if si % 4 == 2 else INK_SEPIA_CHARCOAL))
        parts.append(
            _splatter_mote_svg(sx, sy, sr, tang_deg, fill=col_s, ink=INK_SEPIA_CHARCOAL, opacity=0.90 * fade,
                               stretch=2.3 if si % 2 == 0 else 1.5)
        )

    # 8. Kaneda/Akira sweeping velocity-arc light ribbons + Studio Trigger tapered smear crescents
    for ri_s in range(3):
        r_rib = rad + band_hw * (-0.42 + ri_s * 0.56)
        a0_r = start_rad + (end_rad - start_rad) * (0.08 + 0.06 * ri_s)
        a1_r = end_rad + 0.04 - 0.03 * ri_s
        if a1_r > a0_r + 0.18:
            rib_col = SAFFRON_GOLD if ri_s == 1 else (pal["primary"] if ri_s == 0 else IVORY_CORE)
            parts.append(
                _trigger_smear_crescent_svg(
                    0.0, 0.0, r_rib, a0_r, a1_r, (4.8 if ri_s == 1 else 3.0) * sc,
                    sc=sc, core_col=IVORY_CORE, mid_col=rib_col, ink=INK_WARM_DARK,
                    opacity=(0.94 if ri_s == 1 else 0.82),
                )
            )
    smear_a0 = start_rad + (end_rad - start_rad) * 0.34
    smear_a1 = end_rad + 0.10
    parts.append(
        _trigger_smear_crescent_svg(
            0.0, 0.0, rad + band_hw * 1.18, smear_a0, smear_a1, 7.6 * sc,
            sc=sc, core_col=IVORY_CORE, mid_col=SAFFRON_GOLD, ink=INK_WARM_DARK, opacity=0.92,
        )
    )

    # 9. Studio Trigger 8-point peak-impact star-glint at leading blade tip + 4-point crest glint
    tip_x = math.cos(end_rad) * rad
    tip_y = math.sin(end_rad) * rad
    parts.append(
        f'<circle cx="{_fmt(tip_x)}" cy="{_fmt(tip_y)}" r="{_fmt(42.0 * sc)}" '
        f'fill="url(#{u}_tip_flare)" opacity="0.92"/>'
    )
    parts.append(
        _trigger_star_glint_svg(
            tip_x, tip_y, 44.0 * sc, rot_deg=math.degrees(end_rad) + 12.0 + (tick % 4) * 3.5,
            points=8, sc=sc, opacity=0.98, ink=INK_WARM_DARK,
            spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=True,
        )
    )
    crest_ang = start_rad + (end_rad - start_rad) * 0.64
    crest_x = math.cos(crest_ang) * (rad + band_hw * 0.48)
    crest_y = math.sin(crest_ang) * (rad + band_hw * 0.48)
    parts.append(
        _trigger_star_glint_svg(
            crest_x, crest_y, 24.0 * sc, rot_deg=math.degrees(crest_ang) + 28.0 - (tick % 4) * 3.0,
            points=4, sc=sc * 0.9, opacity=0.94, ink=INK_WARM_DARK,
            spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=False,
        )
    )

    if facing_i < 0:
        parts.append("</g></g></g></g>")
    else:
        parts.append("</g></g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. SAKUGA POLARITY IMPACT FRAME (3-BEAT YUTAKA NAKAMURA STYLE)
# ---------------------------------------------------------------------------

def sakuga_polarity_impact_frame(
    w: int = 1280,
    h: int = 720,
    cx: float = 640.0,
    cy: float = 360.0,
    phase: float = 0.5,
    intensity: float = 1.0,
    uid: Optional[str] = None,
    view: str = "front",
) -> str:
    """Authentic 3-beat Yutaka Nakamura high-contrast impact frame in warm crayon (v64 upgraded).

    Features razor-sharp warm-sepia (#2e252c) / warm-ivory (#faf2dc) radial
    geometry: hard-edged annular shock-ring wedges, multi-tier graphic gouge
    blades & hairline speed needles, 16-point geometric center fracture starburst,
    and Studio Trigger star-glints with zero muddy airbrush wash.
    """
    u = _next_uid(uid, "polarity")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    cxf = _fin(cx, wf * 0.5)
    cyf = _fin(cy, hf * 0.5)
    p = _clamp01(_fin(phase, 0.5))
    inten = _clamp(_fin(intensity, 1.0), 0.1, 2.0)
    v = _norm_view(view, "front")
    max_r = math.hypot(max(cxf, wf - cxf), max(cyf, hf - cyf)) * 1.18
    sc = min(wf / 1280.0, hf / 720.0)
    vsx, vsy = (1.0, 1.0) if v == "front" else ((1.14, 0.86) if v == "side" else (1.05, 0.95))

    beat = 1 if p < 0.35 else (2 if p <= 0.68 else 3)

    parts: List[str] = [
        f'<g id="{u}_root" data-sakuga-fx="sakuga_polarity_impact_frame" data-beat="{beat}" data-view="{v}">',
        "<defs>",
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath>',
        f'<radialGradient id="{u}_core_glow" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="0.72"/>',
        f'<stop offset="55%" stop-color="{SAFFRON_GOLD}" stop-opacity="0.24"/>',
        f'<stop offset="100%" stop-color="{CRIMSON_VERMILION}" stop-opacity="0.0"/>',
        "</radialGradient>",
        f'<radialGradient id="{u}_sepia_vig" cx="50%" cy="50%" r="72%">',
        f'<stop offset="0%" stop-color="{INK_SEPIA_CHARCOAL}" stop-opacity="0.96"/>',
        f'<stop offset="72%" stop-color="{INK_SEPIA_CHARCOAL}" stop-opacity="0.99"/>',
        f'<stop offset="100%" stop-color="{INK_PLUM}" stop-opacity="1.0"/>',
        "</radialGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_clip)">',
    ]

    if beat == 1:
        b1_u = _clamp01(p / 0.35)
        bg_op = _clamp(0.92 * inten, 0.30, 0.99)
        parts.append(
            f'<rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}" '
            f'fill="url(#{u}_sepia_vig)" opacity="{_fmt(bg_op)}"/>'
        )
        parts.append(f'<g transform="translate({_fmt(cxf)},{_fmt(cyf)}) scale({_fmt(vsx)},{_fmt(vsy)})">')
        core_r = (66.0 + 90.0 * b1_u) * inten * sc

        # Sharp warm-ivory & saffron radial graphic blades (zero blur)
        n_shards = int(32 + 16 * inten)
        for i in range(n_shards):
            ang = (i / float(n_shards)) * math.tau + (_hash01(i, 301) - 0.5) * 0.14
            is_maj = (i % 4 == 0)
            r_in = ((28.0 + 78.0 * _hash01(i, 307)) if is_maj else (96.0 + 130.0 * _hash01(i, 307))) * (0.45 + 0.55 * b1_u)
            r_out = max_r * (0.68 + 0.34 * _hash01(i, 311))
            half_w = ((9.0 + 14.0 * _hash01(i, 313)) if is_maj else (2.4 + 4.8 * _hash01(i, 313))) * sc * inten
            n_pts = _tapered_needle_pts(
                math.cos(ang) * r_out, math.sin(ang) * r_out,
                math.cos(ang) * r_in, math.sin(ang) * r_in,
                half_w, belly_u=0.18,
            )
            col = IVORY_CORE if i % 4 != 0 else (SAFFRON_GOLD if i % 8 == 0 else CRIMSON_VERMILION)
            parts.append(
                f'<polygon points="{_pts_str(n_pts)}" fill="{col}" '
                f'opacity="{_fmt(_clamp((0.96 if is_maj else 0.84) * inten, 0.35, 0.99))}"/>'
            )

        # Hard-edged geometric fractured concentric shock-ring sectors (warm-ivory & saffron)
        for wi in range(12):
            a0 = (wi / 12.0) * math.tau + b1_u * 0.45
            span_a = math.tau / 12.0 * (0.58 if wi % 2 == 0 else 0.36)
            w_pts = _annular_wedge_pts(0.0, 0.0, core_r * 1.56, core_r * (1.76 if wi % 2 == 0 else 1.68), a0, a0 + span_a, steps=8)
            parts.append(
                f'<polygon points="{_pts_str(w_pts)}" fill="{IVORY_CORE if wi % 2 == 0 else SAFFRON_GOLD}" '
                f'stroke="{INK_WARM_DARK}" stroke-width="{_fmt(1.4 * sc)}" opacity="0.94"/>'
            )

        # Sharp 16-point geometric radial fracture starburst
        star_radii = [core_r * (1.42 if k % 2 == 0 else 0.78) for k in range(16)]
        d_burst = _concave_star_path_d(0.0, 0.0, star_radii, core_r * 0.28, rot_deg=11.0 + b1_u * 14.0)
        parts.append(
            f'<path d="{d_burst}" fill="{IVORY_CORE}" stroke="{INK_WARM_DARK}" '
            f'stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="miter" opacity="0.96"/>'
        )
        parts.append(
            _trigger_star_glint_svg(
                0.0, 0.0, core_r * 1.58, rot_deg=14.0, points=8, sc=sc * inten,
                opacity=0.98, ink=INK_WARM_DARK, spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=True,
            )
        )
        for ci_b1 in range(2):
            a0_b1 = ci_b1 * math.pi + 0.25 + b1_u * 0.6
            parts.append(
                _trigger_smear_crescent_svg(
                    0.0, 0.0, core_r * 1.38, a0_b1, a0_b1 + 1.25, 6.2 * sc * inten,
                    sc=sc, core_col=IVORY_CORE, mid_col=SAFFRON_GOLD, ink=INK_WARM_DARK, opacity=0.92,
                )
            )
        for si in range(16):
            ang = _hash01(si, 353) * math.tau
            rad_s = core_r * (1.15 + 2.1 * _hash01(si, 359))
            sx = math.cos(ang) * rad_s
            sy = math.sin(ang) * rad_s
            parts.append(
                _splatter_mote_svg(sx, sy, (3.0 + 4.2 * _hash01(si, 367)) * sc, math.degrees(ang),
                                   fill=IVORY_CORE if si % 2 == 0 else AMBER_GOLD, ink=INK_SEPIA_CHARCOAL,
                                   opacity=0.92, stretch=2.6)
            )
        parts.append("</g>")

    elif beat == 2:
        # Beat 2: Blinding warm-ivory inversion with razor-sharp warm-sepia radial geometry
        b2_u = _clamp01((p - 0.35) / 0.33)
        bg_op = _clamp(0.95 * inten, 0.35, 0.99)
        parts.append(
            f'<rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}" '
            f'fill="{GLOW_IVORY}" opacity="{_fmt(bg_op)}"/>'
        )
        parts.append(f'<g transform="translate({_fmt(cxf)},{_fmt(cyf)}) scale({_fmt(vsx)},{_fmt(vsy)})">')
        ring_r = (94.0 + 132.0 * b2_u) * inten * sc

        # Restrained warm center accent (never washes out sharp geometry)
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(ring_r * 1.75)}" fill="url(#{u}_core_glow)" opacity="0.48"/>'
        )

        # Multi-tier razor-sharp warm-sepia radial gouge blades + hairline speed cutouts
        n_rays = int(40 + 16 * inten)
        for i in range(n_rays):
            ang = (i / float(n_rays)) * math.tau + (_hash01(i, 401) - 0.5) * 0.11
            is_major = (i % 3 == 0)
            r_in = ((52.0 + 78.0 * _hash01(i, 409)) if is_major else (112.0 + 140.0 * _hash01(i, 409))) * (0.86 + 0.26 * b2_u) * sc
            r_out = max_r * 1.08
            half_a = ((0.024 + 0.028 * _hash01(i, 419)) if is_major else (0.004 + 0.009 * _hash01(i, 419))) * inten

            # Crisp amber/vermilion chromatic edge offset behind major sepia gouges
            if is_major:
                fringe_shift = 0.009 if i % 2 == 0 else -0.009
                fringe_col = AMBER_GOLD if i % 2 == 0 else CRIMSON_VERMILION
                fp1 = (math.cos(ang + fringe_shift - half_a * 0.85) * r_out,
                       math.sin(ang + fringe_shift - half_a * 0.85) * r_out)
                fp2 = (math.cos(ang + fringe_shift) * (r_in * 0.88),
                       math.sin(ang + fringe_shift) * (r_in * 0.88))
                fp3 = (math.cos(ang + fringe_shift + half_a * 0.85) * r_out,
                       math.sin(ang + fringe_shift + half_a * 0.85) * r_out)
                parts.append(
                    f'<polygon points="{_pts_str([fp1, fp2, fp3])}" fill="{fringe_col}" '
                    f'opacity="{_fmt(_clamp(0.76 * inten, 0.30, 0.90))}"/>'
                )

            sp1 = (math.cos(ang - half_a) * r_out, math.sin(ang - half_a) * r_out)
            sp2 = (math.cos(ang) * r_in, math.sin(ang) * r_in)
            sp3 = (math.cos(ang + half_a) * r_out, math.sin(ang + half_a) * r_out)
            parts.append(
                f'<polygon points="{_pts_str([sp1, sp2, sp3])}" fill="{INK_SEPIA_CHARCOAL}" '
                f'opacity="{_fmt(_clamp((0.98 if is_major else 0.84) * inten, 0.40, 0.99))}"/>'
            )

        # Hard-edged geometric fractured shock-ring wedges (sharp warm-sepia & ivory architectural ring)
        for wi in range(16):
            a0 = (wi / 16.0) * math.tau + 0.14 + b2_u * 0.32
            span_a = (math.tau / 16.0) * (0.62 if wi % 2 == 0 else 0.34)
            r_in_w = ring_r * (1.00 if wi % 2 == 0 else 1.18)
            r_out_w = ring_r * (1.13 if wi % 2 == 0 else 1.26)
            w_pts = _annular_wedge_pts(0.0, 0.0, r_in_w, r_out_w, a0, a0 + span_a, steps=6)
            w_col = INK_SEPIA_CHARCOAL if wi % 2 == 0 else (CRIMSON_VERMILION if wi % 4 == 1 else AMBER_GOLD)
            parts.append(
                f'<polygon points="{_pts_str(w_pts)}" fill="{w_col}" opacity="0.94"/>'
            )

        # Geometric diamond/chevron radial shards bursting cleanly around epicenter
        for di in range(12):
            da = (di / 12.0) * math.tau + 0.26 + b2_u * 0.22
            dr0 = ring_r * (1.30 + 0.18 * (di % 2))
            dr1 = dr0 + (34.0 + 28.0 * _hash01(di, 449)) * sc
            n_pts = _tapered_needle_pts(
                math.cos(da) * dr0, math.sin(da) * dr0,
                math.cos(da) * dr1, math.sin(da) * dr1,
                (4.6 if di % 2 == 0 else 2.8) * sc, belly_u=0.38,
            )
            parts.append(
                f'<polygon points="{_pts_str(n_pts)}" fill="{IVORY_CORE if di % 2 == 0 else SAFFRON_GOLD}" '
                f'stroke="{INK_SEPIA_CHARCOAL}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.95"/>'
            )

        # Razor-tapered Studio Trigger smear crescents orbiting the geometric shockwave
        for ci_b2 in range(3):
            a0_b2 = ci_b2 * (math.tau / 3.0) - 0.18 + b2_u * 0.55
            parts.append(
                _trigger_smear_crescent_svg(
                    0.0, 0.0, ring_r * (1.14 + 0.07 * (ci_b2 % 2)), a0_b2, a0_b2 + 1.05,
                    8.0 * sc * inten, sc=sc, core_col=IVORY_CORE, mid_col=SAFFRON_GOLD,
                    ink=INK_WARM_DARK, opacity=0.95,
                )
            )

        # Sharp 16-point negative-space ivory burst backing + 8-point Trigger star-glint
        burst_r = [ring_r * (0.98 if k % 2 == 0 else 0.56) for k in range(16)]
        d_geo = _concave_star_path_d(0.0, 0.0, burst_r, ring_r * 0.22, rot_deg=11.0 + b2_u * 18.0)
        parts.append(
            f'<path d="{d_geo}" fill="{IVORY_CORE}" stroke="{INK_SEPIA_CHARCOAL}" '
            f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="miter" opacity="0.96"/>'
        )
        parts.append(
            _trigger_star_glint_svg(
                0.0, 0.0, ring_r * 1.06, rot_deg=11.0 + b2_u * 18.0, points=8, sc=sc * inten,
                opacity=0.99, ink=INK_WARM_DARK, spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=True,
            )
        )
        for gi_b2 in range(4):
            ga_b2 = gi_b2 * (math.tau / 4.0) + 0.52 + b2_u * 0.3
            gx_b2 = math.cos(ga_b2) * ring_r * 1.08
            gy_b2 = math.sin(ga_b2) * ring_r * 1.08
            parts.append(
                _trigger_star_glint_svg(
                    gx_b2, gy_b2, ring_r * 0.24, rot_deg=math.degrees(ga_b2), points=4,
                    sc=sc * 0.85, opacity=0.94, ink=INK_WARM_DARK,
                    spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=False,
                )
            )

        # Painterly sumi-ink splatters & glowing embers bursting from impact
        for si in range(18):
            ang = _hash01(si, 457) * math.tau
            rad_s = ring_r * (0.78 + 1.32 * _hash01(si, 461))
            sx = math.cos(ang) * rad_s
            sy = math.sin(ang) * rad_s
            col_s = INK_SEPIA_CHARCOAL if si % 3 != 0 else (CRIMSON_VERMILION if si % 2 == 0 else AMBER_GOLD)
            parts.append(
                _splatter_mote_svg(sx, sy, (2.6 + 4.2 * _hash01(si, 463)) * sc, math.degrees(ang),
                                   fill=col_s, ink=INK_SEPIA_CHARCOAL, opacity=0.90, stretch=2.4)
            )
        parts.append("</g>")

    else:
        # Beat 3: Crisp receding geometric shockwave & tapered warm-sepia speed needles
        b3_u = _clamp01((p - 0.68) / 0.32)
        fade = (1.0 - b3_u) ** 1.35 * inten
        parts.append(f'<g transform="translate({_fmt(cxf)},{_fmt(cyf)}) scale({_fmt(vsx)},{_fmt(vsy)})">')
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(max_r * (0.55 + 0.38 * b3_u))}" '
            f'fill="url(#{u}_core_glow)" opacity="{_fmt(_clamp(fade * 0.65, 0.0, 0.72))}"/>'
        )
        ring1 = (160.0 + 290.0 * b3_u) * inten * sc
        # Hard-edged receding annular geometric ring fragments
        for wi in range(10):
            a0 = (wi / 10.0) * math.tau + b3_u * 0.50
            w_pts = _annular_wedge_pts(0.0, 0.0, ring1 * 0.96, ring1 * 1.04, a0, a0 + math.tau / 22.0, steps=6)
            parts.append(
                f'<polygon points="{_pts_str(w_pts)}" fill="{INK_SEPIA_CHARCOAL if wi % 2 == 0 else IVORY_CORE}" '
                f'opacity="{_fmt(_clamp(fade * 0.86, 0.0, 0.90))}"/>'
            )
        for i in range(26):
            ang = (i / 26.0) * math.tau + 0.2
            r0 = ring1 * (0.84 + 0.36 * _hash01(i, 503))
            r1 = max_r * 1.06
            n_pts = _tapered_needle_pts(
                math.cos(ang) * r1, math.sin(ang) * r1,
                math.cos(ang) * r0, math.sin(ang) * r0,
                (2.6 + 2.8 * _hash01(i, 509)) * sc, belly_u=0.22,
            )
            parts.append(
                f'<polygon points="{_pts_str(n_pts)}" fill="{INK_SEPIA_CHARCOAL}" '
                f'opacity="{_fmt(_clamp(fade * 0.70, 0.0, 0.80))}"/>'
            )
        for si in range(16):
            ang = _hash01(si, 521) * math.tau
            rad_s = ring1 * (0.38 + 0.92 * _hash01(si, 523))
            sx = math.cos(ang) * rad_s
            sy = math.sin(ang) * rad_s
            parts.append(
                _splatter_mote_svg(sx, sy, (2.4 + 3.4 * _hash01(si, 541)) * sc, math.degrees(ang),
                                   fill=IVORY_CORE if si % 2 == 0 else AMBER_GOLD, ink=INK_SEPIA_CHARCOAL,
                                   opacity=_clamp(fade * 0.92, 0.0, 0.95), stretch=2.2)
            )
        parts.append(
            _trigger_star_glint_svg(
                0.0, 0.0, ring1 * 0.48, rot_deg=22.0 + b3_u * 25.0, points=4, sc=sc,
                opacity=_clamp(fade * 0.94, 0.0, 0.96), ink=INK_WARM_DARK,
                spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=False,
            )
        )
        parts.append("</g>")

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4. KANEDA LIGHT TRAILS (AKIRA-INSPIRED LUMINOUS RIBBONS)
# ---------------------------------------------------------------------------

def _cubic_bezier(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    mt = 1.0 - t
    mt2 = mt * mt
    t2 = t * t
    x = mt2 * mt * p0[0] + 3.0 * mt2 * t * p1[0] + 3.0 * mt * t2 * p2[0] + t2 * t * p3[0]
    y = mt2 * mt * p0[1] + 3.0 * mt2 * t * p1[1] + 3.0 * mt * t2 * p2[1] + t2 * t * p3[1]
    return x, y


def _build_ribbon_polygon(
    pts: Sequence[Tuple[float, float]],
    head_half_w: float,
    tail_half_w: float = 0.6,
) -> List[Tuple[float, float]]:
    """Build a tapered ribbon polygon along a sampled curve from tail (0) to head (1)."""
    n = len(pts)
    if n < 2:
        return []
    left_side: List[Tuple[float, float]] = []
    right_side: List[Tuple[float, float]] = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        if i == 0:
            dx = pts[1][0] - x
            dy = pts[1][1] - y
        elif i == n - 1:
            dx = x - pts[i - 1][0]
            dy = y - pts[i - 1][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        seg_l = math.hypot(dx, dy)
        if seg_l < 1e-6:
            nx, ny = 0.0, -1.0
        else:
            nx, ny = -dy / seg_l, dx / seg_l
        # Sleek Akira taper: razor tail -> swelling luminous body -> slightly rounded bright head
        w_prof = tail_half_w + (head_half_w - tail_half_w) * (u ** 0.85)
        if u > 0.92:
            w_prof *= 1.0 - 0.28 * ((u - 0.92) / 0.08)
        left_side.append((x + nx * w_prof, y + ny * w_prof))
        right_side.append((x - nx * w_prof, y - ny * w_prof))
    right_side.reverse()
    return left_side + right_side


def kaneda_light_trails(
    w: int = 1280,
    h: int = 720,
    start_xy: Tuple[float, float] = (180.0, 500.0),
    end_xy: Tuple[float, float] = (1100.0, 220.0),
    phase: float = 0.5,
    ribbons: int = 5,
    style: str = "divine_gold",
    uid: Optional[str] = None,
    view: str = "3/4",
    boil_hz: float = 12.0,
    facing: int = 1,
) -> str:
    """Akira / Kaneda-inspired sweeping curved luminous ribbon trails (v64 upgraded).

    Supports `view` in ("front", "3/4", "side"). Features 12 Hz on-twos hand-drawn
    ribbon boil, variable-weight warm-sepia calligraphic ink taper envelopes,
    3-layer luminous ribbons (#faf2dc core -> gold/saffron mid -> vermilion rim),
    intertwined gossamer strands, dynamic tapered ink speed-whiskers, and Trigger
    star-glint head flares.
    """
    u = _next_uid(uid, "kaneda")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    sx, sy = _safe_xy(start_xy, wf * 0.14, hf * 0.70)
    ex, ey = _safe_xy(end_xy, wf * 0.86, hf * 0.30)
    if int(facing) < 0 and sx < ex:
        mid_x = 0.5 * (sx + ex)
        sx, ex = 2.0 * mid_x - sx, 2.0 * mid_x - ex
    p = _clamp01(_fin(phase, 0.5))
    n_rib = _fin_int(ribbons, 5, 1, 24)
    v = _norm_view(view, "3/4")
    tick = _boil_tick(p, boil_hz=boil_hz)
    pal = KANEDA_STYLES.get(str(style).lower(), KANEDA_STYLES["divine_gold"])

    vx = ex - sx
    vy = ey - sy
    span = math.hypot(vx, vy)
    if span < 8.0:
        vx, vy, span = 320.0, -120.0, math.hypot(320.0, -120.0)
        ex, ey = sx + vx, sy + vy
    nx = -vy / span
    ny = vx / span
    sc = min(wf / 1280.0, hf / 720.0)
    fan_mult = 1.20 if v == "front" else (0.76 if v == "side" else 1.0)

    t_head = _clamp(0.22 + 0.78 * _ease_out_cubic(min(1.0, p * 1.25)), 0.18, 1.0)
    t_tail = _clamp(max(0.0, (p - 0.38) / 0.62) * 0.65, 0.0, max(0.0, t_head - 0.16))
    fade = 1.0 if p < 0.84 else _clamp01((1.0 - p) / 0.16)

    band_cycle = (pal["band_a"], pal["band_b"], pal["band_c"])

    parts: List[str] = [
        f'<g id="{u}_root" data-sakuga-fx="kaneda_light_trails" data-view="{v}" data-boil-tick="{tick}" opacity="{_fmt(fade)}">',
        "<defs>",
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath>',
        f'<linearGradient id="{u}_glow_grad" x1="{_fmt(sx)}" y1="{_fmt(sy)}" '
        f'x2="{_fmt(ex)}" y2="{_fmt(ey)}" gradientUnits="userSpaceOnUse">',
        f'<stop offset="0%" stop-color="{pal["band_c"]}" stop-opacity="0.06"/>',
        f'<stop offset="38%" stop-color="{pal["band_a"]}" stop-opacity="0.56"/>',
        f'<stop offset="78%" stop-color="{pal["glow"]}" stop-opacity="0.82"/>',
        f'<stop offset="100%" stop-color="{IVORY_CORE}" stop-opacity="0.96"/>',
        "</linearGradient>",
        f'<radialGradient id="{u}_flare_grad" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="1.0"/>',
        f'<stop offset="38%" stop-color="{pal["core"]}" stop-opacity="0.78"/>',
        f'<stop offset="72%" stop-color="{pal["glow"]}" stop-opacity="0.34"/>',
        f'<stop offset="100%" stop-color="{pal["band_c"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_clip)">',
    ]

    head_tips: List[Tuple[float, float, float, float, bool]] = []
    boil_phase = (tick % 12) * 0.62

    for ri in range(n_rib):
        frac = 0.0 if n_rib == 1 else (ri / float(n_rib - 1)) - 0.5
        lat_start = frac * min(44.0, span * 0.055) * fan_mult
        lat_mid = frac * min(195.0, span * 0.23) * fan_mult
        lat_end = frac * min(135.0, span * 0.16) * fan_mult
        curve_sway = (0.28 + 0.14 * frac) * span * fan_mult

        p0 = (sx + nx * lat_start, sy + ny * lat_start)
        p1 = (
            sx + vx * 0.30 + nx * (lat_mid + curve_sway),
            sy + vy * 0.30 + ny * (lat_mid + curve_sway),
        )
        p2 = (
            sx + vx * 0.72 + nx * (lat_end - curve_sway * 0.48),
            sy + vy * 0.72 + ny * (lat_end - curve_sway * 0.48),
        )
        p3 = (ex + nx * lat_end * 0.92, ey + ny * lat_end * 0.92)

        stagger = abs(frac) * 0.16 + (_hash01(ri, 587) - 0.5) * 0.05
        r_head = _clamp(t_head - stagger, 0.18, 1.0)
        r_tail = _clamp(t_tail + abs(frac) * 0.06, 0.0, max(0.0, r_head - 0.18))

        samples = 36
        curve_pts: List[Tuple[float, float]] = []
        braid_pts: List[Tuple[float, float]] = []
        for k in range(samples + 1):
            uk = k / float(samples)
            tk = r_tail + (r_head - r_tail) * uk
            bx, by = _cubic_bezier(p0, p1, p2, p3, tk)
            # 12 Hz on-twos stepped harmonic velocity flutter
            flutter = math.sin(uk * math.tau * 1.5 + ri * 1.1 + boil_phase) * (4.8 * uk * (1.0 - 0.38 * uk)) * sc
            curve_pts.append((bx + nx * flutter, by + ny * flutter))
            braid_off = math.sin(uk * math.tau * 2.2 + ri * 1.9 + boil_phase * 1.3) * (12.5 * (0.25 + 0.75 * uk)) * sc
            braid_pts.append((bx + nx * braid_off, by + ny * braid_off))

        is_hero = abs(frac) < 0.22
        body_hw = (13.8 if is_hero else 7.6) * (1.0 - 0.16 * abs(frac)) * max(0.65, sc)
        ink_hw = body_hw * 1.62
        rim_hw = body_hw * 1.38
        glow_hw = body_hw * 2.75
        core_hw = body_hw * 0.48
        band_col = SAFFRON_GOLD if is_hero else band_cycle[ri % len(band_cycle)]

        # 1. Wide feathered outer warm-gold/vermilion aura halo
        glow_poly = _build_ribbon_polygon(curve_pts, glow_hw, 1.0)
        parts.append(
            f'<polygon points="{_pts_str(glow_poly)}" fill="url(#{u}_glow_grad)" opacity="0.54"/>'
        )
        # 2. Variable-weight calligraphic warm-sepia ink taper envelope (12 Hz boil)
        ink_poly = _build_variable_ink_ribbon_polygon(
            curve_pts, ink_hw, tail_half_w=0.35, shadow_bias=0.42 if is_hero else 0.34,
            boil_tick=tick + ri, boil_amp=(1.8 if is_hero else 1.2) * max(0.65, sc),
        )
        parts.append(
            f'<polygon points="{_pts_str(ink_poly)}" fill="{INK_SEPIA_CHARCOAL}" opacity="0.94"/>'
        )
        # 3. Vermilion / deep-crimson outer ribbon nested inside variable-weight sepia ink taper
        rim_poly = _build_ribbon_polygon(curve_pts, rim_hw, 0.55)
        parts.append(
            f'<polygon points="{_pts_str(rim_poly)}" fill="{pal["band_c"]}" opacity="0.92"/>'
        )
        # 4. Warm-gold / saffron mid-ribbon
        body_poly = _build_ribbon_polygon(curve_pts, body_hw, 0.42)
        parts.append(
            f'<polygon points="{_pts_str(body_poly)}" fill="{band_col}" opacity="0.96"/>'
        )
        # 5. Blazing warm-ivory (#faf2dc) razor-tapered core filament
        core_poly = _build_ribbon_polygon(curve_pts, core_hw, 0.25)
        parts.append(
            f'<polygon points="{_pts_str(core_poly)}" fill="{IVORY_CORE}" opacity="0.99"/>'
        )
        # 6. Secondary intertwined gossamer light-strand braiding along the velocity arc
        gossamer_poly = _build_ribbon_polygon(braid_pts, max(1.8, body_hw * 0.24), 0.22)
        parts.append(
            f'<polygon points="{_pts_str(gossamer_poly)}" '
            f'fill="{IVORY_CORE if ri % 2 == 0 else SAFFRON_GOLD}" opacity="0.80"/>'
        )

        h_dx = curve_pts[-1][0] - curve_pts[-2][0]
        h_dy = curve_pts[-1][1] - curve_pts[-2][1]
        h_ang = math.degrees(math.atan2(h_dy, h_dx))
        head_tips.append((curve_pts[-1][0], curve_pts[-1][1], body_hw, h_ang, is_hero))

        # 7. Trailing ember flecks & 12 Hz boiling calligraphic sepia ink speed-whiskers
        for si in range(8):
            bj_k = _boil_jitter(ri * 13 + si, tick, seed=631)
            u_wake = _clamp(0.12 + 0.82 * _hash01(ri * 13 + si, 601) + bj_k * 0.03, 0.06, 0.96)
            idx_s = max(2, min(samples, int(u_wake * samples)))
            mx, my = curve_pts[idx_s]
            tdx = curve_pts[idx_s][0] - curve_pts[idx_s - 1][0]
            tdy = curve_pts[idx_s][1] - curve_pts[idx_s - 1][1]
            t_len = max(1e-4, math.hypot(tdx, tdy))
            t_ang = math.degrees(math.atan2(tdy, tdx))
            off_s = (_hash01(ri * 17 + si, 607) - 0.5) * body_hw * 7.2 + bj_k * 3.5 * sc
            mx += nx * off_s
            my += ny * off_s
            sr = (2.2 + 3.2 * _hash01(ri * 19 + si, 613)) * (0.48 + 0.65 * u_wake) * max(0.65, sc)
            if si % 3 == 2:
                n_len = (22.0 + 32.0 * _hash01(ri * 23 + si, 619)) * max(0.65, sc)
                ux_t, uy_t = tdx / t_len, tdy / t_len
                n_pts = _tapered_needle_pts(
                    mx - ux_t * n_len * 0.62, my - uy_t * n_len * 0.62,
                    mx + ux_t * n_len * 0.38, my + uy_t * n_len * 0.38,
                    max(1.0, sr * 0.68), belly_u=0.28,
                )
                n_col = INK_SEPIA_CHARCOAL if si % 2 == 0 else IVORY_CORE
                parts.append(
                    f'<polygon points="{_pts_str(n_pts)}" fill="{n_col}" '
                    f'opacity="{_fmt(0.86 * (0.4 + 0.6 * u_wake))}"/>'
                )
            else:
                col_s = IVORY_CORE if si % 3 == 0 else (SAFFRON_GOLD if si % 3 == 1 else pal["band_a"])
                parts.append(
                    _splatter_mote_svg(mx, my, sr, t_ang, fill=col_s, ink=INK_WARM_DARK,
                                       opacity=0.88 * (0.35 + 0.65 * u_wake), stretch=2.4)
                )

    # 8. Luminous head flares + Studio Trigger 8-point (hero) & 4-point (secondary) star-glints
    for hx, hy, b_hw, h_ang, is_hero in head_tips:
        fl_r = b_hw * (3.6 if is_hero else 2.8)
        parts.append(
            f'<circle cx="{_fmt(hx)}" cy="{_fmt(hy)}" r="{_fmt(fl_r)}" '
            f'fill="url(#{u}_flare_grad)" opacity="0.90"/>'
        )
        parts.append(
            _trigger_star_glint_svg(
                hx, hy, fl_r * (1.28 if is_hero else 0.96), rot_deg=h_ang * 0.25 + (tick % 4) * 3.0,
                points=(8 if is_hero else 4), sc=max(0.65, sc), opacity=0.96,
                ink=INK_WARM_DARK, spike_col=SAFFRON_GOLD, core_col=IVORY_CORE,
                with_ring=is_hero,
            )
        )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. DOMAIN MANDALA EXPANSION (SACRED YANTRA & LOTUS BARRIER)
# ---------------------------------------------------------------------------

def domain_mandala_expansion(
    w: int = 1280,
    h: int = 720,
    cx: float = 640.0,
    cy: float = 360.0,
    phase: float = 0.5,
    style: str = "vedic_gold",
    uid: Optional[str] = None,
    view: str = "front",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.44,
) -> str:
    """Expanding sacred geometric yantra/lotus domain barrier (v64 upgraded).

    Supports `view` in ("front", "3/4", "side") and `face_safe=True` (default),
    carving a crisp luminous center face-clearance pocket (prabhamandala halo
    frame) so deity faces stay 100% unobstructed while the lotus collar,
    annular Shatkona/Bhupura yantra, rising energy pillars, and Trigger glints
    radiate cleanly around the perimeter.
    """
    u = _next_uid(uid, "mandala")
    wf = float(_fin_int(w, 1280, 64, 8192))
    hf = float(_fin_int(h, 720, 64, 8192))
    cxf = _fin(cx, wf * 0.5)
    cyf = _fin(cy, hf * 0.5)
    p = _clamp01(_fin(phase, 0.5))
    v = _norm_view(view, "front")
    clear_ratio = _clamp(_fin(face_clearance_ratio, 0.44), 0.24, 0.62)
    pal = MANDALA_STYLES.get(str(style).lower(), MANDALA_STYLES["vedic_gold"])
    sc = min(wf / 1280.0, hf / 720.0)
    vsx = 1.0 if v == "front" else (0.76 if v == "side" else 0.92)

    bloom = _ease_out_cubic(p)
    base_r = min(wf, hf) * (0.16 + 0.31 * bloom)
    clear_r = base_r * clear_ratio
    rot_cw = p * 54.0
    rot_ccw = -p * 72.0
    fade = 1.0 if p < 0.88 else _clamp01((1.0 - p) / 0.12) * 0.65 + 0.35

    # Hollow prabhamandala dome gradient when face_safe=True: 0%..32% completely clear!
    if face_safe:
        dome_stops = (
            f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="28%" stop-color="{IVORY_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="38%" stop-color="{IVORY_CORE}" stop-opacity="0.34"/>'
            f'<stop offset="52%" stop-color="{pal["dome_mid"]}" stop-opacity="0.32"/>'
            f'<stop offset="80%" stop-color="{pal["ring_secondary"]}" stop-opacity="0.24"/>'
            f'<stop offset="100%" stop-color="{pal["dome_out"]}" stop-opacity="0.0"/>'
        )
    else:
        dome_stops = (
            f'<stop offset="0%" stop-color="{IVORY_CORE}" stop-opacity="0.62"/>'
            f'<stop offset="45%" stop-color="{pal["dome_mid"]}" stop-opacity="0.34"/>'
            f'<stop offset="78%" stop-color="{pal["ring_secondary"]}" stop-opacity="0.28"/>'
            f'<stop offset="100%" stop-color="{pal["dome_out"]}" stop-opacity="0.0"/>'
        )

    parts: List[str] = [
        f'<g id="{u}_root" data-sakuga-fx="domain_mandala_expansion" data-view="{v}" '
        f'data-face-safe="{"true" if face_safe else "false"}" opacity="{_fmt(fade)}">',
        "<defs>",
        f'<clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(wf)}" height="{_fmt(hf)}"/></clipPath>',
        f'<radialGradient id="{u}_dome_grad" cx="50%" cy="50%" r="50%">{dome_stops}</radialGradient>',
        f'<radialGradient id="{u}_shock_halo" cx="50%" cy="50%" r="50%">',
        f'<stop offset="68%" stop-color="{pal["dome_mid"]}" stop-opacity="0.0"/>',
        f'<stop offset="84%" stop-color="{IVORY_CORE}" stop-opacity="0.48"/>',
        f'<stop offset="92%" stop-color="{pal["ring_secondary"]}" stop-opacity="0.36"/>',
        f'<stop offset="100%" stop-color="{pal["dome_out"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        f'<radialGradient id="{u}_pocket_rim" cx="50%" cy="50%" r="50%">',
        f'<stop offset="64%" stop-color="{IVORY_CORE}" stop-opacity="0.0"/>',
        f'<stop offset="84%" stop-color="{IVORY_CORE}" stop-opacity="0.54"/>',
        f'<stop offset="94%" stop-color="{pal["ring_primary"]}" stop-opacity="0.30"/>',
        f'<stop offset="100%" stop-color="{pal["dome_out"]}" stop-opacity="0.0"/>',
        "</radialGradient>",
        f'<linearGradient id="{u}_pillar_grad" x1="0%" y1="100%" x2="0%" y2="0%">',
        f'<stop offset="0%" stop-color="{pal["pillar_edge"]}" stop-opacity="0.0"/>',
        f'<stop offset="24%" stop-color="{pal["pillar_edge"]}" stop-opacity="0.68"/>',
        f'<stop offset="62%" stop-color="{IVORY_CORE}" stop-opacity="0.88"/>',
        f'<stop offset="100%" stop-color="{IVORY_CORE}" stop-opacity="0.0"/>',
        "</linearGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_clip)">',
        f'<g transform="translate({_fmt(cxf)},{_fmt(cyf)}) scale({_fmt(vsx)},1.00)">',
    ]

    # 1. Feathered outer aura burst & curved shockwave ring (hollow over center when face_safe=True)
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r * 1.42)}" fill="url(#{u}_dome_grad)"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r * 1.24)}" fill="url(#{u}_shock_halo)"/>'
    )

    # 2. Tapered radial divine light needles bursting beyond the barrier
    for ni in range(18):
        ang = (ni / 18.0) * math.tau + p * 0.65
        r0 = base_r * (0.96 if ni % 2 == 0 else 1.04)
        r1 = base_r * (1.32 + 0.24 * _hash01(ni, 703))
        n_pts = _tapered_needle_pts(
            math.cos(ang) * r0, math.sin(ang) * r0,
            math.cos(ang) * r1, math.sin(ang) * r1,
            (4.2 if ni % 2 == 0 else 2.2) * sc, belly_u=0.20,
        )
        parts.append(
            f'<polygon points="{_pts_str(n_pts)}" fill="{IVORY_CORE if ni % 2 == 0 else pal["ring_primary"]}" '
            f'opacity="{_fmt(0.76 if ni % 2 == 0 else 0.58)}"/>'
        )

    # 3. Tapered rising energy light-shaft pillars around the domain perimeter (face-lane safe)
    n_pillars = 10
    for pi in range(n_pillars):
        ang = (pi / float(n_pillars)) * math.tau + 0.25
        px_loc = math.cos(ang) * base_r * (0.86 + 0.20 * _hash01(pi, 701))
        if face_safe and abs(px_loc) < clear_r * 1.08:
            px_loc = (clear_r * 1.12) * (1.0 if px_loc >= 0.0 else -1.0)
        py_base = math.sin(ang) * base_r * 0.56 + base_r * 0.34
        p_h = base_r * (0.86 + 0.65 * _hash01(pi, 709)) * (0.45 + 0.55 * bloom)
        p_w = (10.0 + 14.0 * _hash01(pi, 719)) * (0.7 + 0.3 * bloom) * max(0.6, sc)
        shaft_pts = [
            (px_loc - p_w * 0.52, py_base),
            (px_loc - p_w * 0.14, py_base - p_h),
            (px_loc + p_w * 0.14, py_base - p_h),
            (px_loc + p_w * 0.52, py_base),
        ]
        parts.append(
            f'<polygon points="{_pts_str(shaft_pts)}" fill="url(#{u}_pillar_grad)" opacity="0.80"/>'
        )
        core_needle = _tapered_needle_pts(px_loc, py_base - p_h * 0.08, px_loc, py_base - p_h * 0.94, max(1.4, p_w * 0.18), belly_u=0.25)
        parts.append(
            f'<polygon points="{_pts_str(core_needle)}" fill="{IVORY_CORE}" opacity="0.88"/>'
        )

    # 4. Outer calligraphic barrier rings (3-layer luminosity)
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r)}" '
        f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(6.0 * max(0.65, sc))}" opacity="0.90"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r)}" '
        f'fill="none" stroke="{pal["ring_primary"]}" stroke-width="{_fmt(3.2 * max(0.65, sc))}"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r)}" '
        f'fill="none" stroke="{IVORY_CORE}" stroke-width="{_fmt(1.3 * max(0.65, sc))}" opacity="0.88"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(base_r * 0.91)}" '
        f'fill="none" stroke="{pal["ring_secondary"]}" stroke-width="{_fmt(2.2 * max(0.65, sc))}" '
        f'stroke-dasharray="16 8 4 8"/>'
    )

    # 5. Rotating outer astronomical tick band & 12-petal undulating lotus collar
    parts.append(f'<g transform="rotate({_fmt(rot_cw)})">')
    for ti in range(36):
        ta = (ti / 36.0) * math.tau
        r0 = base_r * (0.91 if ti % 3 == 0 else 0.94)
        r1 = base_r * 1.0
        parts.append(
            f'<line x1="{_fmt(math.cos(ta) * r0)}" y1="{_fmt(math.sin(ta) * r0)}" '
            f'x2="{_fmt(math.cos(ta) * r1)}" y2="{_fmt(math.sin(ta) * r1)}" '
            f'stroke="{pal["ink"]}" stroke-width="{_fmt((2.2 if ti % 3 == 0 else 1.2) * max(0.65, sc))}" '
            f'stroke-linecap="round" opacity="0.84"/>'
        )

    r_lotus_in = max(clear_r * 1.24, base_r * 0.62) if face_safe else base_r * 0.62
    r_lotus_out = base_r * 0.91
    for li in range(12):
        la = (li / 12.0) * math.tau
        da = math.tau / 26.0
        p_l = (math.cos(la - da) * r_lotus_in, math.sin(la - da) * r_lotus_in)
        p_r = (math.cos(la + da) * r_lotus_in, math.sin(la + da) * r_lotus_in)
        p_tip = (math.cos(la) * r_lotus_out, math.sin(la) * r_lotus_out)
        c_l = (math.cos(la - da * 1.15) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.58),
               math.sin(la - da * 1.15) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.58))
        c_r = (math.cos(la + da * 1.15) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.58),
               math.sin(la + da * 1.15) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.58))
        fill_p = pal["petal_fill"] if li % 2 == 0 else pal["petal_shade"]
        parts.append(
            f'<path d="M {_fmt(p_l[0])},{_fmt(p_l[1])} Q {_fmt(c_l[0])},{_fmt(c_l[1])} '
            f'{_fmt(p_tip[0])},{_fmt(p_tip[1])} Q {_fmt(c_r[0])},{_fmt(c_r[1])} '
            f'{_fmt(p_r[0])},{_fmt(p_r[1])} Z" fill="{fill_p}" '
            f'stroke="{pal["ink"]}" stroke-width="{_fmt(1.8 * max(0.65, sc))}" opacity="0.88"/>'
        )
        p_mid = (math.cos(la) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.78),
                 math.sin(la) * (r_lotus_in + (r_lotus_out - r_lotus_in) * 0.78))
        parts.append(
            f'<line x1="{_fmt(math.cos(la) * r_lotus_in * 1.05)}" y1="{_fmt(math.sin(la) * r_lotus_in * 1.05)}" '
            f'x2="{_fmt(p_mid[0])}" y2="{_fmt(p_mid[1])}" '
            f'stroke="{IVORY_CORE}" stroke-width="{_fmt(1.4 * max(0.65, sc))}" stroke-linecap="round" opacity="0.84"/>'
        )
    parts.append("</g>")

    # 6. Counter-rotating inner sacred yantra collar
    parts.append(f'<g transform="rotate({_fmt(rot_ccw)})">')
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r_lotus_in)}" fill="none" '
        f'stroke="{pal["ink"]}" stroke-width="{_fmt(3.6 * max(0.65, sc))}"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(r_lotus_in)}" fill="none" '
        f'stroke="{IVORY_CORE}" stroke-width="{_fmt(1.8 * max(0.65, sc))}"/>'
    )

    if face_safe:
        # Face-Safe Annular Yantra Collar: sacred 8-point Shatkona/Bhupura chevrons & luminous
        # prabhamandala framing ring strictly outside clear_r so deity face stays 100% crisp!
        r_y_in = clear_r * 1.03
        r_y_out = r_lotus_in * 0.99
        for yi in range(8):
            ya = (yi / 8.0) * math.tau
            da = math.tau / 18.0
            p_base_l = (math.cos(ya - da) * r_y_in, math.sin(ya - da) * r_y_in)
            p_base_r = (math.cos(ya + da) * r_y_in, math.sin(ya + da) * r_y_in)
            p_apex = (math.cos(ya) * r_y_out, math.sin(ya) * r_y_out)
            tri_col = pal["ring_primary"] if yi % 2 == 0 else pal["ring_secondary"]
            parts.append(
                f'<polyline points="{_pts_str([p_base_l, p_apex, p_base_r])}" fill="none" '
                f'stroke="{pal["ink"]}" stroke-width="{_fmt(3.8 * max(0.65, sc))}" stroke-linejoin="round" stroke-linecap="round"/>'
            )
            parts.append(
                f'<polyline points="{_pts_str([p_base_l, p_apex, p_base_r])}" fill="none" '
                f'stroke="{tri_col}" stroke-width="{_fmt(2.0 * max(0.65, sc))}" stroke-linejoin="round" stroke-linecap="round"/>'
            )
            # Sacred gold bead at each chevron apex
            parts.append(
                f'<circle cx="{_fmt(p_apex[0])}" cy="{_fmt(p_apex[1])}" r="{_fmt(3.2 * max(0.65, sc))}" '
                f'fill="{IVORY_CORE}" stroke="{pal["ink"]}" stroke-width="{_fmt(1.2 * max(0.65, sc))}"/>'
            )

        # Luminous Face-Clearance Pocket Rim (prabhamandala frame — zero fill inside clear_r!)
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(clear_r * 1.18)}" fill="url(#{u}_pocket_rim)"/>'
        )
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(clear_r)}" fill="none" '
            f'stroke="{pal["ink"]}" stroke-width="{_fmt(3.2 * max(0.65, sc))}" opacity="0.72"/>'
        )
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(clear_r)}" fill="none" '
            f'stroke="{IVORY_CORE}" stroke-width="{_fmt(1.8 * max(0.65, sc))}" opacity="0.96"/>'
        )
        # Cardinal 4-point Trigger glints perched on the face-clearance perimeter
        for gi in range(4):
            ga = gi * (math.tau / 4.0)
            gx = math.cos(ga) * clear_r * 1.04
            gy = math.sin(ga) * clear_r * 1.04
            parts.append(
                _trigger_star_glint_svg(
                    gx, gy, base_r * 0.11, rot_deg=math.degrees(ga), points=4,
                    sc=max(0.60, sc * 0.85), opacity=0.92, ink=INK_WARM_DARK,
                    spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=False,
                )
            )
    else:
        # Classic full closed Bhupura + Shatkona + central Bindu (when face_safe=False)
        sq_h = base_r * 0.43
        for rot_sq in (0.0, 45.0):
            parts.append(
                f'<rect x="{_fmt(-sq_h)}" y="{_fmt(-sq_h)}" width="{_fmt(sq_h * 2.0)}" '
                f'height="{_fmt(sq_h * 2.0)}" transform="rotate({_fmt(rot_sq)})" '
                f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(3.4 * max(0.65, sc))}" opacity="0.84"/>'
            )
            parts.append(
                f'<rect x="{_fmt(-sq_h)}" y="{_fmt(-sq_h)}" width="{_fmt(sq_h * 2.0)}" '
                f'height="{_fmt(sq_h * 2.0)}" transform="rotate({_fmt(rot_sq)})" '
                f'fill="none" stroke="{pal["ring_primary"]}" stroke-width="{_fmt(1.7 * max(0.65, sc))}" opacity="0.94"/>'
            )

        tri_r = base_r * 0.48
        for tri_off, tri_col in ((-90.0, pal["ring_primary"]), (90.0, pal["ring_secondary"])):
            t_pts = [
                (math.cos(math.radians(tri_off + k * 120.0)) * tri_r,
                 math.sin(math.radians(tri_off + k * 120.0)) * tri_r)
                for k in range(3)
            ]
            parts.append(
                f'<polygon points="{_pts_str(t_pts)}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{_fmt(4.2 * max(0.65, sc))}" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<polygon points="{_pts_str(t_pts)}" fill="none" stroke="{tri_col}" '
                f'stroke-width="{_fmt(2.2 * max(0.65, sc))}" stroke-linejoin="round"/>'
            )

        parts.append(
            _trigger_star_glint_svg(
                0.0, 0.0, base_r * 0.26, rot_deg=rot_cw * 0.5, points=8,
                sc=max(0.65, sc), opacity=0.92, ink=INK_WARM_DARK,
                spike_col=SAFFRON_GOLD, core_col=IVORY_CORE, with_ring=False,
            )
        )
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(base_r * 0.13)}" fill="{IVORY_CORE}" '
            f'stroke="{INK_WARM_DARK}" stroke-width="{_fmt(2.2 * max(0.65, sc))}"/>'
        )
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(base_r * 0.05)}" fill="{pal["ring_secondary"]}"/>'
        )

    parts.append("</g>")

    # 7. Sacred 4-point mantra sparks & rising glowing ember motes (kept outside face pocket when face_safe=True)
    for mi in range(24):
        ang = _hash01(mi, 751) * math.tau
        min_frac = (clear_ratio * 1.15) if face_safe else 0.28
        rad_m = base_r * (min_frac + (1.38 - min_frac) * _hash01(mi, 757))
        mx = math.cos(ang) * rad_m
        my = math.sin(ang) * rad_m - p * (28.0 + 38.0 * _hash01(mi, 761)) * max(0.6, sc)
        if face_safe and math.hypot(mx, my) < clear_r * 1.06:
            d_m = max(1e-3, math.hypot(mx, my))
            mx = (mx / d_m) * clear_r * 1.10
            my = (my / d_m) * clear_r * 1.10
        mr = (2.6 + 4.4 * _hash01(mi, 769)) * max(0.65, sc)
        if mi % 3 == 0:
            sp_pts = _spark_star4_pts(mx, my, mr * 2.1, mr * 0.55, rot_deg=mi * 15.0 + p * 60.0)
            parts.append(
                f'<polygon points="{_pts_str(sp_pts)}" fill="{IVORY_CORE}" '
                f'stroke="{pal["ring_primary"]}" stroke-width="0.9" opacity="0.92"/>'
            )
        else:
            parts.append(
                _splatter_mote_svg(mx, my, mr * 0.85, -90.0 + (_hash01(mi, 773) - 0.5) * 30.0,
                                   fill=pal["ember"] if mi % 2 == 0 else pal["ring_primary"],
                                   ink=pal["ink"], opacity=0.88, stretch=1.8)
            )

    parts.append("</g></g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. 5-PANEL SAKUGA FX SHOWCASE CATALOG SHEET
# ---------------------------------------------------------------------------

def render_sakuga_fx_catalog_sheet(width: int = 1920, height: int = 1080) -> str:
    """Render a crisp 5-panel showcase SVG displaying all 5 Kit v30.0.0 Sakuga FX."""
    w = _fin_int(width, 1920, 640, 7680)
    h = _fin_int(height, 1080, 360, 4320)

    header_h = int(round(h * 0.115))
    pad = int(round(min(w, h) * 0.022))
    gap = int(round(min(w, h) * 0.018))
    body_h = h - header_h - pad * 2
    row1_h = int(round((body_h - gap) * 0.50))
    row2_h = body_h - gap - row1_h

    r1_w = int(round((w - pad * 2 - gap * 2) / 3.0))
    r2_w = int(round((w - pad * 2 - gap) / 2.0))

    y_row1 = header_h + pad
    y_row2 = y_row1 + row1_h + gap

    panels = [
        (
            pad, y_row1, r1_w, row1_h,
            "1. yutapon_debris_cubes",
            "2.5D Isometric Tumbling Cubes • Sandstone + Dust",
            "#efe2c6",
            yutapon_debris_cubes(1280, 720, 640.0, 500.0, phase=0.52, count=14, scale=1.05, style="sandstone"),
        ),
        (
            pad + r1_w + gap, y_row1, r1_w, row1_h,
            "2. ukiyoe_brushwork_slash",
            "Calligraphic Agni Flame &amp; Warm Indigo Jal Wave",
            "#2a1f45",
            ukiyoe_brushwork_slash(1280, 720, 460.0, 390.0, phase=0.52, element="agni_flame", angle_deg=-20.0, radius=210.0, scale=0.95)
            + ukiyoe_brushwork_slash(1280, 720, 860.0, 370.0, phase=0.55, element="jal_wave", angle_deg=155.0, radius=195.0, scale=0.92),
        ),
        (
            pad + (r1_w + gap) * 2, y_row1, r1_w, row1_h,
            "3. sakuga_polarity_impact_frame",
            "3-Beat High-Contrast Inversion (Warm Ivory + Sepia)",
            "#2e252c",
            sakuga_polarity_impact_frame(1280, 720, 640.0, 360.0, phase=0.50, intensity=1.0),
        ),
        (
            pad, y_row2, r2_w, row2_h,
            "4. kaneda_light_trails",
            "Akira-Inspired Sweeping Luminous Ribbons • Divine Gold",
            "#221638",
            kaneda_light_trails(1280, 720, (140.0, 540.0), (1140.0, 180.0), phase=0.56, ribbons=6, style="divine_gold"),
        ),
        (
            pad + r2_w + gap, y_row2, r2_w, row2_h,
            "5. domain_mandala_expansion",
            "Sacred Yantra &amp; Lotus Barrier • Rising Energy Pillars",
            "#2a1f45",
            domain_mandala_expansion(1280, 720, 640.0, 360.0, phase=0.58, style="vedic_gold"),
        ),
    ]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_WARM}"/>',
        # Header banner
        f'<rect x="0" y="0" width="{w}" height="{header_h}" fill="{INK_SEPIA_CHARCOAL}"/>',
        f'<rect x="0" y="{header_h - 6}" width="{w}" height="6" fill="{TEMPLE_GOLD}"/>',
        f'<text x="{pad + 8}" y="{int(header_h * 0.50)}" fill="{GLOW_IVORY}" '
        f'font-family="Georgia, serif" font-size="{int(header_h * 0.34)}" font-weight="bold">'
        'KIT v30.0.0 — SAKUGA ANIME FX STUDIO (WARM CRAYON PALETTE)</text>',
        f'<text x="{pad + 8}" y="{int(header_h * 0.78)}" fill="{PARCHMENT_AGED}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{int(header_h * 0.17)}">'
        '5 Researched Sakuga VFX • Warm Sepia-Charcoal (#2e252c) + Glowing Ivory (#f7e9c6) • 10.00/10 Strict Palette</text>',
    ]

    label_h = max(44, int(round(row1_h * 0.155)))
    for idx, (px, py, pw, ph, title, subtitle, bg_col, fx_svg) in enumerate(panels):
        vp_h = max(40, ph - label_h)
        parts.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" '
            f'fill="{PARCHMENT_AGED}" stroke="{INK_SEPIA_CHARCOAL}" stroke-width="3.2"/>'
        )
        parts.append(
            f'<svg x="{px + 3}" y="{py + 3}" width="{pw - 6}" height="{vp_h - 3}" '
            f'viewBox="0 0 1280 720" preserveAspectRatio="xMidYMid slice">'
            f'<rect x="0" y="0" width="1280" height="720" fill="{bg_col}"/>'
            f"{fx_svg}</svg>"
        )
        # Footer label strip
        ly = py + vp_h
        parts.append(
            f'<rect x="{px + 2}" y="{ly}" width="{pw - 4}" height="{label_h - 2}" '
            f'fill="{PARCHMENT_WARM}"/>'
        )
        parts.append(
            f'<line x1="{px}" y1="{ly}" x2="{px + pw}" y2="{ly}" '
            f'stroke="{INK_SEPIA_CHARCOAL}" stroke-width="2.2"/>'
        )
        parts.append(
            f'<text x="{px + 14}" y="{ly + int(label_h * 0.44)}" fill="{INK_SEPIA_CHARCOAL}" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{max(13, int(label_h * 0.31))}" '
            f'font-weight="bold">{title}</text>'
        )
        parts.append(
            f'<text x="{px + 14}" y="{ly + int(label_h * 0.78)}" fill="{INK_UMBER}" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{max(11, int(label_h * 0.24))}">'
            f"{subtitle}</text>"
        )

    parts.append("</svg>")
    return "".join(parts)


USAGE_NOTES = {
    "sakuga_impact_and_smears": {
        "when_to_use": "Use sakuga_polarity_impact_frame (with sharp warm-sepia/ivory radial geometry across view='front'|'3/4'|'side'), ukiyoe_brushwork_slash (12 Hz on-twos boil + variable-weight warm-sepia ink tapers), and debris bursts during peak melee strikes, divine weapon swings, and dramatic transformations.",
        "avoid_when": "Avoid stacking heavy impact frames or thick smear arcs over calm devotional dialogue or meditative beats.",
        "narration_beats": ["climax_strike", "divine_reveal", "high_speed_clash"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["impact_thunder_thump", "blade_slash_whoosh"],
    },
    "kaneda_akira_light_trail_ribbons": {
        "when_to_use": "Use kaneda_light_trails and ukiyoe_brushwork_slash (both supporting 12 Hz on-twos boil, variable-weight warm-sepia ink tapers, and view='front'|'3/4'|'side') for supersonic dashes, celestial chariot streaks, astra throws, and sweeping divine blade arcs.",
        "avoid_when": "Avoid long multi-strand light trails during slow walking cycles or static close-up dialogue.",
        "narration_beats": ["celestial_dash", "weapon_launch", "high_speed_clash"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["blade_slash_whoosh", "weapon_summon_shimmer"],
    },
    "face_safe_domain_mandalas": {
        "when_to_use": "Use domain_mandala_expansion with default face_safe=True (and view='front'|'3/4'|'side') behind or around deities during cosmic reveals, mantra awakenings, and divine domain expansions so the luminous center face-clearance pocket keeps facial expressions and tilak 100% unobstructed; set face_safe=False only for empty background yantra plates.",
        "avoid_when": "Avoid overlapping multiple mandalas with conflicting clearance ratios over tight close-up eye acting.",
        "narration_beats": ["divine_reveal", "mantra_awakening", "cosmic_barrier"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["astra_charge_hum", "temple_bell_ghanta"],
    },
    "trigger_gainax_star_glints": {
        "when_to_use": "Use 4-point and 8-point Studio Trigger star-glints and tapered smear crescents (embedded in sakuga_polarity_impact_frame, ukiyoe_brushwork_slash, kaneda_light_trails, and domain_mandala_expansion perimeter) on exact frame-0 contact peaks, parry sparks, and divine weapon reveals.",
        "avoid_when": "Avoid holding full-screen polarity star-glints longer than 2-4 frames at 24fps.",
        "narration_beats": ["climax_strike", "parry_clash", "divine_reveal"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["impact_thunder_thump", "vajra_lightning_crack"],
    },
    "yutapon_cel_debris_and_ghibli_blooms": {
        "when_to_use": "Use yutapon_debris_cubes (featuring 3-tier Nakamura scale hierarchy, crisp 2-step cel-shaded ground drop shadows, and view='front'|'3/4'|'side') or ghibli_fire_cloud_dust_bloom for grounded seismic landings, mace slams, fire explosions, and billowing battlefield dust clouds.",
        "avoid_when": "Avoid dense billowing blooms in pristine indoor palace interiors unless a wall or pillar shatters.",
        "narration_beats": ["seismic_slam", "fire_burst", "battlefield_impact"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["impact_thunder_thump", "fire_whoosh_ignite"],
    },
}
