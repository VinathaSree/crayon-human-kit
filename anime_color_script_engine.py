"""
anime_color_script_engine.py — Reusable, Extensible Anime Color-Script &
Time-of-Day Emotional Lighting Arc Module for the warm-crayon Indian mythology
animation studio (Ghibli / Makoto Shinkai / Kyoto Animation / Ufotable principles).

Unified Time-of-Day & Emotional Color Scripts:
  Instead of painting skies, horizons, grounds, shadows, and characters with
  disconnected colors, a Color Script locks all environmental and figure-lighting
  stops into one cohesive emotional key:
    1. `brahma_muhurta_dawn`      — Pre-dawn warm indigo-plum zenith -> soft
                                    rose-apricot horizon -> muted sepia-violet shadows.
    2. `suryodaya_golden_sunrise` — Warm saffron-gold sky -> glowing parchment-ivory
                                    sun band -> long golden rim light.
    3. `madhyahna_temple_ochre`   — Sunlit parchment-cream sky -> sandstone ochre
                                    ground -> warm sepia shadow.
    4. `godhuli_dusk_terracotta`  — Dust-hour burnt-sienna/vermilion sky -> amber-gold
                                    horizon glow -> deep plum-umber shadows.
    5. `raudra_eclipse_war`       — Smoky bronze-crimson eclipse sky -> molten saffron
                                    horizon slit -> dramatic crimson-gold rim.
    6. `sharad_purnima_moonlight` — Warm slate-indigo sanctuary sky -> soft
                                    parchment-ivory moon halo -> warm-umber shadows.

Strict Warm Grainy Shin-chan Crayon Palette Compliance:
  - Zero pure dark zero-hex, zero harsh pure white, zero neon RGB, zero cold cyan.
  - All interpolated hexes and PIL atmospheric passes are locked inside the warm
    crayon gamut with full NaN/Inf safety and zero duplicate SVG IDs.
"""

from __future__ import annotations

import colorsys
import itertools
import math
import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image, ImageFilter

__all__ = [
    "ColorScriptSpec",
    "COLOR_SCRIPTS",
    "USAGE_NOTES",
    "register_color_script",
    "unregister_color_script",
    "list_color_scripts",
    "get_color_script",
    "interpolate_color_script",
    "render_color_script_backdrop_svg",
    "apply_color_script_atmosphere_pil",
    "color_script_showcase_frame",
]

# ---------------------------------------------------------------------------
# Internal Safe Math, UID & Warm-Crayon Gamut Utilities
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")


def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(v):
        return default
    if lo is not None and v < lo:
        return lo
    if hi is not None and v > hi:
        return hi
    return v


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default, lo=64.0, hi=8192.0)


def _safe_phase(val: Any) -> float:
    v = _safe_float(val, 0.5)
    return v % 1.0


def _fmt(val: float) -> str:
    if not math.isfinite(val):
        return "0"
    if abs(val) < 1e-6:
        return "0"
    s = f"{val:.2f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def _make_uid(uid: Optional[str], prefix: str = "acs") -> str:
    if uid is not None:
        cleaned = re.sub(r"[^A-Za-z0-9_-]", "", str(uid))
        if cleaned:
            return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _norm_view(view: Optional[str], default: str = "3/4") -> str:
    if not view:
        return default
    v = str(view).strip().lower()
    if v in ("front", "f", "frontal"):
        return "front"
    if v in ("side", "profile", "s", "left", "right"):
        return "side"
    if v in ("3/4", "three_quarter", "three-quarter", "3q", "tq"):
        return "3/4"
    return default


def _hex_to_rgb01(hx: str, fallback: Tuple[float, float, float] = (0.85, 0.72, 0.55)) -> Tuple[float, float, float]:
    if not isinstance(hx, str):
        return fallback
    m = _HEX_RE.match(hx.strip())
    if not m:
        return fallback
    raw = m.group(1)
    return (
        int(raw[0:2], 16) / 255.0,
        int(raw[2:4], 16) / 255.0,
        int(raw[4:6], 16) / 255.0,
    )


def _enforce_warm_crayon_rgb01(r: float, g: float, b: float) -> Tuple[float, float, float]:
    """Lock an RGB01 triple strictly inside the warm grainy Shin-chan crayon gamut:
      - No pure black (warm sepia-indigo floor >= 0.075)
      - No harsh pure white (warm parchment ceiling <= 0.962)
      - No neon RGB (if S > 0.88 and V > 0.92, tame S and V smoothly)
      - No cold cyan (if H in [172, 208] deg and S > 0.48, pull hue/sat warmer)
    """
    r = _safe_float(r, 0.5, 0.0, 1.0)
    g = _safe_float(g, 0.45, 0.0, 1.0)
    b = _safe_float(b, 0.38, 0.0, 1.0)

    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0

    # 1. Eliminate cold cyan band (172..208 deg, S > 0.48)
    if 172.0 <= h_deg <= 208.0 and s > 0.48:
        s = min(s, 0.44)
        # Shift slightly toward warm slate-indigo (220 deg) or muted sage (155 deg)
        h_deg = 222.0 if h_deg >= 190.0 else 156.0
        h = h_deg / 360.0

    # 2. Eliminate neon RGB ceiling (S > 0.88 and V > 0.92)
    if s > 0.86 and v > 0.91:
        s = min(s, 0.84)
        v = min(v, 0.92)

    # 3. Warm floor & parchment highlight ceiling
    if v < 0.095:
        v = 0.095
        if s < 0.12:
            h = 28.0 / 360.0
            s = 0.22
    if v > 0.962:
        v = 0.962
    if v > 0.935 and s < 0.04:
        # Keep bright highlights softly warm-ivory rather than stark neutral white
        h = 40.0 / 360.0
        s = 0.075

    rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
    # Final channel floor/ceiling safety
    rr = max(0.065, min(0.965, rr))
    gg = max(0.055, min(0.955, gg))
    bb = max(0.060, min(0.935, bb))
    return (rr, gg, bb)


def _rgb01_to_hex(r: float, g: float, b: float) -> str:
    rr, gg, bb = _enforce_warm_crayon_rgb01(r, g, b)
    return f"#{int(round(rr * 255.0)):02x}{int(round(gg * 255.0)):02x}{int(round(bb * 255.0)):02x}"


def _lerp_hex(hx_a: str, hx_b: str, t: float) -> str:
    tt = _safe_float(t, 0.5, 0.0, 1.0)
    ra, ga, ba = _hex_to_rgb01(hx_a)
    rb, gb, bb = _hex_to_rgb01(hx_b)
    return _rgb01_to_hex(
        ra + (rb - ra) * tt,
        ga + (gb - ga) * tt,
        ba + (bb - ba) * tt,
    )


