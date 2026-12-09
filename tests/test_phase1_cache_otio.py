"""Unit tests for Phase 1.1: content_cache.py & otio_timeline.py (Kit v115.0.0)."""

from __future__ import annotations

import datetime as dt
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from content_cache import (  # noqa: E402
    FORBIDDEN_WALL_CLOCK_KEYS,
    ShotContentCache,
    canonical_json_bytes,
    compute_shot_cache_key,
)
from otio_timeline import (  # noqa: E402
    DELIVERY_PROFILES,
    build_ffmpeg_master_filtergraph,
    build_otio_timeline,
    compute_xfade_schedule,
    format_loudnorm_pass2,
    write_otio,
)


class TestContentCache(unittest.TestCase):
    def test_key_determinism_under_dict_reordering(self) -> None:
        spec_a = {
            "shot_id": "s01_c04",
            "camera": {"fov": 35.0, "yaw": -12.5, "pitch": 4.0},
            "actors": [
                {"id": "shiva", "pose": "idle_02", "layer": 2},
                {"id": "parvati", "pose": "listen_01", "layer": 1},
            ],
            "cadence": "2s",
        }
        spec_b = {
            "cadence": "2s",
            "actors": [
                {"layer": 2, "pose": "idle_02", "id": "shiva"},
                {"pose": "listen_01", "layer": 1, "id": "parvati"},
            ],
            "camera": {"pitch": 4.0, "fov": 35.0, "yaw": -12.5},
            "shot_id": "s01_c04",
        }
        assets_a = {"bg_plate": "aaaa1111", "rig_shiva": "bbbb2222"}
        assets_b = {"rig_shiva": "bbbb2222", "bg_plate": "aaaa1111"}

        k1 = compute_shot_cache_key(
            stage="shot_render",
            renderer_version="115.0.0",
            shot_spec=spec_a,
            asset_hashes=assets_a,
            audio_sha="deadbeef" * 8,
            color_matrix="bt709_10bit",
        )
        k2 = compute_shot_cache_key(
            stage="shot_render",
            renderer_version="115.0.0",
            shot_spec=spec_b,
            asset_hashes=assets_b,
            audio_sha="deadbeef" * 8,
            color_matrix="bt709_10bit",
        )

        self.assertEqual(k1, k2)
        self.assertRegex(k1, re.compile(r"^[0-9a-f]{16}$"))

        # Mutating any input parameter must invalidate the key
        k_diff_stage = compute_shot_cache_key(
            stage="animatic",
            renderer_version="115.0.0",
            shot_spec=spec_a,
            asset_hashes=assets_a,
            audio_sha="deadbeef" * 8,
            color_matrix="bt709_10bit",
        )
        k_diff_color = compute_shot_cache_key(
            stage="shot_render",
            renderer_version="115.0.0",
            shot_spec=spec_a,
            asset_hashes=assets_a,
            audio_sha="deadbeef" * 8,
            color_matrix="bt709_8bit",
        )
        self.assertNotEqual(k1, k_diff_stage)
        self.assertNotEqual(k1, k_diff_color)

    def test_rejects_nondeterministic_types_and_wall_clock_keys(self) -> None:
        with self.assertRaises(TypeError):
            canonical_json_bytes({"tags": {"sakuga", "action"}})

        with self.assertRaises(TypeError):
            canonical_json_bytes({"tags": frozenset(["a", "b"])})

        with self.assertRaises(TypeError):
            canonical_json_bytes({"when": dt.datetime(2026, 12, 8, 12, 0, 0)})

        with self.assertRaises(TypeError):
            canonical_json_bytes({"day": dt.date(2026, 12, 8)})

        with self.assertRaises(ValueError):
            canonical_json_bytes({"bad_float": float("nan")})

        for bad_key in sorted(FORBIDDEN_WALL_CLOCK_KEYS):
            with self.subTest(forbidden_key=bad_key):
                with self.assertRaises(ValueError):
                    compute_shot_cache_key(
                        stage="shot_render",
                        renderer_version="115.0.0",
                        shot_spec={"nested": {bad_key: "2026-12-08T00:00:00Z"}},
                        asset_hashes={},
                    )

    def test_put_get_status_and_prune_orphans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cache_root = tmp_path / "cache"
            cache = ShotContentCache(cache_root)

            src1 = tmp_path / "shot1.mp4"
            src2 = tmp_path / "shot2.mp4"
            src3 = tmp_path / "line1.wav"
            src1.write_bytes(b"FAKE_MP4_CLIP_01" * 100)
            src2.write_bytes(b"FAKE_MP4_CLIP_02" * 200)
            src3.write_bytes(b"FAKE_WAV_STEM_01" * 50)

            k1 = compute_shot_cache_key(
                stage="shot_render",
                renderer_version="115.0.0",
                shot_spec={"shot": 1},
                asset_hashes={"bg": "111"},
            )
            k2 = compute_shot_cache_key(
                stage="shot_render",
                renderer_version="115.0.0",
                shot_spec={"shot": 2},
                asset_hashes={"bg": "222"},
            )
            k3 = compute_shot_cache_key(
                stage="tts_stem",
                renderer_version="115.0.0",
                shot_spec={"line": 1},
                asset_hashes={},
            )

            # Miss before put
            self.assertFalse(cache.has("shot_render", k1))
            self.assertIsNone(cache.get("shot_render", k1))

            # Put artifacts
            p1 = cache.put(
                "shot_render",
                k1,
                src1,
                meta={"episode_id": "ep01", "render_ms": 1250.5},
            )
            p2 = cache.put(
                "shot_render",
                k2,
                src2,
                meta={"episode_id": "ep01", "render_ms": 840.0},
            )
            p3 = cache.put(
                "tts_stem",
                k3,
                src3,
                meta={"episode_id": "ep02", "render_ms": 310.0},
            )

            self.assertEqual(p1, cache_root / "shot_render" / k1 / "artifact.mp4")
            self.assertEqual(p3, cache_root / "tts_stem" / k3 / "artifact.wav")
            self.assertTrue((cache_root / "shot_render" / k1 / "manifest.json").is_file())
            self.assertTrue(cache.has("shot_render", k1))

            # Cache hits
            hit1 = cache.get("shot_render", k1)
            hit2 = cache.get("shot_render", k2)
            self.assertEqual(hit1, p1)
            self.assertEqual(hit2, p2)

            # Global status
            st_all = cache.status()
            self.assertEqual(st_all["entry_count"], 3)
            self.assertEqual(st_all["stage_counts"], {"shot_render": 2, "tts_stem": 1})
            self.assertEqual(st_all["hits"], 2)
            self.assertEqual(st_all["misses"], 1)
            self.assertAlmostEqual(st_all["saved_render_ms"], 2090.5, places=3)
            self.assertGreater(st_all["total_bytes"], 0)

            # Episode-filtered status
            st_ep1 = cache.status(episode_id="ep01")
            self.assertEqual(st_ep1["entry_count"], 2)
            self.assertEqual(st_ep1["hits"], 2)
            self.assertAlmostEqual(st_ep1["saved_render_ms"], 2090.5, places=3)

            st_ep2 = cache.status(episode_id="ep02")
            self.assertEqual(st_ep2["entry_count"], 1)
            self.assertEqual(st_ep2["hits"], 0)

            # Prune orphans (dry_run=True): keep only k1
            dry = cache.prune_orphans(active_keys=[k1], dry_run=True)
            self.assertTrue(dry["dry_run"])
            self.assertEqual(set(dry["pruned_keys"]), {k2, k3})
            self.assertGreater(dry["reclaimed_bytes"], 0)
            # Nothing actually deleted on dry run
            self.assertTrue(cache.has("shot_render", k2))
            self.assertTrue(cache.has("tts_stem", k3))

            # Prune orphans (dry_run=False)
            real = cache.prune_orphans(active_keys=[k1], dry_run=False)
            self.assertFalse(real["dry_run"])
            self.assertEqual(set(real["pruned_keys"]), {k2, k3})
            self.assertEqual(real["reclaimed_bytes"], dry["reclaimed_bytes"])
            self.assertTrue(cache.has("shot_render", k1))
            self.assertFalse(cache.has("shot_render", k2))
            self.assertFalse(cache.has("tts_stem", k3))
            self.assertEqual(cache.status()["entry_count"], 1)


