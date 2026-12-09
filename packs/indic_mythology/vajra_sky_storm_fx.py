"""Indra's Sky-Throw Vajra Lightning Storm FX Module (v70.0.0).

Cinema-grade 4-phase choreographed Vajra Sky-Storm animation engine:
  Phase 1 (0.00-0.26) — Skyward Hurl: Caster winds up and hurls the crackling
      double-pronged golden Vajra upward along a soaring arc with 12 Hz warm-crayon
      spinning motion smears and golden-amber trailing sparks.
  Phase 2 (0.26-0.54) — Celestial Storm-Cloud Charge: Spinning Vajra hovers high
      inside swirling warm-indigo/ochre/parchment Ghibli thunderhead clouds,
      expanding concentric warm-amber electric mandala rings and jagged horizontal
      sheet-lightning forks across the storm canopy.
  Phase 3 (0.54-0.84) — Sky-to-Enemy Cascading Lightning Deluge: 3-5 razor-tapered
      forked warm-amber (#e8a13a), solar-gold (#f6d47a), and warm-ivory (#faf2dc)
      thunderbolts cascade directly from the hovering sky-Vajra down onto the enemy
      below, with a 2-frame warm sepia-ink (#2a1d14) hit-stop impact flash at peak
      strike (0.60-0.66), enemy recoil/electrocution rim-glow, terraced ground
      crater fracture rings, flying rock chips, and bounded ground dust
      (MAX_DUST_SCALE = 0.65).
  Phase 4 (0.84-1.00) — Boomerang Recall & Smoldering Aftermath: When recall=True,
      the Vajra streaks back down along a glowing golden arc into the caster's
      raised palm with a crisp 4-point catch glint while golden ember-smoke rises
      off the enemy's scorched crater.

Strict warm grainy Shin-chan crayon palette compliance:
  - Zero pure black, zero pure white, zero neon RGB, zero cold cyan.
  - 12 Hz on-twos boil (ON_TWOS_HZ = 12.0), full NaN/Inf safety, zero duplicate
    SVG IDs, and full front / 3/4 / side view parity.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

import crayon_human
import myth_asura
import myth_cast
import myth_devi
import myth_gods
import myth_indra

# ---------------------------------------------------------------------------
# Module Constants & Strict Warm Crayon Palette
# ---------------------------------------------------------------------------

VERSION = "70.0.0"
ON_TWOS_HZ = 12.0
MAX_DUST_SCALE = 0.65

# Warm grainy Shin-chan crayon palette (zero pure black, pure white, neon, or cold cyan)
PALETTE: Dict[str, str] = {
    "ink": "#2a1d14",
    "ink_mid": "#3b2a1e",
    "ink_soft": "#544032",
    "parchment_bg": "#f4ead6",
    "sky_parchment_top": "#e6d6b8",
    "sky_storm_top": "#3e354d",
    "sky_storm_mid": "#65586d",
    "sky_storm_horizon": "#c8b290",
    "ivory_core": "#faf2dc",
    "solar_gold": "#f6d47a",
    "warm_amber": "#e8a13a",
    "deep_ochre": "#c97a2b",
    "burnt_sienna": "#9e4d26",
    "bronze_dark": "#6b4226",
    "bronze_mid": "#9c6b1c",
    "gold_mid": "#e0b44a",
    "gem_crimson": "#b82e2e",
    "gem_deep": "#6b141a",
    "cloud_indigo_deep": "#362f45",
    "cloud_indigo_mid": "#4d435d",
    "cloud_plum_soft": "#6d5e75",
    "cloud_ochre_rim": "#d49c4b",
    "cloud_parchment": "#e2d3b7",
    "ground_sand": "#d9c39c",
    "ground_mid": "#c4a97d",
    "ground_shadow": "#9c825e",
    "crater_char": "#3e2c22",
    "crater_rim": "#7d5c3e",
    "dust_warm": "#cbb28a",
    "dust_light": "#e4d4b4",
    "ember_rust": "#b84a27",
    "rock_light": "#bfa37a",
    "rock_mid": "#8c6e4c",
    "rock_dark": "#5c4530",
    "hill_far": "#a9937a",
    "hill_mid": "#8e7861",
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "vajra_sky_storm_fx",
    "version": VERSION,
    "title": "Indra's Sky-Throw Vajra Lightning Storm FX (4-Phase Celestial Deluge)",
    "when_to_use": (
        "Use for mythic climax beats where Indra (or Arjuna, Durga, Shiva) hurls the "
        "sacred Vajra skyward to summon a localized thunderhead storm and rain forked "
        "golden-amber lightning down onto a formidable asura (Mahisha, Ravana, Vritra, "
        "or Shumbha), followed by a triumphant boomerang recall into the caster's palm."
    ),
    "avoid_when": (
        "Avoid in enclosed indoor palace interiors, underground caves, quiet dialogue "
        "scenes, or close-quarters hand-to-hand grappling where there is no sky canopy "
        "for the Vajra's soaring arc and descending lightning deluge."
    ),
    "narration_beats": [
        (
            "0.00-0.26 (Phase 1 — Skyward Hurl): Narrator builds momentum "
            "('Raising the golden Vajra, Indra hurled it straight into the heavens!')."
        ),
        (
            "0.26-0.54 (Phase 2 — Celestial Storm-Cloud Charge): Tension swells as "
            "swirling thunderheads and electric mandala rings ignite overhead "
            "('Dark clouds roared together, split by crackling golden thunder...')."
        ),
        (
            "0.54-0.84 (Phase 3 — Sky-to-Enemy Cascading Lightning Deluge): Climax "
            "impact beat ('...and five forked bolts plunged from the sky onto the asura!'), "
            "anchored by a 2-frame warm sepia-ink hit-stop flash at 0.60-0.66."
        ),
        (
            "0.84-1.00 (Phase 4 — Boomerang Recall & Smoldering Aftermath): Resolution "
            "beat ('With a flash of gold, the Vajra returned to Indra's open palm as "
            "ember-smoke curled from the scorched earth.')."
        ),
    ],
    "recommended_views": {
        "side": (
            "Best for clear left-to-right storytelling: full soaring throw arc from "
            "caster on the left to storm canopy and enemy crater on the right."
        ),
        "3/4": (
            "Best for heroic diagonal depth staging with foreground caster, sweeping "
            "diagonal storm canopy, and midground asura recoil."
        ),
        "front": (
            "Best for dramatic YouTube Shorts hooks: camera-facing lightning fan, "
            "radial crater fracture rings, and direct boomerang recall glint."
        ),
    },
    "recommended_sfx": [
        "blade_slash_whoosh (0.10s — Vajra skyward hurl whoosh)",
        "astra_charge_hum (0.28s — celestial storm-cloud & mandala charge hum)",
        "vajra_lightning_crack (0.55s — cascading forked lightning deluge)",
        "impact_thunder_thump (0.61s — hit-stop peak strike thunder boom)",
        "hurt_grunt_recoil (0.64s — asura electrocution recoil)",
        "weapon_summon_shimmer (0.92s — boomerang Vajra palm catch glint)",
    ],
}

_UID_COUNTER = itertools.count(1)


# ---------------------------------------------------------------------------
# Numeric, RNG, and UID Helpers
# ---------------------------------------------------------------------------


def _fin(val: Any, default: float = 0.0) -> float:
    """Return a finite float or default (guards against NaN, Inf, None, strings)."""
    try:
        f = float(val)
        return f if math.isfinite(f) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _clamp(val: float, lo: float, hi: float) -> float:
    v = _fin(val, lo)
    return max(lo, min(hi, v))


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * _clamp(t, 0.0, 1.0)


def _smoothstep(t: float) -> float:
    u = _clamp(t, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(t: float) -> float:
    u = _clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out_quad(t: float) -> float:
    u = _clamp(t, 0.0, 1.0)
    return 2.0 * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 2) / 2.0


def _quad_bezier(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    u = _clamp(t, 0.0, 1.0)
    inv = 1.0 - u
    x = inv * inv * p0[0] + 2.0 * inv * u * p1[0] + u * u * p2[0]
    y = inv * inv * p0[1] + 2.0 * inv * u * p1[1] + u * u * p2[1]
    return (x, y)


def _on_twos_step(phase: float, duration_s: float = 4.0) -> int:
    """Quantize phase to 12 Hz on-twos animation boil steps."""
    p = _clamp(phase, 0.0, 1.0)
    total_steps = max(1, int(round(ON_TWOS_HZ * _fin(duration_s, 4.0))))
    return int(math.floor(p * total_steps + 1e-6))


def _hash_f(seed: int) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0) without global RNG mutation."""
    n = (int(seed) * 1103515245 + 12345) & 0x7FFFFFFF
    n ^= (n >> 13)
    n = (n * 1274126177) & 0x7FFFFFFF
    return (n & 0xFFFFFF) / float(0x1000000)


def _hash_signed(seed: int) -> float:
    """Deterministic pseudo-random float in [-1.0, 1.0)."""
    return _hash_f(seed) * 2.0 - 1.0


