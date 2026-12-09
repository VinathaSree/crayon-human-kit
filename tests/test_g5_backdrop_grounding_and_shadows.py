#!/usr/bin/env python3
"""
tests/test_g5_backdrop_grounding_and_shadows.py — Kit v128.0.0 G5 Verification Suite

Verifies:
  1. Backdrop camera metadata (`get_backdrop_camera_meta`) & zero water-walking invariant
     on `lanka_palace_court`, `palace_hall`, and `kurukshetra_battlefield`.
  2. 2-pass directional key-light cast shadow azimuth accuracy (within ±8° of projected
     `(actor_foot - key_light)` vector) + crisp foot-sole contact AO (`ΔL <= -45` planted,
     smoothly attenuated when lifted 35 px).
  3. Combined CPU performance budget (`_draw_keylight_cast_shadow_rgba` +
     `_apply_depth_haze_veil` <= 4.0 ms/frame at 1280x720 over 20 frames).
  4. 4-panel visual QA strip at `/tmp/g5_v128_backdrop_grounding_shadows_ab.png`.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT_ROOT = Path(__file__).resolve().parent.parent
if str(KIT_ROOT) not in sys.path:
    sys.path.insert(0, str(KIT_ROOT))

import episode_studio as es
import high_detail_backdrop_router as hdbr
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr


REQUIRED_META_KEYS = (
    "horizon_y_norm",
    "walkable_y_min_norm",
    "walkable_y_max_norm",
    "key_light_xy_norm",
    "key_light_elevation_deg",
    "shadow_tint_rgb",
    "haze_tint_rgb",
    "haze_strength",
)


def _count_ocean_blue_pixels(rgb: np.ndarray) -> int:
    """Count ocean-blue pixels matching (B > R + 18) and (B > G + 8)."""
    r = rgb[:, :, 0].astype(np.int16)
    g = rgb[:, :, 1].astype(np.int16)
    b = rgb[:, :, 2].astype(np.int16)
    mask = (b > r + 18) & (b > g + 8)
    return int(mask.sum())


def _make_synthetic_humanoid_cel(size: int = 500) -> np.ndarray:
    """Fast deterministic humanoid RGBA cel for geometry/perf tests."""
    cel = np.zeros((size, size, 4), dtype=np.uint8)
    # Torso & dhoti/legs
    cel[int(size * 0.16) : int(size * 0.92), int(size * 0.38) : int(size * 0.62), :] = [
        196,
        132,
        78,
        255,
    ]
    # Head & crown
    cel[int(size * 0.04) : int(size * 0.18), int(size * 0.43) : int(size * 0.57), :] = [
        214,
        166,
        122,
        255,
    ]
    return cel


def _draw_sun_badge(img: Image.Image, sun_xy: Tuple[float, float], label: str = "KEY") -> None:
    dr = ImageDraw.Draw(img)
    sx, sy = int(round(sun_xy[0])), int(round(sun_xy[1]))
    r = 16
    dr.ellipse([sx - r - 6, sy - r - 6, sx + r + 6, sy + r + 6], outline=(255, 224, 130), width=2)
    dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 236, 168), outline=(180, 110, 32), width=2)
    dr.text((sx - 12, sy + r + 4), label, fill=(255, 236, 168))


def test_01_backdrop_camera_meta_and_zero_water_walking() -> None:
    """Verify get_backdrop_camera_meta() and 0% ocean-blue pixels in walkable terrace band."""
    assert hasattr(hdbr, "get_backdrop_camera_meta"), (
        "high_detail_backdrop_router.get_backdrop_camera_meta() is missing!"
    )

    presets = ("lanka_palace_court", "palace_hall", "kurukshetra_battlefield")
    metas: Dict[str, dict] = {}
    for preset in presets:
        meta = hdbr.get_backdrop_camera_meta(preset)
        assert isinstance(meta, dict), f"Expected dict meta for {preset}, got {type(meta)}"
        for key in REQUIRED_META_KEYS:
            assert key in meta, f"Missing key {key!r} in camera meta for {preset}"
        assert 0.25 <= float(meta["horizon_y_norm"]) <= 0.75
        assert float(meta["horizon_y_norm"]) < float(meta["walkable_y_min_norm"]) < float(meta["walkable_y_max_norm"])
        metas[preset] = meta

    w, h = 1280, 720
    y_terrace = int(math.ceil(0.71 * h))
    hero_spec = mcc.get_plane_spec("hero", floor_locked=True)
    cam_move = mcc.CameraMoveV101(zoom_start=1.0, zoom_end=1.12)

    for preset in ("lanka_palace_court", "palace_hall"):
        _svg, bg_rgb = hdbr.render_high_detail_backdrop(
            preset, width=w, height=h, t=0.25, uid=f"g5t1_{preset[:8]}"
        )
        assert bg_rgb.shape == (h, w, 3), f"Unexpected backdrop shape for {preset}: {bg_rgb.shape}"

        terrace_band = bg_rgb[y_terrace:, :, :]
        ocean_px = _count_ocean_blue_pixels(terrace_band)
        ocean_pct = 100.0 * ocean_px / float(terrace_band.shape[0] * terrace_band.shape[1])
        assert ocean_px == 0, (
            f"{preset}: found {ocean_px} ocean-blue pixels ({ocean_pct:.3f}%) in walkable terrace band y >= {y_terrace}"
        )

        # Verify walkable ground clamp prevents standing on ocean water even if shot requests y=420
        meta = metas[preset]
        w_min = float(meta["walkable_y_min_norm"])
        w_max = float(meta["walkable_y_max_norm"])
        for req_gy in (420, 588, 640):
            eff_gy = es._compute_subtitle_safe_ground_y(
                req_gy,
                has_subtitle=True,
                cam_move=cam_move,
                out_h=h,
                hero_spec=hero_spec,
                walkable_y_min_norm=w_min,
                walkable_y_max_norm=w_max,
            )
            min_allowed = int(round(w_min * h))
            assert eff_gy >= min_allowed, (
                f"{preset}: clamped ground_y={eff_gy} fell above walkable_y_min={min_allowed}"
            )
            gy_i = int(round(eff_gy))
            foot_strip = bg_rgb[max(0, gy_i - 4) : min(h, gy_i + 4), :, :]
            foot_ocean = _count_ocean_blue_pixels(foot_strip)
            assert foot_ocean == 0, (
                f"{preset}: found {foot_ocean} ocean-blue pixels under clamped actor feet at y={gy_i}"
            )


def test_02_keylight_cast_shadow_azimuth_and_contact_ao() -> None:
    """Verify directional cast shadow projects opposite key-light within ±8° and contact AO ΔL <= -45."""
    W, H = 1280, 720
    cel = _make_synthetic_humanoid_cel(500)
    dest_xy = (390, 120)
    ground_y = 580
    foot_l = (615.0, float(ground_y))
    foot_r = (665.0, float(ground_y))
    foot_cx = 0.5 * (foot_l[0] + foot_r[0])

    ys, xs = np.mgrid[0:H, 0:W]

    for label, sun_norm, expect_right in (
        ("LEFT", (0.15, 0.35), True),
        ("RIGHT", (0.85, 0.35), False),
    ):
        canvas = np.zeros((H, W, 4), dtype=np.uint8)
        es._draw_keylight_cast_shadow_rgba(
            canvas,
            cel,
            dest_xy,
            ground_y,
            key_light_xy_norm=sun_norm,
            key_light_elevation_deg=18.0,
            shadow_tint_rgb=(46, 22, 20),
            foot_l_xy=foot_l,
            foot_r_xy=foot_r,
            foot_l_lift_px=0.0,
            foot_r_lift_px=35.0,
            actor_size=500.0,
            walkable_y_min=460,
        )

        # Measure Pass A directional cast shadow centroid below the feet
        alpha_cast = canvas[:, :, 3].astype(np.float64)
        alpha_cast[: ground_y + 4, :] = 0.0
        total_mass = float(alpha_cast.sum())
        assert total_mass > 1000.0, f"{label}: cast shadow alpha mass too small ({total_mass})"

        sh_cx = float((xs * alpha_cast).sum() / total_mass)
        sh_cy = float((ys * alpha_cast).sum() / total_mass)

        if expect_right:
            assert sh_cx > foot_cx + 25.0, (
                f"Sun on LEFT should project shadow RIGHT of {foot_cx}, got {sh_cx:.1f}"
            )
        else:
            assert sh_cx < foot_cx - 25.0, (
                f"Sun on RIGHT should project shadow LEFT of {foot_cx}, got {sh_cx:.1f}"
            )

        sun_x, sun_y = sun_norm[0] * W, sun_norm[1] * H
        ang_actual = math.degrees(math.atan2(sh_cy - ground_y, sh_cx - foot_cx))
        ang_expected = math.degrees(math.atan2(ground_y - sun_y, foot_cx - sun_x))
        ang_err = abs((ang_actual - ang_expected + 180.0) % 360.0 - 180.0)
        assert ang_err <= 8.0, (
            f"{label}: shadow azimuth error {ang_err:.2f}° exceeds ±8° "
            f"(actual={ang_actual:.2f}°, expected={ang_expected:.2f}°)"
        )

        # Verify Pass B foot-sole contact AO ΔL <= -45 on planted foot (lift=0) and attenuation at lift=35px
        floor_luma = 150.0
        floor = np.full((H, W, 3), int(floor_luma), dtype=np.uint8)
        af = canvas[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        comp = canvas[:, :, :3].astype(np.float32) * af + floor.astype(np.float32) * (1.0 - af)
        luma = 0.299 * comp[:, :, 0] + 0.587 * comp[:, :, 1] + 0.114 * comp[:, :, 2]

        flx, frx = int(round(foot_l[0])), int(round(foot_r[0]))
        dl_planted = float(luma[ground_y - 1 : ground_y + 2, flx - 2 : flx + 3].mean() - floor_luma)
        dl_lifted = float(luma[ground_y - 1 : ground_y + 2, frx - 2 : frx + 3].mean() - floor_luma)

        assert dl_planted <= -45.0, (
            f"{label}: planted foot contact AO ΔL={dl_planted:.1f} failed threshold <= -45.0"
        )
        assert dl_lifted > dl_planted + 25.0, (
            f"{label}: lifted foot (35px) did not attenuate cleanly "
            f"(dl_lifted={dl_lifted:.1f} vs dl_planted={dl_planted:.1f})"
        )


def test_03_cpu_performance_budget_under_4ms() -> None:
    """Benchmark _draw_keylight_cast_shadow_rgba + _apply_depth_haze_veil over 20 frames at 1280x720."""
    W, H = 1280, 720
    n_frames = 20
    cel = _make_synthetic_humanoid_cel(500)
    bg = np.full((H, W, 3), 162, dtype=np.uint8)
    canvases = [np.zeros((H, W, 4), dtype=np.uint8) for _ in range(n_frames)]

    # Warmup (populates haze tint cache)
    es._draw_keylight_cast_shadow_rgba(
        np.zeros((H, W, 4), dtype=np.uint8),
        cel,
        (390, 120),
        580,
        key_light_xy_norm=(0.15, 0.35),
        foot_l_xy=(615.0, 580.0),
        foot_r_xy=(665.0, 580.0),
        walkable_y_min=460,
    )
    _ = es._apply_depth_haze_veil(bg, horizon_y_norm=0.50, haze_tint_rgb=(232, 198, 152), haze_strength=0.12)

    t0 = time.perf_counter()
    for i in range(n_frames):
        es._draw_keylight_cast_shadow_rgba(
            canvases[i],
            cel,
            (390, 120),
            580,
            key_light_xy_norm=(0.15, 0.35),
            foot_l_xy=(615.0, 580.0),
            foot_r_xy=(665.0, 580.0),
            walkable_y_min=460,
        )
        _ = es._apply_depth_haze_veil(
            bg,
            horizon_y_norm=0.50,
            haze_tint_rgb=(232, 198, 152),
            haze_strength=0.12,
        )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_ms = elapsed_ms / float(n_frames)
    assert avg_ms <= 4.0, (
        f"CPU overhead {avg_ms:.3f} ms/frame exceeds 4.0 ms/frame budget!"
    )


def _render_actor_cel_and_sockets(actor: str, clip: str = "living_breathing_idle", size: int = 440, facing: int = 1):
    specs = [
        {
            "actor": actor,
            "view": "3/4",
            "emotion": "determined",
            "clip": clip,
            "clip_u": 0.25,
            "facing": facing,
            "width": size,
            "height": size,
            "uid": f"g5qa_{actor}_{facing}",
        }
    ]
    cels, socks = pvr.render_character_sequence_with_sockets(specs, workers=1, use_cache=True)
    return cels[0], (socks[0] if socks else {})


def _compose_panel_scene(
    bg_rgb: np.ndarray,
    actors: list,
    ground_y: int,
    *,
    key_light_xy_norm: Tuple[float, float],
    key_light_elevation_deg: float,
    shadow_tint_rgb: Tuple[int, int, int],
    haze_tint_rgb: Tuple[int, int, int],
    haze_strength: float,
    horizon_y_norm: float,
    walkable_y_min: int,
    show_sun_badge: bool = False,
) -> Image.Image:
    H, W = bg_rgb.shape[:2]
    frame = es._apply_depth_haze_veil(
        bg_rgb,
        horizon_y_norm=horizon_y_norm,
        haze_tint_rgb=haze_tint_rgb,
        haze_strength=haze_strength,
    )
    hero_layer = np.zeros((H, W, 4), dtype=np.uint8)
    light_az = float(max(-65.0, min(65.0, (0.5 - key_light_xy_norm[0]) * 140.0)))

    # Pass 1: Shadows for all actors
    placed = []
    for cel, sk, target_cx in actors:
        foot_cx, foot_local_y = es._resolve_cel_foot_anchor(cel, sk)
        ax = int(round(target_cx - foot_cx))
        ay = int(round(ground_y - foot_local_y))
        fL = sk.get("foot_L") if isinstance(sk, dict) else None
        fR = sk.get("foot_R") if isinstance(sk, dict) else None
        ref_y = sk.get("ground_ref_y") if isinstance(sk, dict) else None
        if isinstance(fL, (list, tuple)) and len(fL) == 2 and isinstance(fR, (list, tuple)) and len(fR) == 2:
            ref_f = float(ref_y) if isinstance(ref_y, (int, float)) else max(float(fL[1]), float(fR[1]))
            fl_xy = (float(ax + fL[0]), float(ground_y))
            fr_xy = (float(ax + fR[0]), float(ground_y))
            fl_lift = max(0.0, ref_f - float(fL[1]))
            fr_lift = max(0.0, ref_f - float(fR[1]))
        else:
            fl_xy = fr_xy = None
            fl_lift = fr_lift = 0.0

        es._draw_keylight_cast_shadow_rgba(
            hero_layer,
            cel,
            (ax, ay),
            ground_y,
            key_light_xy_norm=key_light_xy_norm,
            key_light_elevation_deg=key_light_elevation_deg,
            shadow_tint_rgb=shadow_tint_rgb,
            foot_l_xy=fl_xy,
            foot_r_xy=fr_xy,
            foot_l_lift_px=fl_lift,
            foot_r_lift_px=fr_lift,
            actor_size=float(cel.shape[0]),
            walkable_y_min=walkable_y_min,
        )
        placed.append((cel, ax, ay))

    # Pass 2: Actors with azimuth-aligned rim light
    for cel, ax, ay in placed:
        lit = (
            pvr._apply_warm_rim_light(
                cel, light_azimuth_deg=light_az, light_elevation_deg=key_light_elevation_deg
            )
            if hasattr(pvr, "_apply_warm_rim_light")
            else cel
        )
        es._alpha_composite_rgba_onto_rgba(hero_layer, lit, (ax, ay))

    pvr.alpha_composite_rgba_onto_rgb(frame, hero_layer, (0, 0))
    im = Image.fromarray(frame, mode="RGB")
    if show_sun_badge:
        _draw_sun_badge(im, (key_light_xy_norm[0] * W, key_light_xy_norm[1] * H))
    return im


def test_04_visual_ab_grounding_and_shadows_strip() -> None:
    """Render 4-panel visual QA strip to /tmp/g5_v128_backdrop_grounding_shadows_ab.png."""
    W, H = 1280, 720
    rama_cel, rama_sk = _render_actor_cel_and_sockets("rama", size=430, facing=1)
    ravana_cel, ravana_sk = _render_actor_cel_and_sockets("ravana", size=450, facing=-1)

    # Panel 1: Lanka Palace Terrace (Rama & Ravana Grounded — 0% Water-Walking)
    lanka_meta = es._get_backdrop_camera_meta("lanka_palace_court")
    _, lanka_bg = hdbr.render_high_detail_backdrop("lanka_palace_court", width=W, height=H, t=0.25, uid="g5qa_lanka")
    lanka_wmin = int(round(float(lanka_meta["walkable_y_min_norm"]) * H))
    lanka_gy = max(lanka_wmin + 18, 590)
    p1 = _compose_panel_scene(
        lanka_bg,
        [(rama_cel, rama_sk, 420), (ravana_cel, ravana_sk, 860)],
        lanka_gy,
        key_light_xy_norm=tuple(lanka_meta["key_light_xy_norm"]),
        key_light_elevation_deg=float(lanka_meta["key_light_elevation_deg"]),
        shadow_tint_rgb=tuple(int(c) for c in lanka_meta["shadow_tint_rgb"]),
        haze_tint_rgb=tuple(int(c) for c in lanka_meta["haze_tint_rgb"]),
        haze_strength=float(lanka_meta["haze_strength"]),
        horizon_y_norm=float(lanka_meta["horizon_y_norm"]),
        walkable_y_min=lanka_wmin,
    )

    # Panel 2: Kurukshetra Dusk (Backlit Sun Forward Cast Shadows + Contact AO)
    kuru_meta = es._get_backdrop_camera_meta("kurukshetra_battlefield")
    _, kuru_bg = hdbr.render_high_detail_backdrop("kurukshetra_battlefield", width=W, height=H, t=0.25, uid="g5qa_kuru")
    kuru_wmin = int(round(float(kuru_meta["walkable_y_min_norm"]) * H))
    kuru_gy = max(kuru_wmin + 18, 588)
    p2 = _compose_panel_scene(
        kuru_bg,
        [(rama_cel, rama_sk, 460), (ravana_cel, ravana_sk, 820)],
        kuru_gy,
        key_light_xy_norm=tuple(kuru_meta["key_light_xy_norm"]),
        key_light_elevation_deg=float(kuru_meta["key_light_elevation_deg"]),
        shadow_tint_rgb=tuple(int(c) for c in kuru_meta["shadow_tint_rgb"]),
        haze_tint_rgb=tuple(int(c) for c in kuru_meta["haze_tint_rgb"]),
        haze_strength=float(kuru_meta["haze_strength"]),
        horizon_y_norm=float(kuru_meta["horizon_y_norm"]),
        walkable_y_min=kuru_wmin,
    )

    # Panel 3: Left Key-Light (Right-Projected Silhouette Shadow)
    p3 = _compose_panel_scene(
        lanka_bg,
        [(rama_cel, rama_sk, 600)],
        lanka_gy,
        key_light_xy_norm=(0.15, 0.35),
        key_light_elevation_deg=18.0,
        shadow_tint_rgb=(46, 22, 20),
        haze_tint_rgb=(232, 198, 152),
        haze_strength=0.10,
        horizon_y_norm=float(lanka_meta["horizon_y_norm"]),
        walkable_y_min=lanka_wmin,
        show_sun_badge=True,
    )

    # Panel 4: Right Key-Light (Left-Projected Silhouette Shadow)
    p4 = _compose_panel_scene(
        lanka_bg,
        [(rama_cel, rama_sk, 680)],
        lanka_gy,
        key_light_xy_norm=(0.85, 0.35),
        key_light_elevation_deg=18.0,
        shadow_tint_rgb=(46, 22, 20),
        haze_tint_rgb=(232, 198, 152),
        haze_strength=0.10,
        horizon_y_norm=float(lanka_meta["horizon_y_norm"]),
        walkable_y_min=lanka_wmin,
        show_sun_badge=True,
    )

    # Assemble crisp 2x2 visual QA grid (1920x1140)
    pw, ph = 960, 540
    header_h = 36
    strip = Image.new("RGB", (pw * 2, (ph + header_h) * 2), (24, 18, 16))
    dr = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

    panels = [
        (p1, "1. Lanka Palace Terrace (Rama & Ravana Grounded — 0% Water-Walking)", 0, 0),
        (p2, "2. Kurukshetra Dusk (Backlit Sun Forward Cast Shadows + Contact AO)", 1, 0),
        (p3, "3. Left Key-Light (Right-Projected Silhouette Shadow)", 0, 1),
        (p4, "4. Right Key-Light (Left-Projected Silhouette Shadow)", 1, 1),
    ]
    for im, title, col, row in panels:
        x0 = col * pw
        y0 = row * (ph + header_h)
        dr.rectangle([x0, y0, x0 + pw, y0 + header_h], fill=(34, 24, 20))
        dr.text((x0 + 14, y0 + 8), title, fill=(248, 228, 184), font=font)
        resized = im.resize((pw, ph), Image.Resampling.LANCZOS)
        strip.paste(resized, (x0, y0 + header_h))

    out_path = Path("/tmp/g5_v128_backdrop_grounding_shadows_ab.png")
    strip.save(out_path, format="PNG")
    assert out_path.exists() and out_path.stat().st_size > 100_000, (
        f"Visual QA strip missing or too small: {out_path}"
    )


if __name__ == "__main__":
    test_01_backdrop_camera_meta_and_zero_water_walking()
    print("PASS test_01_backdrop_camera_meta_and_zero_water_walking")
    test_02_keylight_cast_shadow_azimuth_and_contact_ao()
    print("PASS test_02_keylight_cast_shadow_azimuth_and_contact_ao")
    test_03_cpu_performance_budget_under_4ms()
    print("PASS test_03_cpu_performance_budget_under_4ms")
    test_04_visual_ab_grounding_and_shadows_strip()
    print("PASS test_04_visual_ab_grounding_and_shadows_strip")

import unittest as _unittest


class TestG5BackdropGroundingAndShadows(_unittest.TestCase):
    """Unittest discovery wrapper for G5 exit-gate checks."""

    def test_01_backdrop_camera_meta_and_zero_water_walking(self) -> None:
        test_01_backdrop_camera_meta_and_zero_water_walking()

    def test_02_keylight_cast_shadow_azimuth_and_contact_ao(self) -> None:
        test_02_keylight_cast_shadow_azimuth_and_contact_ao()

    def test_03_cpu_performance_budget_under_4ms(self) -> None:
        test_03_cpu_performance_budget_under_4ms()

    def test_04_visual_ab_grounding_and_shadows_strip(self) -> None:
        test_04_visual_ab_grounding_and_shadows_strip()
