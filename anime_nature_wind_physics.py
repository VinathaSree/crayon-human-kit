"""Anime Nature Wind, Swaying Grass, Temple Banners, Komorebi & Water Caustics.

Reusable, extensible warm-crayon nature physics renderer for Indian mythology
2D/2.5D anime scenes inspired by Studio Ghibli and Kyoto Animation craft:

- Coupled traveling-wave wind field (`WindFieldSpec` / `NatureWindPreset`)
- Multi-layer swaying meadow grass & wildflowers (`render_wind_grass_svg`)
- Fluttering saffron/crimson temple *dhvaja* flags & *torana* pennants with
  golden *zari* trim and traveling cloth-wave phase lag (`render_temple_banners_svg`)
- Softly shifting *komorebi* dappled sunlight patches filtering through
  ashoka, banyan, kadamba, or pine leaves (`render_komorebi_dapple_svg`)
- Shimmering warm-gold & sage-jade river/pond caustic light-net ripples with
  zero cold cyan (`render_water_caustics_svg`)
- Full standalone showcase frame (`nature_wind_showcase_frame`) with
  `crayon_human.DEFS` embedded cleanly inside `<defs>` so `#crayon` never dangles.

Strictly obeys the warm grainy Shin-chan crayon palette contract:
- Zero pure black, zero pure white, zero neon RGB, zero cold cyan.
- Full NaN/Inf safety, automatic unique SVG IDs when `uid=None`, XML-escaped
  labels, and strict viewBox clipping.
"""

from __future__ import annotations

import html
import itertools
import math
import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

__version__ = "60.0.0"

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

# Strict warm Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon, 0 cold cyan)
NATURE_PALETTE: Dict[str, str] = {
    # Warm inks & shadows
    "ink_sepia": "#3a2a1e",
    "ink_umber": "#4d3828",
    "ink_soft": "#634b39",
    "shadow_warm": "#524030",
    # Parchment & warm sunlit highlights (never pure white)
    "parchment_bg": "#f4ead6",
    "ivory_warm": "#faf2dc",
    "cream_sun": "#f6e7be",
    "komorebi_ivory": "#faf2dc",
    "komorebi_gold": "#f4cf6a",
    "komorebi_amber": "#ebc059",
    # Meadow grass & forest foliage (warm olive, moss, sage-meadow)
    "grass_deep": "#3d572d",
    "grass_mid": "#55743c",
    "grass_sun": "#73924a",
    "grass_tip": "#94ae5e",
    "grass_dry": "#b5a054",
    "grass_ochre": "#c8ae62",
    "canopy_deep": "#2f4726",
    "canopy_mid": "#466334",
    "canopy_leaf": "#617f42",
    # Wildflowers & petals
    "flower_marigold": "#e3922b",
    "flower_crimson": "#c94935",
    "flower_lotus": "#de7d78",
    "flower_jasmine": "#f5ecd3",
    # Temple banners (dhvaja & torana) + golden zari
    "saffron_rich": "#d96a26",
    "saffron_bright": "#e68532",
    "saffron_shade": "#ad4b1a",
    "crimson_temple": "#b83827",
    "crimson_shade": "#8c271b",
    "zari_gold": "#e8b948",
    "zari_highlight": "#f5d473",
    "wood_pole": "#6b472d",
    "wood_highlight": "#8c613e",
    "brass_finial": "#d9a63c",
    # Sacred water & warm caustics (sage-jade H~155-166, S<=0.35; ZERO cold cyan)
    "water_deep": "#3c5e50",
    "water_mid": "#527866",
    "water_shallow": "#6e917b",
    "water_sheen": "#8aa892",
    "caustic_gold": "#f4cf6a",
    "caustic_ivory": "#faf2dc",
    "caustic_jade": "#a3bfa4",
    # Stone & architecture
    "stone_sand": "#cbb58e",
    "stone_warm": "#b09670",
    "stone_shade": "#8a7052",
    "terracotta": "#b86843",
}

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------------------------------------------------------------------------
# Safety & Formatting Helpers
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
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


