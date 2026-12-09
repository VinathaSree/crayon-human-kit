#!/usr/bin/env python3
"""saree_kick_drape_fx.py — Female Saree & Pallu Martial Drape Physics Module (Kit v41.0.0).

Dedicated, reusable 2.5D warm-crayon saree & pallu martial drape physics engine for
Indian mythology female warriors and goddesses (Durga, Kali, Sita, Draupadi, Parvati,
Chandika, Lakshmi, Saraswati) performing kicks and acrobatic martial strikes across
full 3-View Parity (`side`, `3/4`, `front`).

Supports two culturally authentic Indian saree martial drape styles:
  - `"nivi"` (Flowing Pleated Saree): 4-5 soft billowing silk fan folds bridging the
    standing leg and raised kicking leg, with a curved golden *zari* lower border
    sweeping dynamically along the leg extension and subtle warm-ink crease shading.
  - `"veeragachche"` (Traditional Warrior-Tucked *Kachcha* Saree): Classic Indian
    warrior-goddess tucked-between-legs *kachcha* drape (Maharashtrian / Karnataka /
    Maratha / Durga iconography) with crisp thigh wrap folds, central tucked
    pleat-tail billowing behind, and gleaming gold *zari* shin/calf borders.

Public API:
  - `USAGE_NOTES`
  - `SAREE_STYLES` (`("nivi", "veeragachche")`)
  - `CANON_SAREE_PALETTES`
  - `render_saree_kick_pleats(hip_xy, stand_ankle_xy, kick_knee_xy, kick_ankle_xy, ...)`
  - `render_pallu_motion_trail(shoulder_xy, phase=0.5, facing=1, ...)`
  - `render_payal_strike_glint(foot_xy, phase=0.5, scale=1.0, uid=None)`
  - `saree_martial_kick_frame(canon="durga", defender="mahisha", kick="roundhouse_kick", ...)`

Palette policy: 100% warm grainy Shin-chan crayon parchment palette
(0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan 175-205 deg S>0.55).
"""

from __future__ import annotations

import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# Constants, Supported Styles & Canonical Female Warrior Palettes
# ---------------------------------------------------------------------------

SAREE_STYLES: Tuple[str, ...] = ("nivi", "veeragachche")

# Warm-crayon palette constants (100% palette_audit --strict --strict-fx safe)
INK = "#2a1f45"
INK_DEEP = "#1f1840"
SEPIA = "#2c1d12"
UMBER_INK = "#5c3d28"
PLUM_SHADOW = "#5d4466"

PARCHMENT = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_EDGE = "#d2b682"
IVORY = "#faf2dc"
WARM_CREAM = "#fffaf0"
BUTTER_CREAM = "#fff4ca"

GOLD_LIGHT = "#ffe27a"
GOLD_BRIGHT = "#e8c05c"
TEMPLE_GOLD = "#e0b44a"
ZARI_GOLD = "#d89c36"
AMBER_DEEP = "#c97422"
OCHRE_WARM = "#c8962c"
FLAME_WARM = "#e87a24"
EMBER_VERMILION = "#d95c26"
VERMILION = "#c94236"
SAREE_CRIMSON = "#b83228"
CRIMSON_DEEP = "#8e2a22"

# (sari_col, zari_col, accent_col) per female canon
CANON_SAREE_PALETTES: Dict[str, Tuple[str, str, str]] = {
    "durga": ("#c94236", "#e8c05c", "#8e2a22"),
    "chandika": ("#c94236", "#e0b44a", "#8e2a22"),
    "kali": ("#2e3a6a", "#e0b44a", "#1f1840"),
    "sita": ("#d97828", "#e0b44a", "#9e4d1c"),
    "draupadi": ("#a62b38", "#e8c05c", "#6c1c28"),
    "parvati": ("#2e7a56", "#e8c05c", "#1e523a"),
    "lakshmi": ("#c43a44", "#e8c05c", "#862632"),
    "saraswati": ("#e8dfc8", "#d89c36", "#c4b28e"),
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Female martial arts, goddess battle sequences, and divine kick finishers (Durga vs Mahisha, Kali vs Raktabija, Sita/Draupadi defensive martial stances) where saree cloth physics must read gracefully and naturally.",
        "Choose `style='veeragachche'` (warrior-tucked *kachcha* saree) for high acrobatic kicks (`roundhouse_kick`, `flying_jump_kick`, `spinning_back_kick`, `stomp_earthshaker`), leaps, and prolonged war scenes — authentic to Durga, Maratha, and Karnataka martial iconography with crisp thigh wraps and a billowing rear pleat-tail.",
        "Choose `style='nivi'` (flowing pleated saree) for dignified defensive push kicks (`front_push_kick`, `front_snap_kick`), sudden counter-strikes in royal/forest settings (Sita, Draupadi, Parvati), or graceful low-to-mid height strikes where billowing silk fan pleats and sweeping *zari* hems sell fluid momentum.",
    ],
    "avoid_when": [
        "Male dhoti-clad warriors (Hanuman, Rama, Shiva, Krishna, Bhima) — use `leg_combat_kicks` directly.",
        "Seated darbar dialogue, calm devotional prayer, or static portrait shots where martial kick extension and payal strike bursts are unnecessary (prefer `living_idle_engine` or `myth_devi`).",
        "Long-range archery or aerial chariot combat where full-body kicking silhouettes are occluded (prefer `weapon_archery` or `celestial_flight`).",
    ],
    "narration_beats": {
        "nivi_defensive_push": "Sudden dignified counter-push — billowing nivi pleats fan wide as the heroine repels an encroaching adversary with composed strength.",
        "nivi_front_snap": "Swift decisive snap kick from a poised courtly or forest stance, golden zari hem flashing across the arc.",
        "veeragachche_roundhouse": "Fierce warrior-goddess turning point — tucked kachcha thigh wraps lock in crisp martial alignment as Durga's crescent kick shatters Mahisha's guard.",
        "veeragachche_flying_kick": "Climactic airborne Shakti vault — trailing pallu snaps in a sinusoidal whip while tucked kachcha pleat-tail and ghungroo glints blaze through the air.",
        "veeragachche_stomp": "Earth-shaking Devi Tandava stomp — heavy downward impact with ringing payal chime arcs and trailing crimson silk.",
    },
    "recommended_views": {
        "side": "Best default for silhouette clarity of both `veeragachche` rear tucked pleat-tail and `nivi` leg-bridging fan pleats, plus full trailing pallu S-wave.",
        "3/4": "Best for heroic 2.5D depth on `nivi` front kicks and `veeragachche` roundhouse kicks, showing diagonal zari border sweep and hip-to-knee wrap folds.",
        "front": "Best for dramatic sakuga defensive push-kick and impact cut-ins where the foreshortened sole, lateral fanning pleats, and ringing payal glints surge toward the viewer.",
    },
    "recommended_sfx": {
        "nivi": ["kick_whoosh_impact", "petal_wind_chime", "page_turn_rustle"],
        "veeragachche": ["kick_whoosh_impact", "impact_thunder_thump", "temple_bell_ghanta"],
        "payal_strike": ["petal_wind_chime", "temple_bell_ghanta"],
        "pallu_whip": ["blade_slash_whoosh", "page_turn_rustle"],
    },
}

# ---------------------------------------------------------------------------
# Sanitizers, Color Harmonies & Geometry Math Helpers
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "skd") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "skd") -> str:
    if uid is None:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return cleaned


def _sanitize_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(f):
        return float(default)
    return f


def _sanitize_phase(phase: Any, default: float = 0.5) -> float:
    p = _sanitize_float(phase, default)
    return max(0.0, min(1.0, p))


def _sanitize_xy(pt: Any, default: Tuple[float, float] = (0.0, 0.0)) -> Tuple[float, float]:
    if isinstance(pt, (tuple, list)) and len(pt) >= 2:
        return (_sanitize_float(pt[0], default[0]), _sanitize_float(pt[1], default[1]))
    return default


def _norm_facing(facing: Any) -> int:
    f = _sanitize_float(facing, 1.0)
    return -1 if f < 0.0 else 1


def _norm_view(view: Any) -> str:
    v = str(view or "side").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter", "angled"):
        return "three_quarter"
    if v in ("front", "frontal", "camera"):
        return "front"
    return "side"


def _norm_style(style: Any) -> str:
    s = str(style or "nivi").strip().lower().replace("-", "_").replace(" ", "_")
    if s in ("veeragachche", "kachcha", "kaccha", "nauvari", "warrior", "tucked"):
        return "veeragachche"
    return "nivi"


def _norm_kick(kick: Any) -> str:
    k = str(kick or "roundhouse_kick").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "roundhouse": "roundhouse_kick",
        "front_kick": "front_snap_kick",
        "front_snap": "front_snap_kick",
        "snap_kick": "front_snap_kick",
        "push_kick": "front_push_kick",
        "defensive_push_kick": "front_push_kick",
        "defensive_push": "front_push_kick",
        "teep": "front_push_kick",
        "flying_kick": "flying_jump_kick",
        "jump_kick": "flying_jump_kick",
        "sweep": "low_sweep_kick",
        "low_sweep": "low_sweep_kick",
        "stomp": "stomp_earthshaker",
        "back_kick": "spinning_back_kick",
    }
    return aliases.get(k, k)


def _fmt(v: float) -> str:
    v = _sanitize_float(v, 0.0)
    if abs(v) < 1e-4:
        return "0"
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def _hex_to_rgb(hex_col: str, fallback: Tuple[int, int, int] = (184, 50, 40)) -> Tuple[int, int, int]:
    s = str(hex_col or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return fallback
    try:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except ValueError:
        return fallback


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    # Clamp strictly away from pure black (0,0,0) and pure white (255,255,255)
    rc = max(18, min(250, int(round(r))))
    gc = max(16, min(248, int(round(g))))
    bc = max(16, min(244, int(round(b))))
    return f"#{rc:02x}{gc:02x}{bc:02x}"


def _blend_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, _sanitize_float(t, 0.5)))
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    )


def _lerp_pt(
    p0: Tuple[float, float], p1: Tuple[float, float], t: float
) -> Tuple[float, float]:
    t = _sanitize_float(t, 0.0)
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def _dist(p0: Tuple[float, float], p1: Tuple[float, float]) -> float:
    return math.hypot(p1[0] - p0[0], p1[1] - p0[1])


def _unit_vec(
    p0: Tuple[float, float], p1: Tuple[float, float], default: Tuple[float, float] = (1.0, 0.0)
) -> Tuple[float, float]:
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    d = math.hypot(dx, dy)
    if d < 1e-4:
        return default
    return (dx / d, dy / d)


def _impact_envelope(phase: float) -> float:
    """Smooth bell curve peaking at kick impact (phase ~ 0.50)."""
    p = _sanitize_phase(phase, 0.5)
    # Peak around 0.50 with graceful rise from 0.20 and decay to 0.85
    if p < 0.15 or p > 0.90:
        return 0.08
    return max(0.08, math.exp(-((p - 0.50) / 0.19) ** 2))


def _lagged_whip(phase: float) -> float:
    """Phase-lagged cloth inertia peaking slightly after kick strike (phase ~ 0.56)."""
    p = _sanitize_phase(phase, 0.5)
    return math.exp(-((p - 0.56) / 0.22) ** 2)


