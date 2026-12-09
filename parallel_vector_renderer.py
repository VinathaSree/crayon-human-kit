#!/usr/bin/env python3
"""
parallel_vector_renderer.py — Kit v116.0.0 Multi-Core Real Vector Renderer Engine
with Content-Addressed Disk + Memory Frame Caching.

Renders REAL pose-to-pose vector SVG character frames from `puppet_quick_api.quick_character`
in parallel across multiple CPU cores using `ProcessPoolExecutor`, eliminating both:
  - chopped rectangular PNG box-slicing cutout artifacts, and
  - single-core 0.77 FPS slideshow bottlenecks, and
  - redundant re-rasterization across identical poses/shots via content-addressed `.npy` + LRU cache.

Core API:
  - get_active_raster_backend(requested=None) -> str
  - strip_puppet_bg_rects(svg, width, height) -> str
  - apply_iro_tore_svg(svg, *, tint_strength=0.58) -> str
  - rasterize_svg_rgba_fast(svg, width, height, *, prebake_rim=True, use_cache=True, cache_dir=None, raster_backend=None, iro_tore=False) -> np.ndarray
  - render_character_sequence_parallel(frame_specs, *, workers=2, use_cache=True, cache_dir=None, raster_backend=None, iro_tore=False) -> List[np.ndarray]
  - compute_frame_cache_key(spec, *, raster_backend=None, iro_tore=None) -> str
  - get_frame_cache_stats() -> Dict[str, Any]
  - reset_frame_cache_stats(*, clear_memory=False) -> None
  - alpha_composite_rgba_onto_rgb(canvas_rgb, fg_rgba, dest_xy) -> None
  - extract_svg_sockets(svg) -> Dict[str, Any]
  - render_character_sequence_with_sockets(frame_specs, *, workers=2, use_cache=True, cache_dir=None, raster_backend=None, iro_tore=False)
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import sys
import threading
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import cairosvg
import numpy as np
from PIL import Image, ImageChops, ImageFilter

try:
    import resvg_py  # type: ignore[import-not-found]
except Exception:
    resvg_py = None  # type: ignore[assignment]

__all__ = [
    "KIT_VERSION",
    "get_active_raster_backend",
    "strip_puppet_bg_rects",
    "apply_iro_tore_svg",
    "rasterize_svg_rgba_fast",
    "render_character_sequence_parallel",
    "compute_frame_cache_key",
    "get_frame_cache_stats",
    "reset_frame_cache_stats",
    "alpha_composite_rgba_onto_rgb",
    "extract_svg_sockets",
    "render_character_sequence_with_sockets",
]

_KIT_DIR = os.path.dirname(os.path.abspath(__file__))
_WORKER_INITIALIZED = False

try:
    if _KIT_DIR and _KIT_DIR not in sys.path:
        sys.path.insert(0, _KIT_DIR)
    from kit_version import KIT_VERSION as _IMPORTED_KIT_VERSION  # type: ignore[import-not-found]
    KIT_VERSION: str = str(_IMPORTED_KIT_VERSION)
except Exception:
    KIT_VERSION = "133.0.0"

_CLIPPATH_RE = re.compile(r"<clipPath\b[^>]*>.*?</clipPath>", re.DOTALL)

# Kit v111.0.0: Full facial, head-follow, secondary-motion, and pose-channel whitelist
_WORKER_FORWARD_KEYS: Tuple[str, ...] = (
    "clip",
    "clip_u",
    "hold",
    "blink",
    "viseme",
    "mouth_open",
    "mouth_width",
    "phase",
    "facing",
    "pose_state",
    "gaze",
    "brow_dy",
    "lid",
    "eye_pop",
    "head_tilt",
    "head_nod_dy",
    "head_tilt_delta",
    "head_nod_dy_delta",
    "cloth_sway",
    "hair_sway",
    "pallu_sway",
    "jewel_sway",
    "neck_sway",
    "garment",
    "armour",
    "body_type",
    "preset",
    "proportion_mode",
    "light_azimuth_deg",
    "light_elevation_deg",
    "actor_fx_stack",
    "preserve_handedness",
    "lid_slope_deg",
    "lower_lid_push",
    "glabella_tension",
    "lighting_preset",
    "costume",
    "mouth_viseme",
    "scale",
    "arm_overrides",
    "hip_dy",
)

_PRIMARY_CACHE_KEYS = frozenset(
    {
        "actor",
        "view",
        "emotion",
        "clip",
        "clip_u",
        "hold",
        "blink",
        "viseme",
        "mouth_open",
        "width",
        "height",
        "prebake_rim",
        "raster_backend",
        "iro_tore",
        "proportion_mode",
        "uid",
    }
)


def get_active_raster_backend(requested: Optional[str] = None) -> str:
    """
    Resolve the active SVG rasterizer backend ("resvg" or "cairosvg").

    Returns "resvg" when `resvg_py` is importable and `requested`
    (or `os.environ.get("KIT_RASTER_BACKEND", "auto")`) is "auto" or "resvg";
    otherwise returns "cairosvg".
    """
    raw = requested if requested is not None else os.environ.get("KIT_RASTER_BACKEND", "auto")
    choice = str(raw).strip().lower() if raw is not None else "auto"
    if choice == "resvg" and resvg_py is not None:
        return "resvg"
    return "cairosvg"

# ---------------------------------------------------------------------------
# 0. Content-Addressed Memory + Atomic Disk (.npy) Frame Cache
# ---------------------------------------------------------------------------
_DEFAULT_CACHE_DIR_FALLBACK = "/tmp/kit_frame_cache"
_MEM_CACHE_MAX_ITEMS = max(16, int(os.environ.get("KIT_FRAME_CACHE_MEM_ITEMS", "128")))
_DISK_CACHE_MAX_BYTES = max(
    32 * 1024 * 1024,
    int(os.environ.get("KIT_FRAME_CACHE_MAX_MB", "512")) * 1024 * 1024,
)

_CACHE_LOCK = threading.Lock()
_MEM_CACHE: "OrderedDict[Tuple[str, str], np.ndarray]" = OrderedDict()
_SOCK_MEM_CACHE: "OrderedDict[Tuple[str, str], Dict[str, Any]]" = OrderedDict()
_CACHE_STATS: Dict[str, Any] = {
    "hits": 0,
    "misses": 0,
    "mem_hits": 0,
    "disk_hits": 0,
    "cache_dir": os.path.abspath(
        os.environ.get("KIT_FRAME_CACHE_DIR", _DEFAULT_CACHE_DIR_FALLBACK)
    ),
}


def _resolve_cache_dir(cache_dir: Optional[Union[str, Path]] = None) -> str:
    if cache_dir is not None:
        return os.path.abspath(os.fspath(cache_dir))
    return os.path.abspath(
        os.environ.get("KIT_FRAME_CACHE_DIR", _DEFAULT_CACHE_DIR_FALLBACK)
    )


def _normalize_cache_value(val: Any) -> Any:
    if isinstance(val, bool) or val is None or isinstance(val, (int, str)):
        return val
    if isinstance(val, float):
        return round(val, 4)
    if isinstance(val, (list, tuple)):
        return [_normalize_cache_value(v) for v in val]
    if isinstance(val, dict):
        return {str(k): _normalize_cache_value(v) for k, v in sorted(val.items())}
    return str(val)


def compute_frame_cache_key(
    spec: Dict[str, Any],
    *,
    raster_backend: Optional[str] = None,
    iro_tore: Optional[bool] = None,
) -> str:
    """
    Compute a deterministic 16-hex SHA-256 cache key for a character frame spec.

    Key tuple:
      (KIT_VERSION, raster_backend, actor, view, emotion, clip, round(clip_u, 4),
       hold, blink, viseme, round(mouth_open, 3), width, height, prebake_rim, extras)

    Volatile `uid` is intentionally excluded so identical poses across shots or
    re-renders hit the cache. The resolved `raster_backend` is included so `resvg`
    and `cairosvg` renders never collide in cache.
    """
    resolved_backend = get_active_raster_backend(
        raster_backend if raster_backend is not None else spec.get("raster_backend")
    )
    actor = str(spec["actor"])
    view = spec.get("view", "3/4")
    emotion = spec.get("emotion", "determined")
    clip = spec.get("clip")
    clip_u_raw = spec.get("clip_u")
    clip_u = round(float(clip_u_raw), 4) if clip_u_raw is not None else None
    hold = spec.get("hold")
    blink_raw = spec.get("blink")
    blink = (
        round(float(blink_raw), 4)
        if isinstance(blink_raw, (int, float)) and not isinstance(blink_raw, bool)
        else blink_raw
    )
    viseme = spec.get("viseme")
    mouth_open_raw = spec.get("mouth_open")
    mouth_open = round(float(mouth_open_raw), 3) if mouth_open_raw is not None else None
    width = int(spec.get("width", 540))
    height = int(spec.get("height", 540))
    prebake_rim = bool(spec.get("prebake_rim", True))
    resolved_iro_tore = bool(iro_tore if iro_tore is not None else spec.get("iro_tore", False))

    extras: List[Tuple[str, Any]] = []
    for k in _WORKER_FORWARD_KEYS:
        if k not in _PRIMARY_CACHE_KEYS and k in spec and spec[k] is not None:
            raw_val = spec[k]
            if k == "actor_fx_stack":
                if isinstance(raw_val, str):
                    fx_norm: Tuple[str, ...] = (raw_val.strip(),) if raw_val.strip() else ()
                else:
                    fx_norm = tuple(
                        str(item)
                        for item in raw_val
                        if item is not None and (not isinstance(item, str) or item.strip())
                    )
                if fx_norm:
                    extras.append((k, fx_norm))
            else:
                extras.append((k, _normalize_cache_value(raw_val)))
    prop_mode = str(spec.get("proportion_mode") or "storybook").strip().lower()
    if prop_mode != "storybook":
        extras.append(("proportion_mode", prop_mode))
    if "extras" in spec and spec["extras"] is not None:
        extras.append(("extras", _normalize_cache_value(spec["extras"])))
    extras.sort(key=lambda item: item[0])

    payload = (
        KIT_VERSION,
        resolved_backend,
        actor,
        view,
        emotion,
        clip,
        clip_u,
        hold,
        blink,
        viseme,
        mouth_open,
        width,
        height,
        prebake_rim,
        resolved_iro_tore,
        extras,
    )
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:16]


def _compute_svg_cache_key(
    svg: str,
    width: int,
    height: int,
    prebake_rim: bool,
    raster_backend: str = "cairosvg",
    iro_tore: bool = False,
    light_azimuth_deg: float = -45.0,
    light_elevation_deg: float = 35.0,
) -> str:
    h = hashlib.sha256()
    light_tag = (
        ""
        if (round(float(light_azimuth_deg), 2) == -45.0 and round(float(light_elevation_deg), 2) == 35.0)
        else f"|az={round(float(light_azimuth_deg), 2)}|el={round(float(light_elevation_deg), 2)}"
    )
    h.update(
        f"{KIT_VERSION}|{raster_backend}|svg|{int(width)}x{int(height)}|{int(bool(prebake_rim))}|{int(bool(iro_tore))}{light_tag}|".encode("utf-8")
    )
    h.update(svg.encode("utf-8"))
    return h.hexdigest()[:16]


def _mem_put(cache_dir: str, key: str, arr: np.ndarray) -> None:
    mem_key = (cache_dir, key)
    with _CACHE_LOCK:
        if mem_key in _MEM_CACHE:
            _MEM_CACHE.move_to_end(mem_key)
            _MEM_CACHE[mem_key] = arr
            return
        _MEM_CACHE[mem_key] = arr
        while len(_MEM_CACHE) > _MEM_CACHE_MAX_ITEMS:
            _MEM_CACHE.popitem(last=False)


def _enforce_disk_cache_limit(cache_dir: str) -> None:
    """Keep disk cache bounded under `_DISK_CACHE_MAX_BYTES` via oldest-mtime eviction."""
    try:
        entries: List[Tuple[float, int, str]] = []
        total_bytes = 0
        with os.scandir(cache_dir) as it:
            for entry in it:
                if entry.name.endswith(".npy") and entry.is_file():
                    try:
                        st = entry.stat()
                        entries.append((st.st_mtime, st.st_size, entry.path))
                        total_bytes += st.st_size
                    except OSError:
                        continue
        if total_bytes <= _DISK_CACHE_MAX_BYTES:
            with os.scandir(cache_dir) as it2:
                for entry in it2:
                    if entry.name.endswith(".sock.json") and entry.is_file():
                        npy_pair = entry.path[:-len(".sock.json")] + ".npy"
                        if not os.path.exists(npy_pair):
                            try:
                                os.unlink(entry.path)
                            except OSError:
                                pass
            return
        target_bytes = int(_DISK_CACHE_MAX_BYTES * 0.8)
        entries.sort(key=lambda item: item[0])
        for _, size, path in entries:
            if total_bytes <= target_bytes:
                break
            try:
                os.unlink(path)
                total_bytes -= size
                sock_sidecar = path[:-4] + ".sock.json"
                try:
                    if os.path.exists(sock_sidecar):
                        os.unlink(sock_sidecar)
                except OSError:
                    pass
            except OSError:
                continue
        # Sweep any orphaned .sock.json sidecars whose matching .npy is missing
        with os.scandir(cache_dir) as it2:
            for entry in it2:
                if entry.name.endswith(".sock.json") and entry.is_file():
                    npy_pair = entry.path[:-len(".sock.json")] + ".npy"
                    if not os.path.exists(npy_pair):
                        try:
                            os.unlink(entry.path)
                        except OSError:
                            pass
    except OSError:
        pass


def _cache_get(cache_dir: str, key: str) -> Tuple[Optional[np.ndarray], Optional[str]]:
    """Return `(arr_copy, source)` where source is `'mem'`, `'disk'`, or `None`."""
    mem_key = (cache_dir, key)
    with _CACHE_LOCK:
        cached = _MEM_CACHE.get(mem_key)
        if cached is not None:
            _MEM_CACHE.move_to_end(mem_key)
            return cached.copy(), "mem"

    npy_path = os.path.join(cache_dir, f"{key}.npy")
    if os.path.isfile(npy_path):
        try:
            arr = np.load(npy_path, allow_pickle=False)
            if isinstance(arr, np.ndarray) and arr.ndim == 3 and arr.shape[2] == 4 and arr.dtype == np.uint8:
                try:
                    os.utime(npy_path, None)
                except OSError:
                    pass
                _mem_put(cache_dir, key, arr)
                return arr.copy(), "disk"
            for bad_p in (npy_path, os.path.join(cache_dir, f"{key}.sock.json")):
                try:
                    if os.path.exists(bad_p):
                        os.unlink(bad_p)
                except OSError:
                    pass
        except (OSError, ValueError):
            for bad_p in (npy_path, os.path.join(cache_dir, f"{key}.sock.json")):
                try:
                    if os.path.exists(bad_p):
                        os.unlink(bad_p)
                except OSError:
                    pass
    return None, None


def _cache_put(cache_dir: str, key: str, arr: np.ndarray) -> None:
    """Store RGBA uint8 array in memory LRU and atomically to `<cache_dir>/<key>.npy`."""
    arr_store = np.ascontiguousarray(arr, dtype=np.uint8)
    _mem_put(cache_dir, key, arr_store)
    try:
        os.makedirs(cache_dir, exist_ok=True)
        final_path = os.path.join(cache_dir, f"{key}.npy")
        tmp_path = os.path.join(
            cache_dir,
            f".{key}.npy.tmp.{os.getpid()}.{threading.get_ident()}",
        )
        with open(tmp_path, "wb") as f:
            np.save(f, arr_store, allow_pickle=False)
        os.replace(tmp_path, final_path)
        _enforce_disk_cache_limit(cache_dir)
    except OSError:
        try:
            if "tmp_path" in locals() and os.path.exists(tmp_path):
                os.unlink(tmp_path)
        except OSError:
            pass


def get_frame_cache_stats() -> Dict[str, Any]:
    """Return frame cache hit/miss statistics and active cache directory."""
    with _CACHE_LOCK:
        hits = int(_CACHE_STATS["hits"])
        misses = int(_CACHE_STATS["misses"])
        total = hits + misses
        hit_rate = round(hits / total, 4) if total > 0 else 0.0
        return {
            "hits": hits,
            "misses": misses,
            "hit_rate": hit_rate,
            "cache_dir": str(_CACHE_STATS["cache_dir"]),
            "mem_hits": int(_CACHE_STATS["mem_hits"]),
            "disk_hits": int(_CACHE_STATS["disk_hits"]),
            "mem_items": len(_MEM_CACHE),
        }


def reset_frame_cache_stats(*, clear_memory: bool = False) -> None:
    """Reset frame cache hit/miss counters (and optionally clear in-memory LRU)."""
    with _CACHE_LOCK:
        _CACHE_STATS["hits"] = 0
        _CACHE_STATS["misses"] = 0
        _CACHE_STATS["mem_hits"] = 0
        _CACHE_STATS["disk_hits"] = 0
        if clear_memory:
            _MEM_CACHE.clear()
            _SOCK_MEM_CACHE.clear()


def _ensure_kit_on_path() -> None:
    if _KIT_DIR and _KIT_DIR not in sys.path:
        sys.path.insert(0, _KIT_DIR)


def _worker_init() -> None:
    """ProcessPoolExecutor worker initializer: registers Day-1 Mahabharata props and custom cast."""
    global _WORKER_INITIALIZED
    if _WORKER_INITIALIZED:
        return
    _ensure_kit_on_path()
    import mahabharata_day1_assets

    mahabharata_day1_assets.register_day1_props_and_cast()
    # Warm import puppet_quick_api once per worker process
    import puppet_quick_api  # noqa: F401

    _WORKER_INITIALIZED = True


# ---------------------------------------------------------------------------
# 1. Safe Background / Paper / Vignette Rect Stripping (Preserves <clipPath>)
# ---------------------------------------------------------------------------
def strip_puppet_bg_rects(svg: str, width: int, height: int) -> str:
    """
    Strip ONLY opaque full-canvas background, paper-filter, and vignette <rect> elements
    from a puppet SVG so the character rasterizes on a clean transparent RGBA canvas.

    NEVER strips any <rect> inside <clipPath>...</clipPath> or <rect ... fill="none"/>.
    """
    if not svg:
        return svg

    # Protect every <clipPath>...</clipPath> block verbatim before regex stripping
    protected: List[str] = []

    def _stash_clip(match: re.Match[str]) -> str:
        idx = len(protected)
        protected.append(match.group(0))
        return f"__PVR_CLIPPATH_GUARD_{idx}__"

    guarded = _CLIPPATH_RE.sub(_stash_clip, svg)

    w_pat = rf"{int(width)}(?:\.0+)?"
    h_pat = rf"{int(height)}(?:\.0+)?"
    bg_rect_re = re.compile(
        rf'<rect\s+(?:x="0(?:\.0+)?"\s+y="0(?:\.0+)?"\s+)?'
        rf'width="{w_pat}"\s+height="{h_pat}"\s+'
        r'(?:fill="(?!none)[^"]+"|filter="url\(#paper\)")[^/]*/>'
    )
    cleaned = bg_rect_re.sub("", guarded)

    for idx, block in enumerate(protected):
        cleaned = cleaned.replace(f"__PVR_CLIPPATH_GUARD_{idx}__", block)
    return cleaned

# ---------------------------------------------------------------------------
# 1b. Iro-Tore (Colored Lineart) SVG Post-Processor (Kit v123.0.0)
# ---------------------------------------------------------------------------
_DEFS_BLOCK_RE = re.compile(r"<defs\b[^>]*>.*?</defs>", re.DOTALL | re.IGNORECASE)
_SVG_PRIM_TAG_RE = re.compile(r"<(?:path|polygon|ellipse|circle|rect)\b[^>]*>", re.IGNORECASE)
_SVG_FILL_HEX_RE = re.compile(r"""(?<![\w-])fill\s*=\s*(["'])(#[0-9a-fA-F]{6})\1""")
_SVG_STROKE_HEX_RE = re.compile(r"""(?<![\w-])stroke\s*=\s*(["'])(#[0-9a-fA-F]{6})\1""")

_IRO_TORE_DARK_INKS = frozenset(
    {
        "#2a1d14",
        "#2a1f45",
        "#3b2618",
        "#2b1e16",
        "#3a281c",
        "#1e1612",
        "#241a14",
        "#332218",
    }
)


def _compute_iro_tore_hex(
    fill_hex: str,
    stroke_hex: str,
    tint_strength: float,
) -> str:
    """Compute a Japanese iro-tore (colored lineart) hex from fill and dark ink stroke."""
    fr = int(fill_hex[1:3], 16)
    fg = int(fill_hex[3:5], 16)
    fb = int(fill_hex[5:7], 16)

    sr = int(stroke_hex[1:3], 16)
    sg = int(stroke_hex[3:5], 16)
    sb = int(stroke_hex[5:7], 16)

    # Darken element's own fill RGB (fill_rgb * 0.36) with slightly boosted saturation
    dr = fr * 0.36
    dg = fg * 0.36
    db = fb * 0.36
    luma = 0.299 * dr + 0.587 * dg + 0.114 * db
    sat_boost = 1.22
    tr = max(0.0, min(255.0, luma + (dr - luma) * sat_boost))
    tg = max(0.0, min(255.0, luma + (dg - luma) * sat_boost))
    tb = max(0.0, min(255.0, luma + (db - luma) * sat_boost))

    # Blend with original dark ink at tint_strength and clamp cleanly to [14, 240]
    inv = 1.0 - tint_strength
    out_r = max(14, min(240, int(round(sr * inv + tr * tint_strength))))
    out_g = max(14, min(240, int(round(sg * inv + tg * tint_strength))))
    out_b = max(14, min(240, int(round(sb * inv + tb * tint_strength))))
    return f"#{out_r:02x}{out_g:02x}{out_b:02x}"


def _apply_iro_tore_svg_v1_fallback(svg: str, *, tint_strength: float = 0.58) -> str:
    """
    Regex v1 fallback for Japanese *iro-tore* (colored lineart) tinting on SVG
    primitives with solid 6-digit hex fills when `anime_ink_engine` is unavailable.
    """
    if not svg:
        return svg
    t = max(0.0, min(1.0, float(tint_strength)))
    if t <= 0.0:
        return svg

    protected: List[str] = []

    def _stash(match: re.Match[str]) -> str:
        idx = len(protected)
        protected.append(match.group(0))
        return f"__PVR_IROTORE_GUARD_{idx}__"

    # Protect <defs>...</defs> and <clipPath>...</clipPath> blocks verbatim
    guarded = _DEFS_BLOCK_RE.sub(_stash, svg)
    guarded = _CLIPPATH_RE.sub(_stash, guarded)

    pair_cache: Dict[Tuple[str, str], Optional[str]] = {}

    def _rewrite_tag(match: re.Match[str]) -> str:
        tag = match.group(0)
        fm = _SVG_FILL_HEX_RE.search(tag)
        if fm is None:
            return tag
        sm = _SVG_STROKE_HEX_RE.search(tag)
        if sm is None:
            return tag

        fill_hex = fm.group(2).lower()
        stroke_hex = sm.group(2).lower()
        cache_key = (fill_hex, stroke_hex)
        if cache_key in pair_cache:
            tinted = pair_cache[cache_key]
        else:
            sr = int(stroke_hex[1:3], 16)
            sg = int(stroke_hex[3:5], 16)
            sb = int(stroke_hex[5:7], 16)
            stroke_luma = 0.299 * sr + 0.587 * sg + 0.114 * sb
            if stroke_hex in _IRO_TORE_DARK_INKS or stroke_luma < 75.0:
                tinted = _compute_iro_tore_hex(fill_hex, stroke_hex, t)
            else:
                tinted = None
            pair_cache[cache_key] = tinted

        if tinted is None:
            return tag
        start, end = sm.span(2)
        return tag[:start] + tinted + tag[end:]

    out = _SVG_PRIM_TAG_RE.sub(_rewrite_tag, guarded)

    for idx in range(len(protected) - 1, -1, -1):
        out = out.replace(f"__PVR_IROTORE_GUARD_{idx}__", protected[idx])
    return out


def apply_iro_tore_svg(
    svg: str,
    *,
    tint_strength: float = 0.62,
    skin_tint_strength: float = 0.72,
    return_stats: bool = False,
) -> Union[str, Tuple[str, Dict[str, Any]]]:
    """
    Apply Japanese *iro-tore* (colored lineart) tinting to dark ink strokes in an SVG.

    Delegates to `anime_ink_engine.apply_iro_tore_svg_v2()` (XML DOM + gradient +
    inheritance + `<use>` resolver achieving >= 85% coverage), with graceful fallback
    to the v1 regex processor if `anime_ink_engine` cannot be imported.
    """
    try:
        _ensure_kit_on_path()
        import anime_ink_engine as _aie

        return _aie.apply_iro_tore_svg_v2(
            svg,
            tint_strength=tint_strength,
            skin_tint_strength=skin_tint_strength,
            return_stats=return_stats,
        )
    except ImportError:
        out = _apply_iro_tore_svg_v1_fallback(svg, tint_strength=tint_strength)
        if return_stats:
            return out, {"total_stroked": 0, "tinted_count": 0, "coverage_pct": 0.0}
        return out



# ---------------------------------------------------------------------------
# 2. Fast CairoSVG RGBA Rasterizer + Pre-Baked Warm Rim Light + Visibility Gate
# ---------------------------------------------------------------------------
def _apply_warm_rim_light(
    rgba: np.ndarray,
    *,
    light_azimuth_deg: float = -45.0,
    light_elevation_deg: float = 35.0,
    rim_rgb: Tuple[int, int, int] = (255, 224, 152),
    rim_strength: float = 0.45,
) -> np.ndarray:
    """Apply directional warm backlit rim light directly to a puppet RGBA array."""
    if rgba.size == 0 or rgba[:, :, 3].max() == 0:
        return rgba
    dx = int(round(-math.sin(math.radians(float(light_azimuth_deg))) * 4.5))
    dy = int(round(math.sin(math.radians(float(light_elevation_deg))) * 4.0))
    if dx == 0 and dy == 0:
        dx, dy = 0, 4
    a_img = Image.fromarray(rgba[:, :, 3], mode="L")
    w, h = a_img.width, a_img.height
    shifted = ImageChops.offset(a_img, dx, dy)
    if dx > 0:
        shifted.paste(0, (0, 0, min(dx, w), h))
    elif dx < 0:
        shifted.paste(0, (max(0, w + dx), 0, w, h))
    if dy > 0:
        shifted.paste(0, (0, 0, w, min(dy, h)))
    elif dy < 0:
        shifted.paste(0, (0, max(0, h + dy), w, h))
    rim_raw = ImageChops.subtract(a_img, shifted)
    rim_soft = (
        np.asarray(rim_raw.filter(ImageFilter.GaussianBlur(radius=1.8)), dtype=np.float32)
        / 255.0
    )
    alpha = rgba[:, :, 3].astype(np.float32) / 255.0
    mask = (rim_soft * alpha)[:, :, None] * float(rim_strength)
    rgb = rgba[:, :, :3].astype(np.float32)
    rc = np.array(rim_rgb, dtype=np.float32)[None, None, :]
    out_rgb = 255.0 - (255.0 - rgb) * (1.0 - mask * (rc / 255.0))
    out = rgba.copy()
    out[:, :, :3] = np.clip(out_rgb, 0.0, 255.0).astype(np.uint8)
    return out


def _png_bytes_to_clean_rgba(png_bytes: bytes) -> Tuple[np.ndarray, int]:
    """Decode PNG bytes into an HxWx4 uint8 RGBA array, strip corner alpha haze, and count visible pixels."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    arr = np.asarray(im, dtype=np.uint8).copy()
    if arr.shape[0] > 4 and arr.shape[1] > 4:
        corner_max = int(
            max(arr[2, 2, 3], arr[2, -3, 3], arr[-3, 2, 3], arr[-3, -3, 3])
        )
        if 0 < corner_max <= 32:
            arr[:, :, 3] = np.where(arr[:, :, 3] <= corner_max, 0, arr[:, :, 3])
    nz = int((arr[:, :, 3] > 15).sum())
    return arr, nz


def rasterize_svg_rgba_fast(
    svg: str,
    width: int,
    height: int,
    *,
    prebake_rim: bool = True,
    use_cache: bool = True,
    cache_dir: Optional[Union[str, Path]] = None,
    raster_backend: Optional[str] = None,
    iro_tore: bool = False,
    light_azimuth_deg: float = -45.0,
    light_elevation_deg: float = 35.0,
) -> np.ndarray:
    """
    Rasterize a real vector puppet SVG into an HxWx4 uint8 RGBA NumPy array via resvg or CairoSVG.

    - Resolves backend via `get_active_raster_backend(raster_backend)` ("resvg" or "cairosvg").
    - If "resvg" raises any exception or yields `nz <= 4000`, automatically falls back to CairoSVG.
    - Optionally serves and populates a content-addressed memory + `.npy` disk cache keyed by backend.
    - Strips opaque background/paper/vignette rects while preserving <clipPath> rects.
    - Cleans faint paper-grain corner alpha residue (<= 32) so composited frames have zero box halo.
    - Optionally bakes warm top-edge backlit rim light.
    - Enforces hard alpha visibility assertion `nz > 4000` (pixels with alpha > 15) so
      empty or broken-clipPath puppets fail loudly instead of silently rendering blank frames.
    """
    resolved_backend = get_active_raster_backend(raster_backend)
    resolved_dir: Optional[str] = None
    svg_key: Optional[str] = None
    if use_cache:
        resolved_dir = _resolve_cache_dir(cache_dir)
        svg_key = _compute_svg_cache_key(
            svg,
            width,
            height,
            prebake_rim,
            raster_backend=resolved_backend,
            iro_tore=bool(iro_tore),
            light_azimuth_deg=light_azimuth_deg,
            light_elevation_deg=light_elevation_deg,
        )
        cached_arr, source = _cache_get(resolved_dir, svg_key)
        with _CACHE_LOCK:
            _CACHE_STATS["cache_dir"] = resolved_dir
            if cached_arr is not None:
                _CACHE_STATS["hits"] += 1
                if source == "mem":
                    _CACHE_STATS["mem_hits"] += 1
                elif source == "disk":
                    _CACHE_STATS["disk_hits"] += 1
                return cached_arr
            _CACHE_STATS["misses"] += 1

    clean_svg = strip_puppet_bg_rects(svg, width, height)
    if iro_tore:
        clean_svg = apply_iro_tore_svg(clean_svg)
    arr: Optional[np.ndarray] = None
    nz = 0

    if resolved_backend == "resvg" and resvg_py is not None:
        try:
            png_bytes = resvg_py.svg_to_bytes(
                svg_string=re.sub(r'\bfilter\s*=\s*["\'][^"\']*["\']', '', re.sub(r'<filter\b[^>]*>.*?</filter>', '', clean_svg, flags=re.S)),
                width=int(width),
                height=int(height),
                skip_system_fonts=("<text" not in clean_svg),
            )
            arr_candidate, nz_candidate = _png_bytes_to_clean_rgba(png_bytes)
            if nz_candidate > 4000:
                arr = arr_candidate
                nz = nz_candidate
        except Exception:
            arr = None

    if arr is None:
        png_bytes = cairosvg.svg2png(
            bytestring=clean_svg.encode("utf-8"),
            output_width=int(width),
            output_height=int(height),
        )
        arr, nz = _png_bytes_to_clean_rgba(png_bytes)

    assert nz > 4000, (
        f"Puppet visibility check failed: only {nz} visible pixels (alpha > 15), "
        f"expected nz > 4000 for {width}x{height} frame"
    )

    if prebake_rim:
        arr = _apply_warm_rim_light(
            arr,
            light_azimuth_deg=light_azimuth_deg,
            light_elevation_deg=light_elevation_deg,
        )

    if use_cache and resolved_dir is not None and svg_key is not None:
        _cache_put(resolved_dir, svg_key, arr)
        return arr.copy()

    return arr


# ---------------------------------------------------------------------------
# 3. Multi-Core Parallel Vector Character Sequence Renderer
# ---------------------------------------------------------------------------
def _render_single_frame_worker(spec: Dict[str, Any], *, iro_tore: Optional[bool] = None) -> np.ndarray:
    """Worker entrypoint: synthesizes and rasterizes one real vector puppet frame."""
    _worker_init()
    import puppet_quick_api as pqa

    actor = spec["actor"]
    view = spec.get("view", "3/4")
    emotion = spec.get("emotion", "determined")
    width = int(spec.get("width", 540))
    height = int(spec.get("height", 540))
    uid = spec.get("uid", "pvr")
    prebake_rim = bool(spec.get("prebake_rim", True))

    kwargs: Dict[str, Any] = {
        "view": view,
        "emotion": emotion,
        "width": width,
        "height": height,
        "bg": "none",
        "hd_anime": False,
        "uid": uid,
    }

    # Forward full animation, facial acting, head-follow, secondary-motion, and garment controls
    for key in _WORKER_FORWARD_KEYS:
        if key in spec and spec[key] is not None:
            kwargs[key] = spec[key]

    resolved_iro_tore = bool(iro_tore if iro_tore is not None else spec.get("iro_tore", False))
    svg = pqa.quick_character(actor, **kwargs)
    _la = spec.get("light_azimuth_deg")
    _le = spec.get("light_elevation_deg")
    return rasterize_svg_rgba_fast(
        svg,
        width,
        height,
        prebake_rim=prebake_rim,
        use_cache=False,
        raster_backend=spec.get("raster_backend"),
        iro_tore=resolved_iro_tore,
        light_azimuth_deg=(-45.0 if _la is None else float(_la)),
        light_elevation_deg=(35.0 if _le is None else float(_le)),
    )


def render_character_sequence_parallel(
    frame_specs: Sequence[Dict[str, Any]],
    *,
    workers: int = 2,
    use_cache: bool = True,
    cache_dir: Optional[Union[str, Path]] = None,
    raster_backend: Optional[str] = None,
    iro_tore: bool = False,
) -> List[np.ndarray]:
    """
    Synthesize and rasterize a batch of real vector `pqa.quick_character(...)` frames
    in parallel across `workers` CPU processes, with content-addressed memory + `.npy`
    disk caching enabled by default.

    Each item in `frame_specs` is a picklable dict with keys such as:
      {
        "actor": "arjuna",
        "view": "3/4",
        "emotion": "determined",
        "clip": "bow_draw_release",
        "clip_u": 0.25,
        "hold": "gandiva_bow",
        "blink": 0.0,
        "viseme": "rest",
        "mouth_open": 0.0,
        "width": 540,
        "height": 540,
        "uid": "f000",
      }

    Returns a list of HxWx4 uint8 RGBA NumPy arrays in the exact order of `frame_specs`.
    """
    specs_list = [dict(s) for s in frame_specs]
    if not specs_list:
        return []

    for idx, s in enumerate(specs_list):
        if not s.get("uid"):
            s["uid"] = f"pvr_{idx:04d}"
        s["raster_backend"] = get_active_raster_backend(
            raster_backend if raster_backend is not None else s.get("raster_backend")
        )
        s["iro_tore"] = bool(s.get("iro_tore", False) or iro_tore)

    if not use_cache:
        num_workers = max(1, min(int(workers), len(specs_list)))
        if num_workers == 1:
            _worker_init()
            return [_render_single_frame_worker(s) for s in specs_list]
        with ProcessPoolExecutor(
            max_workers=num_workers,
            initializer=_worker_init,
        ) as executor:
            return list(executor.map(_render_single_frame_worker, specs_list))

    resolved_dir = _resolve_cache_dir(cache_dir)
    results: List[Optional[np.ndarray]] = [None] * len(specs_list)
    missing_by_key: Dict[str, Tuple[Dict[str, Any], List[int]]] = {}
    batch_hits = 0
    batch_mem_hits = 0
    batch_disk_hits = 0

    for idx, spec in enumerate(specs_list):
        key = compute_frame_cache_key(spec)
        cached_arr, source = _cache_get(resolved_dir, key)
        if cached_arr is not None:
            results[idx] = cached_arr
            batch_hits += 1
            if source == "mem":
                batch_mem_hits += 1
            elif source == "disk":
                batch_disk_hits += 1
        elif key in missing_by_key:
            missing_by_key[key][1].append(idx)
            batch_hits += 1
            batch_mem_hits += 1
        else:
            missing_by_key[key] = (spec, [idx])

    batch_misses = len(missing_by_key)
    with _CACHE_LOCK:
        _CACHE_STATS["cache_dir"] = resolved_dir
        _CACHE_STATS["hits"] += batch_hits
        _CACHE_STATS["misses"] += batch_misses
        _CACHE_STATS["mem_hits"] += batch_mem_hits
        _CACHE_STATS["disk_hits"] += batch_disk_hits

    # Fast path: 100% cache hit -> skip ProcessPoolExecutor spawn completely!
    if not missing_by_key:
        return [arr for arr in results if arr is not None]

    unique_keys = list(missing_by_key.keys())
    unique_specs = [missing_by_key[k][0] for k in unique_keys]

    num_workers = max(1, min(int(workers), len(unique_specs)))
    if num_workers == 1:
        _worker_init()
        rendered = [_render_single_frame_worker(s) for s in unique_specs]
    else:
        with ProcessPoolExecutor(
            max_workers=num_workers,
            initializer=_worker_init,
        ) as executor:
            rendered = list(executor.map(_render_single_frame_worker, unique_specs))

    for key, arr in zip(unique_keys, rendered):
        _cache_put(resolved_dir, key, arr)
        for target_idx in missing_by_key[key][1]:
            results[target_idx] = arr.copy()

    return [arr for arr in results if arr is not None]


# ---------------------------------------------------------------------------
# 4. Fast In-Place uint16 ROI Alpha-Over Compositor
# ---------------------------------------------------------------------------
def alpha_composite_rgba_onto_rgb(
    canvas_rgb: np.ndarray,
    fg_rgba: np.ndarray,
    dest_xy: Tuple[int, int],
) -> None:
    """
    Fast in-place uint16 ROI alpha-over compositing of an RGBA foreground onto an RGB24 canvas.

    Parameters
    ----------
    canvas_rgb : np.ndarray
        Target HxWx3 uint8 RGB canvas (modified in place).
    fg_rgba : np.ndarray
        Foreground hxw x4 uint8 RGBA image.
    dest_xy : Tuple[int, int]
        Top-left `(x, y)` placement coordinate on `canvas_rgb`.
    """
    x0, y0 = int(dest_xy[0]), int(dest_xy[1])
    ch, cw = canvas_rgb.shape[:2]
    fh, fw = fg_rgba.shape[:2]

    dx0 = max(0, x0)
    dy0 = max(0, y0)
    dx1 = min(cw, x0 + fw)
    dy1 = min(ch, y0 + fh)
    if dx1 <= dx0 or dy1 <= dy0:
        return

    sx0 = dx0 - x0
    sy0 = dy0 - y0
    sx1 = sx0 + (dx1 - dx0)
    sy1 = sy0 + (dy1 - dy0)

    fg_roi = fg_rgba[sy0:sy1, sx0:sx1]
    alpha = fg_roi[:, :, 3:4].astype(np.uint16)
    inv_alpha = np.uint16(255) - alpha
    bg_roi = canvas_rgb[dy0:dy1, dx0:dx1].astype(np.uint16)

    blended = (fg_roi[:, :, :3].astype(np.uint16) * alpha + bg_roi * inv_alpha + np.uint16(255)) >> 8
    canvas_rgb[dy0:dy1, dx0:dx1] = blended.astype(np.uint8)


def extract_svg_sockets(svg: str) -> Dict[str, Any]:
    """Kit v111.0.0: Parse data-sockets JSON from root <svg> preserving both
    2-tuple coordinates {name: (x, y)} and scalar floats (e.g. ground_y, ground_ref_y)."""
    import json as _json
    m = re.search(r"data-sockets='([^']+)'", svg)
    if not m:
        return {}
    try:
        raw = _json.loads(m.group(1))
        out: Dict[str, Any] = {}
        for k, v in raw.items():
            if isinstance(v, (list, tuple)) and len(v) == 2:
                out[k] = (float(v[0]), float(v[1]))
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                out[k] = float(v)
        return out
    except Exception:
        return {}


def _render_single_frame_with_sockets_worker(spec: Dict[str, Any], *, iro_tore: Optional[bool] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
    _worker_init()
    actor = str(spec["actor"])
    w = int(spec.get("width", 540))
    h = int(spec.get("height", 540))
    prebake_rim = bool(spec.get("prebake_rim", True))
    kwargs: Dict[str, Any] = {
        "view": spec.get("view", "3/4"),
        "emotion": spec.get("emotion", "determined"),
        "width": w,
        "height": h,
        "bg": "none",
        "hd_anime": False,
        "uid": spec.get("uid", "pvr"),
    }
    for k in _WORKER_FORWARD_KEYS:
        if k in spec and spec[k] is not None:
            kwargs[k] = spec[k]
    import puppet_quick_api as pqa
    svg = pqa.quick_character(actor, **kwargs)
    sockets = extract_svg_sockets(svg)
    resolved_iro_tore = bool(iro_tore if iro_tore is not None else spec.get("iro_tore", False))
    _la = spec.get("light_azimuth_deg")
    _le = spec.get("light_elevation_deg")
    rgba = rasterize_svg_rgba_fast(
        svg,
        w,
        h,
        prebake_rim=prebake_rim,
        use_cache=False,
        raster_backend=spec.get("raster_backend"),
        iro_tore=resolved_iro_tore,
        light_azimuth_deg=(-45.0 if _la is None else float(_la)),
        light_elevation_deg=(35.0 if _le is None else float(_le)),
    )
    return rgba, sockets


def _normalize_socket_coords(obj: Any) -> Any:
    """Convert JSON-deserialized 2-element numeric [x, y] lists back to (float(x), float(y)) tuples."""
    if isinstance(obj, dict):
        return {k: _normalize_socket_coords(v) for k, v in obj.items()}
    if (
        isinstance(obj, list)
        and len(obj) == 2
        and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in obj)
    ):
        return (float(obj[0]), float(obj[1]))
    if isinstance(obj, list):
        return [_normalize_socket_coords(v) for v in obj]
    return obj


def _sock_cache_get(key: str, cdir: Union[str, Path]) -> Optional[Dict[str, Any]]:
    cdir_str = os.path.abspath(os.fspath(cdir))
    mem_key = (cdir_str, key)
    with _CACHE_LOCK:
        val = _SOCK_MEM_CACHE.get(mem_key)
        if val is not None:
            _SOCK_MEM_CACHE.move_to_end(mem_key)
            return dict(val)
    p = Path(cdir_str) / f"{key}.sock.json"
    if p.exists():
        try:
            data = _normalize_socket_coords(json.loads(p.read_text(encoding="utf-8")))
            with _CACHE_LOCK:
                _SOCK_MEM_CACHE[mem_key] = data
                _SOCK_MEM_CACHE.move_to_end(mem_key)
                while len(_SOCK_MEM_CACHE) > _MEM_CACHE_MAX_ITEMS:
                    _SOCK_MEM_CACHE.popitem(last=False)
            return dict(data)
        except Exception:
            pass
    return None


def _sock_cache_put(key: str, sockets: Dict[str, Any], cdir: Union[str, Path]) -> None:
    cdir_str = os.path.abspath(os.fspath(cdir))
    mem_key = (cdir_str, key)
    with _CACHE_LOCK:
        _SOCK_MEM_CACHE[mem_key] = dict(sockets)
        _SOCK_MEM_CACHE.move_to_end(mem_key)
        while len(_SOCK_MEM_CACHE) > _MEM_CACHE_MAX_ITEMS:
            _SOCK_MEM_CACHE.popitem(last=False)
    try:
        Path(cdir).mkdir(parents=True, exist_ok=True)
        tmp = Path(cdir) / f".{key}.sock.json.tmp.{os.getpid()}.{threading.get_ident()}"
        tmp.write_text(json.dumps(sockets, default=list), encoding="utf-8")
        os.replace(tmp, Path(cdir) / f"{key}.sock.json")
    except Exception:
        pass


def render_character_sequence_with_sockets(
    frame_specs: Sequence[Dict[str, Any]],
    *,
    workers: int = 2,
    use_cache: bool = True,
    cache_dir: Optional[Union[str, Path]] = None,
    raster_backend: Optional[str] = None,
    iro_tore: bool = False,
) -> Tuple[List[np.ndarray], List[Dict[str, Any]]]:
    """Parallel real-vector render returning (rgba_frames, world_sockets_per_frame) with SHA-256 cache."""
    specs_list = [dict(s) for s in frame_specs]
    if not specs_list:
        return [], []
    for s in specs_list:
        s["raster_backend"] = get_active_raster_backend(
            raster_backend if raster_backend is not None else s.get("raster_backend")
        )
        s["iro_tore"] = bool(s.get("iro_tore", False) or iro_tore)
    if not use_cache:
        if workers <= 1 or len(specs_list) <= 1:
            _worker_init()
            res = [_render_single_frame_with_sockets_worker(sp) for sp in specs_list]
        else:
            with ProcessPoolExecutor(max_workers=workers, initializer=_worker_init) as ex:
                res = list(ex.map(_render_single_frame_with_sockets_worker, specs_list))
        return [r[0] for r in res], [r[1] for r in res]

    cdir = _resolve_cache_dir(cache_dir)
    with _CACHE_LOCK:
        _CACHE_STATS["cache_dir"] = cdir
    n = len(specs_list)
    out_rgba: List[Optional[np.ndarray]] = [None] * n
    out_socks: List[Optional[Dict[str, Any]]] = [None] * n
    miss_by_key: Dict[str, Tuple[Dict[str, Any], List[int]]] = {}

    for idx, sp in enumerate(specs_list):
        key = compute_frame_cache_key(sp)
        cached_arr, _src = _cache_get(cdir, key)
        cached_sock = _sock_cache_get(key, cdir) if cached_arr is not None else None
        if cached_arr is not None and cached_sock is not None:
            out_rgba[idx] = cached_arr
            out_socks[idx] = cached_sock
            with _CACHE_LOCK:
                _CACHE_STATS["hits"] += 1
                if _src == "mem":
                    _CACHE_STATS["mem_hits"] += 1
                elif _src == "disk":
                    _CACHE_STATS["disk_hits"] += 1
        else:
            with _CACHE_LOCK:
                _CACHE_STATS["misses"] += 1
            if key not in miss_by_key:
                sp_copy = dict(sp)
                sp_copy["_use_cache"] = False
                miss_by_key[key] = (sp_copy, [idx])
            else:
                miss_by_key[key][1].append(idx)

    if miss_by_key:
        keys_order = list(miss_by_key.keys())
        miss_specs = [miss_by_key[k][0] for k in keys_order]
        if workers <= 1 or len(miss_specs) <= 1:
            _worker_init()
            rendered = [_render_single_frame_with_sockets_worker(sp) for sp in miss_specs]
        else:
            with ProcessPoolExecutor(max_workers=workers, initializer=_worker_init) as ex:
                rendered = list(ex.map(_render_single_frame_with_sockets_worker, miss_specs))
        for k, (arr, sock) in zip(keys_order, rendered):
            _sock_cache_put(k, sock, cdir)
            _cache_put(cdir, k, arr)
            for idx in miss_by_key[k][1]:
                out_rgba[idx] = arr.copy()
                out_socks[idx] = dict(sock)

    return out_rgba, out_socks  # type: ignore[return-value]
