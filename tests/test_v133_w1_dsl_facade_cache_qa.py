#!/usr/bin/env python3
"""
Kit v133.0.0 Wave 1 Builder 5 Strict Verification Suite:
DSL, Facade, Cache, QA & Canon Resolution Deep Fixes.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import agent_facade
import anime_dsl
import autonomous_qa_repair
import content_cache
import kit_version
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import shinchan_style_guardian as ssg


class TestV133Wave1DslFacadeCacheQa(unittest.TestCase):
    """Strict verification for Kit v133.0.0 Wave 1 Builder 5 fixes."""

    # 1. Zero cache poisoning on failed shot_render()
    def test_01_shot_render_failure_no_cache_poisoning(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bad_spec = {"shot_id": "bad_shot", "duration_s": 1.0}
            res1 = agent_facade.shot_render("bad_shot", bad_spec, cache_dir=td)
            self.assertFalse(res1["ok"])
            self.assertFalse(res1["cache_hit"])
            self.assertIsNone(res1["media_path"])
            self.assertTrue(res1.get("error"))

            # Verify nothing was written into ShotContentCache
            cache_obj = content_cache.ShotContentCache(td)
            self.assertIsNone(cache_obj.get("shot_render", res1["cache_key"]))

            # Second identical call MUST also fail cleanly with cache_hit=False
            res2 = agent_facade.shot_render("bad_shot", bad_spec, cache_dir=td)
            self.assertFalse(res2["ok"])
            self.assertFalse(res2["cache_hit"])
            self.assertIsNone(res2["media_path"])
            self.assertTrue(res2.get("error"))

    def test_01b_shot_render_studio_exception_no_cache_poisoning(self) -> None:
        valid_spec = {
            "shot_id": "boom_shot",
            "duration_s": 1.0,
            "primary_actor": {"actor_id": "arjuna"},
        }
        with tempfile.TemporaryDirectory() as td:
            with mock.patch("episode_studio.EpisodeStudio.render_episode", side_effect=RuntimeError("boom")):
                res1 = agent_facade.shot_render("boom_shot", valid_spec, cache_dir=td)
                self.assertFalse(res1["ok"])
                self.assertFalse(res1["cache_hit"])
                self.assertIsNone(res1["media_path"])
                self.assertIn("boom", res1.get("error", ""))

                res2 = agent_facade.shot_render("boom_shot", valid_spec, cache_dir=td)
                self.assertFalse(res2["ok"])
                self.assertFalse(res2["cache_hit"])
                self.assertIsNone(res2["media_path"])

    # 2. Unified shot_patch() <-> shot_render() cache key & invalidation
    def test_02_shot_patch_cache_key_matches_shot_render_and_invalidates(self) -> None:
        shot_spec = {
            "shot_id": "sh_sync_01",
            "duration_s": 1.5,
            "primary_actor": {"actor_id": "arjuna", "xy": [350.0, 70.0]},
            "camera": {"framing": "MS", "view": "3/4", "zoom_end": 1.08},
        }
        scene_spec = {"scene_id": "sc_sync_01", "env_preset": "kurukshetra_warfield"}
        res_tuple = (640, 360)
        fps_val = 12
        mode_val = "legacy_resvg"

        with tempfile.TemporaryDirectory() as td:
            dry = agent_facade.shot_render(
                "sh_sync_01",
                shot_spec,
                scene_spec=scene_spec,
                mode=mode_val,
                cache_dir=td,
                dry_run=True,
                resolution=res_tuple,
                fps=fps_val,
            )
            self.assertTrue(dry["ok"])
            render_key = dry["cache_key"]

            # Seed cache entry under exact render_key
            cache_obj = content_cache.ShotContentCache(td)
            dummy_mp4 = Path(td) / "seed.mp4"
            dummy_mp4.write_bytes(b"fake_mp4_payload")
            cache_obj.put("shot_render", render_key, dummy_mp4, meta={"shot_id": "sh_sync_01"})
            self.assertIsNotNone(cache_obj.get("shot_render", render_key))

            patch_res = agent_facade.shot_patch(
                "sh_sync_01",
                shot_spec,
                [{"op": "replace", "path": "/camera/zoom_end", "value": 1.15}],
                scene_spec=scene_spec,
                cache_dir=td,
                mode=mode_val,
                resolution=res_tuple,
                fps=fps_val,
            )
            self.assertTrue(patch_res["ok"])
            self.assertEqual(patch_res["old_cache_key"], render_key)
            self.assertTrue(patch_res["cache_changed"])
            self.assertNotEqual(patch_res["new_cache_key"], render_key)
            self.assertTrue(len(patch_res["invalidated_files"]) >= 1)
            self.assertIsNone(cache_obj.get("shot_render", render_key))

    # 3. Dynamic KIT_VERSION SSOT across modules & autonomous_qa_repair cache key alignment
    def test_03_dynamic_kit_version_alignment(self) -> None:
        self.assertEqual(pvr.KIT_VERSION, kit_version.KIT_VERSION)
        self.assertEqual(agent_facade.KIT_VERSION, kit_version.KIT_VERSION)
        self.assertEqual(autonomous_qa_repair.KIT_VERSION, kit_version.KIT_VERSION)

        # Verify autonomous_qa_repair._compute_cache_key matches agent_facade._compute_shot_cache_key
        spec = {"shot_id": "sh_ver", "duration_s": 1.0, "primary_actor": {"actor_id": "shiva"}}
        scene = {"scene_id": "sc_ver"}
        af_key, _ = agent_facade._compute_shot_cache_key("sh_ver", spec, scene)
        qa_key = autonomous_qa_repair._compute_cache_key("sh_ver", spec, scene)
        self.assertEqual(qa_key, af_key)

        # Verify fallback compute_cache_key uses dynamic kit_v{KIT_VERSION}
        with mock.patch("content_cache.compute_shot_cache_key", return_value="abcdef0123456789") as m_ck:
            autonomous_qa_repair._fallback_compute_cache_key("sh_ver", spec, scene)
            m_ck.assert_called_once()
            self.assertEqual(
                m_ck.call_args.kwargs["renderer_version"],
                f"kit_v{kit_version.KIT_VERSION}",
            )

    # 4. parallel_vector_renderer forward keys, distinct cache keys, and _SOCK_MEM_CACHE reset/scoping
    def test_04_pvr_cache_keys_and_sock_mem_cache(self) -> None:
        for req_key in ("lid_slope_deg", "lower_lid_push", "glabella_tension", "lighting_preset"):
            self.assertIn(req_key, pvr._WORKER_FORWARD_KEYS)

        base_spec = {
            "actor": "arjuna",
            "view": "3/4",
            "emotion": "determined",
            "width": 540,
            "height": 540,
        }
        base_key = pvr.compute_frame_cache_key(base_spec)

        k_lid1 = pvr.compute_frame_cache_key({**base_spec, "lid_slope_deg": -8.0})
        k_lid2 = pvr.compute_frame_cache_key({**base_spec, "lid_slope_deg": 12.0})
        self.assertEqual(len({base_key, k_lid1, k_lid2}), 3)

        k_low1 = pvr.compute_frame_cache_key({**base_spec, "lower_lid_push": 0.2})
        k_low2 = pvr.compute_frame_cache_key({**base_spec, "lower_lid_push": 0.7})
        self.assertEqual(len({base_key, k_low1, k_low2}), 3)

        k_glab1 = pvr.compute_frame_cache_key({**base_spec, "glabella_tension": 0.1})
        k_glab2 = pvr.compute_frame_cache_key({**base_spec, "glabella_tension": 0.9})
        self.assertEqual(len({base_key, k_glab1, k_glab2}), 3)

        k_light1 = pvr.compute_frame_cache_key({**base_spec, "lighting_preset": "sunset_rim"})
        k_light2 = pvr.compute_frame_cache_key({**base_spec, "lighting_preset": "moonlit_cool"})
        self.assertEqual(len({base_key, k_light1, k_light2}), 3)

        # Verify _SOCK_MEM_CACHE is keyed by (cache_dir, key) and cleared by reset_frame_cache_stats(clear_memory=True)
        with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
            pvr.reset_frame_cache_stats(clear_memory=True)
            self.assertEqual(len(pvr._SOCK_MEM_CACHE), 0)

            pvr._sock_cache_put("same_key", {"hand_R": (10.0, 20.0)}, td1)
            pvr._sock_cache_put("same_key", {"hand_R": (99.0, 88.0)}, td2)
            self.assertEqual(len(pvr._SOCK_MEM_CACHE), 2)
            self.assertIn((os.path.abspath(td1), "same_key"), pvr._SOCK_MEM_CACHE)
            self.assertIn((os.path.abspath(td2), "same_key"), pvr._SOCK_MEM_CACHE)
            self.assertEqual(pvr._sock_cache_get("same_key", td1)["hand_R"], (10.0, 20.0))
            self.assertEqual(pvr._sock_cache_get("same_key", td2)["hand_R"], (99.0, 88.0))

            pvr.reset_frame_cache_stats(clear_memory=True)
            self.assertEqual(len(pvr._SOCK_MEM_CACHE), 0)

    # 5. theatrical_anime palette clipping threshold alignment (<= 5.0% per channel)
    def test_05_theatrical_anime_threshold_alignment(self) -> None:
        # 200x200 = 40,000 pixels; 1.2% = 480 pixels pure black + 480 pixels pure white
        arr = np.full((200, 200, 3), [120, 95, 78], dtype=np.uint8)
        flat = arr.reshape(-1, 3)
        flat[:480] = [0, 0, 0]        # exactly 1.2% pure black
        flat[480:960] = [255, 255, 255]  # exactly 1.2% pure white

        with tempfile.TemporaryDirectory() as td:
            png_path = Path(td) / "theatrical_1p2_each.png"
            Image.fromarray(arr, mode="RGB").save(png_path, format="PNG")

            ssg_res = ssg.audit_png_shinchan_style(str(png_path), profile="theatrical_anime")
            qa_res = autonomous_qa_repair.run_tier1_qa(png_path, style_profile="theatrical_anime")

            self.assertTrue(ssg_res["passed"], f"SSG failed unexpectedly: {ssg_res}")
            self.assertTrue(qa_res["passed"], f"QA failed unexpectedly: {qa_res}")
            self.assertEqual(qa_res["defects"], [])

            # Sanity check: >5.0% in a single channel MUST fail QA
            arr_bad = np.full((200, 200, 3), [120, 95, 78], dtype=np.uint8)
            arr_bad.reshape(-1, 3)[:2400] = [0, 0, 0]  # 6.0% pure black
            bad_png = Path(td) / "theatrical_6p0_black.png"
            Image.fromarray(arr_bad, mode="RGB").save(bad_png, format="PNG")
            qa_bad = autonomous_qa_repair.run_tier1_qa(bad_png, style_profile="theatrical_anime")
            self.assertFalse(qa_bad["passed"])
            self.assertIn("PALETTE_CLIPPING_DETECTED", [d["code"] for d in qa_bad["defects"]])

    # 6. puppet_quick_api._resolve_canon("indrajit") & "meghnad"
    def test_06_resolve_canon_indrajit_and_meghnad(self) -> None:
        # Clear cached catalog to ensure fresh resolution works
        pqa._CANON_CATALOG_CACHE = None
        name_ind, fn_ind = pqa._resolve_canon("indrajit")
        self.assertNotEqual(name_ind, "indrani")
        self.assertEqual(name_ind, "indrajit")
        self.assertTrue(callable(fn_ind))

        name_meg, fn_meg = pqa._resolve_canon("meghnad")
        self.assertNotEqual(name_meg, "indrani")
        self.assertEqual(name_meg, "indrajit")
        self.assertTrue(callable(fn_meg))

        # Must render cleanly to a non-empty SVG
        svg = pqa.quick_character("indrajit", width=256, height=256)
        self.assertTrue(svg.strip().startswith("<svg"))
        self.assertGreater(len(svg), 1000)

    # 7. anime_dsl ShotSpec -> ShotBeat forwarding of new & Wave-2-ready fields
    def test_07_anime_dsl_shot_spec_forwarding(self) -> None:
        scene = anime_dsl.SceneSpec(scene_id="sc_dsl_01", costumes={"arjuna": "royal_armour"})
        shot = anime_dsl.ShotSpec(
            shot_id="sh_dsl_01",
            duration_s=2.0,
            cadence="1s",
            primary_actor=anime_dsl.ActorPlacement(actor_id="arjuna"),
            secondary_actor=anime_dsl.ActorPlacement(actor_id="karna"),
            beats=[anime_dsl.BeatKeyframe(t_s=0.0, pose_clip="idle", emotion="fierce", mouth_viseme="AA")],
            speaking2=True,
            allow_airborne=True,
            actor_size=620,
            palette_safe_clamp=False,
            audio_gain_db=-1.5,
            costume="kurukshetra_kavacha",
        )
        beat = anime_dsl.shot_spec_to_shot_beat(shot, scene)
        self.assertTrue(beat.speaking2)
        self.assertTrue(beat.allow_airborne)
        self.assertEqual(beat.actor_size, 620)

        # Verify Wave-2-ready fields are forwarded when present on ShotBeat.__dataclass_fields__
        @dataclass
        class _ExtendedShotBeat:
            shot_id: str
            duration_s: float
            actor: str
            clip: str
            speaking2: bool = False
            allow_airborne: bool | None = None
            actor_size: int = 580
            cadence: object = "2s"
            palette_safe_clamp: bool = True
            audio_gain_db: float = 0.0
            costume: str | None = None
            mouth_viseme: str | None = None

        with mock.patch("episode_studio.ShotBeat", _ExtendedShotBeat):
            ext_beat = anime_dsl.shot_spec_to_shot_beat(shot, scene)
            self.assertEqual(ext_beat.cadence, "1s")
            self.assertFalse(ext_beat.palette_safe_clamp)
            self.assertAlmostEqual(ext_beat.audio_gain_db, -1.5)
            self.assertEqual(ext_beat.costume, "kurukshetra_kavacha")
            self.assertEqual(ext_beat.mouth_viseme, "AA")


if __name__ == "__main__":
    unittest.main(verbosity=2)
