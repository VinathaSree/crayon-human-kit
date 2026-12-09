#!/usr/bin/env python3
"""arrow_chariot_aerial_duel_fx.py — Chariot-to-Chariot & Aerial Dual-Archer Set-Piece Module.

Production SVG visual-effects and set-piece composition module for Kit v79.0.0
(`kit_v79.0.0_cinema_satsuei_and_p0_p1_hardened_studio`).

Mythological Research & Iconographic Grounding
----------------------------------------------
1. **Kurukshetra Chariot-to-Chariot Archery Duel (Mahabharata, Karna Parva, Day 17)**:
   - **Arjuna** rides the white-steed Pandava war *ratha* gifted by Agni, flying the
     blazing *Kapi-dhwaja* (Hanuman banner), driven by Krishna (*Parthasarathi*),
     unleashing golden solar streams from the curved **Gandiva** bow (`divine_gold`).
   - **Karna** charges in his gilded crimson-and-bronze Kaurava war chariot flying the
     *Naga-dhwaja*, unleashing blazing vermilion-saffron *Suryastra* / *Bhargavastra*
     volleys from the **Vijaya** bow (`solar_vermilion`).
   - Opposing parabolic arrow streams weave across a dust-swept golden-hour Kurukshetra
     plain, colliding in mid-air arrow-on-arrow spark bursts, banner-piercing grazes,
     chariot-prow/shield deflection arcs, and swirling wheel & hoof dust billows.

2. **Lanka Sky Aerial Archery Duel (Ramayana, Yuddha Kanda)**:
   - **Rama** hovers amid sunlit warm-parchment Ghibli cumulus banks atop a luminous
     golden wind-mandala, loosing sweeping curved **Brahmastra** solar-gold volleys
     from the **Kodanda** bow (`brahmastra`).
   - **Ravana** (*Dashagriva*) looms across the high-altitude sky atop a billowing
     twilight-plum Asura storm-cloud crest, answering with curving vermilion-plum
     **Asurastra** volleys (`asurastra`).
   - Sweeping curved elemental arrow streams punch glowing elliptical wind-tunnels
     through layered cloud banks with dramatic diagonal camera energy and a central
     cosmic shockwave clash — with zero border clipping.

3-View Perspective Parity (`DUEL_VIEWS`)
----------------------------------------
  - ``"side"``  : Classic wide lateral tableau (left-vs-right opposing confrontation).
  - ``"3/4"``   : Diagonal 2.5D depth staging (foreground-left vs mid-background-right
                  with foreshortened parabolic arrow streams & depth scaling).
  - ``"front"`` : Symmetrical head-on high-impact perspective with converging radial
                  arrow volleys and central mid-air starburst clashes.

Public API
----------
  - ``chariot_archery_duel_frame(...) -> str``
  - ``aerial_archery_duel_frame(...) -> str``
  - ``DUEL_VIEWS``
  - ``ASTRA_PALETTES``
  - ``ARCHER_PRESETS``
  - ``USAGE_NOTES``

Palette Policy
--------------
100% Shin-chan warm-crayon storybook palette hygiene: zero pure black, zero pure
white, zero neon RGB, and zero cold cyan (H 175-205, S>0.55).
"""

from __future__ import annotations

import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

__version__ = "96.0.0"
KIT_VERSION = "96.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "DUEL_VIEWS",
    "ASTRA_PALETTES",
    "ARCHER_PRESETS",
    "USAGE_NOTES",
    "chariot_archery_duel_frame",
    "aerial_archery_duel_frame",
    "aerial_chariot_duel_40_60_frame",
]

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE TOKENS (100% palette_audit --strict-fx safe)
# ---------------------------------------------------------------------------

_INK = "#2b1d14"
_INK_DEEP = "#34221a"
_INK_SOFT = "#5a4232"
_PLUM_DARK = "#3d2638"
_PLUM_MID = "#6b415e"
_PLUM_LIGHT = "#946482"
_INDIGO_WARM = "#3c4b66"
_AZURE_WARM = "#5b7996"

_PARCHMENT = "#f4ead6"
_CREAM_LIGHT = "#faf3e3"
_CREAM_GOLD = "#f7e6b7"
_CLOUD_TOP = "#f6ebd4"
_CLOUD_MID = "#e9d7b8"
_CLOUD_SHADOW = "#cbb294"
_CLOUD_DEEP = "#a58772"

_GOLD_BRIGHT = "#e8b84b"
_GOLD_SOLAR = "#f0c965"
_GOLD_DEEP = "#b8822b"
_SAFFRON = "#e08434"
_AMBER = "#d99238"
_OCHRE_DUST = "#d6b07a"
_OCHRE_MID = "#bc8e58"
_SIENNA_GROUND = "#9e6b43"
_UMBER_GROUND = "#734b30"

_VERMILION = "#d45338"
_CRIMSON = "#a6362c"
_CORAL_DUSK = "#d98262"
_PEACH_SKY = "#edd0a6"
_EMBER_ORANGE = "#e06d38"

_SAGE_WIND = "#8ba888"
_CELADON_SOFT = "#b8ccb0"
_TAN_SKIN = "#d49a6a"

_HORSE_CREAM = "#f1e4cb"
_HORSE_CREAM_SHADE = "#d8c3a0"
_HORSE_BAY = "#874f33"
_HORSE_BAY_SHADE = "#5e3422"
_HORSE_DARK = "#523532"
_HORSE_DARK_SHADE = "#3a2424"
_WOOD_WARM = "#8f5c38"
_WOOD_DARK = "#5c3923"
_BRONZE_MID = "#a9723b"
_BRONZE_DARK = "#6e4626"
_SHADOW_EARTH = "#523624"

DUEL_VIEWS: Tuple[str, ...] = ("side", "3/4", "front", "aerial_40", "aerial_60")

ASTRA_PALETTES: Dict[str, Dict[str, str]] = {
    "divine_gold": {
        "core": _CREAM_GOLD,
        "shaft": _GOLD_SOLAR,
        "glow": _GOLD_BRIGHT,
        "trail": _SAFFRON,
        "spark": _AMBER,
        "ring": _GOLD_DEEP,
        "ink": _INK,
    },
    "solar_vermilion": {
        "core": _CREAM_LIGHT,
        "shaft": _EMBER_ORANGE,
        "glow": _VERMILION,
        "trail": _CRIMSON,
        "spark": _SAFFRON,
        "ring": _VERMILION,
        "ink": _INK_DEEP,
    },
    "brahmastra": {
        "core": _CREAM_LIGHT,
        "shaft": _GOLD_SOLAR,
        "glow": _AMBER,
        "trail": _GOLD_BRIGHT,
        "spark": _CREAM_GOLD,
        "ring": _SAFFRON,
        "ink": _INK,
    },
    "asurastra": {
        "core": _PEACH_SKY,
        "shaft": _VERMILION,
        "glow": _PLUM_MID,
        "trail": _CRIMSON,
        "spark": _EMBER_ORANGE,
        "ring": _PLUM_DARK,
        "ink": _PLUM_DARK,
    },
    "agni_fire": {
        "core": _CREAM_GOLD,
        "shaft": _EMBER_ORANGE,
        "glow": _VERMILION,
        "trail": _SAFFRON,
        "spark": _GOLD_SOLAR,
        "ring": _CRIMSON,
        "ink": _INK,
    },
    "vayu_wind": {
        "core": _CREAM_LIGHT,
        "shaft": _CELADON_SOFT,
        "glow": _SAGE_WIND,
        "trail": _CLOUD_MID,
        "spark": _CREAM_GOLD,
        "ring": _SAGE_WIND,
        "ink": _INK_SOFT,
    },
    "indra_thunder": {
        "core": _CREAM_GOLD,
        "shaft": _AZURE_WARM,
        "glow": _GOLD_SOLAR,
        "trail": _INDIGO_WARM,
        "spark": _GOLD_BRIGHT,
        "ring": _AZURE_WARM,
        "ink": _INK,
    },
    "maya_shadow": {
        "core": _PEACH_SKY,
        "shaft": _PLUM_LIGHT,
        "glow": _PLUM_MID,
        "trail": _PLUM_DARK,
        "spark": _CORAL_DUSK,
        "ring": _PLUM_MID,
        "ink": _PLUM_DARK,
    },
}

ARCHER_PRESETS: Dict[str, Dict[str, Any]] = {
    "arjuna": {
        "module": "myth_cast",
        "fn": "arjuna",
        "faction": "pandava_gold",
        "banner_emblem": "hanuman",
        "charioteer": "krishna",
        "default_astra": "divine_gold",
        "tunic": _SAFFRON,
        "crown": _GOLD_BRIGHT,
    },
    "karna": {
        "module": "myth_cast",
        "fn": "karna",
        "faction": "kaurava_crimson",
        "banner_emblem": "naga",
        "charioteer": None,
        "default_astra": "solar_vermilion",
        "tunic": _CRIMSON,
        "crown": _GOLD_DEEP,
    },
    "rama": {
        "module": "myth_gods",
        "fn": "rama",
        "faction": "rama_saffron",
        "banner_emblem": "garuda",
        "charioteer": None,
        "default_astra": "brahmastra",
        "tunic": _GOLD_SOLAR,
        "crown": _GOLD_BRIGHT,
    },
    "ravana": {
        "module": "myth_cast",
        "fn": "ravana",
        "faction": "asura_bronze",
        "banner_emblem": "serpent",
        "charioteer": None,
        "default_astra": "asurastra",
        "tunic": _PLUM_MID,
        "crown": _GOLD_DEEP,
    },
    "krishna": {
        "module": "myth_gods",
        "fn": "krishna",
        "faction": "pandava_gold",
        "banner_emblem": "garuda",
        "charioteer": None,
        "default_astra": "divine_gold",
        "tunic": _GOLD_SOLAR,
        "crown": _GOLD_BRIGHT,
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Kurukshetra chariot-to-chariot archery duels (Arjuna vs Karna, Bhishma vs Arjuna) where two opposing 2.5D 4-horse war chariots exchange criss-crossing parabolic streams of golden and vermilion arrows.",
        "Ramayana and Devasura high-altitude aerial archery duels (Rama vs Ravana, Indrajit sky battles) amidst warm-parchment Ghibli cloud banks with curved elemental arrow volleys punching glowing wind-tunnels through clouds.",
        "Climax battle beats requiring mid-air arrow-on-arrow spark bursts, banner-piercing and shield/prow deflection flares, and swirling wheel/hoof dust billows.",
        "Multi-view storytelling across 'side', '3/4', and 'front' perspectives with zero border clipping and full warm-crayon palette compliance.",
    ],
    "avoid_when": [
        "Close-up facial dialogue or quiet emotional exchanges (use emotion_morph.py or human_face_control.py).",
        "Single-archer multiplying arrow volleys without an opposing duelist (use arrow_multiply_fx.py).",
        "Melee mace, sword, or hand-to-hand combat (use mace_seismic_fx.py, weapon_blades.py, or fist_fight_combat.py).",
    ],
    "narration_beats": [
        "Beat 1 (phase 0.00-0.22, Charge & Draw): War chariots surge through swirling ochre dust or celestial archers ascend above Ghibli cloud banks, drawing Gandiva/Vijaya or Kodanda/Asura bows as astra energy gathers.",
        "Beat 2 (phase 0.22-0.55, Criss-Crossing Volleys): Multi-echelon parabolic golden and vermilion arrow streams arc across the battlefield or punch luminous wind-tunnels through layered cloud billows.",
        "Beat 3 (phase 0.55-0.82, Mid-Air Clash & Deflection): Opposing arrows collide mid-air in blazing starburst shockwaves while grazing shafts trigger banner-piercing and chariot-prow/shield deflection sparks.",
        "Beat 4 (phase 0.82-1.00, Follow-Through & Reload): Glowing embers and parted cloud rings drift outward as both warriors nock their next celestial volley.",
    ],
    "recommended_views": [
        "view='side': Wide 16:9 lateral battlefield or high-altitude sky tableau showcasing opposing left/right silhouettes and full parabolic arrow weaves.",
        "view='3/4': Dynamic diagonal 2.5D depth composition with foreground-left vs mid-background-right perspective scaling and diagonal camera energy.",
        "view='front': Symmetrical head-on high-impact perspective with converging radial arrow streams and central mid-air starburst clashes.",
        "view='aerial_40': Crisp 40-degree high-angle overhead chariot-vs-chariot arrow duel with golden-hour horizon, sculpted foreshortened canopies, staggered 4-horse gallop wakes, taut golden reins, directional sun-cast shadows, ground-projected arrow volley shadows, and restrained dust (scale <= 0.62).",
        "view='aerial_60': Steep 60-degree bird's-eye top-down battlefield duel showcasing sculpted overhead canopies with kalasha finials, 4-abreast horse fans, disciplined cross-battlefield golden/crimson arrow volley arcs, crisp mid-air Astra clash bursts, and razor-sharp silhouettes.",
    ],
    "dust_policy": "Overhead 40-degree and 60-degree chariot wakes strictly restrain dust puffs to scale <= 0.62 and low opacity so horse silhouettes, canopies, taut reins, and arrow trajectories remain razor-sharp.",
    "recommended_sfx": [
        "chariot_hooves_rumble (continuous thundering hooves & chariot wheel rumble during Kurukshetra charge)",
        "shankha_conch_blow (epic opening war-conch blast at duel start)",
        "arrow_multiply_swarm (criss-crossing parabolic arrow volley whooshes synced to phase 0.25-0.60)",
        "impact_thunder_thump (mid-air arrow-on-arrow clash burst at phase 0.55)",
        "weapon_shatter_crack (banner-piercing and shield-deflection spark cracks)",
        "astra_charge_hum & vajra_lightning_crack (Brahmastra vs Asurastra aerial cloud-tunnel punch)",
    ],
    "archer_presets": list(ARCHER_PRESETS.keys()),
    "astra_styles": list(ASTRA_PALETTES.keys()),
}


# ---------------------------------------------------------------------------
# 2. NUMERIC, SVG ID & PALETTE SAFETY UTILITIES
# ---------------------------------------------------------------------------

def _finite_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        if math.isfinite(f):
            return f
    except (TypeError, ValueError):
        pass
    return default


def _clamp(val: float, lo: float, hi: float) -> float:
    f = _finite_float(val, lo)
    return max(lo, min(hi, f))


def _fmt(val: float) -> str:
    f = _finite_float(val, 0.0)
    if abs(f) < 1e-6:
        f = 0.0
    return f"{f:.2f}"


def _safe_uid(uid: Optional[str], prefix: str = "acad") -> str:
    if uid and isinstance(uid, str):
        cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", uid.strip())
        if cleaned and cleaned[0].isalpha():
            return cleaned
        if cleaned:
            return f"{prefix}_{cleaned}"
    return f"{prefix}_{next(_UID_COUNTER)}"


def _normalize_view(view: Any, default: str = "side", pitch_deg: Optional[float] = None) -> str:
    if pitch_deg is not None:
        p = _finite_float(pitch_deg, -1.0)
        if p >= 50.0:
            return "aerial_60"
        if p >= 25.0:
            return "aerial_40"
    if not isinstance(view, str):
        return default
    v = view.strip().lower().replace("_", "/").replace("-", "/").replace(" ", "/")
    if v in ("aerial/40", "aerial40", "40", "40deg", "birdseye/40", "birdseye40", "overhead/40", "high/40", "high/angle"):
        return "aerial_40"
    if v in ("aerial/60", "aerial60", "60", "60deg", "birdseye/60", "birdseye60", "overhead/60", "top/down", "topdown", "birdseye"):
        return "aerial_60"
    if v in ("side", "profile", "lateral"):
        return "side"
    if v in ("3/4", "three/quarter", "threequarter", "34", "diagonal"):
        return "3/4"
    if v in ("front", "head/on", "headon", "frontal"):
        return "front"
    return default


def _resolve_astra_palette(astra: Any, default_key: str = "divine_gold") -> Dict[str, str]:
    if isinstance(astra, str):
        key = astra.strip().lower().replace("-", "_").replace(" ", "_")
        if key in ASTRA_PALETTES:
            return ASTRA_PALETTES[key]
    return ASTRA_PALETTES.get(default_key, ASTRA_PALETTES["divine_gold"])


def _sanitize_bg(bg: Any) -> str:
    if not isinstance(bg, str):
        return _PARCHMENT
    s = bg.strip().lower()
    if not re.fullmatch(r"#[0-9a-f]{6}", s):
        return _PARCHMENT
    # Guard against pure black or pure white runtime overrides
    if s in ("#" + "000000", "#" + "ffffff"):
        return _PARCHMENT
    return s


def _hash01(seed: int) -> float:
    x = math.sin(seed * 12.9898 + 78.233) * 43758.5453
    return x - math.floor(x)


def _qbez(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    s: float,
) -> Tuple[float, float]:
    s = _clamp(s, 0.0, 1.0)
    inv = 1.0 - s
    return (
        inv * inv * p0[0] + 2.0 * inv * s * p1[0] + s * s * p2[0],
        inv * inv * p0[1] + 2.0 * inv * s * p1[1] + s * s * p2[1],
    )


def _qbez_angle_deg(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    s: float,
) -> float:
    s = _clamp(s, 0.0, 1.0)
    dx = 2.0 * (1.0 - s) * (p1[0] - p0[0]) + 2.0 * s * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - s) * (p1[1] - p0[1]) + 2.0 * s * (p2[1] - p1[1])
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return 0.0
    return math.degrees(math.atan2(dy, dx))


