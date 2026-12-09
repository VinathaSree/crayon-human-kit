#!/usr/bin/env python3
"""
Kit v146.0.0 Builder 3 — Wave 3C `episode_studio.py` Integration Tests:
  1. Multi-beat `ShotBeat.beats` timeline, 0.20s pose cross-fade & `emotion_arc` forwarding.
  2. Speech-driven dialogue body & mudra acting (`hip_dy`, `tilt`, `arm_R[1]`, `hand_R`).
  3. Mounted rider pitch counter-lean, knee-suspension bounce & `mount_vel_xy` inertia coupling.
  4. Cross-shot secondary physics state carry-over (`init_state`, `return_state=True`, `state_reset_reason`).
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List, Tuple
from unittest import mock

import creature_vehicle_rig as cvr
import episode_studio as es
import facial_acting_director as fad
import parallel_vector_renderer as pvr
import secondary_motion_physics as smp
import skeletal_pose_engine as spe


class TestV146Wave3StudioContinuity(unittest.TestCase):
    def _make_studio(self) -> es.EpisodeStudio:
        return es.EpisodeStudio(width=640, height=360, fps=24, workers=1)

    # ------------------------------------------------------------------
    # 1. Multi-Beat ShotBeat.beats Timeline & Pose Cross-Fade
    # ------------------------------------------------------------------
    def test_01_multi_beat_timeline_crossfade_and_emotion_arc(self) -> None:
        studio = self._make_studio()
        beats = [
            {"t_start": 0.0, "t_end": 0.8, "clip": "calm_dialogue_listen", "emotion": "serene"},
            {"t_start": 0.8, "t_end": 1.6, "clip": "gentle_explaining_mudra", "emotion": "compassionate"},
            {"t_start": 1.6, "t_end": 2.4, "clip": "padmasana_meditate_loop", "emotion": "blissful"},
        ]
        shot = es.ShotBeat(
            shot_id="v146_w3c_multibeat",
            duration_s=2.4,
            actor="krishna",
            clip="calm_dialogue_listen",
            emotion="serene",
            beats=beats,
            cadence="on_1s",
        )

        captured_specs: List[Dict[str, Any]] = []
        captured_arcs: List[Any] = []
        orig_render = pvr.render_character_sequence_with_sockets
        orig_fad = fad.evaluate_facial_acting

        def spy_render(specs, *args, **kwargs):
            captured_specs.extend(specs)
            return orig_render(specs, *args, **kwargs)

        def spy_fad(*args, **kwargs):
            captured_arcs.append(kwargs.get("emotion_arc"))
            return orig_fad(*args, **kwargs)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_mp4 = Path(tmpdir) / "multibeat.mp4"
            out_strip = Path(tmpdir) / "multibeat_strip.png"
            with (
                mock.patch.object(pvr, "render_character_sequence_with_sockets", side_effect=spy_render),
                mock.patch.object(fad, "evaluate_facial_acting", side_effect=spy_fad),
            ):
                rep = studio.render_episode(
                    [shot], out_mp4=out_mp4, out_strip=out_strip, strict_qa=False, use_frame_cache=False
                )

            self.assertTrue(out_mp4.exists() and out_mp4.stat().st_size > 1024)
            self.assertIn(rep["status"], ("PASS", "WARN"))

        # Verify all 3 clips and all 3 emotions are realized across the shot's cels
        clips_seen = [s["clip"] for s in captured_specs]
        emotions_seen = [s["emotion"] for s in captured_specs]
        self.assertEqual(
            set(clips_seen),
            {"calm_dialogue_listen", "gentle_explaining_mudra", "padmasana_meditate_loop"},
        )
        self.assertEqual(set(emotions_seen), {"serene", "compassionate", "blissful"})

        # Verify emotion_arc forwarded to fad.evaluate_facial_acting contains all 3 beats
        self.assertTrue(len(captured_arcs) >= 1)
        self.assertEqual(
            captured_arcs[0],
            ((0.0, "serene"), (0.8, "compassionate"), (1.6, "blissful")),
        )

        # Verify 0.20s cross-fade window before t=0.8s (cels at t_loc_c in [0.60, 0.80))
        dt_cel = shot.duration_s / float(max(1, len(captured_specs) - 1))
        blend_cels = [
            (ci, captured_specs[ci])
            for ci in range(len(captured_specs))
            if 0.62 <= ci * dt_cel < 0.79
        ]
        self.assertTrue(len(blend_cels) >= 1, "Expected cels inside 0.20s cross-fade window")
        ci_mid, spec_mid = blend_cels[len(blend_cels) // 2]
        t_mid = ci_mid * dt_cel
        p0_pure = spe.evaluate_pose_track("calm_dialogue_listen", min(1.0, t_mid / 0.8))
        p1_pure = spe.evaluate_pose_track("gentle_explaining_mudra", 0.0)
        arm_mid = spec_mid["pose_state"]["arm_R"][1]
        self.assertNotAlmostEqual(arm_mid, p0_pure["arm_R"][1], places=2)
        self.assertNotAlmostEqual(arm_mid, p1_pure["arm_R"][1], places=2)

    # ------------------------------------------------------------------
    # 2. Speech-Driven Dialogue Body & Mudra Acting
    # ------------------------------------------------------------------
    def test_02_speech_driven_dialogue_body_and_mudra_acting(self) -> None:
        studio = self._make_studio()
        # 24 frames (1.0s): first 8 frames silent (0.0), next 16 frames active speech (0.85)
        lipsync_track = [
            {"viseme": "rest", "mouth_open": 0.0} if i < 8 else {"viseme": "ah", "mouth_open": 0.85}
            for i in range(24)
        ]

        def _capture_raw_poses(shot: es.ShotBeat, ls_track: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            captured_raw: List[Dict[str, Any]] = []
            orig_solve = smp.solve_secondary_motion_track

            def spy_solve(pose_states, *args, **kwargs):
                captured_raw.extend([dict(p) for p in pose_states])
                return orig_solve(pose_states, *args, **kwargs)

            def fake_resolve(sh_arg, _ls, _mls):
                return (list(ls_track), [], bool(sh_arg.speaking), False)

            with tempfile.TemporaryDirectory() as tmpdir:
                out_mp4 = Path(tmpdir) / "speech.mp4"
                out_strip = Path(tmpdir) / "speech_strip.png"
                with (
                    mock.patch.object(smp, "solve_secondary_motion_track", side_effect=spy_solve),
                    mock.patch.object(es, "_resolve_shot_lipsync_tracks", side_effect=fake_resolve),
                ):
                    studio.render_episode(
                        [shot],
                        out_mp4=out_mp4,
                        out_strip=out_strip,
                        kuchipaku_mode=False,
                        strict_qa=False,
                        use_frame_cache=False,
                    )
            return captured_raw

        shot_speak = es.ShotBeat(
            shot_id="v146_w3c_speak",
            duration_s=1.0,
            actor="krishna",
            clip="gentle_explaining_mudra",
            speaking=True,
            cadence="on_1s",
        )
        shot_silent = es.ShotBeat(
            shot_id="v146_w3c_silent",
            duration_s=1.0,
            actor="krishna",
            clip="gentle_explaining_mudra",
            speaking=False,
            cadence="on_1s",
        )
        raw_speak = _capture_raw_poses(shot_speak, lipsync_track)
        raw_silent = _capture_raw_poses(shot_silent, [])

        self.assertEqual(len(raw_speak), 24)
        self.assertEqual(len(raw_silent), 24)

        # Silent prefix (cel 2): mouth_open == 0.0 -> zero body overlay
        self.assertAlmostEqual(raw_speak[2]["hip_dy"], raw_silent[2]["hip_dy"], places=4)
        self.assertAlmostEqual(raw_speak[2]["tilt"], raw_silent[2]["tilt"], places=4)

        # Active speech suffix (cels 10..23): chest lift (lower hip_dy), forward lean (higher tilt), forearm emphasis
        mudras_seen = set()
        for ci in range(10, 24):
            self.assertLess(raw_speak[ci]["hip_dy"], raw_silent[ci]["hip_dy"] - 2.0)
            self.assertGreater(raw_speak[ci]["tilt"], raw_silent[ci]["tilt"] + 1.5)
            self.assertGreater(raw_speak[ci]["arm_R"][1], raw_silent[ci]["arm_R"][1] + 5.0)
            mudras_seen.add(raw_speak[ci].get("hand_R"))
        self.assertTrue(
            mudras_seen & {"chin_mudra", "vitarka", "open"},
            f"Expected mudra hand alternation during active speech, got {mudras_seen}",
        )

        # Combat clip must NOT get dialogue body overlay even when speaking=True
        shot_combat_speak = es.ShotBeat(
            shot_id="v146_w3c_combat_speak",
            duration_s=1.0,
            actor="rama",
            clip="bow_draw_release",
            hold="bow",
            speaking=True,
            cadence="on_1s",
        )
        shot_combat_silent = es.ShotBeat(
            shot_id="v146_w3c_combat_silent",
            duration_s=1.0,
            actor="rama",
            clip="bow_draw_release",
            hold="bow",
            speaking=False,
            cadence="on_1s",
        )
        raw_cs = _capture_raw_poses(shot_combat_speak, lipsync_track)
        raw_c0 = _capture_raw_poses(shot_combat_silent, [])
        self.assertAlmostEqual(raw_cs[15]["tilt"], raw_c0[15]["tilt"], places=4)
        self.assertAlmostEqual(raw_cs[15]["hip_dy"], raw_c0[15]["hip_dy"], places=4)

    # ------------------------------------------------------------------
    # 3. Mounted Rider Pitch & Inertia Coupling
    # ------------------------------------------------------------------
    def test_03_mounted_rider_pitch_inertia_and_mount_vel_xy(self) -> None:
        studio = self._make_studio()

        def _run_mount_probe(rider_on_mount: bool) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Any]:
            captured_raw: List[Dict[str, Any]] = []
            captured_phys: List[Dict[str, Any]] = []
            captured_mvel: List[Any] = []
            orig_solve = smp.solve_secondary_motion_track

            def spy_solve(pose_states, *args, **kwargs):
                captured_raw.extend([dict(p) for p in pose_states])
                captured_mvel.append(kwargs.get("mount_vel_xy"))
                res = orig_solve(pose_states, *args, **kwargs)
                phys = res[0] if isinstance(res, tuple) else res
                captured_phys.extend([dict(p) for p in phys])
                return res

            shot = es.ShotBeat(
                shot_id=f"v146_w3c_mount_{rider_on_mount}",
                duration_s=1.2,
                actor="vishnu",
                clip="living_breathing_idle",
                creature_kind="garuda" if rider_on_mount else None,
                creature_track="garuda_swoop_strike" if rider_on_mount else None,
                rider_on_mount=rider_on_mount,
                wind=0.0,
                cadence="on_2s",
            )
            with tempfile.TemporaryDirectory() as tmpdir:
                out_mp4 = Path(tmpdir) / "mount.mp4"
                out_strip = Path(tmpdir) / "mount_strip.png"
                with mock.patch.object(smp, "solve_secondary_motion_track", side_effect=spy_solve):
                    studio.render_episode(
                        [shot], out_mp4=out_mp4, out_strip=out_strip, strict_qa=False, use_frame_cache=False
                    )
            return captured_raw, captured_phys, captured_mvel[0]

        raw_mounted, phys_mounted, mvel_mounted = _run_mount_probe(True)
        raw_unmounted, phys_unmounted, mvel_unmounted = _run_mount_probe(False)

        self.assertIsNone(mvel_unmounted)
        self.assertIsNotNone(mvel_mounted)
        self.assertEqual(len(mvel_mounted), len(raw_mounted))
        max_mv = max(abs(vx) + abs(vy) for vx, vy in mvel_mounted)
        self.assertGreater(max_mv, 1.0, f"Expected non-zero mount_vel_xy on garuda_swoop_strike, got max={max_mv}")

        # Verify exact counter-lean (-0.45 * body_pitch_deg) and knee-suspension hip_dy delta
        n_cels = len(raw_mounted)
        cpose_seq = [
            cvr.evaluate_creature_track("garuda_swoop_strike", ci / float(max(1, n_cels - 1)))
            for ci in range(n_cels)
        ]
        max_tilt_diff = 0.0
        max_hip_diff = 0.0
        for ci in range(n_cels):
            expected_counter_lean = -0.45 * float(cpose_seq[ci].get("body_pitch_deg", 0.0))
            actual_tilt_diff = raw_mounted[ci]["tilt"] - raw_unmounted[ci]["tilt"]
            self.assertAlmostEqual(actual_tilt_diff, expected_counter_lean, places=3)
            max_tilt_diff = max(max_tilt_diff, abs(actual_tilt_diff))
            max_hip_diff = max(max_hip_diff, abs(raw_mounted[ci]["hip_dy"] - raw_unmounted[ci]["hip_dy"]))

        self.assertGreater(max_tilt_diff, 1.0)
        self.assertGreater(max_hip_diff, 0.5)

        # Verify secondary cloth_sway responds to mount velocity + counter-lean
        max_cloth_diff = max(
            abs(phys_mounted[ci]["cloth_sway"] - phys_unmounted[ci]["cloth_sway"])
            for ci in range(n_cels)
        )
        self.assertGreater(max_cloth_diff, 0.5)

    # ------------------------------------------------------------------
    # 4. Cross-Shot Secondary Physics State Carry-Over & Reset
    # ------------------------------------------------------------------
    def test_04_cross_shot_secondary_physics_continuity_and_reset(self) -> None:
        studio = self._make_studio()
        shots = [
            es.ShotBeat(
                shot_id="v146_w3c_s1_windy",
                duration_s=1.0,
                actor="rama",
                clip="bow_draw_release",
                hold="bow",
                wind=4.0,
                cadence="on_2s",
            ),
            es.ShotBeat(
                shot_id="v146_w3c_s2_carryover",
                duration_s=1.0,
                actor="rama",
                clip="living_breathing_idle",
                wind=0.0,
                cadence="on_2s",
                state_reset_reason=None,
            ),
            es.ShotBeat(
                shot_id="v146_w3c_s3_reset",
                duration_s=1.0,
                actor="rama",
                clip="living_breathing_idle",
                wind=0.0,
                cadence="on_2s",
                state_reset_reason="scene_cut",
            ),
        ]

        solve_calls: List[Dict[str, Any]] = []
        orig_solve = smp.solve_secondary_motion_track

        def spy_solve(pose_states, *args, **kwargs):
            res = orig_solve(pose_states, *args, **kwargs)
            phys, final_st = res if isinstance(res, tuple) else (res, None)
            solve_calls.append({
                "init_state": kwargs.get("init_state"),
                "return_state": kwargs.get("return_state"),
                "final_state": final_st,
                "cel0_cloth": phys[0]["cloth_sway"],
                "cel_last_cloth": phys[-1]["cloth_sway"],
            })
            return res

        with tempfile.TemporaryDirectory() as tmpdir:
            out_mp4 = Path(tmpdir) / "continuity.mp4"
            out_strip = Path(tmpdir) / "continuity_strip.png"
            with mock.patch.object(smp, "solve_secondary_motion_track", side_effect=spy_solve):
                rep = studio.render_episode(
                    shots, out_mp4=out_mp4, out_strip=out_strip, strict_qa=False, use_frame_cache=False
                )

            self.assertTrue(out_mp4.exists() and out_mp4.stat().st_size > 1024)
            self.assertIn(rep["status"], ("PASS", "WARN"))

        self.assertEqual(len(solve_calls), 3)
        # Shot 1: starts with no init_state, returns final_state
        self.assertIsNone(solve_calls[0]["init_state"])
        self.assertTrue(solve_calls[0]["return_state"])
        self.assertIsNotNone(solve_calls[0]["final_state"])

        # Shot 2: receives Shot 1's exact final_state as init_state -> cel 0 carries momentum!
        self.assertEqual(solve_calls[1]["init_state"], solve_calls[0]["final_state"])
        self.assertGreater(abs(solve_calls[1]["cel0_cloth"]), 1.0)

        # Shot 3: state_reset_reason="scene_cut" -> init_state is None -> cel 0 starts near 0.0!
        self.assertIsNone(solve_calls[2]["init_state"])
        self.assertLess(abs(solve_calls[2]["cel0_cloth"]), 0.5)


if __name__ == "__main__":
    unittest.main()
