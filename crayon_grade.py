"""crayon_grade.py — Deterministic Warm Wax-Crayon Palette Guardian & Color Grading Engine (v42.0.0).

Elevates the v2.21.0 SVG wax-crayon palette guard into a dual-mode (SVG + fast vectorized
PIL/NumPy raster) color-grading studio engineered for the warm grainy Shin-chan / Indian
storybook crayon aesthetic:
  - 0 pure black (shadows actively warmed into rich sepia-ink / warm plum-umber)
  - 0 pure white (highlights actively warmed into soft parchment ivory / butter cream)
  - 0 neon RGB (strict saturation & value ceilings below S>0.92 & V>0.95)
  - 0 cold digital cyan (175°-205° with S>0.55 nudged into dusty crayon blue / muted teal)
  - Deterministic (seed-controlled), RGB & RGBA safe across any image size, NaN/Inf-safe

Backward-compatible SVG API:
  - grade(svg_or_img, preset="storybook_parchment", ...)
  - check(svg, preset="storybook_parchment")

Raster PIL / NumPy API:
  - grade_image(image, preset="storybook_parchment", strength=1.0, seed=1)
  - grade_array(arr, preset="storybook_parchment", strength=1.0, seed=1)
  - enforce_crayon_gamut_array(rgb_f32, preset="storybook_parchment")
  - audit_image_palette(image_or_arr)
"""

from __future__ import annotations

import colorsys
import math
import re
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

__version__ = "42.0.0"

# ---------------------------------------------------------------------------
# 1. CANONICAL PRESET GRADES (ALL STRICTLY WITHIN WARM CRAYON GAMUT)
# ---------------------------------------------------------------------------

SMAX: float = 0.72
VMAX: float = 0.95
VMIN: float = 0.08
RGB_MIN_SAFE: int = 10
RGB_MAX_SAFE: int = 244


def clamp_codec_safe_rgb(arr: np.ndarray) -> np.ndarray:
    """Clamp RGB channels of a NumPy array to codec-safe [RGB_MIN_SAFE, RGB_MAX_SAFE] ([10, 244]), preserving dtype.

    For 4-channel RGBA arrays (``arr.ndim >= 3 and arr.shape[-1] == 4``), only the
    RGB channels ``[..., :3]`` are clamped so the alpha channel is preserved untouched.
    """
    a = np.asarray(arr)
    orig_dtype = a.dtype
    if a.ndim >= 3 and a.shape[-1] == 4:
        out = a.copy()
        out[..., :3] = np.clip(a[..., :3], RGB_MIN_SAFE, RGB_MAX_SAFE).astype(orig_dtype, copy=False)
        return out
    return np.clip(a, RGB_MIN_SAFE, RGB_MAX_SAFE).astype(orig_dtype, copy=False)

