#!/usr/bin/env python3
"""
tests/test_p32_irotore_polish.py — P3.2 Iro-Tore Colored Lineart Engine & Renderer Hook Tests
"""
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import parallel_vector_renderer as pvr
import puppet_quick_api as pqa


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _extract_blocks(svg: str, tag: str) -> List[str]:
    return re.findall(rf"<{tag}\b[^>]*>.*?</{tag}>", svg, flags=re.DOTALL | re.IGNORECASE)


def _extract_body_prim_pairs(svg: str) -> List[Tuple[str, str]]:
    body = re.sub(r"<defs\b[^>]*>.*?</defs>", "", svg, flags=re.DOTALL | re.IGNORECASE)
    body = re.sub(r"<clipPath\b[^>]*>.*?</clipPath>", "", body, flags=re.DOTALL | re.IGNORECASE)
    tags = re.findall(r"<(?:path|polygon|ellipse|circle|rect)\b[^>]*>", body, flags=re.IGNORECASE)
    pairs: List[Tuple[str, str]] = []
    for tag in tags:
        fm = re.search(r"""(?<![\w-])fill\s*=\s*["']([^"']+)["']""", tag)
        sm = re.search(r"""(?<![\w-])stroke\s*=\s*["']([^"']+)["']""", tag)
        if fm and sm:
            pairs.append((fm.group(1).lower(), sm.group(1).lower()))
    return pairs


