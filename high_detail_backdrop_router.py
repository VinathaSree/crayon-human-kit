#!/usr/bin/env python3
"""
high_detail_backdrop_router.py — Kit v107.0.0 High-Detail Studio Backdrop Router
================================================================================

Unified studio-grade backdrop router mapping every major Indian mythological
setting to rich, multi-layered (>120 primitives, >=12 KB), warm-crayon native
kit engine backdrops built by composing:

  - ``myth_backdrops.py``            (multi-layered Puranic/epic base vistas)
  - ``scenery.py``                   (dynamic atmospheric fog, god rays, petals,
                                      diyas, sacred flames, carved stone, ripples,
                                      battle smoke plumes, and warm vignettes)
  - ``war_crowd_engine.py``          (distant horizon army ranks for Kurukshetra)
  - ``birdseye_temples_cities.py``   (optional direct pass-through for sacred
                                      bird's-eye city presets)
  - ``anime_color_script_engine.py`` (subtle anime color-script atmosphere &
                                      vectorized warm-crayon gamut lock:
                                      0 pure black, 0 pure white, 0 neon/cyan)

Designed so ``episode_studio.py`` and any episode/shot orchestrator never falls
back to crude 15-primitive inline SVGs.

Public API
----------
- ``list_high_detail_presets() -> List[str]``
- ``resolve_high_detail_preset(preset: str) -> str``
- ``build_high_detail_backdrop_svg(preset, *, width=1280, height=720, t=0.25, uid="hdbg") -> str``
- ``render_high_detail_backdrop(preset, *, width=1280, height=720, t=0.25, uid="hdbg") -> Tuple[str, np.ndarray]``
- ``count_svg_primitives(svg_str: str) -> int``
"""
from __future__ import annotations

import io
import math
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

import cairosvg
import numpy as np
from PIL import Image, ImageFilter

import anime_color_script_engine as acs
import backdrop_quality_gate as bqg
import birdseye_temples_cities as btc
import myth_backdrops as mb
import scenery as sc
import war_crowd_engine as wce

__all__ = [
    "BackdropRecipe",
    "HIGH_DETAIL_PRESETS",
    "PRESET_ALIASES",
    "list_high_detail_presets",
    "resolve_high_detail_preset",
    "get_backdrop_camera_meta",
    "build_high_detail_backdrop_svg",
    "render_high_detail_backdrop",
    "count_svg_primitives",
]

# ---------------------------------------------------------------------------
# Constants & Regexes
# ---------------------------------------------------------------------------

_PRIM_RE = re.compile(
    r"<(?:path|circle|ellipse|rect|polygon|polyline|line|use)\b",
    re.IGNORECASE,
)
_ID_DEF_RE = re.compile(r'\bid="([^"]+)"')
_PURE_BLACK_RE = re.compile(
    r'(?<![0-9a-fA-F])#(?:000000|000)(?![0-9a-fA-F])',
    re.IGNORECASE,
)
_PURE_WHITE_RE = re.compile(
    r'(?<![0-9a-fA-F])#(?:ffffff|fff)(?![0-9a-fA-F])',
    re.IGNORECASE,
)
_UID_SAFE_RE = re.compile(r"[^a-zA-Z0-9_-]+")

# Warm-crayon ink & ivory replacements (0 pure black, 0 pure white)
_WARM_INK_HEX = "#2a1d14"
_WARM_IVORY_HEX = "#f4ead4"


@dataclass(frozen=True)
class BackdropRecipe:
    """Declarative studio recipe for a high-detail mythological backdrop preset."""

    preset: str
    myth_backdrop: str
    mood: str
    color_script: str
    atmosphere_strength: float
    base_fill: str
    description: str
    enrichment_builder: Callable[[int, int, float, str], str]
    horizon_y_norm: float = 0.50
    walkable_y_min_norm: float = 0.64
    walkable_y_max_norm: float = 0.94
    key_light_xy_norm: Tuple[float, float] = (0.50, 0.30)
    key_light_elevation_deg: float = 28.0
    shadow_tint_rgb: Tuple[int, int, int] = (42, 24, 22)
    haze_tint_rgb: Tuple[int, int, int] = (232, 198, 152)
    haze_strength: float = 0.12


# ---------------------------------------------------------------------------
# Safe Sanitization & SVG Normalization Helpers
# ---------------------------------------------------------------------------


def _sanitize_uid(uid: str) -> str:
    cleaned = _UID_SAFE_RE.sub("_", str(uid or "hdbg")).strip("_")
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"hdbg_{cleaned}" if cleaned else "hdbg"
    return cleaned[:48]


def _safe_dims(width: int, height: int) -> Tuple[int, int]:
    try:
        w = int(round(float(width)))
    except Exception:
        w = 1280
    try:
        h = int(round(float(height)))
    except Exception:
        h = 720
    return max(160, min(4096, w)), max(120, min(4096, h))


def _safe_phase(t: float) -> float:
    try:
        v = float(t)
    except Exception:
        return 0.25
    if not math.isfinite(v):
        return 0.25
    return v % 1.0 if v != 1.0 else 1.0


def _sanitize_warm_palette_svg(svg_fragment: str) -> str:
    """Replace any accidental pure #000/#fff hex literals with warm-crayon tones."""
    s = _PURE_BLACK_RE.sub(_WARM_INK_HEX, svg_fragment)
    s = _PURE_WHITE_RE.sub(_WARM_IVORY_HEX, s)
    return s


def _namespace_svg_ids(svg_fragment: str, prefix: str) -> str:
    """Prefix all local SVG IDs and references so multiple layers never collide."""
    ids = list(dict.fromkeys(_ID_DEF_RE.findall(svg_fragment)))
    if not ids:
        return svg_fragment
    # Sort longest-first so shorter IDs never corrupt prefixes of longer IDs
    ids.sort(key=len, reverse=True)
    out = svg_fragment
    for old_id in ids:
        if old_id.startswith(f"{prefix}_"):
            continue
        new_id = f"{prefix}_{old_id}"
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f"url(#{old_id})", f"url(#{new_id})")
        out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
        out = out.replace(f'xlink:href="#{old_id}"', f'xlink:href="#{new_id}"')
    return out


