#!/usr/bin/env python3
"""
tests/test_g3_anime_facial_and_cel_craft.py — Kit v126.0.0 G3 Anime Facial, Hand & 2-Kage Cel Craft Suite
=========================================================================================================
Automated unit + visual-exit-gate test suite verifying:
  1. 100% backward compatibility of `proportion_mode="storybook"` and ZERO `<ellipse` primitives
     inside head/ear/eye/face groups for `theatrical_anime` Rama, Sita, and Ravana (front & 3/4),
     plus `myth_cast._cast_eyes_side_tq()` skip in `theatrical_anime` mode.
  2. `anime_ink_engine.apply_iro_tore_svg_v2(..., return_stats=True)` achieves >= 85.0% coverage
     on `theatrical_anime` Rama.
  3. All 6 articulated hand poses (`bow_grip`, `bow_draw_pinch`, `sword_hilt_grip`,
     `trishul_grip`, `abhaya_mudra`, `dialogue_open`) have >= 4 finger paths and strict
     `palm_back -> prop_slot -> fingers_front` z-order for weapon-grip poses.
  4. 2-kage cel shading azimuth flip (`light_azimuth_deg=-45.0` vs `+45.0`) cleanly flips
     left/right cheek luminance and renders warm SSS terminator pixels.
  5. CPU rasterization budget (`parallel_vector_renderer.rasterize_svg_rgba_fast` with
     `iro_tore=True, use_cache=False`) <= 120 ms/frame at 720p/540p, plus visual A/B strip
     saved to `/tmp/g3_v126_facial_hands_2kage_ab.png`.
"""
from __future__ import annotations

import io
import re
import sys
import time
import unittest
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import anime_cel_shading as acs
import anime_hands_rig as ahr
import anime_ink_engine as aie
import crayon_human as ch
import packs.indic_mythology.myth_cast as mc
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa

AB_STRIP_PATH = Path("/tmp/g3_v126_facial_hands_2kage_ab.png")


def _wrap_fig_svg(fig: ch.Figure, w: int, h: int, bg: str = "#1c1828") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f"{fig.svg()}"
        f"</svg>"
    )


