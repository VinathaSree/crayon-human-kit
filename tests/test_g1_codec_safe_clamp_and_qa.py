#!/usr/bin/env python3
"""G1 Tests: H.264 Codec-Safe Clamping & Tier-1 QA Repair Patch Alignment (Kit v124.0.0)."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import anime_satsuei_optics as aso
import ass_subtitle_engine as ase
import autonomous_qa_repair as qa_repair


VALID_TOP_LEVEL_REPAIR_PATHS = frozenset(
    {
        "/palette_safe_clamp",
        "/audio_gain_db",
        "/qa_repair_attempt",
    }
)


def _is_valid_repair_path(path: str) -> bool:
    return path.startswith("/camera/") or path in VALID_TOP_LEVEL_REPAIR_PATHS


def _draw_clamped_halo_frame_rgb(width: int, height: int, frame_idx: int) -> np.ndarray:
    """Create an animated frame with a bright [10, 244] clamped divine halo + warm-crayon scene."""
    rgb = np.full((height, width, 3), (42, 34, 28), dtype=np.uint8)
    # Warm ground plane with moving texture stripes for optical flow
    horizon_y = int(height * 0.65)
    rgb[horizon_y:, :] = (166, 128, 86)
    offset = (frame_idx * 10) % 48
    for x in range(-48 + offset, width + 48, 48):
        cv2.line(rgb, (x, horizon_y), (x + 24, height - 1), (138, 102, 68), thickness=4)

    # Bright moving halo pushed to adversarial 255 before warm_crayon optics clamping
    cx = int(width * 0.30) + frame_idx * 14
    cy = int(height * 0.36)
    cv2.circle(rgb, (cx, cy), 92, (255, 248, 220), thickness=-1)
    cv2.circle(rgb, (cx, cy), 56, (255, 255, 255), thickness=-1)

    # Dark ink silhouette pushed to adversarial 0 before warm_crayon optics clamping
    cv2.circle(rgb, (cx, cy + 75), 34, (0, 0, 0), thickness=-1)
    return rgb


def _write_mp4_cv(frames_bgr: list[np.ndarray], out_path: Path, fps: int = 24) -> Path:
    h, w = frames_bgr[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, float(fps), (w, h))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open cv2.VideoWriter for {out_path}")
    try:
        for fr in frames_bgr:
            writer.write(fr)
    finally:
        writer.release()
    return out_path


def _mux_hot_sine_audio(video_mp4: Path, out_mp4: Path, duration_s: float = 1.0) -> Path:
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
        f"aevalsrc=0.98*sin(2*PI*440*t):s=48000:d={duration_s}",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg audio mux failed: {proc.stderr}")
    return out_mp4


class TestG1CodecSafeClampAndQA(unittest.TestCase):
    """Tests for [10, 244] warm_crayon clamp, #EFE7D6 ASS subtitles, ringing tolerance, and ShotSpec patch paths."""

    def test_01_warm_crayon_clamp_strictly_10_to_244(self) -> None:
        """All SATSUEI_PRESETS and apply_radial_ca_and_grade clamp warm_crayon strictly to [10, 244]."""
        h, w = 240, 320
        adv = np.full((h, w, 3), (128, 118, 102), dtype=np.uint8)
        adv[:60, :80] = 0
        adv[-60:, -80:] = 255
        adv[90:150, 120:200] = (255, 255, 255)

        for preset in aso.SATSUEI_PRESETS:
            with self.subTest(preset=preset):
                comp = aso.SatsueiCompositor(w, h, preset=preset, profile="warm_crayon", backend="cpu")
                out = comp.apply_frame(adv, frame_idx=3)
                self.assertGreaterEqual(int(out.min()), 10, f"{preset} min channel < 10")
                self.assertLessEqual(int(out.max()), 244, f"{preset} max channel > 244")

        direct = aso.apply_radial_ca_and_grade(
            adv, ca_px=0.8, vignette=0.15, grain_amp=4, frame_idx=5, profile="warm_crayon"
        )
        self.assertGreaterEqual(int(direct.min()), 10)
        self.assertLessEqual(int(direct.max()), 244)

    def test_02_ass_subtitle_primary_color_is_codec_safe_efe7d6(self) -> None:
        """ass_subtitle_engine uses #EFE7D6 (&H00D6E7EF) for primary subtitle text."""
        self.assertEqual(ase.PALETTE_PRIMARY_ASS.rstrip("&"), "&H00D6E7EF")

        with tempfile.TemporaryDirectory(prefix="g1_ass_") as tmpdir:
            ass_path = Path(tmpdir) / "codec_safe.ass"
            ase.write_ass_subtitles(
                [(0.0, 1.0, "श्रीराम ने धनुष उठाया — The divine bow gleamed!")],
                ass_path,
                width=1280,
                height=720,
            )
            text = ass_path.read_text(encoding="utf-8")
            self.assertIn("&H00D6E7EF", text)
            self.assertNotIn("&H00E8F5FA", text)
            self.assertNotIn("&H00FFFFFF", text)

    def test_03_h264_720p_clamped_halo_with_ass_subtitle_zero_pure_white(self) -> None:
        """1s 720p H.264 MP4 with [10, 244] clamped halo + burned-in ASS subtitle has 0 pure-white pixels and passes QA."""
        ffmpeg = shutil.which("ffmpeg")
        self.assertIsNotNone(ffmpeg, "ffmpeg is required for H.264 + libass integration test")

        width, height, fps = 1280, 720, 24
        comp = aso.SatsueiCompositor(
            width, height, preset="divine_celestial", profile="warm_crayon", backend="cpu"
        )

        with tempfile.TemporaryDirectory(prefix="g1_h264_halo_") as tmpdir:
            tmp = Path(tmpdir)
            frames_dir = tmp / "frames"
            frames_dir.mkdir(parents=True, exist_ok=True)

            for idx in range(fps):
                raw_rgb = _draw_clamped_halo_frame_rgb(width, height, idx)
                graded_rgb = comp.apply_frame(raw_rgb, frame_idx=idx)
                self.assertGreaterEqual(int(graded_rgb.min()), 10)
                self.assertLessEqual(int(graded_rgb.max()), 244)
                Image.fromarray(graded_rgb, mode="RGB").save(frames_dir / f"frame_{idx:04d}.png")

            ass_path = tmp / "halo_sub.ass"
            ase.write_ass_subtitles(
                [(0.0, 1.0, "दिव्य ज्योति प्रकट हुई — The sacred radiance awakened!")],
                ass_path,
                width=width,
                height=height,
                font_size=36,
                margin_v=34,
            )
            vf_filter = ase.build_ffmpeg_ass_filter(ass_path, fontsdir=ase.DEFAULT_FONTS_DIR)
            out_mp4 = tmp / "halo_720p_h264.mp4"

            cmd = [
                str(ffmpeg),
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-framerate",
                str(fps),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-vf",
                vf_filter,
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                str(out_mp4),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"ffmpeg H.264 + libass failed: {proc.stderr}")
            self.assertTrue(out_mp4.is_file())

            report = qa_repair.run_tier1_qa(out_mp4, style_profile="warm_crayon")
            self.assertEqual(
                report["metrics"]["pure_white_pixels"],
                0,
                f"Expected 0 pure-white pixels after H.264 encode, got {report['metrics']}",
            )
            self.assertEqual(
                report["metrics"]["pure_black_pixels"],
                0,
                f"Expected 0 pure-black pixels after H.264 encode, got {report['metrics']}",
            )
            self.assertTrue(report["passed"], f"Expected Tier-1 QA pass, got defects: {report['defects']}")

    def test_04_codec_ringing_tolerance_threshold_behavior(self) -> None:
        """codec_ringing_tolerance_pct=0.005 allows tiny <0.005% ringing, fails >0.1% violations, and 0.0 is strict."""
        ffmpeg = shutil.which("ffmpeg")
        self.assertIsNotNone(ffmpeg)

        width, height, n_frames = 640, 360, 16
        # Total pixels across 16 frames = 640 * 360 * 16 = 3,686,400.
        # 12 pure-white pixels on frame 0 only = 12 / 3,686,400 * 100 = 0.000326% (< 0.005%).
        # A 30x30 pure-white block on every frame = 900 / 230,400 * 100 = 0.39% (> 0.1%).
        with tempfile.TemporaryDirectory(prefix="g1_ringing_") as tmpdir:
            tmp = Path(tmpdir)
            tiny_dir = tmp / "tiny"
            large_dir = tmp / "large"
            tiny_dir.mkdir()
            large_dir.mkdir()

            for idx in range(n_frames):
                rgb = _draw_clamped_halo_frame_rgb(width, height, idx)
                rgb = np.clip(rgb, 24, 228)

                tiny_rgb = rgb.copy()
                if idx == 0:
                    # 4x3 = 12 pure white pixels (0.00033% of sampled pixels)
                    tiny_rgb[10:13, 10:14] = (255, 255, 255)
                Image.fromarray(tiny_rgb, mode="RGB").save(tiny_dir / f"f_{idx:04d}.png")

                large_rgb = rgb.copy()
                large_rgb[10:40, 10:40] = (255, 255, 255)
                Image.fromarray(large_rgb, mode="RGB").save(large_dir / f"f_{idx:04d}.png")

            # Use lossless H.264 (qp 0, yuv444p -> or ffv1 in mkv / libx264rgb) so exact pixel counts survive encode
            tiny_mp4 = tmp / "tiny_ringing.mp4"
            large_mp4 = tmp / "large_violation.mp4"
            for src_dir, dst_mp4 in ((tiny_dir, tiny_mp4), (large_dir, large_mp4)):
                proc = subprocess.run(
                    [
                        str(ffmpeg),
                        "-y",
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-framerate",
                        "24",
                        "-i",
                        str(src_dir / "f_%04d.png"),
                        "-c:v",
                        "libx264rgb",
                        "-crf",
                        "0",
                        str(dst_mp4),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, f"ffmpeg lossless encode failed: {proc.stderr}")

            # 1) Default tolerance (0.005%) allows tiny sub-threshold ringing
            tiny_default = qa_repair.run_tier1_qa(
                tiny_mp4, style_profile="warm_crayon", codec_ringing_tolerance_pct=0.005
            )
            self.assertGreater(tiny_default["metrics"]["pure_white_pixels"], 0)
            self.assertLess(tiny_default["metrics"]["pure_white_pct"], 0.005)
            self.assertIn("pure_black_pct", tiny_default["metrics"])
            self.assertIn("pure_white_pct", tiny_default["metrics"])
            self.assertNotIn(
                "PALETTE_CLIPPING_DETECTED",
                [d["code"] for d in tiny_default["defects"]],
            )
            self.assertTrue(tiny_default["passed"], f"Unexpected defects: {tiny_default['defects']}")

            # 2) Strict 0.0 tolerance fails even tiny ringing
            tiny_strict = qa_repair.run_tier1_qa(
                tiny_mp4, style_profile="warm_crayon", codec_ringing_tolerance_pct=0.0
            )
            self.assertFalse(tiny_strict["passed"])
            self.assertIn("PALETTE_CLIPPING_DETECTED", [d["code"] for d in tiny_strict["defects"]])

            # 3) Raw PNG input always enforces strict 0-pixel check even with default tolerance
            raw_png_report = qa_repair.run_tier1_qa(
                tiny_dir / "f_0000.png", style_profile="warm_crayon", codec_ringing_tolerance_pct=0.005
            )
            self.assertFalse(raw_png_report["passed"])
            self.assertIn("PALETTE_CLIPPING_DETECTED", [d["code"] for d in raw_png_report["defects"]])

            # 4) Large pure-white violation (> 0.1%) fails under 0.005% tolerance
            large_report = qa_repair.run_tier1_qa(
                large_mp4, style_profile="warm_crayon", codec_ringing_tolerance_pct=0.005
            )
            self.assertGreater(large_report["metrics"]["pure_white_pct"], 0.1)
            self.assertFalse(large_report["passed"])
            self.assertIn("PALETTE_CLIPPING_DETECTED", [d["code"] for d in large_report["defects"]])

    def test_05_all_emitted_repair_patch_paths_match_shotspec_and_apply_nested(self) -> None:
        """All emitted suggested_patch_ops use /camera/... or valid ShotSpec fields and apply cleanly to dicts."""
        w, h, n = 480, 270, 24
        with tempfile.TemporaryDirectory(prefix="g1_patches_") as tmpdir:
            tmp = Path(tmpdir)

            # Frozen clip
            static_rgb = np.clip(_draw_clamped_halo_frame_rgb(w, h, 0), 24, 228)
            static_bgr = cv2.cvtColor(static_rgb, cv2.COLOR_RGB2BGR)
            frozen_mp4 = _write_mp4_cv([static_bgr.copy() for _ in range(n)], tmp / "frozen.mp4")

            # Animated clip
            anim_bgrs = [
                cv2.cvtColor(np.clip(_draw_clamped_halo_frame_rgb(w, h, i), 24, 228), cv2.COLOR_RGB2BGR)
                for i in range(n)
            ]
            anim_mp4 = _write_mp4_cv(anim_bgrs, tmp / "anim.mp4")

            # Jitter clip
            jitter_bgrs = []
            for i in range(n):
                shift = 90 if i % 2 == 0 else -90
                fr = np.full((h, w, 3), (180, 200, 212), dtype=np.uint8)
                cv2.circle(fr, (w // 2 + shift, h // 2), 45, (60, 100, 190), -1)
                jitter_bgrs.append(fr)
            jitter_mp4 = _write_mp4_cv(jitter_bgrs, tmp / "jitter.mp4")

            # Palette-clipped clip (large pure-white + pure-black blocks so lossy mp4v keeps >0.1% clipped)
            clipped_bgrs = []
            for fr in anim_bgrs:
                cfr = fr.copy()
                cfr[10:90, 10:90] = (255, 255, 255)
                cfr[10:90, 100:180] = (0, 0, 0)
                clipped_bgrs.append(cfr)
            clipped_mp4 = _write_mp4_cv(clipped_bgrs, tmp / "clipped.mp4")

            # Hot audio clip
            hot_audio_mp4 = _mux_hot_sine_audio(anim_mp4, tmp / "hot_audio.mp4", duration_s=1.0)

            r_freeze = qa_repair.run_tier1_qa(frozen_mp4, style_profile="warm_crayon")
            r_jitter = qa_repair.run_tier1_qa(jitter_mp4, style_profile="warm_crayon", max_jitter_px=5.0)
            r_palette = qa_repair.run_tier1_qa(clipped_mp4, style_profile="warm_crayon")
            r_audio = qa_repair.run_tier1_qa(hot_audio_mp4, style_profile="warm_crayon", max_true_peak_db=-0.8)

            # Verify exact paths for each defect
            freeze_ops = next(d for d in r_freeze["defects"] if d["code"] == "FREEZE_FRAME_DETECTED")["suggested_patch_ops"]
            self.assertEqual(
                freeze_ops,
                [
                    {"op": "replace", "path": "/camera/zoom_end", "value": 1.12},
                    {"op": "replace", "path": "/camera/pan_end_xy", "value": [28.0, -4.0]},
                ],
            )

            jitter_ops = next(d for d in r_jitter["defects"] if d["code"] == "EXCESSIVE_JITTER_DETECTED")["suggested_patch_ops"]
            self.assertEqual(
                jitter_ops,
                [{"op": "replace", "path": "/camera/handheld_amp_px", "value": 0.5}],
            )

            palette_ops = next(d for d in r_palette["defects"] if d["code"] == "PALETTE_CLIPPING_DETECTED")["suggested_patch_ops"]
            self.assertEqual(
                palette_ops,
                [{"op": "replace", "path": "/palette_safe_clamp", "value": True}],
            )

            audio_ops = next(d for d in r_audio["defects"] if d["code"] == "AUDIO_TRUE_PEAK_EXCEEDED")["suggested_patch_ops"]
            self.assertEqual(len(audio_ops), 1)
            self.assertEqual(audio_ops[0]["op"], "replace")
            self.assertEqual(audio_ops[0]["path"], "/audio_gain_db")
            self.assertIsInstance(audio_ops[0]["value"], float)

            # Assert EVERY emitted patch path across all reports is valid
            for report in (r_freeze, r_jitter, r_palette, r_audio):
                for defect in report["defects"]:
                    for op in defect["suggested_patch_ops"]:
                        self.assertTrue(
                            _is_valid_repair_path(op["path"]),
                            f"Invalid repair path emitted: {op!r}",
                        )

            # Verify run_self_repair_loop safely handles nested /camera/* paths on a dict WITHOUT 'camera'
            partial_spec = {"shot_id": "sh_nested_01", "duration_s": 1.0, "style_profile": "warm_crayon"}

            def render_fn(spec: dict, attempt: int) -> Path:
                cam = spec.get("camera") or {}
                if float(cam.get("zoom_end", 1.0)) > 1.05:
                    return anim_mp4
                return frozen_mp4

            loop_res = qa_repair.run_self_repair_loop(
                shot_id="sh_nested_01",
                shot_spec=partial_spec,
                scene_spec=None,
                render_fn=render_fn,
                max_retries=3,
                cache_dir=tmp / "cache_nested",
            )
            self.assertEqual(loop_res["status"], "PASSED")
            self.assertEqual(loop_res["attempts"], 2)
            self.assertEqual(loop_res["final_shot_spec"]["camera"]["zoom_end"], 1.12)
            self.assertEqual(loop_res["final_shot_spec"]["camera"]["pan_end_xy"], [28.0, -4.0])
            for op in loop_res["history"][0]["patch_ops"]:
                self.assertTrue(_is_valid_repair_path(op["path"]))

            # Verify attempt-counter fallback path on repeated unfixable freeze
            broken_res = qa_repair.run_self_repair_loop(
                shot_id="sh_broken_02",
                shot_spec={"shot_id": "sh_broken_02", "duration_s": 1.0, "camera": {"zoom_end": 1.12, "pan_end_xy": [28.0, -4.0]}},
                scene_spec=None,
                render_fn=lambda spec, attempt: frozen_mp4,
                max_retries=2,
                cache_dir=tmp / "cache_broken",
            )
            self.assertEqual(broken_res["status"], "ESCALATED_MAX_RETRIES")
            self.assertEqual(broken_res["final_shot_spec"]["qa_repair_attempt"], 1)
            for h_entry in broken_res["history"]:
                for op in h_entry["patch_ops"]:
                    self.assertTrue(_is_valid_repair_path(op["path"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
