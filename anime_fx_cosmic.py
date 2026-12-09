"""anime_fx_cosmic.py — 2.5D Warm-Crayon Mythological Cosmic, Domain Expansion & Aura Pressure FX.

Production SVG visual effects library for Indian mythological 2D/2.5D animation
in authentic warm grainy crayon / storybook anime style (Kit v82.0.0 Track B upgraded:
native aerial ``high_angle_40`` (40 deg) and ``birdseye_60`` (60 deg) foreshortened
perspective ellipse/ground-plane projection via ``birdseye_projection_core`` with clean
stdlib fallback math across all 7 cosmic FX — including ground-hugging aerial pressure
waves, radial overhead wind-shear, tilted 2.5D Vishwaroopa/boon lotus filigree, and
aerial Astra clash ground-shock + emitter recoil rings — plus painterly warm-crayon
polish: outer dry-brush tapering, crisp sepia-ink filigree on Vishwaroopa & boon rings,
and restrained default opacity so ornate v80 armours and faces stay razor-sharp beneath
cosmic FX; building on v78.0.0 & v65.0.0 Track B:
cinema-grade cosmic sakuga FX with explicit ``face_safe=True`` and
``face_clearance_ratio=0.42`` center pockets across ``domain_expansion``,
``cosmic_vishwaroopa_rings``, and ``celestial_boon_rings`` so deities/faces in the
center read with luminous clarity without overlapping orbital spokes across front,
3/4, and side views; outer mandala filigree, cosmic crescent arcs, and constellation
motes glowing warmly in indigo-slate #32405a, antique gold #d49a38, saffron #e89c30,
and parchment ivory #faf2dc; 12 Hz on-twos crayon boil and variable-weight warm-sepia
ink tapers on ``astra_beam_clash``, ``divine_teleport_beam``, and ``asura_maya_mist``;
with full NaN/Inf phase safety and zero duplicate SVG IDs):

  1. ``astra_beam_clash(x0, y0, x1, y1, t=0.5, left_style="gold_brahmastra",
                        right_style="crimson_asura", bias=0.5, uid="beam",
                        pressure_waves=True) -> str``
     Dramatic two-sided anime energy beam tug-of-war meeting at ``bias``
     (oscillating with ``t``), with a trembling collision sphere, hand-drawn
     jagged crayon arcs, sunlit parchment-gold core, radiating shock rings,
     heat-distortion ripples, wind-shear streaks, and levitating pebbles.

  2. ``divine_teleport_beam(cx, cy, h=1400, t=0.5, width=160.0,
                            style="gold_saffron", uid="tele",
                            view="front", pressure_waves=True) -> str``
     Vertical sacred pillar of warm light descending from the top of the frame
     to ``(cx, cy)`` with concentric ground-ring ripples, rising golden motes,
     rising flame-tongue silhouettes, levitating ground pebbles, heat-distortion
     rings, and view-aware wind-shear streaks (``front``, ``3/4``, ``side``).

  3. ``celestial_boon_rings(cx, cy, t=0.5, radius=150.0,
                            tone="saffron_gold", uid="boon",
                            view="front", pressure_waves=True) -> str``
     Expanding golden-saffron lotus blessing ripples with floating warm
     sparkles, sacred petal motes, and view-aware aura pressure waves
     (flame tongues, heat distortion, levitating pebbles, wind shear).

  4. ``asura_maya_mist(cx, cy, t=0.5, width=320.0, height=200.0,
                       tone="plum_ochre", uid="maya",
                       view="front", pressure_waves=True) -> str``
     Swirling, textured 2.5D hand-drawn twilight-plum, deep wine, and warm
     ochre Maya illusion smoke tendrils with rising flame-tongue wisps,
     heat-distortion rings, levitating pebbles, and directional wind shear.

  5. ``cosmic_vishwaroopa_rings(cx, cy, t=0.5, radius=220.0,
                                rings=3, uid="vish",
                                domain_field=True,
                                domain_theme="brahmanda_amber",
                                view="front") -> str``
     Concentric counter-rotating warm antique-gold planetary and nakshatra
     orbit rings upgraded with a Jujutsu Kaisen-inspired mythic domain
     expansion field (expanding warm-ink boundary dome, rotating Sanskrit/
     yantra lotus rings, floating gilded constellation filaments, perspective
     floor-grid warp, and warm-amber/vermilion/plum atmospheric shift).

  6. ``domain_expansion(cx=540.0, cy=540.0, t=0.5, radius=240.0,
                        theme="brahmanda_amber", view="front",
                        intensity=1.0, uid="dom") -> str``
     Standalone Jujutsu Kaisen-inspired mythic cosmic domain expansion sphere
     with warm-ink boundary dome, concentric rotating Sanskrit/yantra lotus
     rings, floating gilded constellation filaments, perspective floor-grid
     warp, and warm-amber/vermilion/plum atmospheric shift.

  7. ``aura_pressure_wave(cx=540.0, cy=540.0, t=0.5, radius=180.0,
                          tone="saffron_gold", view="front",
                          intensity=1.0, uid="aura") -> str``
     Standalone Dragon Ball / Jujutsu Kaisen-inspired aura pressure wave FX
     with rising flame-tongue silhouettes, ground-pebble levitation motes,
     concentric heat-distortion rings, and directional wind-shear streaks
     across ``front``, ``3/4``, and ``side`` views.

Design Guarantees:
  - Pure Python 3 standard library only (zero third-party dependencies).
  - Full ``NaN``/``Inf`` safety on all numeric arguments.
  - Every ``<defs>`` ID is strictly prefixed with a unique sanitized ``uid``
    so multiple effects compose safely in the same SVG document with zero
    duplicate IDs.
  - 100% warm-crayon palette hygiene (zero pure black, zero pure white,
    zero neon RGB, zero cold cyan 175-205 deg S>0.55).
"""

from __future__ import annotations

import itertools as _w3_it
import math
import re
from typing import Dict, List, Optional, Sequence, Tuple

try:
    from birdseye_projection_core import (
        PitchCamera,
        foreshorten_factors,
        is_birdseye_view,
        pitch_for_view,
        steepness_t,
    )
except ImportError:  # Clean zero-dependency fallback math if used standalone
    _FALLBACK_PITCH_PRESETS = {
        "eye_level": 0.0, "front": 0.0, "3/4": 0.0, "side": 0.0,
        "aerial_34": 30.0, "high_angle": 40.0, "high_angle_40": 40.0,
        "birdseye_40": 40.0, "elevated_50": 50.0, "birdseye": 60.0,
        "bird_eye": 60.0, "birdseye_60": 60.0, "top_down": 60.0,
        "overhead": 60.0, "overhead_90": 85.0,
    }

    def pitch_for_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None, default: float = 0.0) -> float:
        if camera_pitch_deg is not None:
            try:
                f = float(camera_pitch_deg)
                if math.isfinite(f):
                    return max(0.0, min(85.0, f))
            except (TypeError, ValueError):
                pass
        if isinstance(view, str):
            key = view.strip().lower().replace("-", "_").replace(" ", "_")
            if key in _FALLBACK_PITCH_PRESETS:
                return _FALLBACK_PITCH_PRESETS[key]
        return max(0.0, min(85.0, float(default) if math.isfinite(float(default)) else 0.0))

    def is_birdseye_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None) -> bool:
        return pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0) >= 25.0

    def foreshorten_factors(pitch_deg: float) -> Tuple[float, float]:
        p = max(0.0, min(85.0, float(pitch_deg) if math.isfinite(float(pitch_deg)) else 0.0))
        rad = math.radians(p)
        return math.cos(rad), math.sin(rad)

    def steepness_t(pitch_deg: float) -> float:
        p = max(0.0, min(85.0, float(pitch_deg) if math.isfinite(float(pitch_deg)) else 0.0))
        return max(0.0, min(1.0, (p - 40.0) / 20.0))

    class PitchCamera:  # type: ignore[no-redef]
        def __init__(self, pitch_deg: float = 50.0, cx: float = 540.0, cy: float = 540.0, scale: float = 1.0):
            self.pitch_deg = max(0.0, min(85.0, float(pitch_deg) if math.isfinite(float(pitch_deg)) else 50.0))
            self.cx = float(cx) if math.isfinite(float(cx)) else 540.0
            self.cy = float(cy) if math.isfinite(float(cy)) else 540.0
            self.scale = max(0.1, min(4.0, float(scale) if math.isfinite(float(scale)) else 1.0))
            self.cos_p, self.sin_p = foreshorten_factors(self.pitch_deg)

        def project(self, x3: float, y3: float, z3: float = 0.0) -> Tuple[float, float]:
            sx = self.cx + x3 * self.scale
            sy = self.cy + (y3 * self.sin_p - z3 * self.cos_p) * self.scale
            return sx, sy

        def ellipse_radii(self, rx3: float, ry3: float, z3: float = 0.0) -> Tuple[float, float]:
            return max(1.0, abs(rx3) * self.scale), max(1.0, abs(ry3) * self.sin_p * self.scale)

_W3_UID_SEQ = _w3_it.count(1)


def _w3_uid(uid, default_prefix):
    if uid is None or uid == default_prefix:
        return f"{default_prefix}_{next(_W3_UID_SEQ)}"
    return str(uid)


__all__ = [
    "ASTRA_BEAM_STYLES",
    "TELEPORT_BEAM_STYLES",
    "BOON_RING_TONES",
    "MAYA_MIST_TONES",
    "DOMAIN_EXPANSION_THEMES",
    "AURA_PRESSURE_TONES",
    "astra_beam_clash",
    "divine_teleport_beam",
    "celestial_boon_rings",
    "asura_maya_mist",
    "cosmic_vishwaroopa_rings",
    "domain_expansion",
    "aura_pressure_wave",
    "USAGE_NOTES",
]


# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON COLOR TOKENS
# ---------------------------------------------------------------------------

INK = "#2a1f45"             # Primary warm indigo crayon ink
INK_DEEP = "#1f1840"        # Deep warm outline ink
INK_PLUM = "#221638"        # Deep plum-indigo outline
INK_SEPIA = "#3b2618"       # Warm sepia-umber ink
INK_EARTH = "#7a4e2c"       # Warm earthy linework
STONE_UMBER = "#5c3d28"     # Warm earthy levitating pebble base
STONE_OCHRE = "#8c6239"     # Warm sunlit pebble facet

CREAM_CORE = "#f7e9c6"      # Brightest sunlit parchment-gold core
PARCHMENT_LIGHT = "#f4ead6" # Warm storybook parchment highlight
PARCHMENT_IVORY = "#faf2dc" # Soft ivory highlight
STARLIGHT = "#f6ebc8"       # Warm nakshatra starlight

GOLD_LIGHT = "#f0d484"      # Sunlit antique gold
GOLD_MID = "#e0b44a"        # Temple gold
GOLD_ANTIQUE = "#c8a04a"    # Weathered antique gold
GOLD_DEEP = "#9c6b1c"       # Burnished deep gold
OCHRE_WARM = "#c8962c"      # Folk ochre

SAFFRON = "#e8a13a"         # Warm saffron energy
TURMERIC = "#e5a82b"        # Turmeric ochre-gold
AMBER_SOFT = "#edb852"      # Warm amber glow
FLAME_ORANGE = "#e07428"    # Sacred fire orange
VERMILION = "#d44632"       # Sindoor vermilion
CRIMSON = "#b5332a"         # Deep folk crimson
KUMKUM = "#8e2a22"          # Kumkum deep red

LOTUS_ROSE = "#d14c6c"      # Muted lotus magenta-rose
LOTUS_BLUSH = "#f0c8c2"     # Warm lotus petal blush
LOTUS_DEEP = "#9e3854"      # Deep lotus shade

TWILIGHT_INDIGO = "#2e3a6a" # Deep twilight indigo
INDIGO_MID = "#445288"      # Soft twilight cobalt-indigo
TWILIGHT_PLUM = "#3b2a5a"   # Asura Maya twilight plum
DEEP_WINE = "#6e2438"       # Asura Maya deep wine
PLUM_MID = "#6b477a"        # Muted plum smoke
MIST_LILAC = "#9c7ca8"      # Twilight mist accent
NEBULA_PLUM = "#2d2238"     # Warm indigo-plum cosmic nebula depth (v53)
INDIGO_SLATE = "#32405a"    # Warm cosmic indigo-slate outer halo & crescent depth (v60)
GOLD_ANTIQUE_RICH = "#d49a38"  # Rich antique gold yantra & nebula filament (v53)
SAFFRON_RICH = "#e89c30"    # Luminous warm saffron cosmic bloom (v53)


# ---------------------------------------------------------------------------
# 2. STYLE & TONE PALETTE REGISTRIES
# ---------------------------------------------------------------------------

ASTRA_BEAM_STYLES: Dict[str, Dict[str, str]] = {
    "gold_brahmastra": {
        "core": CREAM_CORE,
        "inner": GOLD_LIGHT,
        "mid": GOLD_MID,
        "outer": SAFFRON,
        "flare": VERMILION,
        "arc": PARCHMENT_IVORY,
        "arc_rim": GOLD_DEEP,
        "ink": INK,
    },
    "crimson_asura": {
        "core": CREAM_CORE,
        "inner": FLAME_ORANGE,
        "mid": CRIMSON,
        "outer": DEEP_WINE,
        "flare": TWILIGHT_PLUM,
        "arc": SAFFRON,
        "arc_rim": KUMKUM,
        "ink": INK_DEEP,
    },
    "shiva_amber": {
        "core": PARCHMENT_IVORY,
        "inner": AMBER_SOFT,
        "mid": FLAME_ORANGE,
        "outer": TWILIGHT_INDIGO,
        "flare": MIST_LILAC,
        "arc": GOLD_LIGHT,
        "arc_rim": INDIGO_MID,
        "ink": INK_DEEP,
    },
    "vishnu_lotus": {
        "core": CREAM_CORE,
        "inner": LOTUS_BLUSH,
        "mid": LOTUS_ROSE,
        "outer": GOLD_MID,
        "flare": INDIGO_MID,
        "arc": GOLD_LIGHT,
        "arc_rim": LOTUS_DEEP,
        "ink": INK,
    },
}

TELEPORT_BEAM_STYLES: Dict[str, Dict[str, str]] = {
    "gold_saffron": {
        "core": CREAM_CORE,
        "inner": GOLD_LIGHT,
        "mid": SAFFRON,
        "outer": OCHRE_WARM,
        "ring": GOLD_MID,
        "ring_deep": GOLD_DEEP,
        "mote": PARCHMENT_IVORY,
        "mote_rim": SAFFRON,
        "ink": INK,
    },
    "shiva_amber": {
        "core": PARCHMENT_IVORY,
        "inner": AMBER_SOFT,
        "mid": FLAME_ORANGE,
        "outer": TWILIGHT_INDIGO,
        "ring": MIST_LILAC,
        "ring_deep": INDIGO_MID,
        "mote": CREAM_CORE,
        "mote_rim": FLAME_ORANGE,
        "ink": INK_DEEP,
    },
    "shakti_vermilion": {
        "core": CREAM_CORE,
        "inner": LOTUS_BLUSH,
        "mid": VERMILION,
        "outer": CRIMSON,
        "ring": TURMERIC,
        "ring_deep": KUMKUM,
        "mote": PARCHMENT_IVORY,
        "mote_rim": VERMILION,
        "ink": INK,
    },
}

BOON_RING_TONES: Dict[str, Dict[str, str]] = {
    "saffron_gold": {
        "halo_core": CREAM_CORE,
        "halo_mid": GOLD_LIGHT,
        "halo_outer": SAFFRON,
        "ring_main": GOLD_MID,
        "ring_soft": SAFFRON,
        "petal_fill": LOTUS_BLUSH,
        "petal_tip": SAFFRON,
        "spark": PARCHMENT_IVORY,
        "spark_rim": GOLD_DEEP,
        "ink": INK_EARTH,
    },
    "lotus_rose": {
        "halo_core": PARCHMENT_IVORY,
        "halo_mid": LOTUS_BLUSH,
        "halo_outer": LOTUS_ROSE,
        "ring_main": LOTUS_ROSE,
        "ring_soft": GOLD_MID,
        "petal_fill": LOTUS_BLUSH,
        "petal_tip": LOTUS_DEEP,
        "spark": CREAM_CORE,
        "spark_rim": LOTUS_ROSE,
        "ink": INK,
    },
    "shiva_amber": {
        "halo_core": PARCHMENT_IVORY,
        "halo_mid": AMBER_SOFT,
        "halo_outer": INDIGO_MID,
        "ring_main": AMBER_SOFT,
        "ring_soft": MIST_LILAC,
        "petal_fill": CREAM_CORE,
        "petal_tip": FLAME_ORANGE,
        "spark": PARCHMENT_IVORY,
        "spark_rim": TWILIGHT_INDIGO,
        "ink": INK_DEEP,
    },
}

MAYA_MIST_TONES: Dict[str, Dict[str, str]] = {
    "plum_ochre": {
        "base_deep": TWILIGHT_PLUM,
        "wine": DEEP_WINE,
        "smoke_mid": PLUM_MID,
        "smoke_soft": MIST_LILAC,
        "ochre_rim": OCHRE_WARM,
        "ochre_glow": SAFFRON,
        "wisp_core": CREAM_CORE,
        "ink": INK_PLUM,
    },
    "twilight_crimson": {
        "base_deep": INK_PLUM,
        "wine": KUMKUM,
        "smoke_mid": DEEP_WINE,
        "smoke_soft": PLUM_MID,
        "ochre_rim": FLAME_ORANGE,
        "ochre_glow": TURMERIC,
        "wisp_core": GOLD_LIGHT,
        "ink": INK_DEEP,
    },
    "deep_indigo_ochre": {
        "base_deep": TWILIGHT_INDIGO,
        "wine": TWILIGHT_PLUM,
        "smoke_mid": INDIGO_MID,
        "smoke_soft": MIST_LILAC,
        "ochre_rim": GOLD_ANTIQUE,
        "ochre_glow": GOLD_MID,
        "wisp_core": PARCHMENT_LIGHT,
        "ink": INK_DEEP,
    },
}

DOMAIN_EXPANSION_THEMES: Dict[str, Dict[str, str]] = {
    "brahmanda_amber": {
        "atmo_core": AMBER_SOFT,
        "atmo_mid": VERMILION,
        "atmo_edge": TWILIGHT_PLUM,
        "dome_fill": INK_PLUM,
        "dome_rim": GOLD_LIGHT,
        "dome_ink": INK_DEEP,
        "grid_line": GOLD_ANTIQUE,
        "grid_glow": SAFFRON,
        "yantra_main": GOLD_MID,
        "yantra_accent": VERMILION,
        "glyph": PARCHMENT_IVORY,
        "constellation": GOLD_LIGHT,
        "star": STARLIGHT,
        "petal_fill": LOTUS_BLUSH,
        "petal_tip": SAFFRON,
    },
    "rudra_vermilion": {
        "atmo_core": FLAME_ORANGE,
        "atmo_mid": VERMILION,
        "atmo_edge": DEEP_WINE,
        "dome_fill": INK_PLUM,
        "dome_rim": AMBER_SOFT,
        "dome_ink": INK_DEEP,
        "grid_line": FLAME_ORANGE,
        "grid_glow": VERMILION,
        "yantra_main": VERMILION,
        "yantra_accent": GOLD_LIGHT,
        "glyph": CREAM_CORE,
        "constellation": AMBER_SOFT,
        "star": PARCHMENT_IVORY,
        "petal_fill": AMBER_SOFT,
        "petal_tip": CRIMSON,
    },
    "maya_plum": {
        "atmo_core": PLUM_MID,
        "atmo_mid": DEEP_WINE,
        "atmo_edge": INK_PLUM,
        "dome_fill": INK_DEEP,
        "dome_rim": OCHRE_WARM,
        "dome_ink": INK_PLUM,
        "grid_line": MIST_LILAC,
        "grid_glow": OCHRE_WARM,
        "yantra_main": MIST_LILAC,
        "yantra_accent": SAFFRON,
        "glyph": GOLD_LIGHT,
        "constellation": OCHRE_WARM,
        "star": CREAM_CORE,
        "petal_fill": MIST_LILAC,
        "petal_tip": DEEP_WINE,
    },
    "vaikuntha_lotus": {
        "atmo_core": LOTUS_BLUSH,
        "atmo_mid": LOTUS_ROSE,
        "atmo_edge": TWILIGHT_INDIGO,
        "dome_fill": INK,
        "dome_rim": GOLD_LIGHT,
        "dome_ink": INK_DEEP,
        "grid_line": GOLD_MID,
        "grid_glow": LOTUS_ROSE,
        "yantra_main": GOLD_LIGHT,
        "yantra_accent": LOTUS_ROSE,
        "glyph": PARCHMENT_IVORY,
        "constellation": GOLD_LIGHT,
        "star": STARLIGHT,
        "petal_fill": LOTUS_BLUSH,
        "petal_tip": LOTUS_DEEP,
    },
}

AURA_PRESSURE_TONES: Dict[str, Dict[str, str]] = {
    "saffron_gold": {
        "core": PARCHMENT_IVORY,
        "inner": GOLD_LIGHT,
        "mid": SAFFRON,
        "outer": FLAME_ORANGE,
        "rim": VERMILION,
        "heat": AMBER_SOFT,
        "shear": CREAM_CORE,
        "pebble": STONE_UMBER,
        "pebble_hi": GOLD_LIGHT,
        "ink": INK,
    },
    "rudra_vermilion": {
        "core": CREAM_CORE,
        "inner": AMBER_SOFT,
        "mid": FLAME_ORANGE,
        "outer": VERMILION,
        "rim": KUMKUM,
        "heat": FLAME_ORANGE,
        "shear": GOLD_LIGHT,
        "pebble": INK_SEPIA,
        "pebble_hi": FLAME_ORANGE,
        "ink": INK_DEEP,
    },
    "asura_plum": {
        "core": GOLD_LIGHT,
        "inner": MIST_LILAC,
        "mid": PLUM_MID,
        "outer": DEEP_WINE,
        "rim": TWILIGHT_PLUM,
        "heat": OCHRE_WARM,
        "shear": MIST_LILAC,
        "pebble": INK_PLUM,
        "pebble_hi": OCHRE_WARM,
        "ink": INK_PLUM,
    },
    "shiva_amber": {
        "core": PARCHMENT_IVORY,
        "inner": AMBER_SOFT,
        "mid": FLAME_ORANGE,
        "outer": INDIGO_MID,
        "rim": TWILIGHT_INDIGO,
        "heat": MIST_LILAC,
        "shear": CREAM_CORE,
        "pebble": STONE_UMBER,
        "pebble_hi": AMBER_SOFT,
        "ink": INK_DEEP,
    },
}


# ---------------------------------------------------------------------------
# 3. DETERMINISTIC MATH & CRAYON GEOMETRY HELPERS
# ---------------------------------------------------------------------------

def _sanitize_uid(uid: str, default: str) -> str:
    raw = (uid or default).strip()
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", raw)
    if not cleaned:
        cleaned = default
    if cleaned[0].isdigit():
        cleaned = f"{default}_{cleaned}"
    return cleaned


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


def _normalize_view(view: str) -> str:
    raw = str(view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in ("side", "profile", "left", "right", "side_left", "side_right"):
        return "side"
    if raw in ("3/4", "3_4", "three_quarter", "three_quarters", "3quarter"):
        return "3/4"
    return "front"


def _view_params(view: str) -> Tuple[float, float, float]:
    """Return (x_scale, ground_squash, shear_bias) for front / 3/4 / side."""
    v = _normalize_view(view)
    if v == "side":
        return 0.72, 0.28, 1.0
    if v == "3/4":
        return 0.88, 0.35, 0.62
    return 1.0, 0.32, 0.0


def _resolve_aerial_projection(
    view: str = "front",
    camera_pitch_deg: Optional[float] = None,
) -> Dict[str, float]:
    """Resolve native aerial 40/60 deg foreshortening via ``birdseye_projection_core``.

    Returns a NaN/Inf-safe dict with keys:
      - ``is_aerial``: 1.0 when pitch >= 25 deg (e.g. high_angle_40, birdseye_60), else 0.0
      - ``pitch_deg``: clamped camera pitch in [0.0, 85.0]
      - ``cos_p``: vertical altitude relief factor cos(pitch)
      - ``sin_p``: ground-plane depth foreshortening factor sin(pitch)
      - ``steep_t``: normalized 40-60 deg steepness blend in [0.0, 1.0]
      - ``x_scale``: horizontal scale (1.0 in aerial views, view-specific in eye-level)
      - ``plane_y_scale``: vertical ellipse foreshortening (1.0 eye-level, sin_p aerial)
      - ``ground_squash``: ground-plane ellipse squash (eye-level g_squash vs aerial sin_p)
      - ``elev_scale``: vertical height relief factor (1.0 eye-level, max(0.45, cos_p) aerial)
      - ``dome_ry_scale``: hemispherical dome vertical scale in aerial views
      - ``shear_bias``: eye-level directional shear (0.0 in symmetric overhead aerial)
    """
    x_scale, g_squash, shear_bias = _view_params(view)
    pitch = pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0)
    aerial = is_birdseye_view(view=view, camera_pitch_deg=camera_pitch_deg)
    cos_p, sin_p = foreshorten_factors(pitch)
    st_t = steepness_t(pitch)
    if not aerial:
        return {
            "is_aerial": 0.0,
            "pitch_deg": pitch,
            "cos_p": cos_p,
            "sin_p": sin_p,
            "steep_t": st_t,
            "x_scale": x_scale,
            "plane_y_scale": 1.0,
            "ground_squash": g_squash,
            "elev_scale": 1.0,
            "dome_ry_scale": 1.0,
            "shear_bias": shear_bias,
        }
    plane_y = _clamp(sin_p, 0.42, 0.96)
    return {
        "is_aerial": 1.0,
        "pitch_deg": pitch,
        "cos_p": cos_p,
        "sin_p": sin_p,
        "steep_t": st_t,
        "x_scale": 1.0,
        "plane_y_scale": plane_y,
        "ground_squash": plane_y,
        "elev_scale": _clamp(cos_p, 0.44, 0.92),
        "dome_ry_scale": _lerp(0.76, 0.90, st_t),
        "shear_bias": 0.0,
    }


def _make_pitch_camera(
    cx: float,
    cy: float,
    pitch_deg: float,
    scale: float = 1.0,
) -> PitchCamera:
    """Instantiate a NaN/Inf-safe ``PitchCamera`` anchored at ``(cx, cy)``."""
    return PitchCamera(
        pitch_deg=pitch_deg,
        cx=_finite(cx, 540.0),
        cy=_finite(cy, 540.0),
        scale=_clamp(_finite(scale, 1.0), 0.1, 4.0),
    )


def _wobble_ellipse_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    segments: int = 32,
    amp: float = 1.8,
    phase: float = 0.0,
) -> str:
    """Organic hand-drawn crayon ellipse/circle path with harmonic wobble."""
    pts: List[Tuple[float, float]] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        wob = (
            math.sin(ang * 3.0 + phase) * 0.55
            + math.cos(ang * 5.0 - phase) * 0.45
        ) * amp
        px = cx + (rx + wob) * math.cos(ang)
        py = cy + (ry + wob * (ry / max(1.0, rx))) * math.sin(ang)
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


def _heat_distortion_ring_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    amp: float = 2.6,
    freq: int = 11,
    phase: float = 0.0,
    segments: int = 44,
) -> str:
    """High-frequency shimmering heat-distortion ellipse path."""
    pts: List[Tuple[float, float]] = []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        shimmer = (
            math.sin(ang * freq + phase) * 0.65
            + math.cos(ang * (freq + 4) - phase * 1.3) * 0.35
        ) * amp
        px = cx + (rx + shimmer) * math.cos(ang)
        py = cy + (ry + shimmer * (ry / max(1.0, rx))) * math.sin(ang)
        pts.append((px, py))
    d = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    n = len(pts)
    for i in range(n):
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        d.append(f"Q {p1[0]:.2f} {p1[1]:.2f} {0.5 * (p1[0] + p2[0]):.2f} {0.5 * (p1[1] + p2[1]):.2f}")
    d.append("Z")
    return " ".join(d)


def _ribbon_polygon_path(
    top_pts: Sequence[Tuple[float, float]],
    bot_pts: Sequence[Tuple[float, float]],
) -> str:
    if not top_pts or not bot_pts:
        return ""
    parts = [f"M {top_pts[0][0]:.2f} {top_pts[0][1]:.2f}"]
    for x, y in top_pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    for x, y in reversed(bot_pts):
        parts.append(f"L {x:.2f} {y:.2f}")
    parts.append("Z")
    return " ".join(parts)


def _sparkle_star_path(cx: float, cy: float, r_outer: float, r_inner: float, rot_deg: float = 0.0) -> str:
    """Four-point warm hand-drawn crayon sparkle star."""
    pts: List[Tuple[float, float]] = []
    for i in range(8):
        ang = rot_deg + i * 45.0
        r = r_outer if (i % 2 == 0) else r_inner
        pts.append(_polar(cx, cy, r, ang))
    parts = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    parts.append("Z")
    return " ".join(parts)


def _lotus_petal_path(length: float, half_width: float) -> str:
    """Single teardrop folk-art lotus petal pointing along -Y from (0, 0)."""
    return (
        f"M 0.00 0.00 "
        f"C {-half_width:.2f} {-length * 0.30:.2f}, {-half_width * 0.85:.2f} {-length * 0.78:.2f}, 0.00 {-length:.2f} "
        f"C {half_width * 0.85:.2f} {-length * 0.78:.2f}, {half_width:.2f} {-length * 0.30:.2f}, 0.00 0.00 Z"
    )


def _yantra_star_paths(cx: float, cy: float, r: float, rot_deg: float = 0.0) -> Tuple[str, str]:
    """Return two interlocking sacred Yantra triangles (upward Shiva + downward Shakti)."""
    tri_up: List[Tuple[float, float]] = []
    tri_dn: List[Tuple[float, float]] = []
    for i in range(3):
        tri_up.append(_polar(cx, cy, r, rot_deg - 90.0 + i * 120.0))
        tri_dn.append(_polar(cx, cy, r, rot_deg + 90.0 + i * 120.0))
    d_up = f"M {tri_up[0][0]:.2f} {tri_up[0][1]:.2f} L {tri_up[1][0]:.2f} {tri_up[1][1]:.2f} L {tri_up[2][0]:.2f} {tri_up[2][1]:.2f} Z"
    d_dn = f"M {tri_dn[0][0]:.2f} {tri_dn[0][1]:.2f} L {tri_dn[1][0]:.2f} {tri_dn[1][1]:.2f} L {tri_dn[2][0]:.2f} {tri_dn[2][1]:.2f} Z"
    return d_up, d_dn


