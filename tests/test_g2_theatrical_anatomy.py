#!/usr/bin/env python3
"""
tests/test_g2_theatrical_anatomy.py — Kit v125.0.0 G2 Theatrical Anime Anatomy & Pipeline Wiring Suite
======================================================================================================
Automated unit + visual-exit-gate test suite verifying:
  1. 100% backward compatibility of `proportion_mode="storybook"` across `crayon_human.Figure`,
     `skeletal_pose_engine.pose_state_to_figure_kwargs`, `puppet_quick_api.quick_character`,
     `parallel_vector_renderer`, and `episode_studio.ShotBeat` / `EpisodeStudio`.
  2. `proportion_mode="theatrical_anime"` heroic 7.0-7.5 head-to-body ratio, male V-taper
     (`waist/shoulder <= 0.65`, `shoulder_w/head_w >= 2.15`), and female hourglass
     (`waist/hip <= 0.66`).
  3. Zero `<circle` ball-joint primitives in limbs/elbows/knees in `theatrical_anime` SVG,
     plus asymmetric depth offset on torso/shoulder geometry in `3/4` view.
  4. All 27 `lifelike_motion_pack.py` tracks at `u in (0.0, 0.5, 1.0)` in `theatrical_anime`
     mode: zero NaN/Inf in SVG paths and grounded stance feet locked within `|foot_y - 1850.0| <= 2.0`.
  5. `parallel_vector_renderer` cache key isolation between `"storybook"` and `"theatrical_anime"`
     + 4-panel A/B visual comparison strip saved to `/tmp/g2_v125_storybook_vs_theatrical_anime_ab.png`.
"""
from __future__ import annotations

import io
import math
import re
import sys
import unittest
from pathlib import Path
from typing import Dict, List, Tuple

import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import crayon_human as ch
import episode_studio as es
import lifelike_motion_pack as lmp
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import skeletal_pose_engine as spe

AB_STRIP_PATH = Path("/tmp/g2_v125_storybook_vs_theatrical_anime_ab.png")

_NUM_RE = re.compile(r"[+-]?(?:\d+\.\d+|\d+|\.\d+)(?:[eE][+-]?\d+)?")
_BAD_FLOAT_RE = re.compile(r"\b(?:nan|inf)\b", re.IGNORECASE)
_SVG_ATTR_VAL_RE = re.compile(r'(?:d|points|transform)="([^"]*)"')


def _path_xy_bounds(path_d: str) -> Tuple[float, float, float, float]:
    """Extract (min_x, max_x, min_y, max_y) from an absolute SVG path `d` string."""
    nums = [float(m.group(0)) for m in _NUM_RE.finditer(path_d or "")]
    if len(nums) < 2:
        raise ValueError(f"Unable to parse coordinates from path: {path_d!r}")
    xs = nums[0::2]
    ys = nums[1::2]
    return min(xs), max(xs), min(ys), max(ys)


def _measure_figure_anatomy(fig: ch.Figure) -> Dict[str, float]:
    """Measure effective head_h, head_w, total_h, shoulder_w, waist_w, hip_w in Figure units."""
    # Prefer explicit anatomy metrics if exposed by crayon_human.Figure
    if hasattr(fig, "get_anatomy_metrics") and callable(fig.get_anatomy_metrics):
        metrics = fig.get_anatomy_metrics()
        if isinstance(metrics, dict) and all(
            k in metrics for k in ("head_h", "head_w", "total_h", "shoulder_w", "waist_w", "hip_w")
        ):
            return {k: float(metrics[k]) for k in ("head_h", "head_w", "total_h", "shoulder_w", "waist_w", "hip_w")}

    hx0, hx1, hy0, hy1 = _path_xy_bounds(fig.head_d)
    raw_head_w = hx1 - hx0
    raw_head_h = hy1 - hy0
    hs = float(getattr(fig, "hs", 1.0) or 1.0)

    # Effective scaled head dimensions
    head_w = float(getattr(fig, "head_w", raw_head_w * hs))
    head_h = float(getattr(fig, "head_h", raw_head_h * hs))

    # Effective head top Y (account for scale around chin/neck pivot if hs != 1.0 and head_top_y not explicit)
    if hasattr(fig, "head_top_y"):
        head_top_y = float(getattr(fig, "head_top_y"))
    elif hasattr(fig, "total_h"):
        head_top_y = 1850.0 - float(getattr(fig, "total_h"))
    else:
        # Check if Figure.svg() applies a head translate/scale transform
        svg_str = fig.svg()
        # Fallback geometric estimate from head_d + hs
        head_pivot_y = float(getattr(fig, "_head_pivot_y", hy1))
        head_dy = float(getattr(fig, "_head_y_shift", 0.0))
        # Inspect translate(0, dy) in svg if _head_y_shift is not an attribute
        if head_dy == 0.0 and hs != 1.0:
            m_tr = re.search(
                r'translate\(\s*540(?:\.0+)?\s*,\s*([0-9]+(?:\.[0-9]+)?)\s*\)\s*scale\(\s*'
                + re.escape(f"{hs:.3f}")[:4],
                svg_str,
            )
            if m_tr:
                head_pivot_y = float(m_tr.group(1))
        head_top_y = head_pivot_y - (head_pivot_y - hy0) * hs + head_dy

    ground_y = 1850.0
    total_h = float(getattr(fig, "total_h", ground_y - head_top_y))
    shoulder_w = 2.0 * float(fig.sw)
    waist_w = 2.0 * float(fig.ww)
    hip_w = 2.0 * float(fig.bw)

    return {
        "head_h": head_h,
        "head_w": head_w,
        "total_h": total_h,
        "shoulder_w": shoulder_w,
        "waist_w": waist_w,
        "hip_w": hip_w,
    }


