#!/usr/bin/env python3
"""Unit tests for Kit v130.0.0 G7: Declarative Editorial Transitions & Zero-Drift Rhythm."""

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

import cv2
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import episode_studio as es  # noqa: E402
import otio_timeline  # noqa: E402


def _make_stereo_wav(
    out_wav: Path,
    duration_s: float = 3.0,
    sample_rate: int = 48000,
    freqs_hz: tuple[float, ...] = (220.0, 440.0, 660.0),
    amplitude: float = 0.14,
) -> Path:
    """Generate a deterministic stereo 48kHz 16-bit PCM WAV."""
    num_frames = int(round(duration_s * sample_rate))
    n_harm = len(freqs_hz)
    denom = max(1.0, sum(1.0 / (k + 1) for k in range(n_harm)))
    buf = bytearray()
    for i in range(num_frames):
        t = i / float(sample_rate)
        env = 0.75 + 0.25 * math.sin(2.0 * math.pi * 2.5 * t)
        val_l = 0.0
        val_r = 0.0
        for h_idx, freq in enumerate(freqs_hz):
            w = 1.0 / (h_idx + 1)
            val_l += w * math.sin(2.0 * math.pi * freq * t)
            val_r += w * math.sin(2.0 * math.pi * freq * t + 0.12)
        scale = amplitude * env / denom
        s_l = max(-32767, min(32767, int(round(val_l * scale * 32767.0))))
        s_r = max(-32767, min(32767, int(round(val_r * scale * 32767.0))))
        buf.extend(struct.pack("<hh", s_l, s_r))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return out_wav


def _make_color_clip(out_mp4: Path, hex_color: str, duration_s: float = 1.0, fps: int = 12) -> Path:
    """Generate a tiny solid-color H.264 clip for OTIO xfade mapping verification."""
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"color=c={hex_color}:s=160x90:r={fps}:d={duration_s}",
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


