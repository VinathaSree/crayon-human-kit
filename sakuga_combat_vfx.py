#!/usr/bin/env python3
"""
sakuga_combat_vfx.py — Kit v129.0.0 True Sakuga Impact VFX Engine
Real-time 24fps PIL/NumPy Sakuga Combat & Impact VFX (zero CairoSVG cost per frame):
  - CombatBeatTimeline: anticipation -> high-velocity strike/smear -> 2–4f hit-stop ->
    warm sepia-ink / ivory polarity impact flash -> overshoot/recoil follow-through
  - Silhouette-aware 2-frame Kurokoma impact frames (render_kurokoma_impact_frame)
  - 3-cel socket-tracked Catmull-Rom ribbon weapon trails (render_ribbon_weapon_trail_pil)
  - Frame-animated split-depth radial & whip-pan anime speedlines (render_anime_speedlines_pil)
  - Tapered weapon smear crescent fans (with optional screen-space span clamping)
  - Crisp golden-white loosed arrow + 2-frame release flash VFX for bow shots
  - Split-depth Yutapon angular debris cubes + ground-bounce & foreground DOF shards
  - Declarative warm-crayon RGBA PIL renderers:
      * render_divine_astra_aura_pil
      * render_yutapon_debris_pil
      * render_arrow_volley_pil
      * render_clash_sparks_pil
      * render_water_cascade_pil
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

try:
    import cv2 as _cv2
except Exception:  # pragma: no cover
    _cv2 = None

# Warm-crayon transparent base (never pure black 0,0,0 or pure white 255,255,255)
_WARM_TRANSPARENT: Tuple[int, int, int, int] = (28, 20, 14, 0)


def _clamp_rgb_tuple(rgb: Sequence[int]) -> Tuple[int, int, int]:
    """Clamp RGB channels into warm-crayon codec-safe bounds [10, 244]."""
    return (
        max(10, min(244, int(rgb[0]))),
        max(10, min(244, int(rgb[1]))),
        max(10, min(244, int(rgb[2]))),
    )


def composite_rgba_onto_rgb(canvas_rgb: np.ndarray, ov: Image.Image) -> None:
    """Alpha-composite an RGBA PIL Image onto an RGB24 NumPy canvas in-place."""
    if ov.mode != "RGBA":
        ov = ov.convert("RGBA")
    ov_arr = np.asarray(ov, dtype=np.uint8)
    a = ov_arr[:, :, 3:4].astype(np.uint16)
    canvas_rgb[:] = (
        (ov_arr[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * (255 - a) + np.uint16(127)) // np.uint16(255)
    ).astype(np.uint8)


@dataclass(frozen=True)
class CombatBeatTimeline:
    anticipation_s: Tuple[float, float] = (0.0, 0.45)
    strike_s: Tuple[float, float] = (0.45, 0.70)
    impact_t_s: float = 0.70
    hit_stop_frames: int = 3
    flash_frames: int = 2
    follow_through_s: float = 0.55
    impact_xy: Tuple[float, float] = (0.55, 0.45)  # normalized (0..1, 0..1)


@dataclass(frozen=True)
class CombatFrameState:
    phase_name: str               # "anticipation" | "smear" | "hit_stop" | "follow_through"
    actor_u: float                # normalized pose progress (frozen during hit_stop!)
    is_frozen: bool
    smear_alpha: float
    flash_polarity: str           # "none" | "dark_ink" | "warm_ivory"
    shock_u: float                # 0..1 expanding shockwave progress
    speedline_alpha: float


def evaluate_combat_beat(t_sec: float, tl: CombatBeatTimeline, fps: int = 24) -> CombatFrameState:
    hs_dur = tl.hit_stop_frames / float(fps)
    fl_dur = tl.flash_frames / float(fps)

    if t_sec < tl.anticipation_s[1]:
        span = max(1e-4, tl.anticipation_s[1] - tl.anticipation_s[0])
        u = max(0.0, (t_sec - tl.anticipation_s[0]) / span)
        return CombatFrameState("anticipation", u * 0.35, False, 0.0, "none", 0.0, u * 0.25)

    if t_sec < tl.impact_t_s:
        span = max(1e-4, tl.impact_t_s - tl.strike_s[0])
        u = max(0.0, min(1.0, (t_sec - tl.strike_s[0]) / span))
        return CombatFrameState("smear", 0.35 + u * 0.45, False, math.sin(u * math.pi) * 0.85, "none", 0.0, 0.72)

    dt_imp = t_sec - tl.impact_t_s
    if dt_imp < hs_dur:
        pol = "dark_ink" if dt_imp < (1.0 / fps) else ("warm_ivory" if dt_imp < fl_dur else "none")
        return CombatFrameState("hit_stop", 0.80, True, 0.35, pol, dt_imp / max(1e-4, tl.follow_through_s), 0.92)

    u_ft = min(1.0, (dt_imp - hs_dur) / max(1e-4, tl.follow_through_s))
    return CombatFrameState(
        "follow_through", 0.80 + u_ft * 0.20, False, 0.0, "none",
        min(1.0, dt_imp / max(1e-4, tl.follow_through_s)), max(0.0, (1.0 - u_ft) * 0.55)
    )


def render_weapon_smear_pil(
    canvas_rgb: np.ndarray,
    pivot_xy: Tuple[float, float],
    radius_px: float,
    start_deg: float,
    end_deg: float,
    *,
    alpha: float = 0.80,
    color_rgb: Tuple[int, int, int] = (244, 212, 122),
    edge_rgb: Tuple[int, int, int] = (212, 102, 42),
    max_span_px: float = 0.0,
) -> None:
    """Draw a tapered warm-crayon crescent smear arc directly onto RGB24 canvas.

    When `max_span_px > 0`, both the smear radius and the screen-space arc span
    (`radius_px * |end_deg - start_deg|_rad`) are clamped to `<= max_span_px` so a
    sudden hand/prop flip never draws an oversized streak across the frame.
    """
    if alpha <= 0.02:
        return
    rad = max(8.0, float(radius_px))
    s_deg = float(start_deg)
    e_deg = float(end_deg)
    if max_span_px > 0.0:
        rad = min(rad, float(max_span_px))
        d_deg = e_deg - s_deg
        max_d_deg = math.degrees(float(max_span_px) / max(1.0, rad))
        if abs(d_deg) > max_d_deg:
            s_deg = e_deg - math.copysign(max_d_deg, d_deg)

    h, w, _ = canvas_rgb.shape
    ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    dr = ImageDraw.Draw(ov)
    n_seg = 14
    outer, inner = [], []
    for i in range(n_seg + 1):
        u = i / float(n_seg)
        ang = math.radians(s_deg + (e_deg - s_deg) * u)
        taper = math.sin(u * math.pi)
        r_out = rad
        r_in = rad * (1.0 - 0.38 * taper)
        outer.append((pivot_xy[0] + math.cos(ang) * r_out, pivot_xy[1] + math.sin(ang) * r_out))
        inner.append((pivot_xy[0] + math.cos(ang) * r_in, pivot_xy[1] + math.sin(ang) * r_in))
    poly = outer + list(reversed(inner))
    dr.polygon(poly, fill=(color_rgb[0], color_rgb[1], color_rgb[2], int(225 * alpha)))
    dr.line(outer, fill=(edge_rgb[0], edge_rgb[1], edge_rgb[2], int(240 * alpha)), width=5)
    ov = ov.filter(ImageFilter.GaussianBlur(radius=1.5))
    composite_rgba_onto_rgb(canvas_rgb, ov)


def render_arrow_release_vfx_pil(
    canvas_rgb: np.ndarray,
    origin_xy: Tuple[float, float],
    release_u: float,
    *,
    dir_xy: Tuple[float, float] = (1.0, -0.06),
    scale: float = 1.0,
    show_flash: bool = False,
    flash_alpha: float = 0.85,
) -> None:
    """Draw a subtle, crisp golden-white loosed arrow + optional 2-frame release flash.

    Warm-crayon safe (never pure white 255,255,255): uses luminous ivory-gold
    `(250, 242, 214)` core with warm gold `(246, 214, 128)` streak and amber rim.
    """
    ru = max(0.0, min(1.0, float(release_u)))
    s = max(0.45, min(1.60, float(scale)))
    d_norm = math.hypot(dir_xy[0], dir_xy[1])
    ux, uy = (dir_xy[0] / d_norm, dir_xy[1] / d_norm) if d_norm > 1e-4 else (1.0, -0.06)
    px, py = -uy, ux

    h, w, _ = canvas_rgb.shape
    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    ox, oy = float(origin_xy[0]), float(origin_xy[1])

    # 1. Optional 2-frame bowstring release flash at the bow grip socket
    if show_flash and flash_alpha > 0.02:
        fa = max(0.0, min(1.0, float(flash_alpha)))
        r_halo = 24.0 * s
        gdr.ellipse(
            [ox - r_halo, oy - r_halo, ox + r_halo, oy + r_halo],
            fill=(242, 212, 126, int(125 * fa)),
        )
        # 4-point crisp golden-white star burst
        r_long = 28.0 * s
        r_mid = 18.0 * s
        r_pinch = 4.2 * s
        star_pts = [
            (ox + ux * r_long, oy + uy * r_long),
            (ox + (ux + px) * r_pinch, oy + (uy + py) * r_pinch),
            (ox + px * r_mid, oy + py * r_mid),
            (ox + (-ux + px) * r_pinch, oy + (-uy + py) * r_pinch),
            (ox - ux * (r_long * 0.55), oy - uy * (r_long * 0.55)),
            (ox + (-ux - px) * r_pinch, oy + (-uy - py) * r_pinch),
            (ox - px * r_mid, oy - py * r_mid),
            (ox + (ux - px) * r_pinch, oy + (uy - py) * r_pinch),
        ]
        cdr.polygon(star_pts, fill=(244, 238, 210, int(235 * fa)))
        # Subtle perpendicular bowstring snap glint
        snap_len = 24.0 * s
        cdr.line(
            [(ox - px * snap_len, oy - py * snap_len), (ox + px * snap_len, oy + py * snap_len)],
            fill=(242, 212, 126, int(185 * fa)),
            width=max(1, int(round(2.0 * s))),
        )

    # 2. Loosed arrow flying forward with tapered golden-white motion streak
    travel = (16.0 + 255.0 * (ru ** 0.88)) * s
    arrow_len = 66.0 * s
    tail_x = ox + ux * travel
    tail_y = oy + uy * travel
    tip_x = ox + ux * (travel + arrow_len)
    tip_y = oy + uy * (travel + arrow_len)

    streak_len = (78.0 + 72.0 * ru) * s
    s_dist = max(0.0, travel - streak_len)
    st_x = ox + ux * s_dist
    st_y = oy + uy * s_dist

    fade = min(1.0, (1.0 - ru) * 3.2 + 0.38)
    # Soft outer golden streak ribbon
    half_sw = 4.8 * s
    streak_poly = [
        (st_x, st_y),
        (tail_x + px * half_sw, tail_y + py * half_sw),
        (tail_x - px * half_sw, tail_y - py * half_sw),
    ]
    gdr.polygon(streak_poly, fill=(242, 212, 126, int(155 * fade)))
    gdr.line(
        [(st_x, st_y), (tip_x, tip_y)],
        fill=(244, 238, 210, int(165 * fade)),
        width=max(2, int(round(4.0 * s))),
    )

    # Crisp arrow shaft (golden rim + luminous golden-white core)
    shaft_w = max(2, int(round(3.0 * s)))
    core_w = max(1, int(round(1.6 * s)))
    cdr.line([(tail_x, tail_y), (tip_x, tip_y)], fill=(232, 168, 72, int(230 * fade)), width=shaft_w)
    cdr.line([(tail_x, tail_y), (tip_x, tip_y)], fill=(244, 238, 210, int(245 * fade)), width=core_w)

    # Crisp arrowhead
    hd_len = 13.0 * s
    hd_hw = 5.0 * s
    hd_base_x = tip_x - ux * hd_len
    hd_base_y = tip_y - uy * hd_len
    head_poly = [
        (tip_x + ux * (2.5 * s), tip_y + uy * (2.5 * s)),
        (hd_base_x + px * hd_hw, hd_base_y + py * hd_hw),
        (hd_base_x + ux * (3.0 * s), hd_base_y + uy * (3.0 * s)),
        (hd_base_x - px * hd_hw, hd_base_y - py * hd_hw),
    ]
    cdr.polygon(
        head_poly,
        fill=(244, 238, 210, int(245 * fade)),
        outline=(224, 152, 68, int(225 * fade)),
    )

    # Subtle twin fletching feathers at arrow tail
    fl_len = 11.0 * s
    fl_hw = 4.2 * s
    fl_front_x = tail_x + ux * fl_len
    fl_front_y = tail_y + uy * fl_len
    cdr.line(
        [(fl_front_x, fl_front_y), (tail_x + px * fl_hw, tail_y + py * fl_hw)],
        fill=(242, 212, 126, int(215 * fade)),
        width=max(1, int(round(1.8 * s))),
    )
    cdr.line(
        [(fl_front_x, fl_front_y), (tail_x - px * fl_hw, tail_y - py * fl_hw)],
        fill=(242, 212, 126, int(215 * fade)),
        width=max(1, int(round(1.8 * s))),
    )

    glow_ov = _clamp_rgba_codec_safe(glow_ov.filter(ImageFilter.GaussianBlur(radius=1.4)), lo=10, hi=244)
    crisp_ov = _clamp_rgba_codec_safe(crisp_ov, lo=10, hi=244)
    composite_rgba_onto_rgb(canvas_rgb, glow_ov)
    composite_rgba_onto_rgb(canvas_rgb, crisp_ov)


def _clamp_rgba_codec_safe(img: Image.Image, lo: int = 10, hi: int = 244) -> Image.Image:
    """Clamp RGBA buffer RGB channels into codec-safe [lo, hi] while keeping transparent base warm."""
    arr = np.array(img, dtype=np.uint8, copy=True)
    zero_a = arr[:, :, 3] == 0
    arr[zero_a, 0] = _WARM_TRANSPARENT[0]
    arr[zero_a, 1] = _WARM_TRANSPARENT[1]
    arr[zero_a, 2] = _WARM_TRANSPARENT[2]
    np.clip(arr[:, :, :3], lo, hi, out=arr[:, :, :3])
    return Image.fromarray(arr, mode="RGBA")


# Precomputed codec-safe [10, 244] Kurokoma LUTs & 5x5 morphological kernel for < 2 ms/frame @ 720p
_KUROKOMA_KERNEL_5X5 = (
    _cv2.getStructuringElement(_cv2.MORPH_ELLIPSE, (5, 5)) if _cv2 is not None else None
)
_KUROKOMA_LUT_PHASE0 = np.full((256, 1, 3), (22, 16, 30), dtype=np.uint8)
_KUROKOMA_LUT_PHASE0[0, 0] = (22, 16, 30)     # BG: deep warm umber-indigo ink
_KUROKOMA_LUT_PHASE0[1, 0] = (236, 212, 164)  # BG cut-ins: warm ivory-gold radial flash
_KUROKOMA_LUT_PHASE0[2, 0] = (24, 16, 32)     # FG inner contour: crisp dark umber ink
_KUROKOMA_LUT_PHASE0[3, 0] = (238, 228, 200)  # FG silhouette: stark luminous warm ivory-gold

_KUROKOMA_LUT_PHASE1 = np.full((256, 1, 3), (236, 224, 194), dtype=np.uint8)
_KUROKOMA_LUT_PHASE1[0, 0] = (236, 224, 194)  # BG: warm radiant ivory-gold
_KUROKOMA_LUT_PHASE1[1, 0] = (26, 18, 34)     # BG cut-ins: sharp dark umber radial cut-ins
_KUROKOMA_LUT_PHASE1[2, 0] = (238, 212, 148)  # FG inner contour: warm golden rim edge
_KUROKOMA_LUT_PHASE1[3, 0] = (24, 16, 32)     # FG silhouette: stark deep umber-ink


def render_kurokoma_impact_frame(
    canvas_rgb: np.ndarray,
    hero_alpha_mask: np.ndarray,
    *,
    frame_phase: int = 0,
    impact_xy: Optional[Tuple[float, float]] = None,
) -> np.ndarray:
    """Render a silhouette-aware 2-frame Kurokoma impact frame (< 3 ms/frame at 720p).

    Codec-safe [10, 244] RGB clamping (zero pure black 0 or pure white 255 pixels):
      - frame_phase == 0 (Dark Ink Polarity):
          * Background (hero_alpha < 32): deep warm umber-indigo ink (22, 16, 30) with
            bold jagged graphic radial cut-ins (236, 212, 164) radiating from impact_xy.
          * Foreground hero silhouette (hero_alpha >= 32): stark luminous warm ivory-gold
            (238, 228, 200) with crisp dark internal edge contour.
      - frame_phase == 1 (Inverted Bright Polarity):
          * Background (hero_alpha < 32): warm radiant ivory-gold (236, 224, 194) with
            sharp dark umber radial cut-ins (26, 18, 34).
          * Foreground hero silhouette (hero_alpha >= 32): stark deep umber-ink (24, 16, 32)
            with warm golden rim edge.
    """
    h, w = int(canvas_rgb.shape[0]), int(canvas_rgb.shape[1])

    # Normalize hero_alpha_mask to (H, W) uint8
    alpha = np.asarray(hero_alpha_mask)
    if alpha.ndim == 3:
        alpha = alpha[:, :, 3] if alpha.shape[2] >= 4 else alpha[:, :, 0]
    if alpha.dtype.kind == "f":
        scale_f = 255.0 if float(alpha.max()) <= 1.0 else 1.0
        alpha_u8 = np.clip(alpha * scale_f, 0.0, 255.0).astype(np.uint8)
    else:
        alpha_u8 = alpha.astype(np.uint8, copy=False)

    if alpha_u8.shape[0] != h or alpha_u8.shape[1] != w:
        if _cv2 is not None:
            alpha_u8 = _cv2.resize(alpha_u8, (w, h), interpolation=_cv2.INTER_NEAREST)
        else:
            alpha_u8 = np.asarray(
                Image.fromarray(alpha_u8, mode="L").resize((w, h), resample=Image.NEAREST),
                dtype=np.uint8,
            )

    if impact_xy is None:
        ix, iy = w * 0.5, h * 0.5
    else:
        ix, iy = float(impact_xy[0]), float(impact_xy[1])
        if 0.0 <= ix <= 1.0 and 0.0 <= iy <= 1.0 and w > 2 and h > 2:
            ix *= w
            iy *= h

    phase = int(frame_phase) % 2

    # Build bold jagged graphic radial cut-in polygons radiating outward from impact_xy
    n_wedges = 16
    r_outer = math.hypot(w, h) * 1.06
    min_dim = float(min(w, h))
    phase_rot = 0.095 if phase == 1 else 0.0
    polys = []
    for i in range(n_wedges):
        base_ang = (i / float(n_wedges)) * math.tau + phase_rot + ((i * 11) % 5 - 2) * 0.022
        r_in = min_dim * (0.17 + 0.13 * (((i * 7 + phase * 3) % 4) / 3.0))
        r_m1 = r_in + (r_outer - r_in) * 0.34
        r_m2 = r_in + (r_outer - r_in) * 0.67
        half_w = 0.022 + 0.015 * ((i * 5 + phase) % 3) / 2.0
        kink = 0.018 if (i % 2 == 0) else -0.018

        c0, s0 = math.cos(base_ang), math.sin(base_ang)
        a_l1 = base_ang - half_w * 0.45 + kink
        a_l2 = base_ang - half_w * 0.85 - kink * 0.6
        a_lo = base_ang - half_w
        a_ro = base_ang + half_w
        a_r2 = base_ang + half_w * 0.85 - kink * 0.6
        a_r1 = base_ang + half_w * 0.45 + kink

        polys.append([
            (int(round(ix + c0 * r_in)), int(round(iy + s0 * r_in))),
            (int(round(ix + math.cos(a_l1) * r_m1)), int(round(iy + math.sin(a_l1) * r_m1))),
            (int(round(ix + math.cos(a_l2) * r_m2)), int(round(iy + math.sin(a_l2) * r_m2))),
            (int(round(ix + math.cos(a_lo) * r_outer)), int(round(iy + math.sin(a_lo) * r_outer))),
            (int(round(ix + math.cos(a_ro) * r_outer)), int(round(iy + math.sin(a_ro) * r_outer))),
            (int(round(ix + math.cos(a_r2) * r_m2)), int(round(iy + math.sin(a_r2) * r_m2))),
            (int(round(ix + math.cos(a_r1) * r_m1)), int(round(iy + math.sin(a_r1) * r_m1))),
        ])

    if _cv2 is not None:
        # Fast 1-channel label map (0=BG, 1=BG cut-in, 2=FG rim contour, 3=FG interior) + LUT
        label = np.zeros((h, w), dtype=np.uint8)
        cv_polys = [np.array(p, dtype=np.int32) for p in polys]
        _cv2.fillPoly(label, cv_polys, 1)
        _, fg1 = _cv2.threshold(alpha_u8, 31, 1, _cv2.THRESH_BINARY)
        eroded1 = _cv2.erode(fg1, _KUROKOMA_KERNEL_5X5, iterations=1)
        # fg_code = 2 * fg1 + eroded1 -> 0 (BG), 2 (FG inner contour), 3 (FG interior)
        _cv2.add(fg1, fg1, dst=fg1)
        _cv2.add(fg1, eroded1, dst=fg1)
        _cv2.max(label, fg1, dst=label)
        lut = _KUROKOMA_LUT_PHASE0 if phase == 0 else _KUROKOMA_LUT_PHASE1
        # OpenCV applyColorMap maps 1-ch indices directly through the (256, 1, 3) RGB LUT
        return _cv2.applyColorMap(label, lut)

    # Pure NumPy + PIL fallback when OpenCV is unavailable
    lut = _KUROKOMA_LUT_PHASE0 if phase == 0 else _KUROKOMA_LUT_PHASE1
    bg_col = tuple(int(c) for c in lut[0, 0])
    cut_col = tuple(int(c) for c in lut[1, 0])
    rim_col = tuple(int(c) for c in lut[2, 0])
    fg_col = tuple(int(c) for c in lut[3, 0])

    bg_img = Image.new("RGB", (w, h), bg_col)
    bdr = ImageDraw.Draw(bg_img)
    for p in polys:
        bdr.polygon(p, fill=cut_col)
    out = np.array(bg_img, dtype=np.uint8, copy=True)

    fg_mask = alpha_u8 >= 32
    if np.any(fg_mask):
        out[fg_mask] = fg_col
        eroded = fg_mask.copy()
        eroded[2:-2, 2:-2] &= (
            fg_mask[:-4, 2:-2]
            & fg_mask[4:, 2:-2]
            & fg_mask[2:-2, :-4]
            & fg_mask[2:-2, 4:]
        )
        eroded[:2, :] = False
        eroded[-2:, :] = False
        eroded[:, :2] = False
        eroded[:, -2:] = False
        out[fg_mask & (~eroded)] = rim_col

    np.clip(out, 10, 244, out=out)
    return out


def _catmull_rom_subdivide(
    pts: Sequence[Tuple[float, float]],
    samples_per_seg: int = 8,
) -> list[Tuple[float, float]]:
    """Smoothly subdivide 2+ control points via Catmull-Rom (3+) or quadratic interpolation (2)."""
    n = len(pts)
    if n <= 1:
        return [(float(p[0]), float(p[1])) for p in pts]
    clean = [(float(p[0]), float(p[1])) for p in pts]
    if n == 2:
        p0, p1 = clean[0], clean[1]
        # Subtle perpendicular bow so a 2-cel sweep still feels organic and kinetic
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ctrl = (mx - dy * 0.08, my + dx * 0.08)
        out: list[Tuple[float, float]] = []
        steps = max(4, int(samples_per_seg))
        for i in range(steps + 1):
            t = i / float(steps)
            omt = 1.0 - t
            x = omt * omt * p0[0] + 2.0 * omt * t * ctrl[0] + t * t * p1[0]
            y = omt * omt * p0[1] + 2.0 * omt * t * ctrl[1] + t * t * p1[1]
            out.append((x, y))
        return out

    # Pad mirrored phantom endpoints so the Catmull-Rom curve interpolates all real sockets
    p_start = (2.0 * clean[0][0] - clean[1][0], 2.0 * clean[0][1] - clean[1][1])
    p_end = (2.0 * clean[-1][0] - clean[-2][0], 2.0 * clean[-1][1] - clean[-2][1])
    ext = [p_start] + clean + [p_end]
    out = []
    steps = max(4, int(samples_per_seg))
    for seg in range(n - 1):
        p0, p1, p2, p3 = ext[seg], ext[seg + 1], ext[seg + 2], ext[seg + 3]
        for j in range(steps):
            t = j / float(steps)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    out.append(clean[-1])
    return out


def render_ribbon_weapon_trail_pil(
    width: int,
    height: int,
    tip_history: Sequence[Tuple[float, float]],
    grip_history: Sequence[Tuple[float, float]],
    *,
    core_rgb: Tuple[int, int, int] = (242, 230, 196),
    edge_rgb: Tuple[int, int, int] = (232, 148, 56),
    dry_brush_striations: int = 5,
) -> Image.Image:
    """Render a 3-cel (2-6 socket) Catmull-Rom tracked ribbon weapon trail (RGBA, no 140px clamp).

    Draws:
      1. Tapered translucent edge wash (`edge_rgb`) with soft atmospheric glow
      2. Bright tapered energy core (`core_rgb`) hugging the leading blade/arrow edge
      3. `dry_brush_striations` crisp curved dry-brush speed arcs along the sweep
    """
    w, h = int(width), int(height)
    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    n_pts = min(len(tip_history), len(grip_history))
    if n_pts < 2:
        return glow_ov

    tips_in = list(tip_history[-6:]) if len(tip_history) > 6 else list(tip_history[:n_pts])
    grips_in = list(grip_history[-6:]) if len(grip_history) > 6 else list(grip_history[:n_pts])
    m = min(len(tips_in), len(grips_in))
    tips_in = tips_in[-m:]
    grips_in = grips_in[-m:]

    tips = _catmull_rom_subdivide(tips_in, samples_per_seg=8)
    grips = _catmull_rom_subdivide(grips_in, samples_per_seg=8)
    n_samp = min(len(tips), len(grips))
    if n_samp < 2:
        return glow_ov

    c_rgb = (
        max(10, min(244, int(core_rgb[0]))),
        max(10, min(244, int(core_rgb[1]))),
        max(10, min(244, int(core_rgb[2]))),
    )
    e_rgb = (
        max(10, min(244, int(edge_rgb[0]))),
        max(10, min(244, int(edge_rgb[1]))),
        max(10, min(244, int(edge_rgb[2]))),
    )

    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    denom = float(n_samp - 1)
    edge_inner: list[Tuple[float, float]] = []
    core_inner: list[Tuple[float, float]] = []
    for k in range(n_samp):
        u = k / denom
        tx, ty = tips[k]
        gx, gy = grips[k]
        # Taper smoothly from pinpoint at oldest cel (u=0) to full blade span at newest cel (u=1)
        span_edge = 0.08 + 0.92 * (u ** 0.72)
        span_core = 0.05 + 0.44 * (u ** 0.85)
        edge_inner.append((tx + (gx - tx) * span_edge, ty + (gy - ty) * span_edge))
        core_inner.append((tx + (gx - tx) * span_core, ty + (gy - ty) * span_core))

    # 1. Tapered translucent edge wash (segmented quads for smooth opacity ramp)
    for k in range(n_samp - 1):
        u_mid = (k + 0.5) / denom
        a_wash = int(max(12, min(215, (u_mid ** 1.20) * 210.0)))
        quad_edge = [tips[k], tips[k + 1], edge_inner[k + 1], edge_inner[k]]
        gdr.polygon(quad_edge, fill=(e_rgb[0], e_rgb[1], e_rgb[2], a_wash))

        # 2. Bright tapered energy core along the leading blade sweep
        a_core = int(max(18, min(240, (u_mid ** 1.05) * 238.0)))
        quad_core = [tips[k], tips[k + 1], core_inner[k + 1], core_inner[k]]
        cdr.polygon(quad_core, fill=(c_rgb[0], c_rgb[1], c_rgb[2], a_core))

    # Crisp leading tip arc highlight
    for k in range(n_samp - 1):
        u_mid = (k + 0.5) / denom
        a_tip = int(max(24, min(244, (u_mid ** 0.85) * 244.0)))
        w_tip = max(1, int(round(1.5 + 3.0 * u_mid)))
        cdr.line([tips[k], tips[k + 1]], fill=(c_rgb[0], c_rgb[1], c_rgb[2], a_tip), width=w_tip)

    # 3. Crisp curved dry-brush speed striations along the blade/arrow sweep
    n_str = max(0, int(dry_brush_striations))
    for s in range(n_str):
        frac = 0.12 + 0.76 * (s / float(max(1, n_str - 1))) if n_str > 1 else 0.35
        # Stagger start/end for hand-inked dry-brush bristle tapering
        k_start = max(0, int(round((0.06 + 0.14 * ((s * 3) % 4) / 3.0) * (n_samp - 1))))
        k_end = n_samp - 1 - (1 if (s % 3 == 2 and n_samp > 5) else 0)
        s_col = c_rgb if (s % 2 == 0) else e_rgb
        s_width = 2 if (s % 2 == 0) else 1
        for k in range(k_start, max(k_start, k_end)):
            # Dry-brush bristle skip on older tail segments
            if k < n_samp // 3 and ((k + s) % 3 == 0):
                continue
            u0 = k / denom
            u1 = (k + 1) / denom
            r0 = frac * (0.12 + 0.88 * (u0 ** 0.68))
            r1 = frac * (0.12 + 0.88 * (u1 ** 0.68))
            p0 = (tips[k][0] + (grips[k][0] - tips[k][0]) * r0, tips[k][1] + (grips[k][1] - tips[k][1]) * r0)
            p1 = (tips[k + 1][0] + (grips[k + 1][0] - tips[k + 1][0]) * r1, tips[k + 1][1] + (grips[k + 1][1] - tips[k + 1][1]) * r1)
            a_str = int(max(30, min(238, ((0.5 * (u0 + u1)) ** 0.9) * 232.0)))
            cdr.line([p0, p1], fill=(s_col[0], s_col[1], s_col[2], a_str), width=s_width)

    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(radius=2.0))
    glow_ov.alpha_composite(crisp_ov)
    return _clamp_rgba_codec_safe(glow_ov, lo=10, hi=244)


def render_anime_speedlines_pil(
    size: Tuple[int, int],
    center_xy: Optional[Tuple[float, float]] = None,
    alpha: float = 0.85,
    *,
    frame_idx: int = 0,
    mode: str = "radial",
    depth_layer: str = "fg",
    angle_deg: float = 0.0,
    color_rgb: Tuple[int, int, int] = (242, 224, 168),
    ink_rgb: Tuple[int, int, int] = (44, 30, 22),
    n_rays: int = 48,
    seed: int = 19,
) -> Image.Image:
    """Render frame-animated split-depth anime speedlines (RGBA, codec-safe [10, 244]).

    Args:
      frame_idx: Deterministic per-frame seed driving angle/length jitter & 24fps strobe.
      mode: "radial" (burst around center_xy) or "whip_pan" (horizontal/angled kinetic streaks).
      depth_layer: "mid_bg" (dense energy streaks behind hero) or "fg" (peripheral framing
                   streaks with clear center safe-zone).
    """
    w, h = int(size[0]), int(size[1])
    ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    a_master = max(0.0, min(1.0, float(alpha)))
    if a_master <= 0.02:
        return ov

    if center_xy is None:
        cx, cy = w * 0.5, h * 0.5
    else:
        cx, cy = float(center_xy[0]), float(center_xy[1])
        if 0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0 and w > 2 and h > 2:
            cx *= w
            cy *= h

    m_norm = (mode or "radial").strip().lower()
    d_norm = (depth_layer or "fg").strip().lower()
    f_idx = int(frame_idx)
    rng = random.Random(
        (int(seed) * 1000003)
        ^ (f_idx * 9176 + (17 if m_norm == "whip_pan" else 0) + (31 if d_norm == "mid_bg" else 0))
    )

    c_hi = (
        max(10, min(244, int(color_rgb[0]))),
        max(10, min(244, int(color_rgb[1]))),
        max(10, min(244, int(color_rgb[2]))),
    )
    c_ink = (
        max(10, min(244, int(ink_rgb[0]))),
        max(10, min(244, int(ink_rgb[1]))),
        max(10, min(244, int(ink_rgb[2]))),
    )

    dr = ImageDraw.Draw(ov)

    if m_norm == "whip_pan":
        ang_rad = math.radians(float(angle_deg))
        ux, uy = math.cos(ang_rad), math.sin(ang_rad)
        px, py = -uy, ux
        diag = math.hypot(w, h)
        count = int(round(max(16, int(n_rays)) * (1.45 if d_norm == "mid_bg" else 0.95)))
        for i in range(count):
            # Deterministic per-frame strobe drop (~15%) for authentic 24fps flicker
            if rng.random() < 0.14:
                continue
            if d_norm == "mid_bg":
                lat = rng.uniform(-0.52, 0.52) * max(w, h)
                s_len = rng.uniform(0.32, 0.92) * diag
                s_half_w = rng.uniform(1.6, 5.2)
                al_mul = rng.uniform(0.45, 0.88)
            else:
                # Peripheral bands preserving clear center safe-zone
                side = -1.0 if (i % 2 == 0) else 1.0
                lat = side * rng.uniform(0.24, 0.54) * h
                s_len = rng.uniform(0.26, 0.72) * diag
                s_half_w = rng.uniform(2.2, 6.5)
                al_mul = rng.uniform(0.55, 1.00)

            along = rng.uniform(-0.45, 0.45) * diag
            mx = cx + ux * along + px * lat
            my = cy + uy * along + py * lat
            p_start = (mx - ux * (s_len * 0.5), my - uy * (s_len * 0.5))
            p_end = (mx + ux * (s_len * 0.5), my + uy * (s_len * 0.5))
            p_top = (mx + px * s_half_w, my + py * s_half_w)
            p_bot = (mx - px * s_half_w, my - py * s_half_w)
            col = c_hi if (i % 3 != 0) else c_ink
            al = int(max(18, min(225, 165.0 * a_master * al_mul)))
            dr.polygon([p_start, p_top, p_end, p_bot], fill=(col[0], col[1], col[2], al))
    else:
        # Radial anime speedlines
        r_outer = math.hypot(w, h) * 1.05
        min_dim = float(min(w, h))
        count = int(round(max(18, int(n_rays)) * (1.45 if d_norm == "mid_bg" else 1.0)))
        frame_rot = rng.uniform(0.0, math.tau / max(1, count))
        for i in range(count):
            # Per-frame strobe jitter
            if rng.random() < 0.12:
                continue
            ang = (i / float(count)) * math.tau + frame_rot + rng.uniform(-0.028, 0.028)
            if d_norm == "mid_bg":
                # Dense energy streaks behind the hero reaching closer to impact core
                r_in = min_dim * rng.uniform(0.09, 0.25)
                half_w = rng.uniform(0.010, 0.024)
                al_mul = rng.uniform(0.45, 0.85)
            else:
                # Peripheral high-speed framing streaks with clear center safe-zone
                r_in = min_dim * rng.uniform(0.31, 0.46)
                half_w = rng.uniform(0.008, 0.018)
                al_mul = rng.uniform(0.55, 1.00)

            p0 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in)
            p1 = (cx + math.cos(ang - half_w) * r_outer, cy + math.sin(ang - half_w) * r_outer)
            p2 = (cx + math.cos(ang + half_w) * r_outer, cy + math.sin(ang + half_w) * r_outer)
            col = c_hi if ((i + f_idx) % 2 == 0) else c_ink
            al = int(max(18, min(220, 155.0 * a_master * al_mul)))
            dr.polygon([p0, p1, p2], fill=(col[0], col[1], col[2], al))

    return _clamp_rgba_codec_safe(ov, lo=10, hi=244)


def apply_impact_flash_and_speedlines_pil(
    canvas_rgb: np.ndarray,
    state: CombatFrameState,
    impact_xy_norm: Tuple[float, float] = (0.55, 0.45),
    *,
    frame_idx: int = 0,
    mode: str = "radial",
    depth_layer: str = "fg",
) -> None:
    """Apply warm sepia-ink/ivory polarity impact flash + animated anime speedlines in-place."""
    h, w, _ = canvas_rgb.shape
    cx, cy = impact_xy_norm[0] * w, impact_xy_norm[1] * h

    # 1. Impact Polarity Flash (warm-crayon safe: never pure black/white!)
    if state.flash_polarity == "dark_ink":
        lum = (0.299 * canvas_rgb[:, :, 0] + 0.587 * canvas_rgb[:, :, 1] + 0.114 * canvas_rgb[:, :, 2])
        hi = lum > 135
        dark = np.array([34, 24, 18], dtype=np.uint8)
        gold = np.array([244, 210, 128], dtype=np.uint8)
        canvas_rgb[:] = np.where(hi[:, :, None], gold, dark)
    elif state.flash_polarity == "warm_ivory":
        lifted = canvas_rgb.astype(np.float32) * 1.32 + np.array([28.0, 22.0, 10.0], dtype=np.float32)
        canvas_rgb[:] = np.clip(lifted, 22, 244).astype(np.uint8)

    # 2. Frame-Animated Split-Depth Anime Speedlines
    if state.speedline_alpha > 0.05:
        ov = render_anime_speedlines_pil(
            (w, h),
            (cx, cy),
            alpha=state.speedline_alpha,
            frame_idx=frame_idx,
            mode=mode,
            depth_layer=depth_layer,
        )
        composite_rgba_onto_rgb(canvas_rgb, ov)

    # 3. Expanding Shockwave Ring + Yutapon Debris Cubes
    if 0.01 < state.shock_u < 0.98:
        ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
        dr = ImageDraw.Draw(ov)
        su = state.shock_u
        rad = 32.0 + su * 340.0
        a_ring = int(max(0, (1.0 - su) * 215))
        dr.ellipse([cx - rad, cy - rad * 0.72, cx + rad, cy + rad * 0.72], outline=(242, 210, 120, a_ring), width=max(2, int(10 * (1.0 - su))))
        for j in range(14):
            ang = j * (math.tau / 14.0) + 0.25
            dist = 24.0 + su * (180.0 + (j % 4) * 55.0)
            dx = cx + math.cos(ang) * dist
            dy = cy + math.sin(ang) * dist + (su * su) * 95.0
            sz = max(3, int((10 + (j % 3) * 4) * (1.0 - su * 0.55)))
            dr.rectangle([dx - sz, dy - sz, dx + sz, dy + sz], fill=(92, 62, 42, a_ring), outline=(38, 26, 18, a_ring))
        composite_rgba_onto_rgb(canvas_rgb, ov)


def render_divine_astra_aura_pil(
    size: Tuple[int, int],
    center_xy: Tuple[float, float],
    phase_u: float,
    *,
    color_mode: str = "gold",
) -> Image.Image:
    """Render radiating golden-saffron/amber mandala rings + rising divine motes (RGBA, warm-crayon safe)."""
    w, h = int(size[0]), int(size[1])
    u = max(0.0, min(1.0, float(phase_u)))
    cx, cy = float(center_xy[0]), float(center_xy[1])

    mode = (color_mode or "gold").strip().lower()
    if mode in ("indigo", "cosmic", "neelakantha"):
        core_col = (242, 234, 206)
        mid_col = (128, 162, 224)
        rim_col = (74, 102, 174)
    elif mode in ("crimson", "shakti", "fire"):
        core_col = (244, 228, 184)
        mid_col = (242, 152, 62)
        rim_col = (212, 78, 42)
    else:
        core_col = (244, 236, 202)
        mid_col = (242, 210, 122)
        rim_col = (224, 128, 44)

    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    envelope = math.sin(min(1.0, u * 1.15) * math.pi * 0.85) * (0.65 + 0.35 * math.sin(u * math.tau * 2.0))
    envelope = max(0.25, min(1.0, envelope))
    base_r = min(w, h) * 0.16

    # Soft inner aura halo
    r_halo = base_r * (1.15 + 0.25 * math.sin(u * math.tau))
    gdr.ellipse(
        [cx - r_halo, cy - r_halo, cx + r_halo, cy + r_halo],
        fill=(mid_col[0], mid_col[1], mid_col[2], int(82 * envelope)),
    )
    r_core = base_r * 0.42
    gdr.ellipse(
        [cx - r_core, cy - r_core, cx + r_core, cy + r_core],
        fill=(core_col[0], core_col[1], core_col[2], int(135 * envelope)),
    )

    # Expanding mandala rings
    for k in range(3):
        ring_phase = (u + k * 0.33) % 1.0
        r_ring = base_r * (0.45 + ring_phase * 1.35)
        a_ring = int(max(24, (1.0 - ring_phase) * 205 * envelope))
        w_ring = max(2, int(round(4.5 * (1.0 - ring_phase * 0.55))))
        cdr.ellipse(
            [cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring],
            outline=(mid_col[0], mid_col[1], mid_col[2], a_ring),
            width=w_ring,
        )

    # Rotating 12-petal sacred chakra / mandala spokes
    n_spokes = 12
    rot = u * math.tau * 0.65
    r_in = base_r * 0.36
    r_out = base_r * 1.08
    for i in range(n_spokes):
        ang = rot + i * (math.tau / n_spokes)
        p0 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in)
        p1 = (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)
        col = core_col if (i % 2 == 0) else rim_col
        cdr.line([p0, p1], fill=(col[0], col[1], col[2], int(185 * envelope)), width=2)
        # Small petal diamond at outer tip
        px, py = -math.sin(ang), math.cos(ang)
        tip = (cx + math.cos(ang) * (r_out + 10.0), cy + math.sin(ang) * (r_out + 10.0))
        mid_pt = (cx + math.cos(ang) * (r_out - 4.0), cy + math.sin(ang) * (r_out - 4.0))
        cdr.polygon(
            [
                tip,
                (mid_pt[0] + px * 5.0, mid_pt[1] + py * 5.0),
                (mid_pt[0] - math.cos(ang) * 8.0, mid_pt[1] - math.sin(ang) * 8.0),
                (mid_pt[0] - px * 5.0, mid_pt[1] - py * 5.0),
            ],
            fill=(mid_col[0], mid_col[1], mid_col[2], int(170 * envelope)),
        )

    # Rising divine motes
    for m in range(16):
        m_phase = (u * 1.4 + m * 0.19) % 1.0
        ang_m = (m * 2.39996) + u * 0.8
        spread_x = math.cos(ang_m) * (base_r * (0.30 + 0.75 * ((m % 5) / 4.0)))
        rise_y = -m_phase * (base_r * 1.9) + math.sin(ang_m) * (base_r * 0.25)
        mx = cx + spread_x
        my = cy + rise_y
        mr = max(2.2, 5.5 * (1.0 - m_phase * 0.5))
        ma = int(max(20, (1.0 - m_phase) * 225 * envelope))
        m_col = core_col if (m % 3 == 0) else mid_col
        cdr.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(m_col[0], m_col[1], m_col[2], ma))

    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(radius=3.0))
    glow_ov.alpha_composite(crisp_ov)
    return _clamp_rgba_codec_safe(glow_ov, lo=10, hi=244)


def render_yutapon_debris_pil(
    size: Tuple[int, int],
    impact_xy: Tuple[float, float],
    phase_u: float,
    *,
    seed: int = 7,
    depth_layer: str = "all",
) -> Image.Image:
    """Render tumbling warm-sandstone/umber Yutapon debris cubes + ground dust shockwave ring (RGBA).

    Args:
      depth_layer:
        - "all" (default): preserves full combined ground shockwave + tumbling debris cubes.
        - "mid_bg": smaller background rubble shards with ground-bounce trajectory behind actors.
        - "fg": larger, fast-moving foreground rock shards flying past camera with DOF/motion blur.
    """
    w, h = int(size[0]), int(size[1])
    res_scale = max(0.1, min(w, h) / 720.0)
    u = max(0.0, min(1.0, float(phase_u)))
    ix, iy = float(impact_xy[0]), float(impact_xy[1])
    layer = (depth_layer or "all").strip().lower()

    ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    dr = ImageDraw.Draw(ov)

    fade = max(0.0, min(1.0, (1.0 - u) * 1.35))
    if fade <= 0.02:
        return ov

    if layer == "fg":
        # Larger, fast-moving foreground rock shards flying past the camera with soft DOF blur
        rng = random.Random(int(seed) + 409)
        n_fg = 9
        for j in range(n_fg):
            ang_launch = rng.uniform(-math.pi * 0.94, -math.pi * 0.06)
            speed = rng.uniform(340.0, 680.0) * res_scale
            vx = math.cos(ang_launch) * speed * (1.25 if (j % 2 == 0) else 0.95)
            vy = math.sin(ang_launch) * speed * 0.85
            grav = 310.0 * res_scale
            cx = ix + vx * u
            cy = iy + vy * u + 0.5 * grav * (u * u)

            # Perspective scale-up as shards rocket past the lens
            cube_r = rng.uniform(16.0, 32.0) * (0.82 + 0.50 * u) * res_scale
            rot = rng.uniform(0.0, math.tau) + rng.uniform(-10.0, 10.0) * u
            ca, sa = math.cos(rot), math.sin(rot)
            aspect = rng.uniform(0.62, 1.18)
            pts = []
            for vx_l, vy_l in (
                (-cube_r, -cube_r * aspect),
                (cube_r * 0.92, -cube_r * aspect * 0.88),
                (cube_r, cube_r * aspect),
                (-cube_r * 0.86, cube_r * aspect * 0.94),
            ):
                pts.append((cx + vx_l * ca - vy_l * sa, cy + vx_l * sa + vy_l * ca))

            cube_a = int(228 * fade)
            fill_col = (
                (112, 76, 52, cube_a)
                if (j % 3 == 0)
                else ((84, 56, 38, cube_a) if (j % 3 == 1) else (148, 106, 72, cube_a))
            )
            dr.polygon(pts, fill=fill_col, outline=(34, 22, 16, cube_a))
            dr.line([pts[0], pts[1], pts[2]], fill=(224, 186, 134, int(185 * fade)), width=max(1, int(round(3 * res_scale))))

        ov = ov.filter(ImageFilter.GaussianBlur(radius=max(0.5, 2.2 * res_scale)))
        return _clamp_rgba_codec_safe(ov, lo=10, hi=244)

    # 1. Expanding elliptical ground dust shockwave ring + warm dust puffs ("all" and "mid_bg")
    ring_scale = 0.86 if layer == "mid_bg" else 1.0
    ring_rx = (28.0 + u * 290.0) * ring_scale * res_scale
    ring_ry = ring_rx * 0.28
    ring_a = int((175 if layer == "mid_bg" else 205) * fade)
    ring_w = max(1, int(round((7.5 if layer == "mid_bg" else 9.0) * (1.0 - u * 0.75) * res_scale)))
    dr.ellipse(
        [ix - ring_rx, iy - ring_ry, ix + ring_rx, iy + ring_ry],
        outline=(232, 194, 134, ring_a),
        width=ring_w,
    )
    inner_rx = ring_rx * 0.72
    inner_ry = inner_rx * 0.26
    dr.ellipse(
        [ix - inner_rx, iy - inner_ry, ix + inner_rx, iy + inner_ry],
        outline=(184, 138, 92, int((145 if layer == "mid_bg" else 165) * fade)),
        width=max(1, ring_w // 2),
    )

    rng = random.Random(int(seed) + (197 if layer == "mid_bg" else 0))
    # Soft warm-sandstone dust clouds along the shockwave perimeter
    for d in range(10):
        ang_d = (d / 10.0) * math.tau + rng.uniform(-0.18, 0.18)
        dist_d = (0.35 + 0.65 * u) * (110.0 + rng.uniform(-20.0, 35.0)) * ring_scale * res_scale
        dx = ix + math.cos(ang_d) * dist_d
        dy = iy + math.sin(ang_d) * dist_d * 0.26 - u * 18.0 * res_scale
        drad = (14.0 + u * 22.0) * rng.uniform(0.75, 1.25) * ring_scale * res_scale
        da = int((90 if layer == "mid_bg" else 105) * fade)
        dr.ellipse([dx - drad, dy - drad * 0.7, dx + drad, dy + drad * 0.7], fill=(198, 162, 118, da))

    if layer == "mid_bg":
        # 2a. Smaller background rubble shards with realistic ground-bounce trajectory
        n_bg = 18
        for j in range(n_bg):
            ang_launch = rng.uniform(-math.pi * 0.90, -math.pi * 0.10)
            speed = rng.uniform(110.0, 260.0) * res_scale
            vx = math.cos(ang_launch) * speed
            vy = math.sin(ang_launch) * speed * 0.82
            grav = 560.0 * res_scale
            ground_y = iy + rng.uniform(6.0, 24.0) * res_scale
            disc = max(0.0, vy * vy + 2.0 * grav * (ground_y - iy))
            t_hit = (-vy + math.sqrt(disc)) / grav

            if u <= t_hit:
                cx = ix + vx * u
                cy = iy + vy * u + 0.5 * grav * (u * u)
            else:
                dt_b = u - t_hit
                restitution = rng.uniform(0.42, 0.62)
                vy_b = -abs(vy + grav * t_hit) * restitution
                cx = ix + vx * t_hit + (vx * 0.76) * dt_b
                cy = min(ground_y, ground_y + vy_b * dt_b + 0.5 * grav * (dt_b * dt_b))

            cube_r = rng.uniform(4.2, 10.2) * (1.0 - 0.28 * u) * res_scale
            rot = rng.uniform(0.0, math.tau) + rng.uniform(-6.5, 6.5) * u
            ca, sa = math.cos(rot), math.sin(rot)
            aspect = rng.uniform(0.68, 1.15)
            pts = []
            for vx_l, vy_l in (
                (-cube_r, -cube_r * aspect),
                (cube_r, -cube_r * aspect),
                (cube_r, cube_r * aspect),
                (-cube_r, cube_r * aspect),
            ):
                pts.append((cx + vx_l * ca - vy_l * sa, cy + vx_l * sa + vy_l * ca))

            cube_a = int(205 * fade)
            fill_col = (
                (166, 128, 92, cube_a)
                if (j % 3 == 0)
                else ((134, 98, 68, cube_a) if (j % 3 == 1) else (196, 158, 114, cube_a))
            )
            dr.polygon(pts, fill=fill_col, outline=(52, 36, 24, cube_a))
            dr.line([pts[0], pts[1], pts[2]], fill=(232, 202, 154, int(170 * fade)), width=max(1, int(round(1 * res_scale))))

        return _clamp_rgba_codec_safe(ov, lo=10, hi=244)

    # 2b. Tumbling angular Yutapon sandstone/umber debris cubes ("all" — backward compatible)
    n_cubes = 16
    for j in range(n_cubes):
        ang_launch = rng.uniform(-math.pi * 0.92, -math.pi * 0.08)
        speed = rng.uniform(140.0, 360.0) * res_scale
        vx = math.cos(ang_launch) * speed
        vy = math.sin(ang_launch) * speed * 0.95
        grav = 420.0 * res_scale
        cx = ix + vx * u
        cy = iy + vy * u + 0.5 * grav * (u * u)

        cube_r = rng.uniform(7.0, 17.0) * (1.0 - 0.35 * u) * res_scale
        rot = rng.uniform(0.0, math.tau) + rng.uniform(-7.0, 7.0) * u
        ca, sa = math.cos(rot), math.sin(rot)
        aspect = rng.uniform(0.65, 1.15)
        pts = []
        for vx_l, vy_l in ((-cube_r, -cube_r * aspect), (cube_r, -cube_r * aspect), (cube_r, cube_r * aspect), (-cube_r, cube_r * aspect)):
            pts.append((cx + vx_l * ca - vy_l * sa, cy + vx_l * sa + vy_l * ca))

        cube_a = int(235 * fade)
        fill_col = (156, 112, 74, cube_a) if (j % 3 == 0) else ((118, 82, 54, cube_a) if (j % 3 == 1) else (194, 152, 104, cube_a))
        dr.polygon(pts, fill=fill_col, outline=(42, 28, 18, cube_a))
        # Lit top-left facet highlight for 3D Yutapon volume
        dr.line([pts[0], pts[1], pts[2]], fill=(236, 204, 152, int(200 * fade)), width=max(1, int(round(2 * res_scale))))

    return ov


def render_arrow_volley_pil(
    size: Tuple[int, int],
    origin_xy: Tuple[float, float],
    target_xy: Tuple[float, float],
    phase_u: float,
    *,
    count: int = 7,
) -> Image.Image:
    """Render a streaking golden-white feathered arrow volley with motion trails (RGBA)."""
    w, h = int(size[0]), int(size[1])
    res_scale = max(0.1, min(w, h) / 720.0)
    u = max(0.0, min(1.0, float(phase_u)))
    ox, oy = float(origin_xy[0]), float(origin_xy[1])
    tx, ty = float(target_xy[0]), float(target_xy[1])

    dx, dy = tx - ox, ty - oy
    dist = max(40.0 * res_scale, math.hypot(dx, dy))
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux

    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    n_arrows = max(1, int(count))
    arrow_len = 56.0 * res_scale
    streak_len = 96.0 * res_scale
    for i in range(n_arrows):
        # Symmetric fan offset across the volley
        frac = 0.0 if n_arrows == 1 else (i / float(n_arrows - 1) - 0.5) * 2.0
        lat_off = frac * 44.0 * res_scale
        stagger = ((i * 37) % 10) * 0.025
        au = max(0.0, min(1.0, u * 1.15 - stagger))
        if au <= 0.01:
            continue

        # Subtle parabolic arc + lateral fan spread
        arc_lift = -math.sin(au * math.pi) * (18.0 + abs(frac) * 14.0) * res_scale
        cur_dist = au * dist
        tail_x = ox + ux * cur_dist + px * lat_off * (0.4 + 0.8 * au)
        tail_y = oy + uy * cur_dist + py * lat_off * (0.4 + 0.8 * au) + arc_lift
        tip_x = tail_x + ux * arrow_len
        tip_y = tail_y + uy * arrow_len

        st_x = tail_x - ux * streak_len
        st_y = tail_y - uy * streak_len
        fade = max(0.20, min(1.0, (1.0 - au) * 2.4 + 0.35))

        # Tapered golden-white motion trail
        trail_hw = 3.8 * res_scale
        gdr.polygon(
            [(st_x, st_y), (tail_x + px * trail_hw, tail_y + py * trail_hw), (tail_x - px * trail_hw, tail_y - py * trail_hw)],
            fill=(242, 212, 126, int(145 * fade)),
        )
        gdr.line([(st_x, st_y), (tip_x, tip_y)], fill=(244, 238, 210, int(155 * fade)), width=max(1, int(round(3 * res_scale))))

        # Shaft + arrowhead + twin fletching
        cdr.line([(tail_x, tail_y), (tip_x, tip_y)], fill=(232, 168, 72, int(230 * fade)), width=max(1, int(round(3 * res_scale))))
        cdr.line([(tail_x, tail_y), (tip_x, tip_y)], fill=(244, 238, 210, int(245 * fade)), width=max(1, int(round(1 * res_scale))))
        hd_bx, hd_by = tip_x - ux * (12.0 * res_scale), tip_y - uy * (12.0 * res_scale)
        cdr.polygon(
            [
                (tip_x + ux * (2.0 * res_scale), tip_y + uy * (2.0 * res_scale)),
                (hd_bx + px * (4.5 * res_scale), hd_by + py * (4.5 * res_scale)),
                (hd_bx + ux * (2.5 * res_scale), hd_by + uy * (2.5 * res_scale)),
                (hd_bx - px * (4.5 * res_scale), hd_by - py * (4.5 * res_scale)),
            ],
            fill=(244, 238, 210, int(245 * fade)),
            outline=(224, 152, 68, int(220 * fade)),
        )
        fl_fx, fl_fy = tail_x + ux * (10.0 * res_scale), tail_y + uy * (10.0 * res_scale)
        fl_hw = 4.0 * res_scale
        fl_w = max(1, int(round(2 * res_scale)))
        cdr.line([(fl_fx, fl_fy), (tail_x + px * fl_hw, tail_y + py * fl_hw)], fill=(242, 212, 126, int(210 * fade)), width=fl_w)
        cdr.line([(fl_fx, fl_fy), (tail_x - px * fl_hw, tail_y - py * fl_hw)], fill=(242, 212, 126, int(210 * fade)), width=fl_w)

    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(radius=max(0.5, 1.3 * res_scale)))
    glow_ov.alpha_composite(crisp_ov)
    return _clamp_rgba_codec_safe(glow_ov, lo=10, hi=244)


def render_clash_sparks_pil(
    size: Tuple[int, int],
    clash_xy: Tuple[float, float],
    phase_u: float,
) -> Image.Image:
    """Render golden-amber starburst clash sparks at a weapon-impact point (RGBA)."""
    w, h = int(size[0]), int(size[1])
    u = max(0.0, min(1.0, float(phase_u)))
    cx, cy = float(clash_xy[0]), float(clash_xy[1])

    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    # Sharp peak at u=0.25 with clean decay
    burst = math.sin(min(1.0, u * 1.1) * math.pi)
    fade = max(0.18, min(1.0, burst * 1.25))
    r_halo = 44.0 + 36.0 * u
    gdr.ellipse(
        [cx - r_halo, cy - r_halo, cx + r_halo, cy + r_halo],
        fill=(242, 184, 82, int(125 * fade)),
    )

    # 8-point golden-amber starburst
    n_pts = 8
    rot = u * 0.45
    star_pts = []
    for i in range(n_pts * 2):
        ang = rot + i * (math.pi / n_pts)
        if i % 2 == 0:
            rad = (52.0 + 38.0 * burst) * (1.15 if (i % 4 == 0) else 0.78)
        else:
            rad = 11.0 + 5.0 * burst
        star_pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    cdr.polygon(star_pts, fill=(244, 236, 200, int(235 * fade)), outline=(232, 138, 44, int(215 * fade)))

    # Radiating spark streaks + flying ember flecks
    for s in range(14):
        ang_s = s * (math.tau / 14.0) + 0.17 + rot * 0.5
        r0 = 18.0 + u * (45.0 + (s % 3) * 28.0)
        r1 = r0 + 22.0 + (1.0 - u) * 28.0
        col = (244, 236, 200) if (s % 2 == 0) else (242, 162, 62)
        cdr.line(
            [(cx + math.cos(ang_s) * r0, cy + math.sin(ang_s) * r0), (cx + math.cos(ang_s) * r1, cy + math.sin(ang_s) * r1)],
            fill=(col[0], col[1], col[2], int(225 * fade)),
            width=3 if (s % 2 == 0) else 2,
        )
        ex = cx + math.cos(ang_s + 0.12) * (r1 + 10.0)
        ey = cy + math.sin(ang_s + 0.12) * (r1 + 10.0) + (u * u) * 26.0
        cdr.ellipse([ex - 2.5, ey - 2.5, ex + 2.5, ey + 2.5], fill=(242, 210, 122, int(210 * fade)))

    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(radius=2.2))
    glow_ov.alpha_composite(crisp_ov)
    return _clamp_rgba_codec_safe(glow_ov, lo=10, hi=244)


def render_water_cascade_pil(
    size: Tuple[int, int],
    top_xy: Tuple[float, float],
    target_xy: Tuple[float, float],
    phase_u: float,
    *,
    intensity: float = 1.0,
) -> Image.Image:
    """Render a dramatic warm-crayon celestial river torrent plunging from top_xy to target_xy (RGBA).

    Features layered undulating warm-teal, cream-foam, and golden-mist ribbons animated by
    `phase_u`, plus concentric splash rings and rising mist droplets bursting around `target_xy`.
    Strictly bounded to warm-crayon RGB values (0 pure black, 0 pure white).
    """
    w, h = int(size[0]), int(size[1])
    u = float(phase_u)
    inten = max(0.05, min(2.0, float(intensity)))
    a_scale = min(1.0, 0.55 + 0.45 * inten)

    x0, y0 = float(top_xy[0]), float(top_xy[1])
    x1, y1 = float(target_xy[0]), float(target_xy[1])
    dx, dy = x1 - x0, y1 - y0
    length = max(24.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px, py = -uy, ux

    # Warm-crayon celestial river palette (zero pure black/white)
    teal_deep = (68, 134, 142)
    teal_mid = (108, 174, 178)
    cream_foam = (244, 236, 212)
    golden_mist = (242, 212, 126)

    glow_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    gdr = ImageDraw.Draw(glow_ov)
    crisp_ov = Image.new("RGBA", (w, h), _WARM_TRANSPARENT)
    cdr = ImageDraw.Draw(crisp_ov)

    base_half_w = max(14.0, min(w, h) * 0.068) * (0.72 + 0.28 * inten)
    n_seg = 28

    def _ribbon_points(
        lat_frac: float,
        half_w_mul: float,
        wave_amp: float,
        wave_freq: float,
        wave_speed: float,
        phase_off: float,
    ) -> list[Tuple[float, float]]:
        left_pts: list[Tuple[float, float]] = []
        right_pts: list[Tuple[float, float]] = []
        for i in range(n_seg + 1):
            t = i / float(n_seg)
            # Slightly wider celestial mouth at top, pinched mid-fall, flared spray at impact
            profile = 1.12 - 0.20 * math.sin(t * math.pi * 0.85) + 0.36 * (t ** 2.4)
            sway = (
                math.sin(t * wave_freq * math.tau - u * wave_speed * math.tau + phase_off) * wave_amp
                + 0.32
                * math.sin(
                    t * (wave_freq * 1.85) * math.tau
                    - u * (wave_speed * 1.55) * math.tau
                    + phase_off * 1.7
                )
                * wave_amp
            )
            center_lat = lat_frac * base_half_w * profile + sway
            hw = max(1.5, base_half_w * half_w_mul * profile)
            bx = x0 + ux * (t * length) + px * center_lat
            by = y0 + uy * (t * length) + py * center_lat
            left_pts.append((bx - px * hw, by - py * hw))
            right_pts.append((bx + px * hw, by + py * hw))
        return left_pts + list(reversed(right_pts))

    # 1. Soft celestial golden-mist halo + broad warm-teal outer torrent glow
    gdr.polygon(
        _ribbon_points(0.0, 1.48, base_half_w * 0.20, 1.15, 1.6, 0.0),
        fill=(golden_mist[0], golden_mist[1], golden_mist[2], int(88 * a_scale)),
    )
    gdr.polygon(
        _ribbon_points(0.0, 1.16, base_half_w * 0.24, 1.35, 1.9, 0.5),
        fill=(teal_deep[0], teal_deep[1], teal_deep[2], int(155 * a_scale)),
    )

    # 2. Crisp layered undulating warm-teal body ribbons
    cdr.polygon(
        _ribbon_points(0.0, 0.96, base_half_w * 0.22, 1.45, 2.0, 0.2),
        fill=(teal_deep[0], teal_deep[1], teal_deep[2], int(218 * a_scale)),
    )
    cdr.polygon(
        _ribbon_points(-0.22, 0.52, base_half_w * 0.28, 1.85, 2.4, 1.1),
        fill=(teal_mid[0], teal_mid[1], teal_mid[2], int(208 * a_scale)),
    )
    cdr.polygon(
        _ribbon_points(0.24, 0.48, base_half_w * 0.26, 1.70, 2.2, 2.6),
        fill=(teal_mid[0], teal_mid[1], teal_mid[2], int(202 * a_scale)),
    )

    # 3. Flowing cream-foam whitewater ribbons & luminous golden-mist celestial threads
    for lat_f, hw_m, w_amp, w_frq, w_spd, ph, col, alph in (
        (-0.34, 0.16, 0.26, 2.20, 2.8, 0.4, cream_foam, 215),
        (0.02, 0.22, 0.22, 2.05, 2.6, 1.9, cream_foam, 228),
        (0.36, 0.15, 0.28, 2.35, 3.0, 3.5, cream_foam, 210),
        (-0.16, 0.11, 0.30, 1.95, 2.5, 2.4, golden_mist, 192),
        (0.18, 0.10, 0.32, 2.15, 2.7, 4.7, golden_mist, 185),
    ):
        cdr.polygon(
            _ribbon_points(lat_f, hw_m, base_half_w * w_amp, w_frq, w_spd, ph),
            fill=(col[0], col[1], col[2], int(alph * a_scale)),
        )

    # 4. Animated tumbling foam crests riding downward along the torrent
    n_crests = 14
    for c in range(n_crests):
        t_c = (u * 1.9 + c / float(n_crests)) % 1.0
        lat_c = math.sin(c * 2.17 + t_c * 5.0) * (base_half_w * 0.62)
        cx_c = x0 + ux * (t_c * length) + px * lat_c
        cy_c = y0 + uy * (t_c * length) + py * lat_c
        cr_x = max(3.0, base_half_w * (0.14 + 0.10 * (c % 3) / 2.0))
        cr_y = cr_x * 0.58
        col_c = cream_foam if (c % 3 != 0) else golden_mist
        al_c = int((175 + 45 * math.sin(t_c * math.pi)) * a_scale)
        cdr.ellipse(
            [cx_c - cr_x, cy_c - cr_y, cx_c + cr_x, cy_c + cr_y],
            fill=(col_c[0], col_c[1], col_c[2], al_c),
        )

    # 5. Soft billowing splash mist clouds around target_xy
    splash_r = max(28.0, base_half_w * 2.15)
    for m in range(10):
        ang_m = (m / 10.0) * math.tau + u * 1.2
        dist_m = splash_r * (0.28 + 0.48 * ((m * 3) % 5) / 4.0)
        mx = x1 + math.cos(ang_m) * dist_m * 1.18
        my = y1 + math.sin(ang_m) * dist_m * 0.38 - splash_r * 0.14
        mr = splash_r * (0.26 + 0.14 * ((m % 3) / 2.0))
        m_col = golden_mist if (m % 3 == 0) else (cream_foam if (m % 3 == 1) else teal_mid)
        gdr.ellipse(
            [mx - mr, my - mr * 0.65, mx + mr, my + mr * 0.65],
            fill=(m_col[0], m_col[1], m_col[2], int(115 * a_scale)),
        )

    # 6. Concentric expanding splash rings around target_xy
    for k in range(4):
        rp = (u * 1.6 + k * 0.25) % 1.0
        rx = splash_r * (0.38 + rp * 1.55)
        ry = rx * 0.30
        ra = int(max(24, (1.0 - rp) * 225 * a_scale))
        rw = max(2, int(round(5.0 * (1.0 - rp * 0.65))))
        r_col = cream_foam if (k % 2 == 0) else (teal_mid if k == 1 else golden_mist)
        cdr.ellipse(
            [x1 - rx, y1 - ry, x1 + rx, y1 + ry],
            outline=(r_col[0], r_col[1], r_col[2], ra),
            width=rw,
        )

    # 7. Bursting spray arcs & rising mist droplets around target_xy
    n_drops = 20
    for d in range(n_drops):
        dp = (u * 1.75 + d * 0.13) % 1.0
        # Fan upward in an arc around target_xy
        ang_d = -math.pi * (0.10 + 0.80 * (d / float(max(1, n_drops - 1))))
        spd_d = splash_r * (1.25 + 0.95 * ((d * 7) % 5) / 4.0)
        vx_d = math.cos(ang_d) * spd_d
        vy_d = math.sin(ang_d) * spd_d * 0.95
        grav_d = splash_r * 1.35
        dx_d = x1 + vx_d * dp
        dy_d = y1 + vy_d * dp + 0.5 * grav_d * (dp * dp)
        drad = max(2.2, (base_half_w * 0.14) * (1.0 - 0.50 * dp))
        da = int(max(22, (1.0 - dp) * 230 * a_scale))
        d_col = cream_foam if (d % 3 == 0) else (golden_mist if (d % 3 == 1) else teal_mid)
        cdr.ellipse(
            [dx_d - drad, dy_d - drad, dx_d + drad, dy_d + drad],
            fill=(d_col[0], d_col[1], d_col[2], da),
        )
        # Rising delicate golden-mist motes drifting above splash zone
        if d % 2 == 0:
            mp = (u * 1.2 + d * 0.17) % 1.0
            mx_m = x1 + math.cos(d * 1.7 + u * 2.0) * (splash_r * (0.35 + 0.75 * mp))
            my_m = y1 - mp * (splash_r * 1.45)
            mr_m = max(1.8, 4.0 * (1.0 - mp * 0.55))
            ma_m = int(max(18, (1.0 - mp) * 195 * a_scale))
            cdr.ellipse(
                [mx_m - mr_m, my_m - mr_m, mx_m + mr_m, my_m + mr_m],
                fill=(golden_mist[0], golden_mist[1], golden_mist[2], ma_m),
            )

    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(radius=2.5))
    glow_ov.alpha_composite(crisp_ov)

    # Guarantee 0 pure black (0,0,0) and 0 pure white (255,255,255) pixels across the entire RGBA buffer
    arr = np.array(glow_ov, dtype=np.uint8, copy=True)
    zero_a = arr[:, :, 3] == 0
    arr[zero_a, 0] = _WARM_TRANSPARENT[0]
    arr[zero_a, 1] = _WARM_TRANSPARENT[1]
    arr[zero_a, 2] = _WARM_TRANSPARENT[2]
    arr[:, :, :3] = np.clip(arr[:, :, :3], 10, 244)
    return Image.fromarray(arr, mode="RGBA")
