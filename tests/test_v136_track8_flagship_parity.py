import ast
from pathlib import Path
import unittest

import high_detail_backdrop_router as hdbr
import kit_registry as kr
import kit_version
import puppet_quick_api as pqa
import packs.indic_mythology.birdseye_temples_cities as btc
import packs.indic_mythology.myth_backdrops as mb

KIT_ROOT = Path(__file__).resolve().parent.parent

APPROVED_CANON_SHADOWS = {
    "narasimha": "packs.indic_mythology.mahabharata_day1_assets",
}


class TestV136Track8FlagshipParity(unittest.TestCase):
    """Permanent Track 8 CI guardrails against split-brain & shadowed flagship assets."""

    def test_01_version_bumped_to_136(self) -> None:
        self.assertGreaterEqual(kit_version.KIT_VERSION_INFO, (136, 0, 0))
        self.assertEqual(kit_version.get_version(), kit_version.KIT_VERSION)

    def test_02_no_unapproved_canon_character_shadows(self) -> None:
        canon_builtin = kr._discover_builtin_characters()
        merged = pqa._get_canon_catalog()
        violations = []
        for name, canon_fn in sorted(canon_builtin.items()):
            active_fn = merged.get(name)
            if active_fn is None:
                continue
            canon_mod = getattr(canon_fn, "__module__", "")
            active_mod = getattr(active_fn, "__module__", "")
            if active_mod != canon_mod and active_mod == "packs.indic_mythology.mahabharata_day1_assets":
                if APPROVED_CANON_SHADOWS.get(name) != active_mod:
                    violations.append(f"{name}: {active_mod} shadows {canon_mod}")
        self.assertEqual(violations, [], f"Unapproved canon character shadows: {violations}")
        # Specifically verify hiranyakashipu is NOT shadowed by day1 wrapper
        self.assertNotEqual(
            getattr(merged["hiranyakashipu"], "__module__", ""),
            "packs.indic_mythology.mahabharata_day1_assets",
        )

    def test_03_register_custom_puppet_actor_blocks_unapproved_shadow(self) -> None:
        def _dummy(**kw):
            return ""

        with self.assertRaises(ValueError):
            pqa.register_custom_puppet_actor("rama", _dummy)

    def test_04_all_flagship_backdrops_discoverable(self) -> None:
        studio_only = hdbr.list_high_detail_presets()
        self.assertEqual(len(studio_only), 11)

        all_presets = set(hdbr.list_all_backdrop_presets())
        self.assertEqual(all_presets, set(hdbr.list_high_detail_presets(include_native=True)))
        missing_mb = sorted(set(mb.ALL.keys()) - all_presets)
        missing_btc = sorted(set(btc.list_sacred_cities()) - all_presets)
        self.assertEqual(missing_mb, [], f"Hidden myth_backdrops: {missing_mb}")
        self.assertEqual(missing_btc, [], f"Hidden sacred cities: {missing_btc}")
        self.assertGreaterEqual(len(all_presets), 38)

    def test_05_creature_router_wired_to_flagship_ratha(self) -> None:
        src = (KIT_ROOT / "creature_vehicle_rig.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        imported = {
            alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)) for alias in node.names
        } | {
            node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module
        }
        self.assertTrue(
            any("war_crowd_engine" in imp for imp in imported),
            "creature_vehicle_rig.py must import war_crowd_engine for flagship Ratha",
        )


if __name__ == "__main__":
    unittest.main()
