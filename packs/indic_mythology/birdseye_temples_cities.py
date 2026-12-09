"""Bird's-Eye Sacred Cities & Temple Complexes — 40° & 60° Pitch-Aware Painterly Module.

Renders iconic Indian mythology sacred cities, temple courtyards, and city ground
planes from true pitch-aware 40° (elevated high-angle) to 60° (steep bird's-eye)
perspectives in the strict warm grainy Shin-chan crayon aesthetic (zero pure black,
zero pure white, zero neon RGB, zero cold cyan).

Cities supported by ``birdseye_city_frame(...)``:
1. ``"golden_lanka_island"`` — Concentric golden fortress ramparts, pitch-aware
   terraced *shikhara* & *vimana* palaces, colonnaded *mandapa* halls, Ashoka
   Vatika lotus grove, flickering *diya* step rows, and warm-indigo ocean swells.
2. ``"ayodhya_sarayu_ghats"`` — Meandering Sarayu river bend, stepped sandstone
   ghats with flickering evening *diya* rows, grand royal palace quadrangle with
   mandala flagstone courtyards & colonnaded halls, and festive chariot avenues.
3. ``"dwarka_sea_fortress"`` — Island-city citadel linked by arched golden
   causeways over warm-indigo/sage sea swells, lotus-shaped harbor docks, mandala
   temple quadrangle, and soaring Dwarkadhish *shikharas*.
4. ``"kashi_aarti_riverfront"`` — Crescent Ganga riverfront with stepped ghats,
   dense pitch-aware temple clusters, drifting *diya* lamps on water, and warm
   dusk incense haze.
5. ``"kailash_sacred_peak"`` — Golden-ochre & warm-parchment terraced Kailasa
   peak, stepped stone Shiva shrine & Nandi *mandapa* courtyard, Manasarovar
   warm-indigo/sage alpine lake with ripples, and drifting Ghibli cloud sea.
6. ``"indraprastha_maya_palace"`` — Grand geometric mandala palace complex with
   Maya-Sabha reflective lotus pools, colonnaded sandstone *mandapas*, flagstone
   courtyard grids, Yamuna river bend, and royal avenues.
7. ``"kurukshetra_sacred_plain"`` — Sacred Brahma Sarovar stepped temple tank
   with golden island shrine, symmetrical ghat stairs lined with *diya* rows,
   courtyard pavilions, and warm sunlit plains.
8. ``"kashi_ghat_aarti"`` — Grand stepped warm-sandstone ghats descending to the
   Ganga in warm indigo-slate/sage-jade with floating glowing golden *diya* boats
   and twin ceremonial *aarti* fire lamps (zero cold cyan).
9. ``"rama_setu_bridge"`` — Foreshortened floating limestone causeway stretching
   across warm-indigo ocean waves with tiny foreshortened Vanara builders and
   golden sunlit surf foam.

Living Courtyard & Aerial Upgrades (v75):
- Optional foreshortened marching temple processions/devotees & caparisoned
  temple elephants with pitch-matched ground contact shadows
  (``include_procession=True`` or ``render_courtyard_procession(...)``).
- Optional overhead Pushpaka Vimana / Garuda silhouette flyover casting a
  smoothly gliding offset altitude shadow across temple courtyards and roofs
  (``aerial_flyover="pushpaka_vimana" | "garuda"`` or ``render_aerial_flyover(...)``).

Public API:
    birdseye_city_frame(
        city="golden_lanka_island",
        phase=0.5,
        time_of_day="golden_hour",
        width=1280,
        height=720,
        uid=None,
        camera_pitch_deg=50.0,
        pitch_sweep=None,
        include_procession=False,
        aerial_flyover=None,
    ) -> str
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Strict Warm Grainy Shin-chan Crayon Palette Constants
# ---------------------------------------------------------------------------
INK = "#2a1d14"
INK_SOFT = "#3d2b1f"
INK_PLUM = "#2e2238"
UMBER = "#5a3a22"
UMBER_LIGHT = "#7a5436"
BRONZE = "#8c5c26"
BRONZE_DEEP = "#6b431c"

PARCHMENT = "#f4ead6"
CREAM = "#f6ebd4"
IVORY = "#faf2dc"
CLOUD_CREAM = "#f2e6cf"
CLOUD_OCHRE = "#e6d4b6"
CLOUD_SHADE = "#cfb998"
VELLUM_EDGE = "#c7b08e"

GOLD_SHEEN = "#f8e8b4"
GOLD_BRIGHT = "#f2ce72"
GOLD_WARM = "#e4b24c"
GOLD_ANTIQUE = "#cc9234"
GOLD_DEEP = "#9e6b20"

SAFFRON = "#e49630"
MARIGOLD = "#eba83a"
AMBER_GLOW = "#f0c264"
AMBER_DEEP = "#d67e2c"
TERRACOTTA = "#c66a46"
TERRACOTTA_DARK = "#9e4d32"
VERMILION = "#c8442a"
CRIMSON = "#8e2d24"
LOTUS_PINK = "#de8a82"
LOTUS_ROSE = "#c85e62"

SANDSTONE_LIGHT = "#e6cca0"
SANDSTONE_MID = "#d4b280"
SANDSTONE_SHADE = "#b48e5e"
SANDSTONE_DEEP = "#8e6b42"
EARTH_WARM = "#c4a474"
EARTH_SHADE = "#a48458"

# Alpine / Stone Warm Tones (for Kailash & Mandapa Masonry)
STONE_IVORY = "#efe3cc"
STONE_WARM = "#d8c7ab"
STONE_SLATE = "#7a7068"
STONE_SHADOW = "#58504c"

# Foliage (warm emerald / olive / sage — zero neon)
LEAF_DARK = "#3b593e"
LEAF_MID = "#4f744c"
LEAF_BRIGHT = "#6c915a"
LEAF_SUN = "#94ad6c"

# Ocean & River Tones (warm-indigo & muted sage — zero cold cyan)
OCEAN_DEEP = "#3c4b5e"
OCEAN_MID = "#4f6174"
OCEAN_LIGHT = "#66798b"
OCEAN_CREST = "#8a9aa6"

SAGE_SEA_DEEP = "#485e64"
SAGE_SEA_MID = "#5b7372"
SAGE_SEA_LIGHT = "#738b83"

RIVER_DEEP = "#425466"
RIVER_MID = "#566b7a"
RIVER_LIGHT = "#6f848f"

DUSK_WATER_DEEP = "#313b50"
DUSK_WATER_MID = "#414e64"
DUSK_WATER_GLOW = "#6e5c62"

# Warm Parchment-Jade River & Ripple Tones (strictly 0 cold cyan)
PARCHMENT_JADE_LIGHT = "#d6d8be"
PARCHMENT_JADE_MID = "#9cb09e"
PARCHMENT_JADE_DEEP = "#6a8278"

# Layered Grove & Stone Flagstone & Architectural Umbra Tones
GROVE_MOSS = "#5f7a50"
GROVE_SHADOW = "#344835"
SAL_CANOPY_DEEP = "#2f4431"
SAL_CANOPY_MID = "#486843"
SAL_CANOPY_SUN = "#829e5e"
TERRACOTTA_SUN = "#d88358"
TERRACOTTA_SHADE = "#8a402a"
SLATE_JADE_DEEP = "#3a4f52"
SLATE_JADE_MID = "#526c6b"
SLATE_JADE_LIGHT = "#7d968c"
FLAGSTONE_WARM = "#e2caa0"
FLAGSTONE_PALE = "#ece0c6"
SHADOW_UMBRA = "#3b2618"

# Haze & Dusk Atmospheric Tones
HAZE_GOLD = "#edd09a"
HAZE_AMBER = "#e4b472"
HAZE_DUSK = "#c9967a"
HAZE_INCENSE = "#e8cca0"
HAZE_MOON = "#8a92a4"

# ---------------------------------------------------------------------------
# Public Registries & Documentation
# ---------------------------------------------------------------------------
SACRED_CITIES: Tuple[str, ...] = (
    "golden_lanka_island",
    "ayodhya_sarayu_ghats",
    "dwarka_sea_fortress",
    "kashi_aarti_riverfront",
    "kailash_sacred_peak",
    "indraprastha_maya_palace",
    "kurukshetra_sacred_plain",
    "kashi_ghat_aarti",
    "rama_setu_bridge",
)

AERIAL_FLYOVER_PRESETS: Tuple[str, ...] = (
    "pushpaka_vimana",
    "garuda",
)

TIME_OF_DAY_PRESETS: Tuple[str, ...] = (
    "golden_hour",
    "dawn",
    "noon",
    "dusk",
    "moonlit",
)

USAGE_NOTES: str = """
birdseye_temples_cities.py — Usage Notes (v96 Track 4: True 40° & 60° Aerial Temples, Palaces, Rivers, Forests & Cloud Parallax)
===============================================================================================================================

0. Track 4 v96 Architectural & Landscape Depth Upgrades:
   - Extruded 3D Nagara & Dravida *Shikhara* Spires & *Gopurams*: Sunlit NW terracotta/
     sandstone/gold facet bevels, recessed *bhumi* shadow grooves, grounded two-layer
     NW-to-SE directional sun-cast shadows, and multi-ribbon fluttering *dhvaja* flags.
   - 3D Temple Courtyards & *Mandapa* Halls: Recessed roof parapet inner-wall shadows,
     sunlit NW roof bevels, colonnade pillar capitals, and raised stepped mandala rims.
   - Sacred Rivers (Sarayu, Ganga, Yamuna, Manasarovar, Brahma Sarovar): Warm slate-jade
     depth currents, ghat shoreline shadows, animated warm parchment-jade ripples, and
     floating lotus blooms + drifting flickering *diya* glints (strictly 0 cold cyan).
   - Layered Banyan/Sal Forest Canopy Domes (``_forest_canopy_grove``): Unified deep
     forest undergrowth shadows, Y-sorted multi-lobe scalloped canopy domes with tree-cast
     shadows, dappled olive-gold sunlit crowns, and banyan aerial roots at 40°.
   - Multi-Plane Cloud-to-Ground Parallax Wisps (``_drifting_clouds``): Non-repetitive
     organic ground-plane dappled cloud shadows (0.65x), midground warm-parchment mist
     wisps (1.25x), and varied foreground sunlit cumulus banks & gossamer wisps (1.85x).

1. Primary API (100% Backward Compatible):
   svg = birdseye_city_frame(
       city="golden_lanka_island",   # golden_lanka_island | ayodhya_sarayu_ghats |
                                     # dwarka_sea_fortress | kashi_aarti_riverfront |
                                     # kailash_sacred_peak | indraprastha_maya_palace |
                                     # kurukshetra_sacred_plain | kashi_ghat_aarti |
                                     # rama_setu_bridge (short aliases supported)
       phase=0.5,                    # animation phase in [0.0, 1.0) — cyclic seamless loop
       time_of_day="golden_hour",    # golden_hour | dawn | noon | dusk | moonlit
       width=1280,                   # output SVG width in px (NaN/Inf safe)
       height=720,                   # output SVG height in px (NaN/Inf safe)
       uid=None,                     # optional unique ID prefix (auto-generated if omitted)
       camera_pitch_deg=50.0,        # 40.0 = elevated high-angle (true vanishing-point facades,
                                     # colonnaded mandapa pillars, soaring pancharatha shikharas,
                                     # multi-tier Dravida gopurams);
                                     # 60.0 = steep bird's-eye (concentric stepped vimana roof
                                     # tiers, vanishing-point stone courtyard flagstones, lotus
                                     # ponds, warm parchment-jade river ripples, crisp directional
                                     # sun-cast architectural shadows, cloud-to-ground parallax)
       pitch_sweep=None,             # optional (start_deg, end_deg), e.g. (40.0, 60.0),
                                     # for smooth cyclic 40° <-> 60° camera tilt motion
       include_procession=False,     # optional animated foreshortened marching devotees &
                                     # caparisoned temple elephants with pitch-matched shadows
       aerial_flyover=None,          # optional None | "pushpaka_vimana" | "garuda" overhead
                                     # flyover casting a smoothly gliding offset altitude shadow
   )

2. Track 4B v84 True Vanishing-Point Architecture & Multi-Plane Parallax Upgrades:
   - True Vanishing-Point Projection (``pitch_projection``): Pitch-coupled vanishing point
     (``vp_x``, ``vp_y``, ``vp_strength``) tapers mandapa halls, courtyard flagstones, and
     processional avenues toward the high horizon at 40° and opens roof plans crisply at 60°.
   - Elevated Nagara/Dravida *Shikhara* Spires & Tiered *Gopurams*: Pancharatha vertical
     ribs, *bhumi-amalaka* corner moldings, *gavaksha* arch carvings, tapered spire-shaped
     sun-cast shadows, and monumental multi-story Dravida *gopuram* gateways topped with
     barrel-vaulted *shala* roofs and 5 golden *kalasha* finials.
   - Stone Courtyard Flagstones & Sacred Rivers: Vanishing-point sandstone/parchment paver
     grids, inlaid mandala lotus paving, layered warm olive-emerald groves with directional
     canopy shadows, and sacred rivers with warm parchment-jade ripples (0 cold cyan).
   - Multi-Plane Cloud-to-Ground Parallax: Ground-plane drifting cloud shadow patches,
     mid-altitude atmospheric mist wisps, and high-altitude sunlit cumulus clouds drifting
     at distinct depth-scaled velocities across 40° and 60° views.

3. Living Courtyard Processions & Aerial Flyovers:
   - ``include_procession=True`` (or ``render_courtyard_procession(...)``): Animated
     foreshortened temple devotees and caparisoned temple elephants with contact shadows.
   - ``aerial_flyover="pushpaka_vimana" | "garuda"`` (or ``render_aerial_flyover(...)``):
     Soaring overhead silhouette casting a smoothly gliding offset altitude shadow.

4. Palette & Safety Guarantees:
   - 100% backward compatible, scoped SVG IDs via ``uid``, zero border clipping, full
     NaN/Inf safety, and strict warm grainy Shin-chan crayon palette compliance
     (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan 175-205 deg S>0.55).