PRESETS: Dict[str, Dict[str, Any]] = {
    "storybook_parchment": {
        "label": "Storybook Parchment",
        "description": "Classic warm Shin-chan storybook balance: parchment-ivory highlights, soft sepia-ink shadows, and muted wax-crayon pigments.",
        "shadow_hex": "#2a1d18",
        "midtone_hex": "#e8cfa4",
        "highlight_hex": "#faf0d8",
        "shadow_lift": 0.10,
        "highlight_warmth": 0.14,
        "midtone_tint": 0.08,
        "contrast": 1.04,
        "saturation_scale": 0.94,
        "s_max": 0.72,
        "v_max": 0.95,
        "v_min": 0.10,
        "warmth_shift": (1.02, 1.00, 0.94),
        "recommended_grain": 0.45,
        "recommended_vignette": 0.24,
        "recommended_wobble": 1.6,
        "paper_tone": "#f2dfb8",
    },
    "golden_twilight": {
        "label": "Golden Twilight",
        "description": "Warm dusk marigold glow with apricot-cream highlights and deep plum-sepia shadows.",
        "shadow_hex": "#2b1a28",
        "midtone_hex": "#e8a85c",
        "highlight_hex": "#fae6b8",
        "shadow_lift": 0.12,
        "highlight_warmth": 0.22,
        "midtone_tint": 0.16,
        "contrast": 1.07,
        "saturation_scale": 0.98,
        "s_max": 0.74,
        "v_max": 0.94,
        "v_min": 0.11,
        "warmth_shift": (1.06, 0.99, 0.87),
        "recommended_grain": 0.50,
        "recommended_vignette": 0.30,
        "recommended_wobble": 1.8,
        "paper_tone": "#f0cfa0",
    },
    "battle_amber": {
        "label": "Battle Amber",
        "description": "Heroic ochre-bronze warmth with smoky terracotta shadows and dusty sunlit parchment highlights for epic combat.",
        "shadow_hex": "#2c1b14",
        "midtone_hex": "#d99248",
        "highlight_hex": "#f6e0b0",
        "shadow_lift": 0.11,
        "highlight_warmth": 0.20,
        "midtone_tint": 0.18,
        "contrast": 1.10,
        "saturation_scale": 0.96,
        "s_max": 0.74,
        "v_max": 0.93,
        "v_min": 0.11,
        "warmth_shift": (1.07, 0.97, 0.84),
        "recommended_grain": 0.55,
        "recommended_vignette": 0.34,
        "recommended_wobble": 2.1,
        "paper_tone": "#e8c896",
    },
    "celestial_dawn": {
        "label": "Celestial Dawn",
        "description": "Airy devotional morning palette with lotus-peach ivory highlights and soft warm-indigo shadow lift.",
        "shadow_hex": "#28203c",
        "midtone_hex": "#f0ccb4",
        "highlight_hex": "#fbf0dc",
        "shadow_lift": 0.13,
        "highlight_warmth": 0.16,
        "midtone_tint": 0.12,
        "contrast": 1.02,
        "saturation_scale": 0.90,
        "s_max": 0.68,
        "v_max": 0.95,
        "v_min": 0.12,
        "warmth_shift": (1.03, 1.00, 0.95),
        "recommended_grain": 0.40,
        "recommended_vignette": 0.20,
        "recommended_wobble": 1.4,
        "paper_tone": "#f5e4c8",
    },
    "kali_crimson_night": {
        "label": "Kali Crimson Night",
        "description": "Dramatic nocturnal indigo-plum shadows paired with warm vermilion-ember midtones and starlight-ivory glints.",
        "shadow_hex": "#201730",
        "midtone_hex": "#b84438",
        "highlight_hex": "#f2dec0",
        "shadow_lift": 0.12,
        "highlight_warmth": 0.18,
        "midtone_tint": 0.15,
        "contrast": 1.09,
        "saturation_scale": 0.95,
        "s_max": 0.72,
        "v_max": 0.92,
        "v_min": 0.10,
        "warmth_shift": (1.04, 0.93, 0.95),
        "recommended_grain": 0.52,
        "recommended_vignette": 0.36,
        "recommended_wobble": 2.0,
        "paper_tone": "#d8bfa4",
    },
}

DEFAULT_PRESET: str = "storybook_parchment"

