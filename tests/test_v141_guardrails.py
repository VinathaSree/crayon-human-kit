"""v141.0.0 Track 4 Guardrails: FX Face-Safe Masking, Wind & Facing Forwarding, and vfx_windows Gating."""
from __future__ import annotations

import unittest
import numpy as np

import episode_studio as es
import svg_vfx_overlay_bridge as bridge


class TestTrack4FXGuardrails(unittest.TestCase):
    def test_shiva_third_eye_fire_face_safe_16x9_and_9x16(self):
        ctx = bridge.VfxSpatialContext(
            actor1_torso_xy=(0.45, 0.56),
            actor1_facing=1,
            actor1_view="3/4",
        )
        for w, h in ((640, 360), (360, 640)):
            with self.subTest(res=f"{w}x{h}"):
                bridge.clear_vfx_cache()
                rgba = bridge.render_vfx_overlay_rgba(
                    "shiva_third_eye_fire", w, h, phase=0.5, spatial_ctx=ctx, facing=1, view="3/4"
                )
                self.assertIsNotNone(rgba)
                tx, fy = int(0.45 * w), max(0, int((0.56 - 0.14) * h))
                yy, xx = np.ogrid[:h, :w]
                core = ((xx - tx) ** 2 + (yy - fy) ** 2) <= (8 ** 2)
                self.assertEqual(float(rgba[..., 3][core].mean()), 0.0)

    def test_wind_forwarding_on_fire_and_storm_tokens(self):
        ctx = bridge.VfxSpatialContext(actor1_torso_xy=(0.45, 0.56), actor1_facing=1, actor1_view="3/4")
        tokens = (
            "agni_wildfire_blaze",
            "lamp_diya_flame",
            "torch_mashal_flame",
            "yajna_havan_flame",
            "shiva_third_eye_fire",
            "sacred_fire",
            "fire_wall",
            "yajna_fire",
            "monsoon_storm",
            "monsoon_vajra_storm",
            "monsoon_rain",
            "valley_mist",
            "incense_ribbon",
            "nature_wind",
            "wind_grass",
            "temple_banners",
        )
        for tok in tokens:
            with self.subTest(token=tok):
                bridge.clear_vfx_cache()
                a = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, spatial_ctx=ctx, wind=0.0)
                b = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, spatial_ctx=ctx, wind=3.0)
                self.assertIsNotNone(a)
                self.assertIsNotNone(b)
                self.assertGreater(int(np.sum(np.any(a != b, axis=-1))), 0, f"{tok} ignored wind=3.0")

    def test_facing_flip_on_nature_wind_and_storm_tokens(self):
        ctx_r = bridge.VfxSpatialContext(actor1_torso_xy=(0.45, 0.56), actor1_facing=1, actor1_view="3/4")
        ctx_l = bridge.VfxSpatialContext(actor1_torso_xy=(0.55, 0.56), actor1_facing=-1, actor1_view="3/4")
        for tok in ("nature_wind", "wind_grass", "temple_banners", "monsoon_storm", "yajna_fire", "fire_wall"):
            with self.subTest(token=tok):
                bridge.clear_vfx_cache()
                a = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, spatial_ctx=ctx_r, facing=1)
                b = bridge.render_vfx_overlay_rgba(tok, 640, 360, phase=0.5, spatial_ctx=ctx_l, facing=-1)
                self.assertIsNotNone(a)
                self.assertIsNotNone(b)
                self.assertGreater(int(np.sum(np.any(a != b, axis=-1))), 0, f"{tok} ignored facing=-1")

    def test_vfx_windows_half_open_gating(self):
        wins = [(0.2, 0.6, ["agni_wildfire_blaze"]), (0.7, 0.9, ["vajra_sky_storm"])]
        for t_loc, expected in (
            (0.0, []),
            (0.19, []),
            (0.20, ["agni_wildfire_blaze"]),
            (0.45, ["agni_wildfire_blaze"]),
            (0.60, []),
            (0.70, ["vajra_sky_storm"]),
            (0.90, []),
        ):
            got, _ = es._active_window_vfx_tokens_with_phases(wins, t_loc, is_final_frame=False)
            self.assertEqual(got, expected, f"t_loc={t_loc}")


if __name__ == "__main__":
    unittest.main()
