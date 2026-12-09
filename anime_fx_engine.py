"""
anime_fx_engine.py — Unified Anime FX Facade & Dispatcher (Kit v30.0.0)
=======================================================================
Central facade, dynamic registry, border-safe SVG dispatcher, and catalog
renderers unifying all 34 warm-crayon anime FX across companion modules
(including Kit v30.0.0 Sakuga FX) plus universal entity FX binding:

  - ``anime_fx_impact``       : ``impact_frame``, ``speed_lines_radial``,
                                ``focus_burst``, ``dash_afterimage``,
                                ``ground_shockwave_debris``,
                                ``hit_stop_schedule``, ``impact_shake_offset``
  - ``anime_fx_divine``       : ``divine_mandala_seal``, ``aura_flame_ribbons``,
                                ``elemental_smear_arc``, ``weapon_clash_sparks``
  - ``anime_fx_framing``      : ``eye_cut_in_bar``, ``mood_flash_cut``,
                                ``falling_petals``, ``battle_embers``,
                                ``monsoon_rain_streaks``, ``sanctum_god_rays``
  - ``anime_fx_crayon_grain`` : ``crayon_paper_grain_overlay``,
                                ``crayon_hand_boil_aura``,
                                ``crayon_chalk_dust_puff``,
                                ``crayon_emote_pop``,
                                ``crayon_scribble_cloud``
  - ``anime_fx_cosmic``       : ``astra_beam_clash``,
                                ``divine_teleport_beam``,
                                ``celestial_boon_rings``,
                                ``asura_maya_mist``,
                                ``cosmic_vishwaroopa_rings``
  - ``anime_fx_sakuga``       : ``yutapon_debris_cubes``,
                                ``ukiyoe_brushwork_slash``,
                                ``sakuga_polarity_impact_frame``,
                                ``kaneda_light_trails``,
                                ``domain_mandala_expansion``
  - ``universal_fx_binder``   : ``attach_fx``, ``attach_fx_stack``,
                                ``resolve_entity_anchors``, ``ENTITY_FX_THEMES``

Design Guarantees
-----------------
- Pure Python 3 standard library only (zero third-party dependencies).
- Safe dynamic/lazy imports: works cleanly both before and after companion
  modules are merged into the kit directory, automatically upgrading fallback
  stubs whenever companion modules become importable.
- Border-safe rendering: ``render_anime_fx(..., clip_border=True)`` wraps
  output in a ``0..w, 0..h`` ``<clipPath>`` so no stroke, ray, petal, mist,
  beam, or debris shard ever crosses the frame boundary.
- 100% native warm-crayon palette hygiene (warm indigo ink, parchment, gold,
  vermilion, saffron, and sepia tones only) and zero hardcoded workspace paths.
"""

from __future__ import annotations

_AUTO_FX_UID_SEQ = 0

import html
import importlib
import inspect
import itertools
import math
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

__version__ = "38.0.0"
KIT_VERSION = "38.0.0"

# Graceful optional import for Kit v30.0.0 Sakuga FX companion module
try:
    import anime_fx_sakuga as _anime_fx_sakuga_mod
except ImportError:
    _anime_fx_sakuga_mod = None

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Swatches (aligned with palette_audit.CRAYON_PALETTE)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
INK_SEPIA = "#2c1d12"
INK_EARTH = "#7a4e2c"
SHADOW_PLUM = "#5d4466"

PARCHMENT_MAIN = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_CREAM = "#efdcae"
PARCHMENT_IVORY = "#faf2dc"
WARM_PAPER_GLOW = "#fffaf0"

GOLD_TEMPLE = "#e0b44a"
GOLD_BRIGHT = "#e8c05c"
GOLD_OCHRE = "#c8962c"
GOLD_DEEP = "#9c6b1c"
GOLD_GLINT = "#fff3c0"
BRONZE_WARM = "#b9823c"

VERMILION = "#e8372f"
CRIMSON_SILK = "#c0392b"
KUMKUM_RED = "#8e2a22"
SAFFRON_WARM = "#e8a13a"
DUSK_CORAL = "#ed8b5a"
ROYAL_INDIGO = "#2e3a6a"
PEACOCK_TEAL = "#2f8f86"
LOTUS_ROSE = "#d1446a"
DIVINE_BLUE = "#a9c4f0"

# ---------------------------------------------------------------------------
# Companion Module Manifest (34 total effects: 29 v16-v29 + 5 v30 Sakuga)
# ---------------------------------------------------------------------------
# (registry_key, module_name, attr_name, category, kind, description)
_FX_MANIFEST: Tuple[Tuple[str, str, str, str, str, str], ...] = (
    # --- Impact & Kinetic FX (anime_fx_impact) ---
    (
        "impact_frame",
        "anime_fx_impact",
        "impact_frame",
        "impact",
        "visual",
        "High-contrast warm ink & parchment impact freeze flash.",
    ),
    (
        "speed_lines_radial",
        "anime_fx_impact",
        "speed_lines_radial",
        "impact",
        "visual",
        "Radial tapered manga/anime convergence speed lines.",
    ),
    (
        "focus_burst",
        "anime_fx_impact",
        "focus_burst",
        "impact",
        "visual",
        "Dramatic radial burst spikes framing a focal point.",
    ),
    (
        "dash_afterimage",
        "anime_fx_impact",
        "dash_afterimage",
        "impact",
        "visual",
        "Stepped motion-trail silhouettes along a high-speed dash path.",
    ),
    (
        "ground_shockwave_debris",
        "anime_fx_impact",
        "ground_shockwave_debris",
        "impact",
        "visual",
        "Expanding ground shockwave rings with flying earthen debris.",
    ),
    # --- Divine & Elemental FX (anime_fx_divine) ---
    (
        "divine_mandala_seal",
        "anime_fx_divine",
        "divine_mandala_seal",
        "divine",
        "visual",
        "Rotating concentric sacred geometry mandala seal.",
    ),
    (
        "aura_flame_ribbons",
        "anime_fx_divine",
        "aura_flame_ribbons",
        "divine",
        "visual",
        "Rising warm-saffron and vermilion divine aura flame ribbons.",
    ),
    (
        "elemental_smear_arc",
        "anime_fx_divine",
        "elemental_smear_arc",
        "divine",
        "visual",
        "Curved multi-band elemental weapon smear arc.",
    ),
    (
        "weapon_clash_sparks",
        "anime_fx_divine",
        "weapon_clash_sparks",
        "divine",
        "visual",
        "Explosive starburst and arcing sparks at a blade clash.",
    ),
    # --- Framing & Atmosphere FX (anime_fx_framing) ---
    (
        "eye_cut_in_bar",
        "anime_fx_framing",
        "eye_cut_in_bar",
        "framing",
        "visual",
        "Diagonal anime dramatic eye cut-in bar with speed hatching.",
    ),
    (
        "mood_flash_cut",
        "anime_fx_framing",
        "mood_flash_cut",
        "framing",
        "visual",
        "Full-frame tonal mood flash with warm halftone wash.",
    ),
    (
        "falling_petals",
        "anime_fx_framing",
        "falling_petals",
        "framing",
        "visual",
        "Drifting lotus and marigold petals across the frame.",
    ),
    (
        "battle_embers",
        "anime_fx_framing",
        "battle_embers",
        "framing",
        "visual",
        "Rising glowing cinders and warm ash streaks from battle.",
    ),
    (
        "monsoon_rain_streaks",
        "anime_fx_framing",
        "monsoon_rain_streaks",
        "framing",
        "visual",
        "Slanted monsoon rain streaks with warm indigo depth.",
    ),
    (
        "sanctum_god_rays",
        "anime_fx_framing",
        "sanctum_god_rays",
        "framing",
        "visual",
        "Volumetric golden sanctum light shafts and floating motes.",
    ),
    # --- Timing & Camera Kinetic Utilities (anime_fx_impact) ---
    (
        "hit_stop",
        "anime_fx_impact",
        "hit_stop_schedule",
        "timing",
        "timing",
        "Hit-stop frame-hold schedule generator for impact pauses.",
    ),
    (
        "impact_shake",
        "anime_fx_impact",
        "impact_shake_offset",
        "timing",
        "timing",
        "Damped camera-shake (dx, dy) offset curve for impact recoil.",
    ),
    # --- Crayon & Shin-chan Grain FX (anime_fx_crayon_grain, Kit v17.0.0) ---
    (
        "crayon_paper_grain_overlay",
        "anime_fx_crayon_grain",
        "crayon_paper_grain_overlay",
        "crayon_grain",
        "visual",
        "Warm storybook paper tooth, stipple grain, and sepia edge wash.",
    ),
    (
        "crayon_hand_boil_aura",
        "anime_fx_crayon_grain",
        "crayon_hand_boil_aura",
        "crayon_grain",
        "visual",
        "Hand-drawn Shin-chan line-boil energy aura with warm crayon jitter.",
    ),
    (
        "crayon_chalk_dust_puff",
        "anime_fx_crayon_grain",
        "crayon_chalk_dust_puff",
        "crayon_grain",
        "visual",
        "Puffed chalk-crayon dust cloud with speckled parchment motes.",
    ),
    (
        "crayon_emote_pop",
        "anime_fx_crayon_grain",
        "crayon_emote_pop",
        "crayon_grain",
        "visual",
        "Expressive hand-drawn comic emote pop (shock, sweat, sparkle).",
    ),
    (
        "crayon_scribble_cloud",
        "anime_fx_crayon_grain",
        "crayon_scribble_cloud",
        "crayon_grain",
        "visual",
        "Playful swirling crayon scribble cloud for comic dust or turmoil.",
    ),
    # --- Cosmic & Mythic Astra FX (anime_fx_cosmic, Kit v17.0.0) ---
    (
        "astra_beam_clash",
        "anime_fx_cosmic",
        "astra_beam_clash",
        "cosmic",
        "visual",
        "Opposing twin divine/asura astra energy beams locking in clash.",
    ),
    (
        "divine_teleport_beam",
        "anime_fx_cosmic",
        "divine_teleport_beam",
        "cosmic",
        "visual",
        "Vertical celestial descent pillar with ascending golden rings.",
    ),
    (
        "celestial_boon_rings",
        "anime_fx_cosmic",
        "celestial_boon_rings",
        "cosmic",
        "visual",
        "Expanding sacred blessing halos with lotus crests and warm glints.",
    ),
    (
        "asura_maya_mist",
        "anime_fx_cosmic",
        "asura_maya_mist",
        "cosmic",
        "visual",
        "Swirling plum-indigo and kumkum illusionary maya mist ribbons.",
    ),
    (
        "cosmic_vishwaroopa_rings",
        "anime_fx_cosmic",
        "cosmic_vishwaroopa_rings",
        "cosmic",
        "visual",
        "Grand nested cosmic Vishwaroopa orbital rings and stellar halos.",
    ),
    # --- Weapon-Attached Elemental Aura FX (weapon_elemental_aura, Kit v19.0.0) ---
    (
        "weapon_elemental_aura",
        "weapon_elemental_aura",
        "weapon_elemental_aura",
        "weapon_aura",
        "visual",
        "Hand-drawn 2.5D Shin-chan warm-crayon grainy weapon-attached elemental aura.",
    ),
    # --- Magical Weapon Summon / Dismiss FX (weapon_summon_fx, Kit v23.0.0) ---
    (
        "weapon_summon_effect",
        "weapon_summon_fx",
        "summon_weapon_by_name",
        "weapon_summon",
        "visual",
        "Hand-drawn 2.5D warm-crayon magical weapon summon & dismiss materialization FX.",
    ),
    # --- Sakuga Masterpiece FX (anime_fx_sakuga, Kit v30.0.0) ---
    (
        "yutapon_debris_cubes",
        "anime_fx_sakuga",
        "yutapon_debris_cubes",
        "sakuga",
        "visual",
        "Yutapon-style tumbling 3D earthen debris cubes with warm-crayon shading and impact trails.",
    ),
    (
        "ukiyoe_brushwork_slash",
        "anime_fx_sakuga",
        "ukiyoe_brushwork_slash",
        "sakuga",
        "visual",
        "Expressive Ukiyo-e sumi-ink and vermilion dry-brush sword slash arc.",
    ),
    (
        "sakuga_polarity_impact_frame",
        "anime_fx_sakuga",
        "sakuga_polarity_impact_frame",
        "sakuga",
        "visual",
        "High-contrast warm-plum and ivory-parchment sakuga polarity impact flash frame.",
    ),
    (
        "kaneda_light_trails",
        "anime_fx_sakuga",
        "kaneda_light_trails",
        "sakuga",
        "visual",
        "Sweeping curved Kaneda-style vermilion and saffron kinetic light trails.",
    ),
    (
        "domain_mandala_expansion",
        "anime_fx_sakuga",
        "domain_mandala_expansion",
        "sakuga",
        "visual",
        "Expanding sacred domain mandala geometry with concentric temple-gold rings and spokes.",
    ),
)

_CLIP_COUNTER = itertools.count(1)


# ---------------------------------------------------------------------------
# Graceful Fallback Implementations (active only when companion not merged)
# ---------------------------------------------------------------------------
def _fallback_hit_stop_schedule(
    total_frames: int = 24,
    impact_frame_idx: int = 8,
    hold_frames: int = 3,
) -> List[int]:
    """Fallback hit-stop frame-index schedule when anime_fx_impact is absent."""
    total = max(1, int(total_frames))
    idx = max(0, min(total - 1, int(impact_frame_idx)))
    hold = max(0, int(hold_frames))
    schedule: List[int] = []
    for f in range(total):
        schedule.append(f)
        if f == idx:
            schedule.extend([f] * hold)
    return schedule[:total]


def _fallback_impact_shake_offset(
    t: float = 0.5,
    amplitude: float = 18.0,
    decay: float = 4.5,
    freq: float = 28.0,
) -> Tuple[float, float]:
    """Fallback damped camera-shake offset when anime_fx_impact is absent."""
    tt = max(0.0, float(t))
    env = float(amplitude) * math.exp(-float(decay) * tt)
    dx = env * math.sin(float(freq) * tt + 0.35)
    dy = env * 0.72 * math.cos(float(freq) * 1.18 * tt)
    return (round(dx, 3), round(dy, 3))


