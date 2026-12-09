"""Unit tests for P1.2 Broadcast Audio Mastering Upgrade (Kit v116.0.0)."""

from __future__ import annotations

import math
import os
import sys
import tempfile
import unittest
import warnings
import wave
from pathlib import Path
from unittest import mock

import numpy as np

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import audio_master  # noqa: E402


def _write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray, sr: int = 48000) -> None:
    """Write a 16-bit stereo PCM WAV file from float arrays in [-1, 1]."""
    left_c = np.clip(left, -1.0, 1.0)
    right_c = np.clip(right, -1.0, 1.0)
    interleaved = np.empty(left_c.size * 2, dtype=np.int16)
    interleaved[0::2] = (left_c * 32767.0).astype(np.int16)
    interleaved[1::2] = (right_c * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())


def _synthesize_voice_narration(sr: int = 48000, duration_s: float = 3.0) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize a 3-second 48kHz stereo voice-like narration signal with syllables and low rumble."""
    n = int(sr * duration_s)
    t = np.arange(n, dtype=np.float64) / sr

    # Syllable-like speech envelope (3 phrases with brief breaths)
    env = (
        0.5 * (1.0 + np.sin(2.0 * math.pi * 2.2 * t - math.pi / 2.0))
        * np.where((t > 0.1) & (t < 2.9), 1.0, 0.05)
    )
    # Fundamental + speech formants (160 Hz, 480 Hz, 1120 Hz, 2400 Hz)
    f0 = 155.0 + 18.0 * np.sin(2.0 * math.pi * 1.3 * t)
    phase = 2.0 * math.pi * np.cumsum(f0) / sr
    voice = (
        0.42 * np.sin(phase)
        + 0.28 * np.sin(3.0 * phase)
        + 0.18 * np.sin(7.0 * phase)
        + 0.08 * np.sin(15.0 * phase)
    )
    # Add 40 Hz mic rumble to exercise highpass=f=85
    rumble = 0.06 * np.sin(2.0 * math.pi * 40.0 * t)
    mono = 0.35 * env * voice + rumble
    return mono, mono.copy()


def _synthesize_bgm_drone(sr: int = 48000, duration_s: float = 3.0) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize a 3-second 48kHz stereo tanpura-like BGM drone."""
    n = int(sr * duration_s)
    t = np.arange(n, dtype=np.float64) / sr
    sa = 130.81  # C3
    pa = sa * 1.5
    left = (
        0.22 * np.sin(2.0 * math.pi * sa * t)
        + 0.14 * np.sin(2.0 * math.pi * pa * t + 0.2)
        + 0.08 * np.sin(2.0 * math.pi * (2.0 * sa) * t)
    )
    right = (
        0.22 * np.sin(2.0 * math.pi * sa * t + 0.15)
        + 0.14 * np.sin(2.0 * math.pi * pa * t - 0.2)
        + 0.08 * np.sin(2.0 * math.pi * (2.0 * sa) * t + 0.3)
    )
    return left, right


