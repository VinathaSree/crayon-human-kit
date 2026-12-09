#!/usr/bin/env python3
"""Kit v133.0.0 Wave 1 Builder 2 — Strict Quantitative Verification Suite.

Verifies Character Rigs, Weapons, Motion & Facial Deep Fixes:
  1. Multi-arm 3/4 (shiva, durga, ravana 10-arm): near-side back=True arms stay on near shoulder.
  2. 3/4_left (rama, shiva, krishna): arm mirror symmetry error < 20 px.
  3. side_left bow_draw_aim_release: arrow points LEFT (arrow_dx < -50 px), and non-bow weapons
     (sword, trishul, gada) do NOT render in arms_back.
  4. side combat socket drift (hand_rendered vs palm_socket): < 10 px across
     bow_draw_aim_release, sword_diagonal_slash, trishul_lunge_thrust, chakra_spin_throw.
  5. myth_gods.rama() bow grip offset < 15 px across all 4 views;
     myth_gods.rama(view="side_left").facing == -1;
     myth_asura.ravana(n_arms=4) has 4 arms;
     myth_cast.ravana().get_world_sockets() succeeds.
  6. pose_state_to_figure_kwargs forwards all 8 secondary physics channels;
     solve_secondary_motion_track at dt=0.80s stays finite < 500 deg/s;
     Verlet dash jump stays <= 1.25x seg_len;
     grounded stance foot hover < 2.0 px; zero elbow hairpins (< 25 deg).
  7. Ravana A, I, U, E, O visemes are distinct AND emotion="meditative" suppresses glowing eyes;
     canon_pose_hook / side_face_anatomy / facial_acting_director / anime_hands_rig / animal_head_human_studio fixes.
"""

from __future__ import annotations

import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import crayon_human as ch
import skeletal_pose_engine as spe
import lifelike_motion_pack as lmp  # noqa: F401 - registers extended tracks
import secondary_motion_physics as smp
import canon_pose_hook as cph
import side_face_anatomy as sfa
import facial_acting_director as fad
import anime_hands_rig as ahr
from packs.indic_mythology import myth_gods, myth_devi, myth_cast, myth_asura, myth_shakti, animal_head_human_studio


