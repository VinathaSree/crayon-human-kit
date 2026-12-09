"""P1.4 Tests: Indic Mythology IP Pack Decoupling & Dead File Archival (Kit v118.0.0)."""
from __future__ import annotations

import importlib
from pathlib import Path
import sys
import unittest

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

EXPECTED_CORE_MYTH = [
    "myth_arch_kit",
    "myth_asura",
    "myth_backdrops",
    "myth_battle",
    "myth_beings",
    "myth_cards",
    "myth_cast",
    "myth_court_extra",
    "myth_deva",
    "myth_devi",
    "myth_ds_elements",
    "myth_ds_fight",
    "myth_ds_props",
    "myth_ds_scenes",
    "myth_ds_thrones",
    "myth_ep2",
    "myth_fx_motion",
    "myth_gods",
    "myth_indra",
    "myth_kubera",
    "myth_motion",
    "myth_motion_core",
    "myth_motion_episodes",
    "myth_raktabija",
    "myth_regalia",
    "myth_rk_scenes",
    "myth_shakti",
    "myth_thrones",
    "myth_vahana",
    "mythic_env_impact_fx",
]

EXPECTED_STORY_ASSETS = [
    "animal_head_human_studio",
    "birdseye_temples_cities",
    "daksha_yagna_scenes",
    "ganga_stream_fx",
    "horde_and_goddess_arms_fx",
    "mahabharata_day1_assets",
    "page_transitions_mythology",
    "raktabija_scenes",
    "reclining_sati_and_lying_bodies",
    "saree_kick_drape_fx",
    "shiva_jata_hair_studio",
    "war_crowd_engine",
]

EXPECTED_WEAPONS_VFX = [
    "anime_fx_divine",
    "anime_fx_divine_storms_and_barriers",
    "arrow_chariot_aerial_duel_fx",
    "birdseye_vahana_flight_40_60",
    "celestial_flight",
    "chakra_front_fx",
    "mace_seismic_fx",
    "nagapasha_fx",
    "pushpaka_vimana_fx",
    "shastra_vidya_martial_arts",
    "trident_360_combat",
    "vahana_combat",
    "vahana_motion",
    "vajra_sky_storm_fx",
    "weapon_blunt_vajra",
    "weapon_chakra",
    "weapon_sacred",
]

EXPECTED_ALL_59 = sorted(
    EXPECTED_CORE_MYTH + EXPECTED_STORY_ASSETS + EXPECTED_WEAPONS_VFX
)

ARCHIVED_FILES = [
    ("myth_ds_v25.py", KIT_ROOT / "myth_ds_v25.py"),
    ("weapon_choreography_v37.py", KIT_ROOT / "weapon_choreography_v37.py"),
    ("shiva_ep1_video.py", KIT_ROOT / "examples" / "shiva_ep1_video.py"),
    ("shiva_ep2_mix.py", KIT_ROOT / "examples" / "shiva_ep2_mix.py"),
]


