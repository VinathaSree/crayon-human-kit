#!/usr/bin/env python3
"""
tests/test_v145_wave2_hands_and_ik.py — Kit v145.0.0 Wave 2A Verification Suite
================================================================================
Verifies:
  1. 2-Bone Analytical Off-Hand Arm IK for TWO_HAND_WEAPONS (`gada_overhead_smash`,
     `trishul_lunge_thrust`) across 12 cels and `front`, `3/4`, `side` views, plus
     opt-out when off-hand holds another prop or an explicit blessing/mudra pose.
  2. Exact Bowstring Nock Pinning (`bow_draw_aim_release` + short-draw test):
     `nock_dist` locked to `W_draw` (`< 2.0u` error, zero behind-hand overshoot).
  3. 5-Finger Articulated Hands (`anime_hands_rig.build_articulated_hand_svg`)
     enabled by default in BOTH `storybook` and `theatrical_anime` modes, including
     weapon grips (`gada`, `trishul`, `sword`), `abhaya`, and `namaste`, with
     warm-crayon `[10, 244]` gamut safety.
"""
from __future__ import annotations

import io
import math
import re
import statistics
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import anime_hands_rig as ahr
import crayon_human as ch
import skeletal_pose_engine as spe

try:
    import cairosvg
    import numpy as np
    from PIL import Image
    _HAS_RASTER = True
except Exception:
    _HAS_RASTER = False

_HEX_RE = re.compile(r"#([0-9a-fA-F]{6})\b")
_PROP_SLOT_RE = re.compile(r'<g[^>]*data-hand-layer="prop_slot"[^>]*>.*?</g>(?=\s*<g[^>]*data-hand-layer="fingers_front")', re.DOTALL)


def _render_svg_rgb(svg_str: str, w: int = 270, h: int = 480):
    png = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), output_width=w, output_height=h)
    img = Image.open(io.BytesIO(png)).convert("RGB")
    return np.asarray(img, dtype=np.float32)