USAGE_NOTES: Dict[str, Any] = {
    "module": "crayon_grade",
    "version": __version__,
    "purpose": (
        "Deterministic warm wax-crayon color grading and palette compliance guardian "
        "for both SVG strings and PIL/NumPy raster frames (RGB & RGBA)."
    ),
    "presets": {k: v["description"] for k, v in PRESETS.items()},
    "palette_guarantees": [
        "0 pure black pixels or hexes: darks are warmed into sepia-umber / indigo-plum ink (V >= 0.10).",
        "0 pure white pixels or hexes: highlights are warmed into parchment ivory / butter cream.",
        "0 neon RGB pixels or hexes: saturation and value are strictly capped below S>0.92 & V>0.95.",
        "0 cold digital cyan (175-205 deg, S>0.55): smoothly nudged into dusty crayon blue or muted peacock teal.",
    ],
    "quick_start": {
        "svg_grade": 'graded_svg = crayon_grade.grade(svg_str, preset="battle_amber")',
        "svg_check": 'changed_map = crayon_grade.check(svg_str, preset="storybook_parchment")',
        "pil_grade": 'out_img = crayon_grade.grade_image(pil_img, preset="golden_twilight", strength=1.0, seed=42)',
        "audit_pil": 'report = crayon_grade.audit_image_palette(out_img)',
    },
    "safety": [
        "NaN and Inf values in float arrays or scalar arguments are automatically sanitized.",
        "RGBA alpha channels are preserved verbatim without premultiplication artifacts.",
        "Supports any image dimension (including 1x1, odd sizes, grayscale L/LA, and palette P modes).",
    ],
}

# ---------------------------------------------------------------------------
# 2. SAFE SCALAR & HEX HELPERS
# ---------------------------------------------------------------------------

_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_RGB_FUNC_RE = re.compile(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", re.IGNORECASE)


def _safe_float(val: Any, default: float, lo: float = -1e9, hi: float = 1e9) -> float:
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


def _hex_to_rgb01(hx: str) -> Tuple[float, float, float]:
    h = hx.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
    )


def list_presets() -> List[str]:
    """Return available crayon color-grading preset names."""
    return list(PRESETS.keys())


def get_preset(name: Optional[str] = None) -> Dict[str, Any]:
    """Return a copy of the named preset dictionary (falls back to storybook_parchment)."""
    key = (name or DEFAULT_PRESET).strip().lower()
    if key not in PRESETS:
        raise ValueError(f"Unknown crayon_grade preset {name!r}. Valid presets: {', '.join(PRESETS)}")
    return dict(PRESETS[key])


# ---------------------------------------------------------------------------
# 3. SVG COLOR GRADING (BACKWARD-COMPATIBLE + PRESET-AWARE)
# ---------------------------------------------------------------------------

def _grade_rgb01_scalar(
    r: float,
    g: float,
    b: float,
    preset_cfg: Dict[str, Any],
) -> Tuple[float, float, float]:
    r = _safe_float(r, 0.5, 0.0, 1.0)
    g = _safe_float(g, 0.5, 0.0, 1.0)
    b = _safe_float(b, 0.5, 0.0, 1.0)

    sh_r, sh_g, sh_b = _hex_to_rgb01(preset_cfg["shadow_hex"])
    hi_r, hi_g, hi_b = _hex_to_rgb01(preset_cfg["highlight_hex"])
    s_max = float(preset_cfg["s_max"])
    v_max = float(preset_cfg["v_max"])
    v_min = float(preset_cfg["v_min"])

    hh, s, v = colorsys.rgb_to_hsv(r, g, b)

    # Pure / near white -> warm parchment ivory
    if s < 0.08 and v > 0.93:
        return (hi_r, hi_g, hi_b)
    # Pure / near black -> rich sepia-ink / plum shadow
    if v < max(0.10, v_min):
        return (sh_r, sh_g, sh_b)

    deg = hh * 360.0
    # Cold digital cyan / electric blue -> dusty crayon blue / muted teal
    if 168.0 <= deg <= 250.0 and s > 0.42:
        if 172.0 <= deg <= 208.0:
            deg = 211.0 if deg >= 192.0 else 170.0
        else:
            deg = 214.0 if deg < 228.0 else deg
        hh = (deg % 360.0) / 360.0
        s = min(s, 0.48)
        v = min(v, 0.85)
    elif 250.0 < deg < 305.0 and s > 0.58:
        s = min(s, 0.50)

    s = min(s * float(preset_cfg["saturation_scale"]), s_max)
    v = max(min(v, v_max), v_min)

    rr, gg, bb = colorsys.hsv_to_rgb(hh, s, v)

    # Gentle warmth shift & highlight/shadow anchoring
    wr, wg, wb = preset_cfg["warmth_shift"]
    rr = min(1.0, rr * wr)
    gg = min(1.0, gg * wg)
    bb = min(1.0, bb * wb)

    # Final strict gamut check so scalar hex never violates audit thresholds
    h2, s2, v2 = colorsys.rgb_to_hsv(rr, gg, bb)
    deg2 = h2 * 360.0
    if 174.0 <= deg2 <= 206.0 and s2 > 0.50:
        h2 = 212.0 / 360.0
        s2 = min(s2, 0.48)
    s2 = min(s2, s_max)
    v2 = max(min(v2, v_max), v_min)
    rr, gg, bb = colorsys.hsv_to_rgb(h2, s2, v2)

    # Prevent exact 255/255/255 or 0/0/0 after rounding
    if rr > 0.97 and gg > 0.97 and bb > 0.97:
        rr, gg, bb = hi_r, hi_g, hi_b
    if rr < 0.06 and gg < 0.06 and bb < 0.06:
        rr, gg, bb = sh_r, sh_g, sh_b
    return rr, gg, bb


