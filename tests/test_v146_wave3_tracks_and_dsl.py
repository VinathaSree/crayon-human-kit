"""Kit v146.0.0 Wave 3B Tests:
- `breath`, `torso_twist`, and `rig_posture` channels on PoseKeyframe, evaluate_pose_track,
  and pose_state_to_figure_kwargs (including 0.28 Hz procedural breathing on idle & holds).
- 6 new everyday Indian mythology storytelling tracks (`padmasana_meditate_loop`,
  `seated_discourse`, `stand_to_kneel_pranam`, `collapse_to_knees`,
  `calm_dialogue_listen`, `gentle_explaining_mudra`) at 24 fps: 0 NaN/Inf,
  < 120 deg/frame forearm delta, <= 15u grounded foot slide, rig_posture forwarding.
- Expressive hand_L/hand_R tags on existing tracks (`humble_pranam_bow`, `grief_slump`,
  `hit_recoil_stagger`, `wheel_heave_strain`).
- Multi-beat `anime_dsl.ShotSpec` compilation via `compile_shot_beats_timeline(spec)`
  preserving all beats without dropping Beats 2..N.
"""

import dataclasses
import math
import unittest
from typing import Any, List, Optional
from unittest.mock import patch

import anime_dsl as dsl
import crayon_human as ch
import episode_studio as es
import lifelike_motion_pack as lmp
import skeletal_pose_engine as spe


NEW_STORYTELLING_TRACKS = (
    "padmasana_meditate_loop",
    "seated_discourse",
    "stand_to_kneel_pranam",
    "collapse_to_knees",
    "calm_dialogue_listen",
    "gentle_explaining_mudra",
)

EXPECTED_CYCLIC_NEW = frozenset({
    "padmasana_meditate_loop",
    "seated_discourse",
    "calm_dialogue_listen",
    "gentle_explaining_mudra",
})

EXPECTED_POSTURES = {
    "padmasana_meditate_loop": "seat",
    "seated_discourse": "seat",
    "stand_to_kneel_pranam": "kneel",
    "collapse_to_knees": "kneel",
    "calm_dialogue_listen": None,
    "gentle_explaining_mudra": None,
}


def _assert_all_finite(tc: unittest.TestCase, state: dict, label: str) -> None:
    numeric_keys = (
        "hip_dx", "hip_dy", "squash_y", "tilt", "head_tilt", "head_nod_dy",
        "wrist_flex_L", "wrist_flex_R", "bow_draw_pull", "cloth_sway",
        "hair_sway", "blink", "breath", "torso_twist",
    )
    for k in numeric_keys:
        val = state[k]
        tc.assertTrue(math.isfinite(float(val)), f"{label}.{k} not finite: {val!r}")
    for tk in ("arm_L", "arm_R", "leg_L_foot", "leg_R_foot"):
        for idx, val in enumerate(state[tk]):
            tc.assertTrue(math.isfinite(float(val)), f"{label}.{tk}[{idx}] not finite: {val!r}")