def _fallback_visual_svg(
    fx_name: str,
    w: int = 1080,
    h: int = 1920,
    t: float = 0.5,
    cx: Optional[float] = None,
    cy: Optional[float] = None,
    x0: Optional[float] = None,
    y0: Optional[float] = None,
    x1: Optional[float] = None,
    y1: Optional[float] = None,
) -> str:
    """Warm-crayon SVG fallback used only before companion modules are merged."""
    cx_v = w * 0.5 if cx is None else float(cx)
    cy_v = h * 0.48 if cy is None else float(cy)
    x0_v = w * 0.2 if x0 is None else float(x0)
    y0_v = h * 0.35 if y0 is None else float(y0)
    x1_v = w * 0.8 if x1 is None else float(x1)
    y1_v = h * 0.58 if y1 is None else float(y1)
    min_dim = float(min(w, h))
    r_base = min_dim * 0.28
    phase = float(t) % 1.0
    parts: List[str] = [f'<g class="anime-fx-fallback" data-fx="{html.escape(fx_name)}" data-fallback="true">']

    if fx_name == "impact_frame":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{INK_PLUM}" fill-opacity="0.88"/>')
        pts = []
        for i in range(16):
            ang = (i / 16.0) * math.tau + phase * 0.4
            rad = r_base * (1.55 if i % 2 == 0 else 0.52)
            pts.append(f"{cx_v + math.cos(ang) * rad:.1f},{cy_v + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(pts)}" fill="{PARCHMENT_IVORY}" stroke="{GOLD_TEMPLE}" stroke-width="3"/>'
        )
    elif fx_name in ("speed_lines_radial", "focus_burst"):
        count = 24 if fx_name == "speed_lines_radial" else 16
        outer = max(w, h) * 0.72
        inner = r_base * (0.62 if fx_name == "speed_lines_radial" else 0.42)
        col = INK_INDIGO if fx_name == "speed_lines_radial" else KUMKUM_RED
        for i in range(count):
            ang = (i / float(count)) * math.tau + phase * 0.25
            r_in = inner * (0.85 + 0.3 * ((i * 7) % 3) / 2.0)
            x_a = cx_v + math.cos(ang) * r_in
            y_a = cy_v + math.sin(ang) * r_in
            x_b = cx_v + math.cos(ang) * outer
            y_b = cy_v + math.sin(ang) * outer
            sw = 2.6 if i % 2 == 0 else 1.4
            parts.append(
                f'<line x1="{x_a:.1f}" y1="{y_a:.1f}" x2="{x_b:.1f}" y2="{y_b:.1f}" '
                f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="0.78"/>'
            )
    elif fx_name == "dash_afterimage":
        steps = 5
        for i in range(steps):
            u = i / float(max(1, steps - 1))
            px = x0_v + (x1_v - x0_v) * u
            py = y0_v + (y1_v - y0_v) * u
            op = 0.22 + 0.14 * i
            parts.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r_base * 0.22:.1f}" ry="{r_base * 0.44:.1f}" '
                f'fill="{ROYAL_INDIGO}" fill-opacity="{op:.2f}" stroke="{GOLD_BRIGHT}" stroke-width="1.6"/>'
            )
    elif fx_name == "ground_shockwave_debris":
        gy = h * 0.72
        for i in range(3):
            rx = r_base * (0.55 + i * 0.38 + phase * 0.2)
            ry = rx * 0.26
            parts.append(
                f'<ellipse cx="{cx_v:.1f}" cy="{gy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{INK_EARTH}" stroke-width="{3.2 - i * 0.7:.1f}" opacity="{0.85 - i * 0.2:.2f}"/>'
            )
        for i in range(7):
            ang = -math.pi * (0.15 + 0.7 * (i / 6.0))
            dist = r_base * (0.5 + 0.45 * ((i * 5) % 3) / 2.0)
            dx = cx_v + math.cos(ang) * dist
            dy = gy + math.sin(ang) * dist * 0.75
            s = min_dim * 0.025
            parts.append(
                f'<polygon points="{dx:.1f},{dy - s:.1f} {dx + s:.1f},{dy + s * 0.4:.1f} {dx - s * 0.8:.1f},{dy + s:.1f}" '
                f'fill="{BRONZE_WARM}" stroke="{INK_SEPIA}" stroke-width="1.4"/>'
            )
    elif fx_name == "divine_mandala_seal":
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base:.1f}" '
            f'fill="{GOLD_GLINT}" fill-opacity="0.28" stroke="{GOLD_OCHRE}" stroke-width="3"/>'
        )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base * 0.72:.1f}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="2" stroke-dasharray="6 4"/>'
        )
        for i in range(8):
            ang = (i / 8.0) * math.tau + phase * math.pi * 0.5
            px = cx_v + math.cos(ang) * r_base * 0.86
            py = cy_v + math.sin(ang) * r_base * 0.86
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_base * 0.14:.1f}" '
                f'fill="{SAFFRON_WARM}" fill-opacity="0.45" stroke="{INK_INDIGO}" stroke-width="1.5"/>'
            )
    elif fx_name == "aura_flame_ribbons":
        for i, (col, dx_mul, h_mul) in enumerate(
            ((VERMILION, -0.35, 0.95), (SAFFRON_WARM, 0.0, 1.15), (GOLD_BRIGHT, 0.35, 0.9))
        ):
            bx = cx_v + r_base * dx_mul
            by = h * 0.82
            top_y = by - r_base * 1.45 * h_mul
            sway = math.sin(phase * math.tau + i) * r_base * 0.22
            d = (
                f"M {bx - r_base * 0.22:.1f},{by:.1f} "
                f"Q {bx - r_base * 0.32 + sway:.1f},{(by + top_y) * 0.5:.1f} {bx + sway:.1f},{top_y:.1f} "
                f"Q {bx + r_base * 0.32 + sway:.1f},{(by + top_y) * 0.55:.1f} {bx + r_base * 0.22:.1f},{by:.1f} Z"
            )
            parts.append(f'<path d="{d}" fill="{col}" fill-opacity="0.62" stroke="{INK_SEPIA}" stroke-width="1.5"/>')
    elif fx_name == "elemental_smear_arc":
        mx = (x0_v + x1_v) * 0.5
        my = min(y0_v, y1_v) - r_base * 0.55
        for col, sw, op in ((KUMKUM_RED, 18, 0.48), (VERMILION, 13, 0.72), (SAFFRON_WARM, 8, 0.88), (PARCHMENT_IVORY, 3.6, 0.98)):
            parts.append(
                f'<path d="M {x0_v:.1f},{y0_v:.1f} Q {mx:.1f},{my:.1f} {x1_v:.1f},{y1_v:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
            )
    elif fx_name == "weapon_clash_sparks":
        for i in range(12):
            ang = (i / 12.0) * math.tau + phase * 0.5
            r1 = r_base * 0.22
            r2 = r_base * (0.95 if i % 2 == 0 else 0.62)
            col = GOLD_BRIGHT if i % 2 == 0 else VERMILION
            parts.append(
                f'<line x1="{cx_v + math.cos(ang) * r1:.1f}" y1="{cy_v + math.sin(ang) * r1:.1f}" '
                f'x2="{cx_v + math.cos(ang) * r2:.1f}" y2="{cy_v + math.sin(ang) * r2:.1f}" '
                f'stroke="{col}" stroke-width="2.8" stroke-linecap="round"/>'
            )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base * 0.2:.1f}" '
            f'fill="{GOLD_GLINT}" stroke="{VERMILION}" stroke-width="2.5"/>'
        )
    elif fx_name == "eye_cut_in_bar":
        y_top = h * 0.34
        y_bot = h * 0.64
        pts = f"0,{y_top + h * 0.05:.1f} {w},{y_top - h * 0.04:.1f} {w},{y_bot - h * 0.04:.1f} 0,{y_bot + h * 0.05:.1f}"
        parts.append(f'<polygon points="{pts}" fill="{ROYAL_INDIGO}" stroke="{GOLD_TEMPLE}" stroke-width="3.5"/>')
        eye_rx = r_base * 0.75
        eye_ry = r_base * 0.26
        parts.append(
            f'<ellipse cx="{cx_v:.1f}" cy="{cy_v:.1f}" rx="{eye_rx:.1f}" ry="{eye_ry:.1f}" '
            f'fill="{WARM_PAPER_GLOW}" stroke="{INK_INDIGO}" stroke-width="2.5"/>'
        )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{eye_ry * 0.62:.1f}" '
            f'fill="{KUMKUM_RED}" stroke="{INK_PLUM}" stroke-width="2"/>'
        )
    elif fx_name == "mood_flash_cut":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{DUSK_CORAL}" fill-opacity="0.34"/>')
        parts.append(
            f'<rect x="{w * 0.06:.1f}" y="{h * 0.08:.1f}" width="{w * 0.88:.1f}" height="{h * 0.84:.1f}" '
            f'fill="none" stroke="{KUMKUM_RED}" stroke-width="3" stroke-dasharray="10 6"/>'
        )
    elif fx_name == "falling_petals":
        for i in range(11):
            px = w * ((i * 0.19 + phase * 0.35) % 0.92 + 0.04)
            py = h * ((i * 0.27 + phase * 0.6) % 0.88 + 0.06)
            rot = (i * 37 + phase * 180) % 360
            col = LOTUS_ROSE if i % 2 == 0 else SAFFRON_WARM
            parts.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{min_dim * 0.038:.1f}" ry="{min_dim * 0.02:.1f}" '
                f'transform="rotate({rot:.1f} {px:.1f} {py:.1f})" fill="{col}" fill-opacity="0.78" '
                f'stroke="{INK_SEPIA}" stroke-width="1"/>'
            )
    elif fx_name == "battle_embers":
        for i in range(16):
            px = w * ((i * 0.17 + 0.07) % 0.92 + 0.04)
            py = h * (0.94 - ((i * 0.21 + phase * 0.8) % 0.88))
            r_e = min_dim * (0.012 + 0.008 * (i % 3))
            col = GOLD_BRIGHT if i % 2 == 0 else VERMILION
            parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_e:.1f}" fill="{col}" fill-opacity="0.86"/>')
    elif fx_name == "monsoon_rain_streaks":
        for i in range(18):
            rx = w * ((i * 0.13 + phase * 0.2) % 0.96 + 0.02)
            ry = h * ((i * 0.23 + phase * 0.7) % 0.84 + 0.04)
            dx = -min_dim * 0.07
            dy = min_dim * 0.22
            parts.append(
                f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx + dx:.1f}" y2="{ry + dy:.1f}" '
                f'stroke="{ROYAL_INDIGO}" stroke-width="1.8" stroke-linecap="round" opacity="0.62"/>'
            )
    elif fx_name == "sanctum_god_rays":
        for i in range(4):
            top_x = w * (0.14 + i * 0.22)
            bot_x = top_x + w * 0.16
            spread = w * 0.09
            pts = (
                f"{top_x:.1f},0 {top_x + spread:.1f},0 "
                f"{bot_x + spread * 1.4:.1f},{h} {bot_x - spread * 0.3:.1f},{h}"
            )
            parts.append(f'<polygon points="{pts}" fill="{GOLD_BRIGHT}" fill-opacity="0.24"/>')
    # --- v17.0.0 Crayon & Shin-chan Grain FX Fallbacks ---
    elif fx_name == "crayon_paper_grain_overlay":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_AGED}" fill-opacity="0.28"/>')
        for i in range(36):
            gx = w * (((i * 29 + 11) % 97) / 97.0)
            gy = h * (((i * 43 + 7) % 89) / 89.0)
            gr = min_dim * (0.005 + 0.004 * (i % 3))
            col = INK_EARTH if i % 2 == 0 else BRONZE_WARM
            parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{gr:.1f}" fill="{col}" fill-opacity="0.26"/>')
        for i in range(10):
            ly = h * (0.08 + i * 0.09)
            parts.append(
                f'<line x1="{w * 0.04:.1f}" y1="{ly:.1f}" x2="{w * 0.96:.1f}" y2="{ly + (i % 3 - 1) * 3:.1f}" '
                f'stroke="{GOLD_OCHRE}" stroke-width="1.1" stroke-dasharray="9 7" opacity="0.24"/>'
            )
    elif fx_name == "crayon_hand_boil_aura":
        for ring_idx, (scale_mul, col, sw) in enumerate(
            ((1.05, SAFFRON_WARM, 3.6), (0.86, VERMILION, 2.8), (0.68, GOLD_TEMPLE, 2.2))
        ):
            pts = []
            steps = 20
            for i in range(steps):
                ang = (i / float(steps)) * math.tau
                wobble = 1.0 + 0.11 * math.sin(ang * 5.0 + phase * math.tau + ring_idx * 1.4)
                rad = r_base * scale_mul * wobble
                pts.append(f"{cx_v + math.cos(ang) * rad:.1f},{cy_v + math.sin(ang) * rad:.1f}")
            parts.append(
                f'<polygon points="{" ".join(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{sw:.1f}" stroke-linejoin="round" opacity="0.82"/>'
            )
    elif fx_name == "crayon_chalk_dust_puff":
        lobes = (
            (-0.42, 0.08, 0.42),
            (-0.14, -0.14, 0.50),
            (0.20, -0.06, 0.46),
            (0.45, 0.12, 0.34),
            (0.0, 0.14, 0.44),
        )
        for dx_m, dy_m, r_m in lobes:
            px = cx_v + r_base * dx_m
            py = cy_v + r_base * dy_m
            rr = r_base * r_m
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" '
                f'fill="{PARCHMENT_IVORY}" fill-opacity="0.86" stroke="{INK_EARTH}" '
                f'stroke-width="2.2" stroke-dasharray="8 4"/>'
            )
        for i in range(9):
            ang = (i / 9.0) * math.tau + phase
            px = cx_v + math.cos(ang) * r_base * (0.95 + 0.18 * (i % 2))
            py = cy_v + math.sin(ang) * r_base * 0.65
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{min_dim * 0.014:.1f}" '
                f'fill="{GOLD_OCHRE}" fill-opacity="0.65"/>'
            )
    elif fx_name == "crayon_emote_pop":
        # Playful comic shock/sparkle burst + exclamation marks
        for i in range(6):
            ang = -math.pi * 0.85 + (i / 5.0) * math.pi * 0.7
            r1 = r_base * 0.42
            r2 = r_base * (1.08 if i % 2 == 0 else 0.82)
            col = VERMILION if i % 2 == 0 else SAFFRON_WARM
            parts.append(
                f'<line x1="{cx_v + math.cos(ang) * r1:.1f}" y1="{cy_v + math.sin(ang) * r1:.1f}" '
                f'x2="{cx_v + math.cos(ang) * r2:.1f}" y2="{cy_v + math.sin(ang) * r2:.1f}" '
                f'stroke="{col}" stroke-width="4.2" stroke-linecap="round"/>'
            )
        star_pts = []
        for i in range(8):
            ang = (i / 8.0) * math.tau + phase * 0.3
            rad = r_base * (0.48 if i % 2 == 0 else 0.2)
            star_pts.append(f"{cx_v + math.cos(ang) * rad:.1f},{cy_v + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(star_pts)}" fill="{GOLD_BRIGHT}" '
            f'stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
    elif fx_name == "crayon_scribble_cloud":
        d_pts: List[str] = []
        turns = 28
        for i in range(turns):
            u = i / float(turns - 1)
            ang = u * math.tau * 3.0 + phase * 1.2
            rad = r_base * (0.18 + 0.92 * u)
            sx = cx_v + math.cos(ang) * rad * 1.15
            sy = cy_v + math.sin(ang) * rad * 0.72
            d_pts.append(f"{'M' if i == 0 else 'L'} {sx:.1f},{sy:.1f}")
        parts.append(
            f'<path d="{" ".join(d_pts)}" fill="none" stroke="{INK_SEPIA}" '
            f'stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>'
        )
        parts.append(
            f'<ellipse cx="{cx_v:.1f}" cy="{cy_v:.1f}" rx="{r_base * 0.95:.1f}" ry="{r_base * 0.62:.1f}" '
            f'fill="{PARCHMENT_CREAM}" fill-opacity="0.34" stroke="{BRONZE_WARM}" '
            f'stroke-width="2.2" stroke-dasharray="10 5"/>'
        )
    # --- v17.0.0 Cosmic & Mythic Astra FX Fallbacks ---
    elif fx_name == "astra_beam_clash":
        mx = (x0_v + x1_v) * 0.5
        my = (y0_v + y1_v) * 0.5
        # Left divine golden-saffron beam
        parts.append(
            f'<line x1="{x0_v:.1f}" y1="{y0_v:.1f}" x2="{mx:.1f}" y2="{my:.1f}" '
            f'stroke="{SAFFRON_WARM}" stroke-width="{max(8.0, min_dim * 0.08):.1f}" stroke-linecap="round" opacity="0.78"/>'
        )
        parts.append(
            f'<line x1="{x0_v:.1f}" y1="{y0_v:.1f}" x2="{mx:.1f}" y2="{my:.1f}" '
            f'stroke="{GOLD_GLINT}" stroke-width="{max(3.0, min_dim * 0.03):.1f}" stroke-linecap="round"/>'
        )
        # Right asura kumkum-plum beam
        parts.append(
            f'<line x1="{x1_v:.1f}" y1="{y1_v:.1f}" x2="{mx:.1f}" y2="{my:.1f}" '
            f'stroke="{KUMKUM_RED}" stroke-width="{max(8.0, min_dim * 0.08):.1f}" stroke-linecap="round" opacity="0.82"/>'
        )
        parts.append(
            f'<line x1="{x1_v:.1f}" y1="{y1_v:.1f}" x2="{mx:.1f}" y2="{my:.1f}" '
            f'stroke="{LOTUS_ROSE}" stroke-width="{max(3.0, min_dim * 0.03):.1f}" stroke-linecap="round"/>'
        )
        # Central clash starburst
        pts = []
        for i in range(12):
            ang = (i / 12.0) * math.tau + phase * 0.6
            rad = r_base * (0.72 if i % 2 == 0 else 0.34)
            pts.append(f"{mx + math.cos(ang) * rad:.1f},{my + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(pts)}" fill="{GOLD_GLINT}" stroke="{VERMILION}" stroke-width="2.4"/>'
        )
    elif fx_name == "divine_teleport_beam":
        bw = max(24.0, r_base * 0.92)
        parts.append(
            f'<rect x="{cx_v - bw * 0.5:.1f}" y="0" width="{bw:.1f}" height="{h}" '
            f'fill="{GOLD_BRIGHT}" fill-opacity="0.34"/>'
        )
        parts.append(
            f'<rect x="{cx_v - bw * 0.24:.1f}" y="0" width="{bw * 0.48:.1f}" height="{h}" '
            f'fill="{WARM_PAPER_GLOW}" fill-opacity="0.72"/>'
        )
        for i in range(4):
            ry_pos = h * ((0.18 + i * 0.22 - phase * 0.35) % 0.88 + 0.06)
            parts.append(
                f'<ellipse cx="{cx_v:.1f}" cy="{ry_pos:.1f}" rx="{bw * 0.68:.1f}" ry="{bw * 0.18:.1f}" '
                f'fill="none" stroke="{GOLD_OCHRE}" stroke-width="2.4" opacity="0.86"/>'
            )
    elif fx_name == "celestial_boon_rings":
        for i, (mul, col, sw, dash) in enumerate(
            (
                (1.15, GOLD_TEMPLE, 2.8, "10 5"),
                (0.84, SAFFRON_WARM, 3.2, ""),
                (0.54, VERMILION, 2.2, "6 4"),
            )
        ):
            rr = r_base * mul * (0.94 + 0.12 * math.sin(phase * math.tau + i))
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            parts.append(
                f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{rr:.1f}" '
                f'fill="{GOLD_GLINT}" fill-opacity="{0.14 if i == 0 else 0.08:.2f}" '
                f'stroke="{col}" stroke-width="{sw:.1f}"{dash_attr}/>'
            )
        for i in range(6):
            ang = (i / 6.0) * math.tau + phase * 0.4
            px = cx_v + math.cos(ang) * r_base * 0.84
            py = cy_v + math.sin(ang) * r_base * 0.84
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{min_dim * 0.02:.1f}" '
                f'fill="{GOLD_GLINT}" stroke="{GOLD_DEEP}" stroke-width="1.3"/>'
            )
    elif fx_name == "asura_maya_mist":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{INK_PLUM}" fill-opacity="0.24"/>')
        for i in range(4):
            y_mid = h * (0.22 + i * 0.19)
            amp = h * 0.08
            col = SHADOW_PLUM if i % 2 == 0 else KUMKUM_RED
            d = (
                f"M 0,{y_mid:.1f} "
                f"Q {w * 0.25:.1f},{y_mid - amp:.1f} {w * 0.5:.1f},{y_mid:.1f} "
                f"T {w:.1f},{y_mid:.1f}"
            )
            parts.append(
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{max(8.0, min_dim * 0.08):.1f}" '
                f'stroke-linecap="round" opacity="0.46"/>'
            )
    elif fx_name == "cosmic_vishwaroopa_rings":
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base * 1.18:.1f}" '
            f'fill="{ROYAL_INDIGO}" fill-opacity="0.22" stroke="{GOLD_TEMPLE}" stroke-width="2.6"/>'
        )
        for i, (rx_m, ry_m, rot, col) in enumerate(
            (
                (1.12, 0.42, 24, GOLD_BRIGHT),
                (1.12, 0.42, -24, SAFFRON_WARM),
                (0.78, 0.78, 0, VERMILION),
            )
        ):
            parts.append(
                f'<ellipse cx="{cx_v:.1f}" cy="{cy_v:.1f}" rx="{r_base * rx_m:.1f}" ry="{r_base * ry_m:.1f}" '
                f'transform="rotate({rot + phase * 30:.1f} {cx_v:.1f} {cy_v:.1f})" '
                f'fill="none" stroke="{col}" stroke-width="2.4" opacity="0.88"/>'
            )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base * 0.24:.1f}" '
            f'fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        )
    # --- v30.0.0 Sakuga FX Fallbacks ---
    elif fx_name == "yutapon_debris_cubes":
        for i in range(9):
            ang = -math.pi * 0.88 + (i / 8.0) * math.pi * 0.76
            dist = r_base * (0.36 + 0.78 * ((i * 5 + 2) % 6) / 5.0) * (0.75 + 0.35 * phase)
            bx = cx_v + math.cos(ang) * dist
            by = cy_v + math.sin(ang) * dist * 0.85
            sz = min_dim * (0.028 + 0.012 * (i % 3))
            top_pts = f"{bx:.1f},{by - sz:.1f} {bx + sz:.1f},{by - sz * 0.45:.1f} {bx:.1f},{by + sz * 0.08:.1f} {bx - sz:.1f},{by - sz * 0.45:.1f}"
            left_pts = f"{bx - sz:.1f},{by - sz * 0.45:.1f} {bx:.1f},{by + sz * 0.08:.1f} {bx:.1f},{by + sz:.1f} {bx - sz:.1f},{by + sz * 0.45:.1f}"
            right_pts = f"{bx:.1f},{by + sz * 0.08:.1f} {bx + sz:.1f},{by - sz * 0.45:.1f} {bx + sz:.1f},{by + sz * 0.45:.1f} {bx:.1f},{by + sz:.1f}"
            parts.append(
                f'<polygon points="{top_pts}" fill="{PARCHMENT_CREAM}" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<polygon points="{left_pts}" fill="{BRONZE_WARM}" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<polygon points="{right_pts}" fill="{INK_EARTH}" stroke="{INK_SEPIA}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            parts.append(
                f'<line x1="{cx_v + math.cos(ang) * dist * 0.32:.1f}" y1="{cy_v + math.sin(ang) * dist * 0.28:.1f}" '
                f'x2="{bx:.1f}" y2="{by:.1f}" stroke="{GOLD_OCHRE}" stroke-width="1.5" stroke-dasharray="6 4" opacity="0.58"/>'
            )
    elif fx_name == "ukiyoe_brushwork_slash":
        mx = (x0_v + x1_v) * 0.5
        my = min(y0_v, y1_v) - r_base * 0.62
        for col, sw, op, dy_off in (
            (INK_INDIGO, max(12.0, min_dim * 0.036), 0.88, 4.0),
            (VERMILION, max(7.0, min_dim * 0.022), 0.82, 0.0),
            (SAFFRON_WARM, max(4.0, min_dim * 0.012), 0.88, -2.5),
            (GOLD_GLINT, max(2.0, min_dim * 0.005), 0.94, -3.5),
        ):
            parts.append(
                f'<path d="M {x0_v:.1f},{y0_v + dy_off:.1f} Q {mx:.1f},{my + dy_off:.1f} {x1_v:.1f},{y1_v + dy_off:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op}"/>'
            )
        for i in range(6):
            u = 0.18 + i * 0.13
            px = (1 - u) ** 2 * x0_v + 2 * (1 - u) * u * mx + u ** 2 * x1_v
            py = (1 - u) ** 2 * y0_v + 2 * (1 - u) * u * my + u ** 2 * y1_v + ((i % 2) * 2 - 1) * min_dim * 0.028
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{min_dim * 0.008:.1f}" '
                f'fill="{INK_INDIGO if i % 2 == 0 else CRIMSON_SILK}" fill-opacity="0.78"/>'
            )
    elif fx_name == "sakuga_polarity_impact_frame":
        parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{INK_PLUM}" fill-opacity="0.90"/>')
        pts = []
        for i in range(20):
            ang = (i / 20.0) * math.tau + phase * 0.35
            rad = r_base * (1.72 if i % 2 == 0 else 0.46)
            pts.append(f"{cx_v + math.cos(ang) * rad:.1f},{cy_v + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(pts)}" fill="{PARCHMENT_IVORY}" stroke="{VERMILION}" stroke-width="3.2" stroke-linejoin="miter"/>'
        )
        inner_pts = []
        for i in range(12):
            ang = (i / 12.0) * math.tau - phase * 0.45
            rad = r_base * (0.68 if i % 2 == 0 else 0.24)
            inner_pts.append(f"{cx_v + math.cos(ang) * rad:.1f},{cy_v + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(inner_pts)}" fill="{INK_INDIGO}" stroke="{GOLD_TEMPLE}" stroke-width="2.2"/>'
        )
    elif fx_name == "kaneda_light_trails":
        for idx_tr, (col, sw, bend, op) in enumerate(
            (
                (KUMKUM_RED, max(10.0, min_dim * 0.026), -0.45, 0.72),
                (VERMILION, max(7.0, min_dim * 0.018), -0.20, 0.84),
                (SAFFRON_WARM, max(5.0, min_dim * 0.012), 0.12, 0.88),
                (GOLD_GLINT, max(2.5, min_dim * 0.006), 0.34, 0.94),
            )
        ):
            ctrl_x = (x0_v + x1_v) * 0.5 + r_base * bend * 0.45
            ctrl_y = (y0_v + y1_v) * 0.5 + r_base * bend
            y_shift = (idx_tr - 1.5) * min_dim * 0.022
            parts.append(
                f'<path d="M {x0_v:.1f},{y0_v + y_shift:.1f} Q {ctrl_x:.1f},{ctrl_y + y_shift:.1f} {x1_v:.1f},{y1_v + y_shift * 0.5:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op}"/>'
            )
        parts.append(
            f'<circle cx="{x1_v:.1f}" cy="{y1_v:.1f}" r="{min_dim * 0.024:.1f}" '
            f'fill="{GOLD_GLINT}" stroke="{VERMILION}" stroke-width="2.2"/>'
        )
    elif fx_name == "domain_mandala_expansion":
        exp_r = r_base * (0.78 + 0.48 * phase)
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{exp_r * 1.12:.1f}" '
            f'fill="{ROYAL_INDIGO}" fill-opacity="0.24" stroke="{GOLD_TEMPLE}" stroke-width="3.0"/>'
        )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{exp_r * 0.84:.1f}" '
            f'fill="none" stroke="{SAFFRON_WARM}" stroke-width="2.4" stroke-dasharray="10 5"/>'
        )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{exp_r * 0.56:.1f}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="2.0"/>'
        )
        for i in range(12):
            ang = (i / 12.0) * math.tau + phase * 0.5
            x_a = cx_v + math.cos(ang) * exp_r * 0.56
            y_a = cy_v + math.sin(ang) * exp_r * 0.56
            x_b = cx_v + math.cos(ang) * exp_r * 1.12
            y_b = cy_v + math.sin(ang) * exp_r * 1.12
            parts.append(
                f'<line x1="{x_a:.1f}" y1="{y_a:.1f}" x2="{x_b:.1f}" y2="{y_b:.1f}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="1.8" opacity="0.82"/>'
            )
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{exp_r * 0.22:.1f}" '
            f'fill="{GOLD_GLINT}" fill-opacity="0.82" stroke="{INK_INDIGO}" stroke-width="2.0"/>'
        )
    else:
        parts.append(
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_base * 0.65:.1f}" '
            f'fill="{GOLD_TEMPLE}" fill-opacity="0.32" stroke="{INK_INDIGO}" stroke-width="2.5"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def _make_visual_fallback(fx_name: str) -> Callable[..., str]:
    """Create a named fallback visual FX callable that auto-upgrades if merged."""

    def _fallback(
        w: int = 1080,
        h: int = 1920,
        cx: Optional[float] = None,
        cy: Optional[float] = None,
        x0: Optional[float] = None,
        y0: Optional[float] = None,
        x1: Optional[float] = None,
        y1: Optional[float] = None,
        t: float = 0.5,
        **kwargs: Any,
    ) -> str:
        # Attempt late resolution in case the companion module was added to sys.path
        resolved = _try_resolve_companion_attr(fx_name)
        if resolved is not None and resolved is not _fallback:
            return _invoke_with_defaults(
                resolved,
                w=w,
                h=h,
                t=t,
                extra_kwargs={
                    k: v
                    for k, v in (
                        ("cx", cx),
                        ("cy", cy),
                        ("x0", x0),
                        ("y0", y0),
                        ("x1", x1),
                        ("y1", y1),
                    )
                    if v is not None
                },
                user_kwargs=kwargs,
            )
        return _fallback_visual_svg(
            fx_name, w=w, h=h, t=t, cx=cx, cy=cy, x0=x0, y0=y0, x1=x1, y1=y1
        )

    _fallback.__name__ = fx_name
    _fallback.__doc__ = f"Graceful warm-crayon fallback for ``{fx_name}``."
    _fallback._is_anime_fx_fallback = True  # type: ignore[attr-defined]
    return _fallback


