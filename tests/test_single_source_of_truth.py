#!/usr/bin/env python3
"""
Kit v137.0.0 Permanent CI Regression Guard — Single Source of Truth (SSOT) Parity.

Prevents split-brain registries, legacy character shadowing, stale garment/transition
alias tables, duplicate primitive counters, and silent fallback regressions.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))


class TestSingleSourceOfTruth(unittest.TestCase):
    """Permanent SSOT invariants across kit_registry, puppet_quick_api, backdrops, FX, OTIO & props."""

    def test_01_cold_import_registry_and_pqa_character_parity(self) -> None:
        import kit_registry as kr
        import puppet_quick_api as pqa

        kr_chars = set(kr.list_all_components()["characters"])
        pqa_chars = set(pqa._get_canon_catalog().keys())
        missing_in_kr = sorted(pqa_chars - kr_chars)
        self.assertEqual(
            missing_in_kr,
            [],
            f"Characters in puppet_quick_api missing from kit_registry: {missing_in_kr}",
        )
        self.assertGreaterEqual(len(kr_chars), 96)

    def test_02_flagship_builders_win_no_legacy_shadows(self) -> None:
        import kit_registry as kr
        import puppet_quick_api as pqa

        detailed = kr.list_all_components_detailed()["characters"]
        expected_sources = {
            "ganga": "myth_devi",
            "sati": "myth_devi",
            "radha": "myth_devi",
            "sita": "myth_devi",
            "virabhadra": "myth_gods",
            "daksha": "myth_cast",
            "chandra": "myth_deva.deva",
            "indrajit": "myth_asura",
            "asura_warrior": "myth_asura",
            "garuda": "myth_beings",
            "yaksha": "myth_beings",
            "chauri": "myth_court_extra",
        }
        for name, expected_mod in expected_sources.items():
            self.assertIn(name, detailed, f"Flagship '{name}' missing from kit_registry")
            self.assertEqual(
                detailed[name]["source"],
                expected_mod,
                f"Flagship '{name}' shadowed by {detailed[name]['source']} (expected {expected_mod})",
            )

        # Verify sati is NOT aliased to parvati, and dronacharya resolves to native drona
        resolved_sati, _ = pqa._resolve_canon("sati")
        self.assertEqual(resolved_sati, "sati")
        resolved_drona, _ = pqa._resolve_canon("dronacharya")
        self.assertEqual(resolved_drona, "drona")

        # Verify all newly wired / unshadowed flagships render cleanly via quick_character()
        for name in (
            "virabhadra",
            "radha",
            "sati",
            "ganga",
            "drona",
            "daksha",
            "chandra",
            "garuda",
            "yaksha",
            "chauri",
        ):
            svg = pqa.quick_character(name)
            self.assertIsInstance(svg, str)
            self.assertIn("<svg", svg)
            self.assertGreater(len(svg), 5000, f"Flagship '{name}' rendered suspiciously tiny SVG")

    def test_03_garment_aliases_ssot_delegation(self) -> None:
        import garment_engine as ge
        import puppet_quick_api as pqa

        for alias in ge.GARMENT_ALIASES:
            resolved = pqa._resolve_garments([alias])
            self.assertTrue(
                len(resolved) >= 1,
                f"Garment alias '{alias}' from garment_engine.GARMENT_ALIASES failed to resolve in puppet_quick_api",
            )

    def test_04_otio_transitions_cover_all_studio_modes(self) -> None:
        import episode_studio as es
        import otio_timeline as ot

        for mode in es.SUPPORTED_TRANSITION_OUT_MODES:
            xfade = ot.resolve_ffmpeg_transition(mode)
            if mode in ("cut", "hard_cut", "none") or mode == "":
                self.assertIsNone(xfade)
            else:
                self.assertIsInstance(xfade, str)
                self.assertTrue(len(xfade) > 0, f"Empty FFmpeg xfade for mode '{mode}'")
            self.assertIn(
                mode,
                ot.CANONICAL_TRANSITION_MAP,
                f"Studio transition '{mode}' missing from otio_timeline.CANONICAL_TRANSITION_MAP",
            )

    def test_05_backdrop_primitive_counter_parity(self) -> None:
        import backdrop_quality_gate as bqg
        import high_detail_backdrop_router as hdbr

        sample_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<rect width="100" height="100"/><path d="M0,0 L10,10"/>'
            '<circle cx="5" cy="5" r="2"/><ellipse cx="1" cy="1" rx="2" ry="3"/>'
            '<polygon points="0,0 10,0 5,10"/><line x1="0" y1="0" x2="10" y2="10"/>'
            '<polyline points="0,0 5,5 10,0"/></svg>'
        )
        self.assertEqual(
            hdbr.count_svg_primitives(sample_svg),
            bqg.count_svg_primitives(sample_svg)["total_primitives"],
        )
        self.assertEqual(hdbr.count_svg_primitives(sample_svg), 7)

    def test_06_kit_registry_subsystem_completeness(self) -> None:
        import kit_registry as kr
        import high_detail_backdrop_router as hdbr
        import svg_vfx_overlay_bridge as vfx_bridge
        from packs.indic_mythology import war_crowd_engine as wce

        comps = kr.list_all_components()
        self.assertGreaterEqual(len(comps["backdrops"]), len(hdbr.list_all_backdrop_presets()))
        self.assertGreaterEqual(len(comps["anime_fx"]), len(vfx_bridge._BRIDGE_HANDLERS))
        for preset in wce.list_crowd_presets():
            self.assertIn(preset, comps["war_crowd"])
        self.assertGreaterEqual(len(comps.get("garments", [])), 50)
        self.assertGreaterEqual(len(comps.get("props", [])), 36)
        self.assertGreaterEqual(len(comps.get("moods", [])), 13)

    def test_07_mahabharata_bows_bound_and_crayon_clamp_ssot(self) -> None:
        import crayon_grade as cg
        import prop_character_binding as pcb

        for bow in ("bhishma_bow", "drona_bow", "abhimanyu_bow", "gandiva", "vijaya_bow"):
            canonical = pcb.PROP_ALIAS_REDIRECTS.get(bow, bow)
            self.assertIn(canonical, pcb.PROP_SPECS, f"Bow '{bow}' (-> '{canonical}') missing in PROP_SPECS")

        arr = np.array([[[0, 255, 128, 200]]], dtype=np.uint8)
        clamped = cg.clamp_codec_safe_rgb(arr)
        self.assertEqual(clamped.dtype, np.uint8)
        self.assertEqual(int(clamped[0, 0, 0]), cg.RGB_MIN_SAFE)
        self.assertEqual(int(clamped[0, 0, 1]), cg.RGB_MAX_SAFE)
        self.assertEqual(int(clamped[0, 0, 3]), 200)

    def test_08_creature_vehicle_rig_rejects_unknown_kind(self) -> None:
        import creature_vehicle_rig as cvr

        with self.assertRaises(ValueError):
            cvr.render_creature_svg("nonexistent_mythic_vehicle_xyz", {})


if __name__ == "__main__":
    unittest.main()