def _get_crayon_defs() -> str:
    """Return crayon_human.DEFS for inclusion in root <defs>."""
    try:
        import crayon_human  # type: ignore

        defs_str = getattr(crayon_human, "DEFS", "")
        if isinstance(defs_str, str) and defs_str.strip():
            return defs_str
    except Exception:
        pass
    return (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="5.5" result="wob"/>'
        "</filter>"
    )


def _dedupe_svg_ids(svg_text: str, prefix: str) -> str:
    """Ensure zero duplicate SVG id attributes across composed sub-layers."""
    seen: Dict[str, int] = {}

    def _repl(match: re.Match[str]) -> str:
        raw_id = match.group(1)
        count = seen.get(raw_id, 0)
        seen[raw_id] = count + 1
        if count == 0:
            return match.group(0)
        return f'id="{raw_id}_{prefix}_d{count}"'

    return re.sub(r'\bid="([^"]+)"', _repl, svg_text)


# ---------------------------------------------------------------------------
# 3. CANON ARCHER & CHARIOTEER BUILDERS
# ---------------------------------------------------------------------------

def _fallback_archer_svg(
    preset: Dict[str, Any],
    u: str,
    in_chariot: bool = False,
) -> str:
    """Warm-crayon stylized archer fallback if a custom/unknown name is passed."""
    tunic = preset.get("tunic", _SAFFRON)
    crown = preset.get("crown", _GOLD_BRIGHT)
    tx, ty, sc = (-116.0, -138.0, 1.12) if in_chariot else (0.0, 0.0, 1.0)
    return (
        f'<g id="{u}_fb_archer" transform="translate({_fmt(tx)} {_fmt(ty)}) scale({_fmt(sc)})">'
        f'<path d="M -20 -62 L 20 -62 L 18 -4 L -18 -4 Z" fill="{tunic}" stroke="{_INK}" stroke-width="2.8"/>'
        f'<path d="M -18 -56 Q 0 -36 18 -56" fill="none" stroke="{_GOLD_SOLAR}" stroke-width="3.0"/>'
        f'<circle cx="0" cy="-78" r="15" fill="{_TAN_SKIN}" stroke="{_INK}" stroke-width="2.8"/>'
        f'<path d="M -14 -88 L -8 -114 L 0 -124 L 8 -114 L 14 -88 Z" fill="{crown}" stroke="{_INK}" stroke-width="2.4"/>'
        f'<path d="M 18 -102 Q 46 -58 18 -14" fill="none" stroke="{_GOLD_DEEP}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<line x1="18" y1="-102" x2="18" y2="-14" stroke="{_CREAM_GOLD}" stroke-width="1.8"/>'
        f"</g>"
    )


def _render_canon_archer_svg(
    archer_name: str,
    view: str,
    uid: str,
    in_chariot: bool = False,
    facing: int = 1,
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 0.22,
) -> str:
    """Resolve Arjuna, Karna, Rama, Ravana, or Krishna via canon kit modules."""
    key = (archer_name or "arjuna").strip().lower()
    preset = ARCHER_PRESETS.get(key, ARCHER_PRESETS["arjuna"])
    u = _safe_uid(uid, f"arc_{key[:4]}")
    canon_view = _normalize_view(view, "side")
    try:
        mod_name = preset["module"]
        fn_name = preset["fn"]
        mod = __import__(mod_name)
        char_fn = getattr(mod, fn_name)
        kwargs: Dict[str, Any] = {"uid": u, "view": canon_view}
        if key in ("karna", "ravana"):
            kwargs["em"] = "angry" if key == "ravana" else "stern"
        else:
            kwargs["em"] = "determined" if key == "arjuna" else "calm"
        try:
            fig = char_fn(**kwargs)
        except TypeError:
            fig = char_fn(uid=u, view=canon_view)
        is_multi = type(fig).__name__ == "MultiHead"
        if in_chariot:
            # Inside draw_war_chariot_ratha local coords, facing flip is handled by the chariot group
            r_scale = 0.185 if is_multi else 0.215
            r_y = -194.0 if is_multi else -198.0
            fig.place(-116.0, r_y, r_scale, False)
        else:
            adj_scale = scale * (0.86 if is_multi else 1.0)
            flip = facing < 0
            fig.place(cx, cy, adj_scale, flip)
        raw_svg = fig.svg()
        raw_svg = raw_svg.replace('filter="url(#crayon)"', "")
        return raw_svg
    except Exception:
        if in_chariot:
            return _fallback_archer_svg(preset, u, in_chariot=True)
        flip_s = -1.0 if facing < 0 else 1.0
        return (
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(scale * 4.5 * flip_s)} {_fmt(scale * 4.5)})">'
            f"{_fallback_archer_svg(preset, u, in_chariot=False)}"
            f"</g>"
        )


def _render_charioteer_svg(archer_name: str, view: str, uid: str) -> str:
    """Render Krishna as Parthasarathi for Arjuna's chariot (subtle front seat)."""
    key = (archer_name or "").strip().lower()
    if key != "arjuna":
        return ""
    u = _safe_uid(uid, "chr")
    canon_view = _normalize_view(view, "side")
    try:
        import myth_gods  # type: ignore

        fig = myth_gods.krishna(uid=u, view=canon_view, em="calm", unarmed=True, halo=False)
        fig.place(-46.0, -172.0, 0.165, False)
        raw_svg = fig.svg().replace('filter="url(#crayon)"', "")
        return raw_svg
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# 4. PARABOLIC ARROW VOLLEYS, CLASH BURSTS & DEFLECTION SPARKS
# ---------------------------------------------------------------------------

def _render_single_arrow_on_arc(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    s_head: float,
    trail_span: float,
    pal: Dict[str, str],
    scale: float,
    energy_ribbon: bool = False,
) -> str:
    """Render one warm-crayon divine arrow riding smoothly along a quadratic Bezier."""
    s_h = _clamp(s_head, 0.03, 0.99)
    s_t = max(0.0, s_h - trail_span)
    pts: List[str] = []
    steps = 9
    for k in range(steps + 1):
        sk = s_t + (s_h - s_t) * (k / float(steps))
        px, py = _qbez(p0, p1, p2, sk)
        pts.append(f"{_fmt(px)},{_fmt(py)}")
    hx, hy = _qbez(p0, p1, p2, s_h)
    ang = _qbez_angle_deg(p0, p1, p2, s_h)
    shaft_len = 28.0 * scale
    ribbon_w = (9.5 if energy_ribbon else 6.8) * scale
    core_w = (3.8 if energy_ribbon else 2.9) * scale
    head_len = 13.5 * scale
    head_hw = 5.4 * scale

    parts: List[str] = [
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{pal["glow"]}" '
        f'stroke-width="{_fmt(max(1.2, ribbon_w))}" stroke-linecap="round" opacity="0.34"/>',
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{pal["trail"]}" '
        f'stroke-width="{_fmt(max(0.9, core_w * 1.45))}" stroke-linecap="round" opacity="0.62"/>',
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{pal["core"]}" '
        f'stroke-width="{_fmt(max(0.7, core_w))}" stroke-linecap="round" opacity="0.88"/>',
    ]

    if energy_ribbon:
        # Painterly sinusoidal elemental ribbon weaving along the arrow wake
        w_pts: List[str] = []
        for k in range(steps + 1):
            sk = s_t + (s_h - s_t) * (k / float(steps))
            px, py = _qbez(p0, p1, p2, sk)
            a_rad = math.radians(_qbez_angle_deg(p0, p1, p2, sk) + 90.0)
            wob = math.sin(sk * 22.0) * 5.2 * scale
            w_pts.append(f"{_fmt(px + math.cos(a_rad) * wob)},{_fmt(py + math.sin(a_rad) * wob)}")
        parts.append(
            f'<polyline points="{" ".join(w_pts)}" fill="none" stroke="{pal["spark"]}" '
            f'stroke-width="{_fmt(max(0.9, 2.2 * scale))}" stroke-linecap="round" opacity="0.72"/>'
        )

    parts.append(
        f'<g transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({_fmt(ang)})">'
        f'<ellipse cx="{_fmt(-shaft_len * 0.25)}" cy="0" rx="{_fmt(shaft_len * 0.65)}" '
        f'ry="{_fmt(5.5 * scale)}" fill="{pal["glow"]}" opacity="0.28"/>'
        f'<line x1="{_fmt(-shaft_len)}" y1="0" x2="2" y2="0" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(max(1.1, 4.0 * scale))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(-shaft_len)}" y1="0" x2="2" y2="0" stroke="{pal["core"]}" '
        f'stroke-width="{_fmt(max(0.8, 2.1 * scale))}" stroke-linecap="round"/>'
        f'<polygon points="0,{_fmt(-head_hw)} {_fmt(head_len)},0 0,{_fmt(head_hw)} '
        f'{_fmt(-3.0 * scale)},0" fill="{pal["shaft"]}" stroke="{pal["ink"]}" '
        f'stroke-width="{_fmt(max(0.7, 1.5 * scale))}" stroke-linejoin="round"/>'
        f'<path d="M {_fmt(-shaft_len)} 0 L {_fmt(-shaft_len - 9.0 * scale)} {_fmt(-5.8 * scale)} '
        f'M {_fmt(-shaft_len + 4.0 * scale)} 0 L {_fmt(-shaft_len - 4.0 * scale)} {_fmt(-4.8 * scale)} '
        f'M {_fmt(-shaft_len)} 0 L {_fmt(-shaft_len - 9.0 * scale)} {_fmt(5.8 * scale)} '
        f'M {_fmt(-shaft_len + 4.0 * scale)} 0 L {_fmt(-shaft_len - 4.0 * scale)} {_fmt(4.8 * scale)}" '
        f'stroke="{pal["spark"]}" stroke-width="{_fmt(max(0.8, 2.0 * scale))}" stroke-linecap="round"/>'
        f"</g>"
    )
    return "".join(parts)


def _render_parabolic_volley_stream(
    start_xy: Tuple[float, float],
    end_xy: Tuple[float, float],
    arc_lifts: List[float],
    phase: float,
    pal: Dict[str, str],
    scale: float,
    u: str,
    energy_ribbon: bool = False,
    seed_offset: int = 0,
) -> Tuple[str, List[Tuple[float, float]]]:
    """Render a multi-arc criss-crossing parabolic arrow stream; returns (svg, mid_points)."""
    parts: List[str] = []
    mids: List[Tuple[float, float]] = []
    t = phase % 1.0
    for idx, lift in enumerate(arc_lifts):
        ctrl = (
            (start_xy[0] + end_xy[0]) * 0.5 + (idx - 1.5) * 14.0 * scale,
            min(start_xy[1], end_xy[1]) - lift,
        )
        # Soft luminous arc guide ribbon showing the full curved trajectory
        parts.append(
            f'<path d="M {_fmt(start_xy[0])} {_fmt(start_xy[1])} '
            f'Q {_fmt(ctrl[0])} {_fmt(ctrl[1])} {_fmt(end_xy[0])} {_fmt(end_xy[1])}" '
            f'fill="none" stroke="{pal["glow"]}" stroke-width="{_fmt(max(1.0, 2.2 * scale))}" '
            f'stroke-dasharray="14 10" opacity="0.22"/>'
        )
        # Staggered arrows along each parabolic arc
        for rank in range(3):
            stagger = (idx * 0.13 + rank * 0.31 + seed_offset * 0.07) % 1.0
            s_pos = (t * 1.15 + stagger) % 0.94 + 0.05
            arr_sc = scale * (0.94 - rank * 0.08 + 0.06 * math.sin(idx * 1.7))
            parts.append(
                _render_single_arrow_on_arc(
                    start_xy,
                    ctrl,
                    end_xy,
                    s_head=s_pos,
                    trail_span=0.34 if energy_ribbon else 0.26,
                    pal=pal,
                    scale=arr_sc,
                    energy_ribbon=energy_ribbon,
                )
            )
        mids.append(_qbez(start_xy, ctrl, end_xy, 0.5))
    return f'<g id="{u}_volley">{"".join(parts)}</g>', mids


def _render_midair_clash_burst(
    cx: float,
    cy: float,
    phase: float,
    left_pal: Dict[str, str],
    right_pal: Dict[str, str],
    scale: float,
    u: str,
    burst_idx: int = 0,
) -> str:
    """Render a crisp mid-air arrow-on-arrow spark burst with shockwave rings & splinters."""
    pulse = 0.68 + 0.32 * math.sin((phase * 2.0 * math.pi * 2.0) + burst_idx * 1.9)
    rot = (phase * 75.0 + burst_idx * 37.0) % 360.0
    r_core = 14.5 * scale * pulse
    r_ring = 36.0 * scale * (0.82 + 0.28 * pulse)
    parts: List[str] = [
        # Outer warm shockwave ring
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_ring * 1.25)}" '
        f'fill="none" stroke="{left_pal["glow"]}" stroke-width="{_fmt(max(1.0, 2.8 * scale))}" '
        f'stroke-dasharray="12 8" opacity="0.58"/>',
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_ring * 0.85)}" '
        f'fill="none" stroke="{right_pal["glow"]}" stroke-width="{_fmt(max(1.0, 3.4 * scale))}" '
        f'opacity="0.72"/>',
        # Soft radial energy halo
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_core * 2.2)}" '
        f'fill="{left_pal["glow"]}" opacity="0.28"/>',
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_core * 1.5)}" '
        f'fill="{right_pal["spark"]}" opacity="0.42"/>',
    ]

    # Alternating golden & vermilion starburst spikes
    n_spikes = 12
    for i in range(n_spikes):
        ang = math.radians(rot + i * (360.0 / n_spikes))
        r_in = r_core * 0.55
        r_out = (26.0 + (i % 2) * 18.0) * scale * pulse
        col = left_pal["shaft"] if i % 2 == 0 else right_pal["glow"]
        parts.append(
            f'<line x1="{_fmt(cx + math.cos(ang) * r_in)}" y1="{_fmt(cy + math.sin(ang) * r_in)}" '
            f'x2="{_fmt(cx + math.cos(ang) * r_out)}" y2="{_fmt(cy + math.sin(ang) * r_out)}" '
            f'stroke="{col}" stroke-width="{_fmt(max(1.0, 3.2 * scale))}" stroke-linecap="round" opacity="0.92"/>'
        )
        # Flying clash sparks & shattered arrow splinters
        if i % 2 == 0:
            er = (30.0 + (i % 3) * 12.0) * scale * (0.85 + 0.30 * pulse)
            ex = cx + math.cos(ang + 0.22) * er
            ey = cy + math.sin(ang + 0.22) * er
            parts.append(
                f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(max(1.4, 3.0 * scale))}" '
                f'fill="{left_pal["core"] if i % 4 == 0 else right_pal["shaft"]}" opacity="0.88"/>'
            )
        else:
            sr = 24.0 * scale * pulse
            sx = cx + math.cos(ang - 0.15) * sr
            sy = cy + math.sin(ang - 0.15) * sr
            sp_ang = math.degrees(ang) + 25.0
            parts.append(
                f'<line x1="{_fmt(sx)}" y1="{_fmt(sy)}" '
                f'x2="{_fmt(sx + math.cos(math.radians(sp_ang)) * 11.0 * scale)}" '
                f'y2="{_fmt(sy + math.sin(math.radians(sp_ang)) * 11.0 * scale)}" '
                f'stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * scale))}" stroke-linecap="round" opacity="0.78"/>'
            )

    # Hot warm-parchment starburst core
    star_pts: List[str] = []
    for k in range(16):
        ang = math.radians(rot * 0.5 + k * 22.5)
        rk = r_core * (1.35 if k % 2 == 0 else 0.55)
        star_pts.append(f"{_fmt(cx + math.cos(ang) * rk)},{_fmt(cy + math.sin(ang) * rk)}")
    parts.append(
        f'<polygon points="{" ".join(star_pts)}" fill="{left_pal["core"]}" '
        f'stroke="{right_pal["shaft"]}" stroke-width="{_fmt(max(0.9, 2.0 * scale))}" opacity="0.95"/>'
    )
    return f'<g id="{u}_clash_{burst_idx}">{"".join(parts)}</g>'


