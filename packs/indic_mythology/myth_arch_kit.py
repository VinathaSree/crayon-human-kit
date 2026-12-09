#!/usr/bin/env python3
"""
myth_arch_kit.py — 32-Piece Reusable 2.5D Indian Mythology Architecture & Nature Component Kit
for kit_v15.0.0_extensible_broadcast_studio.

Provides 32 modular, storybook-quality warm-crayon 2.5D SVG `<g>` components so creators can
snap together temple interiors, South/North Indian gateways, stepwells, courtyards, battlefields,
sacred groves, waterfalls, ghats, and celestial sky-docks:

  14 Architectural Pieces:
    - carved_temple_pillar
    - ornate_torana_arch
    - nagara_shikhara_spire
    - palace_jharokha_balcony
    - mandapa_pavilion
    - stone_ghat_steps
    - asura_spiked_fortress_wall
    - celestial_cloud_arch
    - dravidian_gopuram_tower
    - stepwell_baori_stairs
    - peacock_torana_gate
    - celestial_pushpaka_dock
    - stone_nandi_mandapa
    - carved_temple_doorway

  9 Sacred Nature & Terrain Pieces:
    - banyan_sacred_tree
    - ashoka_blossom_tree
    - himalayan_snow_peak
    - lotus_pond_cluster
    - sacred_river_ribbon
    - rocky_meditation_ledge
    - volcanic_war_crag
    - waterfall_mountain_cascade
    - sacred_pipal_tree

  9 Foreground Framing & Prop Pieces:
    - hanging_marigold_garland
    - hanging_temple_bell_chain
    - brass_deepstambh_lamp_pillar
    - battlefield_war_banner
    - drifting_cloud_bank
    - shiva_lingam_peetham
    - sacred_tulsi_vrindavan
    - burning_battle_chariot_wreck
    - golden_kalasha_urn

Unified API:
  - Every component accepts `(x=0, y=0, scale=1.0, flip=False, mood="golden_hour", seed=1)`
    and returns a self-contained warm-crayon SVG `<g>` fragment with unique gradient IDs.
  - `ARCH_KIT` registry dict (32 pieces)
  - `place_component(name, x=0, y=0, scale=1.0, flip=False, mood="golden_hour", seed=1)`
  - `render_prop_with_fx(component_name, x=540.0, y=700.0, scale=1.0, fx_specs=None, t=0.5, theme="sacred_prop_glow", w=1080, h=1080, **prop_kwargs)`
  - `render_catalog_sheet(output_png=None, output_svg=None, mood="golden_hour", ...)`
"""

from __future__ import annotations

import io
import itertools
import math
import os
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape as _xml_escape

# ---------------------------------------------------------------------------
# 1. WARM CRAYON PALETTE & MOOD LIGHTING ENGINE
# ---------------------------------------------------------------------------

INK = "#2a1f45"        # primary warm indigo crayon outline
INK_WARM = "#3a2418"   # warm sepia-umber interior carving & grain ink
INK_STONE = "#5a3d2b"  # subtle warm stone linework
PAPER_HI = "#fff6e2"   # warm ivory specular / paper highlight

MOOD_PROFILES: Dict[str, Dict[str, Any]] = {
    "golden_hour": {
        "tint": "#e8a85c",
        "tint_mix": 0.14,
        "hi": "#fce5ad",
        "sh": "#5d4466",
        "ink": "#2a1f45",
        "glow": "#f0b442",
        "flame": "#e87832",
        "water_hi": "#a8d2cc",
        "water_mid": "#5c9a9c",
        "water_deep": "#396876",
        "card_bg": "#f4ead6",
        "sky_card": "#e6d8c4",
    },
    "dawn": {
        "tint": "#e6a49a",
        "tint_mix": 0.16,
        "hi": "#fbe0cf",
        "sh": "#584c74",
        "ink": "#2b2048",
        "glow": "#f2b866",
        "flame": "#e47e42",
        "water_hi": "#c2d4d8",
        "water_mid": "#6e98a8",
        "water_deep": "#44647c",
        "card_bg": "#f5e8de",
        "sky_card": "#e4d4dc",
    },
    "noon": {
        "tint": "#f0deb8",
        "tint_mix": 0.08,
        "hi": "#fff4d8",
        "sh": "#5a4d6e",
        "ink": "#2a1f45",
        "glow": "#ecc04c",
        "flame": "#e27a34",
        "water_hi": "#b2dad4",
        "water_mid": "#589aa2",
        "water_deep": "#366c7a",
        "card_bg": "#f6eedc",
        "sky_card": "#dce4e8",
    },
    "dusk": {
        "tint": "#c46c5c",
        "tint_mix": 0.22,
        "hi": "#f2b484",
        "sh": "#432e54",
        "ink": "#24193a",
        "glow": "#eb9e3e",
        "flame": "#de642c",
        "water_hi": "#b89ca8",
        "water_mid": "#625c7c",
        "water_deep": "#3a3656",
        "card_bg": "#ead8cc",
        "sky_card": "#d4bcc2",
    },
    "night": {
        "tint": "#4a5680",
        "tint_mix": 0.34,
        "hi": "#c6d4e6",
        "sh": "#252444",
        "ink": "#1f1840",
        "glow": "#eab248",
        "flame": "#e27430",
        "water_hi": "#849cb8",
        "water_mid": "#465e82",
        "water_deep": "#2a3958",
        "card_bg": "#d8dce6",
        "sky_card": "#394468",
    },
    "divine": {
        "tint": "#f2cf84",
        "tint_mix": 0.20,
        "hi": "#fff3ce",
        "sh": "#6c526e",
        "ink": "#2d2044",
        "glow": "#f4c85a",
        "flame": "#ea8c3c",
        "water_hi": "#c8dfd4",
        "water_mid": "#6ca4a2",
        "water_deep": "#44747e",
        "card_bg": "#f7eed6",
        "sky_card": "#efe0be",
    },
    "war": {
        "tint": "#a85640",
        "tint_mix": 0.26,
        "hi": "#eba468",
        "sh": "#3c2636",
        "ink": "#261828",
        "glow": "#e88a34",
        "flame": "#d95628",
        "water_hi": "#a8887e",
        "water_mid": "#624e56",
        "water_deep": "#3b2c38",
        "card_bg": "#e8d6c6",
        "sky_card": "#c8a898",
    },
}

_uid_counter = itertools.count(1)


def _uid(prefix: str = "ak") -> str:
    return f"{prefix}_{next(_uid_counter)}"


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    h = hx.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _mix(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t)


def _get_mood(mood: str) -> Dict[str, Any]:
    key = (mood or "golden_hour").strip().lower()
    if key == "moonlit":
        key = "night"
    elif key == "celestial":
        key = "divine"
    elif key == "battlefield":
        key = "war"
    return MOOD_PROFILES.get(key, MOOD_PROFILES["golden_hour"])


def _tone(base: str, m: Dict[str, Any], role: str = "mid") -> str:
    """Blend a base warm-crayon swatch with the active mood lighting."""
    tm = m["tint_mix"]
    if role == "hi":
        return _mix(_mix(base, m["hi"], 0.28), m["tint"], tm * 0.6)
    if role == "sh":
        return _mix(_mix(base, m["sh"], 0.34), m["tint"], tm * 0.4)
    return _mix(base, m["tint"], tm)


def _lin(gid: str, stops: List[Tuple[float, str, float]], x1: float = 0, y1: float = 0, x2: float = 1, y2: float = 0) -> str:
    st = "".join(f'<stop offset="{o:.2f}" stop-color="{c}" stop-opacity="{a:.2f}"/>' for o, c, a in stops)
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def _rad(gid: str, stops: List[Tuple[float, str, float]], cx: float = 0.5, cy: float = 0.5, r: float = 0.5) -> str:
    st = "".join(f'<stop offset="{o:.2f}" stop-color="{c}" stop-opacity="{a:.2f}"/>' for o, c, a in stops)
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>'


def _glint(x: float, y: float, sz: float = 7.0, col: str = "#fff4d6", op: float = 0.88) -> str:
    s2 = sz * 0.24
    return (
        f'<path d="M{x:.1f} {y - sz:.1f} Q{x:.1f} {y - s2:.1f} {x + sz:.1f} {y:.1f} '
        f'Q{x:.1f} {y + s2:.1f} {x:.1f} {y + sz:.1f} Q{x:.1f} {y + s2:.1f} {x - sz:.1f} {y:.1f} '
        f'Q{x:.1f} {y - s2:.1f} {x:.1f} {y - sz:.1f} Z" fill="{col}" stroke="none" opacity="{op:.2f}"/>'
    )


def _crayon_hatch(rng: random.Random, x0: float, y0: float, x1: float, y1: float,
                  count: int, col: str, op: float = 0.22, sw: float = 1.4, horizontal: bool = True) -> str:
    out: List[str] = []
    for _ in range(count):
        px = rng.uniform(x0, x1)
        py = rng.uniform(y0, y1)
        ln = rng.uniform(6.0, 18.0)
        if horizontal:
            dy = rng.uniform(-1.4, 1.4)
            out.append(
                f'<path d="M{px:.1f} {py:.1f} Q{px + ln * 0.5:.1f} {py + dy:.1f} {px + ln:.1f} {py + dy * 0.5:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" opacity="{op:.2f}"/>'
            )
        else:
            dx = rng.uniform(-1.2, 1.2)
            out.append(
                f'<path d="M{px:.1f} {py:.1f} Q{px + dx:.1f} {py + ln * 0.5:.1f} {px + dx * 0.5:.1f} {py + ln:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" opacity="{op:.2f}"/>'
            )
    return "".join(out)


def _diya_flame(cx: float, cy: float, sc: float, m: Dict[str, Any], tilt: float = 0.0) -> str:
    """Warm flickering Indian oil-lamp flame with soft glow halo."""
    gid = _uid("flm")
    glow_c = m["glow"]
    flame_c = m["flame"]
    r_glow = 18.0 * sc
    tip_x = cx + tilt * 3.5 * sc
    tip_y = cy - 15.0 * sc
    defs = f'<defs>{_rad(gid, [(0.0, "#fff4ce", 0.78), (0.42, glow_c, 0.36), (1.0, glow_c, 0.0)])}</defs>'
    return (
        defs
        + f'<circle cx="{cx:.1f}" cy="{cy - 5.0 * sc:.1f}" r="{r_glow:.1f}" fill="url(#{gid})" stroke="none"/>'
        + f'<path d="M{cx:.1f} {cy:.1f} C{cx - 6.0 * sc:.1f} {cy - 3.0 * sc:.1f} '
        f'{cx - 5.0 * sc:.1f} {cy - 10.0 * sc:.1f} {tip_x:.1f} {tip_y:.1f} '
        f'C{cx + 5.0 * sc:.1f} {cy - 10.0 * sc:.1f} {cx + 6.0 * sc:.1f} {cy - 3.0 * sc:.1f} '
        f'{cx:.1f} {cy:.1f} Z" fill="{flame_c}" stroke="{m["ink"]}" stroke-width="{1.2 * sc:.1f}"/>'
        + f'<path d="M{cx:.1f} {cy - 1.2 * sc:.1f} C{cx - 3.0 * sc:.1f} {cy - 3.5 * sc:.1f} '
        f'{cx - 2.2 * sc:.1f} {cy - 8.0 * sc:.1f} {tip_x:.1f} {cy - 11.2 * sc:.1f} '
        f'C{cx + 2.5 * sc:.1f} {cy - 8.0 * sc:.1f} {cx + 3.0 * sc:.1f} {cy - 3.5 * sc:.1f} '
        f'{cx:.1f} {cy - 1.2 * sc:.1f} Z" fill="#fff2c2" stroke="none"/>'
    )