class TestV146Wave3TracksAndDsl(unittest.TestCase):
    def test_1_six_new_storytelling_tracks_24fps_kinematics_and_posture(self):
        all_tracks = set(spe.list_pose_tracks())
        for tid in NEW_STORYTELLING_TRACKS:
            self.assertIn(tid, all_tracks, f"Track {tid} not registered in skeletal_pose_engine")
            self.assertIn(tid, lmp.STORYTELLING_TRACKS, f"Track {tid} not registered in STORYTELLING_TRACKS")
            self.assertIn(tid, lmp.TRACK_TIMING_SPECS, f"Track {tid} missing from TRACK_TIMING_SPECS")

            is_cyc = tid in spe.CYCLIC_TRACKS
            self.assertEqual(is_cyc, tid in EXPECTED_CYCLIC_NEW, f"Cyclic flag mismatch for {tid}")

            n_frames = 24
            us = [i / float(n_frames) for i in range(n_frames)] if is_cyc else [i / float(n_frames - 1) for i in range(n_frames)]
            states = [spe.evaluate_pose_track(tid, u) for u in us]

            for fi, st in enumerate(states):
                _assert_all_finite(self, st, f"{tid}@f{fi}")
                kw = spe.pose_state_to_figure_kwargs(st)
                exp_posture = EXPECTED_POSTURES[tid]
                if exp_posture is not None:
                    self.assertEqual(st["rig_posture"], exp_posture, f"{tid} rig_posture mismatch")
                    self.assertEqual(kw.get("pose"), exp_posture, f"{tid} pose kwarg not forwarded")
                else:
                    self.assertIsNone(st["rig_posture"], f"{tid} expected None rig_posture")
                    self.assertNotIn("pose", kw, f"{tid} should not set pose kwarg when rig_posture is None")
                self.assertIn("breath", kw)
                self.assertTrue(math.isfinite(kw["breath"]))

            # Forearm delta < 120 deg/frame and relative elbow within [-155, +155]
            max_fore_delta = 0.0
            for i in range(len(states) - 1):
                for side in ("arm_L", "arm_R"):
                    u0, f0, _ = states[i][side]
                    u1, f1, _ = states[i + 1][side]
                    delta = abs(f1 - f0)
                    max_fore_delta = max(max_fore_delta, delta)
                    self.assertLess(
                        delta,
                        120.0,
                        f"Forearm snap on {tid}.{side} f{i}->{i+1}: delta={delta:.2f} deg",
                    )
                    self.assertLessEqual(abs(f0 - u0), 155.01)
            if is_cyc:
                for side in ("arm_L", "arm_R"):
                    wrap_delta = abs(states[0][side][1] - states[-1][side][1])
                    max_fore_delta = max(max_fore_delta, wrap_delta)
                    self.assertLess(wrap_delta, 120.0, f"Cyclic wrap snap on {tid}.{side}: {wrap_delta:.2f} deg")

            # Grounded foot slide <= 15u
            keys = spe.POSE_TRACKS[spe.resolve_pose_track_id(tid)]
            for side_name, attr in (("L", "leg_L_foot"), ("R", "leg_R_foot")):
                grounded_xs = [float(getattr(k, attr)[0]) for k in keys if abs(getattr(k, attr)[1]) < 1e-3]
                if len(grounded_xs) >= 2:
                    slide = max(grounded_xs) - min(grounded_xs)
                    self.assertLessEqual(
                        slide,
                        15.0,
                        f"{tid}.{side_name} grounded foot slide {slide:.2f}u exceeds 15u",
                    )

            # Verify live crayon_human.Figure instantiation accepts forwarded kwargs cleanly
            mid_kw = spe.pose_state_to_figure_kwargs(states[12])
            fig = ch.Figure(uid=f"test_{tid}", **mid_kw)
            self.assertIsNotNone(fig)

    def test_2_breath_channel_non_zero_in_idle_meditation_and_holds(self):
        # 1) living_breathing_idle: procedural 0.28 Hz breathing must be non-zero & smooth
        idle_breaths = [spe.evaluate_pose_track("living_breathing_idle", i / 24.0)["breath"] for i in range(24)]
        self.assertGreater(max(abs(b) for b in idle_breaths), 0.20, "living_breathing_idle breath should be non-zero")
        self.assertGreater(max(idle_breaths) - min(idle_breaths), 0.40, "living_breathing_idle should oscillate")

        # 2) padmasana_meditate_loop: authored gentle breath wave
        med_breaths = [spe.evaluate_pose_track("padmasana_meditate_loop", i / 24.0)["breath"] for i in range(24)]
        self.assertGreater(max(med_breaths), 0.50, "padmasana_meditate_loop inhale peak too small")
        self.assertLess(min(med_breaths), -0.35, "padmasana_meditate_loop exhale trough too small")

        # 3) Hold segment on an existing track with unset breath gets subtle procedural breathing
        hold_st = spe.evaluate_pose_track("bow_draw_aim_release", 0.55)  # inside step_hold [0.46, 0.64]
        self.assertGreater(abs(hold_st["breath"]), 0.01, "Hold segment should receive subtle procedural breathing")
        kw_hold = spe.pose_state_to_figure_kwargs(hold_st)
        self.assertAlmostEqual(kw_hold["breath"], hold_st["breath"], places=5)

    def test_3_expressive_hand_tags_on_existing_and_new_tracks(self):
        expected_hands = {
            "humble_pranam_bow": {"anjali"},
            "grief_slump": {"open"},
            "hit_recoil_stagger": {"open", "fist"},
            "wheel_heave_strain": {"grip"},
            "padmasana_meditate_loop": {"dhyana", "chin_mudra"},
            "seated_discourse": {"chin_mudra", "open"},
            "stand_to_kneel_pranam": {"anjali"},
            "collapse_to_knees": {"open"},
            "gentle_explaining_mudra": {"vitarka", "open"},
        }
        for tid, expected_set in expected_hands.items():
            seen = set()
            for i in range(24):
                st = spe.evaluate_pose_track(tid, i / 23.0)
                if st["hand_L"]:
                    seen.add(st["hand_L"])
                if st["hand_R"]:
                    seen.add(st["hand_R"])
            self.assertTrue(
                seen & expected_set,
                f"Track {tid} expected hand tags intersecting {expected_set}, got {seen}",
            )
            # For hit_recoil_stagger verify both open and fist appear
            if tid == "hit_recoil_stagger":
                self.assertTrue({"open", "fist"}.issubset(seen), f"hit_recoil_stagger missing open/fist: {seen}")

    def test_4_multi_beat_shotspec_compilation_preserves_all_3_beats(self):
        spec = dsl.ShotSpec(
            shot_id="v146_multibeat_01",
            duration_s=3.6,
            primary_actor=dsl.ActorPlacement(actor_id="krishna", held_prop="flute"),
            beats=[
                dsl.BeatKeyframe(
                    t_s=0.0,
                    pose_clip="calm_dialogue_listen",
                    emotion="serene",
                    hold=None,
                    speaking=False,
                    mouth_viseme="M",
                    vfx_tokens=["soft_aura"],
                ),
                dsl.BeatKeyframe(
                    t_s=1.2,
                    pose_clip="gentle_explaining_mudra",
                    emotion="compassionate",
                    hold="none",
                    speaking=True,
                    mouth_viseme="A",
                    vfx_tokens=["divine_spark"],
                ),
                dsl.BeatKeyframe(
                    t_s=2.4,
                    pose_clip="padmasana_meditate_loop",
                    emotion="blissful",
                    hold="lotus",
                    speaking=False,
                    mouth_viseme="O",
                    vfx_tokens=["lotus_glow"],
                ),
            ],
        )

        # Direct helper test: ALL 3 beats must be preserved in order with accurate time windows
        tl = dsl.compile_shot_beats_timeline(spec)
        self.assertEqual(len(tl), 3, f"Expected 3 compiled beats, got {len(tl)}")

        self.assertAlmostEqual(tl[0]["t_start"], 0.0, places=5)
        self.assertAlmostEqual(tl[0]["t_end"], 1.2, places=5)
        self.assertEqual(tl[0]["clip"], "calm_dialogue_listen")
        self.assertEqual(tl[0]["emotion"], "serene")
        self.assertEqual(tl[0]["hold"], "flute")  # inherited from primary_actor.held_prop
        self.assertEqual(tl[0]["mouth_viseme"], "M")

        self.assertAlmostEqual(tl[1]["t_start"], 1.2, places=5)
        self.assertAlmostEqual(tl[1]["t_end"], 2.4, places=5)
        self.assertEqual(tl[1]["clip"], "gentle_explaining_mudra")
        self.assertEqual(tl[1]["emotion"], "compassionate")
        self.assertEqual(tl[1]["hold"], "none")
        self.assertEqual(tl[1]["mouth_viseme"], "A")
        self.assertTrue(tl[1]["speaking"])

        self.assertAlmostEqual(tl[2]["t_start"], 2.4, places=5)
        self.assertAlmostEqual(tl[2]["t_end"], 3.6, places=5)
        self.assertEqual(tl[2]["clip"], "padmasana_meditate_loop")
        self.assertEqual(tl[2]["emotion"], "blissful")
        self.assertEqual(tl[2]["hold"], "lotus")
        self.assertEqual(tl[2]["mouth_viseme"], "O")

        # Backward compatibility: shot_spec_to_shot_beat preserves beats[0] primary fields on live ShotBeat
        scene = dsl.SceneSpec(scene_id="sc_v146", shots=[spec])
        live_beat = dsl.shot_spec_to_shot_beat(spec, scene)
        self.assertEqual(live_beat.clip, "calm_dialogue_listen")
        self.assertEqual(live_beat.emotion, "serene")
        self.assertEqual(live_beat.hold, "flute")
        self.assertTrue(live_beat.speaking)

        # Forward compatibility: once EpisodeStudio adds ShotBeat.beats, shot_spec_to_shot_beat passes all 3 beats
        @dataclasses.dataclass
        class _ShotBeatWithBeats(es.ShotBeat):
            beats: Optional[List[Any]] = None

        with patch.object(es, "ShotBeat", _ShotBeatWithBeats):
            upgraded_beat = dsl.shot_spec_to_shot_beat(spec, scene)
            self.assertIsNotNone(upgraded_beat.beats)
            self.assertEqual(len(upgraded_beat.beats), 3)
            self.assertEqual([b["clip"] for b in upgraded_beat.beats], [
                "calm_dialogue_listen",
                "gentle_explaining_mudra",
                "padmasana_meditate_loop",
            ])


if __name__ == "__main__":
    unittest.main()