class TestOtioTimelineAndFiltergraph(unittest.TestCase):
    def test_xfade_schedule_5_variable_clips_exact_zero_drift(self) -> None:
        # Include a short clip (0.5s = 12 frames) so 0.4 * 0.5 = 0.2s (4 frames)
        # actively clamps a larger requested transition (0.50s).
        durations = [3.25, 0.50, 4.125, 2.75, 5.0]
        requested = [0.50, 0.35, 0.40, 0.35]
        fps = 24

        sched = compute_xfade_schedule(
            durations_s=durations,
            requested_transitions_s=requested,
            fps=fps,
        )

        self.assertEqual(sched["clip_count"], 5)
        self.assertEqual(len(sched["clips"]), 5)
        self.assertEqual(len(sched["joins"]), 4)

        q_durs = sched["quantized_durations_s"]
        q_frames = sched["quantized_durations_frames"]
        trans_s = [j["xfade_duration_s"] for j in sched["joins"]]
        trans_frames = [j["xfade_duration_frames"] for j in sched["joins"]]

        # Verify 0.4 * min(D_{i-1}, D_i) clamping on joins adjacent to 0.5s clip
        # 0.4 * 0.5s = 0.2s -> 4.8 frames -> floor = 4 frames
        self.assertEqual(trans_frames[0], 4)
        self.assertEqual(trans_frames[1], 4)

        # Verify every transition obeys the cap and exact frame quantization
        for i, j in enumerate(sched["joins"]):
            cap = 0.4 * min(q_durs[i], q_durs[i + 1])
            self.assertLessEqual(j["xfade_duration_s"], cap + 1e-12)
            self.assertTrue(
                math.isclose(
                    j["xfade_duration_s"] * fps,
                    j["xfade_duration_frames"],
                    abs_tol=1e-9,
                )
            )
            self.assertTrue(
                math.isclose(
                    j["xfade_offset_s"] * fps,
                    j["xfade_offset_frames"],
                    abs_tol=1e-9,
                )
            )

        # Verify recurrence relation step-by-step and zero drift
        accum = q_durs[0]
        for i, j in enumerate(sched["joins"]):
            expected_offset = accum - j["xfade_duration_s"]
            self.assertAlmostEqual(j["xfade_offset_s"], expected_offset, places=12)
            accum = expected_offset + q_durs[i + 1]

        expected_total_frames = sum(q_frames) - sum(trans_frames)
        expected_total_s = sum(q_durs) - sum(trans_s)
        self.assertEqual(sched["total_frames"], expected_total_frames)
        self.assertAlmostEqual(sched["total_duration_s"], expected_total_s, places=12)
        self.assertAlmostEqual(sched["total_duration_s"], accum, places=12)

        # Verify per-clip tpad_stop_duration_s matches outgoing transition (0 for last)
        for i in range(4):
            self.assertAlmostEqual(
                sched["clips"][i]["tpad_stop_duration_s"], trans_s[i], places=12
            )
        self.assertEqual(sched["clips"][4]["tpad_stop_duration_s"], 0.0)

    def test_otio_schema_validity_and_write(self) -> None:
        clips = [
            {"shot_id": "s01", "path": "/tmp/s01.mp4", "duration_s": 3.0},
            {"shot_id": "s02", "path": "/tmp/s02.mp4", "duration_s": 2.5},
            {"shot_id": "s03", "path": "/tmp/s03.mp4", "duration_s": 4.0},
        ]
        audio_tracks = {
            "Dialogue": [
                {"name": "d01", "path": "/tmp/d01.wav", "duration_s": 2.8, "start_s": 0.0},
                {"name": "d02", "path": "/tmp/d02.wav", "duration_s": 3.0, "start_s": 3.5},
            ],
            "SFX": [
                {"name": "thunder", "path": "/tmp/thunder.wav", "duration_s": 1.5, "start_s": 2.0}
            ],
            "BGM": [
                {"name": "theme", "path": "/tmp/theme.wav", "duration_s": 9.0, "start_s": 0.0}
            ],
        }
        doc = build_otio_timeline(
            episode_id="shiva_ep01",
            clips=clips,
            transitions=[0.35, 0.35],
            audio_tracks=audio_tracks,
            fps=24.0,
        )

        self.assertEqual(doc["OTIO_SCHEMA"], "Timeline.1")
        self.assertEqual(doc["global_start_time"]["OTIO_SCHEMA"], "RationalTime.1")
        self.assertEqual(doc["global_start_time"]["rate"], 24.0)
        self.assertEqual(doc["tracks"]["OTIO_SCHEMA"], "Stack.1")

        tracks = doc["tracks"]["children"]
        track_names = [t["name"] for t in tracks]
        self.assertEqual(track_names, ["Video", "Dialogue", "SFX", "BGM"])
        for t in tracks:
            self.assertEqual(t["OTIO_SCHEMA"], "Track.1")

        video_children = tracks[0]["children"]
        schemas = [c["OTIO_SCHEMA"] for c in video_children]
        self.assertEqual(
            schemas, ["Clip.2", "Transition.1", "Clip.2", "Transition.1", "Clip.2"]
        )

        first_clip = video_children[0]
        self.assertEqual(first_clip["source_range"]["OTIO_SCHEMA"], "TimeRange.1")
        self.assertEqual(
            first_clip["source_range"]["duration"]["OTIO_SCHEMA"], "RationalTime.1"
        )
        media_ref = first_clip["media_references"]["DEFAULT_MEDIA"]
        self.assertEqual(media_ref["OTIO_SCHEMA"], "ExternalReference.1")
        self.assertEqual(media_ref["target_url"], "file:///tmp/s01.mp4")

        # Write to disk and verify byte-valid UTF-8 JSON round-trip
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "shiva_ep01.otio"
            written = write_otio(doc, out_path)
            self.assertEqual(written, out_path)
            self.assertTrue(out_path.is_file())
            reloaded = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(reloaded["OTIO_SCHEMA"], "Timeline.1")
            self.assertEqual(len(reloaded["tracks"]["children"]), 4)

    def test_ffmpeg_master_filtergraph_with_ass_loudnorm_sidechain(self) -> None:
        video_clips = [
            {"path": "/tmp/v1.mp4", "duration_s": 3.0},
            {"path": "/tmp/v2.mp4", "duration_s": 2.5},
            {"path": "/tmp/v3.mp4", "duration_s": 4.0},
        ]
        dialogue_wavs = ["/tmp/d1.wav", "/tmp/d2.wav"]

        for profile, expected in DELIVERY_PROFILES.items():
            with self.subTest(profile=profile):
                fg = build_ffmpeg_master_filtergraph(
                    video_clips=video_clips,
                    dialogue_wavs=dialogue_wavs,
                    bgm_wav="/tmp/bgm.wav",
                    sfx_wav="/tmp/sfx.wav",
                    transitions_s=[0.35, 0.35],
                    delivery_profile=profile,
                    subtitle_ass="/tmp/subs_hi.ass",
                    fontsdir="/usr/share/fonts/truetype/noto",
                )

                vfg = fg["video_filtergraph"]
                afg1 = fg["audio_filtergraph_pass1"]
                afg2 = fg["audio_filtergraph_pass2_template"]

                # Video checks: tpad, chained xfade, ass + fontsdir
                self.assertIn("tpad=stop_mode=clone:stop_duration=", vfg)
                self.assertEqual(vfg.count("xfade=transition="), 2)
                self.assertIn(
                    "ass=/tmp/subs_hi.ass:fontsdir=/usr/share/fonts/truetype/noto[vout]",
                    vfg,
                )

                # Audio checks: 48k stereo float, highpass 85, asplit, sidechain, amix, loudnorm
                self.assertIn(
                    "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
                    afg1,
                )
                self.assertIn("highpass=f=85,asplit=2[narr_mix][narr_sc]", afg1)
                self.assertIn(
                    "sidechaincompress=threshold=0.025:ratio=6:attack=18:release=320",
                    afg1,
                )
                self.assertIn("amix=inputs=3", afg1)
                self.assertIn("normalize=0[a_pre_norm]", afg1)
                self.assertIn(
                    f"loudnorm=I={expected['I']}:TP={expected['TP']}:LRA={expected['LRA']}:print_format=json",
                    afg1,
                )
                self.assertIn("linear=true", afg2)

        # Verify concrete Pass-2 formatter
        p2 = format_loudnorm_pass2(
            "youtube_14lufs",
            {
                "input_i": "-18.2",
                "input_tp": "-3.1",
                "input_lra": "6.4",
                "input_thresh": "-28.5",
                "target_offset": "0.3",
            },
        )
        self.assertIn("loudnorm=I=-14.0:TP=-1.5:LRA=11.0", p2)
        self.assertIn("measured_I=-18.2", p2)
        self.assertIn("linear=true", p2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