# ---------------------------------------------------------------------------
# Universal FX Binder Graceful Fallbacks & Re-Exports (Kit v17.0.0)
# ---------------------------------------------------------------------------
_FALLBACK_ENTITY_FX_THEMES: Dict[str, Dict[str, Any]] = {
    "shiva": {
        "primary": DIVINE_BLUE,
        "accent": GOLD_TEMPLE,
        "ink": INK_INDIGO,
        "default_fx": ("aura_flame_ribbons", "divine_mandala_seal"),
    },
    "vishnu": {
        "primary": ROYAL_INDIGO,
        "accent": GOLD_BRIGHT,
        "ink": INK_INDIGO,
        "default_fx": ("cosmic_vishwaroopa_rings", "celestial_boon_rings"),
    },
    "devi": {
        "primary": VERMILION,
        "accent": GOLD_TEMPLE,
        "ink": INK_PLUM,
        "default_fx": ("divine_mandala_seal", "falling_petals"),
    },
    "krishna": {
        "primary": PEACOCK_TEAL,
        "accent": GOLD_BRIGHT,
        "ink": INK_INDIGO,
        "default_fx": ("celestial_boon_rings", "crayon_hand_boil_aura"),
    },
    "rama": {
        "primary": SAFFRON_WARM,
        "accent": GOLD_OCHRE,
        "ink": INK_SEPIA,
        "default_fx": ("astra_beam_clash", "sanctum_god_rays"),
    },
    "hanuman": {
        "primary": VERMILION,
        "accent": SAFFRON_WARM,
        "ink": INK_SEPIA,
        "default_fx": ("aura_flame_ribbons", "ground_shockwave_debris"),
    },
    "asura": {
        "primary": KUMKUM_RED,
        "accent": SHADOW_PLUM,
        "ink": INK_PLUM,
        "default_fx": ("asura_maya_mist", "battle_embers"),
    },
    "rishi": {
        "primary": SAFFRON_WARM,
        "accent": PARCHMENT_IVORY,
        "ink": INK_EARTH,
        "default_fx": ("celestial_boon_rings", "sanctum_god_rays"),
    },
    "default": {
        "primary": GOLD_TEMPLE,
        "accent": SAFFRON_WARM,
        "ink": INK_INDIGO,
        "default_fx": ("crayon_hand_boil_aura",),
    },
}


