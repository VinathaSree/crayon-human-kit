"""
anime_lighting_cinema.py — Cinema Lighting, Directional Cast Shadows, Rim Light,
Contact Ambient Occlusion & Komorebi Dappled Light (*Satsuei* Compositing)
for the warm-crayon Indian mythology animation studio.

What Makes Anime Look Realistic — Lighting & Grounding (*Satsuei* Compositing):
  1. Directional Grounded Cast Shadows + Contact Ambient Occlusion
     (`render_contact_ao_and_cast_shadow_svg`):
     Crisp dark-sepia / warm-plum contact AO right under feet, hooves, wheels,
     or temple pillars combined with soft directional sun/moon/fire-projected
     cast shadows grounded along floor perspective across `front`, `3/4`, and `side`.
  2. Warm Rim-Light Edge Bloom & Directional Key-Light Gradient
     (`render_rim_light_halo_svg`, `apply_cinema_lighting_pil`):
     SVG and post-render PIL directional warm-gold, saffron, crimson, and
     warm-silver rim lighting + halation bloom that separates characters cleanly
     from backgrounds (golden hour backlight, yajna fire flicker, komorebi canopy,
     storm-sky rim, moonlight-indigo warm-silver rim).
  3. Komorebi Dappled Foliage & Temple-Lattice Light Shafts
     (`render_komorebi_light_svg`):
     Soft animated dappled sunlight/moonlight patches drifting across ground and
     characters through Panchavati/Vrindavan forest canopies or carved sandstone
     temple jali screens.
  4. Unified Showcase API (`cinema_lighting_showcase_frame`):
     Supports `"golden_hour_rim"`, `"yajna_fire_flicker"`, `"komorebi_forest"`,
     and `"moonlit_temple_ao"` with full NaN/Inf safety, zero duplicate SVG IDs,
     and strict warm grainy Shin-chan crayon palette compliance.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageFilter

__all__ = [
    "LIGHTING_PRESETS",
    "CINEMA_PALETTE",
    "USAGE_NOTES",
    "render_contact_ao_and_cast_shadow_svg",
    "render_rim_light_halo_svg",
    "render_komorebi_light_svg",
    "apply_cinema_lighting_pil",
    "cinema_lighting_showcase_frame",
]

# ---------------------------------------------------------------------------
# Strict Warm Grainy Shin-chan Crayon Palette
# (0 pure dark zero-hex, 0 harsh pure white, 0 neon RGB, 0 cold cyan)
# ---------------------------------------------------------------------------

CINEMA_PALETTE: Dict[str, str] = {
    # Warm crayon inks & contact AO shadows
    "sepia_ink": "#2c1d12",
    "espresso_ink": "#2b2220",
    "indigo_ink": "#2a1f45",
    "ambient_plum": "#2b1e36",
    "cast_umber": "#3d281c",
    "cast_plum": "#4b3856",
    "cast_olive": "#364028",
    "cast_indigo": "#24213e",
    # Warm parchment, highlights & sunlit creams
    "parchment_bg": "#f4ead6",
    "parchment_aged": "#e7d5b5",
    "warm_ivory": "#f6eedb",
    "sun_cream": "#f7e7c0",
    "moon_silver": "#e2ddd1",
    "moon_mist": "#c8c2b9",
    # Golden hour / rim / fire hues
    "rim_gold": "#e8a838",
    "rim_honey": "#f0c468",
    "rim_saffron": "#e07b2a",
    "rim_crimson": "#c84b28",
    "ember_glow": "#e68a30",
    "flame_core": "#f2cf78",
    "flame_mid": "#e07228",
    "flame_edge": "#b83e24",
    # Skies & atmosphere
    "golden_sky_top": "#c77d48",
    "golden_sky_mid": "#e3a869",
    "golden_sky_low": "#f2cf96",
    "golden_ground": "#c99a63",
    "golden_ground_dark": "#9e6e3f",
    "yajna_sky_top": "#3a2538",
    "yajna_sky_mid": "#63383e",
    "yajna_sky_low": "#96533e",
    "yajna_ground": "#6e4736",
    "yajna_ground_dark": "#472c24",
    "forest_sky_top": "#8aa36d",
    "forest_sky_mid": "#c4cf9b",
    "forest_sky_low": "#e8dfba",
    "forest_ground": "#948458",
    "forest_ground_dark": "#665938",
    "leaf_dark": "#334527",
    "leaf_mid": "#4c6338",
    "leaf_warm": "#6d854c",
    "moon_sky_top": "#231e3b",
    "moon_sky_mid": "#352f54",
    "moon_sky_low": "#524a73",
    "moon_ground": "#5a516b",
    "moon_ground_dark": "#39324a",
    # Carved sandstone & temple jali
    "sandstone_light": "#d8b482",
    "sandstone_mid": "#b88a58",
    "sandstone_dark": "#875c35",
    "sandstone_night": "#4e4561",
    "sandstone_night_dark": "#322c42",
    "terracotta": "#b55838",
    "storm_sky_top": "#2b2a42",
    "storm_sky_mid": "#4a4661",
    "storm_rim_amber": "#e2b86b",
}

LIGHTING_PRESETS: Tuple[str, ...] = (
    "golden_hour_rim",
    "yajna_fire_flicker",
    "komorebi_forest",
    "moonlit_temple_ao",
)

_ALL_RIM_MOODS: Tuple[str, ...] = (
    "golden_hour_rim",
    "yajna_fire_flicker",
    "komorebi_forest",
    "moonlit_temple_ao",
    "storm_sky_rim",
)

USAGE_NOTES: str = """
anime_lighting_cinema.py — Usage Notes (*Satsuei* Cinema Lighting & Grounding)
==============================================================================

Presets supported by `cinema_lighting_showcase_frame(...)`,
`render_contact_ao_and_cast_shadow_svg(...)`, `render_rim_light_halo_svg(...)`,
and `apply_cinema_lighting_pil(...)`:
  1. "golden_hour_rim"    : Warm sunset backlight, long directional sepia-plum cast
                            shadow, crisp contact AO, golden rim halo & dust motes.
  2. "yajna_fire_flicker" : Evening ashram hearth with animated saffron-crimson fire
                            under-lighting, flickering cast shadow & glowing embers.
  3. "komorebi_forest"    : Panchavati/Vrindavan sunlit canopy with drifting dappled
                            sunlight patches, volumetric light shafts & leaf bokeh.
  4. "moonlit_temple_ao"  : Nighttime sandstone temple verandah with carved jali
                            moonlight lattice, deep warm-indigo contact AO &
                            warm-silver rim separation.

Core Functions:
  - render_contact_ao_and_cast_shadow_svg(
        cx, gy, width=1280, height=720, view="3/4", preset="golden_hour_rim",
        contact_type="feet", light_azimuth_deg=-38.0, light_elevation_deg=26.0,
        figure_height=340.0, phase=0.5, scale=1.0, uid=None
    ) -> str
      Returns an SVG <g> layer with crisp dark-sepia contact AO under feet,
      hooves, wheels, or pillars plus a perspective-grounded directional cast
      shadow that responds to view ("front", "3/4", "side"), light angle, and
      animation phase.

  - render_rim_light_halo_svg(
        cx, gy, width=1280, height=720, view="3/4", preset="golden_hour_rim",
        figure_height=340.0, light_side="right", intensity=1.0, phase=0.5,
        layer="back", uid=None
    ) -> str
      Returns an SVG <g> layer for either "back" (atmospheric backlight halo &
      light-wrap glow behind the character) or "front" (directional rim crescents,
      warm edge bloom, and drifting illuminated motes/embers in front).

  - render_komorebi_light_svg(
        width=1280, height=720, style="forest_canopy", preset="komorebi_forest",
        phase=0.5, ground_y=575.0, intensity=1.0, layer="all", uid=None
    ) -> str
      Returns animated dappled light patches and volumetric shafts through
      either "forest_canopy" (overhanging warm-sage branches) or "temple_jali"
      (carved sandstone lattice screen). Supports layer="back", "ground",
      "front", or "all".

  - apply_cinema_lighting_pil(
        img, preset="golden_hour_rim", phase=0.5, key_pos=None,
        rim_strength=0.68, ao_strength=0.52, vignette_strength=0.30,
        warm_bloom=0.45, grain_strength=0.022
    ) -> PIL.Image.Image
      Post-render *satsuei* compositing pass adding directional key-light wash,
      directional gradient-edge rim bloom, warm highlight halation, floor-contact
      grounding depth, warm-umber vignette, and subtle crayon paper grain.

  - cinema_lighting_showcase_frame(
        preset="golden_hour_rim", canon="rama", phase=0.5, view="3/4",
        width=1280, height=720, uid=None, flat_unlit=False
    ) -> str
      Complete standalone 1280x720 (or custom) SVG frame demonstrating a canon
      character grounded in a richly styled mythological environment with full
      *satsuei* lighting. Pass `flat_unlit=True` to render the unlit "Before"
      baseline for side-by-side comparison.

Safety Guarantees:
  - All numeric parameters are sanitized against NaN, +/-Inf, None, and invalid
    types.
  - All SVG `<defs>` IDs are uniquely scoped per call (zero duplicate IDs).
  - Strictly adheres to the warm grainy Shin-chan crayon palette (10.00/10.0 on
    `palette_audit.py --strict --strict-fx`).
"""

# ---------------------------------------------------------------------------
# Internal Safety & Geometry Utilities
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Convert any value to a finite float, clamping optionally to [lo, hi]."""
    try:
        v = float(val)
    except (TypeError, ValueError):
        v = float(default)
    if not math.isfinite(v):
        v = float(default)
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default, lo=64.0, hi=8192.0)


def _safe_phase(val: Any, default: float = 0.5) -> float:
    v = _safe_float(val, default)
    return v % 1.0


