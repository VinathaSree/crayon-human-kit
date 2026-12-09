#!/usr/bin/env python3
"""
page_transitions_mythology.py — 2.5D Hand-Drawn Warm-Crayon Mythology & Anime Scene Transitions
================================================================================================
Kit v39.0.0 Sakuga Mythology Page-Change & Transitions Studio (Lane 02).

Provides 5 cinema-grade 2.5D hand-drawn warm-crayon mythology & anime scene transitions,
each exposing BOTH:
  - A standalone SVG renderer returning a self-contained ``<svg>`` document
    (directly renderable via ``cairosvg.svg2png()``).
  - A true dual-frame PIL compositor ``(img_out, img_in, u, ...) -> Image.Image``.

Transitions
-----------
1. Weapon-Slash Split Cut
   - ``slash_split_cut_svg(w, h, u, angle_deg=-22.0, tone="gold_indigo", uid="slash_cut")``
   - ``composite_slash_split_cut(img_out, img_in, u, angle_deg=-22.0, tone="gold_indigo", uid="slash_cut")``
2. Marigold & Lotus Petal Curtain Wipe
   - ``petal_curtain_wipe_svg(w, h, u, kind="marigold", count=42, seed=9, uid="petal_wipe")``
   - ``composite_petal_curtain_wipe(img_out, img_in, u, kind="marigold", count=42, seed=9, uid="petal_wipe")``
3. Crayon Cloud / Mist Parting
   - ``cloud_mist_wipe_svg(w, h, u, tone="saffron_dawn", uid="cloud_wipe")``
   - ``composite_cloud_mist_wipe(img_out, img_in, u, tone="saffron_dawn", uid="cloud_wipe")``
4. Calligraphy / Crayon Ink-Brush Sweep
   - ``ink_brush_wipe_svg(w, h, u, tone="ink_indigo", uid="ink_wipe")``
   - ``composite_ink_brush_wipe(img_out, img_in, u, tone="ink_indigo", uid="ink_wipe")``
5. 12-Petal Sacred Lotus Iris Bloom
   - ``lotus_iris_bloom_svg(w, h, u, petals=12, tone="saffron_gold", uid="lotus_iris")``
   - ``composite_lotus_iris_bloom(img_out, img_in, u, petals=12, tone="saffron_gold", uid="lotus_iris")``

Design Guarantees
-----------------
- 100% Shin-chan / Indian folk-art warm-crayon palette (warm indigo ink, sepia umber,
  warm parchment, antique gold, marigold saffron, lotus rose, temple vermilion;
  zero pure black, zero pure white, zero neon RGB, zero cold cyan).
- Every ``<defs>`` identifier is strictly prefixed with ``uid``.
- Zero hardcoded filesystem paths.
- Clean boundary contracts: ``u <= 0.0`` returns exact ``img_out``; ``u >= 1.0`` returns
  exact ``img_in``; ``NaN``/``Inf`` and mismatched frame modes/sizes handled safely.
"""

from __future__ import annotations

import io
import itertools
import math
import random
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

try:
    import cairosvg
except ImportError:  # pragma: no cover
    cairosvg = None  # type: ignore[assignment]

__version__ = "39.0.0"
KIT_VERSION = "39.0.0"

# ---------------------------------------------------------------------------
# Usage Guidance for Episode Directors & Automated Scene Composers
# ---------------------------------------------------------------------------
USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for dramatic mythic scene changes, realm shifts, battle-beat cuts, and divine "
        "reveals in Indian mythology animations: slash_split_cut for weapon clashes and sudden "
        "action cuts; petal_curtain_wipe for auspicious arrivals, blessings, and festival or "
        "courtyard transitions; cloud_mist_wipe for celestial realm shifts (Kailash, Vaikuntha, "
        "Indraloka) or flashback dissolves; ink_brush_wipe for chapter pivots, chronicle shifts, "
        "and sage narration beats; lotus_iris_bloom for deity darshan reveals and sacred endings."
    ),
    "avoid_when": (
        "Avoid stacking heavy mythology transitions on rapid back-to-back dialogue shot-reverse-shot "
        "cuts (< 1.5s apart) where a clean hard cut preserves pacing, or using slash_split_cut "
        "during quiet devotional/meditative beats where cloud_mist_wipe or lotus_iris_bloom fits better."
    ),
    "narration_beats": [
        "Action / Astra Clash Pivot -> slash_split_cut (0.45-0.75s, snap peak at u=0.35-0.65)",
        "Auspicious Blessing / Procession -> petal_curtain_wipe (0.85-1.25s, lush floral sweep)",
        "Celestial Realm / Time-Skip Shift -> cloud_mist_wipe (1.0-1.5s, volumetric cloud parting)",
        "Epic Chronicle / Chapter Turn -> ink_brush_wipe (0.65-1.0s, staggered calligraphy sweep)",
        "Deity Reveal / Sacred Darshan -> lotus_iris_bloom (0.9-1.4s, blooming 12-petal mandala)",
    ],
    "recommended_sfx": {
        "slash_split_cut": "metallic_trishula_whoosh + sharp_cymbal_shing + subtle_ember_crackle",
        "petal_curtain_wipe": "soft_breeze_chime_swell + rustling_silk_petals + temple_ghanti",
        "cloud_mist_wipe": "celestial_wind_wash + warm_tanpura_swell + distant_shankha",
        "ink_brush_wipe": "dry_bamboo_brush_swish + soft_mridangam_accent + paper_flutter",
        "lotus_iris_bloom": "golden_bell_bloom + radiant_swarmandal_arpeggio + soft_chime_tail",
    },
}

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Constants (aligned with palette_audit --strict-fx)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
INK_DEEP = "#1f1840"
INK_SEPIA = "#2c1d12"
INK_EARTH = "#7a4e2c"
SHADOW_PLUM = "#5d4466"
SHADOW_WARM = "#3d2838"

PARCHMENT_MAIN = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_CREAM = "#efdcae"
PARCHMENT_IVORY = "#faf2dc"
WARM_CREAM = "#fffaf0"
BUTTER_CREAM = "#fff8dc"

GOLD_TEMPLE = "#e0b44a"
GOLD_BRIGHT = "#e8c05c"
GOLD_RICH = "#e8b838"
GOLD_OCHRE = "#c8962c"
GOLD_DEEP = "#9c6b1c"
GOLD_BURNISHED = "#8c5c16"
GOLD_GLINT = "#fff3c0"

MARIGOLD_DEEP = "#c86d1c"
MARIGOLD_MAIN = "#e89428"
MARIGOLD_BRIGHT = "#f2b84b"
EMBER_ORANGE = "#e86a24"
EMBER_GOLD = "#f4b942"

LOTUS_DEEP = "#b84c5e"
LOTUS_MAIN = "#d97882"
LOTUS_LIGHT = "#f2c6c2"

VERMILION_DEEP = "#7d1e28"
VERMILION_INK = "#a32934"
CRIMSON_SILK = "#c0392b"
VERMILION_BRIGHT = "#e8372f"
SAFFRON_WARM = "#e8a13a"
DUSK_CORAL = "#ed8b5a"
ROYAL_INDIGO = "#2e3a6a"


# ---------------------------------------------------------------------------
# Internal Math, Geometry, Palette & Rasterization Helpers
# ---------------------------------------------------------------------------
_UID_COUNTER = itertools.count(1)


def _clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(lo)
    if not math.isfinite(v):
        return hi if (not math.isnan(v) and v > 0.0) else lo
    return lo if v < lo else (hi if v > hi else v)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = _clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _ease_out_cubic(t: float) -> float:
    t = _clamp(t)
    inv = 1.0 - t
    return 1.0 - inv * inv * inv


def _ease_in_out_cubic(t: float) -> float:
    t = _clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    inv = -2.0 * t + 2.0
    return 1.0 - (inv * inv * inv) / 2.0


def _ease_in_out_quint(t: float) -> float:
    t = _clamp(t)
    if t < 0.5:
        return 16.0 * (t ** 5)
    inv = -2.0 * t + 2.0
    return 1.0 - (inv ** 5) / 2.0


def _sakuga_snap_ease(t: float) -> float:
    """Smooth anime S-curve that snaps dynamically across mid-frame (0.35-0.65)
    while settling cleanly at exact 0.0 and 1.0 with zero overshoot."""
    t_c = _clamp(t)
    if t_c <= 0.0:
        return 0.0
    if t_c >= 1.0:
        return 1.0
    return 0.58 * _ease_in_out_quint(t_c) + 0.42 * _ease_in_out_cubic(t_c)


def _clean_uid(uid: str, fallback: str = "trn") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid or fallback))
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{fallback}_{cleaned}"
    return cleaned


def _resolve_uid(uid: Optional[str], fallback: str = "trn") -> str:
    if uid is None or not str(uid).strip():
        return f"{fallback}_{next(_UID_COUNTER)}"
    return _clean_uid(uid, fallback)


def _id(uid: str, suffix: str) -> str:
    return f"{uid}_{suffix}"


def _wrap_svg(w: int, h: int, defs_parts: List[str], body_parts: List[str], uid: str) -> str:
    w = max(1, int(w))
    h = max(1, int(h))
    vp_id = _id(uid, "vp")
    defs_str = "\n  ".join(defs_parts)
    body_str = "\n    ".join(body_parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n'
        f'  <defs>\n'
        f'    <clipPath id="{vp_id}"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>\n'
        f'    {defs_str}\n'
        f'  </defs>\n'
        f'  <g clip-path="url(#{vp_id})">\n'
        f'    {body_str}\n'
        f'  </g>\n'
        f'</svg>'
    )


def _svg_to_pil(svg_str: str, w: int, h: int) -> Image.Image:
    if cairosvg is None:
        raise RuntimeError("cairosvg is required for SVG-to-PIL transition compositing.")
    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=int(w),
        output_height=int(h),
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def _normalize_frames(img_out: Image.Image, img_in: Image.Image) -> Tuple[Image.Image, Image.Image, int, int]:
    out_rgba = img_out.convert("RGBA")
    w, h = out_rgba.size
    in_rgba = img_in.convert("RGBA")
    if in_rgba.size != (w, h):
        in_rgba = in_rgba.resize((w, h), Image.Resampling.LANCZOS)
    return out_rgba, in_rgba, w, h


def _blend_with_alpha_mask(
    img_out: Image.Image,
    img_in: Image.Image,
    alpha_in: np.ndarray,
) -> Image.Image:
    """Blend img_out (where alpha_in=0) and img_in (where alpha_in=1) cleanly in RGBA."""
    a = np.clip(alpha_in, 0.0, 1.0)[..., None].astype(np.float32)
    arr_out = np.asarray(img_out, dtype=np.float32)
    arr_in = np.asarray(img_in, dtype=np.float32)
    blended = arr_out * (1.0 - a) + arr_in * a
    return Image.fromarray(np.clip(blended + 0.5, 0, 255).astype(np.uint8), mode="RGBA")


def _wobbly_polyline_path(
    pts: List[Tuple[float, float]],
    rng: random.Random,
    amp: float = 1.6,
    closed: bool = False,
) -> str:
    """Build a gently hand-wobbled SVG path with subtle crayon tremor."""
    if not pts:
        return ""
    jpts = [
        (x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp))
        for (x, y) in pts
    ]
    cmds = [f"M {jpts[0][0]:.2f} {jpts[0][1]:.2f}"]
    for i in range(1, len(jpts)):
        x0, y0 = jpts[i - 1]
        x1, y1 = jpts[i]
        mx = 0.5 * (x0 + x1) + rng.uniform(-amp * 0.7, amp * 0.7)
        my = 0.5 * (y0 + y1) + rng.uniform(-amp * 0.7, amp * 0.7)
        cmds.append(f"Q {mx:.2f} {my:.2f} {x1:.2f} {y1:.2f}")
    if closed:
        cmds.append("Z")
    return " ".join(cmds)


def _ember_spark_svg(
    x: float,
    y: float,
    length: float,
    width: float,
    angle_deg: float,
    fill_outer: str,
    fill_core: str,
    ink_col: str,
    opacity: float,
) -> str:
    """Render a tapered directional sakuga ember streak with glowing core and warm-ink edge."""
    hl = length * 0.5
    hw = width * 0.5
    d_out = (
        f"M {-hl:.1f} 0 "
        f"Q {-hl * 0.15:.1f} {-hw * 1.15:.1f} {hl:.1f} 0 "
        f"Q {-hl * 0.15:.1f} {hw * 1.15:.1f} {-hl:.1f} 0 Z"
    )
    d_in = (
        f"M {-hl * 0.55:.1f} 0 "
        f"Q {0.0:.1f} {-hw * 0.45:.1f} {hl * 0.65:.1f} 0 "
        f"Q {0.0:.1f} {hw * 0.45:.1f} {-hl * 0.55:.1f} 0 Z"
    )
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})" opacity="{opacity:.3f}">'
        f'<path d="{d_out}" fill="{fill_outer}" stroke="{ink_col}" stroke-width="0.95" stroke-linejoin="round"/>'
        f'<path d="{d_in}" fill="{fill_core}"/>'
        f'</g>'
    )


