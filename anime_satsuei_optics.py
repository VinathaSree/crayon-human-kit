#!/usr/bin/env python3
"""
anime_satsuei_optics.py — Kit v119.0.0 Multi-Pass Japanese Satsuei Compositor
=============================================================================
Production-grade, CPU-optimized OpenCV/NumPy multi-pass Japanese *satsuei*
(photography & optical compositing) engine targeting < 25 ms/frame at 1280x720
(strictly <= 35 ms/frame on 2-vCPU AVX-512 CPUs).

4-Pass Optical Pipeline:
  - Pass 1 (`apply_actor_lighting_wash_and_wrap`):
      Samples background ROI behind an actor sprite, applies scene-ambient
      color-temperature wash so characters share environment lighting, and
      computes dilated-minus-eroded interior-edge light-wrap so characters
      fuse organically into bright skies, dust, and sunlight.
  - Pass 2 (`apply_filmic_bloom_and_halation`):
      Dual-scale (1/4 + 1/8) Kawase-style Gaussian highlight bloom (*toka-ko*)
      plus warm reddish-amber filmic halation (R > G > B).
  - Pass 3 (`apply_parafan_gradient`):
      Cached vertical optical-gel (*parafan*) atmospheric gradient with
      soft-light/screen sky gel and lower ground-bounce tinting.
  - Pass 4 (`apply_radial_ca_and_grade`):
      Center-protected edge-weighted radial chromatic aberration (<= 1.0 px at
      corners, 0 px at center), S-curve filmic contrast LUT, radial vignette,
      deterministic warm film grain, and profile-aware palette safety:
        * `profile="warm_crayon"`: strict `[10, 244]` clamp -> 0 pure black
          `(0, 0, 0)` and 0 pure white `(255, 255, 255)` pixels guaranteed.
        * `profile="theatrical_anime"`: preserves natural specular peaks while
          preventing crushed clipping (<= 2% pure black/white).

Backends:
  - `backend="cpu"` (default): OpenCV + NumPy AVX-512 vectorized pipeline.
  - `backend="wgpu"`: Future GPU compute backend stub; emits a runtime notice
    and falls back cleanly to `backend="cpu"`.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

__all__ = [
    "SATSUEI_PRESETS",
    "SatsueiPreset",
    "SatsueiCompositor",
    "apply_actor_lighting_wash_and_wrap",
    "apply_filmic_bloom_and_halation",
    "apply_parafan_gradient",
    "apply_radial_ca_and_grade",
]

_VALID_PROFILES = frozenset({"warm_crayon", "theatrical_anime"})
_VALID_BACKENDS = frozenset({"cpu", "wgpu"})


@dataclass(frozen=True)
class SatsueiPreset:
    """Immutable optical parameters for a named Japanese *satsuei* preset."""

    name: str
    description: str
    # Pass 1: actor wash & light-wrap defaults
    wash_strength: float
    wrap_strength: float
    wrap_radius: int
    # Pass 2: bloom & halation
    bloom_threshold: int
    bloom_strength: float
    halation_strength: float
    # Pass 3: parafan optical gel
    top_tint_rgb: Tuple[int, int, int]
    bottom_tint_rgb: Tuple[int, int, int]
    parafan_strength: float
    # Pass 4: radial CA, contrast, vignette, grain, channel gains
    ca_px: float
    contrast: float
    vignette: float
    grain_amp: int
    channel_gain: Tuple[float, float, float]
    passthrough: bool = False


SATSUEI_PRESETS: Dict[str, SatsueiPreset] = {
    "none": SatsueiPreset(
        name="none",
        description="Neutral pass-through (enforces palette safety only).",
        wash_strength=0.0,
        wrap_strength=0.0,
        wrap_radius=7,
        bloom_threshold=255,
        bloom_strength=0.0,
        halation_strength=0.0,
        top_tint_rgb=(128, 128, 128),
        bottom_tint_rgb=(128, 128, 128),
        parafan_strength=0.0,
        ca_px=0.0,
        contrast=0.0,
        vignette=0.0,
        grain_amp=0,
        channel_gain=(1.00, 1.00, 1.00),
        passthrough=True,
    ),
    "warm_crayon_cinema": SatsueiPreset(
        name="warm_crayon_cinema",
        description="Warm storybook cinema photography with soft amber bloom and parchment glow.",
        wash_strength=0.14,
        wrap_strength=0.30,
        wrap_radius=11,
        bloom_threshold=188,
        bloom_strength=0.20,
        halation_strength=0.14,
        top_tint_rgb=(245, 214, 168),
        bottom_tint_rgb=(228, 186, 134),
        parafan_strength=0.13,
        ca_px=0.65,
        contrast=0.12,
        vignette=0.14,
        grain_amp=3,
        channel_gain=(1.04, 1.00, 0.93),
    ),
    "dawn_sakuga": SatsueiPreset(
        name="dawn_sakuga",
        description="Radiant golden-peach sunrise over battlefields with strong light-wrap and halation.",
        wash_strength=0.16,
        wrap_strength=0.36,
        wrap_radius=13,
        bloom_threshold=180,
        bloom_strength=0.25,
        halation_strength=0.19,
        top_tint_rgb=(250, 192, 138),
        bottom_tint_rgb=(218, 152, 98),
        parafan_strength=0.16,
        ca_px=0.90,
        contrast=0.18,
        vignette=0.16,
        grain_amp=3,
        channel_gain=(1.06, 1.00, 0.90),
    ),
    "twilight_drama": SatsueiPreset(
        name="twilight_drama",
        description="Deep dusk indigo upper parafan gel with warm ember lower bounce and dramatic contrast.",
        wash_strength=0.16,
        wrap_strength=0.32,
        wrap_radius=11,
        bloom_threshold=182,
        bloom_strength=0.22,
        halation_strength=0.17,
        top_tint_rgb=(98, 92, 168),
        bottom_tint_rgb=(214, 138, 92),
        parafan_strength=0.18,
        ca_px=0.95,
        contrast=0.22,
        vignette=0.21,
        grain_amp=4,
        channel_gain=(0.98, 0.97, 1.05),
    ),
    "divine_celestial": SatsueiPreset(
        name="divine_celestial",
        description="Luminous saffron-gold and lotus-cream transmission light (toka-ko) for divine scenes.",
        wash_strength=0.15,
        wrap_strength=0.38,
        wrap_radius=15,
        bloom_threshold=170,
        bloom_strength=0.30,
        halation_strength=0.20,
        top_tint_rgb=(252, 224, 156),
        bottom_tint_rgb=(244, 198, 132),
        parafan_strength=0.17,
        ca_px=0.75,
        contrast=0.14,
        vignette=0.12,
        grain_amp=2,
        channel_gain=(1.06, 1.02, 0.92),
    ),
    "storm_clash": SatsueiPreset(
        name="storm_clash",
        description="High-energy storm slate-indigo upper gel with copper dust bounce and punchy clash optics.",
        wash_strength=0.15,
        wrap_strength=0.34,
        wrap_radius=11,
        bloom_threshold=178,
        bloom_strength=0.24,
        halation_strength=0.16,
        top_tint_rgb=(104, 118, 154),
        bottom_tint_rgb=(196, 136, 94),
        parafan_strength=0.17,
        ca_px=1.00,
        contrast=0.24,
        vignette=0.22,
        grain_amp=4,
        channel_gain=(0.99, 0.98, 1.03),
    ),
}


# ---------------------------------------------------------------------------
# Internal Helpers & Caches
# ---------------------------------------------------------------------------

_PARAFAN_CACHE: Dict[Tuple[int, int, Tuple[int, int, int], Tuple[int, int, int]], np.ndarray] = {}
_PARAFAN_CACHE_MAX = 32

_CA_MAP_CACHE: Dict[Tuple[int, int, float], Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
_CA_MAP_CACHE_MAX = 16

_VIGNETTE_CACHE: Dict[Tuple[int, int, float], np.ndarray] = {}
_VIGNETTE_CACHE_MAX = 16


def _validate_profile(profile: str) -> str:
    if profile not in _VALID_PROFILES:
        raise ValueError(
            f"Unknown profile {profile!r}. Expected one of {sorted(_VALID_PROFILES)}."
        )
    return profile


def _validate_backend(backend: str) -> str:
    if backend not in _VALID_BACKENDS:
        raise ValueError(
            f"Unknown backend {backend!r}. Expected one of {sorted(_VALID_BACKENDS)}."
        )
    if backend == "wgpu":
        warnings.warn(
            "anime_satsuei_optics: backend='wgpu' is a future GPU compute stub on this CPU-only VM; "
            "falling back cleanly to backend='cpu'.",
            RuntimeWarning,
            stacklevel=3,
        )
        return "cpu"
    return backend


def _ensure_rgb_u8(rgb: np.ndarray) -> np.ndarray:
    arr = np.asarray(rgb)
    if arr.ndim != 3 or arr.shape[2] != 3:
        raise ValueError(f"Expected (H, W, 3) RGB array, got shape {arr.shape}.")
    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(arr)


def _ensure_rgba_u8(rgba: np.ndarray) -> np.ndarray:
    arr = np.asarray(rgba)
    if arr.ndim != 3 or arr.shape[2] != 4:
        raise ValueError(f"Expected (H, W, 4) RGBA array, got shape {arr.shape}.")
    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    return np.ascontiguousarray(arr)


def _build_parafan_gradient(
    height: int,
    width: int,
    top_tint_rgb: Tuple[int, int, int],
    bottom_tint_rgb: Tuple[int, int, int],
) -> np.ndarray:
    """Build or fetch a cached (H, W, 3) float32 [0..1] vertical parafan gel gradient."""
    key = (
        int(height),
        int(width),
        (int(top_tint_rgb[0]), int(top_tint_rgb[1]), int(top_tint_rgb[2])),
        (int(bottom_tint_rgb[0]), int(bottom_tint_rgb[1]), int(bottom_tint_rgb[2])),
    )
    cached = _PARAFAN_CACHE.get(key)
    if cached is not None:
        return cached

    t = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    t_smooth = t * t * (3.0 - 2.0 * t)
    top = np.array(key[2], dtype=np.float32).reshape(1, 1, 3) * (1.0 / 255.0)
    bot = np.array(key[3], dtype=np.float32).reshape(1, 1, 3) * (1.0 / 255.0)
    col = top * (1.0 - t_smooth) + bot * t_smooth
    grad = np.broadcast_to(col, (height, width, 3)).copy()

    if len(_PARAFAN_CACHE) >= _PARAFAN_CACHE_MAX:
        _PARAFAN_CACHE.pop(next(iter(_PARAFAN_CACHE)))
    _PARAFAN_CACHE[key] = grad
    return grad


def _build_radial_ca_maps(
    height: int,
    width: int,
    ca_px: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Precompute fast CV_16SC2 fixed-point remap tables for edge-weighted radial CA.

    Center pixels (r^2 <= 0.16) receive 0.0 px shift so faces stay razor sharp.
    Frame corners receive +/- ca_px radial displacement (R outward, B inward).
    """
    ca_clamped = round(float(np.clip(ca_px, 0.0, 1.0)), 4)
    key = (int(height), int(width), ca_clamped)
    cached = _CA_MAP_CACHE.get(key)
    if cached is not None:
        return cached

    cx = (width - 1) * 0.5
    cy = (height - 1) * 0.5
    inv_cx = 1.0 / max(cx, 1.0)
    inv_cy = 1.0 / max(cy, 1.0)

    x_1d = np.arange(width, dtype=np.float32)
    y_1d = np.arange(height, dtype=np.float32)
    xx, yy = np.meshgrid(x_1d, y_1d)

    nx = (xx - cx) * inv_cx
    ny = (yy - cy) * inv_cy
    r2 = nx * nx + ny * ny
    r = np.sqrt(np.maximum(r2, 1e-8))

    edge_weight = np.clip((r2 - 0.16) / (2.0 - 0.16), 0.0, 1.0)
    edge_weight = edge_weight * edge_weight
    disp = ca_clamped * edge_weight
    dx = (nx / r) * disp
    dy = (ny / r) * disp

    r_map1, r_map2 = cv2.convertMaps(
        (xx - dx).astype(np.float32),
        (yy - dy).astype(np.float32),
        cv2.CV_16SC2,
    )
    b_map1, b_map2 = cv2.convertMaps(
        (xx + dx).astype(np.float32),
        (yy + dy).astype(np.float32),
        cv2.CV_16SC2,
    )
    res = (r_map1, r_map2, b_map1, b_map2)
    if len(_CA_MAP_CACHE) >= _CA_MAP_CACHE_MAX:
        _CA_MAP_CACHE.pop(next(iter(_CA_MAP_CACHE)))
    _CA_MAP_CACHE[key] = res
    return res


