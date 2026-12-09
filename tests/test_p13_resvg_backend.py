#!/usr/bin/env python3
"""
tests/test_p13_resvg_backend.py — P1.3 resvg Drop-In Fast Rasterizer Backend Tests & Benchmark
"""
from __future__ import annotations

import io
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any, Dict, List
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import parallel_vector_renderer as pvr

COMPARE_PNG_PATH = Path("/tmp/p13_cairosvg_vs_resvg_compare.png")
WARM_PARCHMENT_RGB = (242, 231, 208)


def _make_rama_12_specs(width: int, height: int, uid_prefix: str = "p13") -> List[Dict[str, Any]]:
    clip_us = [round(i / 11.0, 4) for i in range(12)]
    return [
        {
            "actor": "rama",
            "view": "3/4",
            "emotion": "determined",
            "clip": "sword_diagonal_slash",
            "clip_u": u,
            "hold": "sword",
            "blink": 0.0,
            "viseme": "rest",
            "mouth_open": 0.0,
            "width": width,
            "height": height,
            "prebake_rim": True,
            "uid": f"{uid_prefix}_{i:03d}",
        }
        for i, u in enumerate(clip_us)
    ]


def _composite_on_parchment(rgba: np.ndarray) -> np.ndarray:
    h, w = rgba.shape[:2]
    canvas = np.empty((h, w, 3), dtype=np.uint8)
    canvas[:, :] = WARM_PARCHMENT_RGB
    pvr.alpha_composite_rgba_onto_rgb(canvas, rgba, (0, 0))
    return canvas


def _count_pure_black_white(rgb: np.ndarray) -> tuple[int, int]:
    pure_black = int(np.all(rgb == 0, axis=-1).sum())
    pure_white = int(np.all(rgb == 255, axis=-1).sum())
    return pure_black, pure_white


def _save_side_by_side_compare(
    cairo_rgba: np.ndarray,
    resvg_rgba: np.ndarray,
    cairo_ms: float,
    resvg_ms: float,
    speedup: float,
    mae_rgba: float,
    mae_comp: float,
    out_path: Path,
) -> tuple[np.ndarray, np.ndarray]:
    left_rgb = _composite_on_parchment(cairo_rgba)
    right_rgb = _composite_on_parchment(resvg_rgba)
    h, w = left_rgb.shape[:2]
    header_h = 64
    gap = 12

    board = np.empty((header_h + h + 16, w * 2 + gap + 24, 3), dtype=np.uint8)
    board[:, :] = (234, 220, 194)
    board[header_h : header_h + h, 12 : 12 + w] = left_rgb
    board[header_h : header_h + h, 12 + w + gap : 12 + w + gap + w] = right_rgb

    im = Image.fromarray(board, mode="RGB")
    draw = ImageDraw.Draw(im)
    ink = (48, 34, 24)
    accent = (138, 62, 24)

    title = (
        f"P1.3 Rasterizer Compare (rama sword_diagonal_slash 540x540) | "
        f"CairoSVG: {cairo_ms:.1f} ms/f | resvg: {resvg_ms:.1f} ms/f | "
        f"Speedup: {speedup:.2f}x | MAE(RGBA)={mae_rgba:.2f} MAE(Comp)={mae_comp:.2f}"
    )
    draw.text((14, 12), title, fill=accent)
    draw.text((14, 36), f"LEFT: CairoSVG ({cairo_ms:.1f} ms/frame)", fill=ink)
    draw.text((14 + w + gap, 36), f"RIGHT: resvg ({resvg_ms:.1f} ms/frame)", fill=ink)
    im.save(out_path)
    return left_rgb, right_rgb