def _safe_int(val: Any, default: int, lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    f = _safe_float(val, float(default))
    i = int(round(f))
    if lo is not None and i < lo:
        i = lo
    if hi is not None and i > hi:
        i = hi
    return i


def _safe_dim(val: Any, default: float = 1280.0) -> float:
    return _safe_float(val, default, lo=64.0, hi=8192.0)


def _safe_phase(val: Any, default: float = 0.0) -> float:
    f = _safe_float(val, default)
    return f % 1.0


def _norm_view(view: Any, default: str = "3/4") -> str:
    s = str(view or default).strip().lower()
    if s in ("front", "f", "0"):
        return "front"
    if s in ("side", "profile", "s", "90"):
        return "side"
    if s in ("3/4", "three_quarter", "three-quarter", "3_4", "45"):
        return "3/4"
    return default


def _safe_hex(color: Any, fallback: str) -> str:
    if isinstance(color, str):
        c = color.strip()
        if _HEX_RE.match(c):
            r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
            if max(r, g, b) <= 12 or min(r, g, b) >= 252:
                return fallback
            mx, mn = max(r, g, b) / 255.0, min(r, g, b) / 255.0
            d = mx - mn
            sat = 0.0 if mx == 0.0 else d / mx
            if sat >= 0.96 and mx >= 0.96:
                return fallback
            if d > 1e-6:
                if mx == r / 255.0:
                    hue = (60.0 * (((g - b) / 255.0) / d)) % 360.0
                elif mx == g / 255.0:
                    hue = 60.0 * (((b - r) / 255.0) / d + 2.0)
                else:
                    hue = 60.0 * (((r - g) / 255.0) / d + 4.0)
                if 175.0 <= hue <= 205.0 and sat > 0.55:
                    return fallback
            return c
    return fallback


def _xml_escape(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def _make_uid(uid: Optional[str], prefix: str = "nw") -> str:
    if uid is not None and str(uid).strip():
        cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", str(uid).strip())
        if cleaned and cleaned[0].isdigit():
            cleaned = f"{prefix}_{cleaned}"
        return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _fmt(val: float) -> str:
    if not math.isfinite(val):
        return "0.0"
    return f"{val:.2f}"


def _hash01(seed: int) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453123
    return x - math.floor(x)


def _get_crayon_defs() -> str:
    """Safely load crayon_human.DEFS so `#crayon` filter never dangles."""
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
# Typed Dataclasses & Extensible Preset Registry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WindFieldSpec:
    """Coupled physical parameters for a traveling anime wind field."""

    base_speed: float = 0.45        # Steady horizontal drift (0.0 .. 1.5)
    gust_strength: float = 0.35     # Traveling gust wave amplitude (0.0 .. 1.2)
    gust_frequency: float = 1.0     # Cycles per unit phase (0.5 .. 4.0)
    wave_length: float = 0.42       # Spatial gust wavelength as fraction of width
    wind_angle_deg: float = 18.0    # Positive blows left-to-right, negative right-to-left
    turbulence: float = 0.22        # High-frequency flutter & micro-eddy factor (0.0 .. 1.0)
    directional_bias: float = 1.0   # +1.0 blows right, -1.0 blows left

    def __post_init__(self) -> None:
        object.__setattr__(self, "base_speed", _safe_float(self.base_speed, 0.45, lo=0.0, hi=2.0))
        object.__setattr__(self, "gust_strength", _safe_float(self.gust_strength, 0.35, lo=0.0, hi=2.0))
        object.__setattr__(self, "gust_frequency", _safe_float(self.gust_frequency, 1.0, lo=0.25, hi=6.0))
        object.__setattr__(self, "wave_length", _safe_float(self.wave_length, 0.42, lo=0.12, hi=2.0))
        object.__setattr__(self, "wind_angle_deg", _safe_float(self.wind_angle_deg, 18.0, lo=-80.0, hi=80.0))
        object.__setattr__(self, "turbulence", _safe_float(self.turbulence, 0.22, lo=0.0, hi=1.5))
        db = _safe_float(self.directional_bias, 1.0, lo=-1.0, hi=1.0)
        object.__setattr__(self, "directional_bias", 1.0 if db >= 0.0 else -1.0)

    def sample(self, x_norm: float, phase: float, height_factor: float = 1.0) -> Tuple[float, float]:
        """Return (horizontal_deflection, vertical_lift) at normalized x and phase."""
        xn = _safe_float(x_norm, 0.5, lo=-0.5, hi=1.5)
        ph = _safe_phase(phase, 0.0)
        hf = _safe_float(height_factor, 1.0, lo=0.0, hi=2.5)
        bias = 1.0 if self.directional_bias >= 0 else -1.0
        wl = max(0.12, _safe_float(self.wave_length, 0.42))
        freq = max(0.25, _safe_float(self.gust_frequency, 1.0))

        # Traveling sinusoidal gust wavefront + harmonic flutter
        tau = 2.0 * math.pi
        wave_arg = (xn / wl) * tau - ph * freq * tau * bias
        gust = 0.5 + 0.5 * math.sin(wave_arg)
        gust_sharp = gust * gust  # Ghibli-style surging gust crest
        eddy = math.sin(wave_arg * 2.3 + xn * 9.7) * self.turbulence * 0.35

        horiz = bias * (self.base_speed + self.gust_strength * gust_sharp + eddy) * hf
        vert = (math.cos(wave_arg * 1.5 + xn * 5.0) * 0.14 * self.gust_strength - abs(horiz) * 0.18) * hf
        return horiz, vert


@dataclass(frozen=True)
class NatureWindPreset:
    """Complete scene & physics preset coupling wind, grass, banners, komorebi, and caustics."""

    name: str
    label: str
    mood_tag: str
    wind: WindFieldSpec
    sky_top: str
    sky_mid: str
    sky_bot: str
    ground_base: str
    ground_shadow: str
    grass_layers: int = 3
    grass_density: float = 0.78
    grass_palette: Tuple[str, str, str, str] = (
        "#3d572d",
        "#55743c",
        "#73924a",
        "#94ae5e",
    )
    has_wildflowers: bool = True
    banner_style: str = "dhvaja"  # "dhvaja", "torana", "both", "war_pennant", "none"
    banner_count: int = 2
    banner_primary: str = "#d96a26"
    banner_secondary: str = "#b83827"
    komorebi_intensity: float = 0.28  # Strictly silhouette-safe (<= 0.35)
    komorebi_leaf_type: str = "ashoka"  # "ashoka", "banyan", "kadamba", "pine"
    has_water_caustics: bool = False
    water_y_ratio: float = 0.68
    caustic_intensity: float = 0.65
    floating_petals: int = 12
    default_canon: str = "rama"
    recommended_sfx: Tuple[str, ...] = ("petal_wind_chime", "temple_bell_ghanta")


_BUILTIN_PRESET_LIST: Tuple[NatureWindPreset, ...] = (
    NatureWindPreset(
        name="vrindavan_meadow_breeze",
        label="Vrindavan Meadow Breeze",
        mood_tag="pastoral_serene",
        wind=WindFieldSpec(
            base_speed=0.38,
            gust_strength=0.34,
            gust_frequency=1.0,
            wave_length=0.46,
            wind_angle_deg=14.0,
            turbulence=0.18,
            directional_bias=1.0,
        ),
        sky_top="#d9c698",
        sky_mid="#ede0be",
        sky_bot="#f7ecd2",
        ground_base="#869e56",
        ground_shadow="#5b7338",
        grass_layers=3,
        grass_density=0.88,
        grass_palette=("#476632", "#608242", "#7da052", "#a2bd6a"),
        has_wildflowers=True,
        banner_style="torana",
        banner_count=1,
        banner_primary="#e68532",
        banner_secondary="#d96a26",
        komorebi_intensity=0.24,
        komorebi_leaf_type="kadamba",
        has_water_caustics=False,
        water_y_ratio=0.72,
        caustic_intensity=0.0,
        floating_petals=16,
        default_canon="krishna",
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta"),
    ),
    NatureWindPreset(
        name="dandaka_forest_komorebi",
        label="Dandaka Forest Komorebi",
        mood_tag="forest_dapple",
        wind=WindFieldSpec(
            base_speed=0.32,
            gust_strength=0.28,
            gust_frequency=1.0,
            wave_length=0.50,
            wind_angle_deg=12.0,
            turbulence=0.20,
            directional_bias=1.0,
        ),
        sky_top="#8ea36d",
        sky_mid="#c4cc92",
        sky_bot="#ebe2bc",
        ground_base="#6a7f42",
        ground_shadow="#44572a",
        grass_layers=3,
        grass_density=0.82,
        grass_palette=("#344c26", "#4b6935", "#688746", "#8ea85c"),
        has_wildflowers=True,
        banner_style="dhvaja",
        banner_count=1,
        banner_primary="#d96a26",
        banner_secondary="#c44b2b",
        komorebi_intensity=0.33,
        komorebi_leaf_type="banyan",
        has_water_caustics=False,
        water_y_ratio=0.70,
        caustic_intensity=0.0,
        floating_petals=14,
        default_canon="rama",
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta"),
    ),
    NatureWindPreset(
        name="kurukshetra_war_gale",
        label="Kurukshetra War Gale",
        mood_tag="epic_gale",
        wind=WindFieldSpec(
            base_speed=0.92,
            gust_strength=0.78,
            gust_frequency=2.0,
            wave_length=0.32,
            wind_angle_deg=34.0,
            turbulence=0.48,
            directional_bias=1.0,
        ),
        sky_top="#9e6d4b",
        sky_mid="#cfa06e",
        sky_bot="#e8c793",
        ground_base="#a68d58",
        ground_shadow="#735d38",
        grass_layers=3,
        grass_density=0.76,
        grass_palette=("#6b5932", "#87743f", "#a6924f", "#c7b165"),
        has_wildflowers=False,
        banner_style="war_pennant",
        banner_count=3,
        banner_primary="#b83827",
        banner_secondary="#d96a26",
        komorebi_intensity=0.12,
        komorebi_leaf_type="ashoka",
        has_water_caustics=False,
        water_y_ratio=0.71,
        caustic_intensity=0.0,
        floating_petals=18,
        default_canon="arjuna",
        recommended_sfx=("shankha_conch_blow", "fire_whoosh_ignite", "chariot_hooves_rumble"),
    ),
    NatureWindPreset(
        name="sarayu_ghat_caustics",
        label="Sarayu Ghat Caustics",
        mood_tag="sacred_water",
        wind=WindFieldSpec(
            base_speed=0.40,
            gust_strength=0.30,
            gust_frequency=1.0,
            wave_length=0.45,
            wind_angle_deg=15.0,
            turbulence=0.22,
            directional_bias=1.0,
        ),
        sky_top="#c9a573",
        sky_mid="#e8cfa0",
        sky_bot="#f7e8c4",
        ground_base="#b89f76",
        ground_shadow="#856e4d",
        grass_layers=2,
        grass_density=0.58,
        grass_palette=("#3e5936", "#557548", "#71915b", "#92ad72"),
        has_wildflowers=True,
        banner_style="both",
        banner_count=2,
        banner_primary="#d96a26",
        banner_secondary="#b83827",
        komorebi_intensity=0.20,
        komorebi_leaf_type="ashoka",
        has_water_caustics=True,
        water_y_ratio=0.64,
        caustic_intensity=0.82,
        floating_petals=10,
        default_canon="rama",
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
    NatureWindPreset(
        name="himalayan_pine_gust",
        label="Himalayan Pine Gust",
        mood_tag="alpine_crisp",
        wind=WindFieldSpec(
            base_speed=0.68,
            gust_strength=0.54,
            gust_frequency=1.5,
            wave_length=0.36,
            wind_angle_deg=24.0,
            turbulence=0.34,
            directional_bias=-1.0,
        ),
        sky_top="#9ba896",
        sky_mid="#d4d2b4",
        sky_bot="#f2e4c4",
        ground_base="#7c8759",
        ground_shadow="#515c3b",
        grass_layers=3,
        grass_density=0.72,
        grass_palette=("#384d32", "#4e6944", "#6b8558", "#8ea372"),
        has_wildflowers=True,
        banner_style="dhvaja",
        banner_count=2,
        banner_primary="#e68532",
        banner_secondary="#c44b2b",
        komorebi_intensity=0.26,
        komorebi_leaf_type="pine",
        has_water_caustics=False,
        water_y_ratio=0.72,
        caustic_intensity=0.0,
        floating_petals=12,
        default_canon="shiva",
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
)

_BUILTIN_PRESET_NAMES: frozenset[str] = frozenset(p.name for p in _BUILTIN_PRESET_LIST)
WIND_PRESETS: Dict[str, NatureWindPreset] = {p.name: p for p in _BUILTIN_PRESET_LIST}


def list_wind_presets() -> List[str]:
    """Return all registered wind preset names in sorted order."""
    return sorted(WIND_PRESETS.keys())


def register_wind_preset(
    name: str,
    spec: NatureWindPreset,
    overwrite: bool = False,
) -> NatureWindPreset:
    """Register a custom `NatureWindPreset` in `WIND_PRESETS`.

    Protects built-in presets unless `overwrite=True` is explicitly passed.
    """
    key = str(name or "").strip().lower()
    if not key:
        raise ValueError("Preset name must be a non-empty string.")
    if not isinstance(spec, NatureWindPreset):
        raise TypeError("spec must be an instance of NatureWindPreset.")
    if key in WIND_PRESETS and not overwrite:
        raise ValueError(
            f"Preset '{key}' already exists. Pass overwrite=True to replace it."
        )
    # Clamp komorebi_intensity to silhouette-safe ceiling (<= 0.35)
    safe_komorebi = _safe_float(spec.komorebi_intensity, 0.25, lo=0.0, hi=0.35)
    stored = replace(spec, name=key, komorebi_intensity=safe_komorebi)
    WIND_PRESETS[key] = stored
    return stored


def unregister_wind_preset(name: str) -> bool:
    """Remove a custom preset from `WIND_PRESETS`. Built-in presets are protected."""
    key = str(name or "").strip().lower()
    if key in _BUILTIN_PRESET_NAMES:
        raise ValueError(f"Cannot unregister built-in preset '{key}'.")
    if key in WIND_PRESETS:
        del WIND_PRESETS[key]
        return True
    return False


# ---------------------------------------------------------------------------
# 1) Multi-Layer Swaying Grass & Wildflower Renderer
# ---------------------------------------------------------------------------

def render_wind_grass_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    wind: Optional[WindFieldSpec] = None,
    view: str = "3/4",
    ground_y: Optional[float] = None,
    layers: int = 3,
    density: float = 0.8,
    palette: Optional[Sequence[str]] = None,
    include_wildflowers: bool = True,
    layer_filter: str = "all",  # "all", "midground", "foreground"
    uid: Optional[str] = None,
) -> str:
    """Render multi-layer swaying meadow grass & wildflowers with traveling gust waves.

    Args:
        width, height: Canvas dimensions in pixels.
        phase: Looping animation phase in [0, 1).
        wind: Optional `WindFieldSpec` driving traveling sinusoidal gust wavefronts.
        view: Camera angle (`front`, `3/4`, `side`).
        ground_y: Horizon/ground line Y coordinate (defaults to 0.72 * height).
        layers: Number of depth bands (1..4).
        density: Blade density multiplier (0.2..1.5).
        palette: 4-color warm olive/meadow palette tuple from deep to sunlit tip.
        include_wildflowers: Whether to include marigold/lotus/jasmine flower heads.
        layer_filter: `"all"`, `"midground"`, or `"foreground"` for depth sandwiching.
        uid: Optional unique SVG ID prefix (auto-generated if None).
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    wf = wind if isinstance(wind, WindFieldSpec) else WindFieldSpec()
    gy = _safe_float(ground_y, h * 0.72, lo=h * 0.30, hi=h * 0.96)
    n_layers = _safe_int(layers, 3, lo=1, hi=4)
    dens = _safe_float(density, 0.8, lo=0.15, hi=1.6)
    u = _make_uid(uid, "grass")
    unit = min(w, h) / 720.0

    default_pal = (
        NATURE_PALETTE["grass_deep"],
        NATURE_PALETTE["grass_mid"],
        NATURE_PALETTE["grass_sun"],
        NATURE_PALETTE["grass_tip"],
    )
    if palette and len(palette) >= 4:
        pal = tuple(_safe_hex(palette[i], default_pal[i]) for i in range(4))
    else:
        pal = default_pal

    # View-aware perspective compression & shear
    view_shear = 0.72 if vw == "front" else (1.0 if vw == "3/4" else 1.24)
    ink = NATURE_PALETTE["ink_sepia"]
    parts: List[str] = [f'<g id="{u}_root">']

    # Determine which depth bands to render
    layer_indices = list(range(n_layers))
    if layer_filter == "midground":
        layer_indices = [i for i in layer_indices if i < max(1, n_layers - 1)]
    elif layer_filter == "foreground":
        layer_indices = [n_layers - 1]

    flower_colors = (
        NATURE_PALETTE["flower_marigold"],
        NATURE_PALETTE["flower_jasmine"],
        NATURE_PALETTE["flower_lotus"],
        NATURE_PALETTE["flower_crimson"],
    )

    for li in layer_indices:
        depth_t = li / max(1, n_layers - 1) if n_layers > 1 else 1.0
        # Back layers sit closer to gy; foreground layer sits along bottom frame
        band_y = gy + (h - gy) * (0.14 + 0.86 * (depth_t ** 1.15))
        blade_count = _safe_int((38 + 26 * (1.0 - depth_t * 0.35)) * dens, 44, lo=12, hi=110)
        base_h = (32.0 + 78.0 * (depth_t ** 1.25)) * unit
        base_w = (4.2 + 5.8 * depth_t) * unit
        stroke_w = (0.7 + 1.0 * depth_t) * unit
        fill_col = pal[min(3, li)]
        alt_col = pal[min(3, max(0, li + (1 if li < 3 else -1)))]
        band_opacity = 0.78 + 0.20 * depth_t

        parts.append(f'<g id="{u}_band_{li}" opacity="{_fmt(band_opacity)}">')

        # Soft meadow tuft ribbon underneath midground bands for Ghibli continuity
        if depth_t < 0.85:
            ribbon_pts: List[str] = [f"M {_fmt(-10 * unit)},{_fmt(band_y + 24 * unit)}"]
            segs = 18
            for s in range(segs + 1):
                sx = (s / segs) * w
                hx, _ = wf.sample(sx / w, p, height_factor=0.35 + 0.35 * depth_t)
                ry = band_y - (8.0 + 6.0 * math.sin(s * 1.4 + li * 2.1)) * unit + hx * 2.0 * unit
                ribbon_pts.append(f"L {_fmt(sx)},{_fmt(ry)}")
            ribbon_pts.append(f"L {_fmt(w + 10 * unit)},{_fmt(h + 10 * unit)}")
            ribbon_pts.append(f"L {_fmt(-10 * unit)},{_fmt(h + 10 * unit)} Z")
            parts.append(
                f'<path d="{" ".join(ribbon_pts)}" fill="{pal[max(0, li - 1)]}" '
                f'opacity="{_fmt(0.45 + 0.25 * depth_t)}"/>'
            )

        for bi in range(blade_count):
            seed = li * 1009 + bi * 37 + 17
            r1 = _hash01(seed)
            r2 = _hash01(seed + 11)
            r3 = _hash01(seed + 23)

            # In foreground, frame edges slightly denser so center hero feet stay legible
            x_frac = (bi + 0.25 + 0.5 * r1) / blade_count
            if depth_t > 0.85 and vw != "side":
                # Subtle push toward left/right foreground margins while keeping ground continuity
                dist_c = x_frac - 0.5
                if abs(dist_c) < 0.16:
                    bh_mod = 0.58 + 0.35 * r2
                else:
                    bh_mod = 0.88 + 0.42 * r2
            else:
                bh_mod = 0.72 + 0.56 * r2

            bx = x_frac * w
            by = band_y + (r3 - 0.35) * 26.0 * unit * (0.4 + 0.6 * depth_t)
            bh = base_h * bh_mod
            bw = base_w * (0.72 + 0.52 * r1)

            # Sample coupled traveling wind wavefront at blade position
            hx, hy = wf.sample(x_frac, p, height_factor=0.65 + 0.55 * depth_t)
            local_sway = hx * view_shear * bh * 0.78
            # Natural curved blade bend (mid-control point lags behind tip)
            lean_static = (r2 - 0.5) * 14.0 * unit
            tip_x = bx + lean_static + local_sway
            tip_y = by - bh + min(bh * 0.42, abs(local_sway) * 0.30) + hy * bh * 0.12
            mid_x = bx + lean_static * 0.45 + local_sway * 0.42
            mid_y = by - bh * 0.54

            bcol = fill_col if (bi % 3 != 0) else alt_col
            d_blade = (
                f"M {_fmt(bx - bw * 0.5)},{_fmt(by)} "
                f"Q {_fmt(mid_x - bw * 0.22)},{_fmt(mid_y)} {_fmt(tip_x)},{_fmt(tip_y)} "
                f"Q {_fmt(mid_x + bw * 0.28)},{_fmt(mid_y + bw * 0.35)} {_fmt(bx + bw * 0.5)},{_fmt(by)} Z"
            )
            stroke_attr = (
                f' stroke="{ink}" stroke-width="{_fmt(stroke_w)}" stroke-linejoin="round"'
                if depth_t > 0.55
                else ""
            )
            parts.append(f'<path d="{d_blade}" fill="{bcol}"{stroke_attr}/>')

            # Sunlit crayon highlight vein on tall foreground blades
            if depth_t > 0.75 and bi % 4 == 0:
                parts.append(
                    f'<path d="M {_fmt(bx)},{_fmt(by - bh * 0.12)} '
                    f'Q {_fmt(mid_x)},{_fmt(mid_y)} {_fmt(tip_x)},{_fmt(tip_y)}" '
                    f'fill="none" stroke="{NATURE_PALETTE["cream_sun"]}" '
                    f'stroke-width="{_fmt(0.8 * unit)}" opacity="0.32" stroke-linecap="round"/>'
                )

            # Swaying wildflower stems coupled to the exact same wind wavefront
            if include_wildflowers and depth_t >= 0.45 and (bi % 9 == 2):
                fcol = flower_colors[(bi + li) % len(flower_colors)]
                stem_tip_x = bx + lean_static * 0.6 + local_sway * 1.08
                stem_tip_y = tip_y - 5.0 * unit
                fr = (3.4 + 2.6 * depth_t) * unit
                parts.append(
                    f'<path d="M {_fmt(bx)},{_fmt(by)} '
                    f'Q {_fmt(mid_x)},{_fmt(mid_y)} {_fmt(stem_tip_x)},{_fmt(stem_tip_y)}" '
                    f'fill="none" stroke="{pal[0]}" stroke-width="{_fmt(1.3 * unit)}" stroke-linecap="round"/>'
                )
                # 4-petal warm crayon blossom
                for pk in range(4):
                    ang = (pk * math.pi * 0.5) + local_sway * 0.012 + r3 * 1.5
                    px = stem_tip_x + math.cos(ang) * fr * 0.75
                    py = stem_tip_y + math.sin(ang) * fr * 0.65
                    parts.append(
                        f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(fr * 0.58)}" '
                        f'fill="{fcol}" stroke="{ink}" stroke-width="{_fmt(0.55 * unit)}"/>'
                    )
                parts.append(
                    f'<circle cx="{_fmt(stem_tip_x)}" cy="{_fmt(stem_tip_y)}" '
                    f'r="{_fmt(fr * 0.36)}" fill="{NATURE_PALETTE["zari_gold"]}"/>'
                )

        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2) Fluttering Temple Dhvaja Flags & Hanging Torana Pennants
# ---------------------------------------------------------------------------

def _render_single_dhvaja(
    pole_x: float,
    pole_top_y: float,
    pole_bot_y: float,
    flag_len: float,
    flag_h: float,
    phase: float,
    wind: WindFieldSpec,
    primary_col: str,
    secondary_col: str,
    unit: float,
    is_war: bool,
    uid: str,
) -> str:
    """Render a vertical-pole saffron/crimson temple dhvaja with traveling cloth-wave lag."""
    ink = NATURE_PALETTE["ink_sepia"]
    zari = NATURE_PALETTE["zari_gold"]
    zari_hi = NATURE_PALETTE["zari_highlight"]
    wood = NATURE_PALETTE["wood_pole"]
    brass = NATURE_PALETTE["brass_finial"]

    bias = 1.0 if wind.directional_bias >= 0 else -1.0
    x_norm = _safe_float(pole_x / max(1.0, 1280.0 * unit), 0.5, lo=0.0, hi=1.0)
    hx, _ = wind.sample(x_norm, phase, height_factor=1.0)
    speed_mag = min(1.5, abs(hx) + wind.base_speed * 0.45)

    # Flag extends in wind direction; droops slightly when breeze is gentle
    droop_max = max(0.0, (0.68 - speed_mag * 0.55)) * flag_h * 0.75
    wave_amp = (6.0 + 14.0 * min(1.3, speed_mag)) * unit
    wave_cycles = 1.55 + 0.85 * min(1.2, speed_mag)
    tau = 2.0 * math.pi
    freq = max(1.0, round(wind.gust_frequency))

    segs = 14
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    zari_mid_pts: List[Tuple[float, float]] = []

    for i in range(segs + 1):
        s = i / segs
        # Progressive cloth-wave phase lag from pinned pole (s=0) to free tail (s=1)
        phi = tau * (phase * freq - s * wave_cycles)
        env = s ** 1.25  # zero motion at pole, full whip at tail
        dy_wave = math.sin(phi) * wave_amp * env + math.sin(phi * 2.1 + 0.7) * wave_amp * 0.22 * wind.turbulence * env
        dx_shorten = (1.0 - 0.08 * (1.0 - math.cos(phi)) * env)
        x_pt = pole_x + bias * (flag_len * s * dx_shorten)
        # Taper into traditional forked/swallowtail temple dhvaja
        taper = (1.0 - 0.68 * s) if not is_war else (1.0 - 0.52 * s)
        y_top = pole_top_y + 10.0 * unit + droop_max * (s ** 1.4) + dy_wave
        y_bot = y_top + flag_h * taper + math.cos(phi) * wave_amp * 0.18 * env
        top_pts.append((x_pt, y_top))
        bot_pts.append((x_pt, y_bot))
        zari_mid_pts.append((x_pt, y_top + (y_bot - y_top) * 0.5))

    # Forked swallowtail notch at free end
    tail_top = top_pts[-1]
    tail_bot = bot_pts[-1]
    notch_x = pole_x + bias * (flag_len * 0.84)
    notch_y = (tail_top[1] + tail_bot[1]) * 0.5

    # Build closed cloth path
    cloth_d = [f"M {_fmt(top_pts[0][0])},{_fmt(top_pts[0][1])}"]
    for pt in top_pts[1:]:
        cloth_d.append(f"L {_fmt(pt[0])},{_fmt(pt[1])}")
    cloth_d.append(f"L {_fmt(notch_x)},{_fmt(notch_y)}")
    for pt in reversed(bot_pts):
        cloth_d.append(f"L {_fmt(pt[0])},{_fmt(pt[1])}")
    cloth_d.append("Z")

    # Golden zari top & bottom border ribbons
    zari_top_d = "M " + " L ".join(f"{_fmt(x)},{_fmt(y + 3.2 * unit)}" for x, y in top_pts)
    zari_bot_d = "M " + " L ".join(f"{_fmt(x)},{_fmt(y - 3.2 * unit)}" for x, y in bot_pts)

    out: List[str] = [f'<g id="{uid}">']
    # Carved wooden/brass pole
    pole_w = (5.2 if is_war else 4.6) * unit
    out.append(
        f'<rect x="{_fmt(pole_x - pole_w * 0.5)}" y="{_fmt(pole_top_y)}" '
        f'width="{_fmt(pole_w)}" height="{_fmt(max(10.0, pole_bot_y - pole_top_y))}" '
        f'rx="{_fmt(pole_w * 0.4)}" fill="{wood}" stroke="{ink}" stroke-width="{_fmt(1.2 * unit)}"/>'
    )
    # Brass kalasha finial on top of pole
    out.append(
        f'<circle cx="{_fmt(pole_x)}" cy="{_fmt(pole_top_y)}" r="{_fmt(5.5 * unit)}" '
        f'fill="{brass}" stroke="{ink}" stroke-width="{_fmt(1.1 * unit)}"/>'
        f'<path d="M {_fmt(pole_x - 3.2 * unit)},{_fmt(pole_top_y - 4.5 * unit)} '
        f'L {_fmt(pole_x)},{_fmt(pole_top_y - 13.0 * unit)} '
        f'L {_fmt(pole_x + 3.2 * unit)},{_fmt(pole_top_y - 4.5 * unit)} Z" '
        f'fill="{zari_hi}" stroke="{ink}" stroke-width="{_fmt(1.0 * unit)}"/>'
    )

    # Main banner body
    out.append(
        f'<path d="{" ".join(cloth_d)}" fill="{primary_col}" '
        f'stroke="{ink}" stroke-width="{_fmt(1.5 * unit)}" stroke-linejoin="round"/>'
    )

    # Traveling fold-shading creases modulated by wave slope
    for k in (3, 7, 10):
        if k < len(top_pts) - 1:
            slope = top_pts[k + 1][1] - top_pts[k][1]
            shade_op = min(0.38, max(0.08, abs(slope) / max(1.0, 9.0 * unit)))
            shade_col = secondary_col if slope > 0 else zari_hi
            fx1, fy1 = top_pts[k]
            fx2, fy2 = bot_pts[k]
            out.append(
                f'<path d="M {_fmt(fx1)},{_fmt(fy1 + 2 * unit)} '
                f'Q {_fmt((fx1 + fx2) * 0.5 + bias * 4 * unit)},{_fmt((fy1 + fy2) * 0.5)} '
                f'{_fmt(fx2)},{_fmt(fy2 - 2 * unit)}" '
                f'fill="none" stroke="{shade_col}" stroke-width="{_fmt(4.2 * unit)}" '
                f'opacity="{_fmt(shade_op)}" stroke-linecap="round"/>'
            )

    # Sacred solar/lotus emblem near hoist (moves gently with s=0.22)
    em_x, em_y = zari_mid_pts[3]
    em_r = flag_h * 0.18
    out.append(
        f'<circle cx="{_fmt(em_x)}" cy="{_fmt(em_y)}" r="{_fmt(em_r)}" '
        f'fill="none" stroke="{zari_hi}" stroke-width="{_fmt(1.6 * unit)}" opacity="0.88"/>'
        f'<circle cx="{_fmt(em_x)}" cy="{_fmt(em_y)}" r="{_fmt(em_r * 0.42)}" '
        f'fill="{zari_hi}" opacity="0.88"/>'
    )

    # Golden zari trim lines & tassel dots at swallowtail tips
    out.append(
        f'<path d="{zari_top_d}" fill="none" stroke="{zari}" stroke-width="{_fmt(2.0 * unit)}" stroke-linecap="round"/>'
        f'<path d="{zari_bot_d}" fill="none" stroke="{zari}" stroke-width="{_fmt(2.0 * unit)}" stroke-linecap="round"/>'
        f'<circle cx="{_fmt(tail_top[0])}" cy="{_fmt(tail_top[1])}" r="{_fmt(2.6 * unit)}" fill="{zari_hi}" stroke="{ink}" stroke-width="{_fmt(0.7 * unit)}"/>'
        f'<circle cx="{_fmt(tail_bot[0])}" cy="{_fmt(tail_bot[1])}" r="{_fmt(2.6 * unit)}" fill="{zari_hi}" stroke="{ink}" stroke-width="{_fmt(0.7 * unit)}"/>'
    )

    # Secondary ribbon streamer on war pennants (smooth flowing curve)
    if is_war:
        r_pts: List[Tuple[float, float]] = []
        for i in range(17):
            s = i / 16.0
            phi = tau * (phase * freq - s * (wave_cycles + 0.35) - 0.18)
            rx = pole_x + bias * flag_len * 1.08 * s
            ry = pole_top_y + 12 * unit + math.sin(phi) * wave_amp * 0.58 * (s ** 1.25)
            r_pts.append((rx, ry))
        ribbon_d = f"M {_fmt(r_pts[0][0])},{_fmt(r_pts[0][1])} " + " ".join(
            f"L {_fmt(x)},{_fmt(y)}" for x, y in r_pts[1:]
        )
        out.append(
            f'<path d="{ribbon_d}" fill="none" stroke="{zari}" '
            f'stroke-width="{_fmt(2.4 * unit)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>'
        )

    out.append("</g>")
    return "".join(out)


def _render_torana_garland(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    sag: float,
    phase: float,
    wind: WindFieldSpec,
    primary_col: str,
    secondary_col: str,
    unit: float,
    uid: str,
) -> str:
    """Render a hanging festooned temple torana cord with fluttering zari-trimmed pennants."""
    ink = NATURE_PALETTE["ink_sepia"]
    zari = NATURE_PALETTE["zari_gold"]
    zari_hi = NATURE_PALETTE["zari_highlight"]
    tau = 2.0 * math.pi
    freq = max(1.0, round(wind.gust_frequency))
    bias = 1.0 if wind.directional_bias >= 0 else -1.0

    # Gentle catenary sway of the main cord
    cord_pts: List[Tuple[float, float]] = []
    n_pennants = 9
    for i in range(n_pennants + 2):
        t = i / (n_pennants + 1)
        cx = x0 + (x1 - x0) * t
        catenary = 4.0 * sag * t * (1.0 - t)
        wave = math.sin(tau * (phase * freq - t * 1.1)) * (2.5 + 4.0 * wind.gust_strength) * unit * (4.0 * t * (1.0 - t))
        cy = y0 + (y1 - y0) * t + catenary + wave
        cord_pts.append((cx, cy))

    cord_d = "M " + " L ".join(f"{_fmt(px)},{_fmt(py)}" for px, py in cord_pts)
    out: List[str] = [f'<g id="{uid}">']
    out.append(
        f'<path d="{cord_d}" fill="none" stroke="{NATURE_PALETTE["wood_pole"]}" '
        f'stroke-width="{_fmt(2.2 * unit)}" stroke-linecap="round"/>'
    )

    for i in range(1, n_pennants + 1):
        t = i / (n_pennants + 1)
        p_left = cord_pts[i - 1]
        p_mid = cord_pts[i]
        p_right = cord_pts[i + 1]
        ax = (p_left[0] + p_mid[0]) * 0.5
        ay = (p_left[1] + p_mid[1]) * 0.5
        bx = (p_mid[0] + p_right[0]) * 0.5
        by = (p_mid[1] + p_right[1]) * 0.5

        hx, _ = wind.sample(t, phase, height_factor=1.0)
        pennant_h = (32.0 + 10.0 * math.sin(t * math.pi)) * unit
        flutter = (hx * 28.0 + math.sin(tau * (phase * freq - t * 1.8) + i * 0.6) * 10.0 * (0.4 + wind.gust_strength)) * unit
        tip_x = p_mid[0] + flutter
        tip_y = p_mid[1] + pennant_h - min(pennant_h * 0.35, abs(flutter) * 0.25)

        col = primary_col if (i % 2 == 0) else secondary_col
        out.append(
            f'<path d="M {_fmt(ax)},{_fmt(ay)} Q {_fmt(p_mid[0] + flutter * 0.35)},{_fmt(p_mid[1] + pennant_h * 0.52)} '
            f'{_fmt(tip_x)},{_fmt(tip_y)} Q {_fmt(bx + flutter * 0.30)},{_fmt(by + pennant_h * 0.46)} '
            f'{_fmt(bx)},{_fmt(by)} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(1.15 * unit)}" stroke-linejoin="round"/>'
        )
        # Golden zari inner chevron + bead tassel at tip
        out.append(
            f'<path d="M {_fmt(ax + (bx - ax) * 0.22)},{_fmt(ay + 4 * unit)} '
            f'L {_fmt(tip_x - bias * 1.0 * unit)},{_fmt(tip_y - 6 * unit)} '
            f'L {_fmt(bx - (bx - ax) * 0.22)},{_fmt(by + 4 * unit)}" '
            f'fill="none" stroke="{zari}" stroke-width="{_fmt(1.3 * unit)}" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(tip_x)}" cy="{_fmt(tip_y + 2.2 * unit)}" r="{_fmt(2.4 * unit)}" '
            f'fill="{zari_hi}" stroke="{ink}" stroke-width="{_fmt(0.65 * unit)}"/>'
        )

    out.append("</g>")
    return "".join(out)


def render_temple_banners_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    wind: Optional[WindFieldSpec] = None,
    view: str = "3/4",
    style: str = "dhvaja",  # "dhvaja", "torana", "both", "war_pennant"
    count: int = 2,
    ground_y: Optional[float] = None,
    primary_color: str = "#d96a26",
    secondary_color: str = "#b83827",
    uid: Optional[str] = None,
) -> str:
    """Render fluttering saffron/crimson temple dhvaja flags and hanging torana pennants."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    wf = wind if isinstance(wind, WindFieldSpec) else WindFieldSpec()
    gy = _safe_float(ground_y, h * 0.72, lo=h * 0.35, hi=h * 0.95)
    n_banners = _safe_int(count, 2, lo=1, hi=5)
    st = str(style or "dhvaja").strip().lower()
    prim = _safe_hex(primary_color, NATURE_PALETTE["saffron_rich"])
    sec = _safe_hex(secondary_color, NATURE_PALETTE["crimson_temple"])
    u = _make_uid(uid, "banner")
    unit = min(w, h) / 720.0

    if st == "none":
        return f'<g id="{u}_empty"/>'

    parts: List[str] = [f'<g id="{u}_root">']

    # Hanging torana cloth garland across upper third
    if st in ("torana", "both"):
        if vw == "front":
            tx0, ty0, tx1, ty1 = w * 0.06, h * 0.08, w * 0.94, h * 0.08
            sag = 42.0 * unit
        elif vw == "side":
            tx0, ty0, tx1, ty1 = w * 0.04, h * 0.05, w * 0.78, h * 0.14
            sag = 34.0 * unit
        else:
            tx0, ty0, tx1, ty1 = w * 0.05, h * 0.06, w * 0.88, h * 0.11
            sag = 38.0 * unit
        parts.append(
            _render_torana_garland(
                tx0, ty0, tx1, ty1, sag, p, wf, prim, sec, unit, f"{u}_torana"
            )
        )

    # Vertical temple dhvaja / war pennant poles
    if st in ("dhvaja", "both", "war_pennant"):
        is_war = st == "war_pennant"
        if vw == "front":
            anchors = [(0.14, 0.24, 1.0), (0.86, 0.24, 1.0), (0.28, 0.32, 0.78), (0.72, 0.32, 0.78)]
        elif vw == "side":
            anchors = [(0.18, 0.20, 1.08), (0.68, 0.28, 0.86), (0.82, 0.34, 0.72), (0.34, 0.30, 0.80)]
        else:
            anchors = [(0.11, 0.22, 1.02), (0.78, 0.26, 0.88), (0.62, 0.32, 0.74), (0.28, 0.34, 0.72)]

        for idx in range(min(n_banners, len(anchors))):
            ax_f, top_f, sc = anchors[idx]
            px = w * ax_f
            ptop = h * top_f
            pbot = gy + 18.0 * unit
            flen = (145.0 if is_war else 125.0) * unit * sc
            fh = (56.0 if is_war else 50.0) * unit * sc
            c1 = prim if (idx % 2 == 0) else sec
            c2 = sec if (idx % 2 == 0) else prim
            # Slight phase offset per pole so flags feel alive rather than robotic
            parts.append(
                _render_single_dhvaja(
                    px, ptop, pbot, flen, fh, (p + idx * 0.17) % 1.0,
                    wf, c1, c2, unit, is_war, f"{u}_dhv_{idx}"
                )
            )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3) Ghibli Komorebi Sunlight Dapple Renderer
# ---------------------------------------------------------------------------

def render_komorebi_dapple_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    wind: Optional[WindFieldSpec] = None,
    view: str = "3/4",
    intensity: float = 0.28,
    leaf_type: str = "ashoka",  # "ashoka", "banyan", "kadamba", "pine"
    ground_y: Optional[float] = None,
    include_canopy: bool = True,
    uid: Optional[str] = None,
) -> str:
    """Render softly shifting Ghibli-style dappled sunlight (komorebi) patches.

    Strictly uses warm ivory/gold (`#faf2dc`, `#f4cf6a`) with silhouette-safe
    opacity clamped to `<= 0.35`.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    wf = wind if isinstance(wind, WindFieldSpec) else WindFieldSpec()
    # Hard silhouette-safe opacity ceiling <= 0.35
    inten = _safe_float(intensity, 0.28, lo=0.0, hi=0.35)
    gy = _safe_float(ground_y, h * 0.70, lo=h * 0.30, hi=h * 0.95)
    ltype = str(leaf_type or "ashoka").strip().lower()
    u = _make_uid(uid, "komo")
    unit = min(w, h) / 720.0

    if inten <= 0.005:
        return f'<g id="{u}_empty"/>'

    tau = 2.0 * math.pi
    freq = max(1.0, round(wf.gust_frequency))
    ivory = NATURE_PALETTE["komorebi_ivory"]
    gold = NATURE_PALETTE["komorebi_gold"]
    ink = NATURE_PALETTE["ink_sepia"]

    parts: List[str] = [f'<g id="{u}_root">']

    # 1) Soft diagonal sunlight shafts filtering from upper canopy (very low opacity <= 0.16)
    shaft_angle = 18.0 if vw == "front" else (26.0 if vw == "3/4" else 32.0)
    rad = math.radians(shaft_angle)
    shaft_op = min(0.16, inten * 0.48)
    for si in range(4):
        sx = w * (0.14 + si * 0.22)
        hx, _ = wf.sample(sx / w, p, height_factor=0.6)
        drift = hx * 26.0 * unit
        sw_top = (36.0 + 18.0 * (si % 2)) * unit
        sw_bot = sw_top * 2.2
        dx_bot = math.tan(rad) * (gy + 80.0 * unit)
        x1 = sx + drift
        x2 = sx + sw_top + drift
        x3 = sx + dx_bot + sw_bot + drift * 1.25
        x4 = sx + dx_bot + drift * 1.25
        pulse = 0.78 + 0.22 * math.sin(tau * (p * freq + si * 0.27))
        parts.append(
            f'<polygon points="{_fmt(x1)},0 {_fmt(x2)},0 {_fmt(x3)},{_fmt(h)} {_fmt(x4)},{_fmt(h)}" '
            f'fill="{gold}" opacity="{_fmt(shaft_op * pulse)}"/>'
        )

    # 2) Shifting elliptical/multi-lobed dappled sunlight patches on the ground & mid-foreground
    n_patches = 18
    for pi in range(n_patches):
        seed = pi * 61 + 13
        r1 = _hash01(seed)
        r2 = _hash01(seed + 7)
        r3 = _hash01(seed + 19)

        px_norm = 0.08 + 0.84 * r1
        py_frac = (gy / h) + (0.96 - gy / h) * (0.08 + 0.84 * r2)
        hx, hy = wf.sample(px_norm, p, height_factor=0.85)
        sway_x = hx * 22.0 * unit + math.sin(tau * (p * freq + r3)) * 8.0 * unit
        sway_y = hy * 10.0 * unit + math.cos(tau * (p * freq + r1)) * 4.0 * unit

        cx = px_norm * w + sway_x
        cy = py_frac * h + sway_y
        # Perspective foreshortening: patches nearer bottom are larger
        depth_scale = 0.55 + 0.85 * ((py_frac - gy / h) / max(0.1, 1.0 - gy / h))
        if ltype == "pine":
            rx = (20.0 + 16.0 * r3) * unit * depth_scale
            ry = rx * 0.28
        elif ltype == "banyan":
            rx = (34.0 + 24.0 * r3) * unit * depth_scale
            ry = rx * 0.36
        else:  # ashoka / kadamba
            rx = (26.0 + 20.0 * r3) * unit * depth_scale
            ry = rx * 0.34

        # Breathing opacity strictly <= inten (<= 0.35)
        breathe = 0.65 + 0.35 * math.sin(tau * (p * freq + r2 * 1.7))
        patch_op = min(0.35, inten * breathe)
        col_outer = gold if (pi % 2 == 0) else ivory
        rot = (r1 - 0.5) * 14.0
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(cx)} {_fmt(cy)})" '
            f'fill="{col_outer}" opacity="{_fmt(patch_op * 0.72)}"/>'
        )
        # Warm ivory inner core
        parts.append(
            f'<ellipse cx="{_fmt(cx + rx * 0.08)}" cy="{_fmt(cy - ry * 0.06)}" '
            f'rx="{_fmt(rx * 0.56)}" ry="{_fmt(ry * 0.52)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(cx)} {_fmt(cy)})" '
            f'fill="{ivory}" opacity="{_fmt(min(0.35, patch_op))}"/>'
        )

    # 3) Overhead swaying canopy branches/leaves framing top corners
    if include_canopy:
        canopy_anchors = [
            (0.0, 0.0, 1.0),
            (0.16, -0.02, 0.85),
            (1.0, 0.0, -1.0),
            (0.84, -0.02, -0.85),
        ]
        for ci, (ax_f, ay_f, dir_x) in enumerate(canopy_anchors):
            hx, hy = wf.sample(ax_f, p, height_factor=0.9)
            sway_deg = hx * 6.5 + math.sin(tau * (p * freq + ci * 0.31)) * 2.2
            bx = ax_f * w
            by = ay_f * h
            parts.append(
                f'<g transform="translate({_fmt(bx)},{_fmt(by)}) rotate({_fmt(sway_deg)})">'
            )
            # Draw 5 stylized leaves according to leaf_type
            for li in range(5):
                lx = dir_x * (24.0 + li * 34.0) * unit
                ly = (18.0 + (li % 3) * 26.0) * unit
                lcol = NATURE_PALETTE["canopy_deep"] if li % 2 == 0 else NATURE_PALETTE["canopy_mid"]
                if ltype == "pine":
                    # Pine needle fan cluster
                    for ni in range(-2, 3):
                        ang = math.radians(55 + ni * 16)
                        nx = lx + dir_x * math.cos(ang) * 38.0 * unit
                        ny = ly + math.sin(ang) * 38.0 * unit
                        parts.append(
                            f'<line x1="{_fmt(lx)}" y1="{_fmt(ly)}" x2="{_fmt(nx)}" y2="{_fmt(ny)}" '
                            f'stroke="{lcol}" stroke-width="{_fmt(2.4 * unit)}" stroke-linecap="round"/>'
                        )
                elif ltype == "banyan":
                    parts.append(
                        f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(34 * unit)}" ry="{_fmt(22 * unit)}" '
                        f'transform="rotate({_fmt(dir_x * (18 + li * 7))} {_fmt(lx)} {_fmt(ly)})" '
                        f'fill="{lcol}" stroke="{ink}" stroke-width="{_fmt(1.1 * unit)}" opacity="0.88"/>'
                    )
                else:  # ashoka / kadamba elongated leaf
                    parts.append(
                        f'<path d="M {_fmt(lx - dir_x * 16 * unit)},{_fmt(ly - 8 * unit)} '
                        f'Q {_fmt(lx + dir_x * 18 * unit)},{_fmt(ly - 14 * unit)} {_fmt(lx + dir_x * 46 * unit)},{_fmt(ly + 14 * unit)} '
                        f'Q {_fmt(lx + dir_x * 10 * unit)},{_fmt(ly + 16 * unit)} {_fmt(lx - dir_x * 16 * unit)},{_fmt(ly - 8 * unit)} Z" '
                        f'fill="{lcol}" stroke="{ink}" stroke-width="{_fmt(1.0 * unit)}" opacity="0.86"/>'
                    )
            parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4) Warm-Gold & Sage-Jade Water Caustics Renderer (ZERO Cold Cyan!)
# ---------------------------------------------------------------------------

def render_water_caustics_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    wind: Optional[WindFieldSpec] = None,
    view: str = "3/4",
    water_y: Optional[float] = None,
    intensity: float = 0.78,
    uid: Optional[str] = None,
) -> str:
    """Render shimmering warm-gold & sage-jade river/pond caustic light-net ripples.

    Strictly avoids cold cyan: uses warm sage-jade water tones paired with
    shimmering golden and warm-ivory caustic filaments.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    wf = wind if isinstance(wind, WindFieldSpec) else WindFieldSpec()
    wy = _safe_float(water_y, h * 0.64, lo=h * 0.25, hi=h * 0.92)
    inten = _safe_float(intensity, 0.78, lo=0.0, hi=1.0)
    u = _make_uid(uid, "caust")
    unit = min(w, h) / 720.0

    if inten <= 0.01:
        return f'<g id="{u}_empty"/>'

    tau = 2.0 * math.pi
    freq = max(1.0, round(wf.gust_frequency))
    bias = 1.0 if wf.directional_bias >= 0 else -1.0
    water_h = max(20.0, h - wy)

    parts: List[str] = [f'<g id="{u}_root">']

    # Base warm sage-jade water plane (horizontal layered bands for standalone portability)
    band_colors = (
        NATURE_PALETTE["water_shallow"],
        NATURE_PALETTE["water_mid"],
        NATURE_PALETTE["water_mid"],
        NATURE_PALETTE["water_deep"],
    )
    for bi, bcol in enumerate(band_colors):
        by0 = wy + (water_h * bi / len(band_colors))
        bh = water_h / len(band_colors) + 2.0
        parts.append(
            f'<rect x="0" y="{_fmt(by0)}" width="{_fmt(w)}" height="{_fmt(bh)}" fill="{bcol}"/>'
        )

    # Warm golden shoreline reflection shimmer band near water_y
    parts.append(
        f'<rect x="0" y="{_fmt(wy)}" width="{_fmt(w)}" height="{_fmt(water_h * 0.22)}" '
        f'fill="{NATURE_PALETTE["komorebi_gold"]}" opacity="{_fmt(0.18 * inten)}"/>'
    )

    # Interlocking sinusoidal caustic light-net ribbons (perspective-foreshortened)
    n_rows = 7
    segs = 22
    for r in range(n_rows):
        rt = (r + 0.45) / n_rows
        y_base = wy + water_h * (rt ** 1.18)
        amp = (2.8 + 7.2 * rt) * unit
        stroke_w = (1.1 + 1.8 * rt) * unit
        row_op = (0.28 + 0.34 * (1.0 - abs(rt - 0.45))) * inten

        # Primary caustic filament
        d1: List[str] = []
        d2: List[str] = []
        for s in range(segs + 1):
            st = s / segs
            sx = st * w
            hx, _ = wf.sample(st, p, height_factor=0.5 + 0.5 * rt)
            drift = hx * 14.0 * unit
            # Dual counter-propagating waves create authentic cellular water-net intersections
            w1 = math.sin(tau * (st * (3.5 + r * 0.4) - p * freq * bias + r * 0.21))
            w2 = math.cos(tau * (st * (2.5 + r * 0.3) + p * freq * bias * 0.5 + r * 0.47))
            y1 = y_base + (w1 * 0.65 + w2 * 0.35) * amp
            y2 = y_base + (-w1 * 0.55 + w2 * 0.45) * amp + 3.5 * unit * rt
            cmd = "M" if s == 0 else "L"
            d1.append(f"{cmd} {_fmt(sx + drift)},{_fmt(y1)}")
            d2.append(f"{cmd} {_fmt(sx - drift * 0.6)},{_fmt(y2)}")

        parts.append(
            f'<path d="{" ".join(d1)}" fill="none" stroke="{NATURE_PALETTE["caustic_gold"]}" '
            f'stroke-width="{_fmt(stroke_w)}" opacity="{_fmt(row_op)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="{" ".join(d2)}" fill="none" stroke="{NATURE_PALETTE["caustic_jade"]}" '
            f'stroke-width="{_fmt(stroke_w * 0.85)}" opacity="{_fmt(row_op * 0.78)}" stroke-linecap="round"/>'
        )

    # Shimmering cellular caustic rings & sunlit ivory/gold water glints
    n_glints = 20
    view_x_bias = 0.0 if vw == "front" else (0.06 if vw == "3/4" else 0.10)
    for gi in range(n_glints):
        seed = gi * 83 + 29
        r1 = _hash01(seed)
        r2 = _hash01(seed + 5)
        r3 = _hash01(seed + 13)

        gx_norm = (r1 + p * 0.08 * bias + view_x_bias) % 1.0
        gt = 0.08 + 0.86 * (r2 ** 1.15)
        gx = gx_norm * w
        gy_pt = wy + water_h * gt

        twinkle = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(tau * (p * freq * 2.0 + r3)))
        rx = (10.0 + 18.0 * gt) * unit * (0.7 + 0.4 * twinkle)
        ry = (2.2 + 4.2 * gt) * unit

        if gi % 3 == 0:
            # Open caustic light-net loop
            parts.append(
                f'<ellipse cx="{_fmt(gx)}" cy="{_fmt(gy_pt)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="none" stroke="{NATURE_PALETTE["caustic_ivory"]}" '
                f'stroke-width="{_fmt((1.0 + 0.8 * gt) * unit)}" opacity="{_fmt(0.46 * inten * twinkle)}"/>'
            )
        else:
            # Warm sunlit water sparkle dash
            parts.append(
                f'<ellipse cx="{_fmt(gx)}" cy="{_fmt(gy_pt)}" rx="{_fmt(rx * 0.72)}" ry="{_fmt(ry * 0.55)}" '
                f'fill="{NATURE_PALETTE["caustic_ivory"] if gi % 2 == 0 else NATURE_PALETTE["caustic_gold"]}" '
                f'opacity="{_fmt(0.55 * inten * twinkle)}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Internal Helpers for Full Showcase Frame Composition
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
    """Resolve and place a kit canon deity/hero cleanly without hard-failing."""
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


def _render_floating_petals_svg(
    w: float,
    h: float,
    unit: float,
    phase: float,
    wind: WindFieldSpec,
    count: int,
    mood_tag: str,
    uid: str,
) -> str:
    """Render wind-carried flower petals, ashoka leaves, or war-gale dust motes."""
    n = _safe_int(count, 12, lo=0, hi=40)
    if n <= 0:
        return ""
    tau = 2.0 * math.pi
    bias = 1.0 if wind.directional_bias >= 0 else -1.0
    ink = NATURE_PALETTE["ink_sepia"]
    if mood_tag == "epic_gale":
        cols = (NATURE_PALETTE["grass_ochre"], NATURE_PALETTE["saffron_bright"], NATURE_PALETTE["stone_sand"])
    elif mood_tag == "forest_dapple":
        cols = (NATURE_PALETTE["canopy_leaf"], NATURE_PALETTE["flower_jasmine"], NATURE_PALETTE["komorebi_gold"])
    else:
        cols = (NATURE_PALETTE["flower_marigold"], NATURE_PALETTE["flower_lotus"], NATURE_PALETTE["flower_jasmine"])

    out: List[str] = [f'<g id="{uid}_petals">']
    for i in range(n):
        seed = i * 97 + 41
        r1 = _hash01(seed)
        r2 = _hash01(seed + 13)
        r3 = _hash01(seed + 29)

        # Seamless looping horizontal & gentle vertical drift
        speed_x = 0.65 + 0.55 * wind.base_speed + 0.35 * r1
        x_norm = (r1 + bias * phase * speed_x) % 1.0
        y_norm = (0.14 + 0.72 * r2 + math.sin(tau * (phase + r3)) * 0.05) % 0.92
        px = x_norm * w
        py = y_norm * h
        rot = (r3 * 360.0 + phase * 360.0 * (1.0 if i % 2 == 0 else -1.0)) % 360.0
        prx = (5.0 + 4.0 * r2) * unit
        pry = prx * 0.48
        col = cols[i % len(cols)]
        out.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(prx)}" ry="{_fmt(pry)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(px)} {_fmt(py)})" '
            f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(0.6 * unit)}" opacity="0.82"/>'
        )
    out.append("</g>")
    return "".join(out)


