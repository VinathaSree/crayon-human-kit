"""2.5D Layered Mesh / Bezier-Warp Head-Turn & LBS Rig Runtime (Kit v121.0.0).

Fast, smooth CPU OpenCV/NumPy 2.5D mesh and bicubic/quadratic Bezier-grid
deformer with a clean ``backend="cpu"`` interface (and ``"wgpu"``
``RuntimeWarning`` fallback for future GPU acceleration).

Public API:
- ``deform_bezier_grid_rgba(rgba, ctrl_offsets_xy)``
- ``apply_head_turn_25d(actor_rgba, head_bbox, *, yaw_deg=0.0, pitch_deg=0.0, roll_deg=0.0)``
- ``lbs_bend_limb_rgba(rgba, pivot_xy, bend_deg, *, radius_px=90.0, axis_dir=(0.0, 1.0))``
- ``Rig25DRuntime(backend="cpu")``
"""
from __future__ import annotations

import math
import warnings
from typing import Tuple

import cv2
import numpy as np

__all__ = [
    "YAW_LIMIT_DEG",
    "PITCH_LIMIT_DEG",
    "ROLL_LIMIT_DEG",
    "deform_bezier_grid_rgba",
    "apply_head_turn_25d",
    "lbs_bend_limb_rgba",
    "Rig25DRuntime",
]

YAW_LIMIT_DEG: float = 35.0
PITCH_LIMIT_DEG: float = 20.0
ROLL_LIMIT_DEG: float = 25.0


def _validate_rgba(rgba: np.ndarray, name: str = "rgba") -> np.ndarray:
    """Validate that ``rgba`` is a 3D (H, W, 4) array."""
    if not isinstance(rgba, np.ndarray) or rgba.ndim != 3 or rgba.shape[2] != 4:
        raise ValueError(
            f"{name} must be a numpy ndarray of shape (H, W, 4), "
            f"got {type(rgba).__name__} with shape {getattr(rgba, 'shape', None)}"
        )
    return rgba


