"""anime_living_ambience_fx.py — Living Environmental Micro-Life, Sacred Fire/Yajna
& Temple Ambience Module (v62.0.0).

Researched Anime Realism Principles (Studio Ghibli / Makoto Shinkai / Shin-chan
theatrical films): even in still dialogue, meditation, or devotional shots, tiny
organic life cues make the Indian mythological world feel breathing and alive.

Core render primitives (all strictly calibrated to the warm grainy Shin-chan
crayon palette — zero pure black, zero pure white, zero neon RGB, zero cold cyan):

1. `render_yajna_fire_plume_svg`:
   Layered 12 Hz hand-drawn sacred *Yajna / Havan* flame tongues (warm ivory core
   -> saffron-gold -> vermilion tip), optional stepped terracotta *havan kund*,
   curling sepia-smoke ribbons, rising spiral embers, and subtle heat-shimmer arcs.
2. `render_diya_lamp_row_svg`:
   Warm terracotta *diya* oil-lamp rows with independently phase-offset 12 Hz
   flickering flame teardrops, grounded contact shadows, and soft warm-amber
   radial light halos.
3. `render_dusk_fireflies_svg`:
   Softly bobbing warm-gold twilight fireflies (*jugnu*) with independent organic
   drift orbits and pulsing multi-ring glow halos for dusk forest/ashram scenes.
4. `render_distant_birds_svg`:
   Flocking temple doves and distant V-wing birds gliding across sky horizons
   with gentle wing-beat phase offsets and atmospheric depth fade.
5. `render_incense_ribbon_svg`:
   Sinusoidal drifting sandalwood (*agarbatti / dhoop*) smoke ribbons with smooth
   opacity taper and warm sunlit dust motes — strictly restrained with an explicit
   face-clearance guard so smoke NEVER crosses a character's face.

Extensible Architecture:
- Typed `@dataclass(frozen=True)` `AmbiencePresetSpec` + `AMBIENCE_PRESETS`
  registry (`yajna_sacred_hearth`, `aarti_diya_sanctum`, `twilight_jugnu_forest`,
  `ashram_incense_dawn`, `temple_horizon_birds`) with `register_ambience_preset`,
  `unregister_ambience_preset`, `list_ambience_presets`, `get_ambience_preset`.
- Standalone showcase builder `living_ambience_frame(...)` with embedded
  `crayon_human.DEFS`, `front`/`3/4`/`side` parity, full NaN/Inf safety, automatic
  unique SVG IDs when `uid=None`, XML-escaped labels, and zero border clipping.
"""

from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape as _xml_escape

try:
    import crayon_human as _crayon_human
except Exception:  # pragma: no cover
    _crayon_human = None  # type: ignore[assignment]


__version__ = "62.0.0"

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