class TestG2TheatricalAnatomy(unittest.TestCase):
    """Kit v125.0.0 G2 Theatrical Anime Anatomy & Pipeline Wiring Exit-Gate Suite."""

    def test_01_storybook_default_backward_compat(self) -> None:
        """Verify proportion_mode='storybook' is 100% backward compatible across all layers."""
        # 1. crayon_human.Figure default vs explicit storybook
        fig_def = ch.Figure("t01_def", gender="male", view="front")
        fig_sb = ch.Figure("t01_sb", gender="male", view="front", proportion_mode="storybook")
        self.assertAlmostEqual(fig_def.sw, fig_sb.sw, places=4)
        self.assertAlmostEqual(fig_def.ww, fig_sb.ww, places=4)
        self.assertAlmostEqual(fig_def.bw, fig_sb.bw, places=4)
        self.assertAlmostEqual(fig_def.hs, fig_sb.hs, places=4)
        self.assertEqual(fig_def.head_d, fig_sb.head_d)
        self.assertIn("<path", fig_sb.svg())

        # 2. skeletal_pose_engine.pose_state_to_figure_kwargs default vs explicit storybook
        state = spe.evaluate_pose_track("bow_draw_aim_release", 0.5)
        kw_def = spe.pose_state_to_figure_kwargs(state)
        kw_sb = spe.pose_state_to_figure_kwargs(state, proportion_mode="storybook")
        self.assertEqual(kw_def, kw_sb)
        self.assertNotIn("proportion_mode", kw_def)

        # Verify theatrical_anime applies exact scaling factors
        kw_ta = spe.pose_state_to_figure_kwargs(state, proportion_mode="theatrical_anime")
        self.assertEqual(kw_ta.get("proportion_mode"), "theatrical_anime")
        self.assertAlmostEqual(kw_ta["head_nod_dy"], kw_def["head_nod_dy"] * 0.72, places=4)
        self.assertAlmostEqual(
            kw_ta["leg_L_foot"][0] - 540.0,
            (kw_def["leg_L_foot"][0] - 540.0) * 1.12,
            places=4,
        )
        self.assertAlmostEqual(kw_ta["leg_L_foot"][1], kw_def["leg_L_foot"][1], places=4)
        self.assertAlmostEqual(kw_ta["leg_R_foot"][1], kw_def["leg_R_foot"][1], places=4)

        # 3. puppet_quick_api.quick_character default vs explicit storybook
        svg_def = pqa.quick_character("rama", view="3/4", emotion="serene", width=540, height=540, uid="t01_r")
        svg_sb = pqa.quick_character(
            "rama", view="3/4", emotion="serene", width=540, height=540, uid="t01_r", proportion_mode="storybook"
        )
        self.assertEqual(re.sub(r"(_rc_|_mg_|hw98_|_hw_|_mc_|_ktq|_kf|_ks|cel_[a-z]+)\d+", r"\1N", svg_def), re.sub(r"(_rc_|_mg_|hw98_|_hw_|_mc_|_ktq|_kf|_ks|cel_[a-z]+)\d+", r"\1N", svg_sb))

        # 4. episode_studio.ShotBeat & EpisodeStudio defaults
        beat = es.ShotBeat(shot_id="s01", duration_s=1.0, actor="rama", clip="living_breathing_idle")
        self.assertEqual(beat.proportion_mode, "storybook")
        studio_def = es.EpisodeStudio()
        self.assertEqual(studio_def.proportion_mode, "storybook")
        studio_ta = es.EpisodeStudio(proportion_mode="theatrical_anime")
        self.assertEqual(studio_ta.proportion_mode, "theatrical_anime")

    def test_02_theatrical_anime_head_to_body_and_v_taper(self) -> None:
        """Verify 7.0-7.5 head-to-body ratio, male V-taper, female hourglass, and shoulder/head ratio."""
        fig_m = ch.Figure("t02_m", gender="male", view="front", proportion_mode="theatrical_anime")
        fig_f = ch.Figure("t02_f", gender="female", view="front", proportion_mode="theatrical_anime")

        m = _measure_figure_anatomy(fig_m)
        f = _measure_figure_anatomy(fig_f)

        m_ratio = m["total_h"] / m["head_h"]
        f_ratio = f["total_h"] / f["head_h"]
        m_v_taper = m["waist_w"] / m["shoulder_w"]
        f_hourglass = f["waist_w"] / f["hip_w"]
        m_sh_head = m["shoulder_w"] / m["head_w"]

        self.assertGreaterEqual(m_ratio, 7.0, f"Male head-to-body ratio {m_ratio:.3f} < 7.0 ({m})")
        self.assertLessEqual(m_ratio, 7.5, f"Male head-to-body ratio {m_ratio:.3f} > 7.5 ({m})")
        self.assertGreaterEqual(f_ratio, 7.0, f"Female head-to-body ratio {f_ratio:.3f} < 7.0 ({f})")
        self.assertLessEqual(f_ratio, 7.5, f"Female head-to-body ratio {f_ratio:.3f} > 7.5 ({f})")

        self.assertLessEqual(m_v_taper, 0.65, f"Male waist/shoulder {m_v_taper:.3f} > 0.65 ({m})")
        self.assertLessEqual(f_hourglass, 0.66, f"Female waist/hip {f_hourglass:.3f} > 0.66 ({f})")
        self.assertGreaterEqual(m_sh_head, 2.15, f"Male shoulder_w/head_w {m_sh_head:.3f} < 2.15 ({m})")

    def test_03_zero_ball_joints_and_34_depth_offset(self) -> None:
        """Verify zero <circle ball-joint primitives in limbs/elbows/knees and 3/4 asymmetric torso depth."""
        state = spe.evaluate_pose_track("bow_draw_aim_release", 0.5)
        kw_ta = spe.pose_state_to_figure_kwargs(state, proportion_mode="theatrical_anime")

        fig_front = ch.Figure("t03_front", gender="male", view="front", **kw_ta)
        fig_34 = ch.Figure("t03_34", gender="male", view="3/4", **kw_ta)

        for label, fig in (("front", fig_front), ("3/4", fig_34)):
            for limb_layer in ("legs", "arms", "arms_back"):
                layer_svg = "".join(fig.layers.get(limb_layer, []))
                self.assertNotIn(
                    "<circle",
                    layer_svg.lower(),
                    f"Found ball-joint <circle in {label} view layer '{limb_layer}'!",
                )

        # Verify 3/4 view shifts torso/shoulder geometry asymmetrically in depth relative to center x=540
        f_x0, f_x1, _, _ = _path_xy_bounds(fig_front.torso_d)
        tq_x0, tq_x1, _, _ = _path_xy_bounds(fig_34.torso_d)
        front_asym = abs((540.0 - f_x0) - (f_x1 - 540.0))
        tq_asym = abs((540.0 - tq_x0) - (tq_x1 - 540.0))
        self.assertNotEqual(fig_front.torso_d, fig_34.torso_d, "3/4 torso path must differ from front torso path")
        self.assertGreater(
            tq_asym,
            max(front_asym + 2.0, 4.0),
            f"3/4 torso/shoulder geometry should shift asymmetrically in depth "
            f"(front_asym={front_asym:.2f}, tq_asym={tq_asym:.2f})",
        )

    def test_04_all_27_motion_tracks_ik_ground_lock(self) -> None:
        """Loop over all 27 lifelike_motion_pack tracks at u in (0.0, 0.5, 1.0) in theatrical_anime mode."""
        tracks = sorted(lmp.LIFELIKE_TRACKS.keys())
        self.assertEqual(len(tracks), 27, f"Expected 27 lifelike_motion_pack tracks, got {len(tracks)}")

        for track_id in tracks:
            for u in (0.0, 0.5, 1.0):
                state = spe.evaluate_pose_track(track_id, u)
                kw = spe.pose_state_to_figure_kwargs(state, proportion_mode="theatrical_anime")
                fig = ch.Figure(f"t04_{track_id[:8]}_{int(u * 10)}", gender="male", view="3/4", **kw)
                svg = fig.svg()

                # 1. Zero NaN / Inf in SVG paths, points, and transforms
                for m in _SVG_ATTR_VAL_RE.finditer(svg):
                    val = m.group(1)
                    self.assertIsNone(
                        _BAD_FLOAT_RE.search(val),
                        f"NaN/Inf detected in SVG attribute for {track_id} @ u={u}: {val[:120]}",
                    )

                # 2. Grounded stance feet locked within |foot_y - 1850.0| <= 2.0
                raw_L_y = float(state.get("leg_L_foot", (0.0, 0.0))[1])
                raw_R_y = float(state.get("leg_R_foot", (0.0, 0.0))[1])
                is_airborne = (raw_L_y < -12.0) and (raw_R_y < -12.0)
                if not is_airborne:
                    if raw_L_y >= -4.0 and fig.leg_L_foot is not None:
                        self.assertLessEqual(
                            abs(float(fig.leg_L_foot[1]) - 1850.0),
                            2.0,
                            f"Left stance foot detached on {track_id} @ u={u}: y={fig.leg_L_foot[1]}",
                        )
                    if raw_R_y >= -4.0 and fig.leg_R_foot is not None:
                        self.assertLessEqual(
                            abs(float(fig.leg_R_foot[1]) - 1850.0),
                            2.0,
                            f"Right stance foot detached on {track_id} @ u={u}: y={fig.leg_R_foot[1]}",
                        )

    def test_05_cache_isolation_and_visual_ab_strip(self) -> None:
        """Verify PVR cache isolation and render 4-panel A/B visual comparison strip."""
        base_spec = {
            "actor": "rama",
            "view": "3/4",
            "emotion": "determined",
            "clip": "bow_draw_aim_release",
            "clip_u": 0.50,
            "hold": "kodanda_bow",
            "width": 540,
            "height": 540,
        }
        key_default = pvr.compute_frame_cache_key(dict(base_spec))
        key_storybook = pvr.compute_frame_cache_key({**base_spec, "proportion_mode": "storybook"})
        key_theatrical = pvr.compute_frame_cache_key({**base_spec, "proportion_mode": "theatrical_anime"})

        self.assertEqual(key_default, key_storybook, "Omitted proportion_mode must match explicit 'storybook' key")
        self.assertNotEqual(
            key_storybook,
            key_theatrical,
            "Cache keys for 'storybook' and 'theatrical_anime' must NEVER collide!",
        )

        # Render 4-panel side-by-side A/B visual comparison strip:
        # Top row: storybook | Bottom row: theatrical_anime
        panels: List[Tuple[str, Dict[str, object]]] = [
            ("Rama Front", {"canon": "rama", "view": "front", "emotion": "serene"}),
            ("Rama 3/4", {"canon": "rama", "view": "3/4", "emotion": "determined"}),
            (
                "Rama Bow Draw",
                {
                    "canon": "rama",
                    "view": "3/4",
                    "emotion": "determined",
                    "clip": "bow_draw_aim_release",
                    "clip_u": 0.50,
                    "hold": "kodanda_bow",
                },
            ),
            ("Ravana 3/4", {"canon": "ravana", "view": "3/4", "emotion": "angry"}),
        ]

        cell_w, cell_h = 420, 460
        header_h = 34
        row_h = cell_h + header_h
        strip = Image.new("RGB", (cell_w * len(panels), row_h * 2), (244, 234, 214))
        draw = ImageDraw.Draw(strip)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        except Exception:
            font = ImageFont.load_default()

        for row_idx, mode in enumerate(("storybook", "theatrical_anime")):
            for col_idx, (title, params) in enumerate(panels):
                svg = pqa.quick_character(
                    **params,  # type: ignore[arg-type]
                    width=cell_w,
                    height=cell_h,
                    uid=f"ab_{mode[:2]}_{col_idx}",
                    proportion_mode=mode,
                )
                self.assertIn("<svg", svg)
                png_bytes = cairosvg.svg2png(
                    bytestring=svg.encode("utf-8"),
                    output_width=cell_w,
                    output_height=cell_h,
                )
                tile = Image.open(io.BytesIO(png_bytes)).convert("RGB")
                x0 = col_idx * cell_w
                y0 = row_idx * row_h
                draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + header_h - 1], fill=(58, 37, 24))
                label = f"{mode.upper()} | {title}"
                draw.text((x0 + 12, y0 + 7), label, fill=(244, 232, 206), font=font)
                strip.paste(tile, (x0, y0 + header_h))
                draw.rectangle(
                    [x0, y0, x0 + cell_w - 1, y0 + row_h - 1],
                    outline=(74, 50, 34),
                    width=2,
                )

        AB_STRIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        strip.save(AB_STRIP_PATH)
        self.assertTrue(AB_STRIP_PATH.is_file(), f"Missing A/B strip at {AB_STRIP_PATH}")
        self.assertGreater(AB_STRIP_PATH.stat().st_size, 10_000, "A/B strip PNG is unexpectedly small")


if __name__ == "__main__":
    unittest.main(verbosity=2)
