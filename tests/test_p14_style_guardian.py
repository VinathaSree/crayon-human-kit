#!/usr/bin/env python3
"""
tests/test_p14_style_guardian.py — Unit tests for P1.4 Dual-Profile Style Guardian (Kit v118.0.0).

Verifies:
  1. VALID_PROFILES and default profile ("warm_crayon") backward compatibility.
  2. Theatrical-anime SVG (0.6px tapered lines, butt caps, iro-tore colored ink
     #1b4d6e / #2d5e3a, no feTurbulence) fails under "warm_crayon" and passes
     cleanly under "theatrical_anime".
  3. Cool-twilight theatrical-anime PNG (cool blue sky + 0.5% specular pure-white
     bloom peak + deep-crease black <= 2.0%) fails under "warm_crayon" and passes
     cleanly under "theatrical_anime".
  4. "theatrical_anime" still hard-fails genuinely broken renders:
     - >5.0% crushed pure-black clipping (e.g. 10%)
     - >5.0% crushed pure-white clipping (e.g. 10%)
     - >15.0% raw flat neon banding (e.g. 20%)
  5. audit_frame propagates profile and includes "profile" in returned dicts.
  6. Invalid profile names raise ValueError across all public audit entry points.
  7. CLI --profile flag switches between warm_crayon and theatrical_anime.
"""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
from PIL import Image

# Ensure kit root is importable
KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import shinchan_style_guardian as ssg  # noqa: E402


def _make_theatrical_anime_svg() -> str:
    """Build a clean Phase 2 satsuei theatrical-anime SVG with:
    - 0.6px tapered lines (below warm_crayon 1.15px floor)
    - stroke-linecap="butt" (non-rounded sharp brush caps)
    - iro-tore colored ink (#1b4d6e deep ocean blue, #2d5e3a pine green)
    - NO feTurbulence / feDisplacementMap / url(#crayon)
    """
    lines = []
    for i in range(10):
        ink = "#1b4d6e" if i % 2 == 0 else "#2d5e3a"
        y = 40 + i * 24
        lines.append(
            f'<path d="M 40 {y} Q 160 {y - 12} 280 {y}" '
            f'fill="none" stroke="{ink}" stroke-width="0.6" '
            f'stroke-linecap="butt" stroke-linejoin="miter"/>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 280" width="320" height="280">'
        '<rect width="320" height="280" fill="#1e3554"/>'
        '<ellipse cx="160" cy="140" rx="90" ry="70" fill="#3a608c" stroke="#1b4d6e" '
        'stroke-width="0.6" stroke-linecap="butt" stroke-linejoin="miter"/>'
        + "".join(lines)
        + "</svg>"
    )


def _make_warm_crayon_svg() -> str:
    """Build a canonical warm-crayon Shin-chan SVG that passes warm_crayon cleanly."""
    paths = []
    for i in range(8):
        y = 50 + i * 22
        paths.append(
            f'<path d="M 50 {y} Q 160 {y - 8} 270 {y}" '
            f'fill="none" stroke="#2a1d14" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240" width="320" height="240">'
        "<defs>"
        '<filter id="crayon">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" result="noise"/>'
        '<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.5"/>'
        "</filter>"
        "</defs>"
        '<rect width="320" height="240" fill="#f4ead6"/>'
        '<g filter="url(#crayon)">'
        '<circle cx="160" cy="120" r="60" fill="#e6b87a" stroke="#2a1d14" '
        'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        + "".join(paths)
        + "</g>"
        "</svg>"
    )


def _make_cool_twilight_png(
    w: int = 200,
    h: int = 200,
    white_pct: float = 0.5,
    black_pct: float = 0.5,
) -> Image.Image:
    """Build a cool-twilight theatrical-anime PNG with a cool blue sky gradient
    plus controlled specular pure-white bloom peak and deep-crease pure-black pixels.
    """
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    # Cool twilight blue gradient from deep indigo (#162a4a) to moonlight slate blue (#4e7cb8)
    for y in range(h):
        t = y / max(1, h - 1)
        arr[y, :, 0] = int(round(22 + t * 56))   # R: 22..78
        arr[y, :, 1] = int(round(42 + t * 82))   # G: 42..124
        arr[y, :, 2] = int(round(74 + t * 110))  # B: 74..184

    total = w * h
    # Inject specular pure-white bloom peak in upper-center interior (away from borders)
    n_white = int(round(total * (white_pct / 100.0)))
    if n_white > 0:
        wy, wx = 30, 30
        flat_idx = 0
        for r_off in range(h - 60):
            for c_off in range(w - 60):
                if flat_idx >= n_white:
                    break
                arr[wy + r_off, wx + c_off] = (255, 255, 255)
                flat_idx += 1
            if flat_idx >= n_white:
                break

    # Inject deep-crease pure-black occlusion in lower-center interior (away from borders)
    n_black = int(round(total * (black_pct / 100.0)))
    if n_black > 0:
        by, bx = h - 70, 30
        flat_idx = 0
        for r_off in range(40):
            for c_off in range(w - 60):
                if flat_idx >= n_black:
                    break
                arr[by + r_off, bx + c_off] = (0, 0, 0)
                flat_idx += 1
            if flat_idx >= n_black:
                break

    return Image.fromarray(arr, mode="RGB")


