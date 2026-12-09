"""anime_weather_water_physics.py — Natural Weather, Monsoon Rain, Splash Rings,
Water Reflections & Valley Mist Physics Engine (Kit v58.0.0).

Adapts Makoto Shinkai (*Garden of Words*), Studio Ghibli (*Totoro* / *Ponyo*),
and Indian Monsoon atmospheric cinema into the warm grainy Crayon Shin-chan /
Indian storybook palette (zero pure dark zero-hex, zero harsh pure white,
zero neon RGB, zero cold cyan 175-205 deg S>0.55).

Core Capabilities:
  1. Modular Typed Preset Registry (`WeatherPresetSpec`, `WEATHER_PRESETS`,
     `register_weather_preset`, `unregister_weather_preset`, `list_weather_presets`):
     Built-in presets: `shravan_monsoon_rain`, `sarayu_river_reflection`,
     `himalayan_valley_mist`, `sacred_storm_squall`, and `dawn_dew_drizzle`.
  2. 3-Depth-Plane Monsoon Rain & Puddle Splash Rings (`render_monsoon_rain_svg`):
     Far mist streaks, mid tapered raindrops, near soft bokeh droplets, plus
     concentric foreshortened puddle splash rings and Shinkai crown bounces
     in warm slate-ivory tones (`#6c7e8c`, `#a8b2b6`, `#ebe6d4`).
  3. Sacred River & Pond Water Reflections (`render_water_reflection_svg`,
     `apply_water_reflection_pil`):
     SVG perspective-foreshortened shimmering river reflections + post-render
     PIL horizontally-displaced inverted reflections of deities and temples
     with warm golden specular ripple glints and strict crayon gamut clamping.
  4. Multi-Plane Drifting Valley Mist (`render_valley_mist_svg`):
     Layered warm-parchment, dawn-ochre, and storm-slate mist banks with
     parallax drift across mountain valleys and river ghats.
  5. Standalone Showcase Frame (`weather_water_showcase_frame`):
     Embeds `crayon_human.DEFS` inside `<defs>` so `#crayon` never dangles,
     with full NaN/Inf safety, unique SVG IDs, and strict viewport clipping.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageFilter

__version__ = "58.0.0"

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

SKY_MOODS: Tuple[str, ...] = (
    "dusk_amber",
    "monsoon_slate",
    "dawn_rose",
    "moonlit_indigo",
    "golden_ghat",
)

MIST_TONES: Tuple[str, ...] = (
    "parchment_mist",
    "dawn_ochre",
    "storm_slate",
    "twilight_plum",
    "river_ivory",
)

__all__ = [
    "__version__",
    "SUPPORTED_VIEWS",
    "SKY_MOODS",
    "MIST_TONES",
    "WEATHER_PALETTE",
    "WeatherPresetSpec",
    "WEATHER_PRESETS",
    "register_weather_preset",
    "unregister_weather_preset",
    "list_weather_presets",
    "render_monsoon_rain_svg",
    "render_water_reflection_svg",
    "apply_water_reflection_pil",
    "render_valley_mist_svg",
    "weather_water_showcase_frame",
    "USAGE_NOTES",
]

# ---------------------------------------------------------------------------
# Strict Warm Grainy Shin-chan Crayon Palette (100% Audit Compliant)
# Zero pure dark zero-hex, zero pure white, zero neon RGB, zero cold cyan
# ---------------------------------------------------------------------------

WEATHER_PALETTE: Dict[str, str] = {
    # Warm inks & grounded shadows
    "ink_sepia": "#2a1d14",
    "ink_umber": "#3c2a1e",
    "ink_indigo": "#2b2540",
    "ink_slate": "#383e4a",
    "shadow_warm": "#463a34",
    # Monsoon rain & splash tones (warm slate-ivory — zero cold cyan, zero pure white)
    "rain_far": "#6c7e8c",
    "rain_mid": "#a8b2b6",
    "rain_near": "#ebe6d4",
    "rain_mist": "#8b989e",
    "splash_ring": "#ebe6d4",
    "splash_outer": "#a8b2b6",
    "puddle_base": "#4f5c66",
    "puddle_sheen": "#c8c5b4",
    # Warm parchment, ivory & ochre mist tones
    "parchment_bg": "#e8dec6",
    "parchment_light": "#f2ead6",
    "parchment_mist": "#ebe2cc",
    "parchment_warm": "#dfd1b4",
    "dawn_ochre_light": "#f2d8b2",
    "dawn_ochre_mid": "#dfb484",
    "storm_slate_mist": "#7e868e",
    "storm_slate_soft": "#9fa4a4",
    "twilight_plum_mist": "#6e5c72",
    "twilight_rose_mist": "#b48a7e",
    "river_ivory_mist": "#e6e0cc",
    # Sky & cloud gradients
    "monsoon_sky_top": "#3e4856",
    "monsoon_sky_mid": "#68737d",
    "monsoon_sky_bot": "#b6b19e",
    "dusk_sky_top": "#3b3554",
    "dusk_sky_mid": "#8c5d60",
    "dusk_sky_bot": "#e6ab6c",
    "himalaya_sky_top": "#4c596b",
    "himalaya_sky_mid": "#8a9294",
    "himalaya_sky_bot": "#dfd4bc",
    "squall_sky_top": "#282b3e",
    "squall_sky_mid": "#464b5e",
    "squall_sky_bot": "#7d8086",
    "dawn_sky_top": "#665a6e",
    "dawn_sky_mid": "#c48d72",
    "dawn_sky_bot": "#f0d6a8",
    # Clouds & lightning flash (warm ivory-amber, never harsh white/cyan)
    "cloud_dark": "#3d4252",
    "cloud_mid": "#5d6470",
    "cloud_rim": "#c8bfa8",
    "lightning_core": "#f7edd0",
    "lightning_glow": "#e8c474",
    # Sacred water & golden specular glints
    "water_dusk_top": "#6d5258",
    "water_dusk_mid": "#463d54",
    "water_dusk_bot": "#2c283e",
    "water_monsoon_top": "#5d6a72",
    "water_monsoon_mid": "#435059",
    "water_monsoon_bot": "#2e3640",
    "water_dawn_top": "#c69278",
    "water_dawn_mid": "#78626e",
    "water_dawn_bot": "#3f3b52",
    "water_moon_top": "#3e425e",
    "water_moon_mid": "#2f334c",
    "water_moon_bot": "#222438",
    "water_gold_top": "#b68854",
    "water_gold_mid": "#6e5446",
    "water_gold_bot": "#3c323a",
    "glint_gold": "#f2cf78",
    "glint_amber": "#e2a44a",
    "glint_ivory": "#ebe6d4",
    # Architecture, mountains & foliage
    "mountain_far": "#5c6572",
    "mountain_mid": "#47505c",
    "mountain_near": "#363c46",
    "snow_warm": "#e6dfcc",
    "sandstone_light": "#cfa97c",
    "sandstone_mid": "#a67c52",
    "sandstone_wet": "#745742",
    "sandstone_dark": "#4f3a2e",
    "foliage_deep": "#2f4230",
    "foliage_mid": "#476042",
    "foliage_wet": "#5c7450",
    "diya_flame": "#f0b444",
    "diya_glow": "#e68e36",
}


# ---------------------------------------------------------------------------
# Internal Safety, Formatting, Hashing & Unique ID Helpers
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{6})$")


def _safe_float(
    val: Any,
    default: float = 0.0,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    """Convert any value to a finite float, clamping NaN/Inf and bounds safely."""
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(v):
        return default
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_int(val: Any, default: int, lo: int, hi: int) -> int:
    v = _safe_float(val, float(default), float(lo), float(hi))
    return int(round(v))


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default=default, lo=64.0, hi=8192.0)


def _safe_phase(val: Any, default: float = 0.5) -> float:
    v = _safe_float(val, default=default)
    return v % 1.0


def _norm_view(view: Any, default: str = "3/4") -> str:
    raw = str(view or default).strip().lower().replace("_", "/")
    if raw in ("front", "f", "0"):
        return "front"
    if raw in ("side", "profile", "s", "90"):
        return "side"
    if raw in ("3/4", "three_quarter", "three-quarter", "34"):
        return "3/4"
    return default



def _hsv_warm_clamp_rgb(r: int, g: int, b: int):
    import colorsys as _cs
    rf, gf, bf = max(0, min(255, int(r))) / 255.0, max(0, min(255, int(g))) / 255.0, max(0, min(255, int(b))) / 255.0
    h, s, v = _cs.rgb_to_hsv(rf, gf, bf)
    h_deg = h * 360.0
    if v < 0.095:
        v = 0.095
    if v > 0.965 and s < 0.06:
        return (248, 240, 222)
    if 170.0 <= h_deg <= 210.0 and s > 0.45:
        s = 0.40
        h = (158.0 if h_deg < 190.0 else 218.0) / 360.0
    if s > 0.86 and v > 0.90:
        s = 0.80
        v = min(v, 0.90)
    ro, go, bo = _cs.hsv_to_rgb(h, s, v)
    return (max(22, min(250, int(round(ro * 255)))), max(16, min(244, int(round(go * 255)))), max(12, min(232, int(round(bo * 255)))))

def _safe_hex(color: Any, fallback: str = "#e8dec6") -> str:
    if isinstance(color, str):
        c = color.strip()
        if _HEX_RE.match(c):
            lo = c.lower()
            r, g, b = int(lo[1:3], 16), int(lo[3:5], 16), int(lo[5:7], 16)
            ri, gi, bi = _hsv_warm_clamp_rgb(r, g, b)
            return f"#{ri:02x}{gi:02x}{bi:02x}"
    return fallback


def _fmt(v: float) -> str:
    if not math.isfinite(v):
        return "0.0"
    s = f"{v:.2f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def _make_uid(uid: Optional[str], prefix: str = "wwp") -> str:
    if uid is not None and str(uid).strip():
        clean = re.sub(r"[^A-Za-z0-9_-]", "", str(uid).strip())
        if clean:
            return clean
    return f"{prefix}_{next(_UID_COUNTER)}"


def _hash_unit(seed: int) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0) without touching global random."""
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453123
    return x - math.floor(x)


