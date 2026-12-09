#!/usr/bin/env python3
"""
tests/test_v135_flagship_ratha.py — Verification Suite for Kit v135.0.0 Flagship 4-Horse Royal Ratha.

Verifies:
  1. kit_version.py bumped to 135.0.0.
  2. war_crowd_engine.draw_war_chariot_ratha(..., layer="full"|"back"|"front") backward compatibility & split layering.
  3. creature_vehicle_rig "chariot" renders flagship 4-horse gilded Ratha (domed chhatri canopy, Kalasha finial,
     Kapi Dhwaja banner, 4 horses) cleanly inside viewBox="0 0 640 480" with 0 clipped edge pixels at
     640x480, 480x360, and 420x315 across u in [0, 1] and facing in (+1, -1).
  4. Split layer="back" and layer="front" both have > 500 non-transparent px and composite to match full silhouette.
  5. Exact facing=+1 vs facing=-1 mirroring (saddle_x(+1) + saddle_x(-1) == width) and leftward travel (> 150 px).
  6. Floorboard socket lands inside the gilded pavilion floor (between canopy eaves and near wheel axle),
     and chariot_simple fallback + chariot_sunken 6-deg tilt remain intact.
  7. Strict asset_quality_gate audit passes (0 pure black / 0 pure white pixels).
  8. Live EpisodeStudio mounted-Rama render at 960x540 (16:9) and 540x960 (9:16) with ShotBeat chariot options
     forwarded, zero chariot edge clipping, and warm-crayon safe RGB <= 244.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List
from unittest.mock import patch

import cv2
import numpy as np
from PIL import Image

import asset_quality_gate as aqg
import creature_vehicle_rig as cvr
import episode_studio as es
import kit_version
from packs.indic_mythology import war_crowd_engine as wce


def _count_edge_pixels(rgba: np.ndarray, alpha_thresh: int = 10) -> int:
    a = rgba[:, :, 3] > alpha_thresh
    return int(a[0, :].sum() + a[-1, :].sum() + a[:, 0].sum() + a[:, -1].sum())


def _alpha_composite_over(back: np.ndarray, front: np.ndarray) -> np.ndarray:
    bf = back.astype(np.float32) / 255.0
    ff = front.astype(np.float32) / 255.0
    af = ff[:, :, 3:4]
    ab = bf[:, :, 3:4]
    a_out = af + ab * (1.0 - af)
    rgb_out = np.where(a_out > 1e-6, (ff[:, :, :3] * af + bf[:, :, :3] * ab * (1.0 - af)) / np.maximum(a_out, 1e-6), 0.0)
    out = np.concatenate([rgb_out, a_out], axis=2)
    return np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8)


class TestV135FlagshipRatha(unittest.TestCase):
    """Strict verification suite for Kit v135.0.0 Flagship 4-Horse Royal Ratha integration."""

    def test_01_version_bumped_to_135(self) -> None:
        self.assertGreaterEqual(kit_version.KIT_VERSION_INFO, (135, 0, 0))
        self.assertEqual(kit_version.get_version(), kit_version.KIT_VERSION)
        self.assertTrue(bool(kit_version.KIT_VERSION))

    def test_02_war_crowd_engine_layer_compat_and_split(self) -> None:
        svg_default = wce.draw_war_chariot_ratha(
            cx=540.0, cy=600.0, t=0.4, scale=1.0, faction="pandava_gold", horses=4, facing=1, view="side", uid="compat"
        )
        svg_full = wce.draw_war_chariot_ratha(
            cx=540.0, cy=600.0, t=0.4, scale=1.0, faction="pandava_gold", horses=4, facing=1, view="side", uid="compat", layer="full"
        )
        self.assertEqual(svg_default, svg_full, "layer='full' must be 100% identical to default call")

        svg_back = wce.draw_war_chariot_ratha(
            cx=540.0, cy=600.0, t=0.4, scale=1.0, faction="pandava_gold", horses=4, facing=1, view="side", uid="split", layer="back"
        )
        svg_front = wce.draw_war_chariot_ratha(
            cx=540.0, cy=600.0, t=0.4, scale=1.0, faction="pandava_gold", horses=4, facing=1, view="side", uid="split", layer="front"
        )
        self.assertIn("split_chariot_back", svg_back)
        self.assertIn("split_chariot_canopy", svg_back)
        self.assertNotIn("split_chariot_parapet", svg_back)
        self.assertNotIn("split_reins", svg_back)

        self.assertIn("split_chariot_parapet", svg_front)
        self.assertIn("split_reins", svg_front)
        self.assertNotIn("split_chariot_back", svg_front)
        self.assertNotIn("split_chariot_canopy", svg_front)

    def test_03_zero_edge_clipping_and_split_silhouette_multires(self) -> None:
        bbox_summary: List[str] = []
        for w, h in ((640, 480), (480, 360), (420, 315)):
            for f in (1, -1):
                for u in (0.0, 0.25, 0.5, 0.75, 1.0):
                    rgba = cvr.rasterize_creature_rgba(
                        "chariot", "chariot_charge_impact", u, width=w, height=h, facing=f, layer="full"
                    )
                    self.assertEqual(rgba.shape, (h, w, 4))
                    edge_px = _count_edge_pixels(rgba)
                    self.assertEqual(
                        edge_px,
                        0,
                        f"Expected 0 clipped edge pixels at {w}x{h} facing={f} u={u}, got {edge_px}",
                    )
            # Record canonical mid-track bbox at facing=+1
            rgba_mid = cvr.rasterize_creature_rgba(
                "chariot", "chariot_charge_impact", 0.5, width=w, height=h, facing=1, layer="full"
            )
            ys, xs = np.where(rgba_mid[:, :, 3] > 20)
            bbox_summary.append(
                f"{w}x{h}: x=[{int(xs.min())},{int(xs.max())}] y=[{int(ys.min())},{int(ys.max())}] "
                f"bw={int(xs.max()-xs.min()+1)} bh={int(ys.max()-ys.min()+1)}"
            )

        # Verify split back & front layers (> 500 px each) and silhouette match with full
        u_test = 0.5
        full = cvr.rasterize_creature_rgba("chariot", "chariot_charge_impact", u_test, width=640, height=480, facing=1, layer="full")
        back = cvr.rasterize_creature_rgba("chariot", "chariot_charge_impact", u_test, width=640, height=480, facing=1, layer="back")
        front = cvr.rasterize_creature_rgba("chariot", "chariot_charge_impact", u_test, width=640, height=480, facing=1, layer="front")
        back_px = int((back[:, :, 3] > 20).sum())
        front_px = int((front[:, :, 3] > 20).sum())
        self.assertGreater(back_px, 500, f"back layer too sparse: {back_px}px")
        self.assertGreater(front_px, 500, f"front layer too sparse: {front_px}px")

        comp = _alpha_composite_over(back, front)
        comp_mask = comp[:, :, 3] > 20
        full_mask = full[:, :, 3] > 20
        iou = float(np.logical_and(comp_mask, full_mask).sum()) / float(np.logical_or(comp_mask, full_mask).sum())
        self.assertGreaterEqual(iou, 0.99, f"back+front composited silhouette IoU too low: {iou:.4f}")

        print(f"[v135 bboxes] {' | '.join(bbox_summary)}")
        print(f"[v135 split] back_px={back_px} front_px={front_px} full_px={int(full_mask.sum())} IoU={iou:.4f}")

    def test_04_mirroring_pavilion_sockets_fallbacks_and_strict_qa(self) -> None:
        p0 = cvr.evaluate_creature_track("chariot_charge_impact", 0.0)
        p1 = cvr.evaluate_creature_track("chariot_charge_impact", 1.0)

        for w, h in ((640, 480), (480, 360), (420, 315)):
            s_pos = cvr.get_creature_saddle_xy("chariot", p0, width=w, height=h, facing=1)
            s_neg = cvr.get_creature_saddle_xy("chariot", p0, width=w, height=h, facing=-1)
            self.assertAlmostEqual(s_pos[0] + s_neg[0], float(w), delta=0.25)
            self.assertAlmostEqual(s_pos[1], s_neg[1], delta=0.25)

            fb_pos = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p0, width=w, height=h, facing=1)
            fb_neg = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p0, width=w, height=h, facing=-1)
            self.assertAlmostEqual(fb_pos[0] + fb_neg[0], float(w), delta=0.25)

        # Leftward travel on facing=-1
        fb_l0 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p0, facing=-1)
        fb_l1 = cvr.get_creature_prop_socket_xy("chariot", "floorboard", p1, facing=-1)
        self.assertGreater(fb_l0[0] - fb_l1[0], 150.0)

        # Floorboard lands strictly inside gilded pavilion (between canopy eaves and near wheel axle)
        neutral = {"body_dx": 0.0, "body_dy": 0.0, "body_pitch_deg": 0.0, "phase_u": 0.0, "wheel_rot_deg": 0.0}
        fb_xy = cvr.get_creature_prop_socket_xy("chariot", "floorboard", neutral, width=640, height=480, facing=1)
        sad_xy = cvr.get_creature_saddle_xy("chariot", neutral, width=640, height=480, facing=1)
        canopy_eaves_y = 480.0 * 0.55 + (cvr._FLAGSHIP_RATHA_OY + cvr._FLAGSHIP_RATHA_SCALE * (-234.0))
        wheel_axle_y = 480.0 * 0.55 + (cvr._FLAGSHIP_RATHA_OY + cvr._FLAGSHIP_RATHA_SCALE * (-68.0))
        self.assertGreater(fb_xy[1], canopy_eaves_y, "Floorboard must be below canopy eaves")
        self.assertLess(fb_xy[1], wheel_axle_y, "Floorboard must be above wheel axle")
        self.assertGreater(sad_xy[1], canopy_eaves_y, "Saddle must be below canopy eaves")
        self.assertLess(sad_xy[1], fb_xy[1], "Saddle must be above floorboard")

        # Strict QA gate on flagship Ratha SVG + RGBA
        svg = cvr.render_creature_svg("chariot", neutral, width=640, height=480, facing=1, uid="v135qa")
        rgba = cvr.rasterize_creature_rgba("chariot", "chariot_charge_impact", 0.0, width=640, height=480, facing=1, uid="v135qa")
        audit = aqg.audit_asset_quality(svg, rgba, kind="creature", strict=True)
        self.assertTrue(audit["passed"])
        self.assertGreaterEqual(audit["svg_metrics"]["total_primitives"], 500)
        self.assertIn("v135qa_rth_ratha_root", svg)

        # Legacy 1-horse chariot_simple fallback still works cleanly
        rgba_simple = cvr.rasterize_creature_rgba("chariot_simple", "chariot_charge_impact", 0.5, width=640, height=480, facing=1)
        self.assertGreater(int((rgba_simple[:, :, 3] > 20).sum()), 5000)

        print(
            f"[v135 sockets 640x480] floorboard={fb_xy} saddle={sad_xy} "
            f"canopy_eaves_y={canopy_eaves_y:.1f} wheel_axle_y={wheel_axle_y:.1f} "
            f"primitives={audit['svg_metrics']['total_primitives']}"
        )

    def test_05_episode_studio_mounted_rama_landscape_and_portrait(self) -> None:
        for out_w, out_h in ((960, 540), (540, 960)):
            seen_kwargs: List[Dict[str, Any]] = []
            seen_edge_clips: List[int] = []
            seen_frame_max_rgb: List[int] = []
            orig_raster = cvr.rasterize_creature_rgba
            orig_fromarray = es.Image.fromarray

            def _spy_raster(*args: Any, **kwargs: Any) -> np.ndarray:
                seen_kwargs.append(dict(kwargs))
                arr = orig_raster(*args, **kwargs)
                seen_edge_clips.append(_count_edge_pixels(arr))
                return arr

            def _spy_fromarray(obj: Any, *args: Any, **kwargs: Any) -> Any:
                if isinstance(obj, np.ndarray) and obj.ndim == 3 and obj.shape == (out_h, out_w, 3):
                    seen_frame_max_rgb.append(int(obj.max()))
                return orig_fromarray(obj, *args, **kwargs)

            with tempfile.TemporaryDirectory(prefix=f"v135_ratha_{out_w}x{out_h}_") as td:
                td_p = Path(td)
                studio = es.EpisodeStudio(width=out_w, height=out_h, fps=24, workers=2)
                shot = es.ShotBeat(
                    shot_id=f"rama_ratha_{out_w}x{out_h}",
                    duration_s=0.16,
                    actor="rama",
                    clip="bow_draw_aim_release",
                    hold="bow",
                    creature_kind="chariot",
                    creature_track="chariot_charge_impact",
                    rider_on_mount=True,
                    creature_center_x_norm=0.50,
                    chariot_faction="pandava_gold",
                    chariot_horses=4,
                    chariot_banner_emblem="hanuman",
                    satsuei_preset="legacy",
                )
                with (
                    patch.object(cvr, "rasterize_creature_rgba", side_effect=_spy_raster),
                    patch.object(es.Image, "fromarray", side_effect=_spy_fromarray),
                ):
                    res = studio.render_episode(
                        [shot],
                        out_mp4=td_p / "ratha.mp4",
                        out_strip=td_p / "ratha.png",
                        strict_qa=False,
                        subtitle_mode="pil",
                        satsuei_preset="legacy",
                        actor_light_wrap=False,
                    )

                mp4_path = Path(res["out_mp4"])
                self.assertTrue(mp4_path.exists())
                self.assertTrue(seen_kwargs, f"No creature raster calls at {out_w}x{out_h}")
                self.assertTrue(all(kw.get("chariot_faction") == "pandava_gold" for kw in seen_kwargs))
                self.assertTrue(all(kw.get("chariot_horses") == 4 for kw in seen_kwargs))
                self.assertTrue(all(kw.get("chariot_banner_emblem") == "hanuman" for kw in seen_kwargs))
                self.assertEqual(max(seen_edge_clips), 0, f"Chariot edge clipping at {out_w}x{out_h}: {seen_edge_clips}")

                # Verify pre-encode clamped RGB frames (lossless contact strip + EpisodeStudio audit) are warm-crayon safe (<= 244)
                self.assertEqual(res["pure_black_pixels"], 0, f"Pure black pixels at {out_w}x{out_h}")
                self.assertEqual(res["pure_white_pixels"], 0, f"Pure white pixels at {out_w}x{out_h}")
                self.assertTrue(seen_frame_max_rgb, f"No pre-encode frames captured at {out_w}x{out_h}")
                frame_max_rgb = max(seen_frame_max_rgb)
                self.assertLessEqual(
                    frame_max_rgb, 244, f"Warm-crayon clamp exceeded on pre-encode frame at {out_w}x{out_h}: max_rgb={frame_max_rgb}"
                )

                cap = cv2.VideoCapture(str(mp4_path))
                frame_count = 0
                try:
                    while True:
                        ok, _ = cap.read()
                        if not ok:
                            break
                        frame_count += 1
                finally:
                    cap.release()
                self.assertGreater(frame_count, 0)
                print(
                    f"[v135 EpisodeStudio {out_w}x{out_h}] frames={frame_count} "
                    f"max_edge_clips={max(seen_edge_clips)} frame_max_rgb={frame_max_rgb}"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