# ---------------------------------------------------------------------------
# 1. Reusable Saree Kick Pleats Helper (`nivi` vs `veeragachche`)
# ---------------------------------------------------------------------------


def _render_nivi_pleats(
    hip: Tuple[float, float],
    stand_ank: Tuple[float, float],
    kick_knee: Tuple[float, float],
    kick_ank: Tuple[float, float],
    sari_col: str,
    zari_col: str,
    phase: float,
    fd: int,
    vw: str,
    tag: str,
) -> str:
    """Render flowing `nivi` pleated saree with 5 soft billowing silk fan folds & curved zari border."""
    sari_shade = _blend_hex(sari_col, INK, 0.34)
    sari_deep = _blend_hex(sari_col, SEPIA, 0.44)
    sari_light = _blend_hex(sari_col, IVORY, 0.24)
    zari_light = _blend_hex(zari_col, BUTTER_CREAM, 0.32)
    zari_shade = _blend_hex(zari_col, UMBER_INK, 0.28)

    leg_span = max(36.0, _dist(hip, stand_ank), _dist(hip, kick_knee) * 1.15)
    u = max(0.55, min(2.4, leg_span / 165.0))  # unit scale factor relative to ~165px leg
    sw = max(1.4, 2.2 * u)

    whip = _lagged_whip(phase)
    wave = math.sin(phase * math.tau + 0.6) * (6.0 + 9.0 * whip) * u
    view_x_comp = 0.88 if vw == "three_quarter" else (0.76 if vw == "front" else 1.0)

    hx, hy = hip
    waist_y = hy - 18.0 * u
    waist_back = (hx - fd * 26.0 * u * view_x_comp, waist_y + 3.0 * u)
    waist_front = (hx + fd * 24.0 * u * view_x_comp, waist_y + 2.0 * u)

    # Standing-leg back hem (reaches gracefully down to lower calf/ankle)
    stand_back_hem = (
        stand_ank[0] - fd * (24.0 + 8.0 * whip) * u * view_x_comp,
        stand_ank[1] - 10.0 * u,
    )
    stand_front_hem = (
        stand_ank[0] + fd * 14.0 * u * view_x_comp,
        stand_ank[1] - 14.0 * u,
    )

    # Kicking-leg hem target: clears lower shin & payal cleanly while draping smoothly over raised thigh/knee
    kick_mid_shin = _lerp_pt(kick_knee, kick_ank, 0.22 if vw != "front" else 0.16)
    kick_hem = (
        kick_mid_shin[0] - fd * 5.0 * u * view_x_comp,
        kick_mid_shin[1] + (15.0 - 5.0 * whip) * u,
    )

    # In front view, drape standing skirt column cleanly down to ankle while fanning pleats toward raised knee
    if vw == "front":
        stand_back_hem = (hx - fd * 54.0 * u, stand_ank[1] - 8.0 * u)
        stand_front_hem = (hx + fd * 12.0 * u, stand_ank[1] - 12.0 * u)
        kick_hem = (
            kick_knee[0] + fd * 16.0 * u,
            max(hy + 10.0 * u, kick_knee[1] + 22.0 * u),
        )

    # Build 5 scalloped hem fan anchors from back of standing leg to kicking leg extension
    hem_pts: List[Tuple[float, float]] = []
    num_folds = 5
    for i in range(num_folds + 1):
        t = i / float(num_folds)
        # Smooth quadratic curve between stand_back_hem -> mid_sag -> kick_hem
        mid_ctrl = (
            (stand_front_hem[0] + kick_hem[0]) * 0.5 - fd * (8.0 + 7.0 * whip) * u * view_x_comp,
            max(stand_front_hem[1], kick_hem[1]) * 0.62 + min(stand_front_hem[1], kick_hem[1]) * 0.38
            + (18.0 * math.sin(t * math.pi) + wave * 0.45),
        )
        omt = 1.0 - t
        px = omt * omt * stand_back_hem[0] + 2.0 * omt * t * mid_ctrl[0] + t * t * kick_hem[0]
        py = omt * omt * stand_back_hem[1] + 2.0 * omt * t * mid_ctrl[1] + t * t * kick_hem[1]
        # Subtle silk billow ripple along hem
        ripple = math.sin(t * math.pi * 3.0 + phase * 5.2) * (3.5 + 3.0 * whip) * u
        hem_pts.append((px - fd * ripple * 0.35, py + ripple * 0.55))

    parts: List[str] = [f'<g id="{tag}_nivi">']

    # 1) Back-most billowing silk under-drape (adds depth behind the kicking leg)
    back_tail_x = stand_back_hem[0] - fd * (22.0 + 14.0 * whip) * u * view_x_comp
    back_tail_y = stand_back_hem[1] - (18.0 + 6.0 * whip) * u
    parts.append(
        f'<path d="M{_fmt(waist_back[0])},{_fmt(waist_back[1])} '
        f'C{_fmt(waist_back[0] - fd * 26 * u)},{_fmt(hy + 30 * u)} '
        f'{_fmt(back_tail_x - fd * 10 * u)},{_fmt(back_tail_y - 26 * u)} '
        f'{_fmt(back_tail_x)},{_fmt(back_tail_y)} '
        f'Q{_fmt((back_tail_x + hem_pts[1][0]) * 0.5)},{_fmt(stand_back_hem[1] + 10 * u)} '
        f'{_fmt(hem_pts[1][0])},{_fmt(hem_pts[1][1])} '
        f'L{_fmt(hx)},{_fmt(hy)} Z" '
        f'fill="{sari_shade}" stroke="{INK}" stroke-width="{_fmt(sw * 0.9)}" '
        f'stroke-linejoin="round"/>'
    )

    # 2) Main flowing saree fan silhouette bridging standing leg & raised kicking leg
    hem_curve_d = f"L{_fmt(hem_pts[0][0])},{_fmt(hem_pts[0][1])}"
    for i in range(num_folds):
        p_a = hem_pts[i]
        p_b = hem_pts[i + 1]
        cx_m = (p_a[0] + p_b[0]) * 0.5 - fd * 2.5 * u
        cy_m = (p_a[1] + p_b[1]) * 0.5 + (6.5 + 2.5 * (i % 2)) * u
        hem_curve_d += f" Q{_fmt(cx_m)},{_fmt(cy_m)} {_fmt(p_b[0])},{_fmt(p_b[1])}"

    # Top edge sweeping along the raised kicking thigh back to the front waist
    thigh_ctrl = _lerp_pt(waist_front, kick_hem, 0.52)
    thigh_top_y = min(waist_front[1], kick_knee[1]) - 10.0 * u
    main_d = (
        f"M{_fmt(waist_back[0])},{_fmt(waist_back[1])} "
        f"C{_fmt(waist_back[0] - fd * 14 * u)},{_fmt(hy + 38 * u)} "
        f"{_fmt(hem_pts[0][0] - fd * 8 * u)},{_fmt(hem_pts[0][1] - 32 * u)} "
        f"{_fmt(hem_pts[0][0])},{_fmt(hem_pts[0][1])} "
        f"{hem_curve_d[1:]} "
        f"Q{_fmt(thigh_ctrl[0] + fd * 6 * u)},{_fmt(thigh_top_y)} "
        f"{_fmt(waist_front[0])},{_fmt(waist_front[1])} Z"
    )
    parts.append(
        f'<path d="{main_d}" fill="{sari_col}" stroke="{INK}" '
        f'stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
    )

    # 3) 5 Soft billowing silk fan fold panels & warm-ink crease shading
    for i in range(num_folds):
        t0 = i / float(num_folds)
        t1 = (i + 1) / float(num_folds)
        w0 = _lerp_pt(waist_back, waist_front, t0 * 0.92 + 0.04)
        w1 = _lerp_pt(waist_back, waist_front, t1 * 0.92 + 0.04)
        h0 = hem_pts[i]
        h1 = hem_pts[i + 1]
        c_mid0 = (
            (w0[0] + h0[0]) * 0.5 - fd * (6.0 + 4.0 * whip) * u * view_x_comp,
            (w0[1] + h0[1]) * 0.5 + 8.0 * u,
        )
        c_mid1 = (
            (w1[0] + h1[0]) * 0.5 - fd * (4.0 + 3.5 * whip) * u * view_x_comp,
            (w1[1] + h1[1]) * 0.5 + 6.0 * u,
        )
        # Alternate subtle warm shadow and sunlit silk highlight on pleats
        if i % 2 == 0:
            fold_fill = sari_shade
            fold_op = "0.38"
        else:
            fold_fill = sari_light
            fold_op = "0.16"

        parts.append(
            f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} '
            f'Q{_fmt(c_mid0[0])},{_fmt(c_mid0[1])} {_fmt(h0[0])},{_fmt(h0[1])} '
            f'L{_fmt(h1[0])},{_fmt(h1[1])} '
            f'Q{_fmt(c_mid1[0])},{_fmt(c_mid1[1])} {_fmt(w1[0])},{_fmt(w1[1])} Z" '
            f'fill="{fold_fill}" opacity="{fold_op}"/>'
        )
        # Crisp warm-ink silk crease line along inner pleat ridge
        if i > 0:
            parts.append(
                f'<path d="M{_fmt(w0[0])},{_fmt(w0[1] + 4 * u)} '
                f'Q{_fmt(c_mid0[0])},{_fmt(c_mid0[1])} {_fmt(h0[0])},{_fmt(h0[1] - 4 * u)}" '
                f'fill="none" stroke="{INK}" stroke-width="{_fmt(sw * 0.65)}" '
                f'stroke-linecap="round" opacity="0.58"/>'
            )

    # 4) Sweeping golden zari lower border along the scalloped hem
    zari_h = 11.5 * u
    upper_zari_pts = [(p[0], p[1] - zari_h) for p in hem_pts]
    zari_d = f"M{_fmt(upper_zari_pts[0][0])},{_fmt(upper_zari_pts[0][1])}"
    for i in range(num_folds):
        pa, pb = upper_zari_pts[i], upper_zari_pts[i + 1]
        zari_d += (
            f" Q{_fmt((pa[0] + pb[0]) * 0.5 - fd * 2.5 * u)},"
            f"{_fmt((pa[1] + pb[1]) * 0.5 + (6.0 + 2.0 * (i % 2)) * u)} "
            f"{_fmt(pb[0])},{_fmt(pb[1])}"
        )
    zari_d += f" L{_fmt(hem_pts[-1][0])},{_fmt(hem_pts[-1][1])}"
    for i in range(num_folds - 1, -1, -1):
        pa, pb = hem_pts[i + 1], hem_pts[i]
        zari_d += (
            f" Q{_fmt((pa[0] + pb[0]) * 0.5 - fd * 2.5 * u)},"
            f"{_fmt((pa[1] + pb[1]) * 0.5 + (6.5 + 2.5 * (i % 2)) * u)} "
            f"{_fmt(pb[0])},{_fmt(pb[1])}"
        )
    zari_d += " Z"

    # Korvai contrasting temple-border backing band just above the golden zari hem
    korvai_top = [(p[0], p[1] - zari_h * 1.48) for p in hem_pts]
    korvai_d = f"M{_fmt(korvai_top[0][0])},{_fmt(korvai_top[0][1])}"
    for i in range(num_folds):
        pa, pb = korvai_top[i], korvai_top[i + 1]
        korvai_d += (
            f" Q{_fmt((pa[0] + pb[0]) * 0.5 - fd * 2.5 * u)},"
            f"{_fmt((pa[1] + pb[1]) * 0.5 + (5.5 + 2.0 * (i % 2)) * u)} "
            f"{_fmt(pb[0])},{_fmt(pb[1])}"
        )
    korvai_d += f" L{_fmt(upper_zari_pts[-1][0])},{_fmt(upper_zari_pts[-1][1])}"
    for i in range(num_folds - 1, -1, -1):
        pa, pb = upper_zari_pts[i + 1], upper_zari_pts[i]
        korvai_d += (
            f" Q{_fmt((pa[0] + pb[0]) * 0.5 - fd * 2.5 * u)},"
            f"{_fmt((pa[1] + pb[1]) * 0.5 + (6.0 + 2.0 * (i % 2)) * u)} "
            f"{_fmt(pb[0])},{_fmt(pb[1])}"
        )
    korvai_d += " Z"
    parts.append(
        f'<path d="{korvai_d}" fill="{sari_deep}" stroke="{INK}" '
        f'stroke-width="{_fmt(sw * 0.55)}" stroke-linejoin="round" opacity="0.92"/>'
    )
    parts.append(
        f'<path d="{zari_d}" fill="{zari_col}" stroke="{INK}" '
        f'stroke-width="{_fmt(sw * 0.78)}" stroke-linejoin="round"/>'
    )

    # Inner bright temple-gold piping + woven dot motifs inside zari band
    piping_d = f"M{_fmt(hem_pts[0][0])},{_fmt(hem_pts[0][1] - zari_h * 0.52)}"
    for i in range(num_folds):
        pa, pb = hem_pts[i], hem_pts[i + 1]
        mx = (pa[0] + pb[0]) * 0.5 - fd * 2.5 * u
        my = (pa[1] + pb[1]) * 0.5 + (6.0 + 2.0 * (i % 2)) * u - zari_h * 0.52
        piping_d += f" Q{_fmt(mx)},{_fmt(my)} {_fmt(pb[0])},{_fmt(pb[1] - zari_h * 0.52)}"
        # Woven zari diamond/dot motif at fold midpoint
        parts.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my + 0.8 * u)}" r="{_fmt(2.0 * u)}" '
            f'fill="{zari_light}" stroke="{zari_shade}" stroke-width="{_fmt(0.65 * u)}"/>'
        )
    parts.append(
        f'<path d="{piping_d}" fill="none" stroke="{zari_light}" '
        f'stroke-width="{_fmt(sw * 0.55)}" stroke-linecap="round" opacity="0.88"/>'
    )

    # 5) Waist kamarbandh / tucked hip sash anchor with golden zari edge
    parts.append(
        f'<path d="M{_fmt(waist_back[0] - fd * 3 * u)},{_fmt(waist_back[1] - 3 * u)} '
        f'Q{_fmt(hx)},{_fmt(waist_y + 9 * u)} '
        f'{_fmt(waist_front[0] + fd * 3 * u)},{_fmt(waist_front[1] - 2 * u)} '
        f'L{_fmt(waist_front[0] + fd * 2 * u)},{_fmt(waist_front[1] + 9 * u)} '
        f'Q{_fmt(hx)},{_fmt(waist_y + 19 * u)} '
        f'{_fmt(waist_back[0] - fd * 2 * u)},{_fmt(waist_back[1] + 8 * u)} Z" '
        f'fill="{zari_col}" stroke="{INK}" stroke-width="{_fmt(sw * 0.85)}" '
        f'stroke-linejoin="round"/>'
    )
    # Subtle center waist clasp jewel
    parts.append(
        f'<ellipse cx="{_fmt(hx + fd * 2 * u)}" cy="{_fmt(waist_y + 10 * u)}" '
        f'rx="{_fmt(5.5 * u)}" ry="{_fmt(4.0 * u)}" fill="{sari_deep}" '
        f'stroke="{zari_light}" stroke-width="{_fmt(1.4 * u)}"/>'
    )

    parts.append("</g>")
    return "\n".join(parts)


