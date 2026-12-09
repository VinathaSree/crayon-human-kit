#!/usr/bin/env python3
"""
Kit v134.0.0 Hardening Wave 1 — Builder 5 Strict Verification Suite:
`puppet_quick_api` Alias Resolution, High-Cutoff Resolvers & 9:16 Combat Framing.
"""
from __future__ import annotations

import io
import sys
import unittest
import warnings
from pathlib import Path

import numpy as np
from PIL import Image
import resvg_py

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import puppet_quick_api as pqa


def _measure_lr_edge_clipping(
    svg_str: str,
    bg_hex: str = pqa.WARM_PARCHMENT_BG,
    tol: int = 12,
) -> tuple[int, int, tuple[int, int, int, int] | None, int, int]:
    """Rasterize SVG via resvg_py and return (left_edge_px, right_edge_px, bbox, w, h)."""
    png_bytes = resvg_py.svg_to_bytes(svg_string=svg_str)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    arr = np.array(img)
    h, w, _ = arr.shape
    bg = np.array(
        [int(bg_hex[1:3], 16), int(bg_hex[3:5], 16), int(bg_hex[5:7], 16)],
        dtype=np.int16,
    )
    diff = np.abs(arr.astype(np.int16) - bg).max(axis=2)
    fg = diff > tol
    left_edge = int(fg[:, 0].sum())
    right_edge = int(fg[:, -1].sum())
    ys, xs = np.where(fg)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    return left_edge, right_edge, bbox, w, h