def _make_uid(uid: Optional[str], prefix: str = "vsf") -> str:
    """Generate a sanitized unique SVG ID prefix."""
    if uid is not None and str(uid).strip():
        clean = re.sub(r"[^A-Za-z0-9_]", "_", str(uid).strip())
        if clean and clean[0].isdigit():
            clean = f"u_{clean}"
        return clean
    return f"{prefix}_{next(_UID_COUNTER)}"


def _norm_view(view: Optional[str]) -> str:
    v = str(view or "side").strip().lower().replace("_", "/").replace("-", "/")
    if v in ("3/4", "three/quarter", "threequarter", "tq", "34"):
        return "3/4"
    if v in ("front", "frontal", "f"):
        return "front"
    return "side"


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    s = str(hex_col or PALETTE["parchment_bg"]).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return (244, 234, 214)
    try:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except ValueError:
        return (244, 234, 214)


def _mix_hex(c1: str, c2: str, t: float) -> str:
    u = _clamp(t, 0.0, 1.0)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(round(r1 + (r2 - r1) * u))
    g = int(round(g1 + (g2 - g1) * u))
    b = int(round(b1 + (b2 - b1) * u))
    return f"#{r:02x}{g:02x}{b:02x}"


def _sanitize_bg(bg: Optional[str]) -> str:
    """Guard background hex against pure black, pure white, or invalid strings."""
    s = str(bg or PALETTE["parchment_bg"]).strip().lower()
    if s == "black":
        return PALETTE["ink"]
    if s == "white":
        return PALETTE["parchment_bg"]
    if not re.fullmatch(r"#[0-9a-f]{6}", s):
        return PALETTE["parchment_bg"]
    r, g, b = _hex_to_rgb(s)
    if r == 0 and g == 0 and b == 0:
        return PALETTE["ink"]
    if r == 255 and g == 255 and b == 255:
        return PALETTE["parchment_bg"]
    return s


# ---------------------------------------------------------------------------
# Reusable Vajra Weapon & Spinning Smear Renderer
# ---------------------------------------------------------------------------


def _render_vajra_svg(
    cx: float,
    cy: float,
    rot_deg: float,
    scale: float,
    uid: str,
    glow_strength: float = 0.85,
    boil_step: int = 0,
) -> str:
    """Render Indra's sculpted double-pronged golden Vajra with warm-crayon finish."""
    cx = _fin(cx, 0.0)
    cy = _fin(cy, 0.0)
    rot_deg = _fin(rot_deg, 0.0)
    sc = _clamp(scale, 0.15, 4.0)
    glow = _clamp(glow_strength, 0.0, 1.4)
    ink = PALETTE["ink"]

    defs = (
        f'<defs>'
        f'<radialGradient id="{uid}_vau" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["ivory_core"]}" stop-opacity="{0.94 * min(1.0, glow):.2f}"/>'
        f'<stop offset="38%" stop-color="{PALETTE["solar_gold"]}" stop-opacity="{0.65 * min(1.0, glow):.2f}"/>'
        f'<stop offset="72%" stop-color="{PALETTE["warm_amber"]}" stop-opacity="{0.30 * min(1.0, glow):.2f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["bronze_dark"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_vgl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["bronze_dark"]}"/>'
        f'<stop offset="28%" stop-color="{PALETTE["gold_mid"]}"/>'
        f'<stop offset="56%" stop-color="{PALETTE["ivory_core"]}"/>'
        f'<stop offset="82%" stop-color="{PALETTE["bronze_mid"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["bronze_dark"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_vbr" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["solar_gold"]}"/>'
        f'<stop offset="48%" stop-color="{PALETTE["warm_amber"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["bronze_dark"]}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_vgem" cx="36%" cy="34%" r="66%">'
        f'<stop offset="0%" stop-color="{PALETTE["ivory_core"]}"/>'
        f'<stop offset="35%" stop-color="{PALETTE["warm_amber"]}"/>'
        f'<stop offset="76%" stop-color="{PALETTE["gem_crimson"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["gem_deep"]}"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    aura_el = (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{88.0 * sc * (0.85 + 0.30 * glow):.1f}" '
        f'fill="url(#{uid}_vau)"/>'
        if glow > 0.05
        else ""
    )

    prongs: List[str] = []
    veins: List[str] = []
    jx = _hash_signed(boil_step * 31 + 7) * 2.2 * sc
    for sy in (-1, 1):
        for dx in (-1, 1):
            prongs.append(
                f'<path d="M{dx * 6 * sc:.1f} {sy * 13 * sc:.1f} '
                f'Q{dx * 21 * sc:.1f} {sy * 40 * sc:.1f} {dx * 7 * sc:.1f} {sy * 68 * sc:.1f} '
                f'Q{dx * 13 * sc:.1f} {sy * 40 * sc:.1f} {dx * 3 * sc:.1f} {sy * 15 * sc:.1f} Z" '
                f'fill="{PALETTE["bronze_mid"]}" stroke="{ink}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            )
        for dx in (-1, 1):
            prongs.append(
                f'<path d="M{dx * 9 * sc:.1f} {sy * 12 * sc:.1f} '
                f'Q{dx * 36 * sc:.1f} {sy * 40 * sc:.1f} {dx * 10 * sc:.1f} {sy * 74 * sc:.1f} '
                f'Q{dx * 22 * sc:.1f} {sy * 40 * sc:.1f} {dx * 4.5 * sc:.1f} {sy * 15 * sc:.1f} Z" '
                f'fill="url(#{uid}_vbr)" stroke="{ink}" stroke-width="{2.4 * sc:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{dx * 11 * sc:.1f} {sy * 17 * sc:.1f} '
                f'Q{dx * 28 * sc:.1f} {sy * 40 * sc:.1f} {dx * 12 * sc:.1f} {sy * 66 * sc:.1f}" '
                f'fill="none" stroke="{PALETTE["ivory_core"]}" stroke-width="{1.5 * sc:.1f}" opacity="0.88" stroke-linecap="round"/>'
            )
        veins.append(
            f'<path d="M0 {sy * 18 * sc:.1f} L{3.2 * sc + jx:.1f} {sy * 34 * sc:.1f} '
            f'L{-2.8 * sc - jx:.1f} {sy * 52 * sc:.1f} L{2.0 * sc + jx * 0.6:.1f} {sy * 69 * sc:.1f} L0 {sy * 84 * sc:.1f}" '
            f'fill="none" stroke="{PALETTE["warm_amber"]}" stroke-width="{2.5 * sc:.1f}" stroke-linecap="round" opacity="0.90"/>'
            f'<path d="M0 {sy * 18 * sc:.1f} L{3.2 * sc + jx:.1f} {sy * 34 * sc:.1f} '
            f'L{-2.8 * sc - jx:.1f} {sy * 52 * sc:.1f} L{2.0 * sc + jx * 0.6:.1f} {sy * 69 * sc:.1f} L0 {sy * 84 * sc:.1f}" '
            f'fill="none" stroke="{PALETTE["ivory_core"]}" stroke-width="{1.2 * sc:.1f}" stroke-linecap="round" opacity="0.96"/>'
        )

    spears = (
        f'<path d="M{-6 * sc:.1f} {-66 * sc:.1f} L0 {-94 * sc:.1f} L{6 * sc:.1f} {-66 * sc:.1f} '
        f'L{5.5 * sc:.1f} {-13 * sc:.1f} H{-5.5 * sc:.1f} Z '
        f'M{-6 * sc:.1f} {66 * sc:.1f} L0 {94 * sc:.1f} L{6 * sc:.1f} {66 * sc:.1f} '
        f'L{5.5 * sc:.1f} {13 * sc:.1f} H{-5.5 * sc:.1f} Z" '
        f'fill="url(#{uid}_vgl)" stroke="{ink}" stroke-width="{2.5 * sc:.1f}" stroke-linejoin="round"/>'
        f'<line x1="0" y1="{-90 * sc:.1f}" x2="0" y2="{-14 * sc:.1f}" stroke="{PALETTE["ivory_core"]}" stroke-width="{1.2 * sc:.1f}" opacity="0.86"/>'
        f'<line x1="0" y1="{90 * sc:.1f}" x2="0" y2="{14 * sc:.1f}" stroke="{PALETTE["ivory_core"]}" stroke-width="{1.2 * sc:.1f}" opacity="0.86"/>'
    )

    waist = (
        f'<path d="M{-14 * sc:.1f} {-12 * sc:.1f} Q{-7 * sc:.1f} {-20 * sc:.1f} 0 {-15 * sc:.1f} '
        f'Q{7 * sc:.1f} {-20 * sc:.1f} {14 * sc:.1f} {-12 * sc:.1f} Z" fill="{PALETTE["solar_gold"]}" stroke="{ink}" stroke-width="{1.8 * sc:.1f}"/>'
        f'<path d="M{-14 * sc:.1f} {12 * sc:.1f} Q{-7 * sc:.1f} {20 * sc:.1f} 0 {15 * sc:.1f} '
        f'Q{7 * sc:.1f} {20 * sc:.1f} {14 * sc:.1f} {12 * sc:.1f} Z" fill="{PALETTE["solar_gold"]}" stroke="{ink}" stroke-width="{1.8 * sc:.1f}"/>'
        f'<ellipse rx="{16.5 * sc:.1f}" ry="{13 * sc:.1f}" fill="url(#{uid}_vgl)" stroke="{ink}" stroke-width="{2.5 * sc:.1f}"/>'
        f'<circle r="{7.2 * sc:.1f}" fill="{PALETTE["gold_mid"]}" stroke="{ink}" stroke-width="{1.7 * sc:.1f}"/>'
        f'<circle r="{5.0 * sc:.1f}" fill="url(#{uid}_vgem)" stroke="{ink}" stroke-width="{1.2 * sc:.1f}"/>'
        f'<circle cx="{-1.6 * sc:.1f}" cy="{-1.6 * sc:.1f}" r="{1.8 * sc:.1f}" fill="{PALETTE["ivory_core"]}" stroke="none"/>'
    )

    return (
        f'<g class="fx-sky-vajra" pointer-events="none">{defs}{aura_el}'
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_deg:.1f})">'
        + "".join(prongs)
        + spears
        + "".join(veins)
        + waist
        + "</g></g>"
    )