def _render_deflection_sparks(
    cx: float,
    cy: float,
    phase: float,
    pal: Dict[str, str],
    direction: int,
    scale: float,
    u: str,
    kind: str = "shield",
) -> str:
    """Render banner-piercing tears/sparks or chariot-prow/shield deflection flares."""
    d = 1.0 if direction >= 0 else -1.0
    pulse = 0.72 + 0.28 * math.sin(phase * 2.0 * math.pi * 2.5 + (1.2 if kind == "banner" else 0.0))
    parts: List[str] = []

    if kind == "shield":
        # Curved metallic deflection arc + ricochet spark fan
        r_arc = 22.0 * scale * pulse
        parts.append(
            f'<path d="M {_fmt(cx - d * 6.0 * scale)} {_fmt(cy - r_arc)} '
            f'Q {_fmt(cx + d * 14.0 * scale)} {_fmt(cy)} '
            f'{_fmt(cx - d * 6.0 * scale)} {_fmt(cy + r_arc)}" '
            f'fill="none" stroke="{pal["core"]}" stroke-width="{_fmt(max(1.4, 4.2 * scale))}" '
            f'stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M {_fmt(cx - d * 4.0 * scale)} {_fmt(cy - r_arc * 1.15)} '
            f'Q {_fmt(cx + d * 18.0 * scale)} {_fmt(cy)} '
            f'{_fmt(cx - d * 4.0 * scale)} {_fmt(cy + r_arc * 1.15)}" '
            f'fill="none" stroke="{pal["glow"]}" stroke-width="{_fmt(max(1.0, 2.2 * scale))}" '
            f'stroke-linecap="round" opacity="0.65"/>'
        )
        for i in range(6):
            ang = math.radians((-55.0 + i * 22.0) * d + (0.0 if d > 0 else 180.0))
            r1 = 6.0 * scale
            r2 = (20.0 + (i % 2) * 12.0) * scale * pulse
            parts.append(
                f'<line x1="{_fmt(cx + math.cos(ang) * r1)}" y1="{_fmt(cy + math.sin(ang) * r1)}" '
                f'x2="{_fmt(cx + math.cos(ang) * r2)}" y2="{_fmt(cy + math.sin(ang) * r2)}" '
                f'stroke="{pal["spark"] if i % 2 == 0 else pal["core"]}" '
                f'stroke-width="{_fmt(max(0.9, 2.4 * scale))}" stroke-linecap="round" opacity="0.90"/>'
            )
    else:
        # Banner-piercing graze: bright slash + fluttering cloth embers
        parts.append(
            f'<line x1="{_fmt(cx - d * 24.0 * scale)}" y1="{_fmt(cy - 8.0 * scale)}" '
            f'x2="{_fmt(cx + d * 24.0 * scale)}" y2="{_fmt(cy + 8.0 * scale)}" '
            f'stroke="{pal["core"]}" stroke-width="{_fmt(max(1.2, 3.2 * scale))}" stroke-linecap="round" opacity="0.92"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(9.5 * scale * pulse)}" '
            f'fill="{pal["glow"]}" opacity="0.58"/>'
        )
        for i in range(5):
            ang = math.radians(-40.0 + i * 20.0 + (0.0 if d > 0 else 180.0))
            dist = (14.0 + i * 5.0) * scale * pulse
            parts.append(
                f'<circle cx="{_fmt(cx + math.cos(ang) * dist)}" cy="{_fmt(cy + math.sin(ang) * dist)}" '
                f'r="{_fmt(max(1.2, 2.6 * scale))}" fill="{pal["spark"]}" opacity="0.86"/>'
            )
    return f'<g id="{u}_defl_{kind}">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# 5. SWIRLING WHEEL & HOOF DUST BILLOWS (CHARIOT DUEL)
# ---------------------------------------------------------------------------

def _render_wheel_hoof_dust_billows(
    cx: float,
    cy: float,
    phase: float,
    direction: int,
    scale: float,
    view: str,
    u: str,
) -> str:
    """Combine hoof_dust_fx billows with warm-ochre swirling chariot wheel dust wakes."""
    d = 1.0 if direction >= 0 else -1.0
    parts: List[str] = []
    try:
        import hoof_dust_fx  # type: ignore

        parts.append(
            hoof_dust_fx.render_hoof_dust_svg(
                x=cx + d * 55.0 * scale,
                y=cy + 4.0 * scale,
                phase=phase,
                preset="hoof_gallop_billow",
                direction=direction,
                scale=min(0.62, scale * 0.60),
                intensity=0.82,
                view="3/4" if view == "3/4" else "side",
                uid=f"{u}_hd",
            )
        )
    except Exception:
        pass

    # Custom warm-ochre swirling wheel-wake dust curls trailing behind chariot wheels
    t = phase % 1.0
    for i in range(5):
        frac = (i / 5.0 + t * 0.85) % 1.0
        px = cx - d * (45.0 + frac * 115.0) * scale
        py = cy - (6.0 + frac * 28.0 + math.sin(frac * math.pi * 2.0 + i) * 6.0) * scale
        r = (14.0 + frac * 18.0) * scale
        op = math.sin(frac * math.pi) * 0.56
        fill = _OCHRE_DUST if i % 2 == 0 else _CLOUD_MID
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(r)}" '
            f'fill="{fill}" stroke="{_OCHRE_MID}" stroke-width="{_fmt(max(0.8, 1.5 * scale))}" opacity="{_fmt(op)}"/>'
        )
        # Swirling warm-crayon curl line inside dust puff
        parts.append(
            f'<path d="M {_fmt(px - d * r * 0.5)} {_fmt(py + r * 0.15)} '
            f'Q {_fmt(px)} {_fmt(py - r * 0.55)} {_fmt(px + d * r * 0.45)} {_fmt(py - r * 0.1)}" '
            f'fill="none" stroke="{_SIENNA_GROUND}" stroke-width="{_fmt(max(0.8, 1.6 * scale))}" '
            f'stroke-linecap="round" opacity="{_fmt(op * 0.75)}"/>'
        )
    return f'<g id="{u}_wheel_dust">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# 6. KURUKSHETRA SKY, GROUND & DISTANT SILHOUETTES
# ---------------------------------------------------------------------------

def _render_kurukshetra_backdrop(
    w: int,
    h: int,
    phase: float,
    view: str,
    bg: str,
    u: str,
) -> Tuple[str, str]:
    """Return (defs_fragment, backdrop_svg) for warm golden-hour Kurukshetra."""
    hy = h * (0.54 if view == "3/4" else (0.50 if view == "front" else 0.57))
    t = phase % 1.0

    defs = (
        f'<linearGradient id="{u}_ksky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_PLUM_MID}"/>'
        f'<stop offset="26%" stop-color="{_CORAL_DUSK}"/>'
        f'<stop offset="68%" stop-color="{_PEACH_SKY}"/>'
        f'<stop offset="100%" stop-color="{bg}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_ksun" cx="50%" cy="42%" r="38%">'
        f'<stop offset="0%" stop-color="{_CREAM_GOLD}" stop-opacity="0.94"/>'
        f'<stop offset="38%" stop-color="{_GOLD_SOLAR}" stop-opacity="0.58"/>'
        f'<stop offset="100%" stop-color="{_CORAL_DUSK}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<linearGradient id="{u}_kgrd" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_OCHRE_DUST}"/>'
        f'<stop offset="35%" stop-color="{_OCHRE_MID}"/>'
        f'<stop offset="76%" stop-color="{_SIENNA_GROUND}"/>'
        f'<stop offset="100%" stop-color="{_UMBER_GROUND}"/>'
        f"</linearGradient>"
    )

    cloud_shift = math.sin(t * 2.0 * math.pi) * 16.0
    sun_x = w * (0.54 if view == "3/4" else 0.50)
    sun_y = h * (0.31 if view == "3/4" else 0.33)
    sun_r = min(w, h) * 0.30

    parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{_fmt(hy + 24)}" fill="url(#{u}_ksky)"/>',
        f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(sun_r)}" fill="url(#{u}_ksun)"/>',
        f'<circle cx="{_fmt(sun_x)}" cy="{_fmt(sun_y)}" r="{_fmt(min(w, h) * 0.075)}" fill="{_CREAM_GOLD}" opacity="0.86"/>',
        # Painted warm dusk cloud strata
        f'<g transform="translate({_fmt(cloud_shift)} 0)" opacity="0.55">',
        f'<ellipse cx="{_fmt(w * 0.18)}" cy="{_fmt(h * 0.15)}" rx="{_fmt(w * 0.17)}" ry="{_fmt(h * 0.032)}" fill="{_PEACH_SKY}"/>',
        f'<ellipse cx="{_fmt(w * 0.80)}" cy="{_fmt(h * 0.18)}" rx="{_fmt(w * 0.19)}" ry="{_fmt(h * 0.035)}" fill="{_CORAL_DUSK}"/>',
        f'<ellipse cx="{_fmt(w * 0.48)}" cy="{_fmt(h * 0.11)}" rx="{_fmt(w * 0.22)}" ry="{_fmt(h * 0.026)}" fill="{_CLOUD_TOP}"/>',
        "</g>",
        # Distant ochre-plum ridge
        f'<path d="M 0 {_fmt(hy)} Q {_fmt(w * 0.25)} {_fmt(hy - h * 0.07)} {_fmt(w * 0.50)} {_fmt(hy - h * 0.015)} '
        f'Q {_fmt(w * 0.78)} {_fmt(hy - h * 0.08)} {w} {_fmt(hy - h * 0.01)} L {w} {_fmt(hy + 18)} L 0 {_fmt(hy + 18)} Z" '
        f'fill="{_PLUM_DARK}" opacity="0.34"/>',
        # Battlefield ground
        f'<rect x="0" y="{_fmt(hy)}" width="{w}" height="{_fmt(h - hy)}" fill="url(#{u}_kgrd)"/>',
    ]

    # Distant Kurukshetra army silhouettes (spears & miniature pennants)
    for si in range(22):
        frac = (si + 0.5) / 22.0
        if 0.42 < frac < 0.58:
            continue
        is_l = frac < 0.5
        sx = frac * w
        sh = h * (0.038 + _hash01(si * 17 + 5) * 0.024)
        sway = math.sin(t * 2.0 * math.pi * 2.0 + si * 0.8) * 2.0
        col = _INK_SOFT if is_l else _PLUM_DARK
        parts.append(
            f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(hy + 4.0 - sh * 0.22)}" '
            f'rx="{_fmt(w * 0.015)}" ry="{_fmt(sh * 0.34)}" fill="{col}" opacity="0.36"/>'
            f'<line x1="{_fmt(sx)}" y1="{_fmt(hy + 6.0)}" '
            f'x2="{_fmt(sx + sway)}" y2="{_fmt(hy + 6.0 - sh * 1.45)}" '
            f'stroke="{col}" stroke-width="{_fmt(max(1.0, w * 0.002))}" opacity="0.42"/>'
        )
        if si % 4 == 1:
            fdir = -1.0 if is_l else 1.0
            fcol = _SAFFRON if is_l else _CRIMSON
            fy = hy + 6.0 - sh * 1.4
            fw = w * 0.02
            parts.append(
                f'<path d="M {_fmt(sx + sway)} {_fmt(fy)} '
                f'Q {_fmt(sx + sway + fdir * fw * 0.5)} {_fmt(fy + 3.0)} '
                f'{_fmt(sx + sway + fdir * fw)} {_fmt(fy + 4.0)} '
                f'L {_fmt(sx + sway)} {_fmt(fy + 8.0)} Z" fill="{fcol}" opacity="0.48"/>'
            )

    # Scrolling wheel-ruts & dust haze streaks matched to camera view
    scroll = (t * 220.0) % 64.0
    if view == "3/4":
        # Diagonal perspective ruts sweeping from lower-left to upper-right
        for k in range(4):
            y0 = h * (0.76 + k * 0.06)
            y1 = hy + h * (0.08 + k * 0.045)
            parts.append(
                f'<line x1="0" y1="{_fmt(y0)}" x2="{w}" y2="{_fmt(y1)}" '
                f'stroke="{_UMBER_GROUND if k % 2 == 0 else _PARCHMENT}" '
                f'stroke-width="{_fmt(3.2 - k * 0.3)}" stroke-dasharray="22 14" '
                f'stroke-dashoffset="{_fmt(-scroll * (1.0 + k * 0.2))}" opacity="0.30"/>'
            )
    elif view == "front":
        # Converging perspective wheel tracks from horizon center toward left & right foreground
        for side_s in (-1.0, 1.0):
            for lane in (0.14, 0.28):
                parts.append(
                    f'<line x1="{_fmt(w * (0.50 + side_s * 0.06))}" y1="{_fmt(hy + 6)}" '
                    f'x2="{_fmt(w * (0.50 + side_s * (0.24 + lane)))}" y2="{h}" '
                    f'stroke="{_UMBER_GROUND}" stroke-width="3.2" stroke-dasharray="18 14" '
                    f'stroke-dashoffset="{_fmt(-scroll)}" opacity="0.32"/>'
                )
    else:
        # Horizontal rushing ruts for side profile
        for k, yfrac in enumerate((0.80, 0.85, 0.91)):
            parts.append(
                f'<line x1="0" y1="{_fmt(h * yfrac)}" x2="{w}" y2="{_fmt(h * yfrac)}" '
                f'stroke="{_UMBER_GROUND if k % 2 == 0 else _PARCHMENT}" stroke-width="3.4" '
                f'stroke-dasharray="24 14" stroke-dashoffset="{_fmt(-scroll * (1.0 + k * 0.15))}" opacity="0.32"/>'
            )

    # Warm battlefield dust haze band near horizon
    parts.append(
        f'<rect x="0" y="{_fmt(hy - h * 0.04)}" width="{w}" height="{_fmt(h * 0.12)}" '
        f'fill="{_PEACH_SKY}" opacity="0.22"/>'
    )
    return defs, f'<g id="{u}_kbackdrop">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# 7. AERIAL GHIBLI CLOUD BANKS, WIND TUNNELS & AURA PLATFORMS
# ---------------------------------------------------------------------------

def _render_cloud_wind_tunnel(
    cx: float,
    cy: float,
    angle_deg: float,
    phase: float,
    pal: Dict[str, str],
    scale: float,
    view: str,
    u: str,
) -> str:
    """Render a glowing elliptical wind-tunnel punched through warm-parchment cloud banks."""
    parts: List[str] = []
    pulse = 0.80 + 0.20 * math.sin(phase * 2.0 * math.pi * 2.0)

    # Integrate kit hoof_dust_fx.render_cloud_break_ring_svg for cohesive cloud-break aesthetics
    try:
        import hoof_dust_fx  # type: ignore

        parts.append(
            hoof_dust_fx.render_cloud_break_ring_svg(
                x=cx,
                y=cy,
                phase=phase,
                direction=1 if math.cos(math.radians(angle_deg)) >= 0 else -1,
                scale=scale * 0.82,
                intensity=0.88,
                view="aerial_34" if view != "side" else "side",
                ring_count=3,
                tilt_deg=angle_deg,
                uid=f"{u}_cbr",
            )
        )
    except Exception:
        pass

    # Glowing vortex tunnel rings + parted warm-parchment cumulus puffs
    parts.append(f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({_fmt(angle_deg)})">')
    for idx, (rx, ry, op) in enumerate(((16.0, 42.0, 0.72), (24.0, 58.0, 0.48), (10.0, 26.0, 0.88))):
        r_s = scale * pulse
        col = pal["core"] if idx == 2 else (pal["glow"] if idx == 0 else _CLOUD_TOP)
        parts.append(
            f'<ellipse cx="{_fmt((idx - 1) * 14.0 * scale)}" cy="0" '
            f'rx="{_fmt(rx * r_s)}" ry="{_fmt(ry * r_s)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(max(1.2, (3.8 - idx * 0.6) * scale))}" '
            f'stroke-dasharray="16 8" opacity="{_fmt(op)}"/>'
        )
    # Parted warm Ghibli cloud puffs peeled back around the tunnel mouth
    for side_y in (-1.0, 1.0):
        for k in range(3):
            px = (-18.0 + k * 18.0) * scale
            py = side_y * (46.0 + k * 8.0) * scale * pulse
            pr = (18.0 + (k % 2) * 7.0) * scale
            parts.append(
                f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(pr)}" '
                f'fill="{_CLOUD_TOP}" stroke="{_CLOUD_SHADOW}" stroke-width="{_fmt(max(0.9, 1.8 * scale))}" opacity="0.82"/>'
            )
    # Luminous glowing wind-tunnel core streak
    parts.append(
        f'<ellipse cx="0" cy="0" rx="{_fmt(54.0 * scale)}" ry="{_fmt(13.0 * scale * pulse)}" '
        f'fill="{pal["core"]}" opacity="0.34"/>'
        f'<line x1="{_fmt(-62.0 * scale)}" y1="0" x2="{_fmt(62.0 * scale)}" y2="0" '
        f'stroke="{pal["spark"]}" stroke-width="{_fmt(max(1.2, 3.0 * scale))}" stroke-linecap="round" opacity="0.72"/>'
        "</g>"
    )
    return f'<g id="{u}_wtunnel">{"".join(parts)}</g>'


def _render_aerial_aura_platform(
    cx: float,
    cy: float,
    phase: float,
    pal: Dict[str, str],
    is_left: bool,
    scale: float,
    u: str,
) -> str:
    """Render a sunlit golden cloud-mandala cushion (Rama) or storm-cloud crest (Ravana)."""
    bob = math.sin(phase * 2.0 * math.pi + (0.0 if is_left else 1.8)) * 5.0 * scale
    py = cy + 68.0 * scale + bob
    parts: List[str] = []
    if is_left:
        # Sunlit golden wind-mandala + fluffy cream cumulus cushion
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(92.0 * scale)}" ry="{_fmt(26.0 * scale)}" '
            f'fill="{pal["glow"]}" opacity="0.28"/>'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(74.0 * scale)}" ry="{_fmt(18.0 * scale)}" '
            f'fill="none" stroke="{pal["shaft"]}" stroke-width="{_fmt(max(1.2, 2.8 * scale))}" '
            f'stroke-dasharray="14 8" opacity="0.76"/>'
        )
        for ox, oy, r in ((-44, 6, 26), (-14, 10, 32), (20, 8, 30), (48, 4, 22)):
            parts.append(
                f'<circle cx="{_fmt(cx + ox * scale)}" cy="{_fmt(py + oy * scale)}" r="{_fmt(r * scale)}" '
                f'fill="{_CLOUD_TOP}" stroke="{_CLOUD_SHADOW}" stroke-width="{_fmt(max(1.0, 2.0 * scale))}" opacity="0.92"/>'
            )
    else:
        # Brooding twilight-plum storm-cloud bank with gilded crescent rim
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(104.0 * scale)}" ry="{_fmt(28.0 * scale)}" '
            f'fill="{_PLUM_DARK}" opacity="0.34"/>'
            f'<path d="M {_fmt(cx - 82.0 * scale)} {_fmt(py - 4.0 * scale)} '
            f'Q {_fmt(cx)} {_fmt(py + 26.0 * scale)} {_fmt(cx + 82.0 * scale)} {_fmt(py - 4.0 * scale)}" '
            f'fill="none" stroke="{_GOLD_DEEP}" stroke-width="{_fmt(max(1.4, 3.6 * scale))}" stroke-linecap="round" opacity="0.82"/>'
        )
        for ox, oy, r in ((-52, 8, 28), (-18, 12, 34), (18, 10, 34), (54, 6, 26)):
            parts.append(
                f'<circle cx="{_fmt(cx + ox * scale)}" cy="{_fmt(py + oy * scale)}" r="{_fmt(r * scale)}" '
                f'fill="{_PLUM_MID}" stroke="{_PLUM_DARK}" stroke-width="{_fmt(max(1.0, 2.0 * scale))}" opacity="0.88"/>'
            )
    return f'<g id="{u}_aplat">{"".join(parts)}</g>'


