#!/usr/bin/env python3
"""
tests/test_p22_kuchipaku.py — P2.2 Framing-Aware 3-Shape Japanese Kuchipaku &
Multi-Speaker Lip-Sync tests for facial_acting_director.py (Kit v120.0.0).
"""
from __future__ import annotations

import math
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

import facial_acting_director as fad


def _write_speech_wav(
    path: Path,
    duration_s: float,
    *,
    sr: int = 16000,
    carrier_hz: float = 240.0,
    mod_hz: float = 4.5,
) -> Path:
    """Synthesize a deterministic speech-like amplitude-modulated 16-bit mono WAV."""
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float32) / float(sr)
    # Modulate envelope between 0.05 and 0.95 to span closed, half_open, and wide_open
    env = 0.50 + 0.45 * np.sin(2.0 * math.pi * mod_hz * t)
    sig = env * (
        0.70 * np.sin(2.0 * math.pi * carrier_hz * t)
        + 0.30 * np.sin(2.0 * math.pi * (carrier_hz * 2.7) * t)
    )
    pcm = np.clip(sig * 28000.0, -32767, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return path


class TestP22Kuchipaku(unittest.TestCase):
    def test_kuchipaku_map_schema(self) -> None:
        self.assertEqual(set(fad.KUCHIPAKU_MAP.keys()), {"closed", "half_open", "wide_open"})
        self.assertEqual(fad.KUCHIPAKU_MAP["closed"], {"viseme": "rest", "mouth_open": 0.0})
        self.assertEqual(fad.KUCHIPAKU_MAP["half_open"], {"viseme": "oh", "mouth_open": 0.45})
        self.assertEqual(fad.KUCHIPAKU_MAP["wide_open"], {"viseme": "ah", "mouth_open": 0.90})

    def test_ws_quantization_three_shapes_and_on3s_hold(self) -> None:
        raw_track = [
            {"viseme": "rest", "mouth_open": 0.02},
            {"viseme": "mm", "mouth_open": 0.10},
            {"viseme": "rest", "mouth_open": 0.00},
            {"viseme": "ee", "mouth_open": 0.25},
            {"viseme": "oh", "mouth_open": 0.40},
            {"viseme": "fv", "mouth_open": 0.22},
            {"viseme": "oh", "mouth_open": 0.48},
            {"viseme": "ah", "mouth_open": 0.78},
            {"viseme": "ee", "mouth_open": 0.30},
            {"viseme": "rest", "mouth_open": 0.01},
            {"viseme": "rest", "mouth_open": 0.03},
            {"viseme": "rest", "mouth_open": 0.00},
        ]
        q = fad.quantize_kuchipaku_track(raw_track, framing="WS")
        self.assertEqual(len(q), len(raw_track))

        valid_pairs = {("rest", 0.0), ("oh", 0.45), ("ah", 0.90)}
        for frame in q:
            self.assertIn(frame["kuchipaku_state"], ("closed", "half_open", "wide_open"))
            self.assertIn((frame["viseme"], frame["mouth_open"]), valid_pairs)
            expected = fad.KUCHIPAKU_MAP[frame["kuchipaku_state"]]
            self.assertEqual(frame["viseme"], expected["viseme"])
            self.assertEqual(frame["mouth_open"], expected["mouth_open"])

        # Authentic on-3s cadence hold: each 3-frame block must be 100% identical
        for start in range(0, len(q), 3):
            block = q[start : start + 3]
            for f in block[1:]:
                self.assertEqual(f["kuchipaku_state"], block[0]["kuchipaku_state"])
                self.assertEqual(f["viseme"], block[0]["viseme"])
                self.assertEqual(f["mouth_open"], block[0]["mouth_open"])

        # Verify all 3 states were exercised across the 4 blocks
        self.assertEqual(
            [q[0]["kuchipaku_state"], q[3]["kuchipaku_state"], q[6]["kuchipaku_state"], q[9]["kuchipaku_state"]],
            ["closed", "half_open", "wide_open", "closed"],
        )

    def test_ms_quantization_three_shapes_and_on2s_hold(self) -> None:
        raw_track = [
            {"viseme": "rest", "mouth_open": 0.0},
            {"viseme": "rest", "mouth_open": 0.05},
            {"viseme": "ee", "mouth_open": 0.28},
            {"viseme": "fv", "mouth_open": 0.20},
            {"viseme": "ah", "mouth_open": 0.85},
            {"viseme": "oh", "mouth_open": 0.35},
            {"viseme": "mm", "mouth_open": 0.12},
            {"viseme": "rest", "mouth_open": 0.02},
        ]
        q = fad.quantize_kuchipaku_track(raw_track, framing="MS")
        self.assertEqual(len(q), len(raw_track))

        valid_pairs = {("rest", 0.0), ("oh", 0.45), ("ah", 0.90)}
        for frame in q:
            self.assertIn(frame["kuchipaku_state"], ("closed", "half_open", "wide_open"))
            self.assertIn((frame["viseme"], frame["mouth_open"]), valid_pairs)

        # Authentic on-2s cadence hold: each 2-frame block must be 100% identical
        for start in range(0, len(q), 2):
            self.assertEqual(q[start]["kuchipaku_state"], q[start + 1]["kuchipaku_state"])
            self.assertEqual(q[start]["viseme"], q[start + 1]["viseme"])
            self.assertEqual(q[start]["mouth_open"], q[start + 1]["mouth_open"])

        self.assertEqual(
            [q[0]["kuchipaku_state"], q[2]["kuchipaku_state"], q[4]["kuchipaku_state"], q[6]["kuchipaku_state"]],
            ["closed", "half_open", "wide_open", "closed"],
        )

    def test_cu_and_ecu_preserve_expanded_visemes_and_continuous_mouth_open(self) -> None:
        raw_track = [
            {"viseme": "rest", "mouth_open": 0.02},
            {"viseme": "mm", "mouth_open": 0.16},
            {"viseme": "fv", "mouth_open": 0.21},
            {"viseme": "ee", "mouth_open": 0.29},
            {"viseme": "oh", "mouth_open": 0.43},
            {"viseme": "ah", "mouth_open": 0.77},
        ]
        for framing in ("CU", "ECU"):
            q = fad.quantize_kuchipaku_track(raw_track, framing=framing)
            self.assertEqual(len(q), 6)
            self.assertEqual(
                [f["viseme"] for f in q],
                ["rest", "mm", "fv", "ee", "oh", "ah"],
            )
            self.assertEqual(
                [f["mouth_open"] for f in q],
                [0.02, 0.16, 0.21, 0.29, 0.43, 0.77],
            )
            # Telemetry kuchipaku_state must still be populated
            self.assertEqual(
                [f["kuchipaku_state"] for f in q],
                ["closed", "half_open", "half_open", "half_open", "half_open", "wide_open"],
            )

    def test_build_kuchipaku_track_from_wav_and_backward_compat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = _write_speech_wav(Path(tmp) / "line.wav", duration_s=1.2)
            legacy = fad.build_lipsync_track(wav_path, fps=24)
            self.assertGreater(len(legacy), 20)
            self.assertIsInstance(legacy[0], tuple)

            ws_track = fad.build_kuchipaku_track(wav_path, fps=24, framing="WS")
            ms_track = fad.build_kuchipaku_track(wav_path, fps=24, framing="MS")
            cu_track = fad.build_kuchipaku_track(wav_path, fps=24, framing="CU")

            self.assertEqual(len(ws_track), len(legacy))
            self.assertEqual(len(ms_track), len(legacy))
            self.assertEqual(len(cu_track), len(legacy))

            # WS/MS strictly 3-shape
            for tr in (ws_track, ms_track):
                self.assertTrue(set(f["viseme"] for f in tr).issubset({"rest", "oh", "ah"}))
                self.assertTrue(set(f["mouth_open"] for f in tr).issubset({0.0, 0.45, 0.90}))

            # CU preserves continuous mouth_open values beyond the 3 discrete constants
            cu_opens = {f["mouth_open"] for f in cu_track}
            self.assertTrue(len(cu_opens - {0.0, 0.45, 0.90}) > 0)

            # evaluate_facial_acting works with both legacy tuple track and new dict track
            st_legacy = fad.evaluate_facial_acting(0.4, speaking=True, lipsync_track=legacy, fps=24)
            st_kuchi = fad.evaluate_facial_acting(0.4, speaking=True, lipsync_track=ms_track, fps=24)
            self.assertIsInstance(st_legacy, fad.FacialActingState)
            self.assertIsInstance(st_kuchi, fad.FacialActingState)

    def test_two_speaker_isolated_lipsync_tracks(self) -> None:
        fps = 24
        total_duration_s = 3.0
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            wav1 = _write_speech_wav(tmp_dir / "actor1.wav", duration_s=1.4, carrier_hz=210.0, mod_hz=5.0)
            wav2 = _write_speech_wav(tmp_dir / "actor2.wav", duration_s=1.4, carrier_hz=310.0, mod_hz=4.0)

            tracks = fad.build_multi_speaker_lipsync_tracks(
                [
                    {"actor_slot": "actor1", "start_s": 0.0, "wav_path": wav1, "framing": "MS"},
                    {"actor_slot": "actor2", "start_s": 1.6, "wav_path": wav2, "framing": "MS"},
                ],
                total_duration_s=total_duration_s,
                fps=fps,
                framing="MS",
            )

            expected_frames = int(round(total_duration_s * fps))
            self.assertEqual(set(tracks.keys()), {"actor1", "actor2"})
            self.assertEqual(len(tracks["actor1"]), expected_frames)
            self.assertEqual(len(tracks["actor2"]), expected_frames)

            # Window 1: 0.2s - 1.2s -> actor1 active, actor2 100% closed
            f_start_1 = int(round(0.2 * fps))
            f_end_1 = int(round(1.2 * fps))
            a1_win1 = tracks["actor1"][f_start_1 : f_end_1 + 1]
            a2_win1 = tracks["actor2"][f_start_1 : f_end_1 + 1]

            self.assertTrue(
                any(f["kuchipaku_state"] != "closed" and f["mouth_open"] > 0.0 for f in a1_win1),
                "actor1 should be actively speaking during 0.2-1.2s",
            )
            self.assertTrue(
                all(
                    f["kuchipaku_state"] == "closed" and f["viseme"] == "rest" and f["mouth_open"] == 0.0
                    for f in a2_win1
                ),
                "actor2 must be 100% closed during 0.2-1.2s",
            )

            # Window 2: 1.8s - 2.8s -> actor2 active, actor1 100% closed
            f_start_2 = int(round(1.8 * fps))
            f_end_2 = int(round(2.8 * fps))
            a1_win2 = tracks["actor1"][f_start_2 : f_end_2 + 1]
            a2_win2 = tracks["actor2"][f_start_2 : f_end_2 + 1]

            self.assertTrue(
                any(f["kuchipaku_state"] != "closed" and f["mouth_open"] > 0.0 for f in a2_win2),
                "actor2 should be actively speaking during 1.8-2.8s",
            )
            self.assertTrue(
                all(
                    f["kuchipaku_state"] == "closed" and f["viseme"] == "rest" and f["mouth_open"] == 0.0
                    for f in a1_win2
                ),
                "actor1 must be 100% closed during 1.8-2.8s",
            )


if __name__ == "__main__":
    unittest.main()
