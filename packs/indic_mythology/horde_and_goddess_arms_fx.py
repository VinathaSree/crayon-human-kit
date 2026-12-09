"""horde_and_goddess_arms_fx.py — Kit v42.0.0 Demon Horde Formation/Animation & Goddess Multi-Arm Radiance FX.

Unifies and upgrades the legacy v2.21.0 demos (`demo_horde.py`, `demo_horde_anim.py`,
`demo_goddess_arms.py`) into parameterized, CairoSVG-safe, multi-view (`front`, `3/4`, `side`)
production builders obeying the strict warm grainy Shin-chan crayon palette:
  - 0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan.
  - Full `NaN`/`Inf` safety on all numeric inputs.
  - Clean integration with Kit v41 `selective_arm_control` (`manifest_extra_arms`,
    `apply_per_arm_directives`, `arm_retraction_shimmer_svg`).

Public API:
  - `asura_horde_march_frame(count=12, phase=0.5, view="side", horde_style="shumbha_army", width=1280, height=720, bg="#f4ead6", uid=None) -> str`
  - `goddess_multi_arm_display_frame(canon="durga", phase=0.5, view="front", arms_mode="full_radiance", width=1280, height=720, bg="#f4ead6", uid=None) -> str`
  - `USAGE_NOTES`
"""
from __future__ import annotations

import itertools
import math
import random
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

import crayon_human as ch
from crayon_human import Arm
import myth_asura as asu
import myth_devi as md
import myth_shakti as sh
import selective_arm_control as sac

KIT_VERSION = "42.0.0"

# ---------------------------------------------------------------------------
# Strict Warm Grainy Shin-chan Crayon Palette (0 black, 0 white, 0 neon, 0 cyan)
# ---------------------------------------------------------------------------
PARCHMENT_BASE = "#f4ead6"
PARCHMENT_WARM = "#efe1c4"
PARCHMENT_IVORY = "#f8f0dc"
PARCHMENT_AGED = "#e4cfa8"
SANDSTONE = "#d4b788"

INK_WARM = "#2c241d"
INK_PLUM = "#34232d"
INK_UMBER = "#442c22"
INK_SEPIA = "#5a3c2c"

DUSK_TOP = "#3c2432"
DUSK_MID = "#8e4533"
DUSK_LOW = "#d69254"
SUN_WARM = "#dc6c44"
RIDGE_FAR = "#6e4234"
RIDGE_MID = "#5e382b"
GROUND_FAR = "#724833"
GROUND_NEAR = "#583626"

DUST_LIGHT = "#ebd4ac"
DUST_OCHRE = "#d6ab70"
DUST_DEEP = "#b5824c"

CRIMSON_DEEP = "#8d2922"
CRIMSON_WARM = "#b4372b"
CRIMSON_RIM = "#5b1c19"

BANNER_CRIMSON = "#a63127"
BANNER_SAFFRON = "#d4822e"
BANNER_GOLD = "#e4b856"
WOOD_SHAFT = "#6d462c"
WOOD_HI = "#8f6140"
STEEL_WARM = "#7c7268"
STEEL_HI = "#b8aea2"

GOLD_CORE = "#f4d684"
GOLD_WARM = "#e2aa44"
GOLD_DEEP = "#bf8228"
SAFFRON_GLOW = "#d88434"
LOTUS_ROSE = "#d46e64"
LOTUS_SOFT = "#e9b3a4"
AURA_CREAM = "#f6e9cc"
AURA_AMBER = "#e6b65c"
PEDESTAL_STONE = "#c8ab7e"
PEDESTAL_SHADE = "#9e7e54"

_UID_COUNTER = itertools.count(1)

VALID_VIEWS = ("front", "3/4", "side")
HORDE_STYLES = ("shumbha_army", "raktabija_clones", "mahisha_vanguard")
ARMS_MODES = ("full_radiance", "manifest_surge", "selective_focus", "combat_flourish")
GODDESS_CANONS = (
    "durga",
    "chandika",
    "kali",
    "vaishnavi",
    "chamunda",
    "lakshmi",
    "saraswati",
    "parvati",
    "shakti_trio",
)

USAGE_NOTES: Dict[str, Any] = {
    "module": "horde_and_goddess_arms_fx.py",
    "kit_version": KIT_VERSION,
    "summary": (
        "Parameterized multi-view builders for depth-layered Asura demon horde formations "
        "(Shumbha's army march, Raktabija blood-drop clone emergence, Mahisha vanguard) "
        "and iconic multi-armed Devi radiance/manifestation frames integrated with v41 selective_arm_control."
    ),
    "when_to_use": [
        "Wide and establishing battlefield shots where Shumbha's or Mahisha's Asura army advances with spears, shields, war banners, and ochre dust clouds.",
        "Raktabija multiplication beats where crimson blood-drops fall, splat, and spawn staggered clone ranks via lightweight <use> instancing.",
        "Iconic Devi darshan, divine manifestation, or weapon-fan flourish reveals (Durga, Chandika, Kali, Vaishnavi, or the Shakti Trio).",
        "Smooth 2-to-8 arm divine manifestation transitions (`arms_mode='manifest_surge'`) or selective active-weapon focus (`arms_mode='selective_focus'`) leveraging v41 selective_arm_control.",
    ],
    "avoid_when": [
        "Tight 1-on-1 martial weapon clash close-ups (prefer `combat_motion.py`, `trident_360_combat.py`, or `selective_arm_control.selective_arm_frame`).",
        "Chariot-centered cavalry charges with 4-horse teams (prefer `war_crowd_engine.py`).",
        "Quiet dialogue two-shots or domestic scenes where heavy dust clouds or full 8-arm radiance would distract from facial acting.",
    ],
    "recommended_views": {
        "asura_horde_march_frame": ("side", "3/4", "front"),
        "goddess_multi_arm_display_frame": ("front", "3/4", "side"),
    },
    "recommended_sfx": {
        "asura_horde_march_frame": [
            "chariot_hooves_rumble",
            "impact_thunder_thump",
            "blade_slash_whoosh",
            "shankha_conch_blow",
        ],
        "goddess_multi_arm_display_frame": [
            "temple_bell_ghanta",
            "weapon_summon_shimmer",
            "astra_charge_hum",
            "petal_wind_chime",
            "shankha_conch_blow",
        ],
    },
    "horde_styles": HORDE_STYLES,
    "arms_modes": ARMS_MODES,
    "canons": GODDESS_CANONS,
}


