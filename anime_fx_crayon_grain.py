"""anime_fx_crayon_grain.py — Authentic Ghibli / Shin-chan Hand-Drawn Paper Boil, Warm-Ink Halftone & Watercolor Wash FX.

Production SVG visual effects module for Kit v44.0.0 (upgraded from v17.0.0 Universal Crayon &
Shin-chan Grain FX Studio). All visual primitives emit self-contained SVG `<g>` fragments (with
scoped `<defs>` gradients and `<clipPath>` elements strictly prefixed with `uid`) using 100% native
warm-crayon pigments anchored on warm parchment, sepia (`#3a2418`), terracotta (`#b85638`), ochre,
saffron, vermilion, and deep indigo ink (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan).

Pure Python 3 standard library only (zero third-party dependencies, zero hardcoded workspace paths).

Public API:
  1. `crayon_paper_grain_overlay(w=1080, h=1920, t=0.0, intensity=0.22, tone="parchment", seed=5, uid="grn", boil_fps=8, vignette_strength=1.0) -> str`
     Rich handmade-paper & crayon-tooth grain overlay featuring cold-press rag-paper mottling,
     organic curved pulp fibers, dry-brush wax-crayon tooth ribs, multi-scale mineral speckles,
     soft warm-sepia edge vignetting, and authentic anime 2s/3s frame-stepped boil (`boil_fps=8`
     for 3s or `boil_fps=12` for 2s at 24fps) without obstructing characters or lower-third captions.
     Tones: `"parchment"`, `"dusk_sepia"`, `"golden_warmth"`, `"storybook_vellum"`, `"temple_incense"`.

  2. `crayon_hand_boil_aura(cx, cy, t=0.0, rx=95.0, ry=165.0, style="tremble_ink", uid="boil") -> str`
     Classic Shin-chan / hand-drawn wobbly double-stroke outline boil & emotional/energy tremble
     lines orbiting `(cx, cy)` with deterministic jagged hand-drawn jitter animated with `t`.
     Styles: `"tremble_ink"`, `"golden_boil"`, `"wrath_scribble"`.

  3. `crayon_chalk_dust_puff(cx, cy, t=0.5, scale=1.0, tone="parchment", uid="puff") -> str`
     Expressive 2.5D hand-drawn crayon-chalk smoke/dust puff clouds expanding outward with warm
     shaded undersides, ink-indigo outer strokes, and scattered chalk flecks.
     Tones: `"parchment"`, `"ochre"`, `"ash"`.

  4. `crayon_emote_pop(cx, cy, t=0.5, kind="sweat_drop", scale=1.0, uid="emo") -> str`
     Classic warm-crayon Shin-chan/anime emotional pop markers attachable near any character's
     head or quirky prop.
     Kinds: `"sweat_drop"`, `"anger_vein"`, `"shock_bolts"`, `"sparkle_chime"`,
            `"heart_bloom"`, `"dizzy_spiral"`.

  5. `crayon_scribble_cloud(cx, cy, t=0.5, scale=1.0, tone="plum_gloom", uid="cld") -> str`
     Expressive scribbled crayon storm-cloud (wobbly tangled crayon loops + tiny ochre lightning
     or gloom drops) hovering above a frustrated hero, scheming Asura, or cursed prop.
     Tones: `"plum_gloom"`, `"crimson_rage"`.

  6. `crayon_halftone_overlay(w=1080, h=1920, t=0.0, intensity=0.65, style="shock_corners", tone="warm_sepia_terracotta", seed=13, uid="htone", boil_fps=12) -> str`
     Warm-ink comic halftone corner-tone & screen-tone overlays for dramatic shock, clash, and
     revelation beats. Uses warm sepia (`#3a2418`) and terracotta (`#b85638`) angled dot-matrix
     halftones (never pure black) with radial dot-size falloff and 2s/3s hand-inked boil.
     Styles: `"shock_corners"`, `"diagonal_impact"`, `"top_dread_band"`, `"vignette_dots"`.
     Tones: `"warm_sepia_terracotta"`, `"indigo_ochre"`, `"crimson_ember"`.

  7. `crayon_watercolor_wash(w=1080, h=1920, t=0.0, intensity=0.55, mood="warm_dusk_gold", focus_x=0.5, focus_y=0.42, seed=29, uid="wcwash", boil_fps=8) -> str`
     Soft Ghibli-style radial watercolor atmosphere washes with wet-on-wet organic pigment blooms,
     delicate watercolor backrun pooling edges, and drifting warm dust/ember/pollen motes.
     Moods: `"warm_dusk_gold"`, `"saffron_temple_glow"`, `"crimson_battle_haze"`, `"twilight_incense"`.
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
from typing import Any, Callable, Dict, List, Tuple

__version__ = "44.0.0"

__all__ = [
    "GRAIN_TONES",
    "BOIL_STYLES",
    "PUFF_TONES",
    "EMOTE_KINDS",
    "SCRIBBLE_CLOUD_TONES",
    "HALFTONE_TONES",
    "HALFTONE_STYLES",
    "WATERCOLOR_MOODS",
    "CRAYON_GRAIN_FX",
    "USAGE_NOTES",
    "crayon_paper_grain_overlay",
    "crayon_hand_boil_aura",
    "crayon_chalk_dust_puff",
    "crayon_emote_pop",
    "crayon_scribble_cloud",
    "crayon_halftone_overlay",
    "crayon_watercolor_wash",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Constants (100% palette_audit strict-fx safe)
# ---------------------------------------------------------------------------

INK_INDIGO = "#2a1f45"       # Primary warm indigo crayon outline
INK_DEEP = "#1f1840"         # Deep figure outline ink
INK_PLUM = "#221638"         # Deep plum shadow ink
SEPIA_UMBER = "#2c1d12"      # Warm sepia-umber woodcut ink
WARM_SEPIA_INK = "#3a2418"   # Warm sepia halftone & storybook vignette ink
SEPIA_VIGNETTE = "#4a3020"   # Soft warm-sepia outer paper vignette
SCENERY_INK = "#7a4e2c"      # Warm earthy sepia linework
PLUM_SHADOW = "#5d4466"      # Cool-warm cast shadow
BARK_UMBER = "#8a5a2c"       # Warm bark / paper fiber umber

PARCHMENT = "#f4ead6"        # Primary warm storybook paper
AGED_PARCHMENT = "#efe2c6"   # Secondary parchment ground
PAPER_DECKLE = "#d9c298"     # Warm handmade rag-paper deckle tone
IVORY_HI = "#faf2dc"         # Soft ivory highlight
BUTTER_CREAM = "#fff8dc"     # Warm specular highlight
GOLD_GLINT = "#fff3c0"       # Bright warm gold glint
FIBER_OCHRE = "#b49054"      # Parchment fiber grain
VELLUM_EDGE = "#c8a666"      # Warm vellum edge warmth
SANDSTONE = "#c9b492"        # Warm sandstone / dust midtone

TEMPLE_GOLD = "#e0b44a"      # Temple brass / gold midtone
BRIGHT_GOLD = "#e8c05c"      # Sunlit gold highlight
OCHRE_MIST = "#e6c782"       # Soft dusk gold watercolor mist
AMBER_GLOW = "#eba944"       # Soft temple amber glow wash
FOLK_OCHRE = "#c8962c"       # Folk ochre midtone
DEEP_GOLD = "#9c6b1c"        # Deep shaded gold
SAFFRON_WARM = "#e8a13a"     # Warm saffron
BRONZE_WARM = "#b9823c"      # Warm bronze shade
SIENNA_WASH = "#c46b3b"      # Warm burnt-sienna watercolor mid-wash

VERMILION = "#e8372f"        # Bright vermilion / sindoor
TERRACOTTA = "#c94236"       # Terracotta vermilion
TERRACOTTA_INK = "#b85638"   # Warm terracotta halftone & wash ink
ROSE_HAZE = "#b8434a"        # Muted crimson-rose battle haze
CRIMSON_RAGE = "#a32934"     # Wrath crimson
CRIMSON_WASH = "#8c2630"     # Deep crimson watercolor wash
CRIMSON_DEEP = "#661922"     # Deep crimson shadow
KUMKUM_RED = "#8e2a22"       # Deep folk kumkum red
EMBER_ORANGE = "#d95c26"     # Warm ember vermilion

LOTUS_ROSE = "#d1446a"       # Muted lotus rose
LOTUS_MID = "#e27a92"        # Soft rose midtone
LOTUS_BLUSH = "#ffd6e8"      # Soft petal blush highlight

SLATE_TEAL = "#5b858c"       # Warm muted-slate-teal (sweat/gloom drop)
SLATE_TEAL_SH = "#3e636b"    # Shaded muted-slate-teal
SLATE_TEAL_HI = "#8eb0b5"    # Soft muted-slate-teal light
IRON_DUSK = "#8f9ab0"        # Muted dusk ash-slate
SUTALA_PLUM = "#644474"      # Dusk plum midtone
SUTALA_INDIGO = "#3b2a5a"    # Dusk indigo shadow
CELESTIAL_LILAC = "#b88cc8"  # Soft twilight lavender accent


# ---------------------------------------------------------------------------
# Tone, Style & Mood Registries
# ---------------------------------------------------------------------------

GRAIN_TONES: Dict[str, Dict[str, str]] = {
    "parchment": {
        "edge_outer": SEPIA_VIGNETTE,
        "edge_mid": VELLUM_EDGE,
        "vignette_deep": WARM_SEPIA_INK,
        "mottle_warm": PAPER_DECKLE,
        "mottle_cool": FIBER_OCHRE,
        "speck_dark": WARM_SEPIA_INK,
        "speck_mid": FIBER_OCHRE,
        "speck_light": IVORY_HI,
        "hatch_primary": BARK_UMBER,
        "hatch_secondary": VELLUM_EDGE,
        "fiber": SCENERY_INK,
        "fiber_light": PAPER_DECKLE,
        "deckle": SCENERY_INK,
    },
    "dusk_sepia": {
        "edge_outer": WARM_SEPIA_INK,
        "edge_mid": SCENERY_INK,
        "vignette_deep": SEPIA_UMBER,
        "mottle_warm": SCENERY_INK,
        "mottle_cool": PLUM_SHADOW,
        "speck_dark": SEPIA_UMBER,
        "speck_mid": PLUM_SHADOW,
        "speck_light": AGED_PARCHMENT,
        "hatch_primary": PLUM_SHADOW,
        "hatch_secondary": SCENERY_INK,
        "fiber": WARM_SEPIA_INK,
        "fiber_light": SANDSTONE,
        "deckle": WARM_SEPIA_INK,
    },
    "golden_warmth": {
        "edge_outer": BRONZE_WARM,
        "edge_mid": TEMPLE_GOLD,
        "vignette_deep": SCENERY_INK,
        "mottle_warm": OCHRE_MIST,
        "mottle_cool": SAFFRON_WARM,
        "speck_dark": DEEP_GOLD,
        "speck_mid": FOLK_OCHRE,
        "speck_light": BUTTER_CREAM,
        "hatch_primary": BRONZE_WARM,
        "hatch_secondary": TEMPLE_GOLD,
        "fiber": DEEP_GOLD,
        "fiber_light": GOLD_GLINT,
        "deckle": DEEP_GOLD,
    },
    "storybook_vellum": {
        "edge_outer": SCENERY_INK,
        "edge_mid": PAPER_DECKLE,
        "vignette_deep": SEPIA_VIGNETTE,
        "mottle_warm": AGED_PARCHMENT,
        "mottle_cool": SANDSTONE,
        "speck_dark": WARM_SEPIA_INK,
        "speck_mid": BARK_UMBER,
        "speck_light": BUTTER_CREAM,
        "hatch_primary": FIBER_OCHRE,
        "hatch_secondary": PAPER_DECKLE,
        "fiber": BARK_UMBER,
        "fiber_light": IVORY_HI,
        "deckle": BARK_UMBER,
    },
    "temple_incense": {
        "edge_outer": SIENNA_WASH,
        "edge_mid": AMBER_GLOW,
        "vignette_deep": WARM_SEPIA_INK,
        "mottle_warm": AMBER_GLOW,
        "mottle_cool": TERRACOTTA_INK,
        "speck_dark": WARM_SEPIA_INK,
        "speck_mid": SIENNA_WASH,
        "speck_light": GOLD_GLINT,
        "hatch_primary": SIENNA_WASH,
        "hatch_secondary": TEMPLE_GOLD,
        "fiber": WARM_SEPIA_INK,
        "fiber_light": OCHRE_MIST,
        "deckle": SIENNA_WASH,
    },
}

BOIL_STYLES: Dict[str, Dict[str, str]] = {
    "tremble_ink": {
        "primary": INK_INDIGO,
        "secondary": PLUM_SHADOW,
        "accent": SCENERY_INK,
        "halo": AGED_PARCHMENT,
        "spark": FIBER_OCHRE,
    },
    "golden_boil": {
        "primary": TEMPLE_GOLD,
        "secondary": FOLK_OCHRE,
        "accent": GOLD_GLINT,
        "halo": BUTTER_CREAM,
        "spark": BRIGHT_GOLD,
    },
    "wrath_scribble": {
        "primary": CRIMSON_RAGE,
        "secondary": VERMILION,
        "accent": CRIMSON_DEEP,
        "halo": EMBER_ORANGE,
        "spark": SAFFRON_WARM,
    },
}

PUFF_TONES: Dict[str, Dict[str, str]] = {
    "parchment": {
        "lit": IVORY_HI,
        "base": PARCHMENT,
        "mid": AGED_PARCHMENT,
        "shade": VELLUM_EDGE,
        "deep": FIBER_OCHRE,
        "ink": INK_INDIGO,
    },
    "ochre": {
        "lit": BUTTER_CREAM,
        "base": BRIGHT_GOLD,
        "mid": TEMPLE_GOLD,
        "shade": BRONZE_WARM,
        "deep": DEEP_GOLD,
        "ink": INK_INDIGO,
    },
    "ash": {
        "lit": AGED_PARCHMENT,
        "base": SANDSTONE,
        "mid": IRON_DUSK,
        "shade": PLUM_SHADOW,
        "deep": SUTALA_INDIGO,
        "ink": INK_INDIGO,
    },
}

EMOTE_KINDS: Tuple[str, ...] = (
    "sweat_drop",
    "anger_vein",
    "shock_bolts",
    "sparkle_chime",
    "heart_bloom",
    "dizzy_spiral",
)

SCRIBBLE_CLOUD_TONES: Dict[str, Dict[str, str]] = {
    "plum_gloom": {
        "halo": PLUM_SHADOW,
        "body_top": SUTALA_PLUM,
        "body_mid": SUTALA_INDIGO,
        "body_bot": INK_INDIGO,
        "scribble_a": INK_PLUM,
        "scribble_b": PLUM_SHADOW,
        "scribble_hi": CELESTIAL_LILAC,
        "bolt": TEMPLE_GOLD,
        "bolt_core": GOLD_GLINT,
        "drop": SLATE_TEAL,
        "drop_sh": SLATE_TEAL_SH,
        "ink": INK_INDIGO,
    },
    "crimson_rage": {
        "halo": EMBER_ORANGE,
        "body_top": TERRACOTTA,
        "body_mid": CRIMSON_RAGE,
        "body_bot": CRIMSON_DEEP,
        "scribble_a": INK_INDIGO,
        "scribble_b": CRIMSON_DEEP,
        "scribble_hi": SAFFRON_WARM,
        "bolt": TEMPLE_GOLD,
        "bolt_core": GOLD_GLINT,
        "drop": VERMILION,
        "drop_sh": KUMKUM_RED,
        "ink": INK_INDIGO,
    },
}

HALFTONE_TONES: Dict[str, Dict[str, str]] = {
    "warm_sepia_terracotta": {
        "dot_primary": WARM_SEPIA_INK,
        "dot_secondary": TERRACOTTA_INK,
        "dot_accent": EMBER_ORANGE,
        "corner_wash": SEPIA_VIGNETTE,
        "streak_ink": WARM_SEPIA_INK,
    },
    "indigo_ochre": {
        "dot_primary": INK_INDIGO,
        "dot_secondary": FOLK_OCHRE,
        "dot_accent": SAFFRON_WARM,
        "corner_wash": SUTALA_INDIGO,
        "streak_ink": INK_INDIGO,
    },
    "crimson_ember": {
        "dot_primary": CRIMSON_DEEP,
        "dot_secondary": TERRACOTTA_INK,
        "dot_accent": VERMILION,
        "corner_wash": KUMKUM_RED,
        "streak_ink": CRIMSON_DEEP,
    },
}

HALFTONE_STYLES: Tuple[str, ...] = (
    "shock_corners",
    "diagonal_impact",
    "top_dread_band",
    "vignette_dots",
)

WATERCOLOR_MOODS: Dict[str, Dict[str, str]] = {
    "warm_dusk_gold": {
        "core": GOLD_GLINT,
        "mid": AMBER_GLOW,
        "outer": TERRACOTTA_INK,
        "vignette": SEPIA_VIGNETTE,
        "bloom_a": OCHRE_MIST,
        "bloom_b": SIENNA_WASH,
        "backrun": SCENERY_INK,
        "mote": BUTTER_CREAM,
        "mote_rim": TEMPLE_GOLD,
    },
    "saffron_temple_glow": {
        "core": BUTTER_CREAM,
        "mid": SAFFRON_WARM,
        "outer": SIENNA_WASH,
        "vignette": WARM_SEPIA_INK,
        "bloom_a": BRIGHT_GOLD,
        "bloom_b": TERRACOTTA_INK,
        "backrun": DEEP_GOLD,
        "mote": GOLD_GLINT,
        "mote_rim": SAFFRON_WARM,
    },
    "crimson_battle_haze": {
        "core": SAFFRON_WARM,
        "mid": ROSE_HAZE,
        "outer": CRIMSON_WASH,
        "vignette": WARM_SEPIA_INK,
        "bloom_a": TERRACOTTA_INK,
        "bloom_b": CRIMSON_RAGE,
        "backrun": CRIMSON_DEEP,
        "mote": EMBER_ORANGE,
        "mote_rim": GOLD_GLINT,
    },
    "twilight_incense": {
        "core": AGED_PARCHMENT,
        "mid": CELESTIAL_LILAC,
        "outer": SUTALA_PLUM,
        "vignette": SUTALA_INDIGO,
        "bloom_a": PLUM_SHADOW,
        "bloom_b": SEPIA_VIGNETTE,
        "backrun": INK_INDIGO,
        "mote": IVORY_HI,
        "mote_rim": CELESTIAL_LILAC,
    },
}


# ---------------------------------------------------------------------------
# Deterministic Geometry & Math Helpers
# ---------------------------------------------------------------------------

def _safe_uid(uid: str, fallback: str) -> str:
    raw = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid or fallback))
    if not raw or not raw[0].isalpha():
        raw = f"{fallback}_{raw}"
    return raw


def _clamp(val: float, lo: float, hi: float) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return lo
    if not math.isfinite(vf):
        return hi if vf > 0.0 else lo
    return lo if vf < lo else (hi if vf > hi else vf)


def _clamp01(u: float) -> float:
    return _clamp(u, 0.0, 1.0)


def _finite(val: float, default: float = 0.0) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return default
    return vf if math.isfinite(vf) else default


def _finite_t(val: float) -> float:
    try:
        vf = float(val)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(vf):
        return 1.0 if vf > 0.0 else 0.0
    return vf


def _step_boil(t: float, boil_fps: int = 8) -> int:
    """Cleanly step normalized time `t` onto authentic anime 2s/3s hand-drawn boil cadence.

    At 24fps master playback:
      - `boil_fps=8`  -> animates on 3s (classic Ghibli/Shin-chan warm paper hold)
      - `boil_fps=12` -> animates on 2s (crisp anime energy / halftone shock boil)
    """
    tf = _finite_t(t)
    fps = int(round(_clamp(_finite(boil_fps, 8.0), 4.0, 24.0)))
    t_wrap = tf % 1.0
    return int(math.floor(t_wrap * float(fps))) % fps


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _hash01(idx: int, seed: int = 1, salt: int = 0) -> float:
    """Deterministic pseudo-random float in [0, 1) without mutating global RNG."""
    v = math.sin(idx * 127.1 + seed * 311.7 + salt * 74.7) * 43758.5453123
    return v - math.floor(v)


def _hash_signed(idx: int, seed: int = 1, salt: int = 0) -> float:
    """Deterministic pseudo-random float in [-1, 1)."""
    return _hash01(idx, seed, salt) * 2.0 - 1.0


def _fmt(v: float) -> str:
    vf = _finite(v, 0.0)
    return f"{vf:.2f}"


def _wobbly_closed_path(
    pts: List[Tuple[float, float]],
    boil_step: int,
    seed: int,
    jitter: float,
) -> str:
    """Build a smooth closed quadratic-midpoint crayon curve through jittered points."""
    n = len(pts)
    if n < 3:
        return ""
    jpts: List[Tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        jx = _hash_signed(i * 3 + 1, seed + boil_step * 17, 11) * jitter
        jy = _hash_signed(i * 3 + 2, seed + boil_step * 17, 23) * jitter
        jpts.append((px + jx, py + jy))

    m0x = (jpts[-1][0] + jpts[0][0]) * 0.5
    m0y = (jpts[-1][1] + jpts[0][1]) * 0.5
    segs = [f"M {_fmt(m0x)},{_fmt(m0y)}"]
    for i in range(n):
        cx, cy = jpts[i]
        nx, ny = jpts[(i + 1) % n]
        mx = (cx + nx) * 0.5
        my = (cy + ny) * 0.5
        segs.append(f"Q {_fmt(cx)},{_fmt(cy)} {_fmt(mx)},{_fmt(my)}")
    segs.append("Z")
    return " ".join(segs)


# ---------------------------------------------------------------------------
# 1. CRAYON PAPER GRAIN OVERLAY (v44: 2s/3s Paper Boil, Pulp Fibers & Sepia Vignette)
# ---------------------------------------------------------------------------

def crayon_paper_grain_overlay(
    w: int = 1080,
    h: int = 1920,
    t: float = 0.0,
    intensity: float = 0.22,
    tone: str = "parchment",
    seed: int = 5,
    uid: str = "grn",
    boil_fps: int = 8,
    vignette_strength: float = 1.0,
) -> str:
    """Organic Ghibli/Shin-chan handmade-paper & crayon-tooth grain overlay clipped to `0..w, 0..h`.

    Combines 6 tactile storybook paper layers:
      1. Soft warm-sepia edge vignetting + gentle corner warmth (center & captions stay clear)
      2. Organic cold-press rag-paper mottling cloudlets that breathe subtly on boil steps
      3. Dry-brush wax-crayon tooth micro-ribs (broken organic horizontal & diagonal grain)
      4. Multi-scale crayon-tooth speckles & warm mineral flecks (stratified golden-ratio)
      5. Delicate handmade cotton/hemp pulp fibers concentrated organically near margins
      6. Subtle boiling storybook inner-deckle frame hairlines (clipped strictly inside bounds)

    `boil_fps` steps `t` cleanly onto authentic anime 3s (`boil_fps=8`) or 2s (`boil_fps=12`)
    hand-drawn paper boil cadence.
    Tones: `"parchment"`, `"dusk_sepia"`, `"golden_warmth"`, `"storybook_vellum"`, `"temple_incense"`.
    """
    uid = _w3_uid(uid, 'grn')
    uid = _safe_uid(uid, "grn")
    w_i = max(64, int(round(_finite(w, 1080.0))))
    h_i = max(64, int(round(_finite(h, 1920.0))))
    inten = _clamp(intensity, 0.0, 1.0)
    tone_key = tone if tone in GRAIN_TONES else "parchment"
    pal = GRAIN_TONES[tone_key]
    vig_mul = _clamp(vignette_strength, 0.0, 2.0)
    fps = int(round(_clamp(_finite(boil_fps, 8.0), 4.0, 24.0)))
    boil_step = _step_boil(t, fps)
    seed_i = int(_finite(seed, 5.0))
    step_seed = seed_i * 37 + boil_step * 17

    if inten <= 0.001:
        return f'<g id="{uid}_root" data-fx="crayon_paper_grain_overlay" data-tone="{tone_key}"></g>'

    # Scale factor relative to default 0.22 so intensity=0.22 is subtle and 0.45-0.65 is storybook-rich.
    vis = _clamp(inten / 0.22, 0.15, 2.5)
    scale_r = _clamp(min(w_i, h_i) / 720.0, 0.55, 1.65)

    edge_mid_op = _clamp(0.068 * vis * vig_mul, 0.0, 0.24)
    edge_outer_op = _clamp(0.155 * vis * vig_mul, 0.0, 0.44)
    corner_op = _clamp(0.125 * vis * vig_mul, 0.0, 0.36)
    mottle_op = _clamp(0.048 * vis, 0.01, 0.15)

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_paper_grain_overlay" data-tone="{tone_key}" '
        f'data-boil="{boil_step}" data-boil-fps="{fps}">',
        "  <defs>",
        f'    <clipPath id="{uid}_clip"><rect x="0" y="0" width="{w_i}" height="{h_i}"/></clipPath>',
        f'    <radialGradient id="{uid}_edge_rg" cx="50%" cy="46%" r="68%" fx="50%" fy="46%">',
        f'      <stop offset="0%" stop-color="{pal["edge_mid"]}" stop-opacity="0"/>',
        f'      <stop offset="50%" stop-color="{pal["edge_mid"]}" stop-opacity="0"/>',
        f'      <stop offset="78%" stop-color="{pal["edge_mid"]}" stop-opacity="{_fmt(edge_mid_op)}"/>',
        f'      <stop offset="93%" stop-color="{pal["edge_outer"]}" stop-opacity="{_fmt(edge_outer_op * 0.85)}"/>',
        f'      <stop offset="100%" stop-color="{pal["vignette_deep"]}" stop-opacity="{_fmt(edge_outer_op)}"/>',
        "    </radialGradient>",
        f'    <radialGradient id="{uid}_mottle_w" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["mottle_warm"]}" stop-opacity="{_fmt(mottle_op)}"/>',
        f'      <stop offset="65%" stop-color="{pal["mottle_warm"]}" stop-opacity="{_fmt(mottle_op * 0.38)}"/>',
        f'      <stop offset="100%" stop-color="{pal["mottle_warm"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        f'    <radialGradient id="{uid}_mottle_c" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["mottle_cool"]}" stop-opacity="{_fmt(mottle_op * 0.85)}"/>',
        f'      <stop offset="68%" stop-color="{pal["mottle_cool"]}" stop-opacity="{_fmt(mottle_op * 0.30)}"/>',
        f'      <stop offset="100%" stop-color="{pal["mottle_cool"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        f'    <radialGradient id="{uid}_corner_rg" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["vignette_deep"]}" stop-opacity="{_fmt(corner_op)}"/>',
        f'      <stop offset="62%" stop-color="{pal["edge_outer"]}" stop-opacity="{_fmt(corner_op * 0.36)}"/>',
        f'      <stop offset="100%" stop-color="{pal["edge_outer"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
        f'  <g clip-path="url(#{uid}_clip)">',
    ]

    # Layer 1: Soft warm-sepia edge vignetting + 4-corner storybook warmth
    if vig_mul > 0.001:
        parts.append(f'    <rect x="0" y="0" width="{w_i}" height="{h_i}" fill="url(#{uid}_edge_rg)"/>')
        crx = w_i * 0.36
        cry = h_i * 0.36
        for cx_c, cy_c in ((0.0, 0.0), (float(w_i), 0.0), (0.0, float(h_i)), (float(w_i), float(h_i))):
            parts.append(
                f'    <ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(crx)}" ry="{_fmt(cry)}" '
                f'fill="url(#{uid}_corner_rg)"/>'
            )

    # Layer 2: Organic cold-press handmade rag-paper mottling cloudlets
    for m_idx in range(8):
        mx = (0.08 + _hash01(m_idx, seed_i, 11) * 0.84) * w_i + _hash_signed(m_idx, step_seed, 13) * 6.0
        my = (0.08 + _hash01(m_idx, seed_i, 17) * 0.84) * h_i + _hash_signed(m_idx, step_seed, 19) * 6.0
        mrx = (0.14 + _hash01(m_idx, seed_i, 23) * 0.16) * w_i
        mry = (0.12 + _hash01(m_idx, seed_i, 29) * 0.15) * h_i
        grad_id = f"{uid}_mottle_w" if (m_idx % 2 == 0) else f"{uid}_mottle_c"
        parts.append(
            f'    <ellipse cx="{_fmt(mx)}" cy="{_fmt(my)}" rx="{_fmt(mrx)}" ry="{_fmt(mry)}" '
            f'fill="url(#{grad_id})"/>'
        )

    # Layer 3: Dry-brush wax-crayon tooth ribs & organic cross-grain paper weave
    hatch_a_paths: List[str] = []
    hatch_b_paths: List[str] = []
    n_ribs = 148
    for idx in range(n_ribs):
        # Golden-ratio stratified placement (breaks up artificial grid look)
        u_pos = (idx * 0.61803398875 + _hash01(idx, seed_i, 31) * 0.12) % 1.0
        v_pos = ((idx + 0.5) / float(n_ribs) + _hash_signed(idx, seed_i, 37) * 0.025) % 1.0
        bx = _hash_signed(idx, step_seed, 3) * 4.0 * scale_r
        by = _hash_signed(idx, step_seed, 7) * 4.0 * scale_r
        base_x = u_pos * w_i + bx
        base_y = v_pos * h_i + by

        # Organic wavy dry-brush wax-crayon grain stroke
        length = (16.0 + _hash01(idx, seed_i, 41) * 32.0) * scale_r
        ang = (_hash_signed(idx, seed_i, 53) * 16.0) * math.pi / 180.0
        dx = math.cos(ang) * length * 0.5
        dy = math.sin(ang) * length * 0.5
        bow = _hash_signed(idx, step_seed, 61) * 2.8 * scale_r
        hatch_a_paths.append(
            f"M {_fmt(base_x - dx)},{_fmt(base_y - dy)} "
            f"Q {_fmt(base_x)},{_fmt(base_y + bow)} {_fmt(base_x + dx)},{_fmt(base_y + dy)}"
        )

        # Delicate angled cold-press paper cross-tooth on alternating ribs
        if (idx + boil_step) % 2 == 0:
            len2 = (10.0 + _hash01(idx, seed_i, 71) * 18.0) * scale_r
            ang2 = (58.0 + _hash_signed(idx, seed_i, 83) * 28.0) * math.pi / 180.0
            dx2 = math.cos(ang2) * len2 * 0.5
            dy2 = math.sin(ang2) * len2 * 0.5
            bow2 = _hash_signed(idx, step_seed, 89) * 1.8 * scale_r
            hatch_b_paths.append(
                f"M {_fmt(base_x - dx2)},{_fmt(base_y - dy2)} "
                f"Q {_fmt(base_x + bow2)},{_fmt(base_y)} {_fmt(base_x + dx2)},{_fmt(base_y + dy2)}"
            )

    hatch_op_a = _clamp(0.062 * vis, 0.014, 0.18)
    hatch_op_b = _clamp(0.048 * vis, 0.010, 0.14)
    parts.append(
        f'    <path d="{" ".join(hatch_a_paths)}" fill="none" stroke="{pal["hatch_primary"]}" '
        f'stroke-width="{_fmt(1.25 * scale_r)}" stroke-linecap="round" '
        f'stroke-dasharray="{_fmt(9.0 * scale_r)} {_fmt(3.2 * scale_r)} {_fmt(4.5 * scale_r)} {_fmt(2.5 * scale_r)}" '
        f'opacity="{_fmt(hatch_op_a)}"/>'
    )
    parts.append(
        f'    <path d="{" ".join(hatch_b_paths)}" fill="none" stroke="{pal["hatch_secondary"]}" '
        f'stroke-width="{_fmt(1.05 * scale_r)}" stroke-linecap="round" opacity="{_fmt(hatch_op_b)}"/>'
    )

    # Layer 4: Multi-scale crayon-tooth micro-stipple speckles & mineral flecks
    dark_dots: List[str] = []
    mid_dots: List[str] = []
    light_dots: List[str] = []
    n_specks = 290

    for i in range(n_specks):
        u = (i * 0.61803398875 + _hash01(i, seed_i, 101) * 0.16) % 1.0
        v = ((i + 0.5) / float(n_specks) + _hash_signed(i, seed_i, 107) * 0.03) % 1.0
        sx = u * w_i + _hash_signed(i, step_seed, 113) * 4.8 * scale_r
        sy = v * h_i + _hash_signed(i, step_seed, 127) * 4.8 * scale_r

        # Keep lower caption zone (y > 0.82*h) lighter so subtitles remain crisp
        if sy > h_i * 0.82 and (i % 3 == 0):
            continue

        # Edge-weighted speck scale: slightly richer grain near frame margins
        edge_dist = min(u, 1.0 - u, v, 1.0 - v)
        edge_boost = 1.22 if edge_dist < 0.16 else 1.0
        rad = (0.78 + _hash01(i, seed_i, 137) * 1.65) * scale_r * edge_boost
        rx_p = rad * (0.82 + _hash01(i, step_seed, 149) * 0.50)
        ry_p = rad * (0.72 + _hash01(i, step_seed, 157) * 0.48)
        pebble = (
            f"M {_fmt(sx - rx_p)},{_fmt(sy)} "
            f"A {_fmt(rx_p)},{_fmt(ry_p)} 0 1,0 {_fmt(sx + rx_p)},{_fmt(sy)} "
            f"A {_fmt(rx_p)},{_fmt(ry_p)} 0 1,0 {_fmt(sx - rx_p)},{_fmt(sy)} Z"
        )
        bucket = i % 5
        if bucket in (0, 1):
            dark_dots.append(pebble)
        elif bucket in (2, 3):
            mid_dots.append(pebble)
        else:
            light_dots.append(pebble)

    dark_op = _clamp(0.118 * vis, 0.025, 0.30)
    mid_op = _clamp(0.140 * vis, 0.030, 0.34)
    light_op = _clamp(0.115 * vis, 0.025, 0.28)
    parts.append(f'    <path d="{" ".join(dark_dots)}" fill="{pal["speck_dark"]}" opacity="{_fmt(dark_op)}"/>')
    parts.append(f'    <path d="{" ".join(mid_dots)}" fill="{pal["speck_mid"]}" opacity="{_fmt(mid_op)}"/>')
    parts.append(f'    <path d="{" ".join(light_dots)}" fill="{pal["speck_light"]}" opacity="{_fmt(light_op)}"/>')

    # Layer 5: Handmade paper pulp fibers (dark sepia-bark + pale cotton threads)
    fiber_dark: List[str] = []
    fiber_light: List[str] = []
    for f_idx in range(36):
        edge_pick = f_idx % 5
        if edge_pick == 0:
            fx = _hash01(f_idx, seed_i, 211) * (w_i * 0.20)
            fy = _hash01(f_idx, seed_i, 223) * h_i
        elif edge_pick == 1:
            fx = w_i * (0.80 + _hash01(f_idx, seed_i, 227) * 0.20)
            fy = _hash01(f_idx, seed_i, 229) * h_i
        elif edge_pick == 2:
            fx = _hash01(f_idx, seed_i, 233) * w_i
            fy = _hash01(f_idx, seed_i, 239) * (h_i * 0.16)
        elif edge_pick == 3:
            fx = _hash01(f_idx, seed_i, 241) * w_i
            fy = h_i * (0.84 + _hash01(f_idx, seed_i, 251) * 0.16)
        else:
            # A few sparse delicate interior rag fibers
            fx = (0.18 + _hash01(f_idx, seed_i, 253) * 0.64) * w_i
            fy = (0.16 + _hash01(f_idx, seed_i, 255) * 0.68) * h_i

        fx += _hash_signed(f_idx, step_seed, 257) * 2.6 * scale_r
        fy += _hash_signed(f_idx, step_seed, 263) * 2.6 * scale_r
        flen = (14.0 + _hash01(f_idx, seed_i, 269) * 28.0) * scale_r
        fang = _hash01(f_idx, seed_i, 271) * math.tau
        bend = _hash_signed(f_idx, seed_i, 277) * 0.65
        cx1 = fx + math.cos(fang + bend) * flen * 0.52
        cy1 = fy + math.sin(fang + bend) * flen * 0.52
        ex = fx + math.cos(fang) * flen
        ey = fy + math.sin(fang) * flen
        seg = f"M {_fmt(fx)},{_fmt(fy)} Q {_fmt(cx1)},{_fmt(cy1)} {_fmt(ex)},{_fmt(ey)}"
        if f_idx % 3 == 0:
            fiber_light.append(seg)
        else:
            fiber_dark.append(seg)

    fiber_op = _clamp(0.125 * vis, 0.02, 0.30)
    fiber_hi_op = _clamp(0.110 * vis, 0.02, 0.26)
    parts.append(
        f'    <path d="{" ".join(fiber_dark)}" fill="none" stroke="{pal["fiber"]}" '
        f'stroke-width="{_fmt(1.15 * scale_r)}" stroke-linecap="round" opacity="{_fmt(fiber_op)}"/>'
    )
    parts.append(
        f'    <path d="{" ".join(fiber_light)}" fill="none" stroke="{pal["fiber_light"]}" '
        f'stroke-width="{_fmt(1.05 * scale_r)}" stroke-linecap="round" opacity="{_fmt(fiber_hi_op)}"/>'
    )

    # Layer 6: Subtle boiling hand-drawn inner deckle border (strictly inset, zero clipping)
    if vig_mul > 0.001:
        inset = max(4.0, 7.5 * scale_r)
        deckle_pts: List[Tuple[float, float]] = []
        n_edge = 8
        for k in range(n_edge):
            u = k / float(n_edge)
            deckle_pts.append((inset + u * (w_i - 2.0 * inset), inset))
        for k in range(n_edge):
            u = k / float(n_edge)
            deckle_pts.append((w_i - inset, inset + u * (h_i - 2.0 * inset)))
        for k in range(n_edge):
            u = k / float(n_edge)
            deckle_pts.append((w_i - inset - u * (w_i - 2.0 * inset), h_i - inset))
        for k in range(n_edge):
            u = k / float(n_edge)
            deckle_pts.append((inset, h_i - inset - u * (h_i - 2.0 * inset)))
        d_deckle = _wobbly_closed_path(deckle_pts, boil_step, seed=seed_i + 503, jitter=1.6 * scale_r)
        deckle_op = _clamp(0.105 * vis * vig_mul, 0.015, 0.26)
        parts.append(
            f'    <path d="{d_deckle}" fill="none" stroke="{pal["deckle"]}" '
            f'stroke-width="{_fmt(1.6 * scale_r)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(28.0 * scale_r)} {_fmt(7.0 * scale_r)} {_fmt(12.0 * scale_r)} {_fmt(5.0 * scale_r)}" '
            f'opacity="{_fmt(deckle_op)}"/>'
        )

    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 2. CRAYON HAND-BOIL AURA
# ---------------------------------------------------------------------------

def crayon_hand_boil_aura(
    cx: float,
    cy: float,
    t: float = 0.0,
    rx: float = 95.0,
    ry: float = 165.0,
    style: str = "tremble_ink",
    uid: str = "boil",
) -> str:
    """Classic Shin-chan / hand-drawn wobbly double-stroke outline boil & tremble lines.

    Orbits `(cx, cy)` with elliptical radii `(rx, ry)` and deterministic jagged
    hand-drawn jitter animated with `t`.
    Styles: `"tremble_ink"`, `"golden_boil"`, `"wrath_scribble"`.
    """
    uid = _w3_uid(uid, 'boil')
    uid = _safe_uid(uid, "boil")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    rx_f = max(18.0, _finite(rx, 95.0))
    ry_f = max(18.0, _finite(ry, 165.0))
    pal = BOIL_STYLES.get(style, BOIL_STYLES["tremble_ink"])
    tf = _finite_t(t)
    boil_step = _step_boil(tf, 8)
    phase = tf * math.tau

    halo_op = 0.20 if style == "tremble_ink" else (0.34 if style == "golden_boil" else 0.28)
    halo_rx = rx_f * 1.28
    halo_ry = ry_f * 1.24

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_hand_boil_aura" data-style="{style}" data-boil="{boil_step}">',
        "  <defs>",
        f'    <radialGradient id="{uid}_halo_rg" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["halo"]}" stop-opacity="{_fmt(halo_op)}"/>',
        f'      <stop offset="68%" stop-color="{pal["primary"]}" stop-opacity="{_fmt(halo_op * 0.42)}"/>',
        f'      <stop offset="100%" stop-color="{pal["primary"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
        # Soft warm aura glow behind the boil strokes
        f'  <ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(halo_rx)}" ry="{_fmt(halo_ry)}" '
        f'fill="url(#{uid}_halo_rg)"/>',
    ]

    # Double-stroke wobbly organic boil rings
    n_pts = 28
    jitter_amp = (4.2 if style == "tremble_ink" else (5.0 if style == "golden_boil" else 7.2))
    scale_ref = max(0.65, min(1.6, (rx_f + ry_f) / 260.0))
    jitter_px = jitter_amp * scale_ref

    ring1_pts: List[Tuple[float, float]] = []
    ring2_pts: List[Tuple[float, float]] = []
    for i in range(n_pts):
        ang = (i / float(n_pts)) * math.tau
        # Subtle breathing pulsation + organic hand-drawn radial ripple
        wobble1 = 1.0 + 0.035 * math.sin(ang * 5.0 + boil_step * 1.7)
        wobble2 = 1.065 + 0.045 * math.cos(ang * 4.0 - boil_step * 2.1)
        if style == "wrath_scribble":
            # Jagged spikes around perimeter for wrath energy
            spike = 0.095 * (1.0 if (i + boil_step) % 2 == 0 else -0.5)
            wobble1 += spike * 0.55
            wobble2 += spike
        ring1_pts.append((cx + math.cos(ang) * rx_f * wobble1, cy + math.sin(ang) * ry_f * wobble1))
        ring2_pts.append((cx + math.cos(ang) * rx_f * wobble2, cy + math.sin(ang) * ry_f * wobble2))

    d_ring1 = _wobbly_closed_path(ring1_pts, boil_step, seed=17, jitter=jitter_px)
    d_ring2 = _wobbly_closed_path(ring2_pts, boil_step, seed=43, jitter=jitter_px * 1.25)

    sw_main = _fmt(3.4 * scale_ref)
    sw_ghost = _fmt(2.2 * scale_ref)
    dash_main = f"{_fmt(26.0 * scale_ref)} {_fmt(6.0 * scale_ref)} {_fmt(14.0 * scale_ref)} {_fmt(4.5 * scale_ref)}"
    dash_ghost = f"{_fmt(18.0 * scale_ref)} {_fmt(11.0 * scale_ref)} {_fmt(9.0 * scale_ref)} {_fmt(8.0 * scale_ref)}"

    parts.append(
        f'  <path d="{d_ring1}" fill="none" stroke="{pal["primary"]}" '
        f'stroke-width="{sw_main}" stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-dasharray="{dash_main}" opacity="0.86"/>'
    )
    parts.append(
        f'  <path d="{d_ring2}" fill="none" stroke="{pal["secondary"]}" '
        f'stroke-width="{sw_ghost}" stroke-linecap="round" stroke-linejoin="round" '
        f'stroke-dasharray="{dash_ghost}" opacity="0.68"/>'
    )

    # Classic Shin-chan flanking double-curved vibration brackets ((  ))
    bracket_angles = [
        (-0.22 * math.pi, 0.16 * math.pi),
        (0.84 * math.pi, 1.22 * math.pi),
        (-0.68 * math.pi, -0.32 * math.pi),
    ]
    for b_idx, (a0, a1) in enumerate(bracket_angles):
        for layer in range(2):
            rad_mul = 1.13 + layer * 0.085 + _hash_signed(b_idx * 2 + layer, boil_step, 31) * 0.025
            steps = 7
            seg_pts: List[str] = []
            for s in range(steps):
                u = s / float(steps - 1)
                a = a0 + (a1 - a0) * u
                shiver = math.sin(u * math.pi * 3.0 + boil_step * 2.3 + b_idx) * (3.4 * scale_ref)
                px = cx + math.cos(a) * (rx_f * rad_mul + shiver)
                py = cy + math.sin(a) * (ry_f * rad_mul + shiver * 0.6)
                seg_pts.append(f"{'M' if s == 0 else 'L'} {_fmt(px)},{_fmt(py)}")
            col = pal["primary"] if layer == 0 else pal["accent"]
            sw_b = _fmt((2.8 - layer * 0.8) * scale_ref)
            op_b = "0.84" if layer == 0 else "0.62"
            parts.append(
                f'  <path d="{" ".join(seg_pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{sw_b}" stroke-linecap="round" stroke-linejoin="round" opacity="{op_b}"/>'
            )

    # Style-specific expressive flourishes
    if style == "wrath_scribble":
        for z_idx in range(8):
            za = (z_idx / 8.0) * math.tau + _hash_signed(z_idx, boil_step, 71) * 0.18
            r_start = 1.02
            r_end = 1.30 + _hash01(z_idx, boil_step, 73) * 0.14
            x0 = cx + math.cos(za) * rx_f * r_start
            y0 = cy + math.sin(za) * ry_f * r_start
            xm = cx + math.cos(za + 0.09) * rx_f * ((r_start + r_end) * 0.5)
            ym = cy + math.sin(za + 0.09) * ry_f * ((r_start + r_end) * 0.5)
            xm2 = cx + math.cos(za - 0.08) * rx_f * ((r_start + r_end) * 0.68)
            ym2 = cy + math.sin(za - 0.08) * ry_f * ((r_start + r_end) * 0.68)
            x1 = cx + math.cos(za) * rx_f * r_end
            y1 = cy + math.sin(za) * ry_f * r_end
            parts.append(
                f'  <path d="M {_fmt(x0)},{_fmt(y0)} L {_fmt(xm)},{_fmt(ym)} '
                f'L {_fmt(xm2)},{_fmt(ym2)} L {_fmt(x1)},{_fmt(y1)}" fill="none" '
                f'stroke="{pal["secondary"] if z_idx % 2 == 0 else pal["primary"]}" '
                f'stroke-width="{_fmt(2.6 * scale_ref)}" stroke-linecap="round" stroke-linejoin="round" opacity="0.86"/>'
            )
    elif style == "golden_boil":
        for m_idx in range(10):
            ma = (m_idx / 10.0) * math.tau + 0.25
            drift = ((tf * 1.0 + _hash01(m_idx, 19, 3)) % 1.0)
            mx = cx + math.cos(ma) * rx_f * (1.06 + _hash01(m_idx, 23, 5) * 0.24)
            my = cy + math.sin(ma) * ry_f * (1.02 + _hash01(m_idx, 29, 7) * 0.18) - drift * 22.0 * scale_ref
            mr = (4.0 + _hash01(m_idx, 31, 9) * 4.5) * scale_ref * (0.7 + 0.3 * math.sin(phase + m_idx))
            star_d = (
                f"M {_fmt(mx)},{_fmt(my - mr)} "
                f"Q {_fmt(mx + mr * 0.22)},{_fmt(my - mr * 0.22)} {_fmt(mx + mr)},{_fmt(my)} "
                f"Q {_fmt(mx + mr * 0.22)},{_fmt(my + mr * 0.22)} {_fmt(mx)},{_fmt(my + mr)} "
                f"Q {_fmt(mx - mr * 0.22)},{_fmt(my + mr * 0.22)} {_fmt(mx - mr)},{_fmt(my)} "
                f"Q {_fmt(mx - mr * 0.22)},{_fmt(my - mr * 0.22)} {_fmt(mx)},{_fmt(my - mr)} Z"
            )
            parts.append(
                f'  <path d="{star_d}" fill="{pal["accent"]}" stroke="{pal["primary"]}" '
                f'stroke-width="{_fmt(1.1 * scale_ref)}" opacity="0.88"/>'
            )
    else:
        for k_idx in range(12):
            ka = (k_idx / 12.0) * math.tau + _hash_signed(k_idx, boil_step, 89) * 0.14
            r0 = 1.09 + _hash01(k_idx, boil_step, 97) * 0.08
            r1 = r0 + 0.12 + _hash01(k_idx, boil_step, 103) * 0.07
            x0 = cx + math.cos(ka) * rx_f * r0
            y0 = cy + math.sin(ka) * ry_f * r0
            x1 = cx + math.cos(ka + 0.03) * rx_f * r1
            y1 = cy + math.sin(ka + 0.03) * ry_f * r1
            parts.append(
                f'  <line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{pal["primary"]}" stroke-width="{_fmt(2.0 * scale_ref)}" '
                f'stroke-linecap="round" opacity="0.72"/>'
            )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 3. CRAYON CHALK DUST PUFF
# ---------------------------------------------------------------------------

def crayon_chalk_dust_puff(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "parchment",
    uid: str = "puff",
) -> str:
    """Expressive 2.5D hand-drawn crayon-chalk smoke/dust puff clouds expanding outward.

    Features warm shaded undersides, ink-indigo outer strokes, internal comic curl
    lines, and scattered chalk flecks. Ideal for landings, teleport poofs, comical
    dashes, or prop spawns.
    Tones: `"parchment"`, `"ochre"`, `"ash"`.
    """
    uid = _w3_uid(uid, 'puff')
    uid = _safe_uid(uid, "puff")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    pal = PUFF_TONES.get(tone, PUFF_TONES["parchment"])
    boil_step = _step_boil(u, 8)

    expand = _ease_out_cubic(u)
    if u < 0.08:
        master_op = _clamp01(u / 0.08) * 0.96
    elif u > 0.78:
        master_op = _clamp01((1.0 - u) / 0.22) * 0.96
    else:
        master_op = 0.96

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_chalk_dust_puff" data-tone="{tone}" opacity="{_fmt(master_op)}">',
        "  <defs>",
        f'    <linearGradient id="{uid}_puff_lg" x1="25%" y1="10%" x2="75%" y2="95%">',
        f'      <stop offset="0%" stop-color="{pal["lit"]}"/>',
        f'      <stop offset="48%" stop-color="{pal["base"]}"/>',
        f'      <stop offset="82%" stop-color="{pal["mid"]}"/>',
        f'      <stop offset="100%" stop-color="{pal["shade"]}"/>',
        "    </linearGradient>",
        f'    <radialGradient id="{uid}_core_rg" cx="50%" cy="45%" r="55%">',
        f'      <stop offset="0%" stop-color="{pal["lit"]}" stop-opacity="0.72"/>',
        f'      <stop offset="65%" stop-color="{pal["mid"]}" stop-opacity="0.30"/>',
        f'      <stop offset="100%" stop-color="{pal["shade"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
    ]

    core_rx = (44.0 + 68.0 * expand) * sc
    core_ry = (26.0 + 38.0 * expand) * sc
    parts.append(
        f'  <ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - 6.0 * expand * sc)}" '
        f'rx="{_fmt(core_rx)}" ry="{_fmt(core_ry)}" fill="url(#{uid}_core_rg)"/>'
    )

    lobe_specs = [
        (-168.0, 1.05, 25.0, -8.0),
        (-138.0, 0.88, 31.0, -24.0),
        (-95.0,  0.76, 34.0, -34.0),
        (-48.0,  0.90, 30.0, -22.0),
        (-12.0,  1.08, 24.0, -7.0),
        (18.0,   0.72, 22.0, 4.0),
        (162.0,  0.74, 23.0, 5.0),
        (-90.0,  0.25, 28.0, -14.0),
    ]

    for idx, (ang_deg, d_mul, r_base, y_lift) in enumerate(lobe_specs):
        ang = math.radians(ang_deg + _hash_signed(idx, 7, 1) * 6.0)
        dist = (14.0 + 74.0 * expand * d_mul) * sc
        lx = cx + math.cos(ang) * dist
        ly = cy + math.sin(ang) * dist * 0.62 + y_lift * expand * sc
        size_curve = (0.55 + 0.65 * math.sin(min(1.0, u * 1.15) * math.pi * 0.72))
        lobe_r = r_base * size_curve * sc

        lobe_pts: List[Tuple[float, float]] = []
        for v in range(10):
            va = (v / 10.0) * math.tau
            bump = 1.0 + 0.14 * math.sin(va * 3.0 + idx * 1.3) + 0.08 * math.cos(va * 5.0 - idx)
            lobe_pts.append((lx + math.cos(va) * lobe_r * bump, ly + math.sin(va) * lobe_r * bump * 0.88))

        d_lobe = _wobbly_closed_path(lobe_pts, boil_step, seed=100 + idx * 13, jitter=2.2 * sc)
        parts.append(
            f'  <path d="{d_lobe}" fill="url(#{uid}_puff_lg)" stroke="{pal["ink"]}" '
            f'stroke-width="{_fmt(2.5 * sc)}" stroke-linecap="round" stroke-linejoin="round"/>'
        )

        sh_x0 = lx - lobe_r * 0.62
        sh_y0 = ly + lobe_r * 0.24
        sh_x1 = lx + lobe_r * 0.58
        sh_y1 = ly + lobe_r * 0.26
        sh_cx = lx + lobe_r * 0.05
        sh_cy = ly + lobe_r * 0.78
        parts.append(
            f'  <path d="M {_fmt(sh_x0)},{_fmt(sh_y0)} Q {_fmt(sh_cx)},{_fmt(sh_cy)} {_fmt(sh_x1)},{_fmt(sh_y1)}" '
            f'fill="none" stroke="{pal["shade"]}" stroke-width="{_fmt(max(2.0, lobe_r * 0.20))}" '
            f'stroke-linecap="round" opacity="0.58"/>'
        )

        if idx in (1, 2, 3, 7):
            curl_r = lobe_r * 0.34
            cx0 = lx - curl_r * 0.55
            cy0 = ly - curl_r * 0.15
            cx1 = lx + curl_r * 0.15
            cy1 = ly - curl_r * 0.65
            cx2 = lx + curl_r * 0.55
            cy2 = ly + curl_r * 0.05
            parts.append(
                f'  <path d="M {_fmt(cx0)},{_fmt(cy0)} Q {_fmt(cx1)},{_fmt(cy1)} {_fmt(cx2)},{_fmt(cy2)}" '
                f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(1.6 * sc)}" '
                f'stroke-linecap="round" opacity="0.55"/>'
            )

    for f_idx in range(14):
        fa = (f_idx / 14.0) * math.tau + _hash_signed(f_idx, 31, 5) * 0.25
        fdist = (36.0 + (82.0 + _hash01(f_idx, 37, 7) * 48.0) * expand) * sc
        fx = cx + math.cos(fa) * fdist
        fy = cy + math.sin(fa) * fdist * 0.66 - 12.0 * expand * sc
        fr = (2.4 + _hash01(f_idx, 41, 11) * 4.2) * sc * (1.0 - 0.35 * u)
        fcol = pal["lit"] if f_idx % 3 == 0 else (pal["base"] if f_idx % 3 == 1 else pal["shade"])
        parts.append(
            f'  <circle cx="{_fmt(fx)}" cy="{_fmt(fy)}" r="{_fmt(fr)}" '
            f'fill="{fcol}" stroke="{pal["ink"]}" stroke-width="{_fmt(1.15 * sc)}" opacity="0.86"/>'
        )

    for w_idx, wang in enumerate((-152.0, -90.0, -28.0)):
        a = math.radians(wang)
        r_arc = (62.0 + 62.0 * expand) * sc
        ax0 = cx + math.cos(a - 0.16) * r_arc
        ay0 = cy + math.sin(a - 0.16) * r_arc * 0.72 - 14.0 * expand * sc
        axm = cx + math.cos(a) * (r_arc + 10.0 * sc)
        aym = cy + math.sin(a) * (r_arc + 10.0 * sc) * 0.72 - 16.0 * expand * sc
        ax1 = cx + math.cos(a + 0.16) * r_arc
        ay1 = cy + math.sin(a + 0.16) * r_arc * 0.72 - 14.0 * expand * sc
        parts.append(
            f'  <path d="M {_fmt(ax0)},{_fmt(ay0)} Q {_fmt(axm)},{_fmt(aym)} {_fmt(ax1)},{_fmt(ay1)}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{_fmt(1.8 * sc)}" '
            f'stroke-linecap="round" opacity="0.52"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 4. CRAYON EMOTE POP (6 Classic Shin-chan / Anime Emote Markers)
# ---------------------------------------------------------------------------

def _emote_pop_scale(u: float) -> float:
    """Elastic comic pop-in scale curve (snappy overshoot then steady hold)."""
    if u < 0.18:
        k = u / 0.18
        return 0.35 + 0.79 * _ease_out_cubic(k)
    if u < 0.30:
        k = (u - 0.18) / 0.12
        return 1.14 - 0.14 * k
    return 1.0 + 0.04 * math.sin((u - 0.30) * math.tau * 2.0)


def crayon_emote_pop(
    cx: float,
    cy: float,
    t: float = 0.5,
    kind: str = "sweat_drop",
    scale: float = 1.0,
    uid: str = "emo",
) -> str:
    """Classic warm-crayon Shin-chan/anime emotional pop markers.

    Attachable near any character's head or quirky prop.
    Kinds:
      - `"sweat_drop"`: warm muted-slate-teal (`#5b858c`) + parchment sheen drop
      - `"anger_vein"`: classic 4-curve crimson-vermilion popping forehead cross-vein
      - `"shock_bolts"`: 3 jagged ochre-gold exclamation lightning bolts radiating outward
      - `"sparkle_chime"`: warm golden 4-point hand-drawn devotional/delighted sparkles
      - `"heart_bloom"`: warm vermilion-rose hand-drawn floating hearts
      - `"dizzy_spiral"`: warm charcoal-ink & ochre-gold spinning confusion spiral
    """
    uid = _w3_uid(uid, 'emo')
    uid = _safe_uid(uid, "emo")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0)) * _emote_pop_scale(u)
    boil_step = _step_boil(u, 8)
    fade_op = 1.0 if u <= 0.88 else _clamp01((1.0 - u) / 0.12)
    kind_norm = kind if kind in EMOTE_KINDS else "sweat_drop"

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_emote_pop" data-kind="{kind_norm}" '
        f'opacity="{_fmt(fade_op)}" transform="translate({_fmt(cx)},{_fmt(cy)}) scale({_fmt(sc)})">',
    ]

    if kind_norm == "sweat_drop":
        slide_y = (u - 0.35) * 14.0
        parts.extend([
            "  <defs>",
            f'    <linearGradient id="{uid}_drop_lg" x1="25%" y1="10%" x2="80%" y2="95%">',
            f'      <stop offset="0%" stop-color="{SLATE_TEAL_HI}"/>',
            f'      <stop offset="45%" stop-color="{SLATE_TEAL}"/>',
            f'      <stop offset="100%" stop-color="{SLATE_TEAL_SH}"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <g transform="translate(0,{_fmt(slide_y)})">',
            f'    <line x1="-6" y1="-44" x2="-4" y2="-33" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linecap="round" opacity="0.78"/>',
            f'    <line x1="6" y1="-47" x2="4" y2="-35" stroke="{INK_INDIGO}" stroke-width="2.2" stroke-linecap="round" opacity="0.68"/>',
            f'    <path d="M 0,-30 C 9,-14 21,2 21,15 C 21,27 12,35 0,35 C -12,35 -21,27 -21,15 C -21,2 -9,-14 0,-30 Z" '
            f'fill="url(#{uid}_drop_lg)" stroke="{INK_INDIGO}" stroke-width="3.4" stroke-linejoin="round"/>',
            f'    <path d="M 14,13 C 14,23 7,29 -2,29" fill="none" stroke="{SLATE_TEAL_SH}" '
            f'stroke-width="4.2" stroke-linecap="round" opacity="0.72"/>',
            f'    <path d="M -8,4 C -10,12 -8,19 -4,22" fill="none" stroke="{PARCHMENT}" '
            f'stroke-width="4.6" stroke-linecap="round" opacity="0.92"/>',
            f'    <circle cx="-6" cy="-4" r="2.8" fill="{IVORY_HI}" opacity="0.95"/>',
            "  </g>",
        ])

    elif kind_norm == "anger_vein":
        pulse = 1.0 + 0.09 * math.sin(u * math.tau * 3.0)
        parts.extend([
            f'  <g transform="scale({_fmt(pulse)})">',
            f'    <path d="M -26,-6 Q -7,-6 -6,-26" fill="none" stroke="{INK_INDIGO}" stroke-width="11.5" stroke-linecap="round"/>',
            f'    <path d="M -26,-6 Q -7,-6 -6,-26" fill="none" stroke="{VERMILION}" stroke-width="6.5" stroke-linecap="round"/>',
            f'    <path d="M -22,-8 Q -9,-9 -8,-22" fill="none" stroke="{PARCHMENT}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>',
            f'    <path d="M 6,-26 Q 7,-6 26,-6" fill="none" stroke="{INK_INDIGO}" stroke-width="11.5" stroke-linecap="round"/>',
            f'    <path d="M 6,-26 Q 7,-6 26,-6" fill="none" stroke="{VERMILION}" stroke-width="6.5" stroke-linecap="round"/>',
            f'    <path d="M 8,-22 Q 9,-9 22,-8" fill="none" stroke="{PARCHMENT}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>',
            f'    <path d="M 26,6 Q 7,6 6,26" fill="none" stroke="{INK_INDIGO}" stroke-width="11.5" stroke-linecap="round"/>',
            f'    <path d="M 26,6 Q 7,6 6,26" fill="none" stroke="{CRIMSON_RAGE}" stroke-width="6.5" stroke-linecap="round"/>',
            f'    <path d="M -6,26 Q -7,6 -26,6" fill="none" stroke="{INK_INDIGO}" stroke-width="11.5" stroke-linecap="round"/>',
            f'    <path d="M -6,26 Q -7,6 -26,6" fill="none" stroke="{CRIMSON_RAGE}" stroke-width="6.5" stroke-linecap="round"/>',
            f'    <line x1="-26" y1="-26" x2="-33" y2="-33" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linecap="round"/>',
            f'    <line x1="26" y1="-26" x2="33" y2="-33" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linecap="round"/>',
            f'    <line x1="26" y1="26" x2="33" y2="33" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linecap="round"/>',
            f'    <line x1="-26" y1="26" x2="-33" y2="33" stroke="{INK_INDIGO}" stroke-width="2.6" stroke-linecap="round"/>',
            "  </g>",
        ])

    elif kind_norm == "shock_bolts":
        bolt_specs = [
            (-36.0, 0.88, -8.0, 4.0),
            (0.0,   1.08, 0.0,  -4.0),
            (36.0,  0.88, 8.0,  4.0),
        ]
        parts.extend([
            "  <defs>",
            f'    <linearGradient id="{uid}_bolt_lg" x1="0%" y1="0%" x2="0%" y2="100%">',
            f'      <stop offset="0%" stop-color="{GOLD_GLINT}"/>',
            f'      <stop offset="45%" stop-color="{BRIGHT_GOLD}"/>',
            f'      <stop offset="100%" stop-color="{SAFFRON_WARM}"/>',
            "    </linearGradient>",
            "  </defs>",
        ])
        for b_idx, (rot_deg, b_sc, bx, by) in enumerate(bolt_specs):
            jit = _hash_signed(b_idx, boil_step, 17) * 2.4
            parts.append(
                f'  <g transform="translate({_fmt(bx)},{_fmt(by)}) rotate({_fmt(rot_deg + jit)}) scale({_fmt(b_sc)})">'
                f'<path d="M 0,14 L -7,-6 L 2,-9 L -6,-34 L 9,-12 L 1,-8 L 6,14 Z" '
                f'fill="url(#{uid}_bolt_lg)" stroke="{INK_INDIGO}" stroke-width="2.8" stroke-linejoin="round"/>'
                f'<path d="M -2,-24 L 3,-11 L -2,-7" fill="none" stroke="{IVORY_HI}" stroke-width="1.8" stroke-linecap="round"/>'
                f"</g>"
            )
        parts.append(f'  <circle cx="-26" cy="-34" r="3.2" fill="{TEMPLE_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.6"/>')
        parts.append(f'  <circle cx="27" cy="-32" r="2.8" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.6"/>')

    elif kind_norm == "sparkle_chime":
        twinkle1 = 0.88 + 0.18 * math.sin(u * math.tau * 2.5)
        twinkle2 = 0.82 + 0.22 * math.cos(u * math.tau * 2.5 + 1.1)
        stars = [
            (0.0,   -2.0,  26.0 * twinkle1, 0.0,   BRIGHT_GOLD),
            (-24.0, -22.0, 14.0 * twinkle2, 12.0,  GOLD_GLINT),
            (25.0,  18.0,  16.0 * twinkle2, -10.0, TEMPLE_GOLD),
        ]
        for sx, sy, sr, srot, scol in stars:
            q = sr * 0.24
            d_star = (
                f"M 0,{_fmt(-sr)} Q {_fmt(q)},{_fmt(-q)} {_fmt(sr)},0 "
                f"Q {_fmt(q)},{_fmt(q)} 0,{_fmt(sr)} "
                f"Q {_fmt(-q)},{_fmt(q)} {_fmt(-sr)},0 "
                f"Q {_fmt(-q)},{_fmt(-q)} 0,{_fmt(-sr)} Z"
            )
            parts.append(
                f'  <g transform="translate({_fmt(sx)},{_fmt(sy)}) rotate({_fmt(srot)})">'
                f'<path d="{d_star}" fill="{scol}" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<circle cx="0" cy="0" r="{_fmt(sr * 0.20)}" fill="{IVORY_HI}" opacity="0.92"/>'
                f"</g>"
            )
        for dx, dy, dr in ((22.0, -22.0, 3.2), (-22.0, 20.0, 2.8), (4.0, -34.0, 2.4)):
            parts.append(
                f'  <circle cx="{_fmt(dx)}" cy="{_fmt(dy)}" r="{_fmt(dr)}" '
                f'fill="{BUTTER_CREAM}" stroke="{FOLK_OCHRE}" stroke-width="1.4"/>'
            )

    elif kind_norm == "heart_bloom":
        rise = -u * 12.0
        sway = math.sin(u * math.tau * 1.5) * 4.0
        hearts = [
            (sway,             rise,        1.05, -8.0,  LOTUS_ROSE, LOTUS_BLUSH),
            (-24.0 - sway * 0.6, rise - 22.0, 0.58, -18.0, VERMILION,  PARCHMENT),
            (24.0 + sway * 0.5,  rise - 14.0, 0.52, 16.0,  LOTUS_MID,  IVORY_HI),
        ]
        for hx, hy, hsc, hrot, hcol, hhi in hearts:
            parts.append(
                f'  <g transform="translate({_fmt(hx)},{_fmt(hy)}) rotate({_fmt(hrot)}) scale({_fmt(hsc)})">'
                f'<path d="M 0,20 C -22,6 -26,-12 -13,-20 C -5,-25 0,-18 0,-11 '
                f'C 0,-18 5,-25 13,-20 C 26,-12 22,6 0,20 Z" '
                f'fill="{hcol}" stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linejoin="round"/>'
                f'<path d="M -11,-11 C -14,-7 -13,-2 -9,1" fill="none" stroke="{hhi}" '
                f'stroke-width="3.2" stroke-linecap="round" opacity="0.88"/>'
                f"</g>"
            )

    elif kind_norm == "dizzy_spiral":
        rot_deg = u * 360.0
        spi_ink: List[str] = []
        spi_gold: List[str] = []
        steps = 46
        for i in range(steps):
            frac = i / float(steps - 1)
            ang = frac * math.tau * 2.45
            rad = 2.5 + frac * 26.0
            px = math.cos(ang) * rad
            py = math.sin(ang) * rad
            spi_ink.append(f"{'M' if i == 0 else 'L'} {_fmt(px)},{_fmt(py)}")
            px2 = math.cos(ang + 0.32) * (rad + 2.8)
            py2 = math.sin(ang + 0.32) * (rad + 2.8)
            spi_gold.append(f"{'M' if i == 0 else 'L'} {_fmt(px2)},{_fmt(py2)}")

        parts.extend([
            f'  <g transform="rotate({_fmt(rot_deg)})">',
            f'    <path d="{" ".join(spi_gold)}" fill="none" stroke="{TEMPLE_GOLD}" '
            f'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.86"/>',
            f'    <path d="{" ".join(spi_ink)}" fill="none" stroke="{INK_INDIGO}" '
            f'stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>',
            f'    <circle cx="30" cy="-6" r="3.2" fill="{BRIGHT_GOLD}" stroke="{INK_INDIGO}" stroke-width="1.5"/>',
            f'    <circle cx="-28" cy="12" r="2.6" fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="1.4"/>',
            "  </g>",
        ])

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 5. CRAYON SCRIBBLE CLOUD
# ---------------------------------------------------------------------------

def crayon_scribble_cloud(
    cx: float,
    cy: float,
    t: float = 0.5,
    scale: float = 1.0,
    tone: str = "plum_gloom",
    uid: str = "cld",
) -> str:
    """Expressive scribbled crayon storm-cloud hovering above a character or prop.

    Combines a hand-drawn grumpy cloud silhouette, wobbly tangled crayon scribble
    loops that boil with `t`, and tiny ochre lightning or gloom drops.
    Tones: `"plum_gloom"`, `"crimson_rage"`.
    """
    uid = _w3_uid(uid, 'cld')
    uid = _safe_uid(uid, "cld")
    cx = _finite(cx, 540.0)
    cy = _finite(cy, 540.0)
    u = _clamp01(t)
    sc = max(0.15, _finite(scale, 1.0))
    pal = SCRIBBLE_CLOUD_TONES.get(tone, SCRIBBLE_CLOUD_TONES["plum_gloom"])
    boil_step = _step_boil(u, 8)
    bob_y = math.sin(u * math.tau * 2.0) * 4.5 * sc

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_scribble_cloud" data-tone="{tone}" '
        f'transform="translate({_fmt(cx)},{_fmt(cy + bob_y)}) scale({_fmt(sc)})">',
        "  <defs>",
        f'    <radialGradient id="{uid}_cld_rg" cx="50%" cy="50%" r="55%">',
        f'      <stop offset="0%" stop-color="{pal["halo"]}" stop-opacity="0.34"/>',
        f'      <stop offset="70%" stop-color="{pal["body_mid"]}" stop-opacity="0.14"/>',
        f'      <stop offset="100%" stop-color="{pal["body_bot"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        f'    <linearGradient id="{uid}_cld_lg" x1="30%" y1="5%" x2="70%" y2="95%">',
        f'      <stop offset="0%" stop-color="{pal["body_top"]}"/>',
        f'      <stop offset="52%" stop-color="{pal["body_mid"]}"/>',
        f'      <stop offset="100%" stop-color="{pal["body_bot"]}"/>',
        "    </linearGradient>",
        "  </defs>",
        f'  <ellipse cx="0" cy="-2" rx="88" ry="52" fill="url(#{uid}_cld_rg)"/>',
    ]

    cloud_pts = [
        (-56.0,  10.0),
        (-66.0,  -4.0),
        (-54.0, -22.0),
        (-34.0, -28.0),
        (-16.0, -40.0),
        (8.0,   -42.0),
        (28.0,  -30.0),
        (52.0,  -26.0),
        (66.0,  -8.0),
        (58.0,   12.0),
        (36.0,   20.0),
        (10.0,   22.0),
        (-18.0,  21.0),
        (-42.0,  19.0),
    ]
    d_cloud = _wobbly_closed_path(cloud_pts, boil_step, seed=313, jitter=2.6)
    parts.append(
        f'  <path d="{d_cloud}" fill="url(#{uid}_cld_lg)" stroke="{pal["ink"]}" '
        f'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    for s_layer, (scol, sw, op, lseed) in enumerate([
        (pal["scribble_a"], 3.4, 0.88, 401),
        (pal["scribble_b"], 2.4, 0.76, 419),
        (pal["scribble_hi"], 1.7, 0.56, 433),
    ]):
        loop_pts: List[Tuple[float, float]] = []
        n_loop = 26
        for i in range(n_loop):
            frac = i / float(n_loop - 1)
            lx = -46.0 + frac * 92.0 + math.sin(frac * math.tau * 3.5 + s_layer) * 14.0
            ly = -8.0 + math.cos(frac * math.tau * 4.5 + s_layer * 1.4) * 18.0
            jx = _hash_signed(i, boil_step + lseed, 7) * 4.2
            jy = _hash_signed(i, boil_step + lseed, 13) * 4.2
            loop_pts.append((lx + jx, ly + jy))
        segs = [f"M {_fmt(loop_pts[0][0])},{_fmt(loop_pts[0][1])}"]
        for i in range(1, len(loop_pts) - 1):
            cpx, cpy = loop_pts[i]
            nx, ny = loop_pts[i + 1]
            mx = (cpx + nx) * 0.5
            my = (cpy + ny) * 0.5
            segs.append(f"Q {_fmt(cpx)},{_fmt(cpy)} {_fmt(mx)},{_fmt(my)}")
        parts.append(
            f'  <path d="{" ".join(segs)}" fill="none" stroke="{scol}" '
            f'stroke-width="{_fmt(sw)}" stroke-linecap="round" stroke-linejoin="round" opacity="{_fmt(op)}"/>'
        )

    if tone == "crimson_rage":
        flash = 0.72 + 0.28 * math.sin(u * math.tau * 4.0)
        bolts = [
            (-18.0, 18.0, 1.0,  -8.0),
            (22.0,  16.0, 0.82, 12.0),
        ]
        for bx, by, bsc, brot in bolts:
            parts.append(
                f'  <g transform="translate({_fmt(bx)},{_fmt(by)}) rotate({_fmt(brot)}) scale({_fmt(bsc)})" '
                f'opacity="{_fmt(flash)}">'
                f'<path d="M 0,0 L -9,17 L 1,17 L -8,36 L 11,13 L 1,13 L 9,0 Z" '
                f'fill="{pal["bolt"]}" stroke="{pal["ink"]}" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<path d="M 2,3 L -4,15 L 2,16 L -3,28" fill="none" stroke="{pal["bolt_core"]}" '
                f'stroke-width="1.6" stroke-linecap="round"/>'
                f"</g>"
            )
        for sp_idx, (sx, sy) in enumerate(((-58.0, -28.0), (54.0, -32.0), (6.0, -50.0))):
            sj = _hash_signed(sp_idx, boil_step, 59) * 3.0
            parts.append(
                f'  <circle cx="{_fmt(sx + sj)}" cy="{_fmt(sy - sj)}" r="3.4" '
                f'fill="{pal["drop"]}" stroke="{pal["ink"]}" stroke-width="1.6"/>'
            )
    else:
        for d_idx, dx in enumerate((-32.0, -10.0, 14.0, 34.0)):
            drop_phase = (u * 1.4 + d_idx * 0.27) % 1.0
            dy = 22.0 + drop_phase * 28.0
            dop = math.sin(drop_phase * math.pi) * 0.92
            parts.append(
                f'  <g transform="translate({_fmt(dx)},{_fmt(dy)})" opacity="{_fmt(dop)}">'
                f'<path d="M 0,-7 C 3,-2 5,2 5,5 C 5,8 3,10 0,10 C -3,10 -5,8 -5,5 C -5,2 -3,-2 0,-7 Z" '
                f'fill="{pal["drop"]}" stroke="{pal["ink"]}" stroke-width="1.8" stroke-linejoin="round"/>'
                f'<circle cx="-1.5" cy="3" r="1.2" fill="{PARCHMENT}" opacity="0.85"/>'
                f"</g>"
            )
        zap_op = 0.55 + 0.45 * abs(math.sin(u * math.tau * 3.0))
        parts.append(
            f'  <path d="M 2,18 L -5,30 L 3,30 L -3,44 L 8,27 L 1,27 L 7,18 Z" '
            f'fill="{pal["bolt"]}" stroke="{pal["ink"]}" stroke-width="2.0" '
            f'stroke-linejoin="round" opacity="{_fmt(zap_op)}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 6. WARM-INK HALFTONE CORNER-TONE OVERLAY (v44 New Preset)
# ---------------------------------------------------------------------------

def crayon_halftone_overlay(
    w: int = 1080,
    h: int = 1920,
    t: float = 0.0,
    intensity: float = 0.65,
    style: str = "shock_corners",
    tone: str = "warm_sepia_terracotta",
    seed: int = 13,
    uid: str = "htone",
    boil_fps: int = 12,
) -> str:
    """Warm-ink anime/comic halftone corner-tone overlay for dramatic shock & impact beats.

    Renders an angled 45-degree warm-ink dot screen strictly clipped to `0..w, 0..h` using
    warm sepia (`#3a2418`) and terracotta (`#b85638`) pigments — never pure black! Dot radii
    taper smoothly from bold outer corner tones to fine inner-rim stipple, stepped cleanly on
    2s (`boil_fps=12`) or 3s (`boil_fps=8`) hand-drawn boil cadence.

    Styles:
      - `"shock_corners"`: 4-corner radial halftone wedges + subtle hand-inked impact ticks
      - `"diagonal_impact"`: high-energy top-left & bottom-right opposing clash wedges
      - `"top_dread_band"`: heavy descending upper-frame screen-tone band for ominous reveals
      - `"vignette_dots"`: balanced radial comic-frame halftone border around all edges

    Tones: `"warm_sepia_terracotta"`, `"indigo_ochre"`, `"crimson_ember"`.
    """
    uid = _w3_uid(uid, "htone")
    uid = _safe_uid(uid, "htone")
    w_i = max(64, int(round(_finite(w, 1080.0))))
    h_i = max(64, int(round(_finite(h, 1920.0))))
    inten = _clamp(intensity, 0.0, 1.0)
    style_key = style if style in HALFTONE_STYLES else "shock_corners"
    tone_key = tone if tone in HALFTONE_TONES else "warm_sepia_terracotta"
    pal = HALFTONE_TONES[tone_key]
    fps = int(round(_clamp(_finite(boil_fps, 12.0), 4.0, 24.0)))
    boil_step = _step_boil(t, fps)
    seed_i = int(_finite(seed, 13.0))
    step_seed = seed_i * 41 + boil_step * 19

    if inten <= 0.001:
        return (
            f'<g id="{uid}_root" data-fx="crayon_halftone_overlay" '
            f'data-style="{style_key}" data-tone="{tone_key}"></g>'
        )

    min_dim = float(min(w_i, h_i))
    # Responsive comic dot spacing so 640x360 and 1080x1920 both read crisply
    spacing = max(10.5, min_dim / 26.0)
    max_r = spacing * 0.42
    wash_op = _clamp(0.18 * inten, 0.02, 0.28)

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_halftone_overlay" data-style="{style_key}" '
        f'data-tone="{tone_key}" data-boil="{boil_step}" data-boil-fps="{fps}">',
        "  <defs>",
        f'    <clipPath id="{uid}_clip"><rect x="0" y="0" width="{w_i}" height="{h_i}"/></clipPath>',
        f'    <radialGradient id="{uid}_cw_rg" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["corner_wash"]}" stop-opacity="{_fmt(wash_op)}"/>',
        f'      <stop offset="65%" stop-color="{pal["dot_secondary"]}" stop-opacity="{_fmt(wash_op * 0.38)}"/>',
        f'      <stop offset="100%" stop-color="{pal["dot_secondary"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
        f'  <g clip-path="url(#{uid}_clip)">',
    ]

    # Subtle warm corner ink wash under the halftone screen so dots seat into the paper
    if style_key == "shock_corners":
        corners = ((0.0, 0.0), (float(w_i), 0.0), (0.0, float(h_i)), (float(w_i), float(h_i)))
        for cx_c, cy_c in corners:
            parts.append(
                f'    <ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" '
                f'rx="{_fmt(w_i * 0.34)}" ry="{_fmt(h_i * 0.36)}" fill="url(#{uid}_cw_rg)"/>'
            )
    elif style_key == "diagonal_impact":
        for cx_c, cy_c in ((0.0, 0.0), (float(w_i), float(h_i))):
            parts.append(
                f'    <ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" '
                f'rx="{_fmt(w_i * 0.44)}" ry="{_fmt(h_i * 0.46)}" fill="url(#{uid}_cw_rg)"/>'
            )

    # Generate 45-degree rotated halftone dot lattice
    primary_dots: List[str] = []
    secondary_dots: List[str] = []
    accent_dots: List[str] = []

    cos45 = 0.7071067811865476
    sin45 = 0.7071067811865476
    diag = math.hypot(w_i, h_i)
    n_grid = int(math.ceil(diag / spacing)) + 2
    cx0 = w_i * 0.5
    cy0 = h_i * 0.5
    # Subtle 2s/3s hand-inked screen registration jitter
    boil_ox = _hash_signed(1, step_seed, 5) * (spacing * 0.14)
    boil_oy = _hash_signed(2, step_seed, 11) * (spacing * 0.14)

    for gx in range(-n_grid // 2, n_grid // 2 + 1):
        for gy in range(-n_grid // 2, n_grid // 2 + 1):
            ux = gx * spacing
            uy = gy * spacing
            px = cx0 + ux * cos45 - uy * sin45 + boil_ox
            py = cy0 + ux * sin45 + uy * cos45 + boil_oy
            if px < -max_r or px > w_i + max_r or py < -max_r or py > h_i + max_r:
                continue

            nx = px / float(w_i)
            ny = py / float(h_i)

            # Compute style-specific coverage weight in [0, 1]
            if style_key == "shock_corners":
                d_tl = math.hypot(nx / 0.40, ny / 0.44)
                d_tr = math.hypot((1.0 - nx) / 0.40, ny / 0.44)
                d_bl = math.hypot(nx / 0.40, (1.0 - ny) / 0.44)
                d_br = math.hypot((1.0 - nx) / 0.40, (1.0 - ny) / 0.44)
                d_min = min(d_tl, d_tr, d_bl, d_br)
                weight = _clamp01(1.0 - d_min)
            elif style_key == "diagonal_impact":
                d_tl = math.hypot(nx / 0.48, ny / 0.52)
                d_br = math.hypot((1.0 - nx) / 0.48, (1.0 - ny) / 0.52)
                d_min = min(d_tl, d_br)
                weight = _clamp01(1.0 - d_min)
            elif style_key == "top_dread_band":
                wave = 0.045 * math.sin(nx * math.tau * 2.5 + boil_step * 0.7)
                weight = _clamp01(1.0 - (ny + wave) / 0.44)
            else:  # vignette_dots
                dx_n = (nx - 0.5) * 2.0
                dy_n = (ny - 0.5) * 2.0
                rad_n = math.hypot(dx_n, dy_n)
                weight = _clamp01((rad_n - 0.68) / 0.66)

            if weight <= 0.06:
                continue

            idx_hash = gx * 73856093 ^ gy * 19349663
            r_jit = 0.90 + _hash01(idx_hash, step_seed, 29) * 0.22
            # Smooth halftone dot-radius ramp
            r = max_r * (weight ** 1.15) * (0.68 + 0.36 * inten) * r_jit
            if r < 1.05:
                continue

            # Subtle organic crayon-ink pebble wobble on dots
            px_j = px + _hash_signed(idx_hash, step_seed, 37) * 0.55
            py_j = py + _hash_signed(idx_hash, step_seed, 43) * 0.55
            dot = (
                f"M {_fmt(px_j - r)},{_fmt(py_j)} "
                f"a {_fmt(r)},{_fmt(r)} 0 1,0 {_fmt(2.0 * r)},0 "
                f"a {_fmt(r)},{_fmt(r)} 0 1,0 {_fmt(-2.0 * r)},0 Z"
            )
            # Outer high-weight dots use deep warm sepia; mid-transition dots use terracotta;
            # inner feathering uses occasional warm ember accent dots.
            if weight > 0.46:
                primary_dots.append(dot)
            elif weight > 0.20:
                secondary_dots.append(dot)
            else:
                if (gx + gy) % 2 == 0:
                    secondary_dots.append(dot)
                else:
                    accent_dots.append(dot)

    op_p = _clamp(0.58 * inten, 0.10, 0.72)
    op_s = _clamp(0.54 * inten, 0.10, 0.68)
    op_a = _clamp(0.42 * inten, 0.08, 0.54)

    if primary_dots:
        parts.append(f'    <path d="{" ".join(primary_dots)}" fill="{pal["dot_primary"]}" opacity="{_fmt(op_p)}"/>')
    if secondary_dots:
        parts.append(f'    <path d="{" ".join(secondary_dots)}" fill="{pal["dot_secondary"]}" opacity="{_fmt(op_s)}"/>')
    if accent_dots:
        parts.append(f'    <path d="{" ".join(accent_dots)}" fill="{pal["dot_accent"]}" opacity="{_fmt(op_a)}"/>')

    # Crisp hand-inked corner shock ticks for shock_corners & diagonal_impact
    if style_key in ("shock_corners", "diagonal_impact"):
        streak_paths: List[str] = []
        corner_dirs = (
            [(0.0, 0.0, 0.25, 1.30), (float(w_i), 0.0, 1.85, 2.90),
             (0.0, float(h_i), -1.30, -0.25), (float(w_i), float(h_i), -2.90, -1.85)]
            if style_key == "shock_corners"
            else [(0.0, 0.0, 0.20, 1.35), (float(w_i), float(h_i), -2.95, -1.80)]
        )
        for c_idx, (cx_c, cy_c, a0, a1) in enumerate(corner_dirs):
            for k in range(5):
                frac = (k + 0.5) / 5.0
                ang = a0 + (a1 - a0) * frac + _hash_signed(c_idx * 10 + k, step_seed, 53) * 0.06
                r_start = min_dim * (0.04 + _hash01(c_idx * 10 + k, seed_i, 61) * 0.04)
                r_end = min_dim * (0.14 + _hash01(c_idx * 10 + k, step_seed, 67) * 0.09)
                x0 = cx_c + math.cos(ang) * r_start
                y0 = cy_c + math.sin(ang) * r_start
                x1 = cx_c + math.cos(ang) * r_end
                y1 = cy_c + math.sin(ang) * r_end
                streak_paths.append(f"M {_fmt(x0)},{_fmt(y0)} L {_fmt(x1)},{_fmt(y1)}")
        parts.append(
            f'    <path d="{" ".join(streak_paths)}" fill="none" stroke="{pal["streak_ink"]}" '
            f'stroke-width="{_fmt(max(1.5, min_dim / 260.0))}" stroke-linecap="round" '
            f'opacity="{_fmt(_clamp(0.40 * inten, 0.08, 0.52))}"/>'
        )

    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 7. GHIBLI-STYLE RADIAL WATERCOLOR ATMOSPHERE WASH (v44 New Preset)
# ---------------------------------------------------------------------------

def crayon_watercolor_wash(
    w: int = 1080,
    h: int = 1920,
    t: float = 0.0,
    intensity: float = 0.55,
    mood: str = "warm_dusk_gold",
    focus_x: float = 0.5,
    focus_y: float = 0.42,
    seed: int = 29,
    uid: str = "wcwash",
    boil_fps: int = 8,
) -> str:
    """Soft Ghibli-style radial watercolor atmosphere wash clipped to `0..w, 0..h`.

    Layers wet-on-wet radial watercolor blooms, warm peripheral pigment pooling ("backrun"
    edges), subtle golden/saffron/crimson atmospheric glow anchored at `(focus_x, focus_y)`,
    and softly drifting temple pollen / dusk dust / battle ember motes.

    Moods:
      - `"warm_dusk_gold"`: golden-hour Ghibli dusk radiance + warm sepia-terracotta edge
      - `"saffron_temple_glow"`: devotional diya & sanctum saffron radial warmth
      - `"crimson_battle_haze"`: mythic Kurukshetra / Devi battle ember & crimson haze
      - `"twilight_incense"`: sacred dusk lavender-plum & warm parchment mist
    """
    uid = _w3_uid(uid, "wcwash")
    uid = _safe_uid(uid, "wcwash")
    w_i = max(64, int(round(_finite(w, 1080.0))))
    h_i = max(64, int(round(_finite(h, 1920.0))))
    inten = _clamp(intensity, 0.0, 1.0)
    mood_key = mood if mood in WATERCOLOR_MOODS else "warm_dusk_gold"
    pal = WATERCOLOR_MOODS[mood_key]
    fx_n = _clamp(_finite(focus_x, 0.5), 0.08, 0.92)
    fy_n = _clamp(_finite(focus_y, 0.42), 0.08, 0.92)
    tf = _finite_t(t)
    fps = int(round(_clamp(_finite(boil_fps, 8.0), 4.0, 24.0)))
    boil_step = _step_boil(tf, fps)
    seed_i = int(_finite(seed, 29.0))
    step_seed = seed_i * 43 + boil_step * 23

    if inten <= 0.001:
        return f'<g id="{uid}_root" data-fx="crayon_watercolor_wash" data-mood="{mood_key}"></g>'

    scale_r = _clamp(min(w_i, h_i) / 720.0, 0.55, 1.65)
    # Gentle breathing warmth on stepped boil cadence
    breath = 1.0 + 0.06 * math.sin((boil_step / float(fps)) * math.tau)
    core_op = _clamp(0.24 * inten * breath, 0.03, 0.36)
    mid_op = _clamp(0.18 * inten, 0.02, 0.28)
    outer_op = _clamp(0.28 * inten, 0.04, 0.42)
    vig_op = _clamp(0.32 * inten, 0.04, 0.46)
    bloom_op = _clamp(0.22 * inten, 0.03, 0.34)

    fx_pct = f"{fx_n * 100.0:.1f}%"
    fy_pct = f"{fy_n * 100.0:.1f}%"

    parts: List[str] = [
        f'<g id="{uid}_root" data-fx="crayon_watercolor_wash" data-mood="{mood_key}" '
        f'data-boil="{boil_step}" data-boil-fps="{fps}">',
        "  <defs>",
        f'    <clipPath id="{uid}_clip"><rect x="0" y="0" width="{w_i}" height="{h_i}"/></clipPath>',
        # Primary radial watercolor wash anchored at focus point
        f'    <radialGradient id="{uid}_main_rg" cx="{fx_pct}" cy="{fy_pct}" r="74%" fx="{fx_pct}" fy="{fy_pct}">',
        f'      <stop offset="0%" stop-color="{pal["core"]}" stop-opacity="{_fmt(core_op)}"/>',
        f'      <stop offset="38%" stop-color="{pal["mid"]}" stop-opacity="{_fmt(mid_op)}"/>',
        f'      <stop offset="76%" stop-color="{pal["outer"]}" stop-opacity="{_fmt(outer_op)}"/>',
        f'      <stop offset="100%" stop-color="{pal["vignette"]}" stop-opacity="{_fmt(vig_op)}"/>',
        "    </radialGradient>",
        # Wet-on-wet pigment bloom gradients
        f'    <radialGradient id="{uid}_bloom_a" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["bloom_a"]}" stop-opacity="{_fmt(bloom_op)}"/>',
        f'      <stop offset="68%" stop-color="{pal["bloom_a"]}" stop-opacity="{_fmt(bloom_op * 0.40)}"/>',
        f'      <stop offset="100%" stop-color="{pal["bloom_a"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        f'    <radialGradient id="{uid}_bloom_b" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{pal["bloom_b"]}" stop-opacity="{_fmt(bloom_op * 0.92)}"/>',
        f'      <stop offset="64%" stop-color="{pal["bloom_b"]}" stop-opacity="{_fmt(bloom_op * 0.34)}"/>',
        f'      <stop offset="100%" stop-color="{pal["bloom_b"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
        f'  <g clip-path="url(#{uid}_clip)">',
        # Layer 1: Primary Ghibli radial atmosphere wash
        f'    <rect x="0" y="0" width="{w_i}" height="{h_i}" fill="url(#{uid}_main_rg)"/>',
    ]

    # Layer 2: Asymmetric wet-on-wet watercolor blooms (5 organic overlapping puddles)
    bloom_specs = [
        (0.14, 0.16, 0.34, 0.30, f"{uid}_bloom_a"),
        (0.86, 0.20, 0.32, 0.32, f"{uid}_bloom_b"),
        (0.82, 0.84, 0.38, 0.30, f"{uid}_bloom_a"),
        (0.16, 0.82, 0.35, 0.32, f"{uid}_bloom_b"),
        (fx_n, fy_n, 0.28, 0.26, f"{uid}_bloom_a"),
    ]
    for b_idx, (bx_n, by_n, rx_n, ry_n, grad_id) in enumerate(bloom_specs):
        bx = bx_n * w_i + _hash_signed(b_idx, step_seed, 11) * 8.0 * scale_r
        by = by_n * h_i + _hash_signed(b_idx, step_seed, 17) * 8.0 * scale_r
        brx = rx_n * w_i * (0.94 + _hash01(b_idx, seed_i, 23) * 0.16)
        bry = ry_n * h_i * (0.94 + _hash01(b_idx, seed_i, 29) * 0.16)
        parts.append(
            f'    <ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
            f'fill="url(#{grad_id})"/>'
        )

    # Layer 3: Subtle hand-painted watercolor backrun / pigment-pooling cauliflower rims
    backrun_op = _clamp(0.125 * inten, 0.02, 0.20)
    for r_idx, (cx_n, cy_n, rx_n, ry_n) in enumerate((
        (0.12, 0.14, 0.26, 0.24),
        (0.88, 0.86, 0.28, 0.25),
        (fx_n, fy_n, 0.36, 0.34),
    )):
        rcx = cx_n * w_i
        rcy = cy_n * h_i
        rrx = rx_n * w_i
        rry = ry_n * h_i
        r_pts: List[Tuple[float, float]] = []
        n_ring = 18
        for k in range(n_ring):
            ang = (k / float(n_ring)) * math.tau
            wob = 1.0 + 0.09 * math.sin(ang * 3.0 + r_idx * 1.7) + 0.06 * math.cos(ang * 5.0 - r_idx)
            r_pts.append((rcx + math.cos(ang) * rrx * wob, rcy + math.sin(ang) * rry * wob))
        d_rim = _wobbly_closed_path(r_pts, boil_step, seed=seed_i + 601 + r_idx * 31, jitter=5.0 * scale_r)
        parts.append(
            f'    <path d="{d_rim}" fill="none" stroke="{pal["backrun"]}" '
            f'stroke-width="{_fmt(2.2 * scale_r)}" stroke-linecap="round" '
            f'stroke-dasharray="{_fmt(24.0 * scale_r)} {_fmt(10.0 * scale_r)} {_fmt(12.0 * scale_r)} {_fmt(8.0 * scale_r)}" '
            f'opacity="{_fmt(backrun_op)}"/>'
        )

    # Layer 4: Drifting warm atmospheric pollen / incense / ember motes
    n_motes = 18
    for m_idx in range(n_motes):
        base_u = (m_idx * 0.61803398875 + _hash01(m_idx, seed_i, 71) * 0.14) % 1.0
        base_v = (_hash01(m_idx, seed_i, 79) - tf * (0.14 + _hash01(m_idx, seed_i, 83) * 0.14)) % 1.0
        sway_x = math.sin(tf * math.tau + m_idx * 1.3) * 10.0 * scale_r
        mx = base_u * w_i + sway_x
        my = base_v * h_i
        mr = (1.8 + _hash01(m_idx, seed_i, 89) * 3.2) * scale_r
        twinkle = 0.55 + 0.45 * math.sin(tf * math.tau * 2.0 + m_idx * 0.9)
        mop = _clamp(0.56 * inten * twinkle, 0.08, 0.72)
        parts.append(
            f'    <circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{pal["mote"]}" stroke="{pal["mote_rim"]}" '
            f'stroke-width="{_fmt(0.9 * scale_r)}" opacity="{_fmt(mop)}"/>'
        )

    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Module Registry & Structured USAGE_NOTES (Kit v44.0.0)
# ---------------------------------------------------------------------------

CRAYON_GRAIN_FX: Dict[str, Callable[..., str]] = {
    "crayon_paper_grain_overlay": crayon_paper_grain_overlay,
    "crayon_hand_boil_aura": crayon_hand_boil_aura,
    "crayon_chalk_dust_puff": crayon_chalk_dust_puff,
    "crayon_emote_pop": crayon_emote_pop,
    "crayon_scribble_cloud": crayon_scribble_cloud,
    "crayon_halftone_overlay": crayon_halftone_overlay,
    "crayon_watercolor_wash": crayon_watercolor_wash,
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_crayon_grain",
    "version": __version__,
    "palette_contract": (
        "100% warm grainy Shin-chan / Ghibli crayon palette: 0 pure black, "
        "0 pure white, 0 neon RGB, 0 cold cyan (175-205 deg S>0.55). "
        "Halftone and vignette darks use warm sepia (#3a2418), sepia-umber (#2c1d12), "
        "terracotta (#b85638), and indigo ink (#2a1f45)."
    ),
    "recommended_stacking_order": [
        "1. Backdrop & Characters",
        "2. crayon_watercolor_wash (soft radial mood & wet-on-wet atmospheric bloom)",
        "3. Character FX: crayon_hand_boil_aura / crayon_chalk_dust_puff / crayon_emote_pop / crayon_scribble_cloud",
        "4. crayon_halftone_overlay (optional dramatic shock/impact corner-tone beat)",
        "5. crayon_paper_grain_overlay (top-most handmade paper boil, fibers & warm-sepia vignette)",
    ],
    "functions": {
        "crayon_paper_grain_overlay": {
            "purpose": "6-layer handmade rag-paper boil, dry-brush wax-crayon tooth, pulp fibers, and warm-sepia vignette.",
            "tones": tuple(GRAIN_TONES.keys()),
            "boil_fps_guide": "8 = authentic anime 3s hold (Ghibli warmth); 12 = crisp 2s energy at 24fps.",
            "defaults": {"intensity": 0.22, "tone": "parchment", "boil_fps": 8, "vignette_strength": 1.0},
        },
        "crayon_halftone_overlay": {
            "purpose": "Warm-ink 45-deg comic halftone corner-tone overlays for shock, clash, and dramatic reveal beats.",
            "styles": HALFTONE_STYLES,
            "tones": tuple(HALFTONE_TONES.keys()),
            "defaults": {"intensity": 0.65, "style": "shock_corners", "tone": "warm_sepia_terracotta", "boil_fps": 12},
        },
        "crayon_watercolor_wash": {
            "purpose": "Ghibli-style radial watercolor atmosphere washes with wet-on-wet blooms, backrun rims, and warm motes.",
            "moods": tuple(WATERCOLOR_MOODS.keys()),
            "defaults": {"intensity": 0.55, "mood": "warm_dusk_gold", "focus_x": 0.5, "focus_y": 0.42, "boil_fps": 8},
        },
        "crayon_hand_boil_aura": {
            "purpose": "Wobbly double-stroke hand-drawn character boil outline & tremble brackets.",
            "styles": tuple(BOIL_STYLES.keys()),
        },
        "crayon_chalk_dust_puff": {
            "purpose": "2.5D hand-drawn crayon-chalk smoke/dust puff clouds for landings, dashes, and poofs.",
            "tones": tuple(PUFF_TONES.keys()),
        },
        "crayon_emote_pop": {
            "purpose": "6 classic Shin-chan/anime emotional pop markers attachable near characters or props.",
            "kinds": EMOTE_KINDS,
        },
        "crayon_scribble_cloud": {
            "purpose": "Tangled crayon storm-cloud hovering above frustrated heroes or scheming Asuras.",
            "tones": tuple(SCRIBBLE_CLOUD_TONES.keys()),
        },
    },
}