def _ffprobe_stream_info(mp4_path: Path) -> dict[str, float | int | None]:
    """Return video frame count, video duration, and audio duration via ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-count_frames",
        "-show_entries",
        "stream=codec_type,duration,nb_read_frames",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(mp4_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(proc.stdout or "{}")
    v_dur = None
    a_dur = None
    v_frames = 0
    for st in data.get("streams") or []:
        if st.get("codec_type") == "video":
            v_dur = float(st["duration"]) if st.get("duration") else None
            v_frames = int(st.get("nb_read_frames") or 0)
        elif st.get("codec_type") == "audio":
            a_dur = float(st["duration"]) if st.get("duration") else None
    return {
        "video_frames": v_frames,
        "video_duration_s": v_dur,
        "audio_duration_s": a_dur,
    }


def _read_all_rgb_frames(mp4_path: Path) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(mp4_path))
    frames: list[np.ndarray] = []
    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()
    return frames


class TestG7EditorialTransitionsAndShowcase(unittest.TestCase):
    def test_01_all_5_transition_out_modes_zero_drift_and_codec_safe(self) -> None:
        # Verify ShotBeat defaults & normalization backward compatibility
        default_shot = es.ShotBeat(
            shot_id="s_default",
            duration_s=0.6,
            actor="rama",
            clip="heroic_march_stride",
        )
        self.assertEqual(default_shot.transition_out, "hard_cut")
        self.assertAlmostEqual(default_shot.transition_dur_s, 0.25, places=6)
        self.assertEqual(es._normalize_transition_out("WHIP_PAN"), "whip_pan")
        self.assertEqual(es._normalize_transition_out("nonexistent_mode"), "hard_cut")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            audio_wav = _make_stereo_wav(tmp_dir / "audio_3s.wav", duration_s=3.0)
            out_mp4 = tmp_dir / "g7_transitions_3s.mp4"
            out_strip = tmp_dir / "g7_transitions_3s_strip.png"

            # 5 shots at 12fps: 7 + 7 + 7 + 7 + 8 = 36 frames = 3.000s exact (0.000s drift)
            shots = [
                es.ShotBeat(
                    shot_id="sh01_dissolve",
                    duration_s=7.0 / 12.0,
                    actor="rama",
                    clip="heroic_march_stride",
                    color_script="suryodaya_golden_sunrise",
                    transition_out="xfade_dissolve",
                    transition_dur_s=0.25,
                ),
                es.ShotBeat(
                    shot_id="sh02_umber",
                    duration_s=7.0 / 12.0,
                    actor="hanuman",
                    clip="heroic_march_stride",
                    color_script="raudra_eclipse_war",
                    transition_out="dip_to_umber",
                    transition_dur_s=0.25,
                ),
                es.ShotBeat(
                    shot_id="sh03_whip",
                    duration_s=7.0 / 12.0,
                    actor="krishna",
                    clip="calm_walk_cycle",
                    color_script="sharad_purnima_moonlight",
                    transition_out="whip_pan",
                    transition_dur_s=0.25,
                ),
                es.ShotBeat(
                    shot_id="sh04_impact",
                    duration_s=7.0 / 12.0,
                    actor="shiva",
                    clip="calm_walk_cycle",
                    color_script="godhuli_dusk_terracotta",
                    transition_out="impact_cut",
                    transition_dur_s=0.25,
                ),
                es.ShotBeat(
                    shot_id="sh05_hard",
                    duration_s=8.0 / 12.0,
                    actor="arjuna",
                    clip="heroic_march_stride",
                    color_script="madhyahna_temple_ochre",
                    transition_out="hard_cut",
                    transition_dur_s=0.25,
                ),
            ]

            studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=2)
            res = studio.render_episode(
                shots,
                out_mp4=out_mp4,
                out_strip=out_strip,
                audio_wav=audio_wav,
                strict_qa=False,
                subtitle_mode="pil",
                enable_audio_mastering=False,
                style_profile="warm_crayon",
            )

            self.assertTrue(out_mp4.is_file(), "Rendered MP4 missing")
            self.assertGreater(out_mp4.stat().st_size, 0, "Rendered MP4 is empty")

            # Codec-safe warm_crayon check: 0 pure black & 0 pure white pixels
            self.assertEqual(res["pure_black_pixels"], 0, "Pure black pixels detected")
            self.assertEqual(res["pure_white_pixels"], 0, "Pure white pixels detected")

            # Verify all 4 active transitions were applied (sh01->sh02, sh02->sh03, sh03->sh04, sh04->sh05)
            applied_modes = [t["mode"] for t in res.get("transitions_applied", [])]
            self.assertEqual(
                applied_modes,
                ["xfade_dissolve", "dip_to_umber", "whip_pan", "impact_cut"],
            )

            # Exact frame count (36) & zero-drift AV sync (<= 0.05s)
            info = _ffprobe_stream_info(out_mp4)
            self.assertEqual(info["video_frames"], 36)
            self.assertIsNotNone(info["video_duration_s"])
            self.assertIsNotNone(info["audio_duration_s"])
            assert info["video_duration_s"] is not None
            assert info["audio_duration_s"] is not None
            self.assertAlmostEqual(float(info["video_duration_s"]), 3.0, delta=0.05)
            self.assertLessEqual(
                abs(float(info["video_duration_s"]) - float(info["audio_duration_s"])),
                0.05,
                f"AV sync drift exceeded 0.05s: {info}",
            )

            # Decode frames and verify distinct transition frames at each cut boundary (7, 14, 21, 28)
            frames = _read_all_rgb_frames(out_mp4)
            self.assertEqual(len(frames), 36)

            for cut_idx, label in [
                (7, "xfade_dissolve"),
                (14, "dip_to_umber"),
                (21, "whip_pan"),
                (28, "impact_cut"),
            ]:
                prev_tail = frames[cut_idx - 1].astype(np.float32)
                tr_frame = frames[cut_idx].astype(np.float32)
                settled_frame = frames[cut_idx + 3].astype(np.float32)
                mae_vs_prev = float(np.mean(np.abs(tr_frame - prev_tail)))
                mae_vs_settled = float(np.mean(np.abs(tr_frame - settled_frame)))
                self.assertGreater(
                    mae_vs_prev,
                    2.0,
                    f"{label} transition frame {cut_idx} too close to prev tail (MAE={mae_vs_prev:.2f})",
                )
                self.assertGreater(
                    mae_vs_settled,
                    2.0,
                    f"{label} transition frame {cut_idx} too close to settled incoming frame (MAE={mae_vs_settled:.2f})",
                )

            # Impact cut k=0 (frame 28) should be noticeably brighter than k=1 (frame 29)
            luma_impact_k0 = float(frames[28].mean())
            luma_impact_k1 = float(frames[29].mean())
            self.assertGreater(
                luma_impact_k0,
                luma_impact_k1 + 25.0,
                f"impact_cut flash k=0 ({luma_impact_k0:.1f}) should exceed dark-ink snap k=1 ({luma_impact_k1:.1f})",
            )

    def test_02_otio_transition_mapping_all_5_modes(self) -> None:
        # 1. Direct canonical mapping checks
        expected_map = {
            "xfade_dissolve": "fade",
            "dip_to_umber": "fadeblack",
            "whip_pan": "slideleft",
            "impact_cut": "fadewhite",
            "hard_cut": None,
        }
        for canonical, ffmpeg_name in expected_map.items():
            self.assertEqual(otio_timeline.resolve_ffmpeg_transition(canonical), ffmpeg_name)
            self.assertEqual(otio_timeline.resolve_ffmpeg_transition(canonical.upper()), ffmpeg_name)

        # 2. Filtergraph builder check across all 5 modes (6 clips -> 5 joins)
        clips_spec = [
            {"path": "/tmp/c0.mp4", "duration_s": 1.0, "transition_out": "xfade_dissolve"},
            {"path": "/tmp/c1.mp4", "duration_s": 1.0, "transition_out": "dip_to_umber"},
            {"path": "/tmp/c2.mp4", "duration_s": 1.0, "transition_out": "whip_pan"},
            {"path": "/tmp/c3.mp4", "duration_s": 1.0, "transition_out": "impact_cut"},
            {"path": "/tmp/c4.mp4", "duration_s": 1.0, "transition_out": "hard_cut"},
            {"path": "/tmp/c5.mp4", "duration_s": 1.0, "transition_out": "hard_cut"},
        ]
        fg = otio_timeline.build_ffmpeg_master_filtergraph(
            video_clips=clips_spec,
            dialogue_wavs=["/tmp/voice.wav"],
            transitions_s=[0.25, 0.25, 0.25, 0.25, 0.25],
            fps=12.0,
        )
        vfg = fg["video_filtergraph"]
        self.assertIn("xfade=transition=fade:", vfg)
        self.assertIn("xfade=transition=fadeblack:", vfg)
        self.assertIn("xfade=transition=slideleft:", vfg)
        self.assertIn("xfade=transition=fadewhite:", vfg)
        self.assertIn("concat=n=2:v=1:a=0", vfg)

        # 3. Executable FFmpeg xfade export test with all 5 modes in one real render
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            colors = ["0xD9822B", "0x2E4057", "0xC84B31", "0xE9C46A", "0x6B4E71", "0x3A6B5C"]
            modes = ["xfade_dissolve", "dip_to_umber", "whip_pan", "impact_cut", "hard_cut", "hard_cut"]
            real_clips = []
            for idx, (col, mode) in enumerate(zip(colors, modes)):
                p = _make_color_clip(tmp_dir / f"c{idx}.mp4", col, duration_s=1.0, fps=12)
                real_clips.append({"path": str(p), "duration_s": 1.0, "transition_out": mode})

            out_mp4 = tmp_dir / "otio_all5_modes.mp4"
            res = otio_timeline.execute_xfade_master_export(
                video_clips=real_clips,
                out_mp4=out_mp4,
                transitions_s=[0.25, 0.25, 0.25, 0.25, 0.25],
                fps=12,
            )
            self.assertTrue(out_mp4.is_file())
            self.assertGreater(out_mp4.stat().st_size, 0)
            self.assertAlmostEqual(res["expected_duration_s"], 6.0, places=3)
            self.assertLessEqual(res["drift_s"], 0.05)


if __name__ == "__main__":
    unittest.main(verbosity=2)
