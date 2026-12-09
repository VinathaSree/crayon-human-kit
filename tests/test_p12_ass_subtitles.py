"""Unit and FFmpeg/libass render tests for ass_subtitle_engine.py (P1.2)."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import ass_subtitle_engine as ase  # noqa: E402


DEVANAGARI_CONJUNCT_LINE = (
    "क्षत्रिय श्रीराम ने धनुष की प्रत्यंचा खींची — कुरुक्षेत्र काँप उठा!"
)
ENGLISH_LINE = "The warrior Shri Rama drew the bowstring — Kurukshetra trembled!"
VISUAL_CHECK_PNG = Path("/tmp/p12_devanagari_libass_check.png")


class TestAssSubtitleEngine(unittest.TestCase):
    """Tests for 10-script detection, ASS generation, escaping, and libass burn-in."""

    def test_script_detection_core_five_and_all_ten(self) -> None:
        samples = {
            "devanagari": DEVANAGARI_CONJUNCT_LINE,
            "kannada": "ಶ್ರೀರಾಮನು ಧನುಸ್ಸಿನ ಹಗ್ಗವನ್ನು ಎಳೆದನು!",
            "tamil": "ஸ்ரீராமர் வில்லின் நாணை இழுத்தார்!",
            "telugu": "శ్రీరాముడు ధనుస్సు నారిని లాగాడు!",
            "latin": ENGLISH_LINE,
            "malayalam": "ശ്രീരാമൻ വില്ലിന്റെ ഞാൺ വലിച്ചു!",
            "bengali": "শ্রীরাম ধনুকের ছিলা টানলেন!",
            "gujarati": "શ્રીરામે ધનુષ્યની પ્રત્યંચા ખેંચી!",
            "odia": "ଶ୍ରୀରାମ ଧନୁର ଗୁଣ ଟାଣିଲେ!",
            "gurmukhi": "ਸ਼੍ਰੀ ਰਾਮ ਨੇ ਧਨੁਸ਼ ਦੀ ਡੋਰ ਖਿੱਚੀ!",
        }
        for expected_script, text in samples.items():
            with self.subTest(script=expected_script):
                self.assertEqual(ase.detect_script(text), expected_script)
                self.assertIn(expected_script, ase.SCRIPT_FONT_MAP)

    def test_installed_noto_fonts_verified_via_fc_list(self) -> None:
        status = ase.verify_installed_fonts()
        for script, is_installed in status.items():
            with self.subTest(script=script, font=ase.font_for_script(script)):
                self.assertTrue(
                    is_installed,
                    f"Expected font '{ase.font_for_script(script)}' for '{script}' to be installed",
                )

    def test_format_ass_timestamp(self) -> None:
        self.assertEqual(ase.format_ass_timestamp(0.0), "0:00:00.00")
        self.assertEqual(ase.format_ass_timestamp(-2.5), "0:00:00.00")
        self.assertEqual(ase.format_ass_timestamp(5.25), "0:00:05.25")
        self.assertEqual(ase.format_ass_timestamp(59.999), "0:01:00.00")
        self.assertEqual(ase.format_ass_timestamp(3723.04), "1:02:03.04")

    def test_wrap_subtitle_text_preserves_indic_words(self) -> None:
        wrapped = ase.wrap_subtitle_text(DEVANAGARI_CONJUNCT_LINE, max_chars_per_line=32)
        self.assertIn(r"\N", wrapped)
        # Every original word must survive intact (no mid-word or conjunct splits).
        rejoined = wrapped.replace(r"\N", " ")
        self.assertEqual(rejoined.split(), DEVANAGARI_CONJUNCT_LINE.split())

    def test_build_ffmpeg_ass_filter_escaping(self) -> None:
        raw_path = r"/tmp/ep1:dir/ram's_sub\test.ass"
        vf = ase.build_ffmpeg_ass_filter(raw_path, fontsdir="/usr/share/fonts/truetype/noto")
        self.assertIn(r"ep1\:dir", vf)
        self.assertIn(r"ram\'s_sub", vf)
        self.assertIn(r"\\test.ass", vf)
        self.assertTrue(vf.startswith("ass="))
        self.assertIn(":fontsdir=/usr/share/fonts/truetype/noto", vf)

    def test_generate_ass_and_ffmpeg_libass_burnin_palette_audit(self) -> None:
        cues = [
            (0.0, 4.0, DEVANAGARI_CONJUNCT_LINE),
            (4.0, 8.0, ENGLISH_LINE),
        ]

        with tempfile.TemporaryDirectory(prefix="p12_ass_") as tmpdir:
            tmp_path = Path(tmpdir)
            ass_path = tmp_path / "episode_mixed.ass"
            written_path = ase.write_ass_subtitles(
                cues,
                ass_path,
                width=1280,
                height=720,
                font_size=36,
                margin_v=34,
                max_chars_per_line=44,
            )
            self.assertEqual(written_path, ass_path)
            self.assertTrue(ass_path.exists())

            ass_text = ass_path.read_text(encoding="utf-8")
            # Verify per-script styles and warm-crayon palette constants.
            self.assertIn("Style: Sub_devanagari,Noto Sans Devanagari,36,", ass_text)
            self.assertIn("Style: Sub_latin,Noto Sans,36,", ass_text)
            self.assertIn("&H00D6E7EF", ass_text)
            self.assertIn("&H00181F2A", ass_text)
            self.assertIn("&H4010141A", ass_text)
            # Verify mixed-language dialogue routing.
            self.assertIn(",Sub_devanagari,,0,0,0,,", ass_text)
            self.assertIn(",Sub_latin,,0,0,0,,", ass_text)
            # Ensure zero pure black/white ASS color tokens.
            self.assertNotIn("&H00000000", ass_text)
            self.assertNotIn("&H00FFFFFF", ass_text)

            # Create warm parchment 1280x720 base frame (RGB #F4E9D2).
            base_png = tmp_path / "warm_parchment.png"
            out_png = tmp_path / "burned_devanagari.png"
            parchment_rgb = (244, 233, 210)
            Image.new("RGB", (1280, 720), parchment_rgb).save(base_png)

            vf_filter = ase.build_ffmpeg_ass_filter(
                ass_path,
                fontsdir="/usr/share/fonts/truetype/noto",
            )
            cmd = [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(base_png),
                "-vf",
                vf_filter,
                "-frames:v",
                "1",
                str(out_png),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(
                proc.returncode,
                0,
                f"FFmpeg libass burn-in failed: {proc.stderr}",
            )
            self.assertTrue(out_png.exists(), "Burned PNG output was not created")

            # Save visual inspection copy to /tmp/p12_devanagari_libass_check.png.
            shutil.copyfile(out_png, VISUAL_CHECK_PNG)
            self.assertTrue(VISUAL_CHECK_PNG.exists())

            # Inspect pixels: verify dimensions, visible subtitle burn-in,
            # and ZERO pure black (0,0,0) or pure white (255,255,255) pixels.
            with Image.open(out_png) as img:
                rgb_img = img.convert("RGB")
                self.assertEqual(rgb_img.size, (1280, 720))
                arr = np.asarray(rgb_img, dtype=np.uint8)

            pure_black_count = int(np.all(arr == 0, axis=-1).sum())
            pure_white_count = int(np.all(arr == 255, axis=-1).sum())
            self.assertEqual(
                pure_black_count,
                0,
                f"Found {pure_black_count} pure black (0,0,0) pixels",
            )
            self.assertEqual(
                pure_white_count,
                0,
                f"Found {pure_white_count} pure white (255,255,255) pixels",
            )

            # Confirm subtitle actually rendered in the bottom band (below y=560)
            # and did not overwrite the top half of the frame.
            parchment_arr = np.array(parchment_rgb, dtype=np.uint8)
            changed_mask = np.any(arr != parchment_arr, axis=-1)
            bottom_changed = int(changed_mask[560:, :].sum())
            top_changed = int(changed_mask[:400, :].sum())
            self.assertGreater(
                bottom_changed,
                2000,
                "Expected visible subtitle pixels in the bottom band",
            )
            self.assertEqual(
                top_changed,
                0,
                "Subtitle unexpectedly modified pixels in the top 400px",
            )


if __name__ == "__main__":
    unittest.main()
