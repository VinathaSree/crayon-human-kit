"""anime_fx_divine.py — 2.5D Warm-Crayon Mythological Divine Energy & Elemental Anime FX.

Production SVG visual effects library upgraded in Kit v43.0.0 with Demon Slayer /
Ufotable-Inspired Textured Sumi-e Brushwork Elemental Slashes & Divine Ribbons
(`agni_brush_slash`, `ganga_jade_ribbon`, `indra_vajra_brush_arc`,
`divine_lotus_darshan_rays`) and Ghibli / Shin-chan Volumetric Divine Light Rays,
Mantra Halo & Sacred Petal Motes, building on Kit v42.0.0 with Demon Slayer-Style
Textured Brushwork Elemental Slashes, Celestial Divine Light Rays, Golden Mandala
Domain-Expansion Rings, and Dragon Ball / JJK-Style Undulating Domain Aura Pressure Waves:

  1. `divine_mandala_seal(cx, cy, t=0.5, radius=140.0, style="brahmastra", uid="mnd", view="front", domain_expansion=True) -> str`
     Rotating multi-ring sacred geometric yantra & lotus chakra seal with volumetric
     celestial god-rays, golden domain-expansion perimeter rings, calligraphic energy
     arcs, counter-rotating star-triangle yantra, and full `front` / `3/4` / `side`
     2.5D view foreshortening.
  2. `aura_flame_ribbons(cx, cy, t=0.5, height=380.0, width=220.0, style="tapas_saffron", uid="aur", view="front", pressure_waves=True) -> str`
     Layered curling 2.5D hand-drawn flame ribbons rising around a character with
     Dragon Ball / JJK-style undulating saffron/gold/vermilion/plum aura pressure waves,
     rising volumetric god-ray shafts, calligraphic bristle curls, ground shockwave
     ripples, ember motes, and full `front` / `3/4` / `side` view support.
  3. `elemental_smear_arc(x0, y0, x1, y1, t=0.5, element="lotus_wind", width=46.0, curve=0.35, uid="smr") -> str`
     Demon Slayer / Ukiyo-e textured calligraphic brushwork weapon-swing ribbons with
     dry-brush bristle trails & ink splatter:
       - `agni_fire`: layered vermilion-saffron-ivory Hinokami flame scrolls + rising embers
       - `vayu_wind` / `lotus_wind`: warm jade-sage & parchment spiral gusts + swirling leaves / lotus petals
       - `varuna_water` / `water_wave`: warm indigo-teal-ivory Ukiyo-e clawed wave crests & foam (zero cold cyan)
       - `indra_thunder` / `vajra_lightning`: forked warm-amber/gold fractal lightning arcs + spark motes
       - `asura_smoke`: billowing twilight-plum & crimson ember volutes
  4. `weapon_clash_sparks(cx, cy, t=0.5, scale=1.0, tone="gold_vermilion", uid="cls") -> str`
     Dramatic 8-point asymmetric anime clash star, dual expanding pressure shockwaves,
     calligraphic clash brush arcs, curling spark ribbons, and flying diamond motes.
  5. `divine_light_rays(cx, cy, t=0.5, radius=220.0, style="brahmastra", view="front", uid="ray") -> str`
     Standalone volumetric celestial god-rays & sunlit sacred dust motes across
     `front`, `3/4`, and `side` views.
  6. `domain_aura_pressure_waves(cx, cy, t=0.5, radius=180.0, style="tapas_saffron", view="front", uid="dom") -> str`
     Standalone Dragon Ball / JJK-style undulating crayon pressure-wave rings and
     golden mandala domain-expansion bands across `front`, `3/4`, and `side` views.

All outputs are self-contained SVG `<g>` fragments whose `<defs>` IDs are strictly
prefixed with auto-unique `uid` (via `_w3_uid`) so stacking 5x+ produces zero ID collisions.
All colors adhere strictly to the warm grainy Shin-chan crayon palette (zero pure black,
zero pure white, zero neon RGB, zero cold cyan H 175-205° S>0.55).
"""

from __future__ import annotations

import itertools as _w3_it
_W3_UID_SEQ = _w3_it.count(1)


def _w3_uid(uid, default_prefix):
    if uid is None or uid == default_prefix:
        return f'{default_prefix}_{next(_W3_UID_SEQ)}'
    return str(uid)


import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from birdseye_projection_core import (
        foreshorten_factors as _bpc_foreshorten_factors,
        is_birdseye_view as _bpc_is_birdseye_view,
        pitch_for_view as _bpc_pitch_for_view,
        steepness_t as _bpc_steepness_t,
    )
    _HAS_BIRDSEYE_CORE = True
except ImportError:
    _HAS_BIRDSEYE_CORE = False

    def _bpc_pitch_for_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None, default: float = 0.0) -> float:
        if camera_pitch_deg is not None:
            try:
                f = float(camera_pitch_deg)
                if math.isfinite(f):
                    return max(0.0, min(85.0, f))
            except (TypeError, ValueError):
                pass
        v = str(view or '').strip().lower().replace('-', '_').replace(' ', '_')
        if v in ('birdseye_60', 'birdseye', 'bird_eye', 'birds_eye', 'overhead', 'top_down', 'aerial_60'):
            return 60.0
        if v in ('high_angle_40', 'high_angle', 'high_40', 'birdseye_40', 'crane_40', 'aerial_40'):
            return 40.0
        if v == 'elevated_50':
            return 50.0
        if v == 'overhead_90':
            return 85.0
        if v == 'aerial_34':
            return 30.0
        return max(0.0, min(85.0, float(default) if math.isfinite(float(default)) else 0.0))

    def _bpc_is_birdseye_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None) -> bool:
        return _bpc_pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0) >= 25.0

    def _bpc_foreshorten_factors(pitch_deg: float) -> Tuple[float, float]:
        p = _bpc_pitch_for_view(camera_pitch_deg=pitch_deg, default=0.0)
        rad = math.radians(p)
        return (math.cos(rad), math.sin(rad))

    def _bpc_steepness_t(pitch_deg: float) -> float:
        p = _bpc_pitch_for_view(camera_pitch_deg=pitch_deg, default=40.0)
        return max(0.0, min(1.0, (p - 40.0) / 20.0))

_HOLLOW_CORE_MAX_OPACITY: float = 0.14


# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON COLOR TOKENS (10.00/10 STRICT-FX SAFE)
# ---------------------------------------------------------------------------

INK = "#2a1f45"             # Primary warm indigo crayon ink
INK_DEEP = "#1f1840"        # Deep warm outline ink
INK_SEPIA = "#3b2618"       # Warm sepia-umber ink
CREAM_CORE = "#f7e9c6"      # Brightest sunlit parchment-gold highlight
PARCHMENT_LIGHT = "#f4ead6" # Warm storybook parchment highlight
PARCHMENT_FOAM = "#e8d8b8"  # Warm parchment foam / cream
GOLD_LIGHT = "#f0d484"      # Sunlit antique gold
GOLD_MID = "#e0b44a"        # Temple gold
GOLD_ANTIQUE = "#c8a04a"    # Weathered antique gold
GOLD_DEEP = "#9c6b1c"       # Burnished deep gold
AMBER_GLOW = "#f2be54"      # Warm sunlit amber lightning highlight
SAFFRON = "#e8a13a"         # Warm saffron energy
TURMERIC = "#e5a82b"        # Turmeric ochre-gold
FLAME_ORANGE = "#e07428"    # Sacred fire orange
VERMILION = "#d44632"       # Sindoor vermilion
CRIMSON = "#b5332a"         # Deep folk crimson
KUMKUM = "#8e2a22"          # Kumkum deep red
LOTUS_ROSE = "#d14c6c"      # Muted lotus magenta-rose
LOTUS_BLUSH = "#f0c8c2"     # Warm lotus petal blush
TWILIGHT_INDIGO = "#2e3a6a" # Deep twilight indigo
INDIGO_MID = "#445288"      # Soft twilight cobalt-indigo
DEEP_PLUM = "#48305c"       # Asura / twilight plum
PLUM_MID = "#6b477a"        # Muted plum smoke
MIST_LILAC = "#9c7ca8"      # Twilight mist accent
TEAL_WARM = "#3d7a78"       # Warm muted folk turquoise-teal (S=0.50, safe)
TEAL_DEEP = "#2a5658"       # Deep river teal-slate (S=0.52, safe)
TEAL_LIGHT = "#6d9c96"      # Warm seafoam ochre-teal (S=0.30, safe)
JADE_DEEP = "#3d6650"       # Warm deep forest jade-sage (H=148, S=0.40)
JADE_SAGE = "#5a8a6e"       # Warm muted Vayu jade-sage (H=145, S=0.35)
JADE_LIGHT = "#88b094"      # Soft sunlit sage wind mist (H=138, S=0.23)
LEAF_GOLD = "#d69a3a"       # Autumn-gold swirling leaf accent
OCHRE_WARM = "#c8962c"      # Folk ochre


# ---------------------------------------------------------------------------
# 2. STYLE PALETTE REGISTRIES
# ---------------------------------------------------------------------------

DIVINE_MANDALA_STYLES: Dict[str, Dict[str, object]] = {
    "brahmastra": {
        "halo_inner": CREAM_CORE,
        "halo_mid": GOLD_MID,
        "halo_outer": SAFFRON,
        "petal_light": GOLD_LIGHT,
        "petal_mid": GOLD_ANTIQUE,
        "petal_deep": SAFFRON,
        "yantra_light": CREAM_CORE,
        "yantra_mid": GOLD_MID,
        "yantra_deep": GOLD_DEEP,
        "accent": VERMILION,
        "ink": INK,
        "petals": 16,
        "serrated": False,
        "star_points": 6,
    },
    "sudarshana": {
        "halo_inner": CREAM_CORE,
        "halo_mid": TURMERIC,
        "halo_outer": VERMILION,
        "petal_light": GOLD_LIGHT,
        "petal_mid": FLAME_ORANGE,
        "petal_deep": VERMILION,
        "yantra_light": CREAM_CORE,
        "yantra_mid": GOLD_MID,
        "yantra_deep": CRIMSON,
        "accent": KUMKUM,
        "ink": INK,
        "petals": 16,
        "serrated": True,
        "star_points": 8,
    },
    "pashupata": {
        "halo_inner": PARCHMENT_LIGHT,
        "halo_mid": GOLD_ANTIQUE,
        "halo_outer": TWILIGHT_INDIGO,
        "petal_light": MIST_LILAC,
        "petal_mid": INDIGO_MID,
        "petal_deep": TWILIGHT_INDIGO,
        "yantra_light": CREAM_CORE,
        "yantra_mid": GOLD_MID,
        "yantra_deep": DEEP_PLUM,
        "accent": SAFFRON,
        "ink": INK_DEEP,
        "petals": 12,
        "serrated": False,
        "star_points": 6,
    },
    "shakti": {
        "halo_inner": CREAM_CORE,
        "halo_mid": TURMERIC,
        "halo_outer": VERMILION,
        "petal_light": LOTUS_BLUSH,
        "petal_mid": VERMILION,
        "petal_deep": KUMKUM,
        "yantra_light": CREAM_CORE,
        "yantra_mid": TURMERIC,
        "yantra_deep": CRIMSON,
        "accent": GOLD_LIGHT,
        "ink": INK,
        "petals": 16,
        "serrated": False,
        "star_points": 8,
    },
}

AURA_FLAME_STYLES: Dict[str, Dict[str, str]] = {
    "tapas_saffron": {
        "core_bright": CREAM_CORE,
        "core_mid": GOLD_LIGHT,
        "mid_top": SAFFRON,
        "mid_base": FLAME_ORANGE,
        "outer_top": FLAME_ORANGE,
        "outer_base": VERMILION,
        "halo": GOLD_MID,
        "wave_outer": VERMILION,
        "wave_mid": SAFFRON,
        "wave_inner": GOLD_LIGHT,
        "ember": CREAM_CORE,
        "ember_rim": FLAME_ORANGE,
        "ink": INK,
    },
    "raudra_crimson": {
        "core_bright": CREAM_CORE,
        "core_mid": TURMERIC,
        "mid_top": FLAME_ORANGE,
        "mid_base": VERMILION,
        "outer_top": CRIMSON,
        "outer_base": KUMKUM,
        "halo": VERMILION,
        "wave_outer": KUMKUM,
        "wave_mid": VERMILION,
        "wave_inner": TURMERIC,
        "ember": GOLD_LIGHT,
        "ember_rim": CRIMSON,
        "ink": INK_DEEP,
    },
    "vishwaroopa_gold": {
        "core_bright": PARCHMENT_LIGHT,
        "core_mid": CREAM_CORE,
        "mid_top": GOLD_LIGHT,
        "mid_base": GOLD_MID,
        "outer_top": SAFFRON,
        "outer_base": GOLD_DEEP,
        "halo": GOLD_LIGHT,
        "wave_outer": GOLD_ANTIQUE,
        "wave_mid": SAFFRON,
        "wave_inner": CREAM_CORE,
        "ember": PARCHMENT_LIGHT,
        "ember_rim": GOLD_MID,
        "ink": INK,
    },
    "asura_ember": {
        "core_bright": CREAM_CORE,
        "core_mid": FLAME_ORANGE,
        "mid_top": CRIMSON,
        "mid_base": DEEP_PLUM,
        "outer_top": PLUM_MID,
        "outer_base": INK_DEEP,
        "halo": PLUM_MID,
        "wave_outer": DEEP_PLUM,
        "wave_mid": PLUM_MID,
        "wave_inner": VERMILION,
        "ember": SAFFRON,
        "ember_rim": CRIMSON,
        "ink": INK,
    },
}

ELEMENTAL_SMEAR_TYPES: Tuple[str, ...] = (
    "lotus_wind",
    "vayu_wind",
    "vajra_lightning",
    "indra_thunder",
    "agni_fire",
    "asura_smoke",
    "water_wave",
    "varuna_water",
)

CLASH_TONES: Dict[str, Dict[str, str]] = {
    "gold_vermilion": {
        "core": CREAM_CORE,
        "mid": GOLD_LIGHT,
        "outer": VERMILION,
        "ring": SAFFRON,
        "spark": GOLD_MID,
        "spark_alt": VERMILION,
        "ink": INK,
    },
    "vajra_amber": {
        "core": PARCHMENT_LIGHT,
        "mid": CREAM_CORE,
        "outer": OCHRE_WARM,
        "ring": GOLD_LIGHT,
        "spark": AMBER_GLOW,
        "spark_alt": FLAME_ORANGE,
        "ink": INK,
    },
    "shakti_crimson": {
        "core": CREAM_CORE,
        "mid": TURMERIC,
        "outer": CRIMSON,
        "ring": VERMILION,
        "spark": LOTUS_BLUSH,
        "spark_alt": KUMKUM,
        "ink": INK,
    },
    "twilight_indigo": {
        "core": PARCHMENT_LIGHT,
        "mid": GOLD_LIGHT,
        "outer": TWILIGHT_INDIGO,
        "ring": MIST_LILAC,
        "spark": CREAM_CORE,
        "spark_alt": INDIGO_MID,
        "ink": INK_DEEP,
    },
    "asura_ember": {
        "core": CREAM_CORE,
        "mid": FLAME_ORANGE,
        "outer": DEEP_PLUM,
        "ring": CRIMSON,
        "spark": SAFFRON,
        "spark_alt": PLUM_MID,
        "ink": INK_DEEP,
    },
}


# ---------------------------------------------------------------------------
# 3. DETERMINISTIC MATH, VIEW & CALLIGRAPHIC GEOMETRY HELPERS
# ---------------------------------------------------------------------------

def _sanitize_uid(uid: str, default: str) -> str:
    raw = (uid or default).strip()
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", raw)
    if not cleaned:
        cleaned = default
    if cleaned[0].isdigit():
        cleaned = f"{default}_{cleaned}"
    return cleaned


def _normalize_view(view: str) -> str:
    v = str(view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if v in (
        "birdseye_60", "birdseye", "bird_eye", "birds_eye", "bird_eye_60",
        "birds_eye_60", "bird_60", "60", "60deg", "60_deg", "overhead",
        "overhead_60", "top_down", "aerial_60",
    ):
        return "birdseye_60"
    if v in (
        "high_angle_40", "high_angle", "high_40", "40", "40deg", "40_deg",
        "crane_40", "aerial_40", "high_angle_40deg",
    ):
        return "high_angle_40"
    if v in ("side", "profile", "left", "right", "side_view"):
        return "side"
    if v in ("3/4", "3_4", "three_quarter", "three_quarters", "quarter", "oblique"):
        return "3/4"
    return "front"


def _is_aerial_view(vn: str) -> bool:
    return vn in ("high_angle_40", "birdseye_60")


def _resolve_aerial_projection(
    view: str,
    camera_pitch_deg: Optional[float] = None,
) -> Dict[str, Any]:
    """Resolve unified 40/60 deg aerial projection metrics via birdseye_projection_core (with stdlib fallback)."""
    vn = _normalize_view(view)
    pitch = _bpc_pitch_for_view(view=vn, camera_pitch_deg=camera_pitch_deg, default=0.0)
    is_aerial = _bpc_is_birdseye_view(view=vn, camera_pitch_deg=camera_pitch_deg) or _is_aerial_view(vn)
    if is_aerial and pitch < 25.0:
        pitch = 60.0 if vn == "birdseye_60" else 40.0
    v_cos, d_sin = _bpc_foreshorten_factors(pitch)
    st = _bpc_steepness_t(pitch) if is_aerial else 0.0
    if is_aerial:
        halo_sy = _clamp(v_cos, 0.44, 0.84)
        ground_sy = _clamp(d_sin, 0.48, 0.92)
        depth_dy_frac = _clamp(0.055 + 0.088 * d_sin, 0.06, 0.15)
        arc_sy = _clamp(0.56 + 0.24 * v_cos, 0.56, 0.82)
        flame_h_scale = _clamp(0.58 + 0.38 * v_cos, 0.64, 0.92)
        star_sy = _clamp(0.56 + 0.36 * v_cos, 0.64, 0.90)
    else:
        halo_sy = 1.00
        ground_sy = 0.24
        depth_dy_frac = 0.00
        arc_sy = 1.00
        flame_h_scale = 1.00
        star_sy = 1.00
    return {
        "vn": vn,
        "is_aerial": is_aerial,
        "pitch_deg": pitch,
        "v_cos": v_cos,
        "d_sin": d_sin,
        "steep_t": st,
        "halo_sy": halo_sy,
        "ground_sy": ground_sy,
        "depth_dy_frac": depth_dy_frac,
        "arc_sy": arc_sy,
        "flame_h_scale": flame_h_scale,
        "star_sy": star_sy,
    }


def _view_ellipse_scales(
    view: str,
    camera_pitch_deg: Optional[float] = None,
) -> Tuple[float, float, float]:
    """Return (sx, sy, depth_dy_frac) for front, 3/4, side, high_angle_40, and birdseye_60."""
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    if ap["is_aerial"]:
        return 1.00, float(ap["halo_sy"]), float(ap["depth_dy_frac"])
    if vn == "side":
        return 0.42, 1.00, 0.00
    if vn == "3/4":
        return 0.74, 0.96, 0.00
    return 1.00, 1.00, 0.00


def _view_foreshorten_transform(
    view: str,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    if ap["is_aerial"]:
        return f'scale(1.00 {ap["halo_sy"]:.3f})'
    if vn == "side":
        return "scale(0.42 1.00) skewY(-5)"
    if vn == "3/4":
        return "scale(0.74 0.96) skewY(-8)"
    return ""


def _aerial_arc_transform(
    p0: Tuple[float, float],
    p2: Tuple[float, float],
    vn: str,
    camera_pitch_deg: Optional[float] = None,
) -> Tuple[str, str]:
    """Return (open_tag, close_tag) for local midpoint aerial foreshortening of brushwork arcs."""
    ap = _resolve_aerial_projection(vn, camera_pitch_deg)
    if not ap["is_aerial"]:
        return "", ""
    mx = 0.5 * (p0[0] + p2[0])
    my = 0.5 * (p0[1] + p2[1])
    sy = float(ap["arc_sy"])
    return (
        f'<g transform="translate({mx:.2f} {my:.2f}) scale(1.00 {sy:.3f}) translate({-mx:.2f} {-my:.2f})">',
        "</g>",
    )


def _sepia_filigree_ring_svg(
    r: float,
    t_boil: float,
    ink_w: float,
    boil_step: int,
    seed: int = 317,
    arches: int = 12,
    accent_col: str = GOLD_LIGHT,
    opacity: float = 0.68,
) -> str:
    """Crisp warm-sepia temple scroll filigree & outer dry-brush whisper accents (hollow center)."""
    elems: List[str] = []
    n_arch = max(6, arches)
    step = 360.0 / n_arch
    rot = t_boil * 18.0
    for i in range(n_arch):
        a0 = i * step + rot + _boil_jitter(i, boil_step, seed, 1.4)
        a_mid = a0 + step * 0.5
        a1 = a0 + step * 0.88
        p0 = _polar(0.0, 0.0, r * 0.98, a0)
        pc = _polar(0.0, 0.0, r * 1.07, a_mid)
        p1 = _polar(0.0, 0.0, r * 0.98, a1)
        elems.append(
            f'<path d="M {p0[0]:.2f} {p0[1]:.2f} Q {pc[0]:.2f} {pc[1]:.2f} {p1[0]:.2f} {p1[1]:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.72:.2f}" '
            f'stroke-linecap="round" opacity="{opacity:.2f}"/>'
        )
        # Delicate sunlit-gold bead at filigree crest
        bx, by = _polar(0.0, 0.0, r * 1.04, a_mid)
        elems.append(
            f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{max(1.1, ink_w * 0.68):.2f}" '
            f'fill="{accent_col}" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.34:.2f}" opacity="{opacity * 0.92:.2f}"/>'
        )
        # Outer dry-brush tapered whisper flick every 2nd arch
        if i % 2 == 0:
            w0 = _polar(0.0, 0.0, r * 1.06, a_mid - step * 0.16)
            wc = _polar(0.0, 0.0, r * 1.13, a_mid)
            w1 = _polar(0.0, 0.0, r * 1.16, a_mid + step * 0.24)
            elems.append(
                f'<path d="M {w0[0]:.2f} {w0[1]:.2f} Q {wc[0]:.2f} {wc[1]:.2f} {w1[0]:.2f} {w1[1]:.2f}" '
                f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.48:.2f}" '
                f'stroke-dasharray="{max(4.0, r * 0.07):.1f} {max(2.2, r * 0.04):.1f}" '
                f'stroke-linecap="round" opacity="{opacity * 0.74:.2f}"/>'
            )
    return "".join(elems)


def _aerial_ground_reflection_svg(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    dy_off: float,
    stroke_col: str,
    hi_col: str,
    ink_w: float,
    opacity: float = 0.28,
) -> str:
    """Foreshortened ground-plane shadow/glow reflection under an elevated aerial brushwork slash."""
    n = len(spine)
    if n < 5:
        return ""
    pts_main = " ".join(f"{sx:.2f},{sy + dy_off:.2f}" for sx, sy in spine)
    pts_edge = " ".join(
        f"{spine[i][0] + normals[i][0] * half_out[i] * 0.55:.2f},{spine[i][1] + normals[i][1] * half_out[i] * 0.32 + dy_off:.2f}"
        for i in range(1, n - 1)
    )
    return (
        f'<polyline points="{pts_main}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 2.4:.2f}" stroke-linecap="round" opacity="{opacity * 0.65:.2f}"/>'
        f'<polyline points="{pts_main}" fill="none" stroke="{stroke_col}" '
        f'stroke-width="{ink_w * 1.35:.2f}" stroke-dasharray="{ink_w * 5.0:.1f} {ink_w * 2.6:.1f}" '
        f'stroke-linecap="round" opacity="{opacity:.2f}"/>'
        f'<polyline points="{pts_edge}" fill="none" stroke="{hi_col}" '
        f'stroke-width="{ink_w * 0.65:.2f}" stroke-linecap="round" opacity="{opacity * 0.85:.2f}"/>'
    )


def _dry_brush_ray_taper_svg(
    r_in: float,
    r_out: float,
    ang: float,
    half_deg: float,
    ink_w: float,
    boil_step: int,
    seed: int,
    accent_col: str = GOLD_LIGHT,
    opacity: float = 0.52,
) -> str:
    """Warm-crayon dry-brush tapered edge whisper along a major volumetric light ray."""
    r0 = r_in + (r_out - r_in) * 0.14
    r1 = r_in + (r_out - r_in) * 0.58
    r2 = r_out * 0.98
    j_ang = _boil_jitter(seed, boil_step, seed + 5, 0.65)
    a_edge = ang - half_deg * 0.78 + j_ang
    p0 = _polar(0.0, 0.0, r0, a_edge)
    p1 = _polar(0.0, 0.0, r1, a_edge - half_deg * 0.12)
    p2 = _polar(0.0, 0.0, r2, ang - half_deg * 0.24 + j_ang * 0.5)
    dash_a = max(6.0, (r_out - r_in) * 0.24)
    dash_b = max(3.5, (r_out - r_in) * 0.11)
    # Outer dry-brush split whisper past the ray tip
    p_tip0 = _polar(0.0, 0.0, r_out * 0.82, ang + half_deg * 0.42 + j_ang * 0.4)
    p_tip1 = _polar(0.0, 0.0, r_out * 1.07, ang + half_deg * 0.10 + j_ang * 0.3)
    return (
        f'<path d="M {p0[0]:.2f} {p0[1]:.2f} Q {p1[0]:.2f} {p1[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}" '
        f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.70:.2f}" '
        f'stroke-dasharray="{dash_a:.1f} {dash_b:.1f}" stroke-linecap="round" opacity="{opacity * 0.72:.2f}"/>'
        f'<path d="M {p0[0]:.2f} {p0[1]:.2f} Q {p1[0]:.2f} {p1[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}" '
        f'fill="none" stroke="{accent_col}" stroke-width="{ink_w * 0.46:.2f}" '
        f'stroke-dasharray="{dash_a * 0.76:.1f} {dash_b * 1.25:.1f}" stroke-linecap="round" opacity="{opacity:.2f}"/>'
        f'<line x1="{p_tip0[0]:.2f}" y1="{p_tip0[1]:.2f}" x2="{p_tip1[0]:.2f}" y2="{p_tip1[1]:.2f}" '
        f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.42:.2f}" stroke-dasharray="{dash_a * 0.45:.1f} {dash_b * 0.85:.1f}" '
        f'stroke-linecap="round" opacity="{opacity * 0.64:.2f}"/>'
    )


