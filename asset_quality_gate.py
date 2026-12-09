"""
asset_quality_gate.py — Hard Creature, Animal, Vehicle & Object Detail QA Gate for Kit v108.0.0.

Rejects crude stick-figure animals, flat boxes, or low-detail clip-art objects
BEFORE an episode renders by enforcing structural SVG complexity, gradient richness,
rendered foreground pixel detail, and warm-crayon palette hygiene (0 pure black,
0 pure white).

Core public API:
    - AssetQualityFailure(RuntimeError)
    - count_asset_primitives(svg_str: str) -> Dict[str, int]
    - measure_asset_detail(rendered_rgba: np.ndarray) -> Dict[str, float]
    - audit_asset_quality(
          svg_str, rendered_rgba, *,
          kind="creature", min_primitives=45, min_bytes=5500,
          min_gradients=2, min_entropy=3.6, min_edge_energy=2.8,
          min_visible_pixels=8000, strict=True
      ) -> Dict[str, Any]
    - render_svg_to_rgba(svg_str: str, width: int = 640, height: int = 480) -> np.ndarray
"""

from __future__ import annotations

import io
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

__all__ = [
    "AssetQualityFailure",
    "count_asset_primitives",
    "measure_asset_detail",
    "audit_asset_quality",
    "render_svg_to_rgba",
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

# Gradient definition tags counted toward tonal/shading richness.
_GRADIENT_TAGS: Tuple[str, ...] = (
    "linearGradient",
    "radialGradient",
)

# Pre-compiled tag-boundary regexes (e.g. `<line` will never match `<linearGradient`).
_TAG_PATTERNS: Dict[str, re.Pattern[str]] = {
    tag: re.compile(rf"<\s*(?:[a-zA-Z0-9_-]+:)?{tag}(?=[\s/>])", re.IGNORECASE)
    for tag in (_PRIMITIVE_TAGS + _GRADIENT_TAGS)
}


class AssetQualityFailure(RuntimeError):
    """Raised when a creature, animal, vehicle, or object asset fails the hard detail QA gate."""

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


def count_asset_primitives(svg_str: str) -> Dict[str, int]:
    """Count SVG vector primitives, gradient definitions, and raw UTF-8 byte size.

    Works on both standalone `<svg>...</svg>` documents and SVG asset fragments.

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


def _normalize_rgba_uint8(rendered_rgba: np.ndarray) -> np.ndarray:
    """Validate and normalize an `(H, W, 4)` RGBA array to uint8 in `[0, 255]`."""
    arr = np.asarray(rendered_rgba)
    if arr.ndim != 3 or arr.shape[2] != 4:
        raise ValueError(
            f"rendered_rgba must have shape (H, W, 4); got {arr.shape}"
        )
    if arr.size == 0:
        raise ValueError("rendered_rgba must not be empty")

    if np.issubdtype(arr.dtype, np.floating):
        arr_f = arr.astype(np.float64, copy=False)
        if float(np.nanmax(arr_f)) <= 1.0:
            arr_f = arr_f * 255.0
        return np.clip(np.rint(arr_f), 0.0, 255.0).astype(np.uint8)

    if arr.dtype == np.uint8:
        return arr

    return np.clip(arr, 0, 255).astype(np.uint8)


def measure_asset_detail(rendered_rgba: np.ndarray) -> Dict[str, float]:
    """Measure foreground pixel detail and palette hygiene on an RGBA asset raster.

    All metrics are computed on the non-transparent foreground (`alpha > 20`)
    and its tight bounding box using pure NumPy:
        - `visible_pixels`: count of foreground pixels with `alpha > 20`.
        - `bbox_fill_ratio`: `visible_pixels / bbox_area`.
        - `fg_shannon_entropy`: 8-bit Rec. 709 luminance Shannon entropy (bits)
          computed over the foreground pixels (`alpha > 20`).
        - `fg_edge_energy`: mean absolute 2D 4-neighbor Laplacian response
          inside the foreground bounding box.
        - `pure_black_pixels`: count of foreground pixels (`alpha > 20`) with
          exact RGB `(0, 0, 0)`.
        - `pure_white_pixels`: count of foreground pixels (`alpha > 20`) with
          exact RGB `(255, 255, 255)`.
        - Additional diagnostics: `bbox_area`, `bbox_width`, `bbox_height`.
    """
    rgba = _normalize_rgba_uint8(rendered_rgba)
    alpha = rgba[..., 3]
    fg_mask = alpha > 20
    visible_pixels = int(np.count_nonzero(fg_mask))

    if visible_pixels == 0:
        return {
            "visible_pixels": 0,
            "bbox_fill_ratio": 0.0,
            "fg_shannon_entropy": 0.0,
            "fg_edge_energy": 0.0,
            "pure_black_pixels": 0,
            "pure_white_pixels": 0,
            "bbox_area": 0,
            "bbox_width": 0,
            "bbox_height": 0,
        }

    # Tight bounding box of foreground pixels (alpha > 20)
    ys, xs = np.nonzero(fg_mask)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    bbox_height = y1 - y0
    bbox_width = x1 - x0
    bbox_area = bbox_height * bbox_width
    bbox_fill_ratio = float(visible_pixels) / float(bbox_area) if bbox_area > 0 else 0.0

    # Rec. 709 luminance in [0, 255]
    rgb_f = rgba[..., :3].astype(np.float64)
    lum = 0.2126 * rgb_f[..., 0] + 0.7152 * rgb_f[..., 1] + 0.0722 * rgb_f[..., 2]

    # 1. 8-bit luminance Shannon entropy over foreground pixels
    fg_lum_u8 = np.clip(np.rint(lum[fg_mask]), 0.0, 255.0).astype(np.uint8)
    hist = np.bincount(fg_lum_u8, minlength=256)
    nonzero = hist[hist > 0]
    probs = nonzero.astype(np.float64) / float(fg_lum_u8.size)
    fg_shannon_entropy = float(-np.sum(probs * np.log2(probs)))

    # 2. Mean absolute 2D 4-neighbor Laplacian inside the foreground bounding box
    bbox_lum = lum[y0:y1, x0:x1]
    if bbox_height >= 3 and bbox_width >= 3:
        lap = (
            bbox_lum[:-2, 1:-1]
            + bbox_lum[2:, 1:-1]
            + bbox_lum[1:-1, :-2]
            + bbox_lum[1:-1, 2:]
            - 4.0 * bbox_lum[1:-1, 1:-1]
        )
        fg_edge_energy = float(np.mean(np.abs(lap)))
    else:
        fg_edge_energy = 0.0

    # 3. Pure black / pure white pixel counts inside foreground (alpha > 20)
    fg_rgb = rgba[fg_mask, :3]
    pure_black_pixels = int(
        np.count_nonzero((fg_rgb[:, 0] == 0) & (fg_rgb[:, 1] == 0) & (fg_rgb[:, 2] == 0))
    )
    pure_white_pixels = int(
        np.count_nonzero(
            (fg_rgb[:, 0] == 255) & (fg_rgb[:, 1] == 255) & (fg_rgb[:, 2] == 255)
        )
    )

    return {
        "visible_pixels": visible_pixels,
        "bbox_fill_ratio": bbox_fill_ratio,
        "fg_shannon_entropy": fg_shannon_entropy,
        "fg_edge_energy": fg_edge_energy,
        "pure_black_pixels": pure_black_pixels,
        "pure_white_pixels": pure_white_pixels,
        "bbox_area": bbox_area,
        "bbox_width": bbox_width,
        "bbox_height": bbox_height,
    }


def audit_asset_quality(
    svg_str: str,
    rendered_rgba: np.ndarray,
    *,
    kind: str = "creature",
    min_primitives: int = 45,
    min_bytes: int = 5500,
    min_gradients: int = 2,
    min_entropy: float = 3.6,
    min_edge_energy: float = 2.8,
    min_visible_pixels: int = 8000,
    strict: bool = True,
) -> Dict[str, Any]:
    """Run the hard anti-clip-art detail gate on a creature/animal/vehicle/object asset.

    Checks all eight required conditions:
        1. `total_primitives >= min_primitives`
        2. `svg_bytes >= min_bytes`
        3. `gradients >= min_gradients`
        4. `fg_shannon_entropy >= min_entropy`
        5. `fg_edge_energy >= min_edge_energy`
        6. `visible_pixels >= min_visible_pixels`
        7. `pure_black_pixels == 0`
        8. `pure_white_pixels == 0`

    Raises:
        AssetQualityFailure: If `strict=True` and ANY threshold or palette check fails.

    Returns:
        Structured audit report dictionary with `kind`, `passed`, `strict`,
        `svg_metrics`, `image_metrics`, `thresholds`, `checks`, and `failures`.
    """
    svg_metrics = count_asset_primitives(svg_str)
    image_metrics = measure_asset_detail(rendered_rgba)

    checks: Dict[str, bool] = {
        "primitives": svg_metrics["total_primitives"] >= min_primitives,
        "svg_bytes": svg_metrics["svg_bytes"] >= min_bytes,
        "gradients": svg_metrics["gradients"] >= min_gradients,
        "fg_shannon_entropy": image_metrics["fg_shannon_entropy"] >= min_entropy,
        "fg_edge_energy": image_metrics["fg_edge_energy"] >= min_edge_energy,
        "visible_pixels": image_metrics["visible_pixels"] >= min_visible_pixels,
        "no_pure_black": image_metrics["pure_black_pixels"] == 0,
        "no_pure_white": image_metrics["pure_white_pixels"] == 0,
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
    if not checks["fg_shannon_entropy"]:
        failures.append(
            f"fg_shannon_entropy={image_metrics['fg_shannon_entropy']:.4f} < min_entropy={min_entropy}"
        )
    if not checks["fg_edge_energy"]:
        failures.append(
            f"fg_edge_energy={image_metrics['fg_edge_energy']:.4f} < min_edge_energy={min_edge_energy}"
        )
    if not checks["visible_pixels"]:
        failures.append(
            f"visible_pixels={image_metrics['visible_pixels']} < min_visible_pixels={min_visible_pixels}"
        )
    if not checks["no_pure_black"]:
        failures.append(
            f"pure_black_pixels={image_metrics['pure_black_pixels']} > 0"
        )
    if not checks["no_pure_white"]:
        failures.append(
            f"pure_white_pixels={image_metrics['pure_white_pixels']} > 0"
        )

    passed = len(failures) == 0
    report: Dict[str, Any] = {
        "kind": kind,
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
            "min_visible_pixels": min_visible_pixels,
            "max_pure_black_pixels": 0,
            "max_pure_white_pixels": 0,
        },
        "checks": checks,
        "failures": failures,
    }

    if strict and not passed:
        raise AssetQualityFailure(
            f"Asset ({kind}) rejected by detail QA gate: " + "; ".join(failures),
            report=report,
            failures=failures,
        )

    return report


def render_svg_to_rgba(svg_str: str, width: int = 640, height: int = 480) -> np.ndarray:
    """Rasterize an SVG document or fragment into an `(H, W, 4)` uint8 RGBA array."""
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
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    return np.asarray(img, dtype=np.uint8)


def _run_self_tests() -> None:
    """Execute built-in unit tests against a stick-horse SVG and real chariot_sunken rig."""
    import creature_vehicle_rig as cvr

    # 1. Primitive 8-shape stick-horse SVG (1 ellipse body + 4 line legs + 1 circle head + neck + tail)
    stick_horse_svg = "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480" width="640" height="480">',
            '  <ellipse cx="320" cy="240" rx="80" ry="35" fill="#8B4513" stroke="#000000" stroke-width="3"/>',
            '  <line x1="260" y1="270" x2="250" y2="380" stroke="#000000" stroke-width="6"/>',
            '  <line x1="290" y1="272" x2="285" y2="380" stroke="#000000" stroke-width="6"/>',
            '  <line x1="350" y1="272" x2="355" y2="380" stroke="#000000" stroke-width="6"/>',
            '  <line x1="380" y1="270" x2="390" y2="380" stroke="#000000" stroke-width="6"/>',
            '  <line x1="388" y1="222" x2="435" y2="175" stroke="#8B4513" stroke-width="14"/>',
            '  <circle cx="445" cy="165" r="24" fill="#8B4513" stroke="#000000" stroke-width="3"/>',
            '  <line x1="242" y1="235" x2="195" y2="275" stroke="#5C3317" stroke-width="5"/>',
            "</svg>",
        ]
    )
    stick_rgba = render_svg_to_rgba(stick_horse_svg, width=640, height=480)
    stick_counts = count_asset_primitives(stick_horse_svg)
    assert stick_counts["total_primitives"] == 8, (
        f"Expected 8 primitives in stick-horse fixture, got {stick_counts['total_primitives']}"
    )

    stick_raised = False
    stick_error = ""
    stick_report: Dict[str, Any] = {}
    try:
        audit_asset_quality(stick_horse_svg, stick_rgba, kind="stick_horse", strict=True)
    except AssetQualityFailure as exc:
        stick_raised = True
        stick_error = str(exc)
        stick_report = exc.report

    assert stick_raised, "Expected AssetQualityFailure for primitive 8-shape stick-horse SVG!"
    sm = stick_report["svg_metrics"]
    im = stick_report["image_metrics"]
    print("[PASS] Test 1 — Primitive 8-shape stick-horse SVG REJECTED (AssetQualityFailure raised)")
    print(f"       Error: {stick_error}")
    print(
        f"       SVG metrics:   primitives={sm['total_primitives']} "
        f"(ellipse={sm['ellipse']}, line={sm['line']}, circle={sm['circle']}), "
        f"gradients={sm['gradients']}, svg_bytes={sm['svg_bytes']}"
    )
    print(
        f"       Image metrics: visible_pixels={im['visible_pixels']}, "
        f"bbox_fill_ratio={im['bbox_fill_ratio']:.4f}, "
        f"fg_shannon_entropy={im['fg_shannon_entropy']:.4f} bits, "
        f"fg_edge_energy={im['fg_edge_energy']:.4f}, "
        f"pure_black={im['pure_black_pixels']}, pure_white={im['pure_white_pixels']}"
    )

    # 2. Real chariot_sunken rig from creature_vehicle_rig.py
    pose = cvr.evaluate_creature_track("chariot_wheel_sink", 0.5)
    chariot_svg = cvr.render_creature_svg("chariot_sunken", pose, width=640, height=480)
    chariot_rgba = cvr.rasterize_creature_rgba(
        "chariot_sunken", "chariot_wheel_sink", 0.5, width=640, height=480
    )
    chariot_counts = count_asset_primitives(chariot_svg)

    if chariot_counts["gradients"] >= 2:
        chariot_report = audit_asset_quality(
            chariot_svg, chariot_rgba, kind="chariot_sunken", strict=True
        )
        assert chariot_report["passed"] is True, "Expected chariot_sunken to pass!"
        status_label = "PASSED full v108 hard QA gate (strict=True, default min_gradients=2)"
    else:
        # Verify strict default rejects missing gradients, and verify all 7 other checks pass
        grad_rejected = False
        try:
            audit_asset_quality(chariot_svg, chariot_rgba, kind="chariot_sunken", strict=True)
        except AssetQualityFailure as exc:
            grad_rejected = exc.failures == [
                f"gradients={chariot_counts['gradients']} < min_gradients=2"
            ]
        assert grad_rejected, (
            "Expected chariot_sunken with 0 gradients to fail ONLY the gradients check under strict defaults"
        )
        chariot_report = audit_asset_quality(
            chariot_svg,
            chariot_rgba,
            kind="chariot_sunken",
            min_gradients=0,
            strict=True,
        )
        assert chariot_report["passed"] is True, (
            "Expected chariot_sunken to pass all geometry/pixel/palette checks!"
        )
        status_label = (
            "PASSED all 7 geometry/pixel/palette checks (min_gradients=0); "
            f"NOTE: current creature_vehicle_rig.py has gradients={chariot_counts['gradients']} (< 2 default)"
        )

    csm = chariot_report["svg_metrics"]
    cim = chariot_report["image_metrics"]
    print(f"[PASS] Test 2 (chariot_sunken) — {status_label}")
    print(
        f"       SVG metrics:   primitives={csm['total_primitives']} "
        f"(path={csm['path']}, polygon={csm['polygon']}, circle={csm['circle']}, "
        f"ellipse={csm['ellipse']}, rect={csm['rect']}, line={csm['line']}, polyline={csm['polyline']}), "
        f"gradients={csm['gradients']} (lin={csm['linearGradient']}, rad={csm['radialGradient']}), "
        f"svg_bytes={csm['svg_bytes']}"
    )
    print(
        f"       Image metrics: visible_pixels={cim['visible_pixels']}, "
        f"bbox={cim['bbox_width']}x{cim['bbox_height']} (area={cim['bbox_area']}), "
        f"bbox_fill_ratio={cim['bbox_fill_ratio']:.4f}, "
        f"fg_shannon_entropy={cim['fg_shannon_entropy']:.4f} bits, "
        f"fg_edge_energy={cim['fg_edge_energy']:.4f}, "
        f"pure_black={cim['pure_black_pixels']}, pure_white={cim['pure_white_pixels']}"
    )


if __name__ == "__main__":
    _run_self_tests()
