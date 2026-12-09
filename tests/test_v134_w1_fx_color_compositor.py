"""
Kit v134.0.0 Hardening Wave 1 — Builder 2 (FX, [10, 244] Color Safety & Compositor)
Strict numerical verification tests covering:
  1. multiplane_camera_compositor.py: premultiplied affine warp, exact (+127)//255 alpha blend,
     and resolution-proportional pan/shake scaling.
  2. svg_vfx_overlay_bridge.py: localized fg face-safe mask, 540x960 portrait forehead ry lock,
     10/10 wind-sensitive token forwarding, facing=-1 on astra_beam_clash & monsoon rain,
     root <svg> width/height/viewBox normalization, and premultiplied RGBA resize.
  3. anime_color_script_engine.py & high_detail_backdrop_router.py: [10, 244] gamut lock across
     all 11/11 high-detail backdrops and whole-token preset alias matching.
  4. sakuga_combat_vfx.py: [10, 244] clamp & palette safety across all 5 PIL combat VFX renderers.
"""

from __future__ import annotations

import re
import unittest

import numpy as np

import anime_color_script_engine as acs
import high_detail_backdrop_router as hdbr
import multiplane_camera_compositor as mcc
import sakuga_combat_vfx as scv
import svg_vfx_overlay_bridge as bridge