def _bernstein_basis(degree: int, t: np.ndarray) -> np.ndarray:
    """Evaluate all ``degree + 1`` Bernstein basis polynomials at 1D array ``t`` in [0, 1].

    Returns shape ``(degree + 1, len(t))`` as float32.
    """
    t32 = np.asarray(t, dtype=np.float32)
    omt = 1.0 - t32
    if degree == 2:
        return np.stack(
            [omt * omt, 2.0 * omt * t32, t32 * t32],
            axis=0,
        )
    if degree == 3:
        omt2 = omt * omt
        t2 = t32 * t32
        return np.stack(
            [omt2 * omt, 3.0 * omt2 * t32, 3.0 * omt * t2, t2 * t32],
            axis=0,
        )
    # General fallback for any degree >= 1
    out = np.empty((degree + 1, t32.shape[0]), dtype=np.float32)
    for i in range(degree + 1):
        coeff = float(math.comb(degree, i))
        out[i] = coeff * (omt ** (degree - i)) * (t32 ** i)
    return out


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    """C1 cubic Hermite smoothstep mapping [edge0, edge1] -> [0, 1]."""
    denom = float(edge1 - edge0)
    if abs(denom) < 1e-8:
        return (x >= edge1).astype(np.float32)
    t = np.clip((x - np.float32(edge0)) / np.float32(denom), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _remap_rgba_premultiplied(rgba: np.ndarray, map_x: np.ndarray, map_y: np.ndarray) -> np.ndarray:
    """Premultiply RGBA before cv2.remap and unpremultiply to prevent dark-halo fringing; guard NaN maps."""
    if rgba.size == 0 or rgba.shape[0] == 0 or rgba.shape[1] == 0:
        return rgba.copy()
    if not (np.all(np.isfinite(map_x)) and np.all(np.isfinite(map_y))):
        return rgba.copy()
    rgb_f = rgba[:, :, :3].astype(np.float32)
    a_f = rgba[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
    pm = np.concatenate([rgb_f * a_f, a_f], axis=-1)
    warped_pm = cv2.remap(
        pm,
        map_x,
        map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0.0, 0.0, 0.0, 0.0),
    )
    wa = warped_pm[:, :, 3:4]
    valid = wa > 1e-6
    unpremul = np.zeros_like(warped_pm[:, :, :3])
    np.divide(warped_pm[:, :, :3], wa, out=unpremul, where=valid)
    out_rgb = np.clip(np.rint(unpremul), 0.0, 255.0).astype(np.uint8)
    out_a = np.clip(np.rint(wa * 255.0), 0.0, 255.0).astype(np.uint8)
    return np.concatenate([out_rgb, out_a], axis=-1)


def deform_bezier_grid_rgba(
    rgba: np.ndarray,
    ctrl_offsets_xy: np.ndarray,
) -> np.ndarray:
    """Warp an RGBA image smoothly using a 3x3 or 4x4 Bezier displacement grid.

    Args:
        rgba: Input image of shape ``(H, W, 4)`` (uint8 or float32). Not mutated.
        ctrl_offsets_xy: Control-point ``(dx, dy)`` pixel displacements of shape
            ``(3, 3, 2)`` (biquadratic) or ``(4, 4, 2)`` (bicubic). Positive
            ``dx`` shifts features right; positive ``dy`` shifts features down.

    Returns:
        Warped RGBA image of the same shape and dtype as ``rgba``. When all
        control offsets are zero, returns an exact copy of ``rgba``.
    """
    _validate_rgba(rgba, "rgba")
    ctrl = np.asarray(ctrl_offsets_xy, dtype=np.float32)
    if ctrl.shape not in ((3, 3, 2), (4, 4, 2)):
        raise ValueError(
            f"ctrl_offsets_xy must have shape (3, 3, 2) or (4, 4, 2), got {ctrl.shape}"
        )

    if not np.any(ctrl):
        return rgba.copy()

    h, w = rgba.shape[:2]
    if h == 0 or w == 0:
        return rgba.copy()

    degree = ctrl.shape[0] - 1
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)
    v = np.linspace(0.0, 1.0, h, dtype=np.float32)
    bu = _bernstein_basis(degree, u)  # (N, W)
    bv = _bernstein_basis(degree, v)  # (N, H)

    # Separable tensor-product evaluation: (H, N) @ (N, N) @ (N, W) -> (H, W)
    dx = (bv.T @ ctrl[:, :, 0]) @ bu
    dy = (bv.T @ ctrl[:, :, 1]) @ bu

    # Inverse mapping for cv2.remap so positive (dx, dy) moves features by (+dx, +dy)
    xs = np.arange(w, dtype=np.float32)[None, :]
    ys = np.arange(h, dtype=np.float32)[:, None]
    map_x = (xs - dx).astype(np.float32, copy=False)
    map_y = (ys - dy).astype(np.float32, copy=False)

    return _remap_rgba_premultiplied(rgba, map_x, map_y)


