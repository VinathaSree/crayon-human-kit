#!/usr/bin/env python3
"""
anime_cel_shading.py — Kit v126.0.0 Pure-SVG 2-Kage Anime Cel Shading & Warm SSS Terminator
============================================================================================
CPU-fast, ZERO SVG <filter>, pure vector geometry cel shading for theatrical Indian
mythology anime characters:
  - `KeyLightSpec`: directional key-light azimuth/elevation + cel opacity & rim parameters
  - `compute_cel_ramps(base_hex)`: HSV hue-shifted non-muddy anime cel ramps
      (base, kage1, kage2, sss_terminator, highlight)
  - `build_2kage_head_shading(...)`: 3-layer clipped head cel shading
      (1) Warm SSS terminator band peeking on lit side of shadow boundary
      (2) Crisp 1-kage form shadow (temple, cheekbone hollow, jawline)
      (3) Crisp 2-kage deep occlusion pockets (hairline/crown, brow ridge, chin/jaw)
  - `build_2kage_neck_cast_shadow(...)`: crisp crescent jaw-cast shadow onto upper neck
  - `build_2kage_body_shading(...)`: directional 1-kage torso/clavicle shadow +
      2-kage under-pec/armpit occlusion + warm SSS terminator
"""
from __future__ import annotations

import colorsys
import math
from dataclasses import dataclass
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class KeyLightSpec:
    """Directional key-light and 2-kage anime cel shading specification."""

    azimuth_deg: float = -45.0
    elevation_deg: float = 35.0
    kage1_opacity: float = 0.88
    kage2_opacity: float = 0.92
    sss_width_design_px: float = 4.2
    rim_rgb: Tuple[int, int, int] = (255, 214, 128)
    rim_strength: float = 0.52

    @property
    def light_dir_x(self) -> float:
        """Horizontal light direction component (-1 = left, +1 = right)."""
        return math.sin(math.radians(self.azimuth_deg))

    @property
    def shadow_sign(self) -> int:
        """Side where cast/form shadows fall (+1 = viewer-right, -1 = viewer-left)."""
        return 1 if self.azimuth_deg <= 0.0 else -1