# =============================================================================
# Warm Grainy Shin-chan Crayon Palette Tokens (Strictly Audited)
# =============================================================================
AMBIENCE_PALETTE: Dict[str, str] = {
    # Warm sepia inks & grounded shadows
    "ink_deep": "#2c1f18",
    "ink_sepia": "#3d2a20",
    "ink_umber": "#543b2c",
    "ink_soft": "#6e513e",
    # Warm parchment & sunlit ivory highlights
    "parchment_bg": "#f4ead6",
    "parchment_warm": "#ede0c5",
    "ivory_flame": "#faf0d2",
    "cream_glow": "#f6e5bc",
    "sunbeam_gold": "#f5d78c",
    "dust_mote_gold": "#f2cb72",
    # Sacred Yajna fire & ember hierarchy
    "flame_core": "#faf0d2",
    "flame_saffron": "#f2b249",
    "flame_amber": "#e58835",
    "flame_vermilion": "#d4572c",
    "flame_crimson": "#b84026",
    "ember_bright": "#f5c55d",
    "ember_deep": "#d96530",
    "heat_shimmer": "#f3d598",
    # Havan kund terracotta & ashram masonry
    "kund_brick": "#b05c38",
    "kund_brick_light": "#c97449",
    "kund_brick_shade": "#7d3d25",
    "kund_ash": "#8a7562",
    "wood_log": "#5e3c28",
    "wood_char": "#3d261b",
    # Temple diya oil lamps
    "diya_clay": "#b8603a",
    "diya_clay_light": "#cf7b50",
    "diya_clay_rim": "#8a4226",
    "diya_oil": "#6e4726",
    "diya_halo_inner": "#f7dc94",
    "diya_halo_mid": "#eba84b",
    "diya_halo_outer": "#cf7434",
    # Sandalwood incense smoke (warm sepia-taupe, never cold grey)
    "smoke_light": "#dfd1ba",
    "smoke_mid": "#baa68c",
    "smoke_warm": "#99826a",
    "incense_stick": "#6e4830",
    "incense_tip": "#d95b2b",
    "brass_holder": "#c9953e",
    "brass_shade": "#8c6124",
    # Twilight fireflies (Jugnu) & dusk forest
    "jugnu_core": "#faf0c8",
    "jugnu_gold": "#f2cb63",
    "jugnu_amber": "#d99438",
    "dusk_sky_top": "#382d3b",
    "dusk_sky_mid": "#573f4b",
    "dusk_sky_bot": "#8f5f58",
    "dusk_horizon": "#c78962",
    "forest_deep": "#2b3d27",
    "forest_mid": "#3f5734",
    "forest_leaf": "#597344",
    "forest_floor": "#3d3326",
    # Distant temple birds & dawn/horizon skies
    "bird_near": "#4a362c",
    "bird_mid": "#6b5244",
    "bird_far": "#8f7562",
    "dawn_sky_top": "#d99d6a",
    "dawn_sky_mid": "#ecc28c",
    "dawn_sky_bot": "#f5e3be",
    "horizon_sky_top": "#cc8658",
    "horizon_sky_mid": "#e8b474",
    "horizon_sky_bot": "#f4d8a2",
    "temple_sil_far": "#8c6248",
    "temple_sil_mid": "#6e4a36",
    "sandstone_light": "#e3cca2",
    "sandstone_mid": "#caa978",
    "sandstone_dark": "#9e7a4e",
    # Sanctum interior
    "sanctum_wall_top": "#452e26",
    "sanctum_wall_mid": "#6e4633",
    "sanctum_floor_top": "#9c6b46",
    "sanctum_floor_bot": "#6e472d",
    # Badge UI
    "pill_bg": "#38261d",
    "pill_border": "#d9a252",
    "pill_text": "#f6e7c8",
}

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# =============================================================================
# Safety & Sanitization Helpers
# =============================================================================
def _safe_float(
    val: Any,
    default: float,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    """Coerce value to a finite float, replacing NaN/Inf/invalid with default."""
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


def _safe_int(
    val: Any,
    default: int,
    lo: Optional[int] = None,
    hi: Optional[int] = None,
) -> int:
    """Coerce value to a bounded integer safely."""
    f = _safe_float(val, float(default))
    i = int(round(f))
    if lo is not None and i < lo:
        i = lo
    if hi is not None and i > hi:
        i = hi
    return i


def _safe_phase(phase: Any, default: float = 0.5) -> float:
    """Normalize animation phase into [0.0, 1.0) safely (NaN/Inf -> default)."""
    p = _safe_float(phase, default)
    return p % 1.0


def _norm_view(view: Any, default: str = "3/4") -> str:
    """Normalize view selector to 'front', '3/4', or 'side'."""
    raw = str(view or "").strip().lower().replace("_", "/").replace("-", "/")
    if raw in ("front", "f", "frontal", "0"):
        return "front"
    if raw in ("side", "s", "profile", "lateral", "90"):
        return "side"
    if raw in ("3/4", "34", "three/quarter", "threequarter", "hero", "45"):
        return "3/4"
    return default


def _make_uid(uid: Optional[str], prefix: str = "amb") -> str:
    """Generate a guaranteed-unique, XML-safe SVG ID prefix when uid is None."""
    if uid is not None and str(uid).strip():
        cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
        if cleaned and not cleaned[0].isalpha():
            cleaned = f"{prefix}_{cleaned}"
        return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _esc(text: Any) -> str:
    """XML-escape text and attribute values cleanly."""
    return _xml_escape(str(text if text is not None else ""), {'"': "&quot;", "'": "&apos;"})


def _safe_hex(color: Any, fallback: str = "#f4ead6") -> str:
    """Validate hex color against the warm Shin-chan crayon gamut."""
    if isinstance(color, str):
        c = color.strip().lower()
        if _HEX_RE.match(c):
            r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
            if max(r, g, b) <= 14 or min(r, g, b) >= 252:
                return fallback
            mx = max(r, g, b) / 255.0
            mn = min(r, g, b) / 255.0
            d = mx - mn
            sat = 0.0 if mx <= 1e-6 else d / mx
            if sat >= 0.92 and mx >= 0.95:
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


def _flicker_12hz(phase: float, seed: float = 0.0, depth: float = 0.16) -> float:
    """Non-uniform ~12 Hz multi-harmonic organic flame flicker in [1-depth, 1+depth].

    At a 3-second loop (72 frames @ 24 fps), 12 Hz corresponds to 36 half-steps
    or 12 full organic cycles per second; we lock harmonics to integer loop
    multiples so 3-second loops seam cleanly while preserving lively 12 Hz rhythm.
    """
    tau = 2.0 * math.pi
    s = _safe_float(seed, 0.0)
    d = _safe_float(depth, 0.16, 0.0, 0.45)
    w1 = math.sin(tau * (6.0 * phase) + s)
    w2 = 0.52 * math.sin(tau * (12.0 * phase) + s * 1.73 + 0.8)
    w3 = 0.28 * math.cos(tau * (18.0 * phase) - s * 2.11 + 1.4)
    norm = (w1 + w2 + w3) / 1.80
    return 1.0 + d * norm


def _flame_sway_12hz(phase: float, seed: float = 0.0) -> float:
    """Organic lateral flame tongue sway in [-1.0, 1.0]."""
    tau = 2.0 * math.pi
    s = _safe_float(seed, 0.0)
    v = (
        0.65 * math.sin(tau * (3.0 * phase) + s)
        + 0.35 * math.cos(tau * (6.0 * phase) + s * 1.41 + 0.6)
    )
    return max(-1.0, min(1.0, v))


# =============================================================================
# 1. Typed AmbiencePresetSpec & Extensible Registry
# =============================================================================
@dataclass(frozen=True)
class AmbiencePresetSpec:
    """Configuration for a living environmental micro-life & ambience preset."""

    name: str
    title: str
    mood: str
    # Active element toggles
    enable_yajna: bool = False
    enable_diyas: bool = False
    enable_fireflies: bool = False
    enable_birds: bool = False
    enable_incense: bool = False
    enable_sunbeams: bool = False
    # Tuning parameters
    yajna_scale: float = 1.0
    diya_count: int = 7
    firefly_count: int = 18
    bird_count: int = 7
    incense_ribbons: int = 2
    flicker_depth: float = 0.16
    wind_drift: float = 0.35
    # Warm crayon stage palette
    sky_top: str = "#472f26"
    sky_mid: str = "#6e4633"
    sky_bot: str = "#8f5c3e"
    floor_top: str = "#8f5e3e"
    floor_bot: str = "#633e29"
    arch_color: str = "#784d35"
    arch_shade: str = "#472b1e"
    accent_glow: str = "#f2b249"
    default_emotion: str = "serene"
    recommended_sfx: Tuple[str, ...] = ("temple_bell_ghanta",)


_BUILTIN_PRESET_NAMES: Tuple[str, ...] = (
    "yajna_sacred_hearth",
    "aarti_diya_sanctum",
    "twilight_jugnu_forest",
    "ashram_incense_dawn",
    "temple_horizon_birds",
)

AMBIENCE_PRESETS: Dict[str, AmbiencePresetSpec] = {
    "yajna_sacred_hearth": AmbiencePresetSpec(
        name="yajna_sacred_hearth",
        title="Yajna Sacred Hearth",
        mood="devotional_fire",
        enable_yajna=True,
        enable_diyas=True,
        enable_fireflies=False,
        enable_birds=False,
        enable_incense=True,
        enable_sunbeams=False,
        yajna_scale=1.12,
        diya_count=4,
        firefly_count=0,
        bird_count=0,
        incense_ribbons=1,
        flicker_depth=0.18,
        wind_drift=0.28,
        sky_top="#422b24",
        sky_mid="#694130",
        sky_bot="#8c5538",
        floor_top="#966341",
        floor_bot="#633d28",
        arch_color="#7a4c34",
        arch_shade="#45291d",
        accent_glow="#f2b249",
        default_emotion="serene",
        recommended_sfx=("fire_whoosh_ignite", "temple_bell_ghanta"),
    ),
    "aarti_diya_sanctum": AmbiencePresetSpec(
        name="aarti_diya_sanctum",
        title="Aarti Diya Sanctum",
        mood="sanctum_warmth",
        enable_yajna=False,
        enable_diyas=True,
        enable_fireflies=False,
        enable_birds=False,
        enable_incense=True,
        enable_sunbeams=False,
        yajna_scale=0.0,
        diya_count=9,
        firefly_count=0,
        bird_count=0,
        incense_ribbons=2,
        flicker_depth=0.15,
        wind_drift=0.18,
        sky_top="#3e2824",
        sky_mid="#5e3a2d",
        sky_bot="#855238",
        floor_top="#a8764b",
        floor_bot="#734b2e",
        arch_color="#855638",
        arch_shade="#4a2e1e",
        accent_glow="#f5cf74",
        default_emotion="serene",
        recommended_sfx=("temple_bell_ghanta", "shankha_conch_blow"),
    ),
    "twilight_jugnu_forest": AmbiencePresetSpec(
        name="twilight_jugnu_forest",
        title="Twilight Jugnu Forest",
        mood="twilight_quiet",
        enable_yajna=False,
        enable_diyas=True,
        enable_fireflies=True,
        enable_birds=False,
        enable_incense=False,
        enable_sunbeams=False,
        yajna_scale=0.0,
        diya_count=3,
        firefly_count=22,
        bird_count=0,
        incense_ribbons=0,
        flicker_depth=0.14,
        wind_drift=0.22,
        sky_top="#382d3b",
        sky_mid="#573f4b",
        sky_bot="#996758",
        floor_top="#4a402e",
        floor_bot="#332c20",
        arch_color="#3f5434",
        arch_shade="#293824",
        accent_glow="#f2cb63",
        default_emotion="serene",
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta"),
    ),
    "ashram_incense_dawn": AmbiencePresetSpec(
        name="ashram_incense_dawn",
        title="Ashram Incense Dawn",
        mood="morning_calm",
        enable_yajna=False,
        enable_diyas=True,
        enable_fireflies=False,
        enable_birds=True,
        enable_incense=True,
        enable_sunbeams=True,
        yajna_scale=0.0,
        diya_count=3,
        firefly_count=0,
        bird_count=5,
        incense_ribbons=2,
        flicker_depth=0.12,
        wind_drift=0.34,
        sky_top="#cf9261",
        sky_mid="#e8be86",
        sky_bot="#f4dfba",
        floor_top="#d9ba89",
        floor_bot="#b58f5e",
        arch_color="#b88c5c",
        arch_shade="#7d5a39",
        accent_glow="#f5d78c",
        default_emotion="serene",
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta"),
    ),
    "temple_horizon_birds": AmbiencePresetSpec(
        name="temple_horizon_birds",
        title="Temple Horizon Birds",
        mood="golden_expanse",
        enable_yajna=False,
        enable_diyas=False,
        enable_fireflies=False,
        enable_birds=True,
        enable_incense=False,
        enable_sunbeams=True,
        yajna_scale=0.0,
        diya_count=0,
        firefly_count=0,
        bird_count=11,
        incense_ribbons=0,
        flicker_depth=0.10,
        wind_drift=0.45,
        sky_top="#c47e52",
        sky_mid="#e3ab6d",
        sky_bot="#f4d7a0",
        floor_top="#cfa872",
        floor_bot="#a37a49",
        arch_color="#8a5f42",
        arch_shade="#5c3b28",
        accent_glow="#f6dc96",
        default_emotion="serene",
        recommended_sfx=("petal_wind_chime", "shankha_conch_blow"),
    ),
}


def list_ambience_presets() -> List[str]:
    """Return all registered ambience preset names."""
    return list(AMBIENCE_PRESETS.keys())


def get_ambience_preset(name: str) -> AmbiencePresetSpec:
    """Fetch a registered AmbiencePresetSpec by name (case-insensitive)."""
    key = str(name or "").strip().lower()
    if key in AMBIENCE_PRESETS:
        return AMBIENCE_PRESETS[key]
    raise KeyError(
        f"Unknown ambience preset {name!r}. Available: {', '.join(list_ambience_presets())}"
    )


def register_ambience_preset(
    name: str,
    spec: AmbiencePresetSpec,
    overwrite: bool = False,
) -> AmbiencePresetSpec:
    """Register a custom AmbiencePresetSpec in AMBIENCE_PRESETS."""
    key = str(name or "").strip().lower()
    if not key:
        raise ValueError("Ambience preset name must be a non-empty string.")
    if not isinstance(spec, AmbiencePresetSpec):
        raise TypeError("spec must be an AmbiencePresetSpec instance.")
    if key in AMBIENCE_PRESETS and not overwrite:
        raise ValueError(
            f"Ambience preset {key!r} already exists. Pass overwrite=True to replace."
        )
    sanitized = replace(
        spec,
        name=key,
        sky_top=_safe_hex(spec.sky_top, "#472f26"),
        sky_mid=_safe_hex(spec.sky_mid, "#6e4633"),
        sky_bot=_safe_hex(spec.sky_bot, "#8f5c3e"),
        floor_top=_safe_hex(spec.floor_top, "#8f5e3e"),
        floor_bot=_safe_hex(spec.floor_bot, "#633e29"),
        arch_color=_safe_hex(spec.arch_color, "#784d35"),
        arch_shade=_safe_hex(spec.arch_shade, "#472b1e"),
        accent_glow=_safe_hex(spec.accent_glow, "#f2b249"),
    )
    AMBIENCE_PRESETS[key] = sanitized
    return sanitized


def unregister_ambience_preset(name: str) -> bool:
    """Remove a custom ambience preset (built-in presets are protected)."""
    key = str(name or "").strip().lower()
    if key in _BUILTIN_PRESET_NAMES:
        raise ValueError(f"Cannot unregister built-in ambience preset {key!r}.")
    if key in AMBIENCE_PRESETS:
        del AMBIENCE_PRESETS[key]
        return True
    return False


def _resolve_preset(preset: Any, fallback: str = "yajna_sacred_hearth") -> AmbiencePresetSpec:
    if isinstance(preset, AmbiencePresetSpec):
        return preset
    key = str(preset or fallback).strip().lower()
    if key in AMBIENCE_PRESETS:
        return AMBIENCE_PRESETS[key]
    return AMBIENCE_PRESETS[fallback]


# =============================================================================
# 2. Core Living Micro-Life SVG Primitives
# =============================================================================
def render_yajna_fire_plume_svg(
    cx: float = 320.0,
    cy: float = 590.0,
    scale: float = 1.0,
    phase: float = 0.5,
    wind_drift: float = 0.28,
    flicker_depth: float = 0.18,
    include_kund: bool = True,
    ember_count: int = 12,
    smoke_ribbons: int = 2,
    uid: Optional[str] = None,
) -> str:
    """Render a layered 12 Hz hand-drawn sacred Yajna / Havan fire & rising embers.

    Features:
    - Optional stepped terracotta *havan kund* with crossed samidha logs and warm AO.
    - Soft warm-amber radiant firelight bloom.
    - Multi-tongue 12 Hz organic flames (warm ivory core -> saffron-gold -> vermilion tip).
    - Curling sepia-smoke ribbons drifting upward with sinusoidal wind lag.
    - Rising spiral embers with tiny warm halos.
    - Subtle warm heat-shimmer wave arcs above the fire crown.
    """
    x = _safe_float(cx, 320.0, -4000.0, 8000.0)
    y = _safe_float(cy, 590.0, -4000.0, 8000.0)
    sc = _safe_float(scale, 1.0, 0.15, 5.0)
    p = _safe_phase(phase)
    drift = _safe_float(wind_drift, 0.28, -1.5, 1.5)
    f_depth = _safe_float(flicker_depth, 0.18, 0.02, 0.40)
    n_embers = _safe_int(ember_count, 12, 0, 48)
    n_smoke = _safe_int(smoke_ribbons, 2, 0, 5)
    u = _make_uid(uid, "yajna")

    flick_main = _flicker_12hz(p, seed=0.3, depth=f_depth)
    flick_l = _flicker_12hz(p, seed=1.9, depth=f_depth * 1.1)
    flick_r = _flicker_12hz(p, seed=3.4, depth=f_depth * 1.05)
    sway = _flame_sway_12hz(p, seed=0.7) * 14.0 * sc + drift * 18.0 * sc

    pal = AMBIENCE_PALETTE
    parts: List[str] = [
        f'<g id="{u}_root">',
        f"<defs>"
        f'<radialGradient id="{u}_bloom" cx="50%" cy="56%" r="52%">'
        f'<stop offset="0%" stop-color="{pal["ivory_flame"]}" stop-opacity="0.52"/>'
        f'<stop offset="36%" stop-color="{pal["flame_saffron"]}" stop-opacity="0.34"/>'
        f'<stop offset="72%" stop-color="{pal["flame_vermilion"]}" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="{pal["flame_crimson"]}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f'<linearGradient id="{u}_smoke_grad" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["smoke_warm"]}" stop-opacity="0.34"/>'
        f'<stop offset="55%" stop-color="{pal["smoke_mid"]}" stop-opacity="0.20"/>'
        f'<stop offset="100%" stop-color="{pal["smoke_light"]}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f"</defs>",
    ]

    flame_base_y = y - 16.0 * sc if include_kund else y

    # 1. Warm radiant firelight bloom behind flames
    bloom_r = 135.0 * sc * flick_main
    parts.append(
        f'<circle cx="{x + sway * 0.25:.1f}" cy="{flame_base_y - 46.0 * sc:.1f}" '
        f'r="{bloom_r:.1f}" fill="url(#{u}_bloom)"/>'
    )

    # 2. Curling sepia-smoke ribbons rising behind and above the flame crown
    tau = 2.0 * math.pi
    for s_idx in range(n_smoke):
        s_off = (s_idx - (n_smoke - 1) * 0.5) * 26.0 * sc
        sx0 = x + s_off
        sy0 = flame_base_y - 68.0 * sc
        h_smoke = (135.0 + s_idx * 22.0) * sc
        w_amp = (18.0 + s_idx * 5.0) * sc
        ph_s = p * tau + s_idx * 2.1
        pts: List[Tuple[float, float]] = []
        for step in range(9):
            t = step / 8.0
            py_s = sy0 - h_smoke * t
            px_s = (
                sx0
                + drift * 46.0 * sc * (t ** 1.25)
                + w_amp * math.sin(t * 5.2 - ph_s) * (0.35 + 0.65 * t)
            )
            pts.append((px_s, py_s))
        d_smoke = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
        for k in range(1, len(pts) - 1, 2):
            cx_s, cy_s = pts[k]
            nx_s, ny_s = pts[k + 1]
            d_smoke += f" Q {cx_s:.1f},{cy_s:.1f} {nx_s:.1f},{ny_s:.1f}"
        sw_w = (12.0 - s_idx * 1.8) * sc
        parts.append(
            f'<path d="{d_smoke}" fill="none" stroke="url(#{u}_smoke_grad)" '
            f'stroke-width="{sw_w:.1f}" stroke-linecap="round"/>'
        )

    # 3. Optional stepped terracotta Havan Kund (sacred fire altar)
    if include_kund:
        # Contact AO shadow under kund
        parts.append(
            f'<ellipse cx="{x:.1f}" cy="{y + 28.0 * sc:.1f}" rx="{96.0 * sc:.1f}" '
            f'ry="{17.0 * sc:.1f}" fill="{pal["ink_deep"]}" opacity="0.62"/>'
        )
        # Stepped lower pedestal
        parts.append(
            f'<polygon points="{x - 84 * sc:.1f},{y + 26 * sc:.1f} {x + 84 * sc:.1f},{y + 26 * sc:.1f} '
            f'{x + 70 * sc:.1f},{y + 2 * sc:.1f} {x - 70 * sc:.1f},{y + 2 * sc:.1f}" '
            f'fill="{pal["kund_brick_shade"]}" stroke="{pal["ink_sepia"]}" stroke-width="{2.2 * sc:.1f}"/>'
        )
        # Mid terracotta step
        parts.append(
            f'<polygon points="{x - 74 * sc:.1f},{y + 4 * sc:.1f} {x + 74 * sc:.1f},{y + 4 * sc:.1f} '
            f'{x + 62 * sc:.1f},{y - 14 * sc:.1f} {x - 62 * sc:.1f},{y - 14 * sc:.1f}" '
            f'fill="{pal["kund_brick"]}" stroke="{pal["ink_sepia"]}" stroke-width="{2.2 * sc:.1f}"/>'
        )
        # Brick mortar ticks on kund face
        for bx in (-36.0, 0.0, 36.0):
            parts.append(
                f'<line x1="{x + bx * sc:.1f}" y1="{y - 12 * sc:.1f}" '
                f'x2="{x + bx * 1.08 * sc:.1f}" y2="{y + 3 * sc:.1f}" '
                f'stroke="{pal["ink_sepia"]}" stroke-width="{1.4 * sc:.1f}" opacity="0.55"/>'
            )
        # Upper rim coping
        parts.append(
            f'<rect x="{x - 68 * sc:.1f}" y="{y - 21 * sc:.1f}" width="{136 * sc:.1f}" '
            f'height="{10 * sc:.1f}" rx="{3 * sc:.1f}" fill="{pal["kund_brick_light"]}" '
            f'stroke="{pal["ink_sepia"]}" stroke-width="{2.0 * sc:.1f}"/>'
        )
        # Sacred ash bed + crossed samidha logs
        parts.append(
            f'<ellipse cx="{x:.1f}" cy="{flame_base_y:.1f}" rx="{52.0 * sc:.1f}" '
            f'ry="{7.5 * sc:.1f}" fill="{pal["wood_char"]}" opacity="0.88"/>'
        )
        parts.append(
            f'<line x1="{x - 36 * sc:.1f}" y1="{flame_base_y + 2 * sc:.1f}" '
            f'x2="{x + 32 * sc:.1f}" y2="{flame_base_y - 6 * sc:.1f}" '
            f'stroke="{pal["wood_log"]}" stroke-width="{6.5 * sc:.1f}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{x + 36 * sc:.1f}" y1="{flame_base_y + 2 * sc:.1f}" '
            f'x2="{x - 30 * sc:.1f}" y2="{flame_base_y - 6 * sc:.1f}" '
            f'stroke="{pal["wood_char"]}" stroke-width="{6.0 * sc:.1f}" stroke-linecap="round"/>'
        )

    # 4. Layered 12 Hz hand-drawn flame tongues
    # Outer crimson-vermilion flanking tongues
    def _tongue_path(
        bx: float,
        by: float,
        half_w: float,
        height: float,
        tip_dx: float,
        belly_bias: float = 0.0,
    ) -> str:
        c1x = bx - half_w * 0.95 + tip_dx * 0.35 + belly_bias
        c1y = by - height * 0.45
        c2x = bx - half_w * 0.25 + tip_dx * 0.78
        c2y = by - height * 0.80
        tx = bx + tip_dx
        ty = by - height
        c3x = bx + half_w * 0.32 + tip_dx * 0.72
        c3y = by - height * 0.76
        c4x = bx + half_w * 0.95 + tip_dx * 0.30 + belly_bias
        c4y = by - height * 0.42
        return (
            f"M {bx - half_w:.1f},{by:.1f} "
            f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {tx:.1f},{ty:.1f} "
            f"C {c3x:.1f},{c3y:.1f} {c4x:.1f},{c4y:.1f} {bx + half_w:.1f},{by:.1f} Z"
        )

    h_main = 104.0 * sc * flick_main
    h_left = 72.0 * sc * flick_l
    h_right = 68.0 * sc * flick_r

    # Vermilion outer envelope (3 dancing tongues)
    parts.append(
        f'<path d="{_tongue_path(x - 24 * sc, flame_base_y, 20 * sc, h_left, sway * 0.7 - 12 * sc, -4 * sc)}" '
        f'fill="{pal["flame_crimson"]}" opacity="0.88"/>'
    )
    parts.append(
        f'<path d="{_tongue_path(x + 24 * sc, flame_base_y, 19 * sc, h_right, sway * 0.8 + 11 * sc, 4 * sc)}" '
        f'fill="{pal["flame_crimson"]}" opacity="0.88"/>'
    )
    parts.append(
        f'<path d="{_tongue_path(x, flame_base_y, 40 * sc, h_main, sway, 0.0)}" '
        f'fill="{pal["flame_vermilion"]}" stroke="{pal["flame_crimson"]}" '
        f'stroke-width="{1.6 * sc:.1f}" opacity="0.93"/>'
    )

    # Saffron-gold inner flame body
    parts.append(
        f'<path d="{_tongue_path(x - 16 * sc, flame_base_y, 13 * sc, h_left * 0.76, sway * 0.55 - 7 * sc)}" '
        f'fill="{pal["flame_amber"]}" opacity="0.92"/>'
    )
    parts.append(
        f'<path d="{_tongue_path(x + 15 * sc, flame_base_y, 12 * sc, h_right * 0.74, sway * 0.6 + 6 * sc)}" '
        f'fill="{pal["flame_amber"]}" opacity="0.92"/>'
    )
    parts.append(
        f'<path d="{_tongue_path(x, flame_base_y, 26 * sc, h_main * 0.78, sway * 0.74)}" '
        f'fill="{pal["flame_saffron"]}" opacity="0.96"/>'
    )

    # Warm ivory inner core (never pure white)
    parts.append(
        f'<path d="{_tongue_path(x, flame_base_y - 1.5 * sc, 13.5 * sc, h_main * 0.48, sway * 0.42)}" '
        f'fill="{pal["flame_core"]}" opacity="0.96"/>'
    )

    # 5. Subtle heat-shimmer wave arcs above flame crown
    for w_idx in range(3):
        wy = flame_base_y - (108.0 + w_idx * 24.0) * sc
        ww = (34.0 + w_idx * 10.0) * sc
        w_ph = p * tau * 2.0 + w_idx * 1.7
        wx_off = sway * (0.45 + 0.15 * w_idx) + math.sin(w_ph) * 6.0 * sc
        op = max(0.08, 0.26 - w_idx * 0.06)
        parts.append(
            f'<path d="M {x - ww + wx_off:.1f},{wy:.1f} '
            f'Q {x - ww * 0.35 + wx_off:.1f},{wy - 6.0 * sc * math.sin(w_ph):.1f} '
            f'{x + wx_off:.1f},{wy:.1f} '
            f'Q {x + ww * 0.35 + wx_off:.1f},{wy + 6.0 * sc * math.sin(w_ph):.1f} '
            f'{x + ww + wx_off:.1f},{wy:.1f}" '
            f'fill="none" stroke="{pal["heat_shimmer"]}" stroke-width="{1.6 * sc:.1f}" '
            f'stroke-linecap="round" opacity="{op:.2f}"/>'
        )

    # 6. Rising spiral embers with warm glow halos
    for e_idx in range(n_embers):
        # Loopable life progress in [0, 1)
        life = (p + (e_idx * 0.6180339887)) % 1.0
        angle = life * tau * (1.5 + (e_idx % 3) * 0.5) + e_idx * 1.37
        spiral_r = (14.0 + 34.0 * (life ** 0.75) + (e_idx % 4) * 5.0) * sc
        ex = x + math.cos(angle) * spiral_r + drift * 52.0 * sc * life
        ey = flame_base_y - (26.0 + 185.0 * life) * sc
        er = (2.8 - 1.4 * life + (e_idx % 2) * 0.7) * sc
        e_op = math.sin(life * math.pi) * 0.92
        if e_op > 0.05:
            col = pal["ember_bright"] if (e_idx % 2 == 0) else pal["ember_deep"]
            parts.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er * 2.4:.1f}" '
                f'fill="{pal["flame_saffron"]}" opacity="{e_op * 0.32:.2f}"/>'
            )
            parts.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" '
                f'fill="{col}" opacity="{e_op:.2f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def render_diya_lamp_row_svg(
    x_start: float = 160.0,
    x_end: float = 1120.0,
    y_base: float = 612.0,
    count: int = 7,
    phase: float = 0.5,
    scale: float = 1.0,
    arc_lift: float = 14.0,
    flicker_depth: float = 0.15,
    uid: Optional[str] = None,
) -> str:
    """Render a row of warm terracotta *diya* oil lamps with 12 Hz phase-offset flames.

    Each diya has:
    - Grounded warm sepia contact shadow.
    - Soft warm-amber radial light halo pulsing at its own 12 Hz phase offset.
    - Hand-drawn terracotta clay bowl with warm oil pool and highlight rim.
    - Layered flickering teardrop flame (vermilion rim -> saffron-gold -> warm ivory core).
    """
    xs = _safe_float(x_start, 160.0, -2000.0, 6000.0)
    xe = _safe_float(x_end, 1120.0, -2000.0, 6000.0)
    yb = _safe_float(y_base, 612.0, -2000.0, 6000.0)
    n = _safe_int(count, 7, 1, 24)
    p = _safe_phase(phase)
    sc = _safe_float(scale, 1.0, 0.25, 4.0)
    lift = _safe_float(arc_lift, 14.0, -120.0, 120.0)
    f_depth = _safe_float(flicker_depth, 0.15, 0.02, 0.38)
    u = _make_uid(uid, "diya")

    pal = AMBIENCE_PALETTE
    parts: List[str] = [
        f'<g id="{u}_row">',
        f"<defs>"
        f'<radialGradient id="{u}_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["diya_halo_inner"]}" stop-opacity="0.58"/>'
        f'<stop offset="45%" stop-color="{pal["diya_halo_mid"]}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{pal["diya_halo_outer"]}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>",
    ]

    for i in range(n):
        t = 0.5 if n == 1 else i / float(n - 1)
        dx = xs + (xe - xs) * t
        # Gentle perspective arc (lower in foreground edges, slightly higher near center)
        dy = yb - lift * math.sin(t * math.pi)
        # Subtle perspective scale (slightly larger at edges or center)
        d_sc = sc * (0.90 + 0.16 * abs(t - 0.5) * 2.0)

        seed = i * 1.618 + 0.4
        fl = _flicker_12hz(p, seed=seed, depth=f_depth)
        sw = _flame_sway_12hz(p, seed=seed * 1.3) * 3.8 * d_sc

        # 1. Soft warm-amber light halo
        halo_r = 46.0 * d_sc * fl
        parts.append(
            f'<circle cx="{dx + sw * 0.3:.1f}" cy="{dy - 14.0 * d_sc:.1f}" '
            f'r="{halo_r:.1f}" fill="url(#{u}_halo)"/>'
        )

        # 2. Grounded warm sepia contact shadow
        parts.append(
            f'<ellipse cx="{dx:.1f}" cy="{dy + 11.5 * d_sc:.1f}" '
            f'rx="{26.0 * d_sc:.1f}" ry="{6.2 * d_sc:.1f}" '
            f'fill="{pal["ink_deep"]}" opacity="0.58"/>'
        )

        # 3. Terracotta diya bowl (curved boat silhouette with pinched wick lip)
        bw = 24.0 * d_sc
        bh = 12.5 * d_sc
        parts.append(
            f'<path d="M {dx - bw:.1f},{dy:.1f} '
            f'Q {dx - bw * 0.55:.1f},{dy + bh:.1f} {dx:.1f},{dy + bh:.1f} '
            f'Q {dx + bw * 0.55:.1f},{dy + bh:.1f} {dx + bw:.1f},{dy:.1f} '
            f'Q {dx:.1f},{dy - 3.5 * d_sc:.1f} {dx - bw:.1f},{dy:.1f} Z" '
            f'fill="{pal["diya_clay"]}" stroke="{pal["ink_sepia"]}" '
            f'stroke-width="{1.8 * d_sc:.1f}"/>'
        )
        # Warm rim highlight + ghee oil pool
        parts.append(
            f'<ellipse cx="{dx:.1f}" cy="{dy + 0.5 * d_sc:.1f}" '
            f'rx="{bw * 0.72:.1f}" ry="{3.6 * d_sc:.1f}" '
            f'fill="{pal["diya_oil"]}" stroke="{pal["diya_clay_light"]}" '
            f'stroke-width="{1.2 * d_sc:.1f}"/>'
        )

        # 4. Flickering teardrop flame (vermilion edge -> saffron-gold -> warm ivory core)
        fh = 26.0 * d_sc * fl
        fw = 7.2 * d_sc
        fy0 = dy - 1.5 * d_sc
        parts.append(
            f'<path d="M {dx - fw:.1f},{fy0:.1f} '
            f'Q {dx - fw * 0.9 + sw * 0.4:.1f},{fy0 - fh * 0.58:.1f} {dx + sw:.1f},{fy0 - fh:.1f} '
            f'Q {dx + fw * 0.9 + sw * 0.4:.1f},{fy0 - fh * 0.58:.1f} {dx + fw:.1f},{fy0:.1f} Z" '
            f'fill="{pal["flame_vermilion"]}" opacity="0.86"/>'
        )
        parts.append(
            f'<path d="M {dx - fw * 0.74:.1f},{fy0:.1f} '
            f'Q {dx - fw * 0.65 + sw * 0.35:.1f},{fy0 - fh * 0.52:.1f} {dx + sw * 0.8:.1f},{fy0 - fh * 0.86:.1f} '
            f'Q {dx + fw * 0.65 + sw * 0.35:.1f},{fy0 - fh * 0.52:.1f} {dx + fw * 0.74:.1f},{fy0:.1f} Z" '
            f'fill="{pal["flame_saffron"]}" opacity="0.95"/>'
        )
        parts.append(
            f'<path d="M {dx - fw * 0.38:.1f},{fy0 - 0.5 * d_sc:.1f} '
            f'Q {dx + sw * 0.4:.1f},{fy0 - fh * 0.56:.1f} {dx + fw * 0.38:.1f},{fy0 - 0.5 * d_sc:.1f} Z" '
            f'fill="{pal["flame_core"]}" opacity="0.97"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def render_dusk_fireflies_svg(
    width: float = 1280.0,
    height: float = 720.0,
    count: int = 18,
    phase: float = 0.5,
    y_min_frac: float = 0.24,
    y_max_frac: float = 0.84,
    seed: int = 7,
    avoid_box: Optional[Tuple[float, float, float, float]] = None,
    uid: Optional[str] = None,
) -> str:
    """Render softly bobbing warm-gold twilight fireflies (*jugnu*) with pulsing halos.

    Uses deterministic golden-ratio spatial distribution + loop-safe Lissajous
    bobbing so 3-second animations loop seamlessly without jitter.
    """
    w = _safe_float(width, 1280.0, 64.0, 8192.0)
    h = _safe_float(height, 720.0, 64.0, 8192.0)
    n = _safe_int(count, 18, 0, 80)
    p = _safe_phase(phase)
    ymin = _safe_float(y_min_frac, 0.24, 0.02, 0.95)
    ymax = _safe_float(y_max_frac, 0.84, ymin + 0.05, 0.98)
    sd = _safe_int(seed, 7, 0, 9999)
    u = _make_uid(uid, "jugnu")
    sc = min(w, h) / 720.0

    pal = AMBIENCE_PALETTE
    parts: List[str] = [
        f'<g id="{u}_swarm">',
        f"<defs>"
        f'<radialGradient id="{u}_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["jugnu_core"]}" stop-opacity="0.92"/>'
        f'<stop offset="38%" stop-color="{pal["jugnu_gold"]}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{pal["jugnu_amber"]}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>",
    ]

    tau = 2.0 * math.pi
    for i in range(n):
        # Deterministic organic layout across frame with safe margins
        fx_base = 0.06 + ((i * 0.6180339887 + sd * 0.137) % 1.0) * 0.88
        fy_base = ymin + ((i * 0.3819660113 + sd * 0.293 + (i % 5) * 0.07) % 1.0) * (ymax - ymin)
        x0 = w * fx_base
        y0 = h * fy_base

        # Gentle loopable Lissajous bobbing
        freq_x = 1.0 + (i % 2)
        freq_y = 2.0 + (i % 2)
        ax = (14.0 + (i % 4) * 5.0) * sc
        ay = (10.0 + (i % 3) * 4.5) * sc
        ph0 = i * 1.91 + sd * 0.7
        fx = x0 + ax * math.sin(tau * freq_x * p + ph0)
        fy = y0 + ay * math.cos(tau * freq_y * p + ph0 * 0.8)

        # Keep clear of character face box if provided
        if avoid_box is not None and len(avoid_box) == 4:
            ax1, ay1, ax2, ay2 = (
                _safe_float(avoid_box[0], 0.0),
                _safe_float(avoid_box[1], 0.0),
                _safe_float(avoid_box[2], 0.0),
                _safe_float(avoid_box[3], 0.0),
            )
            if ax1 <= fx <= ax2 and ay1 <= fy <= ay2:
                # Push smoothly to nearest horizontal outside edge
                fx = ax1 - 24.0 * sc if (fx - ax1) < (ax2 - fx) else ax2 + 24.0 * sc

        # Clamp inside safe viewport margins
        fx = max(18.0 * sc, min(w - 18.0 * sc, fx))
        fy = max(18.0 * sc, min(h - 18.0 * sc, fy))

        # Organic pulsing glow
        pulse = 0.38 + 0.62 * (0.5 + 0.5 * math.sin(tau * (1.0 + (i % 3)) * p + i * 2.37))
        depth_sc = 0.65 + 0.55 * ((i % 4) / 3.0)
        r_halo = (15.0 + 11.0 * pulse) * sc * depth_sc
        r_core = (2.6 + 1.4 * pulse) * sc * depth_sc

        parts.append(
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{r_halo:.1f}" '
            f'fill="url(#{u}_glow)" opacity="{0.30 + 0.65 * pulse:.2f}"/>'
        )
        parts.append(
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{r_core:.1f}" '
            f'fill="{pal["jugnu_core"]}" opacity="{0.55 + 0.42 * pulse:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def render_distant_birds_svg(
    width: float = 1280.0,
    height: float = 720.0,
    count: int = 7,
    phase: float = 0.5,
    y_band_frac: float = 0.22,
    direction: int = 1,
    uid: Optional[str] = None,
) -> str:
    """Render distant V-wing temple doves/birds gliding across the sky horizon.

    Each bird has an independent wing-beat phase offset, subtle vertical glide
    undulation, and atmospheric distance fading.
    """
    w = _safe_float(width, 1280.0, 64.0, 8192.0)
    h = _safe_float(height, 720.0, 64.0, 8192.0)
    n = _safe_int(count, 7, 0, 32)
    p = _safe_phase(phase)
    y_band = _safe_float(y_band_frac, 0.22, 0.06, 0.55)
    dir_sign = -1 if _safe_float(direction, 1.0) < 0.0 else 1
    u = _make_uid(uid, "birds")
    sc = min(w, h) / 720.0

    pal = AMBIENCE_PALETTE
    tau = 2.0 * math.pi
    parts: List[str] = [f'<g id="{u}_flock">']

    for i in range(n):
        # Loose V-formation / natural temple dove flock offsets
        rank = (i + 1) // 2
        side = -1 if (i % 2 == 1) else 1
        base_x_frac = 0.18 + (i * 0.085) % 0.66
        # Gentle horizontal travel across the sky
        travel = (p * 0.14 * dir_sign)
        bx = w * ((base_x_frac + travel) % 0.88 + 0.06)
        by = (
            h * y_band
            + (rank * 11.5 * side + ((i % 3) - 1) * 14.0) * sc
            + math.sin(tau * p + i * 1.1) * 5.0 * sc
        )
        # Keep inside upper sky safe bounds
        by = max(26.0 * sc, min(h * 0.52, by))

        # Depth tier (0=near, 1=mid, 2=far)
        tier = i % 3
        span = (17.0 - tier * 3.8) * sc
        stroke_w = (2.2 - tier * 0.42) * sc
        col = pal["bird_near"] if tier == 0 else (pal["bird_mid"] if tier == 1 else pal["bird_far"])
        op = 0.84 if tier == 0 else (0.68 if tier == 1 else 0.50)

        # Independent wing-beat flap phase (2-3 gentle flaps per 3s loop)
        flap = math.sin(tau * (2.0 + (i % 2)) * p + i * 1.47)
        wing_tip_y = by - flap * span * 0.42
        mid_arch_y = by - (0.34 + 0.18 * flap) * span * 0.55

        parts.append(
            f'<path d="M {bx - span:.1f},{wing_tip_y:.1f} '
            f'Q {bx - span * 0.42:.1f},{mid_arch_y:.1f} {bx:.1f},{by + 1.5 * sc:.1f} '
            f'Q {bx + span * 0.42:.1f},{mid_arch_y:.1f} {bx + span:.1f},{wing_tip_y:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{stroke_w:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{op:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def render_incense_ribbon_svg(
    origin_x: float = 210.0,
    origin_y: float = 595.0,
    rise_height: float = 340.0,
    phase: float = 0.5,
    wind_drift: float = 0.25,
    ribbon_count: int = 2,
    scale: float = 1.0,
    include_holder: bool = True,
    include_dust_motes: bool = True,
    face_guard_box: Optional[Tuple[float, float, float, float]] = None,
    uid: Optional[str] = None,
) -> str:
    """Render curling sandalwood incense ribbons and sunlit dust motes.

    STRICT RESTRAINT: If `face_guard_box=(x1, y1, x2, y2)` is supplied (or
    automatically passed by `living_ambience_frame`), every smoke control point
    is laterally deflected away from the character's face bounding box so smoke
    NEVER crosses a deity or character's face.
    """
    ox = _safe_float(origin_x, 210.0, -2000.0, 6000.0)
    oy = _safe_float(origin_y, 595.0, -2000.0, 6000.0)
    rh = _safe_float(rise_height, 340.0, 40.0, 1800.0)
    p = _safe_phase(phase)
    drift = _safe_float(wind_drift, 0.25, -1.5, 1.5)
    n_rib = _safe_int(ribbon_count, 2, 1, 5)
    sc = _safe_float(scale, 1.0, 0.25, 4.0)
    u = _make_uid(uid, "incense")

    pal = AMBIENCE_PALETTE
    tau = 2.0 * math.pi

    guard: Optional[Tuple[float, float, float, float]] = None
    if face_guard_box is not None and len(face_guard_box) == 4:
        gx1 = _safe_float(face_guard_box[0], 0.0)
        gy1 = _safe_float(face_guard_box[1], 0.0)
        gx2 = _safe_float(face_guard_box[2], 0.0)
        gy2 = _safe_float(face_guard_box[3], 0.0)
        if gx2 > gx1 and gy2 > gy1:
            guard = (gx1, gy1, gx2, gy2)

    # If the guard box sits to the right of origin, bias drift slightly left when near it (and vice versa)
    parts: List[str] = [
        f'<g id="{u}_root">',
        f"<defs>"
        f'<linearGradient id="{u}_grad" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["ink_soft"]}" stop-opacity="0.56"/>'
        f'<stop offset="42%" stop-color="{pal["smoke_warm"]}" stop-opacity="0.40"/>'
        f'<stop offset="78%" stop-color="{pal["smoke_mid"]}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{pal["smoke_light"]}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f"</defs>",
    ]

    tip_x = ox + 12.0 * sc if include_holder else ox
    tip_y = oy - 34.0 * sc if include_holder else oy

    # 1. Optional brass/terracotta sandalwood incense holder + glowing agarbatti tip
    if include_holder:
        parts.append(
            f'<ellipse cx="{ox:.1f}" cy="{oy + 9.0 * sc:.1f}" rx="{22.0 * sc:.1f}" '
            f'ry="{5.2 * sc:.1f}" fill="{pal["ink_deep"]}" opacity="0.50"/>'
        )
        # Brass stand base
        parts.append(
            f'<path d="M {ox - 18 * sc:.1f},{oy + 6 * sc:.1f} '
            f'Q {ox:.1f},{oy + 11 * sc:.1f} {ox + 18 * sc:.1f},{oy + 6 * sc:.1f} '
            f'L {ox + 12 * sc:.1f},{oy - 2 * sc:.1f} L {ox - 12 * sc:.1f},{oy - 2 * sc:.1f} Z" '
            f'fill="{pal["brass_holder"]}" stroke="{pal["brass_shade"]}" stroke-width="{1.6 * sc:.1f}"/>'
        )
        # Angled sandalwood agarbatti stick
        parts.append(
            f'<line x1="{ox:.1f}" y1="{oy - 2 * sc:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" '
            f'stroke="{pal["incense_stick"]}" stroke-width="{2.6 * sc:.1f}" stroke-linecap="round"/>'
        )
        # Glowing ember tip
        tip_pulse = _flicker_12hz(p, seed=2.4, depth=0.14)
        parts.append(
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{5.5 * sc * tip_pulse:.1f}" '
            f'fill="{pal["flame_saffron"]}" opacity="0.34"/>'
        )
        parts.append(
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{2.4 * sc:.1f}" '
            f'fill="{pal["incense_tip"]}" opacity="0.95"/>'
        )

    # 2. Sinusoidal curling sandalwood smoke ribbons (with strict face-guard avoidance)
    for r_idx in range(n_rib):
        ph_r = p * tau + r_idx * 1.85
        amp = (16.0 + r_idx * 7.5) * sc
        local_drift = drift * (1.0 - r_idx * 0.18)
        pts: List[Tuple[float, float]] = []
        steps = 12
        for k in range(steps + 1):
            t = k / float(steps)
            py = tip_y - rh * t
            px = (
                tip_x
                + local_drift * 48.0 * sc * (t ** 1.3)
                + amp * math.sin(t * 7.2 - ph_r) * (0.22 + 0.78 * t)
            )
            # Enforce face-guard clearance so smoke NEVER crosses character's face
            if guard is not None:
                gx1, gy1, gx2, gy2 = guard
                margin = 26.0 * sc
                if (gy1 - margin) <= py <= (gy2 + margin) and (gx1 - margin) <= px <= (gx2 + margin):
                    center_g = 0.5 * (gx1 + gx2)
                    if tip_x <= center_g:
                        px = min(px, gx1 - margin)
                    else:
                        px = max(px, gx2 + margin)
            pts.append((px, py))

        d_rib = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
        for k in range(1, len(pts) - 1, 2):
            cpx, cpy = pts[k]
            npx, npy = pts[k + 1]
            d_rib += f" Q {cpx:.1f},{cpy:.1f} {npx:.1f},{npy:.1f}"
        sw = (5.4 - r_idx * 1.2) * sc
        parts.append(
            f'<path d="{d_rib}" fill="none" stroke="url(#{u}_grad)" '
            f'stroke-width="{sw:.1f}" stroke-linecap="round"/>'
        )

    # 3. Warm sunlit floating dust motes drifting softly nearby
    if include_dust_motes:
        for m_idx in range(10):
            mt = ((m_idx * 0.37 + p * 0.5) % 1.0)
            mx = tip_x + ((m_idx * 47.0 - 95.0) % 220.0 - 110.0) * sc + math.sin(tau * p + m_idx) * 9.0 * sc
            my = tip_y - (30.0 + rh * mt * 0.92)
            # Keep motes subtle and away from face box center
            if guard is not None:
                gx1, gy1, gx2, gy2 = guard
                if gx1 <= mx <= gx2 and gy1 <= my <= gy2:
                    continue
            mr = (1.6 + (m_idx % 3) * 0.7) * sc
            mop = math.sin(mt * math.pi) * (0.34 + 0.28 * math.sin(tau * p * 2.0 + m_idx * 1.3))
            if mop > 0.05:
                parts.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
                    f'fill="{pal["dust_mote_gold"]}" opacity="{mop:.2f}"/>'
                )

    parts.append("</g>")
    return "".join(parts)


