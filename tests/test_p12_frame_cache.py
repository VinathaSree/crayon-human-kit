#!/usr/bin/env python3
"""
tests/test_p12_frame_cache.py — P1.2 Content-Addressed Frame Cache Tests for parallel_vector_renderer.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import parallel_vector_renderer as pvr


def _make_rama_specs(uid_prefix: str = "cold") -> List[Dict[str, Any]]:
    clip_us = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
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
            "width": 540,
            "height": 540,
            "prebake_rim": True,
            "uid": f"{uid_prefix}_{i:03d}",
        }
        for i, u in enumerate(clip_us)
    ]


class TestP12FrameCache(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory(prefix="kit_p12_cache_")
        self.cache_dir = Path(self._tmpdir.name)
        pvr.reset_frame_cache_stats(clear_memory=True)

    def tearDown(self) -> None:
        pvr.reset_frame_cache_stats(clear_memory=True)
        self._tmpdir.cleanup()

    def test_compute_frame_cache_key_deterministic_and_ignores_uid(self) -> None:
        spec_a = _make_rama_specs("shotA")[0]
        spec_b = _make_rama_specs("shotB")[0]
        key_a = pvr.compute_frame_cache_key(spec_a)
        key_b = pvr.compute_frame_cache_key(spec_b)

        self.assertEqual(len(key_a), 16)
        self.assertRegex(key_a, r"^[0-9a-f]{16}$")
        self.assertEqual(key_a, key_b, "Volatile uid must not affect cache key")

        spec_c = dict(spec_a, clip_u=0.25)
        self.assertNotEqual(key_a, pvr.compute_frame_cache_key(spec_c))

        spec_d = dict(spec_a, prebake_rim=False)
        self.assertNotEqual(key_a, pvr.compute_frame_cache_key(spec_d))

        spec_e = dict(spec_a, head_tilt=12.5)
        self.assertNotEqual(key_a, pvr.compute_frame_cache_key(spec_e))

    def test_cold_vs_warm_6_frame_rama_speedup_and_pixel_equality(self) -> None:
        specs_cold = _make_rama_specs(uid_prefix="cold")
        specs_warm = _make_rama_specs(uid_prefix="warm")  # different uids, same poses

        # Cold pass
        pvr.reset_frame_cache_stats(clear_memory=True)
        t0 = time.perf_counter()
        cold_frames = pvr.render_character_sequence_parallel(
            specs_cold,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
        )
        cold_s = time.perf_counter() - t0
        cold_stats = pvr.get_frame_cache_stats()

        self.assertEqual(len(cold_frames), 6)
        self.assertEqual(cold_stats["misses"], 6)
        self.assertEqual(cold_stats["hits"], 0)
        self.assertEqual(cold_stats["cache_dir"], str(self.cache_dir.resolve()))

        # Verify 6 atomic .npy files were written to disk
        npy_files = list(self.cache_dir.glob("*.npy"))
        self.assertEqual(len(npy_files), 6)
        for frame in cold_frames:
            self.assertEqual(frame.shape, (540, 540, 4))
            self.assertEqual(frame.dtype, np.uint8)

        # Warm pass (memory + disk cache active)
        pvr.reset_frame_cache_stats(clear_memory=False)
        t1 = time.perf_counter()
        warm_frames = pvr.render_character_sequence_parallel(
            specs_warm,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
        )
        warm_s = time.perf_counter() - t1
        warm_stats = pvr.get_frame_cache_stats()

        self.assertEqual(len(warm_frames), 6)
        self.assertEqual(warm_stats["hits"], 6)
        self.assertEqual(warm_stats["misses"], 0)
        self.assertAlmostEqual(warm_stats["hit_rate"], 1.0, places=4)

        for idx, (c_arr, w_arr) in enumerate(zip(cold_frames, warm_frames)):
            self.assertTrue(
                np.array_equal(c_arr, w_arr),
                f"Frame {idx} mismatch between cold and warm pass",
            )

        speedup = cold_s / max(warm_s, 1e-9)
        print(
            f"\n[P1.2 Frame Cache Benchmark — Memory+Disk Warm] "
            f"cold={cold_s:.4f}s | warm={warm_s:.4f}s | speedup={speedup:.1f}x"
        )
        self.assertGreaterEqual(
            speedup,
            3.0,
            f"Expected >= 3.0x speedup, got {speedup:.2f}x (cold={cold_s:.4f}s, warm={warm_s:.4f}s)",
        )

        # Disk-only warm pass (simulate fresh process by clearing memory LRU)
        pvr.reset_frame_cache_stats(clear_memory=True)
        t2 = time.perf_counter()
        disk_warm_frames = pvr.render_character_sequence_parallel(
            specs_warm,
            workers=2,
            use_cache=True,
            cache_dir=self.cache_dir,
        )
        disk_warm_s = time.perf_counter() - t2
        disk_stats = pvr.get_frame_cache_stats()

        self.assertEqual(disk_stats["hits"], 6)
        self.assertEqual(disk_stats["disk_hits"], 6)
        self.assertEqual(disk_stats["misses"], 0)
        for idx, (c_arr, d_arr) in enumerate(zip(cold_frames, disk_warm_frames)):
            self.assertTrue(
                np.array_equal(c_arr, d_arr),
                f"Frame {idx} mismatch between cold and disk-warm pass",
            )

        disk_speedup = cold_s / max(disk_warm_s, 1e-9)
        print(
            f"[P1.2 Frame Cache Benchmark — Disk-Only .npy Warm] "
            f"cold={cold_s:.4f}s | disk_warm={disk_warm_s:.4f}s | speedup={disk_speedup:.1f}x"
        )
        self.assertGreaterEqual(
            disk_speedup,
            3.0,
            f"Expected >= 3.0x disk speedup, got {disk_speedup:.2f}x",
        )

    def test_partial_hit_only_renders_misses(self) -> None:
        base_specs = _make_rama_specs(uid_prefix="part")[:2]
        pvr.reset_frame_cache_stats(clear_memory=True)
        first = pvr.render_character_sequence_parallel(
            base_specs, workers=2, use_cache=True, cache_dir=self.cache_dir
        )
        self.assertEqual(pvr.get_frame_cache_stats()["misses"], 2)

        # Mix 2 cached frames + 1 new frame
        mixed_specs = list(base_specs) + [_make_rama_specs(uid_prefix="part")[3]]
        pvr.reset_frame_cache_stats(clear_memory=False)
        mixed = pvr.render_character_sequence_parallel(
            mixed_specs, workers=2, use_cache=True, cache_dir=self.cache_dir
        )
        stats = pvr.get_frame_cache_stats()
        self.assertEqual(len(mixed), 3)
        self.assertEqual(stats["hits"], 2)
        self.assertEqual(stats["misses"], 1)
        self.assertTrue(np.array_equal(first[0], mixed[0]))
        self.assertTrue(np.array_equal(first[1], mixed[1]))

    def test_rasterize_svg_rgba_fast_cache_and_bypass(self) -> None:
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">'
            '<circle cx="100" cy="100" r="80" fill="#d97706"/>'
            "</svg>"
        )
        pvr.reset_frame_cache_stats(clear_memory=True)
        a1 = pvr.rasterize_svg_rgba_fast(
            svg, 200, 200, prebake_rim=True, use_cache=True, cache_dir=self.cache_dir
        )
        self.assertEqual(pvr.get_frame_cache_stats()["misses"], 1)

        a2 = pvr.rasterize_svg_rgba_fast(
            svg, 200, 200, prebake_rim=True, use_cache=True, cache_dir=self.cache_dir
        )
        self.assertEqual(pvr.get_frame_cache_stats()["hits"], 1)
        self.assertTrue(np.array_equal(a1, a2))

        # use_cache=False bypasses cache stats
        before = pvr.get_frame_cache_stats()
        a3 = pvr.rasterize_svg_rgba_fast(
            svg, 200, 200, prebake_rim=True, use_cache=False, cache_dir=self.cache_dir
        )
        after = pvr.get_frame_cache_stats()
        self.assertEqual(before["hits"], after["hits"])
        self.assertEqual(before["misses"], after["misses"])
        self.assertTrue(np.array_equal(a1, a3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
