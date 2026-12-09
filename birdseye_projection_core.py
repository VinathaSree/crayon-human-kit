"""Shared 3D-to-2D bird's-eye projection math, smooth aerial camera motion, and warm-crayon palette core.

Provides a zero-dependency (Python stdlib ``math`` and ``typing`` only) mathematical
foundation harmonized across the kit's 40-60 deg bird's-eye character, Vahana flight,
temple/city architecture, aerial camera, and battle cinema engines.

Track 5 (v86.0.0) adds continuous, deterministic, NaN/Inf-safe aerial camera motion
primitives:
  - ``aerial_tilt_camera`` (smooth 40 <-> 60 deg pitch interpolation + telemetry)
  - ``crane_up_reveal_camera`` (heroic rising altitude + steeper pitch + ground parallax)
  - ``orbital_flyover_camera`` (sweeping overhead yaw + parallax offset + banking)
  - ``altitude_parallax_layers`` (cloud-to-ground parallax drift & scale factors)
  - ``sun_cast_shadow_ellipse`` (physically grounded overhead shadow ellipse + SVG)

Track 1/5 (v96.0.0) adds shared aerial projection & altitude shadow helpers:
  - ``lerp_pitch`` (continuous smooth pitch interpolation for 40 <-> 60 deg crane tilts)
  - ``project_altitude_shadow`` (refined directional sun-cast shadow with ``rx/ry`` & ``srx/sry``)
  - ``altitude_parallax_offset`` (multi-plane cloud-to-ground parallax offset helper)
  - Comprehensive ``NaN``/``Inf``/overflow sanitization across every projection method

Out-degree: 0 (no imports from any other kit module).
"""

import math
from typing import Any, Dict, List, Optional, Tuple

__all__ = [
    "VIEW_PITCH_PRESETS",
    "BIRDSEYE_PALETTE",
    "USAGE_NOTES",
    "is_birdseye_view",
    "pitch_for_view",
    "foreshorten_factors",
    "steepness_t",
    "lerp_pitch",
    "PitchCamera",
    "project_point_3d",
    "project_altitude_shadow",
    "altitude_parallax_offset",
    "crane_tilt_curve",
    "aerial_tilt_camera",
    "crane_up_reveal_camera",
    "orbital_flyover_camera",
    "altitude_parallax_layers",
    "sun_cast_shadow_ellipse",
]

# ---------------------------------------------------------------------------
# Constants & Presets
# ---------------------------------------------------------------------------

_PITCH_MIN: float = 0.0
_PITCH_MAX: float = 85.0
_BIRDSEYE_THRESHOLD_DEG: float = 25.0

VIEW_PITCH_PRESETS: Dict[str, float] = {
    "eye_level": 0.0,
    "front": 0.0,
    "3/4": 0.0,
    "side": 0.0,
    "aerial_34": 30.0,
    "high_angle": 40.0,
    "high_angle_40": 40.0,
    "birdseye_40": 40.0,
    "elevated_50": 50.0,
    "birdseye": 60.0,
    "bird_eye": 60.0,
    "birdseye_60": 60.0,
    "top_down": 60.0,
    "overhead": 60.0,
    "overhead_90": 85.0,
}

# Warm grainy Shin-chan crayon palette constants (no pure black, pure white,
# neon RGB, or cold cyan).
BIRDSEYE_PALETTE: Dict[str, str] = {
    "ink": "#2a1d14",
    "ink_soft": "#4a3728",
    "parchment": "#f4ead6",
    "ivory": "#faf2dc",
    "cream": "#f6e6c4",
    "shadow_plum": "#5d4037",
    "shadow_umber": "#6d4c3d",
    "gold": "#d89c36",
    "gold_bright": "#f6d47a",
    "vermilion": "#c84228",
    "saffron": "#e89c30",
    "jade": "#4a7a64",
    "indigo": "#385572",
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use birdseye_projection_core as the single mathematical source of truth "
        "whenever projecting characters, Vahanas, temples, cities, aerial shadows, "
        "crane-up reveals, orbital flyovers, cloud-to-ground parallax, or smooth "
        "40-60 deg camera tilt moves across 0-85 deg downward camera pitches."
    ),
    "avoid_when": (
        "Avoid bypassing PitchCamera, foreshorten_factors, or the aerial camera motion "
        "primitives with ad-hoc trig constants in downstream modules, and avoid adding "
        "kit-internal imports to this module (it must stay out-degree 0)."
    ),
    "recommended_views": [
        "aerial_34",
        "high_angle_40",
        "birdseye_40",
        "elevated_50",
        "birdseye_60",
        "overhead_90",
    ],
    "pitch_guide": {
        "0_deg": "Eye-level front, 3/4, and side orthographic staging (cos=1.00, sin=0.00).",
        "30_deg": "Aerial 3/4 establishing view showing facades and shallow ground depth.",
        "40_deg": "High-angle hero view (t_steep=0.0): tall silhouettes with visible horizon band.",
        "50_deg": "Balanced elevated bird's-eye (t_steep=0.5): equal facade relief and ground plan.",
        "60_deg": "Steep bird's-eye / tactical overhead (t_steep=1.0): roof plans, formations, and flight paths.",
        "85_deg": "Near-nadir overhead_90 view for vertical dive shots and map-like symmetry.",
    },
    "camera_motion_primitives": {
        "lerp_pitch": (
            "Continuous smooth pitch interpolation lerp_pitch(p0, p1, u, easing='smoothstep') "
            "clamped to [0, 85] deg for seamless 40 <-> 60 deg crane tilts and 25 -> 70 deg sweeps."
        ),
        "project_altitude_shadow": (
            "Directional altitude-aware sun-cast shadow projection returning grounded (sx, sy), "
            "foreshortened (rx/srx, ry/sry), soft altitude-attenuated opacity, and (offset_x, offset_y). "
            "Supports both legacy (cx, cy, altitude_px, pitch_deg, radius_x, sun_az, sun_el) and "
            "keyword aliases (x, y, altitude_z, rx, ry, sun_az_deg, sun_el_deg)."
        ),
        "altitude_parallax_offset": (
            "Multi-plane cloud-to-ground parallax offset helper altitude_parallax_offset("
            "cam_dx, cam_dy, plane_z, pitch_deg=40.0) returning pitch-foreshortened (px, py) "
            "where plane_z=0 is ground, plane_z>0 is elevated Vahanas/clouds, and plane_z<0 is far depth."
        ),
        "aerial_tilt_camera": (
            "Smooth continuous 40 <-> 60 deg pitch interpolation returning (PitchCamera, telemetry). "
            "Supports smoothstep/cubic, linear, sine, quintic, ease_in, ease_out."
        ),
        "crane_up_reveal_camera": (
            "Heroic crane-up reveal smoothly rising in altitude (start_alt -> end_alt) while "
            "steepening pitch (start_pitch -> end_pitch) and scaling ground/cloud parallax."
        ),
        "orbital_flyover_camera": (
            "Smooth overhead circling shot returning (PitchCamera, telemetry) with foreshortened "
            "(cam_dx, cam_dy, yaw_deg, bank_deg) orbital parallax and turn-synced banking."
        ),
        "altitude_parallax_layers": (
            "Computes exact cloud-to-ground parallax drift & scale factors for ground_terrain, "
            "distant_clouds, mid_air_flyers, and foreground_clouds."
        ),
        "sun_cast_shadow_ellipse": (
            "Physically grounded overhead shadow ellipse returning numeric geometry plus a "
            "warm-crayon SVG <ellipse/> string with zero ID attributes (no duplicate SVG IDs)."
        ),
    },
    "safety_guarantees": (
        "All public functions are deterministic, NaN/Inf-safe (clamped to finite bounds), "
        "warm-crayon palette compliant (no pure black/white/neon/cold cyan), and zero-ID "
        "safe for multi-instance SVG composition."
    ),
}