def _wrap_standalone_svg(inner_svg: str, width: int, height: int, base_fill: str) -> str:
    """Wrap composed SVG fragments into a valid standalone <svg> with xlink support."""
    body = inner_svg.strip()
    if body.startswith("<svg"):
        # Ensure xlink namespace is declared if xlink:href is used
        if "xlink:href" in body and "xmlns:xlink=" not in body:
            body = body.replace(
                "<svg ",
                '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ',
                1,
            )
        return body
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{base_fill}" stroke="none"/>'
        f"{body}"
        f"</svg>"
    )


def count_svg_primitives(svg_str: str) -> int:
    """Count the 7 canonical SVG geometric primitives via ``backdrop_quality_gate``."""
    if not svg_str:
        return 0
    return int(bqg.count_svg_primitives(svg_str)["total_primitives"])


# ---------------------------------------------------------------------------
# Per-Preset Studio Enrichment Layer Builders (scenery.py + war_crowd_engine.py)
# ---------------------------------------------------------------------------


def _enrich_vrindavan_pastoral(w: int, h: int, t: float, uid: str) -> str:
    """Sunlit Vrindavan valley mist, golden god rays, Yamuna lotuses & Kadamba petals."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.24, y=-h * 0.05, w=w * 0.18, h=h * 1.05,
            angle=16, color="#f6d88b", opacity=0.20, seed=11,
        ),
        sc.god_ray_beam(
            x=w * 0.68, y=-h * 0.04, w=w * 0.16, h=h * 1.02,
            angle=14, color="#f2cf7e", opacity=0.16, seed=17,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.63, h=h * 0.20, color="#f4e6c8",
            opacity=0.30, t=t, seed=101,
        ),
        sc.water_ripples(
            cx=w * 0.50, cy=h * 0.87, rx=w * 0.26, ry=h * 0.032,
            col="#f6ecd6", n=4, op=0.45, sw=2.0,
        ),
        sc.lotus_bloom(cx=w * 0.16, cy=h * 0.88, r=max(14.0, w * 0.015)),
        sc.lotus_bloom(cx=w * 0.84, cy=h * 0.86, r=max(13.0, w * 0.014)),
        sc.falling_petals_layer(
            w=w, h=h, count=18, t=t, color="#e8a45a", seed=23,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.26, col="#4c3322"),
    ]
    return "".join(parts)


def _enrich_vrindavan_storm(w: int, h: int, t: float, uid: str) -> str:
    """Indra's monsoon tempest: heavy storm clouds, slate mist, and warm lightning glow."""
    drift = math.sin(t * math.tau) * (w * 0.025)
    parts = [
        mb.soft_cloud(w * 0.20 + drift, h * 0.15, w * 0.22, h * 0.11, "#485266", "#7a8496", 0.72),
        mb.soft_cloud(w * 0.52 - drift * 0.8, h * 0.12, w * 0.26, h * 0.13, "#3e485c", "#6c768a", 0.78),
        mb.soft_cloud(w * 0.82 + drift * 0.6, h * 0.17, w * 0.22, h * 0.11, "#444e62", "#747e90", 0.74),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.56, h=h * 0.24, color="#6d788c",
            opacity=0.38, t=t, seed=205,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.78, h=h * 0.18, color="#586375",
            opacity=0.32, t=t * 1.4, seed=209,
        ),
        sc.water_ripples(
            cx=w * 0.50, cy=h * 0.88, rx=w * 0.30, ry=h * 0.036,
            col="#c8d0dc", n=4, op=0.38, sw=2.2,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.40, col="#2d2430"),
    ]
    return "".join(parts)


def _enrich_vindhya_peaks(w: int, h: int, t: float, uid: str) -> str:
    """Warm ochre-sandstone Vindhya ridge mist and dramatic sunlit shafts."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.30, y=-h * 0.05, w=w * 0.20, h=h * 1.05,
            angle=20, color="#f4cf84", opacity=0.22, seed=31,
        ),
        sc.god_ray_beam(
            x=w * 0.74, y=-h * 0.05, w=w * 0.15, h=h * 1.00,
            angle=18, color="#ecc070", opacity=0.16, seed=37,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.58, h=h * 0.22, color="#e8cda4",
            opacity=0.34, t=t, seed=303,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.28, col="#4e3120"),
    ]
    return "".join(parts)


def _enrich_kailash_snow(w: int, h: int, t: float, uid: str) -> str:
    """Sacred Himalayan cloud sea, Brahma-muhurta sunbeams & warm-ivory snow motes."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.50, y=-h * 0.06, w=w * 0.24, h=h * 1.06,
            angle=8, color="#f6e0b4", opacity=0.22, seed=41,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.64, h=h * 0.24, color="#ebe2d4",
            opacity=0.36, t=t, seed=404,
        ),
        sc.falling_petals_layer(
            w=w, h=h, count=22, t=t, color="#efe6d4", seed=47,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.26, col="#3d3244"),
    ]
    return "".join(parts)