def _render_leg_wrap_tube(
    p_top: Tuple[float, float],
    p_bot: Tuple[float, float],
    w_top: float,
    w_bot: float,
    sari_col: str,
    sari_shade: str,
    sari_light: str,
    zari_col: str,
    zari_light: str,
    sw: float,
    u: float,
    fold_count: int = 3,
) -> str:
    """Render a tailored warrior-tucked thigh/calf wrap sleeve with diagonal pleats & zari cuff."""
    ux, uy = _unit_vec(p_top, p_bot, (0.0, 1.0))
    nx, ny = -uy, ux  # perpendicular normal

    tl = (p_top[0] + nx * w_top, p_top[1] + ny * w_top)
    tr = (p_top[0] - nx * w_top, p_top[1] - ny * w_top)
    bl = (p_bot[0] + nx * w_bot, p_bot[1] + ny * w_bot)
    br = (p_bot[0] - nx * w_bot, p_bot[1] - ny * w_bot)

    # Slight muscular silk curve at midpoint
    ml = (
        (tl[0] + bl[0]) * 0.5 + nx * 3.5 * u,
        (tl[1] + bl[1]) * 0.5 + ny * 3.5 * u,
    )
    mr = (
        (tr[0] + br[0]) * 0.5 - nx * 3.0 * u,
        (tr[1] + br[1]) * 0.5 - ny * 3.0 * u,
    )

    seg_len = max(18.0, _dist(p_top, p_bot))
    cuff_frac = min(0.28, max(0.16, (13.0 * u) / seg_len))
    cuff_top = _lerp_pt(p_top, p_bot, 1.0 - cuff_frac)
    w_cuff = w_top + (w_bot - w_top) * (1.0 - cuff_frac)
    cl = (cuff_top[0] + nx * w_cuff, cuff_top[1] + ny * w_cuff)
    cr = (cuff_top[0] - nx * w_cuff, cuff_top[1] - ny * w_cuff)

    out: List[str] = []
    # Main silk wrap silhouette
    out.append(
        f'<path d="M{_fmt(tl[0])},{_fmt(tl[1])} '
        f'Q{_fmt(ml[0])},{_fmt(ml[1])} {_fmt(bl[0])},{_fmt(bl[1])} '
        f'L{_fmt(br[0])},{_fmt(br[1])} '
        f'Q{_fmt(mr[0])},{_fmt(mr[1])} {_fmt(tr[0])},{_fmt(tr[1])} Z" '
        f'fill="{sari_col}" stroke="{INK}" stroke-width="{_fmt(sw)}" '
        f'stroke-linejoin="round"/>'
    )
    # Soft side shading for cylindrical 2.5D volume
    out.append(
        f'<path d="M{_fmt(p_top[0])},{_fmt(p_top[1])} '
        f'L{_fmt(p_bot[0])},{_fmt(p_bot[1])} '
        f'L{_fmt(br[0])},{_fmt(br[1])} '
        f'Q{_fmt(mr[0])},{_fmt(mr[1])} {_fmt(tr[0])},{_fmt(tr[1])} Z" '
        f'fill="{sari_shade}" opacity="0.32"/>'
    )
    # Sunlit edge sheen along top-front edge
    out.append(
        f'<path d="M{_fmt(tl[0] - nx * 2.5 * u)},{_fmt(tl[1] - ny * 2.5 * u)} '
        f'Q{_fmt(ml[0] - nx * 2.5 * u)},{_fmt(ml[1] - ny * 2.5 * u)} '
        f'{_fmt(cl[0] - nx * 2.0 * u)},{_fmt(cl[1] - ny * 2.0 * u)}" '
        f'fill="none" stroke="{sari_light}" stroke-width="{_fmt(sw * 0.9)}" '
        f'stroke-linecap="round" opacity="0.38"/>'
    )

    # Diagonal tucked kachcha tension wrap creases
    for i in range(1, fold_count + 1):
        t_a = i / float(fold_count + 1.5)
        t_b = min(0.82, t_a + 0.14)
        pa = _lerp_pt(tl, cl, t_a)
        pb = _lerp_pt(tr, cr, t_b)
        pm = (
            (pa[0] + pb[0]) * 0.5 + ux * 3.5 * u,
            (pa[1] + pb[1]) * 0.5 + uy * 3.5 * u,
        )
        out.append(
            f'<path d="M{_fmt(pa[0])},{_fmt(pa[1])} '
            f'Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(pb[0])},{_fmt(pb[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(sw * 0.62)}" '
            f'stroke-linecap="round" opacity="0.56"/>'
        )

    # Gleaming gold zari shin/calf cuff border
    out.append(
        f'<path d="M{_fmt(cl[0])},{_fmt(cl[1])} '
        f'L{_fmt(bl[0])},{_fmt(bl[1])} '
        f'L{_fmt(br[0])},{_fmt(br[1])} '
        f'L{_fmt(cr[0])},{_fmt(cr[1])} Z" '
        f'fill="{zari_col}" stroke="{INK}" stroke-width="{_fmt(sw * 0.82)}" '
        f'stroke-linejoin="round"/>'
    )
    # Inner bright temple-gold border highlight
    mid_cuff_l = _lerp_pt(cl, bl, 0.48)
    mid_cuff_r = _lerp_pt(cr, br, 0.48)
    out.append(
        f'<line x1="{_fmt(mid_cuff_l[0])}" y1="{_fmt(mid_cuff_l[1])}" '
        f'x2="{_fmt(mid_cuff_r[0])}" y2="{_fmt(mid_cuff_r[1])}" '
        f'stroke="{zari_light}" stroke-width="{_fmt(sw * 0.6)}" stroke-linecap="round" opacity="0.9"/>'
    )
    return "\n".join(out)


