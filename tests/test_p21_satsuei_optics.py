#!/usr/bin/env python3
"""
tests/test_p21_satsuei_optics.py — P2.1 Multi-Pass Satsuei Compositor Tests
===========================================================================
Verifies:
  1. All 6 SATSUEI_PRESETS (`none`, `warm_crayon_cinema`, `dawn_sakuga`,
     `twilight_drama`, `divine_celestial`, `storm_clash`).
  2. Individual Passes 1-4 (non-mutation, light-wrap edge integration,
     bloom/halation highlight glow, cached parafan gradient, center-sharp
     radial CA, deterministic grain, wgpu fallback notice).
  3. Zero pure black (0,0,0) and zero pure white (255,255,255) pixels across
     ALL 6 presets in `profile="warm_crayon"`.
  4. `twilight_drama` in `profile="theatrical_anime"` passes
     `shinchan_style_guardian.audit_frame(..., profile="theatrical_anime")`.
  5. 20-frame 1280x720 benchmark of `SatsueiCompositor(1280, 720, preset="dawn_sakuga")`
     asserting average CPU time <= 35.0 ms/frame.
  6. Real side-by-side A/B comparison PNG at `/tmp/p21_satsuei_ab_compare.png`
     comparing legacy `FastSatsueiLUT` vs new `SatsueiCompositor(preset="dawn_sakuga")`
     on `kurukshetra_battlefield` + `pqa.quick_character("rama", ...)`.
"""
from __future__ import annotations

import sys
import time
import unittest
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import anime_satsuei_optics as aso
import high_detail_backdrop_router as hdbr
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import shinchan_style_guardian as ssg
from sprite_rig_engine import FastSatsueiLUT


EXPECTED_PRESETS = (
    "none",
    "warm_crayon_cinema",
    "dawn_sakuga",
    "twilight_drama",
    "divine_celestial",
    "storm_clash",
)


def _alpha_paste_flat(canvas_rgb: np.ndarray, actor_rgba: np.ndarray, dest_xy: tuple[int, int]) -> np.ndarray:
    """Plain flat alpha-over paste (no lighting wash, no light-wrap) for A/B baseline."""
    out = canvas_rgb.copy()
    ch, cw = out.shape[:2]
    ah, aw = actor_rgba.shape[:2]
    dx, dy = int(dest_xy[0]), int(dest_xy[1])
    x0_c, y0_c = max(0, dx), max(0, dy)
    x1_c, y1_c = min(cw, dx + aw), min(ch, dy + ah)
    if x1_c <= x0_c or y1_c <= y0_c:
        return out
    x0_a, y0_a = x0_c - dx, y0_c - dy
    x1_a, y1_a = x0_a + (x1_c - x0_c), y0_a + (y1_c - y0_c)
    fg = actor_rgba[y0_a:y1_a, x0_a:x1_a, :3].astype(np.float32)
    a = actor_rgba[y0_a:y1_a, x0_a:x1_a, 3:4].astype(np.float32) / 255.0
    bg = out[y0_c:y1_c, x0_c:x1_c].astype(np.float32)
    out[y0_c:y1_c, x0_c:x1_c] = np.clip(np.rint(fg * a + bg * (1.0 - a)), 0, 255).astype(np.uint8)
    return out