def _enrich_celestial_court(w: int, h: int, t: float, uid: str) -> str:
    """Indraloka / Swarga Amaravati divine sunbeams, luminous cloud mist & Parijata petals."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.28, y=-h * 0.06, w=w * 0.20, h=h * 1.08,
            angle=14, color="#fae2a2", opacity=0.22, seed=51,
        ),
        sc.god_ray_beam(
            x=w * 0.72, y=-h * 0.06, w=w * 0.20, h=h * 1.08,
            angle=-14, color="#fae2a2", opacity=0.22, seed=53,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.76, h=h * 0.22, color="#f6e8cc",
            opacity=0.34, t=t, seed=505,
        ),
        sc.falling_petals_layer(
            w=w, h=h, count=20, t=t, color="#f2b88c", seed=59,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.22, col="#563c24"),
    ]
    return "".join(parts)


def _enrich_palace_hall(w: int, h: int, t: float, uid: str) -> str:
    """Royal Lanka golden citadel palace terrace with perspective sandstone deck, balustrade & lamps."""
    plinth_h = max(22.0, h * 0.040)
    parts = [
        sc.god_ray_beam(
            x=w * 0.46, y=-h * 0.04, w=w * 0.22, h=h * 0.78,
            angle=14, color="#f2d68e", opacity=0.18, seed=61,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.56, h=h * 0.14, color="#eed6ae",
            opacity=0.24, t=t, seed=606,
        ),
        mb.build_lanka_sandstone_terrace_deck(
            w=w, h=h, uid=f"{uid}_terrace",
        ),
        sc.carved_stone_band(
            x=0, y=h - plinth_h, w=w, h=plinth_h,
            col_base="#cfa268", col_hi="#ecd6a8", col_sh="#92643a",
            stroke="#54341e", sw=2.4, dentils=True,
        ),
        sc.animated_torch_flicker(
            x=w * 0.12, y=h * 0.72, t=t, scale=0.82, seed=63,
        ),
        sc.animated_torch_flicker(
            x=w * 0.88, y=h * 0.72, t=t + 0.35, scale=0.82, seed=67,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.22, col="#4c2e1c"),
    ]
    return "".join(parts)


def _enrich_kurukshetra_dawn(w: int, h: int, t: float, uid: str) -> str:
    """Kurukshetra dawn: distant Pandava/Kaurava horizon ranks, golden dawn mist & sunbeams."""
    far_left = wce.draw_army_crowd_layer(
        w=w, h=h, t=t, faction="pandava", depth="far", density=10,
        facing=1, horizon_y=0.68, uid=f"{uid}_kdp",
        exclude_center_ratio=0.38, include_elephants=True, seed=71,
    )
    parts = [
        far_left,
        sc.god_ray_beam(
            x=w * 0.50, y=-h * 0.06, w=w * 0.26, h=h * 1.05,
            angle=12, color="#f4c878", opacity=0.22, seed=73,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.67, h=h * 0.20, color="#ebd0aa",
            opacity=0.34, t=t, seed=707,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.28, col="#4e2e1e"),
    ]
    return "".join(parts)


def _enrich_kurukshetra_dusk(w: int, h: int, t: float, uid: str) -> str:
    """Kurukshetra dusk: distant ranks, rising battle smoke plumes & terracotta war dust."""
    far_ranks = wce.draw_army_crowd_layer(
        w=w, h=h, t=t, faction="kaurava", depth="far", density=10,
        facing=-1, horizon_y=0.68, uid=f"{uid}_kdk",
        exclude_center_ratio=0.38, include_elephants=True, seed=81,
    )
    parts = [
        far_ranks,
        sc.battle_smoke_plume(x=w * 0.16, y=h * 0.66, scale=0.85, t=t, seed=83),
        sc.battle_smoke_plume(x=w * 0.84, y=h * 0.64, scale=0.90, t=t + 0.4, seed=89),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.68, h=h * 0.22, color="#d89e72",
            opacity=0.34, t=t, seed=808,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.34, col="#442318"),
    ]
    return "".join(parts)


def _enrich_cosmic_ocean(w: int, h: int, t: float, uid: str) -> str:
    """Ksheera Sagara / Vaikuntha cosmic ocean: luminous ripples, floating lotuses & nebula mist."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.50, y=-h * 0.05, w=w * 0.28, h=h * 1.05,
            angle=4, color="#f4dca6", opacity=0.20, seed=91,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.58, h=h * 0.22, color="#d6c8e0",
            opacity=0.28, t=t, seed=909,
        ),
        sc.water_ripples(
            cx=w * 0.50, cy=h * 0.78, rx=w * 0.34, ry=h * 0.042,
            col="#f6e8c8", n=5, op=0.46, sw=2.2,
        ),
        sc.lotus_bloom(cx=w * 0.20, cy=h * 0.84, r=max(16.0, w * 0.017)),
        sc.lotus_bloom(cx=w * 0.80, cy=h * 0.83, r=max(16.0, w * 0.017)),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.28, col="#2a243d"),
    ]
    return "".join(parts)


def _enrich_forest_ashram(w: int, h: int, t: float, uid: str) -> str:
    """Riverside rishi ashram: sacred homa yajna fire, incense wisps, floating diyas & mist."""
    parts = [
        sc.god_ray_beam(
            x=w * 0.26, y=-h * 0.04, w=w * 0.18, h=h * 1.04,
            angle=15, color="#f6d88b", opacity=0.20, seed=111,
        ),
        sc.atmospheric_fog_band(
            w=w, y=h * 0.62, h=h * 0.20, color="#f2e4c6",
            opacity=0.30, t=t, seed=1010,
        ),
        sc.floating_diya_river(
            w=w, y=h * 0.81, count=10, t=t, seed=113,
        ),
        sc.sacred_flame(
            cx=w * 0.15, cy=h * 0.86, w=max(36.0, w * 0.036), h=max(54.0, h * 0.082),
            seed=117,
        ),
        sc.rising_smoke_wisps(
            cx=w * 0.15, cy=h * 0.77, w=max(44.0, w * 0.045), h=max(56.0, h * 0.090),
            seed=119, col="#efe2c6", op=0.42,
        ),
        sc.vignette(w, h, uid=f"{uid}_vig", op=0.26, col="#4a3120"),
    ]
    return "".join(parts)


# ---------------------------------------------------------------------------
# Canonical Studio Preset Registry (10 Major Mythological Settings)
# ---------------------------------------------------------------------------

