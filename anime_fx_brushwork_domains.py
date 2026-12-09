"""anime_fx_brushwork_domains.py — Warm-Crayon Face-Safe Brushwork Elemental Slashes & Mythic Domain Expansion FX.

Researched Sakuga & modern anime VFX authentically adapted into the warm grainy
Shin-chan / Indian storybook crayon palette (zero pure black, zero pure white,
zero neon RGB, zero cold cyan 175-205 deg S>0.55).

v68.0.0 Track B Upgrade Highlights:
  - Face-Safe Brushwork Slashes (`face_safe=True`, `face_clearance_ratio=0.42`):
    Slashes originate cleanly from the weapon-tip / forward strike corridor in
    `side` and `3/4` views, and frame the deity cleanly in `front` view without
    cutting across the deity's face, crown, or upper chest.
  - Analytical Center Clearance Pockets for Mythic Domains (`kailasha_cosmic_domain`,
    `kurukshetra_war_domain`, `devi_shakti_lotus_domain`): Maintains a luminous
    warm-ivory/antique-gold silhouette pocket behind the deity's face and crown
    while petals, mandala spokes, dust-lines, and motes bloom around the outer annulus.
  - 12 Hz On-Twos Dry-Brush Crayon Boil (`ON_TWOS_HZ = 12.0`) & Variable-Weight
    Warm-Sepia Calligraphic Ink Tapers across all slashes and domain borders.
  - Hardened `_sanitize_bg()` against XML injection and forbidden hexes, plus
    full `NaN`/`Inf` safety, zero duplicate SVG IDs, and zero border clipping.

Researched Anime VFX Techniques Adapted into Warm Crayon:
  1. Ufotable / Demon Slayer-Inspired Textured Sumi-e & Ukiyo-e Elemental Brushwork Slashes
     (full view parity across `front`, `3/4`, `side`):
     - `agni_fire_breath_slash`: Sweeping dry-brush crimson/vermilion/saffron-gold
       flame-tongue ribbons with ember sparks and variable-weight warm-sepia calligraphic tapers.
     - `varuna_ukiyoe_wave_slash`: Swirling stylized ukiyo-e cresting wave ribbons in
       warm indigo-slate (`#385572`), sage-jade (`#4a7a64`), and parchment foam
       (`#faf2dc`) — zero cold cyan.
     - `indra_vajra_thunder_clap`: Jagged warm-amber & golden-ivory forked lightning
       brushwork ribbons with crackle nodes and warm-sepia ink trails (twin flanking
       bolts + overhead sky-crackle arc in face-safe `front` view).
     - `vayu_gale_whirl_slash`: Layered spiralling warm-sage/ivory wind-stream
       calligraphy arcs with fluttering leaf/petal wisps.

  2. Jujutsu Kaisen-Inspired Mythic Domain Expansion Unfold
     (full view parity across `front`, `3/4`, `side`):
     - `kailasha_cosmic_domain`: Expanding concentric warm-indigo & antique-gold
       mandala dome with floating cosmic crescent rings, sacred embers, and luminous center pocket.
     - `kurukshetra_war_domain`: Rising warm-terracotta/vermilion battlefield horizon
       dome with radial kinetic dust-lines, sun-disc halo, and luminous center pocket.
     - `devi_shakti_lotus_domain`: Blooming 12-petal crimson-gold celestial lotus
       barrier enveloping the frame with golden light motes and luminous sanctuary pocket.

Public API (100% backward compatible):
  - `render_brushwork_slash_svg(style="agni_fire_breath_slash", phase=0.5, view="side", width=1280, height=720, uid=None, face_safe=True, face_clearance_ratio=0.42) -> str`
  - `render_mythic_domain_svg(domain="devi_shakti_lotus_domain", phase=0.5, view="front", width=1280, height=720, uid=None, face_safe=True, face_clearance_ratio=0.42) -> str`
  - `brushwork_domain_fx_frame(preset="agni_fire_breath_slash", canon="durga", phase=0.5, view="side", width=1280, height=720, bg="#f4ead6", uid=None, face_safe=True, face_clearance_ratio=0.42) -> str`
  - `USAGE_NOTES`: Structured production guide (`when_to_use`, `avoid_when`,
    `narration_beats`, `recommended_views`, `recommended_sfx`, `face_safe_notes`).
"""

from __future__ import annotations

import colorsys
import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

__version__ = "85.0.0"

ON_TWOS_HZ: float = 12.0
DEFAULT_FACE_CLEARANCE_RATIO: float = 0.42

BRUSHWORK_SLASH_STYLES: Tuple[str, ...] = (
    "agni_fire_breath_slash",
    "varuna_ukiyoe_wave_slash",
    "indra_vajra_thunder_clap",
    "vayu_gale_whirl_slash",
)

MYTHIC_DOMAIN_STYLES: Tuple[str, ...] = (
    "kailasha_cosmic_domain",
    "kurukshetra_war_domain",
    "devi_shakti_lotus_domain",
)

ALL_PRESETS: Tuple[str, ...] = BRUSHWORK_SLASH_STYLES + MYTHIC_DOMAIN_STYLES
SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

__all__ = [
    "__version__",
    "ON_TWOS_HZ",
    "DEFAULT_FACE_CLEARANCE_RATIO",
    "BRUSHWORK_SLASH_STYLES",
    "MYTHIC_DOMAIN_STYLES",
    "ALL_PRESETS",
    "SUPPORTED_VIEWS",
    "PALETTE",
    "USAGE_NOTES",
    "render_brushwork_slash_svg",
    "render_mythic_domain_svg",
    "brushwork_domain_fx_frame",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette (100% palette_audit --strict --strict-fx clean)
# ---------------------------------------------------------------------------

PALETTE: Dict[str, str] = {
    # Warm inks & shadows
    "ink_indigo": "#2a1f45",
    "ink_plum": "#221638",
    "ink_regalia": "#2a1d3a",
    "ink_sepia": "#2c1d12",
    "ink_umber": "#3a2820",
    "ink_charcoal": "#2e252c",
    "ink_bark": "#5c3b22",
    # Parchment & warm highlights
    "parchment": "#f4ead6",
    "aged_parchment": "#efe2c6",
    "ivory_foam": "#faf2dc",
    "warm_cream": "#fff4ca",
    "butter_glow": "#fff8dc",
    "starlight": "#fff8e0",
    "fiber_ochre": "#b49054",
    "sandstone": "#c9b492",
    "sandstone_mid": "#b88c66",
    "sandstone_deep": "#8e5a3c",
    # Agni fire brushwork
    "agni_deep": "#5c1c1c",
    "agni_crimson": "#7c2028",
    "agni_kumkum": "#8e2a22",
    "agni_vermilion": "#b83238",
    "agni_terracotta": "#c94236",
    "agni_ember": "#d95c26",
    "agni_flame": "#e87a24",
    "agni_amber": "#e89a38",
    "agni_gold": "#f2cf66",
    "agni_saffron": "#f6d47a",
    # Varuna ukiyo-e wave brushwork (ZERO cold cyan!)
    "varuna_deep": "#283b54",
    "varuna_indigo_slate": "#385572",
    "varuna_slate_mid": "#4d6b85",
    "varuna_sage_jade": "#4a7a64",
    "varuna_jade_mid": "#66917b",
    "varuna_jade_soft": "#8fb09a",
    "varuna_mist": "#d8e0d2",
    # Indra vajra thunder brushwork
    "indra_sepia": "#2c1d12",
    "indra_bronze": "#8c5c16",
    "indra_ochre": "#b87624",
    "indra_amber": "#d98c2b",
    "indra_saffron": "#e8a13a",
    "indra_gold": "#f2cf66",
    "indra_ivory": "#fff4ca",
    # Vayu gale whirl brushwork
    "vayu_forest": "#3b543b",
    "vayu_leaf": "#4a6a4a",
    "vayu_sage": "#6e8c6e",
    "vayu_moss": "#8da885",
    "vayu_celadon": "#b8ccb0",
    "vayu_petal_gold": "#e0a23a",
    "vayu_petal_terra": "#c96236",
    # Kailasha cosmic domain
    "cosmic_void": "#181428",
    "cosmic_indigo": "#242454",
    "cosmic_mid": "#35386e",
    "cosmic_horizon": "#48528a",
    "cosmic_plum": "#644474",
    "antique_gold": "#c8a04a",
    "temple_gold": "#e0b44a",
    "deep_gold": "#9c6b1c",
    # Kurukshetra war domain
    "war_deep": "#4d1e18",
    "war_umber": "#6b2c20",
    "war_terracotta": "#b84a32",
    "war_vermilion": "#c95d36",
    "war_saffron": "#d96b27",
    # Devi Shakti lotus domain
    "shakti_deep": "#3b1622",
    "shakti_plum": "#5e1d2a",
    "shakti_crimson": "#8e2a22",
    "shakti_petal_red": "#b83238",
    "shakti_petal_rose": "#d1446a",
    "shakti_petal_blush": "#e68a98",
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "anime_fx_brushwork_domains",
    "version": __version__,
    "palette_contract": (
        "100% warm grainy Shin-chan / Indian storybook crayon palette: "
        "zero pure black, zero pure white, zero neon RGB, zero cold cyan (175-205 deg S>0.55). "
        "Water wave slashes use warm indigo-slate (#385572), sage-jade (#4a7a64), and parchment foam (#faf2dc). "
        "Caller `bg` is hardened via `_sanitize_bg()` against XML injection and forbidden hexes."
    ),
    "face_safe_notes": (
        "All brushwork slashes and mythic domains default to `face_safe=True` with "
        "`face_clearance_ratio=0.42` (clamped to [0.18, 0.72]). In `side` and `3/4` views, "
        "slashes originate cleanly from the weapon-tip / forward strike corridor without cutting "
        "across the deity's face or chest; in `front` view, curved slashes frame the lower-flank "
        "strike plane and `indra_vajra_thunder_clap` splits into twin flanking bolts + overhead sky-crackle. "
        "Mythic domains preserve a luminous warm-ivory/gold center silhouette pocket behind the "
        "deity's face and crown. Set `face_safe=False` only for character-free full-bleed impact overlays."
    ),
    "craft_cadence": (
        "12 Hz on-twos dry-brush crayon boil (`ON_TWOS_HZ = 12.0`) over smooth 24 fps sweep and "
        "domain expansion motion, paired with variable-weight warm-sepia calligraphic ink tapers."
    ),
    "when_to_use": [
        "Heroic elemental weapon cleaves, Astra unleashing beats, and decisive divine strikes where textured sumi-e or ukiyo-e brushwork adds hand-crafted Sakuga energy without obscuring facial acting.",
        "Climax realm-shift reveals, sacred sanctuary manifestations, and cosmic battlefield expansions inspired by Domain Expansion framing with clean center silhouette pockets.",
        "High-retention YouTube Shorts hooks (0-3s) and episode climax turns across front, 3/4, and side camera angles.",
    ],
    "avoid_when": [
        "Quiet dialogue, gentle domestic/ashram moments, or comedic slice-of-life beats where intense combat brushwork or full-frame domain domes would overpower subtle acting.",
        "Stacking two full-frame domain expansions simultaneously without crossfading, which muddies silhouette readability.",
        "Passing `face_safe=False` when a hero or deity is placed in the frame, as full-bleed foreground slashes can cross the face and crown.",
    ],
    "narration_beats": {
        "agni_fire_breath_slash": "Igniting divine wrath, Agni-Astra release, Durga/Kartikeya blazing cleave, or burning away illusion.",
        "varuna_ukiyoe_wave_slash": "Varuna-Astra surge, Samudra Manthan tidal swell, Ganga descent, or sweeping demonic fires away with sacred waters.",
        "indra_vajra_thunder_clap": "Indra's Vajra thunderbolt strike, sudden speed-blitz vanish, or sky-splitting judgment beat.",
        "vayu_gale_whirl_slash": "Vayu-Astra cyclone, Hanuman's supersonic leap wake, or scattering a demon army with sacred wind.",
        "kailasha_cosmic_domain": "Shiva's third-eye cosmic reveal, Kailasha meditation barrier, or time-stopping metaphysical proclamation.",
        "kurukshetra_war_domain": "Battlefield vow, conch-blow war declaration, chariot charge horizon, or Mahabharata climax tension.",
        "devi_shakti_lotus_domain": "Devi Mahatmya awakening, Durga/Mahakali radiant protection barrier, or triumphant celestial lotus manifestation.",
    },
    "recommended_views": {
        "agni_fire_breath_slash": ["side", "3/4", "front"],
        "varuna_ukiyoe_wave_slash": ["3/4", "side", "front"],
        "indra_vajra_thunder_clap": ["side", "3/4", "front"],
        "vayu_gale_whirl_slash": ["3/4", "front", "side"],
        "kailasha_cosmic_domain": ["front", "3/4", "side"],
        "kurukshetra_war_domain": ["3/4", "side", "front"],
        "devi_shakti_lotus_domain": ["front", "3/4", "side"],
    },
    "recommended_sfx": {
        "agni_fire_breath_slash": ["fire_whoosh_ignite", "blade_slash_whoosh"],
        "varuna_ukiyoe_wave_slash": ["blade_slash_whoosh", "petal_wind_chime"],
        "indra_vajra_thunder_clap": ["vajra_lightning_crack", "impact_thunder_thump"],
        "vayu_gale_whirl_slash": ["blade_slash_whoosh", "petal_wind_chime"],
        "kailasha_cosmic_domain": ["astra_charge_hum", "temple_bell_ghanta"],
        "kurukshetra_war_domain": ["shankha_conch_blow", "chariot_hooves_rumble"],
        "devi_shakti_lotus_domain": ["temple_bell_ghanta", "weapon_summon_shimmer"],
    },
}

# ---------------------------------------------------------------------------
# UID Generator, Hardened _sanitize_bg() & Numeric Safety Helpers (NaN/Inf proof)
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)
_HEX_BG_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def _next_uid(uid: Optional[str], prefix: str) -> str:
    seq = next(_UID_COUNTER)
    if uid is None or not str(uid).strip():
        return f"{prefix}_{seq}"
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", str(uid).strip())
    if not cleaned or not cleaned[0].isalpha():
        cleaned = f"{prefix}_{cleaned}"
    return f"{cleaned}_{seq}"


def _safe_float(val: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        if isinstance(val, bool) or val is None:
            v = float(default)
        else:
            v = float(val)
    except (TypeError, ValueError):
        v = float(default)
    if not math.isfinite(v):
        v = float(default)
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_phase(phase: Any) -> float:
    return _safe_float(phase, default=0.5, lo=0.0, hi=1.0)


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default=default, lo=64.0, hi=8192.0)


def _safe_view(view: Any, default: str = "side") -> str:
    if not isinstance(view, str):
        return default
    v = view.strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("front", "frontal", "center"):
        return "front"
    if v in ("3/4", "3_4", "three_quarter", "threequarter", "oblique", "iso"):
        return "3/4"
    if v in ("side", "profile", "lateral", "left", "right"):
        return "side"
    return default


