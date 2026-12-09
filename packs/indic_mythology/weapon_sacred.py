"""weapon_sacred.py — Sacred Non-Blade Divine Weapons Choreography for Indian Mythology 2D Animation.

Built on top of crayon_human (native view="side", view="front", and view="three_quarter"),
anim, myth_regalia, and shots.

Implements 4 iconic non-blade sacred Puranic weapon/instrument movements across ALL 3 camera views
("side", "front", "three_quarter"):
  1. pasha_lasso_whirl(phase)  : Varuna/Yama/Ganesha golden rope noose — spinning overhead lasso loop
                                 (continuous elliptical rope rotation + golden glint) -> whipping forward
                                 in an S-curve wave (or toward viewer in front view) -> snaring a target
                                 with glowing golden coils.
  2. shankha_blow_call(phase)  : Vishnu/Krishna/Arjuna raising the white sacred Panchajanya conch to lips,
                                 tilting head slightly back, puffed cheeks, unleashing expanding concentric
                                 golden-white sound-wave rings / forward acoustic shockwave cones with motes.
  3. damaru_cosmic_beat(phase) : Shiva's sacred hourglass drum — rapid rhythmic wrist-flick back-and-forth
                                 rotation with swinging striker beads on cords hitting both drumheads,
                                 emitting concentric warm-gold harmonic / cosmic rhythm rings and sparks.
  4. ankusha_command(phase)    : Raising & striking with the jeweled golden elephant goad in a regal
                                 commanding arc with travelling specular glint and subtle divine aura.

Clean API:
  - MOVES: registry mapping move name -> state generator function(phase, facing=1, view="side")
  - sacred_frame(move, phase, figure_kwargs=None, w=1280, h=720, ..., view="side") -> complete SVG string
"""

import itertools
import math
import os
import sys

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import anim
import crayon_human as ch
from crayon_human import Arm, Figure, scene
import shots

try:
    import myth_regalia as rg  # noqa: F401
except Exception:
    rg = None

try:
    import nagapasha_fx as _nagafx
    from nagapasha_fx import (
        nagapasha_cast_and_bind_frame,
        front_nagapasha_lunge_frame,
        render_nagapasha_catalog_sheet,
        NAGAPASHA_USAGE_NOTES,
    )
except Exception:
    _nagafx = None
    nagapasha_cast_and_bind_frame = None
    front_nagapasha_lunge_frame = None
    render_nagapasha_catalog_sheet = None
    NAGAPASHA_USAGE_NOTES = None

_UID = itertools.count(1)

INK = "#1f1840"
GOLD = "#e5b646"
GOLD_L = "#f4e3be"
GOLD_D = "#996518"
CRIMSON = "#c8322c"
VIOLET = "#7f5b96"
VIOLET_L = "#d2bed4"

# Design-space constants matching crayon_human.py
DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 745.0
DESIGN_HEAD_PIVOT = (540.0, 905.0)
DESIGN_SHOULDER_Y = 984.0
DESIGN_HIP_Y = 1310.0
DESIGN_TILT_PIVOT = (540.0, 1230.0)
DESIGN_GROUND_Y = 1898.0
LEG_L1 = 290.0
LEG_L2 = 250.0
ARM_UL = 200.0
ARM_FL = 198.0

SUPPORTED_VIEWS = ("side", "front", "three_quarter")


def _normalize_view(view):
    """Normalize camera view aliases to 'side', 'front', or 'three_quarter'."""
    if view is None:
        return "front"
    vn = str(view).strip().lower()
    if vn in ("side", "profile", "side_view"):
        return "side"
    if vn in ("front", "front_view", "frontal"):
        return "front"
    if vn in ("three_quarter", "threequarter", "3_4", "34", "3/4", "three-quarter"):
        return "three_quarter"
    raise ValueError(f"Unknown view '{view}'. Supported views: {SUPPORTED_VIEWS}")


def _uid(prefix="wsc"):
    return f"{prefix}_{next(_UID)}"


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else float(v))


def _safe_float(v, default=0.0):
    """Finite float guard preventing NaN/Inf from entering SVG attributes."""
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _clamp01(u):
    u = _safe_float(u, 0.0)
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else u)


def _lerp(a, b, u):
    return a + (b - a) * u


def _ease(u, name="inout"):
    u = _clamp01(u)
    fn = anim.EASE.get(name)
    if fn is not None:
        return fn(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(n, seed=1):
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _kf_dict(keys, t):
    """Evaluate a piecewise-eased dict keyframe track [(t, dict[, ease]), ...]."""
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for i in range(len(keys) - 1):
        k0, k1 = keys[i], keys[i + 1]
        if t <= k1[0]:
            span = max(1e-6, k1[0] - k0[0])
            u = (t - k0[0]) / span
            ename = k1[2] if len(k1) > 2 else "inout"
            eu = _ease(u, ename)
            d0, d1 = k0[1], k1[1]
            out = {}
            for key in set(d0) | set(d1):
                v0 = d0.get(key, d1.get(key))
                v1 = d1.get(key, d0.get(key))
                if isinstance(v0, (int, float)) and isinstance(v1, (int, float)):
                    out[key] = _lerp(float(v0), float(v1), eu)
                else:
                    out[key] = v1 if u >= 0.5 else v0
            return out
    return dict(keys[-1][1])


# --------------------------------------------------------------------------- KINEMATICS & TRANSFORMS
def _side_leg_ik(dx_fwd, hip_h=532.0, lift=0.0, foot_deg=0.0, L1=LEG_L1, L2=LEG_L2):
    eff_h = max(210.0, float(hip_h) - float(lift) * 105.0)
    d = math.hypot(dx_fwd, eff_h)
    max_d = L1 + L2 - 2.0
    min_d = abs(L1 - L2) + 8.0
    if d > max_d:
        sc = max_d / d
        dx_fwd *= sc
        eff_h *= sc
        d = max_d
    elif d < min_d:
        d = min_d
    cos_al = _clamp((L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d), -1.0, 1.0)
    al = math.acos(cos_al)
    ph = math.atan2(dx_fwd, eff_h)
    th = ph + al
    kx = L1 * math.sin(th)
    ky = L1 * math.cos(th)
    sh = math.atan2(dx_fwd - kx, eff_h - ky)
    return dict(
        thigh=round(math.degrees(th), 2),
        shin=round(math.degrees(sh), 2),
        lift=round(_clamp(lift, 0.0, 1.0), 3),
        foot=round(float(foot_deg), 2),
    )


def _build_side_legs(facing, front_dx, back_dx, hip_h=528.0, front_lift=0.0, back_lift=0.0,
                     front_foot=0.0, back_foot=0.0):
    front_leg = _side_leg_ik(front_dx, hip_h=hip_h, lift=front_lift, foot_deg=front_foot)
    back_leg = _side_leg_ik(back_dx, hip_h=hip_h, lift=back_lift, foot_deg=back_foot)
    if facing >= 0:
        return {"R": front_leg, "L": back_leg}
    return {"L": front_leg, "R": back_leg}


def _build_front_legs(l_thigh=10.0, l_shin=-4.0, r_thigh=10.0, r_shin=-4.0, l_lift=0.0, r_lift=0.0):
    """Build heroic front-view stance legs matching crayon_human.Figure._legs."""
    return {
        "L": dict(thigh=round(float(l_thigh), 2), shin=round(float(l_shin), 2), lift=round(_clamp(l_lift, 0.0, 1.0), 3)),
        "R": dict(thigh=round(float(r_thigh), 2), shin=round(float(r_shin), 2), lift=round(_clamp(r_lift, 0.0, 1.0), 3)),
    }


def _front_arm(side, u_ang, f_ang, hand="fist", hold=None, hold_deg=0.0,
               dy=0.0, hold_dx=0.0, hold_dy=0.0, ul=ARM_UL, fl=ARM_FL, back=False):
    """Construct an Arm for view='front' or view='three_quarter'."""
    return Arm(
        side=side,
        upper=round(float(u_ang), 2),
        fore=round(float(f_ang), 2),
        ul=round(float(ul), 1),
        fl=round(float(fl), 1),
        hand=hand,
        hold=hold,
        hold_angle=round(float(hold_deg), 2),
        dy=round(float(dy), 1),
        hold_dx=round(float(hold_dx), 1),
        hold_dy=round(float(hold_dy), 1),
        back=back,
    )


def _side_arm(which, facing, u_ang, f_ang, hand="fist", hold=None, hold_deg=0.0,
              dy=0.0, hold_dx=0.0, hold_dy=0.0, ul=ARM_UL, fl=ARM_FL):
    fd = 1 if facing >= 0 else -1
    f_safe = max(float(u_ang) + 6.5, float(f_ang))
    if which == "near":
        side = "L" if fd > 0 else "R"
        mult = -1.0
        back = False
    else:
        side = "R" if fd > 0 else "L"
        mult = 1.0
        back = True
    return Arm(
        side=side,
        upper=round(mult * float(u_ang), 2),
        fore=round(mult * f_safe, 2),
        ul=ul,
        fl=fl,
        hand=hand,
        hold=hold,
        hold_angle=round(fd * float(hold_deg), 2),
        dy=round(float(dy), 1),
        hold_dx=round(fd * float(hold_dx), 1),
        hold_dy=round(float(hold_dy), 1),
        back=back,
    )


def _arm_joints_design(which, facing, u_ang, f_ang, ul=ARM_UL, fl=ARM_FL, dy=0.0):
    fd = 1 if facing >= 0 else -1
    is_far = (which == "far")
    sx = DESIGN_HEAD_X + (fd * 14.0 if is_far else -fd * 10.0)
    sy = DESIGN_SHOULDER_Y + float(dy)
    f_safe = max(float(u_ang) + 6.5, float(f_ang))
    ex = sx + fd * ul * math.sin(math.radians(u_ang))
    ey = sy + ul * math.cos(math.radians(u_ang))
    wx = ex + fd * fl * math.sin(math.radians(f_safe))
    wy = ey + fl * math.cos(math.radians(f_safe))
    return (sx, sy), (ex, ey), (wx, wy)


def _arm_wrist_for_figure(arm, view, facing, sw=148.0):
    """Compute exact design-space wrist (wx, wy) matching crayon_human.Figure._arms / _arms_tq."""
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    if vn == "front":
        sw_eff = sw - 8.0 if abs(sw - 148.0) > 1e-3 else 140.0
        _, _, W = arm.joints(sw_eff)
        return W
    if vn == "three_quarter":
        is_far = (arm.sd == fd) or arm.back
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        _, _, W = arm.joints(sw_a)
        return W
    # side view fallback
    is_far = arm.back
    sx = DESIGN_HEAD_X + (fd * 14.0 if is_far else -fd * 10.0)
    sy = DESIGN_SHOULDER_Y + float(arm.dy)
    ex = sx + arm.sd * arm.ul * math.sin(math.radians(arm.upper))
    ey = sy + arm.ul * math.cos(math.radians(arm.upper))
    wx = ex + arm.sd * arm.fl * math.sin(math.radians(arm.fore))
    wy = ey + arm.fl * math.cos(math.radians(arm.fore))
    return (wx, wy)


def _rot_pt(pt, pivot, deg):
    if abs(deg) < 1e-4:
        return (float(pt[0]), float(pt[1]))
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + dx * c - dy * s, pivot[1] + dx * s + dy * c)