def _render_aerial_ghibli_backdrop(
    w: int,
    h: int,
    phase: float,
    view: str,
    bg: str,
    u: str,
) -> Tuple[str, str]:
    """Return (defs_fragment, sky_and_clouds_svg) with warm-parchment Ghibli cloud banks."""
    t = phase % 1.0
    defs = (
        f'<linearGradient id="{u}_asky" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{_INDIGO_WARM}"/>'
        f'<stop offset="28%" stop-color="{_AZURE_WARM}"/>'
        f'<stop offset="62%" stop-color="{_PEACH_SKY}"/>'
        f'<stop offset="100%" stop-color="{bg}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_asun" cx="28%" cy="24%" r="44%">'
        f'<stop offset="0%" stop-color="{_CREAM_LIGHT}" stop-opacity="0.92"/>'
        f'<stop offset="36%" stop-color="{_GOLD_SOLAR}" stop-opacity="0.54"/>'
        f'<stop offset="100%" stop-color="{_PEACH_SKY}" stop-opacity="0"/>'
        f"</radialGradient>"
    )

    parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_asky)"/>',
        f'<circle cx="{_fmt(w * 0.28)}" cy="{_fmt(h * 0.24)}" r="{_fmt(min(w, h) * 0.42)}" fill="url(#{u}_asun)"/>',
    ]

    # Diagonal golden god-rays for dramatic high-altitude camera energy
    ray_shift = math.sin(t * 2.0 * math.pi) * 14.0
    for ri in range(4):
        rx = w * (0.14 + ri * 0.22) + ray_shift
        rw = w * 0.08
        parts.append(
            f'<polygon points="{_fmt(rx)},0 {_fmt(rx + rw)},0 '
            f'{_fmt(rx + rw + w * 0.24)},{h} {_fmt(rx + w * 0.18)},{h}" '
            f'fill="{_CREAM_GOLD}" opacity="0.13"/>'
        )

    # Layer in kit Ghibli aerial cloud sea
    try:
        import anime_fx_ghibli_clouds_emotes as ghibli  # type: ignore

        cloud_sea = ghibli.render_aerial_cloud_sea_svg(
            width=w,
            height=h,
            phase=phase,
            view="3/4" if view == "3/4" else "side",
            horizon_y_frac=0.62 if view == "3/4" else 0.66,
            scroll_speed=0.9,
            direction=1,
            include_sun_rays=False,
            include_foreground_wisps=False,
            density=0.9,
            opacity=0.88,
            uid=f"{u}_gsea",
        )
        # Subtle diagonal camera tilt in 3/4 view (clipped safely by outer viewport)
        if view == "3/4":
            parts.append(
                f'<g transform="rotate(-5.5 {_fmt(w * 0.5)} {_fmt(h * 0.5)}) scale(1.12)" '
                f'transform-origin="{_fmt(w * 0.5)} {_fmt(h * 0.5)}">{cloud_sea}</g>'
            )
        else:
            parts.append(cloud_sea)
    except Exception:
        pass

    # Heroic mid-altitude warm-parchment Ghibli cumulus cloud banks that arrows will punch through
    drift = math.sin(t * 2.0 * math.pi) * 12.0
    bank_specs = [
        (0.36, 0.34, 1.05),
        (0.64, 0.36, 1.00),
        (0.50, 0.58, 1.18),
    ]
    if view == "3/4":
        bank_specs = [
            (0.40, 0.30, 1.05),
            (0.58, 0.46, 1.15),
            (0.32, 0.64, 0.95),
        ]
    for bi, (bx_f, by_f, bsc) in enumerate(bank_specs):
        bx = w * bx_f + drift * (1.0 if bi % 2 == 0 else -0.8)
        by = h * by_f
        sc = (min(w, h) / 720.0) * bsc
        parts.append(f'<g id="{u}_cbank_{bi}" opacity="0.86">')
        # Warm shadow underside
        parts.append(
            f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by + 16.0 * sc)}" '
            f'rx="{_fmt(78.0 * sc)}" ry="{_fmt(24.0 * sc)}" fill="{_CLOUD_SHADOW}" opacity="0.65"/>'
        )
        for ox, oy, r in ((-48, 4, 28), (-18, -12, 38), (18, -8, 35), (50, 6, 26), (0, 8, 32)):
            parts.append(
                f'<circle cx="{_fmt(bx + ox * sc)}" cy="{_fmt(by + oy * sc)}" r="{_fmt(r * sc)}" '
                f'fill="{_CLOUD_TOP if oy < 0 else _CLOUD_MID}" '
                f'stroke="{_CLOUD_SHADOW}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}"/>'
            )
        parts.append("</g>")

    # Dramatic diagonal camera speed-energy streaks in outer corners (safe inside viewport)
    sc_base = min(w, h) / 720.0
    for si in range(8):
        is_top = si < 4
        y_base = (24.0 + si * 28.0) * sc_base if is_top else h - (24.0 + (si - 4) * 28.0) * sc_base
        x_start = 18.0 * sc_base if is_top else w - 18.0 * sc_base
        dx = (115.0 + (si % 3) * 35.0) * sc_base * (1.0 if is_top else -1.0)
        dy = (26.0 if view == "3/4" else 10.0) * sc_base * (1.0 if is_top else -1.0)
        parts.append(
            f'<line x1="{_fmt(x_start)}" y1="{_fmt(y_base)}" '
            f'x2="{_fmt(x_start + dx)}" y2="{_fmt(y_base + dy)}" '
            f'stroke="{_CREAM_GOLD if si % 2 == 0 else _CLOUD_TOP}" '
            f'stroke-width="{_fmt(max(1.0, 2.2 * sc_base))}" stroke-linecap="round" opacity="0.44"/>'
        )

    return defs, f'<g id="{u}_abackdrop">{"".join(parts)}</g>'


def _render_crayon_grain_overlay(w: int, h: int, u: str) -> str:
    """Subtle warm-parchment crayon paper grain stipple overlay (zero border bleed)."""
    dots: List[str] = []
    cols = 18
    rows = 10
    for r in range(rows):
        for c in range(cols):
            seed = r * 31 + c * 17 + 7
            px = (c + 0.25 + _hash01(seed) * 0.5) * (w / float(cols))
            py = (r + 0.25 + _hash01(seed + 13) * 0.5) * (h / float(rows))
            rad = 0.9 + _hash01(seed + 29) * 1.4
            col = _INK_SOFT if (r + c) % 2 == 0 else _CREAM_GOLD
            dots.append(f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(rad)}" fill="{col}" opacity="0.09"/>')
    return f'<g id="{u}_grain">{"".join(dots)}</g>'



# ---------------------------------------------------------------------------
# 7B. OVERHEAD 40° & 60° AERIAL CHARIOT-VS-CHARIOT ARROW DUEL ENGINE (v96.0.0)
# ---------------------------------------------------------------------------

def _overhead_faction_style(archer_key: str) -> Dict[str, str]:
    """Return faction-accurate warm-crayon colors for overhead 40°/60° chariots."""
    key = (archer_key or "arjuna").strip().lower()
    if key == "karna":
        return {
            "canopy_top": _CRIMSON,
            "canopy_lit": _VERMILION,
            "canopy_shade": _PLUM_DARK,
            "trim": _GOLD_BRIGHT,
            "hull": _BRONZE_DARK,
            "hull_lit": _BRONZE_MID,
            "horse_body": _HORSE_BAY,
            "horse_shade": _HORSE_BAY_SHADE,
            "horse_mane": _INK_DEEP,
            "caparison": _CRIMSON,
            "banner": _CRIMSON,
            "banner_trim": _GOLD_SOLAR,
            "emblem": "naga",
            "archer_skin": _TAN_SKIN,
            "archer_tunic": _CRIMSON,
            "archer_crown": _GOLD_BRIGHT,
            "charioteer_skin": _TAN_SKIN,
            "charioteer_tunic": _BRONZE_MID,
            "has_krishna": "0",
        }
    if key == "rama":
        return {
            "canopy_top": _SAFFRON,
            "canopy_lit": _GOLD_SOLAR,
            "canopy_shade": _GOLD_DEEP,
            "trim": _CREAM_GOLD,
            "hull": _WOOD_WARM,
            "hull_lit": _GOLD_BRIGHT,
            "horse_body": _HORSE_CREAM,
            "horse_shade": _HORSE_CREAM_SHADE,
            "horse_mane": _GOLD_DEEP,
            "caparison": _SAFFRON,
            "banner": _SAFFRON,
            "banner_trim": _CREAM_GOLD,
            "emblem": "garuda",
            "archer_skin": _AZURE_WARM,
            "archer_tunic": _GOLD_SOLAR,
            "archer_crown": _GOLD_BRIGHT,
            "charioteer_skin": _TAN_SKIN,
            "charioteer_tunic": _GOLD_BRIGHT,
            "has_krishna": "0",
        }
    if key == "ravana":
        return {
            "canopy_top": _PLUM_MID,
            "canopy_lit": _PLUM_LIGHT,
            "canopy_shade": _PLUM_DARK,
            "trim": _GOLD_DEEP,
            "hull": _PLUM_DARK,
            "hull_lit": _BRONZE_DARK,
            "horse_body": _HORSE_DARK,
            "horse_shade": _HORSE_DARK_SHADE,
            "horse_mane": _INK_DEEP,
            "caparison": _PLUM_MID,
            "banner": _PLUM_MID,
            "banner_trim": _VERMILION,
            "emblem": "serpent",
            "archer_skin": _OCHRE_MID,
            "archer_tunic": _PLUM_DARK,
            "archer_crown": _GOLD_DEEP,
            "charioteer_skin": _OCHRE_MID,
            "charioteer_tunic": _CRIMSON,
            "has_krishna": "0",
        }
    # Default: Arjuna (Pandava white Agni-steeds + Krishna Parthasarathi + Kapi-dhwaja)
    return {
        "canopy_top": _GOLD_BRIGHT,
        "canopy_lit": _GOLD_SOLAR,
        "canopy_shade": _GOLD_DEEP,
        "trim": _CREAM_GOLD,
        "hull": _WOOD_WARM,
        "hull_lit": _GOLD_BRIGHT,
        "horse_body": _HORSE_CREAM,
        "horse_shade": _HORSE_CREAM_SHADE,
        "horse_mane": _OCHRE_MID,
        "caparison": _SAFFRON,
        "banner": _GOLD_SOLAR,
        "banner_trim": _SAFFRON,
        "emblem": "hanuman",
        "archer_skin": _TAN_SKIN,
        "archer_tunic": _SAFFRON,
        "archer_crown": _GOLD_BRIGHT,
        "charioteer_skin": _AZURE_WARM,
        "charioteer_tunic": _GOLD_SOLAR,
        "has_krishna": "1",
    }