def _render_veeragachche_pleats(
    hip: Tuple[float, float],
    stand_ank: Tuple[float, float],
    kick_knee: Tuple[float, float],
    kick_ank: Tuple[float, float],
    sari_col: str,
    zari_col: str,
    phase: float,
    fd: int,
    vw: str,
    tag: str,
) -> str:
    """Render traditional warrior-tucked `veeragachche` (kachcha) saree with thigh wraps,
    central billowing rear pleat-tail, and gold zari shin/calf borders."""
    sari_shade = _blend_hex(sari_col, INK, 0.34)
    sari_deep = _blend_hex(sari_col, SEPIA, 0.44)
    sari_light = _blend_hex(sari_col, IVORY, 0.24)
    zari_light = _blend_hex(zari_col, BUTTER_CREAM, 0.32)

    leg_span = max(36.0, _dist(hip, stand_ank), _dist(hip, kick_knee) * 1.15)
    u = max(0.55, min(2.4, leg_span / 165.0))
    sw = max(1.4, 2.2 * u)

    whip = _lagged_whip(phase)
    wave = math.sin(phase * math.tau + 0.4) * (7.0 + 10.0 * whip) * u
    view_x_comp = 0.88 if vw == "three_quarter" else (0.78 if vw == "front" else 1.0)

    hx, hy = hip
    waist_y = hy - 18.0 * u
    waist_back = (hx - fd * 26.0 * u * view_x_comp, waist_y + 3.0 * u)
    waist_front = (hx + fd * 24.0 * u * view_x_comp, waist_y + 2.0 * u)

    parts: List[str] = [f'<g id="{tag}_veeragachche">']

    # 1) Central tucked kachcha pleat-tail billowing dynamically behind the hip
    tail_len = (72.0 + 36.0 * whip) * u * view_x_comp
    tail_lift = (-20.0 - 16.0 * whip) * u
    t_root = (hx - fd * 15.0 * u * view_x_comp, hy - 3.0 * u)
    t_tip_top = (t_root[0] - fd * tail_len, t_root[1] + tail_lift + wave * 0.55)
    t_tip_bot = (
        t_root[0] - fd * (tail_len * 0.90),
        t_root[1] + tail_lift + 36.0 * u + wave * 0.72,
    )
    t_c1 = (t_root[0] - fd * tail_len * 0.42, t_root[1] - 8.0 * u + wave * 0.25)
    t_c2 = (t_root[0] - fd * tail_len * 0.46, t_root[1] + 34.0 * u + wave * 0.35)

    # Rearmost shadow pleat of tucked tail
    parts.append(
        f'<path d="M{_fmt(t_root[0])},{_fmt(t_root[1] + 5 * u)} '
        f'Q{_fmt(t_c1[0])},{_fmt(t_c1[1] + 8 * u)} '
        f'{_fmt(t_tip_top[0] - fd * 6 * u)},{_fmt(t_tip_top[1] + 10 * u)} '
        f'L{_fmt(t_tip_bot[0] - fd * 4 * u)},{_fmt(t_tip_bot[1] + 7 * u)} '
        f'Q{_fmt(t_c2[0])},{_fmt(t_c2[1] + 8 * u)} '
        f'{_fmt(t_root[0])},{_fmt(t_root[1] + 22 * u)} Z" '
        f'fill="{sari_shade}" stroke="{INK}" stroke-width="{_fmt(sw * 0.85)}" '
        f'stroke-linejoin="round"/>'
    )
    # Main billowing kachcha rear pleat-tail
    parts.append(
        f'<path d="M{_fmt(t_root[0])},{_fmt(t_root[1] - 4 * u)} '
        f'Q{_fmt(t_c1[0])},{_fmt(t_c1[1])} {_fmt(t_tip_top[0])},{_fmt(t_tip_top[1])} '
        f'Q{_fmt((t_tip_top[0] + t_tip_bot[0]) * 0.5 - fd * 6 * u)},'
        f'{_fmt((t_tip_top[1] + t_tip_bot[1]) * 0.5)} '
        f'{_fmt(t_tip_bot[0])},{_fmt(t_tip_bot[1])} '
        f'Q{_fmt(t_c2[0])},{_fmt(t_c2[1])} {_fmt(t_root[0])},{_fmt(t_root[1] + 18 * u)} Z" '
        f'fill="{sari_col}" stroke="{INK}" stroke-width="{_fmt(sw)}" '
        f'stroke-linejoin="round"/>'
    )
    # Golden zari hem stripe along the rear pleat-tail edge
    parts.append(
        f'<path d="M{_fmt(t_tip_top[0] + fd * 7 * u)},{_fmt(t_tip_top[1] + 1 * u)} '
        f'Q{_fmt((t_tip_top[0] + t_tip_bot[0]) * 0.5 + fd * 1 * u)},'
        f'{_fmt((t_tip_top[1] + t_tip_bot[1]) * 0.5)} '
        f'{_fmt(t_tip_bot[0] + fd * 7 * u)},{_fmt(t_tip_bot[1] - 1 * u)}" '
        f'fill="none" stroke="{zari_col}" stroke-width="{_fmt(5.5 * u)}" '
        f'stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M{_fmt(t_tip_top[0] + fd * 7 * u)},{_fmt(t_tip_top[1] + 1 * u)} '
        f'Q{_fmt((t_tip_top[0] + t_tip_bot[0]) * 0.5 + fd * 1 * u)},'
        f'{_fmt((t_tip_top[1] + t_tip_bot[1]) * 0.5)} '
        f'{_fmt(t_tip_bot[0] + fd * 7 * u)},{_fmt(t_tip_bot[1] - 1 * u)}" '
        f'fill="none" stroke="{zari_light}" stroke-width="{_fmt(1.8 * u)}" '
        f'stroke-linecap="round"/>'
    )
    # Pleat creases along rear tail
    for frac in (0.33, 0.66):
        end_pt = _lerp_pt(t_tip_top, t_tip_bot, frac)
        ctrl_pt = _lerp_pt(t_c1, t_c2, frac)
        parts.append(
            f'<path d="M{_fmt(t_root[0])},{_fmt(t_root[1] + 12 * frac * u)} '
            f'Q{_fmt(ctrl_pt[0])},{_fmt(ctrl_pt[1])} {_fmt(end_pt[0])},{_fmt(end_pt[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(sw * 0.62)}" '
            f'stroke-linecap="round" opacity="0.58"/>'
        )

    # 2) Standing leg crisp warrior-tucked wrap down to lower calf + gold zari shin cuff
    stand_calf = _lerp_pt(hip, stand_ank, 0.80)
    parts.append(
        _render_leg_wrap_tube(
            p_top=(hx - fd * 6.0 * u * view_x_comp, hy + 2.0 * u),
            p_bot=stand_calf,
            w_top=21.0 * u * view_x_comp,
            w_bot=13.5 * u * view_x_comp,
            sari_col=sari_col,
            sari_shade=sari_shade,
            sari_light=sari_light,
            zari_col=zari_col,
            zari_light=zari_light,
            sw=sw,
            u=u,
            fold_count=3,
        )
    )

    # 3) Kicking leg crisp thigh-and-upper-calf wrap + gleaming korvai gold zari border
    if vw == "front":
        kick_cuff_pt = _lerp_pt(hip, kick_knee, 0.88)
    else:
        kick_cuff_pt = _lerp_pt(kick_knee, kick_ank, 0.18)
    parts.append(
        _render_leg_wrap_tube(
            p_top=(hx + fd * 5.0 * u * view_x_comp, hy - 2.0 * u),
            p_bot=kick_cuff_pt,
            w_top=22.0 * u * view_x_comp,
            w_bot=14.5 * u * view_x_comp,
            sari_col=sari_col,
            sari_shade=sari_shade,
            sari_light=sari_light,
            zari_col=zari_col,
            zari_light=zari_light,
            sw=sw,
            u=u,
            fold_count=3,
        )
    )

    # 4) Center tucked hip-bridge & overlapping front kachcha pleat apron
    apron_bot = (
        hx + fd * (6.0 + 4.0 * whip) * u * view_x_comp,
        hy + 34.0 * u,
    )
    parts.append(
        f'<path d="M{_fmt(waist_back[0])},{_fmt(waist_back[1] + 5 * u)} '
        f'Q{_fmt(hx - fd * 12 * u)},{_fmt(hy + 22 * u)} '
        f'{_fmt(apron_bot[0] - fd * 10 * u)},{_fmt(apron_bot[1])} '
        f'Q{_fmt(apron_bot[0])},{_fmt(apron_bot[1] + 7 * u)} '
        f'{_fmt(apron_bot[0] + fd * 12 * u)},{_fmt(apron_bot[1] - 3 * u)} '
        f'Q{_fmt(hx + fd * 18 * u)},{_fmt(hy + 14 * u)} '
        f'{_fmt(waist_front[0])},{_fmt(waist_front[1] + 4 * u)} Z" '
        f'fill="{sari_col}" stroke="{INK}" stroke-width="{_fmt(sw * 0.92)}" '
        f'stroke-linejoin="round"/>'
    )
    # Zari V-trim along central tucked kachcha apron
    parts.append(
        f'<path d="M{_fmt(apron_bot[0] - fd * 9 * u)},{_fmt(apron_bot[1] - 2 * u)} '
        f'Q{_fmt(apron_bot[0])},{_fmt(apron_bot[1] + 5 * u)} '
        f'{_fmt(apron_bot[0] + fd * 11 * u)},{_fmt(apron_bot[1] - 4 * u)}" '
        f'fill="none" stroke="{zari_col}" stroke-width="{_fmt(4.2 * u)}" '
        f'stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M{_fmt(apron_bot[0] - fd * 9 * u)},{_fmt(apron_bot[1] - 2 * u)} '
        f'Q{_fmt(apron_bot[0])},{_fmt(apron_bot[1] + 5 * u)} '
        f'{_fmt(apron_bot[0] + fd * 11 * u)},{_fmt(apron_bot[1] - 4 * u)}" '
        f'fill="none" stroke="{zari_light}" stroke-width="{_fmt(1.4 * u)}" '
        f'stroke-linecap="round"/>'
    )

    # 5) Warrior waist kamarbandh / golden girdle securing the kachcha tuck
    parts.append(
        f'<path d="M{_fmt(waist_back[0] - fd * 3 * u)},{_fmt(waist_back[1] - 3 * u)} '
        f'Q{_fmt(hx)},{_fmt(waist_y + 10 * u)} '
        f'{_fmt(waist_front[0] + fd * 3 * u)},{_fmt(waist_front[1] - 2 * u)} '
        f'L{_fmt(waist_front[0] + fd * 2 * u)},{_fmt(waist_front[1] + 10 * u)} '
        f'Q{_fmt(hx)},{_fmt(waist_y + 21 * u)} '
        f'{_fmt(waist_back[0] - fd * 2 * u)},{_fmt(waist_back[1] + 9 * u)} Z" '
        f'fill="{zari_col}" stroke="{INK}" stroke-width="{_fmt(sw * 0.88)}" '
        f'stroke-linejoin="round"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(hx + fd * 2 * u)}" cy="{_fmt(waist_y + 11 * u)}" '
        f'rx="{_fmt(6.2 * u)}" ry="{_fmt(4.5 * u)}" fill="{sari_deep}" '
        f'stroke="{zari_light}" stroke-width="{_fmt(1.5 * u)}"/>'
    )

    parts.append("</g>")
    return "\n".join(parts)


def render_saree_kick_pleats(
    hip_xy: Sequence[float],
    stand_ankle_xy: Sequence[float],
    kick_knee_xy: Sequence[float],
    kick_ankle_xy: Sequence[float],
    sari_col: str = "#b83228",
    zari_col: str = "#d89c36",
    style: str = "nivi",
    phase: float = 0.5,
    facing: int = 1,
    view: str = "side",
    uid: Optional[str] = None,
) -> str:
    """Render dynamic saree pleats/kachcha drape during a martial kick across `side`, `3/4`, `front`.

    Args:
        hip_xy: `(x, y)` hip anchor in canvas coordinates.
        stand_ankle_xy: `(x, y)` supporting/standing ankle position.
        kick_knee_xy: `(x, y)` raised kicking knee position.
        kick_ankle_xy: `(x, y)` raised kicking ankle/foot position.
        sari_col: Base silk saree hex color (warm-crayon palette).
        zari_col: Golden zari border hex color.
        style: `"nivi"` (flowing pleated fan saree) or `"veeragachche"` (warrior-tucked kachcha).
        phase: Normalized animation phase `0.0..1.0` (`NaN`/`Inf` safe).
        facing: `1` (facing right) or `-1` (facing left).
        view: `"side"`, `"3/4"` (`"three_quarter"`), or `"front"`.
        uid: Optional SVG element ID prefix.

    Returns:
        SVG `<g>` snippet string ready to embed inside a scene or character group.
    """
    hip = _sanitize_xy(hip_xy, (420.0, 440.0))
    stand_ank = _sanitize_xy(stand_ankle_xy, (hip[0] - 12.0, hip[1] + 170.0))
    kick_knee = _sanitize_xy(kick_knee_xy, (hip[0] + 75.0, hip[1] - 18.0))
    kick_ank = _sanitize_xy(kick_ankle_xy, (hip[0] + 155.0, hip[1] - 42.0))

    p = _sanitize_phase(phase, 0.5)
    fd = _norm_facing(facing)
    vw = _norm_view(view)
    st = _norm_style(style)
    tag = _clean_uid(uid, prefix="srp")

    sc = str(sari_col or SAREE_CRIMSON).strip() or SAREE_CRIMSON
    zc = str(zari_col or ZARI_GOLD).strip() or ZARI_GOLD

    if st == "veeragachche":
        return _render_veeragachche_pleats(
            hip, stand_ank, kick_knee, kick_ank, sc, zc, p, fd, vw, tag
        )
    return _render_nivi_pleats(
        hip, stand_ank, kick_knee, kick_ank, sc, zc, p, fd, vw, tag
    )