def _design_to_screen(pt, px, py, sc, gy, tilt_deg=0.0, lean_deg=0.0,
                      sx=1.0, sy=1.0, upper_body=True, head_tilt_deg=0.0):
    x, y = float(pt[0]), float(pt[1])
    if abs(head_tilt_deg) > 1e-3:
        x, y = _rot_pt((x, y), DESIGN_HEAD_PIVOT, head_tilt_deg)
    if upper_body and abs(tilt_deg) > 1e-3:
        x, y = _rot_pt((x, y), DESIGN_TILT_PIVOT, tilt_deg)
    x = px + (x - DESIGN_HEAD_X) * sc
    y = py + (y - DESIGN_HEAD_Y) * sc
    dx1 = (x - px) * sx
    dy1 = (y - gy) * sy
    if abs(lean_deg) > 1e-3:
        rad = math.radians(lean_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx1, dy1 = dx1 * c - dy1 * s, dx1 * s + dy1 * c
    return (px + dx1, gy + dy1)


def _smooth_polyline(pts):
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        d += f" Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}"
    d += f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    return d


def _tapered_ribbon_path(pts, max_half_w=18.0):
    n = len(pts)
    if n < 2:
        return ""
    left_pts, right_pts = [], []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        profile = (u ** 1.3) * (1.0 - 0.55 * max(0.0, (u - 0.78) / 0.22) ** 1.4)
        hw = max_half_w * profile
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
    rp = right_pts[::-1]
    return (
        f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        + "".join(
            f" Q{left_pts[i][0]:.1f} {left_pts[i][1]:.1f} "
            f"{0.5 * (left_pts[i][0] + left_pts[i + 1][0]):.1f} {0.5 * (left_pts[i][1] + left_pts[i + 1][1]):.1f}"
            for i in range(1, len(left_pts) - 1)
        )
        + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
        + "".join(
            f" Q{rp[i][0]:.1f} {rp[i][1]:.1f} "
            f"{0.5 * (rp[i][0] + rp[i + 1][0]):.1f} {0.5 * (rp[i][1] + rp[i + 1][1]):.1f}"
            for i in range(1, len(rp) - 1)
        )
        + f" L{pts[0][0]:.1f} {pts[0][1]:.1f} Z"
    )


def _star4(cx, cy, r_outer, r_inner=None, color="#f7edd8", op=0.95, rot=0.0):
    ri = r_inner if r_inner is not None else r_outer * 0.24
    pts = []
    for i in range(8):
        ang = math.radians(rot + i * 45.0)
        r = r_outer if (i % 2 == 0) else ri
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="{color}" opacity="{op:.3f}" stroke="none"/>'


def _make_state(move_name, phase, facing, stage, arms, legs, view="side", **kw):
    fd = 1 if facing >= 0 else -1
    vn = _normalize_view(view)
    hip_h = float(kw.get("hip_h", 528.0))
    dy_hip = 532.0 - hip_h
    jump_dy = float(kw.get("jump_dy", 0.0))
    sx, sy = anim.squash_stretch(kw.get("squash_amt", 0.0), max_delta=0.085)

    if vn == "side":
        u_n, f_n = kw.get("near_arm_angles", (24.0, 56.0))
        u_f, f_f = kw.get("far_arm_angles", (20.0, 48.0))
        _, _, wn = _arm_joints_design("near", fd, u_n, f_n, dy=kw.get("near_dy", 0.0))
        _, _, wf = _arm_joints_design("far", fd, u_f, f_f, dy=kw.get("far_dy", 0.0))
        primary_idx = 1
        secondary_idx = 0
    else:
        primary_idx = int(kw.get("primary_arm_idx", 1 if len(arms) > 1 else 0))
        secondary_idx = 0 if primary_idx == 1 else (1 if len(arms) > 1 else 0)
        wn = _arm_wrist_for_figure(arms[primary_idx], vn, fd, sw=148.0)
        wf = _arm_wrist_for_figure(arms[secondary_idx], vn, fd, sw=148.0)

    return dict(
        move=move_name,
        view=vn,
        phase=round(_clamp01(phase), 4),
        stage=stage,
        facing=fd,
        arms=arms,
        legs=legs,
        primary_arm_idx=primary_idx,
        secondary_arm_idx=secondary_idx,
        dx=round(fd * float(kw.get("dx", 0.0)), 2),
        dy=round(dy_hip + jump_dy, 2),
        hip_h=round(hip_h, 2),
        tilt=round(fd * float(kw.get("tilt", 0.0)), 2),
        lean=round(fd * float(kw.get("lean", 0.0)), 2),
        head_tilt=round(fd * float(kw.get("head_tilt", 0.0)), 2),
        squash_x=sx,
        squash_y=sy,
        expression=kw.get("expression", "calm"),
        mouth=kw.get("mouth", "soft"),
        brow_dy=round(float(kw.get("brow_dy", 0.0)), 2),
        lid=kw.get("lid", None),
        gaze=(round(fd * float(kw.get("gaze_x", 5.0)), 1), round(float(kw.get("gaze_y", 0.0)), 1)),
        hair_sway=round(fd * float(kw.get("hair_sway", 0.0)), 2),
        cloth_sway=round(fd * float(kw.get("cloth_sway", 0.0)), 2),
        pallu_sway=round(fd * float(kw.get("pallu_sway", 0.0)), 2),
        neck_sway=round(fd * float(kw.get("neck_sway", 0.0)), 2),
        jewel_sway=round(fd * float(kw.get("jewel_sway", 0.0)), 2),
        hand_near_design=wn,
        hand_far_design=wf,
        fx_spec=kw.get("fx_spec", {}),
    )


# ===========================================================================
# MOVE 1: PASHA LASSO WHIRL (Varuna / Yama / Ganesha golden rope noose)
# ===========================================================================
def pasha_lasso_whirl(phase, facing=1, view="side"):
    """Golden Pasha noose:
      0.00-0.46 : Continuous elliptical overhead spinning lasso loop + golden glint (clear of crown!)
      0.46-0.76 : Coiled lunge whipping the golden rope forward (or toward viewer in front view) in an S-curve
      0.76-1.00 : Snaring a target ahead (or camera-plane foreground in front view) with glowing golden coils
    """
    u = _clamp01(phase)
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1

    whirl_u = _clamp01(u / 0.46)
    whirl_theta = whirl_u * 2.25 * 2.0 * math.pi
    whirl_fade = 1.0 - _ease(_clamp01((u - 0.40) / 0.08), "inout")

    if u < 0.46:
        stage = "overhead_whirl"
    elif u < 0.76:
        stage = "whip_wave"
    else:
        stage = "snare_coils"

    dust_prog = _clamp01((u - 0.50) / 0.34) if u >= 0.50 else -1.0
    fx = dict(
        kind="pasha",
        view=vn,
        u=u,
        stage=stage,
        whirl_theta=whirl_theta,
        whip_u=_clamp01((u - 0.46) / 0.30) if u >= 0.46 else 0.0,
        snare_u=_clamp01((u - 0.76) / 0.24) if u >= 0.76 else 0.0,
        dust_progress=dust_prog,
    )

    if vn == "side":
        orbit_u = 10.0 * math.cos(whirl_theta) * whirl_fade
        orbit_f = 14.0 * math.sin(whirl_theta) * whirl_fade
        keys = [
            (0.00, dict(u_n=132, f_n=154, u_f=34, f_f=86,  f_dx=68,  b_dx=-76,  hip=524, dx=-18, tilt=-3,  lean=-1, ht=-4,  sq=0.015, hair=-6,  cloth=-4,  expr="stern", mouth="stern")),
            (0.22, dict(u_n=138, f_n=160, u_f=40, f_f=92,  f_dx=74,  b_dx=-84,  hip=518, dx=-22, tilt=-5,  lean=-2, ht=-5,  sq=0.02,  hair=-10, cloth=-8,  expr="stern", mouth="stern")),
            (0.42, dict(u_n=148, f_n=172, u_f=48, f_f=102, f_dx=62,  b_dx=-96,  hip=506, dx=-32, tilt=-10, lean=-4, ht=-7,  sq=-0.03, hair=-16, cloth=-12, expr="angry", mouth="grit")),
            (0.54, dict(u_n=112, f_n=126, u_f=-18, f_f=24, f_dx=128, b_dx=-118, hip=474, dx=34,  tilt=16,  lean=7,  ht=4,   sq=0.05,  hair=24,  cloth=20,  expr="angry", mouth="grit")),
            (0.68, dict(u_n=92,  f_n=102, u_f=-26, f_f=16, f_dx=146, b_dx=-126, hip=466, dx=54,  tilt=20,  lean=8,  ht=5,   sq=0.03,  hair=28,  cloth=24,  expr="angry", mouth="grit")),
            (0.80, dict(u_n=82,  f_n=94,  u_f=18, f_f=62,  f_dx=132, b_dx=-122, hip=482, dx=30,  tilt=5,   lean=2,  ht=1,   sq=-0.03, hair=12,  cloth=10,  expr="stern", mouth="stern")),
            (1.00, dict(u_n=76,  f_n=92,  u_f=28, f_f=76,  f_dx=118, b_dx=-112, hip=494, dx=14,  tilt=-4,  lean=-2, ht=-2,  sq=-0.02, hair=4,   cloth=4,   expr="stern", mouth="stern")),
        ]
        k = _kf_dict(keys, u)
        u_n = k["u_n"] + orbit_u
        f_n = max(u_n + 8.0, k["f_n"] + orbit_f)
        arms = [
            _side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
            _side_arm("near", facing, u_n, f_n, hand="fist", hold=None),
        ]
        legs = _build_side_legs(
            facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
            front_lift=0.12 * math.sin(math.pi * _clamp01((u - 0.44) / 0.16)) if 0.44 <= u <= 0.60 else 0.0,
        )
        return _make_state(
            "pasha_lasso_whirl", u, facing, stage, arms, legs, view="side",
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
            head_tilt=k["ht"], squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=3.5 if stage != "overhead_whirl" else 1.5,
            gaze_x=8.0, gaze_y=-4.0 if stage == "overhead_whirl" else 0.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.45,
            near_arm_angles=(u_n, f_n), far_arm_angles=(k["u_f"], k["f_f"]),
            fx_spec=fx,
        )

    # ---- FRONT & THREE_QUARTER VIEWS ----
    # Primary weapon arm: viewer's right ('R') for front when facing>=0, or near arm ('L' when fd>0) for 3/4
    w_side = ("R" if fd > 0 else "L") if vn == "front" else ("L" if fd > 0 else "R")
    o_side = "L" if w_side == "R" else "R"

    orbit_u = 8.0 * math.cos(whirl_theta) * whirl_fade
    orbit_f = 12.0 * math.sin(whirl_theta) * whirl_fade

    if vn == "front":
        keys = [
            (0.00, dict(uw=138, fw=168, ul=192, fl=188, uo=28, fo=12,  hip=526, dx=0,   tilt=-2, lean=-1, ht=-2, sq=0.015, lt=10, rt=12, hair=-5,  cloth=-4,  expr="stern", mouth="stern")),
            (0.24, dict(uw=144, fw=172, ul=192, fl=188, uo=34, fo=18,  hip=522, dx=-4,  tilt=-4, lean=-1, ht=-3, sq=0.02,  lt=11, rt=13, hair=-8,  cloth=-6,  expr="stern", mouth="stern")),
            (0.42, dict(uw=152, fw=176, ul=188, fl=184, uo=44, fo=24,  hip=514, dx=-8,  tilt=-6, lean=-2, ht=-4, sq=-0.02, lt=12, rt=14, hair=-12, cloth=-10, expr="angry", mouth="grit")),
            (0.56, dict(uw=74,  fw=34,  ul=156, fl=142, uo=52, fo=36,  hip=504, dx=6,   tilt=5,  lean=2,  ht=2,  sq=0.045, lt=16, rt=16, hair=16,  cloth=14,  expr="angry", mouth="grit")),
            (0.70, dict(uw=58,  fw=18,  ul=148, fl=134, uo=48, fo=28,  hip=500, dx=8,   tilt=6,  lean=3,  ht=2,  sq=0.035, lt=17, rt=17, hair=18,  cloth=16,  expr="angry", mouth="grit")),
            (0.84, dict(uw=46,  fw=-18, ul=168, fl=156, uo=32, fo=-14, hip=512, dx=2,   tilt=-2, lean=-1, ht=0,  sq=-0.02, lt=14, rt=14, hair=6,   cloth=6,   expr="stern", mouth="stern")),
            (1.00, dict(uw=42,  fw=-22, ul=172, fl=162, uo=28, fo=-10, hip=518, dx=0,   tilt=-2, lean=-1, ht=-1, sq=-0.01, lt=12, rt=12, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        ]
    else:
        # three_quarter: weapon on near arm (front of torso) sweeping overhead then diagonally forward!
        keys = [
            (0.00, dict(uw=132, fw=162, ul=192, fl=188, uo=24, fo=52,  hip=526, dx=-8,  tilt=-3, lean=-1, ht=-3, sq=0.015, lt=10, rt=12, hair=-6,  cloth=-4,  expr="stern", mouth="stern")),
            (0.24, dict(uw=138, fw=168, ul=192, fl=188, uo=30, fo=60,  hip=522, dx=-12, tilt=-5, lean=-2, ht=-4, sq=0.02,  lt=11, rt=13, hair=-10, cloth=-8,  expr="stern", mouth="stern")),
            (0.42, dict(uw=146, fw=174, ul=188, fl=184, uo=38, fo=70,  hip=514, dx=-16, tilt=-7, lean=-3, ht=-5, sq=-0.02, lt=12, rt=14, hair=-14, cloth=-10, expr="angry", mouth="grit")),
            (0.56, dict(uw=-48, fw=-84, ul=172, fl=168, uo=34, fo=68,  hip=502, dx=16,  tilt=8,  lean=3,  ht=3,  sq=0.045, lt=15, rt=15, hair=18,  cloth=16,  expr="angry", mouth="grit")),
            (0.70, dict(uw=-62, fw=-96, ul=174, fl=172, uo=26, fo=54,  hip=498, dx=22,  tilt=10, lean=4,  ht=3,  sq=0.03,  lt=16, rt=16, hair=20,  cloth=18,  expr="angry", mouth="grit")),
            (0.84, dict(uw=-44, fw=-74, ul=178, fl=172, uo=22, fo=46,  hip=510, dx=10,  tilt=2,  lean=1,  ht=1,  sq=-0.02, lt=13, rt=13, hair=8,   cloth=8,   expr="stern", mouth="stern")),
            (1.00, dict(uw=-38, fw=-68, ul=182, fl=174, uo=20, fo=42,  hip=516, dx=4,   tilt=-2, lean=-1, ht=-1, sq=-0.01, lt=12, rt=12, hair=4,   cloth=4,   expr="stern", mouth="stern")),
        ]

    k = _kf_dict(keys, u)
    uw = k["uw"] + orbit_u
    fw = k["fw"] + orbit_f

    arms = [
        _front_arm(o_side, k["uo"], k["fo"], hand="open", back=(vn == "three_quarter")),
        _front_arm(w_side, uw, fw, hand="fist", ul=k["ul"], fl=k["fl"], back=False),
    ]
    legs = _build_front_legs(l_thigh=k["lt"], l_shin=-4.0, r_thigh=k["rt"], r_shin=-4.0) if vn == "front" else None

    return _make_state(
        "pasha_lasso_whirl", u, facing, stage, arms, legs, view=vn,
        primary_arm_idx=1,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
        head_tilt=k["ht"], squash_amt=k["sq"],
        expression=k["expr"], mouth=k["mouth"],
        brow_dy=3.0 if stage != "overhead_whirl" else 1.2,
        gaze_x=0.0 if vn == "front" else 6.0,
        gaze_y=-3.0 if stage == "overhead_whirl" else 0.0,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        fx_spec=fx,
    )


# ===========================================================================
# MOVE 2: SHANKHA BLOW CALL (Vishnu / Krishna / Arjuna Panchajanya conch)
# ===========================================================================
def shankha_blow_call(phase, facing=1, view="side"):
    """Panchajanya Conch Call:
      0.00-0.26 : Reverently raising the white sacred conch from chest to lips
      0.26-0.36 : Lip contact, head tilting slightly back, cheeks puffing with breath
      0.36-0.86 : Heroic sustained blow unleashing expanding concentric golden-white sound-wave rings + motes
      0.86-1.00 : Resonant echo & graceful lowering as outer rings shimmer away
    """
    u = _clamp01(phase)
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1

    blow_env = 0.0
    if 0.34 <= u <= 0.88:
        b_in = _ease(_clamp01((u - 0.34) / 0.08), "out")
        b_out = 1.0 - _ease(_clamp01((u - 0.80) / 0.08), "in")
        blow_env = b_in * b_out
    vib = math.sin(u * 28.0 * math.pi) * 1.35 * blow_env

    if u < 0.24:
        cheek_puff = 0.0
    elif u < 0.36:
        cheek_puff = _ease((u - 0.24) / 0.12, "out")
    elif u < 0.84:
        cheek_puff = 0.94 + 0.06 * math.sin((u - 0.36) * 14.0 * math.pi)
    else:
        cheek_puff = 1.0 - _ease((u - 0.84) / 0.16, "inout")

    if u < 0.26:
        stage = "raise_conch"
        lip_lock = _ease(u / 0.26, "inout")
    elif u < 0.36:
        stage = "inhale_seal"
        lip_lock = 1.0
    elif u < 0.86:
        stage = "divine_call"
        lip_lock = 1.0
    else:
        stage = "echo_lower"
        lip_lock = 1.0 - _ease((u - 0.85) / 0.15, "inout") if u >= 0.85 else 1.0

    fx = dict(
        kind="shankha",
        view=vn,
        u=u,
        stage=stage,
        lip_lock=lip_lock,
        cheek_puff=cheek_puff,
        blow_env=blow_env,
        vib=vib,
        sound_u=_clamp01((u - 0.32) / 0.68) if u >= 0.32 else 0.0,
    )

    if vn == "side":
        keys = [
            (0.00, dict(u_n=30, f_n=108, u_f=48, f_f=118, f_dx=64, b_dx=-64, hip=530, dx=0,  tilt=1,   lean=0,  ht=2,    sq=0.00,  hair=0,  cloth=0,  expr="calm",  mouth="soft", lid=0.05)),
            (0.24, dict(u_n=58, f_n=158, u_f=76, f_f=144, f_dx=68, b_dx=-68, hip=528, dx=-4, tilt=-2,  lean=-1, ht=-5,   sq=0.025, hair=-4, cloth=-2, expr="calm",  mouth="mm",   lid=0.25)),
            (0.36, dict(u_n=62, f_n=164, u_f=80, f_f=148, f_dx=72, b_dx=-72, hip=524, dx=-8, tilt=-6,  lean=-2, ht=-10,  sq=0.038, hair=-8, cloth=-6, expr="stern", mouth="mm",   lid=0.58)),
            (0.62, dict(u_n=64, f_n=166, u_f=82, f_f=150, f_dx=74, b_dx=-74, hip=522, dx=-10,tilt=-7,  lean=-3, ht=-12,  sq=0.042, hair=-14,cloth=-12,expr="stern", mouth="mm",   lid=0.62)),
            (0.84, dict(u_n=61, f_n=163, u_f=79, f_f=147, f_dx=70, b_dx=-70, hip=525, dx=-7, tilt=-5,  lean=-2, ht=-9,   sq=0.03,  hair=-10,cloth=-8, expr="calm",  mouth="mm",   lid=0.45)),
            (1.00, dict(u_n=40, f_n=126, u_f=56, f_f=122, f_dx=64, b_dx=-64, hip=530, dx=0,  tilt=-1,  lean=0,  ht=-2,   sq=0.00,  hair=-2, cloth=-2, expr="calm",  mouth="soft", lid=0.10)),
        ]
        k = _kf_dict(keys, u)
        u_n = k["u_n"] + vib * 0.45
        f_n = max(u_n + 8.0, k["f_n"] + vib * 0.55)
        u_f = k["u_f"] + vib * 0.35
        f_f = max(u_f + 8.0, k["f_f"] + vib * 0.40)

        arms = [
            _side_arm("far", facing, u_f, f_f, hand="open", hold=None),
            _side_arm("near", facing, u_n, f_n, hand="fist", hold=None),
        ]
        legs = _build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"])
        return _make_state(
            "shankha_blow_call", u, facing, stage, arms, legs, view="side",
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
            head_tilt=k["ht"], squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            lid=k["lid"], brow_dy=1.0 if blow_env > 0.3 else 0.0,
            gaze_x=6.0, gaze_y=-4.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.5,
            near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, k["f_f"]),
            fx_spec=fx,
        )

    # ---- FRONT & THREE_QUARTER VIEWS ----
    if vn == "front":
        # Both hands symmetrically raised & foreshortened to cradle the Panchajanya conch right at the lips (540, 868)
        keys = [
            (0.00, dict(uL=22, fL=-112, uR=22, fR=-112, ul=175, fl=165, hip=530, tilt=0,  ht=0,  sq=0.00,  hair=0,  cloth=0,  expr="calm",  mouth="soft", lid=0.05)),
            (0.24, dict(uL=54, fL=-138, uR=54, fR=-138, ul=158, fl=156, hip=528, tilt=0,  ht=-2, sq=0.025, hair=-3, cloth=-2, expr="calm",  mouth="mm",   lid=0.25)),
            (0.36, dict(uL=58, fL=-140, uR=58, fR=-140, ul=154, fl=154, hip=524, tilt=0,  ht=-4, sq=0.038, hair=-6, cloth=-5, expr="stern", mouth="mm",   lid=0.55)),
            (0.62, dict(uL=60, fL=-142, uR=60, fR=-142, ul=152, fl=152, hip=522, tilt=0,  ht=-5, sq=0.042, hair=-9, cloth=-8, expr="stern", mouth="mm",   lid=0.60)),
            (0.84, dict(uL=56, fL=-139, uR=56, fR=-139, ul=156, fl=155, hip=525, tilt=0,  ht=-3, sq=0.028, hair=-6, cloth=-5, expr="calm",  mouth="mm",   lid=0.42)),
            (1.00, dict(uL=32, fL=-118, uR=32, fR=-118, ul=172, fl=162, hip=530, tilt=0,  ht=0,  sq=0.00,  hair=-1, cloth=-1, expr="calm",  mouth="soft", lid=0.10)),
        ]
        k = _kf_dict(keys, u)
        arms = [
            _front_arm("L", k["uL"] + vib * 0.4, k["fL"] - vib * 0.4, hand="fist", ul=k["ul"], fl=k["fl"]),
            _front_arm("R", k["uR"] + vib * 0.4, k["fR"] - vib * 0.4, hand="fist", ul=k["ul"], fl=k["fl"]),
        ]
        legs = _build_front_legs(l_thigh=10.0, l_shin=-4.0, r_thigh=10.0, r_shin=-4.0)
        return _make_state(
            "shankha_blow_call", u, facing, stage, arms, legs, view="front",
            primary_arm_idx=1,
            dx=0.0, hip_h=k["hip"], tilt=0.0, lean=0.0,
            head_tilt=k["ht"], squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            lid=k["lid"], brow_dy=1.2 if blow_env > 0.3 else 0.0,
            gaze_x=0.0, gaze_y=-2.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
            fx_spec=fx,
        )

    # three_quarter: near arm + far arm cradle the conch toward facing direction at lips
    near_side = "L" if fd > 0 else "R"
    far_side = "R" if fd > 0 else "L"
    keys = [
        (0.00, dict(uN=18, fN=-108, uF=32, fF=-118, ul=176, fl=168, hip=530, dx=0,  tilt=1,  lean=0,  ht=1,  sq=0.00,  hair=0,  cloth=0,  expr="calm",  mouth="soft", lid=0.05)),
        (0.24, dict(uN=42, fN=-132, uF=64, fF=-142, ul=162, fl=158, hip=528, dx=-3, tilt=-2, lean=-1, ht=-4, sq=0.025, hair=-4, cloth=-2, expr="calm",  mouth="mm",   lid=0.25)),
        (0.36, dict(uN=46, fN=-136, uF=68, fF=-146, ul=158, fl=156, hip=524, dx=-6, tilt=-5, lean=-2, ht=-7, sq=0.038, hair=-8, cloth=-6, expr="stern", mouth="mm",   lid=0.56)),
        (0.62, dict(uN=48, fN=-138, uF=70, fF=-148, ul=156, fl=154, hip=522, dx=-7, tilt=-6, lean=-2, ht=-9, sq=0.042, hair=-12,cloth=-10,expr="stern", mouth="mm",   lid=0.60)),
        (0.84, dict(uN=45, fN=-135, uF=67, fF=-145, ul=160, fl=156, hip=525, dx=-5, tilt=-4, lean=-1, ht=-6, sq=0.028, hair=-8, cloth=-6, expr="calm",  mouth="mm",   lid=0.42)),
        (1.00, dict(uN=26, fN=-114, uF=42, fF=-122, ul=174, fl=166, hip=530, dx=0,  tilt=-1, lean=0,  ht=-1, sq=0.00,  hair=-2, cloth=-2, expr="calm",  mouth="soft", lid=0.10)),
    ]
    k = _kf_dict(keys, u)
    arms = [
        _front_arm(far_side, k["uF"] + vib * 0.35, k["fF"] - vib * 0.35, hand="open", ul=k["ul"], fl=k["fl"], back=True),
        _front_arm(near_side, k["uN"] + vib * 0.45, k["fN"] - vib * 0.45, hand="fist", ul=k["ul"], fl=k["fl"], back=False),
    ]
    return _make_state(
        "shankha_blow_call", u, facing, stage, arms, None, view="three_quarter",
        primary_arm_idx=1,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
        head_tilt=k["ht"], squash_amt=k["sq"],
        expression=k["expr"], mouth=k["mouth"],
        lid=k["lid"], brow_dy=1.0 if blow_env > 0.3 else 0.0,
        gaze_x=5.0, gaze_y=-3.0,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        fx_spec=fx,
    )


# ===========================================================================
# MOVE 3: DAMARU COSMIC BEAT (Shiva's sacred hourglass drum)
# ===========================================================================
def damaru_cosmic_beat(phase, facing=1, view="side"):
    """Shiva's Damaru Cosmic Rhythm:
      Rapid rhythmic wrist-flick back-and-forth rotation (3 full double-beats = 6 strikes
      across phase 0..1) with swinging striker beads on cords hitting both drumheads,
      emitting expanding concentric warm-gold harmonic / cosmic rhythm rings and sparks!
    """
    u = _clamp01(phase)
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1

    cycles = 3.0
    ang_rad = u * cycles * 2.0 * math.pi
    s_raw = math.sin(ang_rad)
    flick_wave = math.copysign(abs(s_raw) ** 0.65, s_raw)
    drum_rot_deg = 38.0 * flick_wave

    bead_wave = math.sin(ang_rad - 0.72)
    beat_phase = (u * cycles * 2.0) % 1.0
    top_strike = math.exp(-((flick_wave - 1.0) / 0.30) ** 2)
    bot_strike = math.exp(-((flick_wave + 1.0) / 0.30) ** 2)
    strike_energy = max(top_strike, bot_strike)

    pulse = math.sin(ang_rad * 0.5)
    bounce = abs(math.sin(ang_rad))
    hip_h = 516.0 - 12.0 * bounce
    hair_sway = 12.0 * math.sin(ang_rad - 0.6)
    cloth_sway = 10.0 * math.sin(ang_rad - 0.8)
    stage = "top_strike" if flick_wave >= 0.0 else "bottom_strike"

    fx = dict(
        kind="damaru",
        view=vn,
        u=u,
        cycles=cycles,
        drum_rot_deg=drum_rot_deg,
        flick_wave=flick_wave,
        bead_wave=bead_wave,
        top_strike=top_strike,
        bot_strike=bot_strike,
        strike_energy=strike_energy,
        beat_phase=beat_phase,
    )

    if vn == "side":
        u_n = 96.0 + 7.0 * flick_wave
        f_n = 132.0 + 13.0 * flick_wave
        u_f = -36.0 - 7.0 * pulse
        f_f = -6.0 - 9.0 * pulse
        tilt = -3.0 + 5.0 * pulse
        head_tilt = -3.0 + 4.5 * math.sin(ang_rad - 0.35)
        arms = [
            _side_arm("far", facing, u_f, f_f, hand="open", hold=None),
            _side_arm("near", facing, u_n, f_n, hand="fist", hold=None),
        ]
        legs = _build_side_legs(
            facing,
            front_dx=96.0 + 8.0 * pulse,
            back_dx=-90.0 - 6.0 * pulse,
            hip_h=hip_h,
            front_lift=0.06 * bounce,
        )
        return _make_state(
            "damaru_cosmic_beat", u, facing, stage, arms, legs, view="side",
            dx=4.0 * pulse, hip_h=hip_h, tilt=tilt, lean=2.0 * pulse,
            head_tilt=head_tilt, squash_amt=-0.028 * bounce + 0.015,
            expression="calm", mouth="smile",
            lid=0.22 + 0.14 * strike_energy, brow_dy=-1.5 * strike_energy,
            gaze_x=7.0, gaze_y=-3.0,
            hair_sway=hair_sway, cloth_sway=cloth_sway, pallu_sway=cloth_sway * 1.5,
            near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
            fx_spec=fx,
        )

    # ---- FRONT & THREE_QUARTER VIEWS ----
    # Shiva holds Damaru raised cleanly on his right hand (viewer's left 'L' when fd>0)
    # with sculptural Tandava Abhaya/Gajahasta counter-arm on the opposite side!
    w_side = "L" if fd > 0 else "R"
    o_side = "R" if w_side == "L" else "L"

    if vn == "front":
        uw = 104.0 + 7.5 * flick_wave
        fw = 152.0 + 12.0 * flick_wave
        uo = 54.0 + 6.0 * pulse
        fo = 78.0 + 8.0 * pulse
        arms = [
            _front_arm(o_side, uo, fo, hand="open", ul=192, fl=186),
            _front_arm(w_side, uw, fw, hand="fist", ul=192, fl=186),
        ]
        legs = _build_front_legs(
            l_thigh=14.0 + 2.0 * pulse, l_shin=-6.0,
            r_thigh=14.0 - 2.0 * pulse, r_shin=-6.0,
            r_lift=0.06 * bounce,
        )
        return _make_state(
            "damaru_cosmic_beat", u, facing, stage, arms, legs, view="front",
            primary_arm_idx=1,
            dx=2.0 * pulse, hip_h=hip_h, tilt=2.5 * pulse, lean=1.2 * pulse,
            head_tilt=3.5 * math.sin(ang_rad - 0.35),
            squash_amt=-0.025 * bounce + 0.014,
            expression="calm", mouth="smile",
            lid=0.20 + 0.14 * strike_energy, brow_dy=-1.4 * strike_energy,
            gaze_x=0.0, gaze_y=-2.0,
            hair_sway=hair_sway, cloth_sway=cloth_sway, pallu_sway=cloth_sway * 1.4,
            fx_spec=fx,
        )

    # three_quarter: near arm raised holding Damaru clearly away from face/topknot
    uw = 100.0 + 7.0 * flick_wave
    fw = 148.0 + 12.0 * flick_wave
    uo = 54.0 + 6.0 * pulse
    fo = 88.0 + 8.0 * pulse
    arms = [
        _front_arm(o_side, uo, fo, hand="open", ul=190, fl=184, back=True),
        _front_arm(w_side, uw, fw, hand="fist", ul=192, fl=186, back=False),
    ]
    return _make_state(
        "damaru_cosmic_beat", u, facing, stage, arms, None, view="three_quarter",
        primary_arm_idx=1,
        dx=3.0 * pulse, hip_h=hip_h, tilt=-2.0 + 4.0 * pulse, lean=1.6 * pulse,
        head_tilt=-2.0 + 4.0 * math.sin(ang_rad - 0.35),
        squash_amt=-0.025 * bounce + 0.014,
        expression="calm", mouth="smile",
        lid=0.20 + 0.14 * strike_energy, brow_dy=-1.4 * strike_energy,
        gaze_x=5.0, gaze_y=-2.5,
        hair_sway=hair_sway, cloth_sway=cloth_sway, pallu_sway=cloth_sway * 1.4,
        fx_spec=fx,
    )


# ===========================================================================
# MOVE 4: ANKUSHA COMMAND (Jeweled Golden Elephant Goad Commanding Arc)
# ===========================================================================
def ankusha_command(phase, facing=1, view="side"):
    """Regal Ankusha Command:
      0.00-0.22 : Composed sovereign poise, jeweled golden Ankusha held diagonally ready
      0.22-0.56 : Grand commanding upward-forward sweeping arc / forward strike with golden motion ribbon
      0.56-0.84 : Regal apex command hold with travelling specular star-glint & subtle divine aura
      0.84-1.00 : Composed authoritative settle as the golden aura softly breathes
    """
    u = _clamp01(phase)
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1

    if u < 0.22:
        stage = "poise"
    elif u < 0.56:
        stage = "command_arc"
    elif u < 0.84:
        stage = "apex_command"
    else:
        stage = "regal_settle"

    glint_u = _clamp01((u - 0.46) / 0.40) if u >= 0.46 else -1.0
    aura_env = 0.0
    if u >= 0.40:
        a_in = _ease(_clamp01((u - 0.40) / 0.18), "out")
        a_out = 1.0 - 0.25 * _ease(_clamp01((u - 0.84) / 0.16), "inout")
        aura_env = a_in * a_out
    tassel_deg = -18.0 * math.sin(math.pi * _clamp01((u - 0.20) / 0.46)) + 5.0 * math.sin(u * 4.0 * math.pi)

    if vn == "side":
        keys = [
            (0.00, dict(u_n=28,  f_n=62,  h_deg=58,  u_f=22, f_f=54,  f_dx=66, b_dx=-72, hip=530, dx=-6, tilt=3,   lean=1,  ht=2,   sq=0.00,  hair=2,   cloth=2,   expr="calm",  mouth="soft")),
            (0.18, dict(u_n=22,  f_n=50,  h_deg=70,  u_f=26, f_f=64,  f_dx=64, b_dx=-76, hip=522, dx=-12,tilt=6,   lean=2,  ht=3,   sq=-0.025,hair=-4,  cloth=-3,  expr="stern", mouth="stern")),
            (0.40, dict(u_n=68,  f_n=98,  h_deg=44,  u_f=34, f_f=86,  f_dx=86, b_dx=-82, hip=518, dx=10, tilt=-2,  lean=-1, ht=-3,  sq=0.03,  hair=-14, cloth=-12, expr="stern", mouth="stern")),
            (0.58, dict(u_n=104, f_n=136, h_deg=26,  u_f=42, f_f=104, f_dx=96, b_dx=-86, hip=526, dx=18, tilt=-6,  lean=-2, ht=-6,  sq=0.038, hair=-18, cloth=-15, expr="stern", mouth="stern")),
            (0.76, dict(u_n=101, f_n=133, h_deg=29,  u_f=40, f_f=100, f_dx=94, b_dx=-86, hip=528, dx=16, tilt=-5,  lean=-2, ht=-5,  sq=0.025, hair=-10, cloth=-8,  expr="calm",  mouth="soft")),
            (1.00, dict(u_n=92,  f_n=124, h_deg=35,  u_f=36, f_f=92,  f_dx=88, b_dx=-84, hip=530, dx=12, tilt=-3,  lean=-1, ht=-3,  sq=0.01,  hair=-4,  cloth=-4,  expr="calm",  mouth="soft")),
        ]
        k = _kf_dict(keys, u)
        smear_pts = []
        smear_alpha = 0.0
        if 0.24 <= u <= 0.62:
            smear_alpha = 0.72 * math.sin(math.pi * _clamp01((u - 0.24) / 0.38))
            for j in range(6):
                uj = max(0.16, u - (5 - j) * 0.045)
                kj = _kf_dict(keys, uj)
                _, _, wj = _arm_joints_design("near", facing, kj["u_n"], kj["f_n"])
                ang_rad = math.radians(fd * kj["h_deg"])
                tip_j = (wj[0] + 280.0 * math.sin(ang_rad), wj[1] - 280.0 * math.cos(ang_rad))
                smear_pts.append((tip_j, kj["tilt"], kj["dx"], 532.0 - kj["hip"]))

        arms = [
            _side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
            _side_arm("near", facing, k["u_n"], k["f_n"], hand="fist", hold=None),
        ]
        legs = _build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"])
        fx = dict(
            kind="ankusha",
            view="side",
            u=u,
            stage=stage,
            hold_deg=k["h_deg"],
            tassel_deg=tassel_deg,
            glint_u=glint_u,
            aura_env=aura_env,
            smear_pts=smear_pts,
            smear_alpha=smear_alpha,
        )
        return _make_state(
            "ankusha_command", u, facing, stage, arms, legs, view="side",
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
            head_tilt=k["ht"], squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=-1.5 if stage in ("command_arc", "apex_command") else 0.0,
            gaze_x=8.0, gaze_y=-3.0 if stage in ("command_arc", "apex_command") else 0.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
            near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
            fx_spec=fx,
        )

    # ---- FRONT & THREE_QUARTER VIEWS ----
    w_side = ("R" if fd > 0 else "L") if vn == "front" else ("L" if fd > 0 else "R")
    o_side = "L" if w_side == "R" else "R"

    if vn == "front":
        # Sovereign front commanding raise & outward-forward strike (100% clear of Kirita crown!)
        keys = [
            (0.00, dict(uw=32,  fw=18,  h_deg=38,  f_sc=0.96, ul=192, fl=188, uo=22, fo=12,  hip=530, dx=0,  tilt=1,  lean=0,  ht=1,  sq=0.00,  lt=10, rt=10, hair=2,   cloth=2,   expr="calm",  mouth="soft")),
            (0.18, dict(uw=118, fw=142, h_deg=32,  f_sc=0.98, ul=190, fl=186, uo=30, fo=18,  hip=524, dx=-4, tilt=-3, lean=-1, ht=-2, sq=-0.02, lt=11, rt=12, hair=-6,  cloth=-5,  expr="stern", mouth="stern")),
            (0.40, dict(uw=96,  fw=118, h_deg=24,  f_sc=1.10, ul=180, fl=174, uo=38, fo=26,  hip=516, dx=4,  tilt=2,  lean=1,  ht=-1, sq=0.032, lt=14, rt=14, hair=-12, cloth=-10, expr="stern", mouth="stern")),
            (0.58, dict(uw=88,  fw=110, h_deg=20,  f_sc=1.16, ul=176, fl=168, uo=44, fo=34,  hip=520, dx=6,  tilt=3,  lean=1,  ht=-2, sq=0.038, lt=15, rt=15, hair=-14, cloth=-12, expr="stern", mouth="stern")),
            (0.76, dict(uw=90,  fw=114, h_deg=22,  f_sc=1.12, ul=178, fl=170, uo=38, fo=26,  hip=524, dx=4,  tilt=2,  lean=1,  ht=-2, sq=0.022, lt=13, rt=13, hair=-8,  cloth=-6,  expr="calm",  mouth="soft")),
            (1.00, dict(uw=84,  fw=108, h_deg=26,  f_sc=1.06, ul=182, fl=176, uo=32, fo=18,  hip=528, dx=2,  tilt=1,  lean=0,  ht=-1, sq=0.01,  lt=11, rt=11, hair=-3,  cloth=-3,  expr="calm",  mouth="soft")),
        ]
    else:
        # 3/4 view: near arm (viewer's left when fd>0) sweeps outward-upward cleanly clear of crown!
        keys = [
            (0.00, dict(uw=26,  fw=10,  h_deg=-34, f_sc=0.96, ul=192, fl=188, uo=26, fo=52,  hip=530, dx=-4, tilt=2,  lean=1,  ht=1,  sq=0.00,  lt=10, rt=10, hair=2,   cloth=2,   expr="calm",  mouth="soft")),
            (0.18, dict(uw=110, fw=134, h_deg=-26, f_sc=0.98, ul=190, fl=186, uo=32, fo=62,  hip=524, dx=-8, tilt=-3, lean=-1, ht=-2, sq=-0.02, lt=11, rt=12, hair=-5,  cloth=-4,  expr="stern", mouth="stern")),
            (0.40, dict(uw=86,  fw=110, h_deg=-22, f_sc=1.08, ul=184, fl=178, uo=42, fo=78,  hip=518, dx=6,  tilt=-2, lean=-1, ht=-3, sq=0.03,  lt=13, rt=13, hair=-12, cloth=-10, expr="stern", mouth="stern")),
            (0.58, dict(uw=92,  fw=118, h_deg=-18, f_sc=1.12, ul=180, fl=174, uo=46, fo=86,  hip=524, dx=10, tilt=-4, lean=-2, ht=-4, sq=0.036, lt=14, rt=14, hair=-15, cloth=-12, expr="stern", mouth="stern")),
            (0.76, dict(uw=90,  fw=116, h_deg=-20, f_sc=1.10, ul=182, fl=176, uo=42, fo=80,  hip=526, dx=8,  tilt=-3, lean=-1, ht=-3, sq=0.022, lt=13, rt=13, hair=-9,  cloth=-7,  expr="calm",  mouth="soft")),
            (1.00, dict(uw=84,  fw=110, h_deg=-24, f_sc=1.04, ul=186, fl=180, uo=36, fo=72,  hip=528, dx=5,  tilt=-2, lean=-1, ht=-2, sq=0.01,  lt=11, rt=11, hair=-4,  cloth=-4,  expr="calm",  mouth="soft")),
        ]

    k = _kf_dict(keys, u)
    arms = [
        _front_arm(o_side, k["uo"], k["fo"], hand="open", back=(vn == "three_quarter")),
        _front_arm(w_side, k["uw"], k["fw"], hand="fist", ul=k["ul"], fl=k["fl"], back=False),
    ]
    legs = _build_front_legs(l_thigh=k["lt"], l_shin=-4.0, r_thigh=k["rt"], r_shin=-4.0) if vn == "front" else None

    smear_pts = []
    smear_alpha = 0.0
    if 0.24 <= u <= 0.62:
        smear_alpha = 0.74 * math.sin(math.pi * _clamp01((u - 0.24) / 0.38))
        for j in range(6):
            uj = max(0.16, u - (5 - j) * 0.045)
            kj = _kf_dict(keys, uj)
            arm_j = _front_arm(w_side, kj["uw"], kj["fw"], hand="fist", ul=kj["ul"], fl=kj["fl"], back=False)
            wj = _arm_wrist_for_figure(arm_j, vn, fd, sw=148.0)
            ang_rad = math.radians(fd * kj["h_deg"])
            tip_j = (wj[0] + 270.0 * math.sin(ang_rad), wj[1] - 270.0 * math.cos(ang_rad))
            smear_pts.append((tip_j, kj["tilt"], kj["dx"], 532.0 - kj["hip"]))

    fx = dict(
        kind="ankusha",
        view=vn,
        u=u,
        stage=stage,
        hold_deg=k["h_deg"],
        foreshort_scale=k["f_sc"],
        tassel_deg=tassel_deg,
        glint_u=glint_u,
        aura_env=aura_env,
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
    )

    return _make_state(
        "ankusha_command", u, facing, stage, arms, legs, view=vn,
        primary_arm_idx=1,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"],
        head_tilt=k["ht"], squash_amt=k["sq"],
        expression=k["expr"], mouth=k["mouth"],
        brow_dy=-1.5 if stage in ("command_arc", "apex_command") else 0.0,
        gaze_x=0.0 if vn == "front" else 6.0,
        gaze_y=-2.5 if stage in ("command_arc", "apex_command") else 0.0,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        fx_spec=fx,
    )


def nagapasha_serpent_bind(phase, facing=1, view="side"):
    """Celestial Nagapasha Astra choreography across side, front & three_quarter views:
      0.00-0.32 : Serpent Invocation & Whirl (rotating mantra seal + venom mist + uncoiling serpent)
      0.32-0.65 : Living Serpent Lunge (flared hooded king-cobra striking with emerald-gold coils)
      0.65-1.00 : Nagapasha Bandhana (glowing emerald-gold serpent coils + guardian cobra heads + runes)
    """
    st = pasha_lasso_whirl(phase, facing=facing, view=view)
    u = st["phase"]
    if u < 0.32:
        stage = "serpent_invocation"
    elif u < 0.65:
        stage = "serpent_lunge"
    else:
        stage = "nagapasha_bandhana"
    fx = dict(st["fx_spec"])
    fx["kind"] = "nagapasha"
    fx["stage"] = stage
    fx["inv_u"] = _clamp01(u / 0.32) if u < 0.32 else 1.0
    fx["lunge_u"] = _clamp01((u - 0.32) / 0.33) if u >= 0.32 else 0.0
    fx["bind_u"] = _clamp01((u - 0.65) / 0.35) if u >= 0.65 else 0.0
    st["move"] = "nagapasha_serpent_bind"
    st["stage"] = stage
    st["fx_spec"] = fx
    return st


MOVES = {
    "pasha_lasso_whirl": pasha_lasso_whirl,
    "nagapasha_serpent_bind": nagapasha_serpent_bind,
    "shankha_blow_call": shankha_blow_call,
    "damaru_cosmic_beat": damaru_cosmic_beat,
    "ankusha_command": ankusha_command,
}


# ===========================================================================
# BESPOKE 2.5D SACRED WEAPON & FX RENDERERS
# ===========================================================================
def _braided_gold_rope(d, w=11.0, op=1.0, glow=True, dark_tint=False):
    """Museum-grade 3-strand braided temple-gold sacred Varuna Pasha cord with warm specular ridges."""
    w = max(2.0, _safe_float(w, 11.0))
    op = _clamp01(op)
    c_deep = "#8a5a14" if dark_tint else "#b0761c"
    c_body = "#b88224" if dark_tint else "#d99d2e"
    c_mid = "#e0b048" if dark_tint else "#f4ca5c"
    c_hi = "#f2dcac" if dark_tint else "#f7edd8"
    s = ""
    if glow:
        s += f'<path d="{d}" fill="none" stroke="#f2c96b" stroke-width="{w + 13.0:.1f}" stroke-linecap="round" opacity="{0.30 * op:.3f}"/>'
    s += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 5.4:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{op:.3f}"/>'
    s += f'<path d="{d}" fill="none" stroke="{c_deep}" stroke-width="{w:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{op:.3f}"/>'
    s += f'<path d="{d}" fill="none" stroke="{c_body}" stroke-width="{w * 0.82:.1f}" stroke-dasharray="{w * 1.15:.1f} {w * 0.55:.1f}" stroke-linecap="round" opacity="{op:.3f}"/>'
    s += f'<path d="{d}" fill="none" stroke="{c_mid}" stroke-width="{w * 0.62:.1f}" stroke-dasharray="{w * 0.72:.1f} {w * 0.98:.1f}" stroke-dashoffset="{w * 0.35:.1f}" stroke-linecap="butt" opacity="{op:.3f}"/>'
    s += f'<path d="{d}" fill="none" stroke="{c_hi}" stroke-width="{max(2.0, w * 0.28):.1f}" stroke-dasharray="{w * 0.48:.1f} {w * 1.22:.1f}" stroke-linecap="round" opacity="{0.92 * op:.3f}"/>'
    return s


def _nagapasha_golden_scale_bands_svg(pts, width=14.0, opacity=1.0):
    """Overlay museum-grade golden-banded serpent scales & diamond emerald scales along Nagapasha coils."""
    if not pts or len(pts) < 4:
        return ""
    w = max(4.0, _safe_float(width, 14.0))
    op = _clamp01(opacity)
    out = [f'<g class="fx-naga-gold-scales" opacity="{op:.3f}" pointer-events="none">']
    step = max(2, len(pts) // 9)
    for i in range(1, len(pts) - 1, step):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        x2, y2 = pts[min(len(pts) - 1, i + 1)]
        ang = math.degrees(math.atan2(y2 - y0, x2 - x0))
        hw = w * 0.44
        if (i // step) % 2 == 0:
            # Chased temple-gold serpent band ring with warm specular edge
            out.append(
                f'<g transform="translate({x1:.1f} {y1:.1f}) rotate({ang:.1f})">'
                f'<rect x="{-w * 0.24:.1f}" y="{-hw:.1f}" width="{w * 0.48:.1f}" height="{hw * 2.0:.1f}" rx="{w * 0.14:.1f}" '
                f'fill="{GOLD}" stroke="{INK}" stroke-width="{max(1.2, w * 0.12):.1f}"/>'
                f'<line x1="0" y1="{-hw * 0.78:.1f}" x2="0" y2="{hw * 0.78:.1f}" stroke="#f7edd8" stroke-width="{max(1.0, w * 0.10):.1f}" opacity="0.88"/>'
                f'</g>'
            )
        else:
            # Diamond emerald-jade dorsal scale ridge
            out.append(
                f'<g transform="translate({x1:.1f} {y1:.1f}) rotate({ang:.1f})">'
                f'<polygon points="{-w * 0.26:.1f},0 0,{-hw * 0.65:.1f} {w * 0.26:.1f},0 0,{hw * 0.65:.1f}" '
                f'fill="#6ca87e" stroke="{INK}" stroke-width="{max(1.0, w * 0.09):.1f}"/>'
                f'</g>'
            )
    out.append("</g>")
    return "".join(out)


def _render_pasha_fx(hand_scr, px, gy, facing, fx, sc_fx, view="side"):
    """Render all 3 stages of Pasha golden noose across side, front, and three_quarter views."""
    vn = _normalize_view(view)
    if vn == "front":
        return _render_pasha_fx_front(hand_scr, px, gy, facing, fx, sc_fx)
    if vn == "three_quarter":
        return _render_pasha_fx_tq(hand_scr, px, gy, facing, fx, sc_fx)

    fd = 1 if facing >= 0 else -1
    u = fx["u"]
    hx, hy = hand_scr
    back_parts = []
    front_parts = []

    if u < 0.46:
        theta = fx["whirl_theta"]
        cx = hx + fd * 38.0 * sc_fx
        cy = hy - 72.0 * sc_fx
        rx = 128.0 * sc_fx
        ry = 34.0 * sc_fx
        tilt_rad = math.radians(-10.0 * fd)
        ct, st = math.cos(tilt_rad), math.sin(tilt_rad)

        def _ell_pt(a):
            lx = rx * math.cos(a)
            ly = ry * math.sin(a)
            return (cx + lx * ct - ly * st, cy + lx * st + ly * ct)

        n_seg = 18
        back_pts = [_ell_pt(math.pi + i * math.pi / n_seg) for i in range(n_seg + 1)]
        front_pts = [_ell_pt(i * math.pi / n_seg) for i in range(n_seg + 1)]
        back_d = _smooth_polyline(back_pts)
        front_d = _smooth_polyline(front_pts)

        blur_pts = [_ell_pt(i * 2.0 * math.pi / 32.0) for i in range(33)]
        blur_d = _smooth_polyline(blur_pts) + " Z"
        front_parts.append(
            f'<path d="{blur_d}" fill="none" stroke="#f2d17c" stroke-width="{24.0 * sc_fx:.1f}" opacity="0.18"/>'
            f'<path d="{blur_d}" fill="none" stroke="#f5e6c6" stroke-width="{5.2 * sc_fx:.1f}" opacity="0.38" stroke-dasharray="{36 * sc_fx:.1f} {20 * sc_fx:.1f}"/>'
        )
        front_parts.append(_braided_gold_rope(back_d, w=9.5 * sc_fx, op=0.95, glow=True, dark_tint=True))

        knot_ang = theta % (2.0 * math.pi)
        kx, ky = _ell_pt(knot_ang)
        tether_mid_x = 0.5 * (hx + kx) + fd * 18.0 * sc_fx * math.sin(theta)
        tether_mid_y = 0.5 * (hy + ky) + 14.0 * sc_fx
        tether_d = f"M{hx:.1f} {hy:.1f} Q{tether_mid_x:.1f} {tether_mid_y:.1f} {kx:.1f} {ky:.1f}"
        front_parts.append(_braided_gold_rope(tether_d, w=9.0 * sc_fx, op=1.0, glow=True))

        tail_x = hx - fd * (24.0 + 14.0 * math.sin(theta)) * sc_fx
        tail_y = hy + 56.0 * sc_fx
        tail_d = f"M{hx:.1f} {hy:.1f} Q{hx - fd * 20.0 * sc_fx:.1f} {hy + 28.0 * sc_fx:.1f} {tail_x:.1f} {tail_y:.1f}"
        front_parts.append(_braided_gold_rope(tail_d, w=7.2 * sc_fx, op=0.95, glow=False))
        front_parts.append(
            f'<circle cx="{tail_x:.1f}" cy="{tail_y:.1f}" r="{6.0 * sc_fx:.1f}" fill="{CRIMSON}" stroke="{INK}" stroke-width="{2.2 * sc_fx:.1f}"/>'
        )
        front_parts.append(_braided_gold_rope(front_d, w=11.0 * sc_fx, op=1.0, glow=True))

        glint_pts = [_ell_pt(theta - j * 0.16) for j in range(8)]
        glint_pts.reverse()
        glint_d = _tapered_ribbon_path(glint_pts, max_half_w=12.0 * sc_fx)
        front_parts.append(f'<path d="{glint_d}" fill="#f5e7ca" opacity="0.78"/>')
        gx, gy_p = _ell_pt(theta)
        front_parts.append(_star4(gx, gy_p, 21.0 * sc_fx, color="#f7edd8", op=0.96, rot=math.degrees(theta) * 0.5))
        front_parts.append(_star4(gx, gy_p, 12.5 * sc_fx, color="#f2cf74", op=0.92, rot=45.0))
        front_parts.append(
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{8.5 * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.8 * sc_fx:.1f}"/>'
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{4.0 * sc_fx:.1f}" fill="{CRIMSON}" stroke="none"/>'
        )

    elif u < 0.76:
        wu = fx["whip_u"]
        ext = _ease(wu, "out")
        reach = (155.0 + 280.0 * ext) * sc_fx
        tx = hx + fd * reach
        ty = hy + (8.0 + 10.0 * math.sin(wu * math.pi)) * sc_fx

        n_pts = 26
        wave_pts = []
        crest_pts = []
        for i in range(n_pts):
            s = i / float(n_pts - 1)
            bx = _lerp(hx, tx, s)
            by = _lerp(hy, ty, s)
            env = math.sin(math.pi * s) * (0.55 + 0.55 * s)
            amp = (70.0 - 16.0 * wu) * sc_fx * env
            wy = by - amp * math.sin(2.0 * math.pi * (1.15 * s - wu * 1.15))
            wave_pts.append((bx, wy))
            if 0.28 <= s <= 0.90:
                crest_pts.append((bx, wy))

        if len(crest_pts) >= 4:
            smear_d = _tapered_ribbon_path(crest_pts, max_half_w=22.0 * sc_fx)
            front_parts.append(f'<path d="{smear_d}" fill="#f2d17c" opacity="0.38"/>')

        wave_d = _smooth_polyline(wave_pts)
        front_parts.append(_braided_gold_rope(wave_d, w=10.5 * sc_fx, op=1.0, glow=True))

        lx, ly = wave_pts[-1]
        lrx = (28.0 + 38.0 * ext) * sc_fx
        lry = (50.0 + 32.0 * ext) * sc_fx
        loop_cx = lx + fd * lrx * 0.85
        loop_cy = ly
        loop_pts = [
            (loop_cx + lrx * math.cos(a), loop_cy + lry * math.sin(a))
            for a in [i * 2.0 * math.pi / 24.0 for i in range(25)]
        ]
        loop_d = _smooth_polyline(loop_pts) + " Z"
        front_parts.append(_braided_gold_rope(loop_d, w=10.2 * sc_fx, op=1.0, glow=True))

        mid_pt = wave_pts[int(len(wave_pts) * 0.65)]
        front_parts.append(_star4(mid_pt[0], mid_pt[1], 20.0 * sc_fx, color="#f7edd8", op=0.94, rot=22.0))
        front_parts.append(_star4(loop_cx + fd * lrx * 0.7, loop_cy - lry * 0.4, 16.0 * sc_fx, color="#f2deaa", op=0.92))
        for m in range(8):
            ms = 0.18 + m * 0.10
            idx = min(len(wave_pts) - 1, int(ms * len(wave_pts)))
            mx = wave_pts[idx][0] - fd * (10.0 + 18.0 * _hash01(m, 3)) * sc_fx
            my = wave_pts[idx][1] + (_hash01(m, 7) - 0.5) * 44.0 * sc_fx
            mr = (3.0 + 2.6 * _hash01(m, 11)) * sc_fx
            front_parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="#f4e2bc" opacity="0.85"/>')

    else:
        su = fx["snare_u"]
        cinch = _ease(su, "out")
        target_x = px + fd * 380.0 * sc_fx
        target_y = gy - 196.0 * sc_fx

        t_rad_x = (50.0 - 12.0 * cinch) * sc_fx
        t_rad_y = 142.0 * sc_fx
        gid_t = _uid("ptgt")
        gid_g = _uid("pglw")
        back_parts.append(
            f'<defs>'
            f'<radialGradient id="{gid_t}" cx="50%" cy="42%" r="58%">'
            f'<stop offset="0%" stop-color="#58307c" stop-opacity="0.78"/>'
            f'<stop offset="68%" stop-color="#221438" stop-opacity="0.68"/>'
            f'<stop offset="100%" stop-color="#140c24" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<radialGradient id="{gid_g}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f4e3ba" stop-opacity="{0.72 * (0.5 + 0.5 * cinch):.3f}"/>'
            f'<stop offset="52%" stop-color="#ebb140" stop-opacity="{0.32 * (0.5 + 0.5 * cinch):.3f}"/>'
            f'<stop offset="100%" stop-color="#e29032" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<ellipse cx="{target_x:.1f}" cy="{target_y:.1f}" rx="{t_rad_x * 2.7:.1f}" ry="{t_rad_y * 1.32:.1f}" fill="url(#{gid_g})"/>'
            f'<ellipse cx="{target_x:.1f}" cy="{gy + 2:.1f}" rx="{64.0 * sc_fx:.1f}" ry="{13.0 * sc_fx:.1f}" fill="#1a0e28" opacity="0.36"/>'
        )

        coil_rx = (82.0 - 22.0 * cinch) * sc_fx
        coil_ry = (23.0 - 4.0 * cinch) * sc_fx
        coil_ys = [target_y - 62.0 * sc_fx, target_y - 4.0 * sc_fx, target_y + 54.0 * sc_fx]
        for cy_c in coil_ys:
            bpts = [
                (target_x + coil_rx * math.cos(math.pi + i * math.pi / 14.0),
                 cy_c + coil_ry * math.sin(math.pi + i * math.pi / 14.0))
                for i in range(15)
            ]
            back_parts.append(_braided_gold_rope(_smooth_polyline(bpts), w=10.5 * sc_fx, op=0.92, glow=True, dark_tint=True))

        front_parts.append(
            f'<path d="M{target_x - t_rad_x * 0.72:.1f} {gy - 6:.1f} '
            f'Q{target_x - t_rad_x:.1f} {target_y + 14:.1f} {target_x - t_rad_x * 0.68:.1f} {target_y - 96 * sc_fx:.1f} '
            f'Q{target_x:.1f} {target_y - 148 * sc_fx:.1f} {target_x + t_rad_x * 0.68:.1f} {target_y - 96 * sc_fx:.1f} '
            f'Q{target_x + t_rad_x:.1f} {target_y + 14:.1f} {target_x + t_rad_x * 0.72:.1f} {gy - 6:.1f} Z" '
            f'fill="url(#{gid_t})" stroke="#7c52a8" stroke-width="{2.6 * sc_fx:.1f}" opacity="0.90"/>'
        )

        knot_x = target_x - fd * coil_rx * 0.92
        knot_y = coil_ys[1]
        sag = (16.0 - 14.0 * cinch) * sc_fx
        tether_d = f"M{hx:.1f} {hy:.1f} Q{0.5 * (hx + knot_x):.1f} {0.5 * (hy + knot_y) + sag:.1f} {knot_x:.1f} {knot_y:.1f}"
        front_parts.append(_braided_gold_rope(tether_d, w=9.8 * sc_fx, op=1.0, glow=True))

        for idx_c, cy_c in enumerate(coil_ys):
            fpts = [
                (target_x + coil_rx * math.cos(i * math.pi / 14.0),
                 cy_c + coil_ry * math.sin(i * math.pi / 14.0) + (idx_c - 1) * 3.0 * sc_fx * math.cos(i * math.pi / 14.0))
                for i in range(15)
            ]
            front_parts.append(_braided_gold_rope(_smooth_polyline(fpts), w=11.8 * sc_fx, op=1.0, glow=True))

        ring_op = math.sin(math.pi * _clamp01(su)) * 0.75
        if ring_op > 0.05:
            front_parts.append(
                f'<ellipse cx="{target_x:.1f}" cy="{coil_ys[1]:.1f}" rx="{(coil_rx + 36 * su * sc_fx):.1f}" '
                f'ry="{(coil_ry + 12 * su * sc_fx):.1f}" fill="none" stroke="#f2deaa" '
                f'stroke-width="{3.2 * sc_fx:.1f}" opacity="{ring_op:.3f}"/>'
            )

        front_parts.append(
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{10.5 * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{3.0 * sc_fx:.1f}"/>'
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{4.5 * sc_fx:.1f}" fill="#f7edd8"/>'
            + _star4(knot_x, knot_y, (24.0 + 10.0 * math.sin(su * math.pi)) * sc_fx, color="#f7edd8", op=0.96, rot=18.0)
        )
        for sp in range(9):
            ang = sp * 0.70 + su * 1.4
            dist = (coil_rx * 0.95 + (14.0 + 30.0 * su) * _hash01(sp, 5)) * sc_fx
            sx_p = target_x + dist * math.cos(ang) * 0.95
            sy_p = target_y + (dist * math.sin(ang) * 0.90)
            front_parts.append(_star4(sx_p, sy_p, (7.5 + 5.0 * _hash01(sp, 9)) * sc_fx, color="#f2deaa", op=0.90))

    return "".join(back_parts), "".join(front_parts)


def _render_pasha_fx_front(hand_scr, px, gy, facing, fx, sc_fx):
    """Front-view Pasha: overhead golden lasso whirl -> dramatic foreshortened throw toward viewer -> foreground snare coils."""
    fd = 1 if facing >= 0 else -1
    u = fx["u"]
    hx, hy = hand_scr
    back_parts = []
    front_parts = []

    if u < 0.46:
        # Overhead wide golden lasso spinning cleanly ABOVE the Kirita crown in front view!
        theta = fx["whirl_theta"]
        cx = px + fd * 26.0 * sc_fx
        cy = min(hy - 96.0 * sc_fx, gy - 612.0 * sc_fx)
        rx = 172.0 * sc_fx
        ry = 32.0 * sc_fx
        tilt_rad = math.radians(-6.0 * fd)
        ct, st = math.cos(tilt_rad), math.sin(tilt_rad)

        def _ell_pt(a):
            lx = rx * math.cos(a)
            ly = ry * math.sin(a)
            return (cx + lx * ct - ly * st, cy + lx * st + ly * ct)

        n_seg = 18
        back_pts = [_ell_pt(math.pi + i * math.pi / n_seg) for i in range(n_seg + 1)]
        front_pts = [_ell_pt(i * math.pi / n_seg) for i in range(n_seg + 1)]
        blur_pts = [_ell_pt(i * 2.0 * math.pi / 32.0) for i in range(33)]
        blur_d = _smooth_polyline(blur_pts) + " Z"

        back_parts.append(
            f'<path d="{blur_d}" fill="none" stroke="#f2d17c" stroke-width="{24.0 * sc_fx:.1f}" opacity="0.20"/>'
            + _braided_gold_rope(_smooth_polyline(back_pts), w=9.5 * sc_fx, op=0.94, glow=True, dark_tint=True)
        )

        knot_ang = theta % (2.0 * math.pi)
        kx, ky = _ell_pt(knot_ang)
        tether_d = f"M{hx:.1f} {hy:.1f} Q{0.5 * (hx + kx) + fd * 16.0 * sc_fx:.1f} {0.5 * (hy + ky) + 12.0 * sc_fx:.1f} {kx:.1f} {ky:.1f}"
        front_parts.append(_braided_gold_rope(tether_d, w=9.2 * sc_fx, op=1.0, glow=True))

        # Trailing crimson-tasseled rope tail
        tail_x = hx + fd * (24.0 + 12.0 * math.sin(theta)) * sc_fx
        tail_y = hy + 62.0 * sc_fx
        tail_d = f"M{hx:.1f} {hy:.1f} Q{hx + fd * 22.0 * sc_fx:.1f} {hy + 32.0 * sc_fx:.1f} {tail_x:.1f} {tail_y:.1f}"
        front_parts.append(_braided_gold_rope(tail_d, w=7.2 * sc_fx, op=0.95, glow=False))
        front_parts.append(
            f'<circle cx="{tail_x:.1f}" cy="{tail_y:.1f}" r="{6.0 * sc_fx:.1f}" fill="{CRIMSON}" stroke="{INK}" stroke-width="{2.2 * sc_fx:.1f}"/>'
        )
        front_parts.append(_braided_gold_rope(_smooth_polyline(front_pts), w=11.5 * sc_fx, op=1.0, glow=True))

        glint_pts = [_ell_pt(theta - j * 0.16) for j in range(8)]
        glint_pts.reverse()
        front_parts.append(f'<path d="{_tapered_ribbon_path(glint_pts, max_half_w=12.0 * sc_fx)}" fill="#f5e7ca" opacity="0.80"/>')
        gx, gy_p = _ell_pt(theta)
        front_parts.append(_star4(gx, gy_p, 22.0 * sc_fx, color="#f7edd8", op=0.96, rot=math.degrees(theta) * 0.5))
        front_parts.append(_star4(gx, gy_p, 13.0 * sc_fx, color="#f2cf74", op=0.92, rot=45.0))
        front_parts.append(
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{8.5 * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.8 * sc_fx:.1f}"/>'
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{4.0 * sc_fx:.1f}" fill="{CRIMSON}"/>'
        )

    elif u < 0.76:
        # ---- STAGE B (FRONT): Whipping the golden noose directly TOWARD THE VIEWER!
        wu = fx["whip_u"]
        ext = _ease(wu, "out")
        # Looming foreground open noose loop rushing toward camera center-lower-front
        loop_cx = _lerp(hx - fd * 28.0 * sc_fx, px - fd * 12.0 * sc_fx, ext)
        loop_cy = _lerp(hy + 12.0 * sc_fx, gy - 172.0 * sc_fx, ext)
        lrx = (56.0 + 112.0 * ext) * sc_fx
        lry = (44.0 + 82.0 * ext) * sc_fx

        # Radial golden speed-lines behind the approaching noose
        gid_fg = _uid("pfgl")
        front_parts.append(
            f'<defs><radialGradient id="{gid_fg}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f5e7ca" stop-opacity="{0.42 * ext:.3f}"/>'
            f'<stop offset="60%" stop-color="#efbe54" stop-opacity="{0.18 * ext:.3f}"/>'
            f'<stop offset="100%" stop-color="#e29530" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="{loop_cx:.1f}" cy="{loop_cy:.1f}" rx="{lrx * 1.45:.1f}" ry="{lry * 1.35:.1f}" fill="url(#{gid_fg})"/>'
        )
        for sp_i in range(10):
            ang = sp_i * (2.0 * math.pi / 10.0) + wu * 1.2
            r0 = 0.78 + 0.14 * _hash01(sp_i, 17)
            r1 = 1.28 + 0.25 * ext
            front_parts.append(
                f'<line x1="{loop_cx + lrx * r0 * math.cos(ang):.1f}" y1="{loop_cy + lry * r0 * math.sin(ang):.1f}" '
                f'x2="{loop_cx + lrx * r1 * math.cos(ang):.1f}" y2="{loop_cy + lry * r1 * math.sin(ang):.1f}" '
                f'stroke="#f2d386" stroke-width="{(2.4 + 2.0 * ext) * sc_fx:.1f}" stroke-linecap="round" opacity="{0.62 * ext:.3f}"/>'
            )

        # Foreshortened S-curve whip tether from fist -> top-side of looming noose (grows thicker approaching viewer)
        knot_x = loop_cx + fd * lrx * 0.76
        knot_y = loop_cy - lry * 0.56
        n_pts = 18
        wave_pts = []
        for i in range(n_pts):
            s = i / float(n_pts - 1)
            bx = _lerp(hx, knot_x, s) + fd * (42.0 * sc_fx * math.sin(math.pi * s) * math.cos(2.0 * math.pi * (s - wu)))
            by = _lerp(hy, knot_y, s) - (36.0 * sc_fx * math.sin(math.pi * s) * math.sin(2.0 * math.pi * (s - wu * 0.8)))
            wave_pts.append((bx, by))
        front_parts.append(f'<path d="{_tapered_ribbon_path(wave_pts, max_half_w=20.0 * sc_fx)}" fill="#f2d17c" opacity="0.34"/>')
        front_parts.append(_braided_gold_rope(_smooth_polyline(wave_pts), w=(9.5 + 3.5 * ext) * sc_fx, op=1.0, glow=True))

        # Wide foreshortened spinning golden noose loop rushing straight at the viewer!
        n_loop = 28
        tilt_l = math.radians(fd * (18.0 - 12.0 * ext))
        cl, sl = math.cos(tilt_l), math.sin(tilt_l)
        loop_pts = []
        for i in range(n_loop + 1):
            a = i * 2.0 * math.pi / n_loop
            lx = lrx * math.cos(a)
            ly = lry * math.sin(a)
            loop_pts.append((loop_cx + lx * cl - ly * sl, loop_cy + lx * sl + ly * cl))
        loop_d = _smooth_polyline(loop_pts) + " Z"
        # Thick foreground perspective stroke!
        front_parts.append(_braided_gold_rope(loop_d, w=(11.5 + 7.0 * ext) * sc_fx, op=1.0, glow=True))

        # Orbiting specular glint along the approaching noose rim
        ga = wu * 4.2
        g_pts = [
            (loop_cx + (lrx * math.cos(ga - j * 0.14)) * cl - (lry * math.sin(ga - j * 0.14)) * sl,
             loop_cy + (lrx * math.cos(ga - j * 0.14)) * sl + (lry * math.sin(ga - j * 0.14)) * cl)
            for j in range(7)
        ]
        g_pts.reverse()
        front_parts.append(f'<path d="{_tapered_ribbon_path(g_pts, max_half_w=13.0 * sc_fx)}" fill="#f5e7ca" opacity="0.82"/>')
        front_parts.append(_star4(g_pts[-1][0], g_pts[-1][1], (20.0 + 8.0 * ext) * sc_fx, color="#f7edd8", op=0.96, rot=24.0))
        front_parts.append(
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{(9.0 + 3.0 * ext) * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{3.0 * sc_fx:.1f}"/>'
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{4.2 * sc_fx:.1f}" fill="{CRIMSON}"/>'
        )
        for m in range(10):
            ang_m = m * 0.628 + wu * 2.5
            rm = (0.85 + 0.35 * _hash01(m, 23))
            mx = loop_cx + lrx * rm * math.cos(ang_m)
            my = loop_cy + lry * rm * math.sin(ang_m)
            front_parts.append(_star4(mx, my, (6.5 + 4.5 * _hash01(m, 29)) * sc_fx, color="#f2deaa", op=0.88))

    else:
        # ---- STAGE C (FRONT): Foreground cinching golden helical binding coils toward camera!
        su = fx["snare_u"]
        cinch = _ease(su, "out")
        cx_c = px
        cy_c = gy - 156.0 * sc_fx
        gid_g = _uid("pfcg")
        front_parts.append(
            f'<defs><radialGradient id="{gid_g}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f4e3ba" stop-opacity="{0.52 * (0.5 + 0.5 * cinch):.3f}"/>'
            f'<stop offset="56%" stop-color="#ebb140" stop-opacity="{0.24 * (0.5 + 0.5 * cinch):.3f}"/>'
            f'<stop offset="100%" stop-color="#e29032" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="{cx_c:.1f}" cy="{cy_c:.1f}" rx="{230.0 * sc_fx:.1f}" ry="{160.0 * sc_fx:.1f}" fill="url(#{gid_g})"/>'
        )

        # Taut golden tether from fist to foreground cinch knot
        coil_rx = (168.0 - 44.0 * cinch) * sc_fx
        coil_ry = (94.0 - 22.0 * cinch) * sc_fx
        knot_x = cx_c + fd * coil_rx * 0.86
        knot_y = cy_c - coil_ry * 0.36
        tether_d = f"M{hx:.1f} {hy:.1f} Q{0.5 * (hx + knot_x):.1f} {0.5 * (hy + knot_y) + 8.0 * sc_fx:.1f} {knot_x:.1f} {knot_y:.1f}"
        front_parts.append(_braided_gold_rope(tether_d, w=11.0 * sc_fx, op=1.0, glow=True))

        # 3 concentric foreshortened helical golden snare rings cinching tightly toward center
        for idx_c in range(3):
            scale_r = 1.0 - idx_c * 0.16
            rx_i = coil_rx * scale_r
            ry_i = coil_ry * scale_r
            dy_i = (idx_c - 1) * 16.0 * sc_fx
            pts_i = [
                (cx_c + rx_i * math.cos(a), cy_c + dy_i + ry_i * math.sin(a))
                for a in [k_i * 2.0 * math.pi / 26.0 for k_i in range(27)]
            ]
            front_parts.append(_braided_gold_rope(_smooth_polyline(pts_i) + " Z", w=(15.5 - idx_c * 2.0) * sc_fx, op=1.0, glow=True))

        ring_op = math.sin(math.pi * _clamp01(su)) * 0.80
        if ring_op > 0.05:
            front_parts.append(
                f'<ellipse cx="{cx_c:.1f}" cy="{cy_c:.1f}" rx="{(coil_rx + 42.0 * su * sc_fx):.1f}" '
                f'ry="{(coil_ry + 24.0 * su * sc_fx):.1f}" fill="none" stroke="#f2deaa" '
                f'stroke-width="{3.6 * sc_fx:.1f}" opacity="{ring_op:.3f}"/>'
            )

        front_parts.append(
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{12.0 * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{3.2 * sc_fx:.1f}"/>'
            f'<circle cx="{knot_x:.1f}" cy="{knot_y:.1f}" r="{5.0 * sc_fx:.1f}" fill="#f7edd8"/>'
            + _star4(knot_x, knot_y, (28.0 + 10.0 * math.sin(su * math.pi)) * sc_fx, color="#f7edd8", op=0.96, rot=18.0)
        )
        for sp in range(10):
            ang = sp * 0.628 + su * 1.4
            sx_p = cx_c + (coil_rx * 1.08 + 20.0 * _hash01(sp, 5) * sc_fx) * math.cos(ang)
            sy_p = cy_c + (coil_ry * 1.08 + 16.0 * _hash01(sp, 9) * sc_fx) * math.sin(ang)
            front_parts.append(_star4(sx_p, sy_p, (8.0 + 5.0 * _hash01(sp, 11)) * sc_fx, color="#f2deaa", op=0.90))

    return "".join(back_parts), "".join(front_parts)


def _render_pasha_fx_tq(hand_scr, px, gy, facing, fx, sc_fx):
    """3/4-view Pasha: overhead lasso whirl -> diagonal forward whip toward 3/4 foreground -> angled snare coils."""
    fd = 1 if facing >= 0 else -1
    u = fx["u"]
    hx, hy = hand_scr
    back_parts = []
    front_parts = []

    if u < 0.46:
        # Clean overhead whirl slightly forward of crown
        theta = fx["whirl_theta"]
        cx = px + fd * 28.0 * sc_fx
        cy = min(hy - 62.0 * sc_fx, gy - 548.0 * sc_fx)
        rx = 148.0 * sc_fx
        ry = 34.0 * sc_fx
        tilt_rad = math.radians(-8.0 * fd)
        ct, st = math.cos(tilt_rad), math.sin(tilt_rad)

        def _ell_pt(a):
            lx = rx * math.cos(a)
            ly = ry * math.sin(a)
            return (cx + lx * ct - ly * st, cy + lx * st + ly * ct)

        n_seg = 18
        back_pts = [_ell_pt(math.pi + i * math.pi / n_seg) for i in range(n_seg + 1)]
        front_pts = [_ell_pt(i * math.pi / n_seg) for i in range(n_seg + 1)]
        back_parts.append(_braided_gold_rope(_smooth_polyline(back_pts), w=9.5 * sc_fx, op=0.94, glow=True, dark_tint=True))
        knot_ang = theta % (2.0 * math.pi)
        kx, ky = _ell_pt(knot_ang)
        tether_d = f"M{hx:.1f} {hy:.1f} Q{0.5 * (hx + kx) + fd * 14.0 * sc_fx:.1f} {0.5 * (hy + ky) + 12.0 * sc_fx:.1f} {kx:.1f} {ky:.1f}"
        front_parts.append(_braided_gold_rope(tether_d, w=9.2 * sc_fx, op=1.0, glow=True))
        front_parts.append(_braided_gold_rope(_smooth_polyline(front_pts), w=11.2 * sc_fx, op=1.0, glow=True))
        gx, gy_p = _ell_pt(theta)
        front_parts.append(_star4(gx, gy_p, 21.0 * sc_fx, color="#f7edd8", op=0.96, rot=math.degrees(theta) * 0.5))
        front_parts.append(
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{8.5 * sc_fx:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.8 * sc_fx:.1f}"/>'
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{4.0 * sc_fx:.1f}" fill="{CRIMSON}"/>'
        )
        return "".join(back_parts), "".join(front_parts)

    # For Stages B & C in 3/4 view, reuse side-view forward projection with slightly closer 3/4 foreshortening!
    return _render_pasha_fx(hand_scr, px, gy, fd, fx, sc_fx * 0.96, view="side")


def _render_nagapasha_fx(hand_scr, px, gy, facing, fx, sc_fx, view="side"):
    """Render upgraded v38 Celestial Nagapasha FX using nagapasha_fx primitives across side/front/3-4."""
    if _nagafx is None:
        return _render_pasha_fx(hand_scr, px, gy, facing, fx, sc_fx, view=view)
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    u = fx["u"]
    hx, hy = hand_scr
    back_parts = []
    front_parts = []

    if u < 0.32:
        su = fx.get("inv_u", _clamp01(u / 0.32))
        seal_cx = hx + (0.0 if vn == "front" else fd * 28.0 * sc_fx)
        seal_cy = hy - 32.0 * sc_fx
        # Double-ring Sanskrit-inspired golden mantra chakra + warm jade-gold mist wisps
        back_parts.append(_nagafx.mantra_seal_svg(seal_cx, seal_cy, (84.0 + 48.0 * su) * sc_fx, rot_deg=su * 145.0, opacity=0.78))
        back_parts.append(_nagafx.venom_mist_svg(seal_cx, seal_cy + 14.0 * sc_fx, (88.0 + 42.0 * su) * sc_fx, phase=su, opacity=0.54))
        # Primary uncoiling serpent with belly plates
        pts = []
        for i in range(28):
            t = i / 27.0
            ang = -math.pi * 0.6 + t * 2.5 * math.pi + su * 2.4
            rad = (26.0 + (78.0 + 38.0 * su) * (t ** 0.85)) * sc_fx
            pts.append((seal_cx + fd * math.cos(ang) * rad * 1.08, seal_cy + math.sin(ang) * rad * 0.64))
        front_parts.append(
            _nagafx.braided_nagapasha_coil_svg(_smooth_polyline(pts), width=16.0 * sc_fx, opacity=1.0, glow=True, pts=pts, belly_plates=True)
            + _nagapasha_golden_scale_bands_svg(pts, width=16.0 * sc_fx, opacity=0.95)
        )
        front_parts.append(
            _nagafx.cobra_head_svg(
                pts[-1][0], pts[-1][1], angle_deg=-10.0 * fd, scale=(0.84 + 0.18 * su) * sc_fx,
                facing=fd, uid=_uid("wsng0"), mouth_open=0.78, tongue_flick=0.85, glow_strength=0.92,
            )
        )
        # 2 flanking awakening emerald-gold spectral cobras rising from the uncoiling noose
        rise = 0.55 + 0.45 * _ease(su, "out")
        for a_idx, (edx, edy, ang_d, is_bk) in enumerate([(96.0, -96.0, -22.0, True), (108.0, 58.0, 14.0, False)]):
            s_pts = [
                (
                    _lerp(seal_cx, seal_cx + fd * edx * rise * sc_fx, j / 14.0),
                    _lerp(seal_cy, seal_cy + edy * rise * sc_fx, j / 14.0)
                    + math.sin((j / 14.0) * 2.0 * math.pi + su * 4.0) * 9.0 * sc_fx * math.sin(math.pi * (j / 14.0)),
                )
                for j in range(15)
            ]
            target_p = back_parts if is_bk else front_parts
            target_p.append(
                _nagafx.braided_nagapasha_coil_svg(
                    _smooth_polyline(s_pts), width=11.5 * sc_fx, opacity=0.90,
                    glow=True, dark_tint=is_bk, pts=s_pts, belly_plates=True,
                )
            )
            target_p.append(
                _nagafx.cobra_head_svg(
                    s_pts[-1][0], s_pts[-1][1], angle_deg=ang_d * fd, scale=0.72 * rise * sc_fx,
                    facing=fd, uid=_uid(f"wsnga{a_idx}"), mouth_open=0.80, tongue_flick=0.84, glow_strength=0.90,
                )
            )
    elif u < 0.65:
        lu = fx.get("lunge_u", _clamp01((u - 0.32) / 0.33))
        ext = _ease(lu, "out")
        if vn == "front":
            cx, cy = px, gy - 265.0 * sc_fx
            back_parts.append(_nagafx.mantra_seal_svg(cx, cy, (145.0 + 55.0 * ext) * sc_fx, rot_deg=lu * 180.0, opacity=0.68))
            back_parts.append(_nagafx.venom_mist_svg(cx, cy, 138.0 * sc_fx, phase=lu, opacity=0.48))
            pts = [
                (cx + math.cos(lu * 2.5 + i * 0.42) * (35.0 + 185.0 * (i / 24.0) * ext) * sc_fx,
                 cy + math.sin(lu * 2.5 + i * 0.42) * (24.0 + 125.0 * (i / 24.0) * ext) * sc_fx)
                for i in range(25)
            ]
            front_parts.append(
                _nagafx.braided_nagapasha_coil_svg(_smooth_polyline(pts), width=(14.5 + 8.0 * ext) * sc_fx, opacity=1.0, glow=True, pts=pts, belly_plates=True)
            )
            front_parts.append(_nagafx._front_cobra_hood_svg(cx, cy + 12.0 * sc_fx, scale=(0.68 + 0.48 * ext) * sc_fx, uid=_uid("wsfng"), phase=lu))
        else:
            reach = (170.0 + 275.0 * ext) * sc_fx
            back_parts.append(_nagafx.venom_mist_svg(hx + fd * reach * 0.35, hy, 104.0 * sc_fx, phase=lu, opacity=0.48))
            # 3 intertwined sinusoidal emerald-gold cobras with patterned belly plates & ember trails
            for s_idx, (y_off, r_mul, amp_b, h_sc, cw, is_bk, p_off) in enumerate([
                (-48.0, 0.86, 48.0, 0.84, 12.5, True, 1.4),
                (50.0, 0.82, 46.0, 0.82, 12.2, False, 2.7),
                (0.0, 1.00, 64.0, 1.08, 17.0, False, 0.0),
            ]):
                tx = hx + fd * reach * r_mul
                ty = hy + (6.0 + y_off) * sc_fx
                pts = []
                for i in range(28):
                    s = i / 27.0
                    bx = _lerp(hx, tx, s)
                    by = _lerp(hy, ty, s)
                    amp = amp_b * sc_fx * math.sin(math.pi * s)
                    wy = by - amp * math.sin(2.0 * math.pi * (1.45 * s - lu * 1.6) + p_off)
                    pts.append((bx, wy))
                target_p = back_parts if is_bk else front_parts
                target_p.append(
                    _nagafx.braided_nagapasha_coil_svg(
                        _smooth_polyline(pts), width=cw * sc_fx, opacity=0.95 if is_bk else 1.0,
                        glow=True, dark_tint=is_bk, pts=pts, belly_plates=True,
                    )
                )
                target_p.append(
                    _nagafx.cobra_head_svg(
                        pts[-1][0], pts[-1][1], angle_deg=0.0, scale=h_sc * sc_fx,
                        facing=fd, uid=_uid(f"wsngl{s_idx}"), mouth_open=0.95, tongue_flick=0.96, glow_strength=0.96,
                    )
                )
    else:
        bu = fx.get("bind_u", _clamp01((u - 0.65) / 0.35))
        cinch = _ease(bu, "out")
        if vn == "front":
            target_x, target_y = px, gy - 230.0 * sc_fx
            coil_rx = (165.0 - 28.0 * cinch) * sc_fx
            coil_ry = (38.0 - 5.0 * cinch) * sc_fx
        else:
            target_x = px + fd * 365.0 * sc_fx
            target_y = gy - 196.0 * sc_fx
            coil_rx = (84.0 - 18.0 * cinch) * sc_fx
            coil_ry = (22.0 - 3.0 * cinch) * sc_fx
        back_parts.append(_nagafx.venom_mist_svg(target_x, target_y, 120.0 * sc_fx, phase=bu, opacity=0.46))
        for dy_c in (-68.0, -32.0, 4.0, 42.0, 82.0, 120.0):
            cy_c = target_y + dy_c * sc_fx
            rx_c = coil_rx * (0.82 if dy_c > 70.0 else 1.0)
            bpts = [(target_x + rx_c * math.cos(math.pi + i * math.pi / 14.0), cy_c + coil_ry * math.sin(math.pi + i * math.pi / 14.0)) for i in range(15)]
            fpts = [(target_x + rx_c * math.cos(i * math.pi / 14.0), cy_c + coil_ry * math.sin(i * math.pi / 14.0)) for i in range(15)]
            back_parts.append(_nagafx.braided_nagapasha_coil_svg(_smooth_polyline(bpts), width=13.0 * sc_fx, opacity=0.92, dark_tint=True))
            front_parts.append(
                _nagafx.braided_nagapasha_coil_svg(_smooth_polyline(fpts), width=15.8 * sc_fx, opacity=1.0, glow=True, pts=fpts, belly_plates=True)
                + _nagapasha_golden_scale_bands_svg(fpts, width=15.8 * sc_fx, opacity=0.94)
            )
        if vn != "front":
            knot_x = target_x - fd * coil_rx * 0.92
            tether_d = f"M{hx:.1f} {hy:.1f} Q{0.5 * (hx + knot_x):.1f} {0.5 * (hy + target_y) + 14.0 * sc_fx:.1f} {knot_x:.1f} {target_y:.1f}"
            front_parts.append(_nagafx.braided_nagapasha_coil_svg(tether_d, width=12.5 * sc_fx, opacity=1.0, glow=True))
        # 2 flanking guardian cobra heads + pulsing Bandhana seal runes + struggle sparks
        front_parts.append(
            _nagafx.cobra_head_svg(
                target_x - fd * coil_rx * 1.05, target_y - 68.0 * sc_fx,
                angle_deg=-14.0 * fd, scale=0.86 * sc_fx, facing=fd, uid=_uid("wsngb1"),
            )
        )
        front_parts.append(
            _nagafx.cobra_head_svg(
                target_x + fd * coil_rx * 1.02, target_y - 24.0 * sc_fx,
                angle_deg=14.0 * fd, scale=0.80 * sc_fx, facing=-fd, uid=_uid("wsngb2"),
            )
        )
        front_parts.append(_nagafx.restraint_runes_svg(target_x, target_y + 18.0 * sc_fx, coil_rx * 1.08, 138.0 * sc_fx, pulse=0.88, phase=bu))
        if hasattr(_nagafx, "_struggle_sparks_svg"):
            front_parts.append(_nagafx._struggle_sparks_svg(target_x, target_y + 16.0 * sc_fx, coil_rx * 1.0, 124.0 * sc_fx, sc=sc_fx, phase=bu, pulse=0.86))

    return "".join(back_parts), "".join(front_parts)

def _draw_panchajanya_conch(cx, cy, angle_deg, facing, scale=1.0, vib=0.0):
    """Museum-grade 2.5D sacred Panchajanya Shankha conch shell (side & 3/4 profile).
    Features terraced spire whorls, fine parallel spiral conch ribbing, chased temple-gold
    mouth-rims (mouthpiece + aperture lip), jewel-studded filigree collar, and bell tassel.
    Local origin (0, 0) = mouthpiece tip (meets lips); horn flares along +x (for facing=+1).
    """
    fd = 1 if facing >= 0 else -1
    cx, cy = _safe_float(cx), _safe_float(cy)
    angle_deg = _safe_float(angle_deg)
    scale = max(0.05, _safe_float(scale, 1.0))
    vib = _safe_float(vib)
    gid_sh = _uid("shk")
    gid_lp = _uid("shl")
    gid_gd = _uid("shg")
    s_svg = (
        f'<defs>'
        f'<linearGradient id="{gid_sh}" x1="0" y1="0" x2="0.82" y2="1">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="36%" stop-color="#f4e6cb"/>'
        f'<stop offset="76%" stop-color="#e0cca4"/>'
        f'<stop offset="100%" stop-color="#b89d72"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_lp}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f7d2c6"/>'
        f'<stop offset="55%" stop-color="#e49a90"/>'
        f'<stop offset="100%" stop-color="#b4605a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_gd}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f6e6be"/>'
        f'<stop offset="42%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient>'
        f'</defs>'
        # Grounded subtle drop shadow
        f'<path d="M4 4 Q42 -38 94 -36 Q138 -28 148 4 Q140 40 94 44 Q42 38 4 12 Z" '
        f'transform="translate(3 5)" fill="#1c1230" opacity="0.22" stroke="none"/>'
        # Main pearlescent conch body with terraced shoulder ridge
        f'<path d="M8 -7 Q36 -38 88 -38 Q130 -34 146 -2 Q150 30 112 42 Q60 48 8 9 Z" '
        f'fill="url(#{gid_sh})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Fine parallel spiral conch ribbing following organic 3D whorl curvature
        f'<path d="M24 -17 Q34 1 26 19" fill="none" stroke="#c4aa7e" stroke-width="2.6" stroke-linecap="round" opacity="0.86"/>'
        f'<path d="M36 -25 Q49 1 39 27" fill="none" stroke="#b99c6e" stroke-width="3.0" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M52 -32 Q67 0 55 34" fill="none" stroke="#c4aa7e" stroke-width="2.8" stroke-linecap="round" opacity="0.86"/>'
        f'<path d="M68 -35 Q85 1 71 39" fill="none" stroke="#b99c6e" stroke-width="3.2" stroke-linecap="round" opacity="0.90"/>'
        f'<path d="M84 -36 Q102 2 88 41" fill="none" stroke="#c4aa7e" stroke-width="3.0" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M99 -34 Q115 2 101 40" fill="none" stroke="#b99c6e" stroke-width="2.6" stroke-linecap="round" opacity="0.84"/>'
        # Subtle warm ivory-pearl highlight ribs between grooves
        f'<path d="M43 -27 Q56 0 46 29 M75 -34 Q91 1 78 38" fill="none" stroke="#f7edd8" stroke-width="2.0" stroke-linecap="round" opacity="0.72"/>'
        # Rosy mother-of-pearl inner aperture with scalloped folds
        f'<path d="M112 -30 Q146 -18 148 6 Q144 34 108 40 Q127 14 112 -30 Z" '
        f'fill="url(#{gid_lp})" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="M122 -17 Q138 4 120 28 M129 -8 Q139 5 128 19" fill="none" stroke="#a6524e" stroke-width="2.8" stroke-linecap="round"/>'
        # Chased temple-gold aperture mouth-rim edging the flared lip!
        f'<path d="M110 -31 Q147 -19 149 6 Q145 34 107 41" fill="none" stroke="{INK}" stroke-width="7.8" stroke-linecap="round"/>'
        f'<path d="M110 -31 Q147 -19 149 6 Q145 34 107 41" fill="none" stroke="url(#{gid_gd})" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M114 -28 Q144 -17 146 6 Q142 30 111 37" fill="none" stroke="#f7edd8" stroke-width="1.6" stroke-dasharray="6 5" stroke-linecap="round" opacity="0.90"/>'
        # Upper pearlescent gloss highlight
        f'<path d="M22 -16 Q58 -34 106 -28" fill="none" stroke="#f7edd8" stroke-width="5.2" stroke-linecap="round" opacity="0.92"/>'
        # Chased temple-gold mouthpiece collar & terraced spire trim
        f'<path d="M-5 -10 L18 -14 L20 15 L-5 11 Z" fill="url(#{gid_gd})" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<line x1="2" y1="-10" x2="2" y2="11" stroke="#f7edd8" stroke-width="2.0" opacity="0.86"/>'
        f'<line x1="9" y1="-11" x2="9" y2="12" stroke="{GOLD_D}" stroke-width="2.4"/>'
        f'<circle cx="17" cy="0" r="4.8" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="15.8" cy="-1.2" r="1.5" fill="#f7edd8" stroke="none"/>'
        # Equatorial temple-gold filigree collar studded with ruby & pearl beads
        f'<path d="M44 -28 Q56 0 47 30" fill="none" stroke="{INK}" stroke-width="10.2" stroke-linecap="round"/>'
        f'<path d="M44 -28 Q56 0 47 30" fill="none" stroke="url(#{gid_gd})" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="M45 -24 Q55 0 47 26" fill="none" stroke="#f7edd8" stroke-width="1.8" stroke-dasharray="4 4" stroke-linecap="round" opacity="0.88"/>'
        f'<circle cx="51" cy="0" r="4.8" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="50" cy="-1.2" r="1.5" fill="#f7edd8" stroke="none"/>'
        f'<circle cx="49" cy="-13" r="2.4" fill="#f7edd8" stroke="{INK}" stroke-width="1.0"/>'
        f'<circle cx="49" cy="13" r="2.4" fill="#f7edd8" stroke="{INK}" stroke-width="1.0"/>'
        # Braided crimson-gold silk cord & lotus-bell tassel
        f'<path d="M48 29 Q55 52 44 70" fill="none" stroke="{INK}" stroke-width="7.4" stroke-linecap="round"/>'
        f'<path d="M48 29 Q55 52 44 70" fill="none" stroke="{CRIMSON}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M48 29 Q55 52 44 70" fill="none" stroke="{GOLD}" stroke-width="2.0" stroke-dasharray="4 4" stroke-linecap="round"/>'
        f'<circle cx="44" cy="70" r="5.6" fill="url(#{gid_gd})" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M39 75 L44 88 L49 75 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    rot_eff = fd * (angle_deg + vib * 0.8)
    sx_s = scale * fd
    return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_eff:.2f}) scale({sx_s:.4f} {scale:.4f})">{s_svg}</g>'


def _draw_panchajanya_conch_front(cx, cy, scale=1.0, vib=0.0):
    """Museum-grade 2.5D foreshortened front-view sacred Panchajanya conch pointed toward the viewer.
    Features fine spiral whorl ribbing, chased temple-gold mouth-rims, ruby collar, and bell tassel.
    """
    cx, cy = _safe_float(cx), _safe_float(cy)
    scale = max(0.05, _safe_float(scale, 1.0))
    vib = _safe_float(vib)
    gid_sh = _uid("shkf")
    gid_lp = _uid("shlf")
    gid_gd = _uid("shgf")
    s_svg = (
        f'<defs>'
        f'<radialGradient id="{gid_sh}" cx="42%" cy="32%" r="65%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="46%" stop-color="#f4e6cb"/>'
        f'<stop offset="80%" stop-color="#e0cca4"/>'
        f'<stop offset="100%" stop-color="#b89d72"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_lp}" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="#f5dcd0"/>'
        f'<stop offset="55%" stop-color="#e49a90"/>'
        f'<stop offset="100%" stop-color="#b4605a"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_gd}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{GOLD_D}"/>'
        f'<stop offset="50%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="#f6e6be"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<ellipse cx="0" cy="48" rx="48" ry="52" fill="#1c1230" opacity="0.22" stroke="none"/>'
        # Chased temple-gold mouthpiece collar at lips (0, 0)
        f'<rect x="-15" y="-9" width="30" height="20" rx="6" fill="url(#{gid_gd})" stroke="{INK}" stroke-width="4.2"/>'
        f'<line x1="-12" y1="-2" x2="12" y2="-2" stroke="#f7edd8" stroke-width="1.8" opacity="0.86"/>'
        f'<circle cx="0" cy="2" r="4.4" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>'
        # Pearlescent foreshortened spiral body
        f'<path d="M-16 8 Q-56 22 -54 56 Q-48 94 0 100 Q48 94 54 56 Q56 22 16 8 Z" '
        f'fill="url(#{gid_sh})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Fine parallel spiral conch ribbing wrapping across the foreshortened dome
        f'<path d="M-28 20 Q0 10 28 20 M-40 31 Q0 19 40 31 M-48 44 Q0 31 48 44 M-51 58 Q0 44 51 58" '
        f'fill="none" stroke="#bfa478" stroke-width="2.8" stroke-linecap="round" opacity="0.88"/>'
        # Rosy-pink fluted forward acoustic aperture framed by chased temple-gold mouth-rim!
        f'<ellipse cx="0" cy="66" rx="36" ry="27" fill="url(#{gid_lp})" stroke="{INK}" stroke-width="7.2"/>'
        f'<ellipse cx="0" cy="66" rx="36" ry="27" fill="none" stroke="url(#{gid_gd})" stroke-width="4.2"/>'
        f'<ellipse cx="0" cy="66" rx="33" ry="24" fill="none" stroke="#f7edd8" stroke-width="1.4" stroke-dasharray="6 5" opacity="0.86"/>'
        f'<path d="M-21 66 Q0 49 19 64 Q8 80 -11 74 Q-4 61 6 66" fill="none" stroke="#9e4d48" stroke-width="3.0" stroke-linecap="round"/>'
        # Specular shell gloss highlight
        f'<path d="M-32 23 Q-12 13 15 17" fill="none" stroke="#f7edd8" stroke-width="5.0" stroke-linecap="round" opacity="0.92"/>'
        # Chased temple-gold ornamental band with ruby boss & braided crimson-gold tassel
        f'<path d="M-42 38 Q0 49 42 38" fill="none" stroke="{INK}" stroke-width="9.4" stroke-linecap="round"/>'
        f'<path d="M-42 38 Q0 49 42 38" fill="none" stroke="url(#{gid_gd})" stroke-width="6.2" stroke-linecap="round"/>'
        f'<circle cx="0" cy="43" r="4.6" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="-1.2" cy="41.8" r="1.4" fill="#f7edd8" stroke="none"/>'
        f'<path d="M0 98 Q4 118 -2 134" fill="none" stroke="{INK}" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M0 98 Q4 118 -2 134" fill="none" stroke="{CRIMSON}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M0 98 Q4 118 -2 134" fill="none" stroke="{GOLD}" stroke-width="2.0" stroke-dasharray="4 4" stroke-linecap="round"/>'
        f'<circle cx="-2" cy="135" r="5.6" fill="url(#{gid_gd})" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-7 140 L-2 152 L3 140 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    rot_eff = vib * 1.1
    return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_eff:.2f}) scale({scale:.4f})">{s_svg}</g>'


def _render_shankha_fx(hand_near_scr, hand_far_scr, lip_scr, facing, fx, sc_fx, view="side"):
    """Render Panchajanya conch + expanding acoustic shockwave cones & sound-wave rings across all 3 views."""
    vn = _normalize_view(view)
    if vn == "front":
        return _render_shankha_fx_front(hand_near_scr, hand_far_scr, lip_scr, fx, sc_fx)

    fd = 1 if facing >= 0 else -1
    lip_lock = fx["lip_lock"]
    blow_env = fx["blow_env"]
    sound_u = fx["sound_u"]
    vib = fx["vib"]

    rest_x = hand_near_scr[0] + fd * 4.0 * sc_fx
    rest_y = hand_near_scr[1] - 10.0 * sc_fx
    mouth_x = _lerp(rest_x, lip_scr[0] - fd * 2.0 * sc_fx, lip_lock)
    mouth_y = _lerp(rest_y, lip_scr[1] + 2.0 * sc_fx, lip_lock)
    conch_angle = _lerp(-30.0, -9.0 if vn == "side" else -4.0, lip_lock)
    conch_scale = (0.82 if vn == "side" else 0.78) * sc_fx

    parts = []
    parts.append(_draw_panchajanya_conch(mouth_x, mouth_y, conch_angle, fd, scale=conch_scale, vib=vib))

    if sound_u > 0.01:
        horn_len = (118.0 if vn == "side" else 108.0) * sc_fx
        ox = mouth_x + fd * horn_len * math.cos(math.radians(conch_angle))
        oy = mouth_y + horn_len * math.sin(math.radians(conch_angle))
        dx_ax = fd * math.cos(math.radians(conch_angle))
        dy_ax = math.sin(math.radians(conch_angle))
        nx_ax, ny_ax = -dy_ax, dx_ax

        gid_c = _uid("scone")
        cone_len = (270.0 + 170.0 * sound_u) * sc_fx
        cone_hw = (86.0 + 58.0 * sound_u) * sc_fx
        c_end_x = ox + dx_ax * cone_len
        c_end_y = oy + dy_ax * cone_len
        cone_op = 0.28 * (0.45 + 0.55 * blow_env) * (1.0 - 0.35 * max(0.0, (sound_u - 0.72) / 0.28))
        parts.append(
            f'<defs><linearGradient id="{gid_c}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{cone_op * 1.45:.3f}"/>'
            f'<stop offset="45%" stop-color="#f2d58c" stop-opacity="{cone_op:.3f}"/>'
            f'<stop offset="100%" stop-color="#efbe54" stop-opacity="0"/>'
            f'</linearGradient></defs>'
            f'<path d="M{ox:.1f} {oy:.1f} '
            f'L{c_end_x + nx_ax * cone_hw:.1f} {c_end_y + ny_ax * cone_hw:.1f} '
            f'L{c_end_x - nx_ax * cone_hw:.1f} {c_end_y - ny_ax * cone_hw:.1f} Z" '
            f'fill="url(#{gid_c})" stroke="none"/>'
        )

        n_rings = 5
        for i in range(n_rings):
            ru = (sound_u * 1.45 - i * 0.24)
            if ru <= 0.0 or ru >= 1.05:
                continue
            ru_c = _clamp01(ru)
            dist = (28.0 + (405.0 if vn == "side" else 340.0) * (ru_c ** 0.88)) * sc_fx
            rcx = ox + dx_ax * dist
            rcy = oy + dy_ax * dist
            # Wider ellipse in 3/4 view to read as angled toward viewer
            r_minor = ((13.0 if vn == "side" else 28.0) + (42.0 if vn == "side" else 64.0) * ru_c) * sc_fx
            r_major = (28.0 + 106.0 * ru_c) * sc_fx
            ring_op = math.sin(math.pi * ru_c) ** 0.70
            if blow_env < 0.15:
                ring_op *= max(0.28, 1.0 - max(0.0, (sound_u - 0.78) / 0.22))
            sw_gold = (9.5 - 4.2 * ru_c) * sc_fx
            sw_white = (4.2 - 1.6 * ru_c) * sc_fx
            rot_ring = math.degrees(math.atan2(dy_ax, dx_ax))

            parts.append(
                f'<g transform="translate({rcx:.1f} {rcy:.1f}) rotate({rot_ring:.1f})">'
                f'<ellipse cx="0" cy="0" rx="{r_minor:.1f}" ry="{r_major:.1f}" '
                f'fill="none" stroke="#f1c666" stroke-width="{sw_gold * 1.8:.1f}" opacity="{ring_op * 0.36:.3f}"/>'
                f'<ellipse cx="0" cy="0" rx="{r_minor:.1f}" ry="{r_major:.1f}" '
                f'fill="none" stroke="#f2d58e" stroke-width="{sw_gold:.1f}" opacity="{ring_op * 0.86:.3f}"/>'
                f'<ellipse cx="0" cy="0" rx="{r_minor:.1f}" ry="{r_major:.1f}" '
                f'fill="none" stroke="#f7edd8" stroke-width="{sw_white:.1f}" opacity="{ring_op * 0.98:.3f}"/>'
                f'</g>'
            )

        for m in range(20):
            mu = (sound_u * 1.3 + _hash01(m, 13) * 0.85) % 1.0
            dist_m = (24.0 + 410.0 * mu) * sc_fx
            spread = (_hash01(m, 29) - 0.5) * 2.0 * (20.0 + 108.0 * mu) * sc_fx
            mx = ox + dx_ax * dist_m + nx_ax * spread
            my = oy + dy_ax * dist_m + ny_ax * spread - 8.0 * math.sin(mu * math.pi) * sc_fx
            mop = math.sin(math.pi * mu) * (0.55 + 0.45 * blow_env)
            if m % 3 == 0:
                sr = (8.0 + 8.0 * _hash01(m, 41)) * sc_fx
                parts.append(_star4(mx, my, sr, color="#f7edd8", op=mop * 0.96, rot=m * 17.0))
                parts.append(_star4(mx, my, sr * 0.65, color="#f2d17c", op=mop * 0.88, rot=m * 17.0 + 45.0))
            else:
                cr = (2.8 + 3.6 * _hash01(m, 53)) * sc_fx
                col = "#f7edd8" if m % 2 == 0 else "#f2d17c"
                parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{cr:.1f}" fill="{col}" opacity="{mop * 0.90:.3f}"/>')

    return "", "".join(parts)


def _render_shankha_fx_front(hand_near_scr, hand_far_scr, lip_scr, fx, sc_fx):
    """Front-view Shankha war-conch blow with forward acoustic shockwave cones & expanding concentric rings."""
    lip_lock = fx["lip_lock"]
    blow_env = fx["blow_env"]
    sound_u = fx["sound_u"]
    vib = fx["vib"]

    mid_hx = 0.5 * (hand_near_scr[0] + hand_far_scr[0])
    mid_hy = 0.5 * (hand_near_scr[1] + hand_far_scr[1])
    mouth_x = _lerp(mid_hx, lip_scr[0], lip_lock)
    mouth_y = _lerp(mid_hy - 12.0 * sc_fx, lip_scr[1] + 2.0 * sc_fx, lip_lock)

    back_parts = []
    front_parts = []

    # Forward-facing conch drawn at lips
    front_parts.append(_draw_panchajanya_conch_front(mouth_x, mouth_y, scale=0.76 * sc_fx, vib=vib))

    if sound_u > 0.01:
        # Origin of forward acoustic blast: the rosy-pink aperture facing the viewer
        ox = mouth_x
        oy = mouth_y + 48.0 * sc_fx

        # ---- Forward acoustic shockwave cones (radial golden-white flare beams + perspective cone halo)
        gid_rc = _uid("sfcone")
        cone_r = (260.0 + 180.0 * sound_u) * sc_fx
        cone_op = 0.34 * (0.45 + 0.55 * blow_env) * (1.0 - 0.35 * max(0.0, (sound_u - 0.72) / 0.28))
        front_parts.append(
            f'<defs><radialGradient id="{gid_rc}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{cone_op * 1.45:.3f}"/>'
            f'<stop offset="38%" stop-color="#f2d58c" stop-opacity="{cone_op:.3f}"/>'
            f'<stop offset="78%" stop-color="#efbe54" stop-opacity="{cone_op * 0.42:.3f}"/>'
            f'<stop offset="100%" stop-color="#efbe54" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{cone_r:.1f}" fill="url(#{gid_rc})"/>'
        )
        # 8 tapered acoustic shockwave cone wedges radiating forward from conch aperture
        for w_i in range(8):
            ang_c = math.radians(w_i * 45.0 + sound_u * 14.0)
            a0 = ang_c - math.radians(10.0)
            a1 = ang_c + math.radians(10.0)
            r_in = 22.0 * sc_fx
            r_out = (165.0 + 155.0 * sound_u) * sc_fx
            front_parts.append(
                f'<path d="M{ox + r_in * math.cos(a0):.1f} {oy + r_in * math.sin(a0):.1f} '
                f'L{ox + r_out * math.cos(a0):.1f} {oy + r_out * math.sin(a0):.1f} '
                f'L{ox + r_out * math.cos(a1):.1f} {oy + r_out * math.sin(a1):.1f} '
                f'L{ox + r_in * math.cos(a1):.1f} {oy + r_in * math.sin(a1):.1f} Z" '
                f'fill="#f4e2bc" opacity="{cone_op * 0.52:.3f}" stroke="none"/>'
            )

        # ---- 5 concentric forward-expanding acoustic shockwave rings rushing toward the viewer!
        n_rings = 5
        for i in range(n_rings):
            ru = (sound_u * 1.45 - i * 0.24)
            if ru <= 0.0 or ru >= 1.05:
                continue
            ru_c = _clamp01(ru)
            rx = (34.0 + 250.0 * (ru_c ** 0.92)) * sc_fx
            ry = (26.0 + 205.0 * (ru_c ** 0.92)) * sc_fx
            rcy = oy + 18.0 * ru_c * sc_fx
            ring_op = math.sin(math.pi * ru_c) ** 0.68
            if blow_env < 0.15:
                ring_op *= max(0.28, 1.0 - max(0.0, (sound_u - 0.78) / 0.22))
            sw_gold = (10.5 - 3.6 * ru_c) * sc_fx
            sw_white = (4.6 - 1.5 * ru_c) * sc_fx
            front_parts.append(
                f'<ellipse cx="{ox:.1f}" cy="{rcy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="#f1c666" stroke-width="{sw_gold * 1.85:.1f}" opacity="{ring_op * 0.34:.3f}"/>'
                f'<ellipse cx="{ox:.1f}" cy="{rcy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="#f2d58e" stroke-width="{sw_gold:.1f}" opacity="{ring_op * 0.88:.3f}"/>'
                f'<ellipse cx="{ox:.1f}" cy="{rcy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="#f7edd8" stroke-width="{sw_white:.1f}" opacity="{ring_op * 0.98:.3f}"/>'
            )

        # ---- Shimmering golden-white motes & 4-point sparkles rushing radially toward viewer
        for m in range(22):
            mu = (sound_u * 1.3 + _hash01(m, 13) * 0.85) % 1.0
            ang_m = _hash01(m, 29) * 2.0 * math.pi + mu * 0.35
            rad_m = (28.0 + 275.0 * mu) * sc_fx
            mx = ox + rad_m * math.cos(ang_m)
            my = oy + rad_m * 0.82 * math.sin(ang_m)
            mop = math.sin(math.pi * mu) * (0.55 + 0.45 * blow_env)
            if m % 3 == 0:
                sr = (8.0 + 8.5 * _hash01(m, 41)) * sc_fx
                front_parts.append(_star4(mx, my, sr, color="#f7edd8", op=mop * 0.96, rot=m * 17.0))
                front_parts.append(_star4(mx, my, sr * 0.65, color="#f2d17c", op=mop * 0.88, rot=m * 17.0 + 45.0))
            else:
                cr = (2.8 + 3.8 * _hash01(m, 53)) * sc_fx
                col = "#f7edd8" if m % 2 == 0 else "#f2d17c"
                front_parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{cr:.1f}" fill="{col}" opacity="{mop * 0.90:.3f}"/>')

    return "".join(back_parts), "".join(front_parts)


def _render_damaru_fx(hand_near_scr, facing, fx, sc_fx, view="side"):
    """Render Shiva's animated Damaru hourglass drum, swinging striker beads on cords,
    and vibrant expanding concentric warm-gold harmonic / cosmic rhythm rings & sparks."""
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    hx, hy = hand_near_scr
    rot_deg = fd * fx["drum_rot_deg"]
    flick = fx["flick_wave"]
    bead_w = fx["bead_wave"]
    top_hit = fx["top_strike"]
    bot_hit = fx["bot_strike"]
    u = fx["u"]
    cycles = fx["cycles"]

    back_parts = []
    front_parts = []

    # ---- Concentric harmonic sound rings!
    # In front & 3/4 views, emphasize luminous warm-gold harmonic sound rings radiating from the Damaru;
    # in side view, preserve the signature alternating golden-violet cosmic rhythm rings.
    n_rings = 5 if vn == "front" else 4
    for i in range(n_rings):
        ru = (u * cycles * 1.15 + i * (1.0 / n_rings)) % 1.0
        rad = (42.0 + (225.0 if vn == "front" else 195.0) * (ru ** 0.85)) * sc_fx
        op = ((1.0 - ru) ** 1.02) * (0.45 + 0.55 * math.sin(math.pi * min(1.0, ru * 2.2)))
        if vn == "front":
            # Warm-gold harmonic sound rings with subtle cream-gold inner shimmer
            is_bright = (i % 2 == 0)
            c_main = "#f2d078" if is_bright else "#f5cb5c"
            c_glow = "#e8a838" if is_bright else "#e5b646"
        else:
            is_gold = (i % 2 == 0)
            c_main = "#f2d078" if is_gold else "#b292bc"
            c_glow = "#e8a838" if is_gold else "#76528e"
        sw = (7.2 - 3.0 * ru) * sc_fx
        back_parts.append(
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{rad:.1f}" fill="none" stroke="{c_glow}" '
            f'stroke-width="{sw * 2.6:.1f}" opacity="{op * 0.36:.3f}"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{rad:.1f}" fill="none" stroke="{c_main}" '
            f'stroke-width="{sw:.1f}" opacity="{op * 0.94:.3f}"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{rad:.1f}" fill="none" stroke="#f5e7ca" '
            f'stroke-width="{sw * 0.44:.1f}" stroke-dasharray="{20 * sc_fx:.1f} {14 * sc_fx:.1f}" opacity="{op * 0.86:.3f}"/>'
        )

    # Warm-gold harmonic glow halo behind the Damaru (with violet cosmic outer depth in side/3-4)
    gid_da = _uid("dmra")
    if vn == "front":
        back_parts.append(
            f'<defs><radialGradient id="{gid_da}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f5e7ca" stop-opacity="0.70"/>'
            f'<stop offset="48%" stop-color="#f5c954" stop-opacity="0.38"/>'
            f'<stop offset="100%" stop-color="#c28436" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{122.0 * sc_fx:.1f}" fill="url(#{gid_da})"/>'
        )
    else:
        back_parts.append(
            f'<defs><radialGradient id="{gid_da}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f5e5c2" stop-opacity="0.62"/>'
            f'<stop offset="46%" stop-color="#9e7cae" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="#52356c" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{104.0 * sc_fx:.1f}" fill="url(#{gid_da})"/>'
        )

    # Orbiting harmonic golden rhythm motes
    for m in range(10):
        ma = m * 0.628 + u * 4.5
        mr = (68.0 + 118.0 * _hash01(m, 61)) * sc_fx
        mx = hx + mr * math.cos(ma)
        my = hy + mr * math.sin(ma)
        col = "#f2d27e" if (vn == "front" or m % 2 == 0) else "#bc9cc4"
        front_parts.append(_star4(mx, my, (6.2 + 4.0 * _hash01(m, 67)) * sc_fx, color=col, op=0.84))

    # ---- Bespoke 2.5D Hourglass Damaru rotated by rapid wrist-flick
    ds = (0.98 if vn == "front" else 0.94) * sc_fx
    gid_dw = _uid("dmrw")
    top_bulge = 6.0 * top_hit
    bot_bulge = 6.0 * bot_hit

    top_swing = _clamp(bead_w, -1.0, 1.0)
    bot_swing = -top_swing
    b1_x = -34.0 + 30.0 * max(0.0, top_swing) - 22.0 * max(0.0, -top_swing)
    b1_y = -48.0 * max(0.0, top_swing) + (-14.0) * (1.0 - max(0.0, top_swing)) + 16.0 * max(0.0, -top_swing)
    b1_cx = -44.0 - 12.0 * top_swing
    b1_cy = -26.0

    b2_x = 34.0 - 30.0 * max(0.0, bot_swing) + 22.0 * max(0.0, -bot_swing)
    b2_y = 48.0 * max(0.0, bot_swing) + (14.0) * (1.0 - max(0.0, bot_swing)) - 16.0 * max(0.0, -bot_swing)
    b2_cx = 44.0 + 12.0 * bot_swing
    b2_cy = 26.0

    # Museum-grade braided tension lacing cords with diamond waist cross-bindings & gold rim grommets
    lacing_pairs = ((-32, -12), (-18, 6), (-6, 18), (6, -18), (18, -6), (32, 12))
    lacing = "".join(
        f'<path d="M{x0:.1f} -41 L{x1:.1f} 41" stroke="{INK}" stroke-width="4.4" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M{x0:.1f} -41 L{x1:.1f} 41" stroke="#f5e6c4" stroke-width="2.5" stroke-linecap="round" opacity="0.94"/>'
        f'<path d="M{x0:.1f} -41 L{x1:.1f} 41" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="4 4" stroke-linecap="round" opacity="0.92"/>'
        for x0, x1 in lacing_pairs
    )
    grommets = "".join(
        f'<circle cx="{gx:.1f}" cy="-38" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="{gx:.1f}" cy="38" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.1"/>'
        for gx in (-30, -18, -6, 6, 18, 30)
    )

    arc_c2 = "#f2d384" if vn == "front" else "#ba9ac2"
    flick_arcs = (
        f'<path d="M-58 -60 Q-36 -80 0 -82 Q36 -80 58 -60" fill="none" stroke="#f2d384" '
        f'stroke-width="4.2" stroke-linecap="round" opacity="{0.34 + 0.52 * abs(flick):.3f}"/>'
        f'<path d="M-58 60 Q-36 80 0 82 Q36 80 58 60" fill="none" stroke="{arc_c2}" '
        f'stroke-width="4.2" stroke-linecap="round" opacity="{0.34 + 0.52 * abs(flick):.3f}"/>'
    )
    gid_dg = _uid("dmrg")
    damaru_svg = (
        f'<defs>'
        f'<linearGradient id="{gid_dw}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#6b2e10"/>'
        f'<stop offset="28%" stop-color="#c87430"/>'
        f'<stop offset="52%" stop-color="#e29648"/>'
        f'<stop offset="76%" stop-color="#a8521c"/>'
        f'<stop offset="100%" stop-color="#54200c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_dg}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{GOLD_D}"/>'
        f'<stop offset="45%" stop-color="{GOLD}"/>'
        f'<stop offset="72%" stop-color="#f6e6be"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient>'
        f'</defs>'
        + flick_arcs
        # Sculpted lathe-turned rosewood hourglass shell
        + f'<path d="M-40 -45 L40 -45 Q15 -7 15 0 Q15 7 40 45 L-40 45 Q-15 7 -15 0 Q-15 -7 -40 -45 Z" '
          f'fill="url(#{gid_dw})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        # Woodgrain contour ribs
        + f'<path d="M-24 -38 Q-9 -4 -9 0 Q-9 4 -24 38 M22 -38 Q8 -4 8 0 Q8 4 22 38" '
          f'fill="none" stroke="#6b2e10" stroke-width="2.0" opacity="0.48"/>'
        + lacing
        # Stretched parchment top & bottom drumheads with sacred resonance rings & rosette dot
        + f'<ellipse cx="0" cy="{-45 - top_bulge * 0.5:.1f}" rx="41" ry="{12.2 + top_bulge * 0.45:.1f}" '
          f'fill="#f5e6c4" stroke="{INK}" stroke-width="4.5"/>'
        + f'<ellipse cx="0" cy="{-45 - top_bulge * 0.5:.1f}" rx="30" ry="7.4" fill="none" stroke="#c89a56" stroke-width="2.2" opacity="0.82"/>'
        + f'<ellipse cx="0" cy="{-45 - top_bulge * 0.5:.1f}" rx="15" ry="3.8" fill="none" stroke="{CRIMSON}" stroke-width="1.6" stroke-dasharray="3 3" opacity="0.72"/>'
        + f'<circle cx="0" cy="{-45 - top_bulge * 0.5:.1f}" r="3.2" fill="{CRIMSON}" opacity="0.85"/>'
        + f'<ellipse cx="0" cy="{45 + bot_bulge * 0.5:.1f}" rx="41" ry="{12.2 + bot_bulge * 0.45:.1f}" '
          f'fill="#f2e2bc" stroke="{INK}" stroke-width="4.5"/>'
        + f'<ellipse cx="0" cy="{45 + bot_bulge * 0.5:.1f}" rx="30" ry="7.4" fill="none" stroke="#b88848" stroke-width="2.2" opacity="0.82"/>'
        + f'<ellipse cx="0" cy="{45 + bot_bulge * 0.5:.1f}" rx="15" ry="3.8" fill="none" stroke="{CRIMSON}" stroke-width="1.6" stroke-dasharray="3 3" opacity="0.72"/>'
        # Chased temple-gold drumhead rim collars & grommets
        + f'<path d="M-40 -40 Q0 -30 40 -40 M-40 40 Q0 50 40 40" fill="none" stroke="{INK}" stroke-width="7.8" stroke-linecap="round"/>'
        + f'<path d="M-40 -40 Q0 -30 40 -40 M-40 40 Q0 50 40 40" fill="none" stroke="url(#{gid_dg})" stroke-width="4.8" stroke-linecap="round"/>'
        + grommets
        # Jeweled crimson-gold brocade waist wrap with sacred rudraksha/gold beads
        + f'<rect x="-19" y="-11" width="38" height="22" rx="8" fill="{CRIMSON}" stroke="{INK}" stroke-width="4.2"/>'
        + f'<line x1="-17" y1="-4" x2="17" y2="-4" stroke="url(#{gid_dg})" stroke-width="3.0"/>'
        + f'<line x1="-17" y1="4" x2="17" y2="4" stroke="url(#{gid_dg})" stroke-width="3.0"/>'
        + f'<circle cx="-9" cy="0" r="2.8" fill="{GOLD_L}" stroke="{INK}" stroke-width="1.1"/>'
        + f'<circle cx="0" cy="0" r="4.0" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
        + f'<circle cx="9" cy="0" r="2.8" fill="{GOLD_L}" stroke="{INK}" stroke-width="1.1"/>'
        # Braided striker cord 1 + faceted temple-gold & rudraksha striker sphere
        + f'<path d="M-16 -2 Q{b1_cx:.1f} {b1_cy:.1f} {b1_x:.1f} {b1_y:.1f}" fill="none" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
        + f'<path d="M-16 -2 Q{b1_cx:.1f} {b1_cy:.1f} {b1_x:.1f} {b1_y:.1f}" fill="none" stroke="{CRIMSON}" stroke-width="3.8" stroke-linecap="round"/>'
        + f'<path d="M-16 -2 Q{b1_cx:.1f} {b1_cy:.1f} {b1_x:.1f} {b1_y:.1f}" fill="none" stroke="{GOLD_L}" stroke-width="2.4" stroke-dasharray="4 4" stroke-linecap="round"/>'
        + f'<circle cx="{b1_x:.1f}" cy="{b1_y:.1f}" r="9.4" fill="url(#{gid_dg})" stroke="{INK}" stroke-width="3.4"/>'
        + f'<circle cx="{b1_x:.1f}" cy="{b1_y:.1f}" r="5.0" fill="#8b4218" stroke="{INK}" stroke-width="1.3"/>'
        + f'<circle cx="{b1_x - 2.4:.1f}" cy="{b1_y - 2.4:.1f}" r="2.4" fill="#f7edd8" opacity="0.92"/>'
        # Braided striker cord 2 + faceted temple-gold & rudraksha striker sphere
        + f'<path d="M16 2 Q{b2_cx:.1f} {b2_cy:.1f} {b2_x:.1f} {b2_y:.1f}" fill="none" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
        + f'<path d="M16 2 Q{b2_cx:.1f} {b2_cy:.1f} {b2_x:.1f} {b2_y:.1f}" fill="none" stroke="{CRIMSON}" stroke-width="3.8" stroke-linecap="round"/>'
        + f'<path d="M16 2 Q{b2_cx:.1f} {b2_cy:.1f} {b2_x:.1f} {b2_y:.1f}" fill="none" stroke="{GOLD_L}" stroke-width="2.4" stroke-dasharray="4 4" stroke-linecap="round"/>'
        + f'<circle cx="{b2_x:.1f}" cy="{b2_y:.1f}" r="9.4" fill="url(#{gid_dg})" stroke="{INK}" stroke-width="3.4"/>'
        + f'<circle cx="{b2_x:.1f}" cy="{b2_y:.1f}" r="5.0" fill="#8b4218" stroke="{INK}" stroke-width="1.3"/>'
        + f'<circle cx="{b2_x - 2.4:.1f}" cy="{b2_y - 2.4:.1f}" r="2.4" fill="#f7edd8" opacity="0.92"/>'
    )

    front_parts.append(
        f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({rot_deg:.2f}) scale({ds:.4f})">{damaru_svg}</g>'
    )

    # ---- Sparks bursting from the struck drumhead!
    rad_r = math.radians(rot_deg)
    sin_r, cos_r = math.sin(rad_r), math.cos(rad_r)
    for is_top, hit_e in ((True, top_hit), (False, bot_hit)):
        if hit_e < 0.22:
            continue
        sign_y = -1.0 if is_top else 1.0
        sx_h = hx - sign_y * 46.0 * ds * sin_r
        sy_h = hy + sign_y * 46.0 * ds * cos_r
        front_parts.append(_star4(sx_h, sy_h, (20.0 + 12.0 * hit_e) * sc_fx, color="#f7edd8", op=hit_e * 0.96, rot=rot_deg))
        for sp in range(7):
            ang = math.radians(rot_deg + (sign_y * 90.0) + (sp - 3) * 26.0)
            dist = (20.0 + 48.0 * (1.0 - hit_e * 0.35) + 18.0 * _hash01(sp, 19)) * sc_fx
            px_s = sx_h + dist * math.cos(ang)
            py_s = sy_h + dist * math.sin(ang)
            col = "#f2d076" if (vn == "front" or sp % 2 == 0) else "#b898c0"
            front_parts.append(
                f'<line x1="{sx_h + dist * 0.42 * math.cos(ang):.1f}" y1="{sy_h + dist * 0.42 * math.sin(ang):.1f}" '
                f'x2="{px_s:.1f}" y2="{py_s:.1f}" stroke="{col}" stroke-width="{2.8 * sc_fx:.1f}" stroke-linecap="round" opacity="{hit_e * 0.92:.3f}"/>'
                + _star4(px_s, py_s, 6.8 * sc_fx, color="#f7edd8", op=hit_e * 0.88)
            )

    return "".join(back_parts), "".join(front_parts)


def _render_ankusha_fx(hand_near_scr, px, py, gy, facing, fx, state, sc, sc_fx, view="side"):
    """Render jeweled golden elephant goad (Ankusha), golden command arc ribbon,
    travelling specular star-glint, and subtle divine royal aura across side, front, and 3/4 views."""
    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    hx, hy = hand_near_scr
    hold_deg = fx["hold_deg"]
    rot_deg = fd * hold_deg
    glint_u = fx["glint_u"]
    aura_env = fx["aura_env"]
    tassel_deg = fx["tassel_deg"]
    f_sc = float(fx.get("foreshort_scale", 1.0))

    back_parts = []
    front_parts = []

    ds = 0.84 * f_sc * sc_fx
    rad_a = math.radians(rot_deg)
    head_x = hx + 166.0 * ds * math.sin(rad_a)
    head_y = hy - 166.0 * ds * math.cos(rad_a)

    # ---- Subtle royal golden divine aura behind the raised Ankusha apex
    if aura_env > 0.02:
        gid_au = _uid("anka")
        back_parts.append(
            f'<defs><radialGradient id="{gid_au}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f5e7c8" stop-opacity="{0.62 * aura_env:.3f}"/>'
            f'<stop offset="46%" stop-color="#eebc52" stop-opacity="{0.30 * aura_env:.3f}"/>'
            f'<stop offset="100%" stop-color="#e29530" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{head_x:.1f}" cy="{head_y:.1f}" r="{138.0 * sc_fx:.1f}" fill="url(#{gid_au})"/>'
            f'<circle cx="{head_x:.1f}" cy="{head_y:.1f}" r="{86.0 * sc_fx:.1f}" fill="none" stroke="#f2d48c" '
            f'stroke-width="{2.4 * sc_fx:.1f}" stroke-dasharray="{12 * sc_fx:.1f} {10 * sc_fx:.1f}" opacity="{0.58 * aura_env:.3f}"/>'
        )
        for r_i in range(12):
            ra = math.radians(r_i * 30.0 + fx["u"] * 18.0)
            r0 = 40.0 * sc_fx
            r1 = (94.0 + 22.0 * (r_i % 2)) * sc_fx
            back_parts.append(
                f'<line x1="{head_x + r0 * math.cos(ra):.1f}" y1="{head_y + r0 * math.sin(ra):.1f}" '
                f'x2="{head_x + r1 * math.cos(ra):.1f}" y2="{head_y + r1 * math.sin(ra):.1f}" '
                f'stroke="#f2ddb2" stroke-width="{2.4 * sc_fx:.1f}" stroke-linecap="round" opacity="{0.42 * aura_env:.3f}"/>'
            )

    # ---- Golden crescent motion ribbon during the commanding arc / strike
    smear_pts = fx.get("smear_pts")
    if smear_pts and fx.get("smear_alpha", 0.0) > 0.02:
        scr_pts = []
        base_py = float(gy) - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * sc
        for tip_j, tilt_j, dx_j, dy_j in smear_pts:
            px_j = float(px) + fd * dx_j * sc
            py_j = base_py + dy_j * sc
            scr_pts.append(
                _design_to_screen(tip_j, px_j, py_j, sc, float(gy), tilt_deg=fd * tilt_j, upper_body=True)
            )
        scr_pts[-1] = (head_x, head_y)
        rib_d = _tapered_ribbon_path(scr_pts, max_half_w=24.0 * sc_fx)
        front_parts.append(
            f'<path d="{rib_d}" fill="#f2d386" opacity="{fx["smear_alpha"] * 0.56:.3f}"/>'
            f'<path d="{_smooth_polyline(scr_pts)}" fill="none" stroke="#f7edd8" '
            f'stroke-width="{3.8 * sc_fx:.1f}" stroke-linecap="round" opacity="{fx["smear_alpha"] * 0.86:.3f}"/>'
        )

    # ---- Bespoke 2.5D Jeweled Golden Ankusha
    gid_ag = _uid("ankg")
    gid_as = _uid("anks")
    # In front view, hook curves gracefully inward/forward for balanced silhouette; flip x via hook_dir
    hook_dir = (-fd) if vn == "three_quarter" else fd
    ankusha_svg = (
        f'<defs>'
        f'<linearGradient id="{gid_ag}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f6ead0"/>'
        f'<stop offset="28%" stop-color="#f5c954"/>'
        f'<stop offset="72%" stop-color="#c28436"/>'
        f'<stop offset="100%" stop-color="#7c4e0c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_as}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#a87018"/>'
        f'<stop offset="38%" stop-color="#f4ca5c"/>'
        f'<stop offset="68%" stop-color="#f2ddb2"/>'
        f'<stop offset="100%" stop-color="#9e6412"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="-7.5" y="-146" width="15" height="232" rx="5" fill="url(#{gid_as})" stroke="{INK}" stroke-width="5.2"/>'
        f'<line x1="-2" y1="-138" x2="-2" y2="78" stroke="#f5e7ca" stroke-width="2.4" opacity="0.72"/>'
        f'<rect x="-9.5" y="40" width="19" height="12" rx="3" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="3.6"/>'
        f'<rect x="-9.0" y="-18" width="18" height="36" rx="4" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M-8 -8 H8 M-8 2 H8 M-8 10 H8" stroke="{GOLD}" stroke-width="2.4"/>'
        f'<rect x="-9.5" y="-56" width="19" height="12" rx="3" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="3.6"/>'
        f'<rect x="-10.5" y="-114" width="21" height="14" rx="4" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-12 84 Q0 114 12 84 Z" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="4.2"/>'
        f'<g transform="translate(-8 -108) rotate({tassel_deg:.1f})">'
        f'<path d="M0 0 Q-12 24 -8 54" fill="none" stroke="{CRIMSON}" stroke-width="6.0" stroke-linecap="round"/>'
        f'<circle cx="-8" cy="56" r="6.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
        f'</g>'
        f'<path d="M2 -146 Q20 -208 66 -202 Q92 -196 86 -156 Q72 -180 50 -178 Q24 -172 10 -142 Z" '
        f'fill="url(#{gid_ag})" stroke="{INK}" stroke-width="5.4" stroke-linejoin="round"/>'
        f'<path d="M16 -178 Q48 -198 76 -184" fill="none" stroke="#f7edd8" stroke-width="3.6" stroke-linecap="round" opacity="0.86"/>'
        f'<path d="M-10 -146 L0 -234 L10 -146 Z" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<line x1="0" y1="-152" x2="0" y2="-220" stroke="#f6ead0" stroke-width="2.8" opacity="0.88"/>'
        f'<path d="M-6 -160 Q-34 -168 -40 -144 Q-22 -148 -8 -140 Z" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="4.4"/>'
        f'<path d="M-18 -134 H18 L14 -154 H-14 Z" fill="url(#{gid_ag})" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-145" r="9.8" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="-3" cy="-148" r="3.2" fill="#f7edd8" opacity="0.94"/>'
        f'<circle cx="0" cy="-107" r="4.8" fill="#3e8e62" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="0" cy="-50" r="4.4" fill="#6f979f" stroke="{INK}" stroke-width="1.8"/>'
    )

    front_parts.append(
        f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({rot_deg:.2f}) scale({ds * hook_dir:.4f} {ds:.4f})">{ankusha_svg}</g>'
    )

    # ---- Travelling specular star-glint along the golden hook & spear-tip + rising golden motes
    if glint_u >= 0.0:
        if glint_u < 0.55:
            gu = glint_u / 0.55
            lx = _lerp(6.0, 74.0, gu)
            ly = _lerp(-146.0, -192.0, math.sin(gu * math.pi * 0.7))
        else:
            gu = (glint_u - 0.55) / 0.45
            lx = _lerp(74.0, 0.0, gu)
            ly = _lerp(-192.0, -230.0, gu)
        gx_l = lx * ds * hook_dir
        gy_l = ly * ds
        gx_s = hx + gx_l * math.cos(rad_a) - gy_l * math.sin(rad_a)
        gy_s = hy + gx_l * math.sin(rad_a) + gy_l * math.cos(rad_a)
        g_pop = math.sin(math.pi * _clamp01(glint_u)) ** 0.58
        front_parts.append(_star4(gx_s, gy_s, (28.0 * g_pop + 6.0) * sc_fx, color="#f7edd8", op=0.98 * g_pop, rot=15.0 + glint_u * 40.0))
        front_parts.append(_star4(gx_s, gy_s, (16.0 * g_pop + 4.0) * sc_fx, color="#f2cf74", op=0.92 * g_pop, rot=60.0 + glint_u * 40.0))

    if aura_env > 0.08:
        for m in range(10):
            mu = (fx["u"] * 1.4 + _hash01(m, 31)) % 1.0
            mx = head_x + (_hash01(m, 37) - 0.5) * 185.0 * sc_fx
            my = head_y + (55.0 - 138.0 * mu) * sc_fx
            mop = math.sin(math.pi * mu) * aura_env * 0.88
            if m % 3 == 0:
                front_parts.append(_star4(mx, my, 8.2 * sc_fx, color="#f5e5c2", op=mop))
            else:
                front_parts.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{3.2 * sc_fx:.1f}" fill="#f2d386" opacity="{mop:.3f}"/>')

    return "".join(back_parts), "".join(front_parts)


# ===========================================================================
# DEFAULT DEITY PRESETS & ATMOSPHERIC BACKDROPS
# ===========================================================================
MOVE_PRESETS = {
    "nagapasha_serpent_bind": dict(
        gender="male",
        skin="blue",
        hair="long",
        hair_color="black",
        lower="dhoti",
        lower_color="#28543d",
        upper="bare",
        headwear="kirita",
        jewelry=("earrings", "armlets", "bangles", "anklets"),
        muscle=0.66,
        trim=GOLD,
        face="oval",
    ),
    "pasha_lasso_whirl": dict(
        gender="male",
        skin="tan",
        hair="long",
        hair_color="black",
        lower="dhoti",
        lower_color="#b8322a",
        upper="bare",
        headwear="kirita",
        jewelry=("earrings", "armlets", "bangles", "anklets"),
        muscle=0.65,
        trim=GOLD,
        face="oval",
    ),
    "shankha_blow_call": dict(
        gender="male",
        skin="blue",
        hair="long",
        hair_color="black",
        lower="dhoti",
        lower_color="#f0c038",
        upper="bare",
        headwear="kirita",
        jewelry=("earrings", "armlets", "bangles", "anklets"),
        muscle=0.62,
        trim=GOLD,
        face="oval",
    ),
    "damaru_cosmic_beat": dict(
        gender="male",
        skin="blue",
        hair="topknot",
        hair_color="black",
        lower="dhoti",
        lower_color="#d67a34",
        upper="bare",
        headwear=None,
        jewelry=("earrings", "armlets", "bangles", "anklets"),
        muscle=0.68,
        trim=GOLD,
        face="oval",
    ),
    "ankusha_command": dict(
        gender="male",
        skin="tan",
        hair="long",
        hair_color="black",
        lower="dhoti",
        lower_color="#a82c3a",
        upper="bare",
        headwear="kirita",
        jewelry=("earrings", "armlets", "bangles", "anklets"),
        muscle=0.64,
        trim=GOLD,
        face="oval",
    ),
}

MOVE_PALETTES = {
    "pasha_lasso_whirl": "twilight_gold",
    "shankha_blow_call": "dawn_radiance",
    "damaru_cosmic_beat": "cosmic_violet",
    "ankusha_command": "royal_amber",
}


def sacred_backdrop(w=1280, h=720, gy=None, palette="twilight_gold"):
    """Rich storybook Puranic backdrop tailored to each sacred weapon's atmosphere."""
    gy = float(gy if gy is not None else h * 0.88)
    gid_sky = _uid("ssky")
    gid_sun = _uid("ssun")
    gid_gnd = _uid("sgnd")

    if palette == "dawn_radiance":
        c0, c1, c2 = "#283260", "#8e4e5c", "#e8a45c"
        sun_c0, sun_c1 = "#f3e2be", "#e8a54a"
        hill1, hill2 = "#422d52", "#5e3d50"
        g0, g1 = "#b8824c", "#6c4224"
    elif palette == "cosmic_violet":
        c0, c1, c2 = "#0d1028", "#23194a", "#462c6e"
        sun_c0, sun_c1 = "#c6acc8", "#6a4a82"
        hill1, hill2 = "#161636", "#241f48"
        g0, g1 = "#3d3154", "#1d162c"
    elif palette == "royal_amber":
        c0, c1, c2 = "#24193d", "#6c3648", "#d48a46"
        sun_c0, sun_c1 = "#f2deb8", "#f2a43c"
        hill1, hill2 = "#3b2340", "#583242"
        g0, g1 = "#ad7844", "#643c22"
    else:
        c0, c1, c2 = "#1d1a3c", "#6e384c", "#db8c48"
        sun_c0, sun_c1 = "#f2dfbc", "#f5a43a"
        hill1, hill2 = "#382442", "#543444"
        g0, g1 = "#b27c44", "#663e22"

    hy = gy - h * 0.06
    ov = 60.0
    stars = ""
    if palette == "cosmic_violet":
        stars = "".join(
            f'<circle cx="{_hash01(i, 71) * w:.1f}" cy="{_hash01(i, 83) * hy * 0.85:.1f}" '
            f'r="{1.1 + 1.8 * _hash01(i, 97):.1f}" fill="#f4e5c8" opacity="{0.35 + 0.5 * _hash01(i, 101):.2f}"/>'
            for i in range(28)
        )

    return (
        f'<defs>'
        f'<linearGradient id="{gid_sky}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{c0}"/>'
        f'<stop offset="56%" stop-color="{c1}"/>'
        f'<stop offset="100%" stop-color="{c2}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_sun}" cx="58%" cy="56%" r="50%">'
        f'<stop offset="0%" stop-color="{sun_c0}" stop-opacity="0.48"/>'
        f'<stop offset="48%" stop-color="{sun_c1}" stop-opacity="0.20"/>'
        f'<stop offset="100%" stop-color="{sun_c1}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_gnd}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{g0}"/>'
        f'<stop offset="100%" stop-color="{g1}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_sky})"/>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_sun})"/>'
        + stars
        + f'<path d="M{-ov} {hy:.1f} Q{w * 0.18:.1f} {hy - h * 0.17:.1f} {w * 0.38:.1f} {hy - h * 0.05:.1f} '
          f'Q{w * 0.56:.1f} {hy - h * 0.20:.1f} {w * 0.76:.1f} {hy - h * 0.06:.1f} '
          f'Q{w * 0.90:.1f} {hy - h * 0.15:.1f} {w + ov} {hy - h * 0.04:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" '
          f'fill="{hill1}" opacity="0.78"/>'
        + f'<path d="M{-ov} {hy + h * 0.02:.1f} Q{w * 0.26:.1f} {hy - h * 0.08:.1f} {w * 0.52:.1f} {hy + h * 0.01:.1f} '
          f'Q{w * 0.78:.1f} {hy - h * 0.09:.1f} {w + ov} {hy:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" '
          f'fill="{hill2}" opacity="0.84"/>'
        + f'<rect x="{-ov}" y="{hy + h * 0.02:.1f}" width="{w + 2 * ov}" height="{h - hy + ov:.1f}" fill="url(#{gid_gnd})"/>'
        + f'<line x1="{-ov}" y1="{hy + h * 0.02:.1f}" x2="{w + ov}" y2="{hy + h * 0.02:.1f}" stroke="#2c1a18" stroke-width="3" opacity="0.50"/>'
    )


def _add_puffed_cheek(fig, puff_amt, view="side"):
    """Inject expressive puffed cheek(s) onto a Figure's face layer across side, front, and 3/4 views."""
    if puff_amt <= 0.04:
        return
    vn = _normalize_view(view)
    sk = fig.sk
    p = _clamp01(puff_amt)
    warm = ch._skin_warm(sk)

    if vn == "front":
        rx = 16.0 + 18.0 * p
        ry = 14.0 + 16.0 * p
        parts = []
        for sd in (-1, 1):
            cx = 540.0 + sd * (72.0 + 7.0 * p)
            cy = 832.0 + 2.0 * p
            parts.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{sk["base"]}" stroke="none"/>'
                f'<ellipse cx="{cx - sd * 3:.1f}" cy="{cy - 4:.1f}" rx="{rx * 0.74:.1f}" ry="{ry * 0.68:.1f}" fill="{sk["light"]}" opacity="0.70" stroke="none"/>'
                f'<ellipse cx="{cx + sd * 2:.1f}" cy="{cy + 3:.1f}" rx="{rx * 0.62:.1f}" ry="{ry * 0.50:.1f}" fill="{warm}" opacity="0.48" stroke="none"/>'
                f'<path d="M{cx - sd * rx * 0.45:.1f} {cy - ry * 0.66:.1f} '
                f'Q{cx + sd * rx * 0.15:.1f} {cy + ry * 0.06:.1f} {cx - sd * rx * 0.35:.1f} {cy + ry * 0.82:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="{3.6 + 1.4 * p:.1f}" stroke-linecap="round" opacity="0.54"/>'
            )
        fig.add("face", f'<g opacity="{min(1.0, p * 1.15):.3f}">{"".join(parts)}</g>')
        return

    if vn == "three_quarter":
        rx = 16.0 + 18.0 * p
        ry = 14.0 + 16.0 * p
        cx1, cy1 = 496.0 - 4.0 * p, 830.0 + 2.0 * p
        cx2, cy2 = 618.0 + 5.0 * p, 828.0 + 2.0 * p
        cheek_svg = (
            f'<g opacity="{min(1.0, p * 1.15):.3f}">'
            f'<ellipse cx="{cx1:.1f}" cy="{cy1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{sk["base"]}" stroke="none"/>'
            f'<ellipse cx="{cx1 - 2:.1f}" cy="{cy1 - 4:.1f}" rx="{rx * 0.72:.1f}" ry="{ry * 0.66:.1f}" fill="{sk["light"]}" opacity="0.68" stroke="none"/>'
            f'<ellipse cx="{cx2:.1f}" cy="{cy2:.1f}" rx="{rx * 0.72:.1f}" ry="{ry * 0.86:.1f}" fill="{sk["base"]}" stroke="none"/>'
            f'<path d="M{cx1 - rx * 0.52:.1f} {cy1 - ry * 0.62:.1f} '
            f'Q{cx1 - rx * 0.96:.1f} {cy1 + ry * 0.08:.1f} {cx1 - rx * 0.36:.1f} {cy1 + ry * 0.82:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{4.8 + 2.0 * p:.1f}" stroke-linecap="round" opacity="0.82"/>'
            f'</g>'
        )
        fig.add("face", fig._mirror(cheek_svg))
        return

    rx = 18.0 + 21.0 * p
    ry = 16.0 + 18.0 * p
    cx = 608.0 + 9.0 * p
    cy = 825.0 + 3.0 * p
    cheek_svg = (
        f'<g opacity="{min(1.0, p * 1.15):.3f}">'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{sk["base"]}" stroke="none"/>'
        f'<ellipse cx="{cx - 3:.1f}" cy="{cy - 4:.1f}" rx="{rx * 0.76:.1f}" ry="{ry * 0.70:.1f}" fill="{sk["light"]}" opacity="0.72" stroke="none"/>'
        f'<ellipse cx="{cx + 2:.1f}" cy="{cy + 4:.1f}" rx="{rx * 0.64:.1f}" ry="{ry * 0.52:.1f}" fill="{warm}" opacity="0.52" stroke="none"/>'
        f'<path d="M{cx - rx * 0.68:.1f} {cy - ry * 0.64:.1f} '
        f'Q{cx - rx * 1.08:.1f} {cy + ry * 0.06:.1f} {cx - rx * 0.42:.1f} {cy + ry * 0.88:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="{5.2 + 2.2 * p:.1f}" stroke-linecap="round" opacity="0.84"/>'
        f'<path d="M{cx + rx * 0.48:.1f} {cy + ry * 0.64:.1f} '
        f'Q{cx + rx * 0.96:.1f} {cy + ry * 0.10:.1f} {cx + rx * 0.66:.1f} {cy - ry * 0.56:.1f}" '
        f'fill="none" stroke="{sk["shade"]}" stroke-width="4.4" stroke-linecap="round" opacity="0.68"/>'
        f'</g>'
    )
    fig.add("face", fig._mirror(cheek_svg))


def _add_shiva_details(fig, view="side"):
    """Add luminous crescent moon on Shiva's topknot + sacred forehead tripundra across side, front, and 3/4 views."""
    vn = _normalize_view(view)
    if vn == "front":
        moon = (
            f'<g transform="translate(596 516) rotate(14)">'
            f'<circle cx="2" cy="0" r="36" fill="#f5e7ca" opacity="0.24" stroke="none"/>'
            f'<path d="M-8 -30 A30 30 0 1 1 -8 30 A22 22 0 1 0 -8 -30 Z" '
            f'fill="#f7edd8" stroke="{INK}" stroke-width="5.2"/>'
            f'</g>'
        )
        fig.add("headwear", moon)
        trip = (
            f'<g stroke="#f5ecd8" stroke-width="7.0" stroke-linecap="round" fill="none">'
            f'<path d="M498 682 Q540 686 582 682"/>'
            f'<path d="M494 696 Q540 700 586 696"/>'
            f'<path d="M498 710 Q540 714 582 710"/>'
            f'</g>'
            f'<circle cx="540" cy="696" r="6.0" fill="{CRIMSON}" stroke="none"/>'
        )
        fig.add("face", trip)
        return

    if vn == "three_quarter":
        moon = (
            f'<g transform="translate(578 518) rotate(-10)">'
            f'<circle cx="2" cy="0" r="36" fill="#f5e7ca" opacity="0.24" stroke="none"/>'
            f'<path d="M-8 -30 A30 30 0 1 1 -8 30 A22 22 0 1 0 -8 -30 Z" '
            f'fill="#f7edd8" stroke="{INK}" stroke-width="5.2"/>'
            f'</g>'
        )
        fig.add("headwear", fig._mirror(moon))
        trip = (
            f'<g stroke="#f5ecd8" stroke-width="7.0" stroke-linecap="round" fill="none">'
            f'<path d="M524 684 Q564 688 598 684"/>'
            f'<path d="M520 698 Q564 702 600 698"/>'
            f'<path d="M524 712 Q564 716 598 712"/>'
            f'</g>'
            f'<circle cx="566" cy="698" r="5.8" fill="{CRIMSON}" stroke="none"/>'
        )
        fig.add("face", fig._mirror(trip))
        return

    moon = (
        f'<g transform="translate(566 532) rotate(-20)">'
        f'<circle cx="2" cy="0" r="36" fill="#f5e7ca" opacity="0.24" stroke="none"/>'
        f'<path d="M-8 -30 A30 30 0 1 1 -8 30 A22 22 0 1 0 -8 -30 Z" '
        f'fill="#f7edd8" stroke="{INK}" stroke-width="5.2"/>'
        f'</g>'
    )
    fig.add("headwear", fig._mirror(moon))
    trip = (
        f'<g stroke="#f5ecd8" stroke-width="7.5" stroke-linecap="round" fill="none">'
        f'<path d="M598 692 Q618 694 630 692"/>'
        f'<path d="M596 706 Q618 708 632 706"/>'
        f'<path d="M598 720 Q618 722 630 720"/>'
        f'</g>'
        f'<circle cx="622" cy="706" r="5.5" fill="{CRIMSON}" stroke="none"/>'
    )
    fig.add("face", fig._mirror(trip))


# ===========================================================================
# PUBLIC ENTRY POINT: sacred_frame(...)
# ===========================================================================
def sacred_frame(
    move,
    phase,
    figure_kwargs=None,
    w=1280,
    h=720,
    facing=1,
    palette=None,
    px=None,
    gy=None,
    sc=None,
    boil=0,
    backdrop=True,
    return_meta=False,
    view="side",
):
    """Render a full 2D/2.5D SVG scene for one of the 4 sacred non-blade weapon moves.

    Parameters
    ----------
    move : str
        One of MOVES keys ('pasha_lasso_whirl', 'shankha_blow_call', 'damaru_cosmic_beat', 'ankusha_command').
    phase : float
        Normalized animation phase in [0.0, 1.0].
    figure_kwargs : dict | None
        Optional overrides passed to crayon_human.Figure (e.g. skin, lower_color, headwear, gender, muscle).
    w, h : int
        Output SVG viewport size (default 1280x720).
    facing : int
        +1 (facing right) or -1 (facing left).
    palette : str | None
        Backdrop palette override ('twilight_gold', 'dawn_radiance', 'cosmic_violet', 'royal_amber').
    view : str
        Camera angle: 'side' (default, 100% backward compatible), 'front', or 'three_quarter' (aliases '3_4', '34').
    """
    if move not in MOVES:
        raise ValueError(f"Unknown sacred weapon move '{move}'. Valid moves: {sorted(MOVES.keys())}")
    try:
        _ph = float(phase)
        phase = _ph if math.isfinite(_ph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5

    vn = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    state = MOVES[move](phase, facing=fd, view=vn)

    sy_res = h / 720.0
    eff_sc = float(sc) if sc is not None else (0.365 * sy_res)
    eff_gy = float(gy) if gy is not None else (h * 0.89)

    if px is None:
        if vn == "front":
            eff_px = w * 0.50
        elif vn == "three_quarter":
            if move in ("pasha_lasso_whirl", "nagapasha_serpent_bind", "shankha_blow_call"):
                eff_px = w * (0.40 if fd > 0 else 0.60)
            else:
                eff_px = w * (0.46 if fd > 0 else 0.54)
        else:
            if move in ("pasha_lasso_whirl", "nagapasha_serpent_bind", "shankha_blow_call"):
                eff_px = w * (0.33 if fd > 0 else 0.67)
            else:
                eff_px = w * (0.43 if fd > 0 else 0.57)
    else:
        eff_px = float(px)

    spec = dict(MOVE_PRESETS.get(move, MOVE_PRESETS["ankusha_command"]))
    use_default_shiva = (move == "damaru_cosmic_beat" and (not figure_kwargs or "headwear" not in figure_kwargs))
    if figure_kwargs:
        spec.update(figure_kwargs)

    fig_px = eff_px + state["dx"] * eff_sc
    base_py = eff_gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc
    fig_py = base_py + state["dy"] * eff_sc

    fig_kw = dict(spec)
    fig_kw.update(
        pose="stand",
        view=vn,
        facing=fd,
        arms=state["arms"],
        tilt=state["tilt"],
        head_tilt=state["head_tilt"],
        expression=state["expression"],
        mouth=state["mouth"],
        brow_dy=state["brow_dy"],
        gaze=state["gaze"],
        hair_sway=state["hair_sway"],
        cloth_sway=state["cloth_sway"],
        pallu_sway=state["pallu_sway"],
        neck_sway=state["neck_sway"],
        jewel_sway=state["jewel_sway"],
    )
    if state.get("legs") is not None:
        fig_kw["legs"] = state["legs"]
    if state.get("lid") is not None:
        fig_kw["lid"] = state["lid"]

    fig = Figure(_uid("sfig"), **fig_kw)

    fx = state["fx_spec"]
    if fx.get("kind") == "shankha" and fx.get("cheek_puff", 0.0) > 0.04:
        _add_puffed_cheek(fig, fx["cheek_puff"], view=vn)
    if use_default_shiva:
        _add_shiva_details(fig, view=vn)

    fig.place(fig_px, fig_py, eff_sc)
    wrapped = anim.wrap_squash_stretch(
        fig, fig_px, eff_gy,
        sx=state["squash_x"], sy=state["squash_y"], deg=state["lean"],
    )
    fig_svg = wrapped.svg()

    def _to_scr(pt, upper=True, head_tilt=0.0):
        return _design_to_screen(
            pt, fig_px, fig_py, eff_sc, eff_gy,
            tilt_deg=state["tilt"], lean_deg=state["lean"],
            sx=state["squash_x"], sy=state["squash_y"],
            upper_body=upper, head_tilt_deg=head_tilt,
        )

    # Compute exact wrist anchors using the Figure's actual shoulder half-width (fig.sw)
    if vn == "side":
        hand_near_design = state["hand_near_design"]
        hand_far_design = state["hand_far_design"]
        lip_design = (DESIGN_HEAD_X + fd * 106.0, 838.0)
    else:
        p_idx = state.get("primary_arm_idx", 1)
        s_idx = state.get("secondary_arm_idx", 0)
        hand_near_design = _arm_wrist_for_figure(state["arms"][p_idx], vn, fd, sw=fig.sw)
        hand_far_design = _arm_wrist_for_figure(state["arms"][s_idx], vn, fd, sw=fig.sw)
        if vn == "front":
            lip_design = (DESIGN_HEAD_X, 868.0)
        else:
            lip_design = (DESIGN_HEAD_X + fd * 28.0, 868.0)

    hand_near_scr = _to_scr(hand_near_design, upper=True)
    hand_far_scr = _to_scr(hand_far_design, upper=True)
    lip_scr = _to_scr(lip_design, upper=True, head_tilt=state["head_tilt"])

    sc_fx = eff_sc / 0.37

    back_fx = [
        f'<ellipse cx="{fig_px:.1f}" cy="{eff_gy + 4:.1f}" rx="{102.0 * sc_fx:.1f}" ry="{15.0 * sc_fx:.1f}" '
        f'fill="#1a0e22" opacity="0.32"/>'
    ]
    front_fx = []

    kind = fx.get("kind")
    if kind in ("pasha", "nagapasha"):
        if kind == "nagapasha":
            b_s, f_s = _render_nagapasha_fx(hand_near_scr, fig_px, eff_gy, fd, fx, sc_fx, view=vn)
        else:
            b_s, f_s = _render_pasha_fx(hand_near_scr, fig_px, eff_gy, fd, fx, sc_fx, view=vn)
        back_fx.append(b_s)
        front_fx.append(f_s)
        if fx.get("dust_progress", -1.0) >= 0.0:
            front_fx.append(
                shots.step_dust(
                    fig_px + (0.0 if vn == "front" else fd * 44.0 * sc_fx), eff_gy,
                    direction=fd, progress=fx["dust_progress"],
                    scale=1.15 * sc_fx, seed=11,
                )
            )
    elif kind == "shankha":
        b_s, f_s = _render_shankha_fx(hand_near_scr, hand_far_scr, lip_scr, fd, fx, sc_fx, view=vn)
        back_fx.append(b_s)
        front_fx.append(f_s)
    elif kind == "damaru":
        b_s, f_s = _render_damaru_fx(hand_near_scr, fd, fx, sc_fx, view=vn)
        back_fx.append(b_s)
        front_fx.append(f_s)
    elif kind == "ankusha":
        b_s, f_s = _render_ankusha_fx(hand_near_scr, fig_px, fig_py, eff_gy, fd, fx, state, eff_sc, sc_fx, view=vn)
        back_fx.append(b_s)
        front_fx.append(f_s)

    bg_svg = sacred_backdrop(w=w, h=h, gy=eff_gy, palette=palette or MOVE_PALETTES.get(move, "twilight_gold")) if backdrop else ""
    body = bg_svg + "".join(back_fx) + fig_svg + "".join(front_fx)
    svg_out = scene([], w=w, h=h, bg=body, boil=boil)

    if return_meta:
        meta = dict(
            move=move,
            view=vn,
            phase=state["phase"],
            stage=state["stage"],
            hand_near=hand_near_scr,
            hand_far=hand_far_scr,
            lip=lip_scr,
            fig_px=fig_px,
            fig_py=fig_py,
            ground_y=eff_gy,
        )
        return svg_out, meta
    return svg_out


# ===========================================================================
# MUSEUM-GRADE SACRED WEAPONS & ATTRIBUTES CATALOG (8 CANONICAL ITEMS)
# ===========================================================================
def _draw_padma_lotus(cx=0.0, cy=0.0, scale=1.0, phase=0.5):
    """Museum-grade Padma Lotus with 3 concentric tiers of jewel-studded petals,
    delicate petal vein striations, gold-edged tips, golden seed-pod crown, and coiled jade stem."""
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(scale, 1.0))
    p = _clamp01(phase)
    bloom = 0.92 + 0.08 * math.sin(p * 2.0 * math.pi)
    gid_p1 = _uid("pd1")
    gid_p2 = _uid("pd2")
    gid_gd = _uid("pdg")

    parts = [
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.4f})" pointer-events="none">',
        f'<defs>'
        f'<linearGradient id="{gid_p1}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#b83e54"/>'
        f'<stop offset="55%" stop-color="#e46c7e"/>'
        f'<stop offset="100%" stop-color="#f6c4c6"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_p2}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#d8586c"/>'
        f'<stop offset="58%" stop-color="#f098a2"/>'
        f'<stop offset="100%" stop-color="#f7edd8"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_gd}" cx="45%" cy="35%" r="60%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="48%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</radialGradient>'
        f'</defs>',
        # Coiled jade stem & curved calyx sepals
        f'<path d="M0 16 Q-12 52 6 88 Q14 104 4 118" fill="none" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>',
        f'<path d="M0 16 Q-12 52 6 88 Q14 104 4 118" fill="none" stroke="#3e8e62" stroke-width="6.8" stroke-linecap="round"/>',
        f'<path d="M-2 22 Q-11 52 4 86" fill="none" stroke="#7cb68a" stroke-width="2.2" stroke-linecap="round" opacity="0.82"/>',
        f'<path d="M-4 18 Q-44 26 -62 10 Q-34 4 -4 8 Z" fill="#3e8e62" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>',
        f'<path d="M4 18 Q44 26 62 10 Q34 4 4 8 Z" fill="#3e8e62" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>',
    ]

    # Tier 1: 5 wide outer rose petals with delicate vein lines & gold-tipped accents
    for ang in (-62, -32, 0, 32, 62):
        r_ang = ang * bloom
        parts.append(
            f'<g transform="rotate({r_ang:.1f})">'
            f'<path d="M0 12 Q-26 -14 -18 -56 Q0 -76 18 -56 Q26 -14 0 12 Z" '
            f'fill="url(#{gid_p1})" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M0 4 L0 -62" stroke="#f7edd8" stroke-width="1.8" opacity="0.62"/>'
            f'<circle cx="0" cy="-60" r="2.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.1"/>'
            f'</g>'
        )

    # Tier 2: 4 lush mid-tier cupped petals with pearl dew-jewels
    for ang in (-42, -15, 15, 42):
        r_ang = ang * bloom
        parts.append(
            f'<g transform="rotate({r_ang:.1f})">'
            f'<path d="M0 10 Q-20 -12 -14 -48 Q0 -66 14 -48 Q20 -12 0 10 Z" '
            f'fill="url(#{gid_p2})" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-42" r="2.6" fill="#f7edd8" stroke="{GOLD_D}" stroke-width="1.0"/>'
            f'</g>'
        )

    # Tier 3: Central golden seed-pod crown studded with ruby & pearl jewels
    parts.append(
        f'<ellipse cx="0" cy="-8" rx="22" ry="13" fill="url(#{gid_gd})" stroke="{INK}" stroke-width="3.8"/>'
        f'<circle cx="0" cy="-10" r="5.0" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="-1.5" cy="-11.5" r="1.6" fill="#f7edd8" stroke="none"/>'
    )
    for jx, jy in ((-11, -9), (11, -9), (-6, -3), (6, -3), (0, -17)):
        parts.append(f'<circle cx="{jx}" cy="{jy}" r="2.5" fill="#f7edd8" stroke="{INK}" stroke-width="1.1"/>')
    # Inner foreground cupping petals framing the golden pod
    for ang in (-24, 24):
        parts.append(
            f'<g transform="rotate({ang:.1f})">'
            f'<path d="M0 12 Q-14 -4 -10 -30 Q0 -42 10 -30 Q14 -4 0 12 Z" '
            f'fill="url(#{gid_p2})" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'</g>'
        )
    parts.append("</g>")
    return "".join(parts)


def _draw_akshamala(cx=0.0, cy=0.0, scale=1.0, phase=0.5):
    """Museum-grade Akshamala (sacred Rudraksha & gold prayer mala) with ribbed Rudraksha beads,
    chased temple-gold spacer caps, ruby-crowned Sumeru guru-bead, and braided crimson-gold tassel."""
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(scale, 1.0))
    p = _clamp01(phase)
    gid_b = _uid("aksb")
    gid_g = _uid("aksg")
    sway = 5.0 * math.sin(p * 2.0 * math.pi)
    parts = [
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.4f})" pointer-events="none">',
        f'<defs>'
        f'<radialGradient id="{gid_b}" cx="35%" cy="30%" r="65%">'
        f'<stop offset="0%" stop-color="#c4783e"/>'
        f'<stop offset="55%" stop-color="#8b421c"/>'
        f'<stop offset="100%" stop-color="#4e200e"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_g}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="48%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient>'
        f'</defs>',
        # Braided sacred thread loop
        f'<ellipse cx="0" cy="-6" rx="46" ry="54" fill="none" stroke="{INK}" stroke-width="5.2"/>',
        f'<ellipse cx="0" cy="-6" rx="46" ry="54" fill="none" stroke="{CRIMSON}" stroke-width="2.6"/>',
    ]
    n_beads = 18
    for i in range(n_beads):
        ang = -math.pi * 0.5 + i * (2.0 * math.pi / n_beads)
        bx = 46.0 * math.cos(ang)
        by = -6.0 + 54.0 * math.sin(ang)
        if i == n_beads // 2:
            # Skip bottom center for ornate Sumeru guru-bead
            continue
        # Gold spacer bead between Rudrakshas
        ang_mid = ang + math.pi / n_beads
        gx = 46.0 * math.cos(ang_mid)
        gy = -6.0 + 54.0 * math.sin(ang_mid)
        parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="3.4" fill="url(#{gid_g})" stroke="{INK}" stroke-width="1.4"/>')
        # Ribbed Rudraksha bead
        parts.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="8.2" fill="url(#{gid_b})" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M{bx - 3.5:.1f} {by - 6.0:.1f} Q{bx - 1.5:.1f} {by:.1f} {bx - 3.5:.1f} {by + 6.0:.1f} '
            f'M{bx + 3.2:.1f} {by - 6.0:.1f} Q{bx + 1.5:.1f} {by:.1f} {bx + 3.2:.1f} {by + 6.0:.1f}" '
            f'fill="none" stroke="#421a0a" stroke-width="1.3" opacity="0.72"/>'
            f'<circle cx="{bx - 2.4:.1f}" cy="{by - 2.6:.1f}" r="1.9" fill="#f2d5a4" opacity="0.78"/>'
        )
    # Ornate golden Sumeru guru-bead at bottom + crimson-gold silk tassel
    parts.append(
        f'<circle cx="0" cy="48" r="11.5" fill="url(#{gid_g})" stroke="{INK}" stroke-width="3.4"/>'
        f'<circle cx="0" cy="48" r="5.2" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="-1.6" cy="46.4" r="1.6" fill="#f7edd8"/>'
        f'<g transform="translate(0 59) rotate({sway:.1f})">'
        f'<rect x="-6" y="0" width="12" height="9" rx="3" fill="url(#{gid_g})" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-8 9 L-12 36 Q0 42 12 36 L8 9 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<path d="M-4 11 L-5 35 M0 11 L0 37 M4 11 L5 35" stroke="{GOLD}" stroke-width="1.6" opacity="0.88"/>'
        f'</g>'
    )
    parts.append("</g>")
    return "".join(parts)


