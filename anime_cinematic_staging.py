"""Anime Cinematic Staging, Shot-Reverse-Shot & Spatial Depth Blocking Module.

Implements researched theatrical anime staging principles (Ghibli / Kyoto
Animation / MAPPA / Shin-chan theatrical) in the warm grainy Shin-chan crayon
aesthetic:
- 180-degree rule & converging eye-line continuity across shot-reverse-shot.
- Depth-layered over-the-shoulder (OTS) staging with breathing warm sepia-ink
  foreground silhouette (0.20-0.28 frame edge), warm-gold rim lighting, and
  golden-ratio speaker placement (>= 58% unobstructed face-clear safe zone).
- Scale-by-depth perspective blocking for 2-shot, 3-shot, confrontation,
  low-to-high devotional Darshan, and match-cut silhouette bridge layouts,
  computing consistent ground-plane Y, foreshortened scale, painter's z-order,
  and warm-parchment aerial-haze fade per depth slot.
"""

from __future__ import annotations

from dataclasses import dataclass
import colorsys
import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    import crayon_human as _crayon_human
except Exception:  # pragma: no cover - fallback when imported standalone
    _crayon_human = None


KIT_VERSION = "62.0.0"
SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

# Warm grainy Shin-chan crayon palette (zero pure black, zero pure white,
# zero neon RGB, zero cold cyan).
STAGING_PALETTE: Dict[str, str] = {
    "parchment_bg": "#f4ead6",
    "parchment_warm": "#f2e3c6",
    "parchment_cream": "#f7efe0",
    "sky_top": "#e5ca9f",
    "sky_mid": "#f0d7b0",
    "sky_horizon": "#f6e5c8",
    "dusk_amber": "#e2a862",
    "saffron_glow": "#f2b84b",
    "gold_rim": "#f2b84b",
    "gold_highlight": "#f5d07a",
    "terracotta": "#c76c3a",
    "vermilion_warm": "#b54b2c",
    "earth_near": "#b5885c",
    "earth_mid": "#c9a075",
    "earth_far": "#dcc29e",
    "sandstone_light": "#d8b384",
    "sandstone_mid": "#b3885b",
    "sandstone_dark": "#87603d",
    "foliage_olive": "#748352",
    "foliage_deep": "#52603b",
    "hill_far": "#c9ad8a",
    "hill_mid": "#b18e67",
    "sepia_ink": "#2d1f16",
    "sepia_mid": "#4a3425",
    "sepia_soft": "#6c4f3b",
    "contact_shadow": "#3c291d",
    "aerial_haze": "#efe0c4",
    "petal_marigold": "#e39537",
}

_UID_COUNTER = itertools.count(1)
_HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})$")
_ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')
_URL_REF_RE = re.compile(r'url\(#([^)]+)\)')
_HREF_REF_RE = re.compile(r'((?:xlink:)?href="#)([^"]+)"')


# ---------------------------------------------------------------------------
# Numeric, Color & SVG Safety Helpers
# ---------------------------------------------------------------------------

