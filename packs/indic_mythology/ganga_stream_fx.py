"""Realistic Flowing Ganga Stream FX Module (Warm Crayon Anime Studio v90.0.0).

Dedicated, reusable multi-layer organic waterfall FX module for rendering the
sacred river Ganga emerging from Lord Shiva's *jatamukuta* across all canonical
camera views (`front`, `3/4`, `side`, `high_angle_40`, `birdseye_60`).

Strictly obeys the warm grainy Shin-chan crayon palette:
- Zero pure black, zero pure white
- Zero neon RGB (S>0.92 & V>0.95)
- Zero cold cyan (H 175-205 deg with S>0.55)
- Uses warm indigo-slate (#385572), muted river-slate (#54728c),
  sage-jade (#4a7a64), misty celadon (#86a69a), and warm-ivory (#faf2dc) foam.
"""

from __future__ import annotations

import math
import re
from typing import Dict, List, Optional, Sequence, Tuple

__all__ = [
    "PALETTE",
    "GANGA_STYLES",
    "SUPPORTED_VIEWS",
    "USAGE_NOTES",
    "render_ganga_jet_svg",
    "shiva_ganga_flow_frame",
]

# ---------------------------------------------------------------------------
# Warm Grainy Crayon Palette (100% palette_audit --strict --strict-fx clean)
# ---------------------------------------------------------------------------
INK_WARM = "#2a1d3a"
INDIGO_DEEP = "#2e4660"
INDIGO_SLATE = "#385572"
RIVER_SLATE = "#54728c"
RIVER_MID = "#6b8b9e"
SAGE_JADE = "#4a7a64"
JADE_MID = "#65937e"
MISTY_CELADON = "#86a69a"
CELADON_PALE = "#b2cac0"
WARM_IVORY = "#faf2dc"
CREAM_FOAM = "#f3e7c8"
PARCHMENT_BG = "#f4ead6"
PARCHMENT_DEEP = "#e8dac0"
WARM_GOLD = "#d8a84a"
SAFFRON_GLOW = "#e8c47a"
MOUNTAIN_MIST = "#cfc2ac"
MOUNTAIN_SLATE = "#989ca3"

PALETTE: Dict[str, str] = {
    "ink_warm": INK_WARM,
    "indigo_deep": INDIGO_DEEP,
    "indigo_slate": INDIGO_SLATE,
    "river_slate": RIVER_SLATE,
    "river_mid": RIVER_MID,
    "sage_jade": SAGE_JADE,
    "jade_mid": JADE_MID,
    "misty_celadon": MISTY_CELADON,
    "celadon_pale": CELADON_PALE,
    "warm_ivory": WARM_IVORY,
    "cream_foam": CREAM_FOAM,
    "parchment_bg": PARCHMENT_BG,
    "warm_gold": WARM_GOLD,
    "saffron_glow": SAFFRON_GLOW,
}

SUPPORTED_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

GANGA_STYLES: Tuple[str, ...] = (
    "serene_cascade",
    "torrential_descent",
    "celestial_mist",
)

USAGE_NOTES: Dict[str, object] = {
    "when_to_use": [
        "Any Lord Shiva devotional, meditation, blessing, dialogue, or cosmic reveal shot where Ganga emerging from his *jatamukuta* should feel organically alive rather than a static tube.",
        "Choose `style='serene_cascade'` for calm Kailash meditation, Parvati/Narada dialogue, blessing mudras, and serene devotional beats with a graceful steady stream arching behind Shiva's shoulder.",
        "Choose `style='torrential_descent'` for Gangavataran (Bhagiratha's penance), Tandava wrath, Rudra awakening, or surging battle climaxes requiring wide foaming rapids, braided side-streams, and vigorous spray.",
        "Choose `style='celestial_mist'` for intimate close-ups of Shiva's crown/third eye, cosmic reveals, dreamlike montages, or tranquil night-sky Kailash shots with luminous mist ribbons and shimmering beads.",
    ],
    "avoid_when": [
        "Non-Shiva characters (Vishnu, Rama, Krishna, Durga, Hanuman) who do not carry Ganga in their crown.",
        "Wide distant landscape establishing shots where Shiva is smaller than 8% of frame height (fine foam crests and droplets sub-pixel alias at tiny scales).",
        "Heavy rainstorms or ocean floods unrelated to Shiva's *jatamukuta* — use `anime_weather_water_physics` or `anime_water_reflection_physics` instead.",
    ],
    "recommended_views": {
        "front": "Ideal for iconic symmetrical darshan portraits, meditative frontal reveals, and direct-to-camera blessings where Ganga arcs gracefully to one side behind Shiva's shoulder.",
        "3/4": "Best all-purpose cinematic storytelling angle for Kailash dialogue, blessings, and Gangavataran beats — gives clear 2.5D depth between the *jatamukuta*, crescent moon, and cascading river.",
        "side": "Best silhouette showcase for `torrential_descent` and full parabolic waterfall physics, letting the unbroken cascade sweep down behind Shiva's occiput, nape, and shoulder.",
        "high_angle_40": "Strong dramatic overhead establishing angle for Tandava, temple courtyard arrival, or mountain-peak reveals showing concentric *jatamukuta* tiers erupting into a foreshortened arc.",
        "birdseye_60": "Best top-down cosmic vantage for Gangavataran descent or swirling mandala staging where the crown whirlpool and radiating splash rings read clearly.",
    },
    "recommended_sfx": {
        "serene_cascade": ["petal_wind_chime", "temple_bell_ghanta"],
        "torrential_descent": ["temple_bell_ghanta", "wind_whoosh", "impact_thunder_thump"],
        "celestial_mist": ["petal_wind_chime", "temple_bell_ghanta"],
    },
}

_UID_COUNTER = 0


# ---------------------------------------------------------------------------
# Numeric Safety & Formatting Helpers (NaN / Inf Safe)
# ---------------------------------------------------------------------------
def _safe_float(val: object, default: float = 0.0) -> float:
    try:
        f = float(val)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    return f


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _safe_float(val, lo)
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def _fmt(val: float) -> str:
    v = _safe_float(val, 0.0)
    if abs(v) < 1e-6:
        v = 0.0
    return f"{v:.1f}"


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge0 else 0.0
    t = _clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _norm_view(view: Optional[str]) -> str:
    raw = str(view or "side").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "front": "front",
        "3/4": "3/4",
        "3_4": "3/4",
        "three_quarter": "3/4",
        "threequarter": "3/4",
        "side": "side",
        "profile": "side",
        "high_angle_40": "high_angle_40",
        "high_angle": "high_angle_40",
        "40": "high_angle_40",
        "birdseye_60": "birdseye_60",
        "birdseye": "birdseye_60",
        "birds_eye": "birdseye_60",
        "60": "birdseye_60",
    }
    return aliases.get(raw, "side")