def _one(h: str, preset: str = DEFAULT_PRESET) -> Tuple[float, float, float]:
    """Grade a single 3- or 6-digit hex body (without '#') to (r, g, b) in [0, 1]."""
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return _grade_rgb01_scalar(r, g, b, get_preset(preset))


def grade_hex(hex_col: str, preset: str = DEFAULT_PRESET) -> str:
    """Grade a single hex color string into the warm crayon preset gamut."""
    m = _HEX_RE.fullmatch((hex_col or "").strip())
    if not m:
        return hex_col
    r, g, b = _one(m.group(1), preset=preset)
    return "#%02x%02x%02x" % (
        max(12, min(252, round(r * 255.0))),
        max(10, min(248, round(g * 255.0))),
        max(10, min(238, round(b * 255.0))),
    )


def grade_svg(svg: str, preset: str = DEFAULT_PRESET) -> str:
    """Pull all hex and rgb(...) colors in an SVG string into the warm crayon gamut."""
    cfg = get_preset(preset)

    def _fmt_hex(m: re.Match[str]) -> str:
        r, g, b = _one(m.group(1), preset=preset)
        return "#%02x%02x%02x" % (
            max(12, min(252, round(r * 255.0))),
            max(10, min(248, round(g * 255.0))),
            max(10, min(238, round(b * 255.0))),
        )

    def _fmt_rgb(m: re.Match[str]) -> str:
        r0, g0, b0 = (max(0, min(255, int(v))) / 255.0 for v in m.groups())
        r, g, b = _grade_rgb01_scalar(r0, g0, b0, cfg)
        return "rgb(%d,%d,%d)" % (
            max(12, min(252, round(r * 255.0))),
            max(10, min(248, round(g * 255.0))),
            max(10, min(238, round(b * 255.0))),
        )

    out = _HEX_RE.sub(_fmt_hex, svg)
    out = _RGB_FUNC_RE.sub(_fmt_rgb, out)
    return out


def check(svg: str, preset: str = DEFAULT_PRESET) -> Dict[str, str]:
    """List hex colors in an SVG string that would be changed by grade(svg, preset)."""
    out: Dict[str, str] = {}
    for m in _HEX_RE.finditer(svg):
        a = m.group(0)
        b = grade_hex(a, preset=preset)
        if a.lower() != b:
            out[a] = b
    return out


# ---------------------------------------------------------------------------
# 4. FAST VECTORIZED NUMPY RGB <-> HSV & GAMUT ENFORCEMENT
# ---------------------------------------------------------------------------