def _safe_float(
    val: Any,
    default: float,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    try:
        x = float(val)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(x):
        return float(default)
    if lo is not None and x < lo:
        x = lo
    if hi is not None and x > hi:
        x = hi
    return x


def _safe_dim(val: Any, default: float) -> float:
    return _safe_float(val, default, lo=64.0, hi=8192.0)


def _safe_phase(val: Any, default: float = 0.5) -> float:
    x = _safe_float(val, default)
    return x % 1.0


def _fmt(val: float) -> str:
    v = _safe_float(val, 0.0)
    if abs(v) < 1e-6:
        v = 0.0
    s = f"{v:.2f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s or "0"


def _make_uid(uid: Optional[str], prefix: str = "acs") -> str:
    if uid is not None and str(uid).strip():
        cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
        if cleaned and cleaned[0].isdigit():
            cleaned = f"{prefix}_{cleaned}"
        return cleaned
    return f"{prefix}_{next(_UID_COUNTER)}"


def _norm_view(view: Optional[str], default: str = "3/4") -> str:
    if not view:
        return default
    v = str(view).strip().lower()
    if v in ("front", "f", "frontal"):
        return "front"
    if v in ("side", "profile", "s"):
        return "side"
    if v in ("3/4", "3q", "three_quarter", "three-quarter", "quarter"):
        return "3/4"
    return default


def _sanitize_hex(value: Any, fallback: str) -> str:
    """Validate hex color and reject pure black, pure white, neon, or cold cyan."""
    if not isinstance(value, str):
        return fallback
    raw = value.strip()
    m = _HEX_RE.match(raw)
    if not m:
        return fallback
    hex_body = m.group(1).lower()
    r = int(hex_body[0:2], 16)
    g = int(hex_body[2:4], 16)
    b = int(hex_body[4:6], 16)
    # Reject pure black or pure white
    if (r == 0 and g == 0 and b == 0) or (r == 255 and g == 255 and b == 255):
        return fallback
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    # Reject neon RGB
    if s > 0.92 and v > 0.95:
        return fallback
    # Reject cold cyan (175-205 deg, S > 0.55)
    if 175.0 <= h_deg <= 205.0 and s > 0.55:
        return fallback
    return f"#{hex_body}"


def _scope_svg_ids(svg_fragment: str, prefix: str, preserve_ids: Tuple[str, ...] = ("crayon",)) -> str:
    """Prefix internal SVG IDs in a character fragment to prevent duplicate IDs."""
    if not svg_fragment:
        return ""
    found_ids = set(_ID_ATTR_RE.findall(svg_fragment))
    to_rename = {i for i in found_ids if i not in preserve_ids}
    if not to_rename:
        return svg_fragment

    def _rep_id(match: re.Match[str]) -> str:
        old = match.group(1)
        if old in to_rename:
            return f'id="{prefix}_{old}"'
        return match.group(0)

    def _rep_url(match: re.Match[str]) -> str:
        old = match.group(1)
        if old in to_rename:
            return f"url(#{prefix}_{old})"
        return match.group(0)

    def _rep_href(match: re.Match[str]) -> str:
        lead, old = match.group(1), match.group(2)
        if old in to_rename:
            return f'{lead}{prefix}_{old}"'
        return match.group(0)

    out = _ID_ATTR_RE.sub(_rep_id, svg_fragment)
    out = _URL_REF_RE.sub(_rep_url, out)
    out = _HREF_REF_RE.sub(_rep_href, out)
    return out


# ---------------------------------------------------------------------------
# Typed Staging Preset Specifications & Extensible Registry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ActorSlotSpec:
    """Spatial blocking slot for a single actor or silhouette in a stage preset."""

    role: str
    x_norm: float
    depth_t: float
    scale_mult: float
    z_order: int
    facing: int
    eye_line_deg: float
    default_view: str = "3/4"
    is_ots_silhouette: bool = False
    y_offset_norm: float = 0.0


@dataclass(frozen=True)
class StagingPresetSpec:
    """Immutable specification for a cinematic anime staging preset."""

    name: str
    layout_kind: str
    description: str
    horizon_y_norm: float
    ground_near_y_norm: float
    ground_far_y_norm: float
    focal_x_norm: float
    focal_y_norm: float
    ots_side: Optional[str]
    ots_edge_width_norm: float
    safe_face_clear_min: float
    haze_max_alpha: float
    backdrop_style: str
    slots: Tuple[ActorSlotSpec, ...]
    recommended_views: Tuple[str, ...] = ("3/4", "front", "side")
    recommended_sfx: Tuple[str, ...] = ("petal_wind_chime",)


STAGING_PRESETS: Dict[str, StagingPresetSpec] = {
    "over_the_shoulder_dialogue": StagingPresetSpec(
        name="over_the_shoulder_dialogue",
        layout_kind="ots_dialogue",
        description=(
            "180-degree shot-reverse-shot dialogue staging: breathing warm sepia-ink "
            "foreground listener silhouette frames the in-focus speaker in the "
            "golden-ratio third with >= 58% unobstructed face-clear safe zone."
        ),
        horizon_y_norm=0.46,
        ground_near_y_norm=0.92,
        ground_far_y_norm=0.73,
        focal_x_norm=0.63,
        focal_y_norm=0.41,
        ots_side="left",
        ots_edge_width_norm=0.24,
        safe_face_clear_min=0.66,
        haze_max_alpha=0.14,
        backdrop_style="ashram_courtyard",
        slots=(
            ActorSlotSpec(
                role="speaker",
                x_norm=0.63,
                depth_t=0.38,
                scale_mult=1.22,
                z_order=20,
                facing=-1,
                eye_line_deg=176.0,
                default_view="3/4",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="listener_ots",
                x_norm=0.14,
                depth_t=0.0,
                scale_mult=1.42,
                z_order=40,
                facing=1,
                eye_line_deg=-4.0,
                default_view="side",
                is_ots_silhouette=True,
            ),
        ),
        recommended_views=("3/4", "side", "front"),
        recommended_sfx=("petal_wind_chime", "page_turn_rustle"),
    ),
    "heroic_confrontation_2shot": StagingPresetSpec(
        name="heroic_confrontation_2shot",
        layout_kind="2-shot",
        description=(
            "Diagonal standoff 2-shot with strong depth foreshortening: foreground "
            "protagonist at near-left plane confronts midground rival at far-right "
            "plane across warm sunset aerial haze with converging eye-lines."
        ),
        horizon_y_norm=0.44,
        ground_near_y_norm=0.90,
        ground_far_y_norm=0.72,
        focal_x_norm=0.52,
        focal_y_norm=0.48,
        ots_side=None,
        ots_edge_width_norm=0.0,
        safe_face_clear_min=0.72,
        haze_max_alpha=0.18,
        backdrop_style="battle_terrace",
        slots=(
            ActorSlotSpec(
                role="listener",
                x_norm=0.72,
                depth_t=0.76,
                scale_mult=0.98,
                z_order=15,
                facing=-1,
                eye_line_deg=174.0,
                default_view="3/4",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="speaker",
                x_norm=0.27,
                depth_t=0.16,
                scale_mult=1.02,
                z_order=30,
                facing=1,
                eye_line_deg=-6.0,
                default_view="3/4",
                is_ots_silhouette=False,
            ),
        ),
        recommended_views=("3/4", "side", "front"),
        recommended_sfx=("impact_thunder_thump", "blade_slash_whoosh"),
    ),
    "council_triangle_3shot": StagingPresetSpec(
        name="council_triangle_3shot",
        layout_kind="3-shot",
        description=(
            "Classical Kurosawa/Ghibli triangular 3-actor depth pyramid inside a "
            "pillared sabha: central elevated arbiter in depth slot 2 flanked by "
            "midground left counsel and foreground right advocate."
        ),
        horizon_y_norm=0.42,
        ground_near_y_norm=0.91,
        ground_far_y_norm=0.70,
        focal_x_norm=0.50,
        focal_y_norm=0.44,
        ots_side=None,
        ots_edge_width_norm=0.0,
        safe_face_clear_min=0.68,
        haze_max_alpha=0.20,
        backdrop_style="royal_sabha",
        slots=(
            ActorSlotSpec(
                role="third_actor",
                x_norm=0.50,
                depth_t=0.84,
                scale_mult=1.04,
                z_order=10,
                facing=1,
                eye_line_deg=6.0,
                default_view="front",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="speaker",
                x_norm=0.23,
                depth_t=0.44,
                scale_mult=1.00,
                z_order=20,
                facing=1,
                eye_line_deg=-3.0,
                default_view="3/4",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="listener",
                x_norm=0.77,
                depth_t=0.14,
                scale_mult=0.96,
                z_order=30,
                facing=-1,
                eye_line_deg=175.0,
                default_view="3/4",
                is_ots_silhouette=False,
            ),
        ),
        recommended_views=("3/4", "front", "side"),
        recommended_sfx=("temple_bell_ghanta", "petal_wind_chime"),
    ),
    "devotional_darshan_vertical": StagingPresetSpec(
        name="devotional_darshan_vertical",
        layout_kind="devotional_darshan_low_to_high",
        description=(
            "Low-to-high devotional Darshan staging: low temple horizon elevates the "
            "luminous deity on a warm sandstone dais in upper-center while the "
            "foreground devotee gazes upward along a reverent ascending eye-line."
        ),
        horizon_y_norm=0.64,
        ground_near_y_norm=0.94,
        ground_far_y_norm=0.78,
        focal_x_norm=0.58,
        focal_y_norm=0.34,
        ots_side=None,
        ots_edge_width_norm=0.0,
        safe_face_clear_min=0.74,
        haze_max_alpha=0.12,
        backdrop_style="temple_sanctum",
        slots=(
            ActorSlotSpec(
                role="speaker",
                x_norm=0.58,
                depth_t=0.52,
                scale_mult=1.22,
                z_order=20,
                facing=-1,
                eye_line_deg=158.0,
                default_view="front",
                is_ots_silhouette=False,
                y_offset_norm=-0.10,
            ),
            ActorSlotSpec(
                role="listener",
                x_norm=0.23,
                depth_t=0.12,
                scale_mult=0.88,
                z_order=35,
                facing=1,
                eye_line_deg=-24.0,
                default_view="3/4",
                is_ots_silhouette=False,
                y_offset_norm=0.03,
            ),
        ),
        recommended_views=("front", "3/4", "side"),
        recommended_sfx=("temple_bell_ghanta", "shankha_conch_blow"),
    ),
    "match_cut_silhouette_bridge": StagingPresetSpec(
        name="match_cut_silhouette_bridge",
        layout_kind="match_cut_bridge",
        description=(
            "Theatrical anime match-cut silhouette bridge: a bold warm-sepia arch "
            "divides near and far depth planes, centering the backlit hero while "
            "a depth-faded companion echoes across the golden parchment horizon."
        ),
        horizon_y_norm=0.48,
        ground_near_y_norm=0.90,
        ground_far_y_norm=0.72,
        focal_x_norm=0.44,
        focal_y_norm=0.46,
        ots_side="right",
        ots_edge_width_norm=0.22,
        safe_face_clear_min=0.64,
        haze_max_alpha=0.22,
        backdrop_style="twilight_bridge",
        slots=(
            ActorSlotSpec(
                role="listener",
                x_norm=0.72,
                depth_t=0.86,
                scale_mult=0.92,
                z_order=12,
                facing=-1,
                eye_line_deg=178.0,
                default_view="side",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="speaker",
                x_norm=0.42,
                depth_t=0.24,
                scale_mult=1.04,
                z_order=25,
                facing=1,
                eye_line_deg=-2.0,
                default_view="side",
                is_ots_silhouette=False,
            ),
            ActorSlotSpec(
                role="listener_ots",
                x_norm=0.88,
                depth_t=0.0,
                scale_mult=1.35,
                z_order=42,
                facing=-1,
                eye_line_deg=180.0,
                default_view="side",
                is_ots_silhouette=True,
            ),
        ),
        recommended_views=("side", "3/4", "front"),
        recommended_sfx=("scroll_unroll", "petal_wind_chime"),
    ),
}


def register_staging_preset(
    name: str,
    spec: StagingPresetSpec,
    overwrite: bool = False,
) -> StagingPresetSpec:
    """Register a custom StagingPresetSpec in STAGING_PRESETS."""
    key = str(name).strip()
    if not key:
        raise ValueError("Preset name must be a non-empty string.")
    if not isinstance(spec, StagingPresetSpec):
        raise TypeError("spec must be an instance of StagingPresetSpec.")
    if key in STAGING_PRESETS and not overwrite:
        raise ValueError(
            f"Staging preset '{key}' already exists. Pass overwrite=True to replace."
        )
    STAGING_PRESETS[key] = spec
    return spec


def unregister_staging_preset(name: str) -> bool:
    """Remove a preset from STAGING_PRESETS. Returns True if removed."""
    key = str(name).strip()
    if key in STAGING_PRESETS:
        del STAGING_PRESETS[key]
        return True
    return False


def list_staging_presets() -> List[str]:
    """Return sorted list of registered staging preset names."""
    return sorted(STAGING_PRESETS.keys())


def get_staging_preset(name: str) -> StagingPresetSpec:
    """Fetch a registered StagingPresetSpec by name."""
    key = str(name).strip()
    if key not in STAGING_PRESETS:
        raise KeyError(
            f"Unknown staging preset '{key}'. Available: {', '.join(list_staging_presets())}"
        )
    return STAGING_PRESETS[key]


# ---------------------------------------------------------------------------
# Core Function 1: Perspective Depth Blocking & 180-Degree Continuity Math
# ---------------------------------------------------------------------------

def _mirror_eye_line_deg(deg: float) -> float:
    """Mirror a horizontal gaze vector cleanly across the vertical screen axis."""
    # Map angle theta -> (180 - theta) normalized into [-180, 180]
    mirrored = 180.0 - deg
    while mirrored > 180.0:
        mirrored -= 360.0
    while mirrored < -180.0:
        mirrored += 360.0
    return mirrored


def compute_stage_blocking(
    preset: str = "over_the_shoulder_dialogue",
    width: int = 1280,
    height: int = 720,
    t: float = 0.5,
    reverse: bool = False,
) -> Dict[str, Any]:
    """Compute mathematically consistent spatial depth blocking for all actor slots.

    Returns exact ``(x, y, scale, z_order, haze_alpha, facing, eye_line_deg)``
    per actor slot plus ``camera_focal_point``, ``horizon_y``, ``ground_near_y``,
    ``ground_far_y``, ``ots_side``, ``safe_face_clear_ratio``, and
    ``eye_line_convergence``.

    When ``reverse=True``, flips to the complementary 180-degree camera angle
    (preserving left/right screen-axis continuity and converging eye-line vectors).
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    t_safe = _safe_phase(t, 0.5)
    rev = bool(reverse)

    key = str(preset).strip() if preset else "over_the_shoulder_dialogue"
    spec = STAGING_PRESETS.get(key) or STAGING_PRESETS["over_the_shoulder_dialogue"]

    horizon_y = h * spec.horizon_y_norm
    ground_near_y = h * spec.ground_near_y_norm
    ground_far_y = h * spec.ground_far_y_norm
    near_span = max(24.0, ground_near_y - horizon_y)

    # Subtle handheld anime breathing & gentle dolly sway
    sway_x = math.sin(t_safe * math.tau) * (w * 0.0055)
    breath_y = math.sin(t_safe * math.tau + 0.4) * (h * 0.0028)

    focal_x_norm = (1.0 - spec.focal_x_norm) if rev else spec.focal_x_norm
    focal_x = w * focal_x_norm + sway_x * 0.35
    focal_y = h * spec.focal_y_norm + breath_y * 0.40

    ots_side: Optional[str] = spec.ots_side
    if ots_side is not None and rev:
        ots_side = "right" if ots_side == "left" else "left"

    base_figure_scale = 0.285 * (h / 720.0)
    actors: Dict[str, Dict[str, Any]] = {}

    for slot in spec.slots:
        depth = _safe_float(slot.depth_t, 0.5, lo=0.0, hi=1.0)
        # Perspective ground-plane interpolation: depth=0 is near camera, depth=1 is far
        ground_y = ground_near_y + (ground_far_y - ground_near_y) * depth
        # True perspective foreshortening ratio relative to horizon line
        persp_ratio = max(0.32, (ground_y - horizon_y) / near_span)
        actor_scale = base_figure_scale * persp_ratio * slot.scale_mult

        x_norm = (1.0 - slot.x_norm) if rev else slot.x_norm
        # Depth-weighted parallax shift (near actors move slightly more than far actors)
        parallax_mult = 1.0 - 0.65 * depth
        ax = w * x_norm + sway_x * parallax_mult
        ay = ground_y + (slot.y_offset_norm * h) + (breath_y * (1.0 - 0.5 * depth))

        facing = -slot.facing if rev else slot.facing
        eye_line = _mirror_eye_line_deg(slot.eye_line_deg) if rev else slot.eye_line_deg
        haze_alpha = round(depth * spec.haze_max_alpha, 4)

        actors[slot.role] = {
            "x": round(ax, 2),
            "y": round(ay, 2),
            "scale": round(actor_scale, 4),
            "z_order": int(slot.z_order),
            "haze_alpha": haze_alpha,
            "facing": int(facing),
            "eye_line_deg": round(eye_line, 2),
            "depth_t": round(depth, 3),
            "view": slot.default_view,
            "is_ots_silhouette": bool(slot.is_ots_silhouette),
        }

    # Unobstructed face-clear safe zone ratio (guaranteed >= 0.58)
    edge_occluded = spec.ots_edge_width_norm if ots_side else 0.0
    safe_face_clear = round(max(spec.safe_face_clear_min, 1.0 - edge_occluded - 0.06), 3)

    return {
        "preset": spec.name,
        "layout_kind": spec.layout_kind,
        "width": int(round(w)),
        "height": int(round(h)),
        "t": round(t_safe, 4),
        "reverse": rev,
        "horizon_y": round(horizon_y, 2),
        "ground_near_y": round(ground_near_y, 2),
        "ground_far_y": round(ground_far_y, 2),
        "camera_focal_point": {
            "x": round(focal_x, 2),
            "y": round(focal_y, 2),
        },
        "ots_side": ots_side,
        "ots_edge_width_norm": round(edge_occluded, 3),
        "axis_180_side": "reverse_B" if rev else "primary_A",
        "safe_face_clear_ratio": safe_face_clear,
        "eye_line_convergence": {
            "x": round(focal_x, 2),
            "y": round(focal_y, 2),
        },
        "actors": actors,
    }


# ---------------------------------------------------------------------------
# Core Function 2: Depth-Layered Over-the-Shoulder (OTS) Foreground Silhouette
# ---------------------------------------------------------------------------

def render_ots_foreground_shoulder_svg(
    width: int = 1280,
    height: int = 720,
    side: str = "left",
    t: float = 0.5,
    rim_hex: str = "#f2b84b",
    silhouette_hex: str = "#2d1f16",
    uid: Optional[str] = None,
) -> str:
    """Render a breathing, warm-gold rim-lit OTS foreground listener silhouette.

    Occupies strictly 0.20-0.28 of the left or right frame edge so the in-focus
    speaker enjoys >= 58% unobstructed face-clear safe zone. Uses warm sepia-ink
    and warm-gold rim light with zero pure black and automatic unique SVG IDs.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    t_safe = _safe_phase(t, 0.5)
    u = _make_uid(uid, "ots")
    sc = min(w, h) / 720.0

    side_norm = "right" if str(side).strip().lower() == "right" else "left"
    rim_col = _sanitize_hex(rim_hex, STAGING_PALETTE["gold_rim"])
    sil_col = _sanitize_hex(silhouette_hex, STAGING_PALETTE["sepia_ink"])
    mid_col = STAGING_PALETTE["sepia_mid"]
    highlight_col = STAGING_PALETTE["gold_highlight"]

    # Organic breathing micro-motion: chest rise/fall + gentle head-nod tilt
    breath_y = math.sin(t_safe * math.tau) * 5.5 * sc
    head_nod = math.sin(t_safe * math.tau - 0.65) * 1.15

    # Geometry authored in left-edge space occupying ~0.245 of frame width (within 0.20-0.28)
    edge_w = w * 0.248
    # Head & hair bun profile near left edge
    hx = edge_w * 0.44
    hy = h * 0.435 + breath_y * 0.85
    head_rx = edge_w * 0.36
    head_ry = h * 0.165

    # Shoulder & upper torso drape curve extending smoothly to bottom-left corner
    sh_top_x = edge_w * 0.66
    sh_top_y = h * 0.595 + breath_y
    sh_outer_x = edge_w * 0.98
    sh_mid_y = h * 0.78 + breath_y * 0.7
    sh_base_x = edge_w * 1.04
    sh_base_y = h + 16.0 * sc

    shoulder_path = (
        f"M {_fmt(-18.0 * sc)},{_fmt(sh_base_y)} "
        f"L {_fmt(-18.0 * sc)},{_fmt(h * 0.54 + breath_y)} "
        f"C {_fmt(edge_w * 0.24)},{_fmt(h * 0.52 + breath_y)} "
        f"{_fmt(sh_top_x * 0.82)},{_fmt(sh_top_y - 12.0 * sc)} "
        f"{_fmt(sh_top_x)},{_fmt(sh_top_y)} "
        f"C {_fmt(edge_w * 0.86)},{_fmt(h * 0.645 + breath_y)} "
        f"{_fmt(sh_outer_x)},{_fmt(sh_mid_y)} "
        f"{_fmt(sh_base_x)},{_fmt(sh_base_y)} Z"
    )

    # Inner rim-light curve along head + shoulder edge facing the speaker
    rim_shoulder_path = (
        f"M {_fmt(hx + head_rx * 0.68)},{_fmt(hy - head_ry * 0.78)} "
        f"C {_fmt(hx + head_rx * 1.06)},{_fmt(hy - head_ry * 0.22)} "
        f"{_fmt(hx + head_rx * 0.96)},{_fmt(hy + head_ry * 0.62)} "
        f"{_fmt(sh_top_x * 0.88)},{_fmt(sh_top_y - 6.0 * sc)} "
        f"C {_fmt(edge_w * 0.84)},{_fmt(h * 0.64 + breath_y)} "
        f"{_fmt(sh_outer_x)},{_fmt(sh_mid_y)} "
        f"{_fmt(sh_base_x - 3.0 * sc)},{_fmt(h + 6.0 * sc)}"
    )

    # Subtle angavastra / shawl drape fold across the shoulder
    drape_path = (
        f"M {_fmt(-10.0 * sc)},{_fmt(h * 0.69 + breath_y)} "
        f"Q {_fmt(edge_w * 0.42)},{_fmt(h * 0.73 + breath_y * 0.8)} "
        f"{_fmt(edge_w * 0.88)},{_fmt(h * 0.89 + breath_y * 0.5)}"
    )

    # Traditional topknot / hair silhouette accent
    bun_cx = hx - head_rx * 0.42
    bun_cy = hy - head_ry * 0.86
    bun_rx = head_rx * 0.42
    bun_ry = head_ry * 0.34

    mirror_attr = f' transform="translate({_fmt(w)},0) scale(-1,1)"' if side_norm == "right" else ""
    nod_transform = f"rotate({_fmt(head_nod)} {_fmt(hx)} {_fmt(hy + head_ry * 0.7)})"

    return (
        f'<g id="{u}_ots_group" data-ots-side="{side_norm}"{mirror_attr}>'
        f"<defs>"
        f'<filter id="{u}_soft" x="-15%" y="-15%" width="130%" height="130%">'
        f'<feGaussianBlur stdDeviation="{_fmt(2.8 * sc)}"/>'
        f"</filter>"
        f'<filter id="{u}_rim_glow" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feGaussianBlur stdDeviation="{_fmt(4.6 * sc)}"/>'
        f"</filter>"
        f'<linearGradient id="{u}_sil_grad" x1="0" y1="0" x2="1" y2="0.2">'
        f'<stop offset="0%" stop-color="{sil_col}" stop-opacity="0.95"/>'
        f'<stop offset="76%" stop-color="{mid_col}" stop-opacity="0.90"/>'
        f'<stop offset="100%" stop-color="{rim_col}" stop-opacity="0.42"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u}_rim_grad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{highlight_col}" stop-opacity="0.92"/>'
        f'<stop offset="55%" stop-color="{rim_col}" stop-opacity="0.86"/>'
        f'<stop offset="100%" stop-color="{rim_col}" stop-opacity="0.30"/>'
        f"</linearGradient>"
        f"</defs>"
        # Outer warm-gold atmospheric halo behind the shoulder rim
        f'<path d="{rim_shoulder_path}" fill="none" stroke="{rim_col}" '
        f'stroke-width="{_fmt(13.0 * sc)}" stroke-linecap="round" '
        f'opacity="0.34" filter="url(#{u}_rim_glow)"/>'
        # Soft out-of-focus foreground silhouette body + head
        f'<g filter="url(#{u}_soft)">'
        f'<path d="{shoulder_path}" fill="url(#{u}_sil_grad)"/>'
        f'<g transform="{nod_transform}">'
        # Organic neck connecting head to shoulder
        f'<rect x="{_fmt(hx - head_rx * 0.38)}" y="{_fmt(hy + head_ry * 0.52)}" '
        f'width="{_fmt(head_rx * 0.88)}" height="{_fmt(head_ry * 0.72)}" '
        f'rx="{_fmt(12.0 * sc)}" fill="{sil_col}" opacity="0.95"/>'
        # Traditional hair topknot / jatta silhouette on back of head
        f'<ellipse cx="{_fmt(bun_cx)}" cy="{_fmt(bun_cy)}" '
        f'rx="{_fmt(bun_rx)}" ry="{_fmt(bun_ry)}" fill="{sil_col}" opacity="0.95"/>'
        # Sculpted back-of-head & brow profile
        f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" '
        f'rx="{_fmt(head_rx * 0.94)}" ry="{_fmt(head_ry * 0.98)}" fill="url(#{u}_sil_grad)"/>'
        f"</g>"
        # Subtle warm cloth fold line inside silhouette
        f'<path d="{drape_path}" fill="none" stroke="{STAGING_PALETTE["sepia_soft"]}" '
        f'stroke-width="{_fmt(4.2 * sc)}" stroke-linecap="round" opacity="0.45"/>'
        f"</g>"
        # Crisp warm-gold rim light hugging inner contour
        f'<path d="{rim_shoulder_path}" fill="none" stroke="url(#{u}_rim_grad)" '
        f'stroke-width="{_fmt(4.2 * sc)}" stroke-linecap="round" opacity="0.90"/>'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Backdrop & Character Rendering Helpers
# ---------------------------------------------------------------------------

def _render_staging_backdrop(
    style: str,
    w: float,
    h: float,
    horizon_y: float,
    ground_near_y: float,
    ground_far_y: float,
    focal_x: float,
    focal_y: float,
    phase: float,
    bg_hex: str,
    uid: str,
) -> str:
    """Render warm grainy Shin-chan painterly architectural/natural backdrop."""
    sc = min(w, h) / 720.0
    drift = math.sin(phase * math.tau) * 10.0 * sc
    parts: List[str] = []

    # Sky & warm parchment gradient
    parts.append(
        f"<defs>"
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{STAGING_PALETTE["sky_top"]}"/>'
        f'<stop offset="52%" stop-color="{bg_hex}"/>'
        f'<stop offset="100%" stop-color="{STAGING_PALETTE["sky_horizon"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_ground" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{STAGING_PALETTE["earth_far"]}"/>'
        f'<stop offset="48%" stop-color="{STAGING_PALETTE["earth_mid"]}"/>'
        f'<stop offset="100%" stop-color="{STAGING_PALETTE["earth_near"]}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{uid}_sun" cx="{_fmt(focal_x / w)}" cy="{_fmt(max(0.18, focal_y / h))}" r="0.60">'
        f'<stop offset="0%" stop-color="{STAGING_PALETTE["gold_highlight"]}" stop-opacity="0.56"/>'
        f'<stop offset="48%" stop-color="{STAGING_PALETTE["saffron_glow"]}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{bg_hex}" stop-opacity="0.0"/>'
        f"</radialGradient>"
        f"</defs>"
    )

    parts.append(f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{uid}_sky)"/>')
    parts.append(f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{uid}_sun)"/>')

    # Distant painted hills / temple skyline silhouette
    hill_y = horizon_y + 18.0 * sc
    parts.append(
        f'<path d="M 0,{_fmt(hill_y)} '
        f'Q {_fmt(w * 0.18 + drift * 0.25)},{_fmt(horizon_y - 54.0 * sc)} {_fmt(w * 0.36)},{_fmt(hill_y - 6.0 * sc)} '
        f'T {_fmt(w * 0.74)},{_fmt(hill_y - 10.0 * sc)} '
        f'Q {_fmt(w * 0.90 + drift * 0.2)},{_fmt(horizon_y - 42.0 * sc)} {_fmt(w)},{_fmt(hill_y)} '
        f'L {_fmt(w)},{_fmt(h)} L 0,{_fmt(h)} Z" '
        f'fill="{STAGING_PALETTE["hill_far"]}" opacity="0.46"/>'
    )

    if style == "temple_sanctum":
        # Ascending golden Darshan sunbeams radiating from upper focal point
        for i in range(-3, 4):
            ang = math.radians(-90 + i * 16 + math.sin(phase * math.tau) * 1.8)
            rx = focal_x + math.cos(ang) * w * 0.85
            ry = focal_y + math.sin(ang) * h * 0.85
            parts.append(
                f'<line x1="{_fmt(focal_x)}" y1="{_fmt(focal_y)}" '
                f'x2="{_fmt(rx)}" y2="{_fmt(ry)}" '
                f'stroke="{STAGING_PALETTE["gold_highlight"]}" '
                f'stroke-width="{_fmt(26.0 * sc)}" opacity="0.14"/>'
            )
        # Tall warm sandstone temple pillars framing sanctum
        for px_norm in (0.08, 0.28, 0.76, 0.92):
            px = w * px_norm + drift * 0.15
            pw = 36.0 * sc
            parts.append(
                f'<rect x="{_fmt(px - pw * 0.5)}" y="0" width="{_fmt(pw)}" height="{_fmt(ground_far_y + 30.0 * sc)}" '
                f'fill="{STAGING_PALETTE["sandstone_mid"]}" opacity="0.34" '
                f'stroke="{STAGING_PALETTE["sepia_soft"]}" stroke-width="{_fmt(1.6 * sc)}" stroke-opacity="0.35"/>'
            )
    elif style in ("ashram_courtyard", "royal_sabha"):
        # Receding carved pillars with aerial perspective fade
        pillar_specs = (
            (0.10, 0.82, 42.0, 0.36),
            (0.32, 0.72, 28.0, 0.26),
            (0.68, 0.72, 28.0, 0.26),
            (0.90, 0.82, 42.0, 0.36),
        )
        for px_n, py_n, pw, op in pillar_specs:
            px = w * px_n + drift * 0.18
            py_top = h * 0.04
            py_bot = h * py_n
            parts.append(
                f'<rect x="{_fmt(px - pw * 0.5 * sc)}" y="{_fmt(py_top)}" '
                f'width="{_fmt(pw * sc)}" height="{_fmt(py_bot - py_top)}" rx="{_fmt(4.0 * sc)}" '
                f'fill="{STAGING_PALETTE["sandstone_mid"]}" opacity="{_fmt(op)}"/>'
            )
    elif style == "battle_terrace":
        # Warm dusk clouds & distant fort battlements
        parts.append(
            f'<path d="M 0,{_fmt(horizon_y + 10.0 * sc)} '
            f'L {_fmt(w * 0.22)},{_fmt(horizon_y - 24.0 * sc)} '
            f'L {_fmt(w * 0.30)},{_fmt(horizon_y - 24.0 * sc)} '
            f'L {_fmt(w * 0.34)},{_fmt(horizon_y + 2.0 * sc)} '
            f'L {_fmt(w * 0.66)},{_fmt(horizon_y + 2.0 * sc)} '
            f'L {_fmt(w * 0.72)},{_fmt(horizon_y - 32.0 * sc)} '
            f'L {_fmt(w * 0.86)},{_fmt(horizon_y - 32.0 * sc)} '
            f'L {_fmt(w)},{_fmt(horizon_y + 6.0 * sc)} '
            f'L {_fmt(w)},{_fmt(ground_far_y)} L 0,{_fmt(ground_far_y)} Z" '
            f'fill="{STAGING_PALETTE["hill_mid"]}" opacity="0.34"/>'
        )
    elif style == "twilight_bridge":
        # Graphic warm amber sun disk behind the horizon
        parts.append(
            f'<circle cx="{_fmt(w * 0.50)}" cy="{_fmt(horizon_y - 12.0 * sc)}" '
            f'r="{_fmt(118.0 * sc)}" fill="{STAGING_PALETTE["saffron_glow"]}" opacity="0.44"/>'
        )

    # Perspective ground plane from ground_far_y down to bottom of frame
    plane_top = min(ground_far_y - 42.0 * sc, horizon_y + 38.0 * sc)
    parts.append(
        f'<rect x="0" y="{_fmt(plane_top)}" width="{_fmt(w)}" height="{_fmt(h - plane_top)}" '
        f'fill="url(#{uid}_ground)"/>'
    )
    # Subtle perspective floor lines converging toward focal_x on horizon
    for idx in range(-4, 5):
        bx = w * 0.5 + idx * (w * 0.18)
        parts.append(
            f'<line x1="{_fmt(focal_x)}" y1="{_fmt(plane_top)}" '
            f'x2="{_fmt(bx)}" y2="{_fmt(h)}" '
            f'stroke="{STAGING_PALETTE["sandstone_dark"]}" '
            f'stroke-width="{_fmt(1.4 * sc)}" opacity="0.20"/>'
        )

    # Elevated sandstone lotus dais for devotional Darshan
    if style == "temple_sanctum":
        dais_y = ground_far_y - h * 0.028
        dais_w = w * 0.32
        parts.append(
            f'<ellipse cx="{_fmt(focal_x)}" cy="{_fmt(dais_y + 20.0 * sc)}" '
            f'rx="{_fmt(dais_w * 0.56)}" ry="{_fmt(28.0 * sc)}" '
            f'fill="{STAGING_PALETTE["sandstone_dark"]}" opacity="0.54"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(focal_x)}" cy="{_fmt(dais_y + 8.0 * sc)}" '
            f'rx="{_fmt(dais_w * 0.52)}" ry="{_fmt(23.0 * sc)}" '
            f'fill="{STAGING_PALETTE["sandstone_mid"]}" '
            f'stroke="{STAGING_PALETTE["sepia_mid"]}" stroke-width="{_fmt(1.8 * sc)}"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(focal_x)}" cy="{_fmt(dais_y)}" '
            f'rx="{_fmt(dais_w * 0.48)}" ry="{_fmt(19.0 * sc)}" '
            f'fill="{STAGING_PALETTE["sandstone_light"]}" '
            f'stroke="{STAGING_PALETTE["sepia_mid"]}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )

    return "".join(parts)


def _resolve_canon_builder(name: Optional[str]) -> Optional[Callable[..., Any]]:
    if not name or str(name).strip().lower() in ("none", "off", "empty"):
        return None
    key = str(name).strip().lower()
    for mod_name in ("myth_gods", "myth_cast", "myth_devi", "myth_indra", "myth_deva"):
        try:
            mod = __import__(mod_name)
            fn = getattr(mod, key, None)
            if callable(fn):
                return fn
        except Exception:
            continue
    return None


def _render_actor_figure(
    canon: Optional[str],
    view: str,
    facing: int,
    x: float,
    ground_y: float,
    scale: float,
    em: str,
    haze_alpha: float,
    phase: float,
    uid: str,
    is_speaking: bool = False,
) -> str:
    """Render a kit canon character grounded cleanly at (x, ground_y) with haze."""
    builder = _resolve_canon_builder(canon)
    if builder is None:
        return ""

    # Subtle living speech viseme + natural blink cycle
    viseme = None
    if is_speaking:
        visemes = ("A", "E", "O", "M", "A", "E")
        viseme = visemes[int(phase * 12.0) % len(visemes)]
    blink = 0.85 if 0.84 <= phase <= 0.89 else None

    # Feet sit ~1145 local units below Figure origin; scale maps cleanly to ground_y
    place_y = ground_y - 1145.0 * scale

    fig = None
    try:
        fig = builder(
            uid=f"{uid}_fig",
            em=em,
            view=view,
            facing=1 if facing >= 0 else -1,
            blink=blink,
            viseme=viseme,
        )
    except Exception:
        try:
            fig = builder(uid=f"{uid}_fig", view=view, facing=1 if facing >= 0 else -1)
        except Exception:
            try:
                fig = builder(uid=f"{uid}_fig", view=view)
            except Exception:
                return ""

    if fig is None or not (hasattr(fig, "place") and hasattr(fig, "svg")):
        return ""

    raw_svg = fig.place(x, place_y, scale).svg()
    scoped_svg = _scope_svg_ids(raw_svg, f"{uid}_s")

    # Ground contact shadow scaled with perspective depth
    sh_rx = 260.0 * scale
    sh_ry = 54.0 * scale
    shadow_op = max(0.16, 0.42 * (1.0 - haze_alpha * 1.4))
    shadow_svg = (
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(ground_y + 4.0 * scale)}" '
        f'rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{STAGING_PALETTE["contact_shadow"]}" opacity="{_fmt(shadow_op * 0.72)}"/>'
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(ground_y + 3.0 * scale)}" '
        f'rx="{_fmt(sh_rx * 0.58)}" ry="{_fmt(sh_ry * 0.52)}" '
        f'fill="{STAGING_PALETTE["contact_shadow"]}" opacity="{_fmt(shadow_op)}"/>'
    )

    # Warm-parchment aerial-haze fade for distant depth slots
    actor_opacity = max(0.76, 1.0 - haze_alpha * 0.85)
    haze_veil = ""
    if haze_alpha > 0.02:
        haze_veil = (
            f'<ellipse cx="{_fmt(x)}" cy="{_fmt(ground_y - 540.0 * scale)}" '
            f'rx="{_fmt(360.0 * scale)}" ry="{_fmt(620.0 * scale)}" '
            f'fill="{STAGING_PALETTE["aerial_haze"]}" opacity="{_fmt(haze_alpha * 0.58)}"/>'
        )

    return (
        f'<g id="{uid}_actor" opacity="{_fmt(actor_opacity)}">'
        f"{shadow_svg}"
        f"{scoped_svg}"
        f"{haze_veil}"
        f"</g>"
    )


def _render_atmospheric_motes(w: float, h: float, phase: float, uid: str) -> str:
    """Render warm sunlit dust motes & subtle marigold petals across the frame."""
    sc = min(w, h) / 720.0
    motes: List[str] = []
    for i in range(10):
        base_x = ((i * 137.5) % 100.0) / 100.0
        base_y = ((i * 53.7 + 14.0) % 82.0) / 100.0
        mx = w * base_x + math.sin(phase * math.tau + i * 0.9) * 18.0 * sc
        my = h * base_y + math.cos(phase * math.tau + i * 1.1) * 10.0 * sc
        r = (2.2 + (i % 3) * 1.3) * sc
        col = STAGING_PALETTE["gold_highlight"] if i % 3 else STAGING_PALETTE["petal_marigold"]
        op = 0.24 + 0.16 * (0.5 + 0.5 * math.sin(phase * math.tau + i))
        motes.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(r)}" '
            f'fill="{col}" opacity="{_fmt(op)}"/>'
        )
    return f'<g id="{uid}_motes">{"".join(motes)}</g>'


