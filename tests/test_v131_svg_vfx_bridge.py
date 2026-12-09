"""Unit tests for Kit v131.0.0 SVG VFX Overlay Bridge & Restored Legacy FX."""

from __future__ import annotations

import json
import os
import sys
import unittest

import numpy as np

_KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _KIT_ROOT not in sys.path:
    sys.path.insert(0, _KIT_ROOT)

import svg_vfx_overlay_bridge as bridge


class TestV131SvgVfxBridge(unittest.TestCase):
    """Verify restored legacy FX modules, SVG VFX bridge overlays, LRU cache, and page transitions."""

    W = 270
    H = 480

    def setUp(self) -> None:
        bridge.clear_vfx_cache()

    def _assert_valid_overlay(self, token: str, *, phase: float = 0.5, width: int = 270, height: int = 480) -> np.ndarray:
        arr = bridge.render_vfx_overlay_rgba(token, width, height, phase=phase, seed=42)
        self.assertIsNotNone(arr, f"Token '{token}' returned None")
        assert arr is not None
        self.assertEqual(arr.shape, (height, width, 4), f"Unexpected shape for '{token}'")
        self.assertEqual(arr.dtype, np.uint8, f"Unexpected dtype for '{token}'")

        visible_mask = arr[:, :, 3] > 0
        visible_count = int(visible_mask.sum())
        self.assertGreater(visible_count, 20, f"Token '{token}' rendered empty/nearly-empty overlay ({visible_count} px)")

        vis_rgb = arr[:, :, :3][visible_mask]
        self.assertGreaterEqual(
            int(vis_rgb.min()),
            10,
            f"Token '{token}' had pure-black/unsafe RGB pixel < 10: min={int(vis_rgb.min())}",
        )
        self.assertLessEqual(
            int(vis_rgb.max()),
            244,
            f"Token '{token}' had pure-white/unsafe RGB pixel > 244: max={int(vis_rgb.max())}",
        )
        return arr

    def test_01_restored_legacy_fx_modules_and_manifest(self) -> None:
        restored = [
            "fire_fx_studio.py",
            "anime_weather_water_physics.py",
            "anime_nature_wind_physics.py",
            "anime_grounded_shadows_flicker.py",
        ]
        for fname in restored:
            self.assertTrue(os.path.exists(os.path.join(_KIT_ROOT, fname)), f"Missing restored root file: {fname}")
            self.assertFalse(
                os.path.exists(os.path.join(_KIT_ROOT, "legacy_archive", fname)),
                f"File still in legacy_archive/: {fname}",
            )

        manifest_path = os.path.join(_KIT_ROOT, "legacy_archive", "ARCHIVED_ORPHANS_V124.json")
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        archived_names = {entry["file"] for entry in manifest["files"]}
        for fname in restored:
            self.assertNotIn(fname, archived_names, f"{fname} still listed in ARCHIVED_ORPHANS_V124.json")
        self.assertEqual(manifest["archived_count"], len(manifest["files"]))

        # Verify clean top-level imports
        import fire_fx_studio
        import anime_weather_water_physics
        import anime_nature_wind_physics
        import anime_grounded_shadows_flicker

        self.assertGreaterEqual(len(fire_fx_studio.list_fire_styles()), 6)
        self.assertGreaterEqual(len(anime_weather_water_physics.list_weather_presets()), 5)
        self.assertGreaterEqual(len(anime_nature_wind_physics.list_wind_presets()), 5)
        self.assertGreaterEqual(len(anime_grounded_shadows_flicker.SHADOW_LIGHT_PRESETS), 5)

    def test_02_restored_fx_tokens_render_via_bridge(self) -> None:
        for token in ["sacred_fire", "fire_wall", "monsoon_rain", "nature_wind", "fire_flicker_rim"]:
            with self.subTest(token=token):
                self.assertTrue(bridge.is_bridge_vfx_token(token))
                self._assert_valid_overlay(token)

    def test_03_anime_fx_engine_tokens_render_codec_safe(self) -> None:
        tokens = [
            "astra_beam_clash",
            "domain_mandala_expansion",
            "ukiyoe_brushwork_slash",
            "battle_embers",
            "falling_petals",
            "sanctum_god_rays",
            "asura_maya_mist",
            "kaneda_light_trails",
        ]
        for token in tokens:
            with self.subTest(token=token):
                self.assertTrue(bridge.is_bridge_vfx_token(token))
                self._assert_valid_overlay(token)

    def test_04_packs_divine_and_epic_tokens_render_codec_safe(self) -> None:
        tokens = [
            "kavacha_barrier",
            "sky_split_beam",
            "celestial_portal",
            "ganga_jet",
            "nagapasha_bind",
            "vajra_sky_storm",
        ]
        for token in tokens:
            with self.subTest(token=token):
                self.assertTrue(bridge.is_bridge_vfx_token(token))
                self._assert_valid_overlay(token)

    def test_05_ambience_tokens_render_codec_safe(self) -> None:
        tokens = ["yajna_fire", "diya_lamps", "dusk_fireflies"]
        for token in tokens:
            with self.subTest(token=token):
                self.assertTrue(bridge.is_bridge_vfx_token(token))
                self._assert_valid_overlay(token)

    def test_06_lru_cache_hit_and_determinism(self) -> None:
        stats0 = bridge.get_vfx_cache_stats()
        self.assertEqual(stats0["hits"], 0)
        self.assertEqual(stats0["misses"], 0)

        a1 = self._assert_valid_overlay("astra_beam_clash", phase=0.5)
        stats1 = bridge.get_vfx_cache_stats()
        self.assertEqual(stats1["misses"], 1)
        self.assertEqual(stats1["hits"], 0)

        # Identical call and nearby quantized phase both hit cache
        a2 = self._assert_valid_overlay("astra_beam_clash", phase=0.5)
        a3 = self._assert_valid_overlay("astra_beam_clash", phase=0.501)
        stats2 = bridge.get_vfx_cache_stats()
        self.assertEqual(stats2["misses"], 1)
        self.assertEqual(stats2["hits"], 2)
        self.assertTrue(np.array_equal(a1, a2))
        self.assertTrue(np.array_equal(a1, a3))

    def test_07_composite_vfx_overlay_rgb_and_unknown_tokens(self) -> None:
        canvas = np.full((self.H, self.W, 3), 120, dtype=np.uint8)
        before = canvas.copy()
        ok = bridge.composite_vfx_overlay_rgb(canvas, "kavacha_barrier", phase=0.5)
        self.assertTrue(ok)
        self.assertFalse(np.array_equal(canvas, before))
        self.assertGreaterEqual(int(canvas.min()), 10)
        self.assertLessEqual(int(canvas.max()), 244)

        self.assertIsNone(bridge.render_vfx_overlay_rgba("nonexistent_vfx_token_xyz", self.W, self.H))
        self.assertFalse(bridge.composite_vfx_overlay_rgb(canvas, "nonexistent_vfx_token_xyz"))
        self.assertFalse(bridge.is_bridge_vfx_token("nonexistent_vfx_token_xyz"))

    def test_08_public_api_registry_and_depth_layers(self) -> None:
        supported = bridge.list_supported_vfx_tokens()
        self.assertTrue(bridge.NATIVE_PIL_VFX_TOKENS.issubset(supported))
        self.assertGreaterEqual(len(supported), 70)

        self.assertEqual(bridge.get_vfx_depth_layer("sanctum_god_rays"), "bg")
        self.assertEqual(bridge.get_vfx_depth_layer("celestial_portal"), "bg")
        self.assertEqual(bridge.get_vfx_depth_layer("domain_mandala_expansion"), "mid_bg")
        self.assertEqual(bridge.get_vfx_depth_layer("yajna_fire"), "mid_bg")
        self.assertEqual(bridge.get_vfx_depth_layer("astra_beam_clash"), "fg")
        self.assertEqual(bridge.get_vfx_depth_layer("kavacha_barrier"), "fg")

        transitions = bridge.list_supported_transitions()
        self.assertEqual(len(transitions), 11)

    def test_09_page_transitions_codec_safe_blending(self) -> None:
        h, w = 180, 320
        frame_a = np.full((h, w, 3), 50, dtype=np.uint8)
        frame_b = np.full((h, w, 3), 210, dtype=np.uint8)

        modes = [
            "anime_katana_split",
            "petal_curtain_wipe",
            "lotus_iris_bloom",
            "cloud_mist_wipe",
        ]
        for mode in modes:
            with self.subTest(mode=mode):
                out = bridge.composite_page_transition_rgb(mode, frame_a, frame_b, 0.5)
                self.assertIsNotNone(out)
                assert out is not None
                self.assertEqual(out.shape, (h, w, 3))
                self.assertEqual(out.dtype, np.uint8)
                self.assertGreaterEqual(int(out.min()), 10)
                self.assertLessEqual(int(out.max()), 244)
                self.assertFalse(np.array_equal(out, frame_a), f"Transition '{mode}' matched frame_a at t=0.5")
                self.assertFalse(np.array_equal(out, frame_b), f"Transition '{mode}' matched frame_b at t=0.5")

        self.assertIsNone(bridge.composite_page_transition_rgb("unknown_transition_xyz", frame_a, frame_b, 0.5))


if __name__ == "__main__":
    unittest.main()
