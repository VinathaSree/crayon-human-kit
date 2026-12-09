"""Unit tests for P2.2 Multi-Character Dialogue Bus (Kit v120.0.0)."""

from __future__ import annotations

import math
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import audio_master  # noqa: E402
import dialogue_bus  # noqa: E402


def _write_pcm16_wav(path: Path, samples: np.ndarray, sr: int = 48000) -> None:
    """Write mono (N,) or stereo (N, 2) float samples in [-1, 1] to 16-bit PCM WAV."""
    arr = np.asarray(samples, dtype=np.float64)
    clipped = np.clip(arr, -1.0, 1.0)
    if clipped.ndim == 1:
        channels = 1
        pcm = np.round(clipped * 32767.0).astype("<i2")
    elif clipped.ndim == 2 and clipped.shape[1] == 2:
        channels = 2
        pcm = np.round(clipped * 32767.0).astype("<i2").reshape(-1)
    else:
        raise ValueError(f"Unsupported sample array shape: {arr.shape}")

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm.tobytes())


def _read_stereo_wav(path: Path) -> tuple[np.ndarray, int, int, int]:
    """Return (samples_float_Nx2, sample_rate, nchannels, sampwidth)."""
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch)
    return data, sr, nch, sw


def _window_rms(samples: np.ndarray, sr: int, start_s: float, end_s: float) -> float:
    """Compute RMS energy of a stereo or mono float buffer in [start_s, end_s]."""
    i0 = max(0, int(round(start_s * sr)))
    i1 = min(samples.shape[0], int(round(end_s * sr)))
    seg = samples[i0:i1]
    return float(np.sqrt(np.mean(seg * seg)))


def _synthesize_character_voice(
    sr: int,
    duration_s: float,
    base_f0: float,
    amplitude: float = 0.38,
) -> np.ndarray:
    """Synthesize a distinct voice-like harmonic signal with smooth fade edges."""
    n = int(round(sr * duration_s))
    t = np.arange(n, dtype=np.float64) / float(sr)
    f0 = base_f0 + 14.0 * np.sin(2.0 * math.pi * 2.5 * t)
    phase = 2.0 * math.pi * np.cumsum(f0) / float(sr)
    voice = (
        0.48 * np.sin(phase)
        + 0.28 * np.sin(2.0 * phase)
        + 0.16 * np.sin(3.0 * phase)
        + 0.08 * np.sin(5.0 * phase)
    )
    # Smooth 20ms fade-in/out to prevent clicks while keeping 0.2-1.0s energetic
    fade_n = max(1, int(round(0.02 * sr)))
    env = np.ones(n, dtype=np.float64)
    env[:fade_n] = np.linspace(0.0, 1.0, fade_n)
    env[-fade_n:] = np.linspace(1.0, 0.0, fade_n)
    return amplitude * env * voice


def _synthesize_bgm_drone(sr: int, duration_s: float) -> np.ndarray:
    """Synthesize a stereo tanpura-like BGM drone."""
    n = int(round(sr * duration_s))
    t = np.arange(n, dtype=np.float64) / float(sr)
    sa = 130.81  # C3
    pa = sa * 1.5
    left = (
        0.20 * np.sin(2.0 * math.pi * sa * t)
        + 0.12 * np.sin(2.0 * math.pi * pa * t + 0.2)
        + 0.07 * np.sin(2.0 * math.pi * (2.0 * sa) * t)
    )
    right = (
        0.20 * np.sin(2.0 * math.pi * sa * t + 0.15)
        + 0.12 * np.sin(2.0 * math.pi * pa * t - 0.2)
        + 0.07 * np.sin(2.0 * math.pi * (2.0 * sa) * t + 0.3)
    )
    return np.column_stack([left, right])


