#!/usr/bin/env python3
"""
fire_fx_studio.py — Multi-Style Realistic Warm-Crayon Fire FX Studio
for kit_v90.0.0_full_body_anime_animator_studio.

Generates genuinely organic, multi-layered, warm grainy Shin-chan crayon fire
effects in pure SVG with zero rigid geometric triangles, full multi-view parity
(front, 3/4, side, high_angle_40, birdseye_60), seamless 24fps traveling-wave
turbulence, and 100% warm-crayon palette compliance.

Six Reusable Realistic Fire Styles (FIRE_STYLES):
  1. yajna_havan_flame      — Sacred Vedic altar fire with glowing charcoal bed,
                              4-tier convective tongues, detaching tips & ghee sparks.
  2. agni_wildfire_blaze    — Roaring turbulent battle wildfire with curling eddies,
                              branching tongues, billowing sepia smoke & wind embers.
  3. shiva_third_eye_fire   — Focused divine third-eye fire jet & blazing forehead
                              corona with solar-ivory core & concentric heat-flare rings.
  4. lamp_diya_flame        — Serene temple oil-lamp / aarti flame with smooth
                              teardrop wick silhouette, calm ivory heart & golden halo.
  5. torch_mashal_flame     — Wind-whipped battle torch / burning weapon flame
                              streaming opposite wind_deg with shedding sparks & smoke.
  6. cosmic_pralaya_inferno — Epic apocalyptic fire wall / inferno with surging
                              multi-peak flames, towering charcoal smoke & vortex embers.

Public API:
  - FIRE_STYLES
  - USAGE_NOTES
  - list_fire_styles() -> List[str]
  - render_fire_svg(cx, cy, style="yajna_havan_flame", phase=0.5, scale=1.0,
                    intensity=1.0, wind_deg=0.0, view="side",
                    include_smoke=True, include_embers=True,
                    include_ground_glow=True, uid=None) -> str
  - render_fire_wall_svg(x0, x1, base_y, style="agni_wildfire_blaze", count=5,
                         phase=0.5, scale=1.0, wind_deg=12.0, view="side",
                         uid=None) -> str
  - fire_fx_showcase_frame(style="yajna_havan_flame", phase=0.5, view="3/4",
                           width=1280, height=720, bg="#2a1d14",
                           uid=None) -> str
  - fire_fx_6panel_showcase_svg(phase=0.5, view="3/4", width=1280, height=720,
                                bg="#241812", uid=None) -> str
"""

from __future__ import annotations

import itertools
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON FIRE PALETTE (100% Shin-chan crayon compliant)
# ---------------------------------------------------------------------------

FIRE_PALETTE: Dict[str, str] = {
    # Thermal flame ramp (cool outer -> incandescent core)
    "ember_deep": "#661b12",
    "ember_crimson": "#8c2418",
    "vermilion": "#c84228",
    "terracotta": "#e06824",
    "saffron_amber": "#e89c30",
    "solar_gold": "#f6d47a",
    "ivory_core": "#faf2dc",
    "ivory_bright": "#fff6e0",
    # Smoke, char & warm sepia ink
    "smoke_dark": "#3b2a22",
    "smoke_mid": "#5c4538",
    "smoke_light": "#7a6050",
    "char_wood": "#32221a",
    "char_ash": "#6b5446",
    "crayon_ink": "#2c1d12",
    "panel_bg": "#241812",
    "panel_frame": "#b49054",
    "label_ivory": "#f4ead6",
    "label_gold": "#e8c47a",
    "ground_umber": "#2f2017",
    "brass_warm": "#c99846",
}

# ---------------------------------------------------------------------------
# 2. MULTI-VIEW PROJECTION PROFILES
# ---------------------------------------------------------------------------

_VIEW_PROFILES: Dict[str, Dict[str, float]] = {
    "front": {
        "ember_ry": 0.28,
        "height_scale": 1.00,
        "width_scale": 1.00,
        "glow_ry": 0.30,
        "smoke_lift": 1.00,
        "rosette_mix": 0.00,
    },
    "3/4": {
        "ember_ry": 0.36,
        "height_scale": 0.96,
        "width_scale": 1.04,
        "glow_ry": 0.38,
        "smoke_lift": 0.96,
        "rosette_mix": 0.12,
    },
    "side": {
        "ember_ry": 0.26,
        "height_scale": 1.00,
        "width_scale": 0.95,
        "glow_ry": 0.28,
        "smoke_lift": 1.00,
        "rosette_mix": 0.00,
    },
    "high_angle_40": {
        "ember_ry": 0.62,
        "height_scale": 0.76,
        "width_scale": 1.12,
        "glow_ry": 0.64,
        "smoke_lift": 0.78,
        "rosette_mix": 0.45,
    },
    "birdseye_60": {
        "ember_ry": 0.84,
        "height_scale": 0.56,
        "width_scale": 1.20,
        "glow_ry": 0.86,
        "smoke_lift": 0.58,
        "rosette_mix": 0.85,
    },
}

_VIEW_ALIASES: Dict[str, str] = {
    "front": "front",
    "3/4": "3/4",
    "three_quarter": "3/4",
    "three-quarter": "3/4",
    "side": "side",
    "profile": "side",
    "high_angle_40": "high_angle_40",
    "high_angle": "high_angle_40",
    "high40": "high_angle_40",
    "birdseye_60": "birdseye_60",
    "birdseye": "birdseye_60",
    "birds_eye": "birdseye_60",
    "top": "birdseye_60",
}

# ---------------------------------------------------------------------------
# 3. SIX REUSABLE REALISTIC FIRE STYLES REGISTRY + USAGE NOTES
# ---------------------------------------------------------------------------