class TestP13ResvgBackend(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="kit_p13_resvg_")
        self.cache_dir = Path(self._tmpdir.name)
        pvr.reset_frame_cache_stats(clear_memory=True)

    def tearDown(self) -> None:
        pvr.reset_frame_cache_stats(clear_memory=True)
        self._tmpdir.cleanup()

    def test_get_active_raster_backend_resolution(self) -> None:
        self.assertIsNotNone(pvr.resvg_py, "resvg_py must be installed for P1.3 tests")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("KIT_RASTER_BACKEND", None)
            self.assertEqual(pvr.get_active_raster_backend(), "cairosvg")
            self.assertEqual(pvr.get_active_raster_backend("auto"), "cairosvg")
            self.assertEqual(pvr.get_active_raster_backend("resvg"), "resvg")
            self.assertEqual(pvr.get_active_raster_backend("cairosvg"), "cairosvg")

        with mock.patch.dict(os.environ, {"KIT_RASTER_BACKEND": "cairosvg"}, clear=False):
            self.assertEqual(pvr.get_active_raster_backend(), "cairosvg")
            self.assertEqual(pvr.get_active_raster_backend("resvg"), "resvg")

        with mock.patch.object(pvr, "resvg_py", None):
            self.assertEqual(pvr.get_active_raster_backend(), "cairosvg")
            self.assertEqual(pvr.get_active_raster_backend("auto"), "cairosvg")
            self.assertEqual(pvr.get_active_raster_backend("resvg"), "cairosvg")

    def test_cache_key_isolation_between_backends(self) -> None:
        spec = _make_rama_12_specs(540, 540, "iso")[0]
        k_resvg = pvr.compute_frame_cache_key(spec, raster_backend="resvg")
        k_cairo = pvr.compute_frame_cache_key(spec, raster_backend="cairosvg")
        self.assertNotEqual(
            k_resvg,
            k_cairo,
            "resvg and cairosvg cache keys must not collide",
        )

        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">'
            '<circle cx="100" cy="100" r="80" fill="#d97706"/>'
            "</svg>"
        )
        pvr.reset_frame_cache_stats(clear_memory=True)
        _ = pvr.rasterize_svg_rgba_fast(
            svg, 200, 200, use_cache=True, cache_dir=self.cache_dir, raster_backend="cairosvg"
        )
        _ = pvr.rasterize_svg_rgba_fast(
            svg, 200, 200, use_cache=True, cache_dir=self.cache_dir, raster_backend="resvg"
        )
        stats = pvr.get_frame_cache_stats()
        self.assertEqual(stats["misses"], 2)
        self.assertEqual(stats["hits"], 0)
        self.assertEqual(len(list(self.cache_dir.glob("*.npy"))), 2)

    def test_resvg_exception_and_empty_alpha_fallback_to_cairosvg(self) -> None:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">'
            '<circle cx="100" cy="100" r="80" fill="#d97706"/>'
            "</svg>"
        )
        # 1. Exception in resvg_py.svg_to_bytes -> clean CairoSVG fallback
        with mock.patch.object(pvr.resvg_py, "svg_to_bytes", side_effect=RuntimeError("boom")):
            arr = pvr.rasterize_svg_rgba_fast(
                svg, 200, 200, use_cache=False, raster_backend="resvg"
            )
            self.assertEqual(arr.shape, (200, 200, 4))
            self.assertGreater(int((arr[:, :, 3] > 15).sum()), 4000)

        # 2. Blank PNG (nz <= 4000) from resvg_py.svg_to_bytes -> clean CairoSVG fallback
        buf = io.BytesIO()
        Image.new("RGBA", (200, 200), (0, 0, 0, 0)).save(buf, format="PNG")
        blank_png = buf.getvalue()
        with mock.patch.object(pvr.resvg_py, "svg_to_bytes", return_value=blank_png):
            arr = pvr.rasterize_svg_rgba_fast(
                svg, 200, 200, use_cache=False, raster_backend="resvg"
            )
            self.assertEqual(arr.shape, (200, 200, 4))
            self.assertGreater(int((arr[:, :, 3] > 15).sum()), 4000)

    def test_render_character_sequence_with_sockets_supports_backend(self) -> None:
        specs = _make_rama_12_specs(540, 540, "sock")[:2]
        frames, sockets = pvr.render_character_sequence_with_sockets(
            specs,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
            raster_backend="resvg",
        )
        self.assertEqual(len(frames), 2)
        self.assertEqual(len(sockets), 2)
        for arr, sock in zip(frames, sockets):
            self.assertEqual(arr.shape, (540, 540, 4))
            self.assertGreater(int((arr[:, :, 3] > 15).sum()), 4000)
            self.assertIsInstance(sock, dict)
            self.assertGreater(len(sock), 0)

    def test_benchmark_12_cold_rama_frames_540_and_720p_and_visual_parity(self) -> None:
        results: Dict[str, Dict[str, Any]] = {}
        for label, (w, h) in [("540x540", (540, 540)), ("1280x720", (1280, 720))]:
            specs = _make_rama_12_specs(w, h, uid_prefix=f"bench_{w}x{h}")

            t0 = time.perf_counter()
            cairo_frames = pvr.render_character_sequence_parallel(
                specs,
                workers=2,
                use_cache=False,
                raster_backend="cairosvg",
            )
            cairo_s = time.perf_counter() - t0

            t1 = time.perf_counter()
            resvg_frames = pvr.render_character_sequence_parallel(
                specs,
                workers=2,
                use_cache=False,
                raster_backend="resvg",
            )
            resvg_s = time.perf_counter() - t1

            self.assertEqual(len(cairo_frames), 12)
            self.assertEqual(len(resvg_frames), 12)

            cairo_ms = (cairo_s / 12.0) * 1000.0
            resvg_ms = (resvg_s / 12.0) * 1000.0
            speedup = cairo_s / max(resvg_s, 1e-9)

            max_rel_nz_diff = 0.0
            for idx, (c_arr, r_arr) in enumerate(zip(cairo_frames, resvg_frames)):
                self.assertEqual(c_arr.shape, (h, w, 4))
                self.assertEqual(r_arr.shape, (h, w, 4))
                self.assertEqual(r_arr.dtype, np.uint8)
                nz_c = int((c_arr[:, :, 3] > 15).sum())
                nz_r = int((r_arr[:, :, 3] > 15).sum())
                self.assertGreater(nz_c, 4000)
                self.assertGreater(nz_r, 4000)
                rel_diff = abs(nz_r - nz_c) / float(nz_c)
                max_rel_nz_diff = max(max_rel_nz_diff, rel_diff)
                self.assertLessEqual(
                    rel_diff,
                    0.15,
                    f"{label} frame {idx}: resvg nz={nz_r} differs >15% from cairosvg nz={nz_c}",
                )

            print(
                f"\n[P1.3 Benchmark {label} | 12 cold rama frames, workers=2] "
                f"cairosvg={cairo_ms:.1f} ms/f ({cairo_s:.3f}s) | "
                f"resvg={resvg_ms:.1f} ms/f ({resvg_s:.3f}s) | "
                f"speedup={speedup:.2f}x | max_alpha_diff={max_rel_nz_diff * 100:.2f}%"
            )

            results[label] = {
                "cairo_frames": cairo_frames,
                "resvg_frames": resvg_frames,
                "cairo_ms": cairo_ms,
                "resvg_ms": resvg_ms,
                "speedup": speedup,
            }

        # Visual side-by-side comparison PNG on frame 5 (mid-slash) at 540x540
        r540 = results["540x540"]
        c_mid = r540["cairo_frames"][5]
        r_mid = r540["resvg_frames"][5]
        mae_rgba = float(np.abs(c_mid.astype(np.float32) - r_mid.astype(np.float32)).mean())
        left_rgb, right_rgb = _save_side_by_side_compare(
            c_mid,
            r_mid,
            r540["cairo_ms"],
            r540["resvg_ms"],
            r540["speedup"],
            mae_rgba=mae_rgba,
            mae_comp=float(
                np.abs(
                    _composite_on_parchment(c_mid).astype(np.float32)
                    - _composite_on_parchment(r_mid).astype(np.float32)
                ).mean()
            ),
            out_path=COMPARE_PNG_PATH,
        )
        self.assertTrue(COMPARE_PNG_PATH.is_file())

        # Check 0 pure black / pure white pixels on composited panels
        c_blk, c_wht = _count_pure_black_white(left_rgb)
        r_blk, r_wht = _count_pure_black_white(right_rgb)
        print(
            f"[P1.3 Composited Parity] cairo pure_black={c_blk} pure_white={c_wht} | "
            f"resvg pure_black={r_blk} pure_white={r_wht} | saved={COMPARE_PNG_PATH}"
        )
        self.assertEqual(r_blk, 0, f"Expected 0 pure black pixels in resvg composited frame, got {r_blk}")
        self.assertEqual(r_wht, 0, f"Expected 0 pure white pixels in resvg composited frame, got {r_wht}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
