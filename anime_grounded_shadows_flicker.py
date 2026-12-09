"""anime_grounded_shadows_flicker.py — Ufotable / Wit / MAPPA Satsuei Grounded Contact
Shadows, Ambient Occlusion & Dynamic Fire/Divine Light Flicker Module (v60.0.0).

Provides a reusable, extensible 3-tier grounded lighting & shadow craft engine
strictly calibrated to the warm grainy Shin-chan crayon palette (zero pure-black
ink, zero harsh pure-white highlights, zero neon RGB, zero cold cyan):

1. Typed `ShadowLightSpec` dataclass + `SHADOW_LIGHT_PRESETS` registry with 5
   built-in Indian mythology lighting scenarios (`noon_temple_courtyard`,
   `golden_hour_long_cast`, `yajna_fire_flicker`, `battle_torch_dramatic`,
   `divine_darshan_bounce`) plus `register_shadow_preset` / `unregister_shadow_preset`
   (protecting built-in presets).
2. `render_grounded_contact_shadow_svg`: 3-view (`front`, `3/4`, `side`) warm
   sepia-ink contact ambient occlusion directly under planted feet (shrinking
   and softening naturally with `elevation_px` during jumps/flight), directional
   foreshortened cast shadow silhouette opposite the light azimuth, and subtle
   warm ground bounce-light lift around ankles and lower garment hems.
3. `render_fire_flicker_rim_svg`: Non-uniform ~12 Hz multi-harmonic organic
   firelight / temple diya / divine aura bounce glow and directional rim-light
   crescents that frame the silhouette without obscuring the deity's face.
4. `apply_flicker_lighting_pil`: Fast vectorized NumPy/PIL warm directional
   key + lower-hem bounce flicker compositing pass strictly clamped to the
   warm-crayon gamut.
5. `grounded_shadow_flicker_frame`: Complete standalone 1280x720 SVG frame
   embedding `crayon_human.DEFS` cleanly inside `<defs>` with zero duplicate IDs.
"""

from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

import numpy as np
from PIL import Image

try:
    import crayon_human as _crayon_human
except Exception:  # pragma: no cover
    _crayon_human = None  # type: ignore[assignment]


__version__ = "60.0.0"

# =============================================================================
# Warm Grainy Shin-chan Crayon Palette Tokens (Strictly Audited)
# =============================================================================
SHADOW_FLICKER_PALETTE: Dict[str, str] = {
    # Warm sepia-ink contact AO & cast shadow anchors
    "sepia_ink_deep": "#2a1d17",
    "sepia_ink_mid": "#3c2920",
    "umber_shadow": "#523728",
    "warm_charcoal_plum": "#352930",
    "dusk_umber": "#483330",
    "sandstone_shadow": "#6f533e",
    "terracotta_umbra": "#693e2b",
    # Warm parchment / sandstone / ground bounce tones
    "parchment_canvas": "#f4ead6",
    "parchment_warm": "#efe0c4",
    "sandstone_light": "#e4cfa8",
    "sandstone_mid": "#d4b98d",
    "sandstone_dark": "#b89668",
    "temple_ochre": "#c9975b",
    # Warm fire / diya / golden-hour / divine glow tones (non-neon, non-white)
    "golden_cream": "#f7e6bf",
    "diya_glow_soft": "#f5d48e",
    "saffron_amber": "#eda54a",
    "yajna_flame_mid": "#e07b38",
    "ember_vermilion": "#c9532e",
    "torch_crimson": "#b54229",
    "divine_lotus_gold": "#f3ce7a",
    "sanctum_brass": "#d99b43",
    # Warm sky / sanctum / twilight backdrops
    "noon_sky_top": "#e8d6b8",
    "noon_sky_bot": "#f3e6cc",
    "golden_sky_top": "#d99962",
    "golden_sky_mid": "#ebb97c",
    "golden_sky_bot": "#f5d9a6",
    "yajna_wall_top": "#4c3229",
    "yajna_wall_mid": "#6b4331",
    "yajna_floor": "#8a5a3d",
    "battle_sky_top": "#3a2a2d",
    "battle_sky_mid": "#593933",
    "battle_floor": "#664636",
    "sanctum_wall_top": "#4a332b",
    "sanctum_wall_mid": "#754d36",
    "sanctum_floor": "#b88a58",
    "pill_bg": "#38261d",
    "pill_border": "#d9a252",
    "pill_text": "#f6e7c8",
}

_UID_COUNTER = itertools.count(1)


