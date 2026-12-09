#!/usr/bin/env python3
"""
tests/test_p32_studio_wiring.py — Kit v123.0.0 EpisodeStudio Polish Wiring Tests
==============================================================================
Verifies the 4 backward-compatible polish upgrades wired into `episode_studio.py`:
  1. Declarative 2.5D head-turns on `ShotBeat` (`head_yaw_start_deg`,
     `head_yaw_end_deg`, `head_pitch_deg`) via `mesh_deform_rig_25d.apply_head_turn_25d`.
  2. Per-actor ambient lighting wash & edge light-wrap (`actor_light_wrap=True`)
     via `anime_satsuei_optics.apply_actor_lighting_wash_and_wrap`.
  3. *Iro-Tore* colored lineart toggle (`iro_tore=None` -> True for
     `style_profile="theatrical_anime"`, else False; passed in `specs1`/`specs2`).
  4. Optional 10-bit HEVC export (`video_bit_depth=10` -> `libx265`,
     `yuv420p10le`, `hvc1`, verified via `ffprobe`).
  5. Manifest recording of `actor_light_wrap`, `iro_tore`, and `video_bit_depth`.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import anime_satsuei_optics as aso
import episode_studio as es
import mesh_deform_rig_25d as mdr25


def _ffprobe_video_stream(mp4_path: Path) -> dict:
    """Return the first video stream JSON dict from ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=codec_name,codec_tag_string,pix_fmt,width,height",
        "-of", "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    if not streams:
        raise AssertionError(f"No video stream found in {mp4_path}")
    return streams[0]