# ===========================================================================
# 1. WEAPON-SLASH SPLIT CUT (Sakuga Agni / Trishula / Chakra Blade Cleave)
# ===========================================================================
_SLASH_TONES: Dict[str, Dict[str, str]] = {
    "gold_indigo": {
        "aura": INK_INDIGO,
        "aura_deep": INK_PLUM,
        "ember_wake": EMBER_ORANGE,
        "blade_mid": GOLD_TEMPLE,
        "blade_bright": GOLD_BRIGHT,
        "blade_core": GOLD_GLINT,
        "edge_bevel": PARCHMENT_IVORY,
        "edge_scorch": SAFFRON_WARM,
        "spark_a": GOLD_BRIGHT,
        "spark_b": EMBER_ORANGE,
        "spark_c": GOLD_GLINT,
        "shadow": INK_PLUM,
        "ink": INK_INDIGO,
    },
    "vermilion_gold": {
        "aura": VERMILION_DEEP,
        "aura_deep": INK_SEPIA,
        "ember_wake": EMBER_ORANGE,
        "blade_mid": VERMILION_BRIGHT,
        "blade_bright": GOLD_TEMPLE,
        "blade_core": GOLD_GLINT,
        "edge_bevel": PARCHMENT_IVORY,
        "edge_scorch": CRIMSON_SILK,
        "spark_a": VERMILION_BRIGHT,
        "spark_b": GOLD_BRIGHT,
        "spark_c": GOLD_GLINT,
        "shadow": VERMILION_DEEP,
        "ink": INK_SEPIA,
    },
    "shiva_ash_gold": {
        "aura": SHADOW_PLUM,
        "aura_deep": INK_PLUM,
        "ember_wake": SAFFRON_WARM,
        "blade_mid": GOLD_TEMPLE,
        "blade_bright": PARCHMENT_IVORY,
        "blade_core": WARM_CREAM,
        "edge_bevel": PARCHMENT_MAIN,
        "edge_scorch": GOLD_OCHRE,
        "spark_a": GOLD_BRIGHT,
        "spark_b": PARCHMENT_IVORY,
        "spark_c": GOLD_GLINT,
        "shadow": INK_PLUM,
        "ink": INK_INDIGO,
    },
}


def _safe_angle(val: Any, default: float = -24.0) -> float:
    """Return finite float angle in degrees or safe default."""
    if val is None or isinstance(val, bool):
        return default
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    return v if math.isfinite(v) else default


def _slash_kinematics(w: int, h: int, u: float, angle_deg: float) -> Dict[str, float]:
    """Compute shared geometric kinematics for both SVG & PIL slash split cut."""
    u_c = _clamp(u)
    angle = _safe_angle(angle_deg, -24.0)
    rad = math.radians(angle)
    tx, ty = math.cos(rad), math.sin(rad)
    nx, ny = -math.sin(rad), math.cos(rad)
    diag = math.hypot(w, h)

    # Phase 1: blade whips across rapidly (u: 0 -> 0.26)
    u_strike = _clamp(u_c / 0.26)
    # Phase 2: halves snap apart dynamically across mid-frame (u: 0.12 -> 1.0)
    u_sep = _clamp((u_c - 0.12) / 0.88)
    e_sep = 0.60 * _sakuga_snap_ease(u_sep) + 0.40 * (u_sep ** 1.45)

    perp_shift = e_sep * (diag * 0.64)
    shear_shift = e_sep * (diag * 0.16)

    # Energy glow surges during strike & mid-split, then dissipates cleanly to 0 at u=1
    energy_env = math.sin(math.pi * _clamp(u_c / 0.94)) ** 0.78 if 0.0 < u_c < 0.96 else 0.0
    if u_c >= 0.96:
        energy_env = max(0.0, (1.0 - u_c) / 0.04) * 0.16

    return {
        "u": u_c,
        "angle_deg": angle,
        "cx": w * 0.5,
        "cy": h * 0.5,
        "tx": tx,
        "ty": ty,
        "nx": nx,
        "ny": ny,
        "diag": diag,
        "u_strike": u_strike,
        "u_sep": u_sep,
        "e_sep": e_sep,
        "perp_shift": perp_shift,
        "shear_shift": shear_shift,
        "energy_env": energy_env,
    }


