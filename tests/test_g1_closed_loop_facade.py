#!/usr/bin/env python3
"""
G1 Builder Agent 3 — Closed-Loop Integration Tests for anime_dsl.py & agent_facade.py
(Kit v124.0.0).

Verifies:
  1. ShotSpec accepts all v119-v123 & QA-repair fields with backward-compatible defaults,
     forwards supported fields cleanly in shot_spec_to_shot_beat(), and rejects extra fields.
  2. shot_patch() applies nested JSON-pointer ops (/camera/zoom_end, /camera/pan_end_xy,
     /camera/handheld_amp_px, /palette_safe_clamp, /audio_gain_db, /qa_repair_attempt)
     with 0 Pydantic rejections.
  3. agent_facade.KIT_VERSION == kit_version.KIT_VERSION.
  4. End-to-end closed loop on a fast 1-second 2-shot episode (resolution=(320, 180), fps=12):
     - shot_render(dry_run=False) produces real .mp4 clips and hits cache on repeat
     - shot_inspect_qa() runs Tier-1 QA, forwards style_profile, and surfaces defects
     - episode_master_export(dry_run=False, delivery_profile="web_16lufs") produces a
       mastered .mp4 cleanly.
"""

from __future__ import annotations

import math
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from typing import Any, Dict

from pydantic import ValidationError

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import agent_facade as af
import anime_dsl
import kit_version


def _write_tone_wav(path: Path, duration_s: float, sample_rate: int = 48000) -> Path:
    num_frames = int(round(duration_s * sample_rate))
    buf = bytearray()
    for i in range(num_frames):
        t = i / float(sample_rate)
        s = int(round(0.15 * math.sin(2.0 * math.pi * 330.0 * t) * 32767.0))
        buf.extend(struct.pack("<hh", s, s))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return path


def _make_shot_dict(
    shot_id: str,
    duration_s: float = 0.5,
    actor_id: str = "rama",
    style_profile: str = "warm_crayon",
    satsuei_preset: str = "warm_crayon_cinema",
) -> Dict[str, Any]:
    return {
        "shot_id": shot_id,
        "duration_s": duration_s,
        "cadence": "2s",
        "primary_actor": {
            "actor_id": actor_id,
            "xy": [360.0, 588.0],
            "screen_side": "left",
            "gaze_dir": 1,
        },
        "camera": {
            "framing": "MS",
            "view": "3/4",
            "axis_side": "A",
            "pan_start_xy": [-10.0, 0.0],
            "pan_end_xy": [10.0, -2.0],
            "zoom_start": 1.0,
            "zoom_end": 1.06,
            "handheld_amp_px": 1.2,
        },
        "beats": [
            {
                "t_s": 0.0,
                "pose_clip": "living_breathing_idle",
                "emotion": "determined",
                "speaking": False,
            }
        ],
        "style_profile": style_profile,
        "satsuei_preset": satsuei_preset,
    }