# ---------------------------------------------------------------------------
# Internal NaN/Inf-Safe Numeric & Easing Helpers
# ---------------------------------------------------------------------------


def _clamp(val: float, lo: float, hi: float) -> float:
    if not math.isfinite(val):
        if math.isnan(val):
            return lo
        return lo if val < 0.0 else hi
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


def _safe_float(
    val: Any,
    default: float,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    """Convert ``val`` to a finite float, clamping to ``[lo, hi]`` when provided."""
    try:
        f = float(val)
        if not math.isfinite(f):
            f = default
    except (TypeError, ValueError):
        f = default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _ease_phase_with_deriv(phase: float, easing: str = "smoothstep") -> Tuple[float, float, str]:
    """Evaluate eased phase and its derivative ``(ease, d_ease_dt, mode)`` on ``[0, 1]``."""
    t = _safe_float(phase, 0.5, 0.0, 1.0)
    raw_mode = str(easing).strip().lower() if isinstance(easing, str) else "smoothstep"

    if raw_mode == "linear":
        return (t, 1.0, "linear")
    if raw_mode in ("sine", "cosine"):
        return (
            0.5 * (1.0 - math.cos(math.pi * t)),
            0.5 * math.pi * math.sin(math.pi * t),
            "sine",
        )
    if raw_mode in ("quintic", "smootherstep"):
        ease = t * t * t * (t * (6.0 * t - 15.0) + 10.0)
        deriv = 30.0 * t * t * (1.0 - t) * (1.0 - t)
        return (ease, deriv, "quintic")
    if raw_mode == "ease_in":
        return (t * t * t, 3.0 * t * t, "ease_in")
    if raw_mode == "ease_out":
        inv = 1.0 - t
        return (1.0 - inv * inv * inv, 3.0 * inv * inv, "ease_out")

    # Default: Hermite smoothstep / cubic (matches legacy crane_tilt_curve)
    ease = 3.0 * t * t - 2.0 * t * t * t
    deriv = 6.0 * t * (1.0 - t)
    mode_name = "cubic" if raw_mode == "cubic" else "smoothstep"
    return (ease, deriv, mode_name)


def _lookup_view_preset(view: Optional[str]) -> Optional[float]:
    """Resolve a view preset name case-insensitively, returning None if unknown."""
    if not isinstance(view, str):
        return None
    key = view.strip().lower()
    if not key:
        return None
    if key in VIEW_PITCH_PRESETS:
        return VIEW_PITCH_PRESETS[key]
    normalized = key.replace("-", "_").replace(" ", "_")
    if normalized in VIEW_PITCH_PRESETS:
        return VIEW_PITCH_PRESETS[normalized]
    return None


def _default_horizon_ratio(pitch_deg: float) -> float:
    """Map camera pitch smoothly to screen-space horizon ratio.

    Matches ``aerial_camera_engine._horizon_y_for_pitch``:
    40 deg -> 0.40, 50 deg -> 0.31, 60 deg -> 0.22, clamped to [0.08, 0.68].
    """
    pitch = _safe_float(pitch_deg, 50.0, _PITCH_MIN, _PITCH_MAX)
    frac = 0.40 - (pitch - 40.0) * 0.009
    return _clamp(frac, 0.08, 0.68)


# ---------------------------------------------------------------------------
# Public Pitch & Foreshortening API
# ---------------------------------------------------------------------------


def pitch_for_view(
    view: Optional[str] = None,
    camera_pitch_deg: Optional[float] = None,
    default: float = 0.0,
) -> float:
    """Resolve camera downward pitch in degrees, clamped to ``[0.0, 85.0]``.

    Precedence:
      1. Explicit finite ``camera_pitch_deg`` (or a preset string passed in it).
      2. Known ``view`` preset name from ``VIEW_PITCH_PRESETS``.
      3. ``default`` (sanitized and clamped to ``[0.0, 85.0]``).
    """
    safe_default = _safe_float(default, 0.0, _PITCH_MIN, _PITCH_MAX)

    if camera_pitch_deg is not None:
        if isinstance(camera_pitch_deg, str):
            preset_val = _lookup_view_preset(camera_pitch_deg)
            if preset_val is not None:
                return _clamp(preset_val, _PITCH_MIN, _PITCH_MAX)
        try:
            f = float(camera_pitch_deg)
            if math.isfinite(f):
                return _clamp(f, _PITCH_MIN, _PITCH_MAX)
        except (TypeError, ValueError):
            pass

    preset_from_view = _lookup_view_preset(view)
    if preset_from_view is not None:
        return _clamp(preset_from_view, _PITCH_MIN, _PITCH_MAX)

    return safe_default


def is_birdseye_view(
    view: Optional[str] = None,
    camera_pitch_deg: Optional[float] = None,
) -> bool:
    """Return True when resolved pitch is >= 25.0 deg or view is an overhead preset."""
    resolved = pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0)
    return resolved >= _BIRDSEYE_THRESHOLD_DEG


