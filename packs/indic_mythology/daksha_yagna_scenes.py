"""daksha_yagna_scenes.py: Reusable cinema-grade vertical (720x1280) and landscape (1280x720)
SVG scene builders for the Daksha's Yagna / Sati / Virabhadra / 51 Shakti Peethas story.

Built on the v87.0.0 warm grainy Shin-chan crayon kit:
  - sets.quick_set('yajna_shala_fire_altar', ...)
  - myth_backdrops.kailash_summit
  - living_idle_engine, face_motion, emotion_morph, celestial_flight
  - anime_fx_brushwork_domains, anime_fx_impact, anime_fx_ghibli_clouds_emotes,
    anime_fx_divine, anime_fx_cosmic, anime_fx_sakuga, anime_fx_framing
  - data/india_rings.json
  - crayon_human.Figure / DEFS / scene

All 10 scene builders accept (phase=0.5, width=720, height=1280, uid=None) with NaN/Inf
safety and clean fallbacks for sibling character builders (virabhadra, daksha_goat, sati).
"""

from __future__ import annotations

import itertools
import json
import math
import os
import random
from typing import Any, Dict, List, Optional, Tuple

import crayon_human as ch
import myth_gods
import myth_devi
import myth_backdrops
import sets
import living_idle_engine as lie
import face_motion as fm
import emotion_morph as em_morph
import celestial_flight as cf
import anime_fx_brushwork_domains as fx_brush
import anime_fx_impact as fx_imp
import anime_fx_ghibli_clouds_emotes as fx_ghibli
import anime_fx_divine as fx_div
import anime_fx_cosmic as fx_cos
import anime_fx_sakuga as fx_sak
import anime_fx_framing as fx_frm

try:
    import myth_thrones
except Exception:
    myth_thrones = None

try:
    import myth_cast
except Exception:
    myth_cast = None

try:
    import myth_beings
except Exception:
    myth_beings = None


# ---------------------------------------------------------------------------
# Strict Warm Grainy Shin-chan Crayon Palette (0 #000000, 0 #ffffff, 0 neon, 0 cold cyan)
# ---------------------------------------------------------------------------
INK = "#2f1e16"
INK_SOFT = "#4a3022"
PARCHMENT = "#f2ead2"
CREAM = "#f4ead6"
CREAM_WARM = "#efe3c8"
GOLD = "#e0b048"
GOLD_LIGHT = "#f0c864"
GOLD_DEEP = "#b88228"
SAFFRON = "#e27a2c"
EMBER = "#d9502a"
CRIMSON = "#b83226"
CRIMSON_DEEP = "#7c2018"
VERMILION = "#c83c28"
TERRACOTTA = "#b55238"
OCHRE = "#d49b4b"
SANDSTONE = "#c9a87c"
NIGHT_TOP = "#1e182e"
NIGHT_MID = "#2c2240"
NIGHT_LOW = "#3e2e4c"
ASH_WARM = "#cfc4b2"
TEAR_CREAM = "#efe6d0"

_UID_COUNTER = itertools.count(1)

USAGE_NOTES = """
daksha_yagna_scenes.py — Reusable Scene Builders (720x1280 & 1280x720)
=======================================================================
Every scene builder has the signature:
    fn(phase: float = 0.5, width: int = 720, height: int = 1280, uid: Optional[str] = None) -> str

Scenes:
  1. yagna_court_daksha_frame       - Daksha in Yagna Shala with animated lip-sync & god-rays
  2. daksha_goat_hook_frame         - Dramatic goat-headed Daksha reveal over crimson-gold rays
  3. excluded_trishul_seat_frame    - 3/4 Daksha gesturing toward empty Trishul throne by Yagna fire
  4. daksha_mocks_sati_frame        - 3/4 confrontation + Kailash Ascetic Vision Medallion
  5. sati_yogic_agni_frame          - Sati in padmasana dhyana surrounded by Yogic Agni & lotus petals
  6. shiva_kailash_jata_slam_frame  - 4-arm wrathful Shiva slamming blazing jata bolt on Kailash
  7. virabhadra_storms_yagna_frame  - 4-arm Virabhadra storming Yagna Shala + falling crown & debris
  8. shiva_restores_daksha_frame    - Shiva (abhaya) restoring humbled goat-headed Daksha
  9. shiva_carrying_sati_cosmos_frame - Sorrowful Shiva carrying Sati through stormy cosmic skies
 10. shakti_peethas_bharat_map_frame - Warm-parchment Bharat map with 51 blooming lotus beacons

All functions sanitize NaN/Inf phase & dimensions and obey the strict warm crayon palette.
"""

__all__ = [
    "USAGE_NOTES",
    "yagna_court_daksha_frame",
    "daksha_goat_hook_frame",
    "excluded_trishul_seat_frame",
    "daksha_mocks_sati_frame",
    "sati_yogic_agni_frame",
    "shiva_kailash_jata_slam_frame",
    "virabhadra_storms_yagna_frame",
    "shiva_restores_daksha_frame",
    "shiva_carrying_sati_cosmos_frame",
    "shakti_peethas_bharat_map_frame",
]


# ---------------------------------------------------------------------------
# Safety & Utility Helpers
# ---------------------------------------------------------------------------
def _safe_phase(phase: Any, default: float = 0.5) -> float:
    try:
        v = float(phase)
        if not math.isfinite(v):
            return default
        return max(0.0, min(1.0, v))
    except (TypeError, ValueError):
        return default


def _safe_dim(val: Any, default: int) -> int:
    try:
        v = float(val)
        if not math.isfinite(v) or v < 64:
            return default
        return int(round(v))
    except (TypeError, ValueError):
        return default


def _uid(uid: Optional[str], tag: str = "dy") -> str:
    n = next(_UID_COUNTER)
    base = str(uid).strip() if uid else f"dy{n}"
    safe = "".join(c if c.isalnum() or c == "_" else "_" for c in base)
    return f"{safe}_{tag}_{n}"


