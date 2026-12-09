"""v142.0.0 Track 5 regression guardrails:
- Premultiplied alpha in mesh_deform_rig_25d (zero dark-halo, NaN safety)
- Premultiplied alpha resize in svg_vfx_overlay_bridge (zero bright-halo blowout)
- Exact rounding in sakuga_combat_vfx.composite_rgba_onto_rgb (zero <10 LSB bias)
- Warm-crayon [10, 244] gamut lock in SatsueiCompositor.composite_actor_with_light_wrap across all presets
- Multiplane camera NaN/empty/small-roll+pan border-leak guards
- EpisodeStudio empty-RGBA DoF safety & [10, 244] portrait-aspect verification strip lock
"""
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import anime_satsuei_optics as aso
import episode_studio as es
import mesh_deform_rig_25d as mdr
import multiplane_camera_compositor as mcc
import sakuga_combat_vfx as scv
import svg_vfx_overlay_bridge as svb


class TestV142Track5Guardrails(unittest.TestCase):
    def test_mesh_deform_premultiplied_alpha_no_dark_halo_and_nan_safe(self):
        src = np.zeros((160, 160, 4), dtype=np.uint8)
        src[40:120, 40:120] = (235, 220, 200, 255)

        warped = mdr.apply_head_turn_25d(src, (32, 32, 128, 128), yaw_deg=18.0, pitch_deg=5.0)
        edge = (warped[:, :, 3] > 20) & (warped[:, :, 3] < 235)
        self.assertTrue(np.any(edge), "Expected anti-aliased edge pixels")
        max_drop = int(max(0, 235 - int(warped[:, :, 0][edge].min())))
        self.assertLessEqual(max_drop, 1, f"Premultiplied alpha dark halo drop={max_drop}")

        # NaN bend_deg in lbs_bend_limb_rgba must not wipe the actor to all zeros
        bent_nan = mdr.lbs_bend_limb_rgba(src, (80.0, 80.0), float("nan"))
        self.assertEqual(bent_nan.shape, src.shape)
        self.assertGreater(int((bent_nan[:, :, 3] > 0).sum()), 0)

        # NaN control offsets in deform_bezier_grid_rgba must stay finite & preserve pixels
        nan_ctrl = np.full((4, 4, 2), np.nan, dtype=np.float32)
        deformed_nan = mdr.deform_bezier_grid_rgba(src, nan_ctrl)
        self.assertEqual(deformed_nan.shape, src.shape)
        self.assertGreater(int((deformed_nan[:, :, 3] > 0).sum()), 0)

    def test_vfx_resize_rgba_premultiplied_no_bright_halo_and_empty_safe(self):
        src = np.zeros((256, 256, 4), dtype=np.uint8)
        src[48:208, 48:208] = (220, 195, 165, 255)
        resized = svb._resize_rgba_premultiplied(src, 170, 170)
        self.assertEqual(resized.shape, (170, 170, 4))
        vis = resized[:, :, 3] > 10
        self.assertTrue(np.any(vis))
        max_rise = int(max(0, int(resized[:, :, 0][vis].max()) - 220))
        self.assertLessEqual(max_rise, 1, f"Bright halo overshoot={max_rise}")
        self.assertEqual(int(np.sum(resized[:, :, :3][vis] > 244)), 0)

        empty = np.zeros((0, 0, 4), dtype=np.uint8)
        out_empty = svb._resize_rgba_premultiplied(empty, 32, 32)
        self.assertEqual(out_empty.shape, (32, 32, 4))

    def test_sakuga_combat_vfx_composite_zero_lsb_bias(self):
        canvas = np.full((180, 240, 3), 10, dtype=np.uint8)
        ov = scv.render_clash_sparks_pil((240, 180), (120, 90), phase_u=0.45)
        scv.composite_rgba_onto_rgb(canvas, ov)
        self.assertGreaterEqual(int(canvas.min()), 10)
        self.assertEqual(int(np.sum(canvas < 10)), 0)

    def test_satsuei_light_wrap_gamut_locked_all_presets(self):
        bg = np.full((180, 240, 3), (242, 238, 224), dtype=np.uint8)
        actor = np.zeros((180, 240, 4), dtype=np.uint8)
        actor[30:150, 60:180] = (238, 232, 215, 255)
        for preset_name in sorted(aso.SATSUEI_PRESETS.keys()):
            comp = aso.SatsueiCompositor(240, 180, preset=preset_name, profile="warm_crayon")
            out = comp.composite_actor_with_light_wrap(bg, actor, dest_xy=(0, 0), wrap_strength=0.45)
            self.assertGreaterEqual(int(out.min()), 10, f"Preset {preset_name} min={out.min()}")
            self.assertLessEqual(int(out.max()), 244, f"Preset {preset_name} max={out.max()}")

    def test_multiplane_camera_small_roll_pan_no_border_leak_and_nan_empty_safe(self):
        plane = np.full((360, 640, 3), (180, 140, 100), dtype=np.uint8)
        plane[0:2, :, :] = (244, 10, 244)
        plane[-2:, :, :] = (244, 10, 244)
        plane[:, 0:2, :] = (244, 10, 244)
        plane[:, -2:, :] = (244, 10, 244)

        spec = mcc.PlaneDepthSpec(name="bg", z=0.0, pan_mult=1.0, zoom_mult=1.0, roll_weight=1.0, shake_weight=1.0)
        for roll_deg in (-0.45, 0.45, -3.5, 3.5):
            move = mcc.CameraMoveV101(
                pan_start_xy=(0.0, 0.0),
                pan_end_xy=(24.0, -14.0),
                zoom_start=1.0,
                zoom_end=1.0,
                roll_start_deg=roll_deg,
                roll_end_deg=roll_deg,
                handheld_amp_px=0.0,
            )
            state = mcc.evaluate_camera_move(move, u=1.0, t_sec=1.0)
            out = mcc._transform_plane(plane, 640, 360, spec, state, is_opaque=True)
            leak = (out[:, :, 0] > 210) & (out[:, :, 1] < 60) & (out[:, :, 2] > 210)
            self.assertEqual(int(np.sum(leak)), 0, f"Border leak for roll={roll_deg}")

        # NaN u / t_sec must evaluate cleanly to finite camera state
        nan_state = mcc.evaluate_camera_move(move, u=float("nan"), t_sec=float("nan"))
        self.assertTrue(math.isfinite(nan_state.pan_x))
        self.assertTrue(math.isfinite(nan_state.pan_y))
        self.assertTrue(math.isfinite(nan_state.zoom))
        self.assertTrue(math.isfinite(nan_state.roll_deg))

        # Empty (0, 0, 4) plane must not crash OpenCV
        empty_rgba = np.zeros((0, 0, 4), dtype=np.uint8)
        out_empty = mcc._transform_plane(empty_rgba, 128, 72, spec, nan_state, is_opaque=False)
        self.assertEqual(out_empty.shape, (72, 128, 4))

    def test_episode_studio_empty_dof_and_portrait_verification_strip_gamut(self):
        # Empty RGBA into _composite_warped_rgba_with_dof must be a safe no-op
        canvas = np.full((120, 160, 3), 120, dtype=np.uint8)
        before_canvas = canvas.copy()
        empty_rgba = np.zeros((0, 0, 4), dtype=np.uint8)
        es._composite_warped_rgba_with_dof(canvas, empty_rgba, dz=0.4, dof_strength=1.0)
        self.assertTrue(np.array_equal(canvas, before_canvas))

        # Portrait 9:16 EpisodeStudio render produces portrait-aspect verification strip strictly inside [10, 244]
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            studio = es.EpisodeStudio(width=540, height=960, fps=6, workers=1)
            shot = es.ShotBeat(
                shot_id="t5_portrait_strip",
                duration_s=0.5,
                actor="shiva",
                clip="divine_blessing_abhaya",
                env_preset="kailash_snow",
                camera_preset="DUTCH_TENSION",
                head_yaw_start_deg=-10.0,
                head_yaw_end_deg=12.0,
                vfx_fx=["divine_aura"],
            )
            out_mp4 = td_path / "mini_9x16.mp4"
            out_strip = td_path / "mini_9x16_strip.png"
            studio.render_episode(
                [shot],
                out_mp4=str(out_mp4),
                out_strip=str(out_strip),
                satsuei_preset="divine_celestial",
                strict_qa=False,
            )
            self.assertTrue(out_strip.exists())
            strip_im = Image.open(out_strip).convert("RGB")
            # 4 cols * (202 + 10) + 10 = 858, 1 row * (360 + 24) + 56 = 440
            self.assertEqual(strip_im.width, 858)
            self.assertEqual(strip_im.height, 440)
            arr = np.asarray(strip_im, dtype=np.uint8)
            self.assertGreaterEqual(int(arr.min()), 10)
            self.assertLessEqual(int(arr.max()), 244)


if __name__ == "__main__":
    unittest.main()