def slash_split_cut_svg(
    w: int = 1280,
    h: int = 720,
    u: float = 0.5,
    angle_deg: float = -22.0,
    tone: str = "gold_indigo",
    uid: Optional[str] = None,
) -> str:
    """
    Standalone 2.5D warm-crayon Sakuga Weapon-Slash Split Cut SVG overlay.

    Renders a multi-layered curved divine blade energy smear with billowing
    vermilion-gold Agni wake, radiant impact starburst, glowing scorched cut-edge
    bevels with crisp hand-drawn warm-ink contours, directional ember sparks,
    and dynamic speed-lines bursting across the split seam.
    """
    uid = _resolve_uid(uid, "slash_cut")
    pal = _SLASH_TONES.get(tone, _SLASH_TONES["gold_indigo"])
    angle = _safe_angle(angle_deg, -24.0)
    k = _slash_kinematics(w, h, u, angle)
    u_c = k["u"]

    if u_c <= 0.001 or u_c >= 0.999:
        return _wrap_svg(w, h, [], [], uid)

    cx, cy = k["cx"], k["cy"]
    diag = k["diag"]
    perp = k["perp_shift"]
    shear = k["shear_shift"]
    energy = k["energy_env"]
    u_strike = k["u_strike"]

    rng = random.Random(int(abs(angle) * 100) + 1703)

    g_blade = _id(uid, "blade_grad")
    g_aura = _id(uid, "aura_grad")
    g_ember = _id(uid, "ember_grad")
    g_sh_up = _id(uid, "sh_up")
    g_sh_dn = _id(uid, "sh_dn")
    g_flare = _id(uid, "flare_grad")

    defs = [
        (
            f'<linearGradient id="{g_blade}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{pal["blade_mid"]}" stop-opacity="0.0"/>'
            f'<stop offset="14%" stop-color="{pal["blade_mid"]}" stop-opacity="0.94"/>'
            f'<stop offset="48%" stop-color="{pal["blade_core"]}" stop-opacity="1.0"/>'
            f'<stop offset="80%" stop-color="{pal["blade_bright"]}" stop-opacity="0.96"/>'
            f'<stop offset="100%" stop-color="{pal["blade_core"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_aura}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["aura"]}" stop-opacity="0.0"/>'
            f'<stop offset="22%" stop-color="{pal["aura"]}" stop-opacity="0.80"/>'
            f'<stop offset="44%" stop-color="{pal["ember_wake"]}" stop-opacity="0.94"/>'
            f'<stop offset="56%" stop-color="{pal["blade_bright"]}" stop-opacity="0.96"/>'
            f'<stop offset="78%" stop-color="{pal["aura"]}" stop-opacity="0.80"/>'
            f'<stop offset="100%" stop-color="{pal["aura"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_ember}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{pal["ember_wake"]}" stop-opacity="0.0"/>'
            f'<stop offset="30%" stop-color="{pal["ember_wake"]}" stop-opacity="0.86"/>'
            f'<stop offset="70%" stop-color="{pal["blade_bright"]}" stop-opacity="0.92"/>'
            f'<stop offset="100%" stop-color="{pal["blade_core"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_sh_up}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["shadow"]}" stop-opacity="0.62"/>'
            f'<stop offset="45%" stop-color="{pal["shadow"]}" stop-opacity="0.26"/>'
            f'<stop offset="100%" stop-color="{pal["shadow"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_sh_dn}" x1="0%" y1="100%" x2="0%" y2="0%">'
            f'<stop offset="0%" stop-color="{pal["shadow"]}" stop-opacity="0.62"/>'
            f'<stop offset="45%" stop-color="{pal["shadow"]}" stop-opacity="0.26"/>'
            f'<stop offset="100%" stop-color="{pal["shadow"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<radialGradient id="{g_flare}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{pal["blade_core"]}" stop-opacity="0.98"/>'
            f'<stop offset="36%" stop-color="{pal["blade_bright"]}" stop-opacity="0.72"/>'
            f'<stop offset="70%" stop-color="{pal["ember_wake"]}" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="{pal["aura"]}" stop-opacity="0.0"/>'
            f'</radialGradient>'
        ),
    ]

    body: List[str] = []
    body.append(f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({angle:.2f})">')

    half_len = diag * 0.68
    edge_op = _clamp(1.0 - max(0.0, (u_c - 0.72) / 0.28), 0.0, 1.0)

    # 1) Retreating upper & lower cut-edge bevels: deep cast shadows + glowing ember rim + hand-drawn ink
    if edge_op > 0.01:
        y_up = -perp
        y_dn = +perp
        sh_depth = max(18.0, min(56.0, h * 0.068))

        body.append(
            f'<rect x="{-half_len - shear:.1f}" y="{y_up:.1f}" width="{half_len * 2:.1f}" '
            f'height="{sh_depth:.1f}" fill="url(#{g_sh_up})" opacity="{edge_op * 0.90:.3f}"/>'
        )
        body.append(
            f'<rect x="{-half_len + shear:.1f}" y="{y_dn - sh_depth:.1f}" width="{half_len * 2:.1f}" '
            f'height="{sh_depth:.1f}" fill="url(#{g_sh_dn})" opacity="{edge_op * 0.90:.3f}"/>'
        )

        for side_sign, y_edge, x_off in ((-1.0, y_up, -shear), (+1.0, y_dn, +shear)):
            pts: List[Tuple[float, float]] = []
            steps = 32
            for i in range(steps + 1):
                s = -half_len + (2.0 * half_len) * (i / steps) + x_off
                j = rng.uniform(-2.6, 2.6)
                pts.append((s, y_edge + j))
            path_d = _wobbly_polyline_path(pts, rng, amp=1.0, closed=False)

            # Warm ember scorch halo spilling along the cut edge
            body.append(
                f'<path d="{path_d}" fill="none" stroke="{pal["edge_scorch"]}" '
                f'stroke-width="{max(10.0, h * 0.018):.2f}" stroke-linecap="round" '
                f'opacity="{edge_op * 0.44:.3f}"/>'
            )
            # Crisp hand-drawn warm-ink cut silhouette
            body.append(
                f'<path d="{path_d}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{max(5.2, h * 0.010):.2f}" stroke-linecap="round" '
                f'opacity="{edge_op * 0.95:.3f}"/>'
            )
            # Glowing antique-gold rim highlight along the torn edge
            body.append(
                f'<path d="{path_d}" fill="none" stroke="{pal["blade_bright"]}" '
                f'stroke-width="{max(3.0, h * 0.0055):.2f}" stroke-linecap="round" '
                f'opacity="{edge_op * 0.96:.3f}"/>'
            )
            # Hot cream-gold inner highlight thread
            pts_in = [(px, py + side_sign * 4.2) for (px, py) in pts]
            path_in = _wobbly_polyline_path(pts_in, rng, amp=0.65, closed=False)
            body.append(
                f'<path d="{path_in}" fill="none" stroke="{pal["edge_bevel"]}" '
                f'stroke-width="{max(1.8, h * 0.0030):.2f}" stroke-linecap="round" '
                f'opacity="{edge_op * 0.85:.3f}"/>'
            )

    # 2) Cinema-grade sakuga blade crescent smear, Agni fire curls & impact starburst
    if energy > 0.01:
        x_start = -half_len
        x_tip = -half_len + (2.0 * half_len) * _ease_out_cubic(u_strike)
        slash_w = max(24.0, h * 0.076) * (0.55 + 0.72 * energy)
        span = max(40.0, x_tip - x_start)
        x_mid = 0.5 * (x_start + x_tip)
        # Subtle dynamic bow curve so the slash feels swung by a divine weapon
        bow_y = -h * 0.022 * math.sin(math.pi * _clamp(u_c))

        # 2a) Radiant central impact flash bloom
        flare_x = x_mid + span * 0.08 * (u_c - 0.35)
        flare_rx = max(70.0, w * 0.24) * (0.65 + 0.55 * energy)
        flare_ry = max(42.0, h * 0.16) * (0.65 + 0.55 * energy)
        body.append(
            f'<ellipse cx="{flare_x:.1f}" cy="{bow_y:.1f}" rx="{flare_rx:.1f}" ry="{flare_ry:.1f}" '
            f'fill="url(#{g_flare})" opacity="{energy * 0.82:.3f}"/>'
        )

        # 2b) Sweeping billowing Agni-aura ribbon
        aura_h = slash_w * 1.65
        aura_d = (
            f"M {x_start:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y - aura_h:.1f} {x_tip:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y + aura_h:.1f} {x_start:.1f} 0.0 Z"
        )
        body.append(f'<path d="{aura_d}" fill="url(#{g_aura})" opacity="{energy * 0.88:.3f}"/>')

        # 2c) Swirling flame/smoke tongues curling off both sides of the blade wake
        for fi in range(8):
            side = -1.0 if fi % 2 == 0 else 1.0
            fx0 = rng.uniform(-half_len * 0.62, half_len * 0.45)
            flen = rng.uniform(w * 0.12, w * 0.28)
            famp = side * (slash_w * rng.uniform(0.75, 1.55) + perp * rng.uniform(0.08, 0.38))
            drift = (u_c - 0.22) * w * rng.uniform(0.08, 0.24)
            fd = (
                f"M {fx0 + drift:.1f} {bow_y + side * slash_w * 0.22:.1f} "
                f"C {fx0 + drift + flen * 0.32:.1f} {bow_y + famp * 1.15:.1f} "
                f"{fx0 + drift + flen * 0.72:.1f} {bow_y + famp * 0.85:.1f} "
                f"{fx0 + drift + flen:.1f} {bow_y + famp * 0.32:.1f} "
                f"C {fx0 + drift + flen * 0.65:.1f} {bow_y + famp * 0.46:.1f} "
                f"{fx0 + drift + flen * 0.32:.1f} {bow_y + side * slash_w * 0.40:.1f} "
                f"{fx0 + drift:.1f} {bow_y + side * slash_w * 0.22:.1f} Z"
            )
            body.append(
                f'<path d="{fd}" fill="url(#{g_ember})" stroke="{pal["ink"]}" '
                f'stroke-width="1.35" opacity="{energy * rng.uniform(0.62, 0.90):.3f}"/>'
            )

        # 2d) Tapered antique-gold / vermilion primary blade crescent with crisp ink outline
        blade_h = slash_w * 0.72
        blade_d = (
            f"M {x_start + span * 0.03:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y - blade_h:.1f} {x_tip:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y + blade_h:.1f} {x_start + span * 0.03:.1f} 0.0 Z"
        )
        body.append(
            f'<path d="{blade_d}" fill="url(#{g_blade})" stroke="{pal["ink"]}" '
            f'stroke-width="{max(2.0, h * 0.0036):.2f}" opacity="{energy * 0.98:.3f}"/>'
        )

        # 2e) Hot butter-gold core spine
        core_h = slash_w * 0.28
        core_d = (
            f"M {x_start + span * 0.09:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y - core_h:.1f} {x_tip - span * 0.02:.1f} 0.0 "
            f"Q {x_mid:.1f} {bow_y + core_h:.1f} {x_start + span * 0.09:.1f} 0.0 Z"
        )
        body.append(f'<path d="{core_d}" fill="{pal["blade_core"]}" opacity="{energy * 0.99:.3f}"/>')

        # 2f) Twin trishula-inspired secondary energy arcs flanking the main cut
        for side in (-1.0, 1.0):
            off_y = side * (slash_w * 0.88 + perp * 0.26)
            prong_d = (
                f"M {x_start + span * 0.14:.1f} {bow_y + off_y * 0.35:.1f} "
                f"Q {x_mid + span * 0.05:.1f} {bow_y + off_y * 1.18:.1f} "
                f"{x_tip - span * 0.05:.1f} {bow_y + off_y * 0.22:.1f}"
            )
            body.append(
                f'<path d="{prong_d}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{max(4.4, h * 0.0075):.2f}" stroke-linecap="round" '
                f'opacity="{energy * 0.58:.3f}"/>'
            )
            body.append(
                f'<path d="{prong_d}" fill="none" stroke="{pal["blade_bright"]}" '
                f'stroke-width="{max(2.6, h * 0.0046):.2f}" stroke-linecap="round" '
                f'opacity="{energy * 0.88:.3f}"/>'
            )

        # 2g) Sakuga 8-ray tapered impact starburst at flare center
        if energy > 0.18:
            star_r_long = max(36.0, h * 0.13) * (0.55 + 0.55 * energy)
            star_r_short = star_r_long * 0.42
            star_w = max(3.5, h * 0.011)
            for si in range(8):
                ang_s = si * 45.0 + (12.0 if si % 2 else 0.0)
                r_s = star_r_long if si % 2 == 0 else star_r_short
                body.append(
                    f'<g transform="translate({flare_x:.1f},{bow_y:.1f}) rotate({ang_s:.1f})" '
                    f'opacity="{energy * 0.88:.3f}">'
                    f'<polygon points="0,{-star_w:.1f} {r_s:.1f},0 0,{star_w:.1f} {-r_s * 0.25:.1f},0" '
                    f'fill="{pal["blade_core"]}" stroke="{pal["ink"]}" stroke-width="0.9"/>'
                    f'</g>'
                )

        # 3) Dynamic anime speed-lines & ink impact streaks parallel to the cut seam
        for i in range(22):
            sx0 = rng.uniform(-half_len * 0.88, half_len * 0.52)
            slen = rng.uniform(w * 0.10, w * 0.30)
            side = -1.0 if (i % 2 == 0) else 1.0
            sy = bow_y + side * (rng.uniform(10.0, h * 0.16) + perp * rng.uniform(0.14, 0.90))
            drift = (u_c - 0.18) * w * rng.uniform(0.18, 0.52) * (1.0 if i % 3 else -1.0)
            sw = rng.uniform(1.6, 4.4)
            scol = pal["blade_core"] if i % 3 == 0 else (pal["blade_bright"] if i % 3 == 1 else pal["ink"])
            body.append(
                f'<path d="M {sx0 + drift:.1f} {sy:.1f} '
                f'Q {sx0 + drift + slen * 0.5:.1f} {sy + rng.uniform(-4.0, 4.0):.1f} '
                f'{sx0 + drift + slen:.1f} {sy:.1f}" '
                f'fill="none" stroke="{scol}" stroke-width="{sw:.2f}" '
                f'stroke-linecap="round" opacity="{energy * rng.uniform(0.48, 0.92):.3f}"/>'
            )

        # 4) Swirling directional ember sparks bursting along & outward from the cut seam
        for i in range(38):
            base_x = rng.uniform(-half_len * 0.78, half_len * 0.78)
            side = -1.0 if (i % 2 == 0) else 1.0
            burst_speed = rng.uniform(h * 0.05, h * 0.34)
            sp_x = base_x + rng.uniform(-w * 0.05, w * 0.10) * u_c
            sp_y = bow_y + side * (perp * rng.uniform(0.08, 0.92) + burst_speed * (0.25 + u_c))
            elen = rng.uniform(14.0, 38.0) * (0.65 + 0.55 * energy)
            ewid = rng.uniform(4.2, 10.5) * (0.70 + 0.45 * energy)
            # Stream outward at a dynamic sweep angle relative to the blade
            sp_ang = side * rng.uniform(8.0, 38.0)
            op = energy * rng.uniform(0.60, 0.98)
            outer_c = pal["spark_a"] if i % 3 == 0 else (pal["spark_b"] if i % 3 == 1 else pal["ember_wake"])
            body.append(
                _ember_spark_svg(
                    sp_x, sp_y, elen, ewid, sp_ang,
                    fill_outer=outer_c,
                    fill_core=pal["spark_c"],
                    ink_col=pal["ink"],
                    opacity=op,
                )
            )

    body.append("</g>")
    return _wrap_svg(w, h, defs, body, uid)


def composite_slash_split_cut(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    angle_deg: float = -22.0,
    tone: str = "gold_indigo",
    uid: Optional[str] = None,
) -> Image.Image:
    """
    True dual-frame PIL compositor for the Weapon-Slash Split Cut transition.

    Slices ``img_out`` cleanly along the diagonal cut line at ``angle_deg``,
    slides the two halves apart in opposite directions revealing ``img_in``
    underneath, and composites the 2.5D warm-crayon slash & spark SVG overlay.
    """
    out_rgba, in_rgba, w, h = _normalize_frames(img_out, img_in)
    u_c = _clamp(u)
    if u_c <= 0.0:
        return out_rgba.copy()
    if u_c >= 1.0:
        return in_rgba.copy()

    angle = _safe_angle(angle_deg, -24.0)
    k = _slash_kinematics(w, h, u_c, angle)
    cx, cy = k["cx"], k["cy"]
    tx, ty = k["tx"], k["ty"]
    nx, ny = k["nx"], k["ny"]
    perp = k["perp_shift"]
    shear = k["shear_shift"]

    if (perp == 0.0 and shear == 0.0) or u_c < 0.02:
        canvas = out_rgba.copy()
    else:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        signed_dist = (xx - cx) * nx + (yy - cy) * ny
        mask_lower = np.clip((signed_dist + 0.75) / 1.5, 0.0, 1.0)
        mask_upper = 1.0 - mask_lower

        arr_out = np.asarray(out_rgba, dtype=np.float32)
        upper_arr = arr_out.copy()
        upper_arr[..., 3] *= mask_upper
        lower_arr = arr_out.copy()
        lower_arr[..., 3] *= mask_lower

        upper_img = Image.fromarray(np.clip(upper_arr + 0.5, 0, 255).astype(np.uint8), mode="RGBA")
        lower_img = Image.fromarray(np.clip(lower_arr + 0.5, 0, 255).astype(np.uint8), mode="RGBA")

        dx_up = -nx * perp - tx * shear
        dy_up = -ny * perp - ty * shear
        dx_dn = +nx * perp + tx * shear
        dy_dn = +ny * perp + ty * shear

        upper_shifted = upper_img.transform(
            (w, h),
            Image.Transform.AFFINE,
            (1.0, 0.0, -dx_up, 0.0, 1.0, -dy_up),
            resample=Image.Resampling.BILINEAR,
        )
        lower_shifted = lower_img.transform(
            (w, h),
            Image.Transform.AFFINE,
            (1.0, 0.0, -dx_dn, 0.0, 1.0, -dy_dn),
            resample=Image.Resampling.BILINEAR,
        )

        canvas = in_rgba.copy()
        canvas = Image.alpha_composite(canvas, upper_shifted)
        canvas = Image.alpha_composite(canvas, lower_shifted)

    overlay_svg = slash_split_cut_svg(w=w, h=h, u=u_c, angle_deg=angle, tone=tone, uid=uid)
    overlay_img = _svg_to_pil(overlay_svg, w, h)
    return Image.alpha_composite(canvas, overlay_img)


# ===========================================================================
# 2. MARIGOLD & LOTUS PETAL CURTAIN WIPE
# ===========================================================================
_PETAL_PALETTES: Dict[str, Dict[str, str]] = {
    "marigold": {
        "tip": MARIGOLD_BRIGHT,
        "mid": MARIGOLD_MAIN,
        "base": MARIGOLD_DEEP,
        "hi": GOLD_GLINT,
        "rim": BUTTER_CREAM,
        "vein": GOLD_BURNISHED,
        "ink": "#4d2718",
        "veil": "#f4c87a",
        "veil_deep": "#d87d28",
        "pollen": GOLD_GLINT,
    },
    "lotus": {
        "tip": LOTUS_LIGHT,
        "mid": LOTUS_MAIN,
        "base": LOTUS_DEEP,
        "hi": PARCHMENT_IVORY,
        "rim": WARM_CREAM,
        "vein": "#8e3446",
        "ink": INK_INDIGO,
        "veil": "#f4c8c4",
        "veil_deep": "#c66270",
        "pollen": GOLD_BRIGHT,
    },
    "vermilion": {
        "tip": SAFFRON_WARM,
        "mid": EMBER_ORANGE,
        "base": VERMILION_INK,
        "hi": GOLD_GLINT,
        "rim": BUTTER_CREAM,
        "vein": VERMILION_DEEP,
        "ink": INK_SEPIA,
        "veil": "#f2b878",
        "veil_deep": CRIMSON_SILK,
        "pollen": GOLD_GLINT,
    },
}


def _petal_wave_progress(u: float) -> float:
    """Snap-eased progression for petal curtain sweep."""
    u_c = _clamp(u)
    return 0.45 * _sakuga_snap_ease(u_c) + 0.55 * u_c


def _petal_wave_center_x(y_norm: float, w: int, u: float) -> float:
    """S-curve x-position of the sweeping petal curtain front."""
    p = _petal_wave_progress(u)
    base = (p * 1.56 - 0.28) * w
    sway = 0.082 * w * math.sin(2.0 * math.pi * y_norm + p * 3.1)
    return base + sway


def _render_single_petal_svg(
    kind: str,
    size: float,
    grad_id: str,
    pal: Dict[str, str],
    highlight_rim: bool = True,
) -> str:
    """Return 2.5D sculptural shaded SVG markup for a marigold, vermilion, or lotus petal."""
    s = size
    if kind in ("marigold", "vermilion"):
        # Lush ruffled fan-shaped marigold / temple saffron petal with curled tip
        d = (
            f"M 0 {s * 0.58:.2f} "
            f"C {-s * 0.36:.2f} {s * 0.34:.2f} {-s * 0.62:.2f} {-s * 0.12:.2f} {-s * 0.42:.2f} {-s * 0.46:.2f} "
            f"C {-s * 0.26:.2f} {-s * 0.62:.2f} {-s * 0.14:.2f} {-s * 0.46:.2f} 0 {-s * 0.60:.2f} "
            f"C {s * 0.14:.2f} {-s * 0.46:.2f} {s * 0.26:.2f} {-s * 0.62:.2f} {s * 0.42:.2f} {-s * 0.46:.2f} "
            f"C {s * 0.62:.2f} {-s * 0.12:.2f} {s * 0.36:.2f} {s * 0.34:.2f} 0 {s * 0.58:.2f} Z"
        )
        # Right-side sculptural shadow half for 2.5D volume
        d_shade = (
            f"M 0 {s * 0.56:.2f} "
            f"C {s * 0.06:.2f} {s * 0.12:.2f} {s * 0.04:.2f} {-s * 0.26:.2f} 0 {-s * 0.56:.2f} "
            f"C {s * 0.16:.2f} {-s * 0.46:.2f} {s * 0.30:.2f} {-s * 0.54:.2f} {s * 0.40:.2f} {-s * 0.44:.2f} "
            f"C {s * 0.58:.2f} {-s * 0.12:.2f} {s * 0.34:.2f} {s * 0.32:.2f} 0 {s * 0.56:.2f} Z"
        )
        veins = (
            f'<path d="{d_shade}" fill="{pal["base"]}" opacity="0.28"/>'
            f'<path d="M 0 {s * 0.50:.2f} Q {-s * 0.04:.2f} 0 0 {-s * 0.44:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.95, s * 0.036):.2f}" opacity="0.62"/>'
            f'<path d="M 0 {s * 0.36:.2f} Q {-s * 0.22:.2f} {-s * 0.04:.2f} {-s * 0.26:.2f} {-s * 0.36:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.75, s * 0.026):.2f}" opacity="0.48"/>'
            f'<path d="M 0 {s * 0.36:.2f} Q {s * 0.22:.2f} {-s * 0.04:.2f} {s * 0.26:.2f} {-s * 0.36:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.75, s * 0.026):.2f}" opacity="0.48"/>'
        )
        rim_arc = (
            f'<path d="M {-s * 0.32:.2f} {-s * 0.36:.2f} Q {-s * 0.06:.2f} {-s * 0.54:.2f} {s * 0.26:.2f} {-s * 0.38:.2f}" '
            f'fill="none" stroke="{pal["rim"]}" stroke-width="{max(1.3, s * 0.052):.2f}" '
            f'stroke-linecap="round" opacity="0.82"/>'
        ) if highlight_rim else ""
    else:
        # Pointed sacred lotus ogive petal with sculptural spine
        d = (
            f"M 0 {s * 0.64:.2f} "
            f"C {-s * 0.45:.2f} {s * 0.28:.2f} {-s * 0.46:.2f} {-s * 0.22:.2f} 0 {-s * 0.66:.2f} "
            f"C {s * 0.46:.2f} {-s * 0.22:.2f} {s * 0.45:.2f} {s * 0.28:.2f} 0 {s * 0.64:.2f} Z"
        )
        d_shade = (
            f"M 0 {s * 0.62:.2f} "
            f"Q {s * 0.05:.2f} 0 0 {-s * 0.62:.2f} "
            f"C {s * 0.42:.2f} {-s * 0.22:.2f} {s * 0.42:.2f} {s * 0.26:.2f} 0 {s * 0.62:.2f} Z"
        )
        veins = (
            f'<path d="{d_shade}" fill="{pal["base"]}" opacity="0.24"/>'
            f'<path d="M 0 {s * 0.54:.2f} Q {s * 0.03:.2f} 0 0 {-s * 0.52:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.95, s * 0.034):.2f}" opacity="0.56"/>'
            f'<path d="M 0 {s * 0.32:.2f} Q {-s * 0.18:.2f} {-s * 0.02:.2f} {-s * 0.16:.2f} {-s * 0.32:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.75, s * 0.024):.2f}" opacity="0.44"/>'
            f'<path d="M 0 {s * 0.32:.2f} Q {s * 0.18:.2f} {-s * 0.02:.2f} {s * 0.16:.2f} {-s * 0.32:.2f}" '
            f'fill="none" stroke="{pal["vein"]}" stroke-width="{max(0.75, s * 0.024):.2f}" opacity="0.44"/>'
        )
        rim_arc = (
            f'<path d="M {-s * 0.20:.2f} {-s * 0.24:.2f} Q {-s * 0.08:.2f} {-s * 0.54:.2f} {s * 0.12:.2f} {-s * 0.36:.2f}" '
            f'fill="none" stroke="{pal["rim"]}" stroke-width="{max(1.25, s * 0.048):.2f}" '
            f'stroke-linecap="round" opacity="0.80"/>'
        ) if highlight_rim else ""

    sw = max(1.3, s * 0.044)
    return (
        f'<path d="{d}" transform="translate(4.0, 6.0)" fill="{SHADOW_WARM}" opacity="0.30"/>'
        f'<path d="{d}" fill="url(#{grad_id})" stroke="{pal["ink"]}" '
        f'stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
        f'{veins}{rim_arc}'
    )


def petal_curtain_wipe_svg(
    w: int = 1280,
    h: int = 720,
    u: float = 0.5,
    kind: str = "marigold",
    count: int = 42,
    seed: int = 9,
    uid: Optional[str] = None,
) -> str:
    """
    Standalone 2.5D warm-crayon Sakuga Marigold & Lotus Petal Curtain Wipe SVG overlay.

    Generates a lush, gap-free 3-tier depth-layered curtain of sculpted marigold,
    vermilion-saffron, and sacred lotus petals with swirling golden wind ribbons,
    glowing rim highlights, and dancing directional pollen sparks.
    """
    uid = _resolve_uid(uid, "petal_wipe")
    u_c = _clamp(u)
    if u_c <= 0.001 or u_c >= 0.999:
        return _wrap_svg(w, h, [], [], uid)

    kind_norm = kind.lower().strip()
    if kind_norm not in ("marigold", "lotus", "mixed"):
        kind_norm = "marigold"

    g_mar = _id(uid, "mar_grad")
    g_lot = _id(uid, "lot_grad")
    g_ver = _id(uid, "ver_grad")
    g_veil = _id(uid, "veil_grad")
    g_wind = _id(uid, "wind_grad")

    pal_m = _PETAL_PALETTES["marigold"]
    pal_l = _PETAL_PALETTES["lotus"]
    pal_v = _PETAL_PALETTES["vermilion"]
    veil_col = pal_l["veil"] if kind_norm == "lotus" else pal_m["veil"]
    veil_deep = pal_l["veil_deep"] if kind_norm == "lotus" else pal_m["veil_deep"]

    defs = [
        (
            f'<linearGradient id="{g_mar}" x1="15%" y1="0%" x2="85%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal_m["hi"]}"/>'
            f'<stop offset="26%" stop-color="{pal_m["tip"]}"/>'
            f'<stop offset="70%" stop-color="{pal_m["mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal_m["base"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_lot}" x1="15%" y1="0%" x2="85%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal_l["hi"]}"/>'
            f'<stop offset="30%" stop-color="{pal_l["tip"]}"/>'
            f'<stop offset="74%" stop-color="{pal_l["mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal_l["base"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_ver}" x1="15%" y1="0%" x2="85%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal_v["hi"]}"/>'
            f'<stop offset="28%" stop-color="{pal_v["tip"]}"/>'
            f'<stop offset="68%" stop-color="{pal_v["mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal_v["base"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_veil}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{veil_col}" stop-opacity="0.0"/>'
            f'<stop offset="32%" stop-color="{veil_col}" stop-opacity="0.46"/>'
            f'<stop offset="52%" stop-color="{veil_deep}" stop-opacity="0.58"/>'
            f'<stop offset="74%" stop-color="{veil_col}" stop-opacity="0.40"/>'
            f'<stop offset="100%" stop-color="{veil_col}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_wind}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{GOLD_GLINT}" stop-opacity="0.0"/>'
            f'<stop offset="35%" stop-color="{GOLD_GLINT}" stop-opacity="0.88"/>'
            f'<stop offset="70%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.78"/>'
            f'<stop offset="100%" stop-color="{GOLD_GLINT}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
    ]

    body: List[str] = []

    # 1) Rich warm golden-saffron atmospheric ribbon tracing the S-wave core
    veil_half_w = w * 0.21
    left_pts = []
    right_pts = []
    for i in range(17):
        yn = i / 16.0
        yy = yn * h
        cx = _petal_wave_center_x(yn, w, u_c)
        left_pts.append((cx - veil_half_w, yy))
        right_pts.append((cx + veil_half_w, yy))
    poly_pts = left_pts + list(reversed(right_pts))
    pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in poly_pts)
    body.append(f'<polygon points="{pts_str}" fill="url(#{g_veil})"/>')

    # 2) Back swirling sakuga wind ribbons sweeping through the curtain
    rng = random.Random(int(seed) * 97 + 31)
    for wi in range(7):
        yn = (wi + 0.45) / 7.0
        wy = yn * h + rng.uniform(-h * 0.04, h * 0.04)
        wx = _petal_wave_center_x(yn, w, u_c)
        rlen = w * rng.uniform(0.18, 0.30)
        amp_y = h * rng.uniform(0.035, 0.068)
        body.append(
            f'<path d="M {wx - rlen:.1f} {wy + amp_y * 0.6:.1f} '
            f'C {wx - rlen * 0.35:.1f} {wy - amp_y:.1f} '
            f'{wx + rlen * 0.35:.1f} {wy + amp_y:.1f} '
            f'{wx + rlen:.1f} {wy - amp_y * 0.5:.1f}" '
            f'fill="none" stroke="url(#{g_wind})" stroke-width="{max(2.6, h * 0.0055):.2f}" '
            f'stroke-linecap="round" opacity="{rng.uniform(0.50, 0.78):.2f}"/>'
        )

    # 3) Dense 3-tier depth-sorted petals ensuring 100% lush coverage across the S-wave seam
    total_petals = max(48, int(count * 1.45)) + max(36, int(count * 1.15))
    petal_specs: List[Tuple[float, float, float, float, float, str, float, bool]] = []

    for i in range(total_petals):
        # Tier 0 = dense spine seal, Tier 1 = lush overlapping body, Tier 2 = sweeping foreground heroes
        tier = 0 if i < total_petals * 0.42 else (1 if i < total_petals * 0.78 else 2)
        depth = tier + rng.uniform(0.0, 0.99)

        # Stratified vertical coverage with slight top/bottom bleed so zero gaps appear at borders
        yn = ((i + rng.uniform(0.10, 0.90)) / total_petals) % 1.0
        y_pos = yn * (h * 1.18) - h * 0.09

        if tier == 0:
            x_off = rng.gauss(0.0, w * 0.038)
        elif tier == 1:
            x_off = rng.gauss(0.0, w * 0.088)
        else:
            x_off = rng.gauss(0.0, w * 0.155)
        x_off = max(-w * 0.28, min(w * 0.28, x_off))
        wave_x = _petal_wave_center_x(_clamp(y_pos / max(1, h)), w, u_c)
        x_pos = wave_x + x_off

        flutter_y = math.sin(u_c * 9.5 + i * 1.65) * (h * 0.022)
        y_pos += flutter_y

        base_sz = h * (0.092 if tier == 0 else (0.112 if tier == 1 else 0.140))
        sz = base_sz * rng.uniform(0.82, 1.32)

        rot = rng.uniform(-180.0, 180.0) + u_c * rng.uniform(-165.0, 165.0)
        squash = rng.uniform(0.64, 1.0)

        if kind_norm == "mixed":
            mod = i % 5
            p_kind = "marigold" if mod in (0, 1) else ("lotus" if mod in (2, 3) else "vermilion")
        elif kind_norm == "marigold":
            p_kind = "vermilion" if (i % 5 == 0) else ("lotus" if (i % 9 == 0) else "marigold")
        else:
            p_kind = "marigold" if (i % 8 == 0) else "lotus"

        petal_specs.append((depth, x_pos, y_pos, sz, rot, p_kind, squash, tier >= 1))

    petal_specs.sort(key=lambda item: item[0])

    for depth, px, py, sz, rot, p_kind, squash, has_rim in petal_specs:
        if px < -sz * 1.8 or px > w + sz * 1.8:
            continue
        if p_kind == "marigold":
            gid, pal = g_mar, pal_m
        elif p_kind == "vermilion":
            gid, pal = g_ver, pal_v
        else:
            gid, pal = g_lot, pal_l
        op = 0.90 if depth < 1.0 else (0.96 if depth < 2.0 else 0.99)
        petal_inner = _render_single_petal_svg(p_kind, sz, gid, pal, highlight_rim=has_rim)
        body.append(
            f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f}) scale(1.0,{squash:.2f})" '
            f'opacity="{op:.3f}">{petal_inner}</g>'
        )

    # 4) Foreground curling wind highlight arcs & glowing directional pollen/ember sparks
    for wi in range(4):
        yn = (wi + 0.35) / 4.0
        wy = yn * h + rng.uniform(-h * 0.04, h * 0.04)
        wx = _petal_wave_center_x(yn, w, u_c) + rng.uniform(-w * 0.04, w * 0.06)
        rlen = w * rng.uniform(0.14, 0.22)
        body.append(
            f'<path d="M {wx - rlen:.1f} {wy + 16:.1f} '
            f'C {wx - rlen * 0.2:.1f} {wy - 26:.1f} {wx + rlen * 0.3:.1f} {wy + 20:.1f} '
            f'{wx + rlen:.1f} {wy - 14:.1f}" '
            f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{max(2.0, h * 0.0042):.2f}" '
            f'stroke-linecap="round" opacity="0.72"/>'
        )

    pollen_col = pal_l["pollen"] if kind_norm == "lotus" else pal_m["pollen"]
    for pi in range(34):
        yn = rng.uniform(0.02, 0.98)
        px = _petal_wave_center_x(yn, w, u_c) + rng.uniform(-w * 0.24, w * 0.24)
        py = yn * h + math.cos(u_c * 8.5 + pi) * 14.0
        if pi % 3 == 0:
            body.append(
                _ember_spark_svg(
                    px, py,
                    length=rng.uniform(10.0, 22.0),
                    width=rng.uniform(3.2, 6.2),
                    angle_deg=rng.uniform(-22.0, 18.0),
                    fill_outer=GOLD_BRIGHT if kind_norm != "lotus" else LOTUS_LIGHT,
                    fill_core=GOLD_GLINT,
                    ink_col=pal_m["ink"],
                    opacity=rng.uniform(0.65, 0.95),
                )
            )
        else:
            pr = rng.uniform(2.2, 5.4)
            body.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" '
                f'fill="{pollen_col}" opacity="{rng.uniform(0.60, 0.94):.2f}"/>'
            )

    return _wrap_svg(w, h, defs, body, uid)