# =============================================================================
# 3. Canon Character Helper & Preset Stage Renderer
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


def _render_ambience_stage_svg(
    spec: AmbiencePresetSpec,
    w: float,
    h: float,
    gy: float,
    p: float,
    bg_hex: str,
    u: str,
) -> str:
    """Render warm Shin-chan crayon architectural/nature stage tailored to each preset."""
    sc = min(w, h) / 720.0
    pal = AMBIENCE_PALETTE
    horizon_y = gy - 88.0 * sc

    parts: List[str] = [
        f"<defs>"
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.sky_top}"/>'
        f'<stop offset="56%" stop-color="{spec.sky_mid}"/>'
        f'<stop offset="100%" stop-color="{spec.sky_bot}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_floor" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.floor_top}"/>'
        f'<stop offset="100%" stop-color="{spec.floor_bot}"/>'
        f"</linearGradient>"
        f"</defs>",
        # Warm base canvas + atmospheric sky/wall
        f'<rect x="0" y="0" width="{w:.1f}" height="{h:.1f}" fill="{bg_hex}"/>',
        f'<rect x="0" y="0" width="{w:.1f}" height="{horizon_y + 8.0 * sc:.1f}" fill="url(#{u}_sky)"/>',
    ]

    if spec.name == "twilight_jugnu_forest":
        # Soft twilight banyan/ashram tree silhouettes framing the forest clearing
        parts.append(
            f'<circle cx="{w * 0.80:.1f}" cy="{h * 0.22:.1f}" r="{44.0 * sc:.1f}" '
            f'fill="{pal["cream_glow"]}" opacity="0.22"/>'
        )
        parts.append(
            f'<circle cx="{w * 0.80:.1f}" cy="{h * 0.22:.1f}" r="{24.0 * sc:.1f}" '
            f'fill="{pal["ivory_flame"]}" opacity="0.62"/>'
        )
        # Distant forest treeline
        parts.append(
            f'<path d="M 0,{horizon_y:.1f} Q {w * 0.12:.1f},{horizon_y - 125 * sc:.1f} {w * 0.26:.1f},{horizon_y - 45 * sc:.1f} '
            f'Q {w * 0.42:.1f},{horizon_y - 105 * sc:.1f} {w * 0.58:.1f},{horizon_y - 38 * sc:.1f} '
            f'Q {w * 0.76:.1f},{horizon_y - 138 * sc:.1f} {w * 0.90:.1f},{horizon_y - 60 * sc:.1f} '
            f'L {w:.1f},{horizon_y - 95 * sc:.1f} L {w:.1f},{horizon_y + 6 * sc:.1f} L 0,{horizon_y + 6 * sc:.1f} Z" '
            f'fill="{pal["forest_deep"]}" opacity="0.90"/>'
        )
        # Framing left & right banyan trunks + canopy boughs
        parts.append(
            f'<rect x="{w * 0.03:.1f}" y="{h * 0.08:.1f}" width="{46 * sc:.1f}" height="{horizon_y:.1f}" '
            f'fill="{pal["ink_sepia"]}" opacity="0.86"/>'
        )
        parts.append(
            f'<ellipse cx="{w * 0.08:.1f}" cy="{h * 0.12:.1f}" rx="{155 * sc:.1f}" ry="{82 * sc:.1f}" '
            f'fill="{pal["forest_mid"]}" opacity="0.92"/>'
        )
        parts.append(
            f'<rect x="{w * 0.91:.1f}" y="{h * 0.06:.1f}" width="{50 * sc:.1f}" height="{horizon_y:.1f}" '
            f'fill="{pal["ink_sepia"]}" opacity="0.86"/>'
        )
        parts.append(
            f'<ellipse cx="{w * 0.92:.1f}" cy="{h * 0.14:.1f}" rx="{165 * sc:.1f}" ry="{88 * sc:.1f}" '
            f'fill="{pal["forest_mid"]}" opacity="0.92"/>'
        )
    elif spec.name == "temple_horizon_birds":
        # Golden hour sun + distant shikhara temple silhouettes on the horizon
        sx, sy = w * 0.24, h * 0.34
        parts.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{86 * sc:.1f}" fill="{pal["sunbeam_gold"]}" opacity="0.34"/>'
        )
        parts.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{44 * sc:.1f}" fill="{pal["ivory_flame"]}" opacity="0.72"/>'
        )
        # Distant hills
        parts.append(
            f'<path d="M 0,{horizon_y:.1f} Q {w * 0.22:.1f},{horizon_y - 68 * sc:.1f} {w * 0.45:.1f},{horizon_y - 18 * sc:.1f} '
            f'Q {w * 0.72:.1f},{horizon_y - 82 * sc:.1f} {w:.1f},{horizon_y - 24 * sc:.1f} '
            f'L {w:.1f},{horizon_y + 8 * sc:.1f} L 0,{horizon_y + 8 * sc:.1f} Z" '
            f'fill="{pal["temple_sil_far"]}" opacity="0.62"/>'
        )
        # Stepped temple shikhara silhouettes on left & right horizon
        for tx_f, th_s in ((0.14, 1.0), (0.82, 1.15)):
            tx = w * tx_f
            parts.append(
                f'<polygon points="{tx - 44 * sc * th_s:.1f},{horizon_y + 4 * sc:.1f} '
                f'{tx + 44 * sc * th_s:.1f},{horizon_y + 4 * sc:.1f} '
                f'{tx + 28 * sc * th_s:.1f},{horizon_y - 64 * sc * th_s:.1f} '
                f'{tx:.1f},{horizon_y - 122 * sc * th_s:.1f} '
                f'{tx - 28 * sc * th_s:.1f},{horizon_y - 64 * sc * th_s:.1f}" '
                f'fill="{pal["temple_sil_mid"]}" opacity="0.78"/>'
            )
            parts.append(
                f'<circle cx="{tx:.1f}" cy="{horizon_y - 126 * sc * th_s:.1f}" '
                f'r="{5.5 * sc * th_s:.1f}" fill="{pal["sunbeam_gold"]}" opacity="0.82"/>'
            )
    else:
        # Carved temple pillars + sanctum archway framing the shot
        parts.append(
            f'<rect x="{w * 0.05:.1f}" y="{h * 0.02:.1f}" width="{56 * sc:.1f}" height="{horizon_y:.1f}" '
            f'fill="{spec.arch_color}" stroke="{spec.arch_shade}" stroke-width="{2.2 * sc:.1f}" opacity="0.86"/>'
        )
        parts.append(
            f'<rect x="{w * 0.90:.1f}" y="{h * 0.02:.1f}" width="{56 * sc:.1f}" height="{horizon_y:.1f}" '
            f'fill="{spec.arch_color}" stroke="{spec.arch_shade}" stroke-width="{2.2 * sc:.1f}" opacity="0.86"/>'
        )
        # Temple arch lintel across top
        parts.append(
            f'<path d="M {w * 0.05:.1f},{h * 0.14:.1f} Q {w * 0.50:.1f},{h * 0.02:.1f} {w * 0.95:.1f},{h * 0.14:.1f} '
            f'L {w * 0.95:.1f},0 L {w * 0.05:.1f},0 Z" '
            f'fill="{spec.arch_shade}" opacity="0.52"/>'
        )

    # Optional diagonal warm dawn sunbeams (Ghibli / Shinkai komorebi shafts)
    if spec.enable_sunbeams:
        shimmer = 0.85 + 0.15 * math.sin(2.0 * math.pi * p)
        for sb_idx, (x1f, x2f, op_base) in enumerate(((0.10, 0.34, 0.18), (0.28, 0.56, 0.13), (0.64, 0.88, 0.12))):
            parts.append(
                f'<polygon points="{w * x1f:.1f},0 {w * (x1f + 0.12):.1f},0 '
                f'{w * (x2f + 0.14):.1f},{h:.1f} {w * x2f:.1f},{h:.1f}" '
                f'fill="{pal["sunbeam_gold"]}" opacity="{op_base * shimmer:.3f}"/>'
            )

    # Ground plane (sandstone courtyard / sanctum floor / forest clearing)
    parts.append(
        f'<rect x="0" y="{horizon_y:.1f}" width="{w:.1f}" height="{h - horizon_y:.1f}" fill="url(#{u}_floor)"/>'
    )
    parts.append(
        f'<line x1="0" y1="{horizon_y:.1f}" x2="{w:.1f}" y2="{horizon_y:.1f}" '
        f'stroke="{spec.arch_shade}" stroke-width="{2.4 * sc:.1f}" opacity="0.62"/>'
    )

    # Subtle perspective masonry joints on stone floors
    if spec.name != "twilight_jugnu_forest":
        for frac in (0.16, 0.34, 0.50, 0.66, 0.84):
            top_x = w * (0.22 + frac * 0.56)
            bot_x = w * frac
            parts.append(
                f'<line x1="{top_x:.1f}" y1="{horizon_y:.1f}" x2="{bot_x:.1f}" y2="{h:.1f}" '
                f'stroke="{spec.arch_shade}" stroke-width="{1.3 * sc:.1f}" opacity="0.24"/>'
            )

    return "".join(parts)


