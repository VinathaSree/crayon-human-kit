"""Kit v144.0.0 Wave 1A Regression & Kinematics Guardrails:
1. Zero 180+ deg forearm helicopter wraps across all 30 unique pose tracks at 24 fps (max delta < 120 deg).
2. Stance foot-lock constant linear velocity (< 5u world-space skate) on cyclic locomotion tracks
   plus `get_root_motion_dx(clip_id, u0, u1)`, and zero >15u grounded foot ice-skating on standing combat tracks.
3. Shortest-arc angular interpolation in `blend_poses()` on `arm_L`/`arm_R` and backward-compatible
   `blend_from_pose` / `blend_from_u` support in `evaluate_blended_track()`.
4. Front-view `facing=-1` arm-swap parity fix in `puppet_quick_api` (passes `view=v_norm` to
   `pose_state_to_figure_kwargs`).
"""

import unittest
from unittest.mock import patch

import lifelike_motion_pack as lmp
import puppet_quick_api as pqa
import skeletal_pose_engine as spe


def _unique_canonical_tracks():
    spe._sync_lifelike_pack()
    seen = set()
    tracks = []
    for k in sorted(spe.POSE_TRACKS.keys()):
        canon = spe.resolve_pose_track_id(k)
        if canon not in seen:
            seen.add(canon)
            tracks.append(canon)
    return tracks


