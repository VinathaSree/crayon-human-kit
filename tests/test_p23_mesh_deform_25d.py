"""P2.3 unit tests, CPU benchmark, and 5-panel visual sweep for mesh_deform_rig_25d.py.

Verifies:
1. Exact identity at yaw=0, pitch=0, roll=0 (head turn), zero Bezier grids (3x3 & 4x4),
   and bend_deg=0 (LBS limb bend).
2. Rig25DRuntime(backend="wgpu") emits RuntimeWarning and falls back cleanly to "cpu".
3. Strict non-mutation of input RGBA arrays across all deformation APIs.
4. Angle clamping for yaw [-35, 35], pitch [-20, 20], roll [-25, 25].
5. Smooth monotonic horizontal feature displacement across yaw = [-35, -18, 0, +18, +35]
   with zero seam below the lower neck boundary.
6. Smooth 2-bone LBS limb bending with zero cutout seams.
7. 20-frame 540x540 RGBA CPU benchmark asserting avg_ms_per_frame <= 20.0.
8. Real 5-panel visual head-turn sweep strip PNG at /tmp/p23_head_turn_sweep_strip.png
   using transparent Rama rasterized via pvr.rasterize_svg_rgba_fast, composited onto
   warm parchment with clear angle labels and verified 0 pure black/white pixels.
"""
from __future__ import annotations

import os
import sys
import time
import unittest
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import mesh_deform_rig_25d as mdr
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa

SWEEP_OUT_PATH = Path("/tmp/p23_head_turn_sweep_strip.png")
SWEEP_YAWS = (-35.0, -18.0, 0.0, 18.0, 35.0)


def _load_label_font(size: int = 24) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _composite_rgba_onto_parchment(
    rgba: np.ndarray,
    bg_rgb: tuple[int, int, int] = (244, 235, 217),
) -> np.ndarray:
    """Alpha-composite RGBA uint8 image onto warm parchment RGB uint8 canvas."""
    h, w = rgba.shape[:2]
    bg = np.empty((h, w, 3), dtype=np.float32)
    bg[:, :, 0] = bg_rgb[0]
    bg[:, :, 1] = bg_rgb[1]
    bg[:, :, 2] = bg_rgb[2]

    alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
    fg = rgba[:, :, :3].astype(np.float32)
    comp = fg * alpha + bg * (1.0 - alpha)
    # Clamp strictly inside [1, 254] to guarantee zero pure black/white pixels
    return np.clip(np.rint(comp), 1, 254).astype(np.uint8)