def _resolve_universal_binder_attr(attr_name: str) -> Optional[Any]:
    """Attempt lazy resolution of an attribute from ``universal_fx_binder``."""
    mod = _import_companion("universal_fx_binder")
    if mod is None:
        return None
    val = getattr(mod, attr_name, None)
    if val is not None:
        globals()[attr_name] = val
    return val


def _fallback_resolve_entity_anchors(
    entity: Any = None,
    *,
    w: int = 1080,
    h: int = 1920,
    cx: Optional[float] = None,
    cy: Optional[float] = None,
    bbox: Optional[Tuple[float, float, float, float]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Graceful fallback anchor resolver when ``universal_fx_binder`` is absent."""
    live = _resolve_universal_binder_attr("resolve_entity_anchors")
    if callable(live) and live is not _fallback_resolve_entity_anchors:
        return live(entity, w=w, h=h, cx=cx, cy=cy, bbox=bbox, **kwargs)

    if isinstance(entity, dict):
        if bbox is None and "bbox" in entity and isinstance(entity["bbox"], (tuple, list)) and len(entity["bbox"]) == 4:
            bx, by, bw, bh = entity["bbox"]
            bbox = (float(bx), float(by), float(bw), float(bh))
        if cx is None and "cx" in entity:
            cx = float(entity["cx"])
        if cy is None and "cy" in entity:
            cy = float(entity["cy"])

    if bbox is not None:
        bx, by, bw, bh = bbox
        acx = bx + bw * 0.5 if cx is None else float(cx)
        acy = by + bh * 0.5 if cy is None else float(cy)
    else:
        bw = w * 0.36
        bh = h * 0.56
        acx = w * 0.5 if cx is None else float(cx)
        acy = h * 0.52 if cy is None else float(cy)
        bx = acx - bw * 0.5
        by = acy - bh * 0.5

    return {
        "cx": round(acx, 2),
        "cy": round(acy, 2),
        "head": (round(acx, 2), round(by + bh * 0.14, 2)),
        "chest": (round(acx, 2), round(by + bh * 0.38, 2)),
        "feet": (round(acx, 2), round(by + bh * 0.96, 2)),
        "hand_l": (round(bx + bw * 0.14, 2), round(by + bh * 0.46, 2)),
        "hand_r": (round(bx + bw * 0.86, 2), round(by + bh * 0.46, 2)),
        "weapon": (round(bx + bw * 0.92, 2), round(by + bh * 0.34, 2)),
        "bbox": (round(bx, 2), round(by, 2), round(bw, 2), round(bh, 2)),
        "w": int(w),
        "h": int(h),
    }


def _fallback_attach_fx(
    entity_svg: str,
    fx_type: str,
    *,
    w: int = 1080,
    h: int = 1920,
    t: float = 0.5,
    layer: str = "over",
    clip_border: bool = True,
    **kwargs: Any,
) -> str:
    """Graceful fallback FX binder when ``universal_fx_binder`` is absent."""
    live = _resolve_universal_binder_attr("attach_fx")
    if callable(live) and live is not _fallback_attach_fx:
        return live(entity_svg, fx_type, w=w, h=h, t=t, layer=layer, clip_border=clip_border, **kwargs)

    fx_svg = render_anime_fx(fx_type, w=w, h=h, t=t, clip_border=clip_border, **kwargs)
    layer_norm = str(layer or "over").strip().lower()
    if layer_norm in ("under", "behind", "back", "bg"):
        inner = f"{fx_svg}\n{entity_svg}"
    else:
        inner = f"{entity_svg}\n{fx_svg}"
    return f'<g class="universal-fx-bound" data-fx="{html.escape(str(fx_type))}" data-layer="{html.escape(layer_norm)}">\n{inner}\n</g>'


def _fallback_attach_fx_stack(
    entity_svg: str,
    fx_specs: Sequence[Union[str, Dict[str, Any], Tuple[str, Dict[str, Any]]]],
    *,
    w: int = 1080,
    h: int = 1920,
    t: float = 0.5,
    clip_border: bool = True,
    **kwargs: Any,
) -> str:
    """Graceful fallback multi-FX stack binder when ``universal_fx_binder`` is absent."""
    live = _resolve_universal_binder_attr("attach_fx_stack")
    if callable(live) and live is not _fallback_attach_fx_stack:
        return live(entity_svg, fx_specs, w=w, h=h, t=t, clip_border=clip_border, **kwargs)

    under_layers: List[str] = []
    over_layers: List[str] = []
    for spec in fx_specs:
        spec_kwargs = dict(kwargs)
        layer = "over"
        if isinstance(spec, str):
            fx_name = spec
        elif isinstance(spec, dict):
            fx_name = str(spec.get("fx_type") or spec.get("fx") or spec.get("name") or "")
            layer = str(spec.get("layer", "over"))
            for k, v in spec.items():
                if k not in ("fx_type", "fx", "name", "layer"):
                    spec_kwargs[k] = v
        elif isinstance(spec, (tuple, list)) and len(spec) >= 1:
            fx_name = str(spec[0])
            if len(spec) >= 2 and isinstance(spec[1], dict):
                layer = str(spec[1].get("layer", "over"))
                for k, v in spec[1].items():
                    if k != "layer":
                        spec_kwargs[k] = v
        else:
            continue

        if not fx_name:
            continue
        rendered = render_anime_fx(fx_name, w=w, h=h, t=t, clip_border=clip_border, **spec_kwargs)
        if layer.strip().lower() in ("under", "behind", "back", "bg"):
            under_layers.append(rendered)
        else:
            over_layers.append(rendered)

    chunks = under_layers + [entity_svg] + over_layers
    return '<g class="universal-fx-stack">\n' + "\n".join(chunks) + "\n</g>"


# Module-level binder re-exports (overwritten with live symbols when merged)
ENTITY_FX_THEMES: Dict[str, Dict[str, Any]] = dict(_FALLBACK_ENTITY_FX_THEMES)
resolve_entity_anchors: Callable[..., Dict[str, Any]] = _fallback_resolve_entity_anchors
attach_fx: Callable[..., str] = _fallback_attach_fx
attach_fx_stack: Callable[..., str] = _fallback_attach_fx_stack


def _fallback_wrap_weapon_with_aura(
    weapon_svg: str,
    element: str = "agni_fire",
    weapon_shape: str = "sword",
    cx: float = 0.0,
    cy: float = 0.0,
    angle_deg: float = 0.0,
    length: float = 180.0,
    t: float = 0.5,
    intensity: float = 1.0,
    grainy: bool = True,
    uid: str = "wea",
) -> str:
    """Graceful fallback for ``wrap_weapon_with_aura`` when companion is absent."""
    mod = _import_companion("weapon_elemental_aura")
    live = getattr(mod, "wrap_weapon_with_aura", None) if mod is not None else None
    if callable(live) and live is not _fallback_wrap_weapon_with_aura:
        globals()["wrap_weapon_with_aura"] = live
        return live(
            weapon_svg,
            element=element,
            weapon_shape=weapon_shape,
            cx=cx,
            cy=cy,
            angle_deg=angle_deg,
            length=length,
            t=t,
            intensity=intensity,
            grainy=grainy,
            uid=uid,
        )
    aura_svg = render_anime_fx(
        "weapon_elemental_aura",
        cx=cx,
        cy=cy,
        t=t,
        element=element,
        weapon_shape=weapon_shape,
        angle_deg=angle_deg,
        length=length,
        intensity=intensity,
        grainy=grainy,
        uid=uid,
        clip_border=False,
    )
    return f'<g class="weapon-aura-wrapped">{aura_svg}{weapon_svg}</g>'


wrap_weapon_with_aura: Callable[..., str] = _fallback_wrap_weapon_with_aura


def _refresh_weapon_aura_exports() -> bool:
    """Bind live ``wrap_weapon_with_aura`` from ``weapon_elemental_aura`` if importable."""
    mod = _import_companion("weapon_elemental_aura")
    if mod is None:
        return False
    live_wrap = getattr(mod, "wrap_weapon_with_aura", None)
    if callable(live_wrap):
        globals()["wrap_weapon_with_aura"] = live_wrap
        return True
    return False


def _alloc_auto_fx_uid(prefix: str = "ws") -> str:
    """Allocate a monotonically increasing unique ID using ``_AUTO_FX_UID_SEQ``."""
    global _AUTO_FX_UID_SEQ
    _AUTO_FX_UID_SEQ += 1
    clean_prefix = "".join(ch for ch in str(prefix or "ws") if ch.isalnum() or ch in ("_", "-")) or "ws"
    return f"{clean_prefix}_{_AUTO_FX_UID_SEQ}"


def _fallback_weapon_summon_svg(
    *,
    weapon_name: str = "trishula",
    weapon_svg: str = "",
    cx: float = 540.0,
    cy: float = 960.0,
    t: float = 0.5,
    mode: str = "summon",
    style: str = "divine_gold_motes",
    scale: float = 1.0,
    angle_deg: float = 0.0,
    grainy: bool = True,
    uid: str = "",
) -> str:
    """Warm-crayon SVG fallback for weapon summon/dismiss when ``weapon_summon_fx`` is absent."""
    uid_clean = str(uid).strip() if uid else _alloc_auto_fx_uid("ws")
    s = max(0.25, float(scale))
    tt = max(0.0, min(1.0, float(t)))
    is_dismiss = str(mode or "summon").strip().lower() == "dismiss"
    prog = 1.0 - tt if is_dismiss else tt
    burst = math.sin(prog * math.pi)
    r_outer = (56.0 + 34.0 * burst) * s
    r_inner = (26.0 + 18.0 * prog) * s

    style_key = str(style or "divine_gold_motes").strip().lower()
    if "asura" in style_key or "maya" in style_key:
        ring_col, mote_col, core_col = SHADOW_PLUM, KUMKUM_RED, DUSK_CORAL
    elif "agni" in style_key or "fire" in style_key or "flame" in style_key:
        ring_col, mote_col, core_col = VERMILION, SAFFRON_WARM, GOLD_GLINT
    elif "shiva" in style_key or "ash" in style_key or "vibhuti" in style_key:
        ring_col, mote_col, core_col = ROYAL_INDIGO, GOLD_TEMPLE, WARM_PAPER_GLOW
    else:
        ring_col, mote_col, core_col = GOLD_TEMPLE, SAFFRON_WARM, GOLD_GLINT

    grad_id = f"ws-glow-{uid_clean}"
    dash_attr = f' stroke-dasharray="{8.0 * s:.1f} {4.0 * s:.1f}"' if grainy else ""
    parts: List[str] = [
        f'<g class="weapon-summon-fallback" data-fx="weapon_summon_effect" '
        f'data-weapon="{html.escape(str(weapon_name))}" data-mode="{html.escape(str(mode))}" '
        f'data-style="{html.escape(str(style))}" data-uid="{html.escape(uid_clean)}" data-fallback="true">',
        f'  <defs>',
        f'    <radialGradient id="{grad_id}" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{core_col}" stop-opacity="{0.65 * max(0.25, burst):.2f}"/>',
        f'      <stop offset="62%" stop-color="{ring_col}" stop-opacity="{0.30 * max(0.2, burst):.2f}"/>',
        f'      <stop offset="100%" stop-color="{ring_col}" stop-opacity="0.0"/>',
        f'    </radialGradient>',
        f'  </defs>',
        f'  <g transform="translate({float(cx):.2f},{float(cy):.2f}) rotate({float(angle_deg):.2f})">',
        f'    <circle cx="0" cy="0" r="{r_outer:.1f}" fill="url(#{grad_id})"/>',
        f'    <circle cx="0" cy="0" r="{r_inner:.1f}" fill="none" stroke="{ring_col}" '
        f'stroke-width="{2.8 * s:.1f}"{dash_attr} opacity="{0.82 * max(0.25, burst):.2f}"/>',
    ]
    for i in range(10):
        ang = (i / 10.0) * math.tau + tt * 1.4
        dist = r_outer * (0.45 + 0.50 * ((i * 3) % 4) / 3.0)
        mx = math.cos(ang) * dist
        my = math.sin(ang) * dist
        mr = (3.2 + (i % 3) * 1.6) * s
        col = mote_col if i % 2 == 0 else core_col
        parts.append(
            f'    <circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
            f'fill="{col}" stroke="{INK_INDIGO}" stroke-width="{0.9 * s:.1f}" '
            f'opacity="{0.85 * max(0.25, burst):.2f}"/>'
        )
    if weapon_svg:
        parts.append(f'    <g opacity="{max(0.15, prog):.2f}">{weapon_svg}</g>')
    else:
        # Minimal warm-crayon weapon silhouette crest during materialization
        shaft_h = 72.0 * s * max(0.25, prog)
        parts.append(
            f'    <line x1="0" y1="{shaft_h * 0.6:.1f}" x2="0" y2="{-shaft_h * 0.6:.1f}" '
            f'stroke="{INK_SEPIA}" stroke-width="{4.2 * s:.1f}" stroke-linecap="round" '
            f'opacity="{max(0.2, prog):.2f}"/>'
        )
        parts.append(
            f'    <line x1="0" y1="{shaft_h * 0.58:.1f}" x2="0" y2="{-shaft_h * 0.58:.1f}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="{2.2 * s:.1f}" stroke-linecap="round" '
            f'opacity="{max(0.2, prog):.2f}"/>'
        )
    parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


def _fallback_summon_weapon_by_name(
    weapon_name: str = "trishula",
    cx: float = 540.0,
    cy: float = 960.0,
    t: float = 0.5,
    mode: str = "summon",
    style: str = "divine_gold_motes",
    scale: float = 1.0,
    angle_deg: float = 0.0,
    grainy: bool = True,
    uid: str = "",
    **kwargs: Any,
) -> str:
    """Graceful fallback for ``summon_weapon_by_name`` when ``weapon_summon_fx`` is absent."""
    resolved_weapon = kwargs.get("weapon") or weapon_name or "trishula"
    live = _try_resolve_companion_attr("weapon_summon_effect")
    if callable(live) and live is not _fallback_summon_weapon_by_name:
        _refresh_weapon_summon_exports()
        w_val = int(kwargs.get("w", 1080))
        h_val = int(kwargs.get("h", 1920))
        uid_val = uid if uid else _alloc_auto_fx_uid("ws")
        call_kw = dict(kwargs)
        call_kw.update(
            {
                "weapon_name": resolved_weapon,
                "weapon": resolved_weapon,
                "cx": cx,
                "cy": cy,
                "t": t,
                "mode": mode,
                "style": style,
                "scale": scale,
                "angle_deg": angle_deg,
                "grainy": grainy,
                "uid": uid_val,
            }
        )
        return str(_invoke_with_defaults(live, w=w_val, h=h_val, t=float(t), user_kwargs=call_kw))

    return _fallback_weapon_summon_svg(
        weapon_name=str(resolved_weapon),
        cx=cx,
        cy=cy,
        t=t,
        mode=mode,
        style=style,
        scale=scale,
        angle_deg=angle_deg,
        grainy=grainy,
        uid=uid,
    )


def _fallback_render_weapon_summon_effect(
    weapon_svg: str = "",
    cx: float = 540.0,
    cy: float = 960.0,
    t: float = 0.5,
    mode: str = "summon",
    style: str = "divine_gold_motes",
    scale: float = 1.0,
    angle_deg: float = 0.0,
    grainy: bool = True,
    uid: str = "",
    **kwargs: Any,
) -> str:
    """Graceful fallback for ``render_weapon_summon_effect`` when ``weapon_summon_fx`` is absent."""
    mod = _import_companion("weapon_summon_fx")
    live = getattr(mod, "render_weapon_summon_effect", None) if mod is not None else None
    if callable(live) and live is not _fallback_render_weapon_summon_effect:
        globals()["render_weapon_summon_effect"] = live
        w_val = int(kwargs.get("w", 1080))
        h_val = int(kwargs.get("h", 1920))
        uid_val = uid if uid else _alloc_auto_fx_uid("ws")
        call_kw = dict(kwargs)
        call_kw.update(
            {
                "weapon_svg": weapon_svg,
                "cx": cx,
                "cy": cy,
                "t": t,
                "mode": mode,
                "style": style,
                "scale": scale,
                "angle_deg": angle_deg,
                "grainy": grainy,
                "uid": uid_val,
            }
        )
        return str(_invoke_with_defaults(live, w=w_val, h=h_val, t=float(t), user_kwargs=call_kw))

    return _fallback_weapon_summon_svg(
        weapon_name=str(kwargs.get("weapon_name") or kwargs.get("weapon") or "weapon"),
        weapon_svg=str(weapon_svg or ""),
        cx=cx,
        cy=cy,
        t=t,
        mode=mode,
        style=style,
        scale=scale,
        angle_deg=angle_deg,
        grainy=grainy,
        uid=uid,
    )


summon_weapon_by_name: Callable[..., str] = _fallback_summon_weapon_by_name
render_weapon_summon_effect: Callable[..., str] = _fallback_render_weapon_summon_effect


def _refresh_weapon_summon_exports() -> bool:
    """Bind live ``render_weapon_summon_effect`` and ``summon_weapon_by_name`` from ``weapon_summon_fx`` if importable."""
    mod = _import_companion("weapon_summon_fx")
    if mod is None:
        return False
    bound = False
    for attr_name in ("render_weapon_summon_effect", "summon_weapon_by_name"):
        live_fn = getattr(mod, attr_name, None)
        if callable(live_fn):
            globals()[attr_name] = live_fn
            bound = True
    return bound


def _refresh_universal_binder_exports() -> bool:
    """Bind live exports from ``universal_fx_binder`` if importable."""
    mod = _import_companion("universal_fx_binder")
    if mod is None:
        return False
    bound_any = False
    for name, fallback_val in (
        ("attach_fx", _fallback_attach_fx),
        ("attach_fx_stack", _fallback_attach_fx_stack),
        ("resolve_entity_anchors", _fallback_resolve_entity_anchors),
        ("ENTITY_FX_THEMES", _FALLBACK_ENTITY_FX_THEMES),
    ):
        live_val = getattr(mod, name, None)
        if live_val is not None:
            globals()[name] = live_val
            bound_any = True
        elif name not in globals():
            globals()[name] = fallback_val
    return bound_any


# ---------------------------------------------------------------------------
# Dynamic Companion Resolution & Registry Construction
# ---------------------------------------------------------------------------
ANIME_FX_REGISTRY: Dict[str, Dict[str, Any]] = {}
ANIME_FX_TIMING: Dict[str, Dict[str, Any]] = {}

_MANIFEST_BY_KEY: Dict[str, Tuple[str, str, str, str, str, str]] = {
    row[0]: row for row in _FX_MANIFEST
}


def _import_companion(module_name: str) -> Optional[Any]:
    """Import a companion module safely without raising ImportError."""
    try:
        return importlib.import_module(module_name)
    except Exception:
        return None


def _try_resolve_companion_attr(registry_key: str) -> Optional[Callable[..., Any]]:
    """Try resolving the live function for a built-in FX key and sync registry."""
    meta = _MANIFEST_BY_KEY.get(registry_key)
    if meta is None:
        return None
    _, module_name, attr_name, _, kind, _ = meta
    mod = _import_companion(module_name)
    if mod is None:
        return None
    fn = getattr(mod, attr_name, None)
    if not callable(fn):
        return None

    # Update live registry and module-level re-export
    if registry_key in ANIME_FX_REGISTRY and not ANIME_FX_REGISTRY[registry_key].get("is_custom"):
        ANIME_FX_REGISTRY[registry_key]["fn"] = fn
        ANIME_FX_REGISTRY[registry_key]["available"] = True
    if kind == "timing" and registry_key in ANIME_FX_TIMING:
        ANIME_FX_TIMING[registry_key]["fn"] = fn
        ANIME_FX_TIMING[registry_key]["available"] = True
    globals()[attr_name] = fn
    return fn


def refresh_anime_fx_registry() -> Dict[str, bool]:
    """Re-scan companion modules and bind live functions where available.

    Returns a mapping of ``{registry_key: is_live_companion}``.
    """
    status: Dict[str, bool] = {}
    for key, module_name, attr_name, category, kind, desc in _FX_MANIFEST:
        existing = ANIME_FX_REGISTRY.get(key)
        if existing is not None and existing.get("is_custom"):
            status[key] = True
            continue

        mod = _import_companion(module_name)
        live_fn = getattr(mod, attr_name, None) if mod is not None else None
        is_live = callable(live_fn)

        if is_live:
            fn = live_fn
        elif key == "hit_stop":
            fn = _fallback_hit_stop_schedule
        elif key == "impact_shake":
            fn = _fallback_impact_shake_offset
        elif key == "weapon_summon_effect":
            fn = _fallback_summon_weapon_by_name
        else:
            fn = _make_visual_fallback(key)

        entry: Dict[str, Any] = {
            "name": key,
            "fn": fn,
            "module": module_name,
            "attr": attr_name,
            "category": category,
            "kind": kind,
            "description": desc,
            "available": is_live,
            "is_custom": False,
        }
        ANIME_FX_REGISTRY[key] = entry
        if kind == "timing":
            ANIME_FX_TIMING[key] = entry

        globals()[attr_name] = fn
        status[key] = is_live

    _refresh_universal_binder_exports()
    _refresh_weapon_aura_exports()
    _refresh_weapon_summon_exports()
    return status


# Initialize registry and top-level re-exports at import time
refresh_anime_fx_registry()


# ---------------------------------------------------------------------------
# Public Registry API
# ---------------------------------------------------------------------------
def list_anime_fx(*, include_timing: bool = False) -> List[str]:
    """Return a sorted list of registered visual anime FX names.

    Set ``include_timing=True`` to also include timing/camera utilities
    (``hit_stop``, ``impact_shake``).
    """
    return sorted(
        name
        for name, meta in ANIME_FX_REGISTRY.items()
        if include_timing or meta.get("kind", "visual") == "visual"
    )


def list_timing_fx() -> List[str]:
    """Return a sorted list of registered timing/camera-shake utilities."""
    return sorted(ANIME_FX_TIMING.keys())


def register_anime_fx(
    name: str,
    fn: Callable[..., str],
    *,
    category: str = "custom",
    description: str = "",
    overwrite: bool = True,
) -> Callable[..., str]:
    """Register a custom anime FX renderer at runtime.

    Parameters
    ----------
    name:
        Unique registry key (e.g. ``"celestial_lotus_burst"``).
    fn:
        Callable returning an SVG fragment string.
    category:
        Logical category label (default ``"custom"``).
    description:
        Optional one-line description for catalogs and introspection.
    overwrite:
        If ``False`` and ``name`` is already registered, raises ``ValueError``.

    Returns
    -------
    Callable[..., str]
        The registered callable ``fn`` (supports decorator-style chaining).
    """
    clean_name = str(name).strip()
    if not clean_name:
        raise ValueError("Anime FX name must be a non-empty string.")
    if not callable(fn):
        raise TypeError(f"Anime FX '{clean_name}' must be callable, got {type(fn).__name__}.")
    if clean_name in ANIME_FX_REGISTRY and not overwrite:
        raise ValueError(f"Anime FX '{clean_name}' is already registered (set overwrite=True to replace).")

    doc_summary = description.strip()
    if not doc_summary:
        raw_doc = inspect.getdoc(fn) or ""
        doc_summary = raw_doc.splitlines()[0].strip() if raw_doc else f"Custom anime FX '{clean_name}'."

    ANIME_FX_REGISTRY[clean_name] = {
        "name": clean_name,
        "fn": fn,
        "module": getattr(fn, "__module__", "custom"),
        "attr": getattr(fn, "__name__", clean_name),
        "category": str(category or "custom").strip(),
        "kind": "visual",
        "description": doc_summary,
        "available": True,
        "is_custom": True,
    }
    return fn


def get_anime_fx(name: str) -> Optional[Callable[..., str]]:
    """Return the registered callable for ``name``, or ``None`` if not found."""
    clean_name = str(name).strip()
    entry = ANIME_FX_REGISTRY.get(clean_name)
    if entry is None:
        return None
    if not entry.get("is_custom") and not entry.get("available"):
        _try_resolve_companion_attr(clean_name)
        entry = ANIME_FX_REGISTRY.get(clean_name)
    return entry["fn"] if entry is not None else None


# ---------------------------------------------------------------------------
# Signature-Aware Dispatcher & Border-Safe Clipping
# ---------------------------------------------------------------------------
def _sanitize_t(val: Any) -> float:
    """Sanitize animation time t: 0.0 for NaN/-Inf, 1.0 for +Inf, finite float otherwise."""
    try:
        tf = float(val)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(tf):
        return 1.0 if tf > 0.0 else 0.0
    return tf


def _invoke_with_defaults(
    fn: Callable[..., Any],
    *,
    w: int,
    h: int,
    t: float,
    extra_kwargs: Optional[Dict[str, Any]] = None,
    user_kwargs: Optional[Dict[str, Any]] = None,
) -> Any:
    """Inspect ``fn`` via ``inspect.signature`` and call with safe defaults."""
    sig = inspect.signature(fn)
    params = sig.parameters
    accepts_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    min_dim = float(min(w, h))
    t_safe = _sanitize_t(t)

    base_defaults: Dict[str, Any] = {
        "w": w,
        "h": h,
        "frame_w": w,
        "frame_h": h,
        "cx": w * 0.5,
        "cy": h * 0.48,
        "x": w * 0.5,
        "y": h * 0.48,
        "x0": w * 0.2,
        "y0": h * 0.35,
        "x1": w * 0.8,
        "y1": h * 0.58,
        "start_x": w * 0.2,
        "start_y": h * 0.35,
        "end_x": w * 0.8,
        "end_y": h * 0.58,
        "t": t_safe,
        "progress": t_safe,
        "phase": t_safe,
    }
    required_fallbacks: Dict[str, Any] = {
        "r": min_dim * 0.26,
        "radius": min_dim * 0.26,
        "rx": min_dim * 0.28,
        "ry": min_dim * 0.22,
        "size": min_dim * 0.26,
        "beam_w": max(24.0, min_dim * 0.24),
        "beam_h": float(h),
        "top_y": 0.0,
        "bottom_y": float(h),
        "ground_y": h * 0.72,
        "gy": h * 0.72,
        "ax": w * 0.14,
        "ay": h * 0.54,
        "bx": w * 0.86,
        "by": h * 0.46,
        "left_x": w * 0.14,
        "left_y": h * 0.54,
        "right_x": w * 0.86,
        "right_y": h * 0.46,
        "scale": 1.0,
        "intensity": 0.85,
        "opacity": 0.85,
        "seed": 17,
        "frame_idx": int(round(t_safe * 24)),
        "emote": "shock",
        "theme": "divine",
        "color": GOLD_TEMPLE,
        "tint": SAFFRON_WARM,
        "count": 8,
        "rings": 4,
        "layers": 3,
        "weapon_name": "trishula",
        "weapon": "trishula",
        "mode": "summon",
        "style": "divine_gold_motes",
        "angle_deg": 0.0,
        "grainy": True,
    }

    merged_user: Dict[str, Any] = {}
    if extra_kwargs:
        merged_user.update(extra_kwargs)
    if user_kwargs:
        for _uk, _uv in user_kwargs.items():
            if _uv is not None or _uk not in merged_user:
                merged_user[_uk] = _uv
    for _tk in ("t", "progress", "phase"):
        if _tk in merged_user:
            merged_user[_tk] = _sanitize_t(merged_user[_tk])

    pos_args: List[Any] = []
    kw_args: Dict[str, Any] = {}

    for pname, param in params.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue

        if pname in merged_user:
            val = merged_user[pname]
        elif pname in base_defaults:
            val = base_defaults[pname]
        elif pname in ("width", "height") and (
            param.default is inspect.Parameter.empty or param.default is None
        ):
            val = w if pname == "width" else h
        elif param.default is inspect.Parameter.empty and pname in required_fallbacks:
            val = required_fallbacks[pname]
        else:
            continue

        if param.kind == inspect.Parameter.POSITIONAL_ONLY:
            pos_args.append(val)
        else:
            kw_args[pname] = val

    if accepts_varkw:
        for k, v in merged_user.items():
            if k not in kw_args:
                kw_args[k] = v

    return fn(*pos_args, **kw_args)


def _wrap_border_clip(svg_fragment: str, fx_type: str, w: int, h: int) -> str:
    """Wrap an SVG fragment in a strict ``0..w, 0..h`` ``<clipPath>``."""
    w = max(1, int(w))
    h = max(1, int(h))
    slug = "".join(ch if ch.isalnum() else "-" for ch in fx_type.lower()).strip("-") or "fx"
    clip_id = f"anime-fx-clip-{slug}-{next(_CLIP_COUNTER)}"
    return (
        f'<g class="anime-fx-layer" data-fx="{html.escape(fx_type)}">\n'
        f"  <defs>\n"
        f'    <clipPath id="{clip_id}">\n'
        f'      <rect x="0" y="0" width="{w}" height="{h}"/>\n'
        f"    </clipPath>\n"
        f"  </defs>\n"
        f'  <g clip-path="url(#{clip_id})">\n'
        f"{svg_fragment}\n"
        f"  </g>\n"
        f"</g>"
    )


def _render_timing_fx_svg(fx_type: str, w: int, h: int, t: float) -> str:
    """Render a warm-crayon SVG diagram for ``hit_stop`` / ``impact_shake``."""
    hs_fn = get_anime_fx("hit_stop") or _fallback_hit_stop_schedule
    sh_fn = get_anime_fx("impact_shake") or _fallback_impact_shake_offset

    # Safely probe shake curve across 12 samples
    pts: List[str] = []
    pad_x = w * 0.1
    plot_w = w * 0.8
    mid_y = h * 0.56
    amp_y = h * 0.22
    for i in range(13):
        u = i / 12.0
        try:
            res = _invoke_with_defaults(sh_fn, w=w, h=h, t=u)
            if isinstance(res, (tuple, list)) and len(res) >= 2:
                dy = float(res[1])
            elif isinstance(res, dict):
                dy = float(res.get("dy", res.get("y", 0.0)))
            else:
                dy = 0.0
        except Exception:
            _, dy = _fallback_impact_shake_offset(u)
        norm_y = max(-1.0, min(1.0, dy / 18.0))
        px = pad_x + plot_w * u
        py = mid_y - norm_y * amp_y
        pts.append(f"{px:.1f},{py:.1f}")

    # Safely probe hit-stop schedule
    try:
        hs_res = _invoke_with_defaults(hs_fn, w=w, h=h, t=t)
        bar_count = len(hs_res) if isinstance(hs_res, (list, tuple)) and hs_res else 12
    except Exception:
        bar_count = 12
    bar_count = max(6, min(18, bar_count))

    parts: List[str] = [f'<g class="anime-fx-timing-viz" data-fx="{html.escape(fx_type)}">']
    parts.append(
        f'<line x1="{pad_x:.1f}" y1="{mid_y:.1f}" x2="{pad_x + plot_w:.1f}" y2="{mid_y:.1f}" '
        f'stroke="{INK_EARTH}" stroke-width="1.4" stroke-dasharray="5 4" opacity="0.7"/>'
    )
    parts.append(
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{VERMILION}" '
        f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Hit-stop frame cadence strip along top
    strip_y = h * 0.16
    strip_h = h * 0.13
    gap = 3.0
    bw = (plot_w - gap * (bar_count - 1)) / float(bar_count)
    hold_start = bar_count // 3
    for i in range(bar_count):
        bx = pad_x + i * (bw + gap)
        is_hold = hold_start <= i < hold_start + 3
        fill = GOLD_TEMPLE if is_hold else ROYAL_INDIGO
        op = "0.92" if is_hold else "0.52"
        parts.append(
            f'<rect x="{bx:.1f}" y="{strip_y:.1f}" width="{max(2.0, bw):.1f}" height="{strip_h:.1f}" '
            f'rx="2.5" fill="{fill}" fill-opacity="{op}" stroke="{INK_INDIGO}" stroke-width="1.1"/>'
        )

    # Current t marker
    t_safe = _sanitize_t(t)
    tx = pad_x + plot_w * max(0.0, min(1.0, t_safe))
    parts.append(
        f'<line x1="{tx:.1f}" y1="{strip_y:.1f}" x2="{tx:.1f}" y2="{h * 0.86:.1f}" '
        f'stroke="{KUMKUM_RED}" stroke-width="1.8" stroke-dasharray="4 3"/>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def _per_fx_default_kwargs(
    fx_type: str,
    w: int,
    h: int,
    user_kwargs: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Return sensible effect-specific defaults for dispatch without overriding user kwargs."""
    if fx_type == "dash_afterimage":
        uk = user_kwargs or {}
        cx_val = float(uk["cx"]) if uk.get("cx") is not None else w * 0.5
        cy_val = float(uk["cy"]) if uk.get("cy") is not None else h * 0.45
        raw_facing = uk.get("facing", 1)
        facing_sign = -1 if (raw_facing is not None and int(raw_facing) < 0) else 1
        dx_val = float(uk["dx"]) if uk.get("dx") is not None else (-36.0 * facing_sign)
        return {
            "actor_svg": (
                f'<g><ellipse cx="{cx_val:.1f}" cy="{cy_val:.1f}" rx="{max(22, int(w * 0.05))}" '
                f'ry="{max(52, int(h * 0.12))}" fill="#d99b38" stroke="#2a1f45" stroke-width="3"/></g>'
            ),
            "dx": dx_val,
        }
    if fx_type == "astra_beam_clash":
        return {
            "x0": w * 0.14,
            "y0": h * 0.54,
            "x1": w * 0.86,
            "y1": h * 0.46,
        }
    if fx_type == "divine_teleport_beam":
        return {
            "cx": w * 0.5,
            "cy": h * 0.5,
            "h": h,
        }
    if fx_type in (
        "crayon_hand_boil_aura",
        "crayon_scribble_cloud",
        "celestial_boon_rings",
        "cosmic_vishwaroopa_rings",
    ):
        return {
            "cx": w * 0.5,
            "cy": h * 0.5,
        }
    if fx_type == "crayon_chalk_dust_puff":
        return {
            "cx": w * 0.5,
            "cy": h * 0.6,
        }
    if fx_type == "crayon_emote_pop":
        return {
            "cx": w * 0.5,
            "cy": h * 0.46,
        }
    if fx_type == "weapon_elemental_aura":
        return {
            "cx": w * 0.5,
            "cy": h * 0.5,
            "length": min(w, h) * 0.56,
        }
    if fx_type == "weapon_summon_effect":
        return {
            "weapon_name": "trishula",
            "weapon": "trishula",
            "cx": w * 0.5,
            "cy": h * 0.5,
            "mode": "summon",
            "style": "divine_gold_motes",
            "scale": max(0.45, min(w, h) / 640.0),
            "angle_deg": 0.0,
            "grainy": True,
        }
    if fx_type == "yutapon_debris_cubes":
        return {
            "cx": w * 0.5,
            "cy": h * 0.58,
        }
    if fx_type == "ukiyoe_brushwork_slash":
        return {
            "cx": w * 0.5,
            "cy": h * 0.5,
            "radius": min(w * 0.25, h * 0.34),
            "angle_deg": -25.0,
        }
    if fx_type in ("sakuga_polarity_impact_frame", "domain_mandala_expansion"):
        return {
            "cx": w * 0.5,
            "cy": h * 0.48,
        }
    if fx_type == "kaneda_light_trails":
        return {
            "start_xy": (w * 0.14, h * 0.70),
            "end_xy": (w * 0.86, h * 0.30),
        }
    return {}


def render_anime_fx(
    fx_type: str,
    w: int = 1080,
    h: int = 1920,
    t: float = 0.5,
    *,
    clip_border: bool = True,
    **kwargs: Any,
) -> str:
    """Unified border-safe dispatcher for any registered anime FX (all 34 effects).

    Inspects the target FX function's signature via ``inspect.signature``,
    supplies sensible defaults for ``(w, h, cx, cy, x0, y0, x1, y1, t)`` and
    per-effect geometry (such as ``dash_afterimage`` ``actor_svg``,
    ``astra_beam_clash`` endpoints, and ``divine_teleport_beam`` pillar bounds),
    filters unrecognized kwargs safely, and optionally wraps the output in a
    border-safe ``<clipPath>`` (``0..w, 0..h``).
    """
    clean_type = str(fx_type).strip()
    entry = ANIME_FX_REGISTRY.get(clean_type)
    if entry is None:
        available = ", ".join(list_anime_fx(include_timing=True))
        raise KeyError(f"Unknown anime FX '{clean_type}'. Registered FX: {available}")

    if not entry.get("is_custom") and not entry.get("available"):
        _try_resolve_companion_attr(clean_type)
        entry = ANIME_FX_REGISTRY[clean_type]

    wi = int(w)
    hi = int(h)
    tf = _sanitize_t(t)
    fx_defaults = _per_fx_default_kwargs(clean_type, wi, hi, user_kwargs=kwargs)

    if entry.get("kind") == "timing":
        svg_out = _render_timing_fx_svg(clean_type, wi, hi, tf)
    else:
        fn = entry["fn"]
        global _AUTO_FX_UID_SEQ
        if 'uid' not in kwargs or not kwargs.get('uid'):
            _AUTO_FX_UID_SEQ += 1
            kwargs = dict(kwargs)
            kwargs['uid'] = f'{clean_type[:4]}_{_AUTO_FX_UID_SEQ}'
        if clean_type == "weapon_summon_effect":
            kwargs = dict(kwargs)
            if "weapon" in kwargs and kwargs.get("weapon") is not None and not kwargs.get("weapon_name"):
                kwargs["weapon_name"] = kwargs["weapon"]
            elif "weapon_name" in kwargs and kwargs.get("weapon_name") is not None and not kwargs.get("weapon"):
                kwargs["weapon"] = kwargs["weapon_name"]
        raw = _invoke_with_defaults(
            fn,
            w=wi,
            h=hi,
            t=tf,
            extra_kwargs=fx_defaults,
            user_kwargs=kwargs,
        )
        svg_out = raw if isinstance(raw, str) else str(raw)

    if clip_border:
        return _wrap_border_clip(svg_out, clean_type, wi, hi)
    return svg_out


# ---------------------------------------------------------------------------
# Labeled Catalog Sheet Renderers (v16 4x4 + v17 5x2)
# ---------------------------------------------------------------------------
_CATEGORY_BADGE_COLORS: Dict[str, str] = {
    "impact": KUMKUM_RED,
    "divine": GOLD_DEEP,
    "framing": ROYAL_INDIGO,
    "timing": INK_EARTH,
    "crayon_grain": BRONZE_WARM,
    "cosmic": SHADOW_PLUM,
    "weapon_aura": SAFFRON_WARM,
    "weapon_summon": GOLD_OCHRE,
    "sakuga": VERMILION,
    "custom": PEACOCK_TEAL,
}


def _render_fx_grid_sheet(
    catalog_items: Sequence[Tuple[str, str, str]],
    *,
    w: int,
    h: int,
    cols: int,
    rows: int,
    title: str,
    subtitle: str,
) -> str:
    """Shared warm-crayon parchment card grid renderer for FX catalog sheets."""
    margin_x = max(28, int(w * 0.025))
    header_h = max(84, int(h * 0.075))
    margin_bottom = max(24, int(h * 0.022))
    gap_x = max(18, int(w * 0.014))
    gap_y = max(18, int(h * 0.016))

    grid_w = w - 2 * margin_x
    grid_h = h - header_h - margin_bottom
    card_w = (grid_w - gap_x * (cols - 1)) / float(cols)
    card_h = (grid_h - gap_y * (rows - 1)) / float(rows)

    label_h = max(44.0, min(68.0, card_h * 0.19))
    pad_inner = 10.0
    prev_w = max(80, int(card_w - 2 * pad_inner))
    prev_h = max(60, int(card_h - label_h - 2 * pad_inner))

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="12" '
        f'fill="none" stroke="{INK_INDIGO}" stroke-width="3"/>',
        f'  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="8" '
        f'fill="none" stroke="{GOLD_OCHRE}" stroke-width="1.4"/>',
        # Header banner
        f'  <text x="{margin_x}" y="{int(header_h * 0.52)}" '
        f'font-family="Georgia, serif" font-size="{max(22, int(h * 0.024))}" font-weight="700" '
        f'fill="{INK_INDIGO}">{html.escape(title)}</text>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.80)}" '
        f'font-family="sans-serif" font-size="{max(12, int(h * 0.0115))}" '
        f'fill="{INK_EARTH}">{html.escape(subtitle)}</text>',
        f'  <line x1="{margin_x}" y1="{header_h - 8}" x2="{w - margin_x}" y2="{header_h - 8}" '
        f'stroke="{GOLD_OCHRE}" stroke-width="2"/>',
    ]

    for idx, (fx_key, category, label_text) in enumerate(catalog_items):
        r_idx = idx // cols
        c_idx = idx % cols
        cx = margin_x + c_idx * (card_w + gap_x)
        cy = header_h + r_idx * (card_h + gap_y)
        vx = cx + pad_inner
        vy = cy + pad_inner
        badge_col = _CATEGORY_BADGE_COLORS.get(category, INK_INDIGO)
        is_live = bool(ANIME_FX_REGISTRY.get(fx_key, {}).get("available", False))
        mode_tag = "LIVE" if is_live else "PREVIEW"

        fx_svg = render_anime_fx(fx_key, w=prev_w, h=prev_h, t=0.5, clip_border=True)

        parts.append(f'  <g class="fx-catalog-card" data-fx="{html.escape(fx_key)}">')
        # Warm parchment card body with #2a1f45 border
        parts.append(
            f'    <rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="10" '
            f'fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.5"/>'
        )
        # Inner preview frame
        parts.append(
            f'    <rect x="{vx:.1f}" y="{vy:.1f}" width="{prev_w}" height="{prev_h}" rx="6" '
            f'fill="{PARCHMENT_IVORY}" stroke="{GOLD_OCHRE}" stroke-width="1.2"/>'
        )
        # Dispatched FX content translated into preview box
        parts.append(f'    <g transform="translate({vx:.1f},{vy:.1f})">')
        parts.append(fx_svg)
        parts.append("    </g>")
        # Label footer strip
        strip_y = cy + card_h - label_h
        parts.append(
            f'    <rect x="{cx + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" '
            f'rx="7" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{cx + 2:.1f}" y1="{strip_y:.1f}" x2="{cx + card_w - 2:.1f}" y2="{strip_y:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.2" opacity="0.45"/>'
        )
        # Number badge
        parts.append(
            f'    <rect x="{cx + 10:.1f}" y="{strip_y + 9:.1f}" width="32" height="24" rx="5" '
            f'fill="{badge_col}"/>'
        )
        parts.append(
            f'    <text x="{cx + 26:.1f}" y="{strip_y + 25.5:.1f}" text-anchor="middle" '
            f'font-family="monospace" font-size="13" font-weight="700" '
            f'fill="{WARM_PAPER_GLOW}">{idx + 1:02d}</text>'
        )
        # Effect name + category/mode subtitle
        name_font = 13 if len(label_text) > 22 else 14
        parts.append(
            f'    <text x="{cx + 50:.1f}" y="{strip_y + 21:.1f}" '
            f'font-family="sans-serif" font-size="{name_font}" font-weight="700" '
            f'fill="{INK_INDIGO}">{html.escape(label_text)}</text>'
        )
        parts.append(
            f'    <text x="{cx + 50:.1f}" y="{strip_y + 37:.1f}" '
            f'font-family="sans-serif" font-size="10.5" '
            f'fill="{INK_EARTH}">{html.escape(category.upper())} • {mode_tag}</text>'
        )
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)