def _e3(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _yajna_set(width: int, height: int, tod: str = "golden_hour") -> Tuple[str, str]:
    aspect = "16:9" if width >= height else "9:16"
    try:
        res = sets.quick_set("yajna_shala_fire_altar", tod=tod, aspect=aspect, w=width, h=height)
        return res.get("bg", ""), res.get("fg", "")
    except Exception:
        return "", ""


def _flickering_yagna_fire(cx: float, cy: float, scale: float, phase: float, uid: str) -> str:
    """Warm flickering sacred Yagna fire + glowing Havan Kund altar."""
    gid = f"{uid}_fireg"
    sway = math.sin(phase * math.tau * 2.0) * 6.0 * scale
    flicker = 1.0 + 0.08 * math.sin(phase * math.tau * 3.0)
    s = scale
    out = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="60%" r="55%">'
        f'<stop offset="0%" stop-color="{GOLD_LIGHT}" stop-opacity="0.72"/>'
        f'<stop offset="55%" stop-color="{EMBER}" stop-opacity="0.32"/>'
        f'<stop offset="100%" stop-color="{CRIMSON}" stop-opacity="0.0"/>'
        f'</radialGradient></defs>',
        f'<ellipse cx="{cx:.1f}" cy="{cy - 48*s:.1f}" rx="{115*s:.1f}" ry="{95*s:.1f}" fill="url(#{gid})" stroke="none"/>',
        # Stepped terracotta Havan Kund
        f'<polygon points="{cx-76*s:.1f},{cy+18*s:.1f} {cx+76*s:.1f},{cy+18*s:.1f} '
        f'{cx+64*s:.1f},{cy+44*s:.1f} {cx-64*s:.1f},{cy+44*s:.1f}" '
        f'fill="{TERRACOTTA}" stroke="{INK}" stroke-width="{2.6*s:.1f}" stroke-linejoin="round"/>',
        f'<polygon points="{cx-62*s:.1f},{cy+4*s:.1f} {cx+62*s:.1f},{cy+4*s:.1f} '
        f'{cx+74*s:.1f},{cy+18*s:.1f} {cx-74*s:.1f},{cy+18*s:.1f}" '
        f'fill="{OCHRE}" stroke="{INK}" stroke-width="{2.4*s:.1f}" stroke-linejoin="round"/>',
        # Outer crimson-saffron flame
        f'<path d="M{cx-44*s:.1f},{cy+4*s:.1f} '
        f'Q{cx-58*s:.1f},{cy-48*s*flicker:.1f} {cx+sway*0.6:.1f},{cy-118*s*flicker:.1f} '
        f'Q{cx+58*s:.1f},{cy-48*s*flicker:.1f} {cx+44*s:.1f},{cy+4*s:.1f} Z" '
        f'fill="{EMBER}" stroke="{INK}" stroke-width="{2.4*s:.1f}" stroke-linejoin="round"/>',
        # Mid saffron flame
        f'<path d="M{cx-28*s:.1f},{cy+4*s:.1f} '
        f'Q{cx-36*s:.1f},{cy-38*s*flicker:.1f} {cx+sway:.1f},{cy-90*s*flicker:.1f} '
        f'Q{cx+36*s:.1f},{cy-38*s*flicker:.1f} {cx+28*s:.1f},{cy+4*s:.1f} Z" '
        f'fill="{SAFFRON}" stroke="{INK}" stroke-width="{1.8*s:.1f}" stroke-linejoin="round"/>',
        # Inner gold core
        f'<path d="M{cx-14*s:.1f},{cy+4*s:.1f} '
        f'Q{cx-18*s:.1f},{cy-24*s*flicker:.1f} {cx+sway*1.2:.1f},{cy-56*s*flicker:.1f} '
        f'Q{cx+18*s:.1f},{cy-24*s*flicker:.1f} {cx+14*s:.1f},{cy+4*s:.1f} Z" '
        f'fill="{GOLD_LIGHT}" stroke="none"/>',
    ]
    return "".join(out)


def _starry_cosmos_bg(width: int, height: int, phase: float, uid: str, seed: int = 17) -> str:
    gid = f"{uid}_sky"
    r = random.Random(seed)
    out = [
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{NIGHT_TOP}"/>'
        f'<stop offset="58%" stop-color="{NIGHT_MID}"/>'
        f'<stop offset="100%" stop-color="{NIGHT_LOW}"/>'
        f'</linearGradient></defs>',
        f'<rect width="{width}" height="{height}" fill="url(#{gid})" stroke="none"/>',
    ]
    for i in range(42):
        sx = r.uniform(0.04, 0.96) * width
        sy = r.uniform(0.03, 0.62) * height
        sr = r.uniform(1.1, 2.8)
        tw = 0.45 + 0.45 * math.sin(phase * math.tau + i * 0.9)
        if i % 7 == 0:
            # 4-point diamond star
            d = sr * 2.6
            out.append(
                f'<path d="M{sx:.1f},{sy-d:.1f} L{sx+d*0.35:.1f},{sy-d*0.35:.1f} '
                f'L{sx+d:.1f},{sy:.1f} L{sx+d*0.35:.1f},{sy+d*0.35:.1f} '
                f'L{sx:.1f},{sy+d:.1f} L{sx-d*0.35:.1f},{sy+d*0.35:.1f} '
                f'L{sx-d:.1f},{sy:.1f} L{sx-d*0.35:.1f},{sy-d*0.35:.1f} Z" '
                f'fill="{CREAM}" opacity="{tw:.2f}" stroke="none"/>'
            )
        else:
            out.append(
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" '
                f'fill="{CREAM}" opacity="{tw:.2f}" stroke="none"/>'
            )
    return "".join(out)


# ---------------------------------------------------------------------------
# Character Builders with Clean Sibling Fallbacks
# ---------------------------------------------------------------------------
def _resolve_sibling(names: Tuple[str, ...]) -> Any:
    for mod in (myth_gods, myth_devi, myth_cast, myth_beings):
        if mod is None:
            continue
        for name in names:
            fn = getattr(mod, name, None)
            if callable(fn):
                return fn
    return None


def _make_shiva(uid: str, view: str = "3/4", em: str = "calm", facing: int = 1,
                arms: Any = None, pose_dict: Optional[Dict[str, Any]] = None,
                viseme: Optional[str] = None, blink: Optional[bool] = None,
                **kw: Any) -> ch.Figure:
    return myth_gods.shiva(
        uid=uid, em=em, arms=arms, view=view, facing=facing,
        pose_dict=pose_dict, viseme=viseme, blink=blink, **kw
    )


def _make_daksha(uid: str, view: str = "3/4", facing: int = 1,
                 em: str = "proud", arms: Any = None,
                 pose_dict: Optional[Dict[str, Any]] = None,
                 viseme: Optional[str] = None, blink: Optional[bool] = None,
                 mouth: str = "smile", **kw: Any) -> ch.Figure:
    fn = _resolve_sibling(("daksha", "prajapati_daksha"))
    if fn is not None:
        try:
            return fn(uid=uid, view=view, facing=facing, em=em, arms=arms,
                      pose_dict=pose_dict, viseme=viseme, blink=blink, **kw)
        except Exception:
            pass
    if arms is None:
        arms = (
            ch.Arm("L", upper=26, fore=48, hand="open"),
            ch.Arm("R", upper=-18, fore=-42, hand="point"),
        )
    fig = ch.Figure(
        uid=uid,
        gender="male",
        skin="tan",
        hair="short",
        hair_color="#3a2418",
        beard="royal",
        eyes="open",
        mouth=mouth,
        lower="dhoti",
        lower_color=CRIMSON,
        upper="uttariya",
        upper_color=SAFFRON,
        headwear="kirita",
        headwear_color=GOLD,
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        armlet="gold",
        trim=GOLD,
        view=view,
        facing=facing,
        arms=arms,
        expression=em,
        pose_dict=pose_dict,
        viseme=viseme,
        blink=blink,
        halo=False,
        **kw,
    )
    ch.vaishnava_tilak(fig)
    return fig