def _render_spin_smears_svg(
    cx: float,
    cy: float,
    radius: float,
    rot_deg: float,
    boil_step: int,
    intensity: float = 0.85,
) -> str:
    """12 Hz warm-crayon spinning motion smears around a flying or hovering Vajra."""
    r = max(12.0, _fin(radius, 52.0))
    inten = _clamp(intensity, 0.0, 1.0)
    if inten < 0.05:
        return ""
    parts: List[str] = []
    for k in range(3):
        a0 = math.radians(rot_deg + k * 120.0 + _hash_signed(boil_step * 17 + k * 5) * 14.0)
        span = math.radians(82.0 + 18.0 * _hash_f(boil_step * 13 + k))
        rk = r * (0.76 + 0.16 * k)
        x0, y0 = cx + rk * math.cos(a0), cy + rk * math.sin(a0)
        xm, ym = cx + (rk + 7.0) * math.cos(a0 + span * 0.5), cy + (rk + 7.0) * math.sin(a0 + span * 0.5)
        x1, y1 = cx + (rk - 5.0) * math.cos(a0 + span), cy + (rk - 5.0) * math.sin(a0 + span)
        col = PALETTE["solar_gold"] if k != 1 else PALETTE["warm_amber"]
        sw = (5.6 - 1.1 * k) * inten
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" '
            f'stroke-linecap="round" opacity="{(0.78 - 0.14 * k) * inten:.2f}"/>'
        )
    return f'<g class="fx-vajra-spin-smears">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# Public Reusable Fragment: Sky-to-Enemy Cascading Lightning Deluge
# ---------------------------------------------------------------------------


def _build_forked_bolt_points(
    sx: float,
    sy: float,
    tx: float,
    ty: float,
    segs: int,
    jag: float,
    seed: int,
) -> List[Tuple[float, float]]:
    """Generate a jagged polyline from (sx, sy) to (tx, ty) with deterministic jitter."""
    dx = tx - sx
    dy = ty - sy
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return [(sx, sy), (tx + 1.0, ty + 1.0)]
    nx, ny = -dy / dist, dx / dist
    pts: List[Tuple[float, float]] = [(sx, sy)]
    for i in range(1, segs):
        frac = i / float(segs)
        env = math.sin(frac * math.pi)
        offset = _hash_signed(seed * 97 + i * 31) * jag * env
        px = sx + dx * frac + nx * offset
        py = sy + dy * frac + ny * offset
        pts.append((px, py))
    pts.append((tx, ty))
    return pts


def _tapered_bolt_polygon(
    pts: Sequence[Tuple[float, float]],
    w_start: float,
    w_end: float,
) -> str:
    """Build a razor-tapered closed polygon path around a lightning polyline."""
    if len(pts) < 2:
        return ""
    left: List[Tuple[float, float]] = []
    right: List[Tuple[float, float]] = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[-2][0], y - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        frac = i / float(n - 1)
        half_w = max(0.7, _lerp(w_start, w_end, frac) * 0.5)
        left.append((x + nx * half_w, y + ny * half_w))
        right.append((x - nx * half_w, y - ny * half_w))
    ring = left + list(reversed(right))
    return "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in ring) + " Z"


