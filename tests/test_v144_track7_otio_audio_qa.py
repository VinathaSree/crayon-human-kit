"""Unit & integration tests for Kit v144.0.0 Track 7A:
OTIO Multi-Clip Xfade Zero-Drift, Audio Mastering & QA Repair Hardening.
"""

from __future__ import annotations

import math
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import cv2
import numpy as np

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import audio_master  # noqa: E402
import autonomous_qa_repair  # noqa: E402
import otio_timeline  # noqa: E402


def _make_color_clip(path: Path, color: str, duration_s: float, fps: int) -> Path:
    """Create a tiny H.264 color clip at the requested fps and exact duration."""
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c={color}:s=160x90:r={fps}:d={duration_s:.6f}",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(fps),
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to create clip {path}: {proc.stderr}")
    return path


def _write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray, sr: int = 48000) -> Path:
    left_c = np.clip(left, -1.0, 1.0)
    right_c = np.clip(right, -1.0, 1.0)
    interleaved = np.empty(left_c.size * 2, dtype=np.int16)
    interleaved[0::2] = np.round(left_c * 32767.0).astype(np.int16)
    interleaved[1::2] = np.round(right_c * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())
    return path


def _synthesize_voice(duration_s: float, sr: int = 48000, amp: float = 0.28) -> tuple[np.ndarray, np.ndarray]:
    n = int(round(sr * duration_s))
    t = np.arange(n, dtype=np.float64) / float(sr)
    env = 0.5 * (1.0 + np.sin(2.0 * math.pi * 2.2 * t - math.pi / 2.0))
    f0 = 160.0 + 15.0 * np.sin(2.0 * math.pi * 1.4 * t)
    phase = 2.0 * math.pi * np.cumsum(f0) / float(sr)
    sig = amp * env * (
        0.48 * np.sin(phase)
        + 0.30 * np.sin(3.0 * phase)
        + 0.16 * np.sin(6.0 * phase)
    )
    return sig, sig.copy()