HIGH_DETAIL_PRESETS: Dict[str, BackdropRecipe] = {
    "vrindavan_pastoral": BackdropRecipe(
        preset="vrindavan_pastoral",
        myth_backdrop="sacred_forest",
        mood="golden",
        color_script="suryodaya_golden_sunrise",
        atmosphere_strength=0.16,
        base_fill="#e8d4a8",
        description="Sunlit pastoral Vrindavan Kadamba grove beside the Yamuna with drifting blossoms.",
        enrichment_builder=_enrich_vrindavan_pastoral,
        horizon_y_norm=0.54,
        walkable_y_min_norm=0.66,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.28, 0.28),
        key_light_elevation_deg=26.0,
        shadow_tint_rgb=(36, 42, 26),
        haze_tint_rgb=(240, 224, 184),
        haze_strength=0.12,
    ),
    "vrindavan_storm": BackdropRecipe(
        preset="vrindavan_storm",
        myth_backdrop="sacred_forest",
        mood="storm",
        color_script="raudra_eclipse_war",
        atmosphere_strength=0.18,
        base_fill="#424a5c",
        description="Indra's monsoon tempest over Vrindavan (Govardhana Leela) with warm-slate storm clouds.",
        enrichment_builder=_enrich_vrindavan_storm,
        horizon_y_norm=0.54,
        walkable_y_min_norm=0.66,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.22),
        key_light_elevation_deg=34.0,
        shadow_tint_rgb=(28, 30, 44),
        haze_tint_rgb=(116, 128, 148),
        haze_strength=0.16,
    ),
    "vindhya_peaks": BackdropRecipe(
        preset="vindhya_peaks",
        myth_backdrop="vindhya_hills",
        mood="golden",
        color_script="madhyahna_temple_ochre",
        atmosphere_strength=0.15,
        base_fill="#d8b688",
        description="Towering ochre-sandstone Vindhya mountain crags bathed in warm valley haze and sunbeams.",
        enrichment_builder=_enrich_vindhya_peaks,
        horizon_y_norm=0.54,
        walkable_y_min_norm=0.66,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.32, 0.26),
        key_light_elevation_deg=30.0,
        shadow_tint_rgb=(48, 30, 22),
        haze_tint_rgb=(232, 202, 158),
        haze_strength=0.13,
    ),
    "kailash_snow": BackdropRecipe(
        preset="kailash_snow",
        myth_backdrop="kailash_summit",
        mood="dawn",
        color_script="brahma_muhurta_dawn",
        atmosphere_strength=0.15,
        base_fill="#cfc6d4",
        description="Sacred snow-crowned Mount Kailash and Lake Manasarovar at Brahma-muhurta dawn.",
        enrichment_builder=_enrich_kailash_snow,
        horizon_y_norm=0.58,
        walkable_y_min_norm=0.75,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.30),
        key_light_elevation_deg=24.0,
        shadow_tint_rgb=(42, 38, 56),
        haze_tint_rgb=(232, 222, 208),
        haze_strength=0.14,
    ),
    "celestial_court": BackdropRecipe(
        preset="celestial_court",
        myth_backdrop="indraloka_palace_clouds",
        mood="divine",
        color_script="suryodaya_golden_sunrise",
        atmosphere_strength=0.14,
        base_fill="#eedcb8",
        description="Indraloka / Amaravati floating golden celestial Sabha above a luminous cumulus sea.",
        enrichment_builder=_enrich_celestial_court,
        horizon_y_norm=0.58,
        walkable_y_min_norm=0.79,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.24),
        key_light_elevation_deg=32.0,
        shadow_tint_rgb=(54, 38, 30),
        haze_tint_rgb=(244, 226, 186),
        haze_strength=0.12,
    ),
    "palace_darbar_interior": BackdropRecipe(
        preset="palace_darbar_interior",
        myth_backdrop="lanka_golden_citadel",
        mood="golden",
        color_script="madhyahna_temple_ochre",
        atmosphere_strength=0.15,
        base_fill="#e2c28e",
        description="Grand colonnaded royal Darbar assembly hall with carved sandstone floor and brass lamps.",
        enrichment_builder=_enrich_palace_hall,
        horizon_y_norm=0.63,
        walkable_y_min_norm=0.70,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.42),
        key_light_elevation_deg=18.0,
        shadow_tint_rgb=(44, 24, 28),
        haze_tint_rgb=(236, 194, 140),
        haze_strength=0.12,
    ),
    "palace_hall": BackdropRecipe(
        preset="palace_hall",
        myth_backdrop="lanka_golden_citadel",
        mood="golden",
        color_script="madhyahna_temple_ochre",
        atmosphere_strength=0.15,
        base_fill="#e2c28e",
        description="Grand Lanka golden citadel palace terrace with perspective carved sandstone deck and balustrade.",
        enrichment_builder=_enrich_palace_hall,
        horizon_y_norm=0.48,
        walkable_y_min_norm=0.70,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.42),
        key_light_elevation_deg=18.0,
        shadow_tint_rgb=(44, 24, 28),
        haze_tint_rgb=(236, 194, 140),
        haze_strength=0.12,
    ),
    "kurukshetra_dawn": BackdropRecipe(
        preset="kurukshetra_dawn",
        myth_backdrop="kurukshetra_dusk",
        mood="dawn",
        color_script="brahma_muhurta_dawn",
        atmosphere_strength=0.16,
        base_fill="#dfb88c",
        description="Sacred Kurukshetra battlefield at crimson-gold dawn with distant Pandava horizon ranks.",
        enrichment_builder=_enrich_kurukshetra_dawn,
        horizon_y_norm=0.52,
        walkable_y_min_norm=0.64,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.44),
        key_light_elevation_deg=16.0,
        shadow_tint_rgb=(46, 26, 24),
        haze_tint_rgb=(236, 204, 162),
        haze_strength=0.13,
    ),
    "kurukshetra_dusk": BackdropRecipe(
        preset="kurukshetra_dusk",
        myth_backdrop="kurukshetra_dusk",
        mood="dusk",
        color_script="godhuli_dusk_terracotta",
        atmosphere_strength=0.18,
        base_fill="#c87c54",
        description="Fiery terracotta Kurukshetra war plain at godhuli dusk with smoke plumes and distant ranks.",
        enrichment_builder=_enrich_kurukshetra_dusk,
        horizon_y_norm=0.52,
        walkable_y_min_norm=0.64,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.52, 0.49),
        key_light_elevation_deg=14.0,
        shadow_tint_rgb=(46, 22, 20),
        haze_tint_rgb=(234, 178, 128),
        haze_strength=0.14,
    ),
    "cosmic_ocean": BackdropRecipe(
        preset="cosmic_ocean",
        myth_backdrop="vaikuntha_ksheera_sagara",
        mood="divine",
        color_script="sharad_purnima_moonlight",
        atmosphere_strength=0.16,
        base_fill="#364262",
        description="Ksheera Sagara / Vaikuntha cosmic milky ocean with sacred lotuses and celestial nebula.",
        enrichment_builder=_enrich_cosmic_ocean,
        horizon_y_norm=0.48,
        walkable_y_min_norm=0.68,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.50, 0.28),
        key_light_elevation_deg=26.0,
        shadow_tint_rgb=(32, 28, 52),
        haze_tint_rgb=(210, 198, 224),
        haze_strength=0.14,
    ),
    "forest_ashram": BackdropRecipe(
        preset="forest_ashram",
        myth_backdrop="himalaya_ganga",
        mood="golden",
        color_script="suryodaya_golden_sunrise",
        atmosphere_strength=0.15,
        base_fill="#dfd0b2",
        description="Serene riverside rishi ashram along the sacred Ganga with yajna fire and floating diyas.",
        enrichment_builder=_enrich_forest_ashram,
        horizon_y_norm=0.54,
        walkable_y_min_norm=0.76,
        walkable_y_max_norm=0.94,
        key_light_xy_norm=(0.28, 0.30),
        key_light_elevation_deg=24.0,
        shadow_tint_rgb=(42, 30, 22),
        haze_tint_rgb=(238, 218, 184),
        haze_strength=0.12,
    ),
}