def composite_petal_curtain_wipe(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    kind: str = "marigold",
    count: int = 42,
    seed: int = 9,
    uid: Optional[str] = None,
) -> Image.Image:
    """
    True dual-frame PIL compositor for the Marigold & Lotus Petal Curtain Wipe.

    Smoothly wipes ``img_out`` -> ``img_in`` along the organic S-wave center right
    behind the dense 2.5D petal curtain, then composites the layered petals on top.
    """
    out_rgba, in_rgba, w, h = _normalize_frames(img_out, img_in)
    u_c = _clamp(u)
    if u_c <= 0.0:
        return out_rgba.copy()
    if u_c >= 1.0:
        return in_rgba.copy()

    p = _petal_wave_progress(u_c)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    wave_x = (p * 1.56 - 0.28) * w + 0.082 * w * np.sin(2.0 * np.pi * yy + p * 3.1)
    feather = max(12.0, w * 0.085)
    alpha_in = np.clip((wave_x - xx) / feather + 0.5, 0.0, 1.0)
    alpha_in = alpha_in * alpha_in * (3.0 - 2.0 * alpha_in)

    base = _blend_with_alpha_mask(out_rgba, in_rgba, alpha_in)
    overlay_svg = petal_curtain_wipe_svg(
        w=w, h=h, u=u_c, kind=kind, count=count, seed=seed, uid=uid
    )
    overlay_img = _svg_to_pil(overlay_svg, w, h)
    return Image.alpha_composite(base, overlay_img)


