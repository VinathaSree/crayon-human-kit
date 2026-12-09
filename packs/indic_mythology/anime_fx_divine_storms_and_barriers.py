"""Warm-Crayon Divine Storms, Celestial Kavacha Barriers & Cosmic Vortex Portals FX Module.

Authentic hand-drawn warm grainy Crayon Shin-chan / Ghibli anime FX presets for
Indian mythology animation:
  1. `kavacha_lotus_barrier`   (`render_kavacha_barrier_svg`)
  2. `monsoon_vajra_storm`     (`render_monsoon_storm_svg`)
  3. `sudarshana_vortex_portal`(`render_celestial_portal_svg`)
  4. `brahmastra_sky_split`    (`render_sky_split_beam_svg`)
  5. Unified standalone frame  (`divine_storm_barrier_frame`)

Strict Warm-Crayon Palette Contract:
  - Zero pure-black ink, zero pure-white highlights, zero neon RGB, zero cold cyan.
  - Warm sepia ink (#2a1d14), parchment ivory (#faf2dc), saffron-gold (#e89c30 / #f6d47a),
    vermilion (#c84228), warm indigo-slate (#385572), and sage-jade (#4a7a64).
  - Full `front`, `3/4`, and `side` view parity, NaN/Inf input safety, unique SVG IDs,
    and `crayon_human.DEFS` embedded in every standalone frame.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

__all__ = [
    "KIT_VERSION",
    "PALETTE",
    "DIVINE_STORM_BARRIER_PRESETS",
    "PRESETS",
    "USAGE_NOTES",
    "render_kavacha_barrier_svg",
    "render_monsoon_storm_svg",
    "render_celestial_portal_svg",
    "render_sky_split_beam_svg",
    "divine_storm_barrier_frame",
]

KIT_VERSION = "72.0.0"

DIVINE_STORM_BARRIER_PRESETS: Tuple[str, ...] = (
    "kavacha_lotus_barrier",
    "monsoon_vajra_storm",
    "sudarshana_vortex_portal",
    "brahmastra_sky_split",
)
PRESETS = DIVINE_STORM_BARRIER_PRESETS

# ---------------------------------------------------------------------------
# Strict Warm-Crayon Shin-chan / Ghibli Palette (0 pure black, 0 pure white,
# 0 neon RGB, 0 cold cyan 175-205 deg S>0.55)
# ---------------------------------------------------------------------------
PALETTE: Dict[str, str] = {
    "ink_sepia": "#2a1d14",
    "ink_soft": "#3f2c1f",
    "ink_muted": "#5c4332",
    "parchment_ivory": "#faf2dc",
    "parchment_bg": "#f4ead6",
    "parchment_aged": "#e7d8bc",
    "parchment_cream": "#fdf6e3",
    "saffron_gold": "#e89c30",
    "saffron_bright": "#f6d47a",
    "saffron_deep": "#c6781e",
    "ochre_warm": "#d9a24b",
    "ochre_muted": "#b8843b",
    "vermilion": "#c84228",
    "vermilion_soft": "#db6848",
    "vermilion_deep": "#962d1b",
    "lotus_blush": "#e89678",
    "indigo_slate": "#385572",
    "indigo_deep": "#283d54",
    "indigo_mid": "#4d6b87",
    "indigo_mist": "#6f869c",
    "dusk_plum": "#5c4d63",
    "sage_jade": "#4a7a64",
    "sage_soft": "#6c9680",
    "sage_deep": "#365b4a",
    "sky_apricot": "#f0cfa0",
    "sky_dusk_amber": "#dfb072",
    "ground_ochre": "#c9a878",
    "ground_shadow": "#9d7e58",
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_divine_storms_and_barriers",
    "version": KIT_VERSION,
    "palette_contract": (
        "Strict warm-crayon Shin-chan/Ghibli anime palette: warm sepia ink (#2a1d14), "
        "parchment ivory (#faf2dc), saffron-gold (#e89c30/#f6d47a), vermilion (#c84228), "
        "warm indigo-slate (#385572), and sage-jade (#4a7a64). Zero pure black, zero pure "
        "white, zero neon RGB, zero cold cyan."
    ),
    "when_to_use": {
        "kavacha_lotus_barrier": (
            "Use when a deity or devotee manifests a protective Kavacha energy dome, "
            "deflects an incoming Astra, or shields allies during battle."
        ),
        "monsoon_vajra_storm": (
            "Use for Indra's Vajra tempest, dramatic monsoon arrival, Govardhana storm "
            "sequences, or ominous pre-battle thundercloud skies."
        ),
        "sudarshana_vortex_portal": (
            "Use for celestial teleportation, divine entrances from Vaikuntha/Kailasa, "
            "Sudarshana rift summons, or Vishwaroopa cosmic reveals."
        ),
        "brahmastra_sky_split": (
            "Use for sky-parting celestial descents, Brahmastra pillar impacts, divine "
            "boons descending from the heavens, or climactic episode finales."
        ),
    },
    "avoid_when": [
        "Quiet domestic courtyard dialogue where dramatic weather or barrier domes break intimacy.",
        "Tight extreme facial close-ups where outer barrier rings or cloud banks would crop awkwardly.",
        "Stacking more than two full-screen storm/portal layers at once, which reduces deity silhouette clarity.",
    ],
    "narration_beats": {
        "kavacha_lotus_barrier": [
            "Beat 1 (0.00-0.25): Mantras ignite; golden hex-lotus facets bloom around the deity.",
            "Beat 2 (0.25-0.65): Incoming Astra strikes the rim; saffron shockwave ripples outward.",
            "Beat 3 (0.65-1.00): Barrier steadies with orbiting mantra filigree and sage-lotus glow.",
        ],
        "monsoon_vajra_storm": [
            "Beat 1 (0.00-0.30): Warm indigo-slate thunderclouds roll in with swirling wind curls.",
            "Beat 2 (0.30-0.60): Forked warm-amber Vajra lightning forks across the upper sky.",
            "Beat 3 (0.60-1.00): Diagonal parchment-ivory monsoon rain streaks sweep across the scene.",
        ],
        "sudarshana_vortex_portal": [
            "Beat 1 (0.00-0.35): Concentric golden-vermilion yantra rings spin open behind the deity.",
            "Beat 2 (0.35-0.75): Spiraling lotus petals and parchment motes surge outward from the rift.",
            "Beat 3 (0.75-1.00): Portal holds steady as a glowing celestial gateway for entrance or reveal.",
        ],
        "brahmastra_sky_split": [
            "Beat 1 (0.00-0.30): Heavy warm cloud sea parts cleanly along the central vertical axis.",
            "Beat 2 (0.30-0.65): Towering saffron-ivory sky-pillar descends with horizontal cloud shockwaves.",
            "Beat 3 (0.65-1.00): Rising golden embers and warm ground-glow frame the deity silhouette.",
        ],
    },
    "recommended_views": {
        "kavacha_lotus_barrier": ["3/4", "front", "side"],
        "monsoon_vajra_storm": ["3/4", "side", "front"],
        "sudarshana_vortex_portal": ["front", "3/4", "side"],
        "brahmastra_sky_split": ["front", "3/4", "side"],
    },
    "recommended_sfx": {
        "kavacha_lotus_barrier": ["astra_charge_hum", "temple_bell_ghanta", "weapon_summon_shimmer"],
        "monsoon_vajra_storm": ["vajra_lightning_crack", "impact_thunder_thump", "petal_wind_chime"],
        "sudarshana_vortex_portal": ["weapon_summon_shimmer", "shankha_conch_blow", "astra_charge_hum"],
        "brahmastra_sky_split": ["impact_thunder_thump", "fire_whoosh_ignite", "shankha_conch_blow"],
    },
}

_UID_SEQ = itertools.count(1)
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------------------------------------------------------------------------
# Safety, Math & Deterministic Hand-Drawn Crayon Helpers
# ---------------------------------------------------------------------------
def _safe_float(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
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


def _safe_int(val: Any, default: int = 1, lo: int = 0, hi: int = 100) -> int:
    f = _safe_float(val, float(default))
    i = int(round(f))
    return max(lo, min(hi, i))


def _safe_phase(phase: Any) -> float:
    f = _safe_float(phase, 0.5)
    if f < 0.0 or f > 1.0:
        f = f % 1.0
    return max(0.0, min(1.0, f))


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default=default, lo=64.0, hi=8192.0)


def _norm_view(view: Any, default: str = "3/4") -> str:
    s = str(view or default).strip().lower().replace("_", "/").replace("-", "/")
    if s in ("front", "frontal", "f"):
        return "front"
    if s in ("side", "profile", "s"):
        return "side"
    if s in ("3/4", "three/quarter", "3q", "quarter"):
        return "3/4"
    return default


def _make_uid(uid: Optional[str], prefix: str = "dsb") -> str:
    seq = next(_UID_SEQ)
    if uid is None or not str(uid).strip():
        return f"{prefix}_{seq}"
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return f"{cleaned}_{seq}"


def _safe_hex(col: Any, default: str = "#f4ead6") -> str:
    if not isinstance(col, str):
        return default
    s = col.strip()
    if _HEX_RE.match(s):
        low = s.lower()
        if low == "#" + "0" * 6:
            return PALETTE["ink_sepia"]
        if low == "#" + "f" * 6:
            return PALETTE["parchment_ivory"]
        return low
    return default


def _hash_f(seed: int) -> float:
    """Deterministic pseudo-random float in [-1.0, 1.0] without global RNG mutation."""
    x = math.sin(seed * 127.1 + 311.7) * 43758.5453123
    return (x - math.floor(x)) * 2.0 - 1.0


def _boil_step(phase: float, steps: int = 8) -> int:
    """Quantize phase to classic 6-8fps hand-drawn Shin-chan line boil step."""
    return int(math.floor(_safe_phase(phase) * steps)) % max(1, steps)


def _wobbly_poly_path(
    pts: List[Tuple[float, float]],
    jitter: float = 1.6,
    seed: int = 1,
    closed: bool = True,
) -> str:
    """Build a hand-drawn crayon polygon path with subtle organic mid-edge wobble."""
    if len(pts) < 2:
        return ""
    n = len(pts)
    cmds: List[str] = []
    x0, y0 = pts[0]
    cmds.append(f"M {x0:.2f} {y0:.2f}")
    seg_count = n if closed else n - 1
    for i in range(seg_count):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        mx = (ax + bx) * 0.5 + _hash_f(seed * 37 + i * 13) * jitter
        my = (ay + by) * 0.5 + _hash_f(seed * 53 + i * 19 + 7) * jitter
        cmds.append(f"Q {mx:.2f} {my:.2f} {bx:.2f} {by:.2f}")
    if closed:
        cmds.append("Z")
    return " ".join(cmds)


def _wobbly_ellipse_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    segments: int = 24,
    jitter: float = 1.4,
    seed: int = 1,
    rot_rad: float = 0.0,
) -> str:
    """Build an organic hand-drawn closed loop approximating an ellipse."""
    pts: List[Tuple[float, float]] = []
    cr = math.cos(rot_rad)
    sr = math.sin(rot_rad)
    for i in range(max(6, segments)):
        ang = (i / float(segments)) * math.tau
        r_j = 1.0 + _hash_f(seed * 29 + i * 17) * (jitter / max(12.0, min(rx, ry)))
        lx = math.cos(ang) * rx * r_j
        ly = math.sin(ang) * ry * r_j
        px = cx + lx * cr - ly * sr
        py = cy + lx * sr + ly * cr
        pts.append((px, py))
    return _wobbly_poly_path(pts, jitter=jitter * 0.55, seed=seed + 101, closed=True)


def _lotus_petal_path(
    cx: float,
    cy: float,
    angle_rad: float,
    length: float,
    width: float,
    jitter: float = 0.9,
    seed: int = 1,
) -> str:
    """Draw a hand-crafted pointed Indian lotus petal oriented along angle_rad."""
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    nx = -sa
    ny = ca
    tip_x = cx + ca * length + _hash_f(seed * 11) * jitter
    tip_y = cy + sa * length + _hash_f(seed * 17) * jitter
    c1x = cx + ca * (length * 0.42) + nx * (width * 0.62)
    c1y = cy + sa * (length * 0.42) + ny * (width * 0.62)
    c2x = cx + ca * (length * 0.78) + nx * (width * 0.28)
    c2y = cy + sa * (length * 0.78) + ny * (width * 0.28)
    c3x = cx + ca * (length * 0.78) - nx * (width * 0.28)
    c3y = cy + sa * (length * 0.78) - ny * (width * 0.28)
    c4x = cx + ca * (length * 0.42) - nx * (width * 0.62)
    c4y = cy + sa * (length * 0.42) - ny * (width * 0.62)
    return (
        f"M {cx:.2f} {cy:.2f} "
        f"C {c1x:.2f} {c1y:.2f} {c2x:.2f} {c2y:.2f} {tip_x:.2f} {tip_y:.2f} "
        f"C {c3x:.2f} {c3y:.2f} {c4x:.2f} {c4y:.2f} {cx:.2f} {cy:.2f} Z"
    )


def _crayon_grain_overlay(w: float, h: float, uid: str, phase: float, opacity: float = 0.14) -> str:
    """Subtle warm paper-grain and hand-drawn crayon stipple overlay."""
    boil = _boil_step(phase, 6)
    parts: List[str] = [f'<g id="{uid}_grain" opacity="{opacity:.3f}">']
    # Soft warm parchment cross-hatch texture strokes
    for i in range(42):
        gx = ((_hash_f(i * 19 + boil * 3) + 1.0) * 0.5) * w
        gy = ((_hash_f(i * 31 + boil * 5 + 11) + 1.0) * 0.5) * h
        glen = 16.0 + ((_hash_f(i * 43 + 7) + 1.0) * 0.5) * 34.0
        ang = -0.35 + _hash_f(i * 59) * 0.18
        x2 = gx + math.cos(ang) * glen
        y2 = gy + math.sin(ang) * glen
        col = PALETTE["ink_muted"] if i % 3 == 0 else PALETTE["parchment_aged"]
        sw = 0.9 + (i % 3) * 0.35
        parts.append(
            f'<line x1="{gx:.1f}" y1="{gy:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.2f}" stroke-linecap="round" opacity="0.34"/>'
        )
    # Warm paper stipple specks
    for i in range(64):
        sx = ((_hash_f(i * 23 + boil * 7 + 91) + 1.0) * 0.5) * w
        sy = ((_hash_f(i * 41 + boil * 11 + 17) + 1.0) * 0.5) * h
        sr = 0.8 + ((_hash_f(i * 67) + 1.0) * 0.5) * 1.4
        scol = PALETTE["ink_soft"] if i % 4 == 0 else PALETTE["ochre_warm"]
        parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{scol}" opacity="0.28"/>')
    parts.append("</g>")
    return "".join(parts)


def _get_crayon_human_defs() -> str:
    """Safely retrieve `crayon_human.DEFS` for standalone frames."""
    try:
        import crayon_human  # type: ignore

        defs = getattr(crayon_human, "DEFS", "")
        if isinstance(defs, str) and defs.strip():
            return defs
    except Exception:
        pass
    return ""


def _render_canon_figure_svg(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    cx_frac: float,
    gy_frac: float,
    fig_scale_base: float,
    em: str,
    uid: str,
) -> str:
    """Resolve and place a kit canon deity/hero cleanly without hard-failing."""
    if not canon or str(canon).strip().lower() in ("none", "off", "empty"):
        return ""
    name = str(canon).strip().lower()
    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_devi", "myth_gods", "myth_indra", "myth_cast", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, name, None)
            if callable(fn):
                builder = fn
                break
        except Exception:
            continue
    if builder is None:
        return ""

    sc = h / 720.0
    cx = w * cx_frac
    gy = h * gy_frac
    fig_scale = fig_scale_base * sc

    try:
        fig = builder(uid=f"{uid}_fig", em=em, view=view, facing=1)
        if hasattr(fig, "place") and hasattr(fig, "svg"):
            return fig.place(cx, gy, fig_scale).svg()
    except Exception:
        try:
            fig = builder(uid=f"{uid}_fig", view=view)
            if hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig.place(cx, gy, fig_scale).svg()
        except Exception:
            return ""
    return ""


# ---------------------------------------------------------------------------
# 1. PRESET 1: kavacha_lotus_barrier (`render_kavacha_barrier_svg`)
# ---------------------------------------------------------------------------
def render_kavacha_barrier_svg(
    cx: float = 640.0,
    cy: float = 380.0,
    radius: float = 215.0,
    phase: float = 0.5,
    view: str = "3/4",
    impact_angle: float = -26.0,
    intensity: float = 1.0,
    scale: Optional[float] = None,
    layer: str = "full",
    uid: Optional[str] = None,
    facing: int = 1,
) -> str:
    """Render a warm-crayon hexagonal golden Kavacha lotus-energy shield dome.

    Features:
      - Hand-drawn hexagonal crayon-ink energy facets with warm-gold translucent fill
        (face-safe low center opacity so the deity silhouette remains crystal-clear).
      - Glowing saffron & parchment-ivory impact-ripple rings deflecting an incoming Astra.
      - Orbiting mantra filigree beads, lotus-petal equator clasps, and calligraphic ticks.
      - Full `front`, `3/4`, and `side` view parity, plus `facing` (+1 right / -1 left).
      - `layer`: `"full"` / `"all"` (default), `"back"` (rear golden hex dome + aura),
        or `"front"` (translucent front rim arc + impact deflection flash only, leaving
        the center/face completely unobstructed).
    """
    cx_f = _safe_float(cx, 640.0, -4000.0, 12000.0)
    cy_f = _safe_float(cy, 380.0, -4000.0, 12000.0)
    rad_raw = _safe_float(radius, 215.0, 24.0, 2000.0)
    if scale is None:
        sc = _safe_float(rad_raw / 215.0, 1.0, 0.1, 6.0)
        rad = rad_raw
    else:
        sc = _safe_float(scale, 1.0, 0.1, 6.0)
        rad = rad_raw * sc
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    imp_deg = _safe_float(impact_angle, -26.0, -360.0, 360.0)
    inten = _safe_float(intensity, 1.0, 0.1, 2.0)
    facing_i = -1 if int(facing) < 0 else 1
    lay = str(layer or "full").strip().lower()
    if lay == "all":
        lay = "full"
    if lay not in ("full", "back", "front"):
        lay = "full"
    u = _make_uid(uid, "kav")
    boil = _boil_step(p, 8)

    # View-specific perspective parameters (mirrored cleanly when facing < 0)
    if vw == "front":
        rx = rad * 1.04
        ry = rad * 1.02
        tilt_x = 0.0
        eff_imp_deg = (180.0 - imp_deg) if facing_i < 0 else imp_deg
        imp_rad = math.radians(eff_imp_deg)
    elif vw == "side":
        rx = rad * 0.86
        ry = rad * 1.06
        tilt_x = rad * 0.14 * facing_i
        # In side view, threat approaches cleanly from the forward-facing edge
        side_deg = -18.0 if imp_deg < 0 else 18.0
        imp_rad = math.radians((180.0 - side_deg) if facing_i < 0 else side_deg)
    else:  # 3/4
        rx = rad * 0.98
        ry = rad * 1.03
        tilt_x = rad * 0.06 * facing_i
        eff_imp_deg = (180.0 - imp_deg) if facing_i < 0 else imp_deg
        imp_rad = math.radians(eff_imp_deg)

    pulse = 1.0 + 0.025 * math.sin(p * math.tau * 2.0)
    rx *= pulse
    ry *= pulse

    dome_outer = _wobbly_ellipse_path(cx_f + tilt_x * 0.15, cy_f, rx, ry, 32, 2.0 * sc, boil + 19)
    dome_inner = _wobbly_ellipse_path(cx_f + tilt_x * 0.15, cy_f, rx * 0.94, ry * 0.94, 28, 1.5 * sc, boil + 29)

    out: List[str] = [f'<g id="{u}_root">']

    # Local defs (strictly scoped with uid)
    out.append(
        f'<defs>'
        f'<radialGradient id="{u}_dome_g" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="{PALETTE["parchment_ivory"]}" stop-opacity="0.04"/>'
        f'<stop offset="56%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.10 * inten:.3f}"/>'
        f'<stop offset="84%" stop-color="{PALETTE["saffron_gold"]}" stop-opacity="{0.26 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["vermilion_soft"]}" stop-opacity="{0.42 * inten:.3f}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_imp_g" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["parchment_cream"]}" stop-opacity="{0.90 * inten:.3f}"/>'
        f'<stop offset="42%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.65 * inten:.3f}"/>'
        f'<stop offset="80%" stop-color="{PALETTE["vermilion"]}" stop-opacity="{0.25 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["vermilion"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    # --- BACK LAYER: warm lotus sanctuary aura, rear golden hex dome, pedestal & filigree ---
    if lay in ("full", "back"):
        back_path = _wobbly_ellipse_path(cx_f - tilt_x * 0.25, cy_f, rx * 1.05, ry * 1.05, 28, 2.2 * sc, boil + 3)
        out.append(
            f'<g id="{u}_back">'
            f'<path d="{back_path}" fill="{PALETTE["saffron_bright"]}" fill-opacity="{0.13 * inten:.3f}" '
            f'stroke="{PALETTE["saffron_gold"]}" stroke-width="{2.2 * sc:.2f}" stroke-dasharray="{10 * sc:.1f} {6 * sc:.1f}" '
            f'stroke-opacity="0.48"/>'
        )
        # Ground lotus pedestal ring supporting the Kavacha dome
        base_y = cy_f + ry * 0.88
        base_rx = rx * 0.88
        base_ry = rad * 0.16
        base_loop = _wobbly_ellipse_path(cx_f, base_y, base_rx, base_ry, 24, 1.4 * sc, boil + 11)
        out.append(
            f'<path d="{base_loop}" fill="{PALETTE["saffron_gold"]}" fill-opacity="0.16" '
            f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.8 * sc:.2f}" stroke-opacity="0.55"/>'
        )
        # Rear orbiting lotus petals along the ground mandala
        for i in range(10):
            ang = (i / 10.0) * math.tau + p * math.tau * 0.25
            if math.sin(ang) < 0.0:
                px = cx_f + math.cos(ang) * base_rx
                py = base_y + math.sin(ang) * base_ry
                pet = _lotus_petal_path(px, py, ang - math.pi * 0.5, 22.0 * sc, 11.0 * sc, 0.7 * sc, i + boil)
                fill_c = PALETTE["sage_jade"] if i % 2 == 0 else PALETTE["saffron_gold"]
                out.append(
                    f'<path d="{pet}" fill="{fill_c}" fill-opacity="0.52" '
                    f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.3 * sc:.2f}"/>'
                )

        # Translucent golden dome wash behind deity
        out.append(
            f'<path d="{dome_outer}" fill="url(#{u}_dome_g)" '
            f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{2.4 * sc:.2f}" stroke-opacity="0.52"/>'
        )

        # Hand-drawn hexagonal Kavacha facets arranged around the perimeter ring
        hex_r = rad * 0.165
        hex_centers: List[Tuple[float, float, float]] = []
        for ring_idx, (count, r_frac, ang_off) in enumerate([(12, 0.80, 0.0), (8, 0.56, 0.28)]):
            for k in range(count):
                ang = (k / float(count)) * math.tau + ang_off + p * 0.18
                # In side view, concentrate facets on the forward-facing hemisphere
                if vw == "side" and (math.cos(ang) * facing_i) < -0.35:
                    continue
                hx = cx_f + tilt_x * 0.25 + math.cos(ang) * rx * r_frac
                hy = cy_f + math.sin(ang) * ry * r_frac
                # Skip facets directly over the deity's face center in front/3-4
                if ring_idx == 1 and abs(hx - cx_f) < rx * 0.34 and abs(hy - (cy_f - ry * 0.12)) < ry * 0.38:
                    continue
                # Foreshorten facet near rim
                edge_f = max(0.45, 1.0 - 0.38 * abs(math.cos(ang))) if vw != "front" else 0.86
                hex_centers.append((hx, hy, edge_f))

        for idx, (hx, hy, ef) in enumerate(hex_centers):
            pts_h: List[Tuple[float, float]] = []
            local_r = hex_r * (0.84 if idx >= 12 else 0.96)
            for v in range(6):
                va = math.radians(60 * v + 30)
                vx = hx + math.cos(va) * local_r * ef
                vy = hy + math.sin(va) * local_r
                pts_h.append((vx, vy))
            hp = _wobbly_poly_path(pts_h, jitter=1.1 * sc, seed=idx * 7 + boil, closed=True)
            shimmer = 0.16 + 0.14 * (0.5 + 0.5 * math.sin(p * math.tau * 2.0 + idx * 0.7))
            f_col = PALETTE["saffron_bright"] if idx % 3 != 0 else PALETTE["parchment_ivory"]
            out.append(
                f'<path d="{hp}" fill="{f_col}" fill-opacity="{shimmer * inten:.3f}" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.55 * sc:.2f}" stroke-opacity="0.58"/>'
            )
            # Inner golden crayon highlight bevel on every second hex
            if idx % 2 == 0:
                pts_in = [(hx + (px - hx) * 0.68, hy + (py - hy) * 0.68) for px, py in pts_h]
                hp_in = _wobbly_poly_path(pts_in, jitter=0.6 * sc, seed=idx * 13 + boil, closed=True)
                out.append(
                    f'<path d="{hp_in}" fill="none" stroke="{PALETTE["saffron_gold"]}" '
                    f'stroke-width="{1.2 * sc:.2f}" stroke-opacity="0.72"/>'
                )

        # Orbiting Mantra Filigree Ring (tilted celestial band with lotus beads & sacred ticks)
        band_rx = rx * 1.14
        band_ry = ry * 0.30 if vw != "side" else ry * 0.22
        band_rot = (-12.0 if vw == "3/4" else (0.0 if vw == "front" else -18.0)) * facing_i
        band_rot_rad = math.radians(band_rot)
        band_cy = cy_f + ry * 0.16
        band_path = _wobbly_ellipse_path(cx_f, band_cy, band_rx, band_ry, 32, 1.4 * sc, boil + 41, band_rot_rad)
        out.append(
            f'<path d="{band_path}" fill="none" stroke="{PALETTE["saffron_gold"]}" '
            f'stroke-width="{2.4 * sc:.2f}" stroke-dasharray="{14 * sc:.1f} {7 * sc:.1f}" stroke-opacity="0.78"/>'
        )
        cr_b = math.cos(band_rot_rad)
        sr_b = math.sin(band_rot_rad)
        for m_i in range(14):
            ang = (m_i / 14.0) * math.tau + p * math.tau * 0.6
            if math.sin(ang) < -0.15:
                continue
            lx = math.cos(ang) * band_rx
            ly = math.sin(ang) * band_ry
            mx = cx_f + lx * cr_b - ly * sr_b
            my = band_cy + lx * sr_b + ly * cr_b
            if m_i % 2 == 0:
                bead_r = (5.0 + 1.5 * math.sin(p * math.tau * 2.0 + m_i)) * sc
                bcol = PALETTE["parchment_ivory"] if m_i % 4 == 0 else PALETTE["saffron_bright"]
                out.append(
                    f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{bead_r:.2f}" fill="{bcol}" '
                    f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.4 * sc:.2f}"/>'
                )
            else:
                gw = 11.0 * sc
                gh = 8.5 * sc
                out.append(
                    f'<g transform="translate({mx:.2f},{my:.2f}) rotate({band_rot:.1f})">'
                    f'<line x1="{-gw:.1f}" y1="{-gh * 0.55:.1f}" x2="{gw:.1f}" y2="{-gh * 0.55:.1f}" '
                    f'stroke="{PALETTE["vermilion"]}" stroke-width="{2.0 * sc:.2f}" stroke-linecap="round"/>'
                    f'<path d="M {-gw * 0.55:.1f} {-gh * 0.5:.1f} Q 0 {gh * 0.65:.1f} {gw * 0.55:.1f} {-gh * 0.2:.1f}" '
                    f'fill="none" stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.6 * sc:.2f}" stroke-linecap="round"/>'
                    f'<circle cx="0" cy="{-gh * 0.95:.1f}" r="{1.9 * sc:.2f}" fill="{PALETTE["saffron_bright"]}" '
                    f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{0.9 * sc:.2f}"/>'
                    f'</g>'
                )

        # Crown Lotus Clasp at dome apex (sage-jade leaves + vermilion-saffron lotus)
        apex_x = cx_f + tilt_x * 0.15
        apex_y = cy_f - ry
        for lp_i, lp_ang in enumerate((-2.35, -1.95, -1.57, -1.19, -0.79)):
            plen = (28.0 if lp_i == 2 else 21.0) * sc
            pwid = (13.0 if lp_i == 2 else 10.0) * sc
            pcol = PALETTE["saffron_bright"] if lp_i == 2 else (PALETTE["vermilion_soft"] if lp_i in (1, 3) else PALETTE["sage_jade"])
            lpath = _lotus_petal_path(apex_x, apex_y + 4.0 * sc, lp_ang, plen, pwid, 0.7 * sc, lp_i + boil)
            out.append(
                f'<path d="{lpath}" fill="{pcol}" stroke="{PALETTE["ink_sepia"]}" '
                f'stroke-width="{1.6 * sc:.2f}" stroke-linejoin="round"/>'
            )

        out.append("</g>")

    # --- FRONT LAYER: Translucent front rim arc + Astra impact deflection flash only ---
    # (Leaves the center/face completely unobstructed when composited in front of actors!)
    if lay in ("full", "front"):
        out.append(f'<g id="{u}_front">')

        # 1. Translucent front rim arc (stroke-only perimeter, zero fill over center/face)
        out.append(
            f'<path d="{dome_outer}" fill="none" '
            f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{3.0 * sc:.2f}" stroke-opacity="0.72"/>'
        )
        out.append(
            f'<path d="{dome_inner}" fill="none" stroke="{PALETTE["parchment_ivory"]}" '
            f'stroke-width="{2.2 * sc:.2f}" stroke-opacity="0.78"/>'
        )

        # 2. Incoming Astra Impact Point + Glowing Saffron Ripple Rings + Deflected Sparks
        ix = cx_f + tilt_x * 0.15 + math.cos(imp_rad) * rx * 0.96
        iy = cy_f + math.sin(imp_rad) * ry * 0.96
        # Incoming Astra streak (warm vermilion-gold shaft deflected at shield surface)
        in_x = ix + math.cos(imp_rad) * rad * 0.62
        in_y = iy + math.sin(imp_rad) * rad * 0.62
        out.append(
            f'<line x1="{in_x:.2f}" y1="{in_y:.2f}" x2="{ix:.2f}" y2="{iy:.2f}" '
            f'stroke="{PALETTE["vermilion"]}" stroke-width="{7.5 * sc:.2f}" stroke-linecap="round" opacity="0.55"/>'
            f'<line x1="{in_x:.2f}" y1="{in_y:.2f}" x2="{ix:.2f}" y2="{iy:.2f}" '
            f'stroke="{PALETTE["parchment_ivory"]}" stroke-width="{3.2 * sc:.2f}" stroke-linecap="round" opacity="0.92"/>'
        )
        # Impact flash core
        flash_r = (36.0 + 10.0 * math.sin(p * math.tau * 3.0)) * sc
        out.append(f'<circle cx="{ix:.2f}" cy="{iy:.2f}" r="{flash_r:.2f}" fill="url(#{u}_imp_g)"/>')
        # 3 expanding saffron-ivory impact ripple rings tangential to the dome surface
        tangent_rot = imp_rad + math.pi * 0.5
        for r_i in range(3):
            rp = (p * 1.4 + r_i * 0.33) % 1.0
            rr_major = (26.0 + rp * 82.0) * sc
            rr_minor = rr_major * 0.42
            rop = max(0.08, (1.0 - rp) * 0.88 * inten)
            rpath = _wobbly_ellipse_path(ix, iy, rr_major, rr_minor, 20, 1.3 * sc, boil + r_i * 17, tangent_rot)
            rcol = PALETTE["parchment_ivory"] if r_i == 0 else (PALETTE["saffron_bright"] if r_i == 1 else PALETTE["saffron_gold"])
            out.append(
                f'<path d="{rpath}" fill="none" stroke="{rcol}" stroke-width="{(3.4 - r_i * 0.7) * sc:.2f}" '
                f'stroke-opacity="{rop:.3f}"/>'
            )
            out.append(
                f'<path d="{rpath}" fill="none" stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.0 * sc:.2f}" '
                f'stroke-opacity="{rop * 0.45:.3f}"/>'
            )

        # Deflected crayon sparks bursting off the impact point
        for s_i in range(7):
            s_ang = imp_rad + (s_i - 3) * 0.36 + 0.12 * math.sin(p * math.tau + s_i)
            s_dist0 = (16.0 + ((p * 2.0 + s_i * 0.19) % 1.0) * 32.0) * sc
            s_dist1 = s_dist0 + (18.0 + (s_i % 3) * 8.0) * sc
            sx0 = ix + math.cos(s_ang) * s_dist0
            sy0 = iy + math.sin(s_ang) * s_dist0
            sx1 = ix + math.cos(s_ang) * s_dist1
            sy1 = iy + math.sin(s_ang) * s_dist1
            scol = PALETTE["saffron_bright"] if s_i % 2 == 0 else PALETTE["vermilion_soft"]
            out.append(
                f'<line x1="{sx0:.2f}" y1="{sy0:.2f}" x2="{sx1:.2f}" y2="{sy1:.2f}" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{3.4 * sc:.2f}" stroke-linecap="round" opacity="0.65"/>'
                f'<line x1="{sx0:.2f}" y1="{sy0:.2f}" x2="{sx1:.2f}" y2="{sy1:.2f}" '
                f'stroke="{scol}" stroke-width="{1.9 * sc:.2f}" stroke-linecap="round" opacity="0.95"/>'
            )

        out.append("</g>")

    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 2. PRESET 2: monsoon_vajra_storm (`render_monsoon_storm_svg`)
# ---------------------------------------------------------------------------
def _cloud_puff_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    base_col: str,
    rim_col: str,
    seed: int,
    sc: float,
) -> str:
    """Draw a hand-drawn Ghibli/Shin-chan cumulus thundercloud cluster with warm ochre rim."""
    lobes = [
        (-0.55, 0.14, 0.44, 0.54),
        (-0.22, -0.18, 0.50, 0.66),
        (0.18, -0.22, 0.52, 0.68),
        (0.56, 0.08, 0.44, 0.52),
        (0.0, 0.16, 0.72, 0.46),
    ]
    parts: List[str] = []
    # Warm ochre/saffron lightning-lit under-rim
    rim_p = _wobbly_ellipse_path(cx, cy + ry * 0.24, rx * 0.94, ry * 0.48, 22, 2.2 * sc, seed + 5)
    parts.append(f'<path d="{rim_p}" fill="{rim_col}" fill-opacity="0.72"/>')
    # Main indigo-slate cumulus lobes
    for idx, (ox, oy, lx, ly) in enumerate(lobes):
        p_lobe = _wobbly_ellipse_path(
            cx + ox * rx, cy + oy * ry, rx * lx, ry * ly, 18, 2.0 * sc, seed + idx * 13
        )
        parts.append(
            f'<path d="{p_lobe}" fill="{base_col}" stroke="{PALETTE["ink_sepia"]}" '
            f'stroke-width="{2.2 * sc:.2f}" stroke-opacity="0.72"/>'
        )
    # Hand-drawn Ghibli/Shin-chan spiral wind-curl inside cloud belly
    sw_x = cx - rx * 0.18
    sw_y = cy + ry * 0.05
    parts.append(
        f'<path d="M {sw_x - 24 * sc:.1f} {sw_y + 6 * sc:.1f} '
        f'C {sw_x - 6 * sc:.1f} {sw_y - 16 * sc:.1f} {sw_x + 22 * sc:.1f} {sw_y - 12 * sc:.1f} '
        f'{sw_x + 16 * sc:.1f} {sw_y + 6 * sc:.1f} '
        f'C {sw_x + 12 * sc:.1f} {sw_y + 18 * sc:.1f} {sw_x - 4 * sc:.1f} {sw_y + 14 * sc:.1f} '
        f'{sw_x:.1f} {sw_y + 4 * sc:.1f}" '
        f'fill="none" stroke="{rim_col}" stroke-width="{2.0 * sc:.2f}" stroke-linecap="round" opacity="0.65"/>'
    )
    return "".join(parts)


def _forked_vajra_bolt_svg(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    seed: int,
    sc: float,
    opacity: float = 1.0,
) -> str:
    """Draw a crackling warm-amber & parchment-ivory forked Vajra lightning bolt (ZERO cold cyan!)."""
    steps = 7
    pts: List[Tuple[float, float]] = [(x0, y0)]
    for i in range(1, steps):
        t = i / float(steps)
        bx = x0 + (x1 - x0) * t + _hash_f(seed * 23 + i * 11) * 34.0 * sc
        by = y0 + (y1 - y0) * t + _hash_f(seed * 37 + i * 17) * 10.0 * sc
        pts.append((bx, by))
    pts.append((x1, y1))

    main_d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)

    # Secondary forks off vertices 2 and 4
    forks: List[str] = []
    for fi, fidx in enumerate((2, 4)):
        fx, fy = pts[fidx]
        dir_x = 1.0 if (seed + fi) % 2 == 0 else -1.0
        fpts = [
            (fx, fy),
            (fx + dir_x * 36.0 * sc, fy + 44.0 * sc),
            (fx + dir_x * 64.0 * sc, fy + 92.0 * sc),
        ]
        forks.append("M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in fpts))

    parts: List[str] = [f'<g opacity="{opacity:.3f}">']
    # Warm saffron-amber outer aura + sepia crayon ink outline + parchment-ivory core
    parts.append(
        f'<path d="{main_d}" fill="none" stroke="{PALETTE["saffron_gold"]}" '
        f'stroke-width="{13.0 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.34"/>'
        f'<path d="{main_d}" fill="none" stroke="{PALETTE["ink_sepia"]}" '
        f'stroke-width="{7.2 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
        f'<path d="{main_d}" fill="none" stroke="{PALETTE["saffron_bright"]}" '
        f'stroke-width="{4.8 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{main_d}" fill="none" stroke="{PALETTE["parchment_ivory"]}" '
        f'stroke-width="{2.2 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    for fd in forks:
        parts.append(
            f'<path d="{fd}" fill="none" stroke="{PALETTE["saffron_gold"]}" '
            f'stroke-width="{6.5 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.32"/>'
            f'<path d="{fd}" fill="none" stroke="{PALETTE["ink_sepia"]}" '
            f'stroke-width="{4.0 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.65"/>'
            f'<path d="{fd}" fill="none" stroke="{PALETTE["saffron_bright"]}" '
            f'stroke-width="{2.5 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{fd}" fill="none" stroke="{PALETTE["parchment_ivory"]}" '
            f'stroke-width="{1.2 * sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def render_monsoon_storm_svg(
    width: int = 1280,
    height: int = 720,
    phase: float = 0.5,
    view: str = "3/4",
    wind_angle: float = 16.0,
    lightning_count: int = 2,
    rain_density: float = 1.0,
    intensity: float = 1.0,
    scale: float = 1.0,
    layer: str = "all",
    uid: Optional[str] = None,
) -> str:
    """Render swirling warm indigo-slate & ochre Ghibli/Shin-chan monsoon thunderclouds,
    diagonal parchment-ivory rain streaks, and crackling warm-amber forked lightning bolts.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    sc = _safe_float(scale, 1.0, 0.2, 4.0) * (min(w, h) / 720.0)
    w_deg = _safe_float(wind_angle, 16.0, -45.0, 45.0)
    l_cnt = _safe_int(lightning_count, 2, 0, 5)
    r_den = _safe_float(rain_density, 1.0, 0.0, 2.5)
    inten = _safe_float(intensity, 1.0, 0.1, 2.0)
    lay = str(layer or "all").strip().lower()
    if lay not in ("all", "back", "front"):
        lay = "all"
    u = _make_uid(uid, "mvs")
    boil = _boil_step(p, 8)

    # Adjust wind slant per camera view
    if vw == "front":
        eff_wind_deg = w_deg * 0.55
    elif vw == "side":
        eff_wind_deg = max(22.0, abs(w_deg) * 1.45) * (1.0 if w_deg >= 0 else -1.0)
    else:
        eff_wind_deg = w_deg

    out: List[str] = [f'<g id="{u}_root">']

    # --- BACK LAYER: Swirling monsoon thunderclouds + warm-amber Vajra lightning ---
    if lay in ("all", "back"):
        out.append(f'<g id="{u}_back">')
        drift = math.sin(p * math.tau) * 18.0 * sc

        # Distant ochre-slate storm horizon mist
        out.append(
            f'<ellipse cx="{w * 0.5:.1f}" cy="{h * 0.22:.1f}" rx="{w * 0.62:.1f}" ry="{h * 0.24:.1f}" '
            f'fill="{PALETTE["indigo_deep"]}" fill-opacity="{0.36 * inten:.3f}"/>'
        )

        # Thundercloud canopy positions adapted to view (leaving clean headroom for deity)
        if vw == "front":
            clouds = [
                (0.14, 0.14, 175.0, 74.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
                (0.86, 0.14, 175.0, 74.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
                (0.32, 0.10, 165.0, 68.0, PALETTE["indigo_slate"], PALETTE["saffron_bright"]),
                (0.68, 0.10, 165.0, 68.0, PALETTE["indigo_slate"], PALETTE["saffron_bright"]),
                (0.50, 0.08, 155.0, 62.0, PALETTE["indigo_mid"], PALETTE["saffron_gold"]),
            ]
        elif vw == "side":
            clouds = [
                (0.18, 0.12, 200.0, 72.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
                (0.48, 0.10, 195.0, 68.0, PALETTE["indigo_slate"], PALETTE["saffron_gold"]),
                (0.80, 0.13, 215.0, 78.0, PALETTE["indigo_deep"], PALETTE["saffron_bright"]),
                (0.92, 0.24, 155.0, 58.0, PALETTE["indigo_mid"], PALETTE["ochre_warm"]),
            ]
        else:  # 3/4
            clouds = [
                (0.15, 0.13, 185.0, 72.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
                (0.42, 0.09, 175.0, 66.0, PALETTE["indigo_slate"], PALETTE["saffron_gold"]),
                (0.74, 0.11, 205.0, 76.0, PALETTE["indigo_deep"], PALETTE["saffron_bright"]),
                (0.91, 0.20, 165.0, 62.0, PALETTE["indigo_mid"], PALETTE["ochre_warm"]),
            ]

        for ci, (fx, fy, crx, cry, ccol, rcol) in enumerate(clouds):
            cx_c = w * fx + drift * (0.7 + 0.3 * (ci % 2))
            cy_c = h * fy + math.cos(p * math.tau + ci) * 4.5 * sc
            out.append(_cloud_puff_svg(cx_c, cy_c, crx * sc, cry * sc, ccol, rcol, ci * 19 + boil, sc))

        # Crackling warm-amber Vajra lightning bolts placed cleanly flanking the deity
        bolt_anchors = [
            (0.20, 0.16, 0.13, 0.72),
            (0.82, 0.15, 0.88, 0.70),
            (0.32, 0.14, 0.27, 0.56),
            (0.71, 0.14, 0.76, 0.58),
            (0.11, 0.20, 0.07, 0.64),
        ]
        for bi in range(min(l_cnt, len(bolt_anchors))):
            bx0, by0, bx1, by1 = bolt_anchors[bi]
            # Flicker pulse so lightning feels alive across animation frames
            flick = 0.76 + 0.24 * math.sin((p * 3.0 + bi * 0.41) * math.tau)
            out.append(
                _forked_vajra_bolt_svg(
                    w * bx0, h * by0, w * bx1, h * by1, seed=bi * 31 + boil, sc=sc, opacity=min(1.0, flick * inten)
                )
            )
            # Warm saffron flash glow in cloud belly where bolt originates
            out.append(
                f'<ellipse cx="{w * bx0:.1f}" cy="{h * by0:.1f}" rx="{72 * sc:.1f}" ry="{34 * sc:.1f}" '
                f'fill="{PALETTE["saffron_bright"]}" fill-opacity="{0.28 * flick * inten:.3f}"/>'
            )

        # Swirling ochre-parchment wind ribbons sweeping behind the deity
        for wi in range(3):
            wy = h * (0.36 + wi * 0.18)
            wshift = ((p + wi * 0.33) % 1.0) * 140.0 * sc - 70.0 * sc
            out.append(
                f'<path d="M {w * 0.05 + wshift:.1f} {wy:.1f} '
                f'Q {w * 0.32 + wshift:.1f} {wy - 26 * sc:.1f} {w * 0.58 + wshift:.1f} {wy + 8 * sc:.1f} '
                f'T {w * 0.94 + wshift:.1f} {wy - 14 * sc:.1f}" '
                f'fill="none" stroke="{PALETTE["parchment_aged"]}" stroke-width="{2.6 * sc:.2f}" '
                f'stroke-linecap="round" stroke-dasharray="{34 * sc:.1f} {18 * sc:.1f}" opacity="0.34"/>'
            )
        out.append("</g>")

    # --- FRONT LAYER: Diagonal parchment-ivory rain streaks & ground splash ticks ---
    if lay in ("all", "front"):
        out.append(f'<g id="{u}_front">')
        rain_count = int(round(78 * r_den))
        rad_w = math.radians(eff_wind_deg)
        dx_u = -math.sin(rad_w)
        dy_u = math.cos(rad_w)
        for ri in range(rain_count):
            # Continuous scrolling rain motion driven by phase
            base_x = ((_hash_f(ri * 17 + 3) + 1.0) * 0.5) * (w * 1.18) - w * 0.09
            base_y = ((((_hash_f(ri * 29 + 11) + 1.0) * 0.5) + p * (1.35 + (ri % 3) * 0.25)) % 1.05) * h
            rlen = (34.0 + (ri % 4) * 14.0) * sc
            x2 = base_x + dx_u * rlen
            y2 = base_y + dy_u * rlen
            # Slightly softer over the central face box so deity remains readable
            in_center = (w * 0.36 < base_x < w * 0.64) and (h * 0.24 < base_y < h * 0.64)
            rop = (0.28 if in_center else 0.74) * inten
            rcol = PALETTE["parchment_ivory"] if ri % 3 != 0 else PALETTE["saffron_bright"]
            sw = (1.5 if in_center else 2.0) * sc
            out.append(
                f'<line x1="{base_x:.1f}" y1="{base_y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{rcol}" stroke-width="{sw:.2f}" stroke-linecap="round" opacity="{min(0.85, rop):.3f}"/>'
            )

        # Ground rain splash crowns along lower floor plane
        splash_y = h * 0.87
        for si in range(12):
            sx = w * (0.07 + si * 0.078) + _hash_f(si * 43 + boil) * 14.0 * sc
            sy = splash_y + _hash_f(si * 53) * 18.0 * sc
            sp = (p * 2.5 + si * 0.19) % 1.0
            sr = (6.0 + sp * 14.0) * sc
            sop = max(0.1, (1.0 - sp) * 0.65 * inten)
            out.append(
                f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{sr:.1f}" ry="{sr * 0.32:.1f}" '
                f'fill="none" stroke="{PALETTE["parchment_ivory"]}" stroke-width="{1.5 * sc:.2f}" '
                f'opacity="{sop:.3f}"/>'
            )
        out.append("</g>")

    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 3. PRESET 3: sudarshana_vortex_portal (`render_celestial_portal_svg`)
# ---------------------------------------------------------------------------
def render_celestial_portal_svg(
    cx: float = 640.0,
    cy: float = 360.0,
    radius: float = 235.0,
    phase: float = 0.5,
    view: str = "3/4",
    spin_dir: int = 1,
    intensity: float = 1.0,
    scale: float = 1.0,
    layer: str = "all",
    uid: Optional[str] = None,
) -> str:
    """Render a spinning concentric golden-vermilion Sudarshana celestial vortex portal.

    Features:
      - Perspective-foreshortened vortex across `front` (circular), `3/4` (0.78x ellipse),
        and `side` (0.44x vertical gateway rift).
      - Counter-rotating concentric golden-vermilion rings, ancient Yantra interlocking
        star-spokes, spiraling hand-drawn lotus petals, and swirling parchment light-motes.
    """
    cx_f = _safe_float(cx, 640.0, -4000.0, 12000.0)
    cy_f = _safe_float(cy, 360.0, -4000.0, 12000.0)
    sc = _safe_float(scale, 1.0, 0.1, 6.0)
    rad = _safe_float(radius, 235.0, 28.0, 2000.0) * sc
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    sdir = -1 if _safe_float(spin_dir, 1.0) < 0 else 1
    inten = _safe_float(intensity, 1.0, 0.1, 2.0)
    lay = str(layer or "all").strip().lower()
    if lay not in ("all", "back", "front"):
        lay = "all"
    u = _make_uid(uid, "svp")
    boil = _boil_step(p, 8)

    # View foreshortening ratio
    if vw == "front":
        ax = 1.0
        depth_dx = 0.0
    elif vw == "side":
        ax = 0.44
        depth_dx = -rad * 0.14
    else:  # 3/4
        ax = 0.78
        depth_dx = -rad * 0.07

    out: List[str] = [f'<g id="{u}_root">']
    out.append(
        f'<defs>'
        f'<radialGradient id="{u}_rift_g" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["parchment_cream"]}" stop-opacity="{0.94 * inten:.3f}"/>'
        f'<stop offset="32%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.82 * inten:.3f}"/>'
        f'<stop offset="64%" stop-color="{PALETTE["saffron_gold"]}" stop-opacity="{0.66 * inten:.3f}"/>'
        f'<stop offset="86%" stop-color="{PALETTE["vermilion"]}" stop-opacity="{0.48 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["vermilion_deep"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    # --- BACK LAYER: Full spinning vortex rift, yantra spokes & outer lotus ring ---
    if lay in ("all", "back"):
        out.append(f'<g id="{u}_back">')

        # Outer vermilion-gold cosmic glow disc
        out.append(
            f'<ellipse cx="{cx_f + depth_dx:.2f}" cy="{cy_f:.2f}" '
            f'rx="{rad * 1.16 * ax:.2f}" ry="{rad * 1.16:.2f}" fill="url(#{u}_rift_g)"/>'
        )

        # Concentric hand-drawn vortex rings with staggered depth parallax
        ring_specs = [
            (1.04, PALETTE["vermilion_deep"], 3.4, 0.76, 1.0),
            (0.92, PALETTE["saffron_gold"], 3.0, 0.88, 0.75),
            (0.76, PALETTE["vermilion"], 2.6, 0.82, 0.50),
            (0.58, PALETTE["saffron_bright"], 2.4, 0.90, 0.25),
            (0.38, PALETTE["parchment_ivory"], 2.2, 0.92, 0.0),
        ]
        for r_idx, (rf, rcol, rsw, rop, df) in enumerate(ring_specs):
            rcx = cx_f + depth_dx * df
            rpath = _wobbly_ellipse_path(rcx, cy_f, rad * rf * ax, rad * rf, 30, 1.8 * sc, boil + r_idx * 17)
            dash = f' stroke-dasharray="{18 * sc:.1f} {8 * sc:.1f}"' if r_idx in (1, 3) else ""
            out.append(
                f'<path d="{rpath}" fill="none" stroke="{PALETTE["ink_sepia"]}" '
                f'stroke-width="{(rsw + 1.8) * sc:.2f}" stroke-opacity="{rop * 0.45:.3f}"{dash}/>'
                f'<path d="{rpath}" fill="none" stroke="{rcol}" '
                f'stroke-width="{rsw * sc:.2f}" stroke-opacity="{rop:.3f}"{dash}/>'
            )

        # Ancient Yantra interlocking star-triangles & Sudarshana spokes
        rot_yantra = sdir * p * math.tau * 0.5
        for tri_i in range(2):
            tri_pts: List[Tuple[float, float]] = []
            base_a = rot_yantra + (0.0 if tri_i == 0 else math.pi / 3.0)
            for v in range(3):
                va = base_a + v * (math.tau / 3.0)
                tri_pts.append((cx_f + math.cos(va) * rad * 0.72 * ax, cy_f + math.sin(va) * rad * 0.72))
            tp = _wobbly_poly_path(tri_pts, jitter=1.4 * sc, seed=boil + tri_i * 23, closed=True)
            tcol = PALETTE["saffron_bright"] if tri_i == 0 else PALETTE["vermilion_soft"]
            out.append(
                f'<path d="{tp}" fill="none" stroke="{PALETTE["ink_sepia"]}" '
                f'stroke-width="{3.4 * sc:.2f}" stroke-opacity="0.55"/>'
                f'<path d="{tp}" fill="none" stroke="{tcol}" '
                f'stroke-width="{1.9 * sc:.2f}" stroke-opacity="0.86"/>'
            )

        # 12 radial Sudarshana chakra spokes + serrated outer teeth
        spoke_rot = sdir * p * math.tau * 0.75
        for sp_i in range(12):
            ang = spoke_rot + (sp_i / 12.0) * math.tau
            x_in = cx_f + math.cos(ang) * rad * 0.36 * ax
            y_in = cy_f + math.sin(ang) * rad * 0.36
            x_out = cx_f + math.cos(ang) * rad * 0.90 * ax
            y_out = cy_f + math.sin(ang) * rad * 0.90
            out.append(
                f'<line x1="{x_in:.2f}" y1="{y_in:.2f}" x2="{x_out:.2f}" y2="{y_out:.2f}" '
                f'stroke="{PALETTE["saffron_gold"]}" stroke-width="{1.8 * sc:.2f}" '
                f'stroke-linecap="round" opacity="0.62"/>'
            )
            # Serrated Sudarshana flame-tooth along outer rim
            t_ang2 = ang + 0.16 * sdir
            tx1 = cx_f + math.cos(ang) * rad * 0.94 * ax
            ty1 = cy_f + math.sin(ang) * rad * 0.94
            tx2 = cx_f + math.cos(t_ang2) * rad * 1.10 * ax
            ty2 = cy_f + math.sin(t_ang2) * rad * 1.10
            tx3 = cx_f + math.cos(ang + 0.24 * sdir) * rad * 0.93 * ax
            ty3 = cy_f + math.sin(ang + 0.24 * sdir) * rad * 0.93
            tooth_p = _wobbly_poly_path([(tx1, ty1), (tx2, ty2), (tx3, ty3)], 0.8 * sc, sp_i + boil, closed=True)
            t_fill = PALETTE["saffron_gold"] if sp_i % 2 == 0 else PALETTE["vermilion"]
            out.append(
                f'<path d="{tooth_p}" fill="{t_fill}" fill-opacity="0.78" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.5 * sc:.2f}"/>'
            )

        # Spiraling hand-drawn lotus petals around the vortex perimeter (counter-rotating)
        petal_rot = -sdir * p * math.tau * 0.35
        for pt_i in range(16):
            ang = petal_rot + (pt_i / 16.0) * math.tau
            px = cx_f + math.cos(ang) * rad * 0.78 * ax
            py = cy_f + math.sin(ang) * rad * 0.78
            # Angle petal slightly along spiral tangent
            tang_ang = ang + sdir * 0.28
            plen = (36.0 + (pt_i % 2) * 8.0) * sc
            pwid = 16.0 * sc * (0.65 + 0.35 * ax)
            pcol = (
                PALETTE["vermilion_soft"]
                if pt_i % 3 == 0
                else (PALETTE["saffron_bright"] if pt_i % 3 == 1 else PALETTE["parchment_ivory"])
            )
            pp = _lotus_petal_path(px, py, tang_ang, plen, pwid, 0.9 * sc, pt_i * 7 + boil)
            out.append(
                f'<path d="{pp}" fill="{pcol}" fill-opacity="0.82" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.6 * sc:.2f}"/>'
            )

        out.append("</g>")

    # --- FRONT LAYER: Swirling parchment light-motes & foreground spiral energy wisps ---
    if lay in ("all", "front"):
        out.append(f'<g id="{u}_front">')
        # Swirling parchment-ivory & saffron light motes spiraling out of the portal
        for mi in range(30):
            mp = (p + mi * 0.047) % 1.0
            m_ang = sdir * (mp * math.tau * 1.4 + mi * 0.78)
            m_r = rad * (0.45 + mp * 0.72)
            mx = cx_f + math.cos(m_ang) * m_r * ax
            my = cy_f + math.sin(m_ang) * m_r
            # Keep motes lighter in center face region
            if abs(mx - cx_f) < rad * 0.30 * ax and abs(my - cy_f) < rad * 0.32:
                continue
            mr = (2.6 + (1.0 - mp) * 4.4) * sc
            mcol = PALETTE["parchment_ivory"] if mi % 2 == 0 else PALETTE["saffron_bright"]
            mop = max(0.15, (1.0 - mp * 0.75) * 0.92 * inten)
            out.append(
                f'<circle cx="{mx:.2f}" cy="{my:.2f}" r="{mr:.2f}" fill="{mcol}" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{1.0 * sc:.2f}" opacity="{mop:.3f}"/>'
            )

        # 3 delicate foreground spiral wind-arcs hugging outer rim
        for arc_i in range(3):
            a0 = sdir * (p * math.tau + arc_i * (math.tau / 3.0))
            a1 = a0 + sdir * 0.85
            a_mid = (a0 + a1) * 0.5
            r_arc = rad * (1.05 + arc_i * 0.05)
            x0 = cx_f + math.cos(a0) * r_arc * ax
            y0 = cy_f + math.sin(a0) * r_arc
            xm = cx_f + math.cos(a_mid) * (r_arc * 1.08) * ax
            ym = cy_f + math.sin(a_mid) * (r_arc * 1.08)
            x1 = cx_f + math.cos(a1) * (r_arc * 0.96) * ax
            y1 = cy_f + math.sin(a1) * (r_arc * 0.96)
            out.append(
                f'<path d="M {x0:.1f} {y0:.1f} Q {xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
                f'fill="none" stroke="{PALETTE["parchment_ivory"]}" stroke-width="{2.6 * sc:.2f}" '
                f'stroke-linecap="round" opacity="0.72"/>'
            )
        out.append("</g>")

    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 4. PRESET 4: brahmastra_sky_split (`render_sky_split_beam_svg`)
# ---------------------------------------------------------------------------
def render_sky_split_beam_svg(
    width: int = 1280,
    height: int = 720,
    cx: Optional[float] = None,
    phase: float = 0.5,
    view: str = "3/4",
    intensity: float = 1.0,
    scale: float = 1.0,
    layer: str = "all",
    uid: Optional[str] = None,
) -> str:
    """Render a dramatic parting warm cloud sea with a towering saffron-gold &
    warm-ivory vertical sky-pillar beam, horizontal shockwave cloud rings, and rising embers.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    sc = _safe_float(scale, 1.0, 0.2, 4.0) * (min(w, h) / 720.0)
    inten = _safe_float(intensity, 1.0, 0.1, 2.0)
    lay = str(layer or "all").strip().lower()
    if lay not in ("all", "back", "front"):
        lay = "all"
    u = _make_uid(uid, "bss")
    boil = _boil_step(p, 8)

    default_cx = w * (0.50 if vw == "front" else (0.52 if vw == "3/4" else 0.64))
    beam_x = _safe_float(cx, default_cx, w * 0.08, w * 0.92) if cx is not None else default_cx

    pulse = 1.0 + 0.06 * math.sin(p * math.tau * 2.0)
    beam_w = (182.0 if vw == "front" else (166.0 if vw == "3/4" else 148.0)) * sc * pulse
    ground_y = h * 0.86

    out: List[str] = [f'<g id="{u}_root">']
    out.append(
        f'<defs>'
        f'<linearGradient id="{u}_beam_g" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["vermilion_soft"]}" stop-opacity="0.0"/>'
        f'<stop offset="18%" stop-color="{PALETTE["saffron_gold"]}" stop-opacity="{0.52 * inten:.3f}"/>'
        f'<stop offset="38%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.82 * inten:.3f}"/>'
        f'<stop offset="50%" stop-color="{PALETTE["parchment_cream"]}" stop-opacity="{0.94 * inten:.3f}"/>'
        f'<stop offset="62%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.82 * inten:.3f}"/>'
        f'<stop offset="82%" stop-color="{PALETTE["saffron_gold"]}" stop-opacity="{0.52 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["vermilion_soft"]}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_base_g" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["parchment_ivory"]}" stop-opacity="{0.82 * inten:.3f}"/>'
        f'<stop offset="45%" stop-color="{PALETTE["saffron_bright"]}" stop-opacity="{0.50 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["saffron_gold"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    # --- BACK LAYER: Parted warm cloud sea + towering vertical saffron-ivory sky pillar ---
    if lay in ("all", "back"):
        out.append(f'<g id="{u}_back">')

        # 1. Towering vertical sky-pillar beam
        out.append(
            f'<rect x="{beam_x - beam_w * 0.92:.1f}" y="0" width="{beam_w * 1.84:.1f}" height="{ground_y:.1f}" '
            f'fill="url(#{u}_beam_g)"/>'
        )
        # Hand-drawn vertical crayon energy-streaks rising inside the pillar
        for si in range(9):
            sx = beam_x + (si - 4) * (beam_w * 0.16)
            sy_off = ((p * 1.8 + si * 0.17) % 1.0) * h * 0.25
            scol = PALETTE["parchment_ivory"] if si % 2 == 0 else PALETTE["saffron_gold"]
            sw = (2.8 if abs(si - 4) <= 1 else 1.8) * sc
            out.append(
                f'<line x1="{sx:.1f}" y1="{max(0.0, 20.0 - sy_off):.1f}" x2="{sx:.1f}" y2="{ground_y - 10.0 * sc:.1f}" '
                f'stroke="{scol}" stroke-width="{sw:.2f}" stroke-dasharray="{48 * sc:.1f} {22 * sc:.1f}" '
                f'stroke-linecap="round" opacity="0.62"/>'
            )

        # 2. Dramatic Parting Warm Cloud Sea (pushed outward left & right from beam_x)
        part_shift = (18.0 + 14.0 * math.sin(p * math.tau)) * sc
        left_clouds = [
            (beam_x - beam_w * 1.15 - part_shift, h * 0.18, 175.0, 68.0, PALETTE["indigo_slate"], PALETTE["saffron_bright"]),
            (beam_x - beam_w * 2.10 - part_shift * 0.7, h * 0.14, 210.0, 78.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
            (beam_x - beam_w * 1.50 - part_shift * 0.9, h * 0.30, 155.0, 56.0, PALETTE["dusk_plum"], PALETTE["saffron_gold"]),
        ]
        right_clouds = [
            (beam_x + beam_w * 1.15 + part_shift, h * 0.18, 175.0, 68.0, PALETTE["indigo_slate"], PALETTE["saffron_bright"]),
            (beam_x + beam_w * 2.10 + part_shift * 0.7, h * 0.14, 210.0, 78.0, PALETTE["indigo_deep"], PALETTE["ochre_warm"]),
            (beam_x + beam_w * 1.50 + part_shift * 0.9, h * 0.30, 155.0, 56.0, PALETTE["dusk_plum"], PALETTE["saffron_gold"]),
        ]
        for ci, (cx_c, cy_c, crx, cry, ccol, rcol) in enumerate(left_clouds + right_clouds):
            out.append(_cloud_puff_svg(cx_c, cy_c, crx * sc, cry * sc, ccol, rcol, ci * 29 + boil, sc))

        # 3. Ground impact warm glow disc
        out.append(
            f'<ellipse cx="{beam_x:.1f}" cy="{ground_y:.1f}" rx="{beam_w * 1.85:.1f}" ry="{44.0 * sc:.1f}" '
            f'fill="url(#{u}_base_g)"/>'
        )
        out.append("</g>")

    # --- FRONT LAYER: Horizontal shockwave cloud rings & rising golden ember motes ---
    if lay in ("all", "front"):
        out.append(f'<g id="{u}_front">')

        # Horizontal shockwave cloud rings expanding around the pillar at 3 altitudes
        ring_alts = [
            (h * 0.22, beam_w * 1.45, 28.0 * sc, 0.0),
            (h * 0.50, beam_w * 1.25, 24.0 * sc, 0.33),
            (ground_y - 6.0 * sc, beam_w * 1.72, 34.0 * sc, 0.66),
        ]
        for ri, (ry_pos, base_rx, base_ry, phase_off) in enumerate(ring_alts):
            rp = (p + phase_off) % 1.0
            cur_rx = base_rx * (0.86 + rp * 0.42)
            cur_ry = base_ry * (0.88 + rp * 0.30)
            rop = max(0.18, (1.0 - rp * 0.65) * 0.84 * inten)
            # Draw front-facing shockwave arc (so it wraps cleanly around the beam without blocking face)
            if ri == 1:
                # Mid-air shockwave ring drawn as translucent rim strokes
                rpath = _wobbly_ellipse_path(beam_x, ry_pos, cur_rx, cur_ry, 26, 1.5 * sc, boil + ri * 17)
                out.append(
                    f'<path d="{rpath}" fill="none" stroke="{PALETTE["parchment_ivory"]}" '
                    f'stroke-width="{3.4 * sc:.2f}" stroke-opacity="{rop * 0.62:.3f}"/>'
                    f'<path d="{rpath}" fill="none" stroke="{PALETTE["saffron_gold"]}" '
                    f'stroke-width="{1.8 * sc:.2f}" stroke-opacity="{rop * 0.72:.3f}"/>'
                )
            else:
                rpath = _wobbly_ellipse_path(beam_x, ry_pos, cur_rx, cur_ry, 28, 1.8 * sc, boil + ri * 19)
                out.append(
                    f'<path d="{rpath}" fill="none" stroke="{PALETTE["ink_sepia"]}" '
                    f'stroke-width="{4.8 * sc:.2f}" stroke-opacity="{rop * 0.42:.3f}"/>'
                    f'<path d="{rpath}" fill="none" stroke="{PALETTE["parchment_ivory"]}" '
                    f'stroke-width="{3.6 * sc:.2f}" stroke-opacity="{rop:.3f}"/>'
                    f'<path d="{rpath}" fill="none" stroke="{PALETTE["saffron_bright"]}" '
                    f'stroke-width="{1.9 * sc:.2f}" stroke-opacity="{rop:.3f}"/>'
                )

        # Rising warm ember motes floating upward along the pillar flanks
        for ei in range(28):
            ep = (p * 1.15 + ei * 0.037) % 1.0
            side_sign = -1.0 if ei % 2 == 0 else 1.0
            spread = beam_w * (0.55 + ((_hash_f(ei * 31) + 1.0) * 0.5) * 1.45)
            ex = beam_x + side_sign * spread + math.sin(ep * math.tau * 2.0 + ei) * 16.0 * sc
            ey = ground_y - ep * (h * 0.82)
            er = (2.2 + (1.0 - ep) * 4.2) * sc
            ecol = (
                PALETTE["parchment_ivory"]
                if ei % 3 == 0
                else (PALETTE["saffron_bright"] if ei % 3 == 1 else PALETTE["vermilion_soft"])
            )
            eop = max(0.14, (1.0 - ep * 0.72) * 0.90 * inten)
            out.append(
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.2f}" fill="{ecol}" '
                f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{0.95 * sc:.2f}" opacity="{eop:.3f}"/>'
            )

        out.append("</g>")

    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 5. UNIFIED STANDALONE FRAME BUILDER (`divine_storm_barrier_frame`)
# ---------------------------------------------------------------------------
def divine_storm_barrier_frame(
    preset: str = "kavacha_lotus_barrier",
    canon: str = "durga",
    phase: float = 0.5,
    view: str = "3/4",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
) -> str:
    """Render a complete standalone warm-crayon SVG frame for any of the 4 Divine Storms,
    Celestial Kavacha Barriers & Cosmic Vortex Portals presets, with `crayon_human.DEFS`
    embedded and zero duplicate SVG IDs.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase)
    vw = _norm_view(view, "3/4")
    bg_hex = _safe_hex(bg, PALETTE["parchment_bg"])
    pr = str(preset or "kavacha_lotus_barrier").strip().lower()
    if pr not in DIVINE_STORM_BARRIER_PRESETS:
        pr = "kavacha_lotus_barrier"
    u = _make_uid(uid, "dsbf")
    unit = min(w, h) / 720.0

    # Tailored warm-crayon sky backdrop per preset
    if pr == "monsoon_vajra_storm":
        sky_top = PALETTE["indigo_deep"]
        sky_mid = PALETTE["indigo_slate"]
        sky_bot = PALETTE["sky_dusk_amber"]
        ground_col = PALETTE["ground_shadow"]
    elif pr == "sudarshana_vortex_portal":
        sky_top = PALETTE["dusk_plum"]
        sky_mid = PALETTE["sky_dusk_amber"]
        sky_bot = bg_hex
        ground_col = PALETTE["ground_ochre"]
    elif pr == "brahmastra_sky_split":
        sky_top = PALETTE["indigo_slate"]
        sky_mid = PALETTE["sky_apricot"]
        sky_bot = bg_hex
        ground_col = PALETTE["ground_ochre"]
    else:  # kavacha_lotus_barrier
        sky_top = PALETTE["sky_apricot"]
        sky_mid = PALETTE["parchment_ivory"]
        sky_bot = bg_hex
        ground_col = PALETTE["ground_ochre"]

    # Ground strip for spatial grounding
    floor_y = h * 0.84
    ground_svg = (
        f'<rect x="0" y="{floor_y:.1f}" width="{w_int}" height="{h - floor_y + 2:.1f}" '
        f'fill="{ground_col}" fill-opacity="0.46"/>'
        f'<line x1="0" y1="{floor_y:.1f}" x2="{w_int}" y2="{floor_y:.1f}" '
        f'stroke="{PALETTE["ink_sepia"]}" stroke-width="{2.0 * unit:.2f}" stroke-opacity="0.42"/>'
    )

    body_layers: List[str] = [ground_svg]

    if pr == "kavacha_lotus_barrier":
        cx_f = 0.50 if vw == "front" else (0.46 if vw == "3/4" else 0.42)
        fx_cx = w * cx_f
        fx_cy = h * 0.52
        back_fx = render_kavacha_barrier_svg(
            cx=fx_cx, cy=fx_cy, radius=258.0, phase=p, view=vw,
            impact_angle=-26.0, intensity=1.0, scale=unit, layer="back", uid=f"{u}_kb"
        )
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.36, 0.36, "fierce", u)
        front_fx = render_kavacha_barrier_svg(
            cx=fx_cx, cy=fx_cy, radius=258.0, phase=p, view=vw,
            impact_angle=-26.0, intensity=1.0, scale=unit, layer="front", uid=f"{u}_kf"
        )
        body_layers.extend([back_fx, fig_svg, front_fx])

    elif pr == "monsoon_vajra_storm":
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.44)
        back_fx = render_monsoon_storm_svg(
            width=w_int, height=h_int, phase=p, view=vw,
            wind_angle=16.0, lightning_count=2, rain_density=1.0,
            intensity=1.0, scale=1.0, layer="back", uid=f"{u}_mb"
        )
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.37, 0.36, "determined", u)
        front_fx = render_monsoon_storm_svg(
            width=w_int, height=h_int, phase=p, view=vw,
            wind_angle=16.0, lightning_count=2, rain_density=1.0,
            intensity=1.0, scale=1.0, layer="front", uid=f"{u}_mf"
        )
        body_layers.extend([back_fx, fig_svg, front_fx])

    elif pr == "sudarshana_vortex_portal":
        cx_f = 0.50 if vw == "front" else (0.48 if vw == "3/4" else 0.52)
        portal_cx = w * (cx_f if vw != "side" else 0.38)
        portal_cy = h * 0.48
        back_fx = render_celestial_portal_svg(
            cx=portal_cx, cy=portal_cy, radius=268.0, phase=p, view=vw,
            spin_dir=1, intensity=1.0, scale=unit, layer="back", uid=f"{u}_pb"
        )
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.36, 0.36, "serene", u)
        front_fx = render_celestial_portal_svg(
            cx=portal_cx, cy=portal_cy, radius=268.0, phase=p, view=vw,
            spin_dir=1, intensity=1.0, scale=unit, layer="front", uid=f"{u}_pf"
        )
        body_layers.extend([back_fx, fig_svg, front_fx])

    else:  # brahmastra_sky_split
        cx_f = 0.50 if vw == "front" else (0.46 if vw == "3/4" else 0.38)
        beam_cx = w * (0.50 if vw == "front" else (0.56 if vw == "3/4" else 0.64))
        back_fx = render_sky_split_beam_svg(
            width=w_int, height=h_int, cx=beam_cx, phase=p, view=vw,
            intensity=1.0, scale=1.0, layer="back", uid=f"{u}_sb"
        )
        fig_svg = _render_canon_figure_svg(canon, vw, w, h, cx_f, 0.37, 0.36, "heroic", u)
        front_fx = render_sky_split_beam_svg(
            width=w_int, height=h_int, cx=beam_cx, phase=p, view=vw,
            intensity=1.0, scale=1.0, layer="front", uid=f"{u}_sf"
        )
        body_layers.extend([back_fx, fig_svg, front_fx])

    grain_svg = _crayon_grain_overlay(w, h, u, p, opacity=0.14)
    crayon_defs = _get_crayon_human_defs()

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w_int} {h_int}" width="{w_int}" height="{h_int}" id="{u}_svg">'
        f'<defs>'
        f'{crayon_defs}'
        f'<clipPath id="{u}_vclip"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f'<linearGradient id="{u}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="56%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g clip-path="url(#{u}_vclip)">'
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="url(#{u}_sky)"/>'
        f'{"".join(body_layers)}'
        f'{grain_svg}'
        f'</g>'
        f'</svg>'
    )
