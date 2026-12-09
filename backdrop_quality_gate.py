"""
backdrop_quality_gate.py — Hard Anti-Clip-Art QA Gate for Kit v107.0.0.

Rejects flat/primitive clip-art SVG backdrops (triangle mountains, lollipop
circle trees, plain rectangle pillars) BEFORE a video renders by enforcing
structural SVG complexity and rendered pixel detail benchmarks.

Core public API:
    - BackdropQualityFailure(RuntimeError)
    - count_svg_primitives(svg_str: str) -> Dict[str, int]
    - measure_backdrop_detail(rendered_rgb: np.ndarray) -> Dict[str, float]
    - audit_backdrop_quality(
          svg_str, rendered_rgb, *,
          min_primitives=80, min_bytes=10000, min_entropy=4.8,
          min_edge_energy=3.5, min_gradients=2, strict=True
      ) -> Dict[str, Any]
    - render_svg_to_rgb(svg_str: str, width: int = 960, height: int = 540) -> np.ndarray
"""

from __future__ import annotations

import io
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

__all__ = [
    "BackdropQualityFailure",
    "count_svg_primitives",
    "measure_backdrop_detail",
    "audit_backdrop_quality",
    "render_svg_to_rgb",
]

# Shape primitive tags counted toward vector detail density.
_PRIMITIVE_TAGS: Tuple[str, ...] = (
    "path",
    "polygon",
    "circle",
    "ellipse",
    "rect",
    "line",
    "polyline",
)

# Gradient definition tags counted toward atmospheric/tonal richness.
_GRADIENT_TAGS: Tuple[str, ...] = (
    "linearGradient",
    "radialGradient",
)

# Pre-compiled tag-boundary regexes (e.g. `<line` will never match `<linearGradient`).
_TAG_PATTERNS: Dict[str, re.Pattern[str]] = {
    tag: re.compile(rf"<\s*(?:[a-zA-Z0-9_-]+:)?{tag}(?=[\s/>])", re.IGNORECASE)
    for tag in (_PRIMITIVE_TAGS + _GRADIENT_TAGS)
}


class BackdropQualityFailure(RuntimeError):
    """Raised when a backdrop fails the hard anti-clip-art quality benchmark gate."""

    def __init__(
        self,
        message: str,
        *,
        report: Optional[Dict[str, Any]] = None,
        failures: Optional[List[str]] = None,
    ) -> None:
        super().__init__(message)
        self.report: Dict[str, Any] = report if report is not None else {}
        self.failures: List[str] = list(failures) if failures is not None else []


def count_svg_primitives(svg_str: str) -> Dict[str, int]:
    """Count SVG vector primitives, gradient definitions, and raw UTF-8 byte size.

    Works on both standalone `<svg>...</svg>` documents and SVG scene fragments
    returned by `myth_backdrops.py` / `scenery.py`.

    Returns a dictionary containing:
        - Individual tag counts: `path`, `polygon`, `circle`, `ellipse`,
          `rect`, `line`, `polyline`
        - `total_primitives`: sum of the 7 geometric primitive counts
        - `linearGradient`, `radialGradient`, and `gradients` (their sum)
        - `svg_bytes`: UTF-8 encoded byte length of `svg_str`
    """
    if not isinstance(svg_str, str):
        raise TypeError(f"svg_str must be a str, got {type(svg_str).__name__}")

    counts: Dict[str, int] = {}
    total_primitives = 0
    for tag in _PRIMITIVE_TAGS:
        n = len(_TAG_PATTERNS[tag].findall(svg_str))
        counts[tag] = n
        total_primitives += n

    counts["total_primitives"] = total_primitives

    lin_grads = len(_TAG_PATTERNS["linearGradient"].findall(svg_str))
    rad_grads = len(_TAG_PATTERNS["radialGradient"].findall(svg_str))
    counts["linearGradient"] = lin_grads
    counts["radialGradient"] = rad_grads
    counts["gradients"] = lin_grads + rad_grads
    counts["svg_bytes"] = len(svg_str.encode("utf-8"))
    return counts


