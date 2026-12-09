#!/usr/bin/env python3
"""
tests/test_v132_fx_placement_strict.py — Kit v132.0.0 Strict Pixel-Verified FX Placement Suite
==============================================================================================
Rigorous pixel-measuring unittest suite verifying all Kit v132.0.0 FX placement,
directional facing, split-depth layering, aspect-ratio coverage, temporal gating,
and camera-panning codec-safety invariants:

  1. `test_01_offcenter_spatial_anchoring`:
     Off-center two-shot (`rama` left, `ravana` right) verifying spatial anchoring of
     `ukiyoe_brushwork_slash`, `nagapasha_bind`, `kavacha_barrier`, and `yajna_fire`.
  2. `test_02_left_facing_directional_fx`:
     Solo left-facing `rama` (`view="side_left"`) verifying `arrow_release` and
     `ukiyoe_brushwork_slash` project to the LEFT of Rama's torso/back.
  3. `test_03_split_depth_and_universal_fx_binder_halo`:
     Split-depth bridge API (`is_split_depth_vfx`, `get_vfx_depth_layer`) and
     `universal_fx_binder` halo placement for `divine_mandala_seal` near head/upper chest.
  4. `test_04_aspect_ratio_9x16_and_1x1_clean`:
     Full-bleed 9:16 portrait (`1080x1920`) and 1:1 square (`1080x1080`) coverage
     with strict warm-crayon `[10, 244]` codec-safe RGB clamping.
  5. `test_05_temporal_vfx_windows_and_combat_gating`:
     3-tuple `(start_s, end_s, tokens)` gating, 2-tuple `(t_s, [])` clearing, and
     pre-impact `yutapon_debris` gating under `CombatBeatTimeline`.
  6. `test_06_yutapon_debris_pan_no_double_warp_and_codec_safe`:
     Panning camera + `yutapon_debris` + `CombatBeatTimeline` verifying 0 pure
     black/white pixels and valid MP4 container/stream output via `ffprobe`.
"""

from __future__ import annotations

import contextlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import episode_studio as es
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import sakuga_combat_vfx as scv
import svg_vfx_overlay_bridge as bridge


STATIC_CAM = mcc.CameraMoveV101(
    pan_start_xy=(0.0, 0.0),
    pan_end_xy=(0.0, 0.0),
    zoom_start=1.0,
    zoom_end=1.0,
    roll_start_deg=0.0,
    roll_end_deg=0.0,
    handheld_amp_px=0.0,
)


class _TeeStdinProxy:
    """Transparently tee raw RGB24 bytes written to ffmpeg stdin for bit-exact frame capture."""

    def __init__(self, real_stdin: Any, sink: bytearray) -> None:
        self._real = real_stdin
        self._sink = sink

    def write(self, data: bytes | bytearray | memoryview) -> int:
        self._sink.extend(data)
        return self._real.write(data)

    def flush(self) -> None:
        self._real.flush()

    def close(self) -> None:
        self._real.close()

    def __getattr__(self, name: str) -> Any:
        return getattr(self._real, name)


@contextlib.contextmanager
def _capture_episode_raw_rgb_frames(
    width: int,
    height: int,
) -> Iterator[List[np.ndarray]]:
    """
    Context manager that intercepts `episode_studio.subprocess.Popen` for the rawvideo
    ffmpeg encode pipe, preserving real MP4 encoding while returning bit-exact RGB frames.
    """
    raw_buf = bytearray()
    frames_out: List[np.ndarray] = []
    orig_popen = es.subprocess.Popen

    def _wrapped_popen(cmd: Any, *args: Any, **kwargs: Any) -> Any:
        proc = orig_popen(cmd, *args, **kwargs)
        is_raw_ffmpeg = (
            isinstance(cmd, (list, tuple))
            and len(cmd) > 3
            and str(cmd[0]) == "ffmpeg"
            and "rawvideo" in cmd
            and getattr(proc, "stdin", None) is not None
        )
        if is_raw_ffmpeg:
            proc.stdin = _TeeStdinProxy(proc.stdin, raw_buf)
        return proc

    es.subprocess.Popen = _wrapped_popen  # type: ignore[assignment]
    try:
        yield frames_out
    finally:
        es.subprocess.Popen = orig_popen  # type: ignore[assignment]
        frame_bytes = int(width) * int(height) * 3
        if frame_bytes > 0 and len(raw_buf) >= frame_bytes:
            n_frames = len(raw_buf) // frame_bytes
            arr = np.frombuffer(raw_buf[: n_frames * frame_bytes], dtype=np.uint8)
            arr = arr.reshape((n_frames, int(height), int(width), 3)).copy()
            frames_out.extend([arr[i] for i in range(n_frames)])


