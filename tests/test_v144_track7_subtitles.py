#!/usr/bin/env python3
"""Strict libass FFmpeg burn-in verification for Kit v144.0.0 Track 7B:
ASS Subtitle Wrapping, Safe-Zone, Auto-Shrink & Literal Escaping Hardening.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import ass_subtitle_engine as ase  # noqa: E402


ALL_RESOLUTIONS: Tuple[Tuple[int, int], ...] = (
    (1920, 1080),
    (1280, 720),
    (960, 540),
    (1080, 1920),
    (540, 960),
)

LANDSCAPE_RESOLUTIONS: Tuple[Tuple[int, int], ...] = (
    (1920, 1080),
    (1280, 720),
    (960, 540),
)

PORTRAIT_RESOLUTIONS: Tuple[Tuple[int, int], ...] = (
    (1080, 1920),
    (540, 960),
)

# 120+ character unbroken space-less compound words across EN + HI + KN + TA + TE + BN
UNBROKEN_120_SAMPLES: Dict[str, str] = {
    "en": "MahabharataKurukshetraDharmakshetraBrahmastraSuryavanshaRaghukulaAyodhyaDhanurvidyaNarayanaVasudevaChakradhariPratapam123",
    "hi": "श्रीरामचन्द्रजीनेधनुषकीप्रत्यंचाखींचीऔरब्रह्मास्त्रकातेजस्वीप्रहारकरकेअधर्मकाविनाशकियातथासम्पूर्णजगतमेंधर्मकीस्थापनाकीथीयहाँ",
    "kn": "ಶ್ರೀರಾಮಚಂದ್ರನುಧನುಸ್ಸಿನಹಗ್ಗವನ್ನುಎಳೆದುಬ್ರಹ್ಮಾಸ್ತ್ರವನ್ನುಪ್ರಯೋಗಿಸಿಅಧರ್ಮವನ್ನುನಾಶಮಾಡಿದನುಮತ್ತುಸಂಪೂರ್ಣಲೋಕದಲ್ಲಿಧರ್ಮವನ್ನುಸ್ಥಾಪಿಸಿದನು",
    "ta": "ஸ்ரீராமச்சந்திரன்வில்லின்நாணைஇழுத்துபிரம்மாஸ்திரத்தைஏவிஅதர்மத்தைஅழித்துஅனைத்துஉலகங்களிலும்தர்மத்தைநிலைநாட்டினார்என்றுபுராணம்கூறுகிறது",
    "te": "శ్రీరామచంద్రుడుధనుస్సునారినిలాగిబ్రహ్మాస్త్రాన్నిప్రయోగించిఅధర్మాన్నినాశనం చేసిలోకమంతటాధర్మాన్నిస్థాపించాడుఅనిపురాణాలుచెబుతున్నాయి".replace(" ", ""),
    "bn": "শ্রীরামচন্দ্রধনুকেরছিলাটেনেব্রহ্মাস্ত্রনিক্ষেপকরেঅধর্মবিনাশকরলেনএবংসমগ্রজগতেসত্যওধর্মেরপ্রতিষ্ঠাকরলেনবলেমহাকাব্যেবর্ণিতআছে",
}

# Multi-line (3–4 line) dialogues across EN + HI + KN + TA + TE + BN
FOUR_LINE_DIALOGUES: Dict[str, str] = {
    "en": (
        "Across the golden plains of Kurukshetra, the great chariot rolled forward with thunderous speed. "
        "Every warrior watched in awe as the radiant bow lifted toward the darkening sky above the battlefield."
    ),
    "hi": (
        "कुरुक्षेत्र के स्वर्णिम मैदान में महाबली रथ गर्जना के साथ आगे बढ़ा। "
        "सभी योद्धाओं ने विस्मय से देखा जब तेजस्वी धनुष की प्रत्यंचा आकाश की ओर तनी और दिव्य अस्त्र प्रज्वलित हुआ।"
    ),
    "kn": (
        "ಕುರುಕ್ಷೇತ್ರದ ಸುವರ್ಣ ಮೈದಾನದಲ್ಲಿ ಮಹಾರಥವು ಗರ್ಜನೆಯೊಂದಿಗೆ ಮುಂದೆ ಸಾಗಿತು. "
        "ತೇಜಸ್ವಿ ಧನುಸ್ಸಿನ ಹಗ್ಗವನ್ನು ಎಳೆದಾಗ ಆಕಾಶದ ತುಂಬ ದಿವ್ಯ ಬೆಳಕು ಹರಡಿ ಎಲ್ಲ ಯೋಧರು ಬೆರಗಾಗಿ ನೋಡಿದರು."
    ),
    "ta": (
        "குருக்ஷேத்திரத்தின் பொன்மயமான போர்க்களத்தில் பேரொலியுடன் ரதம் முன்னேறியது. "
        "ஒளிவீசும் வில்லின் நாணை இழுத்தபோது வானம் முழுவதும் தெய்வீக ஒளி பரவி வீரர்கள் வியந்து பார்த்தனர்."
    ),
    "te": (
        "కురుక్షేత్రపు బంగారు మైదానంలో మహారథం గర్జనతో ముందుకు దూసుకెళ్లింది. "
        "తేజోవంతమైన ధనుస్సు నారిని లాగినప్పుడు ఆకాశమంతా దివ్య కాంతి వ్యాపించి యోధులంతా ఆశ్చర్యపోయారు."
    ),
    "bn": (
        "কুরুক্ষেত্রের স্বর্ণময় প্রান্তরে বজ্রগর্জনে মহারথ এগিয়ে চলল। "
        "তেজস্বী ধনুকের ছিলা টানতেই আকাশ জুড়ে দিব্য জ্যোতি ছড়িয়ে পড়ল এবং সকল যোদ্ধা বিস্ময়ে তাকিয়ে রইলেন।"
    ),
}

# Portrait descender-heavy cues (especially Telugu, Kannada, Tamil, Malayalam, Hindi, Bengali, English)
PORTRAIT_SAFEZONE_CUES: Dict[str, str] = {
    "en": "Sri Rama unleashes the radiant Brahmastra across Lanka",
    "hi": "श्रीराम ब्रह्मास्त्र का तेजस्वी प्रहार करते हैं",
    "kn": "ಶ್ರೀರಾಮನು ಬ್ರಹ್ಮಾಸ್ತ್ರವನ್ನು ಪ್ರಯೋಗಿಸಿದನು",
    "ta": "ஸ்ரீராமர் பிரம்மாஸ்திரத்தை ஏவினார்",
    "te": "శ్రీరాముడు బ్రహ్మాస్త్రాన్ని ప్రయోగించాడు — ధర్మము జయించును",
    "bn": "শ্রীরাম ধনুকের ছিলা টেনে ব্রহ্মাস্ত্র নিক্ষেপ করলেন",
    "ml": "ശ്രീരാമൻ വില്ലിന്റെ ഞാൺ വലിച്ചു ബ്രഹ്മാസ്ത്രം പ്രയോഗിച്ചു",
}

_COMBINING_CATS = frozenset(("Mn", "Mc", "Me"))
_JOINERS = frozenset(("\u200c", "\u200d"))


def _burn_and_audit(
    tmp_dir: Path,
    tag: str,
    text: str,
    width: int,
    height: int,
) -> Dict[str, object]:
    """Write ASS, burn onto a codec-safe warm parchment frame via libass, and measure."""
    base_rgb = (232, 222, 200)  # strictly inside [10, 244]
    base_png = tmp_dir / f"base_{width}x{height}.png"
    if not base_png.exists():
        Image.new("RGB", (width, height), base_rgb).save(base_png)
    base_arr = np.asarray(Image.open(base_png).convert("RGB"), dtype=np.int16)

    ass_path = tmp_dir / f"{tag}_{width}x{height}.ass"
    out_png = tmp_dir / f"{tag}_{width}x{height}.png"
    ase.write_ass_subtitles([(0.0, 3.0, text)], ass_path, width=width, height=height)

    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(base_png),
            "-vf",
            ase.build_ffmpeg_ass_filter(ass_path),
            "-frames:v",
            "1",
            str(out_png),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise AssertionError(f"FFmpeg libass burn-in failed for {tag} at {width}x{height}: {proc.stderr}")

    out_arr_u8 = np.asarray(Image.open(out_png).convert("RGB"), dtype=np.uint8)
    out_arr = out_arr_u8.astype(np.int16)
    diff = np.abs(out_arr - base_arr).max(axis=-1)
    ys, xs = np.where(diff > 4)
    if ys.size == 0:
        raise AssertionError(f"No subtitle pixels rendered for {tag} at {width}x{height}")

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    edge_l = int((diff[:, 0] > 4).sum())
    edge_r = int((diff[:, -1] > 4).sum())

    return {
        "y0": y0,
        "y1": y1,
        "x0": x0,
        "x1": x1,
        "bh": y1 - y0 + 1,
        "bw": x1 - x0 + 1,
        "edgeLR": (edge_l, edge_r),
        "min_rgb": int(out_arr_u8.min()),
        "max_rgb": int(out_arr_u8.max()),
        "ass_text": ass_path.read_text(encoding="utf-8"),
    }


class TestV144Track7Subtitles(unittest.TestCase):
    """Comprehensive Track 7B ASS subtitle hardening verification via real libass."""

    def test_1_grapheme_safe_hard_break_unit(self) -> None:
        """Unbroken 120+ char words wrap <= max_chars without splitting matras/viramas."""
        for lang, word in UNBROKEN_120_SAMPLES.items():
            self.assertGreaterEqual(len(word), 120, f"{lang} sample should be >= 120 chars")
            for max_chars in (24, 44):
                wrapped = ase.wrap_subtitle_text(word, max_chars_per_line=max_chars)
                chunks = wrapped.split(r"\N")
                self.assertGreater(len(chunks), 1, f"{lang} did not break at max_chars={max_chars}")
                for idx, chunk in enumerate(chunks):
                    self.assertLessEqual(
                        len(chunk),
                        max_chars,
                        f"{lang} chunk {idx} exceeded max_chars={max_chars}: len={len(chunk)}",
                    )
                    first_ch = chunk[0]
                    self.assertNotIn(
                        unicodedata.category(first_ch),
                        _COMBINING_CATS,
                        f"{lang} chunk {idx} starts with combining mark U+{ord(first_ch):04X}",
                    )
                    self.assertNotIn(
                        first_ch,
                        _JOINERS,
                        f"{lang} chunk {idx} starts with joiner U+{ord(first_ch):04X}",
                    )
                    if idx > 0:
                        prev_last = chunks[idx - 1][-1]
                        self.assertNotEqual(
                            unicodedata.combining(prev_last),
                            9,
                            f"{lang} split immediately after virama/halant between chunks {idx - 1} and {idx}",
                        )
                # Concatenating chunks must exactly recover the original unbroken word.
                self.assertEqual("".join(chunks), word, f"{lang} lost characters during hard-break")

    def test_2_unbroken_120_char_words_libass_all_resolutions(self) -> None:
        """120-char space-less words across EN/HI/KN/TA/TE/BN burn with edgeLR==(0,0), bh<=0.16H, gamut [10,244]."""
        with tempfile.TemporaryDirectory(prefix="v144_t7_unbroken_") as tmp:
            tmp_dir = Path(tmp)
            for w, h in ALL_RESOLUTIONS:
                is_portrait = h > w
                for lang, word in UNBROKEN_120_SAMPLES.items():
                    with self.subTest(res=f"{w}x{h}", lang=lang):
                        m = _burn_and_audit(tmp_dir, f"unbroken_{lang}", word, w, h)
                        self.assertEqual(
                            m["edgeLR"],
                            (0, 0),
                            f"{w}x{h} {lang} clipped edges: edgeLR={m['edgeLR']}",
                        )
                        self.assertLessEqual(
                            m["bh"],
                            0.16 * h,
                            f"{w}x{h} {lang} bh={m['bh']} > 0.16*H ({0.16 * h:.1f})",
                        )
                        if is_portrait:
                            self.assertLessEqual(
                                m["y1"],
                                0.78 * h,
                                f"{w}x{h} {lang} portrait y1={m['y1']} > 0.78*H ({0.78 * h:.1f})",
                            )
                        self.assertGreaterEqual(m["min_rgb"], 10, f"{w}x{h} {lang} below gamut floor 10")
                        self.assertLessEqual(m["max_rgb"], 244, f"{w}x{h} {lang} above gamut ceiling 244")

    def test_3_portrait_bottom_safe_zone_all_indic_scripts(self) -> None:
        """Every Indic script (incl. Telugu/Kannada/Tamil/Malayalam) stays y1 <= 0.78*H in portrait."""
        with tempfile.TemporaryDirectory(prefix="v144_t7_portrait_") as tmp:
            tmp_dir = Path(tmp)
            for w, h in PORTRAIT_RESOLUTIONS:
                for lang, text in PORTRAIT_SAFEZONE_CUES.items():
                    with self.subTest(res=f"{w}x{h}", lang=lang):
                        m = _burn_and_audit(tmp_dir, f"portrait_{lang}", text, w, h)
                        self.assertLessEqual(
                            m["y1"],
                            0.78 * h,
                            f"{w}x{h} {lang}: y1={m['y1']} ({m['y1'] / h:.4f}*H) > 0.78*H",
                        )
                        self.assertLessEqual(
                            m["bh"],
                            0.16 * h,
                            f"{w}x{h} {lang}: bh={m['bh']} > 0.16*H",
                        )
                        self.assertEqual(m["edgeLR"], (0, 0), f"{w}x{h} {lang}: edgeLR={m['edgeLR']}")
                        self.assertGreaterEqual(m["min_rgb"], 10)
                        self.assertLessEqual(m["max_rgb"], 244)

    def test_4_auto_shrink_3_and_4_line_captions_landscape_and_portrait(self) -> None:
        """3-line and 4-line captions auto-shrink to satisfy bh <= 0.16*H and edgeLR == (0,0)."""
        with tempfile.TemporaryDirectory(prefix="v144_t7_multiline_") as tmp:
            tmp_dir = Path(tmp)
            for w, h in ALL_RESOLUTIONS:
                is_portrait = h > w
                for lang, text in FOUR_LINE_DIALOGUES.items():
                    with self.subTest(res=f"{w}x{h}", lang=lang):
                        m = _burn_and_audit(tmp_dir, f"multi_{lang}", text, w, h)
                        self.assertLessEqual(
                            m["bh"],
                            0.16 * h,
                            f"{w}x{h} {lang} 4-line bh={m['bh']} ({m['bh'] / h:.4f}*H) > 0.16*H",
                        )
                        self.assertEqual(
                            m["edgeLR"],
                            (0, 0),
                            f"{w}x{h} {lang} 4-line clipped edges: edgeLR={m['edgeLR']}",
                        )
                        if is_portrait:
                            self.assertLessEqual(
                                m["y1"],
                                0.78 * h,
                                f"{w}x{h} {lang} portrait 4-line y1={m['y1']} > 0.78*H",
                            )
                        self.assertGreaterEqual(m["min_rgb"], 10)
                        self.assertLessEqual(m["max_rgb"], 244)

            # Also verify explicit 3-line and 4-line newline-separated cues in 1280x720 landscape.
            explicit_3line = "Line one of the epic narration\nLine two continues the legend\nLine three concludes the verse"
            explicit_4line = explicit_3line + "\nLine four adds final wisdom"
            for label, txt in (("explicit_3line", explicit_3line), ("explicit_4line", explicit_4line)):
                m = _burn_and_audit(tmp_dir, label, txt, 1280, 720)
                self.assertIn(r"{\fs", m["ass_text"], f"{label} should apply per-cue \\fs shrink override")
                self.assertLessEqual(m["bh"], 0.16 * 720, f"{label} bh={m['bh']} > 0.16*720")
                self.assertEqual(m["edgeLR"], (0, 0))
                self.assertGreaterEqual(m["min_rgb"], 10)
                self.assertLessEqual(m["max_rgb"], 244)

    def test_5_literal_backslash_and_override_tag_escaping(self) -> None:
        """Literal \\N, \\n, \\h, and {\\fs240} render as a single literal line without breaks or tag injection."""
        with tempfile.TemporaryDirectory(prefix="v144_t7_escape_") as tmp:
            tmp_dir = Path(tmp)
            baseline = _burn_and_audit(tmp_dir, "esc_base", "Hello world test", 1280, 720)
            base_bh = baseline["bh"]

            adversarial_cases = [
                ("lit_bsN", r"Hello \N world"),
                ("lit_bsn", r"Hello \n world"),
                ("lit_bsh", r"Hello \h world"),
                ("lit_fs240", r"Hello {\fs240}BIG"),
                ("lit_combo", r"Path C:\New\name\home {\fs240}{\b1}"),
            ]
            for tag, raw_text in adversarial_cases:
                with self.subTest(case=tag, raw=raw_text):
                    m = _burn_and_audit(tmp_dir, tag, raw_text, 1280, 720)
                    self.assertEqual(
                        m["bh"],
                        base_bh,
                        f"{tag} ({raw_text!r}) altered block height: got bh={m['bh']}, expected single-line {base_bh}",
                    )
                    self.assertEqual(m["edgeLR"], (0, 0))
                    self.assertGreaterEqual(m["min_rgb"], 10)
                    self.assertLessEqual(m["max_rgb"], 244)


if __name__ == "__main__":
    unittest.main()
