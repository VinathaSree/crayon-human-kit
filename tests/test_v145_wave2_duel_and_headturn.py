#!/usr/bin/env python3
"""
Kit v145.0.0 Builder 2 — Wave 2B Unit & Integration Tests:
  1. Socket-driven 2.5D head-turn bbox (`crown` -> `throat`) vs legacy alpha slicing.
  2. `actor2` 2.5D head-turn (`head2_yaw_start_deg`/`end_deg`/`pitch_deg`) and `actor2_fx_stack` parity.
  3. 16:9 melee duel auto-spacing (`0.37`/`0.63` vs `0.28`/`0.72`), synchronized `actor2`
     damped knockback recoil (`0` before `impact_t_s`, non-zero after), and `clash_sparks` distance guard.
  4. True 2-actor eyeline gaze lock (`gy != 0` when actors differ in height / scale / mount elevation).
"""
from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import episode_studio as es
import mesh_deform_rig_25d as mdr25
import parallel_vector_renderer as pvr
import sakuga_combat_vfx as scv
import skeletal_pose_engine as spe


class TestV145Wave2DuelAndHeadTurn(unittest.TestCase):
    # ------------------------------------------------------------------
    # 1. Socket-Driven 2.5D Head BBox (`crown` -> `throat`)
    # ------------------------------------------------------------------
    def test_01_socket_head_bbox_covers_crown_to_throat(self) -> None:
        eff_size = 580
        pose = spe.evaluate_pose_track("living_breathing_idle", 0.25)
        spec = {
            "actor": "rama",
            "view": "3/4",
            "facing": 1,
            "emotion": "determined",
            "clip": "living_breathing_idle",
            "clip_u": 0.25,
            "hold": None,
            "pose_state": pose,
            "width": eff_size,
            "height": eff_size,
            "uid": "v145_head_bbox_rama",
        }
        cels, socks = pvr.render_character_sequence_with_sockets([spec], workers=1, use_cache=False)
        cel = cels[0]
        sk = socks[0]
        h, w = cel.shape[:2]

        crown = es._extract_socket_xy(sk, "crown")
        throat = es._extract_socket_xy(sk, "throat")
        self.assertIsNotNone(crown, "Expected 'crown' socket on rendered character")
        self.assertIsNotNone(throat, "Expected 'throat' socket on rendered character")

        bbox_sock = es._derive_head_bbox_from_sockets(sk, w, h)
        bbox_alpha = es._derive_head_bbox_from_alpha(cel)
        self.assertIsNotNone(bbox_sock)
        self.assertIsNotNone(bbox_alpha)

        sx0, sy0, sx1, sy1 = bbox_sock
        ax0, ay0, ax1, ay1 = bbox_alpha
        head_h = throat[1] - crown[1]

        # Must cover full crown-to-throat span with margin (never chop above throat!)
        self.assertLessEqual(sy0, crown[1])
        self.assertGreaterEqual(sy1, throat[1])
        self.assertGreaterEqual(sy1 - throat[1], 0.0)
        self.assertEqual(sy0, max(0, int(round(crown[1] - 0.18 * head_h))))
        self.assertEqual(sy1, min(h, int(round(throat[1] + 0.10 * head_h))))

        # Missing/empty sockets cleanly return None so caller falls back to alpha bbox
        self.assertIsNone(es._derive_head_bbox_from_sockets(None, w, h))
        self.assertIsNone(es._derive_head_bbox_from_sockets({}, w, h))
        self.assertIsNone(es._derive_head_bbox_from_sockets({"crown": crown}, w, h))
        self.assertIsNone(es._derive_head_bbox_from_sockets({"throat": throat}, w, h))
        # Degenerate inverted sockets return None
        self.assertIsNone(es._derive_head_bbox_from_sockets({"crown": (290, 200), "throat": (290, 180)}, w, h))

    # ------------------------------------------------------------------
    # 2. Actor 2 Head-Turn & `actor2_fx_stack` Parity
    # ------------------------------------------------------------------
    def test_02_actor2_head_turn_and_fx_stack_parity(self) -> None:
        sh = es.ShotBeat(
            shot_id="v145_a2_parity",
            duration_s=0.35,
            actor="rama",
            clip="living_breathing_idle",
            actor2="ravana",
            clip2="living_breathing_idle",
            head2_yaw_start_deg=-12.0,
            head2_yaw_end_deg=18.0,
            head2_pitch_deg=3.0,
            actor2_fx_stack=["gold_aura"],
        )

        captured_specs_calls: list[list[dict]] = []
        captured_head_turn_calls: list[dict] = []
        orig_render = pvr.render_character_sequence_with_sockets
        orig_head_turn = mdr25.apply_head_turn_25d

        def spy_render(specs, **kwargs):
            captured_specs_calls.append(list(specs))
            return orig_render(specs, **kwargs)

        def spy_head_turn(cel, head_bbox, yaw_deg=0.0, pitch_deg=0.0, **kwargs):
            out = orig_head_turn(cel, head_bbox, yaw_deg=yaw_deg, pitch_deg=pitch_deg, **kwargs)
            diff_px = float(np.abs(out.astype(np.int16) - cel.astype(np.int16)).mean())
            captured_head_turn_calls.append({
                "head_bbox": head_bbox,
                "yaw_deg": float(yaw_deg),
                "pitch_deg": float(pitch_deg),
                "diff_px": diff_px,
            })
            return out

        with tempfile.TemporaryDirectory() as td:
            studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=1)
            with (
                mock.patch.object(pvr, "render_character_sequence_with_sockets", side_effect=spy_render),
                mock.patch.object(mdr25, "apply_head_turn_25d", side_effect=spy_head_turn),
            ):
                studio.render_episode(
                    [sh],
                    out_mp4=Path(td) / "a2_parity.mp4",
                    out_strip=Path(td) / "a2_parity.png",
                    strict_qa=False,
                    enable_audio_mastering=False,
                    use_frame_cache=False,
                    auto_sfx=False,
                )

        # Call 0 = specs1 (actor1), Call 1 = specs2 (actor2)
        self.assertGreaterEqual(len(captured_specs_calls), 2)
        specs1, specs2 = captured_specs_calls[0], captured_specs_calls[1]
        self.assertGreater(len(specs2), 0)
        for sp1 in specs1:
            self.assertNotIn("actor_fx_stack", sp1)
        for sp2 in specs2:
            self.assertEqual(sp2.get("actor_fx_stack"), ("gold_aura",))

        # Actor 2 head-turn must have been invoked for every cel of cels2 and visibly warped pixels
        self.assertEqual(len(captured_head_turn_calls), len(specs2))
        yaws = [c["yaw_deg"] for c in captured_head_turn_calls]
        self.assertAlmostEqual(yaws[0], -12.0, places=3)
        self.assertAlmostEqual(yaws[-1], 18.0, places=3)
        self.assertTrue(all(abs(c["pitch_deg"] - 3.0) < 1e-6 for c in captured_head_turn_calls))
        self.assertTrue(any(c["diff_px"] > 0.05 for c in captured_head_turn_calls))

    # ------------------------------------------------------------------
    # 3. 16:9 Melee Duel Auto-Spacing, Actor 2 Recoil & Clash Sparks Guard
    # ------------------------------------------------------------------
    def test_03_melee_duel_auto_spacing_recoil_and_clash_sparks_guard(self) -> None:
        tl = scv.CombatBeatTimeline(
            anticipation_s=(0.0, 0.18),
            strike_s=(0.18, 0.30),
            impact_t_s=0.30,
            hit_stop_frames=2,
            follow_through_s=0.30,
            impact_xy=(0.50, 0.45),
        )

        # Direct unit check of damped recoil curve: 0 before impact_t_s, 22..36 px peak at 1280w after impact_t_s
        for t_pre in (0.0, 0.10, 0.25, 0.299):
            self.assertEqual(es._compute_actor2_combat_recoil_dx(t_pre, tl, 1, 1280), 0.0)
        post_vals = [
            es._compute_actor2_combat_recoil_dx(0.30 + dt, tl, 1, 1280)
            for dt in np.linspace(0.0, 0.45, 91)
        ]
        peak_recoil_1280 = max(post_vals)
        self.assertGreaterEqual(peak_recoil_1280, 22.0)
        self.assertLessEqual(peak_recoil_1280, 36.0)
        # Damps down cleanly toward 0
        self.assertLess(post_vals[-1], peak_recoil_1280 * 0.25)
        # Facing=-1 flips knockback direction cleanly
        self.assertAlmostEqual(
            es._compute_actor2_combat_recoil_dx(0.35, tl, -1, 1280),
            -es._compute_actor2_combat_recoil_dx(0.35, tl, 1, 1280),
            places=5,
        )

        # Integration comparison at 1280x720: auto-spaced melee duel (0.37/0.63) vs legacy (0.28/0.72)
        def _capture_duel_spatial_ctx(
            *,
            a1_norm: float | None,
            a2_norm: float | None,
            combat_tl: scv.CombatBeatTimeline | None,
            vfx_fx: list[str] | None = None,
        ):
            sh = es.ShotBeat(
                shot_id="v145_duel",
                duration_s=0.60,
                actor="rama",
                clip="sword_diagonal_slash",
                hold="sword",
                actor2="ravana",
                clip2="shield_block_brace",
                hold2="sword",
                actor_center_x_norm=a1_norm,
                actor2_center_x_norm=a2_norm,
                combat_tl=combat_tl,
                vfx_fx=vfx_fx or ["shiva_third_eye_fire", "clash_sparks"],
            )
            ctxs: list = []
            clash_pts: list[tuple[float, float]] = []
            orig_comp = es._vfx_bridge.composite_vfx_overlay_rgb
            orig_clash = scv.render_clash_sparks_pil

            def spy_comp(canvas_rgb, token, phase=0.5, **kwargs):
                if token == "shiva_third_eye_fire" and kwargs.get("spatial_ctx") is not None:
                    ctxs.append(kwargs["spatial_ctx"])
                return orig_comp(canvas_rgb, token, phase=phase, **kwargs)

            def spy_clash(size_wh, center_xy, phase, **kwargs):
                clash_pts.append((float(center_xy[0]), float(center_xy[1])))
                return orig_clash(size_wh, center_xy, phase, **kwargs)

            with tempfile.TemporaryDirectory() as td:
                studio = es.EpisodeStudio(width=1280, height=720, fps=24, workers=1)
                with (
                    mock.patch.object(es._vfx_bridge, "composite_vfx_overlay_rgb", side_effect=spy_comp),
                    mock.patch.object(scv, "render_clash_sparks_pil", side_effect=spy_clash),
                ):
                    studio.render_episode(
                        [sh],
                        out_mp4=Path(td) / "duel.mp4",
                        out_strip=Path(td) / "duel.png",
                        strict_qa=False,
                        enable_audio_mastering=False,
                        use_frame_cache=False,
                        auto_sfx=False,
                    )
            return ctxs, clash_pts

        ctxs_auto, _ = _capture_duel_spatial_ctx(a1_norm=None, a2_norm=None, combat_tl=tl)
        ctxs_legacy, clash_legacy = _capture_duel_spatial_ctx(a1_norm=0.28, a2_norm=0.72, combat_tl=None)

        self.assertGreaterEqual(len(ctxs_auto), 10)
        self.assertGreaterEqual(len(ctxs_legacy), 10)

        # Measure pre-impact frame 0 weapon_tip1 -> actor2_torso horizontal gap (px at 1280w)
        gap_auto_px = abs(ctxs_auto[0].actor2_torso_xy[0] - ctxs_auto[0].actor1_tip_xy[0]) * 1280.0
        gap_legacy_px = abs(ctxs_legacy[0].actor2_torso_xy[0] - ctxs_legacy[0].actor1_tip_xy[0]) * 1280.0
        gap_reduction_px = gap_legacy_px - gap_auto_px
        self.assertGreater(
            gap_reduction_px,
            180.0,
            f"Expected >180px gap reduction from melee auto-spacing; got auto={gap_auto_px:.1f}px vs legacy={gap_legacy_px:.1f}px",
        )

        # Verify combat_tl moves actor2_torso_xy right after impact_t_s=0.30s (frame 7..8 at 24fps)
        # Pre-impact frames (0..5) vs post-impact peak frames (7..10)
        a2_x_pre = [c.actor2_torso_xy[0] * 1280.0 for c in ctxs_auto[:6]]
        a2_x_post = [c.actor2_torso_xy[0] * 1280.0 for c in ctxs_auto[7:12]]
        # Compare against same shot without combat_tl to isolate pure recoil delta
        ctxs_no_tl, _ = _capture_duel_spatial_ctx(a1_norm=None, a2_norm=None, combat_tl=None)
        a2_x_pre_notl = [c.actor2_torso_xy[0] * 1280.0 for c in ctxs_no_tl[:6]]
        a2_x_post_notl = [c.actor2_torso_xy[0] * 1280.0 for c in ctxs_no_tl[7:12]]

        max_pre_diff = max(abs(a - b) for a, b in zip(a2_x_pre, a2_x_pre_notl))
        max_post_shift = max(a - b for a, b in zip(a2_x_post, a2_x_post_notl))
        self.assertLess(max_pre_diff, 1.5, f"Expected ~0 recoil before impact_t_s, got {max_pre_diff:.2f}px")
        self.assertGreater(max_post_shift, 14.0, f"Expected >14px knockback recoil after impact_t_s, got {max_post_shift:.2f}px")

        # Clash sparks guard: in wide 0.18/0.82 separation, dist > 220px -> sparks must anchor to active_tip1_s!
        ctxs_far, clash_far = _capture_duel_spatial_ctx(a1_norm=0.18, a2_norm=0.82, combat_tl=None)
        self.assertGreater(len(clash_far), 0)
        tip1_x_far = ctxs_far[0].actor1_tip_xy[0] * 1280.0
        tip1_y_far = ctxs_far[0].actor1_tip_xy[1] * 720.0
        self.assertLess(
            math.hypot(clash_far[0][0] - tip1_x_far, clash_far[0][1] - tip1_y_far),
            3.0,
            f"Far-apart clash_sparks should anchor to active_tip1_s ({tip1_x_far:.1f},{tip1_y_far:.1f}), got {clash_far[0]}",
        )

    # ------------------------------------------------------------------
    # 4. True 2-Actor Eyeline Gaze Lock
    # ------------------------------------------------------------------
    def test_04_two_actor_eyeline_gaze_vertical_shift_and_clamps(self) -> None:
        # Equal-height grounded actors -> gy == 0, gx opposite signs
        g1_eq, g2_eq = es._compute_two_actor_gaze_bias(
            (180, 70), 580, (520, 70), 580,
            ground_anchor1=True, ground_anchor2=True, eff_ground_y=588.0, def_top_y=70.0,
        )
        self.assertAlmostEqual(g1_eq[1], 0.0, places=5)
        self.assertAlmostEqual(g2_eq[1], 0.0, places=5)
        self.assertGreater(g1_eq[0], 0.0)
        self.assertLess(g2_eq[0], 0.0)

        # Adult vs Child grounded (actor2_scale=0.60 -> eff_size2=348) -> Actor 1 looks DOWN (+gy), Actor 2 looks UP (-gy)
        g1_child, g2_child = es._compute_two_actor_gaze_bias(
            (180, 70), 580, (620, 70), 348,
            ground_anchor1=True, ground_anchor2=True, eff_ground_y=588.0, def_top_y=70.0,
        )
        self.assertGreater(g1_child[1], 1.0)
        self.assertLess(g2_child[1], -1.0)
        self.assertAlmostEqual(g1_child[1], -g2_child[1], places=5)

        # Mounted hero on Garuda vs grounded opponent -> mounted hero looks DOWN (+gy), opponent looks UP (-gy)
        g1_mount, g2_mount = es._compute_two_actor_gaze_bias(
            (180, 70), 300, (620, 70), 580,
            ground_anchor1=False, ground_anchor2=True, eff_ground_y=588.0, def_top_y=70.0,
            rider_on_mount=True, creature_kind="garuda", creature_xy=(120, 30), eff_cw=640, eff_ch=480,
        )
        self.assertGreater(g1_mount[1], 1.0)
        self.assertLess(g2_mount[1], -1.0)

        # Extreme offsets clamp strictly to [-7.0, +7.0] X and [-4.5, +4.5] Y
        g1_ext, g2_ext = es._compute_two_actor_gaze_bias(
            (0, 0), 580, (2000, 1500), 580,
            ground_anchor1=False, ground_anchor2=False,
        )
        self.assertEqual(g1_ext[0], 7.0)
        self.assertEqual(g1_ext[1], 4.5)
        self.assertEqual(g2_ext[0], -7.0)
        self.assertEqual(g2_ext[1], -4.5)

        # Integration check via EpisodeStudio.render_episode: adult vs child specs receive non-zero opposite vertical gaze
        sh = es.ShotBeat(
            shot_id="v145_gaze_heights",
            duration_s=0.25,
            actor="rama",
            clip="living_breathing_idle",
            actor2="hanuman",
            clip2="living_breathing_idle",
            actor_scale=1.0,
            actor2_scale=0.60,
        )
        captured_specs: list[list[dict]] = []
        orig_render = pvr.render_character_sequence_with_sockets

        def spy_render(specs, **kwargs):
            captured_specs.append(list(specs))
            return orig_render(specs, **kwargs)

        with tempfile.TemporaryDirectory() as td:
            studio = es.EpisodeStudio(width=640, height=360, fps=12, workers=1)
            with mock.patch.object(pvr, "render_character_sequence_with_sockets", side_effect=spy_render):
                studio.render_episode(
                    [sh],
                    out_mp4=Path(td) / "gaze.mp4",
                    out_strip=Path(td) / "gaze.png",
                    strict_qa=False,
                    enable_audio_mastering=False,
                    use_frame_cache=False,
                    auto_sfx=False,
                )

        self.assertGreaterEqual(len(captured_specs), 2)
        mean_gy1 = float(np.mean([sp["gaze"][1] for sp in captured_specs[0]]))
        mean_gy2 = float(np.mean([sp["gaze"][1] for sp in captured_specs[1]]))
        self.assertGreater(mean_gy1, 0.5, f"Expected adult actor1 to look down (gy>0.5), got {mean_gy1:.3f}")
        self.assertLess(mean_gy2, -0.5, f"Expected shorter actor2 to look up (gy<-0.5), got {mean_gy2:.3f}")
        self.assertGreater(
            mean_gy1 - mean_gy2,
            2.5,
            f"Expected >2.5 opposing vertical eyeline delta, got gy1={mean_gy1:.3f}, gy2={mean_gy2:.3f}",
        )


if __name__ == "__main__":
    unittest.main()