def foreshorten_factors(pitch_deg: float) -> Tuple[float, float]:
    """Return ``(vertical_cos, depth_sin)`` for a downward camera pitch angle.

    - ``vertical_cos = cos(pitch)`` scales vertical altitude relief (z -> screen y).
    - ``depth_sin = sin(pitch)`` scales ground-plane depth foreshortening (y -> screen y).
    """
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=0.0)
    rad = math.radians(pitch)
    return (math.cos(rad), math.sin(rad))


def steepness_t(pitch_deg: float) -> float:
    """Normalized 40-60 deg bird's-eye steepness blend: ``clamp((pitch - 40) / 20, 0, 1)``."""
    pitch = _safe_float(pitch_deg, 40.0, _PITCH_MIN, _PITCH_MAX)
    return _clamp((pitch - 40.0) / 20.0, 0.0, 1.0)


def lerp_pitch(
    p0: float,
    p1: float,
    u: float,
    easing: str = "smoothstep",
) -> float:
    """Continuously interpolate downward camera pitch from ``p0`` to ``p1`` over ``u`` in ``[0, 1]``.

    Designed for seamless ``40 <-> 60 deg`` crane tilts and continuous ``25 -> 70 deg`` sweeps.
    All inputs are NaN/Inf-safe and clamped to valid finite bounds ``[0.0, 85.0]`` degrees.
    Supported easings: ``"smoothstep"`` (default), ``"cubic"``, ``"linear"``, ``"sine"``,
    ``"cosine"``, ``"quintic"``, ``"smootherstep"``, ``"ease_in"``, ``"ease_out"``.
    """
    s_deg = _safe_float(p0, 40.0, _PITCH_MIN, _PITCH_MAX)
    e_deg = _safe_float(p1, 60.0, _PITCH_MIN, _PITCH_MAX)
    ease, _, _ = _ease_phase_with_deriv(u, easing=easing)
    return _clamp(s_deg + (e_deg - s_deg) * ease, _PITCH_MIN, _PITCH_MAX)


# ---------------------------------------------------------------------------
# PitchCamera & 3D Projection
# ---------------------------------------------------------------------------