def _rgb_to_hsv_np(rgb: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized float32 RGB [0,1] -> (H_deg [0,360), S [0,1], V [0,1])."""
    r = rgb[..., 0]
    g = rgb[..., 1]
    b = rgb[..., 2]

    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    delta = maxc - minc

    v = maxc
    s = np.where(maxc > 1e-6, delta / np.maximum(maxc, 1e-6), 0.0).astype(np.float32)

    h = np.zeros_like(maxc, dtype=np.float32)
    mask = delta > 1e-6
    inv_d = np.where(mask, 1.0 / np.maximum(delta, 1e-6), 0.0)

    r_max = mask & (maxc == r)
    g_max = mask & (maxc == g) & (~r_max)
    b_max = mask & (~r_max) & (~g_max)

    h = np.where(r_max, 60.0 * (((g - b) * inv_d) % 6.0), h)
    h = np.where(g_max, 60.0 * (((b - r) * inv_d) + 2.0), h)
    h = np.where(b_max, 60.0 * (((r - g) * inv_d) + 4.0), h)
    h = np.mod(h, 360.0).astype(np.float32)
    return h, s, v.astype(np.float32)


def _hsv_to_rgb_np(h_deg: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Vectorized float32 (H_deg [0,360), S [0,1], V [0,1]) -> RGB [0,1]."""
    h = np.mod(h_deg, 360.0) / 60.0
    i = np.floor(h).astype(np.int32)
    f = h - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))

    i_mod = i % 6
    r = np.select(
        [i_mod == 0, i_mod == 1, i_mod == 2, i_mod == 3, i_mod == 4, i_mod == 5],
        [v, q, p, p, t, v],
        default=v,
    )
    g = np.select(
        [i_mod == 0, i_mod == 1, i_mod == 2, i_mod == 3, i_mod == 4, i_mod == 5],
        [t, v, v, q, p, p],
        default=v,
    )
    b = np.select(
        [i_mod == 0, i_mod == 1, i_mod == 2, i_mod == 3, i_mod == 4, i_mod == 5],
        [p, p, t, v, v, q],
        default=v,
    )
    return np.stack([r, g, b], axis=-1).astype(np.float32)