def render_anime_fx_sheet(w: int = 1920, h: int = 1440) -> str:
    """Render the complete 4x4 labeled catalog SVG of the 16 core anime FX.

    Preserved 100% backward-compatible with Kit v16.0.0: 15 core visual FX
    (impact, divine, framing) plus the combined timing card on warm parchment
    cards (``#f4ead6`` fill, ``#2a1f45`` border).
    """
    refresh_anime_fx_registry()

    core_categories = ("impact", "divine", "framing")
    canonical_visual = [
        row[0]
        for row in _FX_MANIFEST
        if row[4] == "visual" and row[3] in core_categories
    ]
    catalog_items: List[Tuple[str, str, str]] = []
    for key in canonical_visual:
        meta = ANIME_FX_REGISTRY[key]
        catalog_items.append((key, meta["category"], key))
    catalog_items.append(("impact_shake", "timing", "hit_stop + impact_shake"))
    catalog_items = catalog_items[:16]

    return _render_fx_grid_sheet(
        catalog_items,
        w=w,
        h=h,
        cols=4,
        rows=4,
        title="ANIME FX STUDIO — 16-EFFECT CATALOG",
        subtitle=f"Kit v{KIT_VERSION} • Warm Crayon Palette • Border-Safe Unified Dispatcher",
    )


