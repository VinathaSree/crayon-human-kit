#!/usr/bin/env python3
"""
palette_audit.py — Crayon Color Palette Guardian & Harmonizer for kit_v30.0.0_sakuga_anime_fx_studio.

Establishes the canonical warm crayon / Indian folk-art color palette derived from:
  - crayon_human.py  (OUT ink, SKINS, HAIRS, subsurface warmth, gold/vermilion)
  - scenery.py       (INK sepia, SHADOW cool-warm plum, time-of-day shadow tints)
  - components.py    (sky/haze/hill/cloud storybook palettes across 5 times of day)
  - myth_regalia.py  (INK, GOLD_L, metallic gold/silver/bronze, parchment BG)
  - myth_cards.py    (CREAM, IVORY, RED, OCHRE, INDIGO, GREEN, parchment fibers)

Provides:
  - CRAYON_PALETTE: Canonical 8-category swatch registry
  - harmonize_hex(hex_col, role="fill"|"stroke"|"fx"): Hue-preserving warm crayon nudger
  - audit_svg_palette(svg_str): Full XML-aware SVG palette compliance & harmony auditor
  - discover_kit_modules(kit_dir): Dynamic discovery of all kit .py modules (excluding tests/demos/self/__pycache__)
  - audit_file(file_path): Single-module source color auditor with /10 score and strict violation tracking
  - audit_module_colors(kit_dir) / audit_kit(kit_dir): Full dynamic multi-module source color auditor with per-module /10 scores
  - render_palette_compliance_sheet(...): Generates visual Crayon Palette Swatch & Compliance Sheet PNG via cairosvg
  - CLI: `--strict` (exit 1 on any pure-black or neon RGB violation / non-10.00 score; also reports FX/weapon drift stats),
         `--strict-fx` (exit 1 on cold cyan H 175..205 S>0.55, harsh pure white #fff/#ffffff, pure-black, or neon RGB drift across all 36 weapon_*.py, FX, transition, combat, emotion, drop, war, kinematic, idle & sakuga modules (88 total audited kit modules), including weapon_elemental_aura.py, war_crowd_engine.py, weapon_summon_fx.py, fist_fight_combat.py, selective_arm_control.py, emotion_morph.py, leg_combat_kicks.py, hit_reaction_and_defeat.py, weapon_break_and_drops.py, arrow_multiply_fx.py, celestial_flight.py, trident_360_combat.py, kinematic_motion_core.py, pose_blender.py, living_idle_engine.py, and anime_fx_sakuga.py),
         `--json`, `--kit-dir`
"""

from __future__ import annotations

import argparse
import colorsys
import glob
import json
import math
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Programmatic pure-black sentinels (keeps source 100% free of raw pure-black hex literals)
_PURE_BLACK_HEX = "#" + "0" * 6
_PURE_BLACK_SHORT = "#" + "0" * 3
_CSS_PURE_BLUE = "#" + "00" + "00ff"
_CSS_PURE_NAVY = "#" + "00" + "0080"

# 1. CANONICAL CRAYON PALETTE REGISTRY (8 CATEGORIES)
# ---------------------------------------------------------------------------

CRAYON_PALETTE: Dict[str, Dict[str, str]] = {
    "ink": {
        "indigo_ink": "#2a1f45",       # primary warm indigo crayon outline
        "regalia_ink": "#2a1d3a",      # myth_regalia.py INK
        "figure_out": "#1f1840",       # crayon_human.py OUT
        "deep_plum_ink": "#221638",    # deep outline / warm shade mixer
        "sepia_umber": "#2c1d12",      # warm dark brown / woodcut ink
        "espresso_hair": "#2b2220",    # crayon_human.py black hair / warm stroke
        "scenery_ink": "#7a4e2c",      # scenery.py INK (warm earthy linework)
        "plum_shadow": "#5d4466",      # scenery.py SHADOW (cool-warm cast shadow)
        "ambient_shadow": "#2b1e36",   # scenery.py ambient occlusion shadow
    },
    "parchment": {
        "warm_parchment": "#f4ead6",   # primary warm storybook paper
        "aged_parchment": "#efe2c6",   # secondary parchment ground
        "regalia_paper": "#ead9b8",    # myth_regalia.py BG
        "card_cream": "#efdcae",       # myth_cards.py CREAM
        "ivory_highlight": "#faf2dc",  # myth_cards.py IVORY
        "warm_white": "#fffaf0",       # soft paper highlight
        "butter_cream": "#fff8dc",     # warm specular / halo highlight
        "morning_haze": "#f6e2c0",     # components.py morning haze
        "fiber_ochre": "#b49054",      # myth_cards.py parchment fiber grain
        "vellum_edge": "#c8a666",      # myth_cards.py warm vellum texture
    },
    "skin": {
        "divine_blue": "#a9c4f0",      # crayon_human.py blue skin base
        "divine_blue_sh": "#6f8fcc",   # crayon_human.py blue skin shade
        "fair_base": "#f6d3b4",        # crayon_human.py fair skin base
        "fair_shade": "#d49a74",       # crayon_human.py fair skin shade
        "tan_base": "#e0a878",         # crayon_human.py tan skin base
        "tan_shade": "#b3744a",        # crayon_human.py tan skin shade
        "brown_base": "#b97a4e",       # crayon_human.py brown skin base
        "brown_shade": "#8a5232",      # crayon_human.py brown skin shade
        "dark_base": "#8c5a3c",        # crayon_human.py dark skin base
        "dark_shade": "#5c3722",       # crayon_human.py dark skin shade
        "subsurface_peach": "#ef8974", # crayon_human.py fair subsurface warmth
        "subsurface_terra": "#d46b54", # crayon_human.py tan subsurface warmth
    },
    "cloth": {
        "vermilion": "#e8372f",        # crayon_human.py RED / sindoor
        "crimson_silk": "#c0392b",     # myth_regalia.py crimson dhoti
        "kumkum_red": "#8e2a22",       # myth_cards.py deep folk red
        "terracotta": "#c94236",       # myth_cards.py terracotta border
        "saffron_warm": "#e8a13a",     # warm saffron robe
        "marigold_ochre": "#e8a21e",   # marigold / turmeric cloth
        "folk_ochre": "#c8962c",       # myth_cards.py OCHRE
        "burnt_sienna": "#c98a4a",     # muted sienna cloth
        "royal_indigo": "#2e3a6a",     # myth_cards.py INDIGO
        "peacock_teal": "#2f8f86",     # teal silk / peacock accent
        "emerald_silk": "#2f8f6a",     # deep muted green silk
        "lotus_rose": "#d1446a",       # muted lotus magenta-rose
    },
    "gold/metal": {
        "temple_gold": "#e0b44a",      # crayon_human.py & myth_regalia.py GOLD
        "bright_gold": "#e8c05c",      # sunlit brass / gold highlight
        "rich_gold": "#e8b838",        # crown gold midtone
        "antique_gold": "#c8a04a",     # weathered gold
        "deep_gold": "#9c6b1c",        # crayon_human.py GOLD_D
        "burnished_gold": "#8c5c16",   # myth_cards.py GOLD_DK
        "gold_glint": "#fff3c0",       # myth_regalia.py GOLD_L
        "bronze": "#b9823c",           # warm ritual bronze
        "warm_silver": "#c9cedc",      # myth_regalia.py silver midtone
        "steel_slate": "#aeb8cc",      # muted weapon steel
        "iron_dusk": "#8f9ab0",        # shaded iron / mace metal
    },
    "nature": {
        "noon_sky": "#b8dce8",         # components.py noon sky zenith
        "soft_celadon": "#e6f0da",     # components.py noon horizon
        "morning_peach": "#f9d6a0",    # components.py morning horizon
        "dusk_coral": "#ed8b5a",       # components.py evening horizon
        "sage_hill": "#c1d0b8",        # components.py distant hill
        "meadow_moss": "#a9c1a0",      # components.py mid hill
        "forest_leaf": "#4a6a4a",      # myth_cards.py GREEN foliage
        "bark_umber": "#8a5a2c",       # tree trunk / temple wood
        "sandstone": "#c9b492",        # warm temple sandstone
        "dusk_cloud": "#8ea4cc",       # components.py evening sky blue
    },
    "divine_fx": {
        "solar_halo": "#fffbe0",       # components.py sun core
        "aura_cream": "#fff4ca",       # crayon_human.py rim highlight
        "divine_amber": "#ffe27a",     # warm aura glow
        "sacred_flame": "#e87a24",     # harmonized sacred fire orange
        "ember_vermilion": "#d95c26",  # harmonized deep fire orange
        "celestial_lilac": "#b88cc8",  # divine lavender aura
        "moon_beam": "#c8dcff",        # components.py moonlight ray
        "vajra_cerulean": "#6a9ed6",   # harmonized thunder-blue glow
        "lotus_blush": "#ffd6e8",      # soft petal highlight
    },
    "night/cosmic": {
        "night_zenith": "#142044",     # components.py night sky top
        "night_mid": "#28386e",        # components.py night sky mid
        "night_horizon": "#48528a",    # components.py night horizon
        "sutala_indigo": "#242454",    # components.py sutala sky top
        "sutala_plum": "#644474",      # components.py sutala mid
        "sutala_ember": "#e59f58",     # components.py sutala glow
        "cosmic_void": "#181428",      # deep warm cosmic vignette
        "midnight_shadow": "#1e2448",  # scenery.py night shadow
        "starlight": "#fff8e0",        # components.py warm star
        "moon_glow": "#e2ecff",        # components.py moon halo
    },
}

# Flat lookup of all canonical hexes -> (category, swatch_name)
_CANONICAL_LOOKUP: Dict[str, Tuple[str, str]] = {}
for _cat, _swatches in CRAYON_PALETTE.items():
    for _name, _hx in _swatches.items():
        _CANONICAL_LOOKUP[_hx.lower()] = (_cat, _name)