def _draw_kamandalu(cx=0.0, cy=0.0, scale=1.0, phase=0.5):
    """Museum-grade Kamandalu (sacred ascetic brass-and-gold water pot) with lotus-petal belly
    engraving, curved pouring spout, arched braided-gold handle with lotus finial, and sacred water glow."""
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(scale, 1.0))
    p = _clamp01(phase)
    gid_k = _uid("kmd")
    gid_w = _uid("kmw")
    glow_op = 0.55 + 0.30 * math.sin(p * 2.0 * math.pi)
    parts = [
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.4f})" pointer-events="none">',
        f'<defs>'
        f'<linearGradient id="{gid_k}" x1="0" y1="0" x2="1" y2="0.2">'
        f'<stop offset="0%" stop-color="#8a5614"/>'
        f'<stop offset="32%" stop-color="#e8b848"/>'
        f'<stop offset="56%" stop-color="#f6e6be"/>'
        f'<stop offset="82%" stop-color="#c48624"/>'
        f'<stop offset="100%" stop-color="#6e420e"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_w}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{glow_op:.2f}"/>'
        f'<stop offset="60%" stop-color="#98b8b4" stop-opacity="{glow_op * 0.55:.2f}"/>'
        f'<stop offset="100%" stop-color="#6a8c90" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>',
        # Subtle luminous Ganga-water mist at the spout & mouth
        f'<circle cx="48" cy="-36" r="22" fill="url(#{gid_w})"/>',
        # Arched braided temple-gold carrying handle
        f'<path d="M-38 -10 C-44 -76 44 -76 38 -10" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>',
        f'<path d="M-38 -10 C-44 -76 44 -76 38 -10" fill="none" stroke="{GOLD}" stroke-width="6.4" stroke-linecap="round"/>',
        f'<path d="M-38 -10 C-44 -76 44 -76 38 -10" fill="none" stroke="#f7edd8" stroke-width="2.2" stroke-dasharray="5 5" stroke-linecap="round"/>',
        f'<circle cx="0" cy="-60" r="7.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>',
        f'<circle cx="0" cy="-60" r="3.2" fill="{CRIMSON}"/>',
        # Curved pouring spout on right
        f'<path d="M28 4 Q48 -2 54 -34 L44 -36 Q38 -12 22 -8 Z" fill="url(#{gid_k})" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>',
        # Flared golden pedestal foot
        f'<path d="M-24 44 L24 44 L30 56 Q0 62 -30 56 Z" fill="url(#{gid_k})" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>',
        # Bulbous chased-gold Kamandalu pot belly
        f'<ellipse cx="0" cy="14" rx="42" ry="34" fill="url(#{gid_k})" stroke="{INK}" stroke-width="4.8"/>',
        # Carved lotus-petal collar engraving around belly
        f'<path d="M-38 8 Q-24 22 -12 8 Q0 24 12 8 Q24 22 38 8" fill="none" stroke="{GOLD_D}" stroke-width="2.8" stroke-linecap="round"/>',
        f'<path d="M-40 16 Q0 28 40 16" fill="none" stroke="{CRIMSON}" stroke-width="3.0" opacity="0.82"/>',
        # Specular brass-gold sheen
        f'<path d="M-24 -6 Q-14 -16 4 -14" fill="none" stroke="#f7edd8" stroke-width="4.4" stroke-linecap="round" opacity="0.86"/>',
        # Narrow neck & flared temple-gold pouring mouth-rim
        f'<path d="M-16 -16 L-12 -38 L12 -38 L16 -16 Z" fill="url(#{gid_k})" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>',
        f'<ellipse cx="0" cy="-38" rx="18" ry="6.2" fill="{GOLD_L}" stroke="{INK}" stroke-width="3.6"/>',
        f'<ellipse cx="0" cy="-38" rx="11" ry="3.2" fill="#7a9c9e" stroke="{INK}" stroke-width="1.6"/>',
    ]
    parts.append("</g>")
    return "".join(parts)