class PitchCamera:
    """Continuous 3D-to-2D bird's-eye camera projector harmonized across all kit engines.

    Local coordinate frame:
      - ``x3``: lateral / forward horizontal axis (mirrored by ``facing``)
      - ``y3``: ground-plane depth toward viewer (+) / toward horizon (-)
      - ``z3``: vertical elevation above ground plane (+)

    With default ``cx=0.0, cy=0.0, scale=1.0, bank_deg=0.0``, ``project()`` matches
    ``birdseye_characters_40_60._BirdseyeProj.pt()`` identically, and with banking
    matches ``birdseye_vahana_flight_40_60._VahanaProj.pt()``.
    """

    def __init__(
        self,
        pitch_deg: float = 50.0,
        width: int = 1280,
        height: int = 720,
        horizon_ratio: Optional[float] = None,
        bank_deg: float = 0.0,
        facing: int = 1,
        cx: float = 0.0,
        cy: float = 0.0,
        scale: float = 1.0,
        persp_k: float = 0.00165,
    ) -> None:
        self.pitch_deg: float = pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
        self.rad: float = math.radians(self.pitch_deg)
        self.cos_p: float = math.cos(self.rad)
        self.sin_p: float = math.sin(self.rad)

        self.width: int = max(1, int(_safe_float(width, 1280.0, 1.0, 16384.0)))
        self.height: int = max(1, int(_safe_float(height, 720.0, 1.0, 16384.0)))

        if horizon_ratio is not None:
            hr = _safe_float(horizon_ratio, _default_horizon_ratio(self.pitch_deg), 0.0, 1.0)
        else:
            hr = _default_horizon_ratio(self.pitch_deg)
        self.horizon_ratio: float = hr

        self.bank_deg: float = _safe_float(bank_deg, 0.0, -35.0, 35.0)
        b_rad = math.radians(self.bank_deg)
        self.cos_b: float = math.cos(b_rad)
        self.sin_b: float = math.sin(b_rad)

        self.facing: int = -1 if _safe_float(facing, 1.0) < 0.0 else 1
        self.cx: float = _safe_float(cx, 0.0, -1e6, 1e6)
        self.cy: float = _safe_float(cy, 0.0, -1e6, 1e6)
        self.scale: float = _safe_float(scale, 1.0, 0.01, 100.0)
        self._persp_k: float = _safe_float(persp_k, 0.00165, 0.0, 0.02)

    @property
    def horizon_y(self) -> float:
        """Screen-space Y coordinate of the horizon line."""
        return float(self.height) * self.horizon_ratio

    @property
    def y_squash(self) -> float:
        """Ground-plane depth foreshortening factor ``sin(pitch)``."""
        return self.sin_p

    @property
    def elev_relief(self) -> float:
        """Vertical elevation projection factor ``cos(pitch)``."""
        return self.cos_p

    @property
    def steep_t(self) -> float:
        """Normalized steepness blend in ``[0.0, 1.0]`` across 40-60 deg."""
        return steepness_t(self.pitch_deg)

    @property
    def t_steep(self) -> float:
        """Alias for ``steep_t`` matching legacy ``_BirdseyeProj`` / ``_VahanaProj``."""
        return self.steep_t

    def persp(self, z3: float) -> float:
        """Overhead perspective magnification for elevation ``z3``."""
        zv = _safe_float(z3, 0.0, -1e6, 1e6)
        raw = 1.0 + self._persp_k * zv * self.sin_p
        return _clamp(raw, 0.25, 2.80)

    def project_3d(self, x3: float, y3: float, z3: float) -> Tuple[float, float, float]:
        """Project local 3D point ``(x3, y3, z3)`` to ``(sx, sy, depth_scale)``."""
        xv = _safe_float(x3, 0.0, -1e6, 1e6)
        yv = _safe_float(y3, 0.0, -1e6, 1e6)
        zv = _safe_float(z3, 0.0, -1e6, 1e6)

        if self.bank_deg != 0.0:
            yb = yv * self.cos_b - zv * self.sin_b
            zb = yv * self.sin_b + zv * self.cos_b
        else:
            yb = yv
            zb = zv

        p = self.persp(zb)
        depth_scale = _safe_float(p * self.scale, self.scale, 0.0025, 280.0)
        sx = _safe_float(self.cx + xv * self.facing * depth_scale, self.cx)
        sy = _safe_float(self.cy + (yb * self.sin_p * p - zb * self.cos_p) * self.scale, self.cy)
        return (sx, sy, depth_scale)

    def project(self, x3: float, y3: float, z3: float) -> Tuple[float, float]:
        """Project local 3D point ``(x3, y3, z3)`` to screen-space ``(sx, sy)``."""
        sx, sy, _ = self.project_3d(x3, y3, z3)
        return (sx, sy)

    def ellipse_radii(
        self,
        rx: float,
        ry: float,
        z3: float = 0.0,
    ) -> Tuple[float, float]:
        """Project a horizontal ground-plane ellipse at elevation ``z3``."""
        rx_v = abs(_safe_float(rx, 0.0, -1e6, 1e6))
        ry_v = abs(_safe_float(ry, 0.0, -1e6, 1e6))
        p = self.persp(z3)
        s = _safe_float(p * self.scale, self.scale, 0.0025, 280.0)
        return (_safe_float(rx_v * s, 0.0, 0.0, 1e8), _safe_float(ry_v * self.sin_p * s, 0.0, 0.0, 1e8))


def project_point_3d(
    x: float,
    y: float,
    z: float,
    cam: PitchCamera,
) -> Tuple[float, float, float]:
    """Functional wrapper around ``cam.project_3d(x, y, z)`` returning ``(sx, sy, depth_scale)``."""
    camera = cam if isinstance(cam, PitchCamera) else PitchCamera()
    return camera.project_3d(x, y, z)


# ---------------------------------------------------------------------------
# Altitude Shadow Projection & Crane-Tilt Curve
# ---------------------------------------------------------------------------


