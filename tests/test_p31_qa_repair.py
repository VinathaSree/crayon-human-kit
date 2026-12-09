#!/usr/bin/env python3
"""Unit tests for Phase 3.1 autonomous_qa_repair.py (Kit v122.0.0)."""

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

import autonomous_qa_repair as qa_repair


def _draw_warm_crayon_frame(
    width: int,
    height: int,
    *,
    cx: int,
    cy: int,
    sun_x: int,
    bg_bgr: tuple[int, int, int] = (204, 224, 236),
) -> np.ndarray:
    """Render a warm-crayon synthetic BGR frame with zero pure black/white pixels."""
    frame = np.empty((height, width, 3), dtype=np.uint8)
    frame[:, :] = bg_bgr

    # Warm horizon ground band (soft ochre-sienna)
    horizon_y = int(height * 0.68)
    frame[horizon_y:, :] = (132, 168, 196)

    # Subtle textured crayon stripes on ground so optical flow has rich gradients
    for stripe_x in range(0, width, 24):
        cv2.line(
            frame,
            (stripe_x, horizon_y),
            (stripe_x + 12, height - 1),
            (116, 150, 178),
            thickness=3,
        )

    # Warm saffron sun moving gently
    cv2.circle(frame, (sun_x, int(height * 0.24)), 28, (86, 186, 232), thickness=-1)
    cv2.circle(frame, (sun_x, int(height * 0.24)), 28, (64, 134, 188), thickness=3)

    # Warm terracotta character/shape with soft umber outline
    cv2.circle(frame, (cx, cy), 42, (68, 102, 198), thickness=-1)
    cv2.circle(frame, (cx, cy), 42, (42, 54, 72), thickness=4)
    cv2.rectangle(
        frame,
        (cx - 26, cy + 40),
        (cx + 26, cy + 88),
        (92, 142, 212),
        thickness=-1,
    )
    cv2.rectangle(
        frame,
        (cx - 26, cy + 40),
        (cx + 26, cy + 88),
        (42, 54, 72),
        thickness=3,
    )
    return frame


def _write_mp4_from_frames(frames: list[np.ndarray], out_path: Path, fps: int = 24) -> Path:
    """Encode a list of BGR frames to MP4 via OpenCV."""
    h, w = frames[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(out_path), fourcc, float(fps), (w, h))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open cv2.VideoWriter for {out_path}")
    try:
        for fr in frames:
            writer.write(fr)
    finally:
        writer.release()
    return out_path


def _mux_sine_audio(video_mp4: Path, out_mp4: Path, *, amplitude: float, duration_s: float = 1.5) -> Path:
    """Mux a synthetic 440Hz sine tone at exact linear ``amplitude`` into ``video_mp4``."""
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
        f"aevalsrc={amplitude}*sin(2*PI*440*t):s=48000:d={duration_s}",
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


