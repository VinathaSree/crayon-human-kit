#!/usr/bin/env python3
"""Strict verification tests for Kit v133.0.0 Wave 1 Builder 4:
Audio, Subtitles & OTIO Deep Fix.
"""

from __future__ import annotations

import json
import math
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import ass_subtitle_engine as ase  # noqa: E402
import audio_master  # noqa: E402
import otio_timeline  # noqa: E402
import sfx_mixer  # noqa: E402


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


def _write_tone_burst_wav(
    out_wav: Path,
    duration_s: float = 2.0,
    burst_start_s: float = 0.050,
    burst_dur_s: float = 0.250,
    freq_hz: float = 880.0,
    amplitude: float = 0.45,
    sr: int = 48000,
) -> Path:
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    mask = (t >= burst_start_s) & (t < burst_start_s + burst_dur_s)
    sig = np.where(mask, amplitude * np.sin(2.0 * math.pi * freq_hz * t), 0.0)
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


def _write_silent_wav(out_wav: Path, duration_s: float = 2.0, sr: int = 48000) -> Path:
    n = int(round(duration_s * sr))
    zeros = np.zeros(n * 2, dtype=np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(zeros.tobytes())
    return out_wav


def _read_wav_mono_float(wav_path: Path) -> Tuple[np.ndarray, int]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    return data, sr


def _detect_onset_in_window(
    samples: np.ndarray,
    sr: int,
    search_start_s: float,
    search_end_s: float,
    win_ms: float = 5.0,
    thresh_ratio: float = 0.25,
) -> float:
    i0 = max(0, int(round(search_start_s * sr)))
    i1 = min(samples.size, int(round(search_end_s * sr)))
    seg = np.abs(samples[i0:i1])
    if seg.size == 0:
        raise AssertionError("Empty search window for onset detection")
    win = max(1, int(round(sr * win_ms / 1000.0)))
    # Moving RMS envelope
    sq = seg * seg
    csum = np.cumsum(np.insert(sq, 0, 0.0))
    rms = np.sqrt((csum[win:] - csum[:-win]) / float(win))
    peak = float(np.max(rms))
    if peak < 1e-4:
        raise AssertionError(f"No signal detected in window [{search_start_s}, {search_end_s}]s (peak={peak})")
    idx = int(np.argmax(rms >= peak * thresh_ratio))
    return (i0 + idx) / float(sr)


@dataclass
class _MockCombatTL:
    impact_t_s: float


@dataclass
class _MockShotBeat:
    shot_id: str
    duration_s: float
    combat_tl: Optional[_MockCombatTL] = None
    vfx_windows: Optional[List[Union[Tuple[float, List[str]], Tuple[float, float, List[str]]]]] = None
    vfx_fx: Optional[List[str]] = None


class TestV133W1AudioSubtitlesOtio(unittest.TestCase):
    """Strict verification for v133.0.0 Wave 1 Builder 4 fixes."""

    def test_1_ass_portrait_9x16_five_languages_safe_zones_and_palette(self) -> None:
        # Verify fixed PALETTE_BACK_ASS warm dark umber (&H4010141A = RGB(26, 20, 16))
        self.assertEqual(ase.PALETTE_BACK_ASS, "&H4010141A")

        languages = [
            ("hindi", "श्रीराम ब्रह्मास्त्र का तेजस्वी प्रहार करते हैं"),
            ("kannada", "ಶ್ರೀರಾಮನು ಬ್ರಹ್ಮಾಸ್ತ್ರವನ್ನು ಪ್ರಯೋಗಿಸಿದನು"),
            ("tamil", "ஸ்ரீராமர் பிரம்மாஸ்திரத்தை ஏவினார்"),
            ("telugu", "శ్రీరాముడు బ్రహ్మాస్త్రాన్ని ప్రయోగించాడు"),
            ("english", "Sri Rama unleashes the radiant Brahmastra across Lanka"),
        ]

        with tempfile.TemporaryDirectory(prefix="v133_ass_9x16_") as tmp:
            tmp_dir = Path(tmp)

            # Also verify 16:9 backward-compatible defaults
            ass_16x9 = ase.write_ass_subtitles(
                [(0.0, 2.0, "Backward compatible landscape subtitle")],
                tmp_dir / "landscape.ass",
                width=1280,
                height=720,
            )
            txt_16x9 = ass_16x9.read_text(encoding="utf-8")
            self.assertIn("Style: Default,Noto Sans,36,", txt_16x9)
            self.assertIn(",2,48,48,34,1", txt_16x9)
            self.assertIn("&H4010141A", txt_16x9)

            # Warm codec-safe parchment background (RGB 235, 224, 202)
            base_rgb = (235, 224, 202)
            base_png = tmp_dir / "base_1080x1920.png"
            Image.new("RGB", (1080, 1920), base_rgb).save(base_png)
            base_arr = np.asarray(Image.open(base_png).convert("RGB"), dtype=np.int16)

            for lang, text in languages:
                ass_path = tmp_dir / f"sub_{lang}.ass"
                ase.write_ass_subtitles(
                    [(0.0, 3.0, text)],
                    ass_path,
                    width=1080,
                    height=1920,
                )
                ass_text = ass_path.read_text(encoding="utf-8")
                self.assertIn("&H4010141A", ass_text)
                self.assertNotIn("&H401A1410", ass_text)

                # Extract font_size, MarginL, MarginR, MarginV from Default style
                m = re.search(
                    r"^Style: Default,[^,]+,(\d+),[^,]+,[^,]+,[^,]+,[^,]+,"
                    r"-1,0,0,0,100,100,0,0,3,4,0,2,(\d+),(\d+),(\d+),1$",
                    ass_text,
                    flags=re.MULTILINE,
                )
                self.assertIsNotNone(m, f"Style line not matched for {lang}")
                font_size = int(m.group(1))
                margin_l = int(m.group(2))
                margin_r = int(m.group(3))
                margin_v = int(m.group(4))
                self.assertGreaterEqual(font_size, 48, f"{lang} font_size={font_size} < 48")
                self.assertEqual(margin_l, 48)
                self.assertEqual(margin_r, 180)
                self.assertGreaterEqual(margin_v, 422)

                out_png = tmp_dir / f"burned_{lang}.png"
                vf = ase.build_ffmpeg_ass_filter(ass_path)
                proc = subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-i", str(base_png),
                        "-vf", vf,
                        "-frames:v", "1",
                        str(out_png),
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, f"FFmpeg failed for {lang}: {proc.stderr}")

                out_arr = np.asarray(Image.open(out_png).convert("RGB"), dtype=np.int16)
                self.assertEqual(out_arr.shape, (1920, 1080, 3))

                diff = np.abs(out_arr - base_arr).max(axis=-1)
                ys, xs = np.where(diff > 4)
                self.assertGreater(ys.size, 100, f"Subtitle not visibly rendered for {lang}")

                y_max = int(ys.max())
                x_max = int(xs.max())
                lt10 = int((out_arr < 10).any(axis=-1).sum())
                gt244 = int((out_arr > 244).any(axis=-1).sum())

                print(
                    f"\n[9:16 ASS {lang}] font_size={font_size}, MarginL={margin_l}, "
                    f"MarginR={margin_r}, MarginV={margin_v}, "
                    f"x_max={x_max}, y_max={y_max}, px<10={lt10}, px>244={gt244}"
                )

                self.assertLess(y_max, 1536, f"{lang}: y_max={y_max} >= 1536 (collides with Shorts bottom UI)")
                self.assertLess(x_max, 920, f"{lang}: x_max={x_max} >= 920 (collides with Shorts right action bar)")
                self.assertEqual(lt10, 0, f"{lang}: found {lt10} pixels < 10")
                self.assertEqual(gt244, 0, f"{lang}: found {gt244} pixels > 244")

    def test_2_otio_two_dialogue_amix_zero_desync(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v133_otio_dial_") as tmp:
            tmp_dir = Path(tmp)
            d1_wav = _write_tone_burst_wav(
                tmp_dir / "d1.wav", duration_s=2.0, burst_start_s=0.050, burst_dur_s=0.250, freq_hz=880.0
            )
            d2_wav = _write_tone_burst_wav(
                tmp_dir / "d2.wav", duration_s=2.0, burst_start_s=0.050, burst_dur_s=0.250, freq_hz=880.0
            )
            clip_mp4 = _make_color_clip(tmp_dir / "v1.mp4", "0xD9822B", duration_s=5.0, fps=24)

            dialogue_specs = [
                {"path": str(d1_wav), "start_s": 0.0},
                {"path": str(d2_wav), "start_s": 3.0},
            ]

            # 2a. Verify build_ffmpeg_master_filtergraph uses amix (not concat) and executes accurately
            fg = otio_timeline.build_ffmpeg_master_filtergraph(
                video_clips=[{"path": str(clip_mp4), "duration_s": 5.0}],
                dialogue_wavs=dialogue_specs,
                delivery_profile="youtube_14lufs",
                fps=24,
            )
            self.assertNotIn("concat=n=2:v=0:a=1", fg["audio_filtergraph_pass1"])
            self.assertIn("amix=inputs=2:duration=longest:dropout_transition=0:normalize=0", fg["audio_filtergraph_pass1"])

            # Execute pre-norm audio chain from _build_audio_pre_norm_chains via FFmpeg
            a_inputs, a_chains = otio_timeline._build_audio_pre_norm_chains(
                dialogue_wavs=dialogue_specs,
                bgm_wav=None,
                sfx_wav=None,
                input_index_offset=0,
            )
            joined_chains = ";".join(a_chains)
            self.assertNotIn("concat=n=2:v=0:a=1", joined_chains)
            self.assertIn("amix=inputs=2:duration=longest:dropout_transition=0:normalize=0", joined_chains)

            out_wav = tmp_dir / "mixed_dialogue.wav"
            cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            for ap in a_inputs:
                cmd.extend(["-i", ap])
            cmd.extend([
                "-filter_complex", joined_chains,
                "-map", "[a_pre_norm]",
                "-c:a", "pcm_s16le",
                "-ar", "48000",
                str(out_wav),
            ])
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"FFmpeg dialogue amix failed: {proc.stderr}")

            samples, sr = _read_wav_mono_float(out_wav)
            total_dur_s = samples.size / float(sr)
            d1_onset = _detect_onset_in_window(samples, sr, 0.0, 1.0)
            d2_onset = _detect_onset_in_window(samples, sr, 2.5, 4.5)

            print(
                f"\n[OTIO 2-Dialogue amix] total_dur={total_dur_s:.4f}s, "
                f"d1_onset={d1_onset:.4f}s, d2_onset={d2_onset:.4f}s "
                f"(err={(d2_onset - 3.050)*1000.0:+.1f} ms)"
            )

            self.assertAlmostEqual(total_dur_s, 5.00, delta=0.05)
            self.assertAlmostEqual(d1_onset, 0.050, delta=0.030)
            self.assertAlmostEqual(d2_onset, 3.050, delta=0.030)

    def test_3_otio_build_filtergraph_three_clips_exact_108_frames(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v133_otio_xfade_") as tmp:
            tmp_dir = Path(tmp)
            c1 = _make_color_clip(tmp_dir / "c1.mp4", "0xD9822B", duration_s=1.5, fps=24)
            c2 = _make_color_clip(tmp_dir / "c2.mp4", "0xC84B31", duration_s=1.5, fps=24)
            c3 = _make_color_clip(tmp_dir / "c3.mp4", "0xE9C46A", duration_s=1.5, fps=24)
            d_wav = _write_tone_burst_wav(tmp_dir / "d.wav", duration_s=4.5)

            fg = otio_timeline.build_ffmpeg_master_filtergraph(
                video_clips=[
                    {"path": str(c1), "duration_s": 1.5},
                    {"path": str(c2), "duration_s": 1.5},
                    {"path": str(c3), "duration_s": 1.5},
                ],
                dialogue_wavs=[{"path": str(d_wav), "start_s": 0.0}],
                transitions_s=[0.35, 0.35],
                fps=24,
            )

            out_mp4 = tmp_dir / "xfade_3clips.mp4"
            cmd = [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(c1), "-i", str(c2), "-i", str(c3),
                "-filter_complex", fg["video_filtergraph"],
                "-map", fg["video_output_pad"],
                "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                "-r", "24",
                str(out_mp4),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"FFmpeg xfade execution failed: {proc.stderr}")

            probe = subprocess.run(
                [
                    "ffprobe", "-v", "error",
                    "-count_frames",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=nb_read_frames,duration",
                    "-of", "json",
                    str(out_mp4),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            info = json.loads(probe.stdout)["streams"][0]
            nb_frames = int(info["nb_read_frames"])
            dur_s = float(info["duration"])

            print(
                f"\n[OTIO build_ffmpeg_master_filtergraph 3x1.5s xfade] "
                f"nb_frames={nb_frames}, duration={dur_s:.4f}s"
            )

            self.assertEqual(nb_frames, 108, f"Expected exact 108 frames, got {nb_frames}")
            self.assertAlmostEqual(dur_s, 4.50, delta=0.05)

    def test_4_audio_master_silent_allow_shankha_alias_unknown_sfx_and_shotbeat_cues(self) -> None:
        with tempfile.TemporaryDirectory(prefix="v133_audio_sfx_") as tmp:
            tmp_dir = Path(tmp)

            # 4a. measure_loudness_ebur128(..., allow_silent=True) on silent WAV and 0.2s WAV
            silent_wav = _write_silent_wav(tmp_dir / "silent.wav", duration_s=2.0)
            short_wav = _write_tone_burst_wav(
                tmp_dir / "short_0p2s.wav", duration_s=0.2, burst_start_s=0.01, burst_dur_s=0.15
            )

            res_silent = audio_master.measure_loudness_ebur128(silent_wav, allow_silent=True)
            self.assertTrue(res_silent.get("silent"), f"Expected silent=True, got {res_silent}")
            self.assertIsNone(res_silent["input_i"])
            self.assertIsNone(res_silent["input_tp"])
            self.assertIsNone(res_silent["input_lra"])
            self.assertIsNone(res_silent["input_thresh"])

            res_short = audio_master.measure_loudness_ebur128(short_wav, allow_silent=True)
            self.assertTrue(res_short.get("silent"), f"Expected silent=True for 0.2s clip, got {res_short}")
            self.assertIsNone(res_short["input_i"])

            with self.assertRaises(RuntimeError):
                audio_master.measure_loudness_ebur128(silent_wav, allow_silent=False)

            # 4b. "shankha_conch" alias produces non-silent audio
            self.assertIn("shankha_conch", sfx_mixer.SFX_LIBRARY)
            samples = sfx_mixer.synthesize_sfx("shankha_conch", sr=48000, gain=0.85)
            rms = math.sqrt(sum(s * s for s in samples) / max(1, len(samples)))
            print(f"\n[SFX shankha_conch] samples={len(samples)}, rms={rms:.4f}")
            self.assertGreater(rms, 0.01, "shankha_conch produced silence")

            # 4c. Unknown SFX cue warns and reports sfx_count=0
            out_unknown = tmp_dir / "unknown_sfx_master.wav"
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                rep = audio_master.master_episode_audio(
                    out_path=str(out_unknown),
                    sfx_cues=[{"time": 0.3, "sfx": "totally_nonexistent_sfx_xyz", "gain": 0.8}],
                    total_duration_s=2.0,
                )
            self.assertEqual(rep["sfx_count"], 0)
            self.assertTrue(
                any("totally_nonexistent_sfx_xyz" in str(w.message) for w in caught),
                f"Expected warning for unknown SFX, got: {[str(w.message) for w in caught]}",
            )

            # 4d. extract_auto_sfx_cues() supports ShotBeat fields
            beats = [
                _MockShotBeat(
                    shot_id="beat_01",
                    duration_s=2.5,
                    combat_tl=_MockCombatTL(impact_t_s=1.2),
                    vfx_windows=[
                        (0.4, ["sword_slash"]),
                        (1.6, 2.2, ["vajra_lightning"]),
                    ],
                    vfx_fx=["agni_fire"],
                ),
                _MockShotBeat(
                    shot_id="beat_02",
                    duration_s=3.0,
                    combat_tl=_MockCombatTL(impact_t_s=0.8),
                    vfx_windows=[(0.5, 1.5, ["shankha_conch"])],
                ),
            ]
            cues = sfx_mixer.extract_auto_sfx_cues(beats, fps=24)
            print(f"\n[ShotBeat auto SFX cues] count={len(cues)}, cues={cues}")

            by_sfx = {(round(c["time"], 2), c["sfx"]) for c in cues}
            self.assertIn((0.40, "blade_slash_whoosh"), by_sfx)
            self.assertIn((1.20, "impact_thunder_thump"), by_sfx)
            self.assertIn((1.60, "vajra_lightning_crack"), by_sfx)
            self.assertIn((0.12, "fire_whoosh_ignite"), by_sfx)
            # beat_02 starts at cumulative t=2.5s (using duration_s=2.5, not default 2.0!)
            self.assertIn((3.00, "shankha_conch_blow"), by_sfx)
            self.assertIn((3.30, "impact_thunder_thump"), by_sfx)


if __name__ == "__main__":
    unittest.main(verbosity=2)