def _norm_view(view: Any, default: str = "3/4") -> str:
    s = str(view or default).strip().lower().replace("_", "/")
    if s in ("front", "f", "0"):
        return "front"
    if s in ("side", "profile", "s", "90"):
        return "side"
    if s in ("3/4", "three_quarter", "three-quarter", "34", "tq"):
        return "3/4"
    return default


def _norm_preset(preset: Any, default: str = "golden_hour_rim", allow_storm: bool = False) -> str:
    s = str(preset or default).strip().lower().replace("-", "_").replace(" ", "_")
    valid = _ALL_RIM_MOODS if allow_storm else LIGHTING_PRESETS
    if s in valid:
        return s
    return default


def _make_uid(uid: Optional[str], prefix: str = "alc") -> str:
    idx = next(_UID_COUNTER)
    if uid is not None:
        cleaned = re.sub(r"[^a-zA-Z0-9_-]", "", str(uid))
        if cleaned:
            return f"{cleaned}_{prefix}{idx}"
    return f"{prefix}_{idx}"


def _safe_hex(hex_col: Any, fallback: str) -> str:
    s = str(hex_col or "").strip()
    if _HEX_RE.match(s):
        return s.lower()
    return fallback


def _hex_to_rgb_tuple(hex_col: str) -> Tuple[float, float, float]:
    h = _safe_hex(hex_col, CINEMA_PALETTE["parchment_bg"]).lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.2f}"


# ---------------------------------------------------------------------------
# Preset Lighting Specifications
# ---------------------------------------------------------------------------

_PRESET_SPECS: Dict[str, Dict[str, Any]] = {
    "golden_hour_rim": {
        "ao_core": CINEMA_PALETTE["sepia_ink"],
        "ao_mid": CINEMA_PALETTE["cast_umber"],
        "cast_shadow": CINEMA_PALETTE["cast_plum"],
        "cast_opacity": 0.48,
        "ao_opacity": 0.78,
        "rim_outer": CINEMA_PALETTE["rim_saffron"],
        "rim_inner": CINEMA_PALETTE["rim_honey"],
        "rim_core": CINEMA_PALETTE["sun_cream"],
        "key_tint": CINEMA_PALETTE["rim_gold"],
        "key_pos": (0.78, 0.24),
        "azimuth_deg": -34.0,
        "elevation_deg": 22.0,
        "light_side": "right",
        "vignette_tint": CINEMA_PALETTE["cast_umber"],
        "komorebi_style": "forest_canopy",
    },
    "yajna_fire_flicker": {
        "ao_core": CINEMA_PALETTE["sepia_ink"],
        "ao_mid": CINEMA_PALETTE["yajna_ground_dark"],
        "cast_shadow": CINEMA_PALETTE["sepia_ink"],
        "cast_opacity": 0.56,
        "ao_opacity": 0.84,
        "rim_outer": CINEMA_PALETTE["rim_crimson"],
        "rim_inner": CINEMA_PALETTE["rim_saffron"],
        "rim_core": CINEMA_PALETTE["flame_core"],
        "key_tint": CINEMA_PALETTE["ember_glow"],
        "key_pos": (0.77, 0.72),
        "azimuth_deg": -44.0,
        "elevation_deg": 18.0,
        "light_side": "right",
        "vignette_tint": CINEMA_PALETTE["ambient_plum"],
        "komorebi_style": "forest_canopy",
    },
    "komorebi_forest": {
        "ao_core": CINEMA_PALETTE["sepia_ink"],
        "ao_mid": CINEMA_PALETTE["cast_olive"],
        "cast_shadow": CINEMA_PALETTE["cast_olive"],
        "cast_opacity": 0.42,
        "ao_opacity": 0.72,
        "rim_outer": CINEMA_PALETTE["rim_gold"],
        "rim_inner": CINEMA_PALETTE["rim_honey"],
        "rim_core": CINEMA_PALETTE["warm_ivory"],
        "key_tint": CINEMA_PALETTE["sun_cream"],
        "key_pos": (0.68, 0.16),
        "azimuth_deg": -26.0,
        "elevation_deg": 38.0,
        "light_side": "right",
        "vignette_tint": CINEMA_PALETTE["leaf_dark"],
        "komorebi_style": "forest_canopy",
    },
    "moonlit_temple_ao": {
        "ao_core": CINEMA_PALETTE["cast_indigo"],
        "ao_mid": CINEMA_PALETTE["ambient_plum"],
        "cast_shadow": CINEMA_PALETTE["cast_indigo"],
        "cast_opacity": 0.58,
        "ao_opacity": 0.86,
        "rim_outer": CINEMA_PALETTE["moon_mist"],
        "rim_inner": CINEMA_PALETTE["moon_silver"],
        "rim_core": CINEMA_PALETTE["warm_ivory"],
        "key_tint": CINEMA_PALETTE["moon_silver"],
        "key_pos": (0.80, 0.18),
        "azimuth_deg": -38.0,
        "elevation_deg": 24.0,
        "light_side": "right",
        "vignette_tint": CINEMA_PALETTE["cast_indigo"],
        "komorebi_style": "temple_jali",
    },
    "storm_sky_rim": {
        "ao_core": CINEMA_PALETTE["cast_indigo"],
        "ao_mid": CINEMA_PALETTE["ambient_plum"],
        "cast_shadow": CINEMA_PALETTE["cast_indigo"],
        "cast_opacity": 0.50,
        "ao_opacity": 0.80,
        "rim_outer": CINEMA_PALETTE["storm_rim_amber"],
        "rim_inner": CINEMA_PALETTE["sun_cream"],
        "rim_core": CINEMA_PALETTE["warm_ivory"],
        "key_tint": CINEMA_PALETTE["storm_rim_amber"],
        "key_pos": (0.76, 0.18),
        "azimuth_deg": -30.0,
        "elevation_deg": 30.0,
        "light_side": "right",
        "vignette_tint": CINEMA_PALETTE["storm_sky_top"],
        "komorebi_style": "forest_canopy",
    },
}


# ---------------------------------------------------------------------------
# 1. Directional Grounded Cast Shadows + Contact Ambient Occlusion
# ---------------------------------------------------------------------------

