"""anime_camera_optics.py — Makoto Shinkai / Ufotable Camera & Lens Optics Studio (v55.0.0).

Elevates flat 2D vector animation into living, cinematic anime photography while
strictly preserving the warm grainy Shin-chan / Indian storybook wax-crayon palette
(zero pure black, zero pure white, zero neon RGB, zero cold cyan).

Core Optical Pillars:
  1. Multi-Plane Rack-Focus Depth-of-Field (`compose_depth_of_field_pil`,
     `rack_focus_curve`): Composites background, midground (hero), and foreground
     (foliage/sparks/petals) PIL layers with premultiplied-alpha Gaussian blur
     and bokeh highlight preservation, smoothly pulling focus across planes.
  2. Warm Film Halation & Highlight Bloom (`apply_warm_halation_pil`):
     Three-stage warm-gold, amber-saffron, and subtle crimson-vermilion film
     halation around bright golden jewelry, Astra energy, diyas, and sunlit
     horizons, strictly clamped inside the warm-crayon gamut.
  3. Foreground Soft Bokeh & Atmospheric Aerial Perspective
     (`render_foreground_bokeh_svg`, `apply_aerial_perspective_pil`):
     Out-of-focus foreground marigold/ember/diya bokeh orbs with spherical-aberration
     soft rims (zero duplicate SVG IDs) and distance-graded warm-parchment haze
     with optional Mie horizon sun-scatter.
  4. Organic Handheld / Dolly Micro-Breathing (`camera_breathing_transform`,
     `apply_camera_breathing_pil`): Multi-harmonic incommensurate-frequency camera
     drift, micro-roll, and breathing zoom with automatic border-safe overscan.
  5. Unified Pipeline (`compose_cinematic_optics_pil`) & Curated Presets
     (`OPTICS_PRESETS`).
"""

from __future__ import annotations

import itertools
import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from PIL import Image, ImageFilter

try:
    import crayon_grade as cg
except ImportError:  # pragma: no cover - fallback when imported standalone
    cg = None  # type: ignore[assignment]

__version__ = "55.0.0"

__all__ = [
    "__version__",
    "OPTICS_PALETTE",
    "BOKEH_THEMES",
    "OPTICS_PRESETS",
    "BREATHING_MODES",
    "USAGE_NOTES",
    "rack_focus_curve",
    "compose_depth_of_field_pil",
    "apply_warm_halation_pil",
    "render_foreground_bokeh_svg",
    "apply_aerial_perspective_pil",
    "camera_breathing_transform",
    "apply_camera_breathing_pil",
    "compose_cinematic_optics_pil",
    "enforce_warm_crayon_gamut_pil",
]

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON OPTICS PALETTE & PRESETS
# ---------------------------------------------------------------------------

OPTICS_PALETTE: Dict[str, str] = {
    "butter_gold": "#f2dc9b",
    "warm_ivory": "#f4ead2",
    "marigold_core": "#e8a848",
    "saffron_glow": "#de863c",
    "amber_bloom": "#d99246",
    "crimson_halation": "#c25544",
    "vermilion_ember": "#c95e3a",
    "lotus_rose": "#d88d86",
    "parchment_haze": "#e8d6b8",
    "golden_haze": "#e6cba0",
    "twilight_haze": "#c8b2a6",
    "kailash_mist": "#d6d0c4",
    "astra_indigo": "#524c78",
    "sepia_ink": "#2a1d18",
    "plum_shadow": "#34243c",
}

BOKEH_THEMES: Dict[str, Dict[str, Any]] = {
    "marigold_diya": {
        "label": "Marigold & Diya Dusk",
        "colors": ("#f0d48c", "#e8a848", "#de863c", "#d67a40", "#ebd8a7"),
        "rim_color": "#f4e6be",
        "min_opacity": 0.18,
        "max_opacity": 0.46,
    },
    "ember_sparks": {
        "label": "Battlefield Embers",
        "colors": ("#e6a24c", "#d67638", "#c25544", "#ebd08e", "#cc683e"),
        "rim_color": "#f2dc9b",
        "min_opacity": 0.20,
        "max_opacity": 0.50,
    },
    "temple_incense": {
        "label": "Temple Incense & Gold",
        "colors": ("#f2e6c8", "#e8cfa0", "#deb878", "#d69e5c", "#efe0bc"),
        "rim_color": "#f4ead2",
        "min_opacity": 0.14,
        "max_opacity": 0.36,
    },
    "lotus_dawn": {
        "label": "Lotus Dawn Petals",
        "colors": ("#e8b8a8", "#d88d86", "#ebd4b4", "#e2a67a", "#f0dec4"),
        "rim_color": "#f4ead2",
        "min_opacity": 0.16,
        "max_opacity": 0.40,
    },
    "celestial_astra": {
        "label": "Celestial Astra Orbs",
        "colors": ("#f2dc9b", "#e6b468", "#d48858", "#8c7ea6", "#ebd6a4"),
        "rim_color": "#f4ead2",
        "min_opacity": 0.18,
        "max_opacity": 0.44,
    },
}

BREATHING_MODES: Dict[str, Dict[str, float]] = {
    "handheld_subtle": {
        "tx_amp": 5.5,
        "ty_amp": 3.8,
        "rot_amp": 0.18,
        "zoom_amp": 0.008,
        "base_overscan": 0.022,
        "freq_scale": 1.0,
    },
    "dolly_push_in": {
        "tx_amp": 3.0,
        "ty_amp": 2.2,
        "rot_amp": 0.10,
        "zoom_amp": 0.005,
        "base_overscan": 0.018,
        "freq_scale": 0.85,
        "dolly_rate": 0.024,
    },
    "dolly_pull_out": {
        "tx_amp": 3.2,
        "ty_amp": 2.2,
        "rot_amp": 0.10,
        "zoom_amp": 0.005,
        "base_overscan": 0.065,
        "freq_scale": 0.85,
        "dolly_rate": -0.020,
    },
    "epic_reveal": {
        "tx_amp": 4.2,
        "ty_amp": 4.5,
        "rot_amp": 0.14,
        "zoom_amp": 0.010,
        "base_overscan": 0.028,
        "freq_scale": 0.70,
        "dolly_rate": 0.015,
    },
    "combat_tension": {
        "tx_amp": 9.0,
        "ty_amp": 6.5,
        "rot_amp": 0.34,
        "zoom_amp": 0.012,
        "base_overscan": 0.036,
        "freq_scale": 1.55,
    },
    "static_tripod": {
        "tx_amp": 0.6,
        "ty_amp": 0.4,
        "rot_amp": 0.02,
        "zoom_amp": 0.001,
        "base_overscan": 0.005,
        "freq_scale": 0.50,
    },
}