def _to_luminance_float64(rendered_rgb: np.ndarray) -> np.ndarray:
    """Convert an RGB/RGBA/grayscale array to Rec. 709 float64 luminance in [0, 255]."""
    arr = np.asarray(rendered_rgb)
    if arr.ndim == 3 and arr.shape[2] >= 3:
        rgb = arr[..., :3].astype(np.float64, copy=False)
        if np.issubdtype(arr.dtype, np.floating) and rgb.size > 0 and float(np.nanmax(rgb)) <= 1.0:
            rgb = rgb * 255.0
        lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    elif arr.ndim == 2:
        lum = arr.astype(np.float64, copy=False)
        if np.issubdtype(arr.dtype, np.floating) and lum.size > 0 and float(np.nanmax(lum)) <= 1.0:
            lum = lum * 255.0
    else:
        raise ValueError(
            f"rendered_rgb must have shape (H, W, 3), (H, W, 4), or (H, W); got {arr.shape}"
        )

    if lum.size == 0:
        raise ValueError("rendered_rgb must not be empty")

    return np.clip(lum, 0.0, 255.0)


def measure_backdrop_detail(rendered_rgb: np.ndarray) -> Dict[str, float]:
    """Measure pixel-level detail and atmospheric stratification using pure NumPy.

    Computes:
        - `shannon_entropy`: 8-bit Rec. 709 luminance histogram entropy in bits [0, 8].
        - `laplacian_edge_energy`: mean absolute discrete 2D 4-neighbor Laplacian
          response `|Y[y-1,x] + Y[y+1,x] + Y[y,x-1] + Y[y,x+1] - 4*Y[y,x]|`.
        - `vertical_depth_contrast`: sum of luminance-mean span and local-contrast
          (std) span across the top 30% (sky), mid 40% (horizon/midground), and
          bottom 30% (ground) bands, verifying atmospheric depth stratification.
        - Per-band diagnostics: `sky_mean_luma`, `mid_mean_luma`, `ground_mean_luma`,
          `sky_std_luma`, `mid_std_luma`, `ground_std_luma`.
    """
    lum = _to_luminance_float64(rendered_rgb)
    h, w = lum.shape

    # 1. 8-bit luminance Shannon entropy (bits)
    lum_u8 = np.clip(np.rint(lum), 0.0, 255.0).astype(np.uint8)
    hist = np.bincount(lum_u8.ravel(), minlength=256)
    nonzero = hist[hist > 0]
    probs = nonzero.astype(np.float64) / float(lum_u8.size)
    shannon_entropy = float(-np.sum(probs * np.log2(probs)))

    # 2. Mean absolute 2D 4-neighbor Laplacian edge energy (pure NumPy)
    if h >= 3 and w >= 3:
        lap = (
            lum[:-2, 1:-1]
            + lum[2:, 1:-1]
            + lum[1:-1, :-2]
            + lum[1:-1, 2:]
            - 4.0 * lum[1:-1, 1:-1]
        )
        laplacian_edge_energy = float(np.mean(np.abs(lap)))
    else:
        laplacian_edge_energy = 0.0

    # 3. Vertical atmospheric stratification across top 30% / mid 40% / bottom 30%
    if h >= 3:
        top_end = max(1, int(round(h * 0.30)))
        bot_start = min(h - 1, max(top_end + 1, int(round(h * 0.70))))
        sky = lum[:top_end, :]
        mid = lum[top_end:bot_start, :]
        ground = lum[bot_start:, :]
    else:
        sky = mid = ground = lum

    sky_mean = float(np.mean(sky))
    mid_mean = float(np.mean(mid))
    ground_mean = float(np.mean(ground))

    sky_std = float(np.std(sky))
    mid_std = float(np.std(mid))
    ground_std = float(np.std(ground))

    mean_span = max(sky_mean, mid_mean, ground_mean) - min(sky_mean, mid_mean, ground_mean)
    std_span = max(sky_std, mid_std, ground_std) - min(sky_std, mid_std, ground_std)
    vertical_depth_contrast = float(mean_span + std_span)

    return {
        "shannon_entropy": shannon_entropy,
        "laplacian_edge_energy": laplacian_edge_energy,
        "vertical_depth_contrast": vertical_depth_contrast,
        "sky_mean_luma": sky_mean,
        "mid_mean_luma": mid_mean,
        "ground_mean_luma": ground_mean,
        "sky_std_luma": sky_std,
        "mid_std_luma": mid_std,
        "ground_std_luma": ground_std,
    }