# ===========================================================================
# 3. CRAYON CLOUD / MIST PARTING (Volumetric Billowing Celestial Clouds)
# ===========================================================================
_CLOUD_TONES: Dict[str, Dict[str, str]] = {
    "saffron_dawn": {
        "mist_bg": "#f6e2c0",
        "top_hi": WARM_CREAM,
        "rim_glow": GOLD_GLINT,
        "body_mid": "#f8e4bc",
        "body_low": "#efc07a",
        "underside": "#cf8242",
        "deep_fold": "#a85c2c",
        "rim": GOLD_BRIGHT,
        "ink": INK_EARTH,
        "shadow": "#7a492a",
        "mote": GOLD_GLINT,
        "ray": GOLD_GLINT,
    },
    "kailash_twilight": {
        "mist_bg": "#cfc2dc",
        "top_hi": "#ebe2f2",
        "rim_glow": GOLD_GLINT,
        "body_mid": "#c2b2d4",
        "body_low": "#8d7aa8",
        "underside": SHADOW_PLUM,
        "deep_fold": "#423056",
        "rim": GOLD_BRIGHT,
        "ink": INK_INDIGO,
        "shadow": INK_PLUM,
        "mote": GOLD_GLINT,
        "ray": PARCHMENT_IVORY,
    },
    "parchment_mist": {
        "mist_bg": PARCHMENT_AGED,
        "top_hi": WARM_CREAM,
        "rim_glow": BUTTER_CREAM,
        "body_mid": PARCHMENT_MAIN,
        "body_low": "#dfc99e",
        "underside": "#b89662",
        "deep_fold": "#8e6c3f",
        "rim": PARCHMENT_IVORY,
        "ink": INK_EARTH,
        "shadow": "#7a5b3c",
        "mote": BUTTER_CREAM,
        "ray": BUTTER_CREAM,
    },
}


def _billowing_cloud_bank_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pal: Dict[str, str],
    seed_idx: int,
    side_sign: float,
    opacity: float = 1.0,
) -> str:
    """
    Render a unified volumetric billowing anime / Rajput celestial cloud mass.

    Uses a seamless two-pass union silhouette (zero internal soap-bubble circle
    lines!) with multi-tier cel-shaded cumulus domes, rich warm underside folds,
    glowing sunlit rim highlights along the parting edge, and folk-art spiral curls.
    """
    rng = random.Random(seed_idx * 131 + 19)

    # Organic billowing cumulus lobes arranged as a grand directional cloud bank
    lobes: List[Tuple[float, float, float]] = [
        (-0.68, 0.16, 0.44),
        (-0.44, -0.24, 0.50),
        (-0.08, -0.38, 0.56),
        (0.32, -0.28, 0.50),
        (0.66, -0.02, 0.46),
        (0.56, 0.30, 0.44),
        (0.18, 0.40, 0.48),
        (-0.28, 0.36, 0.46),
        (0.0, 0.04, 0.54),
    ]
    base_r = min(rx, ry)
    ink_w = max(3.6, base_r * 0.024)

    parts: List[str] = [f'<g opacity="{opacity:.3f}">']

    # 1) Soft warm volumetric cast shadow behind the cloud bank
    sh_dx = -side_sign * 9.0
    sh_dy = 13.0
    parts.append(
        "".join(
            f'<circle cx="{cx + lx * rx + sh_dx:.1f}" cy="{cy + ly * ry + sh_dy:.1f}" '
            f'r="{lr * base_r * 1.04:.1f}" fill="{pal["shadow"]}" opacity="0.24"/>'
            for lx, ly, lr in lobes
        )
    )

    # 2) Unified outer warm-ink hand-drawn silhouette (single seamless contour!)
    parts.append(
        "".join(
            f'<circle cx="{cx + lx * rx:.1f}" cy="{cy + ly * ry:.1f}" '
            f'r="{lr * base_r + ink_w:.1f}" fill="{pal["ink"]}"/>'
            for lx, ly, lr in lobes
        )
    )

    # 3) Deep underside base fill (fills entire unified cloud mass cleanly)
    parts.append(
        "".join(
            f'<circle cx="{cx + lx * rx:.1f}" cy="{cy + ly * ry:.1f}" '
            f'r="{lr * base_r:.1f}" fill="{pal["underside"]}"/>'
            for lx, ly, lr in lobes
        )
    )

    # 4) Warm lower-mid saffron cel layer (shifted slightly upward toward sunlight)
    parts.append(
        "".join(
            f'<circle cx="{cx + lx * rx - side_sign * base_r * 0.02:.1f}" '
            f'cy="{cy + ly * ry - base_r * 0.06:.1f}" '
            f'r="{lr * base_r * 0.94:.1f}" fill="{pal["body_low"]}"/>'
            for lx, ly, lr in lobes
        )
    )

    # 5) Main sunlit warm-cream cumulus body (shifted further up & toward parting light)
    parts.append(
        "".join(
            f'<circle cx="{cx + lx * rx - side_sign * base_r * 0.05:.1f}" '
            f'cy="{cy + ly * ry - base_r * 0.13:.1f}" '
            f'r="{lr * base_r * 0.85:.1f}" fill="{pal["body_mid"]}"/>'
            for lx, ly, lr in lobes[:7]
        )
    )

    # 6) Soft sunlit crown cap across upper cumulus domes (unified painterly highlight)
    parts.append(
        "".join(
            f'<ellipse cx="{cx + lx * rx - side_sign * base_r * 0.05:.1f}" '
            f'cy="{cy + ly * ry - base_r * 0.17:.1f}" '
            f'rx="{lr * base_r * 0.78:.1f}" ry="{lr * base_r * 0.56:.1f}" '
            f'fill="{pal["top_hi"]}" opacity="0.58"/>'
            for lx, ly, lr in lobes[1:5]
        )
    )

    # 7) Internal sculptural cumulus fold shadow arcs (gives painterly Ghibli/anime depth)
    for lx, ly, lr in ((-0.32, 0.22, 0.34), (0.24, 0.26, 0.36), (-0.02, 0.06, 0.30)):
        fx = cx + lx * rx
        fy = cy + ly * ry
        fr = lr * base_r
        parts.append(
            f'<path d="M {fx - fr * 0.85:.1f} {fy:.1f} '
            f'Q {fx:.1f} {fy + fr * 0.55:.1f} {fx + fr * 0.85:.1f} {fy - fr * 0.05:.1f}" '
            f'fill="none" stroke="{pal["deep_fold"]}" stroke-width="{max(2.2, base_r * 0.022):.1f}" '
            f'stroke-linecap="round" opacity="0.34"/>'
        )

    # 8) Glowing golden rim highlights tracing the sunlit upper & inner parting crests
    for lx, ly, lr in lobes[1:5]:
        hx = cx + lx * rx - side_sign * lr * base_r * 0.14
        hy = cy + ly * ry - lr * base_r * 0.56
        hr = lr * base_r * 0.54
        parts.append(
            f'<path d="M {hx - hr:.1f} {hy + hr * 0.34:.1f} '
            f'Q {hx:.1f} {hy - hr * 0.30:.1f} {hx + hr:.1f} {hy + hr * 0.28:.1f}" '
            f'fill="none" stroke="{pal["rim_glow"]}" stroke-width="{max(3.2, base_r * 0.030):.1f}" '
            f'stroke-linecap="round" opacity="0.88"/>'
        )

    # 9) Indian Rajput miniature / folk-art spiral cloud-scrolls (megha motifs)
    for ci, (lx, ly) in enumerate(((-0.34, 0.05), (0.28, 0.02))):
        sx = cx + lx * rx
        sy = cy + ly * ry
        sr = base_r * rng.uniform(0.15, 0.21)
        sgn = -1.0 if ci == 0 else 1.0
        curl_d = (
            f"M {sx - sgn * sr * 1.12:.1f} {sy + sr * 0.36:.1f} "
            f"C {sx - sgn * sr * 0.22:.1f} {sy - sr * 0.92:.1f} "
            f"{sx + sgn * sr * 0.96:.1f} {sy - sr * 0.26:.1f} "
            f"{sx + sgn * sr * 0.36:.1f} {sy + sr * 0.46:.1f} "
            f"C {sx - sgn * sr * 0.16:.1f} {sy + sr * 0.66:.1f} "
            f"{sx - sgn * sr * 0.28:.1f} {sy + sr * 0.10:.1f} "
            f"{sx + sgn * sr * 0.08:.1f} {sy + sr * 0.05:.1f}"
        )
        parts.append(
            f'<path d="{curl_d}" fill="none" stroke="{pal["rim_glow"]}" '
            f'stroke-width="{max(2.6, base_r * 0.022):.2f}" stroke-linecap="round" opacity="0.62"/>'
        )
        parts.append(
            f'<path d="{curl_d}" fill="none" stroke="{pal["ink"]}" '
            f'stroke-width="{max(1.8, base_r * 0.014):.2f}" stroke-linecap="round" opacity="0.52"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def cloud_mist_wipe_svg(
    w: int = 1280,
    h: int = 720,
    u: float = 0.5,
    tone: str = "saffron_dawn",
    uid: Optional[str] = None,
) -> str:
    """
    Standalone 2.5D Shin-chan / Indian folk-art Volumetric Cloud & Mist Parting SVG.

    Billowing cel-shaded celestial clouds surge inward from the frame edges,
    seal cleanly across the swap point, and dynamically part outward with
    glowing golden rim highlights, divine light rays, and drifting mist wisps.
    """
    uid = _resolve_uid(uid, "cloud_wipe")
    u_c = _clamp(u)
    if u_c <= 0.001 or u_c >= 0.999:
        return _wrap_svg(w, h, [], [], uid)

    pal = _CLOUD_TONES.get(tone, _CLOUD_TONES["saffron_dawn"])

    # Snap-eased billowing envelope: rushes in smoothly, peaks briefly around 0.40..0.48,
    # then parts dramatically across 0.48..1.0 so mid-frame reveals luminous parting drama.
    if u_c <= 0.44:
        cover = _sakuga_snap_ease(u_c / 0.44)
        part_open = 0.0
    else:
        part_open = _sakuga_snap_ease((u_c - 0.44) / 0.56)
        cover = 1.0 - part_open

    g_mist = _id(uid, "mist_grad")
    g_ray = _id(uid, "ray_grad")

    defs = [
        (
            f'<radialGradient id="{g_mist}" cx="50%" cy="50%" r="65%">'
            f'<stop offset="0%" stop-color="{pal["top_hi"]}" stop-opacity="0.94"/>'
            f'<stop offset="56%" stop-color="{pal["mist_bg"]}" stop-opacity="0.82"/>'
            f'<stop offset="100%" stop-color="{pal["body_low"]}" stop-opacity="0.0"/>'
            f'</radialGradient>'
        ),
        (
            f'<linearGradient id="{g_ray}" x1="50%" y1="0%" x2="50%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["ray"]}" stop-opacity="0.65"/>'
            f'<stop offset="65%" stop-color="{pal["rim"]}" stop-opacity="0.28"/>'
            f'<stop offset="100%" stop-color="{pal["ray"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
    ]

    body: List[str] = []

    # 1) Golden divine sunbeams peeking through the parting cloud gap
    ray_op = math.sin(math.pi * _clamp(u_c)) * (0.45 + 0.55 * (1.0 - cover * 0.5))
    if ray_op > 0.02:
        for ri, ang in enumerate((-28.0, -10.0, 8.0, 26.0)):
            rw = w * (0.09 if ri % 2 == 0 else 0.06)
            body.append(
                f'<g transform="translate({w * 0.5:.1f},{-h * 0.08:.1f}) rotate({ang:.1f})" '
                f'opacity="{ray_op * 0.52:.3f}">'
                f'<polygon points="{-rw * 0.35:.1f},0 {rw * 0.35:.1f},0 '
                f'{rw * 1.45:.1f},{h * 1.25:.1f} {-rw * 1.45:.1f},{h * 1.25:.1f}" '
                f'fill="url(#{g_ray})"/>'
                f'</g>'
            )

    # 2) Warm atmospheric mist veil sealing the core during peak cover
    veil_op = _clamp((cover - 0.30) / 0.60, 0.0, 1.0)
    if veil_op > 0.01:
        body.append(
            f'<rect x="0" y="0" width="{w}" height="{h}" '
            f'fill="url(#{g_mist})" opacity="{veil_op * 0.90:.3f}"/>'
        )

    # 3) Choreographed billowing cloud banks parting dramatically left/right/top/bottom
    # (home_x, home_y, out_x, out_y, rx_norm, ry_norm, side_sign, tier)
    banks = [
        # Back enveloping banks
        (0.18, 0.22, -0.52, -0.20, 0.44, 0.36, -1.0, 0),
        (0.82, 0.24, 1.52, -0.18, 0.44, 0.36, +1.0, 0),
        (0.20, 0.80, -0.54, 1.22, 0.46, 0.38, -1.0, 0),
        (0.80, 0.78, 1.54, 1.20, 0.46, 0.38, +1.0, 0),
        # Mid parting curtains (interlock at peak, open a dramatic diagonal-central vista)
        (0.30, 0.48, -0.46, 0.42, 0.42, 0.36, -1.0, 1),
        (0.70, 0.52, 1.46, 0.58, 0.42, 0.36, +1.0, 1),
        (0.50, 0.14, 0.48, -0.48, 0.44, 0.32, -1.0, 1),
        (0.50, 0.86, 0.52, 1.48, 0.46, 0.32, +1.0, 1),
        # Foreground hero billowing puffs with bright golden rim highlights
        (0.22, 0.62, -0.50, 0.76, 0.35, 0.29, -1.0, 2),
        (0.78, 0.38, 1.50, 0.24, 0.35, 0.29, +1.0, 2),
    ]

    for idx, (hx, hy, ox, oy, rxn, ryn, sgn, tier) in enumerate(banks):
        # Slight buoyant upward drift as clouds part
        lift = -0.04 * part_open if idx % 2 == 0 else 0.03 * part_open
        cx = (ox + (hx - ox) * cover) * w
        cy = (oy + (hy - oy) * cover + lift) * h
        scale_pulse = 0.86 + 0.20 * cover
        rx = rxn * w * scale_pulse
        ry = ryn * h * scale_pulse
        op = _clamp(cover * 1.55, 0.0, 1.0) * (0.92 if tier == 0 else (0.97 if tier == 1 else 1.0))
        body.append(
            _billowing_cloud_bank_svg(
                cx, cy, rx, ry, pal, seed_idx=idx + 1, side_sign=sgn, opacity=op
            )
        )

    # 4) Swirling sunlit mist ribbons & floating golden dust motes
    rng = random.Random(407)
    mote_op = _clamp(cover * 1.35, 0.0, 1.0)
    for wi in range(5):
        wy = (0.18 + wi * 0.16) * h
        wx = w * 0.5 + (wi - 2) * w * 0.12 * (1.0 + part_open)
        rlen = w * 0.18
        body.append(
            f'<path d="M {wx - rlen:.1f} {wy + 12:.1f} '
            f'Q {wx:.1f} {wy - 20:.1f} {wx + rlen:.1f} {wy + 8:.1f}" '
            f'fill="none" stroke="{pal["rim_glow"]}" stroke-width="{max(2.0, h * 0.004):.1f}" '
            f'stroke-linecap="round" opacity="{mote_op * 0.45:.2f}"/>'
        )

    for mi in range(26):
        mx = rng.uniform(0.06, 0.94) * w + (u_c - 0.5) * w * rng.uniform(-0.14, 0.14)
        my = rng.uniform(0.08, 0.92) * h - u_c * h * rng.uniform(0.02, 0.09)
        mr = rng.uniform(2.2, 5.6)
        body.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
            f'fill="{pal["mote"]}" opacity="{mote_op * rng.uniform(0.50, 0.92):.2f}"/>'
        )

    return _wrap_svg(w, h, defs, body, uid)


