"""anime_fx_ghibli_clouds_emotes.py — Track B & v50 Aerial Cinema Wave: Studio Ghibli /
Shin-chan Hand-Drawn Clouds, 3-Tier Aerial Parallax Cloud Sea, Volumetric Smoke Blooms,
Divine God-Rays & Comic Anime Emotes Module.

Production SVG atmospheric & expressive FX module (upgraded for Kit v50.0.0 Aerial
Vimana & Sky Cinema Studio) adapting researched anime FX techniques authentically
into the warm grainy Crayon Shin-chan / Indian storybook crayon palette (zero pure
black, zero pure white, zero neon RGB, zero cold cyan in 175-205 deg with S>0.55):

1. **Ghibli / Shin-chan Painterly Billowing Clouds & Cel-Shaded Smoke Blooms**
   (`render_ghibli_cloud_bloom_svg`):
   Multi-tiered warm-parchment (`#faf2dc`), sunlit apricot-gold (`#f4d292`), and
   warm-ochre/terracotta shadow puffs (`#d89a5c`, `#b86c48`) unified inside a
   hand-drawn variable-weight sepia-ink outer silhouette (`#2c1d12`) with delicate
   inner cumulus tuft curls — ideal for heavenly Swarga skies, Garuda cloud-bursts,
   and heroic landings across `front`, `3/4`, and `side`.

2. **3-Tier Aerial Parallax Cloud Sea** (`render_aerial_cloud_sea_svg`, v50.0.0):
   Dedicated Pushpaka-style multi-plane scrolling cloud sea generator with:
     (a) Distant horizon sunlit cumulus ridges (1x parallax + golden horizon haze
         & optional volumetric aerial sun-rays),
     (b) Mid-altitude billowing apricot-ivory cloud banks (2x parallax with
         authentic 3-tone Ghibli silhouette-first cel shading), and
     (c) Fast foreground speed-passing cloud wisps (4x parallax aerodynamic
         vapor streaks) for effortless depth in any aerial shot!

3. **Volumetric Divine God-Ray Shafts** (`render_divine_god_rays_svg`, v50.0.0 polish):
   Softly shimmering diagonal/radial saffron-gold (`#e8a13a`, `#f4cf6a`) & ivory
   (`#faf2dc`, `#fff4d4`) sunbeam shafts with floating golden dust motes and
   delicate translucent warm-gold curling temple incense wisps (softened in v50
   so they frame reverently and never cut harshly across characters).

4. **Expressive Shin-chan / Anime Comic Emotes** (`render_anime_emote_svg`):
   Crisp hand-drawn comic overlays positioned cleanly beside a character's
   temple/head — `"shock_lines"`, `"sweat_drop"` (warm slate-ivory, ZERO cold
   cyan), `"anger_vein"`, `"divine_sparkle"`, `"realization_bulb_star"`, and
   `"gasp_burst"`.

5. **Unified Standalone Showcase Builder** (`ghibli_clouds_emotes_frame`):
   Supports `"swarga_cloud_burst"`, `"darshan_god_rays"`, `"comic_shock_emote"`,
   `"heroic_smoke_bloom"`, and `"aerial_cloud_sea"` across `front`, `3/4`, and
   `side` views with full NaN/Inf safety, zero duplicate SVG IDs, strict viewport
   clipping, `crayon_human.DEFS` inclusion, and complete `USAGE_NOTES`.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

__version__ = "54.0.0"

PRESETS: Tuple[str, ...] = (
    "swarga_cloud_burst",
    "darshan_god_rays",
    "comic_shock_emote",
    "heroic_smoke_bloom",
    "aerial_cloud_sea",
    "birdseye_cloud_sea",
)

BIRDSEYE_TERRAIN_STYLES: Tuple[str, ...] = (
    "ocean",
    "valley",
    "river_delta",
)

CLOUD_STYLES: Tuple[str, ...] = (
    "swarga_cloud",
    "garuda_burst",
    "heroic_smoke",
    "cloud_bank",
)

ANIME_EMOTES: Tuple[str, ...] = (
    "shock_lines",
    "sweat_drop",
    "anger_vein",
    "divine_sparkle",
    "realization_bulb_star",
    "gasp_burst",
)

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

__all__ = [
    "__version__",
    "PRESETS",
    "CLOUD_STYLES",
    "BIRDSEYE_TERRAIN_STYLES",
    "ANIME_EMOTES",
    "SUPPORTED_VIEWS",
    "PALETTE",
    "USAGE_NOTES",
    "render_ghibli_cloud_bloom_svg",
    "render_aerial_cloud_sea_svg",
    "render_birdseye_cloud_sea_svg",
    "render_divine_god_rays_svg",
    "render_anime_emote_svg",
    "ghibli_clouds_emotes_frame",
]

# ---------------------------------------------------------------------------
# Canonical Warm Grainy Shin-chan Crayon Palette (100% strict compliance)
# Zero pure black, zero pure white, zero neon RGB, zero cold cyan
# ---------------------------------------------------------------------------

PALETTE: Dict[str, str] = {
    # Warm sepia / umber / indigo inks
    "ink_sepia": "#2c1d12",
    "ink_umber": "#432d1f",
    "ink_soft_brown": "#6b4d3b",
    "ink_indigo": "#2a1f45",
    # Ghibli painterly cloud & smoke tiers
    "cloud_parchment": "#faf2dc",
    "cloud_cream": "#f6e8c8",
    "cloud_apricot_gold": "#f4d292",
    "cloud_ochre_mid": "#d89a5c",
    "cloud_terracotta": "#b86c48",
    "cloud_mauve_shadow": "#8f5f52",
    "smoke_ivory": "#f5ead4",
    "smoke_sand": "#e4c28e",
    "smoke_ochre": "#c8864c",
    "smoke_sienna": "#98583c",
    # Aerial parallax cloud sea tiers (v50.0.0)
    "aerial_horizon_haze": "#f7e6c4",
    "aerial_ridge_top": "#faf2dc",
    "aerial_ridge_mid": "#f2cf94",
    "aerial_ridge_shadow": "#d49c68",
    "aerial_ridge_deep": "#b97b54",
    "aerial_wisp_light": "#f8efd8",
    "aerial_wisp_rim": "#efd19a",
    # Bird's-eye overhead cloud sea terrain/ocean & cast shadow tiers (v54.0.0)
    "birdseye_ocean_deep": "#4b5e6e",
    "birdseye_ocean_mid": "#627786",
    "birdseye_ocean_shallow": "#84989e",
    "birdseye_ocean_glint": "#e8c98a",
    "birdseye_shoal_sand": "#c9a26e",
    "birdseye_valley_deep": "#68744e",
    "birdseye_valley_mid": "#869162",
    "birdseye_valley_ochre": "#b89b66",
    "birdseye_river_slate": "#7e9199",
    "birdseye_temple_terra": "#b56846",
    "birdseye_shadow_deep": "#4e3628",
    "birdseye_shadow_warm": "#8a614c",
    # Warm storybook sky & parchment backdrops
    "parchment_bg": "#f4ead6",
    "parchment_aged": "#e8d6b6",
    "sky_swarga_top": "#d4b898",
    "sky_swarga_mid": "#edd2aa",
    "sky_swarga_horizon": "#f9edd4",
    "sky_darshan_top": "#c79e6c",
    "sky_darshan_mid": "#e6c794",
    "sky_darshan_low": "#f5e4c2",
    "sky_heroic_top": "#c9966e",
    "sky_heroic_mid": "#e5be8c",
    "sky_heroic_low": "#f3dec0",
    "sky_aerial_top": "#c8a47e",
    "sky_aerial_mid": "#e8c89a",
    "sky_aerial_horizon": "#f8ebd2",
    # Ground & temple sandstone accents
    "ground_ochre": "#c89e6a",
    "ground_umber": "#8e6440",
    "sandstone_pillar": "#b88b5a",
    "sandstone_shade": "#7e5536",
    "bronze_censer": "#9e6e34",
    # Divine god-rays, dust motes & softened warm-gold incense
    "ray_ivory": "#fff4d4",
    "ray_gold": "#f4cf6a",
    "ray_saffron": "#e8a13a",
    "ray_amber": "#d4802a",
    "mote_ivory": "#faf2dc",
    "mote_gold": "#f2cb62",
    "incense_core": "#f6dea0",
    "incense_wisp": "#e6b86e",
    "incense_gold_soft": "#f4cf6a",
    "incense_amber_wisp": "#d99d4e",
    # Expressive Shin-chan / anime comic emotes (zero cold cyan, zero neon)
    "sweat_ivory": "#eef0ec",
    "sweat_slate_light": "#c8d2da",
    "sweat_slate_mid": "#889cb0",
    "sweat_slate_deep": "#5c7086",
    "vermilion": "#c94228",
    "vermilion_warm": "#df683a",
    "crimson_deep": "#8c281c",
    "saffron_pop": "#e89e36",
    "gold_pop": "#f4cf6a",
    "bulb_glow": "#fbe7a2",
    "blush_coral": "#de827a",
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_ghibli_clouds_emotes",
    "version": __version__,
    "palette_contract": (
        "Strictly warm grainy Crayon Shin-chan / Indian storybook crayon palette: "
        "0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan (175-205 deg S>0.55). "
        "Clouds and smoke blooms tier warm-parchment (#faf2dc), sunlit apricot-gold "
        "(#f4d292), and warm-ochre/terracotta (#d89a5c, #b86c48) unified inside "
        "variable-weight sepia-ink outlines (#2c1d12); sweat_drop uses warm "
        "slate-ivory (#c8d2da/#889cb0); incense wisps use translucent warm-gold "
        "gradients (#f6dea0/#e6b86e/#d99d4e)."
    ),
    "when_to_use": [
        "Pushpaka Vimana voyages, Garuda sky cruises, and high-altitude Swarga panoramas needing effortless 3-tier scrolling parallax cloud-sea depth (`render_aerial_cloud_sea_svg` or `aerial_cloud_sea` preset).",
        "Heavenly Swarga skies, Garuda flight cloud-bursts, and Pushpaka Vimana ascents needing Studio Ghibli billowing painterly cumulus depth.",
        "Darshan reveals, divine blessings, temple sanctum boons, and sacred mantra moments enhanced by volumetric saffron-gold god-rays, golden dust motes, and delicate translucent warm-gold curling incense wisps.",
        "Heroic ground landings (Hanuman leap, Bhima stance, Krishna arrival) needing cel-shaded warm-parchment & terracotta billowing smoke blooms.",
        "Lighthearted Bal-Krishna, Bal-Hanuman, or slice-of-life mythic reaction beats punctuated by crisp Shin-chan comic emotes (shock_lines, sweat_drop, anger_vein, divine_sparkle, realization_bulb_star, gasp_burst) anchored tightly beside the temple/head.",
    ],
    "avoid_when": [
        "High-contrast cosmic destruction or lethal weapon impact frames where dark sakuga speedlines and debris are required (use anime_fx_impact or anime_fx_kaneda_smears).",
        "Placing comedic emotes (sweat_drop, anger_vein, gasp_burst) onto solemn devotional darshan or tragic epic beats.",
        "Obscuring character faces or intricate multi-arm mudras — always anchor emotes beside the character temple/head with clear margin and keep incense curls gently framed in outer margins.",
    ],
    "presets": {
        "swarga_cloud_burst": "Heavenly Swarga cumulus deck with billowing parting cloud-burst and golden rim wind-ribbons.",
        "darshan_god_rays": "Volumetric saffron-gold & ivory sunbeam shafts with floating golden dust motes and ultra-soft translucent warm-gold incense curls.",
        "comic_shock_emote": "Hand-drawn warm-crayon Shin-chan comic emote ensemble anchored tightly around the character's temple/head.",
        "heroic_smoke_bloom": "Cel-shaded billowing warm-parchment, apricot-gold, and terracotta landing smoke bloom with ground dust.",
        "aerial_cloud_sea": "Pushpaka-style 3-tier aerial parallax cloud sea with distant sunlit cumulus ridges, mid-altitude billowing apricot-ivory banks, volumetric aerial rays, and fast foreground speed-passing cloud wisps.",
        "birdseye_cloud_sea": "High-altitude overhead 3-tier bird's-eye Ghibli cloud sea: lower sunlit cumulus blanket with soft apertures revealing ocean/valley terrain below + cloud-break sunbeams, mid-altitude drifting warm-parchment/apricot cloud islands casting soft warm-sepia shadows onto the lower deck, and high-altitude translucent foreground cloud-wisps rushing past the camera lens.",
    },
    "v50_upgrades": [
        "Added `render_aerial_cloud_sea_svg` (3-tier seamless parallax: 1x far horizon sunlit ridges, 2x mid billowing apricot-ivory banks, 4x fast foreground speed-passing wisps + optional volumetric aerial rays).",
        "Added `aerial_cloud_sea` showcase preset in `ghibli_clouds_emotes_frame`.",
        "Softened incense wisps in `render_divine_god_rays_svg` into delicate gradient-faded translucent warm-gold curls framed cleanly in outer margins so they never cut harshly across characters.",
        "Tightened comic emote placement in `comic_shock_emote` closer to the character's head and temple for authentic Shin-chan expressive readability.",
    ],
    "v54_upgrades": [
        "Added `render_birdseye_cloud_sea_svg` (3-tier overhead bird's-eye Ghibli cloud sea: Tier 1 lower sunlit cumulus blanket with organic soft apertures revealing warm storybook ocean/valley/river-delta terrain below + volumetric cloud-break sunbeams, Tier 2 mid-altitude drifting warm-parchment/apricot cloud islands casting soft warm-sepia shadows onto the lower deck, and Tier 3 high-altitude translucent foreground cloud-wisps rushing past the camera lens).",
        "Added `birdseye_cloud_sea` showcase preset in `ghibli_clouds_emotes_frame` and `BIRDSEYE_TERRAIN_STYLES` constant.",
        "Further softened `darshan_god_rays` incense wisps (gentler opacity, outer-margin framing, shorter fade height) so they blend ethereally without cutting harshly across clouds.",
        "Tightened `comic_shock_emote` placement closer to the character's temple/brow height for crisp Shin-chan comedic punch.",
    ],
    "supported_emotes": list(ANIME_EMOTES),
    "recommended_views": {
        "swarga_cloud_burst": ["front", "3/4", "side"],
        "darshan_god_rays": ["front", "3/4", "side"],
        "comic_shock_emote": ["front", "3/4", "side"],
        "heroic_smoke_bloom": ["front", "3/4", "side"],
        "aerial_cloud_sea": ["front", "3/4", "side"],
        "birdseye_cloud_sea": ["front", "3/4", "side"],
    },
    "sfx_recommendations": {
        "swarga_cloud_burst": "petal_wind_chime",
        "darshan_god_rays": "temple_bell_ghanta",
        "comic_shock_emote": "comic_emote_pop",
        "heroic_smoke_bloom": "impact_thunder_thump",
        "aerial_cloud_sea": "petal_wind_chime",
        "birdseye_cloud_sea": "petal_wind_chime",
    },
}

# ---------------------------------------------------------------------------
# Numeric, Color & Unique ID Safety Helpers (Full NaN / Inf Protection)
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _safe_float(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _safe_phase(val: Any, default: float = 0.5) -> float:
    f = _safe_float(val, default)
    return f % 1.0


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default, lo=64.0, hi=4096.0)


def _safe_int(val: Any, default: int, lo: int = 0, hi: int = 128) -> int:
    f = _safe_float(val, float(default))
    i = int(round(f))
    return max(lo, min(hi, i))


def _norm_view(view: Any, default: str = "3/4") -> str:
    s = str(view or default).strip().lower()
    if s in ("front", "f", "0"):
        return "front"
    if s in ("side", "profile", "s", "90"):
        return "side"
    if s in ("3/4", "three_quarter", "three-quarter", "34", "45"):
        return "3/4"
    return default


def _safe_hex(val: Any, default: str) -> str:
    s = str(val or "").strip()
    if not _HEX_RE.match(s):
        return default
    low = s.lower()
    if low == ("#" + "0" * 6) or low == ("#" + "f" * 6):
        return default
    return s


def _make_uid(uid: Optional[str], prefix: str = "gce") -> str:
    if uid is not None and str(uid).strip():
        cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", str(uid).strip())
        if cleaned and cleaned[0].isdigit():
            cleaned = f"u_{cleaned}"
        return f"{cleaned}_{next(_UID_COUNTER)}"
    return f"{prefix}_{next(_UID_COUNTER)}"


def _fmt(v: float) -> str:
    f = _safe_float(v, 0.0)
    if abs(f) < 1e-6:
        return "0"
    return f"{f:.2f}"


def _det_rand(seed: int) -> float:
    """Deterministic pseudo-random float in [0, 1) without touching global random."""
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


def _crayon_grain_overlay(w: float, h: float, uid: str, phase: float, opacity: float = 0.12) -> str:
    """Subtle warm-crayon paper fiber & stipple grain overlay (pure SVG, CairoSVG safe)."""
    op = _safe_float(opacity, 0.12, 0.0, 0.35)
    p = _safe_phase(phase)
    parts: List[str] = [f'<g id="{uid}_grain" opacity="{_fmt(op)}">']
    for i in range(28):
        rx = _det_rand(i * 19 + 3) * w
        ry = _det_rand(i * 31 + 7) * h
        ln = 18.0 + _det_rand(i * 13 + 11) * 34.0
        ang = -16.0 + _det_rand(i * 7 + 5) * 32.0 + math.sin(p * math.tau + i) * 1.5
        dx = math.cos(math.radians(ang)) * ln
        dy = math.sin(math.radians(ang)) * ln
        col = PALETTE["ink_soft_brown"] if i % 3 == 0 else PALETTE["cloud_ochre_mid"]
        parts.append(
            f'<line x1="{_fmt(rx)}" y1="{_fmt(ry)}" x2="{_fmt(rx + dx)}" y2="{_fmt(ry + dy)}" '
            f'stroke="{col}" stroke-width="1.1" stroke-linecap="round" opacity="0.36"/>'
        )
    for j in range(36):
        dx = _det_rand(j * 41 + 17) * w
        dy = _det_rand(j * 53 + 23) * h
        r = 1.0 + _det_rand(j * 29 + 2) * 1.8
        col = PALETTE["cloud_parchment"] if j % 2 == 0 else PALETTE["ink_umber"]
        parts.append(f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(r)}" fill="{col}" opacity="0.26"/>')
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 1. Ghibli / Shin-chan Painterly Billowing Clouds & Cel-Shaded Smoke Blooms
# ---------------------------------------------------------------------------

def _render_unified_cloud_mass(
    puffs: List[Tuple[float, float, float, float, int]],
    base_bar: Optional[Tuple[float, float, float, float]],
    col_top: str,
    col_mid: str,
    col_sun: str,
    col_shd: str,
    col_deep: str,
    ink_col: str,
    base_sw: float,
    dir_sign: float,
    uid: str,
    sil_opacity: float = 1.0,
) -> str:
    """Render a cohesive Studio Ghibli / Shin-chan cumulus cloud or cel-smoke mass.

    Uses the authentic anime silhouette-first painting technique:
      1. Outer variable-weight sepia-ink silhouette layer (slightly expanded + offset
         down-right so the underside has heavier ink weight than the sunlit top!).
      2. Terracotta / warm-ochre cel-shaded underbelly mass (merged without interior seams).
      3. Sunlit apricot-gold mid-volume billowing domes.
      4. Warm-parchment (`#faf2dc`) top cumulus highlights & rim crescents.
      5. Delicate hand-drawn inner tuft scallop curls (selective, never cutting across lobes).
    """
    parts: List[str] = []
    s_op = _safe_float(sil_opacity, 1.0, 0.0, 1.0)

    # Layer 1: Unified outer variable-weight sepia-ink silhouette (heavier on bottom-right)
    if s_op > 0.01:
        op_attr = f' opacity="{_fmt(s_op)}"' if s_op < 0.995 else ""
        parts.append(f'<g id="{uid}_sil"{op_attr}>')
        if base_bar is not None:
            bx, by, brx, bry = base_bar
            parts.append(
                f'<ellipse cx="{_fmt(bx + base_sw * 0.45 * dir_sign)}" cy="{_fmt(by + base_sw * 0.95)}" '
                f'rx="{_fmt(brx + base_sw * 1.35)}" ry="{_fmt(bry + base_sw * 1.35)}" fill="{ink_col}"/>'
            )
        for px, py, rx, ry, seed in puffs:
            parts.append(
                f'<ellipse cx="{_fmt(px + base_sw * 0.35 * dir_sign)}" cy="{_fmt(py + base_sw * 0.75)}" '
                f'rx="{_fmt(rx + base_sw * 1.25)}" ry="{_fmt(ry + base_sw * 1.20)}" fill="{ink_col}"/>'
            )
        parts.append("</g>")

    # Layer 2: Deep warm-ochre / terracotta cel-shaded underbelly mass (seamless interior!)
    parts.append(f'<g id="{uid}_shd_mass">')
    if base_bar is not None:
        bx, by, brx, bry = base_bar
        parts.append(
            f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" fill="{col_deep}"/>'
        )
    for px, py, rx, ry, seed in puffs:
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="{col_shd}"/>'
        )
    parts.append("</g>")

    # Layer 3: Warm terracotta bottom shelf shadow band
    parts.append(f'<g id="{uid}_terra_shelf" opacity="0.72">')
    if base_bar is not None:
        bx, by, brx, bry = base_bar
        parts.append(
            f'<ellipse cx="{_fmt(bx + brx * 0.04 * dir_sign)}" cy="{_fmt(by + bry * 0.24)}" '
            f'rx="{_fmt(brx * 0.92)}" ry="{_fmt(bry * 0.62)}" fill="{col_deep}"/>'
        )
    parts.append("</g>")

    # Layer 4: Sunlit apricot-gold mid-tier billowing cumulus puffs (shifted up-left)
    parts.append(f'<g id="{uid}_apricot_mid">')
    if base_bar is not None:
        bx, by, brx, bry = base_bar
        parts.append(
            f'<ellipse cx="{_fmt(bx - brx * 0.03 * dir_sign)}" cy="{_fmt(by - bry * 0.22)}" '
            f'rx="{_fmt(brx * 0.92)}" ry="{_fmt(bry * 0.72)}" fill="{col_sun}"/>'
        )
    for px, py, rx, ry, seed in puffs:
        parts.append(
            f'<ellipse cx="{_fmt(px - rx * 0.07 * dir_sign)}" cy="{_fmt(py - ry * 0.14)}" '
            f'rx="{_fmt(rx * 0.91)}" ry="{_fmt(ry * 0.84)}" fill="{col_sun}"/>'
        )
    parts.append("</g>")

    # Layer 5: Warm-parchment (#faf2dc) sunlit top domes (creating classic Ghibli 3-tone cel volume)
    parts.append(f'<g id="{uid}_parchment_top">')
    for px, py, rx, ry, seed in puffs:
        parts.append(
            f'<ellipse cx="{_fmt(px - rx * 0.11 * dir_sign)}" cy="{_fmt(py - ry * 0.22)}" '
            f'rx="{_fmt(rx * 0.78)}" ry="{_fmt(ry * 0.68)}" fill="{col_mid}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(px - rx * 0.16 * dir_sign)}" cy="{_fmt(py - ry * 0.30)}" '
            f'rx="{_fmt(rx * 0.56)}" ry="{_fmt(ry * 0.46)}" fill="{col_top}"/>'
        )
    parts.append("</g>")

    # Layer 6: Delicate hand-drawn inner cumulus tuft scallops (soft warm umber, selective)
    parts.append(f'<g id="{uid}_tufts">')
    for idx_p, (px, py, rx, ry, seed) in enumerate(puffs):
        if idx_p % 2 == 0:
            sx1 = px - rx * 0.34
            sy1 = py + ry * 0.22
            sxm = px + rx * 0.04
            sym = py + ry * 0.44
            sx2 = px + rx * 0.42
            sy2 = py + ry * 0.16
            parts.append(
                f'<path d="M {_fmt(sx1)} {_fmt(sy1)} Q {_fmt(sxm)} {_fmt(sym)} {_fmt(sx2)} {_fmt(sy2)}" '
                f'fill="none" stroke="{PALETTE["ink_soft_brown"]}" stroke-width="{_fmt(base_sw * 0.65)}" '
                f'stroke-linecap="round" opacity="{_fmt(0.46 * max(0.35, s_op))}"/>'
            )
    parts.append("</g>")

    return "".join(parts)


def render_ghibli_cloud_bloom_svg(
    cx: float = 640.0,
    cy: float = 420.0,
    radius: float = 210.0,
    phase: float = 0.5,
    view: str = "3/4",
    style: str = "swarga_cloud",
    puff_count: int = 9,
    scale: float = 1.0,
    opacity: float = 1.0,
    facing: int = 1,
    uid: Optional[str] = None,
) -> str:
    """Render Ghibli / Shin-chan painterly billowing clouds or cel-shaded smoke blooms.

    Multi-tiered warm-parchment (`#faf2dc`), sunlit apricot-gold (`#f4d292`), and
    warm-ochre/terracotta shadow puffs unified inside a hand-drawn variable-weight
    sepia-ink outline. Adapts layout geometry cleanly across `front`, `3/4`, and `side`.
    """
    x0 = _safe_float(cx, 640.0)
    y0 = _safe_float(cy, 420.0)
    rad = _safe_float(radius, 210.0, lo=24.0, hi=900.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    st = str(style or "swarga_cloud").strip().lower()
    if st not in CLOUD_STYLES:
        st = "swarga_cloud"
    n_puffs = _safe_int(puff_count, 9, lo=4, hi=18)
    sc = _safe_float(scale, 1.0, lo=0.25, hi=3.0)
    op = _safe_float(opacity, 1.0, lo=0.05, hi=1.0)
    dir_sign = -1.0 if _safe_float(facing, 1.0) < 0 else 1.0
    u = _make_uid(uid, "gcb")

    if st == "heroic_smoke":
        col_top = PALETTE["smoke_ivory"]
        col_mid = PALETTE["cloud_cream"]
        col_sun = PALETTE["cloud_apricot_gold"]
        col_shd = PALETTE["smoke_ochre"]
        col_deep = PALETTE["smoke_sienna"]
        ink_col = PALETTE["ink_sepia"]
    else:
        col_top = PALETTE["cloud_parchment"]
        col_mid = PALETTE["cloud_cream"]
        col_sun = PALETTE["cloud_apricot_gold"]
        col_shd = PALETTE["cloud_ochre_mid"]
        col_deep = PALETTE["cloud_terracotta"]
        ink_col = PALETTE["ink_umber"]

    base_sw = max(1.5, 2.5 * sc * (rad / 200.0))
    billow = math.sin(p * math.tau)
    billow2 = math.cos(p * math.tau)

    parts: List[str] = [f'<g id="{u}_cloud_bloom" opacity="{_fmt(op)}">']

    if st == "heroic_smoke":
        expand = 0.88 + 0.18 * (0.5 - 0.5 * math.cos(p * math.tau))
        puffs: List[Tuple[float, float, float, float, int]] = []
        for i in range(n_puffs):
            frac = i / max(1, n_puffs - 1)
            arch = math.sin(frac * math.pi)
            if vw == "front":
                dist_x = (frac - 0.5) * rad * 2.15 * expand
                dist_y = -arch * rad * 0.44 * expand
            elif vw == "side":
                dist_x = (frac - 0.36) * rad * 2.10 * dir_sign * expand
                dist_y = -arch * rad * 0.48 * expand + (frac - 0.5) * rad * 0.08
            else:
                dist_x = (frac - 0.48) * rad * 2.18 * expand + dir_sign * rad * 0.08 * frac
                dist_y = -arch * rad * 0.46 * expand + (frac - 0.5) * rad * 0.06 * dir_sign

            wob_x = math.sin(p * math.tau + i * 1.1) * rad * 0.03
            wob_y = -abs(math.cos(p * math.tau + i * 0.8)) * rad * 0.035
            r_scale = (0.68 + 0.52 * arch) * (0.90 + 0.14 * _det_rand(i * 17 + 5))
            prx = rad * 0.30 * r_scale * sc
            pry = rad * 0.26 * r_scale * sc
            puffs.append((x0 + dist_x + wob_x, y0 + dist_y + wob_y, prx, pry, i * 23 + 11))

        for k in range(3):
            kx = x0 + (k - 1) * rad * 0.38 * (1.0 if vw != "side" else dir_sign * 0.8)
            ky = y0 - rad * (0.36 + 0.14 * (1 - abs(k - 1))) * expand + billow * rad * 0.03
            krx = rad * (0.32 - 0.03 * abs(k - 1)) * sc
            kry = rad * (0.28 - 0.03 * abs(k - 1)) * sc
            puffs.append((kx, ky, krx, kry, 200 + k * 19))

        base_bar = (x0 + (rad * 0.14 * dir_sign if vw == "side" else 0.0), y0 + rad * 0.04, rad * 1.05 * expand, rad * 0.24 * sc)
        parts.append(
            _render_unified_cloud_mass(
                puffs, base_bar, col_top, col_mid, col_sun, col_shd, col_deep, ink_col, base_sw, dir_sign, f"{u}_hm"
            )
        )

        parts.append(f'<g id="{u}_debris">')
        for d in range(8):
            ang = math.pi * (0.06 + 0.88 * (d / 7.0))
            dist = rad * (1.08 + 0.34 * ((p + d * 0.13) % 1.0))
            dx = x0 + math.cos(ang) * dist * (1.0 if vw != "side" else dir_sign)
            dy = y0 - math.sin(ang) * dist * 0.52
            dr = (4.5 + _det_rand(d * 19 + 4) * 6.5) * sc
            parts.append(
                f'<circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(dr)}" '
                f'fill="{col_sun}" stroke="{ink_col}" stroke-width="{_fmt(base_sw * 0.68)}" opacity="0.88"/>'
            )
        parts.append("</g>")

    elif st == "garuda_burst":
        part_spread = 0.90 + 0.14 * (0.5 + 0.5 * billow)
        half = max(4, n_puffs // 2 + 1)
        for side_i in (-1, 1):
            wing_puffs: List[Tuple[float, float, float, float, int]] = []
            wing_cx = x0 + side_i * rad * 0.84 * part_spread
            wing_cy = y0 - rad * 0.08 + (side_i * rad * 0.06 if vw == "3/4" else 0.0)
            for i in range(half):
                frac = i / max(1, half - 1)
                arch = math.sin(frac * math.pi)
                if vw == "side":
                    px = x0 + (-0.40 + frac * 1.45) * rad * dir_sign * part_spread
                    py = y0 + side_i * rad * (0.34 + 0.14 * arch) + billow * 6.0 * side_i
                else:
                    px = wing_cx + (frac - 0.5) * rad * 1.05 * side_i
                    py = wing_cy - arch * rad * 0.34 + math.sin(p * math.tau + i + side_i) * 5.0
                r_fac = (0.66 + 0.46 * arch) * (0.90 + 0.16 * _det_rand(i * 31 + side_i + 10))
                prx = rad * 0.30 * r_fac * sc
                pry = rad * 0.25 * r_fac * sc
                wing_puffs.append((px, py, prx, pry, (side_i + 2) * 50 + i * 13))

            w_bar = (
                wing_cx if vw != "side" else x0 + 0.32 * rad * dir_sign,
                (wing_cy + rad * 0.08) if vw != "side" else (y0 + side_i * rad * 0.38),
                rad * 0.56,
                rad * 0.20 * sc,
            )
            parts.append(
                _render_unified_cloud_mass(
                    wing_puffs, w_bar, col_top, col_mid, col_sun, col_shd, col_deep, ink_col, base_sw, dir_sign, f"{u}_gb_{side_i + 2}"
                )
            )

        parts.append(f'<g id="{u}_wind">')
        for w_i in range(3):
            wy = y0 - rad * (0.34 - w_i * 0.26) + math.sin(p * math.tau + w_i * 1.6) * 7.0
            wx1 = x0 - rad * 1.18 + ((p * 0.35 + w_i * 0.22) % 0.45) * rad * 0.5 * dir_sign
            wx2 = wx1 + rad * (0.90 + 0.16 * w_i) * dir_sign
            wmx = (wx1 + wx2) * 0.5
            wmy = wy - rad * 0.12 * (1 if w_i % 2 == 0 else -1)
            parts.append(
                f'<path d="M {_fmt(wx1)} {_fmt(wy)} Q {_fmt(wmx)} {_fmt(wmy)} {_fmt(wx2)} {_fmt(wy + 5.0)}" '
                f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="{_fmt(base_sw * 1.2)}" '
                f'stroke-linecap="round" opacity="0.76"/>'
            )
        parts.append("</g>")

    else:
        drift_x = math.sin(p * math.tau) * rad * 0.05 * dir_sign
        puffs = []
        for i in range(n_puffs):
            frac = i / max(1, n_puffs - 1)
            arch = math.sin(frac * math.pi)
            if vw == "front":
                px = x0 + (frac - 0.5) * rad * 1.95 + drift_x * 0.4
                py = y0 - arch * rad * 0.40 + math.cos(p * math.tau + i * 0.8) * 4.5
            elif vw == "side":
                px = x0 + (frac - 0.44) * rad * 2.10 * dir_sign + drift_x * 1.1
                py = y0 - (arch ** 0.85) * rad * 0.36 + (frac - 0.5) * rad * 0.10
            else:
                px = x0 + (frac - 0.48) * rad * 2.02 + drift_x * 0.8
                py = y0 - arch * rad * 0.44 + (frac - 0.5) * rad * 0.08 * dir_sign + math.sin(p * math.tau + i) * 4.5

            r_fac = (0.62 + 0.56 * arch) * (0.90 + 0.16 * _det_rand(i * 29 + 3))
            prx = rad * 0.32 * r_fac * sc
            pry = rad * 0.28 * r_fac * sc
            puffs.append((px, py, prx, pry, i * 37 + 7))

        for k in (-1, 1):
            puffs.append((
                x0 + k * rad * 0.26 + drift_x * 0.6,
                y0 - rad * (0.48 + 0.06 * (k + 1) * 0.5) + billow2 * 4.0,
                rad * 0.32 * sc,
                rad * 0.28 * sc,
                300 + k * 13,
            ))

        base_bar = (x0 + drift_x * 0.5, y0 + rad * 0.05, rad * 1.08, rad * 0.25 * sc)
        parts.append(
            _render_unified_cloud_mass(
                puffs, base_bar, col_top, col_mid, col_sun, col_shd, col_deep, ink_col, base_sw, dir_sign, f"{u}_sc"
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 1B. 3-Tier Aerial Parallax Cloud Sea (v50.0.0 Pushpaka Cinema Generator)
# ---------------------------------------------------------------------------

def render_aerial_cloud_sea_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    view: str = "3/4",
    horizon_y_frac: float = 0.54,
    scroll_speed: float = 1.0,
    direction: int = 1,
    include_sun_rays: bool = True,
    include_foreground_wisps: bool = True,
    density: float = 1.0,
    opacity: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render a dedicated Pushpaka-style 3-tier multi-plane scrolling aerial cloud sea.

    Designed for effortless atmospheric depth in any aerial mythology shot:
      - **Tier 1 (Far Horizon — 1x parallax)**: Atmospheric golden-apricot haze band
        and distant sunlit cumulus mountain-ridges with soft low-contrast umber lines.
      - **Tier 2 (Mid-Altitude — 2x parallax)**: Lush billowing apricot-ivory Ghibli
        cumulus cloud banks spanning the aerial deck with 3-tone silhouette-first
        cel shading and gentle organic bobbing.
      - **Tier 3 (Foreground — 4x parallax)**: Fast speed-passing elongated cloud
        wisps and wind-sheared vapor ribbons sweeping briskly across the lower
        foreground and upper-corner margins for visceral flight speed.

    Loops seamlessly over `phase` in `[0, 1)` when `scroll_speed` is an integer
    (default `1.0`), adapts cleanly across `front`, `3/4`, and `side`, and is
    100% NaN/Inf safe and warm-crayon palette compliant.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    hy_f = _safe_float(horizon_y_frac, 0.54, lo=0.28, hi=0.82)
    spd = _safe_float(scroll_speed, 1.0, lo=0.0, hi=4.0)
    dir_sign = -1.0 if _safe_float(direction, 1.0) < 0 else 1.0
    dens = _safe_float(density, 1.0, lo=0.4, hi=1.8)
    op = _safe_float(opacity, 1.0, lo=0.05, hi=1.0)
    u = _make_uid(uid, "acs")
    unit = min(w, h) / 720.0

    hy = h * hy_f
    tile_w = w * 1.20

    # Parallax offsets: 1x far horizon, 2x mid cloud banks, 4x fast foreground wisps
    shift_far = ((p * spd * 1.0) % 1.0) * tile_w * (-dir_sign)
    shift_mid = ((p * spd * 2.0) % 1.0) * tile_w * (-dir_sign)
    shift_fg = ((p * spd * 4.0) % 1.0) * tile_w * (-dir_sign)

    parts: List[str] = [
        f'<g id="{u}_aerial_cloud_sea" opacity="{_fmt(op)}">',
        "<defs>",
        f'<linearGradient id="{u}_horiz_haze" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["aerial_horizon_haze"]}" stop-opacity="0"/>',
        f'  <stop offset="42%" stop-color="{PALETTE["aerial_horizon_haze"]}" stop-opacity="0.62"/>',
        f'  <stop offset="74%" stop-color="{PALETTE["aerial_ridge_mid"]}" stop-opacity="0.74"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["aerial_ridge_shadow"]}" stop-opacity="0.34"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_sea_bed" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["aerial_ridge_mid"]}" stop-opacity="0.22"/>',
        f'  <stop offset="48%" stop-color="{PALETTE["cloud_ochre_mid"]}" stop-opacity="0.56"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["cloud_terracotta"]}" stop-opacity="0.78"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_wisp_grad" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'  <stop offset="0%" stop-color="{PALETTE["aerial_wisp_light"]}" stop-opacity="0"/>',
        f'  <stop offset="28%" stop-color="{PALETTE["aerial_wisp_light"]}" stop-opacity="0.76"/>',
        f'  <stop offset="72%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0.68"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0"/>',
        "</linearGradient>",
        "</defs>",
    ]

    # Atmospheric golden horizon glow band
    parts.append(
        f'<rect x="0" y="{_fmt(hy - h * 0.20)}" width="{_fmt(w)}" height="{_fmt(h * 0.44)}" '
        f'fill="url(#{u}_horiz_haze)"/>'
    )

    # ------------------------------------------------------------------
    # TIER 1 (Far Horizon — 1x Parallax): Distant Sunlit Cumulus Ridges
    # ------------------------------------------------------------------
    parts.append(f'<g id="{u}_tier1_far_ridges" opacity="0.88">')
    n_far = max(4, int(round(6 * dens)))
    far_step = tile_w / n_far
    far_sw = max(1.0, 1.45 * unit)

    for rep in (-1, 0, 1):
        rep_off = rep * tile_w + shift_far
        for i in range(n_far):
            base_x = (i + 0.5) * far_step + rep_off
            if base_x < -w * 0.35 or base_x > w * 1.35:
                continue
            r_seed = i * 43 + 17
            h_var = (0.76 + 0.48 * _det_rand(r_seed))
            # Slightly higher ridges on outer edges in "front" view to open a celestial sky lane
            if vw == "front":
                edge_lift = 1.0 + 0.24 * abs((base_x / max(1.0, w)) - 0.5) * 2.0
            else:
                edge_lift = 1.0
            ridge_w = far_step * (0.64 + 0.22 * _det_rand(r_seed + 5))
            ridge_y = hy + h * (0.04 + 0.04 * _det_rand(r_seed + 9)) - (edge_lift - 1.0) * h * 0.08
            bob = math.sin(p * math.tau + i * 1.1) * 2.5 * unit

            far_puffs: List[Tuple[float, float, float, float, int]] = []
            sub_cnt = 5
            for s in range(sub_cnt):
                frac = s / (sub_cnt - 1)
                arch = math.sin(frac * math.pi)
                px = base_x + (frac - 0.5) * ridge_w * 1.55
                py = ridge_y - arch * h * 0.13 * h_var + bob
                prx = ridge_w * (0.28 + 0.20 * arch)
                pry = h * (0.055 + 0.052 * arch) * h_var
                far_puffs.append((px, py, prx, pry, r_seed + s * 7))

            far_bar = (base_x, ridge_y + h * 0.03, ridge_w * 0.92, h * 0.058)
            parts.append(
                _render_unified_cloud_mass(
                    far_puffs,
                    far_bar,
                    PALETTE["aerial_ridge_top"],
                    PALETTE["cloud_cream"],
                    PALETTE["aerial_ridge_mid"],
                    PALETTE["aerial_ridge_shadow"],
                    PALETTE["aerial_ridge_deep"],
                    PALETTE["cloud_mauve_shadow"],
                    far_sw,
                    dir_sign,
                    f"{u}_t1_{rep + 1}_{i}",
                    sil_opacity=0.42,
                )
            )
    parts.append("</g>")

    # Optional volumetric aerial sunbeams piercing between far ridges & mid banks
    if include_sun_rays:
        parts.append(
            render_divine_god_rays_svg(
                width=int(round(w)),
                height=int(round(h)),
                phase=p,
                view=vw,
                ray_count=5,
                mote_count=16,
                incense_wisps=False,
                intensity=0.58,
                scale=1.0,
                uid=f"{u}_aerial_rays",
            )
        )

    # Soft lower cloud-sea atmospheric floor so no empty sky gaps peek between mid banks
    parts.append(
        f'<rect x="0" y="{_fmt(hy + h * 0.14)}" width="{_fmt(w)}" height="{_fmt(h - (hy + h * 0.14))}" '
        f'fill="url(#{u}_sea_bed)"/>'
    )

    # ------------------------------------------------------------------
    # TIER 2 (Mid-Altitude — 2x Parallax): Billowing Apricot-Ivory Banks
    # ------------------------------------------------------------------
    parts.append(f'<g id="{u}_tier2_mid_banks" opacity="0.96">')
    mid_rows = [
        # (y_offset_frac, bank_count_base, scale_fac, puff_cnt, depth_tag)
        (0.16, max(4, int(round(5 * dens))), 0.94, 7, "bk"),
        (0.31, max(3, int(round(4 * dens))), 1.12, 8, "fr"),
    ]
    for r_idx, (y_off_f, n_banks, sc_f, p_cnt, dtag) in enumerate(mid_rows):
        row_step = tile_w / n_banks
        row_shift = shift_mid * (1.0 if r_idx == 0 else 1.0)
        row_sw = max(1.4, (2.1 if r_idx == 0 else 2.5) * unit)
        for rep in (-1, 0, 1):
            rep_off = rep * tile_w + row_shift
            for b in range(n_banks):
                phase_stagger = (0.25 if r_idx == 1 else 0.0) * row_step
                bx = (b + 0.5) * row_step + phase_stagger + rep_off
                if bx < -w * 0.42 or bx > w * 1.42:
                    continue
                b_seed = r_idx * 211 + b * 59 + 13
                by = hy + h * y_off_f + (_det_rand(b_seed) - 0.5) * h * 0.06
                bob = math.sin(p * math.tau + b * 1.4 + r_idx * 1.9) * (4.0 if r_idx == 0 else 6.0) * unit
                rad = row_step * (0.44 + 0.12 * _det_rand(b_seed + 3)) * sc_f
                if vw == "side":
                    rad_x_stretch = 1.18
                else:
                    rad_x_stretch = 1.0

                bank_puffs: List[Tuple[float, float, float, float, int]] = []
                for k in range(p_cnt):
                    frac = k / max(1, p_cnt - 1)
                    arch = math.sin(frac * math.pi)
                    px = bx + (frac - 0.5) * rad * 1.95 * rad_x_stretch
                    py = by - arch * rad * 0.36 + bob + (_det_rand(b_seed + k * 11) - 0.5) * rad * 0.08
                    r_fac = (0.62 + 0.52 * arch) * (0.90 + 0.16 * _det_rand(b_seed + k * 17))
                    prx = rad * 0.31 * r_fac * rad_x_stretch
                    pry = rad * 0.25 * r_fac
                    bank_puffs.append((px, py, prx, pry, b_seed + k * 23))

                # Crown cumulus puff for sculptural Ghibli silhouette
                bank_puffs.append((
                    bx + (_det_rand(b_seed + 91) - 0.5) * rad * 0.28,
                    by - rad * 0.42 + bob,
                    rad * 0.30 * rad_x_stretch,
                    rad * 0.25,
                    b_seed + 97,
                ))

                bank_bar = (bx, by + rad * 0.06 + bob, rad * 1.04 * rad_x_stretch, rad * 0.22)
                parts.append(
                    _render_unified_cloud_mass(
                        bank_puffs,
                        bank_bar,
                        PALETTE["cloud_parchment"],
                        PALETTE["cloud_cream"],
                        PALETTE["cloud_apricot_gold"],
                        PALETTE["cloud_ochre_mid"],
                        PALETTE["cloud_terracotta"],
                        PALETTE["ink_umber"],
                        row_sw,
                        dir_sign,
                        f"{u}_t2_{dtag}_{rep + 1}_{b}",
                        sil_opacity=0.82 if r_idx == 0 else 0.94,
                    )
                )
    parts.append("</g>")

    # ------------------------------------------------------------------
    # TIER 3 (Foreground — 4x Parallax): Fast Speed-Passing Cloud Wisps
    # ------------------------------------------------------------------
    if include_foreground_wisps:
        parts.append(f'<g id="{u}_tier3_fg_wisps">')
        n_wisps = max(5, int(round(7 * dens)))
        wisp_step = tile_w / n_wisps
        for rep in (-1, 0, 1):
            rep_off = rep * tile_w + shift_fg
            for wi in range(n_wisps):
                wx = (wi + 0.35) * wisp_step + rep_off
                if wx < -w * 0.38 or wx > w * 1.38:
                    continue
                w_seed = wi * 73 + 29
                # 75% lower foreground speed-passing wisps, 25% subtle upper-edge framing streaks
                is_upper = (wi % 4 == 3)
                if is_upper:
                    wy = h * (0.09 + 0.10 * _det_rand(w_seed + 3))
                    w_len = (130.0 + 95.0 * _det_rand(w_seed + 7)) * unit
                    w_h = (12.0 + 8.0 * _det_rand(w_seed + 11)) * unit
                    w_op = 0.44
                else:
                    wy = h * (0.81 + 0.15 * _det_rand(w_seed + 5))
                    w_len = (180.0 + 135.0 * _det_rand(w_seed + 9)) * unit
                    w_h = (22.0 + 16.0 * _det_rand(w_seed + 13)) * unit
                    w_op = 0.68

                # Elongated aerodynamic speed-passing cloud wisp (tapered ribbon + soft core + speed streak)
                x_l = wx - w_len * 0.5
                x_r = wx + w_len * 0.5
                wisp_d = (
                    f"M {_fmt(x_l)} {_fmt(wy)} "
                    f"Q {_fmt(wx - w_len * 0.16)} {_fmt(wy - w_h * 1.05)} {_fmt(wx + w_len * 0.18)} {_fmt(wy - w_h * 0.42)} "
                    f"Q {_fmt(wx + w_len * 0.38)} {_fmt(wy - w_h * 0.12)} {_fmt(x_r)} {_fmt(wy + w_h * 0.08)} "
                    f"Q {_fmt(wx + w_len * 0.12)} {_fmt(wy + w_h * 0.52)} {_fmt(wx - w_len * 0.22)} {_fmt(wy + w_h * 0.36)} "
                    f"Q {_fmt(x_l + w_len * 0.12)} {_fmt(wy + w_h * 0.18)} {_fmt(x_l)} {_fmt(wy)} Z"
                )
                parts.append(
                    f'<path d="{wisp_d}" fill="url(#{u}_wisp_grad)" opacity="{_fmt(w_op)}"/>'
                )
                # Warm-parchment sunlit highlight ridge along top of wisp
                parts.append(
                    f'<ellipse cx="{_fmt(wx - w_len * 0.06 * dir_sign)}" cy="{_fmt(wy - w_h * 0.26)}" '
                    f'rx="{_fmt(w_len * 0.28)}" ry="{_fmt(w_h * 0.30)}" '
                    f'fill="{PALETTE["cloud_parchment"]}" opacity="{_fmt(w_op * 0.78)}"/>'
                )
                # Crisp aerial wind-stream speed line trailing behind the wisp
                st_x1 = wx - w_len * 0.64 * dir_sign
                st_x2 = wx + w_len * 0.54 * dir_sign
                st_y = wy + w_h * 0.28
                parts.append(
                    f'<path d="M {_fmt(st_x1)} {_fmt(st_y)} Q {_fmt(wx)} {_fmt(st_y - w_h * 0.18)} {_fmt(st_x2)} {_fmt(st_y)}" '
                    f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="{_fmt(2.0 * unit)}" '
                    f'stroke-linecap="round" opacity="{_fmt(w_op * 0.80)}"/>'
                )
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 1C. 3-Tier Bird's-Eye Overhead Cloud Sea & Cloud-Break Sunbeams (v54.0.0)
# ---------------------------------------------------------------------------

def _render_birdseye_cloud_island(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int,
    shadow_dx: float,
    shadow_dy: float,
    unit: float,
    uid: str,
    sil_opacity: float = 0.72,
    cast_shadow: bool = True,
) -> str:
    """Render an overhead bird's-eye Ghibli cumulus cloud island with soft
    warm-sepia cast shadow projected onto the lower cloud deck."""
    parts: List[str] = []
    n_lobes = 6 + (seed % 3)
    lobes: List[Tuple[float, float, float, float, int]] = []
    # Central crown lobe + organic surrounding rosette lobes (top-down cumulus geometry)
    lobes.append((cx, cy, rx * 0.56, ry * 0.54, seed + 1))
    for k in range(n_lobes):
        ang = (k / n_lobes) * math.tau + _det_rand(seed + k * 7) * 0.42
        dist_f = 0.46 + 0.24 * _det_rand(seed + k * 13)
        lx = cx + math.cos(ang) * rx * dist_f
        ly = cy + math.sin(ang) * ry * dist_f
        l_sc = 0.44 + 0.26 * _det_rand(seed + k * 19)
        lobes.append((lx, ly, rx * l_sc, ry * l_sc * 0.94, seed + k * 29 + 5))

    # 1. Soft warm-sepia cast shadow projected down-right onto the lower deck
    if cast_shadow:
        parts.append(f'<g id="{uid}_shd_cast">')
        # Outer penumbra shadow (soft warm sepia)
        for lx, ly, lrx, lry, _ in lobes:
            parts.append(
                f'<ellipse cx="{_fmt(lx + shadow_dx * 1.08)}" cy="{_fmt(ly + shadow_dy * 1.08)}" '
                f'rx="{_fmt(lrx * 1.12)}" ry="{_fmt(lry * 1.12)}" '
                f'fill="{PALETTE["birdseye_shadow_warm"]}" opacity="0.13"/>'
            )
        # Inner core shadow (richer warm umber-sepia)
        for lx, ly, lrx, lry, _ in lobes:
            parts.append(
                f'<ellipse cx="{_fmt(lx + shadow_dx)}" cy="{_fmt(ly + shadow_dy)}" '
                f'rx="{_fmt(lrx * 0.96)}" ry="{_fmt(lry * 0.96)}" '
                f'fill="{PALETTE["birdseye_shadow_deep"]}" opacity="0.17"/>'
            )
        parts.append("</g>")

    # 2. Top-down Ghibli cloud island silhouette & 3-tone sunlit volume
    sw = max(1.1, 1.85 * unit)
    parts.append(
        _render_unified_cloud_mass(
            lobes,
            None,
            PALETTE["cloud_parchment"],
            PALETTE["cloud_cream"],
            PALETTE["cloud_apricot_gold"],
            PALETTE["cloud_ochre_mid"],
            PALETTE["cloud_terracotta"],
            PALETTE["ink_umber"],
            sw,
            1.0,
            f"{uid}_isl",
            sil_opacity=sil_opacity,
        )
    )
    return "".join(parts)


def _render_birdseye_fg_wisps(
    w: float,
    h: float,
    p: float,
    spd: float,
    dir_sign: float,
    dens: float,
    unit: float,
    uid: str,
) -> str:
    """Render Tier-3 high-altitude translucent foreground cloud-wisps rushing
    past the camera lens (4x parallax speed, subtle open-center framing)."""
    tile_w = w * 1.30
    tile_h = h * 1.25
    # 4x parallax rush along diagonal aerial flight vector
    shift_x = ((p * spd * 4.0) % 1.0) * tile_w * (-dir_sign)
    shift_y = ((p * spd * 2.0) % 1.0) * tile_h * 0.25

    parts: List[str] = [
        f'<g id="{uid}_tier3_fg_lens_wisps">',
        "<defs>",
        f'<linearGradient id="{uid}_fg_lens_g" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'  <stop offset="0%" stop-color="{PALETTE["aerial_wisp_light"]}" stop-opacity="0"/>',
        f'  <stop offset="26%" stop-color="{PALETTE["cloud_parchment"]}" stop-opacity="0.54"/>',
        f'  <stop offset="72%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0.46"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0"/>',
        "</linearGradient>",
        "</defs>",
    ]
    n_wisps = max(6, int(round(8 * dens)))
    step_x = tile_w / n_wisps
    for rep in (-1, 0, 1):
        rep_x = rep * tile_w + shift_x
        for wi in range(n_wisps):
            w_seed = wi * 89 + 41
            wx = (wi + 0.30) * step_x + rep_x
            if wx < -w * 0.45 or wx > w * 1.45:
                continue
            # Bias wisps toward upper/lower/outer lens margins so central view stays exhilarating & clear
            lane = wi % 4
            if lane == 0:
                wy_base = h * (0.08 + 0.14 * _det_rand(w_seed + 3))
                w_op = 0.48
            elif lane == 1:
                wy_base = h * (0.78 + 0.16 * _det_rand(w_seed + 5))
                w_op = 0.54
            elif lane == 2:
                wy_base = h * (0.22 + 0.16 * _det_rand(w_seed + 7))
                w_op = 0.36
            else:
                wy_base = h * (0.64 + 0.16 * _det_rand(w_seed + 9))
                w_op = 0.40
            wy = (wy_base + shift_y * (0.35 if lane in (0, 2) else 0.50)) % (h * 1.15) - h * 0.06
            w_len = (230.0 + 180.0 * _det_rand(w_seed + 11)) * unit
            w_h = (18.0 + 16.0 * _det_rand(w_seed + 13)) * unit
            tilt = (-6.0 + 12.0 * _det_rand(w_seed + 17)) * dir_sign

            x_l = wx - w_len * 0.5
            x_r = wx + w_len * 0.5
            wisp_d = (
                f"M {_fmt(x_l)} {_fmt(wy)} "
                f"Q {_fmt(wx - w_len * 0.18)} {_fmt(wy - w_h * 1.15)} {_fmt(wx + w_len * 0.16)} {_fmt(wy - w_h * 0.42)} "
                f"Q {_fmt(wx + w_len * 0.40)} {_fmt(wy - w_h * 0.10)} {_fmt(x_r)} {_fmt(wy + w_h * 0.10)} "
                f"Q {_fmt(wx + w_len * 0.14)} {_fmt(wy + w_h * 0.62)} {_fmt(wx - w_len * 0.24)} {_fmt(wy + w_h * 0.38)} "
                f"Q {_fmt(x_l + w_len * 0.14)} {_fmt(wy + w_h * 0.18)} {_fmt(x_l)} {_fmt(wy)} Z"
            )
            parts.append(
                f'<g transform="rotate({_fmt(tilt)}, {_fmt(wx)}, {_fmt(wy)})">'
                f'<path d="{wisp_d}" fill="url(#{uid}_fg_lens_g)" opacity="{_fmt(w_op)}"/>'
                f'<ellipse cx="{_fmt(wx - w_len * 0.05 * dir_sign)}" cy="{_fmt(wy - w_h * 0.18)}" '
                f'rx="{_fmt(w_len * 0.26)}" ry="{_fmt(w_h * 0.28)}" '
                f'fill="{PALETTE["cloud_parchment"]}" opacity="{_fmt(w_op * 0.62)}"/>'
                f'<path d="M {_fmt(wx - w_len * 0.66 * dir_sign)} {_fmt(wy + w_h * 0.24)} '
                f'Q {_fmt(wx)} {_fmt(wy + w_h * 0.04)} {_fmt(wx + w_len * 0.58 * dir_sign)} {_fmt(wy + w_h * 0.22)}" '
                f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="{_fmt(1.8 * unit)}" '
                f'stroke-linecap="round" opacity="{_fmt(w_op * 0.72)}"/>'
                f"</g>"
            )
    parts.append("</g>")
    return "".join(parts)


def render_birdseye_cloud_sea_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.0,
    view: str = "3/4",
    altitude: float = 1.0,
    scroll_speed: float = 1.0,
    direction: int = 1,
    terrain_style: str = "ocean",
    include_sunbeams: bool = True,
    include_foreground_wisps: bool = True,
    aperture_count: int = 2,
    density: float = 1.0,
    opacity: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render a dedicated 3-tier overhead Bird's-Eye Ghibli Cloud Sea & Cloud-Break Sunbeams.

    Designed for exhilarating high-altitude aerial vistas looking down from a
    Pushpaka Vimana, Garuda, or celestial vantage point:
      - **Tier 1 (Lower Sunlit Cumulus Blanket + Soft Apertures — 1x parallax)**:
        Expansive top-down warm-parchment/apricot cumulus quilt parting organically
        around soft feathered cloud-break apertures that reveal a warm storybook
        ocean, river valley, or alluvial delta far below, pierced by diagonal
        volumetric golden cloud-break sunbeams and sunlit surface pools.
      - **Tier 2 (Mid-Altitude Drifting Ghibli Cloud Islands — 2x parallax)**:
        Sculpted top-down warm-parchment & sunlit-apricot cloud islands drifting
        above the blanket and casting soft layered warm-sepia shadows onto the
        lower deck for unmistakable 3D altitude separation.
      - **Tier 3 (High-Altitude Foreground Cloud-Wisps — 4x parallax)**:
        Subtle translucent motion-sheared cloud wisps & vapor ribbons rushing
        briskly past the camera lens for exhilarating altitude depth and speed.

    100% warm-crayon palette compliant, NaN/Inf safe, zero duplicate SVG IDs,
    strict viewport clipping, and seamless looping over `phase` in `[0, 1)`.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.0)
    vw = _norm_view(view, "3/4")
    alt = _safe_float(altitude, 1.0, lo=0.45, hi=2.0)
    spd = _safe_float(scroll_speed, 1.0, lo=0.0, hi=4.0)
    dir_sign = -1.0 if _safe_float(direction, 1.0) < 0 else 1.0
    t_style = str(terrain_style or "ocean").strip().lower()
    if t_style not in BIRDSEYE_TERRAIN_STYLES:
        t_style = "ocean"
    n_ap = _safe_int(aperture_count, 2, lo=1, hi=3)
    dens = _safe_float(density, 1.0, lo=0.5, hi=1.6)
    op = _safe_float(opacity, 1.0, lo=0.05, hi=1.0)
    u = _make_uid(uid, "bcs")
    unit = min(w, h) / 720.0

    tile_w = w * 1.25
    shift_low = ((p * spd * 1.0) % 1.0) * tile_w * (-dir_sign)
    shift_mid = ((p * spd * 2.0) % 1.0) * tile_w * (-dir_sign)

    # Organic aperture layouts adapted to view angle
    if vw == "front":
        ap_specs = [
            (w * 0.50, h * 0.56, w * 0.24, h * 0.24),
            (w * 0.22, h * 0.24, w * 0.14, h * 0.15),
            (w * 0.78, h * 0.28, w * 0.13, h * 0.14),
        ]
    elif vw == "side":
        ap_specs = [
            (w * 0.58, h * 0.54, w * 0.26, h * 0.21),
            (w * 0.22, h * 0.34, w * 0.16, h * 0.15),
            (w * 0.82, h * 0.24, w * 0.13, h * 0.13),
        ]
    else:
        ap_specs = [
            (w * 0.44, h * 0.58, w * 0.24, h * 0.23),
            (w * 0.74, h * 0.30, w * 0.16, h * 0.16),
            (w * 0.18, h * 0.26, w * 0.13, h * 0.13),
        ]
    apertures = ap_specs[:n_ap]

    parts: List[str] = [
        f'<g id="{u}_birdseye_cloud_sea" opacity="{_fmt(op)}">',
        "<defs>",
        f'<clipPath id="{u}_bcs_clip"><rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}"/></clipPath>',
        # Terrain / ocean substrate gradients
        f'<linearGradient id="{u}_ocean_g" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["birdseye_ocean_deep"]}"/>',
        f'  <stop offset="52%" stop-color="{PALETTE["birdseye_ocean_mid"]}"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["birdseye_ocean_shallow"]}"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_valley_g" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["birdseye_valley_deep"]}"/>',
        f'  <stop offset="54%" stop-color="{PALETTE["birdseye_valley_mid"]}"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["birdseye_valley_ochre"]}"/>',
        "</linearGradient>",
        # Soft atmospheric haze over terrain so it recedes convincingly far below clouds
        f'<radialGradient id="{u}_ap_sun_pool" cx="50%" cy="50%" r="50%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="0.46"/>',
        f'  <stop offset="48%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="0.24"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="0"/>',
        "</radialGradient>",
        # Cloud-break volumetric sunbeam gradients
        f'<linearGradient id="{u}_cb_ray" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="0.48"/>',
        f'  <stop offset="52%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="0.24"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="0"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_cb_core" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="0.62"/>',
        f'  <stop offset="60%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="0.22"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="0"/>',
        "</linearGradient>",
        "</defs>",
        f'<g clip-path="url(#{u}_bcs_clip)">',
    ]

    # ------------------------------------------------------------------
    # LAYER 0: High-Altitude Overhead Terrain / Ocean Substrate Below
    # ------------------------------------------------------------------
    parts.append(f'<g id="{u}_terrain_below">')
    if t_style == "ocean":
        parts.append(f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_ocean_g)"/>')
        # Warm golden coastal shoal curving near one aperture for storybook geography
        shoal_x = w * 0.72 + math.sin(p * math.tau) * 10.0 * unit
        shoal_y = h * 0.34
        parts.append(
            f'<ellipse cx="{_fmt(shoal_x)}" cy="{_fmt(shoal_y)}" rx="{_fmt(w * 0.14)}" ry="{_fmt(h * 0.11)}" '
            f'fill="{PALETTE["birdseye_ocean_shallow"]}" opacity="0.58"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(shoal_x + w * 0.04)}" cy="{_fmt(shoal_y - h * 0.02)}" rx="{_fmt(w * 0.075)}" ry="{_fmt(h * 0.055)}" '
            f'fill="{PALETTE["birdseye_shoal_sand"]}" opacity="0.72"/>'
        )
        # Gentle overhead ocean wave crests & sunlit golden wave glints
        for wi in range(28):
            wx = ((_det_rand(wi * 31 + 5) * w + shift_low * 0.40) % (w * 1.10)) - w * 0.05
            wy = _det_rand(wi * 47 + 11) * h
            wlen = (24.0 + 38.0 * _det_rand(wi * 17 + 3)) * unit
            wcol = PALETTE["birdseye_ocean_glint"] if wi % 3 == 0 else PALETTE["birdseye_ocean_shallow"]
            wop = 0.44 if wi % 3 == 0 else 0.32
            parts.append(
                f'<path d="M {_fmt(wx)} {_fmt(wy)} Q {_fmt(wx + wlen * 0.5)} {_fmt(wy - 4.0 * unit)} {_fmt(wx + wlen)} {_fmt(wy)}" '
                f'fill="none" stroke="{wcol}" stroke-width="{_fmt(1.8 * unit)}" stroke-linecap="round" opacity="{_fmt(wop)}"/>'
            )
    else:
        # "valley" or "river_delta": Warm olive-sage & sunlit ochre overhead topography
        parts.append(f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{u}_valley_g)"/>')
        for hi in range(9):
            hx = _det_rand(hi * 29 + 7) * w
            hy = _det_rand(hi * 43 + 13) * h
            hrx = (85.0 + 95.0 * _det_rand(hi * 19 + 3)) * unit
            hry = (52.0 + 60.0 * _det_rand(hi * 23 + 9)) * unit
            hcol = PALETTE["birdseye_valley_ochre"] if hi % 2 == 0 else PALETTE["birdseye_valley_deep"]
            parts.append(
                f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" rx="{_fmt(hrx)}" ry="{_fmt(hry)}" '
                f'fill="{hcol}" opacity="0.42"/>'
            )
        # Winding sunlit river ribbon meandering through the valley/delta
        river_sw = (22.0 if t_style == "valley" else 16.0) * unit
        rv_d = (
            f"M {_fmt(-w * 0.05)} {_fmt(h * 0.72)} "
            f"C {_fmt(w * 0.24)} {_fmt(h * 0.62)} {_fmt(w * 0.34)} {_fmt(h * 0.44)} {_fmt(w * 0.52)} {_fmt(h * 0.54)} "
            f"C {_fmt(w * 0.70)} {_fmt(h * 0.64)} {_fmt(w * 0.78)} {_fmt(h * 0.30)} {_fmt(w * 1.05)} {_fmt(h * 0.22)}"
        )
        parts.append(
            f'<path d="{rv_d}" fill="none" stroke="{PALETTE["birdseye_shoal_sand"]}" '
            f'stroke-width="{_fmt(river_sw * 1.48)}" stroke-linecap="round" opacity="0.58"/>'
        )
        parts.append(
            f'<path d="{rv_d}" fill="none" stroke="{PALETTE["birdseye_river_slate"]}" '
            f'stroke-width="{_fmt(river_sw)}" stroke-linecap="round" opacity="0.88"/>'
        )
        parts.append(
            f'<path d="{rv_d}" fill="none" stroke="{PALETTE["birdseye_ocean_glint"]}" '
            f'stroke-width="{_fmt(river_sw * 0.26)}" stroke-linecap="round" opacity="0.55"/>'
        )
        if t_style == "river_delta":
            rv_b = (
                f"M {_fmt(w * 0.36)} {_fmt(h * 0.50)} "
                f"Q {_fmt(w * 0.54)} {_fmt(h * 0.70)} {_fmt(w * 0.86)} {_fmt(h * 0.86)}"
            )
            parts.append(
                f'<path d="{rv_b}" fill="none" stroke="{PALETTE["birdseye_river_slate"]}" '
                f'stroke-width="{_fmt(river_sw * 0.72)}" stroke-linecap="round" opacity="0.80"/>'
            )
        # Tiny sunlit terracotta temple-spire & grove landmarks for monumental scale
        for ti in range(4):
            tx = w * (0.34 + ti * 0.14)
            ty = h * (0.48 + (ti % 2) * 0.14)
            parts.append(
                f'<rect x="{_fmt(tx - 6.0 * unit)}" y="{_fmt(ty - 6.0 * unit)}" '
                f'width="{_fmt(12.0 * unit)}" height="{_fmt(12.0 * unit)}" rx="{_fmt(2.0 * unit)}" '
                f'fill="{PALETTE["birdseye_temple_terra"]}" stroke="{PALETTE["ink_umber"]}" '
                f'stroke-width="{_fmt(1.0 * unit)}" opacity="0.72"/>'
            )

    # Warm atmospheric aerial veil softening the distant terrain below
    parts.append(
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" '
        f'fill="{PALETTE["aerial_horizon_haze"]}" opacity="0.16"/>'
    )
    # Sunlit golden pool glow inside each aperture on the ocean/terrain below
    for ax, ay, arx, ary in apertures:
        parts.append(
            f'<ellipse cx="{_fmt(ax + 16.0 * unit)}" cy="{_fmt(ay + 14.0 * unit)}" '
            f'rx="{_fmt(arx * 0.88)}" ry="{_fmt(ary * 0.88)}" fill="url(#{u}_ap_sun_pool)"/>'
        )
    parts.append("</g>")

    # ------------------------------------------------------------------
    # TIER 1: Lower Sunlit Cumulus Blanket with Soft Organic Apertures (1x)
    # ------------------------------------------------------------------
    parts.append(f'<g id="{u}_tier1_lower_blanket">')
    cols = max(7, int(round(9 * dens)))
    rows = max(5, int(round(6 * dens)))
    cell_w = tile_w / cols
    cell_h = (h * 1.18) / rows
    low_sw = max(1.0, 1.45 * unit)

    # Collect lower blanket puffs while sculpting soft open apertures
    blanket_puffs: List[Tuple[float, float, float, float, int]] = []
    rim_wisps: List[Tuple[float, float, float, float, float]] = []

    for r in range(rows):
        for c in range(cols):
            c_seed = r * 131 + c * 37 + 19
            # Subtle breathing drift on the lower blanket
            drift_x = math.sin(p * math.tau + r * 0.9 + c * 0.5) * 14.0 * unit * dir_sign
            drift_y = math.cos(p * math.tau + c * 0.7) * 7.0 * unit
            px = (c + 0.5 + (0.28 if r % 2 == 1 else -0.10)) * cell_w - tile_w * 0.10 + drift_x
            py = (r + 0.45) * cell_h - h * 0.08 + drift_y
            px += (_det_rand(c_seed + 3) - 0.5) * cell_w * 0.34
            py += (_det_rand(c_seed + 7) - 0.5) * cell_h * 0.34

            if px < -w * 0.25 or px > w * 1.25 or py < -h * 0.25 or py > h * 1.25:
                continue

            # Measure normalized distance to nearest aperture center
            min_ap_d = 99.0
            for ax, ay, arx, ary in apertures:
                d_norm = math.hypot((px - ax) / max(1.0, arx), (py - ay) / max(1.0, ary))
                if d_norm < min_ap_d:
                    min_ap_d = d_norm

            if min_ap_d < 0.74:
                # Inside aperture core: keep open to reveal terrain/ocean below!
                continue
            elif min_ap_d < 1.08:
                # Soft feathered aperture rim cloudlets
                rim_r = (0.34 + 0.24 * (min_ap_d - 0.74) / 0.34)
                rim_wisps.append((
                    px,
                    py,
                    cell_w * rim_r * (0.85 + 0.25 * _det_rand(c_seed + 11)),
                    cell_h * rim_r * (0.82 + 0.22 * _det_rand(c_seed + 13)),
                    0.56 + 0.26 * ((min_ap_d - 0.74) / 0.34),
                ))
                continue

            # Dense sunlit cumulus blanket puff outside apertures
            prx = cell_w * (0.62 + 0.24 * _det_rand(c_seed + 17))
            pry = cell_h * (0.60 + 0.24 * _det_rand(c_seed + 23))
            blanket_puffs.append((px, py, prx, pry, c_seed))

    # Render cohesive lower cumulus blanket (soft low-contrast silhouette so mid islands pop above it)
    if blanket_puffs:
        parts.append(
            _render_unified_cloud_mass(
                blanket_puffs,
                None,
                PALETTE["cloud_parchment"],
                PALETTE["cloud_cream"],
                PALETTE["aerial_ridge_mid"],
                PALETTE["aerial_ridge_shadow"],
                PALETTE["aerial_ridge_deep"],
                PALETTE["cloud_mauve_shadow"],
                low_sw,
                dir_sign,
                f"{u}_t1_deck",
                sil_opacity=0.38,
            )
        )

    # Soft feathered sunlit cloudlets lining every aperture rim
    parts.append(f'<g id="{u}_t1_aperture_rims">')
    for rx_p, ry_p, r_rx, r_ry, r_op in rim_wisps:
        parts.append(
            f'<ellipse cx="{_fmt(rx_p + 5.0 * unit)}" cy="{_fmt(ry_p + 5.0 * unit)}" '
            f'rx="{_fmt(r_rx * 1.04)}" ry="{_fmt(r_ry * 1.04)}" '
            f'fill="{PALETTE["cloud_ochre_mid"]}" opacity="{_fmt(r_op * 0.42)}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(rx_p)}" cy="{_fmt(ry_p)}" '
            f'rx="{_fmt(r_rx)}" ry="{_fmt(r_ry)}" '
            f'fill="{PALETTE["cloud_apricot_gold"]}" opacity="{_fmt(r_op * 0.76)}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(rx_p - r_rx * 0.14)}" cy="{_fmt(ry_p - r_ry * 0.18)}" '
            f'rx="{_fmt(r_rx * 0.72)}" ry="{_fmt(r_ry * 0.66)}" '
            f'fill="{PALETTE["cloud_parchment"]}" opacity="{_fmt(r_op * 0.88)}"/>'
        )
    parts.append("</g>")
    parts.append("</g>")

    # ------------------------------------------------------------------
    # TIER 1B: Cloud-Break Sunbeams Piercing Down Through Apertures
    # ------------------------------------------------------------------
    if include_sunbeams:
        parts.append(f'<g id="{u}_cloud_break_sunbeams">')
        beam_ang = math.radians(56.0 if vw != "side" else 42.0)
        bdx = math.cos(beam_ang) * dir_sign
        bdy = math.sin(beam_ang)
        bpx = -bdy
        bpy = bdx
        for ap_i, (ax, ay, arx, ary) in enumerate(apertures):
            # 2-3 slanting volumetric sunbeam shafts passing right through the cloud break
            n_sh = 3 if ap_i == 0 else 2
            for si in range(n_sh):
                off = (si - (n_sh - 1) * 0.5) * arx * 0.44
                shimmer = 0.62 + 0.32 * math.sin(p * math.tau + ap_i * 1.7 + si * 1.3)
                sx_top = ax + off - bdx * h * 0.62
                sy_top = ay - bdy * h * 0.62
                sx_bot = ax + off + bdx * h * 0.24
                sy_bot = ay + bdy * h * 0.24
                hw_top = (16.0 + 10.0 * _det_rand(ap_i * 31 + si * 7)) * unit
                hw_bot = (42.0 + 22.0 * _det_rand(ap_i * 37 + si * 11)) * unit

                x1, y1 = sx_top + bpx * hw_top, sy_top + bpy * hw_top
                x2, y2 = sx_top - bpx * hw_top, sy_top - bpy * hw_top
                x3, y3 = sx_bot - bpx * hw_bot, sy_bot - bpy * hw_bot
                x4, y4 = sx_bot + bpx * hw_bot, sy_bot + bpy * hw_bot
                parts.append(
                    f'<polygon points="{_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)} {_fmt(x3)},{_fmt(y3)} {_fmt(x4)},{_fmt(y4)}" '
                    f'fill="url(#{u}_cb_ray)" opacity="{_fmt(shimmer * 0.85)}"/>'
                )
                # Bright inner golden core shaft
                ct, cb = hw_top * 0.36, hw_bot * 0.30
                cx1, cy1 = sx_top + bpx * ct, sy_top + bpy * ct
                cx2, cy2 = sx_top - bpx * ct, sy_top - bpy * ct
                cx3, cy3 = sx_bot - bpx * cb, sy_bot - bpy * cb
                cx4, cy4 = sx_bot + bpx * cb, sy_bot + bpy * cb
                parts.append(
                    f'<polygon points="{_fmt(cx1)},{_fmt(cy1)} {_fmt(cx2)},{_fmt(cy2)} {_fmt(cx3)},{_fmt(cy3)} {_fmt(cx4)},{_fmt(cy4)}" '
                    f'fill="url(#{u}_cb_core)" opacity="{_fmt(shimmer * 0.80)}"/>'
                )
        # Delicate sunlit golden dust motes dancing inside the cloud-break sunbeams
        for m in range(18):
            mx = ((_det_rand(m * 41 + 9) * w) + math.sin(p * math.tau + m) * 16.0 * unit) % w
            my = ((_det_rand(m * 59 + 13) - p * 0.18) % 1.0) * h
            mr = (1.8 + 2.6 * _det_rand(m * 17 + 5)) * unit
            tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(p * math.tau * 2.0 + m * 1.5))
            parts.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                f'fill="{PALETTE["mote_ivory"] if m % 2 == 0 else PALETTE["mote_gold"]}" opacity="{_fmt(tw * 0.78)}"/>'
            )
        parts.append("</g>")

    # ------------------------------------------------------------------
    # TIER 2: Mid-Altitude Drifting Ghibli Cloud Islands + Soft Sepia Shadows (2x)
    # ------------------------------------------------------------------
    parts.append(f'<g id="{u}_tier2_mid_islands">')
    n_islands = max(5, int(round(6 * dens)))
    isl_step = tile_w / n_islands
    # Shadow offset scales with altitude so height separation reads immediately
    shd_dx = 26.0 * alt * unit * dir_sign
    shd_dy = 24.0 * alt * unit

    for rep in (-1, 0, 1):
        rep_off = rep * tile_w + shift_mid
        for i in range(n_islands):
            i_seed = i * 67 + 23
            ix = (i + 0.45) * isl_step + rep_off
            if ix < -w * 0.35 or ix > w * 1.35:
                continue
            # Distribute mid-altitude islands across upper, mid-flank, and lower-flank lanes
            y_lanes = (0.17, 0.76, 0.34, 0.84, 0.24, 0.68)
            iy = h * y_lanes[i % len(y_lanes)] + (_det_rand(i_seed + 5) - 0.5) * h * 0.10
            iy += math.sin(p * math.tau + i * 1.3) * 6.0 * unit
            irx = (82.0 + 54.0 * _det_rand(i_seed + 9)) * unit
            iry = (58.0 + 36.0 * _det_rand(i_seed + 13)) * unit
            parts.append(
                _render_birdseye_cloud_island(
                    cx=ix,
                    cy=iy,
                    rx=irx,
                    ry=iry,
                    seed=i_seed,
                    shadow_dx=shd_dx,
                    shadow_dy=shd_dy,
                    unit=unit,
                    uid=f"{u}_t2_{rep + 1}_{i}",
                    sil_opacity=0.76,
                    cast_shadow=True,
                )
            )
    parts.append("</g>")

    # ------------------------------------------------------------------
    # TIER 3: High-Altitude Subtle Translucent Foreground Cloud-Wisps (4x)
    # ------------------------------------------------------------------
    if include_foreground_wisps:
        parts.append(_render_birdseye_fg_wisps(w, h, p, spd, dir_sign, dens, unit, u))

    parts.append("</g>")
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 2. Volumetric Divine God-Ray Shafts (Sunbeams + Dust Motes + Soft Gold Incense)
# ---------------------------------------------------------------------------

def render_divine_god_rays_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    view: str = "3/4",
    origin_x: Optional[float] = None,
    origin_y: Optional[float] = None,
    ray_count: int = 7,
    mote_count: int = 28,
    incense_wisps: bool = True,
    intensity: float = 1.0,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render volumetric divine god-ray shafts with floating golden dust motes
    and delicate translucent warm-gold curling temple incense wisps.

    Adapts beam geometry to camera angle:
      - `"front"`: Centered celestial radial fan descending from overhead Swarga.
      - `"3/4"`: Dramatic diagonal volumetric sunbeams streaming from upper-left.
      - `"side"`: Sweeping oblique/horizontal golden rays across the sanctum.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    n_rays = 0 if _safe_int(ray_count, 7, lo=0, hi=16) == 0 else _safe_int(ray_count, 7, lo=2, hi=16)
    n_motes = _safe_int(mote_count, 28, lo=0, hi=80)
    inten = _safe_float(intensity, 1.0, lo=0.15, hi=1.6)
    sc = _safe_float(scale, 1.0, lo=0.4, hi=2.5)
    u = _make_uid(uid, "dgr")
    unit = min(w, h) / 720.0 * sc

    if origin_x is not None and math.isfinite(_safe_float(origin_x, float("nan"))):
        ox = _safe_float(origin_x, w * 0.5)
    else:
        ox = w * (0.50 if vw == "front" else (0.18 if vw == "3/4" else 0.08))

    if origin_y is not None and math.isfinite(_safe_float(origin_y, float("nan"))):
        oy = _safe_float(origin_y, -h * 0.12)
    else:
        oy = -h * 0.14 if vw in ("front", "3/4") else h * 0.12

    parts: List[str] = [
        f'<g id="{u}_god_rays">',
        "<defs>",
        f'<linearGradient id="{u}_ray_outer" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="{_fmt(min(0.60, 0.44 * inten))}"/>',
        f'  <stop offset="45%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="{_fmt(min(0.36, 0.25 * inten))}"/>',
        f'  <stop offset="80%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="{_fmt(min(0.18, 0.12 * inten))}"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_amber"]}" stop-opacity="0"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_ray_core" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="{_fmt(min(0.74, 0.56 * inten))}"/>',
        f'  <stop offset="55%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="{_fmt(min(0.32, 0.22 * inten))}"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="0"/>',
        "</linearGradient>",
        f'<radialGradient id="{u}_sun_bloom" cx="50%" cy="50%" r="50%">',
        f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}" stop-opacity="{_fmt(min(0.76, 0.62 * inten))}"/>',
        f'  <stop offset="48%" stop-color="{PALETTE["ray_gold"]}" stop-opacity="{_fmt(min(0.34, 0.26 * inten))}"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["ray_saffron"]}" stop-opacity="0"/>',
        "</radialGradient>",
        # v72.0.0: Delicate translucent curling warm-amber/parchment sandalwood incense gradients
        f'<linearGradient id="{u}_inc_outer" x1="0%" y1="100%" x2="0%" y2="0%">',
        f'  <stop offset="0%" stop-color="{PALETTE["incense_amber_wisp"]}" stop-opacity="0"/>',
        f'  <stop offset="16%" stop-color="{PALETTE["incense_amber_wisp"]}" stop-opacity="0.24"/>',
        f'  <stop offset="52%" stop-color="{PALETTE["incense_wisp"]}" stop-opacity="0.18"/>',
        f'  <stop offset="84%" stop-color="{PALETTE["incense_core"]}" stop-opacity="0.08"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["cloud_parchment"]}" stop-opacity="0"/>',
        "</linearGradient>",
        f'<linearGradient id="{u}_inc_inner" x1="0%" y1="100%" x2="0%" y2="0%">',
        f'  <stop offset="0%" stop-color="{PALETTE["incense_amber_wisp"]}" stop-opacity="0"/>',
        f'  <stop offset="18%" stop-color="{PALETTE["incense_wisp"]}" stop-opacity="0.42"/>',
        f'  <stop offset="56%" stop-color="{PALETTE["incense_core"]}" stop-opacity="0.34"/>',
        f'  <stop offset="86%" stop-color="{PALETTE["cloud_parchment"]}" stop-opacity="0.15"/>',
        f'  <stop offset="100%" stop-color="{PALETTE["cloud_parchment"]}" stop-opacity="0"/>',
        "</linearGradient>",
        "</defs>",
    ]

    if n_rays > 0:
        halo_r = max(w, h) * 0.34
        parts.append(
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(max(0.0, oy + h * 0.10))}" r="{_fmt(halo_r)}" '
            f'fill="url(#{u}_sun_bloom)"/>'
        )

    beam_len = math.hypot(w, h) * 1.18
    parts.append(f'<g id="{u}_shafts">')
    for i in range(n_rays):
        frac = i / max(1, n_rays - 1)
        if vw == "front":
            base_deg = 52.0 + frac * 76.0
        elif vw == "side":
            base_deg = 12.0 + frac * 44.0
        else:
            base_deg = 28.0 + frac * 52.0

        sway = math.sin(p * math.tau + i * 1.15) * 2.2
        ang = math.radians(base_deg + sway)
        shimmer = 0.68 + 0.32 * math.sin(p * math.tau + i * 1.7)
        half_top = (14.0 + _det_rand(i * 11 + 2) * 18.0) * unit
        half_bot = (62.0 + _det_rand(i * 17 + 9) * 56.0) * unit

        dx = math.cos(ang)
        dy = math.sin(ang)
        px = -dy
        py = dx
        ex = ox + dx * beam_len
        ey = oy + dy * beam_len

        x1, y1 = ox + px * half_top, oy + py * half_top
        x2, y2 = ox - px * half_top, oy - py * half_top
        x3, y3 = ex - px * half_bot, ey - py * half_bot
        x4, y4 = ex + px * half_bot, ey + py * half_bot
        parts.append(
            f'<polygon points="{_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)} {_fmt(x3)},{_fmt(y3)} {_fmt(x4)},{_fmt(y4)}" '
            f'fill="url(#{u}_ray_outer)" opacity="{_fmt(shimmer)}"/>'
        )

        ct = half_top * 0.34
        cb = half_bot * 0.28
        cx1, cy1 = ox + px * ct, oy + py * ct
        cx2, cy2 = ox - px * ct, oy - py * ct
        cx3, cy3 = ex - px * cb, ey - py * cb
        cx4, cy4 = ex + px * cb, ey + py * cb
        parts.append(
            f'<polygon points="{_fmt(cx1)},{_fmt(cy1)} {_fmt(cx2)},{_fmt(cy2)} {_fmt(cx3)},{_fmt(cy3)} {_fmt(cx4)},{_fmt(cy4)}" '
            f'fill="url(#{u}_ray_core)" opacity="{_fmt(shimmer * 0.90)}"/>'
        )
    parts.append("</g>")

    # Floating sunlit golden dust motes & 4-point kirakira glints
    if n_motes > 0:
        parts.append(f'<g id="{u}_motes">')
        for m in range(n_motes):
            seed_x = _det_rand(m * 37 + 5)
            seed_y = _det_rand(m * 53 + 13)
            mx = (seed_x * w + math.sin(p * math.tau + m * 0.9) * 24.0 * unit) % w
            my = ((seed_y - p * 0.28) % 1.0) * h
            mr = (2.0 + _det_rand(m * 19 + 3) * 4.2) * unit
            twinkle = 0.44 + 0.56 * (0.5 + 0.5 * math.sin(p * math.tau * 2.0 + m * 1.4))
            col = PALETTE["mote_ivory"] if m % 3 == 0 else PALETTE["mote_gold"]
            parts.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr * 2.2)}" '
                f'fill="{PALETTE["ray_saffron"]}" opacity="{_fmt(twinkle * 0.26)}"/>'
            )
            parts.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                f'fill="{col}" opacity="{_fmt(twinkle * 0.92)}"/>'
            )
            if m % 5 == 0:
                gl = mr * 3.2
                parts.append(
                    f'<path d="M {_fmt(mx - gl)} {_fmt(my)} L {_fmt(mx + gl)} {_fmt(my)} '
                    f'M {_fmt(mx)} {_fmt(my - gl)} L {_fmt(mx)} {_fmt(my + gl)}" '
                    f'stroke="{PALETTE["ray_ivory"]}" stroke-width="{_fmt(1.3 * unit)}" '
                    f'stroke-linecap="round" opacity="{_fmt(twinkle * 0.88)}"/>'
                )
        parts.append("</g>")

    # v72.0.0 Refined Sandalwood Incense Wisps: Delicate, translucent curling
    # warm-amber/parchment wisps rising gently along the left/right edges so
    # foreground clouds and the deity silhouette stay 100% luminous & unobstructed.
    if incense_wisps:
        parts.append(f'<g id="{u}_incense">')
        anchors = (
            [(w * 0.042, h * 0.965, 1.0), (w * 0.958, h * 0.965, -1.0)]
            if vw != "side"
            else [(w * 0.048, h * 0.965, 1.0), (w * 0.952, h * 0.965, -1.0)]
        )
        for idx_a, (ix, iy, side_dir) in enumerate(anchors):
            for ribbon in range(2):
                pts: List[Tuple[float, float]] = []
                seg_n = 14
                ribbon_h = h * (0.44 if ribbon == 0 else 0.33)
                phase_off = idx_a * 1.7 + ribbon * 2.55
                for s in range(seg_n):
                    t = s / (seg_n - 1)
                    # Graceful S-curve sandalwood drift widening gently as smoke curls upward
                    wave_main = math.sin(t * math.pi * 2.6 - p * math.tau + phase_off)
                    wave_curl = 0.42 * math.cos(t * math.pi * 4.4 - p * math.tau + phase_off * 1.2)
                    amp = (4.5 + 21.0 * (t ** 1.15)) * unit
                    drift = side_dir * (t ** 1.45) * (14.0 if ribbon == 0 else 8.0) * unit
                    px = ix + (wave_main + wave_curl) * amp + drift
                    # Keep wisps strictly within the outer 12% margin away from deity silhouette
                    if side_dir > 0:
                        px = max(w * 0.015, min(w * 0.115, px))
                    else:
                        px = max(w * 0.885, min(w * 0.985, px))
                    py = iy - t * ribbon_h
                    pts.append((px, py))
                d_cmds = [f"M {_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
                for k in range(1, len(pts) - 1):
                    mx_c = (pts[k][0] + pts[k + 1][0]) * 0.5
                    my_c = (pts[k][1] + pts[k + 1][1]) * 0.5
                    d_cmds.append(f"Q {_fmt(pts[k][0])} {_fmt(pts[k][1])} {_fmt(mx_c)} {_fmt(my_c)}")
                d_cmds.append(f"L {_fmt(pts[-1][0])} {_fmt(pts[-1][1])}")
                path_d = " ".join(d_cmds)

                # Soft translucent warm-amber sandalwood mist veil
                parts.append(
                    f'<path d="{path_d}" fill="none" stroke="url(#{u}_inc_outer)" '
                    f'stroke-width="{_fmt((9.2 - ribbon * 2.4) * unit)}" '
                    f'stroke-linecap="round"/>'
                )
                # Delicate curling parchment-amber inner sandalwood tendril
                parts.append(
                    f'<path d="{path_d}" fill="none" stroke="url(#{u}_inc_inner)" '
                    f'stroke-width="{_fmt((2.1 - ribbon * 0.45) * unit)}" '
                    f'stroke-linecap="round"/>'
                )

                # Graceful curling spiral whorl dissolving at the upper tip
                tx, ty = pts[-2]
                whorl_r = (11.0 + 3.5 * ribbon) * unit
                whorl_d = (
                    f"M {_fmt(tx)} {_fmt(ty)} "
                    f"C {_fmt(tx + side_dir * whorl_r * 1.45)} {_fmt(ty - whorl_r * 0.55)} "
                    f"{_fmt(tx + side_dir * whorl_r * 0.85)} {_fmt(ty - whorl_r * 1.85)} "
                    f"{_fmt(tx - side_dir * whorl_r * 0.55)} {_fmt(ty - whorl_r * 1.45)} "
                    f"C {_fmt(tx - side_dir * whorl_r * 1.15)} {_fmt(ty - whorl_r * 1.05)} "
                    f"{_fmt(tx - side_dir * whorl_r * 0.35)} {_fmt(ty - whorl_r * 0.60)} "
                    f"{_fmt(tx + side_dir * whorl_r * 0.15)} {_fmt(ty - whorl_r * 0.95)}"
                )
                parts.append(
                    f'<path d="{whorl_d}" fill="none" stroke="{PALETTE["incense_wisp"]}" '
                    f'stroke-width="{_fmt(1.8 * unit)}" stroke-linecap="round" opacity="0.34"/>'
                )
                # Soft translucent warm-amber/parchment sandalwood mist puffs along curl
                for frac_idx, puff_op in ((seg_n // 2, 0.14), (seg_n - 4, 0.11)):
                    mx_p, my_p = pts[frac_idx]
                    parts.append(
                        f'<ellipse cx="{_fmt(mx_p)}" cy="{_fmt(my_p)}" '
                        f'rx="{_fmt((11.0 + ribbon * 3.0) * unit)}" ry="{_fmt((6.2 + ribbon * 1.6) * unit)}" '
                        f'fill="{PALETTE["incense_core"]}" opacity="{_fmt(puff_op)}"/>'
                    )
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3. Expressive Shin-chan / Anime Comic Emotes (Zero Cold Cyan, Zero Neon)
# ---------------------------------------------------------------------------

def render_anime_emote_svg(
    emote: str = "shock_lines",
    cx: float = 640.0,
    cy: float = 220.0,
    phase: float = 0.5,
    view: str = "3/4",
    scale: float = 1.0,
    facing: int = 1,
    uid: Optional[str] = None,
) -> str:
    """Render a crisp hand-drawn Shin-chan / anime comic emote overlay positioned
    cleanly beside a character's temple/head.

    Supported emotes:
      - `"shock_lines"`: Jagged vermilion/sepia-ink lightning shock lines & burst ticks.
      - `"sweat_drop"`: Oversized anime teardrop in warm slate-ivory (ZERO cold cyan!).
      - `"anger_vein"`: Classic 4-quadrant throbbing vermilion cross-vein pop.
      - `"divine_sparkle"`: Twinkling warm-gold & ivory 4-point kirakira sparkle cluster.
      - `"realization_bulb_star"`: Glowing warm-parchment epiphany bulb / star-burst.
      - `"gasp_burst"`: Expressive comic radial exclamation wedges & twin shock puffs.
    """
    em = str(emote or "shock_lines").strip().lower()
    if em not in ANIME_EMOTES:
        em = "shock_lines"
    x0 = _safe_float(cx, 640.0)
    y0 = _safe_float(cy, 220.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    sc = _safe_float(scale, 1.0, lo=0.25, hi=3.5)
    dir_sign = -1.0 if _safe_float(facing, 1.0) < 0 else 1.0
    u = _make_uid(uid, f"em_{em[:3]}")

    vw_x_squash = 0.92 if vw == "side" else (0.96 if vw == "3/4" else 1.0)
    pulse = 0.92 + 0.14 * math.sin(p * math.tau * 2.0)
    ink = PALETTE["ink_sepia"]
    sw = 2.6 * sc

    parts: List[str] = [
        f'<g id="{u}_emote" transform="translate({_fmt(x0)}, {_fmt(y0)}) scale({_fmt(vw_x_squash)}, 1)">'
    ]

    if em == "sweat_drop":
        slide_y = (p * 18.0 - 7.0) * sc
        stretch_y = 1.0 + 0.08 * math.sin(p * math.tau)
        parts.extend([
            "<defs>",
            f'<linearGradient id="{u}_sw_grad" x1="22%" y1="12%" x2="82%" y2="92%">',
            f'  <stop offset="0%" stop-color="{PALETTE["sweat_ivory"]}"/>',
            f'  <stop offset="44%" stop-color="{PALETTE["sweat_slate_light"]}"/>',
            f'  <stop offset="82%" stop-color="{PALETTE["sweat_slate_mid"]}"/>',
            f'  <stop offset="100%" stop-color="{PALETTE["sweat_slate_deep"]}"/>',
            "</linearGradient>",
            "</defs>",
            f'<g transform="translate(0, {_fmt(slide_y)}) scale(1, {_fmt(stretch_y)})">',
            f'<path d="M {_fmt(3.0 * sc)} {_fmt(-32.0 * sc)} '
            f'C {_fmt(22.0 * sc)} {_fmt(-6.0 * sc)} {_fmt(24.0 * sc)} {_fmt(22.0 * sc)} {_fmt(3.0 * sc)} {_fmt(26.0 * sc)} '
            f'C {_fmt(-18.0 * sc)} {_fmt(22.0 * sc)} {_fmt(-16.0 * sc)} {_fmt(-6.0 * sc)} {_fmt(3.0 * sc)} {_fmt(-32.0 * sc)} Z" '
            f'fill="{PALETTE["ink_soft_brown"]}" opacity="0.22"/>',
            f'<path d="M 0 {_fmt(-34.0 * sc)} '
            f'C {_fmt(20.0 * sc)} {_fmt(-8.0 * sc)} {_fmt(22.0 * sc)} {_fmt(20.0 * sc)} 0 {_fmt(24.0 * sc)} '
            f'C {_fmt(-22.0 * sc)} {_fmt(20.0 * sc)} {_fmt(-20.0 * sc)} {_fmt(-8.0 * sc)} 0 {_fmt(-34.0 * sc)} Z" '
            f'fill="url(#{u}_sw_grad)" stroke="{ink}" stroke-width="{_fmt(sw * 1.08)}" stroke-linejoin="round"/>',
            f'<path d="M {_fmt(-7.0 * sc)} {_fmt(-10.0 * sc)} '
            f'Q {_fmt(-12.5 * sc)} {_fmt(4.0 * sc)} {_fmt(-5.5 * sc)} {_fmt(13.0 * sc)}" '
            f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="{_fmt(3.4 * sc)}" stroke-linecap="round"/>',
            f'<circle cx="{_fmt(-6.0 * sc)}" cy="{_fmt(-16.0 * sc)}" r="{_fmt(2.6 * sc)}" fill="{PALETTE["cloud_parchment"]}"/>',
            f'<ellipse cx="{_fmt(13.0 * sc * dir_sign)}" cy="{_fmt(-22.0 * sc)}" rx="{_fmt(3.2 * sc)}" ry="{_fmt(4.8 * sc)}" '
            f'fill="{PALETTE["sweat_slate_light"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.7)}"/>',
            "</g>",
        ])

    elif em == "shock_lines":
        jitter = math.sin(p * math.tau * 3.0) * 3.5 * sc
        parts.append(f'<g transform="scale({_fmt(dir_sign)}, 1)">')
        bolt_specs = [
            (-26.0, -34.0, 1.08, PALETTE["vermilion"]),
            (-2.0, -8.0, 1.18, PALETTE["saffron_pop"]),
            (22.0, 18.0, 1.00, PALETTE["vermilion_warm"]),
        ]
        for b_i, (by, bang, blen, bcol) in enumerate(bolt_specs):
            rad_a = math.radians(bang)
            ca, sa = math.cos(rad_a), math.sin(rad_a)
            px, py = -sa, ca
            pts = [
                (0.0, by * sc),
                (ca * 16.0 * sc * blen + px * (6.0 * sc + jitter), by * sc + sa * 16.0 * sc * blen + py * 6.0 * sc),
                (ca * 28.0 * sc * blen - px * 5.0 * sc, by * sc + sa * 28.0 * sc * blen - py * 5.0 * sc),
                (ca * 46.0 * sc * blen + px * (7.0 * sc - jitter), by * sc + sa * 46.0 * sc * blen + py * 7.0 * sc),
            ]
            d_str = " ".join(
                (f"M {_fmt(x)} {_fmt(y)}" if k == 0 else f"L {_fmt(x)} {_fmt(y)}")
                for k, (x, y) in enumerate(pts)
            )
            parts.append(
                f'<path d="{d_str}" fill="none" stroke="{ink}" stroke-width="{_fmt(sw * 2.2)}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<path d="{d_str}" fill="none" stroke="{bcol}" stroke-width="{_fmt(sw * 1.15)}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
        for t_i, (tx, ty, tl) in enumerate([(14.0, -40.0, 11.0), (22.0, 38.0, 10.0), (50.0, -14.0, 8.0)]):
            parts.append(
                f'<line x1="{_fmt(tx * sc)}" y1="{_fmt(ty * sc)}" '
                f'x2="{_fmt((tx + tl) * sc)}" y2="{_fmt((ty + (t_i - 1) * 5.0) * sc)}" '
                f'stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}" stroke-linecap="round"/>'
            )
        parts.append("</g>")

    elif em == "anger_vein":
        throb = 0.92 + 0.16 * (0.5 + 0.5 * math.sin(p * math.tau * 2.0))
        parts.append(f'<g transform="scale({_fmt(throb)})">')
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(28.0 * sc)}" fill="{PALETTE["blush_coral"]}" opacity="0.26"/>'
        )
        for qx, qy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x_a, y_a = qx * 24.0 * sc, qy * 7.5 * sc
            x_c, y_c = qx * 7.5 * sc, qy * 7.5 * sc
            x_b, y_b = qx * 7.5 * sc, qy * 24.0 * sc
            d_arm = f"M {_fmt(x_a)} {_fmt(y_a)} Q {_fmt(x_c)} {_fmt(y_c)} {_fmt(x_b)} {_fmt(y_b)}"
            parts.append(
                f'<path d="{d_arm}" fill="none" stroke="{ink}" stroke-width="{_fmt(sw * 2.6)}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<path d="{d_arm}" fill="none" stroke="{PALETTE["vermilion"]}" stroke-width="{_fmt(sw * 1.45)}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<path d="{d_arm}" fill="none" stroke="{PALETTE["vermilion_warm"]}" stroke-width="{_fmt(sw * 0.52)}" '
                f'stroke-linecap="round" opacity="0.82"/>'
            )
        for ang_d in (45.0, 135.0, 225.0, 315.0):
            ra = math.radians(ang_d)
            r1, r2 = 27.0 * sc, 34.0 * sc
            parts.append(
                f'<line x1="{_fmt(math.cos(ra) * r1)}" y1="{_fmt(math.sin(ra) * r1)}" '
                f'x2="{_fmt(math.cos(ra) * r2)}" y2="{_fmt(math.sin(ra) * r2)}" '
                f'stroke="{PALETTE["crimson_deep"]}" stroke-width="{_fmt(sw * 0.85)}" stroke-linecap="round"/>'
            )
        parts.append("</g>")

    elif em == "divine_sparkle":
        stars = [
            (0.0, 0.0, 28.0, PALETTE["gold_pop"], 0.0),
            (26.0 * dir_sign, -22.0, 15.0, PALETTE["cloud_parchment"], 0.33),
            (-24.0 * dir_sign, 20.0, 13.0, PALETTE["saffron_pop"], 0.66),
            (20.0 * dir_sign, 24.0, 9.5, PALETTE["ray_ivory"], 0.18),
        ]
        for sx, sy, sr, scol, ph_off in stars:
            tw = 0.76 + 0.28 * math.sin((p + ph_off) * math.tau * 2.0)
            r_out = sr * sc * tw
            r_in = r_out * 0.26
            sx_s, sy_s = sx * sc, sy * sc
            parts.append(
                f'<circle cx="{_fmt(sx_s)}" cy="{_fmt(sy_s)}" r="{_fmt(r_out * 0.82)}" '
                f'fill="{PALETTE["bulb_glow"]}" opacity="0.34"/>'
            )
            star_d = (
                f"M {_fmt(sx_s)} {_fmt(sy_s - r_out)} "
                f"Q {_fmt(sx_s + r_in * 0.4)} {_fmt(sy_s - r_in * 0.4)} {_fmt(sx_s + r_out)} {_fmt(sy_s)} "
                f"Q {_fmt(sx_s + r_in * 0.4)} {_fmt(sy_s + r_in * 0.4)} {_fmt(sx_s)} {_fmt(sy_s + r_out)} "
                f"Q {_fmt(sx_s - r_in * 0.4)} {_fmt(sy_s + r_in * 0.4)} {_fmt(sx_s - r_out)} {_fmt(sy_s)} "
                f"Q {_fmt(sx_s - r_in * 0.4)} {_fmt(sy_s - r_in * 0.4)} {_fmt(sx_s)} {_fmt(sy_s - r_out)} Z"
            )
            parts.append(
                f'<path d="{star_d}" fill="{scol}" stroke="{ink}" '
                f'stroke-width="{_fmt(sw * 0.78)}" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<circle cx="{_fmt(sx_s)}" cy="{_fmt(sy_s)}" r="{_fmt(r_out * 0.18)}" '
                f'fill="{PALETTE["ray_ivory"]}"/>'
            )

    elif em == "realization_bulb_star":
        glow_sc = 0.94 + 0.12 * math.sin(p * math.tau * 2.0)
        parts.extend([
            "<defs>",
            f'<radialGradient id="{u}_bulb_g" cx="42%" cy="34%" r="64%">',
            f'  <stop offset="0%" stop-color="{PALETTE["ray_ivory"]}"/>',
            f'  <stop offset="58%" stop-color="{PALETTE["bulb_glow"]}"/>',
            f'  <stop offset="100%" stop-color="{PALETTE["saffron_pop"]}"/>',
            "</radialGradient>",
            "</defs>",
            f'<g transform="scale({_fmt(glow_sc)})">',
            f'<circle cx="0" cy="{_fmt(-6.0 * sc)}" r="{_fmt(38.0 * sc)}" '
            f'fill="{PALETTE["gold_pop"]}" opacity="0.28"/>',
        ])
        for r_i in range(8):
            ang = math.radians(-165.0 + r_i * 30.0)
            r1 = 26.0 * sc
            r2 = (38.0 + (4.0 if r_i % 2 == 0 else 0.0)) * sc
            parts.append(
                f'<line x1="{_fmt(math.cos(ang) * r1)}" y1="{_fmt(-6.0 * sc + math.sin(ang) * r1)}" '
                f'x2="{_fmt(math.cos(ang) * r2)}" y2="{_fmt(-6.0 * sc + math.sin(ang) * r2)}" '
                f'stroke="{PALETTE["saffron_pop"]}" stroke-width="{_fmt(sw * 1.1)}" stroke-linecap="round"/>'
            )
        parts.append(
            f'<path d="M {_fmt(-10.0 * sc)} {_fmt(12.0 * sc)} '
            f'C {_fmt(-23.0 * sc)} {_fmt(4.0 * sc)} {_fmt(-24.0 * sc)} {_fmt(-24.0 * sc)} 0 {_fmt(-27.0 * sc)} '
            f'C {_fmt(24.0 * sc)} {_fmt(-24.0 * sc)} {_fmt(23.0 * sc)} {_fmt(4.0 * sc)} {_fmt(10.0 * sc)} {_fmt(12.0 * sc)} Z" '
            f'fill="url(#{u}_bulb_g)" stroke="{ink}" stroke-width="{_fmt(sw * 1.05)}" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(-4.5 * sc)} {_fmt(10.0 * sc)} L {_fmt(-5.5 * sc)} {_fmt(-4.0 * sc)} '
            f'L 0 {_fmt(-12.0 * sc)} L {_fmt(5.5 * sc)} {_fmt(-4.0 * sc)} L {_fmt(4.5 * sc)} {_fmt(10.0 * sc)}" '
            f'fill="none" stroke="{PALETTE["vermilion_warm"]}" stroke-width="{_fmt(sw * 0.85)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<rect x="{_fmt(-9.0 * sc)}" y="{_fmt(12.0 * sc)}" width="{_fmt(18.0 * sc)}" height="{_fmt(10.0 * sc)}" '
            f'rx="{_fmt(3.5 * sc)}" fill="{PALETTE["bronze_censer"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.9)}"/>'
        )
        parts.append(
            f'<line x1="{_fmt(-7.5 * sc)}" y1="{_fmt(17.0 * sc)}" x2="{_fmt(7.5 * sc)}" y2="{_fmt(17.0 * sc)}" '
            f'stroke="{ink}" stroke-width="{_fmt(sw * 0.65)}"/>'
        )
        parts.append("</g>")

    else:
        parts.append(f'<g transform="scale({_fmt(pulse * dir_sign)}, {_fmt(pulse)})">')
        wedge_angles = (-62.0, -36.0, -12.0, 14.0, 40.0, 66.0)
        for w_i, wang in enumerate(wedge_angles):
            ra = math.radians(wang)
            ca, sa = math.cos(ra), math.sin(ra)
            px, py = -sa, ca
            r_in = 12.0 * sc
            r_out = (36.0 + (8.0 if w_i % 2 == 0 else 0.0)) * sc
            hw_out = (4.8 if w_i % 2 == 0 else 3.4) * sc
            col = PALETTE["vermilion"] if w_i % 2 == 0 else PALETTE["gold_pop"]
            p1 = (ca * r_in, sa * r_in)
            p2 = (ca * r_out + px * hw_out, sa * r_out + py * hw_out)
            p3 = (ca * r_out - px * hw_out, sa * r_out - py * hw_out)
            parts.append(
                f'<polygon points="{_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])}" '
                f'fill="{col}" stroke="{ink}" stroke-width="{_fmt(sw * 0.78)}" stroke-linejoin="round"/>'
            )
        for px_o, py_o, pr_o in ((20.0, -24.0, 6.2), (24.0, 22.0, 5.4)):
            parts.append(
                f'<circle cx="{_fmt(px_o * sc)}" cy="{_fmt(py_o * sc)}" r="{_fmt(pr_o * sc)}" '
                f'fill="{PALETTE["cloud_parchment"]}" stroke="{ink}" stroke-width="{_fmt(sw * 0.72)}"/>'
            )
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Optional Canon Character Placement Helper
# ---------------------------------------------------------------------------

def _render_canon_figure_svg(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    cx_frac: float,
    gy_frac: float,
    fig_scale_base: float,
    em: str,
    uid: str,
) -> str:
    """Resolve and place a kit canon deity/hero cleanly without hard-failing."""
    if not canon or str(canon).strip().lower() in ("none", "off", "empty"):
        return ""
    name = str(canon).strip().lower()
    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_gods", "myth_devi", "myth_cast", "myth_indra", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, name, None)
            if callable(fn):
                builder = fn
                break
        except Exception:
            continue
    if builder is None:
        return ""

    sc = h / 720.0
    cx = w * cx_frac
    gy = h * gy_frac
    fig_scale = fig_scale_base * sc

    try:
        fig = builder(uid=f"{uid}_fig", em=em, view=view, facing=1)
        if hasattr(fig, "place") and hasattr(fig, "svg"):
            return fig.place(cx, gy, fig_scale).svg()
    except Exception:
        try:
            fig = builder(uid=f"{uid}_fig", view=view)
            if hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig.place(cx, gy, fig_scale).svg()
        except Exception:
            return ""
    return ""


def _resolve_head_temple_bbox(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    cx_frac: float,
    gy_frac: float,
    fig_scale_base: float,
) -> Tuple[float, float, float, float]:
    """Return `(head_cx, head_cy, head_half_w, head_half_h)` in screen pixels
    for the placed canon figure's actual head/temple bounding box."""
    unit = min(w, h) / 720.0
    sc = h / 720.0
    cx = w * cx_frac
    gy = h * gy_frac
    fig_scale = fig_scale_base * sc
    default_box = (cx, gy, 44.0 * unit, 52.0 * unit)

    if not canon or str(canon).strip().lower() in ("none", "off", "empty"):
        return default_box
    name = str(canon).strip().lower()
    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_gods", "myth_devi", "myth_cast", "myth_indra", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, name, None)
            if callable(fn):
                builder = fn
                break
        except Exception:
            continue
    if builder is None:
        return default_box

    try:
        fig = builder(uid="hb_probe", em="surprised", view=view, facing=1)
        if hasattr(fig, "place"):
            fig = fig.place(cx, gy, fig_scale)
        if hasattr(fig, "_head_metrics_side"):
            hm = fig._head_metrics_side()
            top_y = gy + (_safe_float(hm.get("top_y", 598.0), 598.0) - 745.0) * fig_scale
            chin_y = gy + (_safe_float(hm.get("chin_y", 892.0), 892.0) - 745.0) * fig_scale
            occ_x = cx + (_safe_float(hm.get("occ_x", 420.0), 420.0) - 540.0) * fig_scale
            fore_x = cx + (_safe_float(hm.get("fore_x", 627.0), 627.0) - 540.0) * fig_scale
            nose_x = cx + (_safe_float(hm.get("nose_x", 660.0), 660.0) - 540.0) * fig_scale
            head_cy = (top_y + chin_y) * 0.5
            head_half_h = max(24.0 * unit, (chin_y - top_y) * 0.5)
            if view == "front":
                head_cx = cx
                head_half_w = max(28.0 * unit, abs(cx - occ_x) * 1.04)
            elif view == "side":
                right_edge = max(fore_x, nose_x - 4.0 * unit)
                head_cx = (occ_x + right_edge) * 0.5
                head_half_w = max(28.0 * unit, (right_edge - occ_x) * 0.52)
            else:
                right_edge = fore_x + 12.0 * unit
                head_cx = (occ_x + right_edge) * 0.5
                head_half_w = max(28.0 * unit, (right_edge - occ_x) * 0.52)
            return (head_cx, head_cy, head_half_w, head_half_h)
    except Exception:
        pass
    return default_box