def project_altitude_shadow(
    cx: Optional[float] = None,
    cy: Optional[float] = None,
    altitude_px: Optional[float] = None,
    pitch_deg: float = 50.0,
    radius_x: Optional[float] = None,
    sun_az: Optional[float] = None,
    sun_el: Optional[float] = None,
    *,
    x: Optional[float] = None,
    y: Optional[float] = None,
    altitude_z: Optional[float] = None,
    rx: Optional[float] = None,
    ry: Optional[float] = None,
    sun_az_deg: Optional[float] = None,
    sun_el_deg: Optional[float] = None,
) -> Dict[str, float]:
    """Compute physically grounded directional altitude shadow parameters.

    Harmonized with ``aerial_camera_engine.project_altitude_shadow`` and all downstream
    ``birdseye_*`` modules:
      - Ground cast vector points opposite sun azimuth with length ``altitude / tan(sun_el)``.
      - Screen offset combines vertical drop ``altitude * cos(pitch)`` with
        foreshortened ground cast ``ground_dy * sin(pitch)``.
      - Scale, elongation, and warm-umber opacity soften naturally with altitude so flying
        Vahanas, jumping heroes, and tall temple shikharas cast physically believable shadows.

    Accepts both legacy positional/keyword arguments
    ``(cx, cy, altitude_px, pitch_deg, radius_x, sun_az, sun_el)`` and keyword aliases
    ``(x, y, altitude_z, rx, ry, sun_az_deg, sun_el_deg, pitch_deg)``.

    Returns a NaN/Inf-safe ``Dict[str, float]`` with keys:
    ``sx``, ``sy``, ``rx``, ``ry``, ``srx``, ``sry``, ``opacity``, ``offset_x``, ``offset_y``.
    """
    cx_raw = x if x is not None else cx
    cy_raw = y if y is not None else cy
    alt_raw = altitude_z if altitude_z is not None else altitude_px
    rx_raw = rx if rx is not None else radius_x
    az_raw = sun_az_deg if sun_az_deg is not None else sun_az
    el_raw = sun_el_deg if sun_el_deg is not None else sun_el

    cx_v = _safe_float(cx_raw, 0.0, -1e6, 1e6)
    cy_v = _safe_float(cy_raw, 0.0, -1e6, 1e6)
    alt = _safe_float(alt_raw, 0.0, 0.0, 2000.0)
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    rx_in = _safe_float(rx_raw, 48.0, 1.0, 2000.0)
    ry_in = _safe_float(ry, rx_in, 1.0, 2000.0) if ry is not None else rx_in
    az = _safe_float(az_raw, 35.0, -1e6, 1e6) % 360.0
    el_default = 42.0 if sun_el_deg is not None else 48.0
    el = _safe_float(el_raw, el_default, 12.0, 82.0)

    cos_p, sin_p = foreshorten_factors(pitch)
    az_rad = math.radians(az)
    el_rad = math.radians(el)
    tan_el = max(0.21, math.tan(el_rad))

    cast_len = alt / tan_el
    ground_dx = -cast_len * math.cos(az_rad)
    ground_dy = -cast_len * math.sin(az_rad)

    offset_x = _clamp(ground_dx, -2400.0, 2400.0)
    offset_y = _clamp(alt * cos_p + ground_dy * sin_p, -2400.0, 2400.0)

    sx = _safe_float(cx_v + offset_x, cx_v)
    sy = _safe_float(cy_v + offset_y, cy_v)

    norm_alt = min(1.0, alt / 260.0)
    scale = _clamp(1.0 - 0.20 * norm_alt, 0.58, 1.15)
    elongation = _clamp(
        1.0 + 0.22 * (1.0 - math.sin(el_rad)) * min(1.0, alt / 160.0),
        1.0,
        1.38,
    )
    srx = max(2.0, rx_in * scale * elongation)
    sry = max(2.0, (ry_in * scale) * max(0.18, sin_p))
    opacity = _clamp(0.42 / (1.0 + alt / 260.0), 0.10, 0.46)

    return {
        "sx": sx,
        "sy": sy,
        "rx": srx,
        "ry": sry,
        "srx": srx,
        "sry": sry,
        "opacity": opacity,
        "offset_x": offset_x,
        "offset_y": offset_y,
    }


def altitude_parallax_offset(
    cam_dx: float,
    cam_dy: float,
    plane_z: float,
    pitch_deg: float = 40.0,
) -> Tuple[float, float]:
    """Compute multi-plane cloud-to-ground parallax offset ``(px, py)`` for an aerial plane.

    Parameters:
      - ``cam_dx``, ``cam_dy``: camera pan/translation delta in screen pixels.
      - ``plane_z``: normalized elevation of the plane (``0.0`` = ground plane,
        ``> 0.0`` = elevated temple spires / flying Vahanas / foreground clouds closer to lens,
        ``< 0.0`` = deep canyon / distant horizon layer).
      - ``pitch_deg``: downward camera pitch in ``[0, 85]`` degrees (default ``40.0``).

    At ``plane_z = 0.0``, returns ``(cam_dx, cam_dy * sin(pitch))``; higher planes shift
    proportionally faster across the frame while lower planes lag smoothly behind.
    """
    dx = _safe_float(cam_dx, 0.0, -8000.0, 8000.0)
    dy = _safe_float(cam_dy, 0.0, -8000.0, 8000.0)
    z_norm = _safe_float(plane_z, 0.0, -2.0, 4.0)
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=40.0)

    _, sin_p = foreshorten_factors(pitch)
    depth_gain = _clamp(1.0 + 0.65 * z_norm * (0.55 + 0.45 * sin_p), 0.15, 3.25)

    px = _clamp(dx * depth_gain, -12000.0, 12000.0)
    py = _clamp(dy * depth_gain * max(0.20, sin_p), -12000.0, 12000.0)
    return (px, py)


def crane_tilt_curve(
    phase: float,
    pitch_start: float = 40.0,
    pitch_end: float = 60.0,
    easing: str = "cubic",
) -> float:
    """Compute smooth crane-tilt camera pitch across ``phase`` in ``[0.0, 1.0]``.

    Default ``easing="cubic"`` uses Hermite smoothstep ``3*t^2 - 2*t^3``,
    matching ``birdseye_battle_cinema.crane_tilt_pitch`` identically.
    Supported easings: ``"cubic"``, ``"smoothstep"``, ``"linear"``, ``"sine"``,
    ``"quintic"``, ``"ease_in"``, ``"ease_out"``.
    """
    return lerp_pitch(pitch_start, pitch_end, phase, easing=easing)


# ---------------------------------------------------------------------------
# Track 5: Smooth Aerial Camera Motion Engine
# ---------------------------------------------------------------------------


