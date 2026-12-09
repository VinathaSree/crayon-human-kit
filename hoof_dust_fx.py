"""
hoof_dust_fx.py — Painterly Warm-Crayon Hoof, Paw, Seismic Stomp & Avian Wing-Wash FX Module
============================================================================================

Upgraded v41.0.0 ground-contact dust, heavy seismic stomp, and celestial avian wing-wash FX
module for Indian mythology 2D/2.5D animation.

Upgrades in v41.0.0:
1. Organic Volumetric Hoof & Paw Dust (`front`, `three_quarter`/`3/4`, `side`):
   - Unified billowing ground-hugging base plume + directional velocity stretch & shear.
   - Multi-layer warm-ochre / parchment / terracotta volumetric puffs with true top-crest
     sunlit crescent highlights, integrated underside belly shadows, inner crayon spirals,
     and crisp warm-ink (#3a281c) broken exterior contour accents.
   - Parabolic pebble & soil clod kick-up arcs with tapered motion-streak trajectories and
     secondary micro-gravel spray.
   - Variable-width tapered wind-drag ribbons that read crisply against parchment skies.
2. Avian Wing-Wash Wind-Stream Trails (`render_wing_wash_svg` + 3 presets):
   - Organic swirling tapered wind-stream ribbons, dual wingtip vortex spirals, stylized
     feather-gust curls, and ground-wash dust eddies for celestial avian mounts:
     Garuda, Hamsa, Mayura (peacock), and Uluka (owl).
   - Full maneuver coverage: `takeoff` (downstroke takeoff), `swoop` (banking swoop),
     and `landing` (landing flare) across `front`, `three_quarter`/`3/4`, and `side` views.
3. Heavy Seismic Stomp Dust & Ground-Contact Polish:
   - Perspective-foreshortened concentric seismic shockwave rings, radial earthen fracture
     cracks, ground-hugging outward dust billows, and heavy bilateral earthen debris for
     Airavata, Nandi, war elephants, and titanic landings.
   - Complete NaN/Inf phase & parameter safety, zero border clipping, 100% backward
     compatibility, and comprehensive `USAGE_NOTES` / `HOOF_DUST_USAGE_NOTES`.

Strict Warm-Crayon Palette Compliance:
- Zero pure-dark neutral ink, zero pure-bright neutral white, zero neon RGB, zero cold cyan.
- Core earthen palette:
    parchment highlight : #f4ead6
    warm sandstone      : #e8d5b2
    ochre mid-body      : #d4b888
    terracotta-earth    : #b88a58
    umber shadow        : #7d5a38
    warm ink            : #3a281c

Public API:
- PALETTE, SACRED_ASH_PALETTE, WING_WASH_PALETTE, AVIAN_WING_SPECIES
- DUST_PRESETS: 8 presets (5 ground-contact + 3 avian wing-wash):
    * hoof_trot_puff
    * hoof_gallop_billow
    * heavy_stomp_plume
    * skid_brake_trail
    * sacred_ash_dust
    * avian_wing_wash
    * avian_swoop_trail
    * avian_landing_flare
- render_hoof_dust_svg(x, y, phase=0.5, preset="hoof_gallop_billow",
                       direction=1, scale=1.0, intensity=1.0,
                       view="side", uid=None, species=None) -> str
- render_wing_wash_svg(x, y, phase=0.5, species="garuda", maneuver="takeoff",
                       direction=1, scale=1.0, intensity=1.0, view="side",
                       wingspan=240.0, ground_y=None, uid=None) -> str
- hoof_dust_demo_frame(preset="hoof_gallop_billow", phase=0.5, view="side",
                       width=1280, height=720, bg="#f4ead6", uid=None,
                       species=None) -> str
- HOOF_DUST_USAGE_NOTES / USAGE_NOTES: comprehensive directorial & SFX usage guide.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as _xml_escape

__all__ = [
    "MAX_DUST_OPACITY",
    "PALETTE",
    "SACRED_ASH_PALETTE",
    "WING_WASH_PALETTE",
    "CLOUD_BREAK_PALETTE",
    "AVIAN_WING_SPECIES",
    "DUST_PRESETS",
    "HOOF_DUST_USAGE_NOTES",
    "USAGE_NOTES",
    "render_hoof_dust_svg",
    "render_wing_wash_svg",
    "render_cloud_break_ring_svg",
    "hoof_dust_demo_frame",
]

# ---------------------------------------------------------------------------
# Strict Warm-Crayon Palette & Restraint Constants (0 pure black, 0 pure white, 0 cyan)
# ---------------------------------------------------------------------------
# v85.0.0 Track D Restraint Ceiling: ground-contact hoof/paw dust stays <= 0.36
# opacity so hooves, fetlocks, paws, and lower legs remain razor-crisp & legible.
MAX_DUST_OPACITY: float = 0.36

PALETTE: Dict[str, str] = {
    "parchment": "#f4ead6",   # sunlit top highlight cap
    "sandstone": "#e8d5b2",   # upper-mid warm body
    "ochre": "#d4b888",       # core dust billow body
    "terracotta": "#b88a58",  # warm earthen shadow & clods
    "umber": "#7d5a38",       # deep underside shadow & curl lines
    "ink": "#3a281c",         # warm hand-drawn crayon accent ink
    "ground_hi": "#dec395",   # sunlit battlefield dirt
    "ground_mid": "#c49d68",  # packed Kurukshetra soil
    "ground_lo": "#9c7448",   # foreground warm earth
    "sky_top": "#efe1c4",     # warm parchment horizon sky
    "sky_mid": "#f4ead6",     # luminous cream mid-sky
    "hill_far": "#d9be94",    # distant sandstone ridge
    "hill_near": "#c9a574",   # mid-ground dune
}

SACRED_ASH_PALETTE: Dict[str, str] = {
    "parchment": "#f4ead6",   # luminous vibhuti rim
    "sandstone": "#ece3d2",   # pale sacred ash upper body
    "ochre": "#dcd0bc",       # soft vibhuti mid-body
    "terracotta": "#b9aa94",  # warm taupe-ash shadow
    "umber": "#8c7d6a",       # muted ash underside & curls
    "ink": "#4d3e30",         # soft warm charcoal-brown accent
    "mote_hi": "#f2cf7e",     # consecrated gold-marigold mote
    "mote_core": "#d99f44",   # warm saffron-amber ember speck
}

WING_WASH_PALETTE: Dict[str, str] = {
    "parchment": "#f5ecd8",   # luminous slipstream ribbon highlight
    "ivory": "#f7efe0",       # high-altitude sunlit vapor core
    "apricot": "#eab982",     # warm sky-lit slipstream sheen
    "sandstone": "#ebd6b0",   # sunlit wind-ribbon midtone
    "ochre": "#d8b47c",       # warm golden air-current body
    "terracotta": "#b98752",  # wind shadow & feather quill warmth
    "umber": "#7d5a38",       # warm-crayon wind contour edge
    "ink": "#3a281c",         # crisp dynamic accent stroke
    "gold_hi": "#f0cb78",     # celestial sunlit wind sheen
    "gold_mid": "#d99f44",    # saffron-gold feather gust glint
}

CLOUD_BREAK_PALETTE: Dict[str, str] = {
    "ivory": "#f7efe0",       # sunlit warm-ivory cloud-pierce core
    "cream": "#f4e5c8",       # luminous warm cloud-collar body
    "apricot": "#eab982",     # golden-apricot Mach ring rim
    "gold_hi": "#f0ca78",     # celestial sunlit pressure halo
    "gold_mid": "#d99f44",    # warm saffron-gold sonic accent
    "sandstone": "#e3c9a0",   # soft cloud underside tone
    "terracotta": "#b88250",  # warm cloud-curl depth shadow
    "umber": "#7d5a38",       # hand-drawn crayon contour crease
    "ink": "#3a281c",         # crisp warm-ink kinetic accent
}

AVIAN_WING_SPECIES: Dict[str, Dict[str, Any]] = {
    "garuda": {
        "label": "Garuda",
        "ribbon_hi": "#f5ecd8",
        "ribbon_mid": "#ebd09c",
        "ribbon_edge": "#8f5f32",
        "feather_fill": "#d99640",
        "feather_tip": "#a84b2c",
        "vortex_scale": 1.18,
        "ribbon_count": 5,
        "feather_count": 5,
        "default_wingspan": 290.0,
    },
    "hamsa": {
        "label": "Hamsa",
        "ribbon_hi": "#f5efe0",
        "ribbon_mid": "#e8dec8",
        "ribbon_edge": "#8a7860",
        "feather_fill": "#f2ead9",
        "feather_tip": "#d8c49e",
        "vortex_scale": 0.96,
        "ribbon_count": 4,
        "feather_count": 4,
        "default_wingspan": 245.0,
    },
    "mayura": {
        "label": "Mayura",
        "ribbon_hi": "#f4ead4",
        "ribbon_mid": "#dfc99b",
        "ribbon_edge": "#6f5d38",
        "feather_fill": "#7d8c52",   # warm olive-moss (hue ~75 deg, warm-crayon safe)
        "feather_tip": "#d9a246",    # warm gold ocellus accent
        "vortex_scale": 1.06,
        "ribbon_count": 5,
        "feather_count": 5,
        "default_wingspan": 255.0,
    },
    "uluka": {
        "label": "Uluka",
        "ribbon_hi": "#f2e7d2",
        "ribbon_mid": "#dcc39d",
        "ribbon_edge": "#6f4e32",
        "feather_fill": "#b88454",
        "feather_tip": "#6e4c30",
        "vortex_scale": 0.94,
        "ribbon_count": 4,
        "feather_count": 4,
        "default_wingspan": 235.0,
    },
}

_AVIAN_ALIASES: Dict[str, str] = {
    "garuda": "garuda",
    "eagle": "garuda",
    "hamsa": "hamsa",
    "swan": "hamsa",
    "mayura": "mayura",
    "peacock": "mayura",
    "uluka": "uluka",
    "owl": "uluka",
}

_UID_COUNTER = itertools.count(1)


# ---------------------------------------------------------------------------
# NaN / Inf Safe Numeric & Geometry Helpers
# ---------------------------------------------------------------------------

def _next_uid(prefix: str = "hd") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _sanitize_uid(uid: Optional[Any], prefix: str = "hd") -> str:
    """Sanitize caller-supplied SVG id prefix to prevent XML injection and invalid IDs."""
    if uid is not None:
        raw = str(uid).strip()
        if raw:
            clean = re.sub(r"[^A-Za-z0-9_-]", "_", raw)
            if clean:
                return clean
    return _next_uid(prefix)


def _safe_int(
    val: Any,
    default: int,
    lo: Optional[int] = None,
    hi: Optional[int] = None,
) -> int:
    """Convert to finite int safely; substitute default on NaN/Inf/None/invalid."""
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


def _sanitize_bg(bg: Any, default: str = PALETTE["parchment"]) -> str:
    """Validate warm hex background; reject pure black, pure white, or malformed values."""
    if not isinstance(bg, str):
        return default
    s = bg.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        return default
    rgb_val = int(s[1:], 16)
    if rgb_val == 0 or rgb_val == 0xFFFFFF:
        return default
    return s.lower()


def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    """Convert to finite float safely; substitute default on NaN/Inf/None/invalid."""
    try:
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


def _safe_dir(direction: Any) -> int:
    v = _safe_float(direction, 1.0)
    return 1 if v >= 0.0 else -1


def _normalize_view(view: Any) -> str:
    v = str(view or "side").strip().lower()
    if v in ("aerial_34", "aerial_3/4", "aerial-34", "aerial_three_quarter", "aerial"):
        return "aerial_34"
    if v in ("3/4", "three_quarter", "three-quarter", "3_4"):
        return "three_quarter"
    if v in ("front", "frontal"):
        return "front"
    return "side"


def _clamp(v: float, lo: float, hi: float) -> float:
    if not math.isfinite(v):
        return lo
    return lo if v < lo else (hi if v > hi else v)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _ease_out_cubic(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def _ease_out_quad(t: float) -> float:
    t = _clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) * (1.0 - t)


def _hash_float(seed: int, idx: int) -> float:
    """Deterministic pseudo-random float in [0.0, 1.0) without global RNG side effects."""
    n = (seed * 73856093) ^ (idx * 19349663) ^ 0x5A3C9E1B
    n = ((n >> 13) ^ n) * 1274126177
    n = (n >> 16) ^ n
    return (n & 0xFFFF) / 65536.0


# ---------------------------------------------------------------------------
# 8 Curated Presets (5 Ground-Contact Dust + 3 Avian Wing-Wash Wind Trails)
# ---------------------------------------------------------------------------

DUST_PRESETS: Dict[str, Dict[str, Any]] = {
    "hoof_trot_puff": {
        "label": "Hoof Trot Puff",
        "description": "Compact, nimble 3-lobe warm-crayon dust puff with crisp pebble kick-up for steady walking, trotting, or light footfalls.",
        "default_species": "ashva",
        "default_gait": "trot",
        "palette": "earth",
        "base_spread_x": 92.0,
        "base_rise_y": 54.0,
        "stretch_x": 1.12,
        "shear_x": 0.14,
        "lobe_clusters": [
            # (ox_frac, oy_frac, rx, ry, lobes, phase_delay, spin_dir, depth_layer)
            (-0.18, -0.24, 32.0, 25.0, 7, 0.00, 1.0, "main"),
            (-0.70, -0.50, 26.0, 21.0, 6, 0.07, -1.0, "rear"),
            (0.14, -0.15, 20.0, 15.0, 5, 0.03, 1.0, "front"),
        ],
        "clod_count": 7,
        "clod_vx": (72.0, 165.0),
        "clod_vy": (98.0, 172.0),
        "clod_gravity": 205.0,
        "wisp_count": 3,
        "wisp_reach": 118.0,
        "bilateral": False,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": None,
    },
    "hoof_gallop_billow": {
        "label": "Hoof Gallop Billow",
        "description": "Heroic multi-layer rolling volumetric dust billow with directional velocity stretch, sunlit crescent rims, and parabolic clod arcs for galloping mounts and war chariots.",
        "default_species": "nandi",
        "default_gait": "gallop",
        "palette": "earth",
        "base_spread_x": 176.0,
        "base_rise_y": 96.0,
        "stretch_x": 1.24,
        "shear_x": 0.24,
        "lobe_clusters": [
            (-0.10, -0.22, 48.0, 36.0, 8, 0.00, 1.0, "main"),
            (-0.58, -0.48, 54.0, 41.0, 9, 0.05, -1.0, "main"),
            (-1.14, -0.70, 42.0, 32.0, 7, 0.12, 1.0, "rear"),
            (-0.36, -0.82, 35.0, 28.0, 7, 0.09, -1.0, "upper"),
            (0.20, -0.17, 29.0, 21.0, 6, 0.02, 1.0, "front"),
        ],
        "clod_count": 12,
        "clod_vx": (110.0, 265.0),
        "clod_vy": (145.0, 255.0),
        "clod_gravity": 265.0,
        "wisp_count": 5,
        "wisp_reach": 208.0,
        "bilateral": False,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": None,
    },
    "heavy_stomp_plume": {
        "label": "Heavy Stomp Plume",
        "description": "Massive bilateral seismic ground-contact shock rings, radial earth fissures, and towering ground-hugging dust billows for Airavata stomps and heavy landings.",
        "default_species": "airavata",
        "default_gait": "march",
        "palette": "earth",
        "base_spread_x": 225.0,
        "base_rise_y": 134.0,
        "stretch_x": 1.18,
        "shear_x": 0.08,
        "lobe_clusters": [
            # Twin outward-rolling seismic ground collars + towering rising crown
            (-0.76, -0.26, 64.0, 42.0, 9, 0.00, -1.0, "main"),
            (0.76, -0.26, 62.0, 40.0, 9, 0.01, 1.0, "main"),
            (-0.34, -0.66, 52.0, 40.0, 8, 0.06, 1.0, "upper"),
            (0.34, -0.64, 50.0, 38.0, 8, 0.08, -1.0, "upper"),
            (-1.32, -0.50, 46.0, 32.0, 7, 0.11, -1.0, "rear"),
            (1.30, -0.48, 44.0, 30.0, 7, 0.12, 1.0, "rear"),
        ],
        "clod_count": 16,
        "clod_vx": (95.0, 285.0),
        "clod_vy": (170.0, 310.0),
        "clod_gravity": 305.0,
        "wisp_count": 6,
        "wisp_reach": 235.0,
        "bilateral": True,
        "skid_furrow": False,
        "seismic_rings": True,
        "sacred_motes": 0,
        "wing_wash_maneuver": None,
    },
    "skid_brake_trail": {
        "label": "Skid Brake Trail",
        "description": "Low-slung friction furrow, forward-heaped dirt wedge, velocity-stretched rooster-tail billows, and high-energy gravel spray for pounce halts and combat skids.",
        "default_species": "simha",
        "default_gait": "pounce_maul",
        "palette": "earth",
        "base_spread_x": 228.0,
        "base_rise_y": 80.0,
        "stretch_x": 1.32,
        "shear_x": 0.30,
        "lobe_clusters": [
            (0.28, -0.18, 38.0, 25.0, 7, 0.00, 1.0, "front"),
            (-0.22, -0.28, 50.0, 32.0, 8, 0.03, -1.0, "main"),
            (-0.78, -0.42, 48.0, 30.0, 8, 0.07, 1.0, "main"),
            (-1.34, -0.60, 42.0, 28.0, 7, 0.11, -1.0, "rear"),
            (-1.80, -0.78, 32.0, 24.0, 6, 0.16, 1.0, "rear"),
        ],
        "clod_count": 13,
        "clod_vx": (125.0, 290.0),
        "clod_vy": (120.0, 225.0),
        "clod_gravity": 245.0,
        "wisp_count": 6,
        "wisp_reach": 260.0,
        "bilateral": False,
        "skid_furrow": True,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": None,
    },
    "sacred_ash_dust": {
        "label": "Sacred Ash (Vibhuti) Dust",
        "description": "Feathery consecrated vibhuti ash billows with drifting sandalwood curls and subtle warm-gold sacred motes.",
        "default_species": "nandi",
        "default_gait": "trot",
        "palette": "sacred_ash",
        "base_spread_x": 152.0,
        "base_rise_y": 114.0,
        "stretch_x": 1.10,
        "shear_x": 0.12,
        "lobe_clusters": [
            (-0.14, -0.26, 42.0, 34.0, 8, 0.00, 1.0, "main"),
            (-0.58, -0.58, 46.0, 38.0, 9, 0.06, -1.0, "main"),
            (-1.06, -0.88, 36.0, 30.0, 7, 0.13, 1.0, "rear"),
            (0.20, -0.44, 32.0, 26.0, 7, 0.05, -1.0, "upper"),
        ],
        "clod_count": 6,
        "clod_vx": (52.0, 125.0),
        "clod_vy": (105.0, 168.0),
        "clod_gravity": 140.0,
        "wisp_count": 4,
        "wisp_reach": 175.0,
        "bilateral": False,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 14,
        "wing_wash_maneuver": None,
    },
    "avian_wing_wash": {
        "label": "Avian Wing-Wash Takeoff",
        "description": "Swirling downstroke wind-stream ribbons, dual wingtip vortex curls, feather gusts, and ground-wash dust eddies for Garuda, Hamsa, Mayura, and Uluka takeoffs.",
        "default_species": "garuda",
        "default_gait": "wingbeat",
        "palette": "wing_wash",
        "base_spread_x": 220.0,
        "base_rise_y": 110.0,
        "stretch_x": 1.15,
        "shear_x": 0.10,
        "lobe_clusters": [],
        "clod_count": 0,
        "clod_vx": (0.0, 0.0),
        "clod_vy": (0.0, 0.0),
        "clod_gravity": 180.0,
        "wisp_count": 5,
        "wisp_reach": 240.0,
        "bilateral": True,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": "takeoff",
    },
    "avian_swoop_trail": {
        "label": "Avian Banking Swoop Trail",
        "description": "Long sweeping S-curve slipstream ribbons, helical wingtip vortex spirals, and tumbling feather-gust curls for high-speed avian banking swoops.",
        "default_species": "garuda",
        "default_gait": "dive",
        "palette": "wing_wash",
        "base_spread_x": 260.0,
        "base_rise_y": 110.0,
        "stretch_x": 1.30,
        "shear_x": 0.20,
        "lobe_clusters": [],
        "clod_count": 0,
        "clod_vx": (0.0, 0.0),
        "clod_vy": (0.0, 0.0),
        "clod_gravity": 180.0,
        "wisp_count": 6,
        "wisp_reach": 280.0,
        "bilateral": False,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": "swoop",
    },
    "avian_landing_flare": {
        "label": "Avian Landing Flare",
        "description": "Forward-braking fanned wind-curls pushing downward into a crescent ground-contact dust flare and kicked pebbles during celestial bird landings.",
        "default_species": "hamsa",
        "default_gait": "hover",
        "palette": "wing_wash",
        "base_spread_x": 210.0,
        "base_rise_y": 95.0,
        "stretch_x": 1.18,
        "shear_x": 0.16,
        "lobe_clusters": [],
        "clod_count": 8,
        "clod_vx": (80.0, 195.0),
        "clod_vy": (90.0, 175.0),
        "clod_gravity": 220.0,
        "wisp_count": 5,
        "wisp_reach": 220.0,
        "bilateral": True,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": "landing",
    },
    "cloud_break_mach_ring": {
        "label": "Cloud-Break Mach Ring",
        "description": "Concentric foreshortened warm-ivory, apricot, and gold cloud-piercing Mach rings with swirling vapor curls when Pushpaka Vimana, Garuda, or Hanuman bursts through a cloud layer.",
        "default_species": "garuda",
        "default_gait": "dive",
        "palette": "cloud_break",
        "base_spread_x": 240.0,
        "base_rise_y": 140.0,
        "stretch_x": 1.12,
        "shear_x": 0.10,
        "lobe_clusters": [],
        "clod_count": 0,
        "clod_vx": (0.0, 0.0),
        "clod_vy": (0.0, 0.0),
        "clod_gravity": 180.0,
        "wisp_count": 6,
        "wisp_reach": 240.0,
        "bilateral": True,
        "skid_furrow": False,
        "seismic_rings": False,
        "sacred_motes": 0,
        "wing_wash_maneuver": None,
        "cloud_break_rings": True,
    },
}


# ---------------------------------------------------------------------------
# Comprehensive Directorial & SFX Usage Notes (v41.0.0)
# ---------------------------------------------------------------------------

HOOF_DUST_USAGE_NOTES: Dict[str, Any] = {
    "title": "Aerial Cinema Wing-Wash, Cloud-Break Mach Rings & Hoof/Stomp FX (v85.0.0 — Opacity <= 0.36 Restraint)",
    "opacity_ceiling": MAX_DUST_OPACITY,
    "when_to_use": [
        "Outdoor dirt roads, village lanes, forest trails, and hermitage courtyards during travel or chases.",
        "Kurukshetra and Lanka battlefield charges—galloping horses (Ashva), Nandi charges, and thundering war chariots.",
        "Simha (lion) and Narasimhi bounding pounces, landings, and rapid skid-brake halts.",
        "Airavata and war-elephant heavy stomps, seismic marches, and giant/asura footfalls (with concentric seismic shock rings).",
        "Warrior combat skids, knockback slides, dodge brakes, and sudden momentum halts on dry earth.",
        "Consecrated Shiva/Nandi temple grounds, Rudra Tandava footfalls, or ash-strewn sacred arenas (using sacred_ash_dust).",
        "Celestial avian mounts (Garuda, Hamsa, Mayura, Uluka) during downstroke takeoffs, high-altitude banking swoops, and landing flares (using render_wing_wash_svg across aerial_34, front, 3/4, and side views).",
        "Pushpaka Vimana, Garuda, or Hanuman bursting through cloud decks at supersonic speed (using render_cloud_break_ring_svg or cloud_break_mach_ring preset).",
    ],
    "avoid_when": [
        "Use avian_* wing-wash presets (not dry earthen hoof_gallop_billow) during high-altitude cloud flight with no ground plane.",
        "Indoor polished marble palace floors, Sabha assembly halls, or gold-inlaid throne rooms (except faint feather wind-streams for avian entries).",
        "Water, riverbanks, ocean crossings (Rama Setu wave spray uses water foam FX, not dry earthen dust).",
        "Calm standing dialogue, royal court stillness, or Padmasana / Dhyana meditation shots.",
    ],
    "preset_guide": {
        "hoof_trot_puff": {
            "best_for": "Steady walk, royal procession trot, Ashva/Nandi travel beats, subtle footstep accents.",
            "recommended_scale": "0.65 - 1.00",
            "recommended_intensity": "0.60 - 0.90",
            "phase_window": "Spawn on hoof lift-off (stride phase 0.08-0.18) and age 0.0 -> 1.0 over 10-14 frames at 24fps.",
        },
        "hoof_gallop_billow": {
            "best_for": "Full-speed Nandi/Simha/Ashva gallop, chariot wheel trails, Kurukshetra cavalry charges.",
            "recommended_scale": "0.85 - 1.35",
            "recommended_intensity": "0.85 - 1.20",
            "phase_window": "Spawn per rear/front impact contact; overlap 2-3 staggered puffs (ages 0.15, 0.45, 0.78) for continuous rolling plume.",
        },
        "heavy_stomp_plume": {
            "best_for": "Airavata stomps, giant/Hanuman/Bhima heavy landings, war-elephant charges, Nandi seismic hoof slams.",
            "recommended_scale": "1.00 - 1.60",
            "recommended_intensity": "0.95 - 1.30",
            "phase_window": "Trigger at exact sole-contact frame (phase 0.05); seismic shock rings peak 0.15-0.45, billows dissipate 0.55 -> 1.0.",
        },
        "skid_brake_trail": {
            "best_for": "Simha pounce-halt, warrior knockback skid, chariot sharp turn, defensive brace slide.",
            "recommended_scale": "0.90 - 1.25",
            "recommended_intensity": "0.85 - 1.15",
            "phase_window": "Align direction with slide velocity; peak rooster-tail curl and pebble spray at phase 0.35-0.55.",
        },
        "sacred_ash_dust": {
            "best_for": "Nandi on Kailasha/temple ash grounds, Shiva Tandava footwork, mystic ritual arena steps.",
            "recommended_scale": "0.85 - 1.20",
            "recommended_intensity": "0.75 - 1.05",
            "phase_window": "Longer hang-time (18-24 frames at 24fps) so warm-gold sacred motes drift upward gently.",
        },
        "avian_wing_wash": {
            "best_for": "Garuda, Hamsa, Mayura, and Uluka powerful downstroke takeoffs near earth or temple courtyards.",
            "recommended_scale": "0.85 - 1.35",
            "recommended_intensity": "0.85 - 1.20",
            "phase_window": "Sync phase=0.10 to wing downstroke crest; vortex spirals & ground dust eddy peak at phase 0.35-0.60.",
        },
        "avian_swoop_trail": {
            "best_for": "High-speed banking swoops, aerial dives, and dramatic sky-crossing arcs for Garuda, Hamsa, Mayura, Uluka.",
            "recommended_scale": "0.90 - 1.40",
            "recommended_intensity": "0.80 - 1.15",
            "phase_window": "Loop continuously across phase 0.0 -> 1.0 along flight path; omit ground_y for high-altitude sky shots.",
        },
        "avian_landing_flare": {
            "best_for": "Braking wing-flare touchdown onto earth, mountain ridges, or battlefields with forward wind push and dust crescent.",
            "recommended_scale": "0.90 - 1.30",
            "recommended_intensity": "0.90 - 1.20",
            "phase_window": "Start at final approach (phase 0.05); braking gust & ground-contact dust flare crest at phase 0.40-0.65.",
        },
        "cloud_break_mach_ring": {
            "best_for": "Pushpaka Vimana, Garuda, or Hanuman piercing through cloud layers in aerial_34, front, 3/4, or side views.",
            "recommended_scale": "0.80 - 1.45",
            "recommended_intensity": "0.85 - 1.25",
            "phase_window": "Trigger at cloud-layer breach (phase 0.06); concentric ivory/apricot/gold rings telescope & vapor curls peel outward through phase 0.30-0.78.",
        },
    },
    "avian_species_guide": {
        "garuda": "Grand heroic saffron-gold & parchment vortices, wide 290px wingspan sweep, bold kinetic contour lines.",
        "hamsa": "Graceful silken pearl-parchment laminar wind ribbons and delicate ivory-cream feather curls.",
        "mayura": "Fanned warm-ochre & muted olive-gold tail-plume gusts with rhythmic swirling wind eddies.",
        "uluka": "Velvety wide-arc warm chestnut-parchment slipstream trails with hushed low-turbulence curls.",
    },
    "recommended_sfx": {
        "hoof_trot_puff": [
            "hoof_clip_dirt_soft_0.00s",
            "dry_gravel_brush_0.06s",
        ],
        "hoof_gallop_billow": [
            "hoof_gallop_thud_heavy_0.00s",
            "earth_clod_scatter_0.08s",
            "wind_dust_billow_whoosh_0.16s",
        ],
        "heavy_stomp_plume": [
            "elephant_stomp_sub_thud_0.00s",
            "packed_soil_crunch_0.05s",
            "low_rumble_dust_plume_0.14s",
            "pebble_tumble_settle_0.38s",
        ],
        "skid_brake_trail": [
            "paw_boot_gravel_skid_0.00s",
            "dirt_furrow_scrape_0.08s",
            "dust_tail_hiss_settle_0.28s",
        ],
        "sacred_ash_dust": [
            "barefoot_ash_pat_0.00s",
            "soft_incense_wind_shimmer_0.10s",
            "distant_temple_ghanta_overtone_0.22s",
        ],
        "avian_wing_wash": [
            "great_wing_downstroke_whoosh_0.00s",
            "feather_air_snap_0.08s",
            "ground_dust_swirl_gust_0.18s",
        ],
        "avian_swoop_trail": [
            "high_altitude_wind_shear_0.00s",
            "wingtip_vortex_whistle_0.12s",
        ],
        "avian_landing_flare": [
            "braking_wing_flare_thump_0.00s",
            "talon_earth_touchdown_0.14s",
            "settling_dust_breeze_0.28s",
        ],
        "cloud_break_mach_ring": [
            "cloud_layer_sonic_breach_thump_0.00s",
            "high_altitude_mach_whoosh_0.08s",
            "vapor_ring_shimmer_trail_0.24s",
        ],
    },
    "integration_notes": (
        "Layer far-side hoof dust behind the mount body and near-side hoof dust in front of the mount body "
        "using vahana_motion.animate_quadruped(..., dust=False) so hooves stay crisp while billowing dust wraps "
        "naturally around the legs. For avian mounts, pass vahana_motion.animate_bird(..., wind=False) and layer "
        "render_wing_wash_svg() behind/around the wings with matching view ('aerial_34', 'front', 'three_quarter'/'3/4', 'side') "
        "and species ('garuda', 'hamsa', 'mayura', 'uluka'). Omit ground_y (or pass view='aerial_34') for elevated high-altitude "
        "vapor ribbons and deepened wingtip vortices. Layer render_cloud_break_ring_svg() at the cloud-pierce point for Pushpaka Vimana, "
        "Garuda, or Hanuman supersonic cloud breaks. Match direction=1 for right-moving mounts and direction=-1 for left-moving mounts. "
        "All numeric parameters are NaN/Inf-safe."
    ),
}

USAGE_NOTES = HOOF_DUST_USAGE_NOTES


# ---------------------------------------------------------------------------
# Organic Volumetric Scalloped Cloud-Curl & Painterly Vector Primitives
# ---------------------------------------------------------------------------

def _scalloped_cloud_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    lobes: int,
    seed: int,
    phase: float,
    flatten_bottom: float = 0.24,
    bump_amp: float = 0.22,
    stretch_x: float = 1.0,
    shear_x: float = 0.0,
) -> Tuple[str, List[Tuple[float, float]]]:
    """Build a closed organic multi-lobe scalloped cloud silhouette using cubic Beziers.

    Supports directional velocity stretch (`stretch_x`) and aerodynamic shear (`shear_x`,
    tilting upper lobes backward relative to motion direction) while never emitting
    plain circles or ellipses. Returns (svg_path_d, list_of_lobe_crest_points).
    """
    n = max(5, int(lobes))
    angle_step = (2.0 * math.pi) / n
    rot_offset = (_hash_float(seed, 1) - 0.5) * 0.42 + phase * 0.24
    eff_rx = max(2.0, rx * stretch_x)
    eff_ry = max(2.0, ry)

    def _pt(ang: float, r_mul: float) -> Tuple[float, float]:
        sin_a = math.sin(ang)
        cos_a = math.cos(ang)
        y_mod = 1.0 - flatten_bottom * max(0.0, sin_a)
        dy = sin_a * eff_ry * r_mul * y_mod
        # Upper portions shear gently along wind/trail direction
        dx = cos_a * eff_rx * r_mul + (-dy * shear_x if dy < 0.0 else 0.0)
        return cx + dx, cy + dy

    valleys: List[Tuple[float, float, float]] = []
    for i in range(n):
        ang = rot_offset + i * angle_step
        jitter = 0.84 + 0.30 * _hash_float(seed, 10 + i)
        vx, vy = _pt(ang, jitter * (1.0 - bump_amp * 0.36))
        valleys.append((vx, vy, ang))

    crests: List[Tuple[float, float]] = []
    segs: List[str] = [f"M {valleys[0][0]:.1f},{valleys[0][1]:.1f}"]

    for i in range(n):
        x0, y0, a0 = valleys[i]
        x1, y1, a1 = valleys[(i + 1) % n]
        mid_a = a0 + angle_step * 0.5
        bulge = 1.0 + bump_amp * (0.88 + 0.44 * _hash_float(seed, 40 + i))

        crest_x, crest_y = _pt(mid_a, bulge)
        crests.append((crest_x, crest_y))

        c1_a = a0 + angle_step * 0.25
        c2_a = a0 + angle_step * 0.75
        c1_r = bulge * (0.97 + 0.08 * _hash_float(seed, 70 + i))
        c2_r = bulge * (0.97 + 0.08 * _hash_float(seed, 90 + i))

        c1x, c1y = _pt(c1_a, c1_r)
        c2x, c2y = _pt(c2_a, c2_r)

        segs.append(f"C {c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {x1:.1f},{y1:.1f}")

    segs.append("Z")
    return " ".join(segs), crests


def _sunlit_crescent_rim_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    direction: int,
    seed: int,
    stretch_x: float = 1.0,
    shear_x: float = 0.0,
) -> str:
    """Organic crescent highlight hugging the upper-sunlit scalloped rim of a dust billow
    (replaces detached floating inner oval caps with true volumetric rim lighting)."""
    eff_rx = max(2.0, rx * stretch_x)
    eff_ry = max(2.0, ry)
    # Arc spanning upper-leading crest from ~-155 deg to ~-20 deg
    a_start = -2.68 if direction >= 0 else -2.92
    a_end = -0.26 if direction >= 0 else -0.46
    steps = 5
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / float(steps)
        ang = _lerp(a_start, a_end, t)
        bell = math.sin(t * math.pi)
        bulge_o = 0.92 + 0.14 * _hash_float(seed, 301 + i)
        bulge_i = bulge_o - (0.20 + 0.22 * bell)
        dy_o = math.sin(ang) * eff_ry * bulge_o
        dx_o = math.cos(ang) * eff_rx * bulge_o + (-dy_o * shear_x if dy_o < 0.0 else 0.0)
        dy_i = math.sin(ang) * eff_ry * bulge_i
        dx_i = math.cos(ang) * eff_rx * bulge_i + (-dy_i * shear_x if dy_i < 0.0 else 0.0)
        outer_pts.append((cx + dx_o, cy + dy_o))
        inner_pts.append((cx + dx_i, cy + dy_i))

    segs: List[str] = [f"M {outer_pts[0][0]:.1f},{outer_pts[0][1]:.1f}"]
    for i in range(steps):
        mx = (outer_pts[i][0] + outer_pts[i + 1][0]) * 0.5
        my = (outer_pts[i][1] + outer_pts[i + 1][1]) * 0.5 - eff_ry * 0.09
        segs.append(f"Q {mx:.1f},{my:.1f} {outer_pts[i + 1][0]:.1f},{outer_pts[i + 1][1]:.1f}")
    for i in range(steps - 1, -1, -1):
        mx = (inner_pts[i + 1][0] + inner_pts[i][0]) * 0.5
        my = (inner_pts[i + 1][1] + inner_pts[i][1]) * 0.5 + eff_ry * 0.04
        segs.append(f"Q {mx:.1f},{my:.1f} {inner_pts[i][0]:.1f},{inner_pts[i][1]:.1f}")
    segs.append("Z")
    return " ".join(segs)


def _underside_belly_crescent_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    direction: int,
    seed: int,
    stretch_x: float = 1.0,
) -> str:
    """Integrated lower-rear terracotta/umber belly shadow hugging the bottom contour."""
    eff_rx = max(2.0, rx * stretch_x)
    eff_ry = max(2.0, ry)
    a_start = 0.20 if direction >= 0 else 0.12
    a_end = 2.94 if direction >= 0 else 2.86
    steps = 5
    outer_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / float(steps)
        ang = _lerp(a_start, a_end, t)
        bell = math.sin(t * math.pi)
        y_mod = 1.0 - 0.26 * max(0.0, math.sin(ang))
        bulge_o = 0.90 + 0.12 * _hash_float(seed, 509 + i)
        bulge_i = bulge_o - (0.18 + 0.24 * bell)
        outer_pts.append((cx + math.cos(ang) * eff_rx * bulge_o, cy + math.sin(ang) * eff_ry * bulge_o * y_mod))
        inner_pts.append((cx + math.cos(ang) * eff_rx * bulge_i, cy + math.sin(ang) * eff_ry * bulge_i * y_mod))

    segs: List[str] = [f"M {outer_pts[0][0]:.1f},{outer_pts[0][1]:.1f}"]
    for i in range(steps):
        mx = (outer_pts[i][0] + outer_pts[i + 1][0]) * 0.5
        my = (outer_pts[i][1] + outer_pts[i + 1][1]) * 0.5 + eff_ry * 0.06
        segs.append(f"Q {mx:.1f},{my:.1f} {outer_pts[i + 1][0]:.1f},{outer_pts[i + 1][1]:.1f}")
    for i in range(steps - 1, -1, -1):
        mx = (inner_pts[i + 1][0] + inner_pts[i][0]) * 0.5
        my = (inner_pts[i + 1][1] + inner_pts[i][1]) * 0.5 - eff_ry * 0.05
        segs.append(f"Q {mx:.1f},{my:.1f} {inner_pts[i][0]:.1f},{inner_pts[i][1]:.1f}")
    segs.append("Z")
    return " ".join(segs)


def _crisp_ink_contour_accents(
    crests: List[Tuple[float, float]],
    cx: float,
    cy: float,
    direction: int,
    pal: Dict[str, str],
    opacity: float,
    scale: float,
) -> str:
    """Broken hand-drawn warm-ink (#3a281c) Shin-chan crayon contour accents along
    the leading & upper-rolling billow crests for punchy graphic weight."""
    if len(crests) < 3:
        return ""
    out: List[str] = []
    sw = max(1.15, 2.05 * scale)
    for i, (px, py) in enumerate(crests):
        # Accent upper-leading and lower-outer crests selectively so contour feels hand-inked
        dx = px - cx
        dy = py - cy
        is_leading = (dx * direction > -4.0 * scale and dy < 4.0 * scale)
        is_outer_curl = (i % 2 == 0 and dy < 10.0 * scale)
        if not (is_leading or is_outer_curl):
            continue
        nx, ny = crests[(i + 1) % len(crests)]
        # Short broken arc spanning 45% toward next crest
        ex = _lerp(px, nx, 0.44)
        ey = _lerp(py, ny, 0.44)
        mx = (px + ex) * 0.5 + (dx * 0.09)
        my = (py + ey) * 0.5 + (dy * 0.09)
        out.append(
            f'<path d="M {px:.1f},{py:.1f} Q {mx:.1f},{my:.1f} {ex:.1f},{ey:.1f}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{sw:.2f}" '
            f'stroke-linecap="round" opacity="{opacity * 0.68:.3f}"/>'
        )
    return "".join(out)


def _inner_crayon_curls(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    spin_dir: float,
    seed: int,
    pal: Dict[str, str],
    opacity: float,
    scale: float,
) -> str:
    """Hand-drawn warm-crayon inner spiral curl lines and broken dry-brush strokes."""
    out: List[str] = []
    r1 = min(rx, ry) * 0.48
    s = 1.0 if spin_dir >= 0 else -1.0
    ang0 = -0.55 + (_hash_float(seed, 121) - 0.5) * 0.6
    pts: List[Tuple[float, float]] = []
    for k in range(7):
        t = k / 6.0
        a = ang0 + s * t * 3.95
        rad = r1 * (1.0 - 0.68 * t)
        px = cx + math.cos(a) * rad * 1.15
        py = cy + math.sin(a) * rad * 0.84
        pts.append((px, py))

    curl_d = (
        f"M {pts[0][0]:.1f},{pts[0][1]:.1f} "
        f"Q {pts[1][0]:.1f},{pts[1][1]:.1f} {pts[2][0]:.1f},{pts[2][1]:.1f} "
        f"Q {pts[3][0]:.1f},{pts[3][1]:.1f} {pts[4][0]:.1f},{pts[4][1]:.1f} "
        f"Q {pts[5][0]:.1f},{pts[5][1]:.1f} {pts[6][0]:.1f},{pts[6][1]:.1f}"
    )
    sw_main = max(1.25, 2.35 * scale)
    out.append(
        f'<path d="{curl_d}" fill="none" stroke="{pal["umber"]}" '
        f'stroke-width="{sw_main:.2f}" stroke-linecap="round" '
        f'opacity="{opacity * 0.78:.3f}"/>'
    )

    ox = cx - s * rx * 0.28
    oy = cy - ry * 0.12
    r2 = min(rx, ry) * 0.29
    h0x, h0y = ox - s * r2 * 0.85, oy + r2 * 0.35
    h1x, h1y = ox - s * r2 * 0.15, oy - r2 * 0.85
    h2x, h2y = ox + s * r2 * 0.65, oy - r2 * 0.10
    h3x, h3y = ox + s * r2 * 0.25, oy + r2 * 0.42
    hook_d = (
        f"M {h0x:.1f},{h0y:.1f} "
        f"C {h1x:.1f},{h1y:.1f} {h2x:.1f},{h2y:.1f} {h3x:.1f},{h3y:.1f}"
    )
    out.append(
        f'<path d="{hook_d}" fill="none" stroke="{pal["ink"]}" '
        f'stroke-width="{max(1.0, 1.65 * scale):.2f}" stroke-linecap="round" '
        f'opacity="{opacity * 0.56:.3f}"/>'
    )

    for g in range(3):
        gx = cx + (_hash_float(seed, 160 + g) - 0.5) * rx * 1.12
        gy = cy + (0.06 + _hash_float(seed, 170 + g) * 0.42) * ry
        glen = (6.0 + 8.5 * _hash_float(seed, 180 + g)) * scale
        gang = -0.22 + 0.44 * _hash_float(seed, 190 + g)
        gx2 = gx + math.cos(gang) * glen
        gy2 = gy + math.sin(gang) * glen
        out.append(
            f'<path d="M {gx:.1f},{gy:.1f} Q {(gx+gx2)*0.5:.1f},{(gy+gy2)*0.5 - 1.8*scale:.1f} '
            f'{gx2:.1f},{gy2:.1f}" fill="none" stroke="{pal["terracotta"]}" '
            f'stroke-width="{max(0.9, 1.45 * scale):.2f}" stroke-linecap="round" '
            f'opacity="{opacity * 0.56:.3f}"/>'
        )

    return "".join(out)


def _gravel_clod_path(cx: float, cy: float, r: float, rot: float, seed: int) -> str:
    """Organic irregular angular pebble / soil clod polygon (never a circle)."""
    verts = 5 + (seed % 2)
    pts: List[str] = []
    for i in range(verts):
        ang = rot + (2.0 * math.pi * i) / verts + (_hash_float(seed, 210 + i) - 0.5) * 0.35
        rad = r * (0.68 + 0.52 * _hash_float(seed, 230 + i))
        px = cx + math.cos(ang) * rad
        py = cy + math.sin(ang) * rad * 0.82
        pts.append(f"{px:.1f},{py:.1f}")
    return f"M {pts[0]} L " + " L ".join(pts[1:]) + " Z"


def _tapered_ribbon_path(
    pts: List[Tuple[float, float]],
    half_widths: List[float],
) -> str:
    """Build a smooth closed variable-width tapered ribbon polygon along a polyline."""
    n = len(pts)
    if n < 2:
        return ""
    left_edge: List[Tuple[float, float]] = []
    right_edge: List[Tuple[float, float]] = []
    for i in range(n):
        px, py = pts[i]
        if i == 0:
            tx, ty = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            tx, ty = px - pts[n - 2][0], py - pts[n - 2][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        mag = math.hypot(tx, ty)
        if mag < 1e-5:
            nx, ny = 0.0, -1.0
        else:
            nx, ny = -ty / mag, tx / mag
        hw = max(0.25, half_widths[i])
        left_edge.append((px + nx * hw, py + ny * hw))
        right_edge.append((px - nx * hw, py - ny * hw))

    segs: List[str] = [f"M {left_edge[0][0]:.1f},{left_edge[0][1]:.1f}"]
    for i in range(n - 1):
        mx = (left_edge[i][0] + left_edge[i + 1][0]) * 0.5
        my = (left_edge[i][1] + left_edge[i + 1][1]) * 0.5
        segs.append(f"Q {left_edge[i][0]:.1f},{left_edge[i][1]:.1f} {mx:.1f},{my:.1f}")
    segs.append(f"L {left_edge[-1][0]:.1f},{left_edge[-1][1]:.1f}")
    segs.append(f"L {right_edge[-1][0]:.1f},{right_edge[-1][1]:.1f}")
    for i in range(n - 1, 0, -1):
        mx = (right_edge[i][0] + right_edge[i - 1][0]) * 0.5
        my = (right_edge[i][1] + right_edge[i - 1][1]) * 0.5
        segs.append(f"Q {right_edge[i][0]:.1f},{right_edge[i][1]:.1f} {mx:.1f},{my:.1f}")
    segs.append(f"L {right_edge[0][0]:.1f},{right_edge[0][1]:.1f} Z")
    return " ".join(segs)


def _ground_haze_smear(
    x: float,
    y: float,
    rx: float,
    ry: float,
    direction: int,
    seed: int,
    pal: Dict[str, str],
    opacity: float,
) -> str:
    """Organic ground-contact earthen haze & shadow smear (scalloped ribbon, not an ellipse)."""
    d, _ = _scalloped_cloud_path(
        x - direction * rx * 0.22,
        y + ry * 0.12,
        rx,
        ry,
        lobes=7,
        seed=seed + 777,
        phase=0.0,
        flatten_bottom=0.58,
        bump_amp=0.14,
    )
    return f'<path d="{d}" fill="{pal["umber"]}" opacity="{opacity:.3f}"/>'


def _base_plume_bridge_svg(
    x: float,
    y: float,
    drift_x: float,
    rise_y: float,
    direction: int,
    bilateral: bool,
    scale: float,
    pal: Dict[str, str],
    opacity: float,
    seed: int,
) -> str:
    """Unified ground-hugging billowing earth-plume bridge that fuses individual dust puffs
    into one cohesive, surging volumetric cloud mass."""
    if bilateral:
        bx = x
        brx = max(36.0 * scale, drift_x * 0.92)
    else:
        bx = x - direction * drift_x * 0.42
        brx = max(32.0 * scale, drift_x * 0.72)
    by = y - max(10.0 * scale, rise_y * 0.16)
    bry = max(14.0 * scale, rise_y * 0.26)
    d, _ = _scalloped_cloud_path(
        bx, by, brx, bry, lobes=8, seed=seed + 221, phase=0.18,
        flatten_bottom=0.62, bump_amp=0.18, stretch_x=1.08,
    )
    return (
        f'<path d="{d}" fill="{pal["ochre"]}" stroke="{pal["terracotta"]}" '
        f'stroke-width="{max(1.0, 1.6 * scale):.2f}" opacity="{opacity * 0.62:.3f}"/>'
    )


def _seismic_stomp_rings_svg(
    x: float,
    y: float,
    phase: float,
    scale: float,
    pal: Dict[str, str],
    opacity: float,
    view: str,
    seed: int,
) -> str:
    """Perspective-foreshortened seismic shockwave rings, ground-hugging dust ripples,
    and radial earthen fracture cracks for Airavata/Nandi heavy stomps."""
    out: List[str] = []
    exp = _ease_out_cubic(phase)
    # Perspective aspect ratio: front view sees wider circular floor, side view foreshortened
    y_squash = 0.27 if view == "front" else (0.24 if view == "three_quarter" else 0.19)

    # 1. Ground-impact compression crater shadow
    crater_rx = (44.0 + 38.0 * exp) * scale
    crater_ry = crater_rx * y_squash
    crater_d, _ = _scalloped_cloud_path(
        x, y + 2.0 * scale, crater_rx, crater_ry, lobes=7, seed=seed + 901,
        phase=0.0, flatten_bottom=0.25, bump_amp=0.12,
    )
    out.append(f'<path d="{crater_d}" fill="{pal["umber"]}" opacity="{opacity * 0.42:.3f}"/>')

    # 2. Concentric expanding seismic shockwave rings (outer earthen wave + inner ink shock arc)
    ring_specs = [
        (1.00, 0.00, pal["terracotta"], pal["parchment"], 5.8, 0.76),
        (0.68, 0.05, pal["umber"], pal["sandstone"], 3.8, 0.84),
        (0.40, 0.10, pal["ink"], pal["ochre"], 2.2, 0.72),
    ]
    for r_idx, (r_mult, delay, col_outer, col_hi, base_sw, r_op) in enumerate(ring_specs):
        lph = _clamp((phase - delay) / max(0.25, 1.0 - delay), 0.0, 1.0)
        if lph <= 0.01:
            continue
        lexp = _ease_out_cubic(lph)
        rx = (52.0 + 178.0 * lexp) * r_mult * scale
        ry = rx * y_squash
        sw = max(1.1, base_sw * scale * (1.0 - 0.35 * lph))
        ring_op = opacity * r_op * (1.0 - 0.45 * lph)

        # Build broken scalloped perspective ring using front & back arcs so it feels hand-drawn
        pts_front: List[Tuple[float, float]] = []
        pts_back: List[Tuple[float, float]] = []
        steps = 12
        for k in range(steps + 1):
            t = k / float(steps)
            ang_f = _lerp(0.06, math.pi - 0.06, t)
            ang_b = _lerp(math.pi + 0.14, 2.0 * math.pi - 0.14, t)
            jit_f = 0.94 + 0.12 * _hash_float(seed + r_idx * 31, 40 + k)
            jit_b = 0.94 + 0.12 * _hash_float(seed + r_idx * 37, 70 + k)
            pts_front.append((x + math.cos(ang_f) * rx * jit_f, y + math.sin(ang_f) * ry * jit_f))
            pts_back.append((x + math.cos(ang_b) * rx * jit_b, y + math.sin(ang_b) * ry * jit_b))

        def _arc_path(pts: List[Tuple[float, float]]) -> str:
            s_parts = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
            for j in range(len(pts) - 1):
                mx = (pts[j][0] + pts[j + 1][0]) * 0.5
                my = (pts[j][1] + pts[j + 1][1]) * 0.5
                s_parts.append(f"Q {pts[j][0]:.1f},{pts[j][1]:.1f} {mx:.1f},{my:.1f}")
            s_parts.append(f"L {pts[-1][0]:.1f},{pts[-1][1]:.1f}")
            return " ".join(s_parts)

        df = _arc_path(pts_front)
        db = _arc_path(pts_back)
        # Back shock arc (softer)
        out.append(
            f'<path d="{db}" fill="none" stroke="{col_outer}" stroke-width="{sw * 0.72:.2f}" '
            f'stroke-linecap="round" opacity="{ring_op * 0.58:.3f}"/>'
        )
        # Front shock arc (bold earthen shadow + sunlit crest)
        out.append(
            f'<path d="{df}" fill="none" stroke="{col_outer}" stroke-width="{sw:.2f}" '
            f'stroke-linecap="round" opacity="{ring_op:.3f}"/>'
        )
        out.append(
            f'<path d="{df}" transform="translate(0,{-1.6 * scale:.2f})" fill="none" '
            f'stroke="{col_hi}" stroke-width="{max(0.9, sw * 0.48):.2f}" '
            f'stroke-linecap="round" opacity="{ring_op * 0.85:.3f}"/>'
        )

    # 3. Radial seismic ground-fracture crack lines
    crack_count = 8
    crack_grow = _ease_out_quad(_clamp(phase * 1.4, 0.0, 1.0))
    for i in range(crack_count):
        ang = (2.0 * math.pi * i) / crack_count + (_hash_float(seed, 940 + i) - 0.5) * 0.28
        r0 = (16.0 + 10.0 * _hash_float(seed, 950 + i)) * scale
        r1 = (58.0 + 96.0 * crack_grow * (0.7 + 0.5 * _hash_float(seed, 960 + i))) * scale
        rm = (r0 + r1) * 0.52
        ang_m = ang + (_hash_float(seed, 970 + i) - 0.5) * 0.16
        x0, y0 = x + math.cos(ang) * r0, y + math.sin(ang) * r0 * y_squash
        xm, ym = x + math.cos(ang_m) * rm, y + math.sin(ang_m) * rm * y_squash
        x1, y1 = x + math.cos(ang) * r1, y + math.sin(ang) * r1 * y_squash
        out.append(
            f'<path d="M {x0:.1f},{y0:.1f} L {xm:.1f},{ym:.1f} L {x1:.1f},{y1:.1f}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{max(1.0, 1.9 * scale):.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity * 0.64:.3f}"/>'
        )
    return "".join(out)


def _skid_furrow_svg(
    x: float,
    y: float,
    phase: float,
    direction: int,
    scale: float,
    pal: Dict[str, str],
    opacity: float,
) -> str:
    """Gouged earthen skid-brake groove + forward-piled dirt lip."""
    grow = _ease_out_cubic(_clamp(phase * 1.6, 0.0, 1.0))
    length = (105.0 + 185.0 * grow) * scale
    tail_x = x - direction * length
    out: List[str] = []

    d_groove = (
        f"M {x + direction * 20.0 * scale:.1f},{y + 1.5 * scale:.1f} "
        f"Q {x - direction * length * 0.45:.1f},{y + 11.0 * scale:.1f} "
        f"{tail_x:.1f},{y + 2.0 * scale:.1f} "
        f"Q {x - direction * length * 0.48:.1f},{y - 4.0 * scale:.1f} "
        f"{x + direction * 20.0 * scale:.1f},{y + 1.5 * scale:.1f} Z"
    )
    out.append(f'<path d="{d_groove}" fill="{pal["umber"]}" opacity="{opacity * 0.72:.3f}"/>')

    for k, dy in enumerate((-3.4, 2.6, 7.2)):
        sx0 = x + direction * (14.0 - k * 5.0) * scale
        sx1 = x - direction * length * (0.98 - k * 0.12)
        out.append(
            f'<path d="M {sx0:.1f},{y + dy * scale:.1f} '
            f'Q {(sx0 + sx1) * 0.5:.1f},{y + (dy + 2.4) * scale:.1f} '
            f'{sx1:.1f},{y + (dy - 1.0) * scale:.1f}" '
            f'fill="none" stroke="{pal["ink"]}" stroke-width="{max(1.2, (2.7 - k * 0.45) * scale):.2f}" '
            f'stroke-linecap="round" opacity="{opacity * (0.68 - k * 0.11):.3f}"/>'
        )

    berm_d, _ = _scalloped_cloud_path(
        x + direction * 24.0 * scale,
        y - 6.0 * scale,
        22.0 * scale * (0.65 + 0.35 * grow),
        12.5 * scale * (0.65 + 0.35 * grow),
        lobes=5,
        seed=911,
        phase=phase,
        flatten_bottom=0.65,
        bump_amp=0.22,
    )
    out.append(
        f'<path d="{berm_d}" fill="{pal["terracotta"]}" stroke="{pal["ink"]}" '
        f'stroke-width="{max(1.0, 1.55 * scale):.2f}" opacity="{opacity * 0.90:.3f}"/>'
    )
    return "".join(out)


def _wind_drag_wisps_svg(
    x: float,
    y: float,
    phase: float,
    direction: int,
    scale: float,
    spec: Dict[str, Any],
    pal: Dict[str, str],
    opacity: float,
    view: str,
    seed: int,
) -> str:
    """Tapered variable-width directional wind-drag dust ribbons & curled trailing wisps."""
    out: List[str] = []
    wisp_count = int(spec["wisp_count"])
    reach = float(spec["wisp_reach"]) * scale
    bilateral = bool(spec["bilateral"]) or (view == "front")
    expand = _ease_out_quad(phase)

    for i in range(wisp_count):
        if bilateral:
            wdir = -1 if (i % 2 == 0) else 1
        else:
            wdir = -direction
            if view == "three_quarter" and i == wisp_count - 1:
                wdir = direction

        y_off = -(18.0 + i * 19.0 + expand * (24.0 + i * 11.0)) * scale
        start_x = x + wdir * (10.0 + i * 13.0 + expand * 16.0) * scale
        len_x = reach * (0.50 + 0.64 * expand) * (0.76 + 0.32 * _hash_float(seed, 310 + i))

        # Sample smooth curled S-curve for tapered ribbon
        pts: List[Tuple[float, float]] = []
        hws: List[float] = []
        max_hw = max(1.6, (4.8 - i * 0.42) * scale * (1.0 - 0.25 * phase))
        samples = 7
        amp_y = (12.0 + 13.0 * _hash_float(seed, 320 + i)) * scale
        for k in range(samples):
            t = k / float(samples - 1)
            px = start_x + wdir * len_x * t
            # S-curve lifting into an upward curl tip at the end
            py = y + y_off - math.sin(t * math.pi) * amp_y - (t ** 2.2) * (14.0 + 8.0 * expand) * scale
            if k == samples - 1:
                px -= wdir * (10.0 + 7.0 * expand) * scale
                py -= (6.0 + 5.0 * expand) * scale
            pts.append((px, py))
            # Taper: medium-thin start -> thick belly -> whip-sharp tip
            hw = max_hw * (0.28 + 0.85 * math.sin(t * math.pi)) * (1.0 - 0.55 * t)
            hws.append(hw)

        rib_d = _tapered_ribbon_path(pts, hws)
        col = pal["parchment"] if (i % 2 == 0) else pal["sandstone"]
        out.append(
            f'<path d="{rib_d}" fill="{col}" stroke="{pal["umber"]}" '
            f'stroke-width="{max(0.85, 1.25 * scale):.2f}" stroke-linejoin="round" '
            f'opacity="{opacity * (0.88 - i * 0.06):.3f}"/>'
        )
    return "".join(out)


def _gravel_parabola_clods_svg(
    x: float,
    y: float,
    phase: float,
    direction: int,
    scale: float,
    spec: Dict[str, Any],
    pal: Dict[str, str],
    opacity: float,
    view: str,
    seed: int,
) -> str:
    """Angular gravel/soil clods arcing along true gravity parabolas with kinetic
    parabolic motion-streak trails and secondary micro-pebble spray."""
    out: List[str] = []
    count = int(spec["clod_count"])
    if count <= 0:
        return ""
    vx_lo, vx_hi = spec["clod_vx"]
    vy_lo, vy_hi = spec["clod_vy"]
    g = float(spec["clod_gravity"])
    bilateral = bool(spec["bilateral"]) or (view == "front")

    for i in range(count):
        if bilateral:
            cdir = -1 if (i % 2 == 0) else 1
        elif view == "three_quarter" and (i % 4 == 3):
            cdir = direction
        else:
            cdir = -direction

        t_delay = 0.022 * (i % 4)
        t = _clamp((phase - t_delay) / max(0.25, 1.0 - t_delay), 0.0, 1.0)
        if t <= 0.005:
            continue

        vx = _lerp(vx_lo, vx_hi, _hash_float(seed, 410 + i)) * scale
        vy = _lerp(vy_lo, vy_hi, _hash_float(seed, 430 + i)) * scale
        if view == "front":
            vx *= 0.92
            vy *= 1.14

        x_jit = 8.0 * scale * _hash_float(seed, 450 + i)

        def _pos_at(tt: float) -> Tuple[float, float]:
            px_t = x + cdir * (vx * tt + x_jit)
            py_t = y - (vy * tt - 0.5 * g * scale * (tt * tt))
            if py_t > y + 3.0 * scale:
                py_t = y + 3.0 * scale
            return px_t, py_t

        px, py = _pos_at(t)
        landed = py >= y + 2.8 * scale

        # Parabolic motion-streak arc tracing behind airborne clods
        if not landed and t > 0.08:
            t0 = max(0.0, t - 0.24)
            tm = (t0 + t) * 0.5
            sx0, sy0 = _pos_at(t0)
            sxm, sym = _pos_at(tm)
            trail_d = f"M {sx0:.1f},{sy0:.1f} Q {sxm:.1f},{sym:.1f} {px:.1f},{py:.1f}"
            out.append(
                f'<path d="{trail_d}" fill="none" stroke="{pal["umber"]}" '
                f'stroke-width="{max(0.85, 1.45 * scale):.2f}" stroke-linecap="round" '
                f'opacity="{opacity * 0.44 * (1.0 - 0.35 * t):.3f}"/>'
            )

        clod_r = (3.2 + 4.4 * _hash_float(seed, 470 + i)) * scale
        rot = t * (4.8 + 5.2 * _hash_float(seed, 490 + i)) * cdir
        clod_op = opacity * (0.55 if landed else 0.96) * (1.0 - 0.25 * t)

        d = _gravel_clod_path(px, py, clod_r, rot, seed + 500 + i * 7)
        fill_col = pal["umber"] if (i % 3 == 0) else (pal["terracotta"] if i % 3 == 1 else pal["ink"])
        out.append(
            f'<path d="{d}" fill="{fill_col}" stroke="{pal["ink"]}" '
            f'stroke-width="{max(0.75, 1.05 * scale):.2f}" opacity="{clod_op:.3f}"/>'
        )
        if not landed and clod_r >= 3.4 * scale:
            hd = _gravel_clod_path(
                px + direction * clod_r * 0.24,
                py - clod_r * 0.24,
                clod_r * 0.44,
                rot,
                seed + 610 + i,
            )
            out.append(f'<path d="{hd}" fill="{pal["sandstone"]}" opacity="{clod_op * 0.85:.3f}"/>')
        # v85.0.0 kicked-up micro-pebble motes trailing along the gravity parabola
        if not landed and t > 0.05:
            for m_k in range(2):
                tm = max(0.01, t - (0.07 + 0.08 * m_k))
                mx, my = _pos_at(tm)
                mx += cdir * (m_k + 1) * 4.5 * scale * (_hash_float(seed, 650 + i * 3 + m_k) - 0.5)
                my -= (2.5 + 3.8 * _hash_float(seed, 680 + i * 3 + m_k)) * scale
                mr = max(1.1, (1.45 + 1.15 * _hash_float(seed, 710 + i * 3 + m_k)) * scale * (1.0 - 0.32 * t))
                m_col = pal["terracotta"] if m_k == 0 else pal["umber"]
                out.append(
                    f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.2f}" '
                    f'fill="{m_col}" opacity="{min(MAX_DUST_OPACITY, clod_op * (0.92 - 0.18 * m_k)):.3f}"/>'
                )

    return "".join(out)


def _sacred_ash_motes_svg(
    x: float,
    y: float,
    phase: float,
    direction: int,
    scale: float,
    count: int,
    pal: Dict[str, str],
    opacity: float,
    seed: int,
) -> str:
    """Gentle rising warm-gold & vibhuti sacred motes for sacred_ash_dust."""
    if count <= 0:
        return ""
    out: List[str] = []
    rise = _ease_out_quad(phase)
    for i in range(count):
        drift_x = -direction * (10.0 + 135.0 * _hash_float(seed, 810 + i)) * scale * (0.35 + 0.70 * rise)
        sway = math.sin(phase * 5.0 + i * 1.3) * 10.0 * scale
        drift_y = -(36.0 + 125.0 * _hash_float(seed, 830 + i)) * scale * (0.30 + 0.85 * rise)
        mx = x + drift_x + sway
        my = y + drift_y
        r = (2.8 + 3.4 * _hash_float(seed, 850 + i)) * scale * (1.0 - 0.22 * phase)
        d = (
            f"M {mx:.1f},{my - r * 1.55:.1f} "
            f"Q {mx + r * 0.28:.1f},{my - r * 0.28:.1f} {mx + r * 1.35:.1f},{my:.1f} "
            f"Q {mx + r * 0.28:.1f},{my + r * 0.28:.1f} {mx:.1f},{my + r * 1.55:.1f} "
            f"Q {mx - r * 0.28:.1f},{my + r * 0.28:.1f} {mx - r * 1.35:.1f},{my:.1f} "
            f"Q {mx - r * 0.28:.1f},{my - r * 0.28:.1f} {mx:.1f},{my - r * 1.55:.1f} Z"
        )
        mcol = pal.get("mote_hi", "#f2cf7e") if (i % 2 == 0) else pal.get("mote_core", "#d99f44")
        twinkle = 0.65 + 0.35 * math.sin(phase * 7.0 + i * 2.1)
        out.append(
            f'<path d="{d}" fill="{mcol}" stroke="{pal["umber"]}" '
            f'stroke-width="{max(0.5, 0.7 * scale):.2f}" opacity="{opacity * twinkle * 0.92:.3f}"/>'
        )
    return "".join(out)


# ---------------------------------------------------------------------------
# Avian Wing-Wash Wind-Stream Trails & High-Altitude Slipstreams
# (Garuda, Hamsa, Mayura, Uluka — aerial_34, front, 3/4, side)
# ---------------------------------------------------------------------------

def _vortex_spiral_svg(
    cx: float,
    cy: float,
    radius: float,
    spin: float,
    phase: float,
    sp_spec: Dict[str, Any],
    scale: float,
    opacity: float,
    high_altitude: bool = False,
) -> str:
    """Hand-drawn multi-strand warm-crayon wingtip vortex spiral curl with
    luminous ivory/apricot outer vapor band, counter-wound inner spiral, and
    crisp warm-ink Shin-chan kinetic contour accents."""
    out: List[str] = []
    steps = 18
    ang_offset = phase * 3.1 * spin
    ell_x = 1.22 if high_altitude else 1.15
    ell_y = 0.72 if high_altitude else 0.78

    # 1. Outer luminous warm-ivory / apricot swirling vapor band (gives volumetric air depth)
    pts_outer: List[Tuple[float, float]] = []
    hws_outer: List[float] = []
    for k in range(steps):
        t = k / float(steps - 1)
        ang = ang_offset + spin * t * (2.85 * math.pi)
        r = radius * (1.06 - 0.80 * t)
        pts_outer.append((cx + math.cos(ang) * r * ell_x, cy + math.sin(ang) * r * ell_y))
        peak_hw = (6.4 if high_altitude else 4.8) * scale
        hws_outer.append(max(0.65, peak_hw * math.sin(t * math.pi) * (1.0 - 0.30 * t)))

    d_outer = _tapered_ribbon_path(pts_outer, hws_outer)
    out.append(
        f'<path d="{d_outer}" fill="{WING_WASH_PALETTE["ivory"]}" stroke="{sp_spec["ribbon_edge"]}" '
        f'stroke-width="{max(0.95, 1.35 * scale):.2f}" opacity="{opacity * 0.88:.3f}"/>'
    )

    # 2. Counter-offset warm-apricot / golden inner slipstream strand
    pts_inner: List[Tuple[float, float]] = []
    hws_inner: List[float] = []
    for k in range(steps - 3):
        t = k / float(steps - 4)
        ang = ang_offset + math.pi * 0.82 * spin + spin * t * (2.35 * math.pi)
        r = radius * (0.80 - 0.66 * t)
        pts_inner.append((cx + math.cos(ang) * r * ell_x, cy + math.sin(ang) * r * ell_y))
        peak_hw2 = (4.0 if high_altitude else 3.0) * scale
        hws_inner.append(max(0.5, peak_hw2 * math.sin(t * math.pi) * (1.0 - 0.25 * t)))

    d_inner = _tapered_ribbon_path(pts_inner, hws_inner)
    inner_col = WING_WASH_PALETTE["apricot"] if high_altitude else sp_spec["ribbon_mid"]
    out.append(
        f'<path d="{d_inner}" fill="{inner_col}" stroke="{WING_WASH_PALETTE["gold_mid"]}" '
        f'stroke-width="{max(0.75, 1.05 * scale):.2f}" opacity="{opacity * 0.78:.3f}"/>'
    )

    # 3. Crisp warm-ink outer kinetic contour + tight inner eye curl
    ink_pts = pts_outer[:8]
    ink_d = f"M {ink_pts[0][0]:.1f},{ink_pts[0][1]:.1f}"
    for j in range(1, len(ink_pts) - 1, 2):
        ink_d += f" Q {ink_pts[j][0]:.1f},{ink_pts[j][1]:.1f} {ink_pts[j + 1][0]:.1f},{ink_pts[j + 1][1]:.1f}"
    out.append(
        f'<path d="{ink_d}" fill="none" stroke="{WING_WASH_PALETTE["ink"]}" '
        f'stroke-width="{max(1.0, 1.65 * scale):.2f}" stroke-linecap="round" '
        f'opacity="{opacity * 0.56:.3f}"/>'
    )

    # 4. High-altitude trailing vapor curl flick peeling off outer rim
    if high_altitude and len(pts_outer) >= 4:
        tx0, ty0 = pts_outer[1]
        tx1 = tx0 + math.cos(ang_offset - spin * 0.7) * radius * 0.62
        ty1 = ty0 + math.sin(ang_offset - spin * 0.7) * radius * 0.36
        tx2 = tx1 + math.cos(ang_offset - spin * 1.1) * radius * 0.44
        ty2 = ty1 + math.sin(ang_offset - spin * 1.1) * radius * 0.22
        out.append(
            f'<path d="M {tx0:.1f},{ty0:.1f} Q {tx1:.1f},{ty1:.1f} {tx2:.1f},{ty2:.1f}" '
            f'fill="none" stroke="{WING_WASH_PALETTE["gold_hi"]}" '
            f'stroke-width="{max(1.3, 2.3 * scale):.2f}" stroke-linecap="round" '
            f'opacity="{opacity * 0.74:.3f}"/>'
        )
    return "".join(out)


def _feather_gust_curl_svg(
    fx: float,
    fy: float,
    angle_deg: float,
    length: float,
    sp_spec: Dict[str, Any],
    scale: float,
    opacity: float,
    high_altitude: bool = False,
) -> str:
    """Stylized warm-crayon feather tumbling in a wing-wash slipstream with
    sweeping tapered feather-gust arc ribbon and golden air-shimmer."""
    L = max(8.0, length)
    w = L * 0.30
    vane_d = (
        f"M {-L * 0.55:.1f},0.0 "
        f"C {-L * 0.20:.1f},{-w:.1f} {L * 0.26:.1f},{-w * 0.92:.1f} {L * 0.52:.1f},0.0 "
        f"C {L * 0.24:.1f},{w * 0.88:.1f} {-L * 0.18:.1f},{w * 0.82:.1f} {-L * 0.55:.1f},0.0 Z"
    )
    tip_d = (
        f"M {L * 0.08:.1f},{-w * 0.65:.1f} "
        f"Q {L * 0.34:.1f},{-w * 0.50:.1f} {L * 0.52:.1f},0.0 "
        f"Q {L * 0.32:.1f},{w * 0.52:.1f} {L * 0.08:.1f},{w * 0.62:.1f} Z"
    )
    rachis_d = f"M {-L * 0.68:.1f},0.0 Q 0.0,{-w * 0.12:.1f} {L * 0.44:.1f},0.0"

    # Sweeping tapered gust-arc ribbon behind the feather
    arc_len = L * (2.65 if high_altitude else 2.05)
    gust_pts = [
        (-L * 0.58, w * 0.25),
        (-L * 0.58 - arc_len * 0.32, w * 0.68),
        (-L * 0.58 - arc_len * 0.68, w * 0.12),
        (-L * 0.58 - arc_len, -w * 1.15),
    ]
    gust_hws = [max(0.6, 1.5 * scale), max(1.2, 3.0 * scale), max(0.9, 2.2 * scale), 0.35]
    gust_rib_d = _tapered_ribbon_path(gust_pts, gust_hws)
    gust_shimmer = (
        f"M {-L * 0.62:.1f},{-w * 0.45:.1f} "
        f"Q {-L * 1.35:.1f},{-w * 0.95:.1f} {-L * 2.15:.1f},{-w * 0.18:.1f}"
    )

    return (
        f'<g transform="translate({fx:.1f},{fy:.1f}) rotate({angle_deg:.1f})" opacity="{opacity:.3f}">'
        f'<path d="{gust_rib_d}" fill="{WING_WASH_PALETTE["ivory"]}" stroke="{sp_spec["ribbon_edge"]}" '
        f'stroke-width="{max(0.7, 1.0 * scale):.2f}" opacity="0.82"/>'
        f'<path d="{gust_shimmer}" fill="none" stroke="{WING_WASH_PALETTE["gold_hi"]}" '
        f'stroke-width="{max(1.0, 1.65 * scale):.2f}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{vane_d}" fill="{sp_spec["feather_fill"]}" stroke="{WING_WASH_PALETTE["ink"]}" '
        f'stroke-width="{max(0.85, 1.25 * scale):.2f}" stroke-linejoin="round"/>'
        f'<path d="{tip_d}" fill="{sp_spec["feather_tip"]}" opacity="0.90"/>'
        f'<path d="{rachis_d}" fill="none" stroke="{WING_WASH_PALETTE["parchment"]}" '
        f'stroke-width="{max(0.7, 1.05 * scale):.2f}" stroke-linecap="round"/>'
        f'</g>'
    )


def _altitude_vapor_ribbons_svg(
    cx: float,
    cy: float,
    span: float,
    phase: float,
    d_sign: int,
    vw: str,
    man: str,
    sp_spec: Dict[str, Any],
    sc: float,
    opacity: float,
    gid: str,
    seed: int,
) -> str:
    """Luminous high-altitude slipstream vapor ribbons & golden sonic filaments
    streaming off wingtips and trailing edges in elevated sky views."""
    out: List[str] = []
    exp = _ease_out_cubic(phase)
    trail_dir = -d_sign

    if vw == "front":
        # Symmetrical high-altitude wingtip contrail arcs sweeping outward & curling upward
        for side_s in (-1, 1):
            for band in range(2):
                pts: List[Tuple[float, float]] = []
                hws: List[float] = []
                x0 = cx + side_s * span * (0.44 + band * 0.08)
                y0 = cy - (18.0 - band * 24.0) * sc
                reach_x = span * (0.34 + 0.24 * exp)
                drop_y = (58.0 + 34.0 * exp - band * 16.0) * sc
                samples = 9
                for k in range(samples):
                    t = k / float(samples - 1)
                    px = x0 + side_s * reach_x * (t ** 0.85)
                    curl_y = max(0.0, (t - 0.58) / 0.42) ** 1.8 * (42.0 + 18.0 * exp) * sc
                    py = y0 + drop_y * math.sin(t * math.pi * 0.68) - curl_y
                    pts.append((px, py))
                    hw = (7.2 - band * 2.4) * sc * (0.20 + 0.92 * math.sin(t * math.pi)) * (1.0 - 0.35 * t)
                    hws.append(hw)
                d_v = _tapered_ribbon_path(pts, hws)
                fill_c = f"url(#{gid}_vapor)" if band == 0 else WING_WASH_PALETTE["ivory"]
                out.append(
                    f'<path d="{d_v}" fill="{fill_c}" stroke="{WING_WASH_PALETTE["apricot"]}" '
                    f'stroke-width="{max(0.85, 1.2 * sc):.2f}" opacity="{opacity * (0.76 - band * 0.16):.3f}"/>'
                )
    else:
        # Sweeping long-tail high-altitude slipstream vapor contrails (aerial_34, three_quarter, side)
        band_specs = (
            # (y_off_span, x_lead_sc, len_mult, amp_sc, hw_base, fill_kind, op_mult)
            (-0.28, 12.0, 1.08, 16.0, 8.2, "vapor", 0.78),
            (0.02, 24.0, 1.18, 22.0, 9.4, "vapor", 0.72),
            (0.28, 8.0, 0.96, 15.0, 7.0, "ivory", 0.68),
            (-0.14, 32.0, 0.84, 11.0, 3.6, "gold", 0.82),
        )
        # Diagonal aerial glide slope in aerial_34
        diag_slope = (28.0 if vw == "aerial_34" else (14.0 if vw == "three_quarter" else 6.0)) * sc
        for b_idx, (yf, x_lead, l_mult, amp_s, hw_b, f_kind, op_m) in enumerate(band_specs):
            pts = []
            hws = []
            x0 = cx + trail_dir * x_lead * sc
            y0 = cy + yf * span * (0.58 if vw == "aerial_34" else 0.50)
            length = span * (0.86 + 0.36 * exp) * l_mult
            samples = 10
            for k in range(samples):
                t = k / float(samples - 1)
                px = x0 + trail_dir * length * t
                wave = math.sin(t * math.pi * 1.75 + phase * 4.2 + b_idx * 1.1) * amp_s * sc
                py = y0 + wave + t * diag_slope * (0.65 if man == "swoop" else 1.0)
                pts.append((px, py))
                hws.append(hw_b * sc * (0.18 + 0.92 * math.sin(t * math.pi)) * (1.0 - 0.42 * t))
            d_v = _tapered_ribbon_path(pts, hws)
            if f_kind == "vapor":
                fill_c = f"url(#{gid}_vapor)"
                st_c = WING_WASH_PALETTE["apricot"]
            elif f_kind == "gold":
                fill_c = WING_WASH_PALETTE["gold_hi"]
                st_c = WING_WASH_PALETTE["gold_mid"]
            else:
                fill_c = WING_WASH_PALETTE["ivory"]
                st_c = sp_spec["ribbon_edge"]
            out.append(
                f'<path d="{d_v}" fill="{fill_c}" stroke="{st_c}" stroke-opacity="0.48" '
                f'stroke-width="{max(0.65, 0.95 * sc):.2f}" opacity="{opacity * op_m:.3f}"/>'
            )

        # Crisp aerial sonic filaments (thin golden-ivory speed streaks)
        for s_idx in range(3):
            sx0 = cx + trail_dir * (24.0 + s_idx * 22.0) * sc
            sy0 = cy + (-0.34 + s_idx * 0.32) * span * 0.52
            slen = span * (0.56 + 0.24 * _hash_float(seed, 710 + s_idx)) * (0.75 + 0.35 * exp)
            sx1 = sx0 + trail_dir * slen
            sy1 = sy0 + diag_slope * 0.55 + (_hash_float(seed, 720 + s_idx) - 0.5) * 18.0 * sc
            mx = (sx0 + sx1) * 0.5
            my = (sy0 + sy1) * 0.5 - (9.0 - s_idx * 5.0) * sc
            out.append(
                f'<path d="M {sx0:.1f},{sy0:.1f} Q {mx:.1f},{my:.1f} {sx1:.1f},{sy1:.1f}" '
                f'fill="none" stroke="{WING_WASH_PALETTE["ivory"]}" '
                f'stroke-width="{max(1.1, (2.2 - s_idx * 0.35) * sc):.2f}" stroke-linecap="round" '
                f'opacity="{opacity * (0.84 - s_idx * 0.12):.3f}"/>'
            )
    return "".join(out)


def render_wing_wash_svg(
    x: float,
    y: float,
    phase: float = 0.5,
    species: str = "garuda",
    maneuver: str = "takeoff",
    direction: int = 1,
    scale: float = 1.0,
    intensity: float = 1.0,
    view: str = "side",
    wingspan: Optional[float] = None,
    ground_y: Optional[float] = None,
    uid: Optional[str] = None,
) -> str:
    """Render organic swirling avian wing-wash wind-stream ribbons, deepened wingtip
    vortex curls, altitude vapor ribbons, feather-gust arcs, and optional ground-wash
    dust eddies for celestial avian mounts (Garuda, Hamsa, Mayura, Uluka) across
    `aerial_34`, `front`, `three_quarter`/`3/4`, and `side` views.

    Parameters
    ----------
    x, y : float
        Bird torso / wing-root center coordinates.
    phase : float
        Wingbeat / maneuver cycle progress in [0.0, 1.0] (NaN/Inf-safe).
    species : str
        'garuda', 'hamsa', 'mayura' (alias 'peacock'), or 'uluka' (alias 'owl').
    maneuver : str
        'takeoff' (downstroke takeoff), 'swoop' (banking swoop), or 'landing' (landing flare).
    direction : int
        Flight direction (+1 = moving right, -1 = moving left).
    scale : float
        Uniform spatial scale multiplier.
    intensity : float
        Density and opacity multiplier (0.2 - 1.6).
    view : str
        Camera angle: 'aerial_34', 'front', 'three_quarter' (or '3/4'), or 'side'.
    wingspan : float, optional
        Approximate wingtip-to-wingtip span in unscaled pixels (defaults per species).
    ground_y : float, optional
        If provided (and within wash reach below y), renders a swirling ground-contact
        dust eddy & pebble wash directly beneath the wings. When None (or in aerial_34),
        high-altitude vapor ribbons and deepened wingtip vortices activate automatically.
    uid : str, optional
        Unique SVG group/gradient ID prefix.
    """
    cx = _safe_float(x, 640.0)
    cy = _safe_float(y, 360.0)
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    d_sign = _safe_dir(direction)
    sc = _safe_float(scale, 1.0, 0.15, 4.0)
    inten = _safe_float(intensity, 1.0, 0.1, 1.8)
    vw = _normalize_view(view)
    sp_key = _AVIAN_ALIASES.get(str(species or "garuda").strip().lower(), "garuda")
    sp_spec = AVIAN_WING_SPECIES[sp_key]
    man = str(maneuver or "takeoff").strip().lower()
    if man not in ("takeoff", "swoop", "landing"):
        man = "takeoff"

    span = _safe_float(wingspan, float(sp_spec["default_wingspan"]), 60.0, 800.0) * sc
    gid = _sanitize_uid(uid, "wwash")
    seed = sum((idx + 1) * ord(ch) for idx, ch in enumerate(f"{sp_key}:{man}:{vw}:{gid}")) & 0x7FFFFFFF
    high_altitude = (ground_y is None) or (vw == "aerial_34")

    # Smooth lifecycle envelope (swoop stays continuously alive; takeoff/landing swell & settle)
    if man == "swoop":
        env_op = 0.86 + 0.14 * math.sin(ph * math.pi)
    else:
        if ph < 0.08:
            env_op = _ease_out_quad(ph / 0.08)
        elif ph <= 0.65:
            env_op = 1.0
        else:
            env_op = (1.0 - (ph - 0.65) / 0.35) ** 1.35
    master_op = _clamp(env_op * _clamp(inten, 0.35, 1.25), 0.0, 0.96)
    if master_op <= 0.005:
        return f'<g id="{gid}" data-species="{sp_key}" data-maneuver="{man}" opacity="0"/>'

    exp = _ease_out_cubic(ph)
    defs = (
        f'<defs>'
        f'<linearGradient id="{gid}_rib" x1="0" y1="0" x2="1" y2="0.6">'
        f'<stop offset="0%" stop-color="{WING_WASH_PALETTE["ivory"]}"/>'
        f'<stop offset="48%" stop-color="{sp_spec["ribbon_mid"]}"/>'
        f'<stop offset="100%" stop-color="{WING_WASH_PALETTE["ochre"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_vapor" x1="0" y1="0" x2="1" y2="0.2">'
        f'<stop offset="0%" stop-color="{WING_WASH_PALETTE["ivory"]}" stop-opacity="0.92"/>'
        f'<stop offset="55%" stop-color="{WING_WASH_PALETTE["apricot"]}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{WING_WASH_PALETTE["gold_hi"]}" stop-opacity="0.22"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts: List[str] = [
        f'<g id="{gid}" data-preset="avian_{man}" data-species="{sp_key}" data-view="{vw}">',
        defs,
    ]

    # 1. Optional ground-wash dust eddy beneath wings (takeoff & landing near earth)
    if ground_y is not None:
        gy = _safe_float(ground_y, cy + 160.0 * sc)
        alt = max(0.0, gy - cy)
        if alt <= 320.0 * sc:
            prox = _clamp(1.0 - alt / (340.0 * sc), 0.25, 1.0)
            eddy_op = master_op * prox * (0.92 if man == "landing" else 0.82)
            eddy_rx = span * (0.42 + 0.42 * exp) * (1.15 if vw == "front" else 1.0)
            eddy_ry = (18.0 + 14.0 * exp) * sc
            parts.append(_ground_haze_smear(cx, gy, eddy_rx * 0.92, eddy_ry * 0.72, 0, seed, PALETTE, eddy_op * 0.34))
            for side_s in (-1, 1):
                ox = cx + side_s * eddy_rx * (0.48 if man != "landing" else 0.42)
                if man == "landing" and vw != "front":
                    ox += d_sign * 26.0 * sc
                oy = gy - (16.0 + 18.0 * exp) * sc
                prx = (36.0 + 22.0 * exp) * sc
                pry = (20.0 + 14.0 * exp) * sc
                cd, crests = _scalloped_cloud_path(
                    ox, oy, prx, pry, lobes=7, seed=seed + (71 if side_s < 0 else 131),
                    phase=ph, flatten_bottom=0.52, bump_amp=0.22,
                    stretch_x=1.22, shear_x=-side_s * 0.22,
                )
                parts.append(
                    f'<path d="{cd}" fill="{PALETTE["sandstone"]}" stroke="{PALETTE["umber"]}" '
                    f'stroke-width="{max(1.1, 1.8 * sc):.2f}" opacity="{eddy_op * 0.78:.3f}"/>'
                )
                hi_d = _sunlit_crescent_rim_path(ox, oy, prx, pry, side_s, seed + side_s * 19, stretch_x=1.22)
                parts.append(f'<path d="{hi_d}" fill="{PALETTE["parchment"]}" opacity="{eddy_op * 0.75:.3f}"/>')
                parts.append(_crisp_ink_contour_accents(crests, ox, oy, side_s, PALETTE, eddy_op * 0.70, sc))

            for r_k in range(2):
                rrx = eddy_rx * (0.72 + r_k * 0.32)
                rry = eddy_ry * (0.65 + r_k * 0.35)
                arc_d = (
                    f"M {cx - rrx:.1f},{gy - 2.0 * sc:.1f} "
                    f"Q {cx:.1f},{gy + rry:.1f} {cx + rrx:.1f},{gy - 2.0 * sc:.1f}"
                )
                parts.append(
                    f'<path d="{arc_d}" fill="none" stroke="{sp_spec["ribbon_hi"]}" '
                    f'stroke-width="{max(1.4, (3.2 - r_k * 1.0) * sc):.2f}" stroke-linecap="round" '
                    f'opacity="{eddy_op * 0.74:.3f}"/>'
                )
                parts.append(
                    f'<path d="{arc_d}" transform="translate(0,{2.0 * sc:.2f})" fill="none" '
                    f'stroke="{sp_spec["ribbon_edge"]}" stroke-width="{max(0.9, (1.8 - r_k * 0.5) * sc):.2f}" '
                    f'stroke-linecap="round" opacity="{eddy_op * 0.48:.3f}"/>'
                )

    # 1b. High-altitude luminous vapor slipstream ribbons (when elevated or aerial_34)
    if high_altitude:
        parts.append(
            _altitude_vapor_ribbons_svg(
                cx, cy, span, ph, d_sign, vw, man, sp_spec, sc, master_op, gid, seed
            )
        )

    # 2. Primary swirling wind-stream ribbons (maneuver + view tailored)
    ribbon_count = int(sp_spec["ribbon_count"])
    for i in range(ribbon_count):
        frac = i / float(max(1, ribbon_count - 1))
        pts: List[Tuple[float, float]] = []
        hws: List[float] = []
        samples = 10
        base_hw = (6.6 - i * 0.55) * sc * (0.9 + 0.18 * inten)

        if man == "takeoff":
            # Sweeping curved downward-and-outward downstroke ribbons curling gracefully at outer tips
            side_s = (-1 if i % 2 == 0 else 1) if vw in ("front", "three_quarter", "aerial_34") else (-d_sign if i < 3 else d_sign)
            if vw in ("three_quarter", "aerial_34") and i == ribbon_count - 1:
                side_s = -d_sign
            x0 = cx + side_s * span * (0.14 + 0.16 * (i % 3))
            y0 = cy - (56.0 - i * 13.0) * sc
            reach_x = span * (0.48 + 0.36 * exp) * (0.86 + 0.22 * _hash_float(seed, 200 + i))
            drop_y = (74.0 + 52.0 * exp) * sc * (0.80 + 0.26 * _hash_float(seed, 220 + i))
            for k in range(samples):
                t = k / float(samples - 1)
                # Smooth aerodynamic bow curve instead of straight V-lines
                bow_x = math.sin(t * math.pi) * 18.0 * sc * side_s
                px = x0 + side_s * reach_x * (t ** 0.88) + bow_x
                curl_up = max(0.0, (t - 0.62) / 0.38) ** 1.75 * (44.0 + 20.0 * exp) * sc
                py = y0 + drop_y * math.sin(t * math.pi * 0.66) - curl_up
                if k == samples - 1:
                    px -= side_s * (16.0 + 8.0 * exp) * sc
                pts.append((px, py))
                hws.append(base_hw * (0.24 + 0.92 * math.sin(t * math.pi)) * (1.0 - 0.42 * t))

        elif man == "swoop":
            # Long sweeping S-curve slipstream ribbons trailing behind banked wingtips
            trail_dir = -d_sign
            y_spread = (frac - 0.5) * span * (0.64 if vw in ("front", "aerial_34") else 0.54)
            x0 = cx + trail_dir * (16.0 + (i % 2) * 24.0) * sc
            y0 = cy + y_spread * 0.54
            length = span * (0.88 + 0.42 * exp) * (0.82 + 0.26 * _hash_float(seed, 240 + i))
            wave_amp = (18.0 + 20.0 * _hash_float(seed, 260 + i)) * sc
            aerial_drop = (22.0 if vw == "aerial_34" else -16.0) * sc
            for k in range(samples):
                t = k / float(samples - 1)
                px = x0 + trail_dir * length * t
                py = y0 + math.sin(t * math.pi * 1.65 + ph * 3.8 + i * 0.9) * wave_amp + t * aerial_drop
                pts.append((px, py))
                hws.append(base_hw * (0.25 + 0.88 * math.sin(t * math.pi)) * (1.0 - 0.48 * t))

        else:  # landing flare
            side_s = (-1 if i % 2 == 0 else 1) if vw == "front" else (d_sign if i < 3 else -d_sign)
            x0 = cx + side_s * span * (0.12 + 0.14 * (i % 3))
            y0 = cy - (52.0 - i * 12.0) * sc
            reach_x = span * (0.44 + 0.34 * exp) * (0.84 + 0.25 * _hash_float(seed, 280 + i))
            drop_y = (86.0 + 52.0 * exp) * sc
            for k in range(samples):
                t = k / float(samples - 1)
                px = x0 + side_s * reach_x * (t ** 1.05)
                flare_up = max(0.0, (t - 0.72) / 0.28) ** 1.7 * 26.0 * sc
                py = y0 + drop_y * (t ** 0.78) - flare_up
                pts.append((px, py))
                hws.append(base_hw * (0.24 + 0.90 * math.sin(t * math.pi)) * (1.0 - 0.42 * t))

        rib_d = _tapered_ribbon_path(pts, hws)
        rib_op = master_op * (0.90 - i * 0.06)
        parts.append(
            f'<path d="{rib_d}" fill="url(#{gid}_rib)" stroke="{sp_spec["ribbon_edge"]}" '
            f'stroke-width="{max(0.95, 1.35 * sc):.2f}" stroke-linejoin="round" opacity="{rib_op:.3f}"/>'
        )
        accent_d = f"M {pts[1][0]:.1f},{pts[1][1]:.1f} Q {pts[3][0]:.1f},{pts[3][1]:.1f} {pts[6][0]:.1f},{pts[6][1]:.1f}"
        parts.append(
            f'<path d="{accent_d}" fill="none" stroke="{WING_WASH_PALETTE["ink"]}" '
            f'stroke-width="{max(0.8, 1.25 * sc):.2f}" stroke-linecap="round" opacity="{rib_op * 0.44:.3f}"/>'
        )

    # 3. Deepened wingtip vortex spirals (primary + trailing high-altitude secondary vortices)
    v_rad = (32.0 + 20.0 * exp) * sc * float(sp_spec["vortex_scale"])
    vortex_entries: List[Tuple[float, float, float, float, float]] = []
    if vw == "front":
        vortex_entries = [
            (cx - span * (0.50 + 0.14 * exp), cy + (20.0 + 22.0 * exp) * sc, -1.0, 1.08, 0.94),
            (cx + span * (0.50 + 0.14 * exp), cy + (20.0 + 22.0 * exp) * sc, 1.0, 1.08, 0.94),
        ]
        if high_altitude:
            vortex_entries.extend([
                (cx - span * (0.68 + 0.18 * exp), cy - (12.0 - 10.0 * exp) * sc, -1.0, 0.68, 0.72),
                (cx + span * (0.68 + 0.18 * exp), cy - (12.0 - 10.0 * exp) * sc, 1.0, 0.68, 0.72),
            ])
    elif vw == "aerial_34":
        # Near wingtip (larger, lower-back) & far wingtip (upper-back) + trailing wake eddy
        vortex_entries = [
            (cx - d_sign * span * (0.54 + 0.16 * exp), cy + (34.0 + 22.0 * exp) * sc, -float(d_sign), 1.15, 0.95),
            (cx - d_sign * span * (0.34 + 0.10 * exp), cy - (28.0 - 12.0 * exp) * sc, float(d_sign), 0.86, 0.84),
            (cx - d_sign * span * (0.86 + 0.20 * exp), cy + (54.0 + 20.0 * exp) * sc, -float(d_sign), 0.76, 0.74),
        ]
    elif vw == "three_quarter":
        vortex_entries = [
            (cx - d_sign * span * (0.56 + 0.16 * exp), cy + (34.0 + 24.0 * exp) * sc, -float(d_sign), 1.05, 0.92),
            (cx + d_sign * span * (0.36 + 0.10 * exp), cy + (48.0 + 22.0 * exp) * sc, float(d_sign), 0.92, 0.86),
        ]
        if high_altitude:
            vortex_entries.append(
                (cx - d_sign * span * (0.84 + 0.18 * exp), cy + (48.0 + 18.0 * exp) * sc, -float(d_sign), 0.70, 0.72)
            )
    else:  # side
        vortex_entries = [
            (cx - d_sign * span * (0.56 + 0.18 * exp), cy + (18.0 + 20.0 * exp) * sc, -float(d_sign), 1.08, 0.94),
            (cx - d_sign * span * (0.28 + 0.12 * exp), cy + (58.0 + 22.0 * exp) * sc, float(d_sign), 0.92, 0.86),
        ]
        if high_altitude:
            vortex_entries.append(
                (cx - d_sign * span * (0.86 + 0.20 * exp), cy + (34.0 + 18.0 * exp) * sc, -float(d_sign), 0.74, 0.74)
            )

    for vx, vy, vspin, r_mul, op_m in vortex_entries:
        parts.append(
            _vortex_spiral_svg(
                vx, vy, v_rad * r_mul, vspin, ph, sp_spec, sc, master_op * op_m,
                high_altitude=high_altitude,
            )
        )

    # 4. Stylized feather-gust arcs tumbling in the slipstream
    f_count = int(sp_spec["feather_count"]) + (1 if high_altitude else 0)
    for i in range(f_count):
        side_s = -1 if (i % 2 == 0) else 1
        if vw in ("side", "aerial_34") and man == "swoop":
            side_s = -d_sign
        fx = cx + side_s * span * (0.22 + 0.50 * _hash_float(seed, 600 + i)) * (0.65 + 0.44 * exp)
        fy = cy + (-56.0 + 128.0 * _hash_float(seed, 620 + i)) * sc + (18.0 * exp * sc)
        ang = (side_s * (18.0 + 42.0 * _hash_float(seed, 640 + i))) + math.sin(ph * 6.0 + i * 1.4) * 18.0
        flen = (18.0 + 14.0 * _hash_float(seed, 660 + i)) * sc
        parts.append(
            _feather_gust_curl_svg(
                fx, fy, ang, flen, sp_spec, sc, master_op * (0.92 - i * 0.06),
                high_altitude=high_altitude,
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Cloud-Break Mach Rings (Pushpaka Vimana, Garuda, Hanuman)
# ---------------------------------------------------------------------------

def render_cloud_break_ring_svg(
    x: float,
    y: float,
    phase: float = 0.5,
    direction: int = 1,
    scale: float = 1.0,
    intensity: float = 1.0,
    view: str = "aerial_34",
    ring_count: int = 3,
    tilt_deg: Optional[float] = None,
    palette: Optional[Dict[str, str]] = None,
    uid: Optional[str] = None,
) -> str:
    """Render concentric foreshortened warm-ivory, apricot, and gold cloud-piercing
    Mach rings & swirling vapor curls when Pushpaka Vimana, Garuda, or Hanuman
    bursts through a cloud layer across `aerial_34`, `front`, `3/4`, and `side` views.

    Parameters
    ----------
    x, y : float
        Cloud-layer breach center coordinates.
    phase : float
        Expansion lifecycle in [0.0, 1.0] (NaN/Inf-safe):
        - 0.00-0.16: crisp Mach condensation flash & initial ring punch
        - 0.16-0.68: concentric foreshortened cloud-break rings + billowing vapor collar
        - 0.68-1.00: outward vapor curls & soft atmospheric dissipation
    direction : int
        Flight direction (+1 = piercing right, -1 = piercing left).
    scale : float
        Uniform spatial scale multiplier.
    intensity : float
        Opacity & fullness multiplier (0.2 - 1.6).
    view : str
        Camera angle: 'aerial_34', 'front', 'three_quarter' (or '3/4'), or 'side'.
    ring_count : int
        Number of concentric Mach rings (clamped to 1..5, default 3).
    tilt_deg : float, optional
        Optional ring plane tilt angle in degrees (defaults smoothly per view & direction).
    palette : dict, optional
        Optional warm-crayon color dictionary (defaults to CLOUD_BREAK_PALETTE).
    uid : str, optional
        Unique SVG group/gradient ID prefix.
    """
    cx = _safe_float(x, 640.0)
    cy = _safe_float(y, 360.0)
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    d_sign = _safe_dir(direction)
    sc = _safe_float(scale, 1.0, 0.15, 4.0)
    inten = _safe_float(intensity, 1.0, 0.1, 1.8)
    vw = _normalize_view(view)
    n_rings = int(_clamp(_safe_float(ring_count, 3.0), 1.0, 5.0))
    pal = dict(CLOUD_BREAK_PALETTE)
    if isinstance(palette, dict):
        pal.update(palette)

    gid = _sanitize_uid(uid, "cbreak")
    seed = sum((idx + 1) * ord(ch) for idx, ch in enumerate(f"cbreak:{vw}:{d_sign}:{gid}")) & 0x7FFFFFFF

    if ph < 0.08:
        env_op = _ease_out_quad(ph / 0.08)
    elif ph <= 0.64:
        env_op = 1.0
    else:
        env_op = (1.0 - (ph - 0.64) / 0.36) ** 1.35
    master_op = _clamp(env_op * _clamp(inten, 0.35, 1.25), 0.0, 0.97)
    if master_op <= 0.005:
        return f'<g id="{gid}" data-preset="cloud_break_mach_ring" data-view="{vw}" opacity="0"/>'

    # Perspective foreshortening per camera view
    if vw == "front":
        aspect_x, aspect_y = 1.00, 0.92
        default_tilt = 0.0
        axial_step_x = 0.0
        axial_step_y = 0.0
    elif vw == "aerial_34":
        aspect_x, aspect_y = 0.54, 1.00
        default_tilt = -14.0 * d_sign
        axial_step_x = 34.0 * d_sign * sc
        axial_step_y = -7.0 * sc
    elif vw == "three_quarter":
        aspect_x, aspect_y = 0.46, 1.00
        default_tilt = -8.0 * d_sign
        axial_step_x = 38.0 * d_sign * sc
        axial_step_y = -4.0 * sc
    else:  # side
        aspect_x, aspect_y = 0.28, 1.00
        default_tilt = -5.0 * d_sign
        axial_step_x = 46.0 * d_sign * sc
        axial_step_y = 0.0

    tilt = _safe_float(tilt_deg, default_tilt, -85.0, 85.0)
    tilt_rad = math.radians(tilt)
    cos_t = math.cos(tilt_rad)
    sin_t = math.sin(tilt_rad)

    def _ring_pt(rcx: float, rcy: float, rx: float, ry: float, ang: float, jit: float = 1.0) -> Tuple[float, float]:
        lx = math.cos(ang) * rx * jit
        ly = math.sin(ang) * ry * jit
        return (rcx + lx * cos_t - ly * sin_t, rcy + lx * sin_t + ly * cos_t)

    def _arc_polyline(rcx: float, rcy: float, rx: float, ry: float, a0: float, a1: float, n_seg: int = 20) -> str:
        pts_a = [_ring_pt(rcx, rcy, rx, ry, _lerp(a0, a1, k / float(n_seg))) for k in range(n_seg + 1)]
        return f"M {pts_a[0][0]:.1f},{pts_a[0][1]:.1f} " + " ".join(f"L {px:.1f},{py:.1f}" for px, py in pts_a[1:])

    defs = (
        f'<defs>'
        f'<linearGradient id="{gid}_ring_warm" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{pal["ivory"]}"/>'
        f'<stop offset="50%" stop-color="{pal["apricot"]}"/>'
        f'<stop offset="100%" stop-color="{pal["gold_hi"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_vapor_curl" x1="0" y1="0" x2="1" y2="0.4">'
        f'<stop offset="0%" stop-color="{pal["ivory"]}" stop-opacity="0.94"/>'
        f'<stop offset="55%" stop-color="{pal["cream"]}" stop-opacity="0.76"/>'
        f'<stop offset="100%" stop-color="{pal["apricot"]}" stop-opacity="0.18"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts: List[str] = [
        f'<g id="{gid}" data-preset="cloud_break_mach_ring" data-view="{vw}">',
        defs,
    ]

    exp = _ease_out_cubic(ph)

    # 1. Radial golden-ivory Mach pressure-streak lines bursting outward from breach core
    streak_count = 10 if vw == "front" else 7
    for s_i in range(streak_count):
        ang = (2.0 * math.pi * s_i) / streak_count + (_hash_float(seed, 120 + s_i) - 0.5) * 0.18
        r_in = (26.0 + 20.0 * exp) * sc
        r_out = (74.0 + 78.0 * exp) * sc * (0.84 + 0.28 * _hash_float(seed, 140 + s_i))
        x0, y0 = _ring_pt(cx, cy, r_in * aspect_x, r_in * aspect_y, ang)
        x1, y1 = _ring_pt(cx, cy, r_out * aspect_x, r_out * aspect_y, ang)
        if vw != "front":
            x1 -= d_sign * (24.0 + 28.0 * exp) * sc
        st_col = pal["gold_hi"] if (s_i % 2 == 0) else pal["ivory"]
        parts.append(
            f'<path d="M {x0:.1f},{y0:.1f} L {x1:.1f},{y1:.1f}" '
            f'fill="none" stroke="{st_col}" stroke-width="{max(1.1, 2.2 * sc * (1.0 - 0.28 * ph)):.2f}" '
            f'stroke-linecap="round" opacity="{master_op * 0.68 * (1.0 - 0.22 * ph):.3f}"/>'
        )

    # 2. Concentric foreshortened cloud-piercing Mach rings (outer/trailing -> inner/leading)
    for r_i in range(n_rings):
        delay = r_i * 0.07
        lph = _clamp((ph - delay) / max(0.32, 1.0 - delay), 0.0, 1.0)
        if lph <= 0.01:
            continue
        lexp = _ease_out_cubic(lph)
        depth_frac = (r_i - (n_rings - 1) * 0.5)
        rcx = cx + axial_step_x * depth_frac * (0.62 + 0.50 * lexp)
        rcy = cy + axial_step_y * depth_frac * (0.62 + 0.50 * lexp)

        radius_mult = 1.0 - r_i * 0.23
        base_r = (42.0 + 80.0 * lexp) * radius_mult * sc
        rx = base_r * aspect_x
        ry = base_r * aspect_y
        ring_op = master_op * (0.95 - r_i * 0.08) * (1.0 - 0.28 * lph)
        sw_halo = max(4.0, (14.0 - r_i * 2.8) * sc * (1.04 - 0.28 * lph))
        sw_core = max(2.2, (7.6 - r_i * 1.5) * sc * (1.04 - 0.28 * lph))
        sw_rim = max(1.1, (2.8 - r_i * 0.45) * sc)

        # Back arc (trailing half: pi/2..3pi/2 if d_sign>0, else -pi/2..pi/2)
        if d_sign >= 0:
            back_a0, back_a1 = math.pi * 0.5, math.pi * 1.5
            front_a0, front_a1 = -math.pi * 0.5, math.pi * 0.5
        else:
            back_a0, back_a1 = -math.pi * 0.5, math.pi * 0.5
            front_a0, front_a1 = math.pi * 0.5, math.pi * 1.5

        d_back = _arc_polyline(rcx, rcy, rx, ry, back_a0, back_a1, 20)
        d_front = _arc_polyline(rcx, rcy, rx, ry, front_a0, front_a1, 20)

        # Soft apricot outer Mach condensation glow (full concentric ellipse, back softer than front)
        parts.append(
            f'<path d="{d_back}" fill="none" stroke="{pal["apricot"]}" '
            f'stroke-width="{sw_halo * 0.86:.2f}" stroke-linecap="round" opacity="{ring_op * 0.42:.3f}"/>'
        )
        parts.append(
            f'<path d="{d_front}" fill="none" stroke="{pal["apricot"]}" '
            f'stroke-width="{sw_halo:.2f}" stroke-linecap="round" opacity="{ring_op * 0.58:.3f}"/>'
        )

        # Luminous warm-ivory primary cloud-break Mach ring
        parts.append(
            f'<path d="{d_back}" fill="none" stroke="{pal["cream"]}" '
            f'stroke-width="{sw_core * 0.82:.2f}" stroke-linecap="round" opacity="{ring_op * 0.72:.3f}"/>'
        )
        parts.append(
            f'<path d="{d_front}" fill="none" stroke="{pal["ivory"]}" '
            f'stroke-width="{sw_core:.2f}" stroke-linecap="round" opacity="{ring_op * 0.94:.3f}"/>'
        )

        # Golden sunlit inner sonic compression rim
        d_gold = _arc_polyline(rcx, rcy, rx * 0.93, ry * 0.93, front_a0 + 0.14, front_a1 - 0.14, 16)
        parts.append(
            f'<path d="{d_gold}" fill="none" stroke="{pal["gold_hi"]}" '
            f'stroke-width="{sw_rim:.2f}" stroke-linecap="round" opacity="{ring_op * 0.88:.3f}"/>'
        )

        # Crisp broken hand-drawn warm-ink Shin-chan kinetic accent ticks on outer rings
        if r_i <= 1:
            d_ink1 = _arc_polyline(rcx, rcy, rx * 1.05, ry * 1.05, front_a0 + 0.22, front_a0 + 0.95, 8)
            d_ink2 = _arc_polyline(rcx, rcy, rx * 1.05, ry * 1.05, front_a1 - 0.95, front_a1 - 0.22, 8)
            parts.append(
                f'<path d="{d_ink1}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{max(0.95, 1.55 * sc):.2f}" stroke-linecap="round" opacity="{ring_op * 0.44:.3f}"/>'
            )
            parts.append(
                f'<path d="{d_ink2}" fill="none" stroke="{pal["ink"]}" '
                f'stroke-width="{max(0.95, 1.55 * sc):.2f}" stroke-linecap="round" opacity="{ring_op * 0.44:.3f}"/>'
            )

        # 3. Billowing warm-ivory cloud-pierce vapor puffs clinging around the primary ring
        if r_i == 0:
            puff_count = 8 if vw == "front" else 6
            for p_i in range(puff_count):
                pang = (2.0 * math.pi * p_i) / puff_count + 0.30 + ph * 0.28
                px, py = _ring_pt(rcx, rcy, rx * 1.04, ry * 1.04, pang)
                prx = (14.0 + 10.0 * lexp) * sc * (0.78 + 0.32 * _hash_float(seed, 310 + p_i))
                pry = prx * 0.72
                cd, _ = _scalloped_cloud_path(
                    px, py, prx, pry, lobes=6, seed=seed + 400 + p_i * 17,
                    phase=lph, flatten_bottom=0.14, bump_amp=0.20,
                )
                parts.append(
                    f'<path d="{cd}" fill="{pal["ivory"]}" stroke="{pal["apricot"]}" '
                    f'stroke-width="{max(0.8, 1.15 * sc):.2f}" opacity="{ring_op * 0.86:.3f}"/>'
                )
                parts.append(
                    f'<path d="M {px - prx * 0.42:.1f},{py + pry * 0.22:.1f} '
                    f'Q {px:.1f},{py + pry * 0.58:.1f} {px + prx * 0.44:.1f},{py + pry * 0.18:.1f}" '
                    f'fill="none" stroke="{pal["terracotta"]}" stroke-width="{max(0.8, 1.2 * sc):.2f}" '
                    f'stroke-linecap="round" opacity="{ring_op * 0.46:.3f}"/>'
                )

    # 4. Swirling tapered vapor curls peeling smoothly off the Mach ring into the wake
    curl_count = 6 if vw == "front" else 5
    for c_i in range(curl_count):
        ang = (2.0 * math.pi * c_i) / curl_count + 0.48
        base_r0 = (44.0 + 76.0 * exp) * sc
        sx0, sy0 = _ring_pt(cx, cy, base_r0 * aspect_x, base_r0 * aspect_y, ang)
        pts_c: List[Tuple[float, float]] = []
        hws_c: List[float] = []
        curl_len = (48.0 + 50.0 * exp) * sc * (0.82 + 0.28 * _hash_float(seed, 510 + c_i))
        samples_c = 9
        for k in range(samples_c):
            t = k / float(samples_c - 1)
            if vw == "front":
                rad_out = base_r0 + curl_len * t
                ang_swirl = ang + (1 if c_i % 2 == 0 else -1) * (t ** 1.35) * 0.72
                px, py = _ring_pt(cx, cy, rad_out * aspect_x, rad_out * aspect_y, ang_swirl)
            else:
                rad_y = math.sin(ang) * (16.0 + 20.0 * exp) * sc * (t ** 0.78)
                hook = math.sin(t * math.pi * 1.45) * 12.0 * sc * (1.0 if math.sin(ang) >= 0 else -1.0)
                px = sx0 - d_sign * curl_len * t
                py = sy0 + rad_y + hook
            pts_c.append((px, py))
            hws_c.append(max(0.45, (4.6 * sc) * math.sin(t * math.pi) * (1.0 - 0.38 * t)))
        d_curl = _tapered_ribbon_path(pts_c, hws_c)
        parts.append(
            f'<path d="{d_curl}" fill="url(#{gid}_vapor_curl)" stroke="{pal["apricot"]}" '
            f'stroke-opacity="0.55" stroke-width="{max(0.65, 0.95 * sc):.2f}" '
            f'opacity="{master_op * (0.84 - c_i * 0.05):.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Core Public Renderer: render_hoof_dust_svg (100% Backward Compatible)
# ---------------------------------------------------------------------------

def render_hoof_dust_svg(
    x: float,
    y: float,
    phase: float = 0.5,
    preset: str = "hoof_gallop_billow",
    direction: int = 1,
    scale: float = 1.0,
    intensity: float = 1.0,
    view: str = "side",
    uid: Optional[str] = None,
    species: Optional[str] = None,
) -> str:
    """Render a painterly layered warm-crayon hoof/paw/stomp dust plume OR avian wing-wash trail.

    Parameters
    ----------
    x, y : float
        Ground-contact origin coordinates (or wing-root center for avian_* presets).
    phase : float
        Lifecycle progress in [0.0, 1.0] (NaN/Inf-safe):
        - 0.00-0.18: sharp ground impact burst / downstroke initiation
        - 0.18-0.55: full scalloped billowing expansion, seismic shock rings & gravel arcs
        - 0.55-1.00: wind-drag drift, rise, and smooth dissipation
    preset : str
        One of DUST_PRESETS: 'hoof_trot_puff', 'hoof_gallop_billow',
        'heavy_stomp_plume', 'skid_brake_trail', 'sacred_ash_dust',
        'avian_wing_wash', 'avian_swoop_trail', 'avian_landing_flare'.
    direction : int
        Movement direction (+1 = moving right, dust kicks left; -1 = moving left, dust kicks right).
    scale : float
        Uniform spatial scale multiplier.
    intensity : float
        Density/opacity and fullness multiplier (typically 0.5 - 1.4).
    view : str
        Camera angle: 'side', 'front', or 'three_quarter' (alias '3/4').
    uid : str, optional
        Unique ID prefix for SVG <defs> gradients (auto-generated if omitted).
    species : str, optional
        Optional species override (used by avian_* presets: 'garuda', 'hamsa', 'mayura', 'uluka').

    Returns
    -------
    str
        Self-contained SVG <g> fragment ready to composite into any scene.
    """
    cx = _safe_float(x, 640.0)
    cy = _safe_float(y, 560.0)
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    d_sign = _safe_dir(direction)
    sc = _safe_float(scale, 1.0, 0.15, 4.0)
    inten = _safe_float(intensity, 1.0, 0.1, 1.8)
    vw = _normalize_view(view)
    preset_key = preset if isinstance(preset, str) and preset in DUST_PRESETS else "hoof_gallop_billow"
    spec = DUST_PRESETS[preset_key]

    # Route cloud-break Mach ring preset directly to render_cloud_break_ring_svg
    if spec.get("cloud_break_rings"):
        return render_cloud_break_ring_svg(
            x=cx, y=cy, phase=ph, direction=d_sign,
            scale=sc, intensity=inten, view=vw, uid=_sanitize_uid(uid, "cbreak"),
        )

    # Route avian wing-wash presets directly to render_wing_wash_svg
    maneuver = spec.get("wing_wash_maneuver")
    if maneuver:
        sp = species or spec.get("default_species", "garuda")
        gy = (cy + 145.0 * sc) if (maneuver in ("takeoff", "landing") and vw != "aerial_34") else None
        return render_wing_wash_svg(
            x=cx, y=cy, phase=ph, species=sp, maneuver=maneuver,
            direction=d_sign, scale=sc, intensity=inten, view=vw,
            ground_y=gy, uid=_sanitize_uid(uid, "wwash"),
        )

    # Ground-contact dust treats aerial_34 equivalently to three_quarter
    if vw == "aerial_34":
        vw = "three_quarter"

    pal = SACRED_ASH_PALETTE if spec["palette"] == "sacred_ash" else PALETTE
    gid = _sanitize_uid(uid, "hdust")
    seed = sum((idx + 1) * ord(ch) for idx, ch in enumerate(f"{preset_key}:{vw}:{gid}")) & 0x7FFFFFFF

    if ph < 0.08:
        env_op = _ease_out_quad(ph / 0.08)
    elif ph <= 0.50:
        env_op = 1.0
    else:
        # Smooth directional wind-shear dissipation tail
        env_op = (1.0 - (ph - 0.50) / 0.50) ** 1.65
    # Strict Track D restraint ceiling: opacity <= 0.36 so hooves & lower legs stay crisp & legible
    master_op = _clamp(env_op * _clamp(inten, 0.35, 1.25) * MAX_DUST_OPACITY, 0.0, MAX_DUST_OPACITY)
    if master_op <= 0.004:
        return f'<g id="{gid}" data-preset="{preset_key}" opacity="0"/>'

    expand = _ease_out_cubic(ph)
    wind_diss = _ease_out_quad(_clamp((ph - 0.35) / 0.65, 0.0, 1.0))
    drift_x = float(spec["base_spread_x"]) * sc * (0.28 + 0.92 * expand + 0.24 * wind_diss)
    rise_y = float(spec["base_rise_y"]) * sc * (0.22 + 0.90 * _ease_out_quad(ph) + 0.16 * wind_diss)
    stretch_x = (float(spec.get("stretch_x", 1.15)) + 0.22 * wind_diss) if vw != "front" else (1.06 + 0.08 * wind_diss)
    shear_base = (float(spec.get("shear_x", 0.16)) + 0.22 * wind_diss) * (0.45 if vw == "front" else (0.85 if vw == "three_quarter" else 1.0))

    defs = (
        f'<defs>'
        f'<linearGradient id="{gid}_body" x1="0.22" y1="0.04" x2="0.78" y2="0.98">'
        f'<stop offset="0%" stop-color="{pal["sandstone"]}"/>'
        f'<stop offset="50%" stop-color="{pal["ochre"]}"/>'
        f'<stop offset="100%" stop-color="{pal["terracotta"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_rear" x1="0.20" y1="0.00" x2="0.80" y2="1.00">'
        f'<stop offset="0%" stop-color="{pal["ochre"]}"/>'
        f'<stop offset="62%" stop-color="{pal["terracotta"]}"/>'
        f'<stop offset="100%" stop-color="{pal["umber"]}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts: List[str] = [f'<g id="{gid}" data-preset="{preset_key}" data-view="{vw}">', defs]

    # 1. Ground-contact earthen haze shadow smear
    haze_rx = (60.0 + 78.0 * expand) * sc * (1.32 if spec["bilateral"] or vw == "front" else 1.0)
    haze_ry = (12.0 + 8.5 * expand) * sc
    parts.append(
        _ground_haze_smear(
            cx, cy, haze_rx, haze_ry,
            0 if (spec["bilateral"] or vw == "front") else d_sign,
            seed, pal, master_op * 0.38,
        )
    )

    # 2. Optional seismic shockwave rings & radial fractures (heavy_stomp_plume)
    if spec.get("seismic_rings"):
        parts.append(_seismic_stomp_rings_svg(cx, cy, ph, sc, pal, master_op, vw, seed))

    # 3. Optional gouged skid-brake furrow on earth plane
    if spec["skid_furrow"]:
        parts.append(_skid_furrow_svg(cx, cy, ph, d_sign, sc, pal, master_op))

    # 4. Back wind-drag tapered ribbons
    parts.append(
        _wind_drag_wisps_svg(cx, cy, ph, d_sign, sc, spec, pal, master_op * 0.88, vw, seed)
    )

    # 5. Cohesive ground-hugging base plume bridge uniting the billow puffs
    parts.append(
        _base_plume_bridge_svg(
            cx, cy, drift_x, rise_y, d_sign,
            bool(spec["bilateral"]) or (vw == "front"),
            sc, pal, master_op, seed,
        )
    )

    # 6. Overlapping volumetric scalloped cloud-curls (sorted rear -> upper -> main -> front)
    layer_order = {"rear": 0, "upper": 1, "main": 2, "front": 3}
    clusters = sorted(spec["lobe_clusters"], key=lambda c: layer_order.get(c[7], 2))

    expanded_clusters: List[Tuple[float, float, float, float, int, float, float, str, int]] = []
    for idx, (ox_f, oy_f, r_x, r_y, lobes, delay, spin, layer) in enumerate(clusters):
        if vw == "front" and not spec["bilateral"]:
            expanded_clusters.append((ox_f * 0.72, oy_f * 0.95, r_x * 0.90, r_y * 0.94, lobes, delay, -1.0, layer, idx * 2))
            expanded_clusters.append((-ox_f * 0.72, oy_f * 0.90, r_x * 0.86, r_y * 0.90, lobes, delay + 0.03, 1.0, layer, idx * 2 + 1))
        elif vw == "three_quarter" and not spec["bilateral"]:
            expanded_clusters.append((ox_f * 0.90, oy_f * 1.02, r_x * 0.98, r_y * 0.98, lobes, delay, spin, layer, idx))
        else:
            expanded_clusters.append((ox_f, oy_f, r_x, r_y, lobes, delay, spin, layer, idx))

    for ox_f, oy_f, r_x, r_y, lobes, delay, spin, layer, c_idx in expanded_clusters:
        local_ph = _clamp((ph - delay) / max(0.25, 1.0 - delay), 0.0, 1.0)
        if local_ph <= 0.005:
            continue
        l_exp = _ease_out_cubic(local_ph)
        size_mult = (0.50 + 0.78 * l_exp) * sc * (0.85 + 0.25 * inten)
        rx = r_x * size_mult
        ry = r_y * size_mult * (0.94 + 0.14 * local_ph)

        px = cx + d_sign * ox_f * drift_x
        py = cy + oy_f * rise_y - (local_ph * 11.0 * sc)
        c_seed = seed + 1000 + c_idx * 97
        # Directional shear leans trail-side puffs backward for kinetic weight
        puff_dir = (-1 if ox_f < 0 else 1) if (spec["bilateral"] or vw == "front") else d_sign
        puff_shear = -puff_dir * shear_base * (0.65 + 0.55 * local_ph)

        if layer == "rear":
            l_op = min(MAX_DUST_OPACITY, master_op * 0.78)
            body_fill = f"url(#{gid}_rear)"
        elif layer == "upper":
            l_op = min(MAX_DUST_OPACITY, master_op * 0.86)
            body_fill = f"url(#{gid}_body)"
        elif layer == "front":
            l_op = min(MAX_DUST_OPACITY, master_op * 0.94)
            body_fill = f"url(#{gid}_body)"
        else:
            l_op = min(MAX_DUST_OPACITY, master_op * 0.90)
            body_fill = f"url(#{gid}_body)"

        eff_stretch = stretch_x * (1.0 + 0.16 * local_ph)
        puff_shear = -puff_dir * shear_base * (0.72 + 0.82 * local_ph)

        cloud_d, crests = _scalloped_cloud_path(
            px, py, rx, ry, lobes=lobes, seed=c_seed, phase=local_ph,
            flatten_bottom=0.30 if layer in ("main", "front") else 0.16,
            bump_amp=0.24, stretch_x=eff_stretch, shear_x=puff_shear,
        )
        under_d = _underside_belly_crescent_path(px, py, rx, ry, puff_dir, c_seed, stretch_x=eff_stretch)
        rim_d = _sunlit_crescent_rim_path(px, py, rx, ry, puff_dir, c_seed, stretch_x=eff_stretch, shear_x=puff_shear)

        parts.append(f'<g opacity="{l_op:.3f}">')
        parts.append(
            f'<path d="{cloud_d}" fill="{body_fill}" stroke="{pal["terracotta"]}" '
            f'stroke-width="{max(0.85, 1.35 * sc):.2f}" stroke-linejoin="round" '
            f'stroke-linecap="round"/>'
        )
        parts.append(f'<path d="{under_d}" fill="{pal["umber"]}" opacity="0.28"/>')
        parts.append(f'<path d="{rim_d}" fill="{pal["parchment"]}" opacity="0.72"/>')
        parts.append(_inner_crayon_curls(px, py, rx, ry, spin * puff_dir, c_seed, pal, 0.58, sc))
        parts.append(_crisp_ink_contour_accents(crests, px, py, puff_dir, pal, 0.48, sc))
        # Directional wind-shear trailing dissipation wisp puff
        if local_ph > 0.25:
            diss_op = min(0.65, (local_ph - 0.25) / 0.75) * 0.52
            dx_trail = px - puff_dir * rx * (0.72 + 0.45 * local_ph)
            dy_trail = py - ry * (0.28 + 0.25 * local_ph)
            diss_d, _ = _scalloped_cloud_path(
                dx_trail, dy_trail, rx * 0.68, ry * 0.48, lobes=5, seed=c_seed + 41,
                phase=local_ph, flatten_bottom=0.14, bump_amp=0.20,
                stretch_x=eff_stretch * 1.24, shear_x=puff_shear * 1.35,
            )
            parts.append(f'<path d="{diss_d}" fill="{pal["sandstone"]}" opacity="{diss_op:.3f}"/>')
        parts.append("</g>")

    # 7. Kicked-up gravel/soil clods arcing clearly on gravity parabolas with motion streaks
    parts.append(
        _gravel_parabola_clods_svg(cx, cy, ph, d_sign, sc, spec, pal, master_op, vw, seed)
    )

    # 8. Sacred vibhuti warm-gold motes (for sacred_ash_dust)
    if spec["sacred_motes"] > 0:
        parts.append(
            _sacred_ash_motes_svg(
                cx, cy, ph, d_sign, sc, int(spec["sacred_motes"]), pal, master_op, seed
            )
        )

    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Battlefield Ground Plane & Real Vahana Demo Frame Renderer
# ---------------------------------------------------------------------------

def _battlefield_background_svg(width: int, height: int, bg: str, ground_y: float, uid: str, is_sacred: bool = False) -> str:
    """Warm Shin-chan crayon Kurukshetra / mythic battlefield ground plane & horizon."""
    pal = SACRED_ASH_PALETTE if is_sacred else PALETTE
    sky_top = "#ebe1cf" if is_sacred else PALETTE["sky_top"]
    sky_bot = bg or PALETTE["parchment"]
    g_hi = "#dfd4c1" if is_sacred else PALETTE["ground_hi"]
    g_mid = "#c4b59d" if is_sacred else PALETTE["ground_mid"]
    g_lo = "#9e8e78" if is_sacred else PALETTE["ground_lo"]
    horizon_y = ground_y - 115.0

    out: List[str] = [
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_ground" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{g_hi}"/>'
        f'<stop offset="48%" stop-color="{g_mid}"/>'
        f'<stop offset="100%" stop-color="{g_lo}"/>'
        f'</linearGradient>'
        f'</defs>',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{uid}_sky)"/>',
    ]

    out.append(
        f'<path d="M 0,{horizon_y + 20:.1f} '
        f'Q {width * 0.18:.1f},{horizon_y - 38:.1f} {width * 0.38:.1f},{horizon_y + 4:.1f} '
        f'Q {width * 0.62:.1f},{horizon_y - 44:.1f} {width * 0.84:.1f},{horizon_y - 8:.1f} '
        f'Q {width * 0.94:.1f},{horizon_y - 22:.1f} {width},{horizon_y + 8:.1f} '
        f'L {width},{ground_y:.1f} L 0,{ground_y:.1f} Z" '
        f'fill="{PALETTE["hill_far"]}" opacity="0.46"/>'
    )
    out.append(
        f'<path d="M 0,{horizon_y + 48:.1f} '
        f'Q {width * 0.25:.1f},{horizon_y + 12:.1f} {width * 0.52:.1f},{horizon_y + 38:.1f} '
        f'Q {width * 0.78:.1f},{horizon_y + 6:.1f} {width},{horizon_y + 36:.1f} '
        f'L {width},{ground_y + 20:.1f} L 0,{ground_y + 20:.1f} Z" '
        f'fill="{PALETTE["hill_near"]}" opacity="0.38"/>'
    )

    out.append(
        f'<path d="M 0,{horizon_y + 64:.1f} '
        f'Q {width * 0.5:.1f},{horizon_y + 52:.1f} {width},{horizon_y + 66:.1f} '
        f'L {width},{height} L 0,{height} Z" fill="url(#{uid}_ground)"/>'
    )

    for i in range(9):
        ly = horizon_y + 84.0 + i * 24.0
        if ly > height - 10:
            break
        sx = 30.0 + (i * 117) % 180
        ex = width - 40.0 - ((i * 89) % 160)
        mid_x = (sx + ex) * 0.5
        out.append(
            f'<path d="M {sx:.1f},{ly:.1f} Q {mid_x:.1f},{ly + 3.5:.1f} {ex:.1f},{ly - 1.5:.1f}" '
            f'fill="none" stroke="{pal["umber"]}" stroke-width="{1.2 + (i % 3) * 0.45:.2f}" '
            f'stroke-linecap="round" opacity="{0.18 + (i % 3) * 0.06:.2f}"/>'
        )

    for p in range(14):
        px = 55.0 + ((p * 97) % (width - 110))
        py = ground_y + 18.0 + ((p * 43) % max(20, int(height - ground_y - 32)))
        pr = 2.5 + (p % 4) * 1.4
        pd = _gravel_clod_path(px, py, pr, p * 0.7, 1300 + p * 13)
        out.append(f'<path d="{pd}" fill="{pal["umber"]}" opacity="0.36"/>')

    return "".join(out)


def _render_demo_mount(
    species: str,
    gait: str,
    phase: float,
    mx: float,
    ground_y: float,
    mscale: float,
    view: str,
) -> Tuple[str, List[Tuple[float, float, float, bool]]]:
    """Render a real Vahana mount (nandi, simha, airavata, ashva, garuda, hamsa, mayura, uluka)
    with built-in oval dust/wind disabled so our refined FX renders cleanly in back/front layers.

    Returns (mount_svg, list_of_(foot_world_x, foot_world_y, dust_phase, is_far)).
    """
    sp = (species or "nandi").lower()
    if sp in _AVIAN_ALIASES:
        import vahana_motion
        b_sp = _AVIAN_ALIASES[sp]
        b_mode = gait if gait in vahana_motion.FLIGHT_SPECS else "wingbeat"
        b_view = "three_quarter" if view == "aerial_34" else (view if view in ("side", "front", "three_quarter") else "side")
        # Keep bird well-framed vertically with zero top-border clipping
        bird_y = ground_y - 125.0 * (mscale / 0.56)
        am_b = vahana_motion.animate_bird(
            species=b_sp, phase=phase, mode=b_mode,
            x=mx, y=bird_y, scale=mscale, flip=False,
            wind=False, shadow=True, view=b_view,
        )
        return am_b.svg(), [(mx, bird_y, phase, False)]

    if sp == "ashva":
        try:
            import animal_motion
            act = "gallop" if gait in ("gallop", "charge", "pounce_maul") else ("trot" if gait == "trot" else "walk")
            svg_obj = animal_motion.animate_animal(
                "ashva", action=act, phase=phase, x=mx, y=ground_y - 6.0 * mscale,
                scale=mscale, flip=False, view=view, standalone=False,
                dust=False, shadow=True,
            )
            mount_svg = str(svg_obj)
            impacts = [
                (mx - 145.0 * mscale, ground_y, phase, True),
                (mx - 95.0 * mscale, ground_y, (phase + 0.18) % 1.0, False),
                (mx + 65.0 * mscale, ground_y, (phase + 0.54) % 1.0, False),
            ]
            return mount_svg, impacts
        except Exception:
            sp = "nandi"

    import vahana_motion
    vm_species = sp if sp in ("nandi", "simha", "airavata", "mahisha", "lion") else "nandi"
    vm_gait = gait if gait in vahana_motion.GAIT_SPECS else "gallop"
    vm_view = view if view in ("side", "front", "three_quarter") else "side"
    am = vahana_motion.animate_quadruped(
        species=vm_species,
        phase=phase,
        gait=vm_gait,
        x=mx,
        y=ground_y,
        scale=mscale,
        flip=False,
        dust=False,
        shadow=True,
        view=vm_view,
    )
    mount_svg = am.svg()

    impacts: List[Tuple[float, float, float, bool]] = []
    for fx_local, age, is_far in (am.foot_impacts or []):
        wx = mx + fx_local * mscale
        impacts.append((wx, ground_y, _clamp(age, 0.08, 0.92), bool(is_far)))

    if not impacts:
        impacts = [
            (mx - 150.0 * mscale, ground_y, _clamp(phase, 0.12, 0.85), True),
            (mx - 95.0 * mscale, ground_y, _clamp((phase + 0.20) % 1.0, 0.15, 0.85), False),
        ]
    return mount_svg, impacts


def hoof_dust_demo_frame(
    preset: str = "hoof_gallop_billow",
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    species: Optional[str] = None,
) -> str:
    """Render a standalone 1280x720 SVG demo frame showing a real Vahana/mount
    ('nandi', 'simha', 'airavata', 'ashva', 'garuda', 'hamsa', 'mayura', 'uluka')
    with painterly warm-crayon hoof dust, seismic stomp rings, or avian wing-wash trails.
    """
    preset_key = preset if isinstance(preset, str) and preset in DUST_PRESETS else "hoof_gallop_billow"
    spec = DUST_PRESETS[preset_key]
    sp = (str(species) if species else spec["default_species"]).strip().lower()
    gait = spec["default_gait"]
    ph = _safe_float(phase, 0.5, 0.0, 1.0)
    vw = _normalize_view(view)
    width = _safe_int(width, 1280, lo=320, hi=3840)
    height = _safe_int(height, 720, lo=240, hi=2160)
    bg = _sanitize_bg(bg, PALETTE["parchment"])
    gid = _sanitize_uid(uid, "hd_demo")
    is_sacred = spec["palette"] == "sacred_ash"
    is_avian = bool(spec.get("wing_wash_maneuver")) or (sp in _AVIAN_ALIASES)

    ground_y = height * 0.78
    mount_x = width * (0.56 if vw == "side" else 0.50)
    if is_avian:
        mscale = 0.54 * (height / 720.0)
    elif sp == "airavata":
        mscale = 0.56 * (height / 720.0)
    elif sp == "ashva":
        mscale = 0.58 * (height / 720.0)
    else:
        mscale = 0.66 * (height / 720.0)

    mount_svg, impacts = _render_demo_mount(sp, gait, ph, mount_x, ground_y, mscale, vw)

    back_dust: List[str] = []
    front_dust: List[str] = []

    if spec.get("cloud_break_rings"):
        bird_y = impacts[0][1] if impacts else (ground_y - 125.0 * (height / 720.0))
        back_dust.append(
            render_wing_wash_svg(
                x=mount_x, y=bird_y, phase=ph, species=sp, maneuver="swoop",
                direction=1, scale=0.98 * (height / 720.0), intensity=0.95,
                view=vw, ground_y=None, uid=f"{gid}_cb_ww",
            )
        )
        front_dust.append(
            render_cloud_break_ring_svg(
                x=mount_x - 55.0 * (height / 720.0), y=bird_y + 8.0 * (height / 720.0),
                phase=ph, direction=1, scale=1.08 * (height / 720.0),
                intensity=1.12, view=vw, uid=f"{gid}_cb_ring",
            )
        )
    elif is_avian:
        maneuver = spec.get("wing_wash_maneuver") or "takeoff"
        bird_y = impacts[0][1] if impacts else (ground_y - 125.0 * (height / 720.0))
        gy_arg = ground_y if (maneuver in ("takeoff", "landing") and vw != "aerial_34") else None
        back_dust.append(
            render_wing_wash_svg(
                x=mount_x, y=bird_y, phase=ph, species=sp, maneuver=maneuver,
                direction=1, scale=1.08 * (height / 720.0), intensity=1.10,
                view=vw, ground_y=gy_arg, uid=f"{gid}_ww_bk",
            )
        )
        # Subtle foreground feather-gust & vortex layer in front of lower wing edge
        front_dust.append(
            render_wing_wash_svg(
                x=mount_x, y=bird_y + 18.0 * (height / 720.0),
                phase=_clamp(ph * 0.92 + 0.06, 0.02, 0.98),
                species=sp, maneuver=maneuver, direction=1,
                scale=0.82 * (height / 720.0), intensity=0.58,
                view=vw, ground_y=None, uid=f"{gid}_ww_fr",
            )
        )
    elif preset == "heavy_stomp_plume":
        stomp_x = mount_x + (55.0 if vw == "side" else 0.0) * mscale
        back_dust.append(
            render_hoof_dust_svg(
                stomp_x - 85.0 * mscale, ground_y - 4.0,
                phase=_clamp(ph * 0.9 + 0.08, 0.05, 0.95),
                preset="hoof_trot_puff", direction=1,
                scale=1.18 * (height / 720.0), intensity=0.88, view=vw,
                uid=f"{gid}_bk0",
            )
        )
        front_dust.append(
            render_hoof_dust_svg(
                stomp_x, ground_y + 2.0,
                phase=ph, preset="heavy_stomp_plume", direction=1,
                scale=1.24 * (height / 720.0), intensity=1.14, view=vw,
                uid=f"{gid}_fr0",
            )
        )
    elif preset == "skid_brake_trail":
        skid_x = mount_x + 35.0 * mscale
        back_dust.append(
            render_hoof_dust_svg(
                mount_x - 108.0 * mscale, ground_y - 2.0,
                phase=_clamp(ph * 0.85 + 0.12, 0.08, 0.92),
                preset="hoof_gallop_billow", direction=1,
                scale=0.95 * (height / 720.0), intensity=0.82, view=vw,
                uid=f"{gid}_bk0",
            )
        )
        front_dust.append(
            render_hoof_dust_svg(
                skid_x, ground_y + 2.0,
                phase=ph, preset="skid_brake_trail", direction=1,
                scale=1.20 * (height / 720.0), intensity=1.12, view=vw,
                uid=f"{gid}_fr0",
            )
        )
    else:
        for idx, (fx, fy, f_age, is_far) in enumerate(impacts[:3]):
            dust_ph = _clamp(ph if idx == 0 else (ph * 0.72 + f_age * 0.28), 0.06, 0.94)
            d_scale = (0.98 if is_far else 1.20) * (height / 720.0)
            d_inten = 0.86 if is_far else 1.10
            frag = render_hoof_dust_svg(
                fx, fy + (0.0 if is_far else 3.0),
                phase=dust_ph, preset=preset, direction=1,
                scale=d_scale, intensity=d_inten, view=vw,
                uid=f"{gid}_d{idx}",
            )
            if is_far:
                back_dust.append(frag)
            else:
                front_dust.append(frag)

        if not front_dust:
            front_dust.append(
                render_hoof_dust_svg(
                    mount_x - 110.0 * mscale, ground_y + 3.0,
                    phase=ph, preset=preset, direction=1,
                    scale=1.18 * (height / 720.0), intensity=1.10, view=vw,
                    uid=f"{gid}_fr_hero",
                )
            )

    badge_title = f"{spec['label']}  |  {sp.title()} ({vw})"
    badge_sub = f"preset: {preset_key}  •  phase: {ph:.2f}"
    badge_w = max(440, int(len(badge_title) * 10.6 + 44))
    badge_svg = (
        f'<g transform="translate(28,24)">'
        f'<rect x="0" y="0" width="{badge_w}" height="58" rx="10" '
        f'fill="{PALETTE["parchment"]}" fill-opacity="0.90" '
        f'stroke="{PALETTE["umber"]}" stroke-width="2.0"/>'
        f'<text x="16" y="25" font-family="Georgia, serif" font-size="18" font-weight="bold" '
        f'fill="{PALETTE["ink"]}">{_xml_escape(badge_title)}</text>'
        f'<text x="16" y="46" font-family="Georgia, serif" font-size="13" '
        f'fill="{PALETTE["umber"]}">{_xml_escape(badge_sub)}</text>'
        f'</g>'
    )

    try:
        import crayon_human as _ch
        crayon_defs = _ch.DEFS
    except Exception:
        crayon_defs = (
            '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
            '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5"/>'
            '</filter>'
        )

    bg_svg = _battlefield_background_svg(width, height, bg, ground_y, gid, is_sacred=is_sacred)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">'
        f'<defs>{crayon_defs}</defs>'
        f'{bg_svg}'
        f'{"".join(back_dust)}'
        f'{mount_svg}'
        f'{"".join(front_dust)}'
        f'{badge_svg}'
        f'</svg>'
    )