def _lock_warm_crayon_gamut_np(arr: np.ndarray) -> np.ndarray:
    """Vectorized warm-crayon gamut lock on float32 RGB image array in [0, 1].
    Delegates to `crayon_grade.enforce_crayon_gamut_array` when available (falling
    back to the local implementation on ImportError), and enforces strict [10, 244]
    uint8-equivalent codec safety.
    Guarantees:
      - 0 pure black pixels
      - 0 pure white pixels
      - 0 neon RGB pixels (S > 0.92 & V > 0.95)
      - 0 cold cyan pixels (H in [175, 205] deg & S > 0.55)
    """
    try:
        from crayon_grade import enforce_crayon_gamut_array as _enforce_cg
    except ImportError:
        _enforce_cg = None

    if _enforce_cg is not None:
        out = _enforce_cg(arr)
        return np.clip(out, 10.0 / 255.0, 244.0 / 255.0).astype(np.float32, copy=False)

    out = np.nan_to_num(arr, nan=0.5, posinf=0.95, neginf=0.08).astype(np.float32, copy=True)
    out = np.clip(out, 0.0, 1.0)

    r = out[..., 0]
    g = out[..., 1]
    b = out[..., 2]

    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    sat = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    val = cmax

    # Compute hue in degrees [0, 360)
    hue = np.zeros_like(cmax)
    mask_d = delta > 1e-6
    m_r = mask_d & (cmax == r)
    m_g = mask_d & (cmax == g) & (~m_r)
    m_b = mask_d & (~m_r) & (~m_g)

    hue[m_r] = (60.0 * (((g[m_r] - b[m_r]) / delta[m_r]) % 6.0))
    hue[m_g] = (60.0 * (((b[m_g] - r[m_g]) / delta[m_g]) + 2.0))
    hue[m_b] = (60.0 * (((r[m_b] - g[m_b]) / delta[m_b]) + 4.0))

    # 1. Tame any cold cyan pixels (H in [170, 210] deg, S > 0.45)
    cyan_mask = (hue >= 170.0) & (hue <= 210.0) & (sat > 0.45)
    if np.any(cyan_mask):
        # Pull toward warm parchment-slate by lifting R and gently damping G/B chroma
        lum_c = 0.30 * r[cyan_mask] + 0.56 * g[cyan_mask] + 0.14 * b[cyan_mask]
        out[cyan_mask, 0] = r[cyan_mask] * 0.48 + lum_c * 0.52 + 0.03
        out[cyan_mask, 1] = g[cyan_mask] * 0.56 + lum_c * 0.44
        out[cyan_mask, 2] = b[cyan_mask] * 0.56 + lum_c * 0.44

    # 2. Tame any neon RGB pixels (S > 0.88 and V > 0.91)
    neon_mask = (sat > 0.88) & (val > 0.91)
    if np.any(neon_mask):
        lum_n = 0.30 * out[neon_mask, 0] + 0.58 * out[neon_mask, 1] + 0.12 * out[neon_mask, 2]
        out[neon_mask, 0] = np.minimum(0.93, out[neon_mask, 0] * 0.78 + lum_n * 0.22)
        out[neon_mask, 1] = np.minimum(0.92, out[neon_mask, 1] * 0.78 + lum_n * 0.22)
        out[neon_mask, 2] = np.minimum(0.90, out[neon_mask, 2] * 0.78 + lum_n * 0.22)

    # 3. Warm floor (no pure dark zero-clip) & warm ivory highlight ceiling (no pure white)
    out[..., 0] = np.clip(out[..., 0], 0.072, 244.0 / 255.0)
    out[..., 1] = np.clip(out[..., 1], 0.060, 0.952)
    out[..., 2] = np.clip(out[..., 2], 0.066, 0.932)
    return out


# ---------------------------------------------------------------------------
# 1. Typed ColorScriptSpec & Extensible COLOR_SCRIPTS Registry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ColorScriptSpec:
    """Unified Ghibli/Shinkai/KyoAni/Ufotable anime Color Script specification.

    Locks sky, horizon haze, celestial orb, ground bounce, directional shadow,
    rim key/fill, cloud light/shadow, and PIL atmospheric harmonization into
    one cohesive warm-crayon emotional key.
    """

    name: str
    title: str
    mood: str
    sky_zenith: str
    sky_mid: str
    sky_horizon: str
    aerial_haze: str
    orb_core: str
    orb_halo: str
    orb_type: str  # "dawn_glow" | "sun" | "eclipse" | "moon"
    ground_far: str
    ground_near: str
    ground_bounce: str
    shadow_tint: str
    rim_key: str
    rim_fill: str
    cloud_lit: str
    cloud_shadow: str
    vignette_tint: str
    atmo_tint: str
    atmo_gamma: float = 1.0
    warmth_bias: float = 0.08
    default_sun_x: float = 0.68
    default_sun_y: float = 0.34
    recommended_sfx: Tuple[str, ...] = ("temple_bell_ghanta",)


