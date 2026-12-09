#!/usr/bin/env python3
"""Unit tests for P2.3: Executable Zero-Drift xfade/tpad Editorial Assembly & Two-Pass Loudnorm."""

from __future__ import annotations

import json
import math
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import agent_facade as af  # noqa: E402
import otio_timeline  # noqa: E402


def _make_color_clip(out_mp4: Path, hex_color: str, duration_s: float = 1.5, fps: int = 24) -> Path:
    """Generate a real 24fps H.264 MP4 clip with a distinct warm-crayon color via FFmpeg."""
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c={hex_color}:s=320x180:r={fps}:d={duration_s}",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(fps),
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to generate test clip {out_mp4}: {proc.stderr}")
    return out_mp4


def _make_stereo_wav(
    out_wav: Path,
    duration_s: float = 4.5,
    sample_rate: int = 48000,
    freqs_hz: tuple[float, ...] = (220.0, 440.0, 880.0),
    amplitude: float = 0.14,
) -> Path:
    """Generate a deterministic stereo 48kHz 16-bit PCM WAV with speech/music-range harmonics."""
    num_frames = int(round(duration_s * sample_rate))
    n_harm = len(freqs_hz)
    buf = bytearray()
    for i in range(num_frames):
        t = i / float(sample_rate)
        # Gentle syllable-like amplitude modulation above 85Hz highpass
        env = 0.75 + 0.25 * math.sin(2.0 * math.pi * 2.5 * t)
        val_l = 0.0
        val_r = 0.0
        for h_idx, freq in enumerate(freqs_hz):
            weight = 1.0 / (h_idx + 1)
            val_l += weight * math.sin(2.0 * math.pi * freq * t)
            val_r += weight * math.sin(2.0 * math.pi * freq * t + 0.15)
        scale = amplitude * env / max(1.0, sum(1.0 / (k + 1) for k in range(n_harm)))
        s_l = max(-32767, min(32767, int(round(val_l * scale * 32767.0))))
        s_r = max(-32767, min(32767, int(round(val_r * scale * 32767.0))))
        buf.extend(struct.pack("<hh", s_l, s_r))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return out_wav