def apply_head_turn_25d(
    actor_rgba: np.ndarray,
    head_bbox: Tuple[int, int, int, int],
    *,
    yaw_deg: float = 0.0,
    pitch_deg: float = 0.0,
    roll_deg: float = 0.0,
) -> np.ndarray:
    """Apply smooth 2.5D cylindrical head-turn deformation inside ``head_bbox``.

    Clamps ``yaw_deg`` to ``[-35, 35]``, ``pitch_deg`` to ``[-20, 20]``, and
    ``roll_deg`` to ``[-25, 25]``. Uses a 3x3 Bezier displacement field for
    cylindrical perspective foreshortening (center shift by ``sin(yaw)``, far
    side compression, near side gentle expansion, subtle pitch arc), optional
    neck-pivot roll, and C1 smoothstep blending to zero across the lower neck
    boundary so the head turns organically on the shoulders with zero seams.

    Does not mutate ``actor_rgba``.
    """
    _validate_rgba(actor_rgba, "actor_rgba")
    yaw = float(np.clip(float(yaw_deg), -YAW_LIMIT_DEG, YAW_LIMIT_DEG))
    pitch = float(np.clip(float(pitch_deg), -PITCH_LIMIT_DEG, PITCH_LIMIT_DEG))
    roll = float(np.clip(float(roll_deg), -ROLL_LIMIT_DEG, ROLL_LIMIT_DEG))

    if yaw == 0.0 and pitch == 0.0 and roll == 0.0:
        return actor_rgba.copy()

    h, w = actor_rgba.shape[:2]
    x0, y0, x1, y1 = (int(head_bbox[0]), int(head_bbox[1]), int(head_bbox[2]), int(head_bbox[3]))
    x0 = max(0, min(w, x0))
    x1 = max(0, min(w, x1))
    y0 = max(0, min(h, y0))
    y1 = max(0, min(h, y1))
    bw = x1 - x0
    bh = y1 - y0
    if bw <= 2 or bh <= 2:
        return actor_rgba.copy()

    # Working ROI padded around head_bbox so crown/ears/hair never clip when turned
    pad_x = max(12, int(round(0.28 * bw)))
    pad_top = max(10, int(round(0.18 * bh)))
    pad_bot = max(6, int(round(0.06 * bh)))
    rx0 = max(0, x0 - pad_x)
    rx1 = min(w, x1 + pad_x)
    ry0 = max(0, y0 - pad_top)
    ry1 = min(h, y1 + pad_bot)
    rw = rx1 - rx0
    rh = ry1 - ry0

    yaw_rad = math.radians(yaw)
    pitch_rad = math.radians(pitch)
    roll_rad = math.radians(roll)

    s_yaw = math.sin(yaw_rad)
    c_yaw = math.cos(yaw_rad)
    s_pitch = math.sin(pitch_rad)
    one_minus_c = 1.0 - c_yaw

    # 3x3 Bezier control grid (row: top/mid/bottom, col: left/center/right)
    ctrl = np.zeros((3, 3, 2), dtype=np.float32)

    # Cylindrical horizontal shift & foreshortening:
    # - Center features shift by sin(yaw)
    # - Far side compresses inward, near side gently expands
    center_dx = 0.28 * bw * s_yaw
    far_compress = 0.09 * bw * one_minus_c
    near_expand = 0.045 * bw * one_minus_c

    if yaw >= 0.0:
        # Turning right: left (col 0) is near side, right (col 2) is far side
        col_dx = (-near_expand, center_dx, -far_compress)
    else:
        # Turning left: left (col 0) is far side, right (col 2) is near side
        col_dx = (far_compress, center_dx, near_expand)

    # Row attenuation: crown & mid-face lead the turn; jaw tapers toward neck
    row_yaw_scale = (1.04, 1.00, 0.52)
    # Subtle cylindrical vertical arc from pitch + tiny yaw perspective tilt
    center_dy = 0.22 * bh * s_pitch
    edge_dy = 0.52 * center_dy
    yaw_arc_dy = 0.012 * bh * s_yaw
    # Subtle vertical foreshortening for pitch
    pitch_row_scale = (0.78, 1.00, 0.65)

    for r in range(3):
        r_yaw = row_yaw_scale[r]
        r_pitch = pitch_row_scale[r]
        ctrl[r, 0, 0] = col_dx[0] * r_yaw
        ctrl[r, 1, 0] = col_dx[1] * r_yaw
        ctrl[r, 2, 0] = col_dx[2] * r_yaw

        ctrl[r, 0, 1] = edge_dy * r_pitch + yaw_arc_dy * (0.6 if r == 1 else 0.3)
        ctrl[r, 1, 1] = center_dy * r_pitch
        ctrl[r, 2, 1] = edge_dy * r_pitch - yaw_arc_dy * (0.6 if r == 1 else 0.3)

    # Evaluate separable 3x3 Bernstein basis on ROI coordinates mapped to head_bbox [0, 1]
    roi_xs = np.arange(rx0, rx1, dtype=np.float32)
    roi_ys = np.arange(ry0, ry1, dtype=np.float32)
    u = np.clip((roi_xs - float(x0)) / float(bw), 0.0, 1.0)
    v = np.clip((roi_ys - float(y0)) / float(bh), 0.0, 1.0)

    bu = _bernstein_basis(2, u)  # (3, RW)
    bv = _bernstein_basis(2, v)  # (3, RH)

    dx = (bv.T @ ctrl[:, :, 0]) @ bu  # (RH, RW)
    dy = (bv.T @ ctrl[:, :, 1]) @ bu  # (RH, RW)

    # C1 smoothstep envelope:
    # 1. Lower neck boundary smoothly blends to 0.0 across bottom 22% of head_bbox -> y1
    neck_start = float(y1) - 0.22 * float(bh)
    neck_end = float(y1)
    mask_neck = 1.0 - _smoothstep(neck_start, neck_end, roi_ys)  # 1 above neck, 0 at/below y1

    # 2. Top and horizontal padding taper smoothly to 0.0 at ROI borders (no box seam)
    if ry0 < y0:
        mask_top = _smoothstep(float(ry0), float(y0), roi_ys)
    else:
        mask_top = np.ones_like(roi_ys, dtype=np.float32)
    mask_y = mask_neck * mask_top  # (RH,)

    if rx0 < x0:
        mask_left = _smoothstep(float(rx0), float(x0), roi_xs)
    else:
        mask_left = np.ones_like(roi_xs, dtype=np.float32)
    if rx1 > x1:
        mask_right = 1.0 - _smoothstep(float(x1), float(rx1), roi_xs)
    else:
        mask_right = np.ones_like(roi_xs, dtype=np.float32)
    mask_x = mask_left * mask_right  # (RW,)

    mask = mask_y[:, None] * mask_x[None, :]  # (RH, RW)

    # Local coordinates inside ROI for single-pass cv2.remap
    local_x = np.arange(rw, dtype=np.float32)[None, :]
    local_y = np.arange(rh, dtype=np.float32)[:, None]

    # Combine optional neck-pivot roll + Bezier 2.5D warp in one remap pass
    if abs(roll_rad) > 1e-7:
        pivot_x = 0.5 * float(x0 + x1) - float(rx0)
        pivot_y = (float(y1) - 0.06 * float(bh)) - float(ry0)
        rel_x = local_x - pivot_x
        rel_y = local_y - pivot_y
        inv_ang = -mask * np.float32(roll_rad)
        ca = np.cos(inv_ang)
        sa = np.sin(inv_ang)
        rot_x = pivot_x + rel_x * ca - rel_y * sa
        rot_y = pivot_y + rel_x * sa + rel_y * ca
        map_x = (rot_x - dx * mask).astype(np.float32, copy=False)
        map_y = (rot_y - dy * mask).astype(np.float32, copy=False)
    else:
        map_x = (local_x - dx * mask).astype(np.float32, copy=False)
        map_y = (local_y - dy * mask).astype(np.float32, copy=False)

    roi_src = actor_rgba[ry0:ry1, rx0:rx1]
    roi_warped = _remap_rgba_premultiplied(roi_src, map_x, map_y)

    out = actor_rgba.copy()
    out[ry0:ry1, rx0:rx1] = roi_warped
    return out