def _get_crayon_defs() -> str:
    """Safely load crayon_human.DEFS so `#crayon` filter never dangles in standalone SVG."""
    try:
        import crayon_human  # type: ignore

        defs = getattr(crayon_human, "DEFS", "")
        if isinstance(defs, str) and defs.strip():
            return defs
    except Exception:
        pass
    return (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
        "</filter>"
    )


# ---------------------------------------------------------------------------
# 1. Modular Typed Preset Registry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WeatherPresetSpec:
    """Typed specification for a natural weather, monsoon, reflection, or mist preset."""

    name: str
    label: str
    description: str
    sky_top: str
    sky_mid: str
    sky_bot: str
    ground_color: str
    ground_shadow: str
    rain_intensity: float = 0.0
    wind_deg: float = 14.0
    include_splashes: bool = False
    has_water_reflection: bool = False
    water_y_ratio: float = 0.66
    sky_mood: str = "dusk_amber"
    ripple_amp: float = 1.0
    mist_layers: int = 2
    mist_density: float = 0.40
    mist_tone: str = "parchment_mist"
    has_lightning_flash: bool = False
    cloud_cover: float = 0.55
    puddle_sheen: bool = False
    recommended_views: Tuple[str, ...] = ("front", "3/4", "side")
    recommended_sfx: Tuple[str, ...] = ("petal_wind_chime",)
    mood_tag: str = "monsoon"


def _sanitize_spec(spec: WeatherPresetSpec) -> WeatherPresetSpec:
    """Return a finite, palette-safe copy of a WeatherPresetSpec."""
    key = str(spec.name).strip().lower()
    if not key:
        raise ValueError("WeatherPresetSpec.name must be a non-empty string.")
    mood = str(spec.sky_mood).strip().lower()
    if mood not in SKY_MOODS:
        mood = "dusk_amber"
    tone = str(spec.mist_tone).strip().lower()
    if tone not in MIST_TONES:
        tone = "parchment_mist"
    views = tuple(
        v for v in (_norm_view(vw, "3/4") for vw in (spec.recommended_views or SUPPORTED_VIEWS))
    )
    if not views:
        views = SUPPORTED_VIEWS
    return replace(
        spec,
        name=key,
        label=str(spec.label or key),
        description=str(spec.description or ""),
        sky_top=_safe_hex(spec.sky_top, WEATHER_PALETTE["monsoon_sky_top"]),
        sky_mid=_safe_hex(spec.sky_mid, WEATHER_PALETTE["monsoon_sky_mid"]),
        sky_bot=_safe_hex(spec.sky_bot, WEATHER_PALETTE["monsoon_sky_bot"]),
        ground_color=_safe_hex(spec.ground_color, WEATHER_PALETTE["sandstone_wet"]),
        ground_shadow=_safe_hex(spec.ground_shadow, WEATHER_PALETTE["sandstone_dark"]),
        rain_intensity=_safe_float(spec.rain_intensity, 0.0, 0.0, 1.5),
        wind_deg=_safe_float(spec.wind_deg, 14.0, -45.0, 45.0),
        include_splashes=bool(spec.include_splashes),
        has_water_reflection=bool(spec.has_water_reflection),
        water_y_ratio=_safe_float(spec.water_y_ratio, 0.66, 0.35, 0.88),
        sky_mood=mood,
        ripple_amp=_safe_float(spec.ripple_amp, 1.0, 0.0, 2.5),
        mist_layers=_safe_int(spec.mist_layers, 2, 0, 8),
        mist_density=_safe_float(spec.mist_density, 0.4, 0.0, 1.0),
        mist_tone=tone,
        has_lightning_flash=bool(spec.has_lightning_flash),
        cloud_cover=_safe_float(spec.cloud_cover, 0.55, 0.0, 1.0),
        puddle_sheen=bool(spec.puddle_sheen),
        recommended_views=views,
        recommended_sfx=tuple(str(s) for s in (spec.recommended_sfx or ())),
        mood_tag=str(spec.mood_tag or "monsoon"),
    )


_DEFAULT_PRESET_LIST: Tuple[WeatherPresetSpec, ...] = (
    WeatherPresetSpec(
        name="shravan_monsoon_rain",
        label="Shravan Monsoon Rain",
        description=(
            "Makoto Shinkai Garden-of-Words inspired Indian Shravan downpour: "
            "3-depth-plane warm slate-ivory slanted rain, concentric puddle splash "
            "rings with crown bounces, wet sandstone temple ghat, and soft valley haze."
        ),
        sky_top=WEATHER_PALETTE["monsoon_sky_top"],
        sky_mid=WEATHER_PALETTE["monsoon_sky_mid"],
        sky_bot=WEATHER_PALETTE["monsoon_sky_bot"],
        ground_color=WEATHER_PALETTE["sandstone_wet"],
        ground_shadow=WEATHER_PALETTE["sandstone_dark"],
        rain_intensity=0.88,
        wind_deg=15.0,
        include_splashes=True,
        has_water_reflection=False,
        water_y_ratio=0.72,
        sky_mood="monsoon_slate",
        ripple_amp=0.85,
        mist_layers=2,
        mist_density=0.42,
        mist_tone="parchment_mist",
        has_lightning_flash=False,
        cloud_cover=0.82,
        puddle_sheen=True,
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("monsoon_rain_steady", "impact_thunder_thump", "temple_bell_ghanta"),
        mood_tag="monsoon",
    ),
    WeatherPresetSpec(
        name="sarayu_river_reflection",
        label="Sarayu River Reflection",
        description=(
            "Golden-dusk sacred river bank with serene temple silhouettes, floating "
            "diyas, shimmering horizontally-displaced water reflection, warm golden "
            "specular ripple glints, and drifting twilight river mist."
        ),
        sky_top=WEATHER_PALETTE["dusk_sky_top"],
        sky_mid=WEATHER_PALETTE["dusk_sky_mid"],
        sky_bot=WEATHER_PALETTE["dusk_sky_bot"],
        ground_color=WEATHER_PALETTE["sandstone_mid"],
        ground_shadow=WEATHER_PALETTE["sandstone_dark"],
        rain_intensity=0.0,
        wind_deg=4.0,
        include_splashes=False,
        has_water_reflection=True,
        water_y_ratio=0.64,
        sky_mood="dusk_amber",
        ripple_amp=1.0,
        mist_layers=2,
        mist_density=0.35,
        mist_tone="river_ivory",
        has_lightning_flash=False,
        cloud_cover=0.35,
        puddle_sheen=False,
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta", "shankha_conch_blow"),
        mood_tag="reflection",
    ),
    WeatherPresetSpec(
        name="himalayan_valley_mist",
        label="Himalayan Valley Mist",
        description=(
            "Studio Ghibli Kailasa mountain valley enveloped in 4 drifting warm-parchment "
            "and ochre mist banks, layered slate-indigo ridges, warm snow peaks, and a "
            "whisper-light high-altitude cloud drizzle."
        ),
        sky_top=WEATHER_PALETTE["himalaya_sky_top"],
        sky_mid=WEATHER_PALETTE["himalaya_sky_mid"],
        sky_bot=WEATHER_PALETTE["himalaya_sky_bot"],
        ground_color=WEATHER_PALETTE["mountain_near"],
        ground_shadow=WEATHER_PALETTE["ink_slate"],
        rain_intensity=0.14,
        wind_deg=8.0,
        include_splashes=False,
        has_water_reflection=False,
        water_y_ratio=0.76,
        sky_mood="monsoon_slate",
        ripple_amp=0.5,
        mist_layers=4,
        mist_density=0.78,
        mist_tone="parchment_mist",
        has_lightning_flash=False,
        cloud_cover=0.60,
        puddle_sheen=False,
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("mountain_wind_gust", "petal_wind_chime", "shankha_conch_blow"),
        mood_tag="mist",
    ),
    WeatherPresetSpec(
        name="sacred_storm_squall",
        label="Sacred Storm Squall",
        description=(
            "Dramatic Ponyo / Mahabharata cloudburst squall with wind-whipped steep rain, "
            "churning warm-indigo storm clouds, distant warm-gold sheet lightning pulses, "
            "dense splashing puddles, and rushing windward storm mist."
        ),
        sky_top=WEATHER_PALETTE["squall_sky_top"],
        sky_mid=WEATHER_PALETTE["squall_sky_mid"],
        sky_bot=WEATHER_PALETTE["squall_sky_bot"],
        ground_color=WEATHER_PALETTE["ink_slate"],
        ground_shadow=WEATHER_PALETTE["ink_indigo"],
        rain_intensity=1.08,
        wind_deg=26.0,
        include_splashes=True,
        has_water_reflection=False,
        water_y_ratio=0.72,
        sky_mood="monsoon_slate",
        ripple_amp=1.35,
        mist_layers=3,
        mist_density=0.58,
        mist_tone="storm_slate",
        has_lightning_flash=True,
        cloud_cover=0.95,
        puddle_sheen=True,
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("monsoon_rain_steady", "vajra_lightning_crack", "impact_thunder_thump"),
        mood_tag="squall",
    ),
    WeatherPresetSpec(
        name="dawn_dew_drizzle",
        label="Dawn Dew Drizzle",
        description=(
            "Quiet Brahma-muhurta temple courtyard with gentle light drizzle, tiny "
            "delicate puddle rings, luminous honey-ochre dawn mist banks, and soft "
            "warm sunrise glow breaking over distant spires."
        ),
        sky_top=WEATHER_PALETTE["dawn_sky_top"],
        sky_mid=WEATHER_PALETTE["dawn_sky_mid"],
        sky_bot=WEATHER_PALETTE["dawn_sky_bot"],
        ground_color=WEATHER_PALETTE["sandstone_light"],
        ground_shadow=WEATHER_PALETTE["sandstone_wet"],
        rain_intensity=0.34,
        wind_deg=6.0,
        include_splashes=True,
        has_water_reflection=False,
        water_y_ratio=0.72,
        sky_mood="dawn_rose",
        ripple_amp=0.65,
        mist_layers=3,
        mist_density=0.52,
        mist_tone="dawn_ochre",
        has_lightning_flash=False,
        cloud_cover=0.40,
        puddle_sheen=True,
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("monsoon_rain_steady", "petal_wind_chime", "temple_bell_ghanta"),
        mood_tag="dawn",
    ),
)