# =============================================================================
# 4. Standalone Showcase Frame Builder (with crayon_human.DEFS)
# =============================================================================
def living_ambience_frame(
    preset: str = "yajna_sacred_hearth",
    canon: str = "shiva",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG frame with living ambience FX.

    Embeds `crayon_human.DEFS` cleanly inside `<defs>`, supports `front`/`3/4`/`side`
    view parity, enforces full NaN/Inf safety, guarantees unique SVG IDs when
    `uid=None`, XML-escapes all labels, and ensures zero border clipping.
    """
    w = _safe_float(width, 1280.0, 160.0, 4096.0)
    h = _safe_float(height, 720.0, 120.0, 4096.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    spec = _resolve_preset(preset, "yajna_sacred_hearth")
    bg_hex = _safe_hex(bg, AMBIENCE_PALETTE["parchment_bg"])
    u = _make_uid(uid, "lamb")
    sc = min(w, h) / 720.0

    # Position canon deity harmoniously relative to foreground hearth/incense
    if spec.name == "yajna_sacred_hearth":
        cx_frac = 0.58 if vw != "side" else 0.56
    elif spec.name == "ashram_incense_dawn":
        cx_frac = 0.54
    else:
        cx_frac = 0.50 if vw == "front" else (0.49 if vw == "3/4" else 0.48)

    gy_frac = 0.825
    place_y_frac = 0.365
    cx = w * cx_frac
    gy = h * gy_frac
    facing = -1 if spec.name == "yajna_sacred_hearth" else 1

    # Explicit character face bounding box so incense smoke & fireflies NEVER cross face
    face_guard_box = (
        cx - 88.0 * sc,
        h * 0.14,
        cx + 88.0 * sc,
        h * 0.46,
    )

    # Embed crayon_human.DEFS cleanly inside <defs>
    crayon_defs = ""
    if _crayon_human is not None and hasattr(_crayon_human, "DEFS"):
        crayon_defs = str(_crayon_human.DEFS)

    stage_svg = _render_ambience_stage_svg(spec, w, h, gy, p, bg_hex, u)

    # Distant horizon birds (behind character)
    birds_svg = ""
    if spec.enable_birds and spec.bird_count > 0:
        birds_svg = render_distant_birds_svg(
            width=w,
            height=h,
            count=spec.bird_count,
            phase=p,
            y_band_frac=0.20 if spec.name == "ashram_incense_dawn" else 0.24,
            direction=1,
            uid=f"{u}_birds",
        )

    # Grounded warm contact shadow under character feet
    foot_shadow_svg = (
        f'<ellipse cx="{cx:.1f}" cy="{gy + 4.0 * sc:.1f}" rx="{68.0 * sc:.1f}" '
        f'ry="{13.5 * sc:.1f}" fill="{AMBIENCE_PALETTE["ink_deep"]}" opacity="0.46"/>'
    )

    # Canon deity character
    fig_svg = _render_canon_figure_svg(
        canon=canon,
        view=vw,
        w=w,
        h=h,
        cx_frac=cx_frac,
        place_y_frac=place_y_frac,
        fig_scale_base=0.285,
        em=spec.default_emotion,
        facing=facing,
        uid=f"{u}_ch",
    )

    # Foreground living micro-life layers
    yajna_svg = ""
    if spec.enable_yajna:
        yajna_svg = render_yajna_fire_plume_svg(
            cx=w * 0.28,
            cy=gy + 22.0 * sc,
            scale=spec.yajna_scale * sc,
            phase=p,
            wind_drift=spec.wind_drift,
            flicker_depth=spec.flicker_depth,
            include_kund=True,
            ember_count=14,
            smoke_ribbons=2,
            uid=f"{u}_yajna",
        )

    diya_svg = ""
    if spec.enable_diyas and spec.diya_count > 0:
        if spec.name == "aarti_diya_sanctum":
            diya_svg = render_diya_lamp_row_svg(
                x_start=w * 0.12,
                x_end=w * 0.88,
                y_base=gy + 42.0 * sc,
                count=spec.diya_count,
                phase=p,
                scale=1.05 * sc,
                arc_lift=22.0 * sc,
                flicker_depth=spec.flicker_depth,
                uid=f"{u}_diyas",
            )
        elif spec.name == "yajna_sacred_hearth":
            diya_svg = render_diya_lamp_row_svg(
                x_start=w * 0.66,
                x_end=w * 0.90,
                y_base=gy + 40.0 * sc,
                count=spec.diya_count,
                phase=p,
                scale=0.88 * sc,
                arc_lift=8.0 * sc,
                flicker_depth=spec.flicker_depth,
                uid=f"{u}_diyas",
            )
        else:
            diya_svg = render_diya_lamp_row_svg(
                x_start=w * 0.72,
                x_end=w * 0.88,
                y_base=gy + 34.0 * sc,
                count=spec.diya_count,
                phase=p,
                scale=0.82 * sc,
                arc_lift=6.0 * sc,
                flicker_depth=spec.flicker_depth,
                uid=f"{u}_diyas",
            )

    incense_svg = ""
    if spec.enable_incense and spec.incense_ribbons > 0:
        # Place incense holder cleanly on the side behind the diya row, away from character face
        inc_x = w * 0.86 if spec.name == "yajna_sacred_hearth" else w * 0.18
        inc_y = gy + 4.0 * sc if spec.name in ("yajna_sacred_hearth", "aarti_diya_sanctum") else gy + 20.0 * sc
        inc_drift = -abs(spec.wind_drift) if inc_x < cx else abs(spec.wind_drift)
        incense_svg = render_incense_ribbon_svg(
            origin_x=inc_x,
            origin_y=inc_y,
            rise_height=330.0 * sc,
            phase=p,
            wind_drift=inc_drift,
            ribbon_count=spec.incense_ribbons,
            scale=sc,
            include_holder=True,
            include_dust_motes=True,
            face_guard_box=face_guard_box,
            uid=f"{u}_incense",
        )

    fireflies_svg = ""
    if spec.enable_fireflies and spec.firefly_count > 0:
        fireflies_svg = render_dusk_fireflies_svg(
            width=w,
            height=h,
            count=spec.firefly_count,
            phase=p,
            y_min_frac=0.18,
            y_max_frac=0.84,
            seed=11,
            avoid_box=face_guard_box,
            uid=f"{u}_jugnu",
        )

    # Clean XML-escaped inset badge inside safe margins (zero border clipping)
    pad = 18.0 * sc
    badge_label = _esc(f"{spec.title}  |  {vw.upper()}  |  {str(canon or 'none').title()}")
    badge_w = min(w - 2.0 * pad, max(230.0 * sc, len(badge_label) * 8.2 * sc + 34.0 * sc))
    badge_h = 32.0 * sc
    badge_svg = (
        f'<g id="{u}_badge">'
        f'<rect x="{pad:.1f}" y="{pad:.1f}" width="{badge_w:.1f}" height="{badge_h:.1f}" '
        f'rx="{10.0 * sc:.1f}" fill="{AMBIENCE_PALETTE["pill_bg"]}" '
        f'stroke="{AMBIENCE_PALETTE["pill_border"]}" stroke-width="{1.6 * sc:.1f}" opacity="0.88"/>'
        f'<text x="{pad + 14.0 * sc:.1f}" y="{pad + 21.5 * sc:.1f}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{13.5 * sc:.1f}" font-weight="600" '
        f'fill="{AMBIENCE_PALETTE["pill_text"]}">{badge_label}</text>'
        f"</g>"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w_int}" height="{h_int}" viewBox="0 0 {w_int} {h_int}" '
        f'data-module="anime_living_ambience_fx" data-version="{__version__}" '
        f'data-preset="{_esc(spec.name)}" data-view="{_esc(vw)}">'
        f"<defs>{crayon_defs}</defs>"
        f"{stage_svg}"
        f"{birds_svg}"
        f"{foot_shadow_svg}"
        f"{fig_svg}"
        f"{incense_svg}"
        f"{yajna_svg}"
        f"{diya_svg}"
        f"{fireflies_svg}"
        f"{badge_svg}"
        f"</svg>"
    )


# =============================================================================
# 5. Structured Usage Documentation
# =============================================================================
USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_living_ambience_fx",
    "version": __version__,
    "palette_contract": (
        "Strictly warm grainy Shin-chan crayon gamut: warm sepia inks, terracotta clay, "
        "ivory-to-saffron-to-vermilion flames, golden fireflies, warm taupe sandalwood smoke. "
        "Zero pure black, zero pure white, zero neon RGB, zero cold cyan."
    ),
    "when_to_use": [
        "Devotional, dialogue, meditation, ashram, or temple establishing shots that need Studio Ghibli / Makoto Shinkai micro-life cues so still frames feel breathing and alive.",
        "Sacred Yajna / Havan rituals requiring 12 Hz hand-drawn flame tongues, rising spiral embers, sepia smoke ribbons, and subtle heat-shimmer arcs.",
        "Evening temple aarti or sanctum darshan shots with independently flickering terracotta diya oil-lamp rows and warm-amber light halos.",
        "Twilight forest/ashram scenes with softly bobbing golden jugnu fireflies or dawn/golden-hour temple horizons with gliding V-wing bird flocks.",
        "Quiet indoor or veranda scenes needing curling sandalwood incense ribbons and sunlit dust motes that strictly stay clear of character faces.",
    ],
    "avoid_when": [
        "High-speed sakuga combat impact frames where micro-life fireflies or delicate incense ribbons would add visual noise (use anime_fx_impact or combat_fx_composer instead).",
        "Extreme close-up face-only reaction shots where foreground diyas or kunds would be clipped off-screen.",
    ],
    "how_to_extend": (
        "Instantiate a custom AmbiencePresetSpec(...) using warm-crayon hex colors and register it "
        "via register_ambience_preset('my_custom_ambience', spec). Remove custom presets with "
        "unregister_ambience_preset('my_custom_ambience') (the 5 built-in presets are protected)."
    ),
    "recommended_views": ["front", "3/4", "side"],
    "recommended_sfx": {
        "yajna_sacred_hearth": ["fire_whoosh_ignite", "temple_bell_ghanta"],
        "aarti_diya_sanctum": ["temple_bell_ghanta", "shankha_conch_blow"],
        "twilight_jugnu_forest": ["petal_wind_chime", "temple_bell_ghanta"],
        "ashram_incense_dawn": ["petal_wind_chime", "temple_bell_ghanta"],
        "temple_horizon_birds": ["petal_wind_chime", "shankha_conch_blow"],
    },
    "presets": list(AMBIENCE_PRESETS.keys()),
}