# =============================================================================
# Safety & Sanitization Helpers
# =============================================================================
def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Coerce any value to a finite float, replacing NaN/Inf/invalid with default."""
    try:
        f = float(val)
        if not math.isfinite(f):
            f = default
    except Exception:
        f = default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _safe_phase(phase: Any) -> float:
    """Normalize animation phase into [0.0, 1.0] safely (NaN/Inf -> 0.5)."""
    p = _safe_float(phase, 0.5)
    if p < 0.0 or p > 1.0:
        p = p % 1.0
    return p


def _safe_facing(facing: Any) -> int:
    """Normalize facing direction to +1 (right) or -1 (left)."""
    f = _safe_float(facing, 1.0)
    return -1 if f < 0.0 else 1


def _norm_view(view: Any, default: str = "3/4") -> str:
    """Normalize view selector to 'front', '3/4', or 'side'."""
    raw = str(view or "").strip().lower().replace("_", "/").replace("-", "/")
    if raw in ("front", "f", "frontal"):
        return "front"
    if raw in ("side", "s", "profile", "lateral"):
        return "side"
    if raw in ("3/4", "34", "three/quarter", "threequarter", "hero", "three_quarter"):
        return "3/4"
    return default


def _make_uid(uid: Optional[str], prefix: str = "gsf") -> str:
    """Generate a guaranteed-unique, XML-safe SVG ID prefix when uid is None."""
    if uid is not None and str(uid).strip():
        cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
        if cleaned and not cleaned[0].isalpha():
            cleaned = f"{prefix}_{cleaned}"
        return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _esc(text: Any) -> str:
    """XML-escape text and attribute strings cleanly."""
    return _xml_escape(str(text if text is not None else ""), {'"': "&quot;", "'": "&apos;"})


def _safe_hex_color(color: Any, default: str = "#f4ead6") -> str:
    """Validate a hex color and block pure-black / pure-white / malformed values."""
    s = str(color or "").strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{6})", s)
    if not m:
        return default
    hex_digits = m.group(1)
    r = int(hex_digits[0:2], 16)
    g = int(hex_digits[2:4], 16)
    b = int(hex_digits[4:6], 16)
    # Clamp away from pure black (0,0,0) and pure white (255,255,255)
    if r <= 12 and g <= 12 and b <= 12:
        return SHADOW_FLICKER_PALETTE["sepia_ink_deep"]
    if r >= 252 and g >= 252 and b >= 252:
        return SHADOW_FLICKER_PALETTE["golden_cream"]
    return f"#{hex_digits}"


def _organic_flicker_signal(phase: float, hz: float = 12.0, depth: float = 0.25) -> float:
    """Compute a non-uniform multi-harmonic organic fire/diya flicker multiplier.

    Combines 4 incommensurate harmonic waves (1.0x, 1.73x, 2.91x, 4.17x) over a
    3-second canonical cycle so firelight pulses organically (~12 Hz micro-flicker
    without robotic sine regularity). Returns a multiplier centered around 1.0.
    """
    p = _safe_phase(phase)
    f = _safe_float(hz, 12.0, 0.0, 30.0)
    d = _safe_float(depth, 0.25, 0.0, 0.55)
    if d <= 1e-6 or f <= 1e-6:
        return 1.0
    # Treat phase in [0, 1] as a 3.0s loop window so 12 Hz produces lively organic flicker
    t = p * 3.0
    tau = 2.0 * math.pi
    wave = (
        0.48 * math.sin(tau * f * t * 0.25 + 0.35)
        + 0.27 * math.sin(tau * f * t * 0.43 + 1.42)
        + 0.16 * math.sin(tau * f * t * 0.73 + 2.71)
        + 0.09 * math.cos(tau * f * t * 1.04 + 0.88)
    )
    return max(0.52, min(1.48, 1.0 + d * wave))


def _flicker_sway_offset(phase: float, hz: float = 12.0, depth: float = 0.25) -> float:
    """Secondary phase-shifted sway signal in [-1, 1] for torch/yajna shadow dance."""
    p = _safe_phase(phase)
    f = _safe_float(hz, 12.0, 0.0, 30.0)
    d = _safe_float(depth, 0.25, 0.0, 0.55)
    if d <= 1e-6 or f <= 1e-6:
        return 0.0
    t = p * 3.0
    tau = 2.0 * math.pi
    return d * (
        0.60 * math.sin(tau * f * t * 0.21 + 1.15)
        + 0.40 * math.cos(tau * f * t * 0.53 + 2.25)
    )


# =============================================================================
# Typed Dataclass & Extensible Registry
# =============================================================================
@dataclass(frozen=True)
class ShadowLightSpec:
    """Typed specification for grounded contact AO, cast shadows, bounce & flicker."""

    name: str
    description: str
    light_azimuth_deg: float
    light_elevation_deg: float
    ao_color: str
    ao_opacity: float
    cast_color: str
    cast_edge_color: str
    cast_opacity: float
    cast_length_mult: float
    bounce_color: str
    bounce_opacity: float
    flicker_core_color: str
    flicker_mid_color: str
    flicker_outer_color: str
    flicker_rim_color: str
    flicker_hz: float
    flicker_depth: float
    pil_key_rgb: Tuple[int, int, int]
    pil_shadow_rgb: Tuple[int, int, int]
    pil_bounce_rgb: Tuple[int, int, int]
    pil_key_strength: float
    pil_bounce_strength: float
    recommended_sfx: Tuple[str, ...] = ("temple_bell_ghanta",)


def _sanitize_spec(name: str, spec: ShadowLightSpec) -> ShadowLightSpec:
    """Validate and clamp all fields of a ShadowLightSpec safely."""
    clean_name = str(name or spec.name or "").strip().lower()
    if not clean_name:
        raise ValueError("Shadow preset name must be a non-empty string.")

    def _clean_rgb(rgb: Tuple[int, int, int], fallback: Tuple[int, int, int]) -> Tuple[int, int, int]:
        try:
            r = int(_safe_float(rgb[0], fallback[0], 24, 248))
            g = int(_safe_float(rgb[1], fallback[1], 18, 242))
            b = int(_safe_float(rgb[2], fallback[2], 16, 228))
            return (r, g, b)
        except Exception:
            return fallback

    return replace(
        spec,
        name=clean_name,
        description=str(spec.description or clean_name),
        light_azimuth_deg=_safe_float(spec.light_azimuth_deg, 35.0, -360.0, 360.0),
        light_elevation_deg=_safe_float(spec.light_elevation_deg, 32.0, 6.0, 86.0),
        ao_color=_safe_hex_color(spec.ao_color, SHADOW_FLICKER_PALETTE["sepia_ink_deep"]),
        ao_opacity=_safe_float(spec.ao_opacity, 0.72, 0.10, 0.95),
        cast_color=_safe_hex_color(spec.cast_color, SHADOW_FLICKER_PALETTE["umber_shadow"]),
        cast_edge_color=_safe_hex_color(spec.cast_edge_color, SHADOW_FLICKER_PALETTE["sandstone_shadow"]),
        cast_opacity=_safe_float(spec.cast_opacity, 0.42, 0.08, 0.85),
        cast_length_mult=_safe_float(spec.cast_length_mult, 1.25, 0.25, 3.20),
        bounce_color=_safe_hex_color(spec.bounce_color, SHADOW_FLICKER_PALETTE["diya_glow_soft"]),
        bounce_opacity=_safe_float(spec.bounce_opacity, 0.34, 0.0, 0.75),
        flicker_core_color=_safe_hex_color(spec.flicker_core_color, SHADOW_FLICKER_PALETTE["golden_cream"]),
        flicker_mid_color=_safe_hex_color(spec.flicker_mid_color, SHADOW_FLICKER_PALETTE["saffron_amber"]),
        flicker_outer_color=_safe_hex_color(spec.flicker_outer_color, SHADOW_FLICKER_PALETTE["yajna_flame_mid"]),
        flicker_rim_color=_safe_hex_color(spec.flicker_rim_color, SHADOW_FLICKER_PALETTE["diya_glow_soft"]),
        flicker_hz=_safe_float(spec.flicker_hz, 12.0, 0.0, 28.0),
        flicker_depth=_safe_float(spec.flicker_depth, 0.24, 0.0, 0.50),
        pil_key_rgb=_clean_rgb(spec.pil_key_rgb, (242, 184, 102)),
        pil_shadow_rgb=_clean_rgb(spec.pil_shadow_rgb, (56, 38, 30)),
        pil_bounce_rgb=_clean_rgb(spec.pil_bounce_rgb, (235, 168, 86)),
        pil_key_strength=_safe_float(spec.pil_key_strength, 0.34, 0.0, 0.85),
        pil_bounce_strength=_safe_float(spec.pil_bounce_strength, 0.22, 0.0, 0.75),
    )


SHADOW_LIGHT_PRESETS: Dict[str, ShadowLightSpec] = {
    "noon_temple_courtyard": ShadowLightSpec(
        name="noon_temple_courtyard",
        description=(
            "High overhead midday sun in a carved sandstone temple courtyard: tight sepia-ink "
            "contact AO directly beneath planted feet, compact grounded cast shadow, and bright "
            "warm limestone bounce-light lifting the ankles and lower dhoti hem."
        ),
        light_azimuth_deg=24.0,
        light_elevation_deg=72.0,
        ao_color="#2e2018",
        ao_opacity=0.76,
        cast_color="#594030",
        cast_edge_color="#806249",
        cast_opacity=0.40,
        cast_length_mult=0.58,
        bounce_color="#f4dca6",
        bounce_opacity=0.36,
        flicker_core_color="#f7e6bf",
        flicker_mid_color="#eed08f",
        flicker_outer_color="#dfb46e",
        flicker_rim_color="#f5dfaa",
        flicker_hz=1.2,
        flicker_depth=0.04,
        pil_key_rgb=(246, 224, 178),
        pil_shadow_rgb=(74, 54, 42),
        pil_bounce_rgb=(240, 212, 156),
        pil_key_strength=0.22,
        pil_bounce_strength=0.24,
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
    "golden_hour_long_cast": ShadowLightSpec(
        name="golden_hour_long_cast",
        description=(
            "Low late-afternoon golden-hour sun: elongated foreshortened cast shadow stretching "
            "dramatically opposite the light azimuth with warm amber penumbra, grounded sepia "
            "contact AO, and sunlit ochre ankle bounce."
        ),
        light_azimuth_deg=-28.0,
        light_elevation_deg=18.0,
        ao_color="#2c1d16",
        ao_opacity=0.74,
        cast_color="#4f3325",
        cast_edge_color="#7d4f37",
        cast_opacity=0.60,
        cast_length_mult=2.25,
        bounce_color="#f0b765",
        bounce_opacity=0.40,
        flicker_core_color="#f7e2b0",
        flicker_mid_color="#eba852",
        flicker_outer_color="#d67f3c",
        flicker_rim_color="#f5cf84",
        flicker_hz=1.8,
        flicker_depth=0.06,
        pil_key_rgb=(244, 186, 98),
        pil_shadow_rgb=(66, 42, 34),
        pil_bounce_rgb=(236, 168, 84),
        pil_key_strength=0.34,
        pil_bounce_strength=0.24,
        recommended_sfx=("petal_wind_chime", "shankha_conch_blow"),
    ),
    "yajna_fire_flicker": ShadowLightSpec(
        name="yajna_fire_flicker",
        description=(
            "Sacred havan/yajna firelight: non-uniform 12 Hz multi-harmonic organic flame pulse "
            "that dances the directional cast shadow, wraps ankles and hems in warm saffron-ember "
            "bounce light, and rims the silhouette without obscuring the deity's face."
        ),
        light_azimuth_deg=-42.0,
        light_elevation_deg=22.0,
        ao_color="#2a1c16",
        ao_opacity=0.78,
        cast_color="#452b21",
        cast_edge_color="#6e412e",
        cast_opacity=0.64,
        cast_length_mult=1.88,
        bounce_color="#ed9942",
        bounce_opacity=0.50,
        flicker_core_color="#f6dda0",
        flicker_mid_color="#ea933c",
        flicker_outer_color="#cc5c31",
        flicker_rim_color="#f4c56e",
        flicker_hz=12.0,
        flicker_depth=0.30,
        pil_key_rgb=(240, 156, 68),
        pil_shadow_rgb=(52, 34, 28),
        pil_bounce_rgb=(232, 134, 56),
        pil_key_strength=0.42,
        pil_bounce_strength=0.34,
        recommended_sfx=("fire_whoosh_ignite", "temple_bell_ghanta"),
    ),
    "battle_torch_dramatic": ShadowLightSpec(
        name="battle_torch_dramatic",
        description=(
            "High-contrast dusk battlefield torchlight: deep warm charcoal-sepia contact AO, "
            "bold swaying directional cast shadow, dramatic vermilion-amber 12 Hz torch rim "
            "crescents, and drifting warm embers."
        ),
        light_azimuth_deg=-52.0,
        light_elevation_deg=26.0,
        ao_color="#281b17",
        ao_opacity=0.82,
        cast_color="#3b2622",
        cast_edge_color="#633a2d",
        cast_opacity=0.68,
        cast_length_mult=2.02,
        bounce_color="#df7738",
        bounce_opacity=0.44,
        flicker_core_color="#f4cd80",
        flicker_mid_color="#de7534",
        flicker_outer_color="#b8462a",
        flicker_rim_color="#efac56",
        flicker_hz=12.4,
        flicker_depth=0.34,
        pil_key_rgb=(234, 126, 58),
        pil_shadow_rgb=(44, 30, 32),
        pil_bounce_rgb=(218, 108, 48),
        pil_key_strength=0.46,
        pil_bounce_strength=0.30,
        recommended_sfx=("fire_whoosh_ignite", "impact_thunder_thump"),
    ),
    "divine_darshan_bounce": ShadowLightSpec(
        name="divine_darshan_bounce",
        description=(
            "Sanctum brass diya and divine aura bounce: warm temple-gold upward glow around feet "
            "and hems, serene breathing lamp flicker, soft enveloping halo rim framing the deity "
            "while preserving complete facial clarity."
        ),
        light_azimuth_deg=12.0,
        light_elevation_deg=44.0,
        ao_color="#33231a",
        ao_opacity=0.66,
        cast_color="#593e2e",
        cast_edge_color="#855e41",
        cast_opacity=0.34,
        cast_length_mult=0.92,
        bounce_color="#f5d27d",
        bounce_opacity=0.52,
        flicker_core_color="#f8e6b8",
        flicker_mid_color="#f0c264",
        flicker_outer_color="#d9943e",
        flicker_rim_color="#f6db96",
        flicker_hz=3.4,
        flicker_depth=0.14,
        pil_key_rgb=(246, 206, 120),
        pil_shadow_rgb=(66, 46, 36),
        pil_bounce_rgb=(244, 198, 108),
        pil_key_strength=0.32,
        pil_bounce_strength=0.36,
        recommended_sfx=("temple_bell_ghanta", "astra_charge_hum"),
    ),
}

_BUILTIN_PRESET_NAMES = frozenset(SHADOW_LIGHT_PRESETS.keys())


def register_shadow_preset(
    name: str,
    spec: ShadowLightSpec,
    overwrite: bool = False,
) -> ShadowLightSpec:
    """Register a custom `ShadowLightSpec` into `SHADOW_LIGHT_PRESETS`.

    Protects built-in presets unless `overwrite=True` is explicitly passed, and
    raises `ValueError` if `name` already exists when `overwrite=False`.
    """
    if not isinstance(spec, ShadowLightSpec):
        raise TypeError("spec must be an instance of ShadowLightSpec.")
    key = str(name or "").strip().lower()
    if not key:
        raise ValueError("Preset name must be a non-empty string.")
    if key in _BUILTIN_PRESET_NAMES and not overwrite:
        raise ValueError(
            f"Built-in shadow preset '{key}' is protected. Pass overwrite=True only if intentionally overriding."
        )
    if key in SHADOW_LIGHT_PRESETS and not overwrite:
        raise ValueError(
            f"Shadow preset '{key}' already exists. Pass overwrite=True to replace it."
        )
    clean = _sanitize_spec(key, spec)
    SHADOW_LIGHT_PRESETS[key] = clean
    return clean


def unregister_shadow_preset(name: str) -> bool:
    """Remove a custom shadow preset by name; strictly protects built-in presets.

    Raises `ValueError` if attempting to unregister any of the 5 built-in presets.
    Returns `True` if a custom preset was removed, `False` if not found.
    """
    key = str(name or "").strip().lower()
    if key in _BUILTIN_PRESET_NAMES:
        raise ValueError(f"Cannot unregister built-in shadow preset '{key}'.")
    if key in SHADOW_LIGHT_PRESETS:
        del SHADOW_LIGHT_PRESETS[key]
        return True
    return False


def _resolve_preset(preset: Any, default: str = "golden_hour_long_cast") -> ShadowLightSpec:
    """Resolve a preset name or ShadowLightSpec instance safely."""
    if isinstance(preset, ShadowLightSpec):
        return _sanitize_spec(preset.name or default, preset)
    key = str(preset or "").strip().lower()
    if key in SHADOW_LIGHT_PRESETS:
        return SHADOW_LIGHT_PRESETS[key]
    return SHADOW_LIGHT_PRESETS[default]


# =============================================================================
# 1. Grounded Contact AO, Directional Cast Shadow & Bounce Light SVG Renderer
# =============================================================================
def render_grounded_contact_shadow_svg(
    foot_x: float,
    foot_y: float,
    preset: str = "golden_hour_long_cast",
    phase: float = 0.5,
    view: str = "side",
    facing: int = 1,
    scale: float = 1.0,
    elevation_px: float = 0.0,
    uid: Optional[str] = None,
) -> str:
    """Render 3-tier grounded contact shadow, foreshortened cast shadow & ground bounce.

    Tiers rendered in warm Shin-chan crayon tones:
      (a) Tight warm sepia-ink contact ambient occlusion directly under planted feet,
          with view-aware foot placement (`front`, `3/4`, `side`) that shrinks and
          softens naturally as `elevation_px` increases during jumps or flight.
      (b) Directional foreshortened cast shadow silhouette stretching opposite the
          light azimuth, with umbra core + soft warm penumbra and organic fire sway.
      (c) Subtle warm ground bounce-light lift hugging the ankles and lower hems.
    """
    fx = _safe_float(foot_x, 640.0, -4000.0, 8000.0)
    fy = _safe_float(foot_y, 594.0, -4000.0, 8000.0)
    sc = _safe_float(scale, 1.0, 0.15, 5.0)
    elev = _safe_float(elevation_px, 0.0, 0.0, 900.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "side")
    face = _safe_facing(facing)
    spec = _resolve_preset(preset, "golden_hour_long_cast")
    u = _make_uid(uid, "gcs")

    # Organic flicker modulation (intensity + subtle torch/yajna shadow sway)
    flick = _organic_flicker_signal(p, spec.flicker_hz, spec.flicker_depth)
    sway = _flicker_sway_offset(p, spec.flicker_hz, spec.flicker_depth)

    # Elevation physics: as character lifts off ground, contact AO shrinks & softens,
    # while cast shadow detaches slightly and fades.
    elev_norm = elev / (56.0 * sc)
    ao_tightness = 1.0 / (1.0 + 1.45 * elev_norm)
    ao_alpha = spec.ao_opacity * (1.0 / (1.0 + 1.85 * elev_norm)) * (0.92 + 0.08 * flick)
    ao_alpha = _safe_float(ao_alpha, 0.55, 0.04, 0.92)

    cast_alpha = spec.cast_opacity * (1.0 / (1.0 + 0.65 * elev_norm)) * (0.88 + 0.12 * flick)
    cast_alpha = _safe_float(cast_alpha, 0.38, 0.05, 0.78)

    bounce_alpha = spec.bounce_opacity * (1.0 / (1.0 + 1.35 * elev_norm)) * flick
    bounce_alpha = _safe_float(bounce_alpha, 0.30, 0.02, 0.75)

    # Light direction -> cast shadow stretches OPPOSITE the light azimuth
    # facing flips horizontal light orientation naturally so side/3/4 reads cleanly
    az_deg = spec.light_azimuth_deg * face + sway * 11.0
    az_rad = math.radians(az_deg)
    elev_rad = math.radians(_safe_float(spec.light_elevation_deg, 30.0, 8.0, 84.0))
    # Foreshortening factor from elevation angle (low sun/fire -> dramatic long cast)
    cot_elev = 1.0 / max(0.18, math.tan(elev_rad))
    cast_len = (92.0 * sc) * spec.cast_length_mult * min(2.6, max(0.30, cot_elev * 0.62))
    cast_len *= (0.94 + 0.09 * flick)
    cast_len = _safe_float(cast_len, 150.0 * sc, 32.0 * sc, 410.0 * sc)

    # Horizontal and vertical ground-plane projection opposite light source
    # Light from left (negative azimuth) casts shadow strongly to the right (+dx)
    raw_dx = -math.sin(az_rad)
    if abs(raw_dx) < 0.25:
        raw_dx = 0.32 * face
    dir_x = math.copysign(min(1.0, max(0.68, abs(raw_dx) * 1.45)), raw_dx)
    # Slight ground-perspective slant
    dir_y = 0.18 * math.cos(az_rad) + 0.05
    cast_dx = dir_x * cast_len
    cast_dy = dir_y * cast_len * 0.34
    # Detach cast shadow slightly along light ray when airborne
    elev_shift_x = dir_x * elev * 0.38
    elev_shift_y = elev * 0.06

    # View-specific foot contact anchor points (relative to foot_x, foot_y)
    if vw == "front":
        feet = [(-22.0 * sc, 0.0, 26.0 * sc, 7.2 * sc), (22.0 * sc, 0.0, 26.0 * sc, 7.2 * sc)]
        bridge_rx, bridge_ry = 48.0 * sc, 11.0 * sc
        sil_half_w = 34.0 * sc
    elif vw == "3/4":
        feet = [
            (-16.0 * sc * face, -2.5 * sc, 27.0 * sc, 7.4 * sc),
            (19.0 * sc * face, 2.5 * sc, 25.0 * sc, 6.8 * sc),
        ]
        bridge_rx, bridge_ry = 44.0 * sc, 10.5 * sc
        sil_half_w = 30.0 * sc
    else:  # side
        feet = [
            (-14.0 * sc * face, -1.5 * sc, 28.0 * sc, 6.8 * sc),
            (17.0 * sc * face, 1.5 * sc, 26.0 * sc, 6.5 * sc),
        ]
        bridge_rx, bridge_ry = 41.0 * sc, 9.6 * sc
        sil_half_w = 24.0 * sc

    # Build foreshortened directional cast shadow polygon (tapered humanoid shadow)
    # Base anchored near heels, stretching along (cast_dx, cast_dy)
    bx = fx + elev_shift_x
    by = fy + elev_shift_y
    perp_x = -dir_y
    perp_y = dir_x * 0.32
    p_norm = math.hypot(perp_x, perp_y) or 1.0
    perp_x /= p_norm
    perp_y /= p_norm

    w_base = sil_half_w * (0.95 + 0.14 * elev_norm)
    w_hip = sil_half_w * (1.18 + 0.18 * elev_norm)
    w_shldr = sil_half_w * (1.36 + 0.22 * elev_norm)
    w_head = sil_half_w * (0.62 + 0.14 * elev_norm)

    def _pt(t_along: float, lateral: float) -> Tuple[float, float]:
        return (
            bx + cast_dx * t_along + perp_x * lateral,
            by + cast_dy * t_along + perp_y * lateral,
        )

    p0l = _pt(0.02, -w_base)
    p1l = _pt(0.38, -w_hip)
    p2l = _pt(0.76, -w_shldr)
    p3l = _pt(0.94, -w_head)
    ptip = _pt(1.06, 0.0)
    p3r = _pt(0.94, w_head)
    p2r = _pt(0.76, w_shldr)
    p1r = _pt(0.38, w_hip)
    p0r = _pt(0.02, w_base)

    cast_path = (
        f"M {p0l[0]:.1f},{p0l[1]:.1f} "
        f"Q {p1l[0]:.1f},{p1l[1]:.1f} {p2l[0]:.1f},{p2l[1]:.1f} "
        f"Q {p3l[0]:.1f},{p3l[1]:.1f} {ptip[0]:.1f},{ptip[1]:.1f} "
        f"Q {p3r[0]:.1f},{p3r[1]:.1f} {p2r[0]:.1f},{p2r[1]:.1f} "
        f"Q {p1r[0]:.1f},{p1r[1]:.1f} {p0r[0]:.1f},{p0r[1]:.1f} Z"
    )

    # Outer penumbra path (slightly broader and softer)
    pen_mult = 1.18 + 0.10 * elev_norm
    q0l = _pt(-0.02, -w_base * pen_mult)
    q1l = _pt(0.40, -w_hip * pen_mult)
    q2l = _pt(0.78, -w_shldr * pen_mult)
    qtip = _pt(1.13, 0.0)
    q2r = _pt(0.78, w_shldr * pen_mult)
    q1r = _pt(0.40, w_hip * pen_mult)
    q0r = _pt(-0.02, w_base * pen_mult)
    penumbra_path = (
        f"M {q0l[0]:.1f},{q0l[1]:.1f} "
        f"Q {q1l[0]:.1f},{q1l[1]:.1f} {q2l[0]:.1f},{q2l[1]:.1f} "
        f"Q {qtip[0]:.1f},{qtip[1]:.1f} {q2r[0]:.1f},{q2r[1]:.1f} "
        f"Q {q1r[0]:.1f},{q1r[1]:.1f} {q0r[0]:.1f},{q0r[1]:.1f} Z"
    )

    # Contact AO ellipses per foot (tight dark sepia core + soft outer skirt)
    ao_parts: List[str] = []
    # Grounded stance bridge shadow connecting feet
    b_rx = bridge_rx * (0.68 + 0.32 * ao_tightness)
    b_ry = bridge_ry * (0.62 + 0.38 * ao_tightness)
    ao_parts.append(
        f'<ellipse cx="{fx:.1f}" cy="{fy + 1.5 * sc:.1f}" '
        f'rx="{b_rx:.1f}" ry="{b_ry:.1f}" '
        f'fill="url(#{u}_ao_grad)" opacity="{ao_alpha * 0.68:.3f}"/>'
    )
    for ox, oy, rx_base, ry_base in feet:
        # Tight contact core shrinks as elevation increases
        c_rx = rx_base * (0.42 + 0.58 * ao_tightness)
        c_ry = ry_base * (0.40 + 0.60 * ao_tightness)
        ao_parts.append(
            f'<ellipse cx="{fx + ox:.1f}" cy="{fy + oy:.1f}" '
            f'rx="{c_rx * 1.24:.1f}" ry="{c_ry * 1.32:.1f}" '
            f'fill="{spec.cast_color}" opacity="{ao_alpha * 0.45:.3f}"/>'
        )
        ao_parts.append(
            f'<ellipse cx="{fx + ox:.1f}" cy="{fy + oy:.1f}" '
            f'rx="{c_rx:.1f}" ry="{c_ry:.1f}" '
            f'fill="{spec.ao_color}" opacity="{ao_alpha:.3f}"/>'
        )

    # Warm ground bounce-light lift around ankles / lower garment hem
    # Positioned slightly above foot_y on the light-facing side
    bounce_cx = fx - dir_x * 16.0 * sc
    bounce_cy = fy - 18.0 * sc - elev * 0.45
    bounce_rx = (58.0 * sc) * (0.94 + 0.08 * flick)
    bounce_ry = (26.0 * sc) * (0.92 + 0.10 * flick)

    grad_x1 = 0.0 if cast_dx >= 0 else 1.0
    grad_x2 = 1.0 if cast_dx >= 0 else 0.0

    return (
        f'<g id="{u}_grounded_shadow" data-preset="{_esc(spec.name)}" '
        f'data-view="{_esc(vw)}" data-elevation="{elev:.1f}">'
        f"<defs>"
        f'<linearGradient id="{u}_cast_grad" x1="{grad_x1:.1f}" y1="0.2" x2="{grad_x2:.1f}" y2="0.8">'
        f'<stop offset="0%" stop-color="{spec.cast_color}" stop-opacity="{cast_alpha:.3f}"/>'
        f'<stop offset="58%" stop-color="{spec.cast_edge_color}" stop-opacity="{cast_alpha * 0.62:.3f}"/>'
        f'<stop offset="100%" stop-color="{spec.cast_edge_color}" stop-opacity="0.02"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_ao_grad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{spec.ao_color}" stop-opacity="0.92"/>'
        f'<stop offset="55%" stop-color="{spec.cast_color}" stop-opacity="0.52"/>'
        f'<stop offset="100%" stop-color="{spec.cast_edge_color}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{u}_bounce_grad" cx="50%" cy="62%" r="54%">'
        f'<stop offset="0%" stop-color="{spec.bounce_color}" stop-opacity="{bounce_alpha:.3f}"/>'
        f'<stop offset="55%" stop-color="{spec.flicker_mid_color}" stop-opacity="{bounce_alpha * 0.44:.3f}"/>'
        f'<stop offset="100%" stop-color="{spec.flicker_outer_color}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>"
        # Tier (b): Soft warm penumbra + foreshortened directional cast silhouette
        f'<path d="{penumbra_path}" fill="{spec.cast_edge_color}" opacity="{cast_alpha * 0.28:.3f}"/>'
        f'<path d="{cast_path}" fill="url(#{u}_cast_grad)"/>'
        # Tier (a): Tight sepia-ink contact ambient occlusion directly under planted feet
        f'{"".join(ao_parts)}'
        # Tier (c): Subtle warm ground bounce-light lift around ankles/hems
        f'<ellipse cx="{bounce_cx:.1f}" cy="{bounce_cy:.1f}" '
        f'rx="{bounce_rx:.1f}" ry="{bounce_ry:.1f}" '
        f'fill="url(#{u}_bounce_grad)"/>'
        f'<path d="M {fx - 36.0 * sc:.1f},{fy - 6.0 * sc:.1f} '
        f'Q {bounce_cx:.1f},{fy - 26.0 * sc:.1f} {fx + 36.0 * sc:.1f},{fy - 6.0 * sc:.1f}" '
        f'fill="none" stroke="{spec.bounce_color}" stroke-width="{2.6 * sc:.2f}" '
        f'stroke-linecap="round" opacity="{bounce_alpha * 0.52:.3f}"/>'
        f"</g>"
    )


# =============================================================================
# 2. Organic Fire/Diya/Divine Flicker Rim & Aura Glow SVG Renderer
# =============================================================================
def render_fire_flicker_rim_svg(
    cx: float,
    cy: float,
    radius: float = 180.0,
    preset: str = "yajna_fire_flicker",
    phase: float = 0.5,
    view: str = "3/4",
    facing: int = 1,
    uid: Optional[str] = None,
) -> str:
    """Render organic multi-harmonic firelight / diya / divine bounce glow & rim light.

    Designed with Ufotable / Wit Studio *satsuei* restraint:
      - Uses a 4-harmonic non-uniform ~12 Hz organic flicker wave.
      - Keeps the central facial zone completely clear (hollow-core radial glow +
        outer directional rim-light crescents + peripheral warm embers) so the
        deity's face and expression are never washed out or obscured.
    """
    x0 = _safe_float(cx, 640.0, -4000.0, 8000.0)
    y0 = _safe_float(cy, 360.0, -4000.0, 8000.0)
    rad = _safe_float(radius, 180.0, 24.0, 1400.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    face = _safe_facing(facing)
    spec = _resolve_preset(preset, "yajna_fire_flicker")
    u = _make_uid(uid, "ffr")

    flick = _organic_flicker_signal(p, spec.flicker_hz, spec.flicker_depth)
    sway = _flicker_sway_offset(p, spec.flicker_hz, spec.flicker_depth)
    pulse_r = rad * (0.94 + 0.08 * flick)

    # Light-side indicator (-1 = left lit, +1 = right lit)
    lit_side = -1.0 if (spec.light_azimuth_deg * face) <= 0.0 else 1.0
    if vw == "front":
        rim_sides = [lit_side, -lit_side * 0.65]
    elif vw == "3/4":
        rim_sides = [lit_side]
    else:  # side
        rim_sides = [lit_side]

    # Base opacity calibrated per preset so it reads vividly without washing out face
    glow_strength = _safe_float(0.30 + spec.pil_key_strength * 0.42, 0.44, 0.16, 0.62) * flick
    glow_strength = min(0.68, glow_strength)

    # Hollow-center radial aura: 0%..26% is completely transparent (protects deity face!),
    # peaking gently in the 42%..68% shoulder/halo ring and feathering out to 100%.
    halo_cy = y0 + rad * 0.08
    defs_svg = (
        f"<defs>"
        f'<radialGradient id="{u}_ring_glow" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="{spec.flicker_core_color}" stop-opacity="0.0"/>'
        f'<stop offset="28%" stop-color="{spec.flicker_core_color}" stop-opacity="0.04"/>'
        f'<stop offset="52%" stop-color="{spec.flicker_mid_color}" stop-opacity="{glow_strength * 0.48:.3f}"/>'
        f'<stop offset="76%" stop-color="{spec.flicker_outer_color}" stop-opacity="{glow_strength * 0.28:.3f}"/>'
        f'<stop offset="100%" stop-color="{spec.flicker_outer_color}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{u}_lower_bounce" cx="50%" cy="60%" r="55%">'
        f'<stop offset="0%" stop-color="{spec.flicker_core_color}" stop-opacity="{glow_strength * 0.42:.3f}"/>'
        f'<stop offset="52%" stop-color="{spec.flicker_mid_color}" stop-opacity="{glow_strength * 0.24:.3f}"/>'
        f'<stop offset="100%" stop-color="{spec.flicker_outer_color}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f'<linearGradient id="{u}_rim_grad" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.flicker_core_color}" stop-opacity="0.0"/>'
        f'<stop offset="22%" stop-color="{spec.flicker_rim_color}" stop-opacity="{min(0.82, glow_strength * 1.15):.3f}"/>'
        f'<stop offset="72%" stop-color="{spec.flicker_mid_color}" stop-opacity="{min(0.70, glow_strength * 0.92):.3f}"/>'
        f'<stop offset="100%" stop-color="{spec.flicker_outer_color}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f"</defs>"
    )

    rim_paths: List[str] = []
    for idx, side_w in enumerate(rim_sides):
        sgn = -1.0 if side_w < 0 else 1.0
        strength_mult = abs(side_w)
        # Keep rim arcs strictly on outer silhouette edge (x offset >= 0.44 * rad)
        rx_edge = x0 + sgn * (rad * (0.46 if vw != "side" else 0.38) + sway * rad * 0.03)
        rx_ctrl = x0 + sgn * (rad * (0.64 if vw != "side" else 0.56) + sway * rad * 0.04)
        top_y = y0 - rad * 0.72
        bot_y = y0 + rad * 0.88
        sw_main = max(2.2, rad * 0.024) * strength_mult * (0.88 + 0.14 * flick)
        sw_soft = sw_main * 2.5
        d_arc = f"M {rx_edge:.1f},{top_y:.1f} Q {rx_ctrl:.1f},{y0 + rad * 0.06:.1f} {rx_edge - sgn * rad * 0.08:.1f},{bot_y:.1f}"
        rim_paths.append(
            f'<path d="{d_arc}" fill="none" stroke="{spec.flicker_outer_color}" '
            f'stroke-width="{sw_soft:.2f}" stroke-linecap="round" '
            f'opacity="{min(0.42, glow_strength * 0.48 * strength_mult):.3f}"/>'
        )
        rim_paths.append(
            f'<path d="{d_arc}" fill="none" stroke="url(#{u}_rim_grad)" '
            f'stroke-width="{sw_main:.2f}" stroke-linecap="round" '
            f'opacity="{min(0.86, glow_strength * 1.12 * strength_mult):.3f}"/>'
        )
        # Secondary shoulder-to-hip glint accent
        if idx == 0:
            sh_x = x0 + sgn * rad * 0.42
            sh_ctrl = x0 + sgn * rad * 0.55
            d_sh = (
                f"M {sh_x:.1f},{y0 - rad * 0.34:.1f} "
                f"Q {sh_ctrl:.1f},{y0 + rad * 0.10:.1f} {sh_x - sgn * rad * 0.05:.1f},{y0 + rad * 0.52:.1f}"
            )
            rim_paths.append(
                f'<path d="{d_sh}" fill="none" stroke="{spec.flicker_core_color}" '
                f'stroke-width="{max(1.5, sw_main * 0.55):.2f}" stroke-linecap="round" '
                f'opacity="{min(0.75, glow_strength * 0.90):.3f}"/>'
            )

    # Floating warm fire embers / divine motes strictly outside central facial oval
    embers: List[str] = []
    num_motes = 9 if spec.flicker_depth >= 0.14 else 5
    for i in range(num_motes):
        ang = -math.pi * 0.85 + (i / max(1, num_motes - 1)) * math.pi * 1.70
        # Bias motes toward lit side and lower/mid perimeter
        orbit_r = rad * (0.68 + 0.34 * ((i * 37) % 10) / 10.0)
        rise = ((p * (1.2 + 0.35 * (i % 3)) + i * 0.17) % 1.0)
        mx = x0 + math.cos(ang) * orbit_r * 0.85 + lit_side * rad * 0.18 + math.sin(p * 6.283 + i) * 10.0
        my = y0 + rad * 0.72 - rise * rad * 1.48
        # Guard: if a mote drifts near the central face zone, push it outward
        if abs(mx - x0) < rad * 0.34 and (y0 - rad * 0.62) < my < (y0 - rad * 0.08):
            mx = x0 + (lit_side if mx <= x0 else -lit_side) * rad * 0.46
        mr = max(1.6, rad * (0.012 + 0.008 * ((i + 1) % 3))) * (0.85 + 0.25 * flick)
        m_op = (0.30 + 0.45 * math.sin(rise * math.pi)) * min(1.15, flick)
        m_col = spec.flicker_core_color if i % 3 == 0 else (
            spec.flicker_rim_color if i % 3 == 1 else spec.flicker_mid_color
        )
        embers.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.2f}" '
            f'fill="{m_col}" opacity="{min(0.84, m_op):.3f}"/>'
        )

    # Lower-body warm fire/ground bounce wash (strictly below chest so face stays untouched)
    lower_cx = x0 + lit_side * rad * 0.26
    lower_cy = y0 + rad * 0.62

    return (
        f'<g id="{u}_fire_flicker_rim" data-preset="{_esc(spec.name)}" '
        f'data-view="{_esc(vw)}" data-flicker="{flick:.3f}">'
        f"{defs_svg}"
        # Hollow-center outer warm aura ring (face-safe)
        f'<ellipse cx="{x0 + lit_side * rad * 0.10:.1f}" cy="{halo_cy:.1f}" '
        f'rx="{pulse_r * 1.08:.1f}" ry="{pulse_r * 1.18:.1f}" '
        f'fill="url(#{u}_ring_glow)"/>'
        # Lower-garment upward fire/diya bounce wash
        f'<ellipse cx="{lower_cx:.1f}" cy="{lower_cy:.1f}" '
        f'rx="{pulse_r * 0.86:.1f}" ry="{pulse_r * 0.46:.1f}" '
        f'fill="url(#{u}_lower_bounce)"/>'
        # Directional warm rim-light crescents
        f'{"".join(rim_paths)}'
        # Peripheral rising warm embers / golden motes
        f'{"".join(embers)}'
        f"</g>"
    )


# =============================================================================
# 3. Fast Vectorized PIL / NumPy Warm Directional Flicker Compositing Pass
# =============================================================================
def apply_flicker_lighting_pil(
    img: Image.Image,
    preset: str = "yajna_fire_flicker",
    phase: float = 0.5,
    source_xy: Tuple[float, float] = (0.25, 0.72),
    intensity: float = 0.65,
) -> Image.Image:
    """Apply a fast vectorized warm directional key & bounce flicker pass to a PIL image.

    Strictly obeys the warm Shin-chan crayon gamut:
      - Clamps output RGB away from pure black (>= 26 warm sepia floor) and pure
        white (<= 249 warm cream ceiling).
      - Prevents neon RGB saturation spikes and cold cyan drift.
      - Preserves alpha channel cleanly for RGBA inputs.
    """
    if not isinstance(img, Image.Image):
        raise TypeError("img must be a PIL.Image.Image instance.")

    spec = _resolve_preset(preset, "yajna_fire_flicker")
    p = _safe_phase(phase)
    inten = _safe_float(intensity, 0.65, 0.0, 1.5)

    try:
        sx = _safe_float(source_xy[0], 0.25, -0.5, 1.5)
        sy = _safe_float(source_xy[1], 0.72, -0.5, 1.5)
    except Exception:
        sx, sy = 0.25, 0.72

    has_alpha = img.mode == "RGBA"
    rgba = img.convert("RGBA")
    arr = np.asarray(rgba, dtype=np.float32)
    h, w = arr.shape[:2]
    if h == 0 or w == 0:
        return img.copy()

    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3:4]

    flick = _organic_flicker_signal(p, spec.flicker_hz, spec.flicker_depth)
    sway = _flicker_sway_offset(p, spec.flicker_hz, spec.flicker_depth)

    # Normalized coordinate grid (vectorized, fast)
    xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    # Subtle source position breathing for organic firelight
    eff_sx = np.float32(sx + sway * 0.03)
    eff_sy = np.float32(sy - abs(sway) * 0.02)

    dx = (xs - eff_sx) * np.float32(w / max(1.0, float(h)))
    dy = ys - eff_sy
    dist2 = dx * dx + dy * dy

    # 1. Warm directional key falloff from source_xy
    key_falloff = np.exp(-dist2 * np.float32(2.15)).astype(np.float32)
    # 2. Warm lower-hem ground bounce band (peaks around y in [0.68, 0.94])
    bounce_band = np.exp(-((ys - np.float32(0.80)) ** 2) * np.float32(14.0)).astype(np.float32)
    bounce_field = bounce_band * (np.float32(0.45) + np.float32(0.55) * key_falloff)
    # 3. Gentle warm sepia shadow anchor on far-opposite side
    far_field = np.clip((dist2 - np.float32(0.35)) * np.float32(0.55), 0.0, 1.0)

    key_rgb = np.array(spec.pil_key_rgb, dtype=np.float32).reshape(1, 1, 3)
    shd_rgb = np.array(spec.pil_shadow_rgb, dtype=np.float32).reshape(1, 1, 3)
    bnc_rgb = np.array(spec.pil_bounce_rgb, dtype=np.float32).reshape(1, 1, 3)

    key_w = np.float32(spec.pil_key_strength * inten * flick * 0.58)
    bnc_w = np.float32(spec.pil_bounce_strength * inten * flick * 0.42)
    shd_w = np.float32(min(0.28, 0.14 * inten * (1.15 - 0.15 * flick)))

    # Screen-like warm key lift (never clips into harsh white)
    k_mask = (key_falloff * key_w)[:, :, None]
    out = rgb + (key_rgb - rgb) * k_mask * np.float32(0.65) + key_rgb * k_mask * np.float32(0.18)

    # Lower-hem warm bounce lift
    b_mask = (bounce_field * bnc_w)[:, :, None]
    out = out + (bnc_rgb - out) * b_mask * np.float32(0.52)

    # Soft warm shadow anchor on far edges
    s_mask = (far_field * shd_w)[:, :, None]
    out = out * (np.float32(1.0) - s_mask) + shd_rgb * s_mask

    # Strict warm-crayon gamut guard:
    # Floor above pure black (warm sepia floor) and ceiling below pure white (warm cream cap)
    floor_rgb = np.array([28.0, 20.0, 16.0], dtype=np.float32).reshape(1, 1, 3)
    ceil_rgb = np.array([249.0, 241.0, 224.0], dtype=np.float32).reshape(1, 1, 3)
    out = np.maximum(out, floor_rgb)
    out = np.minimum(out, ceil_rgb)

    # Gentle desaturation guard against any accidental neon RGB spikes
    max_c = np.max(out, axis=2, keepdims=True)
    min_c = np.min(out, axis=2, keepdims=True)
    sat = (max_c - min_c) / np.maximum(max_c, np.float32(1.0))
    neon_excess = np.clip((sat - np.float32(0.84)) * np.float32(2.5), 0.0, 0.55)
    luma = (
        out[:, :, 0:1] * np.float32(0.299)
        + out[:, :, 1:2] * np.float32(0.587)
        + out[:, :, 2:3] * np.float32(0.114)
    )
    out = out * (np.float32(1.0) - neon_excess) + luma * neon_excess
    out = np.clip(out, floor_rgb, ceil_rgb)

    if has_alpha:
        merged = np.concatenate([out, alpha], axis=2).astype(np.uint8)
        return Image.fromarray(merged, mode="RGBA")
    return Image.fromarray(out.astype(np.uint8), mode="RGB")


# =============================================================================
# 4. Complete Standalone Grounded Shadow & Flicker Showcase Frame (with DEFS)
# =============================================================================
def _render_canon_figure_svg(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    cx_frac: float,
    place_y_frac: float,
    fig_scale_base: float,
    em: str,
    facing: int,
    uid: str,
) -> str:
    """Resolve and render any kit canon character cleanly across front / 3/4 / side."""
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

    sc = min(w, h) / 720.0
    cx = w * cx_frac
    py = h * place_y_frac
    fig_scale = fig_scale_base * sc

    try:
        fig = builder(uid=f"{uid}_fig", em=em, view=view, facing=facing)
        if hasattr(fig, "place") and hasattr(fig, "svg"):
            return fig.place(cx, py, fig_scale).svg()
    except Exception:
        try:
            fig = builder(uid=f"{uid}_fig", view=view)
            if hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig.place(cx, py, fig_scale).svg()
        except Exception:
            return ""
    return ""


def _render_preset_stage_svg(
    spec: ShadowLightSpec,
    w: float,
    h: float,
    gy: float,
    p: float,
    bg_hex: str,
    u: str,
) -> Tuple[str, str]:
    """Render warm Shin-chan crayon temple/courtyard/yajna/battlefield/sanctum stage."""
    sc = min(w, h) / 720.0
    flick = _organic_flicker_signal(p, spec.flicker_hz, spec.flicker_depth)
    sway = _flicker_sway_offset(p, spec.flicker_hz, spec.flicker_depth)
    pr = spec.name

    # Stage sky/wall and floor palette per preset
    if pr == "noon_temple_courtyard":
        sky_top, sky_bot = "#e5d2b2", bg_hex
        floor_top, floor_bot = "#e6cfa4", "#cfa974"
        arch_col, arch_shade = "#d4b383", "#a98254"
    elif pr == "golden_hour_long_cast":
        sky_top, sky_bot = "#d48d55", "#f4d7a0"
        floor_top, floor_bot = "#d9a96c", "#ae7844"
        arch_col, arch_shade = "#b87f4d", "#875633"
    elif pr == "yajna_fire_flicker":
        sky_top, sky_bot = "#472f26", "#7a4a33"
        floor_top, floor_bot = "#8a593c", "#5e3a27"
        arch_col, arch_shade = "#6e4430", "#45291e"
    elif pr == "battle_torch_dramatic":
        sky_top, sky_bot = "#38282b", "#663e34"
        floor_top, floor_bot = "#6b4735", "#472e24"
        arch_col, arch_shade = "#52332b", "#331f1b"
    else:  # divine_darshan_bounce or custom
        sky_top, sky_bot = "#4a3228", "#8a5a3a"
        floor_top, floor_bot = "#bd8e56", "#8c6137"
        arch_col, arch_shade = "#8f623c", "#5c3b24"

    horizon_y = gy - 78.0 * sc
    back_parts: List[str] = [
        f"<defs>"
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_floor" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{floor_top}"/>'
        f'<stop offset="100%" stop-color="{floor_bot}"/>'
        f"</linearGradient>"
        f"</defs>",
        # Base warm parchment canvas + sky wall
        f'<rect x="0" y="0" width="{w:.1f}" height="{h:.1f}" fill="{bg_hex}"/>',
        f'<rect x="0" y="0" width="{w:.1f}" height="{horizon_y + 6.0 * sc:.1f}" fill="url(#{u}_sky)"/>',
        # Carved temple pillars in background for depth
        f'<rect x="{w * 0.06:.1f}" y="{h * 0.04:.1f}" width="{56.0 * sc:.1f}" height="{horizon_y:.1f}" '
        f'fill="{arch_col}" stroke="{arch_shade}" stroke-width="{2.2 * sc:.1f}" opacity="0.82"/>',
        f'<rect x="{w * 0.88:.1f}" y="{h * 0.04:.1f}" width="{56.0 * sc:.1f}" height="{horizon_y:.1f}" '
        f'fill="{arch_col}" stroke="{arch_shade}" stroke-width="{2.2 * sc:.1f}" opacity="0.82"/>',
        # Sandstone courtyard / sanctum floor plane
        f'<rect x="0" y="{horizon_y:.1f}" width="{w:.1f}" height="{h - horizon_y:.1f}" fill="url(#{u}_floor)"/>',
        f'<line x1="0" y1="{horizon_y:.1f}" x2="{w:.1f}" y2="{horizon_y:.1f}" '
        f'stroke="{arch_shade}" stroke-width="{2.5 * sc:.1f}" opacity="0.65"/>',
    ]

    # Subtle perspective sandstone floor joints (reinforces grounded plane!)
    for frac in (0.14, 0.30, 0.50, 0.70, 0.86):
        top_x = w * (0.20 + frac * 0.60)
        bot_x = w * frac
        back_parts.append(
            f'<line x1="{top_x:.1f}" y1="{horizon_y:.1f}" x2="{bot_x:.1f}" y2="{h:.1f}" '
            f'stroke="{arch_shade}" stroke-width="{1.4 * sc:.1f}" opacity="0.28"/>'
        )
    for row_frac in (0.25, 0.56, 0.84):
        ry = horizon_y + (h - horizon_y) * row_frac
        back_parts.append(
            f'<line x1="0" y1="{ry:.1f}" x2="{w:.1f}" y2="{ry:.1f}" '
            f'stroke="{arch_shade}" stroke-width="{1.3 * sc:.1f}" opacity="0.24"/>'
        )

    # Preset-specific sun / temple / sanctum light source props
    fore_parts: List[str] = []
    if pr == "golden_hour_long_cast":
        sun_x, sun_y = w * 0.16, h * 0.28
        back_parts.append(
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{76.0 * sc:.1f}" '
            f'fill="#f6dca0" opacity="0.48"/>'
        )
        back_parts.append(
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{42.0 * sc:.1f}" '
            f'fill="#f7e6bf" opacity="0.78"/>'
        )
    elif pr == "noon_temple_courtyard":
        # Soft overhead sunlit courtyard radial pool
        back_parts.append(
            f'<defs><radialGradient id="{u}_noon_pool" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f6e7c4" stop-opacity="0.52"/>'
            f'<stop offset="65%" stop-color="#f2ddb0" stop-opacity="0.24"/>'
            f'<stop offset="100%" stop-color="#e6cfa4" stop-opacity="0.0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="{w * 0.50:.1f}" cy="{gy + 8.0 * sc:.1f}" '
            f'rx="{330.0 * sc:.1f}" ry="{62.0 * sc:.1f}" fill="url(#{u}_noon_pool)"/>'
        )
    elif pr == "yajna_fire_flicker":
        # Foreground sacred havan / yajna kund on left-lower foreground
        kx, ky = w * 0.24, gy + 16.0 * sc
        fl_h = (64.0 * sc) * flick
        fl_sw = sway * 16.0 * sc
        # Stepped brick altar base + contact AO
        fore_parts.append(
            f'<ellipse cx="{kx:.1f}" cy="{ky + 26.0 * sc:.1f}" rx="{86.0 * sc:.1f}" ry="{16.0 * sc:.1f}" '
            f'fill="#2a1c16" opacity="0.72"/>'
        )
        fore_parts.append(
            f'<polygon points="{kx - 74 * sc:.1f},{ky + 24 * sc:.1f} {kx + 74 * sc:.1f},{ky + 24 * sc:.1f} '
            f'{kx + 58 * sc:.1f},{ky - 8 * sc:.1f} {kx - 58 * sc:.1f},{ky - 8 * sc:.1f}" '
            f'fill="#9c5434" stroke="#45271c" stroke-width="{2.5 * sc:.1f}"/>'
        )
        fore_parts.append(
            f'<rect x="{kx - 66 * sc:.1f}" y="{ky - 16 * sc:.1f}" width="{132 * sc:.1f}" height="{12 * sc:.1f}" '
            f'rx="{3 * sc:.1f}" fill="#b8693e" stroke="#45271c" stroke-width="{2.2 * sc:.1f}"/>'
        )
        # Organic multi-layered flickering yajna flames
        fore_parts.append(
            f'<path d="M {kx - 36 * sc:.1f},{ky - 14 * sc:.1f} '
            f'Q {kx - 28 * sc + fl_sw * 0.6:.1f},{ky - 14 * sc - fl_h * 0.72:.1f} '
            f'{kx + fl_sw:.1f},{ky - 14 * sc - fl_h:.1f} '
            f'Q {kx + 32 * sc + fl_sw * 0.5:.1f},{ky - 14 * sc - fl_h * 0.68:.1f} '
            f'{kx + 36 * sc:.1f},{ky - 14 * sc:.1f} Z" fill="#d96330" opacity="0.90"/>'
        )
        fore_parts.append(
            f'<path d="M {kx - 22 * sc:.1f},{ky - 14 * sc:.1f} '
            f'Q {kx - 14 * sc + fl_sw * 0.4:.1f},{ky - 14 * sc - fl_h * 0.55:.1f} '
            f'{kx + fl_sw * 0.7:.1f},{ky - 14 * sc - fl_h * 0.74:.1f} '
            f'Q {kx + 18 * sc + fl_sw * 0.4:.1f},{ky - 14 * sc - fl_h * 0.52:.1f} '
            f'{kx + 22 * sc:.1f},{ky - 14 * sc:.1f} Z" fill="#f0a846" opacity="0.94"/>'
        )
        fore_parts.append(
            f'<path d="M {kx - 10 * sc:.1f},{ky - 14 * sc:.1f} '
            f'Q {kx + fl_sw * 0.3:.1f},{ky - 14 * sc - fl_h * 0.45:.1f} '
            f'{kx + 10 * sc:.1f},{ky - 14 * sc:.1f} Z" fill="#f7e3ab" opacity="0.95"/>'
        )
    elif pr == "battle_torch_dramatic":
        # Battlefield flaming mashal torch on left with iron brazier cup & warm fire bloom
        tx, ty = w * 0.21, gy - 128.0 * sc
        fl_h = (82.0 * sc) * flick
        fl_sw = sway * 22.0 * sc
        fore_parts.append(
            f'<defs><radialGradient id="{u}_torch_bloom" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f4c76e" stop-opacity="0.46"/>'
            f'<stop offset="52%" stop-color="#d96a30" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="#b8462a" stop-opacity="0.0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{tx + 8 * sc:.1f}" cy="{ty - 24 * sc:.1f}" r="{105 * sc * flick:.1f}" '
            f'fill="url(#{u}_torch_bloom)"/>'
        )
        fore_parts.append(
            f'<ellipse cx="{tx:.1f}" cy="{gy + 22 * sc:.1f}" rx="{28 * sc:.1f}" ry="{7.5 * sc:.1f}" '
            f'fill="#281b17" opacity="0.78"/>'
        )
        fore_parts.append(
            f'<line x1="{tx:.1f}" y1="{gy + 22 * sc:.1f}" x2="{tx + 8 * sc:.1f}" y2="{ty + 4 * sc:.1f}" '
            f'stroke="#4a2e22" stroke-width="{9.5 * sc:.1f}" stroke-linecap="round"/>'
        )
        fore_parts.append(
            f'<polygon points="{tx - 16 * sc:.1f},{ty - 4 * sc:.1f} {tx + 32 * sc:.1f},{ty - 4 * sc:.1f} '
            f'{tx + 22 * sc:.1f},{ty + 14 * sc:.1f} {tx - 6 * sc:.1f},{ty + 14 * sc:.1f}" '
            f'fill="#6b4432" stroke="#301e17" stroke-width="{2.2 * sc:.1f}"/>'
        )
        fore_parts.append(
            f'<path d="M {tx - 14 * sc:.1f},{ty - 4 * sc:.1f} '
            f'Q {tx - 6 * sc + fl_sw * 0.5:.1f},{ty - fl_h * 0.65:.1f} {tx + 8 * sc + fl_sw:.1f},{ty - fl_h:.1f} '
            f'Q {tx + 26 * sc + fl_sw * 0.6:.1f},{ty - fl_h * 0.60:.1f} {tx + 30 * sc:.1f},{ty - 4 * sc:.1f} Z" '
            f'fill="#cf522b" opacity="0.92"/>'
        )
        fore_parts.append(
            f'<path d="M {tx - 5 * sc:.1f},{ty - 4 * sc:.1f} '
            f'Q {tx + 4 * sc + fl_sw * 0.4:.1f},{ty - fl_h * 0.58:.1f} {tx + 9 * sc + fl_sw * 0.7:.1f},{ty - fl_h * 0.76:.1f} '
            f'Q {tx + 20 * sc + fl_sw * 0.4:.1f},{ty - fl_h * 0.52:.1f} {tx + 21 * sc:.1f},{ty - 4 * sc:.1f} Z" '
            f'fill="#f2b852" opacity="0.95"/>'
        )
        fore_parts.append(
            f'<path d="M {tx + 2 * sc:.1f},{ty - 4 * sc:.1f} '
            f'Q {tx + 8 * sc + fl_sw * 0.3:.1f},{ty - fl_h * 0.46:.1f} {tx + 14 * sc:.1f},{ty - 4 * sc:.1f} Z" '
            f'fill="#f7e3ab" opacity="0.96"/>'
        )
    elif pr == "divine_darshan_bounce":
        # Twin brass sanctum diyas flanking the foreground
        for dx_frac in (0.23, 0.77):
            dx_p, dy_p = w * dx_frac, gy + 18.0 * sc
            fl_h = (28.0 * sc) * flick
            fore_parts.append(
                f'<ellipse cx="{dx_p:.1f}" cy="{dy_p + 12 * sc:.1f}" rx="{34 * sc:.1f}" ry="{8 * sc:.1f}" '
                f'fill="#33231a" opacity="0.58"/>'
            )
            fore_parts.append(
                f'<path d="M {dx_p - 26 * sc:.1f},{dy_p:.1f} Q {dx_p:.1f},{dy_p + 14 * sc:.1f} '
                f'{dx_p + 26 * sc:.1f},{dy_p:.1f} Z" fill="#c98b3c" stroke="#5c3a1e" stroke-width="{2.0 * sc:.1f}"/>'
            )
            fore_parts.append(
                f'<path d="M {dx_p - 7 * sc:.1f},{dy_p - 2 * sc:.1f} '
                f'Q {dx_p + sway * 5 * sc:.1f},{dy_p - fl_h:.1f} {dx_p + 7 * sc:.1f},{dy_p - 2 * sc:.1f} Z" '
                f'fill="#f5cf74" opacity="0.95"/>'
            )

    return "".join(back_parts), "".join(fore_parts)


def grounded_shadow_flicker_frame(
    preset: str = "yajna_fire_flicker",
    canon: str = "rama",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG frame with grounded contact AO,
    foreshortened cast shadow, bounce lift, and dynamic fire/divine flicker rim.

    Cleanly embeds `crayon_human.DEFS` inside `<defs>` with zero duplicate IDs,
    full NaN/Inf safety, XML-escaped metadata, and zero border clipping.
    """
    w = _safe_float(width, 1280.0, 160.0, 4096.0)
    h = _safe_float(height, 720.0, 120.0, 4096.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    spec = _resolve_preset(preset, "yajna_fire_flicker")
    bg_hex = _safe_hex_color(bg, SHADOW_FLICKER_PALETTE["parchment_canvas"])
    u = _make_uid(uid, "gsff")
    sc = min(w, h) / 720.0

    # Align character feet directly onto the grounded contact AO plane
    cx_frac = 0.52 if spec.name in ("yajna_fire_flicker", "battle_torch_dramatic") else (
        0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.46)
    )
    gy_frac = 0.825
    place_y_frac = 0.365
    cx = w * cx_frac
    gy = h * gy_frac
    facing = 1

    # Embed crayon_human.DEFS cleanly inside <defs>
    crayon_defs = ""
    if _crayon_human is not None and hasattr(_crayon_human, "DEFS"):
        crayon_defs = str(_crayon_human.DEFS)

    stage_back, stage_fore = _render_preset_stage_svg(spec, w, h, gy, p, bg_hex, u)

    # 1. Grounded contact AO + directional cast shadow + ankle bounce light
    shadow_svg = render_grounded_contact_shadow_svg(
        foot_x=cx,
        foot_y=gy + 2.0 * sc,
        preset=spec.name,
        phase=p,
        view=vw,
        facing=facing,
        scale=sc,
        elevation_px=0.0,
        uid=f"{u}_sh",
    )

    # 2. Canon deity / hero character
    em = "serene" if spec.name in ("noon_temple_courtyard", "divine_darshan_bounce") else "determined"
    fig_svg = _render_canon_figure_svg(
        canon=canon,
        view=vw,
        w=w,
        h=h,
        cx_frac=cx_frac,
        place_y_frac=place_y_frac,
        fig_scale_base=0.285,
        em=em,
        facing=facing,
        uid=f"{u}_ch",
    )

    # 3. Non-face-obscuring fire/diya/divine flicker rim & aura glow
    flicker_svg = render_fire_flicker_rim_svg(
        cx=cx,
        cy=gy - 210.0 * sc,
        radius=185.0 * sc,
        preset=spec.name,
        phase=p,
        view=vw,
        facing=facing,
        uid=f"{u}_fl",
    )

    # Clean, XML-escaped inset badge inside safe margins (zero border clipping)
    pad = 18.0 * sc
    badge_label = _esc(f"{spec.name.replace('_', ' ').title()}  |  {vw.upper()}  |  {str(canon or 'none').title()}")
    badge_w = min(w - 2.0 * pad, max(240.0 * sc, len(badge_label) * 8.4 * sc + 34.0 * sc))
    badge_h = 32.0 * sc
    badge_svg = (
        f'<g id="{u}_badge">'
        f'<rect x="{pad:.1f}" y="{pad:.1f}" width="{badge_w:.1f}" height="{badge_h:.1f}" '
        f'rx="{10.0 * sc:.1f}" fill="{SHADOW_FLICKER_PALETTE["pill_bg"]}" '
        f'stroke="{SHADOW_FLICKER_PALETTE["pill_border"]}" stroke-width="{1.6 * sc:.1f}" opacity="0.88"/>'
        f'<text x="{pad + 14.0 * sc:.1f}" y="{pad + 21.5 * sc:.1f}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{13.5 * sc:.1f}" font-weight="600" '
        f'fill="{SHADOW_FLICKER_PALETTE["pill_text"]}">{badge_label}</text>'
        f"</g>"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w_int}" height="{h_int}" viewBox="0 0 {w_int} {h_int}" '
        f'data-module="anime_grounded_shadows_flicker" data-version="{__version__}" '
        f'data-preset="{_esc(spec.name)}" data-view="{_esc(vw)}">'
        f"<defs>{crayon_defs}</defs>"
        f"{stage_back}"
        f"{shadow_svg}"
        f"{fig_svg}"
        f"{stage_fore}"
        f"{flicker_svg}"
        f"{badge_svg}"
        f"</svg>"
    )