def composite_cloud_mist_wipe(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    tone: str = "saffron_dawn",
    uid: Optional[str] = None,
) -> Image.Image:
    """
    True dual-frame PIL compositor for the Crayon Cloud / Mist Parting transition.

    Smoothly swaps ``img_out`` -> ``img_in`` underneath the dense cloud wall
    around peak cover while layering the volumetric billowing clouds on top.
    """
    out_rgba, in_rgba, w, h = _normalize_frames(img_out, img_in)
    u_c = _clamp(u)
    if u_c <= 0.0:
        return out_rgba.copy()
    if u_c >= 1.0:
        return in_rgba.copy()

    # Crossfade cleanly hidden during peak volumetric cloud cover (u in 0.36..0.52)
    mix = _smoothstep(0.36, 0.52, u_c)
    if mix <= 0.0:
        base = out_rgba.copy()
    elif mix >= 1.0:
        base = in_rgba.copy()
    else:
        base = Image.blend(out_rgba, in_rgba, mix)

    overlay_svg = cloud_mist_wipe_svg(w=w, h=h, u=u_c, tone=tone, uid=uid)
    overlay_img = _svg_to_pil(overlay_svg, w, h)
    return Image.alpha_composite(base, overlay_img)


# ===========================================================================
# 4. CALLIGRAPHY / CRAYON INK-BRUSH SWEEP
# ===========================================================================
_INK_BRUSH_TONES: Dict[str, Dict[str, str]] = {
    "ink_indigo": {
        "ink_main": INK_INDIGO,
        "ink_deep": INK_PLUM,
        "ink_mid": "#3c2e60",
        "ember_edge": EMBER_ORANGE,
        "gold_edge": GOLD_TEMPLE,
        "gold_hi": GOLD_GLINT,
        "shadow": INK_DEEP,
        "splatter": GOLD_BRIGHT,
    },
    "vermilion_gold": {
        "ink_main": VERMILION_INK,
        "ink_deep": VERMILION_DEEP,
        "ink_mid": CRIMSON_SILK,
        "ember_edge": SAFFRON_WARM,
        "gold_edge": GOLD_TEMPLE,
        "gold_hi": GOLD_GLINT,
        "shadow": INK_SEPIA,
        "splatter": GOLD_BRIGHT,
    },
}

# 5 overlapping staggered brush bands: (y_center_norm, stagger_start, tilt_deg, width_mult)
_BRUSH_BANDS: Tuple[Tuple[float, float, float, float], ...] = (
    (0.08, 0.00, -2.2, 1.08),
    (0.29, 0.09, +1.8, 1.12),
    (0.50, 0.03, -1.6, 1.16),
    (0.71, 0.12, +2.1, 1.12),
    (0.92, 0.06, -1.9, 1.08),
)


def _brush_band_front_x(w: int, u: float, stagger: float) -> Tuple[float, float, float]:
    """Return (u_local, head_x, tail_x) for a staggered calligraphy brush stroke."""
    max_stag = 0.14
    u_loc = _clamp((u - stagger) / (1.0 - max_stag), 0.0, 1.0)
    e = _sakuga_snap_ease(u_loc)
    stroke_len = w * 0.58
    head_x = -0.04 * w + e * (w * 1.68)
    tail_x = head_x - stroke_len
    return u_loc, head_x, tail_x


def ink_brush_wipe_svg(
    w: int = 1280,
    h: int = 720,
    u: float = 0.5,
    tone: str = "ink_indigo",
    uid: Optional[str] = None,
) -> str:
    """
    Standalone 2.5D Sakuga Calligraphy / Crayon Ink-Brush Sweep SVG overlay.

    Renders 5 overlapping broad, tapered hand-drawn dry-brush ink strokes
    with glowing antique-gold & saffron-ember gilded edges, split bristle tails,
    and swirling directional ember/gold sparks flung ahead of each brush head.
    """
    uid = _resolve_uid(uid, "ink_wipe")
    u_c = _clamp(u)
    if u_c <= 0.001 or u_c >= 0.999:
        return _wrap_svg(w, h, [], [], uid)

    pal = _INK_BRUSH_TONES.get(tone, _INK_BRUSH_TONES["ink_indigo"])
    g_ink = _id(uid, "ink_grad")
    g_gold = _id(uid, "gold_dry")

    defs = [
        (
            f'<linearGradient id="{g_ink}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{pal["ink_deep"]}" stop-opacity="0.0"/>'
            f'<stop offset="14%" stop-color="{pal["ink_mid"]}" stop-opacity="0.90"/>'
            f'<stop offset="52%" stop-color="{pal["ink_main"]}" stop-opacity="0.98"/>'
            f'<stop offset="88%" stop-color="{pal["ink_deep"]}" stop-opacity="0.96"/>'
            f'<stop offset="100%" stop-color="{pal["ink_deep"]}" stop-opacity="0.84"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_gold}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{pal["ember_edge"]}" stop-opacity="0.0"/>'
            f'<stop offset="22%" stop-color="{pal["ember_edge"]}" stop-opacity="0.88"/>'
            f'<stop offset="62%" stop-color="{pal["gold_hi"]}" stop-opacity="0.98"/>'
            f'<stop offset="100%" stop-color="{pal["gold_edge"]}" stop-opacity="0.0"/>'
            f'</linearGradient>'
        ),
    ]

    body: List[str] = []
    band_base_h = h * 0.258

    for idx, (yn, stagger, tilt, w_mult) in enumerate(_BRUSH_BANDS):
        _u_loc, head_x, tail_x = _brush_band_front_x(w, u_c, stagger)
        if head_x < -w * 0.1 or tail_x > w * 1.1:
            continue

        rng = random.Random(idx * 257 + 71)
        cy = yn * h
        bh = band_base_h * w_mult
        half_h = bh * 0.5
        mid_x = 0.5 * (tail_x + head_x)
        slen = head_x - tail_x

        body.append(f'<g transform="rotate({tilt:.2f} {mid_x:.1f} {cy:.1f})">')

        top_pts: List[Tuple[float, float]] = []
        bot_pts: List[Tuple[float, float]] = []
        steps = 16
        for s in range(steps + 1):
            frac = s / steps
            px = tail_x + frac * slen
            if frac < 0.22:
                env = (frac / 0.22) ** 0.70
            elif frac > 0.86:
                env = max(0.08, math.cos(((frac - 0.86) / 0.14) * (math.pi * 0.48)))
            else:
                env = 1.0 + 0.09 * math.sin(frac * math.pi * 3.0 + idx)
            wob_t = rng.uniform(-half_h * 0.13, half_h * 0.13)
            wob_b = rng.uniform(-half_h * 0.13, half_h * 0.13)
            top_pts.append((px, cy - half_h * env + wob_t))
            bot_pts.append((px, cy + half_h * env + wob_b))

        poly = top_pts + list(reversed(bot_pts))
        d_main = _wobbly_polyline_path(poly, rng, amp=1.5, closed=True)

        # Deep warm cast shadow beneath brush stroke
        body.append(
            f'<path d="{d_main}" transform="translate(0, 8)" '
            f'fill="{pal["shadow"]}" opacity="0.32"/>'
        )
        # Main opaque calligraphy stroke
        body.append(f'<path d="{d_main}" fill="url(#{g_ink})"/>')

        # Tapered calligraphic dry-brush bristles extending ahead of the brush head
        for _li in range(5):
            ly = cy + rng.uniform(-half_h * 0.72, half_h * 0.72)
            lx0 = head_x - slen * rng.uniform(0.04, 0.15)
            lx1 = head_x + rng.uniform(w * 0.03, w * 0.11)
            lw = rng.uniform(2.0, 5.4)
            body.append(
                f'<path d="M {lx0:.1f} {ly:.1f} '
                f'Q {(lx0 + lx1) * 0.5:.1f} {ly + rng.uniform(-4.5, 4.5):.1f} '
                f'{lx1:.1f} {ly + rng.uniform(-2.0, 2.0):.1f}" '
                f'fill="none" stroke="{pal["ink_deep"]}" stroke-width="{lw:.1f}" '
                f'stroke-linecap="round" opacity="{rng.uniform(0.64, 0.92):.2f}"/>'
            )

        # Dry-brush split bristle streaks trailing off the tail
        for _bi in range(8):
            by = cy + rng.uniform(-half_h * 0.85, half_h * 0.85)
            bx0 = tail_x - rng.uniform(w * 0.03, w * 0.17)
            bx1 = tail_x + rng.uniform(slen * 0.25, slen * 0.74)
            bw = rng.uniform(2.2, 6.8)
            body.append(
                f'<path d="M {bx0:.1f} {by:.1f} '
                f'Q {(bx0 + bx1) * 0.5:.1f} {by + rng.uniform(-6.0, 6.0):.1f} '
                f'{bx1:.1f} {by + rng.uniform(-3.0, 3.0):.1f}" '
                f'fill="none" stroke="{pal["ink_main"]}" stroke-width="{bw:.1f}" '
                f'stroke-linecap="round" opacity="{rng.uniform(0.56, 0.90):.2f}"/>'
            )

        # Glowing antique-gold & ember gilded edges along top and bottom borders
        d_top_gold = _wobbly_polyline_path(top_pts[1:-1], rng, amp=1.6, closed=False)
        d_bot_gold = _wobbly_polyline_path(bot_pts[1:-1], rng, amp=1.6, closed=False)
        body.append(
            f'<path d="{d_top_gold}" fill="none" stroke="url(#{g_gold})" '
            f'stroke-width="{max(4.2, bh * 0.062):.1f}" stroke-linecap="round" opacity="0.95"/>'
        )
        body.append(
            f'<path d="{d_bot_gold}" fill="none" stroke="url(#{g_gold})" '
            f'stroke-width="{max(3.2, bh * 0.048):.1f}" stroke-linecap="round" opacity="0.88"/>'
        )

        # Inner gilded dry-brush tooth streaks
        for _gi in range(5):
            gy = cy + rng.uniform(-half_h * 0.68, half_h * 0.68)
            gx0 = tail_x + slen * rng.uniform(0.16, 0.45)
            gx1 = tail_x + slen * rng.uniform(0.70, 0.96)
            body.append(
                f'<path d="M {gx0:.1f} {gy:.1f} L {gx1:.1f} {gy + rng.uniform(-3.5, 3.5):.1f}" '
                f'fill="none" stroke="{pal["gold_hi"]}" stroke-width="{rng.uniform(1.4, 3.4):.1f}" '
                f'stroke-linecap="round" opacity="{rng.uniform(0.48, 0.84):.2f}"/>'
            )

        # Directional golden ember sparks & organic ink droplets flung ahead of the brush head
        for si in range(8):
            sx = head_x + rng.uniform(-slen * 0.14, w * 0.09)
            sy = cy + rng.uniform(-half_h * 1.08, half_h * 1.08)
            if si % 2 == 0:
                body.append(
                    _ember_spark_svg(
                        sx, sy,
                        length=rng.uniform(12.0, 26.0),
                        width=rng.uniform(3.4, 7.2),
                        angle_deg=rng.uniform(-16.0, 16.0),
                        fill_outer=pal["splatter"],
                        fill_core=pal["gold_hi"],
                        ink_col=pal["ink_deep"],
                        opacity=rng.uniform(0.68, 0.96),
                    )
                )
            else:
                sr = rng.uniform(2.4, 6.2)
                body.append(
                    f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{sr * 1.45:.1f}" ry="{sr * 0.78:.1f}" '
                    f'fill="{pal["ink_main"]}" opacity="{rng.uniform(0.62, 0.92):.2f}"/>'
                )

        body.append("</g>")

    return _wrap_svg(w, h, defs, body, uid)


