"""crayon_finish.py — Shared Wax-Crayon Paper Grain, Line Wobble & Studio Finish Engine (v42.0.0).

Elevates the v2.21.0 SVG wax-crayon finish into a fast, deterministic (seed-controlled),
dual-mode (SVG + PIL/NumPy RGB & RGBA raster) finishing studio aligned with the warm
grainy Shin-chan / Indian storybook crayon aesthetic:
  1. Warm crayon color grading via crayon_grade (5 curated presets:
     storybook_parchment, golden_twilight, battle_amber, celestial_dawn, kali_crimson_night)
  2. Hand-drawn edge wobble (SVG feTurbulence+feDisplacementMap / raster bilinear boil field)
  3. Dual-scale cold-press waxy paper grain & subtle parchment fiber texture
  4. Optional sepia-ink luminance edge accent for flat vector fills
  5. Soft warm sepia-plum vignette (zero pure black, zero pure white, zero neon, zero cold cyan)

Backward-compatible API:
  - anchor(x, y, s, where="chest") -> (x, y)
  - finish(svg, w, h, grain=.5, wobble=3.0, seed=1, tone="#f0d8a8", vignette=.28, ink=0.0, stipple=0.0, preset=...)
  - finish_image(image, preset="storybook_parchment", grain=None, wobble=None, vignette=None, ink=0.0, stipple=0.0, paper_tone=None, seed=1)
  - finish_array(arr, ...)
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

import crayon_grade as cg

__version__ = "42.0.0"

# ---------------------------------------------------------------------------
# 1. FIGURE DESIGN ANCHORS (100% BACKWARD-COMPATIBLE WITH v2.21.0)
# ---------------------------------------------------------------------------

_ANCH: Dict[str, Tuple[float, float]] = {
    "face": (0.0, 0.0),
    "chest": (0.0, 230.0),
    "belly": (0.0, 420.0),
    "hand_l": (-250.0, 330.0),
    "hand_r": (250.0, 330.0),
    "knees": (0.0, 820.0),
    "feet": (0.0, 1150.0),
    "above": (0.0, -460.0),
}

PRESETS: Dict[str, Dict[str, Any]] = cg.PRESETS
DEFAULT_PRESET: str = cg.DEFAULT_PRESET

USAGE_NOTES: Dict[str, Any] = {
    "module": "crayon_finish",
    "version": __version__,
    "purpose": (
        "Applies unified wax-crayon color grading, hand-drawn edge wobble, dual-scale cold-press "
        "paper grain, optional sepia-ink edge accent, and warm plum-sepia vignette to SVG "
        "compositions or PIL/NumPy raster frames (RGB & RGBA)."
    ),
    "presets": {k: v["description"] for k, v in PRESETS.items()},
    "quick_start": {
        "svg_finish": 'out_svg = crayon_finish.finish(inner_svg, 1280, 720, preset="battle_amber", seed=7)',
        "pil_finish": 'out_img = crayon_finish.finish_image(pil_img, preset="golden_twilight", seed=7)',
        "polymorphic": 'out = crayon_finish.finish(pil_img, preset="celestial_dawn", grain=0.45, wobble=1.5, seed=3)',
        "figure_anchor": 'cx, cy = crayon_finish.anchor(640, 360, 0.35, where="chest")',
    },
    "palette_guarantees": [
        "Runs crayon_grade.enforce_crayon_gamut_array after grain, wobble, ink, and vignette passes.",
        "Guarantees 0 pure black, 0 pure white, 0 neon RGB, and 0 cold cyan (175-205 deg, S>0.55) pixels.",
        "Deterministic output for any integer seed across repeated runs and frame sequences.",
    ],
    "safety": [
        "NaN and Inf values in arrays or numeric parameters are sanitized automatically.",
        "Preserves RGBA alpha channels cleanly without premultiplication halos.",
        "Works cleanly on any image resolution (including tiny 1x1 or non-standard aspect ratios).",
    ],
}


def _safe_float(val: Any, default: float, lo: float = 0.0, hi: float = 100.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    return max(lo, min(hi, f))


def _safe_seed(seed: Any, default: int = 1) -> int:
    try:
        if isinstance(seed, float) and not math.isfinite(seed):
            return default
        return int(seed) & 0x7FFFFFFF
    except (TypeError, ValueError):
        return default


def _hex_to_rgb01(hx: str) -> np.ndarray:
    h = (hx or "#f0d8a8").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        h = "f0d8a8"
    try:
        return np.array(
            [int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0],
            dtype=np.float32,
        )
    except ValueError:
        return np.array([0.94, 0.85, 0.66], dtype=np.float32)


def list_presets() -> List[str]:
    """Return available crayon finish preset names."""
    return cg.list_presets()


def get_preset(name: Optional[str] = None) -> Dict[str, Any]:
    """Return preset configuration dictionary."""
    return cg.get_preset(name)


def anchor(x: float, y: float, s: float, where: str = "chest") -> Tuple[float, float]:
    """Return design anchor (x, y) for a figure placed with place(x, y, s)."""
    dx, dy = _ANCH[where]
    fx = _safe_float(x, 0.0, -1e7, 1e7)
    fy = _safe_float(y, 0.0, -1e7, 1e7)
    fs = _safe_float(s, 1.0, -1e4, 1e4)
    return fx + dx * fs, fy + dy * fs


# ---------------------------------------------------------------------------
# 2. SVG WAX-CRAYON FINISH (BACKWARD-COMPATIBLE + PRESET-AWARE)
# ---------------------------------------------------------------------------

def finish_svg(
    svg: str,
    w: Union[int, float],
    h: Union[int, float],
    grain: Optional[float] = 0.5,
    wobble: Optional[float] = 3.0,
    seed: int = 1,
    tone: Optional[str] = None,
    vignette: Optional[float] = 0.28,
    ink: float = 0.0,
    stipple: float = 0.0,
    preset: str = DEFAULT_PRESET,
) -> str:
    """Apply warm crayon palette grading, SVG edge wobble, paper grain, and vignette."""
    cfg = cg.get_preset(preset)
    sd = _safe_seed(seed, 1)
    ww = _safe_float(w, 1280.0, 1.0, 16384.0)
    hh = _safe_float(h, 720.0, 1.0, 16384.0)
    gr_val = _safe_float(cfg["recommended_grain"] if grain is None else grain, 0.5, 0.0, 1.0)
    wb_val = _safe_float(cfg["recommended_wobble"] if wobble is None else wobble, 3.0, 0.0, 24.0)
    vg_val = _safe_float(cfg["recommended_vignette"] if vignette is None else vignette, 0.28, 0.0, 0.85)
    ink_val = _safe_float(ink, 0.0, 0.0, 2.0)
    stp_val = _safe_float(stipple, 0.0, 0.0, 1.0)
    paper_tone = cg.grade_hex(tone or cfg["paper_tone"], preset=preset)
    vig_col = cfg["shadow_hex"]

    graded_svg = cg.grade_svg(svg, preset=preset)
    u = f"cf{sd}"

    defs_parts = [
        f'<filter id="{u}w" x="-2%" y="-2%" width="104%" height="104%">'
        f'<feTurbulence type="fractalNoise" baseFrequency=".012 .016" numOctaves="2" seed="{sd}" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{wb_val:.2f}" xChannelSelector="R" yChannelSelector="G"/>'
        f"</filter>",
        f'<filter id="{u}g" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="{sd + 7}" result="t"/>'
        f'<feColorMatrix in="t" type="matrix" values="0 0 0 0 .35  0 0 0 0 .22  0 0 0 0 .14  0 0 0 2.4 -.95"/>'
        f"</filter>",
        f'<radialGradient id="{u}v" cx=".5" cy=".5" r=".78">'
        f'<stop offset=".55" stop-color="{vig_col}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{vig_col}" stop-opacity="{vg_val:.3f}"/>'
        f"</radialGradient>",
    ]

    if ink_val > 0.0:
        defs_parts.append(
            f'<filter id="{u}e" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
            f'<feColorMatrix in="SourceGraphic" type="matrix" '
            f'values=".33 .33 .33 0 0  .33 .33 .33 0 0  .33 .33 .33 0 0  0 0 0 1 0" result="l"/>'
            f'<feConvolveMatrix in="l" order="3" kernelMatrix="-1 -1 -1 -1 8 -1 -1 -1 -1" '
            f'divisor="1" bias="0" preserveAlpha="true" result="p"/>'
            f'<feConvolveMatrix in="l" order="3" kernelMatrix="1 1 1 1 -8 1 1 1 1" '
            f'divisor="1" bias="0" preserveAlpha="true" result="n"/>'
            f'<feComposite in="p" in2="n" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="e"/>'
            f'<feColorMatrix in="e" type="matrix" '
            f'values="0 0 0 0 .20  0 0 0 0 .12  0 0 0 0 .16  {ink_val * 9.0:.3f} 0 0 0 0"/>'
            f"</filter>"
        )

    if stp_val > 0.0:
        defs_parts.append(
            f'<filter id="{u}s" x="0" y="0" width="100%" height="100%">'
            f'<feTurbulence type="turbulence" baseFrequency="1.4" numOctaves="1" seed="{sd + 19}" result="st"/>'
            f'<feColorMatrix in="st" type="matrix" values="0 0 0 0 .42  0 0 0 0 .28  0 0 0 0 .18  0 0 0 3.2 -1.6"/>'
            f"</filter>"
        )

    defs = "<defs>" + "".join(defs_parts) + "</defs>"
    wobble_attr = f' filter="url(#{u}w)"' if wb_val > 0.0 else ""
    ink_use = f'<use href="#{u}b" xlink:href="#{u}b" filter="url(#{u}e)"/>' if ink_val > 0.0 else ""
    paper = f'<rect width="{ww:g}" height="{hh:g}" fill="{paper_tone}" opacity=".07" stroke="none"/>'
    gr = f'<rect width="{ww:g}" height="{hh:g}" filter="url(#{u}g)" opacity="{gr_val:.3f}" stroke="none"/>' if gr_val > 0.0 else ""
    st_rect = f'<rect width="{ww:g}" height="{hh:g}" filter="url(#{u}s)" opacity="{stp_val * 0.35:.3f}" stroke="none"/>' if stp_val > 0.0 else ""
    vg = f'<rect width="{ww:g}" height="{hh:g}" fill="url(#{u}v)" stroke="none"/>' if vg_val > 0.0 else ""

    open_match = re.match(
        r"^(\s*(?:<\?xml[^?]*\?>\s*)?<svg(?:\s[^>]*)?>)",
        graded_svg,
        flags=re.IGNORECASE | re.DOTALL,
    )
    close_idx = graded_svg.lower().rfind("</svg>")
    if open_match and close_idx >= open_match.end():
        open_tag = open_match.group(1)
        if ink_val > 0.0 and "xmlns:xlink" not in open_tag:
            open_tag = open_tag[:-1] + ' xmlns:xlink="http://www.w3.org/1999/xlink">'
        inner_svg = graded_svg[open_match.end():close_idx]
        close_tag = graded_svg[close_idx:]
        body = f'<g{wobble_attr}><g id="{u}b">{inner_svg}</g>{ink_use}</g>'
        return open_tag + defs + body + paper + gr + st_rect + vg + close_tag

    body = f'<g{wobble_attr}><g id="{u}b">{graded_svg}</g>{ink_use}</g>'
    return defs + body + paper + gr + st_rect + vg


# ---------------------------------------------------------------------------
# 3. FAST DETERMINISTIC RASTER WAX-CRAYON ENGINE (PIL / NUMPY)
# ---------------------------------------------------------------------------

def _smooth_noise_2d(h: int, w: int, cell_px: int, rng: np.random.Generator) -> np.ndarray:
    """Fast deterministic smooth 2D noise field in [-1, 1] using bilinear upsampling."""
    gh = max(2, int(math.ceil(h / max(1, cell_px))) + 1)
    gw = max(2, int(math.ceil(w / max(1, cell_px))) + 1)
    coarse = rng.uniform(0.0, 255.0, size=(gh, gw)).astype(np.uint8)
    up = Image.fromarray(coarse, mode="L").resize((w, h), resample=Image.Resampling.BILINEAR)
    return (np.asarray(up, dtype=np.float32) / 127.5) - 1.0


def _apply_wobble_bilinear(img_f: np.ndarray, wobble_px: float, rng: np.random.Generator) -> np.ndarray:
    """Apply subtle organic hand-drawn line boil displacement to (H, W, C) float32 array."""
    h, w = img_f.shape[:2]
    if wobble_px <= 0.01 or h < 3 or w < 3:
        return img_f

    cell = max(12, min(48, min(h, w) // 16 or 12))
    dx = _smooth_noise_2d(h, w, cell, rng) * wobble_px
    dy = _smooth_noise_2d(h, w, cell, rng) * wobble_px

    yy, xx = np.meshgrid(
        np.arange(h, dtype=np.float32),
        np.arange(w, dtype=np.float32),
        indexing="ij",
    )
    sx = np.clip(xx + dx, 0.0, float(w - 1))
    sy = np.clip(yy + dy, 0.0, float(h - 1))

    x0 = np.floor(sx).astype(np.int32)
    y0 = np.floor(sy).astype(np.int32)
    x1 = np.minimum(x0 + 1, w - 1)
    y1 = np.minimum(y0 + 1, h - 1)

    wx = (sx - x0)[..., None]
    wy = (sy - y0)[..., None]

    top = img_f[y0, x0] * (1.0 - wx) + img_f[y0, x1] * wx
    bot = img_f[y1, x0] * (1.0 - wx) + img_f[y1, x1] * wx
    return (top * (1.0 - wy) + bot * wy).astype(np.float32)


def _apply_sepia_ink_edges(rgb: np.ndarray, ink_strength: float, ink_col: np.ndarray) -> np.ndarray:
    """Accentuate high-contrast fill boundaries with warm sepia crayon linework."""
    h, w = rgb.shape[:2]
    if ink_strength <= 0.001 or h < 3 or w < 3:
        return rgb

    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    pad = np.pad(lum, 1, mode="edge")
    lap = np.abs(
        8.0 * pad[1:-1, 1:-1]
        - (
            pad[:-2, :-2] + pad[:-2, 1:-1] + pad[:-2, 2:]
            + pad[1:-1, :-2] + pad[1:-1, 2:]
            + pad[2:, :-2] + pad[2:, 1:-1] + pad[2:, 2:]
        )
    )
    edge = np.clip((lap - 0.14) * (1.6 * ink_strength), 0.0, 0.72)[..., None]
    return (rgb * (1.0 - edge) + ink_col * edge).astype(np.float32)


def finish_array(
    arr: np.ndarray,
    preset: str = DEFAULT_PRESET,
    grain: Optional[float] = None,
    wobble: Optional[float] = None,
    vignette: Optional[float] = None,
    ink: float = 0.0,
    stipple: float = 0.0,
    paper_tone: Optional[str] = None,
    grade_strength: float = 1.0,
    seed: int = 1,
) -> np.ndarray:
    """Apply full warm wax-crayon finish + grading to a NumPy array (RGB, RGBA, or 2D gray)."""
    cfg = cg.get_preset(preset)
    sd = _safe_seed(seed, 1)
    gr_val = _safe_float(cfg["recommended_grain"] if grain is None else grain, 0.45, 0.0, 1.0)
    wb_val = _safe_float(cfg["recommended_wobble"] if wobble is None else wobble, 1.6, 0.0, 16.0)
    vg_val = _safe_float(cfg["recommended_vignette"] if vignette is None else vignette, 0.24, 0.0, 0.85)
    ink_val = _safe_float(ink, 0.0, 0.0, 2.0)
    stp_val = _safe_float(stipple, 0.0, 0.0, 1.0)
    g_str = _safe_float(grade_strength, 1.0, 0.0, 1.0)

    raw = np.asarray(arr)
    is_float_in = np.issubdtype(raw.dtype, np.floating)

    if raw.ndim == 2:
        g = np.nan_to_num(raw.astype(np.float32), nan=0.0, posinf=1.0, neginf=0.0)
        if not is_float_in:
            g = g / 255.0
        rgb = np.stack([g, g, g], axis=-1)
        alpha = None
        was_gray = True
    elif raw.ndim == 3 and raw.shape[2] in (3, 4):
        f = np.nan_to_num(raw.astype(np.float32), nan=0.0, posinf=255.0 if not is_float_in else 1.0, neginf=0.0)
        if not is_float_in:
            f = f / 255.0
        rgb = np.clip(f[..., :3], 0.0, 1.0)
        alpha = np.clip(f[..., 3:4], 0.0, 1.0) if raw.shape[2] == 4 else None
        was_gray = False
    else:
        raise ValueError(f"Expected 2D or 3D RGB/RGBA array, got shape {raw.shape}")

    h, w = rgb.shape[:2]
    if h == 0 or w == 0:
        return raw.copy()

    rng = np.random.Generator(np.random.PCG64(sd))

    # 1. Warm wax-crayon color grade
    rgb = cg.grade_array(rgb, preset=preset, strength=g_str, seed=sd)

    # 2. Organic hand-drawn line wobble (RGB and alpha displaced together if RGBA)
    if wb_val > 0.01 and h >= 3 and w >= 3:
        if alpha is not None:
            combined = np.concatenate([rgb, alpha], axis=-1)
            combined = _apply_wobble_bilinear(combined, wb_val, rng)
            rgb = combined[..., :3]
            alpha = np.clip(combined[..., 3:4], 0.0, 1.0)
        else:
            rgb = _apply_wobble_bilinear(rgb, wb_val, rng)

    # 3. Optional sepia-ink edge accent
    if ink_val > 0.0:
        ink_col = _hex_to_rgb01(cfg["shadow_hex"])
        rgb = _apply_sepia_ink_edges(rgb, ink_val, ink_col)

    # 4. Warm parchment wash
    p_col = _hex_to_rgb01(cg.grade_hex(paper_tone or cfg["paper_tone"], preset=preset))
    rgb = rgb * 0.94 + p_col * 0.06

    # 5. Dual-scale cold-press waxy paper grain + soft fibers
    if gr_val > 0.0:
        fine_tooth = rng.normal(0.0, 1.0, size=(h, w)).astype(np.float32)
        fine_tooth = np.clip(fine_tooth, -2.5, 2.5) / 2.5
        coarse_tooth = _smooth_noise_2d(h, w, max(2, min(8, min(h, w) // 64 or 3)), rng)

        # Subtle horizontal + vertical cold-press paper fibers
        row_fib = rng.normal(0.0, 0.35, size=(h, 1)).astype(np.float32)
        col_fib = rng.normal(0.0, 0.25, size=(1, w)).astype(np.float32)
        fiber = np.clip(row_fib + col_fib, -1.0, 1.0)

        tooth = (0.52 * fine_tooth + 0.34 * coarse_tooth + 0.14 * fiber)[..., None]

        # Warm sepia-tinted paper texture (bright crests pull toward parchment, troughs toward ochre-sepia)
        grain_amp = 0.095 * gr_val
        warm_grain_tint = np.array([1.00, 0.94, 0.84], dtype=np.float32)
        rgb = np.clip(rgb + tooth * grain_amp * warm_grain_tint, 0.0, 1.0)

    # 6. Optional crayon wax stipple speckles
    if stp_val > 0.0:
        sp = rng.random(size=(h, w), dtype=np.float32)
        speck_mask = (sp > (1.0 - 0.06 * stp_val)).astype(np.float32)[..., None]
        rgb = rgb * (1.0 - 0.18 * speck_mask) + p_col * (0.18 * speck_mask)

    # 7. Soft warm sepia-plum radial vignette
    if vg_val > 0.0 and h >= 2 and w >= 2:
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        r2 = xx * xx + yy * yy
        v_mask = np.clip((np.sqrt(r2) - 0.58) / 0.85, 0.0, 1.0) ** 1.6
        v_mask = (v_mask * vg_val)[..., None]
        vig_col = _hex_to_rgb01(cfg["shadow_hex"])
        rgb = rgb * (1.0 - v_mask) + vig_col * v_mask

    # 8. Final strict Shin-chan warm crayon gamut guard (0 pure black/white/neon/cold cyan)
    safe_rgb = cg.enforce_crayon_gamut_array(rgb, preset=preset)

    if was_gray:
        out_f = (0.299 * safe_rgb[..., 0] + 0.587 * safe_rgb[..., 1] + 0.114 * safe_rgb[..., 2]).astype(np.float32)
    elif alpha is not None:
        out_f = np.concatenate([safe_rgb, alpha], axis=-1).astype(np.float32)
    else:
        out_f = safe_rgb

    if is_float_in:
        return out_f
    return np.clip(np.rint(out_f * 255.0), 0, 255).astype(np.uint8)


def finish_image(
    image: Image.Image,
    preset: str = DEFAULT_PRESET,
    grain: Optional[float] = None,
    wobble: Optional[float] = None,
    vignette: Optional[float] = None,
    ink: float = 0.0,
    stipple: float = 0.0,
    paper_tone: Optional[str] = None,
    grade_strength: float = 1.0,
    seed: int = 1,
) -> Image.Image:
    """Apply full warm wax-crayon finish + grading to a PIL Image (preserves RGB/RGBA mode & alpha)."""
    if not isinstance(image, Image.Image):
        raise TypeError(f"finish_image expects PIL.Image.Image, got {type(image).__name__}")

    orig_mode = image.mode
    has_alpha = orig_mode in ("RGBA", "LA", "PA") or (orig_mode == "P" and "transparency" in image.info)
    work_mode = "RGBA" if has_alpha else "RGB"
    work = image.convert(work_mode)

    arr = np.asarray(work, dtype=np.uint8)
    out_arr = finish_array(
        arr,
        preset=preset,
        grain=grain,
        wobble=wobble,
        vignette=vignette,
        ink=ink,
        stipple=stipple,
        paper_tone=paper_tone,
        grade_strength=grade_strength,
        seed=seed,
    )
    return Image.fromarray(out_arr, mode=work_mode)


def finish(
    svg_or_image: Union[str, Image.Image, np.ndarray],
    w: Optional[Union[int, float]] = None,
    h: Optional[Union[int, float]] = None,
    grain: Optional[float] = 0.5,
    wobble: Optional[float] = 3.0,
    seed: int = 1,
    tone: Optional[str] = "#f0d8a8",
    vignette: Optional[float] = 0.28,
    ink: float = 0.0,
    stipple: float = 0.0,
    preset: str = DEFAULT_PRESET,
    grade_strength: float = 1.0,
) -> Union[str, Image.Image, np.ndarray]:
    """Polymorphic wax-crayon finish entry point.

    - If given an SVG string, behaves identically to v2.21.0 finish(svg, w, h, ...) with preset support.
    - If given a PIL Image or NumPy array, runs the fast deterministic raster finish pipeline.
    """
    if isinstance(svg_or_image, str):
        return finish_svg(
            svg_or_image,
            w=1280 if w is None else w,
            h=720 if h is None else h,
            grain=grain,
            wobble=wobble,
            seed=seed,
            tone=tone,
            vignette=vignette,
            ink=ink,
            stipple=stipple,
            preset=preset,
        )
    if isinstance(svg_or_image, Image.Image):
        return finish_image(
            svg_or_image,
            preset=preset,
            grain=grain,
            wobble=wobble,
            vignette=vignette,
            ink=ink,
            stipple=stipple,
            paper_tone=tone,
            grade_strength=grade_strength,
            seed=seed,
        )
    if isinstance(svg_or_image, np.ndarray):
        return finish_array(
            svg_or_image,
            preset=preset,
            grain=grain,
            wobble=wobble,
            vignette=vignette,
            ink=ink,
            stipple=stipple,
            paper_tone=tone,
            grade_strength=grade_strength,
            seed=seed,
        )
    raise TypeError(f"Unsupported target type for crayon_finish.finish: {type(svg_or_image).__name__}")


__all__ = [
    "__version__",
    "DEFAULT_PRESET",
    "PRESETS",
    "USAGE_NOTES",
    "list_presets",
    "get_preset",
    "anchor",
    "finish_svg",
    "finish_array",
    "finish_image",
    "finish",
]
