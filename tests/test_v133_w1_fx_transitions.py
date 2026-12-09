#!/usr/bin/env python3
"""
tests/test_v133_w1_fx_transitions.py — Kit v133.0.0 Wave 1 FX & Transitions Strict Suite
=======================================================================================
Strict pixel-measuring unittest suite verifying Kit v133.0.0 Wave 1 fixes across
`anime_fx_engine.py`, `svg_vfx_overlay_bridge.py`, and `page_transitions.py`:

  1. `test_01_local_dimension_fx_no_blowup`:
     `aura_flame_ribbons`, `divine_teleport_beam`, `elemental_smear_arc`, `asura_maya_mist`
     anchored at `actor1=(0.20, 0.50)` at `640x360` and `540x960`:
     centroid X tracks `0.20` (`|cx_norm - 0.20| < 0.14`) and coverage `< 0.55`.
  2. `test_02_front_face_safe_mask_target_actor`:
     `nagapasha_bind`, `nagapasha_restraint_runes`, `kavacha_barrier` on `layer="front"`
     at `640x360` and `540x960`: target actor's face ellipse has `mean_alpha < 1.0`.
  3. `test_03_directional_and_offcenter_fx`:
     `dash_afterimage`, `grounded_contact_shadow`, `weapon_elemental_aura`:
     off-center `VfxSpatialContext` shifts centroid AND `facing=-1` vs `facing=+1`
     produces a non-zero directional pixel diff.
  4. `test_04_role_routed_and_plane_forwarded_fx`:
     `shiva_third_eye_fire`, `ganga_jet`, `divine_light_rays`, `celestial_portal`,
     `water_caustics`, `wind_grass`: off-center / ground_y / horizon_y `VfxSpatialContext`
     measurably changes output vs default.
  5. `test_05_all_11_page_transitions_codec_safe`:
     All 11 `page_transitions.composite_transition_frames` modes at `640x360` AND `540x960`
     across `u in [0.0, 0.25, 0.5, 0.75, 1.0]`: `0` pixels `< 10` and `0` pixels `> 244`.
  6. `test_06_portrait_offcenter_radius_and_divine_view_forwarding`:
     Verify 9:16 portrait (`540x960`) off-center (`x=0.20`) radius scaling and `view`
     forwarding across `anime_fx_divine` handlers.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import page_transitions as pt
import svg_vfx_overlay_bridge as bridge


def _alpha_metrics(rgba: np.ndarray, alpha_thresh: int = 8) -> Dict[str, Any]:
    """Compute alpha-weighted normalized centroid (cx_norm, cy_norm) and coverage fraction."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    alpha = rgba[:, :, 3]
    mask = alpha > alpha_thresh
    count = int(mask.sum())
    coverage = float(count) / float(w * h)
    if count == 0:
        return {"count": 0, "coverage": 0.0, "cx_norm": None, "cy_norm": None}
    ys, xs = np.nonzero(mask)
    weights = alpha[ys, xs].astype(np.float64)
    w_sum = float(weights.sum())
    cx_norm = float((xs.astype(np.float64) * weights).sum() / w_sum) / float(w)
    cy_norm = float((ys.astype(np.float64) * weights).sum() / w_sum) / float(h)
    return {
        "count": count,
        "coverage": coverage,
        "cx_norm": cx_norm,
        "cy_norm": cy_norm,
    }