def _build_vignette_mask(height: int, width: int, vignette: float) -> np.ndarray:
    """Precompute a (H, W, 1) float32 radial vignette multiplier."""
    v = round(float(np.clip(vignette, 0.0, 0.85)), 4)
    key = (int(height), int(width), v)
    cached = _VIGNETTE_CACHE.get(key)
    if cached is not None:
        return cached

    y = np.linspace(-1.0, 1.0, height, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, width, dtype=np.float32)[None, :]
    r2 = x * x + y * y
    mask = np.clip(1.0 - v * (r2 * 0.52), 0.62, 1.0).astype(np.float32)[:, :, None]

    if len(_VIGNETTE_CACHE) >= _VIGNETTE_CACHE_MAX:
        _VIGNETTE_CACHE.pop(next(iter(_VIGNETTE_CACHE)))
    _VIGNETTE_CACHE[key] = mask
    return mask


def _build_filmic_lut_cv(
    contrast: float = 0.14,
    channel_gain: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    profile: str = "warm_crayon",
) -> np.ndarray:
    """Build a (1, 256, 3) uint8 filmic S-curve + channel-gain LUT for single-call cv2.LUT."""
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)
    c = float(np.clip(contrast, 0.0, 0.5))
    s_curve = np.clip(x + c * (2.0 * x - 1.0) * (x * (1.0 - x) * 3.2), 0.0, 1.0)

    lut = np.empty((1, 256, 3), dtype=np.uint8)
    lo = 10.0 if profile == "warm_crayon" else 0.0
    hi = 244.0 if profile == "warm_crayon" else 255.0
    span = hi - lo
    for ch in range(3):
        y = lo + np.clip(s_curve * float(channel_gain[ch]), 0.0, 1.0) * span
        lut[0, :, ch] = np.clip(np.rint(y), lo, hi).astype(np.uint8)
    return lut


