#!/usr/bin/env python3
"""
Phase 1.1 Verification Suite for agent_facade.py (12-Tool CLI + MCP Stdio Server).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
import unittest
import wave
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import agent_facade as af

FACADE_SCRIPT = str(KIT_ROOT / "agent_facade.py")
EXPECTED_TOOL_NAMES = [
    "catalog_search",
    "cast_register_character",
    "scene_create_set",
    "audio_synthesize_dialogue",
    "episode_validate_blocking",
    "shot_preview_animatic",
    "shot_render",
    "shot_inspect_qa",
    "shot_patch",
    "timeline_build_otio",
    "episode_master_export",
    "cache_status_and_prune",
]


def _make_dsl_shot(
    shot_id: str,
    duration_s: float = 2.0,
    axis_side: str = "A",
    prop_updates: dict | None = None,
) -> dict:
    return {
        "shot_id": shot_id,
        "duration_s": duration_s,
        "cadence": "2s",
        "primary_actor": {
            "actor_id": "shiva",
            "xy": [360.0, 588.0],
            "screen_side": "left",
            "gaze_dir": 1,
        },
        "secondary_actor": {
            "actor_id": "parvati",
            "xy": [920.0, 588.0],
            "screen_side": "right",
            "gaze_dir": -1,
        },
        "camera": {
            "framing": "MS",
            "view": "3/4",
            "axis_side": axis_side,
            "zoom_start": 1.0,
            "zoom_end": 1.08,
        },
        "beats": [{"t_s": 0.0, "pose_clip": "idle", "emotion": "determined"}],
        "prop_state_updates": prop_updates or {},
    }


class TestPhase1AgentFacade(unittest.TestCase):
    def test_01_list_tools_cli_and_token_budget(self) -> None:
        proc = subprocess.run(
            [sys.executable, FACADE_SCRIPT, "--list-tools", "--json"],
            cwd=str(KIT_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data["tool_count"], 12)
        self.assertEqual(len(data["tools"]), 12)
        names = [t["name"] for t in data["tools"]]
        self.assertEqual(names, EXPECTED_TOOL_NAMES)

        schema_bytes = len(json.dumps(af.TOOLS_SCHEMA).encode("utf-8"))
        est_tokens = schema_bytes / 3.8
        self.assertLessEqual(schema_bytes, 15000, f"TOOLS_SCHEMA too large: {schema_bytes} bytes")
        self.assertLessEqual(est_tokens, 4000.0, f"Estimated tokens exceeded 4000: {est_tokens:.1f}")

    def test_02_catalog_search_api_and_cli(self) -> None:
        res = af.catalog_search(domain="cast", query="shiva", top_k=5)
        self.assertTrue(res["ok"])
        self.assertGreater(res["count"], 0)
        self.assertLessEqual(res["count"], 5)
        self.assertTrue(any("shiva" in json.dumps(r).lower() for r in res["results"]))

        inline = json.dumps({"domain": "set", "query": "backdrop", "top_k": 4})
        proc = subprocess.run(
            [sys.executable, FACADE_SCRIPT, "catalog_search", "--input", inline, "--json"],
            cwd=str(KIT_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        cli_res = json.loads(proc.stdout)
        self.assertTrue(cli_res["ok"])
        self.assertLessEqual(cli_res["count"], 4)
        self.assertGreater(cli_res["count"], 0)

    def test_03_cast_register_character_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = str(Path(tmp) / ".episode_state.json")
            r1 = af.cast_register_character(
                character_id="shiva",
                rig_pack_id="indic_mythology/shiva_v2",
                voice_profile="deep_resonant_baritone",
                default_wardrobe="tiger_skin_ascetic",
                manifest_path=manifest,
            )
            r2 = af.cast_register_character(
                character_id="shiva",
                rig_pack_id="indic_mythology/shiva_v2",
                voice_profile="deep_resonant_baritone",
                default_wardrobe="tiger_skin_ascetic",
                manifest_path=manifest,
            )
            self.assertTrue(r1["ok"])
            self.assertEqual(len(r1["identity_hash"]), 16)
            self.assertEqual(r1["identity_hash"], r2["identity_hash"])
            saved = json.loads(Path(manifest).read_text(encoding="utf-8"))
            self.assertIn("shiva", saved["characters"])
            self.assertEqual(saved["characters"]["shiva"]["identity_hash"], r1["identity_hash"])

    def test_04_scene_create_set_validates_backdrop_preset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = str(Path(tmp) / ".episode_state.json")
            r_ok = af.scene_create_set(
                scene_id="sc_01_kailash",
                env_preset="kailash",
                color_script={"mood": "twilight_blue", "key_tint": "#8ec5ff"},
                multiplane_depth=4,
                manifest_path=manifest,
            )
            self.assertTrue(r_ok["ok"])
            self.assertTrue(r_ok["preset_validated"])
            self.assertEqual(r_ok["resolved_preset"], "kailash_snow")
            self.assertEqual(len(r_ok["set_hash"]), 16)

            saved = json.loads(Path(manifest).read_text(encoding="utf-8"))
            self.assertIn("sc_01_kailash", saved["scenes"])

    def test_05_audio_synthesize_dialogue_and_kuchipaku(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wav_file = Path(tmp) / "line1.wav"
            with wave.open(str(wav_file), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)
                wf.writeframes(b"\x00\x00" * 24000)

            res = af.audio_synthesize_dialogue(
                scene_id="sc_01",
                lines=[
                    {"speaker_id": "shiva", "text": "Peace endures.", "wav_path": str(wav_file)},
                    {"speaker_id": "parvati", "text": "The storm gathers over the peaks.", "language": "en"},
                ],
                fps=24,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["clips"][0]["duration_frames"], 24)
            self.assertEqual(res["clips"][0]["timing_source"], "wav_exact")
            self.assertEqual(res["clips"][1]["timing_source"], "syllable_char_estimate")
            self.assertGreater(len(res["kuchipaku_track"]), 4)
            valid_shapes = {"closed", "half_open", "wide_open"}
            self.assertTrue(all(k["mouth_shape"] in valid_shapes for k in res["kuchipaku_track"]))

    def test_06_episode_validate_blocking_with_real_dsl_and_solver(self) -> None:
        valid_ep = {
            "episode_id": "ep01",
            "title": "Kailash Dawn",
            "scenes": [
                {
                    "scene_id": "sc01",
                    "initial_prop_states": {"trishul": "intact"},
                    "shots": [
                        _make_dsl_shot("s1", axis_side="A", prop_updates={"trishul": "damaged"}),
                        _make_dsl_shot("s2", axis_side="A", prop_updates={"trishul": "shattered"}),
                    ],
                }
            ],
        }
        r_ok = af.episode_validate_blocking(valid_ep)
        self.assertTrue(r_ok["ok"])
        self.assertTrue(r_ok["passed"], f"Expected valid episode, got: {r_ok}")

        bad_ep = {
            "episode_id": "ep01",
            "title": "Kailash Dawn",
            "scenes": [
                {
                    "scene_id": "sc01",
                    "initial_prop_states": {"trishul": "intact"},
                    "shots": [
                        _make_dsl_shot("s1", axis_side="A", prop_updates={"trishul": "shattered"}),
                        _make_dsl_shot("s2", axis_side="B", prop_updates={"trishul": "intact"}),
                    ],
                }
            ],
        }
        r_bad = af.episode_validate_blocking(bad_ep)
        self.assertTrue(r_bad["ok"])
        self.assertFalse(r_bad["passed"])
        self.assertGreaterEqual(len(r_bad["violations"]), 2)

    def test_07_shot_preview_animatic_fast_and_bounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t0 = time.perf_counter()
            res = af.shot_preview_animatic(
                shot_id="sh_010",
                shot_spec={
                    "duration_s": 2.5,
                    "ground_y_px": 860,
                    "camera": {"framing": "MCU"},
                    "actors": [
                        {"actor_id": "shiva", "x": 640, "y": 860, "facing": "right"},
                        {"actor_id": "offscreen_extra", "x": 2200, "y": 860, "facing": "left"},
                    ],
                },
                out_dir=tmp,
            )
            elapsed = time.perf_counter() - t0
            self.assertTrue(res["ok"])
            self.assertLess(elapsed, 1.0, f"Animatic took too long: {elapsed:.3f}s")
            self.assertTrue(res["pil_rendered"])
            self.assertTrue(Path(res["image_path"]).exists())
            self.assertTrue(Path(res["metadata_path"]).exists())
            self.assertEqual(res["frame_count_2fps"], 5)
            self.assertEqual(res["out_of_bounds_actors"], ["offscreen_extra"])
            self.assertFalse(res["bounds_ok"])

    def test_08_shot_render_and_content_cache_hit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            shot_spec = _make_dsl_shot("sh_020", duration_s=2.0)
            scene_spec = {"scene_id": "sc_01", "env_preset": "kailash_snow"}

            dry = af.shot_render("sh_020", shot_spec, scene_spec=scene_spec, cache_dir=tmp, dry_run=True)
            self.assertTrue(dry["ok"])
            self.assertTrue(dry["dry_run"])
            self.assertFalse(dry["cache_hit"])
            self.assertEqual(len(dry["cache_key"]), 16)

            run1 = af.shot_render("sh_020", shot_spec, scene_spec=scene_spec, cache_dir=tmp, dry_run=False)
            self.assertTrue(run1["ok"])
            self.assertFalse(run1["cache_hit"])
            self.assertTrue(run1["converted_via_dsl"])

            run2 = af.shot_render("sh_020", shot_spec, scene_spec=scene_spec, cache_dir=tmp, dry_run=False)
            self.assertTrue(run2["ok"])
            self.assertTrue(run2["cache_hit"])
            self.assertEqual(run1["cache_key"], run2["cache_key"])

    def test_09_shot_inspect_qa_optical_flow(self) -> None:
        import cv2
        import numpy as np

        with tempfile.TemporaryDirectory() as tmp:
            frames_dir = Path(tmp) / "frames"
            frames_dir.mkdir()
            for i in range(4):
                img = np.full((180, 320, 3), 80, dtype=np.uint8)
                cv2.rectangle(img, (20 + i * 25, 40), (70 + i * 25, 130), (220, 180, 60), -1)
                cv2.imwrite(str(frames_dir / f"f_{i:03d}.png"), img)

            qa = af.shot_inspect_qa("sh_030", str(frames_dir))
            self.assertTrue(qa["ok"])
            self.assertTrue(qa["passed"])
            self.assertEqual(qa["tier"], 1)
            self.assertEqual(qa["metrics"]["frames_inspected"], 4)
            self.assertGreater(qa["metrics"]["mean_optical_flow"], 0.0)

    def test_10_shot_patch_rfc6902_and_invalidation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            orig = _make_dsl_shot("sh_040", duration_s=2.0)
            orig["subtitle"] = "Initial line"
            orig["beats"][0]["vfx_tokens"] = ["wind"]
            scene_spec = {"scene_id": "sc_01", "env_preset": "kailash_snow"}

            r_seed = af.shot_render("sh_040", orig, scene_spec=scene_spec, cache_dir=tmp, dry_run=False)
            old_key = r_seed["cache_key"]
            self.assertTrue(Path(r_seed["artifact_path"]).exists())

            ops = [
                {"op": "replace", "path": "/camera/zoom_end", "value": 1.35},
                {"op": "add", "path": "/beats/0/vfx_tokens/-", "value": "sakuga_burst"},
                {"op": "remove", "path": "/subtitle"},
            ]
            res = af.shot_patch("sh_040", orig, ops, scene_spec=scene_spec, cache_dir=tmp)
            self.assertTrue(res["ok"])
            self.assertEqual(res["old_cache_key"], old_key)
            self.assertEqual(res["invalidated_key"], old_key)
            self.assertTrue(res["cache_changed"])
            self.assertNotEqual(res["old_cache_key"], res["new_cache_key"])
            self.assertTrue(res["validation"]["passed"])
            self.assertFalse(Path(r_seed["artifact_path"]).exists())

            patched = res["patched_shot_spec"]
            self.assertEqual(patched["camera"]["zoom_end"], 1.35)
            self.assertEqual(patched["beats"][0]["vfx_tokens"], ["wind", "sakuga_burst"])
            self.assertNotIn("subtitle", patched)
            # Original dict untouched
            self.assertEqual(orig["camera"]["zoom_end"], 1.08)
            self.assertIn("subtitle", orig)

    def test_11_timeline_otio_master_export_and_cache_prune(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            otio_out = str(Path(tmp) / "ep01.otio")
            tl = af.timeline_build_otio(
                episode_id="ep01",
                clips=[
                    {"shot_id": "s1", "duration_s": 3.0, "path": "s1.mp4"},
                    {"shot_id": "s2", "duration_s": 2.5, "path": "s2.mp4"},
                ],
                transitions=[0.5],
                audio_tracks={
                    "Dialogue": [{"name": "dlg1", "path": "dlg1.wav", "duration_s": 4.5}],
                    "BGM": [{"name": "bgm1", "path": "bgm1.wav", "duration_s": 5.0}],
                },
                out_path=otio_out,
                fps=24,
            )
            self.assertTrue(tl["ok"])
            self.assertTrue(Path(otio_out).exists())
            self.assertIn("schedule", tl)

            exp = af.episode_master_export(
                otio_path=otio_out,
                delivery_profile="youtube_14lufs",
                subtitle_ass="subs.ass",
                dry_run=True,
            )
            self.assertTrue(exp["ok"])
            self.assertTrue(exp["dry_run"])
            fg_text = json.dumps(exp["filtergraph"])
            self.assertIn("loudnorm", fg_text)

            # Seed two shots into real ShotContentCache and prune one
            cdir = str(Path(tmp) / "cache")
            s1 = af.shot_render("s1", _make_dsl_shot("s1"), cache_dir=cdir, dry_run=False)
            s2 = af.shot_render("s2", _make_dsl_shot("s2"), cache_dir=cdir, dry_run=False)
            st_dry = af.cache_status_and_prune(cdir, active_keys=[s1["cache_key"]], dry_run=True)
            self.assertTrue(st_dry["ok"])
            st_run = af.cache_status_and_prune(cdir, active_keys=[s1["cache_key"]], dry_run=False)
            self.assertTrue(st_run["ok"])
            self.assertTrue(Path(s1["artifact_path"]).exists())
            self.assertFalse(Path(s2["artifact_path"]).exists())

    def test_12_mcp_stdio_jsonrpc_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = str(Path(tmp) / "mcp_state.json")
            messages = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "cast_register_character",
                        "arguments": {
                            "character_id": "hanuman",
                            "rig_pack_id": "indic_mythology/hanuman_v2",
                            "manifest_path": manifest,
                        },
                    },
                },
            ]
            stdin_payload = "\n".join(json.dumps(m) for m in messages) + "\n"
            proc = subprocess.run(
                [sys.executable, FACADE_SCRIPT, "--mcp-stdio"],
                cwd=str(KIT_ROOT),
                input=stdin_payload,
                capture_output=True,
                text=True,
                timeout=15,
                check=True,
            )
            lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
            self.assertEqual(len(lines), 3, f"Unexpected MCP output lines: {lines}")

            r_init, r_list, r_call = [json.loads(ln) for ln in lines]
            self.assertEqual(r_init["id"], 1)
            self.assertEqual(r_init["result"]["serverInfo"]["version"], af.KIT_VERSION)

            self.assertEqual(r_list["id"], 2)
            self.assertEqual(len(r_list["result"]["tools"]), 12)

            self.assertEqual(r_call["id"], 3)
            self.assertFalse(r_call["result"]["isError"])
            call_payload = json.loads(r_call["result"]["content"][0]["text"])
            self.assertTrue(call_payload["ok"])
            self.assertEqual(call_payload["character_id"], "hanuman")
            self.assertEqual(len(call_payload["identity_hash"]), 16)


if __name__ == "__main__":
    unittest.main(verbosity=2)