class TestP32IroTorePolish(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="kit_p32_irotore_")
        self.cache_dir = Path(self._tmpdir.name)
        pvr.reset_frame_cache_stats(clear_memory=True)

    def tearDown(self) -> None:
        pvr.reset_frame_cache_stats(clear_memory=True)
        self._tmpdir.cleanup()

    def test_apply_iro_tore_exported_and_synthetic_rules(self) -> None:
        self.assertIn("apply_iro_tore_svg", pvr.__all__)
        synthetic_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240">'
            "<defs>"
            '<linearGradient id="g1"><stop offset="0%" stop-color="#e5b646"/></linearGradient>'
            '<clipPath id="c1"><rect x="0" y="0" width="240" height="240" fill="#e5b646" stroke="#2a1d14"/></clipPath>'
            "</defs>"
            '<path d="M10 10 L100 10 L100 100 Z" fill="#6992be" stroke="#2a1d14" stroke-width="2"/>'
            '<polygon points="10,10 50,10 30,50" fill="#e5b646" stroke="#2a1f45" stroke-width="2"/>'
            '<ellipse cx="80" cy="80" rx="20" ry="10" fill="#c0923a" stroke="#3b2618" stroke-width="2"/>'
            '<circle cx="120" cy="120" r="20" fill="#000000" stroke="#1e1612" stroke-width="2"/>'
            '<rect x="140" y="140" width="30" height="30" fill="#ffffff" stroke="#241a14" stroke-width="2"/>'
            '<path d="M0 0 L20 20" fill="none" stroke="#2a1d14" stroke-width="2"/>'
            '<rect x="5" y="5" width="40" height="40" fill="url(#g1)" stroke="#2a1d14" stroke-width="2"/>'
            '<circle cx="180" cy="180" r="15" fill="#6992be" stroke="#f0c45a" stroke-width="2"/>'
            "</svg>"
        )

        out = pvr.apply_iro_tore_svg(synthetic_svg)

        # <defs> and <clipPath> must be preserved verbatim
        self.assertEqual(_extract_blocks(synthetic_svg, "defs"), _extract_blocks(out, "defs"))
        self.assertEqual(_extract_blocks(synthetic_svg, "clipPath"), _extract_blocks(out, "clipPath"))

        pairs = _extract_body_prim_pairs(out)
        by_fill: Dict[str, List[str]] = {}
        for fval, sval in pairs:
            by_fill.setdefault(fval, []).append(sval)

        # fill="none" and url(#g1) remain untouched
        self.assertEqual(by_fill["none"], ["#2a1d14"])
        self.assertNotEqual(by_fill["url(#g1)"], ["#2a1d14"])  # v126 iro-tore v2 resolves url(#grad)

        # Bright stroke (#f0c45a, luma >= 75) remains untouched while dark stroke on #6992be is tinted
        self.assertIn("#f0c45a", by_fill["#6992be"])
        tinted_blue = [s for s in by_fill["#6992be"] if s != "#f0c45a"][0]
        self.assertNotEqual(tinted_blue, "#2a1d14")

        # Distinct hues across blue, gold, ochre, black, white fills; all channels clamped to [14, 240]
        tinted_strokes = [
            tinted_blue,
            by_fill["#e5b646"][0],
            by_fill["#c0923a"][0],
            by_fill["#000000"][0],
            by_fill["#ffffff"][0],
        ]
        self.assertGreaterEqual(len(set(tinted_strokes)), 4)
        for shex in tinted_strokes:
            self.assertNotEqual(shex, "#000000")
            self.assertNotEqual(shex, "#ffffff")
            r, g, b = _hex_to_rgb(shex)
            for ch in (r, g, b):
                self.assertGreaterEqual(ch, 14)
                self.assertLessEqual(ch, 240)

    def test_apply_iro_tore_on_real_rama_svg_and_rasterize(self) -> None:
        svg = pqa.quick_character(
            "rama",
            view="3/4",
            emotion="determined",
            width=540,
            height=540,
            bg="none",
            hd_anime=False,
            uid="p32_rama",
        )
        tinted_svg = pvr.apply_iro_tore_svg(svg)
        self.assertNotEqual(svg, tinted_svg)

        # Preserve <defs>, <clipPath>, and url(#...) references
        self.assertEqual(_extract_blocks(svg, "defs"), _extract_blocks(tinted_svg, "defs"))
        self.assertEqual(_extract_blocks(svg, "clipPath"), _extract_blocks(tinted_svg, "clipPath"))
        orig_urls = re.findall(r"url\(#[^)]+\)", svg)
        tinted_urls = re.findall(r"url\(#[^)]+\)", tinted_svg)
        self.assertEqual(orig_urls, tinted_urls)
        self.assertGreater(len(orig_urls), 0)

        # Verify blue/gold/ochre interior strokes tinted into distinct iro-tore hues (never pure black/white)
        orig_pairs = _extract_body_prim_pairs(svg)
        tinted_pairs = _extract_body_prim_pairs(tinted_svg)
        self.assertGreaterEqual(len(tinted_pairs), len(orig_pairs))  # v126 resolves inherited <g> strokes

        changed_strokes: Set[str] = set()
        tinted_by_fill: Dict[str, Set[str]] = {}
        orig_strokes = {os_.lower() for _, os_ in orig_pairs}
        for tf, ts in tinted_pairs:
            if ts.lower() == "none":
                continue
            self.assertTrue(ts.startswith("#") and len(ts) in (4, 7), f"Tinted stroke {ts} must remain valid hex")
            if ts.lower() not in orig_strokes and len(ts) == 7:
                changed_strokes.add(ts)
                if tf.startswith("#") and len(tf) == 7: tinted_by_fill.setdefault(tf, set()).add(ts)
                self.assertNotEqual(ts, "#000000")
                self.assertNotEqual(ts, "#ffffff")
                r, g, b = _hex_to_rgb(ts)
                for ch in (r, g, b):
                    self.assertGreaterEqual(ch, 14)
                    self.assertLessEqual(ch, 240)

        # Multiple distinct iro-tore hues across Rama's blue/gold/ochre/crimson palette
        self.assertGreaterEqual(
            len(changed_strokes),
            5,
            f"Expected >= 5 distinct iro-tore hues on Rama, got {sorted(changed_strokes)}",
        )
        # Confirm blue and gold/ochre fills received distinct tinted strokes
        blue_fills = [f for f in tinted_by_fill if _hex_to_rgb(f)[2] > _hex_to_rgb(f)[0]]
        gold_ochre_fills = [
            f for f in tinted_by_fill if _hex_to_rgb(f)[0] > 180 and _hex_to_rgb(f)[1] > 120 and _hex_to_rgb(f)[2] < 110
        ]
        self.assertTrue(blue_fills, "Expected at least one blue fill with tinted iro-tore stroke")
        self.assertTrue(gold_ochre_fills, "Expected at least one gold/ochre fill with tinted iro-tore stroke")
        blue_strokes = set().union(*(tinted_by_fill[f] for f in blue_fills))
        gold_strokes = set().union(*(tinted_by_fill[f] for f in gold_ochre_fills))
        self.assertTrue(blue_strokes.isdisjoint(gold_strokes), "Blue and gold/ochre iro-tore strokes must be distinct")

        # Rasterize cleanly with iro_tore=True and verify nz > 4000 and pixel difference vs False
        rgba_iro = pvr.rasterize_svg_rgba_fast(
            svg,
            540,
            540,
            prebake_rim=True,
            use_cache=True,
            cache_dir=self.cache_dir,
            iro_tore=True,
        )
        rgba_std = pvr.rasterize_svg_rgba_fast(
            svg,
            540,
            540,
            prebake_rim=True,
            use_cache=True,
            cache_dir=self.cache_dir,
            iro_tore=False,
        )
        self.assertEqual(rgba_iro.shape, (540, 540, 4))
        self.assertEqual(rgba_iro.dtype, np.uint8)
        nz_iro = int((rgba_iro[:, :, 3] > 15).sum())
        self.assertGreater(nz_iro, 4000)
        self.assertFalse(
            np.array_equal(rgba_iro, rgba_std),
            "iro_tore=True render must differ from iro_tore=False render (and not collide in cache)",
        )

    def test_cache_key_isolation_between_iro_tore_false_and_true(self) -> None:
        base_spec = {
            "actor": "rama",
            "view": "3/4",
            "emotion": "determined",
            "clip": "sword_diagonal_slash",
            "clip_u": 0.4,
            "hold": "sword",
            "width": 540,
            "height": 540,
            "prebake_rim": True,
            "uid": "cache_iso_001",
        }
        key_default = pvr.compute_frame_cache_key(base_spec)
        key_false_arg = pvr.compute_frame_cache_key(base_spec, iro_tore=False)
        key_true_arg = pvr.compute_frame_cache_key(base_spec, iro_tore=True)
        key_false_spec = pvr.compute_frame_cache_key(dict(base_spec, iro_tore=False))
        key_true_spec = pvr.compute_frame_cache_key(dict(base_spec, iro_tore=True))

        self.assertEqual(key_default, key_false_arg)
        self.assertEqual(key_default, key_false_spec)
        self.assertEqual(key_true_arg, key_true_spec)
        self.assertNotEqual(
            key_false_arg,
            key_true_arg,
            "Cache keys for iro_tore=False and iro_tore=True must never collide",
        )

    def test_render_character_sequence_with_sockets_iro_tore(self) -> None:
        specs = [
            {
                "actor": "rama",
                "view": "3/4",
                "emotion": "determined",
                "clip": "sword_diagonal_slash",
                "clip_u": 0.2,
                "hold": "sword",
                "width": 540,
                "height": 540,
                "prebake_rim": True,
                "uid": "sock_iro_000",
            },
            {
                "actor": "rama",
                "view": "3/4",
                "emotion": "determined",
                "clip": "sword_diagonal_slash",
                "clip_u": 0.6,
                "hold": "sword",
                "width": 540,
                "height": 540,
                "prebake_rim": True,
                "uid": "sock_iro_001",
            },
        ]

        pvr.reset_frame_cache_stats(clear_memory=True)
        frames_iro, sockets_iro = pvr.render_character_sequence_with_sockets(
            specs,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
            iro_tore=True,
        )
        self.assertEqual(len(frames_iro), 2)
        self.assertEqual(len(sockets_iro), 2)
        for arr, sock in zip(frames_iro, sockets_iro):
            self.assertEqual(arr.shape, (540, 540, 4))
            self.assertEqual(arr.dtype, np.uint8)
            self.assertGreater(int((arr[:, :, 3] > 15).sum()), 4000)
            self.assertIsInstance(sock, dict)
            self.assertGreater(len(sock), 0)

        # Render same specs with iro_tore=False -> must miss cache and produce distinct pixels
        frames_std, sockets_std = pvr.render_character_sequence_with_sockets(
            specs,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
            iro_tore=False,
        )
        self.assertEqual(len(frames_std), 2)
        self.assertEqual(len(sockets_std), 2)
        for arr_iro, arr_std in zip(frames_iro, frames_std):
            self.assertFalse(
                np.array_equal(arr_iro, arr_std),
                "iro_tore=True sequence must not collide with iro_tore=False sequence",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