def aerial_tilt_camera(
    phase: float,
    start_pitch: float = 40.0,
    end_pitch: float = 60.0,
    easing: str = "smoothstep",
    *,
    width: int = 1280,
    height: int = 720,
    bank_deg: float = 0.0,
    facing: int = 1,
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    persp_k: float = 0.00165,
) -> Tuple[PitchCamera, Dict[str, Any]]:
    """Continuous smooth ``40 <-> 60 deg`` aerial pitch tilt camera.

    Interpolates camera pitch deterministically from ``start_pitch`` to ``end_pitch``
    across ``phase`` in ``[0.0, 1.0]`` using the requested easing curve, returning a
    calibrated ``(PitchCamera, telemetry)`` tuple.
    """
    t = _safe_float(phase, 0.5, 0.0, 1.0)
    s_deg = _safe_float(start_pitch, 40.0, _PITCH_MIN, _PITCH_MAX)
    e_deg = _safe_float(end_pitch, 60.0, _PITCH_MIN, _PITCH_MAX)
    ease, deriv, mode = _ease_phase_with_deriv(t, easing=easing)

    pitch_deg = _clamp(s_deg + (e_deg - s_deg) * ease, _PITCH_MIN, _PITCH_MAX)
    angular_velocity = (e_deg - s_deg) * deriv

    cam = PitchCamera(
        pitch_deg=pitch_deg,
        width=width,
        height=height,
        bank_deg=bank_deg,
        facing=facing,
        cx=cx,
        cy=cy,
        scale=scale,
        persp_k=persp_k,
    )

    if e_deg > s_deg + 1e-6:
        direction = "tilting_down"
    elif e_deg < s_deg - 1e-6:
        direction = "tilting_up"
    else:
        direction = "hold"

    telemetry: Dict[str, Any] = {
        "phase": t,
        "eased_t": ease,
        "easing": mode,
        "start_pitch": s_deg,
        "end_pitch": e_deg,
        "pitch_deg": cam.pitch_deg,
        "steep_t": cam.steep_t,
        "horizon_ratio": cam.horizon_ratio,
        "horizon_y": cam.horizon_y,
        "vertical_cos": cam.cos_p,
        "depth_sin": cam.sin_p,
        "angular_velocity_deg": angular_velocity,
        "direction": direction,
    }
    return (cam, telemetry)


def crane_up_reveal_camera(
    phase: float,
    start_alt: float = 0.25,
    end_alt: float = 1.0,
    start_pitch: float = 35.0,
    end_pitch: float = 60.0,
    *,
    easing: str = "smoothstep",
    width: int = 1280,
    height: int = 720,
    cx: float = 0.0,
    cy: float = 0.0,
    base_scale: float = 1.0,
    facing: int = 1,
    persp_k: float = 0.00165,
) -> Tuple[PitchCamera, Dict[str, Any]]:
    """Heroic crane-up reveal smoothly rising in altitude while tilting steeper.

    Pulls ground-plane scale back smoothly as altitude rises (revealing wider
    battlefields or temple courtyards), shifts ground parallax downward, and lifts
    the horizon line in harmony with pitch steepening.

    Returns a calibrated ``(PitchCamera, telemetry)`` tuple.
    """
    t = _safe_float(phase, 0.5, 0.0, 1.0)
    alt_s = _safe_float(start_alt, 0.25, 0.0, 4.0)
    alt_e = _safe_float(end_alt, 1.0, 0.0, 4.0)
    p_s = _safe_float(start_pitch, 35.0, _PITCH_MIN, _PITCH_MAX)
    p_e = _safe_float(end_pitch, 60.0, _PITCH_MIN, _PITCH_MAX)
    b_scale = _safe_float(base_scale, 1.0, 0.1, 10.0)

    ease, deriv, mode = _ease_phase_with_deriv(t, easing=easing)

    altitude = alt_s + (alt_e - alt_s) * ease
    alt_delta = altitude - alt_s
    pitch_deg = _clamp(p_s + (p_e - p_s) * ease, _PITCH_MIN, _PITCH_MAX)

    cos_p, sin_p = foreshorten_factors(pitch_deg)

    # Smooth wide-reveal pull-back as crane ascends
    ground_scale = _clamp(b_scale * (1.14 - 0.36 * _clamp(altitude, 0.0, 1.6)), 0.35, 2.2)
    cloud_parallax_scale = _clamp(1.0 + 0.28 * altitude, 0.8, 2.2)
    ground_parallax_dy = _clamp(alt_delta * 96.0 * max(0.25, sin_p), -600.0, 600.0)

    horizon_ratio = _clamp(
        _default_horizon_ratio(pitch_deg) - 0.04 * _clamp(alt_delta, -1.5, 1.5),
        0.08,
        0.68,
    )

    cx_v = _safe_float(cx, 0.0)
    cy_v = _safe_float(cy, 0.0)

    cam = PitchCamera(
        pitch_deg=pitch_deg,
        width=width,
        height=height,
        horizon_ratio=horizon_ratio,
        bank_deg=0.0,
        facing=facing,
        cx=cx_v,
        cy=cy_v + ground_parallax_dy * 0.25,
        scale=ground_scale,
        persp_k=persp_k,
    )

    telemetry: Dict[str, Any] = {
        "phase": t,
        "eased_t": ease,
        "easing": mode,
        "altitude": altitude,
        "start_alt": alt_s,
        "end_alt": alt_e,
        "altitude_velocity": (alt_e - alt_s) * deriv,
        "pitch_deg": cam.pitch_deg,
        "steep_t": cam.steep_t,
        "ground_scale": ground_scale,
        "ground_parallax_scale": ground_scale,
        "ground_parallax_dy": ground_parallax_dy,
        "cloud_parallax_scale": cloud_parallax_scale,
        "horizon_ratio": cam.horizon_ratio,
        "horizon_y": cam.horizon_y,
        "vertical_cos": cos_p,
        "depth_sin": sin_p,
        "reveal_progress": ease,
    }
    return (cam, telemetry)