def _goat_head_overlay(cx: float, cy: float, scale: float, uid: str,
                       tears: bool = False, phase: float = 0.5) -> str:
    """Expressive warm-ivory goat head overlay for Daksha with ribbed golden-ochre horns & crown."""
    s = scale
    sway = math.sin(phase * math.tau) * 1.5 * s
    out = [f'<g id="{uid}_goat_head" transform="translate({cx:.1f},{cy:.1f}) scale({s:.3f})">']
    # Floppy goat ears
    out.append(
        f'<path d="M-46,-18 Q-92,-10 -86,28 Q-68,36 -48,12 Z" '
        f'fill="#d9b88c" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )
    out.append(
        f'<path d="M46,-18 Q92,-10 86,28 Q68,36 48,12 Z" '
        f'fill="#d9b88c" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )
    # Curved ribbed golden-ochre horns
    out.append(
        f'<path d="M-24,-54 Q-68,-112 -96,-72 Q-108,-42 -84,-34 Q-68,-64 -38,-44 Z" '
        f'fill="{OCHRE}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )
    out.append(
        f'<path d="M24,-54 Q68,-112 96,-72 Q108,-42 84,-34 Q68,-64 38,-44 Z" '
        f'fill="{OCHRE}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )
    # Horn ridges
    for rx, ry in [(-46, -68), (-64, -76), (-80, -64), (46, -68), (64, -76), (80, -64)]:
        out.append(f'<circle cx="{rx}" cy="{ry}" r="3.5" fill="{GOLD_DEEP}" stroke="none"/>')
    # Goat head & muzzle
    out.append(
        f'<path d="M-44,-48 Q0,-72 44,-48 Q54,-8 36,44 Q18,86 0,92 Q-18,86 -36,44 Q-54,-8 -44,-48 Z" '
        f'fill="{CREAM_WARM}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
    )
    # Muzzle shading
    out.append(
        f'<path d="M-24,26 Q0,18 24,26 Q22,74 0,88 Q-22,74 -24,26 Z" '
        f'fill="#e2cca4" stroke="{INK}" stroke-width="2.2" opacity="0.85"/>'
    )
    # Goat beard tuft
    out.append(
        f'<path d="M-12,86 Q0,118 {sway:.1f},114 Q12,118 12,86 Z" '
        f'fill="#d6be96" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    )
    # Vermilion tilak
    out.append(
        f'<path d="M0,-44 L4,-14 L0,-10 L-4,-14 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="1.2"/>'
    )
    # Eyes (horizontal goat pupils in warm amber/sepia)
    for sx in (-20, 20):
        out.append(
            f'<ellipse cx="{sx}" cy="-10" rx="11" ry="8" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>'
        )
        out.append(
            f'<rect x="{sx-5}" y="-12" width="10" height="4" rx="2" fill="{INK}"/>'
        )
        if tears:
            ty = 4 + 4 * math.sin(phase * math.tau)
            out.append(
                f'<path d="M{sx-3},2 Q{sx-6},{14+ty:.1f} {sx-2},{18+ty:.1f} Q{sx+2},{14+ty:.1f} {sx-3},2 Z" '
                f'fill="{TEAR_CREAM}" stroke="{INK_SOFT}" stroke-width="1.3"/>'
            )
    # Nostrils & gentle mouth
    out.append(f'<ellipse cx="-9" cy="52" rx="4" ry="2.5" fill="{INK_SOFT}"/>')
    out.append(f'<ellipse cx="9" cy="52" rx="4" ry="2.5" fill="{INK_SOFT}"/>')
    out.append(f'<path d="M-12,68 Q0,74 12,68" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
    # Royal golden Prajapati crown atop goat head
    out.append(
        f'<path d="M-32,-52 L-22,-112 L0,-134 L22,-112 L32,-52 Z" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
    )
    out.append(
        f'<rect x="-34" y="-58" width="68" height="14" rx="5" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="2.6"/>'
    )
    out.append(f'<circle cx="0" cy="-86" r="6" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>')
    out.append('</g>')
    return "".join(out)


def _make_daksha_goat_body(uid: str, view: str = "front", facing: int = 1,
                           arms: Any = None, pose_dict: Optional[Dict[str, Any]] = None,
                           **kw: Any) -> Tuple[ch.Figure, bool]:
    """Returns (Figure, needs_goat_head_overlay)."""
    fn = _resolve_sibling(("daksha_goat", "goat_daksha"))
    if fn is not None:
        try:
            return fn(uid=uid, view=view, facing=facing, arms=arms, pose_dict=pose_dict, **kw), False
        except Exception:
            pass
    if arms is None:
        arms = (
            ch.Arm("L", upper=42, fore=118, hand="anjali"),
            ch.Arm("R", upper=42, fore=118, hand="anjali"),
        )
    fig = ch.Figure(
        uid=uid,
        gender="male",
        skin="tan",
        hair="short",
        hair_color="#3a2418",
        eyes="closed",
        mouth="neutral",
        lower="dhoti",
        lower_color=CRIMSON,
        upper="uttariya",
        upper_color=SAFFRON,
        headwear=None,
        jewelry=("armlets", "bangles", "necklace"),
        armlet="gold",
        trim=GOLD,
        view=view,
        facing=facing,
        arms=arms,
        pose_dict=pose_dict,
        halo=False,
        **kw,
    )
    return fig, True


def _make_sati(uid: str, view: str = "3/4", facing: int = 1,
               em: str = "serene", pose: str = "stand",
               arms: Any = None, pose_dict: Optional[Dict[str, Any]] = None,
               eyes: str = "open", mouth: str = "neutral",
               **kw: Any) -> ch.Figure:
    fn = _resolve_sibling(("sati", "devi_sati"))
    if fn is not None:
        try:
            return fn(uid=uid, view=view, facing=facing, em=em, pose=pose,
                      arms=arms, pose_dict=pose_dict, **kw)
        except Exception:
            pass
    if arms is None and pose == "padmasana":
        arms = (
            ch.Arm("L", upper=32, fore=105, hand="open"),
            ch.Arm("R", upper=32, fore=105, hand="open"),
        )
    fig = myth_devi.parvati(
        uid=uid,
        em=em,
        arms=arms,
        view=view,
        facing=facing,
        pose=pose,
        pose_dict=pose_dict,
        halo=True,
        lower_color=CRIMSON,
        upper_color=VERMILION,
        trim=GOLD_LIGHT,
        eyes=eyes,
        mouth=mouth,
        **kw,
    )
    return fig


def _make_virabhadra(uid: str, view: str = "3/4", facing: int = 1,
                     phase: float = 0.5, **kw: Any) -> ch.Figure:
    fn = _resolve_sibling(("virabhadra", "veerabhadra"))
    if fn is not None:
        try:
            return fn(uid=uid, view=view, facing=facing, **kw)
        except Exception:
            pass
    arms = (
        ch.Arm("L", upper=-46, fore=-92, hand="fist", hold="gada"),
        ch.Arm("R", upper=-52, fore=-88, hand="fist", hold="gada"),
        ch.Arm("L", upper=38, fore=110, hand="fist", hold="chakra", dy=-12),
        ch.Arm("R", upper=48, fore=135, hand="fist", hold="trishula", dy=-12),
    )
    fig = ch.Figure(
        uid=uid,
        gender="male",
        skin="dark",
        hair="wild",
        hair_color=EMBER,
        eyes="fierce",
        mouth="snarl",
        lower="dhoti",
        lower_color=CRIMSON_DEEP,
        upper="armour",
        upper_color=GOLD_DEEP,
        headwear="kirita",
        headwear_color=EMBER,
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        armlet="gold",
        trim=GOLD_LIGHT,
        view=view,
        facing=facing,
        arms=arms,
        expression="wrathful",
        muscle=0.65,
        halo=True,
        **kw,
    )
    ch.third_eye(fig)
    ch.tripundra(fig)
    return fig


# ---------------------------------------------------------------------------
# 1. yagna_court_daksha_frame
# ---------------------------------------------------------------------------
def yagna_court_daksha_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                             uid: Optional[str] = None) -> str:
    """Daksha in the grand Yagna Shala hall with flickering sacred fire, god-rays & lip-sync."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "yc")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    rays = fx_frm.sanctum_god_rays(w, h, t=p, rays=6, tone="golden_hour", uid=f"{u}_ray",
                                   focal_x=0.5, focal_y=0.38, face_safe=True)
    embers = fx_frm.battle_embers(w, h, t=p, count=18, seed=14, uid=f"{u}_emb",
                                  focal_x=0.5, focal_y=0.65, face_safe=True)
    fire_svg = _flickering_yagna_fire(
        w * (0.28 if is_land else 0.5),
        h * (0.83 if is_land else 0.85),
        scale=(0.72 if is_land else 0.78) * (min(w, h) / 720.0),
        phase=p,
        uid=u,
    )

    pose_d = lie.living_idle_pose_dict(
        mode="divine_breath", phase=p, view="3/4", blink=True, speaking=True, mudra="abhaya"
    )
    vis = pose_d.get("viseme", "ah")
    daksha = _make_daksha(
        f"{u}_dak", view="3/4", facing=1, em="proud",
        arms=(
            ch.Arm("L", upper=24 + 4 * math.sin(p * math.tau), fore=52, hand="open"),
            ch.Arm("R", upper=-22 - 6 * math.sin(p * math.tau), fore=-48, hand="open"),
        ),
        pose_dict=pose_d, viseme=vis, blink=pose_d.get("blink_primary", False),
    )
    sc = (0.36 if is_land else 0.48) * (h / 1280.0 if not is_land else h / 720.0)
    dx = w * (0.56 if is_land else 0.50)
    dy = h * (0.58 if is_land else 0.62) + pose_d.get("breath_dy", 0.0) * 0.4
    daksha.place(dx, dy, scale=sc)

    bg_all = f"{bg_set}{rays}{fire_svg}"
    fg_all = f"{embers}{fg_set}"
    return ch.scene([daksha], bg=bg_all, fg=fg_all, w=w, h=h)


# ---------------------------------------------------------------------------
# 2. daksha_goat_hook_frame
# ---------------------------------------------------------------------------
def daksha_goat_hook_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                           uid: Optional[str] = None) -> str:
    """Dramatic hook reveal of goat-headed Daksha over warm crimson-gold radial darshan rays."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "gh")
    is_land = w >= h

    gid = f"{u}_rad"
    cx, cy = w * 0.5, h * 0.45
    bg_parts = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="45%" r="65%">'
        f'<stop offset="0%" stop-color="{SAFFRON}"/>'
        f'<stop offset="42%" stop-color="{CRIMSON}"/>'
        f'<stop offset="100%" stop-color="{CRIMSON_DEEP}"/>'
        f'</radialGradient></defs>',
        f'<rect width="{w}" height="{h}" fill="url(#{gid})" stroke="none"/>',
    ]
    # Warm radial darshan beams
    n_rays = 16
    rot_off = p * 8.0
    max_r = max(w, h) * 0.95
    for i in range(n_rays):
        a0 = math.radians(i * (360.0 / n_rays) + rot_off)
        a1 = math.radians(i * (360.0 / n_rays) + 10.0 + rot_off)
        x1, y1 = cx + max_r * math.cos(a0), cy + max_r * math.sin(a0)
        x2, y2 = cx + max_r * math.cos(a1), cy + max_r * math.sin(a1)
        bg_parts.append(
            f'<polygon points="{cx:.1f},{cy:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="{GOLD_LIGHT}" opacity="0.16" stroke="none"/>'
        )
    # Dark warm floor band
    bg_parts.append(
        f'<rect x="0" y="{h*0.79:.1f}" width="{w}" height="{h*0.21+2:.1f}" fill="{INK}" opacity="0.55" stroke="none"/>'
    )

    fx_cy = h * (0.60 if is_land else 0.62)
    sc_tmp = (0.38 if is_land else 0.50) * (h / 720.0 if is_land else h / 1280.0)
    darshan = fx_div.divine_lotus_darshan_rays(
        cx, fx_cy - 435 * sc_tmp, t=p, radius=min(w, h) * 0.36, style="brahmastra", view="front", uid=f"{u}_dlr", face_safe=True
    )
    embers = fx_frm.battle_embers(w, h, t=p, count=16, seed=7, uid=f"{u}_emb", face_safe=True)

    fig, needs_overlay = _make_daksha_goat_body(f"{u}_dg", view="front", facing=1)
    sc = (0.38 if is_land else 0.50) * (h / 720.0 if is_land else h / 1280.0)
    fx, fy = w * 0.5, h * (0.60 if is_land else 0.62)
    fig.place(fx, fy, scale=sc)

    overlay = _goat_head_overlay(fx, fy - 438 * sc, sc * 1.18, u, tears=False, phase=p) if needs_overlay else ""
    return ch.scene([fig], bg="".join(bg_parts) + darshan, fg=overlay + embers, w=w, h=h)


# ---------------------------------------------------------------------------
# 3. excluded_trishul_seat_frame
# ---------------------------------------------------------------------------
def excluded_trishul_seat_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                               uid: Optional[str] = None) -> str:
    """3/4 Daksha gesturing toward the empty golden Trishul throne beside the Yagna fire."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "ets")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    tx = w * (0.28 if is_land else 0.30)
    ty = h * (0.74 if is_land else 0.72)
    ts = (0.48 if is_land else 0.52) * (min(w, h) / 720.0)

    throne_svg = ""
    if myth_thrones is not None and hasattr(myth_thrones, "throne"):
        try:
            thr_raw = myth_thrones.throne(kind="small", colour_accent="shiva", lotus=True, canopy=False)
            throne_svg = f'<g transform="translate({tx:.1f},{ty:.1f}) scale({ts:.3f})">{thr_raw}</g>'
        except Exception:
            throne_svg = ""
    if not throne_svg:
        # 3D-perspective golden-mahogany throne fallback
        throne_svg = (
            f'<g transform="translate({tx:.1f},{ty:.1f}) scale({ts*3.2:.3f})">'
            f'<rect x="-58" y="-92" width="116" height="96" rx="18" fill="#5e321e" stroke="{INK}" stroke-width="3.2"/>'
            f'<rect x="-46" y="-80" width="92" height="72" rx="12" fill="{CRIMSON_DEEP}" stroke="{GOLD}" stroke-width="2.5"/>'
            f'<ellipse cx="0" cy="4" rx="64" ry="20" fill="{OCHRE}" stroke="{INK}" stroke-width="2.8"/>'
            f'</g>'
        )
    # Glowing empty Trishul emblem carved on the throne backrest
    trishul_glow = 0.78 + 0.18 * math.sin(p * math.tau)
    trishul_svg = (
        f'<g transform="translate({tx:.1f},{ty - 95*ts:.1f}) scale({ts*1.8:.2f})" opacity="{trishul_glow:.2f}">'
        f'<path d="M0,44 L0,-44 M-22,-14 Q-24,-34 -12,-42 M22,-14 Q24,-34 12,-42 M-22,-14 Q0,-4 22,-14" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-46" r="4.5" fill="{GOLD_LIGHT}"/>'
        f'</g>'
    )

    fire_svg = _flickering_yagna_fire(
        w * (0.48 if is_land else 0.52),
        h * (0.82 if is_land else 0.80),
        scale=0.68 * (min(w, h) / 720.0),
        phase=p,
        uid=u,
    )

    pose_d = lie.living_idle_pose_dict(mode="divine_breath", phase=p, view="3/4", speaking=True)
    daksha = _make_daksha(
        f"{u}_dak", view="3/4", facing=-1, em="proud",
        arms=(
            ch.Arm("L", upper=34 + 6 * math.sin(p * math.tau), fore=68, hand="point"),
            ch.Arm("R", upper=22, fore=48, hand="open"),
        ),
        pose_dict=pose_d, viseme=pose_d.get("viseme", "eh"), mouth="frown",
    )
    sc = (0.35 if is_land else 0.44) * (h / 720.0 if is_land else h / 1280.0)
    daksha.place(w * (0.68 if is_land else 0.70), h * (0.60 if is_land else 0.64), scale=sc)

    return ch.scene([daksha], bg=f"{bg_set}{throne_svg}{trishul_svg}{fire_svg}", fg=fg_set, w=w, h=h)


# ---------------------------------------------------------------------------
# 4. daksha_mocks_sati_frame
# ---------------------------------------------------------------------------
def _kailash_ascetic_medallion(cx: float, cy: float, r: float, phase: float, uid: str) -> str:
    """Ornate golden-bordered Kailash Ascetic Vision Medallion (replaces broken nose/glasses)."""
    gid = f"{uid}_med"
    halo_op = 0.55 + 0.2 * math.sin(phase * math.tau)
    out = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="46%" r="55%">'
        f'<stop offset="0%" stop-color="{CREAM}"/>'
        f'<stop offset="65%" stop-color="#d8c39a"/>'
        f'<stop offset="100%" stop-color="#8c6c4e"/>'
        f'</radialGradient></defs>',
        f'<g id="{uid}_medallion">',
        # Speech pointer toward Daksha
        f'<polygon points="{cx+r*0.35:.1f},{cy+r*0.86:.1f} {cx+r*0.62:.1f},{cy+r*1.26:.1f} '
        f'{cx+r*0.08:.1f},{cy+r*0.95:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>',
        # Outer ornate gold frame
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+10:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{gid})" stroke="{INK}" stroke-width="2.6"/>',
        # Sacred ash & mountain silhouette inside medallion
        f'<path d="M{cx-r*0.86:.1f},{cy+r*0.44:.1f} L{cx-r*0.32:.1f},{cy-r*0.18:.1f} '
        f'L{cx:.1f},{cy+r*0.14:.1f} L{cx+r*0.36:.1f},{cy-r*0.22:.1f} '
        f'L{cx+r*0.86:.1f},{cy+r*0.44:.1f} Z" fill="#a88c70" opacity="0.48" stroke="none"/>',
        # Meditating Shiva silhouette amidst sacred ash & crescent moon
        f'<circle cx="{cx:.1f}" cy="{cy-r*0.06:.1f}" r="{r*0.42:.1f}" fill="{GOLD_LIGHT}" opacity="{halo_op:.2f}" stroke="none"/>',
        # Shiva jata & crescent moon
        f'<ellipse cx="{cx:.1f}" cy="{cy-r*0.38:.1f}" rx="{r*0.14:.1f}" ry="{r*0.11:.1f}" fill="#5b4338" stroke="{INK}" stroke-width="2.0"/>',
        f'<path d="M{cx+r*0.08:.1f},{cy-r*0.44:.1f} A{r*0.10:.1f},{r*0.10:.1f} 0 1,1 {cx+r*0.19:.1f},{cy-r*0.34:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linecap="round"/>',
        # Head & serene seated torso
        f'<circle cx="{cx:.1f}" cy="{cy-r*0.20:.1f}" r="{r*0.17:.1f}" fill="#9eb0c2" stroke="{INK}" stroke-width="2.2"/>',
        f'<path d="M{cx-r*0.07:.1f},{cy-r*0.24:.1f} L{cx+r*0.07:.1f},{cy-r*0.24:.1f}" stroke="{CREAM}" stroke-width="1.6"/>',
        f'<path d="M{cx-r*0.30:.1f},{cy+r*0.42:.1f} Q{cx-r*0.24:.1f},{cy-r*0.02:.1f} {cx:.1f},{cy-r*0.04:.1f} '
        f'Q{cx+r*0.24:.1f},{cy-r*0.02:.1f} {cx+r*0.30:.1f},{cy+r*0.42:.1f} Z" '
        f'fill="#9eb0c2" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>',
        # Rudraksha & lotus seat
        f'<ellipse cx="{cx:.1f}" cy="{cy+r*0.46:.1f}" rx="{r*0.46:.1f}" ry="{r*0.12:.1f}" '
        f'fill="{OCHRE}" stroke="{INK}" stroke-width="2.0"/>',
    ]
    # 8 golden filigree studs around the medallion border
    for i in range(8):
        ang = math.radians(i * 45.0 + phase * 18.0)
        bx = cx + (r + 5.0) * math.cos(ang)
        by = cy + (r + 5.0) * math.sin(ang)
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3.4" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.2"/>')
    out.append('</g>')
    return "".join(out)


def daksha_mocks_sati_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                            uid: Optional[str] = None) -> str:
    """3/4 confrontation: Daksha mocking Shiva while Sati shifts karuna -> raudra + Kailash Vision Medallion."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "dms")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    fire_svg = _flickering_yagna_fire(
        w * 0.50, h * (0.83 if is_land else 0.80),
        scale=0.62 * (min(w, h) / 720.0), phase=p, uid=u
    )

    emo_state = em_morph.interpolate_emotion("karuna", "raudra", p)
    sati_em = "angry" if p > 0.55 else "sad"
    sati = _make_sati(
        f"{u}_sati", view="3/4", facing=1, em=sati_em,
        arms=(
            ch.Arm("L", upper=24, fore=56, hand="fist"),
            ch.Arm("R", upper=28, fore=64, hand="open"),
        ),
        mouth="frown" if p > 0.45 else "neutral",
    )
    pose_d = lie.living_idle_pose_dict(mode="divine_breath", phase=p, view="3/4", speaking=True)
    daksha = _make_daksha(
        f"{u}_dak", view="3/4", facing=-1, em="proud",
        arms=(
            ch.Arm("L", upper=30, fore=82, hand="point"),
            ch.Arm("R", upper=18, fore=44, hand="open"),
        ),
        pose_dict=pose_d, viseme=pose_d.get("viseme", "oh"), mouth="smirk",
    )
    sc = (0.34 if is_land else 0.41) * (h / 720.0 if is_land else h / 1280.0)
    sati.place(w * (0.28 if is_land else 0.27), h * (0.62 if is_land else 0.64), scale=sc)
    daksha.place(w * (0.72 if is_land else 0.73), h * (0.62 if is_land else 0.64), scale=sc)

    med_r = min(w, h) * (0.14 if is_land else 0.145)
    medallion = _kailash_ascetic_medallion(w * 0.50, h * (0.26 if is_land else 0.24), med_r, p, u)

    aura_sati = ""
    if emo_state.get("aura_intensity", 0.0) > 0.35:
        aura_sati = fx_div.aura_flame_ribbons(
            w * (0.28 if is_land else 0.27), h * (0.60 if is_land else 0.60),
            t=p, height=300 * (min(w, h) / 720.0), width=180 * (min(w, h) / 720.0),
            style="tapas_saffron", uid=f"{u}_aur", view="3/4", face_safe=True
        )

    return ch.scene([sati, daksha], bg=f"{bg_set}{fire_svg}{aura_sati}", fg=f"{medallion}{fg_set}", w=w, h=h)


# ---------------------------------------------------------------------------
# 5. sati_yogic_agni_frame
# ---------------------------------------------------------------------------
def sati_yogic_agni_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                          uid: Optional[str] = None) -> str:
    """Sati in padmasana dhyana surrounded by aura_flame_ribbons, Yogic Agni petals & embers."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "sya")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    rays = fx_frm.sanctum_god_rays(w, h, t=p, rays=7, tone="golden_hour", uid=f"{u}_ray", face_safe=True)

    cx, cy = w * 0.50, h * (0.62 if is_land else 0.60)
    auras = fx_div.aura_flame_ribbons(
        cx, cy - 30, t=p,
        height=(340 if is_land else 480) * (min(w, h) / 720.0),
        width=(220 if is_land else 280) * (min(w, h) / 720.0),
        style="tapas_saffron", uid=f"{u}_aur", view="front", face_safe=True
    )

    # Blooming Yogic Agni lotus petals around Sati's padmasana seat
    petals = [f'<g id="{u}_lotus_agni">']
    n_pet = 9
    pr = min(w, h) * (0.24 if is_land else 0.28)
    for i in range(n_pet):
        ang = math.radians(-165 + i * (150.0 / (n_pet - 1)))
        px = cx + pr * math.cos(ang)
        py = cy + 30 + pr * 0.72 * math.sin(ang)
        rot = math.degrees(ang) + 90.0
        sc_p = 0.85 + 0.15 * math.sin(p * math.tau + i)
        petals.append(
            f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f}) scale({sc_p:.2f})">'
            f'<path d="M0,-38 Q22,-12 14,18 L0,24 L-14,18 Q-22,-12 0,-38 Z" '
            f'fill="{EMBER}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M0,-26 Q11,-8 7,12 L0,16 L-7,12 Q-11,-8 0,-26 Z" fill="{GOLD_LIGHT}" stroke="none"/>'
            f'</g>'
        )
    petals.append('</g>')

    sati = _make_sati(
        f"{u}_sati", view="front", facing=1, em="serene", pose="padmasana",
        eyes="closed", mouth="neutral", blink=True
    )
    sc = (0.36 if is_land else 0.46) * (h / 720.0 if is_land else h / 1280.0)
    sati.place(cx, cy + 20, scale=sc)

    embers = fx_frm.battle_embers(w, h, t=p, count=26, seed=21, uid=f"{u}_emb", face_safe=True)
    return ch.scene([sati], bg=f"{bg_set}{rays}{auras}{''.join(petals)}", fg=f"{embers}{fg_set}", w=w, h=h)


# ---------------------------------------------------------------------------
# 6. shiva_kailash_jata_slam_frame
# ---------------------------------------------------------------------------
def shiva_kailash_jata_slam_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                                  uid: Optional[str] = None) -> str:
    """4-arm wrathful Shiva on Kailash summit slamming a blazing golden-amber jata bolt."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "skj")
    is_land = w >= h

    sky = _starry_cosmos_bg(w, h, p, u, seed=31)
    kailash = myth_backdrops.kailash_summit(w, h)

    sh_x, sh_y = w * 0.50, h * (0.44 if is_land else 0.43)
    slam_x, slam_y = w * (0.58 if is_land else 0.54), h * (0.82 if is_land else 0.79)

    shiva = _make_shiva(
        f"{u}_sh", view="front", em="wrathful",
        arms=(
            ch.Arm("L", upper=-54, fore=-88, hand="open"),
            ch.Arm("R", upper=-58, fore=-92, hand="fist"),
            ch.Arm("L", upper=46, fore=120, hand="fist", hold="trishula", dy=-10),
            ch.Arm("R", upper=34, fore=72, hand="fist", dy=-10),
        ),
    )
    sc = (0.33 if is_land else 0.40) * (h / 720.0 if is_land else h / 1280.0)
    shiva.place(sh_x, sh_y, scale=sc)

    # Blazing golden-amber jata lightning bolt arc from Shiva's raised hand down to impact
    arc_x0, arc_y0 = sh_x + 68 * sc * 2.2, sh_y - 110 * sc * 2.2
    bolt_fx = fx_div.indra_vajra_brush_arc(
        arc_x0, arc_y0, slam_x, slam_y, t=p, width=44.0, curve=0.22, view="front", uid=f"{u}_vaj"
    )
    bolt_core = (
        f'<path d="M{arc_x0:.1f},{arc_y0:.1f} Q{slam_x+52:.1f},{(arc_y0+slam_y)*0.48:.1f} '
        f'{slam_x:.1f},{slam_y:.1f}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="6.5" stroke-linecap="round"/>'
    )
    shock = fx_imp.ground_shockwave_debris(slam_x, slam_y, t=p, scale=1.05, tone="sandstone", uid=f"{u}_shk", view="3/4")
    debris = fx_imp.yutapon_debris_burst(slam_x, slam_y, t=p, scale=0.95, tone="terracotta", view="3/4", count=14, uid=f"{u}_yut")
    polarity = fx_sak.sakuga_polarity_impact_frame(w=w, h=h, cx=slam_x, cy=slam_y, phase=p, intensity=0.28, uid=f"{u}_pol")

    return ch.scene([shiva], bg=f"{sky}{kailash}{polarity}{shock}", fg=f"{bolt_fx}{bolt_core}{debris}", w=w, h=h)


# ---------------------------------------------------------------------------
# 7. virabhadra_storms_yagna_frame
# ---------------------------------------------------------------------------
def virabhadra_storms_yagna_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                                  uid: Optional[str] = None) -> str:
    """Fierce 4-arm Virabhadra storming the Yagna Shala with Agni slash, debris & falling crown."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "vsy")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    foc = fx_frm.focus_lines(w, h, t=p, focal_x=0.5, focal_y=0.48, density=48, tone="ink_amber", uid=f"{u}_foc")

    vx, vy = w * 0.50, h * (0.58 if is_land else 0.59)
    vira = _make_virabhadra(f"{u}_vb", view="3/4", facing=1, phase=p)
    sc = (0.37 if is_land else 0.47) * (h / 720.0 if is_land else h / 1280.0)
    vira.place(vx, vy, scale=sc)

    slash = fx_brush.render_brushwork_slash_svg(
        style="agni_fire_breath_slash", phase=p, view="side", width=w, height=h, uid=f"{u}_agb", face_safe=True
    )
    cubes = fx_sak.yutapon_debris_cubes(
        w=w, h=h, cx=vx, cy=h * 0.78, phase=p, count=14, scale=0.95, style="sandstone", uid=f"{u}_cub", view="3/4"
    )
    shock = fx_imp.ground_shockwave_debris(vx, h * 0.80, t=p, scale=1.0, tone="terracotta", uid=f"{u}_shk", view="3/4")

    # Daksha's falling golden crown spinning through the air
    cr_x = w * (0.78 if is_land else 0.76)
    cr_y = h * (0.28 + 0.14 * _e3(p))
    cr_rot = 25.0 + p * 65.0
    crown_svg = (
        f'<g transform="translate({cr_x:.1f},{cr_y:.1f}) rotate({cr_rot:.1f}) scale({0.85*(min(w,h)/720.0):.2f})">'
        f'<path d="M-26,14 L-18,-36 L0,-54 L18,-36 L26,14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<rect x="-28" y="8" width="56" height="12" rx="4" fill="{GOLD_LIGHT}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-16" r="5" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.6"/>'
        f'</g>'
    )

    return ch.scene([vira], bg=f"{bg_set}{foc}{shock}", fg=f"{slash}{cubes}{crown_svg}{fg_set}", w=w, h=h)


# ---------------------------------------------------------------------------
# 8. shiva_restores_daksha_frame
# ---------------------------------------------------------------------------
def shiva_restores_daksha_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                                uid: Optional[str] = None) -> str:
    """Shiva (abhaya mudra) beside humbled goat-headed Daksha in darshan rays & boon rings."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "srd")
    is_land = w >= h

    bg_set, fg_set = _yajna_set(w, h, tod="golden_hour")
    cx, cy = w * 0.50, h * 0.44
    darshan = fx_div.divine_lotus_darshan_rays(
        cx, cy, t=p, radius=min(w, h) * 0.45, style="brahmastra", view="3/4", uid=f"{u}_dlr", face_safe=True
    )
    boon = fx_cos.celestial_boon_rings(
        w * (0.64 if is_land else 0.66), h * (0.48 if is_land else 0.48),
        t=p, radius=min(w, h) * 0.16, tone="saffron_gold", uid=f"{u}_bon", view="3/4", face_safe=True
    )

    shiva = _make_shiva(
        f"{u}_sh", view="3/4", facing=1, em="calm",
        arms=(
            ch.Arm("L", upper=24, fore=46, hand="open"),
            ch.Arm("R", upper=-18, fore=-108, hand="abhaya"),
            ch.Arm("L", upper=58, fore=150, hand="fist", hold="trishula", dy=-10),
            ch.Arm("R", upper=58, fore=150, hand="fist", hold="damaru", dy=-10),
        ),
    )
    dak_g, needs_overlay = _make_daksha_goat_body(f"{u}_dg", view="3/4", facing=-1)

    sc_sh = (0.35 if is_land else 0.43) * (h / 720.0 if is_land else h / 1280.0)
    sc_dk = sc_sh * 0.88
    shiva.place(w * (0.34 if is_land else 0.32), h * (0.60 if is_land else 0.62), scale=sc_sh)
    gx, gy = w * (0.68 if is_land else 0.70), h * (0.63 if is_land else 0.65)
    dak_g.place(gx, gy, scale=sc_dk)

    overlay = _goat_head_overlay(gx, gy - 435 * sc_dk, sc_dk * 1.15, u, tears=True, phase=p) if needs_overlay else ""
    return ch.scene([shiva, dak_g], bg=f"{bg_set}{darshan}{boon}", fg=f"{overlay}{fg_set}", w=w, h=h)