def _norm_style(style: Optional[str]) -> str:
    raw = str(style or "serene_cascade").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in GANGA_STYLES:
        return raw
    if "torrent" in raw or "wrath" in raw or "rapid" in raw or "tandava" in raw:
        return "torrential_descent"
    if "mist" in raw or "celestial" in raw or "ether" in raw or "close" in raw:
        return "celestial_mist"
    return "serene_cascade"


def _make_uid(uid: Optional[str]) -> str:
    global _UID_COUNTER
    _UID_COUNTER += 1
    if uid is None or not str(uid).strip():
        return f"gng{_UID_COUNTER}"
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"g_{cleaned}"
    return f"{cleaned}_{_UID_COUNTER}"


# ---------------------------------------------------------------------------
# Style & View Physics Profiles
# ---------------------------------------------------------------------------
_STYLE_CFG: Dict[str, Dict[str, float]] = {
    "serene_cascade": {
        "width_mult": 1.00,
        "arch_lift": 1.00,
        "reach_mult": 1.00,
        "drop_mult": 1.00,
        "wave_amp": 6.5,
        "wave_freq": 2.4,
        "foam_density": 1.00,
        "eddy_count": 4.0,
        "droplet_count": 16.0,
        "mist_count": 9.0,
        "mist_opacity": 0.42,
        "undercurrent_opacity": 0.94,
        "mid_opacity": 0.78,
        "splash_scale": 1.00,
        "braid_split": 0.0,
    },
    "torrential_descent": {
        "width_mult": 1.58,
        "arch_lift": 1.32,
        "reach_mult": 1.24,
        "drop_mult": 1.08,
        "wave_amp": 11.5,
        "wave_freq": 3.2,
        "foam_density": 1.45,
        "eddy_count": 6.0,
        "droplet_count": 26.0,
        "mist_count": 13.0,
        "mist_opacity": 0.56,
        "undercurrent_opacity": 0.97,
        "mid_opacity": 0.84,
        "splash_scale": 1.48,
        "braid_split": 1.0,
    },
    "celestial_mist": {
        "width_mult": 0.92,
        "arch_lift": 1.12,
        "reach_mult": 1.05,
        "drop_mult": 0.92,
        "wave_amp": 8.2,
        "wave_freq": 2.0,
        "foam_density": 0.95,
        "eddy_count": 3.0,
        "droplet_count": 22.0,
        "mist_count": 15.0,
        "mist_opacity": 0.66,
        "undercurrent_opacity": 0.68,
        "mid_opacity": 0.66,
        "splash_scale": 0.85,
        "braid_split": 0.0,
    },
}

# View-specific parabolic geometry in canonical unscaled units (1.0 == 1280x720 portrait/medium scale)
_VIEW_GEOM: Dict[str, Dict[str, float]] = {
    "front": {
        "dx_arch": -118.0,
        "dy_lift": -58.0,
        "dx_end": -186.0,
        "dy_end": 470.0,
        "s_sway": 34.0,
        "base_width": 25.0,
        "splash_ry_ratio": 0.30,
    },
    "3/4": {
        "dx_arch": -112.0,
        "dy_lift": -62.0,
        "dx_end": -192.0,
        "dy_end": 475.0,
        "s_sway": 36.0,
        "base_width": 26.0,
        "splash_ry_ratio": 0.32,
    },
    "side": {
        "dx_arch": -108.0,
        "dy_lift": -68.0,
        "dx_end": -184.0,
        "dy_end": 485.0,
        "s_sway": 40.0,
        "base_width": 27.5,
        "splash_ry_ratio": 0.30,
    },
    "high_angle_40": {
        "dx_arch": -92.0,
        "dy_lift": -44.0,
        "dx_end": -168.0,
        "dy_end": 280.0,
        "s_sway": 26.0,
        "base_width": 22.5,
        "splash_ry_ratio": 0.46,
    },
    "birdseye_60": {
        "dx_arch": -86.0,
        "dy_lift": -28.0,
        "dx_end": -158.0,
        "dy_end": 205.0,
        "s_sway": 28.0,
        "base_width": 21.5,
        "splash_ry_ratio": 0.62,
    },
}


# ---------------------------------------------------------------------------
# Geometry Builders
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
    t2 = t * t
    x = u2 * u * p0[0] + 3.0 * u2 * t * p1[0] + 3.0 * u * t2 * p2[0] + t2 * t * p3[0]
    y = u2 * u * p0[1] + 3.0 * u2 * t * p1[1] + 3.0 * u * t2 * p2[1] + t2 * t * p3[1]
    return (x, y)