def _ffprobe_video_stream(mp4_path: Path) -> Dict[str, Any]:
    """Return the first video stream metadata dict from ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=codec_name,pix_fmt,width,height,nb_frames",
        "-of",
        "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    if not streams:
        raise AssertionError(f"No video stream found in {mp4_path}")
    return streams[0]


def _render_shots_capture(
    shots: Sequence[es.ShotBeat],
    *,
    width: int = 640,
    height: int = 360,
    fps: int = 12,
    proportion_mode: str = "storybook",
    use_frame_cache: bool = True,
    probe_mp4: bool = False,
) -> Dict[str, Any]:
    """Render shots through EpisodeStudio and return bit-exact RGB frames, manifest, and optional ffprobe metadata."""
    studio = es.EpisodeStudio(
        width=width,
        height=height,
        fps=fps,
        workers=2,
        proportion_mode=proportion_mode,
    )
    with tempfile.TemporaryDirectory(prefix="v132_fx_strict_") as tmpdir:
        out_mp4 = Path(tmpdir) / "test_v132.mp4"
        out_strip = Path(tmpdir) / "test_v132_strip.png"
        with _capture_episode_raw_rgb_frames(width, height) as frames:
            manifest = studio.render_episode(
                list(shots),
                out_mp4=out_mp4,
                out_strip=out_strip,
                strict_qa=False,
                subtitle_mode="pil",
                enable_audio_mastering=False,
                style_profile="warm_crayon",
                use_frame_cache=use_frame_cache,
            )
        mp4_exists = out_mp4.exists()
        mp4_size = out_mp4.stat().st_size if mp4_exists else 0
        stream_info = _ffprobe_video_stream(out_mp4) if (probe_mp4 and mp4_exists) else None
    return {
        "frames": frames,
        "manifest": manifest,
        "mp4_exists": mp4_exists,
        "mp4_size": mp4_size,
        "stream": stream_info,
    }


def _compute_diff_metrics(
    img_a: np.ndarray,
    img_b: np.ndarray,
    *,
    threshold: float = 8.0,
) -> Dict[str, Any]:
    """
    Compute per-pixel RGB diff metrics between two HxWx3 (or HxWx4) uint8 images.
    Returns mean_abs_diff, active pixel count, weighted centroid (cx, cy), and bbox.
    """
    a = img_a[:, :, :3].astype(np.float32)
    b = img_b[:, :, :3].astype(np.float32)
    abs_diff = np.abs(a - b)
    mean_abs_diff = float(np.mean(abs_diff))
    diff_mag = np.max(abs_diff, axis=2)
    mask = diff_mag > float(threshold)
    count = int(mask.sum())
    if count == 0:
        return {
            "mean_abs_diff": mean_abs_diff,
            "count": 0,
            "cx": None,
            "cy": None,
            "x_min": None,
            "x_max": None,
            "y_min": None,
            "y_max": None,
        }
    ys, xs = np.nonzero(mask)
    weights = diff_mag[ys, xs].astype(np.float64)
    w_sum = float(weights.sum())
    cx = float((xs.astype(np.float64) * weights).sum() / w_sum)
    cy = float((ys.astype(np.float64) * weights).sum() / w_sum)
    return {
        "mean_abs_diff": mean_abs_diff,
        "count": count,
        "cx": cx,
        "cy": cy,
        "x_min": int(xs.min()),
        "x_max": int(xs.max()),
        "y_min": int(ys.min()),
        "y_max": int(ys.max()),
    }


class TestV132FxPlacementStrict(unittest.TestCase):
    """Strict pixel-measuring test suite for Kit v132.0.0 FX placement & gating."""

    def setUp(self) -> None:
        bridge.clear_vfx_cache()

    def test_01_offcenter_spatial_anchoring(self) -> None:
        """Verify off-center spatial anchoring of slash, bind, barrier, and ground-plane yajna fire."""
        W, H, FPS = 640, 360, 12
        actor1_xy = (80, 40)
        actor2_xy = (400, 40)
        actor_size = 260
        ground_y_px = 310
        rama_torso_x = actor1_xy[0] + actor_size * 0.5  # 210.0 px (left half)

        def _make_two_shot(shot_id: str, vfx_fx: Optional[List[str]]) -> es.ShotBeat:
            return es.ShotBeat(
                shot_id=shot_id,
                duration_s=0.5,
                actor="rama",
                clip="living_breathing_idle",
                view="3/4",
                emotion="determined",
                actor_xy=actor1_xy,
                actor_size=actor_size,
                framing="MS",
                ground_y_px=ground_y_px,
                actor2="ravana",
                clip2="living_breathing_idle",
                emotion2="fierce",
                actor2_xy=actor2_xy,
                cam_move=STATIC_CAM,
                vfx_fx=vfx_fx,
                proportion_mode="storybook",
            )

        base_res = _render_shots_capture(
            [_make_two_shot("v132_t1_base", None)],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )
        base_frames = base_res["frames"]
        self.assertGreaterEqual(len(base_frames), 4)
        mid_idx = len(base_frames) // 2
        base_mid = base_frames[mid_idx]

        # 1a. ukiyoe_brushwork_slash must track off-center Rama on the left half (< 0.50 * W)
        slash_res = _render_shots_capture(
            [_make_two_shot("v132_t1_slash", ["ukiyoe_brushwork_slash"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )
        slash_diff = _compute_diff_metrics(slash_res["frames"][mid_idx], base_mid)
        self.assertGreater(
            slash_diff["count"],
            50,
            f"ukiyoe_brushwork_slash rendered too few diff pixels ({slash_diff['count']})",
        )
        self.assertLess(
            slash_diff["cx"],
            0.50 * W,
            f"ukiyoe_brushwork_slash centroid X={slash_diff['cx']:.1f} must be on left half "
            f"(< {0.50 * W:.1f}, tracking Rama, not stuck at screen center)",
        )

        # 1b. nagapasha_bind must bind target Ravana on the right half (> 0.55 * W)
        bind_res = _render_shots_capture(
            [_make_two_shot("v132_t1_bind", ["nagapasha_bind"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )
        bind_diff = _compute_diff_metrics(bind_res["frames"][mid_idx], base_mid)
        self.assertGreater(
            bind_diff["count"],
            50,
            f"nagapasha_bind rendered too few diff pixels ({bind_diff['count']})",
        )
        self.assertGreater(
            bind_diff["cx"],
            0.55 * W,
            f"nagapasha_bind centroid X={bind_diff['cx']:.1f} must be on right half "
            f"(> {0.55 * W:.1f}, binding target Ravana, not caster Rama)",
        )

        # 1c. kavacha_barrier must stay centered within 45 px of Rama's torso X
        barrier_res = _render_shots_capture(
            [_make_two_shot("v132_t1_barrier", ["kavacha_barrier"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )
        barrier_diff = _compute_diff_metrics(barrier_res["frames"][mid_idx], base_mid)
        self.assertGreater(
            barrier_diff["count"],
            50,
            f"kavacha_barrier rendered too few diff pixels ({barrier_diff['count']})",
        )
        self.assertLessEqual(
            abs(barrier_diff["cx"] - rama_torso_x),
            45.0,
            f"kavacha_barrier centroid X={barrier_diff['cx']:.1f} drifted > 45px from "
            f"Rama torso X={rama_torso_x:.1f}",
        )

        # 1d. yajna_fire diff bottom Y must reach within 25 px of ground plane (y >= 285 at ground_y_px=310)
        fire_res = _render_shots_capture(
            [_make_two_shot("v132_t1_yajna", ["yajna_fire"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )
        fire_diff = _compute_diff_metrics(fire_res["frames"][mid_idx], base_mid)
        self.assertGreater(
            fire_diff["count"],
            50,
            f"yajna_fire rendered too few diff pixels ({fire_diff['count']})",
        )
        self.assertGreaterEqual(
            fire_diff["y_max"],
            ground_y_px - 25,
            f"yajna_fire diff bottom y_max={fire_diff['y_max']} did not reach within 25px of "
            f"ground_y_px={ground_y_px} (expected >= {ground_y_px - 25})",
        )

    def test_02_left_facing_directional_fx(self) -> None:
        """Verify arrow_release and ukiyoe_brushwork_slash project LEFT for side_left Rama."""
        W, H, FPS = 640, 360, 12
        actor_xy = (260, 40)
        actor_size = 260
        torso_cx = actor_xy[0] + actor_size * 0.5  # 390.0 px
        rama_right_back_x = torso_cx + 15.0  # 405.0 px (right-side back for left-facing Rama)

        def _make_solo(shot_id: str, clip: str, vfx_fx: Optional[List[str]]) -> es.ShotBeat:
            return es.ShotBeat(
                shot_id=shot_id,
                duration_s=1.0,
                actor="rama",
                clip=clip,
                view="side_left",
                actor_facing=-1,
                emotion="determined",
                actor_xy=actor_xy,
                actor_size=actor_size,
                framing="MS",
                cam_move=STATIC_CAM,
                vfx_fx=vfx_fx,
                proportion_mode="storybook",
            )

        # 2a. arrow_release with bow_draw_aim_release: diff centroid MUST be LEFT of Rama's torso centerline
        bow_base = _render_shots_capture(
            [_make_solo("v132_t2_bow_base", "bow_draw_aim_release", None)],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )["frames"]
        bow_fx = _render_shots_capture(
            [_make_solo("v132_t2_bow_fx", "bow_draw_aim_release", ["arrow_release"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )["frames"]
        self.assertEqual(len(bow_base), len(bow_fx))

        # Pick peak arrow_release frame across the release window (u_shot in [0.50, 0.92])
        best_arrow_diff: Optional[Dict[str, Any]] = None
        for idx in range(len(bow_fx) // 2, len(bow_fx)):
            d = _compute_diff_metrics(bow_fx[idx], bow_base[idx])
            if best_arrow_diff is None or d["count"] > best_arrow_diff["count"]:
                best_arrow_diff = d
        assert best_arrow_diff is not None
        self.assertGreater(
            best_arrow_diff["count"],
            20,
            f"arrow_release produced no visible diff pixels (count={best_arrow_diff['count']})",
        )
        self.assertLess(
            best_arrow_diff["cx"],
            torso_cx,
            f"arrow_release diff centroid X={best_arrow_diff['cx']:.1f} must be LEFT of "
            f"Rama torso centerline ({torso_cx:.1f}) when facing side_left",
        )

        # 2b. ukiyoe_brushwork_slash: diff centroid MUST be LEFT of Rama's right-side back
        slash_base = _render_shots_capture(
            [_make_solo("v132_t2_slash_base", "sword_diagonal_slash", None)],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )["frames"]
        slash_fx = _render_shots_capture(
            [_make_solo("v132_t2_slash_fx", "sword_diagonal_slash", ["ukiyoe_brushwork_slash"])],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
        )["frames"]
        mid_idx = len(slash_fx) // 2
        slash_diff = _compute_diff_metrics(slash_fx[mid_idx], slash_base[mid_idx])
        self.assertGreater(
            slash_diff["count"],
            50,
            f"ukiyoe_brushwork_slash rendered too few diff pixels ({slash_diff['count']})",
        )
        self.assertLess(
            slash_diff["cx"],
            rama_right_back_x,
            f"ukiyoe_brushwork_slash diff centroid X={slash_diff['cx']:.1f} must be LEFT of "
            f"Rama's right-side back ({rama_right_back_x:.1f}) when facing side_left",
        )

    def test_03_split_depth_and_universal_fx_binder_halo(self) -> None:
        """Verify split-depth bridge queries and universal_fx_binder halo head/chest anchoring."""
        self.assertTrue(
            hasattr(bridge, "is_split_depth_vfx"),
            "svg_vfx_overlay_bridge.is_split_depth_vfx must be implemented in Kit v132.0.0",
        )
        self.assertIs(bridge.is_split_depth_vfx("kavacha_barrier"), True)
        self.assertIs(bridge.is_split_depth_vfx("nagapasha_bind"), True)
        self.assertEqual(bridge.get_vfx_depth_layer("vajra_sky_storm"), "bg")

        w, h = 512, 512
        svg_fx = pqa.quick_character(
            "rama",
            view="side_left",
            width=w,
            height=h,
            phase=0.5,
            proportion_mode="storybook",
            actor_fx_stack=["divine_mandala_seal"],
        )
        svg_base = pqa.quick_character(
            "rama",
            view="side_left",
            width=w,
            height=h,
            phase=0.5,
            proportion_mode="storybook",
        )
        rgba_fx = pvr.rasterize_svg_rgba_fast(svg_fx, w, h, prebake_rim=False, use_cache=False)
        rgba_base = pvr.rasterize_svg_rgba_fast(svg_base, w, h, prebake_rim=False, use_cache=False)

        diff = _compute_diff_metrics(rgba_fx, rgba_base)
        self.assertGreater(
            diff["count"],
            80,
            f"divine_mandala_seal actor_fx_stack rendered too few diff pixels ({diff['count']})",
        )
        self.assertLess(
            diff["cy"],
            235.0,
            f"divine_mandala_seal diff centroid Y={diff['cy']:.1f} must be near Rama's "
            f"head/upper chest (y < 235, not stuck at waist y > 300)",
        )

    def test_04_aspect_ratio_9x16_and_1x1_clean(self) -> None:
        """Verify 9:16 portrait and 1:1 square overlays have full-bleed coverage and codec-safe RGB."""
        # 4a. speed_lines_radial at 1080x1920: visible pixels in bottom band (y > 1750)
        sl_arr = bridge.render_vfx_overlay_rgba("speed_lines_radial", 1080, 1920, phase=0.5, seed=42)
        self.assertIsNotNone(sl_arr, "speed_lines_radial returned None at 1080x1920")
        assert sl_arr is not None
        self.assertEqual(sl_arr.shape, (1920, 1080, 4))
        bottom_vis = int((sl_arr[1751:, :, 3] > 0).sum())
        self.assertGreater(
            bottom_vis,
            20,
            f"speed_lines_radial at 1080x1920 has dead zone in bottom band y > 1750 (visible={bottom_vis} px)",
        )
        sl_vis_rgb = sl_arr[:, :, :3][sl_arr[:, :, 3] > 0]
        self.assertGreaterEqual(int(sl_vis_rgb.min()), 10)
        self.assertLessEqual(int(sl_vis_rgb.max()), 244)

        # 4b. ukiyoe_brushwork_slash at 1080x1920 (centered): visible pixels and [10, 244] clamp
        slash_arr = bridge.render_vfx_overlay_rgba(
            "ukiyoe_brushwork_slash",
            1080,
            1920,
            phase=0.5,
            seed=42,
            impact_xy=(0.5, 0.5),
        )
        self.assertIsNotNone(slash_arr, "ukiyoe_brushwork_slash returned None at 1080x1920")
        assert slash_arr is not None
        self.assertEqual(slash_arr.shape, (1920, 1080, 4))
        slash_vis = slash_arr[:, :, 3] > 0
        self.assertGreater(
            int(slash_vis.sum()),
            50,
            f"ukiyoe_brushwork_slash at 1080x1920 rendered nearly empty ({int(slash_vis.sum())} px)",
        )
        slash_rgb = slash_arr[:, :, :3][slash_vis]
        self.assertGreaterEqual(int(slash_rgb.min()), 10)
        self.assertLessEqual(int(slash_rgb.max()), 244)

        # 4c. sakuga_polarity_impact_frame at 1080x1080 (1:1 square): full top-to-bottom span
        sq_arr = bridge.render_vfx_overlay_rgba(
            "sakuga_polarity_impact_frame",
            1080,
            1080,
            phase=0.5,
            seed=42,
        )
        self.assertIsNotNone(sq_arr, "sakuga_polarity_impact_frame returned None at 1080x1080")
        assert sq_arr is not None
        self.assertEqual(sq_arr.shape, (1080, 1080, 4))
        sq_vis = sq_arr[:, :, 3] > 0
        sq_ys = np.nonzero(sq_vis)[0]
        self.assertGreater(len(sq_ys), 100, "sakuga_polarity_impact_frame at 1080x1080 rendered empty")
        self.assertLess(
            int(sq_ys.min()),
            20,
            f"sakuga_polarity_impact_frame 1:1 top letterbox detected (y_min={int(sq_ys.min())})",
        )
        self.assertGreater(
            int(sq_ys.max()),
            1060,
            f"sakuga_polarity_impact_frame 1:1 bottom letterbox detected (y_max={int(sq_ys.max())})",
        )
        sq_rgb = sq_arr[:, :, :3][sq_vis]
        self.assertGreaterEqual(int(sq_rgb.min()), 10)
        self.assertLessEqual(int(sq_rgb.max()), 244)

    def test_05_temporal_vfx_windows_and_combat_gating(self) -> None:
        """Verify 3-tuple vfx_windows gating, 2-tuple clearing, and pre-impact yutapon_debris gating."""
        W, H, FPS = 320, 180, 12

        def _make_shot(
            shot_id: str,
            *,
            vfx_fx: Optional[List[str]] = None,
            vfx_windows: Any = None,
            combat_tl: Optional[scv.CombatBeatTimeline] = None,
        ) -> es.ShotBeat:
            return es.ShotBeat(
                shot_id=shot_id,
                duration_s=2.0,
                actor="rama",
                clip="living_breathing_idle",
                view="3/4",
                emotion="determined",
                actor_xy=(80, 20),
                actor_size=140,
                framing="MS",
                ground_y_px=155,
                cam_move=STATIC_CAM,
                vfx_fx=vfx_fx,
                vfx_windows=vfx_windows,
                combat_tl=combat_tl,
                proportion_mode="storybook",
            )

        base_frames = _render_shots_capture(
            [_make_shot("v132_t5_base")],
            width=W,
            height=H,
            fps=FPS,
        )["frames"]
        self.assertEqual(len(base_frames), 24)

        # 5a. 3-tuple window [(0.6, 1.2, ["ukiyoe_brushwork_slash"])]
        win3_frames = _render_shots_capture(
            [_make_shot("v132_t5_win3", vfx_windows=[(0.6, 1.2, ["ukiyoe_brushwork_slash"])])],
            width=W,
            height=H,
            fps=FPS,
        )["frames"]
        self.assertEqual(len(win3_frames), 24)

        diff_t01 = _compute_diff_metrics(win3_frames[1], base_frames[1])["mean_abs_diff"]
        diff_t09 = _compute_diff_metrics(win3_frames[11], base_frames[11])["mean_abs_diff"]
        diff_t17 = _compute_diff_metrics(win3_frames[20], base_frames[20])["mean_abs_diff"]

        self.assertEqual(
            diff_t01,
            0.0,
            f"3-tuple vfx_windows leaked before start at t=0.1s (idx 1): mean_diff={diff_t01:.4f}",
        )
        self.assertGreater(
            diff_t09,
            2.0,
            f"3-tuple vfx_windows missing active slash at t=0.9s (idx 11): mean_diff={diff_t09:.4f}",
        )
        self.assertEqual(
            diff_t17,
            0.0,
            f"3-tuple vfx_windows leaked after end at t=1.7s (idx 20): mean_diff={diff_t17:.4f}",
        )

        # 5b. 2-tuple clearing [(0.4, ["ukiyoe_brushwork_slash"]), (1.0, [])]
        win2_frames = _render_shots_capture(
            [
                _make_shot(
                    "v132_t5_win2",
                    vfx_windows=[(0.4, ["ukiyoe_brushwork_slash"]), (1.0, [])],
                )
            ],
            width=W,
            height=H,
            fps=FPS,
        )["frames"]
        self.assertEqual(len(win2_frames), 24)

        diff_win2_on = _compute_diff_metrics(win2_frames[7], base_frames[7])["mean_abs_diff"]
        diff_win2_off = _compute_diff_metrics(win2_frames[16], base_frames[16])["mean_abs_diff"]
        self.assertGreater(
            diff_win2_on,
            2.0,
            f"2-tuple vfx_windows did not activate slash at t=0.58s (idx 7): mean_diff={diff_win2_on:.4f}",
        )
        self.assertEqual(
            diff_win2_off,
            0.0,
            f"2-tuple clearing (1.0, []) failed to turn OFF slash at t=1.33s (idx 16): mean_diff={diff_win2_off:.4f}",
        )

        # 5c. Combat-gated yutapon_debris with CombatBeatTimeline(impact_t_s=1.0)
        tl = scv.CombatBeatTimeline(impact_t_s=1.0)
        combat_base_frames = _render_shots_capture(
            [_make_shot("v132_t5_combat_base", vfx_fx=None, combat_tl=tl)],
            width=W,
            height=H,
            fps=FPS,
        )["frames"]
        combat_debris_frames = _render_shots_capture(
            [_make_shot("v132_t5_combat_debris", vfx_fx=["yutapon_debris"], combat_tl=tl)],
            width=W,
            height=H,
            fps=FPS,
        )["frames"]
        self.assertEqual(len(combat_debris_frames), 24)

        # t=0.2s (idx 2 = 0.167s, idx 3 = 0.25s) is strictly pre-impact (impact_t_s=1.0)
        pre_diff_idx2 = _compute_diff_metrics(
            combat_debris_frames[2], combat_base_frames[2]
        )["mean_abs_diff"]
        self.assertEqual(
            pre_diff_idx2,
            0.0,
            f"yutapon_debris leaked pre-impact at t~0.2s (idx 2): mean_diff={pre_diff_idx2:.4f}",
        )

        # Confirm debris DOES fire post-impact (t > 1.0s)
        post_max_diff = max(
            _compute_diff_metrics(combat_debris_frames[i], combat_base_frames[i])["mean_abs_diff"]
            for i in range(13, 19)
        )
        self.assertGreater(
            post_max_diff,
            0.05,
            f"yutapon_debris failed to render post-impact (max mean_diff={post_max_diff:.4f})",
        )

    def test_06_yutapon_debris_pan_no_double_warp_and_codec_safe(self) -> None:
        """Verify panning camera + yutapon_debris + CombatBeatTimeline produces codec-safe valid MP4."""
        W, H, FPS = 640, 360, 12
        pan_cam = mcc.CameraMoveV101(
            pan_start_xy=(-36.0, 0.0),
            pan_end_xy=(36.0, -6.0),
            zoom_start=1.02,
            zoom_end=1.10,
            roll_start_deg=0.0,
            roll_end_deg=0.0,
            handheld_amp_px=0.0,
        )
        tl = scv.CombatBeatTimeline(
            anticipation_s=(0.0, 0.15),
            strike_s=(0.15, 0.30),
            impact_t_s=0.30,
            follow_through_s=0.55,
        )
        shot = es.ShotBeat(
            shot_id="v132_t6_debris_pan",
            duration_s=1.0,
            actor="rama",
            clip="sword_diagonal_slash",
            view="3/4",
            emotion="fierce",
            actor_xy=(180, 40),
            actor_size=260,
            framing="MS",
            ground_y_px=310,
            cam_move=pan_cam,
            combat_tl=tl,
            vfx_fx=["yutapon_debris"],
            proportion_mode="storybook",
        )

        res = _render_shots_capture(
            [shot],
            width=W,
            height=H,
            fps=FPS,
            proportion_mode="storybook",
            probe_mp4=True,
        )
        manifest = res["manifest"]
        frames = res["frames"]
        stream = res["stream"]

        self.assertTrue(res["mp4_exists"], "Rendered MP4 was not created")
        self.assertGreater(res["mp4_size"], 1024, f"Rendered MP4 unexpectedly small ({res['mp4_size']} bytes)")
        self.assertEqual(len(frames), 12)

        # Strict warm-crayon codec-safe invariants: 0 pure black & 0 pure white pixels
        self.assertEqual(manifest.get("pure_black_pixels"), 0)
        self.assertEqual(manifest.get("pure_white_pixels"), 0)
        for idx, frame in enumerate(frames):
            rgb_sum = frame.astype(np.uint16).sum(axis=2)
            self.assertEqual(
                int((rgb_sum == 0).sum()),
                0,
                f"Frame {idx} contained pure black (0,0,0) pixels",
            )
            self.assertEqual(
                int((rgb_sum == 765).sum()),
                0,
                f"Frame {idx} contained pure white (255,255,255) pixels",
            )

        # Verify valid MP4 stream metadata via ffprobe
        self.assertIsNotNone(stream)
        assert stream is not None
        self.assertEqual(int(stream["width"]), W)
        self.assertEqual(int(stream["height"]), H)
        self.assertIn(stream["codec_name"], ("h264", "hevc"))


if __name__ == "__main__":
    unittest.main()
