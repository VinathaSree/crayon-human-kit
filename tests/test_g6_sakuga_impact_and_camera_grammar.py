#!/usr/bin/env python3
"""
tests/test_g6_sakuga_impact_and_camera_grammar.py — Kit v129.0.0 G6 Verification Suite

Verifies:
  1. Live hitstop actor freeze (0 pixel delta across frozen frames) + auto-synced
     1-frame directional camera recoil punch on release (`episode_studio`).
  2. Silhouette-aware 2-frame Kurokoma impact frame (`render_kurokoma_impact_frame`)
     on a real Rama alpha mask: foreground/background luminance contrast >= 140,
     inverted polarity between phase 0 and phase 1, and strict [10, 244] codec safety.
  3. OTS `fg_actor` (z=0.18) vs `hero` (z=0.50) rack-focus Laplacian sharpness shift
     in `compose_multiplane_frame()`, plus `LOW_HERO` keystone pitch (`pitch_deg=10.0`)
     and `DUTCH_TENSION` roll.
  4. 3-cel `render_ribbon_weapon_trail_pil`, frame-animated split-depth speedlines
     (`frame_idx=0 != frame_idx=1`), and 4-panel visual QA strip at
     `/tmp/g6_v129_sakuga_impact_and_camera_grammar_ab.png`.
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import episode_studio as es
import high_detail_backdrop_router as hdbr
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr
import sakuga_combat_vfx as scv
import skeletal_pose_engine as spe


QA_STRIP_PATH = Path("/tmp/g6_v129_sakuga_impact_and_camera_grammar_ab.png")


def _laplacian_sharpness_var(rgb: np.ndarray) -> float:
    """Compute discrete 4-neighbor Laplacian variance on luminance as a sharpness metric."""
    lum = (
        0.299 * rgb[:, :, 0].astype(np.float64)
        + 0.587 * rgb[:, :, 1].astype(np.float64)
        + 0.114 * rgb[:, :, 2].astype(np.float64)
    )
    lap = (
        -4.0 * lum[1:-1, 1:-1]
        + lum[:-2, 1:-1]
        + lum[2:, 1:-1]
        + lum[1:-1, :-2]
        + lum[1:-1, 2:]
    )
    return float(np.var(lap))


def _render_real_actor_cel(
    actor: str,
    clip: str = "living_breathing_idle",
    *,
    view: str = "3/4",
    emotion: str = "determined",
    hold: str | None = None,
    size: int = 540,
    clip_u: float = 0.45,
    uid: str = "g6_actor",
) -> Tuple[np.ndarray, Dict[str, Tuple[float, float]]]:
    pose = spe.evaluate_pose_track(clip, clip_u)
    specs = [
        {
            "actor": actor,
            "view": view,
            "emotion": emotion,
            "clip": clip,
            "clip_u": clip_u,
            "hold": hold,
            "pose_state": pose,
            "width": size,
            "height": size,
            "uid": uid,
            "proportion_mode": "theatrical_anime",
        }
    ]
    cels, socks = pvr.render_character_sequence_with_sockets(specs, workers=1, use_cache=True)
    return cels[0], (socks[0] if socks else {})


class TestG6SakugaImpactAndCameraGrammar(unittest.TestCase):
    """Kit v129.0.0 G6 verification suite."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.W, cls.H = 1280, 720
        cls.pad_x, cls.pad_y = mcc.get_overscan_padding((cls.W, cls.H))
        cls.os_w, cls.os_h = cls.W + 2 * cls.pad_x, cls.H + 2 * cls.pad_y

        # Render shared real theatrical Rama & Ravana cels + backdrop once for speed
        cls.rama_cel, cls.rama_socks = _render_real_actor_cel(
            "rama",
            clip="sword_diagonal_slash",
            view="3/4",
            emotion="determined",
            hold="bow",
            size=540,
            clip_u=0.55,
            uid="g6_rama",
        )
        cls.ravana_cel, cls.ravana_socks = _render_real_actor_cel(
            "ravana",
            clip="living_breathing_idle",
            view="3/4",
            emotion="angry",
            hold="sword",
            size=540,
            clip_u=0.35,
            uid="g6_ravana",
        )
        _svg, cls.bg_os = hdbr.render_high_detail_backdrop(
            "lanka_palace_court",
            width=cls.os_w,
            height=cls.os_h,
            t=0.25,
            uid="g6_lanka_bg",
        )

    def test_01_hitstop_freeze_zero_delta_and_recoil_sync(self) -> None:
        """During cstate.is_frozen, actor cel_idx stays locked (0 pixel delta) and auto recoil fires on release."""
        fps = 24
        duration_s = 1.5
        n_frames = int(round(duration_s * fps))
        n_cels = (n_frames + 1) // 2
        tl = scv.CombatBeatTimeline(
            anticipation_s=(0.0, 0.35),
            strike_s=(0.35, 0.50),
            impact_t_s=0.50,
            hit_stop_frames=4,
            flash_frames=2,
            follow_through_s=0.50,
            impact_xy=(0.58, 0.44),
        )

        # 1. Verify cel schedule locks cel_idx, cel_idx2, and u_actor across entire 4-frame hitstop window
        schedule = es._compute_shot_cel_schedule(n_frames, n_cels, duration_s, tl, fps=fps)
        frozen_entries = [(lf, entry) for lf, entry in enumerate(schedule) if entry[3] is not None and entry[3].is_frozen]
        self.assertGreaterEqual(len(frozen_entries), 3, "Expected at least 3 frozen frames in 4-frame hitstop window")

        # Synthesize distinct per-cel actor buffers to prove 0 pixel delta during hitstop
        dummy_cels = [
            np.full((64, 64, 4), (40 + ci * 9) % 240, dtype=np.uint8)
            for ci in range(n_cels)
        ]
        first_ci1, first_ci2, first_u_act, _ = frozen_entries[0][1]
        ref_actor_px = dummy_cels[first_ci1].copy()

        for lf, (ci1, ci2, u_act, cstate) in frozen_entries:
            self.assertEqual(ci1, first_ci1, f"Frame {lf}: cel_idx drifted during hitstop ({ci1} != {first_ci1})")
            self.assertEqual(ci2, first_ci2, f"Frame {lf}: cel_idx2 drifted during hitstop ({ci2} != {first_ci2})")
            self.assertAlmostEqual(u_act, first_u_act, places=6, msg=f"Frame {lf}: u_actor drifted during hitstop")
            pixel_delta = int(np.abs(dummy_cels[ci1].astype(np.int16) - ref_actor_px.astype(np.int16)).sum())
            self.assertEqual(pixel_delta, 0, f"Frame {lf}: expected 0 actor pixel delta during hitstop, got {pixel_delta}")

        # Verify cel_idx advances normally AFTER hitstop release
        last_frozen_lf = frozen_entries[-1][0]
        post_ci1, _, _, post_cs = schedule[min(n_frames - 1, last_frozen_lf + 2)]
        self.assertFalse(post_cs.is_frozen)
        self.assertGreater(post_ci1, first_ci1, "cel_idx should resume advancing after hitstop release")

        # 2. Verify auto-synced 1-frame camera recoil punch fires immediately on release
        shot = es.ShotBeat(
            shot_id="g6_hitstop_test",
            duration_s=duration_s,
            actor="rama",
            clip="sword_diagonal_slash",
            combat_tl=tl,
            cam_move=mcc.CameraMoveV101(handheld_amp_px=0.0, zoom_start=1.0, zoom_end=1.0),
        )
        eff_move = es._resolve_camera_move_for_shot(shot, fps=fps)
        self.assertEqual(len(eff_move.impulses), 1, "Expected 1 auto-synced recoil ImpactImpulse")

        expected_t_hit = (tl.impact_t_s + tl.hit_stop_frames / float(fps)) / duration_s
        auto_imp = eff_move.impulses[0]
        self.assertAlmostEqual(auto_imp.t_hit, expected_t_hit, places=4)
        self.assertTrue(getattr(auto_imp, "instant_recoil", False), "Auto-synced impulse should set instant_recoil=True")

        cam_before = mcc.evaluate_camera_move(eff_move, expected_t_hit - 0.02, 0.0, shot_duration_s=duration_s)
        cam_release = mcc.evaluate_camera_move(eff_move, expected_t_hit + 0.002, 0.0, shot_duration_s=duration_s)
        recoil_disp = math.hypot(cam_release.shake_x - cam_before.shake_x, cam_release.shake_y - cam_before.shake_y)
        zoom_delta = cam_release.zoom - cam_before.zoom
        self.assertGreater(recoil_disp, 3.0, f"Expected immediate recoil displacement > 3px on release, got {recoil_disp:.2f}")
        self.assertGreater(zoom_delta, 0.015, f"Expected immediate zoom punch > 0.015 on release, got {zoom_delta:.4f}")

        # 3. Verify no duplicate impulse when manual impulse is already near impact_t_s
        manual_shot = es.ShotBeat(
            shot_id="g6_manual_imp",
            duration_s=duration_s,
            actor="rama",
            clip="sword_diagonal_slash",
            combat_tl=tl,
            cam_move=mcc.CameraMoveV101(
                impulses=(mcc.ImpactImpulse(t_hit=expected_t_hit, amp_xy=12.0),)
            ),
        )
        eff_manual = es._resolve_camera_move_for_shot(manual_shot, fps=fps)
        self.assertEqual(len(eff_manual.impulses), 1, "Should not add duplicate recoil impulse near manual impulse")

    def test_02_kurokoma_impact_frame_polarity_and_codec_safety(self) -> None:
        """Kurokoma phase 0/1 on real Rama alpha mask: contrast >= 140, inverted polarity, [10, 244] codec-safe."""
        hero_layer = np.zeros((self.H, self.W, 4), dtype=np.uint8)
        es._alpha_composite_rgba_onto_rgba(hero_layer, self.rama_cel, (370, 120))
        hero_alpha = hero_layer[:, :, 3]
        fg_mask = hero_alpha >= 32
        bg_mask = hero_alpha < 32
        self.assertGreater(int(fg_mask.sum()), 5000, "Real Rama alpha mask should have substantial foreground pixels")

        base_canvas = self.bg_os[self.pad_y : self.pad_y + self.H, self.pad_x : self.pad_x + self.W].copy()
        pvr.alpha_composite_rgba_onto_rgb(base_canvas, hero_layer, (0, 0))

        phase0 = scv.render_kurokoma_impact_frame(
            base_canvas.copy(), hero_alpha, frame_phase=0, impact_xy=(0.54, 0.44)
        )
        phase1 = scv.render_kurokoma_impact_frame(
            base_canvas.copy(), hero_alpha, frame_phase=1, impact_xy=(0.54, 0.44)
        )

        for label, frame in (("phase0", phase0), ("phase1", phase1)):
            self.assertEqual(frame.shape, (self.H, self.W, 3))
            self.assertGreaterEqual(int(frame.min()), 10, f"{label}: pixel below codec-safe floor 10")
            self.assertLessEqual(int(frame.max()), 244, f"{label}: pixel above codec-safe ceiling 244")
            pure_black = int((frame.sum(axis=2) == 0).sum())
            pure_white = int((frame.sum(axis=2) == 765).sum())
            self.assertEqual(pure_black, 0, f"{label}: found {pure_black} pure black pixels")
            self.assertEqual(pure_white, 0, f"{label}: found {pure_white} pure white pixels")

        lum0 = 0.299 * phase0[:, :, 0] + 0.587 * phase0[:, :, 1] + 0.114 * phase0[:, :, 2]
        lum1 = 0.299 * phase1[:, :, 0] + 0.587 * phase1[:, :, 1] + 0.114 * phase1[:, :, 2]

        fg_l0, bg_l0 = float(lum0[fg_mask].mean()), float(lum0[bg_mask].mean())
        fg_l1, bg_l1 = float(lum1[fg_mask].mean()), float(lum1[bg_mask].mean())

        contrast0 = abs(fg_l0 - bg_l0)
        contrast1 = abs(fg_l1 - bg_l1)
        self.assertGreaterEqual(
            contrast0, 140.0, f"Phase 0 FG/BG luminance contrast {contrast0:.1f} < 140 (fg={fg_l0:.1f}, bg={bg_l0:.1f})"
        )
        self.assertGreaterEqual(
            contrast1, 140.0, f"Phase 1 FG/BG luminance contrast {contrast1:.1f} < 140 (fg={fg_l1:.1f}, bg={bg_l1:.1f})"
        )

        # Strictly inverted polarity between phase 0 and phase 1
        self.assertLess(
            (fg_l0 - bg_l0) * (fg_l1 - bg_l1),
            0.0,
            f"Expected inverted polarity between phase 0 ({fg_l0 - bg_l0:+.1f}) and phase 1 ({fg_l1 - bg_l1:+.1f})",
        )

    def test_03_ots_fg_actor_blur_rack_focus_and_low_hero_keystone(self) -> None:
        """OTS fg_actor (z=0.18) vs hero (z=0.50) rack-focus sharpness shift + LOW_HERO pitch & DUTCH_TENSION roll."""
        hero_layer = np.zeros((self.os_h, self.os_w, 4), dtype=np.uint8)
        # Place Rama on the right-center hero plane
        es._alpha_composite_rgba_onto_rgba(hero_layer, self.rama_cel, (560 + self.pad_x, 120 + self.pad_y))

        # Build darkened 1.35x Ravana silhouette on fg_actor left edge
        fg_actor_layer = es._build_ots_fg_actor_layer(
            self.ravana_cel, self.os_w, self.os_h, self.W, self.H, self.pad_x, self.pad_y, "OTS_L"
        )

        planes = {
            "far_bg": self.bg_os,
            "mid_bg": None,
            "hero": hero_layer,
            "fg_actor": fg_actor_layer,
            "fg": None,
        }

        cam_focus_hero = mcc.CameraStateEval(0.0, 0.0, 1.04, 0.0, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=0.0)
        cam_focus_fg = mcc.CameraStateEval(0.0, 0.0, 1.04, 0.0, 0.0, 0.0, 0.0, focus_z=0.18, pitch_deg=0.0)

        frame_hero_sharp = mcc.compose_multiplane_frame(
            planes, cam_focus_hero, (self.W, self.H), dof_strength=10.0, floor_locked=False, allow_hero_dof=True
        )
        frame_fg_sharp = mcc.compose_multiplane_frame(
            planes, cam_focus_fg, (self.W, self.H), dof_strength=10.0, floor_locked=False, allow_hero_dof=True
        )

        # Measure Laplacian sharpness variance in FG actor ROI (left edge) and Hero ROI (right-center)
        fg_roi_hero_focus = frame_hero_sharp[220:640, 20:320]
        fg_roi_fg_focus = frame_fg_sharp[220:640, 20:320]
        hero_roi_hero_focus = frame_hero_sharp[180:600, 620:980]
        hero_roi_fg_focus = frame_fg_sharp[180:600, 620:980]

        var_fg_when_hero_focused = _laplacian_sharpness_var(fg_roi_hero_focus)
        var_fg_when_fg_focused = _laplacian_sharpness_var(fg_roi_fg_focus)
        var_hero_when_hero_focused = _laplacian_sharpness_var(hero_roi_hero_focus)
        var_hero_when_fg_focused = _laplacian_sharpness_var(hero_roi_fg_focus)

        self.assertGreater(
            var_hero_when_hero_focused,
            var_hero_when_fg_focused * 1.25,
            f"Hero should be sharper at focus_z=0.50 ({var_hero_when_hero_focused:.1f}) than focus_z=0.18 ({var_hero_when_fg_focused:.1f})",
        )
        self.assertGreater(
            var_fg_when_fg_focused,
            var_fg_when_hero_focused * 1.25,
            f"fg_actor should be sharper at focus_z=0.18 ({var_fg_when_fg_focused:.1f}) than focus_z=0.50 ({var_fg_when_hero_focused:.1f})",
        )

        # Verify LOW_HERO keystone pitch (pitch_deg=10.0) & DUTCH_TENSION roll
        low_preset = mcc.resolve_camera_grammar_preset("LOW_HERO", 2.0)
        self.assertGreater(low_preset["pitch_start_deg"], 5.0)
        cam_neutral = mcc.CameraStateEval(0.0, 0.0, 1.06, 0.0, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=0.0)
        cam_low_hero = mcc.CameraStateEval(0.0, 0.0, 1.06, 0.0, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=10.0)
        f_neutral = mcc.compose_multiplane_frame(
            {"far_bg": self.bg_os, "hero": hero_layer}, cam_neutral, (self.W, self.H)
        )
        f_low = mcc.compose_multiplane_frame(
            {"far_bg": self.bg_os, "hero": hero_layer}, cam_low_hero, (self.W, self.H)
        )
        keystone_mae = float(np.abs(f_low.astype(np.float32) - f_neutral.astype(np.float32)).mean())
        self.assertGreater(keystone_mae, 4.0, f"LOW_HERO pitch_deg=10.0 produced negligible warp (MAE={keystone_mae:.2f})")

        dutch_shot = es.ShotBeat(
            shot_id="g6_dutch", duration_s=2.0, actor="rama", clip="living_breathing_idle", camera_preset="DUTCH_TENSION"
        )
        dutch_move = es._resolve_camera_move_for_shot(dutch_shot, fps=24)
        self.assertLessEqual(abs(dutch_move.roll_start_deg), 15.0)
        self.assertGreaterEqual(abs(dutch_move.roll_start_deg), 5.0, "DUTCH_TENSION should apply dramatic camera roll")

    def test_04_ribbon_trails_animated_speedlines_and_visual_qa_strip(self) -> None:
        """Verify 3-cel ribbon trails, frame-animated split speedlines, and render 4-panel visual QA strip."""
        tip_hist = [(520.0, 200.0), (680.0, 260.0), (770.0, 405.0), (655.0, 520.0)]
        grip_hist = [(550.0, 315.0), (595.0, 335.0), (618.0, 382.0), (585.0, 410.0)]
        ribbon_img = scv.render_ribbon_weapon_trail_pil(self.W, self.H, tip_hist, grip_hist)
        ribbon_arr = np.asarray(ribbon_img, dtype=np.uint8)
        self.assertEqual(ribbon_arr.shape, (self.H, self.W, 4))
        visible = ribbon_arr[:, :, 3] > 20
        self.assertGreater(int(visible.sum()), 1500, "Ribbon weapon trail should produce substantial visible area")
        self.assertGreaterEqual(int(ribbon_arr[:, :, :3][visible].min()), 10)
        self.assertLessEqual(int(ribbon_arr[:, :, :3][visible].max()), 244)

        # Frame-animated speedlines: frame_idx=0 != frame_idx=1, and mid_bg != fg
        sl_f0 = np.asarray(
            scv.render_anime_speedlines_pil((self.W, self.H), (0.55, 0.45), 0.85, frame_idx=0, depth_layer="fg"),
            dtype=np.uint8,
        )
        sl_f1 = np.asarray(
            scv.render_anime_speedlines_pil((self.W, self.H), (0.55, 0.45), 0.85, frame_idx=1, depth_layer="fg"),
            dtype=np.uint8,
        )
        sl_mid = np.asarray(
            scv.render_anime_speedlines_pil((self.W, self.H), (0.55, 0.45), 0.85, frame_idx=0, depth_layer="mid_bg"),
            dtype=np.uint8,
        )
        self.assertFalse(np.array_equal(sl_f0, sl_f1), "Speedlines must animate between frame_idx=0 and frame_idx=1")
        self.assertFalse(np.array_equal(sl_f0, sl_mid), "Split-depth mid_bg and fg speedlines must differ")

        # --- Build 4-panel visual QA strip ---
        hero_center = np.zeros((self.os_h, self.os_w, 4), dtype=np.uint8)
        es._alpha_composite_rgba_onto_rgba(hero_center, self.rama_cel, (370 + self.pad_x, 120 + self.pad_y))

        # Panel 1: Kurokoma Impact Frame (Phase 0 Dark Ink + Radial Cut-Ins)
        cam_p1 = mcc.CameraStateEval(0.0, 0.0, 1.05, 0.0, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=0.0)
        p1_base = mcc.compose_multiplane_frame({"far_bg": self.bg_os, "hero": hero_center}, cam_p1, (self.W, self.H))
        hero_spec = mcc.get_plane_spec("hero", floor_locked=False)
        warped_h1 = mcc._transform_plane(hero_center, self.W, self.H, hero_spec, cam_p1, is_opaque=False)
        panel1 = scv.render_kurokoma_impact_frame(p1_base, warped_h1[:, :, 3], frame_phase=0, impact_xy=(0.54, 0.42))

        # Panel 2: 3-Cel Ribbon Weapon Trail + Animated Split Speedlines
        mid_sl = np.asarray(
            scv.render_anime_speedlines_pil((self.W, self.H), (0.52, 0.44), 0.85, frame_idx=2, depth_layer="mid_bg"),
            dtype=np.uint8,
        )
        fg_sl = np.asarray(
            scv.render_anime_speedlines_pil((self.W, self.H), (0.52, 0.44), 0.80, frame_idx=2, depth_layer="fg"),
            dtype=np.uint8,
        )
        panel2 = mcc.compose_multiplane_frame(
            {"far_bg": self.bg_os, "mid_bg": mid_sl, "hero": hero_center, "fg": fg_sl},
            cam_p1,
            (self.W, self.H),
        )
        scv.composite_rgba_onto_rgb(panel2, ribbon_img)

        # Panel 3: OTS_L Camera Grammar (Blurred Foreground Ravana Silhouette + Sharp Rama)
        hero_right = np.zeros((self.os_h, self.os_w, 4), dtype=np.uint8)
        es._alpha_composite_rgba_onto_rgba(hero_right, self.rama_cel, (560 + self.pad_x, 120 + self.pad_y))
        fg_ravana = es._build_ots_fg_actor_layer(
            self.ravana_cel, self.os_w, self.os_h, self.W, self.H, self.pad_x, self.pad_y, "OTS_L"
        )
        cam_ots = mcc.CameraStateEval(0.0, 0.0, 1.06, 0.0, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=0.0)
        panel3 = mcc.compose_multiplane_frame(
            {"far_bg": self.bg_os, "hero": hero_right, "fg_actor": fg_ravana},
            cam_ots,
            (self.W, self.H),
            dof_strength=9.5,
            allow_hero_dof=True,
        )

        # Panel 4: LOW_HERO Worm's-Eye Keystone + Dutch Tension Framing
        cam_p4 = mcc.CameraStateEval(0.0, -8.0, 1.12, -8.5, 0.0, 0.0, 0.0, focus_z=0.50, pitch_deg=10.0)
        panel4 = mcc.compose_multiplane_frame(
            {"far_bg": self.bg_os, "hero": hero_center},
            cam_p4,
            (self.W, self.H),
        )

        panels = [
            ("1. Kurokoma Impact Frame (Phase 0 Dark Ink + Radial Cut-Ins)", panel1),
            ("2. 3-Cel Ribbon Weapon Trail + Animated Split Speedlines", panel2),
            ("3. OTS_L Camera Grammar (Blurred Foreground Ravana Silhouette + Sharp Rama)", panel3),
            ("4. LOW_HERO Worm's-Eye Keystone + Dutch Tension Framing", panel4),
        ]

        tw, th = 640, 360
        pad = 16
        hdr_h = 54
        lbl_h = 30
        sheet_w = pad * 3 + tw * 2
        sheet_h = hdr_h + pad * 2 + (th + lbl_h) * 2
        sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 20, 18))
        dr = ImageDraw.Draw(sheet)
        try:
            ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
            fl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        except Exception:
            ft = fl = ImageFont.load_default()

        dr.text(
            (pad, 14),
            "KIT v129.0.0 G6 VISUAL QA — SAKUGA IMPACT, RIBBON TRAILS & CAMERA GRAMMAR",
            fill=(242, 210, 138),
            font=ft,
        )
        for idx, (title, arr) in enumerate(panels):
            r, c = divmod(idx, 2)
            x = pad + c * (tw + pad)
            y = hdr_h + r * (th + lbl_h + pad)
            tile = Image.fromarray(arr).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(tile, (x, y))
            dr.text((x + 4, y + th + 6), title, fill=(236, 224, 198), font=fl)

        sheet.save(QA_STRIP_PATH, "PNG", optimize=True)
        self.assertTrue(QA_STRIP_PATH.exists(), f"Visual QA strip not created at {QA_STRIP_PATH}")
        self.assertGreater(QA_STRIP_PATH.stat().st_size, 40_000, "Visual QA strip file is unexpectedly small")


if __name__ == "__main__":
    unittest.main(verbosity=2)