def render_sky_lightning_deluge_svg(
    source_xy: Tuple[float, float],
    target_xy: Tuple[float, float],
    phase: float = 0.65,
    bolts: int = 4,
    view: str = "side",
    uid: Optional[str] = None,
) -> str:
    """Render a reusable `<g>` fragment of cascading sky-to-enemy thunderbolts.

    Generates 3-5 razor-tapered forked warm-amber (#e8a13a), solar-gold (#f6d47a),
    and warm-ivory (#faf2dc) lightning bolts descending from `source_xy` onto
    `target_xy`, with secondary side forks, source crown flare, and target impact
    discharge arcs. Safe against NaN/Inf inputs and duplicate SVG IDs.
    """
    sx = _fin(source_xy[0] if isinstance(source_xy, (tuple, list)) and len(source_xy) >= 2 else 640.0, 640.0)
    sy = _fin(source_xy[1] if isinstance(source_xy, (tuple, list)) and len(source_xy) >= 2 else 140.0, 140.0)
    tx = _fin(target_xy[0] if isinstance(target_xy, (tuple, list)) and len(target_xy) >= 2 else 940.0, 940.0)
    ty = _fin(target_xy[1] if isinstance(target_xy, (tuple, list)) and len(target_xy) >= 2 else 540.0, 540.0)
    p = _clamp(phase, 0.0, 1.0)
    n_bolts = int(_clamp(_fin(bolts, 4), 1, 7))
    v = _norm_view(view)
    gid = _make_uid(uid, "sld")
    boil = _on_twos_step(p)

    # Strike progression envelope: rapid plunge at onset, sustained crackle, fade-out
    if p < 0.54:
        plunge = _clamp((p - 0.48) / 0.06, 0.0, 1.0)
        strength = plunge * 0.45
    elif p <= 0.84:
        local = (p - 0.54) / 0.30
        plunge = _ease_out_cubic(min(1.0, local / 0.16))
        fade = 1.0 - max(0.0, (local - 0.78) / 0.22)
        strength = _clamp(plunge * fade, 0.0, 1.0)
    else:
        plunge = 1.0
        strength = _clamp(1.0 - (p - 0.84) / 0.08, 0.0, 1.0) * 0.35

    if strength <= 0.02:
        return f'<g id="{gid}_deluge" class="fx-sky-lightning-deluge" pointer-events="none"></g>'

    is_hitstop = 0.60 <= p <= 0.66
    spread_x = 128.0 if v == "front" else (102.0 if v == "3/4" else 88.0)

    defs = (
        f'<defs>'
        f'<radialGradient id="{gid}_src_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["ivory_core"]}" stop-opacity="{0.94 * strength:.2f}"/>'
        f'<stop offset="42%" stop-color="{PALETTE["solar_gold"]}" stop-opacity="{0.62 * strength:.2f}"/>'
        f'<stop offset="76%" stop-color="{PALETTE["warm_amber"]}" stop-opacity="{0.26 * strength:.2f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["bronze_dark"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid}_imp_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["ivory_core"]}" stop-opacity="{0.96 * strength:.2f}"/>'
        f'<stop offset="36%" stop-color="{PALETTE["solar_gold"]}" stop-opacity="{0.72 * strength:.2f}"/>'
        f'<stop offset="72%" stop-color="{PALETTE["warm_amber"]}" stop-opacity="{0.36 * strength:.2f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["burnt_sienna"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    parts: List[str] = [defs]

    # Source crown flare & target impact bloom
    src_r = (72.0 + 20.0 * (1.0 if is_hitstop else 0.0)) * (0.65 + 0.35 * strength)
    imp_r = (104.0 + 36.0 * (1.0 if is_hitstop else 0.0)) * strength
    parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{src_r:.1f}" fill="url(#{gid}_src_glow)"/>')
    if plunge > 0.80:
        parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{imp_r:.1f}" fill="url(#{gid}_imp_glow)"/>')

    # Render N razor-tapered forked thunderbolts
    for b_idx in range(n_bolts):
        center_bias = (b_idx - (n_bolts - 1) * 0.5) / max(1.0, (n_bolts - 1) * 0.5) if n_bolts > 1 else 0.0
        is_primary = abs(center_bias) < 0.35

        bsx = sx + center_bias * (spread_x * 0.58) + _hash_signed(boil * 23 + b_idx * 11) * 10.0
        bsy = sy + abs(center_bias) * 14.0
        btx = tx + center_bias * (spread_x * 0.72) + _hash_signed(boil * 29 + b_idx * 17) * 12.0
        bty = ty + abs(center_bias) * 18.0

        cur_tx = _lerp(bsx, btx, plunge)
        cur_ty = _lerp(bsy, bty, plunge)

        segs = 9 if is_primary else 7
        jag = (44.0 if is_primary else 34.0) * (1.15 if v == "front" else 1.0)
        pts = _build_forked_bolt_points(bsx, bsy, cur_tx, cur_ty, segs, jag, seed=boil * 41 + b_idx * 19 + 3)

        w_outer = (25.0 if is_primary else 16.5) * (1.22 if is_hitstop else 1.0) * (0.72 + 0.28 * strength)
        w_mid = w_outer * 0.60
        w_core = w_outer * 0.30

        poly_outer = _tapered_bolt_polygon(pts, w_outer, max(3.2, w_outer * 0.25))
        poly_mid = _tapered_bolt_polygon(pts, w_mid, max(2.0, w_mid * 0.22))
        poly_core = _tapered_bolt_polygon(pts, w_core, max(1.1, w_core * 0.20))

        # Soft warm-amber glow aura behind each main bolt
        d_spine = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        parts.append(
            f'<path d="{d_spine}" fill="none" stroke="{PALETTE["warm_amber"]}" '
            f'stroke-width="{w_outer * 1.45:.1f}" stroke-linecap="round" stroke-linejoin="round" '
            f'opacity="{0.26 * strength:.2f}"/>'
        )
        # 3-layer warm-amber -> solar-gold -> warm-ivory razor bolt with crisp sepia outline
        parts.append(
            f'<path d="{poly_outer}" fill="{PALETTE["warm_amber"]}" '
            f'stroke="{PALETTE["ink"]}" stroke-width="1.6" stroke-linejoin="round" '
            f'opacity="{0.88 * strength:.2f}"/>'
        )
        parts.append(
            f'<path d="{poly_mid}" fill="{PALETTE["solar_gold"]}" opacity="{0.95 * strength:.2f}"/>'
        )
        parts.append(
            f'<path d="{poly_core}" fill="{PALETTE["ivory_core"]}" opacity="{0.98 * strength:.2f}"/>'
        )

        # Secondary forked side branches shooting off mid-bolt
        for fk in (2, 4, 6):
            if fk >= len(pts) - 1:
                continue
            if _hash_f(boil * 37 + b_idx * 13 + fk) < 0.24 and not is_primary:
                continue
            fx0, fy0 = pts[fk]
            side_dir = -1.0 if (fk + b_idx) % 2 == 0 else 1.0
            flen = (62.0 + 52.0 * _hash_f(boil * 19 + b_idx * 7 + fk)) * plunge
            ang = math.radians(90.0 + side_dir * (28.0 + 28.0 * _hash_f(boil * 11 + fk)))
            fx1 = fx0 + math.cos(ang) * flen
            fy1 = fy0 + math.sin(ang) * flen
            fpts = _build_forked_bolt_points(fx0, fy0, fx1, fy1, 4, 18.0, seed=boil * 53 + b_idx * 23 + fk)
            fpoly_a = _tapered_bolt_polygon(fpts, max(5.6, w_outer * 0.35), 1.3)
            fpoly_c = _tapered_bolt_polygon(fpts, max(2.4, w_core * 0.56), 0.7)
            parts.append(
                f'<path d="{fpoly_a}" fill="{PALETTE["warm_amber"]}" opacity="{0.82 * strength:.2f}"/>'
                f'<path d="{fpoly_c}" fill="{PALETTE["ivory_core"]}" opacity="{0.94 * strength:.2f}"/>'
            )

    # Impact crackling star arcs at target hit point
    if plunge > 0.85:
        for k in range(6):
            ang = math.radians(k * 60.0 + _hash_signed(boil * 17 + k) * 18.0)
            r0 = 14.0
            r1 = (58.0 + 40.0 * _hash_f(boil * 29 + k)) * strength
            ax0, ay0 = tx + math.cos(ang) * r0, ty + math.sin(ang) * r0
            ax1, ay1 = tx + math.cos(ang) * r1, ty + math.sin(ang) * r1
            apts = _build_forked_bolt_points(ax0, ay0, ax1, ay1, 3, 13.0, seed=boil * 61 + k * 7)
            d_arc = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in apts)
            parts.append(
                f'<path d="{d_arc}" fill="none" stroke="{PALETTE["warm_amber"]}" '
                f'stroke-width="{3.8 * strength:.1f}" stroke-linecap="round" opacity="{0.84 * strength:.2f}"/>'
                f'<path d="{d_arc}" fill="none" stroke="{PALETTE["ivory_core"]}" '
                f'stroke-width="{1.7 * strength:.1f}" stroke-linecap="round" opacity="{0.96 * strength:.2f}"/>'
            )

    return f'<g id="{gid}_deluge" class="fx-sky-lightning-deluge" pointer-events="none">{"".join(parts)}</g>'


# ---------------------------------------------------------------------------
# Storm Canopy, Electric Mandala, Ground Crater & Aftermath Helpers
# ---------------------------------------------------------------------------


def _render_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    storm_t: float,
    ground_y: float,
    uid: str,
    view: str,
) -> str:
    """Warm parchment sky transitioning into Ghibli storm mood + sandstone ground."""
    sky_top = _mix_hex(PALETTE["sky_parchment_top"], PALETTE["sky_storm_top"], storm_t * 0.88)
    sky_mid = _mix_hex(bg, PALETTE["sky_storm_mid"], storm_t * 0.72)
    sky_bot = _mix_hex(bg, PALETTE["sky_storm_horizon"], storm_t * 0.55)
    g_top = _mix_hex(PALETTE["ground_sand"], PALETTE["ground_mid"], storm_t * 0.40)
    g_bot = _mix_hex(PALETTE["ground_mid"], PALETTE["ground_shadow"], storm_t * 0.45)

    defs = (
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="56%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_gnd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{g_top}"/>'
        f'<stop offset="100%" stop-color="{g_bot}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    hy = ground_y - (42.0 if view == "front" else 28.0)
    hills = (
        f'<path d="M0 {ground_y:.1f} L0 {hy + 12:.1f} '
        f'Q{w * 0.14:.1f} {hy - 62:.1f} {w * 0.28:.1f} {hy - 18:.1f} '
        f'Q{w * 0.45:.1f} {hy - 86:.1f} {w * 0.64:.1f} {hy - 22:.1f} '
        f'Q{w * 0.82:.1f} {hy - 74:.1f} {w:.1f} {hy - 10:.1f} '
        f'L{w:.1f} {ground_y:.1f} Z" '
        f'fill="{_mix_hex(PALETTE["hill_far"], PALETTE["cloud_indigo_mid"], storm_t * 0.42)}" '
        f'opacity="0.68"/>'
        f'<path d="M0 {ground_y:.1f} L0 {hy + 22:.1f} '
        f'Q{w * 0.22:.1f} {hy - 26:.1f} {w * 0.42:.1f} {hy + 6:.1f} '
        f'Q{w * 0.70:.1f} {hy - 34:.1f} {w:.1f} {hy + 14:.1f} '
        f'L{w:.1f} {ground_y:.1f} Z" '
        f'fill="{_mix_hex(PALETTE["hill_mid"], PALETTE["cloud_indigo_deep"], storm_t * 0.35)}" '
        f'opacity="0.58"/>'
    )

    ground = (
        f'<rect x="0" y="{ground_y - 4:.1f}" width="{w}" height="{h - ground_y + 8:.1f}" fill="url(#{uid}_gnd)"/>'
        f'<path d="M0 {ground_y:.1f} Q{w * 0.32:.1f} {ground_y - 7:.1f} {w * 0.66:.1f} {ground_y + 3:.1f} '
        f'T{w:.1f} {ground_y - 2:.1f}" fill="none" stroke="{PALETTE["ink_soft"]}" stroke-width="2.2" opacity="0.55"/>'
    )

    return (
        f'<g class="fx-sky-storm-bg">{defs}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_sky)"/>'
        f'{hills}{ground}</g>'
    )


def _render_storm_clouds_svg(
    cx: float,
    cy: float,
    w: int,
    charge_t: float,
    boil_step: int,
    uid: str,
    view: str,
) -> str:
    """Painterly Ghibli billowing warm-indigo/ochre/parchment thunderhead canopy + sheet lightning."""
    t = _clamp(charge_t, 0.0, 1.0)
    if t <= 0.02:
        return ""

    spread = (320.0 + 190.0 * t) * (1.08 if view == "front" else 1.0)
    swirl = math.sin(boil_step * 0.32) * 5.0 * t
    defs = (
        f'<defs>'
        f'<radialGradient id="{uid}_cld_glow" cx="50%" cy="68%" r="56%">'
        f'<stop offset="0%" stop-color="{PALETTE["solar_gold"]}" stop-opacity="{0.82 * t:.2f}"/>'
        f'<stop offset="46%" stop-color="{PALETTE["cloud_ochre_rim"]}" stop-opacity="{0.52 * t:.2f}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["cloud_indigo_deep"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_cld_body" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["cloud_parchment"]}"/>'
        f'<stop offset="28%" stop-color="{PALETTE["cloud_plum_soft"]}"/>'
        f'<stop offset="68%" stop-color="{PALETTE["cloud_indigo_mid"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["cloud_indigo_deep"]}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # Unified painterly Ghibli cumulus silhouette (no internal oval seams!)
    lx = max(24.0, cx - spread + swirl)
    rx = min(float(w) - 24.0, cx + spread + swirl)
    span = rx - lx
    top_y = max(22.0, cy - 84.0 * (0.7 + 0.3 * t))
    bot_y = cy + 52.0 * (0.7 + 0.3 * t)

    crown_path = (
        f"M{lx:.1f} {bot_y - 16:.1f} "
        f"Q{lx - 10:.1f} {cy - 18:.1f} {lx + span * 0.14:.1f} {cy - 34:.1f} "
        f"Q{lx + span * 0.22:.1f} {top_y + 10:.1f} {lx + span * 0.36:.1f} {top_y + 18:.1f} "
        f"Q{lx + span * 0.50:.1f} {top_y - 24:.1f} {lx + span * 0.64:.1f} {top_y + 16:.1f} "
        f"Q{lx + span * 0.78:.1f} {top_y + 8:.1f} {lx + span * 0.86:.1f} {cy - 30:.1f} "
        f"Q{rx + 10:.1f} {cy - 14:.1f} {rx:.1f} {bot_y - 16:.1f} "
        f"Q{lx + span * 0.76:.1f} {bot_y + 14:.1f} {lx + span * 0.50:.1f} {bot_y + 6:.1f} "
        f"Q{lx + span * 0.24:.1f} {bot_y + 14:.1f} {lx:.1f} {bot_y - 16:.1f} Z"
    )

    # Inner dark storm-belly billow for rich 3D Ghibli shading
    belly_path = (
        f"M{lx + span * 0.08:.1f} {bot_y - 14:.1f} "
        f"Q{lx + span * 0.28:.1f} {cy - 12:.1f} {lx + span * 0.50:.1f} {cy - 22:.1f} "
        f"Q{lx + span * 0.72:.1f} {cy - 10:.1f} {lx + span * 0.92:.1f} {bot_y - 14:.1f} "
        f"Q{lx + span * 0.74:.1f} {bot_y + 12:.1f} {lx + span * 0.50:.1f} {bot_y + 4:.1f} "
        f"Q{lx + span * 0.26:.1f} {bot_y + 12:.1f} {lx + span * 0.08:.1f} {bot_y - 14:.1f} Z"
    )

    # Warm parchment sunlit rim arcs along upper cloud lobes
    rim_highlight = (
        f'<path d="M{lx + span * 0.16:.1f} {cy - 28:.1f} '
        f'Q{lx + span * 0.28:.1f} {top_y + 14:.1f} {lx + span * 0.37:.1f} {top_y + 20:.1f} '
        f'Q{lx + span * 0.50:.1f} {top_y - 16:.1f} {lx + span * 0.63:.1f} {top_y + 18:.1f} '
        f'Q{lx + span * 0.74:.1f} {top_y + 12:.1f} {lx + span * 0.84:.1f} {cy - 24:.1f}" '
        f'fill="none" stroke="{PALETTE["cloud_parchment"]}" stroke-width="4.2" '
        f'stroke-linecap="round" opacity="{0.62 * t:.2f}"/>'
    )

    # Swirling vortex spiral rings inside the storm eye
    swirl_lines: List[str] = []
    for k in range(3):
        rx_s = (108.0 + k * 56.0) * (0.75 + 0.25 * t)
        ry_s = rx_s * 0.28
        rot = (boil_step * 9.0 + k * 42.0) % 360.0
        swirl_lines.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + 12:.1f}" rx="{rx_s:.1f}" ry="{ry_s:.1f}" '
            f'fill="none" stroke="{PALETTE["cloud_ochre_rim"]}" stroke-width="{2.3 - 0.4 * k:.1f}" '
            f'stroke-dasharray="{28 + k * 14} {18 + k * 8}" '
            f'transform="rotate({(rot * 0.05) - 3.0:.1f} {cx:.1f} {cy + 12:.1f})" '
            f'opacity="{0.68 * t:.2f}"/>'
        )

    # Jagged horizontal sheet-lightning forks crackling across the storm canopy
    sheet_bolts: List[str] = []
    if t > 0.25:
        sheet_inten = _clamp((t - 0.25) / 0.75, 0.0, 1.0)
        for side in (-1, 1):
            x0 = cx + side * 46.0
            y0 = cy + _hash_signed(boil_step * 19 + side) * 14.0
            x1 = _clamp(cx + side * (spread * (0.72 + 0.18 * _hash_f(boil_step * 13 + side))), 36.0, w - 36.0)
            y1 = cy + _hash_signed(boil_step * 23 + side * 7) * 28.0
            pts = _build_forked_bolt_points(x0, y0, x1, y1, 6, 20.0, seed=boil_step * 31 + (side + 2) * 17)
            d_str = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
            sheet_bolts.append(
                f'<path d="{d_str}" fill="none" stroke="{PALETTE["warm_amber"]}" '
                f'stroke-width="{5.2 * sheet_inten:.1f}" stroke-linecap="round" opacity="{0.84 * sheet_inten:.2f}"/>'
                f'<path d="{d_str}" fill="none" stroke="{PALETTE["ivory_core"]}" '
                f'stroke-width="{2.0 * sheet_inten:.1f}" stroke-linecap="round" opacity="{0.95 * sheet_inten:.2f}"/>'
            )

    under_glow = (
        f'<ellipse cx="{cx:.1f}" cy="{cy + 22:.1f}" rx="{spread * 0.64:.1f}" ry="{88.0 * (0.6 + 0.4 * t):.1f}" '
        f'fill="url(#{uid}_cld_glow)"/>'
    )

    return (
        f'<g class="fx-ghibli-storm-canopy" pointer-events="none" opacity="{0.96 * t:.2f}">{defs}'
        f'<path d="{crown_path}" fill="url(#{uid}_cld_body)" stroke="{PALETTE["ink_mid"]}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="{belly_path}" fill="{PALETTE["cloud_indigo_deep"]}" opacity="0.72"/>'
        f'{rim_highlight}'
        f'{under_glow}'
        + "".join(swirl_lines)
        + "".join(sheet_bolts)
        + "</g>"
    )


def _render_electric_mandala_svg(
    cx: float,
    cy: float,
    charge_t: float,
    boil_step: int,
    view: str,
) -> str:
    """Expanding concentric warm-amber electric mandala rings around the sky-Vajra."""
    t = _clamp(charge_t, 0.0, 1.0)
    if t <= 0.03:
        return ""
    ry_ratio = 0.88 if view == "front" else (0.74 if view == "3/4" else 0.66)
    base_r = 48.0 + 82.0 * _ease_out_cubic(t)
    rot = boil_step * 7.5
    parts: List[str] = []

    for idx, (mult, col, sw, dash) in enumerate(
        [
            (1.18, PALETTE["warm_amber"], 3.6, "18 10"),
            (0.92, PALETTE["solar_gold"], 2.8, "28 8"),
            (0.64, PALETTE["ivory_core"], 2.0, "12 6"),
        ]
    ):
        rx = base_r * mult
        ry = rx * ry_ratio
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" '
            f'stroke-dasharray="{dash}" opacity="{(0.88 - 0.12 * idx) * t:.2f}"/>'
        )

    for k in range(8):
        ang = math.radians(k * 45.0 + rot)
        r_in = base_r * 0.42
        r_out = base_r * 1.24
        x0 = cx + math.cos(ang) * r_in
        y0 = cy + math.sin(ang) * r_in * ry_ratio
        x1 = cx + math.cos(ang) * r_out
        y1 = cy + math.sin(ang) * r_out * ry_ratio
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{PALETTE["solar_gold"]}" stroke-width="2.2" stroke-linecap="round" '
            f'opacity="{0.76 * t:.2f}"/>'
        )
        parts.append(
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{4.0 * t:.1f}" '
            f'fill="{PALETTE["ivory_core"]}" stroke="{PALETTE["warm_amber"]}" stroke-width="1.3" '
            f'opacity="{0.90 * t:.2f}"/>'
        )

    return f'<g class="fx-electric-mandala" pointer-events="none">{"".join(parts)}</g>'