def orbital_flyover_camera(
    phase: float,
    pitch_deg: float = 50.0,
    radius: float = 180.0,
    turns: float = 0.5,
    *,
    start_yaw_deg: float = 0.0,
    easing: str = "sine",
    max_bank_deg: float = 12.0,
    width: int = 1280,
    height: int = 720,
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    facing: int = 1,
    persp_k: float = 0.00165,
) -> Tuple[PitchCamera, Dict[str, Any]]:
    """Smooth sweeping overhead orbital flyover camera with yaw, parallax, and banking.

    Traces a 3D circular orbit projected through ``sin(pitch)`` around ``(cx, cy)``,
    computing exact ``(cam_dx, cam_dy, yaw_deg, bank_deg)`` offsets and returning a
    calibrated ``(PitchCamera, telemetry)`` tuple.
    """
    t = _safe_float(phase, 0.0, 0.0, 1.0)
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    rad_px = _safe_float(radius, 180.0, 0.0, 2400.0)
    turns_v = _safe_float(turns, 0.5, -8.0, 8.0)
    yaw_start = _safe_float(start_yaw_deg, 0.0, -1e6, 1e6)
    bank_limit = _safe_float(max_bank_deg, 12.0, 0.0, 30.0)

    ease, deriv, mode = _ease_phase_with_deriv(t, easing=easing)
    cos_p, sin_p = foreshorten_factors(pitch)

    yaw_deg = yaw_start + turns_v * 360.0 * ease
    yaw_rad = math.radians(yaw_deg)
    orb_cos = math.cos(yaw_rad)
    orb_sin = math.sin(yaw_rad)

    cam_dx = rad_px * orb_cos
    cam_dy = rad_px * orb_sin * sin_p

    # Cinematic turn-synced bank: 0 at start/end, peaks gracefully at mid-arc
    turn_sign = 1.0 if turns_v >= 0.0 else -1.0
    bank_envelope = math.sin(math.pi * t)
    turn_strength = min(1.0, abs(turns_v) * 2.0)
    bank_deg = _clamp(turn_sign * bank_limit * bank_envelope * turn_strength, -30.0, 30.0)

    cx_v = _safe_float(cx, 0.0)
    cy_v = _safe_float(cy, 0.0)

    cam = PitchCamera(
        pitch_deg=pitch,
        width=width,
        height=height,
        bank_deg=bank_deg,
        facing=facing,
        cx=cx_v + cam_dx,
        cy=cy_v + cam_dy,
        scale=scale,
        persp_k=persp_k,
    )

    telemetry: Dict[str, Any] = {
        "phase": t,
        "eased_t": ease,
        "easing": mode,
        "pitch_deg": cam.pitch_deg,
        "radius": rad_px,
        "turns": turns_v,
        "cam_dx": cam_dx,
        "cam_dy": cam_dy,
        "yaw_deg": yaw_deg,
        "bank_deg": bank_deg,
        "offset_tuple": (cam_dx, cam_dy, yaw_deg, bank_deg),
        "parallax_vec": (cam_dx, cam_dy),
        "orbital_cos": orb_cos,
        "orbital_sin": orb_sin,
        "yaw_velocity_deg": turns_v * 360.0 * deriv,
        "horizon_ratio": cam.horizon_ratio,
        "horizon_y": cam.horizon_y,
        "vertical_cos": cos_p,
        "depth_sin": sin_p,
    }
    return (cam, telemetry)


def altitude_parallax_layers(
    phase: float,
    pitch_deg: float = 50.0,
    altitude: float = 0.7,
    *,
    drift_px: float = 240.0,
    wind_angle_deg: float = 15.0,
) -> Dict[str, Any]:
    """Compute exact cloud-to-ground parallax drift and scale factors across aerial depth layers.

    Layers (ordered back-to-front in ``layers``):
      - ``ground_terrain``: anchored terrain, temples, rivers, and battlefields
      - ``distant_clouds``: far horizon cloud bands with gentle atmospheric drift
      - ``mid_air_flyers``: mid-altitude Vahanas, divine arrows, and skyward silhouettes
      - ``foreground_clouds``: high-altitude cloud wisps closest to the aerial lens

    All returned numbers are finite and NaN/Inf-safe.
    """
    ph = _safe_float(phase, 0.0, -1000.0, 1000.0)
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    alt = _safe_float(altitude, 0.7, 0.0, 2.5)
    drift = _safe_float(drift_px, 240.0, -4000.0, 4000.0)
    wind_rad = math.radians(_safe_float(wind_angle_deg, 15.0, -1e6, 1e6))

    cos_p, sin_p = foreshorten_factors(pitch)
    st = steepness_t(pitch)
    hr = _default_horizon_ratio(pitch)

    dir_x = math.cos(wind_rad)
    dir_y = math.sin(wind_rad) * max(0.20, sin_p)

    # Layer kinematics: closer-to-camera cloud wisps move fastest; distant clouds & ground lag
    ground_speed = 0.55 + 0.30 * sin_p
    distant_cloud_speed = 0.30 + 0.16 * cos_p
    mid_flyer_speed = 0.92 + 0.22 * min(1.5, alt)
    fg_cloud_speed = 1.42 + 0.38 * min(1.5, alt)

    ground_scale = _clamp(1.12 - 0.32 * min(1.5, alt), 0.45, 1.35)
    distant_cloud_scale = _clamp(0.74 + 0.16 * (1.0 - st), 0.55, 1.15)
    mid_flyer_scale = _clamp(0.95 + 0.14 * (1.0 - 0.30 * min(1.5, alt)), 0.65, 1.30)
    fg_cloud_scale = _clamp(1.06 + 0.24 * min(1.5, alt), 0.90, 1.75)

    def _layer(speed: float, scale: float, opacity: float, depth_z: float, y_sq: float) -> Dict[str, float]:
        return {
            "dx": drift * ph * speed * dir_x,
            "dy": drift * ph * speed * dir_y,
            "scale": scale,
            "speed": speed,
            "opacity": _clamp(opacity, 0.05, 1.0),
            "depth_z": depth_z,
            "y_squash": y_sq,
        }

    ground_terrain = _layer(ground_speed, ground_scale, 1.0, 0.0, sin_p)
    distant_clouds = _layer(distant_cloud_speed, distant_cloud_scale, 0.72, 0.28, max(0.22, sin_p * 0.7))
    mid_air_flyers = _layer(mid_flyer_speed, mid_flyer_scale, 1.0, 0.62, max(0.35, sin_p * 0.85))
    foreground_clouds = _layer(fg_cloud_speed, fg_cloud_scale, 0.56, 0.92, max(0.25, sin_p * 0.6))

    layer_order: List[str] = [
        "ground_terrain",
        "distant_clouds",
        "mid_air_flyers",
        "foreground_clouds",
    ]

    return {
        "phase": ph,
        "pitch_deg": pitch,
        "altitude": alt,
        "steep_t": st,
        "horizon_ratio": hr,
        "vertical_cos": cos_p,
        "depth_sin": sin_p,
        "layers": layer_order,
        "ground_terrain": ground_terrain,
        "distant_clouds": distant_clouds,
        "mid_air_flyers": mid_air_flyers,
        "foreground_clouds": foreground_clouds,
    }