def _enforce_palette_safety_u8(out: np.ndarray, profile: str) -> np.ndarray:
    """Fast in-place uint8 palette safety check.

    - `warm_crayon`: strict `[10, 244]` clamp -> 0 pure black & 0 pure white pixels
      with H.264 yuv420p 8x8 DCT quantization ringing headroom.
    - `theatrical_anime`: preserves natural specular peaks while guaranteeing
      pure black <= 2% and pure white <= 2%.
    """
    if profile == "warm_crayon":
        np.clip(out, 10, 244, out=out)
        return out

    total_px = out.shape[0] * out.shape[1]
    if total_px == 0:
        return out

    limit = int(total_px * 0.018)
    black_mask = (out[:, :, 0] == 0) & (out[:, :, 1] == 0) & (out[:, :, 2] == 0)
    if int(np.count_nonzero(black_mask)) > limit:
        np.maximum(out, 2, out=out)

    white_mask = (out[:, :, 0] == 255) & (out[:, :, 1] == 255) & (out[:, :, 2] == 255)
    if int(np.count_nonzero(white_mask)) > limit:
        np.minimum(out, 253, out=out)

    return out


# ---------------------------------------------------------------------------
# Pass 1 — Actor Scene-Ambient Lighting Wash & Soft Edge Light-Wrap
# ---------------------------------------------------------------------------