class TestP32StudioWiring(unittest.TestCase):
    """End-to-end and unit tests for Kit v123.0.0 EpisodeStudio polish wiring."""

    def test_01_head_bbox_helper_and_shotbeat_defaults(self) -> None:
        """ShotBeat preserves 100% backward-compatible defaults and alpha bbox helper works."""
        sb = es.ShotBeat(shot_id="s0", duration_s=1.0, actor="rama", clip="heroic_march_stride")
        self.assertEqual(sb.head_yaw_start_deg, 0.0)
        self.assertEqual(sb.head_yaw_end_deg, 0.0)
        self.assertEqual(sb.head_pitch_deg, 0.0)

        # Synthetic character cel: alpha blob in y=[60..460), x=[180..360)
        cel = np.zeros((500, 500, 4), dtype=np.uint8)
        cel[60:460, 180:360, :] = 255
        bbox = es._derive_head_bbox_from_alpha(cel)
        self.assertIsNotNone(bbox)
        x0, y0, x1, y1 = bbox  # type: ignore[misc]
        self.assertEqual(y0, 60)
        # Top 40% of 400px height = 160px -> y1 == 220
        self.assertAlmostEqual(y1, 220, delta=2)
        # Centered horizontally around centroid x=269.5
        self.assertAlmostEqual(0.5 * (x0 + x1), 269.5, delta=2.0)

        # Empty cel returns None safely
        self.assertIsNone(es._derive_head_bbox_from_alpha(np.zeros((64, 64, 4), dtype=np.uint8)))

    def test_02_head_turn_light_wrap_dawn_sakuga_libass_zero_black_white(self) -> None:
        """Render ShotBeat with 2.5D head-turn sweep, actor_light_wrap=True, dawn_sakuga, libass."""
        studio = es.EpisodeStudio(width=640, height=360, fps=24, workers=2)
        shot = es.ShotBeat(
            shot_id="p32_dawn_turn",
            duration_s=1.0,
            actor="rama",
            clip="heroic_march_stride",
            framing="MS",
            actor_xy=(160, 40),
            actor_size=300,
            head_yaw_start_deg=-25.0,
            head_yaw_end_deg=25.0,
            head_pitch_deg=4.0,
            subtitle="Dharma stands unwavering at dawn.",
        )

        with tempfile.TemporaryDirectory(prefix="p32_test_8bit_") as tmpdir:
            out_mp4 = Path(tmpdir) / "dawn_turn.mp4"
            out_strip = Path(tmpdir) / "dawn_turn_strip.png"

            with (
                mock.patch.object(
                    mdr25, "apply_head_turn_25d", wraps=mdr25.apply_head_turn_25d
                ) as spy_head_turn,
                mock.patch.object(
                    aso,
                    "apply_actor_lighting_wash_and_wrap",
                    wraps=aso.apply_actor_lighting_wash_and_wrap,
                ) as spy_wrap,
            ):
                manifest = studio.render_episode(
                    [shot],
                    out_mp4=out_mp4,
                    out_strip=out_strip,
                    strict_qa=False,
                    subtitle_mode="libass",
                    satsuei_preset="dawn_sakuga",
                    style_profile="warm_crayon",
                    actor_light_wrap=True,
                    use_frame_cache=True,
                )

            # Head-turn & light-wrap were actively invoked
            self.assertGreaterEqual(spy_head_turn.call_count, 2)
            yaw_calls = [c.kwargs["yaw_deg"] for c in spy_head_turn.call_args_list]
            self.assertAlmostEqual(yaw_calls[0], -25.0, places=3)
            self.assertAlmostEqual(yaw_calls[-1], 25.0, places=3)
            self.assertGreaterEqual(spy_wrap.call_count, 2)

            # Output MP4 & strip exist and are non-empty
            self.assertTrue(out_mp4.exists())
            self.assertGreater(out_mp4.stat().st_size, 1024)
            self.assertTrue(out_strip.exists())

            # Zero pure black / pure white pixels in warm_crayon
            self.assertEqual(manifest["pure_black_pixels"], 0)
            self.assertEqual(manifest["pure_white_pixels"], 0)

            # Manifest records all 3 new fields accurately
            self.assertIs(manifest["actor_light_wrap"], True)
            self.assertIs(manifest["iro_tore"], False)
            self.assertEqual(manifest["video_bit_depth"], 8)
            self.assertEqual(manifest["satsuei_preset"], "dawn_sakuga")
            self.assertEqual(manifest["subtitle_mode"], "libass")

            # Verify default 8-bit H.264 stream via ffprobe
            stream = _ffprobe_video_stream(out_mp4)
            self.assertEqual(stream["codec_name"], "h264")
            self.assertEqual(stream["pix_fmt"], "yuv420p")

    def test_03_hevc_10bit_export_and_theatrical_iro_tore(self) -> None:
        """video_bit_depth=10 produces valid 10-bit yuv420p10le HEVC MP4 + default iro_tore=True for theatrical_anime."""
        studio = es.EpisodeStudio(width=640, height=360, fps=24, workers=2)
        shot = es.ShotBeat(
            shot_id="p32_10bit_hevc",
            duration_s=0.75,
            actor="rama",
            clip="heroic_march_stride",
            framing="MS",
            actor_xy=(160, 40),
            actor_size=300,
            subtitle="Ten-bit theatrical mastering.",
        )

        captured_specs: list[dict] = []
        orig_render_seq = es.pvr.render_character_sequence_with_sockets

        def _spy_render_seq(specs, *args, **kwargs):
            captured_specs.extend(specs)
            return orig_render_seq(specs, *args, **kwargs)

        with tempfile.TemporaryDirectory(prefix="p32_test_10bit_") as tmpdir:
            out_mp4 = Path(tmpdir) / "hevc_10bit.mp4"
            out_strip = Path(tmpdir) / "hevc_10bit_strip.png"

            with mock.patch.object(
                es.pvr, "render_character_sequence_with_sockets", side_effect=_spy_render_seq
            ):
                manifest = studio.render_episode(
                    [shot],
                    out_mp4=out_mp4,
                    out_strip=out_strip,
                    strict_qa=False,
                    subtitle_mode="libass",
                    satsuei_preset="dawn_sakuga",
                    style_profile="theatrical_anime",
                    actor_light_wrap=True,
                    iro_tore=None,  # defaults to True for theatrical_anime
                    video_bit_depth=10,
                    use_frame_cache=True,
                )

            self.assertTrue(out_mp4.exists())
            self.assertGreater(out_mp4.stat().st_size, 1024)

            # iro_tore=True propagated into every spec dict
            self.assertGreater(len(captured_specs), 0)
            self.assertTrue(all(sp.get("iro_tore") is True for sp in captured_specs))

            # Manifest fields
            self.assertIs(manifest["actor_light_wrap"], True)
            self.assertIs(manifest["iro_tore"], True)
            self.assertEqual(manifest["video_bit_depth"], 10)

            # Verify 10-bit HEVC (yuv420p10le + hvc1) via ffprobe
            stream = _ffprobe_video_stream(out_mp4)
            self.assertEqual(stream["codec_name"], "hevc")
            self.assertEqual(stream["pix_fmt"], "yuv420p10le")
            self.assertEqual(stream.get("codec_tag_string"), "hvc1")

    def test_04_invalid_bit_depth_raises(self) -> None:
        """Unsupported video_bit_depth raises ValueError."""
        studio = es.EpisodeStudio(width=640, height=360, fps=24, workers=1)
        shot = es.ShotBeat(shot_id="s_bad", duration_s=0.5, actor="rama", clip="heroic_march_stride")
        with tempfile.TemporaryDirectory(prefix="p32_test_bad_") as tmpdir:
            with self.assertRaises(ValueError):
                studio.render_episode(
                    [shot],
                    out_mp4=Path(tmpdir) / "bad.mp4",
                    out_strip=Path(tmpdir) / "bad.png",
                    strict_qa=False,
                    video_bit_depth=12,
                )


if __name__ == "__main__":
    unittest.main()