def _render_backdrop_environment(
    w: float,
    h: float,
    unit: float,
    spec: NatureWindPreset,
    gy: float,
    vw: str,
    u: str,
) -> str:
    """Render warm crayon distant hills, temple shikhara silhouette, or ghat steps."""
    ink = NATURE_PALETTE["ink_sepia"]
    out: List[str] = [f'<g id="{u}_backdrop">']

    # Warm sun glow disc in sky
    sun_x = w * (0.78 if vw != "side" else 0.72)
    sun_y = h * 0.22
    out.append(
        f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(74 * unit)}" '
        f'fill="{NATURE_PALETTE["komorebi_gold"]}" opacity="0.22"/>'
        f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(42 * unit)}" '
        f'fill="{NATURE_PALETTE["ivory_warm"]}" opacity="0.45"/>'
    )

    # Distant rolling hills / Himalayan ridges
    if spec.mood_tag == "alpine_crisp":
        out.append(
            f'<path d="M 0,{_fmt(gy)} L {_fmt(w * 0.16)},{_fmt(gy - 135 * unit)} '
            f'L {_fmt(w * 0.34)},{_fmt(gy - 65 * unit)} L {_fmt(w * 0.56)},{_fmt(gy - 165 * unit)} '
            f'L {_fmt(w * 0.78)},{_fmt(gy - 80 * unit)} L {_fmt(w * 0.94)},{_fmt(gy - 125 * unit)} '
            f'L {_fmt(w)},{_fmt(gy - 55 * unit)} L {_fmt(w)},{_fmt(gy + 10 * unit)} L 0,{_fmt(gy + 10 * unit)} Z" '
            f'fill="{NATURE_PALETTE["stone_warm"]}" opacity="0.52"/>'
        )
    else:
        out.append(
            f'<path d="M 0,{_fmt(gy)} Q {_fmt(w * 0.24)},{_fmt(gy - 92 * unit)} {_fmt(w * 0.52)},{_fmt(gy - 34 * unit)} '
            f'Q {_fmt(w * 0.78)},{_fmt(gy - 102 * unit)} {_fmt(w)},{_fmt(gy - 28 * unit)} '
            f'L {_fmt(w)},{_fmt(gy + 15 * unit)} L 0,{_fmt(gy + 15 * unit)} Z" '
            f'fill="{spec.ground_shadow}" opacity="0.42"/>'
        )

    # Distant sacred temple shikhara silhouette for Indian mythology grounding
    tx = w * (0.80 if vw != "side" else 0.76)
    ty = gy - 8.0 * unit
    out.append(
        f'<path d="M {_fmt(tx - 38 * unit)},{_fmt(ty)} '
        f'Q {_fmt(tx - 24 * unit)},{_fmt(ty - 64 * unit)} {_fmt(tx)},{_fmt(ty - 98 * unit)} '
        f'Q {_fmt(tx + 24 * unit)},{_fmt(ty - 64 * unit)} {_fmt(tx + 38 * unit)},{_fmt(ty)} Z" '
        f'fill="{NATURE_PALETTE["terracotta"]}" stroke="{ink}" stroke-width="{_fmt(1.0 * unit)}" opacity="0.62"/>'
        f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty - 102 * unit)}" r="{_fmt(4.5 * unit)}" '
        f'fill="{NATURE_PALETTE["zari_gold"]}" opacity="0.78"/>'
    )

    # Ground plane or stone ghat embankment
    if spec.has_water_caustics:
        # Stone ghat steps descending into the sacred river (left main ghat + right temple ghat pier)
        ghat_top = gy - 50.0 * unit
        out.append(
            f'<rect x="0" y="{_fmt(ghat_top)}" width="{_fmt(w * 0.46)}" height="{_fmt(56 * unit)}" '
            f'fill="{NATURE_PALETTE["stone_sand"]}" stroke="{ink}" stroke-width="{_fmt(1.2 * unit)}"/>'
            f'<rect x="{_fmt(w * 0.72)}" y="{_fmt(ghat_top + 12 * unit)}" width="{_fmt(w * 0.28)}" height="{_fmt(44 * unit)}" '
            f'fill="{NATURE_PALETTE["stone_sand"]}" stroke="{ink}" stroke-width="{_fmt(1.2 * unit)}"/>'
        )
        for st in range(3):
            sy = ghat_top + (16.0 + st * 12.0) * unit
            out.append(
                f'<line x1="0" y1="{_fmt(sy)}" x2="{_fmt(w * (0.46 - st * 0.03))}" y2="{_fmt(sy)}" '
                f'stroke="{NATURE_PALETTE["stone_shade"]}" stroke-width="{_fmt(1.5 * unit)}"/>'
            )
    else:
        out.append(
            f'<rect x="0" y="{_fmt(gy)}" width="{_fmt(w)}" height="{_fmt(h - gy)}" '
            f'fill="{spec.ground_base}"/>'
        )

    out.append("</g>")
    return "".join(out)