def _wrap(name: str, body: str, x: float = 0, y: float = 0, scale: float = 1.0,
          flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        x = 0.0
    if not math.isfinite(x):
        x = 0.0
    try:
        y = float(y)
    except (TypeError, ValueError):
        y = 0.0
    if not math.isfinite(y):
        y = 0.0
    try:
        scale = float(scale)
    except (TypeError, ValueError):
        scale = 1.0
    if not math.isfinite(scale):
        scale = 1.0
    sx = -scale if flip else scale
    sy = scale
    mood_esc = _xml_escape(str(mood), {'"': '&quot;', "'": '&apos;'})
    return (
        f'<g class="myth-arch-component" data-component="{name}" data-mood="{mood_esc}" data-seed="{seed}" '
        f'transform="translate({x:.2f},{y:.2f}) scale({sx:.4f},{sy:.4f})" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</g>'
    )


# ---------------------------------------------------------------------------
# 2. EIGHT ARCHITECTURAL PIECES
# ---------------------------------------------------------------------------

def carved_temple_pillar(x: float = 0, y: float = 0, scale: float = 1.0,
                         flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ornate carved Indian sandstone temple pillar (adhishthana, fluted shaft, lotus capital, corbel)."""
    m = _get_mood(mood)
    rng = random.Random(seed * 101 + 1)
    ink = m["ink"]
    st_hi = _tone("#ebd3a7", m, "hi")
    st_mid = _tone("#d4ab78", m, "mid")
    st_sh = _tone("#9e724e", m, "sh")
    gold_hi = _tone("#f2cc6e", m, "hi")
    gold_mid = _tone("#cf9838", m, "mid")
    vermil = _tone("#c85238", m, "mid")

    g_shaft = _uid("pil_sh")
    g_cap = _uid("pil_cp")
    defs = (
        "<defs>"
        + _lin(g_shaft, [(0.0, st_hi, 1.0), (0.35, st_mid, 1.0), (0.78, _mix(st_mid, st_sh, 0.65), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_cap, [(0.0, st_hi, 1.0), (0.45, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Ground contact shadow
    parts.append(f'<ellipse cx="4" cy="2" rx="68" ry="12" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Stepped plinth (Adhishthana)
    parts.append(f'<rect x="-56" y="-22" width="112" height="22" rx="3" fill="url(#{g_cap})" stroke="{ink}" stroke-width="3.2"/>')
    parts.append(f'<rect x="-46" y="-42" width="92" height="20" rx="2" fill="url(#{g_cap})" stroke="{ink}" stroke-width="2.8"/>')
    # Carved plinth recessed panel
    parts.append(f'<rect x="-36" y="-37" width="72" height="10" rx="1.5" fill="{st_sh}" opacity="0.35" stroke="{ink}" stroke-width="1.5"/>')
    parts.append(f'<path d="M-54 -20 L54 -20" stroke="{m["hi"]}" stroke-width="2.0" opacity="0.65"/>')

    # Padma-bandha (upward lotus petal base molding)
    parts.append(
        f'<path d="M-40 -42 C-42 -58 -32 -66 -28 -68 L28 -68 C32 -66 42 -58 40 -42 Z" '
        f'fill="url(#{g_cap})" stroke="{ink}" stroke-width="2.8"/>'
    )
    for px in (-28, -14, 0, 14, 28):
        parts.append(
            f'<path d="M{px - 7} -42 Q{px} -62 {px + 7} -42" fill="{_mix(st_hi, st_mid, 0.35)}" stroke="{ink}" stroke-width="1.8"/>'
        )

    # Main carved cylindrical shaft
    parts.append(f'<rect x="-28" y="-220" width="56" height="152" fill="url(#{g_shaft})" stroke="{ink}" stroke-width="3.2"/>')
    # Vertical fluting ribs + specular rim
    for fx in (-18, -8, 2, 12, 20):
        parts.append(f'<line x1="{fx}" y1="-216" x2="{fx}" y2="-72" stroke="{ink}" stroke-width="1.4" opacity="0.45"/>')
    parts.append(f'<line x1="-22" y1="-214" x2="-22" y2="-74" stroke="{m["hi"]}" stroke-width="3.4" opacity="0.62"/>')

    # Central decorative medallion band (Mala-sthana)
    parts.append(f'<rect x="-32" y="-164" width="64" height="32" rx="3" fill="{_mix(st_mid, gold_mid, 0.32)}" stroke="{ink}" stroke-width="2.5"/>')
    parts.append(f'<circle cx="0" cy="-148" r="11" fill="{gold_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<circle cx="0" cy="-148" r="5" fill="{vermil}" stroke="{ink}" stroke-width="1.4"/>')
    # Bead festoons left & right of medallion
    for bx in (-22, -16, 16, 22):
        parts.append(f'<circle cx="{bx}" cy="-148" r="3.0" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>')
    # Hanging pearl swag under band
    parts.append(
        f'<path d="M-28 -132 Q-14 -120 0 -132 Q14 -120 28 -132" fill="none" stroke="{gold_mid}" stroke-width="2.4"/>'
        f'<path d="M-28 -132 Q-14 -120 0 -132 Q14 -120 28 -132" fill="none" stroke="{ink}" stroke-width="1.1"/>'
    )

    # Kumbha (cushion bell capital)
    parts.append(
        f'<path d="M-28 -220 C-42 -224 -44 -240 -34 -248 L34 -248 C44 -240 42 -224 28 -220 Z" '
        f'fill="url(#{g_cap})" stroke="{ink}" stroke-width="2.8"/>'
    )
    parts.append(f'<line x1="-36" y1="-234" x2="36" y2="-234" stroke="{ink}" stroke-width="1.6" opacity="0.55"/>')

    # Flared Potika corbel bracket with scroll volutes
    parts.append(
        f'<path d="M-40 -248 L-66 -266 L-66 -280 L66 -280 L66 -266 L40 -248 Z" '
        f'fill="url(#{g_cap})" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Scroll volutes on bracket underside
    parts.append(
        f'<path d="M-58 -266 C-52 -258 -42 -258 -42 -266 C-42 -270 -48 -270 -48 -266" fill="none" stroke="{ink}" stroke-width="2.0"/>'
        f'<path d="M58 -266 C52 -258 42 -258 42 -266 C42 -270 48 -270 48 -266" fill="none" stroke="{ink}" stroke-width="2.0"/>'
    )
    # Top abacus slab + golden highlight
    parts.append(f'<rect x="-72" y="-294" width="144" height="14" rx="2.5" fill="url(#{g_cap})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<line x1="-68" y1="-290" x2="48" y2="-290" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.72"/>')

    # Subtle stone crayon texture
    parts.append(_crayon_hatch(rng, -24, -214, 14, -76, 10, INK_STONE, 0.24, 1.3, horizontal=False))
    parts.append(_crayon_hatch(rng, -48, -18, 30, -4, 6, INK_STONE, 0.22, 1.2, horizontal=True))

    return _wrap("carved_temple_pillar", "".join(parts), x, y, scale, flip, mood, seed)


def ornate_torana_arch(x: float = 0, y: float = 0, scale: float = 1.0,
                       flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Grand Indian Makara Torana gateway arch with twin pillars, cusped arch, makara scrolls & kalasha crest."""
    m = _get_mood(mood)
    rng = random.Random(seed * 103 + 2)
    ink = m["ink"]
    st_hi = _tone("#edd5a4", m, "hi")
    st_mid = _tone("#d5a66c", m, "mid")
    st_sh = _tone("#966846", m, "sh")
    gold_hi = _tone("#f5cf6c", m, "hi")
    gold_mid = _tone("#cf9432", m, "mid")
    crimson = _tone("#b94234", m, "mid")

    g_st = _uid("tor_st")
    g_au = _uid("tor_au")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.5, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_au, [(0.0, gold_hi, 1.0), (0.55, gold_mid, 1.0), (1.0, _mix(gold_mid, st_sh, 0.5), 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Contact shadows under twin bases
    parts.append(f'<ellipse cx="-92" cy="4" rx="34" ry="8" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')
    parts.append(f'<ellipse cx="92" cy="4" rx="34" ry="8" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')

    # Twin side pillars
    for side in (-1, 1):
        px = side * 92
        parts.append(f'<rect x="{px - 22}" y="-18" width="44" height="18" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
        parts.append(f'<rect x="{px - 15}" y="-146" width="30" height="128" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
        parts.append(f'<rect x="{px - 20}" y="-160" width="40" height="14" rx="2" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.5"/>')
        # Pillar carving ring
        parts.append(f'<rect x="{px - 17}" y="-92" width="34" height="14" rx="2" fill="{crimson}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{px}" cy="-85" r="4" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>')
        parts.append(f'<line x1="{px - 10}" y1="-142" x2="{px - 10}" y2="-22" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.60"/>')

    # Main grand sweeping multifoil cusped arch body
    outer_arch = (
        "M-112 -160 C-116 -230 -64 -268 0 -272 C64 -268 116 -230 112 -160 "
        "L78 -160 C74 -180 62 -190 50 -196 C46 -212 30 -222 14 -222 "
        "C6 -234 -6 -234 -14 -222 C-30 -222 -46 -212 -50 -196 "
        "C-62 -190 -74 -180 -78 -160 Z"
    )
    parts.append(f'<path d="{outer_arch}" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.2"/>')

    # Inner golden filigree arch band
    inner_band = (
        "M-98 -162 C-100 -218 -54 -252 0 -256 C54 -252 100 -218 98 -162"
    )
    parts.append(f'<path d="{inner_band}" fill="none" stroke="{gold_hi}" stroke-width="7.5" opacity="0.88"/>')
    parts.append(f'<path d="{inner_band}" fill="none" stroke="{ink}" stroke-width="2.0"/>')

    # Ornamental scrollwork beads along the arch
    for deg in range(-72, 73, 18):
        rad = math.radians(deg)
        bx = math.sin(rad) * 86
        by = -168 - math.cos(rad) * 82
        parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.2" fill="{crimson}" stroke="{ink}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{bx - 1:.1f}" cy="{by - 1:.1f}" r="1.4" fill="{gold_hi}" stroke="none"/>')

    # Stylized Makara dragon-scroll finials flanking the arch shoulders
    for side in (-1, 1):
        parts.append(
            f'<path d="M{side * 106} -176 C{side * 136} -180 {side * 144} -208 {side * 124} -216 '
            f'C{side * 112} -220 {side * 108} -204 {side * 118} -200 '
            f'C{side * 124} -198 {side * 124} -190 {side * 114} -190" '
            f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.6"/>'
        )

    # Central crowning Kirtimukha / Golden Kalasha Crest
    parts.append(
        f'<path d="M-24 -264 C-22 -284 -10 -296 0 -306 C10 -296 22 -284 24 -264 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.8"/>'
    )
    parts.append(f'<circle cx="0" cy="-276" r="10" fill="{crimson}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<circle cx="0" cy="-276" r="4.5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>')
    parts.append(_glint(0, -304, 7.5, m["hi"], 0.90))

    # Delicate hanging gold tassels inside the arch
    for tx, ty in ((-54, -196), (0, -228), (54, -196)):
        parts.append(f'<line x1="{tx}" y1="{ty}" x2="{tx}" y2="{ty + 18}" stroke="{gold_mid}" stroke-width="2.2"/>')
        parts.append(f'<path d="M{tx - 5} {ty + 18} Q{tx} {ty + 30} {tx + 5} {ty + 18} Z" fill="{crimson}" stroke="{ink}" stroke-width="1.5"/>')

    parts.append(_crayon_hatch(rng, -104, -138, -80, -24, 6, INK_STONE, 0.22, 1.2, horizontal=False))
    parts.append(_crayon_hatch(rng, 80, -138, 104, -24, 6, INK_STONE, 0.22, 1.2, horizontal=False))

    return _wrap("ornate_torana_arch", "".join(parts), x, y, scale, flip, mood, seed)


def nagara_shikhara_spire(x: float = 0, y: float = 0, scale: float = 1.0,
                          flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """North Indian Nagara temple tower (Rekha-prasada curvilinear shikhara, urushringas, amalaka, kalasha & flag)."""
    m = _get_mood(mood)
    rng = random.Random(seed * 107 + 3)
    ink = m["ink"]
    st_hi = _tone("#eed4a0", m, "hi")
    st_mid = _tone("#d49c62", m, "mid")
    st_sh = _tone("#945e3e", m, "sh")
    gold_hi = _tone("#f4cf6a", m, "hi")
    gold_mid = _tone("#ce9232", m, "mid")
    saffron = _tone("#e06e2e", m, "mid")

    g_tow = _uid("nag_tw")
    g_au = _uid("nag_au")
    defs = (
        "<defs>"
        + _lin(g_tow, [(0.0, st_hi, 1.0), (0.42, st_mid, 1.0), (0.82, _mix(st_mid, st_sh, 0.65), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_au, [(0.0, gold_hi, 1.0), (0.55, gold_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="6" cy="4" rx="108" ry="13" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')

    # Stepped Pitha base & Jangha wall section
    parts.append(f'<rect x="-94" y="-22" width="188" height="22" rx="3" fill="url(#{g_tow})" stroke="{ink}" stroke-width="3.2"/>')
    parts.append(f'<rect x="-78" y="-74" width="156" height="52" rx="2" fill="url(#{g_tow})" stroke="{ink}" stroke-width="3.0"/>')
    # Arched sanctum niche on Jangha
    parts.append(
        f'<path d="M-24 -22 L-24 -52 Q0 -70 24 -52 L24 -22 Z" fill="{_mix(st_sh, ink, 0.35)}" stroke="{ink}" stroke-width="2.4"/>'
    )
    parts.append(f'<path d="M-16 -22 L-16 -48 Q0 -60 16 -48 L16 -22 Z" fill="{m["glow"]}" opacity="0.38" stroke="none"/>')
    # Flanking side niches
    for sx in (-54, 54):
        parts.append(f'<path d="M{sx - 10} -28 L{sx - 10} -54 Q{sx} -64 {sx + 10} -54 L{sx + 10} -28 Z" fill="{st_sh}" opacity="0.55" stroke="{ink}" stroke-width="1.8"/>')

    # Main curvilinear Rekha-prasada Shikhara tower body
    parts.append(
        f'<path d="M-74 -74 C-72 -144 -52 -208 -26 -254 L26 -254 C52 -208 72 -144 74 -74 Z" '
        f'fill="url(#{g_tow})" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Horizontal bhumi tier ribs across the shikhara
    for ty, tw in ((-96, 70), (-118, 65), (-140, 59), (-162, 52), (-184, 45), (-206, 38), (-228, 31)):
        parts.append(f'<line x1="{-tw}" y1="{ty}" x2="{tw}" y2="{ty}" stroke="{ink}" stroke-width="1.6" opacity="0.58"/>')
        parts.append(f'<line x1="{-tw + 4}" y1="{ty - 2.5}" x2="{tw * 0.25:.1f}" y2="{ty - 2.5}" stroke="{m["hi"]}" stroke-width="1.6" opacity="0.55"/>')

    # Miniature Urushringa (leaning secondary spirelets) on left & right flanks
    for side in (-1, 1):
        # Lower urushringa
        parts.append(
            f'<path d="M{side * 78} -74 C{side * 80} -112 {side * 68} -144 {side * 54} -162 '
            f'C{side * 44} -144 {side * 42} -112 {side * 44} -74 Z" '
            f'fill="url(#{g_tow})" stroke="{ink}" stroke-width="2.4"/>'
        )
        # Upper urushringa
        parts.append(
            f'<path d="M{side * 58} -132 C{side * 58} -166 {side * 46} -196 {side * 34} -212 '
            f'C{side * 26} -196 {side * 24} -166 {side * 26} -132 Z" '
            f'fill="url(#{g_tow})" stroke="{ink}" stroke-width="2.2"/>'
        )
        # Mini amalaka crowns on spirelets
        parts.append(f'<ellipse cx="{side * 54}" cy="-164" rx="8" ry="4" fill="url(#{g_au})" stroke="{ink}" stroke-width="1.6"/>')
        parts.append(f'<ellipse cx="{side * 34}" cy="-214" rx="7" ry="3.5" fill="url(#{g_au})" stroke="{ink}" stroke-width="1.5"/>')

    # Central projecting Ratha rib with carved Gavaksha (chaitya-arch) fretwork
    parts.append(
        f'<path d="M-24 -74 C-22 -140 -16 -204 -10 -254 L10 -254 C16 -204 22 -140 24 -74 Z" '
        f'fill="{_mix(st_hi, st_mid, 0.45)}" stroke="{ink}" stroke-width="2.2"/>'
    )
    for cy in (-96, -124, -152, -180, -208, -234):
        parts.append(f'<path d="M-10 {cy} Q0 {cy - 12} 10 {cy}" fill="none" stroke="{ink}" stroke-width="1.5" opacity="0.65"/>')

    # Crowning fluted Amalaka disc
    parts.append(f'<ellipse cx="0" cy="-264" rx="30" ry="12" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.8"/>')
    for ax in (-20, -10, 0, 10, 20):
        parts.append(f'<line x1="{ax}" y1="-274" x2="{ax}" y2="-254" stroke="{ink}" stroke-width="1.4" opacity="0.65"/>')

    # Golden Kalasha pot finial & spire tip
    parts.append(
        f'<path d="M-11 -274 C-14 -284 -6 -292 0 -298 C6 -292 14 -284 11 -274 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.2"/>'
    )
    parts.append(f'<line x1="0" y1="-298" x2="0" y2="-326" stroke="{ink}" stroke-width="2.6"/>')
    # Fluttering saffron temple Dhwaja flag
    w_off = rng.uniform(-3.0, 3.0)
    parts.append(
        f'<path d="M0 -324 Q24 -328 48 {-318 + w_off:.1f} L34 {-310 + w_off * 0.5:.1f} '
        f'L50 {-302 + w_off:.1f} Q24 -308 0 -304 Z" fill="{saffron}" stroke="{ink}" stroke-width="2.0"/>'
    )
    parts.append(_glint(0, -326, 6.5, m["hi"], 0.88))

    return _wrap("nagara_shikhara_spire", "".join(parts), x, y, scale, flip, mood, seed)


def palace_jharokha_balcony(x: float = 0, y: float = 0, scale: float = 1.0,
                            flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ornate Rajput/Indian overhanging stone Jharokha balcony with brackets, jali balustrade, cusped arch & bangaldar roof."""
    m = _get_mood(mood)
    rng = random.Random(seed * 109 + 4)
    ink = m["ink"]
    sand_hi = _tone("#f0d3aa", m, "hi")
    sand_mid = _tone("#d8a476", m, "mid")
    sand_sh = _tone("#9c684c", m, "sh")
    gold_hi = _tone("#f2cb68", m, "hi")
    crimson = _tone("#b63d38", m, "mid")
    interior = _tone("#4b324a", m, "sh")

    g_st = _uid("jha_st")
    g_rf = _uid("jha_rf")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, sand_hi, 1.0), (0.5, sand_mid, 1.0), (1.0, sand_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_rf, [(0.0, _tone("#e8b878", m, "hi"), 1.0), (0.5, _tone("#c98650", m, "mid"), 1.0), (1.0, sand_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Supporting scrolled Madala brackets underneath
    for bx in (-66, -24, 24, 66):
        parts.append(
            f'<path d="M{bx - 10} -48 L{bx + 10} -48 L{bx + 6} -12 Q{bx} 2 {bx - 6} -12 Z" '
            f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.4"/>'
        )
        parts.append(f'<circle cx="{bx}" cy="-28" r="3.5" fill="{sand_hi}" stroke="{ink}" stroke-width="1.3"/>')

    # Projecting floor slab with lotus-drop frieze
    parts.append(f'<rect x="-86" y="-64" width="172" height="16" rx="3" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<line x1="-82" y1="-60" x2="62" y2="-60" stroke="{m["hi"]}" stroke-width="2.2" opacity="0.68"/>')

    # Dark cozy palace interior alcove behind the columns
    parts.append(f'<rect x="-64" y="-176" width="128" height="112" fill="{interior}" stroke="{ink}" stroke-width="2.4"/>')
    # Warm interior lantern glow inside alcove
    g_in = _uid("jha_in")
    parts.append(
        f'<defs>{_rad(g_in, [(0.0, m["glow"], 0.52), (0.65, m["flame"], 0.16), (1.0, interior, 0.0)])}</defs>'
        f'<circle cx="0" cy="-126" r="52" fill="url(#{g_in})" stroke="none"/>'
    )

    # Draped crimson & gold silk canopy valance inside arch
    parts.append(
        f'<path d="M-64 -176 L64 -176 L64 -148 Q42 -136 22 -148 Q0 -134 -22 -148 Q-42 -136 -64 -148 Z" '
        f'fill="{crimson}" stroke="{ink}" stroke-width="2.2"/>'
    )
    parts.append(
        f'<path d="M-62 -150 Q-42 -139 -22 -150 Q0 -137 22 -150 Q42 -139 62 -150" '
        f'fill="none" stroke="{gold_hi}" stroke-width="2.4"/>'
    )

    # Carved sandstone Jali balustrade (parapet)
    parts.append(f'<rect x="-78" y="-102" width="156" height="38" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
    for jx in (-52, 0, 52):
        parts.append(f'<rect x="{jx - 20}" y="-95" width="40" height="24" rx="2" fill="{sand_sh}" opacity="0.38" stroke="{ink}" stroke-width="1.6"/>')
        # Diamond jali lattice lines
        parts.append(
            f'<path d="M{jx - 18} -83 L{jx} -93 L{jx + 18} -83 L{jx} -73 Z" '
            f'fill="none" stroke="{sand_hi}" stroke-width="1.5" opacity="0.82"/>'
        )

    # Slender carved columns supporting the cusped arch
    for cx in (-66, 66):
        parts.append(f'<rect x="{cx - 8}" y="-182" width="16" height="80" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.5"/>')
        parts.append(f'<rect x="{cx - 11}" y="-186" width="22" height="8" rx="1.5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')

    # Multifoil cusped Rajput arch framing the balcony opening
    parts.append(
        f'<path d="M-74 -186 L74 -186 L74 -156 C58 -156 54 -170 40 -170 C28 -170 22 -180 0 -180 '
        f'C-22 -180 -28 -170 -40 -170 C-54 -170 -58 -156 -74 -156 Z" '
        f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.6"/>'
    )

    # Curved Bangaldar eaves (Chhajja) & domed pavilion crown
    parts.append(
        f'<path d="M-98 -182 Q0 -202 98 -182 L88 -198 Q0 -216 -88 -198 Z" '
        f'fill="url(#{g_rf})" stroke="{ink}" stroke-width="3.0"/>'
    )
    parts.append(
        f'<path d="M-66 -202 C-62 -236 -30 -254 0 -258 C30 -254 62 -236 66 -202 Z" '
        f'fill="url(#{g_rf})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Inverted lotus petals on dome crown + golden finial
    parts.append(f'<path d="M-24 -248 Q0 -266 24 -248 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<path d="M0 -258 L0 -282" stroke="{ink}" stroke-width="2.5"/>')
    parts.append(f'<circle cx="0" cy="-272" r="6" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')
    parts.append(_glint(0, -282, 5.5, m["hi"], 0.88))

    parts.append(_crayon_hatch(rng, -54, -236, 18, -208, 7, INK_STONE, 0.20, 1.2, horizontal=True))

    return _wrap("palace_jharokha_balcony", "".join(parts), x, y, scale, flip, mood, seed)


def mandapa_pavilion(x: float = 0, y: float = 0, scale: float = 1.0,
                     flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Open-air pillared temple Mandapa pavilion with 2.5D depth columns, cusped arches & tiered phamsana dome."""
    m = _get_mood(mood)
    rng = random.Random(seed * 113 + 5)
    ink = m["ink"]
    st_hi = _tone("#eed8ac", m, "hi")
    st_mid = _tone("#d6a974", m, "mid")
    st_sh = _tone("#966948", m, "sh")
    back_st = _mix(st_sh, m["sh"], 0.35)
    gold_hi = _tone("#f4cf6a", m, "hi")
    crimson = _tone("#b94438", m, "mid")

    g_st = _uid("mnd_st")
    g_rf = _uid("mnd_rf")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.5, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_rf, [(0.0, _tone("#e6b672", m, "hi"), 1.0), (0.55, _tone("#c68848", m, "mid"), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="6" cy="5" rx="134" ry="14" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')

    # Back-row depth pillars (recessed & darker for 2.5D depth)
    for bx in (-62, 62):
        parts.append(f'<rect x="{bx - 8}" y="-140" width="16" height="106" fill="{back_st}" stroke="{ink}" stroke-width="2.0" opacity="0.88"/>')

    # Stepped Mandapa plinth platform
    parts.append(f'<rect x="-126" y="-16" width="252" height="16" rx="3" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.2"/>')
    parts.append(f'<rect x="-112" y="-34" width="224" height="18" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
    # Central entrance steps
    parts.append(f'<rect x="-34" y="-12" width="68" height="12" rx="1.5" fill="{st_hi}" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(f'<rect x="-26" y="-24" width="52" height="12" rx="1.5" fill="{st_mid}" stroke="{ink}" stroke-width="2.0"/>')

    # Front carved pillars (4 columns: outer pair + inner framing pair)
    for fx in (-94, -44, 44, 94):
        parts.append(f'<rect x="{fx - 9}" y="-146" width="18" height="112" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.6"/>')
        parts.append(f'<rect x="{fx - 13}" y="-42" width="26" height="8" rx="1.5" fill="{st_mid}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<rect x="{fx - 13}" y="-154" width="26" height="9" rx="1.5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<line x1="{fx - 4}" y1="-142" x2="{fx - 4}" y2="-44" stroke="{m["hi"]}" stroke-width="2.2" opacity="0.62"/>')

    # Scalloped arches & crimson silk festoons between columns
    for ax1, ax2 in ((-88, -50), (-38, 38), (50, 88)):
        midx = (ax1 + ax2) * 0.5
        parts.append(
            f'<path d="M{ax1} -146 Q{midx} -128 {ax2} -146" fill="none" stroke="{crimson}" stroke-width="4.5"/>'
            f'<path d="M{ax1} -146 Q{midx} -128 {ax2} -146" fill="none" stroke="{ink}" stroke-width="1.6"/>'
        )
        parts.append(f'<circle cx="{midx:.1f}" cy="-135" r="3.5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>')

    # Projecting Chhajja cornice eaves
    parts.append(
        f'<path d="M-126 -152 L-114 -168 L114 -168 L126 -152 Z" fill="url(#{g_rf})" stroke="{ink}" stroke-width="3.0"/>'
    )

    # Tiered Phamsana pyramidal stepped roof
    tiers = [
        (-102, -168, 204, 18),
        (-82, -186, 164, 18),
        (-60, -204, 120, 16),
    ]
    for tx, ty, tw, th in tiers:
        parts.append(
            f'<path d="M{tx} {ty} L{tx + 12} {ty - th} L{tx + tw - 12} {ty - th} L{tx + tw} {ty} Z" '
            f'fill="url(#{g_rf})" stroke="{ink}" stroke-width="2.6"/>'
        )
        parts.append(f'<line x1="{tx + 14}" y1="{ty - th + 3}" x2="{tx + tw * 0.45:.1f}" y2="{ty - th + 3}" stroke="{m["hi"]}" stroke-width="2.0" opacity="0.62"/>')

    # Central lotus dome & golden kalasha spire
    parts.append(f'<path d="M-40 -220 C-36 -248 -14 -260 0 -264 C14 -260 36 -248 40 -220 Z" fill="url(#{g_rf})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(f'<circle cx="0" cy="-272" r="8" fill="{gold_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<line x1="0" y1="-280" x2="0" y2="-298" stroke="{ink}" stroke-width="2.4"/>')
    # Corner mini kalasha finials
    for kx in (-96, 96):
        parts.append(f'<circle cx="{kx}" cy="-174" r="5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.6"/>')
    parts.append(_glint(0, -298, 6.5, m["hi"], 0.88))

    parts.append(_crayon_hatch(rng, -96, -30, 80, -18, 8, INK_STONE, 0.20, 1.2, horizontal=True))

    return _wrap("mandapa_pavilion", "".join(parts), x, y, scale, flip, mood, seed)


def stone_ghat_steps(x: float = 0, y: float = 0, scale: float = 1.0,
                     flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Sacred Ganga riverfront sandstone ghat steps with flanking parapet bollards, glowing diyas & lapping river edge."""
    m = _get_mood(mood)
    rng = random.Random(seed * 127 + 6)
    ink = m["ink"]
    st_hi = _tone("#eed6ac", m, "hi")
    st_mid = _tone("#d4aa7c", m, "mid")
    st_sh = _tone("#966c50", m, "sh")
    w_mid = m["water_mid"]
    w_hi = m["water_hi"]
    marigold = _tone("#e68830", m, "mid")

    g_st = _uid("ght_st")
    g_wt = _uid("ght_wt")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.55, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_wt, [(0.0, w_hi, 0.92), (0.5, w_mid, 0.96), (1.0, m["water_deep"], 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Perspective descending sandstone ghat steps (6 broad treads + risers)
    step_count = 6
    for i in range(step_count):
        t = i / (step_count - 1)
        y_top = -132 + i * 21
        half_w = 88 + t * 44
        tread_h = 11
        riser_h = 10
        tread_col = _mix(st_hi, st_mid, 0.25 + t * 0.25)
        riser_col = _mix(st_mid, st_sh, 0.45 + t * 0.25)
        # Tread top face
        parts.append(
            f'<polygon points="{-half_w + 5:.1f},{y_top:.1f} {half_w - 5:.1f},{y_top:.1f} '
            f'{half_w:.1f},{y_top + tread_h:.1f} {-half_w:.1f},{y_top + tread_h:.1f}" '
            f'fill="{tread_col}" stroke="{ink}" stroke-width="2.4"/>'
        )
        # Riser vertical face
        parts.append(
            f'<rect x="{-half_w:.1f}" y="{y_top + tread_h:.1f}" width="{half_w * 2:.1f}" height="{riser_h}" '
            f'fill="{riser_col}" stroke="{ink}" stroke-width="2.2"/>'
        )
        # Vertical stone block mortar joints
        for j in range(-2, 3):
            jx = j * (half_w * 0.36) + (i % 2) * 10
            if abs(jx) < half_w - 10:
                parts.append(f'<line x1="{jx:.1f}" y1="{y_top + tread_h:.1f}" x2="{jx:.1f}" y2="{y_top + tread_h + riser_h:.1f}" stroke="{ink}" stroke-width="1.3" opacity="0.45"/>')

    # Flanking stepped side parapet walls with carved stone bollards
    for side in (-1, 1):
        parts.append(
            f'<polygon points="{side * 86},-152 {side * 104},-152 {side * 144},-14 {side * 124},-14" '
            f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>'
        )
        # Top lotus bollard pillar at upper corner
        bx = side * 94
        parts.append(f'<rect x="{bx - 12}" y="-176" width="24" height="26" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.5"/>')
        parts.append(f'<path d="M{bx - 14} -176 Q{bx} -196 {bx + 14} -176 Z" fill="{st_hi}" stroke="{ink}" stroke-width="2.4"/>')
        parts.append(f'<circle cx="{bx}" cy="-190" r="4.5" fill="{_tone("#f2c864", m, "hi")}" stroke="{ink}" stroke-width="1.5"/>')

    # Gentle lapping sacred river water edge at the base of the steps
    parts.append(
        f'<path d="M-148 -14 Q-96 -22 -42 -12 Q14 -2 68 -14 Q112 -22 148 -12 L148 22 '
        f'Q74 32 0 22 Q-74 32 -148 20 Z" fill="url(#{g_wt})" stroke="{ink}" stroke-width="2.6"/>'
    )
    # Soft foam, shimmer lines & warm golden diya reflections on the river water
    parts.append(
        f'<path d="M-126 -8 Q-66 -14 -12 -6 M24 -6 Q76 -14 128 -6" fill="none" stroke="{PAPER_HI}" stroke-width="2.4" opacity="0.76"/>'
        f'<path d="M-92 8 Q-36 14 18 8 M48 10 Q90 6 122 12" fill="none" stroke="{m["hi"]}" stroke-width="2.0" opacity="0.62"/>'
        f'<ellipse cx="-18" cy="4" rx="14" ry="3.2" fill="{m["glow"]}" opacity="0.52" stroke="none"/>'
        f'<ellipse cx="-18" cy="11" rx="9" ry="2.2" fill="{m["glow"]}" opacity="0.38" stroke="none"/>'
        f'<ellipse cx="58" cy="6" rx="12" ry="2.8" fill="{m["glow"]}" opacity="0.42" stroke="none"/>'
    )

    # Glowing earthen diya lamps resting on the steps
    for dx, dy in ((-62, -64), (58, -42), (-18, -22)):
        parts.append(f'<path d="M{dx - 9} {dy} Q{dx} {dy + 8} {dx + 9} {dy} Z" fill="{_tone("#b85d38", m, "mid")}" stroke="{ink}" stroke-width="1.6"/>')
        parts.append(_diya_flame(dx, dy - 1, 0.72, m, tilt=rng.uniform(-0.4, 0.4)))

    # Scattered marigold petals on steps
    for _ in range(7):
        px = rng.uniform(-76, 76)
        py = rng.uniform(-118, -28)
        parts.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="3.4" ry="2.0" fill="{marigold}" stroke="none" opacity="0.82"/>')

    return _wrap("stone_ghat_steps", "".join(parts), x, y, scale, flip, mood, seed)


def asura_spiked_fortress_wall(x: float = 0, y: float = 0, scale: float = 1.0,
                               flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Dark volcanic-basalt & bronze Asura citadel rampart with horned battlements, iron spikes & ember braziers."""
    m = _get_mood(mood)
    rng = random.Random(seed * 131 + 7)
    ink = m["ink"]
    bas_hi = _tone("#6a5874", m, "hi")
    bas_mid = _tone("#453552", m, "mid")
    bas_dk = _tone("#2d2138", m, "sh")
    bronze_hi = _tone("#c99254", m, "hi")
    bronze_mid = _tone("#8f5d38", m, "mid")
    ember = _tone("#e2682e", m, "mid")

    g_wall = _uid("asu_wl")
    g_brz = _uid("asu_bz")
    defs = (
        "<defs>"
        + _lin(g_wall, [(0.0, bas_hi, 1.0), (0.35, bas_mid, 1.0), (1.0, bas_dk, 1.0)], 0, 0, 1, 0)
        + _lin(g_brz, [(0.0, bronze_hi, 1.0), (0.55, bronze_mid, 1.0), (1.0, bas_dk, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="4" cy="5" rx="142" ry="13" fill="{bas_dk}" opacity="0.42" stroke="none"/>')

    # Heavy battered cyclopean basalt rampart body
    parts.append(
        f'<polygon points="-136,0 -122,-156 122,-156 136,0" fill="url(#{g_wall})" stroke="{ink}" stroke-width="3.4"/>'
    )
    # Cyclopean stone courses & vertical joints
    for row_y in (-38, -78, -118):
        hw = 132 + row_y * 0.09
        parts.append(f'<line x1="{-hw:.1f}" y1="{row_y}" x2="{hw:.1f}" y2="{row_y}" stroke="{ink}" stroke-width="2.0" opacity="0.72"/>')
        parts.append(f'<line x1="{-hw + 4:.1f}" y1="{row_y + 2.5}" x2="{hw - 4:.1f}" y2="{row_y + 2.5}" stroke="{bas_hi}" stroke-width="1.3" opacity="0.38"/>')
    for rx, ry0, ry1 in ((-74, -156, -118), (-18, -156, -118), (44, -156, -118), (-92, -118, -78), (82, -118, -78), (-66, -78, -38), (66, -78, -38)):
        parts.append(f'<line x1="{rx}" y1="{ry0}" x2="{rx}" y2="{ry1}" stroke="{ink}" stroke-width="1.8" opacity="0.65"/>')

    # Jagged horn-curved bronze & iron battlements (merlons) along top
    merlons = (-104, -52, 0, 52, 104)
    for mx in merlons:
        parts.append(
            f'<path d="M{mx - 20} -156 L{mx - 16} -196 Q{mx - 10} -218 {mx - 24} -226 '
            f'Q{mx - 4} -216 {mx} -192 Q{mx + 4} -216 {mx + 24} -226 '
            f'Q{mx + 10} -218 {mx + 16} -196 L{mx + 20} -156 Z" '
            f'fill="url(#{g_wall})" stroke="{ink}" stroke-width="2.8"/>'
        )
        # Bronze rivet stud on merlon
        parts.append(f'<circle cx="{mx}" cy="-174" r="4.2" fill="url(#{g_brz})" stroke="{ink}" stroke-width="1.4"/>')

    # Central iron-spiked fortress gate / portcullis embrasure
    parts.append(
        f'<path d="M-38 0 L-38 -84 Q0 -114 38 -84 L38 0 Z" fill="{bas_dk}" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Glowing crimson-ember interior furnace haze behind portcullis bars
    g_em = _uid("asu_em")
    parts.append(
        f'<defs>{_rad(g_em, [(0.0, ember, 0.65), (0.6, "#8c2c24", 0.25), (1.0, bas_dk, 0.0)])}</defs>'
        f'<ellipse cx="0" cy="-42" rx="34" ry="44" fill="url(#{g_em})" stroke="none"/>'
    )
    # Iron portcullis vertical & horizontal spiked bars
    for gx in (-24, -12, 0, 12, 24):
        parts.append(f'<line x1="{gx}" y1="-94" x2="{gx}" y2="0" stroke="{bronze_mid}" stroke-width="3.0"/>')
    for gy in (-72, -48, -24):
        parts.append(f'<line x1="-36" y1="{gy}" x2="36" y2="{gy}" stroke="{bronze_mid}" stroke-width="2.6"/>')
    # Fierce forged-bronze Asura spiked war-shield crest above the gate
    parts.append(
        f'<polygon points="0,-148 16,-132 12,-112 0,-104 -12,-112 -16,-132" '
        f'fill="url(#{g_brz})" stroke="{ink}" stroke-width="2.4"/>'
    )
    parts.append(f'<polygon points="0,-138 7,-126 0,-114 -7,-126" fill="{ember}" stroke="{ink}" stroke-width="1.5"/>')
    # Sweeping curved iron war-horns flanking the shield
    parts.append(
        f'<path d="M-14 -130 C-28 -134 -36 -146 -32 -156 C-26 -146 -18 -140 -10 -138" '
        f'fill="{bronze_hi}" stroke="{ink}" stroke-width="1.8"/>'
        f'<path d="M14 -130 C28 -134 36 -146 32 -156 C26 -146 18 -140 10 -138" '
        f'fill="{bronze_hi}" stroke="{ink}" stroke-width="1.8"/>'
    )
    # Projecting forged-iron defense spikes along the lower rampart face
    for spx in (-112, -88, -64, 64, 88, 112):
        parts.append(f'<polygon points="{spx - 4},-38 {spx},-56 {spx + 4},-38" fill="{bronze_mid}" stroke="{ink}" stroke-width="1.5"/>')

    # Twin wall-mounted ember braziers casting warm amber bounce light
    for sx in (-82, 82):
        parts.append(
            f'<path d="M{sx - 15} -106 L{sx + 15} -106 L{sx + 9} -92 L{sx - 9} -92 Z" '
            f'fill="url(#{g_brz})" stroke="{ink}" stroke-width="2.2"/>'
        )
        parts.append(_diya_flame(sx, -106, 1.15, m, tilt=rng.uniform(-0.35, 0.35)))

    return _wrap("asura_spiked_fortress_wall", "".join(parts), x, y, scale, flip, mood, seed)


def celestial_cloud_arch(x: float = 0, y: float = 0, scale: float = 1.0,
                         flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ethereal Swarga/Vaikuntha heavenly cloud gateway arch with gold-rimmed clouds, pearl festoon & divine radiance."""
    m = _get_mood(mood)
    rng = random.Random(seed * 137 + 8)
    ink = _mix(m["ink"], "#6d5072", 0.32)
    cld_hi = _tone("#fff5e0", m, "hi")
    cld_mid = _tone("#f2dfc8", m, "mid")
    cld_sh = _tone("#c9aec4", m, "sh")
    gold_hi = _tone("#f6d67a", m, "hi")
    gold_mid = _tone("#d4a042", m, "mid")

    g_rad = _uid("cel_rd")
    g_cld = _uid("cel_cl")
    defs = (
        "<defs>"
        + _rad(g_rad, [(0.0, m["hi"], 0.65), (0.48, m["glow"], 0.28), (1.0, m["glow"], 0.0)], 0.5, 0.58, 0.52)
        + _lin(g_cld, [(0.0, cld_hi, 1.0), (0.65, cld_mid, 1.0), (1.0, cld_sh, 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Soft divine radiance halo inside the cloud archway
    parts.append(f'<ellipse cx="0" cy="-118" rx="110" ry="116" fill="url(#{g_rad})" stroke="none"/>')

    # Delicate radiating golden sunbeams from arch center
    for deg in range(-65, 66, 26):
        rad = math.radians(deg)
        x2 = math.sin(rad) * 116
        y2 = -105 - math.cos(rad) * 112
        parts.append(f'<line x1="0" y1="-105" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{gold_hi}" stroke-width="2.2" opacity="0.45"/>')

    # Golden lotus-petal celestial ring framing the archway
    parts.append(
        f'<path d="M-86 -18 A88 94 0 1 1 86 -18" fill="none" stroke="{gold_mid}" stroke-width="7.5" opacity="0.90"/>'
        f'<path d="M-86 -18 A88 94 0 1 1 86 -18" fill="none" stroke="{gold_hi}" stroke-width="3.2"/>'
        f'<path d="M-86 -18 A88 94 0 1 1 86 -18" fill="none" stroke="{ink}" stroke-width="1.6"/>'
    )

    # Continuous sculpted billowing Pahari cloud archway (seamless outer contour)
    outer_cloud = (
        "M-126 -4 C-140 -18 -134 -44 -116 -52 C-134 -70 -128 -102 -106 -114 "
        "C-118 -138 -102 -168 -76 -174 C-72 -200 -42 -218 -16 -212 "
        "C-4 -232 24 -232 34 -212 C60 -216 84 -196 82 -172 "
        "C108 -164 120 -136 108 -112 C130 -100 136 -68 118 -50 "
        "C136 -40 140 -16 126 -4 C112 10 82 10 72 -4 "
        "C62 -16 74 -34 80 -48 C68 -64 78 -88 76 -108 "
        "C64 -128 54 -152 34 -164 C14 -176 -14 -176 -34 -164 "
        "C-54 -152 -64 -128 -76 -108 C-78 -88 -68 -64 -80 -48 "
        "C-74 -34 -62 -16 -72 -4 C-82 10 -112 10 -126 -4 Z"
    )
    # Soft under-shadow offset
    parts.append(f'<g transform="translate(0, 6)"><path d="{outer_cloud}" fill="{cld_sh}" opacity="0.62" stroke="none"/></g>')
    # Main continuous cloud arch body
    parts.append(f'<path d="{outer_cloud}" fill="url(#{g_cld})" stroke="{ink}" stroke-width="2.6"/>')
    # Sunlit golden-ivory outer cumulus highlights
    parts.append(
        f'<path d="M-112 -56 C-122 -76 -114 -100 -96 -110" fill="none" stroke="{gold_hi}" stroke-width="3.6" opacity="0.86"/>'
        f'<path d="M-98 -122 C-102 -146 -88 -164 -68 -168" fill="none" stroke="{PAPER_HI}" stroke-width="3.8" opacity="0.88"/>'
        f'<path d="M-64 -180 C-56 -202 -32 -212 -10 -206" fill="none" stroke="{PAPER_HI}" stroke-width="4.2" opacity="0.90"/>'
        f'<path d="M-2 -214 C10 -224 26 -222 36 -206" fill="none" stroke="{PAPER_HI}" stroke-width="4.2" opacity="0.90"/>'
        f'<path d="M46 -206 C68 -204 80 -186 76 -166" fill="none" stroke="{gold_hi}" stroke-width="3.6" opacity="0.86"/>'
        f'<path d="M96 -158 C112 -144 114 -124 102 -108" fill="none" stroke="{gold_hi}" stroke-width="3.4" opacity="0.80"/>'
    )
    # Delicate internal Rajput cloud-scroll curls along the arch
    parts.append(
        f'<path d="M-92 -24 Q-102 -36 -88 -42 M92 -24 Q102 -36 88 -42" fill="none" stroke="{ink}" stroke-width="1.6" opacity="0.48"/>'
        f'<path d="M-86 -136 Q-74 -148 -62 -138 M86 -136 Q74 -148 62 -138" fill="none" stroke="{ink}" stroke-width="1.6" opacity="0.48"/>'
        f'<path d="M-24 -186 Q0 -198 24 -186" fill="none" stroke="{ink}" stroke-width="1.6" opacity="0.48"/>'
    )

    # Floating pearl & gold celestial festoon draped beneath the crown
    parts.append(f'<path d="M-64 -162 Q0 -132 64 -162" fill="none" stroke="{gold_mid}" stroke-width="2.4"/>')
    for t in (0.15, 0.32, 0.5, 0.68, 0.85):
        px = -64 + 128 * t
        py = -162 + 30 * (4 * t * (1 - t))
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{PAPER_HI}" stroke="{ink}" stroke-width="1.2"/>')

    # Starlight sparkles around the gateway
    for sx, sy, sz in ((-54, -222, 7.0), (58, -218, 6.5), (0, -238, 9.0), (-124, -144, 5.5), (122, -138, 5.5)):
        parts.append(_glint(sx + rng.uniform(-3, 3), sy + rng.uniform(-3, 3), sz, PAPER_HI, 0.92))

    return _wrap("celestial_cloud_arch", "".join(parts), x, y, scale, flip, mood, seed)


# ---------------------------------------------------------------------------
# 3. SEVEN SACRED NATURE & TERRAIN PIECES
# ---------------------------------------------------------------------------

def banyan_sacred_tree(x: float = 0, y: float = 0, scale: float = 1.0,
                       flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ancient sacred Vatavriksha (Banyan tree) with gnarled buttressed roots, hanging aerial prop roots & lush canopy."""
    m = _get_mood(mood)
    rng = random.Random(seed * 139 + 9)
    ink = m["ink"]
    bark_hi = _tone("#a67852", m, "hi")
    bark_mid = _tone("#7d5438", m, "mid")
    bark_dk = _tone("#543624", m, "sh")
    leaf_hi = _tone("#96b252", m, "hi")
    leaf_mid = _tone("#5b8444", m, "mid")
    leaf_dk = _tone("#365934", m, "sh")
    saffron = _tone("#df6e32", m, "mid")

    g_bk = _uid("ban_bk")
    g_lf = _uid("ban_lf")
    defs = (
        "<defs>"
        + _lin(g_bk, [(0.0, bark_hi, 1.0), (0.5, bark_mid, 1.0), (1.0, bark_dk, 1.0)], 0, 0, 1, 0)
        + _lin(g_lf, [(0.0, leaf_hi, 1.0), (0.52, leaf_mid, 1.0), (1.0, leaf_dk, 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Broad ground shadow beneath canopy
    parts.append(f'<ellipse cx="6" cy="4" rx="122" ry="16" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')

    # Hanging aerial prop roots (Jata) behind & beside trunk
    aerial_roots = [(-82, -134, -86, -2), (-62, -142, -56, 0), (58, -140, 62, 0), (84, -130, 88, -4), (-38, -124, -44, -42), (42, -126, 46, -38)]
    for rx1, ry1, rx2, ry2 in aerial_roots:
        cx_m = (rx1 + rx2) * 0.5 + rng.uniform(-6, 6)
        cy_m = (ry1 + ry2) * 0.5
        parts.append(
            f'<path d="M{rx1} {ry1} Q{cx_m:.1f} {cy_m:.1f} {rx2} {ry2}" fill="none" stroke="{bark_dk}" stroke-width="5.2"/>'
            f'<path d="M{rx1} {ry1} Q{cx_m:.1f} {cy_m:.1f} {rx2} {ry2}" fill="none" stroke="{bark_hi}" stroke-width="1.8" opacity="0.65"/>'
        )

    # Massive gnarled spreading trunk & buttressed roots
    trunk = (
        "M-66 4 C-46 -10 -34 -36 -30 -74 C-28 -104 -38 -126 -72 -142 L-56 -156 "
        "C-26 -140 -14 -126 -8 -144 L8 -144 C14 -126 28 -140 58 -156 L74 -142 "
        "C40 -126 30 -104 32 -74 C36 -36 48 -10 68 4 C36 0 20 -6 0 -4 C-20 -6 -36 0 -66 4 Z"
    )
    parts.append(f'<path d="{trunk}" fill="url(#{g_bk})" stroke="{ink}" stroke-width="3.2"/>')
    # Sacred saffron-red cloth band tied around the ancient trunk
    parts.append(
        f'<path d="M-31 -56 Q0 -48 31 -56 L30 -44 Q0 -36 -30 -44 Z" fill="{saffron}" stroke="{ink}" stroke-width="2.0"/>'
    )
    parts.append(_crayon_hatch(rng, -24, -112, 16, -12, 10, bark_dk, 0.42, 1.5, horizontal=False))

    # Deep underside canopy shadow clusters
    under_clusters = [(-78, -148, 52, 34), (0, -146, 66, 36), (78, -148, 52, 34)]
    for cx, cy, rx, ry in under_clusters:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{leaf_dk}" stroke="{ink}" stroke-width="2.6"/>')

    # Main billowing scalloped foliage canopy
    mid_clusters = [
        (-96, -172, 46, 34), (-46, -196, 54, 40), (8, -214, 58, 42),
        (58, -194, 52, 38), (96, -170, 44, 32), (-18, -166, 52, 32), (34, -166, 48, 30),
    ]
    for cx, cy, rx, ry in mid_clusters:
        ox = rng.uniform(-3, 3)
        oy = rng.uniform(-3, 3)
        parts.append(f'<ellipse cx="{cx + ox:.1f}" cy="{cy + oy:.1f}" rx="{rx}" ry="{ry}" fill="url(#{g_lf})" stroke="{ink}" stroke-width="2.8"/>')

    # Sunlit golden-olive top leaf crown highlights
    hi_clusters = [(-54, -206, 32, 18), (4, -226, 38, 20), (54, -202, 28, 16), (-94, -182, 24, 14)]
    for cx, cy, rx, ry in hi_clusters:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{leaf_hi}" opacity="0.62" stroke="none"/>')
    # Stylized leaf-scallop texture arcs inside canopy
    for _ in range(12):
        lx = rng.uniform(-98, 92)
        ly = rng.uniform(-222, -158)
        parts.append(f'<path d="M{lx:.1f} {ly:.1f} Q{lx + 8:.1f} {ly - 6:.1f} {lx + 16:.1f} {ly:.1f}" fill="none" stroke="{leaf_dk}" stroke-width="1.8" opacity="0.50"/>')

    return _wrap("banyan_sacred_tree", "".join(parts), x, y, scale, flip, mood, seed)


def ashoka_blossom_tree(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Lush Ramayana Ashoka Vatika tree with graceful trunk, drooping emerald leaf sprays & glowing saffron-vermilion blossoms."""
    m = _get_mood(mood)
    rng = random.Random(seed * 149 + 10)
    ink = m["ink"]
    bark_hi = _tone("#a87a58", m, "hi")
    bark_mid = _tone("#7a523c", m, "mid")
    bark_dk = _tone("#523428", m, "sh")
    leaf_hi = _tone("#8ab054", m, "hi")
    leaf_mid = _tone("#4c7e46", m, "mid")
    leaf_dk = _tone("#2f5836", m, "sh")
    blos_hi = _tone("#f2a842", m, "hi")
    blos_mid = _tone("#e06832", m, "mid")
    blos_dk = _tone("#b83e2e", m, "sh")

    g_bk = _uid("ash_bk")
    g_lf = _uid("ash_lf")
    defs = (
        "<defs>"
        + _lin(g_bk, [(0.0, bark_hi, 1.0), (0.55, bark_mid, 1.0), (1.0, bark_dk, 1.0)], 0, 0, 1, 0)
        + _lin(g_lf, [(0.0, leaf_hi, 1.0), (0.55, leaf_mid, 1.0), (1.0, leaf_dk, 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="4" cy="4" rx="84" ry="12" fill="{m["sh"]}" opacity="0.28" stroke="none"/>')

    # Graceful S-curved slender trunk
    parts.append(
        f'<path d="M-24 2 C-14 -24 -18 -78 -10 -128 C-6 -152 -24 -168 -48 -178 L-38 -188 '
        f'C-14 -176 -4 -164 0 -174 C6 -162 22 -176 46 -184 L52 -174 '
        f'C26 -164 12 -148 12 -124 C12 -74 16 -24 26 2 Q0 -4 -24 2 Z" '
        f'fill="url(#{g_bk})" stroke="{ink}" stroke-width="3.0"/>'
    )
    parts.append(_crayon_hatch(rng, -10, -124, 8, -16, 7, bark_dk, 0.36, 1.3, horizontal=False))

    # Cascading lush emerald canopy domes
    canopy = [
        (-68, -164, 42, 34), (68, -162, 42, 34), (-38, -206, 48, 38),
        (38, -204, 48, 38), (0, -234, 52, 40), (0, -172, 54, 34),
    ]
    for cx, cy, rx, ry in canopy:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#{g_lf})" stroke="{ink}" stroke-width="2.6"/>')

    # Drooping lance-shaped Ashoka leaf sprays hanging from canopy edge
    for lx, ly in ((-86, -142), (-54, -138), (-16, -144), (24, -142), (62, -138), (88, -144)):
        parts.append(
            f'<path d="M{lx} {ly} C{lx - 10} {ly + 16} {lx - 6} {ly + 32} {lx} {ly + 40} '
            f'C{lx + 6} {ly + 32} {lx + 10} {ly + 16} {lx} {ly} Z" '
            f'fill="{leaf_mid}" stroke="{ink}" stroke-width="1.8"/>'
        )
        parts.append(f'<line x1="{lx}" y1="{ly + 4}" x2="{lx}" y2="{ly + 34}" stroke="{leaf_hi}" stroke-width="1.2" opacity="0.72"/>')

    # Vibrant spherical Ashoka blossom clusters (Saraca asoca)
    blossoms = [
        (-64, -174, 18), (-30, -214, 20), (14, -242, 19), (52, -206, 18),
        (74, -166, 17), (-10, -180, 17), (32, -172, 16), (-48, -152, 15),
    ]
    for bx, by, br in blossoms:
        ox = rng.uniform(-3, 3)
        oy = rng.uniform(-3, 3)
        bx += ox
        by += oy
        # Base vermilion cluster
        parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="{blos_dk}" stroke="{ink}" stroke-width="2.0"/>')
        # Overlapping saffron-orange florets
        for ang in range(0, 360, 60):
            rad = math.radians(ang)
            fx = bx + math.cos(rad) * br * 0.48
            fy = by + math.sin(rad) * br * 0.48
            parts.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{br * 0.42:.1f}" fill="{blos_mid}" stroke="{ink}" stroke-width="1.2"/>')
        parts.append(f'<circle cx="{bx - br * 0.18:.1f}" cy="{by - br * 0.22:.1f}" r="{br * 0.40:.1f}" fill="{blos_hi}" stroke="none"/>')

    # Drifting falling Ashoka petals
    for px, py in ((-74, -84), (62, -72), (38, -36), (-48, -46)):
        parts.append(f'<ellipse cx="{px + rng.uniform(-5, 5):.1f}" cy="{py + rng.uniform(-5, 5):.1f}" rx="4.5" ry="2.4" fill="{blos_hi}" stroke="{ink}" stroke-width="1.0"/>')

    return _wrap("ashoka_blossom_tree", "".join(parts), x, y, scale, flip, mood, seed)


def himalayan_snow_peak(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Majestic Kailash / Himalayan sacred mountain peak with sun-kissed snow facets, cool indigo shadow & swirling cloud mist."""
    m = _get_mood(mood)
    rng = random.Random(seed * 151 + 11)
    ink = m["ink"]
    snow_hi = _tone("#fff5e2", m, "hi")
    snow_sh = _tone("#a6b4cc", m, "sh")
    rock_hi = _tone("#96807c", m, "mid")
    rock_dk = _tone("#5c526e", m, "sh")
    mist_c = _tone("#f4e8dc", m, "hi")

    g_sn = _uid("him_sn")
    g_rk = _uid("him_rk")
    defs = (
        "<defs>"
        + _lin(g_sn, [(0.0, snow_hi, 1.0), (0.65, _mix(snow_hi, m["hi"], 0.4), 1.0), (1.0, snow_sh, 1.0)], 0, 0, 1, 1)
        + _lin(g_rk, [(0.0, rock_hi, 1.0), (0.55, rock_dk, 1.0), (1.0, m["sh"], 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Secondary flanking Himalayan ridge shoulder behind main peak
    parts.append(
        f'<polygon points="-152,0 -92,-132 -32,-88 46,-142 152,0" '
        f'fill="{_mix(rock_dk, snow_sh, 0.35)}" stroke="{ink}" stroke-width="2.6"/>'
    )

    # Main Kailash pyramidal peak silhouette
    parts.append(
        f'<polygon points="-136,0 -78,-102 -36,-168 -4,-236 42,-162 88,-96 138,0" '
        f'fill="url(#{g_rk})" stroke="{ink}" stroke-width="3.2"/>'
    )

    # Sun-kissed left snow facet (alpenglow highlight)
    parts.append(
        f'<polygon points="-4,-236 -36,-168 -78,-102 -46,-112 -22,-92 2,-134 -6,-178" '
        f'fill="url(#{g_sn})" stroke="{ink}" stroke-width="2.2"/>'
    )
    # Cool atmospheric lavender-indigo right snow facet
    parts.append(
        f'<polygon points="-4,-236 -6,-178 2,-134 32,-106 62,-116 42,-162" '
        f'fill="{snow_sh}" stroke="{ink}" stroke-width="2.2"/>'
    )
    # Crisp snow ridge highlight line
    parts.append(f'<path d="M-4 -234 L-36 -168 L-76 -104" fill="none" stroke="{PAPER_HI}" stroke-width="3.2" opacity="0.82"/>')

    # Jagged exposed cliff striations on lower rock slopes
    for sx1, sy1, sx2, sy2 in ((-92, -62, -62, -24), (-48, -74, -22, -18), (18, -86, 48, -22), (66, -72, 98, -18)):
        parts.append(f'<line x1="{sx1}" y1="{sy1}" x2="{sx2}" y2="{sy2}" stroke="{ink}" stroke-width="2.0" opacity="0.52"/>')

    # Swirling gossamer Himalayan mist ribbon hugging mid-slope
    mist_y = -48 + rng.uniform(-4, 4)
    parts.append(
        f'<path d="M-142 {mist_y + 18:.1f} Q-92 {mist_y - 12:.1f} -42 {mist_y + 8:.1f} '
        f'Q14 {mist_y + 24:.1f} 66 {mist_y - 6:.1f} Q112 {mist_y - 18:.1f} 146 {mist_y + 12:.1f} '
        f'L146 {mist_y + 34:.1f} Q86 {mist_y + 22:.1f} 24 {mist_y + 38:.1f} '
        f'Q-58 {mist_y + 42:.1f} -142 {mist_y + 32:.1f} Z" '
        f'fill="{mist_c}" opacity="0.78" stroke="none"/>'
    )
    parts.append(
        f'<path d="M-128 {mist_y + 16:.1f} Q-78 {mist_y - 6:.1f} -28 {mist_y + 10:.1f} Q32 {mist_y + 22:.1f} 96 {mist_y - 4:.1f}" '
        f'fill="none" stroke="{PAPER_HI}" stroke-width="2.4" opacity="0.72"/>'
    )

    return _wrap("himalayan_snow_peak", "".join(parts), x, y, scale, flip, mood, seed)


def lotus_pond_cluster(x: float = 0, y: float = 0, scale: float = 1.0,
                       flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Serene sacred lotus pond patch with turquoise rippled water, veined emerald pads & 3 sculpted pink/cream lotus blooms."""
    m = _get_mood(mood)
    rng = random.Random(seed * 157 + 12)
    ink = m["ink"]
    w_hi = m["water_hi"]
    w_mid = m["water_mid"]
    w_dp = m["water_deep"]
    pad_hi = _tone("#7ca458", m, "hi")
    pad_mid = _tone("#4b7f4a", m, "mid")
    pad_dk = _tone("#315b3c", m, "sh")
    pet_hi = _tone("#fce2dc", m, "hi")
    pet_mid = _tone("#e28690", m, "mid")
    pet_dk = _tone("#be5a6c", m, "sh")
    gold_c = _tone("#f2c452", m, "hi")

    g_wt = _uid("lot_wt")
    defs = (
        "<defs>"
        + _rad(g_wt, [(0.0, w_hi, 0.92), (0.62, w_mid, 0.95), (1.0, w_dp, 0.98)], 0.45, 0.45, 0.58)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Organic gentle sacred pond shoreline contour
    pond_contour = (
        "M-136 2 C-140 -26 -102 -50 -48 -56 C2 -62 66 -56 108 -38 "
        "C140 -24 146 6 124 28 C98 54 34 62 -28 58 C-88 54 -132 34 -136 2 Z"
    )
    parts.append(f'<path d="{pond_contour}" fill="url(#{g_wt})" stroke="{ink}" stroke-width="2.8"/>')
    # Concentric water ripple arcs & sun glints
    parts.append(
        f'<ellipse cx="0" cy="4" rx="112" ry="42" fill="none" stroke="{w_hi}" stroke-width="2.0" opacity="0.62"/>'
        f'<ellipse cx="-12" cy="8" rx="76" ry="26" fill="none" stroke="{PAPER_HI}" stroke-width="1.6" opacity="0.52"/>'
    )

    # Overlapping notched circular lotus pads (Padma-patra)
    pads = [
        (-74, -6, 36, 17, 20), (76, -4, 34, 16, -24), (-18, 22, 40, 18, 15),
        (28, -22, 34, 15, -18), (-42, -26, 28, 13, 30), (54, 24, 32, 15, -12),
    ]
    for px, py, rx, ry, notch_deg in pads:
        # Soft water cast shadow under pad
        parts.append(f'<ellipse cx="{px + 3}" cy="{py + 5}" rx="{rx}" ry="{ry}" fill="{w_dp}" opacity="0.48" stroke="none"/>')
        # Notched pad shape
        rad = math.radians(notch_deg)
        nx1 = px + math.cos(rad - 0.22) * rx
        ny1 = py + math.sin(rad - 0.22) * ry
        nx2 = px + math.cos(rad + 0.22) * rx
        ny2 = py + math.sin(rad + 0.22) * ry
        parts.append(f'<ellipse cx="{px}" cy="{py}" rx="{rx}" ry="{ry}" fill="{pad_mid}" stroke="{ink}" stroke-width="2.2"/>')
        # Wedge notch cutout
        parts.append(f'<polygon points="{px},{py} {nx1:.1f},{ny1:.1f} {nx2:.1f},{ny2:.1f}" fill="{w_mid}" stroke="{ink}" stroke-width="1.4"/>')
        # Radial pad veins
        for vd in (60, 130, 210, 290):
            vr = math.radians(vd + notch_deg)
            parts.append(
                f'<line x1="{px}" y1="{py}" x2="{px + math.cos(vr) * rx * 0.78:.1f}" '
                f'y2="{py + math.sin(vr) * ry * 0.78:.1f}" stroke="{pad_hi}" stroke-width="1.3" opacity="0.72"/>'
            )

    def _lotus_bloom(cx: float, cy: float, sc: float, open_level: str = "full") -> str:
        out: List[str] = []
        if open_level == "bud":
            out.append(
                f'<path d="M{cx - 10 * sc:.1f} {cy:.1f} Q{cx - 12 * sc:.1f} {cy - 18 * sc:.1f} {cx:.1f} {cy - 28 * sc:.1f} '
                f'Q{cx + 12 * sc:.1f} {cy - 18 * sc:.1f} {cx + 10 * sc:.1f} {cy:.1f} Z" '
                f'fill="{pet_mid}" stroke="{ink}" stroke-width="2.0"/>'
            )
            out.append(
                f'<path d="M{cx - 5 * sc:.1f} {cy:.1f} Q{cx:.1f} {cy - 16 * sc:.1f} {cx:.1f} {cy - 26 * sc:.1f} '
                f'Q{cx + 5 * sc:.1f} {cy - 16 * sc:.1f} {cx + 5 * sc:.1f} {cy:.1f} Z" '
                f'fill="{pet_hi}" stroke="{ink}" stroke-width="1.4"/>'
            )
            return "".join(out)

        # Back outer petals
        angles = (-62, -32, 0, 32, 62) if open_level == "full" else (-38, 0, 38)
        for a in angles:
            ra = math.radians(a)
            tx = cx + math.sin(ra) * 32 * sc
            ty = cy - math.cos(ra) * 28 * sc
            c1x = cx + math.sin(ra - 0.35) * 18 * sc
            c1y = cy - math.cos(ra - 0.35) * 16 * sc
            c2x = cx + math.sin(ra + 0.35) * 18 * sc
            c2y = cy - math.cos(ra + 0.35) * 16 * sc
            out.append(
                f'<path d="M{cx:.1f} {cy:.1f} Q{c1x:.1f} {c1y:.1f} {tx:.1f} {ty:.1f} '
                f'Q{c2x:.1f} {c2y:.1f} {cx:.1f} {cy:.1f} Z" fill="{pet_dk}" stroke="{ink}" stroke-width="1.8"/>'
            )
        # Golden stamen pod
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy - 8 * sc:.1f}" rx="{9 * sc:.1f}" ry="{6 * sc:.1f}" fill="{gold_c}" stroke="{ink}" stroke-width="1.5"/>')
        # Front luminous inner petals
        front_angles = (-44, -18, 18, 44) if open_level == "full" else (-22, 22)
        for a in front_angles:
            ra = math.radians(a)
            tx = cx + math.sin(ra) * 26 * sc
            ty = cy - math.cos(ra) * 22 * sc
            c1x = cx + math.sin(ra - 0.38) * 14 * sc
            c1y = cy - math.cos(ra - 0.38) * 12 * sc
            c2x = cx + math.sin(ra + 0.38) * 14 * sc
            c2y = cy - math.cos(ra + 0.38) * 12 * sc
            out.append(
                f'<path d="M{cx:.1f} {cy + 2 * sc:.1f} Q{c1x:.1f} {c1y:.1f} {tx:.1f} {ty:.1f} '
                f'Q{c2x:.1f} {c2y:.1f} {cx:.1f} {cy + 2 * sc:.1f} Z" fill="{pet_hi}" stroke="{ink}" stroke-width="1.8"/>'
            )
        return "".join(out)

    # 3 Sculpted sacred lotus blooms (full open, half open, pointed bud)
    parts.append(_lotus_bloom(-14, 12, 1.05, "full"))
    parts.append(_lotus_bloom(56, -12, 0.85, "half"))
    parts.append(_lotus_bloom(-68, -14, 0.88, "bud"))
    parts.append(_glint(-14, -22, 5.5, PAPER_HI, 0.88))
    parts.append(_glint(22 + rng.uniform(-4, 4), 28, 4.5, m["hi"], 0.78))

    return _wrap("lotus_pond_cluster", "".join(parts), x, y, scale, flip, mood, seed)


def sacred_river_ribbon(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Sweeping S-curving sacred river (Ganga/Yamuna) ribbon with perspective taper, current crests & mossy banks."""
    m = _get_mood(mood)
    rng = random.Random(seed * 163 + 13)
    ink = m["ink"]
    w_hi = m["water_hi"]
    w_mid = m["water_mid"]
    w_dp = m["water_deep"]
    bank_c = _tone("#b99668", m, "mid")
    reed_c = _tone("#527e46", m, "mid")

    g_rv = _uid("riv_wt")
    defs = (
        "<defs>"
        + _lin(g_rv, [(0.0, w_hi, 0.94), (0.48, w_mid, 0.98), (1.0, w_dp, 1.0)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Soft sandy-moss outer riverbank halo
    bank_path = (
        "M-28 -118 C24 -94 64 -76 48 -46 C30 -12 -64 -2 -74 34 "
        "C-82 64 -26 94 46 116 L138 116 C66 86 16 62 24 36 "
        "C34 4 114 -12 104 -54 C96 -86 38 -106 -6 -118 Z"
    )
    parts.append(f'<path d="{bank_path}" fill="{bank_c}" opacity="0.58" stroke="none"/>')

    # Main perspective-tapered S-curving sacred river body
    river_path = (
        "M-20 -116 C26 -94 58 -76 44 -48 C28 -16 -56 -4 -64 32 "
        "C-72 60 -16 90 58 114 L126 114 C56 86 8 62 16 36 "
        "C26 4 100 -14 92 -54 C86 -84 34 -104 -8 -116 Z"
    )
    parts.append(f'<path d="{river_path}" fill="url(#{g_rv})" stroke="{ink}" stroke-width="2.8"/>')

    # Flowing current ribbons & pearlescent foam crests
    streams = [
        "M-10 -106 C28 -88 58 -72 52 -48 C44 -18 -26 -4 -28 32 C-30 58 24 84 86 106",
        "M4 -102 C38 -84 74 -70 70 -46 C64 -18 2 -2 2 34 C2 58 46 82 104 104",
    ]
    for st in streams:
        parts.append(f'<path d="{st}" fill="none" stroke="{PAPER_HI}" stroke-width="2.6" opacity="0.72"/>')

    # Golden-hour specular water shimmer dashes
    for sx, sy, sw in ((38, -68, 20), (54, -42, 24), (-16, 16, 28), (-22, 44, 32), (38, 78, 36), (74, 98, 30)):
        parts.append(
            f'<line x1="{sx - sw * 0.5:.1f}" y1="{sy}" x2="{sx + sw * 0.5:.1f}" y2="{sy}" '
            f'stroke="{m["hi"]}" stroke-width="2.4" opacity="0.68"/>'
        )

    # Small riverbank reed tufts & river pebbles
    for rx, ry in ((-64, 16), (-74, 48), (104, -46), (112, -26), (18, 92)):
        for dx, dy in ((-5, -14), (0, -18), (5, -12)):
            parts.append(f'<path d="M{rx} {ry} Q{rx + dx * 0.5:.1f} {ry + dy * 0.5:.1f} {rx + dx + rng.uniform(-1.5, 1.5):.1f} {ry + dy:.1f}" fill="none" stroke="{reed_c}" stroke-width="2.2"/>')

    return _wrap("sacred_river_ribbon", "".join(parts), x, y, scale, flip, mood, seed)


def rocky_meditation_ledge(x: float = 0, y: float = 0, scale: float = 1.0,
                           flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Rishi's terraced sandstone/granite meditation rock outcrop with moss cushions, ferns & woven kusha-grass mat."""
    m = _get_mood(mood)
    rng = random.Random(seed * 167 + 14)
    ink = m["ink"]
    rk_hi = _tone("#dcc096", m, "hi")
    rk_mid = _tone("#b48b62", m, "mid")
    rk_sh = _tone("#7a5846", m, "sh")
    moss_hi = _tone("#8aad52", m, "hi")
    moss_dk = _tone("#4b743e", m, "mid")
    mat_hi = _tone("#e6c474", m, "hi")
    mat_sh = _tone("#b88e42", m, "mid")

    g_rk = _uid("ldg_rk")
    defs = (
        "<defs>"
        + _lin(g_rk, [(0.0, rk_hi, 1.0), (0.48, rk_mid, 1.0), (1.0, rk_sh, 1.0)], 0, 0, 1, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="6" cy="6" rx="136" ry="15" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Main faceted boulder outcrop silhouette
    parts.append(
        f'<path d="M-134 2 L-116 -56 L-92 -82 L94 -84 L118 -54 L132 2 Z" '
        f'fill="url(#{g_rk})" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Flat sunlit meditation top plateau
    parts.append(
        f'<polygon points="-92,-82 94,-84 110,-66 -106,-64" fill="{rk_hi}" stroke="{ink}" stroke-width="2.4"/>'
    )
    # Crisp angular rock cliff facets & shadow planes
    parts.append(f'<polygon points="18,-66 110,-66 132,2 42,2" fill="{rk_sh}" opacity="0.52" stroke="none"/>')
    parts.append(f'<path d="M-54 -64 L-36 -28 L-48 2 M22 -66 L36 -22 L18 2 M74 -64 L88 -26 L78 2" fill="none" stroke="{ink}" stroke-width="2.0" opacity="0.65"/>')

    # Supporting side boulder on left
    parts.append(
        f'<path d="M-142 4 C-146 -18 -126 -34 -102 -30 C-88 -28 -82 -10 -86 4 Z" '
        f'fill="{rk_mid}" stroke="{ink}" stroke-width="2.6"/>'
    )

    # Woven Kusha-grass meditation mat (Asana) resting on the flat ledge
    parts.append(
        f'<polygon points="-58,-76 58,-78 68,-68 -68,-66" fill="{mat_hi}" stroke="{ink}" stroke-width="2.2"/>'
    )
    for wx in range(-50, 56, 14):
        parts.append(f'<line x1="{wx}" y1="-76" x2="{wx - 4}" y2="-67" stroke="{mat_sh}" stroke-width="1.6"/>')
    parts.append(f'<line x1="-64" y1="-67" x2="64" y2="-69" stroke="{_tone("#c64e36", m, "mid")}" stroke-width="2.4"/>')

    # Soft emerald moss cushions draping over ledge corners
    moss_patches = [(-94, -68, 26, 10), (-74, -58, 18, 8), (88, -66, 26, 10), (104, -52, 16, 8)]
    for mx, my, rx, ry in moss_patches:
        parts.append(f'<ellipse cx="{mx}" cy="{my}" rx="{rx}" ry="{ry}" fill="{moss_dk}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<ellipse cx="{mx - 3}" cy="{my - 2}" rx="{rx * 0.65:.1f}" ry="{ry * 0.55:.1f}" fill="{moss_hi}" stroke="none"/>')

    # Small fern tufts sprouting from rock crevices
    for fx, fy in ((-116, -24), (108, -16)):
        for ang in (-42, -12, 18, 44):
            rad = math.radians(ang)
            parts.append(
                f'<path d="M{fx} {fy} Q{fx + math.sin(rad) * 12:.1f} {fy - math.cos(rad) * 16:.1f} '
                f'{fx + math.sin(rad) * 20:.1f} {fy - math.cos(rad) * 22:.1f}" fill="none" stroke="{moss_dk}" stroke-width="2.4"/>'
            )

    parts.append(_crayon_hatch(rng, -88, -54, 62, -10, 10, INK_STONE, 0.25, 1.3, horizontal=True))

    return _wrap("rocky_meditation_ledge", "".join(parts), x, y, scale, flip, mood, seed)


def volcanic_war_crag(x: float = 0, y: float = 0, scale: float = 1.0,
                      flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Dramatic Kurukshetra / Lanka jagged volcanic crag with glowing molten lava fissures & warm ember under-light."""
    m = _get_mood(mood)
    rng = random.Random(seed * 173 + 15)
    ink = m["ink"]
    cr_hi = _tone("#6e5668", m, "hi")
    cr_mid = _tone("#48344a", m, "mid")
    cr_dk = _tone("#2d1f34", m, "sh")
    lava_core = _tone("#f4c454", m, "hi")
    lava_mid = _tone("#e2682c", m, "mid")
    lava_glow = _tone("#c83e28", m, "mid")
    smoke_c = _tone("#766278", m, "sh")

    g_cr = _uid("vol_cr")
    g_lv = _uid("vol_lv")
    defs = (
        "<defs>"
        + _lin(g_cr, [(0.0, cr_hi, 1.0), (0.45, cr_mid, 1.0), (1.0, cr_dk, 1.0)], 0, 0, 1, 1)
        + _rad(g_lv, [(0.0, lava_mid, 0.62), (0.6, lava_glow, 0.25), (1.0, cr_dk, 0.0)], 0.5, 0.72, 0.58)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Rising warm ash/smoke wisps behind crag spires
    for sx, sy, rx, ry in ((-34, -184, 24, 16), (-12, -212, 30, 18), (24, -196, 26, 15)):
        parts.append(f'<ellipse cx="{sx + rng.uniform(-4, 4):.1f}" cy="{sy}" rx="{rx}" ry="{ry}" fill="{smoke_c}" opacity="0.34" stroke="none"/>')

    # Base shadow
    parts.append(f'<ellipse cx="4" cy="5" rx="134" ry="14" fill="{cr_dk}" opacity="0.44" stroke="none"/>')

    # Flanking sharp tilted basalt rock spires
    parts.append(
        f'<polygon points="-132,2 -106,-94 -76,-156 -44,-82 -26,2" fill="{cr_mid}" stroke="{ink}" stroke-width="3.0"/>'
    )
    parts.append(
        f'<polygon points="24,2 56,-84 94,-168 118,-86 134,2" fill="{cr_dk}" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Main towering central jagged crag spire
    parts.append(
        f'<polygon points="-76,2 -52,-112 -8,-212 34,-138 66,-68 82,2" fill="url(#{g_cr})" stroke="{ink}" stroke-width="3.4"/>'
    )

    # Warm upward ember under-lighting wash across crag base
    parts.append(f'<ellipse cx="0" cy="-36" rx="108" ry="54" fill="url(#{g_lv})" stroke="none"/>')

    # Faceted dark ridge shadows & ember rim highlights
    parts.append(f'<polygon points="-8,-212 8,-126 34,-138" fill="{cr_dk}" opacity="0.55" stroke="none"/>')
    parts.append(f'<path d="M-8 -208 L-50 -112 L-72 -4" fill="none" stroke="{lava_mid}" stroke-width="2.6" opacity="0.68"/>')
    parts.append(f'<path d="M94 -164 L58 -84" fill="none" stroke="{lava_mid}" stroke-width="2.2" opacity="0.58"/>')

    # Glowing molten lava fissures threading through the volcanic rock
    fissures = [
        "M-16 0 L-22 -42 L-6 -78 L-14 -128 L-6 -162",
        "M-6 -78 L18 -96 L36 -118",
        "M-64 0 L-72 -38 L-84 -78",
        "M42 0 L52 -36 L74 -64",
    ]
    for fpath in fissures:
        parts.append(f'<path d="{fpath}" fill="none" stroke="{lava_glow}" stroke-width="6.5" opacity="0.62"/>')
        parts.append(f'<path d="{fpath}" fill="none" stroke="{lava_mid}" stroke-width="3.4"/>')
        parts.append(f'<path d="{fpath}" fill="none" stroke="{lava_core}" stroke-width="1.5"/>')

    # Rising glowing ember sparks
    for _ in range(9):
        ex = rng.uniform(-76, 76)
        ey = rng.uniform(-196, -72)
        parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{rng.uniform(1.8, 3.2):.1f}" fill="{lava_core}" stroke="none" opacity="0.88"/>')

    return _wrap("volcanic_war_crag", "".join(parts), x, y, scale, flip, mood, seed)


# ---------------------------------------------------------------------------
# 4. FIVE FOREGROUND FRAMING & PROP PIECES
# ---------------------------------------------------------------------------

def hanging_marigold_garland(x: float = 0, y: float = 0, scale: float = 1.0,
                             flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Festive Indian marigold (genda phool) & mango-leaf toran garland swag with central tassel & golden bell."""
    m = _get_mood(mood)
    rng = random.Random(seed * 179 + 16)
    ink = m["ink"]
    ora_hi = _tone("#f2a43c", m, "hi")
    ora_mid = _tone("#e07428", m, "mid")
    yel_hi = _tone("#f6cf56", m, "hi")
    yel_mid = _tone("#dfa432", m, "mid")
    leaf_hi = _tone("#7ba648", m, "hi")
    leaf_mid = _tone("#4b7d3c", m, "mid")
    crimson = _tone("#c24234", m, "mid")
    gold_hi = _tone("#f4ce66", m, "hi")

    parts: List[str] = []
    # Top anchor string & knots at (-136, 0) and (136, 0)
    parts.append(f'<path d="M-136 0 Q0 88 136 0" fill="none" stroke="{_tone("#966844", m, "mid")}" stroke-width="3.6"/>')
    for ax in (-136, 136):
        parts.append(f'<circle cx="{ax}" cy="0" r="6" fill="{crimson}" stroke="{ink}" stroke-width="2.0"/>')

    # Fresh green mango leaves (Aam-patta) tucked along the catenary curve
    n_flowers = 11
    for i in range(n_flowers):
        t = (i + 0.5) / n_flowers
        px = -132 + 264 * t
        py = 44 * (4 * t * (1 - t)) + 4
        # Pair of mango leaves peeking downward/outward
        if i % 2 == 0:
            for lside in (-1, 1):
                lx = px + lside * 12
                ly = py + 24
                parts.append(
                    f'<path d="M{px:.1f} {py + 4:.1f} Q{px + lside * 16:.1f} {py + 12:.1f} {lx:.1f} {ly:.1f} '
                    f'Q{px + lside * 4:.1f} {py + 22:.1f} {px:.1f} {py + 4:.1f} Z" '
                    f'fill="{leaf_mid}" stroke="{ink}" stroke-width="1.8"/>'
                )
                parts.append(f'<line x1="{px:.1f}" y1="{py + 6:.1f}" x2="{lx:.1f}" y2="{ly - 2:.1f}" stroke="{leaf_hi}" stroke-width="1.2"/>')

    # Plump ruffled marigold blossoms alternating saffron-orange and golden-yellow
    for i in range(n_flowers):
        t = (i + 0.5) / n_flowers
        px = -132 + 264 * t
        py = 44 * (4 * t * (1 - t)) + 4
        is_yel = (i % 2 == 1)
        f_mid = yel_mid if is_yel else ora_mid
        f_hi = yel_hi if is_yel else ora_hi
        r = 15.5 + (2.0 if i == n_flowers // 2 else 0.0)
        # Scalloped ruffled outer ring
        pts: List[str] = []
        for k in range(16):
            ang = math.radians(k * 22.5 + rng.uniform(-3, 3))
            rr = r if k % 2 == 0 else r * 0.80
            pts.append(f"{px + math.cos(ang) * rr:.1f},{py + math.sin(ang) * rr:.1f}")
        parts.append(f'<polygon points="{" ".join(pts)}" fill="{f_mid}" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<circle cx="{px - 2:.1f}" cy="{py - 2:.1f}" r="{r * 0.58:.1f}" fill="{f_hi}" stroke="none"/>')
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r * 0.24:.1f}" fill="{crimson}" opacity="0.55" stroke="none"/>')

    # Central hanging crimson tassel & tiny golden bell at lowest point
    cy_mid = 48
    parts.append(f'<line x1="0" y1="{cy_mid + 12}" x2="0" y2="{cy_mid + 44}" stroke="{gold_hi}" stroke-width="2.8"/>')
    parts.append(f'<path d="M-9 {cy_mid + 46} C-10 {cy_mid + 34} 10 {cy_mid + 34} 9 {cy_mid + 46} Z" fill="{gold_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<path d="M-8 {cy_mid + 48} L-12 {cy_mid + 74} Q0 {cy_mid + 80} 12 {cy_mid + 74} L8 {cy_mid + 48} Z" fill="{crimson}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<line x1="-4" y1="{cy_mid + 52}" x2="-5" y2="{cy_mid + 72}" stroke="{gold_hi}" stroke-width="1.4" opacity="0.72"/>')
    parts.append(f'<line x1="4" y1="{cy_mid + 52}" x2="5" y2="{cy_mid + 72}" stroke="{gold_hi}" stroke-width="1.4" opacity="0.72"/>')

    return _wrap("hanging_marigold_garland", "".join(parts), x, y, scale, flip, mood, seed)


def hanging_temple_bell_chain(x: float = 0, y: float = 0, scale: float = 1.0,
                              flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ornate suspended brass Indian temple bell (Ghanta) on forged chain links with metallic shading & sound shimmer."""
    m = _get_mood(mood)
    rng = random.Random(seed * 181 + 17)
    ink = m["ink"]
    br_hi = _tone("#f6d67a", m, "hi")
    br_mid = _tone("#d49c3c", m, "mid")
    br_sh = _tone("#8b5a28", m, "sh")

    g_bl = _uid("bel_br")
    defs = (
        "<defs>"
        + _lin(g_bl, [(0.0, br_hi, 1.0), (0.34, br_mid, 1.0), (0.78, _mix(br_mid, br_sh, 0.72), 1.0), (1.0, br_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Top ceiling beam ring anchor at (0, 0)
    parts.append(f'<rect x="-24" y="0" width="48" height="12" rx="3" fill="{br_sh}" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="0" cy="18" r="9" fill="none" stroke="{br_mid}" stroke-width="4.5"/>')
    parts.append(f'<circle cx="0" cy="18" r="9" fill="none" stroke="{ink}" stroke-width="1.8"/>')

    # Forged brass chain links descending from top
    for i in range(5):
        cy = 34 + i * 20
        if i % 2 == 0:
            parts.append(f'<ellipse cx="0" cy="{cy}" rx="6.5" ry="12" fill="none" stroke="{br_mid}" stroke-width="5.2"/>')
            parts.append(f'<ellipse cx="0" cy="{cy}" rx="6.5" ry="12" fill="none" stroke="{ink}" stroke-width="1.8"/>')
        else:
            parts.append(f'<rect x="-3.5" y="{cy - 11}" width="7" height="22" rx="3.5" fill="{br_hi}" stroke="{ink}" stroke-width="2.0"/>')

    # Lotus-petal crown mount above the bell
    parts.append(
        f'<path d="M-18 134 C-22 122 -10 116 0 114 C10 116 22 122 18 134 Z" fill="url(#{g_bl})" stroke="{ink}" stroke-width="2.4"/>'
    )

    # Sculpted waisted brass temple bell body (Ghanta)
    bell_body = (
        "M-22 134 C-34 152 -36 184 -54 214 C-60 224 -56 232 -46 234 "
        "L46 234 C56 232 60 224 54 214 C36 184 34 152 22 134 Z"
    )
    parts.append(f'<path d="{bell_body}" fill="url(#{g_bl})" stroke="{ink}" stroke-width="3.2"/>')

    # Decorative embossed horizontal brass rings
    parts.append(f'<path d="M-31 162 Q0 168 31 162" fill="none" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<path d="M-37 186 Q0 194 37 186" fill="none" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(f'<path d="M-48 214 Q0 222 48 214" fill="none" stroke="{ink}" stroke-width="2.2"/>')
    # Vertical cylindrical specular sheen
    parts.append(f'<path d="M-16 140 C-24 164 -26 192 -38 220" fill="none" stroke="{PAPER_HI}" stroke-width="5.2" opacity="0.68"/>')

    # Dark underside opening & hanging brass clapper tongue
    parts.append(f'<ellipse cx="0" cy="234" rx="48" ry="10" fill="{br_sh}" stroke="{ink}" stroke-width="2.6"/>')
    clapper_dx = rng.uniform(-3.0, 3.0)
    parts.append(f'<line x1="0" y1="226" x2="{clapper_dx:.1f}" y2="252" stroke="{ink}" stroke-width="3.2"/>')
    parts.append(f'<circle cx="{clapper_dx:.1f}" cy="254" r="9.5" fill="url(#{g_bl})" stroke="{ink}" stroke-width="2.4"/>')

    # Subtle golden resonant sound-wave shimmer arcs
    for side in (-1, 1):
        parts.append(f'<path d="M{side * 66} 204 Q{side * 78} 218 {side * 66} 232" fill="none" stroke="{m["hi"]}" stroke-width="2.2" opacity="0.65"/>')
        parts.append(f'<path d="M{side * 78} 196 Q{side * 94} 218 {side * 78} 240" fill="none" stroke="{m["glow"]}" stroke-width="1.8" opacity="0.45"/>')
    parts.append(_glint(-26, 174, 6.0, PAPER_HI, 0.88))

    return _wrap("hanging_temple_bell_chain", "".join(parts), x, y, scale, flip, mood, seed)


def brass_deepstambh_lamp_pillar(x: float = 0, y: float = 0, scale: float = 1.0,
                                 flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Iconic Indian temple Deepstambh (multi-tiered brass oil-lamp pillar) with 3 tiers of glowing diya flames & kalasha top."""
    m = _get_mood(mood)
    rng = random.Random(seed * 191 + 18)
    ink = m["ink"]
    br_hi = _tone("#f5d472", m, "hi")
    br_mid = _tone("#cf9434", m, "mid")
    br_sh = _tone("#865424", m, "sh")

    g_br = _uid("dps_br")
    defs = (
        "<defs>"
        + _lin(g_br, [(0.0, br_hi, 1.0), (0.38, br_mid, 1.0), (0.82, _mix(br_mid, br_sh, 0.7), 1.0), (1.0, br_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="4" cy="4" rx="64" ry="11" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Stepped lotus-footed brass pedestal base
    parts.append(f'<path d="M-52 0 L-42 -20 L42 -20 L52 0 Z" fill="url(#{g_br})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<path d="M-36 -20 C-36 -38 -20 -46 -14 -48 L14 -48 C20 -46 36 -38 36 -20 Z" fill="url(#{g_br})" stroke="{ink}" stroke-width="2.6"/>')

    # Tapering turned-brass shaft with decorative rings
    parts.append(f'<polygon points="-14,-48 -7,-248 7,-248 14,-48" fill="url(#{g_br})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(f'<line x1="-6" y1="-54" x2="-3" y2="-242" stroke="{PAPER_HI}" stroke-width="2.6" opacity="0.65"/>')

    # 3 Graduated tiers of projecting scrolled brass lamp brackets & glowing diyas
    tiers = [
        (-104, 62, 1.00),
        (-162, 48, 0.90),
        (-214, 34, 0.80),
    ]
    for ty, span, sc in tiers:
        # Center collar ring
        parts.append(f'<ellipse cx="0" cy="{ty}" rx="{16 * sc:.1f}" ry="6" fill="{br_hi}" stroke="{ink}" stroke-width="2.0"/>')
        for side in (-1, 1):
            # Scrolled S-bracket arm
            parts.append(
                f'<path d="M{side * 10} {ty + 8} C{side * span * 0.55:.1f} {ty + 14} '
                f'{side * span * 0.78:.1f} {ty - 4} {side * span:.1f} {ty - 2}" '
                f'fill="none" stroke="{br_mid}" stroke-width="5.2"/>'
            )
            parts.append(
                f'<path d="M{side * 10} {ty + 8} C{side * span * 0.55:.1f} {ty + 14} '
                f'{side * span * 0.78:.1f} {ty - 4} {side * span:.1f} {ty - 2}" '
                f'fill="none" stroke="{ink}" stroke-width="1.8"/>'
            )
            # Brass diya cup
            lx = side * span
            ly = ty - 2
            parts.append(
                f'<path d="M{lx - 11 * sc:.1f} {ly:.1f} Q{lx:.1f} {ly + 10 * sc:.1f} {lx + 11 * sc:.1f} {ly:.1f} Z" '
                f'fill="url(#{g_br})" stroke="{ink}" stroke-width="1.8"/>'
            )
            parts.append(_diya_flame(lx, ly - 1, sc * 0.92, m, tilt=rng.uniform(-0.3, 0.3)))

        # Center front-facing diya on each tier
        parts.append(f'<path d="M{-10 * sc:.1f} {ty + 2} Q0 {ty + 11 * sc:.1f} {10 * sc:.1f} {ty + 2} Z" fill="url(#{g_br})" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(_diya_flame(0, ty + 1, sc * 0.88, m, tilt=rng.uniform(-0.25, 0.25)))

    # Crowning lotus dish & Kalasha top finial
    parts.append(f'<path d="M-20 -248 Q0 -238 20 -248 L12 -260 L-12 -260 Z" fill="url(#{g_br})" stroke="{ink}" stroke-width="2.4"/>')
    parts.append(f'<path d="M-8 -260 C-10 -272 -4 -280 0 -288 C4 -280 10 -272 8 -260 Z" fill="{br_hi}" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(_diya_flame(0, -288, 0.96, m, tilt=0.0))

    return _wrap("brass_deepstambh_lamp_pillar", "".join(parts), x, y, scale, flip, mood, seed)


def battlefield_war_banner(x: float = 0, y: float = 0, scale: float = 1.0,
                           flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Epic Mahabharata/Ramayana chariot war standard (Dhwaja) with gilded spear-pole, billowing crimson-saffron pennant & solar emblem."""
    m = _get_mood(mood)
    rng = random.Random(seed * 193 + 19)
    ink = m["ink"]
    pole_hi = _tone("#c69054", m, "hi")
    pole_dk = _tone("#6e4628", m, "sh")
    gold_hi = _tone("#f5cf68", m, "hi")
    gold_mid = _tone("#ce9232", m, "mid")
    flag_hi = _tone("#e06c2e", m, "hi")
    flag_mid = _tone("#be3c32", m, "mid")
    flag_sh = _tone("#86262a", m, "sh")

    g_fl = _uid("bnr_fl")
    g_pl = _uid("bnr_pl")
    defs = (
        "<defs>"
        + _lin(g_fl, [(0.0, flag_hi, 1.0), (0.42, flag_mid, 1.0), (0.72, flag_sh, 1.0), (1.0, flag_mid, 1.0)], 0, 0, 1, 0.25)
        + _lin(g_pl, [(0.0, pole_hi, 1.0), (1.0, pole_dk, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="-48" cy="4" rx="28" ry="7" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Tall gilded-wood/bronze flagpole slightly angled dynamically
    px = -52
    parts.append(f'<rect x="{px - 5}" y="-264" width="10" height="266" rx="3" fill="url(#{g_pl})" stroke="{ink}" stroke-width="2.8"/>')
    # Ornate brass crossbar & spear finial tip
    parts.append(
        f'<path d="M{px - 10} -264 Q{px} -294 {px} -312 Q{px} -294 {px + 10} -264 Z" '
        f'fill="{gold_hi}" stroke="{ink}" stroke-width="2.4"/>'
    )
    parts.append(f'<circle cx="{px}" cy="-262" r="9" fill="{gold_mid}" stroke="{ink}" stroke-width="2.2"/>')
    # Decorative hanging gold tassel below spearhead
    parts.append(
        f'<path d="M{px - 6} -254 Q{px - 18} -236 {px - 14} -218" fill="none" stroke="{gold_hi}" stroke-width="3.2"/>'
        f'<path d="M{px - 18} -218 L{px - 10} -218 L{px - 12} -202 L{px - 20} -202 Z" fill="{flag_hi}" stroke="{ink}" stroke-width="1.6"/>'
    )

    # Billowing forked triangular war pennant (Dhwaja) with wind-rippled folds
    wv = rng.uniform(-5.0, 5.0)
    pennant = (
        f"M{px + 5} -254 C{px + 58} {-266 + wv:.1f} {px + 114} {-236 - wv:.1f} {px + 178} {-248 + wv:.1f} "
        f"L{px + 138} {-206 + wv * 0.5:.1f} "
        f"L{px + 174} {-168 - wv:.1f} "
        f"C{px + 112} {-162 + wv:.1f} {px + 62} {-176 - wv:.1f} {px + 5} -158 Z"
    )
    parts.append(f'<path d="{pennant}" fill="url(#{g_fl})" stroke="{ink}" stroke-width="3.2"/>')

    # Ornate golden brocade border along top & bottom edges
    parts.append(
        f'<path d="M{px + 8} -246 C{px + 58} {-257 + wv:.1f} {px + 112} {-229 - wv:.1f} {px + 164} {-240 + wv:.1f}" '
        f'fill="none" stroke="{gold_hi}" stroke-width="4.2"/>'
    )
    parts.append(
        f'<path d="M{px + 8} -166 C{px + 62} {-182 - wv:.1f} {px + 110} {-169 + wv:.1f} {px + 160} {-174 - wv:.1f}" '
        f'fill="none" stroke="{gold_hi}" stroke-width="4.2"/>'
    )

    # Cloth wind-ripple shadow crease
    parts.append(
        f'<path d="M{px + 66} -244 Q{px + 78} -206 {px + 62} -170" fill="none" stroke="{flag_sh}" stroke-width="5.5" opacity="0.48"/>'
    )

    # Central Golden Solar / Chakra Emblem on banner
    ex, ey = px + 62, -206
    parts.append(f'<circle cx="{ex}" cy="{ey}" r="20" fill="none" stroke="{gold_hi}" stroke-width="3.6"/>')
    parts.append(f'<circle cx="{ex}" cy="{ey}" r="11" fill="{gold_hi}" stroke="{ink}" stroke-width="1.6"/>')
    for ang in range(0, 360, 45):
        ra = math.radians(ang)
        parts.append(
            f'<line x1="{ex + math.cos(ra) * 13:.1f}" y1="{ey + math.sin(ra) * 13:.1f}" '
            f'x2="{ex + math.cos(ra) * 26:.1f}" y2="{ey + math.sin(ra) * 26:.1f}" '
            f'stroke="{gold_hi}" stroke-width="2.6"/>'
        )
    # Secondary fluttering gold-edged lower streamer ribbon
    parts.append(
        f'<path d="M{px + 5} -154 Q{px + 42} -144 {px + 84} {-152 + wv:.1f} L{px + 72} {-142 + wv:.1f} '
        f'Q{px + 38} -136 {px + 5} -142 Z" fill="{gold_mid}" stroke="{ink}" stroke-width="1.8"/>'
    )
    # Ornate bronze base ferrule at bottom of war standard
    parts.append(f'<path d="M{px - 8} -12 L{px + 8} -12 L{px + 5} 4 L{px - 5} 4 Z" fill="{gold_mid}" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(_glint(px, -310, 6.0, PAPER_HI, 0.88))

    return _wrap("battlefield_war_banner", "".join(parts), x, y, scale, flip, mood, seed)


def drifting_cloud_bank(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Painterly Pahari/Rajput storybook cloud bank with warm sunlit cream-apricot tops, lavender underbelly & curling spiral wisps."""
    m = _get_mood(mood)
    rng = random.Random(seed * 197 + 20)
    ink = _mix(m["ink"], "#6a5274", 0.35)
    cld_hi = _tone("#fff5e2", m, "hi")
    cld_mid = _tone("#f3dfd0", m, "mid")
    cld_sh = _tone("#c8aec4", m, "sh")

    g_cl = _uid("drf_cl")
    defs = (
        "<defs>"
        + _lin(g_cl, [(0.0, cld_hi, 0.98), (0.58, cld_mid, 0.95), (1.0, cld_sh, 0.92)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Soft shaded underbelly layer
    parts.append(
        f'<path d="M-128 24 C-138 6 -116 -12 -88 -12 C-76 -38 -36 -54 2 -48 '
        f'C34 -64 82 -52 94 -18 C122 -18 142 2 132 24 C118 40 -116 40 -128 24 Z" '
        f'fill="{cld_sh}" opacity="0.72" stroke="none"/>'
    )

    # Main billowing sculpted Pahari cloud silhouette
    ox = rng.uniform(-3, 3)
    cloud_main = (
        f"M-126 16 C-134 -6 -108 -22 -84 -18 C-76 -48 -38 -64 -4 -52 "
        f"C16 -78 68 -74 84 -38 C112 -40 134 -16 128 12 "
        f"C116 28 74 28 36 26 C-18 32 -98 30 -126 16 Z"
    )
    parts.append(f'<path d="{cloud_main}" fill="url(#{g_cl})" stroke="{ink}" stroke-width="2.6"/>')

    # Sunlit warm cream-apricot top rims on each cumulus lobe
    parts.append(
        f'<path d="M-76 -22 C-66 -46 -34 -56 -8 -46" fill="none" stroke="{PAPER_HI}" stroke-width="4.2" opacity="0.82"/>'
        f'<path d="M4 -54 C24 -70 62 -64 76 -36" fill="none" stroke="{PAPER_HI}" stroke-width="4.6" opacity="0.86"/>'
        f'<path d="M88 -32 C108 -32 122 -16 120 4" fill="none" stroke="{m["hi"]}" stroke-width="3.2" opacity="0.72"/>'
    )

    # Interior stylized Rajput cloud-curl contours
    parts.append(
        f'<path d="M-54 6 C-42 -8 -18 -8 -10 4 C-4 12 -14 18 -20 12" fill="none" stroke="{ink}" stroke-width="1.8" opacity="0.52"/>'
        f'<path d="M22 4 C34 -10 60 -10 68 4 C74 12 64 18 58 12" fill="none" stroke="{ink}" stroke-width="1.8" opacity="0.52"/>'
    )

    # Trailing gossamer spiral wisps left & right
    parts.append(
        f'<path d="M-134 10 C-152 8 -156 -4 -144 -8 C-138 -10 -134 -4 -140 -2" fill="none" stroke="{cld_hi}" stroke-width="3.2"/>'
        f'<path d="M-134 10 C-152 8 -156 -4 -144 -8 C-138 -10 -134 -4 -140 -2" fill="none" stroke="{ink}" stroke-width="1.5" opacity="0.65"/>'
        f'<path d="M{132 + ox:.1f} 6 C{152 + ox:.1f} 4 {156 + ox:.1f} -8 {144 + ox:.1f} -12 C{138 + ox:.1f} -14 {134 + ox:.1f} -8 {140 + ox:.1f} -6" '
        f'fill="none" stroke="{cld_hi}" stroke-width="3.2"/>'
        f'<path d="M{132 + ox:.1f} 6 C{152 + ox:.1f} 4 {156 + ox:.1f} -8 {144 + ox:.1f} -12 C{138 + ox:.1f} -14 {134 + ox:.1f} -8 {140 + ox:.1f} -6" '
        f'fill="none" stroke="{ink}" stroke-width="1.5" opacity="0.65"/>'
    )

    return _wrap("drifting_cloud_bank", "".join(parts), x, y, scale, flip, mood, seed)




# ---------------------------------------------------------------------------
# 4B. TWELVE NEW 2.5D EXPANSION PIECES (v15.0.0 — 32-PIECE STUDIO KIT)
# ---------------------------------------------------------------------------

def dravidian_gopuram_tower(x: float = 0, y: float = 0, scale: float = 1.0,
                            flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Tiered South Indian Dravidian temple gateway tower (Gopuram) with carved cornices, kuta/shala shrines & golden kalashams."""
    m = _get_mood(mood)
    rng = random.Random(seed * 211 + 21)
    ink = m["ink"]
    st_hi = _tone("#f0d8a8", m, "hi")
    st_mid = _tone("#d5a268", m, "mid")
    st_sh = _tone("#8e5d40", m, "sh")
    terra_hi = _tone("#e08b62", m, "hi")
    terra_mid = _tone("#c26444", m, "mid")
    ochre_mid = _tone("#d8a64c", m, "mid")
    sage_mid = _tone("#6e9168", m, "mid")
    gold_hi = _tone("#f5d26e", m, "hi")
    gold_mid = _tone("#ce9232", m, "mid")
    portal_dk = _tone("#3c2842", m, "sh")

    g_base = _uid("gop_bs")
    g_tier = _uid("gop_tr")
    g_roof = _uid("gop_rf")
    g_au = _uid("gop_au")
    g_glow = _uid("gop_gl")
    defs = (
        "<defs>"
        + _lin(g_base, [(0.0, st_hi, 1.0), (0.45, st_mid, 1.0), (0.85, _mix(st_mid, st_sh, 0.7), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_tier, [(0.0, terra_hi, 1.0), (0.48, terra_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_roof, [(0.0, _tone("#e8b66c", m, "hi"), 1.0), (0.5, _tone("#c47e42", m, "mid"), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_au, [(0.0, gold_hi, 1.0), (0.55, gold_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_glow, [(0.0, m["glow"], 0.62), (0.65, m["flame"], 0.18), (1.0, portal_dk, 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Ground contact shadow
    parts.append(f'<ellipse cx="6" cy="5" rx="126" ry="13" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Wide stepped Adhishthana plinth & lower stone gateway wall (2.5D bevels)
    parts.append(f'<rect x="-116" y="-18" width="232" height="18" rx="3" fill="url(#{g_base})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<rect x="-104" y="-82" width="208" height="64" rx="2" fill="url(#{g_base})" stroke="{ink}" stroke-width="3.0"/>')
    # Right-side 2.5D shadow plane on base wall
    parts.append(f'<rect x="64" y="-80" width="38" height="60" fill="{st_sh}" opacity="0.36" stroke="none"/>')
    # Pilasters flanking gateway
    for px in (-88, -62, -38, 38, 62, 88):
        parts.append(f'<rect x="{px - 5}" y="-78" width="10" height="58" fill="{_mix(st_hi, st_mid, 0.45)}" stroke="{ink}" stroke-width="1.6"/>')
    # Central recessed gateway passage (Dvara) with warm inner sanctum glow
    parts.append(f'<rect x="-26" y="-74" width="52" height="74" fill="{portal_dk}" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="0" cy="-36" r="34" fill="url(#{g_glow})" stroke="none"/>')
    parts.append(f'<path d="M-26 -74 L-18 -64 L18 -64 L26 -74 Z" fill="{st_sh}" stroke="{ink}" stroke-width="1.6"/>')
    # Carved lintel & doorway steps
    parts.append(f'<rect x="-32" y="-82" width="64" height="10" rx="2" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<rect x="-24" y="-8" width="48" height="8" rx="1.5" fill="{st_hi}" stroke="{ink}" stroke-width="1.8"/>')

    # Four tapering Dravidian Talas (stories) with polychrome miniature shrines & overhanging Kapota cornices
    tala_specs = [
        # (y_bottom, half_w, h, fill_accent, shrine_count)
        (-82, 98, 42, ochre_mid, 5),
        (-124, 82, 38, terra_mid, 4),
        (-162, 66, 36, sage_mid, 3),
        (-198, 52, 32, ochre_mid, 3),
    ]
    for idx_t, (yb, hw, th, acc_col, scnt) in enumerate(tala_specs):
        yt = yb - th
        # Cast shadow under cornice
        parts.append(f'<rect x="{-hw + 4}" y="{yb - 5}" width="{(hw - 4) * 2}" height="6" fill="{ink}" opacity="0.24" stroke="none"/>')
        # Main tapered tier wall
        parts.append(
            f'<polygon points="{-hw},{yb} {-hw + 7},{yt} {hw - 7},{yt} {hw},{yb}" '
            f'fill="url(#{g_tier})" stroke="{ink}" stroke-width="2.6"/>'
        )
        # Right 2.5D shaded facet
        parts.append(
            f'<polygon points="{hw * 0.42:.1f},{yb} {hw * 0.38:.1f},{yt} {hw - 7},{yt} {hw},{yb}" '
            f'fill="{st_sh}" opacity="0.34" stroke="none"/>'
        )
        # Miniature carved Kuta/Shala pavilions across the tier
        span = (hw - 16) * 2
        step_x = span / max(1, scnt - 1) if scnt > 1 else 0
        for s_i in range(scnt):
            sx = -(hw - 16) + s_i * step_x if scnt > 1 else 0
            sw_m = 13 if s_i in (0, scnt - 1) else 15
            sh_m = th * 0.54
            col_s = acc_col if (s_i % 2 == 0) else _mix(st_hi, gold_hi, 0.35)
            # Mini shrine body
            parts.append(
                f'<rect x="{sx - sw_m * 0.5:.1f}" y="{yb - sh_m - 6:.1f}" width="{sw_m:.1f}" height="{sh_m:.1f}" rx="1.5" '
                f'fill="{col_s}" stroke="{ink}" stroke-width="1.5"/>'
            )
            # Mini domed kuta cap
            parts.append(
                f'<path d="M{sx - sw_m * 0.62:.1f} {yb - sh_m - 6:.1f} Q{sx:.1f} {yb - sh_m - 15:.1f} '
                f'{sx + sw_m * 0.62:.1f} {yb - sh_m - 6:.1f} Z" fill="url(#{g_au})" stroke="{ink}" stroke-width="1.4"/>'
            )
            # Dark tiny niche dot
            parts.append(
                f'<rect x="{sx - 2.6:.1f}" y="{yb - sh_m + 1:.1f}" width="5.2" height="{sh_m * 0.48:.1f}" rx="1" '
                f'fill="{portal_dk}" opacity="0.72" stroke="none"/>'
            )
        # Overhanging curved Kapota cornice molding at top of tier
        parts.append(
            f'<path d="M{-hw - 5} {yt + 6} Q{-hw - 2} {yt - 2} {-hw + 8} {yt - 2} '
            f'L{hw - 8} {yt - 2} Q{hw + 2} {yt - 2} {hw + 5} {yt + 6} Z" '
            f'fill="url(#{g_base})" stroke="{ink}" stroke-width="2.2"/>'
        )
        parts.append(f'<line x1="{-hw + 6}" y1="{yt + 1}" x2="{hw * 0.35:.1f}" y2="{yt + 1}" stroke="{m["hi"]}" stroke-width="2.0" opacity="0.70"/>')

    # Crowning barrel-vaulted Shala roof (distinctive South Indian Gopuram silhouette!)
    parts.append(
        f'<path d="M-50 -230 C-56 -262 -44 -282 -26 -284 L26 -284 C44 -282 56 -262 50 -230 Z" '
        f'fill="url(#{g_roof})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Sunlit left-upper highlight on barrel vault
    parts.append(f'<path d="M-40 -236 C-44 -258 -34 -274 -18 -278 L10 -278" fill="none" stroke="{m["hi"]}" stroke-width="3.2" opacity="0.68"/>')
    # Ornate central Nasika / Kirtimukha horseshoe gable ornament
    parts.append(
        f'<path d="M-18 -232 C-20 -258 -10 -274 0 -278 C10 -274 20 -258 18 -232 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.2"/>'
    )
    parts.append(f'<circle cx="0" cy="-252" r="7.5" fill="{terra_mid}" stroke="{ink}" stroke-width="1.6"/>')
    parts.append(f'<circle cx="0" cy="-252" r="3.2" fill="{gold_hi}" stroke="none"/>')
    # Side gable horns
    for side in (-1, 1):
        parts.append(
            f'<path d="M{side * 48} -252 C{side * 62} -256 {side * 64} -272 {side * 52} -276" '
            f'fill="none" stroke="{gold_hi}" stroke-width="3.5"/>'
            f'<path d="M{side * 48} -252 C{side * 62} -256 {side * 64} -272 {side * 52} -276" '
            f'fill="none" stroke="{ink}" stroke-width="1.6"/>'
        )

    # Row of 5 golden Kalasham finials crowning the ridge
    for kx in (-30, -15, 0, 15, 30):
        kh = 18 if kx == 0 else (15 if abs(kx) == 15 else 13)
        parts.append(
            f'<path d="M{kx - 4.5} -284 C{kx - 6} {-284 - kh * 0.55:.1f} {kx - 2.5} {-284 - kh * 0.85:.1f} {kx} {-284 - kh:.1f} '
            f'C{kx + 2.5} {-284 - kh * 0.85:.1f} {kx + 6} {-284 - kh * 0.55:.1f} {kx + 4.5} -284 Z" '
            f'fill="url(#{g_au})" stroke="{ink}" stroke-width="1.7"/>'
        )
    parts.append(_glint(0, -304, 6.8, PAPER_HI, 0.90))
    parts.append(_glint(-30, -298, 4.2, m["hi"], 0.78))
    parts.append(_glint(30, -298, 4.2, m["hi"], 0.78))

    parts.append(_crayon_hatch(rng, -94, -74, -40, -24, 6, INK_STONE, 0.22, 1.2, horizontal=True))
    return _wrap("dravidian_gopuram_tower", "".join(parts), x, y, scale, flip, mood, seed)


def stepwell_baori_stairs(x: float = 0, y: float = 0, scale: float = 1.0,
                          flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Geometric criss-cross Indian sandstone stepwell (Chand Baori style) descending to calm reflection water."""
    m = _get_mood(mood)
    rng = random.Random(seed * 223 + 22)
    ink = m["ink"]
    st_hi = _tone("#f0d8aa", m, "hi")
    st_mid = _tone("#d4a472", m, "mid")
    st_warm = _tone("#be8656", m, "mid")
    st_sh = _tone("#84573f", m, "sh")
    st_deep = _tone("#593a38", m, "sh")
    w_hi = m["water_hi"]
    w_mid = m["water_mid"]
    w_deep = m["water_deep"]

    g_wall = _uid("bao_wl")
    g_wt = _uid("bao_wt")
    defs = (
        "<defs>"
        + _lin(g_wall, [(0.0, st_hi, 1.0), (0.52, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_wt, [(0.0, w_deep, 1.0), (0.45, w_mid, 0.98), (1.0, w_hi, 0.95)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Outer architectural basin enclosure frame (2.5D perspective trapezoid)
    parts.append(
        f'<polygon points="-138,-182 138,-182 128,8 -128,8" fill="{st_deep}" stroke="{ink}" stroke-width="3.2"/>'
    )

    # Top perimeter sandstone parapet & recessed colonnade arcade
    parts.append(f'<rect x="-142" y="-196" width="284" height="18" rx="3" fill="url(#{g_wall})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<line x1="-136" y1="-191" x2="90" y2="-191" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.72"/>')
    # Back gallery wall with 5 cusped arches
    parts.append(f'<rect x="-126" y="-178" width="252" height="36" fill="url(#{g_wall})" stroke="{ink}" stroke-width="2.4"/>')
    for ax in (-92, -46, 0, 46, 92):
        parts.append(
            f'<path d="M{ax - 15} -142 L{ax - 15} -162 Q{ax} -176 {ax + 15} -162 L{ax + 15} -142 Z" '
            f'fill="{st_deep}" stroke="{ink}" stroke-width="2.0"/>'
        )
        parts.append(
            f'<path d="M{ax - 11} -142 L{ax - 11} -160 Q{ax} -170 {ax + 11} -160 L{ax + 11} -142 Z" '
            f'fill="{m["sh"]}" opacity="0.45" stroke="none"/>'
        )

    # 3 tiered horizontal sandstone landings with geometric criss-cross V-shaped step flights!
    tiers = [
        # (y_top, y_bot, half_w_top, half_w_bot, v_count)
        (-142, -104, 126, 114, 4),
        (-104, -68, 114, 102, 4),
        (-68, -34, 102, 90, 3),
    ]
    for t_i, (yt, yb, hwt, hwb, vcnt) in enumerate(tiers):
        # Back shadow wall of this tier
        t_wall_col = _mix(st_warm, st_sh, 0.25 + t_i * 0.22)
        parts.append(
            f'<polygon points="{-hwt},{yt} {hwt},{yt} {hwb},{yb} {-hwb},{yb}" '
            f'fill="{t_wall_col}" stroke="{ink}" stroke-width="2.2"/>'
        )
        # Horizontal landing ledge at top of tier
        parts.append(
            f'<rect x="{-hwt}" y="{yt}" width="{hwt * 2}" height="7" fill="{_mix(st_hi, st_mid, 0.25 + t_i * 0.15)}" stroke="{ink}" stroke-width="1.8"/>'
        )
        # Geometric criss-cross symmetrical V-step pyramids (classic Chand Baori triangles)
        cell_w_t = (hwt * 2.0) / vcnt
        for j in range(vcnt):
            x_left = -hwt + j * cell_w_t
            x_right = x_left + cell_w_t
            x_mid = (x_left + x_right) * 0.5
            # Left descending half-flight & right descending half-flight forming inverted V shadow underneath
            # Shadowed triangular under-stair void
            parts.append(
                f'<polygon points="{x_left + 4:.1f},{yb} {x_mid:.1f},{yt + 9:.1f} {x_right - 4:.1f},{yb}" '
                f'fill="{st_deep}" opacity="0.72" stroke="{ink}" stroke-width="1.3"/>'
            )
            # 5 crisp stepped treads descending left & right from the apex
            n_steps = 5
            for s in range(n_steps):
                f0 = s / n_steps
                f1 = (s + 1) / n_steps
                sy = yt + 7 + f0 * (yb - yt - 7)
                sh_s = (yb - yt - 7) / n_steps
                # Left stair block
                lx0 = x_left + f0 * (cell_w_t * 0.46)
                lx1 = x_left + f1 * (cell_w_t * 0.46) + 5
                parts.append(
                    f'<rect x="{lx0:.1f}" y="{sy:.1f}" width="{lx1 - lx0:.1f}" height="{sh_s * 0.55:.1f}" '
                    f'fill="{st_hi}" stroke="{ink}" stroke-width="1.1"/>'
                )
                parts.append(
                    f'<rect x="{lx0:.1f}" y="{sy + sh_s * 0.55:.1f}" width="{lx1 - lx0:.1f}" height="{sh_s * 0.45:.1f}" '
                    f'fill="{st_mid}" stroke="{ink}" stroke-width="1.0"/>'
                )
                # Right stair block (mirrored, slightly warmer shadow for 2.5D light direction)
                rx1 = x_right - f0 * (cell_w_t * 0.46)
                rx0 = x_right - f1 * (cell_w_t * 0.46) - 5
                parts.append(
                    f'<rect x="{rx0:.1f}" y="{sy:.1f}" width="{rx1 - rx0:.1f}" height="{sh_s * 0.55:.1f}" '
                    f'fill="{_mix(st_hi, st_mid, 0.45)}" stroke="{ink}" stroke-width="1.1"/>'
                )
                parts.append(
                    f'<rect x="{rx0:.1f}" y="{sy + sh_s * 0.55:.1f}" width="{rx1 - rx0:.1f}" height="{sh_s * 0.45:.1f}" '
                    f'fill="{st_sh}" stroke="{ink}" stroke-width="1.0"/>'
                )

    # Flanking 2.5D perspective side bastion walls (left lit, right shaded)
    parts.append(
        f'<polygon points="-138,-178 -122,-178 -90,-34 -128,8" fill="{_mix(st_hi, st_mid, 0.32)}" stroke="{ink}" stroke-width="2.6"/>'
    )
    parts.append(
        f'<polygon points="138,-178 122,-178 90,-34 128,8" fill="{_mix(st_mid, st_sh, 0.55)}" stroke="{ink}" stroke-width="2.6"/>'
    )
    # Stone course lines on side walls
    for sy_l in (-142, -104, -68, -34):
        frac = (sy_l + 178) / 186.0
        parts.append(f'<line x1="{-138 + frac * 10:.1f}" y1="{sy_l}" x2="{-122 + frac * 32:.1f}" y2="{sy_l}" stroke="{ink}" stroke-width="1.5" opacity="0.55"/>')
        parts.append(f'<line x1="{138 - frac * 10:.1f}" y1="{sy_l}" x2="{122 - frac * 32:.1f}" y2="{sy_l}" stroke="{ink}" stroke-width="1.5" opacity="0.55"/>')

    # Calm reflection water pool at bottom of stepwell
    parts.append(
        f'<polygon points="-90,-34 90,-34 114,4 -114,4" fill="url(#{g_wt})" stroke="{ink}" stroke-width="2.4"/>'
    )
    # Wet dark stone water-line rim + soft mirrored stepwell reflection triangles
    parts.append(f'<line x1="-90" y1="-32" x2="90" y2="-32" stroke="{w_deep}" stroke-width="4.0" opacity="0.65"/>')
    for rx_t in (-52, 0, 52):
        parts.append(f'<polygon points="{rx_t - 24},-32 {rx_t},-14 {rx_t + 24},-32" fill="{st_sh}" opacity="0.18" stroke="none"/>')
    # Soft geometric reflection of steps & sunlit ripples on water
    for rx, ry, rw in ((-48, -22, 34), (16, -24, 40), (-26, -12, 54), (30, -8, 36), (-62, -4, 30)):
        parts.append(
            f'<path d="M{rx} {ry} Q{rx + rw * 0.5:.1f} {ry - 2.2:.1f} {rx + rw} {ry}" '
            f'fill="none" stroke="{w_hi}" stroke-width="2.2" opacity="0.72"/>'
        )
    # Small floating lotus bloom on the calm water
    parts.append(f'<ellipse cx="-18" cy="-16" rx="10" ry="4" fill="{_tone("#4e8450", m, "mid")}" stroke="{ink}" stroke-width="1.2"/>')
    parts.append(f'<path d="M-23 -17 Q-18 -25 -13 -17 Z" fill="{_tone("#e88c98", m, "hi")}" stroke="{ink}" stroke-width="1.1"/>')

    # Front stone sill border
    parts.append(f'<rect x="-132" y="2" width="264" height="12" rx="2.5" fill="url(#{g_wall})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(_crayon_hatch(rng, -118, -192, 80, -182, 6, INK_STONE, 0.20, 1.2, horizontal=True))

    return _wrap("stepwell_baori_stairs", "".join(parts), x, y, scale, flip, mood, seed)


def shiva_lingam_peetham(x: float = 0, y: float = 0, scale: float = 1.0,
                         flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Sacred carved granite Shiva Lingam on stepped Yoni Peetham with Tripundra, Bilva leaves & marigold garland."""
    m = _get_mood(mood)
    rng = random.Random(seed * 227 + 23)
    ink = m["ink"]
    # Warm dark basalt-granite palette (never pure black!)
    bas_hi = _tone("#766882", m, "hi")
    bas_mid = _tone("#4c425a", m, "mid")
    bas_sh = _tone("#2f2740", m, "sh")
    peeth_hi = _tone("#96889e", m, "hi")
    peeth_mid = _tone("#6a5d76", m, "mid")
    peeth_sh = _tone("#3f354e", m, "sh")
    ash_col = _tone("#f7edd6", m, "hi")
    kumkum = _tone("#c9382e", m, "mid")
    bilva_hi = _tone("#78a856", m, "hi")
    bilva_mid = _tone("#4b7d3c", m, "mid")
    marigold = _tone("#eb902e", m, "mid")
    gold_hi = _tone("#f5ce66", m, "hi")

    g_ling = _uid("shv_lg")
    g_pth = _uid("shv_pt")
    g_aura = _uid("shv_au")
    defs = (
        "<defs>"
        + _lin(g_ling, [(0.0, bas_hi, 1.0), (0.34, bas_mid, 1.0), (0.78, bas_sh, 1.0), (1.0, _mix(bas_sh, ink, 0.35), 1.0)], 0, 0, 1, 0)
        + _lin(g_pth, [(0.0, peeth_hi, 1.0), (0.45, peeth_mid, 1.0), (1.0, peeth_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_aura, [(0.0, m["glow"], 0.34), (0.55, m["hi"], 0.14), (1.0, m["glow"], 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Subtle sacred aura behind the Lingam
    parts.append(f'<circle cx="-8" cy="-148" r="88" fill="url(#{g_aura})" stroke="none"/>')
    # Ground contact shadow
    parts.append(f'<ellipse cx="8" cy="6" rx="116" ry="15" fill="{m["sh"]}" opacity="0.34" stroke="none"/>')

    # Stepped octagonal-style carved stone Adhishthana base of Peetham
    parts.append(f'<ellipse cx="-8" cy="-4" rx="92" ry="18" fill="url(#{g_pth})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(
        f'<path d="M-86 -10 L-76 -34 L60 -34 L70 -10 C56 4 -72 4 -86 -10 Z" '
        f'fill="url(#{g_pth})" stroke="{ink}" stroke-width="2.8"/>'
    )
    # Recessed carved lotus-petal waist (Gala)
    parts.append(
        f'<path d="M-64 -34 C-56 -52 -54 -64 -62 -76 L46 -76 C38 -64 40 -52 48 -34 Z" '
        f'fill="url(#{g_pth})" stroke="{ink}" stroke-width="2.8"/>'
    )
    for lx in (-44, -26, -8, 10, 28):
        parts.append(f'<path d="M{lx - 9} -34 Q{lx} -54 {lx + 9} -34" fill="{_mix(peeth_hi, peeth_mid, 0.45)}" stroke="{ink}" stroke-width="1.6"/>')

    # Upper Yoni Peetham basin & extended Pranala (sacred water spout) projecting right
    parts.append(
        f'<path d="M-82 -82 C-84 -98 -48 -108 -8 -108 C22 -108 50 -102 64 -94 L124 -88 L120 -72 L60 -70 '
        f'C44 -60 16 -56 -8 -56 C-52 -56 -80 -66 -82 -82 Z" '
        f'fill="url(#{g_pth})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Top oval basin lip & spout channel groove
    parts.append(f'<ellipse cx="-8" cy="-86" rx="68" ry="17" fill="{_mix(peeth_hi, peeth_mid, 0.35)}" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(f'<ellipse cx="-8" cy="-86" rx="54" ry="11" fill="{peeth_sh}" opacity="0.58" stroke="{ink}" stroke-width="1.5"/>')
    # Carved spout channel extending right
    parts.append(f'<path d="M44 -90 L120 -85 L118 -78 L44 -81 Z" fill="{peeth_sh}" stroke="{ink}" stroke-width="1.6"/>')
    parts.append(f'<line x1="-68" y1="-88" x2="26" y2="-92" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.65"/>')

    # Main 2.5D cylindrical Shiva Lingam shaft + smooth hemispherical dome
    parts.append(
        f'<path d="M-40 -86 L-40 -174 C-40 -212 -22 -228 -8 -228 C6 -228 24 -212 24 -174 L24 -86 '
        f'C10 -78 -26 -78 -40 -86 Z" fill="url(#{g_ling})" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Soft sunlit left-side specular sheen on polished granite
    parts.append(
        f'<path d="M-29 -94 L-29 -172 C-29 -198 -19 -214 -12 -218" '
        f'fill="none" stroke="{_mix(bas_hi, PAPER_HI, 0.42)}" stroke-width="5.5" opacity="0.62"/>'
    )

    # Sacred horizontal Tripundra (three Vibhuti ash lines) + central crimson Kumkum tilak
    for ty in (-176, -165, -154):
        parts.append(
            f'<path d="M-30 {ty} Q-8 {ty + 5} 14 {ty}" fill="none" stroke="{ash_col}" stroke-width="4.2" opacity="0.94"/>'
            f'<path d="M-30 {ty} Q-8 {ty + 5} 14 {ty}" fill="none" stroke="{ink}" stroke-width="0.9" opacity="0.35"/>'
        )
    # Central Kumkum bindi & crescent mark
    parts.append(f'<circle cx="-8" cy="-162" r="5.5" fill="{kumkum}" stroke="{ink}" stroke-width="1.3"/>')
    parts.append(f'<circle cx="-9.5" cy="-163.5" r="1.8" fill="{gold_hi}" stroke="none"/>')

    # Draped marigold & jasmine garland around neck of Lingam
    garland_pts = [(-41, -118), (-33, -106), (-20, -98), (-6, -96), (8, -98), (20, -106), (26, -118)]
    for idx_g, (gx, gy) in enumerate(garland_pts):
        col_g = marigold if idx_g % 2 == 0 else ash_col
        r_g = 7.5 if idx_g % 2 == 0 else 5.5
        parts.append(f'<circle cx="{gx}" cy="{gy}" r="{r_g}" fill="{col_g}" stroke="{ink}" stroke-width="1.6"/>')
        if idx_g % 2 == 0:
            parts.append(f'<circle cx="{gx - 1.5}" cy="{gy - 1.5}" r="2.2" fill="{gold_hi}" stroke="none"/>')

    # Sacred trefoil Bilva (Bael) leaves resting on the crown of the Lingam
    def _bilva_trefoil(cx: float, cy: float, ang: float, sc: float = 1.0) -> str:
        sub: List[str] = []
        for da, l_len, l_w in ((-52, 16, 7), (0, 21, 8.5), (52, 16, 7)):
            a = math.radians(ang + da)
            tx = cx + math.cos(a) * l_len * sc
            ty = cy + math.sin(a) * l_len * sc
            px = -math.sin(a) * l_w * sc
            py = math.cos(a) * l_w * sc
            mx = (cx + tx) * 0.55
            my = (cy + ty) * 0.55
            sub.append(
                f'<path d="M{cx:.1f} {cy:.1f} Q{mx + px:.1f} {my + py:.1f} {tx:.1f} {ty:.1f} '
                f'Q{mx - px:.1f} {my - py:.1f} {cx:.1f} {cy:.1f} Z" fill="{bilva_mid}" stroke="{ink}" stroke-width="1.5"/>'
            )
            sub.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{bilva_hi}" stroke-width="1.2"/>')
        return "".join(sub)

    parts.append(_bilva_trefoil(-12, -225, -82, 1.0))
    parts.append(_bilva_trefoil(14, -92, -30, 0.85))

    # Small glowing brass diya resting beside the base on the left
    parts.append(f'<path d="M-104 -4 Q-92 8 -80 -4 L-84 -10 L-100 -10 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')
    parts.append(_diya_flame(-92, -10, 0.72, m, tilt=0.2))

    parts.append(_crayon_hatch(rng, -56, -72, 24, -40, 6, INK_STONE, 0.22, 1.2, horizontal=True))
    return _wrap("shiva_lingam_peetham", "".join(parts), x, y, scale, flip, mood, seed)


def sacred_tulsi_vrindavan(x: float = 0, y: float = 0, scale: float = 1.0,
                           flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Traditional terracotta courtyard Tulsi Vrindavan planter with lush sacred Tulsi leaves, manjari blooms & lit diya niche."""
    m = _get_mood(mood)
    rng = random.Random(seed * 229 + 24)
    ink = m["ink"]
    ter_hi = _tone("#e69468", m, "hi")
    ter_mid = _tone("#c66844", m, "mid")
    ter_sh = _tone("#863f32", m, "sh")
    cream = _tone("#f7ebd4", m, "hi")
    niche_dk = _tone("#43252d", m, "sh")
    leaf_dk = _tone("#345d36", m, "sh")
    leaf_mid = _tone("#4e8446", m, "mid")
    leaf_hi = _tone("#86b558", m, "hi")
    manjari = _tone("#8e4a62", m, "mid")

    g_ter = _uid("tul_tr")
    g_nch = _uid("tul_nc")
    defs = (
        "<defs>"
        + _lin(g_ter, [(0.0, ter_hi, 1.0), (0.48, ter_mid, 1.0), (0.85, _mix(ter_mid, ter_sh, 0.65), 1.0), (1.0, ter_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_nch, [(0.0, m["glow"], 0.65), (0.6, m["flame"], 0.20), (1.0, niche_dk, 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Ground contact shadow
    parts.append(f'<ellipse cx="5" cy="5" rx="74" ry="12" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Stepped terracotta pedestal base (2.5D front + slight right-side bevel)
    parts.append(f'<rect x="-64" y="-18" width="128" height="18" rx="3" fill="url(#{g_ter})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(f'<rect x="-54" y="-34" width="108" height="16" rx="2" fill="url(#{g_ter})" stroke="{ink}" stroke-width="2.6"/>')
    # Main tapered Vrindavan planter body
    parts.append(
        f'<polygon points="-46,-34 -52,-128 52,-128 46,-34" fill="url(#{g_ter})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Right-side 2.5D shaded bevel facet
    parts.append(f'<polygon points="24,-34 28,-128 52,-128 46,-34" fill="{ter_sh}" opacity="0.36" stroke="none"/>')
    # Top flared lotus cornice rim
    parts.append(
        f'<polygon points="-58,-128 -64,-144 64,-144 58,-128" fill="url(#{g_ter})" stroke="{ink}" stroke-width="2.8"/>'
    )
    parts.append(f'<line x1="-58" y1="-140" x2="30" y2="-140" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.72"/>')
    # Small corner kalasha finials on the 4 corners of the planter rim
    for kx in (-58, 58):
        parts.append(f'<path d="M{kx - 5} -144 Q{kx} -156 {kx + 5} -144 Z" fill="{ter_hi}" stroke="{ink}" stroke-width="1.8"/>')

    # White-cream traditional Kolam / Rangoli lotus border on planter panels
    for rx in (-34, 34):
        parts.append(f'<path d="M{rx - 7} -54 L{rx} -64 L{rx + 7} -54 L{rx} -44 Z" fill="none" stroke="{cream}" stroke-width="1.8" opacity="0.86"/>')
        parts.append(f'<circle cx="{rx}" cy="-54" r="2.2" fill="{cream}" opacity="0.9"/>')
    parts.append(f'<line x1="-46" y1="-116" x2="46" y2="-116" stroke="{cream}" stroke-width="2.0" stroke-dasharray="4,4" opacity="0.82"/>')

    # Central arched Diya Niche with glowing clay lamp
    parts.append(
        f'<path d="M-20 -46 L-20 -82 Q0 -104 20 -82 L20 -46 Z" fill="{niche_dk}" stroke="{ink}" stroke-width="2.4"/>'
    )
    parts.append(f'<circle cx="0" cy="-68" r="24" fill="url(#{g_nch})" stroke="none"/>')
    # Clay diya saucer & warm flame inside niche
    parts.append(f'<path d="M-11 -52 Q0 -44 11 -52 L8 -56 L-8 -56 Z" fill="{ter_hi}" stroke="{ink}" stroke-width="1.6"/>')
    parts.append(_diya_flame(0, -56, 0.72, m, tilt=0.08))

    # Rich 2.5D layered sacred Tulsi plant emerging from planter top!
    # Soil mound
    parts.append(f'<ellipse cx="0" cy="-144" rx="44" ry="8" fill="{_tone("#5c3a2c", m, "sh")}" stroke="{ink}" stroke-width="1.8"/>')

    # Back-layer shaded Tulsi leaf clusters
    for bx, by, brx, bry in ((-34, -170, 22, 16), (34, -172, 22, 16), (0, -186, 32, 22), (-20, -196, 20, 16), (22, -196, 20, 16)):
        parts.append(f'<ellipse cx="{bx}" cy="{by}" rx="{brx}" ry="{bry}" fill="{leaf_dk}" stroke="{ink}" stroke-width="2.0"/>')

    # Central woody herb stems
    for sx, sy, ex, ey in ((0, -144, -26, -196), (0, -144, 0, -218), (0, -144, 28, -194), (0, -144, -44, -170), (0, -144, 44, -172)):
        parts.append(f'<path d="M{sx} {sy} Q{(sx + ex) * 0.45:.1f} {(sy + ey) * 0.55:.1f} {ex} {ey}" fill="none" stroke="{_tone("#5f4432", m, "sh")}" stroke-width="2.8"/>')

    # Crisp individual Tulsi leaves (mid & sunlit highlight layers)
    leaf_specs = [
        (-46, -162, -150, 22, leaf_mid), (-34, -182, -130, 24, leaf_mid), (-18, -164, -110, 22, leaf_hi),
        (-24, -204, -120, 22, leaf_hi), (-6, -182, -95, 24, leaf_hi), (12, -166, -72, 22, leaf_mid),
        (26, -184, -55, 24, leaf_mid), (44, -164, -32, 22, leaf_mid), (22, -206, -62, 21, leaf_hi),
        (0, -212, -90, 23, leaf_hi), (-38, -152, -168, 19, leaf_hi), (38, -152, -14, 19, leaf_mid),
        (-10, -152, -105, 19, leaf_mid), (14, -152, -75, 19, leaf_hi),
    ]
    for lx, ly, lang, llen, lcol in leaf_specs:
        a = math.radians(lang)
        tx = lx + math.cos(a) * llen
        ty = ly + math.sin(a) * llen
        px = -math.sin(a) * (llen * 0.42)
        py = math.cos(a) * (llen * 0.42)
        mx = (lx + tx) * 0.5
        my = (ly + ty) * 0.5
        parts.append(
            f'<path d="M{lx:.1f} {ly:.1f} Q{mx + px:.1f} {my + py:.1f} {tx:.1f} {ty:.1f} '
            f'Q{mx - px:.1f} {my - py:.1f} {lx:.1f} {ly:.1f} Z" fill="{lcol}" stroke="{ink}" stroke-width="1.6"/>'
        )
        parts.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{_mix(leaf_hi, cream, 0.35)}" stroke-width="1.1" opacity="0.75"/>')

    # Delicate purplish-crimson Tulsi Manjari flower spikes rising from the crown
    for mx0, my0, mx1, my1 in ((-24, -214, -32, -248), (0, -222, 0, -262), (24, -214, 32, -248)):
        parts.append(f'<line x1="{mx0}" y1="{my0}" x2="{mx1}" y2="{my1}" stroke="{manjari}" stroke-width="2.4"/>')
        for step in range(4):
            t = (step + 1) / 4.5
            bx = mx0 + (mx1 - mx0) * t
            by = my0 + (my1 - my0) * t
            parts.append(f'<circle cx="{bx - 3:.1f}" cy="{by:.1f}" r="2.6" fill="{manjari}" stroke="{ink}" stroke-width="0.9"/>')
            parts.append(f'<circle cx="{bx + 3:.1f}" cy="{by:.1f}" r="2.6" fill="{_tone("#b86b7a", m, "hi")}" stroke="{ink}" stroke-width="0.9"/>')

    parts.append(_crayon_hatch(rng, -40, -110, 20, -40, 7, INK_STONE, 0.20, 1.2, horizontal=True))
    return _wrap("sacred_tulsi_vrindavan", "".join(parts), x, y, scale, flip, mood, seed)


def peacock_torana_gate(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ornate arched royal palace gateway with symmetrical sculpted golden peacock finials (ornament-only metalwork)."""
    m = _get_mood(mood)
    rng = random.Random(seed * 233 + 25)
    ink = m["ink"]
    st_hi = _tone("#f2ddb0", m, "hi")
    st_mid = _tone("#d9ae76", m, "mid")
    st_sh = _tone("#966948", m, "sh")
    gold_hi = _tone("#f8d872", m, "hi")
    gold_mid = _tone("#d49a34", m, "mid")
    gold_sh = _tone("#946224", m, "sh")
    enamel_teal = _tone("#4c8682", m, "mid")
    enamel_lapis = _tone("#3c5686", m, "mid")
    crimson = _tone("#b83e36", m, "mid")

    g_st = _uid("ptg_st")
    g_au = _uid("ptg_au")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.5, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_au, [(0.0, gold_hi, 1.0), (0.5, gold_mid, 1.0), (1.0, gold_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Twin pillar base shadows
    parts.append(f'<ellipse cx="-96" cy="5" rx="34" ry="8" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')
    parts.append(f'<ellipse cx="96" cy="5" rx="34" ry="8" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')

    # Twin carved royal sandstone & gold-banded gateway piers
    for side in (-1, 1):
        px = side * 96
        parts.append(f'<rect x="{px - 24}" y="-20" width="48" height="20" rx="2.5" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
        parts.append(f'<rect x="{px - 17}" y="-146" width="34" height="126" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
        # 2.5D inner pier shadow bevel
        parts.append(f'<rect x="{px + (4 if side == -1 else -16)}" y="-144" width="12" height="122" fill="{st_sh}" opacity="0.32" stroke="none"/>')
        # Enamel & gold floral pillar cartouche
        parts.append(f'<rect x="{px - 11}" y="-118" width="22" height="70" rx="10" fill="{enamel_lapis}" opacity="0.78" stroke="{gold_hi}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{px}" cy="-83" r="6" fill="{gold_hi}" stroke="{ink}" stroke-width="1.4"/>')
        parts.append(f'<rect x="{px - 22}" y="-160" width="44" height="14" rx="2" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.4"/>')
        parts.append(f'<line x1="{px - 11}" y1="-142" x2="{px - 11}" y2="-24" stroke="{m["hi"]}" stroke-width="2.2" opacity="0.62"/>')

    # Sweeping multifoil cusped royal palace arch with 2.5D recessed inner soffit
    outer_arch = (
        "M-118 -160 C-118 -226 -64 -266 0 -272 C64 -266 118 -226 118 -160 "
        "L80 -160 C76 -180 64 -192 50 -196 C44 -212 28 -222 14 -222 "
        "C6 -234 -6 -234 -14 -222 C-28 -222 -44 -212 -50 -196 "
        "C-64 -192 -76 -180 -80 -160 Z"
    )
    parts.append(f'<path d="{outer_arch}" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.2"/>')
    # Inner golden trim & enamel jewels along the arch spandrel
    parts.append(
        f'<path d="M-100 -162 C-100 -216 -54 -250 0 -256 C54 -250 100 -216 100 -162" '
        f'fill="none" stroke="{gold_hi}" stroke-width="7.0" opacity="0.90"/>'
        f'<path d="M-100 -162 C-100 -216 -54 -250 0 -256 C54 -250 100 -216 100 -162" '
        f'fill="none" stroke="{ink}" stroke-width="1.8"/>'
    )
    for deg in (-64, -42, -20, 0, 20, 42, 64):
        rad = math.radians(deg)
        jx = math.sin(rad) * 86
        jy = -168 - math.cos(rad) * 82
        jcol = enamel_teal if deg % 40 == 0 else crimson
        parts.append(f'<circle cx="{jx:.1f}" cy="{jy:.1f}" r="4.5" fill="{jcol}" stroke="{ink}" stroke-width="1.3"/>')
        parts.append(f'<circle cx="{jx - 1:.1f}" cy="{jy - 1:.1f}" r="1.5" fill="{gold_hi}" stroke="none"/>')

    # Symmetrical sculpted GOLDEN PEACOCK FINIALS perched on left & right arch shoulders (ornament-only!)
    for side in (-1, 1):
        # Stylized ornamental golden fanned tail-plume scroll behind each finial
        for ang_deg, r_len in ((18, 44), (36, 48), (54, 46), (72, 40)):
            rad = math.radians(ang_deg)
            tx = side * (72 + math.cos(rad) * r_len)
            ty = -216 - math.sin(rad) * r_len
            parts.append(
                f'<path d="M{side * 72} -216 Q{side * (72 + math.cos(rad) * r_len * 0.55):.1f} '
                f'{-216 - math.sin(rad) * r_len * 0.65:.1f} {tx:.1f} {ty:.1f}" '
                f'fill="none" stroke="{gold_mid}" stroke-width="4.2"/>'
                f'<path d="M{side * 72} -216 Q{side * (72 + math.cos(rad) * r_len * 0.55):.1f} '
                f'{-216 - math.sin(rad) * r_len * 0.65:.1f} {tx:.1f} {ty:.1f}" '
                f'fill="none" stroke="{ink}" stroke-width="1.2"/>'
            )
            # Enamel gold-rimmed peacock "eye" ornament medallion at tip
            parts.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="6.2" ry="4.6" fill="{gold_hi}" stroke="{ink}" stroke-width="1.3"/>')
            parts.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="3.4" ry="2.5" fill="{enamel_teal}" stroke="none"/>')
            parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="1.4" fill="{enamel_lapis}" stroke="none"/>')

        # Sculpted golden ornamental peacock silhouette (bold S-curved neck, crest, perched body facing inward)
        parts.append(
            f'<path d="M{side * 92} -204 C{side * 70} -200 {side * 54} -212 {side * 48} -230 '
            f'C{side * 44} -248 {side * 52} -268 {side * 38} -273 '
            f'C{side * 29} -275 {side * 29} -262 {side * 38} -258 '
            f'C{side * 42} -244 {side * 34} -224 {side * 46} -210 '
            f'C{side * 58} -194 {side * 84} -192 {side * 100} -204 Z" '
            f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.5"/>'
        )
        # Sculpted wing scroll & enamel jewel eye on ornamental finial
        parts.append(f'<path d="M{side * 82} -204 Q{side * 66} -214 {side * 56} -206" fill="none" stroke="{ink}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{side * 38}" cy="-266" r="1.8" fill="{ink}" stroke="none"/>')
        # Beak pointing inward toward central kalasha + 3-bead royal crest crown
        parts.append(f'<polygon points="{side * 31},-270 {side * 22},-266 {side * 31},-263" fill="{gold_hi}" stroke="{ink}" stroke-width="1.3"/>')
        for cx_o, cy_o in ((40, -282), (46, -284), (52, -280)):
            parts.append(f'<line x1="{side * 42}" y1="-273" x2="{side * cx_o}" y2="{cy_o}" stroke="{ink}" stroke-width="1.3"/>')
            parts.append(f'<circle cx="{side * cx_o}" cy="{cy_o}" r="2.3" fill="{gold_hi}" stroke="{ink}" stroke-width="1.0"/>')

    # Central crowning Golden Lotus & Kalasha Crest
    parts.append(
        f'<path d="M-22 -268 C-20 -286 -8 -296 0 -306 C8 -296 20 -286 22 -268 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.6"/>'
    )
    parts.append(f'<circle cx="0" cy="-278" r="8" fill="{enamel_teal}" stroke="{ink}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="0" cy="-278" r="3.5" fill="{gold_hi}" stroke="none"/>')
    parts.append(_glint(0, -306, 7.2, PAPER_HI, 0.92))
    parts.append(_glint(-42, -266, 4.2, m["hi"], 0.80))
    parts.append(_glint(42, -266, 4.2, m["hi"], 0.80))

    parts.append(_crayon_hatch(rng, -110, -138, -82, -28, 5, INK_STONE, 0.20, 1.2, horizontal=False))
    parts.append(_crayon_hatch(rng, 82, -138, 110, -28, 5, INK_STONE, 0.20, 1.2, horizontal=False))
    return _wrap("peacock_torana_gate", "".join(parts), x, y, scale, flip, mood, seed)


def celestial_pushpaka_dock(x: float = 0, y: float = 0, scale: float = 1.0,
                            flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Cloud-ringed golden sky terrace (Pushpaka Vimana dock) with carved lotus balustrades & divine lamp posts."""
    m = _get_mood(mood)
    rng = random.Random(seed * 239 + 26)
    ink = m["ink"]
    gold_hi = _tone("#f9dc7a", m, "hi")
    gold_mid = _tone("#d89c36", m, "mid")
    gold_sh = _tone("#966228", m, "sh")
    marble_hi = _tone("#fbf2de", m, "hi")
    marble_mid = _tone("#ead8ba", m, "mid")
    lotus_pk = _tone("#e69298", m, "hi")
    cld_hi = _tone("#fff5e2", m, "hi")
    cld_mid = _tone("#f2dccb", m, "mid")
    cld_sh = _tone("#c6acc2", m, "sh")

    g_au = _uid("pdk_au")
    g_dk = _uid("pdk_dk")
    g_cl = _uid("pdk_cl")
    g_gl = _uid("pdk_gl")
    defs = (
        "<defs>"
        + _lin(g_au, [(0.0, gold_hi, 1.0), (0.5, gold_mid, 1.0), (1.0, gold_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_dk, [(0.0, marble_hi, 1.0), (0.6, marble_mid, 1.0), (1.0, _mix(marble_mid, gold_sh, 0.35), 1.0)], 0, 0, 1, 0)
        + _lin(g_cl, [(0.0, cld_hi, 0.98), (0.6, cld_mid, 0.96), (1.0, cld_sh, 0.94)], 0, 0, 0, 1)
        + _rad(g_gl, [(0.0, PAPER_HI, 0.85), (0.45, m["glow"], 0.42), (1.0, m["glow"], 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Back billowing celestial cloud bank behind the terrace
    parts.append(
        f'<path d="M-142 -66 C-150 -92 -120 -114 -92 -106 C-80 -132 -36 -144 0 -134 '
        f'C36 -146 82 -132 94 -106 C122 -112 150 -90 142 -64 Z" '
        f'fill="url(#{g_cl})" stroke="{_mix(ink, cld_sh, 0.38)}" stroke-width="2.2"/>'
    )

    # Underside golden lotus-calyx hull cradling the floating terrace
    parts.append(
        f'<path d="M-108 -56 C-96 -14 -48 12 0 18 C48 12 96 -14 108 -56 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.8"/>'
    )
    # Sculpted downward lotus petals on the hull
    for lx in (-74, -44, -14, 16, 46, 74):
        parts.append(
            f'<path d="M{lx - 15} -56 Q{lx} -14 {lx + 15} -56" fill="{_mix(gold_hi, gold_mid, 0.45)}" stroke="{ink}" stroke-width="1.6"/>'
        )
    # Hanging golden finial tip beneath hull
    parts.append(f'<path d="M-10 14 L0 32 L10 14 Z" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.0"/>')

    # Back-arc curved Lotus Balustrade railing (behind landing deck)
    parts.append(
        f'<path d="M-112 -74 C-92 -104 92 -104 112 -74 L112 -98 C92 -128 -92 -128 -112 -98 Z" '
        f'fill="url(#{g_au})" stroke="{ink}" stroke-width="2.6"/>'
    )
    # Carved lotus-petal balustrade panels along the curved back railing
    for bx in (-84, -56, -28, 0, 28, 56, 84):
        by_off = -104 - (1.0 - (bx / 110.0) ** 2) * 14
        parts.append(
            f'<path d="M{bx - 10} {by_off + 20:.1f} Q{bx} {by_off + 2:.1f} {bx + 10} {by_off + 20:.1f} Z" '
            f'fill="{lotus_pk}" stroke="{ink}" stroke-width="1.5"/>'
        )

    # 2.5D Perspective Sky-Terrace Landing Deck (inlaid marble & gold lotus mandala)
    parts.append(f'<ellipse cx="0" cy="-64" rx="118" ry="30" fill="url(#{g_au})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<ellipse cx="0" cy="-68" rx="108" ry="25" fill="url(#{g_dk})" stroke="{ink}" stroke-width="2.2"/>')
    # Concentric inlaid golden lotus mandala rings on the deck surface
    parts.append(f'<ellipse cx="0" cy="-68" rx="76" ry="17" fill="none" stroke="{gold_mid}" stroke-width="2.4"/>')
    parts.append(f'<ellipse cx="0" cy="-68" rx="44" ry="10" fill="{_mix(lotus_pk, marble_hi, 0.55)}" stroke="{gold_mid}" stroke-width="1.8"/>')
    for ang in range(0, 360, 45):
        ra = math.radians(ang)
        parts.append(
            f'<line x1="{math.cos(ra) * 44:.1f}" y1="{-68 + math.sin(ra) * 10:.1f}" '
            f'x2="{math.cos(ra) * 76:.1f}" y2="{-68 + math.sin(ra) * 17:.1f}" stroke="{gold_mid}" stroke-width="1.5"/>'
        )

    # Slender celestial golden lamp-posts with floating divine light orbs (4 posts)
    for lx, ly, lsc in ((-108, -76, 1.0), (-62, -104, 0.85), (62, -104, 0.85), (108, -76, 1.0)):
        ph = 44 * lsc
        parts.append(f'<rect x="{lx - 4 * lsc:.1f}" y="{ly - ph:.1f}" width="{8 * lsc:.1f}" height="{ph:.1f}" rx="2" fill="url(#{g_au})" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<path d="M{lx - 9 * lsc:.1f} {ly - ph:.1f} Q{lx} {ly - ph + 8 * lsc:.1f} {lx + 9 * lsc:.1f} {ly - ph:.1f} Z" fill="{lotus_pk}" stroke="{ink}" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{lx}" cy="{ly - ph - 9 * lsc:.1f}" r="{16 * lsc:.1f}" fill="url(#{g_gl})" stroke="none"/>')
        parts.append(f'<circle cx="{lx}" cy="{ly - ph - 9 * lsc:.1f}" r="{5.2 * lsc:.1f}" fill="{PAPER_HI}" stroke="{gold_mid}" stroke-width="1.5"/>')

    # Front-ring billowing Pahari clouds hugging the lower terrace edge
    parts.append(
        f'<path d="M-148 -32 C-152 -52 -128 -62 -106 -54 C-96 -72 -66 -70 -54 -52 '
        f'C-42 -58 -24 -52 -20 -40 C-42 -26 -126 -16 -148 -32 Z" '
        f'fill="url(#{g_cl})" stroke="{_mix(ink, cld_sh, 0.35)}" stroke-width="2.2"/>'
    )
    parts.append(
        f'<path d="M148 -32 C152 -52 128 -62 106 -54 C96 -72 66 -70 54 -52 '
        f'C42 -58 24 -52 20 -40 C42 -26 126 -16 148 -32 Z" '
        f'fill="url(#{g_cl})" stroke="{_mix(ink, cld_sh, 0.35)}" stroke-width="2.2"/>'
    )
    # Sunlit cloud rims & divine glints
    parts.append(f'<path d="M-132 -52 C-118 -64 -94 -64 -84 -54" fill="none" stroke="{PAPER_HI}" stroke-width="3.2" opacity="0.82"/>')
    parts.append(f'<path d="M84 -54 C94 -64 118 -64 132 -52" fill="none" stroke="{PAPER_HI}" stroke-width="3.2" opacity="0.82"/>')
    parts.append(_glint(0, -142, 7.0, PAPER_HI, 0.88))
    parts.append(_glint(-108, -130, 5.0, m["hi"], 0.82))
    parts.append(_glint(108, -130, 5.0, m["hi"], 0.82))

    return _wrap("celestial_pushpaka_dock", "".join(parts), x, y, scale, flip, mood, seed)


def burning_battle_chariot_wreck(x: float = 0, y: float = 0, scale: float = 1.0,
                                 flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Broken wooden war-chariot wheel, splintered axle & smoldering saffron embers for Kurukshetra/war scenes."""
    m = _get_mood(mood)
    rng = random.Random(seed * 241 + 27)
    ink = m["ink"]
    wood_hi = _tone("#b67a48", m, "hi")
    wood_mid = _tone("#864e32", m, "mid")
    wood_sh = _tone("#4f2d24", m, "sh")
    char_col = _tone("#38242a", m, "sh")
    iron_mid = _tone("#5c5262", m, "mid")
    brass_hi = _tone("#e6b656", m, "hi")
    crimson = _tone("#a6362e", m, "mid")
    ember_hi = _tone("#f8c852", m, "hi")
    ember_mid = _tone("#e66e28", m, "mid")
    smoke_col = _tone("#8a7478", m, "sh")

    g_wd = _uid("chw_wd")
    g_em = _uid("chw_em")
    g_sm = _uid("chw_sm")
    defs = (
        "<defs>"
        + _lin(g_wd, [(0.0, wood_hi, 1.0), (0.5, wood_mid, 1.0), (1.0, wood_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_em, [(0.0, ember_hi, 0.86), (0.45, ember_mid, 0.48), (1.0, ember_mid, 0.0)])
        + _lin(g_sm, [(0.0, smoke_col, 0.0), (0.45, smoke_col, 0.48), (1.0, char_col, 0.65)], 0, 0, 0, 1)
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Rising curling warm-slate battle smoke plumes behind wreckage
    parts.append(
        f'<path d="M-24 -68 C-54 -110 -12 -148 -38 -196 C-20 -174 8 -144 -6 -108 C8 -88 18 -72 4 -58 Z" '
        f'fill="url(#{g_sm})" stroke="none" opacity="0.72"/>'
    )
    parts.append(
        f'<path d="M36 -60 C68 -102 32 -142 58 -188 C74 -156 54 -118 70 -84 C62 -68 48 -56 36 -60 Z" '
        f'fill="url(#{g_sm})" stroke="none" opacity="0.62"/>'
    )

    # Scorched warm-ash ground mound & glowing ember bed
    parts.append(f'<ellipse cx="2" cy="4" rx="134" ry="22" fill="{char_col}" opacity="0.78" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(f'<ellipse cx="-8" cy="-4" rx="84" ry="22" fill="url(#{g_em})" stroke="none"/>')

    # Shattered tilted war-chariot side body & splintered crimson-gold panel (background 2.5D layer)
    parts.append(
        f'<polygon points="-112,-14 -88,-84 22,-106 38,-36 -18,-10" fill="url(#{g_wd})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Torn crimson-gold royal battle trim on chariot body
    parts.append(
        f'<polygon points="-92,-56 14,-78 20,-54 -84,-34" fill="{crimson}" stroke="{ink}" stroke-width="2.0"/>'
    )
    parts.append(f'<line x1="-88" y1="-50" x2="14" y2="-70" stroke="{brass_hi}" stroke-width="2.4"/>')
    # Jagged splintered wood top edge + charred burn patch
    parts.append(
        f'<path d="M-88 -84 L-72 -96 L-60 -82 L-42 -102 L-24 -86 L-4 -112 L10 -94 L22 -106" '
        f'fill="none" stroke="{ink}" stroke-width="2.6"/>'
    )
    parts.append(f'<ellipse cx="-20" cy="-64" rx="28" ry="16" fill="{char_col}" opacity="0.62" stroke="none"/>')

    # Snapped wooden axle beam jutting diagonally to the left
    parts.append(
        f'<polygon points="-124,-10 -42,-42 -36,-28 -116,4" fill="url(#{g_wd})" stroke="{ink}" stroke-width="2.6"/>'
    )
    # Broken arrow shafts embedded in the timber
    for ax0, ay0, ax1, ay1 in ((-76, -86, -104, -124), (-44, -90, -58, -132)):
        parts.append(f'<line x1="{ax0}" y1="{ay0}" x2="{ax1}" y2="{ay1}" stroke="{wood_hi}" stroke-width="2.6"/>')
        parts.append(f'<path d="M{ax1} {ay1} L{ax1 - 6} {ay1 + 8} L{ax1 + 4} {ay1 + 6} Z" fill="{crimson}" stroke="{ink}" stroke-width="1.1"/>')

    # Hero 2.5D BROKEN WAR-CHARIOT WHEEL leaning in foreground right!
    wx, wy, wr = 38.0, -48.0, 56.0
    # 2.5D wheel thickness depth rim (offset back-right)
    parts.append(
        f'<path d="M{wx + 8 - wr * 0.92:.1f} {wy + 20:.1f} A{wr} {wr} 0 1 1 {wx + 8 + wr * 0.85:.1f} {wy - 28:.1f}" '
        f'fill="none" stroke="{wood_sh}" stroke-width="13.0"/>'
    )
    # Intact main arc of heavy iron-shod wooden wheel rim (260° arc, broken gap at bottom-right!)
    rim_d = f"M{wx - wr * 0.90:.1f} {wy + 24:.1f} A{wr} {wr} 0 1 1 {wx + wr * 0.86:.1f} {wy - 26:.1f}"
    parts.append(f'<path d="{rim_d}" fill="none" stroke="{ink}" stroke-width="17.5"/>')
    parts.append(f'<path d="{rim_d}" fill="none" stroke="{iron_mid}" stroke-width="13.2"/>')
    parts.append(f'<path d="{rim_d}" fill="none" stroke="{wood_mid}" stroke-width="8.2"/>')
    parts.append(f'<path d="M{wx - wr * 0.88:.1f} {wy + 16:.1f} A{wr} {wr} 0 0 1 {wx + wr * 0.35:.1f} {wy - wr * 0.92:.1f}" fill="none" stroke="{wood_hi}" stroke-width="2.4" opacity="0.72"/>')

    # Spokes (8 intact spokes + 2 snapped splintered spokes into the gap)
    for sp_deg in range(0, 360, 36):
        ra = math.radians(sp_deg)
        is_snapped = sp_deg in (36, 72, 108)
        s_len = wr * (0.48 if is_snapped else 0.92)
        sx2 = wx + math.cos(ra) * s_len
        sy2 = wy + math.sin(ra) * s_len
        parts.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{sx2:.1f}" y2="{sy2:.1f}" stroke="{ink}" stroke-width="6.4"/>')
        parts.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{sx2:.1f}" y2="{sy2:.1f}" stroke="{wood_hi}" stroke-width="3.6"/>')

    # Heavy studded brass chariot wheel hub
    parts.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="15" fill="{brass_hi}" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="7" fill="{iron_mid}" stroke="{ink}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="{wx - 2:.1f}" cy="{wy - 2:.1f}" r="2.2" fill="{PAPER_HI}" stroke="none"/>')

    # Detached broken rim arc lying in the ash at bottom-right
    parts.append(
        f'<path d="M64 4 Q94 6 112 -14" fill="none" stroke="{wood_mid}" stroke-width="9.0"/>'
        f'<path d="M64 4 Q94 6 112 -14" fill="none" stroke="{ink}" stroke-width="2.2"/>'
    )

    # Smoldering saffron embers, active tongues of flame & floating sparks!
    for fx, fy, fsc, ftilt in ((-56, -42, 1.15, -0.45), (-28, -22, 1.35, -0.20), (-2, -14, 1.18, 0.30), (22, -8, 0.85, 0.42)):
        parts.append(_diya_flame(fx, fy, fsc, m, tilt=ftilt))
    # Glowing coal chunks on ground
    for cx_e, cy_e, rx_e in ((-56, -2, 8), (-28, 4, 10), (-4, 6, 9), (24, 2, 7), (-74, -4, 6)):
        parts.append(f'<ellipse cx="{cx_e}" cy="{cy_e}" rx="{rx_e}" ry="{rx_e * 0.52:.1f}" fill="{ember_mid}" stroke="{ink}" stroke-width="1.3"/>')
        parts.append(f'<ellipse cx="{cx_e - 1}" cy="{cy_e - 1}" rx="{rx_e * 0.45:.1f}" ry="{rx_e * 0.24:.1f}" fill="{ember_hi}" stroke="none"/>')
    # Rising saffron ember sparks
    for _ in range(14):
        sx_e = rng.uniform(-76, 86)
        sy_e = rng.uniform(-172, -32)
        sr_e = rng.uniform(1.6, 3.4)
        parts.append(f'<circle cx="{sx_e:.1f}" cy="{sy_e:.1f}" r="{sr_e:.1f}" fill="{ember_hi}" opacity="{rng.uniform(0.65, 0.96):.2f}" stroke="none"/>')

    parts.append(_crayon_hatch(rng, -80, -76, 8, -28, 6, INK_WARM, 0.24, 1.2, horizontal=True))
    return _wrap("burning_battle_chariot_wreck", "".join(parts), x, y, scale, flip, mood, seed)


def golden_kalasha_urn(x: float = 0, y: float = 0, scale: float = 1.0,
                       flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Auspicious hammered brass/gold Purna-Kalasha urn with mango leaves & coconut on a sculpted lotus base."""
    m = _get_mood(mood)
    rng = random.Random(seed * 251 + 28)
    ink = m["ink"]
    gold_hi = _tone("#fae082", m, "hi")
    gold_mid = _tone("#dca038", m, "mid")
    gold_sh = _tone("#965e24", m, "sh")
    lotus_hi = _tone("#f4b6be", m, "hi")
    lotus_mid = _tone("#db7888", m, "mid")
    lotus_sh = _tone("#a64c62", m, "sh")
    leaf_hi = _tone("#7eb052", m, "hi")
    leaf_mid = _tone("#4b803c", m, "mid")
    leaf_dk = _tone("#335c32", m, "sh")
    coco_hi = _tone("#a67048", m, "hi")
    coco_mid = _tone("#7a4a2e", m, "mid")
    coco_sh = _tone("#4c2c20", m, "sh")
    vermil = _tone("#c8382c", m, "mid")

    g_pot = _uid("kal_pt")
    g_coc = _uid("kal_cc")
    g_glw = _uid("kal_gl")
    defs = (
        "<defs>"
        + _lin(g_pot, [(0.0, gold_hi, 1.0), (0.28, PAPER_HI, 1.0), (0.48, gold_mid, 1.0), (0.85, gold_sh, 1.0), (1.0, _mix(gold_sh, ink, 0.30), 1.0)], 0, 0, 1, 0)
        + _lin(g_coc, [(0.0, coco_hi, 1.0), (0.52, coco_mid, 1.0), (1.0, coco_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_glw, [(0.0, m["glow"], 0.36), (0.58, m["hi"], 0.14), (1.0, m["glow"], 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Warm auspicious halo & ground shadow
    parts.append(f'<circle cx="0" cy="-124" r="88" fill="url(#{g_glw})" stroke="none"/>')
    parts.append(f'<ellipse cx="4" cy="5" rx="74" ry="12" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Sculpted brass platter & blooming pink lotus pedestal base
    parts.append(f'<ellipse cx="0" cy="-6" rx="68" ry="14" fill="url(#{g_pot})" stroke="{ink}" stroke-width="2.6"/>')
    # Back lotus petals
    for ang_x in (-52, -26, 0, 26, 52):
        parts.append(
            f'<path d="M{ang_x - 16} -12 Q{ang_x} -38 {ang_x + 16} -12 Z" fill="{lotus_sh}" stroke="{ink}" stroke-width="1.8"/>'
        )
    # Front overlapping lotus petals
    for ang_x, col_p in ((-40, lotus_mid), (-14, lotus_hi), (14, lotus_hi), (40, lotus_mid)):
        parts.append(
            f'<path d="M{ang_x - 18} -8 Q{ang_x} -34 {ang_x + 18} -8 Q{ang_x} 2 {ang_x - 18} -8 Z" '
            f'fill="{col_p}" stroke="{ink}" stroke-width="2.0"/>'
        )

    # Fan of 5 glossy green Mango Leaves emerging from the pot mouth (drawn behind coconut & lip)
    mango_specs = [
        (-56, -162, -148, 54, leaf_dk),
        (-34, -172, -124, 58, leaf_mid),
        (0, -178, -90, 62, leaf_hi),
        (34, -172, -56, 58, leaf_mid),
        (56, -162, -32, 54, leaf_dk),
    ]
    for mx0, my0, mang, mlen, mcol in mango_specs:
        a = math.radians(mang)
        bx0 = mx0 * 0.42
        by0 = -148.0
        tx = bx0 + math.cos(a) * mlen
        ty = by0 + math.sin(a) * mlen
        px = -math.sin(a) * 14.0
        py = math.cos(a) * 14.0
        midx = (bx0 + tx) * 0.52
        midy = (by0 + ty) * 0.52
        parts.append(
            f'<path d="M{bx0:.1f} {by0:.1f} Q{midx + px:.1f} {midy + py:.1f} {tx:.1f} {ty:.1f} '
            f'Q{midx - px:.1f} {midy - py:.1f} {bx0:.1f} {by0:.1f} Z" fill="{mcol}" stroke="{ink}" stroke-width="2.2"/>'
        )
        parts.append(f'<line x1="{bx0:.1f}" y1="{by0:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{leaf_hi}" stroke-width="1.5" opacity="0.82"/>')

    # Husked brown sacred Coconut nestled in center of mango leaves
    parts.append(
        f'<path d="M-26 -152 C-30 -184 -16 -214 0 -220 C16 -214 30 -184 26 -152 Z" '
        f'fill="url(#{g_coc})" stroke="{ink}" stroke-width="2.8"/>'
    )
    # Coconut fibrous ridges & crimson kumkum tilak
    parts.append(f'<path d="M-12 -158 C-14 -182 -8 -204 -2 -214" fill="none" stroke="{coco_hi}" stroke-width="2.6" opacity="0.65"/>')
    parts.append(f'<path d="M8 -158 C12 -182 8 -202 2 -214" fill="none" stroke="{coco_sh}" stroke-width="1.8" opacity="0.55"/>')
    # Sacred kumkum tilak on coconut
    parts.append(f'<ellipse cx="0" cy="-182" rx="4.2" ry="8.5" fill="{vermil}" stroke="{ink}" stroke-width="1.1"/>')
    parts.append(f'<circle cx="0" cy="-185" r="1.6" fill="{gold_hi}" stroke="none"/>')

    # Main bulbous 2.5D Hammered Gold Purna-Kalasha pot body
    parts.append(
        f'<path d="M-34 -148 C-40 -140 -34 -132 -28 -126 C-56 -112 -64 -76 -54 -44 '
        f'C-46 -22 -26 -12 0 -12 C26 -12 46 -22 54 -44 C64 -76 56 -112 28 -126 '
        f'C34 -132 40 -140 34 -148 Z" fill="url(#{g_pot})" stroke="{ink}" stroke-width="3.2"/>'
    )
    # Flared gold mouth rim lip
    parts.append(f'<ellipse cx="0" cy="-148" rx="38" ry="8" fill="{gold_hi}" stroke="{ink}" stroke-width="2.4"/>')
    # Red sacred Mauli thread wrapped around the pot neck
    parts.append(f'<path d="M-29 -128 Q0 -120 29 -128" fill="none" stroke="{vermil}" stroke-width="5.2"/>')
    parts.append(f'<path d="M-29 -128 Q0 -120 29 -128" fill="none" stroke="{gold_hi}" stroke-width="1.6" stroke-dasharray="4,4"/>')
    parts.append(f'<path d="M22 -125 Q34 -112 30 -96" fill="none" stroke="{vermil}" stroke-width="2.6"/>')

    # Chased horizontal gold band & auspicious vermilion sacred diamond-lotus emblem on belly
    parts.append(f'<path d="M-56 -72 Q0 -58 56 -72" fill="none" stroke="{gold_sh}" stroke-width="2.2" opacity="0.72"/>')
    parts.append(f'<path d="M-54 -84 Q0 -70 54 -84" fill="none" stroke="{gold_hi}" stroke-width="2.0" opacity="0.72"/>')
    # Auspicious vermilion central sacred diamond & 4 dots
    parts.append(f'<path d="M0 -98 L14 -78 L0 -58 L-14 -78 Z" fill="none" stroke="{vermil}" stroke-width="3.2"/>')
    parts.append(f'<circle cx="0" cy="-78" r="4.2" fill="{vermil}" stroke="none"/>')
    for dx, dy in ((-22, -78), (22, -78), (0, -106), (0, -50)):
        parts.append(f'<circle cx="{dx}" cy="{dy}" r="2.6" fill="{vermil}" stroke="none"/>')

    # Crisp specular highlight & golden glints
    parts.append(f'<path d="M-34 -106 C-44 -82 -42 -52 -28 -30" fill="none" stroke="{PAPER_HI}" stroke-width="5.2" opacity="0.68"/>')
    parts.append(_glint(-26, -104, 6.5, PAPER_HI, 0.90))
    parts.append(_glint(0, -226, 6.0, m["hi"], 0.86))

    parts.append(_crayon_hatch(rng, 10, -102, 42, -36, 6, INK_WARM, 0.18, 1.2, horizontal=False))
    return _wrap("golden_kalasha_urn", "".join(parts), x, y, scale, flip, mood, seed)


def stone_nandi_mandapa(x: float = 0, y: float = 0, scale: float = 1.0,
                        flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Pillared South/Central Indian stone temple courtyard pavilion canopy (Nandi Mandapa) with recessed lotus altar."""
    m = _get_mood(mood)
    rng = random.Random(seed * 257 + 29)
    ink = m["ink"]
    st_hi = _tone("#e6d4b8", m, "hi")
    st_mid = _tone("#c2a888", m, "mid")
    st_sh = _tone("#7e6658", m, "sh")
    back_st = _mix(st_sh, m["sh"], 0.36)
    inner_dk = _tone("#4c3c4c", m, "sh")
    gold_hi = _tone("#f2cc68", m, "hi")

    g_st = _uid("nmd_st")
    g_rf = _uid("nmd_rf")
    g_gl = _uid("nmd_gl")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.5, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_rf, [(0.0, _tone("#dcc49e", m, "hi"), 1.0), (0.55, _tone("#b49472", m, "mid"), 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_gl, [(0.0, m["glow"], 0.45), (0.65, m["flame"], 0.14), (1.0, inner_dk, 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    parts.append(f'<ellipse cx="5" cy="5" rx="126" ry="14" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Shaded interior recessed back-space + warm sanctuary glow
    parts.append(f'<rect x="-78" y="-142" width="156" height="106" fill="{inner_dk}" opacity="0.32" stroke="none"/>')
    parts.append(f'<circle cx="0" cy="-94" r="56" fill="url(#{g_gl})" stroke="none"/>')

    # Back pair of stone pillars (recessed & darker for strong 2.5D depth)
    for bx in (-58, 58):
        parts.append(f'<rect x="{bx - 9}" y="-142" width="18" height="106" fill="{back_st}" stroke="{ink}" stroke-width="2.0"/>')
        parts.append(f'<path d="M{bx - 18} -142 L{bx + 18} -142 L{bx + 10} -132 L{bx - 10} -132 Z" fill="{back_st}" stroke="{ink}" stroke-width="1.6"/>')

    # Raised central carved stone lotus altar pedestal inside the pavilion (ready for Nandi or shrine idol)
    parts.append(f'<rect x="-44" y="-56" width="88" height="22" rx="2.5" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.4"/>')
    parts.append(f'<path d="M-38 -56 Q0 -66 38 -56 Z" fill="{st_hi}" stroke="{ink}" stroke-width="1.8"/>')
    for lx in (-28, -14, 0, 14, 28):
        parts.append(f'<path d="M{lx - 6} -36 Q{lx} -48 {lx + 6} -36" fill="{st_hi}" stroke="{ink}" stroke-width="1.3"/>')

    # Stepped carved granite plinth with flanking curved elephant-trunk balustrades (Yali/Surul steps)
    parts.append(f'<rect x="-114" y="-16" width="228" height="16" rx="3" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<rect x="-100" y="-36" width="200" height="20" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(f'<line x1="-96" y1="-32" x2="64" y2="-32" stroke="{m["hi"]}" stroke-width="2.0" opacity="0.65"/>')
    # Central entrance steps + flanking stone scroll balustrades
    parts.append(f'<rect x="-32" y="-12" width="64" height="12" rx="1.5" fill="{st_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<rect x="-26" y="-24" width="52" height="12" rx="1.5" fill="{st_mid}" stroke="{ink}" stroke-width="1.8"/>')
    for side in (-1, 1):
        parts.append(
            f'<path d="M{side * 28} -24 C{side * 42} -24 {side * 46} -12 {side * 40} -4 C{side * 34} 2 {side * 28} -4 {side * 32} -10" '
            f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.2"/>'
        )

    # Heavy front carved stone Dravidian pillars with flared Pushpa-potika lotus-bud brackets
    for fx in (-84, 84):
        # Square carved base block
        parts.append(f'<rect x="{fx - 15}" y="-54" width="30" height="18" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.4"/>')
        # Octagonal-fluted stone shaft
        parts.append(f'<rect x="{fx - 11}" y="-142" width="22" height="88" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.6"/>')
        parts.append(f'<line x1="{fx - 5}" y1="-138" x2="{fx - 5}" y2="-56" stroke="{m["hi"]}" stroke-width="2.6" opacity="0.65"/>')
        parts.append(f'<line x1="{fx + 5}" y1="-138" x2="{fx + 5}" y2="-56" stroke="{st_sh}" stroke-width="2.2" opacity="0.55"/>')
        # Carved Pushpa-potika overhanging double-scroll corbel bracket
        parts.append(
            f'<path d="M{fx - 28} -154 L{fx + 28} -154 L{fx + 20} -140 L{fx - 20} -140 Z" '
            f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.4"/>'
        )
        parts.append(f'<circle cx="{fx - 22}" cy="-146" r="4" fill="{st_hi}" stroke="{ink}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{fx + 22}" cy="-146" r="4" fill="{st_hi}" stroke="{ink}" stroke-width="1.4"/>')

    # Delicate hanging brass sanctuary bell suspended from pavilion ceiling center
    parts.append(f'<line x1="0" y1="-152" x2="0" y2="-130" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<path d="M-9 -116 C-8 -126 -4 -130 0 -131 C4 -130 8 -126 9 -116 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="0" cy="-114" r="2.4" fill="{gold_hi}" stroke="{ink}" stroke-width="1.1"/>')

    # Heavy stone architrave beam + steeply curved South Indian Kapota overhanging eaves
    parts.append(f'<rect x="-106" y="-164" width="212" height="12" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>')
    parts.append(
        f'<path d="M-126 -156 C-118 -170 -106 -178 -96 -180 L96 -180 C106 -178 118 -170 126 -156 Z" '
        f'fill="url(#{g_rf})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Carved horseshoe Kudu dormer reliefs along the curved eaves
    for kx in (-76, -38, 0, 38, 76):
        parts.append(f'<path d="M{kx - 8} -159 Q{kx} -175 {kx + 8} -159" fill="none" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{kx}" cy="-165" r="2.2" fill="{gold_hi}" stroke="none"/>')

    # Tiered Dravida cupola domelet (Griva + Shikhara dome + Golden Stupi finial)
    parts.append(f'<rect x="-72" y="-198" width="144" height="18" rx="2" fill="url(#{g_rf})" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(
        f'<path d="M-64 -198 C-62 -236 -28 -256 0 -260 C28 -256 62 -236 64 -198 Z" '
        f'fill="url(#{g_rf})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Central carved Kudu arch on dome face + ribs
    parts.append(f'<path d="M-16 -198 Q0 -238 16 -198 Z" fill="{st_hi}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<path d="M-44 -202 C-42 -226 -22 -246 -8 -252" fill="none" stroke="{m["hi"]}" stroke-width="2.8" opacity="0.65"/>')
    # Corner Nandi-corner mini stupis + main golden kalasha finial
    for sx in (-86, 86):
        parts.append(f'<path d="M{sx - 6} -180 Q{sx} -194 {sx + 6} -180 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.6"/>')
    parts.append(
        f'<path d="M-10 -260 C-12 -272 -5 -280 0 -288 C5 -280 12 -272 10 -260 Z" '
        f'fill="{gold_hi}" stroke="{ink}" stroke-width="2.2"/>'
    )
    parts.append(_glint(0, -290, 6.2, PAPER_HI, 0.90))

    parts.append(_crayon_hatch(rng, -88, -32, 68, -20, 7, INK_STONE, 0.22, 1.2, horizontal=True))
    return _wrap("stone_nandi_mandapa", "".join(parts), x, y, scale, flip, mood, seed)


def waterfall_mountain_cascade(x: float = 0, y: float = 0, scale: float = 1.0,
                               flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Layered 2.5D cliffside sacred mountain waterfall with mossy ochre ledges, tumbling ribbons & sunlit mist foam."""
    m = _get_mood(mood)
    rng = random.Random(seed * 263 + 30)
    ink = m["ink"]
    rk_hi = _tone("#d8a678", m, "hi")
    rk_mid = _tone("#a67252", m, "mid")
    rk_sh = _tone("#684846", m, "sh")
    rk_deep = _tone("#4a3642", m, "sh")
    moss_hi = _tone("#86b058", m, "hi")
    moss_mid = _tone("#4c7c46", m, "mid")
    w_hi = m["water_hi"]
    w_mid = m["water_mid"]
    w_deep = m["water_deep"]
    foam_hi = _tone("#fff4df", m, "hi")

    g_rkl = _uid("wfl_rl")
    g_rkr = _uid("wfl_rr")
    g_wat = _uid("wfl_wt")
    g_mst = _uid("wfl_ms")
    defs = (
        "<defs>"
        + _lin(g_rkl, [(0.0, rk_hi, 1.0), (0.55, rk_mid, 1.0), (1.0, rk_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_rkr, [(0.0, rk_mid, 1.0), (0.48, rk_sh, 1.0), (1.0, rk_deep, 1.0)], 0, 0, 1, 0)
        + _lin(g_wat, [(0.0, foam_hi, 0.96), (0.35, w_hi, 0.94), (0.78, w_mid, 0.96), (1.0, w_deep, 0.98)], 0, 0, 0, 1)
        + _rad(g_mst, [(0.0, foam_hi, 0.90), (0.52, w_hi, 0.45), (1.0, w_hi, 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]

    # Distant upper mountain peak ridge behind the falls
    parts.append(
        f'<path d="M-136 -180 L-84 -248 L-24 -216 L36 -254 L104 -208 L138 -174 L138 -140 L-136 -140 Z" '
        f'fill="{_mix(rk_mid, m["sh"], 0.25)}" stroke="{ink}" stroke-width="2.4"/>'
    )

    # Shaded back cliff gorge wall behind the cascading water
    parts.append(f'<rect x="-66" y="-212" width="132" height="196" fill="{rk_deep}" stroke="none"/>')

    # Left stepped 2.5D sandstone/ochre cliffside mass (sunlit faces)
    parts.append(
        f'<path d="M-144 -6 L-138 -118 L-122 -136 L-114 -206 L-54 -214 L-44 -154 L-62 -128 '
        f'L-50 -86 L-64 -44 L-52 -6 Z" fill="url(#{g_rkl})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Right stepped 2.5D cliffside mass (shaded granite/terracotta facets)
    parts.append(
        f'<path d="M144 -6 L136 -112 L118 -134 L108 -204 L48 -210 L42 -148 L58 -122 '
        f'L46 -78 L62 -40 L52 -6 Z" fill="url(#{g_rkr})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Stratified rock-ledge fracture lines & sunlit ledge tops
    for lx1, ly1, lx2, ly2 in ((-132, -134, -58, -128), (-136, -82, -56, -86), (56, -124, 128, -132), (52, -74, 134, -80)):
        parts.append(f'<line x1="{lx1}" y1="{ly1}" x2="{lx2}" y2="{ly2}" stroke="{ink}" stroke-width="2.0" opacity="0.65"/>')
        parts.append(f'<line x1="{lx1 + 4}" y1="{ly1 - 3}" x2="{lx2 - 4}" y2="{ly2 - 3}" stroke="{m["hi"]}" stroke-width="2.2" opacity="0.52"/>')

    # Lush cliff-ledge moss & sacred mountain greenery tufts
    for gx, gy, rx_g, ry_g in ((-92, -210, 26, 12), (82, -206, 26, 12), (-98, -132, 22, 10), (96, -130, 22, 10), (-104, -76, 18, 9)):
        parts.append(f'<ellipse cx="{gx}" cy="{gy}" rx="{rx_g}" ry="{ry_g}" fill="{moss_mid}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(f'<ellipse cx="{gx - 4}" cy="{gy - 3}" rx="{rx_g * 0.62:.1f}" ry="{ry_g * 0.55:.1f}" fill="{moss_hi}" stroke="none"/>')

    # Upper cascade waterfall sheet (cresting over lip into mid-cliff splash ledge)
    parts.append(
        f'<path d="M-46 -210 C-20 -216 20 -216 44 -208 L40 -126 C18 -120 -18 -120 -42 -126 Z" '
        f'fill="url(#{g_wat})" stroke="{ink}" stroke-width="2.4"/>'
    )
    # Mid-cliff projecting wet boulder shelf splitting the cascade!
    parts.append(
        f'<path d="M-34 -126 Q0 -138 30 -124 Q24 -110 -28 -112 Z" fill="{rk_mid}" stroke="{ink}" stroke-width="2.2"/>'
    )
    parts.append(f'<path d="M-38 -126 Q0 -116 36 -124" fill="none" stroke="{foam_hi}" stroke-width="6.5" opacity="0.88"/>')

    # Lower twin/broad cascading water sheets plunging into the basin
    parts.append(
        f'<path d="M-46 -122 C-20 -116 20 -116 44 -122 L54 -18 C20 -10 -20 -10 -54 -18 Z" '
        f'fill="url(#{g_wat})" stroke="{ink}" stroke-width="2.4"/>'
    )
    # Vertical rushing sunlit water streaks & white-ivory foam ribbons
    for wx in (-32, -18, -4, 10, 24, 34):
        parts.append(
            f'<line x1="{wx}" y1="-204" x2="{wx * 1.05:.1f}" y2="-130" stroke="{foam_hi}" '
            f'stroke-width="{2.6 if abs(wx) < 20 else 1.8}" opacity="0.72"/>'
        )
        parts.append(
            f'<line x1="{wx * 1.08:.1f}" y1="-116" x2="{wx * 1.24:.1f}" y2="-24" stroke="{foam_hi}" '
            f'stroke-width="{3.0 if abs(wx) < 22 else 2.0}" opacity="0.78"/>'
        )

    # Plunge pool at base with concentric sunlit ripples
    parts.append(f'<ellipse cx="0" cy="-2" rx="134" ry="24" fill="{w_mid}" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<ellipse cx="0" cy="-4" rx="104" ry="16" fill="{w_hi}" opacity="0.45" stroke="none"/>')
    for rx_r, ry_r in ((84, 12), (56, 8)):
        parts.append(f'<ellipse cx="0" cy="-4" rx="{rx_r}" ry="{ry_r}" fill="none" stroke="{foam_hi}" stroke-width="2.0" opacity="0.76"/>')

    # Billowing warm sunlit mist foam cloud (unified organic Pahari mist silhouette!)
    parts.append(f'<ellipse cx="0" cy="-22" rx="92" ry="34" fill="url(#{g_mst})" stroke="none"/>')
    parts.append(
        f'<path d="M-64 -10 C-74 -20 -62 -36 -44 -34 C-38 -48 -14 -52 0 -42 '
        f'C16 -54 40 -48 46 -32 C64 -34 74 -18 64 -10 '
        f'C48 0 -48 0 -64 -10 Z" fill="{foam_hi}" opacity="0.90" stroke="{_mix(ink, w_mid, 0.50)}" stroke-width="1.6"/>'
    )
    parts.append(
        f'<path d="M-42 -22 C-34 -34 -16 -36 -8 -26 M10 -28 C18 -38 36 -36 44 -22" '
        f'fill="none" stroke="{w_hi}" stroke-width="2.0" opacity="0.70"/>'
    )
    # Sunlit spray droplets
    for _ in range(10):
        dx = rng.uniform(-62, 62)
        dy = rng.uniform(-54, -26)
        parts.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{rng.uniform(1.6, 3.0):.1f}" fill="{foam_hi}" opacity="0.88" stroke="none"/>')

    parts.append(_crayon_hatch(rng, -124, -110, -68, -28, 7, INK_STONE, 0.24, 1.3, horizontal=False))
    parts.append(_crayon_hatch(rng, 68, -110, 122, -28, 7, INK_STONE, 0.24, 1.3, horizontal=False))
    return _wrap("waterfall_mountain_cascade", "".join(parts), x, y, scale, flip, mood, seed)


def sacred_pipal_tree(x: float = 0, y: float = 0, scale: float = 1.0,
                      flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Sacred Bodhi/Pipal tree (Ficus religiosa) with heart-shaped drip-tip leaves, gnarled roots & red Mauli thread wrap."""
    m = _get_mood(mood)
    rng = random.Random(seed * 269 + 31)
    ink = m["ink"]
    bark_hi = _tone("#c4a88e", m, "hi")
    bark_mid = _tone("#947662", m, "mid")
    bark_sh = _tone("#5c443e", m, "sh")
    plinth_hi = _tone("#e6cc9e", m, "hi")
    plinth_mid = _tone("#c49a6c", m, "mid")
    leaf_dk = _tone("#2f5836", m, "sh")
    leaf_mid = _tone("#4b8042", m, "mid")
    leaf_hi = _tone("#88b654", m, "hi")
    leaf_gold = _tone("#c8c456", m, "hi")
    mauli_red = _tone("#cc382e", m, "mid")
    mauli_yel = _tone("#f2c44c", m, "hi")

    g_bk = _uid("pip_bk")
    g_pl = _uid("pip_pl")
    defs = (
        "<defs>"
        + _lin(g_bk, [(0.0, bark_hi, 1.0), (0.48, bark_mid, 1.0), (1.0, bark_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_pl, [(0.0, plinth_hi, 1.0), (0.55, plinth_mid, 1.0), (1.0, bark_sh, 1.0)], 0, 0, 1, 0)
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Ground shadow & low circular temple-courtyard stone Chabutra platform
    parts.append(f'<ellipse cx="4" cy="8" rx="108" ry="15" fill="{m["sh"]}" opacity="0.30" stroke="none"/>')
    parts.append(f'<ellipse cx="0" cy="-2" rx="88" ry="16" fill="url(#{g_pl})" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<ellipse cx="0" cy="-8" rx="82" ry="13" fill="{plinth_hi}" stroke="{ink}" stroke-width="2.0"/>')

    # Back-layer deep olive canopy silhouette
    for cx_c, cy_c, rx_c, ry_c in ((-72, -166, 52, 42), (72, -164, 52, 42), (-32, -214, 58, 44), (36, -212, 56, 44), (0, -234, 54, 38)):
        parts.append(f'<ellipse cx="{cx_c}" cy="{cy_c}" rx="{rx_c}" ry="{ry_c}" fill="{leaf_dk}" stroke="{ink}" stroke-width="2.4"/>')

    # Gnarled Pipal trunk & sprawling buttress roots gripping the stone platform
    parts.append(
        f'<path d="M-64 -6 C-44 -14 -30 -32 -26 -64 L-24 -138 C-46 -156 -66 -170 -84 -184 '
        f'L-72 -192 C-50 -176 -30 -164 -16 -154 L-10 -196 L8 -196 L14 -152 '
        f'C32 -166 52 -178 74 -190 L84 -180 C62 -166 42 -152 24 -136 L26 -62 '
        f'C30 -30 46 -14 66 -6 C42 0 24 -8 12 -14 C4 -4 -6 -4 -14 -14 C-26 -8 -44 0 -64 -6 Z" '
        f'fill="url(#{g_bk})" stroke="{ink}" stroke-width="3.0"/>'
    )
    # Bark flute & root highlight lines
    parts.append(f'<path d="M-16 -136 C-16 -94 -18 -52 -36 -18" fill="none" stroke="{m["hi"]}" stroke-width="3.0" opacity="0.58"/>')
    parts.append(f'<path d="M4 -128 C6 -88 12 -46 34 -16" fill="none" stroke="{bark_sh}" stroke-width="2.2" opacity="0.62"/>')

    # Sacred red & yellow Mauli / Kalava thread wrapped multiple times around the lower trunk!
    for wy in (-74, -66, -58, -50):
        parts.append(f'<path d="M-26 {wy} Q0 {wy + 7} 26 {wy}" fill="none" stroke="{mauli_red}" stroke-width="4.4"/>')
        parts.append(f'<path d="M-25 {wy + 1} Q0 {wy + 8} 25 {wy + 1}" fill="none" stroke="{mauli_yel}" stroke-width="1.4" stroke-dasharray="5,5"/>')
    # Tied knot & fluttering sacred thread ends on right side of trunk
    parts.append(f'<circle cx="23" cy="-58" r="4.5" fill="{mauli_red}" stroke="{ink}" stroke-width="1.3"/>')
    parts.append(f'<path d="M25 -56 Q38 -46 34 -30" fill="none" stroke="{mauli_red}" stroke-width="2.8"/>')
    parts.append(f'<path d="M24 -54 Q32 -40 26 -26" fill="none" stroke="{mauli_yel}" stroke-width="2.0"/>')
    # Small devotional clay diya on the stone platform
    parts.append(f'<path d="M-54 -8 Q-44 0 -34 -8 L-37 -12 L-51 -12 Z" fill="{_tone("#c86844", m, "mid")}" stroke="{ink}" stroke-width="1.5"/>')
    parts.append(_diya_flame(-44, -12, 0.62, m, tilt=0.15))

    # Mid-layer lush emerald canopy lobes
    for cx_m, cy_m, rx_m, ry_m in ((-64, -182, 44, 34), (64, -180, 44, 34), (-22, -216, 48, 36), (26, -214, 46, 36), (0, -176, 46, 30)):
        parts.append(f'<ellipse cx="{cx_m}" cy="{cy_m}" rx="{rx_m}" ry="{ry_m}" fill="{leaf_mid}" stroke="{ink}" stroke-width="2.0"/>')

    # Sunlit upper-left crown highlights
    for cx_h, cy_h, rx_h, ry_h in ((-54, -196, 28, 20), (-18, -230, 34, 22), (24, -226, 28, 18), (-10, -188, 26, 16)):
        parts.append(f'<ellipse cx="{cx_h}" cy="{cy_h}" rx="{rx_h}" ry="{ry_h}" fill="{leaf_hi}" opacity="0.88" stroke="none"/>')

    # Signature HEART-SHAPED PIPAL LEAVES with long slender drip-tips accenting the crown & edges!
    def _pipal_heart_leaf(lx: float, ly: float, ang_deg: float, sc: float, col: str) -> str:
        # Heart leaf pointing downward along local +Y, rotated by ang_deg
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)

        def rot(px: float, py: float) -> Tuple[float, float]:
            return lx + (px * ca - py * sa) * sc, ly + (px * sa + py * ca) * sc

        p0 = rot(0, -6)
        c1, c2, p1 = rot(-11, -13), rot(-15, 2), rot(0, 18)
        c3, c4 = rot(15, 2), rot(11, -13)
        tip = rot(0, 24)
        return (
            f'<path d="M{p0[0]:.1f} {p0[1]:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p1[0]:.1f} {p1[1]:.1f} '
            f'L{tip[0]:.1f} {tip[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} '
            f'C{c3[0]:.1f} {c3[1]:.1f} {c4[0]:.1f} {c4[1]:.1f} {p0[0]:.1f} {p0[1]:.1f} Z" '
            f'fill="{col}" stroke="{ink}" stroke-width="1.4"/>'
            f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" '
            f'stroke="{_mix(col, PAPER_HI, 0.45)}" stroke-width="1.0" opacity="0.72"/>'
        )

    heart_specs = [
        (-96, -162, 22, 0.95, leaf_hi), (-78, -206, 38, 0.90, leaf_gold), (-40, -242, 16, 1.0, leaf_hi),
        (2, -256, -4, 1.05, leaf_gold), (46, -240, -22, 0.95, leaf_hi), (86, -204, -36, 0.90, leaf_mid),
        (98, -160, -24, 0.95, leaf_mid), (-64, -148, 12, 0.90, leaf_hi), (68, -146, -14, 0.90, leaf_mid),
        (-18, -158, 8, 0.88, leaf_gold), (22, -160, -10, 0.88, leaf_hi),
    ]
    for hx, hy, hang, hsc, hcol in heart_specs:
        parts.append(_pipal_heart_leaf(hx, hy, hang, hsc, hcol))

    parts.append(_crayon_hatch(rng, -18, -132, 14, -80, 6, INK_WARM, 0.22, 1.2, horizontal=False))
    return _wrap("sacred_pipal_tree", "".join(parts), x, y, scale, flip, mood, seed)


def carved_temple_doorway(x: float = 0, y: float = 0, scale: float = 1.0,
                          flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Ornate brass-studded Garbhagriha temple sanctum portal with lotus lintel, radiant inner threshold & flanking diyas."""
    m = _get_mood(mood)
    rng = random.Random(seed * 271 + 32)
    ink = m["ink"]
    st_hi = _tone("#eed5a6", m, "hi")
    st_mid = _tone("#d2a16c", m, "mid")
    st_sh = _tone("#8e5f44", m, "sh")
    teak_hi = _tone("#8a4e32", m, "hi")
    teak_mid = _tone("#663626", m, "mid")
    teak_sh = _tone("#402220", m, "sh")
    gold_hi = _tone("#f6d46c", m, "hi")
    gold_mid = _tone("#cf9432", m, "mid")
    crimson = _tone("#b83e34", m, "mid")

    g_st = _uid("drw_st")
    g_tk = _uid("drw_tk")
    g_gl = _uid("drw_gl")
    defs = (
        "<defs>"
        + _lin(g_st, [(0.0, st_hi, 1.0), (0.5, st_mid, 1.0), (1.0, st_sh, 1.0)], 0, 0, 1, 0)
        + _lin(g_tk, [(0.0, teak_hi, 1.0), (0.55, teak_mid, 1.0), (1.0, teak_sh, 1.0)], 0, 0, 1, 0)
        + _rad(g_gl, [(0.0, PAPER_HI, 0.92), (0.45, m["glow"], 0.65), (0.85, m["flame"], 0.24), (1.0, m["flame"], 0.0)])
        + "</defs>"
    )

    parts: List[str] = [defs]
    # Ground contact shadow
    parts.append(f'<ellipse cx="4" cy="6" rx="126" ry="13" fill="{m["sh"]}" opacity="0.32" stroke="none"/>')

    # Outer stepped carved sandstone doorway surround (Dvara-shakha)
    parts.append(f'<rect x="-106" y="-238" width="212" height="232" rx="3" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.2"/>')
    # Right-side 2.5D shadow edge
    parts.append(f'<rect x="86" y="-236" width="18" height="228" fill="{st_sh}" opacity="0.36" stroke="none"/>')
    # Inner stepped jamb molding
    parts.append(f'<rect x="-86" y="-216" width="172" height="210" fill="{_mix(st_mid, st_sh, 0.42)}" stroke="{ink}" stroke-width="2.4"/>')
    # Carved floral scroll beads along left & right jambs
    for side in (-1, 1):
        jx = side * 96
        for jy in range(-208, -18, 22):
            parts.append(f'<circle cx="{jx}" cy="{jy}" r="4.8" fill="{st_hi}" stroke="{ink}" stroke-width="1.3"/>')
            parts.append(f'<circle cx="{jx}" cy="{jy}" r="1.8" fill="{gold_mid}" stroke="none"/>')

    # Radiant golden inner Garbhagriha sanctum glow visible through the slightly parted doors
    parts.append(f'<rect x="-68" y="-196" width="136" height="190" fill="{_tone("#582e28", m, "sh")}" stroke="{ink}" stroke-width="2.2"/>')
    parts.append(f'<ellipse cx="0" cy="-100" rx="52" ry="86" fill="url(#{g_gl})" stroke="none"/>')

    # Twin heavy brass-studded teakwood sanctum doors (parted slightly in center for 2.5D depth & mystery!)
    # Left door leaf (perspective-foreshortened slightly inward)
    parts.append(
        f'<polygon points="-68,-196 -12,-192 -12,-8 -68,-6" fill="url(#{g_tk})" stroke="{ink}" stroke-width="2.8"/>'
    )
    # Right door leaf
    parts.append(
        f'<polygon points="68,-196 12,-192 12,-8 68,-6" fill="url(#{g_tk})" stroke="{ink}" stroke-width="2.8"/>'
    )
    # Recessed carved coffer panels + rows of gleaming brass boss studs + lion-ring knockers on each leaf
    for side in (-1, 1):
        x_out = side * 60
        x_in = side * 20
        x0, x1 = min(x_out, x_in), max(x_out, x_in)
        w_pan = x1 - x0
        # Upper & lower recessed panels
        for py_p, ph_p in ((-180, 66), (-98, 76)):
            parts.append(f'<rect x="{x0}" y="{py_p}" width="{w_pan}" height="{ph_p}" rx="2" fill="{teak_sh}" opacity="0.58" stroke="{ink}" stroke-width="1.8"/>')
            # Brass boss studs grid inside panel
            for row_y in (py_p + 16, py_p + ph_p - 16):
                for col_x in (x0 + 11, x1 - 11):
                    parts.append(f'<circle cx="{col_x}" cy="{row_y}" r="4.0" fill="{gold_hi}" stroke="{ink}" stroke-width="1.2"/>')
                    parts.append(f'<circle cx="{col_x - 1}" cy="{row_y - 1}" r="1.3" fill="{PAPER_HI}" stroke="none"/>')
        # Ornate brass ring knocker at mid-height
        kx = side * 26
        parts.append(f'<circle cx="{kx}" cy="-104" r="7.5" fill="{gold_mid}" stroke="{ink}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{kx}" cy="-94" r="8.5" fill="none" stroke="{gold_hi}" stroke-width="3.2"/>')
        parts.append(f'<circle cx="{kx}" cy="-94" r="8.5" fill="none" stroke="{ink}" stroke-width="1.2"/>')

    # Ornate carved Lotus Lintel (Uttaranga) & stepped pediment crown above doorway
    parts.append(f'<rect x="-118" y="-254" width="236" height="22" rx="3" fill="url(#{g_st})" stroke="{ink}" stroke-width="3.0"/>')
    parts.append(f'<line x1="-112" y1="-249" x2="72" y2="-249" stroke="{m["hi"]}" stroke-width="2.4" opacity="0.72"/>')
    # Carved lotus-petal frieze along lintel
    for lx in (-84, -56, -28, 0, 28, 56, 84):
        parts.append(f'<path d="M{lx - 11} -232 Q{lx} -248 {lx + 11} -232 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.5"/>')
    # Crowning Torana gable & central Lalatabimba lotus medallion
    parts.append(
        f'<path d="M-86 -254 C-68 -282 -26 -292 0 -298 C26 -292 68 -282 86 -254 Z" '
        f'fill="url(#{g_st})" stroke="{ink}" stroke-width="2.8"/>'
    )
    parts.append(f'<circle cx="0" cy="-266" r="14" fill="{crimson}" stroke="{ink}" stroke-width="2.0"/>')
    parts.append(f'<circle cx="0" cy="-266" r="7.5" fill="{gold_hi}" stroke="{ink}" stroke-width="1.5"/>')
    parts.append(_glint(0, -300, 6.2, PAPER_HI, 0.90))

    # Chandrasila semi-circular moonstone threshold step at bottom
    parts.append(f'<path d="M-64 -6 C-54 10 54 10 64 -6 Z" fill="{st_hi}" stroke="{ink}" stroke-width="2.6"/>')
    parts.append(f'<path d="M-44 -4 C-36 4 36 4 44 -4" fill="none" stroke="{gold_mid}" stroke-width="1.8"/>')

    # Twin flanking carved stone lamp pedestals with lit brass diyas!
    for side in (-1, 1):
        dx = side * 102
        parts.append(f'<rect x="{dx - 16}" y="-28" width="32" height="28" rx="2" fill="url(#{g_st})" stroke="{ink}" stroke-width="2.2"/>')
        parts.append(f'<path d="M{dx - 12} -28 Q{dx} -20 {dx + 12} -28 L{dx + 9} -34 L{dx - 9} -34 Z" fill="{gold_hi}" stroke="{ink}" stroke-width="1.8"/>')
        parts.append(_diya_flame(dx, -34, 0.88, m, tilt=-side * 0.12))

    parts.append(_crayon_hatch(rng, -104, -228, -90, -40, 6, INK_STONE, 0.22, 1.2, horizontal=False))
    return _wrap("carved_temple_doorway", "".join(parts), x, y, scale, flip, mood, seed)


# ---------------------------------------------------------------------------
# 5. REGISTRY, METADATA & UNIFIED PLACEMENT API (32 PIECES)
# ---------------------------------------------------------------------------

ARCH_KIT: Dict[str, Callable[..., str]] = {
    # 14 Architectural Pieces
    "carved_temple_pillar": carved_temple_pillar,
    "ornate_torana_arch": ornate_torana_arch,
    "nagara_shikhara_spire": nagara_shikhara_spire,
    "palace_jharokha_balcony": palace_jharokha_balcony,
    "mandapa_pavilion": mandapa_pavilion,
    "stone_ghat_steps": stone_ghat_steps,
    "asura_spiked_fortress_wall": asura_spiked_fortress_wall,
    "celestial_cloud_arch": celestial_cloud_arch,
    "dravidian_gopuram_tower": dravidian_gopuram_tower,
    "stepwell_baori_stairs": stepwell_baori_stairs,
    "peacock_torana_gate": peacock_torana_gate,
    "celestial_pushpaka_dock": celestial_pushpaka_dock,
    "stone_nandi_mandapa": stone_nandi_mandapa,
    "carved_temple_doorway": carved_temple_doorway,
    # 9 Sacred Nature & Terrain Pieces
    "banyan_sacred_tree": banyan_sacred_tree,
    "ashoka_blossom_tree": ashoka_blossom_tree,
    "himalayan_snow_peak": himalayan_snow_peak,
    "lotus_pond_cluster": lotus_pond_cluster,
    "sacred_river_ribbon": sacred_river_ribbon,
    "rocky_meditation_ledge": rocky_meditation_ledge,
    "volcanic_war_crag": volcanic_war_crag,
    "waterfall_mountain_cascade": waterfall_mountain_cascade,
    "sacred_pipal_tree": sacred_pipal_tree,
    # 9 Foreground Framing & Prop Pieces
    "hanging_marigold_garland": hanging_marigold_garland,
    "hanging_temple_bell_chain": hanging_temple_bell_chain,
    "brass_deepstambh_lamp_pillar": brass_deepstambh_lamp_pillar,
    "battlefield_war_banner": battlefield_war_banner,
    "drifting_cloud_bank": drifting_cloud_bank,
    "shiva_lingam_peetham": shiva_lingam_peetham,
    "sacred_tulsi_vrindavan": sacred_tulsi_vrindavan,
    "burning_battle_chariot_wreck": burning_battle_chariot_wreck,
    "golden_kalasha_urn": golden_kalasha_urn,
}

COMPONENT_META: Dict[str, Dict[str, Any]] = {
    # Architecture (14)
    "carved_temple_pillar": {"category": "Architecture", "label": "Carved Temple Pillar", "bbox": (-82, -304, 164, 320), "card_tone": "parchment"},
    "ornate_torana_arch": {"category": "Architecture", "label": "Ornate Torana Arch", "bbox": (-146, -316, 292, 330), "card_tone": "parchment"},
    "nagara_shikhara_spire": {"category": "Architecture", "label": "Nagara Shikhara Spire", "bbox": (-114, -338, 228, 354), "card_tone": "parchment"},
    "palace_jharokha_balcony": {"category": "Architecture", "label": "Palace Jharokha Balcony", "bbox": (-108, -292, 216, 304), "card_tone": "parchment"},
    "mandapa_pavilion": {"category": "Architecture", "label": "Mandapa Pavilion", "bbox": (-142, -308, 284, 326), "card_tone": "parchment"},
    "stone_ghat_steps": {"category": "Architecture", "label": "Stone Ghat Steps", "bbox": (-154, -204, 308, 238), "card_tone": "parchment"},
    "asura_spiked_fortress_wall": {"category": "Architecture", "label": "Asura Spiked Fortress Wall", "bbox": (-148, -236, 296, 254), "card_tone": "dusk"},
    "celestial_cloud_arch": {"category": "Architecture", "label": "Celestial Cloud Arch", "bbox": (-148, -252, 296, 272), "card_tone": "sky"},
    "dravidian_gopuram_tower": {"category": "Architecture", "label": "Dravidian Gopuram Tower", "bbox": (-132, -316, 264, 334), "card_tone": "parchment"},
    "stepwell_baori_stairs": {"category": "Architecture", "label": "Stepwell Baori Stairs", "bbox": (-152, -206, 304, 228), "card_tone": "parchment"},
    "peacock_torana_gate": {"category": "Architecture", "label": "Peacock Torana Gate", "bbox": (-138, -318, 276, 334), "card_tone": "parchment"},
    "celestial_pushpaka_dock": {"category": "Architecture", "label": "Celestial Pushpaka Dock", "bbox": (-158, -158, 316, 198), "card_tone": "sky"},
    "stone_nandi_mandapa": {"category": "Architecture", "label": "Stone Nandi Mandapa", "bbox": (-136, -302, 272, 320), "card_tone": "parchment"},
    "carved_temple_doorway": {"category": "Architecture", "label": "Carved Temple Doorway", "bbox": (-132, -312, 264, 330), "card_tone": "dusk"},
    # Sacred Nature & Terrain (9)
    "banyan_sacred_tree": {"category": "Sacred Nature", "label": "Banyan Sacred Tree", "bbox": (-150, -264, 300, 284), "card_tone": "parchment"},
    "ashoka_blossom_tree": {"category": "Sacred Nature", "label": "Ashoka Blossom Tree", "bbox": (-118, -282, 236, 298), "card_tone": "parchment"},
    "himalayan_snow_peak": {"category": "Sacred Nature", "label": "Himalayan Snow Peak", "bbox": (-158, -246, 316, 260), "card_tone": "sky"},
    "lotus_pond_cluster": {"category": "Sacred Nature", "label": "Lotus Pond Cluster", "bbox": (-148, -72, 296, 144), "card_tone": "parchment"},
    "sacred_river_ribbon": {"category": "Sacred Nature", "label": "Sacred River Ribbon", "bbox": (-92, -126, 240, 250), "card_tone": "parchment"},
    "rocky_meditation_ledge": {"category": "Sacred Nature", "label": "Rocky Meditation Ledge", "bbox": (-152, -96, 304, 118), "card_tone": "parchment"},
    "volcanic_war_crag": {"category": "Sacred Nature", "label": "Volcanic War Crag", "bbox": (-144, -232, 288, 252), "card_tone": "dusk"},
    "waterfall_mountain_cascade": {"category": "Sacred Nature", "label": "Waterfall Mountain Cascade", "bbox": (-152, -264, 304, 294), "card_tone": "sky"},
    "sacred_pipal_tree": {"category": "Sacred Nature", "label": "Sacred Pipal Tree", "bbox": (-136, -276, 272, 298), "card_tone": "parchment"},
    # Foreground Framing & Props (9)
    "hanging_marigold_garland": {"category": "Foreground & Props", "label": "Hanging Marigold Garland", "bbox": (-148, -14, 296, 146), "card_tone": "parchment"},
    "hanging_temple_bell_chain": {"category": "Foreground & Props", "label": "Hanging Temple Bell Chain", "bbox": (-98, -8, 196, 278), "card_tone": "parchment"},
    "brass_deepstambh_lamp_pillar": {"category": "Foreground & Props", "label": "Brass Deepstambh Lamp Pillar", "bbox": (-88, -312, 176, 328), "card_tone": "dusk"},
    "battlefield_war_banner": {"category": "Foreground & Props", "label": "Battlefield War Banner", "bbox": (-76, -320, 212, 334), "card_tone": "parchment"},
    "drifting_cloud_bank": {"category": "Foreground & Props", "label": "Drifting Cloud Bank", "bbox": (-164, -84, 328, 128), "card_tone": "sky"},
    "shiva_lingam_peetham": {"category": "Foreground & Props", "label": "Shiva Lingam Peetham", "bbox": (-124, -252, 260, 274), "card_tone": "parchment"},
    "sacred_tulsi_vrindavan": {"category": "Foreground & Props", "label": "Sacred Tulsi Vrindavan", "bbox": (-84, -272, 168, 290), "card_tone": "parchment"},
    "burning_battle_chariot_wreck": {"category": "Foreground & Props", "label": "Burning Battle Chariot Wreck", "bbox": (-140, -206, 282, 234), "card_tone": "dusk"},
    "golden_kalasha_urn": {"category": "Foreground & Props", "label": "Golden Kalasha Urn", "bbox": (-96, -242, 192, 262), "card_tone": "parchment"},
}


def list_components(category: Optional[str] = None) -> List[str]:
    """Return ordered list of registered component names, optionally filtered by category."""
    if not category:
        return list(ARCH_KIT.keys())
    cat_l = category.strip().lower()
    return [k for k in ARCH_KIT if COMPONENT_META[k]["category"].lower() == cat_l]


def place_component(name: str, x: float = 0, y: float = 0, scale: float = 1.0,
                    flip: bool = False, mood: str = "golden_hour", seed: int = 1) -> str:
    """Instantiate any registered architecture/nature/prop component by name."""
    if name not in ARCH_KIT:
        avail = ", ".join(sorted(ARCH_KIT.keys()))
        raise KeyError(f"Unknown myth_arch_kit component {name!r}. Available ({len(ARCH_KIT)}): {avail}")
    return ARCH_KIT[name](x=x, y=y, scale=scale, flip=flip, mood=mood, seed=seed)


def render_prop_with_fx(
    component_name: str,
    x: float = 540.0,
    y: float = 700.0,
    scale: float = 1.0,
    fx_specs: Optional[Sequence[Union[str, Dict[str, Any]]]] = None,
    t: float = 0.5,
    theme: str = "sacred_prop_glow",
    w: int = 1080,
    h: int = 1080,
    **prop_kwargs: Any,
) -> str:
    """Render any of the 32 myth_arch_kit props and optionally wrap it with anime/crayon FX.

    Looks up ``component_name`` in ``ARCH_KIT`` (raising ``KeyError`` if unknown),
    renders the 2.5D warm-crayon prop SVG fragment at ``(x, y, scale)``, and when
    ``fx_specs`` is provided delegates to ``universal_fx_binder.attach_fx_stack``
    with ``entity_kind="prop"``. Falls back gracefully to returning the bare prop
    SVG fragment if ``universal_fx_binder`` is not yet merged/available.
    """
    if not isinstance(component_name, str) or component_name not in ARCH_KIT:
        avail = ", ".join(sorted(ARCH_KIT.keys()))
        raise KeyError(
            f"Unknown myth_arch_kit component {component_name!r}. "
            f"Available ({len(ARCH_KIT)}): {avail}"
        )

    prop_svg = ARCH_KIT[component_name](x=x, y=y, scale=scale, **prop_kwargs)

    if not fx_specs:
        return prop_svg

    normalized_fx: Sequence[Union[str, Dict[str, Any]]]
    if isinstance(fx_specs, (str, dict)):
        normalized_fx = [fx_specs]
    else:
        normalized_fx = list(fx_specs)

    if not normalized_fx:
        return prop_svg

    try:
        import universal_fx_binder  # type: ignore
    except ImportError:
        try:
            from . import universal_fx_binder  # type: ignore
        except ImportError:
            return prop_svg

    attach_fn = getattr(universal_fx_binder, "attach_fx_stack", None)
    if not callable(attach_fn):
        return prop_svg

    return attach_fn(
        prop_svg,
        normalized_fx,
        t=t,
        x=x,
        y=y,
        scale=scale,
        entity_kind="prop",
        theme=theme,
        w=w,
        h=h,
    )


# ---------------------------------------------------------------------------
# 6. VISUAL CATALOG CONTACT SHEET RENDERER (cairosvg + PIL)
# ---------------------------------------------------------------------------

def build_catalog_sheet_svg(mood: str = "golden_hour", cols: int = 4, rows: int = 8,
                            cell_w: int = 380, cell_h: int = 340, seed: int = 1,
                            names: Optional[List[str]] = None,
                            title: Optional[str] = None,
                            subtitle: Optional[str] = None) -> Tuple[str, int, int]:
    """Build a storybook catalog contact sheet SVG showing all 32 components (or a custom subset)."""
    m = _get_mood(mood)
    ink = m["ink"]
    selected = list(names) if names is not None else list(ARCH_KIT.keys())
    if names is not None and cols * rows < len(selected):
        rows = math.ceil(len(selected) / cols)

    pad_x = 34
    pad_y = 26
    gap = 20
    header_h = 98
    footer_h = 56
    total_w = pad_x * 2 + cols * cell_w + (cols - 1) * gap
    total_h = header_h + pad_y + rows * cell_h + (rows - 1) * gap + footer_h

    cat_colors = {
        "Architecture": "#b85432",
        "Sacred Nature": "#487c4a",
        "Foreground & Props": "#a8742c",
    }
    card_fills = {
        "parchment": "#faf1de",
        "sky": "#8ea8c0",
        "dusk": "#58445e",
    }
    card_label_bg = "#efe1c2"

    from xml.sax.saxutils import escape as _xml_escape
    raw_title = title if title else f"MYTH ARCH KIT — {len(selected)}-Piece 2.5D Indian Mythology Architecture & Nature Studio"
    title_txt = _xml_escape(str(raw_title))
    if subtitle is None:
        arch_n = sum(1 for k in selected if COMPONENT_META[k]["category"] == "Architecture")
        nat_n = sum(1 for k in selected if COMPONENT_META[k]["category"] == "Sacred Nature")
        prop_n = sum(1 for k in selected if COMPONENT_META[k]["category"] == "Foreground & Props")
        subtitle_txt = _xml_escape(
            f"{arch_n} Architectural  •  {nat_n} Sacred Nature & Terrain  •  {prop_n} Foreground Framing & Props  |  "
            f"Mood: {mood}  |  Warm-Crayon 2.5D SVG Palette"
        )
    else:
        subtitle_txt = _xml_escape(str(subtitle))

    out: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" '
        f'viewBox="0 0 {total_w} {total_h}">'
    ]
    # Warm parchment canvas background
    out.append(f'<rect x="0" y="0" width="{total_w}" height="{total_h}" fill="#f1e4c8"/>')
    out.append(
        f'<rect x="14" y="14" width="{total_w - 28}" height="{total_h - 28}" rx="14" '
        f'fill="none" stroke="#c8a872" stroke-width="2.5"/>'
    )

    # Header title banner
    out.append(
        f'<text x="{total_w / 2:.1f}" y="52" text-anchor="middle" '
        f'font-family="DejaVu Serif, Georgia, serif" font-size="28" font-weight="bold" fill="{ink}">'
        f'{title_txt}</text>'
    )
    out.append(
        f'<text x="{total_w / 2:.1f}" y="80" text-anchor="middle" '
        f'font-family="DejaVu Sans, sans-serif" font-size="14" fill="#6b4e38">'
        f'{subtitle_txt}</text>'
    )

    for idx, name in enumerate(selected[: cols * rows]):
        r = idx // cols
        c = idx % cols
        cx0 = pad_x + c * (cell_w + gap)
        cy0 = header_h + pad_y + r * (cell_h + gap)
        meta = COMPONENT_META[name]
        cat = meta["category"]
        badge_col = cat_colors.get(cat, "#7a4e2c")
        tone = meta.get("card_tone", "parchment")
        bg_col = card_fills.get(tone, "#faf1de")

        # Card frame & subtle drop shadow
        out.append(f'<rect x="{cx0 + 4}" y="{cy0 + 5}" width="{cell_w}" height="{cell_h}" rx="12" fill="#b8a082" opacity="0.34"/>')
        out.append(f'<rect x="{cx0}" y="{cy0}" width="{cell_w}" height="{cell_h}" rx="12" fill="{bg_col}" stroke="{ink}" stroke-width="2.2"/>')

        art_top = cy0 + 34
        art_h = cell_h - 86
        art_w = cell_w - 28
        art_x0 = cx0 + 14
        if tone == "sky":
            g_sk = _uid("csk")
            out.append(
                f'<defs>{_lin(g_sk, [(0.0, "#6d89ab", 1.0), (0.68, "#a6bccb", 1.0), (1.0, "#dfccb6", 1.0)], 0, 0, 0, 1)}</defs>'
                f'<rect x="{cx0 + 2}" y="{cy0 + 2}" width="{cell_w - 4}" height="{cell_h - 52}" rx="10" fill="url(#{g_sk})"/>'
            )
        elif tone == "dusk":
            g_dk = _uid("cdk")
            out.append(
                f'<defs>{_lin(g_dk, [(0.0, "#463452", 1.0), (0.65, "#6e4e62", 1.0), (1.0, "#a8725a", 1.0)], 0, 0, 0, 1)}</defs>'
                f'<rect x="{cx0 + 2}" y="{cy0 + 2}" width="{cell_w - 4}" height="{cell_h - 52}" rx="10" fill="url(#{g_dk})"/>'
            )

        clip_id = _uid("clp")
        out.append(
            f'<defs><clipPath id="{clip_id}">'
            f'<rect x="{cx0 + 4}" y="{cy0 + 28}" width="{cell_w - 8}" height="{cell_h - 80}" rx="6"/>'
            f'</clipPath></defs>'
        )

        bx, by, bw, bh = meta["bbox"]
        sc = min((art_w * 0.90) / bw, (art_h * 0.90) / bh)
        bcx = bx + bw * 0.5
        bcy = by + bh * 0.5
        px = art_x0 + art_w * 0.5 - bcx * sc
        py = art_top + art_h * 0.5 - bcy * sc

        frag = place_component(name, x=px, y=py, scale=sc, flip=False, mood=mood, seed=seed + idx)
        out.append(f'<g clip-path="url(#{clip_id})">{frag}</g>')

        badge_raw = f"{idx + 1:02d} • {cat.upper()}"
        badge_esc = _xml_escape(badge_raw)
        badge_w = max(134, int(len(badge_raw) * 7.6 + 22))
        out.append(f'<rect x="{cx0 + 10}" y="{cy0 + 8}" width="{badge_w}" height="21" rx="10.5" fill="{badge_col}"/>')
        out.append(
            f'<text x="{cx0 + 10 + badge_w / 2:.1f}" y="{cy0 + 22}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="10.5" font-weight="bold" fill="#fffaf0">'
            f'{badge_esc}</text>'
        )

        out.append(f'<rect x="{cx0 + 1}" y="{cy0 + cell_h - 50}" width="{cell_w - 2}" height="49" rx="10" fill="{card_label_bg}"/>')
        out.append(f'<line x1="{cx0 + 1}" y1="{cy0 + cell_h - 50}" x2="{cx0 + cell_w - 1}" y2="{cy0 + cell_h - 50}" stroke="{ink}" stroke-width="1.6"/>')
        out.append(
            f'<text x="{cx0 + cell_w / 2:.1f}" y="{cy0 + cell_h - 29}" text-anchor="middle" '
            f'font-family="DejaVu Serif, Georgia, serif" font-size="15" font-weight="bold" fill="{ink}">'
            f'{meta["label"]}</text>'
        )
        out.append(
            f'<text x="{cx0 + cell_w / 2:.1f}" y="{cy0 + cell_h - 11}" text-anchor="middle" '
            f'font-family="DejaVu Sans Mono, monospace" font-size="11.5" fill="#6b4e38">'
            f'{name}()</text>'
        )

    out.append(
        f'<text x="{total_w / 2:.1f}" y="{total_h - 28}" text-anchor="middle" '
        f'font-family="DejaVu Sans, sans-serif" font-size="12" fill="#7a5b42">'
        f'myth_arch_kit.py  •  place_component(name, x, y, scale, flip, mood, seed)  •  32-Piece Warm Crayon 2.5D Studio Kit</text>'
    )
    out.append("</svg>")
    return "".join(out), total_w, total_h


def render_catalog_sheet(output_png: Optional[str] = None, output_svg: Optional[str] = None,
                         mood: str = "golden_hour", cols: int = 4, rows: int = 8,
                         cell_w: int = 380, cell_h: int = 340, seed: int = 1,
                         names: Optional[List[str]] = None,
                         title: Optional[str] = None,
                         subtitle: Optional[str] = None) -> Dict[str, Any]:
    """Render the visual catalog contact sheet PNG via cairosvg + PIL."""
    import cairosvg
    from PIL import Image

    svg_str, width, height = build_catalog_sheet_svg(
        mood=mood, cols=cols, rows=rows, cell_w=cell_w, cell_h=cell_h, seed=seed,
        names=names, title=title, subtitle=subtitle,
    )

    if output_png is None:
        output_png = os.path.join(os.getcwd(), "myth_arch_kit_catalog.png")
    os.makedirs(os.path.dirname(os.path.abspath(output_png)), exist_ok=True)

    if output_svg:
        os.makedirs(os.path.dirname(os.path.abspath(output_svg)), exist_ok=True)
        with open(output_svg, "w", encoding="utf-8") as f:
            f.write(svg_str)

    png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), output_width=width, output_height=height)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    img.save(output_png, format="PNG", optimize=True)

    return {
        "png_path": os.path.abspath(output_png),
        "svg_path": os.path.abspath(output_svg) if output_svg else None,
        "component_count": len(names) if names is not None else len(ARCH_KIT),
        "total_registered": len(ARCH_KIT),
        "width": img.width,
        "height": img.height,
        "mood": mood,
    }


if __name__ == "__main__":
    res = render_catalog_sheet()
    print(f"Rendered {res['component_count']}-piece catalog sheet: {res['png_path']} ({res['width']}x{res['height']})")
