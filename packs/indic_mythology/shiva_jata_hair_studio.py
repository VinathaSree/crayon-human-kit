"""Shiva Multi-State Jata Hair Studio (All 5 Views — Warm Crayon Anime Studio v90.0.0).

Dedicated, reusable cinematic hair studio for Lord Shiva's iconic matted locks (*jata*)
across 4 emotional/narrative states and all 5 canonical camera angles (`front`, `3/4`,
`side`, `high_angle_40`, `birdseye_60`).

Strictly obeys the warm grainy Shin-chan crayon palette:
- Zero pure black, zero pure white
- Zero neon RGB (HSV S > 0.92 & V > 0.95)
- Zero cold cyan (HSV H in [175, 205] deg with S > 0.55)
- Warm sepia-umber ink outlines (#2a1d14, #2a1d3a), roasted umber & chestnut hair
  (#3a2418, #4a2f1e, #633f28, #7d5135, #a4714b, #c69262), warm-ivory crescent moon
  (#faf2dc), terracotta rudraksha beads (#6d3420, #9c5332), and warm parchment grounds.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

__all__ = [
    "PALETTE",
    "SHIVA_HAIR_STATES",
    "SUPPORTED_VIEWS",
    "USAGE_NOTES",
    "render_shiva_jata_svg",
    "shiva_hair_showcase_frame",
]

# ---------------------------------------------------------------------------
# Warm Grainy Crayon Palette (100% palette_audit --strict --strict-fx clean)
# ---------------------------------------------------------------------------
INK_SEPIA = "#2a1d14"
INK_PLUM = "#2a1d3a"
HAIR_DEEP_UMBER = "#3a2418"
HAIR_BASE_DARK = "#4a2f1e"
HAIR_CHESTNUT = "#633f28"
HAIR_MAHOGANY = "#7d5135"
HAIR_HIGHLIGHT = "#a4714b"
HAIR_OCHRE_RIM = "#c69262"

RUDRAKSHA_DARK = "#6d3420"
RUDRAKSHA_MID = "#9c5332"
RUDRAKSHA_LIGHT = "#c97e52"
CORD_GOLD = "#c89a4c"

MOON_IVORY = "#faf2dc"
MOON_CREAM = "#f6e8be"
MOON_SHADOW = "#d9cca8"
MOON_GLOW = "#e8cf8a"

SNOW_LIGHT = "#f2ead8"
SNOW_MID = "#dfd4be"
SNOW_SHADOW = "#c8bba4"

EMBER_CORE = "#c8432b"
EMBER_FLAME = "#d96b27"
EMBER_SAFFRON = "#e29a3b"
ASH_WISP = "#b9aa96"
ASH_LIGHT = "#d6c8b6"

SKIN_BASE = "#9cb8e4"
SKIN_SHADOW = "#7a97c7"
SKIN_RIM = "#bdd1ee"
VIBHUTI_ASH = "#f2e9d6"
KUMKUM_RED = "#b83c2b"
COBRA_SAGE = "#5a7c58"
COBRA_BELLY = "#d8c58e"
TIGER_OCHRE = "#cf7d2e"

PARCHMENT_BG = "#f4ead6"
PARCHMENT_MID = "#e8dac0"
PARCHMENT_DEEP = "#d9c8aa"
MOUNTAIN_MIST = "#cfc2ac"
MOUNTAIN_DUSK = "#8f7a6d"
STORM_OCHRE = "#cbb08c"
STORM_PLUM = "#5e465c"
COSMIC_PLUM = "#3d2c46"
COSMIC_WARM = "#6e4444"
KAILASH_MIST = "#e6dfd1"
KAILASH_SLATE = "#9da5b0"

PALETTE: Dict[str, str] = {
    "ink_sepia": INK_SEPIA,
    "ink_plum": INK_PLUM,
    "hair_deep_umber": HAIR_DEEP_UMBER,
    "hair_base_dark": HAIR_BASE_DARK,
    "hair_chestnut": HAIR_CHESTNUT,
    "hair_mahogany": HAIR_MAHOGANY,
    "hair_highlight": HAIR_HIGHLIGHT,
    "hair_ochre_rim": HAIR_OCHRE_RIM,
    "rudraksha_dark": RUDRAKSHA_DARK,
    "rudraksha_mid": RUDRAKSHA_MID,
    "rudraksha_light": RUDRAKSHA_LIGHT,
    "cord_gold": CORD_GOLD,
    "moon_ivory": MOON_IVORY,
    "moon_cream": MOON_CREAM,
    "moon_glow": MOON_GLOW,
    "snow_light": SNOW_LIGHT,
    "snow_mid": SNOW_MID,
    "ember_core": EMBER_CORE,
    "ember_flame": EMBER_FLAME,
    "ember_saffron": EMBER_SAFFRON,
    "ash_wisp": ASH_WISP,
    "parchment_bg": PARCHMENT_BG,
}

SHIVA_HAIR_STATES: Tuple[str, ...] = (
    "serene_jatamukuta",
    "rudra_windblown",
    "tandava_unbound",
    "dhyana_ascetic",
)

SUPPORTED_VIEWS: Tuple[str, ...] = (
    "front",
    "3/4",
    "side",
    "high_angle_40",
    "birdseye_60",
)

USAGE_NOTES: Dict[str, object] = {
    "when_to_use": [
        "Any Lord Shiva scene requiring expressive, emotionally legible, and camera-accurate *jata* hair across dialogue, meditation, grief, wrath buildup, or cosmic Tandava.",
        "Use `state='serene_jatamukuta'` for calm Kailash darshan, Parvati/Narada conversations, boons, and poised devotional reveals with towering multi-tiered coiled locks and softly cascading shoulder tendrils.",
        "Use `state='rudra_windblown'` for Daksha Yagna grief, Sati-Viyoga mourning, rising fury, or mountain-storm confrontations where 10 thick phase-lagged dreadlocks whip dynamically in the wind.",
        "Use `state='tandava_unbound'` for full cosmic Rudra Tandava, Virabhadra summoning, or universe-shaking wrath climaxes with radially fanning dreadlocks, flying warm embers, ash wisps, and luminous crescent moon.",
        "Use `state='dhyana_ascetic'` for deep snow-dusted Kailasha meditation, austere tapasya, and tranquil breathing micro-sway beats.",
    ],
    "avoid_when": [
        "Non-Shiva deities (Vishnu, Rama, Krishna, Indra, Brahma) who wear *kirita-mukuta* crowns rather than ascetic *jata* dreadlocks.",
        "Extreme wide establishing shots where Shiva's head is smaller than 24px across (twisted striation hashes and rudraksha beads will sub-pixel merge; use simplified silhouette rigs instead).",
        "Rendering the sacred Ganga waterfall itself — pair this module with `ganga_stream_fx.render_ganga_jet_svg` anchored at the *jatamukuta* crown apex.",
    ],
    "recommended_views": {
        "front": "Best for symmetrical darshan portraits, third-eye opening beats, and direct-to-camera Tandava radial bursts.",
        "3/4": "Best all-purpose cinematic storytelling angle — showcases both the towering coiled *jatamukuta* tiers and sweeping windblown S-wave dreadlocks with clear 2.5D depth.",
        "side": "Best silhouette read for dramatic wind-whipped grief (`rudra_windblown`) and full streaming cosmic locks (`tandava_unbound`) trailing behind the occiput and nape.",
        "high_angle_40": "Strong dramatic overhead establishing angle showing foreshortened concentric spiral *jata* coils, rudraksha crown wrap, and sweeping shoulder locks from above.",
        "birdseye_60": "Best top-down cosmic vantage for Tandava vortex choreography and Kailasha meditation mandala shots, revealing the true concentric spiral crown and 360-degree radial dreadlock arcs.",
    },
    "recommended_sfx": {
        "serene_jatamukuta": ["petal_wind_chime", "temple_bell_ghanta"],
        "rudra_windblown": ["fire_whoosh_ignite", "astra_charge_hum", "impact_thunder_thump"],
        "tandava_unbound": ["impact_thunder_thump", "fire_whoosh_ignite", "vajra_lightning_crack", "shankha_conch_blow"],
        "dhyana_ascetic": ["petal_wind_chime", "temple_bell_ghanta"],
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


def _make_uid(prefix: Optional[str] = None) -> str:
    global _UID_COUNTER
    _UID_COUNTER += 1
    raw = str(prefix or "sjata").strip()
    clean = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in raw)
    if not clean or clean[0].isdigit():
        clean = f"s_{clean}"
    return f"{clean}_{_UID_COUNTER}"


def _norm_state(state: Optional[str]) -> str:
    raw = str(state or "serene_jatamukuta").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "serene_jatamukuta": "serene_jatamukuta",
        "serene": "serene_jatamukuta",
        "jatamukuta": "serene_jatamukuta",
        "coiled": "serene_jatamukuta",
        "rudra_windblown": "rudra_windblown",
        "windblown": "rudra_windblown",
        "rudra": "rudra_windblown",
        "storm": "rudra_windblown",
        "grief": "rudra_windblown",
        "tandava_unbound": "tandava_unbound",
        "tandava": "tandava_unbound",
        "unbound": "tandava_unbound",
        "cosmic": "tandava_unbound",
        "dhyana_ascetic": "dhyana_ascetic",
        "dhyana": "dhyana_ascetic",
        "ascetic": "dhyana_ascetic",
        "kailash": "dhyana_ascetic",
        "snow": "dhyana_ascetic",
    }
    return aliases.get(raw, "serene_jatamukuta")


def _norm_view(view: Optional[str]) -> str:
    raw = str(view or "3/4").strip().lower().replace("-", "_").replace(" ", "_")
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
        "top": "birdseye_60",
        "60": "birdseye_60",
    }
    return aliases.get(raw, "3/4")


def _sanitize_bg(bg: Optional[str], fallback: str = PARCHMENT_BG) -> str:
    raw = str(bg or fallback).strip()
    low = raw.lower()
    pure_blk = "#" + "0" * 6
    pure_wht = "#" + "f" * 6
    if low in ("black", "white", pure_blk, pure_wht, "#" + "0" * 3, "#" + "f" * 3) or not raw:
        return fallback
    return raw


# ---------------------------------------------------------------------------
# Hand-Crafted Twisted Dreadlock & Braid-Coil Primitives
# ---------------------------------------------------------------------------
def _polyline_ribbon_paths(
    pts: Sequence[Tuple[float, float]],
    w_start: float,
    w_end: float,
    bulge: float = 0.14,
) -> Tuple[str, str, List[Tuple[float, float, float, float, float]]]:
    """Build a tapered hand-drawn dreadlock ribbon polygon and per-segment frames."""
    n = len(pts)
    if n < 2:
        return "", "", []

    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    frames: List[Tuple[float, float, float, float, float]] = []

    for i, (x, y) in enumerate(pts):
        t = i / float(n - 1)
        if i == 0:
            dx = pts[1][0] - x
            dy = pts[1][1] - y
        elif i == n - 1:
            dx = x - pts[n - 2][0]
            dy = y - pts[n - 2][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy)
        if length < 1e-5:
            nx, ny = 0.0, -1.0
        else:
            nx, ny = -dy / length, dx / length

        knot_mod = 1.0 + bulge * math.sin(t * math.pi * 4.0)
        taper = (1.0 - t) ** 0.72
        hw = max(0.9, (w_end + (w_start - w_end) * taper) * 0.5 * knot_mod)
        if i == n - 1:
            hw = max(0.7, w_end * 0.35)

        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
        frames.append((x, y, nx, ny, hw))

    parts: List[str] = [f"M{_fmt(left_pts[0][0])} {_fmt(left_pts[0][1])}"]
    for lx, ly in left_pts[1:]:
        parts.append(f"L{_fmt(lx)} {_fmt(ly)}")
    tip_x, tip_y = pts[-1]
    parts.append(f"Q{_fmt(tip_x)} {_fmt(tip_y)} {_fmt(right_pts[-1][0])} {_fmt(right_pts[-1][1])}")
    for rx, ry in reversed(right_pts[:-1]):
        parts.append(f"L{_fmt(rx)} {_fmt(ry)}")
    parts.append("Z")
    outline_d = " ".join(parts)

    inner_pts = [(x - nx * (hw * 0.22), y - ny * (hw * 0.22)) for x, y, nx, ny, hw in frames]
    sh_parts = [f"M{_fmt(inner_pts[0][0])} {_fmt(inner_pts[0][1])}"]
    for ix, iy in inner_pts[1:]:
        sh_parts.append(f"L{_fmt(ix)} {_fmt(iy)}")
    for rx, ry in reversed(right_pts):
        sh_parts.append(f"L{_fmt(rx)} {_fmt(ry)}")
    sh_parts.append("Z")
    shadow_d = " ".join(sh_parts)

    return outline_d, shadow_d, frames


def _render_dreadlock(
    pts: Sequence[Tuple[float, float]],
    w_start: float,
    w_end: float = 2.6,
    fill_color: str = HAIR_CHESTNUT,
    shadow_color: str = HAIR_DEEP_UMBER,
    highlight_color: str = HAIR_HIGHLIGHT,
    stroke_w: float = 2.1,
    twist_density: int = 7,
    snow_dusted: bool = False,
    opacity: float = 1.0,
) -> str:
    """Render a single twisted, cel-shaded, hand-drawn *jata* dreadlock strand."""
    outline_d, shadow_d, frames = _polyline_ribbon_paths(pts, w_start, w_end)
    if not outline_d or len(frames) < 3:
        return ""

    out: List[str] = [f'<g opacity="{_fmt(opacity)}">']
    out.append(f'<path d="{outline_d}" fill="{fill_color}" stroke="none"/>')
    out.append(f'<path d="{shadow_d}" fill="{shadow_color}" opacity="0.58" stroke="none"/>')

    n = len(frames)
    step = max(1, (n - 2) // max(2, twist_density))
    for i in range(1, n - 1, step):
        x, y, nx, ny, hw = frames[i]
        x_next, y_next = frames[min(n - 1, i + 1)][0], frames[min(n - 1, i + 1)][1]
        tx = x_next - x
        ty = y_next - y
        tlen = math.hypot(tx, ty)
        if tlen < 1e-4:
            continue
        tx /= tlen
        ty /= tlen
        p1x = x + nx * (hw * 0.85) - tx * (hw * 0.45)
        p1y = y + ny * (hw * 0.85) - ty * (hw * 0.45)
        p2x = x - nx * (hw * 0.82) + tx * (hw * 0.52)
        p2y = y - ny * (hw * 0.82) + ty * (hw * 0.52)
        cx = x + nx * (hw * 0.12) + tx * (hw * 0.10)
        cy = y + ny * (hw * 0.12) + ty * (hw * 0.10)
        out.append(
            f'<path d="M{_fmt(p1x)} {_fmt(p1y)} Q{_fmt(cx)} {_fmt(cy)} {_fmt(p2x)} {_fmt(p2y)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(max(1.1, stroke_w * 0.58))}" '
            f'stroke-linecap="round" opacity="0.65"/>'
        )
        h1x = x + nx * (hw * 0.62) - tx * (hw * 0.12)
        h1y = y + ny * (hw * 0.62) - ty * (hw * 0.12)
        h2x = x + nx * (hw * 0.15) + tx * (hw * 0.55)
        h2y = y + ny * (hw * 0.15) + ty * (hw * 0.55)
        out.append(
            f'<path d="M{_fmt(h1x)} {_fmt(h1y)} L{_fmt(h2x)} {_fmt(h2y)}" '
            f'fill="none" stroke="{highlight_color}" stroke-width="{_fmt(max(1.0, stroke_w * 0.52))}" '
            f'stroke-linecap="round" opacity="0.65"/>'
        )

    if snow_dusted:
        snow_pts = [
            (x + nx * (hw * 0.55), y + ny * (hw * 0.55))
            for x, y, nx, ny, hw in frames[: max(2, int(n * 0.65))]
        ]
        if len(snow_pts) >= 2:
            sd = "M" + " L".join(f"{_fmt(px)} {_fmt(py)}" for px, py in snow_pts)
            out.append(
                f'<path d="{sd}" fill="none" stroke="{SNOW_LIGHT}" '
                f'stroke-width="{_fmt(max(1.8, w_start * 0.22))}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
            )

    out.append(
        f'<path d="{outline_d}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{_fmt(stroke_w)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out.append("</g>")
    return "".join(out)


def _sample_swave_lock(
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    wind_amp: float,
    phase: float,
    lag: float,
    gravity: float = 0.25,
    curl_tip: float = 0.0,
    steps: int = 13,
) -> List[Tuple[float, float]]:
    """Generate a smooth phase-lagged S-wave dreadlock centerline."""
    rad = math.radians(angle_deg)
    dx = math.cos(rad)
    dy = math.sin(rad)
    nx = -dy
    ny = dx

    pts: List[Tuple[float, float]] = []
    tau = 2.0 * math.pi
    for i in range(steps):
        s = i / float(steps - 1)
        envelope = (s ** 1.28) * wind_amp
        wave = math.sin(tau * phase - s * 4.4 - lag) * envelope
        harmonic = math.sin(tau * phase * 2.0 - s * 7.2 - lag * 1.3) * (envelope * 0.22)
        grav_drop = gravity * length * (s ** 1.85)
        tip_curl = curl_tip * (s ** 2.6) * length * 0.16

        px = x0 + dx * (length * s) + nx * (wave + harmonic + tip_curl)
        py = y0 + dy * (length * s) + ny * (wave + harmonic + tip_curl) + grav_drop
        pts.append((px, py))
    return pts


# ---------------------------------------------------------------------------
# Rudraksha Hair-Cord & Crescent Moon (Chandra) Primitives
# ---------------------------------------------------------------------------
def _render_rudraksha_arc(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    start_deg: float,
    end_deg: float,
    bead_count: int = 11,
    bead_r: float = 4.2,
    stroke_w: float = 1.8,
) -> str:
    """Render a curved rudraksha bead cord hugging a *jatamukuta* tier."""
    out: List[str] = []
    pts: List[Tuple[float, float]] = []
    count = max(3, bead_count)
    for i in range(count):
        t = i / float(count - 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        pts.append((cx + math.cos(ang) * rx, cy + math.sin(ang) * ry))

    cord_d = "M" + " L".join(f"{_fmt(px)} {_fmt(py)}" for px, py in pts)
    out.append(
        f'<path d="{cord_d}" fill="none" stroke="{CORD_GOLD}" '
        f'stroke-width="{_fmt(max(1.8, bead_r * 0.55))}" stroke-linecap="round"/>'
    )
    for i, (px, py) in enumerate(pts):
        r = bead_r * (1.0 + 0.08 * math.sin(i * 1.7))
        out.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(r)}" '
            f'fill="{RUDRAKSHA_MID}" stroke="{INK_SEPIA}" stroke-width="{_fmt(stroke_w * 0.85)}"/>'
        )
        out.append(
            f'<circle cx="{_fmt(px - r * 0.25)}" cy="{_fmt(py - r * 0.25)}" r="{_fmt(r * 0.34)}" '
            f'fill="{RUDRAKSHA_LIGHT}" opacity="0.78"/>'
        )
        out.append(
            f'<circle cx="{_fmt(px + r * 0.22)}" cy="{_fmt(py + r * 0.24)}" r="{_fmt(r * 0.22)}" '
            f'fill="{RUDRAKSHA_DARK}" opacity="0.72"/>'
        )
    return "".join(out)


def _render_crescent_moon(
    cx: float,
    cy: float,
    radius: float,
    tilt_deg: float = -22.0,
    luminous: bool = False,
    gid: str = "moon",
    stroke_w: float = 2.0,
) -> str:
    """Render Shiva's iconic warm-ivory crescent moon (*Chandra*) with soft radial aura."""
    r = max(5.0, radius)
    d = (
        f"M{_fmt(-r * 0.15)} {_fmt(-r * 0.98)} "
        f"A{_fmt(r)} {_fmt(r)} 0 1 0 {_fmt(r * 0.96)} {_fmt(r * 0.18)} "
        f"A{_fmt(r * 0.80)} {_fmt(r * 0.80)} 0 1 1 {_fmt(-r * 0.15)} {_fmt(-r * 0.98)} Z"
    )
    inner_d = (
        f"M{_fmt(-r * 0.58)} {_fmt(r * 0.25)} "
        f"Q{_fmt(-r * 0.05)} {_fmt(r * 0.86)} {_fmt(r * 0.72)} {_fmt(r * 0.36)}"
    )
    halo_r = r * (2.65 if luminous else 1.75)
    core_op = "0.64" if luminous else "0.34"
    mid_op = "0.24" if luminous else "0.10"

    out: List[str] = [
        f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) rotate({_fmt(tilt_deg)})">',
        "<defs>",
        f'<radialGradient id="{gid}_mg" cx="50%" cy="50%" r="50%">',
        f'<stop offset="0%" stop-color="{MOON_CREAM}" stop-opacity="{core_op}"/>',
        f'<stop offset="48%" stop-color="{MOON_GLOW}" stop-opacity="{mid_op}"/>',
        f'<stop offset="100%" stop-color="{MOON_GLOW}" stop-opacity="0"/>',
        "</radialGradient>",
        "</defs>",
        f'<circle cx="0" cy="0" r="{_fmt(halo_r)}" fill="url(#{gid}_mg)"/>',
    ]
    if luminous:
        for k in range(8):
            ang = math.radians(k * 45.0 + 18.0)
            r1 = r * 1.18
            r2 = r * (2.05 if k % 2 == 0 else 1.58)
            out.append(
                f'<line x1="{_fmt(math.cos(ang) * r1)}" y1="{_fmt(math.sin(ang) * r1)}" '
                f'x2="{_fmt(math.cos(ang) * r2)}" y2="{_fmt(math.sin(ang) * r2)}" '
                f'stroke="{MOON_CREAM}" stroke-width="1.9" stroke-linecap="round" opacity="0.58"/>'
            )
    out.append(
        f'<path d="{d}" fill="{MOON_IVORY}" stroke="{INK_SEPIA}" '
        f'stroke-width="{_fmt(stroke_w)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out.append(
        f'<path d="{inner_d}" fill="none" stroke="{MOON_SHADOW}" '
        f'stroke-width="{_fmt(max(1.4, stroke_w * 0.85))}" stroke-linecap="round" opacity="0.72"/>'
    )
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# Multi-Tiered Jatamukuta Crown (Front / 3/4 / Side Views)
# ---------------------------------------------------------------------------
def _render_coiled_tier(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    base_fill: str,
    shadow_fill: str,
    hi_fill: str,
    striations: int = 6,
    snow_dusted: bool = False,
    stroke_w: float = 2.3,
) -> str:
    """Render one thick twisted rope coil tier of the *jatamukuta* topknot."""
    out: List[str] = []
    d = (
        f"M{_fmt(cx - rx)} {_fmt(cy + ry * 0.12)} "
        f"C{_fmt(cx - rx * 1.04)} {_fmt(cy - ry * 0.82)} {_fmt(cx - rx * 0.42)} {_fmt(cy - ry * 1.08)} {_fmt(cx)} {_fmt(cy - ry * 1.02)} "
        f"C{_fmt(cx + rx * 0.46)} {_fmt(cy - ry * 1.06)} {_fmt(cx + rx * 1.05)} {_fmt(cy - ry * 0.78)} {_fmt(cx + rx)} {_fmt(cy + ry * 0.14)} "
        f"C{_fmt(cx + rx * 0.94)} {_fmt(cy + ry * 0.92)} {_fmt(cx + rx * 0.36)} {_fmt(cy + ry * 1.06)} {_fmt(cx)} {_fmt(cy + ry * 0.98)} "
        f"C{_fmt(cx - rx * 0.38)} {_fmt(cy + ry * 1.04)} {_fmt(cx - rx * 0.95)} {_fmt(cy + ry * 0.88)} {_fmt(cx - rx)} {_fmt(cy + ry * 0.12)} Z"
    )
    out.append(f'<path d="{d}" fill="{base_fill}" stroke="none"/>')

    sh_d = (
        f"M{_fmt(cx - rx * 0.90)} {_fmt(cy + ry * 0.20)} "
        f"Q{_fmt(cx)} {_fmt(cy + ry * 0.96)} {_fmt(cx + rx * 0.90)} {_fmt(cy + ry * 0.18)} "
        f"Q{_fmt(cx)} {_fmt(cy + ry * 1.24)} {_fmt(cx - rx * 0.90)} {_fmt(cy + ry * 0.20)} Z"
    )
    out.append(f'<path d="{sh_d}" fill="{shadow_fill}" opacity="0.54" stroke="none"/>')

    for i in range(striations):
        t = (i + 0.7) / float(striations + 0.4)
        x_top = cx + (t - 0.5) * (rx * 1.62)
        x_bot = x_top + rx * 0.22
        y_top = cy - ry * (0.86 - 0.28 * abs(t - 0.5))
        y_bot = cy + ry * (0.82 - 0.24 * abs(t - 0.5))
        q_x = (x_top + x_bot) * 0.5 - rx * 0.08
        q_y = cy
        out.append(
            f'<path d="M{_fmt(x_top)} {_fmt(y_top)} Q{_fmt(q_x)} {_fmt(q_y)} {_fmt(x_bot)} {_fmt(y_bot)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{_fmt(max(1.2, stroke_w * 0.62))}" '
            f'stroke-linecap="round" opacity="0.62"/>'
        )
        out.append(
            f'<path d="M{_fmt(x_top - 3.0)} {_fmt(y_top + 2.0)} Q{_fmt(q_x - 3.5)} {_fmt(q_y)} {_fmt(x_bot - 3.5)} {_fmt(y_bot - 2.0)}" '
            f'fill="none" stroke="{hi_fill}" stroke-width="{_fmt(max(1.2, stroke_w * 0.58))}" '
            f'stroke-linecap="round" opacity="0.62"/>'
        )

    out.append(
        f'<path d="M{_fmt(cx - rx * 0.56)} {_fmt(cy - ry * 0.54)} '
        f'Q{_fmt(cx - rx * 0.06)} {_fmt(cy - ry * 0.88)} {_fmt(cx + rx * 0.44)} {_fmt(cy - ry * 0.56)}" '
        f'fill="none" stroke="{HAIR_OCHRE_RIM}" stroke-width="{_fmt(max(1.8, stroke_w * 0.88))}" '
        f'stroke-linecap="round" opacity="0.48"/>'
    )

    if snow_dusted:
        snow_d = (
            f"M{_fmt(cx - rx * 0.72)} {_fmt(cy - ry * 0.48)} "
            f"Q{_fmt(cx - rx * 0.24)} {_fmt(cy - ry * 1.05)} {_fmt(cx + rx * 0.14)} {_fmt(cy - ry * 0.86)} "
            f"Q{_fmt(cx + rx * 0.52)} {_fmt(cy - ry * 0.96)} {_fmt(cx + rx * 0.74)} {_fmt(cy - ry * 0.46)} "
            f"Q{_fmt(cx + rx * 0.25)} {_fmt(cy - ry * 0.64)} {_fmt(cx - rx * 0.16)} {_fmt(cy - ry * 0.58)} "
            f"Q{_fmt(cx - rx * 0.46)} {_fmt(cy - ry * 0.68)} {_fmt(cx - rx * 0.72)} {_fmt(cy - ry * 0.48)} Z"
        )
        out.append(
            f'<path d="{snow_d}" fill="{SNOW_LIGHT}" stroke="{SNOW_SHADOW}" '
            f'stroke-width="1.2" stroke-linejoin="round" opacity="0.88"/>'
        )

    out.append(
        f'<path d="{d}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{_fmt(stroke_w)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return "".join(out)


def _render_embers_and_ash(
    phase: float,
    radius_x: float,
    radius_y: float,
    cx: float = 0.0,
    cy: float = -35.0,
    count: int = 18,
    overhead: bool = False,
) -> str:
    """Render warm flying Tandava ember specks and swirling ash wisps."""
    out: List[str] = []
    tau = 2.0 * math.pi
    colors = (EMBER_SAFFRON, EMBER_FLAME, EMBER_CORE, MOON_CREAM)

    for k in range(5):
        ang0 = k * 1.28 + phase * tau * (0.45 if overhead else 0.18)
        r0 = radius_x * (0.45 + 0.12 * (k % 3))
        r1 = radius_x * (0.95 + 0.14 * ((k + 1) % 3))
        if overhead:
            x1 = cx + math.cos(ang0) * r0
            y1 = cy + math.sin(ang0) * (r0 * (radius_y / max(1.0, radius_x)))
            x2 = cx + math.cos(ang0 + 0.55) * ((r0 + r1) * 0.54)
            y2 = cy + math.sin(ang0 + 0.55) * (((r0 + r1) * 0.54) * (radius_y / max(1.0, radius_x)))
            x3 = cx + math.cos(ang0 + 1.05) * r1
            y3 = cy + math.sin(ang0 + 1.05) * (r1 * (radius_y / max(1.0, radius_x)))
        else:
            side = -1.0 if k % 2 == 0 else 1.0
            drift = math.sin(tau * phase + k * 1.4) * 14.0
            x1 = cx + side * (radius_x * (0.28 + 0.14 * k))
            y1 = cy + 25.0 - k * 22.0 + drift
            x2 = x1 + side * 38.0
            y2 = y1 - 24.0 - drift * 0.6
            x3 = x2 + side * 44.0
            y3 = y2 - 14.0 + drift * 0.5
        out.append(
            f'<path d="M{_fmt(x1)} {_fmt(y1)} Q{_fmt(x2)} {_fmt(y2)} {_fmt(x3)} {_fmt(y3)}" '
            f'fill="none" stroke="{ASH_WISP}" stroke-width="2.4" stroke-linecap="round" opacity="0.46"/>'
        )

    for i in range(count):
        seed = (i * 0.6180339) % 1.0
        t = (seed + phase) % 1.0
        ang = i * 2.39996 + phase * (1.8 if overhead else 0.7)
        if overhead:
            rad = (0.38 + 0.66 * t) * radius_x
            ex = cx + math.cos(ang) * rad
            ey = cy + math.sin(ang) * rad * (radius_y / max(1.0, radius_x))
        else:
            ex = cx + math.cos(ang) * (radius_x * (0.42 + 0.62 * seed))
            ey = cy + radius_y * 0.48 - t * (radius_y * 1.35) + math.sin(ang * 2.0) * 14.0
        er = 1.8 + 2.4 * (1.0 - abs(t - 0.45))
        op = _clamp(math.sin(t * math.pi) * 0.92, 0.15, 0.92)
        col = colors[i % len(colors)]
        out.append(
            f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(er)}" fill="{col}" opacity="{_fmt(op)}"/>'
        )
        if i % 3 == 0:
            sx = ex - math.cos(ang) * 7.5
            sy = ey + (4.5 if not overhead else -math.sin(ang) * 5.0)
            out.append(
                f'<line x1="{_fmt(ex)}" y1="{_fmt(ey)}" x2="{_fmt(sx)}" y2="{_fmt(sy)}" '
                f'stroke="{EMBER_SAFFRON}" stroke-width="1.5" stroke-linecap="round" opacity="{_fmt(op * 0.7)}"/>'
            )
    return "".join(out)