def _sanskrit_mantra_glyph(
    cx: float,
    cy: float,
    size: float,
    variant: int,
    rot_deg: float,
    stroke_col: str,
    ink_col: str,
    opacity: float = 0.88,
) -> str:
    """Stylized calligraphic Devanagari/Sanskrit-inspired sacred mantra flourish.

    Uses pure vector strokes (shirorekha headline + curving consonant/chandrabindu
    motifs) so rendering is 100% deterministic with zero external font dependencies.
    """
    s = max(3.0, size)
    v = variant % 5
    # Shirorekha (sacred top bar)
    top_bar = f"M {-s * 0.62:.2f} {-s * 0.44:.2f} Q 0.00 {-s * 0.52:.2f} {s * 0.62:.2f} {-s * 0.44:.2f}"
    if v == 0:
        # Om / Pranava-inspired double curve + crescent bindu
        body = (
            f"M {-s * 0.44:.2f} {-s * 0.24:.2f} "
            f"C {-s * 0.10:.2f} {-s * 0.42:.2f}, {s * 0.14:.2f} {-s * 0.05:.2f}, {-s * 0.12:.2f} {s * 0.06:.2f} "
            f"C {s * 0.22:.2f} {s * 0.14:.2f}, {s * 0.12:.2f} {s * 0.52:.2f}, {-s * 0.36:.2f} {s * 0.42:.2f} "
            f"M {s * 0.08:.2f} {s * 0.04:.2f} Q {s * 0.44:.2f} {-s * 0.04:.2f} {s * 0.48:.2f} {s * 0.26:.2f}"
        )
        accent = f'<circle cx="{s * 0.26:.2f}" cy="{-s * 0.66:.2f}" r="{s * 0.11:.2f}" fill="{stroke_col}"/>'
    elif v == 1:
        # Vertical stem + curved sacred loop
        body = (
            f"{top_bar} "
            f"M {s * 0.16:.2f} {-s * 0.44:.2f} L {s * 0.16:.2f} {s * 0.48:.2f} "
            f"M {s * 0.14:.2f} {-s * 0.08:.2f} C {-s * 0.42:.2f} {-s * 0.26:.2f}, {-s * 0.46:.2f} {s * 0.28:.2f}, {s * 0.14:.2f} {s * 0.14:.2f}"
        )
        accent = f'<path d="M {-s * 0.24:.2f} {-s * 0.66:.2f} Q 0.00 {-s * 0.52:.2f} {s * 0.24:.2f} {-s * 0.66:.2f}" fill="none" stroke="{stroke_col}" stroke-width="{max(0.9, s * 0.13):.2f}" stroke-linecap="round"/>'
    elif v == 2:
        # Trishula-hook syllable
        body = (
            f"{top_bar} "
            f"M {-s * 0.26:.2f} {-s * 0.44:.2f} L {-s * 0.26:.2f} {s * 0.12:.2f} "
            f"Q {-s * 0.26:.2f} {s * 0.42:.2f} {s * 0.26:.2f} {s * 0.28:.2f} "
            f"M {s * 0.28:.2f} {-s * 0.44:.2f} L {s * 0.28:.2f} {s * 0.50:.2f}"
        )
        accent = f'<circle cx="0.00" cy="{-s * 0.68:.2f}" r="{s * 0.10:.2f}" fill="{stroke_col}"/>'
    elif v == 3:
        # Flowing mantra arch + stem
        body = (
            f"{top_bar} "
            f"M {-s * 0.36:.2f} {-s * 0.22:.2f} Q 0.00 {s * 0.18:.2f} {-s * 0.28:.2f} {s * 0.46:.2f} "
            f"M {-s * 0.06:.2f} {s * 0.04:.2f} L {s * 0.34:.2f} {s * 0.04:.2f} "
            f"M {s * 0.34:.2f} {-s * 0.44:.2f} L {s * 0.34:.2f} {s * 0.48:.2f}"
        )
        accent = ""
    else:
        # Spiral mantra glyph
        body = (
            f"{top_bar} "
            f"M {-s * 0.34:.2f} {-s * 0.32:.2f} C {s * 0.26:.2f} {-s * 0.30:.2f}, {s * 0.28:.2f} {s * 0.14:.2f}, {-s * 0.26:.2f} {s * 0.12:.2f} "
            f"Q {s * 0.06:.2f} {s * 0.36:.2f} {s * 0.36:.2f} {s * 0.48:.2f}"
        )
        accent = f'<circle cx="{-s * 0.06:.2f}" cy="{-s * 0.66:.2f}" r="{s * 0.09:.2f}" fill="{stroke_col}"/>'

    sw_main = max(1.0, s * 0.15)
    sw_ink = sw_main + 1.1
    return (
        f'<g transform="translate({cx:.2f},{cy:.2f}) rotate({rot_deg:.2f})" opacity="{opacity:.2f}">'
        f'<path d="{body}" fill="none" stroke="{ink_col}" stroke-width="{sw_ink:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.62"/>'
        f'<path d="{body}" fill="none" stroke="{stroke_col}" stroke-width="{sw_main:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        f"{accent}"
        f"</g>"
    )


def _flame_tongue_path(
    bx: float,
    by: float,
    height: float,
    half_w: float,
    lean_x: float,
    phase: float,
    seed: int,
) -> str:
    """Organic DBZ/JJK rising S-curve flame-tongue silhouette anchored at (bx, by)."""
    h = max(12.0, height)
    w = max(4.0, half_w)
    sway = math.sin(phase + seed * 0.7) * w * 0.68
    wave_mid = math.cos(phase * 1.3 + seed * 1.1) * w * 0.42
    tip_x = bx + lean_x + sway
    tip_y = by - h
    # Left edge: wide warm belly -> inward S-curve waist -> curling tip
    l_belly_x = bx - w * 1.18 + lean_x * 0.14 + wave_mid * 0.35
    l_belly_y = by - h * 0.24
    l_waist_x = bx - w * 0.52 + lean_x * 0.50 - wave_mid * 0.65
    l_waist_y = by - h * 0.56
    l_neck_x = bx - w * 0.22 + lean_x * 0.84 + sway * 0.45
    l_neck_y = by - h * 0.82
    # Right edge: curling tip -> opposite S-curve lick -> broad flame base
    r_neck_x = bx + w * 0.34 + lean_x * 0.76 + sway * 0.35
    r_neck_y = by - h * 0.78
    r_waist_x = bx + w * 0.76 + lean_x * 0.44 - wave_mid * 0.55
    r_waist_y = by - h * 0.48
    r_belly_x = bx + w * 1.12 + lean_x * 0.16 + wave_mid * 0.30
    r_belly_y = by - h * 0.22
    return (
        f"M {bx - w * 0.82:.2f} {by:.2f} "
        f"Q {l_belly_x:.2f} {l_belly_y:.2f} {l_waist_x:.2f} {l_waist_y:.2f} "
        f"Q {l_neck_x:.2f} {l_neck_y:.2f} {tip_x:.2f} {tip_y:.2f} "
        f"Q {r_neck_x:.2f} {r_neck_y:.2f} {r_waist_x:.2f} {r_waist_y:.2f} "
        f"Q {r_belly_x:.2f} {r_belly_y:.2f} {bx + w * 0.82:.2f} {by:.2f} "
        f"Q {bx:.2f} {by + w * 0.28:.2f} {bx - w * 0.82:.2f} {by:.2f} Z"
    )


def _pebble_polygon_path(cx: float, cy: float, rx: float, ry: float, rot_deg: float, seed: int) -> str:
    """Hand-drawn faceted earth pebble polygon for levitation motes."""
    pts: List[Tuple[float, float]] = []
    n_verts = 6
    for i in range(n_verts):
        ang = rot_deg + i * (360.0 / n_verts) + (_hash01(i, seed) - 0.5) * 22.0
        rad = math.radians(ang)
        scale = _lerp(0.76, 1.16, _hash01(i + 7, seed + 3))
        pts.append((cx + math.cos(rad) * rx * scale, cy + math.sin(rad) * ry * scale))
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"


def _wind_shear_streak_path(
    x0: float,
    y0: float,
    length: float,
    angle_deg: float,
    half_w: float,
    curve_amp: float,
) -> str:
    """Curved tapered anime wind-shear streak ribbon."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    nx, ny = -uy, ux
    x1 = x0 + ux * length
    y1 = y0 + uy * length
    mx = x0 + ux * (length * 0.45) + nx * curve_amp
    my = y0 + uy * (length * 0.45) + ny * curve_amp
    return (
        f"M {x0:.2f} {y0:.2f} "
        f"Q {mx + nx * half_w:.2f} {my + ny * half_w:.2f} {x1:.2f} {y1:.2f} "
        f"Q {mx - nx * half_w:.2f} {my - ny * half_w:.2f} {x0:.2f} {y0:.2f} Z"
    )


def _jagged_arc_path(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    steps: int,
    jitter: float,
    seed: int,
    phase: float,
) -> str:
    """Hand-drawn jagged crayon energy crackle arc from (x0, y0) to (x1, y1)."""
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx = -dy / dist
    ny = dx / dist
    parts = [f"M {x0:.2f} {y0:.2f}"]
    for i in range(1, steps):
        u = i / float(steps)
        env = math.sin(u * math.pi)
        jag = ((_hash01(i, seed) - 0.5) * 2.0 + 0.45 * math.sin(u * 9.0 + phase)) * jitter * env
        px = x0 + dx * u + nx * jag
        py = y0 + dy * u + ny * jag
        parts.append(f"L {px:.2f} {py:.2f}")
    parts.append(f"L {x1:.2f} {y1:.2f}")
    return " ".join(parts)


def _tapered_needle_path(
    x0: float, y0: float, x1: float, y1: float, half_w: float, belly_u: float = 0.25
) -> str:
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx = -dy / dist
    ny = dx / dist
    bx = x0 + dx * belly_u
    by = y0 + dy * belly_u
    return (
        f"M {x0:.2f} {y0:.2f} "
        f"L {bx + nx * half_w:.2f} {by + ny * half_w:.2f} "
        f"L {x1:.2f} {y1:.2f} "
        f"L {bx - nx * half_w:.2f} {by - ny * half_w:.2f} Z"
    )


def _branching_arc_paths(
    x0: float, y0: float, x1: float, y1: float, steps: int, jitter: float, seed: int, phase: float
) -> Tuple[str, str]:
    """Return (primary_jagged_d, secondary_fork_d) for authentic branching anime lightning."""
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx = -dy / dist
    ny = dx / dist
    pts: List[Tuple[float, float]] = [(x0, y0)]
    for i in range(1, steps):
        u = i / float(steps)
        env = math.sin(u * math.pi)
        jag = ((_hash01(i, seed) - 0.5) * 2.0 + 0.48 * math.sin(u * 9.5 + phase)) * jitter * env
        pts.append((x0 + dx * u + nx * jag, y0 + dy * u + ny * jag))
    pts.append((x1, y1))
    main_d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts)

    # Secondary fork branching from midpoint
    mid_idx = max(1, min(len(pts) - 2, steps // 2))
    mx, my = pts[mid_idx]
    f_sign = 1.0 if (seed % 2 == 0) else -1.0
    f_len = dist * 0.42
    ang = math.atan2(dy, dx) + f_sign * (0.48 + 0.25 * _hash01(seed, 19))
    fx1 = mx + math.cos(ang) * f_len * 0.52 + nx * jitter * 0.32 * f_sign
    fy1 = my + math.sin(ang) * f_len * 0.52 + ny * jitter * 0.32 * f_sign
    fx2 = mx + math.cos(ang) * f_len
    fy2 = my + math.sin(ang) * f_len
    fork_d = f"M {mx:.2f} {my:.2f} L {fx1:.2f} {fy1:.2f} L {fx2:.2f} {fy2:.2f}"
    return main_d, fork_d


def _crayon_stipple_dots(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    count: int,
    color: str,
    seed: int,
    r_min: float = 1.2,
    r_max: float = 3.0,
    opacity: float = 0.45,
    min_frac: float = 0.0,
) -> List[str]:
    """Deterministic warm crayon paper-tooth grain dots distributed in an ellipse.

    When ``min_frac > 0.0``, distributes dots strictly in the outer annulus
    ``[min_frac, 1.0]`` so face-safe center pockets stay completely uncluttered.
    """
    out: List[str] = []
    mf = _clamp(min_frac, 0.0, 0.92)
    mf2 = mf * mf
    for i in range(count):
        ang = _hash01(i, seed) * 2.0 * math.pi
        rad = math.sqrt(_lerp(mf2, 1.0, _hash01(i + 37, seed + 5)))
        px = cx + math.cos(ang) * rx * rad
        py = cy + math.sin(ang) * ry * rad
        dr = _lerp(r_min, r_max, _hash01(i + 91, seed + 11))
        op = opacity * _lerp(0.55, 1.0, _hash01(i + 13, seed + 19))
        out.append(
            f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{dr:.2f}" '
            f'fill="{color}" opacity="{op:.2f}"/>'
        )
    return out


def _calligraphic_contour_layers(
    path_d: str,
    width: float = 2.4,
    opacity: float = 0.78,
    sepia_col: str = INK_SEPIA,
    ink_col: str = INK,
    dash: str = "26 7 11 5",
    accent_col: str = "",
) -> List[str]:
    """Hand-drawn warm-sepia calligraphic ink contour stroke stack.

    Pairs a tapered broken sepia crayon contour with a finer deep-ink
    structural stroke (and optional warm golden-amber catchlight) for authentic
    storybook anime line depth.
    """
    w = max(0.8, width)
    op = _clamp01(opacity)
    layers = [
        f'<path d="{path_d}" fill="none" stroke="{sepia_col}" stroke-width="{w * 1.48:.2f}" '
        f'stroke-dasharray="{dash}" stroke-linecap="round" stroke-linejoin="round" opacity="{op * 0.72:.2f}"/>',
        f'<path d="{path_d}" fill="none" stroke="{ink_col}" stroke-width="{w * 0.82:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{op * 0.60:.2f}"/>',
    ]
    if accent_col:
        layers.append(
            f'<path d="{path_d}" fill="none" stroke="{accent_col}" stroke-width="{max(0.8, w * 0.48):.2f}" '
            f'stroke-dasharray="16 10 6 8" stroke-linecap="round" opacity="{op * 0.85:.2f}"/>'
        )
    return layers


def _silhouette_safe_radial_grad(
    grad_id: str,
    amber_col: str = GOLD_LIGHT,
    vermilion_col: str = VERMILION,
    indigo_col: str = TWILIGHT_INDIGO,
    core_col: str = CREAM_CORE,
    core_opacity: float = 0.14,
    bloom_opacity: float = 0.54,
    cy_pct: str = "50%",
) -> List[str]:
    """Multi-tier golden-amber / vermilion / indigo radial gradient with
    silhouette-safe inner radial falloff (calm low-opacity 0-24% center so
    deities in the middle remain crystal clear, blooming outward into warm
    golden-amber -> vermilion -> twilight-indigo).
    """
    c_op = _clamp01(core_opacity)
    b_op = _clamp01(bloom_opacity)
    return [
        f'    <radialGradient id="{grad_id}" cx="50%" cy="{cy_pct}" r="52%">',
        f'      <stop offset="0%" stop-color="{core_col}" stop-opacity="{c_op:.2f}"/>',
        f'      <stop offset="22%" stop-color="{amber_col}" stop-opacity="{min(0.95, c_op * 1.35):.2f}"/>',
        f'      <stop offset="48%" stop-color="{amber_col}" stop-opacity="{b_op:.2f}"/>',
        f'      <stop offset="70%" stop-color="{vermilion_col}" stop-opacity="{b_op * 0.64:.2f}"/>',
        f'      <stop offset="88%" stop-color="{indigo_col}" stop-opacity="{b_op * 0.36:.2f}"/>',
        f'      <stop offset="100%" stop-color="{indigo_col}" stop-opacity="0.0"/>',
        "    </radialGradient>",
    ]

def _silhouette_safe_center_grad(
    grad_id: str,
    plum_col: str = NEBULA_PLUM,
    edge_opacity: float = 0.0,
    center_opacity: float = 0.24,
) -> List[str]:
    """Calm, low-clutter warm indigo-plum central cushion (0-38% radius) so
    fighters standing inside a cosmic domain or mist stay 100% legible."""
    c_op = _clamp01(center_opacity)
    e_op = _clamp01(edge_opacity)
    return [
        f'    <radialGradient id="{grad_id}" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{plum_col}" stop-opacity="{c_op:.2f}"/>',
        f'      <stop offset="32%" stop-color="{plum_col}" stop-opacity="{c_op * 0.72:.2f}"/>',
        f'      <stop offset="56%" stop-color="{plum_col}" stop-opacity="{c_op * 0.22:.2f}"/>',
        f'      <stop offset="100%" stop-color="{plum_col}" stop-opacity="{e_op:.2f}"/>',
        "    </radialGradient>",
    ]


def _nebula_cloud_curl_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    start_deg: float,
    sweep_deg: float,
    max_w: float,
    phase: float,
    seed: int,
    steps: int = 16,
) -> Tuple[str, str]:
    """Return (ribbon_d, spine_d) for an organic painterly nebula cloud curl."""
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    spine_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        u = i / float(steps)
        ang_deg = start_deg + sweep_deg * u
        rad = math.radians(ang_deg)
        # Gentle spiral swell + painterly cloud billow
        billow = 1.0 + 0.075 * math.sin(u * math.pi * 3.0 + phase + seed * 0.6)
        radial_drift = 0.92 + 0.14 * u
        sx = cx + math.cos(rad) * rx * radial_drift * billow
        sy = cy + math.sin(rad) * ry * radial_drift * billow
        spine_pts.append((sx, sy))

    for i in range(steps + 1):
        u = i / float(steps)
        sx, sy = spine_pts[i]
        p_prev = spine_pts[max(0, i - 1)]
        p_next = spine_pts[min(steps, i + 1)]
        tx = p_next[0] - p_prev[0]
        ty = p_next[1] - p_prev[1]
        mag = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / mag, tx / mag
        # Tapered painterly cloud profile with soft scalloped lobes
        lobe = 1.0 + 0.28 * math.sin(u * math.pi * 4.0 + seed * 1.3)
        hw = max_w * math.sin(u * math.pi) * lobe
        top_pts.append((sx + nx * hw * 1.12, sy + ny * hw * 1.12))
        bot_pts.append((sx - nx * hw * 0.88, sy - ny * hw * 0.88))

    ribbon_d = _ribbon_polygon_path(top_pts, bot_pts)
    spine_d = "M " + " L ".join(f"{pt[0]:.2f} {pt[1]:.2f}" for pt in spine_pts[1:-1])
    return ribbon_d, spine_d


def _painterly_nebula_curls(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int,
    count: int = 6,
    inner_frac: float = 0.62,
    outer_frac: float = 0.96,
    plum_col: str = NEBULA_PLUM,
    gold_col: str = GOLD_ANTIQUE_RICH,
    saffron_col: str = SAFFRON_RICH,
    ivory_col: str = PARCHMENT_IVORY,
    opacity_scale: float = 1.0,
) -> List[str]:
    """Layered warm-crayon painterly nebula cloud curls framing a cosmic volume.

    Strictly stays in [inner_frac, outer_frac] of (rx, ry) so the central
    fighter silhouette pocket stays 100% uncluttered.
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.2, 1.4)
    n = max(2, int(count))
    for i in range(n):
        frac_r = _lerp(inner_frac, outer_frac, (i % 3) / 2.0)
        crx = rx * frac_r
        cry = ry * frac_r
        dir_s = 1.0 if (i % 2 == 0) else -1.0
        start_deg = (i / float(n)) * 360.0 + dir_s * (t_val * 28.0)
        sweep_deg = dir_s * _lerp(62.0, 108.0, _hash01(i, seed_base + 7))
        max_w = min(rx, ry) * _lerp(0.085, 0.145, _hash01(i + 3, seed_base + 13))
        phase = t_val * math.tau + i * 1.4

        outer_d, spine_d = _nebula_cloud_curl_path(
            cx, cy, crx, cry, start_deg, sweep_deg, max_w * 1.28, phase, seed_base + i * 5
        )
        mid_d, _ = _nebula_cloud_curl_path(
            cx, cy, crx * 0.99, cry * 0.99, start_deg + dir_s * 6.0, sweep_deg * 0.84,
            max_w * 0.72, phase + 0.5, seed_base + i * 5 + 17
        )

        # 1. Warm indigo-plum nebula shadow billow
        elems.append(
            f'<path d="{outer_d}" fill="{plum_col}" stroke="{INK_SEPIA}" '
            f'stroke-width="1.6" stroke-dasharray="18 7 8 5" stroke-linecap="round" '
            f'opacity="{min(0.90, 0.56 * op_sc):.2f}"/>'
        )
        # 2. Sculpted antique-gold / saffron warm nebula mid-curl
        mid_col = gold_col if (i % 2 == 0) else saffron_col
        elems.append(
            f'<path d="{mid_d}" fill="{mid_col}" opacity="{min(0.86, 0.42 * op_sc):.2f}"/>'
        )
        # 3. Delicate warm-ivory sunlit rim filament along curl spine
        elems.append(
            f'<path d="{spine_d}" fill="none" stroke="{ivory_col}" '
            f'stroke-width="1.35" stroke-dasharray="14 8 6 7" stroke-linecap="round" '
            f'opacity="{min(0.92, 0.58 * op_sc):.2f}"/>'
        )
        # 4. Warm crayon dust motes along the nebula ridge
        for m in range(3):
            u_m = 0.22 + m * 0.28
            m_ang = math.radians(start_deg + sweep_deg * u_m)
            mx = cx + math.cos(m_ang) * crx * (0.94 + 0.10 * u_m)
            my = cy + math.sin(m_ang) * cry * (0.94 + 0.10 * u_m)
            mr = _lerp(1.2, 2.5, _hash01(i * 5 + m, seed_base + 41))
            mcol = ivory_col if (m % 2 == 0) else gold_col
            elems.append(
                f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{mr:.2f}" '
                f'fill="{mcol}" opacity="{min(0.92, 0.68 * op_sc):.2f}"/>'
            )
    return elems


def _concentric_yantra_geometry(
    cx: float,
    cy: float,
    r_outer: float,
    t_val: float,
    x_scale: float = 1.0,
    y_squash: float = 1.0,
    gold_col: str = GOLD_ANTIQUE_RICH,
    saffron_col: str = SAFFRON_RICH,
    ivory_col: str = PARCHMENT_IVORY,
    ink_col: str = INK_SEPIA,
    outer_safe_frac: float = 0.50,
    include_bhupura: bool = True,
    opacity_scale: float = 1.0,
) -> List[str]:
    """Deeper concentric Sanskrit-inspired golden yantra geometry (v53).

    All high-contrast geometric filigree (Bhupura 4-gated outer portal brackets,
    concentric Sri-Yantra outer chevron crown, radial nakshatra spokes, and
    cardinal Bindu jewels) stays outside ``outer_safe_frac * r_outer`` so a
    fighter standing in the center remains 100% legible.
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.2, 1.3)
    rx = r_outer * x_scale
    ry = r_outer * y_squash
    rot_cw = (t_val * 36.0) % 360.0
    rot_ccw = (-t_val * 28.0) % 360.0

    def _pt(frac: float, deg: float) -> Tuple[float, float]:
        rad = math.radians(deg)
        return cx + math.cos(rad) * rx * frac, cy + math.sin(rad) * ry * frac

    # 1. Outer & mid concentric golden yantra tracks (framing outer_safe_frac..0.96)
    r_in_track = max(0.46, outer_safe_frac)
    r_mid_track = _lerp(r_in_track, 0.94, 0.52)
    r_out_track = 0.94

    for frac, sw_g, dash_g, op_g in (
        (r_out_track, 2.2, "", 0.86),
        (r_mid_track, 1.5, "18 6 7 5", 0.78),
        (r_in_track, 1.25, "10 6", 0.58),
    ):
        ring_d = _wobble_ellipse_path(
            cx, cy, rx * frac, ry * frac, segments=40, amp=1.35, phase=t_val * 5.0 + frac * 4.0
        )
        elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{ink_col}" '
            f'stroke-width="{sw_g + 1.8:.2f}" opacity="{op_g * 0.55 * op_sc:.2f}"/>'
        )
        dash_attr = f' stroke-dasharray="{dash_g}"' if dash_g else ""
        elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{gold_col}" '
            f'stroke-width="{sw_g:.2f}"{dash_attr} stroke-linecap="round" '
            f'opacity="{op_g * op_sc:.2f}"/>'
        )

    # 2. Concentric Sri-Yantra outer chevron crown (12 alternating golden-saffron apexes)
    chevron_n = 12
    for i in range(chevron_n):
        ang = rot_cw + i * (360.0 / chevron_n)
        half_step = 360.0 / (chevron_n * 2.15)
        p_l = _pt(r_mid_track, ang - half_step)
        p_tip = _pt(r_out_track * 0.99, ang)
        p_r = _pt(r_mid_track, ang + half_step)
        chev_d = f"M {p_l[0]:.2f} {p_l[1]:.2f} L {p_tip[0]:.2f} {p_tip[1]:.2f} L {p_r[0]:.2f} {p_r[1]:.2f}"
        c_col = gold_col if (i % 2 == 0) else saffron_col
        elems.append(
            f'<path d="{chev_d}" fill="none" stroke="{ink_col}" '
            f'stroke-width="2.6" stroke-linejoin="round" opacity="{0.52 * op_sc:.2f}"/>'
        )
        elems.append(
            f'<path d="{chev_d}" fill="none" stroke="{c_col}" '
            f'stroke-width="1.45" stroke-linejoin="round" opacity="{0.86 * op_sc:.2f}"/>'
        )
        # Inner counter-rotating subtle chevron between r_in_track and r_mid_track
        ang_in = rot_ccw + i * (360.0 / chevron_n) + 15.0
        q_l = _pt(r_in_track, ang_in - half_step * 0.85)
        q_tip = _pt(r_mid_track * 0.98, ang_in)
        q_r = _pt(r_in_track, ang_in + half_step * 0.85)
        in_d = f"M {q_l[0]:.2f} {q_l[1]:.2f} L {q_tip[0]:.2f} {q_tip[1]:.2f} L {q_r[0]:.2f} {q_r[1]:.2f}"
        elems.append(
            f'<path d="{in_d}" fill="none" stroke="{ivory_col}" '
            f'stroke-width="1.05" stroke-linejoin="round" opacity="{0.52 * op_sc:.2f}"/>'
        )

    # 3. Radial nakshatra spokes confined strictly to the outer ring band
    spoke_n = 24
    for i in range(spoke_n):
        ang = rot_ccw * 0.5 + i * (360.0 / spoke_n)
        x0_s, y0_s = _pt(r_mid_track, ang)
        x1_s, y1_s = _pt(r_out_track, ang)
        elems.append(
            f'<line x1="{x0_s:.2f}" y1="{y0_s:.2f}" x2="{x1_s:.2f}" y2="{y1_s:.2f}" '
            f'stroke="{gold_col}" stroke-width="1.0" opacity="{0.54 * op_sc:.2f}"/>'
        )

    # 4. Outer Bhupura 4-gated sacred cardinal portal brackets
    if include_bhupura:
        for k in range(4):
            base_ang = k * 90.0 + rot_cw * 0.25
            # Stepped sacred temple gate bracket spanning +/-11 deg around each cardinal
            p1 = _pt(0.93, base_ang - 13.0)
            p2 = _pt(0.99, base_ang - 13.0)
            p3 = _pt(0.99, base_ang - 6.0)
            p4 = _pt(1.045, base_ang - 6.0)
            p5 = _pt(1.045, base_ang + 6.0)
            p6 = _pt(0.99, base_ang + 6.0)
            p7 = _pt(0.99, base_ang + 13.0)
            p8 = _pt(0.93, base_ang + 13.0)
            gate_d = (
                f"M {p1[0]:.2f} {p1[1]:.2f} L {p2[0]:.2f} {p2[1]:.2f} "
                f"L {p3[0]:.2f} {p3[1]:.2f} L {p4[0]:.2f} {p4[1]:.2f} "
                f"L {p5[0]:.2f} {p5[1]:.2f} L {p6[0]:.2f} {p6[1]:.2f} "
                f"L {p7[0]:.2f} {p7[1]:.2f} L {p8[0]:.2f} {p8[1]:.2f}"
            )
            elems.append(
                f'<path d="{gate_d}" fill="none" stroke="{ink_col}" '
                f'stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round" opacity="{0.66 * op_sc:.2f}"/>'
            )
            elems.append(
                f'<path d="{gate_d}" fill="none" stroke="{gold_col}" '
                f'stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" opacity="{0.92 * op_sc:.2f}"/>'
            )
            elems.append(
                f'<path d="{gate_d}" fill="none" stroke="{ivory_col}" '
                f'stroke-width="0.8" stroke-linejoin="round" stroke-linecap="round" opacity="{0.76 * op_sc:.2f}"/>'
            )

    # 5. Eight cardinal & intercardinal Bindu jewels
    for k in range(8):
        b_ang = k * 45.0 + rot_cw * 0.25
        bx, by = _pt(r_out_track, b_ang)
        br = max(2.2, min(rx, ry) * (0.026 if k % 2 == 0 else 0.018))
        elems.append(
            f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br * 1.45:.2f}" '
            f'fill="{saffron_col}" opacity="{0.42 * op_sc:.2f}"/>'
        )
        elems.append(
            f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br:.2f}" '
            f'fill="{gold_col}" stroke="{ink_col}" stroke-width="1.0" opacity="{0.92 * op_sc:.2f}"/>'
        )
        elems.append(
            f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br * 0.45:.2f}" '
            f'fill="{ivory_col}" opacity="{0.94 * op_sc:.2f}"/>'
        )
    return elems





def _boil_12hz_step(t: float, steps_per_cycle: int = 36) -> int:
    """Quantize continuous phase ``t`` onto discrete 12 Hz on-twos steps (NaN/Inf-safe).

    With a 3.0 s animation loop (72 frames @ 24 fps), 36 steps equals exact
    12 Hz on-twos organic hand-drawn boil.
    """
    tf = _finite_t(t)
    n = max(1, int(steps_per_cycle))
    frac = tf - math.floor(tf)
    return int(math.floor(frac * n)) % n


def _boil_12hz_jitter(idx: int, step: int, seed: int = 1, amp: float = 1.0) -> float:
    """Deterministic signed 12 Hz hand-drawn boil offset in ``[-amp, +amp]``."""
    h = _hash01(idx * 31 + step * 17, seed + (step % 7) * 13)
    return (h * 2.0 - 1.0) * _finite(amp, 1.0)


def _tapered_brush_arc_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    start_deg: float,
    sweep_deg: float,
    max_w: float,
    boil_step: int = 0,
    seed: int = 1,
    steps: int = 18,
) -> str:
    """Build a tapered calligraphic sepia-ink brushwork arc polygon along an ellipse."""
    n = max(6, int(steps))
    w_max = max(0.8, _finite(max_w, 2.6))
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    for i in range(n + 1):
        u = i / float(n)
        ang = math.radians(start_deg + sweep_deg * u)
        ca, sa = math.cos(ang), math.sin(ang)
        tremor = _boil_12hz_jitter(i, boil_step, seed=seed, amp=0.95) * math.sin(u * math.pi)
        px = cx + (rx + tremor) * ca
        py = cy + (ry + tremor * (ry / max(1.0, rx))) * sa
        # Outward unit normal on ellipse
        nx_raw = ca / max(1.0, rx)
        ny_raw = sa / max(1.0, ry)
        nmag = math.hypot(nx_raw, ny_raw) or 1.0
        nx, ny = nx_raw / nmag, ny_raw / nmag
        # Tapered calligraphy profile: pointed tips, organic brush belly
        taper = math.sin(u * math.pi) ** 0.85
        press = 1.0 + 0.18 * math.sin(u * math.pi * 3.0 + seed * 0.7)
        hw = w_max * 0.5 * taper * press
        top_pts.append((px + nx * hw, py + ny * hw))
        bot_pts.append((px - nx * hw, py - ny * hw))
    return _ribbon_polygon_path(top_pts, bot_pts)


def _face_safe_radial_falloff_grad(
    grad_id: str,
    slate_col: str = INDIGO_SLATE,
    plum_col: str = NEBULA_PLUM,
    inner_alpha: float = 0.05,
    mid_alpha: float = 0.13,
) -> List[str]:
    """Crisp, low-alpha center-face falloff cushion (0-46% radius) keeping deity
    faces, tilaks, and mukuta crowns 100% legible without muddy central washout."""
    ia = _clamp01(inner_alpha)
    ma = _clamp01(mid_alpha)
    return [
        f'    <radialGradient id="{grad_id}" cx="50%" cy="48%" r="50%">',
        f'      <stop offset="0%" stop-color="{slate_col}" stop-opacity="{ia:.2f}"/>',
        f'      <stop offset="30%" stop-color="{plum_col}" stop-opacity="{ma * 0.65:.2f}"/>',
        f'      <stop offset="56%" stop-color="{slate_col}" stop-opacity="{ma:.2f}"/>',
        f'      <stop offset="82%" stop-color="{plum_col}" stop-opacity="{ia * 0.60:.2f}"/>',
        f'      <stop offset="100%" stop-color="{slate_col}" stop-opacity="0.0"/>',
        "    </radialGradient>",
    ]

def _resolve_face_clearance(
    face_safe: bool,
    face_clearance_ratio: float,
    default: float = 0.42,
) -> float:
    """Resolve effective face-safe center pocket radius ratio (0.0 when disabled)."""
    if not face_safe:
        return 0.0
    return _clamp(_finite(face_clearance_ratio, default), 0.18, 0.72)


def _variable_weight_sepia_taper_path(
    pts: Sequence[Tuple[float, float]],
    max_w: float = 3.8,
    min_w: float = 0.45,
    boil_step: int = 0,
    seed: int = 1,
    jitter_amp: float = 0.95,
    wave_freq: float = 2.5,
) -> str:
    """Build a variable-weight calligraphic warm-sepia ink taper ribbon along ``pts``.

    Applies pointed calligraphy entry/exit tapers, organic brush-pressure swells,
    and quantized 12 Hz on-twos crayon boil tremor along the local normal.
    """
    n = len(pts)
    if n < 2:
        return ""
    w_max = max(0.8, _finite(max_w, 3.8))
    w_min = max(0.15, min(w_max * 0.5, _finite(min_w, 0.45)))
    j_amp = max(0.0, _finite(jitter_amp, 0.95))
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    for i in range(n):
        u = i / float(max(1, n - 1))
        px, py = pts[i]
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        tx = p_next[0] - p_prev[0]
        ty = p_next[1] - p_prev[1]
        mag = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / mag, tx / mag
        env = math.sin(u * math.pi)
        tremor = _boil_12hz_jitter(i, boil_step, seed=seed, amp=j_amp) * env
        taper = (env ** 0.78)
        press = (
            0.78
            + 0.30 * math.sin(u * math.pi * wave_freq + seed * 0.7)
            + 0.14 * math.cos(u * math.pi * (wave_freq + 2.0) - seed * 1.1)
        )
        hw = 0.5 * (w_min + (w_max - w_min) * taper * max(0.25, press))
        cx_p = px + nx * tremor
        cy_p = py + ny * tremor
        top_pts.append((cx_p + nx * hw, cy_p + ny * hw))
        bot_pts.append((cx_p - nx * hw, cy_p - ny * hw))
    return _ribbon_polygon_path(top_pts, bot_pts)


def _clip_segment_outside_circle(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    cx: float,
    cy: float,
    r_clear: float,
) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Split segment ``p0 -> p1`` into 0, 1, or 2 sub-segments strictly outside circle."""
    if r_clear <= 0.0:
        return [(p0, p1)]
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    a = dx * dx + dy * dy
    if a < 1e-6:
        return []
    fx = p0[0] - cx
    fy = p0[1] - cy
    b = 2.0 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r_clear * r_clear
    disc = b * b - 4.0 * a * c
    if disc <= 0.0:
        # Either completely outside or completely inside
        if c >= 0.0:
            return [(p0, p1)]
        return []
    sqrt_d = math.sqrt(disc)
    u1 = (-b - sqrt_d) / (2.0 * a)
    u2 = (-b + sqrt_d) / (2.0 * a)
    if u2 <= 0.0 or u1 >= 1.0:
        return [(p0, p1)]
    segs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    if u1 > 0.01:
        segs.append((p0, (p0[0] + dx * u1, p0[1] + dy * u1)))
    if u2 < 0.99:
        segs.append(((p0[0] + dx * u2, p0[1] + dy * u2), p1))
    return segs