def render_contact_ao_and_cast_shadow_svg(
    cx: float = 640.0,
    gy: float = 590.0,
    width: int = 1280,
    height: int = 720,
    view: str = "3/4",
    preset: str = "golden_hour_rim",
    contact_type: str = "feet",
    light_azimuth_deg: Optional[float] = None,
    light_elevation_deg: Optional[float] = None,
    figure_height: float = 340.0,
    phase: float = 0.5,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render crisp dark-sepia contact AO under feet/hooves/wheels/pillars
    plus a perspective-grounded directional cast shadow.

    Parameters
    ----------
    cx, gy : float
        Ground contact anchor center (x, y) in SVG coordinates.
    view : str
        Camera angle ("front", "3/4", or "side") controlling stance footprint
        and cast shadow silhouette taper.
    preset : str
        One of LIGHTING_PRESETS (or "storm_sky_rim").
    contact_type : str
        "feet" (default), "hooves", "wheels", "pillar", or "prop".
    light_azimuth_deg : Optional[float]
        Horizontal angle of the light source; negative values project shadows
        to the left, positive values to the right. Defaults to preset angle.
    light_elevation_deg : Optional[float]
        Elevation of light source in degrees (10..80); lower angles stretch the
        cast shadow further across the ground plane.
    """
    _ = (_safe_dim(width, 1280.0), _safe_dim(height, 720.0))
    vw = _norm_view(view, "3/4")
    pr = _norm_preset(preset, "golden_hour_rim", allow_storm=True)
    spec = _PRESET_SPECS[pr]
    p = _safe_phase(phase)
    sc = _safe_float(scale, 1.0, lo=0.15, hi=4.0)
    cx_f = _safe_float(cx, 640.0)
    gy_f = _safe_float(gy, 590.0)
    fh = _safe_float(figure_height, 340.0, lo=40.0, hi=1400.0) * sc
    u = _make_uid(uid, "ao")

    az = _safe_float(
        spec["azimuth_deg"] if light_azimuth_deg is None else light_azimuth_deg,
        spec["azimuth_deg"],
        lo=-85.0,
        hi=85.0,
    )
    el = _safe_float(
        spec["elevation_deg"] if light_elevation_deg is None else light_elevation_deg,
        spec["elevation_deg"],
        lo=10.0,
        hi=80.0,
    )

    # Organic animation modulation: fire flicker dances faster & wider; sun/moon breathes gently
    if pr == "yajna_fire_flicker":
        flicker = (
            math.sin(p * math.tau * 2.0) * 0.55
            + math.sin(p * math.tau * 5.0 + 0.7) * 0.30
            + math.cos(p * math.tau * 3.0 + 1.4) * 0.15
        )
        az += flicker * 6.5
        el = max(11.0, min(65.0, el + flicker * 2.6))
        cast_op = min(0.72, spec["cast_opacity"] + flicker * 0.07)
    else:
        breathe = math.sin(p * math.tau)
        az += breathe * 1.4
        cast_op = spec["cast_opacity"] + breathe * 0.02

    # Compute cast shadow projection vector on floor plane
    el_rad = math.radians(el)
    az_rad = math.radians(az)
    # Shadow length inversely proportional to tan(elevation), clamped for clean framing
    raw_len = fh / max(0.32, math.tan(el_rad))
    shadow_len = max(fh * 0.35, min(fh * 1.55, raw_len * 0.62))
    # Horizontal projection: positive azimuth -> shadow falls to the right
    dx = math.sin(az_rad) * shadow_len
    # Perspective vertical shear on ground plane (slight forward/back depth slant)
    dy = math.cos(az_rad) * shadow_len * 0.16

    # Base footprint widths by view & contact_type
    ctype = str(contact_type or "feet").strip().lower()
    base_rx = (fh * 0.19) if vw == "front" else ((fh * 0.16) if vw == "3/4" else (fh * 0.13))
    base_ry = base_rx * 0.25

    ao_core_col = spec["ao_core"]
    ao_mid_col = spec["ao_mid"]
    cast_col = spec["cast_shadow"]
    ao_op = spec["ao_opacity"]

    # Build directional cast shadow polygon with soft humanoid/object taper
    end_x = cx_f + dx
    end_y = gy_f + dy
    # Perpendicular width on floor plane
    perp_base = base_rx * (0.92 if vw != "side" else 0.78)
    perp_mid = perp_base * 1.18
    perp_tip = perp_base * 0.58

    mid_x = cx_f + dx * 0.56
    mid_y = gy_f + dy * 0.56
    head_x = cx_f + dx * 0.92
    head_y = gy_f + dy * 0.92

    # Soft organic silhouette path for cast shadow
    shadow_path = (
        f"M {_fmt(cx_f - perp_base * 0.45)} {_fmt(gy_f - base_ry * 0.55)} "
        f"Q {_fmt(mid_x - perp_mid * 0.55)} {_fmt(mid_y - base_ry * 1.15)} "
        f"{_fmt(head_x - perp_tip * 0.45)} {_fmt(head_y - base_ry * 0.85)} "
        f"Q {_fmt(end_x + (10.0 if dx >= 0 else -10.0) * sc)} {_fmt(end_y)} "
        f"{_fmt(head_x + perp_tip * 0.45)} {_fmt(head_y + base_ry * 0.95)} "
        f"Q {_fmt(mid_x + perp_mid * 0.55)} {_fmt(mid_y + base_ry * 1.20)} "
        f"{_fmt(cx_f + perp_base * 0.55)} {_fmt(gy_f + base_ry * 0.70)} Z"
    )

    # Secondary softer penumbra halo around cast shadow
    penumbra_path = (
        f"M {_fmt(cx_f - perp_base * 0.65)} {_fmt(gy_f - base_ry * 0.80)} "
        f"Q {_fmt(mid_x - perp_mid * 0.82)} {_fmt(mid_y - base_ry * 1.55)} "
        f"{_fmt(head_x - perp_tip * 0.72)} {_fmt(head_y - base_ry * 1.25)} "
        f"Q {_fmt(end_x + (18.0 if dx >= 0 else -18.0) * sc)} {_fmt(end_y + 2.0 * sc)} "
        f"{_fmt(head_x + perp_tip * 0.72)} {_fmt(head_y + base_ry * 1.35)} "
        f"Q {_fmt(mid_x + perp_mid * 0.82)} {_fmt(mid_y + base_ry * 1.60)} "
        f"{_fmt(cx_f + perp_base * 0.75)} {_fmt(gy_f + base_ry * 0.95)} Z"
    )

    # Contact AO footprint lobes based on contact_type and camera view
    contact_lobes: List[str] = []
    if ctype == "wheels":
        # Two chariot wheel contact slits + axle shadow bridge
        w_sep = base_rx * (0.95 if vw != "side" else 0.42)
        for sign in (-1.0, 1.0):
            wx = cx_f + sign * w_sep
            contact_lobes.append(
                f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(gy_f + 1.5 * sc)}" '
                f'rx="{_fmt(base_rx * 0.42)}" ry="{_fmt(base_ry * 0.48)}" '
                f'fill="{ao_core_col}" opacity="{_fmt(ao_op * 0.92)}"/>'
            )
        contact_lobes.append(
            f'<ellipse cx="{_fmt(cx_f)}" cy="{_fmt(gy_f + 1.0 * sc)}" '
            f'rx="{_fmt(w_sep * 1.15)}" ry="{_fmt(base_ry * 0.68)}" '
            f'fill="url(#{u}_ao_rad)" opacity="{_fmt(ao_op * 0.72)}"/>'
        )
    elif ctype == "hooves":
        # 4 hoof contact AO points
        offsets = (
            [(-0.78, -0.18), (-0.28, 0.22), (0.30, -0.14), (0.82, 0.20)]
            if vw != "front"
            else [(-0.55, 0.05), (-0.18, 0.18), (0.20, 0.16), (0.56, 0.04)]
        )
        for ox, oy in offsets:
            contact_lobes.append(
                f'<ellipse cx="{_fmt(cx_f + ox * base_rx)}" cy="{_fmt(gy_f + oy * base_ry * 1.5)}" '
                f'rx="{_fmt(base_rx * 0.20)}" ry="{_fmt(base_ry * 0.38)}" '
                f'fill="{ao_core_col}" opacity="{_fmt(ao_op * 0.88)}"/>'
            )
    elif ctype == "pillar":
        # Architectural base crease AO
        contact_lobes.append(
            f'<rect x="{_fmt(cx_f - base_rx * 1.15)}" y="{_fmt(gy_f - base_ry * 0.45)}" '
            f'width="{_fmt(base_rx * 2.30)}" height="{_fmt(base_ry * 1.15)}" '
            f'rx="{_fmt(base_ry * 0.45)}" fill="url(#{u}_ao_rad)" opacity="{_fmt(ao_op * 0.92)}"/>'
        )
        contact_lobes.append(
            f'<line x1="{_fmt(cx_f - base_rx * 1.05)}" y1="{_fmt(gy_f + 0.5 * sc)}" '
            f'x2="{_fmt(cx_f + base_rx * 1.05)}" y2="{_fmt(gy_f + 0.5 * sc)}" '
            f'stroke="{ao_core_col}" stroke-width="{_fmt(4.2 * sc)}" stroke-linecap="round" '
            f'opacity="{_fmt(ao_op)}"/>'
        )
    else:
        # Humanoid feet: twin grounded contact pads adapted to front / 3/4 / side
        if vw == "front":
            foot_pts = [(-0.42, 0.05, 0.38), (0.42, 0.05, 0.38)]
        elif vw == "side":
            foot_pts = [(-0.22, -0.04, 0.48), (0.26, 0.12, 0.46)]
        else:
            foot_pts = [(-0.36, -0.04, 0.42), (0.34, 0.14, 0.44)]

        # Soft ambient grounding pool under stance
        contact_lobes.append(
            f'<ellipse cx="{_fmt(cx_f)}" cy="{_fmt(gy_f + 2.0 * sc)}" '
            f'rx="{_fmt(base_rx * 1.28)}" ry="{_fmt(base_ry * 1.25)}" '
            f'fill="url(#{u}_ao_rad)" opacity="{_fmt(ao_op * 0.78)}"/>'
        )
        # Crisp dark-sepia foot-sole contact creases
        for fx_m, fy_m, fr_m in foot_pts:
            fx = cx_f + fx_m * base_rx
            fy = gy_f + fy_m * base_ry * 2.0
            contact_lobes.append(
                f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy)}" '
                f'rx="{_fmt(base_rx * fr_m)}" ry="{_fmt(base_ry * 0.42)}" '
                f'fill="{ao_core_col}" opacity="{_fmt(ao_op * 0.90)}"/>'
            )
            contact_lobes.append(
                f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy + 0.6 * sc)}" '
                f'rx="{_fmt(base_rx * fr_m * 0.64)}" ry="{_fmt(base_ry * 0.22)}" '
                f'fill="{ao_core_col}" opacity="{_fmt(min(0.96, ao_op * 1.06))}"/>'
            )

    # Gradient direction along cast shadow
    gx1, gy1 = cx_f, gy_f
    gx2, gy2 = end_x, end_y

    return (
        f'<g id="{u}_group" data-layer="contact-ao-cast-shadow" data-preset="{pr}" data-view="{vw}">'
        f"<defs>"
        f'<linearGradient id="{u}_cast_grad" gradientUnits="userSpaceOnUse" '
        f'x1="{_fmt(gx1)}" y1="{_fmt(gy1)}" x2="{_fmt(gx2)}" y2="{_fmt(gy2)}">'
        f'<stop offset="0%" stop-color="{ao_core_col}" stop-opacity="0.82"/>'
        f'<stop offset="38%" stop-color="{cast_col}" stop-opacity="0.56"/>'
        f'<stop offset="82%" stop-color="{cast_col}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{cast_col}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_ao_rad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{ao_core_col}" stop-opacity="0.92"/>'
        f'<stop offset="48%" stop-color="{ao_mid_col}" stop-opacity="0.54"/>'
        f'<stop offset="85%" stop-color="{cast_col}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{cast_col}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f'<filter id="{u}_soft" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feGaussianBlur stdDeviation="{_fmt(5.5 * sc)}"/>'
        f"</filter>"
        f'<filter id="{u}_penumbra" x="-35%" y="-35%" width="170%" height="170%">'
        f'<feGaussianBlur stdDeviation="{_fmt(11.0 * sc)}"/>'
        f"</filter>"
        f"</defs>"
        # Outer penumbra
        f'<path d="{penumbra_path}" fill="url(#{u}_cast_grad)" '
        f'opacity="{_fmt(cast_op * 0.55)}" filter="url(#{u}_penumbra)"/>'
        # Primary directional cast shadow
        f'<path d="{shadow_path}" fill="url(#{u}_cast_grad)" '
        f'opacity="{_fmt(cast_op)}" filter="url(#{u}_soft)"/>'
        # Contact AO lobes right under feet/hooves/wheels
        f'{"".join(contact_lobes)}'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 2. Warm Rim-Light Halo & Edge Bloom (SVG)
# ---------------------------------------------------------------------------

def render_rim_light_halo_svg(
    cx: float = 640.0,
    gy: float = 590.0,
    width: int = 1280,
    height: int = 720,
    view: str = "3/4",
    preset: str = "golden_hour_rim",
    figure_height: float = 340.0,
    light_side: Optional[str] = None,
    intensity: float = 1.0,
    phase: float = 0.5,
    layer: str = "back",
    uid: Optional[str] = None,
) -> str:
    """Render warm directional rim-light halo and edge bloom separating the
    character cleanly from the background.

    Use `layer="back"` behind the character for atmospheric backlight / light-wrap
    halo, and `layer="front"` above the character for crisp directional rim
    crescents, shoulder/crown edge highlights, and illuminated motes/embers.
    """
    _ = (_safe_dim(width, 1280.0), _safe_dim(height, 720.0))
    vw = _norm_view(view, "3/4")
    pr = _norm_preset(preset, "golden_hour_rim", allow_storm=True)
    spec = _PRESET_SPECS[pr]
    p = _safe_phase(phase)
    inten = _safe_float(intensity, 1.0, lo=0.0, hi=2.5)
    cx_f = _safe_float(cx, 640.0)
    gy_f = _safe_float(gy, 590.0)
    fh = _safe_float(figure_height, 340.0, lo=60.0, hi=1400.0)
    side = str(light_side or spec["light_side"]).strip().lower()
    if side not in ("left", "right", "back", "below"):
        side = spec["light_side"]
    ly = str(layer or "back").strip().lower()
    u = _make_uid(uid, f"rim_{ly}")

    # Subtle animated pulse
    if pr == "yajna_fire_flicker":
        pulse = 0.88 + 0.18 * math.sin(p * math.tau * 2.0) + 0.08 * math.sin(p * math.tau * 5.0 + 0.6)
    elif pr == "storm_sky_rim":
        pulse = 0.82 + 0.25 * (max(0.0, math.sin(p * math.tau * 3.0)) ** 3)
    else:
        pulse = 0.94 + 0.06 * math.sin(p * math.tau)
    eff = min(1.5, inten * pulse)

    mid_y = gy_f - fh * 0.52
    head_y = gy_f - fh * 0.84
    body_rx = fh * (0.24 if vw == "front" else (0.21 if vw == "3/4" else 0.17))
    body_ry = fh * 0.48
    dir_sign = -1.0 if side == "left" else (1.0 if side == "right" else 0.0)

    rim_outer = spec["rim_outer"]
    rim_inner = spec["rim_inner"]
    rim_core = spec["rim_core"]

    parts: List[str] = [
        f'<g id="{u}_group" data-layer="rim-light-{ly}" data-preset="{pr}" data-view="{vw}">',
        "<defs>",
        f'<radialGradient id="{u}_halo" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="{rim_core}" stop-opacity="{_fmt(0.62 * eff)}"/>'
        f'<stop offset="38%" stop-color="{rim_inner}" stop-opacity="{_fmt(0.36 * eff)}"/>'
        f'<stop offset="72%" stop-color="{rim_outer}" stop-opacity="{_fmt(0.14 * eff)}"/>'
        f'<stop offset="100%" stop-color="{rim_outer}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        f'<linearGradient id="{u}_rim_edge" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{rim_core}" stop-opacity="{_fmt(0.88 * eff)}"/>'
        f'<stop offset="48%" stop-color="{rim_inner}" stop-opacity="{_fmt(0.68 * eff)}"/>'
        f'<stop offset="88%" stop-color="{rim_outer}" stop-opacity="{_fmt(0.32 * eff)}"/>'
        f'<stop offset="100%" stop-color="{rim_outer}" stop-opacity="0.0"/>'
        f"</linearGradient>",
        f'<filter id="{u}_bloom" x="-40%" y="-40%" width="180%" height="180%">'
        f'<feGaussianBlur stdDeviation="{_fmt(fh * 0.032)}"/>'
        f"</filter>",
        f'<filter id="{u}_crisp" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feGaussianBlur stdDeviation="{_fmt(fh * 0.0085)}"/>'
        f"</filter>",
        "</defs>",
    ]

    if ly in ("back", "all"):
        # Directional atmospheric backlight halo behind character silhouette
        halo_cx = cx_f + dir_sign * body_rx * 0.42
        halo_cy = mid_y + (fh * 0.14 if pr == "yajna_fire_flicker" else -fh * 0.06)
        parts.append(
            f'<ellipse cx="{_fmt(halo_cx)}" cy="{_fmt(halo_cy)}" '
            f'rx="{_fmt(body_rx * 2.15)}" ry="{_fmt(body_ry * 1.24)}" '
            f'fill="url(#{u}_halo)"/>'
        )
        # Tighter silhouette separation rim aura directly behind figure
        parts.append(
            f'<ellipse cx="{_fmt(cx_f + dir_sign * body_rx * 0.22)}" cy="{_fmt(mid_y)}" '
            f'rx="{_fmt(body_rx * 1.06)}" ry="{_fmt(body_ry * 0.96)}" '
            f'fill="none" stroke="{rim_inner}" stroke-width="{_fmt(fh * 0.038)}" '
            f'opacity="{_fmt(0.46 * eff)}" filter="url(#{u}_bloom)"/>'
        )
        # Crown/head warm backlight flare
        parts.append(
            f'<circle cx="{_fmt(cx_f + dir_sign * body_rx * 0.28)}" cy="{_fmt(head_y)}" '
            f'r="{_fmt(fh * 0.22)}" fill="url(#{u}_halo)" opacity="{_fmt(0.75 * eff)}"/>'
        )

    if ly in ("front", "all"):
        # Crisp directional rim-light crescents along the lit edge of the figure
        edge_x = cx_f + (dir_sign if dir_sign != 0 else 1.0) * body_rx * 0.72
        ctrl_x = cx_f + (dir_sign if dir_sign != 0 else 1.0) * body_rx * 1.02
        top_y = gy_f - fh * 0.94
        shldr_y = gy_f - fh * 0.68
        hip_y = gy_f - fh * 0.34
        ankle_y = gy_f - fh * 0.08

        # Primary rim crescent (soft bloom underlayer + crisp hot rim stroke)
        rim_path = (
            f"M {_fmt(cx_f + (dir_sign or 1.0) * body_rx * 0.18)} {_fmt(top_y)} "
            f"Q {_fmt(ctrl_x * 0.98 + cx_f * 0.02)} {_fmt(shldr_y)} "
            f"{_fmt(edge_x)} {_fmt(hip_y)} "
            f"Q {_fmt(edge_x * 0.92 + cx_f * 0.08)} {_fmt((hip_y + ankle_y) * 0.5)} "
            f"{_fmt(cx_f + (dir_sign or 1.0) * body_rx * 0.42)} {_fmt(ankle_y)}"
        )
        parts.append(
            f'<path d="{rim_path}" fill="none" stroke="url(#{u}_rim_edge)" '
            f'stroke-width="{_fmt(fh * 0.028)}" stroke-linecap="round" '
            f'opacity="{_fmt(0.55 * eff)}" filter="url(#{u}_bloom)"/>'
        )
        parts.append(
            f'<path d="{rim_path}" fill="none" stroke="url(#{u}_rim_edge)" '
            f'stroke-width="{_fmt(fh * 0.011)}" stroke-linecap="round" '
            f'opacity="{_fmt(0.84 * eff)}" filter="url(#{u}_crisp)"/>'
        )

        # Secondary opposite subtle sky-bounce fill rim (so shadow side still reads cleanly)
        opp_sign = -(dir_sign or 1.0)
        opp_x = cx_f + opp_sign * body_rx * 0.64
        opp_path = (
            f"M {_fmt(cx_f + opp_sign * body_rx * 0.20)} {_fmt(gy_f - fh * 0.88)} "
            f"Q {_fmt(opp_x)} {_fmt(gy_f - fh * 0.55)} "
            f"{_fmt(cx_f + opp_sign * body_rx * 0.42)} {_fmt(gy_f - fh * 0.22)}"
        )
        parts.append(
            f'<path d="{opp_path}" fill="none" stroke="{rim_outer}" '
            f'stroke-width="{_fmt(fh * 0.008)}" stroke-linecap="round" '
            f'opacity="{_fmt(0.26 * eff)}" filter="url(#{u}_crisp)"/>'
        )

        # Illuminated drifting dust motes / yajna embers catching the rim light
        mote_count = 14 if pr == "yajna_fire_flicker" else 10
        for idx in range(mote_count):
            t_seed = (idx + 0.5) / mote_count
            drift = (t_seed + p * (0.85 if pr == "yajna_fire_flicker" else 0.35)) % 1.0
            mx = cx_f + dir_sign * body_rx * (0.4 + 1.45 * math.sin(idx * 2.31 + p * 1.4)) + math.cos(idx * 1.7) * body_rx * 0.6
            my = gy_f - fh * (0.08 + drift * 0.96)
            mr = fh * (0.006 + 0.007 * ((idx * 37) % 10) / 10.0)
            mcol = rim_core if idx % 3 == 0 else rim_inner
            mop = (0.35 + 0.45 * math.sin(drift * math.pi)) * eff
            parts.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                f'fill="{mcol}" opacity="{_fmt(min(0.92, mop))}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. Komorebi Dappled Foliage & Temple-Lattice Light Shafts (SVG)
# ---------------------------------------------------------------------------

def render_komorebi_light_svg(
    width: int = 1280,
    height: int = 720,
    style: str = "forest_canopy",
    preset: str = "komorebi_forest",
    phase: float = 0.5,
    ground_y: float = 575.0,
    intensity: float = 1.0,
    layer: str = "all",
    uid: Optional[str] = None,
) -> str:
    """Render animated *komorebi* dappled sunlight/moonlight patches and
    volumetric light shafts through either a forest canopy (`"forest_canopy"`)
    or a carved sandstone temple jali lattice (`"temple_jali"`).

    Parameters
    ----------
    style : str
        "forest_canopy" (Panchavati/Vrindavan leaf gaps) or "temple_jali"
        (carved sandstone geometric lattice screen).
    layer : str
        "back" (slanted light shafts), "ground" (dappled floor patches),
        "front" (overhanging foliage/jali silhouette + foreground bokeh motes),
        or "all" (complete stack).
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    sc = min(w, h) / 720.0
    pr = _norm_preset(preset, "komorebi_forest", allow_storm=True)
    p = _safe_phase(phase)
    gy = _safe_float(ground_y, h * 0.80, lo=h * 0.40, hi=h * 0.96)
    inten = _safe_float(intensity, 1.0, lo=0.0, hi=2.5)
    st = str(style or "forest_canopy").strip().lower()
    if st not in ("forest_canopy", "temple_jali"):
        st = "forest_canopy"
    ly = str(layer or "all").strip().lower()
    u = _make_uid(uid, f"kom_{ly}")

    is_moon = (pr == "moonlit_temple_ao")
    shaft_core = CINEMA_PALETTE["moon_silver"] if is_moon else CINEMA_PALETTE["sun_cream"]
    shaft_edge = CINEMA_PALETTE["moon_mist"] if is_moon else CINEMA_PALETTE["rim_honey"]
    patch_core = CINEMA_PALETTE["warm_ivory"] if is_moon else CINEMA_PALETTE["sun_cream"]
    patch_rim = CINEMA_PALETTE["moon_silver"] if is_moon else CINEMA_PALETTE["rim_gold"]

    sway = math.sin(p * math.tau)
    sway2 = math.cos(p * math.tau + 0.9)

    parts: List[str] = [
        f'<g id="{u}_group" data-layer="komorebi-{ly}" data-style="{st}" data-preset="{pr}">',
        "<defs>",
        f'<linearGradient id="{u}_shaft" x1="78%" y1="0%" x2="22%" y2="100%">'
        f'<stop offset="0%" stop-color="{shaft_core}" stop-opacity="{_fmt(0.46 * inten)}"/>'
        f'<stop offset="55%" stop-color="{shaft_edge}" stop-opacity="{_fmt(0.22 * inten)}"/>'
        f'<stop offset="100%" stop-color="{shaft_edge}" stop-opacity="0.0"/>'
        f"</linearGradient>",
        f'<radialGradient id="{u}_patch" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{patch_core}" stop-opacity="{_fmt(0.72 * inten)}"/>'
        f'<stop offset="62%" stop-color="{patch_rim}" stop-opacity="{_fmt(0.32 * inten)}"/>'
        f'<stop offset="100%" stop-color="{patch_rim}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        f'<filter id="{u}_blur_shaft" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feGaussianBlur stdDeviation="{_fmt(8.0 * sc)}"/>'
        f"</filter>",
        f'<filter id="{u}_blur_patch" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="{_fmt(4.5 * sc)}"/>'
        f"</filter>",
        "</defs>",
    ]

    # --- Layer 1: Volumetric light shafts ---
    if ly in ("back", "all"):
        shaft_specs = (
            [
                (0.72, 0.08, 0.30, 0.16, 0.85),
                (0.84, 0.10, 0.44, 0.18, 0.95),
                (0.96, 0.09, 0.58, 0.16, 0.80),
                (0.58, 0.07, 0.18, 0.14, 0.65),
            ]
            if st == "forest_canopy"
            else [
                (0.78, 0.045, 0.34, 0.085, 0.92),
                (0.85, 0.045, 0.43, 0.085, 0.98),
                (0.92, 0.045, 0.52, 0.085, 0.88),
                (0.99, 0.045, 0.61, 0.085, 0.72),
            ]
        )
        for idx, (top_x_f, top_w_f, bot_x_f, bot_w_f, op_m) in enumerate(shaft_specs):
            drift_x = sway * (10.0 + idx * 3.0) * sc if st == "forest_canopy" else sway * 2.5 * sc
            x1 = w * top_x_f + drift_x * 0.4
            x2 = x1 + w * top_w_f
            bx1 = w * bot_x_f + drift_x
            bx2 = bx1 + w * bot_w_f
            by = min(h, gy + 115.0 * sc)
            poly = (
                f"{_fmt(x1)},0 {_fmt(x2)},0 "
                f"{_fmt(bx2)},{_fmt(by)} {_fmt(bx1)},{_fmt(by)}"
            )
            parts.append(
                f'<polygon points="{poly}" fill="url(#{u}_shaft)" '
                f'opacity="{_fmt(min(0.90, op_m * inten))}" filter="url(#{u}_blur_shaft)"/>'
            )

    # --- Layer 2: Dappled ground light patches ---
    if ly in ("ground", "all"):
        if st == "forest_canopy":
            # Organic leaf-gap dappled light pools across the forest path
            patches = [
                (0.18, 0.04, 62, 16, -6),
                (0.29, 0.10, 78, 19, -4),
                (0.39, 0.03, 52, 14, 5),
                (0.47, 0.12, 86, 21, -3),
                (0.56, 0.05, 68, 17, 4),
                (0.65, 0.11, 74, 18, -5),
                (0.75, 0.06, 58, 15, 3),
                (0.84, 0.13, 66, 16, -4),
                (0.34, 0.16, 48, 12, 2),
                (0.60, 0.16, 56, 13, -2),
            ]
            for idx, (xf, yf_off, rx, ry, rot) in enumerate(patches):
                px = w * xf + math.sin(p * math.tau + idx * 0.85) * 14.0 * sc
                py = gy + h * yf_off + math.cos(p * math.tau + idx * 1.1) * 3.0 * sc
                rrx = rx * sc * (0.92 + 0.12 * math.sin(p * math.tau + idx))
                rry = ry * sc
                parts.append(
                    f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" '
                    f'rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                    f'transform="rotate({_fmt(rot)},{_fmt(px)},{_fmt(py)})" '
                    f'fill="url(#{u}_patch)" filter="url(#{u}_blur_patch)"/>'
                )
        else:
            # Carved temple jali geometric diamond/lotus light lattice projected onto stone floor
            cols, rows = 5, 3
            for r in range(rows):
                for c in range(cols):
                    # Perspective skew across floor
                    t_r = r / max(1, rows - 1)
                    base_x = w * (0.28 + c * 0.115 - t_r * 0.065) + sway * 3.0 * sc
                    base_y = gy + (18.0 + r * 36.0) * sc
                    dw = (34.0 + r * 5.0) * sc
                    dh = (12.0 + r * 2.5) * sc
                    # Perspective-sheared jali diamond
                    pts = (
                        f"{_fmt(base_x)},{_fmt(base_y - dh)} "
                        f"{_fmt(base_x + dw)},{_fmt(base_y)} "
                        f"{_fmt(base_x - dw * 0.18)},{_fmt(base_y + dh)} "
                        f"{_fmt(base_x - dw * 1.08)},{_fmt(base_y)}"
                    )
                    op = (0.58 - r * 0.10) * inten
                    parts.append(
                        f'<polygon points="{pts}" fill="url(#{u}_patch)" '
                        f'opacity="{_fmt(max(0.18, min(0.85, op)))}" filter="url(#{u}_blur_patch)"/>'
                    )

    # --- Layer 3: Foreground canopy / jali frame & floating motes ---
    if ly in ("front", "all"):
        if st == "forest_canopy":
            # Overhanging warm-sage canopy boughs along top corners
            boughs = [
                (0.06, 0.04, 155, 72, CINEMA_PALETTE["leaf_dark"]),
                (0.22, 0.02, 130, 58, CINEMA_PALETTE["leaf_mid"]),
                (0.82, 0.03, 165, 76, CINEMA_PALETTE["leaf_mid"]),
                (0.95, 0.06, 150, 74, CINEMA_PALETTE["leaf_dark"]),
                (0.64, 0.01, 110, 48, CINEMA_PALETTE["leaf_warm"]),
            ]
            for idx, (bx_f, by_f, rx, ry, col) in enumerate(boughs):
                bx = w * bx_f + (sway if idx % 2 == 0 else sway2) * 8.0 * sc
                by = h * by_f + math.sin(p * math.tau + idx) * 3.0 * sc
                parts.append(
                    f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" '
                    f'rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
                    f'fill="{col}" opacity="0.82"/>'
                )
            # Soft warm sunlit dapples grazing foreground air
            for idx in range(7):
                dx = w * (0.24 + idx * 0.10) + math.sin(p * math.tau + idx * 1.3) * 18.0 * sc
                dy = h * (0.24 + (idx % 3) * 0.16) + math.cos(p * math.tau + idx) * 10.0 * sc
                dr = (16.0 + (idx % 3) * 8.0) * sc
                parts.append(
                    f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(dr)}" '
                    f'fill="url(#{u}_patch)" opacity="{_fmt(0.42 * inten)}"/>'
                )
        else:
            # Carved sandstone jali lattice edge silhouette on the right side
            jali_x = w * 0.87
            jali_w = w * 0.14
            jali_col = CINEMA_PALETTE["sandstone_night_dark"] if is_moon else CINEMA_PALETTE["sandstone_dark"]
            jali_rim = CINEMA_PALETTE["sandstone_night"] if is_moon else CINEMA_PALETTE["sandstone_mid"]
            parts.append(
                f'<rect x="{_fmt(jali_x)}" y="0" width="{_fmt(jali_w)}" height="{_fmt(h)}" '
                f'fill="{jali_col}" opacity="0.88"/>'
            )
            # Carved jali window openings catching moonlight/sunlight
            for row in range(6):
                for col_i in range(2):
                    ox = jali_x + (24.0 + col_i * 58.0) * sc
                    oy = (52.0 + row * 94.0) * sc
                    pts = (
                        f"{_fmt(ox)},{_fmt(oy - 28.0 * sc)} "
                        f"{_fmt(ox + 22.0 * sc)},{_fmt(oy)} "
                        f"{_fmt(ox)},{_fmt(oy + 28.0 * sc)} "
                        f"{_fmt(ox - 22.0 * sc)},{_fmt(oy)}"
                    )
                    parts.append(
                        f'<polygon points="{pts}" fill="{shaft_core}" '
                        f'stroke="{jali_rim}" stroke-width="{_fmt(2.4 * sc)}" '
                        f'opacity="{_fmt(0.72 * inten)}"/>'
                    )

        # Floating sunlit/moonlit pollen & incense motes
        for idx in range(12):
            mx = w * (0.15 + ((idx * 0.068 + p * 0.12) % 0.72))
            my = h * (0.18 + ((idx * 0.19 + math.sin(p * math.tau + idx) * 0.04) % 0.62))
            mr = (2.2 + (idx % 3) * 1.4) * sc
            parts.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                f'fill="{patch_core}" opacity="{_fmt(0.55 * inten)}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4. Post-Render PIL *Satsuei* Cinema Lighting Pass