def _render_arc_trail_svg(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    t_head: float,
    boil_step: int,
    trail_len: float = 0.48,
    sparks: int = 10,
) -> str:
    """Glowing golden-amber parabolic arc ribbon + trailing sparks for hurl & recall."""
    th = _clamp(t_head, 0.0, 1.0)
    t_tail = max(0.0, th - trail_len)
    if th - t_tail < 0.02:
        return ""
    steps = 12
    pts = [_quad_bezier(p0, p1, p2, _lerp(t_tail, th, i / float(steps))) for i in range(steps + 1)]
    poly_amber = _tapered_bolt_polygon(pts, 3.2, 20.0)
    poly_ivory = _tapered_bolt_polygon(pts, 1.3, 8.2)

    spark_els: List[str] = []
    for k in range(sparks):
        sf = _lerp(t_tail, th, _hash_f(boil_step * 23 + k * 13))
        sx, sy = _quad_bezier(p0, p1, p2, sf)
        sx += _hash_signed(boil_step * 17 + k * 7) * 24.0
        sy += _hash_signed(boil_step * 31 + k * 11) * 18.0
        sr = 2.6 + 3.6 * _hash_f(boil_step * 11 + k * 5)
        col = PALETTE["ivory_core"] if k % 3 == 0 else PALETTE["solar_gold"]
        spark_els.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{col}" '
            f'stroke="{PALETTE["warm_amber"]}" stroke-width="1.2" opacity="0.90"/>'
        )

    return (
        f'<g class="fx-vajra-arc-trail" pointer-events="none">'
        f'<path d="{poly_amber}" fill="{PALETTE["warm_amber"]}" opacity="0.76"/>'
        f'<path d="{poly_ivory}" fill="{PALETTE["ivory_core"]}" opacity="0.90"/>'
        + "".join(spark_els)
        + "</g>"
    )


