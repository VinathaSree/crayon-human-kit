"""Kit v144.0.0 Wave 1B tests: Native view='back', Pre-IK squash_y foot pin, and third_eye socket."""

import io
import math
import unittest

import crayon_human as ch

try:
    import cairosvg
    import numpy as np
    from PIL import Image
    _HAS_RASTER = True
except ImportError:
    _HAS_RASTER = False


def _render_svg_rgb(svg_str: str, width: int = 270, height: int = 480):
    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=width,
        output_height=height,
    )
    return np.asarray(Image.open(io.BytesIO(png_bytes)).convert("RGB"), dtype=np.float32)


class TestV144Wave1BBackAndSquash(unittest.TestCase):
    """Verify native back view, pre-IK squash_y foot pinning, and third_eye socket across storybook & theatrical_anime."""

    def test_normalize_view_back_aliases(self):
        for alias in ("back", "rear", "back_view", "rear_view", "behind", "BACK", "Rear", " back "):
            self.assertEqual(ch.normalize_view(alias), "back", f"Failed alias: {alias!r}")
        for alias in ("back", "rear"):
            v, fc = ch.parse_view_and_facing(alias)
            self.assertEqual(v, "back")
            self.assertIn(fc, (-1, 1))

    def test_back_view_omits_face_and_preserves_garments_hair_weapons_sockets(self):
        req_sockets = (
            "crown", "head_center", "third_eye", "throat", "torso_center",
            "palm_R", "palm_L", "weapon_tip_R", "weapon_tip_L",
            "foot_R", "foot_L", "ground_y",
        )
        for pm in ("storybook", "theatrical_anime"):
            for hair_style in ("short", "long", "bun", "braid", "shikha", "bald"):
                fig = ch.Figure(
                    f"bk_{pm}_{hair_style}",
                    view="back",
                    proportion_mode=pm,
                    hair=hair_style,
                    headwear="kirita",
                    upper="shawl",
                    lower="dhoti",
                    hold="trishula",
                    jewelry=("earrings", "armlets", "bangles", "anklets"),
                )
                # Ensure deity front add-ons do not leak onto back view
                ch.third_eye(fig)
                ch.tripundra(fig)
                ch.vaishnava_tilak(fig)
                ch.kaustubha(fig)
                ch.rudraksha_mala(fig)
                ch.serpent_neck(fig)
                ch.crescent_and_ganga(fig)

                self.assertEqual(fig.view, "back")
                self.assertEqual("".join(fig.layers["face"]), "", f"Face layer leaked in back view ({pm}, {hair_style})")
                self.assertTrue(len("".join(fig.layers["ears"])) > 0)
                self.assertTrue(len("".join(fig.layers["headwear"])) > 0)
                self.assertTrue(len("".join(fig.layers["upper"])) > 0)
                self.assertTrue(len("".join(fig.layers["arms"])) > 0)

                svg_out = fig.svg()
                self.assertGreater(len(svg_out), 10000)

                socks = fig.get_world_sockets()
                for k in req_sockets:
                    self.assertIn(k, socks, f"Missing socket {k} in back view ({pm})")
                    val = socks[k]
                    if isinstance(val, (list, tuple)):
                        self.assertTrue(all(math.isfinite(x) for x in val))
                    else:
                        self.assertTrue(math.isfinite(val))

            # Also verify sari + blouse back, armour back, cape back, and rear alias
            fig_sari = ch.Figure(
                f"bk_sari_{pm}",
                view="rear",
                gender="female",
                proportion_mode=pm,
                hair="braid",
                upper="blouse",
                lower="sari",
            )
            self.assertEqual(fig_sari.view, "back")
            self.assertEqual("".join(fig_sari.layers["face"]), "")
            self.assertGreater(len(fig_sari.svg()), 10000)

            fig_arm = ch.Figure(
                f"bk_arm_{pm}",
                view="back",
                proportion_mode=pm,
                armour="gold",
                upper="cape",
                headwear="turban",
            )
            self.assertEqual(fig_arm.view, "back")
            self.assertEqual("".join(fig_arm.layers["face"]), "")
            self.assertGreater(len(fig_arm.svg()), 10000)

    @unittest.skipUnless(_HAS_RASTER, "cairosvg/PIL/numpy required for raster verification")
    def test_back_view_rendered_diff_and_gamut(self):
        for pm in ("storybook", "theatrical_anime"):
            f_front = ch.Figure(
                f"rf_{pm}",
                view="front",
                proportion_mode=pm,
                hair="long",
                upper="shawl",
                lower="dhoti",
                headwear="kirita",
            )
            f_back = ch.Figure(
                f"rb_{pm}",
                view="back",
                proportion_mode=pm,
                hair="long",
                upper="shawl",
                lower="dhoti",
                headwear="kirita",
            )
            svg_f = ch.scene([f_front], bg='<rect width="1080" height="1920" fill="#e8dcc8"/>')
            svg_b = ch.scene([f_back], bg='<rect width="1080" height="1920" fill="#e8dcc8"/>')
            img_f = _render_svg_rgb(svg_f, 270, 480)
            img_b = _render_svg_rgb(svg_b, 270, 480)
            diff = np.abs(img_f - img_b)
            mean_diff = float(diff.mean())
            head_diff = float(diff[135:235, 95:175].mean())
            self.assertGreater(mean_diff, 3.0, f"Expected substantial front vs back diff ({pm}): {mean_diff}")
            self.assertGreater(head_diff, 20.0, f"Expected substantial head ROI diff ({pm}): {head_diff}")
            # Warm-crayon [10, 244] gamut lock
            self.assertGreaterEqual(float(img_b.min()), 10.0)
            self.assertLessEqual(float(img_b.max()), 244.0)

    def test_squash_y_pre_ik_pins_planted_feet_and_zero_leg_stretch(self):
        for pm in ("storybook", "theatrical_anime"):
            for view_name in ("front", "three_quarter", "side", "back"):
                for stance_name, lf, rf in (
                    ("wide", (340.0, 1850.0), (740.0, 1850.0)),
                    ("default", None, None),
                ):
                    if view_name in ("side", "three_quarter") and stance_name == "wide":
                        # Use realistic wide stride for side/3-4
                        lf, rf = (400.0, 1850.0), (680.0, 1850.0)
                    base = ch.Figure(
                        f"sq_base_{pm}_{view_name}_{stance_name}",
                        view=view_name,
                        proportion_mode=pm,
                        leg_L_foot=lf,
                        leg_R_foot=rf,
                        squash_y=1.0,
                    )
                    bs = base.get_world_sockets()
                    tl_ik, sl_ik = (base._pm["tl_ik"], base._pm["sl_ik"]) if base._is_anime else (302.0, 264.0)

                    for sy in (0.85, 0.92, 1.08, 1.15):
                        fig = ch.Figure(
                            f"sq_{pm}_{view_name}_{stance_name}_{sy}",
                            view=view_name,
                            proportion_mode=pm,
                            leg_L_foot=lf,
                            leg_R_foot=rf,
                            squash_y=sy,
                        )
                        fs = fig.get_world_sockets()
                        self.assertLess(
                            abs(fs["foot_L"][0] - bs["foot_L"][0]), 1.0,
                            f"foot_L x drift >= 1.0u ({pm}, {view_name}, {stance_name}, sy={sy})",
                        )
                        self.assertLess(
                            abs(fs["foot_L"][1] - bs["foot_L"][1]), 1.0,
                            f"foot_L y drift >= 1.0u ({pm}, {view_name}, {stance_name}, sy={sy})",
                        )
                        self.assertLess(
                            abs(fs["foot_R"][0] - bs["foot_R"][0]), 1.0,
                            f"foot_R x drift >= 1.0u ({pm}, {view_name}, {stance_name}, sy={sy})",
                        )
                        self.assertLess(
                            abs(fs["foot_R"][1] - bs["foot_R"][1]), 1.0,
                            f"foot_R y drift >= 1.0u ({pm}, {view_name}, {stance_name}, sy={sy})",
                        )
                        self.assertLess(abs(fs["ground_y"] - bs["ground_y"]), 1.0)

                        # Verify 0% leg stretch and ankle y pinned to 1850.0
                        for sk_k in ("L", "R"):
                            self.assertIn(sk_k, fig._ik_legs)
                            Sj, K, A = fig._ik_legs[sk_k]
                            l1 = math.hypot(K[0] - Sj[0], K[1] - Sj[1])
                            l2 = math.hypot(A[0] - K[0], A[1] - K[1])
                            self.assertLess(abs(l1 - tl_ik) / tl_ik, 1e-4, f"Thigh stretch detected ({pm}, sy={sy})")
                            self.assertLess(abs(l2 - sl_ik) / sl_ik, 1e-4, f"Shin stretch detected ({pm}, sy={sy})")
                            self.assertLess(abs(A[1] - 1850.0), 1.0, f"Ankle y shifted ({pm}, sy={sy})")

                        # Verify SVG does NOT wrap legs in global 1895 squash scale
                        svg_s = fig.svg()
                        self.assertNotIn("translate(540 1895) scale(", svg_s)

                        # Verify upper body actually responds to squash_y (squash lowers head, stretch raises head)
                        if sy < 1.0:
                            self.assertGreater(fs["head_center"][1], bs["head_center"][1] + 20.0)
                        else:
                            self.assertLess(fs["head_center"][1], bs["head_center"][1] - 20.0)

    @unittest.skipUnless(_HAS_RASTER, "cairosvg/PIL/numpy required for raster verification")
    def test_squash_y_rasterized_foot_pin(self):
        def _foot_bbox(fig):
            svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="1080" height="1920" viewBox="0 0 1080 1920">'
                f'<rect width="1080" height="1920" fill="#e8dcc8"/>{fig.svg()}</svg>'
            )
            arr = _render_svg_rgb(svg, 540, 960)
            bg = np.array([0xE8, 0xDC, 0xC8], dtype=np.float32)
            mask = np.abs(arr[920:956] - bg).max(axis=-1) > 18.0
            ys, xs = np.where(mask)
            self.assertGreater(len(xs), 0)
            return float(xs.min()) * 2.0, float(xs.max()) * 2.0, float(ys.max() + 920) * 2.0

        for pm in ("storybook", "theatrical_anime"):
            b0 = _foot_bbox(
                ch.Figure(f"r0_{pm}", proportion_mode=pm, leg_L_foot=(340, 1850), leg_R_foot=(740, 1850), squash_y=1.0)
            )
            for sy in (0.85, 1.15):
                bs = _foot_bbox(
                    ch.Figure(f"rs_{pm}_{sy}", proportion_mode=pm, leg_L_foot=(340, 1850), leg_R_foot=(740, 1850), squash_y=sy)
                )
                self.assertLess(abs(bs[0] - b0[0]), 1.0, f"Left foot pixel edge drifted ({pm}, sy={sy})")
                self.assertLess(abs(bs[1] - b0[1]), 1.0, f"Right foot pixel edge drifted ({pm}, sy={sy})")
                self.assertLess(abs(bs[2] - b0[2]), 1.0, f"Foot sole pixel y drifted ({pm}, sy={sy})")

    def test_third_eye_socket_all_views_and_modes(self):
        for pm in ("storybook", "theatrical_anime"):
            s_front = ch.Figure(f"te_f_{pm}", view="front", proportion_mode=pm).get_world_sockets()
            s_back = ch.Figure(f"te_b_{pm}", view="back", proportion_mode=pm).get_world_sockets()
            s_tq_r = ch.Figure(f"te_tqr_{pm}", view="three_quarter", facing=1, proportion_mode=pm).get_world_sockets()
            s_tq_l = ch.Figure(f"te_tql_{pm}", view="three_quarter", facing=-1, proportion_mode=pm).get_world_sockets()
            s_side_r = ch.Figure(f"te_sr_{pm}", view="side", facing=1, proportion_mode=pm).get_world_sockets()
            s_side_l = ch.Figure(f"te_sl_{pm}", view="side", facing=-1, proportion_mode=pm).get_world_sockets()

            for socks in (s_front, s_back, s_tq_r, s_tq_l, s_side_r, s_side_l):
                self.assertIn("third_eye", socks)
                te = socks["third_eye"]
                cr = socks["crown"]
                hc = socks["head_center"]
                # Forehead vertical midpoint between crown and head_center
                self.assertAlmostEqual(te[1], 0.5 * (cr[1] + hc[1]), delta=0.2)

            # Centered in front & back
            self.assertAlmostEqual(s_front["third_eye"][0], 540.0, delta=0.1)
            self.assertAlmostEqual(s_back["third_eye"][0], 540.0, delta=0.1)

            # Shifted forward in 3/4 and further forward in side (matching facing sign)
            self.assertGreater(s_tq_r["third_eye"][0], s_tq_r["head_center"][0])
            self.assertGreater(s_side_r["third_eye"][0], s_tq_r["third_eye"][0])
            self.assertLess(s_tq_l["third_eye"][0], s_tq_l["head_center"][0])
            self.assertLess(s_side_l["third_eye"][0], s_tq_l["third_eye"][0])

            # Respects place(px, py, ps)
            fig_p = ch.Figure(f"te_p_{pm}", view="front", proportion_mode=pm).place(300.0, 500.0, 0.5)
            sp = fig_p.get_world_sockets()
            self.assertAlmostEqual(sp["third_eye"][0], 300.0, delta=0.2)
            self.assertAlmostEqual(sp["third_eye"][1], 0.5 * (sp["crown"][1] + sp["head_center"][1]), delta=0.2)


if __name__ == "__main__":
    unittest.main()
