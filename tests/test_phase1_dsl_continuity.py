"""Phase 1.1 tests for Typed Episode DSL (anime_dsl.py) and
180-Degree Continuity Solver (continuity_solver.py).
"""

from __future__ import annotations

import os
import sys
import unittest

from pydantic import ValidationError

# Ensure kit root is importable when running directly
_KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _KIT_ROOT not in sys.path:
    sys.path.insert(0, _KIT_ROOT)

import episode_studio
import multiplane_camera_compositor as mcc
from anime_dsl import (
    ActorPlacement,
    BeatKeyframe,
    CameraSpec,
    EpisodeSpec,
    SceneSpec,
    ShotSpec,
    resolve_shot_spec,
    shot_spec_to_shot_beat,
)
from continuity_solver import (
    AXIS_180_VIOLATION,
    BOUNDS_OR_DURATION_ERROR,
    EYELINE_MISMATCH,
    PROP_CONTINUITY_ERROR,
    ContinuityViolation,
    ValidationReport,
    validate_episode_blocking,
    validate_scene_blocking,
)


def _make_duel_shot(
    shot_id: str,
    axis_side: str | None = None,
    intentional_axis_cross: bool = False,
    is_neutral_cutaway: bool = False,
    left_gaze: int = 1,
    right_gaze: int = -1,
    held_prop: str | None = None,
    prop_state_updates: dict | None = None,
    state_reset_reason: str | None = None,
    duration_s: float = 2.5,
    primary_xy: tuple[float, float] = (320.0, 90.0),
    primary_scale: float = 1.0,
) -> ShotSpec:
    return ShotSpec(
        shot_id=shot_id,
        duration_s=duration_s,
        cadence="2s",
        primary_actor=ActorPlacement(
            actor_id="arjun",
            xy=primary_xy,
            scale=primary_scale,
            screen_side="left",
            gaze_dir=left_gaze,
            held_prop=held_prop,
        ),
        secondary_actor=ActorPlacement(
            actor_id="karna",
            xy=(860.0, 90.0),
            scale=1.0,
            screen_side="right",
            gaze_dir=right_gaze,
        ),
        camera=CameraSpec(
            framing="MS",
            view="3/4",
            axis_side=axis_side,
            intentional_axis_cross=intentional_axis_cross,
            is_neutral_cutaway=is_neutral_cutaway,
        ),
        beats=[
            BeatKeyframe(
                t_s=0.0,
                pose_clip="bow_draw_ready",
                emotion="fierce",
                speaking=True,
                mouth_viseme="open",
                vfx_tokens=["sakuga_speedlines", "divine_aura"],
            )
        ],
        subtitle="Stand your ground!",
        prop_state_updates=prop_state_updates or {},
        state_reset_reason=state_reset_reason,
    )


