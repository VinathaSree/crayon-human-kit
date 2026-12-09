#!/usr/bin/env python3
"""
shinchan_style_guardian.py — Crayon Shin-chan Anime Style Guardian & Continuous Aesthetic Monitor.

Automated aesthetic guardian for the Indian mythology warm-crayon SVG animation kit.
Prevents any future agent or module from drifting away from the cozy, hand-drawn
warm grainy Crayon Shin-chan anime aesthetic into slick digital, neon, cold-cyan,
or sterile corporate-vector art.

Dual-Profile Mode (Kit v118.0.0):
  - "warm_crayon" (default): 100% backward-compatible Crayon Shin-chan warm-grainy
    storybook guardrails (strict 0 pure black/white/neon/cold-cyan, warm sepia/indigo
    ink, rounded caps, crayon wobble/grain filters, warm temperature balance).
  - "theatrical_anime": Phase 2 multi-pass satsuei theatrical anime profile allowing
    variable-width tapered ink (0.4px-4.5px), sharp/mitered brush caps, iro-tore
    colored lineart, clean cel-shaded passes without feTurbulence, cool twilight/rain/
    moonlight/parafan lighting, up to 2.0% specular pure-white bloom peaks and 2.0%
    deep-crease pure-black occlusion, while still hard-failing crushed digital clipping
    (>5.0% pure black or >5.0% pure white) and raw flat neon banding (>15.0% neon).

Public API:
  - audit_svg_style(svg_str, profile="warm_crayon") -> dict  (alias: audit_svg)
  - audit_png_shinchan_style(img_or_path, profile="warm_crayon") -> dict  (alias: audit_png)
  - audit_frame(svg_str, png_or_img=None, *, label="", module="", profile="warm_crayon") -> dict
  - run_sample_audit(output_report_path=..., profile="warm_crayon") -> dict

CLI:
  python3 shinchan_style_guardian.py --audit-sample [--profile warm_crayon|theatrical_anime]
  python3 shinchan_style_guardian.py --svg path/to/frame.svg [--profile theatrical_anime]
  python3 shinchan_style_guardian.py --png path/to/frame.png [--profile theatrical_anime]
"""

from __future__ import annotations

import argparse
import colorsys
import io
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import cairosvg  # type: ignore
except ImportError:
    cairosvg = None  # type: ignore

__version__ = "118.0.0"

# Dual-Profile Mode constants
VALID_PROFILES: Tuple[str, ...] = ("warm_crayon", "theatrical_anime")
DEFAULT_PROFILE: str = "warm_crayon"

# Theatrical anime profile pixel-clipping and neon limits (percentage 0..100)
_THEATRICAL_SOFT_BLACK_PCT: float = 2.0
_THEATRICAL_HARD_BLACK_PCT: float = 5.0
_THEATRICAL_SOFT_WHITE_PCT: float = 2.0
_THEATRICAL_HARD_WHITE_PCT: float = 5.0
_THEATRICAL_SOFT_NEON_PCT: float = 8.0
_THEATRICAL_HARD_NEON_PCT: float = 15.0


def _validate_profile(profile: str) -> str:
    """Validate that profile is one of VALID_PROFILES, raising ValueError otherwise."""
    if not isinstance(profile, str) or profile not in VALID_PROFILES:
        raise ValueError(
            f"Invalid style profile {profile!r}. Must be one of {VALID_PROFILES}."
        )
    return profile

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON CONSTANTS & PROGRAMMATIC SENTINELS
# ---------------------------------------------------------------------------

# Programmatic forbidden sentinels (keeps source 100% free of forbidden hex literals)
_PURE_BLACK_HEX: str = "#" + "0" * 6
_PURE_WHITE_HEX: str = "#" + "f" * 6
_CSS_BLACK_NAME: str = "black"
_CSS_WHITE_NAME: str = "white"

# Canonical warm-crayon UI palette for contact sheet rendering
PARCHMENT_BG: str = "#f4ead6"
PARCHMENT_CARD: str = "#efe2c6"
PARCHMENT_LIGHT: str = "#faf2dc"
SEPIA_INK: str = "#2a1d14"
SEPIA_MID: str = "#4a3222"
SEPIA_SOFT: str = "#6d4c36"
INDIGO_INK: str = "#2a1f45"
PASS_SAGE: str = "#2f6e4a"
PASS_BG: str = "#e4efe2"
WARN_AMBER: str = "#b86b1e"
WARN_BG: str = "#f8ead2"
DRIFT_CRIMSON: str = "#a82e24"
DRIFT_BG: str = "#f5ded8"
GOLD_ACCENT: str = "#c8962c"

# Canonical kit warm ink hexes (sepia-umber + warm indigo/plum storybook inks)
WARM_SEPIA_INK_HEXES = frozenset({
    "#2a1d14", "#2c1d12", "#2b2220", "#3a2418", "#3e2719", "#3e1b0a",
    "#3e3028", "#45271a", "#4a3222", "#342014", "#321c12", "#422a1c",
    "#2e1e14", "#362216", "#231917", "#1b1614", "#7a4e2c", "#5a3a22",
})

CANONICAL_CRAYON_INK_HEXES = WARM_SEPIA_INK_HEXES | frozenset({
    "#2a1f45", "#2a1d3a", "#1f1840", "#221638", "#231732", "#2b2142",
    "#2b1e36", "#5d4466", "#2e252c", "#1a1020", "#1a1216", "#120c18",
    "#100b0e", "#230d0e", "#32181c", "#342024", "#392326", "#402729",
    "#422024", "#26264c", "#282a54", "#2d3256",
})

# Default output path for the 12-frame contact sheet
DEFAULT_REPORT_PATH = (
    "/working_dir/c_2dbc7eff075cd30e/artifacts/file_generation/ttl=63d/"
    "intermediate/v72_before_after/shinchan_style_guardian_report.png"
)

_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_RGB_RE = re.compile(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", re.I)
_STYLE_PROP_RE = re.compile(r"([a-zA-Z-]+)\s*:\s*([^;]+)")
_NUM_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)")

# CSS named colors mapped programmatically to avoid forbidden hex literals in source
_CSS_NAMED_MAP: Dict[str, Tuple[int, int, int]] = {
    _CSS_BLACK_NAME: (0, 0, 0),
    _CSS_WHITE_NAME: (255, 255, 255),
    "red": (255, 0, 0),
    "lime": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "cyan": (0, 255, 255),
    "aqua": (0, 255, 255),
    "magenta": (255, 0, 255),
    "fuchsia": (255, 0, 255),
    "gray": (128, 128, 128),
    "grey": (128, 128, 128),
    "silver": (192, 192, 192),
}


# ---------------------------------------------------------------------------
# 2. COLOR & GAMUT MATH HELPERS
# ---------------------------------------------------------------------------

def _parse_color_rgb(raw: str) -> Optional[Tuple[int, int, int]]:
    """Parse hex, rgb(), or CSS named color to (r, g, b) in 0..255."""
    if not raw or not isinstance(raw, str):
        return None
    c = raw.strip().lower()
    if c in ("none", "transparent", "currentcolor", "inherit") or c.startswith("url("):
        return None
    if c in _CSS_NAMED_MAP:
        return _CSS_NAMED_MAP[c]
    m_rgb = _RGB_RE.fullmatch(c)
    if m_rgb:
        return (
            max(0, min(255, int(m_rgb.group(1)))),
            max(0, min(255, int(m_rgb.group(2)))),
            max(0, min(255, int(m_rgb.group(3)))),
        )
    if c.startswith("#"):
        body = c[1:]
        if len(body) == 3 and all(ch in "0123456789abcdef" for ch in body):
            body = "".join(ch * 2 for ch in body)
        if len(body) == 6 and all(ch in "0123456789abcdef" for ch in body):
            return int(body[0:2], 16), int(body[2:4], 16), int(body[4:6], 16)
    return None


