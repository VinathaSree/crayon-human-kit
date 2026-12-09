#!/usr/bin/env python3
"""
Kit v144.0.0 Builder 6 — Unified `episode_studio.py` Integration Tests.
Covers:
  1. Wave 1: cadence_step cel indexing ("1s", "2s", "3s" + hitstop freeze).
  2. Wave 1: stride-synced actor_end_xy on cyclic locomotion clips (< 4.0 px/cel foot slip).
  3. FX Origin & Trajectory Wiring (vfx_origins, crown/head/third_eye, weapon_angle_deg,
     tip_vel_xy, symmetric Actor 2 active_weapon, clash_sparks midpoint).
  4. Track 7: PIL subtitle Indic Noto font routing, unbroken word-break (edgeLR == (0, 0)),
     whitespace scrim guard, 9:16 Shorts right margin (x1 <= 0.84*w),
     dialogue_bus_info subtitle_cues fallback, and non-finite audio_gain_db guard.
"""
from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import ImageFont

import episode_studio as es
import parallel_vector_renderer as pvr
import sakuga_combat_vfx as scv
import skeletal_pose_engine as spe


def _measure_grounded_foot_slip(
    socks: list,
    root_dx: list[float],
    ground_tol_px: float = 2.5,
) -> float:
    """Measure mean absolute world-space X slip (px/cel) of grounded stance foot."""
    slips: list[float] = []
    feet_L = [es._extract_socket_xy(sk, "foot_L") for sk in socks]
    feet_R = [es._extract_socket_xy(sk, "foot_R") for sk in socks]
    ref_ys = [es._extract_ground_ref_y(sk) for sk in socks]
    all_ys = [p[1] for p in feet_L + feet_R if p is not None]
    fb_y = max(all_ys) if all_ys else 0.0
    gL = [
        (feet_L[i] is not None) and (((ref_ys[i] if ref_ys[i] is not None else fb_y) - feet_L[i][1]) <= ground_tol_px)
        for i in range(len(socks))
    ]
    gR = [
        (feet_R[i] is not None) and (((ref_ys[i] if ref_ys[i] is not None else fb_y) - feet_R[i][1]) <= ground_tol_px)
        for i in range(len(socks))
    ]
    for i in range(1, len(socks)):
        if gL[i - 1] and gL[i] and feet_L[i - 1] is not None and feet_L[i] is not None:
            wx0 = root_dx[i - 1] + feet_L[i - 1][0]
            wx1 = root_dx[i] + feet_L[i][0]
            slips.append(abs(wx1 - wx0))
        if gR[i - 1] and gR[i] and feet_R[i - 1] is not None and feet_R[i] is not None:
            wx0 = root_dx[i - 1] + feet_R[i - 1][0]
            wx1 = root_dx[i] + feet_R[i][0]
            slips.append(abs(wx1 - wx0))
    return float(sum(slips) / max(1, len(slips)))


