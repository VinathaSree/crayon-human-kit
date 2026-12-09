#!/usr/bin/env python3
"""
tests/test_v131_side_view_left_right.py — Kit v131.0.0 Left/Right Side-View Test Suite
=======================================================================================
Verifies symmetric left/right side-view and 3/4-view support across the full kit:
  1. View + facing alias parsing (`crayon_human.parse_view_and_facing` & `Figure`).
  2. Side-view arm kinematics without double-negation (`facing=-1` vs `facing=+1`).
  3. Pose-engine facing mirror (`skeletal_pose_engine.pose_state_to_figure_kwargs`).
  4. Parallel renderer cache isolation across `facing` and `light_azimuth_deg`.
  5. Left-facing side rasterization and asymmetric iconography (`rama`, `vishnu`).
  6. `EpisodeStudio` 2-shot auto-facing + solo `side_left` (`actor_facing=-1`) MP4 render.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import crayon_human as ch
import episode_studio as es
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import skeletal_pose_engine as spe


_TRANSFORM_CMD_RE = re.compile(
    r"(translate|scale|rotate|skewX|skewY|matrix)\s*\(([^()]*)\)"
)
_NUM_RE = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")


def _ffprobe_video_stream(mp4_path: Path) -> dict:
    """Return the first video stream metadata dict from ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=codec_name,pix_fmt,width,height,nb_frames",
        "-of",
        "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    if not streams:
        raise AssertionError(f"No video stream found in {mp4_path}")
    return streams[0]


def _validate_svg_paths_and_transforms(svg: str) -> int:
    """Parse SVG XML, verify non-empty valid paths, and validate every transform attribute."""
    root = ET.fromstring(svg)
    path_count = 0
    for elem in root.iter():
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag == "path":
            d_attr = (elem.attrib.get("d") or "").strip()
            if d_attr:
                low_d = d_attr.lower()
                if "nan" in low_d or "inf" in low_d:
                    raise AssertionError(f"Non-finite coordinate in SVG path d={d_attr[:120]!r}")
                path_count += 1
        tf = elem.attrib.get("transform")
        if tf is not None:
            tf_s = tf.strip()
            if not tf_s:
                continue
            low_tf = tf_s.lower()
            if "nan" in low_tf or "inf" in low_tf:
                raise AssertionError(f"Non-finite value in SVG transform={tf_s!r}")
            pos = 0
            matched_any = False
            for m in _TRANSFORM_CMD_RE.finditer(tf_s):
                gap = tf_s[pos : m.start()].strip()
                if gap and gap != ",":
                    raise AssertionError(f"Malformed SVG transform syntax: {tf_s!r}")
                args = [tok for tok in re.split(r"[\s,]+", m.group(2).strip()) if tok]
                if not args:
                    raise AssertionError(f"Empty arguments in SVG transform: {tf_s!r}")
                for tok in args:
                    if not _NUM_RE.match(tok) or not math.isfinite(float(tok)):
                        raise AssertionError(f"Invalid numeric token {tok!r} in transform={tf_s!r}")
                pos = m.end()
                matched_any = True
            trailing = tf_s[pos:].strip()
            if not matched_any or trailing:
                raise AssertionError(f"Malformed SVG transform attribute: {tf_s!r}")
    return path_count


def _extract_hand_xs(fig: ch.Figure) -> Dict[str, float]:
    """Extract world X coordinates for R and L hands from Figure sockets or arm joints."""
    socks = fig.get_sockets() if hasattr(fig, "get_sockets") else fig.get_world_sockets()
    out: Dict[str, float] = {}
    for side in ("R", "L"):
        for key in (f"hand_{side}", f"palm_{side}"):
            if key in socks:
                out[side] = float(socks[key][0])
                break
    if len(out) < 2:
        for arm in getattr(fig, "arms", ()):
            side = "R" if arm.sd > 0 else "L"
            if side not in out:
                _, _, wrist = fig.arm_joints_for_view(arm)
                out[side] = float(wrist[0])
    return out