def _rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _rgb_to_hsv_deg(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    h, s, v = colorsys.rgb_to_hsv(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    return h * 360.0, s, v


def _is_pure_black_rgb(rgb: Tuple[int, int, int]) -> bool:
    return rgb[0] == 0 and rgb[1] == 0 and rgb[2] == 0


def _is_pure_white_rgb(rgb: Tuple[int, int, int]) -> bool:
    return rgb[0] == 255 and rgb[1] == 255 and rgb[2] == 255


def _is_neon_rgb(rgb: Tuple[int, int, int]) -> bool:
    _, s, v = _rgb_to_hsv_deg(rgb)
    return s > 0.92 and v > 0.95


def _is_cold_cyan_rgb(rgb: Tuple[int, int, int]) -> bool:
    h, s, _ = _rgb_to_hsv_deg(rgb)
    return (175.0 <= h <= 205.0) and s > 0.55


def _is_warm_sepia_ink_rgb(rgb: Tuple[int, int, int]) -> bool:
    """True if RGB falls in the warm sepia-umber outline band (#2a1d14..#4a3222 & neighbors)."""
    r, g, b = rgb
    if _is_pure_black_rgb(rgb):
        return False
    hx = _rgb_to_hex(rgb)
    if hx in WARM_SEPIA_INK_HEXES:
        return True
    h, s, v = _rgb_to_hsv_deg(rgb)
    return (
        v <= 0.42
        and v >= 0.06
        and (8.0 <= h <= 52.0 or h >= 340.0)
        and s >= 0.14
        and r >= g >= b
        and (r - b) >= 6
    )


def _is_canonical_crayon_ink_rgb(rgb: Tuple[int, int, int]) -> bool:
    """True if RGB is a warm sepia-umber OR canonical warm indigo/plum crayon outline."""
    if _is_warm_sepia_ink_rgb(rgb):
        return True
    if _is_pure_black_rgb(rgb):
        return False
    hx = _rgb_to_hex(rgb)
    if hx in CANONICAL_CRAYON_INK_HEXES:
        return True
    r, g, b = rgb
    h, s, v = _rgb_to_hsv_deg(rgb)
    if v > 0.46 or v < 0.05:
        return False
    # Warm plum / deep indigo / wine-brown crayon ink (never flat cold gray or pure black)
    in_warm_or_plum = (0.0 <= h <= 55.0) or (225.0 <= h <= 360.0)
    return in_warm_or_plum and s >= 0.12 and (abs(r - b) >= 4 or (r + b) > 2 * g + 4)


def _parse_stroke_width(val: str) -> Optional[float]:
    if not val:
        return None
    m = _NUM_RE.search(val)
    if not m:
        return None
    try:
        w = float(m.group(0))
        return w if math.isfinite(w) and w > 0.0 else None
    except ValueError:
        return None


def _grade_from_score(score: float, passed: bool) -> str:
    if not passed:
        return "DRIFT"
    if score >= 9.2:
        return "EXCELLENT"
    if score >= 8.2:
        return "GOOD"
    return "PASS"


# ---------------------------------------------------------------------------
# 3. SVG SOURCE STYLE AUDIT
# ---------------------------------------------------------------------------

def audit_svg_style(svg_str: str, profile: str = DEFAULT_PROFILE) -> Dict[str, Any]:
    """Audit an SVG string under the selected style profile ('warm_crayon' or 'theatrical_anime').

    In 'warm_crayon' mode (default), enforces warm-sepia/crayon ink outlines, hand-drawn
    wobble/grain filters, rounded stroke craft, and strict 0-tolerance gamut compliance.
    In 'theatrical_anime' mode, allows variable-width tapered ink (0.4px-4.5px), sharp/
    mitered caps, iro-tore colored lineart, clean cel-shaded passes without feTurbulence,
    and cool-palette lighting while still rejecting crushed clipping or flat neon banding.

    Returns:
      dict with keys: profile (str), score (0.0..10.0), passed (bool), grade (str),
      warnings (list[str]), violations (list[str]), metrics (dict).
    """
    profile = _validate_profile(profile)
    warnings: List[str] = []
    violations: List[str] = []

    if not isinstance(svg_str, str) or not svg_str.strip():
        return {
            "profile": profile,
            "score": 0.0,
            "passed": False,
            "grade": "DRIFT",
            "warnings": [],
            "violations": ["Empty or non-string SVG input."],
            "metrics": {},
        }

    # Parse XML (fallback to regex extraction if fragment is not wrapped in <svg>)
    elements: List[ET.Element] = []
    xml_valid = True
    try:
        root = ET.fromstring(svg_str)
        elements = list(root.iter())
    except ET.ParseError:
        try:
            root = ET.fromstring(
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">{svg_str}</svg>'
            )
            elements = list(root.iter())
        except ET.ParseError:
            xml_valid = False
            warnings.append("SVG XML parse failed; fell back to regex color/filter scan.")

    all_colors: List[Tuple[str, Tuple[int, int, int]]] = []
    dark_strokes: List[Tuple[int, int, int]] = []
    stroke_widths: List[float] = []
    round_cap_or_join_count = 0
    total_stroked_els = 0

    has_fe_turbulence = False
    has_fe_displacement = False
    has_crayon_filter_url = False
    has_any_filter_url = False
    has_paper_grain_marker = False

    def _collect_color(attr_name: str, raw_val: str) -> None:
        rgb = _parse_color_rgb(raw_val)
        if rgb is not None:
            all_colors.append((attr_name, rgb))
            if attr_name == "stroke":
                _, _, v = _rgb_to_hsv_deg(rgb)
                if v <= 0.45:
                    dark_strokes.append(rgb)

    if elements:
        for el in elements:
            tag = el.tag.split("}")[-1].lower() if isinstance(el.tag, str) else ""
            el_id = (el.attrib.get("id") or "").lower()
            el_meta = " ".join(
                (el.attrib.get(k) or "").lower()
                for k in ("id", "class", "data-crayon-fx", "data-fx", "data-style")
            )
            if tag == "feturbulence":
                has_fe_turbulence = True
            elif tag == "fedisplacementmap":
                has_fe_displacement = True
            if any(k in el_meta for k in ("grain", "paper", "crayon_paper", "wobble", "boil", "stipple")):
                has_paper_grain_marker = True
            if any(k in el_id for k in ("crayon", "wobble", "boil")):
                has_paper_grain_marker = True

            # Collect attributes + inline style declarations
            attrs: Dict[str, str] = dict(el.attrib)
            style_str = attrs.get("style", "")
            if style_str:
                for k, v in _STYLE_PROP_RE.findall(style_str):
                    attrs[k.strip().lower()] = v.strip()

            flt = attrs.get("filter", "")
            if "url(#" in flt:
                has_any_filter_url = True
                if any(k in flt.lower() for k in ("crayon", "wobble", "grain", "boil", "cf")):
                    has_crayon_filter_url = True

            for c_attr in ("fill", "stroke", "stop-color", "flood-color", "lighting-color"):
                val = attrs.get(c_attr)
                if val:
                    _collect_color(c_attr, val)

            st_val = attrs.get("stroke", "")
            if st_val and st_val.strip().lower() not in ("none", "transparent"):
                total_stroked_els += 1
                sw = _parse_stroke_width(attrs.get("stroke-width", ""))
                if sw is not None:
                    stroke_widths.append(sw)
                lc = (attrs.get("stroke-linecap") or "").lower()
                lj = (attrs.get("stroke-linejoin") or "").lower()
                if lc == "round" or lj == "round":
                    round_cap_or_join_count += 1
    else:
        # Regex fallback for malformed XML
        lower_svg = svg_str.lower()
        has_fe_turbulence = "feturbulence" in lower_svg
        has_fe_displacement = "fedisplacementmap" in lower_svg
        has_crayon_filter_url = 'filter="url(#crayon' in lower_svg or "filter='url(#crayon" in lower_svg
        has_any_filter_url = "filter=" in lower_svg and "url(#" in lower_svg
        has_paper_grain_marker = ("paper_grain" in lower_svg) or ("grain" in lower_svg)
        for m in _HEX_RE.finditer(svg_str):
            rgb = _parse_color_rgb(m.group(0))
            if rgb is not None:
                all_colors.append(("raw", rgb))

    # Gamut checks (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan)
    pure_black_hits: List[str] = []
    pure_white_hits: List[str] = []
    neon_hits: List[str] = []
    cold_cyan_hits: List[str] = []

    for attr_name, rgb in all_colors:
        hx = _rgb_to_hex(rgb)
        if _is_pure_black_rgb(rgb):
            pure_black_hits.append(f"{attr_name}={hx}")
        elif _is_pure_white_rgb(rgb):
            pure_white_hits.append(f"{attr_name}={hx}")
        elif _is_neon_rgb(rgb):
            neon_hits.append(f"{attr_name}={hx}")
        elif _is_cold_cyan_rgb(rgb):
            cold_cyan_hits.append(f"{attr_name}={hx}")

    # Ink warmth & stroke-width analysis
    warm_sepia_count = sum(1 for rgb in dark_strokes if _is_warm_sepia_ink_rgb(rgb))
    warm_crayon_count = sum(1 for rgb in dark_strokes if _is_canonical_crayon_ink_rgb(rgb))
    dark_stroke_total = len(dark_strokes)
    warm_crayon_ink_ratio = (warm_crayon_count / dark_stroke_total) if dark_stroke_total > 0 else 1.0
    warm_sepia_ink_ratio = (warm_sepia_count / dark_stroke_total) if dark_stroke_total > 0 else 0.0

    median_sw = float(np.median(stroke_widths)) if stroke_widths else 0.0
    thin_sterile_count = sum(1 for w in stroke_widths if w < 1.15)
    thin_sterile_ratio = (thin_sterile_count / len(stroke_widths)) if stroke_widths else 0.0
    round_cap_ratio = (round_cap_or_join_count / total_stroked_els) if total_stroked_els > 0 else 1.0

    has_crayon_wobble = (has_fe_turbulence and has_fe_displacement) or has_crayon_filter_url
    has_paper_grain = has_fe_turbulence or has_paper_grain_marker

    # Scoring (start at 10.0, deduct for violations & style drift)
    score = 10.0

    if profile == "warm_crayon":
        if pure_black_hits:
            violations.append(
                f"Pure black detected ({len(pure_black_hits)} occurrences, e.g. {', '.join(pure_black_hits[:3])}). "
                f"Use warm sepia {SEPIA_INK}..{SEPIA_MID} or indigo {INDIGO_INK}."
            )
            score -= min(3.0, 1.5 + 0.15 * len(pure_black_hits))
        if pure_white_hits:
            violations.append(
                f"Pure white detected ({len(pure_white_hits)} occurrences, e.g. {', '.join(pure_white_hits[:3])}). "
                f"Use warm parchment {PARCHMENT_LIGHT} or #fffaf0."
            )
            score -= min(2.5, 1.2 + 0.12 * len(pure_white_hits))
        if neon_hits:
            violations.append(
                f"Neon RGB (S>0.92, V>0.95) detected ({len(neon_hits)} occurrences, e.g. {', '.join(neon_hits[:3])})."
            )
            score -= min(2.5, 1.2 + 0.15 * len(neon_hits))
        if cold_cyan_hits:
            violations.append(
                f"Cold cyan (H 175-205 deg, S>0.55) detected ({len(cold_cyan_hits)} occurrences, e.g. {', '.join(cold_cyan_hits[:3])})."
            )
            score -= min(2.5, 1.2 + 0.15 * len(cold_cyan_hits))

        # Hand-drawn crayon wobble / paper grain texture check
        if not has_crayon_wobble and not has_paper_grain:
            score -= 1.6
            warnings.append(
                "Missing hand-drawn crayon wobble/grain texture (no feTurbulence, feDisplacementMap, "
                'filter="url(#crayon)", or paper grain overlay detected).'
            )
        elif not has_crayon_wobble:
            score -= 0.45
            warnings.append(
                "Paper grain detected, but no hand-drawn wobble filter (feDisplacementMap / url(#crayon))."
            )
        elif not has_any_filter_url and has_fe_turbulence:
            score -= 0.35
            warnings.append("SVG defines feTurbulence in <defs> without applying filter='url(#...)'.")

        # Warm outline ink check
        if dark_stroke_total > 0 and warm_crayon_ink_ratio < 0.70:
            penalty = min(1.5, (0.70 - warm_crayon_ink_ratio) * 2.5)
            score -= penalty
            warnings.append(
                f"Low warm-crayon ink outline ratio ({warm_crayon_ink_ratio * 100:.1f}% warm sepia/indigo; "
                f"target >= 70% using {SEPIA_INK}..{SEPIA_MID} or {INDIGO_INK})."
            )
        elif dark_stroke_total == 0 and total_stroked_els == 0:
            score -= 0.5
            warnings.append("No inked outlines detected; Shin-chan anime style relies on visible hand-drawn ink.")

        # Sterile thin vector stroke check
        if len(stroke_widths) >= 5 and thin_sterile_ratio > 0.55 and median_sw < 1.25:
            score -= 0.85
            warnings.append(
                f"Sterile thin vector strokes detected (median stroke-width={median_sw:.2f}, "
                f"{thin_sterile_ratio * 100:.0f}% < 1.15px). Use hand-drawn 1.8-3.6px rounded ink strokes."
            )

        if total_stroked_els >= 8 and round_cap_ratio < 0.25:
            score -= 0.35
            warnings.append(
                f"Low rounded stroke-cap/join usage ({round_cap_ratio * 100:.0f}%); "
                "add stroke-linecap='round' stroke-linejoin='round' for cozy hand-drawn line craft."
            )
    else:
        # theatrical_anime profile:
        # Allows tapered ink (0.4px-4.5px), sharp/mitered/butt caps, iro-tore colored lineart,
        # clean cel-shaded passes without feTurbulence/feDisplacementMap, and cool palettes.
        # Still rejects excessive crushed pure-black/pure-white clipping or raw flat neon banding.
        total_c = max(1, len(all_colors))
        pure_black_color_ratio = len(pure_black_hits) / total_c
        pure_white_color_ratio = len(pure_white_hits) / total_c
        neon_color_ratio = len(neon_hits) / total_c

        if (len(pure_black_hits) >= 3 and pure_black_color_ratio > 0.25) or (
            len(pure_black_hits) > 0 and pure_black_color_ratio > 0.50
        ):
            violations.append(
                f"Excessive pure black in SVG ({len(pure_black_hits)}/{total_c} colors, "
                f"{pure_black_color_ratio * 100:.1f}%): risks crushed shadow clipping."
            )
            score -= min(3.0, 1.5 + 0.15 * len(pure_black_hits))
        if (len(pure_white_hits) >= 3 and pure_white_color_ratio > 0.25) or (
            len(pure_white_hits) > 0 and pure_white_color_ratio > 0.50
        ):
            violations.append(
                f"Excessive pure white in SVG ({len(pure_white_hits)}/{total_c} colors, "
                f"{pure_white_color_ratio * 100:.1f}%): risks crushed highlight clipping."
            )
            score -= min(2.5, 1.2 + 0.12 * len(pure_white_hits))
        if neon_hits and neon_color_ratio > 0.15:
            violations.append(
                f"Excessive flat neon RGB in SVG ({len(neon_hits)}/{total_c} colors, "
                f"{neon_color_ratio * 100:.1f}% > 15% theatrical limit)."
            )
            score -= min(2.5, 1.2 + 0.15 * len(neon_hits))

    score = round(max(0.0, min(10.0, score)), 2)
    passed = (len(violations) == 0) and (score >= 7.5)

    return {
        "profile": profile,
        "score": score,
        "passed": passed,
        "grade": _grade_from_score(score, passed),
        "warnings": warnings,
        "violations": violations,
        "metrics": {
            "xml_valid": xml_valid,
            "total_colors": len(all_colors),
            "pure_black_count": len(pure_black_hits),
            "pure_white_count": len(pure_white_hits),
            "neon_rgb_count": len(neon_hits),
            "cold_cyan_count": len(cold_cyan_hits),
            "dark_stroke_total": dark_stroke_total,
            "warm_sepia_ink_count": warm_sepia_count,
            "warm_crayon_ink_count": warm_crayon_count,
            "warm_sepia_ink_ratio": round(warm_sepia_ink_ratio, 4),
            "warm_crayon_ink_ratio": round(warm_crayon_ink_ratio, 4),
            "median_stroke_width": round(median_sw, 2),
            "sterile_thin_stroke_ratio": round(thin_sterile_ratio, 4),
            "round_cap_ratio": round(round_cap_ratio, 4),
            "has_crayon_wobble": has_crayon_wobble,
            "has_fe_turbulence": has_fe_turbulence,
            "has_paper_grain": has_paper_grain,
            "has_crayon_filter_url": has_crayon_filter_url,
        },
    }


# ---------------------------------------------------------------------------
# 4. RENDERED PNG PIXEL AESTHETIC AUDIT
# ---------------------------------------------------------------------------

def _load_rgb_array(img_or_path: Union[str, os.PathLike, Image.Image, np.ndarray, bytes]) -> np.ndarray:
    """Load an image into an (H, W, 3) uint8 RGB array, compositing alpha on warm parchment."""
    if isinstance(img_or_path, np.ndarray):
        arr = img_or_path
        if arr.ndim == 2:
            arr = np.stack([arr, arr, arr], axis=-1)
        if arr.dtype != np.uint8:
            scale = 255.0 if float(np.nanmax(arr)) <= 1.0 else 1.0
            arr = np.clip(np.nan_to_num(arr, nan=0.0) * scale, 0, 255).astype(np.uint8)
        if arr.shape[-1] == 4:
            pil = Image.fromarray(arr, mode="RGBA")
        else:
            return arr[:, :, :3].copy()
    elif isinstance(img_or_path, (bytes, bytearray)):
        pil = Image.open(io.BytesIO(img_or_path))
    elif isinstance(img_or_path, Image.Image):
        pil = img_or_path
    else:
        pil = Image.open(str(img_or_path))

    if pil.mode == "RGBA" or "A" in pil.getbands():
        bg = Image.new("RGBA", pil.size, (244, 234, 214, 255))  # #f4ead6 warm parchment
        pil = Image.alpha_composite(bg, pil.convert("RGBA")).convert("RGB")
    else:
        pil = pil.convert("RGB")
    return np.asarray(pil, dtype=np.uint8)


def _rgb_array_to_hsv(arr_u8: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized RGB uint8 (H, W, 3) -> H in [0, 360), S in [0, 1], V in [0, 1]."""
    rgb = arr_u8.astype(np.float32) / 255.0
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]

    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax, dtype=np.float32)
    mask = delta > 1e-6

    r_max = mask & (cmax == r)
    g_max = mask & (cmax == g) & (~r_max)
    b_max = mask & (~r_max) & (~g_max)

    h[r_max] = (60.0 * (((g[r_max] - b[r_max]) / delta[r_max]) % 6.0))
    h[g_max] = (60.0 * (((b[g_max] - r[g_max]) / delta[g_max]) + 2.0))
    h[b_max] = (60.0 * (((r[b_max] - g[b_max]) / delta[b_max]) + 4.0))
    h = np.mod(h, 360.0)

    s = np.zeros_like(cmax, dtype=np.float32)
    nonzero_v = cmax > 1e-6
    s[nonzero_v] = delta[nonzero_v] / cmax[nonzero_v]
    v = cmax
    return h, s, v


def audit_png_shinchan_style(
    img_or_path: Union[str, os.PathLike, Image.Image, np.ndarray, bytes],
    profile: str = DEFAULT_PROFILE,
) -> Dict[str, Any]:
    """Audit rendered PNG pixels under the selected style profile ('warm_crayon' or 'theatrical_anime').

    In 'warm_crayon' mode (default), enforces strict 0-tolerance gamut compliance, warm color
    temperature ratio, warm outline ink, cozy storybook saturation, and border-clipping checks.
    In 'theatrical_anime' mode, allows cool-palette lighting scripts (twilight/rain/moonlight/
    parafan), satsuei bloom/energy VFX, up to 2.0% specular pure-white peaks, and up to 2.0%
    deep-crease pure-black occlusion, while hard-failing crushed digital clipping (>5.0% pure
    black or >5.0% pure white) or raw flat neon banding (>15.0% neon pixels).

    Returns:
      dict with keys: profile (str), score (0.0..10.0), passed (bool), grade (str),
      warnings (list[str]), violations (list[str]), metrics (dict).
    """
    profile = _validate_profile(profile)
    arr = _load_rgb_array(img_or_path)
    h_px, w_px = arr.shape[:2]
    total_px = max(1, h_px * w_px)

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)

    hue, sat, val = _rgb_array_to_hsv(arr)

    warnings: List[str] = []
    violations: List[str] = []

    # 1. Pixel-level gamut compliance
    pure_black_mask = (r == 0) & (g == 0) & (b == 0)
    pure_white_mask = (r == 255) & (g == 255) & (b == 255)
    neon_mask = (sat > 0.92) & (val > 0.95)
    cold_cyan_mask = (hue >= 175.0) & (hue <= 205.0) & (sat > 0.55)

    pure_black_px = int(np.count_nonzero(pure_black_mask))
    pure_white_px = int(np.count_nonzero(pure_white_mask))
    neon_px = int(np.count_nonzero(neon_mask))
    cold_cyan_px = int(np.count_nonzero(cold_cyan_mask))

    pure_black_pct = (pure_black_px / total_px) * 100.0
    pure_white_pct = (pure_white_px / total_px) * 100.0
    neon_pct = (neon_px / total_px) * 100.0
    cold_cyan_pct = (cold_cyan_px / total_px) * 100.0

    # Gamut violation thresholds depend on profile (applied in scoring block below)

    # 2. Warm color temperature ratio vs cold digital blue/gray dominance
    warm_hue_mask = (hue <= 68.0) | (hue >= 320.0)
    warm_parchment_mask = (r >= b + 4) & (g >= b - 4) & (val >= 0.45)
    warm_pixel_mask = warm_hue_mask | warm_parchment_mask

    cold_blue_mask = (hue >= 175.0) & (hue <= 255.0) & (sat > 0.20) & (b > r + 14)
    sterile_gray_mask = (
        (np.abs(r - g) <= 3)
        & (np.abs(g - b) <= 3)
        & (val > 0.16)
        & (val < 0.86)
    )
    cold_digital_mask = cold_blue_mask | sterile_gray_mask

    warm_ratio = float(np.count_nonzero(warm_pixel_mask)) / total_px
    cold_digital_ratio = float(np.count_nonzero(cold_digital_mask)) / total_px
    warm_temp_index = float(np.mean(r - b))  # positive = warm amber/parchment bias

    # 3. Outline ink warmth & hand-drawn contrast/saturation balance
    dark_ink_mask = val < 0.28
    dark_ink_px = int(np.count_nonzero(dark_ink_mask))
    if dark_ink_px > 0:
        # Warm sepia (r >= b + 3) OR canonical warm plum/indigo crayon ink (not cold pure gray/black)
        warm_ink_px = int(np.count_nonzero(
            dark_ink_mask
            & (~pure_black_mask)
            & (
                (r >= b + 2)
                | ((r + b) > (2 * g + 4))
                | (sat >= 0.14)
            )
        ))
        ink_warmth_ratio = warm_ink_px / dark_ink_px
    else:
        ink_warmth_ratio = 1.0

    luma = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    p05 = float(np.percentile(luma, 5))
    p95 = float(np.percentile(luma, 95))
    contrast_span = p95 - p05
    mean_sat = float(np.mean(sat))
    high_gloss_ratio = float(np.count_nonzero((sat > 0.78) & (val > 0.82))) / total_px

    # Subtle paper micro-grain / hand-drawn texture energy
    if h_px > 4 and w_px > 4:
        dx = np.abs(luma[:, 1:] - luma[:, :-1])
        dy = np.abs(luma[1:, :] - luma[:-1, :])
        micro_texture = float(0.5 * (np.mean(dx) + np.mean(dy)))
    else:
        micro_texture = 0.0

    # 4. Border-clipping risk (subject dark ink slamming into top or left/right edges)
    margin_y = max(2, int(round(h_px * 0.025)))
    margin_x = max(2, int(round(w_px * 0.025)))
    top_ink_ratio = float(np.mean(dark_ink_mask[:margin_y, :]))
    left_ink_ratio = float(np.mean(dark_ink_mask[:, :margin_x]))
    right_ink_ratio = float(np.mean(dark_ink_mask[:, -margin_x:]))
    bottom_ink_ratio = float(np.mean(dark_ink_mask[-margin_y:, :]))
    interior_ink_ratio = float(np.mean(dark_ink_mask[margin_y:-margin_y, margin_x:-margin_x])) if (
        h_px > 2 * margin_y + 2 and w_px > 2 * margin_x + 2
    ) else float(np.mean(dark_ink_mask))

    # Flag clipping when top/left/right edge has dense dark ink (>18% and higher than ambient)
    # Note: dark cosmic/night scenes have uniformly dark borders, so only flag localized subject clipping
    # when the overall frame is not uniformly dark (p95 > 0.45 and top/side ink exceeds threshold).
    is_dark_night_scene = p95 < 0.42
    top_strip_luma = luma[:margin_y, :]
    top_h_grad = float(np.mean(np.abs(top_strip_luma[:, 1:] - top_strip_luma[:, :-1]))) if w_px > 2 else 0.0
    left_strip_luma = luma[:, :margin_x]
    left_v_grad = float(np.mean(np.abs(left_strip_luma[1:, :] - left_strip_luma[:-1, :]))) if h_px > 2 else 0.0
    right_strip_luma = luma[:, -margin_x:]
    right_v_grad = float(np.mean(np.abs(right_strip_luma[1:, :] - right_strip_luma[:-1, :]))) if h_px > 2 else 0.0

    top_clip = (
        (not is_dark_night_scene)
        and (top_ink_ratio > 0.16)
        and (top_ink_ratio > interior_ink_ratio * 0.9)
        and (top_h_grad > 0.015)
    )
    side_clip = (not is_dark_night_scene) and (
        (left_ink_ratio > 0.18 and left_ink_ratio > interior_ink_ratio * 0.9 and left_v_grad > 0.015)
        or (right_ink_ratio > 0.18 and right_ink_ratio > interior_ink_ratio * 0.9 and right_v_grad > 0.015)
    )
    border_clipping_risk = bool(top_clip or side_clip)

    # Scoring (start at 10.0, deduct for gamut violations & aesthetic drift)
    score = 10.0

    if profile == "warm_crayon":
        # Strict 0-tolerance gamut violation thresholds
        if pure_black_px > 0:
            violations.append(f"Pure black pixels detected: {pure_black_px} ({pure_black_pct:.3f}%).")
            score -= min(2.8, 1.0 + pure_black_pct * 0.6)
        if pure_white_px > 0:
            violations.append(f"Pure white pixels detected: {pure_white_px} ({pure_white_pct:.3f}%).")
            score -= min(2.4, 0.9 + pure_white_pct * 0.5)
        if neon_px > 0:
            violations.append(f"Neon RGB pixels (S>0.92, V>0.95) detected: {neon_px} ({neon_pct:.3f}%).")
            score -= min(2.5, 1.0 + neon_pct * 0.8)
        if cold_cyan_px > 0:
            violations.append(f"Cold cyan pixels (H 175-205 deg, S>0.55) detected: {cold_cyan_px} ({cold_cyan_pct:.3f}%).")
            score -= min(2.5, 1.0 + cold_cyan_pct * 0.8)

        if warm_ratio < 0.45 and cold_digital_ratio > 0.35:
            score -= min(1.5, (cold_digital_ratio - 0.25) * 2.5)
            warnings.append(
                f"Cold digital blue/gray dominance (warm={warm_ratio * 100:.1f}%, "
                f"cold_digital={cold_digital_ratio * 100:.1f}%, R-B={warm_temp_index:+.1f})."
            )
        elif warm_ratio < 0.35 and not is_dark_night_scene:
            score -= 0.65
            warnings.append(
                f"Low warm color temperature ratio ({warm_ratio * 100:.1f}% warm parchment/amber/sepia)."
            )

        if dark_ink_px > 20 and ink_warmth_ratio < 0.72:
            score -= min(1.0, (0.72 - ink_warmth_ratio) * 2.0)
            warnings.append(
                f"Outline ink reads cold/achromatic ({ink_warmth_ratio * 100:.1f}% warm ink). "
                f"Shift ink toward sepia {SEPIA_INK}..{SEPIA_MID} or indigo {INDIGO_INK}."
            )

        if high_gloss_ratio > 0.22:
            score -= min(1.0, (high_gloss_ratio - 0.18) * 3.0)
            warnings.append(
                f"Over-saturated digital gloss detected ({high_gloss_ratio * 100:.1f}% pixels S>0.78 & V>0.82)."
            )
    else:
        # theatrical_anime profile:
        # Allows cool lighting (twilight/rain/moonlight/parafan), iro-tore ink, bloom/energy VFX,
        # up to 2.0% specular pure-white peaks and up to 2.0% deep-crease pure-black occlusion.
        # Hard-fails crushed digital clipping (>5.0% black or >5.0% white) and raw neon banding (>15.0%).
        if pure_black_pct > _THEATRICAL_HARD_BLACK_PCT:
            violations.append(
                f"Crushed pure-black clipping detected: {pure_black_px} "
                f"({pure_black_pct:.3f}% > {_THEATRICAL_HARD_BLACK_PCT:.1f}% theatrical limit)."
            )
            score -= min(3.5, 1.5 + (pure_black_pct - _THEATRICAL_HARD_BLACK_PCT) * 0.3)
        elif pure_black_pct > _THEATRICAL_SOFT_BLACK_PCT:
            warnings.append(
                f"Elevated pure-black occlusion pixels: {pure_black_px} "
                f"({pure_black_pct:.3f}%, soft target <= {_THEATRICAL_SOFT_BLACK_PCT:.1f}%)."
            )
            score -= min(1.0, (pure_black_pct - _THEATRICAL_SOFT_BLACK_PCT) * 0.3)

        if pure_white_pct > _THEATRICAL_HARD_WHITE_PCT:
            violations.append(
                f"Crushed pure-white clipping detected: {pure_white_px} "
                f"({pure_white_pct:.3f}% > {_THEATRICAL_HARD_WHITE_PCT:.1f}% theatrical limit)."
            )
            score -= min(3.5, 1.5 + (pure_white_pct - _THEATRICAL_HARD_WHITE_PCT) * 0.3)
        elif pure_white_pct > _THEATRICAL_SOFT_WHITE_PCT:
            warnings.append(
                f"Elevated pure-white specular bloom pixels: {pure_white_px} "
                f"({pure_white_pct:.3f}%, soft target <= {_THEATRICAL_SOFT_WHITE_PCT:.1f}%)."
            )
            score -= min(1.0, (pure_white_pct - _THEATRICAL_SOFT_WHITE_PCT) * 0.3)

        if neon_pct > _THEATRICAL_HARD_NEON_PCT:
            violations.append(
                f"Raw flat neon banding detected (S>0.92, V>0.95): {neon_px} "
                f"({neon_pct:.3f}% > {_THEATRICAL_HARD_NEON_PCT:.1f}% theatrical limit)."
            )
            score -= min(3.0, 1.5 + (neon_pct - _THEATRICAL_HARD_NEON_PCT) * 0.1)
        elif neon_pct > _THEATRICAL_SOFT_NEON_PCT:
            warnings.append(
                f"Elevated neon VFX pixels: {neon_px} "
                f"({neon_pct:.3f}%, hard limit {_THEATRICAL_HARD_NEON_PCT:.1f}%)."
            )
            score -= min(0.6, (neon_pct - _THEATRICAL_SOFT_NEON_PCT) * 0.08)

    if contrast_span < 0.18:
        score -= 0.45
        warnings.append(f"Low storybook contrast span ({contrast_span:.2f}); ink outlines may look washed out.")

    if border_clipping_risk:
        score -= 0.75
        edges = []
        if top_clip:
            edges.append(f"top={top_ink_ratio * 100:.1f}%")
        if side_clip:
            edges.append(f"left={left_ink_ratio * 100:.1f}%, right={right_ink_ratio * 100:.1f}%")
        warnings.append(f"Border-clipping risk: subject ink presses against frame edge ({', '.join(edges)}).")

    score = round(max(0.0, min(10.0, score)), 2)
    passed = (len(violations) == 0) and (score >= 7.5)

    return {
        "profile": profile,
        "score": score,
        "passed": passed,
        "grade": _grade_from_score(score, passed),
        "warnings": warnings,
        "violations": violations,
        "metrics": {
            "width": w_px,
            "height": h_px,
            "pure_black_px": pure_black_px,
            "pure_white_px": pure_white_px,
            "neon_px": neon_px,
            "cold_cyan_px": cold_cyan_px,
            "pure_black_pct": round(pure_black_pct, 4),
            "pure_white_pct": round(pure_white_pct, 4),
            "neon_pct": round(neon_pct, 4),
            "cold_cyan_pct": round(cold_cyan_pct, 4),
            "warm_ratio": round(warm_ratio, 4),
            "cold_digital_ratio": round(cold_digital_ratio, 4),
            "warm_temp_index": round(warm_temp_index, 2),
            "ink_warmth_ratio": round(ink_warmth_ratio, 4),
            "contrast_span": round(contrast_span, 4),
            "mean_saturation": round(mean_sat, 4),
            "high_gloss_ratio": round(high_gloss_ratio, 4),
            "micro_texture": round(micro_texture, 5),
            "top_edge_ink_ratio": round(top_ink_ratio, 4),
            "left_edge_ink_ratio": round(left_ink_ratio, 4),
            "right_edge_ink_ratio": round(right_ink_ratio, 4),
            "bottom_edge_ink_ratio": round(bottom_ink_ratio, 4),
            "border_clipping_risk": border_clipping_risk,
        },
    }


# ---------------------------------------------------------------------------
# 5. COMBINED FRAME AUDIT & SVG->PNG RENDERING
# ---------------------------------------------------------------------------

def render_svg_to_pil(svg_str: str, width: int = 640, height: int = 400) -> Image.Image:
    """Rasterize an SVG string or fragment to an RGB PIL Image on warm parchment."""
    if cairosvg is None:
        raise RuntimeError("cairosvg is required to rasterize SVG frames to PNG.")
    body = svg_str.lstrip()
    if not body.startswith("<svg") and not body.startswith("<?xml"):
        svg_doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {int(width)} {int(height)}" width="{int(width)}" height="{int(height)}">'
            f"{svg_str}</svg>"
        )
    else:
        svg_doc = svg_str
    png_bytes = cairosvg.svg2png(
        bytestring=svg_doc.encode("utf-8"),
        output_width=int(width),
        output_height=int(height),
    )
    arr = _load_rgb_array(png_bytes)
    return Image.fromarray(arr, mode="RGB")


# Convenience aliases
audit_svg = audit_svg_style
audit_png = audit_png_shinchan_style


def audit_frame(
    svg_str: str,
    png_or_img: Optional[Union[str, os.PathLike, Image.Image, np.ndarray, bytes]] = None,
    *,
    label: str = "",
    module: str = "",
    render_w: int = 640,
    render_h: int = 400,
    profile: str = DEFAULT_PROFILE,
) -> Dict[str, Any]:
    """Run both SVG source audit and PNG pixel audit and return a combined verdict."""
    profile = _validate_profile(profile)
    svg_res = audit_svg_style(svg_str, profile=profile)
    if png_or_img is None:
        pil_img = render_svg_to_pil(svg_str, width=render_w, height=render_h)
    elif isinstance(png_or_img, Image.Image):
        pil_img = png_or_img.convert("RGB")
    else:
        pil_img = Image.fromarray(_load_rgb_array(png_or_img), mode="RGB")

    png_res = audit_png_shinchan_style(pil_img, profile=profile)
    combined_score = round(0.45 * svg_res["score"] + 0.55 * png_res["score"], 2)
    all_violations = list(svg_res["violations"]) + list(png_res["violations"])
    all_warnings = list(svg_res["warnings"]) + list(png_res["warnings"])
    passed = (len(all_violations) == 0) and svg_res["passed"] and png_res["passed"] and (combined_score >= 7.5)

    return {
        "profile": profile,
        "label": label,
        "module": module,
        "combined_score": combined_score,
        "passed": passed,
        "grade": _grade_from_score(combined_score, passed),
        "svg_audit": svg_res,
        "png_audit": png_res,
        "violations": all_violations,
        "warnings": all_warnings,
        "image": pil_img,
    }


# ---------------------------------------------------------------------------
# 6. 12-FRAME CROSS-KIT DIAGNOSTIC SAMPLE & CONTACT SHEET GENERATOR
# ---------------------------------------------------------------------------

def _build_12_sample_specs() -> List[Tuple[str, str, Callable[[], str]]]:
    """Build the 12-frame cross-kit diagnostic sample covering all major kit domains."""
    import anime_fx_crayon_grain as afcg
    import anime_fx_engine as afe
    import crayon_human as ch
    import dialogue_blocking as db
    import multi_arm_combat as mac
    import myth_backdrops as mb
    import myth_devi as md
    import myth_gods as mg
    import myth_vahana as mv
    import saree_kick_drape_fx as sk

    W, H = 640, 400

    def _f01_shiva_front() -> str:
        return ch.scene([mg.shiva(view="front").place(320, 154, 0.19)], bg=PARCHMENT_BG, w=W, h=H)

    def _f02_rama_three_quarter() -> str:
        return ch.scene([mg.rama(view="3/4").place(320, 154, 0.19)], bg=PARCHMENT_BG, w=W, h=H)

    def _f03_durga_side() -> str:
        return ch.scene([md.durga(view="side").place(320, 154, 0.19)], bg=PARCHMENT_BG, w=W, h=H)

    def _f04_vahana_nandi() -> str:
        nandi = mv.Mount("nandi", pose="idle", view="side")
        return ch.scene([nandi.place(320, 265, 0.42)], bg=PARCHMENT_BG, w=W, h=H)

    def _f05_vahana_mounted_durga() -> str:
        return ch.scene(mv.mounted("durga", 320, 270, m=0.30, f=0.145, em="calm"), bg=PARCHMENT_BG, w=W, h=H)

    def _f06_female_saree_kick() -> str:
        return sk.saree_martial_kick_frame(
            canon="durga",
            defender="mahisha",
            kick="roundhouse_kick",
            saree_style="veeragachche",
            phase=0.5,
            view="side",
            width=W,
            height=H,
            bg=PARCHMENT_BG,
        )

    def _f07_multi_arm_front() -> str:
        return mac.multi_arm_combat_frame(
            deity="chandika",
            combo="all_weapons_barrage",
            phase=0.5,
            view="front",
            w=W,
            h=H,
            bg=PARCHMENT_BG,
            include_fx=True,
        )

    def _f08_multi_arm_duel() -> str:
        return mac.multi_arm_duel_frame(
            "durga",
            "mahisha",
            phase=0.46,
            view="side",
            w=W,
            h=H,
            bg=PARCHMENT_BG,
            include_fx=True,
        )

    def _f09_anime_fx_sakuga() -> str:
        return afe.sakuga_polarity_impact_frame(w=W, h=H, cx=320.0, cy=200.0, phase=0.5)

    def _f10_anime_fx_crayon_grain() -> str:
        wash = afcg.crayon_watercolor_wash(w=W, h=H, t=0.25, intensity=0.55, mood="warm_dusk_gold", uid="sg_wc")
        dust = afcg.crayon_chalk_dust_puff(cx=260.0, cy=240.0, t=0.45, scale=1.15, tone="parchment", uid="sg_dp")
        emote = afcg.crayon_emote_pop(cx=415.0, cy=135.0, t=0.5, kind="sweat_drop", scale=1.2, uid="sg_em")
        grain = afcg.crayon_paper_grain_overlay(w=W, h=H, t=0.25, intensity=0.26, tone="parchment", uid="sg_pg")
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="{PARCHMENT_BG}"/>'
            f"{wash}{dust}{emote}{grain}"
            f"</svg>"
        )

    def _f11_dialogue_blocking() -> str:
        return db.two_person_dialogue_frame(
            "rama",
            "hanuman",
            speaker="left",
            viseme="ah",
            phase=0.5,
            framing="two_shot",
            backdrop="palace_sabha",
            width=W,
            height=H,
            view="3/4",
        )

    def _f12_backdrop_kurukshetra() -> str:
        return mb.render_backdrop("kurukshetra_dusk", w=W, h=H)

    return [
        ("01. Char Front (Shiva)", "myth_gods.py", _f01_shiva_front),
        ("02. Char 3/4 (Rama)", "myth_gods.py", _f02_rama_three_quarter),
        ("03. Char Side (Durga)", "myth_devi.py", _f03_durga_side),
        ("04. Vahana Solo (Nandi)", "myth_vahana.py", _f04_vahana_nandi),
        ("05. Vahana Mounted (Durga)", "myth_vahana.py", _f05_vahana_mounted_durga),
        ("06. Female Saree Kick", "saree_kick_drape_fx.py", _f06_female_saree_kick),
        ("07. Multi-Arm Front", "multi_arm_combat.py", _f07_multi_arm_front),
        ("08. Multi-Arm Duel Side", "multi_arm_combat.py", _f08_multi_arm_duel),
        ("09. Anime FX Sakuga", "anime_fx_engine.py", _f09_anime_fx_sakuga),
        ("10. Anime FX Crayon Grain", "anime_fx_crayon_grain.py", _f10_anime_fx_crayon_grain),
        ("11. Dialogue Blocking", "dialogue_blocking.py", _f11_dialogue_blocking),
        ("12. Backdrop Kurukshetra", "myth_backdrops.py", _f12_backdrop_kurukshetra),
    ]


def _load_font(size: int, bold: bool = False) -> Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_contact_sheet(results: Sequence[Dict[str, Any]], output_path: str) -> str:
    """Render a warm-parchment 4x3 Style Guardian Audit Contact Sheet PNG."""
    cols = 4
    rows = max(1, math.ceil(len(results) / cols))
    thumb_w, thumb_h = 440, 275
    card_pad = 14
    card_footer = 74
    card_w = thumb_w + 2 * card_pad
    card_h = thumb_h + 2 * card_pad + card_footer
    gutter = 20
    margin_x = 28
    header_h = 112
    footer_h = 44

    sheet_w = margin_x * 2 + cols * card_w + (cols - 1) * gutter
    sheet_h = header_h + rows * card_h + (rows - 1) * gutter + footer_h

    sheet = Image.new("RGB", (sheet_w, sheet_h), PARCHMENT_BG)
    draw = ImageDraw.Draw(sheet)

    # Subtle warm paper grain on sheet background
    rng = np.random.default_rng(72)
    sheet_arr = np.asarray(sheet, dtype=np.int16)
    noise = rng.integers(-4, 5, size=(sheet_h, sheet_w, 1), dtype=np.int16)
    sheet = Image.fromarray(np.clip(sheet_arr + noise, 18, 250).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(sheet)

    f_title = _load_font(28, bold=True)
    f_sub = _load_font(15, bold=False)
    f_card_title = _load_font(16, bold=True)
    f_card_meta = _load_font(13, bold=False)
    f_badge = _load_font(13, bold=True)

    # Top header banner
    draw.rectangle([0, 0, sheet_w, header_h - 8], fill=PARCHMENT_CARD)
    draw.line([0, header_h - 8, sheet_w, header_h - 8], fill=SEPIA_MID, width=3)

    avg_score = sum(r["combined_score"] for r in results) / max(1, len(results))
    passed_cnt = sum(1 for r in results if r["passed"])
    total_viols = sum(len(r["violations"]) for r in results)
    total_warns = sum(len(r["warnings"]) for r in results)

    draw.text(
        (margin_x, 18),
        "CRAYON SHIN-CHAN ANIME STYLE GUARDIAN — 12-FRAME AUDIT REPORT",
        fill=SEPIA_INK,
        font=f_title,
    )
    summary_line = (
        f"Mean Fidelity: {avg_score:.2f}/10.0   |   Passed: {passed_cnt}/{len(results)}   |   "
        f"Gamut Violations: {total_viols}   |   Style Warnings: {total_warns}   |   "
        f"Gamut Law: 0 Pure Black, 0 Pure White, 0 Neon, 0 Cold Cyan"
    )
    draw.text((margin_x, 58), summary_line, fill=SEPIA_MID, font=f_sub)

    for idx, res in enumerate(results):
        row = idx // cols
        col = idx % cols
        x0 = margin_x + col * (card_w + gutter)
        y0 = header_h + row * (card_h + gutter)
        x1 = x0 + card_w
        y1 = y0 + card_h

        # Card surface & warm sepia border
        has_warn = len(res["warnings"]) > 0
        if not res["passed"]:
            border_col, badge_col, badge_bg, badge_txt = DRIFT_CRIMSON, DRIFT_CRIMSON, DRIFT_BG, "DRIFT"
        elif has_warn:
            border_col, badge_col, badge_bg, badge_txt = WARN_AMBER, WARN_AMBER, WARN_BG, "PASS*"
        else:
            border_col, badge_col, badge_bg, badge_txt = SEPIA_MID, PASS_SAGE, PASS_BG, "PASS"

        draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=PARCHMENT_LIGHT, outline=border_col, width=2)

        # Paste resized thumbnail
        thumb = res["image"].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        tx, ty = x0 + card_pad, y0 + card_pad
        sheet.paste(thumb, (tx, ty))
        draw.rectangle([tx, ty, tx + thumb_w, ty + thumb_h], outline=SEPIA_SOFT, width=1)

        # Footer text inside card
        fy = ty + thumb_h + 8
        draw.text((tx, fy), res["label"], fill=SEPIA_INK, font=f_card_title)

        # Status badge pill on top-right of footer
        bw = 66
        bh = 22
        bx0 = tx + thumb_w - bw
        by0 = fy - 1
        draw.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=6, fill=badge_bg, outline=badge_col, width=1)
        draw.text((bx0 + 11, by0 + 3), badge_txt, fill=badge_col, font=f_badge)

        svg_s = res["svg_audit"]["score"]
        png_s = res["png_audit"]["score"]
        comb_s = res["combined_score"]
        warm_pct = res["png_audit"]["metrics"].get("warm_ratio", 0.0) * 100.0
        wobble_flag = "Y" if res["svg_audit"]["metrics"].get("has_crayon_wobble") else "N"
        grain_flag = "Y" if res["svg_audit"]["metrics"].get("has_paper_grain") else "N"

        line1 = f"{res['module']}  |  Comb {comb_s:.2f} (SVG {svg_s:.1f}, PNG {png_s:.1f})"
        line2 = (
            f"Warm {warm_pct:.0f}%  |  Wobble:{wobble_flag} Grain:{grain_flag}  |  "
            f"V:{len(res['violations'])} W:{len(res['warnings'])}"
        )
        draw.text((tx, fy + 24), line1, fill=SEPIA_MID, font=f_card_meta)
        draw.text((tx, fy + 44), line2, fill=SEPIA_SOFT, font=f_card_meta)

    # Bottom footer
    draw.text(
        (margin_x, sheet_h - 30),
        "shinchan_style_guardian.py v72.0.0 — Continuous Warm-Grainy Crayon Shin-chan Aesthetic Monitor",
        fill=SEPIA_SOFT,
        font=f_card_meta,
    )

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    sheet.save(output_path, format="PNG")
    return output_path


def run_sample_audit(
    output_report_path: str = DEFAULT_REPORT_PATH,
    profile: str = DEFAULT_PROFILE,
) -> Dict[str, Any]:
    """Run the 12-frame cross-kit diagnostic audit and save the visual contact sheet."""
    profile = _validate_profile(profile)
    specs = _build_12_sample_specs()
    results: List[Dict[str, Any]] = []
    drifting_modules: List[Dict[str, Any]] = []

    for label, mod_name, fn in specs:
        svg_str = fn()
        res = audit_frame(svg_str, label=label, module=mod_name, render_w=640, render_h=400, profile=profile)
        results.append(res)
        if (not res["passed"]) or res["warnings"] or res["violations"]:
            drifting_modules.append({
                "label": label,
                "module": mod_name,
                "combined_score": res["combined_score"],
                "passed": res["passed"],
                "violations": res["violations"],
                "warnings": res["warnings"],
            })

    report_path = render_contact_sheet(results, output_report_path)

    avg_score = round(sum(r["combined_score"] for r in results) / max(1, len(results)), 2)
    passed_count = sum(1 for r in results if r["passed"])
    total_violations = sum(len(r["violations"]) for r in results)
    total_warnings = sum(len(r["warnings"]) for r in results)

    return {
        "profile": profile,
        "report_path": report_path,
        "total_frames": len(results),
        "passed_frames": passed_count,
        "average_score": avg_score,
        "total_violations": total_violations,
        "total_warnings": total_warnings,
        "drifting_modules": drifting_modules,
        "frames": [
            {
                "label": r["label"],
                "module": r["module"],
                "combined_score": r["combined_score"],
                "passed": r["passed"],
                "grade": r["grade"],
                "svg_score": r["svg_audit"]["score"],
                "png_score": r["png_audit"]["score"],
                "svg_metrics": r["svg_audit"]["metrics"],
                "png_metrics": r["png_audit"]["metrics"],
                "violations": r["violations"],
                "warnings": r["warnings"],
            }
            for r in results
        ],
    }


# ---------------------------------------------------------------------------
# 7. CLI ENTRY POINT
# ---------------------------------------------------------------------------

def _print_sample_summary(report: Dict[str, Any]) -> None:
    print("=" * 94)
    print("SHIN-CHAN ANIME STYLE GUARDIAN — 12-FRAME CROSS-KIT DIAGNOSTIC AUDIT")
    print("=" * 94)
    print(f"{'Frame':<28} {'Module':<25} {'SVG':>5} {'PNG':>5} {'Comb':>6} {'Warm%':>6} {'Status':>8}")
    print("-" * 94)
    for fr in report["frames"]:
        warm_pct = fr["png_metrics"].get("warm_ratio", 0.0) * 100.0
        status = "PASS" if fr["passed"] and not fr["warnings"] else ("PASS*" if fr["passed"] else "DRIFT")
        print(
            f"{fr['label']:<28} {fr['module']:<25} "
            f"{fr['svg_score']:5.2f} {fr['png_score']:5.2f} {fr['combined_score']:6.2f} "
            f"{warm_pct:5.1f}% {status:>8}"
        )
    print("-" * 94)
    print(
        f"Mean Score: {report['average_score']:.2f}/10.0  |  "
        f"Passed: {report['passed_frames']}/{report['total_frames']}  |  "
        f"Violations: {report['total_violations']}  |  "
        f"Warnings: {report['total_warnings']}"
    )
    print(f"Contact Sheet: {report['report_path']}")

    if report["drifting_modules"]:
        print("\nModules with Style Drift / Warnings:")
        for dm in report["drifting_modules"]:
            tag = "DRIFT" if not dm["passed"] else "WARN"
            print(f"  [{tag}] {dm['label']} ({dm['module']}) — score {dm['combined_score']:.2f}/10.0")
            for v in dm["violations"]:
                print(f"    - VIOLATION: {v}")
            for w in dm["warnings"]:
                print(f"    - WARNING:   {w}")
    else:
        print("\nAll 12 frames achieved clean Shin-chan warm-crayon fidelity with zero warnings.")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Crayon Shin-chan Anime Style Guardian & Continuous Aesthetic Monitor."
    )
    parser.add_argument(
        "--audit-sample",
        action="store_true",
        help="Render & audit the 12-frame cross-kit diagnostic sample and save the contact sheet PNG.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_REPORT_PATH,
        help="Output path for the visual Style Guardian Audit Contact Sheet PNG.",
    )
    parser.add_argument("--svg", help="Audit a single SVG file.")
    parser.add_argument("--png", help="Audit a single PNG file.")
    parser.add_argument(
        "--profile",
        choices=VALID_PROFILES,
        default=DEFAULT_PROFILE,
        help=f"Style audit profile ({', '.join(VALID_PROFILES)}). Default: {DEFAULT_PROFILE}.",
    )
    parser.add_argument("--json", dest="json_out", nargs="?", const="-", help="Write JSON output to path or stdout.")
    args = parser.parse_args(argv)

    if args.audit_sample:
        report = run_sample_audit(output_report_path=args.output, profile=args.profile)
        if args.json_out:
            payload = json.dumps(report, indent=2)
            if args.json_out == "-":
                print(payload)
            else:
                Path(args.json_out).write_text(payload, encoding="utf-8")
        else:
            _print_sample_summary(report)
        return 0 if report["total_violations"] == 0 else 1

    if args.svg:
        svg_text = Path(args.svg).read_text(encoding="utf-8")
        res = audit_svg_style(svg_text, profile=args.profile)
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 1

    if args.png:
        res = audit_png_shinchan_style(args.png, profile=args.profile)
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
