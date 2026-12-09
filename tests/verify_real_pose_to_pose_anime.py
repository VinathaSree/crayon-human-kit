#!/usr/bin/env python3
"""
verify_real_pose_to_pose_anime.py — Kit v101.0.0 Real Pose-to-Pose Vector Anime Proof Clip

Renders an 8.0-second, 3-cut, 1280x720 @ 24fps Mahabharata Day 1 proof clip
(12fps on-twos REAL vector character cels via `parallel_vector_renderer.render_character_sequence_parallel`
— ZERO box-slicing! — composited over 24fps on-ones 4-plane 2.5D parallax camera & VFX):

  - Cut 1 (0.0-2.8s, side view):   Arjuna executing "bow_draw_release" over living dawn Kurukshetra army.
  - Cut 2 (2.8-5.4s, 3/4 view):    Abhimanyu ("sword_lunge_slash") vs Bhishma ("hit_recoil_stagger")
                                   with 3f hit-stop + golden crescent smear + sepia/ivory polarity flash.
  - Cut 3 (5.4-8.0s, 3/4 CU):      Krishna executing "conch_blow_heroic" + natural blink + live lip-sync visemes.

Outputs:
  - artifacts/file_generation/ttl=63d/output/kit_v101_real_vector_anime_8s.mp4
  - artifacts/file_generation/ttl=63d/intermediate/v101_real_vector_strip.png (12-frame contact strip)

Enforces strict non-bypassable QA via `audit_silhouette_change` + `audit_fluid_anime_gates(strict=True)`.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import anime_rhythm_and_qa_gate as qa_gate
import facial_acting_director as fad
import mahabharata_day1_assets as day1_assets
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr
import puppet_quick_api as pqa
import sakuga_combat_vfx as sakuga
import secondary_motion_physics as smp
from sprite_rig_engine import FastSatsueiLUT

# ---------------------------------------------------------------------------
# Constants & Output Defaults
# ---------------------------------------------------------------------------
WIDTH = 1280
HEIGHT = 720
OVERSCAN_W = 1440
OVERSCAN_H = 810
FPS = 24
TOTAL_DURATION_S = 8.0

DEFAULT_WORKSPACE_ROOT = Path("/working_dir/c_aaebf3442aa8d5de")
DEFAULT_MP4_PATH = (
    DEFAULT_WORKSPACE_ROOT / "artifacts/file_generation/ttl=63d/output/kit_v101_real_vector_anime_8s.mp4"
)
DEFAULT_STRIP_PATH = (
    DEFAULT_WORKSPACE_ROOT / "artifacts/file_generation/ttl=63d/intermediate/v101_real_vector_strip.png"
)


# ---------------------------------------------------------------------------
# Fast RGBA Plane Composition Helpers
# ---------------------------------------------------------------------------
def _paste_rgba_onto_rgba(
    dst_rgba: np.ndarray,
    src_rgba: np.ndarray,
    dest_xy: Tuple[int, int],
) -> None:
    """In-place Porter-Duff alpha-over of `src_rgba` onto `dst_rgba` at `(x0, y0)`."""
    x0, y0 = int(dest_xy[0]), int(dest_xy[1])
    dh, dw = dst_rgba.shape[:2]
    sh, sw = src_rgba.shape[:2]

    dx0 = max(0, x0)
    dy0 = max(0, y0)
    dx1 = min(dw, x0 + sw)
    dy1 = min(dh, y0 + sh)
    if dx1 <= dx0 or dy1 <= dy0:
        return

    sx0 = dx0 - x0
    sy0 = dy0 - y0
    sx1 = sx0 + (dx1 - dx0)
    sy1 = sy0 + (dy1 - dy0)

    src = src_rgba[sy0:sy1, sx0:sx1]
    dst = dst_rgba[dy0:dy1, dx0:dx1]

    sa = src[:, :, 3:4].astype(np.float32) / 255.0
    da = dst[:, :, 3:4].astype(np.float32) / 255.0
    out_a = sa + da * (1.0 - sa)
    safe_a = np.where(out_a > 1e-5, out_a, 1.0)
    out_rgb = (src[:, :, :3].astype(np.float32) * sa + dst[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_a

    dst[:, :, :3] = np.clip(out_rgb, 0.0, 255.0).astype(np.uint8)
    dst[:, :, 3:4] = np.clip(out_a * 255.0, 0.0, 255.0).astype(np.uint8)


def _draw_arrow_flight_streak(
    hero_rgba: np.ndarray,
    release_u: float,
    start_xy: Tuple[float, float] = (610.0, 330.0),
    end_xy: Tuple[float, float] = (1270.0, 265.0),
) -> None:
    """Draw a blazing golden Gandiva arrow + wind-wake streak on the hero plane after release."""
    u = max(0.0, min(1.0, float(release_u)))
    if u <= 0.01:
        return
    h, w = hero_rgba.shape[:2]
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    hx = start_xy[0] + (end_xy[0] - start_xy[0]) * u
    hy = start_xy[1] + (end_xy[1] - start_xy[1]) * u
    tail_u = max(0.0, u - 0.34)
    tx = start_xy[0] + (end_xy[0] - start_xy[0]) * tail_u
    ty = start_xy[1] + (end_xy[1] - start_xy[1]) * tail_u

    # Golden astral wake + shaft + crimson tip
    dr.line([(tx, ty), (hx, hy)], fill=(246, 212, 122, 190), width=10)
    dr.line([(tx, ty), (hx, hy)], fill=(250, 242, 220, 235), width=4)
    dr.polygon(
        [(hx + 22, hy - 3), (hx - 6, hy - 11), (hx - 2, hy), (hx - 6, hy + 11)],
        fill=(212, 92, 42, 245),
        outline=(42, 29, 20, 240),
    )
    _paste_rgba_onto_rgba(hero_rgba, np.asarray(ov, dtype=np.uint8), (0, 0))


def _draw_conch_resonance_rings(
    fg_rgba: np.ndarray,
    u: float,
    origin_xy: Tuple[float, float] = (720.0, 340.0),
) -> None:
    """Draw warm golden Panchajanya acoustic shockwave rings on the foreground plane."""
    if u < 0.25:
        return
    h, w = fg_rgba.shape[:2]
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    cx, cy = origin_xy
    for k in range(3):
        ring_u = ((u - 0.25) * 1.85 + k * 0.33) % 1.0
        r = 48.0 + ring_u * 420.0
        alpha = int(max(0, (1.0 - ring_u) * 150))
        dr.ellipse(
            [cx - r, cy - r * 0.78, cx + r, cy + r * 0.78],
            outline=(246, 214, 126, alpha),
            width=max(2, int(7 * (1.0 - ring_u))),
        )
    _paste_rgba_onto_rgba(fg_rgba, np.asarray(ov, dtype=np.uint8), (0, 0))


# ---------------------------------------------------------------------------
# 4-Plane Kurukshetra Dawn Multi-Plane Backdrop Plates (Zero Pure Black/White)
# ---------------------------------------------------------------------------
def build_kurukshetra_dawn_planes() -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Build overscanned (1440x810) Kurukshetra dawn parallax planes:
      - far_bg (RGB24): warm golden-hour Kurukshetra sky + rising sun + distant ridges
      - mid_bg (RGBA):  Kurukshetra army ranks, banners, chariots, warm battle dust
      - fg (RGBA):      foreground battle-standard silhouettes & warm dawn edge framing
    """
    # 1. far_bg via native puppet_quick_api Kurukshetra backdrop SVG
    bg_inner = pqa._build_kurukshetra_cinema_backdrop_svg(
        OVERSCAN_W, OVERSCAN_H, OVERSCAN_W * 0.5, OVERSCAN_H * 0.84, 0.25, "v101_dawn"
    )
    far_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{OVERSCAN_W}" height="{OVERSCAN_H}" '
        f'viewBox="0 0 {OVERSCAN_W} {OVERSCAN_H}">{bg_inner}'
        f'<path d="M 0 540 Q 260 468 520 520 T 1040 495 T 1440 530 L 1440 810 L 0 810 Z" '
        f'fill="#9b6a46" opacity="0.58"/>'
        f'<path d="M 0 585 Q 340 538 720 572 T 1440 558 L 1440 810 L 0 810 Z" '
        f'fill="#7c5236" opacity="0.68"/>'
        f"</svg>"
    )
    far_png = cairosvg.svg2png(
        bytestring=far_svg.encode("utf-8"),
        output_width=OVERSCAN_W,
        output_height=OVERSCAN_H,
    )
    far_bg = np.asarray(Image.open(io.BytesIO(far_png)).convert("RGB"), dtype=np.uint8)

    # 2. mid_bg: living Kurukshetra dawn army silhouettes, spears, banners, chariot wheels, dust banks
    mid_im = Image.new("RGBA", (OVERSCAN_W, OVERSCAN_H), (0, 0, 0, 0))
    mdr = ImageDraw.Draw(mid_im)
    horizon_y = 555

    # Warm battlefield dust banks behind the ranks
    for bx, by, rx, ry, al in [
        (260, 605, 340, 72, 96),
        (740, 615, 420, 80, 108),
        (1180, 598, 350, 70, 92),
    ]:
        mdr.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=(224, 174, 114, al))

    # Distant chariot & soldier silhouettes + fluttering saffron/crimson war standards
    rng = np.random.default_rng(101)
    for i in range(42):
        sx = int(55 + i * 32 + rng.integers(-8, 9))
        sy = int(horizon_y + 18 + (i % 4) * 14)
        sh = int(42 + (i % 3) * 10)
        # Soldier silhouette in warm sepia-umber
        mdr.ellipse([sx - 6, sy - sh - 12, sx + 6, sy - sh], fill=(82, 54, 38, 195))
        mdr.rectangle([sx - 8, sy - sh, sx + 8, sy], fill=(92, 60, 42, 190))
        # Raised spear / bow arc
        mdr.line([(sx + 7, sy - sh + 6), (sx + 14, sy - sh - 44)], fill=(64, 42, 28, 195), width=2)
        # Periodic war banner standard
        if i % 6 == 0:
            pole_top = sy - sh - 88
            mdr.line([(sx - 9, sy), (sx - 9, pole_top)], fill=(196, 146, 62, 225), width=3)
            col = (198, 72, 42, 215) if (i % 12 == 0) else (228, 168, 66, 215)
            mdr.polygon(
                [(sx - 9, pole_top + 4), (sx + 48, pole_top + 16), (sx + 32, pole_top + 32), (sx - 9, pole_top + 38)],
                fill=col,
                outline=(58, 38, 24, 185),
            )
    # Distant ground plane rim
    mdr.rectangle([0, 635, OVERSCAN_W, OVERSCAN_H], fill=(112, 74, 48, 175))
    mid_bg = np.asarray(mid_im, dtype=np.uint8)

    # 3. fg: subtle foreground banner corners (clear center for heroes!)
    fg_im = Image.new("RGBA", (OVERSCAN_W, OVERSCAN_H), (0, 0, 0, 0))
    fdr = ImageDraw.Draw(fg_im)
    fdr.polygon([(0, 810), (0, 560), (95, 675), (175, 810)], fill=(54, 36, 24, 145))
    fdr.polygon([(1440, 810), (1440, 540), (1335, 665), (1260, 810)], fill=(54, 36, 24, 145))
    fg_base = np.asarray(fg_im, dtype=np.uint8)

    return far_bg, mid_bg, fg_base


