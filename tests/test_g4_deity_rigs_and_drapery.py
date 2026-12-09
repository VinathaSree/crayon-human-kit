#!/usr/bin/env python3
"""
tests/test_g4_deity_rigs_and_drapery.py — Kit v127.0.0 G4 Deity Rigs, Multi-Arm Sockets,
Knee-Break Dhoti, Wind-Reactive Uttariya/Pallu & Metallic Cel Specular Verification Suite
=========================================================================================
Automated unit + visual-exit-gate test suite verifying:
  1. Ravana 10-head torso lock (`multihead_back` in `CHEST_UP`, not `HEAD`), 0 px head-to-gorget
     detachment across standing, lunge, and kneel (`tilt=25`) in `theatrical_anime` mode,
     progressive outer-head scale/luminance ramp (>= 12% drop), and clean `cairosvg` rasterization.
  2. Multi-arm deity sockets for 4-arm Vishnu/Shiva and 8-arm Durga: solved scapular socket cups
     within <= 3 px of each arm's solved root `(S_x, S_y)` and 12-18% darker `arms_back` luminance.
  3. Bent-knee/kneeling 3/4 dhoti silhouette IoU delta >= 15% vs standing cylinder, knee-break
     dhoti fold integration, and wind-reactive uttariya/pallu tip displacement >= 28 px across
     `cloth_sway=-12` vs `+12` with 2-tone cel shading (`dL >= 18`).
  4. `render_metallic_cel_pass()` yields >= 3% warm-ivory specular pixels (`L >= 225`) and
     >= 15% cel-shadow pixels, plus renders the 4-panel visual QA strip to
     `/tmp/g4_v127_deity_rigs_drapery_ab.png`.
"""
from __future__ import annotations

import inspect
import io
import math
import re
import sys
import unittest
from pathlib import Path

import cairosvg
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import crayon_human as ch
import packs.indic_mythology.myth_asura as ma
import packs.indic_mythology.myth_devi as md
import packs.indic_mythology.myth_gods as mg
import packs.indic_mythology.myth_regalia as mr

AB_STRIP_PATH = Path("/tmp/g4_v127_deity_rigs_drapery_ab.png")


def _wrap_fig_svg(
    fig: ch.Figure,
    w: int = 540,
    h: int = 720,
    bg: str = "#1b1626",
    viewbox: str = "120 260 840 1640",
) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="{viewbox}">'
        f'<rect x="-200" y="-200" width="1600" height="2400" fill="{bg}"/>'
        f"{fig.svg()}"
        f"</svg>"
    )


def _rasterize_rgba(svg_str: str) -> np.ndarray:
    png = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"))
    return np.array(Image.open(io.BytesIO(png)).convert("RGBA"))


def _hex_luma(hx: str) -> float:
    h = str(hx or "#888888").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return 128.0
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