# ---------------------------------------------------------------------------

def apply_cinema_lighting_pil(
    img: Image.Image,
    preset: str = "golden_hour_rim",
    phase: float = 0.5,
    key_pos: Optional[Tuple[float, float]] = None,
    rim_strength: float = 0.68,
    ao_strength: float = 0.52,
    vignette_strength: float = 0.30,
    warm_bloom: float = 0.45,
    grain_strength: float = 0.022,
) -> Image.Image:
    """Apply post-render anime *satsuei* cinema lighting to a PIL Image:
      1. Directional key-light radial gradient wash.
      2. Directional gradient-edge rim-light bloom (edges facing key light catch
         warm gold/saffron/crimson/warm-silver halation).
      3. Warm highlight bloom (soft-thresholded screen halation).
      4. Floor-contact depth & warm-umber cinematic vignette.
      5. Subtle warm crayon paper grain with strict gamut safety (no pure dark
         zero-clip or harsh white clipping).
    """
    if not isinstance(img, Image.Image):
        raise TypeError("apply_cinema_lighting_pil expects a PIL.Image.Image")

    orig_mode = img.mode
    has_alpha = (orig_mode == "RGBA")
    alpha_band = img.getchannel("A") if has_alpha else None
    rgb_img = img.convert("RGB")
    w, h = rgb_img.size

    pr = _norm_preset(preset, "golden_hour_rim", allow_storm=True)
    spec = _PRESET_SPECS[pr]
    p = _safe_phase(phase)
    r_str = _safe_float(rim_strength, 0.68, lo=0.0, hi=2.0)
    a_str = _safe_float(ao_strength, 0.52, lo=0.0, hi=1.5)
    v_str = _safe_float(vignette_strength, 0.30, lo=0.0, hi=1.0)
    b_str = _safe_float(warm_bloom, 0.45, lo=0.0, hi=1.5)
    g_str = _safe_float(grain_strength, 0.022, lo=0.0, hi=0.12)

    if key_pos is not None and len(key_pos) == 2:
        kx = _safe_float(key_pos[0], spec["key_pos"][0], lo=0.0, hi=1.0)
        ky = _safe_float(key_pos[1], spec["key_pos"][1], lo=0.0, hi=1.0)
    else:
        kx, ky = spec["key_pos"]

    # Phase animation modulation
    if pr == "yajna_fire_flicker":
        flicker = 1.0 + 0.18 * math.sin(p * math.tau * 2.0) + 0.08 * math.cos(p * math.tau * 5.0)
    else:
        flicker = 1.0 + 0.04 * math.sin(p * math.tau)

    arr = np.asarray(rgb_img, dtype=np.float32) / 255.0

    # Coordinate grids in [0, 1]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = xx / max(1.0, float(w - 1))
    yn = yy / max(1.0, float(h - 1))

    # 1. Directional Key-Light Gradient Wash
    aspect = float(w) / max(1.0, float(h))
    dist_k = np.sqrt(((xn - kx) * aspect) ** 2 + (yn - ky) ** 2)
    key_falloff = np.exp(-(dist_k ** 2) / (0.68 if pr != "yajna_fire_flicker" else 0.42))
    key_rgb = np.array(_hex_to_rgb_tuple(spec["key_tint"]), dtype=np.float32)
    key_weight = (0.24 if pr != "moonlit_temple_ao" else 0.18) * flicker
    # Screen-like warm key lift
    key_layer = key_falloff[..., None] * key_rgb[None, None, :] * key_weight
    arr = 1.0 - (1.0 - arr) * (1.0 - np.clip(key_layer, 0.0, 0.65))

    # 2. Directional Edge Rim-Light Bloom (Sobel-like luminance gradients)
    if r_str > 0.001:
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        gx = np.zeros_like(lum)
        gy_e = np.zeros_like(lum)
        gx[:, 1:-1] = (lum[:, 2:] - lum[:, :-2]) * 0.5
        gy_e[1:-1, :] = (lum[2:, :] - lum[:-2, :]) * 0.5

        # Vector pointing toward key light source
        vx = kx - xn
        vy = ky - yn
        vnorm = np.sqrt(vx * vx + vy * vy) + 1e-5
        vx /= vnorm
        vy /= vnorm

        # Edges facing the key light get directional rim highlight
        dir_edge = np.clip(gx * vx + gy_e * vy, 0.0, 1.0)
        edge_mag = np.sqrt(gx * gx + gy_e * gy_e)
        rim_mask = np.clip(dir_edge * 3.8 + edge_mag * 0.65, 0.0, 1.0)
        # Focus rim strongest near subject region & toward key light
        rim_mask = rim_mask * (0.45 + 0.55 * key_falloff)

        # Blur rim mask via PIL GaussianBlur for authentic anime *satsuei* halation
        rim_u8 = np.clip(rim_mask * 255.0, 0, 255).astype(np.uint8)
        rim_pil = Image.fromarray(rim_u8, mode="L")
        rim_soft = np.asarray(rim_pil.filter(ImageFilter.GaussianBlur(radius=max(2.0, min(w, h) * 0.008))), dtype=np.float32) / 255.0
        rim_crisp = np.asarray(rim_pil.filter(ImageFilter.GaussianBlur(radius=max(1.0, min(w, h) * 0.0022))), dtype=np.float32) / 255.0

        rim_rgb = np.array(_hex_to_rgb_tuple(spec["rim_inner"]), dtype=np.float32)
        rim_core_rgb = np.array(_hex_to_rgb_tuple(spec["rim_core"]), dtype=np.float32)
        rim_add = (
            rim_soft[..., None] * rim_rgb[None, None, :] * (0.42 * r_str * flicker)
            + rim_crisp[..., None] * rim_core_rgb[None, None, :] * (0.34 * r_str * flicker)
        )
        arr = 1.0 - (1.0 - arr) * (1.0 - np.clip(rim_add, 0.0, 0.72))

    # 3. Warm Highlight Halation Bloom
    if b_str > 0.001:
        lum2 = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        hi_mask = np.clip((lum2 - 0.64) / 0.36, 0.0, 1.0)
        hi_rgb = np.clip(arr * hi_mask[..., None] * 255.0, 0, 255).astype(np.uint8)
        bloom_img = Image.fromarray(hi_rgb, mode="RGB").filter(
            ImageFilter.GaussianBlur(radius=max(4.0, min(w, h) * 0.018))
        )
        bloom_arr = np.asarray(bloom_img, dtype=np.float32) / 255.0
        warm_tint = np.array(_hex_to_rgb_tuple(spec["rim_inner"]), dtype=np.float32)
        bloom_tinted = bloom_arr * (0.55 + 0.45 * warm_tint[None, None, :]) * (0.40 * b_str * flicker)
        arr = 1.0 - (1.0 - arr) * (1.0 - np.clip(bloom_tinted, 0.0, 0.55))

    # 4. Subtle Ground-Contact Depth & Warm Cinematic Vignette
    if a_str > 0.001 or v_str > 0.001:
        vig_rgb = np.array(_hex_to_rgb_tuple(spec["vignette_tint"]), dtype=np.float32)
        # Radial corner vignette
        rad = np.sqrt(((xn - 0.5) * 1.15) ** 2 + ((yn - 0.48) * 1.15) ** 2)
        vig_mask = np.clip((rad - 0.42) / 0.58, 0.0, 1.0) ** 1.6 * v_str
        # Slight ground-bottom grounding richness
        ground_band = np.clip((yn - 0.76) / 0.24, 0.0, 1.0) * (0.14 * a_str)
        darken_t = np.clip(vig_mask + ground_band, 0.0, 0.52)[..., None]
        # Multiply-blend toward warm vignette ink (never pure zero black)
        arr = arr * (1.0 - darken_t) + (arr * vig_rgb[None, None, :]) * darken_t

    # 5. Subtle Warm Crayon Paper Grain (deterministic)
    if g_str > 0.0005:
        rng = np.random.default_rng(seed=int(round(p * 10000.0)) + w * 13 + h * 7)
        noise = rng.normal(loc=0.0, scale=g_str, size=(h, w, 1)).astype(np.float32)
        arr = arr + noise

    # Clamp strictly inside warm crayon gamut (avoid pure zero black & harsh pure white)
    arr = np.clip(arr, 0.06, 0.965)
    out = Image.fromarray((arr * 255.0).round().astype(np.uint8), mode="RGB")
    if has_alpha and alpha_band is not None:
        out.putalpha(alpha_band)
    return out