def composite_ink_brush_wipe(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    tone: str = "ink_indigo",
    uid: Optional[str] = None,
) -> Image.Image:
    """
    True dual-frame PIL compositor for the Calligraphy / Crayon Ink-Brush Sweep.

    Switches ``img_out`` -> ``img_in`` behind each of the 5 staggered sweeping
    brush fronts, then composites the dry-brush ink & antique-gold strokes on top.
    """
    out_rgba, in_rgba, w, h = _normalize_frames(img_out, img_in)
    u_c = _clamp(u)
    if u_c <= 0.0:
        return out_rgba.copy()
    if u_c >= 1.0:
        return in_rgba.copy()

    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    alpha_in = np.zeros((h, w), dtype=np.float32)

    band_h = h * 0.258
    feather_x = max(14.0, w * 0.07)
    feather_y = max(8.0, h * 0.03)

    for _idx, (yn, stagger, tilt, w_mult) in enumerate(_BRUSH_BANDS):
        _u_loc, head_x, tail_x = _brush_band_front_x(w, u_c, stagger)
        switch_x = tail_x + 0.62 * (head_x - tail_x)
        cy = yn * h
        half_h = (band_h * w_mult) * 0.56

        rad = math.radians(tilt)
        y_tilted = cy + (xx - w * 0.5) * math.tan(rad)
        band_y_mask = np.clip((half_h - np.abs(yy - y_tilted)) / feather_y + 0.5, 0.0, 1.0)
        band_x_mask = np.clip((switch_x - xx) / feather_x + 0.5, 0.0, 1.0)
        band_reveal = band_y_mask * band_x_mask
        alpha_in = np.maximum(alpha_in, band_reveal)

    alpha_in = alpha_in * alpha_in * (3.0 - 2.0 * alpha_in)
    base = _blend_with_alpha_mask(out_rgba, in_rgba, alpha_in)

    overlay_svg = ink_brush_wipe_svg(w=w, h=h, u=u_c, tone=tone, uid=uid)
    overlay_img = _svg_to_pil(overlay_svg, w, h)
    return Image.alpha_composite(base, overlay_img)


# ===========================================================================
# 5. 12-PETAL SACRED LOTUS IRIS BLOOM (3-Tier Sculpted Temple Mandala)
# ===========================================================================
_LOTUS_IRIS_TONES: Dict[str, Dict[str, str]] = {
    "saffron_gold": {
        "halo_hi": SAFFRON_WARM,
        "halo_mid": CRIMSON_SILK,
        "halo_deep": VERMILION_DEEP,
        "outer_hi": GOLD_GLINT,
        "outer_mid": SAFFRON_WARM,
        "outer_deep": MARIGOLD_DEEP,
        "inner_hi": WARM_CREAM,
        "inner_mid": GOLD_BRIGHT,
        "inner_deep": GOLD_OCHRE,
        "parchment": PARCHMENT_IVORY,
        "ring_gold": GOLD_BRIGHT,
        "aura": GOLD_GLINT,
        "ink": INK_INDIGO,
        "shadow": SHADOW_WARM,
    },
    "lotus_rose": {
        "halo_hi": DUSK_CORAL,
        "halo_mid": VERMILION_INK,
        "halo_deep": VERMILION_DEEP,
        "outer_hi": PARCHMENT_IVORY,
        "outer_mid": LOTUS_MAIN,
        "outer_deep": LOTUS_DEEP,
        "inner_hi": WARM_CREAM,
        "inner_mid": LOTUS_LIGHT,
        "inner_deep": LOTUS_MAIN,
        "parchment": PARCHMENT_IVORY,
        "ring_gold": GOLD_TEMPLE,
        "aura": LOTUS_LIGHT,
        "ink": INK_INDIGO,
        "shadow": SHADOW_PLUM,
    },
    "indigo_gold": {
        "halo_hi": GOLD_TEMPLE,
        "halo_mid": ROYAL_INDIGO,
        "halo_deep": INK_PLUM,
        "outer_hi": GOLD_BRIGHT,
        "outer_mid": ROYAL_INDIGO,
        "outer_deep": INK_INDIGO,
        "inner_hi": GOLD_GLINT,
        "inner_mid": GOLD_TEMPLE,
        "inner_deep": GOLD_BURNISHED,
        "parchment": PARCHMENT_MAIN,
        "ring_gold": GOLD_BRIGHT,
        "aura": GOLD_GLINT,
        "ink": INK_PLUM,
        "shadow": INK_PLUM,
    },
}


def _lotus_iris_params(w: int, h: int, u: float, petals: int) -> Dict[str, float]:
    u_c = _clamp(u)
    n_petals = max(6, int(petals))
    cx, cy = w * 0.5, h * 0.5
    r_max = math.hypot(cx, cy)
    # Calibrated radial snap curve: blooms gracefully through center at u=0.45-0.55
    # so the full 3-tier lotus mandala frames the scene majestically, then snaps
    # cleanly past all 4 corners (1.46*r_max) before u=1.0.
    e_raw = _sakuga_snap_ease(u_c)
    e = 0.62 * (e_raw ** 1.38) + 0.38 * (u_c ** 1.55)
    r_open = e * (r_max * 1.46)
    rot_deg = u_c * 38.0
    petal_band = max(22.0, min(w, h) * (0.12 + 0.13 * math.sin(math.pi * _clamp(u_c))))
    return {
        "u": u_c,
        "petals": float(n_petals),
        "cx": cx,
        "cy": cy,
        "r_max": r_max,
        "r_open": r_open,
        "rot_deg": rot_deg,
        "petal_band": petal_band,
    }