# ---------------------------------------------------------------------------
# 9. shiva_carrying_sati_cosmos_frame
# ---------------------------------------------------------------------------
def shiva_carrying_sati_cosmos_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                                     uid: Optional[str] = None) -> str:
    """Sorrowful Shiva striding/floating through stormy cosmic skies cradling Sati gently."""
    p = _safe_phase(phase)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "scs")
    is_land = w >= h

    sky = _starry_cosmos_bg(w, h, p, u, seed=45)
    c1 = fx_ghibli.render_ghibli_cloud_bloom_svg(
        cx=w * 0.18, cy=h * 0.28, radius=min(w, h) * 0.24, phase=p, style="storm_cloud", uid=f"{u}_c1"
    )
    c2 = fx_ghibli.render_ghibli_cloud_bloom_svg(
        cx=w * 0.84, cy=h * 0.70, radius=min(w, h) * 0.26, phase=p, style="storm_cloud", uid=f"{u}_c2"
    )

    flight_pd = cf.flight_pose_dict(mode="soar_glide", phase=p, view="front", canon="shiva")
    bob_y = flight_pd.get("bob_dy", 0.0) * 0.35

    shiva = _make_shiva(
        f"{u}_sh", view="front", em="sad",
        arms=(
            ch.Arm("L", upper=22, fore=82, hand="open"),
            ch.Arm("R", upper=22, fore=82, hand="open"),
            ch.Arm("L", upper=46, fore=112, hand="open", dy=-10),
            ch.Arm("R", upper=46, fore=112, hand="open", dy=-10),
        ),
        pose_dict=flight_pd,
    )
    sc = (0.36 if is_land else 0.44) * (h / 720.0 if is_land else h / 1280.0)
    sx, sy = w * 0.50, h * (0.56 if is_land else 0.58) + bob_y
    shiva.place(sx, sy, scale=sc)

    # Billowing cosmic uttariya & sacred Sati cradled gently across Shiva's arms
    cr_y = sy + 165 * sc
    sati_len = 285 * sc * 1.4
    sway = math.sin(p * math.tau) * 10.0 * sc
    cradled_sati = (
        f'<g id="{u}_cradled_sati">'
        # Billowing saffron-crimson uttariya ribbons
        f'<path d="M{sx-sati_len*0.45:.1f},{cr_y+28*sc:.1f} Q{sx-sati_len*0.75:.1f},{cr_y+88*sc+sway:.1f} '
        f'{sx-sati_len*0.92:.1f},{cr_y+145*sc:.1f}" fill="none" stroke="{SAFFRON}" stroke-width="{10*sc:.1f}" stroke-linecap="round"/>'
        # Sati draped Banarasi crimson-gold body
        f'<ellipse cx="{sx:.1f}" cy="{cr_y:.1f}" rx="{sati_len*0.52:.1f}" ry="{38*sc*1.4:.1f}" '
        f'fill="{CRIMSON}" stroke="{INK}" stroke-width="{3.0*sc:.1f}"/>'
        f'<path d="M{sx-sati_len*0.35:.1f},{cr_y-22*sc:.1f} Q{sx:.1f},{cr_y+22*sc:.1f} {sx+sati_len*0.38:.1f},{cr_y-16*sc:.1f}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{4.5*sc:.1f}"/>'
        # Sati peaceful head & golden mukuta resting on Shiva's right arm
        f'<circle cx="{sx-sati_len*0.48:.1f}" cy="{cr_y-10*sc:.1f}" r="{34*sc*1.3:.1f}" '
        f'fill="#e4b386" stroke="{INK}" stroke-width="{2.8*sc:.1f}"/>'
        f'<path d="M{sx-sati_len*0.56:.1f},{cr_y-18*sc:.1f} Q{sx-sati_len*0.48:.1f},{cr_y-14*sc:.1f} {sx-sati_len*0.42:.1f},{cr_y-18*sc:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="{2.0*sc:.1f}" stroke-linecap="round"/>'
        f'<path d="M{sx-sati_len*0.64:.1f},{cr_y-28*sc:.1f} L{sx-sati_len*0.82:.1f},{cr_y-10*sc:.1f} L{sx-sati_len*0.62:.1f},{cr_y+10*sc:.1f} Z" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="{2.2*sc:.1f}" stroke-linejoin="round"/>'
        f'</g>'
    )
    # Warm tear glints on Shiva's cheeks
    tears = (
        f'<circle cx="{sx-22*sc:.1f}" cy="{sy-290*sc:.1f}" r="{4.2*sc:.1f}" fill="{TEAR_CREAM}" stroke="none"/>'
        f'<circle cx="{sx+22*sc:.1f}" cy="{sy-290*sc:.1f}" r="{4.2*sc:.1f}" fill="{TEAR_CREAM}" stroke="none"/>'
    )

    return ch.scene([shiva], bg=f"{sky}{c1}{c2}", fg=f"{cradled_sati}{tears}", w=w, h=h)