# ---------------------------------------------------------------------------
# Core Function 3: Full Standalone Cinematic Staging Frame Renderer
# ---------------------------------------------------------------------------


from xml.sax.saxutils import escape as _sx_esc
def _xml_attr_esc(v: object) -> str:
    return _sx_esc(str(v), {'"': '&quot;', "'": '&apos;'})

def render_staging_frame(
    preset: str = "over_the_shoulder_dialogue",
    speaker: str = "rama",
    listener: str = "hanuman",
    phase: float = 0.5,
    reverse: bool = False,
    width: int = 1280,
    height: int = 720,
    bg: str = "#f4ead6",
    uid: Optional[str] = None,
    view: Optional[str] = None,
    third_actor: str = "sita",
) -> str:
    """Render a complete standalone warm-crayon anime cinematic staging SVG frame.

    Embeds ``crayon_human.DEFS`` so ``url(#crayon)`` always resolves cleanly under
    CairoSVG, maintains ``front``/``3/4``/``side`` view parity, guards against
    ``NaN``/``Inf`` inputs, scopes all SVG IDs uniquely, and clips cleanly to
    the frame boundary with zero border clipping.
    """
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    w_int = int(round(w))
    h_int = int(round(h))
    p = _safe_phase(phase, 0.5)
    bg_hex = _sanitize_hex(bg, STAGING_PALETTE["parchment_bg"])
    u = _make_uid(uid, "stg")

    blocking = compute_stage_blocking(
        preset=preset,
        width=w_int,
        height=h_int,
        t=p,
        reverse=reverse,
    )
    spec = get_staging_preset(preset)
    forced_view = _norm_view(view, "") if view else ""

    # Embed crayon_human.DEFS so filter="url(#crayon)" is always valid
    if _crayon_human is not None and hasattr(_crayon_human, "DEFS"):
        crayon_defs = str(_crayon_human.DEFS)
    else:
        crayon_defs = (
            '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
            '<feDisplacementMap in="SourceGraphic" in2="warp" scale="4.5"/>'
            "</filter>"
        )

    backdrop_svg = _render_staging_backdrop(
        style=spec.backdrop_style,
        w=w,
        h=h,
        horizon_y=blocking["horizon_y"],
        ground_near_y=blocking["ground_near_y"],
        ground_far_y=blocking["ground_far_y"],
        focal_x=blocking["camera_focal_point"]["x"],
        focal_y=blocking["camera_focal_point"]["y"],
        phase=p,
        bg_hex=bg_hex,
        uid=f"{u}_bg",
    )

    # In shot-reverse-shot OTS, reverse=True flips camera to listener speaking on-camera
    if spec.layout_kind == "ots_dialogue" and reverse:
        role_map = {"speaker": listener, "listener": speaker, "third_actor": third_actor}
    else:
        role_map = {"speaker": speaker, "listener": listener, "third_actor": third_actor}

    # Sort all depth slots in strict back-to-front painter's order (z_order ascending)
    ordered_slots = sorted(blocking["actors"].items(), key=lambda kv: kv[1]["z_order"])
    layer_parts: List[str] = []

    for idx, (role, info) in enumerate(ordered_slots):
        if info["is_ots_silhouette"]:
            ots_side = blocking["ots_side"] or ("right" if reverse else "left")
            layer_parts.append(
                render_ots_foreground_shoulder_svg(
                    width=w_int,
                    height=h_int,
                    side=ots_side,
                    t=p,
                    rim_hex=STAGING_PALETTE["gold_rim"],
                    silhouette_hex=STAGING_PALETTE["sepia_ink"],
                    uid=f"{u}_ots_{idx}",
                )
            )
            continue

        actor_name = role_map.get(role, speaker)
        actor_view = forced_view if forced_view else _norm_view(info["view"], "3/4")
        if spec.layout_kind == "2-shot":
            em = "determined" if role == "speaker" else "angry"
        elif spec.layout_kind == "devotional_darshan_low_to_high":
            em = "serene" if role == "speaker" else "calm"
        else:
            em = "calm" if role == "speaker" else "serene"

        layer_parts.append(
            _render_actor_figure(
                canon=actor_name,
                view=actor_view,
                facing=info["facing"],
                x=info["x"],
                ground_y=info["y"],
                scale=info["scale"],
                em=em,
                haze_alpha=info["haze_alpha"],
                phase=p,
                uid=f"{u}_r{idx}",
                is_speaking=(role == "speaker"),
            )
        )

    motes_svg = _render_atmospheric_motes(w, h, p, f"{u}_at")

    # Gentle warm-sepia theatrical border vignette (zero pure black)
    vignette_svg = (
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" '
        f'fill="url(#{u}_vig)" pointer-events="none"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w_int}" height="{h_int}" viewBox="0 0 {w_int} {h_int}" '
        f'data-module="anime_cinematic_staging" data-preset="{_xml_attr_esc(spec.name)}" '
        f'data-layout="{_xml_attr_esc(spec.layout_kind)}" data-reverse="{str(bool(reverse)).lower()}" '
        f'data-view="{forced_view or "auto"}">'
        f"<defs>{crayon_defs}"
        f'<clipPath id="{u}_frame_clip"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f'<radialGradient id="{u}_vig" cx="0.5" cy="0.48" r="0.72">'
        f'<stop offset="68%" stop-color="{STAGING_PALETTE["sepia_ink"]}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{STAGING_PALETTE["sepia_ink"]}" stop-opacity="0.22"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<g clip-path="url(#{u}_frame_clip)">'
        f"{backdrop_svg}"
        f'{"".join(layer_parts)}'
        f"{motes_svg}"
        f"{vignette_svg}"
        f"</g>"
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# Complete Usage Notes for Episode Directors & Animators
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use for multi-actor dialogue shot-reverse-shot sequences (180-degree rule), "
        "depth-layered over-the-shoulder (OTS) conversations, diagonal confrontation "
        "2-shots, council triangle 3-shots, low-to-high devotional Darshan reveals, "
        "and silhouette match-cut scene bridges where spatial continuity and perspective "
        "scale-by-depth blocking are essential."
    ),
    "avoid_when": (
        "Avoid for extreme close-up lip-sync/eye-acting inserts (use human_face_control "
        "or anime_micro_acting instead), top-down bird's-eye crowd battles (use "
        "birdseye_battle_cinema), or rapid sakuga melee impact smears where full-screen "
        "action lines dominate the frame."
    ),
    "how_to_extend": (
        "Define a custom StagingPresetSpec with 1-4 ActorSlotSpec tuples (specifying "
        "x_norm, depth_t, scale_mult, z_order, facing, eye_line_deg, default_view) and "
        "register it via register_staging_preset('my_preset', spec, overwrite=False). "
        "Keep ots_edge_width_norm within 0.20-0.28 and safe_face_clear_min >= 0.58 so "
        "foreground silhouettes never crowd the speaker's face."
    ),
    "recommended_views": {
        "over_the_shoulder_dialogue": ("3/4", "side"),
        "heroic_confrontation_2shot": ("3/4", "side"),
        "council_triangle_3shot": ("front", "3/4"),
        "devotional_darshan_vertical": ("front", "3/4"),
        "match_cut_silhouette_bridge": ("side", "3/4"),
    },
    "recommended_sfx": {
        "over_the_shoulder_dialogue": ("petal_wind_chime", "page_turn_rustle"),
        "heroic_confrontation_2shot": ("impact_thunder_thump", "blade_slash_whoosh"),
        "council_triangle_3shot": ("temple_bell_ghanta", "petal_wind_chime"),
        "devotional_darshan_vertical": ("temple_bell_ghanta", "shankha_conch_blow"),
        "match_cut_silhouette_bridge": ("scroll_unroll", "petal_wind_chime"),
    },
}


__all__ = [
    "KIT_VERSION",
    "SUPPORTED_VIEWS",
    "STAGING_PALETTE",
    "ActorSlotSpec",
    "StagingPresetSpec",
    "STAGING_PRESETS",
    "USAGE_NOTES",
    "register_staging_preset",
    "unregister_staging_preset",
    "list_staging_presets",
    "get_staging_preset",
    "compute_stage_blocking",
    "render_ots_foreground_shoulder_svg",
    "render_staging_frame",
]