class TestAnimeDSL(unittest.TestCase):
    def test_extra_forbid_on_all_models(self) -> None:
        with self.assertRaises(ValidationError):
            BeatKeyframe(t_s=0.0, pose_clip="idle", bogus_field=123)  # type: ignore[call-arg]

        with self.assertRaises(ValidationError):
            ActorPlacement(actor_id="shiva", unknown_prop="x")  # type: ignore[call-arg]

        with self.assertRaises(ValidationError):
            CameraSpec(framing="CU", extra_cam=True)  # type: ignore[call-arg]

        with self.assertRaises(ValidationError):
            ShotSpec(
                shot_id="s1",
                duration_s=2.0,
                primary_actor=ActorPlacement(actor_id="shiva"),
                not_a_field="boom",  # type: ignore[call-arg]
            )

        with self.assertRaises(ValidationError):
            SceneSpec(scene_id="sc1", unknown_scene_flag=1)  # type: ignore[call-arg]

        with self.assertRaises(ValidationError):
            EpisodeSpec(episode_id="ep1", title="Test", unknown_ep_field=True)  # type: ignore[call-arg]

    def test_scene_inheritance_via_resolve_shot_spec(self) -> None:
        scene = SceneSpec(
            scene_id="kurukshetra_dawn",
            color_script="crimson_dusk_battle",
            env_preset="kurukshetra_plain",
            crowd_preset="chariot_army_bg",
            rain_intensity=0.35,
            ground_y_px=604,
            default_axis_side="B",
            costumes={"arjun": "golden_kavach", "karna": "sun_armor"},
            initial_prop_states={"gandiva": "intact"},
        )
        raw_shot = _make_duel_shot("sh_01", axis_side=None)
        # Shot has unset inheritable fields
        self.assertIsNone(raw_shot.color_script)
        self.assertIsNone(raw_shot.env_preset)
        self.assertIsNone(raw_shot.crowd_preset)
        self.assertIsNone(raw_shot.rain_intensity)
        self.assertIsNone(raw_shot.ground_y_px)
        self.assertIsNone(raw_shot.camera.axis_side)
        self.assertIsNone(raw_shot.primary_actor.costume)
        self.assertIsNone(raw_shot.secondary_actor.costume)

        resolved = resolve_shot_spec(scene, raw_shot)

        self.assertEqual(resolved.color_script, "crimson_dusk_battle")
        self.assertEqual(resolved.env_preset, "kurukshetra_plain")
        self.assertEqual(resolved.crowd_preset, "chariot_army_bg")
        self.assertAlmostEqual(resolved.rain_intensity, 0.35)
        self.assertEqual(resolved.ground_y_px, 604)
        self.assertEqual(resolved.camera.axis_side, "B")
        self.assertEqual(resolved.primary_actor.costume, "golden_kavach")
        self.assertEqual(resolved.secondary_actor.costume, "sun_armor")

        # Explicit shot overrides must win over scene defaults
        override_shot = raw_shot.model_copy(
            update={
                "color_script": "indigo_storm_night",
                "rain_intensity": 0.9,
                "ground_y_px": 580,
                "camera": raw_shot.camera.model_copy(update={"axis_side": "A"}),
                "primary_actor": raw_shot.primary_actor.model_copy(
                    update={"costume": "battle_torn_dhoti"}
                ),
            }
        )
        resolved_override = resolve_shot_spec(scene, override_shot)
        self.assertEqual(resolved_override.color_script, "indigo_storm_night")
        self.assertAlmostEqual(resolved_override.rain_intensity, 0.9)
        self.assertEqual(resolved_override.ground_y_px, 580)
        self.assertEqual(resolved_override.camera.axis_side, "A")
        self.assertEqual(resolved_override.primary_actor.costume, "battle_torn_dhoti")
        self.assertEqual(resolved_override.secondary_actor.costume, "sun_armor")

    def test_shot_spec_to_shot_beat_live_roundtrip(self) -> None:
        scene = SceneSpec(
            scene_id="sc_mount",
            color_script="monsoon_lightning",
            env_preset="himalaya_ridge",
            crowd_preset="deva_spectators",
            rain_intensity=0.6,
            ground_y_px=592,
            default_axis_side="A",
        )
        shot = ShotSpec(
            shot_id="sh_live_01",
            duration_s=3.25,
            cadence="1s",
            primary_actor=ActorPlacement(
                actor_id="shiva",
                xy=(310.4, 84.6),
                end_xy=(420.2, 80.1),
                scale=1.15,
                screen_side="left",
                gaze_dir=1,
                held_prop="trishula",
            ),
            secondary_actor=ActorPlacement(
                actor_id="andhaka",
                xy=(890.0, 95.0),
                end_xy=(810.0, 92.0),
                scale=1.25,
                screen_side="right",
                gaze_dir=-1,
                held_prop="gada",
            ),
            camera=CameraSpec(
                framing="WS",
                view="side",
                pan_start_xy=(-40.0, 5.0),
                pan_end_xy=(35.0, -10.0),
                zoom_start=1.0,
                zoom_end=1.18,
                roll_start_deg=-1.5,
                roll_end_deg=1.5,
                handheld_amp_px=2.5,
                focus_z_start=0.45,
                focus_z_end=0.65,
            ),
            beats=[
                BeatKeyframe(
                    t_s=0.0,
                    pose_clip="trishula_charge",
                    emotion="wrathful",
                    speaking=True,
                    mouth_viseme="wide",
                    vfx_tokens=["sakuga_impact_frame", "lightning_arc"],
                ),
                BeatKeyframe(
                    t_s=1.5,
                    pose_clip="trishula_strike",
                    emotion="wrathful",
                    speaking=False,
                    vfx_tokens=["lightning_arc", "shockwave_ring"],
                ),
            ],
            subtitle="Har Har Mahadev!",
            locomotion_mode="stance_foot_lock",
            creature_kind="nandi",
            creature_track="nandi_charge",
            creature_xy=(260.0, 140.0),
            creature_end_xy=(380.0, 140.0),
            creature_facing=1,
            rider_on_mount=True,
        )

        resolved = resolve_shot_spec(scene, shot)
        beat = shot_spec_to_shot_beat(resolved, scene)

        self.assertIsInstance(beat, episode_studio.ShotBeat)
        self.assertIsInstance(beat.cam_move, mcc.CameraMoveV101)
        self.assertEqual(beat.shot_id, "sh_live_01")
        self.assertAlmostEqual(beat.duration_s, 3.25)
        self.assertEqual(beat.actor, "shiva")
        self.assertEqual(beat.clip, "trishula_charge")
        self.assertEqual(beat.view, "side")
        self.assertEqual(beat.emotion, "wrathful")
        self.assertEqual(beat.hold, "trishula")
        self.assertTrue(beat.speaking)
        self.assertEqual(beat.actor_xy, (310, 85))
        self.assertEqual(beat.actor_end_xy, (420, 80))
        self.assertEqual(beat.framing, "WS")
        self.assertAlmostEqual(beat.actor_scale, 1.15)
        self.assertAlmostEqual(beat.actor2_scale, 1.25)
        self.assertEqual(beat.ground_y_px, 592)
        self.assertEqual(beat.locomotion_mode, "stance_foot_lock")
        self.assertEqual(beat.actor2, "andhaka")
        self.assertEqual(beat.hold2, "gada")
        self.assertEqual(beat.actor2_xy, (890, 95))
        self.assertEqual(beat.actor2_end_xy, (810, 92))
        self.assertEqual(beat.creature_kind, "nandi")
        self.assertEqual(beat.creature_track, "nandi_charge")
        self.assertEqual(beat.creature_xy, (260, 140))
        self.assertEqual(beat.creature_end_xy, (380, 140))
        self.assertEqual(beat.creature_facing, 1)
        self.assertTrue(beat.rider_on_mount)
        self.assertEqual(beat.color_script, "monsoon_lightning")
        self.assertEqual(beat.env_preset, "himalaya_ridge")
        self.assertEqual(beat.crowd_preset, "deva_spectators")
        self.assertAlmostEqual(beat.rain_intensity, 0.6)
        self.assertEqual(
            beat.vfx_fx,
            ["sakuga_impact_frame", "lightning_arc", "shockwave_ring"],
        )
        self.assertEqual(beat.subtitle, "Har Har Mahadev!")
        self.assertEqual(beat.cam_move.pan_start_xy, (-40.0, 5.0))
        self.assertEqual(beat.cam_move.pan_end_xy, (35.0, -10.0))
        self.assertAlmostEqual(beat.cam_move.zoom_start, 1.0)
        self.assertAlmostEqual(beat.cam_move.zoom_end, 1.18)
        self.assertAlmostEqual(beat.cam_move.roll_start_deg, -1.5)
        self.assertAlmostEqual(beat.cam_move.roll_end_deg, 1.5)
        self.assertAlmostEqual(beat.cam_move.handheld_amp_px, 2.5)
        self.assertAlmostEqual(beat.cam_move.focus_z_start, 0.45)
        self.assertAlmostEqual(beat.cam_move.focus_z_end, 0.65)