def _sanitize_bg(bg: Any, default: str = PALETTE["parchment"]) -> str:
    """Validate caller `bg` against XML injection, pure black/white, neon RGB, and cold cyan."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if any(ch in raw for ch in ("<", ">", '"', "'", "&", ";", "(", ")", "\n", "\r", "\\")):
        return default
    m = _HEX_BG_RE.match(raw)
    if not m:
        return default
    hex_body = m.group(1)
    if len(hex_body) == 3:
        hex_body = "".join(c * 2 for c in hex_body)
    r = int(hex_body[0:2], 16) / 255.0
    g = int(hex_body[2:4], 16) / 255.0
    b = int(hex_body[4:6], 16) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    # Reject pure/near-pure black
    if v < 0.08:
        return default
    # Reject pure/near-pure white
    if v > 0.99 and s < 0.02:
        return default
    # Reject cold cyan (175..205 deg, S > 0.55)
    if 175.0 <= h_deg <= 205.0 and s > 0.55:
        return default
    # Reject neon RGB (S > 0.92 & V > 0.95)
    if s > 0.92 and v > 0.95:
        return default
    return f"#{hex_body.lower()}"


# Backward-compatible alias
_safe_bg = _sanitize_bg


def _resolve_face_clearance(
    face_safe: Any = True,
    face_clearance_ratio: Any = DEFAULT_FACE_CLEARANCE_RATIO,
    default: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> float:
    if not bool(face_safe):
        return 0.0
    return _safe_float(face_clearance_ratio, default=default, lo=0.18, hi=0.72)


def _quantize_on_twos(
    phase: Any,
    cadence_hz: float = ON_TWOS_HZ,
    duration_s: float = 1.0,
) -> Tuple[float, int]:
    """Quantize continuous phase onto a crisp 12 Hz on-twos dry-brush crayon boil cadence."""
    p = _safe_phase(phase)
    hz = max(1.0, _safe_float(cadence_hz, ON_TWOS_HZ, lo=1.0, hi=60.0))
    dur = max(0.25, _safe_float(duration_s, 1.0, lo=0.25, hi=30.0))
    steps = max(2, int(round(hz * dur)))
    step_idx = min(steps, int(math.floor(p * steps + 1e-9)))
    snapped = max(0.0, min(1.0, step_idx / float(steps)))
    return (snapped, step_idx)


def _f(v: float) -> str:
    v = _safe_float(v, 0.0)
    return f"{v:.1f}"


def _clamp_xy(x: float, y: float, w: float, h: float, margin: float = 16.0) -> Tuple[float, float]:
    m = max(4.0, min(margin, w * 0.15, h * 0.15))
    return (
        max(m, min(w - m, _safe_float(x, w * 0.5))),
        max(m, min(h - m, _safe_float(y, h * 0.5))),
    )


def _smoothstep(e0: float, e1: float, x: float) -> float:
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def _ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out_sine(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def _hash_noise(i: int, seed: int = 17) -> float:
    """Deterministic pseudo-random float in [-1.0, 1.0] without global RNG state."""
    x = math.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    return (x - math.floor(x)) * 2.0 - 1.0


# ---------------------------------------------------------------------------
# Analytical Face-Safe Clearance Zones & Particle/Branch Steering
# ---------------------------------------------------------------------------

def _deity_face_zone(
    view: str,
    w: float,
    h: float,
    is_domain: bool,
    clearance: float,
) -> Tuple[float, float, float, float]:
    """Return analytical face/crown/upper-chest clearance ellipse (fcx, fcy, frx, fry)."""
    if clearance <= 0.0:
        return (w * 0.5, h * 0.5, 0.0, 0.0)
    scale_r = clearance / DEFAULT_FACE_CLEARANCE_RATIO
    if is_domain:
        fcx = w * (0.50 if view == "front" else (0.44 if view == "3/4" else 0.34))
        fcy = h * 0.41
        frx = w * 0.165 * scale_r
        fry = h * 0.33 * scale_r
    else:
        fcx = w * (0.50 if view == "front" else (0.32 if view == "3/4" else 0.26))
        fcy = h * 0.36
        frx = w * (0.175 if view == "front" else 0.145) * scale_r
        fry = h * 0.31 * scale_r
    return (fcx, fcy, frx, fry)


def _push_outside_face_zone(
    px: float,
    py: float,
    zone: Tuple[float, float, float, float],
    w: float,
    h: float,
    pad: float = 1.08,
) -> Tuple[float, float]:
    """Analytically project any stray particle/spark/scroll outside the deity face/crown pocket."""
    fcx, fcy, frx, fry = zone
    if frx <= 1e-3 or fry <= 1e-3:
        return _clamp_xy(px, py, w, h, margin=18.0)
    rx = frx * pad
    ry = fry * pad
    dx = (px - fcx) / rx
    dy = (py - fcy) / ry
    d2 = dx * dx + dy * dy
    if d2 < 1.0:
        dist = math.sqrt(d2)
        if dist < 1e-4:
            dx, dy = 1.0, -0.35
            dist = math.hypot(dx, dy)
        nx = fcx + (dx / dist) * rx * 1.04
        ny = fcy + (dy / dist) * ry * 1.04
        return _clamp_xy(nx, ny, w, h, margin=18.0)
    return _clamp_xy(px, py, w, h, margin=18.0)


# ---------------------------------------------------------------------------
# Geometry & Variable-Weight Calligraphic Brushwork Primitives
# ---------------------------------------------------------------------------

def _eval_cubic(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    t: float,
) -> Tuple[float, float]:
    mt = 1.0 - t
    mt2 = mt * mt
    t2 = t * t
    x = mt2 * mt * p0[0] + 3.0 * mt2 * t * p1[0] + 3.0 * mt * t2 * p2[0] + t2 * t * p3[0]
    y = mt2 * mt * p0[1] + 3.0 * mt2 * t * p1[1] + 3.0 * mt * t2 * p2[1] + t2 * t * p3[1]
    return (x, y)


def _sample_cubic_chain(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    steps: int = 36,
    u_start: float = 0.0,
    u_end: float = 1.0,
) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    n = max(4, steps)
    for i in range(n + 1):
        u = u_start + (u_end - u_start) * (i / float(n))
        pts.append(_eval_cubic(p0, p1, p2, p3, u))
    return pts


def _compute_normals(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    n = len(pts)
    normals: List[Tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            dx = pts[1][0] - pts[0][0]
            dy = pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx = pts[n - 1][0] - pts[n - 2][0]
            dy = pts[n - 1][1] - pts[n - 2][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy)
        if length < 1e-6:
            normals.append((0.0, -1.0))
        else:
            normals.append((-dy / length, dx / length))
    return normals


def _brush_ribbon_path(
    pts: Sequence[Tuple[float, float]],
    half_widths: Sequence[float],
    tooth_amp: float = 0.0,
    tooth_seed: int = 11,
    offset_normal: float = 0.0,
) -> str:
    """Build a closed variable-width calligraphic brush ribbon SVG path."""
    n = len(pts)
    if n < 2:
        return ""
    norms = _compute_normals(pts)
    left: List[Tuple[float, float]] = []
    right: List[Tuple[float, float]] = []
    for i in range(n):
        nx, ny = norms[i]
        hw = max(0.2, half_widths[i])
        t = i / float(max(1, n - 1))
        edge_fade = math.sin(math.pi * t)
        j_l = tooth_amp * edge_fade * _hash_noise(i * 3 + 1, tooth_seed) if tooth_amp > 0.0 else 0.0
        j_r = tooth_amp * edge_fade * _hash_noise(i * 3 + 2, tooth_seed + 7) if tooth_amp > 0.0 else 0.0
        cx = pts[i][0] + nx * offset_normal
        cy = pts[i][1] + ny * offset_normal
        left.append((cx + nx * (hw + j_l), cy + ny * (hw + j_l)))
        right.append((cx - nx * (hw + j_r), cy - ny * (hw + j_r)))

    parts = [f"M {_f(left[0][0])} {_f(left[0][1])}"]
    for i in range(1, n - 1):
        mx = 0.5 * (left[i][0] + left[i + 1][0])
        my = 0.5 * (left[i][1] + left[i + 1][1])
        parts.append(f"Q {_f(left[i][0])} {_f(left[i][1])} {_f(mx)} {_f(my)}")
    parts.append(f"L {_f(left[-1][0])} {_f(left[-1][1])}")
    parts.append(f"L {_f(right[-1][0])} {_f(right[-1][1])}")
    for i in range(n - 2, 0, -1):
        mx = 0.5 * (right[i][0] + right[i - 1][0])
        my = 0.5 * (right[i][1] + right[i - 1][1])
        parts.append(f"Q {_f(right[i][0])} {_f(right[i][1])} {_f(mx)} {_f(my)}")
    parts.append(f"L {_f(right[0][0])} {_f(right[0][1])} Z")
    return " ".join(parts)


def _calligraphic_taper_ink_ribbon(
    pts: Sequence[Tuple[float, float]],
    base_hw: Sequence[float],
    sc: float,
    tooth_seed: int,
    boil_step: int,
    ink_col: str = PALETTE["ink_sepia"],
    side_sign: float = 1.0,
    opacity: float = 0.88,
) -> str:
    """Variable-weight warm-sepia sumi-e calligraphic ink edge with 12 Hz on-twos dry-brush boil.

    Produces a razor-thin needle entry, expressive pressurized ink belly along the outer arc,
    broken dry-brush skip-streaks, and multi-filament feathered bristle-split exit tapers.
    """
    n = len(pts)
    if n < 3:
        return ""
    norms = _compute_normals(pts)
    edge_pts: List[Tuple[float, float]] = []
    taper_hw: List[float] = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        nx, ny = norms[i]
        # Sumi-e pressure profile: needle entry -> bold pressurized belly -> razor flicked tail
        entry = _smoothstep(0.0, 0.14, t)
        exit_f = 1.0 - _smoothstep(0.76, 1.0, t)
        belly = math.sin(math.pi * (t ** 0.78)) ** 1.1
        pressure = entry * (0.28 + 0.85 * belly) * (0.35 + 0.65 * exit_f)
        boil_j = _hash_noise(i * 5 + boil_step * 11, tooth_seed) * 2.1 * sc
        off = (base_hw[i] + 1.8 * sc) * side_sign
        edge_pts.append((pts[i][0] + nx * off, pts[i][1] + ny * off))
        taper_hw.append(max(0.35 * sc, (0.45 + 6.4 * pressure) * sc + boil_j * 0.48))

    d_taper = _brush_ribbon_path(
        edge_pts,
        taper_hw,
        tooth_amp=3.1 * sc,
        tooth_seed=tooth_seed + boil_step * 7,
    )
    parts: List[str] = [f'<path d="{d_taper}" fill="{ink_col}" opacity="{opacity:.2f}"/>']

    # Dry-brush bristle-split filaments peeling off the trailing 45% of the stroke
    tail_start = max(2, int(n * 0.52))
    for f_i in range(3):
        f_pts: List[Tuple[float, float]] = []
        f_hw: List[float] = []
        sub_n = n - tail_start
        if sub_n < 3:
            continue
        for k in range(sub_n):
            idx = tail_start + k
            u = k / float(max(1, sub_n - 1))
            nx, ny = norms[idx]
            splay = (3.8 + f_i * 4.4) * sc * (u ** 1.25) * side_sign
            ex, ey = edge_pts[idx]
            f_pts.append((ex + nx * splay, ey + ny * splay))
            f_hw.append(max(0.28 * sc, (2.2 - f_i * 0.42) * sc * (1.0 - u) ** 0.85))
        d_fil = _brush_ribbon_path(f_pts, f_hw, tooth_amp=1.2 * sc, tooth_seed=tooth_seed + f_i * 19 + boil_step * 3)
        parts.append(f'<path d="{d_fil}" fill="{ink_col}" opacity="{max(0.32, opacity - 0.16 - f_i * 0.10):.2f}"/>')

    # Broken dry-brush skip-dashes riding just outside the calligraphic spine
    for s_i in range(3):
        a = max(1, int(n * (0.14 + s_i * 0.25)))
        b = min(n - 1, a + max(3, int(n * 0.16)))
        if b - a < 2:
            continue
        sk_pts = []
        sk_hw = []
        for idx in range(a, b + 1):
            u = (idx - a) / float(max(1, b - a))
            nx, ny = norms[idx]
            off_s = (base_hw[idx] + (6.8 + s_i * 2.2) * sc) * side_sign
            sk_pts.append((pts[idx][0] + nx * off_s, pts[idx][1] + ny * off_s))
            sk_hw.append(max(0.3 * sc, 2.1 * sc * math.sin(math.pi * u)))
        d_sk = _brush_ribbon_path(sk_pts, sk_hw, tooth_amp=0.9 * sc, tooth_seed=tooth_seed + 41 + s_i * 13 + boil_step)
        parts.append(f'<path d="{d_sk}" fill="{ink_col}" opacity="{max(0.28, opacity * 0.68):.2f}"/>')

    return "".join(parts)


def _organic_ink_splatter_droplets(
    pts: Sequence[Tuple[float, float]],
    norms: Sequence[Tuple[float, float]],
    hw_arr: Sequence[float],
    zone: Tuple[float, float, float, float],
    w: float,
    h: float,
    sc: float,
    boil_step: int,
    seed: int,
    primary_col: str,
    highlight_col: str,
    ink_col: str = PALETTE["ink_sepia"],
    count: int = 22,
    crest_bias: float = -1.0,
) -> str:
    """Render centrifugal organic sumi-e ink-splatter teardrops and warm highlight flecks."""
    n = len(pts)
    if n < 4:
        return ""
    els: List[str] = []
    for k in range(count):
        idx = int(((k * 11 + boil_step * 2 + seed) % max(1, n - 4)) + 2)
        px, py = pts[idx]
        nx, ny = norms[idx]
        tx = pts[min(n - 1, idx + 1)][0] - pts[max(0, idx - 1)][0]
        ty = pts[min(n - 1, idx + 1)][1] - pts[max(0, idx - 1)][1]
        tlen = max(1e-5, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen

        side = crest_bias if (k % 4 != 0) else -crest_bias
        dist = (hw_arr[idx] * 0.92 + (10.0 + 52.0 * abs(_hash_noise(k, seed + 17))) * sc) * side
        fling = (8.0 + 24.0 * abs(_hash_noise(k + boil_step, seed + 31))) * sc
        dx, dy = _push_outside_face_zone(
            px + nx * dist + tx * fling * 0.45,
            py + ny * dist + ty * fling * 0.45,
            zone,
            w,
            h,
            pad=1.08,
        )
        dx, dy = _clamp_xy(dx, dy, w, h, margin=20.0)
        vx = tx * 0.72 + nx * side * 0.68
        vy = ty * 0.72 + ny * side * 0.68
        ang = math.degrees(math.atan2(vy, vx)) + _hash_noise(k, seed + 53) * 18.0
        size = (3.2 + 5.8 * abs(_hash_noise(k + boil_step, seed + 71))) * sc

        if k % 3 == 0:
            # Elongated sumi-e ink-splatter teardrop flick
            L = size * 2.55
            W = size * 0.62
            els.append(
                f'<g transform="translate({_f(dx)},{_f(dy)}) rotate({_f(ang)})">'
                f'<path d="M {_f(-L * 0.65)} 0 Q 0 {_f(-W)} {_f(L * 0.48)} 0 Q 0 {_f(W)} {_f(-L * 0.65)} 0 Z" '
                f'fill="{ink_col}" opacity="0.82"/>'
                f'</g>'
            )
        elif k % 3 == 1:
            # Warm highlight droplet with subtle ink rim
            L = size * 1.95
            W = size * 0.70
            els.append(
                f'<g transform="translate({_f(dx)},{_f(dy)}) rotate({_f(ang)})">'
                f'<path d="M {_f(-L * 0.6)} 0 Q 0 {_f(-W)} {_f(L * 0.45)} 0 Q 0 {_f(W)} {_f(-L * 0.6)} 0 Z" '
                f'fill="{highlight_col}" stroke="{ink_col}" stroke-width="{_f(0.85 * sc)}" opacity="0.90"/>'
                f'</g>'
            )
        else:
            # Tiny dry-brush splatter mist dot pair
            r1 = max(1.1 * sc, size * 0.42)
            r2 = max(0.8 * sc, size * 0.24)
            ox = math.cos(math.radians(ang)) * size * 1.35
            oy = math.sin(math.radians(ang)) * size * 1.35
            els.append(
                f'<circle cx="{_f(dx)}" cy="{_f(dy)}" r="{_f(r1)}" fill="{primary_col}" opacity="0.84"/>'
                f'<circle cx="{_f(dx + ox)}" cy="{_f(dy + oy)}" r="{_f(r2)}" fill="{ink_col}" opacity="0.72"/>'
            )
    return "".join(els)


def _temple_mandala_arch_ring(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    n_arches: int,
    rot_deg: float,
    arch_depth: float,
    stroke_col: str,
    fill_col: str,
    sc: float,
    fill_opacity: float = 0.22,
    stroke_opacity: float = 0.78,
) -> str:
    """Concentric carved Indian temple-mandala scallop/torana arch ring."""
    if n_arches < 4:
        return ""
    step = 360.0 / float(n_arches)
    parts: List[str] = []
    for k in range(n_arches):
        a0 = math.radians(k * step + rot_deg)
        a1 = math.radians((k + 0.5) * step + rot_deg)
        a2 = math.radians((k + 1.0) * step + rot_deg)
        p0x, p0y = cx + math.cos(a0) * rx, cy + math.sin(a0) * ry
        tipx = cx + math.cos(a1) * (rx + arch_depth * (rx / max(1.0, ry)))
        tipy = cy + math.sin(a1) * (ry + arch_depth)
        p2x, p2y = cx + math.cos(a2) * rx, cy + math.sin(a2) * ry
        c1x = cx + math.cos(a0 + (a1 - a0) * 0.48) * (rx + arch_depth * 0.85)
        c1y = cy + math.sin(a0 + (a1 - a0) * 0.48) * (ry + arch_depth * 0.85)
        c2x = cx + math.cos(a2 - (a2 - a1) * 0.48) * (rx + arch_depth * 0.85)
        c2y = cy + math.sin(a2 - (a2 - a1) * 0.48) * (ry + arch_depth * 0.85)
        parts.append(
            f'<path d="M {_f(p0x)} {_f(p0y)} Q {_f(c1x)} {_f(c1y)} {_f(tipx)} {_f(tipy)} '
            f'Q {_f(c2x)} {_f(c2y)} {_f(p2x)} {_f(p2y)}" '
            f'fill="{fill_col}" fill-opacity="{fill_opacity:.2f}" '
            f'stroke="{stroke_col}" stroke-width="{_f(1.8 * sc)}" stroke-opacity="{stroke_opacity:.2f}" '
            f'stroke-linejoin="round"/>'
        )
    return "".join(parts)


def _mandala_calligraphic_arc_ring(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rot_deg: float,
    sc: float,
    boil_step: int,
    ink_col: str,
    gold_col: str,
    n_arcs: int = 4,
    opacity: float = 0.72,
) -> str:
    """Broken tapered dry-brush calligraphic ink & gold boundary arcs framing a domain ring."""
    els: List[str] = []
    span = 360.0 / float(max(2, n_arcs))
    for a_i in range(n_arcs):
        a_start = rot_deg + a_i * span + 8.0 + _hash_noise(a_i + boil_step, 521) * 3.0
        a_len = span * 0.72
        pts: List[Tuple[float, float]] = []
        hw: List[float] = []
        segs = 18
        for s in range(segs):
            u = s / float(segs - 1)
            ang = math.radians(a_start + a_len * u)
            pts.append((cx + math.cos(ang) * rx, cy + math.sin(ang) * ry))
            hw.append(max(0.4 * sc, 3.8 * sc * (math.sin(math.pi * u) ** 0.85)))
        d_ink = _brush_ribbon_path(pts, hw, tooth_amp=1.6 * sc, tooth_seed=541 + a_i * 17 + boil_step * 5)
        hw_g = [v * 0.48 for v in hw]
        d_gold = _brush_ribbon_path(pts, hw_g, tooth_amp=0.8 * sc, tooth_seed=563 + a_i * 11 + boil_step * 3, offset_normal=-1.4 * sc)
        els.append(
            f'<path d="{d_ink}" fill="{ink_col}" opacity="{opacity:.2f}"/>'
            f'<path d="{d_gold}" fill="{gold_col}" opacity="{min(0.88, opacity + 0.10):.2f}"/>'
        )
    return "".join(els)


def _polyline_path(pts: Sequence[Tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    parts = [f"M {_f(pts[0][0])} {_f(pts[0][1])}"]
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        parts.append(f"Q {_f(pts[i][0])} {_f(pts[i][1])} {_f(mx)} {_f(my)}")
    parts.append(f"L {_f(pts[-1][0])} {_f(pts[-1][1])}")
    return " ".join(parts)


def _star_spark_path(cx: float, cy: float, r_outer: float, r_inner: float, spikes: int = 4, rot_deg: float = 0.0) -> str:
    pts: List[str] = []
    rad0 = math.radians(rot_deg)
    total = spikes * 2
    for i in range(total):
        ang = rad0 + math.pi * i / float(spikes)
        r = r_outer if i % 2 == 0 else r_inner
        px = cx + r * math.cos(ang)
        py = cy + r * math.sin(ang)
        pts.append(f"{'M' if i == 0 else 'L'} {_f(px)} {_f(py)}")
    return " ".join(pts) + " Z"


def _lotus_petal_path(cx: float, cy: float, angle_rad: float, length: float, width: float, base_r: float = 0.0) -> str:
    """Hand-drawn curved Indian temple lotus petal oriented along angle_rad."""
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    nx = -sa
    ny = ca

    bx = cx + ca * base_r
    by = cy + sa * base_r
    tx = cx + ca * (base_r + length)
    ty = cy + sa * (base_r + length)

    c1x = bx + ca * (length * 0.36) + nx * (width * 0.58)
    c1y = by + sa * (length * 0.36) + ny * (width * 0.58)
    c2x = bx + ca * (length * 0.74) + nx * (width * 0.34)
    c2y = by + sa * (length * 0.74) + ny * (width * 0.34)

    c3x = bx + ca * (length * 0.74) - nx * (width * 0.34)
    c3y = by + sa * (length * 0.74) - ny * (width * 0.34)
    c4x = bx + ca * (length * 0.36) - nx * (width * 0.58)
    c4y = by + sa * (length * 0.36) - ny * (width * 0.58)

    return (
        f"M {_f(bx)} {_f(by)} "
        f"C {_f(c1x)} {_f(c1y)}, {_f(c2x)} {_f(c2y)}, {_f(tx)} {_f(ty)} "
        f"C {_f(c3x)} {_f(c3y)}, {_f(c4x)} {_f(c4y)}, {_f(bx)} {_f(by)} Z"
    )


def _slash_trajectory(
    view: str,
    w: float,
    h: float,
    phase: float,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float], float, float]:
    """Return cubic Bezier control points (p0, p1, p2, p3) and active (u_start, u_end) for view & phase.

    When `face_safe=True`, slashes originate cleanly from the weapon-tip / forward strike
    corridor (`side`, `3/4`) or sweep in a heroic lower-flank framing crescent (`front`),
    keeping the deity's face, crown, and upper chest completely unobstructed.
    """
    # Phase sweep: rapid opening cleave then trailing dissipation
    u_end = _ease_out_cubic(min(1.0, phase * 1.28 + 0.14))
    u_start = max(0.0, _smoothstep(0.45, 1.0, phase) * 0.42)
    if u_end - u_start < 0.22:
        u_end = min(1.0, u_start + 0.22)

    if face_safe and clearance > 0.0:
        c_delta = (clearance - DEFAULT_FACE_CLEARANCE_RATIO)
        if view == "front":
            # Dramatic lower-foreground to outer-flank crescent cleave below chest/face
            y_dip = max(0.76, min(0.92, 0.87 + c_delta * 0.16))
            p0 = (w * 0.07, h * 0.54)
            p1 = (w * 0.26, h * y_dip)
            p2 = (w * 0.74, h * y_dip)
            p3 = (w * 0.93, h * 0.40)
        elif view == "3/4":
            # Forward weapon-tip launch corridor in front of the 3/4 deity
            x0 = max(0.40, min(0.54, 0.44 + c_delta * 0.20))
            p0 = (w * x0, h * 0.42)
            p1 = (w * (x0 + 0.18), h * 0.14)
            p2 = (w * 0.85, h * 0.34)
            p3 = (w * 0.94, h * 0.78)
        else:  # "side"
            # Forward weapon-tip launch corridor in front of the side-view deity
            x0 = max(0.35, min(0.50, 0.38 + c_delta * 0.20))
            p0 = (w * x0, h * 0.50)
            p1 = (w * (x0 + 0.17), h * 0.16)
            p2 = (w * 0.79, h * 0.20)
            p3 = (w * 0.94, h * 0.68)
        return p0, p1, p2, p3, u_start, u_end

    # Legacy full-frame unmasked trajectories when face_safe=False
    if view == "front":
        p0 = (w * 0.12, h * 0.74)
        p1 = (w * 0.22, h * 0.14)
        p2 = (w * 0.78, h * 0.16)
        p3 = (w * 0.88, h * 0.74)
    elif view == "3/4":
        p0 = (w * 0.12, h * 0.24)
        p1 = (w * 0.44, h * 0.14)
        p2 = (w * 0.82, h * 0.40)
        p3 = (w * 0.92, h * 0.80)
    else:  # "side"
        p0 = (w * 0.10, h * 0.78)
        p1 = (w * 0.34, h * 0.20)
        p2 = (w * 0.70, h * 0.24)
        p3 = (w * 0.93, h * 0.64)
    return p0, p1, p2, p3, u_start, u_end


def _crayon_grain_fragment(w: float, h: float, uid: str, phase: float = 0.5, strength: float = 0.24) -> str:
    """Subtle handmade warm rag-paper fibers & warm-sepia corner vignette on 12 Hz on-twos boil."""
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{uid}_vig" cx="50%" cy="48%" r="68%">'
        f'<stop offset="58%" stop-color="{PALETTE["parchment"]}" stop-opacity="0"/>'
        f'<stop offset="88%" stop-color="{PALETTE["ink_umber"]}" stop-opacity="{_f(strength * 0.42)}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["ink_sepia"]}" stop-opacity="{_f(strength * 0.78)}"/>'
        f'</radialGradient>'
        f'</defs>',
        f'<rect x="0" y="0" width="{_f(w)}" height="{_f(h)}" fill="url(#{uid}_vig)" pointer-events="none"/>',
    ]
    fiber_els: List[str] = []
    for i in range(28):
        fx = (0.04 + 0.92 * ((i * 37 + boil_step * 7) % 100) / 100.0) * w
        fy = (0.04 + 0.92 * ((i * 53 + boil_step * 11) % 100) / 100.0) * h
        ang = _hash_noise(i, 41 + boil_step) * math.pi
        flen = (12.0 + 18.0 * abs(_hash_noise(i, 73))) * (w / 1280.0)
        x2 = fx + math.cos(ang) * flen
        y2 = fy + math.sin(ang) * flen
        mx = 0.5 * (fx + x2) - math.sin(ang) * 3.5
        my = 0.5 * (fy + y2) + math.cos(ang) * 3.5
        col = PALETTE["fiber_ochre"] if i % 3 != 0 else PALETTE["ink_umber"]
        op = 0.14 if i % 3 != 0 else 0.09
        fiber_els.append(
            f'<path d="M {_f(fx)} {_f(fy)} Q {_f(mx)} {_f(my)} {_f(x2)} {_f(y2)}" '
            f'fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
    parts.append(f'<g id="{uid}_paper_fibers">' + "".join(fiber_els) + "</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 1. Elemental Brushwork Slashes (Ufotable / Demon Slayer Sumi-e & Ukiyo-e)
# ---------------------------------------------------------------------------

def _build_agni_fire_slash(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    zone = _deity_face_zone(view, w, h, is_domain=False, clearance=clearance if face_safe else 0.0)
    p0, p1, p2, p3, u0, u1 = _slash_trajectory(view, w, h, phase, face_safe=face_safe, clearance=clearance)
    pts = _sample_cubic_chain(p0, p1, p2, p3, steps=44, u_start=u0, u_end=u1)
    norms = _compute_normals(pts)
    n = len(pts)
    sc = min(w / 1280.0, h / 720.0)
    persp_boost = 1.18 if view == "3/4" else (0.96 if (view == "front" and face_safe) else 1.04)

    hw_ink: List[float] = []
    hw_outer: List[float] = []
    hw_ochre: List[float] = []
    hw_mid: List[float] = []
    hw_core: List[float] = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        # Asymmetric sakuga whip envelope: razor launch, swelling belly, sharp tapered flick
        env = (math.sin(math.pi * (t ** 0.72)) ** 0.92) * (0.38 + 0.76 * _smoothstep(0.0, 0.35, t))
        fore = (0.66 + 0.64 * t) if view == "3/4" else (0.82 + 0.36 * math.sin(math.pi * (t ** 0.85)))
        base = (50.0 * sc * persp_boost) * env * fore
        hw_ink.append(base * 1.14 + 2.2 * sc)
        hw_outer.append(base * 1.00)
        hw_ochre.append(base * 0.78)
        hw_mid.append(base * 0.56)
        hw_core.append(base * 0.24)

    # Sweeping velocity-bent organic flame-tongue licks (varied lean & calligraphic curl)
    tongues: List[str] = []
    crest_bias = 1.0 if (face_safe and view == "front") else -1.0
    for idx in range(5, n - 4, 3):
        t = idx / float(max(1, n - 1))
        px, py = pts[idx]
        nx, ny = norms[idx]
        tx = pts[min(n - 1, idx + 1)][0] - pts[max(0, idx - 1)][0]
        ty = pts[min(n - 1, idx + 1)][1] - pts[max(0, idx - 1)][1]
        tlen = max(1e-5, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen
        side_sign = crest_bias if (idx % 2 == 0) else (crest_bias * 0.82)
        variation = 0.72 + 0.56 * abs(_hash_noise(idx + boil_step * 2, 19))
        tongue_len = (34.0 + 48.0 * math.sin(math.pi * t)) * variation * sc
        bx = px + nx * hw_outer[idx] * 0.58 * side_sign
        by = py + ny * hw_outer[idx] * 0.58 * side_sign
        # Sweep back strongly along -tangent for high-speed flame drag
        tipx, tipy = _push_outside_face_zone(
            bx + (nx * side_sign * 0.58 - tx * 0.88) * tongue_len,
            by + (ny * side_sign * 0.58 - ty * 0.88) * tongue_len,
            zone,
            w,
            h,
            pad=1.04,
        )
        tipx, tipy = _clamp_xy(tipx, tipy, w, h, margin=20.0)
        c1x, c1y = _clamp_xy(
            bx + (nx * side_sign * 0.92 + tx * 0.14) * tongue_len * 0.55,
            by + (ny * side_sign * 0.92 + ty * 0.14) * tongue_len * 0.55,
            w,
            h,
            margin=20.0,
        )
        c2x, c2y = _clamp_xy(
            bx + (nx * side_sign * 0.22 - tx * 0.94) * tongue_len * 0.58,
            by + (ny * side_sign * 0.22 - ty * 0.94) * tongue_len * 0.58,
            w,
            h,
            margin=20.0,
        )
        b2x = bx - tx * (22.0 * sc)
        b2y = by - ty * (22.0 * sc)
        tongues.append(
            f'<path d="M {_f(bx)} {_f(by)} Q {_f(c1x)} {_f(c1y)} {_f(tipx)} {_f(tipy)} '
            f'Q {_f(c2x)} {_f(c2y)} {_f(b2x)} {_f(b2y)} Z" '
            f'fill="url(#{uid}_agni_mid)" stroke="{PALETTE["ink_sepia"]}" stroke-width="{_f(1.5 * sc)}" '
            f'stroke-linejoin="round" opacity="0.92"/>'
        )
        itipx = bx + (tipx - bx) * 0.64
        itipy = by + (tipy - by) * 0.64
        tongues.append(
            f'<path d="M {_f(bx)} {_f(by)} Q {_f(0.5 * (bx + c1x))} {_f(0.5 * (by + c1y))} {_f(itipx)} {_f(itipy)} '
            f'Q {_f(0.5 * (bx + c2x))} {_f(0.5 * (by + c2y))} {_f(bx - tx * 10.0 * sc)} {_f(by - ty * 10.0 * sc)} Z" '
            f'fill="{PALETTE["agni_gold"]}" opacity="0.88"/>'
        )

    # Dry-brush bristle splits & warm-ochre/vermilion highlight streaks riding the slash
    bristles: List[str] = []
    for b_idx, (off_mul, col, op) in enumerate([
        (1.18, PALETTE["ink_sepia"], 0.86),
        (-1.12, PALETTE["agni_crimson"], 0.80),
        (0.76, PALETTE["agni_gold"], 0.86),
        (-0.74, PALETTE["agni_amber"], 0.82),
        (0.32, PALETTE["warm_cream"], 0.74),
    ]):
        sub_pts = pts[3 + b_idx * 2 : n - 1]
        if len(sub_pts) >= 4:
            sub_hw = [
                max(0.45 * sc, hw_core[min(n - 1, 3 + b_idx * 2 + k)] * (0.38 if b_idx < 2 else 0.28))
                for k in range(len(sub_pts))
            ]
            d_b = _brush_ribbon_path(
                sub_pts,
                sub_hw,
                tooth_amp=2.8 * sc,
                tooth_seed=31 + b_idx * 13 + boil_step * 5,
                offset_normal=off_mul * 22.0 * sc,
            )
            bristles.append(f'<path d="{d_b}" fill="{col}" opacity="{op:.2f}"/>')

    # Centrifugal organic ink-splatter teardrops + warm ember sparks
    splatter = _organic_ink_splatter_droplets(
        pts, norms, hw_outer, zone, w, h, sc, boil_step, seed=41,
        primary_col=PALETTE["agni_vermilion"], highlight_col=PALETTE["agni_gold"],
        ink_col=PALETTE["ink_sepia"], count=24, crest_bias=crest_bias,
    )

    embers: List[str] = []
    for k in range(18):
        idx = int(((k * 13 + boil_step * 2) % max(1, n - 4)) + 2)
        px, py = pts[idx]
        nx, ny = norms[idx]
        spread = (26.0 + 62.0 * abs(_hash_noise(k, 51))) * sc * (crest_bias if k % 3 != 0 else -crest_bias)
        drift_x = math.cos(phase * 4.0 + k) * 12.0 * sc
        drift_y = -abs(math.sin(phase * 3.0 + k * 0.7)) * 16.0 * sc
        ex, ey = _push_outside_face_zone(px + nx * spread + drift_x, py + ny * spread + drift_y, zone, w, h, pad=1.08)
        ex, ey = _clamp_xy(ex, ey, w, h, margin=20.0)
        er = (2.2 + 4.2 * abs(_hash_noise(k + boil_step, 89))) * sc
        if k % 3 == 0:
            embers.append(
                f'<path d="{_star_spark_path(ex, ey, er * 2.2, er * 0.58, 4, k * 23.0 + phase * 60.0)}" '
                f'fill="{PALETTE["warm_cream"]}" stroke="{PALETTE["agni_amber"]}" stroke-width="{_f(1.1 * sc)}"/>'
            )
        else:
            col = PALETTE["agni_saffron"] if k % 2 == 0 else PALETTE["agni_flame"]
            embers.append(
                f'<ellipse cx="{_f(ex)}" cy="{_f(ey)}" rx="{_f(er * 1.45)}" ry="{_f(er * 0.65)}" '
                f'transform="rotate({_f(k * 31.0)} {_f(ex)} {_f(ey)})" '
                f'fill="{col}" stroke="{PALETTE["ink_sepia"]}" stroke-width="{_f(0.85 * sc)}" opacity="0.90"/>'
            )

    cx_glow = pts[n // 2][0]
    cy_glow = pts[n // 2][1]
    d_ink = _brush_ribbon_path(pts, hw_ink, tooth_amp=6.8 * sc, tooth_seed=17 + boil_step * 3, offset_normal=4.0 * sc)
    d_outer = _brush_ribbon_path(pts, hw_outer, tooth_amp=5.4 * sc, tooth_seed=23 + boil_step * 5)
    d_ochre = _brush_ribbon_path(pts, hw_ochre, tooth_amp=4.0 * sc, tooth_seed=27 + boil_step * 6, offset_normal=-2.2 * sc)
    d_mid = _brush_ribbon_path(pts, hw_mid, tooth_amp=3.2 * sc, tooth_seed=29 + boil_step * 7, offset_normal=-4.2 * sc)
    d_core = _brush_ribbon_path(pts, hw_core, tooth_amp=1.8 * sc, tooth_seed=37 + boil_step * 11, offset_normal=-6.8 * sc)
    callig_outer = _calligraphic_taper_ink_ribbon(pts, hw_outer, sc, 71, boil_step, PALETTE["ink_sepia"], side_sign=1.0, opacity=0.92)
    callig_inner = _calligraphic_taper_ink_ribbon(pts, hw_outer, sc, 79, boil_step, PALETTE["ink_umber"], side_sign=-1.0, opacity=0.76)

    return (
        f'<g id="{uid}_agni_slash">'
        f'<defs>'
        f'<radialGradient id="{uid}_agni_wash" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_amber"]}" stop-opacity="0.28"/>'
        f'<stop offset="55%" stop-color="{PALETTE["agni_vermilion"]}" stop-opacity="0.12"/>'
        f'<stop offset="100%" stop-color="{PALETTE["agni_deep"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_agni_outer" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_crimson"]}"/>'
        f'<stop offset="46%" stop-color="{PALETTE["agni_vermilion"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["agni_ember"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_agni_ochre" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_terracotta"]}"/>'
        f'<stop offset="50%" stop-color="{PALETTE["agni_amber"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["temple_gold"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_agni_mid" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_ember"]}"/>'
        f'<stop offset="55%" stop-color="{PALETTE["agni_flame"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["agni_gold"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_agni_core" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_amber"]}"/>'
        f'<stop offset="52%" stop-color="{PALETTE["agni_saffron"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["warm_cream"]}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<ellipse cx="{_f(cx_glow)}" cy="{_f(cy_glow)}" rx="{_f(w * 0.36)}" ry="{_f(h * 0.28)}" fill="url(#{uid}_agni_wash)"/>'
        f'<path d="{d_ink}" fill="{PALETTE["ink_sepia"]}" opacity="0.72"/>'
        + "".join(tongues)
        + f'<path d="{d_outer}" fill="url(#{uid}_agni_outer)"/>'
        f'<path d="{d_ochre}" fill="url(#{uid}_agni_ochre)" opacity="0.86"/>'
        f'<path d="{d_mid}" fill="url(#{uid}_agni_mid)" opacity="0.94"/>'
        f'<path d="{d_core}" fill="url(#{uid}_agni_core)"/>'
        + callig_outer
        + callig_inner
        + "".join(bristles)
        + splatter
        + "".join(embers)
        + "</g>"
    )


def _build_varuna_ukiyoe_wave_slash(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Hokusai / Demon Slayer ukiyo-e wave slash in warm indigo-slate (#385572), sage-jade (#4a7a64), warm ochre-gold highlights, and parchment foam (#faf2dc)."""
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    zone = _deity_face_zone(view, w, h, is_domain=False, clearance=clearance if face_safe else 0.0)
    p0, p1, p2, p3, u0, u1 = _slash_trajectory(view, w, h, phase, face_safe=face_safe, clearance=clearance)
    pts = _sample_cubic_chain(p0, p1, p2, p3, steps=44, u_start=u0, u_end=u1)
    norms = _compute_normals(pts)
    n = len(pts)
    sc = min(w / 1280.0, h / 720.0)
    persp = 1.16 if view == "3/4" else (0.94 if (view == "front" and face_safe) else 1.04)

    hw_wave: List[float] = []
    hw_jade: List[float] = []
    hw_gold: List[float] = []
    hw_foam: List[float] = []
    for i in range(n):
        t = i / float(max(1, n - 1))
        env = (math.sin(math.pi * (t ** 0.70)) ** 0.90) * (0.40 + 0.72 * _smoothstep(0.0, 0.30, t))
        swell = 1.0 + 0.22 * math.sin(t * math.pi * 3.0 - phase * 4.0)
        fore = (0.70 + 0.58 * t) if view == "3/4" else 1.0
        base = (52.0 * sc * persp) * env * swell * fore
        hw_wave.append(base)
        hw_jade.append(base * 0.64)
        hw_gold.append(base * 0.34)
        hw_foam.append(base * 0.24)

    # Woodblock parallel ripple striations inside the wave body (tapered ribbon feel)
    striations: List[str] = []
    for off_frac, col, sw, op in [
        (-0.54, PALETTE["varuna_deep"], 2.4, 0.76),
        (-0.24, PALETTE["ivory_foam"], 1.9, 0.70),
        (0.06, PALETTE["varuna_jade_soft"], 2.2, 0.80),
        (0.32, PALETTE["agni_saffron"], 1.5, 0.62),
        (0.56, PALETTE["ink_indigo"], 2.0, 0.74),
    ]:
        s_pts = [
            (pts[i][0] + norms[i][0] * hw_wave[i] * off_frac, pts[i][1] + norms[i][1] * hw_wave[i] * off_frac)
            for i in range(2, n - 2)
        ]
        striations.append(
            f'<path d="{_polyline_path(s_pts)}" fill="none" stroke="{col}" '
            f'stroke-width="{_f(sw * sc)}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )

    # Hokusai-style clawed curling parchment foam crests along the leading edge (varied organic lean)
    claws: List[str] = []
    crest_dir = 1.0 if (face_safe and view == "front") else -1.0
    for idx in range(5, n - 3, 5):
        t = idx / float(max(1, n - 1))
        px, py = pts[idx]
        nx, ny = norms[idx]
        tx = pts[min(n - 1, idx + 1)][0] - pts[max(0, idx - 1)][0]
        ty = pts[min(n - 1, idx + 1)][1] - pts[max(0, idx - 1)][1]
        tlen = max(1e-5, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen

        crest_h = (32.0 + 36.0 * math.sin(math.pi * t) + 8.0 * _hash_noise(idx + boil_step, 59)) * sc * persp
        base_x = px + crest_dir * nx * hw_wave[idx] * 0.68
        base_y = py + crest_dir * ny * hw_wave[idx] * 0.68
        for f_i in range(3):
            f_scale = 1.05 - f_i * 0.24
            ang_shift = (f_i - 1) * 0.36
            fx0 = base_x + tx * (f_i - 1) * 14.0 * sc
            fy0 = base_y + ty * (f_i - 1) * 14.0 * sc
            tipx, tipy = _push_outside_face_zone(
                fx0 + (crest_dir * nx * (0.82 + ang_shift * 0.18) + tx * (0.68 - ang_shift * 0.28)) * crest_h * f_scale,
                fy0 + (crest_dir * ny * (0.82 + ang_shift * 0.18) + ty * (0.68 - ang_shift * 0.28)) * crest_h * f_scale,
                zone,
                w,
                h,
                pad=1.04,
            )
            tipx, tipy = _clamp_xy(tipx, tipy, w, h, margin=20.0)
            ctrl1x, ctrl1y = _clamp_xy(
                fx0 + (crest_dir * nx * 1.08 - tx * 0.12) * crest_h * 0.64 * f_scale,
                fy0 + (crest_dir * ny * 1.08 - ty * 0.12) * crest_h * 0.64 * f_scale,
                w,
                h,
                margin=20.0,
            )
            ctrl2x, ctrl2y = _clamp_xy(
                fx0 + (crest_dir * nx * 0.32 + tx * 0.78) * crest_h * 0.56 * f_scale,
                fy0 + (crest_dir * ny * 0.32 + ty * 0.78) * crest_h * 0.56 * f_scale,
                w,
                h,
                margin=20.0,
            )
            fx1 = fx0 + tx * 11.5 * sc
            fy1 = fy0 + ty * 11.5 * sc
            claws.append(
                f'<path d="M {_f(fx0)} {_f(fy0)} Q {_f(ctrl1x)} {_f(ctrl1y)} {_f(tipx)} {_f(tipy)} '
                f'Q {_f(ctrl2x)} {_f(ctrl2y)} {_f(fx1)} {_f(fy1)} Z" '
                f'fill="{PALETTE["ivory_foam"]}" stroke="{PALETTE["ink_indigo"]}" '
                f'stroke-width="{_f(1.6 * sc)}" stroke-linejoin="round"/>'
            )

    # Traditional ukiyo-e spiral eddy curls (tapered ribbon curls)
    eddies: List[str] = []
    for e_idx in (int(n * 0.24), int(n * 0.54), int(n * 0.80)):
        px, py = pts[e_idx]
        nx, ny = norms[e_idx]
        ex, ey = _push_outside_face_zone(
            px - crest_dir * nx * (hw_wave[e_idx] * 0.42),
            py - crest_dir * ny * (hw_wave[e_idx] * 0.42),
            zone,
            w,
            h,
            pad=1.06,
        )
        sp_pts: List[Tuple[float, float]] = []
        sp_hw: List[float] = []
        for s in range(18):
            u = s / 17.0
            ang = s * 0.48 + phase * 3.0
            rad = (3.6 + s * 1.42) * sc
            sx, sy = _clamp_xy(ex + math.cos(ang) * rad, ey + math.sin(ang) * rad, w, h, margin=20.0)
            sp_pts.append((sx, sy))
            sp_hw.append(max(0.4 * sc, 2.4 * sc * math.sin(math.pi * u)))
        eddies.append(
            f'<path d="{_brush_ribbon_path(sp_pts, sp_hw, tooth_amp=0.6 * sc, tooth_seed=91 + e_idx)}" '
            f'fill="{PALETTE["ivory_foam"]}" stroke="{PALETTE["ink_indigo"]}" stroke-width="{_f(0.9 * sc)}" opacity="0.92"/>'
        )

    # Organic ink-splatter & foam spray droplets
    splatter = _organic_ink_splatter_droplets(
        pts, norms, hw_wave, zone, w, h, sc, boil_step, seed=67,
        primary_col=PALETTE["varuna_jade_soft"], highlight_col=PALETTE["ivory_foam"],
        ink_col=PALETTE["ink_indigo"], count=26, crest_bias=crest_dir,
    )

    cx_glow = pts[n // 2][0]
    cy_glow = pts[n // 2][1]
    d_wave = _brush_ribbon_path(pts, hw_wave, tooth_amp=4.8 * sc, tooth_seed=43 + boil_step * 3)
    d_jade = _brush_ribbon_path(pts, hw_jade, tooth_amp=3.4 * sc, tooth_seed=47 + boil_step * 5, offset_normal=8.5 * sc)
    d_gold = _brush_ribbon_path(pts, hw_gold, tooth_amp=2.2 * sc, tooth_seed=51 + boil_step * 6, offset_normal=-6.0 * sc)
    d_foam = _brush_ribbon_path(pts, hw_foam, tooth_amp=2.8 * sc, tooth_seed=53 + boil_step * 7, offset_normal=-15.5 * sc)
    callig_outer = _calligraphic_taper_ink_ribbon(pts, hw_wave, sc, 83, boil_step, PALETTE["ink_sepia"], side_sign=1.0, opacity=0.88)
    callig_inner = _calligraphic_taper_ink_ribbon(pts, hw_wave, sc, 89, boil_step, PALETTE["ink_indigo"], side_sign=-1.0, opacity=0.86)

    return (
        f'<g id="{uid}_varuna_slash">'
        f'<defs>'
        f'<radialGradient id="{uid}_varuna_wash" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{PALETTE["varuna_sage_jade"]}" stop-opacity="0.24"/>'
        f'<stop offset="60%" stop-color="{PALETTE["varuna_indigo_slate"]}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{PALETTE["varuna_deep"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_varuna_body" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["varuna_deep"]}"/>'
        f'<stop offset="52%" stop-color="{PALETTE["varuna_indigo_slate"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["varuna_slate_mid"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_varuna_jade" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{PALETTE["varuna_sage_jade"]}"/>'
        f'<stop offset="60%" stop-color="{PALETTE["varuna_jade_mid"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["varuna_jade_soft"]}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<ellipse cx="{_f(cx_glow)}" cy="{_f(cy_glow)}" rx="{_f(w * 0.36)}" ry="{_f(h * 0.28)}" fill="url(#{uid}_varuna_wash)"/>'
        f'<path d="{d_wave}" fill="url(#{uid}_varuna_body)"/>'
        f'<path d="{d_jade}" fill="url(#{uid}_varuna_jade)" opacity="0.90"/>'
        f'<path d="{d_gold}" fill="{PALETTE["agni_saffron"]}" opacity="0.28"/>'
        + "".join(striations)
        + f'<path d="{d_foam}" fill="{PALETTE["ivory_foam"]}" opacity="0.95"/>'
        + callig_outer
        + callig_inner
        + "".join(claws)
        + "".join(eddies)
        + splatter
        + "</g>"
    )


def _build_indra_vajra_thunder_clap(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Jagged warm-amber, vermilion-ochre & golden-ivory forked lightning brushwork ribbons with dry-brush ink edges and splatter."""
    sc = min(w / 1280.0, h / 720.0)
    _, boil = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    zone = _deity_face_zone(view, w, h, is_domain=False, clearance=clearance if face_safe else 0.0)
    c_delta = clearance - DEFAULT_FACE_CLEARANCE_RATIO

    spines_spec: List[Tuple[List[Tuple[float, float]], float]] = []
    if face_safe and clearance > 0.0:
        if view == "front":
            flank_in = max(0.24, min(0.34, 0.30 - c_delta * 0.14))
            spines_spec.append(([
                (0.06, 0.24), (0.16, 0.36), (0.24, 0.26), (flank_in, 0.50), (0.22, 0.72), (0.10, 0.84),
            ], 0.92))
            spines_spec.append(([
                (0.94, 0.24), (0.84, 0.36), (0.76, 0.26), (1.0 - flank_in, 0.50), (0.78, 0.72), (0.90, 0.84),
            ], 0.92))
            spines_spec.append(([
                (0.22, 0.14), (0.34, 0.07), (0.50, 0.09), (0.66, 0.07), (0.78, 0.14),
            ], 0.62))
        elif view == "3/4":
            x0 = max(0.41, min(0.54, 0.44 + c_delta * 0.18))
            spines_spec.append(([
                (x0, 0.38), (x0 + 0.12, 0.22), (x0 + 0.22, 0.40), (0.78, 0.26), (0.86, 0.54), (0.94, 0.78),
            ], 1.0))
        else:
            x0 = max(0.36, min(0.50, 0.39 + c_delta * 0.18))
            spines_spec.append(([
                (x0, 0.48), (x0 + 0.12, 0.30), (x0 + 0.24, 0.48), (0.76, 0.24), (0.86, 0.42), (0.94, 0.34),
            ], 1.0))
    else:
        if view == "front":
            spines_spec.append(([
                (0.14, 0.22), (0.28, 0.34), (0.36, 0.24), (0.50, 0.44),
                (0.64, 0.26), (0.74, 0.42), (0.86, 0.68),
            ], 1.0))
        elif view == "3/4":
            spines_spec.append(([
                (0.10, 0.16), (0.26, 0.28), (0.34, 0.20), (0.52, 0.40),
                (0.60, 0.34), (0.78, 0.58), (0.90, 0.78),
            ], 1.0))
        else:
            spines_spec.append(([
                (0.08, 0.52), (0.22, 0.34), (0.34, 0.48), (0.50, 0.26),
                (0.64, 0.44), (0.78, 0.30), (0.92, 0.46),
            ], 1.0))

    def _jagged_ribbon(rpts: Sequence[Tuple[float, float]], rhw: Sequence[float], off_x: float = 0.0, off_y: float = 0.0) -> str:
        norms = _compute_normals(rpts)
        left = [(rpts[i][0] + off_x + norms[i][0] * rhw[i], rpts[i][1] + off_y + norms[i][1] * rhw[i]) for i in range(len(rpts))]
        right = [(rpts[i][0] + off_x - norms[i][0] * rhw[i], rpts[i][1] + off_y - norms[i][1] * rhw[i]) for i in range(len(rpts))]
        cmds = [f"M {_f(left[0][0])} {_f(left[0][1])}"]
        for p in left[1:]:
            cmds.append(f"L {_f(p[0])} {_f(p[1])}")
        for p in reversed(right):
            cmds.append(f"L {_f(p[0])} {_f(p[1])}")
        cmds.append("Z")
        return " ".join(cmds)

    bolt_layers: List[str] = []
    branches: List[str] = []
    nodes: List[str] = []
    scratches: List[str] = []
    all_active_pts: List[Tuple[float, float]] = []

    for sp_idx, (spine_base, width_scale) in enumerate(spines_spec):
        pts_full: List[Tuple[float, float]] = []
        for i, (rx, ry) in enumerate(spine_base):
            jx = _hash_noise(i * 5 + boil + sp_idx * 19, 101) * 11.0 * sc
            jy = _hash_noise(i * 5 + boil + sp_idx * 19, 107) * 14.0 * sc
            px, py = _clamp_xy(rx * w + jx, ry * h + jy, w, h, margin=24.0)
            pts_full.append((px, py))

        pts: List[Tuple[float, float]] = []
        for i in range(len(pts_full) - 1):
            a = pts_full[i]
            b = pts_full[i + 1]
            pts.append(a)
            mid_x = 0.5 * (a[0] + b[0]) + _hash_noise(i * 7 + boil + sp_idx * 13, 113) * 18.0 * sc
            mid_y = 0.5 * (a[1] + b[1]) + _hash_noise(i * 7 + boil + sp_idx * 13, 127) * 18.0 * sc
            mx, my = _clamp_xy(mid_x, mid_y, w, h, margin=24.0)
            if face_safe and clearance > 0.0 and not (view == "front" and sp_idx == 2):
                mx, my = _push_outside_face_zone(mx, my, zone, w, h, pad=1.04)
            pts.append((mx, my))
        pts.append(pts_full[-1])

        n_tot = len(pts)
        end_idx = max(4, min(n_tot, int(round(n_tot * _ease_out_cubic(min(1.0, phase * 1.35 + 0.22))))))
        active_pts = pts[:end_idx]
        m = len(active_pts)
        all_active_pts.extend(active_pts)

        # Tapered energy profile with warm vermilion-ochre plasma sheath + dry-brush ink rim
        hw_sheath = [(3.4 + 34.0 * width_scale * (math.sin(math.pi * (i / float(max(1, m - 1)))) ** 0.72)) * sc for i in range(m)]
        hw_sepia = [(2.0 + 27.0 * width_scale * (math.sin(math.pi * (i / float(max(1, m - 1)))) ** 0.72)) * sc for i in range(m)]
        hw_amber = [(1.5 + 21.0 * width_scale * (math.sin(math.pi * (i / float(max(1, m - 1)))) ** 0.72)) * sc for i in range(m)]
        hw_core = [(0.8 + 10.5 * width_scale * (math.sin(math.pi * (i / float(max(1, m - 1)))) ** 0.72)) * sc for i in range(m)]

        d_sheath = _jagged_ribbon(active_pts, hw_sheath, 0.0, 0.0)
        d_sepia = _jagged_ribbon(active_pts, hw_sepia, 4.8 * sc, 5.8 * sc)
        d_amber = _jagged_ribbon(active_pts, hw_amber)
        d_core = _jagged_ribbon(active_pts, hw_core)
        bolt_layers.append(
            f'<path d="{d_sheath}" fill="{PALETTE["agni_ember"]}" opacity="0.28"/>'
            f'<path d="{d_sepia}" fill="{PALETTE["indra_sepia"]}" opacity="0.80"/>'
            f'<path d="{d_amber}" fill="url(#{uid}_indra_bolt)" stroke="{PALETTE["indra_sepia"]}" stroke-width="{_f(2.0 * sc)}" stroke-linejoin="round"/>'
            f'<path d="{d_core}" fill="{PALETTE["indra_ivory"]}" opacity="0.97"/>'
        )
        # Calligraphic dry-brush ink whip accent along the bolt spine
        bolt_layers.append(
            _calligraphic_taper_ink_ribbon(active_pts, hw_amber, sc, 137 + sp_idx * 17, boil, PALETTE["indra_sepia"], side_sign=1.0, opacity=0.82)
        )

        # Multi-forked tapering secondary lightning branches + hairline sub-twigs
        for idx in range(1, m - 1):
            vx, vy = active_pts[idx]
            if face_safe and view == "front" and sp_idx == 2:
                ang = math.radians(-90.0 + (vx - w * 0.5) / max(1.0, w) * 90.0 + _hash_noise(idx + boil, 131) * 18.0)
            else:
                out_dir = -1.0 if (face_safe and view == "front" and sp_idx == 0) else 1.0
                sign = 1.0 if idx % 2 == 1 else -1.0
                ang = math.radians((-58.0 * sign if out_dir > 0 else 180.0 + 58.0 * sign) + _hash_noise(idx + boil, 131) * 26.0)
            b1x, b1y = _push_outside_face_zone(
                vx + math.cos(ang) * 78.0 * sc * width_scale,
                vy + math.sin(ang) * 78.0 * sc * width_scale,
                zone, w, h, pad=1.06,
            )
            b1x, b1y = _clamp_xy(b1x, b1y, w, h, margin=22.0)
            ang2 = ang + math.radians(34.0 * (1.0 if idx % 2 == 0 else -1.0))
            b2x, b2y = _push_outside_face_zone(
                b1x + math.cos(ang2) * 66.0 * sc * width_scale,
                b1y + math.sin(ang2) * 66.0 * sc * width_scale,
                zone, w, h, pad=1.08,
            )
            b2x, b2y = _clamp_xy(b2x, b2y, w, h, margin=22.0)
            b_pts = [(vx, vy), (b1x, b1y), (b2x, b2y)]
            b_hw = [7.8 * sc * width_scale, 3.6 * sc * width_scale, 0.55 * sc]
            branches.append(
                f'<path d="{_jagged_ribbon(b_pts, [x * 1.45 for x in b_hw], 2.4 * sc, 3.0 * sc)}" fill="{PALETTE["indra_sepia"]}" opacity="0.68"/>'
                f'<path d="{_jagged_ribbon(b_pts, b_hw)}" fill="{PALETTE["indra_gold"]}" stroke="{PALETTE["indra_sepia"]}" stroke-width="{_f(1.2 * sc)}"/>'
                f'<path d="M {_f(vx)} {_f(vy)} L {_f(b1x)} {_f(b1y)} L {_f(b2x)} {_f(b2y)}" fill="none" stroke="{PALETTE["indra_ivory"]}" stroke-width="{_f(1.6 * sc)}" stroke-linecap="round"/>'
            )
            # Sub-twig crackle fork
            ang3 = ang - math.radians(38.0 * (1.0 if idx % 2 == 0 else -1.0))
            b3x, b3y = _clamp_xy(b1x + math.cos(ang3) * 42.0 * sc, b1y + math.sin(ang3) * 42.0 * sc, w, h, margin=22.0)
            b3x, b3y = _push_outside_face_zone(b3x, b3y, zone, w, h, pad=1.08)
            branches.append(
                f'<path d="M {_f(b1x)} {_f(b1y)} L {_f(b3x)} {_f(b3y)}" fill="none" stroke="{PALETTE["agni_amber"]}" stroke-width="{_f(2.2 * sc)}" stroke-linecap="round" opacity="0.82"/>'
                f'<path d="M {_f(b1x)} {_f(b1y)} L {_f(b3x)} {_f(b3y)}" fill="none" stroke="{PALETTE["indra_ivory"]}" stroke-width="{_f(1.0 * sc)}" stroke-linecap="round"/>'
            )

        # Crackle star nodes at major vertices
        for idx in range(1, m, 2):
            vx, vy = active_pts[idx]
            nr = (14.5 + 11.5 * abs(_hash_noise(idx + boil + sp_idx * 7, 149))) * sc * width_scale
            nodes.append(
                f'<circle cx="{_f(vx)}" cy="{_f(vy)}" r="{_f(nr * 1.45)}" fill="url(#{uid}_indra_node)"/>'
                f'<path d="{_star_spark_path(vx, vy, nr * 1.32, nr * 0.30, 6, idx * 17.0 + phase * 50.0)}" '
                f'fill="{PALETTE["indra_ivory"]}" stroke="{PALETTE["agni_vermilion"]}" stroke-width="{_f(1.3 * sc)}"/>'
            )

    # Organic ink-splatter crackle droplets & warm-sepia kinetic dry-brush speed-scratches
    n_all = max(1, len(all_active_pts))
    for k in range(26):
        vx, vy = all_active_pts[k % n_all]
        ox = _hash_noise(k + boil, 163) * 84.0 * sc
        oy = _hash_noise(k + boil, 173) * 72.0 * sc
        sx, sy = _push_outside_face_zone(vx + ox, vy + oy, zone, w, h, pad=1.08)
        sx, sy = _clamp_xy(sx, sy, w, h, margin=20.0)
        ang = math.radians((-18.0 if view == "side" else (24.0 if view == "3/4" else -8.0)) + _hash_noise(k, 179) * 24.0)
        slen = (20.0 + 34.0 * abs(_hash_noise(k, 181))) * sc
        ex, ey = _clamp_xy(sx + math.cos(ang) * slen, sy + math.sin(ang) * slen, w, h, margin=20.0)
        ex, ey = _push_outside_face_zone(ex, ey, zone, w, h, pad=1.08)
        if k % 3 == 0:
            # Tapered ink-splatter flick
            scratches.append(
                f'<g transform="translate({_f(sx)},{_f(sy)}) rotate({_f(math.degrees(ang))})">'
                f'<path d="M {_f(-slen * 0.4)} 0 Q 0 {_f(-2.6 * sc)} {_f(slen * 0.45)} 0 Q 0 {_f(2.6 * sc)} {_f(-slen * 0.4)} 0 Z" '
                f'fill="{PALETTE["indra_sepia"]}" opacity="0.80"/>'
                f'</g>'
            )
        else:
            col = PALETTE["agni_ember"] if k % 3 == 1 else PALETTE["indra_ivory"]
            scratches.append(
                f'<line x1="{_f(sx)}" y1="{_f(sy)}" x2="{_f(ex)}" y2="{_f(ey)}" '
                f'stroke="{col}" stroke-width="{_f(1.9 * sc)}" stroke-linecap="round" opacity="0.84"/>'
            )

    cx_m = all_active_pts[n_all // 2][0] if all_active_pts else w * 0.5
    cy_m = all_active_pts[n_all // 2][1] if all_active_pts else h * 0.5

    return (
        f'<g id="{uid}_indra_slash">'
        f'<defs>'
        f'<radialGradient id="{uid}_indra_wash" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{PALETTE["indra_gold"]}" stop-opacity="0.26"/>'
        f'<stop offset="55%" stop-color="{PALETTE["agni_ember"]}" stop-opacity="0.11"/>'
        f'<stop offset="100%" stop-color="{PALETTE["indra_sepia"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}_indra_node" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["indra_ivory"]}" stop-opacity="0.92"/>'
        f'<stop offset="52%" stop-color="{PALETTE["indra_saffron"]}" stop-opacity="0.48"/>'
        f'<stop offset="100%" stop-color="{PALETTE["indra_ochre"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_indra_bolt" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_terracotta"]}"/>'
        f'<stop offset="42%" stop-color="{PALETTE["indra_saffron"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["indra_gold"]}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<ellipse cx="{_f(cx_m)}" cy="{_f(cy_m)}" rx="{_f(w * 0.40)}" ry="{_f(h * 0.28)}" fill="url(#{uid}_indra_wash)"/>'
        + "".join(branches)
        + "".join(bolt_layers)
        + "".join(nodes)
        + "".join(scratches)
        + "</g>"
    )


def _build_vayu_gale_whirl_slash(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Layered spiralling warm-sage, ochre-gold & ivory wind-stream calligraphy arcs with dry-brush edges & fluttering leaf wisps."""
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    zone = _deity_face_zone(view, w, h, is_domain=False, clearance=clearance if face_safe else 0.0)
    p0, p1, p2, p3, u0, u1 = _slash_trajectory(view, w, h, phase, face_safe=face_safe, clearance=clearance)
    pts = _sample_cubic_chain(p0, p1, p2, p3, steps=44, u_start=u0, u_end=u1)
    norms = _compute_normals(pts)
    n = len(pts)
    sc = min(w / 1280.0, h / 720.0)
    front_scale = 0.88 if (face_safe and view == "front") else 1.0

    streams: List[str] = []
    stream_specs = [
        (0.0, 38.0 * front_scale, PALETTE["vayu_leaf"], 0.84),
        (-24.0 * front_scale, 25.0 * front_scale, PALETTE["vayu_sage"], 0.86),
        (20.0 * front_scale, 19.0 * front_scale, PALETTE["vayu_celadon"], 0.90),
        (8.0 * front_scale, 11.0 * front_scale, PALETTE["agni_saffron"], 0.56),
        (-6.0 * front_scale, 12.0 * front_scale, PALETTE["ivory_foam"], 0.94),
    ]
    primary_hw: List[float] = []
    for s_i, (off_base, width_max, fill_col, op) in enumerate(stream_specs):
        s_pts: List[Tuple[float, float]] = []
        s_hw: List[float] = []
        for i in range(n):
            t = i / float(max(1, n - 1))
            wave = math.sin(t * math.pi * 2.4 + s_i * 1.4 - phase * 4.5) * 15.0 * sc * front_scale
            nx, ny = norms[i]
            s_pts.append((pts[i][0] + nx * (off_base * sc + wave), pts[i][1] + ny * (off_base * sc + wave)))
            taper = (math.sin(math.pi * (t ** 0.78)) ** 0.92) * (0.35 + 0.75 * _smoothstep(0.0, 0.25, t))
            s_hw.append(max(0.55 * sc, width_max * sc * taper))
        if s_i == 0:
            primary_hw = s_hw
        d_s = _brush_ribbon_path(s_pts, s_hw, tooth_amp=3.2 * sc, tooth_seed=211 + s_i * 19 + boil_step * 5)
        streams.append(f'<path d="{d_s}" fill="{fill_col}" opacity="{op:.2f}"/>')

    callig_outer = _calligraphic_taper_ink_ribbon(pts, primary_hw, sc, 241, boil_step, PALETTE["ink_sepia"], side_sign=1.0, opacity=0.84)
    callig_inner = _calligraphic_taper_ink_ribbon(pts, primary_hw, sc, 251, boil_step, PALETTE["vayu_forest"], side_sign=-1.0, opacity=0.76)

    # Tapered sumi-e wind-scroll vortex spirals peeling off the slipstream
    scrolls: List[str] = []
    for idx_frac, side in ((0.22, -1.0), (0.45, 1.0), (0.68, -1.0), (0.86, 1.0)):
        idx = min(n - 1, max(1, int(n * idx_frac)))
        px, py = pts[idx]
        nx, ny = norms[idx]
        cx, cy = _push_outside_face_zone(
            px + nx * (44.0 * sc * side),
            py + ny * (44.0 * sc * side),
            zone, w, h, pad=1.08,
        )
        cx, cy = _clamp_xy(cx, cy, w, h, margin=24.0)
        sp: List[Tuple[float, float]] = []
        sp_hw: List[float] = []
        for k in range(22):
            u = k / 21.0
            ang = side * (k * 0.44 + phase * 3.5)
            rad = (4.5 + k * 1.55) * sc
            sx, sy = _clamp_xy(cx + math.cos(ang) * rad, cy + math.sin(ang) * rad, w, h, margin=20.0)
            sp.append((sx, sy))
            sp_hw.append(max(0.45 * sc, 3.2 * sc * math.sin(math.pi * u)))
        d_sp_ink = _brush_ribbon_path(sp, sp_hw, tooth_amp=0.7 * sc, tooth_seed=263 + idx)
        d_sp_hi = _brush_ribbon_path(sp, [v * 0.52 for v in sp_hw], tooth_amp=0.3 * sc, tooth_seed=269 + idx)
        scrolls.append(
            f'<path d="{d_sp_ink}" fill="{PALETTE["ink_umber"]}" opacity="0.78"/>'
            f'<path d="{d_sp_hi}" fill="{PALETTE["ivory_foam"]}" opacity="0.92"/>'
        )

    # Organic wind-splatter flicks + fluttering leaves & marigold/terracotta petal wisps
    splatter = _organic_ink_splatter_droplets(
        pts, norms, primary_hw, zone, w, h, sc, boil_step, seed=277,
        primary_col=PALETTE["vayu_moss"], highlight_col=PALETTE["vayu_petal_gold"],
        ink_col=PALETTE["ink_umber"], count=20, crest_bias=-1.0,
    )

    petals: List[str] = []
    for k in range(20):
        idx = int(((k * 9 + boil_step * 2) % max(1, n - 4)) + 2)
        px, py = pts[idx]
        nx, ny = norms[idx]
        dist = (24.0 + 68.0 * abs(_hash_noise(k, 223))) * sc * (1.0 if k % 2 == 0 else -1.0)
        lx, ly = _push_outside_face_zone(
            px + nx * dist + math.cos(phase * 5.0 + k) * 14.0 * sc,
            py + ny * dist + math.sin(phase * 5.0 + k) * 12.0 * sc,
            zone, w, h, pad=1.08,
        )
        lx, ly = _clamp_xy(lx, ly, w, h, margin=20.0)
        rot = k * 37.0 + phase * 180.0
        plen = (13.0 + 9.0 * abs(_hash_noise(k + boil_step, 229))) * sc
        pwid = plen * 0.42
        col = PALETTE["vayu_leaf"] if k % 3 == 0 else (PALETTE["vayu_petal_gold"] if k % 3 == 1 else PALETTE["vayu_petal_terra"])
        petals.append(
            f'<g transform="translate({_f(lx)},{_f(ly)}) rotate({_f(rot)})">'
            f'<path d="M {_f(-plen * 0.5)} 0 Q 0 {_f(-pwid)} {_f(plen * 0.5)} 0 Q 0 {_f(pwid)} {_f(-plen * 0.5)} 0 Z" '
            f'fill="{col}" stroke="{PALETTE["ink_umber"]}" stroke-width="{_f(1.1 * sc)}"/>'
            f'<line x1="{_f(-plen * 0.38)}" y1="0" x2="{_f(plen * 0.38)}" y2="0" stroke="{PALETTE["ivory_foam"]}" stroke-width="{_f(0.85 * sc)}" opacity="0.72"/>'
            f'</g>'
        )

    cx_m = pts[n // 2][0]
    cy_m = pts[n // 2][1]
    return (
        f'<g id="{uid}_vayu_slash">'
        f'<defs>'
        f'<radialGradient id="{uid}_vayu_wash" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{PALETTE["vayu_celadon"]}" stop-opacity="0.28"/>'
        f'<stop offset="58%" stop-color="{PALETTE["vayu_sage"]}" stop-opacity="0.13"/>'
        f'<stop offset="100%" stop-color="{PALETTE["vayu_forest"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<ellipse cx="{_f(cx_m)}" cy="{_f(cy_m)}" rx="{_f(w * 0.38)}" ry="{_f(h * 0.28)}" fill="url(#{uid}_vayu_wash)"/>'
        + "".join(streams)
        + callig_outer
        + callig_inner
        + "".join(scrolls)
        + splatter
        + "".join(petals)
        + "</g>"
    )


# ---------------------------------------------------------------------------
# 2. Mythic Domain Expansion Unfold (Hollow-Center Temple-Mandala Rings)
# ---------------------------------------------------------------------------

def _domain_anchor(view: str, w: float, h: float, phase: float) -> Tuple[float, float, float, float]:
    """Return viewport-safe (cx, cy, rx, ry) for the expanding domain barrier dome (zero border clipping)."""
    expand = 0.30 + 0.70 * _ease_out_cubic(phase)
    margin_x = max(28.0, w * 0.032)
    margin_y = max(24.0, h * 0.042)
    if view == "front":
        cx = w * 0.50
        cy = h * 0.50
        raw_rx = w * 0.44 * expand
        raw_ry = h * 0.42 * expand
    elif view == "3/4":
        cx = w * 0.45
        cy = h * 0.50
        raw_rx = w * 0.41 * expand
        raw_ry = h * 0.42 * expand
    else:  # "side"
        cx = w * 0.40
        cy = h * 0.50
        raw_rx = w * 0.37 * expand
        raw_ry = h * 0.41 * expand
    # Strictly cap rx/ry so outer rings & temple arches (1.06x) NEVER clip any viewport edge
    max_rx = max(48.0, (min(cx - margin_x, w - cx - margin_x)) / 1.07)
    max_ry = max(48.0, (min(cy - margin_y, h - cy - margin_y)) / 1.07)
    rx = min(raw_rx, max_rx)
    ry = min(raw_ry, max_ry)
    return cx, cy, rx, ry


def _domain_face_safe_pocket_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    clearance: float,
    sc: float,
    uid: str,
    rim_col: str,
    mid_col: str,
    ink_col: str,
    boil_step: int,
) -> Tuple[str, str]:
    """Build (defs_fragment, overlay_fragment) for a fighter-safe hollow center sanctuary rim.

    Core opacity is strictly capped (<= 0.18) so the warm parchment breathes cleanly behind
    the deity's silhouette, face, and crown without creating an opaque glowing sticker blob.
    """
    if clearance <= 0.0:
        return ("", "")
    pcy = cy - ry * 0.06
    prx = max(24.0, rx * max(0.46, clearance * 1.08))
    pry = max(24.0, ry * max(0.50, clearance * 1.18))
    boil_rot = _hash_noise(boil_step, 503) * 1.4

    defs_frag = (
        f'<radialGradient id="{uid}_face_pocket_grad" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="{PALETTE["butter_glow"]}" stop-opacity="0.16"/>'
        f'<stop offset="56%" stop-color="{PALETTE["warm_cream"]}" stop-opacity="0.12"/>'
        f'<stop offset="86%" stop-color="{mid_col}" stop-opacity="0.06"/>'
        f'<stop offset="100%" stop-color="{mid_col}" stop-opacity="0.0"/>'
        f'</radialGradient>'
    )
    overlay_frag = (
        f'<g id="{uid}_face_pocket" transform="rotate({_f(boil_rot)} {_f(cx)} {_f(pcy)})">'
        f'<ellipse cx="{_f(cx)}" cy="{_f(pcy)}" rx="{_f(prx * 1.10)}" ry="{_f(pry * 1.08)}" '
        f'fill="url(#{uid}_face_pocket_grad)"/>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(pcy)}" rx="{_f(prx)}" ry="{_f(pry)}" '
        f'fill="none" stroke="{rim_col}" stroke-width="{_f(1.8 * sc)}" stroke-dasharray="14,8" opacity="0.54"/>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(pcy)}" rx="{_f(prx * 1.05)}" ry="{_f(pry * 1.05)}" '
        f'fill="none" stroke="{ink_col}" stroke-width="{_f(1.1 * sc)}" stroke-dasharray="6,10" opacity="0.34"/>'
        f'</g>'
    )
    return (defs_frag, overlay_frag)


def _build_kailasha_cosmic_domain(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Expanding concentric warm-indigo & antique-gold temple-mandala rings with fighter-safe hollow center falloff."""
    cx, cy, rx, ry = _domain_anchor(view, w, h, phase)
    sc = min(w / 1280.0, h / 720.0)
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    rot_base = phase * 36.0
    clear_f = clearance if face_safe else 0.0
    zone = _deity_face_zone(view, w, h, is_domain=True, clearance=clear_f)

    # Outer annulus concentric temple-mandala rings (zero clutter in fighter core)
    min_ring_f = max(0.56, clear_f + 0.18) if clear_f > 0.0 else 0.44
    rings: List[str] = []
    for frac, dash, col, sw, op in [
        (1.00, "none", PALETTE["temple_gold"], 3.4, 0.86),
        (0.92, "14,8", PALETTE["antique_gold"], 2.1, 0.78),
        (0.80, "none", PALETTE["temple_gold"], 2.4, 0.80),
        (0.69, "6,10", PALETTE["starlight"], 1.8, 0.72),
        (0.60, "none", PALETTE["antique_gold"], 1.8, 0.64),
    ]:
        if frac < min_ring_f:
            continue
        da = f' stroke-dasharray="{dash}"' if dash != "none" else ""
        rings.append(
            f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * frac)}" ry="{_f(ry * frac)}" '
            f'fill="none" stroke="{col}" stroke-width="{_f(sw * sc)}"{da} opacity="{op:.2f}"/>'
        )

    # Carved temple-mandala scallop arch ring + calligraphic ink boundary arcs
    arch_ring = _temple_mandala_arch_ring(
        cx, cy, rx * 0.90, ry * 0.90, n_arches=16, rot_deg=rot_base * 0.35,
        arch_depth=14.0 * sc, stroke_col=PALETTE["temple_gold"], fill_col=PALETTE["cosmic_mid"],
        sc=sc, fill_opacity=0.22, stroke_opacity=0.76,
    )
    callig_ring = _mandala_calligraphic_arc_ring(
        cx, cy, rx * 1.01, ry * 1.01, rot_deg=rot_base * 0.5, sc=sc, boil_step=boil_step,
        ink_col=PALETTE["ink_indigo"], gold_col=PALETTE["temple_gold"], n_arcs=4, opacity=0.72,
    )

    # 12 radial temple-gold mandala spokes strictly in the outer annulus
    spoke_in = max(0.58, clear_f + 0.18) if clear_f > 0.0 else 0.34
    spokes: List[str] = []
    for k in range(12):
        ang = math.radians(k * 30.0 + rot_base * 0.4)
        x1 = cx + math.cos(ang) * rx * spoke_in
        y1 = cy + math.sin(ang) * ry * spoke_in
        x2 = cx + math.cos(ang) * rx * 0.96
        y2 = cy + math.sin(ang) * ry * 0.96
        spokes.append(
            f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
            f'stroke="{PALETTE["antique_gold"]}" stroke-width="{_f(1.5 * sc)}" opacity="0.56"/>'
        )

    # Outer Shatkona sacred star-points (vertices & short rim chevrons so lines never slice across fighter face)
    tri_els: List[str] = []
    for k in range(6):
        ang = math.radians(k * 60.0 - 90.0 + rot_base * 0.5)
        a_l = ang - math.radians(16.0)
        a_r = ang + math.radians(16.0)
        tipx = cx + math.cos(ang) * rx * 0.96
        tipy = cy + math.sin(ang) * ry * 0.96
        lx = cx + math.cos(a_l) * rx * 0.74
        ly = cy + math.sin(a_l) * ry * 0.74
        rxp = cx + math.cos(a_r) * rx * 0.74
        ryp = cy + math.sin(a_r) * ry * 0.74
        tri_els.append(
            f'<path d="M {_f(lx)} {_f(ly)} L {_f(tipx)} {_f(tipy)} L {_f(rxp)} {_f(ryp)}" '
            f'fill="none" stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(2.2 * sc)}" '
            f'stroke-linejoin="round" opacity="0.76"/>'
        )

    # 4 orbiting luminous crescent moons + sacred outer bead nodes
    crescents: List[str] = []
    for m_i in range(4):
        ang = math.radians(m_i * 90.0 + 45.0 + rot_base)
        mx, my = _clamp_xy(cx + math.cos(ang) * rx * 0.85, cy + math.sin(ang) * ry * 0.85, w, h, margin=24.0)
        mr = 13.0 * sc
        crescents.append(
            f'<g transform="translate({_f(mx)},{_f(my)}) rotate({_f(m_i * 45.0 - 20.0)})">'
            f'<path d="M 0 {_f(-mr)} A {_f(mr)} {_f(mr)} 0 1 0 0 {_f(mr)} '
            f'A {_f(mr * 0.74)} {_f(mr * 0.74)} 0 1 1 0 {_f(-mr)} Z" '
            f'fill="{PALETTE["starlight"]}" stroke="{PALETTE["ink_indigo"]}" stroke-width="{_f(1.3 * sc)}"/>'
            f'</g>'
        )

    # Sacred rising embers & warm cosmic starlight strictly in the outer annulus
    mote_min = max(0.62, clear_f + 0.22) if clear_f > 0.0 else 0.24
    motes: List[str] = []
    for k in range(30):
        ang = k * 0.618 * 2.0 * math.pi + phase * 0.5
        rad_f = mote_min + (1.02 - mote_min) * ((k * 29) % 100) / 100.0
        px, py = _push_outside_face_zone(
            cx + math.cos(ang) * rx * rad_f,
            cy + math.sin(ang) * ry * rad_f - phase * 16.0 * sc,
            zone, w, h, pad=1.10,
        )
        px, py = _clamp_xy(px, py, w, h, margin=20.0)
        r = (2.0 + 3.8 * abs(_hash_noise(k + boil_step, 307))) * sc
        if k % 3 == 0:
            motes.append(
                f'<path d="{_star_spark_path(px, py, r * 2.1, r * 0.52, 4, k * 19.0)}" '
                f'fill="{PALETTE["starlight"]}" opacity="0.90"/>'
            )
        else:
            col = PALETTE["agni_amber"] if k % 2 == 0 else PALETTE["agni_saffron"]
            motes.append(f'<circle cx="{_f(px)}" cy="{_f(py)}" r="{_f(r)}" fill="{col}" opacity="0.82"/>')

    pocket_defs, pocket_svg = _domain_face_safe_pocket_svg(
        cx, cy, rx, ry, clear_f, sc, uid, PALETTE["temple_gold"], PALETTE["cosmic_horizon"], PALETTE["ink_plum"], boil_step
    )

    # Hollow-center annular radial gradient (core <= 0.14 opacity, rich outer temple-mandala ring, soft outer fade)
    core_op = "0.10" if clear_f > 0.0 else "0.52"
    mid_op = "0.24" if clear_f > 0.0 else "0.70"
    return (
        f'<g id="{uid}_kailasha_domain">'
        f'<defs>'
        f'<radialGradient id="{uid}_kailasha_dome" cx="50%" cy="50%" r="52%">'
        f'<stop offset="0%" stop-color="{PALETTE["cosmic_horizon"]}" stop-opacity="{core_op}"/>'
        f'<stop offset="44%" stop-color="{PALETTE["cosmic_mid"]}" stop-opacity="{mid_op}"/>'
        f'<stop offset="76%" stop-color="{PALETTE["cosmic_indigo"]}" stop-opacity="0.62"/>'
        f'<stop offset="92%" stop-color="{PALETTE["cosmic_void"]}" stop-opacity="0.48"/>'
        f'<stop offset="100%" stop-color="{PALETTE["ink_plum"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'{pocket_defs}'
        f'</defs>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 1.05)}" ry="{_f(ry * 1.05)}" '
        f'fill="url(#{uid}_kailasha_dome)"/>'
        + arch_ring
        + "".join(spokes)
        + "".join(tri_els)
        + "".join(rings)
        + callig_ring
        + "".join(crescents)
        + pocket_svg
        + "".join(motes)
        + "</g>"
    )


def _build_kurukshetra_war_domain(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Rising warm-terracotta/vermilion battlefield temple-mandala domain with hollow center falloff & zero border clipping."""
    cx, cy, rx, ry = _domain_anchor(view, w, h, phase)
    sc = min(w / 1280.0, h / 720.0)
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    clear_f = clearance if face_safe else 0.0
    sun_y = cy - ry * 0.06
    sun_r = (52.0 + 30.0 * _ease_out_cubic(phase)) * sc

    # Solar corona rays strictly starting outside fighter-safe hollow center
    ray_in_r = max(sun_r * 0.9, min(rx, ry) * max(0.54, clear_f * 1.24)) if clear_f > 0.0 else (sun_r * 0.85)
    rays: List[str] = []
    for k in range(16):
        ang = math.radians(k * 22.5 + phase * 18.0)
        r_len = rx * (0.94 if k % 2 == 0 else 0.78)
        w_ang = math.radians(3.0 if k % 2 == 0 else 1.9)
        p1x = cx + math.cos(ang - w_ang) * ray_in_r
        p1y = sun_y + math.sin(ang - w_ang) * ray_in_r * (ry / max(1.0, rx))
        p2x, p2y = _clamp_xy(cx + math.cos(ang) * r_len, sun_y + math.sin(ang) * r_len * (ry / max(1.0, rx)), w, h, margin=22.0)
        p3x = cx + math.cos(ang + w_ang) * ray_in_r
        p3y = sun_y + math.sin(ang + w_ang) * ray_in_r * (ry / max(1.0, rx))
        rays.append(
            f'<path d="M {_f(p1x)} {_f(p1y)} L {_f(p2x)} {_f(p2y)} L {_f(p3x)} {_f(p3y)} Z" '
            f'fill="{PALETTE["agni_saffron"]}" opacity="{0.34 if k % 2 == 0 else 0.20:.2f}"/>'
        )

    # Temple-mandala chariot-wheel rings + scalloped war-arch border + calligraphic ink arcs
    arch_ring = _temple_mandala_arch_ring(
        cx, cy, rx * 0.88, ry * 0.88, n_arches=16, rot_deg=phase * 14.0,
        arch_depth=13.0 * sc, stroke_col=PALETTE["temple_gold"], fill_col=PALETTE["war_terracotta"],
        sc=sc, fill_opacity=0.20, stroke_opacity=0.74,
    )
    callig_ring = _mandala_calligraphic_arc_ring(
        cx, cy, rx * 1.00, ry * 1.00, rot_deg=-phase * 18.0, sc=sc, boil_step=boil_step,
        ink_col=PALETTE["ink_sepia"], gold_col=PALETTE["agni_gold"], n_arcs=4, opacity=0.72,
    )
    wheel_els: List[str] = [
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 0.94)}" ry="{_f(ry * 0.94)}" '
        f'fill="none" stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(3.2 * sc)}" opacity="0.82"/>',
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 0.82)}" ry="{_f(ry * 0.82)}" '
        f'fill="none" stroke="{PALETTE["ink_sepia"]}" stroke-width="{_f(2.0 * sc)}" stroke-dasharray="16,10" opacity="0.64"/>',
    ]

    # Radial kinetic dust-lines strictly in the outer annulus
    dust_min = max(0.62, clear_f + 0.22) if clear_f > 0.0 else 0.46
    dust_lines: List[str] = []
    for k in range(28):
        ang = math.radians(k * (360.0 / 28.0) + _hash_noise(k + boil_step, 353) * 3.5)
        r_in = dust_min + 0.10 * abs(_hash_noise(k, 359))
        r_out = 0.96 + 0.04 * abs(_hash_noise(k, 367))
        x1, y1 = _clamp_xy(cx + math.cos(ang) * rx * r_in, cy + math.sin(ang) * ry * r_in, w, h, margin=20.0)
        x2, y2 = _clamp_xy(cx + math.cos(ang) * rx * r_out, cy + math.sin(ang) * ry * r_out, w, h, margin=20.0)
        col = PALETTE["ink_sepia"] if k % 3 == 0 else (PALETTE["ivory_foam"] if k % 3 == 1 else PALETTE["agni_amber"])
        dust_lines.append(
            f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
            f'stroke="{col}" stroke-width="{_f((2.2 if k % 3 == 0 else 1.5) * sc)}" stroke-linecap="round" opacity="0.66"/>'
        )

    # Soft translucent sandstone dust-wisps anchored cleanly inside the lower dome arc (zero clipping)
    horizon_y = cy + ry * 0.64
    clouds: List[str] = []
    for c_i in range(7):
        frac = (c_i / 6.0) * 2.0 - 1.0
        px = max(36.0, min(w - 36.0, cx + frac * rx * 0.72))
        py = min(h - 30.0, horizon_y + abs(frac) * 12.0 * sc + _hash_noise(c_i + boil_step, 373) * 8.0 * sc)
        crx = (42.0 + 22.0 * abs(_hash_noise(c_i, 379))) * sc
        cry = crx * 0.38
        fill_c = PALETTE["sandstone"] if c_i % 2 == 0 else PALETTE["sandstone_mid"]
        clouds.append(
            f'<ellipse cx="{_f(px)}" cy="{_f(py)}" rx="{_f(crx)}" ry="{_f(cry)}" '
            f'fill="{fill_c}" stroke="{PALETTE["ink_umber"]}" stroke-width="{_f(1.4 * sc)}" opacity="0.48"/>'
        )

    pocket_defs, pocket_svg = _domain_face_safe_pocket_svg(
        cx, cy, rx, ry, clear_f, sc, uid, PALETTE["agni_gold"], PALETTE["agni_amber"], PALETTE["ink_sepia"], boil_step
    )

    core_op = "0.10" if clear_f > 0.0 else "0.52"
    mid_op = "0.26" if clear_f > 0.0 else "0.70"
    return (
        f'<g id="{uid}_kurukshetra_domain">'
        f'<defs>'
        f'<radialGradient id="{uid}_war_dome" cx="50%" cy="48%" r="52%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_amber"]}" stop-opacity="{core_op}"/>'
        f'<stop offset="44%" stop-color="{PALETTE["war_terracotta"]}" stop-opacity="{mid_op}"/>'
        f'<stop offset="78%" stop-color="{PALETTE["war_umber"]}" stop-opacity="0.58"/>'
        f'<stop offset="93%" stop-color="{PALETTE["war_deep"]}" stop-opacity="0.42"/>'
        f'<stop offset="100%" stop-color="{PALETTE["war_deep"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'{pocket_defs}'
        f'</defs>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 1.04)}" ry="{_f(ry * 1.04)}" '
        f'fill="url(#{uid}_war_dome)"/>'
        + "".join(rays)
        + arch_ring
        + "".join(wheel_els)
        + callig_ring
        + "".join(dust_lines)
        + pocket_svg
        + "".join(clouds)
        + "</g>"
    )


def _build_devi_shakti_lotus_domain(
    w: float,
    h: float,
    phase: float,
    view: str,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Blooming 12-petal crimson-gold celestial lotus temple-mandala with fighter-safe hollow center falloff."""
    cx, cy, rx, ry = _domain_anchor(view, w, h, phase)
    sc = min(w / 1280.0, h / 720.0)
    _, boil_step = _quantize_on_twos(phase, cadence_hz=ON_TWOS_HZ)
    clear_f = clearance if face_safe else 0.0
    zone = _deity_face_zone(view, w, h, is_domain=True, clearance=clear_f)
    bloom = _ease_out_cubic(phase)
    rot_deg = phase * 18.0
    min_r = min(rx, ry)
    # Petals bloom cleanly outward from the hollow sanctuary rim (fighter silhouette stays 100% crisp)
    base_r = min_r * max(0.48, clear_f * 1.12) if clear_f > 0.0 else (min_r * 0.24)
    aspect_x = rx / max(1.0, min_r)
    aspect_y = ry / max(1.0, min_r)

    # 12 outer crimson-rose sculpted lotus petals in the outer annulus
    outer_petals: List[str] = []
    outer_len = min_r * (0.34 + 0.16 * bloom) if clear_f > 0.0 else (min_r * (0.48 + 0.24 * bloom))
    outer_wid = outer_len * 0.48
    for k in range(12):
        ang = math.radians(k * 30.0 - 90.0 + rot_deg)
        d = _lotus_petal_path(0.0, 0.0, ang, outer_len, outer_wid, base_r=base_r * 0.96)
        vx1 = math.cos(ang) * base_r
        vy1 = math.sin(ang) * base_r
        vx2 = math.cos(ang) * (base_r * 0.96 + outer_len * 0.84)
        vy2 = math.sin(ang) * (base_r * 0.96 + outer_len * 0.84)
        outer_petals.append(
            f'<path d="{d}" fill="url(#{uid}_shakti_outer_p)" fill-opacity="0.78" stroke="{PALETTE["ink_regalia"]}" '
            f'stroke-width="{_f(2.0 * sc)}" stroke-linejoin="round"/>'
            f'<line x1="{_f(vx1)}" y1="{_f(vy1)}" x2="{_f(vx2)}" y2="{_f(vy2)}" '
            f'stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(1.6 * sc)}" opacity="0.80"/>'
        )

    # 12 inner offset vermilion-gold lotus petals (rotated 15 deg)
    inner_petals: List[str] = []
    inner_len = min_r * (0.24 + 0.13 * bloom) if clear_f > 0.0 else (min_r * (0.34 + 0.20 * bloom))
    inner_wid = inner_len * 0.48
    for k in range(12):
        ang = math.radians(k * 30.0 - 75.0 - rot_deg * 0.6)
        d = _lotus_petal_path(0.0, 0.0, ang, inner_len * 1.12, inner_wid * 1.06, base_r=base_r * 0.84)
        inner_petals.append(
            f'<path d="{d}" fill="url(#{uid}_shakti_inner_p)" fill-opacity="0.74" stroke="{PALETTE["ink_regalia"]}" '
            f'stroke-width="{_f(1.6 * sc)}" stroke-linejoin="round"/>'
        )

    # Scalloped temple-mandala filigree halo ring + calligraphic ink arcs
    arch_ring = _temple_mandala_arch_ring(
        cx, cy, rx * 0.92, ry * 0.92, n_arches=16, rot_deg=-rot_deg * 0.4,
        arch_depth=12.0 * sc, stroke_col=PALETTE["temple_gold"], fill_col=PALETTE["shakti_petal_rose"],
        sc=sc, fill_opacity=0.18, stroke_opacity=0.78,
    )
    callig_ring = _mandala_calligraphic_arc_ring(
        cx, cy, rx * 1.01, ry * 1.01, rot_deg=rot_deg * 0.6, sc=sc, boil_step=boil_step,
        ink_col=PALETTE["ink_regalia"], gold_col=PALETTE["temple_gold"], n_arcs=4, opacity=0.72,
    )
    filigree: List[str] = [
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 0.97)}" ry="{_f(ry * 0.97)}" '
        f'fill="none" stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(3.2 * sc)}" opacity="0.86"/>',
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 0.88)}" ry="{_f(ry * 0.88)}" '
        f'fill="none" stroke="{PALETTE["ivory_foam"]}" stroke-width="{_f(1.8 * sc)}" stroke-dasharray="10,10" opacity="0.74"/>',
    ]
    for k in range(24):
        ang = math.radians(k * 15.0 + rot_deg * 0.5)
        bx, by = _clamp_xy(cx + math.cos(ang) * rx * 0.93, cy + math.sin(ang) * ry * 0.93, w, h, margin=20.0)
        filigree.append(
            f'<circle cx="{_f(bx)}" cy="{_f(by)}" r="{_f(3.6 * sc)}" '
            f'fill="{PALETTE["agni_saffron"]}" stroke="{PALETTE["ink_regalia"]}" stroke-width="{_f(1.1 * sc)}"/>'
        )

    pocket_defs, pocket_svg = _domain_face_safe_pocket_svg(
        cx, cy, rx, ry, clear_f, sc, uid, PALETTE["temple_gold"], PALETTE["agni_gold"], PALETTE["ink_regalia"], boil_step
    )
    if clear_f > 0.0:
        core_svg = pocket_svg
    else:
        core_r = min_r * 0.24
        core_svg = (
            f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(core_r * 1.20)}" fill="url(#{uid}_shakti_core)"/>'
            f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(core_r * 0.78)}" fill="none" stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(2.4 * sc)}" opacity="0.86"/>'
        )

    # Floating golden light motes & 4-point celestial sparkles strictly in outer annulus
    mote_min = max(0.62, clear_f + 0.22) if clear_f > 0.0 else 0.22
    motes: List[str] = []
    for k in range(32):
        ang = k * 0.618 * 2.0 * math.pi + phase * 0.8
        rad_f = mote_min + (1.02 - mote_min) * ((k * 31) % 100) / 100.0
        mx, my = _push_outside_face_zone(
            cx + math.cos(ang) * rx * rad_f,
            cy + math.sin(ang) * ry * rad_f - phase * 18.0 * sc,
            zone, w, h, pad=1.10,
        )
        mx, my = _clamp_xy(mx, my, w, h, margin=20.0)
        mr = (2.3 + 4.2 * abs(_hash_noise(k + boil_step, 401))) * sc
        if k % 3 == 0:
            motes.append(
                f'<path d="{_star_spark_path(mx, my, mr * 2.2, mr * 0.56, 4, k * 21.0 + phase * 40.0)}" '
                f'fill="{PALETTE["warm_cream"]}" stroke="{PALETTE["temple_gold"]}" stroke-width="{_f(1.0 * sc)}"/>'
            )
        else:
            col = PALETTE["agni_saffron"] if k % 2 == 0 else PALETTE["shakti_petal_blush"]
            motes.append(
                f'<circle cx="{_f(mx)}" cy="{_f(my)}" r="{_f(mr)}" fill="{col}" opacity="0.82"/>'
            )

    core_op = "0.08" if clear_f > 0.0 else "0.50"
    mid_op = "0.22" if clear_f > 0.0 else "0.68"
    return (
        f'<g id="{uid}_shakti_domain">'
        f'<defs>'
        f'<radialGradient id="{uid}_shakti_dome" cx="50%" cy="50%" r="52%">'
        f'<stop offset="0%" stop-color="{PALETTE["shakti_crimson"]}" stop-opacity="{core_op}"/>'
        f'<stop offset="46%" stop-color="{PALETTE["shakti_plum"]}" stop-opacity="{mid_op}"/>'
        f'<stop offset="80%" stop-color="{PALETTE["shakti_deep"]}" stop-opacity="0.56"/>'
        f'<stop offset="94%" stop-color="{PALETTE["shakti_deep"]}" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="{PALETTE["shakti_deep"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_shakti_outer_p" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["shakti_crimson"]}"/>'
        f'<stop offset="55%" stop-color="{PALETTE["shakti_petal_red"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["shakti_petal_rose"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_shakti_inner_p" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{PALETTE["agni_ember"]}"/>'
        f'<stop offset="55%" stop-color="{PALETTE["shakti_petal_rose"]}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["agni_saffron"]}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_shakti_core" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{PALETTE["warm_cream"]}" stop-opacity="0.82"/>'
        f'<stop offset="55%" stop-color="{PALETTE["agni_gold"]}" stop-opacity="0.42"/>'
        f'<stop offset="100%" stop-color="{PALETTE["shakti_petal_red"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'{pocket_defs}'
        f'</defs>'
        f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx * 1.04)}" ry="{_f(ry * 1.04)}" '
        f'fill="url(#{uid}_shakti_dome)"/>'
        f'<g transform="translate({_f(cx)},{_f(cy)}) scale({_f(aspect_x)},{_f(aspect_y)})">'
        + "".join(outer_petals)
        + "".join(inner_petals)
        + "</g>"
        + arch_ring
        + core_svg
        + "".join(filigree)
        + callig_ring
        + "".join(motes)
        + "</g>"
    )


# ---------------------------------------------------------------------------
# Public SVG Fragment / Standalone Renderers
# ---------------------------------------------------------------------------

def _build_brushwork_slash_group(
    style: str,
    phase: float,
    view: str,
    w: float,
    h: float,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    st = str(style).strip().lower() if isinstance(style, str) else "agni_fire_breath_slash"
    if st == "varuna_ukiyoe_wave_slash":
        return _build_varuna_ukiyoe_wave_slash(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)
    if st == "indra_vajra_thunder_clap":
        return _build_indra_vajra_thunder_clap(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)
    if st == "vayu_gale_whirl_slash":
        return _build_vayu_gale_whirl_slash(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)
    return _build_agni_fire_slash(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)


def _build_mythic_domain_group(
    domain: str,
    phase: float,
    view: str,
    w: float,
    h: float,
    uid: str,
    face_safe: bool = True,
    clearance: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    dom = str(domain).strip().lower() if isinstance(domain, str) else "devi_shakti_lotus_domain"
    if dom == "kailasha_cosmic_domain":
        return _build_kailasha_cosmic_domain(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)
    if dom == "kurukshetra_war_domain":
        return _build_kurukshetra_war_domain(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)
    return _build_devi_shakti_lotus_domain(w, h, phase, view, uid, face_safe=face_safe, clearance=clearance)


def render_brushwork_slash_svg(
    style: str = "agni_fire_breath_slash",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    face_safe: bool = True,
    face_clearance_ratio: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Render a self-contained textured sumi-e / ukiyo-e elemental brushwork slash SVG.

    Styles: `agni_fire_breath_slash`, `varuna_ukiyoe_wave_slash`,
            `indra_vajra_thunder_clap`, `vayu_gale_whirl_slash`.
    Views:  `front`, `3/4`, `side`.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    v = _safe_view(view, "side")
    u = _next_uid(uid, "bslash")
    clear = _resolve_face_clearance(face_safe, face_clearance_ratio)
    body = _build_brushwork_slash_group(style, p, v, w, h, u, face_safe=bool(face_safe), clearance=clear)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {_f(w)} {_f(h)}" '
        f'width="{int(round(w))}" height="{int(round(h))}" id="{u}_svg">'
        f'<defs><clipPath id="{u}_clip"><rect x="0" y="0" width="{_f(w)}" height="{_f(h)}"/></clipPath></defs>'
        f'<g clip-path="url(#{u}_clip)">{body}</g>'
        f'</svg>'
    )


def render_mythic_domain_svg(
    domain: str = "devi_shakti_lotus_domain",
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    face_safe: bool = True,
    face_clearance_ratio: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Render a self-contained Jujutsu Kaisen-inspired mythic Domain Expansion SVG.

    Domains: `kailasha_cosmic_domain`, `kurukshetra_war_domain`, `devi_shakti_lotus_domain`.
    Views:   `front`, `3/4`, `side`.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    v = _safe_view(view, "front")
    u = _next_uid(uid, "mdom")
    clear = _resolve_face_clearance(face_safe, face_clearance_ratio)
    body = _build_mythic_domain_group(domain, p, v, w, h, u, face_safe=bool(face_safe), clearance=clear)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {_f(w)} {_f(h)}" '
        f'width="{int(round(w))}" height="{int(round(h))}" id="{u}_svg">'
        f'<defs><clipPath id="{u}_clip"><rect x="0" y="0" width="{_f(w)}" height="{_f(h)}"/></clipPath></defs>'
        f'<g clip-path="url(#{u}_clip)">{body}</g>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# Optional Canon Character Integrator for Full-Frame Studio Previews
# ---------------------------------------------------------------------------

def _render_canon_figure_svg(
    canon: Optional[str],
    view: str,
    w: float,
    h: float,
    is_domain: bool,
    uid: str,
) -> str:
    """Resolve and place a kit canon deity/hero cleanly without hard-failing if absent."""
    if not canon or str(canon).strip().lower() in ("none", "off", "empty"):
        return ""
    name = str(canon).strip().lower()
    builder: Optional[Callable[..., Any]] = None
    for mod_name in ("myth_devi", "myth_gods", "myth_cast", "myth_indra", "myth_deva"):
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
    if is_domain:
        cx = w * (0.50 if view == "front" else (0.44 if view == "3/4" else 0.34))
        gy = h * 0.33
        fig_scale = 0.37 * sc
    else:
        cx = w * (0.50 if view == "front" else (0.32 if view == "3/4" else 0.26))
        gy = h * 0.34
        fig_scale = 0.38 * sc

    try:
        fig = builder(uid=f"{uid}_fig", em="fierce", view=view, facing=1)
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


def brushwork_domain_fx_frame(
    preset: str = "agni_fire_breath_slash",
    canon: Optional[str] = "durga",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    face_safe: bool = True,
    face_clearance_ratio: float = DEFAULT_FACE_CLEARANCE_RATIO,
) -> str:
    """Render a complete 16:9 / arbitrary-aspect warm-crayon studio frame combining
    a canon deity/hero with either a Face-Safe Brushwork Elemental Slash or Mythic Domain Expansion.

    Presets:
      - Slashes: `agni_fire_breath_slash`, `varuna_ukiyoe_wave_slash`,
                 `indra_vajra_thunder_clap`, `vayu_gale_whirl_slash`
      - Domains: `kailasha_cosmic_domain`, `kurukshetra_war_domain`,
                 `devi_shakti_lotus_domain`
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase)
    pr = str(preset).strip().lower() if isinstance(preset, str) else "agni_fire_breath_slash"
    is_domain = pr in MYTHIC_DOMAIN_STYLES
    v = _safe_view(view, "front" if is_domain else "side")
    bg_hex = _sanitize_bg(bg, default=PALETTE["parchment"])
    u = _next_uid(uid, "bdfx")
    clear = _resolve_face_clearance(face_safe, face_clearance_ratio)

    fig_svg = _render_canon_figure_svg(canon, v, w, h, is_domain=is_domain, uid=u)

    if is_domain:
        fx_svg = _build_mythic_domain_group(pr, p, v, w, h, f"{u}_dom", face_safe=bool(face_safe), clearance=clear)
        layers = f"{fx_svg}{fig_svg}"
    else:
        fx_svg = _build_brushwork_slash_group(pr, p, v, w, h, f"{u}_sls", face_safe=bool(face_safe), clearance=clear)
        layers = f"{fig_svg}{fx_svg}"

    grain_svg = _crayon_grain_fragment(w, h, f"{u}_grn", phase=p, strength=0.22)

    _ch_defs = ""
    try:
        import crayon_human as _ch_mod
        _ch_defs = getattr(_ch_mod, "DEFS", "")
    except Exception:
        pass
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {_f(w)} {_f(h)}" '
        f'width="{int(round(w))}" height="{int(round(h))}" id="{u}_frame">'
        f'<defs>{_ch_defs}'
        f'<clipPath id="{u}_fclip"><rect x="0" y="0" width="{_f(w)}" height="{_f(h)}"/></clipPath>'
        f'<radialGradient id="{u}_bg_grad" cx="50%" cy="46%" r="65%">'
        f'<stop offset="0%" stop-color="{PALETTE["ivory_foam"]}"/>'
        f'<stop offset="62%" stop-color="{bg_hex}"/>'
        f'<stop offset="100%" stop-color="{PALETTE["aged_parchment"]}"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<g clip-path="url(#{u}_fclip)">'
        f'<rect x="0" y="0" width="{_f(w)}" height="{_f(h)}" fill="url(#{u}_bg_grad)"/>'
        f'{layers}'
        f'{grain_svg}'
        f'</g>'
        f'</svg>'
    )