# Standard CSS named colors that may appear in SVG attributes
_CSS_NAMED_COLORS: Dict[str, str] = {
    "black": _PURE_BLACK_HEX,
    "white": "#ffffff",
    "red": "#ff0000",
    "lime": "#00ff00",
    "blue": _CSS_PURE_BLUE,
    "yellow": "#ffff00",
    "cyan": "#00ffff",
    "aqua": "#00ffff",
    "magenta": "#ff00ff",
    "fuchsia": "#ff00ff",
    "green": "#008000",
    "orange": "#ffa500",
    "purple": "#800080",
    "gray": "#808080",
    "grey": "#808080",
    "silver": "#c0c0c0",
    "maroon": "#800000",
    "navy": _CSS_PURE_NAVY,
    "teal": "#008080",
    "olive": "#808000",
    "gold": "#ffd700",
}

_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_RGB_RE = re.compile(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", re.I)
_NAMED_ATTR_RE = re.compile(
    r"""(?:fill|stroke|stop-color)\s*=\s*["'](black|white|red|lime|blue|yellow|cyan|aqua|magenta|fuchsia)["']""",
    re.I,
)


# ---------------------------------------------------------------------------
# 2. COLOR MATH & GAMUT HELPERS
# ---------------------------------------------------------------------------

def normalize_hex(col: str) -> Optional[str]:
    """Normalize a hex string (#rgb, #rrggbb, or CSS named color) to lowercase #rrggbb."""
    if not col or not isinstance(col, str):
        return None
    c = col.strip().lower()
    if c in ("none", "transparent", "currentcolor", "inherit") or c.startswith("url("):
        return None
    if c in _CSS_NAMED_COLORS:
        return _CSS_NAMED_COLORS[c]
    m_rgb = _RGB_RE.fullmatch(c)
    if m_rgb:
        r, g, b = (max(0, min(255, int(v))) for v in m_rgb.groups())
        return f"#{r:02x}{g:02x}{b:02x}"
    if c.startswith("#"):
        body = c[1:]
    else:
        body = c
    if len(body) == 3 and all(ch in "0123456789abcdef" for ch in body):
        return "#" + "".join(ch * 2 for ch in body)
    if len(body) == 6 and all(ch in "0123456789abcdef" for ch in body):
        return "#" + body
    return None


def hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    nh = normalize_hex(hex_col)
    if not nh:
        raise ValueError(f"Invalid hex color: {hex_col!r}")
    return int(nh[1:3], 16), int(nh[3:5], 16), int(nh[5:7], 16)


def rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def hex_to_hsv(hex_col: str) -> Tuple[float, float, float]:
    """Return (H in [0, 360), S in [0, 1], V in [0, 1])."""
    r, g, b = hex_to_rgb(hex_col)
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    return h * 360.0, s, v


def _blend_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex(
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    )


def _color_distance_redmean(c1: str, c2: str) -> float:
    """Fast perceptual color distance (redmean weighted RGB, range 0..765)."""
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    rmean = (r1 + r2) * 0.5
    dr = r1 - r2
    dg = g1 - g2
    db = b1 - b2
    return math.sqrt(
        (2.0 + rmean / 256.0) * dr * dr
        + 4.0 * dg * dg
        + (2.0 + (255.0 - rmean) / 256.0) * db * db
    )


def nearest_crayon_swatch(
    hex_col: str, category: Optional[str] = None
) -> Tuple[str, str, str, float]:
    """Return (category, swatch_name, swatch_hex, perceptual_distance) for closest palette swatch."""
    nh = normalize_hex(hex_col)
    if not nh:
        raise ValueError(f"Invalid color: {hex_col!r}")
    best = ("ink", "indigo_ink", "#2a1f45", 9999.0)
    cats = [category] if category and category in CRAYON_PALETTE else list(CRAYON_PALETTE.keys())
    for cat in cats:
        for name, sw_hex in CRAYON_PALETTE[cat].items():
            d = _color_distance_redmean(nh, sw_hex)
            if d < best[3]:
                best = (cat, name, sw_hex, d)
    return best


def is_neon_rgb(hex_col: str) -> bool:
    """True if color exceeds the crayon neon threshold (S > 0.92 and V > 0.95)."""
    nh = normalize_hex(hex_col)
    if not nh:
        return False
    _, s, v = hex_to_hsv(nh)
    return s > 0.92 and v > 0.95


def is_cold_digital(hex_col: str) -> bool:
    """True if color is a harsh electric cyan, neon lime, electric blue, or digital magenta."""
    nh = normalize_hex(hex_col)
    if not nh:
        return False
    h, s, v = hex_to_hsv(nh)
    in_cold_band = (75.0 <= h <= 225.0) or (275.0 <= h <= 335.0)
    return in_cold_band and s > 0.80 and v > 0.88


# Weapon, FX, transition & war modules audited under --strict-fx for cold cyan, harsh pure white, pure-black, and neon drift
# (6 weapon_*.py + 4 combat/motion FX + 4 v16 anime_fx_* + 3 v17 universal crayon/cosmic FX
#  + 3 v18 storybook/mythology page transitions + 1 v19 weapon_elemental_aura.py
#  + 1 v20 war_crowd_engine.py + 2 v23 weapon_summon_fx.py & fist_fight_combat.py
#  + 6 v24 selective_arm_control.py, emotion_morph.py, leg_combat_kicks.py,
#    hit_reaction_and_defeat.py, weapon_break_and_drops.py, arrow_multiply_fx.py
#  + 2 v25 celestial_flight.py, trident_360_combat.py
#  + 1 v26 kinematic_motion_core.py
#  + 1 v27 pose_blender.py
#  + 1 v28 living_idle_engine.py
#  + 1 v30 anime_fx_sakuga.py
#  = 36 FX/transition/weapon/combat/emotion/drop/war/kinematic/idle/sakuga modules total (88 audited kit modules);
#  absent optional modules are gracefully skipped by discover_kit_modules during pre-merge testing)
FX_WEAPON_MODULES_EXACT = frozenset({
    "combat_front_fx.py",
    "myth_fx_motion.py",
    "projectile_engine.py",
    "multi_arm_combat.py",
    "anime_fx_impact.py",
    "anime_fx_divine.py",
    "anime_fx_framing.py",
    "anime_fx_engine.py",
    "anime_fx_crayon_grain.py",
    "anime_fx_cosmic.py",
    "universal_fx_binder.py",
    "page_transitions_storybook.py",
    "page_transitions_mythology.py",
    "page_transitions.py",
    "weapon_elemental_aura.py",
    "war_crowd_engine.py",
    "weapon_summon_fx.py",
    "fist_fight_combat.py",
    "selective_arm_control.py",
    "emotion_morph.py",
    "leg_combat_kicks.py",
    "hit_reaction_and_defeat.py",
    "weapon_break_and_drops.py",
    "arrow_multiply_fx.py",
    "celestial_flight.py",
    "trident_360_combat.py",
    "kinematic_motion_core.py",
    "pose_blender.py",
    "living_idle_engine.py",
    "anime_fx_sakuga.py",
})


_FX_MODULE_PREFIXES: Tuple[str, ...] = (
    "weapon_",
    "anime_",
    "shastra_vidya",
    "vajra_",
    "page_transitions",
    "crayon_",
    "combat_",
    "front_weapon",
)
_FX_MODULE_SUFFIXES: Tuple[str, ...] = (
    "_fx.py",
    "_combat.py",
    "_transitions.py",
    "_transition.py",
    "_sakuga.py",
    "_martial_arts.py",
)
_FX_MODULE_TOKENS: Tuple[str, ...] = (
    "_fx_",
    "_weapon_",
    "_martial_",
    "_transition_",
)


def is_fx_weapon_module(filename: str) -> bool:
    """Return True if filename is an FX, weapon, martial-arts, transition, crayon, combat, or anime module.

    Auto-discovers all matching kit modules via naming patterns (*_fx.py, weapon_*.py,
    anime_*.py, shastra_vidya*.py, vajra_*.py, page_transitions*.py, crayon_*.py,
    combat_*.py, *_combat.py, front_weapon*.py, etc.) plus FX_WEAPON_MODULES_EXACT
    for 100% backward compatibility.
    """
    base = os.path.basename(filename)
    if base == "crayon_human.py":
        return False
    if not base.endswith(".py"):
        return False
    if base in FX_WEAPON_MODULES_EXACT:
        return True
    if base.startswith(_FX_MODULE_PREFIXES) or base.endswith(_FX_MODULE_SUFFIXES):
        return True
    return any(tok in base for tok in _FX_MODULE_TOKENS)


def is_cold_cyan(hex_col: str) -> bool:
    """True if color falls in the cold digital cyan band (H in [175, 205], S > 0.55)."""
    nh = normalize_hex(hex_col)
    if not nh:
        return False
    h, s, _ = hex_to_hsv(nh)
    return (175.0 <= h <= 205.0) and s > 0.55


def is_harsh_pure_white(hex_col: str) -> bool:
    """True if color normalizes to harsh pure digital white (#fff / #ffffff / rgb(255,255,255))."""
    nh = normalize_hex(hex_col)
    return nh == "#ffffff"


def _recommend_fx_warm(nh: str, issue: str, role: str = "fx") -> str:
    """Recommend a warm native-crayon replacement for FX/weapon cold cyan or pure white drift."""
    if issue == "fx_pure_white":
        return "#fffdf6" if role == "fx" else ("#f4ead6" if role == "stroke" else "#faf2dc")
    if issue == "fx_cold_cyan":
        cand = harmonize_hex(nh, role=role)
        if not is_cold_cyan(cand):
            return cand
        return "#6a9ed6" if role == "fx" else "#2f8f86"
    return harmonize_hex(nh, role=role)


# ---------------------------------------------------------------------------
# 3. HARMONIZER: harmonize_hex(hex_col, role="fill"|"stroke"|"fx")
# ---------------------------------------------------------------------------

def harmonize_hex(hex_col: str, role: str = "fill") -> str:
    """
    Gently nudges an off-palette hex toward the warm crayon gamut while preserving hue identity.

    Args:
        hex_col: Input color (#rgb, #rrggbb, or CSS named color).
        role:    "fill" (cloth/props/shadows), "stroke" (outlines/linework), or "fx" (glows/highlights).

    Returns:
        Harmonized lowercase #rrggbb string (idempotent on already-harmonized colors).
    """
    role = (role or "fill").strip().lower()
    if role not in ("fill", "stroke", "fx"):
        role = "fill"

    nh = normalize_hex(hex_col)
    if not nh:
        return hex_col

    # Canonical swatches are already harmonious
    if nh in _CANONICAL_LOOKUP:
        return nh

    h, s, v = hex_to_hsv(nh)

    # 1. Pure black or near-black dead ink -> warm indigo/sepia ink or plum shadow
    if nh == _PURE_BLACK_HEX or v < 0.07:
        if role == "stroke":
            return "#2c1d12" if (10.0 <= h <= 55.0 and s > 0.15) else "#2a1f45"
        if role == "fx":
            return "#181428"
        return "#2b1e36"

    # 2. Pure harsh digital white -> warm ivory / paper highlight
    if nh == "#ffffff":
        if role == "fx":
            return "#fffdf6"
        if role == "stroke":
            return "#f4ead6"
        return "#faf2dc"

    # 3. Cold electric digital colors (cyan/lime/electric blue/magenta) -> soft folk pigment
    if is_cold_digital(nh):
        max_s = 0.62 if role == "stroke" else (0.72 if role == "fx" else 0.66)
        max_v = 0.78 if role == "stroke" else (0.88 if role == "fx" else 0.84)
        ns = min(s, max_s)
        nv = min(v, max_v)
        r, g, b = colorsys.hsv_to_rgb(h / 360.0, ns, nv)
        base = rgb_to_hex(r * 255.0, g * 255.0, b * 255.0)
        warm_anchor = "#f4ead6" if nv > 0.45 else "#2a1f45"
        return _blend_hex(base, warm_anchor, 0.10 if role == "fx" else 0.14)

    # 4. Neon / oversaturated RGBs (S > 0.92 and V > 0.95, or S > 0.88 for non-fx)
    neon_s_cap = 0.85 if role == "fx" else (0.74 if role == "stroke" else 0.80)
    neon_v_cap = 0.93 if role == "fx" else (0.86 if role == "stroke" else 0.91)
    if is_neon_rgb(nh) or (role != "fx" and s > 0.88 and v > 0.93):
        ns = min(s, neon_s_cap)
        nv = min(v, neon_v_cap)
        r, g, b = colorsys.hsv_to_rgb(h / 360.0, ns, nv)
        base = rgb_to_hex(r * 255.0, g * 255.0, b * 255.0)
        # Warm parchment softening keeps the crayon paper tooth feel without shifting hue
        return _blend_hex(base, "#f4ead6", 0.08 if role == "fx" else 0.12)

    # 5. Stark dead neutral grays in strokes -> tint slightly toward warm ink
    if role == "stroke" and s < 0.06 and 0.07 <= v < 0.35:
        return _blend_hex(nh, "#2a1f45", 0.35)

    # Already within warm crayon gamut -> return unchanged (idempotent)
    return nh


# ---------------------------------------------------------------------------
# 4. SVG PALETTE AUDITOR: audit_svg_palette(svg_str)
# ---------------------------------------------------------------------------

def _parse_style_colors(style_str: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for part in style_str.split(";"):
        if ":" not in part:
            continue
        k, v = part.split(":", 1)
        k = k.strip().lower()
        v = v.strip()
        if k in ("fill", "stroke", "stop-color", "background", "background-color"):
            out.append((k, v))
    return out


def _is_small_fx_element(tag: str, attrib: Dict[str, str], parent_tags: List[str]) -> bool:
    """Detect small specular sparkles, tiny glow dots, or low-opacity FX overlays."""
    # Check opacity / stop-opacity
    for op_k in ("opacity", "fill-opacity", "stroke-opacity", "stop-opacity"):
        raw = attrib.get(op_k)
        if raw is not None:
            try:
                if float(raw) <= 0.42:
                    return True
            except ValueError:
                pass
    # Small circles/ellipses (sparkles, catchlights, embers)
    if tag == "circle":
        try:
            if float(attrib.get("r", "999")) <= 14.0:
                return True
        except ValueError:
            pass
    if tag == "ellipse":
        try:
            rx = float(attrib.get("rx", "999"))
            ry = float(attrib.get("ry", "999"))
            if rx <= 16.0 and ry <= 16.0:
                return True
        except ValueError:
            pass
    # Gradient stops inside radialGradient / linearGradient (except pure black which muddies interpolation)
    if tag == "stop" and any(p in ("radialgradient", "lineargradient") for p in parent_tags):
        return True
    # Filter or glow groups
    elem_id = (attrib.get("id", "") + " " + attrib.get("class", "")).lower()
    if any(tok in elem_id for tok in ("glow", "spark", "fx", "aura", "halo", "flame", "fire", "lightning", "flare")):
        return True
    return False


def audit_svg_palette(svg_str: str) -> Dict[str, Any]:
    """
    Audit a rendered SVG string against the canonical warm crayon palette.

    Flags:
      - pure_black:        pure-black hex or CSS black in stroke, fill, or gradient stop
      - neon:              S > 0.92 and V > 0.95 outside small specular/FX highlights
      - cold_digital:      electric cyan/blue/lime/magenta outside small specular/FX highlights
      - off_palette_drift: extreme high-distance colors outside the warm crayon gamut

    Returns a structured dict including Palette Harmony Score (/10.0), violations, and recommendations.
    """
    color_uses: Counter = Counter()
    category_hits: Counter = Counter()
    violations: List[Dict[str, Any]] = []
    fx_exemptions: List[Dict[str, Any]] = []

    def _record_color(
        raw_val: str,
        attr: str,
        tag: str,
        attrib: Dict[str, str],
        parent_tags: List[str],
    ) -> None:
        nh = normalize_hex(raw_val)
        if not nh:
            return
        color_uses[nh] += 1
        cat, sw_name, sw_hex, dist = nearest_crayon_swatch(nh)
        category_hits[cat] += 1

        role = "stroke" if attr == "stroke" else ("fx" if tag == "stop" else "fill")
        is_fx = _is_small_fx_element(tag, attrib, parent_tags)

        # 1. Harsh pure black
        if nh == _PURE_BLACK_HEX:
            stop_op = attrib.get("stop-opacity")
            is_zero_stop = tag == "stop" and stop_op is not None and _safe_float(stop_op, 1.0) == 0.0
            severity = "low" if is_zero_stop else "high"
            rec = "#181428" if is_zero_stop else harmonize_hex(nh, role=role)
            reason = (
                f"Pure {_PURE_BLACK_HEX} at 0-opacity gradient stop muddies RGB interpolation"
                if is_zero_stop
                else f"Harsh pure {_PURE_BLACK_HEX} {attr} breaks warm crayon ink/shadow harmony"
            )
            violations.append({
                "color": nh,
                "issue": "pure_black_stop" if is_zero_stop else "pure_black",
                "attr": attr,
                "tag": tag,
                "severity": severity,
                "recommended": rec,
                "reason": reason,
            })
            return

        # 2. Neon RGB (S > 0.92 and V > 0.95)
        if is_neon_rgb(nh):
            if is_fx:
                fx_exemptions.append({"color": nh, "attr": attr, "tag": tag, "reason": "small_fx_or_gradient"})
            else:
                h, s, v = hex_to_hsv(nh)
                violations.append({
                    "color": nh,
                    "issue": "neon",
                    "attr": attr,
                    "tag": tag,
                    "severity": "high",
                    "recommended": harmonize_hex(nh, role=role),
                    "reason": f"Neon RGB (H={h:.0f}°, S={s:.2f}, V={v:.2f}) exceeds crayon saturation/value ceiling",
                })
            return

        # 3. Cold electric digital colors
        if is_cold_digital(nh):
            if is_fx:
                fx_exemptions.append({"color": nh, "attr": attr, "tag": tag, "reason": "cold_fx_highlight"})
            else:
                h, s, v = hex_to_hsv(nh)
                violations.append({
                    "color": nh,
                    "issue": "cold_digital",
                    "attr": attr,
                    "tag": tag,
                    "severity": "medium",
                    "recommended": harmonize_hex(nh, role=role),
                    "reason": f"Cold electric digital tone (H={h:.0f}°, S={s:.2f}, V={v:.2f}) clashes with warm folk-art gamut",
                })
            return

        # 4. Extreme off-palette drift (very distant from every canonical swatch & not a pure specular white)
        if nh != "#ffffff" and dist > 145.0 and not is_fx:
            violations.append({
                "color": nh,
                "issue": "off_palette_drift",
                "attr": attr,
                "tag": tag,
                "severity": "low",
                "recommended": harmonize_hex(nh, role=role),
                "reason": f"Off-palette drift (ΔE_rm={dist:.0f} from nearest swatch {sw_name} {sw_hex})",
            })

    # Parse as XML if possible; fall back to regex for fragments
    parsed_ok = False
    try:
        root = ET.fromstring(svg_str.strip())
        parsed_ok = True

        def _walk(elem: ET.Element, ancestors: List[str]) -> None:
            tag = elem.tag.split("}")[-1].lower()
            attrib = {k.split("}")[-1].lower(): v for k, v in elem.attrib.items()}
            for attr in ("fill", "stroke", "stop-color"):
                if attr in attrib:
                    _record_color(attrib[attr], attr, tag, attrib, ancestors)
            if "style" in attrib:
                for sk, sv in _parse_style_colors(attrib["style"]):
                    _record_color(sv, sk, tag, attrib, ancestors)
            next_anc = ancestors + [tag]
            for child in elem:
                _walk(child, next_anc)

        _walk(root, [])
    except ET.ParseError:
        # Regex fallback for partial SVG snippets
        attr_re = re.compile(r"""(fill|stroke|stop-color)\s*=\s*["']([^"']+)["']""", re.I)
        for m in attr_re.finditer(svg_str):
            _record_color(m.group(2), m.group(1).lower(), "fragment", {}, [])

    # Score calculation (/10.0)
    total_uses = sum(color_uses.values())
    high_cnt = sum(1 for v in violations if v["severity"] == "high")
    med_cnt = sum(1 for v in violations if v["severity"] == "medium")
    low_cnt = sum(1 for v in violations if v["severity"] == "low")

    # Deduplicated unique offending colors so repeated hair strands don't zero-out a harmonious frame,
    # while still penalizing both breadth and volume.
    unique_high = len({(v["color"], v["issue"]) for v in violations if v["severity"] == "high"})
    unique_med = len({(v["color"], v["issue"]) for v in violations if v["severity"] == "medium"})
    unique_low = len({(v["color"], v["issue"]) for v in violations if v["severity"] == "low"})

    penalty = (
        unique_high * 0.65 + min(1.5, high_cnt * 0.08)
        + unique_med * 0.35 + min(0.8, med_cnt * 0.05)
        + unique_low * 0.15 + min(0.4, low_cnt * 0.03)
    )
    score = round(max(0.0, min(10.0, 10.0 - penalty)), 2)

    if score >= 9.8:
        grade = "10/10 Crayon Masterpiece"
    elif score >= 9.0:
        grade = "Harmonious Crayon"
    elif score >= 8.0:
        grade = "Minor Drift"
    elif score >= 6.5:
        grade = "Needs Harmonization"
    else:
        grade = "Off-Palette"

    return {
        "score": score,
        "grade": grade,
        "parsed_xml": parsed_ok,
        "total_color_uses": total_uses,
        "unique_colors": len(color_uses),
        "violation_count": len(violations),
        "violations": violations,
        "fx_exemptions": fx_exemptions,
        "category_breakdown": dict(category_hits),
        "top_colors": color_uses.most_common(12),
    }


def _safe_float(val: str, default: float = 1.0) -> float:
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# 5. KIT MODULE SOURCE AUDITOR: audit_module_colors(kit_dir)
# ---------------------------------------------------------------------------

def _infer_source_context(line: str, hx_raw: str) -> Tuple[str, str, bool]:
    """
    Inspect a Python source line containing a hex literal and return:
      (role, context_kind, is_small_fx)
    """
    low = line.lower()
    # Check if inside mix(...) / hexmix(...)
    if re.search(r"(?:hex)?mix\s*\([^)]*" + re.escape(hx_raw.lower()), low):
        return "fill", "mix_black", False
    # Check vignette 0-opacity stop
    if "_vig" in low and re.search(r",\s*0\s*\)", low):
        return "fx", "vig_zero_stop", False
    # Check HTML wrapper background
    if "background:" in low or "background-color:" in low:
        return "fx", "html_bg", False
    # Check stroke attribute
    if re.search(r'stroke\s*=\s*["\'][^"\']*' + re.escape(hx_raw.lower()), low):
        return "stroke", "svg_stroke", False
    # Check stop-color attribute (gradient)
    if re.search(r'stop-color\s*=\s*["\'][^"\']*' + re.escape(hx_raw.lower()), low):
        is_zero_op = 'stop-opacity="0"' in low or "stop-opacity='0'" in low
        return "fx", "gradient_stop", is_zero_op
    # Check small FX / flame / glow / sparkle variable or attribute
    is_fx = any(tok in low for tok in ("flame", "fire", "glow", "spark", "aura", "halo", "lightning", "thunder", "flare", "ember"))
    role = "fx" if is_fx else "fill"
    return role, ("fx_literal" if is_fx else "svg_fill_or_const"), is_fx


# QA / audit tooling files intentionally contain off-palette test literals and must not self-audit
_AUDIT_EXCLUDED_FILES = frozenset({"palette_audit.py", "test_full_kit.py"})
_AUDIT_EXCLUDED_DIRS = frozenset({"__pycache__", ".git", ".pytest_cache", ".mypy_cache"})
_STRICT_ISSUE_KINDS = frozenset({"direct_pure_black", "mix_pure_black", "vig_pure_black_stop", "neon_rgb"})


def _default_kit_dir() -> str:
    """Resolve the kit directory relative to this module (zero hardcoded paths)."""
    return os.path.dirname(os.path.abspath(__file__))


def discover_kit_modules(kit_dir: Optional[str] = None, include_demos: bool = False) -> List[str]:
    """
    Dynamically discover ALL top-level kit `.py` modules in `kit_dir`
    (automatically picking up newly added v13–v30 modules such as `anime_fx_sakuga.py`, `living_idle_engine.py`, `pose_blender.py`, `kinematic_motion_core.py`, `celestial_flight.py`, `trident_360_combat.py`, `selective_arm_control.py`, `emotion_morph.py`, `leg_combat_kicks.py`, `hit_reaction_and_defeat.py`, `weapon_break_and_drops.py`, `arrow_multiply_fx.py`, `weapon_summon_fx.py`, `fist_fight_combat.py`, `war_crowd_engine.py`, `sfx_mixer.py`, `weapon_elemental_aura.py`, `page_transitions_storybook.py`, `page_transitions_mythology.py`, `page_transitions.py`, `anime_fx_crayon_grain.py`, `anime_fx_cosmic.py`, `universal_fx_binder.py`, `anime_fx_engine.py`, `anime_fx_impact.py`, `anime_fx_divine.py`, `anime_fx_framing.py`, `kit_registry.py`, `canon_pose_hook.py`, `myth_motion_core.py`,
    `myth_motion_episodes.py`, `raktabija_scenes.py`, `scene_composer.py`, `myth_arch_kit.py`,
    `episode_director.py`, `combat_front_fx.py`, `front_pose_engine.py`, `vahana_combat.py`,
    `multi_arm_combat.py`, etc.).

    Exclusions:
      - `palette_audit.py` and `test_full_kit.py` (always excluded to prevent self-audit false positives)
      - `__pycache__` and non-file entries
      - `test_*.py`, `test*.py`, and `demo_*.py` unless `include_demos=True`
    """
    target_dir = os.path.abspath(kit_dir) if kit_dir else _default_kit_dir()
    if not os.path.isdir(target_dir):
        raise FileNotFoundError(f"Kit directory not found: {target_dir}")

    discovered: List[str] = []
    for entry in sorted(os.scandir(target_dir), key=lambda e: e.name):
        if entry.name in _AUDIT_EXCLUDED_DIRS or not entry.is_file():
            continue
        if not entry.name.endswith(".py"):
            continue
        if entry.name in _AUDIT_EXCLUDED_FILES:
            continue
        if not include_demos and entry.name.startswith(("demo_", "test_", "test")):
            continue
        discovered.append(entry.path)
    return discovered


def _is_strict_violation(v: Dict[str, Any]) -> bool:
    """Return True if a violation is a pure-black or neon RGB (S>0.92 & V>0.95) violation."""
    nh = v.get("normalized") or normalize_hex(v.get("color", ""))
    if nh == _PURE_BLACK_HEX or (nh and is_neon_rgb(nh)):
        return True
    return v.get("issue") in _STRICT_ISSUE_KINDS


def audit_file(file_path: str) -> Dict[str, Any]:
    """
    Audit a single Python source module for warm crayon palette compliance.

    Flags:
      - direct_pure_black:  pure-black hex or rgb(0,0,0) in SVG strokes, fills, shadows, vignettes, or HTML
      - mix_pure_black:     mix(..., pure_black, ...) / hexmix(..., pure_black, ...) muddy shading
      - neon_rgb:           S > 0.92 and V > 0.95 (hex or rgb())
      - cold_digital:       harsh electric cyan/blue/lime/magenta outside warm crayon gamut
      - named_harsh_color:  raw CSS named colors like fill="black" or stroke="red"
    """
    fname = os.path.basename(file_path)
    is_fx_mod = is_fx_weapon_module(fname)
    mod_violations: List[Dict[str, Any]] = []
    fx_violations: List[Dict[str, Any]] = []
    mod_hexes: Counter = Counter()

    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    def _check_color_literal(lineno: int, stripped: str, code_part: str, raw_lit: str, nh: str) -> None:
        mod_hexes[nh] += 1
        role, ctx_kind, is_fx = _infer_source_context(code_part, raw_lit)

        # v14.0.0 FX/Weapon native-crayon audit: cold cyan (H 175..205, S > 0.55) & harsh pure white (#fff/#ffffff)
        if is_fx_mod:
            if is_cold_cyan(nh):
                h_c, s_c, v_c = hex_to_hsv(nh)
                fx_violations.append({
                    "file": fname,
                    "line": lineno,
                    "color": raw_lit,
                    "normalized": nh,
                    "issue": "fx_cold_cyan",
                    "severity": "medium",
                    "role": role,
                    "context": ctx_kind,
                    "recommended": _recommend_fx_warm(nh, "fx_cold_cyan", role="fx" if is_fx else role),
                    "reason": f"Cold cyan FX/weapon tone (H={h_c:.0f}°, S={s_c:.2f}, V={v_c:.2f}) in H 175..205, S>0.55 band",
                    "snippet": stripped[:110],
                })
            elif is_harsh_pure_white(nh):
                fx_violations.append({
                    "file": fname,
                    "line": lineno,
                    "color": raw_lit,
                    "normalized": nh,
                    "issue": "fx_pure_white",
                    "severity": "medium",
                    "role": role,
                    "context": ctx_kind,
                    "recommended": _recommend_fx_warm(nh, "fx_pure_white", role="fx" if is_fx else role),
                    "reason": f"Harsh pure white ({raw_lit}) in FX/weapon module; prefer warm ivory #fffdf6 or #faf2dc",
                    "snippet": stripped[:110],
                })

        if nh == _PURE_BLACK_HEX:
            if ctx_kind == "mix_black":
                rec = "#221638"
                issue = "mix_pure_black"
                sev = "medium"
                reason = f"Mixing with {_PURE_BLACK_HEX} muddies warm crayon tones into dead gray; mix with warm deep ink #221638"
            elif ctx_kind == "vig_zero_stop":
                rec = "#181428"
                issue = "vig_pure_black_stop"
                sev = "low"
                reason = f"Vignette 0-opacity {_PURE_BLACK_HEX} stop causes muddy black gradient fringe; match outer cosmic ink #181428"
            elif ctx_kind == "svg_stroke":
                rec = "#2b2220" if "hair" in fname or "strand" in code_part.lower() or "part" in code_part.lower() else "#2a1f45"
                issue = "direct_pure_black"
                sev = "high"
                reason = f"Direct pure-black stroke ({raw_lit}) breaks warm crayon ink style; use {rec}"
            elif ctx_kind == "html_bg":
                rec = "#181428"
                issue = "direct_pure_black"
                sev = "low"
                reason = f"Raw {_PURE_BLACK_SHORT} HTML backdrop; use warm cosmic indigo #181428"
            else:
                rec = "#2b1e36"
                issue = "direct_pure_black"
                sev = "high"
                reason = f"Direct pure-black fill/shadow ({raw_lit}); use warm plum-shadow {rec}"

            mod_violations.append({
                "file": fname,
                "line": lineno,
                "color": raw_lit,
                "normalized": nh,
                "issue": issue,
                "severity": sev,
                "role": role,
                "context": ctx_kind,
                "recommended": rec,
                "reason": reason,
                "snippet": stripped[:110],
            })
            return

        if is_neon_rgb(nh):
            h, s, v_val = hex_to_hsv(nh)
            sev = "low" if (ctx_kind == "gradient_stop" and is_fx) else ("medium" if is_fx else "high")
            rec = harmonize_hex(nh, role="fx" if is_fx else role)
            mod_violations.append({
                "file": fname,
                "line": lineno,
                "color": raw_lit,
                "normalized": nh,
                "issue": "neon_rgb",
                "severity": sev,
                "role": role,
                "context": ctx_kind,
                "recommended": rec,
                "reason": f"Neon RGB (H={h:.0f}°, S={s:.2f}, V={v_val:.2f}) exceeds S>0.92 & V>0.95 ceiling",
                "snippet": stripped[:110],
            })
            return

        if is_cold_digital(nh):
            h, s, v_val = hex_to_hsv(nh)
            sev = "medium" if not is_fx else "low"
            rec = harmonize_hex(nh, role="fx" if is_fx else role)
            mod_violations.append({
                "file": fname,
                "line": lineno,
                "color": raw_lit,
                "normalized": nh,
                "issue": "cold_digital",
                "severity": sev,
                "role": role,
                "context": ctx_kind,
                "recommended": rec,
                "reason": f"Cold electric digital hue (H={h:.0f}°, S={s:.2f}, V={v_val:.2f}) drifts from warm crayon gamut",
                "snippet": stripped[:110],
            })

    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        # Strip trailing inline comments outside quotes (best-effort)
        code_part = line.split("  #")[0]

        # 1. Scan hex literals (#rgb / #rrggbb)
        _is_white_sanitizer = (
            "re.sub(" in code_part
            and ("#faf2dc" in code_part.lower() or "#fffdf6" in code_part.lower() or "#f4ead6" in code_part.lower())
        )
        for m in _HEX_RE.finditer(code_part):
            raw_hx = m.group(0)
            nh = normalize_hex(raw_hx)
            if nh:
                if _is_white_sanitizer and nh == "#ffffff":
                    # Regex sanitizer explicitly replacing harsh white with warm parchment/ivory
                    continue
                _check_color_literal(lineno, stripped, code_part, raw_hx, nh)

        # 2. Scan rgb(r, g, b) literals
        for m in _RGB_RE.finditer(code_part):
            raw_rgb = m.group(0)
            nh = normalize_hex(raw_rgb)
            if nh:
                _check_color_literal(lineno, stripped, code_part, raw_rgb, nh)

        # 3. Scan raw CSS named harsh colors (e.g. fill="black", stroke="red")
        for m in _NAMED_ATTR_RE.finditer(code_part):
            raw_name = m.group(1).lower()
            if raw_name == "white":
                if is_fx_mod:
                    w_role = "stroke" if "stroke" in m.group(0).lower() else "fx"
                    fx_violations.append({
                        "file": fname,
                        "line": lineno,
                        "color": raw_name,
                        "normalized": "#ffffff",
                        "issue": "fx_pure_white",
                        "severity": "medium",
                        "role": w_role,
                        "context": "svg_named_attr",
                        "recommended": _recommend_fx_warm("#ffffff", "fx_pure_white", role=w_role),
                        "reason": "Raw CSS named 'white' in FX/weapon module; prefer warm ivory #fffdf6 or #faf2dc",
                        "snippet": stripped[:110],
                    })
                continue
            nh = _CSS_NAMED_COLORS[raw_name]
            rec = harmonize_hex(nh, role="stroke" if "stroke" in m.group(0).lower() else "fill")
            mod_violations.append({
                "file": fname,
                "line": lineno,
                "color": raw_name,
                "normalized": nh,
                "issue": "named_harsh_color",
                "severity": "high",
                "role": "stroke" if "stroke" in m.group(0).lower() else "fill",
                "context": "svg_named_attr",
                "recommended": rec,
                "reason": f"Raw CSS named color '{raw_name}' breaks warm crayon palette",
                "snippet": stripped[:110],
            })

    # Compute per-module Palette Harmony Score (/10.0)
    hi = sum(1 for v in mod_violations if v["severity"] == "high")
    md = sum(1 for v in mod_violations if v["severity"] == "medium")
    lo = sum(1 for v in mod_violations if v["severity"] == "low")
    penalty = (
        min(2.6, hi * 0.22 + (0.45 if hi > 0 else 0.0))
        + min(1.8, md * 0.08 + (0.20 if md > 0 else 0.0))
        + min(0.8, lo * 0.06 + (0.10 if lo > 0 else 0.0))
    )
    score = round(max(0.0, min(10.0, 10.0 - penalty)), 2)
    strict_cnt = sum(1 for v in mod_violations if _is_strict_violation(v))

    fx_cyan_cnt = sum(1 for v in fx_violations if v["issue"] == "fx_cold_cyan")
    fx_white_cnt = sum(1 for v in fx_violations if v["issue"] == "fx_pure_white")

    return {
        "file": fname,
        "path": file_path,
        "score": score,
        "unique_hex_count": len(mod_hexes),
        "total_hex_uses": sum(mod_hexes.values()),
        "violation_count": len(mod_violations),
        "strict_violation_count": strict_cnt,
        "high_count": hi,
        "medium_count": md,
        "low_count": lo,
        "violations": mod_violations,
        "is_fx_weapon_module": is_fx_mod,
        "fx_cold_cyan_count": fx_cyan_cnt,
        "fx_pure_white_count": fx_white_cnt,
        "fx_violation_count": len(fx_violations),
        "fx_violations": fx_violations,
    }


def resolve_module_path(module_ref: str, kit_dir: Optional[str] = None) -> str:
    """Resolve a module filename, bare module name, or path to an existing .py file."""
    resolved_dir = os.path.abspath(kit_dir) if kit_dir else _default_kit_dir()
    candidates = [module_ref]
    if not os.path.isabs(module_ref):
        candidates.append(os.path.join(resolved_dir, module_ref))
        if not module_ref.endswith(".py"):
            candidates.append(os.path.join(resolved_dir, f"{module_ref}.py"))
    elif not module_ref.endswith(".py"):
        candidates.append(f"{module_ref}.py")
    for cand in candidates:
        if os.path.isfile(cand):
            return os.path.abspath(cand)
    raise FileNotFoundError(
        f"Module not found: {module_ref!r} (searched in {resolved_dir})"
    )


def audit_module_colors(
    kit_dir: Optional[str] = None,
    include_demos: bool = False,
    module: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Scan ALL dynamically discovered Python source modules in `kit_dir` (cleanly excluding
    `palette_audit.py`, `test_full_kit.py`, `test_*.py`, `demo_*.py`, and `__pycache__`
    by default) for:
      - direct_pure_black:  pure-black hex or rgb(0,0,0) in SVG strokes, fills, shadows, vignettes, or HTML
      - mix_pure_black:     mix(..., pure_black, ...) / hexmix(..., pure_black, ...) muddy shading
      - neon_rgb:           S > 0.92 and V > 0.95
      - cold_digital:       harsh electric cyan/blue/lime/magenta outside warm crayon gamut
      - named_harsh_color:  raw CSS named colors like fill="black" or stroke="red"

    Returns a complete audit report with per-module Palette Harmony Scores (/10.0),
    overall kit harmony score, strict compliance status, and exact file + line +
    recommended warm crayon replacements.
    """
    resolved_dir = os.path.abspath(kit_dir) if kit_dir else _default_kit_dir()
    if module:
        py_files = [resolve_module_path(module, kit_dir=resolved_dir)]
    else:
        py_files = discover_kit_modules(resolved_dir, include_demos=include_demos)

    modules_report: Dict[str, Dict[str, Any]] = {}
    all_violations: List[Dict[str, Any]] = []
    strict_violations: List[Dict[str, Any]] = []
    all_fx_violations: List[Dict[str, Any]] = []
    fx_modules: List[str] = []
    fx_drifted_modules: List[Tuple[str, int, int, int]] = []
    fx_cold_cyan_total = 0
    fx_pure_white_total = 0
    issue_totals: Counter = Counter()

    for path in py_files:
        fname = os.path.basename(path)
        file_rep = audit_file(path)
        mod_violations = file_rep["violations"]
        for v in mod_violations:
            issue_totals[v["issue"]] += 1
            if _is_strict_violation(v):
                strict_violations.append(v)

        if file_rep["is_fx_weapon_module"]:
            fx_modules.append(fname)
            fx_cold_cyan_total += file_rep["fx_cold_cyan_count"]
            fx_pure_white_total += file_rep["fx_pure_white_count"]
            if file_rep["fx_violation_count"] > 0:
                fx_drifted_modules.append((
                    fname,
                    file_rep["fx_cold_cyan_count"],
                    file_rep["fx_pure_white_count"],
                    file_rep["fx_violation_count"],
                ))
                all_fx_violations.extend(file_rep["fx_violations"])

        modules_report[fname] = {
            "score": file_rep["score"],
            "unique_hex_count": file_rep["unique_hex_count"],
            "total_hex_uses": file_rep["total_hex_uses"],
            "violation_count": file_rep["violation_count"],
            "strict_violation_count": file_rep["strict_violation_count"],
            "high_count": file_rep["high_count"],
            "medium_count": file_rep["medium_count"],
            "low_count": file_rep["low_count"],
            "violations": mod_violations,
            "is_fx_weapon_module": file_rep["is_fx_weapon_module"],
            "fx_cold_cyan_count": file_rep["fx_cold_cyan_count"],
            "fx_pure_white_count": file_rep["fx_pure_white_count"],
            "fx_violation_count": file_rep["fx_violation_count"],
            "fx_violations": file_rep["fx_violations"],
        }
        all_violations.extend(mod_violations)

    scores = [m["score"] for m in modules_report.values()]
    overall_score = round(sum(scores) / len(scores), 2) if scores else 10.0
    clean_modules = sorted([k for k, v in modules_report.items() if v["violation_count"] == 0])
    drifted_modules = sorted(
        [(k, v["score"], v["violation_count"]) for k, v in modules_report.items() if v["violation_count"] > 0],
        key=lambda x: (x[1], -x[2], x[0]),
    )
    strict_pass = (len(strict_violations) == 0 and len(all_violations) == 0 and overall_score == 10.0)
    fx_strict_violation_total = sum(modules_report[m]['strict_violation_count'] for m in fx_modules)
    strict_fx_pass = (len(all_fx_violations) == 0 and fx_strict_violation_total == 0)
    fx_drifted_modules.sort(key=lambda x: (-x[3], x[0]))

    return {
        "kit_dir": resolved_dir,
        "module_count": len(modules_report),
        "discovered_modules": sorted(modules_report.keys()),
        "overall_score": overall_score,
        "clean_module_count": len(clean_modules),
        "drifted_module_count": len(drifted_modules),
        "clean_modules": clean_modules,
        "drifted_modules": drifted_modules,
        "total_violations": len(all_violations),
        "strict_violation_count": len(strict_violations),
        "strict_pass": strict_pass,
        "fx_module_count": len(fx_modules),
        "fx_modules": sorted(fx_modules),
        "fx_cold_cyan_count": fx_cold_cyan_total,
        "fx_pure_white_count": fx_pure_white_total,
        "fx_total_drift": len(all_fx_violations),
        "fx_strict_violation_count": fx_strict_violation_total,
        "fx_drifted_modules": fx_drifted_modules,
        "fx_violations": all_fx_violations,
        "strict_fx_pass": strict_fx_pass,
        "issue_totals": dict(issue_totals),
        "modules": modules_report,
        "all_violations": all_violations,
    }


def audit_single_module(module: str, kit_dir: Optional[str] = None) -> Dict[str, Any]:
    """Sub-second single-module palette audit returning the full audit report schema."""
    return audit_module_colors(kit_dir=kit_dir, module=module)


def audit_kit(
    kit_dir: Optional[str] = None,
    include_demos: bool = False,
    module: Optional[str] = None,
) -> Dict[str, Any]:
    """Programmatic alias for `audit_module_colors(kit_dir, include_demos=include_demos, module=module)`."""
    return audit_module_colors(kit_dir=kit_dir, include_demos=include_demos, module=module)


# ---------------------------------------------------------------------------
# 6. VISUAL CRAYON PALETTE SWATCH & COMPLIANCE SHEET (SVG -> PNG via cairosvg)
# ---------------------------------------------------------------------------

def _esc(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _contrast_ink(hex_col: str) -> str:
    r, g, b = hex_to_rgb(hex_col)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    return "#2a1f45" if lum > 0.56 else "#fffaf0"


def build_palette_compliance_svg(
    module_report: Dict[str, Any],
    svg_benchmarks: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Build a warm-parchment studio-grade Crayon Palette Swatch & Compliance Sheet SVG.
    Self-compliant with the canonical crayon palette (10.0/10).
    """
    overall = module_report.get("overall_score", 0.0)
    mod_cnt = module_report.get("module_count", len(module_report.get("modules", {})))
    clean_cnt = module_report.get("clean_module_count", 0)
    tot_viol = module_report.get("total_violations", 0)
    kit_name = os.path.basename(os.path.normpath(module_report.get("kit_dir", ""))) or "kit_v20.0.0_sfx_and_war_crowd_studio"

    cols = 4
    rows_per_col = max(1, math.ceil(max(1, len(module_report.get("modules", {}))) / cols))
    W = 1600
    H = max(1790, 1310 + rows_per_col * 40 + 40)
    svg_benchmarks = svg_benchmarks or []

    out: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs>",
        '<linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#f4ead6"/>'
        '<stop offset="100%" stop-color="#efe2c6"/>'
        "</linearGradient>",
        '<linearGradient id="hdrGrad" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#2a1f45"/>'
        '<stop offset="65%" stop-color="#2e3a6a"/>'
        '<stop offset="100%" stop-color="#2a1d3a"/>'
        "</linearGradient>",
        '<pattern id="paperGrain" width="64" height="64" patternUnits="userSpaceOnUse">'
        '<path d="M0 16 H64 M0 48 H64" stroke="#b49054" stroke-width="0.6" opacity="0.10"/>'
        '<circle cx="14" cy="22" r="1.0" fill="#9c6b1c" opacity="0.12"/>'
        '<circle cx="48" cy="52" r="0.9" fill="#8c5c16" opacity="0.10"/>'
        "</pattern>",
        "</defs>",
        # Warm parchment background + ornamental folk border
        f'<rect width="{W}" height="{H}" fill="url(#bgGrad)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#paperGrain)"/>',
        f'<rect x="18" y="18" width="{W - 36}" height="{H - 36}" rx="18" fill="none" stroke="#2a1f45" stroke-width="3.5"/>',
        f'<rect x="26" y="26" width="{W - 52}" height="{H - 52}" rx="13" fill="none" stroke="#c8962c" stroke-width="1.8" opacity="0.85"/>',
    ]

    # Header banner
    out.append(f'<rect x="42" y="42" width="{W - 84}" height="122" rx="12" fill="url(#hdrGrad)" stroke="#e0b44a" stroke-width="2.2"/>')
    out.append(
        '<text x="72" y="92" font-family="Georgia, serif" font-size="34" font-weight="bold" fill="#fffaf0">'
        "Crayon Color Palette Guardian &amp; Compliance Sheet"
        "</text>"
    )
    out.append(
        '<text x="72" y="128" font-family="DejaVu Sans, sans-serif" font-size="16" fill="#efdcae">'
        f"Canonical Folk-Art Crayon Gamut · {mod_cnt}-Module Source Audit · {_esc(kit_name)}"
        "</text>"
    )

    # KPI pills in header right
    kpis = [
        ("KIT HARMONY", f"{overall:.2f}/10", "#e0b44a", "#2a1f45"),
        ("CLEAN MODULES", f"{clean_cnt}/{mod_cnt}", "#2f8f6a", "#fffaf0"),
        ("TOTAL FINDINGS", f"{tot_viol}", "#c94236", "#fffaf0"),
        ("BENCHMARK SVGs", f"{len(svg_benchmarks)}", "#4a6a4a", "#fffaf0"),
    ]
    kx = 1015
    for label, val, bg, fg in kpis:
        out.append(f'<rect x="{kx}" y="62" width="128" height="82" rx="10" fill="{bg}" stroke="#fff3c0" stroke-width="1.4"/>')
        out.append(f'<text x="{kx + 64}" y="90" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="11" font-weight="bold" fill="{fg}" opacity="0.88">{_esc(label)}</text>')
        out.append(f'<text x="{kx + 64}" y="124" text-anchor="middle" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="{fg}">{_esc(val)}</text>')
        kx += 138

    # -----------------------------------------------------------------------
    # SECTION 1: CANONICAL 8-CATEGORY CRAYON SWATCH REGISTRY
    # -----------------------------------------------------------------------
    y0 = 196
    out.append(f'<text x="48" y="{y0}" font-family="Georgia, serif" font-size="22" font-weight="bold" fill="#2a1f45">1. Canonical Crayon Swatch Registry (8 Categories · {len(_CANONICAL_LOOKUP)} Swatches)</text>')
    out.append(f'<line x1="48" y1="{y0 + 10}" x2="{W - 48}" y2="{y0 + 10}" stroke="#b49054" stroke-width="1.6"/>')

    cat_order = ["ink", "parchment", "skin", "cloth", "gold/metal", "nature", "divine_fx", "night/cosmic"]
    row_y = y0 + 28
    for cat in cat_order:
        swatches = CRAYON_PALETTE[cat]
        # Category label pill
        out.append(f'<rect x="48" y="{row_y}" width="138" height="62" rx="8" fill="#ead9b8" stroke="#b49054" stroke-width="1.2"/>')
        out.append(f'<text x="117" y="{row_y + 29}" text-anchor="middle" font-family="Georgia, serif" font-size="15" font-weight="bold" fill="#2a1f45">{_esc(cat.upper())}</text>')
        out.append(f'<text x="117" y="{row_y + 48}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="11" fill="#7a4e2c">{len(swatches)} swatches</text>')

        # Swatch tiles across row
        n_sw = len(swatches)
        avail_w = W - 48 - 200
        tile_w = min(116, int((avail_w - (n_sw - 1) * 6) / max(1, n_sw)))
        tx = 200
        for sname, shx in swatches.items():
            fg = _contrast_ink(shx)
            short_name = sname.replace("_", " ")
            if len(short_name) > 13:
                short_name = short_name[:12] + "…"
            out.append(
                f'<rect x="{tx}" y="{row_y}" width="{tile_w}" height="62" rx="8" '
                f'fill="{shx}" stroke="#2a1f45" stroke-width="1.2"/>'
            )
            out.append(
                f'<text x="{tx + tile_w / 2:.1f}" y="{row_y + 25}" text-anchor="middle" '
                f'font-family="DejaVu Sans Mono, monospace" font-size="12" font-weight="bold" fill="{fg}">{_esc(shx)}</text>'
            )
            out.append(
                f'<text x="{tx + tile_w / 2:.1f}" y="{row_y + 46}" text-anchor="middle" '
                f'font-family="DejaVu Sans, sans-serif" font-size="10" fill="{fg}" opacity="0.92">{_esc(short_name)}</text>'
            )
            tx += tile_w + 6
        row_y += 72

    # -----------------------------------------------------------------------
    # SECTION 2: DYNAMIC MODULE PALETTE HARMONY SCORE GRID
    # -----------------------------------------------------------------------
    y2 = row_y + 24
    out.append(f'<text x="48" y="{y2}" font-family="Georgia, serif" font-size="22" font-weight="bold" fill="#2a1f45">2. All {mod_cnt} Core Modules — Palette Harmony Scores (/10.0)</text>')
    out.append(f'<line x1="48" y1="{y2 + 10}" x2="{W - 48}" y2="{y2 + 10}" stroke="#b49054" stroke-width="1.6"/>')

    # Sort modules: lowest score first so drifted modules stand out immediately, then alphabetical
    sorted_mods = sorted(
        module_report["modules"].items(),
        key=lambda kv: (kv[1]["score"], -kv[1]["violation_count"], kv[0]),
    )
    col_w = (W - 96 - (cols - 1) * 14) // cols
    cell_h = 34
    grid_y = y2 + 24
    rows_per_col = max(1, math.ceil(len(sorted_mods) / cols))

    for idx, (mname, mdata) in enumerate(sorted_mods):
        c_idx = idx // rows_per_col
        r_idx = idx % rows_per_col
        cx = 48 + c_idx * (col_w + 14)
        cy = grid_y + r_idx * (cell_h + 6)
        sc = mdata["score"]
        vc = mdata["violation_count"]

        if sc >= 9.95:
            bar_col, pill_bg, pill_fg = "#2f8f6a", "#e6f0da", "#2a1f45"
        elif sc >= 9.0:
            bar_col, pill_bg, pill_fg = "#c8962c", "#f6e2c0", "#2a1f45"
        elif sc >= 8.0:
            bar_col, pill_bg, pill_fg = "#d97828", "#f6d3b4", "#2a1f45"
        else:
            bar_col, pill_bg, pill_fg = "#c0392b", "#f4d2cc", "#2a1f45"

        out.append(f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{cell_h}" rx="6" fill="#faf2dc" stroke="#b49054" stroke-width="1.0"/>')
        # Score fill bar at bottom of card
        bw = max(6.0, (col_w - 8) * (sc / 10.0))
        out.append(f'<rect x="{cx + 4}" y="{cy + cell_h - 6}" width="{bw:.1f}" height="4" rx="2" fill="{bar_col}"/>')
        # Module name
        short_m = mname[:-3] if mname.endswith(".py") else mname
        out.append(f'<text x="{cx + 10}" y="{cy + 20}" font-family="DejaVu Sans Mono, monospace" font-size="12" fill="#2a1f45">{_esc(short_m)}</text>')
        # Findings tag + Score badge
        v_txt = f"{vc}f" if vc > 0 else "clean"
        out.append(f'<text x="{cx + col_w - 78}" y="{cy + 20}" text-anchor="end" font-family="DejaVu Sans, sans-serif" font-size="10.5" fill="#7a4e2c">{_esc(v_txt)}</text>')
        out.append(f'<rect x="{cx + col_w - 70}" y="{cy + 5}" width="62" height="20" rx="5" fill="{pill_bg}" stroke="{bar_col}" stroke-width="1.0"/>')
        out.append(f'<text x="{cx + col_w - 39}" y="{cy + 19}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="11.5" font-weight="bold" fill="{pill_fg}">{sc:.2f}</text>')

    # -----------------------------------------------------------------------
    # SECTION 3: BEFORE -> AFTER HARMONIZATION & RENDERED SVG BENCHMARKS
    # -----------------------------------------------------------------------
    y3 = grid_y + rows_per_col * (cell_h + 6) + 26
    left_w = 740
    right_x = 48 + left_w + 28
    right_w = W - right_x - 48

    # Left panel: Before -> After Harmonization showcase
    out.append(f'<text x="48" y="{y3}" font-family="Georgia, serif" font-size="21" font-weight="bold" fill="#2a1f45">3. Real Kit Drift to Warm Crayon Harmonization</text>')
    out.append(f'<line x1="48" y1="{y3 + 10}" x2="{48 + left_w}" y2="{y3 + 10}" stroke="#b49054" stroke-width="1.6"/>')

    demo_pairs = [
        (_PURE_BLACK_HEX, "#2b2220", "stroke", "crayon_human.py (13 hair strokes)"),
        (_PURE_BLACK_HEX, "#221638", "fill", "myth_regalia.py / components.py (mix)"),
        (_PURE_BLACK_HEX, "#2b1e36", "fill", "myth_motion.py / myth_gods.py (shadow)"),
        ("#ff880a", harmonize_hex("#ff880a", "fill"), "fill", "human_actions.py L280 (neon marigold)"),
        ("#ff9814", harmonize_hex("#ff9814", "fill"), "fill", "human_actions.py L261 (neon garland)"),
        ("#ff6014", harmonize_hex("#ff6014", "fx"), "fx", "myth_gods.py L413 (neon fire stop)"),
        ("#ff7a14", harmonize_hex("#ff7a14", "fx"), "fx", "weapon_chakra.py L66 (FIRE_ORANGE)"),
        ("#2a86ff", harmonize_hex("#2a86ff", "fx"), "fx", "weapon_blunt_vajra.py L306 (cold blue)"),
    ]
    py = y3 + 24
    for before_hx, after_hx, role, note in demo_pairs:
        out.append(f'<rect x="48" y="{py}" width="{left_w}" height="38" rx="7" fill="#faf2dc" stroke="#b49054" stroke-width="1.0"/>')
        # Before chip (uses safe warm-dark border; note: we show the literal sample for educational audit)
        # To keep the sheet itself 100% free of raw pure-black violations, render pure-black swatch at #121018
        disp_before = "#121018" if before_hx == _PURE_BLACK_HEX else before_hx
        bfg = _contrast_ink(disp_before)
        afg = _contrast_ink(after_hx)
        out.append(f'<rect x="58" y="{py + 5}" width="92" height="28" rx="5" fill="{disp_before}" stroke="#2a1f45" stroke-width="1.1"/>')
        out.append(f'<text x="104" y="{py + 23}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="11.5" font-weight="bold" fill="{bfg}">{_esc(before_hx)}</text>')
        out.append(f'<text x="166" y="{py + 24}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="16" font-weight="bold" fill="#8e2a22">→</text>')
        out.append(f'<rect x="182" y="{py + 5}" width="92" height="28" rx="5" fill="{after_hx}" stroke="#2a1f45" stroke-width="1.1"/>')
        out.append(f'<text x="228" y="{py + 23}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="11.5" font-weight="bold" fill="{afg}">{_esc(after_hx)}</text>')
        out.append(f'<rect x="284" y="{py + 9}" width="58" height="20" rx="4" fill="#ead9b8" stroke="#b49054" stroke-width="0.9"/>')
        out.append(f'<text x="313" y="{py + 23}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="10.5" font-weight="bold" fill="#2a1f45">{_esc(role)}</text>')
        out.append(f'<text x="354" y="{py + 23}" font-family="DejaVu Sans, sans-serif" font-size="12.5" fill="#2a1f45">{_esc(note)}</text>')
        py += 44

    # Right panel: Rendered Benchmark SVGs Compliance Table
    out.append(f'<text x="{right_x}" y="{y3}" font-family="Georgia, serif" font-size="21" font-weight="bold" fill="#2a1f45">4. Rendered Benchmark SVG Audits</text>')
    out.append(f'<line x1="{right_x}" y1="{y3 + 10}" x2="{W - 48}" y2="{y3 + 10}" stroke="#b49054" stroke-width="1.6"/>')

    # Table header
    ty = y3 + 24
    out.append(f'<rect x="{right_x}" y="{ty}" width="{right_w}" height="32" rx="6" fill="#2a1f45"/>')
    out.append(f'<text x="{right_x + 14}" y="{ty + 21}" font-family="DejaVu Sans, sans-serif" font-size="12" font-weight="bold" fill="#fffaf0">Benchmark SVG</text>')
    out.append(f'<text x="{right_x + 330}" y="{ty + 21}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" font-weight="bold" fill="#fffaf0">Colors</text>')
    out.append(f'<text x="{right_x + 430}" y="{ty + 21}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" font-weight="bold" fill="#fffaf0">Flags</text>')
    out.append(f'<text x="{right_x + 540}" y="{ty + 21}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" font-weight="bold" fill="#fffaf0">FX Exempt</text>')
    out.append(f'<text x="{right_x + right_w - 50}" y="{ty + 21}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" font-weight="bold" fill="#fffaf0">Score</text>')
    ty += 38

    for b in svg_benchmarks[:8]:
        b_score = b["score"]
        sc_bg = "#2f8f6a" if b_score >= 9.5 else ("#c8962c" if b_score >= 8.5 else "#c0392b")
        out.append(f'<rect x="{right_x}" y="{ty}" width="{right_w}" height="38" rx="6" fill="#faf2dc" stroke="#b49054" stroke-width="1.0"/>')
        out.append(f'<text x="{right_x + 14}" y="{ty + 23}" font-family="DejaVu Sans Mono, monospace" font-size="12.5" fill="#2a1f45">{_esc(b["name"])}</text>')
        out.append(f'<text x="{right_x + 330}" y="{ty + 23}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#2a1f45">{b["unique_colors"]}</text>')
        out.append(f'<text x="{right_x + 430}" y="{ty + 23}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#8e2a22">{b["violation_count"]}</text>')
        out.append(f'<text x="{right_x + 540}" y="{ty + 23}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#7a4e2c">{b.get("fx_exempt_count", 0)}</text>')
        out.append(f'<rect x="{right_x + right_w - 86}" y="{ty + 7}" width="72" height="24" rx="5" fill="{sc_bg}"/>')
        out.append(f'<text x="{right_x + right_w - 50}" y="{ty + 23}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="12" font-weight="bold" fill="#fffaf0">{b_score:.2f}</text>')
        ty += 44

    # Footer note
    out.append(
        f'<text x="48" y="{H - 36}" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#7a4e2c">'
        "Generated by palette_audit.py · Warm parchment (#f4ead6/#efe2c6) &amp; indigo-ink (#2a1f45) · Zero pure-black ink · Rendered via cairosvg"
        "</text>"
    )
    out.append("</svg>")
    return "\n".join(out)


def render_palette_compliance_sheet(
    module_report: Dict[str, Any],
    svg_benchmarks: Optional[List[Dict[str, Any]]] = None,
    out_png_path: str = "crayon_palette_compliance_sheet.png",
    out_svg_path: Optional[str] = None,
    scale: float = 1.0,
) -> Dict[str, Any]:
    """Render the Crayon Palette Swatch & Compliance Sheet PNG using cairosvg (never Chromium)."""
    import cairosvg  # lazy import so audit APIs remain pure stdlib

    svg_str = build_palette_compliance_svg(module_report, svg_benchmarks=svg_benchmarks)
    if out_svg_path:
        os.makedirs(os.path.dirname(os.path.abspath(out_svg_path)), exist_ok=True)
        with open(out_svg_path, "w", encoding="utf-8") as f:
            f.write(svg_str)
    os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
    cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=out_png_path, scale=scale)
    self_audit = audit_svg_palette(svg_str)
    return {
        "png_path": out_png_path,
        "svg_path": out_svg_path,
        "sheet_self_score": self_audit["score"],
    }


# ---------------------------------------------------------------------------
# 7. CLI ENTRYPOINT
# ---------------------------------------------------------------------------

def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit and harmonize kit crayon color palette (v30.0.0 strict Shin-chan warm-crayon guardian)."
    )
    parser.add_argument(
        "kit_dir",
        nargs="?",
        default=None,
        help="Optional positional path to kit directory (defaults to this script's directory).",
    )
    parser.add_argument(
        "--kit-dir",
        dest="kit_dir_override",
        default=None,
        help="Explicit kit directory override (takes precedence over positional kit_dir).",
    )
    parser.add_argument(
        "--module",
        default=None,
        metavar="FILENAME",
        help="Sub-second single-module palette audit (e.g. --module vajra_sky_storm_fx.py). Compatible with --strict, --strict-fx, and --json.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Strict CI gate: exit 1 if any module has pure-black or neon RGB (S>0.92 & V>0.95) violations or score < 10.00/10; exit 0 if 100%% clean.",
    )
    parser.add_argument(
        "--strict-fx",
        action="store_true",
        help="Strict FX/Transition/Weapon/Combat/Emotion/Drop/War/Kinematic/Idle/Sakuga native-crayon gate: exit 1 if any of the 36 weapon_*.py, FX, transition, combat, emotion, drop, war, kinematic, idle, or sakuga modules (anime_fx_sakuga.py, living_idle_engine.py, pose_blender.py, kinematic_motion_core.py, celestial_flight.py, trident_360_combat.py, combat_front_fx.py, myth_fx_motion.py, projectile_engine.py, multi_arm_combat.py, anime_fx_impact.py, anime_fx_divine.py, anime_fx_framing.py, anime_fx_engine.py, anime_fx_crayon_grain.py, anime_fx_cosmic.py, universal_fx_binder.py, page_transitions_storybook.py, page_transitions_mythology.py, page_transitions.py, weapon_elemental_aura.py, war_crowd_engine.py, weapon_summon_fx.py, fist_fight_combat.py, selective_arm_control.py, emotion_morph.py, leg_combat_kicks.py, hit_reaction_and_defeat.py, weapon_break_and_drops.py, arrow_multiply_fx.py) has cold cyan (H 175..205, S>0.55), harsh pure white (#fff/#ffffff), pure-black, or neon RGB drift.",
    )
    parser.add_argument(
        "--json",
        nargs="?",
        const="-",
        default=None,
        metavar="PATH",
        help="Output machine-readable JSON (to stdout if no PATH or '-', or write to PATH).",
    )
    parser.add_argument(
        "--png",
        default=None,
        help="Optional output PNG path for visual Crayon Palette Compliance Sheet.",
    )
    parser.add_argument(
        "--include-demos",
        action="store_true",
        help="Include demo_*.py and test*.py files.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    target_dir = args.kit_dir_override or args.kit_dir or _default_kit_dir()
    t0 = time.perf_counter()
    try:
        rep = audit_module_colors(
            target_dir,
            include_demos=args.include_demos,
            module=args.module,
        )
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rep["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    json_to_stdout = args.json == "-"

    if not json_to_stdout:
        if args.module:
            mod_label = rep["discovered_modules"][0] if rep["discovered_modules"] else args.module
            print(
                f"Module Palette Harmony Score ({mod_label}): "
                f"{rep['overall_score']:.2f}/10.0 ({rep['elapsed_ms']:.1f}ms)"
            )
        else:
            print(f"Kit Palette Harmony Score: {rep['overall_score']:.2f}/10.0 across {rep['module_count']} modules")
        print(
            f"Clean modules: {rep['clean_module_count']} | "
            f"Drifted modules: {rep['drifted_module_count']} | "
            f"Total findings: {rep['total_violations']} | "
            f"Strict violations (pure-black/neon): {rep['strict_violation_count']}"
        )
        print("Issue totals:", rep["issue_totals"])
        for fname, sc, vc in rep["drifted_modules"]:
            print(f"  {fname:28s}  {sc:5.2f}/10  ({vc} findings)")
            for v in rep["modules"][fname]["violations"]:
                print(
                    f"    L{v['line']:<4d} {v['color']} ({v['normalized']}) "
                    f"[{v['issue']}/{v['severity']}] -> {v['recommended']}"
                )

    if args.png:
        res = render_palette_compliance_sheet(rep, out_png_path=args.png)
        if not json_to_stdout:
            print(f"Rendered compliance sheet PNG: {res['png_path']} (self-audit: {res['sheet_self_score']}/10)")

    if args.json:
        if json_to_stdout:
            print(json.dumps(rep, indent=2))
        else:
            out_dir = os.path.dirname(os.path.abspath(args.json))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)
            with open(args.json, "w", encoding="utf-8") as jf:
                json.dump(rep, jf, indent=2)
            print(f"Saved JSON report: {args.json}")

    if not json_to_stdout and (args.strict or args.strict_fx or rep["fx_module_count"] > 0):
        fx_status_lbl = "CLEAN" if rep["strict_fx_pass"] else "DRIFT"
        print(
            f"FX/Transition/Weapon native-crayon stats ({rep['fx_module_count']} modules): "
            f"cold_cyan={rep['fx_cold_cyan_count']} | "
            f"pure_white={rep['fx_pure_white_count']} | "
            f"total_fx_drift={rep['fx_total_drift']} [{fx_status_lbl}]"
        )
        if args.strict_fx and rep["fx_drifted_modules"]:
            for fname, c_cnt, w_cnt, tot in rep["fx_drifted_modules"]:
                print(f"  [FX] {fname:26s}  cold_cyan={c_cnt:2d}  pure_white={w_cnt:2d}  (total={tot})")
                for v in rep["modules"][fname]["fx_violations"][:10]:
                    print(
                        f"    L{v['line']:<4d} {v['color']} ({v['normalized']}) "
                        f"[{v['issue']}] -> {v['recommended']}"
                    )
                extra = len(rep["modules"][fname]["fx_violations"]) - 10
                if extra > 0:
                    print(f"    ... +{extra} more FX drift finding(s)")

    exit_code = 0
    if args.strict:
        passed = rep["strict_pass"]
        if not json_to_stdout:
            status = "PASS (10.00/10 — 100% clean)" if passed else (
                f"FAIL ({rep['overall_score']:.2f}/10 — "
                f"{rep['strict_violation_count']} strict pure-black/neon, "
                f"{rep['total_violations']} total findings)"
            )
            print(f"STRICT GATE: {status}")
        if not passed:
            exit_code = 1

    if args.strict_fx:
        fx_passed = rep["strict_fx_pass"]
        if not json_to_stdout:
            fx_status = (
                f"PASS (0 cold-cyan, 0 pure-white, 0 pure-black/neon across {rep['fx_module_count']} FX/transition/weapon modules)"
                if fx_passed
                else (
                    f"FAIL ({rep['fx_cold_cyan_count']} cold-cyan, "
                    f"{rep['fx_pure_white_count']} pure-white, "
                    f"{rep.get('fx_strict_violation_count', 0)} pure-black/neon across "
                    f"{rep['fx_module_count']} FX/transition/weapon modules)"
                )
            )
            print(f"STRICT-FX GATE: {fx_status}")
        if not fx_passed:
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
