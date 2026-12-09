#!/usr/bin/env python3
"""
tests/test_v133_w1_backdrops_camera_creatures.py — Kit v133.0.0 Wave 1 Builder 3 Verification
Strictly verifies:
  1. palace_darbar_interior at 540x960 has 0 solid black letterbox rows at top/bottom.
  2. forest_ashram, shumbha_fortress, vindhya_peaks, kailash_snow, celestial_court (and palace presets)
     have painted ground/floor on-screen and within <= 25 px of declared walkable_y_min_norm at 640x360 and 540x960.
  3. Premultiplied DoF blur in compose_multiplane_frame on bright (220,200,160) fg over (230,220,200) bg
     has min_rgb >= 158 (zero dark bokeh halo).
  4. OTS_RACK_R exists with focus_z_start < focus_z_end matching OTS_RACK_L; floor_locked=True satisfies
     far_bg <= mid_bg <= hero; DUTCH_TENSION has 0 border-marker leaks at 640x360 and 540x960;
     ImpactImpulse(amp_xy=(-30.0, -25.0), instant_recoil=False) clamps to [-14.0, 14.0] and honors amp_xy[1].
  5. chariot_charge_impact with facing=-1 moves fb_x strictly leftward (> 150 px) and facing=+1 rightward,
     and chariot_sunken floorboard accounts for the 6-degree inner tilt.
"""
from __future__ import annotations

import math
import re
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import creature_vehicle_rig as cvr
import high_detail_backdrop_router as hdbr
import multiplane_camera_compositor as mcc


def _apply_cover_transform(svg: str, raw_y: float) -> float:
    """Apply enclosing legacy 1600x900 cover-scale <g transform="translate(tx ty) scale(sc)"> if present."""
    m = re.search(r'<g transform="translate\(([0-9.-]+)\s+([0-9.-]+)\)\s+scale\(([0-9.]+)\)">', svg)
    if m:
        ty = float(m.group(2))
        sc = float(m.group(3))
        return ty + sc * raw_y
    return raw_y


def _extract_painted_ground_y(preset: str, svg: str, w: int, h: int) -> float:
    """Extract the painted ground/floor/terrace/plateau start Y coordinate in output screen pixels."""
    if preset == "forest_ashram":
        # himalaya_ganga bank_l: <path d="M-20 {bk_y0} Q... fill="#9c8f72"
        m = re.search(r'<path d="M-20\s+([0-9.]+)\s+Q[^"]+"\s+fill="#9c8f72"', svg)
        assert m, f"Could not find himalaya_ganga riverbank path in {preset} SVG"
        return _apply_cover_transform(svg, float(m.group(1)))
    if preset == "shumbha_fortress":
        # shumbha_fortress ground_grad rect: <rect ... y="{sf_gy}" ... fill="url(#...sfgr)"
        m = re.search(r'<rect[^>]*\by="([0-9.]+)"[^>]*fill="url\(#[^"]*sfgr[^"]*\)"', svg)
        assert m, f"Could not find shumbha_fortress ground_grad rect in SVG"
        return _apply_cover_transform(svg, float(m.group(1)))
    if preset == "vindhya_peaks":
        # vindhya_hills ground_grad rect: <rect ... y="{vh_gy}" ... fill="url(#...vhgr)"
        m = re.search(r'<rect[^>]*\by="([0-9.]+)"[^>]*fill="url\(#[^"]*vhgr[^"]*\)"', svg)
        assert m, f"Could not find vindhya_hills ground_grad rect in SVG"
        return _apply_cover_transform(svg, float(m.group(1)))
    if preset == "kailash_snow":
        # kailash_summit plateau: <path d="M-20 {y0} Q{x1} {y1} {cx} {y_mid} ... fill="url(#...klpl...)"
        m = re.search(
            r'<path d="M-20\s+([0-9.]+)\s+Q[0-9.]+\s+[0-9.]+\s+[0-9.]+\s+([0-9.]+)\s+Q[^"]+"\s+fill="url\(#[^"]*klpl[^"]*\)"',
            svg,
        )
        assert m, f"Could not find kailash_summit plateau path in SVG"
        return float(m.group(2))
    if preset == "celestial_court":
        # indraloka_palace_clouds terrace: <path d="M-20 {ty0+22} Q{cx} {ty0-12} {w+20} {ty0+22} ... fill="url(#...iltg...)"
        m = re.search(
            r'<path d="M-20\s+([0-9.]+)\s+Q[0-9.]+\s+([0-9.]+)\s+[0-9.]+\s+[0-9.]+\s+V[^"]+"\s+fill="url\(#[^"]*iltg[^"]*\)"',
            svg,
        )
        assert m, f"Could not find indraloka_palace_clouds terrace path in SVG"
        y_edge, y_ctrl = float(m.group(1)), float(m.group(2))
        # Quadratic Bezier midpoint at t=0.5 is 0.5 * y_edge + 0.5 * y_ctrl
        return 0.5 * (y_edge + y_ctrl)
    if preset == "palace_hall":
        # build_lanka_sandstone_terrace_deck floor: y_floor = h * 0.700
        m = re.search(r'<rect[^>]*\by="([0-9.]+)"[^>]*fill="url\(#[^"]*_flr\)"', svg)
        assert m, "Could not find palace_hall sandstone terrace floor rect"
        return float(m.group(1))
    if preset == "palace_darbar_interior":
        # Darbar floor rect at y=504 inside viewBox height 720 -> scaled to h
        m = re.search(r'<rect x="0" y="([0-9.]+)" width="1280" height="216" fill="url\(#[^"]*_floor\)"', svg)
        assert m, "Could not find palace_darbar_interior floor rect"
        return float(m.group(1)) * (h / 720.0)
    raise ValueError(f"Unsupported preset {preset}")