def _sample_centerline(
    ox: float,
    oy: float,
    phase: float,
    view: str,
    facing: int,
    scale: float,
    style: str,
    n_pts: int = 34,
    lateral_bias: float = 0.0,
) -> Tuple[List[Tuple[float, float]], List[Tuple[float, float]], List[float]]:
    """Compute organic gravity-driven parabolic cascade points, unit normals, and t values.

    Anchored strictly at (ox, oy) at t=0 so the fountain never detaches from Shiva's topknot.
    """
    vg = _VIEW_GEOM[view]
    sc_cfg = _STYLE_CFG[style]

    dir_x = 1.0 if facing >= 0 else -1.0
    reach = vg["dx_arch"] * sc_cfg["reach_mult"] * scale * dir_x
    lift = vg["dy_lift"] * sc_cfg["arch_lift"] * scale
    end_x = vg["dx_end"] * sc_cfg["reach_mult"] * scale * dir_x
    end_y = vg["dy_end"] * sc_cfg["drop_mult"] * scale
    sway = vg["s_sway"] * scale * dir_x

    # Two stitched cubic segments for realistic upward fountain eruption -> gravity waterfall
    # Segment A (t in [0, 0.34]): crown eruption & parabolic crest
    a0 = (ox, oy)
    a1 = (ox + reach * 0.22, oy + lift * 1.18)
    a2 = (ox + reach * 0.78, oy + lift * 0.88)
    a3 = (ox + reach * 1.02, oy + end_y * 0.20)

    # Segment B (t in [0.34, 1.0]): accelerating S-curved cascade
    b0 = a3
    b1 = (ox + reach * 1.24 + sway * 0.35, oy + end_y * 0.44)
    b2 = (ox + end_x - sway * 0.42, oy + end_y * 0.72)
    b3 = (ox + end_x + lateral_bias * 26.0 * scale * dir_x, oy + end_y)

    raw_pts: List[Tuple[float, float]] = []
    ts: List[float] = []
    split_t = 0.34
    for i in range(n_pts):
        t = i / float(max(1, n_pts - 1))
        ts.append(t)
        if t <= split_t:
            lt = t / split_t
            px, py = _cubic_pt(a0, a1, a2, a3, lt)
        else:
            lt = (t - split_t) / (1.0 - split_t)
            px, py = _cubic_pt(b0, b1, b2, b3, lt)
        raw_pts.append((px, py))

    # Compute smooth tangents and normals on base curve, then apply traveling sinusoidal ripples
    base_normals: List[Tuple[float, float]] = []
    for i in range(n_pts):
        p_prev = raw_pts[max(0, i - 1)]
        p_next = raw_pts[min(n_pts - 1, i + 1)]
        tx = p_next[0] - p_prev[0]
        ty = p_next[1] - p_prev[1]
        mag = math.hypot(tx, ty)
        if mag < 1e-5:
            base_normals.append((1.0, 0.0))
        else:
            base_normals.append((-ty / mag, tx / mag))

    pts: List[Tuple[float, float]] = []
    wave_amp = sc_cfg["wave_amp"] * scale
    wave_freq = sc_cfg["wave_freq"]
    two_pi = 2.0 * math.pi
    for i, (px, py) in enumerate(raw_pts):
        t = ts[i]
        # Lock root tightly to jatamukuta apex; ramp ripple smoothly along cascade
        env = _smoothstep(0.03, 0.24, t) * (1.0 - 0.18 * _smoothstep(0.86, 1.0, t))
        w1 = math.sin(two_pi * (wave_freq * t - phase))
        w2 = 0.42 * math.sin(two_pi * (wave_freq * 1.85 * t - 2.0 * phase + 0.31))
        offset = (w1 + w2) * wave_amp * env
        # Optional secondary braid separation
        braid_off = lateral_bias * 20.0 * scale * math.sin(math.pi * t) * _smoothstep(0.12, 0.45, t)
        nx, ny = base_normals[i]
        pts.append((px + nx * (offset + braid_off), py + ny * (offset + braid_off)))

    # Recompute exact normals on rippled curve
    normals: List[Tuple[float, float]] = []
    for i in range(n_pts):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n_pts - 1, i + 1)]
        tx = p_next[0] - p_prev[0]
        ty = p_next[1] - p_prev[1]
        mag = math.hypot(tx, ty)
        if mag < 1e-5:
            normals.append((1.0, 0.0))
        else:
            normals.append((-ty / mag, tx / mag))

    return pts, normals, ts