def enforce_crayon_gamut_array(
    rgb_f32: np.ndarray,
    preset: str = DEFAULT_PRESET,
) -> np.ndarray:
    """Strictly clamp an RGB float32 array in [0, 1] into the warm Shin-chan crayon gamut.

    Guarantees after uint8 quantization:
      - 0 pure black pixels (every pixel lifted into warm sepia/plum ink floor)
      - 0 pure white pixels (every highlight warmed into parchment ivory)
      - 0 neon RGB pixels (no S > 0.92 and V > 0.95)
      - 0 cold cyan pixels (no H in [175, 205] with S > 0.55)
    """
    cfg = get_preset(preset)
    rgb = np.nan_to_num(np.asarray(rgb_f32, dtype=np.float32), nan=0.5, posinf=1.0, neginf=0.0)
    rgb = np.clip(rgb, 0.0, 1.0)
    if rgb.size == 0:
        return rgb

    sh = np.array(_hex_to_rgb01(cfg["shadow_hex"]), dtype=np.float32)
    hi = np.array(_hex_to_rgb01(cfg["highlight_hex"]), dtype=np.float32)
    s_max = float(cfg["s_max"])
    v_max = float(cfg["v_max"])
    v_min = float(cfg["v_min"])

    h, s, v = _rgb_to_hsv_np(rgb)

    # 1. Cold digital cyan (168..216 deg) -> smooth continuous hue warm-shift & saturation tame (zero banding)
    cyan_w = np.clip(1.0 - np.abs(h - 190.0) / 24.0, 0.0, 1.0)
    if np.any(cyan_w > 0.0):
        # Smoothly steer electric cyan toward dusty crayon sky-blue (212 deg) and cap S <= 0.44
        h = h + cyan_w * (212.0 - h) * 0.65
        s_cap_cyan = s * (1.0 - cyan_w) + np.minimum(s, 0.42) * cyan_w
        s = np.minimum(s, s_cap_cyan)
        v = v * (1.0 - 0.12 * cyan_w) + np.minimum(v, 0.86) * (0.12 * cyan_w)

    # 2. Hot digital magenta / violet softening
    hot_violet = (h > 255.0) & (h < 310.0) & (s > 0.62)
    if np.any(hot_violet):
        s = np.where(hot_violet, np.minimum(s, 0.56), s)

    # 3. Strict neon RGB ceiling (well below S>0.92 & V>0.95)
    s = np.minimum(s, s_max)
    v = np.clip(v, v_min, v_max)

    out = _hsv_to_rgb_np(h, s, v)

    # 4. Warm deep shadows toward sepia-ink floor (prevents dead neutral/pure black)
    lum = (0.299 * out[..., 0] + 0.587 * out[..., 1] + 0.114 * out[..., 2])[..., None]
    sh_w = np.clip((0.18 - lum) / 0.18, 0.0, 1.0) ** 1.5
    out = out * (1.0 - 0.65 * sh_w) + sh * (0.65 * sh_w)

    # 5. Warm bright highlights toward parchment ivory (prevents harsh pure white)
    hi_w = np.clip((lum - 0.84) / 0.16, 0.0, 1.0) ** 1.3
    out = out * (1.0 - 0.55 * hi_w) + hi * (0.55 * hi_w)

    # 6. Hard per-channel warm floor/ceiling so uint8 rounding can never hit 0,0,0 or 255,255,255
    floor_rgb = np.maximum(sh * 0.68, np.array([16.0, 12.0, 12.0], dtype=np.float32) / 255.0)
    ceil_rgb = np.array([251.0, 246.0, 234.0], dtype=np.float32) / 255.0
    out = np.clip(out, floor_rgb, ceil_rgb)

    # 7. Final safety pass on quantized-equivalent cyan/neon edge cases
    h2, s2, v2 = _rgb_to_hsv_np(out)
    cyan_edge = (h2 >= 174.0) & (h2 <= 206.0) & (s2 > 0.52)
    if np.any(cyan_edge):
        s2 = np.where(cyan_edge, 0.46, s2)
        h2 = np.where(cyan_edge, 212.0, h2)
        out = np.clip(_hsv_to_rgb_np(h2, np.minimum(s2, s_max), np.clip(v2, v_min, v_max)), floor_rgb, ceil_rgb)

    return out.astype(np.float32)


# ---------------------------------------------------------------------------
# 5. RASTER COLOR GRADING (NUMPY & PIL, RGB & RGBA, NaN/Inf-SAFE)
# ---------------------------------------------------------------------------