WEATHER_PRESETS: Dict[str, WeatherPresetSpec] = {
    spec.name: _sanitize_spec(spec) for spec in _DEFAULT_PRESET_LIST
}


def register_weather_preset(
    spec: WeatherPresetSpec,
    *,
    overwrite: bool = False,
) -> WeatherPresetSpec:
    """Register a custom WeatherPresetSpec into WEATHER_PRESETS.

    Raises ValueError if the preset already exists and overwrite is False.
    """
    if not isinstance(spec, WeatherPresetSpec):
        raise TypeError("spec must be an instance of WeatherPresetSpec.")
    clean = _sanitize_spec(spec)
    if clean.name in WEATHER_PRESETS and not overwrite:
        raise ValueError(
            f"Weather preset '{clean.name}' already exists. Pass overwrite=True to replace it."
        )
    WEATHER_PRESETS[clean.name] = clean
    return clean


def unregister_weather_preset(name: str) -> bool:
    """Remove a weather preset by name. Returns True if removed, False if absent."""
    key = str(name or "").strip().lower()
    if key in WEATHER_PRESETS:
        del WEATHER_PRESETS[key]
        return True
    return False


def list_weather_presets() -> List[str]:
    """Return all currently registered weather preset names."""
    return list(WEATHER_PRESETS.keys())


# ---------------------------------------------------------------------------
# 2. 3-Depth-Plane Monsoon Rain & Puddle Splash Rings (SVG)
# ---------------------------------------------------------------------------