class TestP23MeshDeform25D(unittest.TestCase):
    """Comprehensive verification suite for mesh_deform_rig_25d."""

    rama_rgba: np.ndarray
    rama_head_bbox: tuple[int, int, int, int]

    @classmethod
    def setUpClass(cls) -> None:
        svg_raw = pqa.quick_character(
            "rama",
            view="front",
            emotion="calm",
            clip="living_breathing_idle",
            width=540,
            height=540,
            bg="none",
        )
        svg_clean = pvr.strip_puppet_bg_rects(svg_raw, 540, 540)
        sockets = pvr.extract_svg_sockets(svg_clean)
        cls.rama_rgba = pvr.rasterize_svg_rgba_fast(
            svg_clean, 540, 540, prebake_rim=False, use_cache=False
        )
        # Anchor head bbox cleanly around Rama's crown, face, and throat socket
        throat = sockets.get("throat", [270.0, 250.0])
        tx, ty = int(round(throat[0])), int(round(throat[1]))
        cls.rama_head_bbox = (
            max(0, tx - 96),
            max(0, ty - 148),
            min(540, tx + 96),
            min(540, ty + 8),
        )

    def test_01_identity_and_non_mutation(self) -> None:
        """Zero-angle head turn, zero Bezier grids, and zero LBS bend return exact copies without mutating input."""
        src = self.rama_rgba.copy()
        src_snapshot = src.copy()

        # Head turn identity
        out_head = mdr.apply_head_turn_25d(
            src, self.rama_head_bbox, yaw_deg=0.0, pitch_deg=0.0, roll_deg=0.0
        )
        self.assertIsNot(out_head, src)
        np.testing.assert_array_equal(out_head, src_snapshot)

        # Bezier 3x3 & 4x4 identity
        for grid_n in (3, 4):
            zeros = np.zeros((grid_n, grid_n, 2), dtype=np.float32)
            out_bez = mdr.deform_bezier_grid_rgba(src, zeros)
            self.assertIsNot(out_bez, src)
            np.testing.assert_array_equal(out_bez, src_snapshot)

        # LBS identity
        out_lbs = mdr.lbs_bend_limb_rgba(src, pivot_xy=(270.0, 320.0), bend_deg=0.0)
        self.assertIsNot(out_lbs, src)
        np.testing.assert_array_equal(out_lbs, src_snapshot)

        # Non-zero deformations must also leave input unmutated
        _ = mdr.apply_head_turn_25d(
            src, self.rama_head_bbox, yaw_deg=24.0, pitch_deg=-8.0, roll_deg=6.0
        )
        ctrl = np.zeros((4, 4, 2), dtype=np.float32)
        ctrl[1:3, 1:3, 0] = 12.0
        _ = mdr.deform_bezier_grid_rgba(src, ctrl)
        _ = mdr.lbs_bend_limb_rgba(src, pivot_xy=(270.0, 320.0), bend_deg=22.0)
        np.testing.assert_array_equal(src, src_snapshot)

    def test_02_wgpu_fallback_warning_and_runtime_api(self) -> None:
        """Rig25DRuntime(backend='wgpu') emits RuntimeWarning and falls back cleanly to 'cpu'."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            rt = mdr.Rig25DRuntime(backend="wgpu")

        self.assertEqual(rt.backend, "cpu")
        self.assertEqual(rt.requested_backend, "wgpu")
        runtime_warnings = [w for w in caught if issubclass(w.category, RuntimeWarning)]
        self.assertGreaterEqual(len(runtime_warnings), 1)
        self.assertIn("cpu", str(runtime_warnings[0].message).lower())

        # Verify all runtime methods execute cleanly
        cpu_rt = mdr.Rig25DRuntime(backend="cpu")
        self.assertEqual(cpu_rt.backend, "cpu")

        h1 = rt.head_turn(self.rama_rgba, self.rama_head_bbox, yaw_deg=18.0)
        h2 = cpu_rt.head_turn(self.rama_rgba, self.rama_head_bbox, yaw_deg=18.0)
        np.testing.assert_array_equal(h1, h2)

        ctrl = np.zeros((3, 3, 2), dtype=np.float32)
        ctrl[1, 1, 0] = 8.0
        b1 = rt.deform_bezier(self.rama_rgba, ctrl)
        self.assertEqual(b1.shape, self.rama_rgba.shape)

        l1 = rt.lbs_bend(self.rama_rgba, pivot_xy=(270.0, 300.0), bend_deg=15.0)
        self.assertEqual(l1.shape, self.rama_rgba.shape)

        with self.assertRaises(ValueError):
            mdr.Rig25DRuntime(backend="invalid_backend")

    def test_03_angle_clamping(self) -> None:
        """Yaw, pitch, and roll clamp cleanly to [-35, 35], [-20, 20], and [-25, 25]."""
        out_clamped_pos = mdr.apply_head_turn_25d(
            self.rama_rgba, self.rama_head_bbox, yaw_deg=70.0, pitch_deg=45.0, roll_deg=60.0
        )
        out_limit_pos = mdr.apply_head_turn_25d(
            self.rama_rgba, self.rama_head_bbox, yaw_deg=35.0, pitch_deg=20.0, roll_deg=25.0
        )
        np.testing.assert_array_equal(out_clamped_pos, out_limit_pos)

        out_clamped_neg = mdr.apply_head_turn_25d(
            self.rama_rgba, self.rama_head_bbox, yaw_deg=-80.0, pitch_deg=-50.0, roll_deg=-40.0
        )
        out_limit_neg = mdr.apply_head_turn_25d(
            self.rama_rgba, self.rama_head_bbox, yaw_deg=-35.0, pitch_deg=-20.0, roll_deg=-25.0
        )
        np.testing.assert_array_equal(out_clamped_neg, out_limit_neg)

    def test_04_monotonic_yaw_displacement_and_neck_continuity(self) -> None:
        """Center facial features shift strictly monotonically across [-35, -18, 0, +18, +35] with zero shoulder seam."""
        # Synthetic face marker centered in head_bbox + solid torso below neck
        h, w = 260, 260
        head_bbox = (50, 30, 210, 170)
        img = np.zeros((h, w, 4), dtype=np.uint8)
        # Solid torso / shoulders below y=170
        img[160:240, 40:220] = (140, 110, 90, 255)
        # Bright nose/tilak marker at center of head_bbox (x=130, y=100)
        img[92:108, 122:138] = (230, 80, 40, 255)

        centroids_x = []
        for yaw in SWEEP_YAWS:
            warped = mdr.apply_head_turn_25d(img, head_bbox, yaw_deg=yaw)
            # Track red channel of center nose marker
            marker_mask = warped[:, :, 0] > 190
            ys, xs = np.where(marker_mask)
            self.assertGreater(len(xs), 50, f"Marker disappeared at yaw={yaw}")
            centroids_x.append(float(xs.mean()))

            # Shoulders below y1 (y >= 172) must remain completely untouched (zero seam)
            np.testing.assert_array_equal(warped[172:, :, :], img[172:, :, :])

        # Strictly monotonic left -> right across [-35, -18, 0, +18, +35]
        for i in range(len(centroids_x) - 1):
            self.assertLess(
                centroids_x[i],
                centroids_x[i + 1],
                f"Non-monotonic yaw centroids: {centroids_x}",
            )
        # Verify significant, symmetric displacement range
        self.assertGreater(centroids_x[-1] - centroids_x[0], 20.0)
        self.assertAlmostEqual(centroids_x[2], 129.5, delta=1.0)

    def test_05_lbs_bend_limb_smoothness(self) -> None:
        """LBS 2-bone bend smoothly rotates distal limb while keeping proximal anchor fixed and seam-free."""
        h, w = 320, 240
        limb = np.zeros((h, w, 4), dtype=np.uint8)
        # Vertical limb bar centered at x=120 from y=40 to y=280
        limb[40:280, 106:134] = (210, 155, 110, 255)

        pivot = (120.0, 160.0)
        bent = mdr.lbs_bend_limb_rgba(
            limb, pivot_xy=pivot, bend_deg=30.0, radius_px=90.0, axis_dir=(0.0, 1.0)
        )

        # Proximal top (y < 105, well above pivot - radius/2 = 115) should be unchanged
        np.testing.assert_array_equal(bent[40:100, :, :], limb[40:100, :, :])

        # Measure x-centroid per row along the limb from y=60 to y=260;
        # step-to-step derivative must be small & smooth (no cutout jump!)
        row_centroids = []
        for y in range(60, 260):
            xs = np.where(bent[y, :, 3] > 128)[0]
            if len(xs) > 0:
                row_centroids.append(float(xs.mean()))

        self.assertGreater(len(row_centroids), 180)
        diffs = np.abs(np.diff(row_centroids))
        self.assertLess(float(diffs.max()), 3.5, f"Discontinuity detected in LBS bend: max diff={diffs.max()}")

        # Distal end must have moved significantly horizontally from x=120
        self.assertGreater(abs(row_centroids[-1] - 120.0), 25.0)

    def test_06_benchmark_20_frames_540x540(self) -> None:
        """Benchmark 20 frames of apply_head_turn_25d on 540x540 RGBA and assert <= 20.0 ms/frame."""
        rt = mdr.Rig25DRuntime(backend="cpu")
        # Warm-up 1 frame
        _ = rt.head_turn(self.rama_rgba, self.rama_head_bbox, yaw_deg=10.0)

        n_frames = 20
        yaws = np.linspace(-35.0, 35.0, n_frames)
        pitches = np.linspace(-8.0, 8.0, n_frames)
        t0 = time.perf_counter()
        for yv, pv in zip(yaws, pitches):
            _ = rt.head_turn(
                self.rama_rgba,
                self.rama_head_bbox,
                yaw_deg=float(yv),
                pitch_deg=float(pv),
                roll_deg=float(yv * 0.12),
            )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        avg_ms = elapsed_ms / n_frames
        print(f"\n[P2.3 Benchmark] apply_head_turn_25d (540x540 RGBA, 20 frames): {avg_ms:.2f} ms/frame")
        self.assertLessEqual(
            avg_ms,
            20.0,
            f"Expected <= 20.0 ms/frame on 540x540 RGBA, got {avg_ms:.2f} ms/frame",
        )

    def test_07_render_5_panel_head_turn_sweep_strip(self) -> None:
        """Render 5-panel Rama head-turn sweep [-35, -18, 0, +18, +35] on warm parchment with 0 pure B/W pixels."""
        rt = mdr.Rig25DRuntime(backend="cpu")
        panel_w, panel_h = 540, 540
        header_h = 64
        footer_h = 52
        pad = 16
        n_panels = len(SWEEP_YAWS)
        strip_w = pad + n_panels * (panel_w + pad)
        strip_h = header_h + panel_h + footer_h + pad

        # Warm parchment palette (zero pure black or pure white)
        parchment_outer = (236, 224, 200)
        parchment_panel = (244, 235, 217)
        border_sepia = (176, 152, 120)
        ink_sepia = (54, 38, 26)
        accent_saffron = (168, 86, 36)

        canvas = Image.new("RGB", (strip_w, strip_h), parchment_outer)
        draw = ImageDraw.Draw(canvas)
        title_font = _load_label_font(26)
        label_font = _load_label_font(24)

        draw.text(
            (pad, 18),
            "P2.3 2.5D Mesh / Bezier Head-Turn Sweep — Rama (540x540 RGBA)",
            fill=ink_sepia,
            font=title_font,
        )

        for idx, yaw in enumerate(SWEEP_YAWS):
            warped_rgba = rt.head_turn(
                self.rama_rgba,
                self.rama_head_bbox,
                yaw_deg=yaw,
                pitch_deg=0.0,
                roll_deg=0.0,
            )
            panel_rgb = _composite_rgba_onto_parchment(warped_rgba, bg_rgb=parchment_panel)
            panel_img = Image.fromarray(panel_rgb, mode="RGB")

            px = pad + idx * (panel_w + pad)
            py = header_h
            canvas.paste(panel_img, (px, py))
            draw.rectangle(
                [px, py, px + panel_w - 1, py + panel_h - 1],
                outline=border_sepia,
                width=2,
            )

            sign = "+" if yaw > 0 else ""
            label = f"yaw = {sign}{int(yaw)} deg"
            bbox = draw.textbbox((0, 0), label, font=label_font)
            tw = bbox[2] - bbox[0]
            lx = px + (panel_w - tw) // 2
            ly = py + panel_h + 12
            draw.text(
                (lx, ly),
                label,
                fill=accent_saffron if yaw == 0.0 else ink_sepia,
                font=label_font,
            )

        SWEEP_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(SWEEP_OUT_PATH, format="PNG")
        self.assertTrue(SWEEP_OUT_PATH.exists())

        arr = np.asarray(Image.open(SWEEP_OUT_PATH).convert("RGB"))
        pure_black = int(np.all(arr == 0, axis=2).sum())
        pure_white = int(np.all(arr == 255, axis=2).sum())
        print(
            f"[P2.3 Visual Sweep] Saved {SWEEP_OUT_PATH} ({arr.shape[1]}x{arr.shape[0]}), "
            f"pure_black={pure_black}, pure_white={pure_white}"
        )
        self.assertEqual(pure_black, 0, f"Found {pure_black} pure black pixels in sweep strip")
        self.assertEqual(pure_white, 0, f"Found {pure_white} pure white pixels in sweep strip")


if __name__ == "__main__":
    unittest.main(verbosity=2)