# ---------------------------------------------------------------------------
# 10. shakti_peethas_bharat_map_frame
# ---------------------------------------------------------------------------
_INDIA_RINGS_CACHE: Optional[List[List[List[float]]]] = None


def _load_india_rings() -> List[List[List[float]]]:
    global _INDIA_RINGS_CACHE
    if _INDIA_RINGS_CACHE is not None:
        return _INDIA_RINGS_CACHE
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(here, "data", "india_rings.json")
    with open(path, "r", encoding="utf-8") as f:
        _INDIA_RINGS_CACHE = json.load(f)
    return _INDIA_RINGS_CACHE


# 51 canonical Shakti Peetha (lon, lat) coordinates across Bharat
_SHAKTI_PEETHAS_51: List[Tuple[float, float]] = [
    (69.1, 23.6), (70.4, 21.5), (72.9, 24.3), (73.4, 22.5), (74.6, 26.5),
    (75.8, 26.9), (76.7, 29.9), (75.5, 31.3), (76.2, 32.1), (74.9, 32.9),
    (75.3, 34.1), (77.2, 28.6), (77.7, 27.5), (78.0, 27.2), (78.2, 29.9),
    (79.1, 29.4), (80.9, 26.8), (81.8, 25.4), (82.9, 25.3), (82.6, 25.1),
    (83.3, 26.7), (84.0, 25.5), (85.0, 24.8), (85.1, 25.6), (86.4, 24.5),
    (87.7, 23.9), (87.8, 23.2), (88.3, 22.5), (88.1, 22.0), (88.4, 23.4),
    (88.6, 24.1), (89.1, 25.2), (89.5, 26.5), (91.7, 26.1), (92.2, 25.3),
    (91.3, 23.5), (86.3, 20.8), (85.8, 19.8), (83.3, 17.7), (82.2, 17.1),
    (80.6, 16.5), (78.9, 16.0), (77.9, 15.8), (79.6, 13.7), (79.7, 12.8),
    (79.1, 10.8), (78.1, 9.9), (77.5, 8.1), (76.6, 10.8), (75.8, 11.2),
    (74.2, 16.7),
]