def _render_overhead_battlefield_backdrop(
    w: int,
    h: int,
    phase: float,
    pitch_deg: float,
    bg: str,
    u: str,
) -> Tuple[str, str]:
    """Render 40° high-angle or 60° bird's-eye Kurukshetra/Lanka battlefield terrain."""
    t = phase % 1.0
    is_60 = pitch_deg >= 50.0

    defs = (
        f'<linearGradient id="{u}_oh_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_PLUM_MID}"/>'
        f'<stop offset="42%" stop-color="{_CORAL_DUSK}"/>'
        f'<stop offset="100%" stop-color="{_PEACH_SKY}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_oh_sun" cx="22%" cy="10%" r="48%">'
        f'<stop offset="0%" stop-color="{_CREAM_LIGHT}" stop-opacity="0.92"/>'
        f'<stop offset="32%" stop-color="{_GOLD_SOLAR}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{_PEACH_SKY}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<linearGradient id="{u}_oh_grd40" x1="0.15" y1="0" x2="0.85" y2="1">'
        f'<stop offset="0%" stop-color="{_PEACH_SKY}"/>'
        f'<stop offset="22%" stop-color="{_OCHRE_DUST}"/>'
        f'<stop offset="62%" stop-color="{_OCHRE_MID}"/>'
        f'<stop offset="100%" stop-color="{_SIENNA_GROUND}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_oh_grd60" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{_OCHRE_DUST}"/>'
        f'<stop offset="48%" stop-color="{_OCHRE_MID}"/>'
        f'<stop offset="100%" stop-color="{_SIENNA_GROUND}"/>'
        f"</linearGradient>"
    )

    parts: List[str] = []
    scroll = (t * 160.0) % 56.0
    sc = min(w / 1280.0, h / 720.0)

    if not is_60:
        # 40° high-angle: upper horizon strip (18% height) + sweeping 2.5D battlefield
        hy = h * 0.185
        parts.append(f'<rect x="0" y="0" width="{w}" height="{_fmt(hy + 14)}" fill="url(#{u}_oh_sky)"/>')
        parts.append(f'<circle cx="{_fmt(w * 0.22)}" cy="{_fmt(h * 0.09)}" r="{_fmt(min(w, h) * 0.34)}" fill="url(#{u}_oh_sun)"/>')
        parts.append(f'<circle cx="{_fmt(w * 0.22)}" cy="{_fmt(h * 0.09)}" r="{_fmt(min(w, h) * 0.048)}" fill="{_CREAM_GOLD}" opacity="0.90"/>')
        # Distant mountain ridge along horizon
        parts.append(
            f'<path d="M 0 {_fmt(hy)} Q {_fmt(w * 0.16)} {_fmt(hy - h * 0.045)} {_fmt(w * 0.34)} {_fmt(hy - h * 0.015)} '
            f'Q {_fmt(w * 0.56)} {_fmt(hy - h * 0.055)} {_fmt(w * 0.78)} {_fmt(hy - h * 0.018)} '
            f'Q {_fmt(w * 0.90)} {_fmt(hy - h * 0.04)} {w} {_fmt(hy - h * 0.01)} L {w} {_fmt(hy + 12)} L 0 {_fmt(hy + 12)} Z" '
            f'fill="{_PLUM_DARK}" opacity="0.34"/>'
        )
        # Main 40° foreshortened battlefield earth
        parts.append(f'<rect x="0" y="{_fmt(hy)}" width="{w}" height="{_fmt(h - hy)}" fill="url(#{u}_oh_grd40)"/>')
        # Warm horizon haze band
        parts.append(
            f'<rect x="0" y="{_fmt(hy - h * 0.018)}" width="{w}" height="{_fmt(h * 0.065)}" '
            f'fill="{_PEACH_SKY}" opacity="0.30"/>'
        )
        # Sculpted battlefield terrain terraces & dry dust-corridor contours
        parts.append(
            f'<path d="M 0 {_fmt(h * 0.34)} Q {_fmt(w * 0.36)} {_fmt(h * 0.28)} {_fmt(w * 0.72)} {_fmt(h * 0.36)} '
            f'T {w} {_fmt(h * 0.31)} L {w} {_fmt(h * 0.44)} Q {_fmt(w * 0.58)} {_fmt(h * 0.49)} 0 {_fmt(h * 0.46)} Z" '
            f'fill="{_OCHRE_DUST}" opacity="0.28"/>'
        )
        parts.append(
            f'<path d="M 0 {_fmt(h * 0.62)} Q {_fmt(w * 0.44)} {_fmt(h * 0.55)} {w} {_fmt(h * 0.66)} '
            f'L {w} {_fmt(h * 0.79)} Q {_fmt(w * 0.48)} {_fmt(h * 0.72)} 0 {_fmt(h * 0.78)} Z" '
            f'fill="{_UMBER_GROUND}" opacity="0.14"/>'
        )
        # Distant infantry phalanx clusters & tiny pennants near horizon for epic scale
        for idx in range(16):
            fx = w * (0.04 + idx * 0.06)
            fy = hy + h * (0.025 + (idx % 3) * 0.016)
            is_left_army = idx < 8
            acol = _INK_SOFT if is_left_army else _PLUM_DARK
            fcol = _SAFFRON if is_left_army else _CRIMSON
            parts.append(
                f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy)}" rx="{_fmt(18.0 * sc)}" ry="{_fmt(4.2 * sc)}" '
                f'fill="{acol}" opacity="0.28"/>'
            )
            if idx % 2 == 0:
                sway = math.sin(t * 2.0 * math.pi * 2.0 + idx) * 2.2 * sc
                parts.append(
                    f'<line x1="{_fmt(fx)}" y1="{_fmt(fy)}" x2="{_fmt(fx + sway * 0.4)}" y2="{_fmt(fy - 14.0 * sc)}" '
                    f'stroke="{acol}" stroke-width="{_fmt(max(0.8, 1.3 * sc))}" opacity="0.46"/>'
                    f'<polygon points="{_fmt(fx + sway * 0.4)},{_fmt(fy - 14.0 * sc)} '
                    f'{_fmt(fx + sway + (10.0 if is_left_army else -10.0) * sc)},{_fmt(fy - 11.0 * sc)} '
                    f'{_fmt(fx + sway * 0.4)},{_fmt(fy - 8.0 * sc)}" fill="{fcol}" opacity="0.54"/>'
                )
        # Perspective chariot track lanes curving diagonally across the plain
        for lane_i, (x0, y0, cx1, cy1, x1, y1) in enumerate((
            (0.0, h * 0.86, w * 0.34, h * 0.70, w * 0.88, h * 0.34),
            (0.0, h * 0.92, w * 0.38, h * 0.76, w * 0.94, h * 0.39),
            (w * 0.14, h * 0.62, w * 0.56, h * 0.48, w, h * 0.30),
            (w * 0.18, h * 0.67, w * 0.60, h * 0.53, w, h * 0.35),
        )):
            parts.append(
                f'<path d="M {_fmt(x0)} {_fmt(y0)} Q {_fmt(cx1)} {_fmt(cy1)} {_fmt(x1)} {_fmt(y1)}" '
                f'fill="none" stroke="{_UMBER_GROUND if lane_i % 2 == 0 else _PARCHMENT}" '
                f'stroke-width="{_fmt(max(1.2, 2.8 * sc))}" stroke-dasharray="18 14" '
                f'stroke-dashoffset="{_fmt(-scroll if lane_i < 2 else scroll)}" opacity="0.26"/>'
            )
    else:
        # 60° bird's-eye top-down: pure overhead battlefield expanse
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{u}_oh_grd60)"/>')
        # Soft sunlit upper-left sheen establishing directional lighting
        parts.append(
            f'<ellipse cx="{_fmt(w * 0.18)}" cy="{_fmt(h * 0.16)}" rx="{_fmt(w * 0.42)}" ry="{_fmt(h * 0.36)}" '
            f'fill="{_CREAM_GOLD}" opacity="0.16"/>'
        )
        # Organic top-down sandy ridges & sunken battle corridor
        parts.append(
            f'<path d="M 0 {_fmt(h * 0.14)} Q {_fmt(w * 0.35)} {_fmt(h * 0.06)} {_fmt(w * 0.68)} {_fmt(h * 0.18)} '
            f'T {w} {_fmt(h * 0.12)} L {w} 0 L 0 0 Z" fill="{_SIENNA_GROUND}" opacity="0.22"/>'
        )
        parts.append(
            f'<path d="M 0 {_fmt(h * 0.84)} Q {_fmt(w * 0.42)} {_fmt(h * 0.94)} {_fmt(w * 0.78)} {_fmt(h * 0.80)} '
            f'T {w} {_fmt(h * 0.88)} L {w} {h} L 0 {h} Z" fill="{_UMBER_GROUND}" opacity="0.22"/>'
        )
        # Diagonal swept battle corridor in center
        parts.append(
            f'<path d="M {_fmt(-w * 0.05)} {_fmt(h * 0.78)} Q {_fmt(w * 0.48)} {_fmt(h * 0.50)} {_fmt(w * 1.05)} {_fmt(h * 0.22)} '
            f'L {_fmt(w * 1.05)} {_fmt(h * 0.42)} Q {_fmt(w * 0.52)} {_fmt(h * 0.66)} {_fmt(-w * 0.05)} {_fmt(h * 0.94)} Z" '
            f'fill="{_OCHRE_DUST}" opacity="0.26"/>'
        )
        # Carved top-down twin chariot wheel-ruts sweeping across the plain
        for lane_i, (x0, y0, cx1, cy1, x1, y1) in enumerate((
            (0.0, h * 0.72, w * 0.36, h * 0.60, w * 0.92, h * 0.36),
            (0.0, h * 0.78, w * 0.39, h * 0.66, w * 0.96, h * 0.42),
            (w * 0.06, h * 0.50, w * 0.55, h * 0.36, w, h * 0.22),
            (w * 0.10, h * 0.56, w * 0.59, h * 0.42, w, h * 0.28),
        )):
            parts.append(
                f'<path d="M {_fmt(x0)} {_fmt(y0)} Q {_fmt(cx1)} {_fmt(cy1)} {_fmt(x1)} {_fmt(y1)}" '
                f'fill="none" stroke="{_UMBER_GROUND if lane_i % 2 == 0 else _PARCHMENT}" '
                f'stroke-width="{_fmt(max(1.2, 2.6 * sc))}" stroke-dasharray="16 12" '
                f'stroke-dashoffset="{_fmt(-scroll if lane_i < 2 else scroll)}" opacity="0.28"/>'
            )
        # Distant top-down army formation blocks along top-left & bottom-right corners
        for cluster_i, (bx, by, is_l) in enumerate((
            (w * 0.11, h * 0.14, True),
            (w * 0.23, h * 0.11, True),
            (w * 0.82, h * 0.87, False),
            (w * 0.90, h * 0.80, False),
        )):
            ccol = _INK_SOFT if is_l else _PLUM_DARK
            fcol = _SAFFRON if is_l else _CRIMSON
            for r_i in range(2):
                for c_i in range(4):
                    px = bx + (c_i - 1.5) * 14.0 * sc
                    py = by + (r_i - 0.5) * 10.0 * sc
                    parts.append(
                        f'<ellipse cx="{_fmt(px + 3.0 * sc)}" cy="{_fmt(py + 2.5 * sc)}" '
                        f'rx="{_fmt(4.2 * sc)}" ry="{_fmt(2.8 * sc)}" fill="{_SHADOW_EARTH}" opacity="0.24"/>'
                        f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(3.4 * sc)}" '
                        f'fill="{fcol if (r_i + c_i) % 2 == 0 else ccol}" stroke="{_INK}" stroke-width="{_fmt(max(0.6, 0.9 * sc))}" opacity="0.62"/>'
                    )

    # Subtle scattered warm terrain pebbles & dry grass tufts (never obscuring center)
    for pi in range(18):
        px = w * (0.05 + _hash01(pi * 23 + 3) * 0.90)
        py = h * ((0.24 if not is_60 else 0.08) + _hash01(pi * 37 + 11) * (0.70 if not is_60 else 0.84))
        pr = (2.2 + _hash01(pi * 41 + 7) * 3.4) * sc
        parts.append(
            f'<ellipse cx="{_fmt(px + 2.5 * sc)}" cy="{_fmt(py + 1.8 * sc)}" rx="{_fmt(pr * 1.2)}" ry="{_fmt(pr * 0.6)}" '
            f'fill="{_SHADOW_EARTH}" opacity="0.18"/>'
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(pr)}" ry="{_fmt(pr * 0.55)}" '
            f'fill="{_UMBER_GROUND if pi % 2 == 0 else _OCHRE_DUST}" opacity="0.34"/>'
        )

    return defs, f'<g id="{u}_oh_backdrop">{"".join(parts)}</g>'