_BUILTIN_COLOR_SCRIPTS: Dict[str, ColorScriptSpec] = {
    "brahma_muhurta_dawn": ColorScriptSpec(
        name="brahma_muhurta_dawn",
        title="Brahma Muhurta Dawn",
        mood="sacred_awakening",
        sky_zenith="#2b2246",
        sky_mid="#5e3e63",
        sky_horizon="#d98e7c",
        aerial_haze="#e8b89e",
        orb_core="#f4e2c8",
        orb_halo="#e39f82",
        orb_type="dawn_glow",
        ground_far="#4e3b57",
        ground_near="#372840",
        ground_bounce="#c48374",
        shadow_tint="#2a1d38",
        rim_key="#f2c49c",
        rim_fill="#b5809c",
        cloud_lit="#edc2a6",
        cloud_shadow="#4a3354",
        vignette_tint="#241a33",
        atmo_tint="#c98f88",
        atmo_gamma=0.96,
        warmth_bias=0.07,
        default_sun_x=0.72,
        default_sun_y=0.56,
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
    "suryodaya_golden_sunrise": ColorScriptSpec(
        name="suryodaya_golden_sunrise",
        title="Suryodaya Golden Sunrise",
        mood="heroic_dawn",
        sky_zenith="#bf6d3b",
        sky_mid="#e09c52",
        sky_horizon="#f4deb0",
        aerial_haze="#f2d294",
        orb_core="#f6ecd2",
        orb_halo="#ebb658",
        orb_type="sun",
        ground_far="#b3804c",
        ground_near="#7d5432",
        ground_bounce="#e3ad62",
        shadow_tint="#3d271b",
        rim_key="#f4cf78",
        rim_fill="#de8a3a",
        cloud_lit="#f5e3ba",
        cloud_shadow="#9c613c",
        vignette_tint="#382418",
        atmo_tint="#e5a95e",
        atmo_gamma=1.04,
        warmth_bias=0.12,
        default_sun_x=0.70,
        default_sun_y=0.36,
        recommended_sfx=("shankha_conch_blow", "temple_bell_ghanta"),
    ),
    "madhyahna_temple_ochre": ColorScriptSpec(
        name="madhyahna_temple_ochre",
        title="Madhyahna Temple Ochre",
        mood="serene_sanctuary",
        sky_zenith="#c4b28d",
        sky_mid="#e2d5b2",
        sky_horizon="#f3e8cf",
        aerial_haze="#efe0bd",
        orb_core="#f6eedb",
        orb_halo="#ebd08d",
        orb_type="sun",
        ground_far="#c79b63",
        ground_near="#946a3c",
        ground_bounce="#dfba82",
        shadow_tint="#452f20",
        rim_key="#f5e4b8",
        rim_fill="#d6a562",
        cloud_lit="#f5ecd6",
        cloud_shadow="#a88f6c",
        vignette_tint="#4a3423",
        atmo_tint="#dec496",
        atmo_gamma=1.03,
        warmth_bias=0.10,
        default_sun_x=0.62,
        default_sun_y=0.22,
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
    "godhuli_dusk_terracotta": ColorScriptSpec(
        name="godhuli_dusk_terracotta",
        title="Godhuli Dusk Terracotta",
        mood="bittersweet_dusk",
        sky_zenith="#592a3b",
        sky_mid="#b54b38",
        sky_horizon="#e68d4a",
        aerial_haze="#e8a664",
        orb_core="#f5dfa6",
        orb_halo="#de7738",
        orb_type="sun",
        ground_far="#6e3e32",
        ground_near="#422424",
        ground_bounce="#cc6e3e",
        shadow_tint="#341e2e",
        rim_key="#f2ba66",
        rim_fill="#d15f38",
        cloud_lit="#f2b874",
        cloud_shadow="#572b38",
        vignette_tint="#2e1a24",
        atmo_tint="#d97b4a",
        atmo_gamma=0.95,
        warmth_bias=0.11,
        default_sun_x=0.68,
        default_sun_y=0.44,
        recommended_sfx=("shankha_conch_blow", "petal_wind_chime"),
    ),
    "raudra_eclipse_war": ColorScriptSpec(
        name="raudra_eclipse_war",
        title="Raudra Eclipse War",
        mood="apocalyptic_wrath",
        sky_zenith="#261724",
        sky_mid="#542228",
        sky_horizon="#943528",
        aerial_haze="#bd4c2c",
        orb_core="#eb9d38",
        orb_halo="#c94326",
        orb_type="eclipse",
        ground_far="#472322",
        ground_near="#2b1718",
        ground_bounce="#ad4328",
        shadow_tint="#24141c",
        rim_key="#ed9634",
        rim_fill="#c43e28",
        cloud_lit="#d96d34",
        cloud_shadow="#361a22",
        vignette_tint="#211219",
        atmo_tint="#b8482c",
        atmo_gamma=0.88,
        warmth_bias=0.09,
        default_sun_x=0.68,
        default_sun_y=0.30,
        recommended_sfx=("astra_charge_hum", "impact_thunder_thump", "chariot_hooves_rumble"),
    ),
    "sharad_purnima_moonlight": ColorScriptSpec(
        name="sharad_purnima_moonlight",
        title="Sharad Purnima Moonlight",
        mood="tranquil_devotion",
        sky_zenith="#221f3b",
        sky_mid="#373156",
        sky_horizon="#59507a",
        aerial_haze="#82799c",
        orb_core="#f3ebd6",
        orb_halo="#d6cebf",
        orb_type="moon",
        ground_far="#4e4562",
        ground_near="#312a42",
        ground_bounce="#998fa8",
        shadow_tint="#231c36",
        rim_key="#ede4d0",
        rim_fill="#9d93b5",
        cloud_lit="#cfc7c2",
        cloud_shadow="#322b4c",
        vignette_tint="#1e1a33",
        atmo_tint="#70688c",
        atmo_gamma=0.92,
        warmth_bias=0.04,
        default_sun_x=0.72,
        default_sun_y=0.24,
        recommended_sfx=("petal_wind_chime", "temple_bell_ghanta"),
    ),
}

COLOR_SCRIPTS: Dict[str, ColorScriptSpec] = dict(_BUILTIN_COLOR_SCRIPTS)


def register_color_script(
    name: str,
    spec: ColorScriptSpec,
    overwrite: bool = False,
) -> ColorScriptSpec:
    """Register a custom ColorScriptSpec in the global `COLOR_SCRIPTS` registry."""
    key = str(name).strip().lower()
    if not key:
        raise ValueError("Color script name must be a non-empty string.")
    if not isinstance(spec, ColorScriptSpec):
        raise TypeError("spec must be an instance of ColorScriptSpec.")
    if key in COLOR_SCRIPTS and not overwrite:
        raise ValueError(
            f"Color script '{key}' is already registered. Pass overwrite=True to replace it."
        )
    # Lock all color fields into warm-crayon gamut on registration
    safe_spec = replace(
        spec,
        name=key,
        sky_zenith=_rgb01_to_hex(*_hex_to_rgb01(spec.sky_zenith)),
        sky_mid=_rgb01_to_hex(*_hex_to_rgb01(spec.sky_mid)),
        sky_horizon=_rgb01_to_hex(*_hex_to_rgb01(spec.sky_horizon)),
        aerial_haze=_rgb01_to_hex(*_hex_to_rgb01(spec.aerial_haze)),
        orb_core=_rgb01_to_hex(*_hex_to_rgb01(spec.orb_core)),
        orb_halo=_rgb01_to_hex(*_hex_to_rgb01(spec.orb_halo)),
        ground_far=_rgb01_to_hex(*_hex_to_rgb01(spec.ground_far)),
        ground_near=_rgb01_to_hex(*_hex_to_rgb01(spec.ground_near)),
        ground_bounce=_rgb01_to_hex(*_hex_to_rgb01(spec.ground_bounce)),
        shadow_tint=_rgb01_to_hex(*_hex_to_rgb01(spec.shadow_tint)),
        rim_key=_rgb01_to_hex(*_hex_to_rgb01(spec.rim_key)),
        rim_fill=_rgb01_to_hex(*_hex_to_rgb01(spec.rim_fill)),
        cloud_lit=_rgb01_to_hex(*_hex_to_rgb01(spec.cloud_lit)),
        cloud_shadow=_rgb01_to_hex(*_hex_to_rgb01(spec.cloud_shadow)),
        vignette_tint=_rgb01_to_hex(*_hex_to_rgb01(spec.vignette_tint)),
        atmo_tint=_rgb01_to_hex(*_hex_to_rgb01(spec.atmo_tint)),
        atmo_gamma=_safe_float(spec.atmo_gamma, 1.0, 0.72, 1.35),
        warmth_bias=_safe_float(spec.warmth_bias, 0.08, 0.0, 0.25),
        default_sun_x=_safe_float(spec.default_sun_x, 0.68, 0.05, 0.95),
        default_sun_y=_safe_float(spec.default_sun_y, 0.34, 0.08, 0.85),
    )
    COLOR_SCRIPTS[key] = safe_spec
    return safe_spec


def unregister_color_script(name: str) -> Optional[ColorScriptSpec]:
    """Remove a color script from `COLOR_SCRIPTS` and return it (or None if absent)."""
    key = str(name).strip().lower()
    return COLOR_SCRIPTS.pop(key, None)


def list_color_scripts() -> List[str]:
    """Return all registered color script names in deterministic order."""
    return list(COLOR_SCRIPTS.keys())


def get_color_script(name: Union[str, ColorScriptSpec]) -> ColorScriptSpec:
    """Resolve a ColorScriptSpec by name or pass through an existing ColorScriptSpec."""
    if isinstance(name, ColorScriptSpec):
        return name
    key = str(name).strip().lower()
    if key in COLOR_SCRIPTS:
        return COLOR_SCRIPTS[key]
    raise KeyError(
        f"Unknown color script '{name}'. Available scripts: {', '.join(list_color_scripts())}"
    )


# ---------------------------------------------------------------------------
# 2. Smooth Warm-Gamut-Safe Color Script Interpolation
# ---------------------------------------------------------------------------

def interpolate_color_script(
    script_a: Union[str, ColorScriptSpec] = "brahma_muhurta_dawn",
    script_b: Union[str, ColorScriptSpec] = "suryodaya_golden_sunrise",
    t: float = 0.5,
) -> ColorScriptSpec:
    """Smoothly interpolate between two ColorScriptSpecs across a time-of-day
    or emotional lighting arc.

    NaN/Inf-safe on `t` (clamped to [0.0, 1.0]) and guarantees every output hex
    remains strictly inside the warm grainy Shin-chan crayon gamut.
    """
    spec_a = get_color_script(script_a)
    spec_b = get_color_script(script_b)
    tt = _safe_float(t, 0.5, 0.0, 1.0)
    # Gentle smoothstep for filmic ease-in/out across lighting transitions
    s = tt * tt * (3.0 - 2.0 * tt)

    return ColorScriptSpec(
        name=f"{spec_a.name}__to__{spec_b.name}",
        title=spec_a.title if tt < 0.5 else spec_b.title,
        mood=spec_a.mood if tt < 0.5 else spec_b.mood,
        sky_zenith=_lerp_hex(spec_a.sky_zenith, spec_b.sky_zenith, s),
        sky_mid=_lerp_hex(spec_a.sky_mid, spec_b.sky_mid, s),
        sky_horizon=_lerp_hex(spec_a.sky_horizon, spec_b.sky_horizon, s),
        aerial_haze=_lerp_hex(spec_a.aerial_haze, spec_b.aerial_haze, s),
        orb_core=_lerp_hex(spec_a.orb_core, spec_b.orb_core, s),
        orb_halo=_lerp_hex(spec_a.orb_halo, spec_b.orb_halo, s),
        orb_type=spec_a.orb_type if tt < 0.5 else spec_b.orb_type,
        ground_far=_lerp_hex(spec_a.ground_far, spec_b.ground_far, s),
        ground_near=_lerp_hex(spec_a.ground_near, spec_b.ground_near, s),
        ground_bounce=_lerp_hex(spec_a.ground_bounce, spec_b.ground_bounce, s),
        shadow_tint=_lerp_hex(spec_a.shadow_tint, spec_b.shadow_tint, s),
        rim_key=_lerp_hex(spec_a.rim_key, spec_b.rim_key, s),
        rim_fill=_lerp_hex(spec_a.rim_fill, spec_b.rim_fill, s),
        cloud_lit=_lerp_hex(spec_a.cloud_lit, spec_b.cloud_lit, s),
        cloud_shadow=_lerp_hex(spec_a.cloud_shadow, spec_b.cloud_shadow, s),
        vignette_tint=_lerp_hex(spec_a.vignette_tint, spec_b.vignette_tint, s),
        atmo_tint=_lerp_hex(spec_a.atmo_tint, spec_b.atmo_tint, s),
        atmo_gamma=spec_a.atmo_gamma + (spec_b.atmo_gamma - spec_a.atmo_gamma) * s,
        warmth_bias=spec_a.warmth_bias + (spec_b.warmth_bias - spec_a.warmth_bias) * s,
        default_sun_x=spec_a.default_sun_x + (spec_b.default_sun_x - spec_a.default_sun_x) * s,
        default_sun_y=spec_a.default_sun_y + (spec_b.default_sun_y - spec_a.default_sun_y) * s,
        recommended_sfx=spec_a.recommended_sfx if tt < 0.5 else spec_b.recommended_sfx,
    )


# ---------------------------------------------------------------------------
# 3. Embeddable Color-Script Backdrop SVG Renderer
# ---------------------------------------------------------------------------

def render_color_script_backdrop_svg(
    script: Union[str, ColorScriptSpec] = "godhuli_dusk_terracotta",
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    sun_x: float = 0.68,
    sun_y: float = 0.34,
    uid: Optional[str] = None,
) -> str:
    """Render an embeddable `<g>` SVG backdrop governed by a unified ColorScriptSpec:
      - Multi-stop sky gradient (zenith -> mid -> horizon)
      - Celestial orb (sun / full moon / solar eclipse corona / pre-dawn glow)
      - Painterly Ghibli/Shinkai layered clouds with lit crests & shaded undersides
      - Distant temple shikharas & sacred mountain ridges veiled in aerial haze
      - Horizon atmospheric mist band
      - Warm ground plane with celestial ground-bounce wash & floating motes
    """
    spec = get_color_script(script)
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    sx_f = _safe_float(sun_x, spec.default_sun_x, 0.06, 0.94)
    sy_f = _safe_float(sun_y, spec.default_sun_y, 0.08, 0.72)
    u = _make_uid(uid, "csb")
    sc = min(w, h) / 720.0

    ox = w * sx_f
    oy = h * sy_f
    horizon_y = h * 0.715
    drift = math.sin(p * math.tau) * 18.0 * sc
    shimmer = 0.5 + 0.5 * math.sin(p * math.tau * 2.0)

    parts: List[str] = [
        f'<g id="{u}_backdrop" data-module="anime_color_script_engine" '
        f'data-color-script="{spec.name}" data-mood="{spec.mood}">',
        "<defs>",
        # 1. Sky multi-stop gradient
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.sky_zenith}"/>'
        f'<stop offset="48%" stop-color="{spec.sky_mid}"/>'
        f'<stop offset="86%" stop-color="{spec.sky_horizon}"/>'
        f'<stop offset="100%" stop-color="{spec.aerial_haze}"/>'
        f"</linearGradient>",
        # 2. Celestial orb radial halo
        f'<radialGradient id="{u}_orb_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{spec.orb_core}" stop-opacity="0.95"/>'
        f'<stop offset="32%" stop-color="{spec.orb_halo}" stop-opacity="0.62"/>'
        f'<stop offset="70%" stop-color="{spec.sky_horizon}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{spec.sky_mid}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        # 3. Horizon atmospheric haze band
        f'<linearGradient id="{u}_haze" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.aerial_haze}" stop-opacity="0.0"/>'
        f'<stop offset="52%" stop-color="{spec.aerial_haze}" stop-opacity="0.58"/>'
        f'<stop offset="100%" stop-color="{spec.ground_bounce}" stop-opacity="0.0"/>'
        f"</linearGradient>",
        # 4. Warm ground plane gradient
        f'<linearGradient id="{u}_ground" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.ground_far}"/>'
        f'<stop offset="100%" stop-color="{spec.ground_near}"/>'
        f"</linearGradient>",
        # 5. Ground bounce reflection under orb
        f'<radialGradient id="{u}_bounce" cx="50%" cy="22%" r="65%">'
        f'<stop offset="0%" stop-color="{spec.ground_bounce}" stop-opacity="0.52"/>'
        f'<stop offset="65%" stop-color="{spec.ground_bounce}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{spec.ground_near}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        # 6. Soft cloud gradient
        f'<linearGradient id="{u}_cloud" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{spec.cloud_lit}"/>'
        f'<stop offset="68%" stop-color="{spec.aerial_haze}"/>'
        f'<stop offset="100%" stop-color="{spec.cloud_shadow}"/>'
        f"</linearGradient>",
        "</defs>",
    ]

    # Sky fill
    parts.append(
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_sky)"/>'
    )

    # Subtle twinkling warm stars for pre-dawn, eclipse, and moonlight
    if spec.orb_type in ("moon", "dawn_glow", "eclipse"):
        star_op = 0.68 if spec.orb_type == "moon" else (0.42 if spec.orb_type == "dawn_glow" else 0.34)
        star_coords = [
            (0.08, 0.11, 2.1), (0.16, 0.19, 1.5), (0.24, 0.08, 2.3),
            (0.33, 0.15, 1.6), (0.42, 0.09, 2.0), (0.51, 0.17, 1.4),
            (0.60, 0.10, 1.9), (0.83, 0.12, 2.2), (0.91, 0.21, 1.6),
            (0.12, 0.28, 1.3), (0.47, 0.24, 1.5), (0.88, 0.08, 1.8),
        ]
        for idx, (st_x, st_y, st_r) in enumerate(star_coords):
            tw = 0.55 + 0.45 * math.sin(p * math.tau + idx * 1.15)
            parts.append(
                f'<circle cx="{_fmt(w * st_x)}" cy="{_fmt(h * st_y)}" '
                f'r="{_fmt(st_r * sc)}" fill="{spec.orb_core}" opacity="{_fmt(star_op * tw)}"/>'
            )

    # Celestial orb + atmospheric halo
    halo_r = (255.0 if spec.orb_type != "moon" else 205.0) * sc * (0.97 + 0.04 * shimmer)
    parts.append(
        f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(halo_r)}" fill="url(#{u}_orb_halo)"/>'
    )

    if spec.orb_type == "eclipse":
        # Blazing molten saffron-gold corona rays around dark umber eclipsed sun
        for ray_i in range(12):
            ang = (ray_i / 12.0) * math.tau + p * 0.25
            r_in = 50.0 * sc
            r_out = (118.0 + (ray_i % 3) * 28.0) * sc
            x1 = ox + math.cos(ang - 0.07) * r_in
            y1 = oy + math.sin(ang - 0.07) * r_in
            x2 = ox + math.cos(ang) * r_out
            y2 = oy + math.sin(ang) * r_out
            x3 = ox + math.cos(ang + 0.07) * r_in
            y3 = oy + math.sin(ang + 0.07) * r_in
            parts.append(
                f'<polygon points="{_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)} {_fmt(x3)},{_fmt(y3)}" '
                f'fill="{spec.orb_core}" opacity="0.46"/>'
            )
        # Corona ring
        parts.append(
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(54.0 * sc)}" '
            f'fill="none" stroke="{spec.orb_core}" stroke-width="{_fmt(7.5 * sc)}" opacity="0.92"/>'
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(48.0 * sc)}" '
            f'fill="{spec.shadow_tint}" stroke="{spec.rim_key}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
    elif spec.orb_type == "moon":
        # Warm parchment-ivory Sharad Purnima full moon with soft crater shading
        parts.append(
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(46.0 * sc)}" '
            f'fill="{spec.orb_core}" opacity="0.96"/>'
            f'<circle cx="{_fmt(ox - 12.0 * sc)}" cy="{_fmt(oy - 8.0 * sc)}" r="{_fmt(13.0 * sc)}" '
            f'fill="{spec.orb_halo}" opacity="0.34"/>'
            f'<circle cx="{_fmt(ox + 15.0 * sc)}" cy="{_fmt(oy + 10.0 * sc)}" r="{_fmt(10.0 * sc)}" '
            f'fill="{spec.orb_halo}" opacity="0.28"/>'
            f'<circle cx="{_fmt(ox + 5.0 * sc)}" cy="{_fmt(oy - 16.0 * sc)}" r="{_fmt(7.5 * sc)}" '
            f'fill="{spec.orb_halo}" opacity="0.24"/>'
        )
    elif spec.orb_type == "dawn_glow":
        # Soft pre-dawn rising sun crest glowing near the horizon
        parts.append(
            f'<ellipse cx="{_fmt(ox)}" cy="{_fmt(oy)}" rx="{_fmt(128.0 * sc)}" ry="{_fmt(62.0 * sc)}" '
            f'fill="{spec.orb_halo}" opacity="0.44"/>'
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(34.0 * sc)}" '
            f'fill="{spec.orb_core}" opacity="0.82"/>'
        )
    else:
        # Sun disc with warm inner ring
        parts.append(
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(58.0 * sc)}" '
            f'fill="{spec.orb_halo}" opacity="0.42"/>'
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(42.0 * sc)}" '
            f'fill="{spec.orb_core}" opacity="0.95"/>'
        )

    # Painterly Ghibli / Shinkai cloud banks (lit top edge, shaded belly)
    cloud_specs = [
        (0.18, 0.25, 1.05, 0.80),
        (0.47, 0.19, 0.85, 0.68),
        (0.84, 0.29, 0.96, 0.76),
    ]
    for idx, (cx_f, cy_f, c_sc, op) in enumerate(cloud_specs):
        cx_c = w * cx_f + drift * (0.65 + idx * 0.22)
        cy_c = h * cy_f
        rx1 = 84.0 * c_sc * sc
        ry1 = 26.0 * c_sc * sc
        parts.append(
            f'<g opacity="{_fmt(op)}">'
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c + 8.0 * sc)}" rx="{_fmt(rx1 * 1.18)}" ry="{_fmt(ry1 * 0.78)}" '
            f'fill="{spec.cloud_shadow}" opacity="0.52"/>'
            f'<ellipse cx="{_fmt(cx_c - rx1 * 0.48)}" cy="{_fmt(cy_c)}" rx="{_fmt(rx1 * 0.66)}" ry="{_fmt(ry1 * 0.85)}" '
            f'fill="url(#{u}_cloud)"/>'
            f'<ellipse cx="{_fmt(cx_c + rx1 * 0.44)}" cy="{_fmt(cy_c + 2.0 * sc)}" rx="{_fmt(rx1 * 0.62)}" ry="{_fmt(ry1 * 0.76)}" '
            f'fill="url(#{u}_cloud)"/>'
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c - 6.0 * sc)}" rx="{_fmt(rx1 * 0.82)}" ry="{_fmt(ry1)}" '
            f'fill="url(#{u}_cloud)"/>'
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c - 12.0 * sc)}" rx="{_fmt(rx1 * 0.54)}" ry="{_fmt(ry1 * 0.42)}" '
            f'fill="{spec.cloud_lit}" opacity="0.72"/>'
            f"</g>"
        )

    # Distant sacred mountain ridge & temple shikhara silhouettes veiled in aerial haze
    parts.append(
        f'<path d="M 0 {_fmt(horizon_y)} '
        f'Q {_fmt(w * 0.14)} {_fmt(horizon_y - 112 * sc)} {_fmt(w * 0.30)} {_fmt(horizon_y - 52 * sc)} '
        f'Q {_fmt(w * 0.48)} {_fmt(horizon_y - 135 * sc)} {_fmt(w * 0.66)} {_fmt(horizon_y - 60 * sc)} '
        f'Q {_fmt(w * 0.84)} {_fmt(horizon_y - 118 * sc)} {_fmt(w)} {_fmt(horizon_y - 44 * sc)} '
        f'L {_fmt(w)} {_fmt(horizon_y + 24 * sc)} L 0 {_fmt(horizon_y + 24 * sc)} Z" '
        f'fill="{spec.ground_far}" opacity="0.56"/>'
    )
    # Distant carved temple shikhara silhouette on left-mid horizon
    tx = w * 0.21
    ty = horizon_y - 6.0 * sc
    parts.append(
        f'<g opacity="0.62" fill="{spec.ground_far}">'
        f'<path d="M {_fmt(tx - 38 * sc)} {_fmt(ty)} L {_fmt(tx - 24 * sc)} {_fmt(ty - 64 * sc)} '
        f'Q {_fmt(tx)} {_fmt(ty - 108 * sc)} {_fmt(tx + 24 * sc)} {_fmt(ty - 64 * sc)} '
        f'L {_fmt(tx + 38 * sc)} {_fmt(ty)} Z"/>'
        f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty - 94 * sc)}" r="{_fmt(6.0 * sc)}" fill="{spec.rim_key}" opacity="0.75"/>'
        f'<path d="M {_fmt(tx + 52 * sc)} {_fmt(ty)} L {_fmt(tx + 60 * sc)} {_fmt(ty - 42 * sc)} '
        f'Q {_fmt(tx + 74 * sc)} {_fmt(ty - 68 * sc)} {_fmt(tx + 88 * sc)} {_fmt(ty - 42 * sc)} '
        f'L {_fmt(tx + 96 * sc)} {_fmt(ty)} Z"/>'
        f"</g>"
    )

    # Horizon atmospheric haze band (merges sky & distant ridges cleanly)
    parts.append(
        f'<rect x="0" y="{_fmt(horizon_y - 92 * sc)}" width="{_fmt(w)}" height="{_fmt(150 * sc)}" '
        f'fill="url(#{u}_haze)"/>'
    )

    # Warm ground plane + horizon edge stroke
    parts.append(
        f'<rect x="0" y="{_fmt(horizon_y)}" width="{_fmt(w)}" height="{_fmt(h - horizon_y)}" '
        f'fill="url(#{u}_ground)"/>'
        f'<line x1="0" y1="{_fmt(horizon_y)}" x2="{_fmt(w)}" y2="{_fmt(horizon_y)}" '
        f'stroke="{spec.aerial_haze}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.55"/>'
    )

    # Warm ground bounce wash aligned beneath the celestial orb
    parts.append(
        f'<ellipse cx="{_fmt(ox)}" cy="{_fmt(horizon_y + (h - horizon_y) * 0.45)}" '
        f'rx="{_fmt(w * 0.42)}" ry="{_fmt((h - horizon_y) * 0.56)}" '
        f'fill="url(#{u}_bounce)"/>'
    )

    # Subtle sandstone terrace / earth contour lines for grounded perspective
    for row_i in range(3):
        ry = horizon_y + (34.0 + row_i * 58.0) * sc
        if ry < h - 8.0 * sc:
            parts.append(
                f'<line x1="{_fmt(w * 0.04)}" y1="{_fmt(ry)}" x2="{_fmt(w * 0.96)}" y2="{_fmt(ry)}" '
                f'stroke="{spec.shadow_tint}" stroke-width="{_fmt(1.4 * sc)}" opacity="0.22"/>'
            )

    # Floating atmospheric motes / embers / pollen illuminated by rim_key
    for idx in range(10):
        mx = w * (0.08 + ((idx * 0.091 + p * 0.09) % 0.84))
        my = h * (0.20 + ((idx * 0.17 + math.sin(p * math.tau + idx * 0.8) * 0.04) % 0.56))
        mr = (2.0 + (idx % 3) * 1.1) * sc
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{spec.rim_key}" opacity="{_fmt(0.42 + 0.18 * shimmer)}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 4. Vectorized PIL Atmospheric Color-Script Harmonizer
# ---------------------------------------------------------------------------