# ---------------------------------------------------------------------------
# 2. Reusable Trailing Pallu Motion Ribbon Helper
# ---------------------------------------------------------------------------


def render_pallu_motion_trail(
    shoulder_xy: Sequence[float],
    phase: float = 0.5,
    facing: int = 1,
    sari_col: str = "#b83228",
    zari_col: str = "#d89c36",
    intensity: float = 1.0,
    view: str = "side",
    uid: Optional[str] = None,
) -> str:
    """Render a flowing sinusoidal silk *pallu* trailing behind the kicker's shoulder.

    Features golden *zari* border stripes along both edges, woven end-band motifs,
    *jhalar* fringe tassels, and phase-lagged S-curve whip peaking right after kick impact.
    """
    sx, sy = _sanitize_xy(shoulder_xy, (410.0, 340.0))
    p = _sanitize_phase(phase, 0.5)
    fd = _norm_facing(facing)
    vw = _norm_view(view)
    inten = max(0.25, min(2.2, _sanitize_float(intensity, 1.0)))
    tag = _clean_uid(uid, prefix="pal")

    sc = str(sari_col or SAREE_CRIMSON).strip() or SAREE_CRIMSON
    zc = str(zari_col or ZARI_GOLD).strip() or ZARI_GOLD
    sari_shade = _blend_hex(sc, INK, 0.32)
    sari_light = _blend_hex(sc, IVORY, 0.26)
    zari_light = _blend_hex(zc, BUTTER_CREAM, 0.34)

    whip = _lagged_whip(p)
    # 12 Hz on-twos cloth boil harmonic for organic hand-drawn silk flutter
    boil_step = int(math.floor(p * 12.0 + 1e-6))
    boil_sin = math.sin(boil_step * 1.48)
    # View-adapted length and gravity-drooped S-curve so pallu feels weighted, never like a stiff horizontal board
    if vw == "front":
        trail_len = (96.0 + 38.0 * whip) * inten
        droop_base = (44.0 - 14.0 * whip) * inten
    elif vw == "three_quarter":
        trail_len = (122.0 + 46.0 * whip) * inten
        droop_base = (52.0 - 16.0 * whip) * inten
    else:
        trail_len = (138.0 + 52.0 * whip) * inten
        droop_base = (58.0 - 18.0 * whip) * inten

    # Sample 13 points along a phase-lagged gravity-drooped S-curve centerline
    n_pts = 13
    center_pts: List[Tuple[float, float]] = []
    half_widths: List[float] = []
    base_wave_phase = p * math.tau * 1.35 - 0.85

    for i in range(n_pts):
        t = i / float(n_pts - 1)
        x = sx - fd * (trail_len * (t ** 0.94))
        # Traveling S-wave that amplifies toward the trailing korvai end-piece at kick peak
        amp = (9.5 + 22.0 * whip) * inten * (t ** 1.18)
        y_wave = (math.sin(base_wave_phase - t * 4.6) * 0.76 + boil_sin * 0.24 * t) * amp
        # Natural silk gravity droop from shoulder, curling gently upward at the trailing whip tip
        y_droop = droop_base * (1.15 * t - 0.42 * (t ** 2.1) * whip)
        y = sy + y_droop + y_wave
        center_pts.append((x, y))
        # Ribbon widens gracefully from gathered shoulder pin (9.5px) to flared korvai pallu hem (23px)
        hw = (9.5 + 13.5 * (t ** 0.86)) * min(1.32, 0.70 + 0.30 * inten)
        half_widths.append(hw)

    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    top_zari_in: List[Tuple[float, float]] = []
    bot_zari_in: List[Tuple[float, float]] = []

    for i in range(n_pts):
        p_prev = center_pts[max(0, i - 1)]
        p_next = center_pts[min(n_pts - 1, i + 1)]
        ux, uy = _unit_vec(p_prev, p_next, (-float(fd), 0.0))
        # Ensure normal points consistently "up" in screen space (negative y)
        nx, ny = -uy, ux
        if ny > 0:
            nx, ny = -nx, -ny
        hw = half_widths[i]
        cx, cy = center_pts[i]
        top_pts.append((cx + nx * hw, cy + ny * hw))
        bot_pts.append((cx - nx * hw, cy - ny * hw))
        top_zari_in.append((cx + nx * (hw * 0.72), cy + ny * (hw * 0.72)))
        bot_zari_in.append((cx - nx * (hw * 0.72), cy - ny * (hw * 0.72)))

    def _polyline_d(pts: List[Tuple[float, float]]) -> str:
        d = f"M{_fmt(pts[0][0])},{_fmt(pts[0][1])}"
        for k in range(1, len(pts)):
            d += f" L{_fmt(pts[k][0])},{_fmt(pts[k][1])}"
        return d

    def _closed_strip(upper: List[Tuple[float, float]], lower: List[Tuple[float, float]]) -> str:
        d = _polyline_d(upper)
        for k in range(len(lower) - 1, -1, -1):
            d += f" L{_fmt(lower[k][0])},{_fmt(lower[k][1])}"
        return d + " Z"

    sw = max(1.3, 1.9 * min(1.3, inten))
    parts: List[str] = [f'<g id="{tag}_pallu">']

    # 1) Main silk pallu body
    parts.append(
        f'<path d="{_closed_strip(top_pts, bot_pts)}" fill="{sc}" '
        f'stroke="{INK}" stroke-width="{_fmt(sw)}" stroke-linejoin="round"/>'
    )

    # 2) Inner silk fold shadow strip (lower half) + sunlit sheen (upper quarter)
    parts.append(
        f'<path d="{_closed_strip(center_pts, bot_pts)}" fill="{sari_shade}" opacity="0.28"/>'
    )
    parts.append(
        f'<path d="{_polyline_d(top_zari_in)}" fill="none" stroke="{sari_light}" '
        f'stroke-width="{_fmt(sw * 1.1)}" stroke-linecap="round" opacity="0.34"/>'
    )

    # 3) Twin golden zari border bands along top & bottom edges of the pallu
    parts.append(
        f'<path d="{_closed_strip(top_pts, top_zari_in)}" fill="{zc}" '
        f'stroke="{INK}" stroke-width="{_fmt(sw * 0.55)}" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<path d="{_closed_strip(bot_zari_in, bot_pts)}" fill="{zc}" '
        f'stroke="{INK}" stroke-width="{_fmt(sw * 0.55)}" stroke-linejoin="round"/>'
    )

    # Fine bright gold piping along the middle of each zari band
    top_pipe = [_lerp_pt(top_pts[k], top_zari_in[k], 0.5) for k in range(n_pts)]
    bot_pipe = [_lerp_pt(bot_pts[k], bot_zari_in[k], 0.5) for k in range(n_pts)]
    parts.append(
        f'<path d="{_polyline_d(top_pipe)}" fill="none" stroke="{zari_light}" '
        f'stroke-width="{_fmt(sw * 0.48)}" stroke-linecap="round" opacity="0.88"/>'
    )
    parts.append(
        f'<path d="{_polyline_d(bot_pipe)}" fill="none" stroke="{zari_light}" '
        f'stroke-width="{_fmt(sw * 0.48)}" stroke-linecap="round" opacity="0.88"/>'
    )

    # 4) Rich woven zari cross-stripes near the trailing pallu end
    for idx in (n_pts - 3, n_pts - 2):
        ta, ba = top_pts[idx], bot_pts[idx]
        parts.append(
            f'<line x1="{_fmt(ta[0])}" y1="{_fmt(ta[1])}" '
            f'x2="{_fmt(ba[0])}" y2="{_fmt(ba[1])}" '
            f'stroke="{zc}" stroke-width="{_fmt(3.8 * min(1.25, inten))}" '
            f'stroke-linecap="round" opacity="0.92"/>'
        )
        parts.append(
            f'<line x1="{_fmt(ta[0])}" y1="{_fmt(ta[1])}" '
            f'x2="{_fmt(ba[0])}" y2="{_fmt(ba[1])}" '
            f'stroke="{zari_light}" stroke-width="{_fmt(1.3 * min(1.25, inten))}" '
            f'stroke-linecap="round" opacity="0.86"/>'
        )

    # 5) Subtle golden jhalar fringe tassels trailing off the pallu tip
    tip_t, tip_b = top_pts[-1], bot_pts[-1]
    ux_end, uy_end = _unit_vec(center_pts[-2], center_pts[-1], (-float(fd), 0.0))
    for k in range(5):
        frac = (k + 0.5) / 5.0
        base = _lerp_pt(tip_t, tip_b, frac)
        tlen = (9.5 + 4.5 * whip) * min(1.25, inten)
        end = (
            base[0] + ux_end * tlen,
            base[1] + uy_end * tlen + math.sin(p * 8.0 + k * 1.1) * 2.5,
        )
        parts.append(
            f'<line x1="{_fmt(base[0])}" y1="{_fmt(base[1])}" '
            f'x2="{_fmt(end[0])}" y2="{_fmt(end[1])}" '
            f'stroke="{zc}" stroke-width="{_fmt(1.5 * min(1.2, inten))}" '
            f'stroke-linecap="round"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(end[0])}" cy="{_fmt(end[1])}" r="{_fmt(1.5 * min(1.2, inten))}" '
            f'fill="{zari_light}" stroke="{INK}" stroke-width="0.6"/>'
        )

    # 6) Shoulder clasp / pleated pin anchor
    parts.append(
        f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(5.0 * min(1.2, inten))}" '
        f'fill="{zc}" stroke="{INK}" stroke-width="{_fmt(1.3 * min(1.2, inten))}"/>'
    )
    parts.append(
        f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(2.2 * min(1.2, inten))}" '
        f'fill="{zari_light}"/>'
    )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 3. Reusable Payal / Ghungroo Strike Glint Helper
# ---------------------------------------------------------------------------


def _star4_path(cx: float, cy: float, r_outer: float, r_inner: float, rot_deg: float = 0.0) -> str:
    pts: List[Tuple[float, float]] = []
    base = math.radians(rot_deg)
    for i in range(8):
        ang = base + i * (math.pi / 4.0)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    d = f"M{_fmt(pts[0][0])},{_fmt(pts[0][1])}"
    for px, py in pts[1:]:
        d += f" L{_fmt(px)},{_fmt(py)}"
    return d + " Z"