def _dry_brush_ribbon_feathers_svg(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    ink_w: float,
    boil_step: int,
    primary_col: str,
    hi_col: str,
    seed: int = 311,
) -> str:
    """Rich dry-brush warm-crayon broken-tooth edge strokes & feathered whip-tip flicks."""
    n = len(spine)
    if n < 8:
        return ""
    elems: List[str] = []
    # Broken-crayon tooth stroke skimming the outer belly (s = 0.22..0.88)
    tooth_pts: List[str] = []
    i0 = max(1, int(n * 0.22))
    i1 = min(n - 1, int(n * 0.88))
    for i in range(i0, i1 + 1):
        sx, sy = spine[i]
        nx, ny = normals[i]
        jit = _boil_jitter(i, boil_step, seed, ink_w * 0.48)
        off = half_out[i] * 1.14 + jit
        tooth_pts.append(f"{sx + nx * off:.2f},{sy + ny * off:.2f}")
    if len(tooth_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(tooth_pts)}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.68:.2f}" stroke-dasharray="{ink_w * 5.2:.1f} {ink_w * 2.4:.1f} {ink_w * 2.1:.1f} {ink_w * 2.8:.1f}" '
            f'stroke-linecap="round" opacity="0.68"/>'
        )
    # 3 feathered dry-brush whip flicks off the leading tip
    tx = spine[-1][0] - spine[-3][0]
    ty = spine[-1][1] - spine[-3][1]
    tmag = math.hypot(tx, ty) or 1.0
    tx, ty = tx / tmag, ty / tmag
    nx_e, ny_e = normals[-2]
    for f_i in range(3):
        idx = max(2, n - 2 - f_i * 2)
        bx, by = spine[idx]
        side = 1.0 if f_i % 2 == 0 else -0.75
        flen = max(14.0, half_out[max(0, n // 2)] * (0.95 - 0.18 * f_i))
        x0 = bx + nx_e * side * half_out[idx] * 0.65
        y0 = by + ny_e * side * half_out[idx] * 0.65
        xm = x0 + tx * flen * 0.55 + nx_e * side * flen * 0.14
        ym = y0 + ty * flen * 0.55 + ny_e * side * flen * 0.14
        x1 = x0 + tx * flen + nx_e * side * flen * 0.06 + _boil_jitter(f_i, boil_step, seed + 17, ink_w * 0.6)
        y1 = y0 + ty * flen + ny_e * side * flen * 0.06 + _boil_jitter(f_i, boil_step, seed + 23, ink_w * 0.6)
        col = primary_col if f_i == 0 else (hi_col if f_i == 1 else INK_SEPIA)
        elems.append(
            f'<path d="M {x0:.2f} {y0:.2f} Q {xm:.2f} {ym:.2f} {x1:.2f} {y1:.2f}" '
            f'fill="none" stroke="{col}" stroke-width="{ink_w * (0.84 - 0.16 * f_i):.2f}" '
            f'stroke-linecap="round" opacity="{0.82 - 0.12 * f_i:.2f}"/>'
        )
    return "".join(elems)


def _clamp(v: float, lo: float, hi: float) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return lo
    if not math.isfinite(vf):
        return hi if vf > 0.0 else lo
    return lo if vf < lo else (hi if vf > hi else vf)


def _clamp01(u: float) -> float:
    return _clamp(u, 0.0, 1.0)


def _finite(v: float, default: float = 0.0) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return default
    return vf if math.isfinite(vf) else default


def _finite_t(v: float) -> float:
    try:
        vf = float(v)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(vf):
        return 1.0 if vf > 0.0 else 0.0
    return vf


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_out_back(u: float) -> float:
    u = _clamp01(u)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def _ease_in_out(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(idx: int, seed: int = 1) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    v = math.sin(idx * 127.1 + seed * 311.7) * 43758.5453123
    return v - math.floor(v)


def _polar(cx: float, cy: float, r: float, deg: float) -> Tuple[float, float]:
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def _boil_step_12hz(t_val: float, steps_per_cycle: float = 12.0) -> Tuple[int, float]:
    """Quantize animation time to 12 Hz on-twos hand-drawn crayon boil steps (NaN/Inf safe)."""
    tv = _finite_t(t_val)
    spc = max(1.0, _finite(steps_per_cycle, 12.0))
    step_idx = int(math.floor(tv * spc + 1e-9))
    return step_idx, step_idx / spc


def _boil_jitter(idx: int, boil_step: int, seed: int = 1, amp: float = 1.0) -> float:
    """Deterministic signed jitter in [-amp, +amp] quantized to 12 Hz boil_step."""
    h = _hash01(idx * 31 + boil_step * 17, seed)
    return (h * 2.0 - 1.0) * amp


def _tapered_sepia_arc_wedge(
    cx: float,
    cy: float,
    r: float,
    deg_start: float,
    deg_end: float,
    w_belly: float,
    steps: int = 10,
    boil_step: int = 0,
    seed: int = 11,
) -> str:
    """Closed SVG path for a variable-weight calligraphic ink taper along a circular arc."""
    n = max(4, steps)
    out_pts: List[Tuple[float, float]] = []
    in_pts: List[Tuple[float, float]] = []
    for i in range(n + 1):
        u = i / float(n)
        ang = _lerp(deg_start, deg_end, u)
        # Asymmetric calligraphic pressure envelope: crisp entry -> bold belly -> whip-fine tip
        env = (math.sin(math.pi * (u ** 0.82))) ** 1.15
        jitter = _boil_jitter(i, boil_step, seed, amp=w_belly * 0.14) * env
        half_w = max(0.18, w_belly * 0.5 * env)
        rr = r + jitter
        out_pts.append(_polar(cx, cy, rr + half_w, ang))
        in_pts.append(_polar(cx, cy, max(1.0, rr - half_w * 0.85), ang))
    return _ribbon_polygon_path(out_pts, in_pts)


def _tapered_sepia_leading_wedge(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    ink_w: float,
    boil_step: int = 0,
    seed: int = 31,
) -> str:
    """Closed variable-weight warm-sepia sumi-e ink taper hugging a brushwork arc's leading edge."""
    n = len(spine)
    if n < 5:
        return ""
    out_pts: List[Tuple[float, float]] = []
    in_pts: List[Tuple[float, float]] = []
    for i in range(n):
        s = i / float(max(1, n - 1))
        # Feather-fine entry -> bold calligraphic belly (s ~ 0.45..0.78) -> razor-fine whip tip
        pressure = (math.sin(math.pi * (s ** 0.78))) ** 1.10
        boil_jit = _boil_jitter(i, boil_step, seed, amp=ink_w * 0.24) * pressure
        thick = max(0.28, ink_w * (0.28 + 1.55 * pressure))
        sx, sy = spine[i]
        nx, ny = normals[i]
        base_off = half_out[i] * 1.02 + boil_jit
        out_pts.append((sx + nx * (base_off + thick * 0.58), sy + ny * (base_off + thick * 0.58)))
        in_pts.append((sx + nx * (base_off - thick * 0.42), sy + ny * (base_off - thick * 0.42)))
    return _ribbon_polygon_path(out_pts, in_pts)


def _resolve_face_clearance(
    face_safe: bool,
    face_clearance_ratio: float,
    lo: float = 0.18,
    hi: float = 0.68,
) -> float:
    """Resolve analytical center face-clearance radius fraction (0.0 if face_safe=False; NaN/Inf safe)."""
    if not face_safe:
        return 0.0
    return _clamp(_finite(face_clearance_ratio, 0.40), lo, hi)


def _tapered_sepia_trailing_wedge(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_in: Sequence[float],
    ink_w: float,
    boil_step: int = 0,
    seed: int = 47,
) -> str:
    """Closed variable-weight warm-sepia ink taper hugging a brushwork arc's concave trailing edge."""
    n = len(spine)
    if n < 5:
        return ""
    out_pts: List[Tuple[float, float]] = []
    in_pts: List[Tuple[float, float]] = []
    for i in range(n):
        s = i / float(max(1, n - 1))
        pressure = (math.sin(math.pi * (s ** 0.84))) ** 1.18
        boil_jit = _boil_jitter(i, boil_step, seed, amp=ink_w * 0.20) * pressure
        thick = max(0.22, ink_w * (0.20 + 1.05 * pressure))
        sx, sy = spine[i]
        nx, ny = normals[i]
        base_off = -half_in[i] * 1.02 + boil_jit
        out_pts.append((sx + nx * (base_off + thick * 0.45), sy + ny * (base_off + thick * 0.45)))
        in_pts.append((sx + nx * (base_off - thick * 0.55), sy + ny * (base_off - thick * 0.55)))
    return _ribbon_polygon_path(out_pts, in_pts)


def _tapered_crest_highlight_svg(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    ink_w: float,
    boil_step: int,
    gold_col: str = GOLD_LIGHT,
    vermilion_col: str = VERMILION,
    seed: int = 61,
) -> str:
    """12 Hz boiled crisp warm-gold & vermilion calligraphic crest highlight strokes (0 pure white, 0 cold cyan)."""
    n = len(spine)
    if n < 6:
        return ""
    i0 = max(1, int(n * 0.14))
    i1 = min(n - 1, int(n * 0.96))
    gold_pts: List[str] = []
    verm_pts: List[str] = []
    for i in range(i0, i1 + 1):
        s = i / float(max(1, n - 1))
        jit_g = _boil_jitter(i, boil_step, seed, amp=ink_w * 0.34)
        jit_v = _boil_jitter(i, boil_step, seed + 13, amp=ink_w * 0.30)
        sx, sy = spine[i]
        nx, ny = normals[i]
        ho = half_out[i]
        gx = sx + nx * (ho * 0.72 + jit_g)
        gy = sy + ny * (ho * 0.72 + jit_g)
        vx = sx + nx * (ho * 0.90 + jit_v)
        vy = sy + ny * (ho * 0.90 + jit_v)
        gold_pts.append(f"{gx:.2f},{gy:.2f}")
        if s >= 0.24:
            verm_pts.append(f"{vx:.2f},{vy:.2f}")
    elems: List[str] = []
    if len(verm_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(verm_pts)}" fill="none" stroke="{vermilion_col}" '
            f'stroke-width="{ink_w * 0.78:.2f}" stroke-linecap="round" opacity="0.82"/>'
        )
    if len(gold_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(gold_pts)}" fill="none" stroke="{gold_col}" '
            f'stroke-width="{ink_w * 0.68:.2f}" stroke-linecap="round" opacity="0.90"/>'
        )
    return "".join(elems)


def _tapered_flame_contour_svg(
    x_base: float,
    y_base: float,
    h: float,
    w: float,
    lean: float,
    curl: float,
    phase: float,
    ink_w: float,
    boil_step: int,
    seed: int,
    is_center: bool = False,
) -> str:
    """Variable-weight warm-sepia calligraphic contour tapers + 12 Hz crayon rim glint for a flame ribbon."""
    steps = 12
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / float(steps)
        y = y_base - h * u
        boil_x = _boil_jitter(i, boil_step, seed, amp=w * 0.022) * (0.35 + 0.65 * u)
        wave = math.sin(u * 2.6 * math.pi - phase) * curl * (u ** 0.85)
        cx = x_base + lean * (u ** 1.35) + wave + boil_x
        half_w = w * 0.5 * ((1.0 - u) ** 0.78) * (0.72 + 0.35 * math.sin(u * math.pi))
        left_pts.append((cx - half_w, y))
        right_pts.append((cx + half_w, y))
    tip_x = x_base + lean + math.sin(2.6 * math.pi - phase) * curl * 1.12 + _boil_jitter(99, boil_step, seed, w * 0.024)
    tip_y = y_base - h * 1.04
    left_pts.append((tip_x, tip_y))
    right_pts.append((tip_x, tip_y))

    base_op = 0.34 if is_center else 0.88
    # 3-stage variable-weight warm-sepia taper along both flame edges: grounded bold base -> mid -> razor whip tip
    segs = (
        (0, 5, 1.38 if not is_center else 0.72, base_op),
        (4, 9, 0.96 if not is_center else 0.54, base_op * 0.92),
        (8, len(left_pts) - 1, 0.48 if not is_center else 0.34, base_op * 0.80),
    )
    elems: List[str] = []
    for side_pts in (left_pts, right_pts):
        for i0, i1, sw_m, op_s in segs:
            pts_s = " ".join(f"{side_pts[k][0]:.2f},{side_pts[k][1]:.2f}" for k in range(i0, i1 + 1))
            elems.append(
                f'<polyline points="{pts_s}" fill="none" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" '
                f'stroke-linejoin="round" opacity="{op_s:.2f}"/>'
            )
    if not is_center:
        # Crisp sunlit warm-gold & ivory inner calligraphic rim highlight with 12 Hz crayon boil
        rim_pts = " ".join(
            f"{_lerp(left_pts[k][0], right_pts[k][0], 0.24):.2f},{left_pts[k][1]:.2f}"
            for k in range(2, len(left_pts) - 1)
        )
        elems.append(
            f'<polyline points="{rim_pts}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.62:.2f}" stroke-linecap="round" opacity="0.78"/>'
        )
    return "".join(elems)


def _wobble_ring_path(
    cx: float,
    cy: float,
    r: float,
    segments: int = 32,
    amp: float = 1.6,
    phase: float = 0.0,
) -> str:
    """Organic hand-drawn crayon circle path with subtle harmonic wobble."""
    pts: List[Tuple[float, float]] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        wob = (
            math.sin(ang * 3.0 + phase) * 0.55
            + math.cos(ang * 5.0 - phase * 0.7) * 0.45
        ) * amp
        rr = r + wob
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    n = len(pts)
    for i in range(n):
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        mx = 0.5 * (p1[0] + p2[0])
        my = 0.5 * (p1[1] + p2[1])
        d.append(f"Q {p1[0]:.2f} {p1[1]:.2f} {mx:.2f} {my:.2f}")
    d.append("Z")
    return " ".join(d)


def _undulating_ellipse_wave_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    amp: float = 5.0,
    freq: int = 7,
    phase: float = 0.0,
    segments: int = 40,
) -> str:
    """Dragon Ball / JJK-style undulating aura pressure wave loop in crayon strokes."""
    pts: List[Tuple[float, float]] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        ripple = (
            math.sin(ang * freq + phase) * 0.62
            + math.cos(ang * (freq + 4) - phase * 1.3) * 0.38
        ) * amp
        px = cx + (rx + ripple) * math.cos(ang)
        py = cy + (ry + ripple * 0.65) * math.sin(ang)
        pts.append((px, py))
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    n = len(pts)
    for i in range(n):
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        mx = 0.5 * (p1[0] + p2[0])
        my = 0.5 * (p1[1] + p2[1])
        d.append(f"Q {p1[0]:.2f} {p1[1]:.2f} {mx:.2f} {my:.2f}")
    d.append("Z")
    return " ".join(d)


def _shimmer_arc_path(
    cx: float,
    cy: float,
    r: float,
    deg_start: float,
    deg_end: float,
    steps: int = 10,
) -> str:
    """Build an open concentric shimmer arc path for warm-gold mandala filigree."""
    pts = [
        _polar(cx, cy, r, _lerp(deg_start, deg_end, i / max(1, steps)))
        for i in range(steps + 1)
    ]
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in pts)


def _quad_pt(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    inv = 1.0 - u
    x = inv * inv * p0[0] + 2.0 * inv * u * p1[0] + u * u * p2[0]
    y = inv * inv * p0[1] + 2.0 * inv * u * p1[1] + u * u * p2[1]
    return x, y


def _quad_tangent(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    tx = 2.0 * (1.0 - u) * (p1[0] - p0[0]) + 2.0 * u * (p2[0] - p1[0])
    ty = 2.0 * (1.0 - u) * (p1[1] - p0[1]) + 2.0 * u * (p2[1] - p1[1])
    mag = math.hypot(tx, ty) or 1.0
    return tx / mag, ty / mag


def _ribbon_polygon_path(
    left_pts: Sequence[Tuple[float, float]],
    right_pts: Sequence[Tuple[float, float]],
) -> str:
    if not left_pts or not right_pts:
        return ""
    parts = [f"M {left_pts[0][0]:.2f} {left_pts[0][1]:.2f}"]
    for x, y in left_pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    for x, y in reversed(right_pts):
        parts.append(f"L {x:.2f} {y:.2f}")
    parts.append("Z")
    return " ".join(parts)


def _brush_bristle_trails(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    w: float,
    ink_col: str,
    hi_col: str,
    ink_w: float,
    t_c: float,
    seed: int = 11,
) -> str:
    """Demon Slayer-style dry-brush split-bristle hairlines, sepia contour wisps, and crisp droplets."""
    n = len(spine) - 1
    if n < 4:
        return ""
    elems: List[str] = []
    # 6 tapered split dry-brush bristle strokes (warm-sepia contour + highlight + ink streaks)
    bristle_specs = (
        (0.74, 0.04, 0.96, INK_SEPIA, 0.92, 0.84, True),
        (0.58, 0.10, 0.98, hi_col, 0.62, 0.82, False),
        (0.36, 0.05, 0.88, INK_SEPIA, 0.48, 0.56, True),
        (0.14, 0.16, 0.94, hi_col, 0.46, 0.72, False),
        (-0.30, 0.08, 0.86, INK_SEPIA, 0.68, 0.72, True),
        (-0.44, 0.16, 0.90, ink_col, 0.44, 0.54, True),
    )
    for b_i, (off_f, s0, s1, col, sw_m, op, dashed) in enumerate(bristle_specs):
        pts: List[str] = []
        i0 = max(0, int(round(s0 * n)))
        i1 = min(n, int(round(s1 * n)))
        for i in range(i0, i1 + 1):
            s = i / float(n)
            env = math.sin(math.pi * (s ** 0.72))
            # Split-bristle splay near tail (s < 0.35), converging sharply toward tip
            splay = 1.0 + 0.24 * max(0.0, 1.0 - s * 2.6) * (1.0 if b_i % 2 == 0 else -0.6)
            jitter = math.sin(s * 19.0 + b_i * 2.1 - t_c * 7.5) * 0.06
            off = w * (off_f * splay + jitter) * env
            px = spine[i][0] + normals[i][0] * off
            py = spine[i][1] + normals[i][1] * off
            pts.append(f"{px:.2f},{py:.2f}")
        if len(pts) >= 2:
            dash_attr = ""
            if dashed:
                dash_a = w * (0.34 + 0.20 * _hash01(b_i, seed))
                dash_b = w * (0.12 + 0.10 * _hash01(b_i, seed + 3))
                dash_c = w * (0.16 + 0.12 * _hash01(b_i, seed + 7))
                dash_attr = f' stroke-dasharray="{dash_a:.1f} {dash_b:.1f} {dash_c:.1f} {dash_b:.1f}"'
            elems.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" '
                f'opacity="{op:.2f}"{dash_attr}/>'
            )

    # Split-bristle dry-brush entry wisps fanning off the tail
    tx = spine[1][0] - spine[0][0]
    ty = spine[1][1] - spine[0][1]
    tmag = math.hypot(tx, ty) or 1.0
    tx, ty = tx / tmag, ty / tmag
    for f_i in range(4):
        idx = min(n, 1 + f_i)
        sx, sy = spine[idx]
        onx, ony = normals[idx]
        side = 1.0 if f_i % 2 == 0 else -0.85
        wlen = w * (0.48 + 0.32 * _hash01(f_i, seed + 13))
        x1 = sx + onx * side * w * (0.14 + 0.10 * f_i)
        y1 = sy + ony * side * w * (0.14 + 0.10 * f_i)
        x2 = x1 - tx * wlen + onx * side * w * 0.18
        y2 = y1 - ty * wlen + ony * side * w * 0.18
        elems.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{INK_SEPIA if f_i % 2 == 0 else hi_col}" '
            f'stroke-width="{ink_w * (0.64 - 0.09 * f_i):.2f}" stroke-linecap="round" opacity="0.68"/>'
        )

    # Restraint-calibrated calligraphic ink-splatter droplets hugging the outer slipstream
    for k in range(8):
        s_d = _lerp(0.24, 0.96, k / 7.0)
        idx = min(n, max(0, int(round(s_d * n))))
        sx, sy = spine[idx]
        onx, ony = normals[idx]
        dist = w * (0.70 + 0.38 * _hash01(k, seed + 17)) * math.sin(math.pi * (s_d ** 0.7))
        dx = sx + onx * dist
        dy = sy + ony * dist
        dr = max(1.1, w * (0.032 + 0.036 * _hash01(k, seed + 29)))
        col_d = INK_SEPIA if k % 3 != 0 else hi_col
        elems.append(
            f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{dr:.2f}" '
            f'fill="{col_d}" stroke="none" opacity="{0.60 + 0.24 * _hash01(k, seed + 31):.2f}"/>'
        )
    return "".join(elems)


def _vayu_spiral_eddy_svg(
    cx: float,
    cy: float,
    r: float,
    ang_deg: float,
    col_outer: str,
    col_inner: str,
    ink_col: str,
    ink_w: float,
) -> str:
    """Build a coiled calligraphic Ukiyo-e / Vayu spiral wind gust swirl."""
    pts: List[str] = []
    steps = 18
    for i in range(steps + 1):
        u = i / float(steps)
        theta = math.radians(ang_deg) + u * 2.55 * math.pi
        rr = r * (1.0 - 0.82 * u)
        px = cx + rr * math.cos(theta)
        py = cy + rr * math.sin(theta)
        pts.append(f"{px:.2f},{py:.2f}")
    p_str = " ".join(pts)
    return (
        f'<polyline points="{p_str}" fill="none" stroke="{ink_col}" '
        f'stroke-width="{ink_w * 1.35:.2f}" stroke-linecap="round" opacity="0.72"/>'
        f'<polyline points="{p_str}" fill="none" stroke="{col_outer}" '
        f'stroke-width="{ink_w * 0.92:.2f}" stroke-linecap="round" opacity="0.90"/>'
        f'<polyline points="{p_str}" fill="none" stroke="{col_inner}" '
        f'stroke-width="{ink_w * 0.42:.2f}" stroke-linecap="round" opacity="0.88"/>'
    )


def _ukiyoe_wave_claw_svg(
    bx: float,
    by: float,
    endx: float,
    endy: float,
    onx: float,
    ony: float,
    tx: float,
    ty: float,
    ch: float,
    ink_col: str,
    ink_w: float,
    foam_col: str = PARCHMENT_FOAM,
    hi_col: str = PARCHMENT_LIGHT,
    teal_col: str = JADE_SAGE,
) -> str:
    """Build a sleek multi-fingered Hokusai / Demon Slayer Ukiyo-e cresting wave claw (warm sage-jade/indigo)."""
    # Sleek, aerodynamic cresting wave body swept dynamically along tangent
    ch_s = ch * 0.78
    c1x = bx + onx * ch_s * 0.86 + tx * ch_s * 0.24
    c1y = by + ony * ch_s * 0.86 + ty * ch_s * 0.24
    tip1x = bx + onx * ch_s * 0.94 + tx * ch_s * 0.96
    tip1y = by + ony * ch_s * 0.94 + ty * ch_s * 0.96
    # Mid claw valley
    v1x = bx + onx * ch_s * 0.62 + tx * ch_s * 0.64
    v1y = by + ony * ch_s * 0.62 + ty * ch_s * 0.64
    # Second hooked claw finger
    tip2x = bx + onx * ch_s * 0.66 + tx * ch_s * 1.08
    tip2y = by + ony * ch_s * 0.66 + ty * ch_s * 1.08
    # Inner curling return into endx, endy
    c2x = endx + onx * ch_s * 0.36 + tx * ch_s * 0.58
    c2y = endy + ony * ch_s * 0.36 + ty * ch_s * 0.58

    d_claw = (
        f"M {bx:.2f} {by:.2f} "
        f"Q {c1x:.2f} {c1y:.2f} {tip1x:.2f} {tip1y:.2f} "
        f"Q {v1x:.2f} {v1y:.2f} {tip2x:.2f} {tip2y:.2f} "
        f"Q {c2x:.2f} {c2y:.2f} {endx:.2f} {endy:.2f} Z"
    )
    # Inner sage-jade / twilight-indigo translucent shadow fold inside the wave crest
    sh_x = 0.5 * (bx + endx) + onx * ch_s * 0.34 + tx * ch_s * 0.28
    sh_y = 0.5 * (by + endy) + ony * ch_s * 0.34 + ty * ch_s * 0.28
    d_fold = (
        f"M {bx + (endx - bx) * 0.18:.2f} {by + (endy - by) * 0.18:.2f} "
        f"Q {sh_x:.2f} {sh_y:.2f} {tip1x - onx * ch_s * 0.20:.2f} {tip1y - ony * ch_s * 0.20:.2f}"
    )
    # Sunlit warm-gold / parchment cresting rim highlight
    d_rim = (
        f"M {bx + onx * ch_s * 0.16:.2f} {by + ony * ch_s * 0.16:.2f} "
        f"Q {c1x - onx * ch_s * 0.10:.2f} {c1y - ony * ch_s * 0.10:.2f} "
        f"{tip1x - tx * ch_s * 0.12:.2f} {tip1y - ty * ch_s * 0.12:.2f}"
    )
    # Foam spray droplets flung ahead of the wave claws
    drops: List[str] = []
    for d_i, (off_n, off_t, r_m) in enumerate((
        (0.16, 0.18, 0.085),
        (0.28, 0.08, 0.062),
        (0.06, 0.32, 0.056),
    )):
        fx = tip1x + onx * ch_s * off_n + tx * ch_s * off_t
        fy = tip1y + ony * ch_s * off_n + ty * ch_s * off_t
        fr = max(1.4, ch_s * r_m)
        drops.append(
            f'<circle cx="{fx:.2f}" cy="{fy:.2f}" r="{fr:.2f}" '
            f'fill="{hi_col if d_i % 2 == 0 else foam_col}" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.38:.2f}" opacity="0.88"/>'
        )
    return (
        f'<path d="{d_claw}" fill="{foam_col}" fill-opacity="0.86" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.68:.2f}" stroke-linejoin="round"/>'
        f'<path d="{d_fold}" fill="none" stroke="{teal_col}" '
        f'stroke-width="{ink_w * 0.56:.2f}" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="{d_rim}" fill="none" stroke="{CREAM_CORE}" '
        f'stroke-width="{ink_w * 0.42:.2f}" stroke-linecap="round" opacity="0.84"/>'
        f'{"".join(drops)}'
    )



def _sumi_tapered_ribbon_path(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    half_in: Sequence[float],
    notch_seed: int = 11,
    notch_depth: float = 0.28,
) -> str:
    """Build an organic calligraphic tapered sumi-e brushwork polygon with asymmetric dry-brush notches.

    Keeps the leading outer blade edge razor-crisp while concentrating dry-brush bristle
    notches along the entry tail and trailing inner margin for authentic calligraphy.
    """
    n = len(spine)
    if n < 3:
        return ""
    out_pts: List[Tuple[float, float]] = []
    in_pts: List[Tuple[float, float]] = []
    for i in range(n):
        s = i / float(max(1, n - 1))
        sx, sy = spine[i]
        nx, ny = normals[i]
        ho = half_out[i]
        hi = half_in[i]
        # Feather dry-brush notches strongly near tail (s < 0.45), subtly along mid-crest
        tail_weight = 1.0 - 0.55 * s
        if 0.05 < s < 0.86 and i % 4 == 1:
            n_cut = 1.0 - notch_depth * 0.65 * tail_weight * (0.40 + 0.60 * _hash01(i, notch_seed))
            ho *= n_cut
        if 0.06 < s < 0.88 and i % 3 == 2:
            n_cut_in = 1.0 - notch_depth * 0.92 * tail_weight * (0.45 + 0.55 * _hash01(i, notch_seed + 13))
            hi *= n_cut_in
        out_pts.append((sx + nx * ho, sy + ny * ho))
        in_pts.append((sx - nx * hi, sy - ny * hi))

    parts = [f"M {out_pts[0][0]:.2f} {out_pts[0][1]:.2f}"]
    for x, y in out_pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    for x, y in reversed(in_pts):
        parts.append(f"L {x:.2f} {y:.2f}")
    parts.append("Z")
    return " ".join(parts)


def _sepia_ink_contour_edges(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    half_out: Sequence[float],
    half_in: Sequence[float],
    ink_w: float,
    outer_col: str = INK_SEPIA,
    rim_col: str = GOLD_LIGHT,
    inner_col: str = INK_SEPIA,
) -> str:
    """Crisp 4-stage tapered warm-sepia ink contour edges + dual sunlit gold/cream brushwork rim."""
    n = len(spine)
    if n < 5:
        return ""
    elems: List[str] = []
    # Leading outer warm-sepia calligraphic ink contour (4-stage pressure taper: feather -> rise -> bold belly -> whip tip)
    seg_specs = (
        (0, int(n * 0.24), 0.72, 0.66, True),
        (int(n * 0.20), int(n * 0.46), 1.18, 0.86, False),
        (int(n * 0.42), int(n * 0.80), 1.62, 0.94, False),
        (int(n * 0.76), n - 1, 0.82, 0.88, False),
    )
    for i0, i1, sw_m, op, dashed in seg_specs:
        i0 = max(0, min(n - 2, i0))
        i1 = max(i0 + 1, min(n - 1, i1))
        pts = [
            f"{spine[i][0] + normals[i][0] * half_out[i] * 1.03:.2f},"
            f"{spine[i][1] + normals[i][1] * half_out[i] * 1.03:.2f}"
            for i in range(i0, i1 + 1)
        ]
        dash = f' stroke-dasharray="{ink_w * 4.2:.1f} {ink_w * 2.0:.1f}"' if dashed else ""
        elems.append(
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{outer_col}" '
            f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{op:.2f}"{dash}/>'
        )

    # Crisp warm-gold calligraphic rim highlight hugging just inside leading contour (tapered belly)
    rim_pts = [
        f"{spine[i][0] + normals[i][0] * half_out[i] * 0.85:.2f},"
        f"{spine[i][1] + normals[i][1] * half_out[i] * 0.85:.2f}"
        for i in range(max(1, int(n * 0.16)), n - 1)
    ]
    if len(rim_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(rim_pts)}" fill="none" stroke="{rim_col}" '
            f'stroke-width="{ink_w * 0.78:.2f}" stroke-linecap="round" opacity="0.90"/>'
        )
    # Specular cream-gold crest glint along peak brushwork belly
    glint_i0 = max(1, int(n * 0.42))
    glint_i1 = max(glint_i0 + 1, min(n - 1, int(n * 0.88)))
    glint_pts = [
        f"{spine[i][0] + normals[i][0] * half_out[i] * 0.78:.2f},"
        f"{spine[i][1] + normals[i][1] * half_out[i] * 0.78:.2f}"
        for i in range(glint_i0, glint_i1 + 1)
    ]
    if len(glint_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(glint_pts)}" fill="none" stroke="{CREAM_CORE}" '
            f'stroke-width="{ink_w * 0.44:.2f}" stroke-linecap="round" opacity="0.88"/>'
        )

    # Trailing inner warm-sepia dry-brush contour (tapered broken calligraphic dash + gold filigree accent)
    in_pts = [
        f"{spine[i][0] - normals[i][0] * half_in[i] * 1.02:.2f},"
        f"{spine[i][1] - normals[i][1] * half_in[i] * 1.02:.2f}"
        for i in range(max(1, int(n * 0.08)), max(2, int(n * 0.92)))
    ]
    if len(in_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(in_pts)}" fill="none" stroke="{inner_col}" '
            f'stroke-width="{ink_w * 0.98:.2f}" stroke-linecap="round" '
            f'stroke-dasharray="{ink_w * 7.6:.1f} {ink_w * 2.6:.1f} {ink_w * 3.8:.1f} {ink_w * 2.2:.1f}" '
            f'opacity="0.80"/>'
        )
    in_gold_pts = [
        f"{spine[i][0] - normals[i][0] * half_in[i] * 0.82:.2f},"
        f"{spine[i][1] - normals[i][1] * half_in[i] * 0.82:.2f}"
        for i in range(max(1, int(n * 0.24)), max(2, int(n * 0.84)))
    ]
    if len(in_gold_pts) >= 2:
        elems.append(
            f'<polyline points="{" ".join(in_gold_pts)}" fill="none" stroke="{GOLD_ANTIQUE}" '
            f'stroke-width="{ink_w * 0.46:.2f}" stroke-linecap="round" '
            f'stroke-dasharray="{ink_w * 5.2:.1f} {ink_w * 3.4:.1f}" opacity="0.68"/>'
        )
    return "".join(elems)