def _yantra_star_face_safe_paths(
    cx: float,
    cy: float,
    r: float,
    rot_deg: float,
    r_clear: float,
) -> Tuple[str, str]:
    """Return Shatkona triangle SVG paths cleanly clipped outside ``r_clear``."""
    if r_clear <= 0.0:
        return _yantra_star_paths(cx, cy, r, rot_deg)
    tri_up = [_polar(cx, cy, r, rot_deg - 90.0 + i * 120.0) for i in range(3)]
    tri_dn = [_polar(cx, cy, r, rot_deg + 90.0 + i * 120.0) for i in range(3)]

    def _clip_tri(verts: Sequence[Tuple[float, float]]) -> str:
        parts: List[str] = []
        for i in range(3):
            a_pt = verts[i]
            b_pt = verts[(i + 1) % 3]
            for s0, s1 in _clip_segment_outside_circle(a_pt, b_pt, cx, cy, r_clear):
                parts.append(f"M {s0[0]:.2f} {s0[1]:.2f} L {s1[0]:.2f} {s1[1]:.2f}")
        return " ".join(parts)

    return _clip_tri(tri_up), _clip_tri(tri_dn)


def _face_safe_pocket_grad(
    grad_id: str,
    ivory_col: str = PARCHMENT_IVORY,
    gold_col: str = GOLD_LIGHT,
    slate_col: str = INDIGO_SLATE,
) -> List[str]:
    """Luminous, calm face-safe center pocket cushion with soft warm halo rim.

    Keeps inner 0-72% alpha whisper-low so deity eyes, tilaks, and crowns read
    with crisp luminous clarity, then transitions gently into a warm storybook
    parchment-gold framing rim at 88-100%.
    """
    return [
        f'    <radialGradient id="{grad_id}" cx="50%" cy="48%" r="50%">',
        f'      <stop offset="0%" stop-color="{ivory_col}" stop-opacity="0.06"/>',
        f'      <stop offset="56%" stop-color="{slate_col}" stop-opacity="0.04"/>',
        f'      <stop offset="82%" stop-color="{gold_col}" stop-opacity="0.14"/>',
        f'      <stop offset="94%" stop-color="{ivory_col}" stop-opacity="0.18"/>',
        f'      <stop offset="100%" stop-color="{slate_col}" stop-opacity="0.0"/>',
        "    </radialGradient>",
    ]


def _face_safe_pocket_overlay(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    grad_id: str,
    boil_step: int = 0,
    seed: int = 700,
    rim_col: str = PARCHMENT_IVORY,
    sepia_col: str = INK_SEPIA,
    gold_col: str = GOLD_ANTIQUE_RICH,
) -> List[str]:
    """Luminous face-safe center pocket cushion + delicate tapered calligraphic rim arcs."""
    elems: List[str] = [
        f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="url(#{grad_id})"/>',
    ]
    # Four delicate tapered brush arcs framing the pocket perimeter with 12 Hz boil
    for k in range(4):
        s_deg = k * 90.0 + 14.0 + _boil_12hz_jitter(k, boil_step, seed + 3, 1.4)
        sw_deg = 62.0
        sepia_d = _tapered_brush_arc_path(
            cx, cy, rx * 1.03, ry * 1.03, s_deg, sw_deg,
            max_w=2.3, boil_step=boil_step, seed=seed + k * 7, steps=14,
        )
        ivory_d = _tapered_brush_arc_path(
            cx, cy, rx * 1.01, ry * 1.01, s_deg + 4.0, sw_deg - 8.0,
            max_w=1.25, boil_step=boil_step, seed=seed + k * 7 + 3, steps=14,
        )
        elems.append(f'<path d="{sepia_d}" fill="{sepia_col}" opacity="0.46"/>')
        elems.append(f'<path d="{ivory_d}" fill="{rim_col if k % 2 == 0 else gold_col}" opacity="0.58"/>')
    return elems



def _cosmic_crescent_arcs_and_motes(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int = 1200,
    inner_safe_frac: float = 0.62,
    outer_frac: float = 1.08,
    arc_count: int = 4,
    mote_count: int = 12,
    opacity_scale: float = 1.0,
) -> List[str]:
    """v60 Track B outer cosmic crescent arcs, tapered sepia-ink brushwork rims,
    and 12 Hz on-twos boiling constellation motes.

    Strictly stays outside ``inner_safe_frac`` so central deity faces and crowns
    remain crystal clear across front, 3/4, and side views. Glows warmly in
    indigo-slate (#32405a), antique gold (#d49a38), saffron (#e89c30), and
    parchment ivory (#faf2dc).
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.25, 1.35)
    t_safe = _finite_t(t_val)
    boil_step = _boil_12hz_step(t_safe, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    n_arcs = max(2, int(arc_count))
    r_min = max(0.56, _finite(inner_safe_frac, 0.62))
    r_max_f = max(r_min + 0.14, _finite(outer_frac, 1.08))

    # 1. Sweeping cosmic crescent arcs + tapered sepia-ink brushwork rims
    for i in range(n_arcs):
        frac = _lerp(r_min + 0.16, r_max_f, (i % 3) / 2.0)
        arx = rx * frac
        ary = ry * frac
        dir_s = 1.0 if (i % 2 == 0) else -1.0
        start_deg = (i * (360.0 / n_arcs)) + dir_s * (t_safe * 30.0) + _boil_12hz_jitter(i, boil_step, seed_base + 3, 1.2)
        sweep_deg = dir_s * _lerp(66.0, 108.0, _hash01(i, seed_base + 11))
        base_w = min(rx, ry) * _lerp(0.038, 0.064, _hash01(i + 2, seed_base + 19))

        # Indigo-slate outer cosmic crescent shadow mantle
        slate_d = _tapered_brush_arc_path(
            cx, cy, arx * 1.02, ary * 1.02, start_deg - dir_s * 4.0, sweep_deg * 1.08,
            base_w * 1.85, boil_step=boil_step, seed=seed_base + i * 13 + 1,
        )
        elems.append(
            f'<path d="{slate_d}" fill="{INDIGO_SLATE}" opacity="{min(0.88, 0.56 * op_sc):.2f}"/>'
        )
        # Tapered warm sepia-ink calligraphic brushwork rim
        sepia_d = _tapered_brush_arc_path(
            cx, cy, arx * 1.01, ary * 1.01, start_deg, sweep_deg,
            base_w * 1.15, boil_step=boil_step, seed=seed_base + i * 13 + 5,
        )
        elems.append(
            f'<path d="{sepia_d}" fill="{INK_SEPIA}" opacity="{min(0.90, 0.72 * op_sc):.2f}"/>'
        )
        # Luminous antique-gold / saffron cosmic crescent body
        c_col = GOLD_ANTIQUE_RICH if (i % 2 == 0) else SAFFRON_RICH
        gold_d = _tapered_brush_arc_path(
            cx, cy, arx * 0.99, ary * 0.99, start_deg + dir_s * 5.0, sweep_deg * 0.86,
            base_w * 0.72, boil_step=boil_step, seed=seed_base + i * 13 + 9,
        )
        elems.append(
            f'<path d="{gold_d}" fill="{c_col}" opacity="{min(0.92, 0.80 * op_sc):.2f}"/>'
        )
        # Parchment-ivory sunlit crescent highlight filament
        ivory_d = _tapered_brush_arc_path(
            cx, cy, arx * 0.985, ary * 0.985, start_deg + dir_s * 12.0, sweep_deg * 0.64,
            max(1.2, base_w * 0.28), boil_step=boil_step, seed=seed_base + i * 13 + 11,
        )
        elems.append(
            f'<path d="{ivory_d}" fill="{PARCHMENT_IVORY}" opacity="{min(0.95, 0.86 * op_sc):.2f}"/>'
        )

    # 2. Outer constellation motes with 12 Hz on-twos organic star boil
    n_motes = max(4, int(mote_count))
    mote_pts: List[Tuple[float, float]] = []
    for m in range(n_motes):
        ang = (m / float(n_motes)) * 360.0 + _hash01(m, seed_base + 47) * 24.0 + t_safe * 18.0
        rad = math.radians(ang)
        r_f = _lerp(r_min + 0.08, r_max_f + 0.02, _hash01(m + 5, seed_base + 53))
        jx = _boil_12hz_jitter(m, boil_step, seed_base + 61, amp=1.4)
        jy = _boil_12hz_jitter(m + 9, boil_step, seed_base + 67, amp=1.4)
        mx = cx + math.cos(rad) * rx * r_f + jx
        my = cy + math.sin(rad) * ry * r_f + jy
        mote_pts.append((mx, my))

        # 12 Hz quantized star twinkle
        tw = 0.50 + 0.50 * math.sin(boil_t * 6.0 * math.pi + m * 1.45)
        op_m = _lerp(0.42, 0.94, tw) * op_sc
        if m % 3 == 0:
            sz = _lerp(3.6, 7.2, _hash01(m + 11, seed_base + 73)) * (0.72 + 0.36 * tw)
            rot_m = m * 23.0 + boil_step * 4.0
            sp_d = _sparkle_star_path(mx, my, sz, sz * 0.30, rot_deg=rot_m)
            elems.append(
                f'<path d="{sp_d}" fill="{PARCHMENT_IVORY}" stroke="{GOLD_ANTIQUE_RICH}" '
                f'stroke-width="0.85" opacity="{min(0.96, op_m):.2f}"/>'
            )
        else:
            dr = _lerp(1.5, 3.2, _hash01(m + 15, seed_base + 79)) * (0.78 + 0.30 * tw)
            mcol = PARCHMENT_IVORY if (m % 3 == 1) else (GOLD_ANTIQUE_RICH if (m % 2 == 0) else SAFFRON_RICH)
            elems.append(
                f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{dr * 1.65:.2f}" '
                f'fill="{INDIGO_SLATE}" opacity="{min(0.55, op_m * 0.42):.2f}"/>'
            )
            elems.append(
                f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{dr:.2f}" '
                f'fill="{mcol}" stroke="{INK_SEPIA}" stroke-width="0.6" opacity="{min(0.95, op_m):.2f}"/>'
            )

    # Delicate constellation links connecting nearby outer motes (never crossing center)
    for m in range(0, len(mote_pts) - 1, 2):
        x0_m, y0_m = mote_pts[m]
        x1_m, y1_m = mote_pts[m + 1]
        if math.hypot(x1_m - x0_m, y1_m - y0_m) < max(rx, ry) * 0.65:
            elems.append(
                f'<line x1="{x0_m:.2f}" y1="{y0_m:.2f}" x2="{x1_m:.2f}" y2="{y1_m:.2f}" '
                f'stroke="{GOLD_ANTIQUE_RICH}" stroke-width="0.95" stroke-dasharray="5 4" '
                f'opacity="{min(0.76, 0.56 * op_sc):.2f}"/>'
            )
    return elems


def _dry_brush_star_stipples(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int = 1500,
    count: int = 20,
    min_frac: float = 0.60,
    max_frac: float = 1.06,
    opacity_scale: float = 1.0,
) -> List[str]:
    """v78 Track B dry-brush warm-indigo & antique-gold star stipple clusters.

    Distributes organic crayon tooth flecks strictly outside ``min_frac`` so
    central fighters and faces remain 100% crisp and unmuddied.
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.20, 1.30)
    boil_step = _boil_12hz_step(_finite_t(t_val), steps_per_cycle=36)
    boil_t = boil_step / 36.0
    mf = _clamp(min_frac, 0.0, 0.92)
    xf = max(mf + 0.08, _clamp(max_frac, 0.25, 1.15))
    n = max(4, int(count))
    for i in range(n):
        ang = _hash01(i, seed_base + 3) * math.tau + _finite_t(t_val) * 0.22
        rf = _lerp(mf, xf, _hash01(i + 7, seed_base + 11))
        jx = _boil_12hz_jitter(i, boil_step, seed_base + 17, 1.1)
        jy = _boil_12hz_jitter(i + 5, boil_step, seed_base + 23, 1.1)
        px = cx + math.cos(ang) * rx * rf + jx
        py = cy + math.sin(ang) * ry * rf + jy
        tw = 0.58 + 0.42 * math.sin(boil_t * 6.0 * math.pi + i * 1.25)
        r_dot = _lerp(1.0, 2.5, _hash01(i + 13, seed_base + 29))
        if i % 4 == 0:
            col = INDIGO_SLATE
            op = 0.42 * op_sc * tw
        elif i % 4 == 1:
            col = GOLD_ANTIQUE_RICH
            op = 0.62 * op_sc * tw
        elif i % 4 == 2:
            col = PARCHMENT_IVORY
            op = 0.72 * op_sc * tw
        else:
            col = GOLD_LIGHT
            op = 0.54 * op_sc * tw
        elems.append(
            f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{r_dot:.2f}" '
            f'fill="{col}" opacity="{_clamp(op, 0.08, 0.88):.2f}"/>'
        )
        # Companion dry-brush micro-fleck for hand-drawn crayon texture
        if i % 3 == 0:
            fx = px + (_hash01(i + 19, seed_base + 31) - 0.5) * 6.5
            fy = py + (_hash01(i + 23, seed_base + 37) - 0.5) * 5.0
            elems.append(
                f'<circle cx="{fx:.2f}" cy="{fy:.2f}" r="{r_dot * 0.58:.2f}" '
                f'fill="{INDIGO_SLATE if i % 2 == 0 else GOLD_ANTIQUE_RICH}" '
                f'opacity="{_clamp(op * 0.65, 0.06, 0.62):.2f}"/>'
            )
    return elems