def render_payal_strike_glint(
    foot_xy: Sequence[float],
    phase: float = 0.5,
    scale: float = 1.0,
    uid: Optional[str] = None,
) -> str:
    """Render subtle golden *ghungroo* / anklet sparkle burst + warm-gold chime arcs on foot strike."""
    fx, fy = _sanitize_xy(foot_xy, (640.0, 380.0))
    p = _sanitize_phase(phase, 0.5)
    sc = max(0.35, min(2.5, _sanitize_float(scale, 1.0)))
    tag = _clean_uid(uid, prefix="pyl")

    imp = _impact_envelope(p)
    parts: List[str] = [f'<g id="{tag}_payal">']

    # 1) Delicate golden payal anklet band + tiny spherical ghungroo bells
    band_r = 10.5 * sc
    parts.append(
        f'<path d="M{_fmt(fx - band_r)},{_fmt(fy - 3.5 * sc)} '
        f'Q{_fmt(fx)},{_fmt(fy + 5.5 * sc)} {_fmt(fx + band_r)},{_fmt(fy - 3.0 * sc)}" '
        f'fill="none" stroke="{ZARI_GOLD}" stroke-width="{_fmt(2.8 * sc)}" '
        f'stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M{_fmt(fx - band_r)},{_fmt(fy - 3.5 * sc)} '
        f'Q{_fmt(fx)},{_fmt(fy + 5.5 * sc)} {_fmt(fx + band_r)},{_fmt(fy - 3.0 * sc)}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(1.1 * sc)}" '
        f'stroke-linecap="round"/>'
    )
    for k in range(5):
        t = (k + 0.5) / 5.0
        bx = fx + (t - 0.5) * (band_r * 1.75)
        by = fy + (3.2 - 5.5 * (t - 0.5) ** 2 * 4.0) * sc + 1.8 * sc
        parts.append(
            f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="{_fmt(2.1 * sc)}" '
            f'fill="{GOLD_BRIGHT}" stroke="{UMBER_INK}" stroke-width="{_fmt(0.75 * sc)}"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(bx - 0.5 * sc)}" cy="{_fmt(by - 0.5 * sc)}" '
            f'r="{_fmt(0.75 * sc)}" fill="{BUTTER_CREAM}"/>'
        )

    # 2) Warm-gold acoustic chime arcs radiating outward on strike
    if imp > 0.12:
        arc_op = min(0.90, 0.22 + 0.68 * imp)
        for ring_idx, (rad_base, stroke_col, dash) in enumerate(
            [
                (19.0, GOLD_LIGHT, f"{_fmt(5.0 * sc)} {_fmt(4.0 * sc)}"),
                (30.0, TEMPLE_GOLD, f"{_fmt(7.5 * sc)} {_fmt(5.5 * sc)}"),
                (42.0, EMBER_VERMILION, f"{_fmt(4.5 * sc)} {_fmt(7.0 * sc)}"),
            ]
        ):
            r = (rad_base + 11.0 * imp) * sc
            op = arc_op * (1.0 - ring_idx * 0.22)
            # Two opposing curved chime arcs (upper-right & lower-left)
            for a0_deg, a1_deg in ((-68.0, 26.0), (118.0, 206.0)):
                a0 = math.radians(a0_deg + p * 18.0)
                a1 = math.radians(a1_deg + p * 18.0)
                x0, y0 = fx + math.cos(a0) * r, fy + math.sin(a0) * r
                x1, y1 = fx + math.cos(a1) * r, fy + math.sin(a1) * r
                parts.append(
                    f'<path d="M{_fmt(x0)},{_fmt(y0)} A{_fmt(r)},{_fmt(r)} 0 0 1 {_fmt(x1)},{_fmt(y1)}" '
                    f'fill="none" stroke="{stroke_col}" stroke-width="{_fmt((2.2 - ring_idx * 0.4) * sc)}" '
                    f'stroke-dasharray="{dash}" stroke-linecap="round" opacity="{_fmt(op)}"/>'
                )

    # 3) Golden 4-point ghungroo sparkle stars
    star_configs = [
        (fx + 14.0 * sc, fy - 13.0 * sc, (8.5 + 8.5 * imp) * sc, 12.0 + p * 30.0, GOLD_LIGHT, 0.94),
        (fx - 15.0 * sc, fy + 10.0 * sc, (5.5 + 5.5 * imp) * sc, 35.0 - p * 24.0, BUTTER_CREAM, 0.88),
        (fx + 22.0 * sc, fy + 12.0 * sc, (4.5 + 4.8 * imp) * sc, 20.0 + p * 40.0, GOLD_BRIGHT, 0.84),
    ]
    for sx_p, sy_p, r_out, rot, col, op_max in star_configs:
        op = min(op_max, 0.28 + 0.72 * imp)
        parts.append(
            f'<path d="{_star4_path(sx_p, sy_p, r_out, r_out * 0.28, rot)}" '
            f'fill="{col}" stroke="{AMBER_DEEP}" stroke-width="{_fmt(0.85 * sc)}" '
            f'opacity="{_fmt(op)}"/>'
        )
        # Warm butter-cream sparkle core
        parts.append(
            f'<circle cx="{_fmt(sx_p)}" cy="{_fmt(sy_p)}" r="{_fmt(r_out * 0.16)}" '
            f'fill="{WARM_CREAM}" opacity="{_fmt(op)}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 4. Character Resolution & Joint Projection Helpers
# ---------------------------------------------------------------------------




# ---------------------------------------------------------------------------
# Self-Contained Fallback Helpers (if leg_combat_kicks is unavailable)
# ---------------------------------------------------------------------------

def _try_import_lck() -> Any:
    try:
        import leg_combat_kicks as lck
        return lck
    except Exception:
        return None


def _safe_place_char(char_obj: Any, x: float, y: float, scale: float = 1.0, flip: bool = False) -> Any:
    fn = getattr(char_obj, "place", None)
    if not callable(fn):
        return char_obj
    try:
        return fn(x, y, scale=scale, flip=flip)
    except TypeError:
        try:
            return fn(x, y, scale, flip)
        except TypeError:
            return fn(x, y, scale)


def _extract_char_svg(char_obj: Any) -> str:
    fn = getattr(char_obj, "svg", None)
    return str(fn()) if callable(fn) else str(char_obj)


def _fallback_kick_pose_dict(move: str, phase: float, role: str = "attacker", view: str = "side") -> Dict[str, Any]:
    p = _sanitize_phase(phase, 0.5)
    imp = _impact_envelope(p)
    mv = _norm_kick(move)
    if role == "defender":
        rec = imp if p >= 0.35 else 0.0
        return {
            "role": "defender",
            "expression": "shocked" if rec > 0.3 else "angry",
            "jump_y": -14.0 * rec,
            "legs": {
                "L": {"thigh": -18.0 * rec - 10.0, "shin": 12.0, "lift": 0.1 * rec, "foot": 0.0},
                "R": {"thigh": 22.0 + 14.0 * rec, "shin": -16.0, "lift": 0.0, "foot": 0.0},
            },
            "arms": [],
            "kinematics": {
                "body_tilt_deg": 20.0 * rec,
                "recoil_dx_px": 42.0 * rec,
                "recoil_env": rec,
            },
        }

    # Attacker kinematics across 3 stages: chamber (0..0.35) -> whip (0.35..0.68) -> settle (0.68..1.0)
    if mv == "flying_jump_kick":
        thigh = 40.0 + 68.0 * imp
        shin = 15.0 + 92.0 * imp
        p_thigh = -36.0 * imp - 12.0
        p_shin = -58.0 * imp - 22.0
        jump_y = -110.0 * math.sin(p * math.pi)
        tilt = -26.0 * imp
    elif mv == "front_push_kick" or mv == "front_snap_kick":
        thigh = 32.0 + 62.0 * imp
        shin = 10.0 + 82.0 * imp
        p_thigh = 12.0
        p_shin = -16.0
        jump_y = -8.0 * imp
        tilt = -14.0 * imp
    elif mv == "low_sweep_kick":
        thigh = 28.0 + 42.0 * imp
        shin = 18.0 + 48.0 * imp
        p_thigh = -18.0
        p_shin = 24.0
        jump_y = 26.0 * imp
        tilt = -22.0 * imp
    else:  # roundhouse_kick
        thigh = 38.0 + 70.0 * imp
        shin = 12.0 + 98.0 * imp
        p_thigh = 14.0
        p_shin = -20.0
        jump_y = -12.0 * imp
        tilt = -20.0 * imp

    return {
        "role": "attacker",
        "expression": "fierce",
        "kicking_leg": "L",
        "plant_leg": "R",
        "jump_y": jump_y,
        "cloth_sway": 12.0 * imp,
        "pallu_sway": 14.0 * imp,
        "legs": {
            "L": {"thigh": thigh, "shin": shin, "lift": 0.15 * imp, "foot": 22.0 * imp},
            "R": {"thigh": p_thigh, "shin": p_shin, "lift": 0.0, "foot": 14.0 * imp},
        },
        "kinematics": {
            "body_tilt_deg": tilt,
            "recoil_dx_px": 0.0,
            "recoil_env": 0.0,
            "whip_env": imp,
        },
    }


def _fallback_build_char(canon: str, pose_dict: Dict[str, Any], view: str, facing: int, uid: str) -> Any:
    import kit_registry
    key = str(canon or "mahisha").strip().lower()
    try:
        builder = kit_registry.get_character(key)
    except Exception:
        builder = kit_registry.get_character("ravana")
    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    hook_pose = {k: v for k, v in pose_dict.items() if k not in ("l_hip", "r_hip", "kinematics")}
    desired = {
        "uid": uid,
        "view": view,
        "facing": facing,
        "pose": "stand",
        "hide_hand_weapon": True,
        "pose_dict": hook_pose,
        "em": pose_dict.get("expression", "fierce"),
    }
    call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
    return builder(**call_kw)


def _fallback_arena_backdrop_svg(W: int, H: int, bg_col: str, ax: float, bx: float, tag: str) -> str:
    ground_y = H * 0.78
    return (
        f'<g id="{tag}_bg">'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{bg_col}"/>'
        f'<rect x="0" y="{_fmt(ground_y)}" width="{W}" height="{_fmt(H - ground_y)}" fill="{PARCHMENT_AGED}"/>'
        f'<line x1="0" y1="{_fmt(ground_y)}" x2="{W}" y2="{_fmt(ground_y)}" '
        f'stroke="{PARCHMENT_EDGE}" stroke-width="2.5" stroke-dasharray="10 8"/>'
        f'<ellipse cx="{_fmt(ax)}" cy="{_fmt(H * 0.89)}" rx="{_fmt(W * 0.06)}" ry="{_fmt(H * 0.022)}" '
        f'fill="{UMBER_INK}" opacity="0.22"/>'
        f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(H * 0.89)}" rx="{_fmt(W * 0.06)}" ry="{_fmt(H * 0.022)}" '
        f'fill="{UMBER_INK}" opacity="0.22"/>'
        f'</g>'
    )


def _fallback_kick_fx_svg(cx: float, cy: float, phase: float, scale: float, tag: str) -> str:
    imp = _impact_envelope(phase)
    if imp < 0.15:
        return ""
    r1 = (24.0 + 28.0 * imp) * scale
    r2 = (42.0 + 36.0 * imp) * scale
    return (
        f'<g id="{tag}_fx" opacity="{_fmt(min(0.95, 0.25 + 0.75 * imp))}">'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r2)}" fill="none" '
        f'stroke="{EMBER_VERMILION}" stroke-width="{_fmt(2.5 * scale)}" stroke-dasharray="10 8" opacity="0.65"/>'
        f'<path d="{_star4_path(cx, cy, r1, r1 * 0.36, 18.0)}" fill="{GOLD_LIGHT}" '
        f'stroke="{EMBER_VERMILION}" stroke-width="{_fmt(2.2 * scale)}"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r1 * 0.24)}" fill="{WARM_CREAM}"/>'
        f'</g>'
    )


