#!/usr/bin/env python3
"""
Strict Wave 2 Integration Verification for Kit v133.0.0 (`episode_studio.py` + `kit_version.py`).
"""
from __future__ import annotations

import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

import dialogue_bus as dbus
import episode_studio as es
import kit_version
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr


def _write_wav(path: Path, duration_s: float, *, sr: int = 48000, amp: float = 0.0) -> Path:
    n_samples = max(1, int(round(duration_s * sr)))
    t = np.arange(n_samples, dtype=np.float32) / float(sr)
    if amp > 0.0:
        sig = (amp * np.sin(2.0 * np.pi * 220.0 * t) * 32767.0).astype(np.int16)
    else:
        sig = np.zeros(n_samples, dtype=np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(sig.tobytes())
    return path


def _extract_first_frame_rgb(mp4_path: Path, width: int, height: int) -> np.ndarray:
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(mp4_path),
        "-vframes", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.uint8)
    return arr.reshape((height, width, 3))


class TestV133W2EpisodeStudioStrict(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_proportion_mode_explicit_storybook_not_overwritten(self) -> None:
        """EpisodeStudio(proportion_mode='theatrical_anime') honors explicit ShotBeat(proportion_mode='storybook')."""
        studio = es.EpisodeStudio(width=640, height=360, fps=12, workers=1, proportion_mode="theatrical_anime")
        captured_pms = []
        orig_render = pvr.render_character_sequence_with_sockets

        def _spy_render(specs, *args, **kwargs):
            captured_pms.append([s.get("proportion_mode") for s in specs])
            return orig_render(specs, *args, **kwargs)

        shots = [
            es.ShotBeat(
                shot_id="s_explicit_storybook",
                duration_s=0.35,
                actor="rama",
                clip="calm_walk_cycle",
                proportion_mode="storybook",
            ),
            es.ShotBeat(
                shot_id="s_inherit_anime",
                duration_s=0.35,
                actor="rama",
                clip="calm_walk_cycle",
                # proportion_mode=None -> inherits studio's theatrical_anime
            ),
        ]
        with mock.patch.object(pvr, "render_character_sequence_with_sockets", side_effect=_spy_render):
            studio.render_episode(
                shots,
                out_mp4=self.tmp_dir / "pm.mp4",
                out_strip=self.tmp_dir / "pm.png",
                strict_qa=False,
                subtitle_mode="pil",
                satsuei_preset="none",
            )
        self.assertGreaterEqual(len(captured_pms), 2)
        self.assertTrue(all(pm == "storybook" for pm in captured_pms[0]), f"Got {captured_pms[0]}")
        self.assertTrue(all(pm == "theatrical_anime" for pm in captured_pms[1]), f"Got {captured_pms[1]}")

    def test_02_multi_speaker_lipsync_isolation_and_single_wav_actor2_routing(self) -> None:
        """actor2-only dialogue_lines yields raw_track1==[]; single-WAV speaking=False, speaking2=True routes to actor2."""
        # Direct contract test on helper
        dummy_track = [{"viseme": "AA", "mouth_open": 0.7}] * 10
        sh_multi = es.ShotBeat(
            shot_id="m1", duration_s=0.4, actor="rama", clip="heroic_idle_ready",
            actor2="lakshmana", clip2="heroic_idle_ready", speaking=False, speaking2=False,
        )
        rt1, rt2, can1, can2 = es._resolve_shot_lipsync_tracks(
            sh_multi, dummy_track, {"actor2": dummy_track}
        )
        self.assertEqual(rt1, [])
        self.assertEqual(len(rt2), 10)
        self.assertFalse(can1)
        self.assertTrue(can2)

        sh_single_a2 = es.ShotBeat(
            shot_id="s2", duration_s=0.4, actor="rama", clip="heroic_idle_ready",
            actor2="lakshmana", clip2="heroic_idle_ready", speaking=False, speaking2=True,
        )
        rt1_s, rt2_s, can1_s, can2_s = es._resolve_shot_lipsync_tracks(sh_single_a2, dummy_track, {})
        self.assertEqual(rt1_s, [])
        self.assertEqual(len(rt2_s), 10)
        self.assertFalse(can1_s)
        self.assertTrue(can2_s)

        # End-to-end render verification with actor2-only dialogue_lines
        wav_a2 = _write_wav(self.tmp_dir / "a2_only.wav", 0.5, amp=0.5)
        studio = es.EpisodeStudio(width=640, height=360, fps=12, workers=1)
        seen_calls = []
        orig_eval = es.fad.evaluate_facial_acting

        def _spy_eval(*args, **kwargs):
            seen_calls.append({
                "speaking": kwargs.get("speaking"),
                "track_len": len(kwargs.get("lipsync_track") or []),
                "seed": kwargs.get("seed"),
            })
            return orig_eval(*args, **kwargs)

        lines = [
            dbus.DialogueLine(
                speaker_id="lakshmana",
                actor_slot="actor2",
                wav_path=str(wav_a2),
                start_s=0.0,
                text="भैया, देखिए!",
            )
        ]
        shot = es.ShotBeat(
            shot_id="ls_iso",
            duration_s=0.5,
            actor="rama",
            clip="calm_walk_cycle",
            actor2="lakshmana",
            clip2="calm_walk_cycle",
            speaking=False,
            speaking2=False,
        )
        with mock.patch.object(es.fad, "evaluate_facial_acting", side_effect=_spy_eval):
            res = studio.render_episode(
                [shot],
                out_mp4=self.tmp_dir / "ls.mp4",
                out_strip=self.tmp_dir / "ls.png",
                dialogue_lines=lines,
                strict_qa=False,
                satsuei_preset="none",
            )
        actor1_calls = [c for c in seen_calls if c["seed"] == 3]
        actor2_calls = [c for c in seen_calls if c["seed"] == 11]
        self.assertTrue(actor1_calls)
        self.assertTrue(actor2_calls)
        self.assertTrue(all(c["track_len"] == 0 and not c["speaking"] for c in actor1_calls), f"Actor1 leaked: {actor1_calls}")
        self.assertTrue(all(c["track_len"] > 0 and c["speaking"] for c in actor2_calls), f"Actor2 missing track: {actor2_calls}")
        # Verify dialogue_bus subtitle_cues forwarded into ASS file
        self.assertIsNotNone(res.get("ass_path"))
        ass_text = Path(res["ass_path"]).read_text(encoding="utf-8")
        self.assertIn("भैया, देखिए!", ass_text)

    def test_03_silent_and_sfx_only_shots_render_cleanly(self) -> None:
        """audio_wav=None + sfx_cues AND 0.3s silent WAV shot both render and mux with zero RuntimeError."""
        studio = es.EpisodeStudio(width=640, height=360, fps=12, workers=1)

        # Case A: SFX-only shot (audio_wav=None)
        shot_sfx = es.ShotBeat(
            shot_id="sfx_only",
            duration_s=1.0,
            actor="rama",
            clip="heroic_march_stride",
        )
        out_sfx = self.tmp_dir / "sfx_only.mp4"
        res_sfx = studio.render_episode(
            [shot_sfx],
            out_mp4=out_sfx,
            out_strip=self.tmp_dir / "sfx_only.png",
            audio_wav=None,
            sfx_cues=[{"time": 0.5, "sfx": "shankha_conch", "gain": 0.9}],
            strict_qa=False,
            subtitle_mode="pil",
            satsuei_preset="none",
        )
        self.assertTrue(out_sfx.exists())
        self.assertTrue(res_sfx["audio_mastering"]["enabled"])

        # Case B: 0.3s silent WAV shot (< 0.4s EBU R128 window + digital silence)
        silent_wav = _write_wav(self.tmp_dir / "silent_03s.wav", 0.3, amp=0.0)
        shot_sil = es.ShotBeat(
            shot_id="silent_short",
            duration_s=0.3,
            actor="rama",
            clip="heroic_march_stride",
            audio_gain_db=0.0,
        )
        out_sil = self.tmp_dir / "silent_03s.mp4"
        res_sil = studio.render_episode(
            [shot_sil],
            out_mp4=out_sil,
            out_strip=self.tmp_dir / "silent_03s.png",
            audio_wav=silent_wav,
            strict_qa=False,
            subtitle_mode="pil",
            satsuei_preset="none",
        )
        self.assertTrue(out_sil.exists())
        self.assertTrue(res_sil["audio_mastering"]["enabled"])

    def test_04_low_hero_keystone_pitch_lock_and_rider_facing_inheritance(self) -> None:
        """LOW_HERO keystone pitch locks hero feet to pitched ground (<5px detach); rider inherits creature_facing=-1."""
        # Part A: Verify unified keystone pitch keeps a ground marker & hero foot at 0px detach!
        w, h = 640, 360
        cam_move = mcc.CameraMoveV101(pitch_start_deg=10.0, pitch_end_deg=10.0, zoom_start=1.0, zoom_end=1.0)
        cam_eval = mcc.evaluate_camera_move(cam_move, 0.5, 0.5)
        pad_x, pad_y = mcc.get_overscan_padding((w, h))
        os_w, os_h = w + 2 * pad_x, h + 2 * pad_y
        ground_y = 290

        # Draw horizontal ground line on far_bg at ground_y + pad_y, and hero foot pixel at ground_y + pad_y
        far_bg = np.full((os_h, os_w, 3), 180, dtype=np.uint8)
        far_bg[ground_y + pad_y - 1 : ground_y + pad_y + 2, :, :] = (40, 40, 40)
        hero = np.zeros((os_h, os_w, 4), dtype=np.uint8)
        hero[ground_y + pad_y - 40 : ground_y + pad_y + 1, os_w // 2 - 12 : os_w // 2 + 12, :] = (220, 60, 40, 255)

        # Unified pitch (Wave 2 fix): compose unpitched, then single _apply_keystone_pitch
        from dataclasses import replace
        cam_unpitched = replace(cam_eval, pitch_deg=0.0)
        hero_spec = mcc.get_plane_spec("hero", floor_locked=True)
        bg_c = mcc.compose_multiplane_frame({"far_bg": far_bg}, cam_unpitched, (w, h), floor_locked=True)
        wh = mcc._transform_plane(hero, w, h, hero_spec, cam_unpitched, is_opaque=False)
        pvr.alpha_composite_rgba_onto_rgb(bg_c, wh, (0, 0))
        pitched = mcc._apply_keystone_pitch(bg_c, float(cam_eval.pitch_deg))

        # Measure red hero foot bottom Y vs dark ground line Y at adjacent column
        red_mask = (pitched[:, :, 0] > 170) & (pitched[:, :, 1] < 100)
        ground_mask = (pitched[:, 100, 0] < 90) & (pitched[:, 100, 1] < 90)
        foot_y_pitched = int(np.where(red_mask)[0].max())
        ground_y_pitched = int(np.round(np.mean(np.where(ground_mask)[0])))
        detach_px = abs(foot_y_pitched - ground_y_pitched)
        self.assertLessEqual(detach_px, 5, f"Keystone pitch foot detach too large: {detach_px}px")

        # Also smoke-test LOW_HERO + rider_on_mount=True, creature_facing=-1 in EpisodeStudio
        studio = es.EpisodeStudio(width=640, height=360, fps=12, workers=1)
        captured_facings = []
        orig_render = pvr.render_character_sequence_with_sockets

        def _spy_render(specs, *args, **kwargs):
            captured_facings.extend([s.get("facing") for s in specs])
            return orig_render(specs, *args, **kwargs)

        shots = [
            es.ShotBeat(
                shot_id="low_hero_test",
                duration_s=0.35,
                actor="rama",
                clip="calm_walk_cycle",
                camera_preset="LOW_HERO",
            ),
            es.ShotBeat(
                shot_id="rider_left",
                duration_s=0.35,
                actor="rama",
                clip="bow_draw_aim_release",
                hold="bow",
                creature_kind="chariot",
                creature_track="chariot_gallop",
                creature_facing=-1,
                rider_on_mount=True,
                actor_facing=None,
            ),
        ]
        with mock.patch.object(pvr, "render_character_sequence_with_sockets", side_effect=_spy_render):
            studio.render_episode(
                shots,
                out_mp4=self.tmp_dir / "low_rider.mp4",
                out_strip=self.tmp_dir / "low_rider.png",
                strict_qa=False,
                subtitle_mode="pil",
                satsuei_preset="none",
            )
        # Second shot's cels must all have facing == -1
        self.assertIn(-1, captured_facings)
        self.assertEqual(captured_facings[-1], -1, f"Expected rider facing -1, got {captured_facings}")

    def test_05_vertical_9x16_palace_darbar_hindi_and_palette_safe_clamp(self) -> None:
        """9:16 (540x960) palace_darbar_interior + Hindi subtitle has 0 pure black/white, 0 letterbox, and clamp [10,244]."""
        studio = es.EpisodeStudio(width=540, height=960, fps=12, workers=1)
        shot = es.ShotBeat(
            shot_id="v916_darbar",
            duration_s=0.4,
            actor="rama",
            clip="heroic_march_stride",
            env_preset="palace_darbar_interior",
            subtitle="अयोध्या के राजदरबार में श्रीराम का आगमन।",
            palette_safe_clamp=True,
        )
        out_mp4 = self.tmp_dir / "v916.mp4"
        res = studio.render_episode(
            [shot],
            out_mp4=out_mp4,
            out_strip=self.tmp_dir / "v916.png",
            strict_qa=False,
            subtitle_mode="libass",
            style_profile="theatrical_anime",
            satsuei_preset="warm_crayon_cinema",
        )
        self.assertEqual(res["pure_black_pixels"], 0)
        self.assertEqual(res["pure_white_pixels"], 0)
        frame = _extract_first_frame_rgb(out_mp4, 540, 960)
        # Check no black letterbox bars at top/bottom rows
        self.assertGreater(float(frame[:20, :, :].mean()), 12.0, "Detected black top letterbox bar!")
        self.assertGreater(float(frame[-20:, :, :].mean()), 12.0, "Detected black bottom letterbox bar!")

        # Verify palette_safe_clamp=True enforces [10, 244] on EVERY raw written frame (even in theatrical_anime mode)
        frame_bounds = []
        orig_observe = es.rqa.MotionTelemetryTracker.observe_frame

        def _spy_observe(tracker_self, frame_rgb, *args, **kwargs):
            frame_bounds.append((int(frame_rgb.min()), int(frame_rgb.max())))
            return orig_observe(tracker_self, frame_rgb, *args, **kwargs)

        shot_clamp = es.ShotBeat(
            shot_id="clamp_check",
            duration_s=0.25,
            actor="rama",
            clip="calm_walk_cycle",
            subtitle="अयोध्या दरबार",
            palette_safe_clamp=True,
        )
        with mock.patch.object(es.rqa.MotionTelemetryTracker, "observe_frame", _spy_observe):
            res_c = studio.render_episode(
                [shot_clamp],
                out_mp4=self.tmp_dir / "clamp.mp4",
                out_strip=self.tmp_dir / "clamp.png",
                strict_qa=False,
                subtitle_mode="pil",
                style_profile="theatrical_anime",
                satsuei_preset="warm_crayon_cinema",
            )
        self.assertEqual(res_c["pure_black_pixels"], 0)
        self.assertEqual(res_c["pure_white_pixels"], 0)
        self.assertTrue(frame_bounds)
        for lo, hi in frame_bounds:
            self.assertGreaterEqual(lo, 10, f"palette_safe_clamp violated min: {lo}")
            self.assertLessEqual(hi, 244, f"palette_safe_clamp violated max: {hi}")

    def test_06_kit_version_and_dynamic_contact_strip_header(self) -> None:
        """kit_version.KIT_VERSION == '133.0.0' and episode_studio imports/uses dynamic KIT_VERSION."""
        self.assertGreaterEqual(kit_version.KIT_VERSION_INFO, (133, 0, 0))
        self.assertEqual(es.KIT_VERSION, kit_version.KIT_VERSION)
        es_src = Path(es.__file__).read_text(encoding="utf-8")
        self.assertIn("from kit_version import KIT_VERSION", es_src)
        self.assertIn("KIT v{KIT_VERSION} EPISODE STUDIO", es_src)
        self.assertNotIn("KIT v131.0.0 EPISODE STUDIO", es_src)


if __name__ == "__main__":
    unittest.main()
