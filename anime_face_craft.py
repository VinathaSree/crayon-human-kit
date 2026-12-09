#!/usr/bin/env python3
"""
anime_face_craft.py — Kit v126.0.0 Theatrical Anime Facial Craft (Pure SVG)
===========================================================================
Pure SVG vector geometry (ZERO `<filter>`, ZERO closed `<ellipse>` eye outlines
or `<ellipse>` front ears) for sculpted theatrical Indian mythology anime heads:
  - `IRIS_PALETTES`: 6 curated jewel-toned 3-stop iris palettes
  - `build_anime_head_path(...)`: sculpted cubic-Bezier skull with temple indent,
      zygomatic cheekbone peak, mandibular gonial angle, and tapered noble chin
  - `build_anime_ear_front(...)`: 5-subpath anatomical ear (outer helix, scapha,
      antihelix Y-ridge, 2-kage concha shadow, tragus notch; ZERO `<ellipse>`)
  - `build_anime_eye_svg(...)`: 7-layer theatrical anime eye with tapered upper lash
      ribbon (`data-iro-preserve="eye"`), asymmetric almond aperture, curved sclera
      cast shadow, 3-stop gradient iris + radial spokes, adaptive pupil + dual
      light-locked catchlights, and broken ultra-fine lower lid rim
  - `build_anime_nose_svg(...)`: directional 1-side cast-shadow wedge, under-tip
      2-kage crescent, delicate nostril slits, and lit-side bridge highlight
  - `build_anime_hair_clumps_and_spec(...)`: 5-9 tapered *taba* bang/lock silhouettes,
      forehead cast shadow, and jagged *tenshi-no-wa* cel highlight band
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple, Union

from anime_cel_shading import compute_cel_ramps


OUT_INK = "#1f1840"
LASH_INK = "#1a1226"
SCLERA_OFFWHITE = "#f2efe8"       # codec-safe <= 244
CATCHLIGHT_WARM = "#f4f0e4"       # codec-safe <= 244
TENSHI_SPEC = "#efe5cc"           # codec-safe <= 244

IRIS_PALETTES: Dict[str, Dict[str, str]] = {
    "amber_gold": {
        "limbus": "#3a2210",
        "top": "#6b3e14",
        "mid": "#b87420",
        "bot": "#e4b24a",
        "pupil": "#160d0c",
    },
    "lotus_dark": {
        "limbus": "#1c1220",
        "top": "#2d1d2e",
        "mid": "#523548",
        "bot": "#8c6170",
        "pupil": "#120c14",
    },
    "divine_indigo": {
        "limbus": "#161938",
        "top": "#232a5c",
        "mid": "#3f5098",
        "bot": "#7a98dc",
        "pupil": "#0e1022",
    },
    "crimson_raudra": {
        "limbus": "#340e14",
        "top": "#66181e",
        "mid": "#b02a2a",
        "bot": "#e26846",
        "pupil": "#180a0c",
    },
    "emerald": {
        "limbus": "#122b22",
        "top": "#1c4d3b",
        "mid": "#328464",
        "bot": "#72c298",
        "pupil": "#0c1814",
    },
    "warm_brown": {
        "limbus": "#281610",
        "top": "#452619",
        "mid": "#764429",
        "bot": "#b4784c",
        "pupil": "#140c0a",
    },
}

# Face-shape ratios: (head_half_w, jaw_ratio, chin_y, chin_half_ratio, temple_indent)
_ANIME_FACE_SHAPES: Dict[str, Tuple[float, float, float, float, float]] = {
    "oval":       (118.0, 0.78, 892.0, 0.21, 5.5),
    "regal":      (116.0, 0.76, 896.0, 0.19, 6.0),
    "chiseled":   (122.0, 0.82, 896.0, 0.23, 6.5),
    "angular":    (110.0, 0.74, 902.0, 0.18, 6.5),
    "long":       (110.0, 0.75, 906.0, 0.20, 5.5),
    "narrow":     (102.0, 0.74, 904.0, 0.19, 5.0),
    "diamond":    (120.0, 0.72, 898.0, 0.18, 6.0),
    "heart":      (120.0, 0.70, 896.0, 0.17, 5.0),
    "square":     (122.0, 0.85, 888.0, 0.26, 5.0),
    "round":      (124.0, 0.84, 884.0, 0.27, 3.5),
    "moon":       (128.0, 0.85, 882.0, 0.28, 3.0),
    "child":      (124.0, 0.82, 874.0, 0.26, 3.0),
    "chubby":     (128.0, 0.86, 882.0, 0.28, 3.0),
    "pear":       (112.0, 0.84, 888.0, 0.25, 4.5),
    "wise_elder": (114.0, 0.80, 898.0, 0.22, 6.0),
}


def _norm_view(view: str) -> str:
    v = str(view or "front").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "tq", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile", "side_profile", "lateral"):
        return "side"
    return "front"


def _get_sk_base(sk: Optional[Dict[str, str]]) -> str:
    if isinstance(sk, dict):
        return str(sk.get("base") or sk.get("mid") or "#e0a878")
    if isinstance(sk, str) and sk.startswith("#"):
        return sk
    return "#e0a878"


def _get_sk_shade(sk: Optional[Dict[str, str]], base_hex: str) -> str:
    if isinstance(sk, dict) and sk.get("shade"):
        return str(sk["shade"])
    return compute_cel_ramps(base_hex)["kage1"]


def build_anime_head_path(
    face: str = "oval",
    view: str = "front",
    *,
    jaw_drop: float = 0.0,
    cheek_fullness: float = 0.0,
    facing: int = 1,
) -> Tuple[str, Dict[str, Tuple[float, float]]]:
    """
    Build a sculpted cubic-Bezier theatrical anime skull path with:
      - subtle temple indent (`y = 712`)
      - high zygomatic cheekbone peak (`y = 766`)
      - crisp mandibular gonial angle (`y = 828`)
      - tapered noble chin point (`y = 892 + jaw_drop`, `chin_width / head_width <= 0.32`)

    Returns `(path_d, anchors_dict)` where all anchor values are `(x, y)` tuples.
    """
    v_norm = _norm_view(view)
    f_key = str(face or "oval").strip().lower()
    hw, jaw_r, chin_y_base, chin_r, temple_in = _ANIME_FACE_SHAPES.get(
        f_key, _ANIME_FACE_SHAPES["oval"]
    )
    cf = max(-0.25, min(0.40, float(cheek_fullness)))
    jd = max(-10.0, min(32.0, float(jaw_drop)))
    sgn = 1 if int(facing) >= 0 else -1

    cx = 540.0
    y_crown = 598.0
    y_temple = 712.0
    y_zygoma = 766.0
    y_gonion = 828.0
    y_chin = chin_y_base + jd

    # Enforce noble chin taper: chin_width / head_width <= 0.32
    eff_hw = hw * (1.0 + 0.08 * cf)
    eff_chin_half = min(eff_hw * 0.30, eff_hw * (chin_r + 0.05 * cf))
    zyg_w = eff_hw * (1.015 + 0.04 * cf)
    tmp_w = eff_hw - temple_in
    gon_w = eff_hw * min(0.88, jaw_r + 0.06 * cf)

    if v_norm == "side":
        # Sculpted anime profile: cranial dome -> brow ridge -> nose/cheek plane -> chin -> jaw -> occiput
        f = float(sgn)
        occ_x = cx - f * (eff_hw * 0.94)
        brow_x = cx + f * (eff_hw * 0.84)
        cheek_x = cx + f * (eff_hw * 0.80)
        chin_x = cx + f * (eff_hw * 0.72)
        gon_x = cx - f * (eff_hw * 0.14)
        neck_x = cx - f * (eff_hw * 0.56)

        path_d = (
            f"M{cx - f * 12.0:.1f} {y_crown:.1f} "
            f"C{cx + f * eff_hw * 0.52:.1f} {y_crown:.1f} {brow_x:.1f} {648.0:.1f} {brow_x:.1f} {y_temple:.1f} "
            f"C{brow_x + f * 3.0:.1f} {736.0:.1f} {cheek_x:.1f} {752.0:.1f} {cheek_x:.1f} {y_zygoma:.1f} "
            f"C{cheek_x - f * 4.0:.1f} {802.0:.1f} {chin_x + f * 6.0:.1f} {858.0:.1f} {chin_x:.1f} {y_chin - 6.0:.1f} "
            f"C{chin_x - f * 8.0:.1f} {y_chin + 4.0:.1f} {gon_x + f * 34.0:.1f} {y_chin - 10.0:.1f} {gon_x:.1f} {y_gonion + 12.0:.1f} "
            f"C{neck_x:.1f} {836.0:.1f} {occ_x:.1f} {788.0:.1f} {occ_x:.1f} {720.0:.1f} "
            f"C{occ_x:.1f} {646.0:.1f} {cx - f * eff_hw * 0.68:.1f} {y_crown:.1f} {cx - f * 12.0:.1f} {y_crown:.1f} Z"
        )
        anchors = {
            "crown": (cx - f * 12.0, y_crown),
            "temple_l": (occ_x, y_temple),
            "temple_r": (brow_x, y_temple),
            "zygoma_l": (occ_x, y_zygoma),
            "zygoma_r": (cheek_x, y_zygoma),
            "gonion_l": (gon_x, y_gonion + 12.0),
            "gonion_r": (gon_x, y_gonion + 12.0),
            "chin": (chin_x, y_chin),
            "chin_l": (chin_x - f * eff_chin_half * 0.5, y_chin - 2.0),
            "chin_r": (chin_x + f * eff_chin_half * 0.5, y_chin - 2.0),
            "ear_l": (cx - f * 18.0, 754.0),
            "ear_r": (cx - f * 18.0, 754.0),
            "eye_l": (cx + f * 52.0, 752.0),
            "eye_r": (cx + f * 52.0, 752.0),
            "nose": (cx + f * (eff_hw * 0.90), 792.0),
            "mouth": (cx + f * (eff_hw * 0.74), 838.0),
        }
        return path_d, anchors

    if v_norm == "three_quarter":
        # Asymmetric 3/4 turn: far side shows crisp orbital/cheekbone/jaw silhouette,
        # near side shows fuller cranium & mandibular gonial angle
        f = float(sgn)
        far_tmp = cx + f * (tmp_w * 0.80)
        far_zyg = cx + f * (zyg_w * 0.86)
        far_gon = cx + f * (gon_w * 0.68)
        near_tmp = cx - f * (tmp_w * 1.02)
        near_zyg = cx - f * (zyg_w * 0.99)
        near_gon = cx - f * (gon_w * 0.96)
        chin_x = cx + f * (eff_hw * 0.16)
        chin_far = chin_x + f * (eff_chin_half * 0.85)
        chin_near = chin_x - f * (eff_chin_half * 1.05)

        path_d = (
            f"M{cx:.1f} {y_crown:.1f} "
            # Far side (facing direction): crown -> temple indent -> cheekbone peak -> gonion -> chin
            f"C{cx + f * eff_hw * 0.56:.1f} {y_crown:.1f} {far_tmp + f * 8.0:.1f} {652.0:.1f} {far_tmp:.1f} {y_temple:.1f} "
            f"C{far_tmp - f * 3.0:.1f} {732.0:.1f} {far_zyg + f * 2.0:.1f} {748.0:.1f} {far_zyg:.1f} {y_zygoma:.1f} "
            f"C{far_zyg - f * 2.0:.1f} {794.0:.1f} {far_gon + f * 4.0:.1f} {814.0:.1f} {far_gon:.1f} {y_gonion:.1f} "
            f"C{far_gon - f * 12.0:.1f} {858.0:.1f} {chin_far + f * 14.0:.1f} {y_chin - 10.0:.1f} {chin_far:.1f} {y_chin - 3.0:.1f} "
            f"Q{chin_x:.1f} {y_chin + 4.0:.1f} {chin_near:.1f} {y_chin - 4.0:.1f} "
            # Near side: chin -> mandibular angle -> cheek -> temple -> crown
            f"C{chin_near - f * 24.0:.1f} {y_chin - 12.0:.1f} {near_gon + f * 8.0:.1f} {862.0:.1f} {near_gon:.1f} {y_gonion:.1f} "
            f"C{near_gon - f * 6.0:.1f} {802.0:.1f} {near_zyg:.1f} {784.0:.1f} {near_zyg:.1f} {y_zygoma:.1f} "
            f"C{near_zyg:.1f} {746.0:.1f} {near_tmp - f * 2.0:.1f} {732.0:.1f} {near_tmp:.1f} {y_temple:.1f} "
            f"C{near_tmp - f * 4.0:.1f} {650.0:.1f} {cx - f * eff_hw * 0.68:.1f} {y_crown:.1f} {cx:.1f} {y_crown:.1f} Z"
        )
        tl = (near_tmp, y_temple) if sgn > 0 else (far_tmp, y_temple)
        tr = (far_tmp, y_temple) if sgn > 0 else (near_tmp, y_temple)
        zl = (near_zyg, y_zygoma) if sgn > 0 else (far_zyg, y_zygoma)
        zr = (far_zyg, y_zygoma) if sgn > 0 else (near_zyg, y_zygoma)
        gl = (near_gon, y_gonion) if sgn > 0 else (far_gon, y_gonion)
        gr = (far_gon, y_gonion) if sgn > 0 else (near_gon, y_gonion)
        anchors = {
            "crown": (cx, y_crown),
            "temple_l": tl,
            "temple_r": tr,
            "zygoma_l": zl,
            "zygoma_r": zr,
            "gonion_l": gl,
            "gonion_r": gr,
            "chin": (chin_x, y_chin),
            "chin_l": (min(chin_near, chin_far), y_chin - 3.5),
            "chin_r": (max(chin_near, chin_far), y_chin - 3.5),
            "ear_l": (near_zyg - f * 4.0, 754.0) if sgn > 0 else (far_zyg + f * 4.0, 754.0),
            "ear_r": (far_zyg + f * 4.0, 754.0) if sgn > 0 else (near_zyg - f * 4.0, 754.0),
            "eye_l": (cx + f * 22.0 - 44.0, 752.0),
            "eye_r": (cx + f * 22.0 + 42.0, 752.0),
            "nose": (cx + f * 26.0, 792.0),
            "mouth": (cx + f * 20.0, 838.0),
        }
        return path_d, anchors

    # Front view: sculpted symmetrical cubic-Bezier anime skull
    path_d = (
        f"M{cx:.1f} {y_crown:.1f} "
        # Right side: crown -> temple indent -> zygoma peak -> gonial angle -> chin
        f"C{cx + eff_hw * 0.62:.1f} {y_crown:.1f} {cx + tmp_w + 8.0:.1f} {648.0:.1f} {cx + tmp_w:.1f} {y_temple:.1f} "
        f"C{cx + tmp_w - 2.5:.1f} {732.0:.1f} {cx + zyg_w + 2.0:.1f} {748.0:.1f} {cx + zyg_w:.1f} {y_zygoma:.1f} "
        f"C{cx + zyg_w - 2.0:.1f} {794.0:.1f} {cx + gon_w + 5.0:.1f} {814.0:.1f} {cx + gon_w:.1f} {y_gonion:.1f} "
        f"C{cx + gon_w - 10.0:.1f} {858.0:.1f} {cx + eff_chin_half + 18.0:.1f} {y_chin - 10.0:.1f} {cx + eff_chin_half:.1f} {y_chin - 3.5:.1f} "
        f"Q{cx:.1f} {y_chin + 3.5:.1f} {cx - eff_chin_half:.1f} {y_chin - 3.5:.1f} "
        # Left side: chin -> gonial angle -> zygoma peak -> temple indent -> crown
        f"C{cx - eff_chin_half - 18.0:.1f} {y_chin - 10.0:.1f} {cx - gon_w + 10.0:.1f} {858.0:.1f} {cx - gon_w:.1f} {y_gonion:.1f} "
        f"C{cx - gon_w - 5.0:.1f} {814.0:.1f} {cx - zyg_w + 2.0:.1f} {794.0:.1f} {cx - zyg_w:.1f} {y_zygoma:.1f} "
        f"C{cx - zyg_w - 2.0:.1f} {748.0:.1f} {cx - tmp_w + 2.5:.1f} {732.0:.1f} {cx - tmp_w:.1f} {y_temple:.1f} "
        f"C{cx - tmp_w - 8.0:.1f} {648.0:.1f} {cx - eff_hw * 0.62:.1f} {y_crown:.1f} {cx:.1f} {y_crown:.1f} Z"
    )

    anchors = {
        "crown": (cx, y_crown),
        "temple_l": (cx - tmp_w, y_temple),
        "temple_r": (cx + tmp_w, y_temple),
        "zygoma_l": (cx - zyg_w, y_zygoma),
        "zygoma_r": (cx + zyg_w, y_zygoma),
        "gonion_l": (cx - gon_w, y_gonion),
        "gonion_r": (cx + gon_w, y_gonion),
        "chin": (cx, y_chin),
        "chin_l": (cx - eff_chin_half, y_chin - 3.5),
        "chin_r": (cx + eff_chin_half, y_chin - 3.5),
        "ear_l": (cx - zyg_w - 4.0, 754.0),
        "ear_r": (cx + zyg_w + 4.0, 754.0),
        "eye_l": (492.0, 752.0),
        "eye_r": (588.0, 752.0),
        "nose": (cx, 792.0),
        "mouth": (cx, 838.0),
    }
    return path_d, anchors


def build_anime_ear_front(
    cx: float,
    cy: float,
    side: int,
    sk: Dict[str, str],
    sid: str,
    ink_w: float = 3.2,
) -> str:
    """
    Build a 5-subpath anatomical front-view anime ear (ZERO `<ellipse>`):
      1. Sculpted outer helix + tapered ear lobe `<path>`
      2. Inner helix rim / scapha groove `<path>`
      3. Antihelix Y-ridge `<path>`
      4. 2-kage concha shadow `<path>`
      5. Tragus notch `<path>`

    `side = -1` for viewer-left ear, `side = +1` for viewer-right ear.
    """
    s = -1.0 if int(side) < 0 else 1.0
    base_hex = _get_sk_base(sk)
    ramps = compute_cel_ramps(base_hex)
    fill_val = str(sid or base_hex)
    # Interior tier strokes scaled cleanly from silhouette ink_w
    inner_w = max(1.0, float(ink_w) * 0.56)
    fine_w = max(0.8, float(ink_w) * 0.44)

    # 1. Outer helix + tapered lobe (attaches to skull on -s side, flares outward on +s side)
    helix_d = (
        f"M{cx - s * 4.0:.1f} {cy - 34.0:.1f} "
        f"C{cx + s * 10.0:.1f} {cy - 44.0:.1f} {cx + s * 25.0:.1f} {cy - 30.0:.1f} {cx + s * 23.0:.1f} {cy - 8.0:.1f} "
        f"C{cx + s * 21.5:.1f} {cy + 10.0:.1f} {cx + s * 15.0:.1f} {cy + 26.0:.1f} {cx + s * 8.0:.1f} {cy + 36.0:.1f} "
        f"C{cx + s * 2.0:.1f} {cy + 43.0:.1f} {cx - s * 7.0:.1f} {cy + 39.0:.1f} {cx - s * 7.5:.1f} {cy + 26.0:.1f} "
        f"L{cx - s * 6.5:.1f} {cy - 24.0:.1f} Z"
    )

    # 2. 2-kage deep concha shadow pocket (drawn before interior ridges so ridges pop cleanly)
    concha_d = (
        f"M{cx - s * 3.0:.1f} {cy - 18.0:.1f} "
        f"C{cx + s * 9.0:.1f} {cy - 22.0:.1f} {cx + s * 13.0:.1f} {cy - 6.0:.1f} {cx + s * 10.0:.1f} {cy + 10.0:.1f} "
        f"C{cx + s * 7.0:.1f} {cy + 21.0:.1f} {cx - s * 2.5:.1f} {cy + 22.0:.1f} {cx - s * 4.5:.1f} {cy + 12.0:.1f} Z"
    )

    # 3. Inner helix rim / scapha groove
    scapha_d = (
        f"M{cx + s * 1.0:.1f} {cy - 27.0:.1f} "
        f"C{cx + s * 13.0:.1f} {cy - 31.0:.1f} {cx + s * 17.5:.1f} {cy - 16.0:.1f} {cx + s * 15.0:.1f} {cy + 2.0:.1f} "
        f"C{cx + s * 13.0:.1f} {cy + 14.0:.1f} {cx + s * 7.5:.1f} {cy + 24.0:.1f} {cx + s * 2.0:.1f} {cy + 27.0:.1f}"
    )

    # 4. Antihelix Y-ridge (upper fork + central spine curving into lower concha)
    antihelix_d = (
        f"M{cx + s * 2.0:.1f} {cy - 18.0:.1f} "
        f"Q{cx + s * 9.5:.1f} {cy - 10.0:.1f} {cx + s * 7.0:.1f} {cy + 4.0:.1f} "
        f"Q{cx + s * 4.5:.1f} {cy + 15.0:.1f} {cx - s * 1.0:.1f} {cy + 18.0:.1f} "
        f"M{cx + s * 9.5:.1f} {cy - 16.0:.1f} "
        f"Q{cx + s * 9.0:.1f} {cy - 8.0:.1f} {cx + s * 7.2:.1f} {cy - 1.0:.1f}"
    )

    # 5. Tragus notch (cheek-side cartilage flap)
    tragus_d = (
        f"M{cx - s * 4.5:.1f} {cy + 2.0:.1f} "
        f"Q{cx + s * 1.5:.1f} {cy + 6.0:.1f} {cx - s * 1.5:.1f} {cy + 14.0:.1f} "
        f"Q{cx - s * 4.5:.1f} {cy + 17.0:.1f} {cx - s * 5.0:.1f} {cy + 21.0:.1f}"
    )

    return (
        f'<g data-anime-ear="front" data-ear-side="{int(s)}">'
        f'<path d="{helix_d}" fill="{fill_val}" stroke="{OUT_INK}" stroke-width="{ink_w:.2f}" stroke-linejoin="round"/>'
        f'<path d="{concha_d}" fill="{ramps["kage2"]}" opacity="0.58" stroke="none"/>'
        f'<path d="{scapha_d}" fill="none" stroke="{ramps["kage2"]}" stroke-width="{inner_w:.2f}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{antihelix_d}" fill="none" stroke="{OUT_INK}" stroke-width="{inner_w:.2f}" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="{tragus_d}" fill="none" stroke="{OUT_INK}" stroke-width="{fine_w:.2f}" stroke-linecap="round" opacity="0.74"/>'
        f"</g>"
    )


def _extract_acting(acting: Any, emotion: str) -> Tuple[float, float, float, float, float, Tuple[float, float]]:
    """Safely extract (brow_dy, lid_slope_deg, lower_lid_push, lid, blink, gaze) from acting state."""
    em = str(emotion or "calm").strip().lower()
    # Emotion fallbacks if acting is None
    if em in ("fierce", "fierce_raudra", "raudra", "angry", "rage", "wrath"):
        def_slope, def_push = -10.5, 0.24
    elif em in ("stern", "determined"):
        def_slope, def_push = -6.5, 0.14
    elif em in ("joy", "smile", "happy", "laugh"):
        def_slope, def_push = 1.0, 0.32
    elif em in ("sad", "grief", "weeping", "cry", "worried"):
        def_slope, def_push = 9.0, 0.10
    else:
        def_slope, def_push = 0.0, 0.0

    if acting is None:
        return (0.0, def_slope, def_push, 0.0, 0.0, (0.0, 0.0))

    if isinstance(acting, dict):
        brow_dy = float(acting.get("brow_dy", 0.0))
        lid_slope_deg = float(acting.get("lid_slope_deg", def_slope))
        lower_lid_push = float(acting.get("lower_lid_push", def_push))
        lid = float(acting.get("lid", 0.0))
        blink = float(acting.get("blink", 0.0))
        gaze_v = acting.get("gaze", (0.0, 0.0))
    else:
        brow_dy = float(getattr(acting, "brow_dy", 0.0))
        lid_slope_deg = float(getattr(acting, "lid_slope_deg", def_slope))
        lower_lid_push = float(getattr(acting, "lower_lid_push", def_push))
        lid = float(getattr(acting, "lid", 0.0))
        blink = float(getattr(acting, "blink", 0.0))
        gaze_v = getattr(acting, "gaze", (0.0, 0.0))

    gaze_t = (float(gaze_v[0]), float(gaze_v[1])) if isinstance(gaze_v, (tuple, list)) and len(gaze_v) >= 2 else (0.0, 0.0)
    return (brow_dy, lid_slope_deg, lower_lid_push, lid, blink, gaze_t)


def _resolve_iris_palette(iris_palette: Optional[Union[Dict[str, str], str]], emotion: str) -> Dict[str, str]:
    if isinstance(iris_palette, dict) and {"limbus", "top", "mid", "bot", "pupil"}.issubset(iris_palette.keys()):
        return iris_palette
    if isinstance(iris_palette, str) and iris_palette in IRIS_PALETTES:
        return IRIS_PALETTES[iris_palette]
    em = str(emotion or "calm").strip().lower()
    if em in ("fierce_raudra", "raudra", "rage", "wrath"):
        return IRIS_PALETTES["crimson_raudra"]
    return IRIS_PALETTES["lotus_dark"]


def _cubic_pt(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    u = 1.0 - t
    return (
        u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
        u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
    )


def _build_tapered_lash_ribbon(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    *,
    min_w: float,
    max_w: float,
    side: int,
    female: bool,
    ps: float,
) -> str:
    """
    Generate a closed filled polygon `<path>` for the upper lash ribbon whose
    thickness varies from `min_w` at the medial canthus to `max_w` (`max_w / min_w >= 3.5`)
    over the upper-outer arch, terminating in a sharp outer wing.
    `p0` is the medial (inner) corner, `p3` is the lateral (outer) corner.
    """
    n = 12
    pts = [_cubic_pt(p0, p1, p2, p3, i / float(n)) for i in range(n + 1)]
    # Add sharp outer wing extension beyond lateral corner p3
    s = -1.0 if int(side) < 0 else 1.0
    wing_len = (10.5 if female else 6.2) * ps
    wing_lift = (3.4 if female else 1.4) * ps
    wing_tip = (p3[0] + s * wing_len, p3[1] - wing_lift)

    upper_edge: List[Tuple[float, float]] = []
    lower_edge: List[Tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        t = i / float(n)
        # Asymmetric thickness profile: razor-tapered at medial t=0, peak at upper-outer t~0.72
        if t < 0.72:
            prof = math.sin((t / 0.72) * math.pi * 0.5) ** 1.15
        else:
            prof = 0.65 + 0.35 * math.cos(((t - 0.72) / 0.28) * math.pi * 0.5)
        w = min_w + (max_w - min_w) * prof
        # Push bulk upward so inner eye aperture stays clean and unobstructed
        upper_edge.append((px, py - w * 0.82))
        lower_edge.append((px, py + w * 0.18))

    # Build closed polygon: medial tip -> upper arch -> sharp wing tip -> lower arch -> close
    cmds = [f"M{p0[0]:.1f} {p0[1]:.1f}"]
    for ux, uy in upper_edge[1:]:
        cmds.append(f"L{ux:.1f} {uy:.1f}")
    cmds.append(f"L{wing_tip[0]:.1f} {wing_tip[1]:.1f}")
    for lx, ly in reversed(lower_edge[1:]):
        cmds.append(f"L{lx:.1f} {ly:.1f}")
    cmds.append("Z")
    return " ".join(cmds)


def build_anime_eye_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    side: int,
    view: str = "front",
    sk: Dict[str, str],
    iris_palette: Optional[Union[Dict[str, str], str]] = None,
    acting: Any = None,
    emotion: str = "calm",
    female: bool = False,
    uid: str = "eye",
    ps: float = 1.0,
    light_dir_x: float = -0.7,
    gaze: Tuple[float, float] = (0.0, 0.0),
    blink: float = 0.0,
) -> str:
    """
    Build a 7-layer pure-SVG theatrical anime eye (ZERO `<filter>`, ZERO `<ellipse>`):
      1. Orbital socket & upper eyelid crease (interior tier, shifts with `acting.brow_dy`)
      2. Asymmetric almond aperture `<clipPath>` + off-white sclera `<path>`
      3. Curved upper-lid cast shadow crescent onto sclera (`#6a668a`, opacity 0.34)
      4. Vertical 3-stop `<linearGradient>` iris (`r = 14.5-16.5` at `ps=1.0`) + limbal ring + radial spoke ticks
      5. Adaptive pupil (dilates on awe/devotion, contracts on wrath/shock) + primary
         asymmetric teardrop catchlight (locked to `light_dir_x`) + secondary micro-rim glint
      6. Thick tapered upper lash ribbon (`<path data-iro-preserve="eye">`, `max_w / min_w >= 3.5`)
      7. Broken ultra-fine lower lid rim (outer 65% of lower eye edge)

    Handles `blink >= 0.85` cleanly as a graceful curved lash ribbon.
    """
    v_norm = _norm_view(view)
    s = -1.0 if int(side) < 0 else 1.0  # -1 = viewer-left eye, +1 = viewer-right eye
    scale = max(0.35, float(ps))
    base_hex = _get_sk_base(sk)
    shade_hex = _get_sk_shade(sk, base_hex)
    pal = _resolve_iris_palette(iris_palette, emotion)

    brow_dy, lid_slope_deg, lower_lid_push, act_lid, act_blink, act_gaze = _extract_acting(acting, emotion)
    eff_blink = max(float(blink), act_blink)
    eff_gaze = gaze if (abs(gaze[0]) > 1e-4 or abs(gaze[1]) > 1e-4) else act_gaze
    em = str(emotion or "calm").strip().lower()

    # Perspective horizontal foreshortening for 3/4 and side views
    rx_eff = max(12.0, float(rx)) * (0.76 if v_norm == "side" else (0.90 if v_norm == "three_quarter" else 1.0))
    ry_eff = max(10.0, float(ry))

    # Interior tier stroke weight
    interior_w = max(1.1, 1.8 * scale)
    # Lash taper guaranteed max_w / min_w >= 3.5 (e.g., 1.6 -> 7.6 = 4.75x)
    lash_min_w = 1.6 * scale
    lash_max_w = (8.4 if female else 7.2) * scale

    # Medial (inner nose-side) corner -> Lateral (outer temple-side) corner
    slope_dy = math.tan(math.radians(max(-18.0, min(18.0, lid_slope_deg)))) * rx_eff * 0.48
    # Negative lid_slope_deg (fierce V-slant): medial corner drops down (+y), lateral lifts up (-y)
    # Positive lid_slope_deg (sad droop): medial lifts up (-y), lateral drops down (+y)
    med_x = cx - s * rx_eff * 0.96
    lat_x = cx + s * rx_eff * 1.02
    med_y = cy + 2.5 * scale - slope_dy
    lat_y = cy - (2.2 if female else 0.8) * scale + slope_dy

    # Handle full blink cleanly as a graceful curved lash ribbon
    if eff_blink >= 0.85:
        bp0 = (med_x, med_y + 2.0 * scale)
        bp1 = (cx - s * rx_eff * 0.28, cy + ry_eff * 0.46)
        bp2 = (cx + s * rx_eff * 0.36, cy + ry_eff * 0.42)
        bp3 = (lat_x, lat_y + 1.0 * scale)
        closed_lash_d = _build_tapered_lash_ribbon(
            bp0, bp1, bp2, bp3,
            min_w=lash_min_w * 0.85,
            max_w=lash_max_w * 0.82,
            side=int(s),
            female=female,
            ps=scale,
        )
        crease_y_shift = brow_dy * 0.20
        crease_d = (
            f"M{med_x + s * 4.0 * scale:.1f} {cy - ry_eff * 0.32 + crease_y_shift:.1f} "
            f"Q{cx:.1f} {cy - ry_eff * 0.56 + crease_y_shift:.1f} "
            f"{lat_x - s * 4.0 * scale:.1f} {cy - ry_eff * 0.28 + crease_y_shift:.1f}"
        )
        return (
            f'<g data-anime-eye="closed" data-eye-side="{int(s)}">'
            f'<path d="{crease_d}" fill="none" stroke="{shade_hex}" stroke-width="{interior_w:.2f}" '
            f'opacity="0.46" stroke-linecap="round"/>'
            f'<path d="{closed_lash_d}" fill="{LASH_INK}" stroke="none" data-iro-preserve="eye"/>'
            f"</g>"
        )

    # Open / half-lidded aperture modulation
    lid_close = max(0.0, min(0.75, max(act_lid * 0.65, eff_blink * 0.85)))
    push_c = max(0.0, min(0.45, lower_lid_push))

    up_arch_y = cy - ry_eff * (1.06 - lid_close * 0.92)
    lo_arch_y = cy + ry_eff * (0.94 - push_c * 0.88)

    # Upper lid cubic Bezier control points (medial -> lateral)
    u0 = (med_x, med_y)
    u1 = (cx - s * rx_eff * 0.34, up_arch_y - slope_dy * 0.35)
    u2 = (cx + s * rx_eff * 0.44, up_arch_y + slope_dy * 0.35)
    u3 = (lat_x, lat_y)

    # Lower lid cubic Bezier control points (lateral -> medial)
    l1 = (cx + s * rx_eff * 0.42, lo_arch_y + slope_dy * 0.15)
    l2 = (cx - s * rx_eff * 0.32, lo_arch_y - slope_dy * 0.10)

    # Layer 2: Asymmetric almond aperture path (ZERO <ellipse>!)
    aperture_d = (
        f"M{u0[0]:.1f} {u0[1]:.1f} "
        f"C{u1[0]:.1f} {u1[1]:.1f} {u2[0]:.1f} {u2[1]:.1f} {u3[0]:.1f} {u3[1]:.1f} "
        f"C{l1[0]:.1f} {l1[1]:.1f} {l2[0]:.1f} {l2[1]:.1f} {u0[0]:.1f} {u0[1]:.1f} Z"
    )

    # Layer 1: Orbital socket & upper eyelid crease (shifts with acting.brow_dy)
    crease_shift = max(-8.0, min(8.0, brow_dy * 0.24))
    crease_d = (
        f"M{med_x + s * 3.0 * scale:.1f} {med_y - 6.5 * scale + crease_shift:.1f} "
        f"C{u1[0]:.1f} {u1[1] - 8.5 * scale + crease_shift:.1f} "
        f"{u2[0]:.1f} {u2[1] - 8.0 * scale + crease_shift:.1f} "
        f"{lat_x - s * 2.0 * scale:.1f} {lat_y - 5.5 * scale + crease_shift:.1f}"
    )
    socket_d = (
        f"M{med_x + s * 5.0 * scale:.1f} {lo_arch_y + 4.5 * scale:.1f} "
        f"Q{cx:.1f} {lo_arch_y + 8.5 * scale:.1f} {lat_x - s * 5.0 * scale:.1f} {lo_arch_y + 3.5 * scale:.1f}"
    )

    # Layer 3: Curved upper-lid cast shadow crescent onto sclera
    sh_drop = max(6.5, ry_eff * (0.44 + lid_close * 0.28))
    sclera_shadow_d = (
        f"M{med_x - s * 6.0:.1f} {up_arch_y - 10.0:.1f} "
        f"L{lat_x + s * 6.0:.1f} {up_arch_y - 10.0:.1f} "
        f"L{lat_x + s * 6.0:.1f} {lat_y + sh_drop * 0.42:.1f} "
        f"C{u2[0]:.1f} {u2[1] + sh_drop:.1f} {u1[0]:.1f} {u1[1] + sh_drop:.1f} "
        f"{med_x - s * 6.0:.1f} {med_y + sh_drop * 0.42:.1f} Z"
    )

    # Layer 4: Iris (r = 14.5-16.5 at ps=1.0 -> ~11.0% of 294u head height)
    # Clamp gaze travel so iris stays organically inside aperture
    gx_c = max(-rx_eff * 0.36, min(rx_eff * 0.36, float(eff_gaze[0])))
    gy_c = max(-ry_eff * 0.28, min(ry_eff * 0.28, float(eff_gaze[1])))
    ix = cx + gx_c
    iy = cy + 0.8 * scale + gy_c
    iris_r = max(14.5, min(16.5, (15.8 if female else 15.4))) * scale

    # Radial spoke ticks inside iris (8 delicate subtle rays)
    spoke_cmds: List[str] = []
    for k in range(8):
        ang = (k * math.pi / 4.0) + 0.18
        r0 = iris_r * 0.42
        r1 = iris_r * 0.84
        spoke_cmds.append(
            f"M{ix + math.cos(ang) * r0:.1f} {iy + math.sin(ang) * r0:.1f} "
            f"L{ix + math.cos(ang) * r1:.1f} {iy + math.sin(ang) * r1:.1f}"
        )
    spokes_d = " ".join(spoke_cmds)

    # Subtle lower luminous crescent bounce inside lower iris
    iris_bounce_d = (
        f"M{ix - iris_r * 0.56:.1f} {iy + iris_r * 0.44:.1f} "
        f"Q{ix:.1f} {iy + iris_r * 0.82:.1f} {ix + iris_r * 0.56:.1f} {iy + iris_r * 0.44:.1f} "
        f"Q{ix:.1f} {iy + iris_r * 0.64:.1f} {ix - iris_r * 0.56:.1f} {iy + iris_r * 0.44:.1f} Z"
    )

    # Layer 5: Adaptive pupil + primary teardrop catchlight (locked to light_dir_x) + secondary micro-rim glint
    if em in ("awe", "devotion", "surprised", "joy", "love", "wonder"):
        pupil_scale = 1.22
    elif em in ("wrath", "raudra", "fierce_raudra", "fierce", "angry", "rage", "shock"):
        pupil_scale = 0.72
    else:
        pupil_scale = 1.0
    pupil_r = iris_r * 0.40 * pupil_scale

    # Light-locked catchlight side: light_dir_x < 0 -> light from left -> primary catchlight upper-left
    l_sign = -1.0 if float(light_dir_x) <= 0.0 else 1.0
    cl1_x = ix + l_sign * iris_r * 0.38
    cl1_y = iy - iris_r * 0.38
    cl_r = iris_r * 0.25
    # Asymmetric teardrop catchlight <path>
    teardrop_d = (
        f"M{cl1_x:.1f} {cl1_y - cl_r * 1.15:.1f} "
        f"C{cl1_x + cl_r * 0.95:.1f} {cl1_y - cl_r * 0.55:.1f} "
        f"{cl1_x + cl_r * 0.85:.1f} {cl1_y + cl_r * 0.95:.1f} "
        f"{cl1_x - cl_r * 0.15:.1f} {cl1_y + cl_r * 1.05:.1f} "
        f"C{cl1_x - cl_r * 1.05:.1f} {cl1_y + cl_r * 0.75:.1f} "
        f"{cl1_x - cl_r * 0.85:.1f} {cl1_y - cl_r * 0.65:.1f} "
        f"{cl1_x:.1f} {cl1_y - cl_r * 1.15:.1f} Z"
    )
    # Secondary micro-rim glint opposite the primary catchlight
    cl2_x = ix - l_sign * iris_r * 0.42
    cl2_y = iy + iris_r * 0.44
    cl2_r = iris_r * 0.11

    # Layer 6: Thick tapered upper lash ribbon (closed filled polygon)
    lash_ribbon_d = _build_tapered_lash_ribbon(
        u0, u1, u2, u3,
        min_w=lash_min_w,
        max_w=lash_max_w,
        side=int(s),
        female=female,
        ps=scale,
    )

    # Layer 7: Broken ultra-fine lower lid rim covering outer 65% of lower eye edge
    # Sample lower curve from t=0.0 (lateral corner u3) to t=0.65 (toward medial corner u0)
    lo_pts = [_cubic_pt(u3, l1, l2, u0, i / 8.0 * 0.65) for i in range(9)]
    lower_rim_d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in lo_pts)

    clip_id = f"{uid}_ap"
    grad_id = f"{uid}_ig"

    return (
        f'<g data-anime-eye="7layer" data-eye-side="{int(s)}">'
        f"<defs>"
        f'<clipPath id="{clip_id}"><path d="{aperture_d}"/></clipPath>'
        f'<linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{pal["top"]}"/>'
        f'<stop offset="52%" stop-color="{pal["mid"]}"/>'
        f'<stop offset="100%" stop-color="{pal["bot"]}"/>'
        f"</linearGradient>"
        f"</defs>"
        # Layer 1: orbital socket & upper eyelid crease
        f'<path d="{socket_d}" fill="none" stroke="{shade_hex}" stroke-width="{interior_w * 0.85:.2f}" opacity="0.30" stroke-linecap="round"/>'
        f'<path d="{crease_d}" fill="none" stroke="{shade_hex}" stroke-width="{interior_w:.2f}" opacity="0.54" stroke-linecap="round"/>'
        # Layer 2: sclera almond aperture
        f'<path d="{aperture_d}" fill="{SCLERA_OFFWHITE}" stroke="none"/>'
        # Clipped interior (Layers 3, 4, 5)
        f'<g clip-path="url(#{clip_id})">'
        # Layer 4: vertical 3-stop gradient iris + limbal ring + radial spoke ticks + bounce
        f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{iris_r:.2f}" fill="url(#{grad_id})" '
        f'stroke="{pal["limbus"]}" stroke-width="{2.2 * scale:.2f}" data-iro-preserve="eye"/>'
        f'<path d="{spokes_d}" fill="none" stroke="{pal["limbus"]}" stroke-width="{1.0 * scale:.2f}" opacity="0.28" stroke-linecap="round"/>'
        f'<path d="{iris_bounce_d}" fill="{pal["bot"]}" opacity="0.55" stroke="none"/>'
        # Layer 5a: adaptive pupil
        f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{pupil_r:.2f}" fill="{pal["pupil"]}" stroke="none"/>'
        # Layer 3: curved upper-lid cast shadow crescent onto sclera & top of iris
        f'<path d="{sclera_shadow_d}" fill="#6a668a" opacity="0.34" stroke="none"/>'
        # Layer 5b: primary asymmetric teardrop catchlight + secondary micro-rim glint
        f'<path d="{teardrop_d}" fill="{CATCHLIGHT_WARM}" opacity="0.95" stroke="none"/>'
        f'<circle cx="{cl2_x:.1f}" cy="{cl2_y:.1f}" r="{cl2_r:.2f}" fill="{CATCHLIGHT_WARM}" opacity="0.82" stroke="none"/>'
        f"</g>"
        # Layer 6: thick tapered upper lash ribbon
        f'<path d="{lash_ribbon_d}" fill="{LASH_INK}" stroke="none" data-iro-preserve="eye"/>'
        # Layer 7: broken ultra-fine lower lid rim (outer 65%)
        f'<path d="{lower_rim_d}" fill="none" stroke="{LASH_INK}" stroke-width="{interior_w * 0.90:.2f}" '
        f'opacity="0.72" stroke-linecap="round" data-iro-preserve="eye"/>'
        f"</g>"
    )


def build_anime_nose_svg(
    view: str,
    nose_style: str,
    sk: Dict[str, str],
    light_dir_x: float = -0.7,
    ps: float = 1.0,
    *,
    facing: int = 1,
) -> str:
    """
    Build a theatrical anime nose using directional 1-side cast-shadow wedge,
    under-tip 2-kage crescent, delicate nostril slit(s), and subtle lit-side
    bridge highlight (ZERO `<filter>`, ZERO `<ellipse>`).
    """
    v_norm = _norm_view(view)
    base_hex = _get_sk_base(sk)
    ramps = compute_cel_ramps(base_hex)
    scale = max(0.35, float(ps))
    # Shadow falls opposite to light_dir_x
    sh_s = 1.0 if float(light_dir_x) <= 0.0 else -1.0
    lit_s = -sh_s
    f = 1.0 if int(facing) >= 0 else -1.0

    style_l = str(nose_style or "noble").strip().lower()
    bridge_len = (38.0 if style_l in ("aquiline", "noble", "regal", "sharp") else 32.0) * scale
    wedge_w = (12.0 if style_l in ("aquiline", "sharp") else 9.5) * scale
    interior_w = max(1.0, 1.6 * scale)

    if v_norm == "side":
        nx = 540.0 + f * 102.0
        ny_top = 758.0
        ny_tip = ny_top + bridge_len
        # Profile nasal bridge contour + under-tip 2-kage shadow + nostril slit + lit bridge glint
        bridge_d = (
            f"M{nx - f * 8.0:.1f} {ny_top:.1f} "
            f"Q{nx + f * 6.0:.1f} {ny_top + bridge_len * 0.52:.1f} {nx + f * 11.0:.1f} {ny_tip:.1f} "
            f"Q{nx + f * 6.0:.1f} {ny_tip + 8.0 * scale:.1f} {nx - f * 7.0:.1f} {ny_tip + 7.0 * scale:.1f}"
        )
        under_d = (
            f"M{nx + f * 9.5:.1f} {ny_tip + 1.5 * scale:.1f} "
            f"Q{nx + f * 2.0:.1f} {ny_tip + 9.0 * scale:.1f} {nx - f * 8.5:.1f} {ny_tip + 7.5 * scale:.1f} "
            f"Q{nx:.1f} {ny_tip + 13.5 * scale:.1f} {nx + f * 9.5:.1f} {ny_tip + 1.5 * scale:.1f} Z"
        )
        nostril_d = (
            f"M{nx - f * 1.5:.1f} {ny_tip + 4.0 * scale:.1f} "
            f"Q{nx - f * 5.0:.1f} {ny_tip + 6.0 * scale:.1f} {nx - f * 7.5:.1f} {ny_tip + 3.5 * scale:.1f}"
        )
        hl_d = (
            f"M{nx - f * 4.5:.1f} {ny_top + 6.0 * scale:.1f} "
            f"L{nx + f * 5.5:.1f} {ny_tip - 5.0 * scale:.1f}"
        )
        return (
            f'<g data-anime-nose="side">'
            f'<path d="{under_d}" fill="{ramps["kage2"]}" opacity="0.72" stroke="none"/>'
            f'<path d="{bridge_d}" fill="none" stroke="{OUT_INK}" stroke-width="{2.4 * scale:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{nostril_d}" fill="none" stroke="{OUT_INK}" stroke-width="{interior_w:.2f}" stroke-linecap="round" opacity="0.80"/>'
            f'<path d="{hl_d}" fill="none" stroke="{ramps["highlight"]}" stroke-width="{2.2 * scale:.2f}" stroke-linecap="round" opacity="0.58"/>'
            f"</g>"
        )

    # Front or 3/4 view
    cx = 540.0 + (f * 22.0 if v_norm == "three_quarter" else 0.0)
    ny_top = 758.0
    ny_tip = ny_top + bridge_len

    # 1. Directional 1-side cast-shadow wedge
    wedge_d = (
        f"M{cx + sh_s * 1.5 * scale:.1f} {ny_top:.1f} "
        f"L{cx + sh_s * (wedge_w * 0.72):.1f} {ny_top + bridge_len * 0.58:.1f} "
        f"L{cx + sh_s * wedge_w:.1f} {ny_tip + 2.0 * scale:.1f} "
        f"L{cx - sh_s * 2.0 * scale:.1f} {ny_tip + 4.5 * scale:.1f} "
        f"Q{cx + sh_s * 2.0 * scale:.1f} {ny_top + bridge_len * 0.45:.1f} "
        f"{cx + sh_s * 1.5 * scale:.1f} {ny_top:.1f} Z"
    )

    # 2. Under-tip 2-kage crescent
    under_d = (
        f"M{cx - 8.5 * scale:.1f} {ny_tip + 3.0 * scale:.1f} "
        f"Q{cx + sh_s * 2.0 * scale:.1f} {ny_tip + 10.5 * scale:.1f} {cx + 8.5 * scale:.1f} {ny_tip + 3.0 * scale:.1f} "
        f"Q{cx:.1f} {ny_tip + 6.8 * scale:.1f} {cx - 8.5 * scale:.1f} {ny_tip + 3.0 * scale:.1f} Z"
    )

    # 3. Delicate nostril slits + crisp tip tick
    nostril_l = f"M{cx - 9.0 * scale:.1f} {ny_tip + 2.8 * scale:.1f} Q{cx - 5.5 * scale:.1f} {ny_tip + 5.2 * scale:.1f} {cx - 2.6 * scale:.1f} {ny_tip + 3.8 * scale:.1f}"
    nostril_r = f"M{cx + 2.6 * scale:.1f} {ny_tip + 3.8 * scale:.1f} Q{cx + 5.5 * scale:.1f} {ny_tip + 5.2 * scale:.1f} {cx + 9.0 * scale:.1f} {ny_tip + 2.8 * scale:.1f}"
    tip_tick = f"M{cx + sh_s * 2.2 * scale:.1f} {ny_tip - 8.0 * scale:.1f} L{cx + sh_s * 3.8 * scale:.1f} {ny_tip + 1.0 * scale:.1f}"

    # 4. Subtle lit-side bridge highlight
    hl_d = (
        f"M{cx + lit_s * 2.2 * scale:.1f} {ny_top + 6.0 * scale:.1f} "
        f"L{cx + lit_s * 2.8 * scale:.1f} {ny_tip - 5.0 * scale:.1f}"
    )

    return (
        f'<g data-anime-nose="{v_norm}">'
        f'<path d="{wedge_d}" fill="{ramps["kage1"]}" opacity="0.72" stroke="none"/>'
        f'<path d="{under_d}" fill="{ramps["kage2"]}" opacity="0.76" stroke="none"/>'
        f'<path d="{nostril_l} {nostril_r} {tip_tick}" fill="none" stroke="{OUT_INK}" '
        f'stroke-width="{interior_w:.2f}" stroke-linecap="round" opacity="0.76"/>'
        f'<path d="{hl_d}" fill="none" stroke="{ramps["highlight"]}" '
        f'stroke-width="{2.2 * scale:.2f}" stroke-linecap="round" opacity="0.54"/>'
        f"</g>"
    )


def build_anime_hair_clumps_and_spec(
    hair_style: str,
    hc: Union[Dict[str, str], str],
    light_dir_x: float = -0.7,
    view: str = "front",
    *,
    uid: str = "hc",
    hair_clip_id: str = "",
) -> str:
    """
    Build theatrical anime hair finishing details (ZERO `<filter>`, ZERO `<ellipse>`):
      - 5-9 tapered *taba* bang/lock silhouettes
      - Forehead cast shadow under bangs
      - Jagged *tenshi-no-wa* (angel's halo) cel highlight band (`fill="#efe5cc" opacity="0.28"`)
    """
    v_norm = _norm_view(view)
    if isinstance(hc, dict):
        base_h = str(hc.get("base") or hc.get("main") or "#2b2220")
        shade_h = str(hc.get("shade") or compute_cel_ramps(base_h)["kage1"])
    else:
        base_h = str(hc or "#2b2220")
        shade_h = compute_cel_ramps(base_h)["kage1"]

    sh_s = 1.0 if float(light_dir_x) <= 0.0 else -1.0
    lit_shift = -sh_s * 14.0
    st = str(hair_style or "short").strip().lower()

    # Select 5-9 tapered taba clumps depending on hair style & view
    if v_norm == "side":
        # 5 directional swept locks for side profile
        clump_specs = [
            (462, 622, 434, 714, 18),
            (496, 616, 480, 728, 22),
            (536, 614, 548, 720, 24),
            (576, 620, 608, 718, 22),
            (606, 634, 636, 706, 16),
        ]
    elif st in ("long", "flowing", "braid", "loose", "devi", "princess"):
        # 8 flowing layered taba bangs + temple framing locks
        clump_specs = [
            (426, 650, 408, 796, 18),
            (452, 632, 444, 742, 20),
            (482, 622, 476, 722, 22),
            (512, 616, 514, 710, 20),
            (544, 616, 548, 714, 21),
            (576, 622, 586, 724, 22),
            (608, 632, 624, 746, 20),
            (646, 650, 668, 798, 18),
        ]
    else:
        # 6 regal swept-back temple & hairline taba locks (keeps central forehead/tilak unobstructed)
        clump_specs = [
            (432, 650, 420, 744, 16),
            (456, 634, 438, 708, 17),
            (486, 622, 466, 672, 15),
            (594, 622, 614, 672, 15),
            (624, 634, 642, 708, 17),
            (648, 650, 660, 744, 16),
        ]

    # Build forehead cast shadow under bangs (shifted slightly downward & toward shadow side)
    sh_paths: List[str] = []
    taba_paths: List[str] = []
    for rx0, ry0, tx, ty, w in clump_specs:
        # Curved tapered lock silhouette from root (rx0, ry0) to sharp tip (tx, ty)
        mid_x = (rx0 + tx) * 0.5
        mid_y = (ry0 + ty) * 0.5
        d_lock = (
            f"M{rx0 - w * 0.52:.1f} {ry0:.1f} "
            f"Q{mid_x - w * 0.42:.1f} {mid_y:.1f} {tx:.1f} {ty:.1f} "
            f"Q{mid_x + w * 0.42:.1f} {mid_y:.1f} {rx0 + w * 0.52:.1f} {ry0:.1f} Z"
        )
        taba_paths.append(d_lock)
        # Cast shadow projected slightly onto forehead
        sdx = sh_s * 5.5
        sdy = 9.5
        d_sh = (
            f"M{rx0 - w * 0.46 + sdx:.1f} {ry0 + sdy:.1f} "
            f"Q{mid_x - w * 0.34 + sdx:.1f} {mid_y + sdy:.1f} {tx + sdx:.1f} {ty + sdy:.1f} "
            f"Q{mid_x + w * 0.34 + sdx:.1f} {mid_y + sdy:.1f} {rx0 + w * 0.46 + sdx:.1f} {ry0 + sdy:.1f} Z"
        )
        sh_paths.append(d_sh)

    # Jagged tenshi-no-wa (angel's halo) cel highlight band across upper crown
    hx = 540.0 + lit_shift
    hy = 636.0
    tenshi_d = (
        f"M{hx - 86.0:.1f} {hy + 14.0:.1f} "
        f"L{hx - 64.0:.1f} {hy - 4.0:.1f} "
        f"L{hx - 50.0:.1f} {hy + 6.0:.1f} "
        f"L{hx - 28.0:.1f} {hy - 10.0:.1f} "
        f"L{hx - 10.0:.1f} {hy + 2.0:.1f} "
        f"L{hx + 14.0:.1f} {hy - 12.0:.1f} "
        f"L{hx + 32.0:.1f} {hy + 1.0:.1f} "
        f"L{hx + 56.0:.1f} {hy - 6.0:.1f} "
        f"L{hx + 84.0:.1f} {hy + 12.0:.1f} "
        f"L{hx + 76.0:.1f} {hy + 24.0:.1f} "
        f"L{hx + 48.0:.1f} {hy + 9.0:.1f} "
        f"L{hx + 26.0:.1f} {hy + 18.0:.1f} "
        f"L{hx + 6.0:.1f} {hy + 6.0:.1f} "
        f"L{hx - 18.0:.1f} {hy + 19.0:.1f} "
        f"L{hx - 40.0:.1f} {hy + 8.0:.1f} "
        f"L{hx - 62.0:.1f} {hy + 22.0:.1f} Z"
    )

    spec_el = (
        f'<path d="{tenshi_d}" fill="{TENSHI_SPEC}" opacity="0.28" stroke="none" data-hair-spec="tenshi_no_wa"/>'
    )
    if hair_clip_id:
        spec_el = f'<g clip-path="url(#{hair_clip_id})">{spec_el}</g>'

    return (
        f'<g id="{uid}_hair_craft" data-anime-hair-craft="taba">'
        f'<path d="{" ".join(sh_paths)}" fill="#2a1d3a" opacity="0.20" stroke="none" data-hair-layer="forehead_cast"/>'
        f'<path d="{" ".join(taba_paths)}" fill="{base_h}" stroke="{shade_h}" stroke-width="1.8" stroke-linejoin="round" data-hair-layer="taba_clumps"/>'
        f"{spec_el}"
        f"</g>"
    )


__all__ = [
    "IRIS_PALETTES",
    "build_anime_head_path",
    "build_anime_ear_front",
    "build_anime_eye_svg",
    "build_anime_nose_svg",
    "build_anime_hair_clumps_and_spec",
]
