#!/usr/bin/env python3
"""
Phase 1.3 Builder Agent 2 — Step 7 Full 6-Cut Two-Character Agent Facade Stress Test
for Kit v117.0.0.

Drives a complete 6-cut, two-character faceoff (`rama` vs `ravana` in
`lanka_palace_court` / `kurukshetra_battlefield`) 100% through `agent_facade.py`
with zero raw `episode_studio.py` edits:
  - Step A: `cast_register_character` (`rama` and `ravana`) into temp `.episode_state.json`
  - Step B: `scene_create_set` validating `lanka_palace_court` & `kurukshetra_battlefield`
  - Step C: `audio_synthesize_dialogue` for 6 alternating lines (exact 24fps + 3-shape kuchipaku)
  - Step D: `episode_validate_blocking` (valid 6-cut EpisodeSpec + negative 180-deg flip
            `AXIS_180_VIOLATION` on Shot 4 & shattered->intact `PROP_CONTINUITY_ERROR` on Shot 6)
  - Step E: `shot_preview_animatic` on Shot 1 (< 1.5s, PNG exists, bounds diagnostics)
  - Step F: `shot_render` across all 6 shots (Run 1 populates 6/6, Run 2 hits 6/6 cache)
  - Step G: `shot_patch` (RFC-6902 `replace`) mutating ONLY Shot 3 (`emotion` + `subtitle`)
            -> verify Shots 1,2,4,5,6 hit 5/6 cache with exact 16-hex keys while ONLY Shot 3
            gets a new cache key and re-renders
  - Step H: `timeline_build_otio` (valid `.otio` + zero-drift `xfade` + `tpad` schedule)
            -> `episode_master_export(dry_run=True)` (`loudnorm`, `sidechaincompress`,
               `highpass=f=85`, `ass`)
            -> `cache_status_and_prune(dry_run=True)` and `dry_run=False` (orphaned old Shot 3
               entry pruned while 6 active entries remain)
"""

from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
import time
import unittest
import wave
from pathlib import Path
from typing import Any, Dict, List

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import agent_facade as af

_HEX16_RE = re.compile(r"^[0-9a-f]{16}$")


def _write_silence_wav(path: Path, duration_s: float, sample_rate: int = 24000) -> Path:
    """Write a deterministic mono 16-bit PCM WAV of exact duration_s."""
    num_frames = int(round(duration_s * sample_rate))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * num_frames)
    return path


def _build_six_cut_shots(durations_s: List[float], subtitles: List[str]) -> List[Dict[str, Any]]:
    """Build 6 valid two-character Rama vs Ravana cuts preserving 180-deg axis & prop continuity."""
    assert len(durations_s) == 6 and len(subtitles) == 6
    cut_configs = [
        # (shot_id, primary, secondary, framing, pose, emotion, prop_updates)
        ("cut_01", "rama", "ravana", "WS", "heroic_stance", "calm_resolve", {}),
        ("cut_02", "ravana", "rama", "MS", "taunt_raise", "arrogant", {}),
        ("cut_03", "rama", "ravana", "MCU", "bow_draw", "determined", {"ravana_sword": "damaged"}),
        ("cut_04", "ravana", "rama", "MCU", "blade_slash", "furious", {}),
        ("cut_05", "rama", "ravana", "CU", "astra_release", "fierce", {"ravana_sword": "shattered"}),
        ("cut_06", "ravana", "rama", "MS", "stagger_back", "shocked", {}),
    ]
    shots: List[Dict[str, Any]] = []
    for idx, (sid, primary_id, secondary_id, framing, pose, emotion, prop_updates) in enumerate(cut_configs):
        if primary_id == "rama":
            p_actor = {
                "actor_id": "rama",
                "xy": [160.0, 70.0],
                "screen_side": "left",
                "gaze_dir": 1,
                "held_prop": "kodanda_bow",
            }
            s_actor = {
                "actor_id": "ravana",
                "xy": [640.0, 70.0],
                "screen_side": "right",
                "gaze_dir": -1,
                "held_prop": "chandrahasa_sword",
            }
        else:
            p_actor = {
                "actor_id": "ravana",
                "xy": [640.0, 70.0],
                "screen_side": "right",
                "gaze_dir": -1,
                "held_prop": "chandrahasa_sword",
            }
            s_actor = {
                "actor_id": "rama",
                "xy": [160.0, 70.0],
                "screen_side": "left",
                "gaze_dir": 1,
                "held_prop": "kodanda_bow",
            }

        shots.append(
            {
                "shot_id": sid,
                "duration_s": durations_s[idx],
                "cadence": "2s",
                "primary_actor": p_actor,
                "secondary_actor": s_actor,
                "camera": {
                    "framing": framing,
                    "view": "3/4",
                    "axis_side": "A",
                    "intentional_axis_cross": False,
                    "zoom_start": 1.0,
                    "zoom_end": 1.08,
                },
                "beats": [
                    {
                        "t_s": 0.0,
                        "pose_clip": pose,
                        "emotion": emotion,
                        "speaking": True,
                    }
                ],
                "subtitle": subtitles[idx],
                "prop_state_updates": prop_updates,
            }
        )
    return shots