def _render_ground_crater_and_debris_svg(
    ex: float,
    ground_y: float,
    impact_t: float,
    boil_step: int,
    view: str,
    aftermath_t: float = 0.0,
) -> str:
    """Terraced ground crater fracture rings, flying rock chips, bounded dust & ember-smoke."""
    t = _clamp(impact_t, 0.0, 1.0)
    aft = _clamp(aftermath_t, 0.0, 1.0)
    if t <= 0.02 and aft <= 0.02:
        return ""

    crater_vis = max(t, aft)
    rx = (138.0 if view == "front" else 124.0) * (0.58 + 0.42 * _ease_out_cubic(crater_vis))
    ry = rx * (0.30 if view == "front" else 0.25)
    parts: List[str] = []

    # Outer terraced fracture ring + inner scorched crater bowl
    parts.append(
        f'<ellipse cx="{ex:.1f}" cy="{ground_y + 4:.1f}" rx="{rx * 1.22:.1f}" ry="{ry * 1.26:.1f}" '
        f'fill="{PALETTE["crater_rim"]}" stroke="{PALETTE["ink"]}" stroke-width="2.4" opacity="{0.86 * crater_vis:.2f}"/>'
    )
    parts.append(
        f'<ellipse cx="{ex:.1f}" cy="{ground_y + 5:.1f}" rx="{rx * 0.88:.1f}" ry="{ry * 0.90:.1f}" '
        f'fill="{PALETTE["crater_char"]}" stroke="{PALETTE["ink"]}" stroke-width="2.2" opacity="{0.92 * crater_vis:.2f}"/>'
    )

    # Terraced jagged radial fracture lines
    for k in range(7):
        ang = math.radians(-165.0 + k * 27.5 + _hash_signed(k * 17 + 5) * 6.0)
        r0 = rx * 0.62
        r1 = rx * (1.34 + 0.36 * _hash_f(k * 29 + 3))
        x0, y0 = ex + math.cos(ang) * r0, ground_y + 4.0 + math.sin(ang) * r0 * 0.28
        x1, y1 = ex + math.cos(ang) * r1, ground_y + 4.0 + math.sin(ang) * r1 * 0.28
        xm = (x0 + x1) * 0.5 + _hash_signed(k * 13 + 9) * 10.0
        ym = (y0 + y1) * 0.5 + _hash_signed(k * 19 + 4) * 5.0
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{PALETTE["ink"]}" stroke-width="2.6" stroke-linecap="round" opacity="{0.88 * crater_vis:.2f}"/>'
        )

    # Flying faceted rock chips on parabolic arcs during active strike
    if t > 0.08:
        chip_fade = _clamp(1.0 - max(0.0, t - 0.72) / 0.28, 0.0, 1.0)
        for k in range(9):
            side = -1.0 if k % 2 == 0 else 1.0
            vx = side * (56.0 + 102.0 * _hash_f(k * 31 + 11))
            vy_peak = 72.0 + 84.0 * _hash_f(k * 23 + 7)
            u = _clamp(t * 1.15 - (k % 3) * 0.08, 0.0, 1.0)
            cx_r = ex + vx * u
            cy_r = ground_y - 4.0 * vy_peak * u * (1.0 - u) - 8.0 * u
            sz = 6.5 + 5.5 * _hash_f(k * 19 + 2)
            rot = (u * 240.0 * side) + k * 37.0
            parts.append(
                f'<polygon points="{-sz:.1f},{-sz * 0.5:.1f} {sz * 0.7:.1f},{-sz * 0.8:.1f} '
                f'{sz:.1f},{sz * 0.5:.1f} {-sz * 0.6:.1f},{sz * 0.7:.1f}" '
                f'transform="translate({cx_r:.1f} {cy_r:.1f}) rotate({rot:.1f})" '
                f'fill="{PALETTE["rock_light"] if k % 2 == 0 else PALETTE["rock_mid"]}" '
                f'stroke="{PALETTE["ink"]}" stroke-width="1.8" opacity="{0.92 * chip_fade:.2f}"/>'
            )

    # Bounded ground dust puffs (strictly capped by MAX_DUST_SCALE = 0.65)
    if t > 0.05:
        dust_sc = min(MAX_DUST_SCALE, 0.28 + 0.37 * _ease_out_cubic(t))
        dust_alpha = 0.78 * _clamp(1.0 - max(0.0, t - 0.68) / 0.32, 0.25, 1.0)
        for side in (-1.0, 1.0):
            for j in range(3):
                dx = side * (58.0 + j * 38.0) * (0.7 + 0.5 * t)
                dy = -12.0 - j * 12.0 * dust_sc
                prx = (46.0 - j * 7.0) * dust_sc
                pry = (26.0 - j * 3.0) * dust_sc
                parts.append(
                    f'<ellipse cx="{ex + dx:.1f}" cy="{ground_y + dy:.1f}" '
                    f'rx="{prx:.1f}" ry="{pry:.1f}" '
                    f'fill="{PALETTE["dust_warm"] if j % 2 == 0 else PALETTE["dust_light"]}" '
                    f'stroke="{PALETTE["ink_soft"]}" stroke-width="1.6" opacity="{dust_alpha:.2f}"/>'
                )

    # Golden ember-smoke rising from scorched crater in Phase 4 aftermath
    if aft > 0.05:
        for k in range(6):
            sx = ex + (k - 2.5) * 34.0 + math.sin(boil_step * 0.5 + k) * 9.0
            rise = (64.0 + 82.0 * _hash_f(k * 19 + 7)) * (0.45 + 0.55 * aft)
            sy = ground_y - rise
            parts.append(
                f'<path d="M{sx:.1f} {ground_y - 4:.1f} '
                f'Q{sx - 18:.1f} {ground_y - rise * 0.45:.1f} {sx + 10:.1f} {sy:.1f}" '
                f'fill="none" stroke="{PALETTE["cloud_plum_soft"]}" stroke-width="12.0" '
                f'stroke-linecap="round" opacity="{0.44 * aft:.2f}"/>'
                f'<path d="M{sx + 2:.1f} {ground_y - 6:.1f} '
                f'Q{sx - 12:.1f} {ground_y - rise * 0.48:.1f} {sx + 8:.1f} {sy + 4:.1f}" '
                f'fill="none" stroke="{PALETTE["warm_amber"]}" stroke-width="3.2" '
                f'stroke-linecap="round" opacity="{0.52 * aft:.2f}"/>'
                f'<circle cx="{sx + 6:.1f}" cy="{sy - 8:.1f}" r="{3.6 + (k % 2) * 1.6:.1f}" '
                f'fill="{PALETTE["solar_gold"] if k % 2 == 0 else PALETTE["ember_rust"]}" '
                f'opacity="{0.92 * aft:.2f}"/>'
            )

    return f'<g class="fx-ground-crater-debris" pointer-events="none">{"".join(parts)}</g>'


def _render_enemy_electrocution_rim_svg(
    ex: float,
    ey: float,
    strike_t: float,
    boil_step: int,
) -> str:
    """Crackling warm-amber/ivory electrocution rim arcs wrapping the struck enemy."""
    t = _clamp(strike_t, 0.0, 1.0)
    if t <= 0.05:
        return ""
    parts: List[str] = []
    for k in range(5):
        a0 = math.radians(-140.0 + k * 65.0 + _hash_signed(boil_step * 17 + k) * 16.0)
        a1 = a0 + math.radians(52.0)
        rx, ry = 56.0, 88.0
        x0, y0 = ex + math.cos(a0) * rx, ey + math.sin(a0) * ry
        x1, y1 = ex + math.cos(a1) * rx, ey + math.sin(a1) * ry
        pts = _build_forked_bolt_points(x0, y0, x1, y1, 4, 16.0, seed=boil_step * 43 + k * 11)
        d_arc = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        parts.append(
            f'<path d="{d_arc}" fill="none" stroke="{PALETTE["warm_amber"]}" '
            f'stroke-width="4.4" stroke-linecap="round" opacity="{0.86 * t:.2f}"/>'
            f'<path d="{d_arc}" fill="none" stroke="{PALETTE["ivory_core"]}" '
            f'stroke-width="1.8" stroke-linecap="round" opacity="{0.96 * t:.2f}"/>'
        )
    return f'<g class="fx-enemy-electrocution-rim" pointer-events="none">{"".join(parts)}</g>'


