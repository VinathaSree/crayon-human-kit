"""
svg_vfx_overlay_bridge.py — Kit v132.0.0 SVG VFX Overlay & Page Transition Bridge
================================================================================

Unified CPU-only, 100% deterministic bridge that turns SVG VFX generators across:
  - `anime_fx_engine.py` (all 32 registered anime/sakuga/crayon FX)
  - `packs/indic_mythology/` (`anime_fx_divine`, `anime_fx_divine_storms_and_barriers`,
    `vajra_sky_storm_fx`, `ganga_stream_fx`, `nagapasha_fx`)
  - `anime_living_ambience_fx.py` (yajna fire, diya lamps, dusk fireflies,
    distant birds, incense ribbon)
  - Restored legacy FX modules (`fire_fx_studio`, `anime_weather_water_physics`,
    `anime_nature_wind_physics`, `anime_grounded_shadows_flicker`)
  - `page_transitions.py` (all 11 animated page/scene transitions)

into warm-crayon codec-safe (`RGB in [10, 244]`, alpha intact) RGBA overlays and
in-place RGB compositors with:
  - `VfxSpatialContext` semantic anchor-role routing (torso, weapon tip, target torso,
    two-actor beams, ground plane, horizon)
  - Directional facing flips (`facing = -1` slashes/fires left)
  - Split-depth Z-order layering (`layer="back"` / `"front"` / `None`)
  - Aspect-ratio matched canonical viewBoxes & full-bleed `xMidYMid slice`
  - Thread-safe LRU frame cache for 2-core CPU VMs.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
import io
import math
import re
import threading
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Set, Tuple

import numpy as np
from PIL import Image

try:
    import parallel_vector_renderer as _pvr
except Exception:  # pragma: no cover
    _pvr = None  # type: ignore[assignment]

try:
    import resvg_py as _resvg_py  # type: ignore[import-not-found]
except Exception:
    _resvg_py = None

try:
    import cairosvg as _cairosvg
except Exception:  # pragma: no cover
    _cairosvg = None  # type: ignore[assignment]

import anime_fx_engine as _anime_fx_engine
import anime_living_ambience_fx as _ambience_fx
import page_transitions as _page_transitions

# Restored legacy FX modules (Kit v131.0.0)
import fire_fx_studio as _fire_fx
import anime_weather_water_physics as _weather_fx
import anime_nature_wind_physics as _wind_fx
import anime_grounded_shadows_flicker as _flicker_fx

# Indic mythology packs FX modules
from packs.indic_mythology import anime_fx_divine as _divine_fx
from packs.indic_mythology import anime_fx_divine_storms_and_barriers as _storm_barrier_fx
from packs.indic_mythology import vajra_sky_storm_fx as _vajra_fx
from packs.indic_mythology import ganga_stream_fx as _ganga_fx
from packs.indic_mythology import nagapasha_fx as _nagapasha_fx


KIT_VERSION = "132.0.0"

# Warm-crayon codec-safe RGB clamp bounds (no pure 0 black or 255 white)
RGB_MIN_SAFE: int = 10
RGB_MAX_SAFE: int = 244

# Phase quantization steps (24fps grid) for deterministic LRU caching
_PHASE_QUANT_STEPS: float = 24.0
_LRU_MAX_ENTRIES: int = 256


@dataclass
class VfxSpatialContext:
    """Normalized [0..1] spatial anchors, facing, and plane heights for VFX routing."""

    actor1_torso_xy: Tuple[float, float] = (0.5, 0.52)
    actor1_palm_xy: Tuple[float, float] = (0.5, 0.50)
    actor1_tip_xy: Tuple[float, float] = (0.55, 0.48)
    actor1_foot_xy: Tuple[float, float] = (0.5, 0.84)
    actor1_facing: int = 1
    actor1_view: str = "3/4"
    actor2_torso_xy: Optional[Tuple[float, float]] = None
    actor2_palm_xy: Optional[Tuple[float, float]] = None
    actor2_tip_xy: Optional[Tuple[float, float]] = None
    actor2_foot_xy: Optional[Tuple[float, float]] = None
    actor2_facing: int = -1
    ground_y_norm: float = 0.84
    horizon_y_norm: float = 0.45
    impact_xy: Optional[Tuple[float, float]] = None
    # Kit v144.0.0: Full anatomy & weapon trajectory fields (100% backward compatible)
    actor1_crown_xy: Optional[Tuple[float, float]] = None
    actor1_head_xy: Optional[Tuple[float, float]] = None
    actor1_third_eye_xy: Optional[Tuple[float, float]] = None
    actor1_weapon_angle_deg: Optional[float] = None
    actor1_tip_vel_xy: Optional[Tuple[float, float]] = None
    actor2_crown_xy: Optional[Tuple[float, float]] = None
    actor2_head_xy: Optional[Tuple[float, float]] = None
    actor2_third_eye_xy: Optional[Tuple[float, float]] = None
    actor2_weapon_angle_deg: Optional[float] = None
    actor2_tip_vel_xy: Optional[Tuple[float, float]] = None


@dataclass
class _ResolvedSpatial:
    ax: float
    ay: float
    x0: float
    y0: float
    x1: float
    y1: float
    ground_y_norm: float
    horizon_y_norm: float
    facing: int
    view: Optional[str]
    layer: Optional[str]
    has_spatial_ctx: bool
    has_actor2_palm: bool
    face_xy: Tuple[float, float]
    slash_angle_deg: Optional[float] = None
    has_explicit_anchor: bool = False


# The 10 native episode_studio.py PIL VFX tokens + fire_sparks alias
NATIVE_PIL_VFX_TOKENS: FrozenSet[str] = frozenset({
    "speedlines",
    "yutapon_debris",
    "divine_aura",
    "arrow_volley",
    "clash_sparks",
    "water_cascade",
    "water_cascade_sky",
    "impact_frame",
    "impact_flash",
    "arrow_release",
    "fire_sparks",
})

# Depth layering maps: "bg" (far sky/horizon), "mid_bg" (behind hero), "fg" (front of hero)
_BG_TOKENS: FrozenSet[str] = frozenset({
    "sanctum_god_rays",
    "celestial_portal",
    "sudarshana_vortex_portal",
    "sky_split_beam",
    "brahmastra_sky_split",
    "cosmic_vishwaroopa_rings",
    "divine_light_rays",
    "divine_lotus_darshan_rays",
    "distant_birds",
    "temple_horizon_birds",
    "water_reflection",
    "water_caustics",
    "valley_mist",
    "water_cascade_sky",
    "mood_flash_cut",
    "monsoon_storm",
    "monsoon_vajra_storm",
    "vajra_sky_storm",
    "sky_lightning_deluge",
})

_MID_BG_TOKENS: FrozenSet[str] = frozenset({
    "divine_aura",
    "divine_mandala_seal",
    "domain_mandala_expansion",
    "domain_aura_pressure_waves",
    "aura_flame_ribbons",
    "celestial_boon_rings",
    "divine_teleport_beam",
    "dash_afterimage",
    "crayon_hand_boil_aura",
    "asura_maya_mist",
    "grounded_contact_shadow",
    "temple_banners",
    "wind_grass",
    "nature_wind",
    "yajna_fire",
    "yajna_sacred_hearth",
    "diya_lamps",
    "aarti_diya_sanctum",
    "incense_ribbon",
    "ashram_incense_dawn",
    "sacred_fire",
    "yajna_havan_flame",
    "lamp_diya_flame",
    "torch_mashal_flame",
    "nagapasha_mantra_seal",
    "nagapasha_venom_mist",
    "speed_lines_radial",
    "speedlines",
    "focus_burst",
    "kaneda_light_trails",
    "cosmic_pralaya_inferno",
})

# Split-depth VFX tokens that wrap around the hero (back volume + front rim/accent)
_SPLIT_DEPTH_TOKENS: FrozenSet[str] = frozenset({
    "kavacha_barrier",
    "kavacha_lotus_barrier",
    "nagapasha_bind",
    "nagapasha_restraint_runes",
    "domain_mandala_expansion",
    "sacred_fire",
    "yajna_fire",
    "yajna_havan_flame",
    "yajna_sacred_hearth",
    "fire_wall",
    "agni_wildfire_blaze",
    "agni_fire",
    "yutapon_debris_cubes",
    "ground_shockwave_debris",
    "asura_maya_mist",
    "celestial_boon_rings",
})

# Full-bleed FX that must fill the viewport with preserveAspectRatio="xMidYMid slice"
_FULL_BLEED_TOKENS: FrozenSet[str] = _BG_TOKENS | frozenset({
    "speed_lines_radial",
    "sakuga_polarity_impact_frame",
    "monsoon_storm",
})

# Semantic anchor-role routing tables
_ROLE_BODY_TORSO: FrozenSet[str] = frozenset({
    "kavacha_barrier",
    "kavacha_lotus_barrier",
    "divine_mandala_seal",
    "domain_mandala_expansion",
    "aura_flame_ribbons",
    "celestial_boon_rings",
    "crayon_hand_boil_aura",
    "divine_teleport_beam",
    "fire_flicker_rim",
    "sky_split_beam",
    "brahmastra_sky_split",
    "asura_maya_mist",
    "divine_light_rays",
    "divine_lotus_darshan_rays",
    "domain_aura_pressure_waves",
    "celestial_portal",
    "sudarshana_vortex_portal",
    "cosmic_vishwaroopa_rings",
    "crayon_chalk_dust_puff",
    "crayon_emote_pop",
    "crayon_scribble_cloud",
    "focus_burst",
    "speed_lines_radial",
    "dash_afterimage",
})

_ROLE_THIRD_EYE: FrozenSet[str] = frozenset({
    "shiva_third_eye_fire",
})

_ROLE_CROWN: FrozenSet[str] = frozenset({
    "ganga_jet",
    "ganga_stream",
})

_ROLE_WEAPON_TIP: FrozenSet[str] = frozenset({
    "ukiyoe_brushwork_slash",
    "agni_brush_slash",
    "ganga_jade_ribbon",
    "indra_vajra_brush_arc",
    "weapon_elemental_aura",
    "elemental_smear_arc",
    "weapon_summon_effect",
})

_WEAPON_SLASH_TOKENS: FrozenSet[str] = frozenset({
    "agni_brush_slash",
    "ukiyoe_brushwork_slash",
    "elemental_smear_arc",
    "ganga_jade_ribbon",
    "indra_vajra_brush_arc",
})

_ROLE_TARGET_TORSO: FrozenSet[str] = frozenset({
    "nagapasha_bind",
    "nagapasha_venom_mist",
    "nagapasha_mantra_seal",
    "nagapasha_restraint_runes",
})

_ROLE_TWO_ACTOR_BEAM: FrozenSet[str] = frozenset({
    "astra_beam_clash",
    "kaneda_light_trails",
    "weapon_clash_sparks",
})

_ROLE_GROUND: FrozenSet[str] = frozenset({
    "yajna_fire",
    "yajna_sacred_hearth",
    "sacred_fire",
    "yajna_havan_flame",
    "lamp_diya_flame",
    "torch_mashal_flame",
    "diya_lamps",
    "aarti_diya_sanctum",
    "incense_ribbon",
    "ashram_incense_dawn",
    "fire_wall",
    "agni_wildfire_blaze",
    "agni_fire",
    "grounded_contact_shadow",
    "yutapon_debris_cubes",
    "ground_shockwave_debris",
    "vajra_sky_storm",
    "sky_lightning_deluge",
    "cosmic_pralaya_inferno",
})

_ROLE_HORIZON: FrozenSet[str] = frozenset({
    "water_reflection",
    "water_caustics",
    "valley_mist",
    "distant_birds",
    "temple_horizon_birds",
})

# Localized foreground VFX tokens that must keep hero face/forehead clear when spatial_ctx is active
_LOCALIZED_FG_FACE_SAFE_TOKENS: FrozenSet[str] = frozenset({
    "weapon_summon_effect",
    "crayon_chalk_dust_puff",
    "indra_vajra_brush_arc",
    "ganga_stream",
    "ganga_jet",
    "elemental_smear_arc",
    "ukiyoe_brushwork_slash",
    "fire_flicker_rim",
    "shiva_third_eye_fire",
})

# Tokens wrapped with an SVG horizontal mirror around their own cx when facing < 0
_SVG_MIRROR_ON_LEFT_TOKENS: FrozenSet[str] = frozenset({
    "ukiyoe_brushwork_slash",
    "weapon_elemental_aura",
})

# Thread-safe LRU cache for rendered RGBA overlays
_LRU_LOCK = threading.Lock()
_LRU_CACHE: "OrderedDict[Tuple[Any, ...], np.ndarray]" = OrderedDict()
_CACHE_STATS: Dict[str, int] = {"hits": 0, "misses": 0, "evictions": 0}


def get_vfx_cache_stats() -> Dict[str, int]:
    """Return a snapshot of the SVG VFX bridge LRU cache statistics."""
    with _LRU_LOCK:
        return {
            "hits": _CACHE_STATS["hits"],
            "misses": _CACHE_STATS["misses"],
            "evictions": _CACHE_STATS["evictions"],
            "size": len(_LRU_CACHE),
            "maxsize": _LRU_MAX_ENTRIES,
        }


def clear_vfx_cache() -> None:
    """Clear the SVG VFX bridge LRU cache and reset counters."""
    with _LRU_LOCK:
        _LRU_CACHE.clear()
        _CACHE_STATS["hits"] = 0
        _CACHE_STATS["misses"] = 0
        _CACHE_STATS["evictions"] = 0


def _portrait_margin_clamped_radius(
    base_radius: float,
    vw: int,
    vh: int,
    ax: float,
    *,
    margin_ratio: float = 0.88,
    min_radius_frac: float = 0.12,
) -> float:
    """In 9:16 portrait (vh > vw), clamp localized off-center FX radius to available horizontal margin."""
    if vh <= vw:
        return base_radius
    cx = float(ax) * vw
    avail_margin = min(cx, vw - cx)
    max_r = max(vw * min_radius_frac, avail_margin * margin_ratio)
    return min(base_radius, max_r)


def _canonical_viewbox(width: int, height: int) -> Tuple[int, int]:
    """Return aspect-matched canonical SVG design viewBox (zero letterbox bars)."""
    w = max(1, int(width))
    h = max(1, int(height))
    if w >= h:
        vh = 720
        vw = max(320, int(round(720.0 * w / float(h))))
        return (vw, vh)
    vw = 1080
    vh = max(320, int(round(1080.0 * h / float(w))))
    return (vw, vh)


def _wrap_svg_document(
    svg_fragment: str,
    view_w: int,
    view_h: int,
    *,
    full_bleed: bool = False,
) -> str:
    """Wrap a bare SVG fragment (<g>, <path>, etc.) in a valid root <svg> document."""
    text = (svg_fragment or "").strip()
    par_attr = ' preserveAspectRatio="xMidYMid slice"' if full_bleed else ""
    if not text:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{view_w}" height="{view_h}" viewBox="0 0 {view_w} {view_h}"{par_attr}></svg>'
        )
    if re.match(r"^(<\?xml[^>]*>\s*)?<svg\b", text, flags=re.IGNORECASE):
        m_open = re.search(r"<svg\b[^>]*>", text, flags=re.IGNORECASE)
        if m_open is not None:
            open_tag = m_open.group(0)
            if not re.search(r'\bxmlns\s*=', open_tag, flags=re.IGNORECASE):
                open_tag = open_tag[:-1] + ' xmlns="http://www.w3.org/2000/svg">'
            if not re.search(r'\bviewBox\s*=', open_tag, flags=re.IGNORECASE):
                mw = re.search(r'\bwidth\s*=\s*["\']([0-9.]+)', open_tag, flags=re.IGNORECASE)
                mh = re.search(r'\bheight\s*=\s*["\']([0-9.]+)', open_tag, flags=re.IGNORECASE)
                vb_w = mw.group(1) if mw else str(view_w)
                vb_h = mh.group(1) if mh else str(view_h)
                open_tag = open_tag[:-1] + f' viewBox="0 0 {vb_w} {vb_h}">'
            if re.search(r'\bwidth\s*=', open_tag, flags=re.IGNORECASE):
                open_tag = re.sub(r'\bwidth\s*=\s*["\'][^"\']*["\']', f'width="{view_w}"', open_tag, count=1, flags=re.IGNORECASE)
            else:
                open_tag = open_tag[:-1] + f' width="{view_w}">'
            if re.search(r'\bheight\s*=', open_tag, flags=re.IGNORECASE):
                open_tag = re.sub(r'\bheight\s*=\s*["\'][^"\']*["\']', f'height="{view_h}"', open_tag, count=1, flags=re.IGNORECASE)
            else:
                open_tag = open_tag[:-1] + f' height="{view_h}">'
            if full_bleed and not re.search(r'\bpreserveAspectRatio\s*=', open_tag, flags=re.IGNORECASE):
                open_tag = open_tag[:-1] + ' preserveAspectRatio="xMidYMid slice">'
            text = text[:m_open.start()] + open_tag + text[m_open.end():]
        return text
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{view_w}" height="{view_h}" viewBox="0 0 {view_w} {view_h}"{par_attr}>'
        f"{text}"
        f"</svg>"
    )


def _clamp_rgb_codec_safe(rgba: np.ndarray) -> np.ndarray:
    """Clamp RGB channels to [10, 244] in-place while leaving alpha channel untouched."""
    np.clip(rgba[:, :, :3], RGB_MIN_SAFE, RGB_MAX_SAFE, out=rgba[:, :, :3])
    return rgba


def _apply_front_face_safe_mask(
    rgba: np.ndarray,
    face_xy_norm: Tuple[float, float],
    *,
    edge_alpha_scale: float = 0.44,
) -> np.ndarray:
    """Keep hero face/torso center clear while leaving a subtle front peripheral rim."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    fx = float(face_xy_norm[0]) * w
    fy = max(0.0, float(face_xy_norm[1]) - 0.08) * h
    min_dim = float(min(w, h))
    rx = max(1.0, min_dim * 0.16)
    ry = max(1.0, max(min_dim * 0.22, h * 0.14))
    yy, xx = np.ogrid[:h, :w]
    dist = np.sqrt(((xx - fx) / rx) ** 2 + ((yy - fy) / ry) ** 2)
    t = np.clip((dist - 0.70) / 0.60, 0.0, 1.0)
    smooth = t * t * (3.0 - 2.0 * t)
    mask = (smooth * float(edge_alpha_scale)).astype(np.float32)
    out = rgba.copy()
    out[:, :, 3] = np.clip(
        np.round(out[:, :, 3].astype(np.float32) * mask), 0, 255
    ).astype(np.uint8)
    return out