def _render_crayon_grain_overlay(w: float, h: float, u: str, opacity: float = 0.08) -> str:
    """Subtle warm paper-grain texture streaks (pure SVG, CairoSVG-safe)."""
    op = _safe_float(opacity, 0.08, lo=0.0, hi=0.25)
    out: List[str] = [f'<g id="{u}_grain" opacity="{_fmt(op)}">']
    for i in range(18):
        y = (i + 0.5) * (h / 18.0)
        col = NATURE_PALETTE["ink_soft"] if i % 2 == 0 else NATURE_PALETTE["ivory_warm"]
        out.append(
            f'<line x1="0" y1="{_fmt(y)}" x2="{_fmt(w)}" y2="{_fmt(y + (1.5 if i % 2 == 0 else -1.5))}" '
            f'stroke="{col}" stroke-width="1.2" stroke-dasharray="14 9 6 11"/>'
        )
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 5) Standalone Showcase Frame Renderer
# ---------------------------------------------------------------------------

def nature_wind_showcase_frame(
    preset: str = "dandaka_forest_komorebi",
    canon: str = "rama",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG showcase frame coupling wind,
    swaying grass, temple banners, komorebi sunlight dapple, and water caustics.

    Always embeds `crayon_human.DEFS` cleanly inside `<defs>` so `#crayon` never dangles.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase, 0.5)
    vw = _norm_view(view, "3/4")
    bg_hex = _safe_hex(bg, NATURE_PALETTE["parchment_bg"])
    u = _make_uid(uid, "nws")
    unit = min(w, h) / 720.0

    key = str(preset or "dandaka_forest_komorebi").strip().lower()
    spec = WIND_PRESETS.get(key) or WIND_PRESETS.get("dandaka_forest_komorebi") or _BUILTIN_PRESET_LIST[0]
    gy = h * _safe_float(spec.water_y_ratio, 0.70, lo=0.45, hi=0.88)
    crayon_defs = _get_crayon_defs()

    layers: List[str] = []

    # 1) Warm crayon parchment base + sky gradient
    layers.append(
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="{bg_hex}"/>'
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="url(#{u}_sky)"/>'
    )

    # 2) Distant hills, sun disc, temple shikhara, ground/ghat embankment
    layers.append(_render_backdrop_environment(w, h, unit, spec, gy, vw, u))

    # 3) Sacred river water caustics (when enabled by preset)
    if spec.has_water_caustics:
        layers.append(
            render_water_caustics_svg(
                width=w_int,
                height=h_int,
                phase=p,
                wind=spec.wind,
                view=vw,
                water_y=gy,
                intensity=spec.caustic_intensity,
                uid=f"{u}_caust",
            )
        )

    # 4) Temple dhvaja flags & torana banners behind/beside hero
    if spec.banner_style != "none":
        layers.append(
            render_temple_banners_svg(
                width=w_int,
                height=h_int,
                phase=p,
                wind=spec.wind,
                view=vw,
                style=spec.banner_style,
                count=spec.banner_count,
                ground_y=gy,
                primary_color=spec.banner_primary,
                secondary_color=spec.banner_secondary,
                uid=f"{u}_ban",
            )
        )

    # 5) Midground swaying meadow grass (behind hero feet)
    layers.append(
        render_wind_grass_svg(
            width=w_int,
            height=h_int,
            phase=p,
            wind=spec.wind,
            view=vw,
            ground_y=gy if not spec.has_water_caustics else gy + 30.0 * unit,
            layers=spec.grass_layers,
            density=spec.grass_density,
            palette=spec.grass_palette,
            include_wildflowers=spec.has_wildflowers,
            layer_filter="midground",
            uid=f"{u}_mgrass",
        )
    )

    # 6) Canon deity/hero figure + grounded warm contact shadow
    cx_frac = 0.30 if spec.has_water_caustics else (0.50 if vw == "front" else 0.46)
    if spec.has_water_caustics:
        fig_gy_frac = max(0.14, spec.water_y_ratio - 0.46)
        fig_scale = 0.27
        shadow_y = gy - 26.0 * unit
    else:
        fig_gy_frac = max(0.22, spec.water_y_ratio - 0.36)
        fig_scale = 0.33
        shadow_y = gy + 44.0 * unit

    em = "fierce" if spec.mood_tag == "epic_gale" else "serene"
    layers.append(
        f'<ellipse cx="{_fmt(w * cx_frac)}" cy="{_fmt(shadow_y)}" '
        f'rx="{_fmt(54 * unit)}" ry="{_fmt(11 * unit)}" '
        f'fill="{NATURE_PALETTE["ink_sepia"]}" opacity="0.32"/>'
    )
    fig_svg = _render_canon_figure_svg(
        canon, vw, w, h, cx_frac, fig_gy_frac, fig_scale, em, u
    )
    if fig_svg:
        layers.append(fig_svg)

    # 7) Ghibli komorebi dappled sunlight patches + overhead swaying leaves
    if spec.komorebi_intensity > 0.01:
        layers.append(
            render_komorebi_dapple_svg(
                width=w_int,
                height=h_int,
                phase=p,
                wind=spec.wind,
                view=vw,
                intensity=spec.komorebi_intensity,
                leaf_type=spec.komorebi_leaf_type,
                ground_y=gy,
                include_canopy=(spec.mood_tag in ("forest_dapple", "pastoral_serene", "alpine_crisp")),
                uid=f"{u}_komo",
            )
        )

    # 8) Foreground swaying grass & wildflowers framing the bottom edge
    if not spec.has_water_caustics:
        layers.append(
            render_wind_grass_svg(
                width=w_int,
                height=h_int,
                phase=p,
                wind=spec.wind,
                view=vw,
                ground_y=gy,
                layers=spec.grass_layers,
                density=spec.grass_density,
                palette=spec.grass_palette,
                include_wildflowers=spec.has_wildflowers,
                layer_filter="foreground",
                uid=f"{u}_fgrass",
            )
        )

    # 9) Wind-borne petals / leaves / dust motes
    layers.append(
        _render_floating_petals_svg(
            w, h, unit, p, spec.wind, spec.floating_petals, spec.mood_tag, u
        )
    )

    # 10) Subtle warm crayon paper grain overlay
    layers.append(_render_crayon_grain_overlay(w, h, u, opacity=0.07))

    safe_label = _xml_escape(f"{spec.label} ({vw})")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w_int} {h_int}" width="{w_int}" height="{h_int}" id="{u}_svg">'
        f"<title>{safe_label}</title>"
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
# Structured Usage Notes
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_nature_wind_physics",
    "version": __version__,
    "palette_contract": (
        "Strict warm Shin-chan crayon palette: 0 pure black, 0 pure white, "
        "0 neon RGB, 0 cold cyan; komorebi dapple opacity clamped <= 0.35."
    ),
    "when_to_use": [
        "Outdoor pastoral, forest, temple-courtyard, ghat, or battlefield scenes that need living wind motion.",
        "Coupling foreground/midground swaying meadow grass, fluttering temple dhvaja/torana banners, komorebi leaf shadows, and river water caustics to a single coherent wind phase.",
        "Adding Ghibli/KyoAni atmospheric depth behind and in front of crayon_human canon figures across front, 3/4, and side views.",
    ],
    "avoid_when": [
        "Indoor palace/cave scenes with sealed walls where outdoor wind or canopy komorebi would feel unmotivated.",
        "Heavy monsoon downpours or full mirror-plane water reflections (use anime_weather_water_physics instead).",
        "Ultra-fast sakuga impact frames where subtle nature motion competes with smear/impact lines.",
    ],
    "how_to_extend": (
        "Instantiate a custom WindFieldSpec and NatureWindPreset and register it via "
        "register_wind_preset('my_preset', spec, overwrite=False). Built-in presets are "
        "protected from unregister_wind_preset(). Individual renderers (render_wind_grass_svg, "
        "render_temple_banners_svg, render_komorebi_dapple_svg, render_water_caustics_svg) "
        "can also be composed directly inside custom SVG scenes."
    ),
    "recommended_views": list(SUPPORTED_VIEWS),
    "recommended_sfx": {
        "vrindavan_meadow_breeze": ["petal_wind_chime", "temple_bell_ghanta"],
        "dandaka_forest_komorebi": ["petal_wind_chime", "temple_bell_ghanta"],
        "kurukshetra_war_gale": ["shankha_conch_blow", "fire_whoosh_ignite", "chariot_hooves_rumble"],
        "sarayu_ghat_caustics": ["temple_bell_ghanta", "petal_wind_chime"],
        "himalayan_pine_gust": ["temple_bell_ghanta", "petal_wind_chime"],
    },
    "presets": list(WIND_PRESETS.keys()),
    "functions": [
        "register_wind_preset",
        "unregister_wind_preset",
        "list_wind_presets",
        "render_wind_grass_svg",
        "render_temple_banners_svg",
        "render_komorebi_dapple_svg",
        "render_water_caustics_svg",
        "nature_wind_showcase_frame",
    ],
}