def _ribbon_path(
    pts: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    lateral_shift: float = 0.0,
) -> str:
    """Build a closed smooth SVG path ribbon from centerline points and variable half-widths."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(n):
        px, py = pts[i]
        nx, ny = normals[i]
        hw = max(0.4, _safe_float(half_widths[i], 2.0))
        left_pts.append((px + nx * (hw + lateral_shift), py + ny * (hw + lateral_shift)))
        right_pts.append((px - nx * (hw - lateral_shift), py - ny * (hw - lateral_shift)))

    def _smooth_chain(chain: Sequence[Tuple[float, float]], start_cmd: str) -> str:
        parts = [f"{start_cmd}{_fmt(chain[0][0])} {_fmt(chain[0][1])}"]
        for k in range(1, len(chain) - 1):
            cx, cy = chain[k]
            nx, ny = chain[k + 1]
            mx, my = (cx + nx) * 0.5, (cy + ny) * 0.5
            parts.append(f"Q{_fmt(cx)} {_fmt(cy)} {_fmt(mx)} {_fmt(my)}")
        parts.append(f"L{_fmt(chain[-1][0])} {_fmt(chain[-1][1])}")
        return " ".join(parts)

    rev_right = list(reversed(right_pts))
    d_left = _smooth_chain(left_pts, "M")
    d_right = _smooth_chain(rev_right, "L")
    return f"{d_left} {d_right} Z"


def _polyline_smooth_path(pts: Sequence[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    parts = [f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
    for k in range(1, len(pts) - 1):
        cx, cy = pts[k]
        nx, ny = pts[k + 1]
        mx, my = (cx + nx) * 0.5, (cy + ny) * 0.5
        parts.append(f"Q{_fmt(cx)} {_fmt(cy)} {_fmt(mx)} {_fmt(my)}")
    parts.append(f"L{_fmt(pts[-1][0])} {_fmt(pts[-1][1])}")
    return " ".join(parts)


def _ukiyo_curl_svg(
    cx: float,
    cy: float,
    nx: float,
    ny: float,
    radius: float,
    flip: float,
    scale: float,
    opacity: float = 0.90,
) -> str:
    """Hand-drawn ukiyo-e swirling water curl eddy budding off the cascade edge."""
    r = max(3.0, radius)
    # Tangent perpendicular to normal
    tx, ty = -ny * flip, nx * flip
    # Outer curling hook
    p0x, p0y = cx - tx * r * 0.45, cy - ty * r * 0.45
    c1x, c1y = cx + nx * r * 1.15 - tx * r * 0.10, cy + ny * r * 1.15 - ty * r * 0.10
    c2x, c2y = cx + nx * r * 1.05 + tx * r * 1.05, cy + ny * r * 1.05 + ty * r * 1.05
    p1x, p1y = cx + nx * r * 0.35 + tx * r * 0.92, cy + ny * r * 0.35 + ty * r * 0.92
    # Inner spiral tip
    c3x, c3y = cx + nx * r * 0.18 + tx * r * 0.52, cy + ny * r * 0.18 + ty * r * 0.52
    p2x, p2y = cx + nx * r * 0.54 + tx * r * 0.44, cy + ny * r * 0.54 + ty * r * 0.44

    d = (
        f"M{_fmt(p0x)} {_fmt(p0y)} "
        f"C{_fmt(c1x)} {_fmt(c1y)} {_fmt(c2x)} {_fmt(c2y)} {_fmt(p1x)} {_fmt(p1y)} "
        f"Q{_fmt(c3x)} {_fmt(c3y)} {_fmt(p2x)} {_fmt(p2y)}"
    )
    sw_ink = max(1.8, 3.6 * scale)
    sw_jade = max(1.2, 2.5 * scale)
    sw_foam = max(0.9, 1.8 * scale)
    return (
        f'<g opacity="{_fmt(opacity)}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{d}" fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(sw_ink)}" opacity="0.65"/>'
        f'<path d="{d}" fill="none" stroke="{MISTY_CELADON}" stroke-width="{_fmt(sw_jade)}"/>'
        f'<path d="{d}" fill="none" stroke="{WARM_IVORY}" stroke-width="{_fmt(sw_foam)}"/>'
        f'<circle cx="{_fmt(p2x)}" cy="{_fmt(p2y)}" r="{_fmt(max(1.2, 2.2 * scale))}" '
        f'fill="{WARM_IVORY}" stroke="{INK_WARM}" stroke-width="{_fmt(max(0.7, 1.1 * scale))}"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Public API 1: Reusable Multi-Layer Ganga Jet SVG Fragment
# ---------------------------------------------------------------------------
def render_ganga_jet_svg(
    origin_xy: Tuple[float, float] = (640, 210),
    phase: float = 0.5,
    view: str = "side",
    facing: int = 1,
    scale: float = 1.0,
    style: str = "serene_cascade",
    include_splash: bool = True,
    uid: Optional[str] = None,
) -> str:
    """Render a multi-layer organic flowing Ganga waterfall fragment anchored at `origin_xy`.

    Returns a self-contained `<g>` fragment with scoped `<defs>` (zero duplicate IDs,
    100% NaN/Inf safe, warm Shin-chan crayon palette).
    """
    if isinstance(origin_xy, (list, tuple)) and len(origin_xy) >= 2:
        ox = _safe_float(origin_xy[0], 640.0)
        oy = _safe_float(origin_xy[1], 210.0)
    else:
        ox, oy = 640.0, 210.0

    ph = _safe_float(phase, 0.5) % 1.0
    v = _norm_view(view)
    fc = 1 if _safe_float(facing, 1.0) >= 0 else -1
    sc = _clamp(_safe_float(scale, 1.0), 0.15, 4.5)
    st = _norm_style(style)
    gid = _make_uid(uid)

    cfg = _STYLE_CFG[st]
    vg = _VIEW_GEOM[v]
    two_pi = 2.0 * math.pi

    pts, normals, ts = _sample_centerline(ox, oy, ph, v, fc, sc, st, n_pts=36)
    end_x, end_y = pts[-1]

    # Scoped gradients
    defs_svg = (
        f"<defs>"
        f'<linearGradient id="{gid}_under" gradientUnits="userSpaceOnUse" '
        f'x1="{_fmt(ox)}" y1="{_fmt(oy)}" x2="{_fmt(end_x)}" y2="{_fmt(end_y)}">'
        f'<stop offset="0%" stop-color="{INDIGO_SLATE}"/>'
        f'<stop offset="38%" stop-color="{INDIGO_DEEP}"/>'
        f'<stop offset="76%" stop-color="{RIVER_SLATE}"/>'
        f'<stop offset="100%" stop-color="{RIVER_MID}" stop-opacity="0.88"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gid}_mid" gradientUnits="userSpaceOnUse" '
        f'x1="{_fmt(ox)}" y1="{_fmt(oy)}" x2="{_fmt(end_x)}" y2="{_fmt(end_y)}">'
        f'<stop offset="0%" stop-color="{MISTY_CELADON}" stop-opacity="0.92"/>'
        f'<stop offset="32%" stop-color="{SAGE_JADE}" stop-opacity="0.86"/>'
        f'<stop offset="74%" stop-color="{JADE_MID}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{MISTY_CELADON}" stop-opacity="0.72"/>'
        f"</linearGradient>"
        f'<linearGradient id="{gid}_cel" gradientUnits="userSpaceOnUse" '
        f'x1="{_fmt(ox)}" y1="{_fmt(oy)}" x2="{_fmt(end_x)}" y2="{_fmt(end_y)}">'
        f'<stop offset="0%" stop-color="{WARM_IVORY}" stop-opacity="0.84"/>'
        f'<stop offset="45%" stop-color="{CELADON_PALE}" stop-opacity="0.68"/>'
        f'<stop offset="100%" stop-color="{MISTY_CELADON}" stop-opacity="0.22"/>'
        f"</linearGradient>"
        f'<radialGradient id="{gid}_mist" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_IVORY}" stop-opacity="0.76"/>'
        f'<stop offset="52%" stop-color="{CELADON_PALE}" stop-opacity="0.44"/>'
        f'<stop offset="100%" stop-color="{MISTY_CELADON}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{gid}_crest" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_IVORY}" stop-opacity="0.88"/>'
        f'<stop offset="55%" stop-color="{CREAM_FOAM}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{MISTY_CELADON}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
    )

    parts: List[str] = [f'<g id="{gid}_root">', defs_svg]

    # -----------------------------------------------------------------------
    # Layer 1: Soft Translucent River-Mist Puffs Along the Cascade Arc
    # -----------------------------------------------------------------------
    mist_parts: List[str] = []
    n_mist = int(cfg["mist_count"])
    for m_i in range(n_mist):
        # Seamless phase-looped drift along the cascade
        u = (m_i / float(max(1, n_mist)) + ph * 0.5) % 1.0
        idx = int(u * (len(pts) - 1))
        px, py = pts[idx]
        nx, ny = normals[idx]
        side_sign = 1.0 if (m_i % 2 == 0) else -1.0
        drift = (10.0 + 18.0 * u) * sc * side_sign
        rx = (16.0 + 20.0 * math.sin(math.pi * u)) * sc * (1.25 if st == "celestial_mist" else 1.0)
        ry = rx * (0.72 if v not in ("birdseye_60",) else 0.88)
        op = cfg["mist_opacity"] * math.sin(math.pi * _clamp(u, 0.04, 0.96))
        mist_parts.append(
            f'<ellipse cx="{_fmt(px + nx * drift)}" cy="{_fmt(py + ny * drift)}" '
            f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="url(#{gid}_mist)" opacity="{_fmt(op)}"/>'
        )
    parts.append(f'<g id="{gid}_mist_layer" stroke="none">{"".join(mist_parts)}</g>')

    # -----------------------------------------------------------------------
    # Layer 2: Deep Warm Indigo-Slate Undercurrent Ribbon (+ Torrential Braid)
    # -----------------------------------------------------------------------
    base_hw = vg["base_width"] * cfg["width_mult"] * sc * 0.5
    under_hw: List[float] = []
    mid_hw: List[float] = []
    for i, t in enumerate(ts):
        # Narrower at topknot eruption, swells organically along the fall, flares lightly at bottom
        profile = 0.56 + 0.68 * _smoothstep(0.0, 0.42, t) + 0.24 * _smoothstep(0.65, 1.0, t)
        pulse = 1.0 + 0.14 * math.sin(two_pi * (3.0 * t - ph))
        hw = base_hw * profile * pulse
        under_hw.append(hw)
        mid_hw.append(hw * (0.72 + 0.08 * math.sin(two_pi * (4.0 * t - ph + 0.25))))

    under_d = _ribbon_path(pts, normals, under_hw)
    ink_sw = max(1.6, 3.0 * sc)
    under_layer: List[str] = [
        f'<path d="{under_d}" fill="url(#{gid}_under)" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(ink_sw)}" stroke-linejoin="round" '
        f'opacity="{_fmt(cfg["undercurrent_opacity"])}"/>'
    ]

    # Torrential style adds a surging braided secondary side-ribbon
    if cfg["braid_split"] > 0.5:
        b_pts, b_norms, b_ts = _sample_centerline(
            ox, oy, (ph + 0.18) % 1.0, v, fc, sc, st, n_pts=30, lateral_bias=1.0
        )
        b_hw = [
            base_hw * 0.46 * math.sin(math.pi * _clamp(bt, 0.05, 0.98)) * (0.85 + 0.2 * math.sin(two_pi * (3.5 * bt - ph)))
            for bt in b_ts
        ]
        b_d = _ribbon_path(b_pts, b_norms, b_hw)
        under_layer.append(
            f'<path d="{b_d}" fill="url(#{gid}_under)" stroke="{INK_WARM}" '
            f'stroke-width="{_fmt(ink_sw * 0.78)}" stroke-linejoin="round" opacity="0.86"/>'
        )
        b_mid_hw = [w * 0.65 for w in b_hw]
        under_layer.append(
            f'<path d="{_ribbon_path(b_pts, b_norms, b_mid_hw)}" fill="url(#{gid}_mid)" '
            f'stroke="none" opacity="0.78"/>'
        )

    parts.append(f'<g id="{gid}_undercurrent">{"".join(under_layer)}</g>')

    # -----------------------------------------------------------------------
    # Layer 3: Translucent Sage-Jade Mid-Stream & Traveling Sinusoidal Ripples
    # -----------------------------------------------------------------------
    mid_d = _ribbon_path(pts, normals, mid_hw, lateral_shift=-base_hw * 0.14 * fc)
    mid_parts: List[str] = [
        f'<path d="{mid_d}" fill="url(#{gid}_mid)" stroke="none" opacity="{_fmt(cfg["mid_opacity"])}"/>'
    ]

    # Celestial mist adds an ethereal luminous celadon-ivory inner veil
    if st == "celestial_mist":
        cel_hw = [w * 0.88 for w in under_hw]
        mid_parts.append(
            f'<path d="{_ribbon_path(pts, normals, cel_hw)}" fill="url(#{gid}_cel)" stroke="none" opacity="0.72"/>'
        )

    # Traveling sinusoidal current lines inside the mid-stream
    dash_cycle = 34.0 * sc
    dash_offset = -ph * dash_cycle * 2.0
    for lane_idx, lane_frac in enumerate((-0.42, 0.05, 0.44)):
        lane_pts: List[Tuple[float, float]] = []
        for i, (px, py) in enumerate(pts):
            nx, ny = normals[i]
            t = ts[i]
            shimmer = 2.4 * sc * math.sin(two_pi * (4.0 * t - ph + lane_idx * 0.33)) * _smoothstep(0.05, 0.25, t)
            shift = under_hw[i] * lane_frac + shimmer
            lane_pts.append((px + nx * shift, py + ny * shift))
        lane_d = _polyline_smooth_path(lane_pts)
        col = MISTY_CELADON if lane_idx != 1 else CELADON_PALE
        sw = max(1.0, (2.2 if lane_idx == 1 else 1.7) * sc)
        mid_parts.append(
            f'<path d="{lane_d}" fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
            f'stroke-linecap="round" stroke-dasharray="{_fmt(18.0 * sc)} {_fmt(16.0 * sc)}" '
            f'stroke-dashoffset="{_fmt(dash_offset - lane_idx * 11.0 * sc)}" opacity="0.74"/>'
        )
    parts.append(f'<g id="{gid}_midstream">{"".join(mid_parts)}</g>')

    # -----------------------------------------------------------------------
    # Layer 4: Broken Variable-Width Warm-Ivory Foam Crests & Ukiyo-e Curl Eddies
    # -----------------------------------------------------------------------
    foam_parts: List[str] = []
    n_crests = int(round(6 * cfg["foam_density"]))
    for c_i in range(n_crests):
        # Each foam crest slides smoothly down the cascade as phase advances 0..1
        t_start = (c_i / float(max(1, n_crests)) + ph) % 1.0
        seg_len = 0.14 + 0.06 * ((c_i % 3) / 2.0)
        t_end = min(0.98, t_start + seg_len)
        if t_end - t_start < 0.04:
            continue
        i0 = int(t_start * (len(pts) - 1))
        i1 = min(len(pts) - 1, max(i0 + 2, int(t_end * (len(pts) - 1))))
        sub_pts = pts[i0 : i1 + 1]
        sub_norms = normals[i0 : i1 + 1]
        lane = -0.38 + 0.76 * ((c_i * 0.37) % 1.0)
        sub_hw: List[float] = []
        for k in range(len(sub_pts)):
            lt = k / float(max(1, len(sub_pts) - 1))
            taper = math.sin(math.pi * lt)
            sub_hw.append(max(0.7, under_hw[i0 + k] * 0.28 * taper * cfg["foam_density"] * 0.85))
        crest_d = _ribbon_path(sub_pts, sub_norms, sub_hw, lateral_shift=under_hw[i0] * lane * 0.65)
        crest_col = WARM_IVORY if (c_i % 2 == 0) else CREAM_FOAM
        fade = _smoothstep(0.0, 0.08, t_start) * (1.0 - _smoothstep(0.88, 1.0, t_end))
        foam_parts.append(
            f'<path d="{crest_d}" fill="{crest_col}" stroke="none" opacity="{_fmt(0.92 * fade)}"/>'
        )

    # Swirling ukiyo-e curl eddies budding off the bends of the cascade
    n_eddies = int(cfg["eddy_count"])
    for e_i in range(n_eddies):
        u = (0.14 + 0.72 * ((e_i / float(max(1, n_eddies)) + ph * 0.5) % 1.0))
        idx = int(u * (len(pts) - 1))
        px, py = pts[idx]
        nx, ny = normals[idx]
        side_sign = 1.0 if (e_i % 2 == 0) else -1.0
        edge_x = px + nx * under_hw[idx] * 0.82 * side_sign
        edge_y = py + ny * under_hw[idx] * 0.82 * side_sign
        rad = (8.5 + 4.5 * math.sin(math.pi * u)) * sc * (1.2 if st == "torrential_descent" else 1.0)
        eddy_op = 0.88 * math.sin(math.pi * _clamp((u - 0.10) / 0.82, 0.05, 0.95))
        foam_parts.append(
            _ukiyo_curl_svg(
                edge_x,
                edge_y,
                nx * side_sign,
                ny * side_sign,
                radius=rad,
                flip=side_sign * fc,
                scale=sc,
                opacity=eddy_op,
            )
        )
    parts.append(f'<g id="{gid}_foam_eddies">{"".join(foam_parts)}</g>')

    # -----------------------------------------------------------------------
    # Layer 5: Crown-Crest Fountain Eruption (Locked to Shiva's Jatamukuta Apex)
    # -----------------------------------------------------------------------
    crest_parts: List[str] = []
    crest_r = 22.0 * sc * (1.28 if st == "torrential_descent" else 1.0)
    # Soft luminous aura behind the crown eruption
    crest_parts.append(
        f'<ellipse cx="{_fmt(ox)}" cy="{_fmt(oy - 4.0 * sc)}" '
        f'rx="{_fmt(crest_r * 1.45)}" ry="{_fmt(crest_r * 0.95)}" '
        f'fill="url(#{gid}_crest)" stroke="none"/>'
    )
    # Swirling miniature whirlpool rings seated at the jatamukuta apex
    whirl_ry = crest_r * (0.42 if v not in ("birdseye_60",) else 0.74)
    for ring_i, (r_frac, col, op) in enumerate(
        ((1.00, INDIGO_SLATE, 0.86), (0.76, MISTY_CELADON, 0.88), (0.50, WARM_IVORY, 0.94))
    ):
        rrx = crest_r * 0.86 * r_frac
        rry = whirl_ry * r_frac
        rot_off = ph * 36.0 * sc * (1.0 if ring_i % 2 == 0 else -1.0)
        crest_parts.append(
            f'<ellipse cx="{_fmt(ox)}" cy="{_fmt(oy + 1.5 * sc)}" '
            f'rx="{_fmt(rrx)}" ry="{_fmt(rry)}" fill="none" stroke="{col}" '
            f'stroke-width="{_fmt(max(1.4, (3.2 - ring_i * 0.6) * sc))}" '
            f'stroke-dasharray="{_fmt(11.0 * sc)} {_fmt(6.0 * sc)}" '
            f'stroke-dashoffset="{_fmt(rot_off)}" opacity="{_fmt(op)}"/>'
        )

    # Aerated ivory fountain plumes curling upward & outward from the topknot
    plume_spread = (-1.0, -0.38, 0.32, 0.92)
    for p_i, ang_bias in enumerate(plume_spread):
        bob = math.sin(two_pi * (ph + p_i * 0.25)) * 4.5 * sc
        px1 = ox + (ang_bias * 12.0 - 6.0 * fc) * sc
        py1 = oy - (18.0 + 7.0 * (p_i % 2)) * sc * cfg["arch_lift"] + bob
        px2 = ox + (ang_bias * 24.0 - 14.0 * fc) * sc
        py2 = oy - (8.0 + 4.0 * (p_i % 2)) * sc + bob * 0.6
        d_plume = f"M{_fmt(ox)} {_fmt(oy)} Q{_fmt(px1)} {_fmt(py1)} {_fmt(px2)} {_fmt(py2)}"
        crest_parts.append(
            f'<path d="{d_plume}" fill="none" stroke="{INK_WARM}" '
            f'stroke-width="{_fmt(max(1.8, 4.4 * sc))}" stroke-linecap="round" opacity="0.58"/>'
            f'<path d="{d_plume}" fill="none" stroke="{WARM_IVORY}" '
            f'stroke-width="{_fmt(max(1.2, 2.8 * sc))}" stroke-linecap="round" opacity="0.94"/>'
        )
        # Crown spray bead at plume tip
        crest_parts.append(
            f'<circle cx="{_fmt(px2)}" cy="{_fmt(py2 - 3.5 * sc)}" '
            f'r="{_fmt(max(1.3, (2.6 + (p_i % 2) * 0.9) * sc))}" '
            f'fill="{WARM_IVORY}" stroke="{INK_WARM}" stroke-width="{_fmt(max(0.8, 1.2 * sc))}"/>'
        )
    parts.append(f'<g id="{gid}_crown_crest">{"".join(crest_parts)}</g>')

    # -----------------------------------------------------------------------
    # Layer 6: Shimmering Phase-Animated Falling Water Beads
    # -----------------------------------------------------------------------
    drop_parts: List[str] = []
    n_drops = int(cfg["droplet_count"])
    for d_i in range(n_drops):
        # Golden-ratio-spaced seamless falling trajectories
        seed = (d_i * 0.61803398875) % 1.0
        u = (seed + ph) % 1.0
        idx = int(u * (len(pts) - 1))
        px, py = pts[idx]
        nx, ny = normals[idx]
        side_sign = 1.0 if (d_i % 2 == 0) else -1.0
        spread = (under_hw[idx] * (0.95 + 0.95 * ((d_i % 5) / 4.0)) + 7.0 * sc) * side_sign
        dx = px + nx * spread
        dy = py + ny * spread + 5.0 * sc * u
        # Local velocity tangent for teardrop orientation
        p_a = pts[max(0, idx - 1)]
        p_b = pts[min(len(pts) - 1, idx + 1)]
        ang = math.degrees(math.atan2(p_b[1] - p_a[1], p_b[0] - p_a[0])) - 90.0
        r_bead = (2.1 + 1.8 * ((d_i % 4) / 3.0)) * sc * (1.15 if st == "torrential_descent" else 1.0)
        fade = _smoothstep(0.0, 0.12, u) * (1.0 - _smoothstep(0.85, 1.0, u))
        bead_col = WARM_IVORY if (d_i % 3 == 0) else (CELADON_PALE if d_i % 3 == 1 else RIVER_MID)
        # Teardrop shape + warm-ivory specular glint
        drop_parts.append(
            f'<g transform="translate({_fmt(dx)},{_fmt(dy)}) rotate({_fmt(ang)})" opacity="{_fmt(0.92 * fade)}">'
            f'<path d="M0 {_fmt(-r_bead * 1.65)} '
            f'C{_fmt(r_bead * 0.95)} {_fmt(-r_bead * 0.35)} {_fmt(r_bead)} {_fmt(r_bead * 0.85)} 0 {_fmt(r_bead)} '
            f'C{_fmt(-r_bead)} {_fmt(r_bead * 0.85)} {_fmt(-r_bead * 0.95)} {_fmt(-r_bead * 0.35)} 0 {_fmt(-r_bead * 1.65)} Z" '
            f'fill="{bead_col}" stroke="{INK_WARM}" stroke-width="{_fmt(max(0.7, 1.15 * sc))}"/>'
            f'<circle cx="{_fmt(-r_bead * 0.28)}" cy="{_fmt(r_bead * 0.18)}" '
            f'r="{_fmt(max(0.6, r_bead * 0.34))}" fill="{WARM_IVORY}" stroke="none"/>'
            f"</g>"
        )
    parts.append(f'<g id="{gid}_droplets">{"".join(drop_parts)}</g>')

    # -----------------------------------------------------------------------
    # Layer 7: Optional Foaming Ground/Shoulder Splash Rings
    # -----------------------------------------------------------------------
    if include_splash:
        sp_parts: List[str] = []
        sp_sc = sc * cfg["splash_scale"]
        ry_rat = vg["splash_ry_ratio"]
        # Base foaming pool cushion
        sp_parts.append(
            f'<ellipse cx="{_fmt(end_x)}" cy="{_fmt(end_y + 4.0 * sc)}" '
            f'rx="{_fmt(34.0 * sp_sc)}" ry="{_fmt(34.0 * sp_sc * ry_rat)}" '
            f'fill="{RIVER_SLATE}" opacity="0.44" stroke="none"/>'
            f'<ellipse cx="{_fmt(end_x)}" cy="{_fmt(end_y + 3.0 * sc)}" '
            f'rx="{_fmt(24.0 * sp_sc)}" ry="{_fmt(24.0 * sp_sc * ry_rat)}" '
            f'fill="{MISTY_CELADON}" opacity="0.58" stroke="none"/>'
        )
        # Expanding phase-looped splash rings
        for ring_k in range(3):
            ru = (ph + ring_k / 3.0) % 1.0
            rrx = (14.0 + 36.0 * ru) * sp_sc
            rry = rrx * ry_rat
            rop = (1.0 - ru) * (0.85 if st != "celestial_mist" else 0.58)
            rcol = WARM_IVORY if ring_k != 2 else CELADON_PALE
            sp_parts.append(
                f'<ellipse cx="{_fmt(end_x)}" cy="{_fmt(end_y + 4.0 * sc)}" '
                f'rx="{_fmt(rrx)}" ry="{_fmt(rry)}" fill="none" stroke="{rcol}" '
                f'stroke-width="{_fmt(max(1.2, (3.2 - 1.6 * ru) * sc))}" '
                f'stroke-dasharray="{_fmt(14.0 * sc)} {_fmt(8.0 * sc)}" opacity="{_fmt(rop)}"/>'
            )
        # Bouncing aerated foam collar & spray beads
        n_sp = 8 if st == "torrential_descent" else 5
        for s_i in range(n_sp):
            su = (ph + s_i / float(n_sp)) % 1.0
            ang = -math.pi * (0.14 + 0.72 * (s_i / float(max(1, n_sp - 1))))
            dist = (10.0 + 26.0 * su) * sp_sc
            bx = end_x + math.cos(ang) * dist
            by = end_y + math.sin(ang) * dist * 0.65 - 12.0 * sp_sc * math.sin(math.pi * su)
            op = math.sin(math.pi * su) * 0.90
            sp_parts.append(
                f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" '
                f'r="{_fmt(max(1.2, (2.8 - 1.2 * su) * sp_sc))}" '
                f'fill="{WARM_IVORY}" stroke="{INK_WARM}" '
                f'stroke-width="{_fmt(max(0.7, 1.1 * sc))}" opacity="{_fmt(op)}"/>'
            )
        # Central frothy landing foam curl
        sp_parts.append(
            f'<path d="M{_fmt(end_x - 18.0 * sp_sc)} {_fmt(end_y + 2.0 * sc)} '
            f'Q{_fmt(end_x)} {_fmt(end_y + 11.0 * sp_sc * ry_rat)} '
            f'{_fmt(end_x + 18.0 * sp_sc)} {_fmt(end_y + 2.0 * sc)}" '
            f'fill="none" stroke="{WARM_IVORY}" stroke-width="{_fmt(max(1.6, 3.6 * sc))}" '
            f'stroke-linecap="round" opacity="0.90"/>'
        )
        parts.append(f'<g id="{gid}_splash">{"".join(sp_parts)}</g>')

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Internal Helpers for Composing Lord Shiva Cleanly Across All 5 Views
# ---------------------------------------------------------------------------
def _strip_legacy_shiva_ganga(fig: object, view: str) -> None:
    """Remove only the legacy static #8db6c8 Ganga tube on a fresh Figure instance
    (preserving Shiva's crescent moon, jatamukuta, and all other layers untouched)."""
    layers = getattr(fig, "layers", None)
    if not isinstance(layers, dict):
        return

    if view == "front":
        hw = layers.get("headwear", [])
        new_hw: List[str] = []
        for item in hw:
            if "#8db6c8" in item and 'M536 410' in item:
                # Keep the glowing crescent moon (everything before M536 410)
                cut_idx = item.find('<path d="M536 410')
                if cut_idx > 0:
                    new_hw.append(item[:cut_idx])
            else:
                new_hw.append(item)
        layers["headwear"] = new_hw
    elif view == "3/4":
        hw = layers.get("headwear", [])
        new_hw = []
        for item in hw:
            if "#8db6c8" in item and 'M548 422' in item:
                cut_idx = item.find('<path d="M548 422')
                if cut_idx > 0:
                    new_hw.append(item[:cut_idx] + "</g>")
            else:
                new_hw.append(item)
        layers["headwear"] = new_hw
        bh = layers.get("backhair", [])
        layers["backhair"] = [
            item for item in bh
            if ("M548 424" not in item and "M524 416" not in item and "#8db6c8" not in item)
        ]
    elif view == "side":
        bh = layers.get("backhair", [])
        layers["backhair"] = [item for item in bh if "#8db6c8" not in item]


def _strip_birdseye_legacy_ganga(svg_str: str) -> str:
    """Remove the tiny static #8db6c8 Ganga paths in birdseye_characters_40_60 Shiva."""
    cleaned = re.sub(
        r'<path[^>]*stroke="#8db6c8"[^>]*/>', "", svg_str
    )
    cleaned = re.sub(
        r'<path[^>]*stroke="#b8dce8"[^>]*/>', "", cleaned
    )
    return cleaned


def _backdrop_svg(width: int, height: int, bg: str, style: str, gid: str) -> str:
    """Warm Kailash parchment-and-mist backdrop adhering strictly to crayon palette."""
    w = float(width)
    h = float(height)
    top_col = PARCHMENT_BG if bg == PARCHMENT_BG else bg
    bot_col = PARCHMENT_DEEP if style != "torrential_descent" else "#dfd2bc"
    aura_col = SAFFRON_GLOW if style == "serene_cascade" else (CELADON_PALE if style == "celestial_mist" else WARM_GOLD)
    return (
        f"<defs>"
        f'<linearGradient id="{gid}_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_col}"/>'
        f'<stop offset="100%" stop-color="{bot_col}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{gid}_aura" cx="50%" cy="38%" r="48%">'
        f'<stop offset="0%" stop-color="{WARM_IVORY}" stop-opacity="0.72"/>'
        f'<stop offset="52%" stop-color="{aura_col}" stop-opacity="0.24"/>'
        f'<stop offset="100%" stop-color="{top_col}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<rect width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{gid}_bg)"/>'
        f'<rect width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{gid}_aura)"/>'
        # Soft Kailash mountain ridge silhouette in warm parchment-mist tones
        f'<path d="M0 {_fmt(h * 0.78)} L{_fmt(w * 0.16)} {_fmt(h * 0.56)} '
        f'L{_fmt(w * 0.30)} {_fmt(h * 0.68)} L{_fmt(w * 0.48)} {_fmt(h * 0.48)} '
        f'L{_fmt(w * 0.68)} {_fmt(h * 0.66)} L{_fmt(w * 0.84)} {_fmt(h * 0.54)} '
        f'L{_fmt(w)} {_fmt(h * 0.74)} L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" '
        f'fill="{MOUNTAIN_MIST}" opacity="0.34" stroke="none"/>'
        f'<path d="M0 {_fmt(h * 0.85)} Q{_fmt(w * 0.25)} {_fmt(h * 0.79)} {_fmt(w * 0.50)} {_fmt(h * 0.84)} '
        f'T{_fmt(w)} {_fmt(h * 0.82)} L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" '
        f'fill="{MOUNTAIN_SLATE}" opacity="0.16" stroke="none"/>'
    )


# ---------------------------------------------------------------------------
# Public API 2: Complete Shiva + Animated Ganga Scene Composer
# ---------------------------------------------------------------------------
def shiva_ganga_flow_frame(
    view: str = "3/4",
    phase: float = 0.5,
    style: str = "serene_cascade",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Compose Lord Shiva with the realistic animated Ganga stream anchored cleanly
    to his *jatamukuta* topknot across `front`, `3/4`, `side`, `high_angle_40`,
    and `birdseye_60` views.

    Returns a complete standalone `<svg>` document string ready for CairoSVG or browser display.
    """
    v = _norm_view(view)
    ph = _safe_float(phase, 0.5) % 1.0
    st = _norm_style(style)
    w = max(160, int(round(_safe_float(width, 1280.0))))
    h = max(120, int(round(_safe_float(height, 720.0))))
    bg_col = str(bg or PARCHMENT_BG).strip()
    if bg_col.lower() in ("black", "white") or (bg_col.startswith("#") and len(bg_col) == 7 and bg_col[1:].lower() in ("0" * 6, "f" * 6)):
        bg_col = PARCHMENT_BG
    gid = _make_uid(uid or f"shg_{v}_{st}")

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        _backdrop_svg(w, h, bg_col, st, gid),
    ]

    if v in ("high_angle_40", "birdseye_60"):
        import birdseye_characters_40_60 as bc

        pitch = 40.0 if v == "high_angle_40" else 60.0
        cx = w * 0.56
        cy = h * (0.58 if v == "high_angle_40" else 0.54)
        char_scale = min(w / 1280.0, h / 720.0) * (1.28 if st == "celestial_mist" else 1.12)
        shiva_svg = bc.render_birdseye_character_svg(
            canon="shiva",
            camera_pitch_deg=pitch,
            action="idle",
            phase=ph,
            cx=cx,
            cy=cy,
            scale=char_scale,
            facing=1,
            uid=f"{gid}_be",
        )
        shiva_svg = _strip_birdseye_legacy_ganga(shiva_svg)
        # Exact 5th-tier jatamukuta apex in birdseye_characters_40_60 projection
        apex_dy = -125.3 if v == "high_angle_40" else -83.0
        origin_xy = (cx, cy + apex_dy * char_scale)
        ganga_svg = render_ganga_jet_svg(
            origin_xy=origin_xy,
            phase=ph,
            view=v,
            facing=1,
            scale=char_scale * 1.15,
            style=st,
            include_splash=True,
            uid=f"{gid}_jet",
        )
        parts.append(shiva_svg)
        parts.append(ganga_svg)
    else:
        import myth_gods

        mg_view = "three_quarter" if v == "3/4" else v
        em = "calm" if st != "torrential_descent" else "fierce"
        S = myth_gods.shiva(
            uid=f"{gid}_sh",
            em=em,
            view=mg_view,
            facing=1,
            halo=True,
        )
        _strip_legacy_shiva_ganga(S, v)

        # Design-space jatamukuta apex coordinates for myth_gods.shiva (facing=1)
        apex_design = {
            "front": (536.0, 410.0),
            "3/4": (548.0, 422.0),
            "side": (506.0, 396.0),
        }[v]

        # Figure.place(px, py, scale=ps) maps design-space head centre (540, 745) -> (px, py)
        unit = min(w / 1280.0, h / 720.0)
        if st == "celestial_mist":
            # Intimate close-up framing showcasing Shiva's face, crown, crescent moon & luminous mist ribbon
            fig_scale = unit * 0.78
            px = w * 0.58
            py = h * 0.64
            jet_scale = unit * 1.15
            splash_on = False
        else:
            # Full-body heroic framing with ample headroom above jatamukuta & zero clipping
            fig_scale = unit * 0.36
            px = w * 0.58
            py = h * (0.405 if st == "torrential_descent" else 0.38)
            jet_scale = unit * (0.98 if st == "torrential_descent" else 1.02)
            splash_on = True

        # Subtle breathing float for living anime feel
        breath_dy = math.sin(2.0 * math.pi * ph) * 2.0 * unit
        py += breath_dy

        # Exact screen-space anchor of Shiva's jatamukuta apex
        ox = px + (apex_design[0] - 540.0) * fig_scale
        oy = py + (apex_design[1] - 745.0) * fig_scale

        # Assemble Shiva SVG via Figure.svg() inside our transform
        S.place(px, py, scale=fig_scale)
        shiva_defs = "".join(getattr(S, "defs", []))
        if shiva_defs:
            parts.append(f"<defs>{shiva_defs}</defs>")
        parts.append(S.svg())

        ganga_svg = render_ganga_jet_svg(
            origin_xy=(ox, oy),
            phase=ph,
            view=v,
            facing=1,
            scale=jet_scale,
            style=st,
            include_splash=splash_on,
            uid=f"{gid}_jet",
        )
        parts.append(ganga_svg)

    parts.append("</svg>")
    return "".join(parts)