# ---------------------------------------------------------------------------
# 4. Unified Standalone Showcase Builder
# ---------------------------------------------------------------------------

def ghibli_clouds_emotes_frame(
    preset: str = "swarga_cloud_burst",
    canon: str = "krishna",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG frame for Ghibli clouds,
    3-tier aerial parallax cloud sea, volumetric smoke blooms, divine god-rays,
    and anime comic emotes.

    Supported presets:
      - `"swarga_cloud_burst"`: Heavenly Swarga sky with multi-tiered Ghibli
        cumulus banks, parting Garuda cloud-burst, and golden rim rays.
      - `"darshan_god_rays"`: Volumetric saffron-gold & ivory sunbeam shafts,
        floating golden dust motes, and softened translucent warm-gold incense curls.
      - `"comic_shock_emote"`: Expressive Shin-chan comic emote ensemble
        tightened cleanly beside the character's temple/head.
      - `"heroic_smoke_bloom"`: Dramatic heroic landing with billowing
        cel-shaded parchment/apricot/terracotta smoke blooms around the feet.
      - `"aerial_cloud_sea"`: Pushpaka-style 3-tier scrolling parallax cloud sea
        (distant sunlit ridges, mid billowing apricot-ivory banks, volumetric
        aerial sunbeams, and fast foreground speed-passing cloud wisps).
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    bg_hex = _safe_hex(bg, PALETTE["parchment_bg"])
    pr = str(preset or "swarga_cloud_burst").strip().lower()
    if pr not in PRESETS:
        pr = "swarga_cloud_burst"
    u = _make_uid(uid, "gce")
    unit = min(w, h) / 720.0

    if pr == "birdseye_cloud_sea":
        sky_top = PALETTE["birdseye_ocean_deep"]
        sky_mid = PALETTE["birdseye_ocean_mid"]
        sky_bot = PALETTE["birdseye_ocean_shallow"]
    elif pr == "aerial_cloud_sea":
        sky_top = PALETTE["sky_aerial_top"]
        sky_mid = PALETTE["sky_aerial_mid"]
        sky_bot = PALETTE["sky_aerial_horizon"]
    elif pr == "swarga_cloud_burst":
        sky_top = PALETTE["sky_swarga_top"]
        sky_mid = PALETTE["sky_swarga_mid"]
        sky_bot = PALETTE["sky_swarga_horizon"]
    elif pr == "darshan_god_rays":
        sky_top = PALETTE["sky_darshan_top"]
        sky_mid = PALETTE["sky_darshan_mid"]
        sky_bot = PALETTE["sky_darshan_low"]
    elif pr == "heroic_smoke_bloom":
        sky_top = PALETTE["sky_heroic_top"]
        sky_mid = PALETTE["sky_heroic_mid"]
        sky_bot = PALETTE["sky_heroic_low"]
    else:
        sky_top = PALETTE["sky_swarga_horizon"]
        sky_mid = bg_hex
        sky_bot = PALETTE["parchment_aged"]

    layers: List[str] = []

    if pr == "birdseye_cloud_sea":
        # v54.0.0: 3-tier overhead bird's-eye Ghibli cloud sea + cloud-break sunbeams
        t_style = "valley" if vw == "front" else "ocean"
        be_back = render_birdseye_cloud_sea_svg(
            width=w_int,
            height=h_int,
            phase=p,
            view=vw,
            altitude=1.0,
            scroll_speed=1.0,
            direction=1,
            terrain_style=t_style,
            include_sunbeams=True,
            include_foreground_wisps=False,
            aperture_count=2,
            density=1.0,
            opacity=1.0,
            uid=f"{u}_bcs_bk",
        )
        hover_y = 0.34 + 0.020 * math.sin(p * math.tau)
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.46)
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, hover_y, 0.28, "joy", u)
        be_fg = _render_birdseye_fg_wisps(w, h, p, 1.0, 1.0, 1.0, unit, f"{u}_bcs_fg")
        layers.extend([be_back, fig_svg, be_fg])

    elif pr == "aerial_cloud_sea":
        # Pushpaka-style 3-tier parallax cloud sea: far ridges + rays + mid banks behind hero,
        # fast foreground speed-passing wisps sweeping cleanly in front!
        sea_back = render_aerial_cloud_sea_svg(
            width=w_int,
            height=h_int,
            phase=p,
            view=vw,
            horizon_y_frac=0.52,
            scroll_speed=1.0,
            direction=1,
            include_sun_rays=True,
            include_foreground_wisps=False,
            density=1.0,
            opacity=1.0,
            uid=f"{u}_acs_bk",
        )
        hover_y = 0.28 + 0.022 * math.sin(p * math.tau)
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.44)
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, hover_y, 0.35, "joy", u)

        # Foreground tier-3 fast speed-passing cloud wisps in front of the figure
        fg_wisps_only_parts: List[str] = [f'<g id="{u}_acs_fg">']
        tile_w = w * 1.20
        shift_fg = ((p * 4.0) % 1.0) * tile_w * (-1.0)
        n_wisps = 7
        wisp_step = tile_w / n_wisps
        fg_wisps_only_parts.extend([
            "<defs>",
            f'<linearGradient id="{u}_fgw_g" x1="0%" y1="0%" x2="100%" y2="0%">',
            f'  <stop offset="0%" stop-color="{PALETTE["aerial_wisp_light"]}" stop-opacity="0"/>',
            f'  <stop offset="28%" stop-color="{PALETTE["aerial_wisp_light"]}" stop-opacity="0.78"/>',
            f'  <stop offset="74%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0.68"/>',
            f'  <stop offset="100%" stop-color="{PALETTE["aerial_wisp_rim"]}" stop-opacity="0"/>',
            "</linearGradient>",
            "</defs>",
        ])
        for rep in (-1, 0, 1):
            rep_off = rep * tile_w + shift_fg
            for wi in range(n_wisps):
                wx = (wi + 0.35) * wisp_step + rep_off
                if wx < -w * 0.38 or wx > w * 1.38:
                    continue
                w_seed = wi * 73 + 29
                is_upper = (wi % 4 == 3)
                if is_upper:
                    wy = h * (0.09 + 0.09 * _det_rand(w_seed + 3))
                    w_len = (130.0 + 95.0 * _det_rand(w_seed + 7)) * unit
                    w_h = (12.0 + 8.0 * _det_rand(w_seed + 11)) * unit
                    w_op = 0.44
                else:
                    wy = h * (0.82 + 0.14 * _det_rand(w_seed + 5))
                    w_len = (185.0 + 135.0 * _det_rand(w_seed + 9)) * unit
                    w_h = (22.0 + 16.0 * _det_rand(w_seed + 13)) * unit
                    w_op = 0.72
                x_l = wx - w_len * 0.5
                x_r = wx + w_len * 0.5
                wisp_d = (
                    f"M {_fmt(x_l)} {_fmt(wy)} "
                    f"Q {_fmt(wx - w_len * 0.16)} {_fmt(wy - w_h * 1.05)} {_fmt(wx + w_len * 0.18)} {_fmt(wy - w_h * 0.42)} "
                    f"Q {_fmt(wx + w_len * 0.38)} {_fmt(wy - w_h * 0.12)} {_fmt(x_r)} {_fmt(wy + w_h * 0.08)} "
                    f"Q {_fmt(wx + w_len * 0.12)} {_fmt(wy + w_h * 0.52)} {_fmt(wx - w_len * 0.22)} {_fmt(wy + w_h * 0.36)} "
                    f"Q {_fmt(x_l + w_len * 0.12)} {_fmt(wy + w_h * 0.18)} {_fmt(x_l)} {_fmt(wy)} Z"
                )
                fg_wisps_only_parts.append(
                    f'<path d="{wisp_d}" fill="url(#{u}_fgw_g)" opacity="{_fmt(w_op)}"/>'
                )
                fg_wisps_only_parts.append(
                    f'<path d="M {_fmt(wx - w_len * 0.62)} {_fmt(wy + w_h * 0.26)} '
                    f'Q {_fmt(wx)} {_fmt(wy + w_h * 0.08)} {_fmt(wx + w_len * 0.52)} {_fmt(wy + w_h * 0.26)}" '
                    f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="{_fmt(2.0 * unit)}" '
                    f'stroke-linecap="round" opacity="{_fmt(w_op * 0.80)}"/>'
                )
        fg_wisps_only_parts.append("</g>")
        layers.extend([sea_back, fig_svg, "".join(fg_wisps_only_parts)])

    elif pr == "swarga_cloud_burst":
        bg_clouds = render_ghibli_cloud_bloom_svg(
            cx=w * 0.50, cy=h * 0.80, radius=w * 0.34, phase=p, view=vw,
            style="swarga_cloud", puff_count=11, scale=1.05, opacity=0.92, uid=f"{u}_sw_bg"
        )
        burst_clouds = render_ghibli_cloud_bloom_svg(
            cx=w * 0.50, cy=h * 0.50, radius=w * 0.24, phase=(p + 0.15) % 1.0, view=vw,
            style="garuda_burst", puff_count=8, scale=0.96, opacity=0.96, uid=f"{u}_sw_burst"
        )
        hover_y = 0.33 + 0.022 * math.sin(p * math.tau)
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.45)
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, hover_y, 0.37, "joy", u)
        soft_rays = render_divine_god_rays_svg(
            width=w_int, height=h_int, phase=p, view=vw,
            ray_count=5, mote_count=18, incense_wisps=False, intensity=0.62, scale=1.0, uid=f"{u}_sw_rays"
        )
        layers.extend([bg_clouds, burst_clouds, fig_svg, soft_rays])

    elif pr == "darshan_god_rays":
        mist_left = render_ghibli_cloud_bloom_svg(
            cx=w * 0.16, cy=h * 0.79, radius=w * 0.18, phase=p, view=vw,
            style="swarga_cloud", puff_count=7, scale=0.85, opacity=0.80, uid=f"{u}_dr_cl"
        )
        mist_right = render_ghibli_cloud_bloom_svg(
            cx=w * 0.84, cy=h * 0.80, radius=w * 0.18, phase=(p + 0.4) % 1.0, view=vw,
            style="swarga_cloud", puff_count=7, scale=0.85, opacity=0.80, facing=-1, uid=f"{u}_dr_cr"
        )
        floor_y = h * 0.86
        floor_svg = (
            f'<rect x="0" y="{_fmt(floor_y)}" width="{_fmt(w)}" height="{_fmt(h - floor_y)}" '
            f'fill="{PALETTE["ground_ochre"]}" stroke="{PALETTE["ink_umber"]}" stroke-width="{_fmt(2.0 * unit)}"/>'
        )
        # Back-layer radiant Darshan shafts behind deity so face stays crisp and luminous
        back_rays = render_divine_god_rays_svg(
            width=w_int, height=h_int, phase=p, view=vw,
            ray_count=8, mote_count=14, incense_wisps=False, intensity=0.95, scale=1.0, uid=f"{u}_dr_br"
        )
        cx_f = 0.50 if vw == "front" else (0.50 if vw == "3/4" else 0.46)
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.34, 0.38, "serene", u)
        # Soft translucent foreground golden motes + delicate edge sandalwood incense wisps
        # (ray_count=0 in foreground so Rama's face & silhouette stay 100% luminous and unobstructed)
        fg_rays = render_divine_god_rays_svg(
            width=w_int, height=h_int, phase=(p + 0.12) % 1.0, view=vw,
            ray_count=0, mote_count=22, incense_wisps=True, intensity=0.42, scale=1.0, uid=f"{u}_dr_fr"
        )
        layers.extend([mist_left, mist_right, floor_svg, back_rays, fig_svg, fg_rays])

    elif pr == "comic_shock_emote":
        soft_cloud = render_ghibli_cloud_bloom_svg(
            cx=w * 0.50, cy=h * 0.86, radius=w * 0.30, phase=p, view=vw,
            style="swarga_cloud", puff_count=8, scale=0.88, opacity=0.62, uid=f"{u}_ce_cl"
        )
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.46)
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.42, 0.36, "surprised", u)
        # v72.0.0: Anchor all 6 Shin-chan comic emotes tightly and expressively around
        # the character's actual head/temple bounding box with clean breathing margin
        # and zero viewport border clipping.
        head_cx, head_cy, head_hw, head_hh = _resolve_head_temple_bbox(
            canon, vw, w, h, cx_f, 0.42, 0.36
        )
        temple_l = head_cx - head_hw
        temple_r = head_cx + head_hw
        crown_y = head_cy - head_hh
        brow_y = head_cy - head_hh * 0.30
        emote_layout = [
            ("shock_lines",           temple_l - 18.0 * unit, brow_y - 6.0 * unit,             0.72, -1),
            ("sweat_drop",            temple_r + 18.0 * unit, brow_y + 12.0 * unit,            0.74,  1),
            ("anger_vein",            temple_l - 26.0 * unit, head_cy + head_hh * 0.26,        0.64, -1),
            ("divine_sparkle",        temple_r + 24.0 * unit, head_cy + head_hh * 0.62,        0.64,  1),
            ("realization_bulb_star", head_cx - head_hw * 0.65, crown_y - 30.0 * unit,         0.70,  1),
            ("gasp_burst",            temple_r + 14.0 * unit, crown_y - 14.0 * unit,           0.68,  1),
        ]
        margin_x = 58.0 * unit
        margin_y = 58.0 * unit
        safe_emote_layout = []
        for em_name, ex, ey, es, efac in emote_layout:
            ex_clamped = max(margin_x, min(w - margin_x, ex))
            ey_clamped = max(margin_y, min(h - margin_y, ey))
            safe_emote_layout.append((em_name, ex_clamped, ey_clamped, es, efac))
        emotes_svg = "".join(
            render_anime_emote_svg(
                emote=em_name,
                cx=ex,
                cy=ey,
                phase=(p + idx_e * 0.16) % 1.0,
                view=vw,
                scale=es * unit,
                facing=efac,
                uid=f"{u}_em{idx_e}",
            )
            for idx_e, (em_name, ex, ey, es, efac) in enumerate(safe_emote_layout)
        )
        layers.extend([soft_cloud, fig_svg, emotes_svg])

    else:
        sky_cloud = render_ghibli_cloud_bloom_svg(
            cx=w * 0.24, cy=h * 0.25, radius=w * 0.15, phase=p, view=vw,
            style="swarga_cloud", puff_count=6, scale=0.72, opacity=0.74, uid=f"{u}_hs_sky"
        )
        ground_y = h * 0.78
        ground_svg = (
            f'<rect x="0" y="{_fmt(ground_y)}" width="{_fmt(w)}" height="{_fmt(h - ground_y)}" '
            f'fill="{PALETTE["ground_ochre"]}" stroke="{PALETTE["ink_umber"]}" stroke-width="{_fmt(2.2 * unit)}"/>'
            f'<ellipse cx="{_fmt(w * 0.50)}" cy="{_fmt(ground_y + 18.0 * unit)}" '
            f'rx="{_fmt(w * 0.26)}" ry="{_fmt(20.0 * unit)}" fill="{PALETTE["ground_umber"]}" opacity="0.45"/>'
        )
        smoke_back = render_ghibli_cloud_bloom_svg(
            cx=w * 0.50, cy=ground_y - 10.0 * unit, radius=w * 0.25, phase=p, view=vw,
            style="heroic_smoke", puff_count=10, scale=1.08, opacity=0.95, uid=f"{u}_hs_bk"
        )
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.46)
        land_bob = 0.34 - 0.018 * abs(math.sin(p * math.tau))
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, land_bob, 0.37, "heroic", u)
        smoke_fg_l = render_ghibli_cloud_bloom_svg(
            cx=w * 0.34, cy=ground_y + 34.0 * unit, radius=w * 0.13, phase=(p + 0.20) % 1.0, view=vw,
            style="heroic_smoke", puff_count=6, scale=0.76, opacity=0.90, facing=-1, uid=f"{u}_hs_fgl"
        )
        smoke_fg_r = render_ghibli_cloud_bloom_svg(
            cx=w * 0.67, cy=ground_y + 34.0 * unit, radius=w * 0.13, phase=(p + 0.35) % 1.0, view=vw,
            style="heroic_smoke", puff_count=6, scale=0.76, opacity=0.90, facing=1, uid=f"{u}_hs_fgr"
        )
        layers.extend([sky_cloud, ground_svg, smoke_back, fig_svg, smoke_fg_l, smoke_fg_r])

    grain_svg = _crayon_grain_overlay(w, h, u, p, opacity=0.11)

    _ch_gh_defs = ''
    try:
        import crayon_human as _ch_mod
        _ch_gh_defs = getattr(_ch_mod, 'DEFS', '')
    except Exception:
        pass
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w_int} {h_int}" width="{w_int}" height="{h_int}" id="{u}_svg">'
        f'<defs>{_ch_gh_defs}'
        f'<clipPath id="{u}_vclip"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="52%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g clip-path="url(#{u}_vclip)">'
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="url(#{u}_sky)"/>'
        f'{"".join(layers)}'
        f'{grain_svg}'
        f'</g>'
        f'</svg>'
    )