# =============================================================================
# Structured Usage Documentation
# =============================================================================
USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_grounded_shadows_flicker",
    "version": __version__,
    "palette_contract": (
        "Strictly warm grainy Shin-chan crayon gamut: warm sepia-ink shadows, parchment/sandstone "
        "highlights, saffron/vermilion firelight. Zero pure-black, zero pure-white, zero neon RGB, "
        "zero cold cyan."
    ),
    "when_to_use": [
        "Grounding standing, walking, combat-ready, or leaping characters onto temple floors, courtyards, or battlefields with realistic contact AO and elevation-aware shadow softening.",
        "Adding Ufotable / Wit / MAPPA satsuei-style directional foreshortened cast shadows that match sun, yajna fire, torch, or sanctum diya light angles.",
        "Layering organic 12 Hz multi-harmonic firelight or divine darshan flicker rim glow around silhouettes without obscuring the deity's face.",
        "Applying fast vectorized warm directional key and lower-hem bounce lighting to rendered PIL frames during final compositing.",
    ],
    "avoid_when": [
        "Characters are framed in tight extreme-close-up headshots where feet and ground plane are completely off-screen (use render_fire_flicker_rim_svg or apply_flicker_lighting_pil alone instead of contact AO).",
        "Pure abstract cosmic void shots with no ground surface (skip render_grounded_contact_shadow_svg or pass high elevation_px).",
    ],
    "how_to_extend": (
        "Instantiate a custom ShadowLightSpec(...) using warm-crayon hex colors and register it via "
        "register_shadow_preset('my_custom_preset', spec). Remove temporary presets with "
        "unregister_shadow_preset('my_custom_preset') (the 5 built-in presets are protected)."
    ),
    "recommended_views": ["front", "3/4", "side"],
    "recommended_sfx": {
        "noon_temple_courtyard": ["temple_bell_ghanta", "petal_wind_chime"],
        "golden_hour_long_cast": ["petal_wind_chime", "shankha_conch_blow"],
        "yajna_fire_flicker": ["fire_whoosh_ignite", "temple_bell_ghanta"],
        "battle_torch_dramatic": ["fire_whoosh_ignite", "impact_thunder_thump"],
        "divine_darshan_bounce": ["temple_bell_ghanta", "astra_charge_hum"],
    },
    "presets": list(SHADOW_LIGHT_PRESETS.keys()),
}