def _render_overhead_war_chariot(
    cx: float,
    cy: float,
    phase: float,
    scale: float,
    archer_key: str,
    facing: int,
    pitch_deg: float,
    pal: Dict[str, str],
    u: str,
) -> Tuple[str, Tuple[float, float]]:
    """Render a crisp 40° or 60° overhead 4-horse war chariot; returns (svg, bow_anchor_xy).

    Features:
    - Directional upper-left sun-cast shadows beneath all 4 horses, wheels, hull & canopy
    - Restrained dust wake (scale strictly <= 0.62) tucked behind hooves & wheels
    - Staggered 4-horse gallop team with animated stride, mane, caparison & streaming tails
    - Taut golden reins from charioteer to all 4 horse bridles
    - Sculpted foreshortened multi-tier Indian ratha canopy with central kalasha finial
    - Animated fluttering faction war banner (Kapi/Naga/Garuda/Serpent dhwaja)
    """
    st = _overhead_faction_style(archer_key)
    d = 1.0 if facing >= 0 else -1.0
    is_60 = pitch_deg >= 50.0
    t = phase % 1.0
    sc = max(0.18, _finite_float(scale, 1.0))

    # Subtle diagonal charge yaw angle (visual slant while keeping canopy & shadows world-aligned!)
    yaw_deg = -12.0 * d if not is_60 else -16.0 * d
    yaw_rad = math.radians(yaw_deg)
    cos_y = math.cos(yaw_rad)
    sin_y = math.sin(yaw_rad)

    def _pt(lx: float, ly: float, lz: float = 0.0) -> Tuple[float, float]:
        """Project chariot-local (forward lx, lateral ly, height lz) to screen (x, y)."""
        # Mirror forward axis by facing d; lateral axis squashed slightly by camera pitch
        fx = lx * d * sc
        fy = ly * (0.92 if is_60 else 0.66) * sc
        rx = fx * cos_y - fy * sin_y
        ry = fx * sin_y + fy * cos_y
        # World-space vertical lift for height lz (stronger in 40°, foreshortened in 60°)
        lift = lz * (0.78 if not is_60 else 0.44) * sc
        return cx + rx, cy + ry - lift

    # Sun-cast directional shadow offset (upper-left sun -> lower-right ground shadow)
    sh_dx = (19.0 if not is_60 else 15.0) * sc
    sh_dy = (13.0 if not is_60 else 12.0) * sc

    parts: List[str] = []

    # ------------------------------------------------------------------
    # LAYER A: DIRECTIONAL SUN-CAST SHADOWS (HORSES, WHEELS, HULL, CANOPY)
    # ------------------------------------------------------------------
    shadow_parts: List[str] = []
    # Canopy + hull shadow on ground
    hx_s, hy_s = _pt(-16.0, 0.0, 0.0)
    shadow_parts.append(
        f'<ellipse cx="{_fmt(hx_s + sh_dx * 1.25)}" cy="{_fmt(hy_s + sh_dy * 1.15)}" '
        f'rx="{_fmt(62.0 * sc)}" ry="{_fmt((34.0 if is_60 else 24.0) * sc)}" '
        f'transform="rotate({_fmt(yaw_deg)} {_fmt(hx_s + sh_dx * 1.25)} {_fmt(hy_s + sh_dy * 1.15)})" '
        f'fill="{_SHADOW_EARTH}" opacity="0.32"/>'
    )
    # Banner ground shadow
    bx_s, by_s = _pt(-96.0, -8.0, 0.0)
    shadow_parts.append(
        f'<ellipse cx="{_fmt(bx_s + sh_dx * 1.8)}" cy="{_fmt(by_s + sh_dy * 1.6)}" '
        f'rx="{_fmt(34.0 * sc)}" ry="{_fmt(9.5 * sc)}" '
        f'transform="rotate({_fmt(yaw_deg)} {_fmt(bx_s + sh_dx * 1.8)} {_fmt(by_s + sh_dy * 1.6)})" '
        f'fill="{_SHADOW_EARTH}" opacity="0.20"/>'
    )

    # 4-horse lane definitions: (lateral_y, forward_stagger, stride_phase_offset)
    horse_lanes = [
        (-40.0, 108.0, 0.00),
        (-13.5, 122.0, 0.24),
        (13.5, 118.0, 0.52),
        (40.0, 104.0, 0.76),
    ]
    for lane_y, fwd_x, st_off in horse_lanes:
        stride = math.sin((t + st_off) * 2.0 * math.pi * 2.0)
        sx, sy = _pt(fwd_x + stride * 5.0, lane_y, 0.0)
        shadow_parts.append(
            f'<ellipse cx="{_fmt(sx + sh_dx * 0.85)}" cy="{_fmt(sy + sh_dy * 0.85)}" '
            f'rx="{_fmt(29.0 * sc)}" ry="{_fmt((10.5 if is_60 else 8.2) * sc)}" '
            f'transform="rotate({_fmt(yaw_deg)} {_fmt(sx + sh_dx * 0.85)} {_fmt(sy + sh_dy * 0.85)})" '
            f'fill="{_SHADOW_EARTH}" opacity="0.30"/>'
        )
    parts.append(f'<g id="{u}_shadows">{"".join(shadow_parts)}</g>')

    # ------------------------------------------------------------------
    # LAYER B: RESTRAINED DUST WAKES (STRICTLY scale <= 0.62)
    # ------------------------------------------------------------------
    dust_sc = min(0.60, sc * 0.56)
    dust_parts: List[str] = []
    # Compact wheel-wake dust puffs behind rear wheels
    for wy_side in (-42.0, 42.0):
        for k in range(3):
            frac = (k / 3.0 + t * 0.9) % 1.0
            dx_p, dy_p = _pt(-62.0 - frac * 68.0, wy_side + math.sin(frac * 6.0 + k) * 5.0, 0.0)
            pr = (9.0 + frac * 11.0) * dust_sc
            op = math.sin(frac * math.pi) * 0.34
            dust_parts.append(
                f'<circle cx="{_fmt(dx_p)}" cy="{_fmt(dy_p)}" r="{_fmt(pr)}" '
                f'fill="{_OCHRE_DUST if k % 2 == 0 else _CLOUD_MID}" '
                f'stroke="{_OCHRE_MID}" stroke-width="{_fmt(max(0.6, 1.1 * dust_sc))}" opacity="{_fmt(op)}"/>'
            )
    # Tiny restrained hoof-kick puffs tucked strictly behind horses' hind hooves
    for idx_h, (lane_y, fwd_x, st_off) in enumerate(horse_lanes):
        frac = (t * 1.2 + st_off) % 1.0
        hx_d, hy_d = _pt(fwd_x - 32.0 - frac * 22.0, lane_y, 0.0)
        hr = (5.5 + frac * 6.5) * dust_sc
        hop = math.sin(frac * math.pi) * 0.30
        dust_parts.append(
            f'<circle cx="{_fmt(hx_d)}" cy="{_fmt(hy_d)}" r="{_fmt(hr)}" '
            f'fill="{_OCHRE_DUST}" opacity="{_fmt(hop)}"/>'
        )
    parts.append(f'<g id="{u}_dust">{"".join(dust_parts)}</g>')

    # ------------------------------------------------------------------
    # LAYER C: DRAW-POLES, YOKE BAR & STAGGERED 4-HORSE GALLOP TEAM
    # ------------------------------------------------------------------
    yoke_l = _pt(112.0, -44.0, 12.0)
    yoke_r = _pt(112.0, 44.0, 12.0)
    prow_l = _pt(38.0, -14.0, 14.0)
    prow_r = _pt(38.0, 14.0, 14.0)
    parts.append(
        f'<g id="{u}_harness">'
        f'<line x1="{_fmt(prow_l[0])}" y1="{_fmt(prow_l[1])}" x2="{_fmt(yoke_l[0])}" y2="{_fmt(yoke_l[1])}" '
        f'stroke="{_WOOD_DARK}" stroke-width="{_fmt(max(1.4, 3.4 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(prow_r[0])}" y1="{_fmt(prow_r[1])}" x2="{_fmt(yoke_r[0])}" y2="{_fmt(yoke_r[1])}" '
        f'stroke="{_WOOD_DARK}" stroke-width="{_fmt(max(1.4, 3.4 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(yoke_l[0])}" y1="{_fmt(yoke_l[1])}" x2="{_fmt(yoke_r[0])}" y2="{_fmt(yoke_r[1])}" '
        f'stroke="{_GOLD_DEEP}" stroke-width="{_fmt(max(1.8, 4.4 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(yoke_l[0])}" y1="{_fmt(yoke_l[1])}" x2="{_fmt(yoke_r[0])}" y2="{_fmt(yoke_r[1])}" '
        f'stroke="{_GOLD_SOLAR}" stroke-width="{_fmt(max(0.8, 1.8 * sc))}" stroke-linecap="round"/>'
        f"</g>"
    )

    bridle_anchors: List[Tuple[float, float]] = []
    horse_parts: List[str] = []
    # Sort horses back-to-front by screen Y so nearer horses naturally overlap farther horses
    sorted_lanes = sorted(
        enumerate(horse_lanes),
        key=lambda item: _pt(item[1][1], item[1][0], 0.0)[1],
    )
    for h_idx, (lane_y, fwd_x, st_off) in sorted_lanes:
        stride = math.sin((t + st_off) * 2.0 * math.pi * 2.0)
        lift_bob = abs(math.cos((t + st_off) * 2.0 * math.pi * 2.0)) * 5.0
        bx = fwd_x + stride * 6.5
        body_c = _pt(bx, lane_y, 14.0 + lift_bob)
        croup = _pt(bx - 18.0, lane_y, 13.0 + lift_bob)
        chest = _pt(bx + 17.0, lane_y, 15.0 + lift_bob)
        head = _pt(bx + 32.0 + stride * 2.5, lane_y, 24.0 + lift_bob * 1.2)
        snout = _pt(bx + 41.0 + stride * 2.5, lane_y, 21.0 + lift_bob * 1.1)
        bridle_anchors.append(head)

        # Animated galloping forelegs & hindlegs
        fleg1 = _pt(bx + 26.0 + stride * 12.0, lane_y - 4.0, 2.0)
        fleg2 = _pt(bx + 18.0 - stride * 10.0, lane_y + 4.0, 2.0)
        hleg1 = _pt(bx - 24.0 - stride * 12.0, lane_y - 4.0, 2.0)
        hleg2 = _pt(bx - 16.0 + stride * 9.0, lane_y + 4.0, 2.0)
        for p_start, p_end in ((chest, fleg1), (chest, fleg2), (croup, hleg1), (croup, hleg2)):
            horse_parts.append(
                f'<line x1="{_fmt(p_start[0])}" y1="{_fmt(p_start[1])}" x2="{_fmt(p_end[0])}" y2="{_fmt(p_end[1])}" '
                f'stroke="{_INK}" stroke-width="{_fmt(max(1.6, 4.0 * sc))}" stroke-linecap="round"/>'
                f'<line x1="{_fmt(p_start[0])}" y1="{_fmt(p_start[1])}" x2="{_fmt(p_end[0])}" y2="{_fmt(p_end[1])}" '
                f'stroke="{st["horse_shade"]}" stroke-width="{_fmt(max(0.9, 2.2 * sc))}" stroke-linecap="round"/>'
            )

        # Streaming tail
        tail_wave = math.sin((t + st_off) * 2.0 * math.pi * 2.0 + 1.2) * 5.0
        tail_mid = _pt(bx - 30.0, lane_y + tail_wave * 0.5, 15.0)
        tail_tip = _pt(bx - 42.0, lane_y + tail_wave, 11.0)
        horse_parts.append(
            f'<path d="M {_fmt(croup[0])} {_fmt(croup[1])} Q {_fmt(tail_mid[0])} {_fmt(tail_mid[1])} {_fmt(tail_tip[0])} {_fmt(tail_tip[1])}" '
            f'fill="none" stroke="{st["horse_mane"]}" stroke-width="{_fmt(max(1.5, 3.6 * sc))}" stroke-linecap="round"/>'
        )

        # Sculpted overhead horse torso/back
        horse_parts.append(
            f'<ellipse cx="{_fmt(body_c[0])}" cy="{_fmt(body_c[1])}" '
            f'rx="{_fmt(23.5 * sc)}" ry="{_fmt((9.6 if is_60 else 8.4) * sc)}" '
            f'transform="rotate({_fmt(yaw_deg)} {_fmt(body_c[0])} {_fmt(body_c[1])})" '
            f'fill="{st["horse_body"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.1, 2.2 * sc))}"/>'
        )
        # Sculpted saddle blanket / war caparison with golden border trim
        cap_w = 19.0 * sc
        cap_h = (13.0 if is_60 else 10.6) * sc
        horse_parts.append(
            f'<rect x="{_fmt(body_c[0] - cap_w * 0.5)}" y="{_fmt(body_c[1] - cap_h * 0.5)}" '
            f'width="{_fmt(cap_w)}" height="{_fmt(cap_h)}" rx="{_fmt(3.2 * sc)}" '
            f'transform="rotate({_fmt(yaw_deg)} {_fmt(body_c[0])} {_fmt(body_c[1])})" '
            f'fill="{st["caparison"]}" stroke="{st["trim"]}" stroke-width="{_fmt(max(0.9, 1.7 * sc))}"/>'
            f'<line x1="{_fmt(body_c[0] - cap_w * 0.36)}" y1="{_fmt(body_c[1])}" '
            f'x2="{_fmt(body_c[0] + cap_w * 0.36)}" y2="{_fmt(body_c[1])}" '
            f'transform="rotate({_fmt(yaw_deg)} {_fmt(body_c[0])} {_fmt(body_c[1])})" '
            f'stroke="{st["trim"]}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}" opacity="0.88"/>'
        )
        # Neck + head + snout + golden bridle & war plume
        horse_parts.append(
            f'<line x1="{_fmt(chest[0])}" y1="{_fmt(chest[1])}" x2="{_fmt(head[0])}" y2="{_fmt(head[1])}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(3.6, 9.8 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(chest[0])}" y1="{_fmt(chest[1])}" x2="{_fmt(head[0])}" y2="{_fmt(head[1])}" '
            f'stroke="{st["horse_body"]}" stroke-width="{_fmt(max(2.4, 6.8 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(head[0])}" y1="{_fmt(head[1])}" x2="{_fmt(snout[0])}" y2="{_fmt(snout[1])}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(2.6, 7.2 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(head[0])}" y1="{_fmt(head[1])}" x2="{_fmt(snout[0])}" y2="{_fmt(snout[1])}" '
            f'stroke="{st["horse_body"]}" stroke-width="{_fmt(max(1.6, 4.6 * sc))}" stroke-linecap="round"/>'
            # Mane ridge & golden headstall plume
            f'<line x1="{_fmt(chest[0])}" y1="{_fmt(chest[1])}" x2="{_fmt(head[0])}" y2="{_fmt(head[1])}" '
            f'stroke="{st["horse_mane"]}" stroke-width="{_fmt(max(0.9, 2.0 * sc))}" stroke-dasharray="4 2" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(head[0])}" cy="{_fmt(head[1] - 2.5 * sc)}" r="{_fmt(max(1.6, 3.2 * sc))}" '
            f'fill="{st["caparison"]}" stroke="{st["trim"]}" stroke-width="{_fmt(max(0.7, 1.2 * sc))}"/>'
        )
    parts.append(f'<g id="{u}_horses">{"".join(horse_parts)}</g>')

    # ------------------------------------------------------------------
    # LAYER D: SPOKED CHARIOT WHEELS & ARMORED RATHA HULL
    # ------------------------------------------------------------------
    wheel_parts: List[str] = []
    wheel_rot = (t * 360.0 * 2.0) * d
    for w_side in (-42.0, 42.0):
        wc = _pt(-18.0, w_side, 10.0)
        w_rx = 26.0 * sc
        w_ry = (9.5 if is_60 else 15.5) * sc
        wheel_parts.append(
            f'<g transform="translate({_fmt(wc[0])} {_fmt(wc[1])}) rotate({_fmt(yaw_deg)})">'
            f'<ellipse cx="0" cy="0" rx="{_fmt(w_rx)}" ry="{_fmt(w_ry)}" '
            f'fill="{_WOOD_DARK}" stroke="{_INK}" stroke-width="{_fmt(max(1.4, 3.2 * sc))}"/>'
            f'<ellipse cx="0" cy="0" rx="{_fmt(w_rx * 0.84)}" ry="{_fmt(w_ry * 0.80)}" '
            f'fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="{_fmt(max(1.0, 2.2 * sc))}"/>'
        )
        for sp_i in range(6):
            ang = math.radians(wheel_rot + sp_i * 60.0)
            wheel_parts.append(
                f'<line x1="0" y1="0" x2="{_fmt(math.cos(ang) * w_rx * 0.82)}" y2="{_fmt(math.sin(ang) * w_ry * 0.78)}" '
                f'stroke="{_GOLD_SOLAR}" stroke-width="{_fmt(max(0.8, 1.6 * sc))}"/>'
            )
        wheel_parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(max(1.8, 4.0 * sc))}" fill="{_GOLD_SOLAR}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.4 * sc))}"/>'
            "</g>"
        )

    # Armored chariot hull deck + curved gilded prow
    p_fl = _pt(36.0, -28.0, 16.0)
    p_prow = _pt(52.0, 0.0, 18.0)
    p_fr = _pt(36.0, 28.0, 16.0)
    p_rr = _pt(-54.0, 32.0, 16.0)
    p_rl = _pt(-54.0, -32.0, 16.0)
    hull_pts = " ".join(f"{_fmt(p[0])},{_fmt(p[1])}" for p in (p_rl, p_fl, p_prow, p_fr, p_rr))
    parts.append(
        f'<g id="{u}_hull">'
        f'{"".join(wheel_parts)}'
        f'<polygon points="{hull_pts}" fill="{st["hull"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.4, 2.8 * sc))}" stroke-linejoin="round"/>'
        f'<polyline points="{_fmt(p_fl[0])},{_fmt(p_fl[1])} {_fmt(p_prow[0])},{_fmt(p_prow[1])} {_fmt(p_fr[0])},{_fmt(p_fr[1])}" '
        f'fill="none" stroke="{st["trim"]}" stroke-width="{_fmt(max(1.4, 3.2 * sc))}" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</g>"
    )

    # ------------------------------------------------------------------
    # LAYER E: CHARIOTEER, TAUT GOLDEN REINS & ARCHER WITH DRAWN BOW
    # ------------------------------------------------------------------
    chr_pos = _pt(22.0, 0.0, 29.0)
    reins_hand = _pt(30.0, 0.0, 26.0)
    reins_parts: List[str] = []
    for ba in bridle_anchors:
        mid_x = (reins_hand[0] + ba[0]) * 0.5
        mid_y = (reins_hand[1] + ba[1]) * 0.5 + 3.5 * sc
        reins_parts.append(
            f'<path d="M {_fmt(reins_hand[0])} {_fmt(reins_hand[1])} Q {_fmt(mid_x)} {_fmt(mid_y)} {_fmt(ba[0])} {_fmt(ba[1])}" '
            f'fill="none" stroke="{_INK}" stroke-width="{_fmt(max(1.1, 2.3 * sc))}" stroke-linecap="round" opacity="0.72"/>'
            f'<path d="M {_fmt(reins_hand[0])} {_fmt(reins_hand[1])} Q {_fmt(mid_x)} {_fmt(mid_y)} {_fmt(ba[0])} {_fmt(ba[1])}" '
            f'fill="none" stroke="{_GOLD_SOLAR}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}" stroke-linecap="round" opacity="0.95"/>'
        )

    # Charioteer figure (Krishna for Arjuna, golden/bronze charioteer for others)
    chr_svg = (
        f'<ellipse cx="{_fmt(chr_pos[0])}" cy="{_fmt(chr_pos[1] + 4.0 * sc)}" rx="{_fmt(10.5 * sc)}" ry="{_fmt(7.2 * sc)}" '
        f'fill="{st["charioteer_tunic"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}"/>'
        f'<circle cx="{_fmt(chr_pos[0])}" cy="{_fmt(chr_pos[1] - 4.0 * sc)}" r="{_fmt(6.5 * sc)}" '
        f'fill="{st["charioteer_skin"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 1.8 * sc))}"/>'
        f'<circle cx="{_fmt(chr_pos[0])}" cy="{_fmt(chr_pos[1] - 7.5 * sc)}" r="{_fmt(3.2 * sc)}" '
        f'fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.2 * sc))}"/>'
    )

    # Heroic archer leaning dynamically on the open front-flank with taut glowing divine bow
    flank_s = 1.0 if d > 0 else -1.0
    arc_pos = _pt(10.0, 26.0 * flank_s, 36.0)
    bow_c = _pt(34.0, 30.0 * flank_s, 40.0)
    bow_top = _pt(24.0, 38.0 * flank_s, 62.0)
    bow_bot = _pt(24.0, 20.0 * flank_s, 18.0)
    bow_mid = _pt(44.0, 30.0 * flank_s, 40.0)
    archer_svg = (
        f'<ellipse cx="{_fmt(arc_pos[0])}" cy="{_fmt(arc_pos[1] + 4.0 * sc)}" rx="{_fmt(12.5 * sc)}" ry="{_fmt(8.2 * sc)}" '
        f'fill="{st["archer_tunic"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.1, 2.2 * sc))}"/>'
        f'<circle cx="{_fmt(arc_pos[0])}" cy="{_fmt(arc_pos[1] - 5.0 * sc)}" r="{_fmt(7.5 * sc)}" '
        f'fill="{st["archer_skin"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}"/>'
        f'<polygon points="{_fmt(arc_pos[0] - 5.0 * sc)},{_fmt(arc_pos[1] - 9.0 * sc)} '
        f'{_fmt(arc_pos[0])},{_fmt(arc_pos[1] - 19.0 * sc)} {_fmt(arc_pos[0] + 5.0 * sc)},{_fmt(arc_pos[1] - 9.0 * sc)}" '
        f'fill="{st["archer_crown"]}" stroke="{_INK}" stroke-width="{_fmt(max(0.8, 1.5 * sc))}"/>'
        # Curved divine bow + glowing bowstring + nocked arrow
        f'<path d="M {_fmt(bow_top[0])} {_fmt(bow_top[1])} Q {_fmt(bow_mid[0])} {_fmt(bow_mid[1])} {_fmt(bow_bot[0])} {_fmt(bow_bot[1])}" '
        f'fill="none" stroke="{_INK}" stroke-width="{_fmt(max(2.2, 4.8 * sc))}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(bow_top[0])} {_fmt(bow_top[1])} Q {_fmt(bow_mid[0])} {_fmt(bow_mid[1])} {_fmt(bow_bot[0])} {_fmt(bow_bot[1])}" '
        f'fill="none" stroke="{pal["shaft"]}" stroke-width="{_fmt(max(1.2, 2.6 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(bow_top[0])}" y1="{_fmt(bow_top[1])}" x2="{_fmt(arc_pos[0])}" y2="{_fmt(arc_pos[1])}" '
        f'stroke="{pal["core"]}" stroke-width="{_fmt(max(0.8, 1.5 * sc))}"/>'
        f'<line x1="{_fmt(bow_bot[0])}" y1="{_fmt(bow_bot[1])}" x2="{_fmt(arc_pos[0])}" y2="{_fmt(arc_pos[1])}" '
        f'stroke="{pal["core"]}" stroke-width="{_fmt(max(0.8, 1.5 * sc))}"/>'
        f'<line x1="{_fmt(arc_pos[0])}" y1="{_fmt(arc_pos[1])}" x2="{_fmt(bow_mid[0] + d * 10.0 * sc)}" y2="{_fmt(bow_mid[1])}" '
        f'stroke="{pal["core"]}" stroke-width="{_fmt(max(1.2, 2.6 * sc))}" stroke-linecap="round"/>'
    )
    parts.append(f'<g id="{u}_reins_chr">{"".join(reins_parts)}{chr_svg}</g>')

    # ------------------------------------------------------------------
    # LAYER F: SCULPTED FORESHORTENED CHARIOT CANOPY & FLUTTERING DHWAJA
    # ------------------------------------------------------------------
    canopy_z = 54.0 if not is_60 else 44.0
    # 4 gilded corner pillars supporting the canopy
    pillar_corners = [(-44.0, -26.0), (18.0, -24.0), (18.0, 24.0), (-44.0, 26.0)]
    pillar_parts: List[str] = []
    for px_c, py_c in pillar_corners:
        p_bot = _pt(px_c, py_c, 16.0)
        p_top = _pt(px_c, py_c, canopy_z)
        pillar_parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{_INK}" stroke-width="{_fmt(max(1.6, 3.6 * sc))}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{st["trim"]}" stroke-width="{_fmt(max(0.8, 1.8 * sc))}" stroke-linecap="round"/>'
        )

    # Sculpted 2-tier foreshortened mandapa canopy roof
    can_c = _pt(-14.0, 0.0, canopy_z + 4.0)
    can_peak = _pt(-14.0, 0.0, canopy_z + 24.0)
    eave_pts_raw = [
        _pt(-50.0, -32.0, canopy_z),
        _pt(24.0, -30.0, canopy_z),
        _pt(24.0, 30.0, canopy_z),
        _pt(-50.0, 32.0, canopy_z),
    ]
    eave_str = " ".join(f"{_fmt(p[0])},{_fmt(p[1])}" for p in eave_pts_raw)
    tier2_pts_raw = [
        _pt(-38.0, -21.0, canopy_z + 11.0),
        _pt(12.0, -19.0, canopy_z + 11.0),
        _pt(12.0, 19.0, canopy_z + 11.0),
        _pt(-38.0, 21.0, canopy_z + 11.0),
    ]
    tier2_str = " ".join(f"{_fmt(p[0])},{_fmt(p[1])}" for p in tier2_pts_raw)

    # Directional roof facet shading (upper-left lit, lower-right shaded)
    lit_facet = f"{_fmt(eave_pts_raw[0][0])},{_fmt(eave_pts_raw[0][1])} {_fmt(eave_pts_raw[1][0])},{_fmt(eave_pts_raw[1][1])} {_fmt(can_peak[0])},{_fmt(can_peak[1])}"
    shade_facet = f"{_fmt(eave_pts_raw[2][0])},{_fmt(eave_pts_raw[2][1])} {_fmt(eave_pts_raw[3][0])},{_fmt(eave_pts_raw[3][1])} {_fmt(can_peak[0])},{_fmt(can_peak[1])}"

    canopy_svg = (
        f'<g id="{u}_canopy">'
        f'{"".join(pillar_parts)}'
        # Lower sculpted eave slab
        f'<polygon points="{eave_str}" fill="{st["canopy_top"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.5, 3.0 * sc))}" stroke-linejoin="round"/>'
        f'<polygon points="{lit_facet}" fill="{st["canopy_lit"]}" opacity="0.58"/>'
        f'<polygon points="{shade_facet}" fill="{st["canopy_shade"]}" opacity="0.46"/>'
        # Inner stepped shikhara tier
        f'<polygon points="{tier2_str}" fill="{st["canopy_top"]}" stroke="{st["trim"]}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}" stroke-linejoin="round"/>'
        # Carved diagonal ribs meeting at the central kalasha spire
        + "".join(
            f'<line x1="{_fmt(ep[0])}" y1="{_fmt(ep[1])}" x2="{_fmt(can_peak[0])}" y2="{_fmt(can_peak[1])}" '
            f'stroke="{st["trim"]}" stroke-width="{_fmt(max(0.9, 1.8 * sc))}" opacity="0.88"/>'
            for ep in eave_pts_raw
        )
        # Corner lotus finials
        + "".join(
            f'<circle cx="{_fmt(ep[0])}" cy="{_fmt(ep[1])}" r="{_fmt(max(1.6, 3.2 * sc))}" '
            f'fill="{st["trim"]}" stroke="{_INK}" stroke-width="{_fmt(max(0.7, 1.3 * sc))}"/>'
            for ep in eave_pts_raw
        )
        # Central golden kalasha spire
        + f'<circle cx="{_fmt(can_peak[0])}" cy="{_fmt(can_peak[1])}" r="{_fmt(max(3.2, 6.8 * sc))}" '
        f'fill="{_GOLD_BRIGHT}" stroke="{_INK}" stroke-width="{_fmt(max(1.0, 2.0 * sc))}"/>'
        f'<circle cx="{_fmt(can_peak[0] - 1.5 * sc)}" cy="{_fmt(can_peak[1] - 1.8 * sc)}" r="{_fmt(max(1.4, 2.6 * sc))}" '
        f'fill="{_CREAM_GOLD}"/>'
        f"</g>"
    )

    # Tall fluttering rear war-banner (Dhwaja) streaming cleanly behind canopy
    pole_bot = _pt(-48.0, -18.0, 18.0)
    pole_top = _pt(-54.0, -18.0, canopy_z + 36.0)
    f_wave = math.sin(t * 2.0 * math.pi * 2.0) * 7.0
    flag_mid = _pt(-84.0, -18.0 + f_wave, canopy_z + 32.0)
    flag_tip = _pt(-114.0, -18.0 - f_wave * 0.7, canopy_z + 26.0)
    flag_bot = _pt(-54.0, -18.0, canopy_z + 18.0)
    flag_mid_b = _pt(-84.0, -18.0 + f_wave, canopy_z + 21.0)
    banner_svg = (
        f'<g id="{u}_dhwaja">'
        f'<line x1="{_fmt(pole_bot[0])}" y1="{_fmt(pole_bot[1])}" x2="{_fmt(pole_top[0])}" y2="{_fmt(pole_top[1])}" '
        f'stroke="{_INK}" stroke-width="{_fmt(max(1.6, 3.4 * sc))}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(pole_bot[0])}" y1="{_fmt(pole_bot[1])}" x2="{_fmt(pole_top[0])}" y2="{_fmt(pole_top[1])}" '
        f'stroke="{_GOLD_SOLAR}" stroke-width="{_fmt(max(0.8, 1.6 * sc))}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(pole_top[0])} {_fmt(pole_top[1])} Q {_fmt(flag_mid[0])} {_fmt(flag_mid[1])} {_fmt(flag_tip[0])} {_fmt(flag_tip[1])} '
        f'Q {_fmt(flag_mid_b[0])} {_fmt(flag_mid_b[1])} {_fmt(flag_bot[0])} {_fmt(flag_bot[1])} Z" '
        f'fill="{st["banner"]}" stroke="{_INK}" stroke-width="{_fmt(max(1.1, 2.2 * sc))}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt((pole_top[0] + flag_mid[0]) * 0.5)}" cy="{_fmt((pole_top[1] + flag_bot[1]) * 0.5)}" '
        f'r="{_fmt(max(2.0, 4.2 * sc))}" fill="{st["banner_trim"]}" opacity="0.92"/>'
        f"</g>"
    )

    parts.append(canopy_svg)
    parts.append(f'<g id="{u}_archer_hero">{archer_svg}</g>')
    parts.append(banner_svg)
    return f'<g id="{u}_oh_chariot">{"".join(parts)}</g>', bow_c