def render_monsoon_rain_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    wind_deg: float = 14.0,
    intensity: float = 0.8,
    view: str = "side",
    include_splashes: bool = True,
    ground_y: Optional[float] = None,
    uid: Optional[str] = None,
) -> str:
    """Render 3-depth-plane slanted warm slate-ivory monsoon rain + concentric
    ground/puddle splash rings and crown bounces as an SVG `<g>` layer.

    Uses strictly warm slate/ivory tones (`#6c7e8c`, `#a8b2b6`, `#ebe6d4`) —
    zero cold cyan, zero pure white. Supports `front`, `3/4`, and `side` views
    with full NaN/Inf safety and strict viewport clipping.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    w_deg = _safe_float(wind_deg, 14.0, -45.0, 45.0)
    inten = _safe_float(intensity, 0.8, 0.0, 1.5)
    vw = _norm_view(view, "side")
    gy = _safe_float(ground_y, h * 0.72, h * 0.35, h * 0.96) if ground_y is not None else h * 0.72
    u = _make_uid(uid, "rain")
    unit = min(w, h) / 720.0

    if inten <= 0.01:
        return f'<g id="{u}_empty"></g>'

    # View-aware wind scaling: side gets full lateral sweep, 3/4 balanced, front subtle perspective fan
    view_wind_mul = 1.0 if vw == "side" else (0.78 if vw == "3/4" else 0.42)
    base_rad = math.radians(w_deg * view_wind_mul)

    parts: List[str] = [
        f'<g id="{u}_rain_root">',
        f'<defs><clipPath id="{u}_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath></defs>',
        f'<g clip-path="url(#{u}_clip)">',
    ]

    # Depth plane specs: (name, count, color, min_len, max_len, stroke_w, speed_mul, alpha_min, alpha_max, tapered)
    far_count = int(round(130 * inten))
    mid_count = int(round(92 * inten))
    near_count = int(round(28 * inten))

    # Plane 1: Far fine atmospheric mist rain (#6c7e8c)
    parts.append(f'<g id="{u}_far">')
    for i in range(far_count):
        rx = _hash_unit(i * 19 + 3)
        ry0 = _hash_unit(i * 31 + 7)
        speed = 1.6 + 0.6 * _hash_unit(i * 13 + 5)
        cy = ((ry0 + p * speed) % 1.18 - 0.09) * h
        rad = base_rad + (0.09 * (rx - 0.5) if vw == "front" else 0.0)
        dx_fall = math.sin(rad)
        dy_fall = math.cos(rad)
        cx = ((rx + (p * speed * dx_fall * 0.55)) % 1.24 - 0.12) * w
        length = (24.0 + 26.0 * _hash_unit(i * 29 + 11)) * unit * (0.85 + 0.25 * inten)
        sw = (0.75 + 0.45 * _hash_unit(i * 17 + 2)) * unit
        alpha = (0.20 + 0.18 * _hash_unit(i * 41 + 9)) * min(1.0, 0.55 + 0.55 * inten)
        x2 = cx + dx_fall * length
        y2 = cy + dy_fall * length
        parts.append(
            f'<line x1="{_fmt(cx)}" y1="{_fmt(cy)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{WEATHER_PALETTE["rain_far"]}" stroke-width="{_fmt(sw)}" '
            f'stroke-linecap="round" opacity="{_fmt(alpha)}"/>'
        )
    parts.append("</g>")

    # Plane 2: Mid tapered Shinkai raindrop streaks (#a8b2b6 with warm-ivory tip bead)
    parts.append(f'<g id="{u}_mid">')
    for i in range(mid_count):
        rx = _hash_unit(i * 37 + 101)
        ry0 = _hash_unit(i * 53 + 211)
        speed = 2.4 + 0.9 * _hash_unit(i * 23 + 17)
        cy = ((ry0 + p * speed) % 1.22 - 0.11) * h
        rad = base_rad + (0.14 * (rx - 0.5) if vw == "front" else 0.0)
        dx = math.sin(rad)
        dy = math.cos(rad)
        px = -dy  # perpendicular normal for tapered streak width
        py = dx
        cx = ((rx + (p * speed * dx * 0.72)) % 1.28 - 0.14) * w
        length = (46.0 + 48.0 * _hash_unit(i * 43 + 19)) * unit * (0.85 + 0.25 * inten)
        head_w = (1.45 + 0.90 * _hash_unit(i * 47 + 23)) * unit
        alpha = (0.48 + 0.30 * _hash_unit(i * 59 + 31)) * min(1.0, 0.72 + 0.38 * inten)
        x_head = cx + dx * length
        y_head = cy + dy * length
        # Tapered teardrop polygon (needle tail -> rounded drop head)
        d_path = (
            f"M {_fmt(cx)} {_fmt(cy)} "
            f"L {_fmt(x_head + px * head_w)} {_fmt(y_head + py * head_w)} "
            f"L {_fmt(x_head + dx * head_w * 1.4)} {_fmt(y_head + dy * head_w * 1.4)} "
            f"L {_fmt(x_head - px * head_w)} {_fmt(y_head - py * head_w)} Z"
        )
        col = WEATHER_PALETTE["rain_mid"] if (i % 3 != 0) else WEATHER_PALETTE["rain_near"]
        parts.append(f'<path d="{d_path}" fill="{col}" opacity="{_fmt(alpha)}"/>')
    parts.append("</g>")

    # Plane 3: Near soft foreground bokeh droplets & broad fast streaks (#ebe6d4)
    parts.append(f'<g id="{u}_near">')
    for i in range(near_count):
        rx = _hash_unit(i * 71 + 307)
        ry0 = _hash_unit(i * 83 + 401)
        speed = 3.2 + 1.1 * _hash_unit(i * 61 + 41)
        cy = ((ry0 + p * speed) % 1.30 - 0.15) * h
        rad = base_rad + (0.20 * (rx - 0.5) if vw == "front" else 0.0)
        dx = math.sin(rad)
        dy = math.cos(rad)
        cx = ((rx + (p * speed * dx * 0.90)) % 1.34 - 0.17) * w
        if i % 3 == 0:
            # Soft foreground bokeh raindrop orb
            r_bokeh = (4.5 + 6.5 * _hash_unit(i * 97 + 13)) * unit
            alpha = (0.14 + 0.14 * _hash_unit(i * 89 + 5)) * min(1.0, 0.60 + 0.45 * inten)
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" '
                f'rx="{_fmt(r_bokeh * 0.78)}" ry="{_fmt(r_bokeh * 1.28)}" '
                f'transform="rotate({_fmt(-math.degrees(rad))} {_fmt(cx)} {_fmt(cy)})" '
                f'fill="{WEATHER_PALETTE["rain_near"]}" opacity="{_fmt(alpha)}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(cx - r_bokeh * 0.15)}" cy="{_fmt(cy - r_bokeh * 0.25)}" '
                f'rx="{_fmt(r_bokeh * 0.28)}" ry="{_fmt(r_bokeh * 0.42)}" '
                f'fill="{WEATHER_PALETTE["rain_near"]}" opacity="{_fmt(alpha * 1.35)}"/>'
            )
        else:
            # Broad translucent fast foreground streak
            length = (76.0 + 70.0 * _hash_unit(i * 67 + 29)) * unit
            sw = (2.2 + 1.6 * _hash_unit(i * 73 + 37)) * unit
            alpha = (0.18 + 0.16 * _hash_unit(i * 79 + 43)) * min(1.0, 0.60 + 0.45 * inten)
            parts.append(
                f'<line x1="{_fmt(cx)}" y1="{_fmt(cy)}" '
                f'x2="{_fmt(cx + dx * length)}" y2="{_fmt(cy + dy * length)}" '
                f'stroke="{WEATHER_PALETTE["rain_near"]}" stroke-width="{_fmt(sw)}" '
                f'stroke-linecap="round" opacity="{_fmt(alpha)}"/>'
            )
    parts.append("</g>")

    # Concentric ground/puddle splash rings & Shinkai crown bounces
    if include_splashes:
        parts.append(f'<g id="{u}_splashes">')
        splash_count = max(10, int(round(36 * inten)))
        ground_span = max(24.0, h - gy - 10.0 * unit)
        for i in range(splash_count):
            sx_frac = 0.04 + 0.92 * _hash_unit(i * 103 + 17)
            depth_t = _hash_unit(i * 107 + 29)  # 0 = near ground_y (far), 1 = bottom (near)
            sx = sx_frac * w
            sy = gy + depth_t * ground_span
            persp = 0.55 + 0.85 * depth_t

            # Local splash lifecycle in [0, 1)
            cycle_speed = 2.0 if (i % 2 == 0) else 3.0
            local_t = (p * cycle_speed + _hash_unit(i * 113 + 53)) % 1.0
            fade = (1.0 - local_t) ** 1.15
            if fade <= 0.03:
                continue

            # Outer expanding ripple ellipse
            rx1 = (6.0 + 28.0 * local_t) * persp * unit
            ry1 = rx1 * (0.24 + 0.06 * depth_t)
            parts.append(
                f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(rx1)}" ry="{_fmt(ry1)}" '
                f'fill="none" stroke="{WEATHER_PALETTE["splash_ring"]}" '
                f'stroke-width="{_fmt((2.3 - 0.8 * local_t) * persp * unit)}" '
                f'opacity="{_fmt(0.68 * fade)}"/>'
            )

            # Secondary inner concentric ring (delayed beat)
            if local_t > 0.14:
                inner_t = (local_t - 0.14) / 0.86
                rx2 = (3.5 + 16.5 * inner_t) * persp * unit
                ry2 = rx2 * (0.24 + 0.06 * depth_t)
                parts.append(
                    f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(rx2)}" ry="{_fmt(ry2)}" '
                    f'fill="none" stroke="{WEATHER_PALETTE["splash_outer"]}" '
                    f'stroke-width="{_fmt(1.1 * persp * unit)}" '
                    f'opacity="{_fmt(0.55 * (1.0 - inner_t))}"/>'
                )

            # Early-impact Shinkai crown bounce arcs & tiny rebounding droplet column
            if local_t < 0.42:
                bt = local_t / 0.42
                arc_h = math.sin(bt * math.pi) * (13.0 + 8.0 * depth_t) * persp * unit
                spread = (4.5 + 11.0 * bt) * persp * unit
                crown_alpha = 0.78 * (1.0 - bt * 0.75)
                # Left & right crown bounce droplets
                for side_sgn in (-1.0, 1.0):
                    bx = sx + side_sgn * spread
                    by = sy - arc_h * (0.85 + 0.2 * _hash_unit(i * 19 + int(side_sgn + 2)))
                    parts.append(
                        f'<path d="M {_fmt(sx + side_sgn * spread * 0.35)} {_fmt(sy)} '
                        f'Q {_fmt(sx + side_sgn * spread * 0.72)} {_fmt(sy - arc_h * 1.15)} '
                        f'{_fmt(bx)} {_fmt(by)}" fill="none" '
                        f'stroke="{WEATHER_PALETTE["splash_ring"]}" '
                        f'stroke-width="{_fmt(1.35 * persp * unit)}" stroke-linecap="round" '
                        f'opacity="{_fmt(crown_alpha)}"/>'
                    )
                    parts.append(
                        f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="{_fmt(1.6 * persp * unit)}" '
                        f'fill="{WEATHER_PALETTE["splash_ring"]}" opacity="{_fmt(crown_alpha)}"/>'
                    )
                # Central rebound spire
                col_h = math.sin(bt * math.pi) * 9.5 * persp * unit
                parts.append(
                    f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" x2="{_fmt(sx)}" y2="{_fmt(sy - col_h)}" '
                    f'stroke="{WEATHER_PALETTE["splash_ring"]}" stroke-width="{_fmt(1.4 * persp * unit)}" '
                    f'stroke-linecap="round" opacity="{_fmt(crown_alpha * 0.9)}"/>'
                )
        parts.append("</g>")

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. Sacred Water Reflections (SVG + PIL Horizontal Ripple Displacement)
# ---------------------------------------------------------------------------

def _water_mood_colors(sky_mood: str) -> Tuple[str, str, str, str, str]:
    """Return (top, mid, bot, glint_primary, glint_secondary) for a sky mood."""
    m = str(sky_mood or "dusk_amber").strip().lower()
    if m == "monsoon_slate":
        return (
            WEATHER_PALETTE["water_monsoon_top"],
            WEATHER_PALETTE["water_monsoon_mid"],
            WEATHER_PALETTE["water_monsoon_bot"],
            WEATHER_PALETTE["glint_ivory"],
            WEATHER_PALETTE["rain_mid"],
        )
    if m == "dawn_rose":
        return (
            WEATHER_PALETTE["water_dawn_top"],
            WEATHER_PALETTE["water_dawn_mid"],
            WEATHER_PALETTE["water_dawn_bot"],
            WEATHER_PALETTE["glint_gold"],
            WEATHER_PALETTE["dawn_ochre_light"],
        )
    if m == "moonlit_indigo":
        return (
            WEATHER_PALETTE["water_moon_top"],
            WEATHER_PALETTE["water_moon_mid"],
            WEATHER_PALETTE["water_moon_bot"],
            WEATHER_PALETTE["glint_ivory"],
            WEATHER_PALETTE["glint_gold"],
        )
    if m == "golden_ghat":
        return (
            WEATHER_PALETTE["water_gold_top"],
            WEATHER_PALETTE["water_gold_mid"],
            WEATHER_PALETTE["water_gold_bot"],
            WEATHER_PALETTE["glint_gold"],
            WEATHER_PALETTE["glint_amber"],
        )
    # Default: dusk_amber
    return (
        WEATHER_PALETTE["water_dusk_top"],
        WEATHER_PALETTE["water_dusk_mid"],
        WEATHER_PALETTE["water_dusk_bot"],
        WEATHER_PALETTE["glint_gold"],
        WEATHER_PALETTE["glint_amber"],
    )


def render_water_reflection_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    water_y: float = 470.0,
    sky_mood: str = "dusk_amber",
    ripple_amp: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render a shimmering anime water surface with perspective-foreshortened
    reflected light columns, sinusoidal ripple bands, and warm golden specular glints.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    wy = _safe_float(water_y, h * 0.65, h * 0.25, h * 0.94)
    ramp = _safe_float(ripple_amp, 1.0, 0.0, 2.5)
    u = _make_uid(uid, "wref")
    unit = min(w, h) / 720.0
    water_h = max(12.0, h - wy)

    c_top, c_mid, c_bot, glint_1, glint_2 = _water_mood_colors(sky_mood)

    parts: List[str] = [
        f'<g id="{u}_water_root">',
        "<defs>",
        f'<clipPath id="{u}_wclip"><rect x="0" y="{_fmt(wy)}" width="{_fmt(w)}" height="{_fmt(water_h)}"/></clipPath>',
        f'<linearGradient id="{u}_wgrad" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{c_top}"/>',
        f'<stop offset="48%" stop-color="{c_mid}"/>',
        f'<stop offset="100%" stop-color="{c_bot}"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_suncol" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{glint_1}" stop-opacity="0.62"/>',
        f'<stop offset="55%" stop-color="{glint_2}" stop-opacity="0.28"/>',
        f'<stop offset="100%" stop-color="{glint_2}" stop-opacity="0.04"/>',
        "</linearGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_wclip)">',
        f'<rect x="0" y="{_fmt(wy)}" width="{_fmt(w)}" height="{_fmt(water_h)}" fill="url(#{u}_wgrad)"/>',
    ]

    # Reflected warm sky / sun shimmer column broken into horizontal ripple ribbons
    sun_cx = w * 0.56
    ribbon_count = 26
    for i in range(ribbon_count):
        t = (i + 0.5) / float(ribbon_count)
        persp_t = t ** 1.45  # perspective compression near horizon
        ry = wy + persp_t * water_h
        wave = math.sin(p * math.tau * 2.0 + i * 0.82) + 0.45 * math.cos(p * math.tau + i * 1.47)
        shift_x = wave * (8.0 + 22.0 * persp_t) * ramp * unit
        rib_w = (w * (0.14 + 0.24 * persp_t)) * (0.82 + 0.30 * _hash_unit(i * 17 + 3))
        rib_h = (2.2 + 5.8 * persp_t) * unit
        alpha = (0.48 - 0.24 * persp_t) * (0.72 + 0.28 * math.sin(p * math.tau + i * 0.9))
        parts.append(
            f'<rect x="{_fmt(sun_cx - rib_w * 0.5 + shift_x)}" y="{_fmt(ry - rib_h * 0.5)}" '
            f'width="{_fmt(rib_w)}" height="{_fmt(rib_h)}" rx="{_fmt(rib_h * 0.5)}" '
            f'fill="url(#{u}_suncol)" opacity="{_fmt(max(0.08, alpha))}"/>'
        )

    # Full-width subtle dark/light horizontal ripple troughs
    trough_count = 32
    for i in range(trough_count):
        t = (i + 0.3) / float(trough_count)
        persp_t = t ** 1.38
        ry = wy + persp_t * water_h
        sx = _hash_unit(i * 41 + 9) * w
        wave = math.sin(p * math.tau * 2.0 - i * 0.71) * 14.0 * ramp * (0.4 + persp_t) * unit
        seg_w = (46.0 + 135.0 * persp_t * _hash_unit(i * 29 + 5)) * unit
        sw = (1.1 + 2.4 * persp_t) * unit
        is_glint = (i % 3 == 0)
        col = glint_1 if is_glint else c_bot
        alpha = (0.52 if is_glint else 0.30) * (0.65 + 0.35 * math.sin(p * math.tau + i))
        x1 = (sx + wave) % (w + seg_w) - seg_w * 0.5
        parts.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(ry)}" x2="{_fmt(x1 + seg_w)}" y2="{_fmt(ry)}" '
            f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" '
            f'opacity="{_fmt(alpha)}"/>'
        )

    # Fine golden specular sparkle glints across water crests
    glint_count = 44
    for i in range(glint_count):
        gx_raw = _hash_unit(i * 53 + 11)
        gt = _hash_unit(i * 67 + 23) ** 1.35
        gy = wy + 4.0 * unit + gt * (water_h - 10.0 * unit)
        wave_x = math.sin(p * math.tau * 2.0 + i * 1.13) * 10.0 * ramp * (0.3 + gt) * unit
        gx = gx_raw * w + wave_x
        twinkle = 0.5 + 0.5 * math.sin(p * math.tau * 2.0 + i * 2.17)
        if twinkle < 0.22:
            continue
        gw = (8.0 + 26.0 * gt) * unit * (0.6 + 0.5 * twinkle)
        gh = (1.4 + 2.2 * gt) * unit
        col = glint_1 if (i % 2 == 0) else glint_2
        parts.append(
            f'<ellipse cx="{_fmt(gx)}" cy="{_fmt(gy)}" rx="{_fmt(gw * 0.5)}" ry="{_fmt(gh * 0.5)}" '
            f'fill="{col}" opacity="{_fmt(0.76 * twinkle)}"/>'
        )

    # Soft horizon waterline seam
    parts.append(
        f'<line x1="0" y1="{_fmt(wy + 1.0 * unit)}" x2="{_fmt(w)}" y2="{_fmt(wy + 1.0 * unit)}" '
        f'stroke="{glint_1}" stroke-width="{_fmt(2.2 * unit)}" opacity="0.48"/>'
    )

    parts.append("</g></g>")
    return "".join(parts)


def _clamp_warm_crayon_gamut_rgb(arr: np.ndarray) -> np.ndarray:
    """Enforce warm grainy Shin-chan crayon gamut on a float32 RGB array [0..255]:
    - No pure dark zero pixels (floor >= 18)
    - No pure white pixels (cap <= 246, R>=G>=B warm ivory bias near highlights)
    - No neon RGB (S>0.92 & V>0.95)
    - No cold cyan (H in 175..205 deg with S>0.55)
    """
    out = np.clip(arr, 18.0, 246.0).astype(np.float32)

    # Warm highlight cap so highlights stay creamy ivory, never sterile pure white
    hi_mask = (out[..., 0] > 236.0) & (out[..., 1] > 236.0) & (out[..., 2] > 232.0)
    if np.any(hi_mask):
        out[hi_mask, 2] = np.minimum(out[hi_mask, 2], 226.0)
        out[hi_mask, 1] = np.minimum(out[hi_mask, 1], 240.0)
        out[hi_mask, 0] = np.minimum(out[hi_mask, 0], 246.0)

    # Desaturate any accidental cold cyan pixels (B & G high, R low)
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-3, delta / np.maximum(cmax, 1e-3), 0.0)
    # Approximate cyan zone: R is min, G and B are close & high
    cyan_like = (r <= g) & (r <= b) & (np.abs(g - b) < delta * 0.55) & (sat > 0.48)
    if np.any(cyan_like):
        gray = 0.30 * r + 0.59 * g + 0.11 * b
        # Pull toward warm slate
        out[cyan_like, 0] = 0.52 * r[cyan_like] + 0.48 * (gray[cyan_like] + 6.0)
        out[cyan_like, 1] = 0.58 * g[cyan_like] + 0.42 * (gray[cyan_like] + 2.0)
        out[cyan_like, 2] = 0.52 * b[cyan_like] + 0.48 * (gray[cyan_like] - 4.0)

    # Prevent neon RGB (S > 0.88 & V > 0.90)
    neon_like = (sat > 0.88) & (cmax > 230.0)
    if np.any(neon_like):
        gray = 0.30 * out[..., 0] + 0.59 * out[..., 1] + 0.11 * out[..., 2]
        for ch in range(3):
            out[neon_like, ch] = 0.78 * out[neon_like, ch] + 0.22 * gray[neon_like]

    return np.clip(out, 18.0, 246.0).astype(np.uint8)


def apply_water_reflection_pil(
    img: Image.Image,
    water_y_ratio: float = 0.66,
    phase: float = 0.5,
    ripple_strength: float = 1.0,
    warm_tint: float = 0.25,
) -> Image.Image:
    """Apply a shimmering horizontally-displaced inverted reflection of the upper scene
    onto the lower water region of a PIL Image, complete with warm golden specular
    ripple glints and strict warm crayon gamut compliance.
    """
    if not isinstance(img, Image.Image):
        raise TypeError("img must be a PIL.Image.Image instance.")

    orig_mode = img.mode
    has_alpha = orig_mode == "RGBA"
    alpha_band = img.getchannel("A") if has_alpha else None
    rgb_img = img.convert("RGB")
    w, h = rgb_img.size

    if w < 4 or h < 4:
        return img.copy()

    wy_ratio = _safe_float(water_y_ratio, 0.66, 0.20, 0.92)
    p = _safe_phase(phase, 0.5)
    r_str = _safe_float(ripple_strength, 1.0, 0.0, 3.0)
    w_tint = _safe_float(warm_tint, 0.25, 0.0, 0.85)

    water_y = max(2, min(h - 2, int(round(h * wy_ratio))))
    water_h = h - water_y
    if water_h < 2:
        return img.copy()

    src_arr = np.asarray(rgb_img, dtype=np.float32)

    # Extract region above water_y, flip vertically, and fit to water_h
    above = rgb_img.crop((0, 0, w, water_y))
    flipped = above.transpose(Image.FLIP_TOP_BOTTOM)
    if flipped.height != water_h:
        flipped = flipped.resize((w, water_h), Image.BILINEAR)
    # Soften reflection slightly like real anime water compositing
    flipped = flipped.filter(ImageFilter.GaussianBlur(radius=max(0.6, min(2.0, w / 900.0))))
    refl_arr = np.asarray(flipped, dtype=np.float32)

    # Vectorized sinusoidal horizontal ripple displacement growing with perspective depth
    y_idx = np.arange(water_h, dtype=np.float32)
    depth_t = y_idx / max(1.0, float(water_h - 1))  # 0 at waterline -> 1 at bottom
    x_idx = np.arange(w, dtype=np.float32)

    # Multi-harmonic wave shift (perspective frequency compresses near horizon)
    persp_wave = np.power(depth_t + 0.04, 0.62) * 34.0
    amp_px = (1.5 + 11.5 * np.power(depth_t, 1.15)) * r_str * (w / 1280.0)
    row_shift = (
        np.sin(persp_wave + p * math.tau * 2.0) * 0.65
        + np.sin(persp_wave * 2.15 - p * math.tau * 3.0) * 0.35
    ) * amp_px

    # Subtle 2D cross-ripple modulation across X
    x_mod = np.sin(x_idx[None, :] * (0.022 * 1280.0 / max(1.0, float(w))) + p * math.tau) * (
        1.8 * r_str * depth_t[:, None]
    )
    sample_x = np.clip(
        np.rint(x_idx[None, :] + row_shift[:, None] + x_mod).astype(np.int32),
        0,
        w - 1,
    )
    # Subtle vertical wobble (1-2 px) for liquid shimmer
    v_wobble = np.sin(persp_wave * 1.6 + p * math.tau * 2.0) * (1.2 * r_str * depth_t)
    sample_y = np.clip(
        np.rint(y_idx[:, None] + v_wobble[:, None]).astype(np.int32),
        0,
        water_h - 1,
    )

    displaced = refl_arr[sample_y, sample_x]

    # Blend displaced reflection with existing water base (68% reflection, 32% underlying water)
    existing_water = src_arr[water_y:h, :, :]
    refl_weight = (0.72 - 0.16 * depth_t)[:, None, None]
    blended = displaced * refl_weight + existing_water * (1.0 - refl_weight)

    # Gentle depth darkening + warm amber/golden dusk tint
    darken = (0.94 - 0.18 * depth_t)[:, None, None]
    blended = blended * darken
    amber_rgb = np.array([232.0, 174.0, 96.0], dtype=np.float32)
    tint_factor = w_tint * (0.65 + 0.35 * (1.0 - depth_t))[:, None, None]
    blended = blended * (1.0 - tint_factor) + amber_rgb[None, None, :] * tint_factor

    # Add warm golden specular ripple glints along wave crests
    crest = np.sin(persp_wave[:, None] * 1.45 + p * math.tau * 2.0 + x_idx[None, :] * 0.008)
    crest_mask = np.clip((crest - 0.72) / 0.28, 0.0, 1.0)
    # Concentrate specular glints slightly toward center-right light column
    col_env = np.exp(-0.5 * ((x_idx / max(1.0, float(w)) - 0.54) / 0.26) ** 2)
    glint_strength = crest_mask * (0.28 + 0.52 * col_env[None, :]) * (0.85 - 0.45 * depth_t[:, None]) * min(1.2, 0.45 + 0.55 * r_str)
    gold_glint = np.array([242.0, 207.0, 120.0], dtype=np.float32)
    blended = blended * (1.0 - glint_strength[..., None] * 0.55) + gold_glint[None, None, :] * (glint_strength[..., None] * 0.55)

    # Soft waterline seam highlight
    seam_rows = min(3, water_h)
    blended[:seam_rows] = blended[:seam_rows] * 0.78 + np.array([235.0, 224.0, 198.0], dtype=np.float32) * 0.22

    out_arr = src_arr.copy()
    out_arr[water_y:h, :, :] = blended
    clamped = _clamp_warm_crayon_gamut_rgb(out_arr)
    out_img = Image.fromarray(clamped, mode="RGB")

    if has_alpha and alpha_band is not None:
        out_img = out_img.convert("RGBA")
        out_img.putalpha(alpha_band)
    return out_img


# ---------------------------------------------------------------------------
# 4. Multi-Plane Drifting Valley Mist (SVG)
# ---------------------------------------------------------------------------

def _mist_tone_colors(tone: str) -> Tuple[str, str, str]:
    """Return (far_color, mid_color, near_color) for a valley mist tone."""
    t = str(tone or "parchment_mist").strip().lower()
    if t == "dawn_ochre":
        return (
            WEATHER_PALETTE["dawn_ochre_mid"],
            WEATHER_PALETTE["dawn_ochre_light"],
            WEATHER_PALETTE["parchment_light"],
        )
    if t == "storm_slate":
        return (
            WEATHER_PALETTE["storm_slate_mist"],
            WEATHER_PALETTE["storm_slate_soft"],
            WEATHER_PALETTE["rain_near"],
        )
    if t == "twilight_plum":
        return (
            WEATHER_PALETTE["twilight_plum_mist"],
            WEATHER_PALETTE["twilight_rose_mist"],
            WEATHER_PALETTE["parchment_warm"],
        )
    if t == "river_ivory":
        return (
            WEATHER_PALETTE["parchment_warm"],
            WEATHER_PALETTE["river_ivory_mist"],
            WEATHER_PALETTE["parchment_light"],
        )
    # Default: parchment_mist
    return (
        WEATHER_PALETTE["parchment_warm"],
        WEATHER_PALETTE["parchment_mist"],
        WEATHER_PALETTE["parchment_light"],
    )


def render_valley_mist_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    layers: int = 3,
    density: float = 0.65,
    tone: str = "parchment_mist",
    uid: Optional[str] = None,
) -> str:
    """Render multi-plane drifting warm-parchment/ochre mountain & river valley
    mist banks as a strictly clipped SVG `<g>` layer.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    n_layers = _safe_int(layers, 3, 1, 8)
    dens = _safe_float(density, 0.65, 0.0, 1.0)
    u = _make_uid(uid, "mist")
    unit = min(w, h) / 720.0

    if dens <= 0.01:
        return f'<g id="{u}_empty"></g>'

    c_far, c_mid, c_near = _mist_tone_colors(tone)
    palette_cycle = (c_far, c_mid, c_near)

    parts: List[str] = [
        f'<g id="{u}_mist_root">',
        "<defs>",
        f'<clipPath id="{u}_mclip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
    ]
    for li in range(n_layers):
        col = palette_cycle[min(2, int(round(li * 2.0 / max(1, n_layers - 1))))]
        peak_op = min(0.74, dens * (0.34 + 0.14 * (li / max(1, n_layers - 1))))
        parts.append(
            f'<linearGradient id="{u}_mg{li}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="0.0"/>'
            f'<stop offset="32%" stop-color="{col}" stop-opacity="{_fmt(peak_op)}"/>'
            f'<stop offset="76%" stop-color="{col}" stop-opacity="{_fmt(peak_op * 0.72)}"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="0.0"/>'
            "</linearGradient>"
        )
    for pi, pcol in enumerate(palette_cycle):
        parts.append(
            f'<radialGradient id="{u}_mp{pi}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{pcol}" stop-opacity="0.58"/>'
            f'<stop offset="55%" stop-color="{pcol}" stop-opacity="0.28"/>'
            f'<stop offset="100%" stop-color="{pcol}" stop-opacity="0.0"/>'
            "</radialGradient>"
        )
    parts.append("</defs>")
    parts.append(f'<g clip-path="url(#{u}_mclip)">')

    for li in range(n_layers):
        lt = li / max(1.0, float(n_layers - 1)) if n_layers > 1 else 0.5
        base_y = h * (0.44 + 0.34 * lt)
        band_h = h * (0.20 + 0.10 * lt)
        # Parallax horizontal drift speed (far = gentle, near = faster)
        drift_dir = 1.0 if (li % 2 == 0) else -1.0
        drift_px = drift_dir * (p * w * (0.22 + 0.18 * lt))

        # Construct seamless billowing Bezier mist bank spanning -0.5w to +1.5w
        seg_count = 6
        span_w = w * 2.0
        seg_w = span_w / float(seg_count)
        start_x = -w * 0.5 + (drift_px % seg_w) - seg_w

        top_pts: List[Tuple[float, float]] = []
        for s in range(seg_count + 3):
            px = start_x + s * seg_w
            billow = (
                math.sin(s * 1.4 + li * 2.1 + p * math.tau) * 0.55
                + math.cos(s * 0.85 - li * 1.3) * 0.45
            )
            py = base_y - band_h * 0.45 + billow * (26.0 + 18.0 * lt) * unit
            top_pts.append((px, py))

        d_cmds: List[str] = [f"M {_fmt(top_pts[0][0])} {_fmt(base_y + band_h * 0.65)}"]
        d_cmds.append(f"L {_fmt(top_pts[0][0])} {_fmt(top_pts[0][1])}")
        for s in range(len(top_pts) - 1):
            x0, y0 = top_pts[s]
            x1, y1 = top_pts[s + 1]
            mx = (x0 + x1) * 0.5
            my = (y0 + y1) * 0.5
            d_cmds.append(f"Q {_fmt(x0)} {_fmt(y0)} {_fmt(mx)} {_fmt(my)}")
        d_cmds.append(f"L {_fmt(top_pts[-1][0])} {_fmt(base_y + band_h * 0.65)} Z")

        parts.append(f'<path d="{" ".join(d_cmds)}" fill="url(#{u}_mg{li})"/>')

        # Additional soft drifting elliptical vapor puffs for Ghibli painterly volume
        puff_idx = min(2, li % 3)
        for k in range(6):
            raw_x = (_hash_unit(li * 31 + k * 17 + 7) + drift_dir * p * (0.18 + 0.14 * lt)) % 1.30 - 0.15
            px = raw_x * w
            py = base_y + (_hash_unit(li * 19 + k * 23 + 3) - 0.5) * band_h * 0.55
            rx = (135.0 + 150.0 * _hash_unit(li * 41 + k * 13)) * unit
            ry = (36.0 + 38.0 * _hash_unit(li * 29 + k * 11)) * unit
            op = min(0.85, dens * (0.55 + 0.35 * _hash_unit(li * 13 + k * 7)))
            parts.append(
                f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="url(#{u}_mp{puff_idx})" opacity="{_fmt(op)}"/>'
            )

    parts.append("</g></g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 5. Scenic Architecture, Clouds, Canon Deity Integrator & Showcase Frame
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
    """Resolve and place a kit canon deity/hero cleanly without hard-failing if absent."""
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


def _render_clouds_and_sky_fx(
    w: float,
    h: float,
    unit: float,
    p: float,
    spec: WeatherPresetSpec,
    u: str,
) -> str:
    parts: List[str] = []

    # Subtle distant sun/moon orb for reflection or dawn moods
    if spec.mood_tag in ("reflection", "dawn"):
        sun_x = w * 0.56
        sun_y = h * (0.46 if spec.mood_tag == "reflection" else 0.42)
        parts.append(
            f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(96 * unit)}" '
            f'fill="{WEATHER_PALETTE["glint_gold"]}" opacity="0.24"/>'
            f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(44 * unit)}" '
            f'fill="{WEATHER_PALETTE["parchment_light"]}" opacity="0.72"/>'
        )

    # Storm sheet-lightning glow pulse (warm ivory-gold, never harsh pure white)
    if spec.has_lightning_flash:
        flash = max(0.0, math.sin(p * math.tau * 3.0) ** 6)
        if flash > 0.08:
            lx = w * 0.68
            ly = h * 0.18
            parts.append(
                f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(280 * unit)}" ry="{_fmt(130 * unit)}" '
                f'fill="{WEATHER_PALETTE["lightning_glow"]}" opacity="{_fmt(0.32 * flash)}"/>'
            )
            # Distant forked bolt behind clouds
            bolt = (
                f"M {_fmt(lx)} {_fmt(h * 0.04)} "
                f"L {_fmt(lx - 26 * unit)} {_fmt(h * 0.20)} "
                f"L {_fmt(lx + 12 * unit)} {_fmt(h * 0.25)} "
                f"L {_fmt(lx - 32 * unit)} {_fmt(h * 0.44)}"
            )
            parts.append(
                f'<path d="{bolt}" fill="none" stroke="{WEATHER_PALETTE["lightning_glow"]}" '
                f'stroke-width="{_fmt(7.5 * unit)}" stroke-linecap="round" stroke-linejoin="round" '
                f'opacity="{_fmt(0.45 * flash)}"/>'
            )
            parts.append(
                f'<path d="{bolt}" fill="none" stroke="{WEATHER_PALETTE["lightning_core"]}" '
                f'stroke-width="{_fmt(2.8 * unit)}" stroke-linecap="round" stroke-linejoin="round" '
                f'opacity="{_fmt(0.88 * flash)}"/>'
            )

    # Painterly Ghibli billowing monsoon/twilight cloud banks (soft radial gradients)
    if spec.cloud_cover > 0.1:
        parts.append(
            "<defs>"
            f'<radialGradient id="{u}_cldd" cx="50%" cy="46%" r="50%">'
            f'<stop offset="0%" stop-color="{WEATHER_PALETTE["cloud_dark"]}" stop-opacity="0.82"/>'
            f'<stop offset="65%" stop-color="{WEATHER_PALETTE["cloud_dark"]}" stop-opacity="0.46"/>'
            f'<stop offset="100%" stop-color="{WEATHER_PALETTE["cloud_dark"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
            f'<radialGradient id="{u}_cldm" cx="50%" cy="42%" r="50%">'
            f'<stop offset="0%" stop-color="{WEATHER_PALETTE["cloud_mid"]}" stop-opacity="0.76"/>'
            f'<stop offset="62%" stop-color="{WEATHER_PALETTE["cloud_mid"]}" stop-opacity="0.38"/>'
            f'<stop offset="100%" stop-color="{WEATHER_PALETTE["cloud_mid"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
            f'<radialGradient id="{u}_cldr" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{WEATHER_PALETTE["cloud_rim"]}" stop-opacity="0.36"/>'
            f'<stop offset="100%" stop-color="{WEATHER_PALETTE["cloud_rim"]}" stop-opacity="0.0"/>'
            "</radialGradient>"
            "</defs>"
        )
        cloud_n = max(4, int(round(10 * spec.cloud_cover)))
        drift = (p * w * 0.08)
        for i in range(cloud_n):
            cx = ((_hash_unit(i * 29 + 5) * 1.25 - 0.12) * w + drift) % (w * 1.25) - w * 0.12
            cy = h * (0.05 + 0.22 * _hash_unit(i * 43 + 11))
            rx = (150.0 + 165.0 * _hash_unit(i * 17 + 3)) * unit
            ry = (50.0 + 46.0 * _hash_unit(i * 37 + 7)) * unit
            grad_id = f"{u}_cldd" if (spec.has_lightning_flash or i % 3 == 0) else f"{u}_cldm"
            op = (0.55 + 0.36 * spec.cloud_cover) * (0.75 + 0.25 * _hash_unit(i * 19))
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="url(#{grad_id})" opacity="{_fmt(min(0.92, op))}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - ry * 0.18)}" '
                f'rx="{_fmt(rx * 0.72)}" ry="{_fmt(ry * 0.48)}" '
                f'fill="url(#{u}_cldr)" opacity="{_fmt(0.45 * spec.cloud_cover)}"/>'
            )
    return "".join(parts)