FIRE_STYLES: Dict[str, Dict[str, Any]] = {
    "yajna_havan_flame": {
        "label": "Yajna Havan Flame",
        "subtitle": "Sacred Vedic Altar Fire",
        "category": "ritual",
        "description": (
            "Sacred Vedic fire altar flame with glowing ember/charcoal bed, "
            "4-tier flickering convective tongues (crimson -> vermilion -> "
            "saffron-gold -> warm-ivory core), detaching licking flame tips, "
            "and rising ghee sparks."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 4.0,
        "smoke_density": 0.55,
        "ember_count": 18,
        "base_width": 124.0,
        "base_height": 188.0,
        "recommended_views": ["front", "3/4", "high_angle_40", "birdseye_60"],
        "recommended_sfx": ["fire_whoosh_ignite", "temple_bell_ghanta"],
    },
    "agni_wildfire_blaze": {
        "label": "Agni Wildfire Blaze",
        "subtitle": "Turbulent Battle Wildfire",
        "category": "combat",
        "description": (
            "Roaring turbulent battle wildfire with asymmetrical curling "
            "convective eddies, branching flame tongues, billowing warm-sepia "
            "smoke tendrils, heat-shimmer arcs, and wind-swept cinder embers."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 18.0,
        "smoke_density": 0.95,
        "ember_count": 26,
        "base_width": 176.0,
        "base_height": 196.0,
        "recommended_views": ["side", "3/4", "front", "high_angle_40"],
        "recommended_sfx": ["fire_whoosh_ignite", "impact_thunder_thump"],
    },
    "shiva_third_eye_fire": {
        "label": "Shiva Third-Eye Fire",
        "subtitle": "Divine Solar Plasma Corona",
        "category": "divine",
        "description": (
            "Focused divine third-eye fire jet and blazing forehead corona — "
            "tight radiant solar-ivory core with licking crimson-gold plasma "
            "plumes and concentric heat-flare rings."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 0.0,
        "smoke_density": 0.25,
        "ember_count": 20,
        "base_width": 116.0,
        "base_height": 192.0,
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["astra_charge_hum", "fire_whoosh_ignite", "vajra_lightning_crack"],
    },
    "lamp_diya_flame": {
        "label": "Lamp Diya Flame",
        "subtitle": "Serene Temple Aarti Flame",
        "category": "devotional",
        "description": (
            "Serene temple oil-lamp / aarti flame — smooth teardrop wick "
            "silhouette with calm warm-ivory inner heart, gentle sinusoidal "
            "sway, and soft radial golden glow halo."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 3.0,
        "smoke_density": 0.18,
        "ember_count": 8,
        "base_width": 64.0,
        "base_height": 152.0,
        "recommended_views": ["front", "3/4", "side", "high_angle_40"],
        "recommended_sfx": ["temple_bell_ghanta", "petal_wind_chime"],
    },
    "torch_mashal_flame": {
        "label": "Torch Mashal Flame",
        "subtitle": "Wind-Whipped Battle Torch",
        "category": "prop",
        "description": (
            "Wind-whipped battle torch or burning weapon flame — directional "
            "trailing flame tail streaming opposite wind_deg with shedding "
            "sparks and trailing smoky sepia curls."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 36.0,
        "smoke_density": 0.80,
        "ember_count": 22,
        "base_width": 154.0,
        "base_height": 168.0,
        "recommended_views": ["side", "3/4", "front", "high_angle_40"],
        "recommended_sfx": ["fire_whoosh_ignite", "blade_slash_whoosh"],
    },
    "cosmic_pralaya_inferno": {
        "label": "Cosmic Pralaya Inferno",
        "subtitle": "Apocalyptic Fire Wall",
        "category": "apocalyptic",
        "description": (
            "Epic apocalyptic fire wall / inferno — wide multi-peak surging "
            "flames, towering warm-charcoal smoke columns, molten fissure bed, "
            "and rising vortex embers."
        ),
        "default_scale": 1.0,
        "default_wind_deg": 10.0,
        "smoke_density": 1.00,
        "ember_count": 32,
        "base_width": 236.0,
        "base_height": 208.0,
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "recommended_sfx": ["impact_thunder_thump", "fire_whoosh_ignite", "astra_charge_hum"],
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use fire_fx_studio whenever a mythology scene needs realistic, organic, "
        "warm-crayon fire: Vedic yajna altars (yajna_havan_flame), burning battlefields "
        "or forest fires (agni_wildfire_blaze), Shiva's opened third eye or divine "
        "astra ignition (shiva_third_eye_fire), temple diyas and aarti lamps "
        "(lamp_diya_flame), handheld mashals or flaming weapons (torch_mashal_flame), "
        "and apocalyptic cosmic infernos or fire barriers (cosmic_pralaya_inferno, "
        "or render_fire_wall_svg for continuous battlefield fire lines)."
    ),
    "avoid_when": (
        "Avoid stacking more than 3 full-scale cosmic_pralaya_inferno layers on the "
        "same focal character (it can obscure facial acting); avoid using "
        "lamp_diya_flame for large combat fires or cosmic_pralaya_inferno for quiet "
        "devotional shrine shots; and avoid setting include_smoke=True at full "
        "intensity directly over a character's eyes in tight close-ups."
    ),
    "recommended_views": {
        "yajna_havan_flame": ["front", "3/4", "high_angle_40", "birdseye_60"],
        "agni_wildfire_blaze": ["side", "3/4", "front", "high_angle_40"],
        "shiva_third_eye_fire": ["front", "3/4", "side"],
        "lamp_diya_flame": ["front", "3/4", "side", "high_angle_40"],
        "torch_mashal_flame": ["side", "3/4", "front", "high_angle_40"],
        "cosmic_pralaya_inferno": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
    },
    "recommended_sfx": {
        "yajna_havan_flame": ["fire_whoosh_ignite", "temple_bell_ghanta"],
        "agni_wildfire_blaze": ["fire_whoosh_ignite", "impact_thunder_thump"],
        "shiva_third_eye_fire": ["astra_charge_hum", "fire_whoosh_ignite", "vajra_lightning_crack"],
        "lamp_diya_flame": ["temple_bell_ghanta", "petal_wind_chime"],
        "torch_mashal_flame": ["fire_whoosh_ignite", "blade_slash_whoosh"],
        "cosmic_pralaya_inferno": ["impact_thunder_thump", "fire_whoosh_ignite", "astra_charge_hum"],
    },
}

_UID_COUNTER = itertools.count(1)


def list_fire_styles() -> List[str]:
    """Return all supported realistic fire style keys in canonical order."""
    return list(FIRE_STYLES.keys())


# ---------------------------------------------------------------------------
# 4. NUMERIC SAFETY & ORGANIC GEOMETRY HELPERS
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Convert any numeric input to a finite float, clamping to [lo, hi] if given."""
    try:
        x = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(x):
        return default
    if lo is not None and x < lo:
        x = lo
    if hi is not None and x > hi:
        x = hi
    return x


def _norm_view(view: Optional[str]) -> str:
    if not isinstance(view, str):
        return "side"
    key = view.strip().lower()
    return _VIEW_ALIASES.get(key, "side")


def _norm_style(style: Optional[str]) -> str:
    if isinstance(style, str) and style.strip() in FIRE_STYLES:
        return style.strip()
    return "yajna_havan_flame"


def _make_uid(uid: Optional[str], prefix: str = "ffx") -> str:
    if isinstance(uid, str) and uid.strip():
        clean = "".join(ch if (ch.isalnum() or ch in ("_", "-")) else "_" for ch in uid.strip())
        if clean:
            return clean
    return f"{prefix}_{next(_UID_COUNTER)}"


def _f(v: float) -> str:
    """Format finite float compactly for SVG attributes."""
    if not math.isfinite(v):
        return "0.0"
    return f"{v:.2f}"


def _hash01(seed: float) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    v = math.sin(seed * 12.9898 + 78.233) * 43758.5453123
    return v - math.floor(v)


def _catmull_rom_closed_path(pts: Sequence[Tuple[float, float]], tension: float = 0.45) -> str:
    """Convert a closed polygon of (x, y) points into a silky cubic Bezier SVG path."""
    n = len(pts)
    if n < 3:
        return ""
    segs: List[str] = [f"M {_f(pts[0][0])},{_f(pts[0][1])}"]
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1x = p1[0] + (p2[0] - p0[0]) * (tension / 3.0)
        c1y = p1[1] + (p2[1] - p0[1]) * (tension / 3.0)
        c2x = p2[0] - (p3[0] - p1[0]) * (tension / 3.0)
        c2y = p2[1] - (p3[1] - p1[1]) * (tension / 3.0)
        segs.append(f"C {_f(c1x)},{_f(c1y)} {_f(c2x)},{_f(c2y)} {_f(p2[0])},{_f(p2[1])}")
    segs.append("Z")
    return " ".join(segs)


def _catmull_rom_open_path(pts: Sequence[Tuple[float, float]], tension: float = 0.5) -> str:
    """Convert an open polyline of (x, y) points into a smooth cubic Bezier SVG path."""
    n = len(pts)
    if n < 2:
        return ""
    if n == 2:
        return f"M {_f(pts[0][0])},{_f(pts[0][1])} L {_f(pts[1][0])},{_f(pts[1][1])}"
    segs: List[str] = [f"M {_f(pts[0][0])},{_f(pts[0][1])}"]
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) * (tension / 3.0)
        c1y = p1[1] + (p2[1] - p0[1]) * (tension / 3.0)
        c2x = p2[0] - (p3[0] - p1[0]) * (tension / 3.0)
        c2y = p2[1] - (p3[1] - p1[1]) * (tension / 3.0)
        segs.append(f"C {_f(c1x)},{_f(c1y)} {_f(c2x)},{_f(c2y)} {_f(p2[0])},{_f(p2[1])}")
    return " ".join(segs)


def _organic_flame_tongue_path(
    bx: float,
    by: float,
    width: float,
    height: float,
    phase: float,
    wind_dx: float,
    seed: float = 1.0,
    turbulence: float = 1.0,
    curl_bias: float = 0.0,
    tip_sharpness: float = 1.0,
    base_roundness: float = 0.24,
    steps: int = 16,
) -> Tuple[str, Tuple[float, float]]:
    """
    Build a genuinely organic, multi-harmonic convective flame tongue path
    with upward-traveling waves (strictly periodic on phase in [0, 1)).

    Returns (svg_path_d, (tip_x, tip_y)).
    """
    tau = 2.0 * math.pi
    p_ang = tau * phase
    phi1 = seed * 2.31
    phi2 = seed * 4.17 + 1.1
    phi3 = seed * 6.83 + 2.4
    phi_l = seed * 3.19 + 0.7
    phi_r = seed * 3.19 + 2.6

    # Breathing height & width pulse (periodic in phase)
    h_eff = height * (1.0 + 0.075 * turbulence * math.sin(p_ang + phi1)
                      + 0.035 * turbulence * math.sin(2.0 * p_ang + phi2))
    w_eff = width * (1.0 + 0.055 * turbulence * math.cos(p_ang + phi2))

    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []

    spine_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / float(steps)
        # Upward-traveling wave along the spine (moves from base to tip as phase increases)
        wave1 = math.sin(t * 4.2 - p_ang + phi1)
        wave2 = math.sin(t * 8.1 - 2.0 * p_ang + phi2)
        wave3 = math.sin(t * 13.0 - 3.0 * p_ang + phi3)

        sway_env = (t ** 0.90) * w_eff * 0.44 * turbulence
        wind_bend = (t ** 1.48) * wind_dx
        curl_bend = curl_bias * w_eff * (t ** 1.75) * (0.65 + 0.35 * math.sin(p_ang + phi1))

        sx = bx + wind_bend + curl_bend + sway_env * (0.58 * wave1 + 0.28 * wave2 + 0.14 * wave3)
        sy = by - h_eff * (t - 0.03 * math.sin(t * math.pi) * math.sin(p_ang + phi2))
        spine_pts.append((sx, sy))

    # Build asymmetric left & right envelopes along the spine
    for i in range(1, steps):
        t = i / float(steps)
        sx, sy = spine_pts[i]
        # Compute local tangent for perpendicular offset
        px_prev, py_prev = spine_pts[i - 1]
        px_next, py_next = spine_pts[i + 1]
        tx = px_next - px_prev
        ty = py_next - py_prev
        tlen = math.hypot(tx, ty) or 1.0
        # Normal pointing right of upward motion
        nx = -ty / tlen
        ny = tx / tlen

        # Organic bulbous base tapering to a slender licking flame tip
        # Peak width around t = 0.22..0.28
        env = math.sin(math.pi * (t ** 0.62)) * ((1.0 - t) ** (0.28 * tip_sharpness))
        env = max(0.02, env)

        # Asymmetric convective eddy bulges traveling upward
        eddy_l = (
            1.0
            + 0.24 * turbulence * math.sin(t * 6.5 - p_ang + phi_l)
            + 0.12 * turbulence * math.sin(t * 12.2 - 2.0 * p_ang + phi2)
        )
        eddy_r = (
            1.0
            + 0.24 * turbulence * math.sin(t * 6.5 - p_ang + phi_r)
            + 0.12 * turbulence * math.sin(t * 12.2 - 2.0 * p_ang + phi3)
        )

        half_w = 0.5 * w_eff * env
        rl = max(1.0, half_w * max(0.35, eddy_l))
        rr = max(1.0, half_w * max(0.35, eddy_r))

        left_pts.append((sx - nx * rl, sy - ny * rl))
        right_pts.append((sx + nx * rr, sy + ny * rr))

    # Smooth parabolic cup base around (bx, by) matching lower belly tangent
    if left_pts and right_pts:
        lx0, ly0 = left_pts[0]
        rx0, ry0 = right_pts[0]
        base_y_mid = by + w_eff * base_roundness * 0.85
        base_pts = [
            (bx - (bx - lx0) * 0.82, by + (base_y_mid - by) * 0.35),
            (bx - (bx - lx0) * 0.42, by + (base_y_mid - by) * 0.92),
            (bx, base_y_mid),
            (bx + (rx0 - bx) * 0.42, by + (base_y_mid - by) * 0.92),
            (bx + (rx0 - bx) * 0.82, by + (base_y_mid - by) * 0.35),
        ]
    else:
        base_pts = [
            (bx - w_eff * 0.28, by),
            (bx, by + w_eff * base_roundness),
            (bx + w_eff * 0.28, by),
        ]

    tip_pt = spine_pts[-1]
    contour: List[Tuple[float, float]] = []
    contour.extend(base_pts)
    contour.extend(right_pts)
    contour.append(tip_pt)
    contour.extend(reversed(left_pts))

    return _catmull_rom_closed_path(contour, tension=0.46), tip_pt


def _teardrop_diya_path(
    bx: float,
    by: float,
    width: float,
    height: float,
    phase: float,
    wind_dx: float,
    seed: float = 1.0,
) -> Tuple[str, Tuple[float, float]]:
    """Serene, smooth teardrop oil-lamp flame with gentle breathing sway."""
    tau = 2.0 * math.pi
    p_ang = tau * phase
    sway = math.sin(p_ang + seed) * width * 0.14 + math.sin(2.0 * p_ang + seed * 1.7) * width * 0.04
    h_eff = height * (1.0 + 0.045 * math.sin(p_ang + seed * 0.9))
    w_eff = width * (1.0 + 0.03 * math.cos(p_ang + seed * 1.3))

    steps = 14
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    tip_x = bx + wind_dx * 0.45 + sway
    tip_y = by - h_eff

    for i in range(1, steps):
        t = i / float(steps)
        # Smooth S-bend from wick to tip
        sx = bx + (wind_dx * 0.45 + sway) * (t ** 1.55) + math.sin(t * math.pi) * sway * 0.18
        sy = by - h_eff * t
        # Classic serene lamp flame profile: plump lower belly (t~0.26), graceful taper
        env = math.sin(math.pi * (t ** 0.66)) * ((1.0 - t) ** 0.36)
        hw = 0.5 * w_eff * max(0.02, env)
        left_pts.append((sx - hw, sy))
        right_pts.append((sx + hw, sy))

    base_pts = [
        (bx - w_eff * 0.24, by + w_eff * 0.10),
        (bx, by + w_eff * 0.22),
        (bx + w_eff * 0.24, by + w_eff * 0.10),
    ]
    contour = base_pts + right_pts + [(tip_x, tip_y)] + list(reversed(left_pts))
    return _catmull_rom_closed_path(contour, tension=0.48), (tip_x, tip_y)


def _detached_flame_lick(
    tx: float,
    ty: float,
    scale: float,
    phase: float,
    wind_dx: float,
    seed: float,
    fill_ref: str,
    opacity_scale: float = 1.0,
) -> str:
    """
    Render a small pinching-off flame-lick droplet that detaches from a flame
    tip, drifts upward + downwind, curls, and fades out seamlessly over phase.
    """
    life = (phase + _hash01(seed * 7.3)) % 1.0
    # Fade in quickly as it detaches, fade out smoothly as it vanishes
    alpha = math.sin(math.pi * life) ** 0.85 * 0.88 * opacity_scale
    if alpha < 0.04:
        return ""
    rise = (10.0 + 42.0 * life) * scale
    drift_x = wind_dx * (0.20 + 0.55 * life) + math.sin(life * 5.2 + seed) * 7.5 * scale
    cx = tx + drift_x
    cy = ty - rise
    w = (12.0 * (1.0 - 0.62 * life)) * scale
    h = (26.0 * (1.0 - 0.52 * life)) * scale
    rot = math.degrees(math.atan2(wind_dx * 0.4 + math.cos(life * 5.2 + seed) * 6.0, max(12.0, rise))) * 0.45

    d, _ = _organic_flame_tongue_path(
        0.0,
        h * 0.35,
        w,
        h,
        phase=(phase + seed * 0.19) % 1.0,
        wind_dx=wind_dx * 0.10,
        seed=seed * 3.1,
        turbulence=0.65,
        tip_sharpness=1.2,
        base_roundness=0.35,
        steps=8,
    )
    return (
        f'<g transform="translate({_f(cx)},{_f(cy)}) rotate({_f(rot)})" opacity="{_f(alpha)}">'
        f'<path d="{d}" fill="{fill_ref}"/>'
        f'</g>'
    )


def _scalloped_smoke_puff(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
    seed: float,
    fill_ref: str,
    opacity: float,
) -> str:
    """Organic scalloped warm-charcoal smoke puff built from closed Bezier curls."""
    n = 10
    tau = 2.0 * math.pi
    pts: List[Tuple[float, float]] = []
    for i in range(n):
        ang = tau * i / n + 0.25 * math.sin(tau * phase + seed)
        bump = (
            1.0
            + 0.22 * math.sin(3.0 * ang + seed * 2.1 - tau * phase)
            + 0.12 * math.cos(5.0 * ang + seed * 3.7)
        )
        pts.append((cx + math.cos(ang) * rx * bump, cy + math.sin(ang) * ry * bump))
    d = _catmull_rom_closed_path(pts, tension=0.52)
    return f'<path d="{d}" fill="{fill_ref}" opacity="{_f(opacity)}"/>'


# ---------------------------------------------------------------------------
# 5. SHARED SCOPED <DEFS> & ATMOSPHERIC LAYER BUILDERS
# ---------------------------------------------------------------------------

def _build_scoped_defs(uid: str) -> str:
    """Build scoped warm-crayon radial and linear gradients for a single fire instance."""
    p = FIRE_PALETTE
    return f"""<defs>
  <linearGradient id="{uid}_outer" x1="0.5" y1="1.0" x2="0.5" y2="0.0">
    <stop offset="0%" stop-color="{p['ember_crimson']}" stop-opacity="0.96"/>
    <stop offset="48%" stop-color="{p['vermilion']}" stop-opacity="0.94"/>
    <stop offset="84%" stop-color="{p['terracotta']}" stop-opacity="0.86"/>
    <stop offset="100%" stop-color="{p['saffron_amber']}" stop-opacity="0.72"/>
  </linearGradient>
  <linearGradient id="{uid}_mid" x1="0.5" y1="1.0" x2="0.5" y2="0.0">
    <stop offset="0%" stop-color="{p['vermilion']}" stop-opacity="0.96"/>
    <stop offset="42%" stop-color="{p['terracotta']}" stop-opacity="0.95"/>
    <stop offset="82%" stop-color="{p['saffron_amber']}" stop-opacity="0.90"/>
    <stop offset="100%" stop-color="{p['solar_gold']}" stop-opacity="0.78"/>
  </linearGradient>
  <linearGradient id="{uid}_inner" x1="0.5" y1="1.0" x2="0.5" y2="0.0">
    <stop offset="0%" stop-color="{p['saffron_amber']}" stop-opacity="0.98"/>
    <stop offset="52%" stop-color="{p['solar_gold']}" stop-opacity="0.96"/>
    <stop offset="100%" stop-color="{p['ivory_core']}" stop-opacity="0.88"/>
  </linearGradient>
  <linearGradient id="{uid}_core" x1="0.5" y1="1.0" x2="0.5" y2="0.0">
    <stop offset="0%" stop-color="{p['solar_gold']}" stop-opacity="0.95"/>
    <stop offset="38%" stop-color="{p['ivory_core']}" stop-opacity="0.98"/>
    <stop offset="100%" stop-color="{p['ivory_bright']}" stop-opacity="0.92"/>
  </linearGradient>
  <radialGradient id="{uid}_ground_glow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{p['solar_gold']}" stop-opacity="0.55"/>
    <stop offset="32%" stop-color="{p['terracotta']}" stop-opacity="0.34"/>
    <stop offset="68%" stop-color="{p['ember_crimson']}" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="{p['ember_crimson']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_bloom" cx="50%" cy="58%" r="52%">
    <stop offset="0%" stop-color="{p['ivory_core']}" stop-opacity="0.46"/>
    <stop offset="35%" stop-color="{p['saffron_amber']}" stop-opacity="0.28"/>
    <stop offset="72%" stop-color="{p['vermilion']}" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="{p['ember_crimson']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_ember_bed" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{p['saffron_amber']}" stop-opacity="0.95"/>
    <stop offset="45%" stop-color="{p['vermilion']}" stop-opacity="0.90"/>
    <stop offset="80%" stop-color="{p['ember_crimson']}" stop-opacity="0.85"/>
    <stop offset="100%" stop-color="{p['char_wood']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_smoke_dark" cx="46%" cy="46%" r="54%">
    <stop offset="0%" stop-color="{p['smoke_dark']}" stop-opacity="0.62"/>
    <stop offset="65%" stop-color="{p['smoke_mid']}" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="{p['smoke_mid']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_smoke_warm" cx="48%" cy="48%" r="52%">
    <stop offset="0%" stop-color="{p['smoke_mid']}" stop-opacity="0.52"/>
    <stop offset="65%" stop-color="{p['smoke_light']}" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="{p['smoke_light']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_diya_halo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{p['ivory_bright']}" stop-opacity="0.68"/>
    <stop offset="28%" stop-color="{p['solar_gold']}" stop-opacity="0.42"/>
    <stop offset="62%" stop-color="{p['saffron_amber']}" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="{p['terracotta']}" stop-opacity="0.0"/>
  </radialGradient>
  <radialGradient id="{uid}_third_eye_orb" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{p['ivory_bright']}" stop-opacity="0.98"/>
    <stop offset="32%" stop-color="{p['solar_gold']}" stop-opacity="0.88"/>
    <stop offset="66%" stop-color="{p['terracotta']}" stop-opacity="0.42"/>
    <stop offset="100%" stop-color="{p['ember_crimson']}" stop-opacity="0.0"/>
  </radialGradient>
</defs>"""


def _render_ground_glow(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
    intensity: float,
    uid: str,
) -> str:
    flick = 1.0 + 0.08 * math.sin(2.0 * math.pi * phase * 2.0 + 0.5)
    op = min(1.0, 0.88 * intensity)
    return (
        f'<g class="fire-ground-glow" opacity="{_f(op)}">'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + ry * 0.14)}" '
        f'rx="{_f(rx * 1.35 * flick)}" ry="{_f(ry * 1.28 * flick)}" '
        f'fill="url(#{uid}_ground_glow)"/>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + ry * 0.06)}" '
        f'rx="{_f(rx * 0.72 * flick)}" ry="{_f(ry * 0.62 * flick)}" '
        f'fill="url(#{uid}_bloom)" opacity="0.65"/>'
        f'</g>'
    )


def _render_smoke_plume(
    cx: float,
    cy: float,
    base_h: float,
    base_w: float,
    scale: float,
    phase: float,
    wind_dx: float,
    density: float,
    view_prof: Dict[str, float],
    uid: str,
    count: int = 8,
    seed_offset: float = 0.0,
) -> str:
    if density <= 0.02 or count <= 0:
        return ""
    parts: List[str] = ['<g class="fire-smoke">']
    lift_s = view_prof["smoke_lift"]
    for i in range(count):
        seed = 11.3 + i * 3.7 + seed_offset
        life = (phase + i / float(count) + _hash01(seed) * 0.15) % 1.0
        # Smoke starts mid-flame and rises high above tips
        rise = (base_h * 0.42 + base_h * 1.18 * life) * lift_s
        swirl = math.sin(life * 5.0 + seed) * base_w * 0.18 * (0.4 + life)
        sx = cx + wind_dx * (0.35 + 1.35 * (life ** 1.15)) + swirl
        sy = cy - rise
        rx = base_w * (0.20 + 0.44 * life) * (0.85 + 0.30 * _hash01(seed + 1.1))
        ry = rx * (0.68 + 0.20 * _hash01(seed + 2.3))
        alpha = (math.sin(math.pi * life) ** 0.75) * 0.62 * density
        fill_ref = f"url(#{uid}_smoke_dark)" if (i % 2 == 0) else f"url(#{uid}_smoke_warm)"
        parts.append(_scalloped_smoke_puff(sx, sy, rx, ry, phase, seed, fill_ref, alpha))
    parts.append("</g>")
    return "".join(parts)


def _render_embers_and_sparks(
    cx: float,
    cy: float,
    base_w: float,
    base_h: float,
    scale: float,
    phase: float,
    wind_dx: float,
    count: int,
    view_prof: Dict[str, float],
    intensity: float,
    vortex: bool = False,
    seed_offset: float = 0.0,
) -> str:
    if count <= 0:
        return ""
    p = FIRE_PALETTE
    colors = [p["ivory_core"], p["solar_gold"], p["saffron_amber"], p["terracotta"], p["vermilion"]]
    parts: List[str] = ['<g class="fire-embers">']
    lift_s = view_prof["smoke_lift"]

    for i in range(count):
        seed = 29.1 + i * 5.17 + seed_offset
        life = (phase + _hash01(seed)) % 1.0
        alpha = (math.sin(math.pi * life) ** 0.70) * min(1.0, 0.94 * intensity)
        if alpha < 0.05:
            continue

        x_spread = (_hash01(seed + 1.7) - 0.5) * base_w * 1.15
        rise = (base_h * 0.18 + base_h * 1.48 * life) * lift_s
        if vortex:
            # Helical rising vortex for cosmic_pralaya_inferno
            ang = life * 8.5 + seed
            rad = base_w * (0.22 + 0.48 * life)
            ex = cx + math.cos(ang) * rad + wind_dx * (life ** 1.1)
        else:
            helix = math.sin(life * 7.2 + seed) * base_w * 0.16 * (0.4 + life)
            ex = cx + x_spread * (1.0 + 0.45 * life) + wind_dx * (0.25 + 1.25 * (life ** 1.15)) + helix
        ey = cy - rise

        col = colors[i % len(colors)]
        r = (1.6 + 2.6 * _hash01(seed + 3.1)) * (1.0 - 0.45 * life) * scale
        # Mix of glowing ember sparks and motion-streaked cinders
        if i % 3 == 0:
            vx = wind_dx * 0.08 + math.cos(life * 7.2 + seed) * 2.5 * scale
            vy = -(5.0 + 8.0 * _hash01(seed + 4.9)) * scale * lift_s
            parts.append(
                f'<line x1="{_f(ex)}" y1="{_f(ey)}" x2="{_f(ex + vx)}" y2="{_f(ey + vy)}" '
                f'stroke="{col}" stroke-width="{_f(max(1.1, r * 0.95))}" '
                f'stroke-linecap="round" opacity="{_f(alpha)}"/>'
            )
        else:
            parts.append(
                f'<circle cx="{_f(ex)}" cy="{_f(ey)}" r="{_f(max(1.0, r))}" '
                f'fill="{col}" opacity="{_f(alpha)}"/>'
            )
            if r > 2.2 * scale:
                parts.append(
                    f'<circle cx="{_f(ex)}" cy="{_f(ey)}" r="{_f(r * 0.48)}" '
                    f'fill="{p["ivory_bright"]}" opacity="{_f(alpha * 0.85)}"/>'
                )

    parts.append("</g>")
    return "".join(parts)


def _render_heat_shimmer_arcs(
    cx: float,
    cy: float,
    base_w: float,
    base_h: float,
    scale: float,
    phase: float,
    wind_dx: float,
    count: int = 4,
) -> str:
    """Subtle warm translucent heat-shimmer ripple arcs above intense fire."""
    p = FIRE_PALETTE
    parts: List[str] = ['<g class="fire-heat-shimmer" fill="none">']
    for i in range(count):
        seed = 71.0 + i * 4.3
        life = (phase + i / float(count)) % 1.0
        alpha = math.sin(math.pi * life) * 0.24
        if alpha < 0.03:
            continue
        sy = cy - base_h * (0.72 + 0.58 * life)
        sx = cx + wind_dx * (0.65 + 0.65 * life) + (_hash01(seed) - 0.5) * base_w * 0.55
        w = base_w * (0.28 + 0.18 * life)
        pts = [
            (sx - w * 0.5, sy + math.sin(life * 6.0 + seed) * 3.5 * scale),
            (sx - w * 0.16, sy - 4.5 * scale),
            (sx + w * 0.18, sy + 3.8 * scale),
            (sx + w * 0.5, sy - math.cos(life * 6.0 + seed) * 3.5 * scale),
        ]
        d = _catmull_rom_open_path(pts, tension=0.55)
        parts.append(
            f'<path d="{d}" stroke="{p["solar_gold"]}" '
            f'stroke-width="{_f(1.8 * scale)}" stroke-linecap="round" opacity="{_f(alpha)}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _render_ember_bed(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
    scale: float,
    uid: str,
    wood_logs: bool = True,
) -> str:
    """Foreshortened glowing charcoal & ember bed for altar/wildfire/inferno bases."""
    p = FIRE_PALETTE
    pulse = 0.88 + 0.12 * math.sin(2.0 * math.pi * phase * 2.0)
    parts: List[str] = ['<g class="fire-ember-bed">']
    # Soft glowing ash rim
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + ry * 0.10)}" '
        f'rx="{_f(rx * 1.12)}" ry="{_f(ry * 1.10)}" fill="{p["char_wood"]}" opacity="0.72"/>'
    )
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" '
        f'rx="{_f(rx)}" ry="{_f(ry)}" fill="url(#{uid}_ember_bed)" opacity="{_f(pulse)}"/>'
    )
    if wood_logs:
        # Crossed charred havan samidha logs with glowing orange ember edges
        log_specs = [
            (-0.62, 0.16, 0.52, -0.14, 7.5),
            (-0.48, -0.16, 0.62, 0.18, 7.0),
            (-0.28, 0.26, 0.36, -0.22, 6.0),
        ]
        for x1f, y1f, x2f, y2f, lw in log_specs:
            x1, y1 = cx + rx * x1f, cy + ry * y1f
            x2, y2 = cx + rx * x2f, cy + ry * y2f
            parts.append(
                f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
                f'stroke="{p["char_wood"]}" stroke-width="{_f(lw * scale)}" stroke-linecap="round"/>'
            )
            parts.append(
                f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
                f'stroke="{p["vermilion"]}" stroke-width="{_f(lw * 0.34 * scale)}" '
                f'stroke-dasharray="{_f(6 * scale)} {_f(5 * scale)}" stroke-linecap="round" '
                f'opacity="{_f(0.75 * pulse)}"/>'
            )
    # Hot glowing coal nuggets
    for i in range(9):
        ang = i * 2.39996
        rad_f = 0.24 + 0.56 * _hash01(i * 4.7 + 1.3)
        ex = cx + math.cos(ang) * rx * rad_f
        ey = cy + math.sin(ang) * ry * rad_f
        cr = (2.4 + 2.6 * _hash01(i * 2.9)) * scale
        col = p["solar_gold"] if i % 3 == 0 else p["saffron_amber"]
        parts.append(
            f'<ellipse cx="{_f(ex)}" cy="{_f(ey)}" rx="{_f(cr * 1.3)}" ry="{_f(cr * 0.8)}" '
            f'fill="{col}" opacity="{_f(0.72 * pulse)}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _render_crayon_outline_accents(
    path_d: str,
    scale: float,
    color: str,
    opacity: float = 0.48,
) -> str:
    """Warm-crayon broken dry-brush contour accent to tie fire into Shin-chan aesthetic."""
    return (
        f'<path d="{path_d}" fill="none" stroke="{color}" '
        f'stroke-width="{_f(max(1.1, 1.9 * scale))}" stroke-linecap="round" '
        f'stroke-linejoin="round" stroke-dasharray="{_f(14 * scale)} {_f(6 * scale)} {_f(8 * scale)} {_f(5 * scale)}" '
        f'opacity="{_f(opacity)}"/>'
    )


# ---------------------------------------------------------------------------
# 6. INDIVIDUAL STYLE RENDERERS (6 DISTINCT REALISTIC FIRE ARCHITECTURES)
# ---------------------------------------------------------------------------

def _style_yajna_havan_flame(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 124.0 * scale * view_prof["width_scale"]
    bh = 188.0 * scale * view_prof["height_scale"] * (0.75 + 0.25 * intensity)
    rx = bw * 0.58
    ry = rx * view_prof["ember_ry"]
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx, cy, rx * 1.38, rx * view_prof["glow_ry"] * 1.32, phase, intensity, uid))

    if include_smoke:
        parts.append(_render_smoke_plume(cx, cy, bh, bw * 0.72, scale, phase, wind_dx, 0.52 * intensity, view_prof, uid, count=6, seed_offset=1.0))

    # Glowing Vedic charcoal & samidha ember bed
    parts.append(_render_ember_bed(cx, cy + 4.0 * scale, rx, ry, phase, scale, uid, wood_logs=True))

    # Warm volumetric bloom behind flames
    parts.append(
        f'<ellipse cx="{_f(cx + wind_dx * 0.25)}" cy="{_f(cy - bh * 0.38)}" '
        f'rx="{_f(bw * 0.78)}" ry="{_f(bh * 0.58)}" fill="url(#{uid}_bloom)" opacity="{_f(0.82 * intensity)}"/>'
    )

    # Bird's-eye / high-angle radial flame rosette tongues when looking steeply from above
    if view_prof["rosette_mix"] > 0.35:
        rmix = view_prof["rosette_mix"]
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0 + 0.3 * math.sin(2.0 * math.pi * phase + k)
            ox = cx + math.cos(ang) * rx * 0.38 * rmix
            oy = cy + math.sin(ang) * ry * 0.38 * rmix
            d_r, _ = _organic_flame_tongue_path(
                ox, oy, bw * 0.34, bh * 0.54, phase, wind_dx + math.cos(ang) * 18.0 * scale,
                seed=50.0 + k * 2.1, turbulence=0.9, curl_bias=math.cos(ang) * 0.25,
            )
            parts.append(f'<path d="{d_r}" fill="url(#{uid}_outer)" opacity="0.82"/>')

    # Tier 1: Outer crimson-vermilion sacred crown (3 interlocking tongues)
    t_specs_outer = [
        (-0.24, 0.50, 0.74, 1.3, -0.22),
        (0.24, 0.48, 0.71, 2.7, 0.22),
        (0.00, 0.76, 1.00, 4.1, 0.04),
    ]
    tips: List[Tuple[float, float]] = []
    for xoff, wf, hf, sd, cb in t_specs_outer:
        d, tip = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 2.0 * scale, bw * wf, bh * hf,
            phase=phase, wind_dx=wind_dx, seed=sd, turbulence=0.95, curl_bias=cb,
        )
        tips.append(tip)
        parts.append(f'<path d="{d}" fill="url(#{uid}_outer)"/>')
        parts.append(_render_crayon_outline_accents(d, scale, p["ember_deep"], 0.42))

    # Tier 2: Mid terracotta-orange convective tongues
    t_specs_mid = [
        (-0.15, 0.38, 0.62, 6.2, -0.14),
        (0.16, 0.36, 0.58, 7.8, 0.14),
        (0.00, 0.56, 0.82, 9.4, -0.03),
    ]
    for xoff, wf, hf, sd, cb in t_specs_mid:
        d, tip = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 1.0 * scale, bw * wf, bh * hf,
            phase=(phase + 0.06) % 1.0, wind_dx=wind_dx * 0.90, seed=sd, turbulence=0.85, curl_bias=cb,
        )
        parts.append(f'<path d="{d}" fill="url(#{uid}_mid)"/>')

    # Tier 3: Inner saffron-amber & solar-gold tongue
    d_in, _ = _organic_flame_tongue_path(
        cx, cy, bw * 0.40, bh * 0.60,
        phase=(phase + 0.12) % 1.0, wind_dx=wind_dx * 0.72, seed=12.5, turbulence=0.72,
    )
    parts.append(f'<path d="{d_in}" fill="url(#{uid}_inner)"/>')

    # Tier 4: Blazing warm-ivory incandescent core
    d_core, _ = _organic_flame_tongue_path(
        cx, cy - 2.0 * scale, bw * 0.24, bh * 0.36,
        phase=(phase + 0.18) % 1.0, wind_dx=wind_dx * 0.48, seed=15.9, turbulence=0.55,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{uid}_core)"/>')

    # Detaching licking flame-tip droplets
    for idx, (tx, ty) in enumerate(tips):
        parts.append(_detached_flame_lick(tx, ty, scale * 0.92, phase, wind_dx, seed=31.0 + idx * 5.3, fill_ref=f"url(#{uid}_mid)", opacity_scale=intensity))
        parts.append(_detached_flame_lick(tx, ty + 8.0 * scale, scale * 0.65, (phase + 0.48) % 1.0, wind_dx, seed=41.0 + idx * 4.1, fill_ref=f"url(#{uid}_inner)", opacity_scale=intensity))

    if include_embers:
        parts.append(_render_embers_and_sparks(cx, cy, bw * 0.92, bh, scale, phase, wind_dx, 18, view_prof, intensity, seed_offset=2.0))

    return "".join(parts)


def _style_agni_wildfire_blaze(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 176.0 * scale * view_prof["width_scale"]
    bh = 196.0 * scale * view_prof["height_scale"] * (0.76 + 0.24 * intensity)
    rx = bw * 0.56
    ry = rx * view_prof["ember_ry"]
    # Wildfire always carries lively turbulent wind even at wind_deg=0
    eff_wind = wind_dx + 14.0 * scale
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx, cy, rx * 1.42, rx * view_prof["glow_ry"] * 1.35, phase, intensity, uid))

    if include_smoke:
        parts.append(_render_smoke_plume(cx, cy, bh, bw * 0.95, scale, phase, eff_wind, 0.92 * intensity, view_prof, uid, count=10, seed_offset=14.0))

    parts.append(_render_ember_bed(cx, cy + 5.0 * scale, rx, ry, phase, scale, uid, wood_logs=False))

    parts.append(
        f'<ellipse cx="{_f(cx + eff_wind * 0.30)}" cy="{_f(cy - bh * 0.36)}" '
        f'rx="{_f(bw * 0.72)}" ry="{_f(bh * 0.56)}" fill="url(#{uid}_bloom)" opacity="{_f(0.85 * intensity)}"/>'
    )

    # Branching asymmetrical turbulent wildfire tongues
    outer_branches = [
        (-0.34, 0.42, 0.68, 21.1, -0.42),
        (-0.14, 0.54, 0.94, 22.7, -0.18),
        (0.10, 0.58, 1.02, 24.3, 0.24),
        (0.32, 0.44, 0.74, 25.9, 0.46),
    ]
    tips: List[Tuple[float, float]] = []
    for xoff, wf, hf, sd, cb in outer_branches:
        d, tip = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 2.0 * scale, bw * wf, bh * hf,
            phase=phase, wind_dx=eff_wind, seed=sd, turbulence=1.32, curl_bias=cb, tip_sharpness=1.15,
        )
        tips.append(tip)
        parts.append(f'<path d="{d}" fill="url(#{uid}_outer)"/>')
        parts.append(_render_crayon_outline_accents(d, scale, p["ember_deep"], 0.46))

    # Mid raging terracotta eddies
    mid_branches = [
        (-0.22, 0.38, 0.64, 27.4, -0.26),
        (0.02, 0.50, 0.84, 28.9, 0.12),
        (0.22, 0.36, 0.62, 30.2, 0.28),
    ]
    for xoff, wf, hf, sd, cb in mid_branches:
        d, _ = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 1.0 * scale, bw * wf, bh * hf,
            phase=(phase + 0.08) % 1.0, wind_dx=eff_wind * 0.88, seed=sd, turbulence=1.22, curl_bias=cb,
        )
        parts.append(f'<path d="{d}" fill="url(#{uid}_mid)"/>')

    # Inner solar-gold turbulent hearts (twin peaks)
    for xoff, wf, hf, sd in [(-0.10, 0.30, 0.52, 32.1), (0.12, 0.32, 0.58, 33.7)]:
        d, _ = _organic_flame_tongue_path(
            cx + bw * xoff, cy, bw * wf, bh * hf,
            phase=(phase + 0.14) % 1.0, wind_dx=eff_wind * 0.72, seed=sd, turbulence=1.05,
        )
        parts.append(f'<path d="{d}" fill="url(#{uid}_inner)"/>')

    # Blazing warm-ivory core pocket
    d_core, _ = _organic_flame_tongue_path(
        cx + bw * 0.02, cy - 2.0 * scale, bw * 0.24, bh * 0.34,
        phase=(phase + 0.20) % 1.0, wind_dx=eff_wind * 0.52, seed=35.4, turbulence=0.85,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{uid}_core)"/>')

    # Detached licking flame curls + heat shimmer arcs
    for idx, (tx, ty) in enumerate(tips):
        parts.append(_detached_flame_lick(tx, ty, scale * 1.05, phase, eff_wind, seed=51.0 + idx * 4.7, fill_ref=f"url(#{uid}_mid)", opacity_scale=intensity))

    parts.append(_render_heat_shimmer_arcs(cx, cy, bw, bh, scale, phase, eff_wind, count=5))

    if include_embers:
        parts.append(_render_embers_and_sparks(cx, cy, bw * 1.05, bh * 1.08, scale, phase, eff_wind * 1.15, 26, view_prof, intensity, seed_offset=18.0))

    return "".join(parts)


def _style_shiva_third_eye_fire(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 116.0 * scale * view_prof["width_scale"]
    bh = 192.0 * scale * view_prof["height_scale"] * (0.76 + 0.24 * intensity)
    tau = 2.0 * math.pi
    pulse = 1.0 + 0.09 * math.sin(tau * phase * 2.0)
    eye_cy = cy - bh * 0.14
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx, cy + 12.0 * scale, bw * 0.85, bw * view_prof["glow_ry"] * 0.78, phase, intensity * 0.85, uid))

    if include_smoke:
        # Minimal luminous heat-haze wisps (pure divine solar fire)
        parts.append(_render_smoke_plume(cx, eye_cy, bh * 0.9, bw * 0.55, scale, phase, wind_dx * 0.4, 0.22 * intensity, view_prof, uid, count=4, seed_offset=33.0))

    # Radiant forehead corona halo
    parts.append(
        f'<circle cx="{_f(cx)}" cy="{_f(eye_cy)}" r="{_f(bw * 0.82 * pulse)}" '
        f'fill="url(#{uid}_third_eye_orb)" opacity="{_f(0.85 * intensity)}"/>'
    )

    # Concentric pulsing heat-flare rings around the third eye
    for r_idx in range(3):
        life = (phase + r_idx / 3.0) % 1.0
        ring_r = bw * (0.28 + 0.68 * life)
        ring_op = math.sin(math.pi * life) * 0.62 * intensity
        ring_col = p["solar_gold"] if r_idx % 2 == 0 else p["terracotta"]
        parts.append(
            f'<ellipse cx="{_f(cx)}" cy="{_f(eye_cy)}" '
            f'rx="{_f(ring_r)}" ry="{_f(ring_r * (0.86 if view_prof["ember_ry"] < 0.5 else 0.72))}" '
            f'fill="none" stroke="{ring_col}" stroke-width="{_f((2.8 - 1.5 * life) * scale)}" '
            f'stroke-dasharray="{_f(18 * scale)} {_f(8 * scale)}" opacity="{_f(ring_op)}"/>'
        )

    # Radial licking plasma corona plumes around the aperture
    for k in range(6):
        ang_deg = -68.0 + k * 27.2 + 5.5 * math.sin(tau * phase + k * 1.4)
        rad = math.radians(ang_deg)
        plen = bh * (0.36 + 0.13 * math.sin(tau * phase * 2.0 + k))
        pw = bw * 0.26
        px = cx + math.sin(rad) * bw * 0.10
        py = eye_cy - math.cos(rad) * bw * 0.10
        d_plume, _ = _organic_flame_tongue_path(
            0.0, 0.0, pw, plen, phase=(phase + k * 0.11) % 1.0,
            wind_dx=0.0, seed=60.0 + k * 2.3, turbulence=0.92,
            curl_bias=(0.24 if ang_deg >= 0 else -0.24), tip_sharpness=1.05, steps=12,
        )
        fill_id = f"url(#{uid}_outer)" if k % 2 == 0 else f"url(#{uid}_mid)"
        parts.append(
            f'<g transform="translate({_f(px)},{_f(py)}) rotate({_f(ang_deg)})" opacity="0.78">'
            f'<path d="{d_plume}" fill="{fill_id}"/></g>'
        )

    # Focused soaring central third-eye fire jet (4 tight incandescent tiers)
    d_jet_out, tip_top = _organic_flame_tongue_path(
        cx, eye_cy + 14.0 * scale, bw * 0.54, bh * 0.94,
        phase=phase, wind_dx=wind_dx * 0.55, seed=71.2, turbulence=0.88, tip_sharpness=1.28,
    )
    parts.append(f'<path d="{d_jet_out}" fill="url(#{uid}_outer)"/>')
    parts.append(_render_crayon_outline_accents(d_jet_out, scale, p["ember_crimson"], 0.45))

    d_jet_mid, _ = _organic_flame_tongue_path(
        cx, eye_cy + 10.0 * scale, bw * 0.40, bh * 0.78,
        phase=(phase + 0.07) % 1.0, wind_dx=wind_dx * 0.45, seed=72.9, turbulence=0.76, tip_sharpness=1.22,
    )
    parts.append(f'<path d="{d_jet_mid}" fill="url(#{uid}_mid)"/>')

    d_jet_in, _ = _organic_flame_tongue_path(
        cx, eye_cy + 6.0 * scale, bw * 0.28, bh * 0.60,
        phase=(phase + 0.14) % 1.0, wind_dx=wind_dx * 0.35, seed=74.5, turbulence=0.62, tip_sharpness=1.18,
    )
    parts.append(f'<path d="{d_jet_in}" fill="url(#{uid}_inner)"/>')

    # Vertical almond-shaped blazing divine third-eye aperture at the heart
    aw = 15.0 * scale * pulse
    ah = 30.0 * scale * pulse
    almond_d = (
        f"M {_f(cx)},{_f(eye_cy - ah)} "
        f"C {_f(cx + aw)},{_f(eye_cy - ah * 0.42)} {_f(cx + aw)},{_f(eye_cy + ah * 0.42)} {_f(cx)},{_f(eye_cy + ah)} "
        f"C {_f(cx - aw)},{_f(eye_cy + ah * 0.42)} {_f(cx - aw)},{_f(eye_cy - ah * 0.42)} {_f(cx)},{_f(eye_cy - ah)} Z"
    )
    parts.append(f'<path d="{almond_d}" fill="{p["ivory_bright"]}" stroke="{p["solar_gold"]}" stroke-width="{_f(2.2 * scale)}"/>')
    # Inner bright slit
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(eye_cy)}" rx="{_f(aw * 0.34)}" ry="{_f(ah * 0.56)}" '
        f'fill="{p["ivory_core"]}"/>'
    )

    parts.append(_detached_flame_lick(tip_top[0], tip_top[1], scale * 0.82, phase, wind_dx * 0.5, seed=79.1, fill_ref=f"url(#{uid}_inner)", opacity_scale=intensity))

    if include_embers:
        parts.append(_render_embers_and_sparks(cx, eye_cy, bw * 0.88, bh * 0.96, scale, phase, wind_dx * 0.5, 20, view_prof, intensity, seed_offset=44.0))

    return "".join(parts)


def _style_lamp_diya_flame(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 64.0 * scale * view_prof["width_scale"]
    bh = 152.0 * scale * view_prof["height_scale"] * (0.82 + 0.18 * intensity)
    tau = 2.0 * math.pi
    pulse = 1.0 + 0.05 * math.sin(tau * phase)
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx, cy + 10.0 * scale, bw * 1.45, bw * view_prof["glow_ry"] * 1.35, phase, intensity * 0.80, uid))

    # Soft radial golden glow halo around the entire diya flame
    parts.append(
        f'<circle cx="{_f(cx + wind_dx * 0.12)}" cy="{_f(cy - bh * 0.42)}" '
        f'r="{_f(bh * 0.72 * pulse)}" fill="url(#{uid}_diya_halo)" opacity="{_f(0.88 * intensity)}"/>'
    )

    # Subtle whisper of incense-like wisp above tip if smoke enabled
    if include_smoke:
        parts.append(_render_smoke_plume(cx, cy - bh * 0.35, bh * 0.62, bw * 0.45, scale * 0.7, phase, wind_dx * 0.45, 0.22 * intensity, view_prof, uid, count=3, seed_offset=61.0))

    # Small glowing cotton wick tip at (cx, cy)
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + 4.0 * scale)}" '
        f'rx="{_f(8.5 * scale)}" ry="{_f(4.5 * scale * max(0.7, view_prof["ember_ry"] * 1.8))}" '
        f'fill="{p["char_wood"]}" stroke="{p["brass_warm"]}" stroke-width="{_f(1.2 * scale)}" opacity="0.88"/>'
    )
    parts.append(
        f'<circle cx="{_f(cx)}" cy="{_f(cy + 2.0 * scale)}" r="{_f(3.6 * scale)}" fill="{p["vermilion"]}"/>'
    )

    # Smooth serene 4-layer teardrop diya flame
    d_out, tip_pt = _teardrop_diya_path(cx, cy + 1.0 * scale, bw * 0.96, bh * 1.00, phase, wind_dx * 0.45, seed=1.2)
    parts.append(f'<path d="{d_out}" fill="url(#{uid}_outer)" opacity="0.92"/>')
    parts.append(_render_crayon_outline_accents(d_out, scale * 0.85, p["ember_crimson"], 0.34))

    d_mid, _ = _teardrop_diya_path(cx, cy, bw * 0.74, bh * 0.82, (phase + 0.03) % 1.0, wind_dx * 0.38, seed=1.5)
    parts.append(f'<path d="{d_mid}" fill="url(#{uid}_mid)"/>')

    d_in, _ = _teardrop_diya_path(cx, cy - 1.0 * scale, bw * 0.52, bh * 0.62, (phase + 0.05) % 1.0, wind_dx * 0.28, seed=1.8)
    parts.append(f'<path d="{d_in}" fill="url(#{uid}_inner)"/>')

    # Calm warm-ivory inner heart
    d_core, _ = _teardrop_diya_path(cx, cy - 2.0 * scale, bw * 0.32, bh * 0.40, (phase + 0.07) % 1.0, wind_dx * 0.18, seed=2.1)
    parts.append(f'<path d="{d_core}" fill="url(#{uid}_core)"/>')

    # Subtle glowing golden dust motes around the serene lamp
    if include_embers:
        parts.append(_render_embers_and_sparks(cx, cy, bw * 1.15, bh * 0.95, scale * 0.82, phase, wind_dx * 0.35, 8, view_prof, intensity * 0.78, seed_offset=73.0))

    return "".join(parts)


def _style_torch_mashal_flame(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 112.0 * scale * view_prof["width_scale"]
    bh = 168.0 * scale * view_prof["height_scale"] * (0.76 + 0.24 * intensity)
    # Torch streams strongly opposite wind_deg (if wind_dx near 0, provide natural draft stream)
    stream_dx = wind_dx if abs(wind_dx) > 8.0 * scale else (58.0 * scale)
    stream_sign = 1.0 if stream_dx >= 0.0 else -1.0
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx + stream_dx * 0.22, cy + 16.0 * scale, bw * 0.95, bw * view_prof["glow_ry"] * 0.88, phase, intensity * 0.78, uid))

    if include_smoke:
        parts.append(_render_smoke_plume(cx + stream_dx * 0.15, cy - bh * 0.18, bh * 0.90, bw * 0.78, scale, phase, stream_dx * 1.35, 0.78 * intensity, view_prof, uid, count=8, seed_offset=88.0))

    # Oil-soaked charred mashal torch head at (cx, cy)
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + 6.0 * scale)}" '
        f'rx="{_f(22.0 * scale)}" ry="{_f(11.0 * scale * max(0.85, view_prof["ember_ry"] * 1.5))}" '
        f'fill="{p["char_wood"]}" stroke="{p["vermilion"]}" stroke-width="{_f(1.8 * scale)}"/>'
    )
    parts.append(
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + 3.0 * scale)}" '
        f'rx="{_f(16.0 * scale)}" ry="{_f(7.5 * scale)}" fill="url(#{uid}_ember_bed)"/>'
    )

    parts.append(
        f'<ellipse cx="{_f(cx + stream_dx * 0.42)}" cy="{_f(cy - bh * 0.34)}" '
        f'rx="{_f(bw * 0.82)}" ry="{_f(bh * 0.50)}" fill="url(#{uid}_bloom)" opacity="{_f(0.80 * intensity)}"/>'
    )

    # Long trailing wind-whipped flame ribbons
    d_tail_out, tip_main = _organic_flame_tongue_path(
        cx, cy + 2.0 * scale, bw * 0.74, bh * 1.00,
        phase=phase, wind_dx=stream_dx * 1.25, seed=91.4, turbulence=1.26,
        curl_bias=stream_sign * 0.38, tip_sharpness=1.32,
    )
    parts.append(f'<path d="{d_tail_out}" fill="url(#{uid}_outer)"/>')
    parts.append(_render_crayon_outline_accents(d_tail_out, scale, p["ember_deep"], 0.46))

    # Secondary trailing wind-shedding tongue
    d_tail_sub, tip_sub = _organic_flame_tongue_path(
        cx + stream_sign * 10.0 * scale, cy - 4.0 * scale, bw * 0.48, bh * 0.84,
        phase=(phase + 0.18) % 1.0, wind_dx=stream_dx * 1.48, seed=93.8, turbulence=1.35,
        curl_bias=stream_sign * 0.48, tip_sharpness=1.35,
    )
    parts.append(f'<path d="{d_tail_sub}" fill="url(#{uid}_mid)" opacity="0.92"/>')

    # Mid bright flame body
    d_mid, _ = _organic_flame_tongue_path(
        cx, cy, bw * 0.54, bh * 0.74,
        phase=(phase + 0.08) % 1.0, wind_dx=stream_dx * 0.92, seed=95.2, turbulence=1.08,
        curl_bias=stream_sign * 0.24,
    )
    parts.append(f'<path d="{d_mid}" fill="url(#{uid}_mid)"/>')

    # Inner saffron-gold stream
    d_in, _ = _organic_flame_tongue_path(
        cx, cy - 1.0 * scale, bw * 0.36, bh * 0.52,
        phase=(phase + 0.14) % 1.0, wind_dx=stream_dx * 0.62, seed=97.1, turbulence=0.88,
    )
    parts.append(f'<path d="{d_in}" fill="url(#{uid}_inner)"/>')

    # Hot ivory base heart
    d_core, _ = _organic_flame_tongue_path(
        cx, cy - 2.0 * scale, bw * 0.22, bh * 0.30,
        phase=(phase + 0.20) % 1.0, wind_dx=stream_dx * 0.36, seed=99.0, turbulence=0.65,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{uid}_core)"/>')

    # Shedding downwind flame wisps
    parts.append(_detached_flame_lick(tip_main[0], tip_main[1], scale * 0.95, phase, stream_dx * 1.15, seed=101.2, fill_ref=f"url(#{uid}_mid)", opacity_scale=intensity))
    parts.append(_detached_flame_lick(tip_sub[0], tip_sub[1], scale * 0.75, (phase + 0.52) % 1.0, stream_dx * 1.25, seed=103.5, fill_ref=f"url(#{uid}_inner)", opacity_scale=intensity))

    if include_embers:
        parts.append(_render_embers_and_sparks(cx, cy, bw * 0.85, bh * 0.92, scale, phase, stream_dx * 1.45, 22, view_prof, intensity, seed_offset=95.0))

    return "".join(parts)


def _style_cosmic_pralaya_inferno(
    cx: float, cy: float, phase: float, scale: float, intensity: float,
    wind_dx: float, view_prof: Dict[str, float],
    include_smoke: bool, include_embers: bool, include_ground_glow: bool, uid: str,
) -> str:
    p = FIRE_PALETTE
    bw = 236.0 * scale * view_prof["width_scale"]
    bh = 208.0 * scale * view_prof["height_scale"] * (0.78 + 0.22 * intensity)
    rx = bw * 0.54
    ry = rx * view_prof["ember_ry"]
    parts: List[str] = []

    if include_ground_glow:
        parts.append(_render_ground_glow(cx, cy + 4.0 * scale, rx * 1.38, rx * view_prof["glow_ry"] * 1.28, phase, intensity, uid))

    # Towering warm-charcoal smoke columns billowing skyward
    if include_smoke:
        parts.append(_render_smoke_plume(cx - bw * 0.24, cy, bh * 1.05, bw * 0.62, scale, phase, wind_dx, 0.95 * intensity, view_prof, uid, count=7, seed_offset=110.0))
        parts.append(_render_smoke_plume(cx + bw * 0.22, cy, bh * 1.02, bw * 0.64, scale, (phase + 0.35) % 1.0, wind_dx, 0.92 * intensity, view_prof, uid, count=7, seed_offset=125.0))

    # Molten apocalyptic fissure ember base
    parts.append(_render_ember_bed(cx, cy + 6.0 * scale, rx, ry, phase, scale, uid, wood_logs=False))

    # Wide atmospheric crimson-amber bloom
    parts.append(
        f'<ellipse cx="{_f(cx + wind_dx * 0.25)}" cy="{_f(cy - bh * 0.42)}" '
        f'rx="{_f(bw * 0.68)}" ry="{_f(bh * 0.62)}" fill="url(#{uid}_bloom)" opacity="{_f(0.92 * intensity)}"/>'
    )

    # 5 surging apocalyptic fire peaks
    peak_specs = [
        (-0.38, 0.36, 0.76, 131.0, -0.30, 0.00),
        (-0.20, 0.42, 0.94, 133.5, -0.14, 0.14),
        (0.00, 0.48, 1.06, 136.1, 0.04, 0.28),
        (0.20, 0.42, 0.92, 138.7, 0.16, 0.42),
        (0.38, 0.36, 0.74, 141.2, 0.32, 0.56),
    ]
    tips: List[Tuple[float, float]] = []
    for xoff, wf, hf, sd, cb, ph_off in peak_specs:
        d, tip = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 3.0 * scale, bw * wf, bh * hf,
            phase=(phase + ph_off) % 1.0, wind_dx=wind_dx, seed=sd, turbulence=1.28, curl_bias=cb,
        )
        tips.append(tip)
        parts.append(f'<path d="{d}" fill="url(#{uid}_outer)"/>')
        parts.append(_render_crayon_outline_accents(d, scale, p["ember_deep"], 0.44))

    # Mid raging inferno waves (4 overlapping)
    mid_specs = [
        (-0.28, 0.32, 0.64, 145.0, -0.18, 0.08),
        (-0.08, 0.38, 0.80, 147.4, -0.05, 0.22),
        (0.11, 0.38, 0.78, 149.8, 0.08, 0.36),
        (0.28, 0.30, 0.60, 152.2, 0.20, 0.50),
    ]
    for xoff, wf, hf, sd, cb, ph_off in mid_specs:
        d, _ = _organic_flame_tongue_path(
            cx + bw * xoff, cy + 1.0 * scale, bw * wf, bh * hf,
            phase=(phase + ph_off) % 1.0, wind_dx=wind_dx * 0.85, seed=sd, turbulence=1.12, curl_bias=cb,
        )
        parts.append(f'<path d="{d}" fill="url(#{uid}_mid)"/>')

    # Inner solar-gold furnace wall (3 cores)
    for xoff, wf, hf, sd in [(-0.20, 0.24, 0.48, 156.0), (0.00, 0.30, 0.60, 158.3), (0.20, 0.24, 0.46, 160.7)]:
        d, _ = _organic_flame_tongue_path(
            cx + bw * xoff, cy, bw * wf, bh * hf,
            phase=(phase + 0.12) % 1.0, wind_dx=wind_dx * 0.68, seed=sd, turbulence=0.92,
        )
        parts.append(f'<path d="{d}" fill="url(#{uid}_inner)"/>')

    # Blazing warm-ivory central furnace core
    d_core, _ = _organic_flame_tongue_path(
        cx, cy - 2.0 * scale, bw * 0.24, bh * 0.36,
        phase=(phase + 0.18) % 1.0, wind_dx=wind_dx * 0.45, seed=164.1, turbulence=0.72,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{uid}_core)"/>')

    # Detaching flame licks & heat shimmer
    for idx, (tx, ty) in enumerate(tips):
        parts.append(_detached_flame_lick(tx, ty, scale * 1.0, phase, wind_dx, seed=170.0 + idx * 3.9, fill_ref=f"url(#{uid}_mid)", opacity_scale=intensity))

    parts.append(_render_heat_shimmer_arcs(cx, cy, bw * 0.9, bh, scale, phase, wind_dx, count=5))

    if include_embers:
        parts.append(_render_embers_and_sparks(cx, cy, bw * 0.98, bh * 1.12, scale, phase, wind_dx, 32, view_prof, intensity, vortex=True, seed_offset=140.0))

    return "".join(parts)


_STYLE_DISPATCH = {
    "yajna_havan_flame": _style_yajna_havan_flame,
    "agni_wildfire_blaze": _style_agni_wildfire_blaze,
    "shiva_third_eye_fire": _style_shiva_third_eye_fire,
    "lamp_diya_flame": _style_lamp_diya_flame,
    "torch_mashal_flame": _style_torch_mashal_flame,
    "cosmic_pralaya_inferno": _style_cosmic_pralaya_inferno,
}


# ---------------------------------------------------------------------------
# 7. CLEAN REUSABLE PUBLIC API
# ---------------------------------------------------------------------------

def render_fire_svg(
    cx: float,
    cy: float,
    style: str = "yajna_havan_flame",
    phase: float = 0.5,
    scale: float = 1.0,
    intensity: float = 1.0,
    wind_deg: float = 0.0,
    view: str = "side",
    include_smoke: bool = True,
    include_embers: bool = True,
    include_ground_glow: bool = True,
    uid: Optional[str] = None,
) -> str:
    """
    Render a self-contained warm-crayon realistic fire `<g>` SVG fragment with
    scoped `<defs>` (zero duplicate IDs, NaN/Inf safe).

    Parameters
    ----------
    cx, cy : float
        Anchor coordinates of the fire base (in SVG canvas units).
    style : str
        One of the 6 styles in FIRE_STYLES.
    phase : float
        Seamless cyclic animation phase in [0.0, 1.0).
    scale : float
        Overall size multiplier (clamped safely to [0.1, 8.0]).
    intensity : float
        Flame energy / luminance multiplier (clamped safely to [0.15, 2.0]).
    wind_deg : float
        Wind tilt angle in degrees (-75..+75). Positive tilts flames right;
        for torch_mashal_flame, streams trailing tail opposite wind_deg.
    view : str
        Camera angle: "front", "3/4", "side", "high_angle_40", "birdseye_60".
    include_smoke, include_embers, include_ground_glow : bool
        Toggle optional atmospheric layers.
    uid : Optional[str]
        Optional unique prefix for scoped gradient IDs.
    """
    scx = _safe_float(cx, 0.0)
    scy = _safe_float(cy, 0.0)
    sphase = _safe_float(phase, 0.5) % 1.0
    sscale = _safe_float(scale, 1.0, lo=0.1, hi=8.0)
    sint = _safe_float(intensity, 1.0, lo=0.15, hi=2.0)
    swind = _safe_float(wind_deg, 0.0, lo=-75.0, hi=75.0)

    style_key = _norm_style(style)
    view_key = _norm_view(view)
    view_prof = _VIEW_PROFILES[view_key]
    suid = _make_uid(uid, prefix="ffx")

    # Convert wind_deg into horizontal displacement at flame height
    wind_dx = math.tan(math.radians(swind)) * 96.0 * sscale
    wind_dx = max(-220.0 * sscale, min(220.0 * sscale, wind_dx))

    defs_svg = _build_scoped_defs(suid)
    body_svg = _STYLE_DISPATCH[style_key](
        scx, scy, sphase, sscale, sint, wind_dx, view_prof,
        bool(include_smoke), bool(include_embers), bool(include_ground_glow), suid,
    )

    return (
        f'<g id="{suid}_root" data-fire-style="{style_key}" data-fire-view="{view_key}">'
        f"{defs_svg}{body_svg}</g>"
    )


def render_fire_wall_svg(
    x0: float,
    x1: float,
    base_y: float,
    style: str = "agni_wildfire_blaze",
    count: int = 5,
    phase: float = 0.5,
    scale: float = 1.0,
    wind_deg: float = 12.0,
    view: str = "side",
    uid: Optional[str] = None,
) -> str:
    """
    Spawn a continuous organic fire line/wall spanning from x0 to x1 at base_y
    across any battlefield, palace rampart, or sacrificial altar.
    """
    sx0 = _safe_float(x0, 0.0)
    sx1 = _safe_float(x1, 400.0)
    sby = _safe_float(base_y, 300.0)
    sphase = _safe_float(phase, 0.5) % 1.0
    sscale = _safe_float(scale, 1.0, lo=0.1, hi=6.0)
    swind = _safe_float(wind_deg, 12.0, lo=-75.0, hi=75.0)
    n = max(1, min(24, int(_safe_float(count, 5, lo=1.0, hi=24.0))))

    style_key = _norm_style(style)
    view_key = _norm_view(view)
    view_prof = _VIEW_PROFILES[view_key]
    suid = _make_uid(uid, prefix="ffwall")

    mid_x = 0.5 * (sx0 + sx1)
    span_w = max(40.0 * sscale, abs(sx1 - sx0))
    glow_ry = max(18.0 * sscale, 56.0 * sscale * view_prof["glow_ry"])

    parts: List[str] = [f'<g id="{suid}_wall" data-fire-wall-style="{style_key}">']
    # Shared continuous base glow & ember strip
    parts.append(
        f'<defs><radialGradient id="{suid}_strip" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{FIRE_PALETTE["saffron_amber"]}" stop-opacity="0.52"/>'
        f'<stop offset="55%" stop-color="{FIRE_PALETTE["vermilion"]}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{FIRE_PALETTE["ember_crimson"]}" stop-opacity="0.0"/>'
        f'</radialGradient></defs>'
        f'<ellipse cx="{_f(mid_x)}" cy="{_f(sby + 6.0 * sscale)}" '
        f'rx="{_f(span_w * 0.62)}" ry="{_f(glow_ry)}" fill="url(#{suid}_strip)"/>'
    )

    for i in range(n):
        t = 0.5 if n == 1 else i / float(n - 1)
        px = sx0 + (sx1 - sx0) * t
        # Staggered vertical depth, scale, and phase for organic continuity
        jitter_y = math.sin(i * 2.4 + 0.7) * 6.0 * sscale
        local_scale = sscale * (0.86 + 0.28 * _hash01(i * 5.3 + 2.1))
        local_phase = (sphase + i * 0.173) % 1.0
        parts.append(
            render_fire_svg(
                cx=px,
                cy=sby + jitter_y,
                style=style_key,
                phase=local_phase,
                scale=local_scale,
                intensity=0.95 + 0.12 * _hash01(i * 3.1),
                wind_deg=swind + math.sin(i * 1.9) * 4.0,
                view=view_key,
                include_smoke=(i % 2 == 0 or n <= 3),
                include_embers=True,
                include_ground_glow=False,
                uid=f"{suid}_u{i}",
            )
        )

    parts.append("</g>")
    return "".join(parts)


def fire_fx_showcase_frame(
    style: str = "yajna_havan_flame",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#2a1d14",
    uid: Optional[str] = None,
) -> str:
    """Render a full standalone SVG showcase frame for a single fire style."""
    w = int(_safe_float(width, 1280, lo=160.0, hi=4096.0))
    h = int(_safe_float(height, 720, lo=120.0, hi=2160.0))
    style_key = _norm_style(style)
    view_key = _norm_view(view)
    meta = FIRE_STYLES[style_key]
    suid = _make_uid(uid, prefix="ffshow")
    p = FIRE_PALETTE

    cx = w * 0.50
    cy = h * 0.72
    scale = min(w / 1280.0, h / 720.0) * 1.75
    wind_deg = float(meta["default_wind_deg"])

    fire_svg = render_fire_svg(
        cx=cx, cy=cy, style=style_key, phase=phase, scale=scale,
        intensity=1.05, wind_deg=wind_deg, view=view_key,
        include_smoke=True, include_embers=True, include_ground_glow=True,
        uid=f"{suid}_fire",
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>'
        f'<radialGradient id="{suid}_bg" cx="50%" cy="62%" r="68%">'
        f'<stop offset="0%" stop-color="#3f281c"/>'
        f'<stop offset="58%" stop-color="{bg}"/>'
        f'<stop offset="100%" stop-color="#1c120d"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect width="{w}" height="{h}" fill="url(#{suid}_bg)"/>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy + 14.0)}" rx="{_f(w * 0.42)}" ry="{_f(h * 0.13)}" '
        f'fill="{p["ground_umber"]}" opacity="0.65"/>'
        f"{fire_svg}"
        f'<rect x="28" y="24" width="440" height="66" rx="12" fill="#221610" '
        f'stroke="{p["panel_frame"]}" stroke-width="1.8" opacity="0.88"/>'
        f'<text x="48" y="54" fill="{p["label_ivory"]}" font-family="DejaVu Sans, sans-serif" '
        f'font-size="22" font-weight="700">{meta["label"]}</text>'
        f'<text x="48" y="77" fill="{p["label_gold"]}" font-family="DejaVu Sans, sans-serif" '
        f'font-size="14">{meta["subtitle"]} · view={view_key}</text>'
        f"</svg>"
    )


def fire_fx_6panel_showcase_svg(
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#241812",
    uid: Optional[str] = None,
) -> str:
    """
    Render a crisp 2x3 (6-panel) showcase SVG displaying all 6 realistic
    warm-crayon fire styles simultaneously with clear labels.
    """
    w = int(_safe_float(width, 1280, lo=320.0, hi=4096.0))
    h = int(_safe_float(height, 720, lo=240.0, hi=2160.0))
    sphase = _safe_float(phase, 0.5) % 1.0
    view_key = _norm_view(view)
    suid = _make_uid(uid, prefix="ff6p")
    p = FIRE_PALETTE

    header_h = 54.0
    pad_x = 18.0
    pad_y = 14.0
    gap = 14.0
    cols = 3
    rows = 2
    cell_w = (w - 2.0 * pad_x - (cols - 1) * gap) / cols
    cell_h = (h - header_h - 2.0 * pad_y - (rows - 1) * gap) / rows

    styles = list_fire_styles()
    # Per-style custom showcase placement/scale so every fire fills its card cleanly
    panel_cfg = {
        "yajna_havan_flame":      {"cx_f": 0.50, "cy_f": 0.73, "sc": 0.86, "wind": 5.0},
        "agni_wildfire_blaze":    {"cx_f": 0.46, "cy_f": 0.73, "sc": 0.83, "wind": 18.0},
        "shiva_third_eye_fire":   {"cx_f": 0.50, "cy_f": 0.73, "sc": 0.85, "wind": 0.0},
        "lamp_diya_flame":        {"cx_f": 0.50, "cy_f": 0.73, "sc": 0.96, "wind": 4.0},
        "torch_mashal_flame":     {"cx_f": 0.34, "cy_f": 0.74, "sc": 0.86, "wind": 38.0},
        "cosmic_pralaya_inferno": {"cx_f": 0.50, "cy_f": 0.74, "sc": 0.78, "wind": 10.0},
    }

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<defs>',
        f'<linearGradient id="{suid}_canvas_bg" x1="0" y1="0" x2="0" y2="1">',
        f'<stop offset="0%" stop-color="#2b1c14"/>',
        f'<stop offset="100%" stop-color="{bg}"/>',
        f'</linearGradient>',
        f'<radialGradient id="{suid}_cell_bg" cx="50%" cy="68%" r="66%">',
        f'<stop offset="0%" stop-color="#3c261a"/>',
        f'<stop offset="68%" stop-color="#281a13"/>',
        f'<stop offset="100%" stop-color="#1d130e"/>',
        f'</radialGradient>',
    ]
    for idx in range(len(styles)):
        r = idx // cols
        c = idx % cols
        x0 = pad_x + c * (cell_w + gap)
        y0 = header_h + pad_y + r * (cell_h + gap)
        parts.append(
            f'<clipPath id="{suid}_clip_{idx}">'
            f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(cell_w)}" height="{_f(cell_h)}" rx="12"/>'
            f'</clipPath>'
        )
    parts.append("</defs>")

    # Background + header bar
    parts.append(f'<rect width="{w}" height="{h}" fill="url(#{suid}_canvas_bg)"/>')
    parts.append(
        f'<text x="{_f(pad_x + 4)}" y="34" fill="{p["label_ivory"]}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="22" font-weight="700">'
        f'Warm-Crayon Realistic Fire FX Studio — 6 Reusable Styles</text>'
    )
    parts.append(
        f'<text x="{_f(w - pad_x - 4)}" y="33" text-anchor="end" fill="{p["label_gold"]}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="13">'
        f'kit_v90 · view={view_key} · organic convective turbulence</text>'
    )

    for idx, skey in enumerate(styles):
        meta = FIRE_STYLES[skey]
        cfg = panel_cfg[skey]
        r = idx // cols
        c = idx % cols
        x0 = pad_x + c * (cell_w + gap)
        y0 = header_h + pad_y + r * (cell_h + gap)

        # Panel background
        parts.append(
            f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(cell_w)}" height="{_f(cell_h)}" '
            f'rx="12" fill="url(#{suid}_cell_bg)"/>'
        )

        # Clipped fire content
        fcx = x0 + cell_w * cfg["cx_f"]
        fcy = y0 + cell_h * cfg["cy_f"]
        fsc = cfg["sc"] * min(cell_w / 404.0, cell_h / 312.0)
        fire_frag = render_fire_svg(
            cx=fcx,
            cy=fcy,
            style=skey,
            phase=(sphase + idx * 0.08) % 1.0,
            scale=fsc,
            intensity=1.04,
            wind_deg=cfg["wind"],
            view=view_key,
            include_smoke=True,
            include_embers=True,
            include_ground_glow=True,
            uid=f"{suid}_p{idx}",
        )
        parts.append(f'<g clip-path="url(#{suid}_clip_{idx})">')
        parts.append(
            f'<ellipse cx="{_f(x0 + cell_w * 0.5)}" cy="{_f(fcy + 10.0)}" '
            f'rx="{_f(cell_w * 0.44)}" ry="{_f(cell_h * 0.12)}" '
            f'fill="{p["ground_umber"]}" opacity="0.60"/>'
        )
        parts.append(fire_frag)
        # Subtle bottom label pill
        parts.append(
            f'<rect x="{_f(x0 + 10)}" y="{_f(y0 + cell_h - 46)}" '
            f'width="{_f(cell_w - 20)}" height="36" rx="8" fill="#1e140e" opacity="0.78"/>'
        )
        parts.append(
            f'<text x="{_f(x0 + 20)}" y="{_f(y0 + cell_h - 28)}" fill="{p["label_ivory"]}" '
            f'font-family="DejaVu Sans, sans-serif" font-size="14" font-weight="700">'
            f'{idx + 1}. {meta["label"]}</text>'
        )
        parts.append(
            f'<text x="{_f(x0 + 20)}" y="{_f(y0 + cell_h - 14)}" fill="{p["label_gold"]}" '
            f'font-family="DejaVu Sans, sans-serif" font-size="11">'
            f'{skey} · {meta["subtitle"]}</text>'
        )
        parts.append("</g>")

        # Warm ochre panel frame
        parts.append(
            f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(cell_w)}" height="{_f(cell_h)}" '
            f'rx="12" fill="none" stroke="{p["panel_frame"]}" stroke-width="1.6" opacity="0.72"/>'
        )

    parts.append("</svg>")
    return "".join(parts)


if __name__ == "__main__":
    print("fire_fx_studio.py — Reusable Warm-Crayon Fire Styles:", list_fire_styles())
