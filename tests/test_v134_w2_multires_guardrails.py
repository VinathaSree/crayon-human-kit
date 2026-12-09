#!/usr/bin/env python3
"""
tests/test_v134_w2_multires_guardrails.py — Permanent CI Guardrails for Kit v134.0.0 Wave 2.

Verifies all 5 resolutions (1280x720, 960x540, 1920x1080, 540x960, 1080x1920) across:
  1. Solo, 2-shot (symmetric 0.28/0.72 including 1280x720), mounted chariot/nandi multi-res scaling
  2. OTS_L / OTS_R hero auto-placement & portrait fg_actor horizontal intrusion cap (<= 0.34 * out_w)
  3. PIL subtitle fallback scaling, pixel-width textbbox wrapping, and portrait bottom Y < 0.78 * h
  4. Portrait CU (>= 1.15 * h) / ECU (>= 1.45 * h) bottom crop (y1 == h - 1) & WS +28*h/720 scaling
  5. Active weapon palm/tip socket preference
  6. Default [10, 244] warm_crayon clamp (unless palette_safe_clamp is False)
  7. vfx_windows half-open [t_start, t_end), 2-tuple replacement, and impact_frame/impact_flash/arrow_release
  8. mid_bg DoF blur with bridge_far_bg_tokens, sh.wind forwarding, and OTS screen_fg ordering
  9. costume, mouth_viseme, lighting_preset forwarding & actor2 auto-facing with actor_center_x_norm
 10. Version bump (134.0.0) & AUDIT_STATE.json schema
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List, Tuple
from unittest.mock import patch

import cv2
import numpy as np
from PIL import ImageFont

import creature_vehicle_rig as cvr
import episode_studio as es
import kit_version
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr
import sakuga_combat_vfx as scv
import svg_vfx_overlay_bridge as vfx_bridge

FIVE_RESOLUTIONS: Tuple[Tuple[int, int], ...] = (
    (1280, 720),
    (960, 540),
    (1920, 1080),
    (540, 960),
    (1080, 1920),
)


def _read_mp4_frames(mp4_path: Path) -> List[np.ndarray]:
    cap = cv2.VideoCapture(str(mp4_path))
    frames: List[np.ndarray] = []
    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()
    return frames


class TestV134W2MultiresGuardrails(unittest.TestCase):
    """Permanent multi-resolution & EpisodeStudio v134.0.0 CI guardrails."""

    # ------------------------------------------------------------------
    # 0. Version & AUDIT_STATE.json
    # ------------------------------------------------------------------
    def test_00_version_and_audit_state(self) -> None:
        self.assertGreaterEqual(kit_version.KIT_VERSION_INFO, (134, 0, 0))
        self.assertEqual(kit_version.get_version(), kit_version.KIT_VERSION)
        self.assertTrue(bool(kit_version.KIT_VERSION))

        audit_path = Path("AUDIT_STATE.json")
        self.assertTrue(audit_path.exists(), "AUDIT_STATE.json must exist")
        data = json.loads(audit_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("version"), kit_version.KIT_VERSION)
        self.assertIn(data.get("last_track_index"), range(9))
        self.assertEqual(data.get("open_blockers"), [])
        self.assertEqual(data.get("last_run_date"), "2026-12-09")

    # ------------------------------------------------------------------
    # 1. Mounted / Chariot multi-res scaling across all 5 resolutions
    # ------------------------------------------------------------------
    def test_01_mounted_chariot_and_nandi_multires_scaling(self) -> None:
        for out_w, out_h in FIVE_RESOLUTIONS:
            if out_h > out_w:
                exp_cw = max(120, min(int(out_w * 0.86), int(round(640.0 * out_h / 720.0))))
            else:
                exp_cw = max(120, int(round(640.0 * out_h / 720.0)))
            exp_ch = max(90, int(round(exp_cw * 480.0 / 640.0)))

            seen_raster_wh: List[Tuple[int, int]] = []
            seen_saddle_wh: List[Tuple[int, int]] = []
            seen_rider_sizes: List[int] = []

            orig_raster = cvr.rasterize_creature_rgba
            orig_saddle = cvr.get_creature_saddle_xy
            orig_pvr = pvr.render_character_sequence_with_sockets

            def _wrap_raster(*args: Any, **kwargs: Any) -> np.ndarray:
                seen_raster_wh.append((int(kwargs.get("width", 640)), int(kwargs.get("height", 480))))
                return orig_raster(*args, **kwargs)

            def _wrap_saddle(*args: Any, **kwargs: Any) -> Tuple[float, float]:
                seen_saddle_wh.append((int(kwargs.get("width", 640)), int(kwargs.get("height", 480))))
                return orig_saddle(*args, **kwargs)

            def _wrap_pvr(specs: List[Dict[str, Any]], **kwargs: Any) -> Any:
                if specs:
                    seen_rider_sizes.append(int(specs[0]["width"]))
                return orig_pvr(specs, **kwargs)

            with tempfile.TemporaryDirectory() as td:
                td_p = Path(td)
                studio = es.EpisodeStudio(width=out_w, height=out_h, fps=24, workers=2)
                shots = [
                    es.ShotBeat(
                        shot_id=f"chariot_{out_w}x{out_h}",
                        duration_s=0.16,
                        actor="rama",
                        clip="bow_draw_aim_release",
                        hold="bow",
                        creature_kind="chariot",
                        creature_track="chariot_charge_impact",
                        rider_on_mount=True,
                        creature_center_x_norm=0.50,
                        satsuei_preset="legacy",
                    ),
                    es.ShotBeat(
                        shot_id=f"nandi_{out_w}x{out_h}",
                        duration_s=0.16,
                        actor="shiva",
                        clip="living_breathing_idle",
                        creature_kind="nandi",
                        creature_track="nandi_noble_stance",
                        rider_on_mount=True,
                        satsuei_preset="legacy",
                    ),
                ]
                with (
                    patch.object(cvr, "rasterize_creature_rgba", side_effect=_wrap_raster),
                    patch.object(cvr, "get_creature_saddle_xy", side_effect=_wrap_saddle),
                    patch.object(pvr, "render_character_sequence_with_sockets", side_effect=_wrap_pvr),
                ):
                    res = studio.render_episode(
                        shots,
                        out_mp4=td_p / "out.mp4",
                        out_strip=td_p / "strip.png",
                        strict_qa=False,
                        subtitle_mode="pil",
                        satsuei_preset="legacy",
                        actor_light_wrap=False,
                    )
                self.assertTrue(Path(res["out_mp4"]).exists())
                self.assertTrue(seen_raster_wh, f"Expected creature raster calls at {out_w}x{out_h}")
                self.assertTrue(
                    all(wh == (exp_cw, exp_ch) for wh in seen_raster_wh),
                    f"At {out_w}x{out_h}, expected {(exp_cw, exp_ch)}, got {seen_raster_wh}",
                )
                self.assertTrue(
                    all(wh == (exp_cw, exp_ch) for wh in seen_saddle_wh),
                    f"At {out_w}x{out_h}, expected saddle {(exp_cw, exp_ch)}, got {seen_saddle_wh}",
                )
                exp_chariot_rider = max(es._MIN_PUPPET_RASTER_PX, max(120, int(round(exp_ch * 0.65))))
                self.assertEqual(
                    seen_rider_sizes[0],
                    exp_chariot_rider,
                    f"Chariot rider size mismatch at {out_w}x{out_h}: got {seen_rider_sizes[0]}, exp {exp_chariot_rider}",
                )

    # ------------------------------------------------------------------
    # 2. OTS_L / OTS_R hero auto-placement & portrait fg_ots <= 0.34 * out_w
    # ------------------------------------------------------------------
    def test_02_ots_hero_auto_placement_and_portrait_fg_cap(self) -> None:
        # 2a. Portrait _build_ots_fg_actor_layer horizontal intrusion cap
        for out_w, out_h in ((540, 960), (1080, 1920)):
            os_w = int(round(out_w * 1.15))
            os_h = int(round(out_h * 1.15))
            pad_x = (os_w - out_w) // 2
            pad_y = (os_h - out_h) // 2
            cel2 = np.zeros((int(out_w * 0.88), int(out_w * 0.88), 4), dtype=np.uint8)
            cel2[20:-20, 40:-40, :3] = 200
            cel2[20:-20, 40:-40, 3] = 255

            fg_l = es._build_ots_fg_actor_layer(cel2, os_w, os_h, out_w, out_h, pad_x, pad_y, "OTS_L")
            vis_l = fg_l[pad_y : pad_y + out_h, pad_x : pad_x + out_w, 3] > 10
            _, xs_l = np.where(vis_l)
            self.assertGreater(xs_l.size, 0, "OTS_L fg_actor should be visible")
            self.assertLessEqual(
                int(xs_l.max()),
                int(round(0.34 * out_w)),
                f"OTS_L intrusion {xs_l.max()} exceeds 0.34*{out_w} ({0.34 * out_w:.1f})",
            )

            fg_r = es._build_ots_fg_actor_layer(cel2, os_w, os_h, out_w, out_h, pad_x, pad_y, "OTS_R")
            vis_r = fg_r[pad_y : pad_y + out_h, pad_x : pad_x + out_w, 3] > 10
            _, xs_r = np.where(vis_r)
            self.assertGreater(xs_r.size, 0, "OTS_R fg_actor should be visible")
            intrusion_r = (out_w - 1) - int(xs_r.min())
            self.assertLessEqual(
                intrusion_r,
                int(round(0.34 * out_w)),
                f"OTS_R intrusion {intrusion_r} exceeds 0.34*{out_w}",
            )

        # 2b. Verify OTS_L places hero at ~0.62*w and OTS_R places hero at ~0.38*w
        captured_hero_x: Dict[str, List[int]] = {"OTS_L": [], "OTS_R": []}
        orig_comp = es._alpha_composite_rgba_onto_rgba

        for preset in ("OTS_L", "OTS_R"):
            with tempfile.TemporaryDirectory() as td:
                td_p = Path(td)
                studio = es.EpisodeStudio(width=540, height=960, fps=24, workers=2)
                sh = es.ShotBeat(
                    shot_id=f"ots_{preset}",
                    duration_s=0.16,
                    actor="rama",
                    clip="living_breathing_idle",
                    actor2="ravana",
                    clip2="living_breathing_idle",
                    camera_preset=preset,
                    satsuei_preset="legacy",
                )
                xs_seen: List[int] = []

                def _spy_comp(dst: np.ndarray, fg: np.ndarray, dest_xy: Tuple[int, int]) -> None:
                    # Hero layer composite (cel1 is square 475x475, fg_actor is larger 641x641)
                    if fg.shape[0] == fg.shape[1] and fg.shape[0] < 520:
                        xs_seen.append(int(dest_xy[0]) + fg.shape[1] // 2)
                    return orig_comp(dst, fg, dest_xy)

                with patch.object(es, "_alpha_composite_rgba_onto_rgba", side_effect=_spy_comp):
                    studio.render_episode(
                        [sh],
                        out_mp4=td_p / "ots.mp4",
                        out_strip=td_p / "ots.png",
                        strict_qa=False,
                        subtitle_mode="pil",
                        satsuei_preset="legacy",
                        actor_light_wrap=False,
                    )
                captured_hero_x[preset] = xs_seen

        os_w = int(round(540 * 1.15))
        pad_x = (os_w - 540) // 2
        self.assertTrue(captured_hero_x["OTS_L"] and captured_hero_x["OTS_R"])
        cx_l = captured_hero_x["OTS_L"][0] - pad_x
        cx_r = captured_hero_x["OTS_R"][0] - pad_x
        self.assertAlmostEqual(cx_l / 540.0, 0.62, delta=0.05)
        self.assertAlmostEqual(cx_r / 540.0, 0.38, delta=0.05)

    # ------------------------------------------------------------------
    # 3. PIL subtitle fallback scaling, pixel wrapping, portrait Y < 0.78*h
    # ------------------------------------------------------------------
    def test_03_pil_subtitle_fallback_all_five_resolutions(self) -> None:
        long_text = (
            "Dharma endures through every storm when courage meets devotion across the sacred battlefield of Lanka."
        )
        for w, h in FIVE_RESOLUTIONS:
            base = np.full((h, w, 3), 120, dtype=np.uint8)
            canvas = base.copy()
            sub_sz = max(18, int(h * 0.030))
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sub_sz)
            except Exception:
                font = ImageFont.load_default()
            es._draw_subtitle_scrim(canvas, long_text, font)
            # Check warm-crayon bounds [10, 244]
            self.assertGreaterEqual(int(canvas.min()), 10)
            self.assertLessEqual(int(canvas.max()), 244)
            # Identify bright text pixels (drawn in (244, 232, 206))
            text_mask = (canvas[:, :, 0] > 180) & (canvas[:, :, 1] > 170)
            ys, xs = np.where(text_mask)
            self.assertGreater(ys.size, 0, f"Subtitle text not rendered at {w}x{h}")
            # Horizontal margins respected (no clipping at edges)
            self.assertGreaterEqual(int(xs.min()), max(8, int(w * 0.03)), f"Left overflow at {w}x{h}")
            self.assertLessEqual(int(xs.max()), w - max(8, int(w * 0.03)), f"Right overflow at {w}x{h}")
            if h > w:
                # Portrait bottom Y strictly above 0.78 * h
                self.assertLess(
                    int(ys.max()),
                    int(0.78 * h),
                    f"Portrait subtitle bottom {ys.max()} >= 0.78*{h} ({0.78 * h:.1f})",
                )

    # ------------------------------------------------------------------
    # 4. CU / ECU on 9:16 portrait + WS +28 scaling
    # ------------------------------------------------------------------
    def test_04_cu_ecu_portrait_and_ws_offset_scaling(self) -> None:
        # WS +28 offset scales with h / 720.0
        _, (_, wy_720) = es._resolve_shot_framing("WS", 580, (350, 70), canvas_size=(1280, 720))
        _, (_, wy_1080) = es._resolve_shot_framing("WS", 870, (525, 105), canvas_size=(1920, 1080))
        _, (_, wy_540) = es._resolve_shot_framing("WS", 435, (262, 52), canvas_size=(960, 540))
        self.assertEqual(wy_720, int(round(70 + (580 - int(round(580 * 0.82))) + 28.0)))
        self.assertEqual(wy_1080, int(round(105 + (870 - int(round(870 * 0.82))) + 28.0 * 1.5)))
        self.assertEqual(wy_540, int(round(52 + (435 - int(round(435 * 0.82))) + 28.0 * 0.75)))

        # Portrait CU >= 1.15 * h, ECU >= 1.45 * h
        for w, h in ((540, 960), (1080, 1920)):
            base_sz = min(int(round(w * 0.88)), int(round(h * 0.52)))
            top_y = int(round(70.0 * h / 720.0))
            base_xy = (int(round(0.5 * w - base_sz * 0.5)), top_y)
            cu_sz, (cu_x, cu_y) = es._resolve_shot_framing("CU", base_sz, base_xy, canvas_size=(w, h))
            ecu_sz, (ecu_x, ecu_y) = es._resolve_shot_framing("ECU", base_sz, base_xy, canvas_size=(w, h))
            self.assertGreaterEqual(cu_sz, int(1.15 * h))
            self.assertGreaterEqual(ecu_sz, int(1.45 * h))
            # Horizontal center preserved
            self.assertAlmostEqual(cu_x + cu_sz * 0.5, w * 0.5, delta=2.0)
            self.assertAlmostEqual(ecu_x + ecu_sz * 0.5, w * 0.5, delta=2.0)

        # Render real portrait CU & ECU hero cel and verify bottom crops cleanly at y1 == h - 1
        w, h = 540, 960
        base_sz = min(int(round(w * 0.88)), int(round(h * 0.52)))
        top_y = int(round(70.0 * h / 720.0))
        base_xy = (int(round(0.5 * w - base_sz * 0.5)), top_y)
        for fr in ("CU", "ECU"):
            eff_sz, (ex, ey) = es._resolve_shot_framing(fr, base_sz, base_xy, canvas_size=(w, h))
            cels, _ = pvr.render_character_sequence_with_sockets(
                [{"actor": "rama", "view": "3/4", "facing": 1, "emotion": "determined",
                  "clip": "living_breathing_idle", "clip_u": 0.25, "width": eff_sz, "height": eff_sz, "uid": f"pt_{fr}"}],
                workers=1, use_cache=True,
            )
            layer = np.zeros((h, w, 4), dtype=np.uint8)
            es._alpha_composite_rgba_onto_rgba(layer, cels[0], (ex, ey))
            ys, _ = np.where(layer[:, :, 3] > 20)
            self.assertGreater(ys.size, 0)
            self.assertEqual(int(ys.max()), h - 1, f"Portrait {fr} must crop cleanly at bottom y1 == {h - 1}, got {ys.max()}")

    # ------------------------------------------------------------------
    # 5. Active weapon palm/tip socket preference
    # ------------------------------------------------------------------
    def test_05_active_weapon_palm_tip_socket_preferred(self) -> None:
        seen_ctx: List[Any] = []
        orig_comp = vfx_bridge.composite_vfx_overlay_rgb

        def _spy_vfx(canvas: np.ndarray, token: str, *args: Any, **kwargs: Any) -> bool:
            if kwargs.get("spatial_ctx") is not None:
                seen_ctx.append(kwargs["spatial_ctx"])
            return orig_comp(canvas, token, *args, **kwargs)

        orig_pvr = pvr.render_character_sequence_with_sockets

        def _inject_active_socket(specs: List[Dict[str, Any]], **kwargs: Any) -> Any:
            cels, socks = orig_pvr(specs, **kwargs)
            for sk in socks:
                sk["palm_R"] = (100.0, 100.0)
                sk["palm_L"] = (50.0, 100.0)
                sk["active_weapon_palm"] = (420.0, 260.0)
                sk["active_weapon_tip"] = (500.0, 140.0)
            return cels, socks

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            studio = es.EpisodeStudio(width=1280, height=720, fps=24, workers=1)
            sh = es.ShotBeat(
                shot_id="active_sock",
                duration_s=0.16,
                actor="rama",
                clip="living_breathing_idle",
                hold="bow",
                vfx_fx=["komorebi_dapple"],
                cam_move=mcc.CameraMoveV101(pan_start_xy=(0, 0), pan_end_xy=(0, 0), zoom_start=1.0, zoom_end=1.0),
                satsuei_preset="legacy",
            )
            with (
                patch.object(pvr, "render_character_sequence_with_sockets", side_effect=_inject_active_socket),
                patch.object(vfx_bridge, "composite_vfx_overlay_rgb", side_effect=_spy_vfx),
            ):
                studio.render_episode(
                    [sh],
                    out_mp4=td_p / "sock.mp4",
                    out_strip=td_p / "sock.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    satsuei_preset="legacy",
                    actor_light_wrap=False,
                )
        self.assertTrue(seen_ctx, "Expected bridged VFX call with VfxSpatialContext")
        # active_weapon_palm=(420, 260) on actor at x=350 -> ~770/1280 = 0.601 (vs palm_R=(100,100) -> ~450/1280 = 0.35)
        self.assertGreater(seen_ctx[0].actor1_palm_xy[0], 0.55)
        self.assertGreater(seen_ctx[0].actor1_tip_xy[0], 0.60)

    # ------------------------------------------------------------------
    # 6. Default [10, 244] warm_crayon clamp (unless palette_safe_clamp=False)
    # ------------------------------------------------------------------
    def test_06_default_warm_crayon_palette_clamp(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            studio = es.EpisodeStudio(width=960, height=540, fps=24, workers=2)
            # Default palette_safe_clamp=None with style_profile="warm_crayon" -> strictly [10, 244]
            sh_default = es.ShotBeat(
                shot_id="wc_default",
                duration_s=0.16,
                actor="rama",
                clip="living_breathing_idle",
                vfx_fx=["impact_flash"],
                satsuei_preset="legacy",
            )
            res = studio.render_episode(
                [sh_default],
                out_mp4=td_p / "wc.mp4",
                out_strip=td_p / "wc.png",
                strict_qa=False,
                subtitle_mode="pil",
                style_profile="warm_crayon",
                satsuei_preset="legacy",
                actor_light_wrap=False,
            )
            self.assertEqual(res["pure_black_pixels"], 0)
            self.assertEqual(res["pure_white_pixels"], 0)

            # Verify palette_safe_clamp=False bypasses clamp on saturated synthetic satsuei output
            class _ExtremeSat:
                def apply_frame(self, img: np.ndarray, frame_idx: int = 0) -> np.ndarray:
                    out = img.copy()
                    out[0:10, 0:10] = 0
                    out[10:20, 10:20] = 255
                    return out

            sh_off = es.ShotBeat(
                shot_id="wc_off",
                duration_s=0.12,
                actor="rama",
                clip="living_breathing_idle",
                palette_safe_clamp=False,
                satsuei_preset=None,
            )
            sh_on = es.ShotBeat(
                shot_id="wc_on",
                duration_s=0.12,
                actor="rama",
                clip="living_breathing_idle",
                palette_safe_clamp=None,
                satsuei_preset=None,
            )
            import anime_satsuei_optics as aso
            with patch.object(aso, "SatsueiCompositor", return_value=_ExtremeSat()):
                r_on = studio.render_episode(
                    [sh_on],
                    out_mp4=td_p / "on.mp4",
                    out_strip=td_p / "on.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    style_profile="warm_crayon",
                    satsuei_preset="dawn_radiance",
                    actor_light_wrap=False,
                )
                r_off = studio.render_episode(
                    [sh_off],
                    out_mp4=td_p / "off.mp4",
                    out_strip=td_p / "off.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    style_profile="warm_crayon",
                    satsuei_preset="dawn_radiance",
                    actor_light_wrap=False,
                )
            self.assertEqual(r_on["pure_black_pixels"], 0)
            self.assertEqual(r_on["pure_white_pixels"], 0)
            self.assertGreater(r_off["pure_black_pixels"], 0)
            self.assertGreater(r_off["pure_white_pixels"], 0)

    # ------------------------------------------------------------------
    # 7. vfx_windows half-open [t_start, t_end), 2-tuple replacement, impact/arrow
    # ------------------------------------------------------------------
    def test_07_vfx_windows_boundaries_and_native_tokens(self) -> None:
        # 7a. Half-open [t_start, t_end) and final-frame inclusion
        wins = [(0.0, 0.5, ["a"]), (0.5, 1.0, ["b"])]
        toks_mid, _ = es._active_window_vfx_tokens_with_phases(wins, 0.5, is_final_frame=False)
        self.assertEqual(toks_mid, ["b"], "At boundary t=0.5, [0.0, 0.5) must exclude 'a'")
        toks_end_nonfinal, _ = es._active_window_vfx_tokens_with_phases(wins, 1.0, is_final_frame=False)
        self.assertEqual(toks_end_nonfinal, [])
        toks_end_final, phases_end = es._active_window_vfx_tokens_with_phases(wins, 1.0, is_final_frame=True)
        self.assertEqual(toks_end_final, ["b"])
        self.assertAlmostEqual(phases_end["b"], 1.0, places=3)

        # 7b. Later 2-tuple at identical timestamp replaces earlier one
        wins2 = [(0.2, ["old_fx"]), (0.2, ["new_fx"])]
        toks2, _ = es._active_window_vfx_tokens_with_phases(wins2, 0.3)
        self.assertEqual(toks2, ["new_fx"])
        wins2_clear = [(0.2, ["old_fx"]), (0.2, [])]
        toks2c, _ = es._active_window_vfx_tokens_with_phases(wins2_clear, 0.3)
        self.assertEqual(toks2c, [])

        # 7c. Custom early windows fire impact_frame, impact_flash, arrow_release
        kuro_calls: List[int] = []
        flash_calls: List[str] = []
        arrow_calls: List[float] = []

        orig_kuro = es._call_kurokoma_impact_frame
        orig_flash = scv.apply_impact_flash_and_speedlines_pil
        orig_arrow = scv.render_arrow_release_vfx_pil

        def _spy_kuro(canvas: np.ndarray, mask: np.ndarray, frame_phase: int, impact_xy_norm: Any) -> None:
            kuro_calls.append(int(frame_phase))
            return orig_kuro(canvas, mask, frame_phase, impact_xy_norm)

        def _spy_flash(canvas: np.ndarray, cs: Any, impact_xy_norm: Any = (0.5, 0.5)) -> Any:
            flash_calls.append(str(cs.flash_polarity))
            return orig_flash(canvas, cs, impact_xy_norm=impact_xy_norm)

        def _spy_arrow(canvas: np.ndarray, grip_s: Any, rel_u: float, **kwargs: Any) -> Any:
            arrow_calls.append(float(rel_u))
            return orig_arrow(canvas, grip_s, rel_u, **kwargs)

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            studio = es.EpisodeStudio(width=960, height=540, fps=24, workers=2)
            sh = es.ShotBeat(
                shot_id="early_vfx_win",
                duration_s=1.0,
                actor="rama",
                clip="living_breathing_idle",
                vfx_windows=[
                    (0.0, 0.12, ["impact_frame"]),
                    (0.12, 0.24, ["impact_flash"]),
                    (0.04, 0.20, ["arrow_release"]),
                ],
                satsuei_preset="legacy",
            )
            with (
                patch.object(es, "_call_kurokoma_impact_frame", side_effect=_spy_kuro),
                patch.object(scv, "apply_impact_flash_and_speedlines_pil", side_effect=_spy_flash),
                patch.object(scv, "render_arrow_release_vfx_pil", side_effect=_spy_arrow),
            ):
                studio.render_episode(
                    [sh],
                    out_mp4=td_p / "win.mp4",
                    out_strip=td_p / "win.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    satsuei_preset="legacy",
                    actor_light_wrap=False,
                )
        self.assertIn(0, kuro_calls)
        self.assertIn(1, kuro_calls)
        self.assertTrue(any(p in ("dark_ink", "warm_ivory") for p in flash_calls), f"flash_calls={flash_calls}")
        self.assertGreaterEqual(len(arrow_calls), 2, f"arrow_calls={arrow_calls}")

    # ------------------------------------------------------------------
    # 8. mid_bg DoF blur + sh.wind forwarding + OTS screen_fg ordering
    # ------------------------------------------------------------------
    def test_08_mid_bg_dof_wind_forwarding_and_ots_screen_fg_order(self) -> None:
        call_order: List[str] = []
        seen_winds: List[Any] = []
        dof_calls: List[float] = []

        orig_vfx = vfx_bridge.composite_vfx_overlay_rgb
        orig_dof = es._composite_warped_rgba_with_dof

        def _spy_vfx(canvas: np.ndarray, token: str, *args: Any, **kwargs: Any) -> bool:
            call_order.append(f"vfx:{token}")
            seen_winds.append(kwargs.get("wind"))
            return orig_vfx(canvas, token, *args, **kwargs)

        def _spy_dof(canvas: np.ndarray, warped: np.ndarray, dz: float, dof_s: float, *, actor_rack_active: bool = False) -> None:
            dof_calls.append(float(dz))
            if actor_rack_active:
                call_order.append("dof_actor")
            else:
                call_order.append("dof_mid_bg")
            return orig_dof(canvas, warped, dz, dof_s, actor_rack_active=actor_rack_active)

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            studio = es.EpisodeStudio(width=960, height=540, fps=24, workers=2)
            # Pick a far-bg token + a screen-fg token ("komorebi_dapple") on an OTS shot with crowd_preset + wind
            far_bg_tok = next(
                t for t in vfx_bridge.list_supported_vfx_tokens()
                if not vfx_bridge.is_split_depth_vfx(t) and vfx_bridge.get_vfx_depth_layer(t) == "bg"
            )
            sh = es.ShotBeat(
                shot_id="ots_screen_fg",
                duration_s=0.12,
                actor="rama",
                clip="living_breathing_idle",
                actor2="ravana",
                clip2="living_breathing_idle",
                crowd_preset="vanara_sena",
                camera_preset="OTS_L",
                vfx_fx=[far_bg_tok, "komorebi_dapple", "eye_cut_in_bar"],
                wind=1.75,
                satsuei_preset="legacy",
            )
            with (
                patch.object(vfx_bridge, "composite_vfx_overlay_rgb", side_effect=_spy_vfx),
                patch.object(es, "_composite_warped_rgba_with_dof", side_effect=_spy_dof),
            ):
                studio.render_episode(
                    [sh],
                    out_mp4=td_p / "ots_fg.mp4",
                    out_strip=td_p / "ots_fg.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    satsuei_preset="legacy",
                    actor_light_wrap=False,
                )

        # 1. mid_bg DoF was called when bridge_far_bg_tokens was active
        self.assertIn("dof_mid_bg", call_order, f"Expected dof_mid_bg in {call_order}")
        # 2. wind=1.75 was forwarded to composite_vfx_overlay_rgb
        self.assertTrue(all(w == 1.75 for w in seen_winds) and len(seen_winds) > 0, f"seen_winds={seen_winds}")
        # 3. Screen-space overlays (komorebi_dapple, eye_cut_in_bar) ran AFTER the 2nd dof_actor (OTS fg_actor)
        first_frame_events = call_order[:6]
        last_actor_dof_idx = max(i for i, e in enumerate(first_frame_events) if e == "dof_actor")
        for sftok in ("vfx:komorebi_dapple", "vfx:eye_cut_in_bar"):
            self.assertIn(sftok, first_frame_events)
            self.assertGreater(
                first_frame_events.index(sftok),
                last_actor_dof_idx,
                f"{sftok} must composite AFTER OTS fg_actor: {first_frame_events}",
            )

    # ------------------------------------------------------------------
    # 9. Field wiring (costume, mouth_viseme, lighting_preset) & auto-facing + 1280x720 2-shot
    # ------------------------------------------------------------------
    def test_09_field_wiring_and_actor2_autofacing_with_center_x_norm(self) -> None:
        captured_specs: List[List[Dict[str, Any]]] = []
        orig_pvr = pvr.render_character_sequence_with_sockets

        def _spy_pvr(specs: List[Dict[str, Any]], **kwargs: Any) -> Any:
            captured_specs.append([dict(s) for s in specs])
            return orig_pvr(specs, **kwargs)

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            studio = es.EpisodeStudio(width=1280, height=720, fps=24, workers=2)
            # Shot A: actor1 on RIGHT (0.75), actor2 on LEFT (0.25) -> eff_xy2[0] < eff_xy[0] -> actor2 auto-faces RIGHT (+1)!
            sh_swapped = es.ShotBeat(
                shot_id="swapped_norm",
                duration_s=0.12,
                actor="rama",
                clip="living_breathing_idle",
                actor2="ravana",
                clip2="living_breathing_idle",
                actor_center_x_norm=0.75,
                actor2_center_x_norm=0.25,
                costume="vanavasa_bark",
                mouth_viseme="AA",
                lighting_preset="sunset_backlit",
                satsuei_preset="legacy",
            )
            # Shot B: default 1280x720 2-shot -> symmetric 0.28 / 0.72 and actor2 auto-faces LEFT (-1)
            sh_default_2shot = es.ShotBeat(
                shot_id="default_2shot_720",
                duration_s=0.12,
                actor="rama",
                clip="living_breathing_idle",
                actor2="ravana",
                clip2="living_breathing_idle",
                satsuei_preset="legacy",
            )
            with patch.object(pvr, "render_character_sequence_with_sockets", side_effect=_spy_pvr):
                studio.render_episode(
                    [sh_swapped, sh_default_2shot],
                    out_mp4=td_p / "wire.mp4",
                    out_strip=td_p / "wire.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    satsuei_preset="legacy",
                    actor_light_wrap=False,
                )

        # captured_specs has 4 entries: [shA_a1, shA_a2, shB_a1, shB_a2]
        self.assertEqual(len(captured_specs), 4)
        a1_s = captured_specs[0][0]
        a2_s = captured_specs[1][0]
        self.assertEqual(a1_s.get("costume"), "vanavasa_bark")
        self.assertEqual(a1_s.get("mouth_viseme"), "AA")
        self.assertEqual(a1_s.get("viseme"), "AA")
        self.assertEqual(a1_s.get("lighting_preset"), "sunset_backlit")
        self.assertEqual(a2_s.get("costume"), "vanavasa_bark")
        self.assertEqual(a2_s.get("mouth_viseme"), "AA")
        self.assertEqual(a2_s.get("lighting_preset"), "sunset_backlit")
        # Swapped via actor_center_x_norm: actor2 is LEFT of actor1 -> auto_f2 == +1
        self.assertEqual(a2_s.get("facing"), 1, "actor2 left of actor1 via center_x_norm must auto-face +1")
        # Default 1280x720 2-shot: actor2 is RIGHT of actor1 -> auto_f2 == -1
        self.assertEqual(captured_specs[3][0].get("facing"), -1)

    # ------------------------------------------------------------------
    # 10. End-to-end solo + 2-shot render across all 5 resolutions
    # ------------------------------------------------------------------
    def test_10_solo_and_twoshot_all_five_resolutions(self) -> None:
        for out_w, out_h in FIVE_RESOLUTIONS:
            with tempfile.TemporaryDirectory() as td:
                td_p = Path(td)
                studio = es.EpisodeStudio(width=out_w, height=out_h, fps=24, workers=2)
                shots = [
                    es.ShotBeat(
                        shot_id=f"solo_{out_w}x{out_h}",
                        duration_s=0.12,
                        actor="rama",
                        clip="living_breathing_idle",
                        subtitle="Rama stands resolute at dawn.",
                        satsuei_preset="legacy",
                    ),
                    es.ShotBeat(
                        shot_id=f"duo_{out_w}x{out_h}",
                        duration_s=0.12,
                        actor="rama",
                        clip="living_breathing_idle",
                        actor2="ravana",
                        clip2="living_breathing_idle",
                        satsuei_preset="legacy",
                    ),
                ]
                res = studio.render_episode(
                    shots,
                    out_mp4=td_p / "ep.mp4",
                    out_strip=td_p / "ep.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    style_profile="warm_crayon",
                    satsuei_preset="legacy",
                    actor_light_wrap=False,
                )
                mp4 = Path(res["out_mp4"])
                self.assertTrue(mp4.exists())
                frames = _read_mp4_frames(mp4)
                self.assertGreaterEqual(len(frames), 4)
                self.assertEqual(frames[0].shape[:2], (out_h, out_w))
                self.assertEqual(res["pure_black_pixels"], 0)
                self.assertEqual(res["pure_white_pixels"], 0)


if __name__ == "__main__":
    unittest.main()