def audit_backdrop_quality(
    svg_str: str,
    rendered_rgb: np.ndarray,
    *,
    min_primitives: int = 80,
    min_bytes: int = 10000,
    min_entropy: float = 4.8,
    min_edge_energy: float = 3.5,
    min_gradients: int = 2,
    strict: bool = True,
) -> Dict[str, Any]:
    """Run the hard anti-clip-art benchmark gate on an SVG backdrop and its raster.

    Checks all five required thresholds:
        1. `total_primitives >= min_primitives`
        2. `svg_bytes >= min_bytes`
        3. `gradients >= min_gradients`
        4. `shannon_entropy >= min_entropy`
        5. `laplacian_edge_energy >= min_edge_energy`

    Raises:
        BackdropQualityFailure: If `strict=True` and ANY threshold fails.

    Returns:
        Structured audit report dictionary with `passed`, `svg_metrics`,
        `image_metrics`, `thresholds`, `checks`, and `failures`.
    """
    svg_metrics = count_svg_primitives(svg_str)
    image_metrics = measure_backdrop_detail(rendered_rgb)

    checks: Dict[str, bool] = {
        "primitives": svg_metrics["total_primitives"] >= min_primitives,
        "svg_bytes": svg_metrics["svg_bytes"] >= min_bytes,
        "gradients": svg_metrics["gradients"] >= min_gradients,
        "shannon_entropy": image_metrics["shannon_entropy"] >= min_entropy,
        "laplacian_edge_energy": image_metrics["laplacian_edge_energy"] >= min_edge_energy,
    }

    failures: List[str] = []
    if not checks["primitives"]:
        failures.append(
            f"total_primitives={svg_metrics['total_primitives']} < min_primitives={min_primitives}"
        )
    if not checks["svg_bytes"]:
        failures.append(
            f"svg_bytes={svg_metrics['svg_bytes']} < min_bytes={min_bytes}"
        )
    if not checks["gradients"]:
        failures.append(
            f"gradients={svg_metrics['gradients']} < min_gradients={min_gradients}"
        )
    if not checks["shannon_entropy"]:
        failures.append(
            f"shannon_entropy={image_metrics['shannon_entropy']:.4f} < min_entropy={min_entropy}"
        )
    if not checks["laplacian_edge_energy"]:
        failures.append(
            f"laplacian_edge_energy={image_metrics['laplacian_edge_energy']:.4f} "
            f"< min_edge_energy={min_edge_energy}"
        )

    passed = len(failures) == 0
    report: Dict[str, Any] = {
        "passed": passed,
        "strict": strict,
        "svg_metrics": svg_metrics,
        "image_metrics": image_metrics,
        "thresholds": {
            "min_primitives": min_primitives,
            "min_bytes": min_bytes,
            "min_gradients": min_gradients,
            "min_entropy": min_entropy,
            "min_edge_energy": min_edge_energy,
        },
        "checks": checks,
        "failures": failures,
    }

    if strict and not passed:
        raise BackdropQualityFailure(
            "Backdrop rejected by anti-clip-art QA gate: " + "; ".join(failures),
            report=report,
            failures=failures,
        )

    return report


def render_svg_to_rgb(svg_str: str, width: int = 960, height: int = 540) -> np.ndarray:
    """Rasterize an SVG document or fragment into an `(H, W, 3)` uint8 RGB array.

    Automatically wraps SVG fragments (such as outputs from `myth_backdrops.py`)
    in a properly namespaced `<svg>` root element before invoking `cairosvg`.
    """
    import cairosvg
    from PIL import Image

    doc = svg_str
    if "<svg" not in doc[:256].lower():
        doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
            f"{doc}</svg>"
        )

    png_bytes = cairosvg.svg2png(
        bytestring=doc.encode("utf-8"),
        output_width=width,
        output_height=height,
    )
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    return np.asarray(img, dtype=np.uint8)