class TestP14PackDecoupling(unittest.TestCase):
    """Verify P1.4 IP pack decoupling, root shims, archival, and end-to-end imports."""

    def test_pack_metadata_and_manifest(self) -> None:
        from packs import indic_mythology as pack

        self.assertEqual(pack.PACK_ID, "indic_mythology")
        self.assertEqual(pack.PACK_VERSION, "118.0.0")
        self.assertEqual(len(pack.PACK_MODULES), 59)
        self.assertEqual(pack.PACK_MODULES, EXPECTED_ALL_59)

        manifest = pack.get_pack_manifest()
        self.assertIsInstance(manifest, dict)
        self.assertEqual(manifest["pack_id"], "indic_mythology")
        self.assertEqual(manifest["pack_version"], "118.0.0")
        self.assertEqual(manifest["module_count"], 59)
        self.assertEqual(manifest["modules"], EXPECTED_ALL_59)
        self.assertTrue(Path(manifest["pack_root"]).is_dir())

        with self.assertRaises(ValueError):
            pack.load_module("nonexistent_module_xyz")

    def test_all_59_modules_exist_in_pack_and_have_root_shims(self) -> None:
        pack_dir = KIT_ROOT / "packs" / "indic_mythology"
        self.assertTrue((KIT_ROOT / "packs" / "__init__.py").is_file())
        self.assertTrue((pack_dir / "__init__.py").is_file())

        for mod_name in EXPECTED_ALL_59:
            pack_file = pack_dir / f"{mod_name}.py"
            shim_file = KIT_ROOT / f"{mod_name}.py"
            self.assertTrue(pack_file.is_file(), f"Missing pack module: {pack_file}")
            self.assertTrue(shim_file.is_file(), f"Missing root shim: {shim_file}")
            shim_text = shim_file.read_text(encoding="utf-8")
            self.assertIn(
                f'packs.indic_mythology.{mod_name}',
                shim_text,
                f"Root shim {shim_file} does not delegate to packs.indic_mythology.{mod_name}",
            )

    def test_module_identity_preserved_for_key_modules(self) -> None:
        import myth_cast
        from packs.indic_mythology import myth_cast as pmc

        import myth_gods
        from packs.indic_mythology import myth_gods as pmg

        import mahabharata_day1_assets
        from packs.indic_mythology import mahabharata_day1_assets as pmd

        import war_crowd_engine
        from packs.indic_mythology import war_crowd_engine as pwce

        import myth_vahana
        from packs.indic_mythology import myth_vahana as pmv

        self.assertIs(myth_cast, pmc)
        self.assertIs(myth_gods, pmg)
        self.assertIs(mahabharata_day1_assets, pmd)
        self.assertIs(war_crowd_engine, pwce)
        self.assertIs(myth_vahana, pmv)

    def test_all_59_modules_import_with_identity_equality(self) -> None:
        from packs import indic_mythology as pack

        for mod_name in pack.PACK_MODULES:
            m_root = importlib.import_module(mod_name)
            m_pack = pack.load_module(mod_name)
            self.assertIs(
                m_root,
                m_pack,
                f"Module identity mismatch between {mod_name} and packs.indic_mythology.{mod_name}",
            )

    def test_archived_orphaned_files_moved_to_legacy_archive(self) -> None:
        archive_dir = KIT_ROOT / "legacy_archive"
        self.assertTrue(archive_dir.is_dir())
        for archived_name, old_path in ARCHIVED_FILES:
            archived_path = archive_dir / archived_name
            self.assertTrue(
                archived_path.is_file(),
                f"Expected archived file at {archived_path}",
            )
            self.assertFalse(
                old_path.exists(),
                f"Archived file should be removed from {old_path}",
            )

    def test_active_version_stamped_files_preserved(self) -> None:
        for fname in ("arm_cuffs_v98.py", "clothes_variety_v98.py", "headwear_library_v98.py"):
            self.assertTrue((KIT_ROOT / fname).is_file(), f"Active file missing: {fname}")
            self.assertFalse((KIT_ROOT / "legacy_archive" / fname).exists())
        self.assertTrue((KIT_ROOT / "packs" / "indic_mythology" / "myth_ep2.py").is_file())
        self.assertTrue((KIT_ROOT / "myth_ep2.py").is_file())
        self.assertFalse((KIT_ROOT / "legacy_archive" / "myth_ep2.py").exists())

    def test_relocated_data_path_lookups_work(self) -> None:
        import daksha_yagna_scenes
        import myth_gods

        rings_gods = myth_gods._load_india_rings()
        rings_daksha = daksha_yagna_scenes._load_india_rings()
        self.assertTrue(len(rings_gods) > 0)
        self.assertTrue(len(rings_daksha) > 0)

    def test_end_to_end_episode_studio_quick_character_and_mahabharata(self) -> None:
        import episode_studio
        import mahabharata_day1_assets
        import puppet_quick_api

        self.assertTrue(hasattr(episode_studio, "EpisodeStudio"))

        svg = puppet_quick_api.quick_character("rama", view="3/4")
        self.assertIsInstance(svg, str)
        self.assertIn("<svg", svg)
        self.assertGreater(len(svg), 1000)

        reg = mahabharata_day1_assets.register_day1_props_and_cast()
        self.assertIsInstance(reg, dict)
        self.assertIn("registered_cast", reg)
        self.assertIn("registered_props", reg)
        self.assertGreater(len(reg["registered_cast"]), 0)
        self.assertGreater(len(reg["registered_props"]), 0)


if __name__ == "__main__":
    unittest.main()