def apply_color_script_atmosphere_pil(
    img: Image.Image,
    script: Union[str, ColorScriptSpec] = "godhuli_dusk_terracotta",
    strength: float = 0.45,
) -> Image.Image:
    """Fast vectorized numpy/PIL atmospheric color-script harmonizer.

    Unifies any rendered frame into the active ColorScriptSpec's emotional key:
      1. Shadow-tint & highlight-rim split toning (shadows lean toward `shadow_tint`,
         highlights lean toward `rim_key`, midtones harmonize with `atmo_tint`).
      2. Subtle horizon aerial haze veil & warm ground-bounce uplift.
      3. Gentle warm vignette toward `vignette_tint`.
      4. Deterministic micro warm-crayon paper texture.
      5. Strict warm-crayon gamut lock (0 pure black, 0 pure white, 0 neon, 0 cold cyan).
    """
    if not isinstance(img, Image.Image):
        raise TypeError("apply_color_script_atmosphere_pil expects a PIL.Image.Image")

    spec = get_color_script(script)
    st = _safe_float(strength, 0.45, 0.0, 1.0)

    has_alpha = (img.mode == "RGBA")
    alpha_band = img.getchannel("A") if has_alpha else None
    rgb_img = img.convert("RGB")
    w, h = rgb_img.size

    arr = np.asarray(rgb_img, dtype=np.float32) / 255.0

    if st > 1e-4:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        xn = xx / max(1.0, float(w - 1))
        yn = yy / max(1.0, float(h - 1))

        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

        # 1. Gentle gamma shaping per time-of-day
        gamma_eff = 1.0 + (spec.atmo_gamma - 1.0) * st
        arr = np.power(np.clip(arr, 1e-4, 1.0), 1.0 / max(0.5, gamma_eff))

        # 2. Split-tone atmospheric harmonization (shadows -> shadow_tint, mids -> atmo_tint, highs -> rim_key)
        sh_rgb = np.array(_hex_to_rgb01(spec.shadow_tint), dtype=np.float32)
        mid_rgb = np.array(_hex_to_rgb01(spec.atmo_tint), dtype=np.float32)
        hi_rgb = np.array(_hex_to_rgb01(spec.rim_key), dtype=np.float32)

        w_sh = np.clip((0.42 - lum) / 0.42, 0.0, 1.0)[..., None]
        w_hi = np.clip((lum - 0.58) / 0.42, 0.0, 1.0)[..., None]
        w_mid = np.clip(1.0 - w_sh - w_hi, 0.0, 1.0)

        # Multiply-tinted shadow richness + soft-screen highlight glow + midtone wash
        shadow_target = arr * (0.55 + 0.45 * sh_rgb[None, None, :])
        mid_target = arr * 0.72 + mid_rgb[None, None, :] * 0.28
        hi_target = 1.0 - (1.0 - arr) * (1.0 - hi_rgb[None, None, :] * 0.26)

        harmonized = shadow_target * w_sh + mid_target * w_mid + hi_target * w_hi
        arr = arr * (1.0 - st * 0.58) + harmonized * (st * 0.58)

        # 3. Horizon aerial haze & celestial orb screen halation
        haze_rgb = np.array(_hex_to_rgb01(spec.aerial_haze), dtype=np.float32)
        haze_band = np.exp(-((yn - 0.68) ** 2) / 0.045) * (0.20 * st)
        arr = arr * (1.0 - haze_band[..., None]) + haze_rgb[None, None, :] * haze_band[..., None]

        # 4. Warm ground-bounce reflection in bottom 24%
        bounce_rgb = np.array(_hex_to_rgb01(spec.ground_bounce), dtype=np.float32)
        ground_w = np.clip((yn - 0.76) / 0.24, 0.0, 1.0) * (0.14 * st)
        arr = arr * (1.0 - ground_w[..., None]) + (arr * 0.5 + bounce_rgb[None, None, :] * 0.5) * ground_w[..., None]

        # 5. Soft warm highlight halation bloom
        hi_mask = np.clip((lum - 0.72) / 0.28, 0.0, 1.0)
        if float(np.max(hi_mask)) > 0.02:
            hi_u8 = np.clip(arr * hi_mask[..., None] * 255.0, 0, 255).astype(np.uint8)
            bloom_img = Image.fromarray(hi_u8, mode="RGB").filter(
                ImageFilter.GaussianBlur(radius=max(3.0, min(w, h) * 0.014))
            )
            bloom_arr = np.asarray(bloom_img, dtype=np.float32) / 255.0
            bloom_tinted = bloom_arr * (0.55 + 0.45 * hi_rgb[None, None, :]) * (0.28 * st)
            arr = 1.0 - (1.0 - arr) * (1.0 - np.clip(bloom_tinted, 0.0, 0.45))

        # 6. Gentle warm vignette toward vignette_tint
        vig_rgb = np.array(_hex_to_rgb01(spec.vignette_tint), dtype=np.float32)
        rad = np.sqrt(((xn - 0.5) * 1.15) ** 2 + ((yn - 0.48) * 1.15) ** 2)
        vig_w = (np.clip((rad - 0.44) / 0.56, 0.0, 1.0) ** 1.7) * (0.26 * st)
        arr = arr * (1.0 - vig_w[..., None]) + (arr * vig_rgb[None, None, :]) * vig_w[..., None]

        # 7. Subtle deterministic warm-crayon paper grain
        rng = np.random.default_rng(seed=w * 31 + h * 17 + len(spec.name) * 13)
        grain = rng.normal(loc=0.0, scale=0.012 * st, size=(h, w, 1)).astype(np.float32)
        arr = arr + grain

    # Strict warm-crayon pixel gamut lock (always applied, even if strength=0)
    arr = _lock_warm_crayon_gamut_np(arr)
    out = Image.fromarray((arr * 255.0).round().astype(np.uint8), mode="RGB")
    if has_alpha and alpha_band is not None:
        out.putalpha(alpha_band)
    return out