def _draw_agni_torch(cx=0.0, cy=0.0, scale=1.0, phase=0.5):
    """Museum-grade ceremonial Agni Torch with carved temple-bronze & chased-gold lotus brazier,
    inlaid ruby/amber bands, wrapped crimson grip, and multi-layered dancing saffron-ivory flames."""
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(scale, 1.0))
    p = _clamp01(phase)
    sway = 8.0 * math.sin(p * 4.0 * math.pi)
    gid_f = _uid("agfl")
    gid_b = _uid("agbr")
    gid_g = _uid("aggl")
    parts = [
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.4f})" pointer-events="none">',
        f'<defs>'
        f'<radialGradient id="{gid_g}" cx="50%" cy="45%" r="55%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.72"/>'
        f'<stop offset="48%" stop-color="#ea9a32" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="#c8322c" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_f}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#c8322c"/>'
        f'<stop offset="42%" stop-color="#e58628"/>'
        f'<stop offset="78%" stop-color="#f2cf70"/>'
        f'<stop offset="100%" stop-color="#f7edd8"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_b}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#7c4e0c"/>'
        f'<stop offset="38%" stop-color="{GOLD}"/>'
        f'<stop offset="68%" stop-color="#f6e6be"/>'
        f'<stop offset="100%" stop-color="#6b3e0a"/>'
        f'</linearGradient>'
        f'</defs>',
        # Warm firelight halo
        f'<circle cx="{sway * 0.4:.1f}" cy="-54" r="68" fill="url(#{gid_g})"/>',
        # Multi-layered dancing Agni flames
        f'<path d="M-24 -18 Q-42 -58 -14 -88 Q-4 -64 {sway:.1f} -118 Q20 -78 32 -92 Q44 -56 24 -18 Z" '
        f'fill="url(#{gid_f})" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>',
        f'<path d="M-14 -18 Q-24 -52 -4 -76 Q{sway * 0.6:.1f} -96 14 -68 Q24 -46 14 -18 Z" '
        f'fill="#f2cf70" opacity="0.90" stroke="none"/>',
        f'<path d="M-7 -18 Q-10 -44 {sway * 0.35:.1f} -64 Q10 -44 7 -18 Z" '
        f'fill="#f7edd8" opacity="0.96" stroke="none"/>',
        # Rising ember motes
        _star4(-24 + sway * 0.4, -104, 7.5, color="#f7edd8", op=0.92),
        _star4(26 - sway * 0.3, -98, 6.2, color="#f2cf70", op=0.88),
        f'<circle cx="{sway * 0.8:.1f}" cy="-128" r="3.4" fill="#f5e6c4" opacity="0.88"/>',
        # Carved temple-gold lotus-cup brazier bowl
        f'<path d="M-32 -22 L32 -22 Q24 6 12 10 L-12 10 Q-24 6 -32 -22 Z" fill="url(#{gid_b})" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>',
        f'<path d="M-28 -18 Q-14 -6 0 -18 Q14 -6 28 -18" fill="none" stroke="{CRIMSON}" stroke-width="3.0"/>',
        f'<circle cx="0" cy="-6" r="4.8" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.8"/>',
        f'<circle cx="-1.5" cy="-7.5" r="1.5" fill="#f7edd8"/>',
        # Fluted bronze-gold shaft + wrapped crimson grip + pommel finial
        f'<rect x="-8.5" y="10" width="17" height="84" rx="5" fill="url(#{gid_b})" stroke="{INK}" stroke-width="4.2"/>',
        f'<rect x="-10" y="34" width="20" height="34" rx="4" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.2"/>',
        f'<path d="M-9 42 H9 M-9 51 H9 M-9 60 H9" stroke="{GOLD}" stroke-width="2.4"/>',
        f'<path d="M-12 92 Q0 112 12 92 Z" fill="url(#{gid_b})" stroke="{INK}" stroke-width="3.6"/>',
    ]
    parts.append("</g>")
    return "".join(parts)