class TestV133W1BackdropsCameraCreatures(unittest.TestCase):
    def test_01_palace_darbar_interior_9x16_zero_letterbox(self) -> None:
        """palace_darbar_interior rendered at 540x960 has 0 solid black letterbox rows at top/bottom."""
        svg, rgb = hdbr.render_high_detail_backdrop("palace_darbar_interior", width=540, height=960)
        self.assertEqual(rgb.shape, (960, 540, 3))
        self.assertIn('preserveAspectRatio="xMidYMid slice"', svg)

        row_means = rgb.mean(axis=(1, 2))
        row_maxs = rgb.max(axis=(1, 2))
        # Solid black letterbox rows would have very low mean (< 15) or max <= 10
        black_rows = int(np.sum((row_means < 15.0) | (row_maxs <= 10)))
        top_black = int(np.sum(row_means[:120] < 15.0))
        bot_black = int(np.sum(row_means[-120:] < 15.0))
        print(
            f"[darbar 540x960] black_rows={black_rows} top_black={top_black} bot_black={bot_black} "
            f"top_mean={row_means[:10].mean():.1f} bot_mean={row_means[-10:].mean():.1f}"
        )
        self.assertEqual(black_rows, 0)
        self.assertEqual(top_black, 0)
        self.assertEqual(bot_black, 0)

    def test_02_backdrop_ground_calibration_640x360_and_540x960(self) -> None:
        """Painted ground/floor starts on-screen and within <= 25 px of walkable_y_min_norm at 640x360 & 540x960."""
        presets = (
            "forest_ashram",
            "shumbha_fortress",
            "vindhya_peaks",
            "kailash_snow",
            "celestial_court",
            "palace_hall",
            "palace_darbar_interior",
        )
        for preset in presets:
            meta = hdbr.get_backdrop_camera_meta(preset)
            wmin_norm = float(meta["walkable_y_min_norm"])
            hz_norm = float(meta["horizon_y_norm"])
            self.assertLess(hz_norm, wmin_norm, f"{preset}: horizon_y_norm must be < walkable_y_min_norm")

            for w, h in ((640, 360), (540, 960)):
                svg, rgb = hdbr.render_high_detail_backdrop(preset, width=w, height=h)
                self.assertEqual(rgb.shape, (h, w, 3))
                painted_y = _extract_painted_ground_y(preset, svg, w, h)
                declared_y = wmin_norm * h
                diff_px = abs(painted_y - declared_y)
                diff_norm = abs(painted_y / float(h) - wmin_norm)
                print(
                    f"[ground {preset:22s} {w}x{h}] painted_y={painted_y:6.1f} "
                    f"declared_y={declared_y:6.1f} diff={diff_px:5.2f}px ({diff_norm:.4f})"
                )
                self.assertGreater(painted_y, 0.0, f"{preset} {w}x{h}: ground above frame")
                self.assertLess(painted_y, float(h), f"{preset} {w}x{h}: ground off-screen below {h}px")
                self.assertLessEqual(
                    diff_px,
                    25.0,
                    f"{preset} {w}x{h}: ground diff {diff_px:.2f}px > 25px",
                )
                self.assertLessEqual(
                    diff_norm,
                    0.03,
                    f"{preset} {w}x{h}: ground norm diff {diff_norm:.4f} > 0.03",
                )

        # Direct call verification on myth_backdrops proportional offsets at 640x360 and 540x960
        from packs.indic_mythology import myth_backdrops as mb
        for w, h in ((640, 360), (540, 960)):
            hg_svg = mb.himalaya_ganga(w=w, h=h)
            m_hg = re.search(r'<path d="M-20\s+([0-9.]+)\s+Q[^"]+"\s+fill="#9c8f72"', hg_svg)
            assert m_hg
            hg_y = float(m_hg.group(1))
            self.assertLess(hg_y, float(h), f"Direct himalaya_ganga({w},{h}) bank off-screen: {hg_y}")
            self.assertLessEqual(abs(hg_y - 0.76 * h), 2.0)

            sf_svg = mb.shumbha_fortress(w=w, h=h)
            m_sf = re.search(r'<rect[^>]*\by="([0-9.]+)"[^>]*fill="url\(#[^"]*sfgr[^"]*\)"', sf_svg)
            assert m_sf
            sf_y = float(m_sf.group(1))
            self.assertLess(sf_y, float(h), f"Direct shumbha_fortress({w},{h}) ground off-screen: {sf_y}")
            self.assertLessEqual(abs(sf_y - 0.75 * h), 2.0)

            vh_svg = mb.vindhya_hills(w=w, h=h)
            m_vh = re.search(r'<rect[^>]*\by="([0-9.]+)"[^>]*fill="url\(#[^"]*vhgr[^"]*\)"', vh_svg)
            assert m_vh
            vh_y = float(m_vh.group(1))
            self.assertLess(vh_y, float(h), f"Direct vindhya_hills({w},{h}) ground off-screen: {vh_y}")
            self.assertLessEqual(abs(vh_y - 0.66 * h), 2.0)

    def test_03_premultiplied_dof_blur_zero_dark_halo(self) -> None:
        """Premultiplied DoF blur on bright (220,200,160) fg over (230,220,200) bg has min_rgb >= 158."""
        w, h = 320, 180
        far_bg = np.zeros((h, w, 3), dtype=np.uint8)
        far_bg[:, :] = (230, 220, 200)

        fg_actor = np.zeros((h, w, 4), dtype=np.uint8)
        fg_actor[40:140, 90:230, :3] = (220, 200, 160)
        fg_actor[40:140, 90:230, 3] = 255

        cam = mcc.CameraStateEval(
            pan_x=0.0,
            pan_y=0.0,
            zoom=1.0,
            roll_deg=0.0,
            shake_x=0.0,
            shake_y=0.0,
            shake_roll=0.0,
            focus_z=0.50,
            pitch_deg=0.0,
        )
        out = mcc.compose_multiplane_frame(
            {"far_bg": far_bg, "fg_actor": fg_actor},
            cam,
            out_size=(w, h),
            dof_strength=3.2,
            allow_hero_dof=True,
        )
        min_rgb = int(out.min())
        # Verify blur actually occurred along the boundary (intermediate pixel values between 160 and 200 in B channel)
        edge_band = out[36:44, 150:170, 2]
        has_grad = int(edge_band.max()) - int(edge_band.min()) >= 10
        print(f"[DoF premul] min_rgb={min_rgb} edge_b_range=({int(edge_band.min())}, {int(edge_band.max())})")
        self.assertGreaterEqual(min_rgb, 158, f"Dark bokeh halo detected: min_rgb={min_rgb} < 158")
        self.assertTrue(has_grad, "Expected DoF blur transition at fg_actor boundary")

    def test_04_camera_grammar_ots_rack_r_floor_locked_dutch_tension_and_impulse_clamp(self) -> None:
        """Verify OTS_RACK_R, floor_locked monotonicity, DUTCH_TENSION zero border leaks, and ImpactImpulse clamp."""
        # 4a. OTS_RACK_R
        self.assertIn("OTS_RACK_R", mcc.CAMERA_GRAMMAR_PRESETS)
        rack_l = mcc.CAMERA_GRAMMAR_PRESETS["OTS_RACK_L"]
        rack_r = mcc.CAMERA_GRAMMAR_PRESETS["OTS_RACK_R"]
        self.assertLess(rack_r["focus_z_start"], rack_r["focus_z_end"])
        self.assertEqual(rack_r["focus_z_start"], rack_l["focus_z_start"])
        self.assertEqual(rack_r["focus_z_end"], rack_l["focus_z_end"])
        self.assertEqual(rack_r["pan_start_xy"][0], -rack_l["pan_start_xy"][0])
        self.assertEqual(rack_r["pan_end_xy"][0], -rack_l["pan_end_xy"][0])
        resolved_r = mcc.resolve_camera_grammar_preset("OTS_RACK_R")
        self.assertEqual(resolved_r["preset_name"], "OTS_RACK_R")

        # 4b. floor_locked monotonicity: far_bg <= mid_bg <= hero
        s_far = mcc.get_plane_spec("far_bg", floor_locked=True)
        s_mid = mcc.get_plane_spec("mid_bg", floor_locked=True)
        s_hero = mcc.get_plane_spec("hero", floor_locked=True)
        self.assertLessEqual(s_far.pan_mult, s_mid.pan_mult)
        self.assertLessEqual(s_mid.pan_mult, s_hero.pan_mult)
        self.assertLessEqual(s_far.zoom_mult, s_mid.zoom_mult)
        self.assertLessEqual(s_mid.zoom_mult, s_hero.zoom_mult)

        # 4c. DUTCH_TENSION zero border-marker leaks at 640x360, 540x960, and 1280x720
        dutch = mcc.resolve_camera_grammar_preset("DUTCH_TENSION")
        for out_w, out_h in ((640, 360), (540, 960), (1280, 720)):
            for use_overscan in (False, True):
                if use_overscan:
                    px, py = mcc.get_overscan_padding((out_w, out_h))
                    pw, ph = out_w + 2 * px, out_h + 2 * py
                else:
                    pw, ph = out_w, out_h
                bg = np.full((ph, pw, 3), (100, 120, 140), dtype=np.uint8)
                # Paint 1px bright magenta border marker
                bg[0, :] = (255, 0, 255)
                bg[-1, :] = (255, 0, 255)
                bg[:, 0] = (255, 0, 255)
                bg[:, -1] = (255, 0, 255)

                for u in (0.0, 0.5, 1.0):
                    cam = mcc.evaluate_camera_move(dutch["cam_move"], u, t_sec=u * 3.0)
                    out = mcc.compose_multiplane_frame({"far_bg": bg}, cam, out_size=(out_w, out_h))
                    # Any leak of magenta border (255,0,255) raises R and B while lowering G
                    leaks = int(np.sum((out[:, :, 0] > 140) & (out[:, :, 1] < 95) & (out[:, :, 2] > 170)))
                    self.assertEqual(
                        leaks,
                        0,
                        f"DUTCH_TENSION border leak ({leaks} px) at {out_w}x{out_h} overscan={use_overscan} u={u}",
                    )
        print("[DUTCH_TENSION] 0 border-marker leaks across 640x360, 540x960, 1280x720 (overscan=False/True)")

        # 4d. ImpactImpulse clamp [-14.0, 14.0] and tuple amp_xy[1] support
        imp_neg = mcc.ImpactImpulse(t_hit=0.0, amp_xy=(-30.0, -25.0), instant_recoil=False, decay_rate=10.0)
        move_neg = mcc.CameraMoveV101(handheld_amp_px=0.0, impulses=(imp_neg,))
        imp_zero_y = mcc.ImpactImpulse(t_hit=0.0, amp_xy=(-30.0, 0.0), instant_recoil=False, decay_rate=10.0)
        move_zero_y = mcc.CameraMoveV101(handheld_amp_px=0.0, impulses=(imp_zero_y,))

        max_abs_sx, max_abs_sy = 0.0, 0.0
        max_zero_sy = 0.0
        for i in range(1, 100):
            u = i / 100.0
            st = mcc.evaluate_camera_move(move_neg, u, t_sec=u * 3.0, shot_duration_s=3.0)
            st_zy = mcc.evaluate_camera_move(move_zero_y, u, t_sec=u * 3.0, shot_duration_s=3.0)
            max_abs_sx = max(max_abs_sx, abs(st.shake_x))
            max_abs_sy = max(max_abs_sy, abs(st.shake_y))
            max_zero_sy = max(max_zero_sy, abs(st_zy.shake_y))
            self.assertGreaterEqual(st.shake_x, -14.0)
            self.assertLessEqual(st.shake_x, 14.0)
            self.assertGreaterEqual(st.shake_y, -14.0)
            self.assertLessEqual(st.shake_y, 14.0)
        print(f"[ImpactImpulse clamp] max_abs_sx={max_abs_sx:.2f} max_abs_sy={max_abs_sy:.2f} zero_y_sy={max_zero_sy:.4f}")
        self.assertGreater(max_abs_sy, 1.0, "Expected non-zero shake_y for amp_xy=(-30.0, -25.0)")
        self.assertAlmostEqual(max_zero_sy, 0.0, places=6, msg="amp_xy[1]=0.0 must yield shake_y=0.0")

    def test_05_creature_facing_motion_and_chariot_sunken_tilt(self) -> None:
        """chariot_charge_impact with facing=-1 moves fb_x strictly leftward (> 150 px) and facing=+1 rightward."""
        p0 = cvr.evaluate_creature_track("chariot_charge_impact", 0.0)
        p1 = cvr.evaluate_creature_track("chariot_charge_impact", 1.0)

        fb_l0 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p0, facing=-1)
        fb_l1 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p1, facing=-1)
        delta_left = fb_l0[0] - fb_l1[0]

        fb_r0 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p0, facing=1)
        fb_r1 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p1, facing=1)
        delta_right = fb_r1[0] - fb_r0[0]

        sad_l0 = cvr.get_creature_saddle_xy("chariot", p0, facing=-1)
        sad_l1 = cvr.get_creature_saddle_xy("chariot", p1, facing=-1)

        svg_l0 = cvr.render_creature_svg("chariot", p0, facing=-1)
        svg_l1 = cvr.render_creature_svg("chariot", p1, facing=-1)
        m0 = re.search(r'transform="translate\(([0-9.-]+)\s+[0-9.-]+\)', svg_l0)
        m1 = re.search(r'transform="translate\(([0-9.-]+)\s+[0-9.-]+\)', svg_l1)
        assert m0 and m1
        svg_cx0, svg_cx1 = float(m0.group(1)), float(m1.group(1))

        print(
            f"[chariot_charge_impact] facing=-1 fb_x: {fb_l0[0]:.1f}->{fb_l1[0]:.1f} (leftward={delta_left:.1f}px) | "
            f"facing=+1 fb_x: {fb_r0[0]:.1f}->{fb_r1[0]:.1f} (rightward={delta_right:.1f}px) | "
            f"svg_cx(-1): {svg_cx0:.1f}->{svg_cx1:.1f}"
        )
        self.assertGreater(delta_left, 150.0, f"facing=-1 must move leftward by >150px, got {delta_left:.1f}px")
        self.assertGreater(delta_right, 150.0, f"facing=+1 must move rightward by >150px, got {delta_right:.1f}px")
        self.assertLess(sad_l1[0], sad_l0[0] - 150.0)
        self.assertLess(svg_cx1, svg_cx0 - 150.0)

        # Verify 6-deg tilt in chariot_sunken floorboard socket around pivot (-92, 38)
        neutral = {"body_dx": 0.0, "body_dy": 0.0, "body_pitch_deg": 0.0}
        fb_norm = cvr.get_creature_prop_socket_xy("chariot", "floorboard", neutral, facing=1)
        fb_sunk = cvr.get_creature_prop_socket_xy("chariot_sunken", "floorboard", neutral, facing=1)
        expected_dx = -((6.0 - 38.0) * math.sin(math.radians(6.0)))
        expected_dy = (38.0 + (6.0 - 38.0) * math.cos(math.radians(6.0))) - 6.0
        self.assertAlmostEqual(fb_sunk[0] - fb_norm[0], expected_dx, delta=0.15)
        self.assertAlmostEqual(fb_sunk[1] - fb_norm[1], expected_dy, delta=0.15)
        print(
            f"[chariot_sunken 6deg tilt] normal_fb={fb_norm} sunken_fb={fb_sunk} "
            f"dx={fb_sunk[0]-fb_norm[0]:+.2f} (exp {expected_dx:+.2f})"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
