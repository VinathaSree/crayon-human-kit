#!/usr/bin/env python3
"""
Kit v134.0.0 Hardening Wave 1 — Builder 4 Strict Verification Suite:
DSL, Agent Facade, Parallel Vector Renderer & Autonomous QA Repair.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import agent_facade
import anime_dsl
import autonomous_qa_repair
import content_cache
import parallel_vector_renderer as pvr


def _make_warm_crayon_animated_mp4(out_path: Path, n_frames: int = 36, fps: int = 24) -> Path:
    """Create a clean animated warm-crayon MP4 (zero pure black/white, smooth motion)."""
    w, h = 320, 180
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, float(fps), (w, h))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open cv2.VideoWriter for {out_path}")
    try:
        for idx in range(n_frames):
            frame = np.empty((h, w, 3), dtype=np.uint8)
            frame[:, :] = (204, 224, 236)
            horizon_y = int(h * 0.68)
            frame[horizon_y:, :] = (132, 168, 196)
            for sx in range(0, w, 24):
                cv2.line(frame, (sx, horizon_y), (sx + 10, h - 1), (116, 150, 178), thickness=2)
            cx = 50 + int(round(idx * 5.5))
            cy = 88 + int(round(10.0 * np.sin(idx * 0.25)))
            cv2.circle(frame, (cx, cy), 26, (68, 102, 198), thickness=-1)
            cv2.circle(frame, (cx, cy), 26, (42, 54, 72), thickness=3)
            writer.write(frame)
    finally:
        writer.release()
    return out_path


def _mux_silent_audio(video_mp4: Path, out_mp4: Path, duration_s: float = 1.5) -> Path:
    """Mux a genuine silent AAC audio stream (anullsrc) into an MP4."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH")
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video_mp4),
        "-f",
        "lavfi",
        "-i",
        f"anullsrc=r=48000:cl=stereo:d={duration_s}",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg silent audio mux failed: {proc.stderr}")
    return out_mp4