def _render_catch_glint_svg(cx: float, cy: float, glint_t: float) -> str:
    """Crisp 4-point golden-ivory catch glint when the Vajra returns to the caster's palm."""
    t = _clamp(glint_t, 0.0, 1.0)
    if t <= 0.02:
        return ""
    pulse = math.sin(t * math.pi)
    r_long = 76.0 * (0.50 + 0.50 * pulse)
    r_short = 13.5 * (0.50 + 0.50 * pulse)
    star_d = (
        f"M{cx:.1f} {cy - r_long:.1f} L{cx + r_short:.1f} {cy - r_short:.1f} "
        f"L{cx + r_long:.1f} {cy:.1f} L{cx + r_short:.1f} {cy + r_short:.1f} "
        f"L{cx:.1f} {cy + r_long:.1f} L{cx - r_short:.1f} {cy + r_short:.1f} "
        f"L{cx - r_long:.1f} {cy:.1f} L{cx - r_short:.1f} {cy - r_short:.1f} Z"
    )
    ring_r = 24.0 + 52.0 * _ease_out_cubic(t)
    return (
        f'<g class="fx-vajra-catch-glint" pointer-events="none">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{ring_r:.1f}" fill="none" '
        f'stroke="{PALETTE["solar_gold"]}" stroke-width="3.6" opacity="{0.84 * (1.0 - t * 0.55):.2f}"/>'
        f'<path d="{star_d}" fill="{PALETTE["ivory_core"]}" stroke="{PALETTE["warm_amber"]}" '
        f'stroke-width="2.4" stroke-linejoin="round" opacity="{0.96 * (0.45 + 0.55 * pulse):.2f}"/>'
        f"</g>"
    )


def _render_hitstop_flash_svg(
    w: int,
    h: int,
    focus_xy: Tuple[float, float],
    boil_step: int,
) -> str:
    """2-frame warm sepia-ink (#2a1d14) sakuga hit-stop impact flash at peak strike (0.60-0.66)."""
    fx, fy = focus_xy
    rays: List[str] = []
    for k in range(18):
        ang = math.radians(k * 20.0 + _hash_signed(boil_step * 17 + k) * 4.0)
        r0 = 96.0 + 42.0 * _hash_f(boil_step * 13 + k)
        r1 = max(w, h) * 1.15
        da = math.radians(1.6 + 1.8 * _hash_f(boil_step * 7 + k))
        x0, y0 = fx + math.cos(ang) * r0, fy + math.sin(ang) * r0
        x1, y1 = fx + math.cos(ang - da) * r1, fy + math.sin(ang - da) * r1
        x2, y2 = fx + math.cos(ang + da) * r1, fy + math.sin(ang + da) * r1
        col = PALETTE["ivory_core"] if k % 3 == 0 else PALETTE["solar_gold"]
        rays.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="{col}" opacity="0.28"/>'
        )
    return (
        f'<g class="fx-hitstop-sepia-flash" pointer-events="none">'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="{PALETTE["ink"]}" opacity="0.54"/>'
        + "".join(rays)
        + "</g>"
    )


# ---------------------------------------------------------------------------
# Caster & Target Figure Builders (Full side / 3/4 / front Parity)
# ---------------------------------------------------------------------------


def _build_caster_svg(
    caster: str,
    view: str,
    phase: float,
    px: float,
    py: float,
    scale: float,
    uid: str,
) -> str:
    """Build caster figure ('indra', 'arjuna', 'durga', 'shiva') with dynamic throw/channel/catch pose."""
    c_key = str(caster or "indra").strip().lower()
    if phase < 0.08:
        r_ang = _lerp(-35.0, -148.0, phase / 0.08)
        em = "fierce"
    elif phase < 0.26:
        r_ang = _lerp(-148.0, -72.0, _ease_out_cubic((phase - 0.08) / 0.18))
        em = "fierce"
    elif phase < 0.84:
        r_ang = -88.0 + math.sin(phase * 18.0) * 5.0
        em = "angry" if phase >= 0.54 else "fierce"
    else:
        r_ang = _lerp(-88.0, -64.0, (phase - 0.84) / 0.16)
        em = "calm"

    arm_swings = {"r_arm": r_ang, "l_arm": 26.0}
    c_uid = f"{uid}_cst"

    if c_key == "arjuna":
        fig = myth_cast.arjuna(
            uid=c_uid, em=em, view=view, facing=1, halo=False,
            hide_hand_weapon=True, arm_swings=arm_swings,
        )
    elif c_key == "durga":
        fig = myth_devi.durga(
            uid=c_uid, em=em, view=view, facing=1, halo=False,
            hide_hand_weapon=True, arm_swings=arm_swings,
        )
    elif c_key == "shiva":
        fig = myth_gods.shiva(
            uid=c_uid, em=em, view=view, facing=1, halo=False,
            hide_hand_weapon=True, arm_swings=arm_swings,
        )
    else:
        fig = myth_indra.indra(
            uid=c_uid, em=em, view=view, facing=1, halo=False,
            hide_hand_weapon=True, arm_swings=arm_swings,
        )
    return fig.place(px, py, scale).svg()


def _build_target_svg(
    target: str,
    view: str,
    phase: float,
    px: float,
    py: float,
    scale: float,
    uid: str,
    boil_step: int,
) -> str:
    """Build target asura ('mahisha', 'ravana', 'vritra', 'shumbha') with recoil jitter."""
    t_key = str(target or "mahisha").strip().lower()
    t_uid = f"{uid}_tgt"

    dx, dy, lean = 0.0, 0.0, 0.0
    em = "angry"
    if 0.56 <= phase <= 0.84:
        local = (phase - 0.56) / 0.28
        shake = 1.0 - local * 0.45
        dx = _hash_signed(boil_step * 29 + 3) * 11.0 * shake + 10.0 * local
        dy = abs(_hash_signed(boil_step * 17 + 5)) * 7.0 * shake
        lean = 5.5 * shake
        em = "shocked" if 0.58 <= phase <= 0.72 else "angry"
    elif phase > 0.84:
        aft = (phase - 0.84) / 0.16
        dx = 12.0
        dy = 8.0 * _ease_out_cubic(aft)
        lean = 7.0 * _ease_out_cubic(aft)
        em = "angry"

    facing = -1
    if t_key == "ravana":
        fig = myth_cast.ravana(uid=t_uid, em=em, view=view, facing=facing, halo=False)
    elif t_key == "shumbha":
        fig = myth_asura.shumbha(uid=t_uid, em=em, view=view, facing=facing, halo=False)
    elif t_key == "vritra":
        fig = myth_asura.tarakasura(uid=t_uid, em=em, view=view, facing=facing, halo=False)
    else:
        fig = myth_asura.mahisha(uid=t_uid, em=em, view=view, facing=facing, halo=False)

    placed_svg = fig.place(px + dx, py + dy, scale).svg()

    vritra_accent = ""
    if t_key == "vritra":
        hx = px + dx
        hy = py + dy - 135.0 * (scale / 0.28)
        vritra_accent = (
            f'<g class="fx-vritra-serpent-crest" opacity="0.88">'
            f'<path d="M{hx - 46:.1f} {hy + 32:.1f} Q{hx - 62:.1f} {hy - 22:.1f} {hx:.1f} {hy - 42:.1f} '
            f'Q{hx + 62:.1f} {hy - 22:.1f} {hx + 46:.1f} {hy + 32:.1f} Z" '
            f'fill="{PALETTE["cloud_indigo_deep"]}" stroke="{PALETTE["ink"]}" stroke-width="2.4"/>'
            f'<path d="M{hx - 32:.1f} {hy + 22:.1f} Q{hx:.1f} {hy - 26:.1f} {hx + 32:.1f} {hy + 22:.1f}" '
            f'fill="none" stroke="{PALETTE["cloud_ochre_rim"]}" stroke-width="2.2"/>'
            f"</g>"
        )

    if abs(lean) > 0.1:
        return (
            f'<g transform="rotate({lean:.1f} {px + dx:.1f} {py + dy + 190 * scale:.1f})">'
            f"{vritra_accent}{placed_svg}</g>"
        )
    return f"{vritra_accent}{placed_svg}"


# ---------------------------------------------------------------------------
# Main Public Standalone Frame Composer
# ---------------------------------------------------------------------------