PRESET_ALIASES: Dict[str, str] = {
    "vrindavan": "vrindavan_pastoral",
    "govardhan": "vrindavan_storm",
    "govardhana": "vrindavan_storm",
    "monsoon": "vrindavan_storm",
    "storm": "vrindavan_storm",
    "vindhya": "vindhya_peaks",
    "mountains": "vindhya_peaks",
    "kailash": "kailash_snow",
    "himalaya": "kailash_snow",
    "himalaya_kailash": "kailash_snow",
    "swarga": "celestial_court",
    "indraloka": "celestial_court",
    "devaloka": "celestial_court",
    "heaven": "celestial_court",
    "palace": "palace_hall",
    "sabha": "palace_hall",
    "lanka": "lanka_golden_citadel",
    "lanka_palace_court": "palace_hall",
    "lanka_fortress": "palace_hall",
    "burning_lanka": "palace_hall",
    "ayodhya": "ayodhya_sarayu_ghats",
    "kurukshetra": "kurukshetra_dusk",
    "kurukshetra_battlefield": "kurukshetra_dusk",
    "battlefield": "kurukshetra_dusk",
    "war_dawn": "kurukshetra_dawn",
    "war_dusk": "kurukshetra_dusk",
    "vaikuntha": "cosmic_ocean",
    "ksheera_sagara": "cosmic_ocean",
    "cosmic_void": "cosmic_ocean",
    "samudra": "cosmic_ocean",
    "ocean": "cosmic_ocean",
    "ashram": "forest_ashram",
    "hermitage": "forest_ashram",
    "forest": "forest_ashram",
    "river_ganga": "forest_ashram",
    "ganga_ghat": "ganga_ghat_aarti_dusk",
    "ganga_aarti": "ganga_ghat_aarti_dusk",
    "varanasi_ghat": "ganga_ghat_aarti_dusk",
    "gurukul": "forest_ashram",
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------



def _build_palace_darbar_interior_svg(width: int = 1280, height: int = 720, t: float = 0.25, uid: str = "darbar") -> str:
    """Studio-grade interior colonnaded Indian royal Darbar assembly hall (180+ primitives, 8 gradients, warm-crayon gamut)."""
    ink = "#2b1d14"
    flicker = 1.0 + 0.08 * math.sin(t * math.tau * 2.0)
    defs = (
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#3b2638"/><stop offset="48%" stop-color="#a85234"/><stop offset="100%" stop-color="#e89a4e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_wall" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#6b3e26"/><stop offset="55%" stop-color="#9c6238"/><stop offset="100%" stop-color="#7c4b2a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_pillar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#7c4b2a"/><stop offset="32%" stop-color="#d8a264"/><stop offset="68%" stop-color="#bf8449"/><stop offset="100%" stop-color="#633a20"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f7da82"/><stop offset="52%" stop-color="#d4962e"/><stop offset="100%" stop-color="#875416"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_floor" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#b88b5a"/><stop offset="55%" stop-color="#d6b082"/><stop offset="100%" stop-color="#8e623a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_drape" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#9e2620"/><stop offset="60%" stop-color="#7c1b18"/><stop offset="100%" stop-color="#4e1212"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_lamp" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fef2be" stop-opacity="0.95"/>'
        f'<stop offset="45%" stop-color="#f2aa3c" stop-opacity="0.65"/>'
        f'<stop offset="100%" stop-color="#d46224" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_sun" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fbe6a2" stop-opacity="0.90"/>'
        f'<stop offset="60%" stop-color="#e89444" stop-opacity="0.35"/>'
        f'<stop offset="100%" stop-color="#a85234" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )
    src_w, src_h = 1280.0, 720.0
    target_ar = float(width) / max(1.0, float(height))
    src_ar = src_w / src_h
    if target_ar < src_ar:
        vb_h = src_h
        vb_w = src_h * target_ar
        vb_x = (src_w - vb_w) * 0.5
        vb_y = 0.0
    else:
        vb_w = src_w
        vb_h = src_w / target_ar
        vb_x = 0.0
        vb_y = (src_h - vb_h) * 0.5
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="{vb_x:.2f} {vb_y:.2f} {vb_w:.2f} {vb_h:.2f}" preserveAspectRatio="xMidYMid slice">',
        defs,
    ]

    # Twilight sky visible through grand Darbar colonnade arches
    parts.append(f'<rect x="0" y="0" width="1280" height="510" fill="url(#{uid}_sky)"/>')
    parts.append(f'<circle cx="640" cy="310" r="185" fill="url(#{uid}_sun)"/>')
    # Distant Mithila temple spires visible outside the open arches
    for sx, sh, sw in ((220, 145, 72), (350, 120, 58), (640, 165, 86), (930, 122, 60), (1060, 142, 70)):
        parts.append(f'<polygon points="{sx-sw//2},465 {sx},{465-sh} {sx+sw//2},465" fill="#7c422c" stroke="{ink}" stroke-width="1.6" opacity="0.72"/>')
        parts.append(f'<circle cx="{sx}" cy="{465-sh-6}" r="5" fill="#e6b050" opacity="0.8"/>')
    # Soft clouds in twilight sky
    for cx, cy, rx, ry in ((260, 185, 95, 22), (560, 145, 110, 24), (860, 175, 100, 22), (1080, 150, 80, 18)):
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#e89b62" opacity="0.38"/>')

    # Upper Darbar vaulted sandstone frieze & coffered ceiling
    parts.append(f'<rect x="0" y="0" width="1280" height="128" fill="url(#{uid}_wall)" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<rect x="0" y="106" width="1280" height="22" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="2.2"/>')
    # Decorative lotus medallions along frieze
    for mx in range(40, 1260, 64):
        parts.append(f'<circle cx="{mx}" cy="58" r="18" fill="#824c2a" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{mx}" cy="58" r="10" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="1.2"/>')
        parts.append(f'<line x1="{mx-22}" y1="117" x2="{mx+22}" y2="117" stroke="{ink}" stroke-width="1.4" opacity="0.6"/>')

    # Scalloped Mughal/Rajput/Vedic cusped arches across the back wall
    arch_xs = [160, 400, 640, 880, 1120]
    for ax in arch_xs:
        parts.append(
            f'<path d="M {ax-120} 128 L {ax+120} 128 L {ax+120} 285 '
            f'Q {ax+112} 215 {ax+62} 195 Q {ax+25} 180 {ax} 156 '
            f'Q {ax-25} 180 {ax-62} 195 Q {ax-112} 215 {ax-120} 285 Z" '
            f'fill="url(#{uid}_wall)" stroke="{ink}" stroke-width="2.4"/>'
        )
        # Golden arch trim
        parts.append(
            f'<path d="M {ax-112} 278 Q {ax-104} 218 {ax-58} 200 Q {ax-22} 186 {ax} 164 '
            f'Q {ax+22} 186 {ax+58} 200 Q {ax+104} 218 {ax+112} 278" '
            f'fill="none" stroke="url(#{uid}_gold)" stroke-width="4.5"/>'
        )
        # Crimson-gold scalloped royal canopy valance inside each arch
        parts.append(
            f'<path d="M {ax-110} 128 L {ax+110} 128 L {ax+104} 170 Q {ax+55} 194 {ax} 168 Q {ax-55} 194 {ax-104} 170 Z" '
            f'fill="url(#{uid}_drape)" stroke="{ink}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<path d="M {ax-104} 166 Q {ax-55} 190 {ax} 164 Q {ax+55} 190 {ax+104} 166" '
            f'fill="none" stroke="#f2cf78" stroke-width="2.8"/>'
        )

    # Low carved sandstone balustrade wall along rear terrace
    parts.append(f'<rect x="0" y="458" width="1280" height="46" fill="url(#{uid}_wall)" stroke="{ink}" stroke-width="2.4"/>')
    parts.append(f'<rect x="0" y="452" width="1280" height="12" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="1.8"/>')
    for bx in range(28, 1265, 36):
        parts.append(f'<rect x="{bx}" y="468" width="18" height="28" rx="6" fill="#633a20" stroke="{ink}" stroke-width="1.4"/>')

    # Perspective checkered warm-marble Darbar floor (y=504..720)
    parts.append(f'<rect x="0" y="504" width="1280" height="216" fill="url(#{uid}_floor)" stroke="{ink}" stroke-width="2.4"/>')
    # Perspective radial marble tile lines
    for tx in range(-400, 1700, 120):
        x_top = 640 + (tx - 640) * 0.44
        parts.append(f'<line x1="{x_top:.1f}" y1="504" x2="{tx}" y2="720" stroke="#7c5230" stroke-width="1.8" opacity="0.55"/>')
    for row_i, ry in enumerate((524, 548, 578, 616, 662, 716)):
        parts.append(f'<line x1="0" y1="{ry}" x2="1280" y2="{ry}" stroke="#7c5230" stroke-width="{1.5 + row_i*0.25:.1f}" opacity="0.55"/>')
    # Crimson-gold royal ceremonial carpet down the center aisle
    parts.append(f'<polygon points="460,504 820,504 970,720 310,720" fill="url(#{uid}_drape)" stroke="{ink}" stroke-width="2.2" opacity="0.92"/>')
    parts.append(f'<polygon points="482,504 798,504 934,720 346,720" fill="none" stroke="#ecc464" stroke-width="4.2"/>')
    for ry in (540, 588, 646):
        w_half = 140 + (ry - 504) * 0.72
        parts.append(f'<polygon points="640,{ry-14} {640+24},{ry} 640,{ry+14} {640-24},{ry}" fill="#e6b650" stroke="{ink}" stroke-width="1.2" opacity="0.78"/>')

    # 6 Carved sandstone & gold Darbar columns framing the assembly hall
    col_xs = [40, 280, 520, 760, 1000, 1240]
    for cx in col_xs:
        w = 52 if cx in (40, 1240) else 38
        parts.append(f'<rect x="{cx-w//2}" y="128" width="{w}" height="378" fill="url(#{uid}_pillar)" stroke="{ink}" stroke-width="2.4"/>')
        # Capital & Plinth
        parts.append(f'<polygon points="{cx-w*0.85:.1f},128 {cx+w*0.85:.1f},128 {cx+w*0.6:.1f},162 {cx-w*0.6:.1f},162" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<polygon points="{cx-w*0.7:.1f},474 {cx+w*0.7:.1f},474 {cx+w*0.9:.1f},506 {cx-w*0.9:.1f},506" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="2.0"/>')
        # Fluted vertical ink lines & ornamental gold bands
        parts.append(f'<line x1="{cx-w*0.2:.1f}" y1="168" x2="{cx-w*0.2:.1f}" y2="470" stroke="#633a20" stroke-width="1.6" opacity="0.65"/>')
        parts.append(f'<line x1="{cx+w*0.2:.1f}" y1="168" x2="{cx+w*0.2:.1f}" y2="470" stroke="#633a20" stroke-width="1.6" opacity="0.65"/>')
        for by in (220, 310, 400):
            parts.append(f'<rect x="{cx-w//2-2}" y="{by}" width="{w+4}" height="10" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="1.4"/>')

    # Hanging golden brass oil lamps (deepas) inside each arch with warm glow halos
    for lx in arch_xs:
        ly = 232 if lx == 640 else 248
        parts.append(f'<line x1="{lx}" y1="128" x2="{lx}" y2="{ly-14}" stroke="#d49c3c" stroke-width="2.6"/>')
        parts.append(f'<circle cx="{lx}" cy="{ly}" r="{58*flicker:.1f}" fill="url(#{uid}_lamp)"/>')
        parts.append(f'<path d="M {lx-18} {ly+4} Q {lx} {ly+22} {lx+18} {ly+4} Z" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<path d="M {lx} {ly-14} Q {lx+8} {ly-2} {lx} {ly+4} Q {lx-8} {ly-2} {lx} {ly-14} Z" fill="#fef0b4" stroke="#d87a24" stroke-width="1.2"/>')

    # Tall standing floor brass lamps (kuthuvilakku) on left & right foreground
    for fx in (155, 1125):
        parts.append(f'<line x1="{fx}" y1="395" x2="{fx}" y2="545" stroke="url(#{uid}_gold)" stroke-width="7"/>')
        parts.append(f'<ellipse cx="{fx}" cy="548" rx="26" ry="9" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<path d="M {fx-22} 398 Q {fx} 418 {fx+22} 398 Z" fill="url(#{uid}_gold)" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<circle cx="{fx}" cy="388" r="{54*flicker:.1f}" fill="url(#{uid}_lamp)"/>')
        parts.append(f'<path d="M {fx} 370 Q {fx+9} 386 {fx} 398 Q {fx-9} 386 {fx} 370 Z" fill="#fef0b4" stroke="#d87a24" stroke-width="1.2"/>')

    parts.append('</svg>')
    return "".join(parts)

def list_high_detail_presets(include_native: bool = False) -> List[str]:
    """Return canonical high-detail studio backdrop presets (and optionally native myth/sacred city presets)."""
    base = list(HIGH_DETAIL_PRESETS.keys())
    if not include_native:
        return base
    extra = sorted((set(mb.ALL.keys()) | set(btc.list_sacred_cities())) - set(base))
    return base + extra


def list_all_backdrop_presets() -> List[str]:
    """Return all 38 supported backdrop presets across studio, myth_backdrops, and sacred cities."""
    return list_high_detail_presets(include_native=True)


def resolve_high_detail_preset(preset: str) -> str:
    """Normalize a preset name or alias into a canonical studio preset (or native key)."""
    key = re.sub(r"[\s\-]+", "_", str(preset or "").strip().lower())
    if key in HIGH_DETAIL_PRESETS:
        return key
    if key in mb.ALL or key in btc.list_sacred_cities():
        return key
    if key in PRESET_ALIASES:
        return PRESET_ALIASES[key]
    # Whole underscore-delimited token fallback across aliases (sorted longest first)
    key_tokens = [tok for tok in key.split("_") if tok]
    if key_tokens:
        for alias, target in sorted(PRESET_ALIASES.items(), key=lambda kv: len(kv[0]), reverse=True):
            alias_tokens = [tok for tok in alias.split("_") if tok]
            n = len(alias_tokens)
            if n == 0 or n > len(key_tokens):
                continue
            for idx in range(len(key_tokens) - n + 1):
                if key_tokens[idx : idx + n] == alias_tokens:
                    return target
    raise KeyError(
        f"Unknown high-detail backdrop preset {preset!r}. "
        f"Available presets: {list_all_backdrop_presets()}"
    )


def get_backdrop_camera_meta(preset_name: str) -> Dict[str, Any]:
    """Resolve any preset or alias and return its spatial horizon, walkable floor, and lighting/haze metadata."""
    resolved = resolve_high_detail_preset(preset_name)
    recipe = HIGH_DETAIL_PRESETS.get(resolved)
    if recipe is not None:
        return {
            "preset": resolved,
            "horizon_y_norm": float(recipe.horizon_y_norm),
            "walkable_y_min_norm": float(recipe.walkable_y_min_norm),
            "walkable_y_max_norm": float(recipe.walkable_y_max_norm),
            "key_light_xy_norm": (float(recipe.key_light_xy_norm[0]), float(recipe.key_light_xy_norm[1])),
            "key_light_elevation_deg": float(recipe.key_light_elevation_deg),
            "shadow_tint_rgb": (int(recipe.shadow_tint_rgb[0]), int(recipe.shadow_tint_rgb[1]), int(recipe.shadow_tint_rgb[2])),
            "haze_tint_rgb": (int(recipe.haze_tint_rgb[0]), int(recipe.haze_tint_rgb[1]), int(recipe.haze_tint_rgb[2])),
            "haze_strength": float(recipe.haze_strength),
        }
    _native_meta = {
        "shumbha_fortress": (0.60, 0.75),
        "himalaya_ganga": (0.54, 0.76),
        "vindhya_hills": (0.54, 0.66),
        "kailash_summit": (0.58, 0.75),
        "indraloka_palace_clouds": (0.58, 0.79),
    }
    hz_def, wmin_def = _native_meta.get(resolved, (0.50, 0.64))
    return {
        "preset": resolved,
        "horizon_y_norm": hz_def,
        "walkable_y_min_norm": wmin_def,
        "walkable_y_max_norm": 0.94,
        "key_light_xy_norm": (0.50, 0.30),
        "key_light_elevation_deg": 28.0,
        "shadow_tint_rgb": (42, 24, 22),
        "haze_tint_rgb": (232, 198, 152),
        "haze_strength": 0.12,
    }


def build_high_detail_backdrop_svg(
    preset: str,
    *,
    width: int = 1280,
    height: int = 720,
    t: float = 0.25,
    uid: str = "hdbg",
) -> str:
    """Build a standalone, multi-layered (>120 primitives) warm-crayon SVG backdrop."""
    w, h = _safe_dims(width, height)
    phase = _safe_phase(t)
    safe_uid = _sanitize_uid(uid)
    resolved = resolve_high_detail_preset(preset)
    if resolved == "palace_darbar_interior":
        return _build_palace_darbar_interior_svg(width=width, height=height, t=t, uid=uid)

    if resolved in HIGH_DETAIL_PRESETS:
        recipe = HIGH_DETAIL_PRESETS[resolved]
        base_frag = mb.render_backdrop(
            recipe.myth_backdrop,
            mood=recipe.mood,
            w=w,
            h=h,
        )
        enrich_frag = recipe.enrichment_builder(w, h, phase, safe_uid)
        combined = _namespace_svg_ids(base_frag, f"{safe_uid}_base") + _namespace_svg_ids(
            enrich_frag, f"{safe_uid}_fx"
        )
        combined = _sanitize_warm_palette_svg(combined)
        return _wrap_standalone_svg(combined, w, h, recipe.base_fill)

    if resolved in mb.ALL:
        base_frag = mb.render_backdrop(resolved, mood="default", w=w, h=h)
        vig = sc.vignette(w, h, uid=f"{safe_uid}_vig", op=0.25, col="#4c3322")
        combined = _sanitize_warm_palette_svg(
            _namespace_svg_ids(base_frag + vig, f"{safe_uid}_mb")
        )
        return _wrap_standalone_svg(combined, w, h, "#e4d2b4")

    # Direct pass-through for birdseye_temples_cities sacred cities
    city_svg = btc.birdseye_city_frame(
        city=resolved,
        phase=phase,
        time_of_day="golden_hour",
        width=w,
        height=h,
        uid=safe_uid,
    )
    city_svg = _sanitize_warm_palette_svg(city_svg)
    return _wrap_standalone_svg(city_svg, w, h, "#e4d2b4")


def render_high_detail_backdrop(
    preset: str,
    *,
    width: int = 1280,
    height: int = 720,
    t: float = 0.25,
    uid: str = "hdbg",
) -> Tuple[str, np.ndarray]:
    """Render a high-detail mythological backdrop to ``(svg_str, rgb_uint8_array)``.

    Guarantees:
      - Standalone valid ``<svg>`` with ``xmlns`` and ``xmlns:xlink``
      - Rich multi-layered native kit vector geometry (>120 primitives, >=12 KB)
      - ``(height, width, 3)`` ``uint8`` RGB image rasterized cleanly via ``cairosvg``
      - Warm-crayon storybook gamut lock: strictly 0 pure black (0,0,0) and
        0 pure white (255,255,255) pixels.
    """
    w, h = _safe_dims(width, height)
    resolved = resolve_high_detail_preset(preset)
    svg_str = build_high_detail_backdrop_svg(
        resolved, width=w, height=h, t=t, uid=uid
    )

    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=w,
        output_height=h,
    )
    pil_img = Image.open(io.BytesIO(png_bytes)).convert("RGB")

    # Apply subtle color-script atmospheric cohesion if a curated recipe exists
    recipe = HIGH_DETAIL_PRESETS.get(resolved)
    if recipe is not None and recipe.atmosphere_strength > 0.0:
        pil_img = acs.apply_color_script_atmosphere_pil(
            pil_img,
            script=recipe.color_script,
            strength=recipe.atmosphere_strength,
        )

    # Enforce strict warm-crayon gamut lock (0 pure black, 0 pure white, 0 neon/cyan)
    pil_img = pil_img.filter(ImageFilter.UnsharpMask(radius=1.4, percent=85, threshold=2))
    arr_f32 = np.asarray(pil_img, dtype=np.float32) / 255.0
    locked_f32 = acs._lock_warm_crayon_gamut_np(arr_f32)
    rgb = np.clip(np.rint(locked_f32 * 255.0), 10, 244).astype(np.uint8)
    return svg_str, rgb


