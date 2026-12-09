#!/usr/bin/env python3
"""Strict verification tests for Kit v134.0.0 Hardening Wave 1 Builder 3:
Creatures/Chariots Scaling, 9:16 Subtitles & OTIO.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np
from PIL import Image

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import ass_subtitle_engine as ase  # noqa: E402
import creature_vehicle_rig as cvr  # noqa: E402
import otio_timeline  # noqa: E402


def _make_color_clip(out_mp4: Path, hex_color: str, duration_s: float = 1.5, fps: int = 24) -> Path:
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


def _write_tone_wav(
    out_wav: Path,
    duration_s: float = 1.5,
    freq_hz: float = 440.0,
    amplitude: float = 0.25,
    sr: int = 48000,
) -> Path:
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    sig = amplitude * np.sin(2.0 * math.pi * freq_hz * t)
    pcm = np.clip(sig * 32767.0, -32767.0, 32767.0).astype(np.int16)
    stereo = np.empty(n * 2, dtype=np.int16)
    stereo[0::2] = pcm
    stereo[1::2] = pcm
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    return out_wav


class TestV134W1CreaturesSubtitlesOtio(unittest.TestCase):
    """Comprehensive verification for Kit v134.0.0 Wave 1 Builder 3 fixes."""

    def test_1_creature_svg_viewbox_and_raster_scaling(self) -> None:
        pose = cvr.evaluate_creature_track("chariot_gallop", 0.35)
        target_dims = [(420, 315), (480, 360), (640, 480), (960, 720)]

        # Verify SVG always uses fixed canonical viewBox="0 0 640 480" with requested width/height
        for kind in ("chariot", "chariot_sunken", "garuda", "elephant", "nandi", "lion"):
            for w, h in target_dims:
                svg = cvr.render_creature_svg(kind, pose, width=w, height=h, facing=1)
                self.assertIn(
                    f'width="{w}" height="{h}" viewBox="0 0 640 480"',
                    svg,
                    f"{kind} at {w}x{h} missing fixed canonical viewBox",
                )

        # Verify rasterized RGBA scales cleanly without clipping at 420x315 and 960x720
        rgba_base = cvr.rasterize_creature_rgba("chariot", "chariot_gallop", 0.35, width=640, height=480)
        self.assertEqual(rgba_base.shape, (480, 640, 4))
        ys_base, xs_base = np.where(rgba_base[:, :, 3] > 20)
        bw_base = float(xs_base.max() - xs_base.min() + 1)
        bh_base = float(ys_base.max() - ys_base.min() + 1)

        for w, h in ((420, 315), (480, 360), (960, 720)):
            rgba = cvr.rasterize_creature_rgba("chariot", "chariot_gallop", 0.35, width=w, height=h)
            self.assertEqual(rgba.shape, (h, w, 4))
            ys, xs = np.where(rgba[:, :, 3] > 20)
            self.assertGreater(ys.size, 500, f"Empty creature raster at {w}x{h}")
            bw = float(xs.max() - xs.min() + 1)
            bh = float(ys.max() - ys.min() + 1)
            expected_bw = bw_base * (w / 640.0)
            expected_bh = bh_base * (h / 480.0)
            self.assertAlmostEqual(
                bw, expected_bw, delta=max(4.0, 0.03 * expected_bw),
                msg=f"Width bbox mismatch at {w}x{h}: got {bw}, expected ~{expected_bw:.1f}",
            )
            self.assertAlmostEqual(
                bh, expected_bh, delta=max(4.0, 0.03 * expected_bh),
                msg=f"Height bbox mismatch at {w}x{h}: got {bh}, expected ~{expected_bh:.1f}",
            )

    def test_2_creature_sockets_scale_proportionally(self) -> None:
        pose = {
            "body_dx": 18.0,
            "body_dy": -12.0,
            "body_pitch_deg": 7.5,
        }
        for kind in ("chariot", "chariot_sunken", "elephant", "garuda", "lion"):
            for facing in (1, -1):
                base_saddle = cvr.get_creature_saddle_xy(kind, pose, width=640, height=480, facing=facing)
                for w, h in ((420, 315), (480, 360), (960, 720)):
                    sx, sy = w / 640.0, h / 480.0
                    scaled_saddle = cvr.get_creature_saddle_xy(kind, pose, width=w, height=h, facing=facing)
                    self.assertAlmostEqual(scaled_saddle[0], base_saddle[0] * sx, delta=0.2)
                    self.assertAlmostEqual(scaled_saddle[1], base_saddle[1] * sy, delta=0.2)

                for sock in ("saddle", "reins", "floorboard", "wheel_rim"):
                    base_pt = cvr.get_creature_prop_socket_xy(kind, sock, pose, width=640, height=480, facing=facing)
                    for w, h in ((420, 315), (960, 720)):
                        sx, sy = w / 640.0, h / 480.0
                        scaled_pt = cvr.get_creature_prop_socket_xy(kind, sock, pose, width=w, height=h, facing=facing)
                        self.assertAlmostEqual(scaled_pt[0], base_pt[0] * sx, delta=0.2)
                        self.assertAlmostEqual(scaled_pt[1], base_pt[1] * sy, delta=0.2)

    def test_3_ass_portrait_subtitles_540x960_and_1080x1920(self) -> None:
        languages = [
            ("hindi", "श्रीराम ब्रह्मास्त्र का तेजस्वी प्रहार करते हैं"),
            ("kannada", "ಶ್ರೀರಾಮನು ಬ್ರಹ್ಮಾಸ್ತ್ರವನ್ನು ಪ್ರಯೋಗಿಸಿದನು"),
            ("tamil", "ஸ்ரீராமர் பிரம்மாஸ்திரத்தை ஏவினார்"),
            ("telugu", "శ్రీరాముడు బ్రహ్మాస్త్రాన్ని ప్రయోగించాడు"),
            ("english", "Sri Rama unleashes the radiant Brahmastra across Lanka"),
        ]

        style_re = re.compile(
            r"^Style: Default,[^,]+,(\d+),[^,]+,[^,]+,[^,]+,[^,]+,"
            r"-1,0,0,0,100,100,0,0,3,4,0,2,(\d+),(\d+),(\d+),1$",
            flags=re.MULTILINE,
        )

        with tempfile.TemporaryDirectory(prefix="v134_ass_") as tmp:
            tmp_dir = Path(tmp)
            for w, h, exp_fs, exp_ml, exp_mr in (
                (540, 960, 28, 24, 90),
                (1080, 1920, 57, 48, 180),
            ):
                base_rgb = (235, 224, 202)
                base_png = tmp_dir / f"base_{w}x{h}.png"
                Image.new("RGB", (w, h), base_rgb).save(base_png)
                base_arr = np.asarray(Image.open(base_png).convert("RGB"), dtype=np.int16)

                for lang, text in languages:
                    ass_path = tmp_dir / f"sub_{w}x{h}_{lang}.ass"
                    ase.write_ass_subtitles([(0.0, 3.0, text)], ass_path, width=w, height=h)
                    ass_text = ass_path.read_text(encoding="utf-8")

                    m = style_re.search(ass_text)
                    self.assertIsNotNone(m, f"Style line not matched for {lang} at {w}x{h}")
                    fs, ml, mr, mv = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
                    self.assertEqual(fs, exp_fs, f"{w}x{h} {lang}: expected font_size={exp_fs}, got {fs}")
                    self.assertEqual(ml, exp_ml, f"{w}x{h} {lang}: expected MarginL={exp_ml}, got {ml}")
                    self.assertEqual(mr, exp_mr, f"{w}x{h} {lang}: expected MarginR={exp_mr}, got {mr}")
                    self.assertGreaterEqual(mv, int(math.ceil(h * 0.22)) + 4)

                    out_png = tmp_dir / f"burned_{w}x{h}_{lang}.png"
                    proc = subprocess.run(
                        [
                            "ffmpeg", "-y", "-v", "error",
                            "-i", str(base_png),
                            "-vf", ase.build_ffmpeg_ass_filter(ass_path),
                            "-frames:v", "1",
                            str(out_png),
                        ],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(proc.returncode, 0, f"FFmpeg failed for {lang} at {w}x{h}: {proc.stderr}")

                    out_arr = np.asarray(Image.open(out_png).convert("RGB"), dtype=np.int16)
                    diff = np.abs(out_arr - base_arr).max(axis=-1)
                    ys, xs = np.where(diff > 4)
                    self.assertGreater(ys.size, 50, f"Subtitle not rendered for {lang} at {w}x{h}")

                    y0, y1 = int(ys.min()), int(ys.max())
                    bh = y1 - y0 + 1
                    self.assertLessEqual(
                        y1, 0.78 * h,
                        f"{w}x{h} {lang}: y1={y1} > 0.78*H ({0.78 * h:.1f})",
                    )
                    self.assertLessEqual(
                        bh, 0.16 * h,
                        f"{w}x{h} {lang}: bh={bh} > 0.16*H ({0.16 * h:.1f})",
                    )

    def test_4_otio_master_filtergraph_sfx_only_bgm_only_and_silent(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v134_otio_") as tmp:
            tmp_dir = Path(tmp)
            clip_mp4 = _make_color_clip(tmp_dir / "v1.mp4", "0xD9822B", duration_s=1.5, fps=24)
            sfx_wav = _write_tone_wav(tmp_dir / "sfx.wav", duration_s=1.5, freq_hz=660.0)
            bgm_wav = _write_tone_wav(tmp_dir / "bgm.wav", duration_s=1.5, freq_hz=220.0)

            # 4a. SFX-only (dialogue_wavs=[])
            fg_sfx = otio_timeline.build_ffmpeg_master_filtergraph(
                video_clips=[{"path": str(clip_mp4), "duration_s": 1.5}],
                dialogue_wavs=[],
                sfx_wav=str(sfx_wav),
                fps=24,
            )
            self.assertNotIn("sidechaincompress", fg_sfx["audio_filtergraph_pass1"])
            self.assertNotIn("highpass=f=85", fg_sfx["audio_filtergraph_pass1"])
            self.assertIn("[sfx_fmt]anull[a_pre_norm]", fg_sfx["audio_filtergraph_pass1"])

            out_sfx_mp4 = tmp_dir / "out_sfx_only.mp4"
            cmd_sfx = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            for inp in fg_sfx["inputs"]:
                cmd_sfx.extend(["-i", inp])
            cmd_sfx.extend([
                "-filter_complex", fg_sfx["filter_complex_pass1"],
                "-map", fg_sfx["video_output_pad"],
                "-map", fg_sfx["audio_output_pad"],
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", str(fg_sfx["output_audio_rate"]),
                str(out_sfx_mp4),
            ])
            proc = subprocess.run(cmd_sfx, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"SFX-only FFmpeg failed: {proc.stderr}")

            # 4b. BGM + SFX with no dialogue (mixed directly without sidechain ducking)
            fg_bgm_sfx = otio_timeline.build_ffmpeg_master_filtergraph(
                video_clips=[{"path": str(clip_mp4), "duration_s": 1.5}],
                dialogue_wavs=[],
                bgm_wav=str(bgm_wav),
                sfx_wav=str(sfx_wav),
                fps=24,
            )
            self.assertNotIn("sidechaincompress", fg_bgm_sfx["audio_filtergraph_pass1"])
            self.assertIn("[bgm_fmt][sfx_fmt]amix=inputs=2", fg_bgm_sfx["audio_filtergraph_pass1"])

            out_bgm_sfx_mp4 = tmp_dir / "out_bgm_sfx.mp4"
            cmd_bs = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            for inp in fg_bgm_sfx["inputs"]:
                cmd_bs.extend(["-i", inp])
            cmd_bs.extend([
                "-filter_complex", fg_bgm_sfx["filter_complex_pass1"],
                "-map", fg_bgm_sfx["video_output_pad"],
                "-map", fg_bgm_sfx["audio_output_pad"],
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", str(fg_bgm_sfx["output_audio_rate"]),
                str(out_bgm_sfx_mp4),
            ])
            proc_bs = subprocess.run(cmd_bs, capture_output=True, text=True)
            self.assertEqual(proc_bs.returncode, 0, f"BGM+SFX FFmpeg failed: {proc_bs.stderr}")

            # 4c. Completely silent timeline (dialogue_wavs=[], bgm_wav=None, sfx_wav=None)
            fg_silent = otio_timeline.build_ffmpeg_master_filtergraph(
                video_clips=[{"path": str(clip_mp4), "duration_s": 1.5}],
                dialogue_wavs=[],
                bgm_wav=None,
                sfx_wav=None,
                fps=24,
            )
            self.assertIn("anullsrc=", fg_silent["audio_filtergraph_pass1"])
            self.assertEqual(len(fg_silent["inputs"]), 1)

            out_silent_mp4 = tmp_dir / "out_silent.mp4"
            cmd_sil = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            for inp in fg_silent["inputs"]:
                cmd_sil.extend(["-i", inp])
            cmd_sil.extend([
                "-filter_complex", fg_silent["filter_complex_pass1"],
                "-map", fg_silent["video_output_pad"],
                "-map", fg_silent["audio_output_pad"],
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", str(fg_silent["output_audio_rate"]),
                str(out_silent_mp4),
            ])
            proc_sil = subprocess.run(cmd_sil, capture_output=True, text=True)
            self.assertEqual(proc_sil.returncode, 0, f"Silent timeline FFmpeg failed: {proc_sil.stderr}")

            # Probe silent output to confirm audio stream exists and matches video duration
            probe = subprocess.run(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "stream=codec_type,sample_rate,channels,duration",
                    "-of", "json",
                    str(out_silent_mp4),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            streams = json.loads(probe.stdout)["streams"]
            audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
            self.assertEqual(len(audio_streams), 1)
            self.assertEqual(int(audio_streams[0]["sample_rate"]), 48000)
            self.assertEqual(int(audio_streams[0]["channels"]), 2)
            self.assertAlmostEqual(float(audio_streams[0]["duration"]), 1.5, delta=0.1)


if __name__ == "__main__":
    unittest.main()