def _sacred_petal_ring_svg(
    cx: float,
    cy: float,
    r_inner: float,
    r_outer: float,
    n_petals: int,
    rot_deg: float,
    grad_id: str,
    shade_col: str,
    rim_col: str,
    pal: Dict[str, str],
    stroke_w: float,
    width_scale: float = 1.0,
) -> str:
    """Build a ring of N sculptural 2.5D sacred lotus petals with dual-half ridge shading & rim glow."""
    parts: List[str] = [f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({rot_deg:.2f})">']
    step_deg = 360.0 / n_petals
    half_ang = math.radians(step_deg * 0.58 * width_scale)
    span_r = max(4.0, r_outer - r_inner)
    mid_r = r_inner + span_r * 0.48
    w_base = max(6.0, r_inner * math.sin(half_ang) * 1.06)
    w_mid = max(10.0, mid_r * math.sin(half_ang) * 1.22)

    # Full ogive sacred lotus petal pointing upward (-Y)
    petal_d = (
        f"M {-w_base:.2f} {-r_inner:.2f} "
        f"C {-w_mid * 1.15:.2f} {-mid_r:.2f} {-w_mid * 0.58:.2f} {-(r_outer - span_r * 0.18):.2f} "
        f"0 {-r_outer:.2f} "
        f"C {w_mid * 0.58:.2f} {-(r_outer - span_r * 0.18):.2f} {w_mid * 1.15:.2f} {-mid_r:.2f} "
        f"{w_base:.2f} {-r_inner:.2f} "
        f"Q 0 {-(r_inner - span_r * 0.08):.2f} {-w_base:.2f} {-r_inner:.2f} Z"
    )
    # Right-half shaded facet for authentic 2.5D sculptural temple relief
    shade_half_d = (
        f"M 0 {-(r_inner - span_r * 0.04):.2f} "
        f"L 0 {-r_outer:.2f} "
        f"C {w_mid * 0.58:.2f} {-(r_outer - span_r * 0.18):.2f} {w_mid * 1.15:.2f} {-mid_r:.2f} "
        f"{w_base:.2f} {-r_inner:.2f} "
        f"Q {w_base * 0.5:.2f} {-(r_inner - span_r * 0.05):.2f} 0 {-(r_inner - span_r * 0.04):.2f} Z"
    )
    # Left-side sunlit rim highlight along upper ogive curve
    rim_d = (
        f"M {-w_mid * 0.72:.2f} {-mid_r:.2f} "
        f"Q {-w_mid * 0.42:.2f} {-(r_outer - span_r * 0.22):.2f} 0 {-(r_outer - span_r * 0.05):.2f}"
    )
    vein_d = f"M 0 {-(r_inner + span_r * 0.08):.2f} L 0 {-(r_outer - span_r * 0.12):.2f}"
    side_v1 = (
        f"M 0 {-(r_inner + span_r * 0.22):.2f} "
        f"Q {-w_mid * 0.46:.2f} {-mid_r:.2f} {-w_mid * 0.30:.2f} {-(r_outer - span_r * 0.30):.2f}"
    )
    side_v2 = (
        f"M 0 {-(r_inner + span_r * 0.22):.2f} "
        f"Q {w_mid * 0.46:.2f} {-mid_r:.2f} {w_mid * 0.30:.2f} {-(r_outer - span_r * 0.30):.2f}"
    )

    for i in range(n_petals):
        ang = i * step_deg
        parts.append(
            f'<g transform="rotate({ang:.2f})">'
            f'<path d="{petal_d}" transform="translate(3.5, 5.5)" fill="{pal["shadow"]}" opacity="0.30"/>'
            f'<path d="{petal_d}" fill="none" stroke="{pal["parchment"]}" '
            f'stroke-width="{stroke_w * 2.25:.2f}" stroke-linejoin="round" opacity="0.92"/>'
            f'<path d="{petal_d}" fill="url(#{grad_id})" stroke="{pal["ink"]}" '
            f'stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>'
            f'<path d="{shade_half_d}" fill="{shade_col}" opacity="0.24"/>'
            f'<path d="{rim_d}" fill="none" stroke="{rim_col}" '
            f'stroke-width="{max(1.2, stroke_w * 0.85):.2f}" stroke-linecap="round" opacity="0.86"/>'
            f'<path d="{vein_d}" fill="none" stroke="{rim_col}" '
            f'stroke-width="{max(1.1, stroke_w * 0.65):.2f}" stroke-linecap="round" opacity="0.84"/>'
            f'<path d="{side_v1}" fill="none" stroke="{pal["ink"]}" '
            f'stroke-width="{max(0.85, stroke_w * 0.42):.2f}" opacity="0.36"/>'
            f'<path d="{side_v2}" fill="none" stroke="{pal["ink"]}" '
            f'stroke-width="{max(0.85, stroke_w * 0.42):.2f}" opacity="0.36"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def lotus_iris_bloom_svg(
    w: int = 1280,
    h: int = 720,
    u: float = 0.5,
    petals: int = 12,
    tone: str = "saffron_gold",
    uid: Optional[str] = None,
) -> str:
    """
    Standalone 2.5D 12-Petal Sacred Lotus & Temple Mandala Iris Bloom SVG overlay.

    Renders a 3-tier sculpted sacred geometric lotus iris (vermilion-saffron outer
    temple halo, antique-gold mid lotus crown, warm-ivory inner petals) with golden
    mandala bead collar, glowing rim aura, and radiating directional ember sparks.
    """
    uid = _resolve_uid(uid, "lotus_iris")
    p = _lotus_iris_params(w, h, u, petals)
    u_c = p["u"]
    if u_c <= 0.001 or u_c >= 0.999:
        return _wrap_svg(w, h, [], [], uid)

    pal = _LOTUS_IRIS_TONES.get(tone, _LOTUS_IRIS_TONES["saffron_gold"])
    n_petals = int(p["petals"])
    cx, cy = p["cx"], p["cy"]
    r_open = p["r_open"]
    rot_deg = p["rot_deg"]
    band = p["petal_band"]

    env_op = _smoothstep(0.0, 0.08, u_c) * (1.0 - _smoothstep(0.92, 1.0, u_c))

    g_halo = _id(uid, "halo_petal")
    g_outer = _id(uid, "outer_petal")
    g_inner = _id(uid, "inner_petal")
    g_aura = _id(uid, "lotus_aura")

    defs = [
        (
            f'<linearGradient id="{g_halo}" x1="50%" y1="0%" x2="50%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["halo_hi"]}"/>'
            f'<stop offset="50%" stop-color="{pal["halo_mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal["halo_deep"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_outer}" x1="50%" y1="0%" x2="50%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["outer_hi"]}"/>'
            f'<stop offset="44%" stop-color="{pal["outer_mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal["outer_deep"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<linearGradient id="{g_inner}" x1="50%" y1="0%" x2="50%" y2="100%">'
            f'<stop offset="0%" stop-color="{pal["inner_hi"]}"/>'
            f'<stop offset="48%" stop-color="{pal["inner_mid"]}"/>'
            f'<stop offset="100%" stop-color="{pal["inner_deep"]}"/>'
            f'</linearGradient>'
        ),
        (
            f'<radialGradient id="{g_aura}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="52%" stop-color="{pal["aura"]}" stop-opacity="0.0"/>'
            f'<stop offset="76%" stop-color="{pal["aura"]}" stop-opacity="0.58"/>'
            f'<stop offset="100%" stop-color="{pal["outer_mid"]}" stop-opacity="0.0"/>'
            f'</radialGradient>'
        ),
    ]

    body: List[str] = [f'<g opacity="{env_op:.3f}">']

    r_halo_in = max(6.0, r_open * 0.96)
    r_halo_out = r_halo_in + band * 1.48
    r_ring_outer_in = max(4.0, r_open * 0.90)
    r_ring_outer_out = r_ring_outer_in + band * 1.12
    r_ring_inner_in = max(2.0, r_open * 0.84)
    r_ring_inner_out = r_ring_inner_in + band * 0.72
    stroke_w = max(1.8, min(w, h) * 0.0036)

    # 1) Radiant golden mandala aura surrounding the lotus ring
    body.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_halo_out * 1.18:.1f}" '
        f'fill="url(#{g_aura})"/>'
    )

    # 2) Swirling radial golden ember sparks bursting outward from the blooming lotus tips
    rng = random.Random(n_petals * 193 + 41)
    for si in range(n_petals * 2):
        ang_deg = rot_deg + si * (360.0 / (n_petals * 2)) + rng.uniform(-7.0, 7.0)
        ang_rad = math.radians(ang_deg)
        dist_s = r_halo_out + band * rng.uniform(0.08, 0.52)
        sx = cx + math.cos(ang_rad) * dist_s
        sy = cy + math.sin(ang_rad) * dist_s
        body.append(
            _ember_spark_svg(
                sx, sy,
                length=rng.uniform(12.0, 26.0),
                width=rng.uniform(3.2, 6.4),
                angle_deg=ang_deg,
                fill_outer=pal["ring_gold"],
                fill_core=pal["outer_hi"],
                ink_col=pal["ink"],
                opacity=rng.uniform(0.62, 0.94),
            )
        )

    # 3) Tier 1: Outer vermilion-saffron temple halo petals (counter-rotated slightly for richness)
    body.append(
        _sacred_petal_ring_svg(
            cx=cx,
            cy=cy,
            r_inner=r_halo_in,
            r_outer=r_halo_out,
            n_petals=n_petals,
            rot_deg=-rot_deg * 0.35 + (180.0 / n_petals),
            grad_id=g_halo,
            shade_col=pal["halo_deep"],
            rim_col=pal["outer_hi"],
            pal=pal,
            stroke_w=stroke_w * 0.95,
            width_scale=0.92,
        )
    )

    # 4) Tier 2: Main shaded saffron-gold sacred lotus petals
    body.append(
        _sacred_petal_ring_svg(
            cx=cx,
            cy=cy,
            r_inner=r_ring_outer_in,
            r_outer=r_ring_outer_out,
            n_petals=n_petals,
            rot_deg=rot_deg,
            grad_id=g_outer,
            shade_col=pal["outer_deep"],
            rim_col=pal["outer_hi"],
            pal=pal,
            stroke_w=stroke_w,
            width_scale=1.02,
        )
    )

    # 5) Tier 3: Inner warm-ivory & gold offset lotus crown
    body.append(
        _sacred_petal_ring_svg(
            cx=cx,
            cy=cy,
            r_inner=r_ring_inner_in,
            r_outer=r_ring_inner_out,
            n_petals=n_petals,
            rot_deg=rot_deg + (180.0 / n_petals),
            grad_id=g_inner,
            shade_col=pal["inner_deep"],
            rim_col=pal["inner_hi"],
            pal=pal,
            stroke_w=stroke_w * 0.90,
            width_scale=0.96,
        )
    )

    # 6) Ornate temple mandala aperture collar (glowing gold rim + warm-ink linework + pearl beads)
    if r_ring_inner_in > 8.0:
        body.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring_inner_in + 4.5:.1f}" '
            f'fill="none" stroke="{pal["parchment"]}" stroke-width="{stroke_w * 3.1:.1f}" opacity="0.94"/>'
        )
        body.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring_inner_in + 4.5:.1f}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{stroke_w * 1.25:.1f}" opacity="0.92"/>'
        )
        body.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring_inner_in + 11.5:.1f}" '
            f'fill="none" stroke="{pal["ring_gold"]}" stroke-width="{stroke_w * 1.3:.1f}" '
            f'stroke-dasharray="9 6" opacity="0.90"/>'
        )

        n_beads = n_petals * 2
        bead_r = max(2.6, min(6.0, band * 0.048))
        for bi in range(n_beads):
            ang = math.radians(rot_deg + bi * (360.0 / n_beads))
            bx = cx + math.cos(ang) * (r_ring_inner_in + 4.5)
            by = cy + math.sin(ang) * (r_ring_inner_in + 4.5)
            body.append(
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{bead_r:.1f}" '
                f'fill="{pal["outer_hi"]}" stroke="{pal["ink"]}" stroke-width="1.1"/>'
            )

    body.append("</g>")
    return _wrap_svg(w, h, defs, body, uid)


def composite_lotus_iris_bloom(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    petals: int = 12,
    tone: str = "saffron_gold",
    uid: Optional[str] = None,
) -> Image.Image:
    """
    True dual-frame PIL compositor for the 12-Petal Sacred Lotus Iris Bloom.

    Expands a scalloped sacred lotus aperture from the center revealing ``img_in``
    inside while ``img_out`` remains outside, framed by the 2.5D layered lotus ring.
    """
    out_rgba, in_rgba, w, h = _normalize_frames(img_out, img_in)
    u_c = _clamp(u)
    if u_c <= 0.0:
        return out_rgba.copy()
    if u_c >= 1.0:
        return in_rgba.copy()

    p = _lotus_iris_params(w, h, u_c, petals)
    n_petals = int(p["petals"])
    cx, cy = p["cx"], p["cy"]
    r_open = p["r_open"]
    rot_rad = math.radians(p["rot_deg"])

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    dist = np.hypot(dx, dy)
    theta = np.arctan2(dy, dx) - rot_rad

    r_aperture = r_open * (0.90 + 0.045 * np.cos(n_petals * theta))
    feather = max(6.0, min(w, h) * 0.014)
    alpha_in = np.clip((r_aperture - dist) / feather + 0.5, 0.0, 1.0)
    alpha_in = alpha_in * alpha_in * (3.0 - 2.0 * alpha_in)
    alpha_in = alpha_in * min(1.0, u_c / 0.04)

    base = _blend_with_alpha_mask(out_rgba, in_rgba, alpha_in)
    overlay_svg = lotus_iris_bloom_svg(
        w=w, h=h, u=u_c, petals=n_petals, tone=tone, uid=uid
    )
    overlay_img = _svg_to_pil(overlay_svg, w, h)
    return Image.alpha_composite(base, overlay_img)


# ===========================================================================
# Registry & Unified Convenience Dispatcher
# ===========================================================================
MYTHOLOGY_TRANSITIONS: Dict[str, Dict[str, Any]] = {
    "slash_split_cut": {
        "svg": slash_split_cut_svg,
        "composite": composite_slash_split_cut,
        "description": "Diagonal sakuga divine-blade split cut with Agni wake, starburst & embers.",
    },
    "petal_curtain_wipe": {
        "svg": petal_curtain_wipe_svg,
        "composite": composite_petal_curtain_wipe,
        "description": "Lush 3-tier marigold, vermilion & lotus petal curtain S-wave wipe with wind trails.",
    },
    "cloud_mist_wipe": {
        "svg": cloud_mist_wipe_svg,
        "composite": composite_cloud_mist_wipe,
        "description": "Volumetric billowing folk-art celestial cloud parting with golden rim light & rays.",
    },
    "ink_brush_wipe": {
        "svg": ink_brush_wipe_svg,
        "composite": composite_ink_brush_wipe,
        "description": "5 staggered calligraphic dry-brush ink & gilded ember-gold sweeps.",
    },
    "lotus_iris_bloom": {
        "svg": lotus_iris_bloom_svg,
        "composite": composite_lotus_iris_bloom,
        "description": "3-tier sculpted 12-petal sacred temple lotus & mandala iris bloom.",
    },
}


def render_transition_svg(name: str, w: int, h: int, u: float, **kwargs: Any) -> str:
    """Dispatch any registered mythology transition SVG renderer by name."""
    if name not in MYTHOLOGY_TRANSITIONS:
        raise ValueError(f"Unknown transition {name!r}. Available: {sorted(MYTHOLOGY_TRANSITIONS)}")
    fn: Callable[..., str] = MYTHOLOGY_TRANSITIONS[name]["svg"]
    return fn(w=w, h=h, u=u, **kwargs)


def apply_mythology_transition(
    name: str,
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    **kwargs: Any,
) -> Image.Image:
    """Dispatch any registered mythology dual-frame PIL compositor by name."""
    if name not in MYTHOLOGY_TRANSITIONS:
        raise ValueError(f"Unknown transition {name!r}. Available: {sorted(MYTHOLOGY_TRANSITIONS)}")
    fn: Callable[..., Image.Image] = MYTHOLOGY_TRANSITIONS[name]["composite"]
    return fn(img_out=img_out, img_in=img_in, u=u, **kwargs)


__all__ = [
    "__version__",
    "KIT_VERSION",
    "USAGE_NOTES",
    "slash_split_cut_svg",
    "composite_slash_split_cut",
    "petal_curtain_wipe_svg",
    "composite_petal_curtain_wipe",
    "cloud_mist_wipe_svg",
    "composite_cloud_mist_wipe",
    "ink_brush_wipe_svg",
    "composite_ink_brush_wipe",
    "lotus_iris_bloom_svg",
    "composite_lotus_iris_bloom",
    "MYTHOLOGY_TRANSITIONS",
    "render_transition_svg",
    "apply_mythology_transition",
]