class TestV131SideViewLeftRight(unittest.TestCase):
    """Kit v131.0.0 Left/Right Side-View & Facing Mirror verification suite."""

    def test_01_view_and_facing_aliases(self) -> None:
        """Verify parse_view_and_facing aliases and Figure(view='side_left') initialization."""
        self.assertTrue(
            hasattr(ch, "parse_view_and_facing"),
            "crayon_human.parse_view_and_facing must exist in Kit v131.0.0",
        )
        cases = [
            ("side_left", ("side", -1)),
            ("side_right", ("side", 1)),
            ("3/4_left", ("three_quarter", -1)),
            ("3/4_right", ("three_quarter", 1)),
            ("profile_left", ("side", -1)),
        ]
        for alias, expected in cases:
            with self.subTest(alias=alias):
                got = ch.parse_view_and_facing(alias)
                self.assertEqual(got, expected)

        fig_left = ch.Figure("v131_alias_sl", view="side_left")
        self.assertEqual(fig_left.view, "side")
        self.assertEqual(fig_left.facing, -1)

        fig_right = ch.Figure("v131_alias_sr", view="side_right")
        self.assertEqual(fig_right.view, "side")
        self.assertEqual(fig_right.facing, 1)

        fig_tq_left = ch.Figure("v131_alias_tql", view="3/4_left")
        self.assertEqual(fig_tq_left.view, "three_quarter")
        self.assertEqual(fig_tq_left.facing, -1)

    def test_02_arms_side_no_double_negation(self) -> None:
        """Verify extended side-view hands project left (x < 540) for facing=-1 and right (x > 540) for facing=+1."""
        overrides = {
            "R": {"upper": 55, "fore": 75},
            "L": {"upper": -45, "fore": -65},
        }
        fig_left = ch.Figure("v131_arm_L", view="side", facing=-1, arm_overrides=overrides)
        fig_right = ch.Figure("v131_arm_R", view="side", facing=1, arm_overrides=overrides)

        svg_left = fig_left.svg()
        svg_right = fig_right.svg()
        self.assertIn("<g", svg_left)
        self.assertIn("<g", svg_right)

        xs_left = _extract_hand_xs(fig_left)
        xs_right = _extract_hand_xs(fig_right)

        self.assertIn("R", xs_left)
        self.assertIn("L", xs_left)
        self.assertIn("R", xs_right)
        self.assertIn("L", xs_right)

        # For facing=-1, extended hands must lie to the LEFT of torso centerline (540)
        self.assertLess(xs_left["R"], 540.0, f"facing=-1 hand_R should be < 540, got {xs_left['R']}")
        self.assertLess(xs_left["L"], 540.0, f"facing=-1 hand_L should be < 540, got {xs_left['L']}")

        # For facing=+1, extended hands must lie to the RIGHT of torso centerline (540)
        self.assertGreater(xs_right["R"], 540.0, f"facing=+1 hand_R should be > 540, got {xs_right['R']}")
        self.assertGreater(xs_right["L"], 540.0, f"facing=+1 hand_L should be > 540, got {xs_right['L']}")

        # Confirm meaningful horizontal separation across facing flip
        self.assertGreater(xs_right["R"] - xs_left["R"], 100.0)
        self.assertGreater(xs_right["L"] - xs_left["L"], 80.0)

    def test_03_pose_engine_facing_mirror(self) -> None:
        """Verify pose_state_to_figure_kwargs mirrors foot X around 540.0 and negates hip_dx, tilt, head_tilt."""
        state = spe.evaluate_pose_track("trishul_lunge_thrust", 0.6)
        kw_pos = spe.pose_state_to_figure_kwargs(state, facing=1)
        kw_neg = spe.pose_state_to_figure_kwargs(state, facing=-1)

        # Ensure the lunge state has non-trivial horizontal/tilt motion
        self.assertGreater(abs(kw_pos["hip_dx"]), 1.0)
        self.assertGreater(abs(kw_pos["tilt"]), 1.0)
        self.assertGreater(abs(kw_pos["head_tilt"]), 1.0)

        # Foot X coordinates must mirror symmetrically around 540.0 (x_pos + x_neg == 1080.0)
        self.assertAlmostEqual(
            kw_pos["leg_L_foot"][0] + kw_neg["leg_L_foot"][0], 1080.0, delta=1e-3
        )
        self.assertAlmostEqual(
            kw_pos["leg_R_foot"][0] + kw_neg["leg_R_foot"][0], 1080.0, delta=1e-3
        )
        # Foot Y coordinates stay invariant under horizontal facing mirror
        self.assertAlmostEqual(kw_pos["leg_L_foot"][1], kw_neg["leg_L_foot"][1], delta=1e-3)
        self.assertAlmostEqual(kw_pos["leg_R_foot"][1], kw_neg["leg_R_foot"][1], delta=1e-3)

        # Signed horizontal/rotational channels negate cleanly
        self.assertAlmostEqual(kw_neg["hip_dx"], -kw_pos["hip_dx"], delta=1e-3)
        self.assertAlmostEqual(kw_neg["tilt"], -kw_pos["tilt"], delta=1e-3)
        self.assertAlmostEqual(kw_neg["head_tilt"], -kw_pos["head_tilt"], delta=1e-3)
        # Vertical hip offset remains unchanged
        self.assertAlmostEqual(kw_neg["hip_dy"], kw_pos["hip_dy"], delta=1e-3)

    def test_04_parallel_renderer_cache_isolation_facing_and_light(self) -> None:
        """Verify compute_frame_cache_key isolates facing=1 vs -1 and light_azimuth_deg=-45 vs +45."""
        base_spec = {
            "actor": "rama",
            "view": "side",
            "emotion": "determined",
            "clip": "trishul_lunge_thrust",
            "clip_u": 0.6,
            "width": 540,
            "height": 540,
            "facing": 1,
            "light_azimuth_deg": -45.0,
        }
        key_base = pvr.compute_frame_cache_key(base_spec)
        key_base_repeat = pvr.compute_frame_cache_key(dict(base_spec))
        self.assertEqual(key_base, key_base_repeat)

        spec_left = dict(base_spec, facing=-1)
        key_left = pvr.compute_frame_cache_key(spec_left)
        self.assertNotEqual(
            key_base,
            key_left,
            "Cache key must differ between facing=1 and facing=-1",
        )

        spec_light_pos = dict(base_spec, light_azimuth_deg=45.0)
        key_light_pos = pvr.compute_frame_cache_key(spec_light_pos)
        self.assertNotEqual(
            key_base,
            key_light_pos,
            "Cache key must differ between light_azimuth_deg=-45.0 and +45.0",
        )

        # Also verify view aliases side_left vs side_right produce distinct keys
        key_view_left = pvr.compute_frame_cache_key(dict(base_spec, view="side_left"))
        key_view_right = pvr.compute_frame_cache_key(dict(base_spec, view="side_right"))
        self.assertNotEqual(key_view_left, key_view_right)

        # Verify SVG-level cache key helper also isolates light_azimuth_deg
        dummy_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"></svg>'
        svg_key_neg = pvr._compute_svg_cache_key(dummy_svg, 64, 64, True, light_azimuth_deg=-45.0)
        svg_key_pos = pvr._compute_svg_cache_key(dummy_svg, 64, 64, True, light_azimuth_deg=45.0)
        self.assertNotEqual(svg_key_neg, svg_key_pos)

    def test_05_left_facing_side_raster_and_asymmetric_iconography(self) -> None:
        """Render rama and vishnu in view='side_left', validate SVG paths/transforms, and rasterize non-empty RGBA."""
        w, h = 540, 540
        for canon in ("rama", "vishnu"):
            with self.subTest(canon=canon):
                svg_left = pqa.quick_character(
                    canon,
                    view="side_left",
                    emotion="determined",
                    width=w,
                    height=h,
                )
                self.assertIsInstance(svg_left, str)
                self.assertIn("<svg", svg_left)

                path_count = _validate_svg_paths_and_transforms(svg_left)
                self.assertGreater(
                    path_count,
                    15,
                    f"{canon} side_left SVG should contain rich vector paths, got {path_count}",
                )

                clean_svg_left = pvr.strip_puppet_bg_rects(svg_left, w, h)
                rgba_left = pvr.rasterize_svg_rgba_fast(clean_svg_left, w, h, use_cache=False)
                self.assertEqual(rgba_left.shape, (h, w, 4))
                self.assertEqual(rgba_left.dtype, np.uint8)

                opaque_px = int(np.count_nonzero(rgba_left[:, :, 3] > 20))
                self.assertGreater(
                    opaque_px,
                    1500,
                    f"{canon} side_left raster silhouette is unexpectedly empty ({opaque_px} px)",
                )
                self.assertLess(
                    opaque_px,
                    int(w * h * 0.95),
                    f"{canon} side_left raster unexpectedly flooded canvas ({opaque_px} px)",
                )

                # Compare against side_right to confirm orientation actually changes pixels
                svg_right = pqa.quick_character(
                    canon,
                    view="side_right",
                    emotion="determined",
                    width=w,
                    height=h,
                )
                clean_svg_right = pvr.strip_puppet_bg_rects(svg_right, w, h)
                rgba_right = pvr.rasterize_svg_rgba_fast(clean_svg_right, w, h, use_cache=False)
                mean_diff = float(np.mean(np.abs(rgba_left.astype(np.float32) - rgba_right.astype(np.float32))))
                self.assertGreater(
                    mean_diff,
                    1.0,
                    f"{canon} side_left and side_right rasters appear identical (diff={mean_diff:.3f})",
                )

    def test_06_episode_studio_two_shot_auto_facing_and_side_left(self) -> None:
        """Render 320x180@12fps 1s 2-shot (rama vs ravana, view='side') + 1s solo side_left (actor_facing=-1)."""
        studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=2)

        shot_two = es.ShotBeat(
            shot_id="v131_two_shot_side",
            duration_s=1.0,
            actor="rama",
            clip="heroic_march_stride",
            view="side",
            emotion="determined",
            actor_xy=(80, 20),
            actor_size=150,
            framing="WS",
            actor2="ravana",
            clip2="heroic_march_stride",
            emotion2="fierce",
            actor2_xy=(220, 20),
        )
        shot_solo = es.ShotBeat(
            shot_id="v131_solo_side_left",
            duration_s=1.0,
            actor="rama",
            clip="heroic_march_stride",
            view="side_left",
            actor_facing=-1,
            emotion="determined",
            actor_xy=(120, 20),
            actor_size=150,
            framing="MS",
        )

        with tempfile.TemporaryDirectory(prefix="v131_side_lr_") as tmpdir:
            out_mp4 = Path(tmpdir) / "v131_side_left_right.mp4"
            out_strip = Path(tmpdir) / "v131_side_left_right_strip.png"

            manifest = studio.render_episode(
                [shot_two, shot_solo],
                out_mp4=out_mp4,
                out_strip=out_strip,
                strict_qa=False,
                subtitle_mode="pil",
                enable_audio_mastering=False,
                style_profile="warm_crayon",
                use_frame_cache=True,
            )

            self.assertTrue(out_mp4.exists(), "Rendered MP4 was not created")
            self.assertGreater(out_mp4.stat().st_size, 1024, "Rendered MP4 is unexpectedly small")
            self.assertTrue(out_strip.exists(), "Rendered contact strip was not created")

            # Warm-crayon pixel safety invariants
            self.assertEqual(manifest.get("pure_black_pixels"), 0)
            self.assertEqual(manifest.get("pure_white_pixels"), 0)

            # Verify MP4 container/stream integrity via ffprobe
            stream = _ffprobe_video_stream(out_mp4)
            self.assertEqual(int(stream["width"]), 320)
            self.assertEqual(int(stream["height"]), 180)
            self.assertIn(stream["codec_name"], ("h264", "hevc"))


if __name__ == "__main__":
    unittest.main()
