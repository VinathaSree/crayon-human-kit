#!/usr/bin/env python3
"""
tests/test_v146_track8_vahanas_and_rig.py — Verification Suite for Kit v146.0.0:
  - Track 8A: Flagship Vahana Mounts wired from packs/indic_mythology/myth_vahana.py into creature_vehicle_rig.py
  - Wave 3C: crayon_human.py torso_twist (-1..+1) and pallu_sway in 3/4 + side views (female sari + male uttariya)
"""

from __future__ import annotations

import re
import unittest
from typing import Dict, Tuple

import numpy as np

import crayon_human as ch
import creature_vehicle_rig as cvr


_PRIM_RE = re.compile(r"<(?:path|circle|ellipse|rect|polygon|line)\b")
_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")


def _count_primitives(svg: str) -> int:
    return len(_PRIM_RE.findall(svg))


def _count_edge_pixels(rgba: np.ndarray, alpha_thresh: int = 10) -> int:
    a = rgba[:, :, 3] > alpha_thresh
    return int(a[0, :].sum() + a[-1, :].sum() + a[:, 0].sum() + a[:, -1].sum())


def _gamut_violations(rgba: np.ndarray) -> Tuple[int, int]:
    mask = rgba[:, :, 3] > 0
    if not mask.any():
        return 0, 0
    rgb = rgba[mask, :3]
    return int((rgb < 10).any(axis=1).sum()), int((rgb > 244).any(axis=1).sum())