def _dry_brush_streaks_and_notches(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    w: float,
    ink_col: str,
    mid_col: str,
    hi_col: str,
    ink_w: float,
    t_c: float,
    seed: int = 19,
) -> str:
    """Demon Slayer / Ufotable sumi-e split dry-brush bristle streaks, feathered tail wisps, and ink splatter."""
    n = len(spine) - 1
    if n < 4:
        return ""
    elems: List[str] = []
    # 8 variable-weight sumi-e split-bristle hairlines (warm-sepia + mid + highlight streaks)
    specs = (
        (0.86, 0.03, 0.95, INK_SEPIA, 0.96, 0.84, True),
        (0.68, 0.08, 0.98, hi_col, 0.68, 0.86, False),
        (0.50, 0.04, 0.90, mid_col, 0.58, 0.74, True),
        (0.32, 0.12, 0.96, INK_SEPIA, 0.44, 0.54, True),
        (0.16, 0.14, 0.94, hi_col, 0.52, 0.80, False),
        (-0.18, 0.06, 0.88, INK_SEPIA, 0.74, 0.76, True),
        (-0.38, 0.10, 0.92, mid_col, 0.58, 0.68, True),
        (-0.54, 0.16, 0.84, ink_col, 0.48, 0.60, True),
    )
    for b_i, (off_f, s0, s1, col, sw_m, op, dashed) in enumerate(specs):
        pts: List[str] = []
        i0 = max(0, int(round(s0 * n)))
        i1 = min(n, int(round(s1 * n)))
        for i in range(i0, i1 + 1):
            s = i / float(n)
            env = math.sin(math.pi * (s ** 0.72))
            # Split-bristle fan near entry tail, sharpening cleanly toward blade tip
            splay = 1.0 + 0.28 * max(0.0, 1.0 - s * 2.5) * (1.0 if b_i % 2 == 0 else -0.55)
            jitter = math.sin(s * 21.0 + b_i * 1.9 - t_c * 8.0) * 0.065
            off = w * (off_f * splay + jitter) * env
            px = spine[i][0] + normals[i][0] * off
            py = spine[i][1] + normals[i][1] * off
            pts.append(f"{px:.2f},{py:.2f}")
        if len(pts) >= 2:
            dash_attr = ""
            if dashed:
                da = w * (0.34 + 0.22 * _hash01(b_i, seed))
                db = w * (0.11 + 0.11 * _hash01(b_i, seed + 5))
                dc = w * (0.16 + 0.13 * _hash01(b_i, seed + 9))
                dash_attr = f' stroke-dasharray="{da:.1f} {db:.1f} {dc:.1f} {db:.1f}"'
            elems.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" '
                f'opacity="{op:.2f}"{dash_attr}/>'
            )

    # 6 split-bristle dry-brush feather wisps fanning off the entry tail
    tx = spine[1][0] - spine[0][0]
    ty = spine[1][1] - spine[0][1]
    tmag = math.hypot(tx, ty) or 1.0
    tx, ty = tx / tmag, ty / tmag
    for f_i in range(6):
        idx = min(n, 1 + (f_i // 2))
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        side = 1.0 if f_i % 2 == 0 else -1.0
        wisp_len = w * (0.50 + 0.42 * _hash01(f_i, seed + 21))
        x1 = sx + nx * side * w * (0.12 + 0.11 * f_i)
        y1 = sy + ny * side * w * (0.12 + 0.11 * f_i)
        cx_w = x1 - tx * wisp_len * 0.52 + nx * side * w * 0.12
        cy_w = y1 - ty * wisp_len * 0.52 + ny * side * w * 0.12
        x2 = x1 - tx * wisp_len + nx * side * w * (0.18 + 0.05 * f_i)
        y2 = y1 - ty * wisp_len + ny * side * w * (0.18 + 0.05 * f_i)
        wcol = INK_SEPIA if f_i % 3 == 0 else (mid_col if f_i % 3 == 1 else hi_col)
        elems.append(
            f'<path d="M {x1:.2f} {y1:.2f} Q {cx_w:.2f} {cy_w:.2f} {x2:.2f} {y2:.2f}" '
            f'fill="none" stroke="{wcol}" '
            f'stroke-width="{max(0.9, ink_w * (0.72 - 0.08 * f_i)):.2f}" '
            f'stroke-linecap="round" opacity="0.74"/>'
        )

    # Restraint-calibrated sumi-e flung ink & highlight droplets along outer leading edge
    for k in range(10):
        s_d = _lerp(0.20, 0.96, k / 9.0)
        idx = min(n, max(0, int(round(s_d * n))))
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        side = 1.0 if k % 4 != 3 else -0.74
        dist = w * (0.68 + 0.42 * _hash01(k, seed + 37)) * math.sin(math.pi * (s_d ** 0.72))
        dx = sx + nx * side * dist
        dy = sy + ny * side * dist
        dr = max(1.1, w * (0.030 + 0.036 * _hash01(k, seed + 41)))
        col_d = INK_SEPIA if k % 3 == 0 else (mid_col if k % 3 == 1 else hi_col)
        elems.append(
            f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{dr:.2f}" '
            f'fill="{col_d}" stroke="none" opacity="{0.60 + 0.24 * _hash01(k, seed + 43):.2f}"/>'
        )
    return "".join(elems)


def _floating_ivory_embers(
    spine: Sequence[Tuple[float, float]],
    normals: Sequence[Tuple[float, float]],
    w: float,
    ink_w: float,
    t_c: float,
    core_col: str = CREAM_CORE,
    mid_col: str = GOLD_LIGHT,
    rim_col: str = VERMILION,
    count: int = 16,
    seed: int = 83,
) -> str:
    """Floating warm-ivory embers and sunlit dust sparks drifting off a brushwork slash."""
    n = len(spine) - 1
    if n < 2:
        return ""
    elems: List[str] = []
    for i in range(count):
        s_e = _lerp(0.08, 0.96, i / float(max(1, count - 1)))
        idx = min(n, max(0, int(round(s_e * n))))
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        side = 1.0 if i % 3 != 2 else -0.72
        drift = w * (0.48 + 0.85 * _hash01(i, seed)) * (0.7 + 0.3 * math.sin(t_c * 6.0 + i))
        ex = sx + nx * side * drift + math.cos(i * 1.7 + t_c * 5.0) * w * 0.14
        ey = sy + ny * side * drift - w * (0.12 + 0.24 * _hash01(i, seed + 7))
        er = max(1.6, w * (0.046 + 0.052 * _hash01(i, seed + 13)))
        op = 0.62 + 0.34 * math.sin(math.pi * s_e + t_c * 4.0)
        op = _clamp(op, 0.35, 0.96)
        if i % 3 == 0:
            # Bright warm-ivory diamond ember
            elems.append(
                f'<polygon points="{ex:.2f},{ey - er * 1.55:.2f} {ex + er * 0.82:.2f},{ey:.2f} '
                f'{ex:.2f},{ey + er * 1.15:.2f} {ex - er * 0.82:.2f},{ey:.2f}" '
                f'fill="{core_col}" stroke="{rim_col}" stroke-width="{ink_w * 0.38:.2f}" opacity="{op:.2f}"/>'
            )
        elif i % 3 == 1:
            # Soft warm-gold glowing mote with warm-ivory center
            elems.append(
                f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="{er * 1.15:.2f}" '
                f'fill="{mid_col}" opacity="{op * 0.45:.2f}"/>'
                f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="{er * 0.62:.2f}" '
                f'fill="{core_col}" opacity="{op:.2f}"/>'
            )
        else:
            # Tapered spark streak
            ang = math.degrees(math.atan2(ny * side, nx * side)) + (i % 5 - 2) * 12.0
            x2, y2 = _polar(ex, ey, er * 2.6, ang)
            elems.append(
                f'<line x1="{ex:.2f}" y1="{ey:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                f'stroke="{core_col}" stroke-width="{max(1.2, er * 0.55):.2f}" '
                f'stroke-linecap="round" opacity="{op:.2f}"/>'
            )
    return "".join(elems)


def _sacred_petal_motes_svg(
    r: float,
    t_val: float,
    vn: str,
    ink_w: float,
    count: int = 14,
    seed: int = 107,
    min_clear_frac: float = 0.0,
) -> str:
    """Ghibli / Shin-chan drifting sacred lotus petals and sunlit warm-ivory dust motes."""
    elems: List[str] = []
    r_min = max(0.30, _clamp(_finite(min_clear_frac, 0.0), 0.0, 0.76) + 0.09) if min_clear_frac > 0.0 else 0.30
    r_span = max(0.28, 1.08 - r_min)
    for i in range(count):
        u = (_hash01(i, seed) + t_val * (0.48 + 0.24 * (i % 2))) % 1.0
        if vn == "side":
            ang = _lerp(-74.0, 74.0, _hash01(i, seed + 3)) + math.sin(u * 4.0 + i) * 8.0
        else:
            ang = _hash01(i, seed + 3) * 360.0 + t_val * 24.0 + math.sin(u * 3.5 + i) * 10.0
        dist = r * (r_min + r_span * u)
        px, py = _polar(0.0, 0.0, dist, ang)
        if _is_aerial_view(vn):
            _, _psy, _ = _view_ellipse_scales(vn)
            py *= _psy
        op = math.sin(u * math.pi) * 0.90
        if i % 2 == 0:
            # Curved sacred lotus petal tumbling gently in the divine light
            pr = max(3.6, r * (0.036 + 0.022 * _hash01(i, seed + 11)))
            rot = ang + u * 110.0 + i * 29.0
            p_col = LOTUS_BLUSH if i % 4 == 0 else (LOTUS_ROSE if i % 4 == 2 else GOLD_LIGHT)
            elems.append(
                f'<g transform="translate({px:.2f} {py:.2f}) rotate({rot:.1f})" opacity="{op:.2f}">'
                f'<path d="M {-pr:.2f} 0 Q {-pr * 0.15:.2f} {-pr * 0.68:.2f} {pr:.2f} 0 '
                f'Q {-pr * 0.15:.2f} {pr * 0.58:.2f} {-pr:.2f} 0 Z" '
                f'fill="{p_col}" stroke="{INK}" stroke-width="{ink_w * 0.45:.2f}"/>'
                f'<line x1="{-pr * 0.62:.2f}" y1="0" x2="{pr * 0.52:.2f}" y2="0" '
                f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.30:.2f}" opacity="0.78"/>'
                f'</g>'
            )
        else:
            # Soft Ghibli sunlit warm-ivory bokeh dust mote
            mr = max(1.8, r * (0.015 + 0.014 * _hash01(i, seed + 19)))
            elems.append(
                f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{mr * 1.9:.2f}" '
                f'fill="{GOLD_LIGHT}" opacity="{op * 0.36:.2f}"/>'
                f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{mr:.2f}" '
                f'fill="{CREAM_CORE}" opacity="{op:.2f}"/>'
            )
    return "".join(elems)


def _mantra_halo_ring_svg(
    r: float,
    t_val: float,
    ink_w: float,
    primary_col: str,
    accent_col: str,
    ink_col: str,
) -> str:
    """Concentric hand-drawn crayon Mantra Halo with stylized calligraphic akshara glyphs."""
    elems: List[str] = []
    # Dual hand-drawn crayon halo bands
    d_out = _wobble_ring_path(0.0, 0.0, r * 0.86, 36, r * 0.012, t_val * 2.4)
    d_in = _wobble_ring_path(0.0, 0.0, r * 0.68, 32, r * 0.010, -t_val * 2.0)
    elems.append(
        f'<path d="{d_out}" fill="none" stroke="{ink_col}" stroke-width="{ink_w * 1.15:.2f}" opacity="0.58"/>'
    )
    elems.append(
        f'<path d="{d_out}" fill="none" stroke="{primary_col}" stroke-width="{ink_w * 0.85:.2f}" opacity="0.82"/>'
    )
    elems.append(
        f'<path d="{d_in}" fill="none" stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.72:.2f}" '
        f'stroke-dasharray="{r * 0.10:.1f} {r * 0.07:.1f}" opacity="0.78"/>'
    )

    # 16 stylized calligraphic mantra glyphs (shirorekha top bar + curved stroke + sacred bindu)
    n_glyphs = 16
    r_g = r * 0.77
    gs = max(4.2, r * 0.055)
    for g_i in range(n_glyphs):
        ang = (360.0 / n_glyphs) * g_i + t_val * 22.0
        gx, gy = _polar(0.0, 0.0, r_g, ang)
        op = 0.62 + 0.30 * math.sin(t_val * 2.0 * math.pi + g_i * 0.85)
        col_g = CREAM_CORE if g_i % 2 == 0 else accent_col
        # Stylized Devanagari-inspired calligraphic glyph rotated tangentially
        elems.append(
            f'<g transform="translate({gx:.2f} {gy:.2f}) rotate({ang + 90.0:.1f})" opacity="{op:.2f}">'
            f'<line x1="{-gs * 0.65:.2f}" y1="{-gs * 0.48:.2f}" x2="{gs * 0.65:.2f}" y2="{-gs * 0.48:.2f}" '
            f'stroke="{col_g}" stroke-width="{ink_w * 0.62:.2f}" stroke-linecap="round"/>'
            f'<path d="M {-gs * 0.25:.2f} {-gs * 0.44:.2f} Q {gs * 0.42:.2f} {-gs * 0.06:.2f} '
            f'{-gs * 0.12:.2f} {gs * 0.46:.2f}" fill="none" stroke="{col_g}" '
            f'stroke-width="{ink_w * 0.58:.2f}" stroke-linecap="round"/>'
            f'<circle cx="{gs * 0.36:.2f}" cy="{-gs * 0.76:.2f}" r="{max(1.1, gs * 0.14):.2f}" fill="{CREAM_CORE}"/>'
            f'</g>'
        )
    return "".join(elems)


# ---------------------------------------------------------------------------
# 4. EFFECT 1: DIVINE MANDALA SEAL (+ GOD-RAYS & DOMAIN EXPANSION)
# ---------------------------------------------------------------------------

def divine_light_rays(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 220.0,
    style: str = "brahmastra",
    view: str = "front",
    uid: str = "ray",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.40,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Volumetric celestial god-rays and sunlit sacred dust motes across front/3/4/side views.

    When `face_safe=True` (default), enforces an analytical center face-clearance pocket of
    radius `radius * face_clearance_ratio` (default 0.40) so rays and halo bloom frame the
    deity cleanly without washing out facial linework across `front`, `3/4`, and `side`.
    """
    uid = _w3_uid(uid, "ray")
    p = _sanitize_uid(uid, "ray")
    spec = DIVINE_MANDALA_STYLES.get(style, DIVINE_MANDALA_STYLES["brahmastra"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    r = max(32.0, _finite(radius, 220.0))
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    cr = _resolve_face_clearance(face_safe, face_clearance_ratio)
    boil_step, t_boil = _boil_step_12hz(t_val, 12.0)

    halo_inner = str(spec["halo_inner"])
    halo_mid = str(spec["halo_mid"])
    halo_outer = str(spec["halo_outer"])
    ink_w = max(1.2, r * 0.010)
    rot = t_val * 28.0

    # Analytical face-safe radial clearance pocket: 0.00..0.02 inside face_clearance_ratio,
    # rising smoothly into a warm-crayon golden corona outside the deity's head/crown zone
    if cr > 0.0:
        b_clear = int(round(_clamp(cr * 82.0, 14.0, 58.0)))
        b_peak = int(round(_clamp(b_clear + 20.0, 36.0, 74.0)))
        v_clear = int(round(_clamp((cr / 1.24) * 100.0, 16.0, 56.0)))
        v_peak = int(round(_clamp(v_clear + 22.0, 40.0, 76.0)))
        bm_clear = int(round(_clamp((cr / 1.18) * 100.0, 18.0, 58.0)))
        bm_peak = int(round(_clamp(bm_clear + 16.0, 36.0, 72.0)))
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="{b_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.02"/>'
            f'<stop offset="{b_peak}%" stop-color="{GOLD_LIGHT}" stop-opacity="0.38"/>'
            f'<stop offset="{min(88, b_peak + 20)}%" stop-color="{halo_mid}" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )
    else:
        v_clear, v_peak, bm_clear, bm_peak = 24, 48, 22, 40
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.12"/>'
            f'<stop offset="36%" stop-color="{GOLD_LIGHT}" stop-opacity="0.34"/>'
            f'<stop offset="70%" stop-color="{halo_mid}" stop-opacity="0.20"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )

    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_bloom" cx="50%" cy="50%" r="50%">{bloom_stops}</radialGradient>'
        f'<radialGradient id="{p}_veil" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r * 1.24:.2f}">'
        f'<stop offset="{v_clear}%" stop-color="{GOLD_LIGHT}" stop-opacity="0.0"/>'
        f'<stop offset="{v_peak}%" stop-color="{SAFFRON}" stop-opacity="0.26"/>'
        f'<stop offset="82%" stop-color="{halo_outer}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{p}_beam" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r * 1.18:.2f}">'
        f'<stop offset="{bm_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'<stop offset="{bm_peak}%" stop-color="{CREAM_CORE}" stop-opacity="0.54"/>'
        f'<stop offset="72%" stop-color="{GOLD_LIGHT}" stop-opacity="0.30"/>'
        f'<stop offset="88%" stop-color="{halo_mid}" stop-opacity="0.12"/>'
        f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    elems: List[str] = [defs]
    aerial_sy = float(ap["halo_sy"])
    aerial_depth_dy = float(ap["depth_dy_frac"])
    bloom_rx = r * (0.62 if vn == "side" else (0.82 if vn == "3/4" else 1.00))
    bloom_ry = r * (aerial_sy if ap["is_aerial"] else 1.00)
    elems.append(f'<ellipse cx="0" cy="0" rx="{bloom_rx * 1.06:.2f}" ry="{bloom_ry * 1.04:.2f}" fill="url(#{p}_bloom)" stroke="none"/>')
    if ap["is_aerial"]:
        # Grounded overhead hollow light-pool ring projected onto the battlefield plane
        elems.append(
            f'<ellipse cx="0" cy="{r * aerial_depth_dy * 1.15:.2f}" rx="{r * 0.88:.2f}" '
            f'ry="{r * 0.88 * float(ap["ground_sy"]) * 0.66:.2f}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.82:.2f}" stroke-dasharray="{r * 0.12:.1f} {r * 0.09:.1f}" opacity="0.34"/>'
        )

    # Volumetric fan rays — dual-layered warm-crayon translucency starting cleanly outside face pocket
    ray_fan_elems: List[str] = []
    n_beams = 16 if vn != "side" else 11
    r_in_base = r * (max(cr * (0.94 if vn == "side" else 1.04), 0.30 if vn == "side" else 0.34) if cr > 0.0 else 0.24)
    for i in range(n_beams):
        if vn == "side":
            ang = _lerp(-78.0, 78.0, i / max(1, n_beams - 1)) + math.sin(t_val * 2.0 * math.pi + i) * 3.0
        else:
            ang = (360.0 / n_beams) * i + rot
        is_major = (i % 2 == 0)
        boil_m = 1.0 + _boil_jitter(i, boil_step, 17, 0.08)
        pulse = (0.74 + 0.26 * math.sin(t_boil * 2.0 * math.pi * 2.0 + i * 0.85)) * boil_m
        r_in = r_in_base
        r_out = r * (1.16 if is_major else 0.92) * (0.92 + 0.10 * pulse)
        half_deg = 5.4 if is_major else 2.7
        if is_major:
            vh = half_deg * 1.65
            v1 = _polar(0.0, 0.0, r_in, ang - vh * 0.38)
            v2 = _polar(0.0, 0.0, r_in, ang + vh * 0.38)
            v3 = _polar(0.0, 0.0, r_out * 1.04, ang + vh)
            v4 = _polar(0.0, 0.0, r_out * 1.08, ang)
            v5 = _polar(0.0, 0.0, r_out * 1.04, ang - vh)
            vpts = (
                f"{v1[0]:.2f},{v1[1]:.2f} {v5[0]:.2f},{v5[1]:.2f} "
                f"{v4[0]:.2f},{v4[1]:.2f} {v3[0]:.2f},{v3[1]:.2f} {v2[0]:.2f},{v2[1]:.2f}"
            )
            ray_fan_elems.append(
                f'<polygon points="{vpts}" fill="url(#{p}_veil)" stroke="none" '
                f'opacity="{0.62 * pulse:.2f}"/>'
            )
        p1 = _polar(0.0, 0.0, r_in, ang - half_deg * 0.40)
        p2 = _polar(0.0, 0.0, r_in, ang + half_deg * 0.40)
        p3 = _polar(0.0, 0.0, r_out, ang + half_deg)
        p4 = _polar(0.0, 0.0, r_out * 1.06, ang)
        p5 = _polar(0.0, 0.0, r_out, ang - half_deg)
        pts = (
            f"{p1[0]:.2f},{p1[1]:.2f} {p5[0]:.2f},{p5[1]:.2f} "
            f"{p4[0]:.2f},{p4[1]:.2f} {p3[0]:.2f},{p3[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
        )
        ray_fan_elems.append(
            f'<polygon points="{pts}" fill="url(#{p}_beam)" stroke="none" '
            f'opacity="{(0.54 if is_major else 0.30) * pulse:.2f}"/>'
        )
        if is_major:
            fx1, fy1 = _polar(0.0, 0.0, max(r_in + r * 0.04, r * 0.46), ang)
            fx2, fy2 = _polar(0.0, 0.0, r_out * 0.96, ang)
            ray_fan_elems.append(
                f'<line x1="{fx1:.2f}" y1="{fy1:.2f}" x2="{fx2:.2f}" y2="{fy2:.2f}" '
                f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.78:.2f}" '
                f'stroke-linecap="round" opacity="{0.44 * pulse:.2f}"/>'
            )
            ray_fan_elems.append(
                _dry_brush_ray_taper_svg(
                    r_in, r_out, ang, half_deg, ink_w, boil_step,
                    seed=211 + i * 7, accent_col=GOLD_LIGHT, opacity=0.46 * pulse,
                )
            )
    if ap["is_aerial"]:
        elems.append(f'<g transform="scale(1.00 {aerial_sy:.3f})">{"".join(ray_fan_elems)}</g>')
    else:
        elems.append("".join(ray_fan_elems))

    # Concentric warm-gold & sepia-accented sunbeam shimmer rings outside face-clearance pocket
    view_tf = _view_foreshorten_transform(vn, camera_pitch_deg)
    r_inner_ring = r * max(0.46, cr + 0.07)
    r_mid_ring = r * max(0.64, cr + 0.22)
    r_outer_ring = r * max(0.78, cr + 0.36)
    ring_elems: List[str] = [
        f'<circle cx="0" cy="0" r="{r_outer_ring:.2f}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.56:.2f}" stroke-dasharray="{r * 0.16:.1f} {r * 0.14:.1f}" opacity="0.34"/>',
        f'<circle cx="0" cy="0" r="{r_mid_ring:.2f}" fill="none" stroke="{GOLD_LIGHT}" '
        f'stroke-width="{ink_w * 0.92:.2f}" stroke-dasharray="{r * 0.14:.1f} {r * 0.10:.1f}" opacity="0.68"/>',
        f'<circle cx="0" cy="0" r="{r_inner_ring:.2f}" fill="none" stroke="{CREAM_CORE}" '
        f'stroke-width="{ink_w * 0.68:.2f}" opacity="0.52"/>',
    ]
    for arc_i in range(4):
        aa0 = arc_i * 90.0 + rot * 0.6 + _boil_jitter(arc_i, boil_step, 23, 2.2)
        d_tap = _tapered_sepia_arc_wedge(
            0.0, 0.0, r_mid_ring, aa0, aa0 + 34.0,
            w_belly=ink_w * 1.28, steps=8, boil_step=boil_step, seed=29 + arc_i,
        )
        ring_elems.append(f'<path d="{d_tap}" fill="{INK_SEPIA}" stroke="none" opacity="0.62"/>')
    if ap["is_aerial"]:
        ring_elems.append(
            f'<circle cx="0" cy="{r * aerial_depth_dy:.2f}" r="{r_outer_ring:.2f}" fill="none" '
            f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.05:.2f}" opacity="0.46"/>'
        )
    ring_elems.append(
        _sepia_filigree_ring_svg(r_outer_ring, t_boil, ink_w, boil_step, seed=241, arches=12, accent_col=GOLD_LIGHT, opacity=0.62)
    )
    halo_inner_svg = "".join(ring_elems)
    if view_tf:
        elems.append(f'<g transform="{view_tf}">{halo_inner_svg}</g>')
    else:
        elems.append(halo_inner_svg)

    # Drifting sacred lotus petals & sunlit warm-ivory dust motes strictly outside face pocket
    elems.append(_sacred_petal_motes_svg(r, t_val, vn, ink_w, count=14, seed=91, min_clear_frac=cr))

    return f'<g id="{p}_root" transform="translate({cx:.2f} {cy:.2f})">{"".join(elems)}</g>'


def divine_mandala_seal(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 140.0,
    style: str = "brahmastra",
    uid: str = "mnd",
    view: str = "front",
    domain_expansion: bool = True,
    face_safe: bool = True,
    face_clearance_ratio: float = 0.40,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Rotating multi-ring sacred geometric yantra / lotus chakra seal with god-rays & domain rings.

    Scales in smoothly and counter-rotates its outer lotus/blade ring, volumetric celestial
    god-rays, golden mandala domain-expansion perimeter rings, warm-gold concentric shimmer
    filigree, and inner star-triangle yantra with `t`. Supports `front`, `3/4`, and `side` views.

    Args:
        cx, cy: Center coordinates of the mandala seal.
        t: Animation progress in [0.0, 1.0] (also wraps smoothly beyond 1.0).
        radius: Outer nominal radius of the seal in SVG units.
        style: One of "brahmastra", "sudarshana", "pashupata", "shakti".
        uid: Unique prefix for all `<defs>` IDs in the returned fragment.
        view: Camera angle — "front" (default), "3/4", or "side".
        domain_expansion: If True, adds expanding golden mandala domain-expansion rings.

    Returns:
        Self-contained SVG `<g>` fragment string.
    """
    uid = _w3_uid(uid, "mnd")
    p = _sanitize_uid(uid, "mnd")
    spec = DIVINE_MANDALA_STYLES.get(style, DIVINE_MANDALA_STYLES["brahmastra"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    t_clamped = _clamp01(t_val)
    r = max(24.0, _finite(radius, 140.0))
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    view_tf = _view_foreshorten_transform(vn, camera_pitch_deg)

    # Scale-in with gentle overshoot during entry, then breathing pulse
    if t_clamped < 0.28:
        sc = 0.36 + 0.64 * _ease_out_back(t_clamped / 0.28)
    else:
        sc = 1.0 + 0.025 * math.sin(t_val * 2.0 * math.pi)
    master_opacity = _lerp(0.62, 0.98, _ease_out_cubic(min(1.0, t_clamped / 0.20 + 0.15)))

    boil_step, t_boil = _boil_step_12hz(t_val, 12.0)
    deg_outer = t_val * 90.0
    deg_mid = -t_val * 135.0
    deg_inner = t_val * 180.0
    deg_shimmer = -t_val * 54.0 + _boil_jitter(3, boil_step, 41, 1.4)
    ink_w = max(1.3, r * 0.015)

    halo_inner = str(spec["halo_inner"])
    halo_mid = str(spec["halo_mid"])
    halo_outer = str(spec["halo_outer"])
    petal_light = str(spec["petal_light"])
    petal_mid = str(spec["petal_mid"])
    petal_deep = str(spec["petal_deep"])
    yantra_light = str(spec["yantra_light"])
    yantra_mid = str(spec["yantra_mid"])
    yantra_deep = str(spec["yantra_deep"])
    accent = str(spec["accent"])
    ink_col = str(spec["ink"])
    n_petals = int(spec["petals"])
    is_serrated = bool(spec["serrated"])
    star_pts = int(spec["star_points"])

    cr = _resolve_face_clearance(face_safe, face_clearance_ratio)
    # v67 Track B Analytical Face-Safe radial center-clearance pocket: 0.00..0.02 inside face_clearance_ratio
    # so mandala halos and yantra geometry frame deity faces & crowns cleanly across front/3/4/side
    if cr > 0.0:
        h_clear = int(round(_clamp((cr / 1.62) * 100.0 + 12.0, 26.0, 56.0)))
        h_peak = int(round(_clamp(h_clear + 20.0, 48.0, 78.0)))
        rg_clear = int(round(_clamp(max(38.0, (cr / 1.72) * 100.0 + 18.0), 38.0, 62.0)))
        halo_stops = (
            f'<stop offset="0%" stop-color="{halo_inner}" stop-opacity="0.0"/>'
            f'<stop offset="{h_clear}%" stop-color="{halo_inner}" stop-opacity="0.02"/>'
            f'<stop offset="{h_peak}%" stop-color="{GOLD_LIGHT}" stop-opacity="0.40"/>'
            f'<stop offset="{min(88, h_peak + 16)}%" stop-color="{halo_mid}" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )
        core_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="76%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="100%" stop-color="{yantra_mid}" stop-opacity="0.08"/>'
        )
    else:
        rg_clear = 36
        halo_stops = (
            f'<stop offset="0%" stop-color="{halo_inner}" stop-opacity="0.12"/>'
            f'<stop offset="46%" stop-color="{GOLD_LIGHT}" stop-opacity="0.34"/>'
            f'<stop offset="78%" stop-color="{halo_mid}" stop-opacity="0.20"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )
        core_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.13"/>'
            f'<stop offset="62%" stop-color="{yantra_mid}" stop-opacity="0.10"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0.0"/>'
        )
    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_halo" cx="50%" cy="50%" r="50%">{halo_stops}</radialGradient>'
        f'<radialGradient id="{p}_raygrad" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r * 1.72:.2f}">'
        f'<stop offset="{rg_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'<stop offset="{min(76, rg_clear + 16)}%" stop-color="{CREAM_CORE}" stop-opacity="0.50"/>'
        f'<stop offset="82%" stop-color="{GOLD_LIGHT}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{halo_mid}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{p}_petal" cx="50%" cy="50%" r="50%">'
        f'<stop offset="32%" stop-color="{petal_deep}" stop-opacity="0.72"/>'
        f'<stop offset="68%" stop-color="{petal_mid}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{petal_light}" stop-opacity="0.88"/>'
        f'</radialGradient>'
        f'<linearGradient id="{p}_yantra" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{yantra_light}" stop-opacity="0.32"/>'
        f'<stop offset="52%" stop-color="{yantra_mid}" stop-opacity="0.24"/>'
        f'<stop offset="100%" stop-color="{yantra_deep}" stop-opacity="0.30"/>'
        f'</linearGradient>'
        f'<radialGradient id="{p}_core" cx="50%" cy="50%" r="50%">{core_stops}</radialGradient>'
        f'</defs>'
    )

    parts: List[str] = [defs]

    # 1. Volumetric celestial god-rays behind the mandala (view-aware halo footprint incl. aerial pitch)
    aerial_sy = float(ap["halo_sy"])
    aerial_depth_dy = float(ap["depth_dy_frac"])
    halo_r = r * 1.62
    halo_rx = halo_r * (0.64 if vn == "side" else (0.84 if vn == "3/4" else 1.00))
    halo_ry = halo_r * (aerial_sy if ap["is_aerial"] else 1.00)
    parts.append(
        f'<ellipse cx="0" cy="0" rx="{halo_rx:.2f}" ry="{halo_ry:.2f}" fill="url(#{p}_halo)" stroke="none"/>'
    )

    ray_elems: List[str] = []
    n_rays = 24 if vn != "side" else 14
    for i in range(n_rays):
        if vn == "side":
            ang = _lerp(-80.0, 80.0, i / max(1, n_rays - 1)) + math.sin(t_val * 2.0 * math.pi + i) * 2.5
        else:
            ang = (360.0 / n_rays) * i + deg_outer * 0.35
        is_major = (i % 2 == 0)
        boil_pulse = 1.0 + _boil_jitter(i, boil_step, 43, 0.09)
        shimmer_pulse = (0.76 + 0.24 * math.sin(t_boil * 2.0 * math.pi * 2.0 + i * 0.9)) * boil_pulse
        r_in = r * (0.64 if vn == "side" else 0.80)
        r_out = r * (1.58 if is_major else 1.24) * (0.94 + 0.08 * shimmer_pulse)
        if is_major:
            half_deg = 4.2 if vn != "side" else 4.8
            p_b1 = _polar(0.0, 0.0, r_in, ang - half_deg * 0.38)
            p_b2 = _polar(0.0, 0.0, r_in, ang + half_deg * 0.38)
            p_m1 = _polar(0.0, 0.0, r * 1.22, ang - half_deg)
            p_m2 = _polar(0.0, 0.0, r * 1.22, ang + half_deg)
            p_tip = _polar(0.0, 0.0, r_out, ang)
            wedge_pts = (
                f"{p_b1[0]:.2f},{p_b1[1]:.2f} {p_m1[0]:.2f},{p_m1[1]:.2f} "
                f"{p_tip[0]:.2f},{p_tip[1]:.2f} {p_m2[0]:.2f},{p_m2[1]:.2f} "
                f"{p_b2[0]:.2f},{p_b2[1]:.2f}"
            )
            ray_elems.append(
                f'<polygon points="{wedge_pts}" fill="url(#{p}_raygrad)" stroke="none" '
                f'opacity="{0.44 * shimmer_pulse:.2f}"/>'
            )
        x1, y1 = _polar(0.0, 0.0, r * 0.80, ang)
        x2, y2 = _polar(0.0, 0.0, r_out * 0.95, ang)
        sw = ink_w * (1.10 if is_major else 0.65)
        ray_col = CREAM_CORE if is_major else GOLD_LIGHT
        ray_elems.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{ray_col}" stroke-width="{sw:.2f}" stroke-linecap="round" '
            f'opacity="{(0.36 if is_major else 0.20) * shimmer_pulse:.2f}"/>'
        )
        if is_major and i % 4 == 0:
            ray_elems.append(
                _dry_brush_ray_taper_svg(
                    r_in, r_out, ang, 4.2, ink_w, boil_step,
                    seed=313 + i * 5, accent_col=GOLD_LIGHT, opacity=0.40 * shimmer_pulse,
                )
            )
    if ap["is_aerial"]:
        parts.append(f'<g transform="scale(1.00 {aerial_sy:.3f})">{"".join(ray_elems)}</g>')
    else:
        parts.append(f'<g>{"".join(ray_elems)}</g>')

    # Build the foreshortened seal plane (depth-offset golden domain rings + lotus + yantra + bindu)
    disc_parts: List[str] = []

    # 1b. Golden Mandala Domain-Expansion Perimeter Rings (pulsing outward sacred bands)
    if domain_expansion:
        dom_elems: List[str] = []
        for wave_i in range(2):
            u_w = (t_val + wave_i * 0.5) % 1.0
            dom_r = r * (1.06 + 0.44 * _ease_out_cubic(u_w))
            dom_op = math.sin(u_w * math.pi) * 0.82
            dom_d = _undulating_ellipse_wave_path(
                0.0, 0.0, dom_r, dom_r,
                amp=r * (0.026 + _boil_jitter(wave_i, boil_step, 47, 0.006)),
                freq=8, phase=t_boil * 6.0 + wave_i * 2.2, segments=36,
            )
            dom_elems.append(
                f'<path d="{dom_d}" fill="none" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 1.18:.2f}" opacity="{dom_op * 0.70:.2f}"/>'
            )
            dom_elems.append(
                f'<path d="{dom_d}" fill="none" stroke="{GOLD_LIGHT if wave_i == 0 else SAFFRON}" '
                f'stroke-width="{ink_w * 0.78:.2f}" opacity="{dom_op:.2f}"/>'
            )
            # Crisp variable-weight warm-sepia calligraphic taper arcs accenting the domain perimeter
            for tap_i in range(4):
                ta0 = tap_i * 90.0 + deg_outer * 0.45 + wave_i * 45.0
                d_tap = _tapered_sepia_arc_wedge(
                    0.0, 0.0, dom_r * 1.01, ta0, ta0 + 34.0,
                    w_belly=ink_w * 1.75, steps=9, boil_step=boil_step, seed=51 + tap_i + wave_i * 7,
                )
                dom_elems.append(
                    f'<path d="{d_tap}" fill="{INK_SEPIA}" stroke="none" opacity="{dom_op * 0.78:.2f}"/>'
                )
        # Sacred domain glyph ticks around r * 1.24
        tick_r0 = r * 1.20
        tick_r1 = r * 1.28
        for tk in range(24):
            ta = tk * 15.0 + deg_shimmer * 0.6
            tx1, ty1 = _polar(0.0, 0.0, tick_r0, ta)
            tx2, ty2 = _polar(0.0, 0.0, tick_r1, ta)
            tcol = CREAM_CORE if tk % 3 == 0 else GOLD_MID
            dom_elems.append(
                f'<line x1="{tx1:.2f}" y1="{ty1:.2f}" x2="{tx2:.2f}" y2="{ty2:.2f}" '
                f'stroke="{tcol}" stroke-width="{ink_w * (0.95 if tk % 3 == 0 else 0.55):.2f}" '
                f'stroke-linecap="round" opacity="0.76"/>'
            )
        disc_parts.append(f'<g>{"".join(dom_elems)}</g>')

    # 1c. Layered warm-gold concentric mandala shimmer rings (counter-rotating filigree arcs + motes)
    shimmer_elems: List[str] = []
    for ring_idx, (r_frac, n_arcs, arc_span, st_col, sw_m, base_op) in enumerate((
        (1.36, 6, 36.0, GOLD_LIGHT, 1.05, 0.62),
        (1.18, 8, 26.0, CREAM_CORE, 0.85, 0.68),
        (1.08, 12, 16.0, GOLD_MID, 0.72, 0.54),
    )):
        rr = r * r_frac
        shimmer_elems.append(
            f'<circle cx="0" cy="0" r="{rr:.2f}" fill="none" stroke="{st_col}" '
            f'stroke-width="{ink_w * 0.45:.2f}" stroke-dasharray="{r * 0.08:.1f} {r * 0.10:.1f}" '
            f'opacity="{base_op * 0.55:.2f}"/>'
        )
        for a_i in range(n_arcs):
            a0 = (360.0 / n_arcs) * a_i + ring_idx * 19.0 + _boil_jitter(a_i, boil_step, 59 + ring_idx, 1.8)
            a1 = a0 + arc_span
            arc_op = base_op * (0.68 + 0.32 * math.sin(t_boil * 2.0 * math.pi + a_i * 1.1 + ring_idx))
            d_arc = _shimmer_arc_path(0.0, 0.0, rr + _boil_jitter(a_i, boil_step, 61, r * 0.008), a0, a1, steps=8)
            shimmer_elems.append(
                f'<path d="{d_arc}" fill="none" stroke="{st_col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" opacity="{arc_op:.2f}"/>'
            )
    # Orbiting warm-gold shimmer motes
    for m_i in range(12):
        ma = (360.0 / 12.0) * m_i + 15.0
        mr = r * (1.14 + 0.24 * _hash01(m_i, 73))
        mx, my = _polar(0.0, 0.0, mr, ma)
        ms = max(1.6, r * (0.017 + 0.010 * _hash01(m_i, 79)))
        mop = 0.56 + 0.38 * math.sin(t_val * 2.0 * math.pi * 2.0 + m_i * 0.8)
        shimmer_elems.append(
            f'<polygon points="{mx:.2f},{my - ms * 1.4:.2f} {mx + ms * 0.8:.2f},{my:.2f} '
            f'{mx:.2f},{my + ms * 1.4:.2f} {mx - ms * 0.8:.2f},{my:.2f}" '
            f'fill="{CREAM_CORE if m_i % 2 == 0 else GOLD_LIGHT}" stroke="none" opacity="{mop:.2f}"/>'
        )
    disc_parts.append(f'<g transform="rotate({deg_shimmer:.2f})">{"".join(shimmer_elems)}</g>')

    # 2.5D hollow-core depth rim thickness when viewed in 3/4, side, high_angle_40, or birdseye_60
    # (strictly fill="none" so faces & v80 kavacha armours inside the hollow core never wash out)
    if vn in ("3/4", "side"):
        depth_dx = -r * (0.14 if vn == "side" else 0.08)
        disc_parts.append(
            f'<circle cx="{depth_dx:.2f}" cy="0" r="{r * 0.74:.2f}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="{ink_w * 3.0:.2f}" opacity="0.56"/>'
            f'<circle cx="{depth_dx:.2f}" cy="0" r="{r * 0.74:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.25:.2f}" opacity="0.76"/>'
        )
    elif ap["is_aerial"]:
        depth_dy = r * aerial_depth_dy
        disc_parts.append(
            f'<circle cx="0" cy="{depth_dy:.2f}" r="{r * 0.76:.2f}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="{ink_w * 3.4:.2f}" opacity="0.58"/>'
            f'<circle cx="0" cy="{depth_dy:.2f}" r="{r * 0.76:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.40:.2f}" opacity="0.82"/>'
            f'<circle cx="0" cy="{depth_dy * 1.45:.2f}" r="{r * 0.98:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.78:.2f}" '
            f'stroke-dasharray="{r * 0.14:.1f} {r * 0.10:.1f}" opacity="0.46"/>'
        )

    # 2. Outer scalloped lotus petals (or serrated solar blades for Sudarshana)
    outer_elems: List[str] = []
    step = 360.0 / n_petals
    r_base = r * 0.68
    r_tip = r * (1.06 if is_serrated else 1.0)
    for i in range(n_petals):
        a0 = i * step
        a_mid = a0 + step * 0.5
        a_l = a0 + step * 0.08
        a_r = a0 + step * 0.92
        bx1, by1 = _polar(0.0, 0.0, r_base, a_l)
        bx2, by2 = _polar(0.0, 0.0, r_base, a_r)
        if is_serrated:
            tip_a = a_mid + step * 0.42
            tx, ty = _polar(0.0, 0.0, r_tip, tip_a)
            c1x, c1y = _polar(0.0, 0.0, r * 0.94, a_l + step * 0.16)
            c2x, c2y = _polar(0.0, 0.0, r * 0.84, a_r + step * 0.22)
            d = (
                f"M {bx1:.2f} {by1:.2f} "
                f"Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f} "
                f"Q {c2x:.2f} {c2y:.2f} {bx2:.2f} {by2:.2f} Z"
            )
            outer_elems.append(
                f'<path d="{d}" fill="url(#{p}_petal)" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 0.72:.2f}" stroke-linejoin="round"/>'
            )
            # Variable-weight warm-sepia leading calligraphy taper + sunlit-gold rim highlight
            outer_elems.append(
                f'<path d="M {bx1:.2f} {by1:.2f} Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f}" '
                f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.52:.2f}" '
                f'stroke-linecap="round" opacity="0.92"/>'
            )
            outer_elems.append(
                f'<path d="M {bx1:.2f} {by1:.2f} Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{ink_w * 0.64:.2f}" '
                f'stroke-linecap="round" opacity="0.86"/>'
            )
            hx1, hy1 = _polar(0.0, 0.0, r * 0.75, a_l + step * 0.18)
            hx2, hy2 = _polar(0.0, 0.0, r * 0.96, tip_a - step * 0.08)
            outer_elems.append(
                f'<line x1="{hx1:.2f}" y1="{hy1:.2f}" x2="{hx2:.2f}" y2="{hy2:.2f}" '
                f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.72:.2f}" '
                f'stroke-linecap="round" opacity="0.82"/>'
            )
        else:
            tx, ty = _polar(0.0, 0.0, r_tip, a_mid)
            c1x, c1y = _polar(0.0, 0.0, r * 0.92, a_l + step * 0.12)
            c2x, c2y = _polar(0.0, 0.0, r * 0.92, a_r - step * 0.12)
            d = (
                f"M {bx1:.2f} {by1:.2f} "
                f"Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f} "
                f"Q {c2x:.2f} {c2y:.2f} {bx2:.2f} {by2:.2f} Z"
            )
            outer_elems.append(
                f'<path d="{d}" fill="url(#{p}_petal)" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 0.68:.2f}" stroke-linejoin="round"/>'
            )
            # Variable-weight warm-sepia outer petal calligraphy taper (bold belly -> crisp tip)
            outer_elems.append(
                f'<path d="M {bx1:.2f} {by1:.2f} Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f}" '
                f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.44:.2f}" '
                f'stroke-linecap="round" opacity="0.90"/>'
            )
            # Inner translucent warm-gold lotus petal rim highlight
            ibx1, iby1 = _polar(0.0, 0.0, r * 0.72, a_l + step * 0.12)
            itx, ity = _polar(0.0, 0.0, r * 0.95, a_mid)
            ic1x, ic1y = _polar(0.0, 0.0, r * 0.87, a_l + step * 0.16)
            outer_elems.append(
                f'<path d="M {ibx1:.2f} {iby1:.2f} Q {ic1x:.2f} {ic1y:.2f} {itx:.2f} {ity:.2f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{ink_w * 0.56:.2f}" '
                f'stroke-linecap="round" opacity="0.80"/>'
            )
            vx1, vy1 = _polar(0.0, 0.0, r * 0.74, a_mid)
            vx2, vy2 = _polar(0.0, 0.0, r * 0.90, a_mid)
            outer_elems.append(
                f'<line x1="{vx1:.2f}" y1="{vy1:.2f}" x2="{vx2:.2f}" y2="{vy2:.2f}" '
                f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.58:.2f}" '
                f'stroke-linecap="round" opacity="0.78"/>'
            )

    # Outer beaded concentric crayon rings
    outer_ring_d = _wobble_ring_path(0.0, 0.0, r * 0.72, 36, r * 0.010, t_boil * 4.2)
    mid_ring_d = _wobble_ring_path(0.0, 0.0, r * 0.65, 32, r * 0.009, -t_boil * 3.8)
    outer_elems.append(
        f'<path d="{outer_ring_d}" fill="none" stroke="{ink_col}" stroke-width="{ink_w * 1.15:.2f}"/>'
    )
    outer_elems.append(
        f'<path d="{mid_ring_d}" fill="none" '
        f'stroke="{yantra_mid}" stroke-width="{ink_w * 1.25:.2f}" opacity="0.86"/>'
    )
    # Crisp warm-sepia temple scroll filigree & outer dry-brush whispers around the lotus perimeter
    outer_elems.append(
        _sepia_filigree_ring_svg(r * 1.03, t_boil, ink_w, boil_step, seed=317, arches=n_petals, accent_col=GOLD_LIGHT, opacity=0.72)
    )

    n_dots = n_petals * 2
    dot_r = max(1.6, r * 0.019)
    for i in range(n_dots):
        ang = (360.0 / n_dots) * i
        dx, dy = _polar(0.0, 0.0, r * 0.685, ang)
        fill_c = CREAM_CORE if i % 2 == 0 else accent
        outer_elems.append(
            f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{dot_r:.2f}" '
            f'fill="{fill_c}" stroke="{ink_col}" stroke-width="{ink_w * 0.55:.2f}"/>'
        )
    disc_parts.append(f'<g transform="rotate({deg_outer:.2f})">{"".join(outer_elems)}</g>')

    # 3. Counter-rotating inner star-triangle yantra (analytical face-safe open center when face_safe=True)
    yantra_elems: List[str] = []
    yr = r * max(0.62, cr + 0.22)
    if cr > 0.0:
        # Analytical open-center yantra chevron tips radiating strictly outside r * cr (zero lines cross face!)
        r_clr = r * (cr + 0.03)
        n_tips = 8 if star_pts == 8 else 6
        tip_step = 360.0 / n_tips
        flank_deg = 22.0 if star_pts == 8 else 28.0
        for k in range(n_tips):
            ang = k * tip_step - 90.0
            p_tip = _polar(0.0, 0.0, yr, ang)
            p_l = _polar(0.0, 0.0, r_clr, ang - flank_deg)
            p_r = _polar(0.0, 0.0, r_clr, ang + flank_deg)
            p_tip_in = _polar(0.0, 0.0, yr * 0.90, ang)
            p_l_in = _polar(0.0, 0.0, r_clr * 1.04, ang - flank_deg * 0.72)
            p_r_in = _polar(0.0, 0.0, r_clr * 1.04, ang + flank_deg * 0.72)
            yantra_elems.append(
                f'<path d="M {p_l[0]:.2f} {p_l[1]:.2f} L {p_tip[0]:.2f} {p_tip[1]:.2f} L {p_r[0]:.2f} {p_r[1]:.2f}" '
                f'fill="url(#{p}_yantra)" fill-opacity="0.22" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 1.02:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
            )
            yantra_elems.append(
                f'<path d="M {p_l_in[0]:.2f} {p_l_in[1]:.2f} L {p_tip_in[0]:.2f} {p_tip_in[1]:.2f} L {p_r_in[0]:.2f} {p_r_in[1]:.2f}" '
                f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{ink_w * 0.62:.2f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
            )
        yantra_elems.append(
            f'<circle cx="0" cy="0" r="{r * max(0.50, cr + 0.10):.2f}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.65:.2f}" stroke-dasharray="{r * 0.07:.1f} {r * 0.05:.1f}" opacity="0.78"/>'
        )
    else:
        if star_pts == 8:
            for rot_off in (0.0, 45.0):
                pts = [_polar(0.0, 0.0, yr, rot_off + k * 90.0) for k in range(4)]
                poly = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                yantra_elems.append(
                    f'<polygon points="{poly}" fill="url(#{p}_yantra)" fill-opacity="0.16" '
                    f'stroke="{ink_col}" stroke-width="{ink_w * 0.95:.2f}" stroke-opacity="0.72" stroke-linejoin="round"/>'
                )
                pts_in = [_polar(0.0, 0.0, yr * 0.84, rot_off + k * 90.0) for k in range(4)]
                poly_in = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts_in)
                yantra_elems.append(
                    f'<polygon points="{poly_in}" fill="none" stroke="{GOLD_LIGHT}" '
                    f'stroke-width="{ink_w * 0.58:.2f}" opacity="0.56"/>'
                )
        else:
            for rot_off in (-90.0, 90.0):
                pts = [_polar(0.0, 0.0, yr, rot_off + k * 120.0) for k in range(3)]
                poly = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                yantra_elems.append(
                    f'<polygon points="{poly}" fill="url(#{p}_yantra)" fill-opacity="0.18" '
                    f'stroke="{ink_col}" stroke-width="{ink_w * 0.98:.2f}" stroke-opacity="0.74" stroke-linejoin="round"/>'
                )
                pts_in = [_polar(0.0, 0.0, yr * 0.82, rot_off + k * 120.0) for k in range(3)]
                poly_in = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts_in)
                yantra_elems.append(
                    f'<polygon points="{poly_in}" fill="none" stroke="{GOLD_LIGHT}" '
                    f'stroke-width="{ink_w * 0.60:.2f}" opacity="0.58"/>'
                )
        for rot_off in (-90.0, 90.0):
            pts_s = [_polar(0.0, 0.0, yr * 0.56, rot_off + k * 120.0) for k in range(3)]
            poly_s = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts_s)
            yantra_elems.append(
                f'<polygon points="{poly_s}" fill="none" stroke="{yantra_light}" '
                f'stroke-width="{ink_w * 0.85:.2f}" opacity="0.86"/>'
            )
        yantra_elems.append(
            f'<circle cx="0" cy="0" r="{r * 0.49:.2f}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.65:.2f}" stroke-dasharray="{r * 0.07:.1f} {r * 0.05:.1f}" opacity="0.78"/>'
        )
    disc_parts.append(f'<g transform="rotate({deg_mid:.2f})">{"".join(yantra_elems)}</g>')

    # 4. Inner lotus framing collar (face-safe clear pocket when face_safe=True; full rosette+bindu when False)
    inner_elems: List[str] = []
    if cr > 0.0:
        r_pocket = r * (cr + 0.02)
        pocket_ring = _wobble_ring_path(0.0, 0.0, r_pocket, 28, r * 0.006, t_boil * 4.5)
        inner_elems.append(
            f'<path d="{pocket_ring}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.72:.2f}" stroke-opacity="0.48"/>'
        )
        inner_elems.append(
            f'<circle cx="0" cy="0" r="{r_pocket * 1.03:.2f}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.54:.2f}" stroke-dasharray="{r * 0.06:.1f} {r * 0.05:.1f}" opacity="0.62"/>'
        )
        # 8 outward-radiating lotus buds sitting strictly outside r_pocket (framing crown cleanly)
        for i in range(8):
            a = i * 45.0
            bx1, by1 = _polar(0.0, 0.0, r_pocket * 1.02, a - 10.0)
            bx2, by2 = _polar(0.0, 0.0, r_pocket * 1.02, a + 10.0)
            tx, ty = _polar(0.0, 0.0, r_pocket + r * 0.11, a)
            inner_elems.append(
                f'<path d="M {bx1:.2f} {by1:.2f} Q {tx:.2f} {ty:.2f} {bx2:.2f} {by2:.2f} Z" '
                f'fill="{yantra_mid}" fill-opacity="0.28" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 0.48:.2f}" stroke-opacity="0.46"/>'
            )
        for i in range(4):
            ang = i * 90.0 + 45.0
            sx, sy = _polar(0.0, 0.0, max(r * 0.48, r_pocket + r * 0.06), ang)
            sd = max(2.4, r * 0.030)
            inner_elems.append(
                f'<polygon points="{sx:.2f},{sy - sd:.2f} {sx + sd * 0.7:.2f},{sy:.2f} '
                f'{sx:.2f},{sy + sd:.2f} {sx - sd * 0.7:.2f},{sy:.2f}" '
                f'fill="{CREAM_CORE}" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.5:.2f}"/>'
            )
    else:
        inner_ring = _wobble_ring_path(0.0, 0.0, r * 0.31, 24, r * 0.007, t_boil * 4.5)
        inner_elems.append(
            f'<path d="{inner_ring}" fill="url(#{p}_core)" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.62:.2f}" stroke-opacity="0.34"/>'
        )
        for i in range(8):
            a = i * 45.0
            tx, ty = _polar(0.0, 0.0, r * 0.28, a)
            bx1, by1 = _polar(0.0, 0.0, r * 0.13, a - 16.0)
            bx2, by2 = _polar(0.0, 0.0, r * 0.13, a + 16.0)
            inner_elems.append(
                f'<path d="M {bx1:.2f} {by1:.2f} Q {tx:.2f} {ty:.2f} {bx2:.2f} {by2:.2f} Z" '
                f'fill="{yantra_mid}" fill-opacity="0.22" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 0.46:.2f}" stroke-opacity="0.32"/>'
            )
        for i in range(4):
            ang = i * 90.0 + 45.0
            sx, sy = _polar(0.0, 0.0, r * 0.44, ang)
            sd = max(2.4, r * 0.032)
            inner_elems.append(
                f'<polygon points="{sx:.2f},{sy - sd:.2f} {sx + sd * 0.7:.2f},{sy:.2f} '
                f'{sx:.2f},{sy + sd:.2f} {sx - sd * 0.7:.2f},{sy:.2f}" '
                f'fill="{CREAM_CORE}" stroke="{ink_col}" stroke-width="{ink_w * 0.5:.2f}"/>'
            )
        bindu_r = max(4.0, r * (0.076 + 0.010 * math.sin(t_boil * 4.0 * math.pi)))
        inner_elems.append(
            f'<circle cx="0" cy="0" r="{bindu_r * 1.55:.2f}" fill="none" stroke="{accent}" '
            f'stroke-width="{ink_w * 0.85:.2f}" opacity="0.46"/>'
        )
        inner_elems.append(
            f'<circle cx="0" cy="0" r="{bindu_r:.2f}" fill="{CREAM_CORE}" fill-opacity="0.14" '
            f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.68:.2f}" stroke-opacity="0.56"/>'
        )
    disc_parts.append(f'<g transform="rotate({deg_inner:.2f})">{"".join(inner_elems)}</g>')

    if view_tf:
        parts.append(f'<g transform="{view_tf}">{"".join(disc_parts)}</g>')
    else:
        parts.append("".join(disc_parts))

    # Ghibli / Shin-chan drifting sacred lotus petals & sunlit motes orbiting cleanly outside face pocket
    parts.append(_sacred_petal_motes_svg(r * 1.18, t_val, vn, ink_w, count=10, seed=131, min_clear_frac=cr))

    return (
        f'<g id="{p}_root" opacity="{master_opacity:.3f}" '
        f'transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">'
        f'{"".join(parts)}'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 5. EFFECT 2: AURA FLAME RIBBONS & DOMAIN AURA PRESSURE WAVES
# ---------------------------------------------------------------------------

def _flame_tongue_path(
    x_base: float,
    y_base: float,
    h: float,
    w: float,
    lean: float,
    curl: float,
    phase: float,
    steps: int = 12,
) -> str:
    """Build a closed, sinuous 2.5D hand-drawn curling flame ribbon path."""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / steps
        y = y_base - h * u
        wave = math.sin(u * 2.6 * math.pi - phase) * curl * (u ** 0.85)
        cx = x_base + lean * (u ** 1.35) + wave
        half_w = w * 0.5 * ((1.0 - u) ** 0.78) * (0.72 + 0.35 * math.sin(u * math.pi))
        left_pts.append((cx - half_w, y))
        right_pts.append((cx + half_w, y))
    tip_x = x_base + lean + math.sin(2.6 * math.pi - phase) * curl * 1.12
    tip_y = y_base - h * 1.04
    parts = [f"M {left_pts[0][0]:.2f} {left_pts[0][1]:.2f}"]
    for x, y in left_pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    parts.append(f"L {tip_x:.2f} {tip_y:.2f}")
    for x, y in reversed(right_pts):
        parts.append(f"L {x:.2f} {y:.2f}")
    bx_mid = 0.5 * (left_pts[0][0] + right_pts[0][0])
    by_dip = y_base + w * 0.16
    parts.append(f"Q {bx_mid:.2f} {by_dip:.2f} {left_pts[0][0]:.2f} {left_pts[0][1]:.2f} Z")
    return " ".join(parts)


def domain_aura_pressure_waves(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 180.0,
    style: str = "tapas_saffron",
    view: str = "front",
    uid: str = "dom",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.40,
) -> str:
    """Dragon Ball / JJK-style undulating aura pressure waves & domain shock rings.

    Renders concentric harmonic-wobbled crayon pressure bands in warm saffron, gold,
    vermilion, and twilight plum across `front`, `3/4`, and `side` camera views, with
    analytical center face-clearance pockets (`face_safe=True`, `face_clearance_ratio=0.40`).
    """
    uid = _w3_uid(uid, "dom")
    p = _sanitize_uid(uid, "dom")
    pal = AURA_FLAME_STYLES.get(style, AURA_FLAME_STYLES["tapas_saffron"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    r = max(36.0, _finite(radius, 180.0))
    vn = _normalize_view(view)
    cr = _resolve_face_clearance(face_safe, face_clearance_ratio)
    boil_step, t_boil = _boil_step_12hz(t_val, 12.0)
    ink_w = max(1.3, r * 0.012)
    phase = (t_val % 1.0) * 2.0 * math.pi
    boil_phase = (t_boil % 1.0) * 2.0 * math.pi

    # View-dependent aspect ratio for ground/vertical pressure bands (incl. aerial views)
    if vn == "birdseye_60":
        rx_scale, ry_scale, tilt = 1.00, 0.52, 0.0
    elif vn == "high_angle_40":
        rx_scale, ry_scale, tilt = 1.00, 0.74, 0.0
    elif vn == "side":
        rx_scale, ry_scale, tilt = 0.72, 1.04, -10.0
    elif vn == "3/4":
        rx_scale, ry_scale, tilt = 0.88, 1.00, -5.0
    else:
        rx_scale, ry_scale, tilt = 1.00, 0.96, 0.0

    # Analytical face-safe radial clearance pocket (eliminates center washout behind deity face)
    if cr > 0.0:
        b_clear = int(round(_clamp(cr * 84.0, 16.0, 58.0)))
        b_peak = int(round(_clamp(b_clear + 22.0, 42.0, 78.0)))
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="{b_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.02"/>'
            f'<stop offset="{b_peak}%" stop-color="{pal["halo"]}" stop-opacity="0.32"/>'
            f'<stop offset="{min(90, b_peak + 18)}%" stop-color="{pal["wave_outer"]}" stop-opacity="0.14"/>'
            f'<stop offset="100%" stop-color="{pal["wave_outer"]}" stop-opacity="0.0"/>'
        )
    else:
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.46"/>'
            f'<stop offset="48%" stop-color="{pal["halo"]}" stop-opacity="0.28"/>'
            f'<stop offset="82%" stop-color="{pal["wave_outer"]}" stop-opacity="0.12"/>'
            f'<stop offset="100%" stop-color="{pal["wave_outer"]}" stop-opacity="0.0"/>'
        )

    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_pbloom" cx="50%" cy="50%" r="50%">{bloom_stops}</radialGradient>'
        f'</defs>'
    )
    parts: List[str] = [defs]

    # Volumetric warm-gold pressure halo framing the silhouette
    parts.append(
        f'<ellipse cx="0" cy="0" rx="{r * 1.05 * rx_scale:.2f}" ry="{r * 1.05 * ry_scale:.2f}" '
        f'fill="url(#{p}_pbloom)" stroke="none"/>'
    )

    # Concentric warm-gold sunbeam spokes radiating strictly outside the face-clearance pocket
    n_spokes = 12 if vn != "side" else 9
    r_sp_in = r * (max(0.22, cr + 0.08) if cr > 0.0 else 0.22)
    for sp_i in range(n_spokes):
        ang = (360.0 / n_spokes) * sp_i + t_val * 26.0
        pulse = (0.65 + 0.35 * math.sin(boil_phase * 2.0 + sp_i * 0.9)) * (1.0 + _boil_jitter(sp_i, boil_step, 37, 0.08))
        p_in1 = _polar(0.0, 0.0, r_sp_in, ang - 3.2)
        p_in2 = _polar(0.0, 0.0, r_sp_in, ang + 3.2)
        p_o1 = _polar(0.0, 0.0, r * 0.98, ang - 6.8)
        p_o2 = _polar(0.0, 0.0, r * 0.98, ang + 6.8)
        pts_sp = (
            f"{p_in1[0] * rx_scale:.2f},{p_in1[1] * ry_scale:.2f} "
            f"{p_o1[0] * rx_scale:.2f},{p_o1[1] * ry_scale:.2f} "
            f"{p_o2[0] * rx_scale:.2f},{p_o2[1] * ry_scale:.2f} "
            f"{p_in2[0] * rx_scale:.2f},{p_in2[1] * ry_scale:.2f}"
        )
        parts.append(
            f'<polygon points="{pts_sp}" fill="{GOLD_LIGHT if sp_i % 2 == 0 else CREAM_CORE}" '
            f'stroke="none" opacity="{0.22 * pulse:.2f}"/>'
        )

    # 3 staggered undulating vertical aura pressure shells with 12 Hz boil & variable-weight warm-sepia tapers
    sc_min = max(0.56, cr + 0.16) if cr > 0.0 else 0.56
    sc_span = max(0.32, 1.08 - sc_min)
    for idx, (col_k, freq, amp_m) in enumerate((
        ("wave_outer", 9, 0.055),
        ("wave_mid", 7, 0.042),
        ("wave_inner", 11, 0.032),
    )):
        u = (t_val + idx * 0.333) % 1.0
        sc_u = sc_min + sc_span * _ease_out_cubic(u)
        op_u = math.sin(u * math.pi) * 0.90
        rx = r * sc_u * rx_scale
        ry = r * sc_u * ry_scale
        d_wave = _undulating_ellipse_wave_path(
            0.0, 0.0, rx, ry,
            amp=r * (amp_m + _boil_jitter(idx, boil_step, 41, 0.008)),
            freq=freq, phase=boil_phase * 2.0 + idx * 1.7, segments=42,
        )
        parts.append(
            f'<path d="{d_wave}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 2.05:.2f}" opacity="{op_u * 0.66:.2f}"/>'
        )
        parts.append(
            f'<path d="{d_wave}" fill="none" stroke="{pal[col_k]}" '
            f'stroke-width="{ink_w * 1.40:.2f}" opacity="{op_u:.2f}"/>'
        )
        parts.append(
            f'<path d="{d_wave}" fill="none" stroke="{CREAM_CORE}" '
            f'stroke-width="{ink_w * 0.55:.2f}" stroke-dasharray="{r * 0.16:.1f} {r * 0.12:.1f}" '
            f'opacity="{op_u * 0.78:.2f}"/>'
        )
        # Variable-weight warm-sepia calligraphic taper arcs framing the outer shell
        if idx == 0:
            taper_grp: List[str] = []
            for tap_i in range(4):
                ta0 = tap_i * 90.0 + t_boil * 42.0 + _boil_jitter(tap_i, boil_step, 49, 3.0)
                d_tap = _tapered_sepia_arc_wedge(
                    0.0, 0.0, r * sc_u, ta0, ta0 + 36.0,
                    w_belly=ink_w * 1.70, steps=8, boil_step=boil_step, seed=53 + tap_i,
                )
                taper_grp.append(f'<path d="{d_tap}" fill="{INK_SEPIA}" stroke="none" opacity="{op_u * 0.78:.2f}"/>')
            parts.append(f'<g transform="scale({rx_scale:.3f} {ry_scale:.3f})">{"".join(taper_grp)}</g>')

    # Calligraphic pressure speed-streaks radiating outward outside face pocket
    r_streak_min = max(0.48, cr + 0.12) if cr > 0.0 else 0.48
    for s_i in range(12):
        ang = (360.0 / 12.0) * s_i + 15.0 + math.sin(phase + s_i) * 4.0
        u_s = (_hash01(s_i, 53) + t_val * 1.2) % 1.0
        r0 = r * (r_streak_min + 0.30 * u_s)
        r1 = r0 + r * (0.18 + 0.14 * _hash01(s_i, 59))
        x0, y0 = _polar(0.0, 0.0, r0, ang)
        x1, y1 = _polar(0.0, 0.0, r1, ang)
        sop = math.sin(u_s * math.pi) * 0.84
        scol = CREAM_CORE if s_i % 2 == 0 else pal["wave_mid"]
        parts.append(
            f'<line x1="{x0 * rx_scale:.2f}" y1="{y0 * ry_scale:.2f}" '
            f'x2="{x1 * rx_scale:.2f}" y2="{y1 * ry_scale:.2f}" '
            f'stroke="{scol}" stroke-width="{ink_w * 1.05:.2f}" '
            f'stroke-linecap="round" opacity="{sop:.2f}"/>'
        )

    # Drifting sacred lotus petals & warm-ivory motes strictly outside face pocket
    parts.append(_sacred_petal_motes_svg(r * 0.94, t_val, vn, ink_w, count=10, seed=157, min_clear_frac=cr))

    tf = f'translate({cx:.2f} {cy:.2f})' + (f' rotate({tilt:.1f})' if tilt != 0.0 else '')
    return f'<g id="{p}_root" transform="{tf}">{"".join(parts)}</g>'