# ---------------------------------------------------------------------------
# 12-Frame Contact Strip Builder (4 Keyframes x 3 Cuts)
# ---------------------------------------------------------------------------
def build_contact_strip_12(
    frames_with_labels: Sequence[Tuple[np.ndarray, str]],
    out_path: Path,
    *,
    cols: int = 4,
    rows: int = 3,
    tile_size: Tuple[int, int] = (320, 180),
) -> Path:
    """Assemble 12 sampled proof frames into a clean 4x3 verification contact strip."""
    tw, th = tile_size
    pad = 8
    header_h = 34
    strip_w = cols * tw + (cols + 1) * pad
    strip_h = header_h + rows * th + (rows + 1) * pad
    canvas = Image.new("RGB", (strip_w, strip_h), (38, 28, 22))
    dr = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    dr.text(
        (pad, 10),
        "Kit v101.0.0 Real Pose-to-Pose Vector Anime Proof (12fps On-Twos Cels + 24fps 4-Plane Parallax)",
        fill=(246, 222, 162),
        font=font,
    )

    for idx, (frame_rgb, label) in enumerate(frames_with_labels[: cols * rows]):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tw + pad)
        y = header_h + pad + r * (th + pad)
        tile = Image.fromarray(frame_rgb, mode="RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(tile, (x, y))
        dr.rectangle([x, y + th - 20, x + tw, y + th], fill=(34, 24, 18))
        dr.text((x + 6, y + th - 16), label, fill=(248, 232, 188), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    return out_path


# ---------------------------------------------------------------------------
# Main 8.0s 3-Cut Proof Clip Renderer & Strict QA Gate
# ---------------------------------------------------------------------------
def run_verification_render(
    *,
    out_mp4: Path = DEFAULT_MP4_PATH,
    out_strip: Path = DEFAULT_STRIP_PATH,
    workers: int = 2,
) -> Dict[str, Any]:
    t_start = time.perf_counter()
    day1_assets.register_day1_props_and_cast()

    # Exact 8.0s timeline @ 24fps (192 frames):
    #   Cut 1: 0.0-2.8s (67f) | Cut 2: 2.8-5.4s (62f) | Cut 3: 5.4-8.0s (63f)
    n_c1 = int(round(2.8 * FPS))   # 67
    n_c2 = int(round(2.6 * FPS))   # 62
    n_c3 = int(round(2.6 * FPS))   # 63
    total_frames = n_c1 + n_c2 + n_c3  # 192 (8.000s)

    # 12fps on-twos unique vector cel counts per cut
    u_c1 = max(2, (n_c1 + 1) // 2)  # 34 unique real vector cels
    u_c2 = max(2, (n_c2 + 1) // 2)  # 31 unique real vector cels
    u_c3 = max(2, (n_c3 + 1) // 2)  # 32 unique real vector cels

    # ------------------------------------------------------------------
    # Build Parallel Vector Frame Specs (ZERO box-slicing!)
    # ------------------------------------------------------------------
    specs_arjuna: List[Dict[str, Any]] = []
    for k in range(u_c1):
        u = k / float(max(1, u_c1 - 1))
        t_local = u * 2.8
        fstate = fad.evaluate_facial_acting(
            t_local,
            emotion_arc=((0.0, "determined"), (1.9, "fierce")),
            speaking=False,
            fps=FPS,
            seed=11,
        )
        specs_arjuna.append({
            "actor": "arjuna",
            "view": "side",
            "emotion": fstate.emotion,
            "clip": "bow_draw_release",
            "clip_u": round(u, 4),
            "hold": "gandiva_bow",
            "blink": fstate.blink,
            "viseme": "rest",
            "mouth_open": 0.0,
            "phase": round(u, 4),
            "width": 560,
            "height": 560,
            "uid": f"c1_arj_{k:03d}",
            "prebake_rim": True,
        })

    specs_abhimanyu: List[Dict[str, Any]] = []
    specs_bhishma: List[Dict[str, Any]] = []
    for k in range(u_c2):
        u = k / float(max(1, u_c2 - 1))
        t_local = u * 2.6
        f_abhi = fad.evaluate_facial_acting(
            t_local,
            emotion_arc=((0.0, "determined"), (0.9, "fierce")),
            speaking=False,
            fps=FPS,
            seed=21,
        )
        f_bhi = fad.evaluate_facial_acting(
            t_local,
            emotion_arc=((0.0, "stern"), (1.15, "shocked")),
            speaking=False,
            fps=FPS,
            seed=22,
        )
        specs_abhimanyu.append({
            "actor": "abhimanyu",
            "view": "3/4",
            "emotion": f_abhi.emotion,
            "clip": "sword_lunge_slash",
            "clip_u": round(u, 4),
            "hold": "khadga",
            "blink": f_abhi.blink,
            "viseme": "rest",
            "mouth_open": 0.0,
            "phase": round(u, 4),
            "width": 520,
            "height": 520,
            "uid": f"c2_abh_{k:03d}",
            "prebake_rim": True,
        })
        specs_bhishma.append({
            "actor": "bhishma",
            "view": "3/4",
            "emotion": f_bhi.emotion,
            "clip": "hit_recoil_stagger",
            "clip_u": round(u, 4),
            "hold": "gangeya_bow",
            "blink": f_bhi.blink,
            "viseme": "rest",
            "mouth_open": 0.0,
            "phase": round(u, 4),
            "width": 540,
            "height": 540,
            "uid": f"c2_bhi_{k:03d}",
            "prebake_rim": True,
        })

    specs_krishna: List[Dict[str, Any]] = []
    for k in range(u_c3):
        u = k / float(max(1, u_c3 - 1))
        t_local = u * 2.6
        # Live lip-sync visemes before & after the Panchajanya conch blow + natural blink
        is_speaking = (t_local < 0.85) or (t_local > 1.85)
        f_kri = fad.evaluate_facial_acting(
            t_local,
            emotion_arc=((0.0, "serene"), (0.95, "determined")),
            speaking=is_speaking,
            fps=FPS,
            seed=33,
        )
        specs_krishna.append({
            "actor": "krishna",
            "view": "3/4",
            "emotion": f_kri.emotion,
            "clip": "conch_blow_heroic",
            "clip_u": round(u, 4),
            "hold": "panchajanya_conch",
            "blink": f_kri.blink,
            "viseme": f_kri.viseme,
            "mouth_open": f_kri.mouth_open,
            "phase": round(u, 4),
            "width": 640,
            "height": 640,
            "uid": f"c3_kri_{k:03d}",
            "prebake_rim": True,
        })

    # Render all 4 real vector character cel sequences in parallel across CPU cores
    cels_arjuna = pvr.render_character_sequence_parallel(specs_arjuna, workers=workers)
    cels_abhimanyu = pvr.render_character_sequence_parallel(specs_abhimanyu, workers=workers)
    cels_bhishma_raw = pvr.render_character_sequence_parallel(specs_bhishma, workers=workers)
    cels_bhishma = [cel[:, ::-1, :].copy() for cel in cels_bhishma_raw]
    cels_krishna = pvr.render_character_sequence_parallel(specs_krishna, workers=workers)

    # ------------------------------------------------------------------
    # Audit Hero RGBA Silhouettes (Ignores BG, Camera Pan, and Particles!)
    # ------------------------------------------------------------------
    tracker = qa_gate.MotionTelemetryTracker(fps=FPS, multi_plane_parallax=True)
    tracker.cut_durations_s = [2.8, 2.6, 2.6]

    sil_arjuna = tracker.observe_hero_shot(cels_arjuna, shot_id="cut1_arjuna_bow_draw_release")
    sil_abhimanyu = tracker.observe_hero_shot(cels_abhimanyu, shot_id="cut2_abhimanyu_sword_lunge_slash")
    sil_bhishma = tracker.observe_hero_shot(cels_bhishma, shot_id="cut2_bhishma_hit_recoil_stagger")
    sil_krishna = tracker.observe_hero_shot(cels_krishna, shot_id="cut3_krishna_conch_blow_heroic")

    # Also explicitly call top-level `audit_silhouette_change` for clarity
    _ = qa_gate.audit_silhouette_change(cels_arjuna)

    # ------------------------------------------------------------------
    # 4-Plane Parallax Plates + 24fps Particles + FastSatsueiLUT + FFmpeg Pipe
    # ------------------------------------------------------------------
    far_bg, mid_bg, fg_base = build_kurukshetra_dawn_planes()
    satsuei = FastSatsueiLUT(WIDTH, HEIGHT, seed=101)

    wind = smp.WindField(base_vx=135.0, base_vy=-16.0, gust_amp=42.0)
    particles = smp.ParticleSystem25D(WIDTH, HEIGHT, wind, seed=101)
    particles.add_emitter(
        "dawn_dust",
        smp.ParticleEmitterSpec(
            kind="battle_dust",
            depth_plane="fg_bokeh",
            max_particles=48,
            vel_mean_xy=(145.0, -18.0),
            size_range_px=(3.5, 9.0),
            palette_rgb=((236, 192, 128), (246, 214, 132), (214, 132, 68)),
        ),
    )

    cam_c1 = mcc.CameraMoveV101(
        pan_start_xy=(-34.0, 6.0),
        pan_end_xy=(42.0, -6.0),
        zoom_start=1.00,
        zoom_end=1.10,
        handheld_amp_px=1.6,
        impulses=(mcc.ImpactImpulse(t_hit=0.74, amp_xy=14.0, amp_roll_deg=1.4, zoom_punch=0.035),),
    )
    combat_tl = sakuga.CombatBeatTimeline(
        anticipation_s=(0.0, 0.72),
        strike_s=(0.72, 1.18),
        impact_t_s=1.18,
        hit_stop_frames=3,
        flash_frames=2,
        follow_through_s=1.25,
        impact_xy=(0.54, 0.48),
    )
    cam_c2 = mcc.CameraMoveV101(
        pan_start_xy=(-24.0, 4.0),
        pan_end_xy=(26.0, -8.0),
        zoom_start=1.02,
        zoom_end=1.12,
        roll_start_deg=-1.2,
        roll_end_deg=1.4,
        handheld_amp_px=2.0,
        impulses=(mcc.ImpactImpulse(t_hit=1.18 / 2.6, amp_xy=24.0, amp_roll_deg=2.8, zoom_punch=0.06),),
    )
    cam_c3 = mcc.CameraMoveV101(
        pan_start_xy=(12.0, 10.0),
        pan_end_xy=(-10.0, -6.0),
        zoom_start=1.04,
        zoom_end=1.18,
        handheld_amp_px=1.2,
        focus_z_start=0.50,
        focus_z_end=0.50,
    )

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "pipe:0",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    # Sample 4 keyframes per cut -> 12-frame contact strip
    sample_c1 = {0, n_c1 // 3, (2 * n_c1) // 3, n_c1 - 1}
    sample_c2 = {n_c1, n_c1 + int(round(1.10 * FPS)), n_c1 + int(round(1.20 * FPS)), n_c1 + n_c2 - 1}
    sample_c3 = {n_c1 + n_c2, n_c1 + n_c2 + n_c3 // 3, n_c1 + n_c2 + (2 * n_c3) // 3, total_frames - 1}
    strip_frames: List[Tuple[np.ndarray, str]] = []

    try:
        for f_idx in range(total_frames):
            t_sec = f_idx / float(FPS)
            particles.step(1.0 / float(FPS), t_sec)
            hero_plane = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
            fg_plane = fg_base.copy()

            if f_idx < n_c1:
                # --- CUT 1: Arjuna "bow_draw_release" (side view, 0.0-2.8s) ---
                local_f = f_idx
                u = local_f / float(max(1, n_c1 - 1))
                cel_idx = min(len(cels_arjuna) - 1, local_f // 2)  # 12fps on-twos
                _paste_rgba_onto_rgba(hero_plane, cels_arjuna[cel_idx], (260, 140))
                if u >= 0.72:
                    _draw_arrow_flight_streak(hero_plane, (u - 0.72) / 0.28)
                cam = mcc.evaluate_camera_move(cam_c1, u, t_sec)
                frame_rgb = mcc.compose_multiplane_frame(
                    {"far_bg": far_bg, "mid_bg": mid_bg, "hero": hero_plane, "fg": fg_plane},
                    cam,
                    (WIDTH, HEIGHT),
                )
                particles.composite_plane(frame_rgb, "fg_bokeh")
                label = f"C1 {t_sec:.2f}s Arjuna bow (IoU={sil_arjuna['min_silhouette_iou']:.2f})"

            elif f_idx < n_c1 + n_c2:
                # --- CUT 2: Abhimanyu vs Bhishma (3/4 view, 2.8-5.4s) ---
                local_f = f_idx - n_c1
                t_local = local_f / float(FPS)
                u = local_f / float(max(1, n_c2 - 1))
                cstate = sakuga.evaluate_combat_beat(t_local, combat_tl, fps=FPS)
                # Respect exact 3f hit-stop freeze via cstate.actor_u quantized on-twos
                cel_u = cstate.actor_u
                cel_idx_abhi = min(len(cels_abhimanyu) - 1, int(round(cel_u * (len(cels_abhimanyu) - 1))))
                cel_idx_bhi = min(len(cels_bhishma) - 1, int(round(cel_u * (len(cels_bhishma) - 1))))
                # Dynamic lunge/recoil staging shift
                abhi_dx = int(round(cel_u * 86.0))
                bhi_dx = int(round(max(0.0, cel_u - 0.55) * 92.0))
                _paste_rgba_onto_rgba(hero_plane, cels_abhimanyu[cel_idx_abhi], (155 + abhi_dx, 170))
                _paste_rgba_onto_rgba(hero_plane, cels_bhishma[cel_idx_bhi], (645 + bhi_dx, 155))
                cam = mcc.evaluate_camera_move(cam_c2, u, t_sec)
                frame_rgb = mcc.compose_multiplane_frame(
                    {"far_bg": far_bg, "mid_bg": mid_bg, "hero": hero_plane, "fg": fg_plane},
                    cam,
                    (WIDTH, HEIGHT),
                )
                if cstate.smear_alpha > 0.02:
                    sakuga.render_weapon_smear_pil(
                        frame_rgb,
                        pivot_xy=(565.0 + abhi_dx * 0.4, 375.0),
                        radius_px=210.0,
                        start_deg=-68.0,
                        end_deg=46.0,
                        alpha=cstate.smear_alpha,
                    )
                sakuga.apply_impact_flash_and_speedlines_pil(frame_rgb, cstate, combat_tl.impact_xy)
                particles.composite_plane(frame_rgb, "fg_bokeh")
                label = f"C2 {t_sec:.2f}s {cstate.phase_name} (IoU={sil_abhimanyu['min_silhouette_iou']:.2f})"

            else:
                # --- CUT 3: Krishna "conch_blow_heroic" (3/4 close-up, 5.4-8.0s) ---
                local_f = f_idx - (n_c1 + n_c2)
                u = local_f / float(max(1, n_c3 - 1))
                cel_idx = min(len(cels_krishna) - 1, local_f // 2)  # 12fps on-twos
                _paste_rgba_onto_rgba(hero_plane, cels_krishna[cel_idx], (320, 72))
                _draw_conch_resonance_rings(fg_plane, u)
                cam = mcc.evaluate_camera_move(cam_c3, u, t_sec)
                frame_rgb = mcc.compose_multiplane_frame(
                    {"far_bg": far_bg, "mid_bg": mid_bg, "hero": hero_plane, "fg": fg_plane},
                    cam,
                    (WIDTH, HEIGHT),
                )
                particles.composite_plane(frame_rgb, "fg_bokeh")
                label = f"C3 {t_sec:.2f}s Krishna conch (IoU={sil_krishna['min_silhouette_iou']:.2f})"

            # Apply FastSatsueiLUT warm-crayon cinema grade (< 3ms/frame)
            graded_rgb = satsuei.apply(frame_rgb, frame_idx=f_idx)
            tracker.observe_frame(graded_rgb)
            proc.stdin.write(graded_rgb.tobytes())

            if f_idx in sample_c1 or f_idx in sample_c2 or f_idx in sample_c3:
                strip_frames.append((graded_rgb.copy(), label))
    finally:
        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}: {stderr_out}")

    build_contact_strip_12(strip_frames, out_strip)

    # ------------------------------------------------------------------
    # Hard Non-Bypassable Real Pose-to-Pose QA Gate (strict=True)
    # ------------------------------------------------------------------
    telemetry = tracker.summary()
    qa_report = qa_gate.audit_fluid_anime_gates(telemetry, strict=True)

    elapsed_s = round(time.perf_counter() - t_start, 2)
    result = {
        "status": qa_report["status"],
        "elapsed_s": elapsed_s,
        "out_mp4": str(out_mp4),
        "out_strip": str(out_strip),
        "telemetry": telemetry,
        "qa_report": qa_report,
    }
    print(json.dumps(result, indent=2))
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kit v101.0.0 Real Pose-to-Pose Vector Anime 8s Proof Renderer")
    parser.add_argument("--out-mp4", type=Path, default=DEFAULT_MP4_PATH, help="Output MP4 path")
    parser.add_argument("--out-strip", type=Path, default=DEFAULT_STRIP_PATH, help="Output 12-frame contact strip PNG")
    parser.add_argument("--workers", type=int, default=2, help="Parallel vector renderer worker count")
    args = parser.parse_args(argv)
    run_verification_render(out_mp4=args.out_mp4, out_strip=args.out_strip, workers=args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