# ---------------------------------------------------------------------------
# 5. Standalone Showcase Frame API (with crayon_human.DEFS + Canon Deity)
# ---------------------------------------------------------------------------

def _get_crayon_defs() -> str:
    try:
        import crayon_human  # type: ignore
        return str(getattr(crayon_human, "DEFS", ""))
    except Exception:
        return ""


def _render_canon_deity_svg(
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
    """Resolve and place a canon deity from the kit cleanly with zero clipping."""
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


def color_script_showcase_frame(
    script: Union[str, ColorScriptSpec] = "godhuli_dusk_terracotta",
    canon: str = "rama",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
) -> str:
    """Render a standalone SVG frame demonstrating a unified anime Color Script:
      - Embeds `crayon_human.DEFS` cleanly once (zero duplicate SVG IDs)
      - Full harmonized Color Script backdrop (`render_color_script_backdrop_svg`)
      - Grounded contact AO + directional cast shadow tinted by `spec.shadow_tint`
      - Atmospheric backlight rim-halo behind the canon figure
      - Canon deity figure framed cleanly with zero border clipping
      - Directional warm rim-wash overlay + foreground illuminated motes
    """
    spec = get_color_script(script)
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    u = _make_uid(uid, "csf")
    sc = min(w, h) / 720.0

    # Framing coordinates chosen to guarantee zero border clipping for all deities & crowns
    cx_frac = 0.44 if vw != "front" else 0.46
    feet_y = h * 0.818
    place_y_frac = 0.375
    cx = w * cx_frac

    sun_x = spec.default_sun_x
    sun_y = spec.default_sun_y
    ox = w * sun_x
    oy = h * sun_y

    # Direction of cast shadow (projected away from celestial orb)
    shadow_dx = -1.0 if ox >= cx else 1.0
    shadow_len = (165.0 + 45.0 * (1.0 - max(0.15, min(0.85, 1.0 - sun_y)))) * sc

    # Emotion synced to narrative mood
    if spec.mood in ("apocalyptic_wrath",):
        em = "fierce"
    elif spec.mood in ("heroic_dawn", "bittersweet_dusk"):
        em = "determined"
    else:
        em = "serene"

    crayon_defs = _get_crayon_defs()
    backdrop_svg = render_color_script_backdrop_svg(
        script=spec,
        width=w_int,
        height=h_int,
        phase=p,
        sun_x=sun_x,
        sun_y=sun_y,
        uid=f"{u}_bg",
    )

    fig_svg = _render_canon_deity_svg(
        canon=canon,
        view=vw,
        w=w,
        h=h,
        cx_frac=cx_frac,
        gy_frac=place_y_frac,
        fig_scale_base=0.275,
        em=em,
        uid=f"{u}_ch",
    )

    # Directional rim wash gradient oriented from celestial orb across the figure
    rim_x1 = "100%" if ox >= cx else "0%"
    rim_x2 = "0%" if ox >= cx else "100%"
    shimmer = 0.5 + 0.5 * math.sin(p * math.tau * 2.0)

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w_int}" height="{h_int}" viewBox="0 0 {w_int} {h_int}" '
        f'data-module="anime_color_script_engine" data-color-script="{spec.name}" data-view="{vw}">',
        "<defs>",
        crayon_defs,
        f'<radialGradient id="{u}_back_rim" cx="50%" cy="46%" r="50%">'
        f'<stop offset="0%" stop-color="{spec.rim_key}" stop-opacity="0.56"/>'
        f'<stop offset="52%" stop-color="{spec.rim_fill}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{spec.sky_mid}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        f'<linearGradient id="{u}_rim_wash" x1="{rim_x1}" y1="18%" x2="{rim_x2}" y2="82%">'
        f'<stop offset="0%" stop-color="{spec.rim_key}" stop-opacity="0.30"/>'
        f'<stop offset="45%" stop-color="{spec.rim_fill}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{spec.shadow_tint}" stop-opacity="0.06"/>'
        f"</linearGradient>",
        f'<radialGradient id="{u}_cast_sh" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{spec.shadow_tint}" stop-opacity="0.62"/>'
        f'<stop offset="65%" stop-color="{spec.shadow_tint}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{spec.shadow_tint}" stop-opacity="0.0"/>'
        f"</radialGradient>",
        "</defs>",
        backdrop_svg,
        # Grounded directional cast shadow + crisp contact AO
        f'<g id="{u}_ground_shadow">',
        f'<ellipse cx="{_fmt(cx + shadow_dx * shadow_len * 0.42)}" cy="{_fmt(feet_y + 10.0 * sc)}" '
        f'rx="{_fmt(shadow_len * 0.68)}" ry="{_fmt(26.0 * sc)}" fill="url(#{u}_cast_sh)"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(feet_y + 4.0 * sc)}" '
        f'rx="{_fmt(66.0 * sc)}" ry="{_fmt(13.0 * sc)}" fill="{spec.shadow_tint}" opacity="0.58"/>',
        "</g>",
        # Atmospheric backlight rim halo behind deity
        f'<ellipse id="{u}_rim_back" cx="{_fmt(cx + (-shadow_dx) * 26.0 * sc)}" cy="{_fmt(feet_y - 210.0 * sc)}" '
        f'rx="{_fmt(165.0 * sc)}" ry="{_fmt(225.0 * sc)}" fill="url(#{u}_back_rim)"/>',
        # Canon deity figure
        fig_svg,
        # Directional warm rim-wash + subtle rim highlight arc along light-facing silhouette side
        f'<g id="{u}_rim_front" pointer-events="none">',
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_rim_wash)"/>',
        f'<ellipse cx="{_fmt(cx + (-shadow_dx) * 52.0 * sc)}" cy="{_fmt(feet_y - 205.0 * sc)}" '
        f'rx="{_fmt(84.0 * sc)}" ry="{_fmt(175.0 * sc)}" '
        f'fill="url(#{u}_back_rim)" opacity="{_fmt(0.32 + 0.08 * shimmer)}"/>',
        # Foreground atmospheric light motes
        f'<circle cx="{_fmt(cx + (-shadow_dx) * 118.0 * sc)}" cy="{_fmt(feet_y - 285.0 * sc)}" '
        f'r="{_fmt(4.2 * sc)}" fill="{spec.rim_key}" opacity="0.62"/>',
        f'<circle cx="{_fmt(cx + (-shadow_dx) * 86.0 * sc)}" cy="{_fmt(feet_y - 145.0 * sc)}" '
        f'r="{_fmt(3.1 * sc)}" fill="{spec.orb_core}" opacity="0.54"/>',
        f'<circle cx="{_fmt(cx + shadow_dx * 105.0 * sc)}" cy="{_fmt(feet_y - 220.0 * sc)}" '
        f'r="{_fmt(2.8 * sc)}" fill="{spec.rim_fill}" opacity="0.46"/>',
        "</g>",
        "</svg>",
    ]
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. Complete USAGE_NOTES
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use `anime_color_script_engine.py` whenever an episode, shot sequence, or "
        "single hero frame needs unified Ghibli/Shinkai/KyoAni/Ufotable time-of-day "
        "color harmony—locking sky zenith/horizon, aerial haze, celestial orb, ground "
        "bounce, directional shadow tint, rim highlight, and PIL atmospheric grading "
        "into one coherent emotional key, or smoothly transitioning across narrative "
        "beats (e.g., Brahma Muhurta dawn -> Suryodaya sunrise -> Godhuli dusk -> "
        "Raudra eclipse -> Sharad Purnima moonlight)."
    ),
    "avoid_when": (
        "Avoid stacking `apply_color_script_atmosphere_pil(..., strength > 0.65)` on "
        "top of an already heavily color-graded frame (e.g., after `apply_cinema_lighting_pil` "
        "at full strength) without reducing `strength` to `0.25..0.40`, or you may "
        "over-compress midtone contrast. Also avoid using `raudra_eclipse_war` for "
        "gentle devotional kids stories—prefer `brahma_muhurta_dawn`, `suryodaya_golden_sunrise`, "
        "`madhyahna_temple_ochre`, or `sharad_purnima_moonlight`."
    ),
    "how_to_extend": (
        "Instantiate a frozen `ColorScriptSpec(...)` with your custom warm-crayon hex "
        "stops and call `register_color_script('my_custom_arc', spec, overwrite=False)`. "
        "Registration automatically locks every swatch into the warm Shin-chan crayon "
        "gamut (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan). Use "
        "`interpolate_color_script(a, b, t)` to animate smooth real-time transitions "
        "between any built-in or custom scripts, and `unregister_color_script(name)` "
        "to clean up temporary test presets."
    ),
    "recommended_views": {
        "3/4": "Primary hero framing; maximizes directional rim separation and cast-shadow depth.",
        "side": "Best for dramatic silhouette-against-celestial-orb shots (sunrise, dusk, eclipse).",
        "front": "Best for symmetrical darshan / divine reveal moments under moonlit or temple-ochre skies.",
    },
    "recommended_sfx": {
        "brahma_muhurta_dawn": ["temple_bell_ghanta", "petal_wind_chime"],
        "suryodaya_golden_sunrise": ["shankha_conch_blow", "temple_bell_ghanta"],
        "madhyahna_temple_ochre": ["temple_bell_ghanta", "petal_wind_chime"],
        "godhuli_dusk_terracotta": ["shankha_conch_blow", "petal_wind_chime"],
        "raudra_eclipse_war": ["astra_charge_hum", "impact_thunder_thump", "chariot_hooves_rumble"],
        "sharad_purnima_moonlight": ["petal_wind_chime", "temple_bell_ghanta"],
    },
}
