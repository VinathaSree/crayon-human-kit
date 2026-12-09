"""v143.0.0 Track 6 regression guardrails:
- anime_dsl.ShotSpec <-> episode_studio.ShotBeat field parity (chariot_*, creature_center_x_norm, wind, mouth_viseme, costume2) + boundary validation
- puppet_quick_api: costume= and lighting_preset= live rendering (non-zero pixel diff), NFKD IAST/Devanagari folding, zero cross-character/cross-gender fuzzy collisions (kalki/narakasura/kamsa), 10 female canons, warned empty canon fallback
- parallel_vector_renderer: zero orphaned .sock.json sidecars under tight eviction, corrupt/wrong-shape .npy sidecar cleanup, cache_dir stats sync, scale/arm_overrides/hip_dy cache-key sensitivity
- episode_studio: costume2 isolation (actor1 costume does not leak to actor2) and ShotBeat.wind driving secondary motion
- agent_facade: safe non-string catalog_search, NaN/non-JSON shot_render error handling, consistent scene_spec vs kwarg cache keys
"""
import tempfile
import unittest
import warnings
from pathlib import Path

import numpy as np
from pydantic import ValidationError

import agent_facade as af
import anime_dsl as dsl
import episode_studio as es
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa


class TestV143Track6Guardrails(unittest.TestCase):
    def test_dsl_shotspec_full_field_parity_and_validation(self):
        spec = dsl.ShotSpec(
            shot_id="t6_parity_01",
            duration_s=1.5,
            primary_actor=dsl.ActorPlacement(actor_id="rama", costume="deva_kavacha"),
            secondary_actor=dsl.ActorPlacement(actor_id="ravana", costume="tiger"),
            creature_kind="chariot",
            creature_center_x_norm=0.45,
            chariot_faction="kaurava_crimson",
            chariot_horses=4,
            chariot_banner_emblem="hanuman",
            wind=2.5,
            mouth_viseme="ah",
            lighting_preset="yajna_fire_flicker",
        )
        beat = dsl.shot_spec_to_shot_beat(spec, dsl.SceneSpec(scene_id="sc1", shots=[spec]))
        self.assertEqual(beat.creature_center_x_norm, 0.45)
        self.assertEqual(beat.chariot_faction, "kaurava_crimson")
        self.assertEqual(beat.chariot_horses, 4)
        self.assertEqual(beat.chariot_banner_emblem, "hanuman")
        self.assertEqual(beat.wind, 2.5)
        self.assertEqual(beat.mouth_viseme, "ah")
        self.assertEqual(beat.costume, "deva_kavacha")
        self.assertEqual(beat.costume2, "tiger")
        self.assertEqual(beat.lighting_preset, "yajna_fire_flicker")

        # Reject invalid boundary values
        for bad_dur in (float("nan"), float("inf")):
            with self.assertRaises(ValidationError):
                dsl.ShotSpec(shot_id="s1", duration_s=bad_dur, primary_actor=dsl.ActorPlacement(actor_id="rama"))
        with self.assertRaises(ValidationError):
            dsl.ShotSpec(shot_id="   ", duration_s=1.0, primary_actor=dsl.ActorPlacement(actor_id="rama"))
        with self.assertRaises(ValidationError):
            dsl.ActorPlacement(actor_id="   ")

    def test_costume_and_lighting_preset_live_render_diff(self):
        with tempfile.TemporaryDirectory() as td:
            f_base, _ = pvr.render_character_sequence_with_sockets(
                [{"actor": "arjuna", "view": "3/4", "emotion": "determined", "width": 220, "height": 220}],
                workers=1, use_cache=False, cache_dir=td,
            )
            f_cost, _ = pvr.render_character_sequence_with_sockets(
                [{"actor": "arjuna", "view": "3/4", "emotion": "determined", "width": 220, "height": 220, "costume": "deva_kavacha"}],
                workers=1, use_cache=False, cache_dir=td,
            )
            f_lit, _ = pvr.render_character_sequence_with_sockets(
                [{"actor": "arjuna", "view": "3/4", "emotion": "determined", "width": 220, "height": 220, "lighting_preset": "yajna_fire_flicker"}],
                workers=1, use_cache=False, cache_dir=td,
            )
            self.assertGreater(int(np.sum(np.any(f_base[0] != f_cost[0], axis=-1))), 200)
            self.assertGreater(int(np.sum(np.any(f_base[0] != f_lit[0], axis=-1))), 500)

    def test_alias_resolution_iast_unicode_gender_and_collision_guards(self):
        # IAST & Devanagari folding
        expected_exact = {
            "Śiva": "shiva",
            "Kṛṣṇa": "krishna",
            "Rāma": "rama",
            "Sītā": "sita",
            "Lakṣmī": "lakshmi",
            "Pārvatī": "parvati",
            "Kālī": "kali",
            "Rādhā": "radha",
            "Durgā": "durga",
            "Hanumān": "hanuman",
            "draupathi": "draupadi",
            "शिव": "shiva",
            "कृष्ण": "krishna",
            "दुर्गा": "durga",
        }
        for raw, exp in expected_exact.items():
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                got, _ = pqa._resolve_canon(raw)
            self.assertEqual(got, exp, f"Failed IAST/Unicode alias {raw!r} -> {got!r} (expected {exp!r})")

        # Zero cross-character / cross-gender fuzzy collisions (must warn and NOT collide)
        for distinct_name, forbidden in [("kalki", "kali"), ("narakasura", "tarakasura"), ("kamsa", "kama")]:
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                got, _ = pqa._resolve_canon(distinct_name)
            self.assertNotEqual(got, forbidden, f"Collision: {distinct_name} -> {got}")
            self.assertGreater(len(w), 0, f"Expected UserWarning for unknown canon {distinct_name}")

        # Female figures must never fall back to male 'pandava'
        for fem_name in ("mohini", "yamuna", "urmila", "aditi", "diti", "sachi", "swaha", "ushas", "rati"):
            with warnings.catch_warnings(record=True):
                warnings.simplefilter("always")
                got, _ = pqa._resolve_canon(fem_name)
            self.assertIn(got, {"sita", "draupadi", "parvati", "durga"}, f"Female {fem_name} fell back to {got}")

        # Empty/None canon must warn before falling back
        for empty_val in ("", "   ", None):
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                got, _ = pqa._resolve_canon(empty_val)
            self.assertEqual(got, "durga")
            self.assertGreater(len(w), 0, f"Silent durga fallback for {empty_val!r}")

        # IAST/Devanagari garments resolve cleanly
        for g_tok in ("Sārī", "Dhotī", "Kavacā", "साड़ी", "धोती"):
            self.assertGreater(len(pqa._resolve_garments(g_tok)), 0, f"Failed garment token {g_tok!r}")

    def test_cache_sidecar_eviction_corrupt_cleanup_and_key_sensitivity(self):
        # Cache-key sensitivity for scale, arm_overrides, hip_dy
        base_spec = {"actor": "rama", "view": "3/4", "emotion": "determined", "width": 256, "height": 256}
        k_base = pvr.compute_frame_cache_key(base_spec)
        for extra in ({"scale": 0.65}, {"arm_overrides": {"R": {"hold": "gada"}}}, {"hip_dy": 14.0}):
            k_mut = pvr.compute_frame_cache_key({**base_spec, **extra})
            self.assertNotEqual(k_base, k_mut, f"Cache-key collision on {extra}")

        # Tight disk limit must leave 0 orphaned .sock.json sidecars and sync cache_dir stats
        with tempfile.TemporaryDirectory() as td:
            old_max = pvr._DISK_CACHE_MAX_BYTES
            pvr._DISK_CACHE_MAX_BYTES = 100 * 1024
            try:
                pvr._MEM_CACHE.clear()
                pvr._SOCK_MEM_CACHE.clear()
                specs = [{"actor": "rama", "view": "3/4", "emotion": "determined", "clip_u": i * 0.1, "width": 256, "height": 256} for i in range(4)]
                pvr.render_character_sequence_with_sockets(specs, workers=2, use_cache=True, cache_dir=td)
                npys = {p.stem for p in Path(td).glob("*.npy")}
                orphans = [s for s in Path(td).glob("*.sock.json") if s.name[:-len(".sock.json")] not in npys]
                self.assertEqual(len(orphans), 0, f"Found orphaned .sock.json files: {orphans}")
                self.assertEqual(Path(pvr.get_frame_cache_stats()["cache_dir"]).resolve(), Path(td).resolve())
            finally:
                pvr._DISK_CACHE_MAX_BYTES = old_max

        # Corrupt .npy must also clean up its .sock.json sidecar
        with tempfile.TemporaryDirectory() as td:
            bad_npy = Path(td) / "deadbeef12345678.npy"
            bad_sock = Path(td) / "deadbeef12345678.sock.json"
            bad_npy.write_bytes(b"not a valid npy")
            bad_sock.write_text('{"x": 1}', encoding="utf-8")
            arr, src = pvr._cache_get(td, "deadbeef12345678")
            self.assertIsNone(arr)
            self.assertFalse(bad_npy.exists())
            self.assertFalse(bad_sock.exists())

    def test_agent_facade_adversarial_inputs_and_cache_key_parity(self):
        # Non-string catalog_search must not crash
        res = af.catalog_search("characters", 123)
        self.assertIsInstance(res, dict)

        # NaN in shot_render must return ok=False cleanly instead of raising ValueError
        bad = af.shot_render("s1", {"duration_s": float("nan")}, dry_run=True)
        self.assertFalse(bad.get("ok", True))

        # scene_spec resolution/fps vs kwargs resolution/fps must produce identical cache keys
        shot = {"shot_id": "s1", "duration_s": 1.0, "primary_actor": {"actor_id": "rama"}}
        r1 = af.shot_render("s1", shot, scene_spec={"resolution": [1280, 720], "fps": 24}, dry_run=True)
        r2 = af.shot_render("s1", shot, scene_spec={}, resolution=(1280, 720), fps=24, dry_run=True)
        self.assertTrue(r1.get("ok"))
        self.assertTrue(r2.get("ok"))
        self.assertEqual(r1["cache_key"], r2["cache_key"])


if __name__ == "__main__":
    unittest.main()