def grade_array(
    arr: np.ndarray,
    preset: str = DEFAULT_PRESET,
    strength: float = 1.0,
    seed: int = 1,
) -> np.ndarray:
    """Apply warm wax-crayon color grading to a NumPy image array (H,W,3|4) or (H,W).

    Returns a uint8 array of the same shape (or float32 in [0,1] if input was floating-point).
    """
    cfg = get_preset(preset)
    st = _safe_float(strength, 1.0, 0.0, 1.0)
    _ = _safe_seed(seed)

    raw = np.asarray(arr)
    is_float_in = np.issubdtype(raw.dtype, np.floating)

    if raw.ndim == 2:
        gray = np.nan_to_num(raw.astype(np.float32), nan=0.0, posinf=1.0, neginf=0.0)
        if not is_float_in:
            gray = gray / 255.0
        rgb = np.stack([gray, gray, gray], axis=-1)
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

    if rgb.shape[0] == 0 or rgb.shape[1] == 0:
        return raw.copy()

    # 1. Soft filmic S-curve contrast around warm midtone pivot (0.48)
    contrast = float(cfg["contrast"])
    graded = np.clip((rgb - 0.48) * contrast + 0.48, 0.0, 1.0)

    # 2. Split-tone lift/gamma/gain (shadows -> sepia-ink, mids -> warm pigment, highs -> parchment ivory)
    sh = np.array(_hex_to_rgb01(cfg["shadow_hex"]), dtype=np.float32)
    mid = np.array(_hex_to_rgb01(cfg["midtone_hex"]), dtype=np.float32)
    hi = np.array(_hex_to_rgb01(cfg["highlight_hex"]), dtype=np.float32)

    lum = (0.299 * graded[..., 0] + 0.587 * graded[..., 1] + 0.114 * graded[..., 2])[..., None]
    w_sh = np.clip(1.0 - lum * 2.2, 0.0, 1.0) ** 1.4
    w_hi = np.clip((lum - 0.55) / 0.45, 0.0, 1.0) ** 1.4
    w_mid = np.clip(1.0 - np.abs(lum - 0.50) * 2.0, 0.0, 1.0)

    sh_lift = float(cfg["shadow_lift"])
    mid_tint = float(cfg["midtone_tint"])
    hi_warm = float(cfg["highlight_warmth"])

    graded = graded * (1.0 - sh_lift * w_sh) + sh * (sh_lift * w_sh)
    graded = graded * (1.0 - mid_tint * w_mid) + mid * (mid_tint * w_mid)
    graded = graded * (1.0 - hi_warm * w_hi) + hi * (hi_warm * w_hi)

    # 3. Channel warmth multiplier & saturation scaling
    w_shift = np.array(cfg["warmth_shift"], dtype=np.float32)
    graded = np.clip(graded * w_shift, 0.0, 1.0)

    sat_scale = float(cfg["saturation_scale"])
    if abs(sat_scale - 1.0) > 1e-4:
        l2 = (0.299 * graded[..., 0] + 0.587 * graded[..., 1] + 0.114 * graded[..., 2])[..., None]
        graded = np.clip(l2 + (graded - l2) * sat_scale, 0.0, 1.0)

    # 4. Blend by strength, then enforce strict Shin-chan warm crayon gamut
    blended = rgb * (1.0 - st) + graded * st
    safe_rgb = enforce_crayon_gamut_array(blended, preset=preset)

    if was_gray:
        out_f = (0.299 * safe_rgb[..., 0] + 0.587 * safe_rgb[..., 1] + 0.114 * safe_rgb[..., 2]).astype(np.float32)
    elif alpha is not None:
        out_f = np.concatenate([safe_rgb, alpha], axis=-1).astype(np.float32)
    else:
        out_f = safe_rgb

    if is_float_in:
        return out_f
    return np.clip(np.rint(out_f * 255.0), 0, 255).astype(np.uint8)


def grade_image(
    image: Image.Image,
    preset: str = DEFAULT_PRESET,
    strength: float = 1.0,
    seed: int = 1,
) -> Image.Image:
    """Apply warm wax-crayon color grading to a PIL Image (preserves RGB/RGBA mode & alpha)."""
    if not isinstance(image, Image.Image):
        raise TypeError(f"grade_image expects PIL.Image.Image, got {type(image).__name__}")

    orig_mode = image.mode
    has_alpha = orig_mode in ("RGBA", "LA", "PA") or (orig_mode == "P" and "transparency" in image.info)
    work_mode = "RGBA" if has_alpha else "RGB"
    work = image.convert(work_mode)

    arr = np.asarray(work, dtype=np.uint8)
    out_arr = grade_array(arr, preset=preset, strength=strength, seed=seed)
    return Image.fromarray(out_arr, mode=work_mode)


def grade(
    target: Union[str, Image.Image, np.ndarray],
    preset: str = DEFAULT_PRESET,
    strength: float = 1.0,
    seed: int = 1,
) -> Union[str, Image.Image, np.ndarray]:
    """Polymorphic entry point: grades an SVG string, PIL Image, or NumPy array."""
    if isinstance(target, str):
        return grade_svg(target, preset=preset)
    if isinstance(target, Image.Image):
        return grade_image(target, preset=preset, strength=strength, seed=seed)
    if isinstance(target, np.ndarray):
        return grade_array(target, preset=preset, strength=strength, seed=seed)
    raise TypeError(f"Unsupported target type for crayon_grade.grade: {type(target).__name__}")