class TestG1ClosedLoopFacade(unittest.TestCase):
    def test_01_kit_version_dynamic_ssot(self) -> None:
        self.assertEqual(af.KIT_VERSION, kit_version.KIT_VERSION)

    def test_02_shot_spec_v119_v123_and_qa_fields_and_extra_forbid(self) -> None:
        # Backward-compatible defaults on minimal ShotSpec
        minimal = anime_dsl.ShotSpec(
            shot_id="sh_min",
            duration_s=1.0,
            primary_actor=anime_dsl.ActorPlacement(actor_id="rama"),
        )
        self.assertIsNone(minimal.satsuei_preset)
        self.assertEqual(minimal.style_profile, "warm_crayon")
        self.assertEqual(minimal.head_yaw_start_deg, 0.0)
        self.assertEqual(minimal.head_yaw_end_deg, 0.0)
        self.assertEqual(minimal.head_pitch_deg, 0.0)
        self.assertIsNone(minimal.actor2_clip)
        self.assertIsNone(minimal.actor2_emotion)
        self.assertEqual(minimal.transition_out, "hard_cut")
        self.assertTrue(minimal.palette_safe_clamp)
        self.assertEqual(minimal.audio_gain_db, 0.0)
        self.assertEqual(minimal.qa_repair_attempt, 0)

        # Full new fields + ShotBeat forwarding
        full = anime_dsl.ShotSpec(
            shot_id="sh_full",
            duration_s=1.5,
            primary_actor=anime_dsl.ActorPlacement(actor_id="rama", xy=(340.0, 588.0)),
            secondary_actor=anime_dsl.ActorPlacement(actor_id="ravana", xy=(900.0, 588.0)),
            satsuei_preset="theatrical_dusk_diffusion",
            style_profile="theatrical_anime",
            head_yaw_start_deg=-12.5,
            head_yaw_end_deg=14.0,
            head_pitch_deg=-4.5,
            actor2_clip="royal_command_point",
            actor2_emotion="fierce",
            transition_out="crossfade_0.35s",
            palette_safe_clamp=False,
            audio_gain_db=-1.5,
            qa_repair_attempt=2,
        )
        scene = anime_dsl.SceneSpec(scene_id="sc_test", env_preset="palace_hall")
        beat = anime_dsl.shot_spec_to_shot_beat(full, scene)

        self.assertEqual(beat.satsuei_preset, "theatrical_dusk_diffusion")
        self.assertAlmostEqual(beat.head_yaw_start_deg, -12.5)
        self.assertAlmostEqual(beat.head_yaw_end_deg, 14.0)
        self.assertAlmostEqual(beat.head_pitch_deg, -4.5)
        self.assertEqual(beat.clip2, "royal_command_point")
        self.assertEqual(beat.emotion2, "fierce")

        # Unknown extra fields must still be rejected (extra="forbid")
        with self.assertRaises(ValidationError):
            anime_dsl.ShotSpec(
                shot_id="sh_bad",
                duration_s=1.0,
                primary_actor=anime_dsl.ActorPlacement(actor_id="rama"),
                unexpected_bogus_field="nope",  # type: ignore[call-arg]
            )

    def test_03_shot_patch_nested_camera_and_qa_fields(self) -> None:
        # Test against a minimal shot_spec where optional fields are NOT pre-populated
        minimal_shot: Dict[str, Any] = {
            "shot_id": "sh_patch_01",
            "duration_s": 1.0,
            "primary_actor": {
                "actor_id": "rama",
                "xy": [360.0, 588.0],
                "screen_side": "left",
                "gaze_dir": 1,
            },
            "camera": {"framing": "MS", "view": "3/4", "axis_side": "A"},
        }
        patch_ops = [
            {"op": "replace", "path": "/camera/zoom_end", "value": 1.22},
            {"op": "replace", "path": "/camera/pan_end_xy", "value": [42.0, -8.0]},
            {"op": "replace", "path": "/camera/handheld_amp_px", "value": 0.4},
            {"op": "replace", "path": "/palette_safe_clamp", "value": True},
            {"op": "replace", "path": "/audio_gain_db", "value": -2.0},
            {"op": "replace", "path": "/qa_repair_attempt", "value": 1},
        ]
        res = af.shot_patch(
            shot_id="sh_patch_01",
            shot_spec=minimal_shot,
            patch_ops=patch_ops,
            scene_spec={"scene_id": "sc_patch", "env_preset": "palace_hall"},
            cache_dir="",
        )
        self.assertTrue(res["ok"], res)
        self.assertTrue(res["cache_changed"])
        self.assertNotEqual(res["old_cache_key"], res["new_cache_key"])
        self.assertTrue(res["validation"]["passed"], res["validation"])
        self.assertEqual(res["validation"]["violations"], [])

        patched = res["patched_shot_spec"]
        self.assertAlmostEqual(patched["camera"]["zoom_end"], 1.22)
        self.assertEqual(patched["camera"]["pan_end_xy"], [42.0, -8.0])
        self.assertAlmostEqual(patched["camera"]["handheld_amp_px"], 0.4)
        self.assertTrue(patched["palette_safe_clamp"])
        self.assertAlmostEqual(patched["audio_gain_db"], -2.0)
        self.assertEqual(patched["qa_repair_attempt"], 1)

    def test_04_shot_inspect_qa_surfaces_tier1_defects_and_forwards_style_profile(self) -> None:
        import cv2
        import numpy as np

        with tempfile.TemporaryDirectory() as tmp:
            # Create a synthetic pure-black static MP4 that triggers Tier-1 defects
            bad_mp4 = Path(tmp) / "pure_black_static.mp4"
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(bad_mp4), fourcc, 12.0, (160, 90))
            black_frame = np.zeros((90, 160, 3), dtype=np.uint8)
            for _ in range(18):
                writer.write(black_frame)
            writer.release()

            qa_warm = af.shot_inspect_qa(
                shot_id="sh_black",
                video_or_frames_path=str(bad_mp4),
                style_profile="warm_crayon",
            )
            self.assertTrue(qa_warm["ok"], qa_warm)
            self.assertEqual(qa_warm["engine"], "autonomous_qa_repair")
            self.assertEqual(qa_warm["style_profile"], "warm_crayon")
            self.assertFalse(qa_warm["passed"], "Pure-black static clip must fail Tier-1 QA")
            self.assertGreater(len(qa_warm["defects"]), 0, "Tier-1 defects must never be silently dropped")
            self.assertEqual(qa_warm["defects"], qa_warm["issues"])

            # Verify style_profile forwarding from shot_spec
            qa_theatrical = af.shot_inspect_qa(
                shot_id="sh_black",
                video_or_frames_path=str(bad_mp4),
                shot_spec={"style_profile": "theatrical_anime"},
            )
            self.assertTrue(qa_theatrical["ok"], qa_theatrical)
            self.assertEqual(qa_theatrical["style_profile"], "theatrical_anime")
            self.assertEqual(qa_theatrical["tier1_qa"]["style_profile"], "theatrical_anime")

    def test_05_end_to_end_closed_loop_two_shot_episode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            cache_dir = str(tmp_dir / ".shot_cache")
            otio_path = str(tmp_dir / "ep_g1_closed_loop.otio")

            scene_ctx: Dict[str, Any] = {
                "scene_id": "sc_g1_loop",
                "env_preset": "palace_hall",
                "color_script": "suryodaya_golden_sunrise",
                "ground_y_px": 588,
                "default_axis_side": "A",
            }
            shot1 = _make_shot_dict("sh_01", duration_s=0.5, actor_id="rama", style_profile="warm_crayon")
            shot2 = _make_shot_dict("sh_02", duration_s=0.5, actor_id="shiva", style_profile="warm_crayon")

            # 1. dry_run=True stays fast metadata-only
            dry1 = af.shot_render(
                shot_id="sh_01",
                shot_spec=shot1,
                scene_spec=scene_ctx,
                cache_dir=cache_dir,
                dry_run=True,
                resolution=(320, 180),
                fps=12,
            )
            self.assertTrue(dry1["ok"], dry1)
            self.assertTrue(dry1["dry_run"])
            self.assertFalse(dry1["cache_hit"])

            # 2. dry_run=False renders real .mp4 clips via EpisodeStudio
            r1 = af.shot_render(
                shot_id="sh_01",
                shot_spec=shot1,
                scene_spec=scene_ctx,
                cache_dir=cache_dir,
                dry_run=False,
                resolution=(320, 180),
                fps=12,
            )
            r2 = af.shot_render(
                shot_id="sh_02",
                shot_spec=shot2,
                scene_spec=scene_ctx,
                cache_dir=cache_dir,
                dry_run=False,
                resolution=(320, 180),
                fps=12,
            )
            for label, res in [("sh_01", r1), ("sh_02", r2)]:
                self.assertTrue(res["ok"], f"{label} failed: {res}")
                self.assertFalse(res["cache_hit"])
                self.assertTrue(res["converted_via_dsl"])
                self.assertIsNotNone(res["media_path"], f"{label} missing media_path: {res}")
                mp4 = Path(res["media_path"])
                self.assertEqual(mp4.suffix.lower(), ".mp4")
                self.assertTrue(mp4.is_file() and mp4.stat().st_size > 1000, f"{label} mp4 invalid: {mp4}")

            # 3. Cache hit returns existing .mp4 instantly
            r1_hit = af.shot_render(
                shot_id="sh_01",
                shot_spec=shot1,
                scene_spec=scene_ctx,
                cache_dir=cache_dir,
                dry_run=False,
                resolution=(320, 180),
                fps=12,
            )
            self.assertTrue(r1_hit["ok"], r1_hit)
            self.assertTrue(r1_hit["cache_hit"])
            self.assertEqual(r1_hit["cache_key"], r1["cache_key"])
            self.assertEqual(r1_hit["media_path"], r1["media_path"])

            # 4. Tier-1 QA inspection on rendered .mp4
            qa1 = af.shot_inspect_qa(
                shot_id="sh_01",
                video_or_frames_path=r1["media_path"],
                shot_spec=shot1,
            )
            self.assertTrue(qa1["ok"], qa1)
            self.assertEqual(qa1["engine"], "autonomous_qa_repair")
            self.assertEqual(qa1["style_profile"], "warm_crayon")
            self.assertIn("defects", qa1)
            self.assertIsInstance(qa1["defects"], list)

            # 5. Build OTIO timeline and execute real master export with web_16lufs -> vod_16lufs
            dlg_wav = _write_tone_wav(tmp_dir / "dlg.wav", 1.0)
            bgm_wav = _write_tone_wav(tmp_dir / "bgm.wav", 1.0)
            tl = af.timeline_build_otio(
                episode_id="ep_g1_closed_loop",
                clips=[
                    {"shot_id": "sh_01", "duration_s": 0.5, "path": r1["media_path"]},
                    {"shot_id": "sh_02", "duration_s": 0.5, "path": r2["media_path"]},
                ],
                transitions=[0.167],
                audio_tracks={
                    "Dialogue": [{"name": "dlg_01", "path": str(dlg_wav), "duration_s": 1.0}],
                    "BGM": [{"name": "bgm_01", "path": str(bgm_wav), "duration_s": 1.0}],
                },
                out_path=otio_path,
                fps=12,
            )
            self.assertTrue(tl["ok"], tl)
            self.assertTrue(Path(otio_path).is_file())

            exp = af.episode_master_export(
                otio_path=otio_path,
                delivery_profile="web_16lufs",
                dry_run=False,
            )
            self.assertTrue(exp["ok"], f"episode_master_export failed: {exp}")
            self.assertFalse(exp["dry_run"])
            master_mp4 = Path(exp["out_mp4"])
            self.assertTrue(master_mp4.is_file() and master_mp4.stat().st_size > 1000, f"Invalid master mp4: {master_mp4}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