def apply_actor_lighting_wash_and_wrap(
    bg_rgb: np.ndarray,
    actor_rgba: np.ndarray,
    dest_xy: Tuple[int, int],
    *,
    wash_strength: float = 0.14,
    wrap_strength: float = 0.32,
    wrap_radius: int = 11,
) -> np.ndarray:
    """Pass 1: Integrate an RGBA actor sprite into the scene background.

    1. Samples the background ROI behind `actor_rgba` at `dest_xy = (x, y)`.
    2. Applies a subtle scene-ambient lighting wash to the actor's RGB so the
       character shares the background's color temperature (preserving dark ink).
    3. Computes soft edge **light-wrap** (`cv2.GaussianBlur` on background ROI
       blended along the dilated-minus-eroded interior edge of the actor's alpha
       mask) so characters fuse organically into bright skies/dust/sunlight.

    Returns a brand-new `uint8` RGBA array (never mutates inputs).
    """
    bg = _ensure_rgb_u8(bg_rgb)
    actor = _ensure_rgba_u8(actor_rgba)
    out = actor.copy()

    wash_s = float(np.clip(wash_strength, 0.0, 1.0))
    wrap_s = float(np.clip(wrap_strength, 0.0, 1.0))
    if wash_s <= 0.0 and wrap_s <= 0.0:
        return out

    bg_h, bg_w = bg.shape[:2]
    ah, aw = actor.shape[:2]
    dx, dy = int(dest_xy[0]), int(dest_xy[1])

    x0_bg = max(0, dx)
    y0_bg = max(0, dy)
    x1_bg = min(bg_w, dx + aw)
    y1_bg = min(bg_h, dy + ah)
    if x1_bg <= x0_bg or y1_bg <= y0_bg:
        return out

    x0_a = x0_bg - dx
    y0_a = y0_bg - dy
    x1_a = x0_a + (x1_bg - x0_bg)
    y1_a = y0_a + (y1_bg - y0_bg)

    bg_roi = bg[y0_bg:y1_bg, x0_bg:x1_bg]
    act_rgb = out[y0_a:y1_a, x0_a:x1_a, :3].astype(np.float32)
    act_alpha = out[y0_a:y1_a, x0_a:x1_a, 3]
    alpha_f = act_alpha.astype(np.float32) * (1.0 / 255.0)

    # 1. Scene-ambient color-temperature wash (protects dark ink outlines)
    if wash_s > 0.0:
        bg_mean = bg_roi.reshape(-1, 3).mean(axis=0).astype(np.float32)
        act_luma = (
            0.299 * act_rgb[:, :, 0]
            + 0.587 * act_rgb[:, :, 1]
            + 0.114 * act_rgb[:, :, 2]
        ) * (1.0 / 255.0)
        ink_protect = np.clip((act_luma - 0.12) / 0.35, 0.20, 1.0)[:, :, None]
        w_eff = wash_s * ink_protect * alpha_f[:, :, None]
        bg_norm = np.clip(bg_mean / max(float(bg_mean.mean()), 1.0), 0.78, 1.25)
        tinted = np.clip(
            act_rgb * bg_norm[None, None, :] * 0.65 + bg_mean[None, None, :] * 0.35,
            0.0,
            255.0,
        )
        act_rgb = act_rgb * (1.0 - w_eff) + tinted * w_eff

    # 2. Soft edge light-wrap along dilated-minus-eroded interior alpha silhouette
    if wrap_s > 0.0:
        rad = max(3, int(wrap_radius))
        if rad % 2 == 0:
            rad += 1
        morph_k = max(3, min(rad, 15))
        if morph_k % 2 == 0:
            morph_k += 1
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (morph_k, morph_k))
        dilated = cv2.dilate(act_alpha, kernel)
        eroded = cv2.erode(act_alpha, kernel)
        edge_band = cv2.subtract(dilated, eroded)
        edge_soft = cv2.GaussianBlur(edge_band, (rad, rad), 0).astype(np.float32) * (1.0 / 255.0)
        edge_mask = np.clip(edge_soft * alpha_f, 0.0, 1.0)

        blur_k = max(5, rad * 2 + 1)
        rh, rw = bg_roi.shape[:2]
        if rw >= 160 and rh >= 160:
            bg_small = cv2.resize(bg_roi, (rw // 2, rh // 2), interpolation=cv2.INTER_AREA)
            small_k = max(3, (blur_k // 2) | 1)
            bg_blur_small = cv2.GaussianBlur(bg_small, (small_k, small_k), 0)
            bg_blur = cv2.resize(bg_blur_small, (rw, rh), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        else:
            bg_blur = cv2.GaussianBlur(bg_roi, (blur_k, blur_k), 0).astype(np.float32)

        bg_luma = (
            0.299 * bg_blur[:, :, 0]
            + 0.587 * bg_blur[:, :, 1]
            + 0.114 * bg_blur[:, :, 2]
        ) * (1.0 / 255.0)
        luma_weight = 0.35 + 0.65 * np.clip(bg_luma, 0.0, 1.0)
        wrap_w = np.clip(edge_mask * luma_weight * wrap_s, 0.0, 0.85)[:, :, None]

        screen_wrap = 255.0 - ((255.0 - act_rgb) * (255.0 - bg_blur) * (1.0 / 255.0))
        act_rgb = act_rgb * (1.0 - wrap_w) + screen_wrap * wrap_w

    out[y0_a:y1_a, x0_a:x1_a, :3] = np.clip(np.rint(act_rgb), 0.0, 255.0).astype(np.uint8)
    return out


# ---------------------------------------------------------------------------
# Pass 2 — Dual-Scale Filmic Bloom (Toka-Ko) & Reddish-Amber Halation
# ---------------------------------------------------------------------------

def _compute_bloom_halation_glow_u8(
    rgb: np.ndarray,
    *,
    threshold: int = 185,
    bloom_strength: float = 0.22,
    halation_strength: float = 0.16,
) -> Optional[np.ndarray]:
    """Compute the upsampled (H, W, 3) uint8 glow layer using a fast 1/4 + 1/8 pyramid."""
    if bloom_strength <= 0.0 and halation_strength <= 0.0:
        return None
    h, w = rgb.shape[:2]
    thr = int(np.clip(threshold, 0, 254))

    # Downsample first (1/4 res = 320x180 at 720p) then threshold -> 16x fewer pixels!
    w4 = max(16, w // 4)
    h4 = max(16, h // 4)
    w8 = max(8, w // 8)
    h8 = max(8, h // 8)

    small_u8 = cv2.resize(rgb, (w4, h4), interpolation=cv2.INTER_AREA)
    excess_q4 = cv2.subtract(small_u8, thr)

    scale = 255.0 / float(max(1, 255 - thr))
    q4 = excess_q4.astype(np.float32) * scale
    q8 = cv2.resize(q4, (w8, h8), interpolation=cv2.INTER_AREA)

    b4 = cv2.GaussianBlur(q4, (0, 0), sigmaX=3.2)
    b8 = cv2.GaussianBlur(q8, (0, 0), sigmaX=5.2)
    b8_up = cv2.resize(b8, (w4, h4), interpolation=cv2.INTER_LINEAR)

    glow_q4 = np.zeros_like(b4)
    if bloom_strength > 0.0:
        glow_q4 += float(bloom_strength) * (0.55 * b4 + 0.45 * b8_up)
    if halation_strength > 0.0:
        # Warm reddish-amber filmic halation (strong R, medium G, low B)
        hal_base = 0.35 * b4 + 0.65 * b8_up
        hal_tint = np.array([1.00, 0.44, 0.14], dtype=np.float32).reshape(1, 1, 3)
        glow_q4 += float(halation_strength) * (hal_base * hal_tint)

    glow_q4_u8 = np.clip(np.rint(glow_q4), 0.0, 255.0).astype(np.uint8)
    return cv2.resize(glow_q4_u8, (w, h), interpolation=cv2.INTER_LINEAR)


def apply_filmic_bloom_and_halation(
    rgb: np.ndarray,
    *,
    threshold: int = 185,
    bloom_strength: float = 0.22,
    halation_strength: float = 0.16,
) -> np.ndarray:
    """Pass 2: Extract highlights above `threshold` and add dual-scale bloom + warm halation."""
    src = _ensure_rgb_u8(rgb)
    glow_u8 = _compute_bloom_halation_glow_u8(
        src,
        threshold=threshold,
        bloom_strength=bloom_strength,
        halation_strength=halation_strength,
    )
    if glow_u8 is None:
        return src.copy()
    return cv2.add(src, glow_u8)


# ---------------------------------------------------------------------------
# Pass 3 — Cached Vertical Optical-Gel (Parafan) Atmospheric Gradient
# ---------------------------------------------------------------------------

def apply_parafan_gradient(
    rgb: np.ndarray,
    *,
    top_tint_rgb: Tuple[int, int, int] = (245, 214, 168),
    bottom_tint_rgb: Tuple[int, int, int] = (228, 186, 134),
    strength: float = 0.14,
) -> np.ndarray:
    """Pass 3: Apply cached (H, W, 3) vertical *parafan* optical-gel tinting."""
    src = _ensure_rgb_u8(rgb)
    s = float(np.clip(strength, 0.0, 1.0))
    if s <= 0.0:
        return src.copy()

    h, w = src.shape[:2]
    grad = _build_parafan_gradient(h, w, top_tint_rgb, bottom_tint_rgb)  # (H, W, 3) float32 [0..1]
    a = src.astype(np.float32) * (1.0 / 255.0)

    # Hybrid soft-light (65%) + screen (35%) optical-gel atmospheric blend
    soft_light = (1.0 - 2.0 * grad) * (a * a) + 2.0 * grad * a
    screen = a + grad - a * grad
    gel = 0.65 * soft_light + 0.35 * screen
    out = a * (1.0 - s) + gel * s
    return np.clip(np.rint(out * 255.0), 0.0, 255.0).astype(np.uint8)


# ---------------------------------------------------------------------------
# Pass 4 — Edge-Weighted Radial CA + S-Curve Grade + Vignette + Warm Grain
# ---------------------------------------------------------------------------

def apply_radial_ca_and_grade(
    rgb: np.ndarray,
    *,
    ca_px: float = 0.9,
    vignette: float = 0.16,
    grain_amp: int = 3,
    frame_idx: int = 0,
    profile: str = "warm_crayon",
    contrast: float = 0.14,
    channel_gain: Tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> np.ndarray:
    """Pass 4: Edge-weighted radial CA, filmic S-curve contrast, vignette, warm grain & palette safety."""
    profile = _validate_profile(profile)
    src = _ensure_rgb_u8(rgb)
    h, w = src.shape[:2]

    ca_val = float(np.clip(ca_px, 0.0, 1.0))
    if ca_val > 0.01:
        r_m1, r_m2, b_m1, b_m2 = _build_radial_ca_maps(h, w, ca_val)
        graded = np.empty_like(src)
        graded[:, :, 0] = cv2.remap(
            src[:, :, 0], r_m1, r_m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )
        graded[:, :, 1] = src[:, :, 1]
        graded[:, :, 2] = cv2.remap(
            src[:, :, 2], b_m1, b_m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )
    else:
        graded = src.copy()

    if contrast > 0.0 or channel_gain != (1.0, 1.0, 1.0):
        lut_cv = _build_filmic_lut_cv(contrast=contrast, channel_gain=channel_gain, profile=profile)
        graded = cv2.LUT(graded, lut_cv)

    if vignette > 0.0:
        vig_u8 = np.clip(np.rint(_build_vignette_mask(h, w, vignette) * 255.0), 0, 255).astype(np.uint8)
        vig_3 = np.repeat(vig_u8, 3, axis=2)
        graded = cv2.multiply(graded, vig_3, scale=1.0 / 255.0)

    g_amp = int(max(0, grain_amp))
    if g_amp > 0:
        rng = np.random.default_rng(104729 + int(frame_idx) * 7919)
        base_noise = rng.integers(-g_amp, g_amp + 1, size=(h, w, 1), dtype=np.int16).astype(np.float32)
        warm_n = np.rint(base_noise * np.array([1.10, 1.00, 0.85], dtype=np.float32).reshape(1, 1, 3)).astype(np.int16)
        pos = np.clip(warm_n, 0, 255).astype(np.uint8)
        neg = np.clip(-warm_n, 0, 255).astype(np.uint8)
        cv2.add(graded, pos, dst=graded)
        cv2.subtract(graded, neg, dst=graded)

    return _enforce_palette_safety_u8(graded, profile)


# ---------------------------------------------------------------------------
# High-Speed Pre-Cached Multi-Pass SatsueiCompositor (< 15 ms/frame @ 720p)
# ---------------------------------------------------------------------------

class SatsueiCompositor:
    """Pre-cached multi-pass Japanese *satsuei* compositor for 12-24 fps animation.

    Pre-bakes vignette, parafan `(H, W, 3)` optical-gel multipliers/offsets,
    `CV_16SC2` radial CA remap tables, single-call `(1, 256, 3)` filmic S-curve
    LUT, and an 8-frame deterministic warm grain bank ONCE in `__init__` so
    per-frame `apply_frame(rgb, frame_idx)` runs entirely in OpenCV AVX-512
    `uint8` SIMD at < 15 ms/frame at 1280x720 on CPU.
    """

    def __init__(
        self,
        width: int,
        height: int,
        *,
        preset: str = "warm_crayon_cinema",
        profile: str = "warm_crayon",
        backend: str = "cpu",
        seed: int = 101,
    ) -> None:
        if preset not in SATSUEI_PRESETS:
            raise ValueError(
                f"Unknown satsuei preset {preset!r}. Expected one of {sorted(SATSUEI_PRESETS)}."
            )
        self.width = int(width)
        self.height = int(height)
        self.preset_name = preset
        self.preset: SatsueiPreset = SATSUEI_PRESETS[preset]
        self.profile = _validate_profile(profile)
        self.requested_backend = backend
        self.backend = _validate_backend(backend)
        self.seed = int(seed)

        # Pre-cache Pass 3: (H, W, 3) parafan optical gel gradient
        self._parafan_grad: np.ndarray = _build_parafan_gradient(
            self.height,
            self.width,
            self.preset.top_tint_rgb,
            self.preset.bottom_tint_rgb,
        )

        # Pre-cache Pass 4: radial vignette mask (H, W, 1)
        self._vignette: np.ndarray = _build_vignette_mask(
            self.height, self.width, self.preset.vignette
        )

        # Pre-bake fused Parafan (soft-light/screen gel) + Vignette into uint8 SIMD maps:
        #   out = cv2.multiply(img, _fused_mul_u8, scale=1/128.0) + _fused_add_u8
        # Scale 1/128 lets mul represent [0.0, 1.992] gain in pure uint8 AVX-512!
        p_s = float(np.clip(self.preset.parafan_strength, 0.0, 1.0))
        g = self._parafan_grad
        v = self._vignette
        # Screen + soft-light gel decomposition:
        #   mul = v * (1.0 - 0.35 * s * g + 0.65 * s * (g - 0.5))
        #   add = v * (0.50 * s * g)
        mul_f = v * (1.0 + p_s * (0.30 * g - 0.325))
        add_f = v * (0.50 * p_s * g)
        self._fused_mul_u8: np.ndarray = np.clip(np.rint(mul_f * 128.0), 0.0, 255.0).astype(np.uint8)
        self._fused_add_u8: np.ndarray = np.clip(np.rint(add_f * 255.0), 0.0, 255.0).astype(np.uint8)

        # Pre-cache Pass 4: radial CA CV_16SC2 remap grids
        if not self.preset.passthrough and self.preset.ca_px > 0.01:
            self._ca_maps: Optional[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = (
                _build_radial_ca_maps(self.height, self.width, self.preset.ca_px)
            )
        else:
            self._ca_maps = None

        # Pre-cache Pass 4: single-call (1, 256, 3) filmic S-curve + channel-gain LUT
        self._lut_cv: np.ndarray = _build_filmic_lut_cv(
            contrast=self.preset.contrast,
            channel_gain=self.preset.channel_gain,
            profile=self.profile,
        )

        # Pre-cache Pass 4: 8-frame deterministic warm grain bank as (pos_u8, neg_u8) SIMD pairs
        self._grain_bank_u8: List[Tuple[np.ndarray, np.ndarray]] = []
        g_amp = int(max(0, self.preset.grain_amp))
        if not self.preset.passthrough and g_amp > 0:
            rng = np.random.default_rng(self.seed)
            warm_w = np.array([1.10, 1.00, 0.85], dtype=np.float32).reshape(1, 1, 3)
            for _ in range(8):
                n = rng.integers(-g_amp, g_amp + 1, size=(self.height, self.width, 1), dtype=np.int16)
                warm_n = np.rint(n.astype(np.float32) * warm_w).astype(np.int16)
                pos = np.clip(warm_n, 0, 255).astype(np.uint8)
                neg = np.clip(-warm_n, 0, 255).astype(np.uint8)
                self._grain_bank_u8.append((pos, neg))

    def composite_actor_with_light_wrap(
        self,
        canvas_rgb: np.ndarray,
        actor_rgba: np.ndarray,
        dest_xy: Tuple[int, int],
        *,
        wash_strength: Optional[float] = None,
        wrap_strength: Optional[float] = None,
        wrap_radius: Optional[int] = None,
        in_place: bool = False,
    ) -> np.ndarray:
        """Apply Pass 1 actor lighting wash + light-wrap and alpha-composite onto `canvas_rgb`."""
        canvas = _ensure_rgb_u8(canvas_rgb)
        if not in_place:
            canvas = canvas.copy()
        actor = _ensure_rgba_u8(actor_rgba)

        ws = self.preset.wash_strength if wash_strength is None else float(wash_strength)
        wrs = self.preset.wrap_strength if wrap_strength is None else float(wrap_strength)
        wrr = self.preset.wrap_radius if wrap_radius is None else int(wrap_radius)

        if not self.preset.passthrough and (ws > 0.0 or wrs > 0.0):
            wrapped = apply_actor_lighting_wash_and_wrap(
                canvas,
                actor,
                dest_xy,
                wash_strength=ws,
                wrap_strength=wrs,
                wrap_radius=wrr,
            )
        else:
            wrapped = actor

        ch, cw = canvas.shape[:2]
        ah, aw = wrapped.shape[:2]
        dx, dy = int(dest_xy[0]), int(dest_xy[1])

        x0_c = max(0, dx)
        y0_c = max(0, dy)
        x1_c = min(cw, dx + aw)
        y1_c = min(ch, dy + ah)
        if x1_c <= x0_c or y1_c <= y0_c:
            return canvas

        x0_a = x0_c - dx
        y0_a = y0_c - dy
        x1_a = x0_a + (x1_c - x0_c)
        y1_a = y0_a + (y1_c - y0_c)

        fg_rgb = wrapped[y0_a:y1_a, x0_a:x1_a, :3].astype(np.float32)
        fg_a = wrapped[y0_a:y1_a, x0_a:x1_a, 3:4].astype(np.float32) * (1.0 / 255.0)
        bg_slice = canvas[y0_c:y1_c, x0_c:x1_c].astype(np.float32)

        comp = fg_rgb * fg_a + bg_slice * (1.0 - fg_a)
        roi_u8 = np.clip(np.rint(comp), 0.0, 255.0).astype(np.uint8)
        canvas[y0_c:y1_c, x0_c:x1_c] = _enforce_palette_safety_u8(roi_u8, self.profile)
        return canvas

    def apply_frame(self, rgb: np.ndarray, frame_idx: int = 0) -> np.ndarray:
        """Run Passes 2, 3, and 4 on a composited RGB frame using pre-cached SIMD optics."""
        src = _ensure_rgb_u8(rgb)
        h, w = src.shape[:2]

        if self.preset.passthrough:
            out = src.copy()
            return _enforce_palette_safety_u8(out, self.profile)

        same_size = (h == self.height and w == self.width)

        # --- Pass 4a: Center-protected edge-weighted Radial CA (CV_16SC2 remap) ---
        if self.preset.ca_px > 0.01:
            if same_size and self._ca_maps is not None:
                r_m1, r_m2, b_m1, b_m2 = self._ca_maps
            else:
                r_m1, r_m2, b_m1, b_m2 = _build_radial_ca_maps(h, w, self.preset.ca_px)
            work = np.empty_like(src)
            work[:, :, 0] = cv2.remap(
                src[:, :, 0], r_m1, r_m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
            )
            work[:, :, 1] = src[:, :, 1]
            work[:, :, 2] = cv2.remap(
                src[:, :, 2], b_m1, b_m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
            )
        else:
            work = src

        # --- Pass 2: Dual-Scale (1/4 + 1/8) Filmic Bloom & Halation ---
        glow_u8 = _compute_bloom_halation_glow_u8(
            work,
            threshold=self.preset.bloom_threshold,
            bloom_strength=self.preset.bloom_strength,
            halation_strength=self.preset.halation_strength,
        )

        # --- Pass 4b: Filmic S-curve + Channel-Gain LUT (single AVX-512 call) ---
        out = cv2.LUT(work, self._lut_cv)

        # Add soft bloom + halation glow
        if glow_u8 is not None:
            cv2.add(out, glow_u8, dst=out)

        # --- Pass 3 + 4c: Fused Parafan Optical Gel + Radial Vignette (AVX-512 SIMD) ---
        if same_size:
            out = cv2.multiply(out, self._fused_mul_u8, scale=1.0 / 128.0)
            if self.preset.parafan_strength > 0.0:
                cv2.add(out, self._fused_add_u8, dst=out)
        else:
            if self.preset.parafan_strength > 0.0:
                out = apply_parafan_gradient(
                    out,
                    top_tint_rgb=self.preset.top_tint_rgb,
                    bottom_tint_rgb=self.preset.bottom_tint_rgb,
                    strength=self.preset.parafan_strength,
                )
            if self.preset.vignette > 0.0:
                vig_u8 = np.clip(
                    np.rint(_build_vignette_mask(h, w, self.preset.vignette) * 255.0), 0, 255
                ).astype(np.uint8)
                out = cv2.multiply(out, np.repeat(vig_u8, 3, axis=2), scale=1.0 / 255.0)

        # --- Pass 4d: Deterministic Per-Frame Warm Film Grain (AVX-512 SIMD) ---
        if self._grain_bank_u8 and same_size:
            g_pos, g_neg = self._grain_bank_u8[int(frame_idx) & 7]
            cv2.add(out, g_pos, dst=out)
            cv2.subtract(out, g_neg, dst=out)
        elif self.preset.grain_amp > 0:
            rng = np.random.default_rng(self.seed + int(frame_idx) * 7919)
            g_amp = int(self.preset.grain_amp)
            n = rng.integers(-g_amp, g_amp + 1, size=(h, w, 1), dtype=np.int16)
            warm_n = np.rint(
                n.astype(np.float32) * np.array([1.10, 1.00, 0.85], dtype=np.float32).reshape(1, 1, 3)
            ).astype(np.int16)
            cv2.add(out, np.clip(warm_n, 0, 255).astype(np.uint8), dst=out)
            cv2.subtract(out, np.clip(-warm_n, 0, 255).astype(np.uint8), dst=out)

        return _enforce_palette_safety_u8(out, self.profile)