class TestP12BroadcastAudioMaster(unittest.TestCase):
    """Verify P1.2 broadcast audio mastering upgrades in audio_master.py."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="test_p12_audio_")
        self.tmpdir = Path(self._tmpdir.name)
        self.sr = 48000
        self.duration_s = 3.0

        self.narr_wav = self.tmpdir / "narration_48k.wav"
        narr_l, narr_r = _synthesize_voice_narration(self.sr, self.duration_s)
        _write_stereo_wav(self.narr_wav, narr_l, narr_r, self.sr)

        self.bgm_wav = self.tmpdir / "bgm_drone_48k.wav"
        bgm_l, bgm_r = _synthesize_bgm_drone(self.sr, self.duration_s)
        _write_stereo_wav(self.bgm_wav, bgm_l, bgm_r, self.sr)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_delivery_profiles_definitions(self) -> None:
        self.assertEqual(
            audio_master.DELIVERY_PROFILES["youtube_14lufs"],
            {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        )
        self.assertEqual(
            audio_master.DELIVERY_PROFILES["vod_16lufs"],
            {"target_lufs": -16.0, "true_peak_db": -1.5, "lra": 11.0},
        )
        self.assertEqual(
            audio_master.DELIVERY_PROFILES["broadcast_23lufs"],
            {"target_lufs": -23.0, "true_peak_db": -1.0, "lra": 7.0},
        )

    def test_unknown_delivery_profile_raises(self) -> None:
        out_wav = self.tmpdir / "bad_profile.wav"
        with self.assertRaises(ValueError):
            audio_master.master_episode_audio(
                out_path=str(out_wav),
                narration_path=str(self.narr_wav),
                delivery_profile="invalid_profile",
            )

    def test_youtube_14lufs_master_and_ebur128_measurement(self) -> None:
        out_wav = self.tmpdir / "master_youtube_14lufs.wav"
        report = audio_master.master_episode_audio(
            out_path=str(out_wav),
            narration_path=str(self.narr_wav),
            bgm_path=str(self.bgm_wav),
            delivery_profile="youtube_14lufs",
        )
        self.assertTrue(out_wav.is_file())
        self.assertEqual(report["delivery_profile"], "youtube_14lufs")
        self.assertEqual(report["target_lufs"], -14.0)
        self.assertTrue(report["sidechain_applied"])
        self.assertTrue(report["two_pass_loudnorm"])

        ebur128 = audio_master.measure_loudness_ebur128(out_wav)
        for key in ("input_i", "input_tp", "input_lra", "input_thresh"):
            self.assertIn(key, ebur128)
            self.assertIsInstance(ebur128[key], float)
            self.assertTrue(math.isfinite(ebur128[key]))

        print(
            f"\n[P1.2 youtube_14lufs] input_i={ebur128['input_i']:.2f} LUFS, "
            f"input_tp={ebur128['input_tp']:.2f} dBTP, "
            f"input_lra={ebur128['input_lra']:.2f} LU, "
            f"input_thresh={ebur128['input_thresh']:.2f} LUFS"
        )
        self.assertGreaterEqual(ebur128["input_i"], -14.5)
        self.assertLessEqual(ebur128["input_i"], -13.5)
        self.assertLessEqual(ebur128["input_tp"], -1.0)

    def test_vod_16lufs_and_broadcast_23lufs_profiles(self) -> None:
        for profile_name, expected_lufs, max_tp in (
            ("vod_16lufs", -16.0, -1.0),
            ("broadcast_23lufs", -23.0, -0.8),
        ):
            out_wav = self.tmpdir / f"master_{profile_name}.wav"
            report = audio_master.master_episode_audio(
                out_path=str(out_wav),
                narration_path=str(self.narr_wav),
                bgm_path=str(self.bgm_wav),
                delivery_profile=profile_name,
            )
            self.assertEqual(report["delivery_profile"], profile_name)
            self.assertEqual(report["target_lufs"], expected_lufs)
            ebur128 = audio_master.measure_loudness_ebur128(out_wav)
            print(
                f"\n[P1.2 {profile_name}] input_i={ebur128['input_i']:.2f} LUFS, "
                f"input_tp={ebur128['input_tp']:.2f} dBTP, "
                f"input_lra={ebur128['input_lra']:.2f} LU"
            )
            self.assertGreaterEqual(ebur128["input_i"], expected_lufs - 0.8)
            self.assertLessEqual(ebur128["input_i"], expected_lufs + 0.8)
            self.assertLessEqual(ebur128["input_tp"], max_tp)

    def test_sidechain_and_highpass_filter_graph(self) -> None:
        # Check default _compute_sidechain_params
        thresh, ratio = audio_master._compute_sidechain_params(-12.0)
        self.assertAlmostEqual(thresh, 0.025, places=6)
        self.assertAlmostEqual(ratio, 6.0, places=6)

        # Capture the actual FFmpeg filter_complex passed during premaster
        captured_cmds: list[list[str]] = []
        real_run = audio_master.subprocess.run

        def spy_run(cmd, *args, **kwargs):
            captured_cmds.append(list(cmd))
            return real_run(cmd, *args, **kwargs)

        out_wav = self.tmpdir / "master_filter_check.wav"
        with mock.patch.object(audio_master.subprocess, "run", side_effect=spy_run):
            audio_master.master_episode_audio(
                out_path=str(out_wav),
                narration_path=str(self.narr_wav),
                bgm_path=str(self.bgm_wav),
                delivery_profile="youtube_14lufs",
            )

        premaster_cmd = next(c for c in captured_cmds if "-filter_complex" in c)
        fc = premaster_cmd[premaster_cmd.index("-filter_complex") + 1]
        self.assertIn("highpass=f=85,asplit=2[narr_mix][narr_sc]", fc)
        self.assertIn(
            "sidechaincompress=threshold=0.025:ratio=6:attack=18:release=320:knee=4:makeup=1:detection=rms",
            fc,
        )

    def test_sfx_stem_uses_48khz_default_master_sr(self) -> None:
        captured_sr: list[int] = []
        import sfx_mixer

        real_mix = sfx_mixer.mix_episode_audio

        def spy_mix(*args, **kwargs):
            captured_sr.append(kwargs.get("sr"))
            return real_mix(*args, **kwargs)

        out_wav = self.tmpdir / "master_sfx_48k.wav"
        with mock.patch.object(sfx_mixer, "mix_episode_audio", side_effect=spy_mix):
            report = audio_master.master_episode_audio(
                out_path=str(out_wav),
                narration_path=str(self.narr_wav),
                sfx_cues=[{"time": 0.5, "sfx": "shankha_conch", "gain": 0.7}],
                delivery_profile="youtube_14lufs",
            )
        self.assertEqual(report["sfx_count"], 1)
        self.assertEqual(captured_sr, [audio_master.DEFAULT_MASTER_SR])
        self.assertEqual(captured_sr[0], 48000)

    def test_loudnorm_fallback_warns_and_strict_two_pass_raises(self) -> None:
        empty_stats = {
            "integrated_lufs": None,
            "true_peak_db": None,
            "lra": None,
            "thresh": None,
            "target_offset": None,
        }
        out_warn = self.tmpdir / "master_fallback_warn.wav"
        with mock.patch.object(audio_master, "measure_loudness", return_value=empty_stats):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                report = audio_master.master_episode_audio(
                    out_path=str(out_warn),
                    narration_path=str(self.narr_wav),
                    bgm_path=str(self.bgm_wav),
                    delivery_profile="youtube_14lufs",
                    strict_two_pass=False,
                )
        self.assertFalse(report["two_pass_loudnorm"])
        self.assertTrue(
            any("single-pass loudnorm" in str(w.message) for w in caught),
            f"Expected single-pass fallback warning, got: {[str(w.message) for w in caught]}",
        )

        out_strict = self.tmpdir / "master_fallback_strict.wav"
        with mock.patch.object(audio_master, "measure_loudness", return_value=empty_stats):
            with self.assertRaises(RuntimeError):
                audio_master.master_episode_audio(
                    out_path=str(out_strict),
                    narration_path=str(self.narr_wav),
                    bgm_path=str(self.bgm_wav),
                    delivery_profile="youtube_14lufs",
                    strict_two_pass=True,
                )


if __name__ == "__main__":
    unittest.main()