class TestContinuitySolver(unittest.TestCase):
    def test_180_axis_violation_rejected(self) -> None:
        scene = SceneSpec(
            scene_id="sc_axis_fail",
            default_axis_side="A",
            shots=[
                _make_duel_shot("sh_01", axis_side="A"),
                _make_duel_shot("sh_02", axis_side="B"),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertIsInstance(report, ValidationReport)
        self.assertFalse(report.passed)
        rules = [v.rule for v in report.violations]
        self.assertIn(AXIS_180_VIOLATION, rules)
        self.assertEqual(report.violations[0].shot_id, "sh_02")

    def test_180_axis_intentional_cross_passes(self) -> None:
        scene = SceneSpec(
            scene_id="sc_axis_cross",
            default_axis_side="A",
            shots=[
                _make_duel_shot("sh_01", axis_side="A"),
                _make_duel_shot("sh_02", axis_side="B", intentional_axis_cross=True),
                _make_duel_shot("sh_03", axis_side="B"),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertTrue(report.passed, msg=f"Unexpected violations: {report.violations}")
        self.assertEqual(report.violations, [])

    def test_180_axis_neutral_cutaway_resets_line(self) -> None:
        cutaway = ShotSpec(
            shot_id="sh_cutaway",
            duration_s=1.2,
            primary_actor=ActorPlacement(actor_id="chariot_wheel", xy=(640.0, 360.0)),
            camera=CameraSpec(framing="ECU", is_neutral_cutaway=True),
        )
        scene = SceneSpec(
            scene_id="sc_cutaway",
            default_axis_side="A",
            shots=[
                _make_duel_shot("sh_01", axis_side="A"),
                cutaway,
                _make_duel_shot("sh_03", axis_side="B"),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertTrue(report.passed, msg=f"Unexpected violations: {report.violations}")

    def test_shot_reverse_shot_closeup_axis_violation(self) -> None:
        closeup_flip = ShotSpec(
            shot_id="sh_cu_flip",
            duration_s=1.8,
            primary_actor=ActorPlacement(
                actor_id="arjun",
                xy=(400.0, 100.0),
                screen_side="left",
                gaze_dir=1,
            ),
            camera=CameraSpec(framing="CU", axis_side="B"),
        )
        scene = SceneSpec(
            scene_id="sc_srs",
            default_axis_side="A",
            shots=[
                _make_duel_shot("sh_master", axis_side="A"),
                closeup_flip,
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertFalse(report.passed)
        self.assertEqual(report.violations[0].rule, AXIS_180_VIOLATION)
        self.assertEqual(report.violations[0].shot_id, "sh_cu_flip")

    def test_eyeline_mismatch_detected(self) -> None:
        scene = SceneSpec(
            scene_id="sc_eyeline",
            shots=[
                _make_duel_shot("sh_bad_eyes", axis_side="A", left_gaze=-1, right_gaze=1),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertFalse(report.passed)
        eyeline_violations = [v for v in report.violations if v.rule == EYELINE_MISMATCH]
        self.assertEqual(len(eyeline_violations), 2)

    def test_shattered_prop_regression_and_holding_rejected(self) -> None:
        scene = SceneSpec(
            scene_id="sc_prop_fail",
            initial_prop_states={"sword_of_dharma": "intact"},
            shots=[
                _make_duel_shot(
                    "sh_01",
                    axis_side="A",
                    held_prop="sword_of_dharma",
                    prop_state_updates={"sword_of_dharma": "intact"},
                ),
                _make_duel_shot(
                    "sh_02",
                    axis_side="A",
                    held_prop=None,
                    prop_state_updates={"sword_of_dharma": "shattered"},
                ),
                # Illegal regression shattered -> intact without state_reset_reason
                _make_duel_shot(
                    "sh_03",
                    axis_side="A",
                    held_prop="sword_of_dharma",
                    prop_state_updates={"sword_of_dharma": "intact"},
                ),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertFalse(report.passed)
        prop_errors = [v for v in report.violations if v.rule == PROP_CONTINUITY_ERROR]
        # Both regression (shattered->intact) and holding shattered prop caught
        self.assertGreaterEqual(len(prop_errors), 1)
        self.assertEqual(report.resolved_prop_states["sword_of_dharma"], "shattered")

    def test_damaged_to_intact_and_holding_dropped_prop_rejected(self) -> None:
        scene = SceneSpec(
            scene_id="sc_prop_damaged_dropped",
            initial_prop_states={"shield": "damaged", "spear": "dropped"},
            shots=[
                _make_duel_shot(
                    "sh_01",
                    axis_side="A",
                    held_prop="spear",
                    prop_state_updates={"shield": "intact"},
                ),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertFalse(report.passed)
        prop_errors = [v for v in report.violations if v.rule == PROP_CONTINUITY_ERROR]
        self.assertEqual(len(prop_errors), 2)

    def test_prop_state_reset_with_reason_passes(self) -> None:
        scene = SceneSpec(
            scene_id="sc_prop_reset",
            initial_prop_states={"sword_of_dharma": "intact"},
            shots=[
                _make_duel_shot(
                    "sh_01",
                    axis_side="A",
                    held_prop=None,
                    prop_state_updates={"sword_of_dharma": "shattered"},
                ),
                _make_duel_shot(
                    "sh_02",
                    axis_side="A",
                    held_prop="sword_of_dharma",
                    prop_state_updates={"sword_of_dharma": "intact"},
                    state_reset_reason="Vishwakarma reforges the blade in flashback",
                ),
            ],
        )
        report = validate_scene_blocking(scene)
        self.assertTrue(report.passed, msg=f"Unexpected violations: {report.violations}")
        self.assertEqual(report.resolved_prop_states["sword_of_dharma"], "intact")

    def test_bounds_and_duration_guard(self) -> None:
        scene = SceneSpec(
            scene_id="sc_bounds",
            shots=[
                _make_duel_shot(
                    "sh_bad_bounds",
                    axis_side="A",
                    duration_s=0.0,
                    primary_xy=(1600.0, 90.0),  # > 1280 + 200
                    primary_scale=-0.5,
                ),
            ],
        )
        report = validate_scene_blocking(scene, resolution=(1280, 720))
        self.assertFalse(report.passed)
        bounds_errors = [
            v for v in report.violations if v.rule == BOUNDS_OR_DURATION_ERROR
        ]
        self.assertEqual(len(bounds_errors), 3)

    def test_validate_episode_blocking_end_to_end(self) -> None:
        ep = EpisodeSpec(
            episode_id="ep_001",
            title="Duel at Kurukshetra",
            fps=24,
            resolution=(1920, 1080),
            cast_hashes={"arjun": "sha256:aaa111", "karna": "sha256:bbb222"},
            scenes=[
                SceneSpec(
                    scene_id="sc_01",
                    default_axis_side="A",
                    initial_prop_states={"gandiva": "intact"},
                    shots=[
                        _make_duel_shot(
                            "sh_01",
                            axis_side="A",
                            held_prop="gandiva",
                            primary_xy=(1950.0, 100.0),  # valid for 1920 + 200 = 2120
                        ),
                    ],
                ),
            ],
        )
        report = validate_episode_blocking(ep)
        self.assertTrue(report.passed, msg=f"Unexpected violations: {report.violations}")
        self.assertEqual(report.resolved_prop_states["gandiva"], "intact")


if __name__ == "__main__":
    unittest.main()