def _face_ellipse_mean_alpha(
    rgba: np.ndarray,
    torso_xy_norm: Tuple[float, float],
) -> float:
    """Measure mean alpha inside the actor's face ellipse (centered at torso_y - 0.08)."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    fx = float(torso_xy_norm[0]) * w
    fy = max(0.0, float(torso_xy_norm[1]) - 0.08) * h
    min_dim = float(min(w, h))
    rx = max(1.0, min_dim * 0.10)
    ry = max(1.0, min_dim * 0.14)
    yy, xx = np.ogrid[:h, :w]
    inside = (((xx - fx) / rx) ** 2 + ((yy - fy) / ry) ** 2) <= 1.0
    assert int(inside.sum()) > 0
    return float(rgba[:, :, 3][inside].mean())


def _rgba_diff_stats(a: np.ndarray, b: np.ndarray) -> Dict[str, float]:
    """Compute mean abs diff and differing pixel count between two RGBA arrays."""
    diff = np.abs(a.astype(np.float32) - b.astype(np.float32))
    return {
        "mean_abs_diff": float(diff.mean()),
        "nonzero_px": int((diff.max(axis=2) > 4.0).sum()),
    }


class TestV133W1FxTransitions(unittest.TestCase):
    """Strict pixel-verified regression suite for Kit v133.0.0 Wave 1."""

    def setUp(self) -> None:
        bridge.clear_vfx_cache()

    def test_01_local_dimension_fx_no_blowup(self) -> None:
        """Local-dimension FX must not blow up to canvas width/height and must track actor1=(0.20, 0.50)."""
        tokens = (
            "aura_flame_ribbons",
            "divine_teleport_beam",
            "elemental_smear_arc",
            "asura_maya_mist",
        )
        ctx = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.20, 0.50),
            actor1_palm_xy=(0.20, 0.50),
            actor1_tip_xy=(0.20, 0.50),
            actor1_foot_xy=(0.20, 0.84),
            actor1_facing=1,
            actor1_view="3/4",
        )
        for w, h in ((640, 360), (540, 960)):
            for tok in tokens:
                rgba = bridge.render_vfx_overlay_rgba(
                    tok, w, h, phase=0.5, spatial_ctx=ctx
                )
                self.assertIsNotNone(rgba, f"{tok} returned None at {w}x{h}")
                assert rgba is not None
                m = _alpha_metrics(rgba)
                self.assertGreater(
                    m["count"], 40, f"{tok} at {w}x{h} rendered too few pixels ({m['count']})"
                )
                self.assertIsNotNone(m["cx_norm"])
                self.assertLess(
                    abs(m["cx_norm"] - 0.20),
                    0.14,
                    f"{tok} at {w}x{h}: cx_norm={m['cx_norm']:.3f} drifted > 0.14 from 0.20",
                )
                self.assertLess(
                    m["coverage"],
                    0.55,
                    f"{tok} at {w}x{h}: coverage={m['coverage']:.3f} >= 0.55 (canvas blowup)",
                )

    def test_02_front_face_safe_mask_target_actor(self) -> None:
        """Split-depth front layers must keep target actor's face ellipse clear (mean_alpha < 1.0)."""
        actor1_xy = (0.24, 0.52)
        actor2_xy = (0.76, 0.52)
        ctx = bridge.VfxSpatialContext(
            actor1_torso_xy=actor1_xy,
            actor1_palm_xy=(0.28, 0.50),
            actor1_tip_xy=(0.32, 0.48),
            actor1_foot_xy=(0.24, 0.84),
            actor1_facing=1,
            actor1_view="3/4",
            actor2_torso_xy=actor2_xy,
            actor2_palm_xy=(0.72, 0.50),
            actor2_tip_xy=(0.68, 0.48),
            actor2_foot_xy=(0.76, 0.84),
            actor2_facing=-1,
        )
        cases = (
            ("nagapasha_bind", actor2_xy),
            ("nagapasha_restraint_runes", actor2_xy),
            ("kavacha_barrier", actor1_xy),
        )
        for w, h in ((640, 360), (540, 960)):
            for tok, target_xy in cases:
                rgba = bridge.render_vfx_overlay_rgba(
                    tok, w, h, phase=0.5, spatial_ctx=ctx, layer="front"
                )
                self.assertIsNotNone(rgba, f"{tok} front returned None at {w}x{h}")
                assert rgba is not None
                m = _alpha_metrics(rgba)
                self.assertGreater(
                    m["count"], 10, f"{tok} front at {w}x{h} rendered empty"
                )
                face_alpha = _face_ellipse_mean_alpha(rgba, target_xy)
                self.assertLess(
                    face_alpha,
                    1.0,
                    f"{tok} front at {w}x{h}: target face ellipse mean_alpha={face_alpha:.3f} >= 1.0",
                )

    def test_03_directional_and_offcenter_fx(self) -> None:
        """dash_afterimage, grounded_contact_shadow, weapon_elemental_aura must shift centroid & flip with facing."""
        tokens = (
            "dash_afterimage",
            "grounded_contact_shadow",
            "weapon_elemental_aura",
        )
        w, h = 640, 360
        ctx_center_r = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.50, 0.50),
            actor1_tip_xy=(0.50, 0.50),
            actor1_foot_xy=(0.50, 0.82),
            actor1_facing=1,
            actor1_view="side",
            ground_y_norm=0.82,
        )
        ctx_left_r = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.22, 0.50),
            actor1_tip_xy=(0.22, 0.50),
            actor1_foot_xy=(0.22, 0.82),
            actor1_facing=1,
            actor1_view="side",
            ground_y_norm=0.82,
        )
        ctx_center_l = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.50, 0.50),
            actor1_tip_xy=(0.50, 0.50),
            actor1_foot_xy=(0.50, 0.82),
            actor1_facing=-1,
            actor1_view="side",
            ground_y_norm=0.82,
        )
        for tok in tokens:
            r_center = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_center_r)
            r_off = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_left_r)
            r_flip = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_center_l)
            assert r_center is not None and r_off is not None and r_flip is not None

            m_center = _alpha_metrics(r_center)
            m_off = _alpha_metrics(r_off)
            self.assertIsNotNone(m_center["cx_norm"], f"{tok} center rendered empty")
            self.assertIsNotNone(m_off["cx_norm"], f"{tok} off-center rendered empty")
            self.assertGreater(
                abs(m_center["cx_norm"] - m_off["cx_norm"]),
                0.15,
                f"{tok} did not shift centroid X off-center "
                f"(center={m_center['cx_norm']:.3f}, off={m_off['cx_norm']:.3f})",
            )

            flip_diff = _rgba_diff_stats(r_center, r_flip)
            self.assertGreater(
                flip_diff["nonzero_px"],
                50,
                f"{tok} facing=-1 vs facing=+1 produced insufficient directional diff ({flip_diff})",
            )

    def test_04_role_routed_and_plane_forwarded_fx(self) -> None:
        """Role-routed body/horizon/ground FX must change output when spatial_ctx changes."""
        w, h = 640, 360
        tokens = (
            "shiva_third_eye_fire",
            "ganga_jet",
            "divine_light_rays",
            "celestial_portal",
            "water_caustics",
            "wind_grass",
        )
        ctx_alt = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.22, 0.42),
            actor1_palm_xy=(0.22, 0.42),
            actor1_tip_xy=(0.26, 0.40),
            actor1_foot_xy=(0.22, 0.62),
            actor1_facing=-1,
            actor1_view="side",
            ground_y_norm=0.62,
            horizon_y_norm=0.30,
        )
        for tok in tokens:
            r_default = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5)
            r_spatial = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_alt)
            assert r_default is not None and r_spatial is not None
            diff = _rgba_diff_stats(r_default, r_spatial)
            self.assertGreater(
                diff["nonzero_px"],
                100,
                f"{tok} did not respond to spatial_ctx (diff={diff})",
            )

    def test_05_all_11_page_transitions_codec_safe(self) -> None:
        """All 11 page transitions must stay strictly inside RGB [10, 244] at 640x360 and 540x960."""
        transitions = pt.list_transitions()
        self.assertEqual(len(transitions), 11, f"Expected 11 transitions, found {len(transitions)}")

        for w, h in ((640, 360), (540, 960)):
            # Stress-test with extreme pure black (0) and pure white (255) bands
            arr_a = np.full((h, w, 3), 220, dtype=np.uint8)
            arr_a[: h // 3, :, :] = 0
            arr_a[2 * h // 3 :, :, :] = 255
            arr_b = np.full((h, w, 3), 45, dtype=np.uint8)
            arr_b[:, : w // 3, :] = 255
            arr_b[:, 2 * w // 3 :, :] = 0
            img_a = Image.fromarray(arr_a, mode="RGB")
            img_b = Image.fromarray(arr_b, mode="RGB")

            for mode in transitions:
                for u in (0.0, 0.25, 0.5, 0.75, 1.0):
                    out_img = pt.composite_transition_frames(mode, img_a, img_b, u)
                    self.assertEqual(out_img.size, (w, h), f"{mode} u={u} wrong size")
                    arr = np.asarray(out_img, dtype=np.uint8)
                    below_10 = int((arr < 10).sum())
                    above_244 = int((arr > 244).sum())
                    self.assertEqual(
                        below_10,
                        0,
                        f"{mode} at {w}x{h} u={u}: found {below_10} RGB values < 10 (min={int(arr.min())})",
                    )
                    self.assertEqual(
                        above_244,
                        0,
                        f"{mode} at {w}x{h} u={u}: found {above_244} RGB values > 244 (max={int(arr.max())})",
                    )

    def test_06_portrait_offcenter_radius_and_divine_view_forwarding(self) -> None:
        """9:16 portrait off-center FX should scale down radius cleanly; divine handlers forward view."""
        w, h = 540, 960
        ctx_edge = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.20, 0.50),
            actor1_tip_xy=(0.20, 0.50),
            actor1_foot_xy=(0.20, 0.84),
            actor2_torso_xy=(0.20, 0.50),
            actor1_facing=1,
            actor1_view="3/4",
        )
        for tok in (
            "domain_mandala_expansion",
            "ukiyoe_brushwork_slash",
            "kavacha_barrier",
            "kavacha_lotus_barrier",
            "fire_flicker_rim",
            "nagapasha_mantra_seal",
        ):
            rgba = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_edge)
            self.assertIsNotNone(rgba, f"{tok} returned None in 9:16")
            assert rgba is not None
            m = _alpha_metrics(rgba)
            self.assertGreater(m["count"], 50, f"{tok} rendered empty in 9:16")
            self.assertLess(
                m["coverage"],
                0.50,
                f"{tok} in 9:16 off-center had excessive coverage={m['coverage']:.3f}",
            )

        # Verify anime_fx_divine view forwarding changes rendered output between front and side
        for tok in (
            "divine_light_rays",
            "divine_lotus_darshan_rays",
            "domain_aura_pressure_waves",
            "agni_brush_slash",
            "ganga_jade_ribbon",
            "indra_vajra_brush_arc",
        ):
            r_front = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, view="front")
            r_side = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, view="side")
            assert r_front is not None and r_side is not None
            diff = _rgba_diff_stats(r_front, r_side)
            self.assertGreater(
                diff["nonzero_px"],
                10,
                f"{tok} did not reflect view='side' vs view='front' (diff={diff})",
            )


if __name__ == "__main__":
    unittest.main()