class TestV134Wave1QuickApiCombat(unittest.TestCase):
    """Strict verification for Kit v134.0.0 Wave 1 Builder 5 fixes."""

    def setUp(self) -> None:
        pqa._CANON_CATALOG_CACHE = None

    # 1. All 8 wrong fuzzy collision regressions in _resolve_canon()
    def test_01_resolve_canon_blocks_all_8_fuzzy_collisions(self) -> None:
        forbidden_pairs = [
            ("radha", "karna"),
            ("subhadra", "abhimanyu"),
            ("bharata", "bhagiratha"),
            ("sahadeva", "shiva"),
            ("gandhari", "gandharva"),
            ("kaushalya", "shalya"),
            ("shankha", "shiva"),
            ("sati", "durga"),
        ]
        for query, forbidden in forbidden_pairs:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                resolved_name, fn = pqa._resolve_canon(query)
            self.assertTrue(callable(fn), f"Resolver did not return callable for '{query}'")
            self.assertNotEqual(
                resolved_name,
                forbidden,
                f"Regression: '{query}' erroneously resolved to '{forbidden}'",
            )
            if query in ("sati", "radha"):
                # Flagship canons in myth_devi (wired in v137 SSOT unification)
                self.assertEqual(resolved_name, query)
                self.assertEqual(len(caught), 0)
            else:
                # Unknown characters/props MUST emit a UserWarning and never silently become durga
                self.assertGreaterEqual(
                    len(caught),
                    1,
                    f"Expected UserWarning for unknown canon '{query}', got none",
                )
                self.assertTrue(
                    any(issubclass(w.category, UserWarning) for w in caught),
                    f"Expected UserWarning category for '{query}'",
                )
                self.assertNotEqual(
                    resolved_name,
                    "durga",
                    f"Unknown canon '{query}' must not silently fall back to 'durga'",
                )

    # 2. Gender / archetype routing & backward compatibility for exact/alias/near-exact typos
    def test_02_resolve_canon_archetype_routing_and_compat(self) -> None:
        # Unknown female heroes -> noble woman archetype (sita/draupadi), NOT durga or male
        for fem in ("subhadra", "gandhari", "kaushalya", "kunti", "rukmini"):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                name, fn = pqa._resolve_canon(fem)
            self.assertIn(name, ("sita", "draupadi", "parvati"), f"Unexpected female fallback for '{fem}': {name}")
            self.assertTrue(callable(fn))
            self.assertGreaterEqual(len(caught), 1)

        # Unknown male heroes / props -> royal warrior (pandava/arjuna/rama), NOT durga
        for male in ("parashurama", "vibhishana", "bharata", "sahadeva", "shankha"):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                name, fn = pqa._resolve_canon(male)
            self.assertIn(name, ("pandava", "arjuna", "rama", "villager"), f"Unexpected male fallback for '{male}': {name}")
            self.assertNotEqual(name, "durga")
            self.assertTrue(callable(fn))
            self.assertGreaterEqual(len(caught), 1)

        # Unknown sage -> rishi archetype
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            sage_name, sage_fn = pqa._resolve_canon("vasishta")
        self.assertIn(sage_name, ("rishi", "vyasa", "valmiki"))
        self.assertTrue(callable(sage_fn))
        self.assertGreaterEqual(len(caught), 1)

        # Exact, alias, and high-cutoff (>=0.88) same-gender typos still work without warnings
        for query, expected in [
            ("indrajit", "indrajit"),
            ("meghnad", "indrajit"),
            ("sati", "sati"),
            ("duryodhan", "duryodhana"),
            ("draupadii", "draupadi"),
        ]:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                name, fn = pqa._resolve_canon(query)
            self.assertEqual(name, expected, f"Expected '{query}' -> '{expected}', got '{name}'")
            self.assertTrue(callable(fn))
            self.assertEqual(len(caught), 0, f"Unexpected warning for valid canon '{query}': {caught}")

    # 3. High-cutoff difflib resolvers (lines 566, 608, 623, 835, 855, 869, 1720)
    def test_03_high_cutoff_difflib_resolvers_reject_unrelated_tokens(self) -> None:
        # "shankha" must NEVER resolve to ['royal_angarkha']
        self.assertEqual(pqa._resolve_garments("shankha"), [])
        self.assertIsNone(pqa._resolve_armour_spec("shankha"))
        self.assertEqual(pqa._normalize_view("shankha"), "3/4")
        self.assertEqual(pqa._normalize_emotion("shankha"), "serene")
        self.assertIsNone(pqa._normalize_war_preset("shankha"))
        self.assertEqual(pqa._normalize_fight_style("shankha"), "saree_kick")

        # Valid exact and alias lookups must continue to work cleanly
        garms = pqa._resolve_garments(["angarkha", "banarasi"])
        self.assertEqual([g.name for g in garms], ["royal_angarkha", "banarasi_brocade_sari"])
        arm = pqa._resolve_armour_spec("deva_kavacha")
        self.assertIsNotNone(arm)
        self.assertEqual(arm.name, "deva_kavacha")
        self.assertEqual(pqa._normalize_view("side_profile"), "side")
        self.assertEqual(pqa._normalize_emotion("wrathful"), "fierce_raudra")
        self.assertEqual(pqa._normalize_war_preset("conch_call"), "conch_war_call")
        self.assertEqual(pqa._normalize_fight_style("sword_clash"), "melee")

        # High-angle / birdseye path should render cleanly without bogus fuzzy match
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            svg_hi = pqa.quick_character("shankha", view="high_angle_40", width=320, height=320)
        self.assertTrue(svg_hi.strip().startswith("<svg"))
        self.assertGreater(len(svg_hi), 500)

    # 4. Live quick_fight_beat(..., style="melee") 0 L/R edge-clipping across all 5 resolutions
    def test_04_quick_fight_beat_melee_zero_lr_clipping_all_5_resolutions(self) -> None:
        resolutions = [
            (540, 960),
            (1080, 1920),
            (960, 540),
            (1280, 720),
            (1920, 1080),
        ]
        for view in ("side", "3/4", "front"):
            for w, h in resolutions:
                svg = pqa.quick_fight_beat(
                    "durga",
                    "mahisha",
                    style="melee",
                    phase=0.5,
                    view=view,
                    fx="none",
                    width=w,
                    height=h,
                )
                self.assertTrue(svg.strip().startswith("<svg"))
                le, re_px, bbox, rw, rh = _measure_lr_edge_clipping(svg)
                self.assertEqual((rw, rh), (w, h))
                self.assertIsNotNone(bbox, f"Empty render at {w}x{h} view={view}")
                span_ratio = (bbox[2] - bbox[0]) / float(w)
                self.assertEqual(
                    le,
                    0,
                    f"Left-edge clipping ({le}px) at {w}x{h} view={view}, bbox={bbox}",
                )
                self.assertEqual(
                    re_px,
                    0,
                    f"Right-edge clipping ({re_px}px) at {w}x{h} view={view}, bbox={bbox}",
                )
                self.assertLessEqual(
                    span_ratio,
                    0.88,
                    f"Combined 2-fighter span {span_ratio:.3f} > 0.88 at {w}x{h} view={view}, bbox={bbox}",
                )
                self.assertGreater(
                    span_ratio,
                    0.30,
                    f"Fighters unexpectedly tiny ({span_ratio:.3f}) at {w}x{h} view={view}, bbox={bbox}",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