class TestP31AutonomousQARepair(unittest.TestCase):
    """Comprehensive tests for Tier-1 QA, 3x3 contact sheet, and self-repair loop."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = Path(tempfile.mkdtemp(prefix="p31_qa_repair_"))
        cls.fps = 24
        cls.n_frames = 36  # 1.5s @ 24fps
        cls.width = 480
        cls.height = 270

        # 1. Frozen 1.5s MP4 (36 identical warm-crayon frames)
        static_frame = _draw_warm_crayon_frame(cls.width, cls.height, cx=160, cy=135, sun_x=360)
        cls.frozen_mp4 = _write_mp4_from_frames(
            [static_frame.copy() for _ in range(cls.n_frames)],
            cls._tmpdir / "frozen_1p5s.mp4",
            fps=cls.fps,
        )

        # 2. Animated 1.5s MP4 (smoothly moving warm-crayon shape across frame)
        anim_frames: list[np.ndarray] = []
        for idx in range(cls.n_frames):
            cx = 90 + int(round(idx * 8.0))
            cy = 125 + int(round(14.0 * np.sin(idx * 0.25)))
            sun_x = 380 - int(round(idx * 2.0))
            anim_frames.append(
                _draw_warm_crayon_frame(cls.width, cls.height, cx=cx, cy=cy, sun_x=sun_x)
            )
        cls.animated_mp4 = _write_mp4_from_frames(
            anim_frames,
            cls._tmpdir / "animated_1p5s.mp4",
            fps=cls.fps,
        )

        # 3. Clipped-palette animated MP4 (contains pure black & pure white blocks)
        clipped_frames: list[np.ndarray] = []
        for fr in anim_frames:
            cfr = fr.copy()
            cfr[10:26, 10:26] = (0, 0, 0)
            cfr[10:26, 30:46] = (255, 255, 255)
            clipped_frames.append(cfr)
        cls.clipped_mp4 = _write_mp4_from_frames(
            clipped_frames,
            cls._tmpdir / "clipped_1p5s.mp4",
            fps=cls.fps,
        )

        # 4. High-jitter MP4 (large alternating jumps every frame)
        jitter_frames: list[np.ndarray] = []
        for idx in range(cls.n_frames):
            shift = 90 if (idx % 2 == 0) else -90
            fr = _draw_warm_crayon_frame(
                cls.width, cls.height, cx=240 + shift, cy=135, sun_x=240 - shift
            )
            jitter_frames.append(fr)
        cls.jitter_mp4 = _write_mp4_from_frames(
            jitter_frames,
            cls._tmpdir / "jitter_1p5s.mp4",
            fps=cls.fps,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def test_tier1_qa_detects_freeze_frame(self) -> None:
        report = qa_repair.run_tier1_qa(self.frozen_mp4, style_profile="warm_crayon")
        self.assertFalse(report["passed"])
        self.assertEqual(report["tier"], 1)
        self.assertEqual(report["style_profile"], "warm_crayon")

        codes = [d["code"] for d in report["defects"]]
        self.assertIn("FREEZE_FRAME_DETECTED", codes)
        self.assertGreater(report["metrics"]["max_static_run_frames"], 12)
        self.assertEqual(report["metrics"]["frame_count"], self.n_frames)

        freeze_defect = next(d for d in report["defects"] if d["code"] == "FREEZE_FRAME_DETECTED")
        self.assertTrue(len(freeze_defect["suggested_patch_ops"]) >= 1)
        self.assertIn("op", freeze_defect["suggested_patch_ops"][0])
        self.assertIn("path", freeze_defect["suggested_patch_ops"][0])

    def test_tier1_qa_passes_animated_warm_crayon_zero_clipping(self) -> None:
        report = qa_repair.run_tier1_qa(self.animated_mp4, style_profile="warm_crayon")
        self.assertTrue(report["passed"], f"Expected PASS, got defects: {report['defects']}")
        self.assertEqual(report["defects"], [])
        self.assertEqual(report["metrics"]["pure_black_pixels"], 0)
        self.assertEqual(report["metrics"]["pure_white_pixels"], 0)
        self.assertGreater(report["metrics"]["mean_flow_px"], 0.08)
        self.assertLessEqual(report["metrics"]["max_static_run_frames"], 12)

    def test_tier1_qa_palette_clipping_warm_crayon_vs_theatrical(self) -> None:
        warm_report = qa_repair.run_tier1_qa(self.clipped_mp4, style_profile="warm_crayon")
        self.assertFalse(warm_report["passed"])
        self.assertIn("PALETTE_CLIPPING_DETECTED", [d["code"] for d in warm_report["defects"]])

        # The two 16x16 blocks are ~0.4% of 480x270, well under theatrical_anime's 2% ceiling
        theatrical_report = qa_repair.run_tier1_qa(self.clipped_mp4, style_profile="theatrical_anime")
        self.assertNotIn(
            "PALETTE_CLIPPING_DETECTED",
            [d["code"] for d in theatrical_report["defects"]],
        )

    def test_tier1_qa_excessive_jitter_detection(self) -> None:
        report = qa_repair.run_tier1_qa(
            self.jitter_mp4,
            style_profile="warm_crayon",
            max_jitter_px=5.0,
        )
        self.assertFalse(report["passed"])
        codes = [d["code"] for d in report["defects"]]
        self.assertIn("EXCESSIVE_JITTER_DETECTED", codes)
        jitter_defect = next(d for d in report["defects"] if d["code"] == "EXCESSIVE_JITTER_DETECTED")
        paths = [op["path"] for op in jitter_defect["suggested_patch_ops"]]
        self.assertIn("/camera/handheld_amp_px", paths)

    def test_tier1_qa_audio_true_peak_check(self) -> None:
        hot_audio_mp4 = _mux_sine_audio(
            self.animated_mp4,
            self._tmpdir / "animated_hot_audio.mp4",
            amplitude=0.98,
        )
        report = qa_repair.run_tier1_qa(
            hot_audio_mp4,
            style_profile="warm_crayon",
            max_true_peak_db=-0.8,
        )
        self.assertTrue(report["metrics"]["has_audio"])
        self.assertIsNotNone(report["metrics"]["audio_input_tp"])
        self.assertGreater(report["metrics"]["audio_input_tp"], -0.8)
        self.assertFalse(report["passed"])
        self.assertIn("AUDIO_TRUE_PEAK_EXCEEDED", [d["code"] for d in report["defects"]])

        clean_audio_mp4 = _mux_sine_audio(
            self.animated_mp4,
            self._tmpdir / "animated_clean_audio.mp4",
            amplitude=0.40,
        )
        clean_report = qa_repair.run_tier1_qa(
            clean_audio_mp4,
            style_profile="warm_crayon",
            max_true_peak_db=-0.8,
        )
        self.assertTrue(clean_report["metrics"]["has_audio"])
        self.assertLessEqual(clean_report["metrics"]["audio_input_tp"], -0.8)
        self.assertTrue(clean_report["passed"], f"Unexpected defects: {clean_report['defects']}")

    def test_build_3x3_contact_sheet_zero_black_white_pixels(self) -> None:
        out_png = Path("/tmp/p31_3x3_contact_sheet_check.png")
        if out_png.exists():
            out_png.unlink()

        returned = qa_repair.build_3x3_contact_sheet(
            self.animated_mp4,
            out_png,
            shot_id="SH01_WARM_CRAYON_CHECK",
        )
        self.assertEqual(returned, out_png)
        self.assertTrue(out_png.is_file())
        self.assertGreater(out_png.stat().st_size, 0)

        img = np.asarray(Image.open(out_png).convert("RGB"), dtype=np.uint8)
        pure_black = int(np.count_nonzero(np.all(img == 0, axis=2)))
        pure_white = int(np.count_nonzero(np.all(img == 255, axis=2)))
        self.assertEqual(pure_black, 0, f"Found {pure_black} pure-black pixels in contact sheet")
        self.assertEqual(pure_white, 0, f"Found {pure_white} pure-white pixels in contact sheet")

        # Verify warm dark umber canvas background in top-left corner pixel
        self.assertEqual(tuple(int(c) for c in img[0, 0]), (28, 22, 18))

    def test_self_repair_loop_auto_heals_on_attempt_2(self) -> None:
        cache_dir = self._tmpdir / "cache_auto_heal"
        cache_dir.mkdir(parents=True, exist_ok=True)

        initial_spec = {
            "shot_id": "sh_heal_01",
            "duration_s": 1.5,
            "style_profile": "warm_crayon",
            "camera": {"zoom_end": 1.0, "pan_end_xy": [0.0, 0.0]},
        }

        # Seed a dummy cache artifact matching the initial cache key to verify invalidation
        initial_key = qa_repair._compute_cache_key("sh_heal_01", initial_spec, None)
        stale_file = cache_dir / f"shot_{initial_key}.mp4"
        stale_file.write_bytes(b"stale-frozen-cache")

        def render_fn(spec: dict, attempt: int) -> Path:
            # Attempt 1 has camera.zoom_end == 1.0 -> renders frozen clip.
            # After RFC-6902 shot_patch replaces /camera/zoom_end -> renders animated clip.
            if float((spec.get("camera") or {}).get("zoom_end", 1.0)) > 1.05:
                return self.animated_mp4
            return self.frozen_mp4

        result = qa_repair.run_self_repair_loop(
            shot_id="sh_heal_01",
            shot_spec=initial_spec,
            scene_spec=None,
            render_fn=render_fn,
            max_retries=3,
            cache_dir=cache_dir,
        )

        self.assertEqual(result["status"], "PASSED")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["max_retries"], 3)
        self.assertEqual(len(result["history"]), 2)

        # Attempt 1 failed with FREEZE_FRAME_DETECTED and invalidated the 16-hex cache key
        h1 = result["history"][0]
        self.assertFalse(h1["passed"])
        self.assertIn("FREEZE_FRAME_DETECTED", [d["code"] for d in h1["qa"]["defects"]])
        self.assertTrue(h1["cache_invalidated"])
        self.assertNotEqual(h1["old_cache_key"], h1["new_cache_key"])
        self.assertEqual(len(h1["old_cache_key"]), 16)
        self.assertEqual(len(h1["new_cache_key"]), 16)
        self.assertFalse(stale_file.exists(), "Old cache entry should be invalidated on patch")

        # Attempt 2 passed with patched spec
        h2 = result["history"][1]
        self.assertTrue(h2["passed"])
        self.assertEqual(h2["cache_key"], h1["new_cache_key"])
        self.assertGreater(float(result["final_shot_spec"]["camera"]["zoom_end"]), 1.05)
        self.assertTrue(result["final_qa"]["passed"])

    def test_self_repair_loop_circuit_breaker_escalates_at_max_retries(self) -> None:
        cache_dir = self._tmpdir / "cache_breaker"
        cache_dir.mkdir(parents=True, exist_ok=True)

        initial_spec = {
            "shot_id": "sh_broken_99",
            "duration_s": 1.5,
            "style_profile": "warm_crayon",
            "camera_push_pct": 0.0,
        }

        call_count = 0

        def always_frozen_render(spec: dict, attempt: int) -> Path:
            nonlocal call_count
            call_count += 1
            return self.frozen_mp4

        result = qa_repair.run_self_repair_loop(
            shot_id="sh_broken_99",
            shot_spec=initial_spec,
            scene_spec=None,
            render_fn=always_frozen_render,
            max_retries=3,
            cache_dir=cache_dir,
        )

        self.assertEqual(result["status"], "ESCALATED_MAX_RETRIES")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(result["max_retries"], 3)
        self.assertEqual(call_count, 3)
        self.assertEqual(len(result["history"]), 3)
        self.assertFalse(result["final_qa"]["passed"])


if __name__ == "__main__":
    unittest.main()