class TestP22DialogueBus(unittest.TestCase):
    """Verify multi-character dialogue bus mixing, timings, cues, and audio_master chaining."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="test_p22_dialogue_")
        self.tmpdir = Path(self._tmpdir.name)
        self.sr = 48000

        # Synthesize actor1 (1.2s, deeper baritone voice, mono 24kHz to also exercise resampling/upmix)
        self.actor1_wav = self.tmpdir / "actor1_shiva.wav"
        actor1_sig = _synthesize_character_voice(sr=24000, duration_s=1.2, base_f0=135.0)
        _write_pcm16_wav(self.actor1_wav, actor1_sig, sr=24000)

        # Synthesize actor2 (1.2s, brighter soprano voice, stereo 48kHz)
        self.actor2_wav = self.tmpdir / "actor2_parvati.wav"
        actor2_mono = _synthesize_character_voice(sr=48000, duration_s=1.2, base_f0=245.0)
        _write_pcm16_wav(
            self.actor2_wav,
            np.column_stack([actor2_mono, actor2_mono]),
            sr=48000,
        )

        # Synthesize 3.2s stereo BGM drone
        self.bgm_wav = self.tmpdir / "bgm_drone_3p2s.wav"
        bgm_sig = _synthesize_bgm_drone(sr=48000, duration_s=3.2)
        _write_pcm16_wav(self.bgm_wav, bgm_sig, sr=48000)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_probe_wav_duration_s_exact_and_missing(self) -> None:
        self.assertAlmostEqual(dialogue_bus.probe_wav_duration_s(self.actor1_wav), 1.2, places=4)
        self.assertAlmostEqual(dialogue_bus.probe_wav_duration_s(self.actor2_wav), 1.2, places=4)
        self.assertAlmostEqual(dialogue_bus.probe_wav_duration_s(self.bgm_wav), 3.2, places=4)

        with self.assertRaises(FileNotFoundError):
            dialogue_bus.probe_wav_duration_s(self.tmpdir / "does_not_exist.wav")

    def test_mix_dialogue_bus_missing_wav_raises_file_not_found(self) -> None:
        out_wav = self.tmpdir / "missing_fail.wav"
        with self.assertRaises(FileNotFoundError):
            dialogue_bus.mix_dialogue_bus(
                [
                    dialogue_bus.DialogueLine(
                        speaker_id="shiva",
                        actor_slot="actor1",
                        text="Missing stem",
                        start_s=0.0,
                        wav_path=None,
                    )
                ],
                out_wav,
            )

        with self.assertRaises(FileNotFoundError):
            dialogue_bus.mix_dialogue_bus(
                [
                    {
                        "speaker_id": "parvati",
                        "actor_slot": "actor2",
                        "text": "Nonexistent stem",
                        "start_s": 0.0,
                        "wav_path": str(self.tmpdir / "ghost.wav"),
                    }
                ],
                out_wav,
            )

    def test_mix_two_characters_rms_timings_cues_and_mastering_chain(self) -> None:
        out_bus_wav = self.tmpdir / "dialogue_bus_3p2s.wav"
        line1 = dialogue_bus.DialogueLine(
            speaker_id="shiva",
            actor_slot="actor1",
            text="Listen carefully, Devi.",
            start_s=0.0,
            wav_path=str(self.actor1_wav),
            language="en",
            emotion="calm",
            gain=1.0,
        )
        # Pass second line as a dict to verify dict normalization
        line2 = {
            "speaker_id": "parvati",
            "actor_slot": "actor2",
            "text": "I hear the cosmos resonate.",
            "start_s": 1.6,
            "wav_path": str(self.actor2_wav),
            "language": "en",
            "emotion": "warm",
            "gain": 1.0,
        }

        result = dialogue_bus.mix_dialogue_bus(
            [line1, line2],
            out_bus_wav,
            total_duration_s=3.2,
            sr=48000,
        )

        # 1. Verify output WAV format: 48 kHz 16-bit stereo, ~3.2s
        self.assertTrue(out_bus_wav.is_file())
        self.assertEqual(result["out_wav"], str(out_bus_wav.resolve()))
        self.assertEqual(result["sr"], 48000)
        self.assertAlmostEqual(result["total_duration_s"], 3.2, delta=0.02)

        samples, sr, nch, sw = _read_stereo_wav(out_bus_wav)
        self.assertEqual(sr, 48000)
        self.assertEqual(nch, 2)
        self.assertEqual(sw, 2)
        self.assertAlmostEqual(samples.shape[0] / float(sr), 3.2, delta=0.02)

        # 2. Verify RMS energy across actor1 window, inter-line pause, and actor2 window
        rms_actor1 = _window_rms(samples, sr, 0.2, 1.0)
        rms_pause = _window_rms(samples, sr, 1.3, 1.5)
        rms_actor2 = _window_rms(samples, sr, 1.8, 2.6)

        self.assertGreater(rms_actor1, 0.10, f"Expected high actor1 RMS, got {rms_actor1}")
        self.assertLess(rms_pause, 1e-4, f"Expected near-zero pause RMS, got {rms_pause}")
        self.assertGreater(rms_actor2, 0.10, f"Expected high actor2 RMS, got {rms_actor2}")

        # 3. Verify line_timings and exact subtitle_cues
        timings = result["line_timings"]
        self.assertEqual(len(timings), 2)
        self.assertEqual(timings[0]["speaker_id"], "shiva")
        self.assertEqual(timings[0]["actor_slot"], "actor1")
        self.assertAlmostEqual(timings[0]["start_s"], 0.0, places=4)
        self.assertAlmostEqual(timings[0]["end_s"], 1.2, places=4)
        self.assertAlmostEqual(timings[0]["duration_s"], 1.2, places=4)
        self.assertEqual(timings[0]["wav_path"], str(self.actor1_wav.resolve()))
        self.assertEqual(timings[0]["text"], "Listen carefully, Devi.")

        self.assertEqual(timings[1]["speaker_id"], "parvati")
        self.assertEqual(timings[1]["actor_slot"], "actor2")
        self.assertAlmostEqual(timings[1]["start_s"], 1.6, places=4)
        self.assertAlmostEqual(timings[1]["end_s"], 2.8, places=4)
        self.assertAlmostEqual(timings[1]["duration_s"], 1.2, places=4)
        self.assertEqual(timings[1]["wav_path"], str(self.actor2_wav.resolve()))
        self.assertEqual(timings[1]["text"], "I hear the cosmos resonate.")

        cues = result["subtitle_cues"]
        self.assertEqual(len(cues), 2)
        self.assertAlmostEqual(cues[0][0], 0.0, places=4)
        self.assertAlmostEqual(cues[0][1], 1.2, places=4)
        self.assertEqual(cues[0][2], "Listen carefully, Devi.")
        self.assertAlmostEqual(cues[1][0], 1.6, places=4)
        self.assertAlmostEqual(cues[1][1], 2.8, places=4)
        self.assertEqual(cues[1][2], "I hear the cosmos resonate.")

        # 4. Chain out_wav + bgm_wav into audio_master.master_episode_audio (youtube_14lufs)
        master_wav = self.tmpdir / "episode_master_youtube_14lufs.wav"
        report = audio_master.master_episode_audio(
            out_path=str(master_wav),
            narration_path=str(out_bus_wav),
            bgm_path=str(self.bgm_wav),
            delivery_profile="youtube_14lufs",
        )
        self.assertTrue(master_wav.is_file())
        self.assertEqual(report["delivery_profile"], "youtube_14lufs")
        self.assertTrue(report["sidechain_applied"])
        self.assertTrue(report["two_pass_loudnorm"])

        ebur128 = audio_master.measure_loudness_ebur128(master_wav)
        self.assertGreaterEqual(
            ebur128["input_i"],
            -14.5,
            f"Expected input_i >= -14.5 LUFS, got {ebur128['input_i']:.2f}",
        )
        self.assertLessEqual(
            ebur128["input_i"],
            -13.5,
            f"Expected input_i <= -13.5 LUFS, got {ebur128['input_i']:.2f}",
        )


if __name__ == "__main__":
    unittest.main()