def _resize_rgba_premultiplied(rgba: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    """Resize RGBA cleanly using float32 premultiplied alpha (avoiding Pillow 11 double-unpremul)."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    if w == target_w and h == target_h:
        return rgba
    if h == 0 or w == 0 or target_w <= 0 or target_h <= 0:
        return np.zeros((max(0, target_h), max(0, target_w), 4), dtype=np.uint8)
    try:
        import cv2 as _cv2_res
        rgb_f = rgba[:, :, :3].astype(np.float32)
        a_f = rgba[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        pm = np.concatenate([rgb_f * a_f, a_f], axis=-1)
        resized_pm = _cv2_res.resize(pm, (target_w, target_h), interpolation=_cv2_res.INTER_LINEAR)
        ra = resized_pm[:, :, 3:4]
        valid = ra > 1e-6
        unpremul = np.zeros_like(resized_pm[:, :, :3])
        np.divide(resized_pm[:, :, :3], ra, out=unpremul, where=valid)
        out_rgb = np.clip(np.rint(unpremul), 0.0, 255.0).astype(np.uint8)
        out_a = np.clip(np.rint(ra * 255.0), 0.0, 255.0).astype(np.uint8)
        return np.concatenate([out_rgb, out_a], axis=-1)
    except Exception:
        # Pillow >= 10 handles premultiplied alpha natively on RGBA BILINEAR resize
        return np.asarray(
            Image.fromarray(rgba, mode="RGBA").resize((target_w, target_h), Image.Resampling.BILINEAR),
            dtype=np.uint8,
        )


def _extract_wind_scalar(kw: Dict[str, Any]) -> Optional[float]:
    """Normalize optional `wind` kwarg (float, int, or WindFieldSpec) into a signed scalar."""
    if "wind" not in kw or kw["wind"] is None:
        return None
    val = kw["wind"]
    if isinstance(val, _wind_fx.WindFieldSpec):
        return float(val.base_speed) * float(val.directional_bias)
    return float(val)


def _coerce_wind_spec(kw: Dict[str, Any], facing: int = 1) -> Optional[_wind_fx.WindFieldSpec]:
    """Convert optional `wind` kwarg into a WindFieldSpec for anime_nature_wind_physics."""
    if "wind" not in kw or kw["wind"] is None:
        if facing < 0:
            return _wind_fx.WindFieldSpec(wind_angle_deg=-18.0, directional_bias=-1.0)
        return None
    raw = kw["wind"]
    if isinstance(raw, _wind_fx.WindFieldSpec):
        return raw
    wv = float(raw)
    mag = abs(wv)
    bias = -1.0 if wv < 0.0 else (1.0 if facing >= 0 else -1.0)
    if mag <= 1e-6:
        return _wind_fx.WindFieldSpec(
            base_speed=0.0,
            gust_strength=0.0,
            turbulence=0.0,
            wind_angle_deg=0.0,
            directional_bias=bias,
        )
    return _wind_fx.WindFieldSpec(
        base_speed=min(2.0, mag * 0.45),
        gust_strength=min(2.0, mag * 0.35),
        turbulence=min(1.5, mag * 0.22),
        wind_angle_deg=max(-80.0, min(80.0, 18.0 * mag * bias)),
        directional_bias=bias,
    )


def _rasterize_svg_rgba(svg_doc: str, width: int, height: int) -> np.ndarray:
    """
    Rasterize an SVG document into an HxWx4 uint8 RGBA array with RGB clamped to [10, 244].

    Uses `parallel_vector_renderer.rasterize_svg_rgba_fast` first; if sparse VFX or small
    preview resolutions trip its puppet `nz > 4000` assertion, falls back cleanly to
    `resvg_py` or `cairosvg` while preserving soft alpha gradients.
    """
    w, h = int(width), int(height)
    arr: Optional[np.ndarray] = None

    if _pvr is not None:
        try:
            arr = _pvr.rasterize_svg_rgba_fast(
                svg_doc,
                w,
                h,
                prebake_rim=False,
                use_cache=False,
            )
        except Exception:
            arr = None

    if arr is None and _resvg_py is not None:
        try:
            clean_svg = re.sub(r"<filter\b[^>]*>.*?</filter>", "", svg_doc, flags=re.S)
            clean_svg = re.sub(r'\bfilter\s*=\s*["\'][^"\']*["\']', "", clean_svg)
            png_bytes = _resvg_py.svg_to_bytes(
                svg_string=clean_svg,
                width=w,
                height=h,
                skip_system_fonts=("<text" not in clean_svg),
            )
            im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
            arr = np.asarray(im, dtype=np.uint8).copy()
            if arr.shape[:2] != (h, w):
                arr = _resize_rgba_premultiplied(arr, w, h)
        except Exception:
            arr = None

    if arr is None:
        if _cairosvg is None:  # pragma: no cover
            raise RuntimeError("No SVG rasterizer available (parallel_vector_renderer, resvg_py, cairosvg).")
        png_bytes = _cairosvg.svg2png(
            bytestring=svg_doc.encode("utf-8"),
            output_width=w,
            output_height=h,
        )
        im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
        arr = np.asarray(im, dtype=np.uint8).copy()
        if arr.shape[:2] != (h, w):
            arr = _resize_rgba_premultiplied(arr, w, h)

    if arr.shape != (h, w, 4):
        arr = _resize_rgba_premultiplied(arr, w, h)

    return _clamp_rgb_codec_safe(arr)


def _quantize_phase(phase: float) -> float:
    """Quantize phase onto a deterministic 24-step grid for LRU cache reuse."""
    p = max(0.0, min(1.0, float(phase)))
    return round(p * _PHASE_QUANT_STEPS) / _PHASE_QUANT_STEPS


def _freeze_value(val: Any) -> Any:
    """Convert arbitrary kwargs values into hashable deterministic cache keys."""
    if isinstance(val, (str, int, bool, type(None))):
        return val
    if isinstance(val, float):
        return round(val, 4)
    if isinstance(val, (list, tuple)):
        return tuple(_freeze_value(v) for v in val)
    if isinstance(val, dict):
        return tuple(sorted((str(k), _freeze_value(v)) for k, v in val.items()))
    return repr(val)


def _is_coord_pair(val: Any) -> bool:
    return (
        isinstance(val, (tuple, list))
        and len(val) == 2
        and isinstance(val[0], (int, float))
        and not isinstance(val[0], bool)
        and isinstance(val[1], (int, float))
        and not isinstance(val[1], bool)
    )


def _clamp_norm(val: float, lo: float = 0.04, hi: float = 0.96) -> float:
    if not math.isfinite(val):
        return 0.5
    return max(lo, min(hi, float(val)))


def _resolve_semantic_socket(
    spec: Any,
    spatial_ctx: Optional[VfxSpatialContext],
    fallback_xy: Tuple[float, float],
) -> Tuple[float, float]:
    """Resolve a semantic socket name (e.g. 'actor1.third_eye', 'clash_midpoint') or (x, y) pair."""
    if _is_coord_pair(spec):
        return (_clamp_norm(float(spec[0])), _clamp_norm(float(spec[1])))
    if not isinstance(spec, str) or spatial_ctx is None:
        return (float(fallback_xy[0]), float(fallback_xy[1]))

    key = spec.strip().lower().replace("-", "_")
    a1_torso = spatial_ctx.actor1_torso_xy
    a2_torso = spatial_ctx.actor2_torso_xy

    if key in ("actor1.torso", "actor1_torso", "actor1.body"):
        pt = a1_torso
    elif key in ("actor1.palm", "actor1_palm", "actor1.hand"):
        pt = spatial_ctx.actor1_palm_xy
    elif key in ("actor1.weapon_tip", "actor1.tip", "actor1_tip", "weapon_tip"):
        pt = spatial_ctx.actor1_tip_xy
    elif key in ("actor1.foot", "actor1_foot", "actor1.feet"):
        pt = spatial_ctx.actor1_foot_xy
    elif key in ("actor1.ground", "ground"):
        pt = (spatial_ctx.actor1_foot_xy[0], spatial_ctx.ground_y_norm)
    elif key in ("actor1.crown", "actor1_crown", "crown"):
        pt = (
            spatial_ctx.actor1_crown_xy
            if spatial_ctx.actor1_crown_xy is not None
            else (
                spatial_ctx.actor1_head_xy
                if spatial_ctx.actor1_head_xy is not None
                else (a1_torso[0], max(0.04, float(a1_torso[1]) - 0.18))
            )
        )
    elif key in ("actor1.head", "actor1_head", "head"):
        pt = (
            spatial_ctx.actor1_head_xy
            if spatial_ctx.actor1_head_xy is not None
            else (
                spatial_ctx.actor1_crown_xy
                if spatial_ctx.actor1_crown_xy is not None
                else (a1_torso[0], max(0.04, float(a1_torso[1]) - 0.14))
            )
        )
    elif key in ("actor1.third_eye", "actor1_third_eye", "third_eye", "actor1.forehead"):
        pt = (
            spatial_ctx.actor1_third_eye_xy
            if spatial_ctx.actor1_third_eye_xy is not None
            else (
                spatial_ctx.actor1_head_xy
                if spatial_ctx.actor1_head_xy is not None
                else (a1_torso[0], max(0.04, float(a1_torso[1]) - 0.14))
            )
        )
    elif key in ("actor2.torso", "actor2_torso", "actor2.body"):
        pt = a2_torso if a2_torso is not None else a1_torso
    elif key in ("actor2.palm", "actor2_palm", "actor2.hand"):
        pt = (
            spatial_ctx.actor2_palm_xy
            if spatial_ctx.actor2_palm_xy is not None
            else (a2_torso if a2_torso is not None else spatial_ctx.actor1_palm_xy)
        )
    elif key in ("actor2.weapon_tip", "actor2.tip", "actor2_tip"):
        pt = (
            spatial_ctx.actor2_tip_xy
            if spatial_ctx.actor2_tip_xy is not None
            else (
                spatial_ctx.actor2_palm_xy
                if spatial_ctx.actor2_palm_xy is not None
                else (a2_torso if a2_torso is not None else spatial_ctx.actor1_tip_xy)
            )
        )
    elif key in ("actor2.foot", "actor2_foot", "actor2.feet"):
        pt = (
            spatial_ctx.actor2_foot_xy
            if spatial_ctx.actor2_foot_xy is not None
            else ((a2_torso[0], spatial_ctx.ground_y_norm) if a2_torso is not None else spatial_ctx.actor1_foot_xy)
        )
    elif key in ("actor2.crown", "actor2_crown"):
        pt = (
            spatial_ctx.actor2_crown_xy
            if spatial_ctx.actor2_crown_xy is not None
            else (
                spatial_ctx.actor2_head_xy
                if spatial_ctx.actor2_head_xy is not None
                else ((a2_torso[0], max(0.04, float(a2_torso[1]) - 0.18)) if a2_torso is not None else fallback_xy)
            )
        )
    elif key in ("actor2.head", "actor2_head"):
        pt = (
            spatial_ctx.actor2_head_xy
            if spatial_ctx.actor2_head_xy is not None
            else (
                spatial_ctx.actor2_crown_xy
                if spatial_ctx.actor2_crown_xy is not None
                else ((a2_torso[0], max(0.04, float(a2_torso[1]) - 0.14)) if a2_torso is not None else fallback_xy)
            )
        )
    elif key in ("actor2.third_eye", "actor2_third_eye", "actor2.forehead"):
        pt = (
            spatial_ctx.actor2_third_eye_xy
            if spatial_ctx.actor2_third_eye_xy is not None
            else (
                spatial_ctx.actor2_head_xy
                if spatial_ctx.actor2_head_xy is not None
                else ((a2_torso[0], max(0.04, float(a2_torso[1]) - 0.14)) if a2_torso is not None else fallback_xy)
            )
        )
    elif key in ("clash_midpoint", "midpoint", "clash"):
        p1 = spatial_ctx.actor1_tip_xy if spatial_ctx.actor1_tip_xy is not None else spatial_ctx.actor1_palm_xy
        p2 = (
            spatial_ctx.actor2_tip_xy
            if spatial_ctx.actor2_tip_xy is not None
            else (spatial_ctx.actor2_palm_xy if spatial_ctx.actor2_palm_xy is not None else a2_torso)
        )
        if p2 is not None:
            pt = ((float(p1[0]) + float(p2[0])) * 0.5, (float(p1[1]) + float(p2[1])) * 0.5)
        elif spatial_ctx.impact_xy is not None:
            pt = spatial_ctx.impact_xy
        else:
            pt = p1
    elif key in ("impact", "impact_xy"):
        pt = spatial_ctx.impact_xy if spatial_ctx.impact_xy is not None else fallback_xy
    elif key == "horizon":
        pt = (0.5, spatial_ctx.horizon_y_norm)
    else:
        pt = fallback_xy

    return (float(pt[0]), float(pt[1]))


def _resolve_slash_trajectory(
    ax: float,
    ay: float,
    spatial_ctx: Optional[VfxSpatialContext],
    *,
    use_actor2: bool = False,
) -> Optional[Tuple[float, float, float, float, float]]:
    """Compute weapon slash endpoints (x0, y0, x1, y1) and angle_deg from tip velocity, blade angle, or palm->tip."""
    if spatial_ctx is None:
        return None

    tip_vel = spatial_ctx.actor2_tip_vel_xy if use_actor2 else spatial_ctx.actor1_tip_vel_xy
    weapon_ang = spatial_ctx.actor2_weapon_angle_deg if use_actor2 else spatial_ctx.actor1_weapon_angle_deg
    palm_xy = spatial_ctx.actor2_palm_xy if use_actor2 else spatial_ctx.actor1_palm_xy
    tip_xy = spatial_ctx.actor2_tip_xy if use_actor2 else spatial_ctx.actor1_tip_xy

    ux: Optional[float] = None
    uy: Optional[float] = None
    span_len = 0.30
    angle_deg: Optional[float] = None

    # Priority 1: Non-zero tip swing velocity vector
    if tip_vel is not None:
        vx, vy = float(tip_vel[0]), float(tip_vel[1])
        if math.isfinite(vx) and math.isfinite(vy):
            speed = math.hypot(vx, vy)
            if speed > 1e-4:
                ux, uy = vx / speed, vy / speed
                angle_deg = math.degrees(math.atan2(uy, ux))
                span_len = max(0.24, min(0.42, 0.24 + speed * 0.8))

    # Priority 2: Explicit weapon blade angle (palm -> tip orientation)
    if ux is None and weapon_ang is not None and math.isfinite(float(weapon_ang)):
        angle_deg = float(weapon_ang)
        rad = math.radians(angle_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        span_len = 0.30

    # Priority 3: Real palm_xy -> tip_xy vector (skip untouched default pair)
    if ux is None and palm_xy is not None and tip_xy is not None:
        px, py = float(palm_xy[0]), float(palm_xy[1])
        tx, ty = float(tip_xy[0]), float(tip_xy[1])
        is_untouched_default = (
            not use_actor2
            and abs(px - 0.5) < 1e-6
            and abs(py - 0.50) < 1e-6
            and abs(tx - 0.55) < 1e-6
            and abs(ty - 0.48) < 1e-6
        )
        if not is_untouched_default and math.isfinite(px) and math.isfinite(py) and math.isfinite(tx) and math.isfinite(ty):
            dx, dy = tx - px, ty - py
            dist = math.hypot(dx, dy)
            palm_is_default = (not use_actor2) and abs(px - 0.5) < 1e-6 and abs(py - 0.50) < 1e-6
            if dist > 1e-3 and (not palm_is_default or dist <= 0.25):
                ux, uy = dx / dist, dy / dist
                angle_deg = math.degrees(math.atan2(uy, ux))
                span_len = max(0.24, min(0.38, 0.22 + dist * 0.8))

    if ux is None or uy is None or angle_deg is None:
        return None

    x0 = _clamp_norm(ax - ux * span_len * 0.52, 0.04, 0.96)
    y0 = _clamp_norm(ay - uy * span_len * 0.52, 0.04, 0.96)
    x1 = _clamp_norm(ax + ux * span_len * 0.48, 0.04, 0.96)
    y1 = _clamp_norm(ay + uy * span_len * 0.48, 0.04, 0.96)
    return (x0, y0, x1, y1, angle_deg)


def _resolve_spatial_context(
    norm_token: str,
    impact_xy: Tuple[float, float],
    spatial_ctx: Optional[VfxSpatialContext],
    facing: Optional[int],
    view: Optional[str],
    layer: Optional[str],
    kwargs: Dict[str, Any],
    origin_override: Optional[Any] = None,
) -> _ResolvedSpatial:
    """Resolve semantic anchor (ax, ay), beam endpoints (x0, y0, x1, y1), facing, view & layer."""
    ix = float(impact_xy[0])
    iy = float(impact_xy[1])
    has_ctx = spatial_ctx is not None

    if facing is not None:
        raw_facing = int(facing)
    elif spatial_ctx is not None:
        raw_facing = int(spatial_ctx.actor1_facing)
    else:
        raw_facing = int(kwargs.get("facing", 1))
    eff_facing = -1 if raw_facing < 0 else 1

    if view is not None:
        eff_view: Optional[str] = str(view)
    elif spatial_ctx is not None:
        eff_view = str(spatial_ctx.actor1_view)
    elif kwargs.get("view") is not None:
        eff_view = str(kwargs["view"])
    else:
        eff_view = None

    raw_layer = (layer or "").strip().lower()
    eff_layer: Optional[str] = raw_layer if raw_layer in ("back", "front") else None

    ground_y_norm = float(spatial_ctx.ground_y_norm) if spatial_ctx is not None else 0.84
    horizon_y_norm = float(spatial_ctx.horizon_y_norm) if spatial_ctx is not None else 0.45
    if spatial_ctx is not None:
        if norm_token in _ROLE_TARGET_TORSO and spatial_ctx.actor2_torso_xy is not None:
            face_xy = (
                float(spatial_ctx.actor2_torso_xy[0]),
                float(spatial_ctx.actor2_torso_xy[1]),
            )
        else:
            face_xy = (
                float(spatial_ctx.actor1_torso_xy[0]),
                float(spatial_ctx.actor1_torso_xy[1]),
            )
    else:
        face_xy = (ix, iy)
    if kwargs.get("face_xy_norm") is not None:
        fxy = kwargs["face_xy_norm"]
        face_xy = (float(fxy[0]), float(fxy[1]))

    has_actor2_palm = False
    has_explicit_anchor = False
    override_is_actor2 = False
    slash_angle_deg: Optional[float] = None
    x0: Optional[float] = None
    y0: Optional[float] = None
    x1: Optional[float] = None
    y1: Optional[float] = None

    if origin_override is not None:
        has_explicit_anchor = True
        if (
            isinstance(origin_override, (tuple, list))
            and len(origin_override) == 2
            and not _is_coord_pair(origin_override)
        ):
            p0 = _resolve_semantic_socket(origin_override[0], spatial_ctx, (ix, iy))
            p1 = _resolve_semantic_socket(origin_override[1], spatial_ctx, (ix, iy))
            x0, y0 = _clamp_norm(p0[0]), _clamp_norm(p0[1])
            x1, y1 = _clamp_norm(p1[0]), _clamp_norm(p1[1])
            ax, ay = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            has_actor2_palm = True
            if math.hypot(x1 - x0, y1 - y0) > 1e-4:
                slash_angle_deg = round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 2)
        else:
            p0 = _resolve_semantic_socket(origin_override, spatial_ctx, (ix, iy))
            ax, ay = _clamp_norm(p0[0]), _clamp_norm(p0[1])
            if isinstance(origin_override, str) and origin_override.strip().lower().startswith("actor2"):
                override_is_actor2 = True
                if facing is None and spatial_ctx is not None:
                    eff_facing = -1 if int(spatial_ctx.actor2_facing) < 0 else 1
    elif spatial_ctx is not None:
        if norm_token in _ROLE_THIRD_EYE:
            if spatial_ctx.actor1_third_eye_xy is not None:
                ax, ay = float(spatial_ctx.actor1_third_eye_xy[0]), float(spatial_ctx.actor1_third_eye_xy[1])
                has_explicit_anchor = True
            elif spatial_ctx.actor1_head_xy is not None:
                ax, ay = float(spatial_ctx.actor1_head_xy[0]), float(spatial_ctx.actor1_head_xy[1])
                has_explicit_anchor = True
            else:
                ax = float(spatial_ctx.actor1_torso_xy[0])
                ay = max(0.04, float(spatial_ctx.actor1_torso_xy[1]) - 0.14)
        elif norm_token in _ROLE_CROWN:
            if spatial_ctx.actor1_crown_xy is not None:
                ax, ay = float(spatial_ctx.actor1_crown_xy[0]), float(spatial_ctx.actor1_crown_xy[1])
                has_explicit_anchor = True
            elif spatial_ctx.actor1_head_xy is not None:
                ax, ay = float(spatial_ctx.actor1_head_xy[0]), float(spatial_ctx.actor1_head_xy[1])
                has_explicit_anchor = True
            else:
                ax, ay = float(spatial_ctx.actor1_torso_xy[0]), float(spatial_ctx.actor1_torso_xy[1])
        elif norm_token in _ROLE_BODY_TORSO:
            ax, ay = float(spatial_ctx.actor1_torso_xy[0]), float(spatial_ctx.actor1_torso_xy[1])
        elif norm_token in _ROLE_WEAPON_TIP:
            ax, ay = float(spatial_ctx.actor1_tip_xy[0]), float(spatial_ctx.actor1_tip_xy[1])
        elif norm_token in _ROLE_TARGET_TORSO:
            tgt = (
                spatial_ctx.actor2_torso_xy
                if spatial_ctx.actor2_torso_xy is not None
                else spatial_ctx.actor1_torso_xy
            )
            ax, ay = float(tgt[0]), float(tgt[1])
        elif norm_token in _ROLE_TWO_ACTOR_BEAM:
            p1 = spatial_ctx.actor1_tip_xy if spatial_ctx.actor1_tip_xy is not None else spatial_ctx.actor1_palm_xy
            x0, y0 = float(p1[0]), float(p1[1])
            if spatial_ctx.actor2_tip_xy is not None:
                p2 = spatial_ctx.actor2_tip_xy
                x1, y1 = float(p2[0]), float(p2[1])
                has_actor2_palm = True
            elif spatial_ctx.actor2_palm_xy is not None:
                p2 = spatial_ctx.actor2_palm_xy
                x1, y1 = float(p2[0]), float(p2[1])
                has_actor2_palm = True
            else:
                x1 = max(0.05, min(0.95, x0 + 0.38 * eff_facing))
                y1 = max(0.08, min(0.92, y0 - 0.08))
            ax, ay = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        elif norm_token in _ROLE_GROUND:
            ax = float(spatial_ctx.actor1_foot_xy[0])
            ay = ground_y_norm
        elif norm_token in _ROLE_HORIZON:
            ax = 0.5
            ay = horizon_y_norm
        elif spatial_ctx.impact_xy is not None:
            ax, ay = float(spatial_ctx.impact_xy[0]), float(spatial_ctx.impact_xy[1])
        else:
            ax, ay = ix, iy
    else:
        ax, ay = ix, iy

    if x0 is None or y0 is None or x1 is None or y1 is None:
        if norm_token in _WEAPON_SLASH_TOKENS:
            traj = _resolve_slash_trajectory(ax, ay, spatial_ctx, use_actor2=override_is_actor2) if has_ctx else None
            if traj is not None:
                x0, y0, x1, y1, raw_ang = traj
                slash_angle_deg = round(raw_ang, 2)
            elif has_ctx:
                span_x = 0.28
                span_y = 0.20
                x0 = max(0.04, min(0.96, ax - span_x * 0.65 * eff_facing))
                x1 = max(0.04, min(0.96, ax + span_x * 0.95 * eff_facing))
                if norm_token == "agni_brush_slash":
                    y0 = max(0.06, min(0.94, ay + span_y))
                    y1 = max(0.06, min(0.94, ay - span_y))
                else:
                    y0 = max(0.06, min(0.94, ay - span_y))
                    y1 = max(0.06, min(0.94, ay + span_y))
            else:
                if norm_token == "agni_brush_slash":
                    x0, y0, x1, y1 = (0.18, 0.72, 0.84, 0.26)
                elif norm_token == "ganga_jade_ribbon":
                    x0, y0, x1, y1 = (0.16, 0.30, 0.84, 0.72)
                elif norm_token == "indra_vajra_brush_arc":
                    x0, y0, x1, y1 = (0.18, 0.25, 0.82, 0.75)
                else:
                    x0, y0, x1, y1 = (0.20, 0.35, 0.80, 0.58)
                if eff_facing < 0:
                    x0, x1 = x1, x0
        elif norm_token == "kaneda_light_trails":
            x0, y0, x1, y1 = (0.14, 0.70, 0.86, 0.30)
            if eff_facing < 0:
                x0, x1 = x1, x0
        else:
            x0, y0, x1, y1 = (0.14, 0.54, 0.86, 0.46)
            if eff_facing < 0:
                x0, x1 = x1, x0

    return _ResolvedSpatial(
        ax=round(ax, 3),
        ay=round(ay, 3),
        x0=round(x0, 3),
        y0=round(y0, 3),
        x1=round(x1, 3),
        y1=round(y1, 3),
        ground_y_norm=round(ground_y_norm, 3),
        horizon_y_norm=round(horizon_y_norm, 3),
        facing=eff_facing,
        view=eff_view,
        layer=eff_layer,
        has_spatial_ctx=has_ctx,
        has_actor2_palm=has_actor2_palm,
        face_xy=(round(face_xy[0], 3), round(face_xy[1], 3)),
        slash_angle_deg=slash_angle_deg,
        has_explicit_anchor=has_explicit_anchor,
    )


def _build_nagapasha_bind_svg(
    vw: int,
    vh: int,
    phase: float,
    seed: int,
    spatial: _ResolvedSpatial,
    **kwargs: Any,
) -> str:
    """Compose a multi-coil Nagapasha serpent binding overlay with split-depth support."""
    cx = float(spatial.ax) * vw
    cy = float(spatial.ay) * vh
    rx = float(kwargs.get("rx", min(vw, vh) * 0.17))
    ry = float(kwargs.get("ry", min(vw, vh) * 0.24))
    eff_facing = spatial.facing
    layer = spatial.layer
    uid = f"npb_{seed}"

    parts: List[str] = []
    if layer in (None, "back"):
        parts.append(
            _nagapasha_fx.venom_mist_svg(cx, cy, radius=rx * 1.35, phase=phase, opacity=0.55, seed=seed)
        )
        parts.append(
            _nagapasha_fx.mantra_seal_svg(cx, cy, radius=rx * 1.15, rot_deg=phase * 120.0, opacity=0.82)
        )
        for ring_i in range(3):
            y_off = cy - ry * 0.45 + ring_i * (ry * 0.45)
            pts: List[Tuple[float, float]] = []
            for k in range(13):
                angle = -math.pi * 0.15 + (math.pi * 1.3) * (k / 12.0)
                px = cx + math.cos(angle) * rx
                py = y_off + math.sin(angle) * (ry * 0.16)
                pts.append((px, py))
            path_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            parts.append(
                _nagapasha_fx.braided_nagapasha_coil_svg(
                    path_d,
                    width=max(12.0, min(vw, vh) * 0.016),
                    opacity=0.96,
                    glow=True,
                    gold_braid=True,
                    pts=pts,
                    belly_plates=True,
                )
            )

    if layer in (None, "front"):
        parts.append(
            _nagapasha_fx.restraint_runes_svg(cx, cy, rx=rx, ry=ry, pulse=0.85, phase=phase)
        )
        parts.append(
            _nagapasha_fx.cobra_head_svg(
                cx + rx * 0.85 * eff_facing,
                cy - ry * 0.45,
                angle_deg=(-24.0 + 12.0 * math.sin(phase * math.tau)) * eff_facing,
                scale=1.1,
                facing=eff_facing,
                uid=uid,
            )
        )

    return f'<g id="{uid}_root">' + "".join(parts) + "</g>"


# Handler signature: (vw, vh, phase, seed, spatial, kwargs) -> svg_fragment
_SvgHandler = Callable[[int, int, float, int, _ResolvedSpatial, Dict[str, Any]], str]


def _make_anime_fx_handler(fx_name: str) -> _SvgHandler:
    def _handler(
        vw: int, vh: int, phase: float, seed: int, spatial: _ResolvedSpatial, kw: Dict[str, Any]
    ) -> str:
        call_kw = dict(kw)
        wind_val = _extract_wind_scalar(kw)
        call_kw.pop("wind", None)
        call_kw.pop("face_xy_norm", None)
        call_kw.setdefault("clip_border", False)
        call_kw.setdefault("cx", spatial.ax * vw)
        call_kw.setdefault("cy", spatial.ay * vh)
        call_kw.setdefault("focal_x", spatial.ax)
        call_kw.setdefault("focal_y", spatial.ay)
        call_kw.setdefault("ground_y", spatial.ground_y_norm * vh)
        call_kw.setdefault("facing", spatial.facing)
        if spatial.view is not None:
            call_kw.setdefault("view", spatial.view)
        if fx_name == "monsoon_rain_streaks":
            raw_wdeg = call_kw.pop("wind_deg", None)
            if "angle_deg" not in call_kw:
                if raw_wdeg is not None:
                    call_kw["angle_deg"] = -float(raw_wdeg)
                elif wind_val is not None:
                    call_kw["angle_deg"] = max(-55.0, min(55.0, -wind_val * 10.0 * spatial.facing))
                else:
                    call_kw["angle_deg"] = -16.0 * spatial.facing
        if fx_name in ("astra_beam_clash", "elemental_smear_arc"):
            bx0, by0 = spatial.x0 * vw, spatial.y0 * vh
            bx1, by1 = spatial.x1 * vw, spatial.y1 * vh
            if fx_name == "astra_beam_clash" and spatial.facing < 0 and not spatial.has_actor2_palm and bx0 < bx1:
                bx0, bx1 = bx1, bx0
                by0, by1 = by1, by0
            call_kw.setdefault("x0", bx0)
            call_kw.setdefault("y0", by0)
            call_kw.setdefault("x1", bx1)
            call_kw.setdefault("y1", by1)
        if fx_name == "kaneda_light_trails":
            call_kw.setdefault("start_xy", (spatial.x0 * vw, spatial.y0 * vh))
            call_kw.setdefault("end_xy", (spatial.x1 * vw, spatial.y1 * vh))
        if fx_name == "speed_lines_radial":
            call_kw.setdefault("caption_safe_y", 1.0)
        if fx_name == "weapon_summon_effect" and spatial.facing < 0:
            call_kw.setdefault("flip_x", True)
        if fx_name == "ukiyoe_brushwork_slash":
            if spatial.slash_angle_deg is not None:
                call_kw.setdefault("angle_deg", spatial.slash_angle_deg)
                if "facing" not in kw:
                    call_kw["facing"] = 1
            if spatial.has_spatial_ctx or vh > vw:
                base_slash_r = min(vw, vh) * 0.24
                call_kw.setdefault(
                    "radius",
                    _portrait_margin_clamped_radius(base_slash_r, vw, vh, spatial.ax),
                )

        try:
            svg_frag = _anime_fx_engine.render_anime_fx(fx_name, vw, vh, phase, **call_kw)
        except TypeError:
            svg_frag = _anime_fx_engine.render_anime_fx(fx_name, vw, vh, phase, clip_border=False)

        if fx_name == "domain_mandala_expansion" and vh > vw:
            bloom = 1.0 - (1.0 - max(0.0, min(1.0, float(phase)))) ** 3
            base_r = min(vw, vh) * (0.16 + 0.31 * bloom)
            clamped_r = _portrait_margin_clamped_radius(base_r, vw, vh, spatial.ax)
            if base_r > 1.0 and clamped_r < base_r * 0.99:
                sc_m = clamped_r / base_r
                cx_m = float(call_kw.get("cx", spatial.ax * vw))
                cy_m = float(call_kw.get("cy", spatial.ay * vh))
                svg_frag = (
                    f'<g transform="translate({cx_m:.2f} {cy_m:.2f}) '
                    f'scale({sc_m:.4f}) translate({-cx_m:.2f} {-cy_m:.2f})">{svg_frag}</g>'
                )

        if fx_name in ("falling_petals", "battle_embers") and wind_val is not None and abs(wind_val) > 1e-6:
            dx_w = max(-vw * 0.25, min(vw * 0.25, wind_val * 24.0 * spatial.facing))
            skew_w = max(-22.0, min(22.0, -wind_val * 4.5 * spatial.facing))
            cy_c = vh * 0.5
            svg_frag = (
                f'<g transform="translate({dx_w:.2f} {cy_c:.2f}) '
                f'skewX({skew_w:.2f}) translate(0 {-cy_c:.2f})">{svg_frag}</g>'
            )

        if (
            fx_name in _SVG_MIRROR_ON_LEFT_TOKENS
            and spatial.facing < 0
            and not (fx_name == "ukiyoe_brushwork_slash" and spatial.slash_angle_deg is not None)
            and "scale(-1" not in svg_frag
        ):
            cx_m = float(call_kw.get("cx", spatial.ax * vw))
            svg_frag = f'<g transform="translate({2.0 * cx_m:.2f} 0) scale(-1 1)">{svg_frag}</g>'
        return svg_frag

    return _handler


def _make_fire_style_handler(fire_style: str) -> _SvgHandler:
    def _handler(
        vw: int, vh: int, phase: float, seed: int, spatial: _ResolvedSpatial, kw: Dict[str, Any]
    ) -> str:
        cx = float(kw.get("cx", spatial.ax * vw))
        default_cy = spatial.ay * vh if spatial.has_spatial_ctx else max(spatial.ay * vh, vh * 0.68)
        cy = float(kw.get("cy", default_cy))
        scale = float(kw.get("scale", 1.35 if vh > vw else 1.15))
        intensity = float(kw.get("intensity", 1.0))
        wind_val = _extract_wind_scalar(kw)
        if "wind_deg" in kw:
            wind_deg = float(kw["wind_deg"])
        elif wind_val is not None:
            wind_deg = max(-45.0, min(45.0, wind_val * 10.0 * spatial.facing))
        else:
            wind_deg = 6.0 * spatial.facing
        view = str(kw.get("view", spatial.view or "side"))
        return _fire_fx.render_fire_svg(
            cx=cx,
            cy=cy,
            style=fire_style,
            phase=phase,
            scale=scale,
            intensity=intensity,
            wind_deg=wind_deg,
            view=view,
            uid=f"ffx_{fire_style}_{seed}",
        )

    return _handler


def _build_bridge_handlers() -> Dict[str, _SvgHandler]:
    handlers: Dict[str, _SvgHandler] = {}

    # 1. All 32 anime_fx_engine.py tokens
    for fx_name in _anime_fx_engine.list_anime_fx():
        handlers[fx_name] = _make_anime_fx_handler(fx_name)

    # 2. packs/indic_mythology/anime_fx_divine.py (unique tokens not already in anime_fx_engine)
    handlers["divine_light_rays"] = lambda vw, vh, p, s, sp, kw: _divine_fx.divine_light_rays(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        t=p,
        radius=float(kw.get("radius", min(vw, vh) * 0.34)),
        style=str(kw.get("style", "brahmastra")),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"dlr_{s}",
    )
    handlers["divine_lotus_darshan_rays"] = lambda vw, vh, p, s, sp, kw: _divine_fx.divine_lotus_darshan_rays(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        t=p,
        radius=float(kw.get("radius", min(vw, vh) * 0.34)),
        style=str(kw.get("style", "brahmastra")),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"dldr_{s}",
    )
    handlers["domain_aura_pressure_waves"] = lambda vw, vh, p, s, sp, kw: _divine_fx.domain_aura_pressure_waves(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        t=p,
        radius=float(kw.get("radius", min(vw, vh) * 0.28)),
        style=str(kw.get("style", "tapas_saffron")),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"dapw_{s}",
    )
    handlers["agni_brush_slash"] = lambda vw, vh, p, s, sp, kw: _divine_fx.agni_brush_slash(
        x0=float(kw.get("x0", sp.x0 * vw)),
        y0=float(kw.get("y0", sp.y0 * vh)),
        x1=float(kw.get("x1", sp.x1 * vw)),
        y1=float(kw.get("y1", sp.y1 * vh)),
        t=p,
        width=float(kw.get("width", min(vw, vh) * 0.075)),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"abs_{s}",
    )
    handlers["ganga_jade_ribbon"] = lambda vw, vh, p, s, sp, kw: _divine_fx.ganga_jade_ribbon(
        x0=float(kw.get("x0", sp.x0 * vw)),
        y0=float(kw.get("y0", sp.y0 * vh)),
        x1=float(kw.get("x1", sp.x1 * vw)),
        y1=float(kw.get("y1", sp.y1 * vh)),
        t=p,
        width=float(kw.get("width", min(vw, vh) * 0.065)),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"gjr_{s}",
    )
    handlers["indra_vajra_brush_arc"] = lambda vw, vh, p, s, sp, kw: _divine_fx.indra_vajra_brush_arc(
        x0=float(kw.get("x0", sp.x0 * vw)),
        y0=float(kw.get("y0", sp.y0 * vh)),
        x1=float(kw.get("x1", sp.x1 * vw)),
        y1=float(kw.get("y1", sp.y1 * vh)),
        t=p,
        width=float(kw.get("width", min(vw, vh) * 0.065)),
        view=str(kw.get("view", sp.view or "front")),
        uid=f"ivba_{s}",
    )

    # 3. packs/indic_mythology/anime_fx_divine_storms_and_barriers.py
    def _kavacha(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        cx_v = float(kw.get("cx", sp.ax * vw))
        cy_v = float(kw.get("cy", sp.ay * vh))
        kav_layer = sp.layer if sp.layer in ("back", "front") else "all"
        default_r = _portrait_margin_clamped_radius(min(vw, vh) * 0.28, vw, vh, sp.ax)
        return _storm_barrier_fx.render_kavacha_barrier_svg(
            cx=cx_v,
            cy=cy_v,
            radius=float(kw.get("radius", default_r)),
            phase=p,
            view=str(kw.get("view", sp.view or "3/4")),
            intensity=float(kw.get("intensity", 1.0)),
            layer=kav_layer,
            facing=int(kw.get("facing", sp.facing)),
            uid=f"kav_{s}",
        )

    def _monsoon_storm(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        wind_val = _extract_wind_scalar(kw)
        if "wind_angle" in kw:
            w_ang = float(kw["wind_angle"])
        elif wind_val is not None:
            w_ang = max(-45.0, min(45.0, wind_val * 10.0 * sp.facing))
        else:
            w_ang = 16.0 * sp.facing
        return _storm_barrier_fx.render_monsoon_storm_svg(
            width=vw,
            height=vh,
            phase=p,
            view=str(kw.get("view", sp.view or "3/4")),
            wind_angle=w_ang,
            intensity=float(kw.get("intensity", 1.0)),
            uid=f"mvs_{s}",
        )

    def _celestial_portal(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        return _storm_barrier_fx.render_celestial_portal_svg(
            cx=float(kw.get("cx", sp.ax * vw)),
            cy=float(kw.get("cy", sp.ay * vh)),
            radius=float(kw.get("radius", min(vw, vh) * 0.30)),
            phase=p,
            view=str(kw.get("view", sp.view or "3/4")),
            intensity=float(kw.get("intensity", 1.0)),
            uid=f"cprt_{s}",
        )

    def _sky_split_beam(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        return _storm_barrier_fx.render_sky_split_beam_svg(
            width=vw,
            height=vh,
            cx=float(kw.get("cx", sp.ax * vw)),
            phase=p,
            view=str(kw.get("view", sp.view or "3/4")),
            intensity=float(kw.get("intensity", 1.0)),
            uid=f"ssb_{s}",
        )

    handlers["kavacha_barrier"] = _kavacha
    handlers["kavacha_lotus_barrier"] = _kavacha
    handlers["monsoon_storm"] = _monsoon_storm
    handlers["monsoon_vajra_storm"] = _monsoon_storm
    handlers["celestial_portal"] = _celestial_portal
    handlers["sudarshana_vortex_portal"] = _celestial_portal
    handlers["sky_split_beam"] = _sky_split_beam
    handlers["brahmastra_sky_split"] = _sky_split_beam

    # 4. packs/indic_mythology/vajra_sky_storm_fx.py
    def _vajra_storm(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        src = (sp.ax * vw, vh * 0.08)
        dst_y = sp.ground_y_norm * vh if sp.has_spatial_ctx else min(vh * 0.88, max(vh * 0.55, sp.ay * vh + vh * 0.25))
        dst = (sp.ax * vw, dst_y)
        return _vajra_fx.render_sky_lightning_deluge_svg(
            source_xy=src,
            target_xy=dst,
            phase=p,
            bolts=int(kw.get("bolts", 4)),
            view=str(kw.get("view", sp.view or "side")),
            uid=f"vjs_{s}",
        )

    handlers["vajra_sky_storm"] = _vajra_storm
    handlers["sky_lightning_deluge"] = _vajra_storm

    # 5. packs/indic_mythology/ganga_stream_fx.py
    def _ganga_jet(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        orig_y = (
            max(vh * 0.04, min(vh * 0.96, sp.ay * vh))
            if sp.has_explicit_anchor
            else min(vh * 0.42, max(vh * 0.16, sp.ay * vh))
        )
        origin = (sp.ax * vw, orig_y)
        return _ganga_fx.render_ganga_jet_svg(
            origin_xy=origin,
            phase=p,
            view=str(kw.get("view", sp.view or "side")),
            facing=sp.facing,
            scale=float(kw.get("scale", 1.25 if vh > vw else 1.0)),
            style=str(kw.get("style", "serene_cascade")),
            include_splash=bool(kw.get("include_splash", True)),
            uid=f"gnj_{s}",
        )

    handlers["ganga_jet"] = _ganga_jet
    handlers["ganga_stream"] = _ganga_jet

    # 6. packs/indic_mythology/nagapasha_fx.py
    handlers["nagapasha_bind"] = lambda vw, vh, p, s, sp, kw: _build_nagapasha_bind_svg(
        vw, vh, p, s, sp, **kw
    )
    handlers["nagapasha_venom_mist"] = lambda vw, vh, p, s, sp, kw: _nagapasha_fx.venom_mist_svg(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        radius=float(kw.get("radius", min(vw, vh) * 0.28)),
        phase=p,
        opacity=float(kw.get("opacity", 0.65)),
        seed=s,
    )
    handlers["nagapasha_mantra_seal"] = lambda vw, vh, p, s, sp, kw: _nagapasha_fx.mantra_seal_svg(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        radius=float(
            kw.get(
                "radius",
                _portrait_margin_clamped_radius(min(vw, vh) * 0.24, vw, vh, sp.ax),
            )
        ),
        rot_deg=p * 180.0,
        opacity=float(kw.get("opacity", 0.88)),
    )
    handlers["nagapasha_restraint_runes"] = lambda vw, vh, p, s, sp, kw: _nagapasha_fx.restraint_runes_svg(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        rx=float(kw.get("rx", min(vw, vh) * 0.20)),
        ry=float(kw.get("ry", min(vw, vh) * 0.26)),
        pulse=float(kw.get("pulse", 0.85)),
        phase=p,
    )

    # 7. anime_living_ambience_fx.py
    def _yajna_fire(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        default_cy = sp.ay * vh if sp.has_spatial_ctx else max(sp.ay * vh, vh * 0.72)
        wind_val = _extract_wind_scalar(kw)
        if "wind_drift" in kw:
            w_drift = float(kw["wind_drift"])
        elif wind_val is not None:
            w_drift = max(-1.5, min(1.5, wind_val * 0.35 * sp.facing))
        else:
            w_drift = 0.28 * sp.facing
        return _ambience_fx.render_yajna_fire_plume_svg(
            cx=float(kw.get("cx", sp.ax * vw)),
            cy=float(kw.get("cy", default_cy)),
            scale=float(kw.get("scale", 1.35 if vh > vw else 1.1)),
            phase=p,
            wind_drift=w_drift,
            uid=f"yaj_{s}",
        )

    def _diya_lamps(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        default_y = sp.ay * vh if sp.has_spatial_ctx else vh * 0.82
        return _ambience_fx.render_diya_lamp_row_svg(
            x_start=float(kw.get("x_start", vw * 0.12)),
            x_end=float(kw.get("x_end", vw * 0.88)),
            y_base=float(kw.get("y_base", default_y)),
            count=int(kw.get("count", 5)),
            phase=p,
            scale=float(kw.get("scale", 1.25 if vh > vw else 1.0)),
            uid=f"diy_{s}",
        )

    def _dusk_fireflies(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        return _ambience_fx.render_dusk_fireflies_svg(
            width=vw,
            height=vh,
            count=int(kw.get("count", 28)),
            phase=p,
            seed=s,
            uid=f"jug_{s}",
        )

    def _distant_birds(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        default_y_band = max(0.08, min(0.85, sp.horizon_y_norm * 0.65)) if sp.has_spatial_ctx else 0.22
        return _ambience_fx.render_distant_birds_svg(
            width=vw,
            height=vh,
            count=int(kw.get("count", 7)),
            phase=p,
            y_band_frac=float(kw.get("y_band_frac", default_y_band)),
            direction=int(kw.get("direction", sp.facing)),
            uid=f"brd_{s}",
        )

    def _incense_ribbon(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        default_y = sp.ay * vh if sp.has_spatial_ctx else vh * 0.80
        wind_val = _extract_wind_scalar(kw)
        if "wind_drift" in kw:
            wind_drift = float(kw["wind_drift"])
        elif wind_val is not None:
            wind_drift = wind_val * 0.45 * sp.facing
        else:
            wind_drift = 0.25 * sp.facing
        return _ambience_fx.render_incense_ribbon_svg(
            origin_x=float(kw.get("origin_x", sp.ax * vw)),
            origin_y=float(kw.get("origin_y", default_y)),
            rise_height=float(kw.get("rise_height", vh * 0.45)),
            phase=p,
            wind_drift=wind_drift,
            scale=float(kw.get("scale", 1.2)),
            uid=f"inc_{s}",
        )

    handlers["yajna_fire"] = _yajna_fire
    handlers["yajna_sacred_hearth"] = _yajna_fire
    handlers["diya_lamps"] = _diya_lamps
    handlers["aarti_diya_sanctum"] = _diya_lamps
    handlers["dusk_fireflies"] = _dusk_fireflies
    handlers["twilight_jugnu_forest"] = _dusk_fireflies
    handlers["distant_birds"] = _distant_birds
    handlers["temple_horizon_birds"] = _distant_birds
    handlers["incense_ribbon"] = _incense_ribbon
    handlers["ashram_incense_dawn"] = _incense_ribbon

    # 8. Restored fire_fx_studio.py
    for fstyle in _fire_fx.list_fire_styles():
        handlers[fstyle] = _make_fire_style_handler(fstyle)
    handlers["sacred_fire"] = _make_fire_style_handler("yajna_havan_flame")
    handlers["agni_fire"] = _make_fire_style_handler("agni_wildfire_blaze")

    def _fire_wall(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        default_base_y = sp.ay * vh if sp.has_spatial_ctx else vh * 0.86
        return _fire_fx.render_fire_wall_svg(
            x0=float(kw.get("x0", vw * 0.08)),
            x1=float(kw.get("x1", vw * 0.92)),
            base_y=float(kw.get("base_y", default_base_y)),
            style=str(kw.get("style", "agni_wildfire_blaze")),
            count=int(kw.get("count", 6)),
            phase=p,
            scale=float(kw.get("scale", 1.25 if vh > vw else 1.05)),
            wind_deg=(
                float(kw["wind_deg"])
                if "wind_deg" in kw
                else (
                    max(-45.0, min(45.0, _extract_wind_scalar(kw) * 10.0 * sp.facing))
                    if _extract_wind_scalar(kw) is not None
                    else 10.0 * sp.facing
                )
            ),
            uid=f"fwall_{s}",
        )

    handlers["fire_wall"] = _fire_wall

    # 9. Restored anime_weather_water_physics.py
    def _monsoon_rain(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        wind_val = _extract_wind_scalar(kw)
        if "wind_deg" in kw:
            w_deg = float(kw["wind_deg"])
        elif wind_val is not None:
            w_deg = max(-45.0, min(45.0, wind_val * 10.0 * sp.facing))
        else:
            w_deg = 14.0 * sp.facing
        return _weather_fx.render_monsoon_rain_svg(
            width=vw,
            height=vh,
            phase=p,
            wind_deg=w_deg,
            intensity=float(kw.get("intensity", 0.85)),
            view=str(kw.get("view", sp.view or "side")),
            include_splashes=bool(kw.get("include_splashes", True)),
            ground_y=float(kw.get("ground_y", sp.ground_y_norm * vh)) if sp.has_spatial_ctx else kw.get("ground_y"),
            uid=f"mrain_{s}",
        )

    def _valley_mist(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        wind_val = _extract_wind_scalar(kw)
        eff_p = (p + wind_val * 0.14 * sp.facing) % 1.0 if wind_val is not None else p
        return _weather_fx.render_valley_mist_svg(
            width=vw,
            height=vh,
            phase=eff_p,
            layers=int(kw.get("layers", 3)),
            density=float(kw.get("density", 0.7)),
            tone=str(kw.get("tone", "parchment_mist")),
            uid=f"vmist_{s}",
        )

    handlers["monsoon_rain"] = _monsoon_rain
    handlers["valley_mist"] = _valley_mist
    handlers["water_reflection"] = lambda vw, vh, p, s, sp, kw: _weather_fx.render_water_reflection_svg(
        width=vw,
        height=vh,
        phase=p,
        water_y=float(kw.get("water_y", sp.horizon_y_norm * vh if sp.has_spatial_ctx else vh * 0.66)),
        sky_mood=str(kw.get("sky_mood", "dusk_amber")),
        ripple_amp=float(kw.get("ripple_amp", 1.0)),
        uid=f"wrefl_{s}",
    )

    # 10. Restored anime_nature_wind_physics.py
    def _nature_wind(vw: int, vh: int, p: float, s: int, sp: _ResolvedSpatial, kw: Dict[str, Any]) -> str:
        eff_view = str(kw.get("view", sp.view or "3/4"))
        eff_ground_y = (
            float(kw["ground_y"])
            if kw.get("ground_y") is not None
            else (sp.ground_y_norm * vh if sp.has_spatial_ctx else None)
        )
        grass = _wind_fx.render_wind_grass_svg(
            width=vw,
            height=vh,
            phase=p,
            wind=_coerce_wind_spec(kw, sp.facing),
            view=eff_view,
            ground_y=eff_ground_y,
            density=float(kw.get("density", 0.85)),
            uid=f"nwg_{s}",
        )
        dapple = _wind_fx.render_komorebi_dapple_svg(
            width=vw,
            height=vh,
            phase=p,
            view=eff_view,
            ground_y=eff_ground_y,
            intensity=float(kw.get("intensity", 0.32)),
            uid=f"nwk_{s}",
        )
        return f'<g id="nwind_{s}">{grass}{dapple}</g>'

    handlers["nature_wind"] = _nature_wind
    handlers["wind_grass"] = lambda vw, vh, p, s, sp, kw: _wind_fx.render_wind_grass_svg(
        width=vw,
        height=vh,
        phase=p,
        wind=_coerce_wind_spec(kw, sp.facing),
        view=str(kw.get("view", sp.view or "3/4")),
        ground_y=(
            float(kw["ground_y"])
            if kw.get("ground_y") is not None
            else (sp.ground_y_norm * vh if sp.has_spatial_ctx else None)
        ),
        density=float(kw.get("density", 0.85)),
        uid=f"wgr_{s}",
    )
    handlers["temple_banners"] = lambda vw, vh, p, s, sp, kw: _wind_fx.render_temple_banners_svg(
        width=vw,
        height=vh,
        phase=p,
        wind=_coerce_wind_spec(kw, sp.facing),
        view=str(kw.get("view", sp.view or "3/4")),
        ground_y=(
            float(kw["ground_y"])
            if kw.get("ground_y") is not None
            else (sp.ground_y_norm * vh if sp.has_spatial_ctx else None)
        ),
        count=int(kw.get("count", 2)),
        uid=f"tbn_{s}",
    )
    handlers["komorebi_dapple"] = lambda vw, vh, p, s, sp, kw: _wind_fx.render_komorebi_dapple_svg(
        width=vw,
        height=vh,
        phase=p,
        view=str(kw.get("view", sp.view or "3/4")),
        ground_y=(
            float(kw["ground_y"])
            if kw.get("ground_y") is not None
            else (sp.ground_y_norm * vh if sp.has_spatial_ctx else None)
        ),
        intensity=float(kw.get("intensity", 0.35)),
        uid=f"kom_{s}",
    )
    handlers["water_caustics"] = lambda vw, vh, p, s, sp, kw: _wind_fx.render_water_caustics_svg(
        width=vw,
        height=vh,
        phase=p,
        view=str(kw.get("view", sp.view or "3/4")),
        water_y=(
            float(kw["water_y"])
            if kw.get("water_y") is not None
            else (sp.horizon_y_norm * vh if sp.has_spatial_ctx else None)
        ),
        intensity=float(kw.get("intensity", 0.8)),
        uid=f"wca_{s}",
    )

    # 11. Restored anime_grounded_shadows_flicker.py
    handlers["fire_flicker_rim"] = lambda vw, vh, p, s, sp, kw: _flicker_fx.render_fire_flicker_rim_svg(
        cx=float(kw.get("cx", sp.ax * vw)),
        cy=float(kw.get("cy", sp.ay * vh)),
        radius=float(
            kw.get(
                "radius",
                _portrait_margin_clamped_radius(min(vw, vh) * 0.28, vw, vh, sp.ax),
            )
        ),
        preset=str(kw.get("preset", "yajna_fire_flicker")),
        phase=p,
        view=str(kw.get("view", sp.view or "3/4")),
        facing=sp.facing,
        uid=f"ffr_{s}",
    )
    handlers["grounded_contact_shadow"] = (
        lambda vw, vh, p, s, sp, kw: _flicker_fx.render_grounded_contact_shadow_svg(
            foot_x=float(kw.get("foot_x", sp.ax * vw)),
            foot_y=float(kw.get("foot_y", sp.ay * vh if sp.has_spatial_ctx else max(sp.ay * vh, vh * 0.78))),
            preset=str(kw.get("preset", "golden_hour_long_cast")),
            phase=p,
            view=str(kw.get("view", sp.view or "side")),
            facing=int(kw.get("facing", sp.facing)),
            scale=float(kw.get("scale", 1.35)),
            uid=f"gcs_{s}",
        )
    )

    return handlers


_BRIDGE_HANDLERS: Dict[str, _SvgHandler] = _build_bridge_handlers()


def list_supported_vfx_tokens() -> Set[str]:
    """Return the complete union of native PIL + SVG bridge VFX tokens."""
    return set(NATIVE_PIL_VFX_TOKENS) | set(_BRIDGE_HANDLERS.keys())


def is_bridge_vfx_token(token: str) -> bool:
    """Return True if `token` is handled by the SVG VFX overlay bridge."""
    if not isinstance(token, str):
        return False
    return token.strip().lower() in _BRIDGE_HANDLERS


def is_split_depth_vfx(token: str) -> bool:
    """Return True if `token` supports split-depth back/front Z-order layering."""
    if not isinstance(token, str):
        return False
    return token.strip().lower() in _SPLIT_DEPTH_TOKENS


def get_vfx_depth_layer(token: str) -> str:
    """Return `'bg'`, `'mid_bg'`, or `'fg'` depth layer for a VFX token."""
    norm = (token or "").strip().lower()
    if norm in _BG_TOKENS:
        return "bg"
    if norm in _MID_BG_TOKENS:
        return "mid_bg"
    return "fg"


def render_vfx_overlay_rgba(
    token: str,
    width: int,
    height: int,
    phase: float = 0.5,
    *,
    seed: int = 42,
    impact_xy: Tuple[float, float] = (0.5, 0.5),
    spatial_ctx: Optional[VfxSpatialContext] = None,
    facing: Optional[int] = None,
    view: Optional[str] = None,
    layer: Optional[str] = None,
    origin_override: Optional[Any] = None,
    **kwargs: Any,
) -> Optional[np.ndarray]:
    """
    Render a VFX token into an HxWx4 uint8 RGBA NumPy array clamped to RGB [10, 244].

    Returns `None` if `token` is unknown to the SVG VFX bridge.
    Uses a thread-safe LRU cache keyed on `(token, width, height, (vw, vh), quantized_phase, params_key)`.
    """
    if not isinstance(token, str):
        return None
    norm = token.strip().lower()
    handler = _BRIDGE_HANDLERS.get(norm)
    if handler is None:
        return None

    w, h = int(width), int(height)
    vw, vh = _canonical_viewbox(w, h)
    q_phase = _quantize_phase(phase)
    spatial = _resolve_spatial_context(
        norm,
        impact_xy,
        spatial_ctx,
        facing,
        view,
        layer,
        kwargs,
        origin_override=origin_override,
    )

    apply_split_front_mask = spatial.layer == "front" and norm in _SPLIT_DEPTH_TOKENS
    apply_local_fg_mask = (
        norm in _LOCALIZED_FG_FACE_SAFE_TOKENS
        and spatial.layer != "back"
        and not spatial.has_explicit_anchor
        and (spatial.has_spatial_ctx or kwargs.get("face_xy_norm") is not None)
    )
    apply_face_mask = apply_split_front_mask or apply_local_fg_mask

    params_key = (
        int(seed),
        (spatial.ax, spatial.ay),
        (spatial.x0, spatial.y0, spatial.x1, spatial.y1),
        spatial.slash_angle_deg,
        spatial.has_explicit_anchor,
        _freeze_value(origin_override),
        spatial.ground_y_norm if spatial.has_spatial_ctx else None,
        spatial.horizon_y_norm if spatial.has_spatial_ctx else None,
        spatial.facing,
        spatial.view,
        spatial.layer,
        spatial.face_xy if apply_face_mask else None,
        tuple(sorted((str(k), _freeze_value(v)) for k, v in kwargs.items())),
    )
    cache_key = (norm, w, h, (vw, vh), q_phase, params_key)

    with _LRU_LOCK:
        cached = _LRU_CACHE.get(cache_key)
        if cached is not None:
            _LRU_CACHE.move_to_end(cache_key)
            _CACHE_STATS["hits"] += 1
            return cached.copy()
        _CACHE_STATS["misses"] += 1

    svg_fragment = handler(vw, vh, q_phase, int(seed), spatial, kwargs)
    full_bleed = norm in _FULL_BLEED_TOKENS
    svg_doc = _wrap_svg_document(svg_fragment, vw, vh, full_bleed=full_bleed)
    rgba = _rasterize_svg_rgba(svg_doc, w, h)

    # Apply face-safe peripheral mask for split-depth front layers and localized fg tokens
    if apply_split_front_mask:
        rgba = _apply_front_face_safe_mask(rgba, spatial.face_xy)
    elif apply_local_fg_mask:
        rgba = _apply_front_face_safe_mask(rgba, spatial.face_xy, edge_alpha_scale=1.0)

    with _LRU_LOCK:
        _LRU_CACHE[cache_key] = rgba.copy()
        _LRU_CACHE.move_to_end(cache_key)
        while len(_LRU_CACHE) > _LRU_MAX_ENTRIES:
            _LRU_CACHE.popitem(last=False)
            _CACHE_STATS["evictions"] += 1

    return rgba


def composite_vfx_overlay_rgb(
    canvas_rgb: np.ndarray,
    token: str,
    phase: float = 0.5,
    *,
    spatial_ctx: Optional[VfxSpatialContext] = None,
    facing: Optional[int] = None,
    view: Optional[str] = None,
    layer: Optional[str] = None,
    origin_override: Optional[Any] = None,
    **kwargs: Any,
) -> bool:
    """
    Alpha-composite a bridged SVG VFX overlay onto `canvas_rgb` (HxWx3 uint8) in-place.

    Returns `True` if the token was recognized and composited, `False` otherwise.
    """
    if canvas_rgb.ndim != 3 or canvas_rgb.shape[2] != 3:
        raise ValueError(f"Expected HxWx3 RGB canvas, got shape {canvas_rgb.shape}")

    h, w = int(canvas_rgb.shape[0]), int(canvas_rgb.shape[1])
    overlay_rgba = render_vfx_overlay_rgba(
        token,
        w,
        h,
        phase=phase,
        spatial_ctx=spatial_ctx,
        facing=facing,
        view=view,
        layer=layer,
        origin_override=origin_override,
        **kwargs,
    )
    if overlay_rgba is None:
        return False

    if _pvr is not None:
        _pvr.alpha_composite_rgba_onto_rgb(canvas_rgb, overlay_rgba, (0, 0))
    else:
        alpha = overlay_rgba[:, :, 3:4].astype(np.uint16)
        inv_alpha = np.uint16(255) - alpha
        bg = canvas_rgb.astype(np.uint16)
        fg = overlay_rgba[:, :, :3].astype(np.uint16)
        blended = (fg * alpha + bg * inv_alpha + np.uint16(255)) >> 8
        canvas_rgb[:, :, :] = blended.astype(np.uint8)
    return True


def list_supported_transitions() -> Set[str]:
    """Return the set of all 11 supported page transition names from `page_transitions.py`."""
    return set(_page_transitions.list_transitions())


def composite_page_transition_rgb(
    mode: str,
    frame_a: np.ndarray,
    frame_b: np.ndarray,
    t: float,
) -> Optional[np.ndarray]:
    """
    Composite two HxWx3 uint8 RGB frames via `page_transitions.py` at progress `t in [0, 1]`.

    Returns a new HxWx3 uint8 RGB NumPy array clamped to `[10, 244]`, or `None` if `mode`
    is unknown.
    """
    if not isinstance(mode, str):
        return None
    norm = mode.strip().lower()
    if norm not in list_supported_transitions():
        return None

    h, w = int(frame_a.shape[0]), int(frame_a.shape[1])
    u = max(0.0, min(1.0, float(t)))
    img_a = Image.fromarray(np.asarray(frame_a, dtype=np.uint8), mode="RGB")
    img_b = Image.fromarray(np.asarray(frame_b, dtype=np.uint8), mode="RGB")
    if img_b.size != img_a.size:
        img_b = img_b.resize(img_a.size, Image.Resampling.BILINEAR)

    blended_img = _page_transitions.composite_transition_frames(norm, img_a, img_b, u)
    if not isinstance(blended_img, Image.Image):
        out = np.asarray(blended_img, dtype=np.uint8).copy()
    else:
        if blended_img.mode != "RGB":
            blended_img = blended_img.convert("RGB")
        if blended_img.size != (w, h):
            blended_img = blended_img.resize((w, h), Image.Resampling.BILINEAR)
        out = np.asarray(blended_img, dtype=np.uint8).copy()

    np.clip(out, RGB_MIN_SAFE, RGB_MAX_SAFE, out=out)
    return out


__all__ = [
    "KIT_VERSION",
    "RGB_MIN_SAFE",
    "RGB_MAX_SAFE",
    "NATIVE_PIL_VFX_TOKENS",
    "_SPLIT_DEPTH_TOKENS",
    "VfxSpatialContext",
    "list_supported_vfx_tokens",
    "is_bridge_vfx_token",
    "is_split_depth_vfx",
    "get_vfx_depth_layer",
    "render_vfx_overlay_rgba",
    "composite_vfx_overlay_rgb",
    "list_supported_transitions",
    "composite_page_transition_rgb",
    "get_vfx_cache_stats",
    "clear_vfx_cache",
]