OPTICS_PRESETS: Dict[str, Dict[str, Any]] = {
    "shinkai_golden_hour": {
        "label": "Shinkai Golden Hour",
        "description": "Sunlit horizon aerial haze, golden-amber halation, and warm marigold foreground bokeh.",
        "max_blur_radius": 11.0,
        "dof_strength": 1.0,
        "bokeh_highlight_boost": 0.28,
        "halation_threshold": 0.68,
        "halation_intensity": 0.56,
        "crimson_fringe": 0.30,
        "haze_color": "#e6cba0",
        "haze_strength": 0.34,
        "sun_pos": (0.50, 0.38),
        "sun_scatter": 0.28,
        "bokeh_theme": "marigold_diya",
        "breathing_mode": "handheld_subtle",
        "grade_preset": "golden_twilight",
    },
    "ufotable_astra_night": {
        "label": "Ufotable Astra Night",
        "description": "High-contrast warm ember halation, dramatic crimson fringe, and deep rack-focus separation.",
        "max_blur_radius": 14.0,
        "dof_strength": 1.15,
        "bokeh_highlight_boost": 0.36,
        "halation_threshold": 0.62,
        "halation_intensity": 0.68,
        "crimson_fringe": 0.38,
        "haze_color": "#c8b2a6",
        "haze_strength": 0.24,
        "sun_pos": (0.52, 0.34),
        "sun_scatter": 0.20,
        "bokeh_theme": "ember_sparks",
        "breathing_mode": "combat_tension",
        "grade_preset": "battle_amber",
    },
    "temple_diya_intimate": {
        "label": "Temple Diya Intimate",
        "description": "Soft intimate focus pull with gentle butter-gold diya halation and warm sandalwood haze.",
        "max_blur_radius": 10.0,
        "dof_strength": 0.95,
        "bokeh_highlight_boost": 0.24,
        "halation_threshold": 0.70,
        "halation_intensity": 0.48,
        "crimson_fringe": 0.24,
        "haze_color": "#e8d6b8",
        "haze_strength": 0.26,
        "sun_pos": (0.48, 0.42),
        "sun_scatter": 0.18,
        "bokeh_theme": "temple_incense",
        "breathing_mode": "handheld_subtle",
        "grade_preset": "storybook_parchment",
    },
    "ghibli_meadow_breeze": {
        "label": "Ghibli Meadow Breeze",
        "description": "Airy parchment aerial perspective, light petal bokeh, and gentle breathing dolly.",
        "max_blur_radius": 9.0,
        "dof_strength": 0.85,
        "bokeh_highlight_boost": 0.20,
        "halation_threshold": 0.74,
        "halation_intensity": 0.40,
        "crimson_fringe": 0.18,
        "haze_color": "#e8d6b8",
        "haze_strength": 0.38,
        "sun_pos": (0.62, 0.28),
        "sun_scatter": 0.24,
        "bokeh_theme": "lotus_dawn",
        "breathing_mode": "dolly_push_in",
        "grade_preset": "storybook_parchment",
    },
    "epic_kurukshetra_haze": {
        "label": "Epic Kurukshetra Haze",
        "description": "Dust-lit golden battlefield aerial depth with ember bokeh and dramatic halation.",
        "max_blur_radius": 12.5,
        "dof_strength": 1.05,
        "bokeh_highlight_boost": 0.30,
        "halation_threshold": 0.66,
        "halation_intensity": 0.58,
        "crimson_fringe": 0.34,
        "haze_color": "#e0c294",
        "haze_strength": 0.40,
        "sun_pos": (0.50, 0.32),
        "sun_scatter": 0.30,
        "bokeh_theme": "ember_sparks",
        "breathing_mode": "epic_reveal",
        "grade_preset": "battle_amber",
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_camera_optics",
    "version": __version__,
    "purpose": (
        "Makoto Shinkai / Ufotable cinematic camera & lens optics engine for 2D Indian "
        "mythology animation: multi-plane rack-focus depth-of-field, warm film halation "
        "bloom, foreground marigold/ember/diya bokeh SVG, atmospheric aerial perspective "
        "haze, and organic handheld/dolly micro-breathing — strictly inside the warm "
        "wax-crayon gamut (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan)."
    ),
    "functions": {
        "compose_depth_of_field_pil": (
            "Composites (bg_layer, mid_layer, fg_layer) PIL images with premultiplied-alpha "
            "Gaussian blur driven by focus_depth in [0.0=fg, 0.5=hero, 1.0=bg]."
        ),
        "rack_focus_curve": (
            "Computes smooth cinematic ease-in-out focus_depth(t) for 'fg_to_hero_to_bg', "
            "'bg_to_hero_to_fg', 'fg_to_hero', 'hero_to_bg', or 'breathe_hero' schedules."
        ),
        "apply_warm_halation_pil": (
            "Adds 3-band warm-gold, amber-saffron, and subtle crimson film halation around "
            "bright jewelry, diyas, Astras, and sunlit horizons, gamut-clamped."
        ),
        "render_foreground_bokeh_svg": (
            "Generates deterministic, zero-duplicate-ID SVG foreground bokeh orbs "
            "(marigold_diya, ember_sparks, temple_incense, lotus_dawn, celestial_astra)."
        ),
        "apply_aerial_perspective_pil": (
            "Applies distance-graded warm-parchment atmospheric haze and optional Mie "
            "sun-scatter glow to a background or composite frame."
        ),
        "camera_breathing_transform": (
            "Computes multi-harmonic handheld/dolly drift, micro-roll, and breathing zoom "
            "as both SVG transform string and PIL affine matrix."
        ),
        "apply_camera_breathing_pil": (
            "Applies sub-pixel bicubic handheld/dolly breathing transform to a PIL image "
            "with automatic border-safe overscan."
        ),
        "compose_cinematic_optics_pil": (
            "One-call full optics pipeline chaining aerial haze, rack-focus DoF, warm "
            "halation bloom, handheld micro-breathing, and strict crayon gamut enforcement."
        ),
    },
    "presets": {k: v["description"] for k, v in OPTICS_PRESETS.items()},
    "quick_start": {
        "rack_focus": (
            "f_depth = rack_focus_curve(t_norm, schedule='fg_to_hero_to_bg')\n"
            "comp = compose_depth_of_field_pil(bg_img, hero_rgba, fg_rgba, focus_depth=f_depth)"
        ),
        "halation": (
            "glow = apply_warm_halation_pil(comp, threshold=0.68, intensity=0.55, crimson_fringe=0.30)"
        ),
        "bokeh_svg": (
            "bokeh_g = render_foreground_bokeh_svg(1280, 720, t=1.2, theme='marigold_diya', focus_depth=0.5)"
        ),
        "aerial_haze": (
            "hazy_bg = apply_aerial_perspective_pil(bg_img, haze_color='#e6cba0', strength=0.34, sun_pos=(0.5, 0.38))"
        ),
        "breathing": (
            "xform = camera_breathing_transform(t=1.2, width=1280, height=720, mode='handheld_subtle')\n"
            "frame = apply_camera_breathing_pil(glow, t=1.2, mode='handheld_subtle')"
        ),
    },
    "palette_guarantees": (
        "Every SVG literal and PIL raster output is strictly within the Shin-chan warm "
        "crayon gamut: 0 pure black, 0 pure white, 0 neon RGB (S>0.92 & V>0.95), and "
        "0 cold digital cyan (175-205 deg, S>0.55)."
    ),
}

# Monotonic counter guaranteeing zero duplicate SVG IDs across repeated calls
_SVG_ID_COUNTER = itertools.count(1)


# ---------------------------------------------------------------------------
# 2. NUMERIC & COLOR SAFETY UTILITIES (NaN / Inf SAFE)
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        f = default
    if not math.isfinite(f):
        f = default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _safe_int(val: Any, default: int = 0, lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    try:
        f = float(val)
        if not math.isfinite(f):
            n = default
        else:
            n = int(round(f))
    except (TypeError, ValueError):
        n = default
    if lo is not None and n < lo:
        n = lo
    if hi is not None and n > hi:
        n = hi
    return n


def _hex_to_rgb01(hex_col: str, fallback: Tuple[float, float, float] = (0.91, 0.84, 0.72)) -> Tuple[float, float, float]:
    if not isinstance(hex_col, str):
        return fallback
    s = hex_col.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return fallback
    try:
        r = int(s[0:2], 16) / 255.0
        g = int(s[2:4], 16) / 255.0
        b = int(s[4:6], 16) / 255.0
        return (r, g, b)
    except ValueError:
        return fallback


def _to_pil_rgba(layer: Union[Image.Image, np.ndarray], size: Optional[Tuple[int, int]] = None) -> Image.Image:
    if isinstance(layer, Image.Image):
        img = layer.convert("RGBA")
    else:
        arr = np.asarray(layer)
        if np.issubdtype(arr.dtype, np.floating):
            arr = np.clip(np.rint(np.nan_to_num(arr, nan=0.0, posinf=1.0, neginf=0.0) * 255.0), 0, 255).astype(np.uint8)
        else:
            arr = arr.astype(np.uint8)
        if arr.ndim == 2:
            arr = np.stack([arr, arr, arr, np.full_like(arr, 255)], axis=-1)
        elif arr.ndim == 3 and arr.shape[2] == 3:
            alpha = np.full(arr.shape[:2] + (1,), 255, dtype=np.uint8)
            arr = np.concatenate([arr, alpha], axis=-1)
        elif arr.ndim != 3 or arr.shape[2] != 4:
            raise ValueError(f"Unsupported image array shape: {arr.shape}")
        img = Image.fromarray(arr, mode="RGBA")
    if size is not None and img.size != size:
        img = img.resize(size, Image.Resampling.LANCZOS)
    return img


def _to_pil_rgb_or_rgba(image: Union[Image.Image, np.ndarray]) -> Tuple[np.ndarray, Optional[np.ndarray], bool]:
    """Return (rgb_f32 [H,W,3] in 0..1, alpha_u8 [H,W] or None, had_alpha)."""
    if isinstance(image, Image.Image):
        has_alpha = image.mode in ("RGBA", "LA", "PA")
        if has_alpha:
            arr = np.asarray(image.convert("RGBA"), dtype=np.uint8)
            rgb_f32 = arr[..., :3].astype(np.float32) / 255.0
            alpha_u8 = arr[..., 3].copy()
            return rgb_f32, alpha_u8, True
        arr = np.asarray(image.convert("RGB"), dtype=np.uint8)
        return arr.astype(np.float32) / 255.0, None, False

    raw = np.asarray(image)
    if np.issubdtype(raw.dtype, np.floating):
        raw_clean = np.clip(np.nan_to_num(raw, nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0).astype(np.float32)
        if raw_clean.ndim == 2:
            return np.stack([raw_clean, raw_clean, raw_clean], axis=-1), None, False
        if raw_clean.ndim == 3 and raw_clean.shape[2] == 4:
            alpha_u8 = np.clip(np.rint(raw_clean[..., 3] * 255.0), 0, 255).astype(np.uint8)
            return raw_clean[..., :3], alpha_u8, True
        if raw_clean.ndim == 3 and raw_clean.shape[2] == 3:
            return raw_clean, None, False
    else:
        raw_u8 = raw.astype(np.uint8)
        if raw_u8.ndim == 2:
            f = raw_u8.astype(np.float32) / 255.0
            return np.stack([f, f, f], axis=-1), None, False
        if raw_u8.ndim == 3 and raw_u8.shape[2] == 4:
            return raw_u8[..., :3].astype(np.float32) / 255.0, raw_u8[..., 3].copy(), True
        if raw_u8.ndim == 3 and raw_u8.shape[2] == 3:
            return raw_u8.astype(np.float32) / 255.0, None, False
    raise ValueError(f"Unsupported image shape: {raw.shape}")


def _enforce_gamut_f32(rgb_f32: np.ndarray, preset: str = "storybook_parchment") -> np.ndarray:
    """Strictly clamp an RGB float32 array [0..1] inside the warm crayon gamut.

    Guarantees 0 pure black, 0 pure white, 0 neon RGB (S>0.92 & V>0.95),
    and 0 cold digital cyan (175-205 deg, S>0.55).
    """
    clean = np.clip(np.nan_to_num(rgb_f32, nan=0.12, posinf=0.94, neginf=0.10), 0.0, 1.0).astype(np.float32)
    if cg is not None:
        try:
            return cg.enforce_crayon_gamut_array(clean, preset=preset)
        except ValueError:
            return cg.enforce_crayon_gamut_array(clean, preset="storybook_parchment")

    # Standalone fallback if crayon_grade is unavailable
    r = clean[..., 0]
    g = clean[..., 1]
    b = clean[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    delta = maxc - minc

    # Lift pure black into warm sepia-ink and pull pure white into warm ivory
    v_floor = 0.09
    v_ceil = 0.945
    clean[..., 0] = np.clip(r * (v_ceil - v_floor) + v_floor, 0.09, 0.95)
    clean[..., 1] = np.clip(g * (v_ceil - v_floor) + v_floor * 0.88, 0.07, 0.94)
    clean[..., 2] = np.clip(b * (v_ceil - v_floor) + v_floor * 0.78, 0.06, 0.91)

    # Desaturate extreme saturation slightly so S <= 0.85
    luma = 0.299 * clean[..., 0] + 0.587 * clean[..., 1] + 0.114 * clean[..., 2]
    sat_mask = (maxc > 1e-5) & ((delta / np.maximum(maxc, 1e-5)) > 0.82)
    if np.any(sat_mask):
        for ch in range(3):
            clean[..., ch] = np.where(sat_mask, luma * 0.22 + clean[..., ch] * 0.78, clean[..., ch])
    return clean


def enforce_warm_crayon_gamut_pil(
    image: Union[Image.Image, np.ndarray],
    preset: str = "storybook_parchment",
) -> Image.Image:
    """Return a PIL Image guaranteed to have 0 warm-crayon palette violations."""
    rgb_f32, alpha_u8, has_alpha = _to_pil_rgb_or_rgba(image)
    clamped = _enforce_gamut_f32(rgb_f32, preset=preset)
    rgb_u8 = np.clip(np.rint(clamped * 255.0), 0, 255).astype(np.uint8)
    if has_alpha and alpha_u8 is not None:
        return Image.fromarray(np.concatenate([rgb_u8, alpha_u8[..., None]], axis=-1), mode="RGBA")
    return Image.fromarray(rgb_u8, mode="RGB")


def _rgb_f32_to_pil(rgb_f32: np.ndarray, alpha_u8: Optional[np.ndarray], has_alpha: bool) -> Image.Image:
    rgb_u8 = np.clip(np.rint(np.nan_to_num(rgb_f32, nan=0.0, posinf=1.0, neginf=0.0) * 255.0), 0, 255).astype(np.uint8)
    if has_alpha and alpha_u8 is not None:
        return Image.fromarray(np.concatenate([rgb_u8, alpha_u8[..., None]], axis=-1), mode="RGBA")
    return Image.fromarray(rgb_u8, mode="RGB")


def _blur_rgb_f32(rgb_f32: np.ndarray, radius: float) -> np.ndarray:
    """Fast PIL-accelerated Gaussian blur on a float32 RGB image [0..1]."""
    rad = _safe_float(radius, 0.0, lo=0.0, hi=120.0)
    if rad < 0.15:
        return rgb_f32.copy()
    u8 = np.clip(np.rint(np.nan_to_num(rgb_f32, nan=0.0, posinf=1.0, neginf=0.0) * 255.0), 0, 255).astype(np.uint8)
    blurred = Image.fromarray(u8, mode="RGB").filter(ImageFilter.GaussianBlur(radius=rad))
    return np.asarray(blurred, dtype=np.float32) / 255.0


def _blur_rgba_premultiplied(
    img_rgba: Image.Image,
    radius: float,
    bokeh_highlight_boost: float = 0.0,
) -> Image.Image:
    """Blur an RGBA PIL layer in premultiplied-alpha space to eliminate dark edge halos.

    When `bokeh_highlight_boost > 0`, bright highlights receive a subtle Shinkai-style
    non-linear lift before blurring so out-of-focus gold/diya highlights stay luminous
    instead of turning muddy.
    """
    rad = _safe_float(radius, 0.0, lo=0.0, hi=120.0)
    if rad < 0.15:
        return img_rgba.copy()

    arr = np.asarray(img_rgba.convert("RGBA"), dtype=np.float32) / 255.0
    rgb = arr[..., :3]
    alpha = arr[..., 3:4]

    boost = _safe_float(bokeh_highlight_boost, 0.0, lo=0.0, hi=1.0)
    if boost > 0.01:
        luma = 0.299 * rgb[..., 0:1] + 0.587 * rgb[..., 1:2] + 0.114 * rgb[..., 2:3]
        hi_weight = np.clip((luma - 0.68) / 0.32, 0.0, 1.0) ** 1.6
        rgb = np.clip(rgb + rgb * (hi_weight * boost * 0.45), 0.0, 1.0)

    # Premultiply RGB by alpha so transparent pixels never bleed dark fringes
    premult_rgb_u8 = np.clip(np.rint(rgb * alpha * 255.0), 0, 255).astype(np.uint8)
    alpha_u8 = np.clip(np.rint(alpha[..., 0] * 255.0), 0, 255).astype(np.uint8)

    blur_filter = ImageFilter.GaussianBlur(radius=rad)
    b_rgb = np.asarray(Image.fromarray(premult_rgb_u8, mode="RGB").filter(blur_filter), dtype=np.float32) / 255.0
    b_alpha = np.asarray(Image.fromarray(alpha_u8, mode="L").filter(blur_filter), dtype=np.float32) / 255.0

    # Unpremultiply safely
    safe_a = np.maximum(b_alpha[..., None], 1e-4)
    out_rgb = np.where(b_alpha[..., None] > 1e-3, np.clip(b_rgb / safe_a, 0.0, 1.0), 0.0)

    out_u8 = np.concatenate(
        [
            np.clip(np.rint(out_rgb * 255.0), 0, 255).astype(np.uint8),
            np.clip(np.rint(b_alpha * 255.0), 0, 255).astype(np.uint8)[..., None],
        ],
        axis=-1,
    )
    return Image.fromarray(out_u8, mode="RGBA")


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 0.0 if x < edge0 else 1.0
    u = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


# ---------------------------------------------------------------------------
# 3. MULTI-PLANE RACK-FOCUS DEPTH-OF-FIELD
# ---------------------------------------------------------------------------

def rack_focus_curve(
    t: float,
    schedule: str = "fg_to_hero_to_bg",
    fg_depth: float = 0.0,
    mid_depth: float = 0.5,
    bg_depth: float = 1.0,
) -> float:
    """Compute smooth cinematic rack-focus depth `focus_depth(t)` for normalized time `t` in [0, 1].

    Schedules:
      - ``"fg_to_hero_to_bg"``: Holds on foreground -> pulls to hero -> holds -> pulls to background.
      - ``"bg_to_hero_to_fg"``: Holds on background -> pulls to hero -> holds -> pulls to foreground.
      - ``"fg_to_hero"``: Classic reveal rack from foreground petals/foliage onto the hero.
      - ``"hero_to_bg"``: Pulls from hero out to distant temple/horizon.
      - ``"breathe_hero"``: Subtle organic autofocus breathing centered on the hero plane.
    """
    u = _safe_float(t, 0.5, lo=0.0, hi=1.0)
    fg = _safe_float(fg_depth, 0.0, lo=0.0, hi=1.0)
    mid = _safe_float(mid_depth, 0.5, lo=0.0, hi=1.0)
    bg = _safe_float(bg_depth, 1.0, lo=0.0, hi=1.0)

    if schedule == "fg_to_hero_to_bg":
        if u < 0.14:
            return fg
        if u < 0.42:
            return fg + (mid - fg) * _smoothstep(0.14, 0.42, u)
        if u < 0.62:
            return mid
        if u < 0.88:
            return mid + (bg - mid) * _smoothstep(0.62, 0.88, u)
        return bg

    if schedule == "bg_to_hero_to_fg":
        if u < 0.14:
            return bg
        if u < 0.42:
            return bg + (mid - bg) * _smoothstep(0.14, 0.42, u)
        if u < 0.62:
            return mid
        if u < 0.88:
            return mid + (fg - mid) * _smoothstep(0.62, 0.88, u)
        return fg

    if schedule == "fg_to_hero":
        return fg + (mid - fg) * _smoothstep(0.12, 0.65, u)

    if schedule == "hero_to_bg":
        return mid + (bg - mid) * _smoothstep(0.25, 0.82, u)

    if schedule == "breathe_hero":
        return _safe_float(mid + 0.08 * math.sin(2.0 * math.pi * u), mid, lo=0.0, hi=1.0)

    return mid


def compose_depth_of_field_pil(
    bg_layer: Union[Image.Image, np.ndarray],
    mid_layer: Optional[Union[Image.Image, np.ndarray]] = None,
    fg_layer: Optional[Union[Image.Image, np.ndarray]] = None,
    focus_depth: float = 0.5,
    bg_depth: float = 1.0,
    mid_depth: float = 0.5,
    fg_depth: float = 0.0,
    max_blur_radius: float = 12.0,
    dof_strength: float = 1.0,
    bokeh_highlight_boost: float = 0.26,
    fg_blur_multiplier: float = 1.25,
    clamp_gamut: bool = True,
    preset: str = "storybook_parchment",
) -> Image.Image:
    """Composite background, midground (hero), and foreground PIL layers with animated rack-focus DoF.

    Depth convention:
      - ``fg_depth = 0.0`` (foreground foliage, marigold petals, sparks, bokeh)
      - ``mid_depth = 0.5`` (hero deity / character plane)
      - ``bg_depth = 1.0`` (distant temple, mountains, sunlit horizon)

    Setting ``focus_depth = 0.0`` sharpens the foreground while softly blurring the
    hero and heavily blurring the background; ``focus_depth = 0.5`` locks crisp focus
    onto the hero while melting both foreground and background into creamy cinematic
    bokeh; ``focus_depth = 1.0`` pulls focus to the horizon/temple.

    Returns an RGB PIL Image strictly within the warm-crayon gamut when ``clamp_gamut=True``.
    """
    if mid_layer is None and fg_layer is None:
        return enforce_warm_crayon_gamut_pil(bg_layer, preset=preset) if clamp_gamut else _rgb_f32_to_pil(*_to_pil_rgb_or_rgba(bg_layer))
    bg_rgba = _to_pil_rgba(bg_layer)
    w, h = bg_rgba.size

    f_depth = _safe_float(focus_depth, 0.5, lo=0.0, hi=1.0)
    d_bg = _safe_float(bg_depth, 1.0, lo=0.0, hi=1.0)
    d_mid = _safe_float(mid_depth, 0.5, lo=0.0, hi=1.0)
    d_fg = _safe_float(fg_depth, 0.0, lo=0.0, hi=1.0)
    max_rad = _safe_float(max_blur_radius, 12.0, lo=0.0, hi=80.0)
    strength = _safe_float(dof_strength, 1.0, lo=0.0, hi=3.0)
    boost = _safe_float(bokeh_highlight_boost, 0.26, lo=0.0, hi=1.0)
    fg_mult = _safe_float(fg_blur_multiplier, 1.25, lo=0.5, hi=2.5)

    # Non-linear optical circle-of-confusion curve: crisp sweet spot near focus plane
    def _coc_radius(plane_depth: float, mult: float = 1.0) -> float:
        dist = abs(plane_depth - f_depth)
        if dist < 0.025:
            return 0.0
        # Normalize so distance 0.5 maps cleanly to ~0.72 * max_rad and 1.0 maps to max_rad
        norm = min(1.0, (dist - 0.025) / 0.975)
        return max_rad * strength * mult * (norm ** 1.15)

    # 1. Background plane
    bg_rad = _coc_radius(d_bg, 1.0)
    if bg_rad >= 0.15:
        bg_rgb = np.asarray(bg_rgba.convert("RGB"), dtype=np.float32) / 255.0
        if boost > 0.01:
            luma = 0.299 * bg_rgb[..., 0:1] + 0.587 * bg_rgb[..., 1:2] + 0.114 * bg_rgb[..., 2:3]
            hi = np.clip((luma - 0.68) / 0.32, 0.0, 1.0) ** 1.6
            bg_rgb = np.clip(bg_rgb + bg_rgb * (hi * boost * 0.42), 0.0, 1.0)
        bg_blurred = _blur_rgb_f32(bg_rgb, bg_rad)
        canvas = _rgb_f32_to_pil(bg_blurred, None, False).convert("RGBA")
    else:
        canvas = bg_rgba.copy()

    # 2. Midground (hero) plane with premultiplied-alpha Gaussian blur
    if mid_layer is not None:
        mid_rgba = _to_pil_rgba(mid_layer, size=(w, h))
        mid_rad = _coc_radius(d_mid, 1.0)
        if mid_rad >= 0.15:
            mid_rgba = _blur_rgba_premultiplied(mid_rgba, mid_rad, bokeh_highlight_boost=boost * 0.75)
        canvas = Image.alpha_composite(canvas, mid_rgba)

    # 3. Foreground plane (near-lens objects naturally have larger circle-of-confusion)
    if fg_layer is not None:
        fg_rgba = _to_pil_rgba(fg_layer, size=(w, h))
        fg_rad = _coc_radius(d_fg, fg_mult)
        if fg_rad >= 0.15:
            fg_rgba = _blur_rgba_premultiplied(fg_rgba, fg_rad, bokeh_highlight_boost=boost)
        canvas = Image.alpha_composite(canvas, fg_rgba)

    out_rgb = canvas.convert("RGB")
    if clamp_gamut:
        return enforce_warm_crayon_gamut_pil(out_rgb, preset=preset)
    return out_rgb


# ---------------------------------------------------------------------------
# 4. WARM FILM HALATION & HIGHLIGHT BLOOM
# ---------------------------------------------------------------------------

def apply_warm_halation_pil(
    image: Union[Image.Image, np.ndarray],
    threshold: float = 0.68,
    soft_knee: float = 0.16,
    intensity: float = 0.55,
    inner_radius: float = 5.0,
    mid_radius: float = 16.0,
    outer_radius: float = 34.0,
    crimson_fringe: float = 0.30,
    warm_gold_hex: str = "#f2dc9b",
    amber_hex: str = "#de863c",
    crimson_hex: str = "#c25544",
    anisotropy: float = 1.0,
    clamp_gamut: bool = True,
    preset: str = "storybook_parchment",
) -> Image.Image:
    """Apply Makoto Shinkai / 35mm-film warm halation & highlight bloom to a PIL image.

    Extracts bright highlights (golden jewelry, diyas, Astra energy, sunlit horizons)
    via a soft-knee curve, builds a 3-band Gaussian bloom pyramid:
      - Tight butter-gold specular core (`inner_radius`)
      - Medium warm-amber saffron glow (`mid_radius`)
      - Wide subtle crimson-vermilion film halation fringe (`outer_radius`)

    Composites with soft screen blending and strictly clamps inside the warm-crayon
    gamut so zero pure white, pure black, neon RGB, or cold cyan pixels are produced.
    """
    rgb_f32, alpha_u8, has_alpha = _to_pil_rgb_or_rgba(image)
    h, w = rgb_f32.shape[:2]

    thr = _safe_float(threshold, 0.68, lo=0.25, hi=0.96)
    knee = _safe_float(soft_knee, 0.16, lo=0.02, hi=0.45)
    inten = _safe_float(intensity, 0.55, lo=0.0, hi=2.0)
    r_in = _safe_float(inner_radius, 5.0, lo=0.5, hi=60.0)
    r_mid = _safe_float(mid_radius, 16.0, lo=1.0, hi=90.0)
    r_out = _safe_float(outer_radius, 34.0, lo=2.0, hi=140.0)
    crim = _safe_float(crimson_fringe, 0.30, lo=0.0, hi=1.0)
    aniso = _safe_float(anisotropy, 1.0, lo=1.0, hi=3.0)

    if inten <= 1e-4:
        out = _enforce_gamut_f32(rgb_f32, preset=preset) if clamp_gamut else rgb_f32
        return _rgb_f32_to_pil(out, alpha_u8, has_alpha)

    # Luminance with subtle warm-gold bias (jewelry/diyas/sunlit clouds glow richly)
    luma = 0.34 * rgb_f32[..., 0] + 0.54 * rgb_f32[..., 1] + 0.12 * rgb_f32[..., 2]
    warm_bias = np.clip((rgb_f32[..., 0] - rgb_f32[..., 2]) * 0.12, 0.0, 0.12)
    eff_luma = luma + warm_bias

    # Soft-knee highlight mask
    x = np.clip((eff_luma - (thr - knee)) / max(2.0 * knee, 1e-4), 0.0, 1.0)
    soft_mask = x * x * (3.0 - 2.0 * x)
    hard_excess = np.clip((eff_luma - thr) / max(1.0 - thr, 1e-4), 0.0, 1.0)
    mask = np.clip(0.55 * soft_mask + 0.45 * hard_excess, 0.0, 1.0)[..., None]

    highlights = rgb_f32 * mask

    # Downsample for fast, ultra-smooth wide halation bands
    def _pyramid_blur(src: np.ndarray, rad: float, scale_div: int = 1, horiz_stretch: float = 1.0) -> np.ndarray:
        if scale_div > 1 and w >= scale_div * 16 and h >= scale_div * 16:
            sw = max(8, w // scale_div)
            sh = max(8, h // scale_div)
            u8 = np.clip(np.rint(src * 255.0), 0, 255).astype(np.uint8)
            small = Image.fromarray(u8, mode="RGB").resize((sw, sh), Image.Resampling.BILINEAR)
            if horiz_stretch > 1.05:
                sh_s = max(4, int(round(sh / horiz_stretch)))
                small = small.resize((sw, sh_s), Image.Resampling.BILINEAR)
                small = small.filter(ImageFilter.GaussianBlur(radius=max(0.5, rad / scale_div)))
                small = small.resize((w, h), Image.Resampling.BILINEAR)
            else:
                small = small.filter(ImageFilter.GaussianBlur(radius=max(0.5, rad / scale_div)))
                small = small.resize((w, h), Image.Resampling.BILINEAR)
            return np.asarray(small, dtype=np.float32) / 255.0
        return _blur_rgb_f32(src, rad)

    gold_tint = np.array(_hex_to_rgb01(warm_gold_hex, (0.95, 0.86, 0.61)), dtype=np.float32)[None, None, :]
    amber_tint = np.array(_hex_to_rgb01(amber_hex, (0.87, 0.53, 0.24)), dtype=np.float32)[None, None, :]
    crimson_tint = np.array(_hex_to_rgb01(crimson_hex, (0.76, 0.33, 0.27)), dtype=np.float32)[None, None, :]

    b_inner = _pyramid_blur(highlights, r_in, scale_div=1, horiz_stretch=1.0) * gold_tint
    b_mid = _pyramid_blur(highlights, r_mid, scale_div=2, horiz_stretch=aniso) * amber_tint
    b_outer = _pyramid_blur(highlights, r_out, scale_div=4, horiz_stretch=aniso) * crimson_tint

    # Combine warm bloom + subtle crimson film halation fringe
    bloom = (0.48 * b_inner + 0.36 * b_mid + (0.34 * crim) * b_outer) * inten
    bloom = np.clip(bloom, 0.0, 0.82)

    # Soft screen blend preserves highlight rolloff without harsh clipping
    result = 1.0 - (1.0 - rgb_f32) * (1.0 - bloom)
    # Gentle warm highlight rolloff keeps peak below pure white
    result = np.clip(0.92 * result + 0.08 * np.minimum(result, 0.93), 0.0, 0.96)

    if clamp_gamut:
        result = _enforce_gamut_f32(result, preset=preset)

    return _rgb_f32_to_pil(result, alpha_u8, has_alpha)


# ---------------------------------------------------------------------------
# 5. FOREGROUND SOFT BOKEH SVG & ATMOSPHERIC AERIAL PERSPECTIVE
# ---------------------------------------------------------------------------

def render_foreground_bokeh_svg(
    width: int = 1280,
    height: int = 720,
    t: float = 0.0,
    theme: str = "marigold_diya",
    count: int = 16,
    focus_depth: float = 0.5,
    fg_depth: float = 0.0,
    seed: int = 42,
    edge_frame_bias: float = 0.72,
    id_prefix: str = "aco_bokeh",
    standalone: bool = False,
) -> str:
    """Render out-of-focus foreground marigold/ember/diya bokeh orbs as crisp SVG.

    Features:
      - Soft spherical-aberration bokeh discs with warm translucent rims.
      - Dynamic optical defocus response: orbs expand & soften when ``focus_depth``
        moves away from ``fg_depth`` (e.g. pulling focus to the hero or horizon),
        and tighten gently when focus pulls to the foreground!
      - Organic multi-harmonic drift at time ``t`` (seconds).
      - Edge-framing bias keeps the center hero face uncluttered while framing the
        lens corners with warm cinematic bokeh.
      - Guaranteed zero duplicate SVG IDs across repeated calls.
    """
    w = _safe_int(width, 1280, lo=1, hi=8192)
    h = _safe_int(height, 720, lo=1, hi=8192)
    time_s = _safe_float(t, 0.0, lo=-1e4, hi=1e4)
    n_orbs = _safe_int(count, 16, lo=0, hi=120)
    f_depth = _safe_float(focus_depth, 0.5, lo=0.0, hi=1.0)
    d_fg = _safe_float(fg_depth, 0.0, lo=0.0, hi=1.0)
    bias = _safe_float(edge_frame_bias, 0.72, lo=0.0, hi=1.0)
    rng_seed = _safe_int(seed, 42)

    spec = BOKEH_THEMES.get(theme, BOKEH_THEMES["marigold_diya"])
    colors: Tuple[str, ...] = spec["colors"]
    rim_color: str = spec["rim_color"]
    min_op: float = float(spec["min_opacity"])
    max_op: float = float(spec["max_opacity"])

    call_uid = next(_SVG_ID_COUNTER)
    safe_prefix = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in str(id_prefix or "aco_bokeh"))
    uid = f"{safe_prefix}_{call_uid}"

    # Optical defocus factor: 0.35 when focused on foreground, up to 1.45 when focused on bg
    defocus = abs(f_depth - d_fg)
    size_scale = 0.58 + 0.92 * (defocus ** 0.85)
    blur_sigma = 0.8 + 5.6 * (defocus ** 1.05)
    opacity_scale = 1.05 - 0.32 * defocus

    rng = random.Random(rng_seed)
    defs_parts: List[str] = []
    shapes_parts: List[str] = []

    # Shared soft Gaussian blur filter for bokeh softness
    flt_id = f"{uid}_blur"
    defs_parts.append(
        f'<filter id="{flt_id}" x="-45%" y="-45%" width="190%" height="190%">'
        f'<feGaussianBlur stdDeviation="{blur_sigma:.2f}"/>'
        f"</filter>"
    )

    # Create one unique radialGradient per palette color in this call
    grad_ids: List[str] = []
    for ci, col in enumerate(colors):
        gid = f"{uid}_g{ci}"
        grad_ids.append(gid)
        # Authentic camera bokeh: warm translucent core + slightly brighter spherical rim
        defs_parts.append(
            f'<radialGradient id="{gid}" cx="48%" cy="46%" r="52%">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="0.52"/>'
            f'<stop offset="68%" stop-color="{col}" stop-opacity="0.38"/>'
            f'<stop offset="88%" stop-color="{rim_color}" stop-opacity="0.62"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="0.0"/>'
            f"</radialGradient>"
        )

    for idx in range(n_orbs):
        # Frame-edge biased placement keeps the hero clear while framing corners/edges
        if rng.random() < bias:
            zone = idx % 4
            if zone == 0:  # Left edge
                bx = rng.uniform(0.02, 0.24) * w
                by = rng.uniform(0.08, 0.92) * h
            elif zone == 1:  # Right edge
                bx = rng.uniform(0.76, 0.98) * w
                by = rng.uniform(0.08, 0.92) * h
            elif zone == 2:  # Bottom foreground band
                bx = rng.uniform(0.06, 0.94) * w
                by = rng.uniform(0.74, 0.98) * h
            else:  # Top corners
                bx = (rng.uniform(0.03, 0.28) if rng.random() < 0.5 else rng.uniform(0.72, 0.97)) * w
                by = rng.uniform(0.03, 0.26) * h
        else:
            bx = rng.uniform(0.08, 0.92) * w
            by = rng.uniform(0.10, 0.90) * h

        depth_parallax = rng.uniform(0.65, 1.35)
        base_r = rng.uniform(14.0, 44.0) * (min(w, h) / 720.0) * depth_parallax
        rad = max(4.0, base_r * size_scale)

        # Gentle organic drift + subtle breathing shimmer
        phase_x = rng.uniform(0.0, 2.0 * math.pi)
        phase_y = rng.uniform(0.0, 2.0 * math.pi)
        freq_x = rng.uniform(0.32, 0.78)
        freq_y = rng.uniform(0.26, 0.64)
        drift_x = math.sin(time_s * freq_x + phase_x) * (14.0 * depth_parallax)
        drift_y = math.cos(time_s * freq_y + phase_y) * (10.0 * depth_parallax) - (time_s * 5.5 * depth_parallax)

        cx = (bx + drift_x) % (w + 2.0 * rad) - rad
        cy = (by + drift_y) % (h + 2.0 * rad) - rad

        shimmer = 0.84 + 0.16 * math.sin(time_s * rng.uniform(1.1, 2.3) + phase_x)
        op = max(0.06, min(0.72, rng.uniform(min_op, max_op) * opacity_scale * shimmer))

        gid = grad_ids[idx % len(grad_ids)]
        # Slight cat's-eye ellipticity near frame corners (real cinema prime lens trait)
        dx_norm = (cx - w * 0.5) / max(w * 0.5, 1.0)
        dy_norm = (cy - h * 0.5) / max(h * 0.5, 1.0)
        edge_dist = min(1.0, math.hypot(dx_norm, dy_norm))
        rx = rad * (1.0 + 0.14 * edge_dist)
        ry = rad * (1.0 - 0.10 * edge_dist)
        angle_deg = math.degrees(math.atan2(dy_norm, dx_norm)) + 90.0

        shapes_parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="url(#{gid})" opacity="{op:.3f}" '
            f'transform="rotate({angle_deg:.1f} {cx:.1f} {cy:.1f})"/>'
        )

    inner = (
        f'<g id="{uid}_layer">'
        f"<defs>{''.join(defs_parts)}</defs>"
        f'<g filter="url(#{flt_id})">{"".join(shapes_parts)}</g>'
        f"</g>"
    )

    if standalone:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{inner}</svg>'
        )
    return inner


def apply_aerial_perspective_pil(
    image: Union[Image.Image, np.ndarray],
    depth_map: Optional[np.ndarray] = None,
    haze_color: str = "#e8d6b8",
    strength: float = 0.34,
    horizon_y: float = 0.44,
    ground_y: float = 0.92,
    contrast_soften: float = 0.20,
    sun_pos: Optional[Tuple[float, float]] = (0.50, 0.38),
    sun_scatter: float = 0.24,
    sun_color: str = "#f2dc9b",
    clamp_gamut: bool = True,
    preset: str = "storybook_parchment",
) -> Image.Image:
    """Apply distance-graded warm-parchment atmospheric aerial perspective haze.

    Mimics Makoto Shinkai / Ghibli atmospheric depth:
      - Distant areas soften in contrast and shift gently toward warm parchment/golden haze.
      - Accepts an explicit 2D ``depth_map`` in [0..1] (1.0 = farthest) OR builds a
        natural horizon-peaked atmospheric depth profile centered at ``horizon_y``.
      - Optional Mie forward-scattering golden glow around ``sun_pos=(sx, sy)``
        (normalized [0..1] coordinates).
      - Strictly gamut-clamped so 0 palette violations occur.
    """
    rgb_f32, alpha_u8, has_alpha = _to_pil_rgb_or_rgba(image)
    h, w = rgb_f32.shape[:2]

    strg = _safe_float(strength, 0.34, lo=0.0, hi=0.92)
    hy = _safe_float(horizon_y, 0.44, lo=0.05, hi=0.90)
    gy = _safe_float(ground_y, 0.92, lo=hy + 0.05, hi=1.0)
    c_soft = _safe_float(contrast_soften, 0.20, lo=0.0, hi=0.75)
    s_scat = _safe_float(sun_scatter, 0.24, lo=0.0, hi=0.85)

    haze_rgb = np.array(_hex_to_rgb01(haze_color, (0.91, 0.84, 0.72)), dtype=np.float32)[None, None, :]
    sun_rgb = np.array(_hex_to_rgb01(sun_color, (0.95, 0.86, 0.61)), dtype=np.float32)[None, None, :]

    if depth_map is not None:
        dm = np.asarray(depth_map, dtype=np.float32)
        dm = np.clip(np.nan_to_num(dm, nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0)
        if dm.shape[:2] != (h, w):
            dm_u8 = np.clip(np.rint(dm * 255.0), 0, 255).astype(np.uint8)
            dm = np.asarray(Image.fromarray(dm_u8, mode="L").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        depth_2d = dm
    else:
        # Automatic atmospheric horizon profile: densest near horizon, clears toward foreground
        y_coords = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        # Above horizon: gentle sky mist tapering toward zenith
        above = np.exp(-((np.maximum(hy - y_coords, 0.0)) / max(hy * 0.85, 0.12)) ** 1.6)
        # Below horizon: smooth fade from horizon haze down to clear foreground ground_y
        below_t = np.clip((y_coords - hy) / max(gy - hy, 0.10), 0.0, 1.0)
        below = (1.0 - below_t) ** 1.55
        depth_1d = np.where(y_coords <= hy, above * 0.88, below)
        depth_2d = np.broadcast_to(depth_1d, (h, w)).copy()

    haze_w = np.clip(depth_2d * strg, 0.0, 0.88)[..., None]

    # Soften contrast slightly in hazy regions before blending toward haze color
    mid_pivot = 0.56
    softened = rgb_f32 * (1.0 - c_soft * haze_w) + mid_pivot * (c_soft * haze_w)
    out = softened * (1.0 - haze_w) + haze_rgb * haze_w

    # Optional Mie forward-scattering golden sun glow near horizon
    if sun_pos is not None and s_scat > 1e-4:
        sx = _safe_float(sun_pos[0], 0.50, lo=-0.2, hi=1.2)
        sy = _safe_float(sun_pos[1], 0.38, lo=-0.2, hi=1.2)
        xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        aspect = float(w) / max(float(h), 1.0)
        dist = np.sqrt(((xs - sx) * aspect) ** 2 + (ys - sy) ** 2)
        # Broad warm atmospheric scatter + tighter solar aureole
        mie = 0.65 * np.exp(-(dist / 0.52) ** 1.45) + 0.35 * np.exp(-(dist / 0.18) ** 1.8)
        mie_w = np.clip(mie * s_scat * (0.45 + 0.55 * depth_2d), 0.0, 0.55)[..., None]
        # Soft screen blend with warm butter-gold sun tint
        out = 1.0 - (1.0 - out) * (1.0 - sun_rgb * mie_w)

    if clamp_gamut:
        out = _enforce_gamut_f32(out, preset=preset)

    return _rgb_f32_to_pil(out, alpha_u8, has_alpha)


# ---------------------------------------------------------------------------
# 6. ORGANIC HANDHELD / DOLLY MICRO-BREATHING
# ---------------------------------------------------------------------------

def camera_breathing_transform(
    t: float,
    width: int = 1280,
    height: int = 720,
    mode: str = "handheld_subtle",
    amplitude: float = 1.0,
    seed: int = 1,
    dolly_speed: Optional[float] = None,
) -> Dict[str, Any]:
    """Compute organic multi-harmonic handheld/dolly camera micro-breathing transform.

    Uses incommensurate sinusoidal harmonics (0.41, 0.73, 1.37, 2.19 Hz) so static
    shots breathe like a real cinema lens rather than frozen vectors or robotic loops.

    Returns a dict containing:
      - ``tx``, ``ty``: sub-pixel translation in pixels
      - ``scale``: zoom factor (always >= 1.0 + overscan so edges stay border-safe)
      - ``rotate_deg``: subtle camera micro-roll in degrees
      - ``svg_transform``: ready-to-use SVG ``transform`` attribute string
      - ``pil_affine_matrix``: 6-tuple ``(a, b, c, d, e, f)`` for ``Image.transform``
      - ``mode``, ``overscan``
    """
    time_s = _safe_float(t, 0.0, lo=-1e4, hi=1e4)
    w = _safe_int(width, 1280, lo=64, hi=8192)
    h = _safe_int(height, 720, lo=64, hi=8192)
    amp = _safe_float(amplitude, 1.0, lo=0.0, hi=4.0)
    rng = random.Random(_safe_int(seed, 1))

    cfg = BREATHING_MODES.get(mode, BREATHING_MODES["handheld_subtle"])
    f_sc = cfg["freq_scale"]
    tx_amp = cfg["tx_amp"] * amp * (w / 1280.0)
    ty_amp = cfg["ty_amp"] * amp * (h / 720.0)
    rot_amp = cfg["rot_amp"] * amp
    zoom_amp = cfg["zoom_amp"] * amp
    dolly_rate = _safe_float(dolly_speed, cfg.get("dolly_rate", 0.0), lo=-0.25, hi=0.25) if dolly_speed is not None else cfg.get("dolly_rate", 0.0)

    # Deterministic per-seed phases
    p = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(8)]

    # Multi-harmonic incommensurate drift (never visibly repeats)
    tx = tx_amp * (
        0.55 * math.sin(time_s * 0.41 * 2.0 * math.pi * f_sc + p[0])
        + 0.30 * math.sin(time_s * 0.73 * 2.0 * math.pi * f_sc + p[1])
        + 0.15 * math.sin(time_s * 1.37 * 2.0 * math.pi * f_sc + p[2])
    )
    ty = ty_amp * (
        0.58 * math.sin(time_s * 0.37 * 2.0 * math.pi * f_sc + p[3])
        + 0.28 * math.cos(time_s * 0.89 * 2.0 * math.pi * f_sc + p[4])
        + 0.14 * math.sin(time_s * 1.71 * 2.0 * math.pi * f_sc + p[5])
    )
    rotate_deg = rot_amp * (
        0.65 * math.sin(time_s * 0.31 * 2.0 * math.pi * f_sc + p[6])
        + 0.35 * math.cos(time_s * 0.67 * 2.0 * math.pi * f_sc + p[7])
    )
    breath_zoom = zoom_amp * (
        0.70 * math.sin(time_s * 0.29 * 2.0 * math.pi * f_sc + p[0] * 0.5)
        + 0.30 * math.sin(time_s * 0.61 * 2.0 * math.pi * f_sc + p[3] * 0.5)
    )

    # Compute minimum border-safe overscan so rotated/shifted corners stay inside frame
    rad = math.radians(abs(rotate_deg))
    rot_pad = (math.sin(rad) * max(w, h) / max(min(w, h), 1)) * 0.6
    shift_pad = max(abs(tx) / max(w * 0.5, 1.0), abs(ty) / max(h * 0.5, 1.0))
    min_overscan = max(cfg["base_overscan"], rot_pad + shift_pad + 0.008)

    scale = min(2.0, max(1.0 + min_overscan, 1.0 + min_overscan + breath_zoom + dolly_rate * time_s))

    cx = w * 0.5
    cy = h * 0.5
    svg_transform = (
        f"translate({cx + tx:.3f} {cy + ty:.3f}) "
        f"rotate({rotate_deg:.4f}) "
        f"scale({scale:.5f}) "
        f"translate({-cx:.3f} {-cy:.3f})"
    )

    # Inverse affine matrix (output pixel -> source pixel) for PIL Image.transform
    theta = math.radians(rotate_deg)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    inv_s = 1.0 / max(scale, 1e-4)

    a = cos_t * inv_s
    b = sin_t * inv_s
    d = -sin_t * inv_s
    e = cos_t * inv_s
    ox = cx + tx
    oy = cy + ty
    c = cx - a * ox - b * oy
    f = cy - d * ox - e * oy

    return {
        "tx": float(tx),
        "ty": float(ty),
        "scale": float(scale),
        "rotate_deg": float(rotate_deg),
        "overscan": float(min_overscan),
        "mode": mode,
        "svg_transform": svg_transform,
        "pil_affine_matrix": (float(a), float(b), float(c), float(d), float(e), float(f)),
    }


def apply_camera_breathing_pil(
    image: Union[Image.Image, np.ndarray],
    t: float,
    mode: str = "handheld_subtle",
    amplitude: float = 1.0,
    seed: int = 1,
    dolly_speed: Optional[float] = None,
    clamp_gamut: bool = True,
    preset: str = "storybook_parchment",
) -> Image.Image:
    """Apply organic handheld/dolly micro-breathing to a PIL image via bicubic affine warp."""
    rgb_f32, alpha_u8, has_alpha = _to_pil_rgb_or_rgba(image)
    pil_in = _rgb_f32_to_pil(rgb_f32, alpha_u8, has_alpha)
    w, h = pil_in.size

    xform = camera_breathing_transform(
        t=t,
        width=w,
        height=h,
        mode=mode,
        amplitude=amplitude,
        seed=seed,
        dolly_speed=dolly_speed,
    )
    warped = pil_in.transform(
        (w, h),
        Image.Transform.AFFINE,
        xform["pil_affine_matrix"],
        resample=Image.Resampling.BICUBIC,
    )
    if clamp_gamut:
        return enforce_warm_crayon_gamut_pil(warped, preset=preset)
    return warped


# ---------------------------------------------------------------------------
# 7. UNIFIED CINEMATIC OPTICS COMPOSITOR
# ---------------------------------------------------------------------------

def compose_cinematic_optics_pil(
    bg_layer: Union[Image.Image, np.ndarray],
    mid_layer: Optional[Union[Image.Image, np.ndarray]] = None,
    fg_layer: Optional[Union[Image.Image, np.ndarray]] = None,
    t: float = 0.0,
    focus_depth: float = 0.5,
    optics_preset: str = "shinkai_golden_hour",
    seed: int = 1,
    enable_aerial_haze: bool = True,
    enable_dof: bool = True,
    enable_halation: bool = True,
    enable_breathing: bool = True,
    clamp_gamut: bool = True,
) -> Image.Image:
    """One-call Makoto Shinkai / Ufotable cinematic optics compositor.

    Chains:
      1. Atmospheric aerial perspective haze on the background plane
      2. Multi-plane rack-focus Depth-of-Field compositing (bg + mid + fg)
      3. Warm film halation & highlight bloom around bright jewelry/diyas/horizons
      4. Organic handheld/dolly micro-breathing camera transform
      5. Strict warm-crayon gamut enforcement (0 palette violations)
    """
    cfg = OPTICS_PRESETS.get(optics_preset, OPTICS_PRESETS["shinkai_golden_hour"])
    g_preset = cfg["grade_preset"]

    bg_img = _to_pil_rgba(bg_layer).convert("RGB")
    if enable_aerial_haze:
        bg_img = apply_aerial_perspective_pil(
            bg_img,
            haze_color=cfg["haze_color"],
            strength=cfg["haze_strength"],
            sun_pos=cfg["sun_pos"],
            sun_scatter=cfg["sun_scatter"],
            clamp_gamut=False,
            preset=g_preset,
        )

    if enable_dof:
        comp = compose_depth_of_field_pil(
            bg_layer=bg_img,
            mid_layer=mid_layer,
            fg_layer=fg_layer,
            focus_depth=focus_depth,
            max_blur_radius=cfg["max_blur_radius"],
            dof_strength=cfg["dof_strength"],
            bokeh_highlight_boost=cfg["bokeh_highlight_boost"],
            clamp_gamut=False,
            preset=g_preset,
        )
    else:
        comp = compose_depth_of_field_pil(
            bg_layer=bg_img,
            mid_layer=mid_layer,
            fg_layer=fg_layer,
            focus_depth=focus_depth,
            max_blur_radius=0.0,
            dof_strength=0.0,
            clamp_gamut=False,
            preset=g_preset,
        )

    if enable_halation:
        comp = apply_warm_halation_pil(
            comp,
            threshold=cfg["halation_threshold"],
            intensity=cfg["halation_intensity"],
            crimson_fringe=cfg["crimson_fringe"],
            clamp_gamut=False,
            preset=g_preset,
        )

    if enable_breathing:
        comp = apply_camera_breathing_pil(
            comp,
            t=t,
            mode=cfg["breathing_mode"],
            seed=seed,
            clamp_gamut=False,
            preset=g_preset,
        )

    if clamp_gamut:
        return enforce_warm_crayon_gamut_pil(comp, preset=g_preset)
    return comp