def _render_backdrop_landscape(
    w: float,
    h: float,
    unit: float,
    spec: WeatherPresetSpec,
    gy: float,
) -> str:
    """Render layered Himalayan ridges, temple ghat shikhara silhouettes, or wet courtyard."""
    parts: List[str] = []

    if spec.mood_tag == "mist":
        # Dramatic layered Himalayan peaks (Kailasa silhouette)
        far_ridge = (
            f"M 0 {_fmt(h * 0.62)} L {_fmt(w * 0.14)} {_fmt(h * 0.36)} "
            f"L {_fmt(w * 0.28)} {_fmt(h * 0.48)} L {_fmt(w * 0.48)} {_fmt(h * 0.22)} "
            f"L {_fmt(w * 0.64)} {_fmt(h * 0.40)} L {_fmt(w * 0.82)} {_fmt(h * 0.28)} "
            f"L {_fmt(w)} {_fmt(h * 0.54)} L {_fmt(w)} {_fmt(h)} L 0 {_fmt(h)} Z"
        )
        parts.append(f'<path d="{far_ridge}" fill="{WEATHER_PALETTE["mountain_far"]}" opacity="0.82"/>')
        # Warm snow cap on central Kailasa peak
        snow_cap = (
            f"M {_fmt(w * 0.48)} {_fmt(h * 0.22)} "
            f"L {_fmt(w * 0.42)} {_fmt(h * 0.33)} L {_fmt(w * 0.46)} {_fmt(h * 0.31)} "
            f"L {_fmt(w * 0.50)} {_fmt(h * 0.34)} L {_fmt(w * 0.54)} {_fmt(h * 0.31)} Z"
        )
        parts.append(f'<path d="{snow_cap}" fill="{WEATHER_PALETTE["snow_warm"]}" opacity="0.72"/>')
        mid_ridge = (
            f"M 0 {_fmt(h * 0.72)} Q {_fmt(w * 0.24)} {_fmt(h * 0.50)} {_fmt(w * 0.46)} {_fmt(h * 0.66)} "
            f"Q {_fmt(w * 0.74)} {_fmt(h * 0.48)} {_fmt(w)} {_fmt(h * 0.68)} L {_fmt(w)} {_fmt(h)} L 0 {_fmt(h)} Z"
        )
        parts.append(f'<path d="{mid_ridge}" fill="{WEATHER_PALETTE["mountain_mid"]}" opacity="0.90"/>')
        # Foreground rocky ledge for hero stance
        ledge = (
            f"M 0 {_fmt(gy)} L {_fmt(w * 0.44)} {_fmt(gy - 12 * unit)} "
            f"L {_fmt(w * 0.62)} {_fmt(gy + 16 * unit)} L {_fmt(w)} {_fmt(gy + 8 * unit)} "
            f"L {_fmt(w)} {_fmt(h)} L 0 {_fmt(h)} Z"
        )
        parts.append(
            f'<path d="{ledge}" fill="{spec.ground_color}" '
            f'stroke="{WEATHER_PALETTE["ink_sepia"]}" stroke-width="{_fmt(2.0 * unit)}"/>'
        )
    else:
        # Distant sacred temple ghat & shikhara skyline
        skyline_y = gy - 14.0 * unit
        shikhara = (
            f"M 0 {_fmt(skyline_y)} L {_fmt(w * 0.08)} {_fmt(skyline_y - 46 * unit)} "
            f"L {_fmt(w * 0.13)} {_fmt(skyline_y - 110 * unit)} L {_fmt(w * 0.18)} {_fmt(skyline_y - 46 * unit)} "
            f"L {_fmt(w * 0.26)} {_fmt(skyline_y - 24 * unit)} L {_fmt(w * 0.35)} {_fmt(skyline_y)} "
            f"L {_fmt(w * 0.68)} {_fmt(skyline_y)} L {_fmt(w * 0.74)} {_fmt(skyline_y - 52 * unit)} "
            f"L {_fmt(w * 0.80)} {_fmt(skyline_y - 126 * unit)} L {_fmt(w * 0.86)} {_fmt(skyline_y - 52 * unit)} "
            f"L {_fmt(w * 0.94)} {_fmt(skyline_y - 22 * unit)} L {_fmt(w)} {_fmt(skyline_y)} "
            f"L {_fmt(w)} {_fmt(gy + 8 * unit)} L 0 {_fmt(gy + 8 * unit)} Z"
        )
        parts.append(f'<path d="{shikhara}" fill="{WEATHER_PALETTE["ink_indigo"]}" opacity="0.54"/>')

        #Lush wet monsoon foliage framing left/right edges
        for fx, fy, rx, ry in (
            (0.05, 0.56, 92, 62),
            (0.12, 0.62, 74, 48),
            (0.95, 0.54, 96, 66),
            (0.88, 0.62, 72, 46),
        ):
            parts.append(
                f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" '
                f'rx="{_fmt(rx * unit)}" ry="{_fmt(ry * unit)}" '
                f'fill="{WEATHER_PALETTE["foliage_deep"]}" opacity="0.82"/>'
            )

        if not spec.has_water_reflection:
            # Wet sandstone courtyard / temple ghat floor
            parts.append(
                f'<rect x="0" y="{_fmt(gy)}" width="{_fmt(w)}" height="{_fmt(h - gy)}" '
                f'fill="{spec.ground_color}" stroke="{WEATHER_PALETTE["ink_sepia"]}" '
                f'stroke-width="{_fmt(2.0 * unit)}"/>'
            )
            # Perspective stone flagstone seams
            for s in range(1, 6):
                sx = w * (s / 6.0)
                parts.append(
                    f'<line x1="{_fmt(sx)}" y1="{_fmt(gy)}" '
                    f'x2="{_fmt(sx + (sx - w * 0.5) * 0.32)}" y2="{_fmt(h)}" '
                    f'stroke="{spec.ground_shadow}" stroke-width="{_fmt(1.6 * unit)}" opacity="0.55"/>'
                )
            # Wet puddle sheen ovals on courtyard floor
            if spec.puddle_sheen:
                for px, py, prx, pry in (
                    (0.22, 0.83, 145, 22),
                    (0.62, 0.80, 175, 26),
                    (0.78, 0.90, 140, 20),
                    (0.38, 0.92, 160, 22),
                ):
                    parts.append(
                        f'<ellipse cx="{_fmt(w * px)}" cy="{_fmt(h * py)}" '
                        f'rx="{_fmt(prx * unit)}" ry="{_fmt(pry * unit)}" '
                        f'fill="{WEATHER_PALETTE["puddle_base"]}" opacity="0.55"/>'
                    )
                    parts.append(
                        f'<ellipse cx="{_fmt(w * px)}" cy="{_fmt(h * py - 2 * unit)}" '
                        f'rx="{_fmt(prx * 0.72 * unit)}" ry="{_fmt(pry * 0.52 * unit)}" '
                        f'fill="{WEATHER_PALETTE["puddle_sheen"]}" opacity="0.28"/>'
                    )
        else:
            # Stepped sandstone ghat pier on the left for the deity above the river
            pier = (
                f"M 0 {_fmt(gy - 18 * unit)} L {_fmt(w * 0.36)} {_fmt(gy - 18 * unit)} "
                f"L {_fmt(w * 0.31)} {_fmt(gy + 22 * unit)} L 0 {_fmt(gy + 22 * unit)} Z"
            )
            parts.append(
                f'<path d="{pier}" fill="{WEATHER_PALETTE["sandstone_mid"]}" '
                f'stroke="{WEATHER_PALETTE["ink_sepia"]}" stroke-width="{_fmt(2.0 * unit)}"/>'
            )
            # Warm glowing riverfront diyas along the ghat edge
            for dx_f in (0.12, 0.24, 0.32):
                dx = w * dx_f
                dy = gy - 20 * unit
                parts.append(
                    f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(14 * unit)}" '
                    f'fill="{WEATHER_PALETTE["diya_glow"]}" opacity="0.34"/>'
                    f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(5.0 * unit)}" '
                    f'fill="{WEATHER_PALETTE["diya_flame"]}" opacity="0.92"/>'
                )

    return "".join(parts)