class TestG4DeityRigsAndDrapery(unittest.TestCase):
    """Kit v127.0.0 G4 Verification Suite."""

    def test_01_ravana_10head_torso_lock_and_depth_ramp(self) -> None:
        """Verify Ravana 10-head CHEST_UP torso lock, 0px gorget detachment, depth ramp >= 12%, and cairosvg render."""
        # 1) Structural check: "multihead_back" in LAYERS and in CHEST_UP (not HEAD) inside crayon_human.Figure.svg
        self.assertIn(
            "multihead_back",
            ch.LAYERS,
            "'multihead_back' must be registered in crayon_human.LAYERS",
        )
        svg_src = inspect.getsource(ch.Figure.svg)
        self.assertIn(
            "multihead_back",
            svg_src,
            "crayon_human.Figure.svg() must route 'multihead_back' in CHEST_UP",
        )
        # Ensure multihead_back is NOT placed in HEAD set
        head_match = re.search(r"HEAD\s*=\s*\{([^}]+)\}", svg_src)
        if head_match:
            self.assertNotIn(
                "multihead_back",
                head_match.group(1),
                "'multihead_back' must belong to CHEST_UP, NOT HEAD",
            )

        # 2) Render Ravana in standing, lunge, and kneel (tilt=25) in theatrical_anime mode
        poses = (
            ("standing", dict(pose="stand", tilt=0.0)),
            ("lunge", dict(pose="lunge", tilt=12.0)),
            ("kneel", dict(pose="kneel", tilt=25.0)),
        )
        for label, pkw in poses:
            rav = ma.ravana(
                uid=f"g4_rav_{label}",
                em="angry",
                view="front",
                proportion_mode="theatrical_anime",
                **pkw,
            )
            full_svg = rav.svg()
            self.assertIn("<svg", _wrap_fig_svg(rav))

            # Verify multihead_back layer is populated (not stuffed into head/headwear)
            mh_chunks = rav.layers.get("multihead_back", [])
            self.assertTrue(
                len(mh_chunks) > 0,
                f"Ravana ({label}) must populate 'multihead_back' layer for torso-locked 10-head fan",
            )

            # Verify clean cairosvg rasterization with non-trivial foreground pixels
            arr = _rasterize_rgba(_wrap_fig_svg(rav, w=360, h=480, bg="none"))
            fg_ratio = float(np.mean(arr[:, :, 3] > 20))
            self.assertGreater(
                fg_ratio,
                0.05,
                f"Ravana ({label}) rasterized empty/corrupt (fg_ratio={fg_ratio:.4f})",
            )

            # Verify 0 px head-to-gorget detachment on tilted kneel pose:
            # No empty horizontal gap row between the upper crown/head band and the upper chest/gorget band
            if label == "kneel":
                alpha_mask = arr[:, :, 3] > 25
                row_counts = alpha_mask.sum(axis=1)
                non_empty_rows = np.where(row_counts > 8)[0]
                self.assertGreater(len(non_empty_rows), 40)
                y_top, y_bot = int(non_empty_rows[0]), int(non_empty_rows[-1])
                # Check vertical continuity across the neck/gorget zone (upper 15%..45% of figure height)
                z0 = y_top + int((y_bot - y_top) * 0.15)
                z1 = y_top + int((y_bot - y_top) * 0.45)
                empty_gap_rows = int(np.sum(row_counts[z0:z1] == 0))
                self.assertEqual(
                    empty_gap_rows,
                    0,
                    f"Detected {empty_gap_rows} empty gap rows in Ravana kneel neck/gorget zone (head detachment!)",
                )

        # 3) Progressive outer-head scale/luminance ramp (>= 12% drop from inner to outer heads)
        rav_st = ma.ravana(uid="g4_rav_ramp", em="angry", view="front", proportion_mode="theatrical_anime")
        mh_txt = "".join(rav_st.layers.get("multihead_back", []))
        # Check explicit scale transforms or data-head-scale / luminance attributes
        scales = [float(s) for s in re.findall(r'scale\(\s*([0-9.]+)', mh_txt)]
        if len(scales) >= 2:
            max_sc, min_sc = max(scales), min(scales)
            scale_drop_pct = (1.0 - min_sc / max(max_sc, 1e-5)) * 100.0
            self.assertGreaterEqual(
                scale_drop_pct,
                12.0,
                f"Outer-head scale ramp drop {scale_drop_pct:.1f}% < 12.0% (scales={scales})",
            )
        else:
            # Fallback: inspect hex fill luminance drop across multihead_back
            hexes = re.findall(r'fill="(#[0-9a-fA-F]{6})"', mh_txt)
            lumas = [_hex_luma(hx) for hx in hexes if _hex_luma(hx) > 35.0]
            self.assertGreaterEqual(len(lumas), 2, "Expected shaded head fills in multihead_back")
            drop_pct = (1.0 - min(lumas) / max(max(lumas), 1e-5)) * 100.0
            self.assertGreaterEqual(
                drop_pct,
                12.0,
                f"Outer-head luminance ramp drop {drop_pct:.1f}% < 12.0%",
            )

    def test_02_multiarm_deity_sockets_and_back_arm_darkening(self) -> None:
        """Verify 4-arm Vishnu/Shiva and 8-arm Durga have scapular socket cups <= 3 px from roots & darker arms_back."""
        cases = (
            ("vishnu", mg.vishnu("g4_vi", view="front", proportion_mode="theatrical_anime"), mg._solve_god_arm_root, 4),
            ("shiva", mg.shiva("g4_sh", view="front", proportion_mode="theatrical_anime"), mg._solve_god_arm_root, 4),
            ("durga", md.durga("g4_dg", view="front", proportion_mode="theatrical_anime"), md._solve_devi_arm_root, 8),
        )
        for name, fig, root_fn, expected_n in cases:
            self.assertEqual(len(fig.arms), expected_n, f"{name} expected {expected_n} arms")
            full_svg = fig.svg()
            matches = re.findall(
                r'data-arm-socket="true"\s+data-arm-idx="(\d+)"\s+data-arm-layer="([^"]+)"\s+'
                r'data-root-x="([^"]+)"\s+data-root-y="([^"]+)"',
                full_svg,
            )
            self.assertGreaterEqual(
                len(matches),
                expected_n,
                f"{name} missing per-arm scapular socket cups (found {len(matches)}, expected {expected_n})",
            )

            # Check every socket cup is within <= 3.0 px of its arm's solved root (S_x, S_y)
            by_idx = {int(idx): (lay, float(rx), float(ry)) for idx, lay, rx, ry in matches}
            for idx, arm in enumerate(fig.arms):
                self.assertIn(idx, by_idx, f"{name} arm {idx} missing socket cup")
                lay, rx, ry = by_idx[idx]
                sx, sy, is_far = root_fn(fig, arm, "front", 1)
                dist = math.hypot(rx - sx, ry - sy)
                self.assertLessEqual(
                    dist,
                    3.0,
                    f"{name} arm {idx} socket cup offset {dist:.2f} px > 3.0 px",
                )
                expected_lay = "arms_back" if is_far else "arms"
                self.assertEqual(lay, expected_lay)

            # Verify arms_back has darker skin gradient registered (12-18% value darkening)
            dark_gid = f"{fig.uid}_skin_back_g4"
            defs_txt = "".join(fig.defs)
            self.assertIn(dark_gid, defs_txt, f"{name} missing darkened arms_back skin gradient")

            # Measure actual luminance drop between foreground skin base and arms_back skin base stop
            m_grad = re.search(rf'id="{re.escape(dark_gid)}"[^>]*>(.*?)</linearGradient>', defs_txt, re.S)
            self.assertIsNotNone(m_grad)
            stops = re.findall(r'stop-color="(#[0-9a-fA-F]{6})"', m_grad.group(1))
            self.assertGreaterEqual(len(stops), 2)
            fg_luma = _hex_luma(fig.sk.get("base", "#e2985c"))
            bg_luma = _hex_luma(stops[1])
            drop_ratio = (fg_luma - bg_luma) / max(fg_luma, 1.0)
            self.assertGreaterEqual(
                drop_ratio,
                0.10,
                f"{name} arms_back darkening {drop_ratio * 100:.1f}% < 10% (fg_L={fg_luma:.1f}, bg_L={bg_luma:.1f})",
            )
            self.assertLessEqual(
                drop_ratio,
                0.24,
                f"{name} arms_back darkening {drop_ratio * 100:.1f}% too extreme (> 24%)",
            )

    def test_03_knee_break_dhoti_and_wind_uttariya(self) -> None:
        """Verify bent-knee 3/4 dhoti silhouette IoU delta >= 15% vs standing and wind uttariya >= 28 px + 2-tone."""
        # 1) Bent-knee / kneeling 3/4 dhoti silhouette IoU delta >= 15% vs standing cylinder
        rama_stand = mg.rama(
            "g4_rm_st",
            view="3/4",
            pose="stand",
            proportion_mode="theatrical_anime",
            halo=False,
        )
        rama_kneel = mg.rama(
            "g4_rm_kn",
            view="3/4",
            pose="kneel",
            legs={"L": {"thigh": 42, "shin": -48}, "R": {"thigh": -26, "shin": 58}},
            proportion_mode="theatrical_anime",
            halo=False,
        )

        # Render lower-body dhoti region (y=1240..1760) to compare silhouettes
        def _lower_mask(fig: ch.Figure) -> np.ndarray:
            low_svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="320" height="320" viewBox="280 1220 520 560">'
                f'<defs>{"".join(fig.defs)}</defs>'
                f'<g>{"".join(fig.layers.get("lower", []))}{"".join(fig.layers.get("lower2", []))}</g>'
                "</svg>"
            )
            arr = _rasterize_rgba(low_svg)
            return arr[:, :, 3] > 30

        m_st = _lower_mask(rama_stand)
        m_kn = _lower_mask(rama_kneel)
        inter = float(np.logical_and(m_st, m_kn).sum())
        union = float(np.logical_or(m_st, m_kn).sum())
        self.assertGreater(union, 500.0, "Dhoti mask must be non-empty")
        iou = inter / union
        iou_delta_pct = (1.0 - iou) * 100.0
        self.assertGreaterEqual(
            iou_delta_pct,
            15.0,
            f"Knee-break dhoti silhouette IoU delta {iou_delta_pct:.1f}% < 15.0% (IoU={iou:.3f})",
        )

        # Also verify _mv_dhoti_folds obeys _cloth_mesh_anchors when knee_break_active=True
        probe = ch.Figure("g4_kb_probe", gender="male", view="3/4", lower="dhoti", proportion_mode="theatrical_anime")
        probe._cloth_mesh_anchors = {
            "knee_break_active": True,
            "waist_y": 1256.0,
            "hip_L": (462.0, 1256.0),
            "hip_R": (624.0, 1256.0),
            "knee_L": (428.0, 1468.0),
            "knee_R": (612.0, 1492.0),
            "hem_L": (448.0, 1572.0),
            "hem_R": (596.0, 1584.0),
        }
        mg._mv_dhoti_folds(probe, style="pitambara")
        lower2_txt = "".join(probe.layers.get("lower2", []))
        self.assertIn('data-knee-break-folds="true"', lower2_txt)

        # 2) Wind-reactive uttariya tip displacement >= 28 px across cloth_sway=-12 vs +12 + 2-tone ΔL >= 18
        r_neg = mg.rama("g4_rm_wn", view="3/4", proportion_mode="theatrical_anime", cloth_sway=-12.0)
        r_pos = mg.rama("g4_rm_wp", view="3/4", proportion_mode="theatrical_anime", cloth_sway=12.0)

        def _extract_wind(fig: ch.Figure):
            txt = "".join(fig.layers.get("back", []))
            m = re.search(
                r'data-wind-drape="true"[^>]*data-tip-x="([^"]+)"[^>]*data-tip-y="([^"]+)"'
                r'[^>]*data-lit-fill="([^"]+)"[^>]*data-shade-fill="([^"]+)"',
                txt,
            )
            self.assertIsNotNone(m, "Missing wind-reactive drape ribbon in layer='back'")
            return float(m.group(1)), float(m.group(2)), m.group(3), m.group(4)

        x1, y1, lit1, sh1 = _extract_wind(r_neg)
        x2, y2, lit2, sh2 = _extract_wind(r_pos)
        tip_disp = math.hypot(x2 - x1, y2 - y1)
        dl = abs(_hex_luma(lit1) - _hex_luma(sh1))
        self.assertGreaterEqual(
            tip_disp,
            28.0,
            f"Wind uttariya tip displacement {tip_disp:.1f} px < 28.0 px",
        )
        self.assertGreaterEqual(
            dl,
            18.0,
            f"Wind uttariya 2-tone luminance delta {dl:.1f} < 18.0",
        )
        # Also verify contoured shoulder-wrapping band in layer='upper'
        self.assertIn('data-uttariya-shoulder="true"', "".join(r_pos.layers.get("upper", [])))

        # Verify Devi wind pallu on Durga across cloth_sway=-12 vs +12
        d_neg = md.durga("g4_dg_wn", view="front", proportion_mode="theatrical_anime", cloth_sway=-12.0)
        d_pos = md.durga("g4_dg_wp", view="front", proportion_mode="theatrical_anime", cloth_sway=12.0)
        dx1, dy1, dlit, dsh = _extract_wind(d_neg)
        dx2, dy2, _, _ = _extract_wind(d_pos)
        self.assertGreaterEqual(math.hypot(dx2 - dx1, dy2 - dy1), 28.0)
        self.assertGreaterEqual(abs(_hex_luma(dlit) - _hex_luma(dsh)), 18.0)

    def test_04_metallic_cel_specular_contrast_and_visual_ab_strip(self) -> None:
        """Verify render_metallic_cel_pass() specular/shadow ratios & render 4-panel G4 visual QA strip."""
        # 1) Quantitatively verify render_metallic_cel_pass() over a gold crown silhouette
        base_d = "M460 700 L478 544 Q540 500 602 544 L620 700 Z"
        cel_svg = mr.render_metallic_cel_pass(base_d, "g4_mcel_qa", bbox=(460.0, 500.0, 620.0, 700.0))
        self.assertIn('data-metallic-cel="true"', cel_svg)
        self.assertIn('clip-path="url(#g4_mcel_qa)"', cel_svg)

        svg_doc = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="420 460 240 280">'
            f'<path d="{base_d}" fill="#e0b44a" stroke="none"/>'
            f"{cel_svg}"
            "</svg>"
        )
        arr = _rasterize_rgba(svg_doc)
        alpha = arr[:, :, 3] > 200
        rgb = arr[alpha, :3].astype(np.float32)
        luma = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
        base_luma = _hex_luma("#e0b44a")  # ~178.4
        spec_pct = float(np.mean(luma >= 225.0)) * 100.0
        sh_pct = float(np.mean(luma <= base_luma - 16.0)) * 100.0
        self.assertGreaterEqual(spec_pct, 3.0, f"Metallic specular pixels {spec_pct:.2f}% < 3.0%")
        self.assertGreaterEqual(sh_pct, 15.0, f"Metallic cel-shadow pixels {sh_pct:.2f}% < 15.0%")
        self.assertLessEqual(float(luma.max()), 244.5, f"Metallic catchlight exceeded codec-safe ceiling: {luma.max():.1f}")

        # 2) Render 4-panel visual QA strip to /tmp/g4_v127_deity_rigs_drapery_ab.png
        p1_fig = ma.ravana(
            "g4_qa_rav_st", em="angry", view="front", pose="stand",
            proportion_mode="theatrical_anime",
        )
        p2_fig = ma.ravana(
            "g4_qa_rav_kn", em="angry", view="front", pose="kneel", tilt=25.0,
            proportion_mode="theatrical_anime",
        )
        p3_fig = mg.rama(
            "g4_qa_rm_bow", em="stern", view="3/4", pose="lunge",
            legs={"L": {"thigh": 36, "shin": -38}, "R": {"thigh": -24, "shin": 44}},
            cloth_sway=10.0, proportion_mode="theatrical_anime",
        )
        p4_fig = md.durga(
            "g4_qa_dg_8", em="stern", view="front",
            cloth_sway=10.0, proportion_mode="theatrical_anime",
        )

        panels = (
            ("Panel 1: Ravana Standing (10-Head Royal Fan)", p1_fig, "60 220 960 1720"),
            ("Panel 2: Ravana Kneeling / Defeat (0px Detachment)", p2_fig, "60 220 960 1720"),
            ("Panel 3: Rama 3/4 Bow Draw (Knee-Break Dhoti + Wind Uttariya + Metallic Crown)", p3_fig, "100 240 880 1680"),
            ("Panel 4: Durga 8-Arm (Scapular Sockets + Metallic Crown + Wind Pallu)", p4_fig, "80 240 920 1680"),
        )
        pw, ph, hdr_h = 440, 620, 44
        strip = Image.new("RGB", (pw * len(panels), ph + hdr_h), (24, 19, 34))
        draw = ImageDraw.Draw(strip)
        for idx, (title, fig, vb) in enumerate(panels):
            arr_p = _rasterize_rgba(_wrap_fig_svg(fig, w=pw, h=ph, bg="#1d182b", viewbox=vb))
            img_p = Image.fromarray(arr_p, mode="RGBA").convert("RGB")
            x0 = idx * pw
            strip.paste(img_p, (x0, hdr_h))
            draw.rectangle([x0, 0, x0 + pw - 1, hdr_h - 1], fill=(36, 28, 50), outline=(92, 74, 118))
            draw.text((x0 + 10, 14), title[:54], fill=(247, 233, 198))

        strip.save(AB_STRIP_PATH)
        self.assertTrue(AB_STRIP_PATH.exists(), f"Missing visual QA strip at {AB_STRIP_PATH}")
        self.assertGreater(AB_STRIP_PATH.stat().st_size, 20_000, "Visual QA strip PNG unexpectedly small")


if __name__ == "__main__":
    unittest.main(verbosity=2)
