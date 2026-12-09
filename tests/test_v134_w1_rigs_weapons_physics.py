#!/usr/bin/env python3
"""
tests/test_v134_w1_rigs_weapons_physics.py — Kit v134.0.0 Hardening Wave 1 (Builder 1)
Strict verification of rigs, weapons, facial acting, deity builders, pose unwrapping, and Verlet substepping.
"""

from __future__ import annotations

import math
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

import anime_face_craft as afc
import crayon_human as ch
import propslib
import secondary_motion_physics as smp
import skeletal_pose_engine as spe
from packs.indic_mythology import myth_cast, myth_devi, myth_gods


class TestV134W1RigsWeaponsPhysics(unittest.TestCase):
    """Comprehensive verification for Kit v134.0.0 Wave 1 Builder 1 fixes."""

    def test_01_weapon_flip_all_51_props_34_and_side(self) -> None:
        """All 51+ props flip sign(weapon_tip_R.x - palm_R.x) cleanly on facing=-1 in 3/4 and side views."""
        all_props = sorted(set(propslib.PROPS.keys()) | set(ch.PROPS.keys()))
        self.assertGreaterEqual(len(all_props), 51, f"Expected >= 51 props, found {len(all_props)}")

        checked = 0
        for view_name in ("three_quarter", "side"):
            for prop in all_props:
                arm_pos = [ch.Arm("L", 12, 18, hand="open"), ch.Arm("R", 26, 52, hand="fist", hold=prop, hold_angle=24.0, hold_dx=12.0)]
                arm_neg = [ch.Arm("L", 12, 18, hand="open"), ch.Arm("R", 26, 52, hand="fist", hold=prop, hold_angle=24.0, hold_dx=12.0)]
                f_pos = ch.Figure(f"wp_{view_name}_{prop}_p", view=view_name, facing=1, arms=arm_pos)
                f_neg = ch.Figure(f"wp_{view_name}_{prop}_n", view=view_name, facing=-1, arms=arm_neg)
                sp = f_pos.get_world_sockets()
                sn = f_neg.get_world_sockets()
                dx_pos = sp["weapon_tip_R"][0] - sp["palm_R"][0]
                dx_neg = sn["weapon_tip_R"][0] - sn["palm_R"][0]
                self.assertGreater(dx_pos, 10.0, f"{view_name} {prop} facing=+1 expected dx>10, got {dx_pos}")
                self.assertLess(dx_neg, -10.0, f"{view_name} {prop} facing=-1 expected dx<-10, got {dx_neg}")
                self.assertAlmostEqual(dx_pos, -dx_neg, delta=1.5, msg=f"{view_name} {prop} asymmetric flip: {dx_pos} vs {dx_neg}")
                checked += 1
        self.assertGreaterEqual(checked, 102)

    def test_02_wrap_hand_no_double_shift_prop_specs_and_active_weapon_sockets(self) -> None:
        """Verify _wrap_hand translate(-dx, -dy) fix, PROP_SPECS WRAP_SKIP/GRIP, and active_weapon_* sockets."""
        # 2a. _wrap_hand must NOT multiply dx by m inside scale(m*s, s)
        old_grip = dict(ch.GRIP["khadga"])
        try:
            ch.GRIP["khadga"] = {"dx": 15, "dy": 4, "scale": 1.0, "mirror": True, "style": "wrap"}
            fig_l = ch.Figure("wh_ds", view="three_quarter", facing=-1, arms=[
                ch.Arm("L", 10, 12, hand="open"),
                ch.Arm("R", 28, 46, hand="fist", hold="khadga", hold_angle=18.0),
            ])
            hands_svg = "".join(fig_l.layers.get("hands", []))
            self.assertIn("scale(-1.0 1.0) translate(-15 -4)", hands_svg)
            self.assertNotIn("translate(15 -4)", hands_svg)
        finally:
            ch.GRIP["khadga"] = old_grip

        # 2b. PROP_SPECS aliases resolved into WRAP_SKIP & GRIP (open-palm props not wrapped)
        for open_prop in ("lotus_bloom", "shankha_conch", "aarti_thali"):
            self.assertIn(open_prop, ch.Figure.WRAP_SKIP, f"{open_prop} missing from WRAP_SKIP")
            fig_op = ch.Figure(f"op_{open_prop}", view="front", arms=[
                ch.Arm("L", 10, 12, hand="open"),
                ch.Arm("R", 24, 42, hand="fist", hold=open_prop),
            ])
            with mock.patch.object(ch.Figure, "_wrap_hand", side_effect=AssertionError("_wrap_hand should not be called")):
                fig_op2 = ch.Figure(f"op2_{open_prop}", view="three_quarter", facing=-1, arms=[
                    ch.Arm("L", 10, 12, hand="open"),
                    ch.Arm("R", 24, 42, hand="fist", hold=open_prop),
                ])
                self.assertIn(f"op2_{open_prop}", fig_op2.svg())
            self.assertIn("active_weapon_palm", fig_op.get_world_sockets())

        # 2c. active_weapon_palm & active_weapon_tip pick primary non-back arm holding a weapon
        fig_l_wp = ch.Figure("act_l", view="three_quarter", facing=1, arms=[
            ch.Arm("L", 22, 48, hand="fist", hold="trishula", hold_angle=15.0, back=False),
            ch.Arm("R", 14, 18, hand="open", back=False),
        ])
        s_l = fig_l_wp.get_world_sockets()
        self.assertEqual(s_l["active_weapon_palm"], s_l["palm_L"])
        self.assertEqual(s_l["active_weapon_tip"], s_l["weapon_tip_L"])

        # Multi-arm: back arm first, non-back arm second -> must pick non-back arm
        fig_ma = ch.Figure("act_ma", view="side", facing=-1, arms=[
            ch.Arm("L", 40, 80, hand="fist", hold="damaru", hold_angle=10.0, back=True),
            ch.Arm("R", 28, 60, hand="fist", hold="trishula", hold_angle=25.0, back=False),
        ])
        s_ma = fig_ma.get_world_sockets()
        self.assertEqual(s_ma["active_weapon_palm"], s_ma["palm_R"])
        self.assertEqual(s_ma["active_weapon_tip"], s_ma["weapon_tip_R"])

        # Unarmed: no active_weapon_palm emitted
        fig_ua = ch.Figure("act_ua", view="front", arms=[ch.Arm("L", 10, 12), ch.Arm("R", 10, 12)])
        self.assertNotIn("active_weapon_palm", fig_ua.get_world_sockets())

    def test_03_brow_lid_kwargs_bt_side_shoulder_mirror_and_ik_cap(self) -> None:
        """Coupled brow-lid kwargs forwarded to anime_face_craft; _bt_active side shoulders mirror; IK sc_leg <= 1.12."""
        # 3a. Brow-lid kwargs stored and forwarded into anime_face_craft.build_anime_eye_svg across all 3 views
        for vw in ("front", "three_quarter", "side"):
            captured = []
            orig_eye = afc.build_anime_eye_svg

            def _spy(*args, **kwargs):
                captured.append(kwargs.get("acting"))
                return orig_eye(*args, **kwargs)

            with mock.patch.object(afc, "build_anime_eye_svg", side_effect=_spy):
                fig = ch.Figure(
                    f"bl_{vw}", view=vw, proportion_mode="anime",
                    lid_slope_deg=-11.5, lower_lid_push=0.32, glabella_tension=0.78,
                )
            self.assertAlmostEqual(fig.lid_slope_deg, -11.5, places=3)
            self.assertAlmostEqual(fig.lower_lid_push, 0.32, places=3)
            self.assertAlmostEqual(fig.glabella_tension, 0.78, places=3)
            self.assertTrue(len(captured) >= 1, f"build_anime_eye_svg not called in {vw}")
            for act in captured:
                self.assertAlmostEqual(act["lid_slope_deg"], -11.5, places=3)
                self.assertAlmostEqual(act["lower_lid_push"], 0.32, places=3)
                self.assertAlmostEqual(act["glabella_tension"], 0.78, places=3)

        # 3b. _bt_active side-view shoulders mirror around 540.0
        f_r = ch.Figure("bt_r", view="side", facing=1, belly_roundness=0.55, muscle_bulk=0.65,
                        arms=[ch.Arm("L", 0, 15), ch.Arm("R", 0, 15)])
        f_l = ch.Figure("bt_l", view="side", facing=-1, belly_roundness=0.55, muscle_bulk=0.65,
                        arms=[ch.Arm("L", 0, 15), ch.Arm("R", 0, 15)])
        self.assertTrue(f_r._bt_active and f_l._bt_active)
        # Near arm on facing=+1 is L (sd=-1); near arm on facing=-1 is R (sd=+1)
        S_r_near, _, _ = f_r.arm_joints_for_view(f_r.arms[0])
        S_l_near, _, _ = f_l.arm_joints_for_view(f_l.arms[1])
        self.assertAlmostEqual(S_r_near[0] + S_l_near[0], 1080.0, delta=0.5,
                               msg=f"Side _bt_active shoulders not mirrored around 540: {S_r_near[0]} vs {S_l_near[0]}")

        # 3c. _solve_grounded_leg_ik caps sc_leg at 1.12 (prevents unbounded rubber-hose stretch)
        fig_ik = ch.Figure("ik_cap", view="front")
        tl, sl = 300.0, 260.0
        max_len = (tl + sl) * 1.12
        Sj_far = (540.0, 1850.0 - (tl + sl) * 1.65)
        K, A = fig_ik._solve_grounded_leg_ik(Sj_far, (540.0, 1850.0), tl, sl, bend_sign=1.0)
        d_thigh = math.hypot(K[0] - Sj_far[0], K[1] - Sj_far[1])
        d_shin = math.hypot(A[0] - K[0], A[1] - K[1])
        d_total = math.hypot(A[0] - Sj_far[0], A[1] - Sj_far[1])
        self.assertLessEqual(d_thigh, tl * 1.12 + 1e-2)
        self.assertLessEqual(d_shin, sl * 1.12 + 1e-2)
        self.assertLessEqual(d_total, max_len + 1e-2)

    def test_04_myth_devi_facing_none_and_expression_pop(self) -> None:
        """durga, sita, kali, raktabija resolve side_left & 3/4_left to facing=-1; kali & raktabija accept expression=."""
        for name, fn in (
            ("durga", myth_devi.durga),
            ("sita", myth_devi.sita),
            ("kali", myth_devi.kali),
            ("raktabija", myth_devi.raktabija),
        ):
            for vw in ("side_left", "3/4_left"):
                fig = fn(uid=f"md_{name}_{vw}", view=vw)
                self.assertEqual(fig.facing, -1, f"{name}(view={vw!r}) resolved facing={fig.facing}, expected -1")
            fig_r = fn(uid=f"md_{name}_sr", view="side")
            self.assertEqual(fig_r.facing, 1, f"{name}(view='side') resolved facing={fig_r.facing}, expected 1")

        # expression= kwarg must never raise TypeError and must be honored
        fk = myth_devi.kali(uid="kl_ex", view="3/4", expression="meditative")
        self.assertEqual(fk.expression, "meditative")
        fr = myth_devi.raktabija(uid="rb_ex", view="side", expression="angry")
        self.assertEqual(fr.expression, "angry")

    def test_05_krishna_face_and_ravana_34_eyes_expression(self) -> None:
        """Krishna honors mouth_open, eyes='closed', expression='meditative', side visemes; Ravana 3/4 closes all eyes."""
        # 5a. Krishna across all 3 views
        for vw in ("front", "three_quarter", "side"):
            k_closed = myth_gods.krishna(uid=f"kr_cl_{vw}", view=vw, eyes="closed")
            face_cl = "".join(k_closed.layers.get("face", []))
            self.assertNotIn("#fbf4e4", face_cl, f"Krishna {vw} eyes='closed' still rendered open sclera")

            k_med = myth_gods.krishna(uid=f"kr_md_{vw}", view=vw, expression="meditative")
            face_md = "".join(k_med.layers.get("face", []))
            self.assertNotIn("#fbf4e4", face_md, f"Krishna {vw} expression='meditative' still rendered open sclera")

            k_mo = myth_gods.krishna(uid=f"kr_mo_{vw}", view=vw, mouth_open=0.65)
            face_mo = "".join(k_mo.layers.get("face", []))
            self.assertIn("#5e2d48", face_mo, f"Krishna {vw} mouth_open=0.65 did not open mouth")

        # 5b. Krishna side-view visemes AH, EE, OO, IH
        for vis in ("AH", "EE", "OO", "IH"):
            k_v = myth_gods.krishna(uid=f"kr_sv_{vis}", view="side", viseme=vis)
            face_v = "".join(k_v.layers.get("face", []))
            self.assertIn("#5e2d48", face_v, f"Krishna side viseme={vis!r} did not open mouth")

        # 5c. myth_cast.ravana 3/4 view forwards eyes and expression to main + all extra heads
        rav_open = myth_cast.ravana(uid="rv_op", view="3/4")
        self.assertGreater(rav_open.svg().count("#fffdf6"), 0)

        rav_cl = myth_cast.ravana(uid="rv_cl", view="3/4", eyes="closed")
        self.assertEqual(rav_cl.svg().count("#fffdf6"), 0, "Ravana 3/4 eyes='closed' still has open sclera")

        rav_med = myth_cast.ravana(uid="rv_md", view="3/4", expression="meditative")
        self.assertEqual(rav_med.svg().count("#fffdf6"), 0, "Ravana 3/4 expression='meditative' still has open sclera")

    def test_06_skeletal_pose_shortest_arc_and_no_windmill_flips(self) -> None:
        """divine_astra_summon, conch_blow_heroic, sword_diagonal_slash, dash_and_slash have no 220-256 deg flips."""
        spe._sync_lifelike_pack()
        tracks = ("divine_astra_summon", "conch_blow_heroic", "sword_diagonal_slash", "dash_and_slash")
        for cid in tracks:
            keys = spe.POSE_TRACKS[cid]
            cache = spe._get_track_spline_cache(keys, cid in spe.CYCLIC_TRACKS)
            for ch_name in ("arm_L_0", "arm_L_1", "arm_L_2", "arm_R_0", "arm_R_1", "arm_R_2"):
                vals = cache["channels"][ch_name]
                for i in range(len(vals) - 1):
                    delta = abs(vals[i + 1] - vals[i])
                    self.assertLessEqual(
                        delta, 180.0 + 1e-6,
                        f"{cid} {ch_name}[{i}->{i+1}] exceeds 180 deg: {delta:.1f}",
                    )

            samples = [spe.evaluate_pose_track(cid, i / 60.0) for i in range(61)]
            for side in ("arm_L", "arm_R"):
                max_rel = max(abs(p[side][1] - p[side][0]) for p in samples)
                self.assertLessEqual(
                    max_rel, 155.0 + 1e-6,
                    f"{cid} {side} forearm-vs-upper-arm wraparound={max_rel:.1f} deg (> 155 deg)",
                )

    def test_07_verlet_substepping_damping_scaling_and_adaptive_passes(self) -> None:
        """VerletChainState.step substeps <= 1/60s (max 12, dt<=0.20s), scales damping, and keeps segment error tight."""
        spec = smp.SecondaryChainSpec(kind="angavastra", n_nodes=8, seg_len_px=24.0, gravity=420.0, damping=0.88)
        wind = smp.WindField(base_vx=180.0, base_vy=20.0, gust_amp=90.0)

        # 7a. Large dt spike (0.80s -> clamped to 0.20s, 12 substeps) remains finite & inextensible
        chain = smp.VerletChainState(spec, anchor_xy=(500.0, 400.0))
        pts = chain.step(0.80, (620.0, 460.0), wind, t=1.0)
        self.assertTrue(np.all(np.isfinite(pts)), "Verlet produced non-finite coordinates on dt=0.80s")
        max_err = max(
            abs(math.hypot(float(pts[i + 1, 0] - pts[i, 0]), float(pts[i + 1, 1] - pts[i, 1])) - spec.seg_len_px)
            for i in range(spec.n_nodes - 1)
        )
        self.assertLessEqual(max_err, 1.5, f"Verlet max segment error {max_err:.3f}px > 1.5px after dt=0.80s jump")

        # 7b. Framerate-independent damping parity: 1 step at dt=1/24 vs 2 steps at dt=1/48
        c24 = smp.VerletChainState(spec, anchor_xy=(500.0, 400.0))
        c48 = smp.VerletChainState(spec, anchor_xy=(500.0, 400.0))
        for k in range(12):
            p24 = c24.step(1.0 / 24.0, (500.0 + k * 6.0, 400.0), wind, t=(k + 1) / 24.0)
            c48.step(1.0 / 48.0, (500.0 + (k + 0.5) * 6.0, 400.0), wind, t=(k + 0.5) / 24.0)
            p48 = c48.step(1.0 / 48.0, (500.0 + k * 6.0, 400.0), wind, t=(k + 1) / 24.0)
        tip_diff = math.hypot(float(p24[-1, 0] - p48[-1, 0]), float(p24[-1, 1] - p48[-1, 1]))
        self.assertLess(tip_diff, 12.0, f"24fps vs 48fps Verlet tip divergence too large: {tip_diff:.2f}px")


if __name__ == "__main__":
    unittest.main()