class TestV144StudioIntegration(unittest.TestCase):
    # ------------------------------------------------------------------
    # 1. Wave 1 — cadence_step Cel Indexing
    # ------------------------------------------------------------------
    def test_cadence_step_cel_schedule_1s_2s_3s_and_hitstop(self) -> None:
        # On-1s: 24 frames, 24 cels -> must visit every cel 0..23
        sched_1s = es._compute_shot_cel_schedule(24, 24, 1.0, None, fps=24, cadence_step=1)
        cels_1s = [row[0] for row in sched_1s]
        self.assertEqual(cels_1s, list(range(24)))

        # Default (on-2s backward compatibility): 24 frames, 12 cels -> 0,0,1,1,...,11,11
        sched_2s = es._compute_shot_cel_schedule(24, 12, 1.0, None, fps=24)
        cels_2s = [row[0] for row in sched_2s]
        self.assertEqual(cels_2s, [lf // 2 for lf in range(24)])

        # On-3s: 24 frames, 8 cels -> 0,0,0,1,1,1,...,7,7,7 (no final-42% freeze!)
        sched_3s = es._compute_shot_cel_schedule(24, 8, 1.0, None, fps=24, cadence_step=3)
        cels_3s = [row[0] for row in sched_3s]
        self.assertEqual(cels_3s, [lf // 3 for lf in range(24)])
        self.assertEqual(cels_3s.count(7), 3)

        # Hitstop freeze still holds cel_idx constant under cadence_step=1
        tl = scv.CombatBeatTimeline(
            anticipation_s=(0.0, 0.25),
            strike_s=(0.25, 0.45),
            impact_t_s=0.45,
            hit_stop_frames=3,
            follow_through_s=0.35,
            impact_xy=(0.5, 0.5),
        )
        sched_hit = es._compute_shot_cel_schedule(24, 24, 1.0, tl, fps=24, cadence_step=1)
        frozen_cels = [row[0] for row in sched_hit if row[3] is not None and row[3].is_frozen]
        self.assertGreaterEqual(len(frozen_cels), 2)
        self.assertEqual(len(set(frozen_cels)), 1)

    # ------------------------------------------------------------------
    # 2. Wave 1 — Stride-Synced actor_end_xy
    # ------------------------------------------------------------------
    def test_stride_synced_actor_end_xy_foot_slip_under_4px(self) -> None:
        eff_size = 580
        n_cels = 24

        # Clamping sanity checks
        self.assertEqual(es._compute_stride_synced_cycles("calm_walk_cycle", 5.0, eff_size), 0.5)
        self.assertEqual(es._compute_stride_synced_cycles("calm_walk_cycle", 99999.0, eff_size), 8.0)

        for clip, travel_dx in (
            ("calm_walk_cycle", 120.0),
            ("heroic_march_stride", 150.0),
            ("frantic_run_cycle", 320.0),
        ):
            n_cycles = es._compute_stride_synced_cycles(clip, travel_dx, eff_size)
            self.assertGreaterEqual(n_cycles, 0.5)
            self.assertLessEqual(n_cycles, 8.0)
            specs = []
            for ci in range(n_cels):
                u_shot = ci / float(n_cels - 1)
                u_clip = (u_shot * n_cycles) % 1.0
                pose = spe.evaluate_pose_track(clip, u_clip)
                specs.append({
                    "actor": "rama",
                    "view": "side",
                    "facing": 1,
                    "emotion": "determined",
                    "clip": clip,
                    "clip_u": u_clip,
                    "hold": "none",
                    "pose_state": pose,
                    "width": eff_size,
                    "height": eff_size,
                    "uid": f"stride_{clip}_{ci}",
                })
            _, socks = pvr.render_character_sequence_with_sockets(specs, workers=1, use_cache=False)
            raw_dx = es._solve_stance_foot_lock_dx(socks)
            norm_dx = es._normalize_root_dx_to_travel(raw_dx, travel_dx)
            self.assertAlmostEqual(norm_dx[0], 0.0, places=5)
            self.assertAlmostEqual(norm_dx[-1], travel_dx, places=5)
            mean_slip = _measure_grounded_foot_slip(socks, norm_dx)
            self.assertLess(
                mean_slip,
                4.0,
                f"{clip}: stride-synced foot slip {mean_slip:.3f} px/cel >= 4.0 px/cel",
            )

    # ------------------------------------------------------------------
    # 3. FX Origin & Trajectory Wiring
    # ------------------------------------------------------------------
    def test_vfx_origin_override_spatial_ctx_and_clash_sparks(self) -> None:
        sh = es.ShotBeat(
            shot_id="s_vfx_wiring",
            duration_s=0.35,
            actor="rama",
            clip="sword_diagonal_slash",
            hold="sword",
            actor2="ravana",
            clip2="sword_diagonal_slash",
            hold2="sword",
            actor_xy=(90, 120),
            actor2_xy=(210, 120),
            actor_size=260,
            vfx_fx=["shiva_third_eye_fire", "clash_sparks"],
            vfx_origins={"shiva_third_eye_fire": "actor1_third_eye"},
        )
        self.assertEqual(sh.vfx_origins, {"shiva_third_eye_fire": "actor1_third_eye"})

        captured_vfx_calls: list[dict] = []
        captured_clash_pts: list[tuple[float, float]] = []

        orig_composite = es._vfx_bridge.composite_vfx_overlay_rgb
        orig_clash = scv.render_clash_sparks_pil

        def spy_composite(canvas_rgb, token, phase=0.5, **kwargs):
            captured_vfx_calls.append({"token": token, **kwargs})
            return orig_composite(canvas_rgb, token, phase=phase, **kwargs)

        def spy_clash(size_wh, center_xy, phase, **kwargs):
            captured_clash_pts.append((float(center_xy[0]), float(center_xy[1])))
            return orig_clash(size_wh, center_xy, phase, **kwargs)

        with tempfile.TemporaryDirectory() as td:
            out_mp4 = Path(td) / "vfx_wiring.mp4"
            studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=1)
            with (
                mock.patch.object(es._vfx_bridge, "composite_vfx_overlay_rgb", side_effect=spy_composite),
                mock.patch.object(scv, "render_clash_sparks_pil", side_effect=spy_clash),
            ):
                studio.render_episode(
                    [sh],
                    out_mp4=out_mp4,
                    out_strip=Path(td) / "vfx_wiring_strip.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    use_frame_cache=False,
                    auto_sfx=False,
                )

        beam_calls = [c for c in captured_vfx_calls if c["token"] == "shiva_third_eye_fire"]
        self.assertGreaterEqual(len(beam_calls), 2)
        for call in beam_calls:
            self.assertEqual(call.get("origin_override"), "actor1_third_eye")
            ctx = call.get("spatial_ctx")
            self.assertIsNotNone(ctx)
            # Actor 1 anatomy + weapon angle
            self.assertIsNotNone(ctx.actor1_crown_xy)
            self.assertIsNotNone(ctx.actor1_head_xy)
            self.assertIsNotNone(ctx.actor1_third_eye_xy)
            self.assertIsNotNone(ctx.actor1_weapon_angle_deg)
            self.assertTrue(math.isfinite(ctx.actor1_weapon_angle_deg))
            # Actor 2 anatomy + weapon angle
            self.assertIsNotNone(ctx.actor2_crown_xy)
            self.assertIsNotNone(ctx.actor2_head_xy)
            self.assertIsNotNone(ctx.actor2_third_eye_xy)
            self.assertIsNotNone(ctx.actor2_palm_xy)
            self.assertIsNotNone(ctx.actor2_tip_xy)
            self.assertIsNotNone(ctx.actor2_weapon_angle_deg)
            self.assertTrue(math.isfinite(ctx.actor2_weapon_angle_deg))

        # By the final frame (cel >= 1), both actors have populated normalized tip_vel_xy
        last_ctx = beam_calls[-1]["spatial_ctx"]
        self.assertIsNotNone(last_ctx.actor1_tip_vel_xy)
        self.assertIsNotNone(last_ctx.actor2_tip_vel_xy)

        # clash_sparks was invoked with valid midpoint coordinates
        self.assertGreaterEqual(len(captured_clash_pts), 2)
        for cx, cy in captured_clash_pts:
            self.assertTrue(math.isfinite(cx) and math.isfinite(cy))

    # ------------------------------------------------------------------
    # 4. Track 7 — PIL Subtitles (Indic Noto, Word-Break, Whitespace, Shorts Margin, Bus Fallback) & Gain Guard
    # ------------------------------------------------------------------
    def test_pil_subtitle_whitespace_guard_and_indic_font_routing(self) -> None:
        # Whitespace guard: blank/whitespace strings must not draw a scrim
        for blank in ("", "   ", "\n\n\t "):
            canvas = np.full((360, 640, 3), 120, dtype=np.uint8)
            orig = canvas.copy()
            es._draw_subtitle_scrim(canvas, blank, None)
            self.assertTrue(np.array_equal(canvas, orig), f"Scrim drawn for blank text {blank!r}")

        # Script-to-Noto font path routing across all 7 major Indic scripts + Latin
        script_samples = {
            "NotoSansDevanagari-Bold.ttf": "धर्मो रक्षति रक्षितः",
            "NotoSansKannada-Bold.ttf": "ಧರ್ಮೋ ರಕ್ಷತಿ ರಕ್ಷಿತಃ",
            "NotoSansTamil-Bold.ttf": "தர்மம் காக்கும்",
            "NotoSansTelugu-Bold.ttf": "ధర్మో రక్షతి రక్షితః",
            "NotoSansBengali-Bold.ttf": "ধর্ম রক্ষা করে",
            "NotoSansMalayalam-Bold.ttf": "ധർമ്മം രക്ഷിക്കുന്നു",
            "NotoSansGujarati-Bold.ttf": "ધર્મ રક્ષા કરે છે",
            "DejaVuSans-Bold.ttf": "Dharma protects those who protect it",
        }
        for expected_name, sample_text in script_samples.items():
            resolved = es._resolve_subtitle_font_path(sample_text)
            self.assertTrue(
                resolved.endswith(expected_name),
                f"Expected {expected_name} for {sample_text!r}, got {resolved}",
            )

        # Even if a Latin DejaVuSans font is passed in, Indic text must upgrade to Noto and render cleanly
        latin_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
        canvas_hi = np.full((360, 640, 3), 80, dtype=np.uint8)
        es._draw_subtitle_scrim(canvas_hi, "धर्मो रक्षति रक्षितः", latin_font)
        # Bright ivory subtitle text pixels (244, 232, 206) must be present
        text_px = int(((canvas_hi[:, :, 0] > 210) & (canvas_hi[:, :, 1] > 195)).sum())
        self.assertGreater(text_px, 150)

    def test_pil_subtitle_hard_word_break_and_shorts_right_margin(self) -> None:
        # 1. Single unbroken ultra-long word on landscape: edgeLR must be (0, 0)
        w_land, h_land = 640, 360
        canvas_land = np.full((h_land, w_land, 3), 80, dtype=np.uint8)
        long_word = "SUPERLONGUNBROKENMYTHOLOGYWORDWITHOUTANYSPACESATALLTESTINGHARDBREAK1234567890"
        es._draw_subtitle_scrim(canvas_land, long_word, None)
        text_mask_land = (canvas_land[:, :, 0] > 200) & (canvas_land[:, :, 1] > 185)
        self.assertGreater(int(text_mask_land.sum()), 100)
        edge_l = int(text_mask_land[:, 0].sum())
        edge_r = int(text_mask_land[:, -1].sum())
        self.assertEqual((edge_l, edge_r), (0, 0), f"Text touched canvas edge: edgeLR={(edge_l, edge_r)}")

        # 2. 9:16 portrait (540x960): rightmost text pixel x1 must stay <= 0.84 * w (Shorts right bar clear)
        w_port, h_port = 540, 960
        canvas_port = np.full((h_port, w_port, 3), 80, dtype=np.uint8)
        es._draw_subtitle_scrim(
            canvas_port,
            "Lord Shiva holds the cosmic Halahala poison within his throat to save creation",
            None,
        )
        text_mask_port = (canvas_port[:, :, 0] > 200) & (canvas_port[:, :, 1] > 185)
        ys_p, xs_p = np.where(text_mask_port)
        self.assertGreater(xs_p.size, 100)
        x1_max = int(xs_p.max())
        shorts_limit = int(math.floor(w_port * 0.84))
        self.assertLessEqual(
            x1_max,
            shorts_limit,
            f"Portrait subtitle x1={x1_max} intrudes into Shorts right bar (> {shorts_limit})",
        )
        self.assertEqual((int(text_mask_port[:, 0].sum()), int(text_mask_port[:, -1].sum())), (0, 0))

    def test_pil_subtitle_dialogue_bus_fallback_and_audio_gain_guard(self) -> None:
        # Non-finite audio_gain_db must raise ValueError
        for bad_gain in (float("nan"), float("inf"), float("-inf")):
            sh_bad = es.ShotBeat(
                shot_id="s_bad_gain",
                duration_s=0.25,
                actor="rama",
                clip="living_breathing_idle",
                audio_gain_db=bad_gain,
            )
            with tempfile.TemporaryDirectory() as td:
                studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=1)
                with self.assertRaises(ValueError):
                    studio.render_episode(
                        [sh_bad],
                        out_mp4=Path(td) / "bad.mp4",
                        out_strip=Path(td) / "bad_strip.png",
                        strict_qa=False,
                        subtitle_mode="pil",
                        use_frame_cache=False,
                            auto_sfx=False,
                    )

        # Empty sh.subtitle with dialogue_bus_info["subtitle_cues"] must draw bus cue in PIL mode
        sh_bus = es.ShotBeat(
            shot_id="s_bus_sub",
            duration_s=0.35,
            actor="rama",
            clip="living_breathing_idle",
            actor_size=260,
            subtitle="",
        )
        drawn_texts: list[str] = []
        orig_draw_sub = es._draw_subtitle_scrim

        def spy_draw_sub(canvas_rgb, text, font):
            drawn_texts.append(text)
            return orig_draw_sub(canvas_rgb, text, font)

        import dialogue_bus as dbus
        with tempfile.TemporaryDirectory() as td:
            studio = es.EpisodeStudio(width=320, height=180, fps=12, workers=1)
            fake_bus_info = {
                "subtitle_cues": [(0.0, 1.0, "Bus Cue Subtitle")],
                "line_timings": [],
                "wav_path": None,
            }
            with (
                mock.patch.object(dbus, "mix_dialogue_bus", return_value=fake_bus_info),
                mock.patch.object(es, "_draw_subtitle_scrim", side_effect=spy_draw_sub),
            ):
                studio.render_episode(
                    [sh_bus],
                    out_mp4=Path(td) / "bus_sub.mp4",
                    out_strip=Path(td) / "bus_sub_strip.png",
                    strict_qa=False,
                    subtitle_mode="pil",
                    dialogue_lines=[{"speaker": "rama", "text": "Bus Cue Subtitle"}],
                    use_frame_cache=False,
                    auto_sfx=False,
                )
        self.assertGreaterEqual(len(drawn_texts), 2)
        self.assertTrue(all(t == "Bus Cue Subtitle" for t in drawn_texts))


if __name__ == "__main__":
    unittest.main()
