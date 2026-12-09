"""Kit v144.0.0 Builder 3 — Unified FX Origin & Weapon Trajectory Contract tests."""
from __future__ import annotations

import math
import unittest
from typing import Optional, Tuple

import numpy as np

import svg_vfx_overlay_bridge as svb


def _alpha_centroid_norm(rgba: np.ndarray) -> Tuple[float, float, int]:
    """Return normalized (cx, cy) alpha-weighted centroid and visible pixel count."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    alpha = rgba[:, :, 3].astype(np.float64)
    vis = int(np.sum(alpha > 8.0))
    total = float(alpha.sum())
    if total <= 1e-6:
        return (0.5, 0.5, 0)
    ys, xs = np.mgrid[:h, :w]
    cx = float((alpha * xs).sum() / total) / max(1.0, float(w))
    cy = float((alpha * ys).sum() / total) / max(1.0, float(h))
    return (cx, cy, vis)


def _principal_axis_angle_deg(rgba: np.ndarray) -> float:
    """Return dominant orientation angle in [-90, 90] degrees of visible alpha mass."""
    h, w = int(rgba.shape[0]), int(rgba.shape[1])
    alpha = rgba[:, :, 3].astype(np.float64)
    total = float(alpha.sum())
    if total <= 1e-6:
        return 0.0
    ys, xs = np.mgrid[:h, :w]
    mx = float((alpha * xs).sum() / total)
    my = float((alpha * ys).sum() / total)
    dx = xs - mx
    dy = ys - my
    cxx = float((alpha * dx * dx).sum() / total)
    cyy = float((alpha * dy * dy).sum() / total)
    cxy = float((alpha * dx * dy).sum() / total)
    return math.degrees(0.5 * math.atan2(2.0 * cxy, cxx - cyy))


def _assert_gamut_safe(tc: unittest.TestCase, rgba: Optional[np.ndarray], label: str) -> None:
    tc.assertIsNotNone(rgba, f"{label} returned None")
    assert rgba is not None
    vis = rgba[:, :, 3] > 0
    tc.assertGreater(int(vis.sum()), 20, f"{label} rendered too few visible pixels")
    rgb = rgba[:, :, :3]
    tc.assertGreaterEqual(int(rgb.min()), svb.RGB_MIN_SAFE, f"{label} RGB min < 10")
    tc.assertLessEqual(int(rgb.max()), svb.RGB_MAX_SAFE, f"{label} RGB max > 244")


class TestV144FxOriginTrajectory(unittest.TestCase):
    def setUp(self) -> None:
        svb.clear_vfx_cache()

    def test_01_spatial_context_backward_compatible_and_new_fields(self) -> None:
        # Legacy instantiation still works with all new anatomy/trajectory fields defaulting to None
        legacy = svb.VfxSpatialContext(actor1_torso_xy=(0.4, 0.55), actor1_facing=1)
        self.assertIsNone(legacy.actor1_crown_xy)
        self.assertIsNone(legacy.actor1_head_xy)
        self.assertIsNone(legacy.actor1_third_eye_xy)
        self.assertIsNone(legacy.actor1_weapon_angle_deg)
        self.assertIsNone(legacy.actor1_tip_vel_xy)
        self.assertIsNone(legacy.actor2_crown_xy)
        self.assertIsNone(legacy.actor2_head_xy)
        self.assertIsNone(legacy.actor2_third_eye_xy)
        self.assertIsNone(legacy.actor2_weapon_angle_deg)
        self.assertIsNone(legacy.actor2_tip_vel_xy)

    def test_02_slash_orientation_tracks_tip_velocity_and_blade_angle(self) -> None:
        w, h = 480, 270
        # Upward swing vs downward swing vs horizontal thrust via tip velocity
        ctx_up = svb.VfxSpatialContext(
            actor1_torso_xy=(0.35, 0.58),
            actor1_palm_xy=(0.45, 0.55),
            actor1_tip_xy=(0.52, 0.50),
            actor1_tip_vel_xy=(0.14, -0.18),
            actor1_facing=1,
        )
        ctx_down = svb.VfxSpatialContext(
            actor1_torso_xy=(0.35, 0.58),
            actor1_palm_xy=(0.45, 0.55),
            actor1_tip_xy=(0.52, 0.50),
            actor1_tip_vel_xy=(0.14, 0.18),
            actor1_facing=1,
        )
        ctx_thrust = svb.VfxSpatialContext(
            actor1_torso_xy=(0.35, 0.58),
            actor1_palm_xy=(0.45, 0.55),
            actor1_tip_xy=(0.52, 0.50),
            actor1_tip_vel_xy=(0.22, 0.0),
            actor1_facing=1,
        )

        # Verify resolved geometry for upward vs downward vs thrust
        sp_up = svb._resolve_spatial_context("agni_brush_slash", (0.5, 0.5), ctx_up, None, None, None, {})
        sp_dn = svb._resolve_spatial_context("agni_brush_slash", (0.5, 0.5), ctx_down, None, None, None, {})
        sp_th = svb._resolve_spatial_context("agni_brush_slash", (0.5, 0.5), ctx_thrust, None, None, None, {})

        # Upward swing: y1 < y0; downward swing: y1 > y0; horizontal thrust: y1 ~= y0
        self.assertLess(sp_up.y1, sp_up.y0, f"Upward swing must travel upward (y0={sp_up.y0}, y1={sp_up.y1})")
        self.assertGreater(sp_dn.y1, sp_dn.y0, f"Downward swing must travel downward (y0={sp_dn.y0}, y1={sp_dn.y1})")
        self.assertAlmostEqual(sp_th.y0, sp_th.y1, places=2)
        self.assertGreater(sp_th.x1, sp_th.x0)

        # All endpoints clamped safely inside [0.04, 0.96]
        for sp in (sp_up, sp_dn, sp_th):
            for coord in (sp.x0, sp.y0, sp.x1, sp.y1):
                self.assertGreaterEqual(coord, 0.04)
                self.assertLessEqual(coord, 0.96)

        # Verify rendered pixel principal axis flips sign between upward and downward swing
        for tok in ("agni_brush_slash", "elemental_smear_arc", "ganga_jade_ribbon", "indra_vajra_brush_arc"):
            with self.subTest(token=tok):
                img_up = svb.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_up)
                img_dn = svb.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_down)
                img_th = svb.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx_thrust)
                _assert_gamut_safe(self, img_up, f"{tok}:up")
                _assert_gamut_safe(self, img_dn, f"{tok}:down")
                _assert_gamut_safe(self, img_th, f"{tok}:thrust")
                assert img_up is not None and img_dn is not None and img_th is not None

                ang_up = _principal_axis_angle_deg(img_up)
                ang_dn = _principal_axis_angle_deg(img_dn)
                ang_th = _principal_axis_angle_deg(img_th)
                self.assertLess(ang_up, -5.0, f"{tok} upward swing angle={ang_up:.1f} should be negative")
                self.assertGreater(ang_dn, 5.0, f"{tok} downward swing angle={ang_dn:.1f} should be positive")
                self.assertLess(abs(ang_th), abs(ang_up), f"{tok} thrust angle={ang_th:.1f} should be flatter than upward={ang_up:.1f}")

        # Verify ukiyoe_brushwork_slash rotates dynamically with explicit blade angle (upward vs downward)
        ctx_blade_up = svb.VfxSpatialContext(
            actor1_torso_xy=(0.35, 0.58),
            actor1_tip_xy=(0.52, 0.50),
            actor1_weapon_angle_deg=-55.0,
            actor1_facing=1,
        )
        ctx_blade_dn = svb.VfxSpatialContext(
            actor1_torso_xy=(0.35, 0.58),
            actor1_tip_xy=(0.52, 0.50),
            actor1_weapon_angle_deg=55.0,
            actor1_facing=1,
        )
        uk_up = svb.render_vfx_overlay_rgba("ukiyoe_brushwork_slash", w, h, phase=0.5, spatial_ctx=ctx_blade_up)
        uk_dn = svb.render_vfx_overlay_rgba("ukiyoe_brushwork_slash", w, h, phase=0.5, spatial_ctx=ctx_blade_dn)
        _assert_gamut_safe(self, uk_up, "ukiyoe_brushwork_slash:up")
        _assert_gamut_safe(self, uk_dn, "ukiyoe_brushwork_slash:down")
        assert uk_up is not None and uk_dn is not None
        diff_mean = float(np.abs(uk_up.astype(np.float32) - uk_dn.astype(np.float32)).mean())
        self.assertGreater(diff_mean, 1.5, f"ukiyoe_brushwork_slash did not rotate with blade angle (diff={diff_mean:.2f})")

        # Edge clamping check near border
        ctx_edge = svb.VfxSpatialContext(
            actor1_tip_xy=(0.95, 0.05),
            actor1_tip_vel_xy=(0.30, -0.30),
        )
        sp_edge = svb._resolve_spatial_context("agni_brush_slash", (0.5, 0.5), ctx_edge, None, None, None, {})
        for coord in (sp_edge.x0, sp_edge.y0, sp_edge.x1, sp_edge.y1):
            self.assertGreaterEqual(coord, 0.04)
            self.assertLessEqual(coord, 0.96)

    def test_03_shiva_third_eye_and_ganga_crown_anchoring(self) -> None:
        w, h = 480, 270
        # Place torso low-right and third_eye / crown clearly high-left to verify true anatomical routing
        ctx_high = svb.VfxSpatialContext(
            actor1_torso_xy=(0.68, 0.74),
            actor1_head_xy=(0.32, 0.36),
            actor1_third_eye_xy=(0.30, 0.28),
            actor1_crown_xy=(0.28, 0.18),
            actor1_facing=1,
        )
        ctx_torso_only = svb.VfxSpatialContext(
            actor1_torso_xy=(0.68, 0.74),
            actor1_facing=1,
        )

        # 1. shiva_third_eye_fire anchors to actor1_third_eye_xy (NOT chest/torso!)
        sp_eye = svb._resolve_spatial_context("shiva_third_eye_fire", (0.5, 0.5), ctx_high, None, None, None, {})
        self.assertAlmostEqual(sp_eye.ax, 0.30, places=2)
        self.assertAlmostEqual(sp_eye.ay, 0.28, places=2)

        eye_rgba = svb.render_vfx_overlay_rgba("shiva_third_eye_fire", w, h, phase=0.5, spatial_ctx=ctx_high)
        torso_rgba = svb.render_vfx_overlay_rgba("shiva_third_eye_fire", w, h, phase=0.5, spatial_ctx=ctx_torso_only)
        _assert_gamut_safe(self, eye_rgba, "shiva_third_eye_fire:third_eye")
        _assert_gamut_safe(self, torso_rgba, "shiva_third_eye_fire:torso_fallback")
        assert eye_rgba is not None and torso_rgba is not None

        eye_cx, eye_cy, _ = _alpha_centroid_norm(eye_rgba)
        fb_cx, fb_cy, _ = _alpha_centroid_norm(torso_rgba)
        self.assertLess(eye_cx, 0.45, f"third_eye_fire cx={eye_cx:.3f} should anchor near x=0.30, not torso x=0.68")
        self.assertLess(eye_cy, fb_cy - 0.12, f"third_eye_fire cy={eye_cy:.3f} must be well above torso fallback cy={fb_cy:.3f}")

        # 2. ganga_stream anchors to actor1_crown_xy
        sp_crown = svb._resolve_spatial_context("ganga_stream", (0.5, 0.5), ctx_high, None, None, None, {})
        self.assertAlmostEqual(sp_crown.ax, 0.28, places=2)
        self.assertAlmostEqual(sp_crown.ay, 0.18, places=2)

        ganga_crown = svb.render_vfx_overlay_rgba("ganga_stream", w, h, phase=0.5, spatial_ctx=ctx_high)
        ganga_fb = svb.render_vfx_overlay_rgba("ganga_stream", w, h, phase=0.5, spatial_ctx=ctx_torso_only)
        _assert_gamut_safe(self, ganga_crown, "ganga_stream:crown")
        _assert_gamut_safe(self, ganga_fb, "ganga_stream:torso_fallback")
        assert ganga_crown is not None and ganga_fb is not None

        gc_cx, gc_cy, _ = _alpha_centroid_norm(ganga_crown)
        gf_cx, gf_cy, _ = _alpha_centroid_norm(ganga_fb)
        self.assertLess(gc_cx, gf_cx - 0.18, f"ganga_stream crown cx={gc_cx:.3f} must shift left from torso cx={gf_cx:.3f}")
        self.assertLess(gc_cy, gf_cy - 0.10, f"ganga_stream crown cy={gc_cy:.3f} must be higher than torso cy={gf_cy:.3f}")

    def test_04_two_actor_beam_routes_from_weapon_tips_with_palm_fallback(self) -> None:
        ctx_tips = svb.VfxSpatialContext(
            actor1_palm_xy=(0.20, 0.65),
            actor1_tip_xy=(0.30, 0.35),
            actor2_palm_xy=(0.80, 0.65),
            actor2_tip_xy=(0.70, 0.35),
        )
        sp_tips = svb._resolve_spatial_context("astra_beam_clash", (0.5, 0.5), ctx_tips, None, None, None, {})
        self.assertAlmostEqual(sp_tips.x0, 0.30, places=2)
        self.assertAlmostEqual(sp_tips.y0, 0.35, places=2)
        self.assertAlmostEqual(sp_tips.x1, 0.70, places=2)
        self.assertAlmostEqual(sp_tips.y1, 0.35, places=2)
        self.assertAlmostEqual(sp_tips.ax, 0.50, places=2)
        self.assertAlmostEqual(sp_tips.ay, 0.35, places=2)

        # Fallback to actor2_palm_xy when actor2_tip_xy is None
        ctx_palm_fb = svb.VfxSpatialContext(
            actor1_palm_xy=(0.20, 0.65),
            actor1_tip_xy=(0.25, 0.55),
            actor2_palm_xy=(0.82, 0.60),
            actor2_tip_xy=None,
        )
        sp_fb = svb._resolve_spatial_context("weapon_clash_sparks", (0.5, 0.5), ctx_palm_fb, None, None, None, {})
        self.assertAlmostEqual(sp_fb.x1, 0.82, places=2)
        self.assertAlmostEqual(sp_fb.y1, 0.60, places=2)

    def test_05_origin_override_single_socket_and_tuple_and_cache_isolation(self) -> None:
        w, h = 480, 270
        ctx = svb.VfxSpatialContext(
            actor1_torso_xy=(0.22, 0.62),
            actor1_third_eye_xy=(0.22, 0.24),
            actor1_tip_xy=(0.32, 0.50),
            actor1_facing=1,
            actor2_torso_xy=(0.80, 0.66),
            actor2_tip_xy=(0.78, 0.44),
            actor2_facing=-1,
        )

        # 1. origin_override="actor2.weapon_tip" shifts weapon_clash_sparks cleanly to actor2 tip (right side)
        default_sparks = svb.render_vfx_overlay_rgba("weapon_clash_sparks", w, h, phase=0.5, spatial_ctx=ctx)
        a2_sparks = svb.render_vfx_overlay_rgba(
            "weapon_clash_sparks", w, h, phase=0.5, spatial_ctx=ctx, origin_override="actor2.weapon_tip"
        )
        _assert_gamut_safe(self, default_sparks, "weapon_clash_sparks:default")
        _assert_gamut_safe(self, a2_sparks, "weapon_clash_sparks:actor2.weapon_tip")
        assert default_sparks is not None and a2_sparks is not None

        def_cx, _, _ = _alpha_centroid_norm(default_sparks)
        a2_cx, a2_cy, _ = _alpha_centroid_norm(a2_sparks)
        self.assertGreater(a2_cx, def_cx + 0.15, f"actor2.weapon_tip cx={a2_cx:.3f} must shift right of default cx={def_cx:.3f}")
        self.assertAlmostEqual(a2_cx, 0.78, delta=0.10)
        self.assertAlmostEqual(a2_cy, 0.44, delta=0.12)

        # 2. origin_override=("actor1.third_eye", "actor2.torso") routes beam from third eye (0.22, 0.24) to actor2 torso (0.80, 0.66)
        sp_beam = svb._resolve_spatial_context(
            "astra_beam_clash",
            (0.5, 0.5),
            ctx,
            None,
            None,
            None,
            {},
            origin_override=("actor1.third_eye", "actor2.torso"),
        )
        self.assertAlmostEqual(sp_beam.x0, 0.22, places=2)
        self.assertAlmostEqual(sp_beam.y0, 0.24, places=2)
        self.assertAlmostEqual(sp_beam.x1, 0.80, places=2)
        self.assertAlmostEqual(sp_beam.y1, 0.66, places=2)

        beam_override = svb.render_vfx_overlay_rgba(
            "astra_beam_clash",
            w,
            h,
            phase=0.5,
            spatial_ctx=ctx,
            origin_override=("actor1.third_eye", "actor2.torso"),
        )
        _assert_gamut_safe(self, beam_override, "astra_beam_clash:third_eye_to_torso")
        assert beam_override is not None
        ang_beam = _principal_axis_angle_deg(beam_override)
        # Vector (0.22, 0.24) -> (0.80, 0.66) goes downward-right (positive angle)
        self.assertGreater(ang_beam, 10.0, f"Beam from third_eye to actor2.torso should slant downward-right (ang={ang_beam:.1f})")

        # 3. Verify LRU cache key distinguishes origin_override values & hits on repeat
        svb.clear_vfx_cache()
        r1 = svb.render_vfx_overlay_rgba("weapon_clash_sparks", w, h, phase=0.5, spatial_ctx=ctx, origin_override="actor1.weapon_tip")
        r2 = svb.render_vfx_overlay_rgba("weapon_clash_sparks", w, h, phase=0.5, spatial_ctx=ctx, origin_override="actor2.weapon_tip")
        r2_cached = svb.render_vfx_overlay_rgba("weapon_clash_sparks", w, h, phase=0.5, spatial_ctx=ctx, origin_override="actor2.weapon_tip")
        stats = svb.get_vfx_cache_stats()
        self.assertEqual(stats["misses"], 2)
        self.assertEqual(stats["hits"], 1)
        assert r1 is not None and r2 is not None and r2_cached is not None
        self.assertFalse(np.array_equal(r1, r2), "Different origin_override must not collide in LRU cache")
        self.assertTrue(np.array_equal(r2, r2_cached))

        # 4. Verify composite_vfx_overlay_rgb accepts and forwards origin_override
        canvas = np.full((h, w, 3), 40, dtype=np.uint8)
        ok = svb.composite_vfx_overlay_rgb(
            canvas,
            "weapon_clash_sparks",
            phase=0.5,
            spatial_ctx=ctx,
            origin_override="actor2.weapon_tip",
        )
        self.assertTrue(ok)
        self.assertGreaterEqual(int(canvas.min()), svb.RGB_MIN_SAFE)
        self.assertLessEqual(int(canvas.max()), svb.RGB_MAX_SAFE)
        # Right half should have significantly more composited energy than left half
        left_delta = float(np.abs(canvas[:, : w // 2, :].astype(np.float32) - 40.0).sum())
        right_delta = float(np.abs(canvas[:, w // 2 :, :].astype(np.float32) - 40.0).sum())
        self.assertGreater(right_delta, left_delta * 2.0)

    def test_06_agni_fire_alias_resolves_and_gamut_safe(self) -> None:
        self.assertTrue(svb.is_bridge_vfx_token("agni_fire"))
        self.assertIn("agni_fire", svb.list_supported_vfx_tokens())
        self.assertTrue(svb.is_split_depth_vfx("agni_fire"))

        ctx = svb.VfxSpatialContext(actor1_foot_xy=(0.45, 0.84), ground_y_norm=0.84, actor1_facing=1)
        rgba_alias = svb.render_vfx_overlay_rgba("agni_fire", 480, 270, phase=0.5, spatial_ctx=ctx)
        rgba_canon = svb.render_vfx_overlay_rgba("agni_wildfire_blaze", 480, 270, phase=0.5, spatial_ctx=ctx)
        _assert_gamut_safe(self, rgba_alias, "agni_fire")
        _assert_gamut_safe(self, rgba_canon, "agni_wildfire_blaze")
        assert rgba_alias is not None and rgba_canon is not None
        self.assertTrue(
            np.array_equal(rgba_alias, rgba_canon),
            "agni_fire alias should render identically to agni_wildfire_blaze",
        )


if __name__ == "__main__":
    unittest.main()