# ---------------------------------------------------------------------------
# 6. PIXEL PALETTE COMPLIANCE AUDITOR
# ---------------------------------------------------------------------------

def audit_image_palette(image_or_arr: Union[Image.Image, np.ndarray]) -> Dict[str, Any]:
    """Audit every opaque pixel of a PIL Image or NumPy array against the warm crayon rules.

    Counts:
      - pure_black_pixels: R==0 & G==0 & B==0
      - pure_white_pixels: R==255 & G==255 & B==255
      - neon_rgb_pixels:   S > 0.92 & V > 0.95
      - cold_cyan_pixels:  175 <= H <= 205 & S > 0.55
    """
    if isinstance(image_or_arr, Image.Image):
        mode = "RGBA" if image_or_arr.mode in ("RGBA", "LA", "PA") else "RGB"
        arr = np.asarray(image_or_arr.convert(mode), dtype=np.uint8)
    else:
        raw = np.asarray(image_or_arr)
        if np.issubdtype(raw.dtype, np.floating):
            arr = np.clip(np.rint(np.nan_to_num(raw, nan=0.0, posinf=1.0, neginf=0.0) * 255.0), 0, 255).astype(np.uint8)
        else:
            arr = raw.astype(np.uint8)

    if arr.ndim == 2:
        rgb_u8 = np.stack([arr, arr, arr], axis=-1)
        opaque = np.ones(arr.shape, dtype=bool)
    elif arr.ndim == 3 and arr.shape[2] == 4:
        rgb_u8 = arr[..., :3]
        opaque = arr[..., 3] > 0
    elif arr.ndim == 3 and arr.shape[2] == 3:
        rgb_u8 = arr
        opaque = np.ones(arr.shape[:2], dtype=bool)
    else:
        raise ValueError(f"Unsupported array shape for audit_image_palette: {arr.shape}")

    total_opaque = int(np.count_nonzero(opaque))
    if total_opaque == 0:
        return {
            "total_opaque_pixels": 0,
            "pure_black_pixels": 0,
            "pure_white_pixels": 0,
            "neon_rgb_pixels": 0,
            "cold_cyan_pixels": 0,
            "total_violations": 0,
            "compliant": True,
        }

    pix = rgb_u8[opaque]
    pure_black = int(np.count_nonzero((pix[:, 0] == 0) & (pix[:, 1] == 0) & (pix[:, 2] == 0)))
    pure_white = int(np.count_nonzero((pix[:, 0] == 255) & (pix[:, 1] == 255) & (pix[:, 2] == 255)))

    pix_f = pix.astype(np.float32) / 255.0
    h, s, v = _rgb_to_hsv_np(pix_f)
    neon = int(np.count_nonzero((s > 0.92) & (v > 0.95)))
    cold_cyan = int(np.count_nonzero((h >= 175.0) & (h <= 205.0) & (s > 0.55)))

    total_v = pure_black + pure_white + neon + cold_cyan
    return {
        "total_opaque_pixels": total_opaque,
        "pure_black_pixels": pure_black,
        "pure_white_pixels": pure_white,
        "neon_rgb_pixels": neon,
        "cold_cyan_pixels": cold_cyan,
        "total_violations": total_v,
        "compliant": total_v == 0,
    }


__all__ = [
    "__version__",
    "SMAX",
    "VMAX",
    "VMIN",
    "RGB_MIN_SAFE",
    "RGB_MAX_SAFE",
    "clamp_codec_safe_rgb",
    "DEFAULT_PRESET",
    "PRESETS",
    "USAGE_NOTES",
    "list_presets",
    "get_preset",
    "grade_hex",
    "grade_svg",
    "grade_array",
    "grade_image",
    "grade",
    "check",
    "enforce_crayon_gamut_array",
    "audit_image_palette",
]