class TestP23XfadeAssembly(unittest.TestCase):
    def test_otio_episode_master_export_zero_drift_and_loudnorm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)

            # 1. Generate 3 real 1.5s 24fps warm-crayon MP4 clips
            clip_specs = [
                ("shot_01", "0xD9822B", 1.5),  # warm ochre
                ("shot_02", "0xC84B31", 1.5),  # vermilion terracotta
                ("shot_03", "0xE9C46A", 1.5),  # sandalwood cream
            ]
            clips = []
            for shot_id, color_hex, dur_s in clip_specs:
                clip_path = _make_color_clip(tmp_dir / f"{shot_id}.mp4", color_hex, dur_s, fps=24)
                clips.append({"shot_id": shot_id, "path": str(clip_path), "duration_s": dur_s})

            # 2. Generate 4.5s stereo 48kHz voice WAV + BGM WAV
            voice_wav = _make_stereo_wav(
                tmp_dir / "voice_4p5s.wav",
                duration_s=4.5,
                sample_rate=48000,
                freqs_hz=(196.0, 392.0, 784.0, 1176.0),
                amplitude=0.16,
            )
            bgm_wav = _make_stereo_wav(
                tmp_dir / "bgm_4p5s.wav",
                duration_s=4.5,
                sample_rate=48000,
                freqs_hz=(146.83, 220.0, 293.66),
                amplitude=0.08,
            )

            # 3. Build .otio timeline via otio_timeline.write_otio(...) with 0.35s dissolves
            otio_doc = otio_timeline.build_otio_timeline(
                episode_id="p23_zero_drift_test",
                clips=clips,
                transitions=[0.35, 0.35],
                audio_tracks={
                    "Dialogue": [
                        {"name": "voice_main", "path": str(voice_wav), "duration_s": 4.5}
                    ],
                    "BGM": [
                        {"name": "bgm_main", "path": str(bgm_wav), "duration_s": 4.5}
                    ],
                },
                fps=24.0,
            )
            otio_path = tmp_dir / "p23_zero_drift_test.otio"
            otio_timeline.write_otio(otio_doc, otio_path)
            self.assertTrue(otio_path.is_file())

            # 4. Execute episode_master_export(..., dry_run=False) through agent_facade.py
            res = af.episode_master_export(
                otio_path=str(otio_path),
                delivery_profile="youtube_14lufs",
                dry_run=False,
            )
            self.assertTrue(res.get("ok"), f"episode_master_export failed: {res}")
            self.assertFalse(res.get("dry_run"))

            out_mp4 = Path(res["out_mp4"])
            self.assertTrue(out_mp4.is_file(), f"Output MP4 missing: {out_mp4}")
            self.assertGreater(out_mp4.stat().st_size, 0, "Output MP4 is empty")

            # 5. Zero-drift duration check: 3 * 1.5s = 4.5s, <= 0.05s (~1 frame at 24fps)
            expected_s = res["expected_duration_s"]
            actual_v_s = res["actual_video_duration_s"]
            actual_a_s = res["actual_audio_duration_s"]
            self.assertAlmostEqual(expected_s, 4.5, places=3)
            self.assertLessEqual(
                abs(actual_v_s - expected_s),
                0.05,
                f"Video drift exceeded 0.05s: actual={actual_v_s}, expected={expected_s}",
            )
            self.assertLessEqual(res["drift_s"], 0.05)
            self.assertIsNotNone(actual_a_s)
            self.assertLessEqual(abs(actual_a_s - expected_s), 0.15)

            # 6. Two-pass EBU R128 loudness check: -14.5 <= input_i <= -13.5 LUFS
            loudness = res["audio_loudness"]
            self.assertTrue(loudness.get("two_pass_linear"), loudness)
            input_i = loudness.get("input_i")
            self.assertIsNotNone(input_i, f"Missing measured input_i: {loudness}")
            self.assertGreaterEqual(
                input_i,
                -14.5,
                f"Integrated loudness too quiet: {input_i} LUFS ({loudness})",
            )
            self.assertLessEqual(
                input_i,
                -13.5,
                f"Integrated loudness too loud: {input_i} LUFS ({loudness})",
            )

    def test_direct_execute_xfade_master_export_video_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            c1 = _make_color_clip(tmp_dir / "c1.mp4", "0xD9822B", 1.5, fps=24)
            c2 = _make_color_clip(tmp_dir / "c2.mp4", "0xC84B31", 1.5, fps=24)
            out_mp4 = tmp_dir / "video_only.mp4"

            res = otio_timeline.execute_xfade_master_export(
                video_clips=[
                    {"path": str(c1), "duration_s": 1.5},
                    {"path": str(c2), "duration_s": 1.5},
                ],
                out_mp4=out_mp4,
                transitions_s=[0.35],
                transition_name="fade",
                fps=24,
            )
            self.assertTrue(out_mp4.is_file())
            self.assertGreater(out_mp4.stat().st_size, 0)
            self.assertAlmostEqual(res["expected_duration_s"], 3.0, places=3)
            self.assertLessEqual(abs(res["actual_video_duration_s"] - res["expected_duration_s"]), 0.05)
            self.assertIsNone(res["actual_audio_duration_s"])
            self.assertEqual(res["audio_loudness"], {})

    def test_facade_tools_schema_within_budget(self) -> None:
        schema_bytes = len(json.dumps(af.TOOLS_SCHEMA, ensure_ascii=False).encode("utf-8"))
        self.assertEqual(len(af.TOOLS_SCHEMA), 12)
        self.assertLessEqual(schema_bytes / 3.8, 4000.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