def _resolve_female_character(
    canon: str,
    pose_dict: Dict[str, Any],
    view: str,
    facing: int,
    uid: str,
) -> Tuple[Any, str, str]:
    """Build a canon female character (durga, kali, sita, draupadi, parvati, etc.)
    and return `(char_obj, sari_col, zari_col)`."""
    lck = _try_import_lck()
    import myth_devi

    key = str(canon or "durga").strip().lower()
    sari_col, zari_col, _ = CANON_SAREE_PALETTES.get(
        key, (SAREE_CRIMSON, ZARI_GOLD, CRIMSON_DEEP)
    )

    hook_pose = {
        k: v for k, v in pose_dict.items()
        if k not in ("l_hip", "r_hip", "kinematics")
    }
    if view == "front":
        kick_sd = str(pose_dict.get("kicking_leg", "L"))
        plant_sd = str(pose_dict.get("plant_leg", "R"))
        hook_pose["legs"] = {
            kick_sd: {"thigh": 10.0, "shin": -14.0, "lift": 0.58, "foot": 0.0},
            plant_sd: {"thigh": 14.0, "shin": 6.0, "lift": 0.0, "foot": 0.0},
        }
    if "cloth_sway" in hook_pose:
        hook_pose["cloth_sway"] = max(-14.0, min(14.0, _sanitize_float(hook_pose["cloth_sway"], 0.0)))
    if "pallu_sway" in hook_pose:
        hook_pose["pallu_sway"] = max(-16.0, min(16.0, _sanitize_float(hook_pose["pallu_sway"], 0.0)))

    em = str(pose_dict.get("expression", "fierce"))
    if key in ("sita", "draupadi"):
        ch = myth_devi.sita(
            uid=uid, em=em, view=view, facing=facing,
            pose_dict=hook_pose, hide_hand_weapon=True, unarmed=True, halo=(key == "sita"),
        )
        ch.lower = "none"
        ch.lc = sari_col
        if key == "draupadi":
            ch.uc = "#b83228"
        ch.trim = zari_col
        _layers = getattr(ch, "layers", None)
        if isinstance(_layers, dict) and "lower2" in _layers:
            _layers["lower2"] = []
        return ch, sari_col, zari_col

    # Use leg_combat_kicks' canonical builder for durga, kali, parvati, chandika, lakshmi, saraswati
    if lck is not None:
        ch = lck._build_kick_character(
            key, pose_dict, view=view, facing=facing, unarmed=True, uid=uid
        )
    else:
        ch = _fallback_build_char(key, pose_dict, view=view, facing=facing, uid=uid)
    # Strip underlying static/duplicate saree layers so render_saree_kick_pleats is the single clean saree layer
    # while keeping BOTH articulated legs intact in layers["legs"]!
    figs = lck._iter_figures(ch) if (lck is not None and hasattr(lck, "_iter_figures")) else [ch]
    for _fg in figs:
        if hasattr(_fg, "lower"):
            _fg.lower = "none"
        _layers = getattr(_fg, "layers", None)
        if isinstance(_layers, dict):
            saved_far = getattr(_fg, "_lck_far_leg_chunks", None)
            saved_near = getattr(_fg, "_lck_near_leg_chunks", None)
            if isinstance(saved_far, list) and isinstance(saved_near, list) and (saved_far or saved_near):
                _layers["legs"] = list(saved_far) + list(saved_near)
            elif view == "front" and isinstance(_layers.get("legs"), list) and len(_layers["legs"]) >= 2:
                # Keep only the planted standing leg behind the foreshortened foreground kick leg
                half_l = max(1, len(_layers["legs"]) // 2)
                _layers["legs"] = _layers["legs"][:half_l]
            if "lower2" in _layers:
                _layers["lower2"] = []
    return ch, sari_col, zari_col


def _project_local_to_canvas(
    lx: float, ly: float, ax: float, ay: float, scale: float
) -> Tuple[float, float]:
    """Map 1080x1920 character-local coordinates to canvas coordinates."""
    return (ax + (lx - 540.0) * scale, ay + (ly - 745.0) * scale)


def _compute_attacker_joints(
    pose_dict: Dict[str, Any],
    ax: float,
    ay: float,
    scale: float,
    facing: int,
    view: str,
    move: str,
    phase: float,
    W: int,
    H: int,
) -> Dict[str, Tuple[float, float]]:
    """Compute canvas-space shoulder, hip, standing ankle, kicking knee, and kicking ankle."""
    fd = _norm_facing(facing)
    legs = pose_dict.get("legs") or {}
    kick_sd = str(pose_dict.get("kicking_leg", "L"))
    plant_sd = str(pose_dict.get("plant_leg", "R"))
    k_leg = legs.get(kick_sd) or {"thigh": 85.0, "shin": 92.0}
    p_leg = legs.get(plant_sd) or {"thigh": 12.0, "shin": -14.0}

    # Character-local anchors (matching profile_rig.py & crayon_human.py; tucked cleanly onto shoulder/blouse)
    sh_lx = (526.0 if fd > 0 else 554.0) if view == "side" else (510.0 if fd > 0 else 570.0)
    sh_ly = 1018.0
    hip_lx = 540.0
    hip_ly = 1310.0

    thigh_len = 278.0
    shin_len = 262.0

    p_th = math.radians(_sanitize_float(p_leg.get("thigh", 12.0), 12.0))
    p_sh = math.radians(_sanitize_float(p_leg.get("shin", -14.0), -14.0))
    pk_lx = hip_lx + fd * math.sin(p_th) * thigh_len
    pk_ly = hip_ly + math.cos(p_th) * thigh_len
    pa_lx = pk_lx + fd * math.sin(p_sh) * shin_len
    pa_ly = pk_ly + math.cos(p_sh) * shin_len

    k_th = math.radians(_sanitize_float(k_leg.get("thigh", 85.0), 85.0))
    k_sh = math.radians(_sanitize_float(k_leg.get("shin", 92.0), 92.0))
    if view == "three_quarter":
        x_f = 0.88
    elif view == "front":
        x_f = 0.72
    else:
        x_f = 1.0

    kk_lx = hip_lx + fd * math.sin(k_th) * thigh_len * x_f
    kk_ly = hip_ly + math.cos(k_th) * thigh_len
    ka_lx = kk_lx + fd * math.sin(k_sh) * shin_len * x_f
    ka_ly = kk_ly + math.cos(k_sh) * shin_len

    shoulder_xy = _project_local_to_canvas(sh_lx, sh_ly, ax, ay, scale)
    hip_xy = _project_local_to_canvas(hip_lx, hip_ly, ax, ay, scale)
    stand_ankle_xy = _project_local_to_canvas(pa_lx, pa_ly, ax, ay, scale)
    kick_knee_xy = _project_local_to_canvas(kk_lx, kk_ly, ax, ay, scale)
    kick_ankle_xy = _project_local_to_canvas(ka_lx, ka_ly, ax, ay, scale)

    # In front view, align kicking knee/ankle with the dramatic foreshortened foreground leg
    if view == "front":
        front_sc = min(W / 1280.0, H / 720.0) * 1.06
        imp = _impact_envelope(phase)
        if move == "roundhouse_kick":
            ka_x = hip_xy[0] + fd * (118.0 + 24.0 * imp) * front_sc
            ka_y = hip_xy[1] - (72.0 + 26.0 * imp) * front_sc
        elif move == "flying_jump_kick":
            ka_x = hip_xy[0] + fd * (88.0 + 18.0 * imp) * front_sc
            ka_y = hip_xy[1] - (36.0 + 16.0 * imp) * front_sc
        elif move == "low_sweep_kick":
            ka_x = hip_xy[0] + fd * (104.0 + 18.0 * imp) * front_sc
            ka_y = hip_xy[1] + (74.0 + 10.0 * imp) * front_sc
        else:  # front_push_kick / front_snap_kick
            ka_x = hip_xy[0] + fd * (64.0 + 18.0 * imp) * front_sc
            ka_y = hip_xy[1] - (22.0 + 16.0 * imp) * front_sc
        kick_ankle_xy = (ka_x, ka_y)
        kick_knee_xy = _lerp_pt(hip_xy, kick_ankle_xy, 0.56)

    return {
        "shoulder_xy": shoulder_xy,
        "hip_xy": hip_xy,
        "stand_ankle_xy": stand_ankle_xy,
        "kick_knee_xy": kick_knee_xy,
        "kick_ankle_xy": kick_ankle_xy,
    }


# ---------------------------------------------------------------------------
# 5. Standalone Showcase Frame Builder
# ---------------------------------------------------------------------------


def saree_martial_kick_frame(
    canon: str = "durga",
    defender: str = "mahisha",
    kick: str = "roundhouse_kick",
    saree_style: str = "veeragachche",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Compose a standalone `<svg>` frame of a saree-clad warrior goddess kicking.

    Combines canon female warrior & adversary from `leg_combat_kicks` with full
    dynamic saree pleats/kachcha drape (`render_saree_kick_pleats`), trailing silk
    pallu (`render_pallu_motion_trail`), golden payal strike glints
    (`render_payal_strike_glint`), and warm-crayon impact FX across `side`, `3/4`,
    and `front` views (100% `NaN`/`Inf` safe, zero border clipping).
    """
    lck = _try_import_lck()

    mv = lck._norm_move(_norm_kick(kick)) if lck is not None else _norm_kick(kick)
    p = _sanitize_phase(phase, default=0.5)
    vw = _norm_view(view)
    st = _norm_style(saree_style)
    W = max(320, int(_sanitize_float(width, 1280)))
    H = max(240, int(_sanitize_float(height, 720)))
    tag = _clean_uid(uid, prefix="smk")
    bg_col = str(bg or PARCHMENT).strip() or PARCHMENT

    att_facing = 1
    def_facing = -1

    pose_a = lck.kick_pose_dict(mv, p, role="attacker", flip=False, view=vw, unarmed=True) if lck is not None else _fallback_kick_pose_dict(mv, p, role="attacker", view=vw)
    pose_b = lck.kick_pose_dict(mv, p, role="defender", flip=True, view=vw, unarmed=True) if lck is not None else _fallback_kick_pose_dict(mv, p, role="defender", view=vw)

    char_a, sari_col, zari_col = _resolve_female_character(
        canon, pose_a, view=vw, facing=att_facing, uid=f"{tag}_a"
    )
    char_b = lck._build_kick_character(defender, pose_b, view=vw, facing=def_facing, unarmed=True, uid=f"{tag}_b") if lck is not None else _fallback_build_char(defender, pose_b, view=vw, facing=def_facing, uid=f"{tag}_b")

    # Frame-safe character scaling & positioning (zero border clipping across all views)
    base_scale = min(W / 1280.0, H / 720.0) * 0.335
    base_y = H * 0.365

    if vw == "three_quarter":
        scale_a = base_scale * 1.02
        scale_b = base_scale * 0.93
        sep_frac = 0.142 if mv in ("flying_jump_kick", "roundhouse_kick", "spinning_back_kick") else 0.132
        ax, bx = W * (0.5 - sep_frac), W * (0.5 + sep_frac)
        ay_base = base_y + H * 0.014
        by_base = base_y - H * 0.022
    elif vw == "front":
        scale_a = base_scale * 1.03
        scale_b = base_scale * 0.84
        ax = W * 0.40
        bx = W * 0.72
        ay_base = base_y + H * 0.012
        by_base = base_y - H * 0.032
    else:  # side
        scale_a = base_scale
        scale_b = base_scale
        sep_frac = 0.142 if mv in ("flying_jump_kick", "roundhouse_kick", "spinning_back_kick") else 0.132
        ax, bx = W * (0.5 - sep_frac), W * (0.5 + sep_frac)
        ay_base = base_y
        by_base = base_y

    kin_a = pose_a.get("kinematics") or {}
    kin_b = pose_b.get("kinematics") or {}
    att_tilt = _sanitize_float(kin_a.get("body_tilt_deg", 0.0), 0.0)
    def_tilt = _sanitize_float(kin_b.get("body_tilt_deg", 0.0), 0.0)
    recoil_dx = _sanitize_float(kin_b.get("recoil_dx_px", 0.0), 0.0) * (W / 1280.0)
    bx_eff = min(W * 0.84, bx + recoil_dx)

    jump_a_px = _sanitize_float(pose_a.get("jump_y", 0.0), 0.0) * scale_a
    jump_b_px = _sanitize_float(pose_b.get("jump_y", 0.0), 0.0) * scale_b

    hip_dy_a = (1310.0 - 745.0) * scale_a
    hip_dy_b = (1310.0 - 745.0) * scale_b
    ground_plane_a = H * (0.915 if vw == "three_quarter" else (0.920 if vw == "front" else 0.905))
    ground_plane_b = H * (0.880 if vw == "three_quarter" else (0.865 if vw == "front" else 0.905))

    ay_eff = ay_base + jump_a_px
    by_eff = by_base + jump_b_px
    piv_ax, piv_ay = ax, ay_eff + hip_dy_a
    piv_bx, piv_by = bx_eff, by_eff + hip_dy_b

    if lck is not None and hasattr(lck, "_compute_planted_foot_ground_xy"):
        foot_ax, foot_ay = lck._compute_planted_foot_ground_xy(
            ax, ay_eff, scale_a, pose_a, att_facing, vw, att_tilt, piv_ax, piv_ay
        )
        if mv != "flying_jump_kick":
            dy_lock_a = ground_plane_a - foot_ay
            ay_eff += dy_lock_a
            piv_ay += dy_lock_a
            foot_ay = ground_plane_a
        foot_bx, foot_by = lck._compute_planted_foot_ground_xy(
            bx_eff, by_eff, scale_b, pose_b, def_facing, vw, def_tilt, piv_bx, piv_by
        )
        if jump_b_px >= -2.0:
            dy_lock_b = ground_plane_b - foot_by
            by_eff += dy_lock_b
            piv_by += dy_lock_b
            foot_by = ground_plane_b
    else:
        foot_ax, foot_ay = ax, ground_plane_a
        foot_bx, foot_by = bx_eff, ground_plane_b

    _safe_place_char(char_a, ax, ay_eff, scale=scale_a, flip=False)
    _safe_place_char(char_b, bx_eff, by_eff, scale=scale_b, flip=False)

    joints = _compute_attacker_joints(
        pose_a, ax, ay_eff, scale_a, att_facing, vw, mv, p, W, H
    )

    # Bound pallu intensity so trailing silk stays cleanly inside frame left border
    avail_left = max(48.0, joints["shoulder_xy"][0] - W * 0.04)
    pallu_inten = min(1.08 * (W / 1280.0), avail_left / 210.0)
    pallu_svg = render_pallu_motion_trail(
        joints["shoulder_xy"],
        phase=p,
        facing=att_facing,
        sari_col=sari_col,
        zari_col=zari_col,
        intensity=pallu_inten,
        view=vw,
        uid=f"{tag}_pal",
    )

    saree_pleats_svg = render_saree_kick_pleats(
        hip_xy=joints["hip_xy"],
        stand_ankle_xy=joints["stand_ankle_xy"],
        kick_knee_xy=joints["kick_knee_xy"],
        kick_ankle_xy=joints["kick_ankle_xy"],
        sari_col=sari_col,
        zari_col=zari_col,
        style=st,
        phase=p,
        facing=att_facing,
        view=vw,
        uid=f"{tag}_srp",
    )

    payal_sc = min(W / 1280.0, H / 720.0) * (1.05 if vw == "front" else 0.96)
    payal_xy = joints["kick_ankle_xy"]
    if vw == "front":
        payal_xy = (
            payal_xy[0] - att_facing * 18.0 * payal_sc,
            payal_xy[1] + 24.0 * payal_sc,
        )
    payal_svg = render_payal_strike_glint(
        payal_xy,
        phase=p,
        scale=payal_sc,
        uid=f"{tag}_pyl",
    )

    drape_b = lck._drape_flow_ribbon_svg(defender, piv_bx, piv_by, pose_b, scale=scale_b * 1.32, facing=def_facing, uid=f"{tag}_db") if lck is not None else ""

    layers: List[str] = [
        lck._arena_backdrop_svg(
            W, H, bg_col, uid=tag, ax=ax, bx=bx_eff, jump_a=jump_a_px, jump_b=jump_b_px, view=vw,
            shadow_a_xy=(foot_ax, ground_plane_a),
            shadow_b_xy=(foot_bx, ground_plane_b),
            lean_a=att_tilt,
            lean_b=def_tilt,
        ) if lck is not None else _fallback_arena_backdrop_svg(W, H, bg_col, ax, bx_eff, tag)
    ]

    # Grounded plant pivot scuff dust anchored directly under true planted foot (capped scale <= 0.58)
    dust_cap = min(0.58, min(W / 1280.0, H / 720.0) * 0.56)
    if lck is not None and (mv != "flying_jump_kick" or p < 0.28 or p > 0.65):
        scuff = lck._plant_pivot_scuff_svg(
            foot_ax,
            ground_plane_a,
            pose_a,
            scale=dust_cap,
            facing=att_facing,
            uid=f"{tag}_pv",
        )
        if scuff:
            layers.append(scuff)

    # Defender recoil scuff dust
    def_rec = _sanitize_float(kin_b.get("recoil_env", 0.0), 0.0)
    if lck is not None and def_rec > 0.25:
        rec_scuff = lck._plant_pivot_scuff_svg(
            foot_bx,
            ground_plane_b,
            {
                "kinematics": {
                    "plant_heel_lift_deg": 18.0 * def_rec,
                    "plant_pivot_deg": 30.0 * def_rec,
                    "whip_env": def_rec,
                    "cushion_env": 0.0,
                }
            },
            scale=min(0.55, dust_cap * 0.84),
            facing=def_facing,
            uid=f"{tag}_rpv",
        )
        if rec_scuff:
            layers.append(rec_scuff)

    att_rot_attr = (
        f' transform="rotate({_fmt(att_tilt)} {_fmt(piv_ax)} {_fmt(piv_ay)})"'
        if abs(att_tilt) > 0.2
        else ""
    )
    def_rot_attr = (
        f' transform="rotate({_fmt(def_tilt)} {_fmt(piv_bx)} {_fmt(piv_by)})"'
        if abs(def_tilt) > 0.2
        else ""
    )

    # Defender layer
    layers.append(
        f'<g id="{tag}_defender"{def_rot_attr}>\n{drape_b}\n{_extract_char_svg(char_b)}\n</g>'
    )

    # Attacker layer: trailing pallu BEHIND body -> character -> saree pleats OVER legs -> payal glint
    if vw == "front":
        layers.append(
            f'<g id="{tag}_attacker"{att_rot_attr}>\n'
            f'{pallu_svg}\n'
            f'{_extract_char_svg(char_a)}\n'
            f'{saree_pleats_svg}\n'
            f'</g>'
        )
        # Dramatic foreshortened foreground kick leg + impact FX + payal strike glint
        front_leg_sc = min(W / 1280.0, H / 720.0) * 1.04
        fx_cx, fx_cy = joints["kick_ankle_xy"]
        if lck is not None:
            layers.append(
                lck.kick_fx_svg(
                    mv, phase=p, cx=fx_cx, cy=fx_cy,
                    scale=min(W / 1280.0, H / 720.0) * 0.92,
                    flip=False, uid=f"{tag}_fx", view="front",
                )
            )
            s_shade = _blend_hex(sari_col, INK, 0.34)
            s_lite = _blend_hex(sari_col, IVORY, 0.24)
            layers.append(
                lck._front_foreshortened_kick_leg_svg(
                    canon, char_a, mv, p, hip_x=piv_ax, hip_y=piv_ay,
                    scale=front_leg_sc, facing=att_facing, uid=f"{tag}_fk",
                    is_saree=True,
                    saree_style=st,
                    saree_palette=(sari_col, zari_col, s_shade, s_lite),
                )
            )
        else:
            layers.append(_fallback_kick_fx_svg(fx_cx, fx_cy, p, min(W / 1280.0, H / 720.0), f"{tag}_fx"))
        layers.append(payal_svg)
    else:
        layers.append(
            f'<g id="{tag}_attacker"{att_rot_attr}>\n'
            f'{pallu_svg}\n'
            f'{_extract_char_svg(char_a)}\n'
            f'{saree_pleats_svg}\n'
            f'{payal_svg}\n'
            f'</g>'
        )
        if mv == "stomp_earthshaker":
            fx_cx, fx_cy = ax + W * 0.06, H * 0.78
        elif mv == "low_sweep_kick":
            fx_cx, fx_cy = W * 0.50, H * 0.74
        elif mv == "flying_jump_kick":
            fx_cx, fx_cy = W * 0.50, H * 0.53
        elif mv == "roundhouse_kick":
            fx_cx, fx_cy = W * 0.50, H * 0.52
        else:
            fx_cx, fx_cy = W * 0.50, H * 0.59

        if lck is not None:
            layers.append(
                lck.kick_fx_svg(
                    mv, phase=p, cx=fx_cx, cy=fx_cy,
                    scale=min(W / 1280.0, H / 720.0) * 0.94,
                    flip=False, uid=f"{tag}_fx", view=vw,
                )
            )
        else:
            layers.append(_fallback_kick_fx_svg(fx_cx, fx_cy, p, min(W / 1280.0, H / 720.0), f"{tag}_fx"))

    # Subtle warm crayon paper grain overlay
    try:
        import anime_fx_crayon_grain as _grain

        layers.append(
            _grain.crayon_paper_grain_overlay(
                w=W, h=H, t=p, intensity=0.16, tone="parchment", seed=17, uid=f"{tag}_grn"
            )
        )
    except Exception:
        pass

    body = "\n".join(layers)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
        f'<defs>{lck._CRAYON_FILTER_DEF if lck is not None else ""}</defs>\n'
        f'{body}\n'
        f'</svg>'
    )


__all__ = [
    "SAREE_STYLES",
    "CANON_SAREE_PALETTES",
    "USAGE_NOTES",
    "render_saree_kick_pleats",
    "render_pallu_motion_trail",
    "render_payal_strike_glint",
    "saree_martial_kick_frame",
]