class TestV134Wave1DslFacadeQaPvr(unittest.TestCase):
    """Comprehensive verification for Kit v134.0.0 Wave 1 Builder 4 fixes."""

    # ------------------------------------------------------------------
    # 1. anime_dsl.py fixes
    # ------------------------------------------------------------------
    def test_01_dsl_defaults_and_shot_beat_schema_parity(self) -> None:
        # BeatKeyframe default pose_clip
        kf = anime_dsl.BeatKeyframe()
        self.assertEqual(kf.pose_clip, "living_breathing_idle")

        # ActorPlacement default xy=None and center_x_norm=None
        ap = anime_dsl.ActorPlacement(actor_id="shiva")
        self.assertIsNone(ap.xy)
        self.assertIsNone(ap.center_x_norm)

        scene = anime_dsl.SceneSpec(scene_id="sc_v134_01")

        # Empty beats -> living_breathing_idle; unset xy -> (350, 70) / (650, 70)
        shot_default = anime_dsl.ShotSpec(
            shot_id="sh_v134_default",
            duration_s=2.0,
            primary_actor=anime_dsl.ActorPlacement(actor_id="shiva", center_x_norm=0.32),
            secondary_actor=anime_dsl.ActorPlacement(actor_id="parvati", center_x_norm=0.68),
            locomotion_center_travel=False,
            lighting_preset="sunset_rim",
        )
        beat_default = anime_dsl.shot_spec_to_shot_beat(shot_default, scene)
        self.assertEqual(beat_default.clip, "living_breathing_idle")
        self.assertEqual(beat_default.actor_xy, (350, 70))
        self.assertEqual(beat_default.actor2_xy, (650, 70))
        self.assertAlmostEqual(beat_default.actor_center_x_norm, 0.32)
        self.assertAlmostEqual(beat_default.actor2_center_x_norm, 0.68)
        self.assertFalse(beat_default.locomotion_center_travel)

        # ShotSpec-level actor_center_x_norm overrides ActorPlacement.center_x_norm
        shot_override = anime_dsl.ShotSpec(
            shot_id="sh_v134_override",
            duration_s=2.0,
            primary_actor=anime_dsl.ActorPlacement(
                actor_id="arjuna", xy=(210.4, 84.6), center_x_norm=0.25
            ),
            secondary_actor=anime_dsl.ActorPlacement(
                actor_id="karna", xy=(740.2, 79.8), center_x_norm=0.75
            ),
            actor_center_x_norm=0.40,
            actor2_center_x_norm=0.60,
            locomotion_center_travel=True,
            lighting_preset="moonlit_cool",
        )
        beat_override = anime_dsl.shot_spec_to_shot_beat(shot_override, scene)
        self.assertEqual(beat_override.actor_xy, (210, 85))
        self.assertEqual(beat_override.actor2_xy, (740, 80))
        self.assertAlmostEqual(beat_override.actor_center_x_norm, 0.40)
        self.assertAlmostEqual(beat_override.actor2_center_x_norm, 0.60)
        self.assertTrue(beat_override.locomotion_center_travel)

        # Verify lighting_preset forwards cleanly when ShotBeat supports it
        @dataclass
        class _ShotBeatWithLighting:
            shot_id: str
            duration_s: float
            actor: str
            clip: str
            actor_xy: tuple[int, int] = (350, 70)
            actor2_xy: tuple[int, int] = (650, 70)
            actor_center_x_norm: float | None = None
            actor2_center_x_norm: float | None = None
            locomotion_center_travel: bool = True
            lighting_preset: str | None = None

        with mock.patch("episode_studio.ShotBeat", _ShotBeatWithLighting):
            ext = anime_dsl.shot_spec_to_shot_beat(shot_override, scene)
            self.assertEqual(ext.lighting_preset, "moonlit_cool")
            self.assertAlmostEqual(ext.actor_center_x_norm, 0.40)
            self.assertAlmostEqual(ext.actor2_center_x_norm, 0.60)
            self.assertTrue(ext.locomotion_center_travel)

    # ------------------------------------------------------------------
    # 2. agent_facade.py fixes
    # ------------------------------------------------------------------
    def test_02_shot_preview_animatic_top_left_cel_origin_and_1280x720_default(self) -> None:
        shot = anime_dsl.ShotSpec(
            shot_id="sh_animatic_v134",
            duration_s=2.0,
            primary_actor=anime_dsl.ActorPlacement(actor_id="rama", xy=(350.0, 70.0)),
            secondary_actor=anime_dsl.ActorPlacement(actor_id="lakshmana", xy=(650.0, 70.0)),
        )
        with tempfile.TemporaryDirectory() as td:
            res = agent_facade.shot_preview_animatic(
                "sh_animatic_v134",
                shot.model_dump(),
                out_dir=td,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["canvas"], {"width": 1280, "height": 720})
            self.assertTrue(res["bounds_ok"])
            self.assertEqual(res["out_of_bounds_actors"], [])
            self.assertEqual(len(res["actor_bounds"]), 2)

            b0 = res["actor_bounds"][0]
            self.assertEqual(b0["actor_id"], "rama")
            self.assertTrue(b0["in_frame"])
            self.assertEqual(b0["bbox"], [350.0, 70.0, 930.0, 650.0])

            b1 = res["actor_bounds"][1]
            self.assertEqual(b1["actor_id"], "lakshmana")
            self.assertTrue(b1["in_frame"])
            self.assertEqual(b1["bbox"], [650.0, 70.0, 1230.0, 650.0])

            # Also verify ShotSpec with xy=None defaults cleanly to in_frame=True
            shot_none_xy = anime_dsl.ShotSpec(
                shot_id="sh_animatic_none_xy",
                duration_s=1.5,
                primary_actor=anime_dsl.ActorPlacement(actor_id="shiva"),
            )
            res_none = agent_facade.shot_preview_animatic(
                "sh_animatic_none_xy",
                shot_none_xy.model_dump(),
                out_dir=td,
            )
            self.assertTrue(res_none["bounds_ok"])
            self.assertEqual(res_none["out_of_bounds_actors"], [])
            self.assertEqual(res_none["actor_bounds"][0]["bbox"], [350.0, 70.0, 930.0, 650.0])

            # Off-screen actor using top-left cel origin MUST be flagged out_of_bounds
            shot_oob = anime_dsl.ShotSpec(
                shot_id="sh_animatic_oob",
                duration_s=1.5,
                primary_actor=anime_dsl.ActorPlacement(actor_id="offscreen_hero", xy=(900.0, 70.0)),
            )
            res_oob = agent_facade.shot_preview_animatic(
                "sh_animatic_oob",
                shot_oob.model_dump(),
                out_dir=td,
            )
            self.assertFalse(res_oob["bounds_ok"])
            self.assertEqual(res_oob["out_of_bounds_actors"], ["offscreen_hero"])

    def test_03_compute_shot_cache_key_normalizes_default_res_and_fps(self) -> None:
        shot_spec = {
            "shot_id": "sh_norm_01",
            "duration_s": 2.0,
            "primary_actor": {"actor_id": "arjuna"},
        }
        scene_spec = {"scene_id": "sc_norm_01", "env_preset": "kurukshetra_warfield"}

        k_implicit, _ = agent_facade._compute_shot_cache_key("sh_norm_01", shot_spec, scene_spec)
        k_explicit, _ = agent_facade._compute_shot_cache_key(
            "sh_norm_01",
            shot_spec,
            scene_spec,
            resolution=(640, 360),
            fps=12,
        )
        k_res_only, _ = agent_facade._compute_shot_cache_key(
            "sh_norm_01",
            shot_spec,
            scene_spec,
            resolution=(640, 360),
        )
        k_fps_only, _ = agent_facade._compute_shot_cache_key(
            "sh_norm_01",
            shot_spec,
            scene_spec,
            fps=12,
        )
        self.assertEqual(k_implicit, k_explicit)
        self.assertEqual(k_implicit, k_res_only)
        self.assertEqual(k_implicit, k_fps_only)

        # Non-default resolution or fps MUST produce distinct cache keys
        k_hd, _ = agent_facade._compute_shot_cache_key(
            "sh_norm_01",
            shot_spec,
            scene_spec,
            resolution=(1280, 720),
            fps=24,
        )
        self.assertNotEqual(k_implicit, k_hd)

    # ------------------------------------------------------------------
    # 3. parallel_vector_renderer.py fixes
    # ------------------------------------------------------------------
    def test_04_pvr_costume_and_mouth_viseme_forward_and_cache_key(self) -> None:
        self.assertIn("costume", pvr._WORKER_FORWARD_KEYS)
        self.assertIn("mouth_viseme", pvr._WORKER_FORWARD_KEYS)

        base_spec = {
            "actor": "arjuna",
            "view": "3/4",
            "emotion": "determined",
            "width": 540,
            "height": 540,
        }
        k_base = pvr.compute_frame_cache_key(base_spec)
        k_cost1 = pvr.compute_frame_cache_key({**base_spec, "costume": "royal_armour"})
        k_cost2 = pvr.compute_frame_cache_key({**base_spec, "costume": "vanavasa_dhoti"})
        self.assertEqual(len({k_base, k_cost1, k_cost2}), 3)

        k_vis1 = pvr.compute_frame_cache_key({**base_spec, "mouth_viseme": "AA"})
        k_vis2 = pvr.compute_frame_cache_key({**base_spec, "mouth_viseme": "OO"})
        self.assertEqual(len({k_base, k_vis1, k_vis2}), 3)

    def test_05_pvr_disk_eviction_removes_sock_json_sidecars(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cdir = Path(td)
            # Create 4 .npy files (200 bytes each) with matching .sock.json sidecars
            # and staggered mtimes so oldest are evicted first
            for i in range(4):
                npy_p = cdir / f"frame_{i:02d}.npy"
                sock_p = cdir / f"frame_{i:02d}.sock.json"
                npy_p.write_bytes(b"\x00" * 200)
                sock_p.write_text('{"hand_R": [10.0, 20.0]}', encoding="utf-8")
                ts = 1_700_000_000 + i * 10
                os.utime(npy_p, (ts, ts))
                os.utime(sock_p, (ts, ts))

            # Set limit to 500 bytes (target = 400 bytes -> 2 oldest .npy + .sock.json evicted)
            with mock.patch.object(pvr, "_DISK_CACHE_MAX_BYTES", 500):
                pvr._enforce_disk_cache_limit(str(cdir))

            remaining_npy = sorted(p.stem for p in cdir.glob("*.npy"))
            remaining_sock = sorted(p.name.removesuffix(".sock.json") for p in cdir.glob("*.sock.json"))
            self.assertEqual(remaining_npy, ["frame_02", "frame_03"])
            self.assertEqual(remaining_sock, ["frame_02", "frame_03"])

    def test_06_pvr_sock_cache_get_normalizes_json_lists_to_float_tuples(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pvr.reset_frame_cache_stats(clear_memory=True)
            sockets_in = {
                "hand_R": (12, 34.5),
                "foot_L": (100.25, 480.75),
                "nested": {"pivot": (5, 6)},
                "tag": "hero",
            }
            pvr._sock_cache_put("sock_rt_key", sockets_in, td)

            # Force disk read by clearing in-memory cache
            pvr.reset_frame_cache_stats(clear_memory=True)
            loaded = pvr._sock_cache_get("sock_rt_key", td)
            self.assertIsNotNone(loaded)
            self.assertIsInstance(loaded["hand_R"], tuple)
            self.assertEqual(loaded["hand_R"], (12.0, 34.5))
            self.assertTrue(all(isinstance(v, float) for v in loaded["hand_R"]))
            self.assertIsInstance(loaded["foot_L"], tuple)
            self.assertEqual(loaded["foot_L"], (100.25, 480.75))
            self.assertIsInstance(loaded["nested"]["pivot"], tuple)
            self.assertEqual(loaded["nested"]["pivot"], (5.0, 6.0))
            self.assertEqual(loaded["tag"], "hero")

    # ------------------------------------------------------------------
    # 4. autonomous_qa_repair.py fixes
    # ------------------------------------------------------------------
    def test_07_tier1_qa_passes_on_real_silent_audio_mp4(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            raw_mp4 = _make_warm_crayon_animated_mp4(td_path / "anim_no_audio.mp4")
            silent_mp4 = _mux_silent_audio(raw_mp4, td_path / "anim_silent_audio.mp4")

            report = autonomous_qa_repair.run_tier1_qa(silent_mp4, style_profile="warm_crayon")
            self.assertTrue(report["passed"], f"Expected PASS on silent MP4, got: {report['defects']}")
            self.assertEqual(report["defects"], [])
            self.assertTrue(report["metrics"]["has_audio"])
            self.assertIsNone(report["metrics"]["audio_input_tp"])
            self.assertIsNone(report["metrics"]["audio_input_i"])

    def test_08_qa_repair_loop_threads_mode_resolution_fps_for_cache_invalidation(self) -> None:
        shot_spec = {
            "shot_id": "sh_hd_repair_01",
            "duration_s": 1.5,
            "primary_actor": {"actor_id": "arjuna"},
            "camera": {"framing": "MS", "view": "3/4", "handheld_amp_px": 6.0},
        }
        scene_spec = {"scene_id": "sc_hd_repair_01", "env_preset": "kurukshetra_warfield"}
        hd_res = (1280, 720)
        hd_fps = 24
        hd_mode = "hybrid_sakuga"

        with tempfile.TemporaryDirectory() as td:
            cache_obj = content_cache.ShotContentCache(td)
            expected_old_key, _ = agent_facade._compute_shot_cache_key(
                "sh_hd_repair_01",
                shot_spec,
                scene_spec,
                mode=hd_mode,
                resolution=hd_res,
                fps=hd_fps,
            )
            seed_mp4 = Path(td) / "hd_seed.mp4"
            seed_mp4.write_bytes(b"hd_mp4_bytes")
            cache_obj.put("shot_render", expected_old_key, seed_mp4, meta={"shot_id": "sh_hd_repair_01"})
            self.assertIsNotNone(cache_obj.get("shot_render", expected_old_key))

            def _fake_render(spec: dict, attempt: int) -> Path:
                return seed_mp4

            def _fake_qa(path: str | Path, spec: dict) -> dict:
                if float(spec["camera"]["handheld_amp_px"]) > 2.0:
                    return {
                        "passed": False,
                        "tier": 1,
                        "defects": [
                            {
                                "code": "EXCESSIVE_JITTER_DETECTED",
                                "suggested_patch_ops": [
                                    {"op": "replace", "path": "/camera/handheld_amp_px", "value": 1.0}
                                ],
                            }
                        ],
                    }
                return {"passed": True, "tier": 1, "defects": []}

            result = autonomous_qa_repair.run_autonomous_qa_repair_loop(
                "sh_hd_repair_01",
                shot_spec,
                scene_spec,
                render_fn=_fake_render,
                qa_fn=_fake_qa,
                max_retries=3,
                cache_dir=td,
                mode=hd_mode,
                resolution=hd_res,
                fps=hd_fps,
            )
            self.assertEqual(result["status"], "PASSED")
            self.assertEqual(result["attempts"], 2)
            self.assertEqual(result["history"][0]["cache_key"], expected_old_key)
            self.assertEqual(result["history"][0]["old_cache_key"], expected_old_key)
            self.assertTrue(result["history"][0]["cache_invalidated"])
            self.assertTrue(len(result["history"][0]["invalidated_files"]) >= 1)
            # Confirm HD cache entry was actually removed from ShotContentCache
            self.assertIsNone(cache_obj.get("shot_render", expected_old_key))


if __name__ == "__main__":
    unittest.main(verbosity=2)