def _render_crisp_astra_clash(
    cx: float,
    cy: float,
    phase: float,
    left_pal: Dict[str, str],
    right_pal: Dict[str, str],
    scale: float,
    pitch_deg: float,
    u: str,
    burst_idx: int = 0,
) -> str:
    """Render a razor-sharp mid-air Astra arrow-clash spark burst with perspective shockwave."""
    pulse = 0.76 + 0.24 * math.sin((phase * 2.0 * math.pi * 2.0) + burst_idx * 1.7)
    rot = (phase * 64.0 + burst_idx * 41.0) % 360.0
    squash = 0.56 if pitch_deg >= 50.0 else 0.72
    r_core = 12.5 * scale * pulse
    r_ring = 34.0 * scale * (0.86 + 0.20 * pulse)

    parts: List[str] = [
        # Subtle warm radial flash
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_core * 2.3)}" fill="{left_pal["glow"]}" opacity="0.24"/>',
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_core * 1.45)}" fill="{right_pal["spark"]}" opacity="0.34"/>',
        # Crisp perspective-foreshortened concentric shockwave ellipses
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r_ring * 1.18)}" ry="{_fmt(r_ring * 1.18 * squash)}" '
        f'fill="none" stroke="{left_pal["shaft"]}" stroke-width="{_fmt(max(1.0, 2.2 * scale))}" opacity="0.70"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r_ring * 0.74)}" ry="{_fmt(r_ring * 0.74 * squash)}" '
        f'fill="none" stroke="{right_pal["glow"]}" stroke-width="{_fmt(max(1.0, 2.6 * scale))}" opacity="0.82"/>',
    ]

    # Sharp tapered 10-point Astra spark needles + flying ember slivers
    n_rays = 10
    for i in range(n_rays):
        ang = math.radians(rot + i * (360.0 / n_rays))
        r_in = r_core * 0.45
        r_out = (24.0 + (i % 2) * 19.0) * scale * pulse
        col = left_pal["core"] if i % 2 == 0 else right_pal["shaft"]
        parts.append(
            f'<line x1="{_fmt(cx + math.cos(ang) * r_in)}" y1="{_fmt(cy + math.sin(ang) * r_in)}" '
            f'x2="{_fmt(cx + math.cos(ang) * r_out)}" y2="{_fmt(cy + math.sin(ang) * r_out)}" '
            f'stroke="{col}" stroke-width="{_fmt(max(1.0, (2.6 if i % 2 == 0 else 2.0) * scale))}" stroke-linecap="round" opacity="0.94"/>'
        )
        if i % 2 == 0:
            er = (32.0 + (i % 3) * 10.0) * scale * pulse
            ex = cx + math.cos(ang + 0.18) * er
            ey = cy + math.sin(ang + 0.18) * er
            parts.append(
                f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(max(1.2, 2.4 * scale))}" '
                f'fill="{_CREAM_LIGHT if i % 4 == 0 else right_pal["spark"]}" opacity="0.90"/>'
            )

    # Razor-sharp 8-point warm-cream starburst core
    star_pts: List[str] = []
    for k in range(16):
        ang = math.radians(rot * 0.4 + k * 22.5)
        rk = r_core * (1.42 if k % 2 == 0 else 0.42)
        star_pts.append(f"{_fmt(cx + math.cos(ang) * rk)},{_fmt(cy + math.sin(ang) * rk)}")
    parts.append(
        f'<polygon points="{" ".join(star_pts)}" fill="{_CREAM_LIGHT}" '
        f'stroke="{right_pal["glow"]}" stroke-width="{_fmt(max(0.8, 1.7 * scale))}" opacity="0.96"/>'
    )
    return f'<g id="{u}_ac_{burst_idx}">{"".join(parts)}</g>'


def _render_overhead_volley_arcs(
    start_xy: Tuple[float, float],
    end_xy: Tuple[float, float],
    arc_lifts: List[float],
    phase: float,
    pal: Dict[str, str],
    scale: float,
    pitch_deg: float,
    u: str,
    seed_offset: int = 0,
) -> Tuple[str, List[Tuple[float, float]]]:
    """Render disciplined uniform golden/crimson arrow volley arcs with ground-projected shadows."""
    parts: List[str] = []
    mids: List[Tuple[float, float]] = []
    t = phase % 1.0
    is_60 = pitch_deg >= 50.0
    dx = end_xy[0] - start_xy[0]
    dy = end_xy[1] - start_xy[1]
    dist = max(1.0, math.hypot(dx, dy))
    # Perpendicular normal pointing generally upward/sideways for clean fan separation
    nx, ny = -dy / dist, dx / dist
    if ny > 0:
        nx, ny = -nx, -ny

    for idx, lift in enumerate(arc_lifts):
        fan = (idx - (len(arc_lifts) - 1) * 0.5) * (24.0 if is_60 else 18.0) * scale
        ctrl = (
            (start_xy[0] + end_xy[0]) * 0.5 + nx * (lift * 0.35 + fan),
            (start_xy[1] + end_xy[1]) * 0.5 - lift + ny * fan * 0.35,
        )
        # Subtle ground-projected shadow arc beneath the flying volley (depth cue!)
        sh_ctrl = (
            (start_xy[0] + end_xy[0]) * 0.5 + nx * (fan * 0.55) + 14.0 * scale,
            (start_xy[1] + end_xy[1]) * 0.5 + 22.0 * scale,
        )
        parts.append(
            f'<path d="M {_fmt(start_xy[0] + 10.0 * scale)} {_fmt(start_xy[1] + 18.0 * scale)} '
            f'Q {_fmt(sh_ctrl[0])} {_fmt(sh_ctrl[1])} {_fmt(end_xy[0] + 10.0 * scale)} {_fmt(end_xy[1] + 18.0 * scale)}" '
            f'fill="none" stroke="{_SHADOW_EARTH}" stroke-width="{_fmt(max(1.0, 2.2 * scale))}" '
            f'stroke-dasharray="10 12" opacity="0.16"/>'
        )
        # Clean disciplined trajectory sheen
        parts.append(
            f'<path d="M {_fmt(start_xy[0])} {_fmt(start_xy[1])} '
            f'Q {_fmt(ctrl[0])} {_fmt(ctrl[1])} {_fmt(end_xy[0])} {_fmt(end_xy[1])}" '
            f'fill="none" stroke="{pal["glow"]}" stroke-width="{_fmt(max(1.0, 2.4 * scale))}" opacity="0.26"/>'
        )
        # Uniform disciplined echelon of 3 crisp arrows per arc
        for rank in range(3):
            stagger = (idx * 0.08 + rank * 0.31 + seed_offset * 0.05) % 1.0
            s_pos = (t * 1.15 + stagger) % 0.92 + 0.05
            parts.append(
                _render_single_arrow_on_arc(
                    start_xy,
                    ctrl,
                    end_xy,
                    s_head=s_pos,
                    trail_span=0.24,
                    pal=pal,
                    scale=scale * 0.90,
                    energy_ribbon=False,
                )
            )
        mids.append(_qbez(start_xy, ctrl, end_xy, 0.5))

    return f'<g id="{u}_oh_volley">{"".join(parts)}</g>', mids


def _render_overhead_chariot_duel_svg(
    left_archer: str,
    right_archer: str,
    phase: float,
    pitch_deg: float,
    left_astra: str,
    right_astra: str,
    w: int,
    h: int,
    safe_bg: str,
    u: str,
) -> str:
    """Compose a full standalone 40° or 60° overhead chariot-vs-chariot arrow duel SVG."""
    t_w = phase % 1.0
    is_60 = pitch_deg >= 50.0
    sc = min(w / 1280.0, h / 720.0)

    l_key = (left_archer or "arjuna").strip().lower()
    r_key = (right_archer or "karna").strip().lower()
    l_preset = ARCHER_PRESETS.get(l_key, ARCHER_PRESETS["arjuna"])
    r_preset = ARCHER_PRESETS.get(r_key, ARCHER_PRESETS["karna"])
    l_pal = _resolve_astra_palette(left_astra, l_preset.get("default_astra", "divine_gold"))
    r_pal = _resolve_astra_palette(right_astra, r_preset.get("default_astra", "solar_vermilion"))

    b_defs, b_svg = _render_overhead_battlefield_backdrop(w, h, t_w, pitch_deg, safe_bg, u)

    surge = math.sin(t_w * 2.0 * math.pi) * (w * 0.010)
    if not is_60:
        # 40° high-angle diagonal staging: Left foreground-lower, Right mid-upper
        l_cx, l_cy, l_sc = w * 0.235 + surge, h * 0.735, sc * 1.38
        r_cx, r_cy, r_sc = w * 0.765 - surge * 0.85, h * 0.445, sc * 1.16
        l_lifts = [h * 0.26, h * 0.14, h * 0.03]
        r_lifts = [h * 0.24, h * 0.12, h * 0.02]
    else:
        # 60° bird's-eye diagonal flanking duel across the battlefield corridor
        l_cx, l_cy, l_sc = w * 0.235 + surge, h * 0.665, sc * 1.30
        r_cx, r_cy, r_sc = w * 0.765 - surge, h * 0.345, sc * 1.30
        l_lifts = [h * 0.21, h * 0.10, -h * 0.01]
        r_lifts = [h * 0.20, h * 0.09, -h * 0.02]

    r_chariot_svg, r_bow = _render_overhead_war_chariot(
        r_cx, r_cy, (t_w + 0.33) % 1.0, r_sc, r_key, facing=-1, pitch_deg=pitch_deg, pal=r_pal, u=f"{u}_rch"
    )
    l_chariot_svg, l_bow = _render_overhead_war_chariot(
        l_cx, l_cy, t_w, l_sc, l_key, facing=1, pitch_deg=pitch_deg, pal=l_pal, u=f"{u}_lch"
    )

    l_target = (r_cx - 18.0 * r_sc, r_cy - 12.0 * r_sc)
    r_target = (l_cx + 18.0 * l_sc, l_cy - 12.0 * l_sc)

    l_volley, l_mids = _render_overhead_volley_arcs(
        l_bow, l_target, l_lifts, t_w, l_pal, sc * 0.96, pitch_deg, f"{u}_lv", seed_offset=1
    )
    r_volley, r_mids = _render_overhead_volley_arcs(
        r_bow, r_target, r_lifts, (t_w + 0.16) % 1.0, r_pal, sc * 0.96, pitch_deg, f"{u}_rv", seed_offset=4
    )

    # Crisp mid-air Astra clash spark bursts at exact arc intersection band
    clash_parts: List[str] = []
    for ci in range(min(3, len(l_mids), len(r_mids))):
        mx = (l_mids[ci][0] + r_mids[ci][0]) * 0.5 + (ci - 1) * 24.0 * sc
        my = (l_mids[ci][1] + r_mids[ci][1]) * 0.5
        clash_parts.append(
            _render_crisp_astra_clash(mx, my, t_w, l_pal, r_pal, sc * (1.06 - ci * 0.14), pitch_deg, u, burst_idx=ci)
        )

    crayon_defs = _get_crayon_defs()
    grain_svg = _render_crayon_grain_overlay(w, h, u)

    body = (
        f'<g clip-path="url(#{u}_viewport)">'
        f"{b_svg}"
        f"{r_chariot_svg}"
        f"{l_chariot_svg}"
        f"{l_volley}"
        f"{r_volley}"
        f'<g id="{u}_clashes">{"".join(clash_parts)}</g>'
        f"{grain_svg}"
        f"</g>"
    )
    body = _dedupe_svg_ids(body, u)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"<defs>"
        f"{crayon_defs}"
        f'<clipPath id="{u}_viewport"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f"{b_defs}"
        f"</defs>"
        f"{body}"
        f"</svg>"
    )