class TestV145Wave2HandsAndIK(unittest.TestCase):
    """Kit v145.0.0 Wave 2A: Two-Handed Weapon 2-Bone Arm IK, Bow Nock Pin & Articulated Hands."""

    def test_01_two_hand_weapon_catalog_and_opt_out(self) -> None:
        """TWO_HAND_WEAPONS matches shaft/polearm/heavy weapons and skips off-hand blessing/prop poses."""
        for wp in ("gada", "trishul", "veena", "two_hand_sword", "khanda", "parashu", "spear", "shakti", "hala", "staff", "danda"):
            self.assertTrue(ch._is_two_hand_weapon(wp), f"Expected {wp!r} to be a two-hand weapon")
        for non_two in ("sword", "bow", "dhanush", "chakra", None, ""):
            self.assertFalse(ch._is_two_hand_weapon(non_two), f"Expected {non_two!r} NOT to be a two-hand weapon")

        # Off-hand holding a shield must NOT be hijacked by two-hand IK
        fig_shield = ch.Figure(
            "v145_shield",
            view="front",
            arms=[
                ch.Arm("L", 35, 25, hand="grip", hold="shield"),
                ch.Arm("R", 55, 20, hand="grip", hold="trishul"),
            ],
        )
        self.assertEqual(len(fig_shield._two_hand_ik_joints), 0, "Off-hand holding shield must not engage two-hand IK")

        # Off-hand in explicit abhaya blessing mudra must NOT be hijacked by two-hand IK
        fig_bless = ch.Figure(
            "v145_bless",
            view="front",
            arms=[
                ch.Arm("L", 40, 120, hand="abhaya"),
                ch.Arm("R", 55, 20, hand="grip", hold="trishul"),
            ],
        )
        self.assertEqual(len(fig_bless._two_hand_ik_joints), 0, "Explicit abhaya off-hand must not engage two-hand IK")

    def test_02_two_hand_weapon_ik_gada_and_trishul_12_cels(self) -> None:
        """gada_overhead_smash & trishul_lunge_thrust keep off-hand locked near shaft across 12 cels & 3 views."""
        for track, hold, max_allowed, max_std in (
            ("trishul_lunge_thrust", "trishul", 105.0, 12.0),
            ("gada_overhead_smash", "gada", 295.0, 85.0),
        ):
            for view in ("front", "3/4", "side"):
                dists = []
                for i in range(12):
                    u = i / 11.0
                    st = spe.evaluate_pose_track(track, u)
                    kw = spe.pose_state_to_figure_kwargs(st)
                    fig = ch.Figure(f"v145_{track}_{view}_{i}", view=view, hold=hold, **kw)
                    self.assertEqual(
                        len(fig._two_hand_ik_joints), 1,
                        f"{track} view={view} u={u:.2f}: expected 1 off-hand IK entry",
                    )
                    pL = fig._raw_sockets.get("palm_L")
                    pR = fig._raw_sockets.get("palm_R")
                    self.assertIsNotNone(pL)
                    self.assertIsNotNone(pR)
                    dists.append(math.hypot(pL[0] - pR[0], pL[1] - pR[1]))

                    # Verify off-hand bone lengths & reach constraint (<= 0.96 * (ul + fl))
                    a_off = next(a for a in fig.arms if id(a) in fig._two_hand_ik_joints)
                    S, E, W = fig._two_hand_ik_joints[id(a_off)]
                    l1 = math.hypot(E[0] - S[0], E[1] - S[1])
                    l2 = math.hypot(W[0] - E[0], W[1] - E[1])
                    reach = math.hypot(W[0] - S[0], W[1] - S[1])
                    self.assertLessEqual(
                        reach, 0.96 * (a_off.ul + a_off.fl) + 1.0,
                        f"{track} view={view} u={u:.2f}: off-hand reach {reach:.1f} exceeded 0.96*(ul+fl)",
                    )
                    self.assertAlmostEqual(l1, a_off.ul, delta=2.0)
                    self.assertAlmostEqual(l2, a_off.fl, delta=2.0)

                spread_std = statistics.stdev(dists)
                if view == "side" and track == "gada_overhead_smash":
                    self.assertLessEqual(max(dists), 75.0, f"gada side max={max(dists):.1f} should be <= 75")
                    self.assertLess(spread_std, 20.0, f"gada side std={spread_std:.1f} should be < 20")
                else:
                    self.assertLessEqual(
                        max(dists), max_allowed,
                        f"{track} view={view}: max palm separation {max(dists):.1f} > {max_allowed}",
                    )
                    self.assertLess(
                        spread_std, max_std,
                        f"{track} view={view}: palm separation std {spread_std:.1f} >= {max_std}",
                    )

    def test_03_bow_nock_pinned_to_draw_wrist_zero_overshoot(self) -> None:
        """bow_draw_aim_release pins nock_dist to draw_dist (< 2.0u error, zero behind-hand overshoot)."""
        for view in ("front", "3/4", "side"):
            active_cels = 0
            for i in range(12):
                u = i / 11.0
                st = spe.evaluate_pose_track("bow_draw_aim_release", u)
                kw = spe.pose_state_to_figure_kwargs(st)
                fig = ch.Figure(f"v145_bow_{view}_{i}", view=view, hold="bow", **kw)
                ba = getattr(fig, "_bow_align", {})
                if not ba:
                    continue
                active_cels += 1
                rel_ang, gdx, gdy, eff_draw, nock_loc = next(iter(ba.values()))
                a_bow = next(a for a in fig.arms if ch._is_bow_prop(a.hold))
                a_draw = next(a for a in fig.arms if a is not a_bow)
                bow_sk = "L" if a_bow.sd < 0 else "R"
                draw_sk = "L" if a_draw.sd < 0 else "R"
                flip = fig._weapon_facing_flip()
                p_bow = fig._raw_sockets[f"palm_{bow_sk}"]
                p_draw = fig._raw_sockets[f"palm_{draw_sk}"]
                w_bow = (p_bow[0] - a_bow.hold_dx * flip - gdx, p_bow[1] - a_bow.hold_dy - gdy)
                w_draw = (p_draw[0] - a_draw.hold_dx * flip, p_draw[1] - a_draw.hold_dy)
                draw_dist = math.hypot(w_bow[0] - w_draw[0], w_bow[1] - w_draw[1])
                expected_nock = max(35.0, min(340.0, draw_dist))
                nock_dist = abs(float(nock_loc[0]))
                self.assertLess(
                    abs(nock_dist - expected_nock), 2.0,
                    f"view={view} u={u:.2f}: nock_dist={nock_dist:.2f} vs expected={expected_nock:.2f}",
                )
                if draw_dist >= 35.0:
                    self.assertLessEqual(
                        nock_dist - draw_dist, 0.05,
                        f"view={view} u={u:.2f}: behind-hand overshoot {nock_dist - draw_dist:.2f}u",
                    )
            self.assertGreater(active_cels, 0, f"Expected active draw cels in view={view}")

        # Explicit short-draw test (draw_dist < 135 where legacy min_pull_px used to overshoot heavily!)
        # In side view, u_ang = sd * upper: L (sd=-1) with upper=-85 points +85 forward; R (sd=+1) with upper=65, fore=30 is closer.
        fig_short = ch.Figure(
            "v145_bow_short",
            view="side",
            bow_draw_pull=0.85,
            arms=[
                ch.Arm("L", -85, -85, hand="grip", hold="bow"),
                ch.Arm("R", 75, 55, hand="draw"),
            ],
        )
        self.assertTrue(fig_short._bow_align)
        _, gdx, gdy, _, nock_loc = next(iter(fig_short._bow_align.values()))
        pL = fig_short._raw_sockets["palm_L"]
        pR = fig_short._raw_sockets["palm_R"]
        w_bow = (pL[0] - gdx, pL[1] - gdy)
        draw_dist = math.hypot(w_bow[0] - pR[0], w_bow[1] - pR[1])
        self.assertLess(draw_dist, 180.0)
        nock_dist = abs(float(nock_loc[0]))
        self.assertLess(abs(nock_dist - max(35.0, min(340.0, draw_dist))), 2.0)
        self.assertLessEqual(nock_dist - draw_dist, 0.05)

    def test_04_articulated_hands_both_modes_all_poses_and_gamut(self) -> None:
        """anime_hands_rig.build_articulated_hand_svg is invoked (>0) in storybook & theatrical_anime on all key poses."""
        cases = [
            ("gada", dict(hold="gada", arms=[ch.Arm("L", 15, 10, hand="rest"), ch.Arm("R", 40, 20, hand="grip", hold="gada")])),
            ("trishul", dict(hold="trishul", arms=[ch.Arm("L", 15, 10, hand="rest"), ch.Arm("R", 40, 20, hand="grip", hold="trishul")])),
            ("sword", dict(hold="sword", arms=[ch.Arm("L", 15, 10, hand="rest"), ch.Arm("R", 40, 20, hand="grip", hold="sword")])),
            ("abhaya", dict(arms=[ch.Arm("L", 15, 10, hand="rest"), ch.Arm("R", 45, 120, hand="abhaya")])),
            ("namaste", dict(arms=[ch.Arm("L", 30, -80, hand="namaste"), ch.Arm("R", 30, -80, hand="namaste")])),
        ]
        orig_fn = ahr.build_articulated_hand_svg
        for mode in ("storybook", "theatrical_anime"):
            for view in ("front", "3/4", "side"):
                for label, kw in cases:
                    calls = []

                    def _spy(*args, **kwargs):
                        res = orig_fn(*args, **kwargs)
                        calls.append(res)
                        return res

                    ahr.build_articulated_hand_svg = _spy
                    try:
                        fig = ch.Figure(f"v145_{mode}_{view}_{label}", view=view, proportion_mode=mode, **kw)
                        svg_out = fig.svg()
                    finally:
                        ahr.build_articulated_hand_svg = orig_fn

                    self.assertGreater(
                        len(calls), 0,
                        f"Expected articulated hand calls > 0 for mode={mode}, view={view}, pose={label}",
                    )
                    self.assertIn("data-hand-pose=", svg_out)
                    # Storybook warm-crayon [10, 244] gamut check on emitted hand-only SVG layers (excluding prop_slot)
                    if mode == "storybook":
                        for chunk in calls:
                            hand_only = _PROP_SLOT_RE.sub("", chunk)
                            for hx in _HEX_RE.findall(hand_only):
                                r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
                                self.assertGreaterEqual(min(r, g, b), 10, f"Hand color #{hx} < 10 in {label}")
                                self.assertLessEqual(max(r, g, b), 244, f"Hand color #{hx} > 244 in {label}")

        # Verify articulated_hands=False opt-out works cleanly
        calls_off = []
        ahr.build_articulated_hand_svg = lambda *a, **k: (calls_off.append(1), orig_fn(*a, **k))[1]
        try:
            ch.Figure("v145_opt_out", proportion_mode="storybook", articulated_hands=False, hold="gada")
        finally:
            ahr.build_articulated_hand_svg = orig_fn
        self.assertEqual(len(calls_off), 0, "articulated_hands=False should bypass anime_hands_rig")

    @unittest.skipUnless(_HAS_RASTER, "cairosvg/PIL/numpy required for raster gamut verification")
    def test_05_storybook_articulated_hands_raster_gamut(self) -> None:
        """Rasterized storybook articulated hands across skin palettes stay strictly inside [10, 244] gamut."""
        for skin in ("tan", "fair", "blue"):
            fig = ch.Figure(
                f"v145_rg_{skin}",
                view="front",
                skin=skin,
                proportion_mode="storybook",
                arms=[ch.Arm("L", 25, 15, hand="abhaya"), ch.Arm("R", 50, 25, hand="grip", hold="trishul")],
            )
            sk_clamped = fig._hand_skin_palette(is_far=False)
            for pose in ("trishul_grip", "sword_hilt_grip", "bow_grip", "abhaya_mudra", "dialogue_open"):
                h_svg = ahr.build_articulated_hand_svg(
                    pose, side=1, view="front", sk=sk_clamped, sid=f"rg_{skin}_{pose}",
                    light_dir_x=-0.7, ps=1.25, show_chakra=(pose == "abhaya_mudra"),
                )
                doc = (
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-80 -40 160 180" width="160" height="180">'
                    f'<rect x="-80" y="-40" width="160" height="180" fill="#e8dcc8"/>{h_svg}</svg>'
                )
                rgb = _render_svg_rgb(doc, 160, 180)
                self.assertGreaterEqual(float(rgb.min()), 10.0, f"skin={skin} pose={pose} min RGB {rgb.min()} < 10")
                self.assertLessEqual(float(rgb.max()), 244.0, f"skin={skin} pose={pose} max RGB {rgb.max()} > 244")


if __name__ == "__main__":
    unittest.main()