def lbs_bend_limb_rgba(
    rgba: np.ndarray,
    pivot_xy: Tuple[float, float],
    bend_deg: float,
    *,
    radius_px: float = 90.0,
    axis_dir: Tuple[float, float] = (0.0, 1.0),
) -> np.ndarray:
    """Smooth 2-bone Linear Blend Skinning (LBS) limb bend around ``pivot_xy``.

    Computes a C1 smoothstep bone weight ``w(x, y) in [0, 1]`` along ``axis_dir``
    centered at ``pivot_xy`` with transition span ``radius_px``, and smoothly
    rotates the distal limb segment by ``bend_deg`` with zero cutout box seams.

    Does not mutate ``rgba``.
    """
    _validate_rgba(rgba, "rgba")
    angle_deg = float(bend_deg)
    if not math.isfinite(angle_deg) or abs(angle_deg) < 1e-7:
        return rgba.copy()

    ax, ay = float(axis_dir[0]), float(axis_dir[1])
    norm = math.hypot(ax, ay)
    if norm < 1e-8:
        raise ValueError("axis_dir must be a non-zero 2D direction vector")
    ax /= norm
    ay /= norm

    rad = max(float(radius_px), 1.0)
    px, py = float(pivot_xy[0]), float(pivot_xy[1])

    h, w = rgba.shape[:2]
    if h == 0 or w == 0:
        return rgba.copy()

    xs = np.arange(w, dtype=np.float32)[None, :]
    ys = np.arange(h, dtype=np.float32)[:, None]
    rx = xs - np.float32(px)
    ry = ys - np.float32(py)

    # Signed projection along limb axis; smoothstep transitions 0 -> 1 across [-rad/2, +rad/2]
    proj = rx * np.float32(ax) + ry * np.float32(ay)
    w_bone = _smoothstep(-0.5 * rad, 0.5 * rad, proj)

    # Inverse-mapping rotation by -w * bend_rad preserves limb volume with zero seams
    inv_theta = -w_bone * np.float32(math.radians(angle_deg))
    ca = np.cos(inv_theta)
    sa = np.sin(inv_theta)

    map_x = (np.float32(px) + rx * ca - ry * sa).astype(np.float32, copy=False)
    map_y = (np.float32(py) + rx * sa + ry * ca).astype(np.float32, copy=False)

    return _remap_rgba_premultiplied(rgba, map_x, map_y)