def aura_flame_ribbons(
    cx: float,
    cy: float,
    t: float = 0.5,
    height: float = 380.0,
    width: float = 220.0,
    style: str = "tapas_saffron",
    uid: str = "aur",
    view: str = "front",
    pressure_waves: bool = True,
    face_safe: bool = True,
    face_clearance_ratio: float = 0.40,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Layered curling 2.5D hand-drawn flame ribbons + undulating domain aura pressure waves.

    Features inner bright parchment-gold core tongues, mid saffron/vermilion curls,
    Dragon Ball / JJK-style undulating aura pressure waves, volumetric rising light shafts,
    warm-gold concentric mandala shimmer halo, calligraphic dry-brush strokes, ground
    shockwave ripples, rising ember motes, and `front` / `3/4` / `side` view support.

    Args:
        cx, cy: Center coordinates of the aura envelope.
        t: Animation progress in [0.0, 1.0] (loops smoothly).
        height: Vertical span of the rising flame ribbons.
        width: Horizontal envelope width around the character.
        style: One of "tapas_saffron", "raudra_crimson", "vishwaroopa_gold", "asura_ember".
        uid: Unique prefix for all `<defs>` IDs in the returned fragment.
        view: Camera view — "front" (default), "3/4", or "side".
        pressure_waves: If True, adds undulating crayon aura pressure waves & shock rings.

    Returns:
        Self-contained SVG `<g>` fragment string.
    """
    uid = _w3_uid(uid, "aur")
    p = _sanitize_uid(uid, "aur")
    pal = AURA_FLAME_STYLES.get(style, AURA_FLAME_STYLES["tapas_saffron"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    h = max(80.0, _finite(height, 380.0))
    w = max(50.0, _finite(width, 220.0))
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    aerial_h_comp = float(ap["flame_h_scale"])
    ground_sy = float(ap["ground_sy"])
    boil_step, t_boil = _boil_step_12hz(t_val, 12.0)
    phase = (t_val % 1.0) * 2.0 * math.pi
    boil_phase = (t_boil % 1.0) * 2.0 * math.pi
    y_base = cy + h * 0.48
    ink_w = max(1.3, min(w, h) * 0.0095)

    cr = _resolve_face_clearance(face_safe, face_clearance_ratio)
    # Analytical upper-center deity face/crown clearance pocket across front / 3/4 / side
    face_cy = cy - h * 0.14
    face_ry = h * cr * 0.52
    face_rx = w * cr * (0.64 if vn == "side" else (0.78 if vn == "3/4" else 0.88))

    # View-based directional sweep bias (side view sweeps aura back dynamically)
    view_lean = 0.0 if vn == "front" else (-0.10 if vn == "3/4" else -0.22)

    # v67 Track B Analytical Face-Safe aura radial falloff: 0.00..0.02 inside face_clearance_ratio
    if cr > 0.0:
        g_clear = int(round(_clamp(cr * 84.0, 18.0, 56.0)))
        g_peak = int(round(_clamp(g_clear + 24.0, 44.0, 80.0)))
        glow_stops = (
            f'<stop offset="0%" stop-color="{pal["core_bright"]}" stop-opacity="0.0"/>'
            f'<stop offset="{g_clear}%" stop-color="{pal["core_mid"]}" stop-opacity="0.02"/>'
            f'<stop offset="{g_peak}%" stop-color="{pal["halo"]}" stop-opacity="0.34"/>'
            f'<stop offset="86%" stop-color="{pal["outer_top"]}" stop-opacity="0.14"/>'
            f'<stop offset="100%" stop-color="{pal["outer_base"]}" stop-opacity="0.0"/>'
        )
    else:
        glow_stops = (
            f'<stop offset="0%" stop-color="{pal["core_bright"]}" stop-opacity="0.12"/>'
            f'<stop offset="38%" stop-color="{pal["core_mid"]}" stop-opacity="0.26"/>'
            f'<stop offset="70%" stop-color="{pal["halo"]}" stop-opacity="0.20"/>'
            f'<stop offset="100%" stop-color="{pal["outer_base"]}" stop-opacity="0.0"/>'
        )
    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_glow" cx="50%" cy="42%" r="54%">{glow_stops}</radialGradient>'
        f'<linearGradient id="{p}_veil" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["outer_top"]}" stop-opacity="0.34"/>'
        f'<stop offset="56%" stop-color="{pal["halo"]}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_shaft" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{GOLD_LIGHT}" stop-opacity="0.38"/>'
        f'<stop offset="52%" stop-color="{CREAM_CORE}" stop-opacity="0.20"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_outer" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["outer_base"]}" stop-opacity="0.76"/>'
        f'<stop offset="58%" stop-color="{pal["outer_top"]}" stop-opacity="0.68"/>'
        f'<stop offset="88%" stop-color="{pal["mid_top"]}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{pal["core_mid"]}" stop-opacity="0.12"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_mid" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["mid_base"]}" stop-opacity="0.78"/>'
        f'<stop offset="54%" stop-color="{pal["mid_top"]}" stop-opacity="0.72"/>'
        f'<stop offset="88%" stop-color="{pal["core_mid"]}" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="{pal["core_bright"]}" stop-opacity="0.16"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_core" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{pal["core_bright"]}" stop-opacity="0.78"/>'
        f'<stop offset="52%" stop-color="{pal["core_mid"]}" stop-opacity="0.62"/>'
        f'<stop offset="100%" stop-color="{pal["mid_top"]}" stop-opacity="0.14"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts: List[str] = [defs]

    # 1. Ambient vertical radiance + rising volumetric god-ray shafts (foreshortened in 40/60 deg aerial)
    glow_ry = h * 0.62 * (float(ap["halo_sy"]) if ap["is_aerial"] else 1.00)
    parts.append(
        f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{w * 0.84:.2f}" ry="{glow_ry:.2f}" '
        f'fill="url(#{p}_glow)" stroke="none"/>'
    )

    for s_i, (xf, wf_s, hf_s) in enumerate((
        (-0.36, 0.13, 0.90),
        (-0.15, 0.17, 1.04),
        (0.02, 0.19, 1.12),
        (0.19, 0.16, 1.00),
        (0.36, 0.12, 0.86),
    )):
        sx = cx + w * xf
        sw_b = w * wf_s
        sw_t = sw_b * 1.52
        sy_top = y_base - h * hf_s * aerial_h_comp
        lean_px = w * view_lean * 0.65
        # Analytical face-clearance attenuation on central light shafts
        in_face_lane = (cr > 0.0) and (abs(xf) < cr * 0.62)
        center_atten = 0.08 if in_face_lane else 1.0
        s_op = (0.32 + 0.14 * math.sin(boil_phase + s_i * 1.3)) * center_atten
        shaft_pts = (
            f"{sx - sw_b * 0.5:.2f},{y_base:.2f} "
            f"{sx + lean_px - sw_t * 0.5:.2f},{sy_top:.2f} "
            f"{sx + lean_px + sw_t * 0.5:.2f},{sy_top:.2f} "
            f"{sx + sw_b * 0.5:.2f},{y_base:.2f}"
        )
        parts.append(
            f'<polygon points="{shaft_pts}" fill="url(#{p}_shaft)" stroke="none" opacity="{s_op:.2f}"/>'
        )

    # 1b. Dragon Ball / JJK-style undulating aura pressure waves enveloping the silhouette
    if pressure_waves:
        for pw_i in range(3):
            u_pw = (t_val + pw_i * 0.333) % 1.0
            pw_sc = max(0.68, cr + 0.34) + 0.40 * _ease_out_cubic(u_pw)
            pw_op = math.sin(u_pw * math.pi) * 0.64
            pw_rx = w * (0.76 if ap["is_aerial"] else 0.66) * pw_sc
            pw_ry = (w * 0.74 * ground_sy * pw_sc) if ap["is_aerial"] else (h * 0.52 * pw_sc)
            pw_cy = (y_base - h * 0.14 * aerial_h_comp - h * 0.08 * aerial_h_comp * u_pw) if ap["is_aerial"] else (cy - h * 0.04 * u_pw)
            wave_col = (
                pal["wave_outer"] if pw_i == 0
                else (pal["wave_mid"] if pw_i == 1 else pal["wave_inner"])
            )
            d_pw = _undulating_ellipse_wave_path(
                cx + w * view_lean * 0.3 * u_pw,
                pw_cy,
                pw_rx,
                pw_ry,
                amp=w * (0.048 - 0.008 * pw_i + _boil_jitter(pw_i, boil_step, 71, 0.009)),
                freq=8 + pw_i * 2,
                phase=boil_phase * 2.0 + pw_i * 2.1,
                segments=42,
            )
            parts.append(
                f'<path d="{d_pw}" fill="none" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 1.65:.2f}" stroke-dasharray="{w * 0.52:.1f} {w * 0.14:.1f}" '
                f'stroke-linecap="round" opacity="{pw_op * 0.68:.2f}"/>'
            )
            parts.append(
                f'<path d="{d_pw}" fill="none" stroke="{wave_col}" '
                f'stroke-width="{ink_w * 1.02:.2f}" opacity="{pw_op:.2f}"/>'
            )

        # Horizontal rising pressure-wave shock collars (analytically cleared across face/crown band)
        for ring_i in range(3):
            u_r = (t_val * 1.15 + ring_i * 0.333) % 1.0
            ry_pos = y_base - h * aerial_h_comp * (0.10 + 0.72 * u_r)
            rr_x = w * (0.64 - 0.14 * u_r) if ap["is_aerial"] else w * (0.58 - 0.16 * u_r)
            rr_y = (rr_x * ground_sy * 0.62) if ap["is_aerial"] else w * (0.11 - 0.02 * u_r)
            r_op = math.sin(u_r * math.pi) * 0.78
            if cr > 0.0 and abs(ry_pos - face_cy) < face_ry * 1.12:
                # Skip/fade shock collar cleanly where it would cut across the deity's face & crown
                continue
            d_collar = _undulating_ellipse_wave_path(
                cx + w * view_lean * 0.5 * u_r,
                ry_pos,
                rr_x,
                rr_y,
                amp=w * 0.025,
                freq=6,
                phase=-boil_phase * 2.0 + ring_i * 1.9,
                segments=32,
            )
            parts.append(
                f'<path d="{d_collar}" fill="none" stroke="{pal["wave_inner"] if ring_i % 2 == 0 else pal["wave_mid"]}" '
                f'stroke-width="{ink_w * 0.88:.2f}" opacity="{r_op:.2f}"/>'
            )

    # Layered concentric warm-gold mandala shimmer halo framing upper aura center outside face pocket
    halo_cy = face_cy
    halo_base_r = max(w * 0.48, face_rx * 1.38) if cr > 0.0 else w * 0.48
    halo_rot = (t_val * 360.0) % 360.0
    shimmer_halo: List[str] = []
    for r_idx, (rf, col_s, op_s) in enumerate((
        (1.00, GOLD_LIGHT, 0.52),
        (0.86, CREAM_CORE, 0.56),
        (0.74, GOLD_MID, 0.42),
    )):
        rr = max(halo_base_r * rf, face_rx * 1.06) if cr > 0.0 else halo_base_r * rf
        shimmer_halo.append(
            f'<circle cx="0" cy="0" r="{rr:.2f}" fill="none" stroke="{col_s}" '
            f'stroke-width="{ink_w * 0.55:.2f}" stroke-dasharray="{rr * 0.24:.1f} {rr * 0.18:.1f}" '
            f'opacity="{op_s:.2f}"/>'
        )
        for k in range(6):
            a0 = k * 60.0 + r_idx * 22.0
            d_arc = _shimmer_arc_path(0.0, 0.0, rr, a0, a0 + 26.0, steps=6)
            shimmer_halo.append(
                f'<path d="{d_arc}" fill="none" stroke="{col_s}" '
                f'stroke-width="{ink_w * 0.85:.2f}" stroke-linecap="round" '
                f'opacity="{op_s * (0.75 + 0.25 * math.sin(phase + k + r_idx)):.2f}"/>'
            )
    halo_vtf = _view_foreshorten_transform(vn, camera_pitch_deg)
    halo_tf = f'translate({cx:.2f} {halo_cy:.2f}) ' + (f'{halo_vtf} ' if halo_vtf else '') + f'rotate({halo_rot:.2f})'
    parts.append(f'<g transform="{halo_tf}">{"".join(shimmer_halo)}</g>')

    # Expanding ground pressure shockwave rings (birdseye_projection_core foreshortened + hollow-core restraint)
    pulse = 1.0 + 0.06 * math.sin(phase)
    g_rx = w * (0.72 if ap["is_aerial"] else 0.68) * pulse
    g_ry = (g_rx * ground_sy * 0.74) if ap["is_aerial"] else (w * 0.16 * pulse)
    g_wave_d = _undulating_ellipse_wave_path(
        cx, y_base, g_rx, g_ry,
        amp=w * 0.028, freq=9, phase=phase * 1.5, segments=36,
    )
    parts.append(
        f'<path d="{g_wave_d}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 1.32:.2f}" opacity="0.72"/>'
    )
    parts.append(
        f'<path d="{g_wave_d}" fill="none" stroke="{pal["wave_mid"]}" '
        f'stroke-width="{ink_w * 0.82:.2f}" opacity="0.80"/>'
    )
    parts.append(
        f'<ellipse cx="{cx:.2f}" cy="{y_base:.2f}" rx="{g_rx * 0.84:.2f}" ry="{g_ry * 0.84:.2f}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{ink_w * 0.82:.2f}" '
        f'stroke-dasharray="{w * 0.09:.1f} {w * 0.06:.1f}" opacity="0.72"/>'
    )
    parts.append(
        f'<ellipse cx="{cx:.2f}" cy="{y_base:.2f}" rx="{g_rx * 0.72:.2f}" ry="{g_ry * 0.72:.2f}" '
        f'fill="{pal["mid_top"]}" fill-opacity="0.12" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.90:.2f}" stroke-opacity="0.74"/>'
    )
    parts.append(
        f'<ellipse cx="{cx:.2f}" cy="{y_base:.2f}" rx="{g_rx * 0.48:.2f}" ry="{g_ry * 0.48:.2f}" '
        f'fill="none" stroke="{pal["core_bright"]}" stroke-width="{ink_w * 0.72:.2f}" opacity="0.62"/>'
    )
    if ap["is_aerial"]:
        # Overhead radial ground-plane flame crown + warm-sepia filigree ring so 40/60 deg aerial shots read unmistakably
        crown_elems: List[str] = [
            _sepia_filigree_ring_svg(g_rx * 0.92, t_boil, ink_w, boil_step, seed=419, arches=10, accent_col=GOLD_LIGHT, opacity=0.66)
        ]
        n_pet = 10
        for cp_i in range(n_pet):
            a_c = (360.0 / n_pet) * cp_i + t_boil * 28.0
            r_in_c = g_rx * 0.56
            r_out_c = g_rx * (0.94 + 0.14 * math.sin(phase * 1.5 + cp_i * 1.1))
            b1 = _polar(0.0, 0.0, r_in_c, a_c - 11.0)
            b2 = _polar(0.0, 0.0, r_in_c, a_c + 11.0)
            tp = _polar(0.0, 0.0, r_out_c, a_c + 4.0 * math.sin(phase + cp_i))
            crown_elems.append(
                f'<path d="M {b1[0]:.2f} {b1[1]:.2f} Q {tp[0]:.2f} {tp[1]:.2f} {b2[0]:.2f} {b2[1]:.2f} Z" '
                f'fill="{pal["mid_top"] if cp_i % 2 == 0 else pal["outer_top"]}" fill-opacity="0.46" '
                f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.72:.2f}" stroke-linejoin="round"/>'
            )
        parts.append(
            f'<g transform="translate({cx:.2f} {y_base:.2f}) scale(1.00 {ground_sy * 0.74:.3f})">{"".join(crown_elems)}</g>'
        )

    # 2. Outer curling flame ribbons (7 broad dramatic tongues framing the silhouette)
    outer_specs = [
        (-0.42, 0.72, 0.24, -0.14 + view_lean, 0.09, 0.4),
        (-0.26, 0.90, 0.28, -0.08 + view_lean, 0.11, 1.3),
        (-0.10, 0.98, 0.26, -0.03 + view_lean, 0.08, 2.2),
        (0.00, 1.04, 0.30, 0.02 + view_lean, 0.09, 0.0),
        (0.11, 0.96, 0.26, 0.04 + view_lean, -0.09, 3.1),
        (0.27, 0.88, 0.28, 0.09 + view_lean, -0.11, 4.0),
        (0.42, 0.70, 0.24, 0.14 + view_lean, -0.09, 5.1),
    ]
    # Analytical face-pocket chin ceiling so central flames never wash out face/crown
    max_center_h = max(h * 0.28, y_base - (face_cy + face_ry * 0.62)) if cr > 0.0 else h * 1.2
    for fl_idx, (xof, hf, wf, lf, cf, poff) in enumerate(outer_specs):
        is_center = (cr > 0.0) and (abs(xof) <= cr * 0.48)
        op_t = 0.14 if is_center else 0.84
        boil_h = 1.0 + _boil_jitter(fl_idx, boil_step, 83, 0.035)
        fh_raw = h * hf * aerial_h_comp * (0.94 + 0.06 * math.sin(phase + poff)) * boil_h
        fh_cur = min(fh_raw * 0.54, max_center_h) if is_center else fh_raw
        # Part lateral flames subtly outward around the face pocket
        x_push = (0.04 * (1.0 if xof > 0 else -1.0)) if (cr > 0.0 and not is_center and abs(xof) < 0.30) else 0.0
        fb_x = cx + w * (xof + x_push)
        fb_y = y_base - abs(xof) * w * 0.08
        # Soft translucent satsuei veil plume behind lateral framing flames
        if not is_center:
            d_veil = _flame_tongue_path(
                fb_x,
                fb_y,
                fh_cur * 1.07,
                w * wf * 1.32,
                w * lf * 1.08,
                w * cf * 1.10,
                phase + poff,
            )
            parts.append(
                f'<path d="{d_veil}" fill="url(#{p}_veil)" stroke="none" opacity="0.62"/>'
            )
        d = _flame_tongue_path(
            fb_x,
            fb_y,
            fh_cur,
            w * wf,
            w * lf,
            w * cf,
            phase + poff,
        )
        parts.append(
            f'<path d="{d}" fill="url(#{p}_outer)" stroke="none" opacity="{op_t:.2f}"/>'
        )
        # Crisp variable-weight warm-sepia ink tapers + 12 Hz hand-drawn boil + dry-brush split tip wisps
        parts.append(
            _tapered_flame_contour_svg(
                fb_x, fb_y, fh_cur, w * wf, w * lf, w * cf, phase + poff,
                ink_w, boil_step, seed=89 + fl_idx * 5, is_center=is_center,
            )
        )
        if not is_center:
            tip_x = fb_x + w * lf + math.sin(2.6 * math.pi - (phase + poff)) * w * cf * 1.12
            tip_y = fb_y - fh_cur * 1.04
            wisp_dx = (1.0 if xof >= 0.0 else -1.0) * w * 0.075
            wisp_dy = -fh_cur * 0.11
            parts.append(
                f'<path d="M {tip_x:.2f} {tip_y:.2f} Q {tip_x + wisp_dx * 0.6:.2f} {tip_y + wisp_dy * 0.5:.2f} '
                f'{tip_x + wisp_dx:.2f} {tip_y + wisp_dy:.2f}" fill="none" stroke="{INK_SEPIA}" '
                f'stroke-width="{ink_w * 0.68:.2f}" stroke-dasharray="{ink_w * 3.8:.1f} {ink_w * 1.9:.1f}" '
                f'stroke-linecap="round" opacity="0.72"/>'
                f'<path d="M {tip_x:.2f} {tip_y:.2f} Q {tip_x + wisp_dx * 0.45:.2f} {tip_y + wisp_dy * 0.65:.2f} '
                f'{tip_x + wisp_dx * 0.85:.2f} {tip_y + wisp_dy * 1.12:.2f}" fill="none" stroke="{GOLD_LIGHT}" '
                f'stroke-width="{ink_w * 0.48:.2f}" stroke-linecap="round" opacity="0.80"/>'
            )

    # 3. Mid saffron/vermilion curling ribbons weaving in front (silhouette-safe center attenuation)
    mid_specs = [
        (-0.33, 0.62, 0.19, -0.08 + view_lean * 0.8, 0.08, 0.9),
        (-0.17, 0.78, 0.21, -0.04 + view_lean * 0.8, -0.08, 2.1),
        (0.02, 0.84, 0.22, 0.02 + view_lean * 0.8, 0.07, 3.4),
        (0.18, 0.76, 0.20, 0.05 + view_lean * 0.8, -0.08, 4.6),
        (0.34, 0.60, 0.18, 0.09 + view_lean * 0.8, 0.07, 5.7),
    ]
    for xof, hf, wf, lf, cf, poff in mid_specs:
        is_center = (cr > 0.0) and (abs(xof) <= cr * 0.48)
        op_m = 0.12 if is_center else 0.78
        mh_raw = h * hf * aerial_h_comp * (0.92 + 0.08 * math.cos(phase + poff))
        mh_cur = min(mh_raw * 0.54, max_center_h * 0.92) if is_center else mh_raw
        d = _flame_tongue_path(
            cx + w * xof,
            y_base - abs(xof) * w * 0.05,
            mh_cur,
            w * wf,
            w * lf,
            w * cf,
            phase + poff,
        )
        parts.append(
            f'<path d="{d}" fill="url(#{p}_mid)" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * (0.52 if is_center else 0.80):.2f}" '
            f'stroke-linejoin="round" opacity="{op_m:.2f}"/>'
        )

    # 4. Inner bright parchment-gold core tongues leaping from the base
    core_specs = [
        (-0.22, 0.44, 0.14, -0.04 + view_lean * 0.5, 0.05, 1.1),
        (-0.07, 0.56, 0.15, -0.01 + view_lean * 0.5, -0.05, 2.7),
        (0.08, 0.54, 0.15, 0.02 + view_lean * 0.5, 0.05, 4.1),
        (0.22, 0.42, 0.13, 0.05 + view_lean * 0.5, -0.05, 5.4),
    ]
    for xof, hf, wf, lf, cf, poff in core_specs:
        is_center = (cr > 0.0) and (abs(xof) <= cr * 0.36)
        op_c = 0.16 if is_center else 0.74
        ch_raw = h * hf * aerial_h_comp * (0.90 + 0.10 * math.sin(phase * 2.0 + poff))
        ch_cur = min(ch_raw * 0.68, max_center_h * 0.85) if is_center else ch_raw
        d = _flame_tongue_path(
            cx + w * xof,
            y_base,
            ch_cur,
            w * wf,
            w * lf,
            w * cf,
            phase * 2.0 + poff,
            steps=10,
        )
        parts.append(
            f'<path d="{d}" fill="url(#{p}_core)" stroke="none" opacity="{op_c:.2f}"/>'
        )

    # 5. Rising ember motes, levitating aura pebbles & calligraphic spark wisps (clearing face pocket)
    n_embers = 18
    for i in range(n_embers):
        seed_u = _hash01(i, 17)
        u = (seed_u + t_val * float(1 + (i % 2))) % 1.0
        x_lane = (_hash01(i, 41) - 0.5) * 2.0
        ex = (
            cx
            + x_lane * w * (0.48 + 0.16 * u)
            + w * view_lean * 0.6 * u
            + math.sin(u * 3.5 * math.pi + i * 1.3) * w * 0.06
        )
        ey = y_base - h * aerial_h_comp * (0.08 + 0.96 * u)
        if cr > 0.0 and face_rx > 1.0 and face_ry > 1.0:
            if ((ex - cx) / face_rx) ** 2 + ((ey - face_cy) / face_ry) ** 2 < 1.05:
                ex = cx + (face_rx * 1.16) * (1.0 if ex >= cx else -1.0)
        er = max(1.6, min(w, h) * 0.017 * (1.18 - 0.70 * u))
        eop = math.sin(u * math.pi) * 0.94
        parts.append(
            f'<polygon points="{ex:.2f},{ey - er * 1.65:.2f} '
            f'{ex + er * 0.85:.2f},{ey:.2f} '
            f'{ex:.2f},{ey + er * 1.15:.2f} '
            f'{ex - er * 0.85:.2f},{ey:.2f}" '
            f'fill="{pal["ember"]}" stroke="{pal["ember_rim"]}" '
            f'stroke-width="{ink_w * 0.45:.2f}" opacity="{eop:.3f}"/>'
        )

    # 6. Drifting sacred lotus petals & warm-ivory bokeh motes rising strictly outside face pocket
    petal_layer = _sacred_petal_motes_svg(min(w, h) * 0.68, t_val, vn, ink_w, count=10, seed=173, min_clear_frac=cr)
    parts.append(f'<g transform="translate({cx:.2f} {cy - h * 0.06:.2f})">{petal_layer}</g>')

    return f'<g id="{p}_root">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# 6. EFFECT 3: DEMON SLAYER-STYLE TEXTURED BRUSHWORK ELEMENTAL SLASHES
# ---------------------------------------------------------------------------

def elemental_smear_arc(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float = 0.5,
    element: str = "lotus_wind",
    width: float = 46.0,
    curve: float = 0.35,
    uid: str = "smr",
) -> str:
    """Demon Slayer / Ukiyo-e textured calligraphic brushwork elemental slash ribbon.

    Draws a sweeping multi-layered brushwork arc from `(x0, y0)` to `(x1, y1)` with
    dry-brush bristle trails, ink-splatter droplets, and element-authentic motifs:
      - "agni_fire": layered vermilion-saffron-ivory Hinokami flame scrolls + rising embers
      - "vayu_wind": warm jade-sage & parchment spiral gusts + swirling veined leaves
      - "lotus_wind": warm saffron-cream & jade wind spiral gusts + swirling lotus petals
      - "varuna_water" / "water_wave": warm indigo-teal-ivory Ukiyo-e clawed wave foam (zero cold cyan)
      - "indra_thunder" / "vajra_lightning": forked warm-amber/gold fractal lightning arcs + spark motes
      - "asura_smoke": deep plum-indigo & crimson ember smoke volutes

    Args:
        x0, y0: Start point of weapon swing arc.
        x1, y1: End point of weapon swing arc.
        t: Animation progress in [0.0, 1.0].
        element: Element key from `ELEMENTAL_SMEAR_TYPES`.
        width: Peak ribbon thickness in SVG units.
        curve: Signed perpendicular bow factor as a fraction of chord length.
        uid: Unique prefix for all `<defs>` IDs in the returned fragment.

    Returns:
        Self-contained SVG `<g>` fragment string.
    """
    uid = _w3_uid(uid, "smr")
    p = _sanitize_uid(uid, "smr")
    elem = element if element in ELEMENTAL_SMEAR_TYPES else "lotus_wind"
    t_c = _clamp01(t)
    w = max(8.0, _finite(width, 46.0))
    curve = _finite(curve, 0.35)

    p0 = (_finite(x0, 200.0), _finite(y0, 400.0))
    p2 = (_finite(x1, 800.0), _finite(y1, 600.0))
    dx = p2[0] - p0[0]
    dy = p2[1] - p0[1]
    chord = math.hypot(dx, dy)
    if chord < 1e-3 or not math.isfinite(chord):
        dx, dy, chord = 120.0, 0.0, 120.0
        p2 = (p0[0] + dx, p0[1])
    nx = -dy / chord
    ny = dx / chord
    p1 = (
        0.5 * (p0[0] + p2[0]) + nx * chord * curve,
        0.5 * (p0[1] + p2[1]) + ny * chord * curve,
    )

    # Active sweeping window along the arc [u_tail, u_head]
    u_head = _clamp01(_ease_out_cubic(min(1.0, t_c * 1.28 + 0.18)))
    u_tail = _clamp01(max(0.0, (t_c - 0.16) / 0.84) * 0.52)
    if u_head - u_tail < 0.18:
        u_tail = max(0.0, u_head - 0.18)

    ink_w = max(1.4, w * 0.048)
    n_samples = 30

    # Element palette config (100% strict warm-crayon safe)
    if elem == "vayu_wind":
        c_tail, c_mid, c_head, c_core, c_ink = JADE_DEEP, JADE_SAGE, JADE_LIGHT, PARCHMENT_LIGHT, INK
        c_bristle_hi = CREAM_CORE
    elif elem == "lotus_wind":
        c_tail, c_mid, c_head, c_core, c_ink = JADE_SAGE, PARCHMENT_LIGHT, CREAM_CORE, CREAM_CORE, INK
        c_bristle_hi = GOLD_LIGHT
    elif elem in ("vajra_lightning", "indra_thunder"):
        c_tail, c_mid, c_head, c_core, c_ink = GOLD_DEEP, OCHRE_WARM, AMBER_GLOW, CREAM_CORE, INK
        c_bristle_hi = CREAM_CORE
    elif elem == "agni_fire":
        c_tail, c_mid, c_head, c_core, c_ink = KUMKUM, VERMILION, SAFFRON, CREAM_CORE, INK
        c_bristle_hi = GOLD_LIGHT
    elif elem == "asura_smoke":
        c_tail, c_mid, c_head, c_core, c_ink = INK_DEEP, DEEP_PLUM, PLUM_MID, VERMILION, INK_DEEP
        c_bristle_hi = SAFFRON
    else:  # water_wave / varuna_water (warm twilight-indigo + sage-jade + parchment foam, 0 cold cyan)
        c_tail, c_mid, c_head, c_core, c_ink = TWILIGHT_INDIGO, JADE_DEEP, JADE_SAGE, PARCHMENT_FOAM, INK_SEPIA
        c_bristle_hi = GOLD_LIGHT

    defs = (
        f'<defs>'
        f'<linearGradient id="{p}_satsuei" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{c_tail}" stop-opacity="0.0"/>'
        f'<stop offset="34%" stop-color="{c_mid}" stop-opacity="0.26"/>'
        f'<stop offset="78%" stop-color="{c_head}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{c_core}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_ribbon" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{c_tail}" stop-opacity="0.20"/>'
        f'<stop offset="30%" stop-color="{c_mid}" stop-opacity="0.82"/>'
        f'<stop offset="74%" stop-color="{c_head}" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="{c_core}" stop-opacity="0.94"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_midband" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{c_head}" stop-opacity="0.0"/>'
        f'<stop offset="36%" stop-color="{c_head}" stop-opacity="0.68"/>'
        f'<stop offset="86%" stop-color="{c_core}" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_core" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{c_core}" stop-opacity="0.0"/>'
        f'<stop offset="40%" stop-color="{c_core}" stop-opacity="0.84"/>'
        f'<stop offset="92%" stop-color="{CREAM_CORE}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # Sample spine, normals, and calligraphic brush pressure envelope (whip-sharp tip & lean entry)
    spine: List[Tuple[float, float]] = []
    normals: List[Tuple[float, float]] = []
    outer_pts: List[Tuple[float, float]] = []
    half_out_arr: List[float] = []
    half_in_arr: List[float] = []

    boil_step, t_boil = _boil_step_12hz(t_c, 12.0)
    curve_sign = 1.0 if curve >= 0.0 else -1.0
    for i in range(n_samples + 1):
        s = i / float(n_samples)
        u = _lerp(u_tail, u_head, s)
        sx, sy = _quad_pt(p0, p1, p2, u)
        tx, ty = _quad_tangent(p0, p1, p2, u)
        onx = -ty * curve_sign
        ony = tx * curve_sign
        env = (math.sin(math.pi * (s ** 0.66)) ** 1.10) * (0.72 + 0.38 * math.sin(math.pi * (s ** 0.85)))
        # 12 Hz on-twos crayon boil + calligraphic brush pressure modulation
        boil_w = _boil_jitter(i, boil_step, 151, 0.055)
        wob = 1.0 + 0.08 * math.sin(s * 15.0 - t_boil * 9.0) + 0.035 * math.cos(s * 27.0) + boil_w
        ho = w * 0.66 * env * wob
        hi = w * 0.36 * env * (1.0 - 0.05 * math.sin(s * 12.0) + boil_w * 0.6)
        spine.append((sx, sy))
        normals.append((onx, ony))
        half_out_arr.append(ho)
        half_in_arr.append(hi)
        outer_pts.append((sx + onx * ho, sy + ony * ho))

    parts: List[str] = [defs]

    # Layer 0: Translucent warm-crayon satsuei luminance aura behind the brushwork arc
    n_seed = 13 if elem == "agni_fire" else (29 if "wind" in elem else (47 if "water" in elem else 71))
    boil_off = boil_step % 8
    satsuei_d = _sumi_tapered_ribbon_path(
        spine, normals, [v * 1.34 for v in half_out_arr], [v * 1.24 for v in half_in_arr],
        notch_seed=n_seed + 5 + (boil_step % 6), notch_depth=0.14,
    )
    parts.append(f'<path d="{satsuei_d}" fill="url(#{p}_satsuei)" stroke="none"/>')

    # Layer 1: Calligraphic sumi-e tapered smear ribbon with 12 Hz boiled dry-brush notches & warm-sepia ink contour
    ribbon_d = _sumi_tapered_ribbon_path(
        spine, normals, half_out_arr, half_in_arr, notch_seed=n_seed + boil_off, notch_depth=0.30,
    )
    parts.append(
        f'<path d="{ribbon_d}" fill="url(#{p}_ribbon)" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.88:.2f}" stroke-linejoin="round"/>'
    )

    # Layer 2: Secondary mid-tone brushwork sweep inside the ribbon
    mid_d = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.66 for v in half_out_arr], [v * 0.48 for v in half_in_arr],
        notch_seed=n_seed + 11 + boil_off, notch_depth=0.22,
    )
    parts.append(f'<path d="{mid_d}" fill="url(#{p}_midband)" stroke="none"/>')

    # Layer 3: Inner bright calligraphic warm-gold/ivory speed core
    core_d = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.34 for v in half_out_arr], [v * 0.20 for v in half_in_arr],
        notch_seed=n_seed + 23 + (boil_step % 6), notch_depth=0.15,
    )
    parts.append(f'<path d="{core_d}" fill="url(#{p}_core)" stroke="none"/>')

    # Layer 3b: Variable-weight warm-sepia leading & trailing sumi-e ink tapers + 12 Hz gold/vermilion crest highlight
    d_lead_sepia = _tapered_sepia_leading_wedge(
        spine, normals, half_out_arr, ink_w, boil_step=boil_step, seed=157 + n_seed,
    )
    if d_lead_sepia:
        parts.append(f'<path d="{d_lead_sepia}" fill="{INK_SEPIA}" stroke="none" opacity="0.92"/>')
    d_trail_sepia = _tapered_sepia_trailing_wedge(
        spine, normals, half_in_arr, ink_w, boil_step=boil_step, seed=163 + n_seed,
    )
    if d_trail_sepia:
        parts.append(f'<path d="{d_trail_sepia}" fill="{INK_SEPIA}" stroke="none" opacity="0.80"/>')
    parts.append(
        _tapered_crest_highlight_svg(
            spine, normals, half_out_arr, ink_w, boil_step,
            gold_col=GOLD_LIGHT,
            vermilion_col=VERMILION if elem in ("agni_fire", "asura_smoke", "vajra_lightning", "indra_thunder") else SAFFRON,
            seed=173 + n_seed,
        )
    )
    parts.append(
        _sepia_ink_contour_edges(
            spine, normals, half_out_arr, half_in_arr, ink_w,
            outer_col=INK_SEPIA, rim_col=c_bristle_hi, inner_col=INK_SEPIA,
        )
    )

    # Layer 4: Universal Demon Slayer dry-brush split-bristle hairlines & ink splatter (12 Hz boiled)
    parts.append(
        _brush_bristle_trails(
            spine, normals, w, c_ink, c_bristle_hi, ink_w, t_boil,
            seed=n_seed + (boil_step % 6),
        )
    )

    # Layer 5: Element-specific Ukiyo-e / Demon Slayer calligraphic motifs
    if elem in ("vayu_wind", "lotus_wind"):
        is_vayu = (elem == "vayu_wind")
        # Flowing jade-sage & parchment wind streamlines
        for offset_f, st_col, op, sw_m in (
            (0.46, CREAM_CORE, 0.86, 0.88),
            (0.18, JADE_LIGHT if is_vayu else SAFFRON, 0.82, 0.72),
            (-0.22, JADE_DEEP if is_vayu else INK, 0.68, 0.76),
        ):
            pts_l = [
                f"{spine[i][0] + normals[i][0] * w * offset_f * math.sin(math.pi * i / n_samples):.2f},"
                f"{spine[i][1] + normals[i][1] * w * offset_f * math.sin(math.pi * i / n_samples):.2f}"
                for i in range(2, n_samples - 1)
            ]
            parts.append(
                f'<polyline points="{" ".join(pts_l)}" fill="none" stroke="{st_col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" opacity="{op:.2f}"/>'
            )

        # Coiled Ukiyo-e / Vayu spiral wind gusts peeling off the outer and inner slipstream
        for k in range(5):
            s_e = _lerp(0.18, 0.88, k / 4.0)
            idx = min(n_samples - 1, max(1, int(round(s_e * n_samples))))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            side = 1.0 if k % 2 == 0 else -0.78
            ex = sx + onx * side * w * (0.68 + 0.22 * math.sin(math.pi * s_e))
            ey = sy + ony * side * w * (0.68 + 0.22 * math.sin(math.pi * s_e))
            er = w * (0.24 + 0.14 * math.sin(math.pi * s_e))
            ang = math.degrees(math.atan2(ony, onx)) + t_c * 160.0 + k * 55.0
            parts.append(
                _vayu_spiral_eddy_svg(
                    ex, ey, er, ang,
                    JADE_SAGE if is_vayu else SAFFRON,
                    PARCHMENT_LIGHT, INK, ink_w * 0.85,
                )
            )

        # Swirling botanical veined leaves (Vayu) or hand-drawn lotus petals (Lotus Wind)
        for k in range(10):
            s_p = _lerp(0.10, 0.94, k / 9.0)
            idx = min(n_samples, max(0, int(round(s_p * n_samples))))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            drift = ((k % 3) - 1.0) * w * 0.56 + math.sin(t_c * 6.5 + k * 1.4) * w * 0.18
            px = sx + onx * drift
            py = sy + ony * drift
            ang = math.degrees(math.atan2(ony, onx)) + k * 39.0 + t_c * 155.0
            pr = w * (0.26 + 0.12 * _hash01(k, 13))
            if is_vayu:
                leaf_col = JADE_SAGE if k % 3 == 0 else (JADE_LIGHT if k % 3 == 1 else LEAF_GOLD)
                parts.append(
                    f'<g transform="translate({px:.2f} {py:.2f}) rotate({ang:.1f})">'
                    f'<path d="M {-pr:.2f} 0 Q {-pr * 0.2:.2f} {-pr * 0.62:.2f} {pr:.2f} 0 '
                    f'Q {-pr * 0.2:.2f} {pr * 0.62:.2f} {-pr:.2f} 0 Z" '
                    f'fill="{leaf_col}" stroke="{INK}" stroke-width="{ink_w * 0.56:.2f}"/>'
                    f'<line x1="{-pr * 0.82:.2f}" y1="0" x2="{pr * 0.72:.2f}" y2="0" '
                    f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.34:.2f}" opacity="0.78"/>'
                    f'</g>'
                )
            else:
                petal_col = LOTUS_ROSE if k % 2 == 0 else LOTUS_BLUSH
                parts.append(
                    f'<g transform="translate({px:.2f} {py:.2f}) rotate({ang:.1f})">'
                    f'<path d="M {-pr:.2f} 0 Q 0 {-pr * 0.68:.2f} {pr:.2f} 0 '
                    f'Q 0 {pr * 0.68:.2f} {-pr:.2f} 0 Z" '
                    f'fill="{petal_col}" stroke="{INK}" stroke-width="{ink_w * 0.58:.2f}"/>'
                    f'<line x1="{-pr * 0.6:.2f}" y1="0" x2="{pr * 0.55:.2f}" y2="0" '
                    f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.35:.2f}" opacity="0.72"/>'
                    f'</g>'
                )

    elif elem in ("vajra_lightning", "indra_thunder"):
        # Multi-layered crackling thunder spine (warm-ink halo + amber-gold + blazing ivory core)
        zig_pts: List[str] = []
        zig_pts2: List[str] = []
        for i in range(1, n_samples):
            s = i / float(n_samples)
            env_s = math.sin(math.pi * s)
            j1 = (1.0 if i % 2 == 0 else -1.0) * w * (0.28 + 0.12 * _hash01(i, 61)) * env_s
            j2 = (-1.0 if i % 2 == 0 else 1.0) * w * (0.18 + 0.08 * _hash01(i, 67)) * env_s
            zig_pts.append(f"{spine[i][0] + normals[i][0] * j1:.2f},{spine[i][1] + normals[i][1] * j1:.2f}")
            zig_pts2.append(f"{spine[i][0] + normals[i][0] * j2:.2f},{spine[i][1] + normals[i][1] * j2:.2f}")
        for z_str, sw_ink, sw_mid, sw_core in (
            (" ".join(zig_pts), 2.15, 1.45, 0.85),
            (" ".join(zig_pts2), 1.35, 0.90, 0.50),
        ):
            parts.append(
                f'<polyline points="{z_str}" fill="none" stroke="{INK}" '
                f'stroke-width="{ink_w * sw_ink:.2f}" stroke-linejoin="miter"/>'
            )
            parts.append(
                f'<polyline points="{z_str}" fill="none" stroke="{AMBER_GLOW}" '
                f'stroke-width="{ink_w * sw_mid:.2f}" stroke-linejoin="miter"/>'
            )
            parts.append(
                f'<polyline points="{z_str}" fill="none" stroke="{CREAM_CORE}" '
                f'stroke-width="{ink_w * sw_core:.2f}" stroke-linejoin="miter"/>'
            )

        # Forked warm-amber/gold fractal lightning arcs with secondary sub-branches + spark motes
        for k in range(8):
            idx = int(round(_lerp(3, n_samples - 2, k / 7.0)))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            tx, ty = -ony * curve_sign, onx * curve_sign
            side = 1.0 if k % 2 == 0 else -0.82
            fl = w * (0.88 + 0.56 * _hash01(k, 7))
            x_a = sx + onx * side * fl * 0.38 + tx * fl * 0.24
            y_a = sy + ony * side * fl * 0.38 + ty * fl * 0.24
            x_b = sx + onx * side * fl * 0.72 - tx * fl * 0.16
            y_b = sy + ony * side * fl * 0.72 - ty * fl * 0.16
            x_c = sx + onx * side * fl * 1.18 + tx * fl * 0.26
            y_c = sy + ony * side * fl * 1.18 + ty * fl * 0.26
            pts_f = f"{sx:.2f},{sy:.2f} {x_a:.2f},{y_a:.2f} {x_b:.2f},{y_b:.2f} {x_c:.2f},{y_c:.2f}"
            # Secondary fractal sub-branch from elbow (x_b, y_b)
            sub_x = x_b + onx * side * fl * 0.42 - tx * fl * 0.34
            sub_y = y_b + ony * side * fl * 0.42 - ty * fl * 0.34
            pts_sub = f"{x_b:.2f},{y_b:.2f} {sub_x:.2f},{sub_y:.2f}"
            for seg_pts, sw_scale in ((pts_f, 1.0), (pts_sub, 0.72)):
                parts.append(
                    f'<polyline points="{seg_pts}" fill="none" stroke="{INK}" '
                    f'stroke-width="{ink_w * 1.45 * sw_scale:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
                )
                parts.append(
                    f'<polyline points="{seg_pts}" fill="none" stroke="{AMBER_GLOW}" '
                    f'stroke-width="{ink_w * 0.92 * sw_scale:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
                )
                parts.append(
                    f'<polyline points="{seg_pts}" fill="none" stroke="{CREAM_CORE}" '
                    f'stroke-width="{ink_w * 0.48 * sw_scale:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
                )
            # Crackling spark diamond mote at fork tip
            sd = max(2.2, w * 0.082)
            parts.append(
                f'<polygon points="{x_c:.2f},{y_c - sd * 1.4:.2f} {x_c + sd * 0.85:.2f},{y_c:.2f} '
                f'{x_c:.2f},{y_c + sd * 1.4:.2f} {x_c - sd * 0.85:.2f},{y_c:.2f}" '
                f'fill="{CREAM_CORE}" stroke="{INK}" stroke-width="{ink_w * 0.42:.2f}"/>'
            )

    elif elem == "agni_fire":
        # Sweeping Hinokami Kagura / Agni layered vermilion-saffron-ivory calligraphic flame scrolls
        for k in range(8):
            s_f = _lerp(0.12, 0.92, k / 7.0)
            idx = min(n_samples - 1, max(2, int(round(s_f * n_samples))))
            bx, by = outer_pts[idx]
            idx_prev = max(0, idx - 3)
            endx, endy = outer_pts[idx_prev]
            onx, ony = normals[idx]
            tx, ty = -ony * curve_sign, onx * curve_sign
            fh = w * (0.72 + 0.48 * math.sin(math.pi * s_f))
            # Dramatic S-curved calligraphic flame crest whipping backward along the slash
            c1x = bx + onx * fh * 0.78 + tx * fh * 0.24
            c1y = by + ony * fh * 0.78 + ty * fh * 0.24
            tipx = bx + onx * fh * 1.06 - tx * fh * 0.78
            tipy = by + ony * fh * 1.06 - ty * fh * 0.78
            c2x = endx + onx * fh * 0.42 - tx * fh * 0.44
            c2y = endy + ony * fh * 0.42 - ty * fh * 0.44
            outer_col = VERMILION if k % 2 == 0 else FLAME_ORANGE
            d_outer_f = (
                f"M {bx:.2f} {by:.2f} Q {c1x:.2f} {c1y:.2f} {tipx:.2f} {tipy:.2f} "
                f"Q {c2x:.2f} {c2y:.2f} {endx:.2f} {endy:.2f} Z"
            )
            parts.append(
                f'<path d="{d_outer_f}" fill="{outer_col}" stroke="{INK}" '
                f'stroke-width="{ink_w * 0.80:.2f}" stroke-linejoin="round"/>'
            )
            # Inner saffron-ivory calligraphic flame tongue nested inside the scroll
            in_bx = _lerp(bx, endx, 0.25)
            in_by = _lerp(by, endy, 0.25)
            in_ex = _lerp(bx, endx, 0.78)
            in_ey = _lerp(by, endy, 0.78)
            in_tipx = _lerp(in_bx, tipx, 0.68)
            in_tipy = _lerp(in_by, tipy, 0.68)
            d_inner_f = (
                f"M {in_bx:.2f} {in_by:.2f} "
                f"Q {in_bx + onx * fh * 0.46:.2f} {in_by + ony * fh * 0.46:.2f} {in_tipx:.2f} {in_tipy:.2f} "
                f"Q {in_ex + onx * fh * 0.22:.2f} {in_ey + ony * fh * 0.22:.2f} {in_ex:.2f} {in_ey:.2f} Z"
            )
            parts.append(
                f'<path d="{d_inner_f}" fill="{CREAM_CORE if k % 2 == 0 else GOLD_LIGHT}" stroke="none" opacity="0.90"/>'
            )

        # Rising shower of diamond & teardrop glowing embers drifting upward from the slash
        for e_i in range(14):
            s_e = _lerp(0.08, 0.96, e_i / 13.0)
            idx = min(n_samples, max(0, int(round(s_e * n_samples))))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            lift = w * (0.52 + 0.78 * _hash01(e_i, 83))
            ex = sx + onx * lift * (1.0 if e_i % 4 != 0 else -0.65)
            ey = sy + ony * lift * (1.0 if e_i % 4 != 0 else -0.65) - w * 0.25 * _hash01(e_i, 89)
            er = max(1.8, w * (0.055 + 0.048 * _hash01(e_i, 93)))
            ecol = CREAM_CORE if e_i % 3 == 0 else (GOLD_LIGHT if e_i % 3 == 1 else SAFFRON)
            parts.append(
                f'<polygon points="{ex:.2f},{ey - er * 1.45:.2f} {ex + er * 0.8:.2f},{ey:.2f} '
                f'{ex:.2f},{ey + er * 1.15:.2f} {ex - er * 0.8:.2f},{ey:.2f}" '
                f'fill="{ecol}" stroke="{VERMILION}" stroke-width="{ink_w * 0.38:.2f}"/>'
            )

    elif elem == "asura_smoke":
        # Billowing deep plum-indigo smoke volutes + glowing crimson ember specks
        for k in range(8):
            s_m = _lerp(0.12, 0.88, k / 7.0)
            idx = min(n_samples - 1, max(1, int(round(s_m * n_samples))))
            bx, by = outer_pts[idx]
            onx, ony = normals[idx]
            rad = w * (0.26 + 0.20 * math.sin(math.pi * s_m) + 0.06 * _hash01(k, 23))
            cx_s = bx + onx * rad * 0.35
            cy_s = by + ony * rad * 0.35
            fill_s = DEEP_PLUM if k % 2 == 0 else PLUM_MID
            parts.append(
                f'<circle cx="{cx_s:.2f}" cy="{cy_s:.2f}" r="{rad:.2f}" '
                f'fill="{fill_s}" fill-opacity="0.84" stroke="{INK_DEEP}" '
                f'stroke-width="{ink_w * 0.85:.2f}"/>'
            )
            parts.append(
                f'<circle cx="{cx_s - onx * rad * 0.25:.2f}" cy="{cy_s - ony * rad * 0.25:.2f}" '
                f'r="{rad * 0.42:.2f}" fill="{CRIMSON}" fill-opacity="0.38" stroke="none"/>'
            )
        for k in range(12):
            s_e = _lerp(0.08, 0.94, k / 11.0)
            idx = min(n_samples, max(0, int(round(s_e * n_samples))))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            off = (_hash01(k, 31) - 0.35) * w * 1.22
            ex = sx + onx * off
            ey = sy + ony * off
            er = max(1.8, w * (0.055 + 0.04 * _hash01(k, 37)))
            parts.append(
                f'<polygon points="{ex:.2f},{ey - er:.2f} {ex + er * 0.75:.2f},{ey:.2f} '
                f'{ex:.2f},{ey + er:.2f} {ex - er * 0.75:.2f},{ey:.2f}" '
                f'fill="{VERMILION if k % 2 == 0 else SAFFRON}" stroke="{INK_DEEP}" '
                f'stroke-width="{ink_w * 0.35:.2f}"/>'
            )

    else:  # water_wave / varuna_water (warm sage-jade + twilight-indigo + parchment foam, 0 cold cyan)
        # Layered Ukiyo-e internal current bands in parchment foam, twilight indigo, warm sage-jade & gold glint
        for offset_f, st_col, sw_m, op_w in (
            (0.38, PARCHMENT_LIGHT, 1.02, 0.90),
            (0.18, TWILIGHT_INDIGO, 0.88, 0.84),
            (-0.02, JADE_LIGHT, 0.78, 0.86),
            (-0.18, INDIGO_MID, 0.74, 0.78),
            (-0.30, JADE_DEEP, 0.84, 0.84),
        ):
            pts_w = [
                f"{spine[i][0] + normals[i][0] * w * offset_f * math.sin(math.pi * i / n_samples):.2f},"
                f"{spine[i][1] + normals[i][1] * w * offset_f * math.sin(math.pi * i / n_samples):.2f}"
                for i in range(2, n_samples - 1)
            ]
            parts.append(
                f'<polyline points="{" ".join(pts_w)}" fill="none" stroke="{st_col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" opacity="{op_w:.2f}"/>'
            )

        # Multi-fingered Hokusai / Demon Slayer Ukiyo-e cresting wave claws along the outer arc
        for k in range(6):
            s_w = _lerp(0.16, 0.90, k / 5.0)
            idx = min(n_samples - 1, max(2, int(round(s_w * n_samples))))
            bx, by = outer_pts[idx]
            idx_prev = max(0, idx - 3)
            endx, endy = outer_pts[idx_prev]
            onx, ony = normals[idx]
            tx, ty = -ony * curve_sign, onx * curve_sign
            ch = w * (0.58 + 0.36 * math.sin(math.pi * s_w))
            parts.append(
                _ukiyoe_wave_claw_svg(
                    bx, by, endx, endy, onx, ony, tx, ty, ch,
                    INK_SEPIA, ink_w, PARCHMENT_FOAM, PARCHMENT_LIGHT, JADE_DEEP if k % 2 == 0 else TWILIGHT_INDIGO,
                )
            )

        # Swirling Ukiyo-e whirlpool foam curls inside the lower wave wake
        for k in range(3):
            s_c = _lerp(0.24, 0.78, k / 2.0)
            idx = min(n_samples - 1, max(1, int(round(s_c * n_samples))))
            sx, sy = spine[idx]
            onx, ony = normals[idx]
            cx_w = sx - onx * w * 0.22
            cy_w = sy - ony * w * 0.22
            parts.append(
                _vayu_spiral_eddy_svg(
                    cx_w, cy_w, w * 0.20, t_c * 140.0 + k * 90.0,
                    PARCHMENT_FOAM, PARCHMENT_LIGHT, TWILIGHT_INDIGO, ink_w * 0.72,
                )
            )

    return f'<g id="{p}_root">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# 7. EFFECT 4: WEAPON CLASH SPARKS
# ---------------------------------------------------------------------------

def weapon_clash_sparks(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "gold_vermilion",
    uid: str = "cls",
    view: str = "front",
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Dramatic 8-point asymmetric anime clash star + undulating pressure shockwaves + spark ribbons.

    Anchored at the exact weapon contact point `(cx, cy)`.

    Args:
        cx, cy: Exact weapon contact coordinates.
        t: Animation progress in [0.0, 1.0].
        scale: Overall size multiplier.
        tone: Palette tone — "gold_vermilion" (default), "vajra_amber", "shakti_crimson",
              "twilight_indigo", or "asura_ember".
        uid: Unique prefix for all `<defs>` IDs in the returned fragment.

    Returns:
        Self-contained SVG `<g>` fragment string.
    """
    uid = _w3_uid(uid, "cls")
    p = _sanitize_uid(uid, "cls")
    pal = CLASH_TONES.get(tone, CLASH_TONES["gold_vermilion"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_c = _clamp01(t)
    sc = max(0.2, _finite(scale, 1.0))
    ink_w = max(1.3, 2.0 * sc)

    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    view_tf = _view_foreshorten_transform(vn, camera_pitch_deg)
    boil_step, t_boil = _boil_step_12hz(t_c, 12.0)
    star_sc = sc * (0.55 + 0.55 * math.sin(min(1.0, t_c * 1.15 + 0.18) * math.pi * 0.72)) * (1.0 + _boil_jitter(1, boil_step, 211, 0.045))
    ring_r = (24.0 + 106.0 * _ease_out_cubic(t_c)) * sc
    ring_op = _clamp(0.84 - t_c * 0.58, 0.20, 0.78)
    flash_r = (46.0 + 38.0 * _ease_out_cubic(t_c)) * sc

    # Silhouette-safe tight clash flash: punchy core at weapon intersection, rapid clean falloff
    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_flash" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.84"/>'
        f'<stop offset="30%" stop-color="{pal["mid"]}" stop-opacity="0.40"/>'
        f'<stop offset="64%" stop-color="{pal["outer"]}" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{p}_star" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["core"]}" stop-opacity="0.96"/>'
        f'<stop offset="52%" stop-color="{pal["mid"]}" stop-opacity="0.92"/>'
        f'<stop offset="100%" stop-color="{pal["outer"]}" stop-opacity="0.88"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    parts: List[str] = [defs]

    # 1. Radiant impact flash halo + concentric warm-gold shimmer arcs (view-foreshortened shock plane)
    plane_parts: List[str] = [
        f'<circle cx="0" cy="0" r="{flash_r:.2f}" fill="url(#{p}_flash)" stroke="none"/>'
    ]
    shimmer_r = ring_r * 1.18
    for s_i in range(6):
        a0 = s_i * 60.0 + t_c * 38.0
        d_arc = _shimmer_arc_path(0.0, 0.0, shimmer_r, a0, a0 + 26.0, steps=6)
        plane_parts.append(
            f'<path d="{d_arc}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.72:.2f}" stroke-linecap="round" '
            f'opacity="{ring_op * 0.68:.3f}"/>'
        )

    # 2. Undulating hand-drawn 12 Hz boiled pressure shockwave rings + variable-weight sepia tapers
    outer_ring_d = _undulating_ellipse_wave_path(
        0.0, 0.0, ring_r, ring_r,
        amp=(3.2 + _boil_jitter(2, boil_step, 217, 0.65)) * sc,
        freq=9, phase=t_boil * 5.0, segments=36,
    )
    inner_ring_d = _wobble_ring_path(0.0, 0.0, ring_r * 0.76, 28, (1.8 + _boil_jitter(3, boil_step, 221, 0.4)) * sc, -t_boil * 3.5)
    plane_parts.append(
        f'<path d="{outer_ring_d}" fill="none" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 1.55:.2f}" opacity="{ring_op * 0.86:.3f}"/>'
    )
    plane_parts.append(
        f'<path d="{outer_ring_d}" fill="none" stroke="{pal["ring"]}" '
        f'stroke-width="{ink_w * 1.00:.2f}" opacity="{ring_op:.3f}"/>'
    )
    plane_parts.append(
        f'<path d="{inner_ring_d}" fill="none" stroke="{GOLD_LIGHT}" '
        f'stroke-width="{ink_w * 0.78:.2f}" stroke-dasharray="{12.0 * sc:.1f} {9.0 * sc:.1f}" '
        f'opacity="{ring_op * 0.90:.3f}"/>'
    )
    # 4 variable-weight warm-sepia calligraphic taper arcs + broken-crayon outer tooth arcs
    for tap_i in range(4):
        ta0 = tap_i * 90.0 + t_boil * 48.0 + _boil_jitter(tap_i, boil_step, 227, 4.0)
        d_tap = _tapered_sepia_arc_wedge(
            0.0, 0.0, ring_r * 1.03, ta0, ta0 + 38.0,
            w_belly=ink_w * 1.85, steps=8, boil_step=boil_step, seed=233 + tap_i,
        )
        plane_parts.append(f'<path d="{d_tap}" fill="{INK_SEPIA}" stroke="none" opacity="{ring_op * 0.88:.3f}"/>')
        d_hi = _shimmer_arc_path(0.0, 0.0, ring_r * 0.96, ta0 + 6.0, ta0 + 32.0, steps=6)
        plane_parts.append(
            f'<path d="{d_hi}" fill="none" stroke="{VERMILION if tap_i % 2 == 0 else GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.85:.2f}" stroke-linecap="round" opacity="{ring_op * 0.86:.3f}"/>'
        )
        d_tooth = _shimmer_arc_path(0.0, 0.0, ring_r * 1.10, ta0 + 2.0, ta0 + 44.0, steps=7)
        plane_parts.append(
            f'<path d="{d_tooth}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.56:.2f}" stroke-dasharray="{7.5 * sc:.1f} {4.5 * sc:.1f}" '
            f'stroke-linecap="round" opacity="{ring_op * 0.64:.3f}"/>'
        )
    if ap["is_aerial"]:
        # Ground-plane impact shockwave echo below the elevated clash plane + crisp sepia filigree
        plane_parts.append(
            f'<circle cx="0" cy="{ring_r * float(ap["depth_dy_frac"]) * 1.8:.2f}" r="{ring_r * 0.92:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.95:.2f}" '
            f'stroke-dasharray="{10.0 * sc:.1f} {7.0 * sc:.1f}" opacity="{ring_op * 0.52:.3f}"/>'
        )
    plane_parts.append(
        _sepia_filigree_ring_svg(ring_r * 1.04, t_boil, ink_w * 0.85, boil_step, seed=239, arches=8, accent_col=GOLD_LIGHT, opacity=ring_op * 0.68)
    )
    if view_tf:
        parts.append(f'<g transform="{view_tf}">{"".join(plane_parts)}</g>')
    else:
        parts.append("".join(plane_parts))

    # 3. Curling 12 Hz boiled calligraphic spark ribbons (foreshortened cleanly in 40/60 deg aerial views)
    ribbon_elems: List[str] = []
    n_ribbons = 10
    for i in range(n_ribbons):
        base_ang = (360.0 / n_ribbons) * i + 17.0 + (_hash01(i, 5) - 0.5) * 18.0 + _boil_jitter(i, boil_step, 241, 2.2)
        r_start = (14.0 + 38.0 * _ease_out_cubic(t_c)) * sc
        r_len = (48.0 + 56.0 * _hash01(i, 11)) * sc * (0.65 + 0.55 * _ease_out_cubic(t_c)) * (1.0 + _boil_jitter(i, boil_step, 247, 0.06))
        r_end = r_start + r_len
        curl_dir = 1.0 if i % 2 == 0 else -1.0
        sx, sy = _polar(0.0, 0.0, r_start, base_ang)
        c1x, c1y = _polar(0.0, 0.0, r_start + r_len * 0.45, base_ang + curl_dir * 16.0)
        ex, ey = _polar(0.0, 0.0, r_end, base_ang + curl_dir * 6.0)
        w_rib = (4.4 + 2.6 * _hash01(i, 19)) * sc
        px1, py1 = _polar(sx, sy, w_rib * 0.5, base_ang + 90.0)
        px2, py2 = _polar(sx, sy, w_rib * 0.5, base_ang - 90.0)
        c1a_x, c1a_y = _polar(c1x, c1y, w_rib * 0.35, base_ang + 90.0)
        c1b_x, c1b_y = _polar(c1x, c1y, w_rib * 0.35, base_ang - 90.0)
        rib_d = (
            f"M {px1:.2f} {py1:.2f} "
            f"Q {c1a_x:.2f} {c1a_y:.2f} {ex:.2f} {ey:.2f} "
            f"Q {c1b_x:.2f} {c1b_y:.2f} {px2:.2f} {py2:.2f} Z"
        )
        rib_col = pal["spark"] if i % 2 == 0 else pal["spark_alt"]
        rib_op = _clamp(0.92 - t_c * 0.42, 0.38, 0.88)
        ribbon_elems.append(
            f'<path d="{rib_d}" fill="{rib_col}" stroke="{INK_SEPIA}" '
            f'stroke-width="{ink_w * 0.56:.2f}" stroke-linejoin="round" opacity="{rib_op:.3f}"/>'
        )
        # Bold-to-fine warm-sepia leading taper + warm-gold glint along spark ribbon
        ribbon_elems.append(
            f'<path d="M {px1:.2f} {py1:.2f} Q {c1a_x:.2f} {c1a_y:.2f} {ex:.2f} {ey:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.05:.2f}" '
            f'stroke-linecap="round" opacity="{rib_op * 0.90:.3f}"/>'
        )
        ribbon_elems.append(
            f'<path d="M {sx:.2f} {sy:.2f} Q {c1x:.2f} {c1y:.2f} {ex:.2f} {ey:.2f}" '
            f'fill="none" stroke="{GOLD_LIGHT if i % 2 == 0 else CREAM_CORE}" '
            f'stroke-width="{ink_w * 0.46:.2f}" stroke-linecap="round" opacity="{rib_op * 0.88:.3f}"/>'
        )
    if ap["is_aerial"]:
        _rib_sy = float(ap["arc_sy"])
        parts.append(f'<g transform="scale(1.00 {_rib_sy:.3f})">{"".join(ribbon_elems)}</g>')
    else:
        parts.append("".join(ribbon_elems))

    # 4. Dramatic 8-point asymmetric 12 Hz boiled anime clash star (outer sepia/vermilion + warm-gold core)
    ray_specs = [
        (-28.0, 122.0),
        (16.0, 58.0),
        (58.0, 96.0),
        (106.0, 50.0),
        (152.0, 116.0),
        (198.0, 54.0),
        (242.0, 90.0),
        (292.0, 48.0),
    ]
    star_rot = t_c * 14.0 + _boil_jitter(4, boil_step, 251, 1.8)
    outer_star_pts: List[str] = []
    inner_star_pts: List[str] = []
    star_needles: List[str] = []
    for i, (ang, r_tip) in enumerate(ray_specs):
        next_ang = ray_specs[(i + 1) % len(ray_specs)][0]
        if next_ang < ang:
            next_ang += 360.0
        mid_ang = 0.5 * (ang + next_ang)
        rt = r_tip * star_sc * (1.0 + _boil_jitter(i, boil_step, 257, 0.06))
        rv = (16.5 + 3.5 * _hash01(i, 43)) * star_sc
        tx, ty = _polar(0.0, 0.0, rt, ang + star_rot)
        vx, vy = _polar(0.0, 0.0, rv, mid_ang + star_rot)
        outer_star_pts.append(f"{tx:.2f},{ty:.2f}")
        outer_star_pts.append(f"{vx:.2f},{vy:.2f}")

        tx_i, ty_i = _polar(0.0, 0.0, rt * 0.58, ang + star_rot)
        vx_i, vy_i = _polar(0.0, 0.0, rv * 0.56, mid_ang + star_rot)
        inner_star_pts.append(f"{tx_i:.2f},{ty_i:.2f}")
        inner_star_pts.append(f"{vx_i:.2f},{vy_i:.2f}")

        # Crisp warm-vermilion / gold highlight needle down major clash rays
        if i % 2 == 0:
            nx1, ny1 = _polar(0.0, 0.0, rv * 0.72, ang + star_rot)
            nx2, ny2 = _polar(0.0, 0.0, rt * 0.92, ang + star_rot)
            star_needles.append(
                f'<line x1="{nx1:.2f}" y1="{ny1:.2f}" x2="{nx2:.2f}" y2="{ny2:.2f}" '
                f'stroke="{VERMILION if i % 4 == 0 else GOLD_LIGHT}" '
                f'stroke-width="{ink_w * 0.78:.2f}" stroke-linecap="round" opacity="0.86"/>'
            )

    star_block = (
        f'<polygon points="{" ".join(outer_star_pts)}" fill="url(#{p}_star)" '
        f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.28:.2f}" stroke-linejoin="round"/>'
        f'{"".join(star_needles)}'
        f'<polygon points="{" ".join(inner_star_pts)}" fill="{pal["core"]}" stroke="none"/>'
        f'<circle cx="0" cy="0" r="{9.5 * star_sc:.2f}" fill="{pal["core"]}" stroke="none"/>'
    )
    if ap["is_aerial"]:
        _star_sy = float(ap["star_sy"])
        parts.append(f'<g transform="scale(1.00 {_star_sy:.3f})">{star_block}</g>')
    else:
        parts.append(star_block)

    # 5. Scattered flying diamond spark motes (foreshortened in 40/60 deg aerial views)
    for i in range(14):
        ang = _hash01(i, 61) * 360.0
        dist = (32.0 + 98.0 * _ease_out_cubic(t_c) * (0.55 + 0.55 * _hash01(i, 67))) * sc
        sx, sy = _polar(0.0, 0.0, dist, ang)
        if ap["is_aerial"]:
            sy *= float(ap["arc_sy"])
        sd = (3.2 + 3.0 * _hash01(i, 71)) * sc * (1.1 - 0.45 * t_c)
        col = pal["core"] if i % 3 == 0 else (pal["mid"] if i % 3 == 1 else pal["outer"])
        parts.append(
            f'<polygon points="{sx:.2f},{sy - sd:.2f} {sx + sd * 0.72:.2f},{sy:.2f} '
            f'{sx:.2f},{sy + sd:.2f} {sx - sd * 0.72:.2f},{sy:.2f}" '
            f'fill="{col}" stroke="{pal["ink"]}" stroke-width="{ink_w * 0.4:.2f}"/>'
        )

    return f'<g id="{p}_root" transform="translate({cx:.2f} {cy:.2f})">{"".join(parts)}</g>'



# ---------------------------------------------------------------------------
# 7B. V43.0.0 SUMI-E BRUSHWORK RIBBONS & VOLUMETRIC DARSHAN RAYS
# ---------------------------------------------------------------------------

def _sample_brush_arc(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float,
    width: float,
    curve: float,
    n_samples: int = 34,
) -> Tuple[
    Tuple[float, float],
    Tuple[float, float],
    Tuple[float, float],
    List[Tuple[float, float]],
    List[Tuple[float, float]],
    List[float],
    List[float],
    float,
    float,
]:
    """Shared NaN/Inf-safe quadratic brush spine sampler with calligraphic envelope."""
    t_c = _clamp01(t)
    w = max(8.0, _finite(width, 48.0))
    cv = _clamp(_finite(curve, 0.32), -1.2, 1.2)
    p0 = (_finite(x0, 200.0), _finite(y0, 400.0))
    p2 = (_finite(x1, 800.0), _finite(y1, 200.0))
    dx = p2[0] - p0[0]
    dy = p2[1] - p0[1]
    chord = math.hypot(dx, dy)
    if chord < 1e-3 or not math.isfinite(chord):
        dx, dy, chord = 160.0, 0.0, 160.0
        p2 = (p0[0] + dx, p0[1])
    nx = -dy / chord
    ny = dx / chord
    p1 = (
        0.5 * (p0[0] + p2[0]) + nx * chord * cv,
        0.5 * (p0[1] + p2[1]) + ny * chord * cv,
    )

    u_head = _clamp01(_ease_out_cubic(min(1.0, t_c * 1.26 + 0.22)))
    u_tail = _clamp01(max(0.0, (t_c - 0.14) / 0.86) * 0.46)
    if u_head - u_tail < 0.22:
        u_tail = max(0.0, u_head - 0.22)

    curve_sign = 1.0 if cv >= 0.0 else -1.0
    spine: List[Tuple[float, float]] = []
    normals: List[Tuple[float, float]] = []
    half_out: List[float] = []
    half_in: List[float] = []

    for i in range(n_samples + 1):
        s = i / float(n_samples)
        u = _lerp(u_tail, u_head, s)
        sx, sy = _quad_pt(p0, p1, p2, u)
        tx, ty = _quad_tangent(p0, p1, p2, u)
        onx = -ty * curve_sign
        ony = tx * curve_sign
        # Calligraphic brush pressure: lean feathered entry, crisp belly at s~0.64, whip-sharp tip at s=1.0
        env = (math.sin(math.pi * (s ** 0.65)) ** 1.12) * (0.68 + 0.42 * math.sin(math.pi * (s ** 0.86)))
        wob = 1.0 + 0.08 * math.sin(s * 17.0 - t_c * 8.5) + 0.04 * math.cos(s * 29.0)
        spine.append((sx, sy))
        normals.append((onx, ony))
        half_out.append(w * 0.68 * env * wob)
        half_in.append(w * 0.36 * env * (1.0 - 0.05 * math.sin(s * 13.0)))

    return p0, p1, p2, spine, normals, half_out, half_in, curve_sign, t_c


def agni_brush_slash(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float = 0.5,
    width: float = 52.0,
    curve: float = 0.36,
    view: str = "front",
    uid: str = "agb",
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Demon Slayer / Ufotable-inspired Sumi-e Agni fire brushwork slash ribbon.

    Features dry-brush bristle notches, layered kumkum/vermilion/saffron/antique-gold
    calligraphic strokes, Hinokami flame volutes, and floating warm-ivory embers.
    Strictly warm grainy Shin-chan crayon palette (zero neon, zero cold cyan).
    """
    uid = _w3_uid(uid, "agb")
    p = _sanitize_uid(uid, "agb")
    w = max(10.0, _finite(width, 52.0))
    vn = _normalize_view(view)
    if vn == "side":
        w *= 0.88
    boil_step, t_boil = _boil_step_12hz(t, 12.0)
    p0, p1, p2, spine, normals, half_out, half_in, curve_sign, t_c = _sample_brush_arc(
        x0, y0, x1, y1, t, w, curve, n_samples=34
    )
    ink_w = max(1.4, w * 0.048)
    n_samples = len(spine) - 1
    # Face-safe concave inner-margin clearance: soften inner half-width slightly in front/3/4/side so faces stay crisp
    clear_in_scale = 0.86 if vn == "front" else (0.90 if vn == "3/4" else 0.84)
    half_in_safe = [v * clear_in_scale for v in half_in]

    defs = (
        f'<defs>'
        f'<linearGradient id="{p}_satsuei" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{VERMILION}" stop-opacity="0.0"/>'
        f'<stop offset="32%" stop-color="{FLAME_ORANGE}" stop-opacity="0.28"/>'
        f'<stop offset="76%" stop-color="{SAFFRON}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{GOLD_LIGHT}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_inkwash" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{INK_SEPIA}" stop-opacity="0.16"/>'
        f'<stop offset="28%" stop-color="{KUMKUM}" stop-opacity="0.80"/>'
        f'<stop offset="74%" stop-color="{VERMILION}" stop-opacity="0.88"/>'
        f'<stop offset="100%" stop-color="{FLAME_ORANGE}" stop-opacity="0.92"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_saffron" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{VERMILION}" stop-opacity="0.0"/>'
        f'<stop offset="26%" stop-color="{FLAME_ORANGE}" stop-opacity="0.82"/>'
        f'<stop offset="72%" stop-color="{SAFFRON}" stop-opacity="0.92"/>'
        f'<stop offset="100%" stop-color="{GOLD_LIGHT}" stop-opacity="0.90"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_ivory" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{GOLD_LIGHT}" stop-opacity="0.0"/>'
        f'<stop offset="34%" stop-color="{GOLD_LIGHT}" stop-opacity="0.84"/>'
        f'<stop offset="86%" stop-color="{CREAM_CORE}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts: List[str] = [defs]

    # 0. Translucent warm-crayon satsuei luminance aura with soft concave face-clearance falloff
    d_aura = _sumi_tapered_ribbon_path(
        spine, normals, [v * 1.40 for v in half_out], [v * 1.06 for v in half_in_safe],
        notch_seed=11 + (boil_step % 6), notch_depth=0.16,
    )
    parts.append(f'<path d="{d_aura}" fill="url(#{p}_satsuei)" stroke="none" opacity="0.86"/>')

    # 1. Outer sumi-e warm-sepia ink-wash & kumkum ribbon with 12 Hz boiled dry-brush bristle notches
    outer_ho = [v * 1.10 for v in half_out]
    outer_hi = [v * 0.98 for v in half_in_safe]
    d_wash = _sumi_tapered_ribbon_path(
        spine, normals, outer_ho, outer_hi,
        notch_seed=17 + (boil_step % 8), notch_depth=0.34,
    )
    parts.append(
        f'<path d="{d_wash}" fill="url(#{p}_inkwash)" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.82:.2f}" stroke-linejoin="round"/>'
    )

    # 2. Mid vermilion-saffron-warm-gold tapered calligraphic brushwork stroke
    d_mid = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.74 for v in half_out], [v * 0.54 for v in half_in_safe],
        notch_seed=31 + (boil_step % 8), notch_depth=0.25,
    )
    parts.append(f'<path d="{d_mid}" fill="url(#{p}_saffron)" stroke="none"/>')

    # 3. Inner blazing warm-gold to ivory calligraphic core stroke
    d_core = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.36 for v in half_out], [v * 0.20 for v in half_in_safe],
        notch_seed=43 + (boil_step % 6), notch_depth=0.16,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{p}_ivory)" stroke="none"/>')

    # 3b. Crisp variable-weight warm-sepia leading & trailing sumi-e ink tapers + 12 Hz gold/vermilion crest highlight
    d_sepia_wedge = _tapered_sepia_leading_wedge(
        spine, normals, outer_ho, ink_w, boil_step=boil_step, seed=107,
    )
    if d_sepia_wedge:
        parts.append(f'<path d="{d_sepia_wedge}" fill="{INK_SEPIA}" stroke="none" opacity="0.92"/>')
    d_sepia_trail = _tapered_sepia_trailing_wedge(
        spine, normals, outer_hi, ink_w, boil_step=boil_step, seed=109,
    )
    if d_sepia_trail:
        parts.append(f'<path d="{d_sepia_trail}" fill="{INK_SEPIA}" stroke="none" opacity="0.82"/>')
    parts.append(
        _tapered_crest_highlight_svg(
            spine, normals, outer_ho, ink_w, boil_step,
            gold_col=GOLD_LIGHT, vermilion_col=VERMILION, seed=111,
        )
    )
    parts.append(
        _sepia_ink_contour_edges(
            spine, normals, outer_ho, outer_hi, ink_w,
            outer_col=INK_SEPIA, rim_col=GOLD_LIGHT, inner_col=INK_SEPIA,
        )
    )

    # 4. Sweeping Hinokami S-curved calligraphic flame volutes curling gracefully off the outer crest
    for k in range(6):
        s_f = _lerp(0.16, 0.88, k / 5.0)
        idx = min(n_samples - 1, max(2, int(round(s_f * n_samples))))
        idx_prev = max(0, idx - 3)
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        bx = sx + nx * half_out[idx] * 0.86
        by = sy + ny * half_out[idx] * 0.86
        ex = spine[idx_prev][0] + normals[idx_prev][0] * half_out[idx_prev] * 0.84
        ey = spine[idx_prev][1] + normals[idx_prev][1] * half_out[idx_prev] * 0.84
        tx, ty = -ny * curve_sign, nx * curve_sign
        fh = w * (0.62 + 0.38 * math.sin(math.pi * s_f)) * (1.0 + _boil_jitter(k, boil_step, 113, 0.08))
        c1x = bx + nx * fh * 0.74 + tx * fh * 0.14
        c1y = by + ny * fh * 0.74 + ty * fh * 0.14
        tipx = bx + nx * fh * 0.96 - tx * fh * 0.94 + _boil_jitter(k, boil_step, 117, w * 0.05)
        tipy = by + ny * fh * 0.96 - ty * fh * 0.94 + _boil_jitter(k, boil_step, 121, w * 0.05)
        c2x = ex + nx * fh * 0.38 - tx * fh * 0.46
        c2y = ey + ny * fh * 0.38 - ty * fh * 0.46
        d_vol = (
            f"M {bx:.2f} {by:.2f} Q {c1x:.2f} {c1y:.2f} {tipx:.2f} {tipy:.2f} "
            f"Q {c2x:.2f} {c2y:.2f} {ex:.2f} {ey:.2f} Z"
        )
        parts.append(
            f'<path d="{d_vol}" fill="{VERMILION if k % 2 == 0 else FLAME_ORANGE}" '
            f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.56:.2f}" stroke-linejoin="round"/>'
        )
        # Tapered warm-sepia outer leading contour on each Hinokami flame volute
        parts.append(
            f'<path d="M {bx:.2f} {by:.2f} Q {c1x:.2f} {c1y:.2f} {tipx:.2f} {tipy:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.18:.2f}" '
            f'stroke-linecap="round" opacity="0.90"/>'
        )
        # Nested warm-gold / ivory flame tongue
        ibx, iby = _lerp(bx, ex, 0.24), _lerp(by, ey, 0.24)
        iex, iey = _lerp(bx, ex, 0.78), _lerp(by, ey, 0.78)
        itx, ity = _lerp(ibx, tipx, 0.68), _lerp(iby, tipy, 0.68)
        d_in = (
            f"M {ibx:.2f} {iby:.2f} Q {ibx + nx * fh * 0.44:.2f} {iby + ny * fh * 0.44:.2f} "
            f"{itx:.2f} {ity:.2f} Q {iex + nx * fh * 0.20:.2f} {iey + ny * fh * 0.20:.2f} {iex:.2f} {iey:.2f} Z"
        )
        parts.append(
            f'<path d="{d_in}" fill="{GOLD_LIGHT if k % 2 == 0 else CREAM_CORE}" stroke="none" opacity="0.90"/>'
        )

    # 5. Split dry-brush bristle trails & sepia ink splatter (12 Hz boil) + floating warm-ivory embers
    parts.append(
        _dry_brush_streaks_and_notches(spine, normals, w, INK_SEPIA, VERMILION, GOLD_LIGHT, ink_w, t_boil, seed=19 + (boil_step % 6))
    )
    parts.append(
        _dry_brush_ribbon_feathers_svg(
            spine, normals, outer_ho, ink_w, boil_step,
            primary_col=VERMILION, hi_col=GOLD_LIGHT, seed=331,
        )
    )
    parts.append(
        _floating_ivory_embers(spine, normals, w, ink_w, t_c, CREAM_CORE, GOLD_LIGHT, VERMILION, count=18, seed=83)
    )
    ap = _resolve_aerial_projection(vn, camera_pitch_deg)
    _a_open, _a_close = _aerial_arc_transform(p0, p2, vn, camera_pitch_deg)
    if _a_open:
        refl = _aerial_ground_reflection_svg(
            spine, normals, outer_ho,
            dy_off=w * 0.62 * float(ap["d_sin"]),
            stroke_col=VERMILION, hi_col=GOLD_LIGHT, ink_w=ink_w, opacity=0.30,
        )
        return f'<g id="{p}_root">{defs}{_a_open}{refl}{"".join(parts[1:])}{_a_close}</g>'
    return f'<g id="{p}_root">{"".join(parts)}</g>'


def ganga_jade_ribbon(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float = 0.5,
    width: float = 44.0,
    curve: float = -0.30,
    view: str = "front",
    uid: str = "gng",
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Demon Slayer / Ukiyo-e sacred Ganga warm forest-jade & ivory brushwork ribbon.

    Uses strictly warm forest-jade (`#3d6650`, `#5a8a6e`, `#88b094`), warm parchment/ivory
    foam (`#e8d8b8`, `#f4ead6`, `#f7e9c6`), antique gold (`#f0d484`), and warm-sepia ink
    (`#3b2618`) — zero cold cyan, zero cool teal/indigo drift, and native 40/60 deg aerial projection.
    """
    uid = _w3_uid(uid, "gng")
    p = _sanitize_uid(uid, "gng")
    w = max(10.0, _finite(width, 44.0))
    vn = _normalize_view(view)
    if vn == "side":
        w *= 0.88
    boil_step, t_boil = _boil_step_12hz(t, 12.0)
    p0, p1, p2, spine, normals, half_out, half_in, curve_sign, t_c = _sample_brush_arc(
        x0, y0, x1, y1, t, w, curve, n_samples=34
    )
    ink_w = max(1.3, w * 0.046)
    n_samples = len(spine) - 1

    defs = (
        f'<defs>'
        f'<linearGradient id="{p}_satsuei" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{JADE_DEEP}" stop-opacity="0.0"/>'
        f'<stop offset="32%" stop-color="{JADE_SAGE}" stop-opacity="0.26"/>'
        f'<stop offset="74%" stop-color="{JADE_LIGHT}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_FOAM}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_jade" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{INK_SEPIA}" stop-opacity="0.20"/>'
        f'<stop offset="28%" stop-color="{JADE_DEEP}" stop-opacity="0.86"/>'
        f'<stop offset="68%" stop-color="{JADE_SAGE}" stop-opacity="0.90"/>'
        f'<stop offset="100%" stop-color="{JADE_LIGHT}" stop-opacity="0.92"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_indigo_glaze" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{JADE_DEEP}" stop-opacity="0.0"/>'
        f'<stop offset="38%" stop-color="{JADE_DEEP}" stop-opacity="0.44"/>'
        f'<stop offset="82%" stop-color="{JADE_SAGE}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_FOAM}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_foam" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{JADE_LIGHT}" stop-opacity="0.0"/>'
        f'<stop offset="34%" stop-color="{PARCHMENT_FOAM}" stop-opacity="0.80"/>'
        f'<stop offset="86%" stop-color="{CREAM_CORE}" stop-opacity="0.94"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts: List[str] = [defs]

    # 0. Translucent warm sage-jade & indigo satsuei river-mist veil (12 Hz boiled notches)
    d_veil = _sumi_tapered_ribbon_path(
        spine, normals, [v * 1.38 for v in half_out], [v * 1.28 for v in half_in],
        notch_seed=19 + (boil_step % 6), notch_depth=0.15,
    )
    parts.append(f'<path d="{d_veil}" fill="url(#{p}_satsuei)" stroke="none"/>')

    # 1. Outer warm sage-jade & twilight-indigo tapered sumi-e ribbon (zero cold cyan, 12 Hz boil)
    jade_ho = [v * 1.06 for v in half_out]
    jade_hi = [v * 1.00 for v in half_in]
    d_jade = _sumi_tapered_ribbon_path(
        spine, normals, jade_ho, jade_hi,
        notch_seed=23 + (boil_step % 8), notch_depth=0.30,
    )
    parts.append(
        f'<path d="{d_jade}" fill="url(#{p}_jade)" stroke="{INK_SEPIA}" '
        f'stroke-width="{ink_w * 0.86:.2f}" stroke-linejoin="round"/>'
    )

    # 1b. Translucent twilight-indigo river depth glaze inside the sage-jade body
    d_indigo = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.78 for v in half_out], [v * 0.76 for v in half_in],
        notch_seed=31 + (boil_step % 8), notch_depth=0.22,
    )
    parts.append(f'<path d="{d_indigo}" fill="url(#{p}_indigo_glaze)" stroke="none"/>')

    # 2. Inner sunlit parchment-foam & warm-ivory current sweep
    d_foam = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.52 for v in half_out], [v * 0.30 for v in half_in],
        notch_seed=41 + (boil_step % 6), notch_depth=0.20,
    )
    parts.append(f'<path d="{d_foam}" fill="url(#{p}_foam)" stroke="none"/>')

    # 2b. Variable-weight warm-sepia leading & trailing ink tapers + 12 Hz sunlit warm-gold/vermilion river-gilt rim
    d_ganga_lead = _tapered_sepia_leading_wedge(
        spine, normals, jade_ho, ink_w, boil_step=boil_step, seed=181,
    )
    if d_ganga_lead:
        parts.append(f'<path d="{d_ganga_lead}" fill="{INK_SEPIA}" stroke="none" opacity="0.92"/>')
    d_ganga_trail = _tapered_sepia_trailing_wedge(
        spine, normals, jade_hi, ink_w, boil_step=boil_step, seed=187,
    )
    if d_ganga_trail:
        parts.append(f'<path d="{d_ganga_trail}" fill="{INK_SEPIA}" stroke="none" opacity="0.80"/>')
    parts.append(
        _tapered_crest_highlight_svg(
            spine, normals, jade_ho, ink_w, boil_step,
            gold_col=GOLD_LIGHT, vermilion_col=SAFFRON, seed=191,
        )
    )
    parts.append(
        _sepia_ink_contour_edges(
            spine, normals, jade_ho, jade_hi, ink_w,
            outer_col=INK_SEPIA, rim_col=GOLD_LIGHT, inner_col=INK_SEPIA,
        )
    )

    # 3. Flowing Ukiyo-e calligraphic water streamlines strictly in warm ivory, sepia, gold & forest-jade (12 Hz boil)
    for l_idx, (off_f, st_col, sw_m, op) in enumerate((
        (0.42, PARCHMENT_LIGHT, 0.96, 0.92),
        (0.18, INK_SEPIA, 0.78, 0.78),
        (-0.06, GOLD_LIGHT, 0.70, 0.84),
        (-0.26, JADE_DEEP, 0.90, 0.88),
    )):
        pts_l = [
            f"{spine[i][0] + normals[i][0] * (w * off_f * math.sin(math.pi * i / n_samples) + _boil_jitter(i, boil_step, 193 + l_idx, ink_w * 0.28)):.2f},"
            f"{spine[i][1] + normals[i][1] * (w * off_f * math.sin(math.pi * i / n_samples) + _boil_jitter(i, boil_step, 199 + l_idx, ink_w * 0.28)):.2f}"
            for i in range(2, n_samples - 1)
        ]
        parts.append(
            f'<polyline points="{" ".join(pts_l)}" fill="none" stroke="{st_col}" '
            f'stroke-width="{ink_w * sw_m:.2f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )

    # 4. Graceful curling 12 Hz boiled Ukiyo-e jade-and-foam wave tendrils & spiral eddies
    for k in range(5):
        s_e = _lerp(0.18, 0.86, k / 4.0)
        idx = min(n_samples - 1, max(2, int(round(s_e * n_samples))))
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        side = 1.0 if k % 2 == 0 else -0.82
        ex = sx + nx * side * w * (0.64 + 0.24 * math.sin(math.pi * s_e)) + _boil_jitter(k, boil_step, 203, w * 0.03)
        ey = sy + ny * side * w * (0.64 + 0.24 * math.sin(math.pi * s_e)) + _boil_jitter(k, boil_step, 207, w * 0.03)
        er = w * (0.24 + 0.14 * math.sin(math.pi * s_e)) * (1.0 + _boil_jitter(k, boil_step, 209, 0.06))
        ang = math.degrees(math.atan2(ny, nx)) + t_boil * 150.0 + k * 62.0
        parts.append(
            _vayu_spiral_eddy_svg(
                ex, ey, er, ang,
                JADE_LIGHT if k % 2 == 0 else PARCHMENT_FOAM,
                CREAM_CORE, INK_SEPIA, ink_w * 0.82,
            )
        )

    # 5. Split dry-brush bristle streaks (12 Hz boiled warm-sepia + sage-jade + warm-gold) + warm-ivory spray
    parts.append(
        _dry_brush_streaks_and_notches(spine, normals, w, INK_SEPIA, JADE_SAGE, GOLD_LIGHT, ink_w, t_boil, seed=29 + (boil_step % 6))
    )
    parts.append(
        _dry_brush_ribbon_feathers_svg(
            spine, normals, jade_ho, ink_w, boil_step,
            primary_col=JADE_SAGE, hi_col=PARCHMENT_FOAM, seed=353,
        )
    )
    parts.append(
        _floating_ivory_embers(spine, normals, w, ink_w, t_c, CREAM_CORE, JADE_LIGHT, JADE_DEEP, count=14, seed=101)
    )
    ap = _resolve_aerial_projection(vn, camera_pitch_deg)
    _g_open, _g_close = _aerial_arc_transform(p0, p2, vn, camera_pitch_deg)
    if _g_open:
        refl = _aerial_ground_reflection_svg(
            spine, normals, jade_ho,
            dy_off=w * 0.58 * float(ap["d_sin"]),
            stroke_col=JADE_SAGE, hi_col=PARCHMENT_FOAM, ink_w=ink_w, opacity=0.30,
        )
        return f'<g id="{p}_root">{defs}{_g_open}{refl}{"".join(parts[1:])}{_g_close}</g>'
    return f'<g id="{p}_root">{"".join(parts)}</g>'


def indra_vajra_brush_arc(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float = 0.5,
    width: float = 42.0,
    curve: float = 0.28,
    view: str = "front",
    uid: str = "ivj",
) -> str:
    """Demon Slayer Thunder Breathing / Indra Vajra Sumi-e golden-amber brushwork arc.

    Features a notched burnished-gold & amber sumi-e ribbon, organic multi-scale fractal
    lightning arcs (non-uniform crackling spine + secondary branches), dry-brush bristles,
    and floating warm-ivory spark embers — zero neon, zero cold cyan.
    """
    uid = _w3_uid(uid, "ivj")
    p = _sanitize_uid(uid, "ivj")
    w = max(10.0, _finite(width, 42.0))
    vn = _normalize_view(view)
    if vn == "side":
        w *= 0.88
    p0, p1, p2, spine, normals, half_out, half_in, curve_sign, t_c = _sample_brush_arc(
        x0, y0, x1, y1, t, w, curve, n_samples=32
    )
    ink_w = max(1.3, w * 0.046)
    n_samples = len(spine) - 1

    defs = (
        f'<defs>'
        f'<linearGradient id="{p}_vajra" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{GOLD_DEEP}" stop-opacity="0.22"/>'
        f'<stop offset="30%" stop-color="{OCHRE_WARM}" stop-opacity="0.90"/>'
        f'<stop offset="72%" stop-color="{AMBER_GLOW}" stop-opacity="0.96"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.98"/>'
        f'</linearGradient>'
        f'<linearGradient id="{p}_vcore" gradientUnits="userSpaceOnUse" '
        f'x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p2[0]:.2f}" y2="{p2[1]:.2f}">'
        f'<stop offset="0%" stop-color="{GOLD_LIGHT}" stop-opacity="0.0"/>'
        f'<stop offset="35%" stop-color="{CREAM_CORE}" stop-opacity="0.90"/>'
        f'<stop offset="90%" stop-color="{CREAM_CORE}" stop-opacity="0.98"/>'
        f'<stop offset="100%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts: List[str] = [defs]

    # 1. Notched sumi-e burnished-gold & amber brushwork ribbon
    d_base = _sumi_tapered_ribbon_path(
        spine, normals, [v * 1.04 for v in half_out], [v * 0.96 for v in half_in],
        notch_seed=53, notch_depth=0.34,
    )
    parts.append(
        f'<path d="{d_base}" fill="url(#{p}_vajra)" stroke="{INK}" '
        f'stroke-width="{ink_w * 1.15:.2f}" stroke-linejoin="round"/>'
    )
    d_core = _sumi_tapered_ribbon_path(
        spine, normals, [v * 0.42 for v in half_out], [v * 0.28 for v in half_in],
        notch_seed=59, notch_depth=0.20,
    )
    parts.append(f'<path d="{d_core}" fill="url(#{p}_vcore)" stroke="none"/>')

    # 2. Organic non-uniform crackling lightning spine (variable stride & jagged amplitude)
    bolt_pts: List[str] = []
    idx_cursor = 1
    step_k = 0
    while idx_cursor < n_samples:
        s = idx_cursor / float(n_samples)
        env_s = math.sin(math.pi * s)
        sign = 1.0 if step_k % 2 == 0 else -1.0
        amp = w * (0.18 + 0.36 * _hash01(step_k, 71)) * env_s
        bx = spine[idx_cursor][0] + normals[idx_cursor][0] * sign * amp
        by = spine[idx_cursor][1] + normals[idx_cursor][1] * sign * amp
        bolt_pts.append(f"{bx:.2f},{by:.2f}")
        idx_cursor += 2 + int(_hash01(step_k, 73) * 2.0)
        step_k += 1
    if len(bolt_pts) >= 2:
        b_str = " ".join(bolt_pts)
        for col, sw_m in ((INK, 2.25), (AMBER_GLOW, 1.45), (CREAM_CORE, 0.78)):
            parts.append(
                f'<polyline points="{b_str}" fill="none" stroke="{col}" '
                f'stroke-width="{ink_w * sw_m:.2f}" stroke-linejoin="miter" stroke-linecap="round"/>'
            )

    # 3. Organic forked fractal lightning branches whipping off the brushwork arc
    for k in range(7):
        s_b = _lerp(0.14, 0.90, k / 6.0)
        idx = min(n_samples - 1, max(2, int(round(s_b * n_samples))))
        sx, sy = spine[idx]
        nx, ny = normals[idx]
        tx, ty = -ny * curve_sign, nx * curve_sign
        side = 1.0 if k % 2 == 0 else -0.88
        fl = w * (0.95 + 0.65 * _hash01(k, 79))
        xa = sx + nx * side * fl * 0.36 + tx * fl * (0.28 if k % 3 != 0 else -0.20)
        ya = sy + ny * side * fl * 0.36 + ty * fl * (0.28 if k % 3 != 0 else -0.20)
        xb = sx + nx * side * fl * 0.76 - tx * fl * 0.18
        yb = sy + ny * side * fl * 0.76 - ty * fl * 0.18
        xc = sx + nx * side * fl * 1.24 + tx * fl * 0.30
        yc = sy + ny * side * fl * 1.24 + ty * fl * 0.30
        pts_f = f"{sx:.2f},{sy:.2f} {xa:.2f},{ya:.2f} {xb:.2f},{yb:.2f} {xc:.2f},{yc:.2f}"
        subx = xb + nx * side * fl * 0.44 - tx * fl * 0.36
        suby = yb + ny * side * fl * 0.44 - ty * fl * 0.36
        pts_sub = f"{xb:.2f},{yb:.2f} {subx:.2f},{suby:.2f}"
        for seg, sc_w in ((pts_f, 1.0), (pts_sub, 0.68)):
            parts.append(
                f'<polyline points="{seg}" fill="none" stroke="{INK}" '
                f'stroke-width="{ink_w * 1.48 * sc_w:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
            )
            parts.append(
                f'<polyline points="{seg}" fill="none" stroke="{AMBER_GLOW}" '
                f'stroke-width="{ink_w * 0.94 * sc_w:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
            )
            parts.append(
                f'<polyline points="{seg}" fill="none" stroke="{CREAM_CORE}" '
                f'stroke-width="{ink_w * 0.48 * sc_w:.2f}" stroke-linecap="round" stroke-linejoin="miter"/>'
            )

    # 4. Sumi-e dry-brush bristle streaks + floating warm-ivory thunder embers
    parts.append(
        _dry_brush_streaks_and_notches(spine, normals, w, INK, GOLD_DEEP, CREAM_CORE, ink_w, t_c, seed=67)
    )
    parts.append(
        _floating_ivory_embers(spine, normals, w, ink_w, t_c, CREAM_CORE, AMBER_GLOW, GOLD_DEEP, count=16, seed=113)
    )
    return f'<g id="{p}_root">{"".join(parts)}</g>'


def divine_lotus_darshan_rays(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 220.0,
    style: str = "brahmastra",
    view: str = "front",
    uid: str = "dld",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.40,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Ghibli / Shin-chan volumetric divine light rays, concentric sunbeams & sacred mantra halo.

    Elevates deity darshan reveals across `front`, `3/4`, and `side` views with concentric
    warm-gold sunbeams, foreshortened calligraphic mantra halo rings, scalloped lotus-petal
    corona, and drifting sacred lotus petals + warm-ivory dust motes.
    """
    uid = _w3_uid(uid, "dld")
    p = _sanitize_uid(uid, "dld")
    spec = DIVINE_MANDALA_STYLES.get(style, DIVINE_MANDALA_STYLES["brahmastra"])
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    r = max(36.0, _finite(radius, 220.0))
    ap = _resolve_aerial_projection(view, camera_pitch_deg)
    vn = ap["vn"]
    view_tf = _view_foreshorten_transform(vn, camera_pitch_deg)

    halo_mid = str(spec["halo_mid"])
    halo_outer = str(spec["halo_outer"])
    accent = str(spec["accent"])
    ink_col = str(spec["ink"])
    boil_step, t_boil = _boil_step_12hz(t_val, 12.0)
    ink_w = max(1.2, r * 0.011)
    rot = t_val * 24.0

    cr = _resolve_face_clearance(face_safe, face_clearance_ratio)
    # v67 Track B Analytical Face-Safe radial center-clearance pocket: 0.00..0.02 inside face_clearance_ratio
    if cr > 0.0:
        b_clear = int(round(_clamp(cr * 86.0, 18.0, 58.0)))
        b_peak = int(round(_clamp(b_clear + 20.0, 42.0, 76.0)))
        v_clear = int(round(_clamp((cr / 1.24) * 100.0 + 4.0, 22.0, 60.0)))
        s_clear = int(round(_clamp((cr / 1.22) * 100.0 + 4.0, 22.0, 60.0)))
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
            f'<stop offset="{b_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.02"/>'
            f'<stop offset="{b_peak}%" stop-color="{GOLD_LIGHT}" stop-opacity="0.38"/>'
            f'<stop offset="{min(88, b_peak + 20)}%" stop-color="{halo_mid}" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )
    else:
        v_clear, s_clear = 24, 24
        bloom_stops = (
            f'<stop offset="0%" stop-color="{CREAM_CORE}" stop-opacity="0.12"/>'
            f'<stop offset="42%" stop-color="{GOLD_LIGHT}" stop-opacity="0.34"/>'
            f'<stop offset="76%" stop-color="{halo_mid}" stop-opacity="0.20"/>'
            f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        )
    defs = (
        f'<defs>'
        f'<radialGradient id="{p}_bloom" cx="50%" cy="50%" r="50%">{bloom_stops}</radialGradient>'
        f'<radialGradient id="{p}_veil" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r * 1.24:.2f}">'
        f'<stop offset="{v_clear}%" stop-color="{GOLD_LIGHT}" stop-opacity="0.0"/>'
        f'<stop offset="{min(78, v_clear + 20)}%" stop-color="{SAFFRON}" stop-opacity="0.26"/>'
        f'<stop offset="84%" stop-color="{halo_outer}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{p}_sunbeam" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r * 1.22:.2f}">'
        f'<stop offset="{s_clear}%" stop-color="{CREAM_CORE}" stop-opacity="0.0"/>'
        f'<stop offset="{min(72, s_clear + 16)}%" stop-color="{CREAM_CORE}" stop-opacity="0.52"/>'
        f'<stop offset="74%" stop-color="{GOLD_LIGHT}" stop-opacity="0.30"/>'
        f'<stop offset="90%" stop-color="{halo_mid}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{halo_outer}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )
    elems: List[str] = [defs]

    # 1. View-aware silhouette-safe volumetric ambient bloom (foreshortened in 3/4, side, high_angle_40, birdseye_60)
    aerial_sy = float(ap["halo_sy"])
    aerial_depth_dy = float(ap["depth_dy_frac"])
    bloom_rx = r * (0.62 if vn == "side" else (0.82 if vn == "3/4" else 1.02))
    bloom_ry = r * 1.02 * (aerial_sy if ap["is_aerial"] else 1.00)
    elems.append(f'<ellipse cx="0" cy="0" rx="{bloom_rx:.2f}" ry="{bloom_ry:.2f}" fill="url(#{p}_bloom)" stroke="none"/>')

    # 2. Dual-layered concentric volumetric warm-gold sunbeams (clean inner clearance outside face/crown zone)
    sunbeam_elems: List[str] = []
    n_beams = 18 if vn != "side" else 13
    for i in range(n_beams):
        if vn == "side":
            ang = _lerp(-78.0, 78.0, i / float(max(1, n_beams - 1))) + math.sin(t_val * 2.0 * math.pi + i) * 2.4
        else:
            ang = (360.0 / n_beams) * i + rot
        is_major = (i % 2 == 0)
        boil_m = 1.0 + _boil_jitter(i, boil_step, 131, 0.09)
        pulse = (0.74 + 0.26 * math.sin(t_boil * 2.0 * math.pi * 2.0 + i * 0.85)) * boil_m
        r_in = r * (max(cr * (0.96 if vn == "side" else 1.05), 0.37 if vn == "side" else 0.42) if cr > 0.0 else 0.28)
        r_out = r * (1.18 if is_major else 0.90) * (0.94 + 0.08 * pulse)
        half_deg = 5.6 if is_major else 2.8
        if is_major:
            vh = half_deg * 1.62
            v1 = _polar(0.0, 0.0, r_in, ang - vh * 0.38)
            v2 = _polar(0.0, 0.0, r_in, ang + vh * 0.38)
            v3 = _polar(0.0, 0.0, r_out * 1.04, ang + vh)
            v4 = _polar(0.0, 0.0, r_out * 1.08, ang)
            v5 = _polar(0.0, 0.0, r_out * 1.04, ang - vh)
            vpts = (
                f"{v1[0]:.2f},{v1[1]:.2f} {v5[0]:.2f},{v5[1]:.2f} "
                f"{v4[0]:.2f},{v4[1]:.2f} {v3[0]:.2f},{v3[1]:.2f} {v2[0]:.2f},{v2[1]:.2f}"
            )
            sunbeam_elems.append(
                f'<polygon points="{vpts}" fill="url(#{p}_veil)" stroke="none" '
                f'opacity="{0.60 * pulse:.2f}"/>'
            )
        p1 = _polar(0.0, 0.0, r_in, ang - half_deg * 0.40)
        p2 = _polar(0.0, 0.0, r_in, ang + half_deg * 0.40)
        p3 = _polar(0.0, 0.0, r_out, ang + half_deg)
        p4 = _polar(0.0, 0.0, r_out * 1.06, ang)
        p5 = _polar(0.0, 0.0, r_out, ang - half_deg)
        pts = (
            f"{p1[0]:.2f},{p1[1]:.2f} {p5[0]:.2f},{p5[1]:.2f} "
            f"{p4[0]:.2f},{p4[1]:.2f} {p3[0]:.2f},{p3[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
        )
        sunbeam_elems.append(
            f'<polygon points="{pts}" fill="url(#{p}_sunbeam)" stroke="none" '
            f'opacity="{(0.54 if is_major else 0.28) * pulse:.2f}"/>'
        )
        if is_major:
            fx1, fy1 = _polar(0.0, 0.0, max(r_in + r * 0.04, r * 0.46), ang)
            fx2, fy2 = _polar(0.0, 0.0, r_out * 0.96, ang)
            sunbeam_elems.append(
                f'<line x1="{fx1:.2f}" y1="{fy1:.2f}" x2="{fx2:.2f}" y2="{fy2:.2f}" '
                f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.80:.2f}" '
                f'stroke-linecap="round" opacity="{0.44 * pulse:.2f}"/>'
            )
            sunbeam_elems.append(
                _dry_brush_ray_taper_svg(
                    r_in, r_out, ang, half_deg, ink_w, boil_step,
                    seed=389 + i * 5, accent_col=GOLD_LIGHT, opacity=0.44 * pulse,
                )
            )
    if ap["is_aerial"]:
        elems.append(f'<g transform="scale(1.00 {aerial_sy:.3f})">{"".join(sunbeam_elems)}</g>')
    else:
        elems.append("".join(sunbeam_elems))

    # 3. Foreshortened Sacred Mantra Halo (12 Hz boil) + Face-Safe Lotus-Petal Darshan Corona
    halo_group: List[str] = []
    if ap["is_aerial"]:
        halo_group.append(
            f'<circle cx="0" cy="{r * aerial_depth_dy:.2f}" r="{r * 0.76:.2f}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="{ink_w * 2.8:.2f}" opacity="0.46"/>'
            f'<circle cx="0" cy="{r * aerial_depth_dy:.2f}" r="{r * 0.76:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.25:.2f}" opacity="0.62"/>'
        )
    halo_group.append(
        _sepia_filigree_ring_svg(r * 0.84, t_boil, ink_w, boil_step, seed=397, arches=12, accent_col=GOLD_LIGHT, opacity=0.68)
    )
    halo_group.append(
        _mantra_halo_ring_svg(r * 0.79, t_boil, ink_w, GOLD_LIGHT, GOLD_MID, INK_SEPIA)
    )
    # Crisp variable-weight warm-sepia calligraphic taper arcs framing the outer mantra halo
    for arc_i in range(6):
        aa0 = arc_i * 60.0 + rot * 0.55 + _boil_jitter(arc_i, boil_step, 137, 2.0)
        d_sepia_arc = _tapered_sepia_arc_wedge(
            0.0, 0.0, r * 0.70, aa0, aa0 + 36.0,
            w_belly=ink_w * 1.48, steps=9, boil_step=boil_step, seed=141 + arc_i,
        )
        halo_group.append(
            f'<path d="{d_sepia_arc}" fill="{INK_SEPIA}" stroke="none" opacity="0.72"/>'
        )
    # Translucent lotus-petal light corona strictly outside analytical face-clearance pocket
    r_lp_in = r * (max(0.45, cr + 0.07) if cr > 0.0 else 0.40)
    r_lp_out = max(r * 0.64, r_lp_in + r * 0.19)
    if cr > 0.0:
        halo_group.append(
            f'<circle cx="0" cy="0" r="{r_lp_in * 0.96:.2f}" fill="none" stroke="{GOLD_LIGHT}" '
            f'stroke-width="{ink_w * 0.56:.2f}" stroke-dasharray="{r * 0.07:.1f} {r * 0.05:.1f}" opacity="0.54"/>'
        )
    n_lp = 12
    for lp_i in range(n_lp):
        a_mid = (360.0 / n_lp) * lp_i - rot * 0.6
        r_tip_j = r_lp_out + r * _boil_jitter(lp_i, boil_step, 149, 0.014)
        bx1, by1 = _polar(0.0, 0.0, r_lp_in, a_mid - 10.5)
        bx2, by2 = _polar(0.0, 0.0, r_lp_in, a_mid + 10.5)
        tx, ty = _polar(0.0, 0.0, r_tip_j, a_mid)
        c1x, c1y = _polar(0.0, 0.0, _lerp(r_lp_in, r_lp_out, 0.68), a_mid - 6.0)
        vx1, vy1 = _polar(0.0, 0.0, r_lp_in + r * 0.03, a_mid)
        vx2, vy2 = _polar(0.0, 0.0, r_lp_out - r * 0.05, a_mid)
        halo_group.append(
            f'<path d="M {bx1:.2f} {by1:.2f} Q {tx:.2f} {ty:.2f} {bx2:.2f} {by2:.2f} Z" '
            f'fill="{LOTUS_BLUSH if lp_i % 2 == 0 else GOLD_LIGHT}" fill-opacity="0.24" '
            f'stroke="{INK_SEPIA}" stroke-width="{ink_w * 0.46:.2f}" stroke-opacity="0.48"/>'
            f'<path d="M {bx1:.2f} {by1:.2f} Q {c1x:.2f} {c1y:.2f} {tx:.2f} {ty:.2f}" '
            f'fill="none" stroke="{INK_SEPIA}" stroke-width="{ink_w * 1.12:.2f}" '
            f'stroke-linecap="round" opacity="0.76"/>'
            f'<line x1="{vx1:.2f}" y1="{vy1:.2f}" x2="{vx2:.2f}" y2="{vy2:.2f}" '
            f'stroke="{CREAM_CORE}" stroke-width="{ink_w * 0.46:.2f}" stroke-linecap="round" opacity="0.68"/>'
        )
    if view_tf:
        elems.append(f'<g transform="{view_tf}">{"".join(halo_group)}</g>')
    else:
        elems.append("".join(halo_group))

    # 4. Drifting sacred lotus petals & sunlit warm-ivory dust motes strictly outside face pocket
    elems.append(_sacred_petal_motes_svg(r * 1.04, t_val, vn, ink_w, count=16, seed=199, min_clear_frac=cr))

    return f'<g id="{p}_root" transform="translate({cx:.2f} {cy:.2f})">{"".join(elems)}</g>'


# ---------------------------------------------------------------------------
# 8. DIRECTOR & ANIMATOR USAGE NOTES
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "elemental_brushwork_slashes": {
        "when_to_use": (
            "Use `elemental_smear_arc` with `agni_fire`, `vayu_wind`, `varuna_water`, "
            "`indra_thunder`, `lotus_wind`, `vajra_lightning`, `water_wave`, or `asura_smoke` "
            "during divine weapon swings, astra releases, and Demon Slayer-style elemental clashes."
        ),
        "avoid_when": (
            "Avoid layering wide brushwork smears over quiet devotional dialogue or intimate "
            "close-ups where facial expressions should dominate."
        ),
        "narration_beats": ["astra_release", "climax_strike", "elemental_duel"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["fire_whoosh", "weapon_whoosh_heavy", "thunder_crack"],
        "palette_contract": (
            "Warm grainy Shin-chan crayon palette only: zero pure black, zero pure white, "
            "zero neon RGB, zero cold cyan (H 175-205 S>0.55)."
        ),
    },
    "divine_light_rays_and_domain_mandala": {
        "when_to_use": (
            "Use `divine_mandala_seal(..., view=...)` and `divine_light_rays(..., view=...)` "
            "for deity reveals, Brahmastra/Sudarshana/Shakti invocations, and golden domain "
            "expansion beats. Match `view` (`front`, `3/4`, `side`) to the active character rig."
        ),
        "avoid_when": (
            "Avoid stacking more than two full-radius domain mandalas behind small crowd "
            "silhouettes where readability drops."
        ),
        "narration_beats": ["divine_reveal", "mantra_invocation", "domain_expansion"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["divine_chime", "shankha_conch", "chakra_spin"],
    },
    "domain_aura_pressure_waves": {
        "when_to_use": (
            "Use `aura_flame_ribbons(..., view=..., pressure_waves=True)` and "
            "`domain_aura_pressure_waves` for tapasya power-ups, Rudra/Durga wrath awakenings, "
            "and DBZ/JJK-style undulating aura pressure surges with concentric warm-gold sunbeams "
            "and drifting sacred petal motes."
        ),
        "avoid_when": "Avoid heavy pressure waves during calm pastoral or comic-relief scenes.",
        "narration_beats": ["power_awakening", "wrath_surge", "pre_clash_standoff"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["astra_charge_hum", "impact_thunder_thump", "petal_wind_chime"],
    },
    "sumi_e_brushwork_ribbons": {
        "when_to_use": (
            "Use `agni_brush_slash`, `ganga_jade_ribbon`, and `indra_vajra_brush_arc` for "
            "hero Demon Slayer / Ufotable-inspired textured sumi-e brushwork slashes with dry-brush "
            "bristle notches, warm vermilion/gold/forest-jade layered strokes, and floating warm-ivory embers."
        ),
        "avoid_when": (
            "Avoid stacking multiple full-width brushwork slashes directly over talking-head "
            "dialogue frames where facial acting must stay unobstructed."
        ),
        "narration_beats": ["hero_slash", "divine_astra_strike", "elemental_climax"],
        "recommended_views": ["side", "3/4", "front"],
        "recommended_sfx": ["fire_whoosh_ignite", "blade_slash_whoosh", "vajra_lightning_crack"],
        "palette_contract": (
            "Warm grainy Shin-chan crayon palette only: 0 pure black, 0 pure white, "
            "0 neon RGB, 0 cold cyan (H 175-205 S>0.55)."
        ),
    },
    "volumetric_darshan_rays_and_mantra_halo": {
        "when_to_use": (
            "Use `divine_lotus_darshan_rays(..., view=...)` for Ghibli / Shin-chan volumetric "
            "warm-gold sunbeams, sacred mantra halo rings, lotus-petal light coronas, and drifting "
            "sacred petal motes during deity darshan, blessing, and awakening shots."
        ),
        "avoid_when": (
            "Avoid combining full-opacity darshan rays with dark asura ambush scenes where "
            "somber twilight tension should dominate."
        ),
        "narration_beats": ["darshan_reveal", "deity_blessing", "sacred_awakening"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["temple_bell_ghanta", "shankha_conch_blow", "petal_wind_chime"],
        "restraint_and_opacity_guidance": (
            "v67.0.0 Track B Face-Safe Center Clearance Pockets & 12 Hz On-Twos Crayon Boil calibration: "
            "`divine_light_rays`, `divine_lotus_darshan_rays`, `divine_mandala_seal`, `aura_flame_ribbons`, "
            "and `domain_aura_pressure_waves` expose `face_safe=True` and `face_clearance_ratio=0.40` "
            "(NaN/Inf-safe) to enforce analytical center face-clearance pockets (0.00-0.02 inner bloom opacity, "
            "open-center yantra chevrons, face-band shock-collar clearance, chin-capped central flame tongues, "
            "and outer-orbit petal motes) so halos, lotus rays, and aura flames frame deity facial linework "
            "cleanly across front, 3/4, and side views (set `face_safe=False` for standalone weapon seals). "
            "`agni_brush_slash`, `ganga_jade_ribbon`, `elemental_smear_arc`, and `weapon_clash_sparks` "
            "quantize on 12 Hz on-twos crayon boil (`_boil_step_12hz`) with variable-weight warm-sepia "
            "(`#3b2618`) leading/trailing calligraphic ink tapers and crisp warm-gold (`#f0d484`/`#f7e9c6`) "
            "& vermilion (`#d44632`) highlights (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan)."
        ),
    },
    "sakuga_restraint_and_calligraphic_budget": {
        "when_to_use": (
            "Apply when composing multi-layer divine FX (`agni_brush_slash`, `ganga_jade_ribbon`, "
            "`elemental_smear_arc`, `divine_mandala_seal`, `aura_flame_ribbons`, `weapon_clash_sparks`) "
            "around multi-arm deities or high-speed weapon clashes."
        ),
        "avoid_when": (
            "Avoid stacking >2 full-radius blooms or overlapping 3+ wide brushwork ribbons over "
            "the same focal region; leave negative space so warm-sepia ink contours and split "
            "dry-brush bristles read cleanly."
        ),
        "restraint_and_opacity_guidance": (
            "1) Keep central aura/mandala core opacity <= 0.36 behind heads/crowns and let lateral "
            "framing ribbons/petals carry 0.72-0.88 visual weight. 2) Match `view` (`front`, `3/4`, "
            "`side`) so side-view blooms foreshorten cleanly (rx ~ 0.62*r). 3) Anchor "
            "`weapon_clash_sparks` tightly at blade contact points with fast radial falloff. "
            "4) Preserve warm-sepia (`#3b2618`) contour ink and zero pure black/white/neon/cold-cyan."
        ),
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "when_to_skip": (
            "Skip divine sakuga FX completely during quiet domestic/pastoral dialogue, intimate "
            "emotional close-ups, comic-relief beats, or wide battlefield establishing shots where "
            "small character silhouettes would lose readability beneath blooms or brushwork arcs."
        ),
        "aerial_perspective_guidance": (
            "v89.0.0 Track B: `divine_light_rays`, `divine_lotus_darshan_rays`, `divine_mandala_seal`, "
            "`aura_flame_ribbons`, `agni_brush_slash`, `ganga_jade_ribbon`, and `weapon_clash_sparks` "
            "derive native `high_angle_40` (40 deg) and `birdseye_60` (60 deg) foreshortened overhead "
            "perspective directly from `birdseye_projection_core` (with zero-dependency stdlib fallback) "
            "and optional `camera_pitch_deg`. Mandalas, darshan rays, and auras enforce strict hollow-core "
            "falloff (`core opacity <= 0.14`, `0.00-0.02` when `face_safe=True`, and `fill='none'` depth rims) "
            "so faces and ornate v80 kavacha armours never wash out, paired with warm-sepia (`#3b2618`) temple "
            "filigree, outer dry-brush tapering, and strictly warm forest-jade/ivory `ganga_jade_ribbon`."
        ),
        "palette_contract": (
            "Strict warm grainy Shin-chan crayon palette: 0 pure black, 0 pure white, "
            "0 neon RGB, 0 cold cyan (H 175-205 S>0.55)."
        ),
    },
}


__all__ = [
    "DIVINE_MANDALA_STYLES",
    "AURA_FLAME_STYLES",
    "ELEMENTAL_SMEAR_TYPES",
    "CLASH_TONES",
    "USAGE_NOTES",
    "divine_mandala_seal",
    "divine_light_rays",
    "divine_lotus_darshan_rays",
    "aura_flame_ribbons",
    "domain_aura_pressure_waves",
    "elemental_smear_arc",
    "agni_brush_slash",
    "ganga_jade_ribbon",
    "indra_vajra_brush_arc",
    "weapon_clash_sparks",
]
