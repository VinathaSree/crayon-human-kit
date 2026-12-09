"""v140.0.0 Track 3 Guardrails: Facial Acting, Visemes, Coupled Brow-Lid, and Multi-Speaker Lip-Sync Isolation."""
from __future__ import annotations

import io
import os
import tempfile
import unittest
import wave

import numpy as np
from PIL import Image
import resvg_py

import episode_studio as es
import facial_acting_director as fad
import puppet_quick_api as pqa


def _raster(svg: str, w: int = 360, h: int = 640) -> np.ndarray:
    png = resvg_py.svg_to_bytes(svg, width=w, height=h)
    return np.array(Image.open(io.BytesIO(png)).convert("RGBA"))


def _px_diff(a: np.ndarray, b: np.ndarray) -> int:
    return int(np.sum(np.any(a != b, axis=-1)))


class TestTrack3FacialActingGuardrails(unittest.TestCase):
    def test_quick_character_facial_acting_raster_diffs(self):
        actors = (
            "krishna",
            "kali",
            "narasimha",
            "rama",
            "shiva",
            "durga",
            "rishi",
            "marut",
            "gandharva",
            "apsara",
            "chauri",
        )
        for name in actors:
            with self.subTest(actor=name):
                base = _raster(pqa.quick_character(name))
                vis = _raster(pqa.quick_character(name, viseme="ah"))
                bl = _raster(pqa.quick_character(name, blink=1.0))
                ec = _raster(pqa.quick_character(name, eyes="closed"))
                med = _raster(pqa.quick_character(name, expression="meditative"))
                blid = _raster(
                    pqa.quick_character(
                        name,
                        brow_dy=-4.0,
                        lid=0.7,
                        lid_slope_deg=12.0,
                        lower_lid_push=0.4,
                    )
                )
                self.assertGreater(_px_diff(base, vis), 0, f"{name} viseme='ah' had 0 px diff")
                self.assertGreater(_px_diff(base, bl), 0, f"{name} blink=1.0 had 0 px diff")
                self.assertGreater(_px_diff(base, ec), 0, f"{name} eyes='closed' had 0 px diff")
                self.assertGreater(_px_diff(base, med), 0, f"{name} expression='meditative' had 0 px diff")
                self.assertGreater(_px_diff(base, blid), 0, f"{name} coupled brow_lid had 0 px diff")

    def test_multi_speaker_lipsync_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav_p = os.path.join(tmp, "speech.wav")
            sr = 16000
            t = np.linspace(0, 0.5, sr // 2, endpoint=False)
            sig = (np.sin(2 * np.pi * 220 * t) * 20000).astype(np.int16)
            with wave.open(wav_p, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(sig.tobytes())

            tr = fad.build_lipsync_track(wav_p, fps=12)
            sh_s1 = es.ShotBeat(
                shot_id="s1",
                duration_s=0.25,
                actor="krishna",
                clip="living_breathing_idle",
                actor2="rama",
                clip2="living_breathing_idle",
                speaking=True,
                speaking2=False,
            )
            sh_s2 = es.ShotBeat(
                shot_id="s2",
                duration_s=0.25,
                actor="krishna",
                clip="living_breathing_idle",
                actor2="rama",
                clip2="living_breathing_idle",
                speaking=False,
                speaking2=True,
            )
            r1_t1, r1_t2, can1_1, can1_2 = es._resolve_shot_lipsync_tracks(sh_s1, tr, None)
            self.assertTrue(can1_1 and not can1_2)
            self.assertGreater(len(r1_t1), 0)
            self.assertEqual(len(r1_t2), 0)

            r2_t1, r2_t2, can2_1, can2_2 = es._resolve_shot_lipsync_tracks(sh_s2, tr, None)
            self.assertTrue(not can2_1 and can2_2)
            self.assertEqual(len(r2_t1), 0)
            self.assertGreater(len(r2_t2), 0)


if __name__ == "__main__":
    unittest.main()