def _run_self_tests() -> None:
    """Execute built-in unit tests against primitive clip-art and real kit backdrops."""
    import myth_backdrops

    # 1. Primitive 12-line clip-art SVG (2 polygons + 2 circles + 2 rects)
    clip_art_svg = "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540">',
            '  <rect x="0" y="0" width="960" height="360" fill="#87CEEB"/>',
            '  <rect x="0" y="360" width="960" height="180" fill="#4CAF50"/>',
            '  <polygon points="80,360 280,120 480,360" fill="#795548"/>',
            '  <polygon points="420,360 660,100 900,360" fill="#6D4C41"/>',
            '  <circle cx="820" cy="90" r="45" fill="#FFEB3B"/>',
            '  <circle cx="200" cy="310" r="35" fill="#2E7D32"/>',
            '  <g id="ground-layer"/>',
            '  <g id="sky-layer"/>',
            '  <g id="tree-layer"/>',
            '  <g id="mountain-layer"/>',
            "</svg>",
        ]
    )
    assert len(clip_art_svg.splitlines()) == 12, "Clip-art fixture must be 12 lines"
    clip_rgb = render_svg_to_rgb(clip_art_svg, width=960, height=540)

    clip_raised = False
    clip_error = ""
    try:
        audit_backdrop_quality(clip_art_svg, clip_rgb, strict=True)
    except BackdropQualityFailure as exc:
        clip_raised = True
        clip_error = str(exc)
        clip_report = exc.report

    assert clip_raised, "Expected BackdropQualityFailure for primitive clip-art SVG!"
    print("[PASS] Test 1 — Primitive 12-line clip-art SVG REJECTED (BackdropQualityFailure raised)")
    print(f"       Error: {clip_error}")
    print(f"       SVG metrics:   {clip_report['svg_metrics']}")
    print(
        f"       Image metrics: entropy={clip_report['image_metrics']['shannon_entropy']:.4f}, "
        f"edge_energy={clip_report['image_metrics']['laplacian_edge_energy']:.4f}, "
        f"vertical_depth_contrast={clip_report['image_metrics']['vertical_depth_contrast']:.4f}"
    )

    # 2. Real high-detail backdrops from myth_backdrops.py
    for backdrop_name in ("kurukshetra_dusk", "kailash_summit", "himalaya_ganga"):
        svg_frag = myth_backdrops.render_backdrop(backdrop_name, w=960, h=540)
        rgb = render_svg_to_rgb(svg_frag, width=960, height=540)
        report = audit_backdrop_quality(svg_frag, rgb, strict=True)
        assert report["passed"] is True, f"Expected {backdrop_name} to pass!"
        sm = report["svg_metrics"]
        im = report["image_metrics"]
        print(f"[PASS] Test 2 ({backdrop_name}) — PASSED hard QA gate")
        print(
            f"       primitives={sm['total_primitives']} "
            f"(path={sm['path']}, polygon={sm['polygon']}, circle={sm['circle']}, "
            f"ellipse={sm['ellipse']}, rect={sm['rect']}, line={sm['line']}, polyline={sm['polyline']}), "
            f"gradients={sm['gradients']} (lin={sm['linearGradient']}, rad={sm['radialGradient']}), "
            f"svg_bytes={sm['svg_bytes']}"
        )
        print(
            f"       shannon_entropy={im['shannon_entropy']:.4f} bits, "
            f"laplacian_edge_energy={im['laplacian_edge_energy']:.4f}, "
            f"vertical_depth_contrast={im['vertical_depth_contrast']:.4f} "
            f"(sky={im['sky_mean_luma']:.1f}±{im['sky_std_luma']:.1f}, "
            f"mid={im['mid_mean_luma']:.1f}±{im['mid_std_luma']:.1f}, "
            f"ground={im['ground_mean_luma']:.1f}±{im['ground_std_luma']:.1f})"
        )


if __name__ == "__main__":
    _run_self_tests()