def sun_cast_shadow_ellipse(
    cx: float,
    cy: float,
    radius_x: float,
    radius_y: float,
    pitch_deg: float,
    sun_az_deg: float = 35.0,
    altitude: float = 0.0,
    *,
    sun_el_deg: float = 48.0,
    fill: Optional[str] = None,
) -> Dict[str, Any]:
    """Compute a physically grounded overhead sun-cast shadow ellipse.

    Combines ground-plane sun projection (opposite ``sun_az_deg`` with length
    ``altitude / tan(sun_el_deg)``), camera-pitch foreshortening (``sin(pitch)``),
    altitude softness, and warm Shin-chan crayon plum-umber fill (``#5d4037``).

    Returns a NaN/Inf-safe dict with numeric geometry plus a zero-ID ``svg``
    ``<ellipse .../>`` fragment safe for unlimited repeated embedding.
    """
    cx_v = _safe_float(cx, 0.0, -1e6, 1e6)
    cy_v = _safe_float(cy, 0.0, -1e6, 1e6)
    rx_in = _safe_float(radius_x, 48.0, 1.0, 2000.0)
    ry_in = _safe_float(radius_y, 32.0, 1.0, 2000.0)
    pitch = pitch_for_view(camera_pitch_deg=pitch_deg, default=50.0)
    az = _safe_float(sun_az_deg, 35.0, -1e6, 1e6) % 360.0
    alt = _safe_float(altitude, 0.0, 0.0, 2000.0)
    el = _safe_float(sun_el_deg, 48.0, 12.0, 82.0)

    cos_p, sin_p = foreshorten_factors(pitch)
    az_rad = math.radians(az)
    el_rad = math.radians(el)
    tan_el = max(0.21, math.tan(el_rad))

    # Ground contact offset even at altitude=0 gives crisp directional grounding
    effective_cast = (alt + 6.0) / tan_el if alt > 0.0 else (0.14 * rx_in) / tan_el
    ground_dx = -effective_cast * math.cos(az_rad)
    ground_dy = -effective_cast * math.sin(az_rad)

    offset_x = _clamp(ground_dx, -2400.0, 2400.0)
    offset_y = _clamp(alt * cos_p + ground_dy * sin_p, -2400.0, 2400.0)

    sx = cx_v + offset_x
    sy = cy_v + offset_y

    norm_alt = min(1.0, alt / 260.0)
    scale = _clamp(1.0 - 0.20 * norm_alt, 0.56, 1.15)
    elongation = _clamp(
        1.0 + 0.24 * (1.0 - math.sin(el_rad)) * min(1.0, (alt + 24.0) / 180.0),
        1.0,
        1.42,
    )

    rx = max(2.0, rx_in * scale * elongation)
    ry = max(2.0, ry_in * scale * max(0.18, sin_p))
    opacity = _clamp(0.42 / (1.0 + alt / 260.0), 0.10, 0.46)

    # Subtle projected rotation aligned with sun cast vector on the ground plane
    proj_angle = math.degrees(math.atan2(math.sin(az_rad) * max(0.20, sin_p), math.cos(az_rad)))
    rotation_deg = _clamp(proj_angle * 0.28, -32.0, 32.0)

    shadow_fill = fill if isinstance(fill, str) and fill.strip() else BIRDSEYE_PALETTE["shadow_plum"]
    svg_elem = (
        f'<ellipse cx="{sx:.2f}" cy="{sy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
        f'fill="{shadow_fill}" fill-opacity="{opacity:.3f}" '
        f'transform="rotate({rotation_deg:.2f} {sx:.2f} {sy:.2f})"/>'
    )

    return {
        "sx": sx,
        "sy": sy,
        "rx": rx,
        "ry": ry,
        "rotation_deg": rotation_deg,
        "opacity": opacity,
        "offset_x": offset_x,
        "offset_y": offset_y,
        "fill": shadow_fill,
        "altitude": alt,
        "pitch_deg": pitch,
        "sun_az_deg": az,
        "svg": svg_elem,
    }