""".strip()

_UID_COUNTER = 0


def _next_uid(prefix: str = "btc") -> str:
    global _UID_COUNTER
    _UID_COUNTER += 1
    return f"{prefix}_{_UID_COUNTER}"


def _sanitize_uid(uid: Optional[str], fallback_prefix: str = "btc") -> str:
    if uid is None:
        return _next_uid(fallback_prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", str(uid).strip())
    if not cleaned:
        return _next_uid(fallback_prefix)
    if cleaned[0].isdigit():
        cleaned = f"u_{cleaned}"
    return cleaned


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    return f


def _clamp(val: float, lo: float, hi: float) -> float:
    f = _safe_float(val, lo)
    if f < lo:
        return lo
    if f > hi:
        return hi
    return f


def _fmt(val: float, digits: int = 2) -> str:
    f = _safe_float(val, 0.0)
    if abs(f) < 1e-9:
        f = 0.0
    return f"{f:.{digits}f}"


def _resolve_city(city: Any) -> str:
    if isinstance(city, str):
        key = city.strip().lower().replace("-", "_").replace(" ", "_")
        if key in SACRED_CITIES:
            return key
        aliases = {
            "lanka": "golden_lanka_island",
            "golden_lanka": "golden_lanka_island",
            "suvarna_lanka": "golden_lanka_island",
            "ayodhya": "ayodhya_sarayu_ghats",
            "sarayu": "ayodhya_sarayu_ghats",
            "dwarka": "dwarka_sea_fortress",
            "dwaraka": "dwarka_sea_fortress",
            "dvaraka": "dwarka_sea_fortress",
            "kashi": "kashi_aarti_riverfront",
            "varanasi": "kashi_aarti_riverfront",
            "ganga": "kashi_aarti_riverfront",
            "kailash": "kailash_sacred_peak",
            "kailasa": "kailash_sacred_peak",
            "mount_kailash": "kailash_sacred_peak",
            "indraprastha": "indraprastha_maya_palace",
            "mayasabha": "indraprastha_maya_palace",
            "maya_sabha": "indraprastha_maya_palace",
            "hastinapura": "indraprastha_maya_palace",
            "kurukshetra": "kurukshetra_sacred_plain",
            "brahma_sarovar": "kurukshetra_sacred_plain",
            "dharmakshetra": "kurukshetra_sacred_plain",
            "kashi_ghat": "kashi_ghat_aarti",
            "dashashwamedh": "kashi_ghat_aarti",
            "dashashwamedh_ghat": "kashi_ghat_aarti",
            "ganga_aarti": "kashi_ghat_aarti",
            "rama_setu": "rama_setu_bridge",
            "ram_setu": "rama_setu_bridge",
            "ramasetu": "rama_setu_bridge",
            "setu_bandha": "rama_setu_bridge",
            "nal_setu": "rama_setu_bridge",
        }
        if key in aliases:
            return aliases[key]
    return "golden_lanka_island"


def _resolve_time_of_day(time_of_day: Any) -> str:
    if isinstance(time_of_day, str):
        key = time_of_day.strip().lower()
        if key in TIME_OF_DAY_PRESETS:
            return key
    return "golden_hour"


# ---------------------------------------------------------------------------
# Pitch-Aware 2.5D Projection Engine (40° Elevated High-Angle <-> 60° Bird's-Eye)
# ---------------------------------------------------------------------------

def pitch_projection(camera_pitch_deg: float = 50.0) -> Dict[str, float]:
    """Compute true 2.5D architectural projection parameters for camera pitch.

    Parameters
    ----------
    camera_pitch_deg:
        Camera downward pitch angle in degrees (clamped safely to ``[25.0, 75.0]``,
        calibrated for ``40.0`` elevated high-angle through ``60.0`` steep bird's-eye).
    """
    pitch = _clamp(_safe_float(camera_pitch_deg, 50.0), 25.0, 75.0)
    rad = math.radians(pitch)
    sin_p = math.sin(rad)
    cos_p = math.cos(rad)
    tan_p = max(0.35, math.tan(rad))

    # Normalized blend t_steep: 0.0 at 40°, 1.0 at 60°
    t_steep = _clamp((pitch - 40.0) / 20.0, 0.0, 1.0)
    facade_weight = 1.0 - t_steep
    roof_plan_weight = t_steep

    # Ground-plane vertical foreshortening relative to 50° neutral
    ref_sin = math.sin(math.radians(50.0))
    ref_cos = math.cos(math.radians(50.0))
    ground_y_scale = _clamp(sin_p / ref_sin, 0.72, 1.24)
    elev_scale = _clamp(cos_p / ref_cos, 0.48, 1.48)

    # At 40° the ground plane shifts slightly downward to open high-angle sky/horizon haze
    horizon_shift = (1.0 - t_steep) * 28.0 - t_steep * 8.0
    horizon_band_h = max(0.0, (1.0 - t_steep) * 86.0)

    # Directional sunlight drop shadow projection (NW sun -> SE cast, crisp & pitch-proportional)
    shadow_factor = _clamp(1.0 / tan_p, 0.46, 1.55)
    shadow_dx = 22.0 * shadow_factor
    shadow_dy = 13.5 * shadow_factor * ground_y_scale

    # True vanishing-point convergence (stronger horizon taper at 40°, flatter plan at 60°)
    vp_x = 640.0
    vp_y = -420.0 - 580.0 * t_steep
    vp_strength = 0.22 * (1.0 - t_steep) + 0.08 * t_steep

    # Multi-plane cloud-to-ground parallax separation (wider cast separation for crisp altitude read)
    cloud_shadow_dx = 54.0 + 28.0 * t_steep
    cloud_shadow_dy = 58.0 + 34.0 * t_steep

    return {
        "pitch_deg": pitch,
        "sin_p": sin_p,
        "cos_p": cos_p,
        "t_steep": t_steep,
        "facade_weight": facade_weight,
        "roof_plan_weight": roof_plan_weight,
        "ground_y_scale": ground_y_scale,
        "elev_scale": elev_scale,
        "horizon_shift": horizon_shift,
        "horizon_band_h": horizon_band_h,
        "shadow_dx": shadow_dx,
        "shadow_dy": shadow_dy,
        "cloud_shadow_dx": cloud_shadow_dx,
        "cloud_shadow_dy": cloud_shadow_dy,
        "vp_x": vp_x,
        "vp_y": vp_y,
        "vp_strength": vp_strength,
    }


def _proj_y(y: float, proj: Dict[str, float], anchor_y: float = 385.0) -> float:
    """Project a ground-plane Y coordinate according to camera pitch."""
    return anchor_y + (y - anchor_y) * proj["ground_y_scale"] + proj["horizon_shift"]


def _proj_ry(ry: float, proj: Dict[str, float]) -> float:
    """Project a ground-plane Y radius / depth according to camera pitch."""
    return max(1.0, ry * proj["ground_y_scale"])


def _vp_scale(py: float, proj: Dict[str, float]) -> float:
    """Return vanishing-point lateral perspective scale at projected screen Y."""
    vp_s = proj.get("vp_strength", 0.14)
    norm = _clamp((py - 360.0) / 360.0, -1.2, 1.2)
    return _clamp(1.0 + norm * vp_s, 0.72, 1.26)


def _vp_x(x: float, py: float, proj: Dict[str, float]) -> float:
    """Apply true vanishing-point horizontal convergence toward (vp_x, vp_y)."""
    vpx = proj.get("vp_x", 640.0)
    return vpx + (x - vpx) * _vp_scale(py, proj)


def _time_profile(tod: str) -> Dict[str, Any]:
    """Return warm lighting & atmospheric parameters for each time of day."""
    profiles: Dict[str, Dict[str, Any]] = {
        "golden_hour": {
            "sun_color": GOLD_SHEEN,
            "haze_color": HAZE_AMBER,
            "horizon_top": HAZE_GOLD,
            "horizon_mid": HAZE_AMBER,
            "wash_color": AMBER_GLOW,
            "wash_opacity": 0.12,
            "shadow_color": UMBER,
            "shadow_opacity": 0.28,
            "diya_boost": 1.00,
            "cloud_fill": IVORY,
            "cloud_mid": CLOUD_CREAM,
            "cloud_shade": CLOUD_OCHRE,
            "water_tint": GOLD_BRIGHT,
            "water_tint_op": 0.24,
        },
        "dawn": {
            "sun_color": CREAM,
            "haze_color": LOTUS_PINK,
            "horizon_top": LOTUS_PINK,
            "horizon_mid": HAZE_GOLD,
            "wash_color": HAZE_GOLD,
            "wash_opacity": 0.11,
            "shadow_color": INK_PLUM,
            "shadow_opacity": 0.23,
            "diya_boost": 0.74,
            "cloud_fill": IVORY,
            "cloud_mid": CLOUD_CREAM,
            "cloud_shade": LOTUS_PINK,
            "water_tint": LOTUS_PINK,
            "water_tint_op": 0.18,
        },
        "noon": {
            "sun_color": IVORY,
            "haze_color": PARCHMENT,
            "horizon_top": PARCHMENT,
            "horizon_mid": CLOUD_CREAM,
            "wash_color": PARCHMENT,
            "wash_opacity": 0.05,
            "shadow_color": UMBER,
            "shadow_opacity": 0.22,
            "diya_boost": 0.56,
            "cloud_fill": IVORY,
            "cloud_mid": CLOUD_CREAM,
            "cloud_shade": CLOUD_SHADE,
            "water_tint": CREAM,
            "water_tint_op": 0.14,
        },
        "dusk": {
            "sun_color": AMBER_DEEP,
            "haze_color": HAZE_DUSK,
            "horizon_top": INK_PLUM,
            "horizon_mid": HAZE_DUSK,
            "wash_color": INK_PLUM,
            "wash_opacity": 0.19,
            "shadow_color": INK_PLUM,
            "shadow_opacity": 0.34,
            "diya_boost": 1.22,
            "cloud_fill": HAZE_GOLD,
            "cloud_mid": HAZE_DUSK,
            "cloud_shade": UMBER_LIGHT,
            "water_tint": AMBER_DEEP,
            "water_tint_op": 0.28,
        },
        "moonlit": {
            "sun_color": PARCHMENT,
            "haze_color": HAZE_MOON,
            "horizon_top": DUSK_WATER_DEEP,
            "horizon_mid": HAZE_MOON,
            "wash_color": DUSK_WATER_DEEP,
            "wash_opacity": 0.30,
            "shadow_color": INK_PLUM,
            "shadow_opacity": 0.36,
            "diya_boost": 1.25,
            "cloud_fill": PARCHMENT,
            "cloud_mid": CLOUD_SHADE,
            "cloud_shade": OCEAN_LIGHT,
            "water_tint": PARCHMENT,
            "water_tint_op": 0.16,
        },
    }
    return profiles.get(tod, profiles["golden_hour"])


# ---------------------------------------------------------------------------
# Reusable Pitch-Aware Painterly Crayon Primitives
# ---------------------------------------------------------------------------

def _shared_defs(u: str, tod_prof: Dict[str, Any]) -> str:
    """Unique-ID warm Shin-chan crayon paper grain, diya halos, and horizon haze."""
    return (
        f'<filter id="{u}_paper" x="0%" y="0%" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.72" numOctaves="3" seed="19" result="n"/>'
        f'<feColorMatrix type="matrix" values="'
        f'0.18 0 0 0 0.80  0 0.16 0 0 0.72  0 0 0.12 0 0.56  0 0 0 0.30 0"/>'
        f'</filter>'
        f'<radialGradient id="{u}_diya_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.94"/>'
        f'<stop offset="32%" stop-color="{AMBER_GLOW}" stop-opacity="0.60"/>'
        f'<stop offset="68%" stop-color="{SAFFRON}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{AMBER_DEEP}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_aarti_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.88"/>'
        f'<stop offset="28%" stop-color="{AMBER_GLOW}" stop-opacity="0.54"/>'
        f'<stop offset="62%" stop-color="{SAFFRON}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{TERRACOTTA}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_incense_puff" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{HAZE_INCENSE}" stop-opacity="0.34"/>'
        f'<stop offset="55%" stop-color="{HAZE_DUSK}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{HAZE_DUSK}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_horizon_mist" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{tod_prof["horizon_top"]}" stop-opacity="0.72"/>'
        f'<stop offset="46%" stop-color="{tod_prof["horizon_mid"]}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{tod_prof["haze_color"]}" stop-opacity="0.0"/>'
        f'</linearGradient>'
    )


def _high_angle_horizon_band(u: str, proj: Dict[str, float]) -> str:
    """Atmospheric distant sunlit horizon mist band visible at 40° elevated angle."""
    bh = proj["horizon_band_h"]
    if bh < 4.0:
        return ""
    return (
        f'<rect x="0" y="0" width="1280" height="{_fmt(bh * 1.65)}" '
        f'fill="url(#{u}_horizon_mist)"/>'
    )


def _temple_dhvaja_flag(
    x: float,
    y: float,
    scale: float,
    phase: float,
    flag_col: str = VERMILION,
    trim_col: str = GOLD_SHEEN,
) -> str:
    """Fluttering swallowtail temple dhvaja flag with multi-harmonic wave & sunlit crest."""
    s = _clamp(_safe_float(scale, 1.0), 0.3, 3.0)
    ph = _safe_float(phase, 0.0)
    w1 = math.sin(ph * math.tau) * 4.8 * s
    w2 = math.cos(ph * math.tau + 0.9) * 3.4 * s
    w3 = math.sin(ph * math.tau * 2.0 + 0.4) * 2.1 * s
    L = 32.0 * s
    H = 7.2 * s
    p0x, p0y = x, y
    p1x, p1y = x + L, y - 2.6 * s + w1 + w3
    notch_x, notch_y = x + L * 0.70, y + H * 0.52 + w2 * 0.85
    p2x, p2y = x + L * 0.94, y + H + 0.8 * s + w2
    # Lower trailing silk streamer ribbon
    st_x, st_y = x + L * 0.86, y + H * 1.42 + w2 * 1.15
    return (
        f'<path d="M {_fmt(p0x + 0.5 * s)},{_fmt(p0y + H * 0.9)} '
        f'Q {_fmt(x + L * 0.40)},{_fmt(y + H * 1.25 + w2 * 0.7)} {_fmt(st_x)},{_fmt(st_y)}" '
        f'fill="none" stroke="{MARIGOLD}" stroke-width="{_fmt(1.25 * s)}" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M {_fmt(p0x)},{_fmt(p0y)} '
        f'Q {_fmt(x + L * 0.46)},{_fmt(y - 4.8 * s + w1 * 0.62)} {_fmt(p1x)},{_fmt(p1y)} '
        f'L {_fmt(notch_x)},{_fmt(notch_y)} '
        f'L {_fmt(p2x)},{_fmt(p2y)} '
        f'Q {_fmt(x + L * 0.44)},{_fmt(y + H + 2.4 * s + w2 * 0.55)} {_fmt(p0x)},{_fmt(p0y + H)} Z" '
        f'fill="{flag_col}" stroke="{INK}" stroke-width="{_fmt(1.0 * s)}" stroke-linejoin="round"/>'
        f'<path d="M {_fmt(p0x + 1.8 * s)},{_fmt(p0y + 1.3 * s)} '
        f'Q {_fmt(x + L * 0.42)},{_fmt(y - 2.6 * s + w1 * 0.55)} {_fmt(x + L * 0.76)},{_fmt(y - 0.8 * s + w1 * 0.78)}" '
        f'fill="none" stroke="{trim_col}" stroke-width="{_fmt(1.25 * s)}" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M {_fmt(p0x + 2.2 * s)},{_fmt(p0y + H * 0.52)} '
        f'Q {_fmt(x + L * 0.40)},{_fmt(y + H * 0.28 + w1 * 0.45)} {_fmt(x + L * 0.64)},{_fmt(y + H * 0.50 + w2 * 0.55)}" '
        f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(0.85 * s)}" stroke-linecap="round" opacity="0.65"/>'
        f'<circle cx="{_fmt(p0x)}" cy="{_fmt(p0y - 0.6 * s)}" r="{_fmt(1.7 * s)}" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(0.65 * s)}"/>'
    )


def _shikhara_spire(
    cx: float,
    cy: float,
    scale: float,
    *,
    base_col: str = GOLD_WARM,
    mid_col: str = GOLD_BRIGHT,
    shade_col: str = GOLD_ANTIQUE,
    deep_col: str = GOLD_DEEP,
    flag_phase: float = 0.0,
    with_flag: bool = True,
    flag_col: str = VERMILION,
    shadow_op: float = 0.28,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """Pitch-aware 2.5D Nagara/Dravida pancharatha temple spire with true cast shadow.

    - At 40° (elevated high-angle): tall double-stepped jagati plinth, recessed
      sanctum portal with warm lamp glint, curvilinear pancharatha shikhara with
      vertical bhadra ribs, bhumi-amalaka moldings, gavaksha arches, and
      urushringa corner turrets.
    - At 60° (steep bird's-eye): foreshortened elevation revealing concentric
      stepped vimana roof tiers, radial-ribbed sunlit amalaka capstone, and a
      crisp tapered spire-shaped directional sun-cast architectural shadow.
    """
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    s = _clamp(_safe_float(scale, 1.0), 0.25, 3.0)
    elev = proj["elev_scale"]
    g_sy = proj["ground_y_scale"]
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]

    w = 37.0 * s
    h = 68.0 * s * elev
    base_d = 18.5 * s * g_sy
    sdx = proj["shadow_dx"] * 1.65 * s
    sdy = proj["shadow_dy"] * 1.48 * s

    parts: List[str] = []

    # 1. Directional Sun-Cast Tapered Spire Shadow (soft penumbra + crisp umbra)
    sh_tip_x = cx + sdx * 2.25
    sh_tip_y = cy + base_d * 0.45 + sdy * 2.15
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - w * 0.78)},{_fmt(cy + base_d * 0.34)} '
        f'{_fmt(cx + w * 0.78)},{_fmt(cy - base_d * 0.16)} '
        f'{_fmt(cx + w * 0.62 + sdx * 1.15)},{_fmt(cy + base_d * 0.05 + sdy * 1.12)} '
        f'{_fmt(sh_tip_x)},{_fmt(sh_tip_y)} '
        f'{_fmt(cx - w * 0.12 + sdx * 1.18)},{_fmt(cy + base_d * 0.72 + sdy * 1.15)}" '
        f'fill="{UMBER}" opacity="{_fmt(_clamp(shadow_op * 0.72, 0.12, 0.42))}"/>'
    )
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - w * 0.56)},{_fmt(cy + base_d * 0.30)} '
        f'{_fmt(cx + w * 0.68)},{_fmt(cy - base_d * 0.10)} '
        f'{_fmt(cx + w * 0.42 + sdx * 0.92)},{_fmt(cy + base_d * 0.12 + sdy * 0.90)} '
        f'{_fmt(cx + sdx * 1.75)},{_fmt(cy + base_d * 0.42 + sdy * 1.68)} '
        f'{_fmt(cx - w * 0.12 + sdx * 0.78)},{_fmt(cy + base_d * 0.64 + sdy * 0.80)}" '
        f'fill="{SHADOW_UMBRA}" opacity="{_fmt(_clamp(shadow_op * (0.95 + 0.25 * rw), 0.18, 0.50))}"/>'
    )

    # 2. Stepped Jagati Plinth (lower terrace + carved plinth facade prominent at 40°)
    plinth_h = (12.5 * s * elev) * (0.42 + 0.72 * fw)
    pw = w * 0.88
    pd = base_d * 0.90
    # Lower stepped jagati rim
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - pw * 1.09)},{_fmt(cy + plinth_h * 0.55)} '
        f'{_fmt(cx)},{_fmt(cy + pd * 1.09 + plinth_h * 0.55)} '
        f'{_fmt(cx + pw * 1.09)},{_fmt(cy + plinth_h * 0.55)} '
        f'{_fmt(cx)},{_fmt(cy - pd * 1.05 + plinth_h * 0.55)}" '
        f'fill="{shade_col}" stroke="{INK}" stroke-width="{_fmt(1.2 * s)}" stroke-linejoin="round"/>'
    )
    # Front vertical plinth facades
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - pw)},{_fmt(cy)} '
        f'{_fmt(cx)},{_fmt(cy + pd)} '
        f'{_fmt(cx)},{_fmt(cy + pd + plinth_h)} '
        f'{_fmt(cx - pw)},{_fmt(cy + plinth_h)}" '
        f'fill="{base_col}" stroke="{INK}" stroke-width="{_fmt(1.3 * s)}" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx)},{_fmt(cy + pd)} '
        f'{_fmt(cx + pw)},{_fmt(cy)} '
        f'{_fmt(cx + pw)},{_fmt(cy + plinth_h)} '
        f'{_fmt(cx)},{_fmt(cy + pd + plinth_h)}" '
        f'fill="{shade_col}" stroke="{INK}" stroke-width="{_fmt(1.3 * s)}" stroke-linejoin="round"/>'
    )
    # Recessed carved garbhagriha sanctum arch & pilasters on front-left facade at 40°
    if fw > 0.16:
        arch_op = _clamp(fw * 1.18, 0.0, 0.96)
        ax = cx - pw * 0.48
        ay = cy + pd * 0.52 + plinth_h
        aw = 6.8 * s
        ah = max(3.2 * s, plinth_h * 0.76)
        parts.append(
            f'<path d="M {_fmt(ax - aw * 0.54)},{_fmt(ay)} '
            f'L {_fmt(ax - aw * 0.54)},{_fmt(ay - ah * 0.62)} '
            f'Q {_fmt(ax)},{_fmt(ay - ah * 1.16)} {_fmt(ax + aw * 0.54)},{_fmt(ay - ah * 0.62)} '
            f'L {_fmt(ax + aw * 0.54)},{_fmt(ay)} Z" '
            f'fill="{INK_SOFT}" stroke="{INK}" stroke-width="{_fmt(0.95 * s)}" opacity="{_fmt(arch_op)}"/>'
            f'<circle cx="{_fmt(ax)}" cy="{_fmt(ay - ah * 0.36)}" r="{_fmt(2.2 * s)}" '
            f'fill="{AMBER_GLOW}" opacity="{_fmt(arch_op * 0.92)}"/>'
            f'<circle cx="{_fmt(ax)}" cy="{_fmt(ay - ah * 0.36)}" r="{_fmt(1.0 * s)}" '
            f'fill="{GOLD_SHEEN}" opacity="{_fmt(arch_op)}"/>'
        )
        # Carved corner pilaster moldings on shaded right plinth face
        for pf in (0.28, 0.68):
            px_l = cx + pw * pf
            py_t = cy + pd * (1.0 - pf)
            parts.append(
                f'<line x1="{_fmt(px_l)}" y1="{_fmt(py_t + 1.0 * s)}" '
                f'x2="{_fmt(px_l)}" y2="{_fmt(py_t + plinth_h - 1.0 * s)}" '
                f'stroke="{deep_col}" stroke-width="{_fmt(1.1 * s)}" opacity="{_fmt(arch_op * 0.75)}"/>'
            )

    # Plinth top diamond deck with sunlit NW rim & cast spire base shadow on deck
    top_deck_col = GOLD_SHEEN if mid_col == GOLD_BRIGHT else SANDSTONE_LIGHT
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - pw)},{_fmt(cy)} '
        f'{_fmt(cx)},{_fmt(cy - pd)} '
        f'{_fmt(cx + pw)},{_fmt(cy)} '
        f'{_fmt(cx)},{_fmt(cy + pd)}" '
        f'fill="{top_deck_col}" stroke="{INK}" stroke-width="{_fmt(1.4 * s)}" stroke-linejoin="round"/>'
        f'<polyline points="{_fmt(cx - pw)},{_fmt(cy)} {_fmt(cx)},{_fmt(cy - pd)}" '
        f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.35 * s)}" opacity="0.72"/>'
        f'<polygon points="'
        f'{_fmt(cx)},{_fmt(cy - pd * 0.22)} '
        f'{_fmt(cx + pw * 0.88)},{_fmt(cy + pd * 0.04)} '
        f'{_fmt(cx + pw * 0.42)},{_fmt(cy + pd * 0.56)} '
        f'{_fmt(cx - pw * 0.14)},{_fmt(cy + pd * 0.42)}" '
        f'fill="{SHADOW_UMBRA}" opacity="0.24"/>'
    )

    # 3. 5 Tiered Curvilinear Pancharatha Shikhara / Stepped Vimana Stories
    tiers = [
        (0.68, 0.00, 0.21, base_col, shade_col, mid_col),
        (0.56, 0.20, 0.40, mid_col, base_col, top_deck_col),
        (0.44, 0.39, 0.58, top_deck_col if mid_col == GOLD_BRIGHT else mid_col, shade_col, mid_col),
        (0.32, 0.57, 0.75, mid_col, deep_col, top_deck_col),
        (0.21, 0.74, 0.89, top_deck_col if mid_col == GOLD_BRIGHT else mid_col, deep_col, GOLD_BRIGHT),
    ]
    for tidx, (tw_frac, y0_frac, y1_frac, left_c, right_c, roof_c) in enumerate(tiers):
        y0 = cy - h * y0_frac
        y1 = cy - h * y1_frac
        tw0 = w * tw_frac
        tw1 = w * (tw_frac * (0.81 + 0.08 * rw))
        td0 = base_d * tw_frac * (0.74 + 0.40 * rw)
        td1 = base_d * (tw_frac * 0.81) * (0.74 + 0.40 * rw)

        # Left sunlit tapered face
        parts.append(
            f'<polygon points="'
            f'{_fmt(cx - tw0)},{_fmt(y0)} '
            f'{_fmt(cx)},{_fmt(y0 + td0)} '
            f'{_fmt(cx)},{_fmt(y1 + td1)} '
            f'{_fmt(cx - tw1)},{_fmt(y1)}" '
            f'fill="{left_c}" stroke="{INK}" stroke-width="{_fmt(1.1 * s)}" stroke-linejoin="round"/>'
        )
        # Right shaded tapered face
        parts.append(
            f'<polygon points="'
            f'{_fmt(cx)},{_fmt(y0 + td0)} '
            f'{_fmt(cx + tw0)},{_fmt(y0)} '
            f'{_fmt(cx + tw1)},{_fmt(y1)} '
            f'{_fmt(cx)},{_fmt(y1 + td1)}" '
            f'fill="{right_c}" stroke="{INK}" stroke-width="{_fmt(1.1 * s)}" stroke-linejoin="round"/>'
        )
        # Central pancharatha bhadra vertical projection rib & gavaksha carving
        rib_w0 = tw0 * 0.34
        rib_w1 = tw1 * 0.34
        parts.append(
            f'<polygon points="'
            f'{_fmt(cx - rib_w0)},{_fmt(y0 + td0 * 0.66)} '
            f'{_fmt(cx)},{_fmt(y0 + td0 * 1.06)} '
            f'{_fmt(cx)},{_fmt(y1 + td1 * 1.06)} '
            f'{_fmt(cx - rib_w1)},{_fmt(y1 + td1 * 0.66)}" '
            f'fill="{GOLD_SHEEN if tidx % 2 == 0 else mid_col}" stroke="{INK_SOFT}" '
            f'stroke-width="{_fmt(0.75 * s)}" opacity="0.82"/>'
        )
        # Bhumi-amalaka corner cornice bead accent (authentic Nagara detailing)
        if s >= 0.72:
            parts.append(
                f'<circle cx="{_fmt(cx - tw1 * 0.94)}" cy="{_fmt(y1 + 0.8 * s)}" r="{_fmt(1.7 * s)}" '
                f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(0.65 * s)}"/>'
                f'<circle cx="{_fmt(cx + tw1 * 0.94)}" cy="{_fmt(y1 + 0.8 * s)}" r="{_fmt(1.6 * s)}" '
                f'fill="{shade_col}" stroke="{INK}" stroke-width="{_fmt(0.65 * s)}"/>'
            )
        # Concentric stepped vimana roof terrace (extra prominent at 60° steep bird's-eye)
        parts.append(
            f'<polygon points="'
            f'{_fmt(cx - tw1)},{_fmt(y1)} '
            f'{_fmt(cx)},{_fmt(y1 - td1)} '
            f'{_fmt(cx + tw1)},{_fmt(y1)} '
            f'{_fmt(cx)},{_fmt(y1 + td1)}" '
            f'fill="{roof_c}" stroke="{INK}" stroke-width="{_fmt(1.0 * s)}" stroke-linejoin="round"/>'
        )
        # Sunlit NW facet edge bevel + recessed horizontal bhumi shadow groove
        sun_bevel = GOLD_SHEEN if left_c in (GOLD_WARM, GOLD_BRIGHT, GOLD_SHEEN) else (
            TERRACOTTA_SUN if left_c == TERRACOTTA else IVORY
        )
        parts.append(
            f'<line x1="{_fmt(cx - tw0 * 0.92)}" y1="{_fmt(y0 + td0 * 0.10)}" '
            f'x2="{_fmt(cx - tw1 * 0.92)}" y2="{_fmt(y1 + td1 * 0.10)}" '
            f'stroke="{sun_bevel}" stroke-width="{_fmt(1.35 * s)}" stroke-linecap="round" opacity="0.78"/>'
            f'<polyline points="{_fmt(cx - tw0 * 0.88)},{_fmt(y0 + td0 * 0.16)} '
            f'{_fmt(cx)},{_fmt(y0 + td0 * 0.96)} {_fmt(cx + tw0 * 0.88)},{_fmt(y0 + td0 * 0.16)}" '
            f'fill="none" stroke="{SHADOW_UMBRA}" stroke-width="{_fmt(1.05 * s)}" opacity="0.34"/>'
        )
        # Sunlit NW cornice rim gleam on stepped roof tier (crisp at both 40° & 60°)
        parts.append(
            f'<polyline points="{_fmt(cx - tw1)},{_fmt(y1)} {_fmt(cx)},{_fmt(y1 - td1)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.25 * s)}" opacity="{_fmt(0.46 + 0.36 * rw)}"/>'
        )

    # Miniature corner urushringa subsidiary spires with finials at 40° high-angle
    if fw > 0.20 and s >= 0.80:
        for side in (-1.0, 1.0):
            ux = cx + side * w * 0.46
            uy = cy - h * 0.20
            uh = 16.5 * s * elev * fw
            parts.append(
                f'<polygon points="'
                f'{_fmt(ux - 4.8 * s)},{_fmt(uy)} '
                f'{_fmt(ux)},{_fmt(uy - uh)} '
                f'{_fmt(ux + 4.8 * s)},{_fmt(uy)}" '
                f'fill="{mid_col if side < 0 else shade_col}" stroke="{INK}" stroke-width="{_fmt(0.95 * s)}" '
                f'stroke-linejoin="round"/>'
                f'<circle cx="{_fmt(ux)}" cy="{_fmt(uy - uh - 1.2 * s)}" r="{_fmt(1.6 * s)}" '
                f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(0.65 * s)}"/>'
            )

    # 4. Ribbed Amalaka Disc + Kalasha Finial + Dhvaja Flag
    top_y = cy - h * 0.90
    amalaka_rx = 7.8 * s * (0.95 + 0.20 * rw)
    amalaka_ry = (3.6 + 3.0 * rw) * s
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(top_y)}" rx="{_fmt(amalaka_rx)}" ry="{_fmt(amalaka_ry)}" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.25 * s)}"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(top_y - 0.8 * s)}" '
        f'rx="{_fmt(amalaka_rx * 0.64)}" ry="{_fmt(amalaka_ry * 0.60)}" '
        f'fill="none" stroke="{BRONZE}" stroke-width="{_fmt(0.85 * s)}" stroke-dasharray="2.4 2.4"/>'
    )
    kalasha_y = top_y - (5.0 * s * elev + 1.5 * s)
    parts.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(kalasha_y)}" r="{_fmt(3.5 * s)}" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(1.1 * s)}"/>'
        f'<circle cx="{_fmt(cx - 1.0 * s)}" cy="{_fmt(kalasha_y - 1.0 * s)}" r="{_fmt(1.2 * s)}" '
        f'fill="{IVORY}" opacity="0.90"/>'
    )
    pole_top_y = kalasha_y - (14.0 * s * (0.72 + 0.35 * fw))
    parts.append(
        f'<line x1="{_fmt(cx)}" y1="{_fmt(kalasha_y - 3.2 * s)}" x2="{_fmt(cx)}" y2="{_fmt(pole_top_y)}" '
        f'stroke="{INK}" stroke-width="{_fmt(1.3 * s)}" stroke-linecap="round"/>'
    )

    if with_flag:
        parts.append(_temple_dhvaja_flag(cx, pole_top_y, s, flag_phase, flag_col=flag_col))

    return "\n".join(parts)


def _gopuram_tower(
    cx: float,
    cy: float,
    scale: float = 1.0,
    *,
    base_col: str = GOLD_WARM,
    mid_col: str = GOLD_BRIGHT,
    shade_col: str = GOLD_ANTIQUE,
    deep_col: str = GOLD_DEEP,
    accent_col: str = TERRACOTTA,
    shadow_op: float = 0.30,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """Pitch-aware 2.5D tiered Dravida Gopuram monumental temple gateway tower.

    - At 40° (high-angle): battered stone plinth with central arched passage &
      warm sanctum lamp glow, 3 tapering tala stories with carved kudu niches,
      and a barrel-vaulted shala crown topped with 5 golden kalasha finials.
    - At 60° (steep bird's-eye): stepped rectangular concentric roof terraces,
      prominent barrel-vaulted shala ridge, and crisp directional cast shadow.
    """
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    s = _clamp(_safe_float(scale, 1.0), 0.35, 2.5)
    elev = proj["elev_scale"]
    g_sy = proj["ground_y_scale"]
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]

    w0 = 66.0 * s
    d0 = 24.0 * s * g_sy
    total_h = 54.0 * s * elev * (0.55 + 0.58 * fw)
    sdx = proj["shadow_dx"] * 1.55 * s
    sdy = proj["shadow_dy"] * 1.38 * s

    parts: List[str] = []

    # 1. Crisp directional sun-cast trapezoidal tower shadow (SE)
    parts.append(
        f'<polygon points="'
        f'{_fmt(cx - w0 * 0.50)},{_fmt(cy + d0 * 0.45)} '
        f'{_fmt(cx + w0 * 0.50)},{_fmt(cy - d0 * 0.35)} '
        f'{_fmt(cx + w0 * 0.44 + sdx * 1.65)},{_fmt(cy - d0 * 0.15 + sdy * 1.65)} '
        f'{_fmt(cx - w0 * 0.24 + sdx * 1.75)},{_fmt(cy + d0 * 0.55 + sdy * 1.72)}" '
        f'fill="{SHADOW_UMBRA}" opacity="{_fmt(_clamp(shadow_op * (0.92 + 0.22 * rw), 0.18, 0.48))}"/>'
    )

    # 2. Battered Stone Gateway Base & Central Arched Passage
    base_h = total_h * 0.36
    by_top = cy - base_h
    parts.append(
        f'<rect x="{_fmt(cx - w0 * 0.5)}" y="{_fmt(by_top)}" width="{_fmt(w0)}" height="{_fmt(base_h + d0 * 0.32)}" rx="{_fmt(2.5 * s)}" '
        f'fill="{base_col}" stroke="{INK}" stroke-width="{_fmt(1.6 * s)}"/>'
        f'<rect x="{_fmt(cx + w0 * 0.32)}" y="{_fmt(by_top)}" width="{_fmt(w0 * 0.18)}" height="{_fmt(base_h + d0 * 0.32)}" '
        f'fill="{shade_col}" opacity="0.62"/>'
    )
    # Central arched gateway opening with warm interior lamp glow
    gw = w0 * 0.30
    gh = max(5.0 * s, (base_h + d0 * 0.32) * 0.78)
    g_bot = by_top + base_h + d0 * 0.32
    parts.append(
        f'<path d="M {_fmt(cx - gw * 0.5)},{_fmt(g_bot)} '
        f'L {_fmt(cx - gw * 0.5)},{_fmt(g_bot - gh * 0.58)} '
        f'Q {_fmt(cx)},{_fmt(g_bot - gh * 1.08)} {_fmt(cx + gw * 0.5)},{_fmt(g_bot - gh * 0.58)} '
        f'L {_fmt(cx + gw * 0.5)},{_fmt(g_bot)} Z" '
        f'fill="{INK_SOFT}" stroke="{INK}" stroke-width="{_fmt(1.2 * s)}"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(g_bot - gh * 0.34)}" r="{_fmt(3.2 * s)}" fill="{AMBER_GLOW}" opacity="0.86"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(g_bot - gh * 0.34)}" r="{_fmt(1.4 * s)}" fill="{GOLD_SHEEN}"/>'
    )

    # 3. 3 Diminishing Dravida Tala Stories with Carved Cornice & Kudu Reliefs
    tala_specs = [
        (0.88, 0.34, 0.58, mid_col, shade_col),
        (0.72, 0.56, 0.78, accent_col, deep_col),
        (0.56, 0.76, 0.94, mid_col, shade_col),
    ]
    for frac, h0_f, h1_f, face_c, sh_c in tala_specs:
        tw = w0 * frac
        td = d0 * frac * (0.68 + 0.45 * rw)
        ty_bot = cy - total_h * h0_f
        ty_top = cy - total_h * h1_f
        th = max(2.8 * s, ty_bot - ty_top)
        # Front face of tala story
        parts.append(
            f'<rect x="{_fmt(cx - tw * 0.5)}" y="{_fmt(ty_top)}" width="{_fmt(tw)}" height="{_fmt(th)}" rx="{_fmt(1.5 * s)}" '
            f'fill="{face_c}" stroke="{INK}" stroke-width="{_fmt(1.2 * s)}"/>'
            f'<rect x="{_fmt(cx + tw * 0.30)}" y="{_fmt(ty_top)}" width="{_fmt(tw * 0.20)}" height="{_fmt(th)}" '
            f'fill="{sh_c}" opacity="0.58"/>'
        )
        # Rhythmic miniature kudu/sala niches along the tala facade
        if th >= 4.0 * s:
            n_kudu = 5 if frac > 0.75 else 3
            for k in range(n_kudu):
                kf = (k + 0.5) / n_kudu
                kx = cx - tw * 0.42 + tw * 0.84 * kf
                parts.append(
                    f'<rect x="{_fmt(kx - 2.1 * s)}" y="{_fmt(ty_top + th * 0.28)}" '
                    f'width="{_fmt(4.2 * s)}" height="{_fmt(th * 0.52)}" rx="{_fmt(1.0 * s)}" '
                    f'fill="{GOLD_SHEEN}" stroke="{INK_SOFT}" stroke-width="{_fmt(0.65 * s)}" opacity="0.86"/>'
                )
        # Stepped rectangular roof terrace (prominent at 60° steep bird's-eye!)
        parts.append(
            f'<rect x="{_fmt(cx - tw * 0.52)}" y="{_fmt(ty_top - td * 0.65)}" '
            f'width="{_fmt(tw * 1.04)}" height="{_fmt(td * 0.72)}" rx="{_fmt(1.8 * s)}" '
            f'fill="{GOLD_SHEEN if face_c == mid_col else SANDSTONE_LIGHT}" stroke="{INK}" stroke-width="{_fmt(1.1 * s)}"/>'
        )

    # 4. Barrel-Vaulted Shala Crown Roof + Row of 5 Golden Kalasha Finials
    crown_w = w0 * 0.48
    crown_h = max(6.0 * s, (11.5 * s * elev) * (0.55 + 0.55 * fw))
    crown_d = d0 * 0.46 * (0.65 + 0.45 * rw)
    crown_y = cy - total_h * 0.94
    parts.append(
        f'<path d="M {_fmt(cx - crown_w * 0.5)},{_fmt(crown_y)} '
        f'Q {_fmt(cx - crown_w * 0.46)},{_fmt(crown_y - crown_h)} {_fmt(cx)},{_fmt(crown_y - crown_h - crown_d * 0.25)} '
        f'Q {_fmt(cx + crown_w * 0.46)},{_fmt(crown_y - crown_h)} {_fmt(cx + crown_w * 0.5)},{_fmt(crown_y)} Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.3 * s)}" stroke-linejoin="round"/>'
        f'<line x1="{_fmt(cx - crown_w * 0.42)}" y1="{_fmt(crown_y - crown_h * 0.78)}" '
        f'x2="{_fmt(cx + crown_w * 0.42)}" y2="{_fmt(crown_y - crown_h * 0.78)}" '
        f'stroke="{IVORY}" stroke-width="{_fmt(1.4 * s)}" stroke-linecap="round" opacity="0.82"/>'
    )
    # 5 golden kalasha finials along the barrel-vault ridge
    for k in range(5):
        kf = (k - 2) / 2.2
        fx = cx + kf * crown_w * 0.38
        fy = crown_y - crown_h - crown_d * 0.18 - 2.2 * s
        parts.append(
            f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy)}" r="{_fmt(2.0 * s)}" '
            f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(0.75 * s)}"/>'
        )

    return "\n".join(parts)


def _mandapa_hall(
    x: float,
    y: float,
    w: float,
    d: float,
    *,
    wall_h: float = 20.0,
    roof_col: str = SANDSTONE_LIGHT,
    wall_col: str = SANDSTONE_MID,
    shade_col: str = SANDSTONE_SHADE,
    inner_col: str = CREAM,
    colonnade: bool = True,
    stepped_roof: bool = True,
    flagstone_grid: bool = False,
    shadow_op: float = 0.28,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """True vanishing-point 2.5D colonnaded mandapa hall / temple courtyard block.

    - Converges roof and wall planes toward the pitch-coupled horizon vanishing
      point ``(vp_x, vp_y)`` for genuine 40° high-angle architectural depth.
    - Casts a crisp two-layer NW-to-SE directional architectural shadow.
    - Reveals carved colonnaded mandapa pillars & warm interior lamp glints at 40°,
      and concentric stepped vimana roof tiers + flagstone paver grids at 60°.
    """
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    elev = proj["elev_scale"]
    g_sy = proj["ground_y_scale"]
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]

    py = _proj_y(y, proj)
    pd = max(12.0, d * g_sy)
    eh = max(4.0, wall_h * elev * (0.44 + 0.74 * fw))
    sdx = proj["shadow_dx"] * (wall_h / 16.0)
    sdy = proj["shadow_dy"] * (wall_h / 16.0)

    # Vanishing-point projected roof quad corners (tl, tr, br, bl)
    roof_y_top = py - eh
    roof_y_bot = roof_y_top + pd
    tl_x = _vp_x(x, roof_y_top, proj)
    tr_x = _vp_x(x + w, roof_y_top, proj)
    bl_x = _vp_x(x, roof_y_bot, proj)
    br_x = _vp_x(x + w, roof_y_bot, proj)

    # Ground-plane base quad corners (for facade & directional shadow)
    g_tl_x = _vp_x(x, py, proj)
    g_tr_x = _vp_x(x + w, py, proj)
    g_bl_x = _vp_x(x, py + pd, proj)
    g_br_x = _vp_x(x + w, py + pd, proj)

    parts: List[str] = []

    # 1. Two-layer directional sun-cast architectural shadow (soft penumbra + crisp umbra)
    parts.append(
        f'<polygon points="'
        f'{_fmt(g_tr_x)},{_fmt(py)} '
        f'{_fmt(g_tr_x + sdx * 1.22)},{_fmt(py + sdy * 1.22)} '
        f'{_fmt(g_br_x + sdx * 1.22)},{_fmt(py + pd + sdy * 1.22)} '
        f'{_fmt(g_bl_x + sdx * 1.12)},{_fmt(py + pd + sdy * 1.18)} '
        f'{_fmt(g_bl_x)},{_fmt(py + pd)}" '
        f'fill="{UMBER}" opacity="{_fmt(_clamp(shadow_op * 0.65, 0.12, 0.36))}"/>'
        f'<polygon points="'
        f'{_fmt(g_tr_x)},{_fmt(py)} '
        f'{_fmt(g_tr_x + sdx * 0.92)},{_fmt(py + sdy * 0.92)} '
        f'{_fmt(g_br_x + sdx * 0.92)},{_fmt(py + pd + sdy * 0.92)} '
        f'{_fmt(g_bl_x + sdx * 0.85)},{_fmt(py + pd + sdy * 0.90)} '
        f'{_fmt(g_bl_x)},{_fmt(py + pd)}" '
        f'fill="{SHADOW_UMBRA}" opacity="{_fmt(_clamp(shadow_op * (0.95 + 0.18 * rw), 0.18, 0.46))}"/>'
    )

    # 2. Front extruded facade wall (vanishing-point trapezoid, prominent at 40°)
    parts.append(
        f'<polygon points="'
        f'{_fmt(bl_x)},{_fmt(roof_y_bot)} '
        f'{_fmt(br_x)},{_fmt(roof_y_bot)} '
        f'{_fmt(g_br_x)},{_fmt(py + pd)} '
        f'{_fmt(g_bl_x)},{_fmt(py + pd)}" '
        f'fill="{wall_col}" stroke="{INK}" stroke-width="1.45" stroke-linejoin="round"/>'
    )
    # Shaded right bevel & right perspective side wall (when building sits left of VP)
    side_frac = min(0.16, 12.0 / max(24.0, br_x - bl_x))
    sb_top = br_x - (br_x - bl_x) * side_frac
    sb_bot = g_br_x - (g_br_x - g_bl_x) * side_frac
    parts.append(
        f'<polygon points="'
        f'{_fmt(sb_top)},{_fmt(roof_y_bot)} '
        f'{_fmt(br_x)},{_fmt(roof_y_bot)} '
        f'{_fmt(g_br_x)},{_fmt(py + pd)} '
        f'{_fmt(sb_bot)},{_fmt(py + pd)}" '
        f'fill="{shade_col}" opacity="0.62"/>'
    )
    # Visible perspective side flank wall (left or right depending on position relative to vp_x)
    if tr_x < proj.get("vp_x", 640.0) - 45.0:
        parts.append(
            f'<polygon points="'
            f'{_fmt(tr_x)},{_fmt(roof_y_top)} '
            f'{_fmt(br_x)},{_fmt(roof_y_bot)} '
            f'{_fmt(g_br_x)},{_fmt(py + pd)} '
            f'{_fmt(g_tr_x)},{_fmt(py)}" '
            f'fill="{shade_col}" stroke="{INK}" stroke-width="1.25" stroke-linejoin="round"/>'
        )
    elif tl_x > proj.get("vp_x", 640.0) + 45.0:
        parts.append(
            f'<polygon points="'
            f'{_fmt(tl_x)},{_fmt(roof_y_top)} '
            f'{_fmt(bl_x)},{_fmt(roof_y_bot)} '
            f'{_fmt(g_bl_x)},{_fmt(py + pd)} '
            f'{_fmt(g_tl_x)},{_fmt(py)}" '
            f'fill="{wall_col}" stroke="{INK}" stroke-width="1.25" stroke-linejoin="round"/>'
        )

    # Colonnaded mandapa pillars & warm interior openings (visible when eh >= 6.5px)
    facade_w = max(12.0, g_br_x - g_bl_x)
    if colonnade and eh >= 6.5 and facade_w >= 36.0:
        n_bays = max(2, min(7, int(facade_w // 22)))
        pad_f = 0.06
        span_f = (1.0 - 2.0 * pad_f) / n_bays
        arch_h = eh * 0.72
        arch_top_y = py + pd - arch_h
        for i in range(n_bays):
            f0 = pad_f + i * span_f + span_f * 0.16
            f1 = pad_f + i * span_f + span_f * 0.84
            fm = 0.5 * (f0 + f1)
            bx0 = g_bl_x + (g_br_x - g_bl_x) * f0
            bx1 = g_bl_x + (g_br_x - g_bl_x) * f1
            bxm = g_bl_x + (g_br_x - g_bl_x) * fm
            parts.append(
                f'<path d="M {_fmt(bx0)},{_fmt(py + pd)} '
                f'L {_fmt(bx0)},{_fmt(arch_top_y + arch_h * 0.34)} '
                f'Q {_fmt(bxm)},{_fmt(arch_top_y - arch_h * 0.16)} {_fmt(bx1)},{_fmt(arch_top_y + arch_h * 0.34)} '
                f'L {_fmt(bx1)},{_fmt(py + pd)} Z" '
                f'fill="{INK_SOFT}" opacity="{_fmt(0.58 + 0.34 * fw)}"/>'
            )
            if fw > 0.30:
                parts.append(
                    f'<circle cx="{_fmt(bxm)}" cy="{_fmt(py + pd - arch_h * 0.32)}" '
                    f'r="1.9" fill="{AMBER_GLOW}" opacity="{_fmt(0.70 * fw)}"/>'
                )
        # Carved cornice eaves line (chhajja) + warm underside overhang shadow
        parts.append(
            f'<line x1="{_fmt(bl_x - 2)}" y1="{_fmt(roof_y_bot + 1.5)}" x2="{_fmt(br_x + 2)}" y2="{_fmt(roof_y_bot + 1.5)}" '
            f'stroke="{SHADOW_UMBRA}" stroke-width="2.2" opacity="0.45"/>'
            f'<line x1="{_fmt(bl_x - 2)}" y1="{_fmt(roof_y_bot)}" x2="{_fmt(br_x + 2)}" y2="{_fmt(roof_y_bot)}" '
            f'stroke="{GOLD_SHEEN}" stroke-width="2.0" opacity="0.78"/>'
        )

    # 3. Vanishing-Point Roof Plan / Terrace Top Surface
    parts.append(
        f'<polygon points="'
        f'{_fmt(tl_x)},{_fmt(roof_y_top)} '
        f'{_fmt(tr_x)},{_fmt(roof_y_top)} '
        f'{_fmt(br_x)},{_fmt(roof_y_bot)} '
        f'{_fmt(bl_x)},{_fmt(roof_y_bot)}" '
        f'fill="{roof_col}" stroke="{INK}" stroke-width="1.55" stroke-linejoin="round"/>'
    )
    # Sunlit NW roof parapet bevel + recessed SE parapet inner-wall shadow for 3D depth
    par_in_x0 = tl_x + (tr_x - tl_x) * 0.06
    par_in_x1 = tr_x - (tr_x - tl_x) * 0.05
    par_in_bx0 = bl_x + (br_x - bl_x) * 0.06
    par_in_bx1 = br_x - (br_x - bl_x) * 0.05
    par_in_y0 = roof_y_top + min(4.5, pd * 0.11)
    par_in_y1 = roof_y_bot - min(4.5, pd * 0.11)
    parts.append(
        f'<polyline points="{_fmt(bl_x)},{_fmt(roof_y_bot)} {_fmt(tl_x)},{_fmt(roof_y_top)} {_fmt(tr_x)},{_fmt(roof_y_top)}" '
        f'fill="none" stroke="{IVORY}" stroke-width="1.55" opacity="0.68"/>'
        f'<polyline points="{_fmt(par_in_bx0)},{_fmt(par_in_y1)} {_fmt(par_in_x0)},{_fmt(par_in_y0)} {_fmt(par_in_x1)},{_fmt(par_in_y0)}" '
        f'fill="none" stroke="{SHADOW_UMBRA}" stroke-width="2.0" opacity="0.22"/>'
        f'<polyline points="{_fmt(par_in_x1)},{_fmt(par_in_y0)} {_fmt(par_in_bx1)},{_fmt(par_in_y1)} {_fmt(par_in_bx0)},{_fmt(par_in_y1)}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.15" opacity="0.46"/>'
    )

    def _lerp_roof(u_f: float, v_f: float) -> Tuple[float, float]:
        top_x = tl_x + (tr_x - tl_x) * u_f
        bot_x = bl_x + (br_x - bl_x) * u_f
        rx = top_x + (bot_x - top_x) * v_f
        ry = roof_y_top + (roof_y_bot - roof_y_top) * v_f
        return rx, ry

    if stepped_roof and w >= 36.0 and pd >= 20.0:
        # Concentric stepped vimana roof tiers in true perspective
        for inset_u, inset_v, fill_c, stroke_c, op_v in [
            (0.14, 0.16, inner_col, INK, 0.90),
            (0.28, 0.32, GOLD_BRIGHT, BRONZE, 0.62 + 0.30 * rw),
        ]:
            if inset_u > 0.20 and not (rw > 0.18 or (w >= 60.0 and pd >= 30.0)):
                continue
            p0 = _lerp_roof(inset_u, inset_v)
            p1 = _lerp_roof(1.0 - inset_u, inset_v)
            p2 = _lerp_roof(1.0 - inset_u, 1.0 - inset_v)
            p3 = _lerp_roof(inset_u, 1.0 - inset_v)
            parts.append(
                f'<polygon points="'
                f'{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
                f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])}" '
                f'fill="{fill_c}" stroke="{stroke_c}" stroke-width="{_fmt(1.0 + 0.3 * rw)}" '
                f'stroke-linejoin="round" opacity="{_fmt(op_v)}"/>'
            )
        cx_r, cy_r = _lerp_roof(0.5, 0.5)
        parts.append(
            f'<circle cx="{_fmt(cx_r)}" cy="{_fmt(cy_r)}" '
            f'r="{_fmt(min(4.4, min(w, pd) * 0.09))}" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="0.9"/>'
        )

    if flagstone_grid and w >= 50.0 and pd >= 26.0:
        grid_op = 0.28 + 0.32 * rw
        cols = max(3, min(8, int(w // 24)))
        rows = max(2, min(5, int(pd // 16)))
        for c in range(1, cols):
            uf = c / cols
            q0 = _lerp_roof(uf, 0.04)
            q1 = _lerp_roof(uf, 0.96)
            parts.append(
                f'<line x1="{_fmt(q0[0])}" y1="{_fmt(q0[1])}" x2="{_fmt(q1[0])}" y2="{_fmt(q1[1])}" '
                f'stroke="{UMBER_LIGHT}" stroke-width="0.9" opacity="{_fmt(grid_op)}"/>'
            )
        for r in range(1, rows):
            vf = r / rows
            q0 = _lerp_roof(0.04, vf)
            q1 = _lerp_roof(0.96, vf)
            parts.append(
                f'<line x1="{_fmt(q0[0])}" y1="{_fmt(q0[1])}" x2="{_fmt(q1[0])}" y2="{_fmt(q1[1])}" '
                f'stroke="{UMBER_LIGHT}" stroke-width="0.9" opacity="{_fmt(grid_op)}"/>'
            )

    return "\n".join(parts)


def _perspective_flagstone_paving(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    proj: Dict[str, float],
    *,
    cols: int = 12,
    rows: int = 8,
    opacity: float = 0.36,
    tile_tone_op: float = 0.22,
) -> str:
    """True vanishing-point stone courtyard flagstone grid with warm tonal paver accents."""
    py0 = _proj_y(y0, proj)
    py1 = _proj_y(y1, proj)
    rw = proj["roof_plan_weight"]
    eff_op = _clamp(opacity * (0.72 + 0.45 * rw), 0.12, 0.65)
    n_c = max(2, min(20, int(cols)))
    n_r = max(2, min(14, int(rows)))

    parts: List[str] = []
    # Subtle warm alternating stone paver fills (checkerboard-dithered sandstone/parchment)
    if tile_tone_op > 0.02:
        for r in range(n_r):
            vf0 = r / n_r
            vf1 = (r + 1) / n_r
            ry0 = py0 + (py1 - py0) * vf0
            ry1 = py0 + (py1 - py0) * vf1
            for c in range(n_c):
                if (r + c) % 3 != 0:
                    continue
                uf0 = c / n_c
                uf1 = (c + 1) / n_c
                wx0 = x0 + (x1 - x0) * uf0
                wx1 = x0 + (x1 - x0) * uf1
                p0x = _vp_x(wx0, ry0, proj)
                p1x = _vp_x(wx1, ry0, proj)
                p2x = _vp_x(wx1, ry1, proj)
                p3x = _vp_x(wx0, ry1, proj)
                col = FLAGSTONE_PALE if (r * 3 + c) % 2 == 0 else FLAGSTONE_WARM
                parts.append(
                    f'<polygon points="{_fmt(p0x)},{_fmt(ry0)} {_fmt(p1x)},{_fmt(ry0)} '
                    f'{_fmt(p2x)},{_fmt(ry1)} {_fmt(p3x)},{_fmt(ry1)}" '
                    f'fill="{col}" opacity="{_fmt(tile_tone_op * (0.80 + 0.35 * rw))}"/>'
                )

    # Converging radial mortar joints toward vanishing point
    for c in range(n_c + 1):
        wx = x0 + (x1 - x0) * (c / n_c)
        tx = _vp_x(wx, py0, proj)
        bx = _vp_x(wx, py1, proj)
        parts.append(
            f'<line x1="{_fmt(tx)}" y1="{_fmt(py0)}" x2="{_fmt(bx)}" y2="{_fmt(py1)}" '
            f'stroke="{UMBER_LIGHT}" stroke-width="0.95" opacity="{_fmt(eff_op)}"/>'
        )
    # Foreshortened horizontal stone courses
    for r in range(n_r + 1):
        # Perspective-compressed spacing near top horizon
        tf = r / n_r
        persp_tf = tf ** (1.14 - 0.08 * rw)
        ry = py0 + (py1 - py0) * persp_tf
        lx = _vp_x(x0, ry, proj)
        rx = _vp_x(x1, ry, proj)
        parts.append(
            f'<line x1="{_fmt(lx)}" y1="{_fmt(ry)}" x2="{_fmt(rx)}" y2="{_fmt(ry)}" '
            f'stroke="{UMBER_LIGHT}" stroke-width="0.95" opacity="{_fmt(eff_op)}"/>'
        )
    return "\n".join(parts)


def _mandala_courtyard_grid(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    pitch_proj: Dict[str, float],
    *,
    fill_col: str = SANDSTONE_LIGHT,
    line_col: str = UMBER_LIGHT,
) -> str:
    """Concentric sacred mandala flagstone courtyard paving with lotus inlay (crisp at 60°)."""
    py = _proj_y(cy, pitch_proj)
    pry = _proj_ry(ry, pitch_proj)
    rw = pitch_proj["roof_plan_weight"]
    grid_op = 0.34 + 0.44 * rw

    sdx_m = pitch_proj["shadow_dx"] * 0.52
    sdy_m = pitch_proj["shadow_dy"] * 0.48
    step_h = 5.2 * pitch_proj["elev_scale"] * (0.45 + 0.65 * pitch_proj["facade_weight"])
    parts: List[str] = [
        # Grounded directional SE terrace drop-shadow + raised sandstone plinth rim
        f'<ellipse cx="{_fmt(cx + sdx_m)}" cy="{_fmt(py + sdy_m + step_h * 0.5)}" '
        f'rx="{_fmt(rx * 1.02)}" ry="{_fmt(pry * 1.02)}" fill="{SHADOW_UMBRA}" opacity="0.24"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py + step_h)}" rx="{_fmt(rx * 1.01)}" ry="{_fmt(pry * 1.01)}" '
        f'fill="{SANDSTONE_SHADE}" stroke="{INK}" stroke-width="1.5"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(pry)}" '
        f'fill="{fill_col}" stroke="{INK}" stroke-width="1.65"/>',
        # Alternating warm parchment outer stone flagstone ring
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx * 0.86)}" ry="{_fmt(pry * 0.86)}" '
        f'fill="{FLAGSTONE_PALE}" stroke="{line_col}" stroke-width="1.15" opacity="{_fmt(0.56 + 0.25 * rw)}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx * 0.70)}" ry="{_fmt(pry * 0.70)}" '
        f'fill="{fill_col}" stroke="{line_col}" stroke-width="1.2" opacity="{_fmt(grid_op)}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx * 0.46)}" ry="{_fmt(pry * 0.46)}" '
        f'fill="{FLAGSTONE_WARM}" stroke="{BRONZE}" stroke-width="1.15" stroke-dasharray="6 4" opacity="{_fmt(grid_op)}"/>',
    ]
    # 12 radial mandala flagstone paver spokes + inlaid lotus petals
    for k in range(12):
        ang = k * (math.tau / 12.0)
        x1 = cx + math.cos(ang) * rx * 0.20
        y1 = py + math.sin(ang) * pry * 0.20
        x2 = cx + math.cos(ang) * rx * 0.98
        y2 = py + math.sin(ang) * pry * 0.98
        parts.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{line_col}" stroke-width="1.0" opacity="{_fmt(grid_op * 0.88)}"/>'
        )
    # 8 carved courtyard lotus-petal medallions around inner mandala ring
    for k in range(8):
        ang = k * (math.tau / 8.0)
        px = cx + math.cos(ang) * rx * 0.58
        py_pt = py + math.sin(ang) * pry * 0.58
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py_pt)}" rx="{_fmt(max(4.0, rx * 0.075))}" '
            f'ry="{_fmt(max(2.5, pry * 0.075))}" fill="{GOLD_SHEEN}" stroke="{BRONZE}" '
            f'stroke-width="0.75" opacity="{_fmt(0.45 + 0.35 * rw)}"/>'
        )
    return "\n".join(parts)


def _lotus_pond(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
    pitch_proj: Dict[str, float],
    *,
    water_col: str = SAGE_SEA_MID,
    rim_col: str = SANDSTONE_LIGHT,
    seed: int = 0,
) -> str:
    """Warm-indigo/sage sacred lotus pond with animated concentric ripples & lotus blooms."""
    py = _proj_y(cy, pitch_proj)
    pry = _proj_ry(ry, pitch_proj)
    r_pulse = (phase * 1.0 + seed * 0.17) % 1.0
    r_pulse2 = (r_pulse + 0.5) % 1.0

    parts: List[str] = [
        # Stepped sandstone coping rim
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx + 6)}" ry="{_fmt(pry + 4)}" '
        f'fill="{rim_col}" stroke="{INK}" stroke-width="1.6"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" rx="{_fmt(rx)}" ry="{_fmt(pry)}" '
        f'fill="{water_col}" stroke="{INK}" stroke-width="1.5"/>',
        # Inner depth ring
        f'<ellipse cx="{_fmt(cx - rx * 0.08)}" cy="{_fmt(py - pry * 0.08)}" '
        f'rx="{_fmt(rx * 0.65)}" ry="{_fmt(pry * 0.62)}" fill="{SAGE_SEA_LIGHT}" opacity="0.46"/>',
        # Animated concentric water ripples
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" '
        f'rx="{_fmt(rx * (0.25 + 0.62 * r_pulse))}" ry="{_fmt(pry * (0.25 + 0.62 * r_pulse))}" '
        f'fill="none" stroke="{CLOUD_CREAM}" stroke-width="1.3" opacity="{_fmt(0.62 * (1.0 - r_pulse))}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(py)}" '
        f'rx="{_fmt(rx * (0.25 + 0.62 * r_pulse2))}" ry="{_fmt(pry * (0.25 + 0.62 * r_pulse2))}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.1" opacity="{_fmt(0.52 * (1.0 - r_pulse2))}"/>',
    ]
    # Floating lotus pads & blooms
    blooms = [
        (-0.34, -0.14, LOTUS_PINK),
        (0.32, 0.16, LOTUS_ROSE),
        (0.06, -0.26, LOTUS_PINK),
        (-0.18, 0.28, CREAM),
    ]
    for ox, oy, col in blooms:
        bx = cx + ox * rx
        by = py + oy * pry
        parts.append(
            f'<ellipse cx="{_fmt(bx + 2.5)}" cy="{_fmt(by + 1.8)}" rx="5.2" ry="3.2" '
            f'fill="{LEAF_MID}" stroke="{INK}" stroke-width="0.7"/>'
            f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="3.2" fill="{col}" stroke="{INK}" stroke-width="0.7"/>'
            f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="1.2" fill="{GOLD_BRIGHT}"/>'
        )
    return "\n".join(parts)


def _chhatri_pavilion(
    cx: float,
    cy: float,
    scale: float = 1.0,
    dome_col: str = GOLD_WARM,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """Pitch-aware domed chhatri pavilion for ghats, fort corners, and courtyards."""
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    s = _clamp(scale, 0.3, 2.5)
    elev = proj["elev_scale"]
    g_sy = proj["ground_y_scale"]
    fw = proj["facade_weight"]
    r = 12.0 * s
    col_h = 7.5 * s * elev * (0.35 + 0.75 * fw)
    sdx = proj["shadow_dx"] * 0.45 * s
    sdy = proj["shadow_dy"] * 0.45 * s

    parts = [
        f'<ellipse cx="{_fmt(cx + sdx)}" cy="{_fmt(cy + sdy + 2 * s)}" '
        f'rx="{_fmt(r * 1.12)}" ry="{_fmt(r * 0.62 * g_sy)}" fill="{UMBER}" opacity="0.24"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 2 * s)}" rx="{_fmt(r)}" ry="{_fmt(r * 0.58 * g_sy)}" '
        f'fill="{SANDSTONE_LIGHT}" stroke="{INK}" stroke-width="{_fmt(1.2 * s)}"/>',
    ]
    if fw > 0.20:
        # Visible pavilion pillars supporting the dome at 40°
        for px_off in (-r * 0.62, 0.0, r * 0.62):
            parts.append(
                f'<line x1="{_fmt(cx + px_off)}" y1="{_fmt(cy + 1 * s)}" '
                f'x2="{_fmt(cx + px_off)}" y2="{_fmt(cy - col_h)}" '
                f'stroke="{INK_SOFT}" stroke-width="{_fmt(1.4 * s)}"/>'
            )
    dome_base_y = cy - col_h
    dome_top_y = dome_base_y - r * (1.28 * elev + 0.25)
    parts.append(
        f'<path d="M {_fmt(cx - r * 0.86)},{_fmt(dome_base_y)} '
        f'Q {_fmt(cx)},{_fmt(dome_top_y)} {_fmt(cx + r * 0.86)},{_fmt(dome_base_y)} Z" '
        f'fill="{dome_col}" stroke="{INK}" stroke-width="{_fmt(1.3 * s)}"/>'
        f'<path d="M {_fmt(cx + r * 0.08)},{_fmt(dome_base_y)} '
        f'Q {_fmt(cx + r * 0.34)},{_fmt(dome_top_y + (dome_base_y - dome_top_y) * 0.25)} {_fmt(cx + r * 0.84)},{_fmt(dome_base_y)} Z" '
        f'fill="{SHADOW_UMBRA}" opacity="0.24"/>'
        f'<path d="M {_fmt(cx - r * 0.56)},{_fmt(dome_base_y - 1.2 * s)} '
        f'Q {_fmt(cx - r * 0.22)},{_fmt(dome_top_y + (dome_base_y - dome_top_y) * 0.34)} {_fmt(cx - r * 0.04)},{_fmt(dome_top_y + (dome_base_y - dome_top_y) * 0.44)}" '
        f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.35 * s)}" stroke-linecap="round" opacity="0.72"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(dome_base_y - r * 0.72 * elev - 1.5 * s)}" r="{_fmt(2.3 * s)}" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(0.9 * s)}"/>'
    )
    return "".join(parts)


def _tree_cluster(
    cx: float,
    cy: float,
    radius: float,
    *,
    with_blossoms: bool = False,
    seed: int = 0,
    pitch_proj: Optional[Dict[str, float]] = None,
    canopy_style: str = "banyan",
) -> str:
    """Layered banyan/sal forest canopy dome with directional tree-cast shadow & sunlit lobes."""
    r = _clamp(_safe_float(radius, 18.0), 5.0, 58.0)
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    fw = proj["facade_weight"]
    g_sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    sdx = proj["shadow_dx"] * (r / 18.0) * 0.88
    sdy = proj["shadow_dy"] * (r / 18.0) * 0.82

    a0 = seed * 1.37
    trunk_h = 7.2 * (r / 20.0) * elev * (0.25 + 0.85 * fw)
    dome_y = cy - trunk_h * 0.35

    parts: List[str] = [
        # Two-layer directional SE tree-cast ground shadow (soft outer + deep inner umbra)
        f'<ellipse cx="{_fmt(cx + sdx * 1.15)}" cy="{_fmt(cy + sdy * 1.15 + trunk_h * 0.65)}" '
        f'rx="{_fmt(r * 1.38)}" ry="{_fmt(r * 0.94 * g_sy)}" fill="{UMBER}" opacity="0.18"/>',
        f'<ellipse cx="{_fmt(cx + sdx * 0.78)}" cy="{_fmt(cy + sdy * 0.78 + trunk_h * 0.60)}" '
        f'rx="{_fmt(r * 1.14)}" ry="{_fmt(r * 0.78 * g_sy)}" fill="{SHADOW_UMBRA}" opacity="0.30"/>',
    ]
    if fw > 0.18 and r >= 11.0:
        # Visible warm umber banyan/sal trunk & aerial prop roots at 40° high-angle
        parts.append(
            f'<rect x="{_fmt(cx - r * 0.15)}" y="{_fmt(cy + r * 0.10)}" '
            f'width="{_fmt(r * 0.30)}" height="{_fmt(trunk_h + r * 0.38)}" rx="1.8" '
            f'fill="{UMBER}" stroke="{INK}" stroke-width="0.9"/>'
        )
        if canopy_style == "banyan" and r >= 18.0:
            for rx_off in (-r * 0.36, r * 0.34):
                parts.append(
                    f'<line x1="{_fmt(cx + rx_off)}" y1="{_fmt(cy + r * 0.12)}" '
                    f'x2="{_fmt(cx + rx_off * 1.08)}" y2="{_fmt(cy + trunk_h + r * 0.42)}" '
                    f'stroke="{UMBER_LIGHT}" stroke-width="1.15" stroke-linecap="round" opacity="0.72"/>'
                )

    # 5-lobe asymmetrical scalloped deep under-canopy dome skirt
    lobe_specs = [
        (0.0, 0.44, 0.30, 0.74, SAL_CANOPY_DEEP),
        (1.28, 0.46, 0.32, 0.72, GROVE_SHADOW),
        (2.54, 0.42, 0.28, 0.70, LEAF_DARK),
        (3.82, 0.44, 0.30, 0.74, SAL_CANOPY_DEEP),
        (5.05, 0.40, 0.28, 0.70, LEAF_DARK),
    ]
    for ang_o, fx, fy, rf, col in lobe_specs:
        lx = cx + math.cos(a0 + ang_o) * r * fx
        ly = dome_y + math.sin(a0 + ang_o) * r * fy * g_sy
        parts.append(
            f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(r * rf)}" ry="{_fmt(r * rf * (0.76 + 0.14 * g_sy))}" '
            f'fill="{col}" stroke="{INK}" stroke-width="1.15"/>'
        )

    # Mid-tier warm sal/banyan olive-emerald overlapping dome volumes
    mid_col = SAL_CANOPY_MID if (seed % 2 == 0) else LEAF_MID
    parts.extend([
        f'<ellipse cx="{_fmt(cx + r * 0.14)}" cy="{_fmt(dome_y + r * 0.08 * g_sy)}" '
        f'rx="{_fmt(r * 0.78)}" ry="{_fmt(r * 0.64 * g_sy)}" fill="{LEAF_DARK}" opacity="0.88"/>',
        f'<ellipse cx="{_fmt(cx - r * 0.06)}" cy="{_fmt(dome_y - r * 0.04 * g_sy)}" '
        f'rx="{_fmt(r * 0.80)}" ry="{_fmt(r * 0.66 * g_sy)}" fill="{mid_col}"/>',
        f'<ellipse cx="{_fmt(cx + r * 0.24)}" cy="{_fmt(dome_y - r * 0.10 * g_sy)}" '
        f'rx="{_fmt(r * 0.48)}" ry="{_fmt(r * 0.40 * g_sy)}" fill="{GROVE_MOSS}"/>',
        # Sunlit NW banyan/sal canopy crown domes & painterly crayon foliage arcs
        f'<ellipse cx="{_fmt(cx - r * 0.22)}" cy="{_fmt(dome_y - r * 0.20 * g_sy)}" '
        f'rx="{_fmt(r * 0.56)}" ry="{_fmt(r * 0.44 * g_sy)}" fill="{LEAF_BRIGHT}"/>',
        f'<ellipse cx="{_fmt(cx - r * 0.30)}" cy="{_fmt(dome_y - r * 0.28 * g_sy)}" '
        f'rx="{_fmt(r * 0.34)}" ry="{_fmt(r * 0.26 * g_sy)}" fill="{SAL_CANOPY_SUN}"/>',
        f'<circle cx="{_fmt(cx - r * 0.34)}" cy="{_fmt(dome_y - r * 0.32 * g_sy)}" '
        f'r="{_fmt(r * 0.18)}" fill="{LEAF_SUN}" opacity="0.92"/>',
        f'<path d="M {_fmt(cx - r * 0.46)},{_fmt(dome_y - r * 0.06 * g_sy)} '
        f'Q {_fmt(cx - r * 0.14)},{_fmt(dome_y - r * 0.44 * g_sy)} {_fmt(cx + r * 0.28)},{_fmt(dome_y - r * 0.14 * g_sy)}" '
        f'fill="none" stroke="{LEAF_SUN}" stroke-width="1.4" stroke-linecap="round" opacity="0.62"/>',
        f'<path d="M {_fmt(cx - r * 0.20)},{_fmt(dome_y + r * 0.16 * g_sy)} '
        f'Q {_fmt(cx + r * 0.14)},{_fmt(dome_y + r * 0.34 * g_sy)} {_fmt(cx + r * 0.44)},{_fmt(dome_y + r * 0.06 * g_sy)}" '
        f'fill="none" stroke="{SAL_CANOPY_DEEP}" stroke-width="1.3" stroke-linecap="round" opacity="0.48"/>',
    ])
    if with_blossoms:
        for i in range(6):
            ang = seed * 1.7 + i * 1.05
            bx = cx + math.cos(ang) * r * 0.46
            by = dome_y + math.sin(ang) * r * 0.34 * g_sy
            col = VERMILION if i % 3 == 0 else (MARIGOLD if i % 3 == 1 else LOTUS_PINK)
            parts.append(
                f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="{_fmt(max(1.8, r * 0.12))}" '
                f'fill="{col}" opacity="0.92"/>'
            )
    return "\n".join(parts)


def _forest_canopy_grove(
    trees: Sequence[Tuple[float, float, float, bool, int]],
    pitch_proj: Dict[str, float],
    *,
    project_y: bool = True,
    undergrowth_op: float = 0.38,
) -> str:
    """Cohesive layered banyan/sal forest canopy grove with undergrowth shadow & Y-sorted domes."""
    if not trees:
        return ""
    g_sy = pitch_proj["ground_y_scale"]
    sdx = pitch_proj["shadow_dx"] * 0.95
    sdy = pitch_proj["shadow_dy"] * 0.85

    resolved: List[Tuple[float, float, float, bool, int]] = []
    for tx, ty, tr, bl, sd in trees:
        py = _proj_y(ty, pitch_proj) if project_y else ty
        resolved.append((tx, py, tr, bl, sd))
    # Sort back-to-front by screen Y for genuine 2.5D canopy dome occlusion
    resolved.sort(key=lambda item: item[1])

    parts: List[str] = []
    # Unified forest floor moss & cast shadow bed connecting the grove
    for tx, py, tr, _, _ in resolved:
        parts.append(
            f'<ellipse cx="{_fmt(tx + sdx * 0.55)}" cy="{_fmt(py + sdy * 0.55)}" '
            f'rx="{_fmt(tr * 1.48)}" ry="{_fmt(tr * 1.04 * g_sy)}" '
            f'fill="{SAL_CANOPY_DEEP}" opacity="{_fmt(undergrowth_op)}"/>'
        )
    for tx, py, tr, bl, sd in resolved:
        style = "banyan" if (sd % 2 == 0) else "sal"
        parts.append(
            _tree_cluster(tx, py, tr, with_blossoms=bl, seed=sd, pitch_proj=pitch_proj, canopy_style=style)
        )
    return "\n".join(parts)


def _diya_glint(
    u: str,
    x: float,
    y: float,
    phase: float,
    seed: float,
    *,
    scale: float = 1.0,
    boost: float = 1.0,
    water_reflection: bool = False,
) -> str:
    """Animated flickering warm-amber diya flame with radial gradient halo."""
    s = _clamp(scale, 0.35, 3.0)
    b = _clamp(boost, 0.3, 1.45)
    flicker = 0.82 + 0.18 * math.sin(phase * math.tau * 2.0 + seed * 3.7)
    r_halo = 15.0 * s * flicker * b
    r_core = 2.8 * s * flicker
    out = [
        f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="{_fmt(r_halo)}" '
        f'fill="url(#{u}_diya_halo)" opacity="{_fmt(min(1.0, 0.84 * b))}"/>',
        f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="{_fmt(r_core * 1.5)}" '
        f'fill="{SAFFRON}" opacity="{_fmt(min(1.0, 0.80 * b))}"/>',
        f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="{_fmt(r_core)}" '
        f'fill="{GOLD_SHEEN}" opacity="0.96"/>',
    ]
    if water_reflection:
        rx = 3.2 * s * flicker
        ry = 11.5 * s * (0.85 + 0.15 * math.cos(phase * math.tau * 2.0 + seed))
        out.append(
            f'<ellipse cx="{_fmt(x + 1.4 * s)}" cy="{_fmt(y + 9.5 * s)}" '
            f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
            f'fill="url(#{u}_diya_halo)" opacity="{_fmt(min(0.85, 0.56 * b))}"/>'
        )
    return "\n".join(out)


def _diya_step_row(
    u: str,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    count: int,
    phase: float,
    *,
    scale: float = 0.72,
    boost: float = 1.0,
    seed_base: float = 0.0,
    water_reflection: bool = False,
) -> str:
    """Flickering warm-gold diya lamp row along temple steps or courtyard stairs."""
    n = max(2, min(24, int(count)))
    parts: List[str] = []
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        parts.append(
            _diya_glint(
                u, x, y, phase, seed_base + i * 0.95,
                scale=scale, boost=boost, water_reflection=water_reflection,
            )
        )
    return "\n".join(parts)


def _drifting_clouds(
    phase: float,
    tod_prof: Dict[str, Any],
    seed_offset: float = 0.0,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """True 3-Plane Cloud-to-Ground Parallax with organic warm-parchment wisps (40° & 60°).

    Plane 1 (0.65x velocity): Soft dappled ground-plane cloud shadows drifting across
             courtyards, roofs, and rivers with pitch-coupled altitude offset.
    Plane 2 (1.25x velocity): Midground elongated warm-parchment atmospheric wisps
             gliding softly between high spires and foreground clouds.
    Plane 3 (1.85x velocity): Varied, non-repeating asymmetrical Ghibli/Shin-chan
             foreground cumulus banks & gossamer edge wisps with sunlit ivory/gold rims.
    """
    proj = pitch_proj if pitch_proj is not None else pitch_projection(50.0)
    cf = tod_prof["cloud_fill"]
    cm = tod_prof.get("cloud_mid", CLOUD_CREAM)
    cs = tod_prof["cloud_shade"]
    sh_dx = proj["cloud_shadow_dx"]
    sh_dy = proj["cloud_shadow_dy"]
    rw = proj["roof_plan_weight"]
    ph = _safe_float(phase, 0.0)

    # Non-repeating asymmetrical foreground cumulus anchors (x, y, scale, opacity, speed, variant)
    clouds = [
        (146.0, 82.0, 1.18, 0.56, 1.00, 0),
        (1098.0, 98.0, 1.06, 0.52, 0.94, 1),
        (1148.0, 622.0, 1.12, 0.44, 1.08, 2),
        (128.0, 628.0, 0.96, 0.42, 0.96, 0),
    ]
    parts: List[str] = []

    # Plane 1: Ground-Plane Drifting Dappled Cloud Shadow Patches (slow 0.65x parallax)
    for idx, (bx, by, sc, op, speed, var) in enumerate(clouds):
        ang = (ph + seed_offset + idx * 0.23) * math.tau
        g_drift_x = math.sin(ang) * 28.0 * speed
        g_drift_y = math.cos(ang * 0.95) * 7.5 * speed
        gx = bx + g_drift_x + sh_dx
        gy = by + g_drift_y + sh_dy
        sh_op = _clamp(op * (0.22 + 0.10 * rw), 0.08, 0.24)
        flip = -1.0 if var == 1 else 1.0
        parts.append(
            f'<g opacity="{_fmt(sh_op)}" '
            f'transform="translate({_fmt(gx)},{_fmt(gy)}) scale({_fmt(sc * 1.12 * flip)},{_fmt(sc * 0.92)})">'
            f'<ellipse cx="-26" cy="5" rx="70" ry="17" fill="{SHADOW_UMBRA}"/>'
            f'<ellipse cx="32" cy="1" rx="58" ry="14" fill="{SHADOW_UMBRA}"/>'
            f'<ellipse cx="4" cy="-3" rx="48" ry="13" fill="{UMBER}"/>'
            f'</g>'
        )

    # Plane 2: Midground Warm-Parchment Cloud Parallax Wisps (1.25x velocity)
    wisp_anchors = [
        (340.0, 142.0, 1.10, 0.30, 1.0),
        (930.0, 224.0, 0.96, 0.26, -1.0),
        (860.0, 518.0, 1.04, 0.24, 1.0),
        (310.0, 536.0, 0.90, 0.22, -1.0),
    ]
    for w_idx, (wx, wy, wsc, wop, wflip) in enumerate(wisp_anchors):
        wang = (ph + seed_offset + 0.31 + w_idx * 0.27) * math.tau
        mx = wx + math.sin(wang) * 52.0
        my = wy + math.cos(wang) * 10.0
        parts.append(
            f'<g opacity="{_fmt(wop)}" transform="translate({_fmt(mx)},{_fmt(my)}) scale({_fmt(wsc * wflip)},{_fmt(wsc)})">'
            f'<path d="M -118,6 Q -58,-12 8,1 Q 66,12 126,-6" fill="none" stroke="{cf}" '
            f'stroke-width="11.0" stroke-linecap="round" opacity="0.64"/>'
            f'<path d="M -88,12 Q -18,0 48,9 Q 94,14 134,2" fill="none" stroke="{cm}" '
            f'stroke-width="6.5" stroke-linecap="round" opacity="0.58"/>'
            f'<path d="M -62,-2 Q -8,-14 54,-4" fill="none" stroke="{GOLD_SHEEN}" '
            f'stroke-width="2.6" stroke-linecap="round" opacity="0.62"/>'
            f'</g>'
        )

    # Plane 3: Foreground High-Altitude Varied Sunlit Cumulus & Gossamer Wisps (1.85x velocity)
    for idx, (bx, by, sc, op, speed, var) in enumerate(clouds):
        ang = (ph + seed_offset + idx * 0.23) * math.tau
        c_drift_x = math.sin(ang) * 72.0 * speed
        c_drift_y = math.cos(ang * 0.95) * 16.0 * speed
        x = bx + c_drift_x
        y = by + c_drift_y
        flip = -1.0 if var == 1 else 1.0
        if var == 2:
            # Elongated gossamer cirrus-cumulus wisp bank for foreground variety
            body = (
                f'<path d="M -112,10 Q -54,19 10,14 Q 68,18 116,5 Q 64,-2 4,3 Q -58,0 -112,10 Z" fill="{cs}" opacity="0.62"/>'
                f'<ellipse cx="-52" cy="4" rx="44" ry="13" fill="{cm}" opacity="0.90"/>'
                f'<ellipse cx="38" cy="3" rx="48" ry="12" fill="{cm}" opacity="0.88"/>'
                f'<ellipse cx="-8" cy="-4" rx="54" ry="16" fill="{cf}"/>'
                f'<path d="M -86,-2 Q -22,-18 46,-7 Q 86,-2 124,-8" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.4" stroke-linecap="round" opacity="0.78"/>'
                f'<path d="M -128,6 Q -94,8 -64,5" fill="none" stroke="{cf}" stroke-width="4.2" stroke-linecap="round" opacity="0.54"/>'
            )
        else:
            # Billowing warm-parchment Ghibli cumulus puff with tapered wisp tails
            body = (
                f'<path d="M -94,12 Q -52,20 4,16 Q 58,19 96,7 Q 52,1 -12,4 Q -58,2 -94,12 Z" fill="{cs}" opacity="0.68"/>'
                f'<ellipse cx="-46" cy="4" rx="38" ry="15" fill="{cm}"/>'
                f'<ellipse cx="36" cy="5" rx="44" ry="14" fill="{cm}"/>'
                f'<ellipse cx="-10" cy="-6" rx="48" ry="20" fill="{cf}"/>'
                f'<ellipse cx="-38" cy="-3" rx="28" ry="14" fill="{cf}"/>'
                f'<ellipse cx="26" cy="-3" rx="32" ry="14" fill="{cf}"/>'
                f'<path d="M -70,-7 Q -20,-26 38,-12" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.6" stroke-linecap="round" opacity="0.78"/>'
                f'<path d="M 60,2 Q 96,-3 128,-9" fill="none" stroke="{cf}" stroke-width="4.0" stroke-linecap="round" opacity="0.58"/>'
                f'<path d="M -68,7 Q -98,10 -122,6" fill="none" stroke="{cm}" stroke-width="3.6" stroke-linecap="round" opacity="0.52"/>'
            )
        parts.append(
            f'<g opacity="{_fmt(op)}" transform="translate({_fmt(x)},{_fmt(y)}) scale({_fmt(sc * flip)},{_fmt(sc)})">'
            f'{body}'
            f'</g>'
        )
    return "\n".join(parts)


def _drifting_birds(phase: float, base_x: float, base_y: float, count: int = 5, col: str = INK_SOFT) -> str:
    """Small animated V-wing bird flock gliding across the sacred city."""
    parts: List[str] = []
    for i in range(count):
        t = (phase + i * 0.04) % 1.0
        dx = math.sin(phase * math.tau + i * 0.3) * 46.0 + i * 19.0
        dy = math.cos(phase * math.tau + i * 0.5) * 14.0 + (i % 2) * 11.0 - i * 3.5
        flap = math.sin(t * math.tau * 3.0 + i * 1.4) * 3.2
        x = base_x + dx
        y = base_y + dy
        sc = 0.85 + 0.15 * (i % 3)
        parts.append(
            f'<path d="M {_fmt(x - 8 * sc)},{_fmt(y + flap)} '
            f'Q {_fmt(x - 3 * sc)},{_fmt(y - 4 * sc)} {_fmt(x)},{_fmt(y)} '
            f'Q {_fmt(x + 3 * sc)},{_fmt(y - 4 * sc)} {_fmt(x + 8 * sc)},{_fmt(y + flap)}" '
            f'fill="none" stroke="{col}" stroke-width="1.7" stroke-linecap="round" opacity="0.76"/>'
        )
    return "\n".join(parts)


def _wooden_boat(x: float, y: float, angle_deg: float, scale: float = 1.0, with_sail: bool = False) -> str:
    """Tiny overhead wooden river boat or sea dhow."""
    s = _clamp(scale, 0.4, 2.2)
    sail = ""
    if with_sail:
        sail = (
            f'<path d="M -2,-1 Q 10,-12 11,0 Q 5,6 -2,2 Z" '
            f'fill="{PARCHMENT}" stroke="{INK}" stroke-width="1.0"/>'
        )
    return (
        f'<g transform="translate({_fmt(x)},{_fmt(y)}) rotate({_fmt(angle_deg)}) scale({_fmt(s)})">'
        f'<path d="M -14,0 Q 0,-7 15,0 Q 0,7 -14,0 Z" '
        f'fill="{BRONZE}" stroke="{INK}" stroke-width="1.2"/>'
        f'<path d="M -9,0 Q 0,-4 10,0 Q 0,4 -9,0 Z" fill="{SANDSTONE_SHADE}" opacity="0.78"/>'
        f'{sail}'
        f'</g>'
    )


def _water_ripples(
    coords: Sequence[Tuple[float, float, float]],
    phase: float,
    col: str = PARCHMENT_JADE_LIGHT,
    opacity: float = 0.56,
) -> str:
    """Multi-layered animated warm slate-jade & sunlit water ripples (strictly 0 cold cyan)."""
    ph = _safe_float(phase, 0.0)
    parts: List[str] = []
    for idx, (x, y, w) in enumerate(coords):
        depth_sc = _clamp(0.76 + 0.42 * (y / 720.0), 0.72, 1.24)
        ew = w * depth_sc
        shift = math.sin(ph * math.tau + idx * 0.9) * 11.5 * depth_sc
        op = opacity * (0.70 + 0.30 * math.sin(ph * math.tau * 2.0 + idx * 1.3))
        x0 = x + shift - ew * 0.5
        x1 = x + shift + ew * 0.5
        # Deep warm slate-jade trough shadow line for 3D wave volume
        parts.append(
            f'<path d="M {_fmt(x0 - 5)},{_fmt(y + 4.4 * depth_sc)} '
            f'Q {_fmt(x + shift)},{_fmt(y + 1.2 * depth_sc)} {_fmt(x1 + 5)},{_fmt(y + 4.4 * depth_sc)}" '
            f'fill="none" stroke="{SLATE_JADE_DEEP}" stroke-width="{_fmt(2.4 * depth_sc)}" '
            f'stroke-linecap="round" opacity="{_fmt(op * 0.48)}"/>'
        )
        # Soft warm slate-jade under-ripple current ribbon
        parts.append(
            f'<path d="M {_fmt(x0 - 4)},{_fmt(y + 2.4 * depth_sc)} '
            f'Q {_fmt(x + shift - ew * 0.18)},{_fmt(y - 1.2 * depth_sc)} {_fmt(x + shift)},{_fmt(y + 2.4 * depth_sc)} '
            f'Q {_fmt(x + shift + ew * 0.18)},{_fmt(y + 5.6 * depth_sc)} {_fmt(x1 + 4)},{_fmt(y + 2.4 * depth_sc)}" '
            f'fill="none" stroke="{SLATE_JADE_LIGHT}" stroke-width="{_fmt(2.7 * depth_sc)}" '
            f'stroke-linecap="round" opacity="{_fmt(op * 0.66)}"/>'
        )
        # Primary sunlit warm parchment-jade / golden crest line
        parts.append(
            f'<path d="M {_fmt(x0)},{_fmt(y)} '
            f'Q {_fmt(x + shift - ew * 0.16)},{_fmt(y - 3.6 * depth_sc)} {_fmt(x + shift)},{_fmt(y)} '
            f'Q {_fmt(x + shift + ew * 0.16)},{_fmt(y + 3.6 * depth_sc)} {_fmt(x1)},{_fmt(y)}" '
            f'fill="none" stroke="{col}" stroke-width="{_fmt(2.0 * depth_sc)}" '
            f'stroke-linecap="round" opacity="{_fmt(op)}"/>'
        )
        # Crisp warm sunlit glint fleck
        if idx % 2 == 0:
            gx = x + shift + math.cos(ph * math.tau + idx) * ew * 0.18
            parts.append(
                f'<line x1="{_fmt(gx - 8 * depth_sc)}" y1="{_fmt(y - 3.0 * depth_sc)}" '
                f'x2="{_fmt(gx + 8 * depth_sc)}" y2="{_fmt(y - 3.0 * depth_sc)}" '
                f'stroke="{GOLD_SHEEN}" stroke-width="{_fmt(1.35 * depth_sc)}" '
                f'stroke-linecap="round" opacity="{_fmt(op * 0.78)}"/>'
            )
    return "\n".join(parts)


def _river_lotus_diya_glints(
    u: str,
    spots: Sequence[Tuple[float, float, float]],
    phase: float,
    *,
    boost: float = 1.0,
    include_lotus: bool = True,
) -> str:
    """Floating sacred lotus blooms & flickering drifting diya glints on warm slate-jade rivers."""
    ph = _safe_float(phase, 0.0)
    parts: List[str] = []
    for idx, (x, y, sc) in enumerate(spots):
        s = _clamp(_safe_float(sc, 1.0), 0.45, 1.8)
        drift_x = math.sin(ph * math.tau + idx * 1.15) * 6.5 * s
        drift_y = math.cos(ph * math.tau + idx * 0.85) * 2.4 * s
        px = x + drift_x
        py = y + drift_y
        # Subtle concentric water ring around floating lotus/diya
        ring_t = (ph + idx * 0.19) % 1.0
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py + 1.0 * s)}" '
            f'rx="{_fmt((5.0 + 11.0 * ring_t) * s)}" ry="{_fmt((2.4 + 5.2 * ring_t) * s)}" '
            f'fill="none" stroke="{PARCHMENT_JADE_LIGHT}" stroke-width="{_fmt(1.0 * s)}" '
            f'opacity="{_fmt(0.54 * (1.0 - ring_t))}"/>'
        )
        if include_lotus and idx % 2 == 0:
            petal_col = LOTUS_PINK if (idx % 4 == 0) else CREAM
            parts.append(
                f'<ellipse cx="{_fmt(px + 2.8 * s)}" cy="{_fmt(py + 1.8 * s)}" '
                f'rx="{_fmt(6.8 * s)}" ry="{_fmt(3.8 * s)}" fill="{LEAF_MID}" stroke="{INK}" stroke-width="{_fmt(0.75 * s)}"/>'
                f'<ellipse cx="{_fmt(px - 2.6 * s)}" cy="{_fmt(py + 1.2 * s)}" '
                f'rx="{_fmt(4.6 * s)}" ry="{_fmt(2.6 * s)}" fill="{LEAF_BRIGHT}" opacity="0.88"/>'
                f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(3.6 * s)}" fill="{petal_col}" stroke="{INK}" stroke-width="{_fmt(0.7 * s)}"/>'
                f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(1.4 * s)}" fill="{GOLD_BRIGHT}"/>'
            )
        else:
            parts.append(
                _diya_glint(
                    u, px, py, ph, idx * 1.37 + 0.4,
                    scale=0.72 * s, boost=boost, water_reflection=True,
                )
            )
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# City 1: Golden Lanka Island (Suvarna Lanka)
# ---------------------------------------------------------------------------

def _render_golden_lanka(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<radialGradient id="{u}_sea" cx="50%" cy="48%" r="68%">'
        f'<stop offset="0%" stop-color="{OCEAN_LIGHT}"/>'
        f'<stop offset="52%" stop-color="{OCEAN_MID}"/>'
        f'<stop offset="100%" stop-color="{OCEAN_DEEP}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_island" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{GOLD_ANTIQUE}"/>'
        f'<stop offset="100%" stop-color="{BRONZE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_fort" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{GOLD_SHEEN}"/>'
        f'<stop offset="48%" stop-color="{GOLD_WARM}"/>'
        f'<stop offset="100%" stop-color="{GOLD_DEEP}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun" cx="22%" cy="18%" r="65%">'
        f'<stop offset="0%" stop-color="{tod_prof["sun_color"]}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{tod_prof["haze_color"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
    )

    parts: List[str] = []
    cy_isl = _proj_y(384.0, proj)
    sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]

    # 1. Surrounding Warm-Indigo Ocean + High-Angle Horizon Band
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_sea)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    wave_pts = [
        (120, 118, 72), (280, 86, 58), (985, 92, 76), (1145, 165, 64),
        (92, 310, 68), (1168, 340, 72), (145, 562, 74), (320, 650, 68),
        (960, 638, 76), (1138, 542, 62), (640, 680, 84), (650, 56, 72),
        (208, 442, 56), (1072, 446, 60), (440, 676, 62), (838, 672, 58),
    ]
    parts.append(_water_ripples(wave_pts, phase, col=PARCHMENT_JADE_LIGHT, opacity=0.56))
    parts.append(
        _water_ripples(
            [(218, 188, 52), (1042, 228, 56), (238, 604, 54), (1022, 584, 58)],
            (phase + 0.35) % 1.0,
            col=tod_prof["water_tint"],
            opacity=tod_prof["water_tint_op"] + 0.16,
        )
    )

    # 2. Animated Concentric Surf Foam Rings & Shallow Sage Reef Halo
    foam_pulse = math.sin(phase * math.tau) * 5.5
    foam_pulse2 = math.cos(phase * math.tau) * 4.0
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cy_isl)}" rx="{_fmt(492 + foam_pulse)}" ry="{_fmt((262 + foam_pulse * 0.55) * sy)}" '
        f'fill="none" stroke="{CLOUD_CREAM}" stroke-width="5.0" stroke-dasharray="32 16 14 14" '
        f'opacity="{_fmt(0.48 + 0.14 * math.sin(phase * math.tau))}"/>'
    )
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cy_isl)}" rx="{_fmt(462 + foam_pulse2)}" ry="{_fmt((242 + foam_pulse2 * 0.55) * sy)}" '
        f'fill="{SAGE_SEA_LIGHT}" opacity="0.32"/>'
    )
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cy_isl)}" rx="{_fmt(444 - foam_pulse * 0.5)}" ry="{_fmt((230 - foam_pulse * 0.3) * sy)}" '
        f'fill="none" stroke="{IVORY}" stroke-width="3.2" stroke-dasharray="22 14" opacity="0.54"/>'
    )

    # 3. Trikuta Island Landmass & Pitch-Aware Cliff Face
    cliff_h = 20.0 * elev * (0.40 + 0.70 * fw)
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cy_isl + cliff_h)}" rx="430" ry="{_fmt(218 * sy)}" '
        f'fill="{BRONZE_DEEP}" stroke="{INK}" stroke-width="2.6"/>'
    )
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cy_isl)}" rx="430" ry="{_fmt(218 * sy)}" '
        f'fill="url(#{u}_island)" stroke="{INK}" stroke-width="3.0"/>'
    )

    # 4. Outer Concentric Golden Fortress Ramparts (Pitch-Projected Octagonal Citadel)
    raw_outer = [
        (430, 198), (792, 188), (972, 286), (980, 444),
        (820, 558), (468, 566), (300, 466), (294, 302),
    ]
    outer_pts = [(x, _proj_y(y, proj)) for x, y in raw_outer]
    wall_extrude = 16.0 * elev * (0.35 + 0.75 * fw)
    outer_poly = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in outer_pts)
    outer_base_poly = " ".join(f"{_fmt(x)},{_fmt(y + wall_extrude)}" for x, y in outer_pts)

    parts.append(
        f'<polygon points="{outer_poly}" fill="{UMBER}" opacity="0.28" '
        f'transform="translate({_fmt(proj["shadow_dx"])},{_fmt(proj["shadow_dy"] + wall_extrude * 0.5)})"/>'
    )
    # Extruded golden fortress rampart wall face
    parts.append(
        f'<polygon points="{outer_base_poly}" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<polygon points="{outer_poly}" fill="url(#{u}_fort)" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<polygon points="{outer_poly}" fill="none" stroke="{GOLD_SHEEN}" stroke-width="3.4" '
        f'stroke-dasharray="10 10" opacity="0.72"/>'
    )

    raw_inner = [
        (448, 220), (776, 210), (940, 298), (946, 430),
        (802, 534), (484, 542), (332, 452), (326, 314),
    ]
    inner_pts = [(x, _proj_y(y, proj)) for x, y in raw_inner]
    parts.append(
        f'<polygon points="{" ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in inner_pts)}" '
        f'fill="{SANDSTONE_MID}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
    )
    # Vanishing-point sandstone courtyard flagstone paving inside Lanka's outer ramparts
    parts.append(_perspective_flagstone_paving(458, 234, 818, 514, proj, cols=9, rows=7, opacity=0.28, tile_tone_op=0.18))

    # Colonnaded golden palace courtyard wings (pitch-aware 2.5D mandapas)
    wings = [
        (514, 216, 94, 34, GOLD_WARM), (694, 212, 94, 34, GOLD_WARM),
        (838, 290, 72, 50, SANDSTONE_LIGHT), (832, 428, 76, 44, GOLD_WARM),
        (738, 474, 82, 36, SANDSTONE_LIGHT), (492, 486, 76, 34, GOLD_WARM),
    ]
    for wx, wy, ww, wh, wc in wings:
        parts.append(
            _mandapa_hall(
                wx, wy, ww, wh,
                wall_h=16.0, roof_col=wc, wall_col=GOLD_ANTIQUE, shade_col=GOLD_DEEP,
                inner_col=CREAM, colonnade=True, stepped_roof=True,
                flagstone_grid=False, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    for vx, vy in outer_pts:
        parts.append(_chhatri_pavilion(vx, vy, scale=1.18, dome_col=GOLD_BRIGHT, pitch_proj=proj))

    # Grand Southern Tiered Dravida Gopuram Gateway + Ceremonial Golden Road with Diya Steps
    gate_y = _proj_y(554.0, proj)
    road_top_y = _proj_y(462.0, proj)
    parts.append(
        f'<polygon points="{_fmt(_vp_x(614, gate_y, proj))},{_fmt(gate_y)} '
        f'{_fmt(_vp_x(666, gate_y, proj))},{_fmt(gate_y)} '
        f'{_fmt(_vp_x(670, road_top_y, proj))},{_fmt(road_top_y)} '
        f'{_fmt(_vp_x(610, road_top_y, proj))},{_fmt(road_top_y)}" '
        f'fill="{FLAGSTONE_PALE}" stroke="{UMBER_LIGHT}" stroke-width="1.5"/>'
    )
    parts.append(
        _gopuram_tower(
            640.0, gate_y, scale=1.18,
            base_col=GOLD_WARM, mid_col=GOLD_BRIGHT, shade_col=GOLD_ANTIQUE, deep_col=GOLD_DEEP,
            accent_col=TERRACOTTA, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    # Flickering diya rows lining the ceremonial southern staircase
    parts.append(_diya_step_row(u, 610, road_top_y + 4, 614, gate_y - 8, 5, phase, scale=0.66, boost=tod_prof["diya_boost"], seed_base=1.0))
    parts.append(_diya_step_row(u, 670, road_top_y + 4, 666, gate_y - 8, 5, phase, scale=0.66, boost=tod_prof["diya_boost"], seed_base=6.0))

    # 5. Lush Emerald Ashoka Vatika Grove + Animated Lotus Pond
    grove_cy = _proj_y(430.0, proj)
    parts.append(
        f'<ellipse cx="424" cy="{_fmt(grove_cy)}" rx="96" ry="{_fmt(66 * sy)}" fill="{LEAF_DARK}" opacity="0.48"/>'
    )
    parts.append(_lotus_pond(430, 436, 35, 21, phase, proj, seed=2))
    grove_trees = [
        (356, 366, 24, True, 1), (398, 352, 26, True, 2), (446, 366, 22, True, 3),
        (348, 416, 27, True, 4), (384, 468, 25, True, 5), (432, 492, 23, True, 6),
        (482, 470, 21, True, 7), (488, 404, 20, False, 8), (338, 456, 20, True, 9),
        (380, 394, 20, False, 10),
    ]
    parts.append(
        f'<ellipse cx="422" cy="{_fmt(grove_cy + 4)}" rx="112" ry="{_fmt(78 * sy)}" fill="{GROVE_MOSS}" opacity="0.48"/>'
    )
    parts.append(_forest_canopy_grove(grove_trees, proj, project_y=True, undergrowth_op=0.34))
    parts.append(_chhatri_pavilion(458, _proj_y(432, proj), scale=0.92, dome_col=CREAM, pitch_proj=proj))

    east_garden = [
        (864, 360, 22, True, 11), (902, 388, 24, True, 12),
        (882, 432, 21, True, 13), (916, 422, 18, False, 14),
    ]
    parts.append(_forest_canopy_grove(east_garden, proj, project_y=True, undergrowth_op=0.32))

    # 6. Inner Concentric Golden Citadel & Mandala Courtyard Grid
    cit_cy = _proj_y(362.0, proj)
    cit_h = 14.0 * elev * (0.35 + 0.70 * fw)
    parts.append(
        f'<ellipse cx="662" cy="{_fmt(cit_cy + cit_h)}" rx="184" ry="{_fmt(112 * sy)}" '
        f'fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="662" cy="{_fmt(cit_cy)}" rx="184" ry="{_fmt(112 * sy)}" '
        f'fill="url(#{u}_fort)" stroke="{INK}" stroke-width="2.8"/>'
        f'<ellipse cx="662" cy="{_fmt(cit_cy - 3)}" rx="158" ry="{_fmt(90 * sy)}" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
    )
    parts.append(_mandala_courtyard_grid(662, 358, 126, 70, proj, fill_col=SANDSTONE_LIGHT))

    # 7. Pitch-Aware Terraced Shikhara Palace Complex (Central Crown)
    palace_spires = [
        (578, 326, 0.90, False),
        (746, 326, 0.90, False),
        (604, 388, 0.98, True),
        (720, 388, 0.98, True),
        (662, 302, 1.08, True),
        (662, 368, 1.56, True),
    ]
    for sx, sy_raw, sc, flg in palace_spires:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_raw, proj), sc,
                base_col=GOLD_WARM, mid_col=GOLD_BRIGHT,
                shade_col=GOLD_ANTIQUE, deep_col=GOLD_DEEP,
                flag_phase=(phase + sx * 0.002) % 1.0,
                with_flag=flg, flag_col=VERMILION,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    rampart_lights = [
        (510, 194), (610, 190), (712, 188), (882, 236),
        (962, 365), (892, 504), (385, 516), (304, 385),
    ]
    for idx, (lx, ly) in enumerate(rampart_lights):
        parts.append(_diya_glint(u, lx, _proj_y(ly, proj), phase, idx * 1.1, scale=0.78, boost=tod_prof["diya_boost"]))

    # 8. Atmospheric Sunlight, Drifting Birds & Sunlit Ghibli Clouds
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_sun)"/>')
    parts.append(_drifting_birds(phase, 825, 150, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.0, pitch_proj=proj))

    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 2: Ayodhya & Sarayu Ghats
# ---------------------------------------------------------------------------

def _render_ayodhya_sarayu(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<linearGradient id="{u}_ground" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{EARTH_WARM}"/>'
        f'<stop offset="100%" stop-color="{EARTH_SHADE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_river" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SLATE_JADE_DEEP}"/>'
        f'<stop offset="42%" stop-color="{SLATE_JADE_MID}"/>'
        f'<stop offset="78%" stop-color="{PARCHMENT_JADE_DEEP}"/>'
        f'<stop offset="100%" stop-color="{SLATE_JADE_LIGHT}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_river_glow" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{AMBER_GLOW}" stop-opacity="0.06"/>'
        f'<stop offset="48%" stop-color="{AMBER_GLOW}" stop-opacity="0.36"/>'
        f'<stop offset="78%" stop-color="{SAFFRON}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{AMBER_GLOW}" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_dusk_wash" cx="76%" cy="22%" r="72%">'
        f'<stop offset="0%" stop-color="{tod_prof["sun_color"]}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{tod_prof["haze_color"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
    )

    parts: List[str] = []
    rw = proj["roof_plan_weight"]

    # 1. Alluvial Plain Ground + High-Angle Horizon Band
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_ground)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # True vanishing-point stone courtyard flagstone paving across Ayodhya royal district
    parts.append(_perspective_flagstone_paving(40, 40, 1120, 560, proj, cols=14, rows=9, opacity=0.26, tile_tone_op=0.16))

    # Pitch-aware 2.5D town quarters (colonnaded terracotta & sandstone courtyard blocks)
    city_blocks = [
        (46, 52, 132, 66, TERRACOTTA), (192, 46, 114, 54, SANDSTONE_MID),
        (44, 140, 114, 78, SANDSTONE_SHADE), (52, 240, 108, 126, SANDSTONE_MID),
        (58, 396, 138, 68, TERRACOTTA), (218, 418, 126, 62, SANDSTONE_MID),
        (778, 62, 122, 64, SANDSTONE_MID), (918, 48, 132, 64, TERRACOTTA),
        (710, 314, 108, 62, TERRACOTTA), (366, 398, 94, 56, SANDSTONE_SHADE),
    ]
    for bx, by, bw, bh, bc in city_blocks:
        parts.append(
            _mandapa_hall(
                bx, by, bw, bh,
                wall_h=17.0, roof_col=bc, wall_col=SANDSTONE_MID, shade_col=SANDSTONE_DEEP,
                inner_col=SANDSTONE_LIGHT, colonnade=True, stepped_roof=True,
                flagstone_grid=(bw >= 110), shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    # 2. Festive Chariot Avenues (Rajapatha)
    py342 = _proj_y(342, proj)
    py518 = _proj_y(518, proj)
    py544 = _proj_y(544, proj)
    py222 = _proj_y(222, proj)
    py282 = _proj_y(282, proj)
    py242 = _proj_y(242, proj)
    py184 = _proj_y(184, proj)
    parts.append(
        f'<polygon points="480,{_fmt(py342)} 544,{_fmt(py342)} 742,{_fmt(py518)} 656,{_fmt(py544)}" '
        f'fill="{PARCHMENT}" stroke="{UMBER}" stroke-width="2.0"/>'
        f'<polygon points="622,{_fmt(py222)} 622,{_fmt(py282)} 1038,{_fmt(py242)} 1022,{_fmt(py184)}" '
        f'fill="{PARCHMENT}" stroke="{UMBER}" stroke-width="2.0"/>'
    )
    for gx, gy, gx2, gy2 in [
        (524, 376, 586, 360), (576, 420, 642, 404), (626, 466, 696, 448),
        (716, 212, 722, 272), (824, 202, 830, 260), (930, 192, 936, 248),
    ]:
        pgy = _proj_y(gy, proj)
        pgy2 = _proj_y(gy2, proj)
        parts.append(
            f'<path d="M {gx},{_fmt(pgy)} Q {(gx + gx2) * 0.5:.1f},{_fmt((pgy + pgy2) * 0.5 + 10)} {gx2},{_fmt(pgy2)}" '
            f'fill="none" stroke="{MARIGOLD}" stroke-width="3.4" stroke-dasharray="6 4"/>'
        )
    ch_t = (phase * 0.6) % 1.0
    for offset in [0.14, 0.54]:
        t = (ch_t + offset) % 1.0
        cx = 528 + t * 140
        cy = _proj_y(372 + t * 114, proj)
        parts.append(
            f'<g transform="translate({_fmt(cx)},{_fmt(cy)}) rotate(38)">'
            f'<rect x="-13" y="-8" width="26" height="16" rx="4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.3"/>'
            f'<rect x="-7" y="-4" width="14" height="8" rx="2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="0.9"/>'
            f'</g>'
        )

    # 3. Grand Royal Palace Quadrangle (Pitch-Aware 2.5D Mandapa + Mandala Courtyard + Lotus Pond)
    parts.append(
        _mandapa_hall(
            224, 92, 408, 268,
            wall_h=24.0, roof_col=SANDSTONE_MID, wall_col=SANDSTONE_LIGHT, shade_col=SANDSTONE_SHADE,
            inner_col=CREAM, colonnade=True, stepped_roof=False,
            flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    # Inner royal garden & mandala courtyard paving (true vanishing-point trapezoid)
    q_y = _proj_y(140, proj) - 24.0 * proj["elev_scale"] * (0.45 + 0.72 * proj["facade_weight"])
    q_h = _proj_ry(170, proj)
    q_y2 = q_y + q_h
    q_ym1 = q_y + q_h * 0.43
    q_ym2 = q_ym1 + max(14.0, q_h * 0.14)
    gtl, gtr = _vp_x(282, q_y, proj), _vp_x(574, q_y, proj)
    gbl, gbr = _vp_x(282, q_y2, proj), _vp_x(574, q_y2, proj)
    ptl, ptr = _vp_x(416, q_y, proj), _vp_x(440, q_y, proj)
    pbl, pbr = _vp_x(416, q_y2, proj), _vp_x(440, q_y2, proj)
    hl1, hr1 = _vp_x(282, q_ym1, proj), _vp_x(574, q_ym1, proj)
    hl2, hr2 = _vp_x(282, q_ym2, proj), _vp_x(574, q_ym2, proj)
    parts.append(
        f'<polygon points="{_fmt(gtl)},{_fmt(q_y)} {_fmt(gtr)},{_fmt(q_y)} {_fmt(gbr)},{_fmt(q_y2)} {_fmt(gbl)},{_fmt(q_y2)}" '
        f'fill="{LEAF_MID}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<polygon points="{_fmt(ptl)},{_fmt(q_y)} {_fmt(ptr)},{_fmt(q_y)} {_fmt(pbr)},{_fmt(q_y2)} {_fmt(pbl)},{_fmt(q_y2)}" '
        f'fill="{FLAGSTONE_PALE}" stroke="{UMBER_LIGHT}" stroke-width="1.0"/>'
        f'<polygon points="{_fmt(hl1)},{_fmt(q_ym1)} {_fmt(hr1)},{_fmt(q_ym1)} {_fmt(hr2)},{_fmt(q_ym2)} {_fmt(hl2)},{_fmt(q_ym2)}" '
        f'fill="{FLAGSTONE_PALE}" stroke="{UMBER_LIGHT}" stroke-width="1.0"/>'
    )
    # Central palace lotus pond with animated ripples
    pond_cy_world = 225.0 - (24.0 * proj["elev_scale"] * (0.45 + 0.72 * proj["facade_weight"])) / max(0.5, proj["ground_y_scale"])
    parts.append(_lotus_pond(428, pond_cy_world, 34, 26, phase, proj, seed=5))

    for px, py in [(232, 96), (624, 96), (232, 352), (624, 352)]:
        parts.append(_chhatri_pavilion(px, _proj_y(py, proj), scale=1.18, dome_col=GOLD_WARM, pitch_proj=proj))
    for sx, sy_r, sc, flg_col, off in [
        (428, 128, 1.28, SAFFRON, 0.0),
        (318, 130, 0.84, VERMILION, 0.3),
        (538, 130, 0.84, VERMILION, 0.6),
    ]:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_r, proj), sc,
                base_col=SANDSTONE_LIGHT, mid_col=GOLD_BRIGHT if sc > 1.0 else GOLD_WARM,
                shade_col=SANDSTONE_SHADE, deep_col=BRONZE,
                flag_phase=(phase + off) % 1.0, with_flag=True, flag_col=flg_col,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )
    # Royal Palace Southern Tiered Dravida Gopuram Gateway
    parts.append(
        _gopuram_tower(
            428.0, _proj_y(366, proj), scale=0.96,
            base_col=SANDSTONE_LIGHT, mid_col=GOLD_WARM, shade_col=SANDSTONE_SHADE, deep_col=BRONZE,
            accent_col=TERRACOTTA, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )

    # 4. Meandering Sarayu River Bend + Stepped Sandstone Ghats (pitch-shifted smoothly)
    y_shift = proj["horizon_shift"] * 0.65
    ghat_curves = [
        (f"M 1185,-20 C 1075,{_fmt(185 + y_shift)} 955,{_fmt(345 + y_shift)} 772,{_fmt(444 + y_shift)} C 580,{_fmt(548 + y_shift)} 280,{_fmt(535 + y_shift)} -10,{_fmt(602 + y_shift)} L -10,745 L 1295,745 L 1295,-20 Z", SANDSTONE_LIGHT, 2.4),
        (f"M 1218,-20 C 1104,{_fmt(198 + y_shift)} 982,{_fmt(366 + y_shift)} 792,{_fmt(468 + y_shift)} C 600,{_fmt(572 + y_shift)} 300,{_fmt(562 + y_shift)} -10,{_fmt(632 + y_shift)} L -10,745 L 1295,745 L 1295,-20 Z", SANDSTONE_MID, 1.8),
        (f"M 1248,-20 C 1134,{_fmt(212 + y_shift)} 1008,{_fmt(386 + y_shift)} 814,{_fmt(490 + y_shift)} C 622,{_fmt(594 + y_shift)} 322,{_fmt(588 + y_shift)} -10,{_fmt(662 + y_shift)} L -10,745 L 1295,745 L 1295,-20 Z", SANDSTONE_SHADE, 1.8),
    ]
    for d, col, sw in ghat_curves:
        parts.append(f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{sw}"/>')

    river_path = (
        f"M 1274,-20 C 1162,{_fmt(226 + y_shift)} 1034,{_fmt(406 + y_shift)} 838,{_fmt(512 + y_shift)} "
        f"C 644,{_fmt(616 + y_shift)} 344,{_fmt(614 + y_shift)} -10,{_fmt(692 + y_shift)} L -10,745 L 1295,745 L 1295,-20 Z"
    )
    parts.append(f'<path d="{river_path}" fill="url(#{u}_river)" stroke="{INK}" stroke-width="2.4"/>')
    # Grounded shoreline drop-shadow cast by stepped ghats into the Sarayu water
    ghat_edge_shadow = (
        f"M 1274,-20 C 1162,{_fmt(226 + y_shift)} 1034,{_fmt(406 + y_shift)} 838,{_fmt(512 + y_shift)} "
        f"C 644,{_fmt(616 + y_shift)} 344,{_fmt(614 + y_shift)} -10,{_fmt(692 + y_shift)}"
    )
    parts.append(
        f'<path d="{ghat_edge_shadow}" fill="none" stroke="{SHADOW_UMBRA}" stroke-width="14.0" opacity="0.22"/>'
    )
    parts.append(f'<path d="{river_path}" fill="url(#{u}_river_glow)"/>')

    parts.append(
        f'<path d="M 945,735 C 1038,{_fmt(650 + y_shift * 0.4)} 1162,{_fmt(582 + y_shift * 0.4)} 1295,535 L 1295,745 Z" '
        f'fill="{SANDSTONE_SHADE}" stroke="{INK}" stroke-width="2.0"/>'
    )
    far_bank_grove = [
        (1158, 650, 26, False, 1), (1216, 616, 28, True, 2),
        (1248, 678, 24, False, 3), (1102, 692, 23, True, 4), (1186, 688, 22, False, 5),
    ]
    parts.append(_forest_canopy_grove(far_bank_grove, proj, project_y=False, undergrowth_op=0.36))

    sarayu_ripples = [
        (1145, 195 + y_shift, 64), (1055, 320 + y_shift, 70), (940, 445 + y_shift, 76),
        (805, 555 + y_shift, 80), (650, 622 + y_shift, 76), (485, 668 + y_shift, 72),
        (1170, 390 + y_shift, 64), (1010, 525 + y_shift, 72), (855, 628 + y_shift, 78),
        (310, 692 + y_shift, 68),
    ]
    parts.append(_water_ripples(sarayu_ripples, phase, col=PARCHMENT_JADE_LIGHT, opacity=0.62))
    sarayu_lotus_diyas = [
        (1164, 246 + y_shift, 0.95), (1094, 358 + y_shift, 1.00), (1018, 466 + y_shift, 1.05),
        (912, 548 + y_shift, 1.08), (744, 612 + y_shift, 1.05), (594, 656 + y_shift, 1.00),
        (418, 680 + y_shift, 0.96), (1134, 434 + y_shift, 0.92),
    ]
    parts.append(_river_lotus_diya_glints(u, sarayu_lotus_diyas, phase, boost=tod_prof["diya_boost"] * 1.12))
    parts.append(_wooden_boat(988, 438 + y_shift, -32, scale=1.08))
    parts.append(_wooden_boat(788, 554 + y_shift, -22, scale=1.12))
    parts.append(_wooden_boat(558, 624 + y_shift, -12, scale=1.02))

    ghat_pavilions = [
        (1082, 168 + y_shift), (972, 306 + y_shift), (838, 422 + y_shift),
        (664, 502 + y_shift), (456, 542 + y_shift), (242, 574 + y_shift), (72, 606 + y_shift),
    ]
    for gx, gy in ghat_pavilions:
        parts.append(_chhatri_pavilion(gx, gy, scale=0.98, dome_col=SAFFRON, pitch_proj=proj))
    parts.append(
        _shikhara_spire(
            896, 366 + y_shift, 0.98,
            base_col=SANDSTONE_LIGHT, mid_col=GOLD_WARM,
            shade_col=TERRACOTTA, deep_col=TERRACOTTA_DARK,
            flag_phase=(phase + 0.4) % 1.0, with_flag=True, flag_col=VERMILION,
            shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )

    # Warm-amber evening diya rows lining the stepped sandstone ghats + water reflections
    diya_spots = [
        (1152, 108), (1120, 158), (1088, 212), (1048, 266), (1006, 316),
        (962, 362), (912, 404), (860, 442), (804, 476), (746, 502),
        (686, 524), (624, 540), (558, 554), (490, 566), (420, 576),
        (348, 588), (276, 602), (204, 616), (132, 632), (62, 648),
    ]
    for idx, (dx, dy) in enumerate(diya_spots):
        parts.append(
            _diya_glint(
                u, dx, dy + y_shift, phase, idx * 0.85,
                scale=1.05, boost=tod_prof["diya_boost"] * 1.18,
                water_reflection=(idx % 2 == 0),
            )
        )

    ayodhya_grove = [
        (158, 342, 24, False, 1), (192, 380, 22, True, 2), (376, 486, 24, False, 3),
        (410, 496, 20, True, 4), (710, 146, 24, False, 5), (748, 168, 21, True, 6),
        (990, 126, 25, False, 7), (1026, 152, 21, True, 8), (104, 510, 24, False, 9),
        (146, 526, 21, True, 10),
    ]
    parts.append(_forest_canopy_grove(ayodhya_grove, proj, project_y=True, undergrowth_op=0.30))

    # 5. Warm Sunset Wash, Drifting Birds & Sunlit Ghibli Clouds
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_dusk_wash)"/>')
    parts.append(_drifting_birds(phase, 760, 280, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.25, pitch_proj=proj))

    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 3: Dwarka Sea Fortress (Dvaraka Citadel & Lotus Harbor)
# ---------------------------------------------------------------------------

def _render_dwarka_sea_fortress(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<radialGradient id="{u}_sea" cx="50%" cy="46%" r="68%">'
        f'<stop offset="0%" stop-color="{SAGE_SEA_LIGHT}"/>'
        f'<stop offset="46%" stop-color="{SAGE_SEA_MID}"/>'
        f'<stop offset="78%" stop-color="{OCEAN_MID}"/>'
        f'<stop offset="100%" stop-color="{OCEAN_DEEP}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_gold_stone" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{GOLD_SHEEN}"/>'
        f'<stop offset="50%" stop-color="{GOLD_WARM}"/>'
        f'<stop offset="100%" stop-color="{GOLD_ANTIQUE}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_sun" cx="50%" cy="18%" r="62%">'
        f'<stop offset="0%" stop-color="{tod_prof["sun_color"]}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{tod_prof["haze_color"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
    )

    parts: List[str] = []
    sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]

    # 1. Warm-Indigo & Sage Sea Swells + High-Angle Horizon Band
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_sea)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    for idx, (sw_y, amp, col) in enumerate([
        (92, 12, OCEAN_CREST), (186, 14, GOLD_SHEEN), (498, 14, OCEAN_CREST),
        (604, 16, OCEAN_CREST), (676, 12, GOLD_SHEEN),
    ]):
        shift = math.sin(phase * math.tau + idx * 1.1) * 20.0
        parts.append(
            f'<path d="M {_fmt(-40 + shift)},{_fmt(sw_y)} '
            f'Q {_fmt(320 + shift)},{_fmt(sw_y - amp)} {_fmt(640 + shift)},{_fmt(sw_y)} '
            f'T {_fmt(1320 + shift)},{_fmt(sw_y)}" '
            f'fill="none" stroke="{col}" stroke-width="2.4" stroke-dasharray="48 26" stroke-linecap="round" opacity="0.34"/>'
        )
    parts.append(
        _water_ripples(
            [
                (160, 140, 68), (1120, 145, 72), (210, 560, 74), (1070, 565, 68),
                (340, 650, 66), (940, 648, 68), (120, 440, 60), (1160, 445, 62),
            ],
            phase, col=PARCHMENT_JADE_LIGHT, opacity=0.54,
        )
    )

    # 2. Golden Causeways with Pitch-Aware Bridge Piers
    c_y0 = _proj_y(314, proj)
    c_ym = _proj_y(288, proj)
    c_ye = _proj_y(284, proj)
    pier_h = 16.0 * elev * (0.45 + 0.65 * fw)
    for px, py_raw in [(232, 326), (294, 314), (358, 306), (416, 302), (864, 302), (922, 306), (986, 314), (1048, 326)]:
        ppy = _proj_y(py_raw, proj)
        parts.append(
            f'<rect x="{px - 6}" y="{_fmt(ppy)}" width="12" height="{_fmt(pier_h)}" rx="2" '
            f'fill="{BRONZE}" stroke="{INK}" stroke-width="1.3"/>'
        )
    parts.append(
        f'<path d="M 184,{_fmt(c_y0)} Q 315,{_fmt(c_ym)} 456,{_fmt(c_ye)} L 456,{_fmt(c_ye + 26 * sy)} '
        f'Q 315,{_fmt(c_ym + 26 * sy)} 184,{_fmt(c_y0 + 26 * sy)} Z" '
        f'fill="url(#{u}_gold_stone)" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M 184,{_fmt(c_y0 + 13 * sy)} Q 315,{_fmt(c_ym + 13 * sy)} 456,{_fmt(c_ye + 13 * sy)}" '
        f'fill="none" stroke="{PARCHMENT}" stroke-width="4.2" opacity="0.72"/>'
        f'<path d="M 824,{_fmt(c_ye)} Q 965,{_fmt(c_ym)} 1096,{_fmt(c_y0)} L 1096,{_fmt(c_y0 + 26 * sy)} '
        f'Q 965,{_fmt(c_ym + 26 * sy)} 824,{_fmt(c_ye + 26 * sy)} Z" '
        f'fill="url(#{u}_gold_stone)" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M 824,{_fmt(c_ye + 13 * sy)} Q 965,{_fmt(c_ym + 13 * sy)} 1096,{_fmt(c_y0 + 13 * sy)}" '
        f'fill="none" stroke="{PARCHMENT}" stroke-width="4.2" opacity="0.72"/>'
    )
    for idx, (cx, cy_r) in enumerate([
        (258, 304), (336, 294), (408, 290), (872, 290), (944, 294), (1022, 304),
    ]):
        parts.append(_diya_glint(u, cx, _proj_y(cy_r, proj), phase, idx * 1.2, scale=0.80, boost=tod_prof["diya_boost"], water_reflection=True))

    # Flanking Bastion Islets
    for ix, iy_r in [(144, 326), (1136, 326)]:
        iy = _proj_y(iy_r, proj)
        foam_r = 68 + math.sin(phase * math.tau + ix * 0.01) * 3.5
        parts.append(
            f'<ellipse cx="{ix}" cy="{_fmt(iy + 4)}" rx="{_fmt(foam_r)}" ry="{_fmt(foam_r * 0.60 * sy)}" '
            f'fill="none" stroke="{CLOUD_CREAM}" stroke-width="3.2" stroke-dasharray="16 10" opacity="0.54"/>'
            f'<ellipse cx="{ix}" cy="{_fmt(iy + 8 * elev)}" rx="56" ry="{_fmt(34 * sy)}" fill="{BRONZE_DEEP}" stroke="{INK}" stroke-width="2.0"/>'
            f'<ellipse cx="{ix}" cy="{_fmt(iy)}" rx="56" ry="{_fmt(34 * sy)}" fill="{SANDSTONE_MID}" stroke="{INK}" stroke-width="2.4"/>'
            f'<ellipse cx="{ix}" cy="{_fmt(iy - 2)}" rx="42" ry="{_fmt(24 * sy)}" fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.8"/>'
        )
        parts.append(_chhatri_pavilion(ix, iy - 6, scale=1.10, dome_col=GOLD_BRIGHT, pitch_proj=proj))

    # 3. Lotus-Shaped Harbor Docks (Pitch-Projected)
    hx = 640.0
    hy = _proj_y(524.0, proj)
    foam_h = math.sin(phase * math.tau) * 4.5
    parts.append(
        f'<ellipse cx="{hx}" cy="{_fmt(hy)}" rx="{_fmt(218 + foam_h)}" ry="{_fmt((128 + foam_h * 0.6) * sy)}" '
        f'fill="none" stroke="{CLOUD_CREAM}" stroke-width="4.0" stroke-dasharray="22 14" opacity="0.52"/>'
        f'<ellipse cx="{hx}" cy="{_fmt(hy)}" rx="172" ry="{_fmt(98 * sy)}" fill="{SAGE_SEA_DEEP}" stroke="{INK}" stroke-width="2.2"/>'
    )
    bridge_top = _proj_y(376, proj)
    bridge_bot = _proj_y(442, proj)
    parts.append(
        f'<rect x="616" y="{_fmt(bridge_top)}" width="48" height="{_fmt(max(20.0, bridge_bot - bridge_top))}" '
        f'fill="url(#{u}_gold_stone)" stroke="{INK}" stroke-width="2.2"/>'
        f'<rect x="626" y="{_fmt(bridge_top + 2)}" width="28" height="{_fmt(max(16.0, bridge_bot - bridge_top - 4))}" '
        f'fill="{PARCHMENT}" opacity="0.76"/>'
    )
    parts.append(
        _gopuram_tower(
            640.0, _proj_y(378, proj), scale=0.88,
            base_col=GOLD_WARM, mid_col=GOLD_BRIGHT, shade_col=GOLD_ANTIQUE, deep_col=GOLD_DEEP,
            accent_col=TERRACOTTA, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    for ang_deg in [-145, -180, 145, -35, 0, 35]:
        ang = math.radians(ang_deg)
        px = hx + math.cos(ang) * 150.0
        py = hy + math.sin(ang) * 84.0 * sy
        parts.append(
            f'<g transform="translate({_fmt(px)},{_fmt(py)}) rotate({_fmt(ang_deg + 90)})">'
            f'<path d="M -28,18 Q -34,-18 0,-36 Q 34,-18 28,18 Q 0,8 -28,18 Z" '
            f'fill="url(#{u}_gold_stone)" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M -15,12 Q -17,-9 0,-22 Q 17,-9 15,12 Z" fill="{SANDSTONE_LIGHT}" opacity="0.74"/>'
            f'</g>'
        )
    for lx, ly_r in [(572, 608), (708, 608)]:
        ly = _proj_y(ly_r, proj)
        parts.append(_chhatri_pavilion(lx, ly, scale=0.96, dome_col=SAFFRON, pitch_proj=proj))
        parts.append(_diya_glint(u, lx, ly - 16, phase, lx * 0.05, scale=1.18, boost=tod_prof["diya_boost"] * 1.2, water_reflection=True))

    boat_drift = math.sin(phase * math.tau) * 6.5
    parts.append(_wooden_boat(640 + boat_drift * 0.4, hy + 52 * sy - boat_drift * 0.4, -88, scale=1.14, with_sail=True))
    parts.append(_wooden_boat(574, hy - 6 * sy + boat_drift * 0.3, -25, scale=0.98, with_sail=True))
    parts.append(_wooden_boat(706, hy - 2 * sy - boat_drift * 0.3, 152, scale=0.98, with_sail=True))

    # 4. Central Fortified Island-City Citadel + Mandala Courtyard & Colonnaded Temple Hall
    cit_y = _proj_y(268.0, proj)
    cit_wall = 15.0 * elev * (0.38 + 0.72 * fw)
    parts.append(
        f'<ellipse cx="640" cy="{_fmt(cit_y)}" rx="{_fmt(234 + foam_h)}" ry="{_fmt((144 + foam_h * 0.6) * sy)}" '
        f'fill="none" stroke="{CLOUD_CREAM}" stroke-width="3.8" stroke-dasharray="24 14" opacity="0.56"/>'
        f'<ellipse cx="640" cy="{_fmt(cit_y + cit_wall)}" rx="210" ry="{_fmt(126 * sy)}" '
        f'fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.6"/>'
        f'<ellipse cx="640" cy="{_fmt(cit_y)}" rx="210" ry="{_fmt(126 * sy)}" '
        f'fill="url(#{u}_gold_stone)" stroke="{INK}" stroke-width="3.0"/>'
    )
    parts.append(_mandala_courtyard_grid(640, 266, 182, 108, proj, fill_col=SANDSTONE_LIGHT))
    dwarka_trees = [(502, 250, 19, True, 1), (524, 296, 18, False, 2), (778, 250, 19, True, 3), (756, 296, 18, False, 4)]
    parts.append(_forest_canopy_grove(dwarka_trees, proj, project_y=True, undergrowth_op=0.28))

    parts.append(
        _mandapa_hall(
            546, 204, 188, 120,
            wall_h=18.0, roof_col=CREAM, wall_col=SANDSTONE_LIGHT, shade_col=SANDSTONE_SHADE,
            inner_col=SANDSTONE_MID, colonnade=True, stepped_roof=True,
            flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    for bx, by_r in [(456, 266), (824, 266), (528, 168), (752, 168), (536, 364), (744, 364)]:
        parts.append(_chhatri_pavilion(bx, _proj_y(by_r, proj), scale=0.96, dome_col=GOLD_WARM, pitch_proj=proj))

    spires = [
        (578, 254, 0.92, False), (702, 254, 0.92, False),
        (640, 208, 0.98, True), (640, 272, 1.58, True),
    ]
    for sx, sy_r, sc, flg in spires:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_r, proj), sc,
                base_col=SANDSTONE_LIGHT, mid_col=GOLD_BRIGHT,
                shade_col=GOLD_ANTIQUE, deep_col=BRONZE,
                flag_phase=(phase + sx * 0.002) % 1.0,
                with_flag=flg, flag_col=SAFFRON if sc > 1.2 else VERMILION,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_sun)"/>')
    parts.append(_drifting_birds(phase, 410, 140, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.50, pitch_proj=proj))

    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 4: Kashi Aarti Riverfront (Crescent Ganga Ghats & Evening Aarti)
# ---------------------------------------------------------------------------

def _render_kashi_aarti_riverfront(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<linearGradient id="{u}_ganga" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{DUSK_WATER_DEEP}"/>'
        f'<stop offset="52%" stop-color="{DUSK_WATER_MID}"/>'
        f'<stop offset="100%" stop-color="{OCEAN_DEEP}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_aarti_glow" cx="48%" cy="54%" r="56%">'
        f'<stop offset="0%" stop-color="{AMBER_GLOW}" stop-opacity="0.46"/>'
        f'<stop offset="50%" stop-color="{AMBER_DEEP}" stop-opacity="0.20"/>'
        f'<stop offset="100%" stop-color="{DUSK_WATER_DEEP}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_city_base" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_SHADE}"/>'
        f'<stop offset="55%" stop-color="{TERRACOTTA}"/>'
        f'<stop offset="100%" stop-color="{SANDSTONE_DEEP}"/>'
        f'</linearGradient>'
    )

    parts: List[str] = []
    y_shift = proj["horizon_shift"] * 0.55

    # 1. Crescent Ganga Riverfront Water + High-Angle Horizon Band
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_ganga)"/>')
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_aarti_glow)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    ganga_ripples = [
        (1040, 120, 76), (960, 230, 84), (890, 355, 88), (1120, 310, 72),
        (815, 480, 86), (1055, 495, 80), (745, 610, 88), (985, 635, 84),
        (1170, 610, 70), (585, 675, 76),
    ]
    parts.append(_water_ripples(ganga_ripples, phase, col=HAZE_AMBER, opacity=0.46))
    kashi_lotus_spots = [
        (986, 174, 0.92), (918, 302, 0.98), (832, 434, 1.02),
        (736, 562, 1.05), (618, 656, 1.00), (1088, 412, 0.94),
    ]
    parts.append(_river_lotus_diya_glints(u, kashi_lotus_spots, phase, boost=tod_prof["diya_boost"] * 1.15))

    # 2. Dense Ancient Kashi City Terrace
    city_backdrop = (
        f"M -10,-20 L 895,-20 C 798,{_fmt(175 + y_shift)} 678,{_fmt(348 + y_shift)} 486,{_fmt(482 + y_shift)} "
        f"C 336,{_fmt(586 + y_shift)} 168,{_fmt(645 + y_shift)} -10,{_fmt(685 + y_shift)} Z"
    )
    parts.append(f'<path d="{city_backdrop}" fill="url(#{u}_city_base)" stroke="{INK}" stroke-width="2.6"/>')

    # 3. Stepped Crescent Ghats
    ghat_steps = [
        (f"M 895,-20 C 798,{_fmt(175 + y_shift)} 678,{_fmt(348 + y_shift)} 486,{_fmt(482 + y_shift)} C 336,{_fmt(586 + y_shift)} 168,{_fmt(645 + y_shift)} -10,{_fmt(685 + y_shift)} L -10,745 L 145,745 C 318,{_fmt(658 + y_shift)} 468,{_fmt(582 + y_shift)} 595,{_fmt(482 + y_shift)} C 748,{_fmt(362 + y_shift)} 862,{_fmt(188 + y_shift)} 948,-20 Z", SANDSTONE_LIGHT, 2.2),
        (f"M 920,-20 C 822,{_fmt(182 + y_shift)} 700,{_fmt(356 + y_shift)} 510,{_fmt(492 + y_shift)} C 360,{_fmt(598 + y_shift)} 194,{_fmt(658 + y_shift)} 20,745 L 145,745 C 318,{_fmt(658 + y_shift)} 468,{_fmt(582 + y_shift)} 595,{_fmt(482 + y_shift)} C 748,{_fmt(362 + y_shift)} 862,{_fmt(188 + y_shift)} 948,-20 Z", SANDSTONE_MID, 1.6),
        (f"M 944,-20 C 846,{_fmt(188 + y_shift)} 724,{_fmt(366 + y_shift)} 536,{_fmt(504 + y_shift)} C 386,{_fmt(612 + y_shift)} 224,{_fmt(670 + y_shift)} 62,745 L 145,745 C 318,{_fmt(658 + y_shift)} 468,{_fmt(582 + y_shift)} 595,{_fmt(482 + y_shift)} C 748,{_fmt(362 + y_shift)} 862,{_fmt(188 + y_shift)} 948,-20 Z", SANDSTONE_SHADE, 1.6),
    ]
    for d, col, sw in ghat_steps:
        parts.append(f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{sw}"/>')

    # 4. Pitch-Aware 2.5D Haveli & Temple Courtyard Rooftops (colonnaded at 40°, stepped at 60°)
    rooftops = [
        (36, 48, 134, 82, SANDSTONE_MID), (186, 42, 126, 74, TERRACOTTA),
        (328, 46, 118, 72, SANDSTONE_LIGHT), (464, 38, 132, 70, SANDSTONE_MID),
        (612, 32, 122, 66, TERRACOTTA), (38, 152, 122, 80, TERRACOTTA),
        (178, 144, 136, 82, SANDSTONE_LIGHT), (332, 140, 128, 78, SANDSTONE_MID),
        (482, 132, 122, 74, TERRACOTTA), (44, 258, 126, 80, SANDSTONE_MID),
        (192, 248, 124, 78, TERRACOTTA), (336, 244, 118, 72, SANDSTONE_LIGHT),
        (46, 366, 118, 78, SANDSTONE_LIGHT), (184, 358, 114, 72, SANDSTONE_MID),
        (48, 472, 110, 70, TERRACOTTA),
    ]
    for rx, ry, rw_b, rh_b, rc in rooftops:
        parts.append(
            _mandapa_hall(
                rx, ry, rw_b, rh_b,
                wall_h=16.0, roof_col=rc, wall_col=SANDSTONE_SHADE, shade_col=SANDSTONE_DEEP,
                inner_col=SANDSTONE_LIGHT, colonnade=True, stepped_roof=True,
                flagstone_grid=(rw_b >= 120), shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    kashi_spires = [
        (112, 118, 0.86, SANDSTONE_LIGHT, SANDSTONE_MID, TERRACOTTA, False),
        (264, 108, 0.94, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, False),
        (418, 114, 0.90, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, True),
        (566, 98, 0.86, TERRACOTTA, SANDSTONE_MID, TERRACOTTA_DARK, False),
        (718, 88, 0.84, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, True),
        (134, 248, 0.92, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, False),
        (292, 232, 1.44, GOLD_WARM, GOLD_BRIGHT, GOLD_ANTIQUE, True),
        (448, 236, 1.02, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, True),
        (596, 206, 0.92, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, False),
        (168, 384, 0.96, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, True),
        (322, 366, 1.04, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, True),
        (466, 344, 0.92, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, False),
        (146, 512, 0.88, SANDSTONE_LIGHT, SANDSTONE_MID, TERRACOTTA, False),
        (296, 488, 0.94, TERRACOTTA, GOLD_WARM, TERRACOTTA_DARK, True),
    ]
    for sx, sy_r, sc, bc, mc, shc, flg in kashi_spires:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_r, proj), sc,
                base_col=bc, mid_col=mc, shade_col=shc, deep_col=BRONZE_DEEP,
                flag_phase=(phase + sx * 0.0025) % 1.0,
                with_flag=flg, flag_col=SAFFRON if sc > 1.2 else VERMILION,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    # 5. Ghat Ritual Parasols & Blazing Ganga Aarti Stands
    aarti_platforms = [
        (848, 128), (762, 248), (664, 364), (546, 468), (408, 558), (258, 632),
    ]
    for idx, (ax, ay_r) in enumerate(aarti_platforms):
        ay = ay_r + y_shift
        parts.append(
            f'<circle cx="{_fmt(ax - 24)}" cy="{_fmt(ay - 16)}" r="15" '
            f'fill="{PARCHMENT}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{_fmt(ax - 24)}" cy="{_fmt(ay - 16)}" r="5" fill="{VERMILION}" opacity="0.78"/>'
        )
        flicker = 0.88 + 0.12 * math.sin(phase * math.tau * 2.0 + idx * 1.4)
        parts.append(
            f'<circle cx="{_fmt(ax)}" cy="{_fmt(ay)}" r="{_fmt(56 * flicker)}" '
            f'fill="url(#{u}_aarti_halo)" opacity="{_fmt(min(1.0, 0.86 * tod_prof["diya_boost"]))}"/>'
        )
        parts.append(
            _diya_glint(
                u, ax, ay, phase, idx * 1.3,
                scale=1.75, boost=tod_prof["diya_boost"] * 1.22, water_reflection=True,
            )
        )

    for bx, by_r, ang in [(878, 224, -52), (788, 344, -44), (674, 462, -34), (534, 566, -24), (378, 650, -16)]:
        parts.append(_wooden_boat(bx, by_r + y_shift, ang, scale=1.08))

    # 6. Drifting Diya Lamps on the Ganga Current
    for i in range(28):
        t = (i / 28.0 + phase * 0.25) % 1.0
        dx = 1030.0 - 440.0 * t + math.sin(t * math.pi * 2.0 + i) * 38.0 + (i % 3 - 1) * 44.0
        dy = 35.0 + 655.0 * t + math.cos(t * math.pi + i) * 14.0
        if dx < 260.0:
            dx += 340.0
        parts.append(
            _diya_glint(
                u, dx, dy, phase, i * 0.9,
                scale=0.76 + 0.22 * (i % 3 == 0),
                boost=tod_prof["diya_boost"] * 1.18,
                water_reflection=True,
            )
        )

    # 7. Warm Dusk Incense Haze
    incense_centers = [
        (310, 565, 130, 62), (465, 470, 145, 68), (610, 365, 150, 72),
        (735, 255, 140, 66), (845, 145, 128, 60),
    ]
    for idx, (ix, iy, rx, ry) in enumerate(incense_centers):
        drift_x = math.sin(phase * math.tau + idx * 0.9) * 16.0
        drift_y = math.cos(phase * math.tau + idx * 0.7) * 8.0
        parts.append(
            f'<ellipse cx="{_fmt(ix + drift_x)}" cy="{_fmt(iy + drift_y)}" '
            f'rx="{rx}" ry="{ry}" '
            f'transform="rotate(-32 {_fmt(ix + drift_x)} {_fmt(iy + drift_y)})" '
            f'fill="url(#{u}_incense_puff)"/>'
        )

    parts.append(_drifting_birds(phase, 920, 270, count=5, col=INK_PLUM))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.75, pitch_proj=proj))

    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 5: Mount Kailash Sacred Peak & Manasarovar Shrine Courtyard
# ---------------------------------------------------------------------------

def _render_kailash_sacred_peak(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<linearGradient id="{u}_kailash_bg" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{STONE_WARM}"/>'
        f'<stop offset="52%" stop-color="{STONE_SLATE}"/>'
        f'<stop offset="100%" stop-color="{STONE_SHADOW}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_snow_crest" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="55%" stop-color="{STONE_IVORY}"/>'
        f'<stop offset="100%" stop-color="{CLOUD_SHADE}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_lake" cx="50%" cy="50%" r="60%">'
        f'<stop offset="0%" stop-color="{SAGE_SEA_LIGHT}"/>'
        f'<stop offset="58%" stop-color="{OCEAN_MID}"/>'
        f'<stop offset="100%" stop-color="{OCEAN_DEEP}"/>'
        f'</radialGradient>'
    )
    parts: List[str] = []
    sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]

    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_kailash_bg)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # Manasarovar Sacred Alpine Lake (lower-right basin, warm-indigo/sage — ZERO cold cyan)
    lake_cy = _proj_y(540.0, proj)
    parts.append(
        f'<ellipse cx="940" cy="{_fmt(lake_cy)}" rx="360" ry="{_fmt(185 * sy)}" '
        f'fill="url(#{u}_lake)" stroke="{INK}" stroke-width="2.6"/>'
    )
    parts.append(
        _water_ripples(
            [(810, lake_cy - 30, 68), (940, lake_cy + 15, 76), (1080, lake_cy - 20, 66), (880, lake_cy + 70, 72)],
            phase, col=CLOUD_CREAM, opacity=0.48,
        )
    )

    # Terraced Sacred Mount Kailash Pyramid Peak (upper-left to center)
    peak_y = _proj_y(255.0, proj)
    peak_h = 155.0 * elev * (0.62 + 0.48 * fw)
    parts.append(
        f'<polygon points="120,{_fmt(peak_y + 120 * sy)} 440,{_fmt(peak_y - peak_h)} 780,{_fmt(peak_y + 125 * sy)} 440,{_fmt(peak_y + 210 * sy)}" '
        f'fill="{STONE_SLATE}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<polygon points="160,{_fmt(peak_y + 90 * sy)} 440,{_fmt(peak_y - peak_h)} 440,{_fmt(peak_y + 180 * sy)}" '
        f'fill="url(#{u}_snow_crest)" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<polygon points="440,{_fmt(peak_y - peak_h)} 740,{_fmt(peak_y + 92 * sy)} 440,{_fmt(peak_y + 180 * sy)}" '
        f'fill="{CLOUD_SHADE}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    # Horizontal sacred mountain strata bands
    for frac in (0.35, 0.58, 0.78):
        by = peak_y - peak_h * (1.0 - frac)
        bw = 260.0 * frac
        parts.append(
            f'<path d="M {_fmt(440 - bw)},{_fmt(by)} Q 440,{_fmt(by + 16 * sy)} {_fmt(440 + bw)},{_fmt(by)}" '
            f'fill="none" stroke="{INK_SOFT}" stroke-width="2.0" opacity="0.58"/>'
        )

    # Stepped Stone Shiva Temple Courtyard & Mandala Flagstone Terrace at Kailash foothills
    parts.append(_mandala_courtyard_grid(520, 468, 195, 112, proj, fill_col=STONE_IVORY))
    parts.append(
        _mandapa_hall(
            364, 418, 126, 62,
            wall_h=18.0, roof_col=STONE_WARM, wall_col=STONE_IVORY, shade_col=STONE_SLATE,
            inner_col=CREAM, colonnade=True, stepped_roof=True,
            flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    parts.append(
        _shikhara_spire(
            520, _proj_y(454, proj), 1.38,
            base_col=STONE_IVORY, mid_col=GOLD_BRIGHT,
            shade_col=STONE_WARM, deep_col=STONE_SLATE,
            flag_phase=phase, with_flag=True, flag_col=SAFFRON,
            shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    parts.append(_lotus_pond(640, 488, 42, 26, phase, proj, seed=7))
    parts.append(_diya_step_row(u, 456, _proj_y(542, proj), 584, _proj_y(542, proj), 7, phase, scale=0.80, boost=tod_prof["diya_boost"] * 1.15))
    kailash_foothill_grove = [
        (210, 470, 24, False, 1), (252, 504, 22, False, 2),
        (178, 526, 25, False, 3), (288, 542, 20, True, 4),
    ]
    parts.append(_forest_canopy_grove(kailash_foothill_grove, proj, project_y=True, undergrowth_op=0.34))
    manasarovar_glints = [
        (838, lake_cy - 12, 0.95), (962, lake_cy + 26, 1.02),
        (1068, lake_cy - 18, 0.94), (910, lake_cy + 68, 0.98),
    ]
    parts.append(_river_lotus_diya_glints(u, manasarovar_glints, phase, boost=tod_prof["diya_boost"]))

    parts.append(_drifting_birds(phase, 740, 175, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.15, pitch_proj=proj))
    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 6: Indraprastha Maya-Sabha Palace Complex
# ---------------------------------------------------------------------------

def _render_indraprastha_maya_palace(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<linearGradient id="{u}_earth" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{EARTH_WARM}"/>'
        f'<stop offset="100%" stop-color="{SANDSTONE_SHADE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_yamuna" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SLATE_JADE_DEEP}"/>'
        f'<stop offset="48%" stop-color="{SLATE_JADE_MID}"/>'
        f'<stop offset="82%" stop-color="{PARCHMENT_JADE_DEEP}"/>'
        f'<stop offset="100%" stop-color="{SLATE_JADE_LIGHT}"/>'
        f'</linearGradient>'
    )
    parts: List[str] = []
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_earth)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # Stepped Sandstone Yamuna Ghats + Meandering Warm Slate-Jade Yamuna River
    parts.append(
        f'<path d="M 1018,-20 C 978,220 1076,460 950,745 L 1295,745 L 1295,-20 Z" '
        f'fill="{SANDSTONE_LIGHT}" stroke="{INK}" stroke-width="2.0"/>'
        f'<path d="M 1040,-20 C 1000,220 1098,460 974,745 L 1295,745 L 1295,-20 Z" '
        f'fill="{SANDSTONE_MID}" stroke="{INK}" stroke-width="1.6"/>'
        f'<path d="M 1060,-20 C 1020,220 1120,460 995,745 L 1295,745 L 1295,-20 Z" '
        f'fill="url(#{u}_yamuna)" stroke="{INK}" stroke-width="2.4"/>'
        f'<path d="M 1060,-20 C 1020,220 1120,460 995,745" '
        f'fill="none" stroke="{SHADOW_UMBRA}" stroke-width="13.0" opacity="0.24"/>'
    )
    parts.append(
        _water_ripples(
            [(1136, 130, 74), (1162, 265, 78), (1176, 400, 76), (1134, 535, 80), (1092, 650, 74)],
            phase, col=PARCHMENT_JADE_LIGHT, opacity=0.62,
        )
    )
    yamuna_glints = [
        (1118, 185, 0.96), (1148, 325, 1.02), (1142, 468, 1.05),
        (1082, 595, 1.00), (1186, 520, 0.92),
    ]
    parts.append(_river_lotus_diya_glints(u, yamuna_glints, phase, boost=tod_prof["diya_boost"] * 1.14))
    parts.append(_wooden_boat(1148, 224 + math.sin(phase * math.tau) * 5.0, -76, scale=1.08))
    parts.append(_wooden_boat(1112, 492 - math.sin(phase * math.tau) * 5.0, -68, scale=1.12, with_sail=True))

    # Vanishing-point sandstone flagstone courtyard expanse
    parts.append(_perspective_flagstone_paving(60, 50, 990, 670, proj, cols=13, rows=9, opacity=0.25, tile_tone_op=0.16))

    # Flanking royal palace outer garden pavilions & terracotta guest halls (fills sparse corners with 3D architecture)
    outer_halls = [
        (116, 78, 134, 54, TERRACOTTA),
        (786, 78, 134, 54, TERRACOTTA),
        (116, 578, 134, 54, SANDSTONE_MID),
        (764, 578, 134, 54, SANDSTONE_MID),
    ]
    for ox, oy, ow, oh, oc in outer_halls:
        parts.append(
            _mandapa_hall(
                ox, oy, ow, oh,
                wall_h=17.0, roof_col=oc, wall_col=SANDSTONE_LIGHT, shade_col=SANDSTONE_SHADE,
                inner_col=CREAM, colonnade=True, stepped_roof=True,
                flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    # Grand Geometric Mandala Courtyard & Raised Stepped Terrace
    parts.append(_mandala_courtyard_grid(540, 380, 365, 224, proj, fill_col=CREAM))
    # Maya-Sabha twin reflective lotus pools
    parts.append(_lotus_pond(360, 380, 62, 40, phase, proj, seed=3))
    parts.append(_lotus_pond(720, 380, 62, 40, phase, proj, seed=8))

    # 4 Cardinal Colonnaded Mandapa Palace Wings
    for wx, wy, ww, wh, rc in [
        (445, 200, 190, 54, SANDSTONE_LIGHT),
        (445, 494, 190, 54, SANDSTONE_LIGHT),
        (210, 336, 94, 88, TERRACOTTA),
        (776, 336, 94, 88, TERRACOTTA),
    ]:
        parts.append(
            _mandapa_hall(
                wx, wy, ww, wh,
                wall_h=22.0, roof_col=rc, wall_col=SANDSTONE_MID, shade_col=SANDSTONE_SHADE,
                inner_col=GOLD_SHEEN, colonnade=True, stepped_roof=True,
                flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    # Southern Dravida Gopuram Gateway + Flanking Courtyard Spires + Corner Chhatris
    parts.append(
        _gopuram_tower(
            540.0, _proj_y(598, proj), scale=0.96,
            base_col=SANDSTONE_LIGHT, mid_col=GOLD_WARM, shade_col=SANDSTONE_SHADE, deep_col=BRONZE,
            accent_col=TERRACOTTA, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    for cx_p, cy_p in [(415, 290), (665, 290), (415, 470), (665, 470), (1026, 250), (1048, 460)]:
        parts.append(_chhatri_pavilion(cx_p, _proj_y(cy_p, proj), scale=1.12, dome_col=GOLD_BRIGHT, pitch_proj=proj))
    for sx, sy_r, sc, bc, mc, shc, flg_c, off in [
        (456, 326, 0.90, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, VERMILION, 0.25),
        (624, 326, 0.90, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, VERMILION, 0.55),
        (540, 378, 1.62, GOLD_WARM, GOLD_BRIGHT, GOLD_ANTIQUE, SAFFRON, 0.0),
    ]:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_r, proj), sc,
                base_col=bc, mid_col=mc, shade_col=shc, deep_col=BRONZE,
                flag_phase=(phase + off) % 1.0, with_flag=True, flag_col=flg_c,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )
    parts.append(_diya_step_row(u, 456, _proj_y(462, proj), 624, _proj_y(462, proj), 8, phase, scale=0.76, boost=tod_prof["diya_boost"] * 1.15))

    # Lush Layered Banyan & Sal Forest Canopy Groves framing Indraprastha & the Yamuna bank
    indraprastha_groves = [
        (110, 198, 28, True, 1), (154, 224, 25, False, 2), (96, 252, 24, True, 3),
        (134, 274, 21, False, 4), (104, 484, 28, True, 5), (148, 514, 25, False, 6),
        (92, 540, 23, True, 7), (936, 170, 26, True, 8), (968, 204, 23, False, 9),
        (920, 214, 21, True, 10), (932, 516, 26, False, 11), (958, 554, 23, True, 12),
    ]
    parts.append(_forest_canopy_grove(indraprastha_groves, proj, project_y=True, undergrowth_op=0.34))

    parts.append(_drifting_birds(phase, 760, 155, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.40, pitch_proj=proj))
    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 7: Kurukshetra Sacred Plain & Brahma Sarovar Tank
# ---------------------------------------------------------------------------

def _render_kurukshetra_sacred_plain(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    defs = (
        f'<linearGradient id="{u}_plain" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{GOLD_SHEEN}"/>'
        f'<stop offset="48%" stop-color="{EARTH_WARM}"/>'
        f'<stop offset="100%" stop-color="{SANDSTONE_SHADE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_sarovar" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{RIVER_DEEP}"/>'
        f'<stop offset="50%" stop-color="{RIVER_MID}"/>'
        f'<stop offset="100%" stop-color="{SAGE_SEA_MID}"/>'
        f'</linearGradient>'
    )
    parts: List[str] = []
    sy = proj["ground_y_scale"]

    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_plain)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # Brahma Sarovar Stepped Temple Tank (concentric rectangular ghat terraces)
    cy_t = _proj_y(385.0, proj)
    for pad_x, pad_y, col in [
        (360, 198, SANDSTONE_LIGHT),
        (332, 178, SANDSTONE_MID),
        (306, 160, SANDSTONE_SHADE),
    ]:
        py_h = pad_y * sy
        parts.append(
            f'<rect x="{_fmt(640 - pad_x)}" y="{_fmt(cy_t - py_h)}" '
            f'width="{_fmt(pad_x * 2)}" height="{_fmt(py_h * 2)}" rx="8" '
            f'fill="{col}" stroke="{INK}" stroke-width="2.0"/>'
        )
    # Sacred water basin
    wx_h, wy_h = 280.0, 140.0 * sy
    parts.append(
        f'<rect x="{_fmt(640 - wx_h)}" y="{_fmt(cy_t - wy_h)}" '
        f'width="{_fmt(wx_h * 2)}" height="{_fmt(wy_h * 2)}" rx="6" '
        f'fill="url(#{u}_sarovar)" stroke="{INK}" stroke-width="2.2"/>'
    )
    parts.append(
        _water_ripples(
            [(460, cy_t - 40 * sy, 68), (820, cy_t - 35 * sy, 70), (480, cy_t + 55 * sy, 72), (800, cy_t + 52 * sy, 68)],
            phase, col=GOLD_SHEEN, opacity=0.46,
        )
    )

    # Causeway bridge + central island shrine
    parts.append(
        f'<rect x="622" y="{_fmt(cy_t - wy_h - 14)}" width="36" height="{_fmt(wy_h * 2 + 28)}" '
        f'fill="{SANDSTONE_LIGHT}" stroke="{INK}" stroke-width="1.8"/>'
    )
    parts.append(_mandala_courtyard_grid(640, 385, 92, 58, proj, fill_col=GOLD_BRIGHT))
    parts.append(
        _shikhara_spire(
            640, _proj_y(385, proj), 1.48,
            base_col=GOLD_WARM, mid_col=GOLD_BRIGHT,
            shade_col=GOLD_ANTIQUE, deep_col=BRONZE,
            flag_phase=phase, with_flag=True, flag_col=SAFFRON,
            shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )

    # Surrounding colonnaded dharmashala mandapas & corner chhatris
    for mx, my, mw, mh in [(112, 160, 134, 62), (1034, 160, 134, 62), (112, 510, 134, 62), (1034, 510, 134, 62)]:
        parts.append(
            _mandapa_hall(
                mx, my, mw, mh,
                wall_h=18.0, roof_col=TERRACOTTA, wall_col=SANDSTONE_LIGHT, shade_col=SANDSTONE_SHADE,
                inner_col=CREAM, colonnade=True, stepped_roof=True,
                flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )
    for cx_p, cy_p in [(284, 192), (996, 192), (284, 578), (996, 578)]:
        parts.append(_chhatri_pavilion(cx_p, _proj_y(cy_p, proj), scale=1.12, dome_col=SAFFRON, pitch_proj=proj))

    # Flickering diya rows along North & South sarovar ghat steps + floating lotus/diya glints
    parts.append(_diya_step_row(u, 360, cy_t - wy_h - 6, 920, cy_t - wy_h - 6, 11, phase, scale=0.78, boost=tod_prof["diya_boost"] * 1.15, water_reflection=True))
    parts.append(_diya_step_row(u, 360, cy_t + wy_h + 6, 920, cy_t + wy_h + 6, 11, phase, scale=0.78, boost=tod_prof["diya_boost"] * 1.15, seed_base=14.0))
    sarovar_glints = [
        (445, cy_t - 26 * sy, 0.96), (512, cy_t + 36 * sy, 1.02),
        (768, cy_t - 32 * sy, 0.98), (835, cy_t + 40 * sy, 1.00),
    ]
    parts.append(_river_lotus_diya_glints(u, sarovar_glints, phase, boost=tod_prof["diya_boost"] * 1.12))
    kuru_groves = [
        (134, 336, 25, False, 1), (168, 374, 24, True, 2), (128, 412, 22, False, 3),
        (1144, 338, 25, True, 4), (1112, 376, 24, False, 5), (1152, 416, 22, True, 6),
    ]
    parts.append(_forest_canopy_grove(kuru_groves, proj, project_y=True, undergrowth_op=0.32))

    parts.append(_drifting_birds(phase, 840, 145, count=5, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.62, pitch_proj=proj))
    return defs, "\n".join(parts)



# ---------------------------------------------------------------------------
# v75 Living Courtyard Processions (40° & 60° Pitch-Matched Devotees & Elephants)
# ---------------------------------------------------------------------------

def _resolve_aerial_flyover(flyover: Any) -> Optional[str]:
    if flyover is None or flyover is False:
        return None
    if flyover is True:
        return "pushpaka_vimana"
    if isinstance(flyover, str):
        key = flyover.strip().lower().replace("-", "_").replace(" ", "_")
        if not key or key in ("none", "off", "false", "0"):
            return None
        if key in ("pushpaka_vimana", "pushpaka", "vimana", "chariot"):
            return "pushpaka_vimana"
        if key in ("garuda", "eagle", "vahana_garuda"):
            return "garuda"
    return None


def _foreshortened_devotee(
    x: float,
    y: float,
    heading_rad: float,
    phase: float,
    seed: float,
    pitch_proj: Dict[str, float],
    *,
    robe_col: str = SAFFRON,
    accent_col: str = GOLD_SHEEN,
    scale: float = 1.0,
    carrying_lamp: bool = False,
) -> str:
    """Pitch-aware foreshortened marching devotee with contact shadow (40° <-> 60°)."""
    s = _clamp(_safe_float(scale, 1.0), 0.35, 2.5)
    fw = pitch_proj["facade_weight"]
    rw = pitch_proj["roof_plan_weight"]
    g_sy = pitch_proj["ground_y_scale"]
    sdx = pitch_proj["shadow_dx"] * 0.22 * s
    sdy = pitch_proj["shadow_dy"] * 0.22 * s

    step_bob = abs(math.sin(phase * math.tau * 3.0 + seed * 2.1)) * 1.6 * s
    stride = math.sin(phase * math.tau * 3.0 + seed * 2.1) * 1.4 * s
    hx = math.cos(heading_rad)
    hy = math.sin(heading_rad) * g_sy

    body_h = (6.8 * fw + 2.5 * rw) * s
    sh_rx = 4.2 * s
    sh_ry = (2.6 + 0.9 * rw) * s * g_sy
    head_y = y - body_h - step_bob

    parts: List[str] = [
        # Pitch-matched ground contact shadow
        f'<ellipse cx="{_fmt(x + sdx)}" cy="{_fmt(y + sdy + 1.4 * s)}" '
        f'rx="{_fmt(4.6 * s)}" ry="{_fmt(2.6 * s * g_sy)}" fill="{UMBER}" opacity="0.28"/>',
    ]
    # Animated foreshortened legs/dhoti hem (more visible at 40°)
    if fw > 0.15:
        parts.append(
            f'<line x1="{_fmt(x - hx * stride - 1.2 * s)}" y1="{_fmt(y - 1.0 * s)}" '
            f'x2="{_fmt(x - hx * stride - 1.2 * s)}" y2="{_fmt(y + 1.8 * s)}" '
            f'stroke="{INK_SOFT}" stroke-width="{_fmt(1.3 * s)}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(x + hx * stride + 1.2 * s)}" y1="{_fmt(y - 1.0 * s)}" '
            f'x2="{_fmt(x + hx * stride + 1.2 * s)}" y2="{_fmt(y + 1.8 * s)}" '
            f'stroke="{INK_SOFT}" stroke-width="{_fmt(1.3 * s)}" stroke-linecap="round"/>'
        )
    # Robed torso/shoulders foreshortened cleanly across 40°..60°
    parts.append(
        f'<path d="M {_fmt(x - sh_rx)},{_fmt(y - step_bob)} '
        f'Q {_fmt(x)},{_fmt(y + 2.2 * s - step_bob)} {_fmt(x + sh_rx)},{_fmt(y - step_bob)} '
        f'L {_fmt(x + sh_rx * 0.85)},{_fmt(head_y + 1.8 * s)} '
        f'Q {_fmt(x)},{_fmt(head_y - 0.6 * s)} {_fmt(x - sh_rx * 0.85)},{_fmt(head_y + 1.8 * s)} Z" '
        f'fill="{robe_col}" stroke="{INK}" stroke-width="{_fmt(0.95 * s)}" stroke-linejoin="round"/>'
        # Shoulder shawl / marigold garland accent
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(head_y + 2.2 * s)}" '
        f'rx="{_fmt(sh_rx * 0.92)}" ry="{_fmt(sh_ry * 0.72)}" '
        f'fill="{accent_col}" stroke="{INK}" stroke-width="{_fmt(0.75 * s)}" opacity="0.92"/>'
        # Head / hair bun from above
        f'<circle cx="{_fmt(x)}" cy="{_fmt(head_y)}" r="{_fmt(2.55 * s)}" '
        f'fill="{INK_SOFT}" stroke="{INK}" stroke-width="{_fmt(0.8 * s)}"/>'
        f'<circle cx="{_fmt(x - 0.6 * s)}" cy="{_fmt(head_y - 0.6 * s)}" r="{_fmt(0.95 * s)}" '
        f'fill="{UMBER_LIGHT}" opacity="0.72"/>'
    )
    if carrying_lamp:
        lx = x + hx * 5.2 * s
        ly = head_y + 1.6 * s + hy * 3.8 * s
        flick = 0.85 + 0.15 * math.sin(phase * math.tau * 4.0 + seed)
        parts.append(
            f'<circle cx="{_fmt(lx)}" cy="{_fmt(ly)}" r="{_fmt(4.6 * s * flick)}" '
            f'fill="{AMBER_GLOW}" opacity="0.46"/>'
            f'<circle cx="{_fmt(lx)}" cy="{_fmt(ly)}" r="{_fmt(1.6 * s * flick)}" '
            f'fill="{GOLD_SHEEN}"/>'
        )
    return "".join(parts)


def _caparisoned_elephant(
    x: float,
    y: float,
    heading_rad: float,
    phase: float,
    pitch_proj: Dict[str, float],
    *,
    scale: float = 1.0,
) -> str:
    """Pitch-aware caparisoned temple elephant with golden howdah & contact shadow."""
    s = _clamp(_safe_float(scale, 1.0), 0.4, 2.5)
    fw = pitch_proj["facade_weight"]
    rw = pitch_proj["roof_plan_weight"]
    g_sy = pitch_proj["ground_y_scale"]
    elev = pitch_proj["elev_scale"]
    sdx = pitch_proj["shadow_dx"] * 0.46 * s
    sdy = pitch_proj["shadow_dy"] * 0.46 * s

    hx = math.cos(heading_rad)
    hy = math.sin(heading_rad) * g_sy
    px = -math.sin(heading_rad)
    py = math.cos(heading_rad) * g_sy

    sway = math.sin(phase * math.tau * 2.0) * 1.4 * s
    body_lift = (6.2 * fw + 2.4 * rw) * s * elev
    howdah_h = (8.0 * fw + 3.2 * rw) * s * elev

    cx = x
    cy = y - body_lift
    head_x = x + hx * 11.5 * s
    head_y = y + hy * 11.5 * s - body_lift * 0.88
    trunk_tip_x = head_x + hx * 7.8 * s + px * sway * 1.5
    trunk_tip_y = head_y + hy * 7.8 * s + 4.8 * s * fw

    parts: List[str] = [
        # Pitch-matched directional contact shadow
        f'<ellipse cx="{_fmt(x + sdx)}" cy="{_fmt(y + sdy + 2.4 * s)}" '
        f'rx="{_fmt(16.5 * s)}" ry="{_fmt(9.6 * s * g_sy)}" fill="{UMBER}" opacity="0.30"/>',
    ]
    # 4 sturdy legs (clearly visible at 40°, tucked under body at 60°)
    if fw > 0.14:
        leg_offsets = [(-6.5, -4.0), (5.5, -4.0), (-6.5, 4.0), (5.5, 4.0)]
        for idx, (lo_h, lo_p) in enumerate(leg_offsets):
            step = math.sin(phase * math.tau * 2.0 + idx * 1.6) * 1.5 * s
            lx = x + hx * (lo_h * s + step) + px * (lo_p * s)
            ly = y + hy * (lo_h * s + step) + py * (lo_p * s)
            parts.append(
                f'<rect x="{_fmt(lx - 2.3 * s)}" y="{_fmt(ly - body_lift * 0.9)}" '
                f'width="{_fmt(4.6 * s)}" height="{_fmt(body_lift + 2.0 * s)}" rx="1.5" '
                f'fill="{STONE_SHADOW}" stroke="{INK}" stroke-width="{_fmt(0.9 * s)}"/>'
            )

    # Elephant back torso
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(13.5 * s)}" ry="{_fmt(9.2 * s * (0.82 + 0.24 * rw))}" '
        f'fill="{STONE_SLATE}" stroke="{INK}" stroke-width="{_fmt(1.3 * s)}"/>'
        # Rich vermilion & gold-embroidered caparison saddlecloth (jhula)
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - 1.2 * s)}" rx="{_fmt(10.8 * s)}" ry="{_fmt(7.6 * s * (0.82 + 0.22 * rw))}" '
        f'fill="{VERMILION}" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(1.6 * s)}"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - 1.2 * s)}" rx="{_fmt(8.0 * s)}" ry="{_fmt(5.4 * s * (0.82 + 0.22 * rw))}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="{_fmt(0.95 * s)}" stroke-dasharray="3 2.5"/>'
    )

    # Flapping ears + Head + Nettipattam golden forehead cap + Ivory tusks + Swinging trunk
    ear_flap = math.sin(phase * math.tau * 3.0) * 1.4 * s
    for side in (-1.0, 1.0):
        ex = head_x - hx * 2.0 * s + px * side * (6.2 * s + ear_flap)
        ey = head_y - hy * 2.0 * s + py * side * (6.2 * s + ear_flap)
        parts.append(
            f'<ellipse cx="{_fmt(ex)}" cy="{_fmt(ey)}" rx="{_fmt(3.4 * s)}" ry="{_fmt(2.5 * s)}" '
            f'fill="{STONE_SHADOW}" stroke="{INK}" stroke-width="{_fmt(0.9 * s)}"/>'
        )
    parts.append(
        f'<circle cx="{_fmt(head_x)}" cy="{_fmt(head_y)}" r="{_fmt(5.8 * s)}" '
        f'fill="{STONE_SLATE}" stroke="{INK}" stroke-width="{_fmt(1.2 * s)}"/>'
        # Golden forehead ornament (nettipattam)
        f'<ellipse cx="{_fmt(head_x + hx * 1.4 * s)}" cy="{_fmt(head_y + hy * 1.4 * s - 0.8 * s)}" '
        f'rx="{_fmt(3.2 * s)}" ry="{_fmt(2.4 * s)}" fill="{GOLD_BRIGHT}" stroke="{BRONZE}" stroke-width="{_fmt(0.8 * s)}"/>'
        # Ivory tusks
        f'<line x1="{_fmt(head_x + hx * 3.6 * s - px * 2.2 * s)}" y1="{_fmt(head_y + hy * 3.6 * s - py * 2.2 * s + 1.2 * s)}" '
        f'x2="{_fmt(head_x + hx * 7.4 * s - px * 3.2 * s)}" y2="{_fmt(head_y + hy * 7.4 * s - py * 3.2 * s + 2.4 * s)}" '
        f'stroke="{IVORY}" stroke-width="{_fmt(1.6 * s)}" stroke-linecap="round"/>'
        f'<line x1="{_fmt(head_x + hx * 3.6 * s + px * 2.2 * s)}" y1="{_fmt(head_y + hy * 3.6 * s + py * 2.2 * s + 1.2 * s)}" '
        f'x2="{_fmt(head_x + hx * 7.4 * s + px * 3.2 * s)}" y2="{_fmt(head_y + hy * 7.4 * s + py * 3.2 * s + 2.4 * s)}" '
        f'stroke="{IVORY}" stroke-width="{_fmt(1.6 * s)}" stroke-linecap="round"/>'
        # Swinging trunk
        f'<path d="M {_fmt(head_x + hx * 4.2 * s)},{_fmt(head_y + hy * 4.2 * s + 0.5 * s)} '
        f'Q {_fmt((head_x + trunk_tip_x) * 0.5 + px * sway)},{_fmt((head_y + trunk_tip_y) * 0.5 + 2.0 * s)} '
        f'{_fmt(trunk_tip_x)},{_fmt(trunk_tip_y)}" '
        f'fill="none" stroke="{STONE_SHADOW}" stroke-width="{_fmt(2.8 * s)}" stroke-linecap="round"/>'
        f'<path d="M {_fmt(head_x + hx * 4.2 * s)},{_fmt(head_y + hy * 4.2 * s + 0.5 * s)} '
        f'Q {_fmt((head_x + trunk_tip_x) * 0.5 + px * sway)},{_fmt((head_y + trunk_tip_y) * 0.5 + 2.0 * s)} '
        f'{_fmt(trunk_tip_x)},{_fmt(trunk_tip_y)}" '
        f'fill="none" stroke="{INK}" stroke-width="{_fmt(0.85 * s)}" stroke-linecap="round" opacity="0.65"/>'
    )

    # Golden ceremonial howdah & chhatra umbrella perched on back
    top_y = cy - howdah_h
    parts.append(
        f'<rect x="{_fmt(cx - 5.2 * s)}" y="{_fmt(top_y + 2.2 * s)}" '
        f'width="{_fmt(10.4 * s)}" height="{_fmt(max(2.6 * s, howdah_h * 0.72))}" rx="1.8" '
        f'fill="{GOLD_WARM}" stroke="{INK}" stroke-width="{_fmt(1.0 * s)}"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(top_y + 1.8 * s)}" '
        f'rx="{_fmt(6.8 * s)}" ry="{_fmt(3.8 * s * (0.75 + 0.30 * rw))}" '
        f'fill="{SAFFRON}" stroke="{INK}" stroke-width="{_fmt(1.0 * s)}"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(top_y - 0.5 * s)}" r="{_fmt(1.8 * s)}" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="{_fmt(0.75 * s)}"/>'
    )
    return "".join(parts)


def _sample_polyline(
    waypoints: Sequence[Tuple[float, float]], t: float
) -> Tuple[float, float, float]:
    """Sample (x, y, heading_rad) at normalized progress t in [0, 1] along waypoints."""
    if not waypoints:
        return 640.0, 360.0, 0.0
    if len(waypoints) == 1:
        return waypoints[0][0], waypoints[0][1], 0.0
    segs: List[Tuple[float, float, float, float, float]] = []
    total = 0.0
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len > 1e-6:
            segs.append((x0, y0, x1, y1, seg_len))
            total += seg_len
    if total <= 1e-6:
        return waypoints[0][0], waypoints[0][1], 0.0
    dist = _clamp(_safe_float(t, 0.0), 0.0, 1.0) * total
    acc = 0.0
    for x0, y0, x1, y1, seg_len in segs:
        if acc + seg_len >= dist or seg_len == segs[-1][4]:
            local = _clamp((dist - acc) / max(1e-6, seg_len), 0.0, 1.0)
            return x0 + (x1 - x0) * local, y0 + (y1 - y0) * local, math.atan2(y1 - y0, x1 - x0)
        acc += seg_len
    x0, y0, x1, y1, _ = segs[-1]
    return x1, y1, math.atan2(y1 - y0, x1 - x0)


def render_courtyard_procession(
    waypoints: Sequence[Tuple[float, float]],
    phase: float = 0.5,
    camera_pitch_deg: float = 50.0,
    *,
    num_devotees: int = 10,
    with_elephant: bool = True,
    scale: float = 1.0,
    seed: int = 0,
    pitch_proj: Optional[Dict[str, float]] = None,
) -> str:
    """Render an animated foreshortened temple procession (elephants & devotees).

    Parameters
    ----------
    waypoints:
        Sequence of ``(world_x, world_y)`` ground-plane coordinates defining the
        procession route through courtyards, avenues, or ghats.
    phase:
        Cyclic animation phase in ``[0.0, 1.0)``.
    camera_pitch_deg:
        Camera pitch angle in degrees (40.0..60.0), used if ``pitch_proj`` is omitted.
    num_devotees:
        Number of marching devotees (clamped safely to ``0..28``).
    with_elephant:
        Whether to lead the procession with a caparisoned temple elephant.
    scale:
        Uniform figure scale factor.
    seed:
        Deterministic variation seed for robe colors and stride phasing.
    pitch_proj:
        Optional precomputed ``pitch_projection(...)`` dict.
    """
    proj = pitch_proj if pitch_proj is not None else pitch_projection(camera_pitch_deg)
    p = _safe_float(phase, 0.5) % 1.0
    s = _clamp(_safe_float(scale, 1.0), 0.4, 2.2)
    n_dev = int(_clamp(_safe_float(num_devotees, 10.0), 0.0, 28.0))
    if len(waypoints) < 2:
        return ""

    robe_palette = [
        (SAFFRON, GOLD_SHEEN),
        (VERMILION, GOLD_BRIGHT),
        (CREAM, SAFFRON),
        (MARIGOLD, VERMILION),
        (LOTUS_ROSE, GOLD_SHEEN),
        (TERRACOTTA, CREAM),
    ]

    # Collect (sort_y, svg_markup) so back-to-front painter's order is exact
    entities: List[Tuple[float, str]] = []
    # Smooth travel along the route in [0.16, 0.84] with gentle cyclic loop
    lead_t = 0.22 + 0.56 * p

    if with_elephant:
        ex, ey_w, ang = _sample_polyline(waypoints, lead_t)
        ey = _proj_y(ey_w, proj)
        entities.append((ey, _caparisoned_elephant(ex, ey, ang, p, proj, scale=s * 1.08)))

    for i in range(n_dev):
        row = i // 2
        lane = -1.0 if (i % 2 == 0) else 1.0
        t_dev = (lead_t - 0.08 - row * 0.068) % 1.0
        if t_dev < 0.04 or t_dev > 0.96:
            continue
        dx_w, dy_w, ang = _sample_polyline(waypoints, t_dev)
        # Offset slightly left/right of route centerline for paired temple procession
        perp_x = -math.sin(ang) * lane * 8.8 * s
        perp_y = math.cos(ang) * lane * 6.5 * s
        sx = dx_w + perp_x
        sy = _proj_y(dy_w + perp_y, proj)
        robe, acc = robe_palette[(i + seed) % len(robe_palette)]
        entities.append((
            sy,
            _foreshortened_devotee(
                sx, sy, ang, p, seed + i * 0.73, proj,
                robe_col=robe, accent_col=acc, scale=s,
                carrying_lamp=(i % 3 == 0),
            ),
        ))

    entities.sort(key=lambda item: item[0])
    return '<g class="v75_courtyard_procession">\n' + "\n".join(m for _, m in entities) + "\n</g>"


_CITY_PROCESSION_ROUTES: Dict[str, List[Tuple[float, float]]] = {
    "golden_lanka_island": [(468, 520), (640, 502), (804, 466), (824, 344)],
    "ayodhya_sarayu_ghats": [(512, 360), (610, 442), (710, 508), (850, 428)],
    "dwarka_sea_fortress": [(240, 314), (446, 294), (640, 326), (830, 294)],
    "kashi_aarti_riverfront": [(778, 224), (674, 348), (546, 462), (392, 558)],
    "kailash_sacred_peak": [(372, 508), (470, 526), (576, 520), (648, 456)],
    "indraprastha_maya_palace": [(292, 464), (452, 466), (628, 466), (766, 434)],
    "kurukshetra_sacred_plain": [(358, 566), (540, 566), (740, 566), (918, 566)],
    "kashi_ghat_aarti": [(168, 274), (442, 282), (782, 282), (1098, 274)],
    "rama_setu_bridge": [(126, 594), (242, 540), (382, 476), (528, 412)],
}


# ---------------------------------------------------------------------------
# v75 Overhead Aerial Flyovers (Pushpaka Vimana / Garuda + Altitude Shadow)
# ---------------------------------------------------------------------------

def _pushpaka_vimana_markup(is_shadow: bool, phase: float, shadow_col: str) -> str:
    """Ornate overhead Pushpaka Vimana silhouette (or its altitude ground shadow)."""
    bob = math.sin(phase * math.tau * 2.0) * 2.2
    wing_w = math.sin(phase * math.tau * 2.0) * 3.5
    if is_shadow:
        return (
            f'<g opacity="0.26">'
            f'<ellipse cx="0" cy="0" rx="46" ry="20" fill="{shadow_col}"/>'
            f'<path d="M -8,-12 Q -38,-44 -66,-34 Q -42,-10 -14,-4 Z" fill="{shadow_col}"/>'
            f'<path d="M -8,12 Q -38,44 -66,34 Q -42,10 -14,4 Z" fill="{shadow_col}"/>'
            f'<path d="M 32,-6 Q 58,-2 68,0 Q 58,2 32,6 Z" fill="{shadow_col}"/>'
            f'</g>'
        )
    flag_wave = math.sin(phase * math.tau * 3.0) * 4.5
    return (
        f'<g>'
        # Warm celestial aura wake behind chariot
        f'<ellipse cx="-26" cy="0" rx="54" ry="22" fill="{AMBER_GLOW}" opacity="0.24"/>'
        f'<path d="M -46,-12 Q -78,-14 -106,-8" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.2" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M -46,12 Q -78,14 -106,8" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.2" stroke-linecap="round" opacity="0.55"/>'
        # Twin outstretched celestial swan wings
        f'<path d="M -4,-12 Q -26,{_fmt(-48 - wing_w)} -68,{_fmt(-38 - wing_w * 0.6)} '
        f'Q -52,-18 -14,-6 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M -10,-12 Q -30,{_fmt(-38 - wing_w * 0.8)} -56,{_fmt(-31 - wing_w * 0.5)} '
        f'Q -40,-16 -14,-8 Z" fill="{GOLD_SHEEN}" opacity="0.86"/>'
        f'<path d="M -4,12 Q -26,{_fmt(48 + wing_w)} -68,{_fmt(38 + wing_w * 0.6)} '
        f'Q -52,18 -14,6 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M -10,12 Q -30,{_fmt(38 + wing_w * 0.8)} -56,{_fmt(31 + wing_w * 0.5)} '
        f'Q -40,16 -14,8 Z" fill="{GOLD_SHEEN}" opacity="0.86"/>'
        # Golden lotus-boat hull & carved swan prow (Hamsa)
        f'<path d="M -38,-14 Q 6,-22 44,-8 Q 62,-3 70,0 Q 62,3 44,8 Q 6,22 -38,14 Q -48,0 -38,-14 Z" '
        f'fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M -28,-10 Q 4,-15 36,-5 Q 48,-2 56,0 Q 48,2 36,5 Q 4,15 -28,10 Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{BRONZE}" stroke-width="1.0"/>'
        # Stepped central golden Vimana pavilion & ribbed amalaka roof
        f'<rect x="-20" y="-11" width="34" height="22" rx="4" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.4"/>'
        f'<rect x="-13" y="-7.5" width="21" height="15" rx="3" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="-2" cy="{_fmt(bob * 0.2)}" r="5.6" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.1"/>'
        # Fluttering twin vermilion dhvaja pennants
        f'<path d="M -34,-8 Q -52,{_fmt(-12 + flag_wave)} -66,{_fmt(-9 - flag_wave * 0.6)} '
        f'L -58,-4 L -34,-3 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="0.9"/>'
        f'<path d="M -34,8 Q -52,{_fmt(12 - flag_wave)} -66,{_fmt(9 + flag_wave * 0.6)} '
        f'L -58,4 L -34,3 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="0.9"/>'
        f'</g>'
    )


def _garuda_flyover_markup(is_shadow: bool, phase: float, shadow_col: str) -> str:
    """Majestic overhead Garuda silhouette with wingbeat cycle (or altitude shadow)."""
    beat = math.sin(phase * math.tau * 3.0)
    span_y = 58.0 + beat * 11.0
    sweep_x = -24.0 - beat * 8.0
    if is_shadow:
        return (
            f'<g opacity="0.26">'
            f'<path d="M 38,0 Q 14,-10 -6,-8 Q {_fmt(sweep_x)},{_fmt(-span_y * 0.85)} {_fmt(sweep_x - 32)},{_fmt(-span_y)} '
            f'Q -34,-26 -24,-8 L -52,-12 Q -42,0 -52,12 L -24,8 '
            f'Q -34,26 {_fmt(sweep_x - 32)},{_fmt(span_y)} Q {_fmt(sweep_x)},{_fmt(span_y * 0.85)} -6,8 Q 14,10 38,0 Z" '
            f'fill="{shadow_col}"/>'
            f'</g>'
        )
    return (
        f'<g>'
        # Golden wind-stream ribbons trailing from wingtips
        f'<path d="M {_fmt(sweep_x - 28)},{_fmt(-span_y + 4)} Q {_fmt(sweep_x - 64)},{_fmt(-span_y + 8)} {_fmt(sweep_x - 94)},{_fmt(-span_y + 2)}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-linecap="round" opacity="0.52"/>'
        f'<path d="M {_fmt(sweep_x - 28)},{_fmt(span_y - 4)} Q {_fmt(sweep_x - 64)},{_fmt(span_y - 8)} {_fmt(sweep_x - 94)},{_fmt(span_y - 2)}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-linecap="round" opacity="0.52"/>'
        # Fanned golden-terracotta tail feathers
        f'<path d="M -18,-6 L -54,-15 Q -46,0 -54,15 L -18,6 Z" '
        f'fill="{TERRACOTTA}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<path d="M -22,-4 L -46,-8 Q -42,0 -46,8 L -22,4 Z" fill="{GOLD_WARM}" opacity="0.88"/>'
        # Wide swept divine wings (upper & lower)
        f'<path d="M 10,-6 Q {_fmt(sweep_x * 0.4)},{_fmt(-span_y * 0.62)} {_fmt(sweep_x - 30)},{_fmt(-span_y)} '
        f'Q {_fmt(sweep_x - 18)},{_fmt(-span_y * 0.52)} -24,-9 Z" '
        f'fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'<path d="M 4,-7 Q {_fmt(sweep_x * 0.55)},{_fmt(-span_y * 0.55)} {_fmt(sweep_x - 20)},{_fmt(-span_y * 0.84)} '
        f'Q -20,-26 -18,-8 Z" fill="{VERMILION}" opacity="0.82"/>'
        f'<path d="M 10,6 Q {_fmt(sweep_x * 0.4)},{_fmt(span_y * 0.62)} {_fmt(sweep_x - 30)},{_fmt(span_y)} '
        f'Q {_fmt(sweep_x - 18)},{_fmt(span_y * 0.52)} -24,9 Z" '
        f'fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'<path d="M 4,7 Q {_fmt(sweep_x * 0.55)},{_fmt(span_y * 0.55)} {_fmt(sweep_x - 20)},{_fmt(span_y * 0.84)} '
        f'Q -20,26 -18,8 Z" fill="{VERMILION}" opacity="0.82"/>'
        # Muscular sunlit torso, golden crown & aquiline beak
        f'<ellipse cx="2" cy="0" rx="22" ry="9.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
        f'<path d="M 18,-6 Q 32,-5 42,0 Q 32,5 18,6 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"/>'
        f'<polygon points="36,-2.5 46,0 36,2.5" fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.0"/>'
        f'<circle cx="20" cy="0" r="4.6" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.1"/>'
        f'</g>'
    )


def render_aerial_flyover(
    flyover_type: str = "pushpaka_vimana",
    phase: float = 0.5,
    camera_pitch_deg: float = 50.0,
    *,
    tod_prof: Optional[Dict[str, Any]] = None,
    pitch_proj: Optional[Dict[str, float]] = None,
    scale: float = 1.0,
) -> str:
    """Render an overhead Pushpaka Vimana or Garuda silhouette + gliding offset altitude shadow."""
    kind = _resolve_aerial_flyover(flyover_type)
    if kind is None:
        return ""
    proj = pitch_proj if pitch_proj is not None else pitch_projection(camera_pitch_deg)
    p = _safe_float(phase, 0.5) % 1.0
    s = _clamp(_safe_float(scale, 1.0), 0.45, 2.0)
    shadow_col = tod_prof["shadow_color"] if tod_prof is not None else UMBER
    rw = proj["roof_plan_weight"]

    # Smooth diagonal flight path across temple courtyards & roofs
    x0, y0 = 150.0, 495.0
    x1, y1 = 1130.0, 155.0
    fx = x0 + (x1 - x0) * p
    fy = y0 + (y1 - y0) * p + math.sin(p * math.tau) * 26.0
    dfx = (x1 - x0)
    dfy = (y1 - y0) + math.cos(p * math.tau) * 26.0 * math.tau
    ang_deg = math.degrees(math.atan2(dfy, dfx))

    # Altitude shadow offset shifts smoothly SE with camera pitch
    alt_dx = (82.0 + 36.0 * rw) * s
    alt_dy = (66.0 + 44.0 * rw) * s
    sh_scale = s * (0.90 + 0.08 * rw)

    if kind == "garuda":
        shadow_inner = _garuda_flyover_markup(True, p, shadow_col)
        flyer_inner = _garuda_flyover_markup(False, p, shadow_col)
    else:
        shadow_inner = _pushpaka_vimana_markup(True, p, shadow_col)
        flyer_inner = _pushpaka_vimana_markup(False, p, shadow_col)

    return (
        f'<g class="v75_aerial_flyover_{kind}">\n'
        f'<g transform="translate({_fmt(fx + alt_dx)},{_fmt(fy + alt_dy)}) rotate({_fmt(ang_deg)}) scale({_fmt(sh_scale)})">\n'
        f'{shadow_inner}\n'
        f'</g>\n'
        f'<g transform="translate({_fmt(fx)},{_fmt(fy)}) rotate({_fmt(ang_deg)}) scale({_fmt(s)})">\n'
        f'{flyer_inner}\n'
        f'</g>\n'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# City 8 (v75 New): Kashi Ghat Aarti (Stepped Sandstone Ghats, Twin Aarti & Diya Boats)
# ---------------------------------------------------------------------------

def _diya_boat(
    u: str,
    x: float,
    y: float,
    angle_deg: float,
    phase: float,
    seed: float,
    *,
    scale: float = 1.0,
    boost: float = 1.0,
) -> str:
    """Floating glowing golden diya leaf/wooden boat with warm water reflection."""
    s = _clamp(_safe_float(scale, 1.0), 0.4, 2.0)
    b = _clamp(_safe_float(boost, 1.0), 0.4, 1.45)
    bob = math.sin(phase * math.tau * 2.0 + seed * 1.9) * 1.8 * s
    flicker = 0.84 + 0.16 * math.sin(phase * math.tau * 3.0 + seed * 3.1)
    by = y + bob
    return (
        f'<g>'
        # Warm elongated golden reflection in the Ganga current
        f'<ellipse cx="{_fmt(x + 2.0 * s)}" cy="{_fmt(by + 11.5 * s)}" '
        f'rx="{_fmt(5.5 * s * flicker)}" ry="{_fmt(13.0 * s)}" '
        f'fill="url(#{u}_diya_halo)" opacity="{_fmt(min(0.85, 0.56 * b))}"/>'
        # Boat hull with marigold flower rim
        f'<g transform="translate({_fmt(x)},{_fmt(by)}) rotate({_fmt(angle_deg)}) scale({_fmt(s)})">'
        f'<path d="M -14,0 Q 0,-7.5 15,0 Q 0,7.5 -14,0 Z" '
        f'fill="{BRONZE}" stroke="{INK}" stroke-width="1.2"/>'
        f'<path d="M -9,0 Q 0,-4.5 10,0 Q 0,4.5 -9,0 Z" '
        f'fill="{MARIGOLD}" opacity="0.88"/>'
        f'<circle cx="-5" cy="-1.2" r="1.7" fill="{LOTUS_PINK}"/>'
        f'<circle cx="5.5" cy="1.0" r="1.7" fill="{VERMILION}"/>'
        f'</g>'
        # Glowing golden diya flame & halo
        f'<circle cx="{_fmt(x)}" cy="{_fmt(by - 1.5 * s)}" r="{_fmt(16.0 * s * flicker * b)}" '
        f'fill="url(#{u}_diya_halo)" opacity="{_fmt(min(1.0, 0.86 * b))}"/>'
        f'<circle cx="{_fmt(x)}" cy="{_fmt(by - 1.5 * s)}" r="{_fmt(3.4 * s * flicker)}" '
        f'fill="{SAFFRON}" opacity="0.90"/>'
        f'<circle cx="{_fmt(x)}" cy="{_fmt(by - 1.8 * s)}" r="{_fmt(2.0 * s * flicker)}" '
        f'fill="{GOLD_SHEEN}"/>'
        f'</g>'
    )


def _twin_aarti_lamp(
    u: str,
    cx: float,
    cy: float,
    phase: float,
    seed: float,
    proj: Dict[str, float],
    *,
    boost: float = 1.15,
) -> str:
    """Monumental brass multi-tier Kashi Ganga Aarti fire lamp with swirling flame arcs."""
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]
    g_sy = proj["ground_y_scale"]
    flicker = 0.86 + 0.14 * math.sin(phase * math.tau * 3.0 + seed)
    swirl_ang = phase * math.tau + seed
    stand_h = 26.0 * elev * (0.45 + 0.65 * fw)
    flame_y = cy - stand_h

    parts: List[str] = [
        # Projecting sandstone aarti ritual platform
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 6 * g_sy)}" rx="34" ry="{_fmt(18 * g_sy)}" '
        f'fill="{SANDSTONE_SHADE}" stroke="{INK}" stroke-width="1.6"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="30" ry="{_fmt(15 * g_sy)}" '
        f'fill="{SANDSTONE_LIGHT}" stroke="{INK}" stroke-width="1.6"/>',
        # Giant golden-amber aarti halo & Ganga reflection column
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 64 * g_sy)}" rx="{_fmt(26 * flicker)}" ry="{_fmt(54 * g_sy)}" '
        f'fill="url(#{u}_aarti_halo)" opacity="{_fmt(min(0.90, 0.64 * boost))}"/>',
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(flame_y)}" r="{_fmt(78 * flicker)}" '
        f'fill="url(#{u}_aarti_halo)" opacity="{_fmt(min(1.0, 0.90 * boost))}"/>',
        # Brass pedestal & multi-tier deepam stand
        f'<path d="M {_fmt(cx - 10)},{_fmt(cy)} L {_fmt(cx - 4)},{_fmt(flame_y + 4)} '
        f'L {_fmt(cx + 4)},{_fmt(flame_y + 4)} L {_fmt(cx + 10)},{_fmt(cy)} Z" '
        f'fill="{BRONZE}" stroke="{INK}" stroke-width="1.4"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(flame_y + 5)}" rx="15" ry="{_fmt(6.5 * g_sy)}" '
        f'fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.2"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(flame_y)}" rx="10" ry="{_fmt(4.6 * g_sy)}" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>',
    ]
    # Swirling multi-wick aarti fire arcs & sacred embers
    for k in range(5):
        ang = swirl_ang + k * (math.tau / 5.0)
        fx = cx + math.cos(ang) * 11.5
        fy = flame_y + math.sin(ang) * 5.2 * g_sy - 4.0 * elev
        parts.append(
            f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy)}" r="{_fmt(5.4 * flicker)}" '
            f'fill="{SAFFRON}" opacity="0.84"/>'
            f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy - 1.2)}" r="{_fmt(2.8 * flicker)}" '
            f'fill="{GOLD_SHEEN}"/>'
        )
    # Central blazing fire plume
    parts.append(
        f'<path d="M {_fmt(cx - 8)},{_fmt(flame_y)} '
        f'Q {_fmt(cx - 10)},{_fmt(flame_y - 16 * elev * flicker)} {_fmt(cx + math.sin(swirl_ang) * 3.5)},{_fmt(flame_y - 26 * elev * flicker)} '
        f'Q {_fmt(cx + 10)},{_fmt(flame_y - 16 * elev * flicker)} {_fmt(cx + 8)},{_fmt(flame_y)} Z" '
        f'fill="{VERMILION}" opacity="0.88"/>'
        f'<path d="M {_fmt(cx - 5)},{_fmt(flame_y)} '
        f'Q {_fmt(cx)},{_fmt(flame_y - 20 * elev * flicker)} {_fmt(cx + 5)},{_fmt(flame_y)} Z" '
        f'fill="{GOLD_SHEEN}" opacity="0.96"/>'
    )
    return "\n".join(parts)


def _render_kashi_ghat_aarti(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    """Stepped warm-sandstone Kashi ghats descending to warm indigo-slate/sage-jade Ganga."""
    defs = (
        f'<linearGradient id="{u}_ganga_jade" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{DUSK_WATER_DEEP}"/>'
        f'<stop offset="34%" stop-color="{PARCHMENT_JADE_DEEP}"/>'
        f'<stop offset="72%" stop-color="{SAGE_SEA_MID}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_JADE_MID}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_ghat_warmth" cx="50%" cy="46%" r="58%">'
        f'<stop offset="0%" stop-color="{AMBER_GLOW}" stop-opacity="0.42"/>'
        f'<stop offset="52%" stop-color="{SAFFRON}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{DUSK_WATER_DEEP}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_ghat_terrace" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_LIGHT}"/>'
        f'<stop offset="60%" stop-color="{SANDSTONE_MID}"/>'
        f'<stop offset="100%" stop-color="{SANDSTONE_SHADE}"/>'
        f'</linearGradient>'
    )

    parts: List[str] = []
    sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]

    # 1. Sacred Ganga River in warm indigo-slate & muted sage-jade (ZERO cold cyan)
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_ganga_jade)"/>')
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_ghat_warmth)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # Upper sandstone temple plateau behind the ghats
    top_edge_y = _proj_y(296.0, proj)
    parts.append(
        f'<rect x="-10" y="-10" width="1300" height="{_fmt(max(120.0, top_edge_y + 10))}" '
        f'fill="url(#{u}_ghat_terrace)" stroke="{INK}" stroke-width="2.4"/>'
    )
    # Vanishing-point carved sandstone flagstones across the upper Kashi temple terrace
    parts.append(_perspective_flagstone_paving(16, 16, 1264, 290, proj, cols=16, rows=6, opacity=0.30, tile_tone_op=0.18))

    # 2. 6 Broad Architectural Stepped Warm-Sandstone Ghat Terraces Descending to the Ganga
    step_cols = [
        (SANDSTONE_LIGHT, SANDSTONE_MID),
        (SANDSTONE_MID, SANDSTONE_SHADE),
        (SANDSTONE_LIGHT, SANDSTONE_SHADE),
        (SANDSTONE_MID, SANDSTONE_DEEP),
        (SANDSTONE_LIGHT, SANDSTONE_SHADE),
        (SANDSTONE_SHADE, SANDSTONE_DEEP),
    ]
    step_tread = (22.0 + 10.0 * rw) * sy
    step_riser = (9.0 * fw + 2.5 * rw) * elev
    cur_y = top_edge_y
    for idx, (tread_c, riser_c) in enumerate(step_cols):
        # Gentle amphitheater curve dipping toward center
        curve_dip = 14.0 * sy
        # Tread surface
        parts.append(
            f'<path d="M -10,{_fmt(cur_y)} Q 640,{_fmt(cur_y + curve_dip)} 1290,{_fmt(cur_y)} '
            f'L 1290,{_fmt(cur_y + step_tread)} Q 640,{_fmt(cur_y + step_tread + curve_dip)} -10,{_fmt(cur_y + step_tread)} Z" '
            f'fill="{tread_c}" stroke="{INK}" stroke-width="1.6"/>'
        )
        # Vertical riser face (crisp at 40°, slim line at 60°)
        parts.append(
            f'<path d="M -10,{_fmt(cur_y + step_tread)} Q 640,{_fmt(cur_y + step_tread + curve_dip)} 1290,{_fmt(cur_y + step_tread)} '
            f'L 1290,{_fmt(cur_y + step_tread + step_riser)} Q 640,{_fmt(cur_y + step_tread + step_riser + curve_dip)} -10,{_fmt(cur_y + step_tread + step_riser)} Z" '
            f'fill="{riser_c}" stroke="{INK}" stroke-width="1.2"/>'
        )
        cur_y += step_tread + step_riser

    waterline_y = cur_y + 4.0

    # Vertical stone ghat balustrades / stair dividers
    for bx in (210, 440, 840, 1070):
        parts.append(
            f'<line x1="{bx}" y1="{_fmt(top_edge_y + 4)}" x2="{bx}" y2="{_fmt(waterline_y)}" '
            f'stroke="{INK_SOFT}" stroke-width="3.2" opacity="0.62"/>'
            f'<line x1="{bx + 3}" y1="{_fmt(top_edge_y + 4)}" x2="{bx + 3}" y2="{_fmt(waterline_y)}" '
            f'stroke="{GOLD_SHEEN}" stroke-width="1.2" opacity="0.48"/>'
        )

    # 3. Upper Kashi Temple Skyline (Colonnaded Mandapas, Chhatris & Golden Shikhara Spires)
    for mx, my, mw, mh, rc in [
        (42, 102, 176, 82, TERRACOTTA),
        (246, 110, 168, 76, SANDSTONE_LIGHT),
        (536, 98, 208, 88, SANDSTONE_LIGHT),
        (866, 110, 168, 76, SANDSTONE_LIGHT),
        (1062, 102, 176, 82, TERRACOTTA),
    ]:
        parts.append(
            _mandapa_hall(
                mx, my, mw, mh,
                wall_h=22.0, roof_col=rc, wall_col=SANDSTONE_MID, shade_col=SANDSTONE_DEEP,
                inner_col=CREAM, colonnade=True, stepped_roof=True,
                flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    for sx, sy_r, sc, bc, mc, shc, flg_c in [
        (132, 196, 0.96, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, VERMILION),
        (332, 204, 1.04, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, SAFFRON),
        (640, 194, 1.44, GOLD_WARM, GOLD_BRIGHT, GOLD_ANTIQUE, SAFFRON),
        (948, 204, 1.04, SANDSTONE_LIGHT, GOLD_WARM, SANDSTONE_SHADE, SAFFRON),
        (1148, 196, 0.96, TERRACOTTA, SANDSTONE_LIGHT, TERRACOTTA_DARK, VERMILION),
    ]:
        parts.append(
            _shikhara_spire(
                sx, _proj_y(sy_r, proj), sc,
                base_col=bc, mid_col=mc, shade_col=shc, deep_col=BRONZE_DEEP,
                flag_phase=(phase + sx * 0.002) % 1.0,
                with_flag=True, flag_col=flg_c,
                shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
            )
        )

    # Ghat-side chhatris & central tiered Dravida Gopuram ghat gateway
    for cx_p, cy_p in [(210, top_edge_y + 16), (440, top_edge_y + 22), (840, top_edge_y + 22), (1070, top_edge_y + 16)]:
        parts.append(_chhatri_pavilion(cx_p, cy_p, scale=1.08, dome_col=SAFFRON, pitch_proj=proj))
    parts.append(
        _gopuram_tower(
            640.0, top_edge_y + 10.0, scale=0.92,
            base_col=SANDSTONE_LIGHT, mid_col=GOLD_WARM, shade_col=SANDSTONE_SHADE, deep_col=BRONZE,
            accent_col=TERRACOTTA, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )

    # Flickering diya rows lining the stepped ghat terraces
    parts.append(_diya_step_row(u, 74, top_edge_y + step_tread * 1.4, 1206, top_edge_y + step_tread * 1.4, 16, phase, scale=0.72, boost=tod_prof["diya_boost"] * 1.18, seed_base=2.0))
    parts.append(_diya_step_row(u, 96, waterline_y - 10, 1184, waterline_y - 10, 14, phase, scale=0.82, boost=tod_prof["diya_boost"] * 1.22, seed_base=11.0, water_reflection=True))

    # 4. Twin Monumental Aarti Fire Lamps on Symmetrical Ghat Platforms
    aarti_y = waterline_y - 12.0
    parts.append(_twin_aarti_lamp(u, 442.0, aarti_y, phase, 0.4, proj, boost=tod_prof["diya_boost"] * 1.22))
    parts.append(_twin_aarti_lamp(u, 838.0, aarti_y, phase, 2.2, proj, boost=tod_prof["diya_boost"] * 1.22))

    # 5. Warm Indigo-Slate / Sage-Jade Ganga Ripples & Floating Glowing Golden Diya Boats
    river_h = max(90.0, 720.0 - waterline_y)
    ripple_pts = [
        (165, waterline_y + river_h * 0.24, 76), (390, waterline_y + river_h * 0.46, 84),
        (640, waterline_y + river_h * 0.30, 88), (890, waterline_y + river_h * 0.48, 82),
        (1115, waterline_y + river_h * 0.26, 74), (275, waterline_y + river_h * 0.74, 82),
        (640, waterline_y + river_h * 0.72, 92), (1010, waterline_y + river_h * 0.76, 80),
    ]
    parts.append(_water_ripples(ripple_pts, phase, col=PARCHMENT_JADE_LIGHT, opacity=0.58))
    parts.append(
        _water_ripples(
            [(442, waterline_y + river_h * 0.56, 74), (838, waterline_y + river_h * 0.56, 74)],
            (phase + 0.4) % 1.0, col=GOLD_SHEEN, opacity=0.48,
        )
    )

    # 14 Floating glowing golden diya boats drifting steadily across the Ganga
    for i in range(14):
        t = (i / 14.0 + phase * 0.22) % 1.0
        bx = 70.0 + 1140.0 * t
        lane_frac = 0.22 + 0.62 * ((i * 37 % 11) / 10.0)
        by = min(692.0, waterline_y + 16.0 + river_h * lane_frac + math.sin(t * math.tau + i) * 7.0)
        ang = -6.0 + math.sin(phase * math.tau + i * 1.3) * 7.0
        parts.append(
            _diya_boat(
                u, bx, by, ang, phase, i * 1.15,
                scale=0.88 + 0.24 * (i % 3 == 0),
                boost=tod_prof["diya_boost"] * 1.20,
            )
        )

    # Warm rising dusk incense puffs & drifting birds/clouds
    for idx, (ix, iy) in enumerate([(340, aarti_y - 26), (520, aarti_y - 34), (760, aarti_y - 34), (940, aarti_y - 26)]):
        dx = math.sin(phase * math.tau + idx) * 14.0
        parts.append(f'<ellipse cx="{_fmt(ix + dx)}" cy="{_fmt(iy)}" rx="96" ry="38" fill="url(#{u}_incense_puff)"/>')

    parts.append(_drifting_birds(phase, 610, 96, count=5, col=INK_PLUM))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.33, pitch_proj=proj))
    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# City 9 (v75 New): Rama Setu Bridge (Floating Limestone Causeway & Vanara Builders)
# ---------------------------------------------------------------------------

def _vanara_builder(
    x: float,
    y: float,
    phase: float,
    seed: float,
    proj: Dict[str, float],
    *,
    carrying_stone: bool = True,
    scale: float = 1.0,
) -> str:
    """Tiny foreshortened Vanara builder carrying/placing floating limestone boulders."""
    s = _clamp(_safe_float(scale, 1.0), 0.45, 2.0)
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]
    g_sy = proj["ground_y_scale"]
    sdx = proj["shadow_dx"] * 0.24 * s
    sdy = proj["shadow_dy"] * 0.24 * s

    bob = abs(math.sin(phase * math.tau * 3.0 + seed * 1.9)) * 1.8 * s
    body_h = (6.4 * fw + 2.6 * rw) * s
    hy = y - body_h - bob
    tail_wag = math.sin(phase * math.tau * 3.0 + seed * 2.5) * 3.0 * s

    parts: List[str] = [
        # Ground/stone contact shadow
        f'<ellipse cx="{_fmt(x + sdx)}" cy="{_fmt(y + sdy + 1.5 * s)}" '
        f'rx="{_fmt(4.8 * s)}" ry="{_fmt(2.7 * s * g_sy)}" fill="{UMBER}" opacity="0.30"/>',
        # Curling expressive Vanara tail
        f'<path d="M {_fmt(x - 2.6 * s)},{_fmt(y - 1.5 * s)} '
        f'Q {_fmt(x - 8.2 * s)},{_fmt(y - 4.5 * s + tail_wag)} {_fmt(x - 6.8 * s)},{_fmt(y - 9.2 * s + tail_wag)}" '
        f'fill="none" stroke="{TERRACOTTA_DARK}" stroke-width="{_fmt(1.3 * s)}" stroke-linecap="round"/>',
        # Saffron/vermilion dhoti & ochre-terracotta torso
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(y - 1.4 * s - bob * 0.4)}" '
        f'rx="{_fmt(3.8 * s)}" ry="{_fmt(2.5 * s * g_sy)}" '
        f'fill="{SAFFRON if int(seed) % 2 == 0 else VERMILION}" stroke="{INK}" stroke-width="{_fmt(0.85 * s)}"/>',
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(hy + 2.4 * s)}" '
        f'rx="{_fmt(4.1 * s)}" ry="{_fmt(2.8 * s * (0.85 + 0.20 * rw))}" '
        f'fill="{TERRACOTTA}" stroke="{INK}" stroke-width="{_fmt(0.9 * s)}"/>',
        # Vanara head
        f'<circle cx="{_fmt(x)}" cy="{_fmt(hy)}" r="{_fmt(2.5 * s)}" '
        f'fill="{UMBER_LIGHT}" stroke="{INK}" stroke-width="{_fmt(0.85 * s)}"/>',
    ]
    if carrying_stone:
        # Floating limestone boulder hoisted overhead
        parts.append(
            f'<ellipse cx="{_fmt(x + 0.6 * s)}" cy="{_fmt(hy - 3.6 * s)}" '
            f'rx="{_fmt(5.4 * s)}" ry="{_fmt(3.5 * s * (0.85 + 0.20 * rw))}" '
            f'fill="{STONE_IVORY}" stroke="{INK}" stroke-width="{_fmt(1.0 * s)}"/>'
            f'<ellipse cx="{_fmt(x - 0.8 * s)}" cy="{_fmt(hy - 4.3 * s)}" '
            f'rx="{_fmt(2.6 * s)}" ry="{_fmt(1.4 * s)}" fill="{IVORY}" opacity="0.85"/>'
        )
    else:
        # Guiding/directing gesture + splash ring at construction front
        ring_p = (phase * 2.0 + seed * 0.3) % 1.0
        parts.append(
            f'<ellipse cx="{_fmt(x + 7.5 * s)}" cy="{_fmt(y + 1.5 * s)}" '
            f'rx="{_fmt((4.0 + 9.0 * ring_p) * s)}" ry="{_fmt((2.2 + 5.0 * ring_p) * s * g_sy)}" '
            f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="{_fmt(1.2 * s)}" opacity="{_fmt(0.75 * (1.0 - ring_p))}"/>'
        )
    return "".join(parts)


def _render_rama_setu_bridge(
    u: str, phase: float, tod_prof: Dict[str, Any], proj: Dict[str, float]
) -> Tuple[str, str]:
    """Foreshortened floating limestone Rama Setu causeway across warm-indigo ocean waves."""
    defs = (
        f'<linearGradient id="{u}_setu_ocean" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{OCEAN_DEEP}"/>'
        f'<stop offset="42%" stop-color="{OCEAN_MID}"/>'
        f'<stop offset="78%" stop-color="{OCEAN_LIGHT}"/>'
        f'<stop offset="100%" stop-color="{SAGE_SEA_MID}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_setu_sun" cx="78%" cy="18%" r="64%">'
        f'<stop offset="0%" stop-color="{tod_prof["sun_color"]}" stop-opacity="0.38"/>'
        f'<stop offset="55%" stop-color="{AMBER_GLOW}" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="{OCEAN_DEEP}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_headland" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{SANDSTONE_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{EARTH_WARM}"/>'
        f'<stop offset="100%" stop-color="{BRONZE}"/>'
        f'</linearGradient>'
    )

    parts: List[str] = []
    sy = proj["ground_y_scale"]
    elev = proj["elev_scale"]
    fw = proj["facade_weight"]
    rw = proj["roof_plan_weight"]

    # 1. Expansive Warm-Indigo Ocean + High-Angle Sunlit Horizon Band
    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_setu_ocean)"/>')
    parts.append(_high_angle_horizon_band(u, proj))

    # Sweeping animated warm-indigo ocean swell lines & sunlit golden wave crests
    for idx, (wy, amp, col) in enumerate([
        (98, 12, GOLD_SHEEN), (186, 15, OCEAN_CREST), (294, 14, OCEAN_CREST),
        (418, 16, GOLD_SHEEN), (538, 15, OCEAN_CREST), (646, 14, CLOUD_CREAM),
    ]):
        shift = math.sin(phase * math.tau + idx * 0.95) * 24.0
        parts.append(
            f'<path d="M {_fmt(-40 + shift)},{_fmt(wy)} '
            f'Q {_fmt(320 + shift)},{_fmt(wy - amp)} {_fmt(640 + shift)},{_fmt(wy)} '
            f'T {_fmt(1320 + shift)},{_fmt(wy)}" '
            f'fill="none" stroke="{col}" stroke-width="2.4" stroke-dasharray="52 28" '
            f'stroke-linecap="round" opacity="0.36"/>'
        )
    parts.append(
        _water_ripples(
            [
                (150, 140, 74), (340, 210, 70), (540, 145, 76), (920, 440, 80),
                (1080, 560, 76), (780, 610, 82), (460, 650, 74), (1140, 380, 70),
            ],
            phase, col=OCEAN_CREST, opacity=0.50,
        )
    )

    # 2. Causeway centerline from Rameswaram (lower-left) to distant Golden Lanka (upper-right)
    p0x, p0y = 148.0, _proj_y(592.0, proj)
    p1x, p1y = 1126.0, _proj_y(168.0, proj)

    def _bridge_pt(t: float) -> Tuple[float, float, float]:
        # Gentle organic S-curve across the sea + perspective foreshortening scale
        bx = p0x + (p1x - p0x) * t
        by = p0y + (p1y - p0y) * t + math.sin(t * math.pi * 1.35) * 32.0 * sy
        persp = 1.24 - 0.66 * t
        return bx, by, persp

    # 3. Submerged Sage-Jade Reef Shoal & Animated Golden Sunlit Surf Foam Flanks
    foam_wave = math.sin(phase * math.tau) * 5.2
    foam_wave2 = math.cos(phase * math.tau) * 4.2
    upper_shoal: List[str] = []
    lower_shoal: List[str] = []
    upper_foam: List[str] = []
    lower_foam: List[str] = []
    for k in range(25):
        t = k / 24.0
        bx, by, sc = _bridge_pt(t)
        half_w = (46.0 + 12.0 * rw) * sc
        sh_w = half_w + 22.0 * sc
        fm_w = half_w + (10.0 + foam_wave * 0.7) * sc
        # Normal perpendicular to diagonal bridge
        nx, ny = -0.40, -0.92 * sy
        upper_shoal.append(f"{_fmt(bx + nx * sh_w)},{_fmt(by + ny * sh_w)}")
        lower_shoal.append(f"{_fmt(bx - nx * sh_w)},{_fmt(by - ny * sh_w)}")
        upper_foam.append(f"{_fmt(bx + nx * fm_w)},{_fmt(by + ny * fm_w)}")
        lower_foam.append(f"{_fmt(bx - nx * (fm_w + foam_wave2 * 0.4 * sc))},{_fmt(by - ny * (fm_w + foam_wave2 * 0.4 * sc))}")

    shoal_poly = " ".join(upper_shoal + list(reversed(lower_shoal)))
    parts.append(f'<polygon points="{shoal_poly}" fill="{SAGE_SEA_LIGHT}" opacity="0.30"/>')
    parts.append(
        f'<polyline points="{" ".join(upper_foam)}" fill="none" stroke="{GOLD_SHEEN}" '
        f'stroke-width="4.4" stroke-dasharray="22 12 10 10" stroke-linecap="round" opacity="0.72"/>'
        f'<polyline points="{" ".join(lower_foam)}" fill="none" stroke="{IVORY}" '
        f'stroke-width="4.2" stroke-dasharray="18 14 12 10" stroke-linecap="round" opacity="0.68"/>'
    )

    # 4. Distant Golden Lanka Headland Silhouette (Upper-Right Horizon)
    lk_y = _proj_y(144.0, proj)
    parts.append(
        f'<path d="M 1020,{_fmt(lk_y + 42 * sy)} Q 1125,{_fmt(lk_y - 28 * sy)} 1295,{_fmt(lk_y - 46 * sy)} '
        f'L 1295,{_fmt(lk_y + 115 * sy)} Q 1140,{_fmt(lk_y + 92 * sy)} 1020,{_fmt(lk_y + 42 * sy)} Z" '
        f'fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="2.2"/>'
    )
    parts.append(
        _shikhara_spire(
            1185, lk_y + 12 * sy, 0.78,
            base_col=GOLD_WARM, mid_col=GOLD_BRIGHT, shade_col=GOLD_ANTIQUE, deep_col=GOLD_DEEP,
            flag_phase=phase, with_flag=True, flag_col=VERMILION,
            shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    parts.append(_chhatri_pavilion(1122, lk_y + 28 * sy, scale=0.68, dome_col=GOLD_BRIGHT, pitch_proj=proj))

    # 5. Interlocked Foreshortened Floating Limestone Causeway Boulders (Back-to-Front)
    stone_tones = [STONE_IVORY, PARCHMENT, SANDSTONE_LIGHT, STONE_WARM]
    for i in range(34, -1, -1):
        t = i / 34.0
        bx, by, sc = _bridge_pt(t)
        # 3 staggered stones across the causeway width at each station
        for lane in (-1.0, 0.0, 1.0):
            j_x = math.sin(i * 2.3 + lane * 1.7) * 5.0 * sc
            j_y = math.cos(i * 1.9 + lane * 2.1) * 3.5 * sc
            nx, ny = -0.40, -0.92 * sy
            sx = bx + nx * lane * 24.0 * sc + j_x
            sy_pt = by + ny * lane * 22.0 * sc + j_y
            rx = (16.5 + (i + int(lane + 1)) % 3 * 3.2) * sc
            ry = (10.5 + (i % 2) * 2.4) * sc * sy
            rock_h = (8.5 * fw + 2.8 * rw) * sc * elev
            col = stone_tones[(i + int(lane + 1)) % len(stone_tones)]
            # Vertical limestone side face (prominent at 40°) + top floating boulder deck
            parts.append(
                f'<ellipse cx="{_fmt(sx + proj["shadow_dx"] * 0.25 * sc)}" cy="{_fmt(sy_pt + rock_h + 2.2 * sc)}" '
                f'rx="{_fmt(rx * 1.04)}" ry="{_fmt(ry * 1.04)}" fill="{OCEAN_DEEP}" opacity="0.34"/>'
                f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy_pt + rock_h)}" '
                f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="{SANDSTONE_SHADE}" stroke="{INK}" stroke-width="{_fmt(1.1 * sc)}"/>'
                f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy_pt)}" '
                f'rx="{_fmt(rx)}" ry="{_fmt(ry)}" fill="{col}" stroke="{INK}" stroke-width="{_fmt(1.15 * sc)}"/>'
                f'<ellipse cx="{_fmt(sx - rx * 0.22)}" cy="{_fmt(sy_pt - ry * 0.22)}" '
                f'rx="{_fmt(rx * 0.42)}" ry="{_fmt(ry * 0.36)}" fill="{IVORY}" opacity="0.62"/>'
            )

    # Golden sunlit surf foam crests breaking right against the limestone edges
    for k in range(10):
        t = 0.08 + k * 0.085
        bx, by, sc = _bridge_pt(t)
        side = -1.0 if k % 2 == 0 else 1.0
        pulse = math.sin(phase * math.tau * 2.0 + k * 1.1) * 4.5 * sc
        fx = bx - 0.40 * side * (48.0 * sc + pulse)
        fy = by - 0.92 * sy * side * (46.0 * sc + pulse)
        parts.append(
            f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy)}" rx="{_fmt(15.0 * sc)}" ry="{_fmt(5.5 * sc * sy)}" '
            f'fill="{GOLD_SHEEN}" opacity="0.58"/>'
        )

    # 6. Tiny Foreshortened Vanara Builders Along the Floating Causeway
    vanara_stations = [
        (0.14, -0.35, True, 1.08), (0.20, 0.28, True, 1.04), (0.27, -0.15, True, 1.00),
        (0.34, 0.34, True, 0.96), (0.41, -0.26, True, 0.92), (0.48, 0.18, False, 0.90),
        (0.55, -0.22, True, 0.86), (0.62, 0.24, True, 0.82), (0.69, -0.12, True, 0.78),
        (0.75, 0.22, False, 0.74), (0.81, -0.18, True, 0.70), (0.87, 0.14, False, 0.66),
    ]
    for idx, (st_t, lane_f, has_stone, v_sc) in enumerate(reversed(vanara_stations)):
        t_anim = _clamp(st_t + math.sin(phase * math.tau + idx * 0.8) * 0.018, 0.08, 0.92)
        bx, by, sc = _bridge_pt(t_anim)
        vx = bx - 0.40 * lane_f * 26.0 * sc
        vy = by - 0.92 * sy * lane_f * 22.0 * sc - 2.0 * sc
        parts.append(
            _vanara_builder(
                vx, vy, phase, float(idx + 1), proj,
                carrying_stone=has_stone, scale=v_sc * (1.12 + 0.22 * sc),
            )
        )

    # 7. Rameswaram Sacred Shore Headland & Coastal Shiva Shrine (Lower-Left)
    rm_y = _proj_y(612.0, proj)
    parts.append(
        f'<path d="M -15,{_fmt(rm_y - 108 * sy)} Q 168,{_fmt(rm_y - 98 * sy)} 256,{_fmt(rm_y - 10 * sy)} '
        f'Q 325,{_fmt(rm_y + 78 * sy)} 348,735 L -15,735 Z" '
        f'fill="url(#{u}_headland)" stroke="{INK}" stroke-width="2.6"/>'
    )
    parts.append(
        _mandapa_hall(
            26, 548, 108, 54,
            wall_h=16.0, roof_col=SANDSTONE_LIGHT, wall_col=SANDSTONE_MID, shade_col=SANDSTONE_SHADE,
            inner_col=CREAM, colonnade=True, stepped_roof=True,
            flagstone_grid=True, shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    parts.append(
        _shikhara_spire(
            138, _proj_y(584, proj), 1.12,
            base_col=SANDSTONE_LIGHT, mid_col=GOLD_BRIGHT, shade_col=SANDSTONE_SHADE, deep_col=BRONZE,
            flag_phase=phase, with_flag=True, flag_col=SAFFRON,
            shadow_op=tod_prof["shadow_opacity"], pitch_proj=proj,
        )
    )
    for tx, ty, tr, sd in [(58, 646, 22, 1), (192, 658, 20, 2), (244, 672, 18, 3)]:
        parts.append(_tree_cluster(tx, _proj_y(ty, proj), tr, with_blossoms=(sd == 2), seed=sd))

    parts.append(f'<rect x="0" y="0" width="1280" height="720" fill="url(#{u}_setu_sun)"/>')
    parts.append(_drifting_birds(phase, 640, 148, count=6, col=INK_SOFT))
    parts.append(_drifting_clouds(phase, tod_prof, seed_offset=0.58, pitch_proj=proj))
    return defs, "\n".join(parts)


# ---------------------------------------------------------------------------
# Public Entry Point
# ---------------------------------------------------------------------------

def list_sacred_cities() -> List[str]:
    """Return all supported sacred city identifiers."""
    return list(SACRED_CITIES)


def birdseye_city_frame(
    city: str = "golden_lanka_island",
    phase: float = 0.5,
    time_of_day: str = "golden_hour",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    camera_pitch_deg: float = 50.0,
    pitch_sweep: Optional[Tuple[float, float]] = None,
    include_procession: bool = False,
    aerial_flyover: Optional[str] = None,
) -> str:
    """Render a complete, standalone warm-crayon pitch-aware sacred city SVG frame.

    Parameters
    ----------
    city:
        One of ``"golden_lanka_island"``, ``"ayodhya_sarayu_ghats"``,
        ``"dwarka_sea_fortress"``, ``"kashi_aarti_riverfront"``,
        ``"kailash_sacred_peak"``, ``"indraprastha_maya_palace"``,
        ``"kurukshetra_sacred_plain"``, ``"kashi_ghat_aarti"``,
        or ``"rama_setu_bridge"`` (short aliases are also accepted).
    phase:
        Cyclic animation phase in ``[0.0, 1.0)`` driving water ripples, surf
        foam, diya flicker, drifting Ganga lamps, birds, flags, processions,
        aerial flyovers, and clouds.
    time_of_day:
        One of ``"golden_hour"``, ``"dawn"``, ``"noon"``, ``"dusk"``,
        or ``"moonlit"``.
    width, height:
        Target SVG viewport dimensions in pixels (NaN/Inf/non-positive safe).
    uid:
        Optional unique ID prefix for all internal SVG definitions so multiple
        frames can be embedded in the same document with zero duplicate IDs.
    camera_pitch_deg:
        Camera downward pitch angle in degrees (``40.0`` elevated high-angle to
        ``60.0`` steep bird's-eye; clamped to ``[25.0, 75.0]``, NaN/Inf safe).
    pitch_sweep:
        Optional ``(start_deg, end_deg)`` tuple to smoothly oscillate camera
        pitch across ``phase`` (e.g., ``(40.0, 60.0)`` for cyclic 40° <-> 60°
        tilt motion). Overrides ``camera_pitch_deg`` when provided.
    include_procession:
        When ``True``, renders animated foreshortened marching devotees and a
        caparisoned temple elephant along the city's courtyard/ghat/avenue
        procession route with pitch-matched ground contact shadows.
    aerial_flyover:
        Optional ``"pushpaka_vimana"`` or ``"garuda"`` (or ``None``) to render
        an overhead soaring silhouette casting a smoothly gliding offset
        altitude shadow across temple courtyards and roofs.

    Returns
    -------
    str
        Complete self-contained SVG markup string.
    """
    city_key = _resolve_city(city)
    tod_key = _resolve_time_of_day(time_of_day)
    p = _safe_float(phase, 0.5) % 1.0
    w = int(round(_clamp(_safe_float(width, 1280.0), 64.0, 7680.0)))
    h = int(round(_clamp(_safe_float(height, 720.0), 64.0, 4320.0)))
    u = _sanitize_uid(uid, fallback_prefix=f"btc_{city_key[:4]}")
    tod_prof = _time_profile(tod_key)

    eff_pitch = _safe_float(camera_pitch_deg, 50.0)
    if pitch_sweep is not None and isinstance(pitch_sweep, (tuple, list)) and len(pitch_sweep) == 2:
        p0 = _clamp(_safe_float(pitch_sweep[0], 40.0), 25.0, 75.0)
        p1 = _clamp(_safe_float(pitch_sweep[1], 60.0), 25.0, 75.0)
        blend = 0.5 - 0.5 * math.cos(p * math.tau)
        eff_pitch = p0 + (p1 - p0) * blend
    proj = pitch_projection(eff_pitch)

    if city_key == "ayodhya_sarayu_ghats":
        city_defs, city_body = _render_ayodhya_sarayu(u, p, tod_prof, proj)
    elif city_key == "dwarka_sea_fortress":
        city_defs, city_body = _render_dwarka_sea_fortress(u, p, tod_prof, proj)
    elif city_key == "kashi_aarti_riverfront":
        city_defs, city_body = _render_kashi_aarti_riverfront(u, p, tod_prof, proj)
    elif city_key == "kailash_sacred_peak":
        city_defs, city_body = _render_kailash_sacred_peak(u, p, tod_prof, proj)
    elif city_key == "indraprastha_maya_palace":
        city_defs, city_body = _render_indraprastha_maya_palace(u, p, tod_prof, proj)
    elif city_key == "kurukshetra_sacred_plain":
        city_defs, city_body = _render_kurukshetra_sacred_plain(u, p, tod_prof, proj)
    elif city_key == "kashi_ghat_aarti":
        city_defs, city_body = _render_kashi_ghat_aarti(u, p, tod_prof, proj)
    elif city_key == "rama_setu_bridge":
        city_defs, city_body = _render_rama_setu_bridge(u, p, tod_prof, proj)
    else:
        city_defs, city_body = _render_golden_lanka(u, p, tod_prof, proj)

    living_layers: List[str] = []
    if include_procession:
        route = _CITY_PROCESSION_ROUTES.get(city_key, _CITY_PROCESSION_ROUTES["golden_lanka_island"])
        living_layers.append(
            render_courtyard_procession(
                route,
                phase=p,
                pitch_proj=proj,
                num_devotees=10,
                with_elephant=(city_key != "rama_setu_bridge"),
                scale=1.0,
                seed=len(city_key),
            )
        )
    flyover_kind = _resolve_aerial_flyover(aerial_flyover)
    if flyover_kind is not None:
        living_layers.append(
            render_aerial_flyover(
                flyover_kind,
                phase=p,
                tod_prof=tod_prof,
                pitch_proj=proj,
                scale=1.05,
            )
        )

    common_defs = _shared_defs(u, tod_prof)
    clip_def = f'<clipPath id="{u}_clip"><rect x="0" y="0" width="1280" height="720"/></clipPath>'

    # Time-of-day atmospheric color wash + warm grainy Shin-chan paper overlay + vellum frame
    atmos_overlay = (
        f'<rect x="0" y="0" width="1280" height="720" '
        f'fill="{tod_prof["wash_color"]}" opacity="{_fmt(tod_prof["wash_opacity"])}"/>'
        f'<rect x="0" y="0" width="1280" height="720" '
        f'fill="{PARCHMENT}" filter="url(#{u}_paper)" opacity="0.16"/>'
        f'<rect x="5" y="5" width="1270" height="710" rx="10" '
        f'fill="none" stroke="{VELLUM_EDGE}" stroke-width="3.0" opacity="0.56"/>'
    )

    living_markup = ("\n" + "\n".join(living_layers)) if living_layers else ""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 1280 720" width="{w}" height="{h}" '
        f'preserveAspectRatio="xMidYMid slice">\n'
        f'<defs>\n{common_defs}\n{clip_def}\n{city_defs}\n</defs>\n'
        f'<g id="{u}_root" clip-path="url(#{u}_clip)">\n'
        f'{city_body}{living_markup}\n'
        f'{atmos_overlay}\n'
        f'</g>\n'
        f'</svg>'
    )
    return svg


__all__ = [
    "SACRED_CITIES",
    "AERIAL_FLYOVER_PRESETS",
    "TIME_OF_DAY_PRESETS",
    "USAGE_NOTES",
    "pitch_projection",
    "list_sacred_cities",
    "render_courtyard_procession",
    "render_aerial_flyover",
    "birdseye_city_frame",
]