def _tapered_celestial_filaments(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int = 1600,
    count: int = 5,
    min_frac: float = 0.66,
    max_frac: float = 1.05,
    opacity_scale: float = 1.0,
) -> List[str]:
    """v78 Track B tapered celestial energy filaments framing outer ellipses.

    Renders graceful warm-sepia backed, antique-gold / parchment-ivory tapered
    filaments strictly outside ``min_frac`` to preserve center face clarity.
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.20, 1.30)
    t_safe = _finite_t(t_val)
    boil_step = _boil_12hz_step(t_safe, steps_per_cycle=36)
    n = max(2, int(count))
    mf = _clamp(min_frac, 0.45, 0.94)
    xf = max(mf + 0.08, _clamp(max_frac, 0.60, 1.14))
    for i in range(n):
        frac = _lerp(mf, xf, (i + 0.5) / float(n))
        frx = rx * frac
        fry = ry * frac
        dir_s = 1.0 if (i % 2 == 0) else -1.0
        s_deg = (i * (360.0 / n)) + dir_s * (t_safe * 42.0) + 18.0
        sw_deg = dir_s * _lerp(42.0, 74.0, _hash01(i, seed_base + 7))
        bw = _clamp(min(rx, ry) * 0.022, 1.6, 3.8)
        sepia_d = _tapered_brush_arc_path(
            cx, cy, frx * 1.008, fry * 1.008, s_deg, sw_deg,
            max_w=bw * 1.35, boil_step=boil_step, seed=seed_base + i * 11 + 1, steps=14,
        )
        gold_d = _tapered_brush_arc_path(
            cx, cy, frx, fry, s_deg + dir_s * 3.0, sw_deg * 0.88,
            max_w=bw * 0.82, boil_step=boil_step, seed=seed_base + i * 11 + 5, steps=14,
        )
        ivory_d = _tapered_brush_arc_path(
            cx, cy, frx * 0.994, fry * 0.994, s_deg + dir_s * 8.0, sw_deg * 0.62,
            max_w=max(0.85, bw * 0.34), boil_step=boil_step, seed=seed_base + i * 11 + 9, steps=12,
        )
        elems.append(f'<path d="{sepia_d}" fill="{INK_SEPIA}" opacity="{_clamp(0.46 * op_sc, 0.10, 0.72):.2f}"/>')
        elems.append(f'<path d="{gold_d}" fill="{GOLD_ANTIQUE_RICH if i % 2 == 0 else SAFFRON_RICH}" opacity="{_clamp(0.74 * op_sc, 0.14, 0.88):.2f}"/>')
        elems.append(f'<path d="{ivory_d}" fill="{PARCHMENT_IVORY}" opacity="{_clamp(0.80 * op_sc, 0.16, 0.92):.2f}"/>')
    return elems


def _soft_depth_rim_ellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int = 1700,
    opacity_scale: float = 1.0,
    ink_col: str = INDIGO_SLATE,
    rim_col: str = GOLD_ANTIQUE_RICH,
) -> List[str]:
    """v82 Track B soft multi-tier warm-indigo & antique-gold depth rim with outer dry-brush tapering."""
    op_sc = _clamp(opacity_scale, 0.20, 1.30)
    boil_step = _boil_12hz_step(_finite_t(t_val), steps_per_cycle=36)
    boil_t = boil_step / 36.0
    rim_d = _wobble_ellipse_path(cx, cy, rx, ry, segments=40, amp=1.6, phase=boil_t * math.tau + seed_base * 0.1)
    elems = [
        f'<path d="{rim_d}" fill="none" stroke="{ink_col}" stroke-width="5.6" opacity="{_clamp(0.18 * op_sc, 0.04, 0.34):.2f}"/>',
        f'<path d="{rim_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="1.95" stroke-dasharray="24 10 10 8" stroke-linecap="round" opacity="{_clamp(0.42 * op_sc, 0.08, 0.64):.2f}"/>',
        f'<path d="{rim_d}" fill="none" stroke="{rim_col}" stroke-width="1.20" stroke-dasharray="18 10" stroke-linecap="round" opacity="{_clamp(0.56 * op_sc, 0.10, 0.76):.2f}"/>',
    ]
    # v82 Outer dry-brush tapered strokes along the perimeter for authentic hand-painted finish
    bw = _clamp(min(rx, ry) * 0.024, 1.5, 3.6)
    for k in range(4):
        s_deg = k * 90.0 + 18.0 + boil_step * 2.5 + _hash01(k, seed_base + 5) * 14.0
        sw_deg = _lerp(36.0, 58.0, _hash01(k + 3, seed_base + 11))
        t_sepia = _tapered_brush_arc_path(
            cx, cy, rx * 1.015, ry * 1.015, s_deg, sw_deg,
            max_w=bw * 1.18, boil_step=boil_step, seed=seed_base + k * 9 + 1, steps=12,
        )
        t_gold = _tapered_brush_arc_path(
            cx, cy, rx * 1.005, ry * 1.005, s_deg + 4.0, sw_deg * 0.78,
            max_w=bw * 0.62, boil_step=boil_step, seed=seed_base + k * 9 + 5, steps=12,
        )
        elems.append(f'<path d="{t_sepia}" fill="{INK_SEPIA}" opacity="{_clamp(0.46 * op_sc, 0.08, 0.68):.2f}"/>')
        elems.append(f'<path d="{t_gold}" fill="{rim_col}" opacity="{_clamp(0.62 * op_sc, 0.10, 0.80):.2f}"/>')
    return elems


def _sepia_ink_filigree_ring(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    t_val: float,
    seed_base: int = 1820,
    scallop_count: int = 16,
    opacity_scale: float = 1.0,
    sepia_col: str = INK_SEPIA,
    gold_col: str = GOLD_ANTIQUE_RICH,
    ivory_col: str = PARCHMENT_IVORY,
) -> List[str]:
    """v82 Track B crisp sepia-ink & antique-gold temple filigree along a foreshortened ellipse.

    Conforms natively to ``(rx, ry)`` so ``high_angle_40`` and ``birdseye_60`` shots
    receive true 2.5D tilted filigree scallops, bindu beads, and dry-brush rim accents
    without cluttering central deity faces or ornate v80 armours.
    """
    elems: List[str] = []
    op_sc = _clamp(opacity_scale, 0.20, 1.25)
    t_safe = _finite_t(t_val)
    boil_step = _boil_12hz_step(t_safe, steps_per_cycle=36)
    n = max(8, int(scallop_count))
    step_rad = math.tau / float(n)
    rot_rad = t_safe * 0.35

    # Delicate continuous scalloped sepia-ink filigree archlets hugging the outer rim
    arch_parts: List[str] = []
    gold_arch_parts: List[str] = []
    bead_elems: List[str] = []
    r_lift = 1.055
    r_gold = 1.032
    for i in range(n):
        a0 = rot_rad + i * step_rad
        a_mid = a0 + 0.5 * step_rad
        a1 = a0 + step_rad
        x0, y0 = cx + rx * math.cos(a0), cy + ry * math.sin(a0)
        xm, ym = cx + rx * r_lift * math.cos(a_mid), cy + ry * r_lift * math.sin(a_mid)
        x1, y1 = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
        arch_parts.append(f"M {x0:.2f} {y0:.2f} Q {xm:.2f} {ym:.2f} {x1:.2f} {y1:.2f}")

        gx0, gy0 = cx + rx * 0.992 * math.cos(a0), cy + ry * 0.992 * math.sin(a0)
        gxm, gym = cx + rx * r_gold * math.cos(a_mid), cy + ry * r_gold * math.sin(a_mid)
        gx1, gy1 = cx + rx * 0.992 * math.cos(a1), cy + ry * 0.992 * math.sin(a1)
        gold_arch_parts.append(f"M {gx0:.2f} {gy0:.2f} Q {gxm:.2f} {gym:.2f} {gx1:.2f} {gy1:.2f}")

        # Alternating warm-sepia outlined antique-gold / parchment-ivory filigree bindu beads
        if i % 2 == 0:
            bx = cx + rx * (r_lift + 0.014) * math.cos(a_mid)
            by = cy + ry * (r_lift + 0.014) * math.sin(a_mid)
            br = _clamp(min(rx, ry) * 0.015, 1.35, 2.75)
            bead_elems.append(
                f'<circle cx="{bx:.2f}" cy="{by:.2f}" r="{br:.2f}" '
                f'fill="{ivory_col if i % 4 == 0 else gold_col}" stroke="{sepia_col}" '
                f'stroke-width="0.75" opacity="{_clamp(0.84 * op_sc, 0.14, 0.92):.2f}"/>'
            )

    elems.append(
        f'<path d="{" ".join(arch_parts)}" fill="none" stroke="{sepia_col}" '
        f'stroke-width="1.45" stroke-linecap="round" opacity="{_clamp(0.68 * op_sc, 0.12, 0.84):.2f}"/>'
    )
    elems.append(
        f'<path d="{" ".join(gold_arch_parts)}" fill="none" stroke="{gold_col}" '
        f'stroke-width="0.95" stroke-linecap="round" opacity="{_clamp(0.76 * op_sc, 0.14, 0.88):.2f}"/>'
    )
    elems.extend(bead_elems)

    # Four subtle outer dry-brush sepia-ink accent tapers framing the filigree crown
    bw = _clamp(min(rx, ry) * 0.020, 1.3, 3.0)
    for k in range(4):
        s_deg = math.degrees(rot_rad) + k * 90.0 + 10.0
        t_d = _tapered_brush_arc_path(
            cx, cy, rx * 1.075, ry * 1.075, s_deg, 46.0,
            max_w=bw, boil_step=boil_step, seed=seed_base + k * 13, steps=12,
        )
        elems.append(
            f'<path d="{t_d}" fill="{sepia_col}" opacity="{_clamp(0.48 * op_sc, 0.08, 0.68):.2f}"/>'
        )
    return elems


# ---------------------------------------------------------------------------
# 3B. SHARED COMPOSABLE LAYERS (DOMAIN EXPANSION & AURA PRESSURE WAVES)
# ---------------------------------------------------------------------------

def _build_aura_pressure_layers(
    cx: float,
    cy: float,
    ground_y: float,
    t_val: float,
    r_nom: float,
    tone: str,
    view: str,
    intensity: float,
    seed_base: int,
    face_clearance_ratio: float = 0.0,
    camera_pitch_deg: Optional[float] = None,
) -> Tuple[List[str], List[str]]:
    """Build (back_elems, front_elems) for DBZ/JJK aura pressure waves.

    Includes:
      - Concentric heat-distortion shimmer rings
      - Rising flame-tongue silhouettes (3-tier warm-crayon luminosity)
      - Ground-pebble levitation motes with kinetic lift streaks
      - Directional wind-shear streaks adapted for front / 3/4 / side views
    """
    st = AURA_PRESSURE_TONES.get(tone, AURA_PRESSURE_TONES["saffron_gold"])
    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    g_squash = proj["ground_squash"]
    shear_bias = proj["shear_bias"]
    elev_scale = proj["elev_scale"]
    plane_y_scale = proj["plane_y_scale"]
    inten = _clamp(intensity, 0.25, 1.6)
    rx_base = r_nom * x_scale

    back_elems: List[str] = []
    front_elems: List[str] = []

    # 1. Concentric heat-distortion rings (ground pressure plane + rising body shimmer)
    for i in range(4):
        ph = (t_val * 1.2 + i * 0.25) % 1.0
        sc = _lerp(0.52, 1.24, _ease_out_cubic(ph))
        hrx = rx_base * sc
        hry = hrx * g_squash
        op = math.sin(ph * math.pi) * 0.80 * min(1.0, inten)
        ring_d = _heat_distortion_ring_path(
            cx, ground_y, hrx, hry, amp=2.2 + i * 0.5, freq=10 + i * 2, phase=t_val * 14.0 + i * 1.9
        )
        back_elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{TWILIGHT_INDIGO}" stroke-width="5.6" '
            f'opacity="{op * 0.18:.2f}"/>'
        )
        back_elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{st["outer"]}" stroke-width="3.4" '
            f'opacity="{op * 0.28:.2f}"/>'
        )
        back_elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="2.0" '
            f'stroke-dasharray="22 8 9 7" stroke-linecap="round" opacity="{op * 0.50:.2f}"/>'
        )
        back_elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{st["heat"]}" stroke-width="1.55" '
            f'stroke-dasharray="18 7 9 6" opacity="{op * 0.76:.2f}"/>'
        )
        back_elems.append(
            f'<path d="{ring_d}" fill="none" stroke="{st["core"]}" stroke-width="0.95" '
            f'opacity="{op * 0.66:.2f}"/>'
        )
        if is_aerial and i % 2 == 0:
            boil_ap = _boil_12hz_step(t_val, steps_per_cycle=36)
            t_arc = _tapered_brush_arc_path(
                cx, ground_y, hrx * 1.015, hry * 1.015, i * 95.0 + t_val * 60.0, 68.0,
                max_w=2.8, boil_step=boil_ap, seed=seed_base + 300 + i * 11, steps=12,
            )
            back_elems.append(f'<path d="{t_arc}" fill="{INK_SEPIA}" opacity="{op * 0.48:.2f}"/>')

    # Vertical heat-shimmer aura halo rings around the torso/core (respects face_clearance_ratio)
    fc_ratio = _clamp(_finite(face_clearance_ratio, 0.0), 0.0, 0.72)
    v_min_frac = max(0.66, fc_ratio + 0.24) if fc_ratio > 0.0 else 0.66
    for i in range(2):
        ph = (t_val * 0.9 + i * 0.5) % 1.0
        vrx = rx_base * _lerp(v_min_frac, max(1.08, v_min_frac + 0.36), ph)
        vry = r_nom * _lerp(max(0.72, v_min_frac + 0.04), max(1.12, v_min_frac + 0.40), ph) * plane_y_scale
        vop = math.sin(ph * math.pi) * 0.42 * min(1.0, inten)
        vring_d = _heat_distortion_ring_path(
            cx, cy, vrx, vry, amp=3.2, freq=13, phase=-t_val * 11.0 + i * 2.5
        )
        back_elems.append(
            f'<path d="{vring_d}" fill="none" stroke="{st["heat"]}" stroke-width="2.2" '
            f'stroke-dasharray="14 8" opacity="{vop:.2f}"/>'
        )

    # 2. Rising flame-tongue silhouettes (DBZ / JJK surging ki flames)
    tongue_count = 9 if _normalize_view(view) != "side" else 7
    for k in range(tongue_count):
        u = (k / float(max(1, tongue_count - 1))) * 2.0 - 1.0  # [-1, 1]
        if is_aerial:
            # Place flames cleanly along the outer foreshortened aerial ellipse perimeter (outside face pocket)
            ang_f = (k / float(max(1, tongue_count))) * math.tau + 0.35
            f_rad_x = rx_base * (max(0.88, fc_ratio + 0.48) if fc_ratio > 0.0 else 0.84)
            f_rad_y = rx_base * g_squash * (max(0.84, fc_ratio + 0.44) if fc_ratio > 0.0 else 0.76)
            bx = cx + math.cos(ang_f) * f_rad_x
            by = ground_y + math.sin(ang_f) * f_rad_y
            # Keep center-aligned front & back flames low so fighter face & crown stay 100% crisp
            center_align = abs(math.cos(ang_f)) < 0.46
            front_mask = 0.34 if center_align else 1.0
            pulse = 0.78 + 0.22 * math.sin(t_val * math.tau * 2.0 + k * 1.35)
            flank_boost = (0.28 + 0.68 * abs(math.cos(ang_f))) * front_mask
            f_h = r_nom * (0.22 + 0.48 * flank_boost) * pulse * inten * max(0.50, elev_scale)
        else:
            bx = cx + u * rx_base * 0.74
            # Parabolic ground arc so outer flames anchor slightly higher/lower in 2.5D
            by = ground_y - (1.0 - u * u) * (rx_base * g_squash * 0.14)
            # Silhouette-safe flame envelope (v53): flanking flames rise grandly while
            # center flames stay low & translucent so a fighter's silhouette stays 100% clear
            pulse = 0.78 + 0.26 * math.sin(t_val * math.tau * 2.0 + k * 1.35)
            flank_boost = 0.24 + 0.84 * min(1.0, abs(u) * 1.35)
            f_h = r_nom * (0.28 + 0.68 * flank_boost) * pulse * inten
        f_hw = r_nom * _lerp(0.09, 0.15, _hash01(k, seed_base + 11)) * x_scale
        center_zone = max(0.38, fc_ratio * 1.12) if fc_ratio > 0.0 else 0.38
        if is_aerial:
            # In aerial views, base opacity on angular distance from vertical face corridor
            ang_f_check = (k / float(max(1, tongue_count))) * math.tau + 0.35
            center_op = 0.14 if abs(math.cos(ang_f_check)) < 0.48 else 0.62
            lean = math.cos(ang_f_check) * r_nom * 0.18
        else:
            center_op = (0.12 if fc_ratio > 0.0 else 0.18) if abs(u) < center_zone else 0.64
            # View-aware lean: symmetric flare in front, swept wake in 3/4 and side
            lean = u * r_nom * 0.18 + shear_bias * r_nom * 0.24
        ph = t_val * 10.0 + k * 1.7

        outer_d = _flame_tongue_path(bx, by, f_h, f_hw * 1.12, lean, ph, seed_base + k)
        mid_d = _flame_tongue_path(bx, by - 2.0, f_h * 0.76, f_hw * 0.72, lean * 0.86, ph + 0.5, seed_base + k + 20)
        core_d = _flame_tongue_path(bx, by - 4.0, f_h * 0.48, f_hw * 0.38, lean * 0.72, ph + 1.0, seed_base + k + 40)

        target = front_elems if (not is_aerial and abs(u) >= 0.42 and k % 3 == 1) else back_elems
        target.append(
            f'<path d="{outer_d}" fill="{st["outer"]}" stroke="{INK_SEPIA}" '
            f'stroke-width="1.55" stroke-linejoin="round" opacity="{center_op * 0.74:.2f}"/>'
        )
        target.append(
            f'<path d="{outer_d}" fill="none" stroke="{st["ink"]}" '
            f'stroke-width="0.90" stroke-dasharray="14 7 7 5" stroke-linecap="round" opacity="{center_op * 0.64:.2f}"/>'
        )
        target.append(
            f'<path d="{mid_d}" fill="{st["mid"]}" opacity="{center_op * 0.84:.2f}"/>'
        )
        target.append(
            f'<path d="{core_d}" fill="{st["core"]}" opacity="{center_op * 0.90:.2f}"/>'
        )

    # 3. Ground-pebble levitation motes rising from the pressure floor
    pebble_count = 12
    for i in range(pebble_count):
        ph = (t_val * _lerp(0.75, 1.35, _hash01(i, seed_base + 61)) + _hash01(i + 3, seed_base + 67)) % 1.0
        ang = (_hash01(i + 5, seed_base + 71) - 0.5) * 2.0  # [-1, 1]
        px = cx + ang * rx_base * _lerp(0.45, 1.06, _hash01(i + 9, seed_base + 73))
        px += shear_bias * ph * r_nom * 0.16
        lift_h = r_nom * _lerp(0.24, 0.78, _hash01(i + 13, seed_base + 79)) * inten * max(0.52, elev_scale)
        py = ground_y + (_hash01(i + 17, seed_base + 83) - 0.5) * (rx_base * g_squash * 0.65) - _ease_out_cubic(ph) * lift_h
        prx = _lerp(3.2, 6.8, _hash01(i + 19, seed_base + 89))
        pry = prx * _lerp(0.55, 0.85, _hash01(i + 23, seed_base + 97))
        rot = (_hash01(i + 29, seed_base + 101) * 360.0 + ph * 95.0) % 360.0
        p_op = math.sin(ph * math.pi) * 0.92
        peb_d = _pebble_polygon_path(px, py, prx, pry, rot, seed_base + 110 + i)
        # Kinetic upward lift trail beneath pebble
        trail_y = py + prx * 2.2
        front_elems.append(
            f'<line x1="{px:.2f}" y1="{py + pry:.2f}" x2="{px - shear_bias * 4.0:.2f}" y2="{trail_y:.2f}" '
            f'stroke="{st["inner"]}" stroke-width="1.2" stroke-linecap="round" opacity="{p_op * 0.55:.2f}"/>'
        )
        front_elems.append(
            f'<path d="{peb_d}" fill="{st["pebble"]}" stroke="{st["ink"]}" '
            f'stroke-width="1.25" stroke-linejoin="round" opacity="{p_op:.2f}"/>'
        )
        # Sunlit warm aura rim highlight on underside of levitating pebble
        front_elems.append(
            f'<circle cx="{px:.2f}" cy="{py + pry * 0.35:.2f}" r="{max(1.0, prx * 0.32):.2f}" '
            f'fill="{st["pebble_hi"]}" opacity="{p_op * 0.82:.2f}"/>'
        )

    # 4. Directional wind-shear streaks across front / 3/4 / side views
    v_norm = _normalize_view(view)
    streak_count = 10
    for i in range(streak_count):
        ph = (t_val * 1.45 + _hash01(i, seed_base + 149)) % 1.0
        s_len = r_nom * _lerp(0.32, 0.68, _hash01(i + 3, seed_base + 151))
        hw = _lerp(1.4, 3.2, _hash01(i + 7, seed_base + 157))
        curve = (_hash01(i + 11, seed_base + 163) - 0.5) * 14.0
        s_op = math.sin(ph * math.pi) * 0.88 * min(1.0, inten)
        col = st["shear"] if (i % 2 == 0) else st["inner"]

        if is_aerial:
            # Ground-hugging 360-deg radial wind-shear bursts projected onto foreshortened aerial plane
            ang_deg = (i / float(max(1, streak_count))) * 360.0 + t_val * 24.0
            rad_a = math.radians(ang_deg)
            r_frac = _lerp(0.62, 1.04, ph)
            sx = cx + math.cos(rad_a) * rx_base * r_frac
            sy = ground_y + math.sin(rad_a) * rx_base * g_squash * r_frac
            # Project direction vector onto foreshortened ground ellipse
            ang = math.degrees(math.atan2(math.sin(rad_a) * g_squash, math.cos(rad_a)))
            s_len *= _lerp(0.68, 0.92, abs(math.cos(rad_a)))
            s_op *= 0.78
        elif v_norm == "side":
            # Crisp horizontal gale whipping left-to-right past the side silhouette
            sx = cx - rx_base * 0.85 + ph * rx_base * 1.55
            sy = cy + (_hash01(i + 13, seed_base + 167) - 0.45) * r_nom * 1.35
            ang = -6.0 + (_hash01(i + 17, seed_base + 173) - 0.5) * 14.0
        elif v_norm == "3/4":
            # Oblique upward-diagonal wind shear sweeping across 3/4 depth
            side_sign = 1.0 if (i % 2 == 0) else -1.0
            sx = cx + side_sign * rx_base * _lerp(0.28, 0.78, _hash01(i + 13, seed_base + 167)) + ph * r_nom * 0.25
            sy = ground_y - ph * r_nom * 1.15
            ang = -32.0 + side_sign * 14.0
        else:
            # Radial upward & outward pressure burst in front view
            ang_deg = -155.0 + (i / float(max(1, streak_count - 1))) * 130.0
            rad_start = r_nom * _lerp(0.42, 0.78, ph)
            sx, sy = _polar(cx, cy + r_nom * 0.12, rad_start, ang_deg)
            ang = ang_deg

        w_d = _wind_shear_streak_path(sx, sy, s_len, ang, hw, curve)
        front_elems.append(
            f'<path d="{w_d}" fill="{col}" opacity="{s_op:.2f}"/>'
        )

    return back_elems, front_elems


# ---------------------------------------------------------------------------
# 4. EFFECT 1: ASTRA BEAM CLASH
# ---------------------------------------------------------------------------

def astra_beam_clash(
    x0: float = 180.0,
    y0: float = 540.0,
    x1: float = 900.0,
    y1: float = 540.0,
    t: float = 0.5,
    left_style: str = "gold_brahmastra",
    right_style: str = "crimson_asura",
    bias: float = 0.5,
    uid: str = "beam",
    pressure_waves: bool = True,
    view: str = "front",
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Dramatic two-sided anime energy beam tug-of-war in warm crayon style (v44 upgraded).

    Features 3-layer beam luminosity (#faf2dc blazing core -> gold/saffron or crimson
    mid-ribbon -> burnt-vermilion/umber turbulent outer rim), curved shockwave rings
    with feathered falloff, dynamic tapered anime speed needles, branching jagged
    crackle forks, multi-layered emitter flares, painterly spark spray, and v44
    aura pressure-wave ripples (heat-distortion rings, flame-tongue surges,
    levitating ground pebbles, and directional wind-shear streaks).
    """
    uid = _w3_uid(uid, "beam")
    p = _sanitize_uid(uid, "beam")
    ls = ASTRA_BEAM_STYLES.get(left_style, ASTRA_BEAM_STYLES["gold_brahmastra"])
    rs = ASTRA_BEAM_STYLES.get(right_style, ASTRA_BEAM_STYLES["crimson_asura"])

    x0 = _finite(x0, 180.0)
    y0 = _finite(y0, 540.0)
    x1 = _finite(x1, 900.0)
    y1 = _finite(y1, 540.0)
    t_val = _finite_t(t)
    dx = x1 - x0
    dy = y1 - y0
    length = max(80.0, math.hypot(dx, dy))
    angle_deg = math.degrees(math.atan2(dy, dx))

    base_bias = _clamp(bias, 0.2, 0.8)
    osc = 0.042 * math.sin(t_val * 6.0 * math.pi) + 0.016 * math.cos(t_val * 13.0 * math.pi)
    eff_bias = _clamp(base_bias + osc, 0.2, 0.8)

    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    plane_y_scale = proj["plane_y_scale"]
    elev_scale = proj["elev_scale"]
    sin_p = proj["sin_p"]
    cos_p = proj["cos_p"]

    mx = length * eff_bias
    beam_w = _clamp(length * 0.090, 28.0, 78.0)
    clash_r = beam_w * (1.34 + 0.14 * math.sin(t_val * 10.0 * math.pi))

    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    jx = math.sin(boil_t * 24.0 * math.pi) * (beam_w * 0.065) + _boil_12hz_jitter(1, boil_step, 109, beam_w * 0.025)
    jy = math.cos(boil_t * 18.0 * math.pi) * (beam_w * 0.055) + _boil_12hz_jitter(2, boil_step, 113, beam_w * 0.025)
    cx_hit = mx + jx
    cy_hit = jy

    def _build_beam_body(
        start_x: float,
        end_x: float,
        half_w: float,
        wob_amp: float,
        phase_shift: float,
        seed_base: int,
    ) -> Tuple[str, List[Tuple[float, float]], List[Tuple[float, float]]]:
        segs = 24
        top_pts: List[Tuple[float, float]] = []
        bot_pts: List[Tuple[float, float]] = []
        for i in range(segs + 1):
            u = i / float(segs)
            px = _lerp(start_x, end_x, u)
            flare = 1.0 + 0.26 * math.exp(-u * 6.0) + 0.48 * (u ** 2.6)
            # v65 12 Hz on-twos crayon boil along beam walls
            boil_t_jit = _boil_12hz_jitter(i, boil_step, seed_base + 5, wob_amp * 0.42)
            boil_b_jit = _boil_12hz_jitter(i + 29, boil_step, seed_base + 11, wob_amp * 0.42)
            wave_t = (
                math.sin(u * 14.0 - boil_t * 18.0 + phase_shift) * 0.55
                + math.cos(u * 23.0 - boil_t * 11.0 + seed_base) * 0.45
            ) * wob_amp + boil_t_jit
            wave_b = (
                math.sin(u * 15.0 - boil_t * 16.0 + phase_shift + 1.9) * 0.55
                + math.cos(u * 21.0 - boil_t * 12.0 + seed_base + 3.1) * 0.45
            ) * wob_amp + boil_b_jit
            hw = half_w * flare
            top_pts.append((px, -hw + wave_t))
            bot_pts.append((px, hw + wave_b))
        return _ribbon_polygon_path(top_pts, bot_pts), top_pts, bot_pts

    # 3-layer beam polygons: outer feathered halo, burnt-vermilion/umber rim, saffron/crimson mid, #faf2dc core
    l_halo_d, _, _ = _build_beam_body(0.0, cx_hit, beam_w * 1.18, beam_w * 0.16, 0.0, 11)
    l_rim_d, l_rim_top, l_rim_bot = _build_beam_body(0.0, cx_hit, beam_w * 0.78, beam_w * 0.12, 0.3, 13)
    l_mid_d, _, _ = _build_beam_body(0.0, cx_hit, beam_w * 0.56, beam_w * 0.09, 0.6, 17)
    l_core_d, _, _ = _build_beam_body(0.0, cx_hit, beam_w * 0.28, beam_w * 0.04, 1.3, 23)

    r_halo_d, _, _ = _build_beam_body(length, cx_hit, beam_w * 1.18, beam_w * 0.16, 2.2, 31)
    r_rim_d, r_rim_top, r_rim_bot = _build_beam_body(length, cx_hit, beam_w * 0.78, beam_w * 0.12, 2.5, 33)
    r_mid_d, _, _ = _build_beam_body(length, cx_hit, beam_w * 0.56, beam_w * 0.09, 2.9, 37)
    r_core_d, _, _ = _build_beam_body(length, cx_hit, beam_w * 0.28, beam_w * 0.04, 3.5, 43)

    # v65 Variable-weight warm-sepia calligraphic ink tapers along beam edges & clash sphere
    beam_sepia_tapers: List[str] = [
        f'<path d="{_variable_weight_sepia_taper_path(l_rim_top, max_w=4.6, min_w=0.6, boil_step=boil_step, seed=141, jitter_amp=1.2, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.86"/>',
        f'<path d="{_variable_weight_sepia_taper_path(l_rim_bot, max_w=4.6, min_w=0.6, boil_step=boil_step, seed=149, jitter_amp=1.2, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.86"/>',
        f'<path d="{_variable_weight_sepia_taper_path(r_rim_top, max_w=4.6, min_w=0.6, boil_step=boil_step, seed=157, jitter_amp=1.2, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.86"/>',
        f'<path d="{_variable_weight_sepia_taper_path(r_rim_bot, max_w=4.6, min_w=0.6, boil_step=boil_step, seed=163, jitter_amp=1.2, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.86"/>',
    ]
    for sk in range(4):
        s_ang = sk * 90.0 + boil_step * 3.0 + 12.0
        sp_arc = _tapered_brush_arc_path(
            cx_hit, cy_hit, clash_r * 1.30, clash_r * 1.40, s_ang, 68.0,
            max_w=5.0, boil_step=boil_step, seed=173 + sk * 11, steps=16,
        )
        beam_sepia_tapers.append(f'<path d="{sp_arc}" fill="{INK_SEPIA}" opacity="0.84"/>')

    # Tapered kinetic energy needles streaming inside & around both beams
    streaks: List[str] = []
    for side, sx, ex, st in ((0, 0.0, cx_hit, ls), (1, length, cx_hit, rs)):
        for k in range(10):
            frac = ((k / 10.0) + t_val * 1.4) % 1.0
            span = 0.15 + 0.12 * _hash01(k, 51 + side * 13)
            u0 = max(0.02, frac - span * 0.5)
            u1 = min(0.96, frac + span * 0.5)
            y_off = (_hash01(k + 7, 61 + side * 17) - 0.5) * beam_w * 1.35
            p0x = _lerp(sx, ex, u0)
            p1x = _lerp(sx, ex, u1)
            hw = _lerp(1.4, 3.6, _hash01(k + 3, 71 + side * 19))
            col = PARCHMENT_IVORY if (k % 3 == 0) else (st["inner"] if (k % 3 == 1) else st["flare"])
            streaks.append(
                f'<path d="{_tapered_needle_path(p0x, y_off, p1x, y_off * 0.86, hw, belly_u=0.35)}" '
                f'fill="{col}" opacity="0.86"/>'
            )

    # Curved shockwave rings with feathered falloff & heat-distortion shimmer around the collision plane
    shock_rings: List[str] = []
    for i in range(4):
        ring_phase = (t_val * 1.5 + i / 4.0) % 1.0
        ring_ry = clash_r * _lerp(0.90, 2.45, _ease_out_cubic(ring_phase)) * (plane_y_scale if is_aerial else 1.0)
        ring_rx = ring_ry * (_lerp(0.42, 0.78, sin_p) if is_aerial else 0.34)
        ring_op = math.sin(ring_phase * math.pi) * 0.90
        ring_col = PARCHMENT_IVORY if (i % 3 == 0) else (ls["inner"] if (i % 2 == 0) else rs["inner"])
        ring_d = _heat_distortion_ring_path(
            cx_hit, cy_hit, ring_rx, ring_ry, amp=2.8, freq=12, phase=boil_t * 10.0 + i * 2.1, segments=36
        )
        shock_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{TWILIGHT_INDIGO}" '
            f'stroke-width="11.5" opacity="{ring_op * 0.26:.2f}"/>'
        )
        shock_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{VERMILION if i % 2 == 1 else ls["outer"]}" '
            f'stroke-width="7.2" opacity="{ring_op * 0.38:.2f}"/>'
        )
        shock_rings.extend(
            _calligraphic_contour_layers(
                ring_d, width=2.4, opacity=ring_op * 0.82, sepia_col=INK_SEPIA, ink_col=INK, dash="22 6 10 5"
            )
        )
        shock_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{ring_col}" stroke-width="2.1" '
            f'opacity="{ring_op:.2f}"/>'
        )

    # Dynamic tapered anime speed needles radiating from collision epicenter
    impact_needles: List[str] = []
    for i in range(18):
        deg = (360.0 / 18.0) * i + math.sin(t_val * 7.0 + i) * 6.0
        r_in = clash_r * (0.55 + 0.30 * _hash01(i, 91))
        r_out = clash_r * (1.75 + 1.35 * _hash01(i, 97))
        nx0, ny0 = _polar(cx_hit, cy_hit, r_in, deg)
        nx1, ny1 = _polar(cx_hit, cy_hit, r_out, deg)
        hw = _lerp(2.2, 5.4, _hash01(i, 101))
        st = ls if (math.cos(math.radians(deg)) < 0.0) else rs
        col = PARCHMENT_IVORY if i % 3 == 0 else (st["inner"] if i % 3 == 1 else st["flare"])
        impact_needles.append(
            f'<path d="{_tapered_needle_path(nx0, ny0, nx1, ny1, hw, belly_u=0.22)}" '
            f'fill="{col}" opacity="0.86"/>'
        )

    # v44 Aura Pressure Waves: flame-tongue surges at emitters, levitating pebbles, wind-shear streaks
    pressure_elems: List[str] = []
    if pressure_waves:
        # Emitter flame-tongue collars sweeping along the beam axis
        for side_idx, ex, st, lean_sign in ((0, 0.0, ls, 1.0), (1, length, rs, -1.0)):
            for fk in range(4):
                fy = (-1.0 if fk % 2 == 0 else 1.0) * beam_w * (0.35 + 0.35 * (fk // 2))
                fh = beam_w * _lerp(0.85, 1.45, _hash01(fk, 331 + side_idx * 17))
                fhw = beam_w * 0.26
                ft_d = _flame_tongue_path(
                    ex + lean_sign * 6.0, fy, fh, fhw, lean_sign * beam_w * 0.55, t_val * 12.0 + fk, 340 + fk + side_idx * 9
                )
                pressure_elems.append(
                    f'<path d="{ft_d}" fill="{st["outer"]}" stroke="{st["ink"]}" stroke-width="1.3" opacity="0.52"/>'
                )
        # Directional wind-shear streaks whipping away from the clash sphere
        for wi in range(10):
            ph = (t_val * 1.6 + _hash01(wi, 367)) % 1.0
            dir_s = -1.0 if (wi % 2 == 0) else 1.0
            wx = cx_hit + dir_s * clash_r * _lerp(0.65, 2.2, ph)
            wy = (_hash01(wi + 5, 373) - 0.5) * clash_r * 2.6
            w_len = clash_r * _lerp(0.65, 1.35, _hash01(wi + 9, 379))
            w_ang = (180.0 if dir_s < 0 else 0.0) + (wy / max(1.0, clash_r)) * 12.0
            w_d = _wind_shear_streak_path(wx, wy, w_len, w_ang, _lerp(1.6, 3.2, _hash01(wi, 383)), dir_s * 6.0)
            pressure_elems.append(
                f'<path d="{w_d}" fill="{PARCHMENT_IVORY if wi % 2 == 0 else (ls["inner"] if dir_s < 0 else rs["inner"])}" '
                f'opacity="{math.sin(ph * math.pi) * 0.72:.2f}"/>'
            )
        # Levitating ground-pebble motes vibrating beneath the clash pressure wave
        for pi in range(8):
            ph = (t_val * 1.1 + _hash01(pi, 389)) % 1.0
            px = cx_hit + (_hash01(pi + 3, 397) - 0.5) * clash_r * 3.2
            py = clash_r * 1.55 - _ease_out_cubic(ph) * clash_r * 0.68
            pr = _lerp(3.0, 5.8, _hash01(pi + 7, 401))
            peb_d = _pebble_polygon_path(px, py, pr, pr * 0.72, ph * 110.0 + pi * 37.0, 410 + pi)
            p_op = math.sin(ph * math.pi) * 0.88
            pressure_elems.append(
                f'<path d="{peb_d}" fill="{STONE_UMBER}" stroke="{INK}" stroke-width="1.1" opacity="{p_op:.2f}"/>'
            )
            pressure_elems.append(
                f'<circle cx="{px:.2f}" cy="{py - pr * 0.25:.2f}" r="{max(1.0, pr * 0.32):.2f}" '
                f'fill="{GOLD_LIGHT}" opacity="{p_op * 0.80:.2f}"/>'
            )

    # Collision sphere layers (3-layer luminosity + 12 Hz on-twos organic boil)
    sphere_outer_d = _wobble_ellipse_path(
        cx_hit, cy_hit, clash_r * 1.28, clash_r * 1.38, segments=32, amp=5.2, phase=boil_t * 14.0
    )
    sphere_mid_d = _wobble_ellipse_path(
        cx_hit, cy_hit, clash_r * 0.90, clash_r * 0.96, segments=28, amp=3.8, phase=-boil_t * 17.0
    )
    sphere_core_d = _wobble_ellipse_path(
        cx_hit, cy_hit, clash_r * 0.54, clash_r * 0.58, segments=24, amp=2.2, phase=boil_t * 21.0
    )

    # Jagged branching crayon lightning arcs crackling outward from the clash sphere
    arcs: List[str] = []
    arc_count = 12
    for i in range(arc_count):
        base_deg = (360.0 / arc_count) * i + math.sin(t_val * 9.0 + i * 1.7) * 14.0
        arc_len = clash_r * _lerp(1.55, 2.75, _hash01(i, 103))
        ax0, ay0 = _polar(cx_hit, cy_hit, clash_r * 0.34, base_deg)
        ax1, ay1 = _polar(cx_hit, cy_hit, arc_len, base_deg)
        st = ls if (math.cos(math.radians(base_deg)) < 0.0) else rs
        main_d, fork_d = _branching_arc_paths(
            ax0, ay0, ax1, ay1, steps=6, jitter=clash_r * 0.25, seed=130 + i * 7 + (boil_step % 4), phase=boil_t * 16.0 + i
        )
        for d_path, sw_i, sw_g, sw_c in ((main_d, 3.6, 2.3, 1.25), (fork_d, 2.2, 1.4, 0.85)):
            arcs.append(
                f'<path d="{d_path}" fill="none" stroke="{INK_SEPIA}" stroke-width="{sw_i:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.58"/>'
            )
            arcs.append(
                f'<path d="{d_path}" fill="none" stroke="{st["outer"]}" stroke-width="{sw_g:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.86"/>'
            )
            arcs.append(
                f'<path d="{d_path}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="{sw_c:.2f}" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="0.94"/>'
            )

    # Flying sparks & painterly ember droplets spraying from the collision
    sparks: List[str] = []
    for i in range(22):
        sp_deg = _hash01(i, 211) * 360.0
        sp_phase = (t_val * 1.8 + _hash01(i + 5, 223)) % 1.0
        sp_r = clash_r * _lerp(0.80, 2.95, _ease_out_cubic(sp_phase))
        sx_p, sy_p = _polar(cx_hit, cy_hit, sp_r, sp_deg)
        sp_sz = _lerp(5.5, 12.5, _hash01(i + 9, 229)) * (1.0 - 0.50 * sp_phase)
        st = ls if (i % 2 == 0) else rs
        if i % 3 == 0:
            sp_d = _sparkle_star_path(sx_p, sy_p, sp_sz, sp_sz * 0.30, rot_deg=sp_deg + t_val * 90.0)
            sparks.append(
                f'<path d="{sp_d}" fill="{PARCHMENT_IVORY}" stroke="{st["flare"]}" '
                f'stroke-width="1.1" opacity="{_lerp(0.96, 0.22, sp_phase):.2f}"/>'
            )
        else:
            tx_p, ty_p = _polar(cx_hit, cy_hit, sp_r + sp_sz * 1.8, sp_deg)
            sparks.append(
                f'<path d="{_tapered_needle_path(sx_p, sy_p, tx_p, ty_p, sp_sz * 0.26, belly_u=0.30)}" '
                f'fill="{PARCHMENT_IVORY if i % 2 == 0 else st["inner"]}" '
                f'stroke="{st["ink"]}" stroke-width="0.7" opacity="{_lerp(0.94, 0.20, sp_phase):.2f}"/>'
            )

    # Multi-layered glowing emitter flares at left (0, 0) and right (length, 0)
    emit_l_outer = _sparkle_star_path(0.0, 0.0, beam_w * 1.48, beam_w * 0.34, rot_deg=t_val * 45.0)
    emit_l_mid = _sparkle_star_path(0.0, 0.0, beam_w * 1.02, beam_w * 0.28, rot_deg=-t_val * 35.0 + 22.0)
    emit_l_core = _wobble_ellipse_path(0.0, 0.0, beam_w * 0.42, beam_w * 0.52, segments=20, amp=2.0, phase=t_val * 10.0)
    emit_r_outer = _sparkle_star_path(length, 0.0, beam_w * 1.48, beam_w * 0.34, rot_deg=-t_val * 45.0)
    emit_r_mid = _sparkle_star_path(length, 0.0, beam_w * 1.02, beam_w * 0.28, rot_deg=t_val * 35.0 + 22.0)
    emit_r_core = _wobble_ellipse_path(length, 0.0, beam_w * 0.42, beam_w * 0.52, segments=20, amp=2.0, phase=-t_val * 10.0)

    # v53/v78 Painterly nebula cloud curls billowing around the Astra clash corona (aerial-foreshortened)
    clash_ry_sc = plane_y_scale if is_aerial else 1.0
    clash_nebula = _painterly_nebula_curls(
        cx_hit, cy_hit, clash_r * 2.15, clash_r * 2.25 * clash_ry_sc, t_val=t_val,
        seed_base=317, count=6, inner_frac=0.66, outer_frac=1.02,
        plum_col=NEBULA_PLUM, gold_col=GOLD_ANTIQUE_RICH,
        saffron_col=SAFFRON_RICH, ivory_col=PARCHMENT_IVORY, opacity_scale=0.88,
    )
    # v53/v78 Tilted 2.5D concentric Sanskrit-inspired golden yantra shock-mandala on collision plane
    clash_yantra = _concentric_yantra_geometry(
        cx_hit, cy_hit, r_outer=clash_r * 1.95, t_val=t_val,
        x_scale=(1.0 if is_aerial else 0.38), y_squash=(plane_y_scale if is_aerial else 1.0),
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=0.58, include_bhupura=False, opacity_scale=0.90,
    )
    # v60/v78 Track B outer cosmic crescent arcs, tapered sepia-ink brushwork rims & 12 Hz constellation motes
    clash_crescents = _cosmic_crescent_arcs_and_motes(
        cx_hit, cy_hit, clash_r * 2.18, clash_r * 2.28 * clash_ry_sc, t_val=t_val,
        seed_base=1210, inner_safe_frac=0.68, outer_frac=1.08,
        arc_count=4, mote_count=12, opacity_scale=0.92,
    )
    # v82 Native aerial 40/60 deg ground-hugging shockwave ellipses + emitter recoil rings via PitchCamera
    aerial_ground_shock: List[str] = []
    if is_aerial:
        g_off_y = clash_r * (0.48 * cos_p + 0.14)
        cam_a = _make_pitch_camera(cx_hit, cy_hit + g_off_y, proj["pitch_deg"])
        grx, gry = cam_a.ellipse_radii(clash_r * 2.35, clash_r * 2.35, z3=0.0)
        aerial_ground_shock.extend(
            _soft_depth_rim_ellipse(
                cam_a.cx, cam_a.cy, grx, gry, t_val=t_val, seed_base=1705,
                opacity_scale=0.92, ink_col=INDIGO_SLATE, rim_col=GOLD_ANTIQUE_RICH,
            )
        )
        aerial_ground_shock.extend(
            _sepia_ink_filigree_ring(
                cam_a.cx, cam_a.cy, grx * 0.86, gry * 0.86, t_val=t_val,
                seed_base=1805, scallop_count=16, opacity_scale=0.68,
            )
        )
        for ri in range(3):
            r_ph = (t_val * 1.3 + ri / 3.0) % 1.0
            r_sc = _lerp(0.55, 1.18, _ease_out_cubic(r_ph))
            r_op = math.sin(r_ph * math.pi) * 0.76
            sh_d = _heat_distortion_ring_path(
                cam_a.cx, cam_a.cy, grx * r_sc, gry * r_sc, amp=2.1, freq=12, phase=boil_t * 10.0 + ri * 2.0
            )
            aerial_ground_shock.append(
                f'<path d="{sh_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="2.0" stroke-dasharray="20 8" opacity="{r_op * 0.58:.2f}"/>'
            )
            aerial_ground_shock.append(
                f'<path d="{sh_d}" fill="none" stroke="{SAFFRON_RICH if ri % 2 == 0 else GOLD_LIGHT}" stroke-width="1.35" opacity="{r_op * 0.84:.2f}"/>'
            )
        # Foreshortened ground recoil rings under left & right emitters
        for e_x, e_st, e_seed in ((0.0, ls, 1711), (length, rs, 1717)):
            cam_e = _make_pitch_camera(e_x, g_off_y * 0.72, proj["pitch_deg"])
            erx, ery = cam_e.ellipse_radii(beam_w * 1.45, beam_w * 1.45, z3=0.0)
            er_d = _wobble_ellipse_path(cam_e.cx, cam_e.cy, erx, ery, segments=28, amp=1.5, phase=boil_t * math.tau + e_seed)
            aerial_ground_shock.append(
                f'<path d="{er_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="2.0" stroke-dasharray="16 7" opacity="0.52"/>'
            )
            aerial_ground_shock.append(
                f'<path d="{er_d}" fill="none" stroke="{e_st["inner"]}" stroke-width="1.35" opacity="0.72"/>'
            )
    clash_v78_tex = (
        _dry_brush_star_stipples(
            cx_hit, cy_hit, clash_r * 2.10, clash_r * 2.15 * clash_ry_sc,
            t_val=t_val, seed_base=1505, count=18, min_frac=0.62, max_frac=1.08, opacity_scale=0.88,
        )
        + _tapered_celestial_filaments(
            cx_hit, cy_hit, clash_r * 2.05, clash_r * 2.10 * clash_ry_sc,
            t_val=t_val, seed_base=1605, count=4, min_frac=0.68, max_frac=1.06, opacity_scale=0.88,
        )
        + _soft_depth_rim_ellipse(
            cx_hit, cy_hit, clash_r * 2.18, clash_r * 2.22 * clash_ry_sc,
            t_val=t_val, seed_base=1709, opacity_scale=0.80,
        )
    )

    grain = _crayon_stipple_dots(
        cx_hit, cy_hit, clash_r * 1.50, clash_r * 1.55 * clash_ry_sc, count=28, color=PARCHMENT_IVORY, seed=307, opacity=0.52
    )

    parts = [
        f'<g id="{p}_root" transform="translate({float(x0):.2f},{float(y0):.2f}) rotate({angle_deg:.2f})">',
        "  <defs>",
        f'    <linearGradient id="{p}_l_grad" x1="0" y1="0" x2="0" y2="1">',
        f'      <stop offset="0%" stop-color="{ls["flare"]}" stop-opacity="0.24"/>',
        f'      <stop offset="20%" stop-color="{ls["outer"]}" stop-opacity="0.90"/>',
        f'      <stop offset="38%" stop-color="{ls["inner"]}" stop-opacity="0.96"/>',
        f'      <stop offset="50%" stop-color="{PARCHMENT_IVORY}" stop-opacity="1.0"/>',
        f'      <stop offset="62%" stop-color="{ls["inner"]}" stop-opacity="0.96"/>',
        f'      <stop offset="80%" stop-color="{ls["outer"]}" stop-opacity="0.90"/>',
        f'      <stop offset="100%" stop-color="{ls["flare"]}" stop-opacity="0.24"/>',
        "    </linearGradient>",
        f'    <linearGradient id="{p}_r_grad" x1="0" y1="0" x2="0" y2="1">',
        f'      <stop offset="0%" stop-color="{rs["flare"]}" stop-opacity="0.24"/>',
        f'      <stop offset="20%" stop-color="{rs["mid"]}" stop-opacity="0.92"/>',
        f'      <stop offset="38%" stop-color="{rs["inner"]}" stop-opacity="0.96"/>',
        f'      <stop offset="50%" stop-color="{PARCHMENT_IVORY}" stop-opacity="1.0"/>',
        f'      <stop offset="62%" stop-color="{rs["inner"]}" stop-opacity="0.96"/>',
        f'      <stop offset="80%" stop-color="{rs["mid"]}" stop-opacity="0.92"/>',
        f'      <stop offset="100%" stop-color="{rs["flare"]}" stop-opacity="0.24"/>',
        "    </linearGradient>",
        f'    <radialGradient id="{p}_clash_grad" cx="50%" cy="50%" r="52%">',
        f'      <stop offset="0%" stop-color="{PARCHMENT_IVORY}" stop-opacity="1.0"/>',
        f'      <stop offset="34%" stop-color="{ls["inner"]}" stop-opacity="0.94"/>',
        f'      <stop offset="64%" stop-color="{rs["mid"]}" stop-opacity="0.68"/>',
        f'      <stop offset="86%" stop-color="{ls["flare"]}" stop-opacity="0.26"/>',
        f'      <stop offset="100%" stop-color="{ls["outer"]}" stop-opacity="0.0"/>',
        "    </radialGradient>",
        f'    <radialGradient id="{p}_indigo_corona" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{INDIGO_SLATE}" stop-opacity="0.0"/>',
        f'      <stop offset="38%" stop-color="{INDIGO_SLATE}" stop-opacity="0.08"/>',
        f'      <stop offset="64%" stop-color="{INDIGO_SLATE}" stop-opacity="0.40"/>',
        f'      <stop offset="86%" stop-color="{TWILIGHT_INDIGO}" stop-opacity="0.22"/>',
        f'      <stop offset="100%" stop-color="{INDIGO_SLATE}" stop-opacity="0.0"/>',
        "    </radialGradient>",
        "  </defs>",
        # Multi-tier indigo-twilight outer atmospheric beam mantle
        f'  <path d="{l_halo_d}" fill="{TWILIGHT_INDIGO}" opacity="0.26"/>',
        f'  <path d="{r_halo_d}" fill="{TWILIGHT_INDIGO}" opacity="0.28"/>',
        f'  <path d="{l_halo_d}" fill="{ls["outer"]}" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-dasharray="28 10 12 8" opacity="0.34"/>',
        f'  <path d="{r_halo_d}" fill="{rs["mid"]}" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-dasharray="28 10 12 8" opacity="0.34"/>',
        # Burnt-vermilion / deep-wine turbulent outer brushstroke rims + warm-sepia calligraphic ink contours
        f'  <path d="{l_rim_d}" fill="{ls["flare"]}" stroke="{INK_SEPIA}" stroke-width="3.2" stroke-linejoin="round" opacity="0.74"/>',
        f'  <path d="{l_rim_d}" fill="none" stroke="{ls["ink"]}" stroke-width="1.5" stroke-dasharray="24 7 10 5" stroke-linecap="round" opacity="0.70"/>',
        f'  <path d="{r_rim_d}" fill="{rs["outer"]}" stroke="{INK_SEPIA}" stroke-width="3.2" stroke-linejoin="round" opacity="0.76"/>',
        f'  <path d="{r_rim_d}" fill="none" stroke="{rs["ink"]}" stroke-width="1.5" stroke-dasharray="24 7 10 5" stroke-linecap="round" opacity="0.72"/>',
        # Main blazing golden-amber / crimson mid-ribbons
        f'  <path d="{l_mid_d}" fill="url(#{p}_l_grad)" opacity="0.96"/>',
        f'  <path d="{r_mid_d}" fill="url(#{p}_r_grad)" opacity="0.96"/>',
        # v65 Variable-weight warm-sepia calligraphic ink tapers with 12 Hz boil
        "  " + "\n  ".join(beam_sepia_tapers),
        # Incandescent parchment-ivory inner cores with subtle golden-amber rim
        f'  <path d="{l_core_d}" fill="{PARCHMENT_IVORY}" stroke="{GOLD_LIGHT}" stroke-width="1.4" opacity="0.98"/>',
        f'  <path d="{r_core_d}" fill="{PARCHMENT_IVORY}" stroke="{AMBER_SOFT}" stroke-width="1.4" opacity="0.98"/>',
        # Multi-layered emitter starburst flares
        f'  <circle cx="0" cy="0" r="{beam_w * 1.35:.2f}" fill="{ls["outer"]}" opacity="0.28"/>',
        f'  <path d="{emit_l_outer}" fill="{ls["flare"]}" opacity="0.72"/>',
        f'  <path d="{emit_l_mid}" fill="{ls["inner"]}" opacity="0.90"/>',
        f'  <path d="{emit_l_core}" fill="{PARCHMENT_IVORY}" opacity="0.98"/>',
        f'  <circle cx="{length:.2f}" cy="0" r="{beam_w * 1.35:.2f}" fill="{rs["mid"]}" opacity="0.28"/>',
        f'  <path d="{emit_r_outer}" fill="{rs["mid"]}" opacity="0.72"/>',
        f'  <path d="{emit_r_mid}" fill="{rs["inner"]}" opacity="0.90"/>',
        f'  <path d="{emit_r_core}" fill="{PARCHMENT_IVORY}" opacity="0.98"/>',
        # Tapered kinetic streaks
        "  " + "\n  ".join(streaks),
        # v78 Aerial foreshortened ground shock plane + painterly nebula curls, yantra & cosmic crescents
        "  " + "\n  ".join(aerial_ground_shock),
        "  " + "\n  ".join(clash_nebula),
        "  " + "\n  ".join(clash_crescents),
        "  " + "\n  ".join(clash_yantra),
        "  " + "\n  ".join(clash_v78_tex),
        # Feathered shock rings & radiating speed needles
        "  " + "\n  ".join(shock_rings),
        "  " + "\n  ".join(impact_needles),
        # Aura pressure-wave flame surges, pebbles & wind shear
        "  " + "\n  ".join(pressure_elems),
        # Trembling central multi-tier indigo -> vermilion -> golden-amber collision sphere
        f'  <circle cx="{cx_hit:.2f}" cy="{cy_hit:.2f}" r="{clash_r * 2.35:.2f}" fill="url(#{p}_indigo_corona)"/>',
        f'  <circle cx="{cx_hit:.2f}" cy="{cy_hit:.2f}" r="{clash_r * 1.95:.2f}" fill="url(#{p}_clash_grad)"/>',
        f'  <path d="{sphere_outer_d}" fill="{VERMILION}" stroke="{INK_SEPIA}" stroke-width="2.8" stroke-linejoin="round" opacity="0.54"/>',
        f'  <path d="{sphere_outer_d}" fill="none" stroke="{INK}" stroke-width="1.35" stroke-dasharray="22 8 9 6" stroke-linecap="round" opacity="0.62"/>',
        f'  <path d="{sphere_mid_d}" fill="{ls["inner"]}" stroke="{INK_SEPIA}" stroke-width="1.9" opacity="0.82"/>',
        f'  <path d="{sphere_core_d}" fill="{PARCHMENT_IVORY}" stroke="{GOLD_MID}" stroke-width="1.5" opacity="0.94"/>',
        # Branching lightning arcs, sparks, and grain
        "  " + "\n  ".join(arcs),
        "  " + "\n  ".join(sparks),
        "  " + "\n  ".join(grain),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 5. EFFECT 2: DIVINE TELEPORT BEAM
# ---------------------------------------------------------------------------

def divine_teleport_beam(
    cx: float,
    cy: float,
    h: int = 1400,
    t: float = 0.5,
    width: float = 160.0,
    style: str = "gold_saffron",
    uid: str = "tele",
    view: str = "front",
    pressure_waves: bool = True,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Vertical sacred pillar of warm light for divine manifestation/teleport (v44 upgraded).

    Descends from ``cy - h`` to ``(cx, cy)`` with concentric ground-ring
    ripples, rising golden motes, soft hand-drawn vertical crayon streaks,
    and v44 DBZ/JJK aura pressure waves (rising flame-tongue silhouettes,
    ground-pebble levitation motes, concentric heat-distortion rings, and
    directional wind-shear streaks across ``front``, ``3/4``, and ``side``).
    """
    uid = _w3_uid(uid, "tele")
    p = _sanitize_uid(uid, "tele")
    st = TELEPORT_BEAM_STYLES.get(style, TELEPORT_BEAM_STYLES["gold_saffron"])

    cx = _finite(cx, 540.0)
    cy = _finite(cy, 960.0)
    t_val = _finite_t(t)
    t_clamped = _clamp01(t_val)
    beam_h = max(120.0, _finite(h, 1400.0))
    base_w = max(36.0, _finite(width, 160.0))

    # Descent & width envelope across t
    if t_clamped < 0.22:
        u = _ease_out_cubic(t_clamped / 0.22)
        reach_y = cy - beam_h * (1.0 - u)
        w_scale = _lerp(0.45, 1.12, u)
        master_op = _lerp(0.55, 0.96, u)
    elif t_clamped > 0.86:
        u = (t_clamped - 0.86) / 0.14
        reach_y = cy
        w_scale = _lerp(1.0, 0.62, _ease_in_out(u))
        master_op = _lerp(0.96, 0.58, u)
    else:
        reach_y = cy
        w_scale = 1.0 + 0.05 * math.sin(t_val * 6.0 * math.pi)
        master_op = 0.96

    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    g_squash = proj["ground_squash"]
    elev_scale = proj["elev_scale"]
    beam_h_eff = beam_h * (max(0.48, elev_scale) if is_aerial else 1.0)
    y_top = cy - beam_h_eff
    if t_clamped < 0.22:
        reach_y = cy - beam_h_eff * (1.0 - _ease_out_cubic(t_clamped / 0.22))
    hw = base_w * 0.5 * w_scale * (0.84 + 0.16 * x_scale)

    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0

    # Hand-drawn wobbly vertical pillar ribbon with 12 Hz on-twos crayon boil (subtle sacred bell flare at base)
    def _pillar_edges(half_w: float, wob_amp: float, phase: float, seed_p: int) -> Tuple[List[Tuple[float, float]], List[Tuple[float, float]]]:
        segs = 20
        left_pts: List[Tuple[float, float]] = []
        right_pts: List[Tuple[float, float]] = []
        for i in range(segs + 1):
            u = i / float(segs)
            py = _lerp(y_top, reach_y, u)
            base_flare = 1.0 + 0.24 * (u ** 4)
            bl = _boil_12hz_jitter(i, boil_step, seed_p + 3, wob_amp * 0.45)
            br = _boil_12hz_jitter(i + 23, boil_step, seed_p + 9, wob_amp * 0.45)
            wl = math.sin(u * 10.0 - boil_t * 7.0 + phase) * wob_amp + bl
            wr = math.cos(u * 11.0 - boil_t * 6.0 + phase + 1.4) * wob_amp + br
            left_pts.append((cx - half_w * base_flare + wl, py))
            right_pts.append((cx + half_w * base_flare + wr, py))
        return left_pts, right_pts

    outer_l, outer_r = _pillar_edges(hw * 1.42, hw * 0.09, 0.0, 383)
    mid_l, mid_r = _pillar_edges(hw * 0.94, hw * 0.06, 1.1, 389)
    core_l, core_r = _pillar_edges(hw * 0.44, hw * 0.03, 2.3, 397)

    outer_pillar_d = _ribbon_polygon_path(outer_l, outer_r)
    mid_pillar_d = _ribbon_polygon_path(mid_l, mid_r)
    core_pillar_d = _ribbon_polygon_path(core_l, core_r)
    mid_left_edge_d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in mid_l)
    mid_right_edge_d = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in mid_r)

    # v65 Variable-weight warm-sepia calligraphic ink tapers framing pillar walls
    pillar_sepia_tapers: List[str] = [
        f'<path d="{_variable_weight_sepia_taper_path(mid_l, max_w=4.4, min_w=0.55, boil_step=boil_step, seed=401, jitter_amp=1.1, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.82"/>',
        f'<path d="{_variable_weight_sepia_taper_path(mid_r, max_w=4.4, min_w=0.55, boil_step=boil_step, seed=409, jitter_amp=1.1, wave_freq=3.0)}" fill="{INK_SEPIA}" opacity="0.82"/>',
    ]
    # Soft hand-drawn vertical crayon streaks routed to flanking curtains (v60 face-safe center corridor)
    streaks: List[str] = []
    for i in range(12):
        side_s = -1.0 if (i % 2 == 0) else 1.0
        x_frac = side_s * _lerp(0.56, 0.96, _hash01(i, 401))
        sx = cx + x_frac * hw + _boil_12hz_jitter(i, boil_step, 403, 1.2)
        seg_h = beam_h * _lerp(0.14, 0.34, _hash01(i + 3, 409))
        scroll = (t_val * _lerp(0.7, 1.5, _hash01(i + 7, 419)) + _hash01(i + 11, 421)) % 1.0
        sy_bot = _lerp(reach_y, y_top + seg_h, scroll)
        sy_top = max(y_top, sy_bot - seg_h)
        sw = _lerp(1.8, 4.6, _hash01(i + 17, 431))
        col = st["core"] if (i % 3 == 0) else (st["inner"] if (i % 3 == 1) else st["mid"])
        op = _lerp(0.28, 0.72, _hash01(i + 23, 439))
        mid_x = sx + math.sin(t_val * 5.0 + i) * 3.2
        streaks.append(
            f'<path d="M {sx:.2f} {sy_bot:.2f} Q {mid_x:.2f} {(sy_bot + sy_top) * 0.5:.2f} '
            f'{sx:.2f} {sy_top:.2f}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" '
            f'stroke-linecap="round" stroke-dasharray="28 8 12 6" opacity="{op:.2f}"/>'
        )

    # Concentric ground-ring ripples + v53 foreshortened golden yantra teleport seal at (cx, cy)
    ground_rings: List[str] = []
    ground_rx_base = hw * 1.38
    ground_ry_base = ground_rx_base * g_squash
    ground_yantra = _concentric_yantra_geometry(
        cx, cy, r_outer=ground_rx_base * 1.62, t_val=t_val,
        x_scale=1.0, y_squash=g_squash,
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=0.56, include_bhupura=True, opacity_scale=0.92,
    )
    # v60 Track B outer cosmic crescent arcs & 12 Hz constellation motes around ground seal
    tele_crescents = _cosmic_crescent_arcs_and_motes(
        cx, cy, ground_rx_base * 1.66, ground_ry_base * 1.66, t_val=t_val,
        seed_base=1260, inner_safe_frac=0.64, outer_frac=1.06,
        arc_count=4, mote_count=10, opacity_scale=0.90,
    )
    # v53 Painterly ascending nebula cloud curls flanking the outer teleport pillar edges
    pillar_nebula: List[str] = []
    for side_s in (-1.0, 1.0):
        for ni in range(3):
            ph_n = (t_val * 0.75 + ni * 0.33 + (0.16 if side_s > 0 else 0.0)) % 1.0
            ny_c = _lerp(reach_y - beam_h * 0.14, y_top + beam_h * 0.22, ph_n)
            nx_c = cx + side_s * hw * _lerp(1.08, 1.34, _hash01(ni, 449 + (7 if side_s > 0 else 0)))
            n_op = math.sin(ph_n * math.pi) * 0.78
            curl_d, curl_sp = _nebula_cloud_curl_path(
                nx_c, ny_c, hw * 0.38, beam_h * 0.12,
                start_deg=(-110.0 if side_s < 0 else -70.0),
                sweep_deg=(75.0 * side_s),
                max_w=hw * 0.22, phase=t_val * math.tau + ni * 1.8, seed=457 + ni * 11,
            )
            pillar_nebula.append(
                f'<path d="{curl_d}" fill="{NEBULA_PLUM}" stroke="{INK_SEPIA}" '
                f'stroke-width="1.4" stroke-dasharray="14 6" opacity="{n_op * 0.62:.2f}"/>'
            )
            pillar_nebula.append(
                f'<path d="{curl_sp}" fill="none" stroke="{GOLD_ANTIQUE_RICH if ni % 2 == 0 else SAFFRON_RICH}" '
                f'stroke-width="2.1" stroke-linecap="round" opacity="{n_op * 0.76:.2f}"/>'
            )
            pillar_nebula.append(
                f'<path d="{curl_sp}" fill="none" stroke="{PARCHMENT_IVORY}" '
                f'stroke-width="0.95" stroke-dasharray="10 6" stroke-linecap="round" opacity="{n_op * 0.78:.2f}"/>'
            )
    ground_rings.append(
        f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{ground_rx_base * 1.75:.2f}" '
        f'ry="{ground_ry_base * 1.75:.2f}" fill="url(#{p}_ground_grad)"/>'
    )
    for i in range(4):
        r_phase = (t_val * 1.15 + i * 0.25) % 1.0
        sc = _lerp(0.55, 2.05, _ease_out_cubic(r_phase))
        rx = ground_rx_base * sc
        ry = ground_ry_base * sc
        op = _lerp(0.90, 0.10, r_phase)
        ring_d = _wobble_ellipse_path(cx, cy, rx, ry, segments=32, amp=2.2, phase=boil_t * 4.0 + i * 1.7)
        taper_g_d = _tapered_brush_arc_path(
            cx, cy, rx * 1.01, ry * 1.01, i * 85.0 + boil_step * 4.0, 115.0,
            max_w=3.6, boil_step=boil_step, seed=470 + i * 9, steps=16,
        )
        ground_rings.append(f'<path d="{taper_g_d}" fill="{INK_SEPIA}" opacity="{op * 0.72:.2f}"/>')
        ground_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{TWILIGHT_INDIGO}" stroke-width="6.4" '
            f'opacity="{op * 0.24:.2f}"/>'
        )
        ground_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{VERMILION}" stroke-width="4.2" '
            f'opacity="{op * 0.30:.2f}"/>'
        )
        ground_rings.extend(
            _calligraphic_contour_layers(
                ring_d, width=2.2, opacity=op * 0.80, sepia_col=INK_SEPIA, ink_col=st["ink"], dash="20 6 9 5"
            )
        )
        ground_rings.append(
            f'<path d="{ring_d}" fill="none" stroke="{st["ring"]}" stroke-width="2.2" '
            f'opacity="{op:.2f}"/>'
        )
        if i % 2 == 0:
            inner_d = _wobble_ellipse_path(
                cx, cy, rx * 0.92, ry * 0.92, segments=26, amp=1.4, phase=-t_val * 3.0 + i
            )
            ground_rings.append(
                f'<path d="{inner_d}" fill="none" stroke="{st["core"]}" stroke-width="1.3" '
                f'opacity="{op * 0.85:.2f}"/>'
            )

    # v44 Aura Pressure Waves around pillar base (rising flame tongues, pebbles, heat rings, wind shear)
    apw_back: List[str] = []
    apw_front: List[str] = []
    if pressure_waves:
        aura_tone = (
            "rudra_vermilion" if style == "shakti_vermilion"
            else ("shiva_amber" if style == "shiva_amber" else "saffron_gold")
        )
        apw_r = min(beam_h * 0.48, max(hw * 2.15, 95.0))
        apw_back, apw_front = _build_aura_pressure_layers(
            cx=cx,
            cy=cy - apw_r * 0.65 * elev_scale,
            ground_y=cy,
            t_val=t_val,
            r_nom=apw_r,
            tone=aura_tone,
            view=view,
            intensity=0.78,
            seed_base=460,
            face_clearance_ratio=0.42,
            camera_pitch_deg=camera_pitch_deg,
        )

    # v78 Aerial entry aperture ellipse + dry-brush star stipples, tapered filaments & soft depth rim
    tele_v78_elems: List[str] = (
        _dry_brush_star_stipples(
            cx, cy, ground_rx_base * 1.75, ground_ry_base * 1.75,
            t_val=t_val, seed_base=1520, count=18, min_frac=0.58, max_frac=1.08, opacity_scale=0.86,
        )
        + _tapered_celestial_filaments(
            cx, cy, ground_rx_base * 1.68, ground_ry_base * 1.68,
            t_val=t_val, seed_base=1620, count=4, min_frac=0.64, max_frac=1.06, opacity_scale=0.88,
        )
        + _soft_depth_rim_ellipse(
            cx, cy, ground_rx_base * 1.78, ground_ry_base * 1.78,
            t_val=t_val, seed_base=1720, opacity_scale=0.88,
        )
    )
    tele_v78_elems.extend(
        _sepia_ink_filigree_ring(
            cx, cy, ground_rx_base * 1.54, ground_ry_base * 1.54, t_val=t_val,
            seed_base=1820, scallop_count=16, opacity_scale=0.72,
        )
    )
    if is_aerial:
        cam_t = _make_pitch_camera(cx, y_top, proj["pitch_deg"])
        top_rx, top_ry_raw = cam_t.ellipse_radii(hw * 1.08, hw * 1.08, z3=0.0)
        top_ry = top_ry_raw * 0.44
        top_ring_d = _wobble_ellipse_path(cx, y_top, top_rx, top_ry, segments=32, amp=1.3, phase=boil_t * math.tau)
        tele_v78_elems.append(
            f'<ellipse cx="{cx:.2f}" cy="{y_top:.2f}" rx="{top_rx * 1.32:.2f}" ry="{top_ry * 1.45:.2f}" '
            f'fill="{st["inner"]}" opacity="0.14"/>'
        )
        tele_v78_elems.append(
            f'<path d="{top_ring_d}" fill="{st["core"]}" fill-opacity="0.12" '
            f'stroke="{GOLD_ANTIQUE_RICH}" stroke-width="1.55" stroke-dasharray="18 8" stroke-linecap="round" opacity="0.64"/>'
        )
        for tk in range(2):
            ta = _tapered_brush_arc_path(
                cx, y_top, top_rx * 1.03, top_ry * 1.03, tk * 180.0 + 18.0 + boil_step * 2.0, 118.0,
                max_w=2.4, boil_step=boil_step, seed=1825 + tk * 7, steps=12,
            )
            tele_v78_elems.append(f'<path d="{ta}" fill="{INK_SEPIA}" opacity="0.46"/>')
        tele_v78_elems.append(
            f'<path d="{top_ring_d}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="0.95" opacity="0.68"/>'
        )

    # Rising golden motes & 12 Hz boiling sparkles flanking the face-safe center corridor (v60)
    motes: List[str] = []
    for i in range(20):
        m_phase = (t_val * _lerp(0.65, 1.35, _hash01(i, 503)) + _hash01(i + 5, 509)) % 1.0
        my = _lerp(reach_y - 6.0, y_top + beam_h * 0.08, m_phase) + _boil_12hz_jitter(i, boil_step, 511, 1.4)
        side_m = -1.0 if (i % 2 == 0) else 1.0
        sway = math.sin(m_phase * 8.0 + i * 1.9) * (hw * 0.14)
        mx = cx + side_m * hw * _lerp(0.64, 1.22, _hash01(i + 9, 521)) + sway
        tw_m = 0.65 + 0.35 * math.sin(boil_t * 6.0 * math.pi + i * 1.3)
        m_op = math.sin(m_phase * math.pi) * 0.92 * tw_m
        if i % 3 == 0:
            sz = _lerp(5.0, 9.2, _hash01(i + 13, 541)) * (0.78 + 0.28 * tw_m)
            sp_d = _sparkle_star_path(mx, my, sz, sz * 0.34, rot_deg=boil_step * 5.0 + i * 25.0)
            motes.append(
                f'<path d="{sp_d}" fill="{PARCHMENT_IVORY}" stroke="{GOLD_ANTIQUE_RICH}" '
                f'stroke-width="1.0" opacity="{m_op:.2f}"/>'
            )
        else:
            r_dot = _lerp(2.0, 4.6, _hash01(i + 17, 547))
            motes.append(
                f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{r_dot:.2f}" '
                f'fill="{st["mote"]}" stroke="{st["mote_rim"]}" stroke-width="0.9" '
                f'opacity="{m_op:.2f}"/>'
            )

    parts = [
        f'<g id="{p}_root" opacity="{master_op:.2f}">',
        "  <defs>",
        # v60 Face-safe twin-curtain horizontal beam gradient (crisp ultra-low inner alpha behind deity face/crown)
        f'    <linearGradient id="{p}_col_h" x1="0" y1="0" x2="1" y2="0">',
        f'      <stop offset="0%" stop-color="{INDIGO_SLATE}" stop-opacity="0.0"/>',
        f'      <stop offset="10%" stop-color="{INDIGO_SLATE}" stop-opacity="0.46"/>',
        f'      <stop offset="20%" stop-color="{SAFFRON_RICH}" stop-opacity="0.68"/>',
        f'      <stop offset="28%" stop-color="{GOLD_ANTIQUE_RICH}" stop-opacity="0.86"/>',
        f'      <stop offset="36%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.12"/>',
        f'      <stop offset="50%" stop-color="{INDIGO_SLATE}" stop-opacity="0.05"/>',
        f'      <stop offset="64%" stop-color="{PARCHMENT_IVORY}" stop-opacity="0.12"/>',
        f'      <stop offset="72%" stop-color="{GOLD_ANTIQUE_RICH}" stop-opacity="0.86"/>',
        f'      <stop offset="80%" stop-color="{SAFFRON_RICH}" stop-opacity="0.68"/>',
        f'      <stop offset="90%" stop-color="{INDIGO_SLATE}" stop-opacity="0.46"/>',
        f'      <stop offset="100%" stop-color="{INDIGO_SLATE}" stop-opacity="0.0"/>',
        "    </linearGradient>",
        f'    <linearGradient id="{p}_col_v" x1="0" y1="0" x2="0" y2="1">',
        f'      <stop offset="0%" stop-color="{TWILIGHT_INDIGO}" stop-opacity="0.10"/>',
        f'      <stop offset="26%" stop-color="{VERMILION}" stop-opacity="0.36"/>',
        f'      <stop offset="72%" stop-color="{st["mid"]}" stop-opacity="0.58"/>',
        f'      <stop offset="100%" stop-color="{st["inner"]}" stop-opacity="0.78"/>',
        "    </linearGradient>",
        *_silhouette_safe_radial_grad(
            f"{p}_ground_grad", amber_col=st["inner"], vermilion_col=VERMILION,
            indigo_col=TWILIGHT_INDIGO, core_col=st["core"], core_opacity=0.22, bloom_opacity=0.66
        ),
        "  </defs>",
        # Ground ripples, v53/v60 golden yantra teleport seal, cosmic crescents & back aura pressure layer
        "  " + "\n  ".join(ground_rings),
        "  " + "\n  ".join(tele_crescents),
        "  " + "\n  ".join(ground_yantra),
        "  " + "\n  ".join(tele_v78_elems),
        "  " + "\n  ".join(apw_back),
        # Multi-tier outer indigo-vermilion sacred veil, flanking nebula curls & face-safe twin-curtain pillar
        f'  <path d="{outer_pillar_d}" fill="url(#{p}_col_v)" opacity="0.22"/>',
        "  " + "\n  ".join(pillar_nebula),
        f'  <path d="{mid_pillar_d}" fill="url(#{p}_col_h)" opacity="0.88"/>',
        # v65 Variable-weight warm-sepia calligraphic ink tapers & contours framing the descending pillar
        "  " + "\n  ".join(pillar_sepia_tapers),
        "  " + "\n  ".join(_calligraphic_contour_layers(mid_left_edge_d, width=2.2, opacity=0.80, sepia_col=INK_SEPIA, ink_col=st["ink"], dash="30 9 12 7", accent_col=st["inner"])),
        "  " + "\n  ".join(_calligraphic_contour_layers(mid_right_edge_d, width=2.2, opacity=0.80, sepia_col=INK_SEPIA, ink_col=st["ink"], dash="30 9 12 7", accent_col=st["inner"])),
        # Ultra-low inner shimmer (v60 face-safe corridor so deity face/crown stays 100% crisp)
        f'  <path d="{core_pillar_d}" fill="{st["core"]}" opacity="0.06"/>',
        # Vertical crayon streaks & rising motes
        "  " + "\n  ".join(streaks),
        "  " + "\n  ".join(motes),
        # Front flame tongues, levitating ground pebbles & wind shear
        "  " + "\n  ".join(apw_front),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 6. EFFECT 3: CELESTIAL BOON RINGS
# ---------------------------------------------------------------------------

def celestial_boon_rings(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 150.0,
    tone: str = "saffron_gold",
    uid: str = "boon",
    view: str = "front",
    pressure_waves: bool = True,
    face_safe: bool = True,
    face_clearance_ratio: float = 0.42,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Expanding golden-saffron lotus blessing ripples & aura pressure waves (v44 upgraded).

    Surrounds a kneeling devotee, sage, deity, or consecrated temple prop with
    concentric hand-drawn blessing ripples, rotating folk-art lotus petals,
    warm sparkles, floating petal motes, and view-aware DBZ/JJK aura pressure
    waves (rising flame-tongue silhouettes, ground-pebble levitation motes,
    concentric heat-distortion rings, and directional wind-shear streaks).
    """
    uid = _w3_uid(uid, "boon")
    p = _sanitize_uid(uid, "boon")
    st = BOON_RING_TONES.get(tone, BOON_RING_TONES["saffron_gold"])

    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t) % 1.0
    r_nom = max(32.0, _finite(radius, 150.0))
    breath = 1.0 + 0.04 * math.sin(t_val * 2.0 * math.pi)
    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    y_plane = proj["plane_y_scale"]
    elev_scale = proj["elev_scale"]
    cam_b = _make_pitch_camera(cx, cy, proj["pitch_deg"]) if is_aerial else None

    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    clearance = _resolve_face_clearance(face_safe, face_clearance_ratio, 0.42)
    min_ripple_frac = max(0.58, clearance + 0.14) if face_safe else 0.34
    min_needle_frac = max(0.60, clearance + 0.16) if face_safe else 0.38
    min_petal_ring_frac = max(0.72, clearance + 0.24) if face_safe else 0.54
    min_mote_frac = max(0.62, clearance + 0.16) if face_safe else 0.32
    # Expanding concentric feathered shockwave & blessing ripples (v65 face-safe center pocket)
    ripples: List[str] = []
    for i in range(4):
        r_phase = (t_val * 1.0 + i / 4.0) % 1.0
        rr = r_nom * _lerp(min_ripple_frac, max(1.26, min_ripple_frac + 0.58), _ease_out_cubic(r_phase))
        op = math.sin(r_phase * math.pi) * 0.92
        rz_cy = cam_b.project(0.0, 0.0, (i - 1.5) * r_nom * 0.07)[1] if cam_b is not None else cy
        ring_d = _wobble_ellipse_path(cx, rz_cy, rr * x_scale, rr * y_plane, segments=36, amp=2.4, phase=t_val * math.tau + i * 2.1)
        ripples.append(
            f'<path d="{ring_d}" fill="none" stroke="{TWILIGHT_INDIGO}" stroke-width="9.5" '
            f'opacity="{op * 0.24:.2f}"/>'
        )
        ripples.append(
            f'<path d="{ring_d}" fill="none" stroke="{VERMILION}" stroke-width="6.2" '
            f'opacity="{op * 0.32:.2f}"/>'
        )
        ripples.extend(
            _calligraphic_contour_layers(
                ring_d, width=2.3, opacity=op * 0.78, sepia_col=INK_SEPIA, ink_col=st["ink"], dash="22 7 9 6"
            )
        )
        ripples.append(
            f'<path d="{ring_d}" fill="none" stroke="{st["ring_main"]}" stroke-width="2.4" '
            f'opacity="{op:.2f}"/>'
        )
        inner_d = _wobble_ellipse_path(
            cx, rz_cy, rr * 0.94 * x_scale, rr * 0.94 * y_plane, segments=32, amp=1.5, phase=-t_val * math.tau + i
        )
        ripples.append(
            f'<path d="{inner_d}" fill="none" stroke="{PARCHMENT_IVORY}" stroke-width="1.6" '
            f'opacity="{op * 0.90:.2f}"/>'
        )
    # Tapered radial divine light needles bursting outward
    for ni in range(16):
        ang = (ni / 16.0) * 360.0 + t_val * 45.0
        rad = math.radians(ang)
        nx0 = cx + math.cos(rad) * r_nom * min_needle_frac * x_scale
        ny0 = cy + math.sin(rad) * r_nom * min_needle_frac * y_plane
        r_out = r_nom * (1.18 + 0.28 * _hash01(ni, 631))
        nx1 = cx + math.cos(rad) * r_out * x_scale
        ny1 = cy + math.sin(rad) * r_out * y_plane
        ripples.append(
            f'<path d="{_tapered_needle_path(nx0, ny0, nx1, ny1, r_nom * (0.022 if ni % 2 == 0 else 0.012), belly_u=0.22)}" '
            f'fill="{PARCHMENT_IVORY if ni % 2 == 0 else st["halo_mid"]}" opacity="0.62"/>'
        )

    # v44 Aura Pressure Waves (rising flame-tongue silhouettes, pebbles, heat rings, wind shear)
    apw_back: List[str] = []
    apw_front: List[str] = []
    if pressure_waves:
        aura_tone = (
            "shiva_amber" if tone == "shiva_amber"
            else ("rudra_vermilion" if tone == "lotus_rose" else "saffron_gold")
        )
        boon_ground_y = (cy + r_nom * 0.24 * proj["cos_p"]) if is_aerial else (cy + r_nom * 0.84 * elev_scale)
        apw_back, apw_front = _build_aura_pressure_layers(
            cx=cx,
            cy=cy,
            ground_y=boon_ground_y,
            t_val=t_val,
            r_nom=r_nom * 0.94,
            tone=aura_tone,
            view=view,
            intensity=0.80,
            seed_base=580,
            face_clearance_ratio=clearance,
            camera_pitch_deg=camera_pitch_deg,
        )

    # Gently rotating scalloped lotus blessing ring (v65 face-safe outer crown framing)
    petal_ring_r = r_nom * min_petal_ring_frac * breath
    petal_len = r_nom * 0.24
    petal_hw = r_nom * 0.095
    petal_d = _lotus_petal_path(petal_len, petal_hw)
    lotus_rot = (t_val * 30.0) % 30.0
    lotus_petals: List[str] = []
    num_petals = 12
    for i in range(num_petals):
        ang = lotus_rot + i * (360.0 / num_petals)
        rad = math.radians(ang)
        px = cx + math.cos(rad) * petal_ring_r * x_scale
        py = cy + math.sin(rad) * petal_ring_r * y_plane
        # In aerial views, project the outward petal tangent & foreshorten length cleanly
        if is_aerial:
            rot_out = math.degrees(math.atan2(math.sin(rad) * y_plane, math.cos(rad) * x_scale)) + 90.0
            p_len_sc = math.hypot(math.cos(rad) * x_scale, math.sin(rad) * y_plane)
            p_xform = f'translate({px:.2f},{py:.2f}) rotate({rot_out:.2f}) scale(1.0,{max(0.55, p_len_sc):.3f})'
        else:
            rot_out = ang + 90.0
            p_xform = f'translate({px:.2f},{py:.2f}) rotate({rot_out:.2f})'
        lotus_petals.append(
            f'<g transform="{p_xform}">'
            f'<path d="{petal_d}" fill="url(#{p}_petal_grad)" stroke="{INK_SEPIA}" '
            f'stroke-width="1.25" opacity="0.76"/>'
            f'<line x1="0" y1="{-petal_len * 0.16:.2f}" x2="0" y2="{-petal_len * 0.72:.2f}" '
            f'stroke="{st["halo_core"]}" stroke-width="0.95" stroke-linecap="round" opacity="0.72"/>'
            f"</g>"
        )

    # Floating sacred petal motes drifting upward & gently swaying
    drifting_petals: List[str] = []
    mini_petal_d = _lotus_petal_path(r_nom * 0.11, r_nom * 0.048)
    for i in range(10):
        ph = (t_val * 1.0 + _hash01(i + 3, 607)) % 1.0
        ang = _hash01(i + 7, 613) * 360.0 + math.sin(t_val * math.tau + i) * 12.0
        dist = r_nom * _lerp(min_mote_frac, max(1.20, min_mote_frac + 0.50), _hash01(i + 11, 617))
        px, py = _polar(cx, cy, dist, ang)
        px = cx + (px - cx) * x_scale
        py = cy + (py - cy) * y_plane - ph * r_nom * 0.42 * elev_scale
        px += math.sin(ph * 6.0 + i) * (r_nom * 0.06)
        p_rot = _hash01(i + 17, 619) * 360.0 + math.sin(t_val * math.tau + i) * 24.0
        p_op = math.sin(ph * math.pi) * 0.88
        drifting_petals.append(
            f'<g transform="translate({px:.2f},{py:.2f}) rotate({p_rot:.2f})" opacity="{p_op:.2f}">'
            f'<path d="{mini_petal_d}" fill="{st["petal_fill"]}" stroke="{st["petal_tip"]}" stroke-width="1.0"/>'
            f"</g>"
        )

    # Floating warm 4-point sparkles & soft glow bindus (v60 face-safe outer band + 12 Hz boil)
    sparkles: List[str] = []
    for i in range(14):
        ang = _hash01(i, 641) * 360.0 - math.sin(t_val * math.tau + i * 0.7) * 8.0
        dist = r_nom * _lerp(min_mote_frac, max(1.18, min_mote_frac + 0.48), _hash01(i + 5, 643))
        sx, sy = _polar(cx, cy, dist, ang)
        sx = cx + (sx - cx) * x_scale + _boil_12hz_jitter(i, boil_step, 645, 1.3)
        sy = cy + (sy - cy) * y_plane + _boil_12hz_jitter(i + 7, boil_step, 649, 1.3)
        twinkle = 0.5 + 0.5 * math.sin(boil_t * 6.0 * math.pi + i * 1.4)
        if i % 2 == 0:
            sz = r_nom * _lerp(0.035, 0.064, _hash01(i + 9, 647)) * (0.65 + 0.45 * twinkle)
            sp_d = _sparkle_star_path(sx, sy, sz, sz * 0.34, rot_deg=boil_step * 10.0 + i * 19.0)
            sparkles.append(
                f'<path d="{sp_d}" fill="{st["spark"]}" stroke="{st["spark_rim"]}" '
                f'stroke-width="0.9" opacity="{_lerp(0.35, 0.96, twinkle):.2f}"/>'
            )
        else:
            dr = _lerp(1.8, 3.8, _hash01(i + 13, 653))
            sparkles.append(
                f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{dr:.2f}" '
                f'fill="{st["spark"]}" opacity="{_lerp(0.32, 0.88, twinkle):.2f}"/>'
            )

    # v53/v65/v78 Painterly nebula cloud curls framing the outer blessing halo (aerial-foreshortened)
    boon_nebula = _painterly_nebula_curls(
        cx, cy, r_nom * 1.12 * x_scale, r_nom * 1.12 * y_plane, t_val=t_val,
        seed_base=659, count=6, inner_frac=max(0.64, clearance + 0.16) if face_safe else 0.46, outer_frac=0.98,
        plum_col=NEBULA_PLUM, gold_col=GOLD_ANTIQUE_RICH,
        saffron_col=SAFFRON_RICH, ivory_col=PARCHMENT_IVORY, opacity_scale=0.86,
    )
    # v53/v65/v78 Deeper concentric Sanskrit-inspired golden yantra lattice + outer cosmic crescents & motes
    boon_yantra = _concentric_yantra_geometry(
        cx, cy, r_outer=r_nom * 1.04, t_val=t_val,
        x_scale=x_scale, y_squash=y_plane,
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=max(0.60, clearance + 0.16) if face_safe else 0.48, include_bhupura=True, opacity_scale=0.88,
    )
    boon_crescents = _cosmic_crescent_arcs_and_motes(
        cx, cy, r_nom * 1.12 * x_scale, r_nom * 1.12 * y_plane, t_val=t_val,
        seed_base=1310, inner_safe_frac=max(0.64, clearance + 0.18) if face_safe else 0.56, outer_frac=1.08,
        arc_count=4, mote_count=12, opacity_scale=0.90,
    )
    boon_v78_tex = (
        _dry_brush_star_stipples(
            cx, cy, r_nom * 1.14 * x_scale, r_nom * 1.14 * y_plane,
            t_val=t_val, seed_base=1530, count=18,
            min_frac=max(0.62, clearance + 0.16) if face_safe else 0.48, max_frac=1.08, opacity_scale=0.82,
        )
        + _tapered_celestial_filaments(
            cx, cy, r_nom * 1.10 * x_scale, r_nom * 1.10 * y_plane,
            t_val=t_val, seed_base=1630, count=4,
            min_frac=max(0.68, clearance + 0.20) if face_safe else 0.56, max_frac=1.06, opacity_scale=0.82,
        )
        + _sepia_ink_filigree_ring(
            cx, cy, r_nom * 1.04 * x_scale, r_nom * 1.04 * y_plane,
            t_val=t_val, seed_base=1830, scallop_count=16, opacity_scale=0.82,
        )
        + _soft_depth_rim_ellipse(
            cx, cy, r_nom * 1.16 * x_scale, r_nom * 1.16 * y_plane,
            t_val=t_val, seed_base=1730, opacity_scale=0.80,
        )
    )
    boon_glyphs: List[str] = []
    bg_sz = _clamp(r_nom * 0.072, 6.5, 13.0)
    for gi in range(8):
        g_ang = (t_val * 24.0) + gi * 45.0
        g_rad = math.radians(g_ang)
        gx = cx + math.cos(g_rad) * r_nom * 0.88 * x_scale
        gy = cy + math.sin(g_rad) * r_nom * 0.88 * y_plane
        boon_glyphs.append(
            _sanskrit_mantra_glyph(
                gx, gy, bg_sz, variant=gi, rot_deg=g_ang + 90.0,
                stroke_col=PARCHMENT_IVORY, ink_col=INK_SEPIA, opacity=0.78,
            )
        )

    grain = _crayon_stipple_dots(
        cx, cy, r_nom * 0.92 * x_scale, r_nom * 0.92 * y_plane, count=18, color=st["halo_mid"], seed=673, opacity=0.38,
        min_frac=min(0.85, clearance * 1.08) if face_safe else 0.0,
    )
    pocket_ry_sc = max(0.76, y_plane) if is_aerial else 1.0
    pocket_elems = (
        _face_safe_pocket_overlay(
            cx, cy, r_nom * clearance * x_scale, r_nom * clearance * pocket_ry_sc,
            grad_id=f"{p}_pocket_grad", boil_step=boil_step, seed=677,
            rim_col=PARCHMENT_IVORY, sepia_col=INK_SEPIA, gold_col=GOLD_ANTIQUE_RICH,
        )
        if face_safe and clearance > 0.0
        else []
    )

    parts = [
        f'<g id="{p}_root">',
        "  <defs>",
        *_silhouette_safe_radial_grad(
            f"{p}_halo_grad", amber_col=GOLD_ANTIQUE_RICH, vermilion_col=SAFFRON_RICH,
            indigo_col=INDIGO_SLATE, core_col=st["halo_core"], core_opacity=0.04, bloom_opacity=0.48
        ),
        *_face_safe_radial_falloff_grad(f"{p}_safe_center", slate_col=INDIGO_SLATE, plum_col=NEBULA_PLUM, inner_alpha=0.04, mid_alpha=0.11),
        *_face_safe_pocket_grad(f"{p}_pocket_grad", ivory_col=PARCHMENT_IVORY, gold_col=GOLD_LIGHT, slate_col=INDIGO_SLATE),
        f'    <linearGradient id="{p}_petal_grad" x1="0" y1="1" x2="0" y2="0">',
        f'      <stop offset="0%" stop-color="{st["halo_core"]}" stop-opacity="0.92"/>',
        f'      <stop offset="55%" stop-color="{st["petal_fill"]}" stop-opacity="0.88"/>',
        f'      <stop offset="100%" stop-color="{st["petal_tip"]}" stop-opacity="0.85"/>',
        "    </linearGradient>",
        "  </defs>",
        # Soft radiant blessing halo + v53/v60 nebula curls, cosmic crescent arcs & golden yantra geometry
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{r_nom * 1.18 * breath * x_scale:.2f}" ry="{r_nom * 1.18 * breath * y_plane:.2f}" fill="url(#{p}_halo_grad)"/>',
        "  " + "\n  ".join(boon_nebula),
        "  " + "\n  ".join(boon_crescents),
        "  " + "\n  ".join(boon_yantra),
        "  " + "\n  ".join(boon_v78_tex),
        # Back aura pressure-wave heat rings & flames
        "  " + "\n  ".join(apw_back),
        # Expanding lotus blessing ripples
        "  " + "\n  ".join(ripples),
        # Rotating lotus petal wreath & outer Sanskrit mantra micro-glyphs
        "  " + "\n  ".join(lotus_petals),
        "  " + "\n  ".join(boon_glyphs),
        # v65 Face-safe luminous center pocket cushion & framing calligraphic rim
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{r_nom * max(0.56, clearance * 1.15) * x_scale:.2f}" ry="{r_nom * max(0.58, clearance * 1.15) * pocket_ry_sc:.2f}" fill="url(#{p}_safe_center)"/>',
        "  " + "\n  ".join(pocket_elems),
        # Floating petal motes, sparkles, and warm crayon grain
        "  " + "\n  ".join(drifting_petals),
        "  " + "\n  ".join(sparkles),
        "  " + "\n  ".join(grain),
        # Front flame tongues, levitating ground pebbles & wind-shear streaks
        "  " + "\n  ".join(apw_front),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 7. EFFECT 4: ASURA MAYA MIST
# ---------------------------------------------------------------------------

def asura_maya_mist(
    cx: float,
    cy: float,
    t: float = 0.5,
    width: float = 320.0,
    height: float = 200.0,
    tone: str = "plum_ochre",
    uid: str = "maya",
    view: str = "front",
    pressure_waves: bool = True,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Swirling 2.5D hand-drawn twilight-plum, deep-wine & ochre Maya mist (v44 upgraded).

    Curls textured illusion smoke tendrils around an Asura, disguised being,
    or cursed prop using warm folk-art crayon grain, sinusoidal ribbons, and
    v44 aura pressure-wave plumes (rising flame-tongue wisps, heat distortion,
    levitating earth pebbles, and directional wind shear).
    """
    uid = _w3_uid(uid, "maya")
    p = _sanitize_uid(uid, "maya")
    st = MAYA_MIST_TONES.get(tone, MAYA_MIST_TONES["plum_ochre"])

    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t)
    w = max(80.0, _finite(width, 320.0))
    h = max(60.0, _finite(height, 200.0))
    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    shear_bias = proj["shear_bias"]
    elev_scale = proj["elev_scale"]
    rx = w * 0.5 * (0.84 + 0.16 * x_scale)
    if is_aerial:
        cam_m = _make_pitch_camera(cx, cy, proj["pitch_deg"])
        _, proj_ry = cam_m.ellipse_radii(rx, rx, z3=0.0)
        ry = min(h * 0.58, max(h * 0.34, proj_ry * 0.88))
    else:
        cam_m = None
        ry = h * 0.5

    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    # Layered organic smoke cloud puffs strictly framing the outer perimeter (v60 face-safe center)
    puffs: List[str] = []
    for i in range(7):
        ang = (i / 7.0) * 2.0 * math.pi + t_val * math.tau
        px = cx + math.cos(ang) * rx * _lerp(0.70, 0.90, _hash01(i, 701)) + shear_bias * rx * 0.06
        py = cy + math.sin(ang) * ry * _lerp(0.64, 0.84, _hash01(i + 3, 709))
        prx = rx * _lerp(0.18, 0.29, _hash01(i + 7, 719))
        pry = ry * _lerp(0.18, 0.30, _hash01(i + 11, 727))
        col = NEBULA_PLUM if (i % 3 == 0) else (st["wine"] if (i % 3 == 1) else st["base_deep"])
        px += _boil_12hz_jitter(i, boil_step, 729, 1.8)
        if cam_m is not None:
            z_puff = ((i % 3) - 1) * 18.0
            py = cam_m.project(0.0, (py - cy) / max(0.2, proj["sin_p"]), z_puff)[1]
        py += _boil_12hz_jitter(i + 11, boil_step, 731, 1.8)
        puff_d = _wobble_ellipse_path(px, py, prx, pry, segments=26, amp=4.4, phase=boil_t * math.tau + i * 1.6)
        puffs.append(
            f'<path d="{puff_d}" fill="{col}" stroke="{INK_SEPIA}" stroke-width="2.0" '
            f'stroke-dasharray="22 8 10 6" stroke-linecap="round" opacity="0.46"/>'
        )

    # v53 Painterly warm indigo-plum & antique-gold/saffron nebula curls framing the Maya vortex
    maya_nebula = _painterly_nebula_curls(
        cx, cy, rx * 1.02, ry * 1.02, t_val=t_val,
        seed_base=733, count=6, inner_frac=0.62, outer_frac=0.98,
        plum_col=NEBULA_PLUM, gold_col=GOLD_ANTIQUE_RICH,
        saffron_col=SAFFRON_RICH, ivory_col=PARCHMENT_IVORY, opacity_scale=0.92,
    )
    # v53/v60 Subtle fractured golden yantra seal arcs + indigo-slate cosmic crescents & 12 Hz motes
    maya_yantra = _concentric_yantra_geometry(
        cx, cy, r_outer=min(rx, ry) * 1.02, t_val=-t_val,
        x_scale=rx / max(1.0, min(rx, ry)), y_squash=ry / max(1.0, min(rx, ry)),
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=0.64, include_bhupura=False, opacity_scale=0.62,
    )
    maya_crescents = _cosmic_crescent_arcs_and_motes(
        cx, cy, rx * 1.06, ry * 1.06, t_val=t_val,
        seed_base=1360, inner_safe_frac=0.66, outer_frac=1.08,
        arc_count=4, mote_count=10, opacity_scale=0.88,
    )

    # Swirling tapered Maya smoke tendrils routed outside the central silhouette pocket
    tendrils: List[str] = []
    tendril_count = 6
    for idx in range(tendril_count):
        base_ang = (idx / float(tendril_count)) * 2.0 * math.pi + t_val * math.tau
        dir_sign = 1.0 if (idx % 2 == 0) else -1.0
        segs = 18
        top_pts: List[Tuple[float, float]] = []
        bot_pts: List[Tuple[float, float]] = []
        spine_pts: List[Tuple[float, float]] = []
        max_tw = min(rx, ry) * _lerp(0.11, 0.17, _hash01(idx, 751))

        for s in range(segs + 1):
            u = s / float(segs)
            theta = base_ang + dir_sign * (u * 2.05 + 0.30 * math.sin(u * 5.0 + boil_t * math.tau))
            rad_x = rx * _lerp(0.66, 1.06, u)
            rad_y = ry * _lerp(0.64, 1.02, u)
            b_jx = _boil_12hz_jitter(idx * 19 + s, boil_step, 757, 1.5) * math.sin(u * math.pi)
            b_jy = _boil_12hz_jitter(idx * 23 + s + 5, boil_step, 761, 1.5) * math.sin(u * math.pi)
            sx = cx + math.cos(theta) * rad_x + shear_bias * rx * 0.08 * u + b_jx
            sy = cy + math.sin(theta) * rad_y - u * ry * 0.16 * elev_scale + b_jy
            spine_pts.append((sx, sy))

        for s in range(segs + 1):
            u = s / float(segs)
            sx, sy = spine_pts[s]
            p_prev = spine_pts[max(0, s - 1)]
            p_next = spine_pts[min(segs, s + 1)]
            tx = p_next[0] - p_prev[0]
            ty = p_next[1] - p_prev[1]
            mag = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / mag, tx / mag
            hw = max_tw * math.sin(u * math.pi) * (1.12 - 0.35 * u)
            top_pts.append((sx + nx * hw, sy + ny * hw))
            bot_pts.append((sx - nx * hw, sy - ny * hw))

        tendril_d = _ribbon_polygon_path(top_pts, bot_pts)
        fill_col = st["base_deep"] if (idx % 3 == 0) else (st["wine"] if (idx % 3 == 1) else st["smoke_mid"])
        rim_col = st["ochre_rim"] if (idx % 2 == 0) else st["smoke_soft"]

        # Outer indigo-vermilion luminance mantle + hand-drawn warm-sepia calligraphic contour
        tendrils.append(
            f'<path d="{tendril_d}" fill="{fill_col}" stroke="{INK_SEPIA}" '
            f'stroke-width="2.1" stroke-linejoin="round" opacity="0.66"/>'
        )
        tendrils.append(
            f'<path d="{tendril_d}" fill="none" stroke="{st["ink"]}" '
            f'stroke-width="1.35" stroke-dasharray="22 7 9 6" stroke-linecap="round" opacity="0.72"/>'
        )
        spine_d = "M " + " L ".join(f"{pt[0]:.2f} {pt[1]:.2f}" for pt in spine_pts[2:-1])
        tendrils.append(
            f'<path d="{spine_d}" fill="none" stroke="{VERMILION if idx % 2 == 1 else st["ochre_glow"]}" '
            f'stroke-width="3.2" stroke-linecap="round" opacity="0.34"/>'
        )
        tendrils.append(
            f'<path d="{spine_d}" fill="none" stroke="{rim_col}" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-dasharray="14 8 6 6" opacity="0.78"/>'
        )
        # v65 Variable-weight warm-sepia calligraphic ink taper sculpting each Maya tendril edge
        taper_edge_d = _variable_weight_sepia_taper_path(
            top_pts, max_w=4.2, min_w=0.5, boil_step=boil_step, seed=763 + idx * 13, jitter_amp=1.05, wave_freq=2.5,
        )
        tendrils.append(f'<path d="{taper_edge_d}" fill="{INK_SEPIA}" opacity="0.82"/>')

    # v44 Maya aura pressure wave overlay
    apw_back: List[str] = []
    apw_front: List[str] = []
    if pressure_waves:
        maya_ground_y = (cy + ry * 0.22 * proj["cos_p"]) if is_aerial else (cy + ry * 0.78 * elev_scale)
        apw_back, apw_front = _build_aura_pressure_layers(
            cx=cx,
            cy=cy,
            ground_y=maya_ground_y,
            t_val=t_val % 1.0,
            r_nom=min(rx, ry) * (1.02 if is_aerial else 1.05),
            tone="asura_plum",
            view=view,
            intensity=0.72,
            seed_base=770,
            face_clearance_ratio=0.40,
            camera_pitch_deg=camera_pitch_deg,
        )

    # Illusory ochre-gold wisps & 12 Hz boiling star motes (v60 face-safe outer band >= 0.62)
    wisps: List[str] = []
    for i in range(14):
        ph = (t_val * float(1 + (i % 2)) + _hash01(i + 5, 797)) % 1.0
        ang = _hash01(i + 9, 809) * 2.0 * math.pi + ph * 1.6
        wx = cx + math.cos(ang) * rx * _lerp(0.62, 0.98, _hash01(i + 13, 811)) + _boil_12hz_jitter(i, boil_step, 813, 1.3)
        wy = cy + math.sin(ang) * ry * _lerp(0.60, 0.94, _hash01(i + 17, 821)) - ph * ry * 0.18 + _boil_12hz_jitter(i + 5, boil_step, 819, 1.3)
        tw_w = 0.65 + 0.35 * math.sin(boil_t * 6.0 * math.pi + i * 1.5)
        w_op = math.sin(ph * math.pi) * 0.86 * tw_w
        if i % 3 == 0:
            sz = _lerp(4.5, 8.2, _hash01(i + 23, 827)) * (0.76 + 0.30 * tw_w)
            sp_d = _sparkle_star_path(wx, wy, sz, sz * 0.32, rot_deg=boil_step * 10.0 + i * 31.0)
            wisps.append(
                f'<path d="{sp_d}" fill="{st["wisp_core"]}" stroke="{st["ochre_glow"]}" '
                f'stroke-width="1.0" opacity="{w_op:.2f}"/>'
            )
        else:
            dr = _lerp(1.8, 3.8, _hash01(i + 29, 839))
            col = st["ochre_glow"] if (i % 2 == 0) else st["smoke_soft"]
            wisps.append(
                f'<circle cx="{wx:.2f}" cy="{wy:.2f}" r="{dr:.2f}" fill="{col}" opacity="{w_op:.2f}"/>'
            )

    maya_v78_tex = (
        _dry_brush_star_stipples(
            cx, cy, rx * 1.04, ry * 1.04,
            t_val=t_val, seed_base=1540, count=18, min_frac=0.60, max_frac=1.08, opacity_scale=0.84,
        )
        + _tapered_celestial_filaments(
            cx, cy, rx * 1.02, ry * 1.02,
            t_val=t_val, seed_base=1640, count=4, min_frac=0.66, max_frac=1.06, opacity_scale=0.82,
        )
        + _soft_depth_rim_ellipse(
            cx, cy, rx * 1.08, ry * 1.06,
            t_val=t_val, seed_base=1740, opacity_scale=0.84, ink_col=NEBULA_PLUM, rim_col=st["ochre_rim"],
        )
    )
    grain = _crayon_stipple_dots(
        cx, cy, rx * 0.95, ry * 0.90, count=24, color=st["ochre_rim"], seed=853, opacity=0.36, min_frac=0.56
    )

    parts = [
        f'<g id="{p}_root">',
        "  <defs>",
        # v60 Face-safe inner radial falloff (crisp ultra-low inner alpha behind deity face/crown)
        f'    <radialGradient id="{p}_mist_grad" cx="50%" cy="50%" r="54%">',
        f'      <stop offset="0%" stop-color="{INDIGO_SLATE}" stop-opacity="0.04"/>',
        f'      <stop offset="36%" stop-color="{NEBULA_PLUM}" stop-opacity="0.08"/>',
        f'      <stop offset="62%" stop-color="{st["wine"]}" stop-opacity="0.52"/>',
        f'      <stop offset="78%" stop-color="{SAFFRON_RICH}" stop-opacity="0.26"/>',
        f'      <stop offset="90%" stop-color="{INDIGO_SLATE}" stop-opacity="0.18"/>',
        f'      <stop offset="100%" stop-color="{INDIGO_SLATE}" stop-opacity="0.0"/>',
        "    </radialGradient>",
        *_face_safe_radial_falloff_grad(f"{p}_safe_center", slate_col=INDIGO_SLATE, plum_col=NEBULA_PLUM, inner_alpha=0.04, mid_alpha=0.10),
        "  </defs>",
        # Soft under-mist wash, v53/v60 nebula curls, indigo-slate cosmic crescents & fractured yantra arcs
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx * 1.12:.2f}" ry="{ry * 1.08:.2f}" fill="url(#{p}_mist_grad)"/>',
        "  " + "\n  ".join(maya_nebula),
        "  " + "\n  ".join(maya_crescents),
        "  " + "\n  ".join(maya_yantra),
        "  " + "\n  ".join(maya_v78_tex),
        "  " + "\n  ".join(apw_back),
        # Layered outer-ring smoke puffs & swirling Maya tendrils
        "  " + "\n  ".join(puffs),
        "  " + "\n  ".join(tendrils),
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx * 0.56:.2f}" ry="{ry * 0.56:.2f}" fill="url(#{p}_safe_center)"/>',
        # Illusory wisps, crayon grain & front pebbles/shear
        "  " + "\n  ".join(wisps),
        "  " + "\n  ".join(grain),
        "  " + "\n  ".join(apw_front),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 8. EFFECT 5: COSMIC VISHWAROOPA RINGS (WITH JJK DOMAIN EXPANSION FIELD)
# ---------------------------------------------------------------------------

def _draw_sun_node(x: float, y: float, r: float, rot_deg: float) -> str:
    """Tiny warm antique-gold & saffron Surya (sun) orbit node."""
    rays: List[str] = []
    for i in range(8):
        ang = rot_deg + i * 45.0
        x0, y0 = _polar(x, y, r * 1.15, ang)
        x1, y1 = _polar(x, y, r * 1.85, ang)
        rays.append(
            f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
            f'stroke="{SAFFRON}" stroke-width="1.4" stroke-linecap="round"/>'
        )
    return (
        "<g>"
        + "".join(rays)
        + f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{CREAM_CORE}" '
        + f'stroke="{INK}" stroke-width="1.3"/>'
        + f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r * 0.58:.2f}" fill="{GOLD_MID}"/>'
        + "</g>"
    )


def _draw_moon_node(x: float, y: float, r: float, rot_deg: float) -> str:
    """Tiny warm ivory Chandra (crescent moon) orbit node."""
    outer_r = r * 1.05
    inner_r = r * 0.84
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot_deg:.2f})">'
        f'<circle cx="0" cy="0" r="{outer_r * 1.25:.2f}" fill="{GOLD_LIGHT}" opacity="0.28"/>'
        f'<path d="M 0 {-outer_r:.2f} A {outer_r:.2f} {outer_r:.2f} 0 1 0 0 {outer_r:.2f} '
        f'A {inner_r:.2f} {inner_r:.2f} 0 1 1 0 {-outer_r:.2f} Z" '
        f'fill="{PARCHMENT_IVORY}" stroke="{INK}" stroke-width="1.25" stroke-linejoin="round"/>'
        f"</g>"
    )


def _draw_lotus_node(x: float, y: float, r: float, rot_deg: float) -> str:
    """Tiny 5-petal folk-art Padma (lotus) orbit node."""
    petal_d = _lotus_petal_path(r * 1.55, r * 0.62)
    petals: List[str] = []
    for k, ang_off in enumerate((-52.0, -26.0, 0.0, 26.0, 52.0)):
        col = LOTUS_BLUSH if (k in (1, 2, 3)) else LOTUS_ROSE
        petals.append(
            f'<path d="{petal_d}" fill="{col}" stroke="{INK}" stroke-width="1.0" '
            f'transform="rotate({ang_off:.1f})"/>'
        )
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) rotate({rot_deg:.2f})">'
        + "".join(petals)
        + f'<circle cx="0" cy="{-r * 0.18:.2f}" r="{r * 0.36:.2f}" fill="{GOLD_MID}" stroke="{INK}" stroke-width="0.9"/>'
        + "</g>"
    )


# ---------------------------------------------------------------------------
# 9. EFFECT 6: JUJUTSU KAISEN-INSPIRED MYTHIC DOMAIN EXPANSION
# ---------------------------------------------------------------------------

def domain_expansion(
    cx: float = 540.0,
    cy: float = 540.0,
    t: float = 0.5,
    radius: float = 240.0,
    theme: str = "brahmanda_amber",
    view: str = "front",
    intensity: float = 1.0,
    uid: str = "dom",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.42,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Jujutsu Kaisen-inspired Mythic Cosmic Domain Expansion sphere (Kit v44.0.0).

    Renders a multi-layered sacred cosmic mandala domain in warm grainy crayon
    storybook style:
      1. Warm-amber / vermilion / plum atmospheric shift halo.
      2. Expanding warm-ink boundary dome with organic crayon contour & ink-wash rim.
      3. Perspective floor-grid warp clipped cleanly inside the dome interior.
      4. Floating gilded constellation filaments & twinkling nakshatra nodes.
      5. Concentric rotating Sanskrit / Yantra lotus rings (interlocking
         Shatkona triangles, scalloped lotus wreath, and calligraphic mantra glyphs).
      6. Warm crayon paper-tooth stipple grain.

    Args:
        cx, cy: Center coordinates of the cosmic domain sphere.
        t: Animation progress (continuous or [0.0, 1.0]; safe for any finite/non-finite value).
        radius: Nominal dome radius in SVG units.
        theme: One of ``"brahmanda_amber"``, ``"rudra_vermilion"``,
            ``"maya_plum"``, ``"vaikuntha_lotus"``.
        view: Camera perspective ``"front"``, ``"3/4"``, or ``"side"``.
        intensity: Visual strength multiplier clamped to [0.25, 1.5].
        uid: Unique prefix for all ``<defs>`` IDs in the returned fragment.
    """
    uid = _w3_uid(uid, "dom")
    p = _sanitize_uid(uid, "dom")
    th = DOMAIN_EXPANSION_THEMES.get(theme, DOMAIN_EXPANSION_THEMES["brahmanda_amber"])

    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t) % 1.0
    r_nom = max(60.0, _finite(radius, 240.0))
    inten = _clamp(intensity, 0.25, 1.5)
    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    g_squash = proj["ground_squash"]
    shear_bias = proj["shear_bias"]
    y_plane = proj["plane_y_scale"]
    dome_ry_sc = proj["dome_ry_scale"]
    cam_d = _make_pitch_camera(cx, cy, proj["pitch_deg"]) if is_aerial else None

    # Smooth domain expansion breath (expands rapidly at start, then breathes majestically)
    expand_env = _lerp(0.86, 1.04, _ease_out_cubic(min(1.0, t_val * 2.2))) if t_val < 0.45 else (
        1.02 + 0.03 * math.sin((t_val - 0.45) * 4.0 * math.pi)
    )
    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    clearance = _resolve_face_clearance(face_safe, face_clearance_ratio, 0.42)
    r_clear = r_nom * clearance
    clear_rx = r_clear * x_scale
    clear_ry = r_clear * (max(0.76, y_plane) if is_aerial else 1.0)
    dome_rx = r_nom * 1.07 * expand_env * (1.0 - 0.12 * shear_bias)
    dome_ry = r_nom * 1.02 * expand_env * (dome_ry_sc if is_aerial else 1.0)
    dome_d = _wobble_ellipse_path(cx, cy, dome_rx, dome_ry, segments=48, amp=2.8, phase=boil_t * math.tau)

    # 1. Expanding warm-ink boundary shock-lip ripples
    boundary_ripples: List[str] = []
    for i in range(2):
        rph = (t_val * 1.0 + i * 0.5) % 1.0
        sc = _lerp(0.92, 1.08, _ease_out_cubic(rph))
        rop = math.sin(rph * math.pi) * 0.62 * min(1.0, inten)
        rd = _wobble_ellipse_path(cx, cy, dome_rx * sc, dome_ry * sc, segments=44, amp=3.6, phase=-t_val * math.tau + i * 2.2)
        boundary_ripples.append(
            f'<path d="{rd}" fill="none" stroke="{th["dome_ink"]}" stroke-width="5.2" '
            f'stroke-dasharray="28 10 12 8" opacity="{rop * 0.72:.2f}"/>'
        )
        boundary_ripples.append(
            f'<path d="{rd}" fill="none" stroke="{th["dome_rim"]}" stroke-width="1.9" opacity="{rop:.2f}"/>'
        )

    # 2. Perspective floor-grid warp (eye-level curved floor OR native 3D bird's-eye PitchCamera grid)
    floor_elems: List[str] = []
    if cam_d is not None:
        z_floor = -r_nom * 0.20
        fcx, fcy = cam_d.project(0.0, 0.0, z_floor)
        for row in range(1, 5):
            rf_g = dome_rx * (0.48 + 0.135 * row)
            grx_g, gry_g = cam_d.ellipse_radii(rf_g, rf_g, z3=z_floor)
            gd = _wobble_ellipse_path(fcx, fcy, grx_g, gry_g, segments=36, amp=1.4, phase=t_val * 4.0 + row)
            floor_elems.append(
                f'<path d="{gd}" fill="none" stroke="{th["grid_line"]}" stroke-width="{1.05 + row * 0.18:.2f}" '
                f'stroke-dasharray="16 6" opacity="{(0.38 + row * 0.10) * min(1.0, inten):.2f}"/>'
            )
        for m_i in range(12):
            ang_m = (m_i / 12.0) * math.tau + t_val * 0.25
            r_in_m = max(r_clear * 1.12, dome_rx * 0.46) if (face_safe and clearance > 0.0) else dome_rx * 0.22
            r_out_m = dome_rx * 1.02
            p0x, p0y = cam_d.project(math.cos(ang_m) * r_in_m, math.sin(ang_m) * r_in_m, z_floor)
            p1x, p1y = cam_d.project(math.cos(ang_m) * r_out_m, math.sin(ang_m) * r_out_m, z_floor)
            floor_elems.append(
                f'<line x1="{p0x:.2f}" y1="{p0y:.2f}" x2="{p1x:.2f}" y2="{p1y:.2f}" '
                f'stroke="{th["grid_glow"]}" stroke-width="1.15" opacity="{0.52 * min(1.0, inten):.2f}"/>'
            )
        seal_rx, seal_ry = cam_d.ellipse_radii(dome_rx * 0.72, dome_rx * 0.72, z3=z_floor)
        seal_d = _wobble_ellipse_path(fcx, fcy, seal_rx, seal_ry, segments=36, amp=1.6, phase=t_val * 5.0)
        floor_elems.append(
            f'<path d="{seal_d}" fill="none" stroke="{th["yantra_main"]}" stroke-width="2.0" '
            f'stroke-dasharray="14 6" opacity="0.76"/>'
        )
    else:
        horizon_y = max(cy + dome_ry * 0.24, cy + clear_ry * 0.92) if (face_safe and clearance > 0.0) else (cy + dome_ry * 0.24)
        floor_bot_y = cy + dome_ry * 1.02
        vp_x = cx + shear_bias * dome_rx * 0.18
        vp_y = horizon_y - dome_ry * 0.08
        for row in range(6):
            u = ((row / 6.0) + t_val * 0.35) % 1.0
            u_persp = u * u
            ly = _lerp(horizon_y, floor_bot_y, u_persp)
            span_x = dome_rx * _lerp(0.68, 1.14, u_persp)
            sag = dome_ry * 0.10 * (0.35 + 0.65 * u_persp)
            op = _lerp(0.32, 0.86, u_persp) * min(1.0, inten)
            floor_elems.append(
                f'<path d="M {cx - span_x:.2f} {ly - sag * 0.45:.2f} '
                f'Q {cx:.2f} {ly + sag:.2f} {cx + span_x:.2f} {ly - sag * 0.45:.2f}" '
                f'fill="none" stroke="{th["grid_line"]}" stroke-width="{_lerp(0.9, 1.8, u_persp):.2f}" opacity="{op:.2f}"/>'
            )
        ray_n = 11
        for col_i in range(ray_n):
            frac = (col_i / float(ray_n - 1)) * 2.0 - 1.0
            bx = cx + frac * dome_rx * 1.32
            by = floor_bot_y + dome_ry * 0.06
            ctrl_x = _lerp(vp_x, bx, 0.52) + frac * dome_rx * 0.14
            ctrl_y = _lerp(vp_y, by, 0.46) + abs(frac) * dome_ry * 0.06
            op = _lerp(0.64, 0.24, abs(frac)) * min(1.0, inten)
            floor_elems.append(
                f'<path d="M {vp_x + frac * dome_rx * 0.16:.2f} {horizon_y:.2f} '
                f'Q {ctrl_x:.2f} {ctrl_y:.2f} {bx:.2f} {by:.2f}" '
                f'fill="none" stroke="{th["grid_glow"]}" stroke-width="1.25" opacity="{op:.2f}"/>'
            )
        floor_seal_y = cy + dome_ry * 0.56
        seal_rx = dome_rx * 0.54
        seal_ry = seal_rx * g_squash
        seal_d = _wobble_ellipse_path(cx, floor_seal_y, seal_rx, seal_ry, segments=32, amp=1.6, phase=t_val * 5.0)
        floor_elems.append(
            f'<path d="{seal_d}" fill="none" stroke="{th["yantra_main"]}" stroke-width="2.0" '
            f'stroke-dasharray="12 5" opacity="0.72"/>'
        )

    # 3. Floating gilded constellation filaments in the upper dome hemisphere
    const_elems: List[str] = []
    # Deterministic constellation clusters (left arc & right arc)
    clusters = (
        ((-0.68, -0.44), (-0.46, -0.62), (-0.22, -0.54), (-0.34, -0.28)),
        ((0.20, -0.58), (0.48, -0.64), (0.70, -0.38), (0.42, -0.26)),
        ((-0.58, 0.08), (-0.76, -0.16), (-0.42, -0.10)),
        ((0.56, 0.06), (0.76, -0.14), (0.44, -0.06)),
    )
    for c_idx, pts_rel in enumerate(clusters):
        drift_x = math.sin(t_val * math.tau + c_idx * 1.7) * (dome_rx * 0.025)
        drift_y = math.cos(t_val * math.tau + c_idx * 1.3) * (dome_ry * 0.025)
        abs_pts: List[Tuple[float, float]] = []
        for rx_f, ry_f in pts_rel:
            px_c = cx + rx_f * dome_rx + drift_x
            py_c = cy + ry_f * dome_ry + drift_y
            if face_safe and clearance > 0.0:
                dx_c = (px_c - cx) / max(1.0, clear_rx * 1.12)
                dy_c = (py_c - cy) / max(1.0, clear_ry * 1.12)
                d_norm = math.hypot(dx_c, dy_c)
                if d_norm < 1.0:
                    sc_push = 1.06 / max(0.15, d_norm)
                    px_c = cx + (px_c - cx) * sc_push
                    py_c = cy + (py_c - cy) * sc_push
            abs_pts.append((px_c, py_c))
        # Curved gilded filaments connecting adjacent stars
        for j in range(len(abs_pts) - 1):
            x0_c, y0_c = abs_pts[j]
            x1_c, y1_c = abs_pts[j + 1]
            mx_c = 0.5 * (x0_c + x1_c) + (y0_c - y1_c) * 0.08
            my_c = 0.5 * (y0_c + y1_c) + (x1_c - x0_c) * 0.08
            const_elems.append(
                f'<path d="M {x0_c:.2f} {y0_c:.2f} Q {mx_c:.2f} {my_c:.2f} {x1_c:.2f} {y1_c:.2f}" '
                f'fill="none" stroke="{th["constellation"]}" stroke-width="1.25" '
                f'stroke-dasharray="6 3" opacity="0.86"/>'
            )
        # Star nodes at constellation vertices (v60 12 Hz on-twos organic star boil)
        for j, (sx_c, sy_c) in enumerate(abs_pts):
            tw = 0.55 + 0.45 * math.sin(boil_t * 6.0 * math.pi + c_idx * 2.1 + j * 1.4)
            sz = _lerp(3.4, 6.4, _hash01(c_idx * 7 + j, 961)) * tw
            bx_c = sx_c + _boil_12hz_jitter(c_idx * 5 + j, boil_step, 963, 1.1)
            by_c = sy_c + _boil_12hz_jitter(c_idx * 5 + j + 11, boil_step, 967, 1.1)
            sp_d = _sparkle_star_path(bx_c, by_c, sz, sz * 0.32, rot_deg=boil_step * 6.0 + j * 18.0)
            const_elems.append(
                f'<path d="{sp_d}" fill="{th["star"]}" stroke="{th["constellation"]}" '
                f'stroke-width="0.7" opacity="{0.65 + 0.30 * tw:.2f}"/>'
            )

    # 4. Concentric rotating Sanskrit / Yantra lotus rings (v65 face-safe Shatkona pocket clipping)
    yantra_r = r_nom * max(0.72, clearance + 0.30) * expand_env if face_safe else (r_nom * 0.72 * expand_env)
    yantra_rot_cw = (t_val * 60.0) % 360.0
    yantra_rot_ccw = (-t_val * 45.0) % 360.0
    if face_safe and clearance > 0.0:
        tri_up_d, tri_dn_d = _yantra_star_face_safe_paths(
            cx, cy, yantra_r * 0.88, rot_deg=yantra_rot_cw, r_clear=r_clear * 1.05
        )
        tri_up_in, tri_dn_in = "", ""
    else:
        tri_up_d, tri_dn_d = _yantra_star_paths(cx, cy, yantra_r * 0.84, rot_deg=yantra_rot_cw)
        tri_up_in, tri_dn_in = _yantra_star_paths(cx, cy, yantra_r * 0.56, rot_deg=yantra_rot_ccw + 30.0)

    # Outer scalloped lotus petal wreath
    lotus_elems: List[str] = []
    petal_n = 16
    p_len = yantra_r * 0.24
    p_hw = yantra_r * 0.088
    p_path = _lotus_petal_path(p_len, p_hw)
    for i in range(petal_n):
        ang = yantra_rot_ccw + i * (360.0 / petal_n)
        px, py = _polar(cx, cy, yantra_r * 0.90, ang)
        lotus_elems.append(
            f'<g transform="translate({px:.2f},{py:.2f}) rotate({ang + 90.0:.2f})">'
            f'<path d="{p_path}" fill="{th["petal_fill"]}" stroke="{th["dome_ink"]}" '
            f'stroke-width="1.15" opacity="0.62"/>'
            f'<line x1="0" y1="{-p_len * 0.18:.2f}" x2="0" y2="{-p_len * 0.72:.2f}" '
            f'stroke="{th["petal_tip"]}" stroke-width="0.95" opacity="0.72"/>'
            f"</g>"
        )

    # Rotating Sanskrit / mantra glyph ring along the mandala track
    glyph_elems: List[str] = []
    glyph_count = 12
    glyph_r = yantra_r * 1.06
    glyph_sz = _clamp(r_nom * 0.068, 7.5, 16.0)
    for i in range(glyph_count):
        ang = yantra_rot_cw * 0.75 + i * (360.0 / glyph_count)
        gx, gy = _polar(cx, cy, glyph_r, ang)
        glyph_elems.append(
            _sanskrit_mantra_glyph(
                gx, gy, glyph_sz, variant=i, rot_deg=ang + 90.0,
                stroke_col=th["glyph"], ink_col=th["dome_ink"], opacity=0.86
            )
        )

    yantra_ring_outer = _wobble_ellipse_path(cx, cy, glyph_r * 1.10, glyph_r * 1.10, segments=44, amp=1.8, phase=t_val * 6.0)
    yantra_ring_inner = _wobble_ellipse_path(cx, cy, glyph_r * 0.90, glyph_r * 0.90, segments=40, amp=1.5, phase=-t_val * 6.0)

    # v53/v65 Painterly warm indigo-plum / antique-gold / saffron / warm-ivory nebula cloud curls inside dome
    dome_nebula = _painterly_nebula_curls(
        cx, cy, dome_rx * 0.96, dome_ry * 0.96, t_val=t_val,
        seed_base=953, count=7, inner_frac=max(0.58, clearance + 0.16) if face_safe else 0.44, outer_frac=0.95,
        plum_col=NEBULA_PLUM, gold_col=GOLD_ANTIQUE_RICH,
        saffron_col=SAFFRON_RICH, ivory_col=PARCHMENT_IVORY, opacity_scale=0.95 * min(1.0, inten),
    )
    # v53/v65 Deeper concentric Sanskrit-inspired golden yantra geometry (face-safe outer band)
    dome_yantra = _concentric_yantra_geometry(
        cx, cy, r_outer=yantra_r * 1.24, t_val=t_val,
        x_scale=1.0, y_squash=1.0,
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=max(0.60, clearance + 0.16) if face_safe else 0.46, include_bhupura=True, opacity_scale=0.90 * min(1.0, inten),
    )
    # v60/v65 Track B outer cosmic crescent arcs, tapered sepia-ink brushwork rims & 12 Hz constellation motes
    dome_crescents = _cosmic_crescent_arcs_and_motes(
        cx, cy, dome_rx * 0.98, dome_ry * 0.98, t_val=t_val,
        seed_base=1410, inner_safe_frac=max(0.64, clearance + 0.18) if face_safe else 0.56, outer_frac=1.06,
        arc_count=4, mote_count=12, opacity_scale=0.94 * min(1.0, inten),
    )

    # Organic warm-ink crackle filaments hugging the dome boundary rim
    rim_filaments: List[str] = []
    for i in range(8):
        ang_start = i * 45.0 + t_val * 24.0
        x0_f, y0_f = _polar(cx, cy, dome_rx * 0.96, ang_start)
        y0_f = cy + (y0_f - cy) * (dome_ry / max(1.0, dome_rx))
        x1_f, y1_f = _polar(cx, cy, dome_rx * 0.96, ang_start + 26.0)
        y1_f = cy + (y1_f - cy) * (dome_ry / max(1.0, dome_rx))
        arc_d = _jagged_arc_path(x0_f, y0_f, x1_f, y1_f, steps=5, jitter=dome_rx * 0.045, seed=970 + i * 5, phase=t_val * 10.0 + i)
        rim_filaments.append(
            f'<path d="{arc_d}" fill="none" stroke="{th["dome_rim"]}" stroke-width="1.8" '
            f'stroke-linecap="round" opacity="0.68"/>'
        )

    grain = _crayon_stipple_dots(
        cx, cy, dome_rx * 0.92, dome_ry * 0.92, count=26, color=th["constellation"], seed=991, opacity=0.32,
        min_frac=min(0.85, clearance * 1.08) if face_safe else 0.0,
    )
    pocket_elems = (
        _face_safe_pocket_overlay(
            cx, cy, clear_rx, clear_ry,
            grad_id=f"{p}_pocket_grad", boil_step=boil_step, seed=997,
            rim_col=PARCHMENT_IVORY, sepia_col=INK_SEPIA, gold_col=GOLD_ANTIQUE_RICH,
        )
        if face_safe and clearance > 0.0
        else []
    )
    inner_tri_elems = (
        [
            f'      <path d="{tri_up_in}" fill="none" stroke="{GOLD_ANTIQUE_RICH}" stroke-width="0.85" stroke-dasharray="10 10" opacity="0.16"/>',
            f'      <path d="{tri_dn_in}" fill="none" stroke="{SAFFRON_RICH}" stroke-width="0.85" stroke-dasharray="10 10" opacity="0.16"/>',
        ]
        if tri_up_in and tri_dn_in
        else []
    )

    # v82 Texture, sepia-ink filigree & restraint layer (dry-brush star stipples, tapered filaments & soft depth rim)
    dom_v78_tex = (
        _dry_brush_star_stipples(
            cx, cy, dome_rx * 0.98, dome_ry * 0.98,
            t_val=t_val, seed_base=1550, count=18,
            min_frac=max(0.60, clearance + 0.16) if face_safe else 0.48, max_frac=1.06, opacity_scale=0.80 * min(1.0, inten),
        )
        + _tapered_celestial_filaments(
            cx, cy, dome_rx * 1.00, dome_rx * 1.00 * y_plane,
            t_val=t_val, seed_base=1650, count=5,
            min_frac=max(0.66, clearance + 0.18) if face_safe else 0.54, max_frac=1.05, opacity_scale=0.82 * min(1.0, inten),
        )
        + _sepia_ink_filigree_ring(
            cx, cy, dome_rx * 0.96, dome_rx * 0.96 * y_plane,
            t_val=t_val, seed_base=1850, scallop_count=20, opacity_scale=0.72 * min(1.0, inten),
        )
        + _soft_depth_rim_ellipse(
            cx, cy, dome_rx * 1.02, dome_rx * 1.02 * y_plane,
            t_val=t_val, seed_base=1750, opacity_scale=0.78 * min(1.0, inten),
        )
    )

    # Apply horizontal squash (3/4, side) OR aerial foreshortened perspective ellipse squash (40/60 deg)
    if is_aerial:
        yantra_transform = (
            f' transform="translate({cx:.2f},{cy:.2f}) scale({x_scale:.3f},{y_plane:.3f}) translate({-cx:.2f},{-cy:.2f})"'
        )
    elif x_scale < 0.99:
        yantra_transform = (
            f' transform="translate({cx:.2f},{cy:.2f}) scale({x_scale:.3f},1.0) translate({-cx:.2f},{-cy:.2f})"'
        )
    else:
        yantra_transform = "" 

    parts = [
        f'<g id="{p}_root">',
        "  <defs>",
        f'    <clipPath id="{p}_dome_clip">',
        f'      <path d="{dome_d}"/>',
        "    </clipPath>",
        # v60 Face-safe inner radial falloff inside domain dome (crisp ultra-low inner alpha behind face/crown)
        f'    <radialGradient id="{p}_atmo_grad" cx="50%" cy="48%" r="54%">',
        f'      <stop offset="0%" stop-color="{INDIGO_SLATE}" stop-opacity="0.03"/>',
        f'      <stop offset="36%" stop-color="{NEBULA_PLUM}" stop-opacity="0.08"/>',
        f'      <stop offset="62%" stop-color="{th["atmo_mid"]}" stop-opacity="0.30"/>',
        f'      <stop offset="84%" stop-color="{INDIGO_SLATE}" stop-opacity="0.56"/>',
        f'      <stop offset="100%" stop-color="{th["dome_fill"]}" stop-opacity="0.78"/>',
        "    </radialGradient>",
        *_silhouette_safe_radial_grad(
            f"{p}_outer_shift", amber_col=GOLD_ANTIQUE_RICH, vermilion_col=SAFFRON_RICH,
            indigo_col=INDIGO_SLATE, core_col=CREAM_CORE, core_opacity=0.04, bloom_opacity=0.38
        ),
        *_face_safe_radial_falloff_grad(f"{p}_safe_center", slate_col=INDIGO_SLATE, plum_col=NEBULA_PLUM, inner_alpha=0.04, mid_alpha=0.12),
        *_face_safe_pocket_grad(f"{p}_pocket_grad", ivory_col=PARCHMENT_IVORY, gold_col=GOLD_LIGHT, slate_col=INDIGO_SLATE),
        "  </defs>",
        # Warm-amber / saffron / warm indigo-plum atmospheric shift outside the dome
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{dome_rx * 1.18:.2f}" ry="{dome_ry * 1.16:.2f}" fill="url(#{p}_outer_shift)"/>',
        # Expanding warm-ink boundary dome body
        f'  <path d="{dome_d}" fill="url(#{p}_atmo_grad)"/>',
        # Clipped interior: v53 painterly nebula curls + perspective floor-grid warp + constellations + golden yantra
        f'  <g clip-path="url(#{p}_dome_clip)">',
        "    " + "\n    ".join(dome_nebula),
        "    " + "\n    ".join(floor_elems),
        "    " + "\n    ".join(const_elems),
        f'    <g{yantra_transform}>',
        "      " + "\n      ".join(dome_yantra),
        "      " + "\n      ".join(lotus_elems),
        # Outer Shatkona with warm-sepia calligraphic ink depth; inner triangles ultra-soft for silhouette safety
        f'      <path d="{tri_up_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="3.2" stroke-linejoin="round" opacity="0.48"/>',
        f'      <path d="{tri_up_d}" fill="none" stroke="{GOLD_ANTIQUE_RICH}" stroke-width="1.65" opacity="0.74"/>',
        f'      <path d="{tri_dn_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="3.2" stroke-linejoin="round" opacity="0.48"/>',
        f'      <path d="{tri_dn_d}" fill="none" stroke="{SAFFRON_RICH}" stroke-width="1.65" opacity="0.72"/>',
        *inner_tri_elems,
        f'      <path d="{yantra_ring_outer}" fill="none" stroke="{INK_SEPIA}" stroke-width="4.0" stroke-dasharray="28 7 12 6" stroke-linecap="round" opacity="0.66"/>',
        f'      <path d="{yantra_ring_outer}" fill="none" stroke="{th["yantra_main"]}" stroke-width="1.9" opacity="0.88"/>',
        f'      <path d="{yantra_ring_inner}" fill="none" stroke="{th["constellation"]}" stroke-width="1.3" stroke-dasharray="10 6" opacity="0.72"/>',
        "      " + "\n      ".join(glyph_elems),
        "    </g>",
        # v65 Face-safe luminous center pocket cushion & framing calligraphic rim
        f'    <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{max(dome_rx * 0.48, clear_rx * 1.12):.2f}" ry="{max(dome_ry * 0.50, clear_ry * 1.12):.2f}" fill="url(#{p}_safe_center)"/>',
        "    " + "\n    ".join(pocket_elems),
        "    " + "\n    ".join(grain),
        "  </g>",
        # v60/v78 Outer cosmic crescent arcs, tapered filaments, dry-brush star stipples & soft depth rim
        "  " + "\n  ".join(dome_crescents),
        "  " + "\n  ".join(dom_v78_tex),
        # Multi-tier indigo-slate -> vermilion -> warm-sepia calligraphic dome boundary (v82 restrained dry-brush polish)
        f'  <path d="{dome_d}" fill="none" stroke="{INDIGO_SLATE}" stroke-width="8.2" opacity="0.28"/>',
        f'  <path d="{dome_d}" fill="none" stroke="{th["atmo_mid"]}" stroke-width="5.2" opacity="0.30"/>',
        f'  <path d="{dome_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="3.8" stroke-linejoin="round" opacity="0.78"/>',
        f'  <path d="{dome_d}" fill="none" stroke="{th["dome_ink"]}" stroke-width="2.1" stroke-dasharray="34 9 14 8" stroke-linecap="round" opacity="0.70"/>',
        f'  <path d="{dome_d}" fill="none" stroke="{th["dome_rim"]}" stroke-width="1.85" stroke-dasharray="32 10 14 8" opacity="0.86"/>',
        "  " + "\n  ".join(rim_filaments),
        "  " + "\n  ".join(boundary_ripples),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 10. EFFECT 7: DRAGON BALL / JUJUTSU KAISEN AURA PRESSURE WAVE
# ---------------------------------------------------------------------------

def aura_pressure_wave(
    cx: float = 540.0,
    cy: float = 540.0,
    t: float = 0.5,
    radius: float = 180.0,
    tone: str = "saffron_gold",
    view: str = "front",
    intensity: float = 1.0,
    uid: str = "aura",
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Dragon Ball / Jujutsu Kaisen-inspired Aura Pressure Wave FX (Kit v44.0.0).

    Renders surging warm-crayon mythological ki / tapas pressure waves across
    ``front``, ``3/4``, and ``side`` views:
      - Rising flame-tongue silhouettes (3-tier warm luminosity)
      - Ground-pebble levitation motes with kinetic lift streaks
      - Concentric heat-distortion shimmer rings
      - Directional wind-shear streaks
    """
    uid = _w3_uid(uid, "aura")
    p = _sanitize_uid(uid, "aura")
    st = AURA_PRESSURE_TONES.get(tone, AURA_PRESSURE_TONES["saffron_gold"])

    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t) % 1.0
    r_nom = max(40.0, _finite(radius, 180.0))
    inten = _clamp(intensity, 0.25, 1.5)
    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    g_squash = proj["ground_squash"]
    y_plane = proj["plane_y_scale"]
    elev_scale = proj["elev_scale"]
    ground_y = (cy + r_nom * 0.24 * proj["cos_p"]) if is_aerial else (cy + r_nom * 0.78 * elev_scale)

    apw_back, apw_front = _build_aura_pressure_layers(
        cx=cx,
        cy=cy,
        ground_y=ground_y,
        t_val=t_val,
        r_nom=r_nom,
        tone=tone,
        view=view,
        intensity=inten * 0.88,
        seed_base=1100,
        face_clearance_ratio=0.40,
        camera_pitch_deg=camera_pitch_deg,
    )
    aura_v78_tex = (
        _dry_brush_star_stipples(
            cx, ground_y, r_nom * 1.12 * x_scale, r_nom * 1.12 * x_scale * g_squash,
            t_val=t_val, seed_base=1560, count=16, min_frac=0.58, max_frac=1.08, opacity_scale=0.82 * min(1.0, inten),
        )
        + _tapered_celestial_filaments(
            cx, ground_y, r_nom * 1.08 * x_scale, r_nom * 1.08 * x_scale * g_squash,
            t_val=t_val, seed_base=1660, count=4, min_frac=0.64, max_frac=1.06, opacity_scale=0.82 * min(1.0, inten),
        )
        + _soft_depth_rim_ellipse(
            cx, ground_y, r_nom * 1.14 * x_scale, r_nom * 1.14 * x_scale * g_squash,
            t_val=t_val, seed_base=1760, opacity_scale=0.84 * min(1.0, inten),
        )
    )
    grain = _crayon_stipple_dots(
        cx, cy, r_nom * 0.92 * x_scale, r_nom * 0.92 * y_plane, count=20, color=st["inner"], seed=1187, opacity=0.36, min_frac=0.52
    )

    parts = [
        f'<g id="{p}_root">',
        "  <defs>",
        # v82 Face- & armour-safe hollow radial aura glow (crisp low center opacity, warm outer bloom)
        f'    <radialGradient id="{p}_aura_core" cx="50%" cy="54%" r="52%">',
        f'      <stop offset="0%" stop-color="{st["core"]}" stop-opacity="0.06"/>',
        f'      <stop offset="36%" stop-color="{st["inner"]}" stop-opacity="0.12"/>',
        f'      <stop offset="64%" stop-color="{st["mid"]}" stop-opacity="0.32"/>',
        f'      <stop offset="86%" stop-color="{st["outer"]}" stop-opacity="0.16"/>',
        f'      <stop offset="100%" stop-color="{st["rim"]}" stop-opacity="0.0"/>',
        "    </radialGradient>",
        "  </defs>",
        # Ground pressure glow disc & vertical core wash
        f'  <ellipse cx="{cx:.2f}" cy="{ground_y:.2f}" rx="{r_nom * 1.15 * x_scale:.2f}" ry="{r_nom * 1.15 * x_scale * g_squash:.2f}" fill="url(#{p}_aura_core)"/>',
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{r_nom * 1.06 * x_scale:.2f}" ry="{r_nom * 1.08 * y_plane:.2f}" fill="url(#{p}_aura_core)"/>',
        "  " + "\n  ".join(aura_v78_tex),
        "  " + "\n  ".join(apw_back),
        "  " + "\n  ".join(grain),
        "  " + "\n  ".join(apw_front),
        "</g>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 11. COSMIC VISHWAROOPA RINGS (UPGRADED WITH DOMAIN EXPANSION FIELD)
# ---------------------------------------------------------------------------

def cosmic_vishwaroopa_rings(
    cx: float,
    cy: float,
    t: float = 0.5,
    radius: float = 220.0,
    rings: int = 3,
    uid: str = "vish",
    domain_field: bool = True,
    domain_theme: str = "brahmanda_amber",
    view: str = "front",
    face_safe: bool = True,
    face_clearance_ratio: float = 0.42,
    camera_pitch_deg: Optional[float] = None,
) -> str:
    """Concentric counter-rotating warm antique-gold planetary/nakshatra rings (v44 upgraded).

    Creates a grand cosmic Vishwaroopa halo behind a deity form or sacred
    shrine, upgraded with a Jujutsu Kaisen-inspired mythic domain expansion
    field (warm-ink boundary dome, rotating Sanskrit/yantra lotus rings,
    floating gilded constellation filaments, perspective floor-grid warp, and
    warm-amber/vermilion/plum atmospheric shift) plus orbiting sun, moon,
    and lotus nodes.
    """
    uid = _w3_uid(uid, "vish")
    p = _sanitize_uid(uid, "vish")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    t_val = _finite_t(t) % 1.0
    r_max = max(60.0, _finite(radius, 220.0))
    n_rings = int(_clamp(rings, 1, 6))
    breath = 1.0 + 0.025 * math.sin(t_val * 2.0 * math.pi)
    clearance = _resolve_face_clearance(face_safe, face_clearance_ratio, 0.42)

    # Optional Jujutsu Kaisen-inspired mythic domain expansion backdrop
    domain_layer = ""
    if domain_field:
        domain_layer = domain_expansion(
            cx=cx,
            cy=cy,
            t=t_val,
            radius=r_max * 1.04,
            theme=domain_theme,
            view=view,
            intensity=0.76,
            uid=f"{p}_dom",
            face_safe=face_safe,
            face_clearance_ratio=face_clearance_ratio,
            camera_pitch_deg=camera_pitch_deg,
        )

    proj = _resolve_aerial_projection(view, camera_pitch_deg)
    is_aerial = proj["is_aerial"] > 0.5
    x_scale = proj["x_scale"]
    y_plane = proj["plane_y_scale"]
    cam_v = _make_pitch_camera(cx, cy, proj["pitch_deg"]) if is_aerial else None
    if is_aerial:
        vish_view_transform = ""
    elif x_scale < 0.99:
        vish_view_transform = (
            f' transform="translate({cx:.2f},{cy:.2f}) scale({x_scale:.3f},1.0) translate({-cx:.2f},{-cy:.2f})"'
        )
    else:
        vish_view_transform = ""

    # v53/v65/v78 Painterly nebula cloud curls orbiting the Vishwaroopa halo (aerial-foreshortened)
    vish_nebula = _painterly_nebula_curls(
        cx, cy, r_max * 1.12 * x_scale, r_max * 1.12 * y_plane, t_val=t_val,
        seed_base=881, count=6, inner_frac=max(0.60, clearance + 0.16) if face_safe else 0.44, outer_frac=0.98,
        plum_col=NEBULA_PLUM, gold_col=GOLD_ANTIQUE_RICH,
        saffron_col=SAFFRON_RICH, ivory_col=PARCHMENT_IVORY, opacity_scale=0.88,
    )
    boil_step = _boil_12hz_step(t_val, steps_per_cycle=36)
    boil_t = boil_step / 36.0
    # v53/v65/v78 Deeper concentric Sanskrit-inspired golden yantra ring crown (aerial-foreshortened)
    vish_yantra = _concentric_yantra_geometry(
        cx, cy, r_outer=r_max * 1.06, t_val=-t_val,
        x_scale=1.0, y_squash=y_plane,
        gold_col=GOLD_ANTIQUE_RICH, saffron_col=SAFFRON_RICH,
        ivory_col=PARCHMENT_IVORY, ink_col=INK_SEPIA,
        outer_safe_frac=max(0.62, clearance + 0.16) if face_safe else 0.48, include_bhupura=not domain_field, opacity_scale=0.84,
    )
    # v60/v65/v78 Track B outer cosmic crescent arcs, tapered sepia-ink brushwork rims & 12 Hz constellation motes
    vish_crescents = _cosmic_crescent_arcs_and_motes(
        cx, cy, r_max * 1.14 * x_scale, r_max * 1.14 * y_plane, t_val=t_val,
        seed_base=1460, inner_safe_frac=max(0.66, clearance + 0.18) if face_safe else 0.56, outer_frac=1.08,
        arc_count=4, mote_count=14, opacity_scale=0.92,
    )
    vish_v78_tex = (
        _dry_brush_star_stipples(
            cx, cy, r_max * 1.14 * x_scale, r_max * 1.14 * y_plane,
            t_val=t_val, seed_base=1570, count=20,
            min_frac=max(0.62, clearance + 0.16) if face_safe else 0.46, max_frac=1.08, opacity_scale=0.82,
        )
        + _tapered_celestial_filaments(
            cx, cy, r_max * 1.10 * x_scale, r_max * 1.10 * y_plane,
            t_val=t_val, seed_base=1670, count=5,
            min_frac=max(0.68, clearance + 0.18) if face_safe else 0.54, max_frac=1.06, opacity_scale=0.84,
        )
        + _sepia_ink_filigree_ring(
            cx, cy, r_max * 1.06 * x_scale, r_max * 1.06 * y_plane,
            t_val=t_val, seed_base=1870, scallop_count=24, opacity_scale=0.86,
        )
        + _soft_depth_rim_ellipse(
            cx, cy, r_max * 1.16 * x_scale, r_max * 1.16 * y_plane,
            t_val=t_val, seed_base=1770, opacity_scale=0.82,
        )
    )

    # Face-safe radiant golden-amber & saffron rays starting cleanly outside deity face/crown pocket
    rays: List[str] = []
    ray_count = 16
    ray_rot = (t_val * 45.0) % 45.0
    ray_in_frac = max(0.60, clearance + 0.14) if face_safe else 0.36
    for i in range(ray_count):
        ang = ray_rot + i * (360.0 / ray_count)
        r_in = r_max * ray_in_frac
        r_out = r_max * (1.14 if (i % 2 == 0) else 0.96) * breath
        hw_deg = 4.0 if (i % 2 == 0) else 2.6
        p0 = (cx + (r_in * math.cos(math.radians(ang - hw_deg))), cy + (r_in * math.sin(math.radians(ang - hw_deg))) * y_plane)
        p1 = (cx + (r_out * math.cos(math.radians(ang))), cy + (r_out * math.sin(math.radians(ang))) * y_plane)
        p2 = (cx + (r_in * math.cos(math.radians(ang + hw_deg))), cy + (r_in * math.sin(math.radians(ang + hw_deg))) * y_plane)
        ray_col = GOLD_LIGHT if (i % 2 == 0) else VERMILION
        rays.append(
            f'<path d="M {p0[0]:.2f} {p0[1]:.2f} L {p1[0]:.2f} {p1[1]:.2f} L {p2[0]:.2f} {p2[1]:.2f} Z" '
            f'fill="{ray_col}" opacity="{0.22 if (i % 2 == 0) else 0.14:.2f}"/>'
        )

    # Concentric counter-rotating antique-gold orbit rings + celestial nodes
    orbit_elems: List[str] = []
    node_r_base = _clamp(r_max * 0.048, 6.5, 13.5)

    min_ring_frac = max(0.64, clearance + 0.18) if face_safe else 0.46
    for idx in range(n_rings):
        frac = 1.0 if n_rings == 1 else (min_ring_frac + (1.0 - min_ring_frac) * (idx / float(n_rings - 1)))
        rr = r_max * frac * breath
        direction = 1.0 if (idx % 2 == 0) else -1.0
        speed_deg = (direction * 360.0 * t_val) % 360.0

        track_w = max(2.2, r_max * 0.016)
        if cam_v is not None:
            z_ring = ((idx - (n_rings - 1) * 0.5) / max(1.0, float(n_rings))) * (r_max * 0.34)
            rcx, rcy = cam_v.project(0.0, 0.0, z_ring)
            rr_x, rr_y = cam_v.ellipse_radii(rr, rr, z3=z_ring)
            in_rx, in_ry = cam_v.ellipse_radii(max(8.0, rr - track_w * 2.6), max(8.0, rr - track_w * 2.6), z3=z_ring)
            ang_off = speed_deg
            rot_wrap_open = "  <g>"
        else:
            rcx, rcy = cx, cy
            rr_x, rr_y = rr, rr
            in_rx, in_ry = rr - track_w * 2.6, rr - track_w * 2.6
            ang_off = 0.0
            rot_wrap_open = f'  <g transform="rotate({speed_deg:.2f} {cx:.2f} {cy:.2f})">'

        outer_d = _wobble_ellipse_path(rcx, rcy, rr_x, rr_y, segments=40, amp=1.6, phase=idx * 1.9 + (math.radians(ang_off) if cam_v is not None else 0.0))
        inner_d = _wobble_ellipse_path(
            rcx, rcy, in_rx, in_ry, segments=36, amp=1.3, phase=idx * 2.7 + 1.0 - (math.radians(ang_off) if cam_v is not None else 0.0)
        )

        # Nakshatra division ticks along the orbit track
        tick_count = 12 if idx == 0 else (18 if idx == 1 else 27)
        ticks: List[str] = []
        for k in range(tick_count):
            t_rad = math.radians(k * (360.0 / tick_count) + ang_off)
            x0_t, y0_t = rcx + in_rx * math.cos(t_rad), rcy + in_ry * math.sin(t_rad)
            x1_t, y1_t = rcx + rr_x * math.cos(t_rad), rcy + rr_y * math.sin(t_rad)
            ticks.append(
                f'<line x1="{x0_t:.2f}" y1="{y0_t:.2f}" x2="{x1_t:.2f}" y2="{y1_t:.2f}" '
                f'stroke="{GOLD_DEEP}" stroke-width="1.15" opacity="0.68"/>'
            )

        # Orbiting celestial nodes (sun, moon, lotus) placed symmetrically on each ring (upright in aerial!)
        nodes: List[str] = []
        nodes_per_ring = 3 if (idx % 2 == 0) else 4
        mid_rx = 0.5 * (rr_x + in_rx)
        mid_ry = 0.5 * (rr_y + in_ry)
        for m in range(nodes_per_ring):
            n_ang = m * (360.0 / nodes_per_ring) + idx * 35.0 + ang_off
            n_rad = math.radians(n_ang)
            nx, ny = rcx + mid_rx * math.cos(n_rad), rcy + mid_ry * math.sin(n_rad)
            node_kind = (idx + m) % 3
            if node_kind == 0:
                nodes.append(_draw_sun_node(nx, ny, node_r_base * 0.92, rot_deg=-speed_deg))
            elif node_kind == 1:
                nodes.append(_draw_moon_node(nx, ny, node_r_base * 0.90, rot_deg=n_ang + 30.0))
            else:
                nodes.append(_draw_lotus_node(nx, ny, node_r_base * 0.95, rot_deg=n_ang + 90.0))

        # Tiny nakshatra starlight dots between nodes
        stars: List[str] = []
        for m in range(nodes_per_ring * 2):
            s_rad = math.radians((m + 0.5) * (360.0 / (nodes_per_ring * 2)) + idx * 17.0 + ang_off)
            sx, sy = rcx + mid_rx * math.cos(s_rad), rcy + mid_ry * math.sin(s_rad)
            stars.append(
                f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="2.2" fill="{STARLIGHT}" '
                f'stroke="{GOLD_DEEP}" stroke-width="0.7" opacity="0.90"/>'
            )

        tier_glow = VERMILION if (idx % 2 == 1) else SAFFRON
        ring_filigree = (
            _sepia_ink_filigree_ring(
                rcx, rcy, rr_x, rr_y, t_val=t_val * direction,
                seed_base=1880 + idx * 17, scallop_count=16 + idx * 4, opacity_scale=0.66,
            )
            if idx == n_rings - 1
            else []
        )
        orbit_elems.append(
            rot_wrap_open +
            f'\n    <path d="{outer_d}" fill="none" stroke="{TWILIGHT_INDIGO}" stroke-width="{track_w + 5.2:.2f}" opacity="0.18"/>'
            f'\n    <path d="{outer_d}" fill="none" stroke="{tier_glow}" stroke-width="{track_w + 2.8:.2f}" opacity="0.26"/>'
            f'\n    <path d="{outer_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="{track_w + 1.8:.2f}" stroke-dasharray="28 8 12 7" stroke-linecap="round" opacity="0.76"/>'
            f'\n    <path d="{outer_d}" fill="none" stroke="{INK}" stroke-width="{track_w + 0.9:.2f}" opacity="0.48"/>'
            f'\n    <path d="{outer_d}" fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="{track_w:.2f}" opacity="0.92"/>'
            f'\n    <path d="{inner_d}" fill="none" stroke="{INK_SEPIA}" stroke-width="{max(1.4, track_w * 0.78):.2f}" stroke-dasharray="14 8" opacity="0.50"/>'
            f'\n    <path d="{inner_d}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{max(1.1, track_w * 0.52):.2f}" stroke-dasharray="10 6" opacity="0.84"/>'
            f"\n    " + "".join(ring_filigree)
            + "\n    " + "".join(ticks)
            + "\n    " + "".join(stars)
            + "\n    " + "".join(nodes)
            + "\n  </g>"
        )

    # Ambient cosmic nakshatra sparkles (v60 face-safe outer band >= 0.62 + 12 Hz on-twos star boil)
    sparkles: List[str] = []
    for i in range(16):
        ang = _hash01(i, 907) * 360.0 + math.sin(t_val * math.tau + i) * 10.0
        dist = r_max * _lerp(max(0.62, clearance + 0.16) if face_safe else 0.36, 1.18, _hash01(i + 5, 911))
        sx, sy = _polar(cx, cy, dist, ang)
        sx = cx + (sx - cx) * x_scale + _boil_12hz_jitter(i, boil_step, 913, 1.3)
        sy = cy + (sy - cy) * y_plane + _boil_12hz_jitter(i + 5, boil_step, 917, 1.3)
        tw = 0.5 + 0.5 * math.sin(boil_t * 6.0 * math.pi + i * 1.3)
        sz = _lerp(4.0, 8.0, _hash01(i + 9, 919)) * (0.65 + 0.45 * tw)
        sp_d = _sparkle_star_path(sx, sy, sz, sz * 0.30, rot_deg=boil_step * 6.0 + i * 22.0)
        sparkles.append(
            f'<path d="{sp_d}" fill="{STARLIGHT}" stroke="{GOLD_ANTIQUE}" '
            f'stroke-width="0.8" opacity="{_lerp(0.35, 0.92, tw):.2f}"/>'
        )

    grain = _crayon_stipple_dots(
        cx, cy, r_max * 1.05 * x_scale, r_max * 1.05 * y_plane, count=22, color=GOLD_LIGHT, seed=941, opacity=0.34,
        min_frac=min(0.85, clearance * 1.08) if face_safe else 0.0,
    )
    vish_pocket_ry_sc = max(0.76, y_plane) if is_aerial else 1.0
    pocket_elems = (
        _face_safe_pocket_overlay(
            cx, cy, r_max * clearance * x_scale, r_max * clearance * vish_pocket_ry_sc,
            grad_id=f"{p}_pocket_grad", boil_step=boil_step, seed=947,
            rim_col=PARCHMENT_IVORY, sepia_col=INK_SEPIA, gold_col=GOLD_ANTIQUE_RICH,
        )
        if face_safe and clearance > 0.0
        else []
    )

    parts = [
        f'<g id="{p}_root">',
        "  <defs>",
        *_silhouette_safe_radial_grad(
            f"{p}_saffron_halo", amber_col=GOLD_ANTIQUE_RICH, vermilion_col=SAFFRON_RICH,
            indigo_col=INDIGO_SLATE, core_col=CREAM_CORE, core_opacity=0.04, bloom_opacity=0.44
        ),
        *_face_safe_radial_falloff_grad(f"{p}_safe_center", slate_col=INDIGO_SLATE, plum_col=NEBULA_PLUM, inner_alpha=0.04, mid_alpha=0.12),
        *_face_safe_pocket_grad(f"{p}_pocket_grad", ivory_col=PARCHMENT_IVORY, gold_col=GOLD_LIGHT, slate_col=INDIGO_SLATE),
        "  </defs>",
        # Mythic Domain Expansion sphere behind the planetary rings
        domain_layer,
        # Face-safe multi-tier antique-gold / saffron / indigo-slate cosmic halo + nebula curls & crescent arcs
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{r_max * 1.18 * breath * x_scale:.2f}" ry="{r_max * 1.18 * breath * y_plane:.2f}" fill="url(#{p}_saffron_halo)"/>',
        "  " + "\n  ".join(vish_nebula),
        "  " + "\n  ".join(vish_crescents),
        "  " + "\n  ".join(vish_v78_tex),
        # View-foreshortened golden yantra crown, radiant rays & counter-rotating calligraphic orbit rings
        f'  <g{vish_view_transform}>',
        "    " + "\n    ".join(vish_yantra),
        "    " + "\n    ".join(rays),
        "\n".join(orbit_elems),
        "  </g>",
        # v65 Face-safe luminous center pocket cushion & framing calligraphic rim
        f'  <ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{r_max * max(0.48, clearance * 1.12) * x_scale:.2f}" ry="{r_max * max(0.50, clearance * 1.12) * vish_pocket_ry_sc:.2f}" fill="url(#{p}_safe_center)"/>',
        "  " + "\n  ".join(pocket_elems),
        # Starlight sparkles & warm crayon grain
        "  " + "\n  ".join(sparkles),
        "  " + "\n  ".join(grain),
        "</g>",
    ]
    return "\n".join(parts)


USAGE_NOTES = {
    "cosmic_divine_fx": {
        "when_to_use": (
            "Use cosmic Vishwaroopa mandalas, divine teleport pillars, celestial boon rings, "
            "Astra beam clashes, and Asura Maya mist for divine manifestations, boons, "
            "cosmic revelations, and epic Astra invocations. Upgraded in v51 with hand-drawn "
            "warm-sepia calligraphic ink contour strokes, multi-tier golden-amber/vermilion/indigo "
            "luminance layering, and silhouette-safe inner radial falloff so deities centered "
            "inside rings, pillars, domains, or Maya mist remain crystal clear across front, 3/4, and side views."
        ),
        "avoid_when": "Avoid heavy cosmic rings during grounded mortal dialogue or stealthy forest scenes.",
        "v51_upgrades": [
            "hand-drawn warm-sepia (#3b2618) calligraphic ink contour strokes",
            "multi-tier golden-amber, vermilion, and twilight-indigo luminance layering",
            "silhouette-safe inner radial/corridor falloff preserving central deity clarity",
            "front / 3/4 / side view-aware foreshortening across all cosmic FX",
        ],
        "v53_upgrades": [
            "deeper concentric Sanskrit-inspired golden yantra geometry (Bhupura 4-gated cardinal brackets, Sri-Yantra outer chevron crown, radial nakshatra spokes, and Bindu jewels) across all 6 cosmic FX",
            "painterly warm-crayon nebula cloud curls in warm indigo-plum (#2d2238), antique gold (#d49a38), saffron (#e89c30), and warm ivory (#faf2dc)",
            "strengthened silhouette-safe central radial/corridor falloff (0-38% calm pocket and outer-perimeter Maya mist routing) so fighters standing inside any cosmic domain remain 100% legible across front, 3/4, and side views",
        ],
        "v60_upgrades": [
            "Track B face-safe radial & corridor falloff across domain_expansion, cosmic_vishwaroopa_rings, divine_teleport_beam, astra_beam_clash, asura_maya_mist, and celestial_boon_rings (crisp low inner alpha 0.04-0.12 behind deity faces/crowns across front, 3/4, and side views)",
            "outer cosmic crescent arcs, mandala filigree, and constellation motes glowing warmly in indigo-slate (#32405a), antique gold (#d49a38), saffron (#e89c30), and parchment ivory (#faf2dc)",
            "tapered sepia-ink (#3b2618) calligraphic brushwork rims and quantized 12 Hz on-twos organic star boil with full NaN/Inf phase safety and zero duplicate SVG IDs",
        ],
        "v65_upgrades": [
            "optional face_safe=True and face_clearance_ratio=0.42 center pockets on domain_expansion, cosmic_vishwaroopa_rings, and celestial_boon_rings across front, 3/4, and side views — geometrically clipping Shatkona chords, pushing floor-grid/constellation/orbit/spoke/stipple layers outside the clearance pocket, and framing deity faces/crowns with a luminous parchment-gold rim",
            "quantized 12 Hz on-twos crayon boil and variable-weight warm-sepia (#3b2618) calligraphic ink tapers on astra_beam_clash, divine_teleport_beam, and asura_maya_mist",
            "100% backward compatible with G16/G17, full NaN/Inf safety, zero duplicate SVG IDs, and 10.00/10.0 strict warm-crayon palette hygiene",
        ],
        "v78_upgrades": [
            "native aerial high_angle_40 (40 deg) and birdseye_60 (60 deg) foreshortened perspective ellipse projection via birdseye_projection_core across domain_expansion, cosmic_vishwaroopa_rings, astra_beam_clash, asura_maya_mist, divine_teleport_beam, celestial_boon_rings, and aura_pressure_wave",
            "3D PitchCamera elevation parallax on Vishwaroopa orbit rings, domain floor grids, teleport entry apertures, Astra clash ground shock ellipses, and stacked Maya mist strata with upright orbiting celestial nodes",
            "richer warm-crayon cosmic texture & restraint: dry-brush warm-indigo/antique-gold star stipples, tapered celestial energy filaments, and soft depth rims framing fighters cleanly outside face-safe center pockets",
        ],
        "v82_upgrades": [
            "Track B native high_angle_40 & birdseye_60 aerial projection across all 7 cosmic FX with clean stdlib fallback math if birdseye_projection_core is absent",
            "ground-hugging aerial aura pressure waves, 360-deg foreshortened radial wind-shear streaks, perspective-foreshortened boon lotus petals, and multi-ring aerial Astra clash ground-shock + emitter recoil ellipses",
            "painterly warm-crayon polish & restraint: outer dry-brush tapering (_soft_depth_rim_ellipse), crisp sepia-ink filigree (_sepia_ink_filigree_ring) on Vishwaroopa/boon/domain/teleport rings, and face-/armour-safe hollow aura core gradients so ornate v80 armours and faces stay razor-sharp beneath cosmic FX",
        ],
        "narration_beats": ["divine_manifestation", "boon_granted", "astra_invocation", "beam_clash"],
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "recommended_sfx": ["astra_charge_hum", "shankha_conch_blow", "temple_bell_ghanta"],
    },
    "domain_expansion": {
        "when_to_use": (
            "Use domain_expansion() or cosmic_vishwaroopa_rings(domain_field=True) when a deity "
            "or mighty Asura manifests an encompassing mythic cosmic realm (Brahmanda, Rudra Tandava, "
            "Maya illusion sphere, or Vaikuntha lotus sanctuary) with expanding warm-ink boundary dome, "
            "rotating Sanskrit/yantra lotus rings, gilded constellations, and warped perspective floor grid."
        ),
        "avoid_when": "Avoid in tight close-up dialogue shots or mundane village interiors.",
        "themes": ["brahmanda_amber", "rudra_vermilion", "maya_plum", "vaikuntha_lotus"],
        "narration_beats": ["vishwaroopa_reveal", "cosmic_domain_open", "maya_realm_trap"],
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "recommended_sfx": ["shankha_conch_blow", "astra_charge_hum", "impact_thunder_thump"],
    },
    "aura_pressure_wave": {
        "when_to_use": (
            "Use aura_pressure_wave() (or pressure_waves=True on celestial_boon_rings, "
            "divine_teleport_beam, astra_beam_clash, and asura_maya_mist) for Dragon Ball / "
            "Jujutsu Kaisen-style power-ups, tapas surges, and overwhelming spiritual pressure "
            "with rising flame-tongue silhouettes, levitating ground pebbles, heat-distortion rings, "
            "and directional wind-shear streaks."
        ),
        "avoid_when": "Avoid during calm peaceful meditation or gentle lullaby beats.",
        "tones": ["saffron_gold", "rudra_vermilion", "asura_plum", "shiva_amber"],
        "narration_beats": ["power_up_surge", "wrath_awakening", "astra_charge", "ground_tremor"],
        "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
        "recommended_sfx": ["fire_whoosh_ignite", "astra_charge_hum", "impact_thunder_thump"],
    },
}