# ---------------------------------------------------------------------------
# Internal Canon Character Resolver & Rich Environmental Staging
# ---------------------------------------------------------------------------

def _render_canon_figure_svg(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    cx_frac: float,
    gy_frac: float,
    fig_scale_base: float,
    em: str,
    uid: str,
) -> str:
    """Resolve and render a kit canon character cleanly across front / 3/4 / side."""
    if not canon or str(canon).strip().lower() in ("none", "off", "empty"):
        return ""
    name = str(canon).strip().lower()
    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_gods", "myth_devi", "myth_cast", "myth_indra", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, name, None)
            if callable(fn):
                builder = fn
                break
        except Exception:
            continue
    if builder is None:
        return ""

    sc = h / 720.0
    cx = w * cx_frac
    gy = h * gy_frac
    fig_scale = fig_scale_base * sc

    try:
        fig = builder(uid=f"{uid}_fig", em=em, view=view, facing=1)
        if hasattr(fig, "place") and hasattr(fig, "svg"):
            return fig.place(cx, gy, fig_scale).svg()
    except Exception:
        try:
            fig = builder(uid=f"{uid}_fig", view=view)
            if hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig.place(cx, gy, fig_scale).svg()
        except Exception:
            return ""
    return ""


def _render_backdrop_scene(
    preset: str,
    w: float,
    h: float,
    gy: float,
    p: float,
    u: str,
    flat_unlit: bool = False,
) -> Tuple[str, str]:
    """Return `(back_env_svg, fore_prop_svg)` tailored to each lighting preset."""
    sc = min(w, h) / 720.0
    sway = math.sin(p * math.tau)
    back: List[str] = []
    fore: List[str] = []

    if preset == "golden_hour_rim":
        sky_top = CINEMA_PALETTE["golden_sky_top"] if not flat_unlit else CINEMA_PALETTE["parchment_aged"]
        sky_mid = CINEMA_PALETTE["golden_sky_mid"] if not flat_unlit else CINEMA_PALETTE["parchment_bg"]
        sky_low = CINEMA_PALETTE["golden_sky_low"] if not flat_unlit else CINEMA_PALETTE["warm_ivory"]
        g_top = CINEMA_PALETTE["golden_ground"]
        g_bot = CINEMA_PALETTE["golden_ground_dark"]

        back.append(
            f"<defs>"
            f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{sky_top}"/>'
            f'<stop offset="56%" stop-color="{sky_mid}"/>'
            f'<stop offset="100%" stop-color="{sky_low}"/>'
            f"</linearGradient>"
            f'<linearGradient id="{u}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{g_top}"/>'
            f'<stop offset="100%" stop-color="{g_bot}"/>'
            f"</linearGradient>"
            f'<radialGradient id="{u}_sun" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["warm_ivory"]}" stop-opacity="0.95"/>'
            f'<stop offset="42%" stop-color="{CINEMA_PALETTE["rim_honey"]}" stop-opacity="0.68"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["rim_saffron"]}" stop-opacity="0.0"/>'
            f"</radialGradient>"
            f"</defs>"
            f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_sky)"/>'
        )
        # Low golden sunset disc on right horizon
        sun_x, sun_y = w * 0.78, h * 0.28
        if not flat_unlit:
            back.append(
                f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(190.0 * sc)}" fill="url(#{u}_sun)"/>'
            )
        back.append(
            f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(48.0 * sc)}" '
            f'fill="{CINEMA_PALETTE["sun_cream"]}" opacity="0.92"/>'
        )
        # Distant Panchavati mountain ridges & temple shikharas
        back.append(
            f'<path d="M 0 {_fmt(gy - 55 * sc)} Q {_fmt(w * 0.22)} {_fmt(gy - 165 * sc)} '
            f'{_fmt(w * 0.48)} {_fmt(gy - 85 * sc)} T {_fmt(w)} {_fmt(gy - 115 * sc)} '
            f'L {_fmt(w)} {_fmt(gy)} L 0 {_fmt(gy)} Z" '
            f'fill="{CINEMA_PALETTE["sandstone_mid"]}" opacity="0.58"/>'
        )
        # Sandstone terrace ground
        back.append(
            f'<rect x="0" y="{_fmt(gy - 28 * sc)}" width="{_fmt(w)}" height="{_fmt(h - gy + 28 * sc)}" '
            f'fill="url(#{u}_gnd)"/>'
            f'<line x1="0" y1="{_fmt(gy - 28 * sc)}" x2="{_fmt(w)}" y2="{_fmt(gy - 28 * sc)}" '
            f'stroke="{CINEMA_PALETTE["sandstone_dark"]}" stroke-width="{_fmt(3.0 * sc)}"/>'
        )
        # Left carved sandstone terrace pillar for spatial depth
        px = w * 0.11
        back.append(
            f'<rect x="{_fmt(px)}" y="{_fmt(h * 0.08)}" width="{_fmt(66 * sc)}" height="{_fmt(gy - h * 0.08 + 14 * sc)}" '
            f'fill="{CINEMA_PALETTE["sandstone_mid"]}" stroke="{CINEMA_PALETTE["sepia_ink"]}" stroke-width="{_fmt(2.4 * sc)}"/>'
            f'<rect x="{_fmt(px - 10 * sc)}" y="{_fmt(gy - 12 * sc)}" width="{_fmt(86 * sc)}" height="{_fmt(26 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{CINEMA_PALETTE["sandstone_dark"]}" stroke="{CINEMA_PALETTE["sepia_ink"]}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )

    elif preset == "yajna_fire_flicker":
        sky_top = CINEMA_PALETTE["yajna_sky_top"] if not flat_unlit else CINEMA_PALETTE["sandstone_night"]
        sky_mid = CINEMA_PALETTE["yajna_sky_mid"] if not flat_unlit else CINEMA_PALETTE["yajna_ground"]
        sky_low = CINEMA_PALETTE["yajna_sky_low"] if not flat_unlit else CINEMA_PALETTE["sandstone_mid"]
        back.append(
            f"<defs>"
            f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{sky_top}"/>'
            f'<stop offset="58%" stop-color="{sky_mid}"/>'
            f'<stop offset="100%" stop-color="{sky_low}"/>'
            f"</linearGradient>"
            f'<linearGradient id="{u}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["yajna_ground"]}"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["yajna_ground_dark"]}"/>'
            f"</linearGradient>"
            f'<radialGradient id="{u}_fire_glow" cx="50%" cy="55%" r="50%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["flame_core"]}" stop-opacity="0.88"/>'
            f'<stop offset="45%" stop-color="{CINEMA_PALETTE["rim_saffron"]}" stop-opacity="0.46"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["rim_crimson"]}" stop-opacity="0.0"/>'
            f"</radialGradient>"
            f"</defs>"
            f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_sky)"/>'
            f'<rect x="0" y="{_fmt(gy - 34 * sc)}" width="{_fmt(w)}" height="{_fmt(h - gy + 34 * sc)}" fill="url(#{u}_gnd)"/>'
        )
        # Ashram courtyard wall arches in background
        for i in range(4):
            ax = w * (0.08 + i * 0.24)
            back.append(
                f'<path d="M {_fmt(ax)} {_fmt(gy - 34 * sc)} L {_fmt(ax)} {_fmt(gy - 190 * sc)} '
                f'Q {_fmt(ax + 78 * sc)} {_fmt(gy - 250 * sc)} {_fmt(ax + 156 * sc)} {_fmt(gy - 190 * sc)} '
                f'L {_fmt(ax + 156 * sc)} {_fmt(gy - 34 * sc)} Z" '
                f'fill="{CINEMA_PALETTE["yajna_ground_dark"]}" opacity="0.48"/>'
            )

        # Sacred Yajna Kund fire altar on right-foreground
        fx = w * 0.77
        fy = gy + 12 * sc
        flick = math.sin(p * math.tau * 2.0) * 14.0 * sc + math.cos(p * math.tau * 5.0) * 6.0 * sc
        if not flat_unlit:
            fore.append(
                f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy - 54 * sc)}" '
                f'r="{_fmt(175 * sc + flick * 0.8)}" fill="url(#{u}_fire_glow)"/>'
            )
        # Stepped terracotta-sandstone yajna altar
        fore.append(
            f'<rect x="{_fmt(fx - 76 * sc)}" y="{_fmt(fy - 18 * sc)}" width="{_fmt(152 * sc)}" height="{_fmt(34 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{CINEMA_PALETTE["terracotta"]}" stroke="{CINEMA_PALETTE["sepia_ink"]}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<rect x="{_fmt(fx - 60 * sc)}" y="{_fmt(fy - 36 * sc)}" width="{_fmt(120 * sc)}" height="{_fmt(20 * sc)}" '
            f'rx="{_fmt(3 * sc)}" fill="{CINEMA_PALETTE["sandstone_mid"]}" stroke="{CINEMA_PALETTE["sepia_ink"]}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
        # Animated layered flames
        fore.append(
            f'<path d="M {_fmt(fx - 44 * sc)} {_fmt(fy - 36 * sc)} '
            f'Q {_fmt(fx - 52 * sc + flick * 0.4)} {_fmt(fy - 98 * sc)} {_fmt(fx + flick * 0.6)} {_fmt(fy - 148 * sc - abs(flick) * 0.4)} '
            f'Q {_fmt(fx + 52 * sc + flick * 0.3)} {_fmt(fy - 96 * sc)} {_fmt(fx + 44 * sc)} {_fmt(fy - 36 * sc)} Z" '
            f'fill="{CINEMA_PALETTE["flame_edge"]}" opacity="0.92"/>'
            f'<path d="M {_fmt(fx - 30 * sc)} {_fmt(fy - 36 * sc)} '
            f'Q {_fmt(fx - 32 * sc - flick * 0.3)} {_fmt(fy - 86 * sc)} {_fmt(fx - flick * 0.35)} {_fmt(fy - 122 * sc)} '
            f'Q {_fmt(fx + 32 * sc + flick * 0.2)} {_fmt(fy - 84 * sc)} {_fmt(fx + 30 * sc)} {_fmt(fy - 36 * sc)} Z" '
            f'fill="{CINEMA_PALETTE["flame_mid"]}" opacity="0.95"/>'
            f'<path d="M {_fmt(fx - 16 * sc)} {_fmt(fy - 36 * sc)} '
            f'Q {_fmt(fx - 14 * sc)} {_fmt(fy - 70 * sc)} {_fmt(fx + flick * 0.2)} {_fmt(fy - 92 * sc)} '
            f'Q {_fmt(fx + 14 * sc)} {_fmt(fy - 68 * sc)} {_fmt(fx + 16 * sc)} {_fmt(fy - 36 * sc)} Z" '
            f'fill="{CINEMA_PALETTE["flame_core"]}" opacity="0.96"/>'
        )

    elif preset == "komorebi_forest":
        back.append(
            f"<defs>"
            f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["forest_sky_top"]}"/>'
            f'<stop offset="55%" stop-color="{CINEMA_PALETTE["forest_sky_mid"]}"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["forest_sky_low"]}"/>'
            f"</linearGradient>"
            f'<linearGradient id="{u}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["forest_ground"]}"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["forest_ground_dark"]}"/>'
            f"</linearGradient>"
            f"</defs>"
            f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_sky)"/>'
        )
        # Warm banyan/sal tree trunks in midground
        trunks = [(0.12, 42, 0.78), (0.28, 28, 0.56), (0.76, 36, 0.68), (0.91, 48, 0.84)]
        for tx_f, tw, op in trunks:
            tx = w * tx_f
            back.append(
                f'<rect x="{_fmt(tx)}" y="0" width="{_fmt(tw * sc)}" height="{_fmt(gy + 12 * sc)}" '
                f'fill="{CINEMA_PALETTE["sandstone_dark"]}" opacity="{_fmt(op)}"/>'
            )
        # Sunlit forest foliage silhouettes in background
        for idx, (fx_f, fy_f, rx, ry) in enumerate([(0.16, 0.34, 140, 88), (0.84, 0.30, 155, 92), (0.50, 0.22, 180, 74)]):
            back.append(
                f'<ellipse cx="{_fmt(w * fx_f + sway * 4 * sc)}" cy="{_fmt(h * fy_f)}" '
                f'rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
                f'fill="{CINEMA_PALETTE["leaf_mid"]}" opacity="0.46"/>'
            )
        # Forest path ground
        back.append(
            f'<rect x="0" y="{_fmt(gy - 30 * sc)}" width="{_fmt(w)}" height="{_fmt(h - gy + 30 * sc)}" fill="url(#{u}_gnd)"/>'
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(gy + 34 * sc)}" rx="{_fmt(w * 0.38)}" ry="{_fmt(54 * sc)}" '
            f'fill="{CINEMA_PALETTE["parchment_aged"]}" opacity="0.34"/>'
        )

    else:  # moonlit_temple_ao
        back.append(
            f"<defs>"
            f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["moon_sky_top"]}"/>'
            f'<stop offset="56%" stop-color="{CINEMA_PALETTE["moon_sky_mid"]}"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["moon_sky_low"]}"/>'
            f"</linearGradient>"
            f'<linearGradient id="{u}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["moon_ground"]}"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["moon_ground_dark"]}"/>'
            f"</linearGradient>"
            f'<radialGradient id="{u}_moon_glow" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{CINEMA_PALETTE["warm_ivory"]}" stop-opacity="0.88"/>'
            f'<stop offset="45%" stop-color="{CINEMA_PALETTE["moon_silver"]}" stop-opacity="0.38"/>'
            f'<stop offset="100%" stop-color="{CINEMA_PALETTE["moon_mist"]}" stop-opacity="0.0"/>'
            f"</radialGradient>"
            f"</defs>"
            f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_sky)"/>'
        )
        # Warm-ivory full moon on upper right
        mx, my = w * 0.77, h * 0.20
        if not flat_unlit:
            back.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(145 * sc)}" fill="url(#{u}_moon_glow)"/>'
            )
        back.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(38 * sc)}" '
            f'fill="{CINEMA_PALETTE["warm_ivory"]}" opacity="0.94"/>'
        )
        # Nighttime sandstone temple verandah floor & carved pillar
        back.append(
            f'<rect x="0" y="{_fmt(gy - 32 * sc)}" width="{_fmt(w)}" height="{_fmt(h - gy + 32 * sc)}" fill="url(#{u}_gnd)"/>'
            f'<line x1="0" y1="{_fmt(gy - 32 * sc)}" x2="{_fmt(w)}" y2="{_fmt(gy - 32 * sc)}" '
            f'stroke="{CINEMA_PALETTE["sandstone_night_dark"]}" stroke-width="{_fmt(3.0 * sc)}"/>'
        )
        # Carved temple pillar on left with perspective floor joint lines
        px = w * 0.12
        back.append(
            f'<rect x="{_fmt(px)}" y="{_fmt(h * 0.04)}" width="{_fmt(72 * sc)}" height="{_fmt(gy - h * 0.04 + 10 * sc)}" '
            f'fill="{CINEMA_PALETTE["sandstone_night"]}" stroke="{CINEMA_PALETTE["cast_indigo"]}" stroke-width="{_fmt(2.6 * sc)}"/>'
            f'<rect x="{_fmt(px - 10 * sc)}" y="{_fmt(gy - 14 * sc)}" width="{_fmt(92 * sc)}" height="{_fmt(26 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{CINEMA_PALETTE["sandstone_night_dark"]}" stroke="{CINEMA_PALETTE["cast_indigo"]}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
        # Subtle stone slab perspective lines
        for i in range(1, 6):
            sx = w * (0.16 * i)
            back.append(
                f'<line x1="{_fmt(sx)}" y1="{_fmt(gy - 32 * sc)}" '
                f'x2="{_fmt(sx + (sx - w * 0.5) * 0.28)}" y2="{_fmt(h)}" '
                f'stroke="{CINEMA_PALETTE["sandstone_night_dark"]}" stroke-width="{_fmt(1.6 * sc)}" opacity="0.45"/>'
            )

    return "".join(back), "".join(fore)


# ---------------------------------------------------------------------------
# 5. Unified Showcase API
# ---------------------------------------------------------------------------

def cinema_lighting_showcase_frame(
    preset: str = "golden_hour_rim",
    canon: str = "rama",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    flat_unlit: bool = False,
) -> str:
    """Render a complete standalone warm-crayon SVG frame demonstrating cinema
    *satsuei* lighting & grounding for any of the 4 presets:
      - `"golden_hour_rim"`
      - `"yajna_fire_flicker"`
      - `"komorebi_forest"`
      - `"moonlit_temple_ao"`

    Set `flat_unlit=True` to render the flat unlit baseline ("Before") with the
    exact same character, camera view, and stage for Before-vs-After inspection.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    pr = _norm_preset(preset, "golden_hour_rim", allow_storm=False)
    u = _make_uid(uid, "cls")
    sc = min(w, h) / 720.0

    cx_frac = 0.46 if pr == "yajna_fire_flicker" else (0.48 if vw == "3/4" else (0.50 if vw == "front" else 0.47))
    gy_frac = 0.825
    place_y_frac = 0.365
    cx = w * cx_frac
    gy = h * gy_frac
    fig_h = 440.0 * sc

    # 1. Environment backdrop & foreground props
    env_back, env_fore = _render_backdrop_scene(pr, w, h, gy, p, u, flat_unlit=bool(flat_unlit))

    layers: List[str] = [env_back]

    if not flat_unlit:
        # 2. Komorebi volumetric light shafts behind character (forest & moonlit temple)
        if pr == "komorebi_forest":
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="forest_canopy", preset=pr,
                    phase=p, ground_y=gy - 20.0 * sc, intensity=1.05, layer="back", uid=f"{u}_kb",
                )
            )
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="forest_canopy", preset=pr,
                    phase=p, ground_y=gy - 12.0 * sc, intensity=1.10, layer="ground", uid=f"{u}_kg",
                )
            )
        elif pr == "moonlit_temple_ao":
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="temple_jali", preset=pr,
                    phase=p, ground_y=gy - 18.0 * sc, intensity=0.95, layer="back", uid=f"{u}_jb",
                )
            )
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="temple_jali", preset=pr,
                    phase=p, ground_y=gy - 12.0 * sc, intensity=1.05, layer="ground", uid=f"{u}_jg",
                )
            )
            # Pillar contact AO + directional cast shadow on left temple pillar
            layers.append(
                render_contact_ao_and_cast_shadow_svg(
                    cx=w * 0.12 + 36.0 * sc, gy=gy + 8.0 * sc, width=w_int, height=h_int,
                    view="front", preset=pr, contact_type="pillar",
                    figure_height=310.0, phase=p, scale=sc, uid=f"{u}_pao",
                )
            )

        # 3. Character contact AO + directional grounded cast shadow
        layers.append(
            render_contact_ao_and_cast_shadow_svg(
                cx=cx, gy=gy + 2.0 * sc, width=w_int, height=h_int,
                view=vw, preset=pr, contact_type="feet",
                figure_height=440.0, phase=p, scale=sc, uid=f"{u}_cao",
            )
        )

        # 4. Backlight rim halo behind character
        layers.append(
            render_rim_light_halo_svg(
                cx=cx, gy=gy, width=w_int, height=h_int, view=vw, preset=pr,
                figure_height=fig_h, intensity=1.05, phase=p, layer="back", uid=f"{u}_rb",
            )
        )

    # 5. Canon character
    em = "serene" if pr in ("komorebi_forest", "moonlit_temple_ao") else "determined"
    fig_svg = _render_canon_figure_svg(
        canon=canon, view=vw, w=w, h=h,
        cx_frac=cx_frac, gy_frac=place_y_frac, fig_scale_base=0.285, em=em, uid=f"{u}_ch",
    )
    if fig_svg:
        layers.append(fig_svg)

    # 6. Foreground props (e.g. yajna fire altar)
    if env_fore:
        layers.append(env_fore)

    if not flat_unlit:
        # 7. Foreground rim-light edge crescents & illuminated motes
        layers.append(
            render_rim_light_halo_svg(
                cx=cx, gy=gy, width=w_int, height=h_int, view=vw, preset=pr,
                figure_height=fig_h, intensity=1.0, phase=p, layer="front", uid=f"{u}_rf",
            )
        )
        # 8. Foreground komorebi canopy / temple jali framing
        if pr == "komorebi_forest":
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="forest_canopy", preset=pr,
                    phase=p, ground_y=gy - 12.0 * sc, intensity=1.0, layer="front", uid=f"{u}_kf",
                )
            )
        elif pr == "moonlit_temple_ao":
            layers.append(
                render_komorebi_light_svg(
                    width=w_int, height=h_int, style="temple_jali", preset=pr,
                    phase=p, ground_y=gy - 12.0 * sc, intensity=0.95, layer="front", uid=f"{u}_jf",
                )
            )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w_int}" height="{h_int}" '
        f'viewBox="0 0 {w_int} {h_int}" data-module="anime_lighting_cinema" '
        f'data-preset="{pr}" data-view="{vw}" data-unlit="{str(bool(flat_unlit)).lower()}">'
        f'{"".join(layers)}'
        f"</svg>"
    )