# ---------------------------------------------------------------------------
# NaN / Inf Safety & Utility Helpers
# ---------------------------------------------------------------------------
def _safe_float(
    val: Any,
    default: float,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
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


def _safe_int(
    val: Any,
    default: int,
    lo: Optional[int] = None,
    hi: Optional[int] = None,
) -> int:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    i = int(round(f))
    if lo is not None and i < lo:
        i = lo
    if hi is not None and i > hi:
        i = hi
    return i


def _safe_phase(phase: Any, default: float = 0.5) -> float:
    try:
        p = float(phase)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(p):
        return default
    if 0.0 <= p <= 1.0:
        return p
    return p % 1.0


def _normalize_view(view: Any, default: str = "front") -> str:
    if not isinstance(view, str):
        return default
    v = view.strip().lower().replace("-", "_")
    if v in ("front", "frontal", "f"):
        return "front"
    if v in ("3/4", "3_4", "three_quarter", "three_quarters", "3q", "quarter"):
        return "3/4"
    if v in ("side", "profile", "s", "left", "right"):
        return "side"
    return default


def _sanitize_bg(bg: Any, default: str = PARCHMENT_BASE) -> str:
    if not isinstance(bg, str):
        return default
    s = bg.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return default
    rgb_val = int(s[1:], 16)
    if rgb_val == 0 or rgb_val == 0xFFFFFF:
        return default
    return s.lower()


def _make_uid(uid: Optional[str], prefix: str) -> str:
    if isinstance(uid, str) and uid.strip():
        clean = re.sub(r"[^a-zA-Z0-9_]", "_", uid.strip())
        if clean:
            return clean
    return f"{prefix}_{next(_UID_COUNTER)}"


_DEFS_RE = re.compile(r"<defs>(.*?)</defs>", re.DOTALL)


def _split_defs_and_body(svg_fragment: str) -> Tuple[str, str]:
    """Extract all `<defs>...</defs>` blocks cleanly so top-level SVG has a single `<defs>`."""
    defs_chunks: List[str] = []

    def _collect(match: re.Match[str]) -> str:
        defs_chunks.append(match.group(1))
        return ""

    body = _DEFS_RE.sub(_collect, svg_fragment)
    return "".join(defs_chunks), body


def _crayon_grain_overlay(width: int, height: int, uid: str, opacity: float = 0.09) -> str:
    """Subtle warm parchment grain speckles (pure vector, CairoSVG-safe, zero heavy filters)."""
    g = random.Random(f"grain_{uid}_{width}_{height}")
    parts: List[str] = [f'<g id="{uid}_grain" opacity="{opacity:.2f}">']
    n_specks = min(140, max(45, (width * height) // 9000))
    for _ in range(n_specks):
        x = g.uniform(8.0, width - 8.0)
        y = g.uniform(8.0, height - 8.0)
        rx = g.uniform(1.0, 3.2)
        ry = g.uniform(0.7, 2.0)
        rot = g.uniform(0.0, 180.0)
        col = g.choice((INK_UMBER, SANDSTONE, PARCHMENT_AGED, DUST_DEEP))
        parts.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate({rot:.0f} {x:.1f} {y:.1f})" fill="{col}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# PART 1: Demon Horde Formation & Animation Builder
# ---------------------------------------------------------------------------
def _horde_stride_legs(style: str, view: str, stride_ph: float) -> Dict[str, Any]:
    """Build phase-driven marching/charging leg kinematics for side, 3/4, and front views."""
    w = stride_ph * 2.0 * math.pi
    s = math.sin(w)
    c = math.cos(w)
    is_charge = style == "mahisha_vanguard"
    thigh_amp = 32.0 if is_charge else 24.0
    shin_bend = 34.0 if is_charge else 25.0
    lift_amp = 0.30 if is_charge else 0.22

    if view == "side":
        l_th = thigh_amp * s
        r_th = -thigh_amp * s
        l_sh = l_th - (shin_bend * max(0.0, -s) + 12.0 * max(0.0, c))
        r_sh = r_th - (shin_bend * max(0.0, s) + 12.0 * max(0.0, -c))
        return {
            "profile": 1,
            "L": {"thigh": round(l_th, 1), "shin": round(l_sh, 1), "foot": round(-14.0 * s, 1), "lift": round(lift_amp * max(0.0, c), 2)},
            "R": {"thigh": round(r_th, 1), "shin": round(r_sh, 1), "foot": round(14.0 * s, 1), "lift": round(lift_amp * max(0.0, -c), 2)},
        }
    if view == "3/4":
        l_th = 6.0 + thigh_amp * 0.88 * s
        r_th = 6.0 - thigh_amp * 0.88 * s
        l_sh = -6.0 - shin_bend * 0.72 * max(0.0, -s)
        r_sh = -6.0 - shin_bend * 0.72 * max(0.0, s)
        return {
            "L": {"thigh": round(l_th, 1), "shin": round(l_sh, 1), "foot": round(-12.0 * s, 1), "lift": round(lift_amp * max(0.0, s), 2)},
            "R": {"thigh": round(r_th, 1), "shin": round(r_sh, 1), "foot": round(12.0 * s, 1), "lift": round(lift_amp * max(0.0, -s), 2)},
        }
    # front view: clear alternating march step & knee lift
    l_th = 7.0 + 15.0 * s
    r_th = 7.0 - 15.0 * s
    l_sh = -5.0 - 16.0 * max(0.0, s)
    r_sh = -5.0 - 16.0 * max(0.0, -s)
    return {
        "L": {"thigh": round(l_th, 1), "shin": round(l_sh, 1), "foot": round(-8.0 * s, 1), "lift": round(0.32 * max(0.0, s), 2)},
        "R": {"thigh": round(r_th, 1), "shin": round(r_sh, 1), "foot": round(8.0 * s, 1), "lift": round(0.32 * max(0.0, -s), 2)},
    }


def _horde_stride_arms(
    style: str,
    arch_idx: int,
    view: str,
    stride_ph: float,
) -> List[Arm]:
    """Counter-swinging weapon and shield arms synced to the march/charge leg stride."""
    w = stride_ph * 2.0 * math.pi
    sw = math.sin(w)
    is_charge = style == "mahisha_vanguard"
    amp = 18.0 if is_charge else 13.0

    if style == "raktabija_clones":
        specs = [
            ("dhal", "gada", -4, -6, 0),
            ("dhal", "khadga", -4, -6, -10),
            (None, "bhala", 0, -6, -8),
        ]
    elif style == "mahisha_vanguard":
        specs = [
            ("dhal", "bhala", -4, -6, -12),
            ("dhal", "khadga", -4, -6, -16),
            ("dhal", "gada", -4, -6, -10),
        ]
    else:
        specs = [
            ("dhal", "bhala", -4, -6, -8),
            ("dhal", "khadga", -4, -6, -12),
            ("dhal", "gada", -4, -6, -6),
        ]
    l_hold, r_hold, l_hdy, r_hdy, r_hang = specs[arch_idx % len(specs)]

    if view == "side":
        # Forward-biased march swing in side profile (L near arm uses negative upper for forward)
        l_up = -(24.0 - amp * sw)
        l_fo = -(54.0 - amp * 0.7 * sw)
        r_up = 30.0 + amp * sw
        r_fo = 62.0 + amp * 0.8 * sw
        return [
            Arm("L", round(l_up, 1), round(l_fo, 1), hand="fist", hold=l_hold, hold_dy=l_hdy),
            Arm("R", round(r_up, 1), round(r_fo, 1), hand="fist", hold=r_hold, hold_dy=r_hdy, hold_angle=round(r_hang + 8.0 * sw, 1)),
        ]
    # 3/4 and front views: compact, collision-free march swing
    l_up = 26.0 - amp * 0.65 * sw
    l_fo = 12.0 + amp * 0.55 * sw
    r_up = 28.0 + amp * 0.75 * sw
    r_fo = 34.0 - amp * 0.65 * sw
    return [
        Arm("L", round(l_up, 1), round(l_fo, 1), hand="fist", hold=l_hold, hold_dy=l_hdy),
        Arm("R", round(r_up, 1), round(r_fo, 1), hand="fist", hold=r_hold, hold_dy=r_hdy, hold_angle=round(r_hang - 10.0 * sw, 1)),
    ]


def _build_horde_masters(
    horde_style: str,
    view: str,
    phase: float,
    uid: str,
) -> Tuple[str, List[str]]:
    """Build 3 canonical archetypes x 3 staggered stride-phase masters (9 total) for genuine marching."""
    style = horde_style if horde_style in HORDE_STYLES else "shumbha_army"
    vw_arg = "three_quarter" if view == "3/4" else view
    all_defs: List[str] = []
    master_ids: List[str] = []

    arch_names = (
        ("raktabija_0", "raktabija_1", "raktabija_2")
        if style == "raktabija_clones"
        else (
            ("soldier_spear", "soldier_sword", "chanda")
            if style == "mahisha_vanguard"
            else ("soldier_spear", "soldier_sword", "munda")
        )
    )

    for arch_idx, name in enumerate(arch_names):
        for p_slot in range(3):
            stride_ph = (phase + p_slot / 3.0) % 1.0
            legs = _horde_stride_legs(style, view, stride_ph)
            arms = _horde_stride_arms(style, arch_idx, view, stride_ph)
            c_sway = round(6.5 * math.sin(stride_ph * 2.0 * math.pi), 1)
            fig_uid = f"{uid}_m{arch_idx}_p{p_slot}"
            if style == "raktabija_clones":
                fig = md.raktabija(
                    fig_uid,
                    em="angry",
                    view=vw_arg,
                    facing=1,
                    arms=arms,
                    legs=legs,
                    cloth_sway=c_sway,
                    halo=False,
                )
            else:
                fig = asu.asura(
                    name,
                    uid=fig_uid,
                    em="angry",
                    view=vw_arg,
                    facing=1,
                    arms=arms,
                    legs=legs,
                    cloth_sway=c_sway,
                    halo=False,
                )
            fig.place(540, 1800, 1.0)
            d_part, b_part = _split_defs_and_body(fig.svg())
            all_defs.append(d_part)
            mid = f"{uid}_hm{arch_idx}_{p_slot}"
            master_ids.append(mid)
            all_defs.append(f'<g id="{mid}">{b_part}</g>')

    return "".join(all_defs), master_ids


def _render_war_banner(
    x: float,
    y: float,
    scale: float,
    phase: float,
    seed_offset: float,
    color_main: str,
    color_trim: str,
    direction: int = 1,
) -> str:
    """Draw a tall crayon-styled Asura war banner (dhvaja) soaring above the ranks."""
    pole_h = 375.0 * scale
    top_y = y - pole_h
    w = 112.0 * scale * direction
    h = 56.0 * scale
    fl1 = math.sin(phase * 2.0 * math.pi + seed_offset) * 10.0 * scale
    fl2 = math.sin(phase * 2.0 * math.pi + seed_offset + 1.4) * 14.0 * scale
    sw = max(1.4, 2.8 * scale)

    p_x0, p_y0 = x, top_y + 18.0 * scale
    p_x1, p_y1 = x + w * 0.55, p_y0 + fl1
    p_x2, p_y2 = x + w, p_y0 + h * 0.14 + fl2
    p_notch_x, p_notch_y = x + w * 0.74, p_y0 + h * 0.50 + fl2 * 0.7
    p_x3, p_y3 = x + w * 0.96, p_y0 + h * 0.88 + fl2
    p_x4, p_y4 = x + w * 0.50, p_y0 + h * 0.92 + fl1
    p_x5, p_y5 = x, p_y0 + h

    return (
        f'<g class="asura-banner">'
        f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{top_y:.1f}" '
        f'stroke="{WOOD_SHAFT}" stroke-width="{max(2.2, 5.2 * scale):.1f}" stroke-linecap="round"/>'
        f'<line x1="{x - 1.0 * scale:.1f}" y1="{y - 8 * scale:.1f}" x2="{x - 1.0 * scale:.1f}" y2="{top_y + 10 * scale:.1f}" '
        f'stroke="{WOOD_HI}" stroke-width="{max(1.0, 1.8 * scale):.1f}" stroke-linecap="round" opacity="0.65"/>'
        f'<polygon points="{x:.1f},{top_y - 18 * scale:.1f} {x - 6.5 * scale:.1f},{top_y + 4 * scale:.1f} '
        f'{x + 6.5 * scale:.1f},{top_y + 4 * scale:.1f}" fill="{BANNER_GOLD}" stroke="{INK_WARM}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{p_x0:.1f} {p_y0:.1f} Q{p_x1:.1f} {p_y1:.1f} {p_x2:.1f} {p_y2:.1f} '
        f'L{p_notch_x:.1f} {p_notch_y:.1f} L{p_x3:.1f} {p_y3:.1f} '
        f'Q{p_x4:.1f} {p_y4:.1f} {p_x5:.1f} {p_y5:.1f} Z" '
        f'fill="{color_main}" stroke="{INK_WARM}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{p_x0 + w * 0.08:.1f} {p_y0 + h * 0.22:.1f} Q{p_x1:.1f} {p_y1 + h * 0.22:.1f} {p_notch_x - w * 0.14:.1f} {p_notch_y - h * 0.14:.1f}" '
        f'fill="none" stroke="{color_trim}" stroke-width="{max(1.5, 3.2 * scale):.1f}" stroke-linecap="round"/>'
        f'<circle cx="{x + w * 0.28:.1f}" cy="{p_y0 + h * 0.52 + fl1 * 0.5:.1f}" r="{6.5 * scale:.1f}" '
        f'fill="{color_trim}" opacity="0.9"/>'
        f"</g>"
    )


def _render_spear_forest(
    width: int,
    height: int,
    horizon_y: float,
    phase: float,
    view: str,
    count: int,
) -> str:
    """Background silhouetted forest of raised spears undulating with the march."""
    g = random.Random(f"spears_{view}_{count}")
    n_spears = min(42, max(10, count + 6))
    parts: List[str] = ['<g class="spear-forest" opacity="0.72">']
    for i in range(n_spears):
        tx = (i + 0.5 + g.uniform(-0.35, 0.35)) / n_spears
        x = width * (0.04 + 0.92 * tx)
        base_y = horizon_y + g.uniform(16.0, 58.0)
        length = g.uniform(100.0, 152.0) * (height / 720.0)
        lean = 12.0 if view == "side" else (7.0 if view == "3/4" else g.uniform(-6.0, 6.0))
        bob = math.sin(phase * 4.0 * math.pi + i * 0.7) * 5.0
        tip_x = x + lean
        tip_y = base_y - length + bob
        parts.append(
            f'<line x1="{x:.1f}" y1="{base_y:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" '
            f'stroke="{INK_UMBER}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<polygon points="{tip_x + lean * 0.12:.1f},{tip_y - 13:.1f} '
            f'{tip_x - 3.6:.1f},{tip_y + 3:.1f} {tip_x + 4.4:.1f},{tip_y + 2:.1f}" '
            f'fill="{STEEL_HI}" stroke="{INK_WARM}" stroke-width="1.2"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _render_dust_band(
    width: int,
    height: int,
    y_center: float,
    phase: float,
    uid: str,
    layer_tag: str,
    opacity: float = 0.40,
    cluster_count: int = 7,
    drift_dir: int = -1,
) -> str:
    """Billowing multi-puff warm-ochre crayon dust clouds (soft overlapping radial gradients)."""
    g = random.Random(f"dust_{layer_tag}_{cluster_count}")
    parts: List[str] = [f'<g class="dust-{layer_tag}" opacity="{opacity:.2f}">']
    for i in range(cluster_count):
        base_x = (i / max(1, cluster_count)) * (width + 240.0) - 120.0
        drift = ((phase * 150.0 * drift_dir + base_x) % (width + 260.0)) - 130.0
        cy = y_center + g.uniform(-14.0, 14.0) + math.sin(phase * 2.0 * math.pi + i * 1.1) * 4.5
        sc_x = (width / 1280.0) * g.uniform(0.85, 1.25)
        sc_y = (height / 720.0) * g.uniform(0.85, 1.20)
        # 4 overlapping soft billows per dust cloud
        puffs = [
            (-52.0 * sc_x, 8.0 * sc_y, 76.0 * sc_x, 34.0 * sc_y),
            (0.0, -8.0 * sc_y, 98.0 * sc_x, 44.0 * sc_y),
            (58.0 * sc_x, 6.0 * sc_y, 82.0 * sc_x, 36.0 * sc_y),
            (18.0 * sc_x, 14.0 * sc_y, 112.0 * sc_x, 30.0 * sc_y),
        ]
        for dx, dy, rx, ry in puffs:
            parts.append(
                f'<ellipse cx="{drift + dx:.1f}" cy="{cy + dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="url(#{uid}_dust_rad)"/>'
            )
        # Delicate warm crayon swirl accent line
        parts.append(
            f'<path d="M{drift - 64 * sc_x:.1f} {cy + 4 * sc_y:.1f} '
            f'Q{drift - 12 * sc_x:.1f} {cy - 26 * sc_y:.1f} {drift + 42 * sc_x:.1f} {cy - 8 * sc_y:.1f} '
            f'T{drift + 86 * sc_x:.1f} {cy + 10 * sc_y:.1f}" '
            f'fill="none" stroke="{DUST_LIGHT}" stroke-width="2.0" opacity="0.45" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def asura_horde_march_frame(
    count: int = 12,
    phase: float = 0.5,
    view: str = "side",
    horde_style: str = "shumbha_army",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BASE,
    uid: Optional[str] = None,
) -> str:
    """Render a depth-layered animated Asura demon horde frame across `front`, `3/4`, or `side` view.

    Parameters:
      count: Number of warriors/clones in the formation (clamped 1..200).
      phase: Normalized animation phase in [0.0, 1.0] driving march cadence, banner flutter, dust drift,
             and (for `raktabija_clones`) blood-drop fall & clone emergence.
      view: Camera angle (`"side"`, `"3/4"`, or `"front"`).
      horde_style: `"shumbha_army"` | `"raktabija_clones"` | `"mahisha_vanguard"`.
      width, height: Output SVG pixel dimensions.
      bg: Warm parchment base tint (pure black/white automatically sanitized).
      uid: Optional unique SVG ID prefix.
    """
    n = _safe_int(count, 12, lo=1, hi=200)
    ph = _safe_phase(phase, 0.5)
    vw = _normalize_view(view, default="side")
    style = horde_style if isinstance(horde_style, str) and horde_style in HORDE_STYLES else "shumbha_army"
    w = _safe_int(width, 1280, lo=320, hi=3840)
    h = _safe_int(height, 720, lo=240, hi=2160)
    bg_hex = _sanitize_bg(bg, PARCHMENT_BASE)
    u = _make_uid(uid, "horde")

    horizon_y = h * 0.48
    masters_defs, master_ids = _build_horde_masters(style, vw, ph, u)

    sky_grad = (
        f'<linearGradient id="{u}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{DUSK_TOP}"/>'
        f'<stop offset="52%" stop-color="{DUSK_MID}"/>'
        f'<stop offset="100%" stop-color="{DUSK_LOW}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_ground" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{GROUND_FAR}"/>'
        f'<stop offset="100%" stop-color="{GROUND_NEAR}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_haze" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{bg_hex}" stop-opacity="0.0"/>'
        f'<stop offset="50%" stop-color="{DUST_OCHRE}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{DUST_LIGHT}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u}_dust_rad" cx="50%" cy="48%" r="52%">'
        f'<stop offset="0%" stop-color="{DUST_LIGHT}" stop-opacity="0.72"/>'
        f'<stop offset="55%" stop-color="{DUST_OCHRE}" stop-opacity="0.46"/>'
        f'<stop offset="100%" stop-color="{DUST_DEEP}" stop-opacity="0.0"/>'
        f"</radialGradient>"
    )

    sun_cx = w * (0.76 if vw == "side" else (0.72 if vw == "3/4" else 0.50))
    sun_cy = h * 0.22
    sun_r = h * 0.115
    backdrop = (
        f'<rect width="{w}" height="{h}" fill="{bg_hex}"/>'
        f'<rect width="{w}" height="{horizon_y + 24:.1f}" fill="url(#{u}_sky)"/>'
        f'<circle cx="{sun_cx:.1f}" cy="{sun_cy:.1f}" r="{sun_r * 1.45:.1f}" fill="{DUSK_LOW}" opacity="0.28"/>'
        f'<circle cx="{sun_cx:.1f}" cy="{sun_cy:.1f}" r="{sun_r:.1f}" fill="{SUN_WARM}" opacity="0.62"/>'
        f'<path d="M0 {horizon_y + 6:.1f} Q{w * 0.18:.1f} {horizon_y - h * 0.12:.1f} {w * 0.36:.1f} {horizon_y - h * 0.03:.1f} '
        f'T{w * 0.72:.1f} {horizon_y - h * 0.06:.1f} T{w} {horizon_y + 4:.1f} L{w} {horizon_y + 30:.1f} L0 {horizon_y + 30:.1f} Z" '
        f'fill="{RIDGE_FAR}" opacity="0.72"/>'
        f'<path d="M0 {horizon_y + 14:.1f} Q{w * 0.25:.1f} {horizon_y - h * 0.05:.1f} {w * 0.52:.1f} {horizon_y + 2:.1f} '
        f'T{w} {horizon_y - h * 0.04:.1f} L{w} {horizon_y + 36:.1f} L0 {horizon_y + 36:.1f} Z" '
        f'fill="{RIDGE_MID}" opacity="0.82"/>'
        f'<rect y="{horizon_y:.1f}" width="{w}" height="{h - horizon_y:.1f}" fill="url(#{u}_ground)"/>'
        f'<rect y="{horizon_y - h * 0.06:.1f}" width="{w}" height="{h * 0.22:.1f}" fill="url(#{u}_haze)"/>'
    )

    g = random.Random(f"layout_{style}_{vw}_{n}")
    rows = 1 if n <= 3 else (2 if n <= 8 else (3 if n <= 18 else (5 if n <= 50 else 9)))
    per_row = max(1, n // rows)
    extra = n - per_row * rows

    soldiers: List[Dict[str, Any]] = []
    for r in range(rows):
        t_depth = 0.55 if rows == 1 else (r / max(1, rows - 1))
        if vw in ("front", "3/4"):
            row_y = h * (0.60 + 0.35 * t_depth)
            base_sc = (0.120 + 0.130 * t_depth) * (h / 720.0)
        else:
            row_y = h * (0.62 + 0.32 * t_depth)
            base_sc = (0.138 + 0.145 * t_depth) * (h / 720.0)
        if n <= 4:
            base_sc *= 1.22
        elif n > 40:
            base_sc *= 0.72
        row_n = per_row + (1 if r < extra else 0)
        for i in range(row_n):
            if vw in ("front", "3/4"):
                # Brick-staggered rank spacing with tight jitter to prevent shield/spear/head collisions
                brick_shift = (0.28 / max(1, row_n)) * (1 if r % 2 == 1 else -1) if rows > 1 else 0.0
                u_x = (i + 0.5 + g.uniform(-0.08, 0.08)) / max(1, row_n) + brick_shift
                u_x = max(0.04, min(0.96, u_x))
            else:
                u_x = (i + 0.5 + g.uniform(-0.14, 0.14)) / max(1, row_n)
            if vw == "side":
                x = w * (0.07 + 0.84 * u_x) + (ph - 0.5) * 44.0 * (0.55 + 0.75 * t_depth)
                fl = 1
            elif vw == "3/4":
                x = w * (0.06 + 0.88 * u_x) + (0.5 - t_depth) * w * 0.04 + (ph - 0.5) * 26.0 * (0.5 + t_depth)
                fl = 1
            else:
                x = w * (0.06 + 0.88 * u_x)
                fl = -1 if g.random() < 0.42 else 1
            arch_idx = g.randrange(3)
            p_slot = (i + r) % 3
            soldiers.append(
                dict(
                    x=x,
                    y=row_y + g.uniform(-5.5, 5.5),
                    sc=base_sc * g.uniform(0.95, 1.05),
                    k=arch_idx * 3 + p_slot,
                    fl=fl,
                    ph_off=(p_slot / 3.0) * 2.0 * math.pi + g.uniform(-0.2, 0.2),
                    t0=g.uniform(0.0, 0.42),
                    depth=t_depth,
                )
            )

    soldiers.sort(key=lambda p: p["y"])

    n_banners = min(6, max(2, n // 4 + 1))
    banners_back: List[str] = []
    banners_mid: List[str] = []
    for b_i in range(n_banners):
        bx = w * (0.14 + 0.72 * (b_i + 0.5) / n_banners) + (ph - 0.5) * (24.0 if vw != "front" else 0.0)
        is_mid = b_i % 2 == 1
        by = h * (0.76 if is_mid else 0.65)
        bsc = (0.86 if is_mid else 0.66) * (h / 720.0)
        b_col = BANNER_CRIMSON if b_i % 2 == 0 else BANNER_SAFFRON
        b_dir = -1 if vw == "side" else (1 if b_i % 2 == 0 else -1)
        b_svg = _render_war_banner(bx, by, bsc, ph, b_i * 1.15, b_col, BANNER_GOLD, direction=b_dir)
        if is_mid:
            banners_mid.append(b_svg)
        else:
            banners_back.append(b_svg)

    split_idx = len(soldiers) // 2
    back_rank_svg: List[str] = []
    front_rank_svg: List[str] = []

    for idx, p in enumerate(soldiers):
        x, y, s = p["x"], p["y"], p["sc"]
        depth = p["depth"]
        fog = max(0.0, 1.0 - depth)
        stride_wave = math.sin(ph * 4.0 * math.pi + p["ph_off"])
        stride_bob = -abs(stride_wave) * 14.0 * s * 2.2
        lean_base = 4.2 if vw == "side" else (2.4 if vw == "3/4" else 0.0)
        rot = lean_base + math.sin(ph * 2.0 * math.pi + p["ph_off"]) * 2.4

        elem_parts: List[str] = []
        if style == "raktabija_clones":
            age = ph - p["t0"]
            if age < 0.0:
                drop_prog = max(0.0, 1.0 + age / 0.25)
                dy = -(1.0 - drop_prog) * h * 0.34 * max(0.45, depth)
                dr = max(4.0, 18.0 * s * 2.6)
                elem_parts.append(
                    f'<g transform="translate({x:.1f} {y + dy:.1f})">'
                    f'<path d="M0 {-dr * 1.7:.1f} Q{dr * 0.72:.1f} {-dr * 0.45:.1f} 0 0 '
                    f'Q{-dr * 0.72:.1f} {-dr * 0.45:.1f} 0 {-dr * 1.7:.1f} Z" '
                    f'fill="{CRIMSON_WARM}" stroke="{CRIMSON_RIM}" stroke-width="1.8"/>'
                    f"</g>"
                )
            else:
                sp = min(1.0, age / 0.26)
                ease = 1.0 - (1.0 - sp) ** 3 + (math.sin(sp * math.pi) * 0.07 if sp < 1.0 else 0.0)
                if age < 0.38:
                    ring_r = (26.0 + 70.0 * min(1.0, age / 0.24)) * s * 3.0
                    ring_op = max(0.0, 0.68 * (1.0 - age / 0.38))
                    elem_parts.append(
                        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{ring_r:.1f}" ry="{ring_r * 0.24:.1f}" '
                        f'fill="{CRIMSON_DEEP}" stroke="{CRIMSON_WARM}" stroke-width="1.6" opacity="{ring_op:.2f}"/>'
                    )
                shadow_rx = 72.0 * s * max(0.3, ease)
                elem_parts.append(
                    f'<ellipse cx="{x:.1f}" cy="{y + 2:.1f}" rx="{shadow_rx:.1f}" ry="{shadow_rx * 0.22:.1f}" '
                    f'fill="{INK_UMBER}" opacity="{0.36 * min(1.0, sp * 1.5):.2f}"/>'
                )
                op = (1.0 - 0.24 * fog) * min(1.0, sp * 2.2)
                elem_parts.append(
                    f'<g transform="translate({x:.1f} {y + stride_bob:.1f}) rotate({rot:.1f}) '
                    f'scale({s * p["fl"]:.4f} {s * max(0.05, ease):.4f}) translate(-540 -2915)" opacity="{op:.2f}">'
                    f'<use href="#{master_ids[p["k"]]}" xlink:href="#{master_ids[p["k"]]}"/>'
                    f"</g>"
                )
        else:
            shadow_rx = 76.0 * s
            elem_parts.append(
                f'<ellipse cx="{x:.1f}" cy="{y + 3:.1f}" rx="{shadow_rx:.1f}" ry="{shadow_rx * 0.24:.1f}" '
                f'fill="{INK_UMBER}" opacity="0.38"/>'
            )
            if abs(stride_wave) > 0.62:
                dust_x = x - 18.0 * s * (1 if vw != "front" else 0)
                dust_r = (30.0 + 20.0 * abs(stride_wave)) * s * 2.4
                elem_parts.append(
                    f'<ellipse cx="{dust_x:.1f}" cy="{y + 2:.1f}" rx="{dust_r:.1f}" ry="{dust_r * 0.44:.1f}" '
                    f'fill="url(#{u}_dust_rad)" opacity="0.72"/>'
                )
            op = 1.0 - 0.24 * fog
            elem_parts.append(
                f'<g transform="translate({x:.1f} {y + stride_bob:.1f}) rotate({rot:.1f}) '
                f'scale({s * p["fl"]:.4f} {s:.4f}) translate(-540 -2915)" opacity="{op:.2f}">'
                f'<use href="#{master_ids[p["k"]]}" xlink:href="#{master_ids[p["k"]]}"/>'
                f"</g>"
            )

        if idx < split_idx:
            back_rank_svg.append("".join(elem_parts))
        else:
            front_rank_svg.append("".join(elem_parts))

    spear_forest = _render_spear_forest(w, h, horizon_y, ph, vw, n)
    dust_back = _render_dust_band(w, h, h * 0.67, ph, u, f"{u}_bk", opacity=0.45, cluster_count=6, drift_dir=-1)
    dust_mid = _render_dust_band(w, h, h * 0.81, ph * 1.15, u, f"{u}_md", opacity=0.52, cluster_count=7, drift_dir=-1)
    dust_fore = _render_dust_band(w, h, h * 0.95, ph * 1.35, u, f"{u}_fg", opacity=0.62, cluster_count=7, drift_dir=-1)
    grain = _crayon_grain_overlay(w, h, u, opacity=0.09)

    crayon_defs = "" if 'id="crayon"' in masters_defs else ch.DEFS
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<defs>{crayon_defs}{sky_grad}{masters_defs}</defs>"
        f"{backdrop}"
        f"{spear_forest}"
        f"{''.join(banners_back)}"
        f"{dust_back}"
        f"{''.join(back_rank_svg)}"
        f"{''.join(banners_mid)}"
        f"{dust_mid}"
        f"{''.join(front_rank_svg)}"
        f"{dust_fore}"
        f"{grain}"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# PART 2: Goddess Multi-Arm Radiance & Selective Arm Integration Builder
# ---------------------------------------------------------------------------
def _fan_oscillating_arms(
    spec_arms: Sequence[Tuple[Any, ...]],
    phase: float,
    amp_u: float = 11.0,
    amp_f: float = 9.0,
) -> List[Tuple[Any, ...]]:
    """Upgraded from `demo_goddess_arms.py`: smooth lotus-fan phase-staggered oscillation."""
    out: List[Tuple[Any, ...]] = []
    w = 2.0 * math.pi * phase
    for i, entry in enumerate(spec_arms):
        hold, u_ang, f_ang, dy = entry[:4]
        hand = entry[4] if len(entry) > 4 else ("fist" if hold else "open")
        kw = dict(entry[5]) if len(entry) > 5 and isinstance(entry[5], dict) else {}
        stagger = i * 0.85
        out.append(
            (
                hold,
                u_ang + amp_u * math.sin(w + stagger),
                f_ang + amp_f * math.sin(w + stagger + 0.85),
                dy,
                hand,
                kw,
            )
        )
    return out


def _render_divine_mandala(
    cx: float,
    cy: float,
    radius: float,
    phase: float,
    uid: str,
    intensity: float = 1.0,
) -> str:
    """Warm-gold prabhamandala halo + rotating sun rays + floating lotus petals."""
    rot_outer = phase * 36.0
    rot_inner = -phase * 24.0
    pulse = 1.0 + 0.04 * math.sin(phase * 2.0 * math.pi)
    r = radius * pulse

    rays: List[str] = []
    n_rays = 16
    for i in range(n_rays):
        ang = math.radians(i * (360.0 / n_rays) + rot_outer)
        r_in = r * 0.54
        r_out = r * (1.28 if i % 2 == 0 else 1.06)
        x1, y1 = cx + math.cos(ang - 0.06) * r_in, cy + math.sin(ang - 0.06) * r_in
        x2, y2 = cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out
        x3, y3 = cx + math.cos(ang + 0.06) * r_in, cy + math.sin(ang + 0.06) * r_in
        col = GOLD_CORE if i % 2 == 0 else SAFFRON_GLOW
        rays.append(
            f'<polygon points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {x3:.1f},{y3:.1f}" '
            f'fill="{col}" opacity="{0.36 * intensity:.2f}"/>'
        )

    petals: List[str] = []
    n_petals = 12
    for i in range(n_petals):
        ang = math.radians(i * (360.0 / n_petals) + rot_inner)
        px = cx + math.cos(ang) * (r * 0.80)
        py = cy + math.sin(ang) * (r * 0.80)
        deg = math.degrees(ang) + 90.0
        petals.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * 0.085:.1f}" ry="{r * 0.19:.1f}" '
            f'transform="rotate({deg:.1f} {px:.1f} {py:.1f})" '
            f'fill="{AURA_AMBER}" stroke="{GOLD_DEEP}" stroke-width="1.6" opacity="{0.52 * intensity:.2f}"/>'
        )

    g = random.Random(f"petals_{uid}")
    floating: List[str] = []
    for i in range(14):
        ang = g.uniform(0.0, 2.0 * math.pi) + phase * 0.45
        dist = r * g.uniform(0.75, 1.55)
        fx = cx + math.cos(ang) * dist
        fy = cy + math.sin(ang) * dist * 0.72 + math.sin(phase * 2.0 * math.pi + i) * 9.0
        if i % 3 == 0:
            floating.append(
                f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="8.5" ry="4.2" '
                f'transform="rotate({(i * 37 + phase * 90) % 360:.1f} {fx:.1f} {fy:.1f})" '
                f'fill="{LOTUS_ROSE}" stroke="{INK_PLUM}" stroke-width="1.1" opacity="0.78"/>'
            )
        else:
            mr = g.uniform(2.5, 5.2)
            floating.append(
                f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{mr:.1f}" fill="{GOLD_CORE}" opacity="0.82"/>'
            )

    return (
        f'<g class="divine-mandala">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.18:.1f}" fill="url(#{uid}_aura_rad)" opacity="{0.85 * intensity:.2f}"/>'
        f"{''.join(rays)}"
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.92:.1f}" fill="none" stroke="{GOLD_DEEP}" stroke-width="2.4" stroke-dasharray="10 7" opacity="{0.65 * intensity:.2f}"/>'
        f"{''.join(petals)}"
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.62:.1f}" fill="{AURA_CREAM}" stroke="{GOLD_WARM}" stroke-width="2.6" opacity="{0.58 * intensity:.2f}"/>'
        f"{''.join(floating)}"
        f"</g>"
    )


def _render_weapon_smear_arcs(cx: float, cy: float, radius: float, phase: float) -> str:
    """Warm golden-saffron weapon flourish motion arcs for `combat_flourish` mode."""
    parts: List[str] = ['<g class="weapon-smears" opacity="0.62">']
    for i, side in enumerate((-1, 1, -1, 1)):
        ang_base = (-55 + i * 28) * side + math.sin(phase * 2.0 * math.pi + i) * 18.0
        r = radius * (0.86 + 0.16 * (i % 2))
        a1 = math.radians(ang_base - 24.0)
        a2 = math.radians(ang_base + 28.0)
        x1, y1 = cx + math.cos(a1) * r, cy + math.sin(a1) * r
        x2, y2 = cx + math.cos(a2) * r, cy + math.sin(a2) * r
        col = GOLD_CORE if i % 2 == 0 else SAFFRON_GLOW
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f} A{r:.1f} {r:.1f} 0 0 1 {x2:.1f} {y2:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{8.5 - i * 1.2:.1f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _arms_from_spec(spec_arms: Sequence[Tuple[Any, ...]]) -> List[Arm]:
    """Convert tuple arm specs into concrete `crayon_human.Arm` objects."""
    out: List[Arm] = []
    for i, a in enumerate(spec_arms):
        hold = a[0]
        u_ang = float(a[1])
        f_ang = float(a[2])
        dy = float(a[3]) if len(a) > 3 else 0.0
        hand = a[4] if len(a) > 4 else ("fist" if hold else "open")
        kw = dict(a[5]) if len(a) > 5 and isinstance(a[5], dict) else {}
        side = "L" if i % 2 == 0 else "R"
        out.append(Arm(side, u_ang, f_ang, hand=hand, hold=hold, dy=dy, **kw))
    return out


def _apply_side_forward_fan(
    arms_objs: Sequence[Arm],
    phase: float,
    amp_u: float = 9.0,
    amp_f: float = 8.0,
) -> List[Arm]:
    """Remap multi-arms in `side` view to an asymmetric forward-biased fan (zero arms out of spine)."""
    n = len(arms_objs)
    if n == 0:
        return []
    w = 2.0 * math.pi * phase
    # Forward-biased angular fan from low-front (+12 deg) up to high celestial overhead (+158 deg)
    # Never negative beyond -4 deg so zero arms ever sprout backward out of the spine!
    if n == 2:
        base_u = [24.0, 72.0]
        base_f = [54.0, 104.0]
    elif n == 3:
        base_u = [20.0, 66.0, 110.0]
        base_f = [48.0, 96.0, 132.0]
    elif n == 4:
        base_u = [18.0, 52.0, 88.0, 122.0]
        base_f = [46.0, 82.0, 114.0, 140.0]
    else:
        # Fan cleanly forward from low-front (+14 deg) to high-front (+126 deg), keeping face profile 100% clear
        lo_u, hi_u = 14.0, 126.0
        base_u = [lo_u + (hi_u - lo_u) * (i / max(1, n - 1)) for i in range(n)]
        base_f = [min(144.0, u + 22.0 + (4.0 if i % 2 == 0 else 8.0)) for i, u in enumerate(base_u)]

    out: List[Arm] = []
    for i, a in enumerate(arms_objs):
        stagger = i * 0.72
        u_pos = max(6.0, min(132.0, base_u[i] + amp_u * math.sin(w + stagger)))
        f_pos = max(u_pos + 12.0, min(148.0, base_f[i] + amp_f * math.sin(w + stagger + 0.8)))
        # Alternate near-side foreground ("L", sd=-1) and far-side background ("R", sd=+1)
        is_far = (i % 2 == 1)
        side = "R" if is_far else "L"
        # In crayon_human._arms_side (fd=1): u_ang = sd * upper -> R uses +u_pos, L uses -u_pos
        if side == "R":
            u_enc, f_enc = u_pos, f_pos
        else:
            u_enc, f_enc = -u_pos, -f_pos
        dy_shift = -4.0 * (i // 2)
        h_ang = a.hold_angle
        if a.hold in ("trishula_d", "trishula", "bhala"):
            h_ang = -24.0 if not is_far else -14.0
        elif a.hold in ("khadga", "sword"):
            h_ang = 18.0
        elif a.hold in ("dhanush_bare", "dhanush"):
            h_ang = -6.0
        out.append(
            Arm(
                side,
                round(u_enc, 1),
                round(f_enc, 1),
                ul=a.ul,
                fl=a.fl,
                hand=a.hand,
                hold=a.hold,
                hold_angle=h_ang,
                dy=round(dy_shift, 1),
                hold_dy=a.hold_dy,
                hold_dx=a.hold_dx,
                back=is_far,
            )
        )
    return out


def _render_mode_accent_fx(
    cx: float,
    cy: float,
    radius: float,
    phase: float,
    arms_mode: str,
    uid: str,
) -> str:
    """Distinct visual FX signatures per `arms_mode` (surge rings, selective focus reticle, flourish arcs)."""
    w = 2.0 * math.pi * phase
    if arms_mode == "combat_flourish":
        smears = _render_weapon_smear_arcs(cx, cy, radius * 0.96, phase)
        # Add warm vermilion-gold speed burst streaks for unmistakable combat energy
        sparks: List[str] = ['<g class="flourish-sparks" opacity="0.72">']
        for i in range(10):
            ang = math.radians(i * 36.0 + phase * 48.0)
            r0 = radius * (0.94 + 0.08 * (i % 2))
            r1 = radius * (1.22 + 0.10 * (i % 3))
            x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
            x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
            col = CRIMSON_WARM if i % 2 == 0 else GOLD_WARM
            sparks.append(
                f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                f'stroke="{col}" stroke-width="{3.8 - (i % 2):.1f}" stroke-linecap="round"/>'
            )
        sparks.append("</g>")
        return smears + "".join(sparks)

    if arms_mode == "manifest_surge":
        # Expanding concentric golden manifestation surge ripples radiating from shoulders
        rings: List[str] = ['<g class="manifest-surge-rings">']
        for k in range(3):
            u = (phase + k * 0.33) % 1.0
            rr = radius * (0.45 + 0.95 * u)
            op = max(0.08, 0.72 * (1.0 - u))
            col = GOLD_CORE if k % 2 == 0 else SAFFRON_GLOW
            rings.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" '
                f'stroke="{col}" stroke-width="{5.2 * (1.0 - 0.5 * u):.1f}" '
                f'stroke-dasharray="18 10" opacity="{op:.2f}"/>'
            )
        rings.append("</g>")
        return "".join(rings)

    if arms_mode == "selective_focus":
        # Crisp focused aura ring highlighting active combat silhouette
        pulse = 1.0 + 0.03 * math.sin(w)
        r_foc = radius * 0.76 * pulse
        return (
            f'<g class="selective-focus-ring">'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_foc:.1f}" fill="none" '
            f'stroke="{CRIMSON_WARM}" stroke-width="3.2" stroke-dasharray="14 8" opacity="0.62"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_foc * 0.84:.1f}" fill="none" '
            f'stroke="{GOLD_WARM}" stroke-width="2.0" opacity="0.55"/>'
            f"</g>"
        )
    return ""


def _build_single_devi(
    canon: str,
    phase: float,
    view: str,
    arms_mode: str,
    uid: str,
) -> Tuple[Any, str]:
    """Build a canonical multi-armed Devi figure with pre-build `selective_arm_control` & side-view fan."""
    w = 2.0 * math.pi * phase
    sway_j = 3.2 * math.sin(w)
    sway_p = 2.4 * math.sin(w + 1.0)
    sway_n = 1.6 * math.sin(w + 0.5)
    c = canon.lower().strip()
    vw_arg = "three_quarter" if view == "3/4" else view
    extra_fx = ""

    # 1. Resolve canonical base arms list BEFORE constructing Figure so arm edits actually render!
    if c == "kali":
        base_spec: List[Tuple[Any, ...]] = [
            ("khadga", 24, 14, 0),
            ("kapala", 30, 95, 0, "open", {"hold_dx": 40, "hold_dy": -10}),
            ("rakshasa_head", 62, 165, -12),
            (None, 62, 165, -12),
        ]
    elif c in ("durga", "chandika"):
        base_spec = list(sh.ARMS8)
    elif c == "vaishnavi":
        base_spec = list(sh.ARMS4("gada", "shankha_d", "chakra_d", "padma_d"))
    elif c in sh.SPECS and sh.SPECS[c].get("arms"):
        base_spec = list(sh.SPECS[c]["arms"])
    else:
        base_spec = list(sh.ARMS8)

    amp_u = 22.0 if arms_mode == "combat_flourish" else 11.0
    amp_f = 18.0 if arms_mode == "combat_flourish" else 9.0
    osc_spec = _fan_oscillating_arms(base_spec, phase, amp_u=amp_u, amp_f=amp_f)
    arms_objs = _arms_from_spec(osc_spec)

    # 2. Apply distinct per-mode choreography BEFORE building Figure
    if arms_mode == "combat_flourish":
        # Sweeping asymmetric martial combat flourish angles
        flourish_arms: List[Arm] = []
        for i, a in enumerate(arms_objs):
            sign = 1.0 if i % 2 == 0 else -1.0
            sweep = 26.0 * math.sin(w + i * 0.9) + 14.0 * sign
            flourish_arms.append(
                Arm(
                    "L" if a.sd < 0 else "R",
                    round(a.upper + sweep, 1),
                    round(a.fore + sweep * 0.85 + 16.0, 1),
                    ul=a.ul,
                    fl=a.fl,
                    hand=a.hand,
                    hold=a.hold,
                    hold_angle=round(a.hold_angle + 18.0 * sign * math.cos(w + i), 1),
                    dy=a.dy,
                    hold_dy=a.hold_dy,
                    hold_dx=a.hold_dx,
                    back=a.back,
                )
            )
        arms_objs = flourish_arms
    elif arms_mode == "manifest_surge":
        # Smooth 2->N divine arm emergence: base 2 full arms + extra arms emerging at reduced length!
        n_total = max(4, len(arms_objs))
        manifest_t = max(0.22, min(0.92, 0.25 + 0.65 * phase))
        base2 = arms_objs[:2]
        weapons_map = [a.hold for a in arms_objs]
        manifested = sac.manifest_extra_arms(
            list(base2),
            target_arm_count=n_total,
            manifest_t=manifest_t,
            weapons=weapons_map,
            shimmer=True,
            view=vw_arg,
            facing=1,
            uid=f"{uid}_man",
        )
        # Clearly scale emerging extra arms' limb lengths by manifest_t so emergence reads unmistakably
        scaled_arms: List[Arm] = []
        for idx_a, a in enumerate(manifested):
            if idx_a < 2:
                scaled_arms.append(a)
            else:
                k_grow = max(0.42, min(0.88, manifest_t * (0.96 - 0.08 * ((idx_a - 2) // 2))))
                scaled_arms.append(
                    Arm(
                        "L" if a.sd < 0 else "R",
                        a.upper,
                        a.fore,
                        ul=round(a.ul * k_grow, 1),
                        fl=round(a.fl * k_grow, 1),
                        hand=a.hand,
                        hold=a.hold,
                        hold_angle=a.hold_angle,
                        dy=a.dy,
                        hold_dy=a.hold_dy,
                        hold_dx=a.hold_dx,
                        back=True,
                    )
                )
        arms_objs = scaled_arms
        extra_fx = sac.arm_retraction_shimmer_svg(
            sw=145.0,
            retract_t=manifest_t,
            view=vw_arg,
            facing=1,
            retracted_count=max(2, n_total - 2),
            scale=1.15,
            uid=f"{uid}_shim",
            mode="manifest",
        )
    elif arms_mode == "selective_focus":
        # Retract surplus arms into golden shoulder portals; keep ONLY 3 active combat arms extended!
        n_arms = len(arms_objs)
        # Prefer primary combat weapons (trishula/khadga/chakra) if 8-arm canon
        if n_arms >= 6:
            active_indices = {2, 3, 4}
            directives: Dict[int, Dict[str, Any]] = {
                2: {"state": "guard", "phase_offset": 0.0},
                3: {"state": "strike", "phase_offset": 0.18},
                4: {"state": "parry", "phase_offset": 0.32},
            }
            for i in range(n_arms):
                if i not in active_indices:
                    directives[i] = {"state": "retracted", "retract_t": 0.88}
        else:
            directives = {
                0: {"state": "guard", "phase_offset": 0.0},
                1: {"state": "strike", "phase_offset": 0.18},
            }
            for i in range(2, n_arms):
                directives[i] = {"state": "retracted", "retract_t": 0.88}

        res = sac.apply_per_arm_directives(
            list(arms_objs),
            directives=directives,
            phase=phase,
            view=vw_arg,
            facing=1,
            include_fx=True,
            shimmer=True,
            uid=f"{uid}_dir",
        )
        arms_objs = list(res.get("arms") or arms_objs[:2])
        extra_fx = sac.arm_retraction_shimmer_svg(
            sw=145.0,
            retract_t=0.72,
            view=vw_arg,
            facing=1,
            retracted_count=max(2, n_arms - len(arms_objs)),
            scale=1.10,
            uid=f"{uid}_fshim",
            mode="retract",
        )

    # 3. Enforce asymmetric forward-biased arm fan in `side` view (zero arms sprouting out of spine!)
    if view == "side":
        arms_objs = _apply_side_forward_fan(arms_objs, phase, amp_u=amp_u * 0.55, amp_f=amp_f * 0.55)

    # 4. Build the canonical Devi figure with the finalized `arms_objs`
    em_mode = (
        "angry"
        if arms_mode == "combat_flourish"
        else ("determined" if arms_mode in ("manifest_surge", "selective_focus") else "calm")
    )
    if c == "kali":
        fig = md.kali(uid, em="angry", view=vw_arg, facing=1, arms=arms_objs, jewel_sway=sway_j)
    else:
        key = c if c in sh.SPECS else "durga"
        spec = dict(sh.SPECS[key])
        spec["aura"] = sh.AURAS.get(key)
        # If selective_focus reduced arms to 2, clear spec["arms"] so _merge_pose_arms does not re-expand to 8
        if len(arms_objs) == 2:
            spec["arms"] = []
        fig = sh.devi_base(
            uid,
            spec,
            em=em_mode,
            view=vw_arg,
            facing=1,
            arms=arms_objs,
            jewel_sway=sway_j,
            pallu_sway=sway_p,
            neck_sway=sway_n,
        )

    return fig, extra_fx


def goddess_multi_arm_display_frame(
    canon: str = "durga",
    phase: float = 0.5,
    view: str = "front",
    arms_mode: str = "full_radiance",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BASE,
    uid: Optional[str] = None,
) -> str:
    """Render an iconic multi-armed Devi weapon-fan radiance frame across `front`, `3/4`, or `side` view.

    Integrates cleanly with Kit v41 `selective_arm_control` when `arms_mode` is
    `"manifest_surge"` (dynamic 2->8 arm shoulder manifestation) or `"selective_focus"`
    (per-arm strike/guard/parry/retract directives).

    Parameters:
      canon: `"durga"`, `"chandika"`, `"kali"`, `"vaishnavi"`, `"chamunda"`, `"lakshmi"`,
             `"saraswati"`, `"parvati"`, or `"shakti_trio"` (upgraded `demo_goddess_arms.py` trio).
      phase: Normalized animation phase in [0.0, 1.0].
      view: Camera angle (`"front"`, `"3/4"`, or `"side"`).
      arms_mode: `"full_radiance"` | `"manifest_surge"` | `"selective_focus"` | `"combat_flourish"`.
      width, height: Output SVG pixel dimensions.
      bg: Warm parchment base tint (pure black/white automatically sanitized).
      uid: Optional unique SVG ID prefix.
    """
    ph = _safe_phase(phase, 0.5)
    vw = _normalize_view(view, default="front")
    mode = arms_mode if isinstance(arms_mode, str) and arms_mode in ARMS_MODES else "full_radiance"
    cn = canon.strip().lower() if isinstance(canon, str) and canon.strip() else "durga"
    if cn not in GODDESS_CANONS and cn not in sh.SPECS:
        cn = "durga"
    w = _safe_int(width, 1280, lo=320, hi=3840)
    h = _safe_int(height, 720, lo=240, hi=2160)
    bg_hex = _sanitize_bg(bg, PARCHMENT_BASE)
    u = _make_uid(uid, "devi")

    cx = w * 0.50
    cy = h * 0.44
    floor_y = h * 0.89

    defs_list: List[str] = [
        f'<radialGradient id="{u}_bg_rad" cx="50%" cy="44%" r="68%">'
        f'<stop offset="0%" stop-color="{PARCHMENT_IVORY}"/>'
        f'<stop offset="62%" stop-color="{bg_hex}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_AGED}"/>'
        f"</radialGradient>",
        f'<radialGradient id="{u}_aura_rad" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{GOLD_CORE}" stop-opacity="0.72"/>'
        f'<stop offset="52%" stop-color="{SAFFRON_GLOW}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{bg_hex}" stop-opacity="0.0"/>'
        f"</radialGradient>",
    ]

    backdrop = (
        f'<rect width="{w}" height="{h}" fill="url(#{u}_bg_rad)"/>'
        f'<ellipse cx="{cx:.1f}" cy="{floor_y:.1f}" rx="{w * 0.44:.1f}" ry="{h * 0.055:.1f}" '
        f'fill="{SANDSTONE}" opacity="0.52"/>'
        f'<ellipse cx="{cx:.1f}" cy="{floor_y - 4:.1f}" rx="{w * 0.28:.1f}" ry="{h * 0.032:.1f}" '
        f'fill="{PEDESTAL_STONE}" stroke="{PEDESTAL_SHADE}" stroke-width="2.2" opacity="0.75"/>'
    )

    mandala_r = min(w, h) * (0.34 if cn != "shakti_trio" else 0.40)
    mandala_intensity = (
        0.52
        if mode == "selective_focus"
        else (0.68 + 0.30 * ph if mode == "manifest_surge" else (0.92 if mode == "combat_flourish" else 1.0))
    )
    mandala_svg = _render_divine_mandala(cx, cy, mandala_r, ph, u, intensity=mandala_intensity)
    mode_fx_svg = _render_mode_accent_fx(cx, cy, mandala_r, ph, mode, u)

    fig_bodies: List[str] = []
    if cn == "shakti_trio":
        # Widened horizontal offsets & refined scales so Chandika's outer weapons never collide with Kali/Vaishnavi
        trio_specs = [
            ("kali", w * 0.145, h * 0.39, 0.265 * (h / 720.0), (ph + 0.33) % 1.0, f"{u}_kl"),
            ("vaishnavi", w * 0.855, h * 0.39, 0.265 * (h / 720.0), (ph + 0.17) % 1.0, f"{u}_vs"),
            ("chandika", w * 0.50, h * 0.34, 0.315 * (h / 720.0), ph, f"{u}_cd"),
        ]
        for sub_canon, fx, fy, fsc, sub_ph, sub_uid in trio_specs:
            fig, extra_fx = _build_single_devi(sub_canon, sub_ph, vw, mode, sub_uid)
            fig.place(fx, fy, fsc)
            d_part, b_part = _split_defs_and_body(fig.svg())
            defs_list.append(d_part)
            fig_bodies.append(b_part)
            if extra_fx:
                d_fx, b_fx = _split_defs_and_body(extra_fx)
                if d_fx:
                    defs_list.append(d_fx)
                fig_bodies.append(
                    f'<g transform="translate({fx:.1f} {fy:.1f}) scale({fsc:.4f}) translate(-540 -745)">{b_fx}</g>'
                )
    else:
        fig_sc = 0.38 * (h / 720.0)
        fig_y = h * 0.305 + math.sin(ph * 2.0 * math.pi) * 4.0
        fig, extra_fx = _build_single_devi(cn, ph, vw, mode, f"{u}_hero")
        fig.place(cx, fig_y, fig_sc)
        d_part, b_part = _split_defs_and_body(fig.svg())
        defs_list.append(d_part)
        fig_bodies.append(b_part)
        if extra_fx:
            d_fx, b_fx = _split_defs_and_body(extra_fx)
            if d_fx:
                defs_list.append(d_fx)
            fig_bodies.append(
                f'<g transform="translate({cx:.1f} {fig_y:.1f}) scale({fig_sc:.4f}) translate(-540 -745)">{b_fx}</g>'
            )

    grain = _crayon_grain_overlay(w, h, u, opacity=0.08)

    joined_defs = "".join(defs_list)
    crayon_defs = "" if 'id="crayon"' in joined_defs else ch.DEFS
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<defs>{crayon_defs}{joined_defs}</defs>"
        f"{backdrop}"
        f"{mandala_svg}"
        f"{mode_fx_svg}"
        f"{''.join(fig_bodies)}"
        f"{grain}"
        f"</svg>"
    )


__all__ = [
    "KIT_VERSION",
    "VALID_VIEWS",
    "HORDE_STYLES",
    "ARMS_MODES",
    "GODDESS_CANONS",
    "USAGE_NOTES",
    "asura_horde_march_frame",
    "goddess_multi_arm_display_frame",
]