def _parse_hex_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Parse '#rrggbb' or '#rgb' into (r, g, b) integers in [0, 255]."""
    raw = str(hex_color or "#e0a878").strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) != 6:
        return (224, 168, 120)
    try:
        return (int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))
    except ValueError:
        return (224, 168, 120)


def _rgb_to_hex(r: float, g: float, b: float, *, lo: int = 10, hi: int = 244) -> str:
    """Clamp RGB channels into codec-safe [lo, hi] and format as '#rrggbb'."""
    ri = max(lo, min(hi, int(round(r))))
    gi = max(lo, min(hi, int(round(g))))
    bi = max(lo, min(hi, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _hsv_to_hex(h: float, s: float, v: float, *, lo: int = 10, hi: int = 244) -> str:
    """Convert normalized HSV (h wrapped to [0, 1), s/v clamped to [0, 1]) to hex."""
    h_w = h % 1.0
    s_c = max(0.0, min(1.0, s))
    v_c = max(0.0, min(1.0, v))
    rf, gf, bf = colorsys.hsv_to_rgb(h_w, s_c, v_c)
    return _rgb_to_hex(rf * 255.0, gf * 255.0, bf * 255.0, lo=lo, hi=hi)


def _blend_hex(hex_a: str, hex_b: str, t: float) -> str:
    """Linearly blend two hex colors (t=0 -> hex_a, t=1 -> hex_b)."""
    ra, ga, ba = _parse_hex_rgb(hex_a)
    rb, gb, bb = _parse_hex_rgb(hex_b)
    u = max(0.0, min(1.0, float(t)))
    return _rgb_to_hex(
        ra + (rb - ra) * u,
        ga + (gb - ga) * u,
        ba + (bb - ba) * u,
    )


def compute_cel_ramps(base_hex: str) -> Dict[str, str]:
    """
    Derive non-muddy anime 2-kage cel shading ramps from `base_hex` using HSV hue shifts:
      - `base`: normalized input hex
      - `kage1`: Value x 0.76, Sat x 1.18, Hue shifted cooler (rose-plum on warm skin,
                 deep sapphire-indigo on blue divine skin)
      - `kage2`: Value x 0.56, Sat x 1.26, Hue shifted cooler (-18 deg)
      - `sss_terminator`: Value x 0.90, Sat x 1.45, warm terracotta-coral on warm skin
                 (or warm orchid-magenta `#b868b0` blended on blue divine skin)
      - `highlight`: Value x 1.08 (clamped <= 244), Sat x 0.82
    """
    r, g, b = _parse_hex_rgb(base_hex)
    base_norm = f"#{r:02x}{g:02x}{b:02x}"
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0

    # Detect cool/blue divine skin (e.g. Rama/Shiva/Vishnu/Krishna blue: hue ~185-260 deg)
    is_blue_divine = (180.0 <= h_deg <= 265.0) and (b > r + 14)

    if is_blue_divine:
        # Shift blue hue toward deeper sapphire-indigo (+10 deg / +18 deg toward 240-250 deg)
        k1_h = (h_deg + 10.0) / 360.0
        k2_h = (h_deg + 18.0) / 360.0
        kage1 = _hsv_to_hex(k1_h, min(1.0, s * 1.18), v * 0.76)
        kage2 = _hsv_to_hex(k2_h, min(1.0, s * 1.26), v * 0.56)
        # Blend warm orchid-magenta (#b868b0) into boosted-sat base for divine SSS glow
        sss_raw = _hsv_to_hex((h_deg + 24.0) / 360.0, min(1.0, s * 1.45), v * 0.90)
        sss_terminator = _blend_hex(sss_raw, "#b868b0", 0.68)
    else:
        # Warm skin / general pigment: shift -10 deg / -18 deg toward rose-plum
        k1_h = (h_deg - 10.0) / 360.0
        k2_h = (h_deg - 18.0) / 360.0
        kage1 = _hsv_to_hex(k1_h, min(1.0, s * 1.18), v * 0.76)
        kage2 = _hsv_to_hex(k2_h, min(1.0, s * 1.26), v * 0.56)
        # Warm terracotta-coral terminator: hue shifted 14 deg toward warm coral-red
        # (for orange/tan skin ~25-35 deg, moving toward ~12-16 deg yields glowing terracotta-coral)
        if 15.0 <= h_deg <= 65.0:
            sss_h = (h_deg - 14.0) / 360.0
        else:
            sss_h = (h_deg + 14.0) / 360.0
        sss_terminator = _hsv_to_hex(sss_h, min(1.0, s * 1.45), v * 0.90)

    highlight = _hsv_to_hex(h, s * 0.82, min(244.0 / 255.0, v * 1.08), lo=10, hi=244)

    return {
        "base": base_norm,
        "kage1": kage1,
        "kage2": kage2,
        "sss_terminator": sss_terminator,
        "highlight": highlight,
    }


def _norm_view(view: str) -> str:
    v = str(view or "front").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "tq", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile", "side_profile", "lateral"):
        return "side"
    return "front"


def build_2kage_head_shading(
    head_clip_id: str,
    view: str,
    base_hex: str,
    light_spec: Optional[KeyLightSpec] = None,
    *,
    head_bounds: Tuple[float, float, float, float] = (422.0, 598.0, 658.0, 892.0),
) -> str:
    """
    Emit a single clipped `<g>` containing 3 crisp vector layers (ZERO `<filter>`):
      1. Warm SSS terminator band (stroke-only along the 1-kage terminator curve so a
         razor-sharp ~4.2u warm glowing band peeks out strictly on the lit side)
      2. 1-kage form shadow covering shadow-side temple, cheekbone hollow, and jawline
      3. 2-kage deep occlusion pockets (under hairline/crown rim, under brow ridge,
         and under chin/jawline)
    """
    spec = light_spec if light_spec is not None else KeyLightSpec()
    ramps = compute_cel_ramps(base_hex)
    v_norm = _norm_view(view)

    x0, y0, x1, y1 = (float(head_bounds[0]), float(head_bounds[1]), float(head_bounds[2]), float(head_bounds[3]))
    cx = (x0 + x1) * 0.5
    hw = max(40.0, (x1 - x0) * 0.5)
    h = max(80.0, y1 - y0)

    # shadow_sign: +1 means light from left (azimuth < 0) -> shadow on viewer-right
    #              -1 means light from right (azimuth > 0) -> shadow on viewer-left
    s = spec.shadow_sign
    # Light angle magnitude modulates how far the terminator sweeps across the face
    az_mag = min(1.0, max(0.25, abs(math.sin(math.radians(spec.azimuth_deg)))))
    elev_f = max(0.0, min(1.0, spec.elevation_deg / 75.0))

    # Terminator curve X control points (anchored relative to head center & half-width)
    # In front view: sweeps from upper temple -> slight inward hollow under cheekbone -> jaw/chin
    if v_norm == "side":
        tx_top = cx + s * hw * (0.04 + 0.14 * (1.0 - az_mag))
        tx_brow = cx + s * hw * (0.10 + 0.12 * (1.0 - az_mag))
        tx_cheek = cx + s * hw * (-0.06 + 0.12 * (1.0 - az_mag))
        tx_jaw = cx + s * hw * (-0.16 + 0.10 * (1.0 - az_mag))
        tx_chin = cx + s * hw * (-0.22)
    elif v_norm == "three_quarter":
        tx_top = cx + s * hw * (0.14 + 0.16 * (1.0 - az_mag))
        tx_brow = cx + s * hw * (0.20 + 0.14 * (1.0 - az_mag))
        tx_cheek = cx + s * hw * (0.06 + 0.14 * (1.0 - az_mag))
        tx_jaw = cx + s * hw * (-0.04 + 0.12 * (1.0 - az_mag))
        tx_chin = cx + s * hw * (-0.12)
    else:
        tx_top = cx + s * hw * (0.22 + 0.16 * (1.0 - az_mag))
        tx_brow = cx + s * hw * (0.28 + 0.14 * (1.0 - az_mag))
        tx_cheek = cx + s * hw * (0.12 + 0.12 * (1.0 - az_mag))
        tx_jaw = cx + s * hw * (0.04 + 0.10 * (1.0 - az_mag))
        tx_chin = cx + s * hw * (-0.06)

    ty_top = y0 - 12.0
    ty_temple = y0 + h * 0.28
    ty_brow = y0 + h * 0.42
    ty_cheek = y0 + h * 0.62
    ty_jaw = y0 + h * 0.84
    ty_chin = y1 + 14.0

    # Open terminator path for the SSS glow stroke (drawn BEFORE 1-kage so 1-kage masks shadow half)
    term_curve_d = (
        f"M{tx_top:.1f} {ty_top:.1f} "
        f"C{tx_top + s * hw * 0.08:.1f} {ty_temple:.1f} "
        f"{tx_brow + s * hw * 0.06:.1f} {ty_brow:.1f} "
        f"{tx_brow:.1f} {ty_brow + h * 0.06:.1f} "
        f"C{tx_cheek - s * hw * 0.05:.1f} {ty_cheek:.1f} "
        f"{tx_jaw + s * hw * 0.04:.1f} {ty_jaw:.1f} "
        f"{tx_chin:.1f} {ty_chin:.1f}"
    )

    # Outer edge on the shadow side (pushed well beyond head clip bounds)
    outer_x = (x1 + 36.0) if s > 0 else (x0 - 36.0)
    kage1_d = (
        f"{term_curve_d} "
        f"L{outer_x:.1f} {ty_chin:.1f} "
        f"L{outer_x:.1f} {ty_top:.1f} Z"
    )

    # 2-kage deep occlusion pockets:
    # (a) Hairline / upper crown rim occlusion
    hair_drop = h * (0.14 + 0.06 * elev_f)
    k2_crown_d = (
        f"M{x0 - 16.0:.1f} {y0 - 10.0:.1f} "
        f"L{x1 + 16.0:.1f} {y0 - 10.0:.1f} "
        f"L{x1 + 16.0:.1f} {y0 + hair_drop + (10.0 if s > 0 else -4.0):.1f} "
        f"Q{cx + s * hw * 0.15:.1f} {y0 + hair_drop * 0.72:.1f} "
        f"{x0 - 16.0:.1f} {y0 + hair_drop + (-4.0 if s > 0 else 10.0):.1f} Z"
    )

    # (b) Shadow-side brow ridge / orbital socket occlusion wedge
    brow_y = y0 + h * 0.43
    bx_in = cx + s * hw * 0.14
    bx_out = cx + s * hw * 0.88
    k2_brow_d = (
        f"M{bx_in:.1f} {brow_y:.1f} "
        f"Q{cx + s * hw * 0.52:.1f} {brow_y - h * 0.03:.1f} {bx_out:.1f} {brow_y + h * 0.015:.1f} "
        f"Q{cx + s * hw * 0.58:.1f} {brow_y + h * 0.055:.1f} {bx_in + s * hw * 0.04:.1f} {brow_y + h * 0.032:.1f} Z"
    )

    # (c) Deep under-chin / shadow-side jaw rim occlusion
    k2_chin_d = (
        f"M{cx - s * hw * 0.18:.1f} {y1 - h * 0.025:.1f} "
        f"Q{cx + s * hw * 0.34:.1f} {y1 - h * 0.055:.1f} {cx + s * hw * 0.86:.1f} {y0 + h * 0.76:.1f} "
        f"L{outer_x:.1f} {y0 + h * 0.78:.1f} "
        f"L{outer_x:.1f} {y1 + 18.0:.1f} "
        f"L{cx - s * hw * 0.22:.1f} {y1 + 18.0:.1f} Z"
    )

    sss_w = max(1.0, float(spec.sss_width_design_px)) * 2.0
    k1_op = max(0.0, min(1.0, float(spec.kage1_opacity)))
    k2_op = max(0.0, min(1.0, float(spec.kage2_opacity)))

    return (
        f'<g clip-path="url(#{head_clip_id})" data-cel-shading="2kage">'
        f'<path d="{term_curve_d}" fill="none" stroke="{ramps["sss_terminator"]}" '
        f'stroke-width="{sss_w:.1f}" opacity="0.65" stroke-linecap="round" data-cel-layer="sss"/>'
        f'<path d="{kage1_d}" fill="{ramps["kage1"]}" opacity="{k1_op:.2f}" stroke="none" data-cel-layer="kage1"/>'
        f'<path d="{k2_crown_d} {k2_brow_d} {k2_chin_d}" fill="{ramps["kage2"]}" '
        f'opacity="{k2_op:.2f}" stroke="none" data-cel-layer="kage2"/>'
        f"</g>"
    )


def build_2kage_neck_cast_shadow(
    neck_clip_id: str,
    base_hex: str,
    light_spec: Optional[KeyLightSpec] = None,
    *,
    chin_y: float = 892.0,
) -> str:
    """
    Emit a crisp hard crescent jaw-cast shadow onto the upper neck (2-kage + warm SSS edge)
    inside `<g clip-path="url(#{neck_clip_id})" data-cel-shading="2kage_neck">`.
    """
    spec = light_spec if light_spec is not None else KeyLightSpec()
    ramps = compute_cel_ramps(base_hex)
    s = spec.shadow_sign
    elev_f = max(0.15, min(1.0, spec.elevation_deg / 60.0))

    cx = 540.0 + s * 10.0
    y_top = float(chin_y) - 34.0
    drop = 38.0 + 24.0 * elev_f
    y_bot = float(chin_y) + drop

    # Crescent lower boundary of the chin cast shadow
    crescent_arc = (
        f"M{cx - 88.0:.1f} {y_top + 28.0:.1f} "
        f"Q{cx + s * 12.0:.1f} {y_bot:.1f} "
        f"{cx + 92.0:.1f} {y_top + 24.0 + s * 8.0:.1f}"
    )
    cast_fill_d = (
        f"{crescent_arc} "
        f"L{cx + 96.0:.1f} {y_top - 12.0:.1f} "
        f"L{cx - 96.0:.1f} {y_top - 12.0:.1f} Z"
    )

    sss_w = max(1.0, float(spec.sss_width_design_px)) * 1.6
    k2_op = max(0.0, min(1.0, float(spec.kage2_opacity)))

    return (
        f'<g clip-path="url(#{neck_clip_id})" data-cel-shading="2kage_neck">'
        f'<path d="{crescent_arc}" fill="none" stroke="{ramps["sss_terminator"]}" '
        f'stroke-width="{sss_w:.1f}" opacity="0.60" stroke-linecap="round" data-cel-layer="sss"/>'
        f'<path d="{cast_fill_d}" fill="{ramps["kage2"]}" opacity="{k2_op:.2f}" '
        f'stroke="none" data-cel-layer="kage2"/>'
        f"</g>"
    )


def build_2kage_body_shading(
    body_clip_id: str,
    view: str,
    base_hex: str,
    light_spec: Optional[KeyLightSpec] = None,
    *,
    sw: float = 178.0,
    shoulder_y: float = 868.0,
    waist_y: float = 1136.0,
) -> str:
    """
    Emit crisp directional 1-kage torso/clavicle shadow + 2-kage under-pec/armpit occlusion
    + warm SSS terminator inside `<g clip-path="url(#{body_clip_id})" data-cel-shading="2kage_body">`.
    """
    spec = light_spec if light_spec is not None else KeyLightSpec()
    ramps = compute_cel_ramps(base_hex)
    v_norm = _norm_view(view)
    s = spec.shadow_sign

    cx = 540.0
    half_sw = max(60.0, float(sw))
    y0 = float(shoulder_y)
    y1 = float(waist_y)
    torso_h = max(120.0, y1 - y0)

    # Horizontal shift of torso terminator depending on view
    if v_norm == "side":
        off_top, off_mid, off_bot = 0.02, -0.06, -0.10
    elif v_norm == "three_quarter":
        off_top, off_mid, off_bot = 0.14, 0.06, 0.00
    else:
        off_top, off_mid, off_bot = 0.22, 0.14, 0.08

    tx0 = cx + s * half_sw * off_top
    tx1 = cx + s * half_sw * off_mid
    tx2 = cx + s * half_sw * off_bot
    outer_x = cx + s * (half_sw + 68.0)

    # 1-kage torso terminator curve
    term_d = (
        f"M{tx0:.1f} {y0 - 20.0:.1f} "
        f"C{tx0 + s * half_sw * 0.08:.1f} {y0 + torso_h * 0.28:.1f} "
        f"{tx1 - s * half_sw * 0.04:.1f} {y0 + torso_h * 0.58:.1f} "
        f"{tx2:.1f} {y1 + 24.0:.1f}"
    )
    kage1_d = (
        f"{term_d} "
        f"L{outer_x:.1f} {y1 + 24.0:.1f} "
        f"L{outer_x:.1f} {y0 - 20.0:.1f} Z"
    )

    # 2-kage deep occlusion: under-pec crescent + shadow-side armpit/lat wedge + clavicle hollow
    pec_y = y0 + torso_h * 0.42
    k2_pec_d = (
        f"M{cx + s * half_sw * 0.06:.1f} {pec_y:.1f} "
        f"Q{cx + s * half_sw * 0.44:.1f} {pec_y + torso_h * 0.08:.1f} "
        f"{cx + s * half_sw * 0.78:.1f} {pec_y - torso_h * 0.03:.1f} "
        f"Q{cx + s * half_sw * 0.46:.1f} {pec_y + torso_h * 0.13:.1f} "
        f"{cx + s * half_sw * 0.08:.1f} {pec_y + torso_h * 0.03:.1f} Z"
    )
    k2_armpit_d = (
        f"M{cx + s * half_sw * 0.72:.1f} {y0 + torso_h * 0.16:.1f} "
        f"L{outer_x:.1f} {y0 + torso_h * 0.18:.1f} "
        f"L{outer_x:.1f} {y0 + torso_h * 0.64:.1f} "
        f"Q{cx + s * half_sw * 0.66:.1f} {y0 + torso_h * 0.44:.1f} "
        f"{cx + s * half_sw * 0.72:.1f} {y0 + torso_h * 0.16:.1f} Z"
    )
    k2_clav_d = (
        f"M{cx + s * half_sw * 0.05:.1f} {y0 + torso_h * 0.10:.1f} "
        f"Q{cx + s * half_sw * 0.36:.1f} {y0 + torso_h * 0.15:.1f} "
        f"{cx + s * half_sw * 0.64:.1f} {y0 + torso_h * 0.08:.1f} "
        f"Q{cx + s * half_sw * 0.36:.1f} {y0 + torso_h * 0.19:.1f} "
        f"{cx + s * half_sw * 0.06:.1f} {y0 + torso_h * 0.13:.1f} Z"
    )

    sss_w = max(1.0, float(spec.sss_width_design_px)) * 2.0
    k1_op = max(0.0, min(1.0, float(spec.kage1_opacity)))
    k2_op = max(0.0, min(1.0, float(spec.kage2_opacity)))

    return (
        f'<g clip-path="url(#{body_clip_id})" data-cel-shading="2kage_body">'
        f'<path d="{term_d}" fill="none" stroke="{ramps["sss_terminator"]}" '
        f'stroke-width="{sss_w:.1f}" opacity="0.62" stroke-linecap="round" data-cel-layer="sss"/>'
        f'<path d="{kage1_d}" fill="{ramps["kage1"]}" opacity="{k1_op:.2f}" stroke="none" data-cel-layer="kage1"/>'
        f'<path d="{k2_pec_d} {k2_armpit_d} {k2_clav_d}" fill="{ramps["kage2"]}" '
        f'opacity="{k2_op:.2f}" stroke="none" data-cel-layer="kage2"/>'
        f"</g>"
    )


__all__ = [
    "KeyLightSpec",
    "compute_cel_ramps",
    "build_2kage_head_shading",
    "build_2kage_neck_cast_shadow",
    "build_2kage_body_shading",
]