class TestP21SatsueiOptics(unittest.TestCase):
    """Comprehensive unit, style-guardian, benchmark, and A/B visual tests for P2.1."""

    @classmethod
    def setUpClass(cls) -> None:
        # Render real Kurukshetra battlefield backdrop + transparent Rama sakuga pose ONCE
        cls.bg_svg, cls.bg_rgb = hdbr.render_high_detail_backdrop(
            "kurukshetra_battlefield", width=1280, height=720
        )
        cls.rama_svg = pqa.quick_character(
            "rama",
            view="3/4",
            emotion="fierce",
            clip="sword_diagonal_slash",
            hold="sword",
            width=540,
            height=540,
            bg="none",
        )
        cls.rama_rgba = pvr.rasterize_svg_rgba_fast(
            cls.rama_svg, 540, 540, prebake_rim=False, use_cache=False
        )

    def test_01_all_six_presets_exist_and_run(self) -> None:
        """All 6 required presets exist in SATSUEI_PRESETS and produce valid RGB frames."""
        for name in EXPECTED_PRESETS:
            self.assertIn(name, aso.SATSUEI_PRESETS)

        small_bg = self.bg_rgb[::2, ::2].copy()
        h, w = small_bg.shape[:2]
        for name in EXPECTED_PRESETS:
            comp = aso.SatsueiCompositor(w, h, preset=name, profile="warm_crayon", backend="cpu")
            out = comp.apply_frame(small_bg, frame_idx=3)
            self.assertEqual(out.shape, small_bg.shape)
            self.assertEqual(out.dtype, np.uint8)
            if name != "none":
                self.assertFalse(
                    np.array_equal(out, small_bg),
                    f"Preset {name!r} should visibly grade the input frame.",
                )

    def test_02_zero_pure_black_and_white_across_all_presets_warm_crayon(self) -> None:
        """Strictly 0 pure black (0,0,0) and 0 pure white (255,255,255) across ALL presets in warm_crayon."""
        h, w = 360, 640
        adv = self.bg_rgb[::2, ::2].copy()
        adv[:60, :120] = 0
        adv[-60:, -120:] = 255
        adv[140:200, 260:380] = 255

        for name in EXPECTED_PRESETS:
            comp = aso.SatsueiCompositor(w, h, preset=name, profile="warm_crayon")
            out = comp.apply_frame(adv, frame_idx=5)
            pure_black = int(np.sum(np.all(out == 0, axis=-1)))
            pure_white = int(np.sum(np.all(out == 255, axis=-1)))
            self.assertEqual(pure_black, 0, f"{name} produced {pure_black} pure black pixels!")
            self.assertEqual(pure_white, 0, f"{name} produced {pure_white} pure white pixels!")
            self.assertGreaterEqual(int(out.min()), 4, f"{name} min channel < 4")
            self.assertLessEqual(int(out.max()), 251, f"{name} max channel > 251")

    def test_03_pass1_actor_wash_and_light_wrap_non_mutating(self) -> None:
        """Pass 1 applies ambient wash + interior edge light-wrap without mutating inputs."""
        bg = np.full((300, 400, 3), (250, 210, 140), dtype=np.uint8)
        actor = np.zeros((160, 160, 4), dtype=np.uint8)
        yy, xx = np.mgrid[0:160, 0:160]
        mask = ((xx - 80) ** 2 + (yy - 80) ** 2) <= (55 ** 2)
        actor[mask] = (60, 90, 140, 255)

        bg_before = bg.copy()
        actor_before = actor.copy()
        wrapped = aso.apply_actor_lighting_wash_and_wrap(
            bg, actor, (120, 70), wash_strength=0.14, wrap_strength=0.36, wrap_radius=11
        )

        self.assertTrue(np.array_equal(bg, bg_before))
        self.assertTrue(np.array_equal(actor, actor_before))
        self.assertEqual(wrapped.shape, actor.shape)
        self.assertEqual(wrapped.dtype, np.uint8)
        self.assertTrue(np.array_equal(wrapped[:, :, 3], actor[:, :, 3]))

        edge_ring = (((xx - 80) ** 2 + (yy - 80) ** 2) <= (55 ** 2)) & (
            ((xx - 80) ** 2 + (yy - 80) ** 2) >= (49 ** 2)
        )
        center_core = ((xx - 80) ** 2 + (yy - 80) ** 2) <= (20 ** 2)
        edge_r = float(wrapped[edge_ring, 0].mean())
        core_r = float(wrapped[center_core, 0].mean())
        self.assertGreater(edge_r, core_r + 8.0, "Expected stronger warm light-wrap on actor edge than core")
        self.assertGreater(core_r, 62.0, "Expected subtle ambient wash on actor interior")

    def test_04_pass2_bloom_and_halation_and_pass3_parafan_and_pass4_ca(self) -> None:
        """Passes 2, 3, 4 each produce expected optical signatures and center-sharp CA."""
        frame = np.full((240, 320, 3), (40, 34, 30), dtype=np.uint8)
        frame[100:140, 140:180] = (250, 245, 235)
        bloomed = aso.apply_filmic_bloom_and_halation(
            frame, threshold=185, bloom_strength=0.28, halation_strength=0.24
        )
        halo_patch = bloomed[100:140, 185:200].astype(np.float32)
        self.assertGreater(float(halo_patch[:, :, 0].mean()), 45.0)
        self.assertGreater(
            float(halo_patch[:, :, 0].mean() - 40.0),
            float(halo_patch[:, :, 2].mean() - 30.0),
            "Halation should scatter more strongly in red than blue.",
        )

        flat = np.full((240, 320, 3), (128, 128, 128), dtype=np.uint8)
        pf = aso.apply_parafan_gradient(
            flat, top_tint_rgb=(80, 90, 210), bottom_tint_rgb=(235, 145, 75), strength=0.22
        )
        top_b = float(pf[:20, :, 2].mean())
        bot_b = float(pf[-20:, :, 2].mean())
        top_r = float(pf[:20, :, 0].mean())
        bot_r = float(pf[-20:, :, 0].mean())
        self.assertGreater(top_b, bot_b + 8.0)
        self.assertGreater(bot_r, top_r + 8.0)

        out_a = aso.apply_radial_ca_and_grade(
            flat, ca_px=0.9, vignette=0.16, grain_amp=3, frame_idx=7, profile="warm_crayon"
        )
        out_b = aso.apply_radial_ca_and_grade(
            flat, ca_px=0.9, vignette=0.16, grain_amp=3, frame_idx=7, profile="warm_crayon"
        )
        out_c = aso.apply_radial_ca_and_grade(
            flat, ca_px=0.9, vignette=0.16, grain_amp=3, frame_idx=8, profile="warm_crayon"
        )
        self.assertTrue(np.array_equal(out_a, out_b), "Same frame_idx must be deterministic")
        self.assertFalse(np.array_equal(out_a, out_c), "Different frame_idx should advance grain")

    def test_05_wgpu_backend_fallback_notice(self) -> None:
        """Requesting backend='wgpu' emits a RuntimeWarning and falls back cleanly to cpu."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            comp = aso.SatsueiCompositor(320, 180, preset="warm_crayon_cinema", backend="wgpu")
        self.assertEqual(comp.backend, "cpu")
        self.assertTrue(
            any("wgpu" in str(w.message).lower() for w in caught),
            "Expected fallback notice warning when backend='wgpu' is requested.",
        )

    def test_06_twilight_drama_passes_theatrical_anime_style_guardian(self) -> None:
        """twilight_drama in profile='theatrical_anime' passes shinchan_style_guardian.audit_frame."""
        comp = aso.SatsueiCompositor(
            1280, 720, preset="twilight_drama", profile="theatrical_anime"
        )
        framed = comp.composite_actor_with_light_wrap(self.bg_rgb, self.rama_rgba, (370, 150))
        graded = comp.apply_frame(framed, frame_idx=4)

        total = graded.shape[0] * graded.shape[1]
        pb_pct = 100.0 * float(np.sum(np.all(graded == 0, axis=-1))) / total
        pw_pct = 100.0 * float(np.sum(np.all(graded == 255, axis=-1))) / total
        self.assertLessEqual(pb_pct, 2.0)
        self.assertLessEqual(pw_pct, 2.0)

        audit = ssg.audit_frame(
            self.bg_svg,
            graded,
            label="P2.1 Twilight Drama (Theatrical Anime)",
            module="anime_satsuei_optics",
            profile="theatrical_anime",
        )
        print(
            f"\n[Style Guardian] twilight_drama (theatrical_anime): "
            f"passed={audit['passed']} score={audit['combined_score']} "
            f"grade={audit['grade']} violations={audit['violations']}"
        )
        self.assertTrue(
            audit["passed"],
            f"Expected twilight_drama theatrical_anime to pass style guardian: {audit['violations']}",
        )

    def test_07_benchmark_20_frames_1280x720_dawn_sakuga(self) -> None:
        """Benchmark 20 frames of SatsueiCompositor(1280, 720, preset='dawn_sakuga') <= 35.0 ms/frame."""
        comp = aso.SatsueiCompositor(1280, 720, preset="dawn_sakuga", profile="warm_crayon")
        scene = comp.composite_actor_with_light_wrap(self.bg_rgb, self.rama_rgba, (370, 150))

        # 2 warmup frames
        _ = comp.apply_frame(scene, frame_idx=0)
        _ = comp.apply_frame(scene, frame_idx=1)

        n_frames = 20
        t0 = time.perf_counter()
        out = scene
        for i in range(n_frames):
            out = comp.apply_frame(scene, frame_idx=i)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        ms_per_frame = elapsed_ms / n_frames

        print(
            f"\n[Benchmark] SatsueiCompositor(1280x720, preset='dawn_sakuga'): "
            f"{ms_per_frame:.2f} ms/frame (avg over {n_frames} frames, total {elapsed_ms:.1f} ms)"
        )
        self.assertEqual(out.shape, (720, 1280, 3))
        self.assertLessEqual(
            ms_per_frame,
            35.0,
            f"SatsueiCompositor too slow: {ms_per_frame:.2f} ms/frame > 35.0 ms/frame limit",
        )

    def test_08_render_ab_visual_comparison_png(self) -> None:
        """Render side-by-side A/B PNG at /tmp/p21_satsuei_ab_compare.png (FastSatsueiLUT vs SatsueiCompositor)."""
        dest_xy = (370, 165)

        # Ensure Rama sprite has transparent background for authentic light-wrap integration
        self.assertEqual(int(self.rama_rgba[0, 0, 3]), 0, "Expected transparent actor background")

        # Left panel: Old flat paste + FastSatsueiLUT
        flat_scene = _alpha_paste_flat(self.bg_rgb, self.rama_rgba, dest_xy)
        old_lut = FastSatsueiLUT(1280, 720, seed=101)
        left_rgb = old_lut.apply(flat_scene, frame_idx=0)

        # Right panel: New SatsueiCompositor(preset="dawn_sakuga") with Pass 1-4
        comp = aso.SatsueiCompositor(1280, 720, preset="dawn_sakuga", profile="warm_crayon", seed=101)
        wrapped_scene = comp.composite_actor_with_light_wrap(self.bg_rgb, self.rama_rgba, dest_xy)
        right_rgb = comp.apply_frame(wrapped_scene, frame_idx=0)

        # Compose 2560x780 side-by-side comparison with header bar
        header_h = 60
        out_img = Image.new("RGB", (2560, 720 + header_h), (34, 24, 18))
        out_img.paste(Image.fromarray(left_rgb, mode="RGB"), (0, header_h))
        out_img.paste(Image.fromarray(right_rgb, mode="RGB"), (1280, header_h))

        draw = ImageDraw.Draw(out_img)
        draw.rectangle([0, 0, 1279, header_h - 1], fill=(56, 40, 28))
        draw.rectangle([1280, 0, 2559, header_h - 1], fill=(74, 42, 24))
        draw.line([(1280, 0), (1280, 720 + header_h)], fill=(235, 198, 128), width=4)
        draw.text(
            (28, 20),
            "BEFORE (A): Flat Actor Paste + Legacy FastSatsueiLUT",
            fill=(244, 232, 206),
        )
        draw.text(
            (1308, 20),
            "AFTER (B): Multi-Pass SatsueiCompositor (dawn_sakuga) -- Wash + Light-Wrap + Bloom/Halation + Parafan + Radial CA",
            fill=(252, 226, 168),
        )

        out_path = Path("/tmp/p21_satsuei_ab_compare.png")
        out_img.save(out_path, format="PNG")
        self.assertTrue(out_path.exists())
        self.assertGreater(out_path.stat().st_size, 100_000)
        print(
            f"\n[A/B Visual] Saved {out_path} ({out_path.stat().st_size:,} bytes, 2560x{720 + header_h})"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