SACRED_WEAPONS = {
    "nagapasha": "Nagapasha (Golden-Banded Emerald Serpent Noose)",
    "varuna_pasha": "Varuna Pasha (Braided Temple-Gold Celestial Noose)",
    "shankha": "Shankha Conch (Panchajanya Spiral-Ribbed Gold-Rim Conch)",
    "damaru": "Damaru (Shiva Hourglass Drum with Braided Cords)",
    "padma": "Padma Lotus (Layered Jewel-Studded Sacred Lotus)",
    "akshamala": "Akshamala (Ribbed Rudraksha & Temple-Gold Prayer Mala)",
    "kamandalu": "Kamandalu (Chased Temple-Gold Ascetic Water Pot)",
    "agni_torch": "Agni Torch (Carved Lotus-Brazier Ceremonial Flame Torch)",
}


def render_sacred_weapon(name, cx=0.0, cy=0.0, angle_deg=0.0, scale=1.0, facing=1, phase=0.5):
    """Render any of the 8 museum-grade Sacred Weapons & Attributes standalone at `(cx, cy)`.
    Supported names: 'nagapasha', 'varuna_pasha' ('pasha'), 'shankha' ('shankha_conch'),
    'damaru', 'padma' ('padma_lotus'), 'akshamala', 'kamandalu', 'agni_torch' ('agni')."""
    key = str(name or "shankha").strip().lower().replace("-", "_").replace(" ", "_")
    alias = {
        "pasha": "varuna_pasha",
        "shankha_conch": "shankha",
        "padma_lotus": "padma",
        "agni": "agni_torch",
    }
    key = alias.get(key, key)
    cx, cy = _safe_float(cx), _safe_float(cy)
    ang = _safe_float(angle_deg)
    sc = max(0.05, _safe_float(scale, 1.0))
    fd = 1 if facing >= 0 else -1
    p = _clamp01(phase)

    if key == "shankha":
        return _draw_panchajanya_conch(cx - fd * 60.0 * sc, cy, ang, fd, scale=sc, vib=0.0)
    if key == "padma":
        return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.2f})">{_draw_padma_lotus(0, 0, scale=sc, phase=p)}</g>'
    if key == "akshamala":
        return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.2f})">{_draw_akshamala(0, 0, scale=sc, phase=p)}</g>'
    if key == "kamandalu":
        return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.2f})">{_draw_kamandalu(0, 0, scale=sc, phase=p)}</g>'
    if key == "agni_torch":
        return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.2f})">{_draw_agni_torch(0, 0, scale=sc, phase=p)}</g>'
    if key == "damaru":
        fx_d = dict(kind="damaru", view="front", u=p, cycles=3.0, drum_rot_deg=ang, flick_wave=0.65,
                    bead_wave=0.55, top_strike=0.45, bot_strike=0.1, strike_energy=0.45, beat_phase=p)
        b_s, f_s = _render_damaru_fx((cx, cy), fd, fx_d, sc, view="front")
        return b_s + f_s
    if key == "varuna_pasha":
        pts = [(cx + 68.0 * sc * math.cos(i * 2.0 * math.pi / 24.0),
                cy + 42.0 * sc * math.sin(i * 2.0 * math.pi / 24.0)) for i in range(25)]
        rope = _braided_gold_rope(_smooth_polyline(pts) + " Z", w=11.0 * sc, op=1.0, glow=True)
        kx, ky = pts[0]
        clasp = (
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{10.0 * sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.8 * sc:.1f}"/>'
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="{4.5 * sc:.1f}" fill="{CRIMSON}"/>'
            + _star4(kx, ky, 18.0 * sc, color="#f7edd8", op=0.92)
        )
        return rope + clasp
    if key == "nagapasha":
        pts = [
            (cx + fd * math.cos(-0.6 + (i / 24.0) * 2.3 * math.pi) * (24.0 + 62.0 * (i / 24.0)) * sc,
             cy + math.sin(-0.6 + (i / 24.0) * 2.3 * math.pi) * (18.0 + 44.0 * (i / 24.0)) * sc)
            for i in range(25)
        ]
        if _nagafx is not None:
            coil = _nagafx.braided_nagapasha_coil_svg(_smooth_polyline(pts), width=15.0 * sc, opacity=1.0, glow=True, pts=pts, belly_plates=True)
            head = _nagafx.cobra_head_svg(pts[-1][0], pts[-1][1], angle_deg=-10.0 * fd, scale=0.85 * sc, facing=fd, uid=_uid("sng"))
            return coil + _nagapasha_golden_scale_bands_svg(pts, width=15.0 * sc, opacity=0.96) + head
        return _braided_gold_rope(_smooth_polyline(pts), w=12.0 * sc, op=1.0, glow=True) + _nagapasha_golden_scale_bands_svg(pts, width=12.0 * sc)
    raise ValueError(f"Unknown sacred weapon '{name}'. Valid: {sorted(SACRED_WEAPONS.keys())}")