class TestV134W1FxColorCompositor(unittest.TestCase):
    def test_01_multiplane_premul_warp_exact_blend_and_res_scaling(self) -> None:
        # 1a. Same-color rotated square over matching background: min_rgb >= bg_rgb - 1 (no dark halo)
        bg_rgb = (200, 180, 140)
        w, h = 320, 180
        far_bg = np.empty((h, w, 3), dtype=np.uint8)
        far_bg[:, :] = bg_rgb

        hero = np.zeros((h, w, 4), dtype=np.uint8)
        hero[40:140, 90:230, :3] = bg_rgb
        hero[40:140, 90:230, 3] = 255

        cam_rot = mcc.CameraStateEval(
            pan_x=0.0, pan_y=0.0, zoom=1.0, roll_deg=15.0,
            shake_x=0.0, shake_y=0.0, shake_roll=0.0, focus_z=0.50,
        )
        out = mcc.compose_multiplane_frame(
            {"far_bg": far_bg, "hero": hero},
            cam_rot,
            out_size=(w, h),
            dof_strength=0.0,
        )
        for ch, expected in enumerate(bg_rgb):
            min_ch = int(out[:, :, ch].min())
            self.assertGreaterEqual(
                min_ch,
                expected - 1,
                f"Dark halo detected on rotated RGBA square channel {ch}: min={min_ch}, bg={expected}",
            )

        # 1b. Exact (+127)//255 blend: a=255 pixel never loses 1 LSB
        exact_col = (220, 185, 130)
        bg2 = np.full((64, 64, 3), 40, dtype=np.uint8)
        fg2 = np.zeros((64, 64, 4), dtype=np.uint8)
        fg2[16:48, 16:48, :3] = exact_col
        fg2[16:48, 16:48, 3] = 255
        cam_id = mcc.CameraStateEval(0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.50)
        out2 = mcc.compose_multiplane_frame(
            {"far_bg": bg2, "hero": fg2},
            cam_id,
            out_size=(64, 64),
            dof_strength=0.0,
        )
        self.assertEqual(tuple(int(v) for v in out2[32, 32]), exact_col)

        # 1c. Pan & shake scaling proportional to (out_w/1280, out_h/720)
        spec = mcc.get_plane_spec("hero")
        cam_pan = mcc.CameraStateEval(
            pan_x=40.0, pan_y=20.0, zoom=1.0, roll_deg=0.0,
            shake_x=10.0, shake_y=5.0, shake_roll=0.0, focus_z=0.50,
        )
        m_720 = mcc.compute_plane_affine(spec, cam_pan, (1280, 720))
        m_port = mcc.compute_plane_affine(spec, cam_pan, (540, 960))
        m_1080 = mcc.compute_plane_affine(spec, cam_pan, (1920, 1080))
        dx_720, dy_720 = float(m_720[0, 2]), float(m_720[1, 2])
        dx_port, dy_port = float(m_port[0, 2]), float(m_port[1, 2])
        dx_1080, dy_1080 = float(m_1080[0, 2]), float(m_1080[1, 2])
        self.assertAlmostEqual(dx_port, dx_720 * (540.0 / 1280.0), places=4)
        self.assertAlmostEqual(dy_port, dy_720 * (960.0 / 720.0), places=4)
        self.assertAlmostEqual(dx_1080, dx_720 * (1920.0 / 1280.0), places=4)
        self.assertAlmostEqual(dy_1080, dy_720 * (1080.0 / 720.0), places=4)

    def test_02_localized_fg_face_safe_mask_and_portrait_forehead_lock(self) -> None:
        bridge.clear_vfx_cache()
        ctx = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.50, 0.52),
            actor1_palm_xy=(0.52, 0.50),
            actor1_tip_xy=(0.55, 0.48),
            actor1_foot_xy=(0.50, 0.84),
            actor1_facing=1,
            actor1_view="3/4",
        )
        # 2a. Localized fg tokens must have mean_alpha == 0.0 inside hero face center
        w, h = 640, 360
        fx = int(round(0.50 * w))
        fy = int(round((0.52 - 0.08) * h))
        localized_tokens = (
            "weapon_summon_effect",
            "crayon_chalk_dust_puff",
            "indra_vajra_brush_arc",
            "ganga_stream",
            "ganga_jet",
            "elemental_smear_arc",
            "ukiyoe_brushwork_slash",
            "fire_flicker_rim",
        )
        for tok in localized_tokens:
            rgba = bridge.render_vfx_overlay_rgba(tok, w, h, phase=0.5, spatial_ctx=ctx)
            self.assertIsNotNone(rgba, f"Token {tok} returned None")
            face_patch = rgba[fy - 14 : fy + 14, fx - 14 : fx + 14, 3]
            self.assertEqual(
                float(face_patch.mean()),
                0.0,
                f"Localized fg token {tok} leaked onto hero face: mean_alpha={face_patch.mean():.3f}",
            )

        # Full-screen cut-ins remain unmasked
        for cut_in in ("sakuga_polarity_impact_frame", "eye_cut_in_bar", "shiva_third_eye_fire"):
            rgba_ci = bridge.render_vfx_overlay_rgba(cut_in, w, h, phase=0.5, spatial_ctx=ctx)
            self.assertIsNotNone(rgba_ci)
            self.assertGreater(
                float(rgba_ci[:, :, 3].mean()),
                0.0,
                f"Full-screen cut-in {cut_in} should remain visible and unmasked",
            )

        # 2b. Portrait 540x960 forehead lock on domain_mandala_expansion and kavacha_barrier
        pw, ph = 540, 960
        pfx = int(round(0.50 * pw))
        pfy = int(round((0.52 - 0.08) * ph))
        # Forehead zone sits ~85px above face center on 540x960 (within 0.70 * 134.4 = 94.08px)
        forehead_y0 = max(0, pfy - 86)
        forehead_y1 = max(1, pfy - 60)
        for tok in ("domain_mandala_expansion", "kavacha_barrier"):
            rgba_p = bridge.render_vfx_overlay_rgba(
                tok, pw, ph, phase=0.5, spatial_ctx=ctx, layer="front"
            )
            self.assertIsNotNone(rgba_p)
            fh_patch = rgba_p[forehead_y0:forehead_y1, pfx - 20 : pfx + 20, 3]
            self.assertEqual(
                float(fh_patch.mean()),
                0.0,
                f"Portrait 540x960 forehead leak on {tok}: mean_alpha={fh_patch.mean():.4f}",
            )

    def test_03_all_10_wind_tokens_and_facing_negation(self) -> None:
        bridge.clear_vfx_cache()
        wind_tokens = (
            "monsoon_rain",
            "monsoon_rain_streaks",
            "falling_petals",
            "battle_embers",
            "wind_grass",
            "nature_wind",
            "temple_banners",
            "valley_mist",
            "incense_ribbon",
            "ashram_incense_dawn",
        )
        for tok in wind_tokens:
            a0 = bridge.render_vfx_overlay_rgba(tok, 480, 270, phase=0.45, wind=0.0)
            a3 = bridge.render_vfx_overlay_rgba(tok, 480, 270, phase=0.45, wind=3.0)
            self.assertIsNotNone(a0, f"{tok} wind=0.0 returned None")
            self.assertIsNotNone(a3, f"{tok} wind=3.0 returned None")
            diff = float(np.abs(a3.astype(np.float32) - a0.astype(np.float32)).mean())
            self.assertGreater(
                diff,
                0.0,
                f"Wind token {tok} showed zero visual diff between wind=0.0 and wind=3.0",
            )

        # Facing=-1 on astra_beam_clash without explicit actor2_palm
        ctx_r = bridge.VfxSpatialContext(actor1_palm_xy=(0.50, 0.50), actor1_facing=1)
        ctx_l = bridge.VfxSpatialContext(actor1_palm_xy=(0.50, 0.50), actor1_facing=-1)
        beam_r = bridge.render_vfx_overlay_rgba("astra_beam_clash", 480, 270, phase=0.5, spatial_ctx=ctx_r)
        beam_l = bridge.render_vfx_overlay_rgba("astra_beam_clash", 480, 270, phase=0.5, spatial_ctx=ctx_l)
        xs = np.arange(480, dtype=np.float32)[None, :]
        cx_r = float((beam_r[:, :, 3].astype(np.float32) * xs).sum() / max(1.0, float(beam_r[:, :, 3].sum())))
        cx_l = float((beam_l[:, :, 3].astype(np.float32) * xs).sum() / max(1.0, float(beam_l[:, :, 3].sum())))
        self.assertGreater(cx_r, 240.0, f"facing=+1 beam should extend right of center (cx={cx_r:.1f})")
        self.assertLess(cx_l, 240.0, f"facing=-1 beam should extend left of center (cx={cx_l:.1f})")

        # Facing=-1 on monsoon_rain and monsoon_rain_streaks negates default wind_deg sign
        for rain_tok in ("monsoon_rain", "monsoon_rain_streaks"):
            r_pos = bridge.render_vfx_overlay_rgba(rain_tok, 480, 270, phase=0.5, facing=1)
            r_neg = bridge.render_vfx_overlay_rgba(rain_tok, 480, 270, phase=0.5, facing=-1)
            r_diff = float(np.abs(r_pos.astype(np.float32) - r_neg.astype(np.float32)).mean())
            self.assertGreater(r_diff, 0.5, f"{rain_tok} did not flip slant on facing=-1 (diff={r_diff:.3f})")

    def test_04_svg_wrap_normalization_and_premultiplied_resize(self) -> None:
        raw_svg = '<svg width="800" height="400"><rect width="800" height="400" fill="#d8a25e"/></svg>'
        wrapped = bridge._wrap_svg_document(raw_svg, 1280, 720, full_bleed=True)
        self.assertIn('xmlns="http://www.w3.org/2000/svg"', wrapped)
        self.assertIn('width="1280"', wrapped)
        self.assertIn('height="720"', wrapped)
        self.assertRegex(wrapped, r'viewBox="0 0 800 400"')
        self.assertIn('preserveAspectRatio="xMidYMid slice"', wrapped)

        # Premultiplied RGBA resize must not introduce dark halo pixels
        src = np.zeros((100, 100, 4), dtype=np.uint8)
        src[25:75, 25:75, :3] = (220, 200, 160)
        src[25:75, 25:75, 3] = 255
        resized = bridge._resize_rgba_premultiplied(src, 137, 137)
        self.assertEqual(resized.shape, (137, 137, 4))
        visible = resized[:, :, 3] > 0
        self.assertTrue(np.any(visible))
        self.assertGreaterEqual(int(resized[visible, 0].min()), 218)
        self.assertGreaterEqual(int(resized[visible, 1].min()), 198)
        self.assertGreaterEqual(int(resized[visible, 2].min()), 158)

    def test_05_gamut_lock_all_11_backdrops_and_whole_token_aliases(self) -> None:
        # 5a. _lock_warm_crayon_gamut_np ceiling <= 244/255
        white = np.ones((16, 16, 3), dtype=np.float32)
        locked = acs._lock_warm_crayon_gamut_np(white)
        locked_u8 = np.rint(locked * 255.0).astype(np.uint8)
        self.assertLessEqual(int(locked_u8.max()), 244)
        self.assertGreaterEqual(int(locked_u8.min()), 10)

        # 5b. All 11/11 high-detail backdrops strictly within [10, 244]
        presets = hdbr.list_high_detail_presets()
        self.assertEqual(len(presets), 11)
        for name in presets:
            _, rgb = hdbr.render_high_detail_backdrop(name, width=320, height=180, t=0.25, uid=f"t134_{name}")
            below = int(np.sum(rgb < 10))
            above = int(np.sum(rgb > 244))
            self.assertEqual(below, 0, f"Backdrop {name} had {below} channel values < 10 (min={rgb.min()})")
            self.assertEqual(above, 0, f"Backdrop {name} had {above} channel values > 244 (max={rgb.max()})")

        # 5c. Whole-token alias matching & explicit aliases
        self.assertEqual(hdbr.resolve_high_detail_preset("lanka_fortress"), "palace_hall")
        self.assertEqual(hdbr.resolve_high_detail_preset("burning_lanka"), "palace_hall")
        self.assertEqual(hdbr.resolve_high_detail_preset("river_ganga"), "forest_ashram")
        self.assertEqual(hdbr.resolve_high_detail_preset("epic_war_dawn_clash"), "kurukshetra_dawn")
        for bogus in ("brainstorm", "alankar", "unforested"):
            with self.assertRaises(KeyError, msg=f"Bogus substring {bogus!r} should not match an alias"):
                hdbr.resolve_high_detail_preset(bogus)

    def test_06_sakuga_combat_vfx_all_5_renderers_in_10_244(self) -> None:
        self.assertEqual(scv._clamp_rgb_tuple((0, 5, 255)), (10, 10, 244))
        self.assertEqual(scv._clamp_rgb_tuple((250, 246, 22)), (244, 244, 22))

        # 1. divine_astra_aura (all 3 color modes)
        for cm in ("gold", "crimson", "indigo"):
            im = scv.render_divine_astra_aura_pil((320, 180), (160.0, 90.0), 0.45, color_mode=cm)
            arr = np.asarray(im, dtype=np.uint8)
            self.assertEqual(int(np.sum(arr[:, :, :3] < 10)), 0, f"divine_astra_aura({cm}) had px < 10")
            self.assertEqual(int(np.sum(arr[:, :, :3] > 244)), 0, f"divine_astra_aura({cm}) had px > 244")

        # 2. clash_sparks
        im_cs = scv.render_clash_sparks_pil((320, 180), (160.0, 90.0), 0.30)
        arr_cs = np.asarray(im_cs, dtype=np.uint8)
        self.assertEqual(int(np.sum(arr_cs[:, :, :3] < 10)), 0)
        self.assertEqual(int(np.sum(arr_cs[:, :, :3] > 244)), 0)

        # 3. water_cascade
        im_wc = scv.render_water_cascade_pil((320, 180), (160.0, 10.0), (160.0, 160.0), 0.40)
        arr_wc = np.asarray(im_wc, dtype=np.uint8)
        self.assertEqual(int(np.sum(arr_wc[:, :, :3] < 10)), 0)
        self.assertEqual(int(np.sum(arr_wc[:, :, :3] > 244)), 0)

        # 4. arrow_volley
        im_av = scv.render_arrow_volley_pil((320, 180), (40.0, 100.0), (280.0, 80.0), 0.45, count=7)
        arr_av = np.asarray(im_av, dtype=np.uint8)
        self.assertEqual(int(np.sum(arr_av[:, :, :3] < 10)), 0)
        self.assertEqual(int(np.sum(arr_av[:, :, :3] > 244)), 0)

        # 5. arrow_release
        canvas = np.full((180, 320, 3), 120, dtype=np.uint8)
        scv.render_arrow_release_vfx_pil(canvas, (80.0, 90.0), 0.35, show_flash=True, flash_alpha=1.0)
        self.assertEqual(int(np.sum(canvas < 10)), 0)
        self.assertEqual(int(np.sum(canvas > 244)), 0)


if __name__ == "__main__":
    unittest.main()