def vajra_sky_storm_frame(
    caster: str = "indra",
    target: str = "mahisha",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    recall: bool = True,
    uid: Optional[str] = None,
) -> str:
    """Render a standalone 1280x720 `<svg>` frame of Indra's Sky-Throw Vajra Lightning Storm.

    Includes `crayon_human.DEFS` in `<defs>` (zero dangling `#crayon` refs),
    supports `caster` in `("indra", "arjuna", "durga", "shiva")`, `target` in
    `("mahisha", "ravana", "vritra", "shumbha")`, and `view` in
    `("side", "3/4", "front")`.
    """
    w = max(320, int(_fin(width, 1280)))
    h = max(180, int(_fin(height, 720)))
    p = _clamp(phase, 0.0, 1.0)
    v = _norm_view(view)
    bg_col = _sanitize_bg(bg)
    gid = _make_uid(uid, "vss")
    boil = _on_twos_step(p)

    sx_u = w / 1280.0
    sy_u = h / 720.0

    if v == "front":
        ground_y = 626.0 * sy_u
        caster_x, caster_sc = 320.0 * sx_u, 0.275 * min(sx_u, sy_u)
        caster_py = ground_y - 720.0 * caster_sc
        target_x, target_sc = 930.0 * sx_u, 0.25 * min(sx_u, sy_u)
        target_gy = ground_y - 32.0 * sy_u
        target_py = target_gy - 720.0 * target_sc
        sky_vajra_xy = (690.0 * sx_u, 138.0 * sy_u)
        hand_xy = (caster_x + 128.0 * sx_u, caster_py + 22.0 * sy_u)
    elif v == "3/4":
        ground_y = 630.0 * sy_u
        caster_x, caster_sc = 275.0 * sx_u, 0.28 * min(sx_u, sy_u)
        caster_py = ground_y - 720.0 * caster_sc
        target_x, target_sc = 955.0 * sx_u, 0.25 * min(sx_u, sy_u)
        target_gy = ground_y - 38.0 * sy_u
        target_py = target_gy - 720.0 * target_sc
        sky_vajra_xy = (735.0 * sx_u, 142.0 * sy_u)
        hand_xy = (caster_x + 122.0 * sx_u, caster_py + 12.0 * sy_u)
    else:  # side
        ground_y = 628.0 * sy_u
        caster_x, caster_sc = 248.0 * sx_u, 0.27 * min(sx_u, sy_u)
        caster_py = ground_y - 720.0 * caster_sc
        target_x, target_sc = 975.0 * sx_u, 0.27 * min(sx_u, sy_u)
        target_gy = ground_y
        target_py = target_gy - 720.0 * target_sc
        sky_vajra_xy = (755.0 * sx_u, 142.0 * sy_u)
        hand_xy = (caster_x + 114.0 * sx_u, caster_py + 20.0 * sy_u)

    target_hit_xy = (target_x, target_py - 20.0 * sy_u)

    # Storm atmosphere & cloud buildup envelope across the 4 phases
    if p < 0.26:
        storm_t = _smoothstep(p / 0.26) * 0.42
        cloud_t = _smoothstep(max(0.0, (p - 0.12) / 0.14)) * 0.44
    elif p < 0.54:
        local = (p - 0.26) / 0.28
        storm_t = _lerp(0.42, 0.96, _smoothstep(local))
        cloud_t = _lerp(0.44, 1.00, _smoothstep(local))
    elif p < 0.84:
        storm_t = 1.0
        cloud_t = 1.0
    else:
        local = (p - 0.84) / 0.16
        storm_t = _lerp(1.0, 0.54, _smoothstep(local))
        cloud_t = _lerp(1.0, 0.46, _smoothstep(local))

    hurl_ctrl = ((hand_xy[0] + sky_vajra_xy[0]) * 0.42, sky_vajra_xy[1] - 58.0 * sy_u)
    recall_ctrl = ((hand_xy[0] + sky_vajra_xy[0]) * 0.48, sky_vajra_xy[1] + 150.0 * sy_u)

    arc_trail_svg = ""
    spin_smear_svg = ""
    mandala_svg = ""
    deluge_svg = ""
    electro_rim_svg = ""
    catch_glint_svg = ""
    hitstop_svg = ""

    if p < 0.26:
        if p < 0.08:
            vx, vy = hand_xy[0] - 24.0 * sx_u, hand_xy[1] + 10.0 * sy_u
            v_rot = -42.0 - (p / 0.08) * 35.0
            v_sc = 0.52 * min(sx_u, sy_u)
            v_glow = 0.68
        else:
            u = _ease_out_cubic((p - 0.08) / 0.18)
            vx, vy = _quad_bezier(hand_xy, hurl_ctrl, sky_vajra_xy, u)
            v_rot = -77.0 + u * 540.0
            v_sc = _lerp(0.56, 0.72, u) * min(sx_u, sy_u)
            v_glow = 0.95
            arc_trail_svg = _render_arc_trail_svg(hand_xy, hurl_ctrl, sky_vajra_xy, u, boil, trail_len=0.55, sparks=12)
            spin_smear_svg = _render_spin_smears_svg(vx, vy, 54.0 * min(sx_u, sy_u), v_rot, boil, intensity=0.90)
    elif p < 0.54:
        local = (p - 0.26) / 0.28
        vx = sky_vajra_xy[0] + math.sin(boil * 0.8) * 4.0
        vy = sky_vajra_xy[1] + math.cos(boil * 0.7) * 5.0
        v_rot = 463.0 + local * 720.0
        v_sc = _lerp(0.72, 0.84, local) * min(sx_u, sy_u)
        v_glow = 1.15
        mandala_svg = _render_electric_mandala_svg(vx, vy, local, boil, v)
        spin_smear_svg = _render_spin_smears_svg(vx, vy, 62.0 * min(sx_u, sy_u), v_rot, boil, intensity=0.82)
    elif p < 0.84:
        local = (p - 0.54) / 0.30
        vx = sky_vajra_xy[0] + _hash_signed(boil * 19 + 3) * 5.0
        vy = sky_vajra_xy[1] + _hash_signed(boil * 23 + 7) * 4.0
        v_rot = 1183.0 + local * 540.0
        v_sc = 0.86 * min(sx_u, sy_u)
        v_glow = 1.30
        mandala_svg = _render_electric_mandala_svg(vx, vy, 1.0 - local * 0.25, boil, v)
        deluge_svg = render_sky_lightning_deluge_svg(
            (vx, vy + 24.0 * sy_u), target_hit_xy, phase=p, bolts=4 if v != "front" else 5, view=v, uid=f"{gid}_dl"
        )
        electro_rim_svg = _render_enemy_electrocution_rim_svg(
            target_x, target_py + 12.0 * sy_u, strike_t=1.0 - max(0.0, local - 0.75) / 0.25, boil_step=boil
        )
        if 0.60 <= p <= 0.66:
            hitstop_svg = _render_hitstop_flash_svg(w, h, target_hit_xy, boil)
    else:
        local = (p - 0.84) / 0.16
        if recall:
            u = _ease_in_out_quad(min(1.0, local / 0.64))
            vx, vy = _quad_bezier(sky_vajra_xy, recall_ctrl, hand_xy, u)
            v_rot = 1723.0 - u * 480.0
            v_sc = _lerp(0.80, 0.56, u) * min(sx_u, sy_u)
            v_glow = _lerp(1.10, 0.88, u)
            if u < 0.96:
                arc_trail_svg = _render_arc_trail_svg(
                    sky_vajra_xy, recall_ctrl, hand_xy, u, boil, trail_len=0.52, sparks=10
                )
                spin_smear_svg = _render_spin_smears_svg(vx, vy, 48.0 * min(sx_u, sy_u), v_rot, boil, intensity=0.72)
            if local >= 0.52:
                catch_glint_svg = _render_catch_glint_svg(hand_xy[0], hand_xy[1], (local - 0.52) / 0.48)
        else:
            vx, vy = sky_vajra_xy
            v_rot = 1723.0 + local * 180.0
            v_sc = 0.76 * min(sx_u, sy_u)
            v_glow = _lerp(1.10, 0.65, local)
            mandala_svg = _render_electric_mandala_svg(vx, vy, 0.55 * (1.0 - local), boil, v)

    impact_t = _clamp((p - 0.57) / 0.27, 0.0, 1.0) if 0.57 <= p <= 0.84 else 0.0
    aftermath_t = _clamp((p - 0.84) / 0.16, 0.0, 1.0) if p > 0.84 else 0.0
    crater_svg = _render_ground_crater_and_debris_svg(
        target_x, target_gy, impact_t=impact_t, boil_step=boil, view=v, aftermath_t=aftermath_t
    )

    shadows_svg = (
        f'<g class="fx-contact-shadows" pointer-events="none">'
        f'<ellipse cx="{caster_x:.1f}" cy="{ground_y + 4:.1f}" rx="{68 * sx_u:.1f}" ry="{14 * sy_u:.1f}" '
        f'fill="{PALETTE["ink"]}" opacity="0.22"/>'
        f'<ellipse cx="{target_x:.1f}" cy="{target_gy + 4:.1f}" rx="{74 * sx_u:.1f}" ry="{15 * sy_u:.1f}" '
        f'fill="{PALETTE["ink"]}" opacity="0.24"/>'
        f"</g>"
    )

    bg_svg = _render_backdrop_svg(w, h, bg_col, storm_t, ground_y, gid, v)
    clouds_svg = _render_storm_clouds_svg(sky_vajra_xy[0], sky_vajra_xy[1] - 18.0 * sy_u, w, cloud_t, boil, gid, v)
    caster_svg = _build_caster_svg(caster, v, p, caster_x, caster_py, caster_sc, gid)
    target_svg = _build_target_svg(target, v, p, target_x, target_py, target_sc, gid, boil)
    vajra_svg = _render_vajra_svg(vx, vy, v_rot, v_sc, f"{gid}_vj", glow_strength=v_glow, boil_step=boil)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">'
        f'<defs>{crayon_human.DEFS}'
        f'<clipPath id="{gid}_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>'
        f"</defs>"
        f'<g clip-path="url(#{gid}_clip)">'
        f"{bg_svg}"
        f"{clouds_svg}"
        f"{mandala_svg}"
        f"{shadows_svg}"
        f"{crater_svg}"
        f"{hitstop_svg}"
        f"{caster_svg}"
        f"{target_svg}"
        f"{electro_rim_svg}"
        f"{deluge_svg}"
        f"{arc_trail_svg}"
        f"{spin_smear_svg}"
        f"{vajra_svg}"
        f"{catch_glint_svg}"
        f"</g></svg>"
    )


__all__ = [
    "VERSION",
    "ON_TWOS_HZ",
    "MAX_DUST_SCALE",
    "PALETTE",
    "USAGE_NOTES",
    "render_sky_lightning_deluge_svg",
    "vajra_sky_storm_frame",
]