def render_crayon_v17_fx_sheet(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 5x2 labeled catalog SVG of the 10 new v17 FX.

    Row 1 showcases the 5 Shin-chan / warm-crayon grain effects
    (``crayon_grain``), and Row 2 showcases the 5 cosmic & mythic astra
    effects (``cosmic``) on warm parchment cards (``#f4ead6`` fill,
    ``#2a1f45`` border) with border-clipped live previews.
    """
    refresh_anime_fx_registry()

    v17_categories = ("crayon_grain", "cosmic")
    v17_keys = [
        row[0]
        for row in _FX_MANIFEST
        if row[4] == "visual" and row[3] in v17_categories
    ]
    catalog_items: List[Tuple[str, str, str]] = [
        (key, ANIME_FX_REGISTRY[key]["category"], key)
        for key in v17_keys[:10]
    ]

    return _render_fx_grid_sheet(
        catalog_items,
        w=w,
        h=h,
        cols=5,
        rows=2,
        title="CRAYON & COSMIC FX STUDIO — 10 NEW v17.0.0 EFFECTS",
        subtitle=(
            f"Kit v{KIT_VERSION} • Universal Crayon Grain & Cosmic Astra Suite • "
            "26 Total FX • Warm Crayon Palette"
        ),
    )


def render_sakuga_v30_fx_sheet(w: int = 1920, h: int = 640) -> str:
    """Render a 5x1 labeled catalog SVG of the 5 new Kit v30.0.0 Sakuga FX.

    Showcases ``yutapon_debris_cubes``, ``ukiyoe_brushwork_slash``,
    ``sakuga_polarity_impact_frame``, ``kaneda_light_trails``, and
    ``domain_mandala_expansion`` on warm parchment cards (``#f4ead6`` fill,
    ``#2a1f45`` border) with border-clipped live previews.
    """
    refresh_anime_fx_registry()

    sakuga_keys = [
        row[0]
        for row in _FX_MANIFEST
        if row[4] == "visual" and row[3] == "sakuga"
    ]
    catalog_items: List[Tuple[str, str, str]] = [
        (key, ANIME_FX_REGISTRY[key]["category"], key)
        for key in sakuga_keys[:5]
    ]

    return _render_fx_grid_sheet(
        catalog_items,
        w=w,
        h=h,
        cols=5,
        rows=1,
        title="SAKUGA ANIME FX STUDIO — 5 NEW v30.0.0 EFFECTS",
        subtitle=(
            f"Kit v{KIT_VERSION} • Yutapon, Ukiyo-e, Polarity, Kaneda & Domain Mandala • "
            "34 Total FX • Warm Crayon Palette"
        ),
    )



# ---------------------------------------------------------------------------
# Programmatic Direction & FX Usage Notes (Kit v37.0.0)
# ---------------------------------------------------------------------------
FX_USAGE_NOTES: Dict[str, Dict[str, str]] = {
    # --- Impact & Kinetic FX (anime_fx_impact) ---
    "impact_frame": {
        "category": "impact",
        "narration_beat": "climax_strike",
        "when_to_use": "Crisp 1-2 frame hit-confirm flash on punches, kicks, or weapon collisions.",
        "avoid_when": "Calm narration, sustained loops (>3 frames), soft blessings.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump, fist_punch_impact",
    },
    "speed_lines_radial": {
        "category": "impact",
        "narration_beat": "rising_tension",
        "when_to_use": "Sudden lunge toward/away from camera, dramatic realization, rapid charge, shock reveal.",
        "avoid_when": "Peaceful meditation, slow walking, wide scenic establishing shots.",
        "best_view": "front, 3/4",
        "paired_sfx": "blade_slash_whoosh",
    },
    "focus_burst": {
        "category": "impact",
        "narration_beat": "rising_tension",
        "when_to_use": "Punctuating a fierce declaration, battle cry, oath, or sudden dramatic close-up.",
        "avoid_when": "Gentle narration, background crowd pans, subtle idle breathing.",
        "best_view": "front, 3/4",
        "paired_sfx": "shankha_conch_blow, comic_emote_pop",
    },
    "dash_afterimage": {
        "category": "impact",
        "narration_beat": "climax_strike",
        "when_to_use": "High-speed divine blitz, Hanuman leap, sudden evasion or flank across the battlefield.",
        "avoid_when": "Stationary talking shots, slow regal walks, throne scenes.",
        "best_view": "side, 3/4",
        "paired_sfx": "blade_slash_whoosh",
    },
    "ground_shockwave_debris": {
        "category": "impact",
        "narration_beat": "climax_strike",
        "when_to_use": "Landing from a celestial leap, earth-stomps, mace/polearm slams, chariot skid stops.",
        "avoid_when": "Mid-air flight, throne/sanctum interiors, calm dialogue.",
        "best_view": "side, 3/4, front",
        "paired_sfx": "impact_thunder_thump",
    },
    "hit_stop": {
        "category": "timing",
        "narration_beat": "climax_strike",
        "when_to_use": "Hold 2-4 frames at exact contact to sell mass and impact weight.",
        "avoid_when": "Continuous flight glides, gentle dancing, calm exposition.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump",
    },
    "impact_shake": {
        "category": "timing",
        "narration_beat": "climax_strike",
        "when_to_use": "Damped camera recoil right after explosions, thunder, or heavy slams.",
        "avoid_when": "Reading dense captions, serene temple darshan, calm narration.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump, vajra_lightning_crack",
    },
    # --- Divine & Elemental FX (anime_fx_divine) ---
    "divine_mandala_seal": {
        "category": "divine",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Mantra invocation, sacred oath, deity empowerment, summoning a celestial astra.",
        "avoid_when": "Mundane mortal scenes, dark asura ambushes, cluttered backgrounds.",
        "best_view": "front, 3/4",
        "paired_sfx": "temple_bell_ghanta, astra_charge_hum",
    },
    "aura_flame_ribbons": {
        "category": "divine",
        "narration_beat": "rising_tension",
        "when_to_use": "Rising tapas/wrath, Rudra/Durga power-up, Agni invocation, pre-strike tension build.",
        "avoid_when": "Serene sleep/calm scenes, underwater or monsoon-drenched sorrow.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "fire_whoosh_ignite, astra_charge_hum",
    },
    "elemental_smear_arc": {
        "category": "divine",
        "narration_beat": "climax_strike",
        "when_to_use": "Fast mid-swing weapon motion blur for swords, spears, trishulas, and maces.",
        "avoid_when": "Held static poses, slow ceremonial lifts, unarmed dialogue.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "blade_slash_whoosh",
    },
    "weapon_clash_sparks": {
        "category": "divine",
        "narration_beat": "climax_strike",
        "when_to_use": "Exact blade-on-blade or mace-on-shield parry contact point between two combatants.",
        "avoid_when": "Unblocked misses, ranged arrow volleys before impact, solo poses.",
        "best_view": "side, 3/4, front",
        "paired_sfx": "weapon_shatter_crack, blade_slash_whoosh",
    },
    # --- Framing & Atmosphere FX (anime_fx_framing) ---
    "eye_cut_in_bar": {
        "category": "framing",
        "narration_beat": "rising_tension",
        "when_to_use": "Intense anime focus beat right before a decisive counterattack, third-eye opening, or vow.",
        "avoid_when": "Lighthearted comedy, wide establishing landscapes, slow exposition.",
        "best_view": "front, 3/4",
        "paired_sfx": "vajra_lightning_crack, shankha_conch_blow",
    },
    "mood_flash_cut": {
        "category": "framing",
        "narration_beat": "rising_tension",
        "when_to_use": "Sharp emotional pivot (betrayal, sudden realization, ominous prophecy, wrath spike).",
        "avoid_when": "Smooth peaceful transitions, continuous subtle narration.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump",
    },
    "falling_petals": {
        "category": "framing",
        "narration_beat": "devotional_payoff",
        "when_to_use": "Devotional opening/closing, divine blessing, celestial arrival, victory celebration.",
        "avoid_when": "Brutal combat climaxes, dark asura lairs, stormy grief.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "petal_wind_chime, temple_bell_ghanta",
    },
    "battle_embers": {
        "category": "framing",
        "narration_beat": "rising_tension",
        "when_to_use": "Burning battlefield, Lanka/Kurukshetra siege, prolonged warrior confrontation, post-clash aftermath.",
        "avoid_when": "Cool sanctum interiors, peaceful forest ashram, monsoon rain.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "fire_whoosh_ignite, chariot_hooves_rumble",
    },
    "monsoon_rain_streaks": {
        "category": "framing",
        "narration_beat": "rising_tension",
        "when_to_use": "Sorrow, penance/tapasya in storm, ominous approach before war, dramatic night duel.",
        "avoid_when": "Bright celebratory darshan, fiery desert/Lanka inferno.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "vajra_lightning_crack",
    },
    "sanctum_god_rays": {
        "category": "framing",
        "narration_beat": "calm_exposition",
        "when_to_use": "Temple reveal, sacred boon, morning ashram exposition, divine darshan payoff.",
        "avoid_when": "Chaotic mid-fight close-ups, underworld/asura night ambushes.",
        "best_view": "front, 3/4",
        "paired_sfx": "temple_bell_ghanta, petal_wind_chime",
    },
    # --- Crayon & Storybook Grain FX (anime_fx_crayon_grain) ---
    "crayon_paper_grain_overlay": {
        "category": "crayon_grain",
        "narration_beat": "calm_exposition",
        "when_to_use": "Subtle full-frame storybook texture glue across any shot to unify characters and backdrops.",
        "avoid_when": "High-contrast 1-frame polarity impact flashes (turn off on the flash frame).",
        "best_view": "front, 3/4, side",
        "paired_sfx": "none",
    },
    "crayon_hand_boil_aura": {
        "category": "crayon_grain",
        "narration_beat": "rising_tension",
        "when_to_use": "Expressive hand-drawn energy shimmer around powering-up characters or playful moments.",
        "avoid_when": "Ultra-solemn cosmic stillness where clean geometric rings fit better.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "astra_charge_hum",
    },
    "crayon_chalk_dust_puff": {
        "category": "crayon_grain",
        "narration_beat": "climax_strike",
        "when_to_use": "Footstep launches, comedic skids, quick landings, light sparring dust clouds.",
        "avoid_when": "Heavy crater-shattering boss slams (use yutapon_debris_cubes instead).",
        "best_view": "side, 3/4, front",
        "paired_sfx": "prop_clatter_drop",
    },
    "crayon_emote_pop": {
        "category": "crayon_grain",
        "narration_beat": "calm_exposition",
        "when_to_use": "Playful/expressive story beats (child Krishna/Ganesha surprise, sweat drop, sparkle, comic shock).",
        "avoid_when": "Solemn tragic deaths, intense cosmic war climaxes.",
        "best_view": "front, 3/4",
        "paired_sfx": "comic_emote_pop",
    },
    "crayon_scribble_cloud": {
        "category": "crayon_grain",
        "narration_beat": "calm_exposition",
        "when_to_use": "Playful confusion, comic scuffle dust, whimsical frustration in light mythological tales.",
        "avoid_when": "Serious devotional darshan or epic war duels.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "comic_emote_pop",
    },
    # --- Cosmic & Mythic Astra FX (anime_fx_cosmic) ---
    "astra_beam_clash": {
        "category": "cosmic",
        "narration_beat": "climax_strike",
        "when_to_use": "Twin divine vs. asura celestial beam struggle (Brahmastra vs. Nagastra, Narayanastra deadlock).",
        "avoid_when": "Close-quarters melee duels, single-sided strikes, calm narration.",
        "best_view": "side, 3/4",
        "paired_sfx": "astra_charge_hum, vajra_lightning_crack",
    },
    "divine_teleport_beam": {
        "category": "cosmic",
        "narration_beat": "devotional_payoff",
        "when_to_use": "Deity descending from heaven/Vaikuntha/Kailasha or vanishing in a pillar of light.",
        "avoid_when": "Grounded walking entrances, stealthy mortal movement.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "temple_bell_ghanta, weapon_summon_shimmer",
    },
    "celestial_boon_rings": {
        "category": "cosmic",
        "narration_beat": "devotional_payoff",
        "when_to_use": "Granting a boon (varadan), healing/reviving a devotee, divine grace radiating outward.",
        "avoid_when": "Combat attacks, wrathful curses, asura deception.",
        "best_view": "front, 3/4",
        "paired_sfx": "temple_bell_ghanta, petal_wind_chime",
    },
    "asura_maya_mist": {
        "category": "cosmic",
        "narration_beat": "rising_tension",
        "when_to_use": "Asura illusion, shape-shifting ambush, Raktabija/Mahisha/Ravana dark sorcery setup.",
        "avoid_when": "Pure devotional darshan, bright sunlit ashram exposition.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "astra_charge_hum",
    },
    "cosmic_vishwaroopa_rings": {
        "category": "cosmic",
        "narration_beat": "devotional_payoff",
        "when_to_use": "Supreme cosmic form reveal (Vishwaroopa, Mahadeva cosmic dance, Adi Shakti revelation).",
        "avoid_when": "Routine dialogue, minor skirmishes, mortal characters.",
        "best_view": "front",
        "paired_sfx": "shankha_conch_blow, temple_bell_ghanta",
    },
    # --- Weapon Aura & Summon FX ---
    "weapon_elemental_aura": {
        "category": "weapon_aura",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Infusing a held weapon with agni, vajra, vayu, varuna, divine, or maya energy.",
        "avoid_when": "Unarmed scenes, humble mortal disguises, concealed weapons.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "astra_charge_hum, fire_whoosh_ignite",
    },
    "weapon_summon_effect": {
        "category": "weapon_summon",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Magically manifesting or dismissing a celestial weapon in hand during narration.",
        "avoid_when": "When the weapon is already drawn and staying in hand across cuts.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "weapon_summon_shimmer, weapon_dismiss_vanish",
    },
    # --- Sakuga Masterpiece FX (anime_fx_sakuga, v30.0.0) ---
    "yutapon_debris_cubes": {
        "category": "sakuga",
        "narration_beat": "climax_strike",
        "when_to_use": "Heavy ground slams, mace/trishula crater impacts, mountain-shaking blows, giant asura footsteps.",
        "avoid_when": "Light parries, calm dialogue, aerial scenes far above ground.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump",
    },
    "ukiyoe_brushwork_slash": {
        "category": "sakuga",
        "narration_beat": "climax_strike",
        "when_to_use": "Heroic sword/blade climaxes, decisive Kali/Durga/Rama strikes, dramatic screen-cutting finishers.",
        "avoid_when": "Blunt mace hits, unarmed punches, gentle devotional scenes.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "blade_slash_whoosh",
    },
    "sakuga_polarity_impact_frame": {
        "category": "sakuga",
        "narration_beat": "climax_strike",
        "when_to_use": "1-2 frame peak impact freeze at the exact moment a divine finisher or astra connects.",
        "avoid_when": "Holding >3 frames, exposition, low-stakes skirmishes, devotional blessings.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "impact_thunder_thump, vajra_lightning_crack",
    },
    "kaneda_light_trails": {
        "category": "sakuga",
        "narration_beat": "climax_strike",
        "when_to_use": "High-speed chariot charges, Sudarshana Chakra launches, divine swoop dives, blazing astra arcs.",
        "avoid_when": "Static standing poses, slow meditative scenes, tight facial close-ups.",
        "best_view": "3/4, side",
        "paired_sfx": "fire_whoosh_ignite, blade_slash_whoosh",
    },
    "domain_mandala_expansion": {
        "category": "sakuga",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Deity unleashing a cosmic/sacred arena, mantra awakening, boss-phase shift, supreme divine authority.",
        "avoid_when": "Casual travel, mortal village banter, already crowded multi-ring scenes.",
        "best_view": "front, 3/4",
        "paired_sfx": "shankha_conch_blow, astra_charge_hum",
    },
    # --- Front-View Weapon FX (v37.0.0 front_weapon_fx + existing front combat FX) ---
    "front_sword_slash": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Dramatic front-facing Khadga/sword diagonal or horizontal cleave straight across the camera plane.",
        "avoid_when": "Wide side-scrolling duels where lateral reach matters more than camera-facing depth.",
        "best_view": "front, 3/4",
        "paired_sfx": "blade_slash_whoosh, weapon_clash_sparks",
    },
    "front_spear_throw": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Foreshortened Shakti/Bhala spear or javelin hurled straight toward the viewer or target.",
        "avoid_when": "Close-quarters grappling or overhead blunt slams.",
        "best_view": "front, 3/4",
        "paired_sfx": "blade_slash_whoosh, impact_thunder_thump",
    },
    "front_gada_smash": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Overhead two-handed or single-arm Gada mace crash slamming straight down toward foreground ground.",
        "avoid_when": "Agile slicing duels or subtle dialogue beats.",
        "best_view": "front, 3/4",
        "paired_sfx": "impact_thunder_thump",
    },
    "front_chakra_spin_throw": {
        "category": "front_weapon_fx",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Sudarshana Chakra spinning at high RPM on the fingertip before launching forward with foreshortened trails.",
        "avoid_when": "Unarmed fist fights or non-Vaishnava grounded mortal scenes.",
        "best_view": "front, 3/4",
        "paired_sfx": "astra_charge_hum, blade_slash_whoosh",
    },
    "trident_360_combat": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Continuous 360-degree Trishula spin, spin-to-thrust, side sweep, or overhead whirl across front/3/4/side.",
        "avoid_when": "Short 0.3s micro-cuts where a full spin cannot read clearly.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "blade_slash_whoosh, astra_charge_hum",
    },
    "arrow_multiply_fx": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Single divine arrow splitting into a sky-filling barrage (divine_gold, agni_fire, vayu_wind, indra_thunder, maya_shadow).",
        "avoid_when": "Close-range melee exchanges or single precision snipe shots.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "arrow_multiply_swarm",
    },
    "leg_combat_kicks": {
        "category": "front_weapon_fx",
        "narration_beat": "climax_strike",
        "when_to_use": "Martial footwork, front snap kick, roundhouse, flying jump kick, low sweep, or earthshaker stomp.",
        "avoid_when": "Formal throne/sanctum darshan or heavy armored chariot scenes.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "kick_whoosh_impact, impact_thunder_thump",
    },
    # --- Two-Handed & Showpiece Weapon Choreographies (v37.0.0 weapon_choreography_v37) ---
    "trishula_overhead_earth_slam": {
        "category": "weapon_choreography",
        "narration_beat": "climax_strike",
        "when_to_use": "Shiva/Durga/Chandika raising the Trishula overhead with both hands and driving it into the earth during a 4-8s narration peak.",
        "avoid_when": "Quick jab exchanges or calm temple exposition.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "astra_charge_hum, impact_thunder_thump",
    },
    "spear_overhead_earth_slam": {
        "category": "weapon_choreography",
        "narration_beat": "climax_strike",
        "when_to_use": "Kartikeya (Vel/Shakti) or hero lifting a spear overhead for a decisive earth-splitting plunge.",
        "avoid_when": "Ranged javelin throws (use front_spear_throw instead).",
        "best_view": "front, 3/4, side",
        "paired_sfx": "blade_slash_whoosh, impact_thunder_thump",
    },
    "khadga_figure8_crescent": {
        "category": "weapon_choreography",
        "narration_beat": "rising_tension",
        "when_to_use": "Continuous figure-8 sword flourish building into a sweeping crescent slash to keep 4-6s narration visually kinetic.",
        "avoid_when": "Blunt mace/hammer wielders or static seated scenes.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "blade_slash_whoosh",
    },
    "gada_whirl_meteor_slam": {
        "category": "weapon_choreography",
        "narration_beat": "climax_strike",
        "when_to_use": "Hanuman, Bhima, or Vishnu whirling the Gada overhead to build centrifugal momentum before a meteoric earth slam.",
        "avoid_when": "Delicate stealth or precision fencing moments.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "fire_whoosh_ignite, impact_thunder_thump",
    },
    "chakra_orbit_launch": {
        "category": "weapon_choreography",
        "narration_beat": "weapon_invocation",
        "when_to_use": "Vishnu or Krishna orbiting the Sudarshana Chakra in a glowing halo during build-up narration before launching on the punchline.",
        "avoid_when": "Close-range grappling or calm flute/bansuri scenes.",
        "best_view": "front, 3/4",
        "paired_sfx": "astra_charge_hum, blade_slash_whoosh",
    },
    # --- Multi-Arm Retraction & Aura/Halo Direction Controls ---
    "retract_extra_arms_frame": {
        "category": "arm_control",
        "narration_beat": "rising_tension",
        "when_to_use": "Focused 1-on-1 weapon duels, tight 9:16 vertical framing, two-handed showpiece choreographies, or intimate dialogue on 4/8/10-arm deities.",
        "avoid_when": "Iconic darshan reveals, Vishwaroopa climaxes, or full-arsenal multi-weapon barrages.",
        "best_view": "front, 3/4, side",
        "paired_sfx": "weapon_dismiss_vanish",
    },
    "halo_toggle": {
        "category": "direction_control",
        "narration_beat": "calm_exposition",
        "when_to_use": "Set halo=False / aura=False in side view, grounded mortal disguises, or tight 2-actor combat duels; keep halo=True for darshan and sanctum reveals.",
        "avoid_when": "Disabling halo during cosmic Vishwaroopa or sanctum darshan payoffs.",
        "best_view": "side (halo=False), front (halo=True)",
        "paired_sfx": "none",
    },
}

_FX_USAGE_ALIASES: Dict[str, str] = {
    "hit_stop_schedule": "hit_stop",
    "impact_shake_offset": "impact_shake",
    "retract_other_arms": "retract_extra_arms_frame",
    "multi_arm_retraction": "retract_extra_arms_frame",
    "aura_toggle": "halo_toggle",
    "halo": "halo_toggle",
    "aura": "halo_toggle",
}


def get_fx_usage_notes(name: str) -> Dict[str, str]:
    """Return structured story-direction usage notes for any FX, weapon move, or control.

    Gracefully normalizes case/hyphens/spaces and resolves common aliases
    (e.g. ``retract_other_arms`` -> ``retract_extra_arms_frame``). Returns a
    shallow copy of the metadata dict (with ``"name"`` populated), or ``{}``
    when the requested key is unknown or invalid.
    """
    if not isinstance(name, str) or not name.strip():
        return {}
    norm = name.strip().lower().replace("-", "_").replace(" ", "_")
    key = _FX_USAGE_ALIASES.get(norm, norm)
    entry = FX_USAGE_NOTES.get(key)
    if entry is None:
        return {}
    out = dict(entry)
    out["name"] = key
    return out

__all__ = [
    # Version & metadata
    "__version__",
    "KIT_VERSION",
    # Registries
    "ANIME_FX_REGISTRY",
    "ANIME_FX_TIMING",
    "FX_USAGE_NOTES",
    "get_fx_usage_notes",
    # Facade API
    "list_anime_fx",
    "list_timing_fx",
    "register_anime_fx",
    "get_anime_fx",
    "render_anime_fx",
    "render_anime_fx_sheet",
    "render_crayon_v17_fx_sheet",
    "render_sakuga_v30_fx_sheet",
    "refresh_anime_fx_registry",
    # Re-exported from anime_fx_impact
    "impact_frame",
    "speed_lines_radial",
    "focus_burst",
    "dash_afterimage",
    "ground_shockwave_debris",
    "hit_stop_schedule",
    "impact_shake_offset",
    # Re-exported from anime_fx_divine
    "divine_mandala_seal",
    "aura_flame_ribbons",
    "elemental_smear_arc",
    "weapon_clash_sparks",
    # Re-exported from anime_fx_framing
    "eye_cut_in_bar",
    "mood_flash_cut",
    "falling_petals",
    "battle_embers",
    "monsoon_rain_streaks",
    "sanctum_god_rays",
    # Re-exported from anime_fx_crayon_grain (Kit v17.0.0)
    "crayon_paper_grain_overlay",
    "crayon_hand_boil_aura",
    "crayon_chalk_dust_puff",
    "crayon_emote_pop",
    "crayon_scribble_cloud",
    # Re-exported from anime_fx_cosmic (Kit v17.0.0)
    "astra_beam_clash",
    "divine_teleport_beam",
    "celestial_boon_rings",
    "asura_maya_mist",
    "cosmic_vishwaroopa_rings",
    # Re-exported from weapon_elemental_aura (Kit v19.0.0)
    "weapon_elemental_aura",
    "wrap_weapon_with_aura",
    # Re-exported from weapon_summon_fx (Kit v23.0.0)
    "render_weapon_summon_effect",
    "summon_weapon_by_name",
    # Re-exported from anime_fx_sakuga (Kit v30.0.0)
    "yutapon_debris_cubes",
    "ukiyoe_brushwork_slash",
    "sakuga_polarity_impact_frame",
    "kaneda_light_trails",
    "domain_mandala_expansion",
    # Re-exported from universal_fx_binder (Kit v17.0.0)
    "attach_fx",
    "attach_fx_stack",
    "resolve_entity_anchors",
    "ENTITY_FX_THEMES",
]