def aerial_chariot_duel_40_60_frame(
    left_archer: str = "arjuna",
    right_archer: str = "karna",
    phase: float = 0.5,
    pitch_deg: float = 40.0,
    left_astra: str = "divine_gold",
    right_astra: str = "solar_vermilion",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Direct convenience wrapper for 40° and 60° overhead chariot-vs-chariot arrow duels."""
    p = _finite_float(pitch_deg, 40.0)
    v = "aerial_60" if p >= 50.0 else "aerial_40"
    return chariot_archery_duel_frame(
        left_archer=left_archer,
        right_archer=right_archer,
        phase=phase,
        view=v,
        left_astra=left_astra,
        right_astra=right_astra,
        width=width,
        height=height,
        bg=bg,
        uid=uid,
        pitch_deg=p,
    )


# ---------------------------------------------------------------------------
# 8. PUBLIC API #1: CHARIOT-TO-CHARIOT ARCHERY DUEL FRAME
# ---------------------------------------------------------------------------

def chariot_archery_duel_frame(
    left_archer: str = "arjuna",
    right_archer: str = "karna",
    phase: float = 0.5,
    view: str = "side",
    left_astra: str = "divine_gold",
    right_astra: str = "solar_vermilion",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    pitch_deg: Optional[float] = None,
) -> str:
    """Render a full standalone SVG Kurukshetra chariot-to-chariot archery duel.

    Two opposing mythical warriors (default: Arjuna vs Karna) fight with bows from
    rushing 2.5D 4-horse war chariots (`war_crowd_engine`), exchanging criss-crossing
    parabolic streams of golden & vermilion arrows across a dust-swept battlefield,
    with mid-air arrow-on-arrow spark bursts, banner-piercing & shield/prow deflection
    sparks, and swirling wheel/hoof dust billows across 'side', '3/4', and 'front' views.
    """
    w = max(128, int(round(_clamp(_finite_float(width, 1280.0), 128.0, 4096.0))))
    h = max(128, int(round(_clamp(_finite_float(height, 720.0), 128.0, 4096.0))))
    ph = _finite_float(phase, 0.5)
    t_w = ph % 1.0
    canon_view = _normalize_view(view, "side", pitch_deg=pitch_deg)
    safe_bg = _sanitize_bg(bg)
    u = _safe_uid(uid, "chduel")

    if canon_view in ("aerial_40", "aerial_60"):
        eff_pitch = 60.0 if canon_view == "aerial_60" else 40.0
        return _render_overhead_chariot_duel_svg(
            left_archer=left_archer,
            right_archer=right_archer,
            phase=ph,
            pitch_deg=eff_pitch,
            left_astra=left_astra,
            right_astra=right_astra,
            w=w,
            h=h,
            safe_bg=safe_bg,
            u=u,
        )

    l_key = (left_archer or "arjuna").strip().lower()
    r_key = (right_archer or "karna").strip().lower()
    l_preset = ARCHER_PRESETS.get(l_key, ARCHER_PRESETS["arjuna"])
    r_preset = ARCHER_PRESETS.get(r_key, ARCHER_PRESETS["karna"])
    l_pal = _resolve_astra_palette(left_astra, l_preset.get("default_astra", "divine_gold"))
    r_pal = _resolve_astra_palette(right_astra, r_preset.get("default_astra", "solar_vermilion"))

    sc = min(w / 1280.0, h / 720.0)
    k_defs, k_backdrop = _render_kurukshetra_backdrop(w, h, t_w, canon_view, safe_bg, u)

    # Render canon archers & optional Parthasarathi charioteer
    l_rider = _render_canon_archer_svg(l_key, canon_view, f"{u}_lr", in_chariot=True)
    r_rider = _render_canon_archer_svg(r_key, canon_view, f"{u}_rr", in_chariot=True)
    l_charioteer = _render_charioteer_svg(l_key, canon_view, f"{u}_lc")
    r_charioteer = _render_charioteer_svg(r_key, canon_view, f"{u}_rc")

    # View-specific 2.5D chariot placement (strictly zero border clipping!)
    surge = math.sin(t_w * 2.0 * math.pi) * (w * 0.012)
    if canon_view == "3/4":
        # Diagonal depth staging: Left foreground-lower, Right mid-background-upper
        l_cx = w * 0.245 + surge
        l_cy = h * 0.895
        l_sc = sc * 0.58
        r_cx = w * 0.775 - surge * 0.8
        r_cy = h * 0.755
        r_sc = sc * 0.44
        ch_view = "3/4"
    elif canon_view == "front":
        # Symmetrical head-on dual-lane charge with inward framing
        l_cx = w * 0.265 + surge * 0.5
        l_cy = h * 0.885
        l_sc = sc * 0.56
        r_cx = w * 0.735 - surge * 0.5
        r_cy = h * 0.885
        r_sc = sc * 0.56
        ch_view = "front"
    else:
        # Classic side profile Kurukshetra confrontation
        l_cx = w * 0.225 + surge
        l_cy = h * 0.885
        l_sc = sc * 0.56
        r_cx = w * 0.775 - surge
        r_cy = h * 0.885
        r_sc = sc * 0.56
        ch_view = "side"

    # Clamp chariot scale so flags & horses stay comfortably inside [0, w]
    max_sc_l = max(0.15, (l_cx - w * 0.025) / 365.0)
    max_sc_r = max(0.15, (w - r_cx - w * 0.025) / 365.0)
    l_sc = min(l_sc, max_sc_l)
    r_sc = min(r_sc, max_sc_r)

    bow_draw = 0.55 + 0.35 * math.sin(t_w * 2.0 * math.pi * 2.0)

    # Render both 2.5D war chariots via war_crowd_engine
    l_chariot_svg = ""
    r_chariot_svg = ""
    try:
        import war_crowd_engine as wce  # type: ignore

        r_chariot_svg = wce.draw_war_chariot_ratha(
            cx=r_cx,
            cy=r_cy,
            t=(t_w + 0.33) % 1.0,
            scale=r_sc,
            faction=r_preset["faction"],
            horses=4,
            facing=-1,
            rider_svg=r_rider,
            charioteer_svg=r_charioteer,
            dust=True,
            uid=f"{u}_rch",
            show_archer_bow=True,
            bow_draw=bow_draw,
            arrow_color=r_pal["shaft"],
            view=ch_view,
            banner_emblem=r_preset.get("banner_emblem"),
        )
        l_chariot_svg = wce.draw_war_chariot_ratha(
            cx=l_cx,
            cy=l_cy,
            t=t_w,
            scale=l_sc,
            faction=l_preset["faction"],
            horses=4,
            facing=1,
            rider_svg=l_rider,
            charioteer_svg=l_charioteer,
            dust=True,
            uid=f"{u}_lch",
            show_archer_bow=True,
            bow_draw=bow_draw,
            arrow_color=l_pal["shaft"],
            view=ch_view,
            banner_emblem=l_preset.get("banner_emblem"),
        )
        lx0, ly0 = wce.compute_chariot_bow_anchor(l_cx, l_cy, t_w, l_sc, facing=1)
        rx0, ry0 = wce.compute_chariot_bow_anchor(r_cx, r_cy, (t_w + 0.33) % 1.0, r_sc, facing=-1)
    except Exception:
        lx0, ly0 = l_cx + 35.0 * l_sc, l_cy - 175.0 * l_sc
        rx0, ry0 = r_cx - 35.0 * r_sc, r_cy - 175.0 * r_sc

    # Adjust bow anchors cleanly for front view so arrows launch from inner bow side
    if canon_view == "front":
        lx0, ly0 = l_cx + 32.0 * l_sc, l_cy - 195.0 * l_sc
        rx0, ry0 = r_cx - 32.0 * r_sc, r_cy - 195.0 * r_sc

    # Swirling wheel & hoof dust billows behind each chariot
    l_dust = _render_wheel_hoof_dust_billows(l_cx, l_cy, t_w, 1, l_sc * 1.15, canon_view, f"{u}_ld")
    r_dust = _render_wheel_hoof_dust_billows(r_cx, r_cy, (t_w + 0.35) % 1.0, -1, r_sc * 1.15, canon_view, f"{u}_rd")

    # Criss-crossing parabolic arrow volleys (3 stacked arcs each: high, mid, grazing low)
    l_lifts = [h * 0.24, h * 0.14, h * 0.04]
    r_lifts = [h * 0.22, h * 0.12, h * 0.05]
    l_target = (r_cx - 24.0 * r_sc, r_cy - 175.0 * r_sc)
    r_target = (l_cx + 24.0 * l_sc, l_cy - 175.0 * l_sc)

    l_volley_svg, l_mids = _render_parabolic_volley_stream(
        (lx0, ly0), l_target, l_lifts, t_w, l_pal, sc * 0.95, f"{u}_lv", energy_ribbon=False, seed_offset=1
    )
    r_volley_svg, r_mids = _render_parabolic_volley_stream(
        (rx0, ry0), r_target, r_lifts, (t_w + 0.18) % 1.0, r_pal, sc * 0.95, f"{u}_rv", energy_ribbon=False, seed_offset=4
    )

    # Mid-air arrow-on-arrow spark bursts at opposing trajectory intersections
    clash_parts: List[str] = []
    for ci in range(min(3, len(l_mids), len(r_mids))):
        mx = (l_mids[ci][0] + r_mids[ci][0]) * 0.5 + (ci - 1) * 32.0 * sc
        my = (l_mids[ci][1] + r_mids[ci][1]) * 0.5
        clash_parts.append(
            _render_midair_clash_burst(mx, my, t_w, l_pal, r_pal, sc * (1.05 - ci * 0.14), u, burst_idx=ci)
        )

    # Banner-piercing sparks (high) & shield/prow deflection flares (mid-low)
    defl_parts: List[str] = [
        _render_deflection_sparks(
            r_cx + 62.0 * r_sc, r_cy - 280.0 * r_sc, t_w, l_pal, 1, sc * 0.90, f"{u}_rbn", kind="banner"
        ),
        _render_deflection_sparks(
            l_cx - 62.0 * l_sc, l_cy - 280.0 * l_sc, (t_w + 0.25) % 1.0, r_pal, -1, sc * 0.90, f"{u}_lbn", kind="banner"
        ),
        _render_deflection_sparks(
            r_cx - 72.0 * r_sc, r_cy - 125.0 * r_sc, (t_w + 0.12) % 1.0, l_pal, -1, sc * 0.95, f"{u}_rsh", kind="shield"
        ),
        _render_deflection_sparks(
            l_cx + 72.0 * l_sc, l_cy - 125.0 * l_sc, (t_w + 0.44) % 1.0, r_pal, 1, sc * 0.95, f"{u}_lsh", kind="shield"
        ),
    ]

    # Depth order: in 3/4 view, right chariot is mid-background so draw it before left foreground chariot
    chariots_ordered = f"{r_dust}{r_chariot_svg}{l_dust}{l_chariot_svg}"
    crayon_defs = _get_crayon_defs()
    grain_svg = _render_crayon_grain_overlay(w, h, u)

    body = (
        f'<g clip-path="url(#{u}_viewport)">'
        f"{k_backdrop}"
        f"{chariots_ordered}"
        f"{l_volley_svg}"
        f"{r_volley_svg}"
        f'<g id="{u}_clashes">{"".join(clash_parts)}</g>'
        f'<g id="{u}_deflections">{"".join(defl_parts)}</g>'
        f"{grain_svg}"
        f"</g>"
    )
    body = _dedupe_svg_ids(body, u)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"<defs>"
        f"{crayon_defs}"
        f'<clipPath id="{u}_viewport"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f"{k_defs}"
        f"</defs>"
        f"{body}"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 9. PUBLIC API #2: AERIAL CLOUD-BANK ARCHERY DUEL FRAME
# ---------------------------------------------------------------------------

def aerial_archery_duel_frame(
    left_archer: str = "rama",
    right_archer: str = "ravana",
    phase: float = 0.5,
    view: str = "3/4",
    left_astra: str = "brahmastra",
    right_astra: str = "asurastra",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    pitch_deg: Optional[float] = None,
) -> str:
    """Render a full standalone SVG high-altitude aerial archery duel amidst Ghibli clouds.

    Two flying/elevated mythical beings (default: Rama vs Ravana) trade sweeping curved
    elemental arrow volleys (Brahmastra vs Asurastra) that punch glowing wind-tunnels
    through warm-parchment Ghibli cloud banks, with dramatic diagonal camera energy,
    mid-air cosmic clash shockwaves, and zero border clipping across '3/4', 'side', and 'front'.
    """
    w = max(128, int(round(_clamp(_finite_float(width, 1280.0), 128.0, 4096.0))))
    h = max(128, int(round(_clamp(_finite_float(height, 720.0), 128.0, 4096.0))))
    ph = _finite_float(phase, 0.5)
    t_w = ph % 1.0
    raw_view = _normalize_view(view, "3/4", pitch_deg=pitch_deg)
    canon_view = "3/4" if raw_view in ("aerial_40", "aerial_60") else raw_view
    safe_bg = _sanitize_bg(bg)
    u = _safe_uid(uid, "aerduel")

    l_key = (left_archer or "rama").strip().lower()
    r_key = (right_archer or "ravana").strip().lower()
    l_preset = ARCHER_PRESETS.get(l_key, ARCHER_PRESETS["rama"])
    r_preset = ARCHER_PRESETS.get(r_key, ARCHER_PRESETS["ravana"])
    l_pal = _resolve_astra_palette(left_astra, l_preset.get("default_astra", "brahmastra"))
    r_pal = _resolve_astra_palette(right_astra, r_preset.get("default_astra", "asurastra"))

    sc = min(w / 1280.0, h / 720.0)
    a_defs, a_backdrop = _render_aerial_ghibli_backdrop(w, h, t_w, canon_view, safe_bg, u)

    # Gentle aerial hover bobbing
    l_bob = math.sin(t_w * 2.0 * math.pi) * 10.0 * sc
    r_bob = math.sin(t_w * 2.0 * math.pi + 1.9) * 10.0 * sc

    if canon_view == "3/4":
        # Dramatic diagonal sky staging: Rama upper-left, Ravana lower-right
        lx, ly, l_sc = w * 0.21, h * 0.42 + l_bob, sc * 0.25
        rx, ry, r_sc = w * 0.79, h * 0.54 + r_bob, sc * 0.24
    elif canon_view == "front":
        # High-impact head-on aerial standoff with foreground separation
        lx, ly, l_sc = w * 0.25, h * 0.50 + l_bob, sc * 0.24
        rx, ry, r_sc = w * 0.75, h * 0.48 + r_bob, sc * 0.24
    else:
        # Wide horizontal high-altitude side duel
        lx, ly, l_sc = w * 0.19, h * 0.48 + l_bob, sc * 0.24
        rx, ry, r_sc = w * 0.81, h * 0.48 + r_bob, sc * 0.24

    # Aerial cloud-mandala / storm-cloud aura platforms under each warrior
    l_plat = _render_aerial_aura_platform(lx, ly, t_w, l_pal, True, sc * 1.05, f"{u}_lp")
    r_plat = _render_aerial_aura_platform(rx, ry, t_w, r_pal, False, sc * 1.05, f"{u}_rp")

    # Canon airborne archers
    l_archer_svg = _render_canon_archer_svg(
        l_key, canon_view, f"{u}_la", in_chariot=False, facing=1, cx=lx, cy=ly, scale=l_sc
    )
    r_archer_svg = _render_canon_archer_svg(
        r_key, canon_view, f"{u}_ra", in_chariot=False, facing=-1, cx=rx, cy=ry, scale=r_sc
    )

    # Bow launch anchors
    l_bow = (lx + 68.0 * sc, ly - 16.0 * sc)
    r_bow = (rx - 68.0 * sc, ry - 16.0 * sc)

    # Sweeping curved elemental arrow volleys (Brahmastra vs Asurastra)
    l_lifts = [h * 0.22, h * 0.08, -h * 0.12]
    r_lifts = [h * 0.20, -h * 0.06, -h * 0.18]
    l_volley, l_mids = _render_parabolic_volley_stream(
        l_bow, (rx - 30.0 * sc, ry - 10.0 * sc), l_lifts, t_w, l_pal, sc * 1.05, f"{u}_alv", energy_ribbon=True, seed_offset=2
    )
    r_volley, r_mids = _render_parabolic_volley_stream(
        r_bow, (lx + 30.0 * sc, ly - 10.0 * sc), r_lifts, (t_w + 0.22) % 1.0, r_pal, sc * 1.05, f"{u}_arv", energy_ribbon=True, seed_offset=5
    )

    # Glowing wind-tunnels punched through the mid-altitude Ghibli cloud banks
    tunnel_parts: List[str] = []
    if canon_view == "3/4":
        t_specs = [
            (w * 0.40, h * 0.30, 12.0, l_pal, 0.95),
            (w * 0.59, h * 0.46, -168.0, r_pal, 1.02),
            (w * 0.47, h * 0.62, 16.0, l_pal, 0.85),
        ]
    else:
        t_specs = [
            (w * 0.37, h * 0.34, 6.0, l_pal, 0.92),
            (w * 0.63, h * 0.36, 174.0, r_pal, 0.92),
            (w * 0.50, h * 0.58, -6.0, l_pal, 0.98),
        ]
    for ti, (tx, ty, tang, tpal, tsc) in enumerate(t_specs):
        tunnel_parts.append(
            _render_cloud_wind_tunnel(tx, ty, tang, (t_w + ti * 0.23) % 1.0, tpal, sc * tsc, canon_view, f"{u}_t{ti}")
        )

    # Central Brahmastra-vs-Asurastra cosmic clash bursts
    clash_parts: List[str] = []
    cx_main = (lx + rx) * 0.5
    cy_main = (ly + ry) * 0.5 - h * 0.06
    clash_parts.append(_render_midair_clash_burst(cx_main, cy_main, t_w, l_pal, r_pal, sc * 1.35, u, burst_idx=0))
    clash_parts.append(
        _render_midair_clash_burst(
            cx_main - w * 0.08, cy_main + h * 0.14, (t_w + 0.30) % 1.0, l_pal, r_pal, sc * 0.82, u, burst_idx=1
        )
    )
    clash_parts.append(
        _render_midair_clash_burst(
            cx_main + w * 0.09, cy_main - h * 0.12, (t_w + 0.55) % 1.0, r_pal, l_pal, sc * 0.78, u, burst_idx=2
        )
    )

    # Subtle foreground drifting Ghibli cloud wisps at very bottom (never obscuring warriors)
    wisp_shift = math.sin(t_w * 2.0 * math.pi) * 24.0 * sc
    fg_wisps = (
        f'<g id="{u}_fg_wisps" transform="translate({_fmt(wisp_shift)} 0)" opacity="0.58">'
        f'<ellipse cx="{_fmt(w * 0.18)}" cy="{_fmt(h * 0.93)}" rx="{_fmt(w * 0.20)}" ry="{_fmt(h * 0.055)}" fill="{_CLOUD_TOP}"/>'
        f'<ellipse cx="{_fmt(w * 0.54)}" cy="{_fmt(h * 0.96)}" rx="{_fmt(w * 0.24)}" ry="{_fmt(h * 0.050)}" fill="{_CLOUD_MID}"/>'
        f'<ellipse cx="{_fmt(w * 0.85)}" cy="{_fmt(h * 0.92)}" rx="{_fmt(w * 0.19)}" ry="{_fmt(h * 0.055)}" fill="{_CLOUD_TOP}"/>'
        "</g>"
    )

    crayon_defs = _get_crayon_defs()
    grain_svg = _render_crayon_grain_overlay(w, h, u)

    body = (
        f'<g clip-path="url(#{u}_viewport)">'
        f"{a_backdrop}"
        f'<g id="{u}_tunnels">{"".join(tunnel_parts)}</g>'
        f"{l_plat}{r_plat}"
        f"{r_archer_svg}{l_archer_svg}"
        f"{l_volley}{r_volley}"
        f'<g id="{u}_aclash">{"".join(clash_parts)}</g>'
        f"{fg_wisps}"
        f"{grain_svg}"
        f"</g>"
    )
    body = _dedupe_svg_ids(body, u)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"<defs>"
        f"{crayon_defs}"
        f'<clipPath id="{u}_viewport"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f"{a_defs}"
        f"</defs>"
        f"{body}"
        f"</svg>"
    )