class TestP13FacadeStress(unittest.TestCase):
    """End-to-end Step 7 stress test driving a full 6-cut two-character scene via agent_facade."""

    def test_schema_stays_within_4000_token_budget(self) -> None:
        schema_bytes = len(json.dumps(af.TOOLS_SCHEMA, ensure_ascii=False).encode("utf-8"))
        est_tokens = schema_bytes / 3.8
        self.assertEqual(len(af.TOOLS_SCHEMA), 12)
        self.assertLessEqual(schema_bytes, 15000, f"TOOLS_SCHEMA exceeded 15,000 bytes: {schema_bytes}")
        self.assertLessEqual(est_tokens, 4000.0, f"TOOLS_SCHEMA exceeded 4,000 tokens: {est_tokens:.1f}")

    def test_step7_full_6cut_two_character_facade_stress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            manifest_path = str(tmp_dir / ".episode_state.json")
            animatic_dir = str(tmp_dir / ".animatics")
            cache_dir = str(tmp_dir / ".shot_cache")
            otio_path = str(tmp_dir / "ep_lanka_faceoff.otio")
            ass_path = str(tmp_dir / "ep_lanka_faceoff.ass")

            # ------------------------------------------------------------------
            # Step A: cast_register_character for rama and ravana
            # ------------------------------------------------------------------
            reg_rama = af.cast_register_character(
                character_id="rama",
                rig_pack_id="indic_mythology/rama_v3",
                voice_profile="noble_calm_baritone",
                default_wardrobe="vanavasa_ochre_dhoti",
                manifest_path=manifest_path,
            )
            reg_ravana = af.cast_register_character(
                character_id="ravana",
                rig_pack_id="indic_mythology/ravana_v3",
                voice_profile="booming_imperial_bass",
                default_wardrobe="golden_lanka_armor",
                manifest_path=manifest_path,
            )
            self.assertTrue(reg_rama["ok"], reg_rama)
            self.assertTrue(reg_ravana["ok"], reg_ravana)
            self.assertRegex(reg_rama["identity_hash"], _HEX16_RE)
            self.assertRegex(reg_ravana["identity_hash"], _HEX16_RE)
            self.assertNotEqual(reg_rama["identity_hash"], reg_ravana["identity_hash"])

            # Determinism re-check
            reg_rama_dup = af.cast_register_character(
                character_id="rama",
                rig_pack_id="indic_mythology/rama_v3",
                voice_profile="noble_calm_baritone",
                default_wardrobe="vanavasa_ochre_dhoti",
                manifest_path=manifest_path,
            )
            self.assertEqual(reg_rama["identity_hash"], reg_rama_dup["identity_hash"])

            saved_state = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
            self.assertIn("rama", saved_state["characters"])
            self.assertIn("ravana", saved_state["characters"])

            # ------------------------------------------------------------------
            # Step B: scene_create_set validating backdrop presets
            # ------------------------------------------------------------------
            set_lanka = af.scene_create_set(
                scene_id="sc_lanka_confrontation",
                env_preset="lanka_palace_court",
                color_script={"mood": "crimson_dusk_gold", "key_tint": "#e89a4e"},
                multiplane_depth=4,
                manifest_path=manifest_path,
            )
            set_battle = af.scene_create_set(
                scene_id="sc_kurukshetra_alt",
                env_preset="kurukshetra_battlefield",
                color_script="dusk_crimson_embers",
                multiplane_depth=5,
                manifest_path=manifest_path,
            )
            self.assertTrue(set_lanka["ok"], set_lanka)
            self.assertTrue(set_lanka["preset_validated"], set_lanka)
            self.assertEqual(set_lanka["validation_source"], "high_detail_backdrop_router")
            self.assertEqual(set_lanka["resolved_preset"], "palace_hall")
            self.assertRegex(set_lanka["set_hash"], _HEX16_RE)

            self.assertTrue(set_battle["ok"], set_battle)
            self.assertTrue(set_battle["preset_validated"], set_battle)
            self.assertEqual(set_battle["resolved_preset"], "kurukshetra_dusk")

            # ------------------------------------------------------------------
            # Step C: audio_synthesize_dialogue for 6 alternating spoken lines
            # ------------------------------------------------------------------
            wav_durations = [2.0, 2.5, 2.0, 2.5, 2.0, 3.0]
            dialogue_texts = [
                "Release Sita, Ravana, and spare Lanka from ruin.",
                "A forest exile dares command the sovereign of golden Lanka?",
                "Dharma does not bend before pride or golden walls.",
                "Then witness the fury of Chandrahasa!",
                "May this arrow shatter your delusion!",
                "Impossible! No mortal bow can break my blade!",
            ]
            speakers = ["rama", "ravana", "rama", "ravana", "rama", "ravana"]
            emotions = ["calm_resolve", "arrogant", "determined", "furious", "fierce", "shocked"]

            dialogue_lines: List[Dict[str, Any]] = []
            for idx in range(6):
                wav_file = _write_silence_wav(tmp_dir / f"line_{idx + 1:02d}.wav", wav_durations[idx])
                dialogue_lines.append(
                    {
                        "speaker_id": speakers[idx],
                        "text": dialogue_texts[idx],
                        "language": "en",
                        "emotion": emotions[idx],
                        "wav_path": str(wav_file),
                    }
                )

            audio_res = af.audio_synthesize_dialogue(
                scene_id="sc_lanka_confrontation",
                lines=dialogue_lines,
                fps=24,
            )
            self.assertTrue(audio_res["ok"], audio_res)
            self.assertEqual(audio_res["fps"], 24)
            self.assertEqual(audio_res["line_count"], 6)
            expected_total_frames = sum(int(round(d * 24)) for d in wav_durations)
            self.assertEqual(audio_res["total_frames"], expected_total_frames)
            self.assertAlmostEqual(audio_res["total_duration_sec"], expected_total_frames / 24.0, places=4)

            expected_cursor = 0
            for idx, clip in enumerate(audio_res["clips"]):
                exp_frames = int(round(wav_durations[idx] * 24))
                self.assertEqual(clip["speaker_id"], speakers[idx])
                self.assertEqual(clip["timing_source"], "wav_exact")
                self.assertEqual(clip["duration_frames"], exp_frames)
                self.assertEqual(clip["start_frame"], expected_cursor)
                self.assertEqual(clip["end_frame"], expected_cursor + exp_frames)
                expected_cursor += exp_frames

            valid_shapes = {"closed", "half_open", "wide_open"}
            kuchipaku = audio_res["kuchipaku_track"]
            self.assertGreater(len(kuchipaku), 20)
            observed_shapes = {k["mouth_shape"] for k in kuchipaku}
            self.assertTrue(observed_shapes.issubset(valid_shapes))
            self.assertEqual(observed_shapes, valid_shapes, "Expected all 3 kuchipaku mouth shapes")
            self.assertEqual({k["speaker_id"] for k in kuchipaku}, {"rama", "ravana"})

            # ------------------------------------------------------------------
            # Step D: episode_validate_blocking (valid + negative axis & prop)
            # ------------------------------------------------------------------
            shots = _build_six_cut_shots(wav_durations, dialogue_texts)
            scene_spec: Dict[str, Any] = {
                "scene_id": "sc_lanka_confrontation",
                "env_preset": set_lanka["resolved_preset"],
                "color_script": "suryodaya_golden_sunrise",
                "ground_y_px": 588,
                "default_axis_side": "A",
                "costumes": {
                    "rama": "vanavasa_ochre_dhoti",
                    "ravana": "golden_lanka_armor",
                },
                "initial_prop_states": {
                    "kodanda_bow": "intact",
                    "ravana_sword": "intact",
                },
                "shots": shots,
            }
            episode_spec: Dict[str, Any] = {
                "episode_id": "ep_lanka_faceoff",
                "title": "Rama vs Ravana at Lanka Palace Court",
                "fps": 24,
                "resolution": [1280, 720],
                "cast_hashes": {
                    "rama": reg_rama["identity_hash"],
                    "ravana": reg_ravana["identity_hash"],
                },
                "scenes": [scene_spec],
            }

            val_ok = af.episode_validate_blocking(episode_spec)
            self.assertTrue(val_ok["ok"], val_ok)
            self.assertTrue(val_ok["passed"], f"Expected valid 6-cut EpisodeSpec to pass: {val_ok}")
            self.assertEqual(val_ok["violations"], [])
            self.assertEqual(val_ok["resolved_prop_states"].get("ravana_sword"), "shattered")

            # Negative 1: 180-degree camera axis flip on Shot 4 without intentional_axis_cross
            bad_axis_ep = copy.deepcopy(episode_spec)
            bad_axis_ep["scenes"][0]["shots"][3]["camera"]["axis_side"] = "B"
            bad_axis_ep["scenes"][0]["shots"][3]["camera"]["intentional_axis_cross"] = False
            val_axis = af.episode_validate_blocking(bad_axis_ep)
            self.assertTrue(val_axis["ok"])
            self.assertFalse(val_axis["passed"], f"Expected AXIS_180_VIOLATION, got: {val_axis}")
            axis_rules = {v["rule"] for v in val_axis["violations"]}
            self.assertIn("AXIS_180_VIOLATION", axis_rules)
            self.assertTrue(
                any(v["rule"] == "AXIS_180_VIOLATION" and v["shot_id"] == "cut_04" for v in val_axis["violations"])
            )

            # Negative 2: Regressing shattered weapon back to intact on Shot 6
            bad_prop_ep = copy.deepcopy(episode_spec)
            bad_prop_ep["scenes"][0]["shots"][5]["prop_state_updates"] = {"ravana_sword": "intact"}
            val_prop = af.episode_validate_blocking(bad_prop_ep)
            self.assertTrue(val_prop["ok"])
            self.assertFalse(val_prop["passed"], f"Expected PROP_CONTINUITY_ERROR, got: {val_prop}")
            prop_rules = {v["rule"] for v in val_prop["violations"]}
            self.assertIn("PROP_CONTINUITY_ERROR", prop_rules)
            self.assertTrue(
                any(v["rule"] == "PROP_CONTINUITY_ERROR" and v["shot_id"] == "cut_06" for v in val_prop["violations"])
            )

            # ------------------------------------------------------------------
            # Step E: shot_preview_animatic on Shot 1 (< 1.5s, PNG + bounds)
            # ------------------------------------------------------------------
            t0 = time.perf_counter()
            anim_res = af.shot_preview_animatic(
                shot_id="cut_01",
                shot_spec=shots[0],
                out_dir=animatic_dir,
            )
            elapsed_s = time.perf_counter() - t0
            self.assertTrue(anim_res["ok"], anim_res)
            self.assertLess(elapsed_s, 1.5, f"Animatic exceeded 1.5s budget: {elapsed_s:.3f}s")
            self.assertTrue(anim_res["pil_rendered"])
            self.assertIsNotNone(anim_res["image_path"])
            self.assertTrue(Path(anim_res["image_path"]).is_file())
            self.assertTrue(Path(anim_res["metadata_path"]).is_file())
            self.assertIn("actor_bounds", anim_res)
            self.assertEqual(len(anim_res["actor_bounds"]), 2)
            self.assertEqual({a["actor_id"] for a in anim_res["actor_bounds"]}, {"rama", "ravana"})
            self.assertTrue(anim_res["bounds_ok"])
            self.assertEqual(anim_res["out_of_bounds_actors"], [])

            # ------------------------------------------------------------------
            # Step F: shot_render across all 6 shots (Run 1 populates, Run 2 6/6 hits)
            # ------------------------------------------------------------------
            scene_ctx = {k: v for k, v in scene_spec.items() if k != "shots"}

            run1_results: Dict[str, Dict[str, Any]] = {}
            for sh in shots:
                sid = sh["shot_id"]
                r1 = af.shot_render(
                    shot_id=sid,
                    shot_spec=sh,
                    scene_spec=scene_ctx,
                    cache_dir=cache_dir,
                    dry_run=False,
                )
                self.assertTrue(r1["ok"], r1)
                self.assertFalse(r1["cache_hit"], f"Run 1 expected miss for {sid}")
                self.assertTrue(r1["converted_via_dsl"], f"Expected DSL conversion for {sid}: {r1}")
                self.assertRegex(r1["cache_key"], _HEX16_RE)
                self.assertTrue(Path(r1["artifact_path"]).is_file())
                run1_results[sid] = r1

            self.assertEqual(len({r["cache_key"] for r in run1_results.values()}), 6)

            run2_hits = 0
            for sh in shots:
                sid = sh["shot_id"]
                r2 = af.shot_render(
                    shot_id=sid,
                    shot_spec=sh,
                    scene_spec=scene_ctx,
                    cache_dir=cache_dir,
                    dry_run=False,
                )
                self.assertTrue(r2["ok"], r2)
                self.assertTrue(r2["cache_hit"], f"Run 2 expected cache hit for {sid}")
                self.assertEqual(r2["cache_key"], run1_results[sid]["cache_key"])
                self.assertEqual(r2["artifact_path"], run1_results[sid]["artifact_path"])
                run2_hits += 1
            self.assertEqual(run2_hits, 6)

            # ------------------------------------------------------------------
            # Step G: shot_patch (RFC-6902 replace) mutating ONLY Shot 3
            # ------------------------------------------------------------------
            old_shot3_key = run1_results["cut_03"]["cache_key"]
            old_shot3_artifact = Path(run1_results["cut_03"]["artifact_path"])

            # Pass cache_dir="" so the superseded Shot 3 artifact remains as an
            # orphan for Step H's cache_status_and_prune verification.
            patch_res = af.shot_patch(
                shot_id="cut_03",
                shot_spec=shots[2],
                patch_ops=[
                    {"op": "replace", "path": "/beats/0/emotion", "value": "righteous_wrath"},
                    {"op": "replace", "path": "/subtitle", "value": "Dharma will crush golden Lanka's pride!"},
                ],
                scene_spec=scene_ctx,
                cache_dir="",
            )
            self.assertTrue(patch_res["ok"], patch_res)
            self.assertTrue(patch_res["cache_changed"])
            self.assertEqual(patch_res["old_cache_key"], old_shot3_key)
            self.assertRegex(patch_res["new_cache_key"], _HEX16_RE)
            self.assertNotEqual(patch_res["new_cache_key"], old_shot3_key)
            self.assertTrue(patch_res["validation"]["passed"], patch_res["validation"])
            self.assertEqual(patch_res["patched_shot_spec"]["beats"][0]["emotion"], "righteous_wrath")
            self.assertEqual(
                patch_res["patched_shot_spec"]["subtitle"],
                "Dharma will crush golden Lanka's pride!",
            )

            patched_shots = list(shots)
            patched_shots[2] = patch_res["patched_shot_spec"]

            run3_results: Dict[str, Dict[str, Any]] = {}
            run3_hits = 0
            run3_misses = 0
            for sh in patched_shots:
                sid = sh["shot_id"]
                r3 = af.shot_render(
                    shot_id=sid,
                    shot_spec=sh,
                    scene_spec=scene_ctx,
                    cache_dir=cache_dir,
                    dry_run=False,
                )
                self.assertTrue(r3["ok"], r3)
                run3_results[sid] = r3
                if sid == "cut_03":
                    self.assertFalse(r3["cache_hit"], "Patched Shot 3 must re-render (cache miss)")
                    self.assertEqual(r3["cache_key"], patch_res["new_cache_key"])
                    self.assertNotEqual(r3["cache_key"], old_shot3_key)
                    self.assertTrue(Path(r3["artifact_path"]).is_file())
                    run3_misses += 1
                else:
                    self.assertTrue(r3["cache_hit"], f"Unmodified {sid} must remain a cache hit")
                    self.assertEqual(r3["cache_key"], run1_results[sid]["cache_key"])
                    run3_hits += 1

            self.assertEqual(run3_hits, 5, "Expected exact 5/6 cache hits after patching Shot 3")
            self.assertEqual(run3_misses, 1, "Expected exact 1/6 cache miss (Shot 3)")

            # ------------------------------------------------------------------
            # Step H: timeline_build_otio -> episode_master_export(dry_run=True)
            #         -> cache_status_and_prune(dry_run=True & False)
            # ------------------------------------------------------------------
            otio_clips = [
                {
                    "shot_id": sh["shot_id"],
                    "duration_s": sh["duration_s"],
                    "path": str(tmp_dir / f"{sh['shot_id']}.mp4"),
                }
                for sh in patched_shots
            ]
            dialogue_track_clips = [
                {
                    "name": f"dlg_{idx + 1:02d}",
                    "path": clip["wav_path"],
                    "duration_s": clip["duration_sec"],
                }
                for idx, clip in enumerate(audio_res["clips"])
            ]
            bgm_wav = str(tmp_dir / "lanka_war_bgm.wav")
            transitions = [0.35, 0.35, 0.35, 0.35, 0.35]

            tl_res = af.timeline_build_otio(
                episode_id="ep_lanka_faceoff",
                clips=otio_clips,
                transitions=transitions,
                audio_tracks={
                    "Dialogue": dialogue_track_clips,
                    "BGM": [{"name": "lanka_war_bgm", "path": bgm_wav, "duration_s": audio_res["total_duration_sec"]}],
                },
                out_path=otio_path,
                fps=24,
            )
            self.assertTrue(tl_res["ok"], tl_res)
            self.assertEqual(tl_res["clip_count"], 6)
            self.assertTrue(Path(otio_path).is_file())

            otio_doc = json.loads(Path(otio_path).read_text(encoding="utf-8"))
            self.assertEqual(otio_doc["OTIO_SCHEMA"], "Timeline.1")

            sched = tl_res["schedule"]
            self.assertEqual(len(sched["clips"]), 6)
            self.assertEqual(len(sched["joins"]), 5)
            sum_clip_frames = sum(c["duration_frames"] for c in sched["clips"])
            sum_trans_frames = sum(j["xfade_duration_frames"] for j in sched["joins"])
            self.assertEqual(sched["total_frames"], sum_clip_frames - sum_trans_frames)
            self.assertAlmostEqual(sched["total_duration_s"], sched["total_frames"] / 24.0, places=9)
            # Verify tpad stop durations are present for joins
            self.assertTrue(all("tpad_stop_duration_s" in c for c in sched["clips"]))
            self.assertTrue(all(c["tpad_stop_duration_s"] > 0 for c in sched["clips"][:-1]))

            exp_res = af.episode_master_export(
                otio_path=otio_path,
                delivery_profile="youtube_14lufs",
                subtitle_ass=ass_path,
                dry_run=True,
            )
            self.assertTrue(exp_res["ok"], exp_res)
            self.assertTrue(exp_res["dry_run"])

            fg = exp_res["filtergraph"]
            fc_pass1 = fg["filter_complex_pass1"]
            self.assertIn("loudnorm", fc_pass1)
            self.assertIn("sidechaincompress", fc_pass1)
            self.assertIn("highpass=f=85", fc_pass1)
            self.assertIn("ass=", fc_pass1)
            self.assertIn("tpad=", fc_pass1)
            self.assertIn("xfade=", fc_pass1)
            # Confirm Clip.2 media_references were extracted into real non-empty input paths
            self.assertTrue(all(bool(inp) for inp in fg["inputs"]), f"Empty input path in {fg['inputs']}")
            self.assertEqual(len(fg["inputs"]), 13)
            self.assertTrue(any(inp.endswith("lanka_war_bgm.wav") for inp in fg["inputs"]))

            # Prune check: 7 entries total (6 active + 1 orphaned old Shot 3)
            active_6_keys = [run3_results[sh["shot_id"]]["cache_key"] for sh in patched_shots]
            self.assertEqual(len(set(active_6_keys)), 6)
            self.assertNotIn(old_shot3_key, active_6_keys)
            self.assertTrue(old_shot3_artifact.is_file())

            prune_dry = af.cache_status_and_prune(
                cache_dir=cache_dir,
                active_keys=active_6_keys,
                dry_run=True,
            )
            self.assertTrue(prune_dry["ok"], prune_dry)
            self.assertTrue(prune_dry["dry_run"])
            self.assertEqual(prune_dry["status"]["entry_count"], 7)
            self.assertEqual(prune_dry["prune_report"]["pruned_count"], 1)
            self.assertEqual(prune_dry["prune_report"]["pruned_keys"], [old_shot3_key])
            self.assertTrue(old_shot3_artifact.is_file(), "dry_run=True must not delete orphaned cache entry")

            prune_exec = af.cache_status_and_prune(
                cache_dir=cache_dir,
                active_keys=active_6_keys,
                dry_run=False,
            )
            self.assertTrue(prune_exec["ok"], prune_exec)
            self.assertFalse(prune_exec["dry_run"])
            self.assertEqual(prune_exec["prune_report"]["pruned_count"], 1)
            self.assertEqual(prune_exec["prune_report"]["pruned_keys"], [old_shot3_key])
            self.assertFalse(old_shot3_artifact.is_file(), "dry_run=False must prune orphaned old Shot 3 entry")

            # Verify 6 active entries remain intact
            after_status = af.cache_status_and_prune(cache_dir=cache_dir, dry_run=True)
            self.assertTrue(after_status["ok"])
            self.assertEqual(after_status["status"]["entry_count"], 6)
            for sh in patched_shots:
                self.assertTrue(Path(run3_results[sh["shot_id"]]["artifact_path"]).is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