def _crayon_grain_overlay(w: float, h: float, u: str, p: float, opacity: float = 0.09) -> str:
    """Subtle warm grainy Shin-chan crayon paper texture overlay."""
    parts: List[str] = [f'<g id="{u}_grain" opacity="{_fmt(opacity)}">']
    for i in range(42):
        gx = _hash_unit(i * 47 + 13) * w
        gy = _hash_unit(i * 61 + 29) * h
        gw = 18.0 + 38.0 * _hash_unit(i * 23 + 5)
        gh = 1.4 + 2.2 * _hash_unit(i * 31 + 7)
        col = WEATHER_PALETTE["parchment_warm"] if (i % 2 == 0) else WEATHER_PALETTE["shadow_warm"]
        parts.append(
            f'<rect x="{_fmt(gx)}" y="{_fmt(gy)}" width="{_fmt(gw)}" height="{_fmt(gh)}" '
            f'rx="1" fill="{col}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def weather_water_showcase_frame(
    preset: str = "shravan_monsoon_rain",
    canon: str = "shiva",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#e8dec6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG showcase frame demonstrating
    monsoon rain, puddle splash rings, river reflections, and valley mist.

    Always embeds `crayon_human.DEFS` inside `<defs>` so `#crayon` never dangles.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase, 0.5)
    vw = _norm_view(view, "3/4")
    bg_hex = _safe_hex(bg, WEATHER_PALETTE["parchment_bg"])
    u = _make_uid(uid, "wws")
    unit = min(w, h) / 720.0

    key = str(preset or "shravan_monsoon_rain").strip().lower()
    spec = WEATHER_PRESETS.get(key) or WEATHER_PRESETS.get("shravan_monsoon_rain")
    if spec is None:
        spec = _DEFAULT_PRESET_LIST[0]

    gy = h * spec.water_y_ratio
    crayon_defs = _get_crayon_defs()

    layers: List[str] = []

    # 1) Sky gradient + clouds + sun/lightning
    layers.append(
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="{bg_hex}"/>'
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="url(#{u}_sky)"/>'
    )
    layers.append(_render_clouds_and_sky_fx(w, h, unit, p, spec, u))

    # 2) Distant landscape / ghat / mountains
    layers.append(_render_backdrop_landscape(w, h, unit, spec, gy))

    # 3) Mid-ground valley mist behind hero for atmospheric depth
    if spec.mist_layers > 0 and spec.mist_density > 0.02:
        bg_mist_layers = max(1, spec.mist_layers - (1 if spec.mist_layers >= 3 else 0))
        layers.append(
            render_valley_mist_svg(
                width=w_int,
                height=h_int,
                phase=p,
                layers=bg_mist_layers,
                density=spec.mist_density * 0.85,
                tone=spec.mist_tone,
                uid=f"{u}_bmist",
            )
        )

    # 4) Water reflection plane (for river presets)
    if spec.has_water_reflection:
        layers.append(
            render_water_reflection_svg(
                width=w_int,
                height=h_int,
                phase=p,
                water_y=gy,
                sky_mood=spec.sky_mood,
                ripple_amp=spec.ripple_amp,
                uid=f"{u}_wref",
            )
        )

    # 5) Canon deity figure + grounded warm contact shadow
    cx_frac = 0.22 if spec.has_water_reflection else (0.50 if vw == "front" else 0.44)
    if spec.has_water_reflection:
        fig_gy_frac = max(0.14, spec.water_y_ratio - 0.44)
        fig_scale_base = 0.26
        shadow_y = gy - 14.0 * unit
    elif spec.mood_tag == "mist":
        fig_gy_frac = max(0.20, spec.water_y_ratio - 0.42)
        fig_scale_base = 0.31
        shadow_y = gy + 24.0 * unit
    else:
        fig_gy_frac = max(0.20, min(0.42, spec.water_y_ratio - 0.34))
        fig_scale_base = 0.33
        shadow_y = gy + 44.0 * unit
    em = "fierce" if spec.has_lightning_flash else "serene"

    # Ground contact shadow oval under figure feet
    layers.append(
        f'<ellipse cx="{_fmt(w * cx_frac)}" cy="{_fmt(shadow_y)}" '
        f'rx="{_fmt(52 * unit)}" ry="{_fmt(10 * unit)}" '
        f'fill="{WEATHER_PALETTE["ink_sepia"]}" opacity="0.34"/>'
    )
    fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_frac, fig_gy_frac, fig_scale_base, em, u)
    if fig_svg:
        layers.append(fig_svg)

    # 6) Foreground monsoon rain & puddle splash rings
    if spec.rain_intensity > 0.01:
        layers.append(
            render_monsoon_rain_svg(
                width=w_int,
                height=h_int,
                phase=p,
                wind_deg=spec.wind_deg,
                intensity=spec.rain_intensity,
                view=vw,
                include_splashes=spec.include_splashes,
                ground_y=gy,
                uid=f"{u}_rain",
            )
        )

    # 7) Foreground delicate mist wisp (for dense mist or squall presets)
    if spec.mist_layers >= 3 and spec.mist_density > 0.35:
        layers.append(
            render_valley_mist_svg(
                width=w_int,
                height=h_int,
                phase=(p + 0.33) % 1.0,
                layers=1,
                density=spec.mist_density * 0.48,
                tone=spec.mist_tone,
                uid=f"{u}_fmist",
            )
        )

    # 8) Subtle warm crayon grain overlay
    layers.append(_crayon_grain_overlay(w, h, u, p, opacity=0.09))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w_int} {h_int}" width="{w_int}" height="{h_int}" id="{u}_svg">'
        f"<defs>"
        f"{crayon_defs}"
        f'<clipPath id="{u}_vclip"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.sky_top}"/>'
        f'<stop offset="56%" stop-color="{spec.sky_mid}"/>'
        f'<stop offset="100%" stop-color="{spec.sky_bot}"/>'
        f"</linearGradient>"
        f"</defs>"
        f'<g clip-path="url(#{u}_vclip)">'
        f'{"".join(layers)}'
        f"</g>"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# Complete Usage Notes & Extension Guide
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_weather_water_physics",
    "version": __version__,
    "palette_contract": (
        "Strictly warm grainy Crayon Shin-chan / Indian storybook palette: zero pure dark "
        "zero-hex, zero pure white, zero neon RGB, zero cold cyan (175-205 deg S>0.55). "
        "Monsoon rain and splash rings use warm slate-ivory (#6c7e8c, #a8b2b6, #ebe6d4); "
        "water reflections and valley mist use warm ochre, parchment, plum, and honey-gold."
    ),
    "when_to_use": [
        "Indian monsoon storytelling (Shravan downpours, exile forest rains, Krishna birth night storm, sacred temple courtyard drizzle) requiring 3-depth-plane rain and puddle crown splashes.",
        "Sacred riverbanks (Sarayu, Ganga, Yamuna) and lotus ponds needing shimmering horizontally-displaced deity/temple reflections via SVG and PIL post-processing.",
        "Himalayan / Mount Kailasa valleys and dawn ashram establishing shots needing multi-plane parallax-drifting warm parchment and ochre mist banks.",
        "Dramatic cloudburst or divine storm squalls with wind-whipped steep rain and warm-gold sheet lightning.",
    ],
    "avoid_when": [
        "Indoor closed garbhagriha sanctum close-ups where exterior rain streaks or valley mist would contradict the enclosed architecture.",
        "Cosmic Vaikuntha / outer-space starfield shots where terrestrial puddles, rain gravity, or horizon waterlines break spatial scale.",
        "Ultra-fast 1-2 frame impact smear cuts where fine puddle splash rings cannot read.",
    ],
    "how_to_extend": (
        "Instantiate a custom WeatherPresetSpec(...) and call register_weather_preset(spec, overwrite=False) "
        "to add regional weather moods (e.g., 'varanasi_winter_fog', 'kurukshetra_dust_squall', "
        "'kerala_monsoon_backwaters'). Use unregister_weather_preset(name) to clean up temporary presets "
        "and list_weather_presets() to inspect active presets. Combine render_monsoon_rain_svg(), "
        "render_water_reflection_svg(), and render_valley_mist_svg() inside any scene_composer SVG, "
        "then pass the rasterized PIL frame through apply_water_reflection_pil() for live river reflections."
    ),
    "recommended_views": {
        "shravan_monsoon_rain": ["front", "3/4", "side"],
        "sarayu_river_reflection": ["front", "3/4", "side"],
        "himalayan_valley_mist": ["front", "3/4", "side"],
        "sacred_storm_squall": ["front", "3/4", "side"],
        "dawn_dew_drizzle": ["front", "3/4", "side"],
    },
    "recommended_sfx": {
        "shravan_monsoon_rain": ["monsoon_rain_steady", "impact_thunder_thump", "temple_bell_ghanta"],
        "sarayu_river_reflection": ["petal_wind_chime", "temple_bell_ghanta", "shankha_conch_blow"],
        "himalayan_valley_mist": ["mountain_wind_gust", "petal_wind_chime", "shankha_conch_blow"],
        "sacred_storm_squall": ["monsoon_rain_steady", "vajra_lightning_crack", "impact_thunder_thump"],
        "dawn_dew_drizzle": ["monsoon_rain_steady", "petal_wind_chime", "temple_bell_ghanta"],
    },
    "presets": {spec.name: spec.description for spec in _DEFAULT_PRESET_LIST},
    "functions": [
        "register_weather_preset",
        "unregister_weather_preset",
        "list_weather_presets",
        "render_monsoon_rain_svg",
        "render_water_reflection_svg",
        "apply_water_reflection_pil",
        "render_valley_mist_svg",
        "weather_water_showcase_frame",
    ],
}