class Rig25DRuntime:
    """2.5D mesh & LBS deformation runtime with future ``wgpu`` backend hook.

    On CPU-only environments, requesting ``backend="wgpu"`` emits a
    ``RuntimeWarning`` and falls back cleanly to ``backend="cpu"``.
    """

    def __init__(self, backend: str = "cpu") -> None:
        req = str(backend).strip().lower()
        self.requested_backend: str = req
        if req == "cpu":
            self.backend: str = "cpu"
        elif req == "wgpu":
            warnings.warn(
                "wgpu GPU backend is unavailable on this CPU environment; "
                "falling back to 'cpu' backend.",
                RuntimeWarning,
                stacklevel=2,
            )
            self.backend = "cpu"
        else:
            raise ValueError(
                f"Unsupported backend {backend!r}; expected 'cpu' or 'wgpu'."
            )

    def head_turn(
        self,
        actor_rgba: np.ndarray,
        head_bbox: Tuple[int, int, int, int],
        *,
        yaw_deg: float = 0.0,
        pitch_deg: float = 0.0,
        roll_deg: float = 0.0,
    ) -> np.ndarray:
        """Apply 2.5D cylindrical head-turn deformation."""
        return apply_head_turn_25d(
            actor_rgba,
            head_bbox,
            yaw_deg=yaw_deg,
            pitch_deg=pitch_deg,
            roll_deg=roll_deg,
        )

    def lbs_bend(
        self,
        rgba: np.ndarray,
        pivot_xy: Tuple[float, float],
        bend_deg: float,
        *,
        radius_px: float = 90.0,
        axis_dir: Tuple[float, float] = (0.0, 1.0),
    ) -> np.ndarray:
        """Apply smooth 2-bone LBS limb bend deformation."""
        return lbs_bend_limb_rgba(
            rgba,
            pivot_xy,
            bend_deg,
            radius_px=radius_px,
            axis_dir=axis_dir,
        )

    def deform_bezier(
        self,
        rgba: np.ndarray,
        ctrl_offsets_xy: np.ndarray,
    ) -> np.ndarray:
        """Apply 3x3 or 4x4 Bezier-grid RGBA warp."""
        return deform_bezier_grid_rgba(rgba, ctrl_offsets_xy)