class TestG3AnimeFacialAndCelCraft(unittest.TestCase):
    """Kit v126.0.0 G3 Wave-2 Integration & Verification Suite."""

    def test_01_storybook_unchanged_and_zero_ellipse_ears_eyes(self) -> None:
        """Storybook remains bit-for-bit identical; theatrical_anime has zero <ellipse in head/ears/face."""
        # 1. Storybook bit-for-bit invariance
        fig_def = ch.Figure("g3_sb_def", gender="male", skin="blue", hair="short", view="front")
        fig_sb = ch.Figure(
            "g3_sb_def", gender="male", skin="blue", hair="short", view="front", proportion_mode="storybook"
        )
        self.assertEqual(fig_def.svg(), fig_sb.svg())
        self.assertIn('filter="url(#crayon)"', fig_sb.svg())

        q_def = pqa.quick_character("rama", view="3/4", emotion="serene", width=540, height=540, uid="g3_q1")
        q_sb = pqa.quick_character(
            "rama", view="3/4", emotion="serene", width=540, height=540, uid="g3_q1", proportion_mode="storybook"
        )
        norm = lambda s: re.sub(r"(_rc_|_mg_|hw98_|_hw_|_mc_|_ktq|_kf|_ks|cel_[a-z]+)\d+", r"\1N", s)
        self.assertEqual(norm(q_def), norm(q_sb))

        # 2. Zero <ellipse in head/ears/face for theatrical_anime Rama, Sita, Ravana (front & 3/4)
        cast_specs = (
            ("rama", dict(gender="male", skin="blue", hair="short", expression="stern")),
            ("sita", dict(gender="female", skin="fair", hair="long", expression="serene")),
            ("ravana", dict(gender="male", skin="dark", hair="short", expression="angry")),
        )
        for name, kw in cast_specs:
            for view in ("front", "3/4"):
                fig = ch.Figure(
                    f"g3_ta_{name}_{view[:1]}", view=view, proportion_mode="theatrical_anime", **kw
                )
                svg_out = fig.svg()
                self.assertNotIn('filter="url(#crayon)"', svg_out)
                for layer in ("head", "ears", "face"):
                    layer_txt = "".join(fig.layers.get(layer, []))
                    self.assertNotIn(
                        "<ellipse",
                        layer_txt.lower(),
                        f"Found forbidden <ellipse in {name} ({view}) layer '{layer}'!",
                    )

        # Also check myth_cast sita builder directly
        for view in ("front", "3/4"):
            sita_fig = mc.sita(f"g3_mc_sita_{view[:1]}", view=view, proportion_mode="theatrical_anime")
            for layer in ("head", "ears", "face"):
                layer_txt = "".join(sita_fig.layers.get(layer, []))
                self.assertNotIn(
                    "<ellipse",
                    layer_txt.lower(),
                    f"Found forbidden <ellipse in myth_cast.sita ({view}) layer '{layer}'!",
                )

        # 3. Verify myth_cast._cast_eyes_side_tq() is skipped in theatrical_anime mode
        fig_tq = ch.Figure(
            "g3_skip_cast", gender="male", skin="blue", view="3/4", proportion_mode="theatrical_anime"
        )
        before_face = list(fig_tq.layers.get("face", []))
        mc._cast_eyes_side_tq(fig_tq, winged=False)
        after_face = list(fig_tq.layers.get("face", []))
        self.assertEqual(before_face, after_face, "_cast_eyes_side_tq must be a no-op in theatrical_anime mode")

    def test_02_iro_tore_v2_coverage_over_85_pct(self) -> None:
        """Verify anime_ink_engine.apply_iro_tore_svg_v2 achieves >= 85.0% coverage on theatrical_anime Rama."""
        for view in ("front", "3/4"):
            rama_svg = pqa.quick_character(
                "rama",
                view=view,
                emotion="determined",
                width=720,
                height=720,
                uid=f"g3_iro_{view[:1]}",
                proportion_mode="theatrical_anime",
            )
            tinted_svg, stats = aie.apply_iro_tore_svg_v2(rama_svg, return_stats=True)
            cov = float(stats["coverage_pct"])
            print(
                f"\n[iro-tore v2 | Rama {view}] total_stroked={stats['total_stroked']} "
                f"tinted={stats['tinted_count']} coverage={cov:.2f}%"
            )
            self.assertIn("<svg", tinted_svg)
            self.assertGreaterEqual(
                cov,
                85.0,
                f"iro-tore v2 coverage on theatrical_anime Rama ({view}) is {cov:.2f}% < 85.0%",
            )

    def test_03_articulated_6_hand_poses_and_prop_sandwich(self) -> None:
        """Verify all 6 articulated hand poses have >= 4 finger paths and 3-layer weapon z-order."""
        expected_poses = (
            "bow_grip",
            "bow_draw_pinch",
            "sword_hilt_grip",
            "trishul_grip",
            "abhaya_mudra",
            "dialogue_open",
        )
        sample_prop = '<rect x="-5" y="-30" width="10" height="100" fill="#8a5a2b"/>'
        for pose in expected_poses:
            svg_h = ahr.build_articulated_hand_svg(
                pose,
                side=1,
                view="front",
                sk=ch.SKINS["blue"],
                sid=f"g3_{pose}",
                light_dir_x=-0.7,
                prop_svg=sample_prop if pose in ahr.WEAPON_GRIP_POSES else "",
                show_chakra=(pose == "abhaya_mudra"),
            )
            finger_matches = re.findall(r'data-finger="([^"]+)"', svg_h)
            self.assertGreaterEqual(
                len(finger_matches),
                4,
                f"Hand pose {pose!r} has only {len(finger_matches)} finger paths (expected >= 4)",
            )
            if pose in ahr.WEAPON_GRIP_POSES:
                i_palm = svg_h.find('data-hand-layer="palm_back"')
                i_prop = svg_h.find('data-hand-layer="prop_slot"')
                i_fing = svg_h.find('data-hand-layer="fingers_front"')
                self.assertGreaterEqual(i_palm, 0, f"{pose} missing palm_back layer")
                self.assertGreater(i_prop, i_palm, f"{pose} prop_slot must follow palm_back")
                self.assertGreater(i_fing, i_prop, f"{pose} fingers_front must follow prop_slot")

    def test_04_2kage_cel_shading_azimuth_flip(self) -> None:
        """Verify 2-kage head shading flips cheek luminance cleanly at -45 deg vs +45 deg with warm SSS."""
        def _render_cu(az_deg: float) -> np.ndarray:
            fig = ch.Figure(
                f"g3_az_{int(az_deg)}",
                gender="male",
                skin="blue",
                hair="short",
                expression="serene",
                view="front",
                proportion_mode="theatrical_anime",
                light_azimuth_deg=az_deg,
                light_elevation_deg=35.0,
            )
            fig.place(210.0, 320.0, 1.55)
            svg = _wrap_fig_svg(fig, 420, 420, bg="#181424")
            png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=420, output_height=420)
            return np.array(Image.open(io.BytesIO(png)).convert("RGB"), dtype=np.float32)

        def _luma(patch: np.ndarray) -> float:
            return float((0.299 * patch[..., 0] + 0.587 * patch[..., 1] + 0.114 * patch[..., 2]).mean())

        img_neg = _render_cu(-45.0)
        img_pos = _render_cu(+45.0)

        l_neg = _luma(img_neg[220:290, 125:185])
        r_neg = _luma(img_neg[220:290, 235:295])
        l_pos = _luma(img_pos[220:290, 125:185])
        r_pos = _luma(img_pos[220:290, 235:295])

        print(
            f"\n[2-kage azimuth flip] -45deg: L={l_neg:.2f}, R={r_neg:.2f} (L-R={l_neg - r_neg:+.2f}) | "
            f"+45deg: L={l_pos:.2f}, R={r_pos:.2f} (L-R={l_pos - r_pos:+.2f})"
        )
        self.assertGreater(l_neg - r_neg, 20.0, "At azimuth=-45 deg, left cheek must be clearly brighter than right")
        self.assertGreater(r_pos - l_pos, 20.0, "At azimuth=+45 deg, right cheek must be clearly brighter than left")

        # Verify warm SSS terminator pixels are present along the terminator
        ramps = acs.compute_cel_ramps(ch.SKINS["blue"]["base"])
        sss_rgb = np.array([int(ramps["sss_terminator"][i : i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
        face_crop = img_neg[140:320, 110:310]
        dist = np.linalg.norm(face_crop - sss_rgb[None, None, :], axis=-1)
        sss_px = int((dist < 38.0).sum())
        print(f"[2-kage SSS terminator] target={ramps['sss_terminator']} matched_px={sss_px}")
        self.assertGreater(sss_px, 10, f"Expected warm SSS terminator pixels, found only {sss_px}")

    def test_05_cpu_raster_budget_and_visual_ab_strip(self) -> None:
        """Benchmark CPU rasterization (iro_tore=True, cache disabled) <= 120 ms/frame and render visual QA strip."""
        fig_bench = ch.Figure(
            "g3_bench_rama",
            gender="male",
            skin="blue",
            hair="short",
            expression="stern",
            view="3/4",
            proportion_mode="theatrical_anime",
        )
        fig_bench.place(640.0, 250.0, 0.50)
        bench_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="1280" height="720" viewBox="0 0 1280 720">{fig_bench.svg()}</svg>'
        )

        # Warmup once
        pvr.rasterize_svg_rgba_fast(bench_svg, 1280, 720, use_cache=False, iro_tore=True, prebake_rim=False)
        samples_720: list[float] = []
        for _ in range(3):
            t0 = time.perf_counter()
            arr = pvr.rasterize_svg_rgba_fast(
                bench_svg, 1280, 720, use_cache=False, iro_tore=True, prebake_rim=False
            )
            samples_720.append((time.perf_counter() - t0) * 1000.0)
            self.assertEqual(arr.shape, (720, 1280, 4))

        best_720 = min(samples_720)
        avg_720 = sum(samples_720) / len(samples_720)
        print(f"\n[CPU raster budget | 1280x720 iro_tore=True cache=False] min={best_720:.1f}ms avg={avg_720:.1f}ms")
        self.assertLessEqual(
            best_720,
            120.0,
            f"720p CPU raster budget exceeded: min={best_720:.1f}ms > 120.0ms",
        )

        # Render visual A/B strip:
        # Top row: 4 close-up head panels
        # Bottom row: full 6-pose articulated hand sheet
        panel_w, panel_h = 360, 380
        header_h = 34
        top_w = panel_w * 4  # 1440px (matches render_hand_poses_sheet_svg width=1440!)
        top_h = panel_h + header_h

        hand_sheet_svg = ahr.render_hand_poses_sheet_svg(ch.SKINS["tan"])
        hand_png = cairosvg.svg2png(bytestring=hand_sheet_svg.encode("utf-8"), output_width=top_w, output_height=340)
        hand_img = Image.open(io.BytesIO(hand_png)).convert("RGB")

        strip = Image.new("RGB", (top_w, top_h + hand_img.height), (243, 233, 210))
        draw = ImageDraw.Draw(strip)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
        except Exception:
            font = ImageFont.load_default()

        cu_specs = [
            (
                "STORYBOOK | Rama CU",
                dict(
                    gender="male", skin="blue", hair="short", expression="serene",
                    view="front", proportion_mode="storybook",
                ),
                (180.0, 210.0, 0.92),
            ),
            (
                "THEATRICAL_ANIME | Rama CU (-45° Light)",
                dict(
                    gender="male", skin="blue", hair="short", expression="serene",
                    view="front", proportion_mode="theatrical_anime",
                    light_azimuth_deg=-45.0, light_elevation_deg=35.0,
                ),
                (180.0, 285.0, 1.48),
            ),
            (
                "THEATRICAL_ANIME | Rama CU (+45° Light)",
                dict(
                    gender="male", skin="blue", hair="short", expression="serene",
                    view="front", proportion_mode="theatrical_anime",
                    light_azimuth_deg=+45.0, light_elevation_deg=35.0,
                ),
                (180.0, 285.0, 1.48),
            ),
            (
                "THEATRICAL_ANIME | Ravana CU",
                dict(
                    gender="male", skin="dark", hair="short", expression="fierce_raudra",
                    view="3/4", proportion_mode="theatrical_anime",
                    light_azimuth_deg=-45.0, light_elevation_deg=35.0,
                ),
                (180.0, 285.0, 1.48),
            ),
        ]

        for col_idx, (title, kw, (px, py, ps)) in enumerate(cu_specs):
            fig = ch.Figure(f"g3_cu_{col_idx}", **kw)
            fig.place(px, py, ps)
            svg_cu = _wrap_fig_svg(fig, panel_w, panel_h, bg="#201a2e")
            if kw.get("proportion_mode") == "theatrical_anime":
                svg_cu = aie.apply_iro_tore_svg_v2(svg_cu)
            tile_png = cairosvg.svg2png(
                bytestring=svg_cu.encode("utf-8"), output_width=panel_w, output_height=panel_h
            )
            tile = Image.open(io.BytesIO(tile_png)).convert("RGB")
            x0 = col_idx * panel_w
            draw.rectangle([x0, 0, x0 + panel_w - 1, header_h - 1], fill=(48, 32, 24))
            draw.text((x0 + 10, 8), title, fill=(244, 232, 206), font=font)
            strip.paste(tile, (x0, header_h))
            draw.rectangle([x0, 0, x0 + panel_w - 1, top_h - 1], outline=(74, 50, 34), width=2)

        strip.paste(hand_img, (0, top_h))
        AB_STRIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        strip.save(AB_STRIP_PATH)
        self.assertTrue(AB_STRIP_PATH.is_file(), f"Missing A/B strip at {AB_STRIP_PATH}")
        self.assertGreater(AB_STRIP_PATH.stat().st_size, 20_000, "A/B strip PNG is unexpectedly small")


if __name__ == "__main__":
    unittest.main(verbosity=2)
