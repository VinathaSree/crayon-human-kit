import importlib.util
import unittest

import anime_dsl as dsl
import high_detail_backdrop_router as hdbr
import kit_registry as kr
import puppet_quick_api as pqa


class TestV146Track8RegistryAndDsl(unittest.TestCase):
    """Track 8B: Registry, Backdrops, Canon Aliases & ShotSpec Parity (v146.0.0)."""

    def test_01_backdrop_router_discovery_and_alias_shadowing(self) -> None:
        self.assertEqual(len(hdbr.list_high_detail_presets()), 11)
        all_presets = hdbr.list_all_backdrop_presets()
        self.assertEqual(len(all_presets), 38)

        self.assertEqual(hdbr.resolve_high_detail_preset("ayodhya"), "ayodhya_sarayu_ghats")
        self.assertEqual(hdbr.resolve_high_detail_preset("ganga_ghat"), "ganga_ghat_aarti_dusk")
        self.assertEqual(hdbr.resolve_high_detail_preset("lanka"), "lanka_golden_citadel")

        # Native keys resolve directly without lossy alias shadowing
        for native_key in ("ayodhya_sarayu_ghats", "ganga_ghat_aarti_dusk", "lanka_golden_citadel"):
            self.assertEqual(hdbr.resolve_high_detail_preset(native_key), native_key)
            svg = hdbr.build_high_detail_backdrop_svg(native_key, width=640, height=360)
            self.assertIn("<svg", svg)

    def test_02_kit_registry_backdrop_flagship_precedence(self) -> None:
        fn = kr.get_backdrop("kurukshetra_dusk")
        svg = fn(width=1280, height=720)
        prims = hdbr.count_svg_primitives(svg)
        self.assertGreater(prims, 400, f"Expected flagship kurukshetra_dusk (>400 prims), got {prims}")

    def test_03_kit_registry_characters_views_vahanas_and_zero_dead_modules(self) -> None:
        flat_direct = {
            fn_name
            for _mod, _cat, fn_names in kr._DIRECT_CHARACTER_BUILDERS
            for fn_name in fn_names
        }
        for name in ("chandi", "mahishasura", "mahakali"):
            self.assertIn(name, flat_direct)
            self.assertTrue(callable(kr.get_character(name)))

        self.assertIn("back", kr.SUPPORTED_VIEWS)

        for mount_alias in ("chariot", "war_steed", "shesha", "vimana", "mooshika"):
            self.assertIn(mount_alias, kr._VAHANA_MOUNT_ALIASES)
            self.assertTrue(callable(kr.get_vahana(mount_alias)))

        dead_canon = [
            mod for mod in kr._MODULE_CANONICAL_INDEX
            if importlib.util.find_spec(mod) is None
        ]
        self.assertEqual(dead_canon, [], f"Broken modules in _MODULE_CANONICAL_INDEX: {dead_canon}")

        dead_weapons = [
            mod for mod, _attr, _cat in kr._WEAPON_MODULES
            if importlib.util.find_spec(mod) is None
        ]
        self.assertEqual(dead_weapons, [], f"Broken modules in _WEAPON_MODULES: {dead_weapons}")

    def test_04_puppet_quick_api_hayagriva_and_aliases(self) -> None:
        catalog = pqa._get_canon_catalog()
        self.assertIn("hayagriva", catalog)
        self.assertTrue(callable(catalog["hayagriva"]))
        svg = pqa.quick_character("hayagriva", view="3/4", emotion="serene", width=640, height=480)
        self.assertIn("<svg", svg)

        expected_aliases = {
            "veerabhadra": "virabhadra",
            "bhadrakali": "kali",
            "kamadeva": "kama",
        }
        for alias, target in expected_aliases.items():
            self.assertEqual(pqa._CANON_ALIASES.get(alias), target)
            resolved_name, resolved_fn = pqa._resolve_canon(alias)
            self.assertEqual(resolved_name, target)
            self.assertTrue(callable(resolved_fn))

    def test_05_anime_dsl_shotspec_v144_v145_field_parity(self) -> None:
        origins = {"primary_hand": (420, 310), "weapon_tip": (510, 260)}
        fx_stack = ["divine_aura", "gold_rim"]
        shot = dsl.ShotSpec(
            shot_id="s_v146_parity",
            duration_s=2.0,
            primary_actor=dsl.ActorPlacement(actor_id="rama", xy=(350, 70)),
            secondary_actor=dsl.ActorPlacement(actor_id="lakshmana", xy=(650, 70)),
            vfx_origins=origins,
            head2_yaw_start_deg=-15.0,
            head2_yaw_end_deg=12.5,
            head2_pitch_deg=-5.0,
            actor2_fx_stack=fx_stack,
        )
        scene = dsl.SceneSpec(scene_id="sc_parity", shots=[shot])
        beat = dsl.shot_spec_to_shot_beat(shot, scene)

        self.assertEqual(beat.vfx_origins, origins)
        self.assertEqual(beat.head2_yaw_start_deg, -15.0)
        self.assertEqual(beat.head2_yaw_end_deg, 12.5)
        self.assertEqual(beat.head2_pitch_deg, -5.0)
        self.assertEqual(list(beat.actor2_fx_stack), fx_stack)


if __name__ == "__main__":
    unittest.main()