def _make_warm_crayon_png(w: int = 200, h: int = 200) -> Image.Image:
    """Build a cozy warm-parchment PNG with sepia ink strokes that passes warm_crayon."""
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        t = y / max(1, h - 1)
        arr[y, :, 0] = int(round(238 - t * 24))  # warm parchment -> golden ochre
        arr[y, :, 1] = int(round(224 - t * 38))
        arr[y, :, 2] = int(round(196 - t * 50))
    # Interior warm-sepia ink block (#2a1d14) for healthy contrast span
    arr[70:130, 70:130] = (42, 29, 20)
    return Image.fromarray(arr, mode="RGB")


class TestP14StyleGuardianDualProfile(unittest.TestCase):
    """Test suite for Kit v118.0.0 Dual-Profile Style Guardian."""

    def test_valid_profiles_constant_and_aliases(self) -> None:
        self.assertEqual(ssg.VALID_PROFILES, ("warm_crayon", "theatrical_anime"))
        self.assertEqual(ssg.DEFAULT_PROFILE, "warm_crayon")
        self.assertIs(ssg.audit_svg, ssg.audit_svg_style)
        self.assertIs(ssg.audit_png, ssg.audit_png_shinchan_style)

    def test_theatrical_anime_svg_fails_warm_crayon_and_passes_theatrical(self) -> None:
        svg = _make_theatrical_anime_svg()

        warm_res = ssg.audit_svg_style(svg)  # default is warm_crayon
        self.assertEqual(warm_res["profile"], "warm_crayon")
        self.assertFalse(warm_res["passed"], f"Expected warm_crayon to fail theatrical SVG, got: {warm_res}")
        self.assertLess(warm_res["score"], 7.5)

        warm_explicit = ssg.audit_svg_style(svg, profile="warm_crayon")
        self.assertEqual(warm_explicit["score"], warm_res["score"])
        self.assertEqual(warm_explicit["passed"], warm_res["passed"])

        theatrical_res = ssg.audit_svg_style(svg, profile="theatrical_anime")
        self.assertEqual(theatrical_res["profile"], "theatrical_anime")
        self.assertTrue(
            theatrical_res["passed"],
            f"Expected theatrical_anime to pass theatrical SVG, got: {theatrical_res}",
        )
        self.assertEqual(theatrical_res["violations"], [])
        self.assertEqual(theatrical_res["warnings"], [])
        self.assertGreaterEqual(theatrical_res["score"], 9.5)

    def test_cool_twilight_png_fails_warm_crayon_and_passes_theatrical(self) -> None:
        img = _make_cool_twilight_png(white_pct=0.5, black_pct=0.5)

        warm_res = ssg.audit_png_shinchan_style(img)
        self.assertEqual(warm_res["profile"], "warm_crayon")
        self.assertFalse(warm_res["passed"], f"Expected warm_crayon to fail cool twilight PNG, got: {warm_res}")
        self.assertGreater(len(warm_res["violations"]), 0)

        theatrical_res = ssg.audit_png_shinchan_style(img, profile="theatrical_anime")
        self.assertEqual(theatrical_res["profile"], "theatrical_anime")
        self.assertTrue(
            theatrical_res["passed"],
            f"Expected theatrical_anime to pass cool twilight PNG, got: {theatrical_res}",
        )
        self.assertEqual(theatrical_res["violations"], [])
        self.assertGreaterEqual(theatrical_res["score"], 9.0)

    def test_theatrical_anime_rejects_crushed_black_and_white_clipping(self) -> None:
        # 10% crushed pure-black clipping (> 5.0% limit)
        img_crushed_black = _make_cool_twilight_png(white_pct=0.0, black_pct=10.0)
        res_black = ssg.audit_png_shinchan_style(img_crushed_black, profile="theatrical_anime")
        self.assertEqual(res_black["profile"], "theatrical_anime")
        self.assertFalse(res_black["passed"], f"Expected 10% crushed black to fail, got: {res_black}")
        self.assertTrue(
            any("pure-black" in v.lower() for v in res_black["violations"]),
            f"Expected pure-black clipping violation, got: {res_black['violations']}",
        )

        # 10% crushed pure-white clipping (> 5.0% limit)
        img_crushed_white = _make_cool_twilight_png(white_pct=10.0, black_pct=0.0)
        res_white = ssg.audit_png_shinchan_style(img_crushed_white, profile="theatrical_anime")
        self.assertEqual(res_white["profile"], "theatrical_anime")
        self.assertFalse(res_white["passed"], f"Expected 10% crushed white to fail, got: {res_white}")
        self.assertTrue(
            any("pure-white" in v.lower() for v in res_white["violations"]),
            f"Expected pure-white clipping violation, got: {res_white['violations']}",
        )

    def test_theatrical_anime_rejects_raw_flat_neon_banding(self) -> None:
        img = _make_cool_twilight_png(white_pct=0.0, black_pct=0.0)
        arr = np.asarray(img, dtype=np.uint8).copy()
        # Paint 20% of pixels with raw flat neon magenta (255, 0, 255) -> S=1.0, V=1.0
        arr[40:80, :, :] = (255, 0, 255)
        neon_img = Image.fromarray(arr, mode="RGB")

        res = ssg.audit_png_shinchan_style(neon_img, profile="theatrical_anime")
        self.assertEqual(res["profile"], "theatrical_anime")
        self.assertFalse(res["passed"], f"Expected 20% flat neon banding to fail, got: {res}")
        self.assertTrue(
            any("neon" in v.lower() for v in res["violations"]),
            f"Expected neon banding violation, got: {res['violations']}",
        )

    def test_warm_crayon_backward_compatibility(self) -> None:
        # Canonical warm-crayon SVG and PNG pass cleanly under default warm_crayon
        svg_res = ssg.audit_svg_style(_make_warm_crayon_svg())
        self.assertEqual(svg_res["profile"], "warm_crayon")
        self.assertTrue(svg_res["passed"], f"Canonical warm_crayon SVG failed: {svg_res}")

        png_res = ssg.audit_png_shinchan_style(_make_warm_crayon_png())
        self.assertEqual(png_res["profile"], "warm_crayon")
        self.assertTrue(png_res["passed"], f"Canonical warm_crayon PNG failed: {png_res}")

        # Even a single pure-black pixel still hard-fails warm_crayon
        arr = np.asarray(_make_warm_crayon_png(), dtype=np.uint8).copy()
        arr[100, 100] = (0, 0, 0)
        single_px_res = ssg.audit_png_shinchan_style(arr)
        self.assertFalse(single_px_res["passed"])
        self.assertTrue(any("pure black" in v.lower() for v in single_px_res["violations"]))

    def test_audit_frame_propagates_profile(self) -> None:
        svg = _make_theatrical_anime_svg()
        img = _make_cool_twilight_png(white_pct=0.5, black_pct=0.5)

        warm_frame = ssg.audit_frame(svg, img, label="Twilight Shot", module="test_mod")
        self.assertEqual(warm_frame["profile"], "warm_crayon")
        self.assertEqual(warm_frame["svg_audit"]["profile"], "warm_crayon")
        self.assertEqual(warm_frame["png_audit"]["profile"], "warm_crayon")
        self.assertFalse(warm_frame["passed"])

        theatrical_frame = ssg.audit_frame(
            svg, img, label="Twilight Shot", module="test_mod", profile="theatrical_anime"
        )
        self.assertEqual(theatrical_frame["profile"], "theatrical_anime")
        self.assertEqual(theatrical_frame["svg_audit"]["profile"], "theatrical_anime")
        self.assertEqual(theatrical_frame["png_audit"]["profile"], "theatrical_anime")
        self.assertTrue(theatrical_frame["passed"])

    def test_invalid_profile_raises_value_error(self) -> None:
        svg = _make_warm_crayon_svg()
        img = _make_warm_crayon_png()

        for bad_profile in ("invalid_profile", "sakuga", "", "WARM_CRAYON"):
            with self.assertRaises(ValueError):
                ssg.audit_svg_style(svg, profile=bad_profile)
            with self.assertRaises(ValueError):
                ssg.audit_png_shinchan_style(img, profile=bad_profile)
            with self.assertRaises(ValueError):
                ssg.audit_frame(svg, img, profile=bad_profile)
            with self.assertRaises(ValueError):
                ssg.run_sample_audit(profile=bad_profile)

    def test_cli_profile_flag(self) -> None:
        svg = _make_theatrical_anime_svg()
        img = _make_cool_twilight_png(white_pct=0.5, black_pct=0.5)

        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = os.path.join(tmpdir, "theatrical.svg")
            png_path = os.path.join(tmpdir, "twilight.png")
            Path(svg_path).write_text(svg, encoding="utf-8")
            img.save(png_path, format="PNG")

            # SVG under warm_crayon -> exit 1
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_warm_svg = ssg.main(["--svg", svg_path, "--profile", "warm_crayon"])
            self.assertEqual(rc_warm_svg, 1)
            self.assertEqual(json.loads(buf.getvalue())["profile"], "warm_crayon")

            # SVG under theatrical_anime -> exit 0
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_th_svg = ssg.main(["--svg", svg_path, "--profile", "theatrical_anime"])
            self.assertEqual(rc_th_svg, 0)
            self.assertEqual(json.loads(buf.getvalue())["profile"], "theatrical_anime")

            # PNG under theatrical_anime -> exit 0
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_th_png = ssg.main(["--png", png_path, "--profile", "theatrical_anime"])
            self.assertEqual(rc_th_png, 0)
            self.assertEqual(json.loads(buf.getvalue())["profile"], "theatrical_anime")


if __name__ == "__main__":
    unittest.main()