USAGE_NOTES = """weapon_sacred.py (v69.0.0 Museum-Grade Sacred Weapons & Attributes):
- 100% backward compatible with `MOVES`, `sacred_frame(...)`, `sacred_backdrop(...)`, `MOVE_PRESETS`, and `MOVE_PALETTES` across `side`, `front`, and `three_quarter` views.
- 8 Museum-Grade Sacred Weapons & Attributes (`SACRED_WEAPONS` + `render_sacred_weapon(...)`):
    1. `nagapasha` — golden-banded emerald serpent scales, belly plates, and flared cobra hood.
    2. `varuna_pasha` — 3-strand braided temple-gold noose, lotus slip-clasp, and crimson-gold silk tassels.
    3. `shankha` — Panchajanya conch with fine parallel spiral ribbing, chased temple-gold mouth-rims (mouthpiece + aperture lip), ruby collar, and bell tassel.
    4. `damaru` — carved rosewood hourglass drum with chased gold collars, braided tension lacing cords, jeweled waist wrap, braided striker cords, and resonance rosette drumheads.
    5. `padma` — 3-tier layered jewel-studded lotus petals, gold-edged tips, golden seed-pod crown, and coiled jade stem.
    6. `akshamala` — ribbed warm-mahogany Rudraksha prayer beads, temple-gold spacer caps, ruby Sumeru bead, and silk tassel.
    7. `kamandalu` — chased temple-gold ascetic water pot with lotus-petal belly engraving, curved spout, and arched braided handle.
    8. `agni_torch` — carved lotus-brazier bronze-gold ceremonial torch with multi-layered warm saffron-ivory dancing flames.
- Warm grainy Shin-chan crayon palette compliant (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan), NaN/Inf safe, and unique SVG IDs.
"""


__all__ = [
    "SUPPORTED_VIEWS",
    "MOVES",
    "MOVE_PRESETS",
    "MOVE_PALETTES",
    "pasha_lasso_whirl",
    "shankha_blow_call",
    "damaru_cosmic_beat",
    "ankusha_command",
    "sacred_backdrop",
    "sacred_frame",
    "SACRED_WEAPONS",
    "render_sacred_weapon",
    "USAGE_NOTES",
]