def shakti_peethas_bharat_map_frame(phase: float = 0.5, width: int = 720, height: int = 1280,
                                    uid: Optional[str] = None,
                                    progress: Optional[float] = None) -> str:
    """Warm-parchment Bharat map from data/india_rings.json with 51 blooming lotus beacons."""
    p = _safe_phase(phase)
    prog = p if progress is None else _safe_phase(progress, p)
    w, h = _safe_dim(width, 720), _safe_dim(height, 1280)
    u = _uid(uid, "sp")

    sky = _starry_cosmos_bg(w, h, p, u, seed=51)
    god_rays = fx_ghibli.render_divine_god_rays_svg(
        width=w, height=h, phase=p, ray_count=7, mote_count=20, intensity=0.8, uid=f"{u}_gdr"
    )

    rings = _load_india_rings()
    lon_min, lon_max = 68.0, 97.6
    lat_min, lat_max = 6.5, 37.2
    pad_x = w * 0.08
    pad_y = h * 0.14
    avail_w = w - 2.0 * pad_x
    avail_h = h - 2.0 * pad_y
    scale = min(avail_w / (lon_max - lon_min), avail_h / (lat_max - lat_min))
    map_w = (lon_max - lon_min) * scale
    map_h = (lat_max - lat_min) * scale
    ox = (w - map_w) * 0.5
    oy = (h - map_h) * 0.5 + h * 0.03

    def _proj(lon: float, lat: float) -> Tuple[float, float]:
        return ox + (lon - lon_min) * scale, oy + (lat_max - lat) * scale

    gid = f"{u}_mapg"
    map_parts = [
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{CREAM}"/>'
        f'<stop offset="55%" stop-color="{PARCHMENT}"/>'
        f'<stop offset="100%" stop-color="#d4b47c"/>'
        f'</linearGradient></defs>'
    ]
    for ring in rings:
        pts = " ".join(f"{_proj(pt[0], pt[1])[0]:.1f},{_proj(pt[0], pt[1])[1]:.1f}" for pt in ring[::2])
        map_parts.append(
            f'<polygon points="{pts}" fill="url(#{gid})" stroke="{INK_SOFT}" stroke-width="2.2" stroke-linejoin="round"/>'
        )

    # 51 sequential blooming golden-vermilion lotus beacons
    active_float = prog * len(_SHAKTI_PEETHAS_51)
    beacons = [f'<g id="{u}_beacons">']
    for idx, (lon, lat) in enumerate(_SHAKTI_PEETHAS_51):
        bx, by = _proj(lon, lat)
        local_t = max(0.0, min(1.0, active_float - idx))
        if local_t <= 0.02:
            continue
        pulse = 1.0 + 0.18 * math.sin(p * math.tau * 2.0 + idx * 0.5)
        r_glow = 9.0 * local_t * pulse
        r_core = 3.8 * local_t
        beacons.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r_glow:.1f}" fill="{GOLD_LIGHT}" opacity="{0.42*local_t:.2f}" stroke="none"/>'
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r_core:.1f}" fill="{VERMILION}" stroke="{GOLD_LIGHT}" stroke-width="1.4"/>'
        )
    beacons.append('</g>')

    return ch.scene([], bg=f"{sky}{god_rays}{''.join(map_parts)}", fg="".join(beacons), w=w, h=h)