class TestV146Track8VahanasAndRig(unittest.TestCase):
    """Verify Flagship Vahana routing, zero edge clipping, [10, 244] gamut, and Wave 3C rig polish."""

    FLAGSHIP_VAHANAS: Dict[str, str] = {
        "garuda": "garuda_swoop_strike",
        "nandi": "nandi_noble_stance",
        "lion": "lion_pounce",
        "airavata": "elephant_rear_trump",
        "elephant": "elephant_rear_trump",
        "peacock": "nandi_noble_stance",
        "pushpaka": "nandi_noble_stance",
        "hamsa": "garuda_swoop_strike",
        "swan": "garuda_swoop_strike",
        "mushika": "nandi_noble_stance",
        "mouse": "nandi_noble_stance",
        "war_steed": "chariot_charge_impact",
        "ashva": "chariot_charge_impact",
    }

    def test_01_flagship_vahanas_richness_zero_clip_and_gamut(self) -> None:
        pose0 = cvr.evaluate_creature_track("nandi_noble_stance", 0.5)
        prim_counts: Dict[str, int] = {}
        for kind, track in self.FLAGSHIP_VAHANAS.items():
            svg = cvr.render_creature_svg(kind, pose0, facing=1, layer="full")
            prims = _count_primitives(svg)
            prim_counts[kind] = prims
            self.assertGreaterEqual(
                prims, 250,
                f"Expected flagship richness >= 250 primitives for {kind!r}, got {prims}",
            )

            # Verify no SVG hex color outside [10, 244]
            for m in _HEX_RE.finditer(svg):
                hx = m.group(1)
                if len(hx) == 3:
                    hx = "".join(c * 2 for c in hx)
                for i in (0, 2, 4):
                    val = int(hx[i:i + 2], 16)
                    self.assertGreaterEqual(val, 10, f"{kind} hex #{hx} channel < 10")
                    self.assertLessEqual(val, 244, f"{kind} hex #{hx} channel > 244")

            # Verify zero clipped edge pixels and zero [10, 244] raster violations across facing & u
            us = (0.0, 0.25, 0.5, 0.75, 1.0) if kind == "garuda" else (0.0, 0.5, 1.0)
            for f in (1, -1):
                for u in us:
                    rgba = cvr.rasterize_creature_rgba(kind, track, u, width=640, height=480, facing=f, layer="full")
                    self.assertEqual(rgba.shape, (480, 640, 4))
                    self.assertGreater(int((rgba[:, :, 3] > 20).sum()), 1500, f"{kind} u={u} f={f} too empty")
                    edge_px = _count_edge_pixels(rgba)
                    self.assertEqual(edge_px, 0, f"{kind} track={track} u={u} facing={f} clipped {edge_px} edge px")
                    lo_px, hi_px = _gamut_violations(rgba)
                    self.assertEqual((lo_px, hi_px), (0, 0), f"{kind} u={u} f={f} gamut violations: <10={lo_px}, >244={hi_px}")

        print(f"[v146 vahanas prims] {prim_counts}")

    def test_02_all_creature_kinds_gamut_and_layer_saddle_contracts(self) -> None:
        all_kinds = (
            ("garuda", "garuda_swoop_strike"),
            ("nandi", "nandi_noble_stance"),
            ("lion", "lion_pounce"),
            ("airavata", "elephant_rear_trump"),
            ("elephant", "elephant_rear_trump"),
            ("peacock", "nandi_noble_stance"),
            ("pushpaka", "nandi_noble_stance"),
            ("hamsa", "garuda_swoop_strike"),
            ("mushika", "nandi_noble_stance"),
            ("war_steed", "chariot_charge_impact"),
            ("cow", "nandi_noble_stance"),
            ("chariot", "chariot_charge_impact"),
            ("chariot_simple", "chariot_charge_impact"),
            ("chariot_sunken", "chariot_wheel_sink"),
            ("palace_pillar_shatter", "pillar_crack_and_explode"),
            ("shiva_pinaka_bow", "pinaka_lift_and_snap"),
        )
        for kind, track in all_kinds:
            rgba = cvr.rasterize_creature_rgba(kind, track, 0.5, width=640, height=480, facing=1, layer="full")
            lo_px, hi_px = _gamut_violations(rgba)
            self.assertEqual((lo_px, hi_px), (0, 0), f"{kind} gamut violations: <10={lo_px}, >244={hi_px}")

        # Verify saddle socket mirroring & layer="back"|"front"|"full" compatibility on routed vahanas
        p0 = cvr.evaluate_creature_track("nandi_noble_stance", 0.5)
        for kind in ("garuda", "nandi", "lion", "airavata", "peacock", "pushpaka", "hamsa", "mushika", "war_steed"):
            s_pos = cvr.get_creature_saddle_xy(kind, p0, width=640, height=480, facing=1)
            s_neg = cvr.get_creature_saddle_xy(kind, p0, width=640, height=480, facing=-1)
            self.assertAlmostEqual(s_pos[0] + s_neg[0], 640.0, delta=0.25)
            self.assertAlmostEqual(s_pos[1], s_neg[1], delta=0.25)

            svg_back = cvr.render_creature_svg(kind, p0, layer="back")
            svg_front = cvr.render_creature_svg(kind, p0, layer="front")
            self.assertGreater(_count_primitives(svg_back), 250)
            self.assertEqual(_count_primitives(svg_front), 0)

    def test_03_crayon_human_torso_twist_deltas(self) -> None:
        for view in ("front", "three_quarter"):
            f0 = ch.Figure(f"tw0_{view}", view=view, facing=1, torso_twist=0.0)
            fp = ch.Figure(f"twp_{view}", view=view, facing=1, torso_twist=1.0)
            fn = ch.Figure(f"twn_{view}", view=view, facing=1, torso_twist=-1.0)

            s0, sp, sn = f0.svg(), fp.svg(), fn.svg()
            self.assertNotEqual(s0, sp, f"torso_twist=+1.0 produced identical SVG in {view}")
            self.assertNotEqual(s0, sn, f"torso_twist=-1.0 produced identical SVG in {view}")
            self.assertNotEqual(sp, sn, f"torso_twist=+1 vs -1 produced identical SVG in {view}")

            # Verify shoulder/palm world sockets shift horizontally under torso_twist
            sock_p = fp.get_world_sockets()
            sock_n = fn.get_world_sockets()
            self.assertNotEqual(sock_p["palm_L"][0], sock_n["palm_L"][0])
            self.assertNotEqual(sock_p["palm_R"][0], sock_n["palm_R"][0])

    def test_04_crayon_human_pallu_sway_34_and_side_female_and_uttariya(self) -> None:
        # Female sari/pallu in 3/4 and side views (both facings)
        for view in ("three_quarter", "side"):
            for facing in (1, -1):
                f_zero = ch.Figure(
                    f"ps_f0_{view}_{facing}", gender="female", lower="sari", upper="blouse",
                    view=view, facing=facing, pallu_sway=0.0,
                )
                f_sway = ch.Figure(
                    f"ps_f1_{view}_{facing}", gender="female", lower="sari", upper="blouse",
                    view=view, facing=facing, pallu_sway=24.0,
                )
                u0 = "".join(f_zero.layers.get("upper", []))
                u1 = "".join(f_sway.layers.get("upper", []))
                self.assertTrue(len(u0) > 100 and len(u1) > 100)
                self.assertNotEqual(u0, u1, f"Female sari pallu_sway=24 produced no delta in {view} facing={facing}")

        # Male uttariya in front, 3/4, and side views
        for view in ("front", "three_quarter", "side"):
            f_m0 = ch.Figure(
                f"ps_m0_{view}", gender="male", lower="dhoti", upper="uttariya", upper_color="#c43422",
                view=view, facing=1, pallu_sway=0.0,
            )
            f_m1 = ch.Figure(
                f"ps_m1_{view}", gender="male", lower="dhoti", upper="uttariya", upper_color="#c43422",
                view=view, facing=1, pallu_sway=24.0,
            )
            u0 = "".join(f_m0.layers.get("upper", []))
            u1 = "".join(f_m1.layers.get("upper", []))
            self.assertTrue(len(u0) > 100 and len(u1) > 100, f"Male uttariya missing in {view}")
            self.assertNotEqual(u0, u1, f"Male uttariya pallu_sway=24 produced no delta in {view}")


if __name__ == "__main__":
    unittest.main()