def _make_animated_warm_crayon_mp4(
    out_mp4: Path,
    *,
    audio_wav: Path | None = None,
    duration_s: float = 1.5,
    fps: int = 24,
    width: int = 160,
    height: int = 90,
) -> Path:
    """Create a smooth warm-crayon animated MP4 (no freeze, no jitter, no clipping)."""
    n_frames = int(round(duration_s * fps))
    raw_mp4 = out_mp4.with_suffix(".raw.mp4")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(raw_mp4), fourcc, float(fps), (width, height))
    try:
        yy, xx = np.mgrid[0:height, 0:width]
        for fi in range(n_frames):
            cx = 28.0 + (width - 56.0) * (fi / max(1, n_frames - 1))
            cy = height * 0.5 + 8.0 * math.sin(2.0 * math.pi * fi / max(1, n_frames))
            frame = np.full((height, width, 3), (185, 206, 224), dtype=np.uint8)  # warm parchment BGR
            dist = np.hypot(xx - cx, yy - cy)
            mask = dist <= 18.0
            frame[mask] = (62, 118, 198)  # warm saffron circle BGR
            # Ensure strictly inside [10, 244]
            frame = np.clip(frame, 16, 238).astype(np.uint8)
            writer.write(frame)
    finally:
        writer.release()

    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(raw_mp4),
    ]
    if audio_wav is not None:
        cmd.extend(["-i", str(audio_wav), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"])
    else:
        cmd.extend(["-an"])
    cmd.extend(["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(out_mp4)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    raw_mp4.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to encode test MP4 {out_mp4}: {proc.stderr}")
    return out_mp4


class TestV144Track7OtioAudioQa(unittest.TestCase):
    """Comprehensive verification for Track 7A fixes."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="v144_track7_")
        self.tmp = Path(self._tmpdir.name)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    # ------------------------------------------------------------------
    # 1. Mixed hard_cut + xfade across 12 / 24 / 30 / 60 fps (0.0 ms drift)
    # ------------------------------------------------------------------
    def test_1_mixed_hard_cut_and_xfade_zero_drift_multi_fps(self) -> None:
        sequences = [
            ("xfade_hardcut_wipeleft", ["fade", "hard_cut", "wipeleft", "fade"]),
            ("hardcut_xfade_fade", ["hard_cut", "fade", "fade", "fade"]),
        ]
        colors = ["0xC87A32", "0x5E8C61", "0x4B6B94", "0x9B5B78"]

        for fps in (12, 24, 30, 60):
            clips_base = [
                _make_color_clip(self.tmp / f"c{i}_{fps}fps.mp4", colors[i], duration_s=1.5, fps=fps)
                for i in range(4)
            ]
            for seq_name, tr_list in sequences:
                with self.subTest(fps=fps, sequence=seq_name):
                    clip_specs = [
                        {"path": str(clips_base[i]), "duration_s": 1.5, "transition_out": tr_list[i]}
                        for i in range(4)
                    ]

                    # Verify build_ffmpeg_master_filtergraph includes fps & settb on [v{i}] and after concat
                    fg = otio_timeline.build_ffmpeg_master_filtergraph(
                        video_clips=clip_specs,
                        transitions_s=[0.25 if tr != "hard_cut" else 0.0 for tr in tr_list[:-1]],
                        fps=float(fps),
                    )
                    vfg = fg["video_filtergraph"]
                    self.assertIn(f"concat=n=2:v=1:a=0,fps={fps},settb=1/{fps}", vfg)
                    for i in range(4):
                        self.assertIn(f"[{i}:v]fps={fps},settb=1/{fps}", vfg)

                    # Execute actual FFmpeg export
                    out_mp4 = self.tmp / f"out_{seq_name}_{fps}fps.mp4"
                    res = otio_timeline.execute_xfade_master_export(
                        video_clips=clip_specs,
                        out_mp4=out_mp4,
                        transitions_s=[0.25 if tr != "hard_cut" else 0.0 for tr in tr_list[:-1]],
                        fps=fps,
                    )
                    self.assertTrue(out_mp4.is_file())
                    self.assertEqual(res["expected_duration_s"], 6.0)
                    self.assertLessEqual(
                        res["drift_s"],
                        0.001,
                        f"{seq_name}@{fps}fps drifted by {res['drift_s']*1000:.2f} ms",
                    )

    # ------------------------------------------------------------------
    # 2. Dialogue-only export, short dialogue + long BGM, BGM-only overrun
    # ------------------------------------------------------------------
    def test_2_otio_dialogue_only_and_av_sync_drift_clamping(self) -> None:
        c0 = _make_color_clip(self.tmp / "v0.mp4", "0xC87A32", duration_s=2.0, fps=24)
        c1 = _make_color_clip(self.tmp / "v1.mp4", "0x4B6B94", duration_s=2.0, fps=24)
        clips_4s = [
            {"path": str(c0), "duration_s": 2.0, "transition_out": "fade"},
            {"path": str(c1), "duration_s": 2.0, "transition_out": "fade"},
        ]

        # 2a. Dialogue-only export (no BGM, no SFX) — must not crash in Pass 2
        dial_2s = _write_stereo_wav(self.tmp / "dial_2s.wav", *_synthesize_voice(2.0))
        out_dial = self.tmp / "out_dialogue_only.mp4"
        res_dial = otio_timeline.execute_xfade_master_export(
            video_clips=clips_4s,
            out_mp4=out_dial,
            dialogue_wavs=[{"path": str(dial_2s), "start_s": 0.0}],
            bgm_wav=None,
            sfx_wav=None,
            transitions_s=[0.25],
            fps=24,
        )
        self.assertTrue(out_dial.is_file())
        self.assertIsNotNone(res_dial["actual_audio_duration_s"])
        av_drift_dial_ms = abs(res_dial["actual_audio_duration_s"] - res_dial["actual_video_duration_s"]) * 1000.0
        self.assertLess(av_drift_dial_ms, 50.0, f"Dialogue-only AV drift {av_drift_dial_ms:.1f} ms >= 50 ms")

        # 2b. Short dialogue (2s) + long BGM (6s) on 6s video — BGM must NOT be truncated at 2s
        c2 = _make_color_clip(self.tmp / "v2.mp4", "0x5E8C61", duration_s=2.0, fps=24)
        clips_6s = [
            {"path": str(c0), "duration_s": 2.0, "transition_out": "fade"},
            {"path": str(c1), "duration_s": 2.0, "transition_out": "hard_cut"},
            {"path": str(c2), "duration_s": 2.0, "transition_out": "fade"},
        ]
        bgm_6s = Path(audio_master.generate_ambient_bed("tanpura_drone", 6.0, str(self.tmp / "bgm_6s.wav"), sr=48000))
        out_short_dial = self.tmp / "out_short_dial_long_bgm.mp4"
        res_sd = otio_timeline.execute_xfade_master_export(
            video_clips=clips_6s,
            out_mp4=out_short_dial,
            dialogue_wavs=[{"path": str(dial_2s), "start_s": 0.0}],
            bgm_wav=str(bgm_6s),
            transitions_s=[0.25, 0.0],
            fps=24,
        )
        self.assertTrue(out_short_dial.is_file())
        self.assertIsNotNone(res_sd["actual_audio_duration_s"])
        av_drift_sd_ms = abs(res_sd["actual_audio_duration_s"] - res_sd["actual_video_duration_s"]) * 1000.0
        self.assertLess(av_drift_sd_ms, 50.0, f"Short-dialogue + long-BGM AV drift {av_drift_sd_ms:.1f} ms >= 50 ms")

        # 2c. BGM-only overrun (6s BGM on 4s video) — audio must be trimmed to 4s
        out_bgm_over = self.tmp / "out_bgm_overrun.mp4"
        res_bo = otio_timeline.execute_xfade_master_export(
            video_clips=clips_4s,
            out_mp4=out_bgm_over,
            dialogue_wavs=[],
            bgm_wav=str(bgm_6s),
            transitions_s=[0.25],
            fps=24,
        )
        self.assertTrue(out_bgm_over.is_file())
        self.assertIsNotNone(res_bo["actual_audio_duration_s"])
        av_drift_bo_ms = abs(res_bo["actual_audio_duration_s"] - res_bo["actual_video_duration_s"]) * 1000.0
        self.assertLess(av_drift_bo_ms, 50.0, f"BGM-only overrun AV drift {av_drift_bo_ms:.1f} ms >= 50 ms")

    # ------------------------------------------------------------------
    # 3. audio_master hardening: negative gains + transient-heavy thunder SFX
    # ------------------------------------------------------------------
    def test_3_audio_master_negative_gains_and_thunder_sfx_loudnorm(self) -> None:
        narr_wav = _write_stereo_wav(self.tmp / "narr_4s.wav", *_synthesize_voice(4.0, amp=0.25))
        bgm_wav = Path(audio_master.generate_ambient_bed("war_drum_pulse", 4.0, str(self.tmp / "bgm_4s.wav"), sr=48000))

        # 3a. Negative linear gains must raise ValueError
        for kw in (
            {"narration_gain": -0.5},
            {"bgm_gain": -0.1},
            {"sfx_gain": -1.0},
        ):
            with self.subTest(negative_gain=kw):
                with self.assertRaises(ValueError):
                    audio_master.master_episode_audio(
                        out_path=str(self.tmp / "bad_gain.wav"),
                        narration_path=str(narr_wav),
                        bgm_path=str(bgm_wav),
                        **kw,
                    )

        # 3b. Transient-heavy voice + BGM + impact_thunder_thump must land in [-14.5, -13.5] LUFS, TP <= -1.0
        out_master = self.tmp / "master_thunder.wav"
        report = audio_master.master_episode_audio(
            out_path=str(out_master),
            narration_path=str(narr_wav),
            bgm_path=str(bgm_wav),
            sfx_cues=[
                {"time": 0.5, "sfx": "impact_thunder_thump", "gain": 1.0},
                {"time": 2.0, "sfx": "impact_thunder_thump", "gain": 1.0},
            ],
            sfx_gain=1.0,
            delivery_profile="youtube_14lufs",
        )
        self.assertTrue(out_master.is_file())
        ebur = audio_master.measure_loudness_ebur128(out_master)
        self.assertGreaterEqual(
            ebur["input_i"],
            -14.5,
            f"Transient-heavy mix undershot LUFS: {ebur['input_i']:.2f} < -14.5",
        )
        self.assertLessEqual(
            ebur["input_i"],
            -13.5,
            f"Transient-heavy mix overshot LUFS: {ebur['input_i']:.2f} > -13.5",
        )
        self.assertLessEqual(
            ebur["input_tp"],
            -1.0,
            f"Transient-heavy mix true peak exceeded -1.0 dBTP: {ebur['input_tp']:.2f}",
        )
        self.assertTrue(report["two_pass_loudnorm"])

    # ------------------------------------------------------------------
    # 4. autonomous_qa_repair.run_tier1_qa EBU R128 loudness bounds
    # ------------------------------------------------------------------
    def test_4_tier1_qa_loudness_bounds_and_silent_no_audio_pass(self) -> None:
        sr = 48000
        dur = 1.5
        n = int(sr * dur)
        t = np.arange(n, dtype=np.float64) / float(sr)

        # 4a. Too-quiet clip (~ -46 LUFS) -> AUDIO_TOO_QUIET
        quiet_sig = 0.005 * np.sin(2.0 * math.pi * 440.0 * t)
        quiet_wav = _write_stereo_wav(self.tmp / "quiet.wav", quiet_sig, quiet_sig, sr=sr)
        quiet_mp4 = _make_animated_warm_crayon_mp4(self.tmp / "quiet.mp4", audio_wav=quiet_wav, duration_s=dur)
        qa_quiet = autonomous_qa_repair.run_tier1_qa(quiet_mp4)
        quiet_codes = {d["code"] for d in qa_quiet["defects"]}
        self.assertFalse(qa_quiet["passed"])
        self.assertIn("AUDIO_TOO_QUIET", quiet_codes, f"Expected AUDIO_TOO_QUIET, got {qa_quiet}")
        self.assertLess(qa_quiet["metrics"]["audio_input_i"], -28.0)

        # 4b. Brickwalled overcompressed clip (~ -1 LUFS) -> AUDIO_OVERCOMPRESSED_LOUD
        brick_sig = 0.92 * np.sign(np.sin(2.0 * math.pi * 440.0 * t))
        brick_wav = _write_stereo_wav(self.tmp / "brick.wav", brick_sig, brick_sig, sr=sr)
        brick_mp4 = _make_animated_warm_crayon_mp4(self.tmp / "brick.mp4", audio_wav=brick_wav, duration_s=dur)
        qa_brick = autonomous_qa_repair.run_tier1_qa(brick_mp4)
        brick_codes = {d["code"] for d in qa_brick["defects"]}
        self.assertFalse(qa_brick["passed"])
        self.assertIn("AUDIO_OVERCOMPRESSED_LOUD", brick_codes, f"Expected AUDIO_OVERCOMPRESSED_LOUD, got {qa_brick}")
        self.assertGreater(qa_brick["metrics"]["audio_input_i"], -6.0)

        # 4c. Valid -14 LUFS mastered clip -> PASS
        raw_voice = _write_stereo_wav(self.tmp / "v_valid.wav", *_synthesize_voice(dur))
        valid_wav = self.tmp / "valid_14lufs.wav"
        audio_master.master_episode_audio(
            out_path=str(valid_wav),
            narration_path=str(raw_voice),
            delivery_profile="youtube_14lufs",
        )
        valid_mp4 = _make_animated_warm_crayon_mp4(self.tmp / "valid.mp4", audio_wav=valid_wav, duration_s=dur)
        qa_valid = autonomous_qa_repair.run_tier1_qa(valid_mp4)
        self.assertTrue(qa_valid["passed"], f"Valid -14 LUFS clip failed QA: {qa_valid}")

        # 4d. Silent-audio clip (audio_input_i is None) -> PASS
        zeros = np.zeros(n, dtype=np.float64)
        silent_wav = _write_stereo_wav(self.tmp / "silent.wav", zeros, zeros, sr=sr)
        silent_mp4 = _make_animated_warm_crayon_mp4(self.tmp / "silent.mp4", audio_wav=silent_wav, duration_s=dur)
        qa_silent = autonomous_qa_repair.run_tier1_qa(silent_mp4)
        self.assertTrue(qa_silent["passed"], f"Silent-audio clip failed QA: {qa_silent}")
        self.assertIsNone(qa_silent["metrics"]["audio_input_i"])

        # 4e. No-audio clip -> PASS
        no_audio_mp4 = _make_animated_warm_crayon_mp4(self.tmp / "no_audio.mp4", audio_wav=None, duration_s=dur)
        qa_no_audio = autonomous_qa_repair.run_tier1_qa(no_audio_mp4)
        self.assertTrue(qa_no_audio["passed"], f"No-audio clip failed QA: {qa_no_audio}")
        self.assertFalse(qa_no_audio["metrics"]["has_audio"])


if __name__ == "__main__":
    unittest.main()