if __name__ == "__main__":
    import time

    presets = list_high_detail_presets()
    print(f"Kit v107.0.0 High-Detail Backdrop Router — {len(presets)} presets")
    print(f"{'Preset':22s} | {'Bytes':>8s} | {'Prims':>6s} | {'Shape':>12s} | {'Blk':>4s} | {'Wht':>4s} | {'Time(ms)':>8s}")
    print("-" * 82)
    for idx, name in enumerate(presets):
        t0 = time.perf_counter()
        svg, rgb = render_high_detail_backdrop(
            name, width=1280, height=720, t=0.25, uid=f"hdbg_{idx}"
        )
        dt_ms = (time.perf_counter() - t0) * 1000.0
        n_bytes = len(svg.encode("utf-8"))
        n_prims = count_svg_primitives(svg)
        pure_blk = int(np.sum(np.all(rgb == 0, axis=-1)))
        pure_wht = int(np.sum(np.all(rgb == 255, axis=-1)))
        assert n_bytes >= 12000, f"{name}: svg_bytes={n_bytes} < 12000"
        assert n_prims > 120, f"{name}: primitives={n_prims} <= 120"
        assert rgb.shape == (720, 1280, 3) and rgb.dtype == np.uint8
        assert pure_blk == 0, f"{name}: found {pure_blk} pure black pixels"
        assert pure_wht == 0, f"{name}: found {pure_wht} pure white pixels"
        print(
            f"{name:22s} | {n_bytes:8d} | {n_prims:6d} | {str(rgb.shape):>12s} | {pure_blk:4d} | {pure_wht:4d} | {dt_ms:8.1f}"
        )
    print("ALL PRESETS PASSED!")