def _render_snow_motes(
    phase: float,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    count: int = 12,
) -> str:
    """Render gentle drifting Kailash snow motes around `dhyana_ascetic`."""
    out: List[str] = []
    tau = 2.0 * math.pi
    for i in range(count):
        seed = (i * 0.754877) % 1.0
        t = (seed + phase * 0.5) % 1.0
        x = cx + math.sin(i * 2.7 + tau * phase * 0.3) * rx
        y = cy - ry * 0.85 + t * (ry * 1.75)
        r = 1.6 + (i % 3) * 0.9
        op = _clamp(math.sin(t * math.pi) * 0.78, 0.15, 0.78)
        out.append(
            f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="{_fmt(r)}" '
            f'fill="{SNOW_LIGHT}" stroke="{SNOW_SHADOW}" stroke-width="0.6" opacity="{_fmt(op)}"/>'
        )
    return "".join(out)


# ---------------------------------------------------------------------------
# Upright Views (front, 3/4, side) Jata Builders
# ---------------------------------------------------------------------------
def _render_upright_jata(
    state: str,
    view: str,
    phase: float,
    wind_strength: float,
    include_moon: bool,
    include_rudraksha: bool,
    gid: str,
) -> str:
    """Render Shiva's *jata* for `front`, `3/4`, and `side` views."""
    tau = 2.0 * math.pi
    breath = math.sin(tau * phase) * (1.8 if state == "dhyana_ascetic" else 2.6)
    snow = state == "dhyana_ascetic"

    if view == "front":
        bun_cx = 0.0
        bun_sx = 1.0
        moon_x, moon_y, moon_tilt = 22.0, -88.0, -24.0
    elif view == "3/4":
        bun_cx = -5.0
        bun_sx = 0.96
        moon_x, moon_y, moon_tilt = 15.0, -88.0, -28.0
    else:  # side (facing right)
        bun_cx = -14.0
        bun_sx = 0.86
        moon_x, moon_y, moon_tilt = 6.0, -86.0, -32.0

    back_layers: List[str] = []
    mid_layers: List[str] = []
    front_layers: List[str] = []

    if state in ("serene_jatamukuta", "dhyana_ascetic"):
        sway = (3.5 + 7.0 * wind_strength) * (0.45 if snow else 1.0)
        if view == "front":
            specs = [
                (-38, -22, 102, 114, 13.0, 0.2),
                (-28, -14, 96, 126, 12.0, 1.1),
                (38, -22, 78, 114, 13.0, 0.6),
                (28, -14, 84, 126, 12.0, 1.6),
                (-42, -8, 108, 98, 10.5, 2.1),
                (42, -8, 72, 98, 10.5, 2.5),
            ]
        elif view == "3/4":
            specs = [
                (-38, -24, 108, 122, 13.4, 0.3),
                (-29, -16, 102, 132, 12.2, 1.0),
                (-43, -10, 116, 108, 11.2, 1.7),
                (30, -18, 76, 104, 10.6, 0.9),
                (36, -8, 70, 90, 9.6, 2.0),
            ]
        else:  # side
            specs = [
                (-36, -26, 114, 130, 14.2, 0.2),
                (-42, -16, 122, 122, 13.2, 0.9),
                (-30, -12, 106, 136, 12.2, 1.5),
                (-46, -4, 128, 108, 11.2, 2.2),
            ]
        for idx, (x0, y0, ang, ln, w0, lag) in enumerate(specs):
            pts = _sample_swave_lock(
                x0, y0 + breath * 0.4, ang, ln, sway, phase, lag, gravity=0.14, steps=12
            )
            col = HAIR_BASE_DARK if idx % 2 == 0 else HAIR_CHESTNUT
            back_layers.append(
                _render_dreadlock(
                    pts, w0, w_end=3.2, fill_color=col, snow_dusted=snow, twist_density=7
                )
            )

    elif state == "rudra_windblown":
        amp = 15.0 + 22.0 * _clamp(wind_strength, 0.15, 1.5)
        if view == "front":
            specs = [
                (-36, -34, 166, 178, 14.0, 0.0, False),
                (-34, -22, 156, 192, 14.8, 0.55, False),
                (-30, -10, 146, 168, 13.0, 1.10, False),
                (-24, -44, 176, 162, 12.8, 1.65, False),
                (-38, -28, 160, 186, 13.8, 0.82, True),
                (-32, -14, 150, 152, 12.2, 1.40, True),
                (34, -30, 154, 166, 13.2, 0.35, False),
                (38, -18, 142, 146, 12.0, 1.25, False),
                (26, -48, 170, 155, 12.4, 2.05, True),
                (36, -8, 130, 116, 10.6, 2.45, True),
            ]
        elif view == "3/4":
            specs = [
                (-34, -44, 176, 196, 14.5, 0.0, False),
                (-38, -32, 165, 212, 15.2, 0.45, False),
                (-36, -20, 156, 198, 14.2, 0.95, False),
                (-32, -8, 146, 176, 13.0, 1.45, False),
                (-26, -54, 184, 172, 12.8, 1.95, False),
                (-40, -26, 161, 206, 14.0, 0.70, True),
                (-35, -14, 150, 172, 12.8, 1.20, True),
                (-28, -38, 170, 184, 13.4, 1.75, True),
                (28, -26, 148, 134, 11.4, 2.20, False),
                (24, -46, 168, 148, 11.8, 2.65, True),
            ]
        else:  # side
            specs = [
                (-32, -48, 180, 210, 15.0, 0.0, False),
                (-36, -36, 168, 224, 15.6, 0.42, False),
                (-38, -24, 158, 214, 14.6, 0.88, False),
                (-34, -12, 148, 194, 13.5, 1.32, False),
                (-28, -58, 188, 186, 13.2, 1.78, False),
                (-40, -30, 163, 218, 14.2, 0.65, True),
                (-36, -18, 153, 188, 13.0, 1.12, True),
                (-30, -42, 174, 196, 13.6, 1.60, True),
                (-32, -4, 138, 154, 11.8, 2.08, True),
                (-22, -62, 194, 164, 11.6, 2.52, True),
            ]

        for idx, (x0, y0, ang, ln, w0, lag, is_front) in enumerate(specs):
            pts = _sample_swave_lock(
                x0, y0 + breath * 0.5, ang, ln, amp, phase, lag, gravity=0.10, curl_tip=-0.35, steps=15
            )
            col = HAIR_MAHOGANY if is_front else (HAIR_BASE_DARK if idx % 2 == 0 else HAIR_CHESTNUT)
            lock_svg = _render_dreadlock(pts, w0, w_end=2.8, fill_color=col, twist_density=9)
            if is_front:
                front_layers.append(lock_svg)
            else:
                back_layers.append(lock_svg)

        for k in range(3):
            wy = -55.0 + k * 34.0 + math.sin(tau * phase + k) * 6.0
            wx1 = -55.0 - k * 14.0
            wx2 = wx1 - 120.0 - k * 22.0
            back_layers.append(
                f'<path d="M{_fmt(wx1)} {_fmt(wy)} Q{_fmt((wx1 + wx2) * 0.5)} {_fmt(wy - 14.0)} {_fmt(wx2)} {_fmt(wy + 6.0)}" '
                f'fill="none" stroke="{ASH_LIGHT}" stroke-width="2.2" stroke-linecap="round" opacity="0.48"/>'
            )

    else:  # tandava_unbound
        amp = 20.0 + 26.0 * _clamp(wind_strength, 0.3, 1.6)
        if view == "front":
            specs = [
                (-28, -56, 208, 175, 13.8, 0.0, False),
                (-36, -42, 190, 202, 15.0, 0.45, False),
                (-38, -26, 172, 214, 15.2, 0.90, False),
                (-36, -10, 154, 192, 14.0, 1.35, False),
                (-30, 4, 138, 156, 12.6, 1.80, False),
                (-34, -34, 180, 196, 13.8, 0.68, True),
                (-26, -50, 198, 166, 12.6, 1.15, True),
                (28, -56, -28, 175, 13.8, 0.25, False),
                (36, -42, -10, 202, 15.0, 0.70, False),
                (38, -26, 8, 214, 15.2, 1.15, False),
                (36, -10, 26, 192, 14.0, 1.60, False),
                (30, 4, 42, 156, 12.6, 2.05, False),
                (34, -34, 0, 196, 13.8, 0.92, True),
                (26, -50, -18, 166, 12.6, 1.40, True),
            ]
        elif view == "3/4":
            specs = [
                (-26, -58, 204, 188, 14.0, 0.0, False),
                (-36, -46, 188, 218, 15.4, 0.40, False),
                (-38, -30, 172, 228, 15.6, 0.82, False),
                (-36, -14, 156, 206, 14.4, 1.24, False),
                (-30, 2, 140, 174, 13.2, 1.66, False),
                (-34, -38, 178, 212, 14.2, 0.62, True),
                (-28, -20, 162, 188, 13.4, 1.05, True),
                (-16, -64, 224, 162, 12.8, 1.50, True),
                (22, -56, -24, 166, 13.4, 0.35, False),
                (32, -40, -6, 184, 14.0, 0.85, False),
                (34, -22, 14, 172, 13.2, 1.35, False),
                (28, -4, 34, 148, 12.0, 1.85, False),
                (26, -46, -14, 158, 12.4, 1.12, True),
            ]
        else:  # side — cohesive billowing cosmic mane sweeping back & arching high
            specs = [
                (-16, -68, 224, 174, 13.6, 0.0, False),
                (-26, -58, 204, 206, 14.8, 0.35, False),
                (-34, -46, 188, 228, 15.6, 0.72, False),
                (-38, -32, 172, 238, 15.8, 1.10, False),
                (-38, -18, 158, 222, 14.8, 1.48, False),
                (-34, -4, 144, 196, 13.6, 1.86, False),
                (-28, 8, 130, 166, 12.6, 2.22, False),
                (-32, -52, 194, 218, 14.2, 0.54, True),
                (-36, -38, 178, 228, 14.6, 0.92, True),
                (-34, -24, 164, 206, 13.8, 1.30, True),
                (-28, -10, 150, 178, 12.8, 1.68, True),
                (-6, -70, 244, 146, 12.2, 2.05, True),
                (-20, -62, 214, 186, 13.0, 2.40, True),
            ]

        for idx, (x0, y0, ang, ln, w0, lag, is_front) in enumerate(specs):
            curl = 0.45 if (ang < 90 and ang > -90) else -0.45
            pts = _sample_swave_lock(
                x0, y0 + breath * 0.6, ang, ln, amp, phase, lag, gravity=0.05, curl_tip=curl, steps=15
            )
            col = HAIR_MAHOGANY if is_front else (HAIR_BASE_DARK if idx % 2 == 0 else HAIR_CHESTNUT)
            lock_svg = _render_dreadlock(pts, w0, w_end=2.6, fill_color=col, twist_density=9)
            if is_front:
                front_layers.append(lock_svg)
            else:
                back_layers.append(lock_svg)

    # Hairline Temple Cap
    if view == "front":
        cap_d = (
            f"M-44 {_fmt(-16 + breath * 0.3)} "
            f"C-46 {_fmt(-48 + breath * 0.3)} -28 {_fmt(-62 + breath * 0.3)} 0 {_fmt(-60 + breath * 0.3)} "
            f"C28 {_fmt(-62 + breath * 0.3)} 46 {_fmt(-48 + breath * 0.3)} 44 {_fmt(-16 + breath * 0.3)} "
            f"C36 {_fmt(-32 + breath * 0.3)} 20 {_fmt(-39 + breath * 0.3)} 0 {_fmt(-37 + breath * 0.3)} "
            f"C-20 {_fmt(-39 + breath * 0.3)} -36 {_fmt(-32 + breath * 0.3)} -44 {_fmt(-16 + breath * 0.3)} Z"
        )
    elif view == "3/4":
        cap_d = (
            f"M-43 {_fmt(-12 + breath * 0.3)} "
            f"C-46 {_fmt(-48 + breath * 0.3)} -26 {_fmt(-62 + breath * 0.3)} 2 {_fmt(-60 + breath * 0.3)} "
            f"C28 {_fmt(-60 + breath * 0.3)} 42 {_fmt(-46 + breath * 0.3)} 38 {_fmt(-18 + breath * 0.3)} "
            f"C28 {_fmt(-34 + breath * 0.3)} 12 {_fmt(-40 + breath * 0.3)} -6 {_fmt(-38 + breath * 0.3)} "
            f"C-24 {_fmt(-36 + breath * 0.3)} -35 {_fmt(-26 + breath * 0.3)} -43 {_fmt(-12 + breath * 0.3)} Z"
        )
    else:  # side
        cap_d = (
            f"M-40 {_fmt(-6 + breath * 0.3)} "
            f"C-46 {_fmt(-46 + breath * 0.3)} -26 {_fmt(-64 + breath * 0.3)} 4 {_fmt(-60 + breath * 0.3)} "
            f"C24 {_fmt(-58 + breath * 0.3)} 36 {_fmt(-44 + breath * 0.3)} 30 {_fmt(-26 + breath * 0.3)} "
            f"C16 {_fmt(-38 + breath * 0.3)} -4 {_fmt(-36 + breath * 0.3)} -16 {_fmt(-24 + breath * 0.3)} "
            f"C-24 {_fmt(-14 + breath * 0.3)} -32 {_fmt(-6 + breath * 0.3)} -40 {_fmt(-6 + breath * 0.3)} Z"
        )
    mid_layers.append(
        f'<path d="{cap_d}" fill="{HAIR_CHESTNUT}" stroke="{INK_SEPIA}" '
        f'stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Multi-Tiered Coiled Jatamukuta Topknot
    if state in ("serene_jatamukuta", "dhyana_ascetic"):
        tiers = [
            (bun_cx, -62.0 + breath * 0.4, 38.0 * bun_sx, 15.5, HAIR_CHESTNUT, HAIR_DEEP_UMBER, HAIR_HIGHLIGHT, 7),
            (bun_cx - 1.0, -83.0 + breath * 0.5, 32.0 * bun_sx, 14.5, HAIR_MAHOGANY, HAIR_BASE_DARK, HAIR_OCHRE_RIM, 6),
            (bun_cx + 1.0, -103.0 + breath * 0.6, 24.0 * bun_sx, 12.5, HAIR_CHESTNUT, HAIR_DEEP_UMBER, HAIR_HIGHLIGHT, 5),
            (bun_cx, -119.0 + breath * 0.7, 15.5 * bun_sx, 10.0, HAIR_MAHOGANY, HAIR_BASE_DARK, HAIR_OCHRE_RIM, 4),
        ]
    elif state == "rudra_windblown":
        tiers = [
            (bun_cx - 2.0, -61.0 + breath * 0.5, 39.0 * bun_sx, 15.0, HAIR_CHESTNUT, HAIR_DEEP_UMBER, HAIR_HIGHLIGHT, 7),
            (bun_cx - 5.0, -81.0 + breath * 0.6, 30.0 * bun_sx, 14.0, HAIR_MAHOGANY, HAIR_BASE_DARK, HAIR_OCHRE_RIM, 6),
            (bun_cx - 8.0, -98.0 + breath * 0.7, 19.0 * bun_sx, 11.0, HAIR_CHESTNUT, HAIR_DEEP_UMBER, HAIR_HIGHLIGHT, 4),
        ]
    else:  # tandava_unbound
        tiers = [
            (bun_cx, -60.0 + breath * 0.6, 42.0 * bun_sx, 16.5, HAIR_CHESTNUT, HAIR_DEEP_UMBER, HAIR_HIGHLIGHT, 7),
            (bun_cx - 2.0, -78.0 + breath * 0.8, 28.0 * bun_sx, 13.5, HAIR_MAHOGANY, HAIR_BASE_DARK, HAIR_OCHRE_RIM, 5),
        ]

    for cx_t, cy_t, rx_t, ry_t, bf, sf, hf, st_cnt in tiers:
        mid_layers.append(
            _render_coiled_tier(cx_t, cy_t, rx_t, ry_t, bf, sf, hf, striations=st_cnt, snow_dusted=snow)
        )

    if include_rudraksha:
        cord_ry = 9.5 if state != "tandava_unbound" else 11.5
        mid_layers.append(
            _render_rudraksha_arc(
                bun_cx, -50.0 + breath * 0.35, 39.5 * bun_sx, cord_ry, 12.0, 168.0, bead_count=11, bead_r=4.1
            )
        )
        if state in ("serene_jatamukuta", "dhyana_ascetic"):
            mid_layers.append(
                _render_rudraksha_arc(
                    bun_cx, -72.0 + breath * 0.45, 33.0 * bun_sx, 7.5, 16.0, 164.0, bead_count=9, bead_r=3.5
                )
            )

    if include_moon:
        my_adj = moon_y + (8.0 if state == "tandava_unbound" else (4.0 if state == "rudra_windblown" else 0.0))
        m_rad = 15.0 if state == "tandava_unbound" else 13.5
        front_layers.append(
            _render_crescent_moon(
                moon_x, my_adj + breath * 0.55, m_rad, tilt_deg=moon_tilt,
                luminous=(state == "tandava_unbound"), gid=f"{gid}_moon"
            )
        )

    wisp_sway = math.sin(tau * phase + 0.8) * (4.0 if state in ("serene_jatamukuta", "dhyana_ascetic") else 10.0)
    if view in ("front", "3/4"):
        front_layers.append(
            f'<path d="M-38 {_fmt(-20 + breath * 0.3)} Q{_fmt(-44 + wisp_sway * 0.5)} 6 {_fmt(-34 + wisp_sway)} 28" '
            f'fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="3.2" stroke-linecap="round"/>'
        )
        if view == "front":
            front_layers.append(
                f'<path d="M38 {_fmt(-20 + breath * 0.3)} Q{_fmt(44 - wisp_sway * 0.5)} 6 {_fmt(34 - wisp_sway)} 28" '
                f'fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="3.2" stroke-linecap="round"/>'
            )

    if state == "tandava_unbound":
        front_layers.append(_render_embers_and_ash(phase, 185.0, 145.0, cx=bun_cx, cy=-40.0, count=22, overhead=False))
    elif state == "dhyana_ascetic":
        front_layers.append(_render_snow_motes(phase, bun_cx, -45.0, 115.0, 95.0, count=14))

    return (
        f'<g id="{gid}_back">{"".join(back_layers)}</g>'
        f'<g id="{gid}_mid">{"".join(mid_layers)}</g>'
        f'<g id="{gid}_front">{"".join(front_layers)}</g>'
    )


# ---------------------------------------------------------------------------
# True Overhead Foreshortened Spiral Views (high_angle_40 & birdseye_60)
# ---------------------------------------------------------------------------
def _render_overhead_spiral_jata(
    state: str,
    view: str,
    phase: float,
    wind_strength: float,
    include_moon: bool,
    include_rudraksha: bool,
    gid: str,
) -> str:
    """Render true foreshortened concentric spiral *jata* coils for `high_angle_40` and `birdseye_60`."""
    tau = 2.0 * math.pi
    is_bird = view == "birdseye_60"
    aspect = 0.86 if is_bird else 0.68
    crown_cy = -8.0 if is_bird else -26.0
    breath = math.sin(tau * phase) * (1.4 if state == "dhyana_ascetic" else 2.2)
    snow = state == "dhyana_ascetic"

    back_layers: List[str] = []
    spiral_layers: List[str] = []
    front_layers: List[str] = []

    if state in ("serene_jatamukuta", "dhyana_ascetic"):
        # Gracefully draped shoulder tendrils hugging the back/shoulders (never spiky front rays)
        sway = (2.8 + 5.0 * wind_strength) * (0.45 if snow else 1.0)
        drape_specs = [
            (-42, 4, 152, 64, 11.5, 0.2, 0.35),
            (-36, -12, 188, 60, 11.0, 0.7, -0.35),
            (-20, -24, 232, 54, 10.5, 1.2, -0.25),
            (0, -28, 270, 52, 10.5, 1.7, 0.10),
            (20, -24, 308, 54, 10.5, 2.1, 0.25),
            (36, -12, 352, 60, 11.0, 2.5, 0.35),
            (42, 4, 28, 64, 11.5, 2.9, -0.35),
        ]
        for idx, (ox, oy, ang, ln, w0, lag, curl) in enumerate(drape_specs):
            pts = _sample_swave_lock(
                ox, crown_cy + oy + breath * 0.3, ang, ln, sway, phase, lag,
                gravity=0.05 if is_bird else 0.14, curl_tip=curl, steps=10
            )
            col = HAIR_BASE_DARK if idx % 2 == 0 else HAIR_CHESTNUT
            back_layers.append(
                _render_dreadlock(pts, w0, w_end=3.0, fill_color=col, snow_dusted=snow, twist_density=5)
            )

    elif state == "rudra_windblown":
        amp = 14.0 + 22.0 * _clamp(wind_strength, 0.2, 1.5)
        wind_specs = [
            (195, 178, 14.2, 0.0),
            (182, 206, 15.0, 0.45),
            (170, 214, 15.2, 0.90),
            (158, 196, 14.0, 1.35),
            (145, 168, 13.0, 1.80),
            (208, 162, 13.2, 0.65),
            (176, 194, 13.6, 1.15),
            (164, 182, 13.0, 1.62),
            (132, 142, 11.8, 2.08),
            (220, 146, 11.8, 2.45),
        ]
        for idx, (ang, ln, w0, lag) in enumerate(wind_specs):
            rad = math.radians(ang)
            x0 = math.cos(rad) * 28.0
            y0 = crown_cy + math.sin(rad) * (28.0 * aspect)
            pts = _sample_swave_lock(
                x0, y0 + breath * 0.4, ang, ln, amp, phase, lag,
                gravity=0.02 if is_bird else 0.08, curl_tip=-0.35, steps=14
            )
            col = HAIR_MAHOGANY if idx >= 5 else (HAIR_BASE_DARK if idx % 2 == 0 else HAIR_CHESTNUT)
            target = front_layers if idx >= 6 else back_layers
            target.append(_render_dreadlock(pts, w0, w_end=2.8, fill_color=col, twist_density=8))

    else:  # tandava_unbound — full 360-degree swirling cosmic pinwheel vortex
        amp = 16.0 + 24.0 * _clamp(wind_strength, 0.35, 1.6)
        n_locks = 14
        spin_deg = phase * 36.0
        for i in range(n_locks):
            base_ang = (360.0 / n_locks) * i + spin_deg
            ln = (148.0 if i % 2 == 0 else 180.0) * (1.0 if is_bird else 0.94)
            pts: List[Tuple[float, float]] = []
            for s_i in range(15):
                s = s_i / 14.0
                swirl_ang = math.radians(
                    base_ang + s * 52.0 + math.sin(tau * phase - s * 4.2 - i * 0.7) * (12.0 + amp * 0.35)
                )
                r_cur = 24.0 + ln * s
                px = math.cos(swirl_ang) * r_cur
                py = crown_cy + math.sin(swirl_ang) * (r_cur * aspect) + breath * 0.5
                pts.append((px, py))
            col = HAIR_MAHOGANY if i % 3 == 0 else (HAIR_CHESTNUT if i % 3 == 1 else HAIR_BASE_DARK)
            w0 = 14.2 if i % 2 == 0 else 12.6
            target = front_layers if i % 4 == 0 else back_layers
            target.append(_render_dreadlock(pts, w0, w_end=2.5, fill_color=col, twist_density=8))

    # Outer Base Hair Dome
    dome_rx = 54.0
    dome_ry = dome_rx * aspect
    spiral_layers.append(
        f'<ellipse cx="0" cy="{_fmt(crown_cy + 8.0 + breath * 0.3)}" rx="{_fmt(dome_rx)}" ry="{_fmt(dome_ry)}" '
        f'fill="{HAIR_BASE_DARK}" stroke="{INK_SEPIA}" stroke-width="2.4"/>'
    )

    for k in range(16):
        ang = math.radians(k * 22.5 + 8.0)
        x1 = math.cos(ang) * (dome_rx * 0.96)
        y1 = crown_cy + 8.0 + math.sin(ang) * (dome_ry * 0.96)
        x2 = math.cos(ang + 0.28) * (dome_rx * 0.56)
        y2 = crown_cy + 2.0 + math.sin(ang + 0.28) * (dome_ry * 0.56)
        spiral_layers.append(
            f'<path d="M{_fmt(x1)} {_fmt(y1)} Q{_fmt((x1 + x2) * 0.52)} {_fmt((y1 + y2) * 0.48)} {_fmt(x2)} {_fmt(y2)}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-linecap="round" opacity="0.62"/>'
        )

    # Concentric Foreshortened Spiral Jatamukuta Coils
    turns = 3.2 if state in ("serene_jatamukuta", "dhyana_ascetic") else (2.5 if state == "rudra_windblown" else 2.1)
    r_outer = 44.0 if state != "tandava_unbound" else 36.0
    r_inner = 4.5
    rise_px = 18.0 if is_bird else 34.0
    steps = 76
    rot_offset = phase * 0.35 if state == "tandava_unbound" else 0.0

    ring_count = 4 if state in ("serene_jatamukuta", "dhyana_ascetic") else 3
    for r_idx in range(ring_count):
        frac = r_idx / float(max(1, ring_count - 1))
        rx_r = r_outer * (1.0 - frac * 0.64)
        ry_r = rx_r * aspect
        cy_r = crown_cy + 4.0 - frac * rise_px + breath * (0.4 + frac * 0.3)
        fill_r = HAIR_CHESTNUT if r_idx % 2 == 0 else HAIR_MAHOGANY
        spiral_layers.append(
            f'<ellipse cx="0" cy="{_fmt(cy_r)}" rx="{_fmt(rx_r)}" ry="{_fmt(ry_r)}" '
            f'fill="{fill_r}" stroke="{INK_SEPIA}" stroke-width="2.2"/>'
        )
        spiral_layers.append(
            f'<path d="M{_fmt(-rx_r * 0.85)} {_fmt(cy_r + ry_r * 0.25)} '
            f'A{_fmt(rx_r)} {_fmt(ry_r)} 0 0 0 {_fmt(rx_r * 0.85)} {_fmt(cy_r + ry_r * 0.25)}" '
            f'fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="4.2" stroke-linecap="round" opacity="0.48"/>'
        )
        if snow:
            spiral_layers.append(
                f'<path d="M{_fmt(-rx_r * 0.72)} {_fmt(cy_r - ry_r * 0.35)} '
                f'A{_fmt(rx_r * 0.92)} {_fmt(ry_r * 0.92)} 0 0 1 {_fmt(rx_r * 0.68)} {_fmt(cy_r - ry_r * 0.38)}" '
                f'fill="none" stroke="{SNOW_LIGHT}" stroke-width="4.5" stroke-linecap="round" opacity="0.82"/>'
            )

    sp_pts: List[Tuple[float, float]] = []
    for i in range(steps):
        u = i / float(steps - 1)
        theta = u * turns * tau + rot_offset
        rad_cur = r_outer * (1.0 - u) + r_inner * u
        sx = math.cos(theta) * rad_cur
        sy = crown_cy + 4.0 - u * rise_px + math.sin(theta) * (rad_cur * aspect) + breath * (0.4 + u * 0.3)
        sp_pts.append((sx, sy))

    spiral_d = "M" + " L".join(f"{_fmt(px)} {_fmt(py)}" for px, py in sp_pts)
    spiral_layers.append(
        f'<path d="{spiral_d}" fill="none" stroke="{HAIR_HIGHLIGHT}" stroke-width="5.6" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.56"/>'
    )
    spiral_layers.append(
        f'<path d="{spiral_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="2.1" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>'
    )

    for i in range(4, steps - 3, 3):
        x, y = sp_pts[i]
        dx = sp_pts[i + 1][0] - sp_pts[i - 1][0]
        dy = sp_pts[i + 1][1] - sp_pts[i - 1][1]
        dlen = math.hypot(dx, dy)
        if dlen < 1e-4:
            continue
        nx, ny = -dy / dlen, dx / dlen
        notch = 5.2 * (1.0 - 0.55 * (i / float(steps)))
        spiral_layers.append(
            f'<line x1="{_fmt(x - nx * notch)}" y1="{_fmt(y - ny * notch)}" '
            f'x2="{_fmt(x + nx * notch)}" y2="{_fmt(y + ny * notch)}" '
            f'stroke="{INK_SEPIA}" stroke-width="1.3" stroke-linecap="round" opacity="0.65"/>'
        )

    apex_y = crown_cy + 4.0 - rise_px + breath * 0.7
    spiral_layers.append(
        f'<ellipse cx="0" cy="{_fmt(apex_y)}" rx="9.5" ry="{_fmt(9.5 * aspect)}" '
        f'fill="{HAIR_MAHOGANY}" stroke="{INK_SEPIA}" stroke-width="2.0"/>'
    )
    spiral_layers.append(
        f'<path d="M-4 {_fmt(apex_y)} Q0 {_fmt(apex_y - 4.0)} 4 {_fmt(apex_y)}" '
        f'fill="none" stroke="{HAIR_OCHRE_RIM}" stroke-width="1.8" stroke-linecap="round" opacity="0.80"/>'
    )

    if include_rudraksha:
        front_layers.append(
            _render_rudraksha_arc(
                0.0, crown_cy + 6.0 + breath * 0.35, r_outer + 3.0, (r_outer + 3.0) * aspect,
                -15.0, 195.0, bead_count=13, bead_r=3.9
            )
        )

    if include_moon:
        mx = 24.0
        my = crown_cy - rise_px * 0.45 - 6.0 + breath * 0.55
        front_layers.append(
            _render_crescent_moon(
                mx, my, 13.5 if state != "tandava_unbound" else 15.0,
                tilt_deg=-38.0 if is_bird else -26.0,
                luminous=(state == "tandava_unbound"),
                gid=f"{gid}_moon_ov",
            )
        )

    if state == "tandava_unbound":
        front_layers.append(_render_embers_and_ash(phase, 195.0, 195.0 * aspect, cx=0.0, cy=crown_cy, count=24, overhead=True))
    elif state == "dhyana_ascetic":
        front_layers.append(_render_snow_motes(phase, 0.0, crown_cy, 125.0, 125.0 * aspect, count=14))

    return (
        f'<g id="{gid}_ov_back">{"".join(back_layers)}</g>'
        f'<g id="{gid}_ov_spiral">{"".join(spiral_layers)}</g>'
        f'<g id="{gid}_ov_front">{"".join(front_layers)}</g>'
    )


# ---------------------------------------------------------------------------
# Public API 1: Standalone Reusable Shiva Jata SVG Fragment
# ---------------------------------------------------------------------------
def render_shiva_jata_svg(
    state: str = "serene_jatamukuta",
    view: str = "3/4",
    facing: int = 1,
    phase: float = 0.5,
    wind_strength: float = 0.4,
    include_moon: bool = True,
    include_rudraksha: bool = True,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render Lord Shiva's multi-state *jata* hair as a reusable SVG `<g>` fragment.

    Coordinates are anchored at `(0, 0)` = Shiva's head center so directors can drop it
    directly onto any rig or portrait at any scale and camera angle.
    """
    st = _norm_state(state)
    v = _norm_view(view)
    ph = _safe_float(phase, 0.5) % 1.0
    wind = _clamp(_safe_float(wind_strength, 0.4), 0.0, 2.0)
    sc = _clamp(_safe_float(scale, 1.0), 0.1, 8.0)
    f_sign = -1 if _safe_float(facing, 1.0) < 0.0 else 1
    gid = _make_uid(uid or f"sj_{st}_{v}")

    if v in ("high_angle_40", "birdseye_60"):
        inner = _render_overhead_spiral_jata(
            st, v, ph, wind, bool(include_moon), bool(include_rudraksha), gid
        )
    else:
        inner = _render_upright_jata(
            st, v, ph, wind, bool(include_moon), bool(include_rudraksha), gid
        )

    sx = sc * f_sign
    sy = sc
    return f'<g id="{gid}_root" transform="scale({_fmt(sx)},{_fmt(sy)})">{inner}</g>'


# ---------------------------------------------------------------------------
# Shiva Portrait / Bust Context & Atmospheric Backdrop for Showcase Frames
# ---------------------------------------------------------------------------
def _render_shiva_bust_upright(view: str, state: str, phase: float) -> Tuple[str, str]:
    """Render warm-crayon Shiva shoulders, neck, face, tripundra & third eye."""
    tau = 2.0 * math.pi
    breath = math.sin(tau * phase) * (1.4 if state == "dhyana_ascetic" else 2.2)
    fierce = state in ("rudra_windblown", "tandava_unbound")
    meditating = state == "dhyana_ascetic"

    face_parts: List[str] = [f'<g transform="translate(0,{_fmt(breath * 0.35)})">']

    # Extend lower torso smoothly down to y=240 so bust anchors solidly to bottom edge
    if view == "front":
        torso_d = "M-98 240 L-96 135 C-94 86 -58 64 -26 58 L26 58 C58 64 94 86 96 135 L98 240 Z"
        neck_d = "M-20 34 L-22 66 Q0 76 22 66 L20 34 Z"
        head_d = "M-42 -22 C-44 16 -24 44 0 46 C24 44 44 16 42 -22 C40 -52 22 -62 0 -62 C-22 -62 -40 -52 -42 -22 Z"
    elif view == "3/4":
        torso_d = "M-92 240 L-90 135 C-88 88 -56 64 -24 58 L28 58 C56 66 84 90 86 135 L88 240 Z"
        neck_d = "M-22 34 L-22 66 Q0 76 20 66 L16 34 Z"
        head_d = "M-40 -22 C-42 16 -22 44 4 46 C26 44 40 18 38 -20 C36 -50 18 -62 -2 -62 C-24 -62 -38 -52 -40 -22 Z"
    else:  # side (facing right)
        torso_d = "M-70 240 L-68 135 C-68 90 -46 64 -18 58 L24 58 C48 68 60 94 62 135 L64 240 Z"
        neck_d = "M-22 32 L-22 66 Q-2 74 14 66 L10 34 Z"
        head_d = (
            "M-36 -20 C-38 14 -22 38 -4 44 C8 46 22 44 28 34 "
            "L30 22 L38 14 L30 2 C32 -18 28 -44 10 -56 C-12 -64 -34 -50 -36 -20 Z"
        )

    face_parts.append(f'<path d="{torso_d}" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.5" stroke-linejoin="round"/>')
    face_parts.append(f'<path d="M-86 240 L-84 135 C-82 94 -56 72 -28 66 L-18 240 Z" fill="{SKIN_SHADOW}" opacity="0.42"/>')
    for cy_v in (86, 95, 104):
        face_parts.append(
            f'<path d="M-36 {cy_v} Q0 {cy_v + 4} 34 {cy_v}" fill="none" stroke="{VIBHUTI_ASH}" '
            f'stroke-width="3.2" stroke-linecap="round" opacity="0.88"/>'
        )
    face_parts.append(_render_rudraksha_arc(0.0, 70.0, 34.0, 22.0, 12.0, 168.0, bead_count=11, bead_r=4.2))
    face_parts.append(
        f'<path d="M26 64 C44 58 58 66 56 80 C54 92 38 94 34 84 C32 76 42 70 48 74" '
        f'fill="none" stroke="{COBRA_SAGE}" stroke-width="7.0" stroke-linecap="round"/>'
    )
    face_parts.append(
        f'<path d="M26 64 C44 58 58 66 56 80 C54 92 38 94 34 84" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="2.0" stroke-linecap="round"/>'
    )
    face_parts.append(f'<path d="{neck_d}" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.3" stroke-linejoin="round"/>')
    face_parts.append(f'<ellipse cx="0" cy="54" rx="11" ry="5.5" fill="{SKIN_SHADOW}" opacity="0.58"/>')

    if view == "front":
        for sx in (-43, 43):
            face_parts.append(f'<ellipse cx="{sx}" cy="2" rx="7.5" ry="13.0" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.2"/>')
            face_parts.append(f'<circle cx="{sx}" cy="15" r="4.8" fill="none" stroke="{CORD_GOLD}" stroke-width="2.3"/>')
    elif view == "3/4":
        face_parts.append(f'<ellipse cx="-40" cy="2" rx="7.5" ry="13.0" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.2"/>')
        face_parts.append(f'<circle cx="-40" cy="15" r="4.8" fill="none" stroke="{CORD_GOLD}" stroke-width="2.3"/>')
    else:
        face_parts.append(f'<ellipse cx="-14" cy="4" rx="7.5" ry="13.0" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.2"/>')
        face_parts.append(f'<circle cx="-14" cy="17" r="4.8" fill="none" stroke="{CORD_GOLD}" stroke-width="2.3"/>')

    face_parts.append(f'<path d="{head_d}" fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.4" stroke-linejoin="round"/>')

    if view == "front":
        for ty in (-30, -24, -18):
            face_parts.append(f'<path d="M-22 {ty} Q0 {ty - 3} 22 {ty}" fill="none" stroke="{VIBHUTI_ASH}" stroke-width="2.6" stroke-linecap="round"/>')
        te_col = EMBER_FLAME if fierce else KUMKUM_RED
        face_parts.append(f'<ellipse cx="0" cy="-24" rx="{3.6 if fierce else 2.6}" ry="{7.2 if fierce else 5.8}" fill="{te_col}" stroke="{INK_SEPIA}" stroke-width="1.3"/>')
        if fierce:
            face_parts.append(f'<ellipse cx="0" cy="-24" rx="1.6" ry="3.8" fill="{MOON_IVORY}"/>')
        for ex in (-15.0, 15.0):
            if meditating:
                face_parts.append(f'<path d="M{_fmt(ex - 8)} -4 Q{_fmt(ex)} 2 {_fmt(ex + 8)} -4" fill="none" stroke="{INK_PLUM}" stroke-width="2.3" stroke-linecap="round"/>')
            else:
                face_parts.append(f'<ellipse cx="{_fmt(ex)}" cy="-4" rx="7.5" ry="{4.4 if fierce else 5.0}" fill="{MOON_IVORY}" stroke="{INK_PLUM}" stroke-width="1.8"/>')
                face_parts.append(f'<circle cx="{_fmt(ex)}" cy="-4" r="3.1" fill="{INK_SEPIA}"/>')
                face_parts.append(f'<circle cx="{_fmt(ex - 1.2)}" cy="-5.2" r="1.1" fill="{MOON_IVORY}"/>')
            brow_tilt = 4.5 if fierce else -1.0
            s_dir = 1.0 if ex < 0 else -1.0
            face_parts.append(
                f'<path d="M{_fmt(ex - 9 * s_dir)} {_fmt(-13 - brow_tilt * 0.4)} '
                f'Q{_fmt(ex)} {_fmt(-16 + brow_tilt * 0.3)} {_fmt(ex + 8 * s_dir)} {_fmt(-12 + brow_tilt)}" '
                f'fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="2.6" stroke-linecap="round"/>'
            )
        face_parts.append(f'<path d="M0 -6 L-2 10 Q0 13 3 10" fill="none" stroke="{INK_PLUM}" stroke-width="1.9" stroke-linecap="round"/>')
        if fierce:
            face_parts.append(f'<path d="M-11 24 Q0 19 11 24" fill="none" stroke="{INK_PLUM}" stroke-width="2.4" stroke-linecap="round"/>')
        else:
            face_parts.append(f'<path d="M-10 22 Q0 27 10 22" fill="none" stroke="{INK_PLUM}" stroke-width="2.1" stroke-linecap="round"/>')

    elif view == "3/4":
        for ty in (-30, -24, -18):
            face_parts.append(f'<path d="M-12 {ty} Q8 {ty - 3} 28 {ty + 1}" fill="none" stroke="{VIBHUTI_ASH}" stroke-width="2.6" stroke-linecap="round"/>')
        te_col = EMBER_FLAME if fierce else KUMKUM_RED
        face_parts.append(f'<ellipse cx="10" cy="-24" rx="{3.4 if fierce else 2.5}" ry="{7.0 if fierce else 5.6}" fill="{te_col}" stroke="{INK_SEPIA}" stroke-width="1.3"/>')
        if fierce:
            face_parts.append(f'<ellipse cx="10" cy="-24" rx="1.5" ry="3.6" fill="{MOON_IVORY}"/>')
        for ex, rx_e in ((-4.0, 7.2), (22.0, 5.8)):
            if meditating:
                face_parts.append(f'<path d="M{_fmt(ex - rx_e)} -4 Q{_fmt(ex)} 2 {_fmt(ex + rx_e)} -4" fill="none" stroke="{INK_PLUM}" stroke-width="2.2" stroke-linecap="round"/>')
            else:
                face_parts.append(f'<ellipse cx="{_fmt(ex)}" cy="-4" rx="{_fmt(rx_e)}" ry="{4.3 if fierce else 4.9}" fill="{MOON_IVORY}" stroke="{INK_PLUM}" stroke-width="1.8"/>')
                face_parts.append(f'<circle cx="{_fmt(ex + 1.0)}" cy="-4" r="2.9" fill="{INK_SEPIA}"/>')
                face_parts.append(f'<circle cx="{_fmt(ex)}" cy="-5.2" r="1.0" fill="{MOON_IVORY}"/>')
        brow_y = -11 if fierce else -14
        face_parts.append(f'<path d="M-13 -14 Q-4 {brow_y - 2} 5 {brow_y + (3 if fierce else 0)}" fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="2.6" stroke-linecap="round"/>')
        face_parts.append(f'<path d="M15 {brow_y + (3 if fierce else 0)} Q22 {brow_y - 2} 29 -13" fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="2.5" stroke-linecap="round"/>')
        face_parts.append(f'<path d="M11 -6 L16 10 Q13 13 9 11" fill="none" stroke="{INK_PLUM}" stroke-width="1.9" stroke-linecap="round"/>')
        if fierce:
            face_parts.append(f'<path d="M0 24 Q10 19 20 23" fill="none" stroke="{INK_PLUM}" stroke-width="2.4" stroke-linecap="round"/>')
        else:
            face_parts.append(f'<path d="M1 22 Q10 27 19 22" fill="none" stroke="{INK_PLUM}" stroke-width="2.1" stroke-linecap="round"/>')

    else:  # side profile (facing right)
        for ty in (-30, -24, -18):
            face_parts.append(f'<path d="M8 {ty} Q18 {ty - 1} 28 {ty + 1}" fill="none" stroke="{VIBHUTI_ASH}" stroke-width="2.4" stroke-linecap="round"/>')
        te_col = EMBER_FLAME if fierce else KUMKUM_RED
        face_parts.append(f'<ellipse cx="24" cy="-24" rx="2.3" ry="6.2" fill="{te_col}" stroke="{INK_SEPIA}" stroke-width="1.2"/>')
        if meditating:
            face_parts.append(f'<path d="M12 -4 Q19 1 25 -4" fill="none" stroke="{INK_PLUM}" stroke-width="2.2" stroke-linecap="round"/>')
        else:
            face_parts.append(f'<ellipse cx="19" cy="-4" rx="5.8" ry="{4.2 if fierce else 4.8}" fill="{MOON_IVORY}" stroke="{INK_PLUM}" stroke-width="1.8"/>')
            face_parts.append(f'<circle cx="21" cy="-4" r="2.7" fill="{INK_SEPIA}"/>')
            face_parts.append(f'<circle cx="20" cy="-5.2" r="0.9" fill="{MOON_IVORY}"/>')
        face_parts.append(
            f'<path d="M10 -14 Q18 {-12 if fierce else -15} 26 {-9 if fierce else -12}" '
            f'fill="none" stroke="{HAIR_DEEP_UMBER}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        if fierce:
            face_parts.append(f'<path d="M16 24 Q23 20 29 23" fill="none" stroke="{INK_PLUM}" stroke-width="2.3" stroke-linecap="round"/>')
        else:
            face_parts.append(f'<path d="M17 22 Q23 26 28 22" fill="none" stroke="{INK_PLUM}" stroke-width="2.0" stroke-linecap="round"/>')

    face_parts.append("</g>")
    return "", "".join(face_parts)


def _render_shiva_shoulders_overhead(view: str, state: str, phase: float) -> str:
    """Render foreshortened overhead shoulders, brow ridge & Vasuki cobra beneath the spiral crown."""
    tau = 2.0 * math.pi
    is_bird = view == "birdseye_60"
    breath = math.sin(tau * phase) * 1.8
    parts: List[str] = [f'<g transform="translate(0,{_fmt(breath * 0.3)})">']

    sh_rx = 112.0 if is_bird else 108.0
    sh_ry = 48.0 if is_bird else 66.0
    sh_cy = 24.0 if is_bird else 48.0
    parts.append(
        f'<ellipse cx="0" cy="{_fmt(sh_cy)}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.6"/>'
    )
    parts.append(
        f'<ellipse cx="-14" cy="{_fmt(sh_cy + 10.0)}" rx="{_fmt(sh_rx * 0.72)}" ry="{_fmt(sh_ry * 0.65)}" '
        f'fill="{SKIN_SHADOW}" opacity="0.34"/>'
    )
    parts.append(
        _render_rudraksha_arc(0.0, sh_cy + 14.0, 56.0, 26.0 if is_bird else 34.0, 15.0, 165.0, bead_count=11, bead_r=4.2)
    )
    parts.append(
        f'<path d="M46 {_fmt(sh_cy - 4)} C68 {_fmt(sh_cy - 12)} 88 {_fmt(sh_cy + 4)} 82 {_fmt(sh_cy + 22)} '
        f'C76 {_fmt(sh_cy + 34)} 58 {_fmt(sh_cy + 30)} 54 {_fmt(sh_cy + 18)}" '
        f'fill="none" stroke="{COBRA_SAGE}" stroke-width="8.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M46 {_fmt(sh_cy - 4)} C68 {_fmt(sh_cy - 12)} 88 {_fmt(sh_cy + 4)} 82 {_fmt(sh_cy + 22)}" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="2.1" stroke-linecap="round"/>'
    )

    face_cy = 34.0 if is_bird else 28.0
    face_ry = 22.0 if is_bird else 36.0
    parts.append(
        f'<ellipse cx="0" cy="{_fmt(face_cy)}" rx="40" ry="{_fmt(face_ry)}" '
        f'fill="{SKIN_BASE}" stroke="{INK_PLUM}" stroke-width="2.4"/>'
    )
    for dy in (-8, -3, 2):
        ty = face_cy + dy * (0.65 if is_bird else 1.0)
        parts.append(
            f'<path d="M-18 {_fmt(ty)} Q0 {_fmt(ty + 3)} 18 {_fmt(ty)}" '
            f'fill="none" stroke="{VIBHUTI_ASH}" stroke-width="2.3" stroke-linecap="round"/>'
        )
    te_col = EMBER_FLAME if state in ("rudra_windblown", "tandava_unbound") else KUMKUM_RED
    parts.append(
        f'<ellipse cx="0" cy="{_fmt(face_cy - 2.0)}" rx="2.8" ry="{4.2 if is_bird else 5.8}" '
        f'fill="{te_col}" stroke="{INK_SEPIA}" stroke-width="1.2"/>'
    )
    if not is_bird:
        parts.append(
            f'<path d="M-16 {_fmt(face_cy + 12)} Q-8 {_fmt(face_cy + 16)} -2 {_fmt(face_cy + 12)}" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="2.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M2 {_fmt(face_cy + 12)} Q8 {_fmt(face_cy + 16)} 16 {_fmt(face_cy + 12)}" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="2.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M-3 {_fmt(face_cy + 20)} Q0 {_fmt(face_cy + 26)} 3 {_fmt(face_cy + 20)}" '
            f'fill="none" stroke="{INK_PLUM}" stroke-width="1.9" stroke-linecap="round"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _showcase_backdrop_svg(
    width: int,
    height: int,
    bg: str,
    state: str,
    phase: float,
    gid: str,
) -> str:
    """State-calibrated warm Shin-chan storybook backdrop with subtle crayon grain filter."""
    w = float(width)
    h = float(height)
    boil_seed = int((phase * 100.0) // 4) + 1

    if state == "serene_jatamukuta":
        top_c, bot_c, aura_c = bg, PARCHMENT_MID, MOON_GLOW
        mtn_c, mtn_op = MOUNTAIN_MIST, 0.36
    elif state == "rudra_windblown":
        top_c, bot_c, aura_c = "#ead7bc", STORM_OCHRE, EMBER_SAFFRON
        mtn_c, mtn_op = MOUNTAIN_DUSK, 0.34
    elif state == "tandava_unbound":
        top_c, bot_c, aura_c = "#4e3447", COSMIC_PLUM, EMBER_FLAME
        mtn_c, mtn_op = COSMIC_WARM, 0.42
    else:  # dhyana_ascetic
        top_c, bot_c, aura_c = KAILASH_MIST, PARCHMENT_MID, MOON_IVORY
        mtn_c, mtn_op = KAILASH_SLATE, 0.30

    return (
        "<defs>"
        f'<linearGradient id="{gid}_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_c}"/>'
        f'<stop offset="100%" stop-color="{bot_c}"/>'
        "</linearGradient>"
        f'<radialGradient id="{gid}_aura" cx="50%" cy="46%" r="52%">'
        f'<stop offset="0%" stop-color="{aura_c}" stop-opacity="{0.42 if state == "tandava_unbound" else 0.56}"/>'
        f'<stop offset="55%" stop-color="{aura_c}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{top_c}" stop-opacity="0"/>'
        "</radialGradient>"
        f'<filter id="{gid}_crayon" x="-6%" y="-6%" width="112%" height="112%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="{boil_seed}" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
        "</filter>"
        "</defs>"
        f'<rect width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{gid}_bg)"/>'
        f'<rect width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{gid}_aura)"/>'
        f'<path d="M0 {_fmt(h * 0.80)} L{_fmt(w * 0.16)} {_fmt(h * 0.56)} '
        f'L{_fmt(w * 0.31)} {_fmt(h * 0.69)} L{_fmt(w * 0.50)} {_fmt(h * 0.48)} '
        f'L{_fmt(w * 0.70)} {_fmt(h * 0.67)} L{_fmt(w * 0.86)} {_fmt(h * 0.54)} '
        f'L{_fmt(w)} {_fmt(h * 0.76)} L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" '
        f'fill="{mtn_c}" opacity="{_fmt(mtn_op)}" stroke="none"/>'
        f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(h * 0.48)}" r="{_fmt(min(w, h) * 0.34)}" '
        f'fill="none" stroke="{MOON_GLOW}" stroke-width="2.2" stroke-dasharray="10 8" '
        f'opacity="{0.36 if state == "tandava_unbound" else 0.28}"/>'
    )


# ---------------------------------------------------------------------------
# Public API 2: Complete Standalone Showcase Frame Composer
# ---------------------------------------------------------------------------
def shiva_hair_showcase_frame(
    state: str = "rudra_windblown",
    view: str = "3/4",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Compose a complete standalone warm-crayon showcase `<svg>` frame of Lord Shiva's
    *jata* hair in any of the 4 states and 5 camera views.

    Adapts framing scale gracefully to both widescreen (16:9) and portrait/square panels
    with generous safe margins (zero border clipping).
    """
    st = _norm_state(state)
    v = _norm_view(view)
    ph = _safe_float(phase, 0.5) % 1.0
    w = max(200, int(round(_safe_float(width, 1280.0))))
    h = max(140, int(round(_safe_float(height, 720.0))))
    bg_col = _sanitize_bg(bg, PARCHMENT_BG)
    gid = _make_uid(uid or f"shf_{st}_{v}")

    # Smart aspect-aware base unit so both 16:9 and narrow/square panels fill cleanly
    if st in ("serene_jatamukuta", "dhyana_ascetic"):
        unit = min(w / 620.0, h / 660.0)
    else:
        unit = min(w / 960.0, h / 660.0)

    wind = {
        "serene_jatamukuta": 0.25,
        "dhyana_ascetic": 0.15,
        "rudra_windblown": 0.88,
        "tandava_unbound": 1.15,
    }[st]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        _showcase_backdrop_svg(w, h, bg_col, st, ph, gid),
    ]

    if v in ("high_angle_40", "birdseye_60"):
        cx = w * (0.58 if st == "rudra_windblown" else 0.50)
        cy = h * (0.50 if v == "birdseye_60" else 0.49)
        sc = unit * (1.26 if st in ("tandava_unbound", "rudra_windblown") else 1.72)
        shoulders_svg = _render_shiva_shoulders_overhead(v, st, ph)
        jata_svg = render_shiva_jata_svg(
            state=st, view=v, facing=1, phase=ph, wind_strength=wind,
            include_moon=True, include_rudraksha=True, scale=1.0, uid=f"{gid}_j"
        )
        parts.append(
            f'<g filter="url(#{gid}_crayon)" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({_fmt(sc)})">'
            f"{shoulders_svg}{jata_svg}</g>"
        )
    else:
        if st == "rudra_windblown":
            cx = w * 0.66
            cy = h * 0.58
            sc = unit * 1.56
        elif st == "tandava_unbound":
            cx = w * (0.64 if v == "side" else 0.50)
            cy = h * 0.58
            sc = unit * 1.46
        else:
            cx = w * (0.54 if v == "side" else 0.50)
            cy = h * 0.62
            sc = unit * 1.82

        jata_full = render_shiva_jata_svg(
            state=st, view=v, facing=1, phase=ph, wind_strength=wind,
            include_moon=True, include_rudraksha=True, scale=1.0, uid=f"{gid}_j"
        )
        _, bust_svg = _render_shiva_bust_upright(v, st, ph)
        mid_idx = jata_full.find('_mid">')
        if mid_idx != -1:
            split_pos = jata_full.rfind("<g ", 0, mid_idx)
            layered = jata_full[:split_pos] + bust_svg + jata_full[split_pos:]
        else:
            layered = bust_svg + jata_full

        parts.append(
            f'<g filter="url(#{gid}_crayon)" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({_fmt(sc)})">'
            f"{layered}</g>"
        )

    parts.append("</svg>")
    return "".join(parts)