class TestV144Wave1Kinematics(unittest.TestCase):
    def test_1_zero_forearm_helicopter_snap_all_30_tracks_24fps(self):
        tracks = _unique_canonical_tracks()
        self.assertGreaterEqual(len(tracks), 30, f"Expected >= 30 unique tracks, got {len(tracks)}")

        for tid in tracks:
            is_cyc = tid in spe.CYCLIC_TRACKS
            n_frames = 24
            us = [i / float(n_frames) for i in range(n_frames)] if is_cyc else [i / float(n_frames - 1) for i in range(n_frames)]
            states = [spe.evaluate_pose_track(tid, u) for u in us]
            for i in range(len(states) - 1):
                for side in ("arm_L", "arm_R"):
                    u0, f0, _ = states[i][side]
                    u1, f1, _ = states[i + 1][side]
                    delta = abs(f1 - f0)
                    self.assertLess(
                        delta,
                        120.0,
                        f"Forearm snap on {tid}.{side} f{i}->{i+1}: {f0:.1f}->{f1:.1f} (delta={delta:.1f} deg)",
                    )
                    # Relative elbow flexion must stay within anatomical bounds [-155, +155]
                    self.assertLessEqual(
                        abs(f0 - u0),
                        155.01,
                        f"Relative elbow out of bounds on {tid}.{side} f{i}: rel={f0 - u0:.1f}",
                    )
            if is_cyc:
                for side in ("arm_L", "arm_R"):
                    f_last = states[-1][side][1]
                    f_first = states[0][side][1]
                    delta = abs(f_first - f_last)
                    self.assertLess(
                        delta,
                        120.0,
                        f"Cyclic wrap forearm snap on {tid}.{side}: {f_last:.1f}->{f_first:.1f} (delta={delta:.1f} deg)",
                    )

    def test_2a_cyclic_locomotion_stance_foot_lock_and_root_motion_dx(self):
        expected_positive = ("calm_walk_cycle", "heroic_march_stride", "frantic_run_cycle")
        for tid in expected_positive:
            v_cycle = spe.get_root_motion_dx(tid, 0.0, 1.0)
            self.assertGreater(v_cycle, 100.0, f"{tid} should have positive forward root motion per cycle")
            # Linearity & additivity of get_root_motion_dx
            half_dx = spe.get_root_motion_dx(tid, 0.0, 0.5)
            self.assertAlmostEqual(half_dx * 2.0, v_cycle, places=5)
            self.assertAlmostEqual(
                spe.get_root_motion_dx(tid, 0.25, 0.75),
                half_dx,
                places=5,
            )

            # Sample 100 steps across one cycle and verify world-space skate < 5u on grounded segments
            n = 100
            us = [i / float(n) for i in range(n + 1)]
            sts = [spe.evaluate_pose_track(tid, u) for u in us]
            checked_segments = 0
            for side in ("leg_L_foot", "leg_R_foot"):
                seg = []
                segs = []
                for u, st in zip(us, sts):
                    if abs(st[side][1]) < 1e-3:
                        world_x = st[side][0] + spe.get_root_motion_dx(tid, 0.0, u)
                        seg.append((u, world_x))
                    else:
                        if len(seg) >= 3:
                            segs.append(seg)
                        seg = []
                if len(seg) >= 3:
                    segs.append(seg)
                for s in segs:
                    checked_segments += 1
                    xs = [wx for _, wx in s]
                    skate = max(xs) - min(xs)
                    self.assertLess(
                        skate,
                        5.0,
                        f"{tid}.{side} grounded stance world-space skate={skate:.2f}u (must be < 5u)",
                    )
            self.assertGreaterEqual(checked_segments, 2, f"{tid} should have grounded stance segments for both feet")

        # Stationary tracks must return 0.0 root motion
        self.assertEqual(spe.get_root_motion_dx("living_breathing_idle", 0.0, 1.0), 0.0)
        self.assertEqual(spe.get_root_motion_dx("bow_draw_aim_release", 0.0, 1.0), 0.0)

    def test_2b_standing_combat_tracks_no_grounded_ice_skate(self):
        combat_tracks = lmp.MOTION_CATEGORIES["combat_and_weapons"]
        for tid in combat_tracks:
            keys = spe.POSE_TRACKS[spe.resolve_pose_track_id(tid)]
            for side_name, attr in (("L", "leg_L_foot"), ("R", "leg_R_foot")):
                grounded_xs = []
                for k in keys:
                    x, y = getattr(k, attr)
                    if abs(y) < 1e-3:
                        grounded_xs.append(float(x))
                    else:
                        if len(grounded_xs) >= 2:
                            span = max(grounded_xs) - min(grounded_xs)
                            self.assertLessEqual(
                                span,
                                15.0,
                                f"{tid}.{side_name} grounded foot slides {span:.1f}u while y==0",
                            )
                        grounded_xs = []
                if len(grounded_xs) >= 2:
                    span = max(grounded_xs) - min(grounded_xs)
                    self.assertLessEqual(
                        span,
                        15.0,
                        f"{tid}.{side_name} grounded foot slides {span:.1f}u while y==0",
                    )

        # Verify combat tracks with horizontal steps use clean step-lift arcs (y <= -25u)
        for stepped_tid in ("shield_block_brace", "gada_overhead_smash", "sword_diagonal_slash", "trishul_lunge_thrust"):
            keys = spe.POSE_TRACKS[spe.resolve_pose_track_id(stepped_tid)]
            min_y = min(min(k.leg_L_foot[1], k.leg_R_foot[1]) for k in keys)
            self.assertLessEqual(min_y, -25.0, f"{stepped_tid} should have a clean step-lift arc (min_y={min_y})")

    def test_3_shortest_arc_pose_blending_and_evaluate_blended_track(self):
        pose_a = {
            "arm_L": (170.0, 175.0, 160.0),
            "arm_R": (-170.0, -175.0, -160.0),
            "leg_L_foot": (-40.0, 0.0),
            "leg_R_foot": (40.0, 0.0),
        }
        pose_b = {
            "arm_L": (-170.0, -175.0, -160.0),
            "arm_R": (170.0, 175.0, 160.0),
            "leg_L_foot": (-60.0, 0.0),
            "leg_R_foot": (60.0, 0.0),
        }
        mid = spe.blend_poses(pose_a, pose_b, 0.5)
        # Shortest arc from +170 to -170 is +20 deg -> midpoint is +180 (NOT 0!)
        self.assertAlmostEqual(mid["arm_L"][0], 180.0, places=4)
        self.assertAlmostEqual(mid["arm_L"][1], 180.0, places=4)
        self.assertAlmostEqual(mid["arm_L"][2], 180.0, places=4)
        # Shortest arc from -170 to +170 is -20 deg -> midpoint is -180 (NOT 0!)
        self.assertAlmostEqual(mid["arm_R"][0], -180.0, places=4)
        self.assertAlmostEqual(mid["arm_R"][1], -180.0, places=4)
        self.assertAlmostEqual(mid["arm_R"][2], -180.0, places=4)

        # evaluate_blended_track backward compatibility with blend_from_clip
        st_legacy = spe.evaluate_blended_track(
            "sword_diagonal_slash", 0.0, blend_from_clip="calm_walk_cycle", blend_window=0.22
        )
        st_walk_end = spe.evaluate_pose_track("calm_walk_cycle", 1.0)
        self.assertAlmostEqual(st_legacy["arm_L"][0], st_walk_end["arm_L"][0], places=4)

        # evaluate_blended_track with custom blend_from_u
        st_mid_u = spe.evaluate_blended_track(
            "sword_diagonal_slash", 0.0, blend_from_clip="calm_walk_cycle", blend_from_u=0.5, blend_window=0.22
        )
        st_walk_mid = spe.evaluate_pose_track("calm_walk_cycle", 0.5)
        self.assertAlmostEqual(st_mid_u["arm_L"][0], st_walk_mid["arm_L"][0], places=4)

        # evaluate_blended_track with explicit blend_from_pose
        custom_prev = spe.evaluate_pose_track("bow_draw_aim_release", 0.6)
        st_from_pose = spe.evaluate_blended_track(
            "sword_diagonal_slash", 0.0, blend_from_pose=custom_prev, blend_window=0.22
        )
        self.assertAlmostEqual(st_from_pose["arm_R"][0], custom_prev["arm_R"][0], places=4)
        self.assertAlmostEqual(st_from_pose["arm_R"][1], custom_prev["arm_R"][1], places=4)

        # Past blend_window returns target pose directly
        st_after = spe.evaluate_blended_track(
            "sword_diagonal_slash", 0.5, blend_from_pose=custom_prev, blend_window=0.22
        )
        st_target = spe.evaluate_pose_track("sword_diagonal_slash", 0.5)
        self.assertAlmostEqual(st_after["arm_R"][0], st_target["arm_R"][0], places=4)

    def test_4_front_view_facing_minus_one_no_arm_swap(self):
        # Direct engine check: front view facing=-1 must NOT swap arm_L and arm_R
        st = spe.evaluate_pose_track("sword_diagonal_slash", 0.35)
        kw_pos = spe.pose_state_to_figure_kwargs(st, facing=1, view="front")
        kw_neg = spe.pose_state_to_figure_kwargs(st, facing=-1, view="front")
        self.assertAlmostEqual(kw_pos["arm_overrides"]["L"]["upper"], kw_neg["arm_overrides"]["L"]["upper"], places=4)
        self.assertAlmostEqual(kw_pos["arm_overrides"]["L"]["fore"], kw_neg["arm_overrides"]["L"]["fore"], places=4)
        self.assertAlmostEqual(kw_pos["arm_overrides"]["R"]["upper"], kw_neg["arm_overrides"]["R"]["upper"], places=4)
        self.assertAlmostEqual(kw_pos["arm_overrides"]["R"]["fore"], kw_neg["arm_overrides"]["R"]["fore"], places=4)

        # puppet_quick_api integration check: verify view="front" is forwarded on both clip= and pose_state=
        captured_views = []
        orig_fn = spe.pose_state_to_figure_kwargs

        def _spy(*args, **kwargs):
            captured_views.append(kwargs.get("view"))
            return orig_fn(*args, **kwargs)

        with patch.object(spe, "pose_state_to_figure_kwargs", side_effect=_spy):
            svg_clip = pqa.quick_character(
                "rama",
                view="front",
                facing=-1,
                clip="sword_diagonal_slash",
                clip_u=0.35,
                width=220,
                height=220,
            )
            self.assertIn("<svg", svg_clip)

            svg_state = pqa.quick_character(
                "rama",
                view="front",
                facing=-1,
                pose_state=st,
                width=220,
                height=220,
            )
            self.assertIn("<svg", svg_state)

        self.assertEqual(captured_views, ["front", "front"], f"Expected view='front' forwarded, got {captured_views}")


if __name__ == "__main__":
    unittest.main()