class TestV133W1RigsWeaponsMotion(unittest.TestCase):
    """Strict quantitative tests for Kit v133.0.0 Wave 1 Builder 2."""

    def test_01_multiarm_34_near_shoulder_stays_on_near_side(self) -> None:
        """Multi-arm 3/4 (shiva, durga, ravana 10-arm): near-side back=True arms stay on near shoulder."""
        builders = [
            ("shiva", lambda: myth_gods.shiva(view="3/4", facing=1)),
            ("durga", lambda: myth_devi.durga(view="3/4", facing=1)),
            ("ravana_10", lambda: myth_asura.ravana(view="3/4", facing=1, n_arms=10)),
        ]
        for label, fn in builders:
            fig = fn()
            fig.svg()
            fan = ch.solve_multiarm_shoulder_fan(fig.arms, fig.sw, view="three_quarter", facing=1)
            near_front_xs = [f["sx"] for f in fan if f["sd"] == -1 and not f["is_back"]]
            near_back_xs = [f["sx"] for f in fan if f["sd"] == -1 and f["is_back"]]
            self.assertTrue(near_front_xs, f"{label}: missing near front arm")
            self.assertTrue(near_back_xs, f"{label}: missing near back arm")
            ref_x = near_front_xs[0]
            for bx in near_back_xs:
                # Must remain on near shoulder (< 540, within 80 px of near front arm — never +280px teleport)
                self.assertLess(bx, 540.0, f"{label}: near-side back arm teleported across centerline: sx={bx}")
                self.assertLess(abs(bx - ref_x), 80.0, f"{label}: near-side back arm drift too large: |{bx}-{ref_x}|")

            # Also verify arm_joints_for_view keeps near-side back=True arms on near shoulder
            for arm in fig.arms:
                if arm.sd == -1 and arm.back:
                    S, _, _ = fig.arm_joints_for_view(arm)
                    self.assertLess(S[0], 540.0, f"{label}: arm_joints_for_view teleported near back arm to {S[0]}")

            # Also verify secondary multi-arm sockets (palm_L2/R2) are preserved
            socks = fig.get_world_sockets()
            self.assertIn("palm_L2", socks, f"{label}: missing secondary socket palm_L2")
            self.assertIn("palm_R2", socks, f"{label}: missing secondary socket palm_R2")

    def test_02_tq_left_arm_mirror_symmetry(self) -> None:
        """3/4_left (rama, shiva, krishna): arm mirror symmetry error < 20 px."""
        for name in ("rama", "shiva", "krishna"):
            fn = getattr(myth_gods, name)
            f_r = fn(view="3/4", facing=1)
            f_l = fn(view="3/4_left")
            self.assertEqual(f_l.facing, -1, f"{name}(view='3/4_left') must auto-resolve facing=-1")
            f_r.svg()
            f_l.svg()
            sr = f_r.get_world_sockets()
            sl = f_l.get_world_sockets()
            for key in ("palm_L", "palm_R"):
                self.assertIn(key, sr)
                self.assertIn(key, sl)
                mirror_err = abs((sr[key][0] + sl[key][0]) - 1080.0)
                y_err = abs(sr[key][1] - sl[key][1])
                self.assertLess(
                    mirror_err, 20.0,
                    f"{name} 3/4_left {key} mirror error={mirror_err:.2f}px (R={sr[key]}, L={sl[key]})",
                )
                self.assertLess(y_err, 5.0, f"{name} 3/4_left {key} Y drift={y_err:.2f}px")

    def test_03_side_left_bow_aim_and_foreground_weapons(self) -> None:
        """side_left bow_draw_aim_release aims LEFT (arrow_dx < -50 px); non-bow weapons not in arms_back."""
        st = spe.evaluate_pose_track("bow_draw_aim_release", 0.55)
        kw = spe.pose_state_to_figure_kwargs(st, facing=-1, view="side_left")
        fig_bow = ch.Figure("v133_bow_sl", view="side_left", hold="dhanush", **kw)
        fig_bow.svg()
        socks = fig_bow.get_world_sockets()
        # Bow arm is R when facing=-1; draw arm is L
        bow_arm = next(a for a in fig_bow.arms if ch._is_bow_prop(a.hold))
        bow_sk = "L" if bow_arm.sd < 0 else "R"
        draw_sk = "R" if bow_sk == "L" else "L"
        arrow_dx = socks[f"palm_{bow_sk}"][0] - socks[f"palm_{draw_sk}"][0]
        tip_dx = socks[f"weapon_tip_{bow_sk}"][0] - socks[f"palm_{bow_sk}"][0]
        self.assertLess(arrow_dx, -50.0, f"side_left bow_draw_aim_release arrow_dx={arrow_dx:.1f} should be < -50")
        self.assertLess(tip_dx, -50.0, f"side_left bow weapon_tip dx={tip_dx:.1f} should be < -50")

        # Non-bow weapons (sword, trishul, gada) must NOT render in arms_back across three_quarter, side, side_left
        for vw in ("three_quarter", "side", "side_left"):
            for wp in ("sword", "trishul", "gada"):
                fig = ch.Figure(f"v133_{vw}_{wp}", view=vw, hold=wp)
                fig.svg()
                arms_back_svg = "".join(fig.layers.get("arms_back", []))
                hands_svg = "".join(fig.layers.get("hands", [])) + "".join(fig.layers.get("front", []))
                self.assertGreater(len(hands_svg), 50, f"{vw}/{wp}: foreground hands layer should contain weapon")
                # Verify primary weapon-holding arm wasn't pushed to arms_back
                w_arm = next(a for a in fig.arms if a.hold == wp)
                self.assertFalse(w_arm.back)
                # Foreground arms layer must be non-empty
                self.assertTrue(fig.layers.get("arms"), f"{vw}/{wp}: primary weapon arm missing from foreground arms")
                # Check that the weapon prop SVG is NOT inside arms_back
                prop_snippet = fig._render_held_prop(wp, sd=w_arm.sd)[:60]
                if prop_snippet:
                    self.assertNotIn(prop_snippet, arms_back_svg, f"{vw}/{wp}: weapon rendered in arms_back!")

    def test_04_side_combat_socket_drift_under_10px(self) -> None:
        """side combat socket drift (arm_joints_for_view rendered wrist vs palm_socket): < 10 px."""
        clips = [
            ("bow_draw_aim_release", "dhanush"),
            ("sword_diagonal_slash", "sword"),
            ("trishul_lunge_thrust", "trishul"),
            ("chakra_spin_throw", "chakra"),
        ]
        for clip_id, weapon in clips:
            for fc in (1, -1):
                vw = "side" if fc > 0 else "side_left"
                st = spe.evaluate_pose_track(clip_id, 0.55)
                kw = spe.pose_state_to_figure_kwargs(st, facing=fc, view=vw)
                fig = ch.Figure(f"v133_sock_{clip_id}_{fc}", view=vw, hold=weapon, **kw)
                fig.svg()
                socks = fig.get_world_sockets()
                for arm in fig.arms:
                    sk = "L" if arm.sd < 0 else "R"
                    _, _, W_calc = fig.arm_joints_for_view(arm)
                    # Compare raw recorded socket (from _hand_side) against arm_joints_for_view
                    raw_palm = fig._raw_sockets.get(f"palm_{sk}")
                    self.assertIsNotNone(raw_palm, f"{clip_id} fc={fc}: _raw_sockets missing palm_{sk}")
                    # Account for hold_dx/hold_dy and _bow_align
                    ba = getattr(fig, "_bow_align", {}).get(id(arm))
                    h_dx = arm.hold_dx * (1.0 if fc >= 0 else -1.0) + (ba[1] if ba else 0.0)
                    h_dy = arm.hold_dy + (ba[2] if ba else 0.0)
                    expected = (W_calc[0] + h_dx, W_calc[1] + h_dy)
                    drift = math.hypot(raw_palm[0] - expected[0], raw_palm[1] - expected[1])
                    self.assertLess(
                        drift, 10.0,
                        f"{clip_id} fc={fc} {sk}: socket drift={drift:.2f}px (raw={raw_palm}, calc={expected})",
                    )
                    self.assertIn(f"palm_{sk}", socks)

    def test_05_myth_builders_bow_grip_facing_arms_and_multihead(self) -> None:
        """rama bow grip < 15px across 4 views; rama(side_left).facing==-1; ravana(n_arms=4)==4; MultiHead sockets."""
        # 5a. Check GRIP override for dhanush/dhanush_d/dhanush_bare is < 15 px
        for key in ("dhanush", "dhanush_d", "dhanush_bare"):
            gp = ch._get_grip(key)
            off = math.hypot(float(gp.get("dx", 0)), float(gp.get("dy", 0)))
            self.assertLess(off, 15.0, f"GRIP[{key!r}] offset={off:.1f}px must be < 15px")

        # 5b. Rama bow grip across all 4 views + auto-facing on side_left
        for vw in ("front", "3/4", "side", "side_left"):
            rm = myth_gods.rama(view=vw)
            rm.svg()
            bow_arm = next(a for a in rm.arms if ch._is_bow_prop(a.hold))
            gp = ch._get_grip(bow_arm.hold)
            off = math.hypot(float(gp.get("dx", 0)) + bow_arm.hold_dx, float(gp.get("dy", 0)) + bow_arm.hold_dy)
            self.assertLess(off, 15.0, f"rama(view={vw}) bow grip offset={off:.1f}px >= 15px")
        self.assertEqual(myth_gods.rama(view="side_left").facing, -1)
        self.assertEqual(myth_gods.rama(view="3/4_left").facing, -1)
        self.assertEqual(myth_gods.rama(view="side_left", facing=1).facing, 1)

        # 5c. Krishna side_left no double-negation (hand holding bansuri projects LEFT < 540)
        kr_l = myth_gods.krishna(view="side_left")
        self.assertEqual(kr_l.facing, -1)
        kr_l.svg()
        kr_socks = kr_l.get_world_sockets()
        self.assertLess(kr_socks["palm_R"][0], 540.0, f"krishna side_left palm_R={kr_socks['palm_R']} should be < 540")

        # 5d. myth_asura.ravana(n_arms=4) has 4 arms + side_left facing=-1
        rav4 = myth_asura.ravana(n_arms=4, view="side_left")
        self.assertEqual(len(rav4.arms), 4, f"ravana(n_arms=4) returned {len(rav4.arms)} arms")
        self.assertEqual(rav4.facing, -1)

        # 5e. myth_cast.ravana().get_world_sockets() succeeds and side_left works
        mc_rav = myth_cast.ravana(view="side_left")
        self.assertEqual(mc_rav.facing, -1)
        mc_rav.svg()
        mc_socks = mc_rav.get_world_sockets()
        self.assertIn("palm_L", mc_socks)
        self.assertIn("head_center", mc_socks)

        # 5f. animal_head_human_studio._norm_view("side_left") -> "side"
        self.assertEqual(animal_head_human_studio._norm_view("side_left"), "side")
        self.assertEqual(myth_devi._norm_view("side_left"), "side")
        self.assertEqual(myth_shakti._norm_view("3/4_left"), "three_quarter")

    def test_06_secondary_physics_verlet_grounded_ik_and_no_hairpins(self) -> None:
        """8 secondary channels forwarded; dt=0.80s finite < 500 deg/s; Verlet <=1.25x; foot hover < 2px; no hairpins."""
        # 6a. Solve secondary motion at dt=0.80s (stress test for symplectic Euler stability)
        track_in = [spe.evaluate_pose_track("sword_diagonal_slash", i / 10.0) for i in range(11)]
        solved = smp.solve_secondary_motion_track(track_in, dt=0.80, wind_amp=1.2)
        sec_keys = (
            "cloth_sway", "hair_sway", "pallu_sway", "jewel_sway",
            "neck_sway", "cloth_sway_vel", "pallu_sway_vel", "hair_sway_vel",
        )
        for st in solved:
            for k in sec_keys:
                self.assertIn(k, st)
                self.assertTrue(math.isfinite(float(st[k])), f"Non-finite {k}={st[k]} at dt=0.80s")
            for vk in ("cloth_sway_vel", "pallu_sway_vel", "hair_sway_vel"):
                self.assertLess(abs(float(st[vk])), 500.0, f"{vk}={st[vk]} blew up at dt=0.80s")

        # 6b. pose_state_to_figure_kwargs forwards all 8 secondary physics channels
        kw_fwd = spe.pose_state_to_figure_kwargs(solved[5], facing=1)
        for k in sec_keys:
            self.assertIn(k, kw_fwd, f"pose_state_to_figure_kwargs missing {k}")
            self.assertAlmostEqual(float(kw_fwd[k]), float(solved[5][k]), places=4)

        # 6c. VerletChainState 300px dash jump stays within 1.25x segment length
        spec = smp.SecondaryChainSpec(n_nodes=6, seg_len_px=20.0)
        wind = smp.WindField()
        chain = smp.VerletChainState(spec, (100.0, 200.0))
        pts = chain.step(1.0 / 24.0, (400.0, 200.0), wind, 0.1)
        for i in range(len(pts) - 1):
            seg_d = math.hypot(float(pts[i + 1, 0] - pts[i, 0]), float(pts[i + 1, 1] - pts[i, 1]))
            self.assertLessEqual(seg_d, spec.seg_len_px * 1.25 + 1e-3, f"Verlet seg {i} stretched to {seg_d:.2f}px")

        # 6d. Grounded stance foot hover < 2.0 px on non-airborne stance tracks
        fig_ik = ch.Figure("v133_ik", view="side")
        fig_ik._is_airborne = False
        for dist_frac in (0.95, 0.97, 0.99, 1.01):
            tl, sl = 294.0, 256.0
            Sj = (540.0, 1850.0 - (tl + sl) * dist_frac)
            _, A = fig_ik._solve_grounded_leg_ik(Sj, (540.0, 1850.0), tl, sl, bend_sign=1.0)
            hover = abs(A[1] - 1850.0)
            self.assertLess(hover, 2.0, f"Grounded foot hover={hover:.2f}px at dist_frac={dist_frac}")

        # 6e. Zero elbow hairpin keyframes (< 25 deg) across all POSE_TRACKS
        for cid, kfs in spe.POSE_TRACKS.items():
            for idx, kf in enumerate(kfs):
                for side_name, arm in (("L", kf.arm_L), ("R", kf.arm_R)):
                    u, f_ang = float(arm[0]), float(arm[1])
                    diff = abs((u - f_ang + 180.0) % 360.0 - 180.0)
                    interior = 180.0 - diff
                    self.assertGreaterEqual(
                        interior, 25.0,
                        f"Elbow hairpin in {cid}[{idx}] {side_name}: u={u}, f={f_ang}, interior={interior:.1f} deg",
                    )

        # 6f. WRAP_SKIP & GRIP parity
        self.assertNotIn("chakra", ch.Figure.WRAP_SKIP)
        self.assertIn("conch", ch.Figure.WRAP_SKIP)
        self.assertIn("shankha", ch.Figure.WRAP_SKIP)
        self.assertIn("lotus", ch.Figure.WRAP_SKIP)
        self.assertIn("padma", ch.Figure.WRAP_SKIP)
        for asym in ("khadga", "bansuri", "bana", "padma"):
            self.assertTrue(ch._get_grip(asym).get("mirror"), f"GRIP[{asym!r}] must set mirror=True")

    def test_07_ravana_visemes_meditative_eyes_and_facial_hand_fixes(self) -> None:
        """Ravana A,I,U,E,O visemes distinct; emotion='meditative' suppresses glowing eyes; facial/hand rig checks."""
        # 7a. Ravana A, I, U, E, O visemes produce distinct mouth params
        seen = {}
        for v in ("A", "I", "U", "E", "O"):
            f = myth_asura.ravana(uid=f"rav_v_{v}", viseme=v)
            sig = (f.mouth, round(float(f.mouth_open), 3), round(float(f.mouth_width), 3))
            seen[v] = sig
        self.assertEqual(len(set(seen.values())), 5, f"Ravana A/I/U/E/O visemes not all distinct: {seen}")

        # Caller mouth_open is preserved
        f_mo = myth_asura.ravana(uid="rav_mo", viseme="A", mouth_open=0.33)
        self.assertAlmostEqual(float(f_mo.mouth_open), 0.33, places=3)

        # 7b. emotion="meditative" suppresses _asura_glowing_eyes()
        f_ang = myth_asura.ravana(uid="rav_ang", em="angry")
        f_med = myth_asura.ravana(uid="rav_med", em="meditative")
        self.assertIn("#e47422", f_ang.svg(), "Angry Ravana should have glowing amber eyes")
        self.assertNotIn("#e47422", f_med.svg(), "Meditative Ravana must suppress glowing amber eyes")

        # 7c. canon_pose_hook: U -> oo, I != E
        vu = cph.resolve_viseme("U")
        voo = cph.resolve_viseme("oo")
        vi = cph.resolve_viseme("I")
        ve = cph.resolve_viseme("E")
        self.assertEqual(vu, voo)
        self.assertNotEqual(vi, ve)

        # 7d. side_face_anatomy single-letter visemes
        for v in ("A", "I", "U", "E", "O", "fv"):
            _, mo = sfa._viseme_to_mouth_open(v, 0.0)
            self.assertGreater(mo, 0.1, f"side_face_anatomy single-letter viseme {v!r} gave mouth_open={mo}")

        # 7e. facial_acting_director emotion tables
        for em in ("joy", "awe", "meditative"):
            self.assertIn(em, fad._RESTING_EMOTION_LID)
        self.assertIn("meditative", fad._EMOTION_BROW_LID_PRESETS)

        # 7f. anime_hands_rig skewY sign & *_left view normalization
        self.assertEqual(ahr._norm_view("side_left"), "side")
        self.assertEqual(ahr._norm_view("3/4_left"), "three_quarter")
        svg_r = ahr.build_articulated_hand_svg("bow_grip", side=1, view="side")
        svg_l = ahr.build_articulated_hand_svg("bow_grip", side=-1, view="side_left")
        self.assertIn("skewY(-5.00)", svg_r)
        self.assertIn("skewY(-5.00)", svg_l)


if __name__ == "__main__":
    unittest.main()
