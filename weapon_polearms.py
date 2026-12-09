"""weapon_polearms.py — Divine Polearm, Trishula, Vel/Shakti Spear & Bhala Choreography
for Indian Mythology 2D/2.5D Animation (Front, Three-Quarter & Side Views).

Built on top of kit_v9.0.0_realistic_side_anatomy (`crayon_human`, `anim`, `combat_motion`,
`myth_regalia`, and `shots`).

6 Distinct Polearm & Spear Techniques — ALL supporting `view="front"`, `view="three_quarter"`,
AND `view="side"` (default `"side"` for 100% backward compatibility):
  1. trishula_spin_flourish(phase)  : Shiva/Durga continuous 360° two-handed staff twirl with
                                      circular golden-blue motion-blur disc, flowing damaru
                                      ribbons, and dramatic planted hero stop.
  2. trishula_earth_plant(phase)    : Raising the Trishula high overhead -> driving the shaft
                                      down into the earth with radial blue-gold lightning
                                      shockwaves, cracking stone, wide warrior stance & cloth.
  3. trishula_forward_thrust(phase) : Explosive two-handed Trishula forward thrust — in front
                                      view, dynamically foreshortened trident prongs expanding
                                      toward the viewer with concentric divine energy rings!
  4. vel_javelin_throw(phase)       : Kartikeya/Kaumari sacred Vel spear — classic javelin
                                      run-up lean, high sighting aim, explosive overhead forward
                                      release (foreshortened toward viewer in front view!).
  5. vel_spin_thrust(phase)         : Blazing spinning Vel spear windmill flourish -> snap
                                      foreshortened forward thrust with golden solar rings!
  6. bhala_sweep_thrust(phase)      : Low two-handed sweeping polearm arc (kicking up ground
                                      dust) -> snap forward mid-level thrust with pierced-air
                                      shockwave ring.

Public API:
  - MOVES: dict mapping move names to state generator functions
  - polearm_frame(move, phase, figure_kwargs=None, w=1280, h=720, ..., view="side") -> SVG str
"""

import itertools
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

try:
    import anim
    import combat_motion as cm
    import crayon_human as ch
    from crayon_human import Arm, Figure, scene
    import shots
except ImportError:
    _KIT_FALLBACK = os.path.abspath(
        os.path.join(_HERE, "..", "..", "kit_v9.0.0_realistic_side_anatomy")
    )
    if os.path.isdir(_KIT_FALLBACK) and _KIT_FALLBACK not in sys.path:
        sys.path.insert(0, _KIT_FALLBACK)
    import anim
    import combat_motion as cm
    import crayon_human as ch
    from crayon_human import Arm, Figure, scene
    import shots

try:
    import myth_regalia as rg  # noqa: F401
except Exception:
    rg = None

_UID = itertools.count(1)

INK = "#1f1840"
GOLD = "#e0b44a"
GOLD_L = "#f2dfc0"
GOLD_D = "#9c6b1c"
RED = "#c84b31"
CRIMSON = "#b52626"
STEEL = "#dcd5c8"
STEEL_D = "#7a88a8"
DIVINE_BLUE = "#6b939c"
DIVINE_BLUE_L = "#e0e4d6"
SOLAR_GOLD = "#efc45e"
SOLAR_ORANGE = "#de8434"

DESIGN_HEAD_X = cm.DESIGN_HEAD_X
DESIGN_HEAD_Y = cm.DESIGN_HEAD_Y
DESIGN_SHOULDER_Y = 982.0        # v9 realistic side-anatomy shoulder Y (matches _arms_side)
DESIGN_FRONT_SHOULDER_Y = 985.0  # front / 3-quarter shoulder Y (matches Arm.joints)
DESIGN_GROUND_Y = cm.DESIGN_GROUND_Y
LEG_L1 = cm.LEG_L1
LEG_L2 = cm.LEG_L2
ARM_UL = cm.ARM_UL
ARM_FL = cm.ARM_FL
FIST_GRIP_OFFSET = 16.0          # fist palm-center offset past wrist along forearm vector

# Heroic polearm dimensions in Figure design units (tall, stately mythological proportions)
TRISHULA_TIP_LEN = 620.0   # center (0, 0) -> tip of central prong (-620)
TRISHULA_BUTT_LEN = 515.0  # center (0, 0) -> butt spike (+515)  [total ~1135u, taller than warrior!]
VEL_TIP_LEN = 490.0        # grip (0, 0) -> Vel leaf tip (-490)
VEL_BUTT_LEN = 345.0       # grip (0, 0) -> butt finial (+345)   [total ~835u]
BHALA_TIP_LEN = 545.0      # center (0, 0) -> Bhala blade tip (-545)
BHALA_BUTT_LEN = 430.0     # center (0, 0) -> butt spike (+430)  [total ~975u]


def _uid(prefix="plm"):
    return f"{prefix}_{next(_UID)}"


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def _clamp01(u):
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else float(u))


def _lerp(a, b, u):
    return a + (b - a) * u


def _ease(u, name="inout"):
    u = _clamp01(u)
    fn = anim.EASE.get(name)
    if fn is not None:
        return fn(u)
    return u * u * (3.0 - 2.0 * u)


def _kf_dict(keys, t):
    return cm._kf_dict(keys, t)


def _norm_view(view):
    """Normalize view selector to one of: 'side', 'front', 'three_quarter'."""
    if view is None:
        return "front"
    v = str(view).strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("front", "frontal", "f"):
        return "front"
    if v in ("three_quarter", "3/4", "3_4", "tq", "threequarter"):
        return "three_quarter"
    return "side"


# --------------------------------------------------------------------------- EXACT 2-BONE ARM IK (v9 SIDE + FRONT + 3/4)
def side_arm_joints_v9(which, facing, u_deg, f_deg, ul=ARM_UL, fl=ARM_FL, dy=0.0, db=0.0):
    """Exact v9 side-view shoulder/elbow/wrist/fist-center coordinates matching Figure._arms_side."""
    fd = 1 if facing >= 0 else -1
    is_far = (which == "far")
    sx = DESIGN_HEAD_X + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
    sy = DESIGN_SHOULDER_Y + float(dy)
    ur = math.radians(float(u_deg))
    fr = math.radians(float(f_deg))
    ex = sx + fd * ul * math.sin(ur)
    ey = sy + ul * math.cos(ur)
    wx = ex + fd * fl * math.sin(fr)
    wy = ey + fl * math.cos(fr)
    # Fist center sits slightly past wrist W along forearm direction
    fx = wx + fd * FIST_GRIP_OFFSET * math.sin(fr)
    fy = wy + FIST_GRIP_OFFSET * math.cos(fr)
    return (sx, sy), (ex, ey), (wx, wy), (fx, fy)


def side_arm_ik(which, facing, target_x, target_y, ul=ARM_UL, fl=ARM_FL, dy=0.0, db=0.0, grip_offset=FIST_GRIP_OFFSET):
    """Exact 2-bone IK for v9 crayon_human side-view arms (matches _arms_side S-curve shoulder & fist grip).

    Solves so the fist grip center (`W + grip_offset * u_fore`) lands cleanly on `(target_x, target_y)`
    in Figure design space, returning `(u_ang, f_ang)` in facing-relative degrees with natural forward
    elbow bend (`f_ang >= u_ang + 6.5`).
    """
    fd = 1 if facing >= 0 else -1
    is_far = (which == "far")
    sx = DESIGN_HEAD_X + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
    sy = DESIGN_SHOULDER_Y + float(dy)

    eff_fl = float(fl) + float(grip_offset)
    vx = fd * (float(target_x) - sx)
    vy = float(target_y) - sy
    d = math.hypot(vx, vy)
    min_d = abs(ul - eff_fl) + 20.0
    max_d = ul + eff_fl - 6.0
    if d < 1e-4:
        vx, vy, d = 0.0, min_d, min_d
    elif d > max_d:
        sc = max_d / d
        vx, vy, d = vx * sc, vy * sc, max_d
    elif d < min_d:
        sc = min_d / d
        vx, vy, d = vx * sc, vy * sc, min_d

    phi = math.atan2(vx, vy)
    cos_a = _clamp((ul * ul + d * d - eff_fl * eff_fl) / (2.0 * ul * d), -1.0, 1.0)
    alpha = math.acos(cos_a)

    u_rad = phi - alpha
    ex_n = ul * math.sin(u_rad)
    ey_n = ul * math.cos(u_rad)
    f_rad = math.atan2(vx - ex_n, vy - ey_n)

    u_deg = math.degrees(u_rad)
    f_deg = math.degrees(f_rad)
    while f_deg < u_deg + 6.5:
        f_deg += 360.0
    while f_deg - u_deg > 175.0:
        f_deg -= 360.0
    if f_deg < u_deg + 6.5:
        f_deg = u_deg + 6.5
    return round(u_deg, 2), round(f_deg, 2)


def front_arm_joints(side, u_deg, f_deg, sw=152.0, ul=ARM_UL, fl=ARM_FL, dy=0.0):
    """Exact front / 3-quarter shoulder, elbow, wrist, and fist-center coordinates matching Arm.joints."""
    sd = -1 if side == "L" else 1
    sx = DESIGN_HEAD_X + sd * float(sw)
    sy = DESIGN_FRONT_SHOULDER_Y + float(dy)
    ur = math.radians(float(u_deg))
    fr = math.radians(float(f_deg))
    ex = sx + sd * ul * math.sin(ur)
    ey = sy + ul * math.cos(ur)
    wx = ex + sd * fl * math.sin(fr)
    wy = ey + fl * math.cos(fr)
    fx = wx + sd * FIST_GRIP_OFFSET * math.sin(fr)
    fy = wy + FIST_GRIP_OFFSET * math.cos(fr)
    return (sx, sy), (ex, ey), (wx, wy), (fx, fy)


def front_arm_ik(side, target_x, target_y, sw=152.0, ul=ARM_UL, fl=ARM_FL, dy=0.0,
                 elbow_out=True, grip_offset=FIST_GRIP_OFFSET):
    """Exact 2-bone analytical IK for front-view & 3/4-view Arm.joints.

    `side`: "L" (viewer's left, sd=-1) or "R" (viewer's right, sd=+1).
    Returns `(upper_deg, fore_deg)` ready for `Arm(side, upper_deg, fore_deg, ...)`.
    """
    sd = -1 if side == "L" else 1
    sx = DESIGN_HEAD_X + sd * float(sw)
    sy = DESIGN_FRONT_SHOULDER_Y + float(dy)

    eff_fl = float(fl) + float(grip_offset)
    vx = sd * (float(target_x) - sx)
    vy = float(target_y) - sy
    d = math.hypot(vx, vy)
    min_d = abs(ul - eff_fl) + 22.0
    max_d = ul + eff_fl - 6.0
    if d < 1e-4:
        vx, vy, d = 0.0, min_d, min_d
    elif d > max_d:
        sc = max_d / d
        vx, vy, d = vx * sc, vy * sc, max_d
    elif d < min_d:
        sc = min_d / d
        vx, vy, d = vx * sc, vy * sc, min_d

    phi = math.atan2(vx, vy)
    cos_a = _clamp((ul * ul + d * d - eff_fl * eff_fl) / (2.0 * ul * d), -1.0, 1.0)
    alpha = math.acos(cos_a)

    u_rad = (phi + alpha) if elbow_out else (phi - alpha)
    ex_n = ul * math.sin(u_rad)
    ey_n = ul * math.cos(u_rad)
    f_rad = math.atan2(vx - ex_n, vy - ey_n)
    return round(math.degrees(u_rad), 2), round(math.degrees(f_rad), 2)


def build_front_legs(l_thigh=22.0, l_shin=4.0, r_thigh=22.0, r_shin=4.0, l_lift=0.0, r_lift=0.0):
    """Front-view warrior stance legs dict + exact hip height for ground locking."""
    legs = {
        "L": {"thigh": round(float(l_thigh), 2), "shin": round(float(l_shin), 2), "lift": round(float(l_lift), 3)},
        "R": {"thigh": round(float(r_thigh), 2), "shin": round(float(r_shin), 2), "lift": round(float(r_lift), 3)},
    }
    lh = LEG_L1 * math.cos(math.radians(l_thigh)) + LEG_L2 * math.cos(math.radians(l_shin))
    rh = LEG_L1 * math.cos(math.radians(r_thigh)) + LEG_L2 * math.cos(math.radians(r_shin))
    hip_h = max(lh, rh)
    return legs, round(hip_h, 2)


def _shaft_point(cx, cy, facing, angle_deg, s_along):
    """Point along a polearm shaft centered at `(cx, cy)` in design space.

    `angle_deg` is facing-relative clockwise from straight UP (-y):
      0   -> prongs/tip pointing straight UP (-y)
      +90 -> pointing straight FORWARD (+fd, 0)
      +180 -> pointing straight DOWN (+y)
    `s_along` is signed distance along shaft from center (+ = toward tip/prongs, - = toward butt).
    """
    fd = 1 if facing >= 0 else -1
    rad = math.radians(float(angle_deg))
    ux = fd * math.sin(rad)
    uy = -math.cos(rad)
    return (cx + ux * s_along, cy + uy * s_along)


def _tapered_arc_path(pts, max_half_w=22.0, tail_pow=1.25):
    """Smooth tapered anime crescent/ribbon polygon from an ordered list of screen points."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts, right_pts = [], []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        prof = (u ** tail_pow) * (1.0 - 0.62 * max(0.0, (u - 0.76) / 0.24) ** 1.35)
        hw = max_half_w * prof
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))

    def _sm(pl):
        s = ""
        for i in range(1, len(pl) - 1):
            mx = 0.5 * (pl[i][0] + pl[i + 1][0])
            my = 0.5 * (pl[i][1] + pl[i + 1][1])
            s += f" Q{pl[i][0]:.1f} {pl[i][1]:.1f} {mx:.1f} {my:.1f}"
        return s

    rp = right_pts[::-1]
    return (
        f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        + _sm(left_pts)
        + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
        + _sm(rp)
        + f" L{pts[0][0]:.1f} {pts[0][1]:.1f} Z"
    )


# --------------------------------------------------------------------------- DYNAMIC 2.5D POLEARM RENDERERS
# Museum-Grade v69.0.0 Warm-Crayon Palette Constants (0 pure black, 0 pure white, 0 neon, 0 cold cyan)
GOLD_DEEP = "#6e4814"
STEEL_L = "#f2ead8"
STEEL_M = "#b8b4bc"
STEEL_DEEP = "#4b546c"
IVORY = "#f7edd8"
RUBY = "#b82c2c"
RUBY_L = "#e26856"
RUBY_D = "#6d181c"
EMERALD = "#2f8f6a"
EMERALD_L = "#68b694"
EMERALD_D = "#1d5b44"
WOOD_DARK = "#4a2a16"
WOOD_HI = "#cc9054"


def _safe_num(v, default=0.0):
    """Finite float guard ensuring NaN/Inf never leak into SVG geometry."""
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _braided_silk_wrap_svg(y0, y1, half_w, silk_col=CRIMSON, silk_dark="#7a1b20", gold_col=GOLD, step=18.0):
    """Diamond-braided crimson-and-gold silk shaft wrap with warm-ivory edge sheen."""
    parts = ['<g class="polearm-silk-wrap">']
    h = max(8.0, y1 - y0)
    hw = float(half_w)
    # Base crimson silk sleeve
    parts.append(
        f'<rect x="{-hw:.1f}" y="{y0:.1f}" width="{2.0 * hw:.1f}" height="{h:.1f}" rx="{hw * 0.35:.1f}" '
        f'fill="{silk_col}" stroke="{INK}" stroke-width="5.2"/>'
        # Right-hand cylindrical shadow
        f'<rect x="{hw * 0.15:.1f}" y="{y0 + 2:.1f}" width="{hw * 0.78:.1f}" height="{max(2.0, h - 4):.1f}" '
        f'fill="{silk_dark}" opacity="0.46" stroke="none"/>'
    )
    # Overlapping criss-cross braided crimson folds + gold zari cords
    y = y0 + 5.0
    while y < y1 - 6.0:
        yn = min(y1 - 3.0, y + step)
        parts.append(
            f'<path d="M{-hw + 1.5:.1f} {y:.1f} L{hw - 1.5:.1f} {yn:.1f}" '
            f'stroke="{INK}" stroke-width="4.4" stroke-linecap="round" opacity="0.72"/>'
            f'<path d="M{hw - 1.5:.1f} {y:.1f} L{-hw + 1.5:.1f} {yn:.1f}" '
            f'stroke="{gold_col}" stroke-width="3.2" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M{-hw + 2.5:.1f} {y + 1.5:.1f} L{hw - 2.5:.1f} {yn - 1.0:.1f}" '
            f'stroke="{GOLD_L}" stroke-width="1.6" stroke-linecap="round" opacity="0.80"/>'
        )
        y += step
    # Warm-ivory left edge specular glint
    parts.append(
        f'<line x1="{-hw * 0.56:.1f}" y1="{y0 + 5:.1f}" x2="{-hw * 0.56:.1f}" y2="{y1 - 5:.1f}" '
        f'stroke="{IVORY}" stroke-width="2.4" opacity="0.48" stroke-linecap="round"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _chased_ferrule_svg(y_mid, half_w, height=18.0, jewel=False, jewel_col=EMERALD):
    """Engraved chased-gold shaft ferrule with recessed bevel groove and optional cabochon stud."""
    hw = float(half_w)
    hh = float(height) * 0.5
    parts = [
        f'<rect x="{-hw:.1f}" y="{y_mid - hh:.1f}" width="{2.0 * hw:.1f}" height="{height:.1f}" '
        f'rx="4.8" fill="{GOLD}" stroke="{INK}" stroke-width="4.8"/>',
        f'<rect x="{hw * 0.15:.1f}" y="{y_mid - hh + 2:.1f}" width="{hw * 0.78:.1f}" height="{max(2.0, height - 4):.1f}" '
        f'rx="2.5" fill="{GOLD_D}" opacity="0.42" stroke="none"/>',
        f'<line x1="{-hw + 4.5:.1f}" y1="{y_mid - hh * 0.36:.1f}" x2="{hw - 4.5:.1f}" y2="{y_mid - hh * 0.36:.1f}" '
        f'stroke="{GOLD_L}" stroke-width="2.6" stroke-linecap="round" opacity="0.90"/>',
        f'<line x1="{-hw + 4.5:.1f}" y1="{y_mid + hh * 0.36:.1f}" x2="{hw - 4.5:.1f}" y2="{y_mid + hh * 0.36:.1f}" '
        f'stroke="{GOLD_DEEP}" stroke-width="2.0" stroke-linecap="round" opacity="0.65"/>',
    ]
    if jewel:
        r_j = max(3.2, min(5.4, hh * 0.54))
        parts.append(
            f'<circle cx="0" cy="{y_mid:.1f}" r="{r_j:.1f}" fill="{jewel_col}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{-r_j * 0.32:.1f}" cy="{y_mid - r_j * 0.32:.1f}" r="{r_j * 0.32:.1f}" fill="{IVORY}" opacity="0.92"/>'
        )
    return "".join(parts)


def _lotus_collar_svg(cx, cy, w_top, w_bot, h, central_col=RUBY, side_col=EMERALD):
    """Museum-grade lotus-carved golden neck/collar with layered petals, filigree beads, ruby & emerald jewels."""
    gid = _uid("lcol")
    ht = h * 0.5
    parts = [
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{GOLD_L}"/>'
        f'<stop offset="38%" stop-color="{GOLD}"/>'
        f'<stop offset="82%" stop-color="{GOLD_D}"/>'
        f'<stop offset="100%" stop-color="{GOLD_DEEP}"/>'
        f'</linearGradient></defs>'
        f'<g transform="translate({cx:.1f} {cy:.1f})">',
        # Sculpted main tapered gold collar body
        f'<path d="M{-w_top:.1f} {-ht:.1f} Q0 {-ht - 7.5:.1f} {w_top:.1f} {-ht:.1f} '
        f'L{w_bot:.1f} {ht:.1f} Q0 {ht + 6.5:.1f} {-w_bot:.1f} {ht:.1f} Z" '
        f'fill="url(#{gid})" stroke="{INK}" stroke-width="6.4" stroke-linejoin="round"/>',
    ]
    # Upward-fanning carved lotus petals crowning the collar
    for px_f, ph_f in ((-0.68, 0.72), (-0.34, 0.92), (0.0, 1.04), (0.34, 0.92), (0.68, 0.72)):
        px = px_f * w_top * 0.88
        pw = w_top * 0.24
        ph = h * 0.44 * ph_f
        parts.append(
            f'<path d="M{px - pw:.1f} {-ht + 4:.1f} Q{px:.1f} {-ht - ph:.1f} {px + pw:.1f} {-ht + 4:.1f} Z" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{px - pw * 0.35:.1f} {-ht + 1:.1f} Q{px:.1f} {-ht - ph * 0.65:.1f} {px + pw * 0.15:.1f} {-ht + 1:.1f}" '
            f'fill="none" stroke="{GOLD_L}" stroke-width="2.0" opacity="0.88"/>'
        )
    # Downward lotus-petal skirt hugging the shaft
    for px_f in (-0.52, 0.0, 0.52):
        px = px_f * w_bot * 0.82
        pw = w_bot * 0.28
        parts.append(
            f'<path d="M{px - pw:.1f} {ht - 2:.1f} Q{px:.1f} {ht + h * 0.38:.1f} {px + pw:.1f} {ht - 2:.1f} Z" '
            f'fill="{GOLD_D}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
        )
    # Engraved filigree rim lines & golden bead row
    parts.append(
        f'<path d="M{-w_top * 0.86:.1f} {-ht + 4.5:.1f} Q0 {-ht - 1.5:.1f} {w_top * 0.86:.1f} {-ht + 4.5:.1f}" '
        f'fill="none" stroke="{IVORY}" stroke-width="2.6" opacity="0.86" stroke-linecap="round"/>'
        f'<path d="M{-w_bot * 0.84:.1f} {ht - 4.0:.1f} Q0 {ht + 2.0:.1f} {w_bot * 0.84:.1f} {ht - 4.0:.1f}" '
        f'fill="none" stroke="{GOLD_L}" stroke-width="2.4" opacity="0.84" stroke-linecap="round"/>'
    )
    # Central faceted ruby cabochon + twin flanking emerald jewels
    r_c = max(6.8, min(11.5, h * 0.29))
    r_s = r_c * 0.58
    sx_off = w_bot * 0.58
    for sg in (-1, 1):
        parts.append(
            f'<circle cx="{sg * sx_off:.1f}" cy="1.0" r="{r_s + 2.0:.1f}" fill="{GOLD_L}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{sg * sx_off:.1f}" cy="1.0" r="{r_s:.1f}" fill="{side_col}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{sg * sx_off - r_s * 0.3:.1f}" cy="{1.0 - r_s * 0.3:.1f}" r="{r_s * 0.32:.1f}" fill="{IVORY}" opacity="0.92"/>'
        )
    parts.append(
        f'<circle cx="0" cy="0" r="{r_c + 3.0:.1f}" fill="{GOLD_L}" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="0" r="{r_c:.1f}" fill="{central_col}" stroke="{INK}" stroke-width="3.2"/>'
        f'<ellipse cx="{-r_c * 0.28:.1f}" cy="{-r_c * 0.30:.1f}" rx="{r_c * 0.34:.1f}" ry="{r_c * 0.24:.1f}" '
        f'fill="{IVORY}" opacity="0.94"/>'
        f'<circle cx="{r_c * 0.25:.1f}" cy="{r_c * 0.28:.1f}" r="{r_c * 0.16:.1f}" fill="{RUBY_L}" opacity="0.72"/>'
        f'</g>'
    )
    return "".join(parts)


def _damaru_ribbons_svg(x0, y0, dir_x, dir_y, sc, flutter_phase=0.0, speed=0.0, spiral=0.0):
    """Lush twin flowing crimson-and-gold silk ribbons with zari borders & gold bell-tassels trailing from the Damaru."""
    x0, y0 = _safe_num(x0), _safe_num(y0)
    dir_x, dir_y = _safe_num(dir_x, 1.0), _safe_num(dir_y, 0.35)
    sc = max(0.05, _safe_num(sc, 1.0))
    flutter_phase = _safe_num(flutter_phase)
    speed = _safe_num(speed)
    spiral = _safe_num(spiral)
    parts = ['<g class="fx-damaru-ribbons" pointer-events="none">']
    ln_norm = math.hypot(dir_x, dir_y) or 1.0
    dx, dy = dir_x / ln_norm, dir_y / ln_norm
    perp_x, perp_y = -dy, dx
    for idx, (col, edge_col, ln_base, amp, ph_off) in enumerate((
        (CRIMSON, GOLD_L, 204.0, 26.0, 0.0),
        ("#df9a34", IVORY, 166.0, 20.0, 1.45),
    )):
        ln = (ln_base + 62.0 * min(1.0, abs(speed))) * sc
        pts = []
        for i in range(11):
            u = i / 10.0
            wave = math.sin(u * 5.8 - flutter_phase * 8.0 + ph_off) * (amp * (0.20 + 1.05 * u)) * sc
            curl = spiral * (u * u) * 58.0 * sc * (1.0 if idx == 0 else -0.55)
            px = x0 + dx * (ln * u) + perp_x * (wave + curl + (idx - 0.5) * 11.5 * sc * u)
            py = y0 + dy * (ln * u) + perp_y * (wave + curl + (idx - 0.5) * 11.5 * sc * u)
            pts.append((px, py))
        d = _tapered_arc_path(pts, max_half_w=(12.2 if idx == 0 else 9.0) * sc, tail_pow=0.36)
        parts.append(
            f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{max(1.5, 2.8 * sc):.1f}" '
            f'stroke-linejoin="round"/>'
        )
        spine = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"L{p[0]:.1f} {p[1]:.1f}" for p in pts[1:])
        parts.append(
            f'<path d="{spine}" fill="none" stroke="{edge_col}" stroke-width="{max(1.2, 2.5 * sc):.1f}" '
            f'stroke-linecap="round" opacity="0.92"/>'
        )
        # Sculpted golden bell-tassel + crimson silk tuft at ribbon tip
        tx, ty = pts[-1]
        parts.append(
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{5.4 * sc:.1f}" fill="{GOLD}" '
            f'stroke="{INK}" stroke-width="{max(1.2, 2.1 * sc):.1f}"/>'
            f'<circle cx="{tx - 1.4 * sc:.1f}" cy="{ty - 1.4 * sc:.1f}" r="{1.8 * sc:.1f}" fill="{IVORY}" opacity="0.92"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _hand_grip_cap_svg(hx, hy, shaft_deg, skin_col, sc, scale_mul=1.0):
    """Crisp finger-wrap knuckle cap drawn OVER the polearm shaft so the hand visibly grips it."""
    hx, hy = _safe_num(hx), _safe_num(hy)
    shaft_deg = _safe_num(shaft_deg)
    sc = max(0.05, _safe_num(sc, 1.0))
    scale_mul = max(0.1, _safe_num(scale_mul, 1.0))
    r_x = 14.5 * sc * scale_mul
    r_y = 10.8 * sc * scale_mul
    return (
        f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({shaft_deg:.1f})">'
        f'<ellipse cx="0" cy="0" rx="{r_x:.1f}" ry="{r_y:.1f}" fill="{skin_col}" '
        f'stroke="{INK}" stroke-width="{max(1.8, 3.2 * sc * scale_mul):.1f}"/>'
        f'<line x1="{-r_x * 0.45:.1f}" y1="{-r_y * 0.65:.1f}" x2="{-r_x * 0.45:.1f}" y2="{r_y * 0.65:.1f}" '
        f'stroke="{INK}" stroke-width="{max(1.0, 1.6 * sc * scale_mul):.1f}" opacity="0.55"/>'
        f'<line x1="{r_x * 0.14:.1f}" y1="{-r_y * 0.72:.1f}" x2="{r_x * 0.14:.1f}" y2="{r_y * 0.72:.1f}" '
        f'stroke="{INK}" stroke-width="{max(1.0, 1.6 * sc * scale_mul):.1f}" opacity="0.55"/>'
        f'<ellipse cx="{-r_x * 0.25:.1f}" cy="{-r_y * 0.28:.1f}" rx="{r_x * 0.36:.1f}" ry="{r_y * 0.22:.1f}" '
        f'fill="{IVORY}" opacity="0.28" stroke="none"/>'
        f'</g>'
    )


def _trishula_svg(cx, cy, screen_deg, sc, glow=0.0, ribbon_dir=(1.0, 0.35),
                  flutter_phase=0.0, ribbon_speed=0.0, ribbon_spiral=0.0,
                  tip_glint=0.0, prong_lightning=0.0):
    """Museum-grade 2.5D Divine Trishula with sculpted dual-tone metallic prong bevels,
    lotus-carved jeweled collar, braided crimson-gold silk shaft wraps, engraved gold filigree,
    tied sacred Damaru drum with striker beads, and warm-ivory edge specular glints.

    Local coords (before scale `sc` and rotation `screen_deg`):
      - Center (0, 0), Tip of central prong at (0, -620), Butt spike tip at (0, +515).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    glow = _clamp01(_safe_num(glow))
    tip_glint = _clamp01(_safe_num(tip_glint))
    prong_lightning = _clamp01(_safe_num(prong_lightning))
    gid = _uid("tri")
    parts = ['<g class="fx-trishula" pointer-events="none">']

    # Screen-space damaru attachment point (local 0, -338)
    rad = math.radians(screen_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dam_local_y = -338.0 * s
    dam_x = cx - dam_local_y * sa
    dam_y = cy + dam_local_y * ca
    parts.append(
        _damaru_ribbons_svg(
            dam_x, dam_y, ribbon_dir[0], ribbon_dir[1], s,
            flutter_phase=flutter_phase, speed=ribbon_speed, spiral=ribbon_spiral,
        )
    )

    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})">')
    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="32%" stop-color="{STEEL_L}"/>'
        f'<stop offset="56%" stop-color="{STEEL}"/>'
        f'<stop offset="86%" stop-color="{STEEL_D}"/>'
        f'<stop offset="100%" stop-color="{STEEL_DEEP}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_gd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{GOLD_L}"/>'
        f'<stop offset="45%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_wd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{WOOD_HI}"/>'
        f'<stop offset="42%" stop-color="#6b3e22"/>'
        f'<stop offset="100%" stop-color="{WOOD_DARK}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # Divine blue-gold aura behind trident prongs
    if glow > 0.04:
        parts.append(
            f'<defs><radialGradient id="{gid}_au" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.90 * glow:.3f}"/>'
            f'<stop offset="38%" stop-color="{DIVINE_BLUE}" stop-opacity="{0.56 * glow:.3f}"/>'
            f'<stop offset="72%" stop-color="{SOLAR_GOLD}" stop-opacity="{0.28 * glow:.3f}"/>'
            f'<stop offset="100%" stop-color="{DIVINE_BLUE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="0" cy="-495" rx="146" ry="170" fill="url(#{gid}_au)" stroke="none"/>'
        )

    # 1. Tall ceremonial hardwood shaft (y = -395 .. +462) + braided crimson-gold silk grip wraps + chased ferrules
    parts.append(
        f'<rect x="-12" y="-395" width="24" height="860" rx="8" fill="url(#{gid}_wd)" '
        f'stroke="{INK}" stroke-width="8.5"/>'
        f'<line x1="-5" y1="-382" x2="-5" y2="452" stroke="{WOOD_HI}" stroke-width="4.4" opacity="0.72"/>'
    )
    # Braided crimson-gold silk shaft wraps at upper and lower warrior grip zones
    parts.append(_braided_silk_wrap_svg(-255.0, -155.0, 14.0, silk_col=CRIMSON, gold_col=GOLD, step=18.0))
    parts.append(_braided_silk_wrap_svg(125.0, 235.0, 14.0, silk_col=CRIMSON, gold_col=GOLD, step=18.0))
    for idx_b, by in enumerate((-268, -145, -15, 114, 246, 395)):
        parts.append(_chased_ferrule_svg(by, 15.8, height=19.0, jewel=(idx_b in (0, 2, 5)),
                                         jewel_col=(RUBY if idx_b == 2 else EMERALD)))

    # 2. Gilded lotus-collar & fluted diamond butt-spike (y = +456 .. +520)
    parts.append(
        f'<path d="M-16 456 H16 L12 468 H-12 Z" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-13 466 H13 L0 522 Z" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M0 468 V516 L10 468 Z" fill="{GOLD_D}" opacity="0.45" stroke="none"/>'
        f'<line x1="-3.5" y1="472" x2="-1" y2="508" stroke="{IVORY}" stroke-width="3.0" opacity="0.90" stroke-linecap="round"/>'
    )

    # 3. Sculpted ornate golden crescent crossbar (-86..+86) with filigree ridge & lotus prong sockets
    parts.append(
        f'<path d="M-86 -480 C-94 -416 -52 -384 0 -384 C52 -384 94 -416 86 -480 '
        f'C76 -478 72 -466 68 -454 C62 -422 36 -406 0 -406 C-36 -406 -62 -422 -68 -454 '
        f'C-72 -466 -76 -478 -86 -480 Z" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="7.8" stroke-linejoin="round"/>'
        f'<path d="M-78 -470 C-82 -420 -46 -396 0 -395 C46 -396 82 -420 78 -470" '
        f'fill="none" stroke="{IVORY}" stroke-width="3.6" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M-66 -446 C-56 -414 -30 -400 0 -400 C30 -400 56 -414 66 -446" '
        f'fill="none" stroke="{GOLD_DEEP}" stroke-width="2.6" stroke-dasharray="7 6" stroke-linecap="round" opacity="0.72"/>'
    )
    # Lotus socket cups + emerald studs at outer crossbar elbows
    for sg in (-1, 1):
        px0 = sg * 82
        parts.append(
            f'<path d="M{px0 - 20} -468 Q{px0} -456 {px0 + 20} -468 L{px0 + 16} -482 Q{px0} -474 {px0 - 16} -482 Z" '
            f'fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<circle cx="{sg * 54}" cy="-412" r="5.6" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{sg * 54 - 1.5}" cy="-413.5" r="1.8" fill="{IVORY}" opacity="0.92"/>'
        )

    # 4. Sculpted dual-tone metallic side leaf prongs (left & right) with gold filigree & warm-ivory bevel glints
    for sg in (-1, 1):
        px0 = sg * 82
        tip_x = px0 + sg * 10
        parts.append(
            f'<path d="M{px0 - 19} -474 Q{px0 - 29} -526 {tip_x} -578 '
            f'Q{px0 + 29} -526 {px0 + 19} -474 Q{px0} -464 {px0 - 19} -474 Z" '
            f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            # Right-hand sculpted dark bevel facet
            f'<path d="M{px0} -472 L{tip_x} -572 Q{px0 + 22} -526 {px0 + 14} -474 Z" '
            f'fill="{STEEL_D}" opacity="0.44" stroke="none"/>'
            # Recessed central fuller + gold base filigree flame
            f'<path d="M{px0} -476 L{tip_x - sg * 2} -560" stroke="{STEEL_DEEP}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M{px0 - 8} -476 Q{px0} -506 {px0 + 8} -476" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<circle cx="{px0}" cy="-488" r="3.6" fill="{GOLD_L}" stroke="{INK}" stroke-width="1.6"/>'
            # Warm-ivory edge specular glint
            f'<path d="M{px0 - 11} -482 Q{px0 - 15} -522 {tip_x - sg * 2} -564" fill="none" '
            f'stroke="{IVORY}" stroke-width="4.4" opacity="0.94" stroke-linecap="round"/>'
        )

    # 5. Tall heroic central leaf prong (y = -402 .. -626) with dual-tone bevels, fuller & gold filigree
    parts.append(
        f'<path d="M-28 -404 Q-40 -516 0 -626 Q40 -516 28 -404 Q0 -392 -28 -404 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="8.6" stroke-linejoin="round"/>'
        # Crisp dual-tone metallic shadow half-facet
        f'<path d="M0 -404 V-618 Q31 -516 22 -406 Z" fill="{STEEL_D}" opacity="0.46" stroke="none"/>'
        # Recessed fluted central fuller channel
        f'<path d="M-5.5 -422 L0 -596 L5.5 -422 Z" fill="{STEEL_DEEP}" opacity="0.42" stroke="none"/>'
        f'<line x1="0" y1="-416" x2="0" y2="-604" stroke="{STEEL_DEEP}" stroke-width="4.6" stroke-linecap="round"/>'
        # Engraved gold damascene flame-lotus filigree at prong base
        f'<path d="M-16 -414 Q-10 -462 0 -494 Q10 -462 16 -414" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M-11 -422 Q-6 -454 0 -476 Q6 -454 11 -422" fill="none" stroke="{GOLD_L}" stroke-width="2.2" opacity="0.90"/>'
        f'<circle cx="0" cy="-444" r="4.6" fill="{GOLD_L}" stroke="{INK}" stroke-width="1.8"/>'
        # Warm-ivory razor cutting-edge specular glint
        f'<path d="M-18 -422 Q-25 -516 -3 -606" fill="none" stroke="{IVORY}" stroke-width="5.2" opacity="0.96" stroke-linecap="round"/>'
        f'<path d="M18 -430 Q24 -512 4 -596" fill="none" stroke="{GOLD_L}" stroke-width="2.4" opacity="0.58" stroke-linecap="round"/>'
    )

    # 6. Museum-grade lotus-carved gold throat collar with ruby centerpiece & flanking emerald jewels
    parts.append(_lotus_collar_svg(0.0, -392.0, 38.0, 29.0, 42.0, central_col=RUBY, side_col=EMERALD))

    # 7. Sacred tied Damaru hourglass drum lashed below collar (y = -334) with lacing, brass waist & striker beads
    parts.append(
        # Crimson-gold lashing cords tying damaru around the Trishula shaft
        f'<path d="M-14 -344 Q6 -352 24 -340 M-14 -332 Q6 -340 24 -328" fill="none" stroke="{CRIMSON}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M-14 -338 Q6 -346 24 -334" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<g transform="translate(30 -334) rotate(14)">'
        f'<path d="M-32 -30 Q-34 -11 -7 -3 L-7 3 Q-34 11 -32 30 H32 Q34 11 7 3 L7 -3 Q34 -11 32 -30 Z" '
        f'fill="#c8823c" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M4 -28 Q26 -10 7 -2 L7 2 Q26 10 4 28 H30 Q32 10 6 2.5 L6 -2.5 Q32 -10 30 -28 Z" '
        f'fill="#8c5022" opacity="0.44" stroke="none"/>'
        # Tension lacing cords across hourglass waist
        f'<path d="M-24 -25 L24 25 M24 -25 L-24 25 M-14 -26 L14 26 M14 -26 L-14 26" '
        f'stroke="{CRIMSON}" stroke-width="2.8" opacity="0.86"/>'
        # Stretched parchment drumheads with stitched leather rims
        f'<ellipse cx="0" cy="-30" rx="32" ry="8.2" fill="#f6ead0" stroke="{INK}" stroke-width="4.6"/>'
        f'<ellipse cx="0" cy="-30" rx="22" ry="4.4" fill="none" stroke="{GOLD_D}" stroke-width="1.8" opacity="0.72"/>'
        f'<ellipse cx="0" cy="30" rx="32" ry="8.2" fill="#f6ead0" stroke="{INK}" stroke-width="4.6"/>'
        f'<ellipse cx="0" cy="30" rx="22" ry="4.4" fill="none" stroke="{GOLD_D}" stroke-width="1.8" opacity="0.72"/>'
        # Chased-gold waist collar with ruby jewel + dangling beater striker cords & gold beads
        f'<rect x="-12" y="-10" width="24" height="20" rx="5.5" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="4.2"/>'
        f'<circle cx="0" cy="0" r="4.8" fill="{RUBY}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-1.4" cy="-1.4" r="1.6" fill="{IVORY}" opacity="0.92"/>'
        f'<path d="M-10 4 Q-24 20 -18 38 M10 4 Q24 18 22 36" fill="none" stroke="{GOLD}" stroke-width="3.0" stroke-linecap="round"/>'
        f'<circle cx="-18" cy="39" r="5.2" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="22" cy="37" r="5.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
        f'</g>'
    )

    # 8. Optional crackling blue-gold lightning climbing the prongs
    if prong_lightning > 0.05:
        op_l = min(1.0, prong_lightning)
        for d_arc, col_a in (
            ("M-82 -560 L-42 -518 L-54 -485 L-12 -450 L0 -616", DIVINE_BLUE),
            ("M82 -558 L46 -508 L60 -478 L16 -435 L0 -590", SOLAR_GOLD),
            ("M-32 -280 L28 -210 L-22 -140 L26 -60 L-18 40", DIVINE_BLUE_L),
        ):
            parts.append(
                f'<path d="{d_arc}" fill="none" stroke="{col_a}" stroke-width="9" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.82 * op_l:.3f}"/>'
                f'<path d="{d_arc}" fill="none" stroke="{IVORY}" stroke-width="3.6" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.94 * op_l:.3f}"/>'
            )

    # 9. Hero-stop radiant star glint on central prong tip
    if tip_glint > 0.05:
        r = 68.0 * tip_glint
        parts.append(
            f'<g transform="translate(0 -624)" opacity="{min(1.0, tip_glint * 1.1):.3f}">'
            f'<circle r="{r * 0.52:.1f}" fill="{DIVINE_BLUE_L}" opacity="0.72"/>'
            f'<path d="M0 {-r:.1f} L{r*0.18:.1f} {-r*0.18:.1f} L{r:.1f} 0 L{r*0.18:.1f} {r*0.18:.1f} '
            f'L0 {r:.1f} L{-r*0.18:.1f} {r*0.18:.1f} L{-r:.1f} 0 L{-r*0.18:.1f} {-r*0.18:.1f} Z" '
            f'fill="{IVORY}" stroke="{SOLAR_GOLD}" stroke-width="3.5"/>'
            f'</g>'
        )

    parts.append("</g></g>")
    return "".join(parts)


def _trishula_foreshortened_svg(
    rear_pt, front_pt, thrust_z, sc, roll_deg=0.0, glow=0.85,
    flutter_phase=0.0, prong_lightning=0.8, energy_ring_u=0.5,
):
    """Museum-grade 2.5D foreshortened Trishula thrusting TOWARD the viewer with dual-tone bevels,
    lotus-carved jeweled collar, braided silk shaft rings, and concentric divine energy rings!"""
    tz = _clamp01(_safe_num(thrust_z, 0.5))
    s = max(0.02, _safe_num(sc, 1.0))
    roll_deg = _safe_num(roll_deg)
    glow = _clamp01(_safe_num(glow, 0.85))
    prong_lightning = _clamp01(_safe_num(prong_lightning, 0.8))
    gid_a = _uid("tfa")
    gid_c = _uid("tfc")

    rx, ry = _safe_num(rear_pt[0]), _safe_num(rear_pt[1])
    fx, fy = _safe_num(front_pt[0]), _safe_num(front_pt[1])
    dx, dy = fx - rx, fy - ry
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux

    butt_ext = (95.0 - 38.0 * tz) * s
    collar_ext = (62.0 + 78.0 * tz) * s
    bx, by = rx - ux * butt_ext, ry - uy * butt_ext
    cx, cy = fx + ux * collar_ext, fy + uy * collar_ext

    head_sc = s * (1.12 + 1.18 * (tz ** 0.85))
    butt_w = 9.5 * s
    front_w = (15.0 + 13.0 * tz) * s

    parts = ['<g class="fx-trishula-foreshortened" pointer-events="none">']

    # 1. Tapered perspective hardwood shaft with crimson silk wrap band & gold ferrules
    p1 = (bx + nx * butt_w, by + ny * butt_w)
    p2 = (cx + nx * front_w, cy + ny * front_w)
    p3 = (cx - nx * front_w, cy - ny * front_w)
    p4 = (bx - nx * butt_w, by - ny * butt_w)
    parts.append(
        f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" '
        f'fill="#6b3e22" stroke="{INK}" stroke-width="{max(2.0, 5.2 * s):.1f}" stroke-linejoin="round"/>'
        f'<line x1="{bx + nx * butt_w * 0.35:.1f}" y1="{by + ny * butt_w * 0.35:.1f}" '
        f'x2="{cx + nx * front_w * 0.35:.1f}" y2="{cy + ny * front_w * 0.35:.1f}" '
        f'stroke="{WOOD_HI}" stroke-width="{max(1.4, 3.6 * s):.1f}" opacity="0.74" stroke-linecap="round"/>'
    )
    for idx_f, frac in enumerate((0.18, 0.48, 0.78)):
        px_r = _lerp(bx, cx, frac)
        py_r = _lerp(by, cy, frac)
        rw = _lerp(butt_w, front_w, frac) * 1.24
        rh = rw * (0.42 + 0.25 * tz)
        ang_r = math.degrees(math.atan2(uy, ux))
        ring_col = CRIMSON if idx_f == 1 else GOLD
        parts.append(
            f'<ellipse cx="{px_r:.1f}" cy="{py_r:.1f}" rx="{rh:.1f}" ry="{rw:.1f}" '
            f'transform="rotate({ang_r:.1f} {px_r:.1f} {py_r:.1f})" '
            f'fill="{ring_col}" stroke="{INK}" stroke-width="{max(1.5, 3.2 * s):.1f}"/>'
        )

    # 2. Trailing crimson-gold damaru ribbons streaming back behind collar
    parts.append(
        _damaru_ribbons_svg(
            cx - ux * 18.0 * head_sc, cy - uy * 18.0 * head_sc,
            -ux - 0.35, -uy + 0.28, s * (1.0 + 0.35 * tz),
            flutter_phase=flutter_phase, speed=0.85 + 0.45 * tz, spiral=0.45,
        )
    )

    # 3. Concentric divine energy rings expanding around the thrusting trident
    if energy_ring_u >= 0.0:
        eu = _clamp01(_safe_num(energy_ring_u, 0.5))
        efade = (1.0 - eu * 0.72)
        eexp = 1.0 - (1.0 - eu) ** 2.1
        r_outer = (58.0 + 168.0 * eexp) * head_sc * 1.35
        r_mid = (36.0 + 112.0 * (eu ** 0.78)) * head_sc * 1.35
        r_inner = (22.0 + 66.0 * (eu ** 0.65)) * head_sc * 1.35
        rcx1, rcy1 = cx - ux * 18.0 * s, cy - uy * 18.0 * s
        rcx2, rcy2 = cx + ux * 14.0 * s, cy + uy * 14.0 * s
        parts.append(
            f'<circle cx="{rcx1:.1f}" cy="{rcy1:.1f}" r="{r_outer:.1f}" fill="none" '
            f'stroke="{DIVINE_BLUE}" stroke-width="{max(2.6, 12.0 * (1.0 - 0.50 * eu) * s):.1f}" '
            f'stroke-opacity="{0.86 * efade:.3f}"/>'
            f'<circle cx="{rcx1:.1f}" cy="{rcy1:.1f}" r="{r_outer * 0.94:.1f}" fill="none" '
            f'stroke="{IVORY}" stroke-width="{max(1.4, 4.6 * (1.0 - 0.45 * eu) * s):.1f}" '
            f'stroke-opacity="{0.92 * efade:.3f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_mid:.1f}" fill="none" '
            f'stroke="{SOLAR_GOLD}" stroke-width="{max(2.2, 8.8 * (1.0 - 0.45 * eu) * s):.1f}" '
            f'stroke-opacity="{0.88 * efade:.3f}" stroke-dasharray="{28 * s:.1f} {14 * s:.1f}"/>'
            f'<circle cx="{rcx2:.1f}" cy="{rcy2:.1f}" r="{r_inner:.1f}" fill="none" '
            f'stroke="{DIVINE_BLUE_L}" stroke-width="{max(1.8, 6.2 * (1.0 - 0.35 * eu) * s):.1f}" '
            f'stroke-opacity="{0.94 * efade:.3f}"/>'
        )
        for k in range(12):
            ang = math.radians(k * 30.0 + roll_deg * 0.5)
            r0 = r_inner * 0.72
            r1 = r_outer * (1.06 + 0.16 * (k % 2))
            x0_l, y0_l = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
            x1_l, y1_l = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
            col_l = IVORY if k % 3 == 0 else (SOLAR_GOLD if k % 2 == 0 else DIVINE_BLUE_L)
            parts.append(
                f'<line x1="{x0_l:.1f}" y1="{y0_l:.1f}" x2="{x1_l:.1f}" y2="{y1_l:.1f}" '
                f'stroke="{col_l}" stroke-width="{max(1.3, 3.4 * s):.1f}" '
                f'stroke-linecap="round" stroke-opacity="{0.78 * efade:.3f}"/>'
            )

    # 4. Looming foreshortened Trishula Head
    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({roll_deg:.1f}) scale({head_sc:.4f})">')
    if glow > 0.04:
        parts.append(
            f'<defs><radialGradient id="{gid_a}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.94 * glow:.3f}"/>'
            f'<stop offset="36%" stop-color="{DIVINE_BLUE}" stop-opacity="{0.62 * glow:.3f}"/>'
            f'<stop offset="72%" stop-color="{SOLAR_GOLD}" stop-opacity="{0.32 * glow:.3f}"/>'
            f'<stop offset="100%" stop-color="{DIVINE_BLUE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="0" cy="-22" r="{145 + 52 * tz:.1f}" fill="url(#{gid_a})"/>'
        )

    # Damaru drum peeking beside collar
    parts.append(
        f'<g transform="translate(36 28) rotate(22) scale(0.88)">'
        f'<path d="M-26 -24 Q-28 -8 -5 -2 L-5 2 Q-28 8 -26 24 H26 Q28 8 5 2 L5 -2 Q28 -8 26 -24 Z" '
        f'fill="#c8823c" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M-18 -20 L18 20 M18 -20 L-18 20" stroke="{CRIMSON}" stroke-width="2.6" opacity="0.82"/>'
        f'<ellipse cx="0" cy="-24" rx="26" ry="7" fill="#f6ead0" stroke="{INK}" stroke-width="4"/>'
        f'<ellipse cx="0" cy="24" rx="26" ry="7" fill="#f6ead0" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="-9" y="-8" width="18" height="16" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="0" cy="0" r="3.6" fill="{RUBY}" stroke="{INK}" stroke-width="1.6"/>'
        f'</g>'
    )

    spread_x = 104.0 + 46.0 * tz
    side_tip_y = -112.0 - 32.0 * (1.0 - tz)
    parts.append(
        f'<path d="M{-spread_x:.1f} {-14 - 36 * (1 - tz):.1f} Q{-spread_x * 0.92:.1f} 34 0 38 '
        f'Q{spread_x * 0.92:.1f} 34 {spread_x:.1f} {-14 - 36 * (1 - tz):.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
        f'<path d="M{-spread_x:.1f} {-14 - 36 * (1 - tz):.1f} Q{-spread_x * 0.92:.1f} 34 0 38 '
        f'Q{spread_x * 0.92:.1f} 34 {spread_x:.1f} {-14 - 36 * (1 - tz):.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="17" stroke-linecap="round"/>'
        f'<path d="M{-spread_x * 0.92:.1f} {-10 - 32 * (1 - tz):.1f} Q{-spread_x * 0.82:.1f} 26 0 29 '
        f'Q{spread_x * 0.82:.1f} 26 {spread_x * 0.92:.1f} {-10 - 32 * (1 - tz):.1f}" '
        f'fill="none" stroke="{GOLD_L}" stroke-width="5" stroke-linecap="round" opacity="0.88"/>'
    )

    # Foreshortened Lotus Collar + Ruby & flanking Emerald Cabochons
    parts.append(
        f'<ellipse cx="0" cy="24" rx="{44 + 10 * tz:.1f}" ry="{27 + 10 * tz:.1f}" fill="{GOLD}" '
        f'stroke="{INK}" stroke-width="7.5"/>'
        f'<ellipse cx="0" cy="18" rx="{32 + 7 * tz:.1f}" ry="{16 + 6 * tz:.1f}" fill="{GOLD_L}" opacity="0.58"/>'
        f'<circle cx="{-(24 + 5 * tz):.1f}" cy="24" r="{6.5 + 1.5 * tz:.1f}" fill="{EMERALD}" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle cx="{24 + 5 * tz:.1f}" cy="24" r="{6.5 + 1.5 * tz:.1f}" fill="{EMERALD}" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle cx="0" cy="24" r="{13 + 3 * tz:.1f}" fill="{RUBY}" stroke="{INK}" stroke-width="4.2"/>'
        f'<circle cx="-4" cy="20" r="4.5" fill="{IVORY}" opacity="0.94"/>'
    )

    # Dual-tone metallic gradient for prongs
    parts.append(
        f'<defs><linearGradient id="{gid_c}" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="40%" stop-color="{STEEL}"/>'
        f'<stop offset="84%" stop-color="{STEEL_D}"/>'
        f'<stop offset="100%" stop-color="{STEEL_DEEP}"/>'
        f'</linearGradient></defs>'
    )

    # Side prongs expanding dramatically outward
    for sg in (-1, 1):
        bx_p = sg * spread_x
        tx_p = sg * (spread_x + 30.0 * tz)
        ty_p = side_tip_y
        bw = 23.0 + 9.0 * tz
        parts.append(
            f'<path d="M{bx_p - bw:.1f} 8 Q{bx_p - bw * 1.15:.1f} {ty_p * 0.55:.1f} {tx_p:.1f} {ty_p:.1f} '
            f'Q{bx_p + bw * 1.15:.1f} {ty_p * 0.55:.1f} {bx_p + bw:.1f} 8 Z" '
            f'fill="url(#{gid_c})" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>'
            f'<path d="M{bx_p:.1f} 2 L{tx_p:.1f} {ty_p + 12:.1f}" stroke="{STEEL_DEEP}" stroke-width="5.2"/>'
            f'<path d="M{bx_p - bw * 0.48:.1f} -4 Q{bx_p - bw * 0.52:.1f} {ty_p * 0.52:.1f} {tx_p - sg * 4:.1f} {ty_p + 18:.1f}" '
            f'fill="none" stroke="{IVORY}" stroke-width="5" opacity="0.94" stroke-linecap="round"/>'
        )

    # Heroic central prong looming largest right at camera
    c_w = 38.0 + 18.0 * tz
    c_tip_y = -152.0 - 24.0 * (1.0 - tz)
    parts.append(
        f'<path d="M{-c_w:.1f} 14 Q{-c_w * 1.12:.1f} {c_tip_y * 0.52:.1f} 0 {c_tip_y:.1f} '
        f'Q{c_w * 1.12:.1f} {c_tip_y * 0.52:.1f} {c_w:.1f} 14 Q0 34 {-c_w:.1f} 14 Z" '
        f'fill="url(#{gid_c})" stroke="{INK}" stroke-width="9.5" stroke-linejoin="round"/>'
        f'<line x1="0" y1="22" x2="0" y2="{c_tip_y + 14:.1f}" stroke="{STEEL_DEEP}" stroke-width="6"/>'
        f'<path d="M{-c_w * 0.36:.1f} 6 Q0 -44 {c_w * 0.36:.1f} 6" fill="none" stroke="{GOLD}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M{-c_w * 0.52:.1f} 2 Q{-c_w * 0.58:.1f} {c_tip_y * 0.52:.1f} -4 {c_tip_y + 18:.1f}" '
        f'fill="none" stroke="{IVORY}" stroke-width="6" opacity="0.96" stroke-linecap="round"/>'
    )

    if prong_lightning > 0.05:
        op_l = min(1.0, prong_lightning)
        for d_arc, col_a in (
            (f"M{-spread_x:.1f} {side_tip_y + 10:.1f} L{-spread_x * 0.52:.1f} -68 L{-spread_x * 0.25:.1f} -108 L0 {c_tip_y + 12:.1f}", DIVINE_BLUE),
            (f"M{spread_x:.1f} {side_tip_y + 10:.1f} L{spread_x * 0.48:.1f} -62 L{spread_x * 0.24:.1f} -98 L0 {c_tip_y + 22:.1f}", SOLAR_GOLD),
        ):
            parts.append(
                f'<path d="{d_arc}" fill="none" stroke="{col_a}" stroke-width="10" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.86 * op_l:.3f}"/>'
                f'<path d="{d_arc}" fill="none" stroke="{IVORY}" stroke-width="4" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.96 * op_l:.3f}"/>'
            )

    r_gl = (48.0 + 36.0 * tz) * max(0.35, glow)
    parts.append(
        f'<g transform="translate(0 {c_tip_y:.1f})" opacity="{min(1.0, 0.72 + 0.3 * tz):.3f}">'
        f'<circle r="{r_gl * 0.48:.1f}" fill="{DIVINE_BLUE_L}" opacity="0.76"/>'
        f'<path d="M0 {-r_gl:.1f} L{r_gl*0.18:.1f} {-r_gl*0.18:.1f} L{r_gl:.1f} 0 L{r_gl*0.18:.1f} {r_gl*0.18:.1f} '
        f'L0 {r_gl:.1f} L{-r_gl*0.18:.1f} {r_gl*0.18:.1f} L{-r_gl:.1f} 0 L{-r_gl*0.18:.1f} {-r_gl*0.18:.1f} Z" '
        f'fill="{IVORY}" stroke="{SOLAR_GOLD}" stroke-width="3.6"/>'
        f'</g>'
    )

    parts.append("</g></g>")
    return "".join(parts)


def _vel_spear_svg(cx, cy, screen_deg, sc, glow=0.0, pennant_wave=0.0, blazing=False):
    """Museum-grade Kartikeya / Kaumari sacred Vel spear with sculpted dual-tone burnished-gold
    leaf blade, engraved temple filigree, lotus-carved jeweled collar, braided crimson-gold silk
    shaft wrap, and zari-bordered silk temple pennant.

    Local coords (before scale `sc` and rotation `screen_deg`):
      - Grip center at (0, 0), Spearhead tip at (0, -490), Butt finial at (0, +345).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    glow = _clamp01(_safe_num(glow))
    pennant_wave = _safe_num(pennant_wave)
    gid = _uid("vel")
    parts = [f'<g class="fx-vel-spear" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})" pointer-events="none">']

    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_bl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="28%" stop-color="{"#f6e5be" if blazing else "#f4cf62"}"/>'
        f'<stop offset="56%" stop-color="{GOLD}"/>'
        f'<stop offset="88%" stop-color="#b67628"/>'
        f'<stop offset="100%" stop-color="{GOLD_DEEP}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_wd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#d88a58"/>'
        f'<stop offset="48%" stop-color="#7a3220"/>'
        f'<stop offset="100%" stop-color="#471c12"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    if glow > 0.04 or blazing:
        g_int = 1.0 if blazing else glow
        parts.append(
            f'<defs><radialGradient id="{gid}_au" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.95 * g_int:.3f}"/>'
            f'<stop offset="38%" stop-color="{SOLAR_GOLD}" stop-opacity="{0.72 * g_int:.3f}"/>'
            f'<stop offset="76%" stop-color="{SOLAR_ORANGE}" stop-opacity="{0.34 * g_int:.3f}"/>'
            f'<stop offset="100%" stop-color="{SOLAR_ORANGE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="0" cy="-385" rx="{96 + 46 * g_int:.1f}" ry="{152 + 56 * g_int:.1f}" fill="url(#{gid}_au)" stroke="none"/>'
        )

    # 1. Slender rosewood javelin shaft + braided crimson-gold silk grip wrap + chased-gold ferrules
    parts.append(
        f'<rect x="-9.5" y="-295" width="19" height="608" rx="6.5" fill="url(#{gid}_wd)" stroke="{INK}" stroke-width="8"/>'
        f'<line x1="-3.5" y1="-282" x2="-3.5" y2="300" stroke="#e4a472" stroke-width="3.8" opacity="0.72"/>'
    )
    parts.append(_braided_silk_wrap_svg(-68.0, 48.0, 11.8, silk_col=CRIMSON, gold_col=GOLD, step=16.0))
    for idx_b, by in enumerate((-215, -80, 58, 165, 255)):
        parts.append(_chased_ferrule_svg(by, 13.0, height=16.0, jewel=(idx_b in (0, 2)),
                                         jewel_col=(RUBY if idx_b == 0 else EMERALD)))
    # Fluted lotus butt finial
    parts.append(
        f'<path d="M-13 308 H13 L0 354 Z" fill="{GOLD}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M0 310 V348 L10 310 Z" fill="{GOLD_D}" opacity="0.45" stroke="none"/>'
        f'<line x1="-3" y1="314" x2="-1" y2="342" stroke="{IVORY}" stroke-width="2.6" opacity="0.88"/>'
    )

    # 2. Fluttering twin-tail crimson & gold zari temple silk pennant below collar
    w1 = math.sin(pennant_wave * 9.0) * 16.0
    w2 = math.cos(pennant_wave * 9.0 + 1.1) * 22.0
    parts.append(
        f'<path d="M10 -272 Q{68 + w1 * 0.4:.1f} {-246 + w1:.1f} {120 + w2 * 0.5:.1f} {-210 + w2:.1f} '
        f'Q{78 + w1 * 0.35:.1f} {-206 + w1 * 0.6:.1f} {62 + w1 * 0.2:.1f} {-190 + w1 * 0.5:.1f} '
        f'Q{82 + w2 * 0.3:.1f} {-174 + w2 * 0.6:.1f} {48:.1f} {-166 + w1 * 0.4:.1f} '
        f'Q{42:.1f} {-214:.1f} 10 -232 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<path d="M14 -262 Q{64 + w1 * 0.3:.1f} {-238 + w1 * 0.8:.1f} {104 + w2 * 0.4:.1f} {-212 + w2 * 0.8:.1f}" '
        f'fill="none" stroke="{GOLD_L}" stroke-width="3.6" opacity="0.92" stroke-linecap="round"/>'
        f'<path d="M14 -244 Q{48 + w1 * 0.25:.1f} {-214 + w1 * 0.5:.1f} {56:.1f} {-176 + w1 * 0.4:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="2.6" opacity="0.86" stroke-linecap="round"/>'
        f'<circle cx="{116 + w2 * 0.48:.1f}" cy="{-210 + w2:.1f}" r="4.8" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
    )

    # 3. Museum-grade broad leaf-shaped Vel spearhead with dual-tone bevels, filigree scrollwork & ruby jewel
    parts.append(
        f'<path d="M-18 -292 Q-58 -346 -46 -402 Q-34 -448 0 -498 Q34 -448 46 -402 Q58 -346 18 -292 Z" '
        f'fill="url(#{gid}_bl)" stroke="{INK}" stroke-width="8.6" stroke-linejoin="round"/>'
        # Sculpted shadowed bevel half + raised central fluted ridge
        f'<path d="M0 -296 V-490 Q30 -444 39 -400 Q48 -350 14 -296 Z" fill="{GOLD_D}" opacity="0.38" stroke="none"/>'
        f'<path d="M-7 -304 L0 -480 L7 -304 Z" fill="{GOLD_DEEP}" opacity="0.28" stroke="none"/>'
        f'<line x1="0" y1="-304" x2="0" y2="-480" stroke="{GOLD_DEEP}" stroke-width="4.4" stroke-linecap="round"/>'
        # Engraved temple gold-filigree lotus scrollwork hugging the central jewel
        f'<path d="M-22 -324 Q-32 -362 -16 -394 Q-8 -414 0 -430 Q8 -414 16 -394 Q32 -362 22 -324" '
        f'fill="none" stroke="{GOLD_DEEP}" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
        f'<path d="M-18 -328 Q-26 -362 -12 -390 Q0 -412 12 -390 Q26 -362 18 -328" '
        f'fill="none" stroke="{IVORY}" stroke-width="2.0" opacity="0.76" stroke-linecap="round"/>'
        # Warm-ivory razor edge specular glints on both leaf curves
        f'<path d="M-36 -344 Q-40 -398 -6 -478" fill="none" stroke="{IVORY}" stroke-width="5.8" opacity="0.96" stroke-linecap="round"/>'
        f'<path d="M32 -354 Q34 -398 8 -466" fill="none" stroke="{GOLD_L}" stroke-width="2.6" opacity="0.62" stroke-linecap="round"/>'
        # Faceted central ruby cabochon in gold bezel
        f'<circle cx="0" cy="-370" r="15.0" fill="{GOLD_L}" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="-370" r="11.5" fill="{RUBY}" stroke="{INK}" stroke-width="3.4"/>'
        f'<ellipse cx="-3.4" cy="-373.5" rx="4.0" ry="2.8" fill="{IVORY}" opacity="0.95"/>'
    )

    # 4. Museum-grade lotus-carved socket collar with ruby & emerald jewels
    parts.append(_lotus_collar_svg(0.0, -284.0, 29.0, 21.0, 34.0, central_col=RUBY, side_col=EMERALD))

    parts.append("</g>")
    return "".join(parts)


def _vel_foreshortened_svg(
    rear_pt, front_pt, thrust_z, sc, roll_deg=0.0, glow=0.92,
    pennant_wave=0.0, energy_ring_u=0.5, blazing=True,
):
    """Museum-grade 2.5D foreshortened Vel spear thrusting or flying TOWARD the viewer!"""
    tz = _clamp01(_safe_num(thrust_z, 0.5))
    s = max(0.02, _safe_num(sc, 1.0))
    roll_deg = _safe_num(roll_deg)
    glow = _clamp01(_safe_num(glow, 0.92))
    pennant_wave = _safe_num(pennant_wave)
    gid = _uid("vfa")

    rx, ry = _safe_num(rear_pt[0]), _safe_num(rear_pt[1])
    fx, fy = _safe_num(front_pt[0]), _safe_num(front_pt[1])
    dx, dy = fx - rx, fy - ry
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux

    butt_ext = (85.0 - 32.0 * tz) * s
    collar_ext = (58.0 + 82.0 * tz) * s
    bx, by = rx - ux * butt_ext, ry - uy * butt_ext
    cx, cy = fx + ux * collar_ext, fy + uy * collar_ext

    head_sc = s * (1.15 + 1.25 * (tz ** 0.85))
    butt_w = 8.0 * s
    front_w = (13.0 + 11.0 * tz) * s

    parts = ['<g class="fx-vel-foreshortened" pointer-events="none">']

    # 1. Perspective rosewood shaft receding back
    p1 = (bx + nx * butt_w, by + ny * butt_w)
    p2 = (cx + nx * front_w, cy + ny * front_w)
    p3 = (cx - nx * front_w, cy - ny * front_w)
    p4 = (bx - nx * butt_w, by - ny * butt_w)
    parts.append(
        f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" '
        f'fill="#7a3220" stroke="{INK}" stroke-width="{max(2.0, 4.8 * s):.1f}" stroke-linejoin="round"/>'
        f'<line x1="{bx + nx * butt_w * 0.35:.1f}" y1="{by + ny * butt_w * 0.35:.1f}" '
        f'x2="{cx + nx * front_w * 0.35:.1f}" y2="{cy + ny * front_w * 0.35:.1f}" '
        f'stroke="#d88a58" stroke-width="{max(1.3, 3.2 * s):.1f}" opacity="0.76"/>'
    )

    # 2. Concentric golden-solar shockwave rings around the advancing Vel
    if energy_ring_u >= 0.0:
        eu = _clamp01(_safe_num(energy_ring_u, 0.5))
        efade = 1.0 - eu * 0.70
        eexp = 1.0 - (1.0 - eu) ** 2.1
        r_outer = (52.0 + 158.0 * eexp) * head_sc * 1.28
        r_mid = (32.0 + 102.0 * (eu ** 0.78)) * head_sc * 1.28
        r_inner = (18.0 + 58.0 * (eu ** 0.65)) * head_sc * 1.28
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer:.1f}" fill="none" '
            f'stroke="{SOLAR_ORANGE}" stroke-width="{max(2.4, 11.5 * (1.0 - 0.50 * eu) * s):.1f}" '
            f'stroke-opacity="{0.82 * efade:.3f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_mid:.1f}" fill="none" '
            f'stroke="{SOLAR_GOLD}" stroke-width="{max(2.0, 8.5 * (1.0 - 0.45 * eu) * s):.1f}" '
            f'stroke-opacity="{0.92 * efade:.3f}" stroke-dasharray="{24 * s:.1f} {12 * s:.1f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_inner:.1f}" fill="none" '
            f'stroke="{IVORY}" stroke-width="{max(1.6, 5.2 * (1.0 - 0.35 * eu) * s):.1f}" '
            f'stroke-opacity="{0.96 * efade:.3f}"/>'
        )
        for k in range(10):
            ang = math.radians(k * 36.0 + roll_deg)
            r0 = r_inner * 0.75
            r1 = r_outer * (1.08 + 0.14 * (k % 2))
            parts.append(
                f'<line x1="{cx + math.cos(ang) * r0:.1f}" y1="{cy + math.sin(ang) * r0:.1f}" '
                f'x2="{cx + math.cos(ang) * r1:.1f}" y2="{cy + math.sin(ang) * r1:.1f}" '
                f'stroke="{SOLAR_GOLD if k % 2 == 0 else IVORY}" '
                f'stroke-width="{max(1.3, 3.2 * s):.1f}" stroke-linecap="round" stroke-opacity="{0.80 * efade:.3f}"/>'
            )

    # 3. Looming foreshortened Vel golden leaf spearhead
    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({roll_deg:.1f}) scale({head_sc:.4f})">')
    parts.append(
        f'<defs><linearGradient id="{gid}_bl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="32%" stop-color="{"#f6e5be" if blazing else "#f4cf62"}"/>'
        f'<stop offset="62%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient></defs>'
    )
    if glow > 0.04 or blazing:
        g_int = 1.0 if blazing else glow
        parts.append(
            f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.96 * g_int:.3f}"/>'
            f'<stop offset="38%" stop-color="{SOLAR_GOLD}" stop-opacity="{0.74 * g_int:.3f}"/>'
            f'<stop offset="76%" stop-color="{SOLAR_ORANGE}" stop-opacity="{0.34 * g_int:.3f}"/>'
            f'<stop offset="100%" stop-color="{SOLAR_ORANGE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="0" cy="-24" r="{128 + 46 * tz:.1f}" fill="url(#{gid})"/>'
        )

    w1 = math.sin(pennant_wave * 9.0) * 18.0
    parts.append(
        f'<path d="M16 14 Q{76 + w1 * 0.4:.1f} {42 + w1:.1f} {126:.1f} {62 + w1 * 0.6:.1f} '
        f'Q{72:.1f} {68 + w1 * 0.4:.1f} 12 36 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<path d="M22 22 Q{70:.1f} {44 + w1 * 0.7:.1f} 106 {58 + w1 * 0.5:.1f}" fill="none" stroke="{GOLD_L}" stroke-width="3.6" opacity="0.90"/>'
    )

    parts.append(
        f'<ellipse cx="0" cy="24" rx="{38 + 8 * tz:.1f}" ry="{23 + 8 * tz:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="7"/>'
        f'<circle cx="{-(20 + 4 * tz):.1f}" cy="24" r="5.5" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="{20 + 4 * tz:.1f}" cy="24" r="5.5" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
    )

    bw = 58.0 + 24.0 * tz
    tip_y = -138.0 - 24.0 * (1.0 - tz)
    parts.append(
        f'<path d="M{-bw * 0.42:.1f} 20 Q{-bw * 1.18:.1f} -22 {-bw * 0.92:.1f} -72 '
        f'Q{-bw * 0.58:.1f} {tip_y * 0.80:.1f} 0 {tip_y:.1f} '
        f'Q{bw * 0.58:.1f} {tip_y * 0.80:.1f} {bw * 0.92:.1f} -72 '
        f'Q{bw * 1.18:.1f} -22 {bw * 0.42:.1f} 20 Q0 36 {-bw * 0.42:.1f} 20 Z" '
        f'fill="url(#{gid}_bl)" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
        f'<path d="M0 24 V{tip_y + 12:.1f} Q{bw * 0.52:.1f} {tip_y * 0.78:.1f} {bw * 0.80:.1f} -70 '
        f'Q{bw * 0.98:.1f} -24 {bw * 0.34:.1f} 18 Z" fill="{GOLD_D}" opacity="0.34" stroke="none"/>'
        f'<path d="M{-bw * 0.62:.1f} -24 Q{-bw * 0.66:.1f} -74 -6 {tip_y + 20:.1f}" '
        f'fill="none" stroke="{IVORY}" stroke-width="6.4" opacity="0.96" stroke-linecap="round"/>'
        f'<line x1="0" y1="22" x2="0" y2="{tip_y + 16:.1f}" stroke="{GOLD_DEEP}" stroke-width="5.2"/>'
        f'<circle cx="0" cy="-40" r="{14 + 4 * tz:.1f}" fill="{RUBY}" stroke="{INK}" stroke-width="4.2"/>'
        f'<circle cx="-4" cy="-44" r="4.5" fill="{IVORY}" opacity="0.94"/>'
    )

    r_gl = (44.0 + 34.0 * tz) * max(0.45, glow)
    parts.append(
        f'<g transform="translate(0 {tip_y:.1f})">'
        f'<circle r="{r_gl * 0.50:.1f}" fill="{SOLAR_GOLD}" opacity="0.72"/>'
        f'<path d="M0 {-r_gl:.1f} L{r_gl*0.18:.1f} {-r_gl*0.18:.1f} L{r_gl:.1f} 0 L{r_gl*0.18:.1f} {r_gl*0.18:.1f} '
        f'L0 {r_gl:.1f} L{-r_gl*0.18:.1f} {r_gl*0.18:.1f} L{-r_gl:.1f} 0 L{-r_gl*0.18:.1f} {-r_gl*0.18:.1f} Z" '
        f'fill="{IVORY}" stroke="{SOLAR_ORANGE}" stroke-width="3.5"/>'
        f'</g>'
    )

    parts.append("</g></g>")
    return "".join(parts)


def _bhala_spear_svg(cx, cy, screen_deg, sc, tassel_lag_deg=0.0, tip_glow=0.0):
    """Museum-grade two-handed Bhala war-lance with sculpted dual-tone metallic leaf blade,
    lotus-carved jeweled collar, braided crimson-gold silk grip wrap & crimson-gold tassel.

    Local coords (before scale `sc` and rotation `screen_deg`):
      - Center (0, 0), Tip at (0, -545), Butt cap at (0, +430).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    tassel_lag_deg = _safe_num(tassel_lag_deg)
    tip_glow = _clamp01(_safe_num(tip_glow))
    gid = _uid("bhl")
    parts = [f'<g class="fx-bhala-spear" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})" pointer-events="none">']

    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="36%" stop-color="{STEEL}"/>'
        f'<stop offset="84%" stop-color="{STEEL_D}"/>'
        f'<stop offset="100%" stop-color="{STEEL_DEEP}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # 1. Dark hardwood polearm shaft + braided crimson-gold silk grip wrap + chased ferrules
    parts.append(
        f'<rect x="-10.5" y="-340" width="21" height="726" rx="6.5" fill="#4e2e1e" stroke="{INK}" stroke-width="8"/>'
        f'<line x1="-4.5" y1="-328" x2="-4.5" y2="374" stroke="#966646" stroke-width="4.4" opacity="0.74"/>'
    )
    parts.append(_braided_silk_wrap_svg(-78.0, 56.0, 12.8, silk_col=CRIMSON, gold_col=GOLD, step=17.0))
    for idx_b, by in enumerate((-255, -90, 68, 195, 295)):
        parts.append(_chased_ferrule_svg(by, 14.2, height=16.5, jewel=(idx_b in (0, 2)), jewel_col=EMERALD))
    parts.append(
        f'<path d="M-12.5 384 H12.5 L0 434 Z" fill="url(#{gid}_st)" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    )

    # 2. Lush crimson-gold horsehair/silk tassel swinging below the collar
    parts.append(f'<g transform="translate(0 -318) rotate({tassel_lag_deg:.1f})">')
    for dx_t, ln_t, col_t in ((-24, 80, "#8f1d20"), (-12, 94, CRIMSON), (0, 102, RED), (12, 92, CRIMSON), (24, 78, "#8f1d20")):
        parts.append(
            f'<path d="M{dx_t * 0.4:.1f} 0 Q{dx_t * 1.15:.1f} {ln_t * 0.55:.1f} {dx_t:.1f} {ln_t:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M{dx_t * 0.4:.1f} 0 Q{dx_t * 1.15:.1f} {ln_t * 0.55:.1f} {dx_t:.1f} {ln_t:.1f}" '
            f'fill="none" stroke="{col_t}" stroke-width="5.6" stroke-linecap="round"/>'
        )
    parts.append(
        f'<path d="M-4 0 Q-2 52 0 96" fill="none" stroke="{GOLD_L}" stroke-width="2.4" opacity="0.86" stroke-linecap="round"/>'
        f'</g>'
    )

    # 3. Sculpted dual-tone forged Damascus steel diamond-leaf spearhead
    if tip_glow > 0.05:
        parts.append(
            f'<ellipse cx="0" cy="-456" rx="{64 * tip_glow:.1f}" ry="{115 * tip_glow:.1f}" '
            f'fill="#eee7d6" opacity="{0.58 * tip_glow:.3f}"/>'
        )
    parts.append(
        f'<path d="M-15 -338 L-40 -408 Q-34 -474 0 -554 Q34 -474 40 -408 L15 -338 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>'
        f'<path d="M0 -344 V-544 Q28 -470 33 -408 L13 -344 Z" fill="{STEEL_D}" opacity="0.44" stroke="none"/>'
        f'<line x1="0" y1="-352" x2="0" y2="-532" stroke="{STEEL_DEEP}" stroke-width="5"/>'
        f'<path d="M-14 -352 Q0 -386 14 -352" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M-26 -408 Q-22 -464 -3 -530" fill="none" stroke="{IVORY}" stroke-width="5.2" opacity="0.96" stroke-linecap="round"/>'
    )

    # 4. Lotus-carved winged gold collar with ruby & emerald jewels
    parts.append(_lotus_collar_svg(0.0, -330.0, 30.0, 22.0, 34.0, central_col=RUBY, side_col=EMERALD))

    parts.append("</g>")
    return "".join(parts)


def _bhala_foreshortened_svg(rear_pt, front_pt, thrust_z, sc, roll_deg=0.0, energy_ring_u=0.5):
    """Foreshortened Bhala war-lance thrusting straight toward the viewer with pierced-air rings!"""
    tz = _clamp01(_safe_num(thrust_z, 0.5))
    s = max(0.02, _safe_num(sc, 1.0))
    roll_deg = _safe_num(roll_deg)
    rx, ry = _safe_num(rear_pt[0]), _safe_num(rear_pt[1])
    fx, fy = _safe_num(front_pt[0]), _safe_num(front_pt[1])
    dx, dy = fx - rx, fy - ry
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux

    bx, by = rx - ux * (90.0 - 30.0 * tz) * s, ry - uy * (90.0 - 30.0 * tz) * s
    cx, cy = fx + ux * (60.0 + 78.0 * tz) * s, fy + uy * (60.0 + 78.0 * tz) * s
    head_sc = s * (1.12 + 1.15 * (tz ** 0.85))
    bw0, bw1 = 8.5 * s, (13.5 + 11.0 * tz) * s
    gid = _uid("bhf")

    parts = ['<g class="fx-bhala-foreshortened" pointer-events="none">']
    parts.append(
        f'<polygon points="{bx + nx * bw0:.1f},{by + ny * bw0:.1f} {cx + nx * bw1:.1f},{cy + ny * bw1:.1f} '
        f'{cx - nx * bw1:.1f},{cy - ny * bw1:.1f} {bx - nx * bw0:.1f},{by - ny * bw0:.1f}" '
        f'fill="#4e2e1e" stroke="{INK}" stroke-width="{max(2.0, 4.8 * s):.1f}" stroke-linejoin="round"/>'
    )
    if energy_ring_u >= 0.0:
        eu = _clamp01(_safe_num(energy_ring_u, 0.5))
        efade = 1.0 - eu * 0.72
        eexp = 1.0 - (1.0 - eu) ** 2.1
        r1 = (48.0 + 150.0 * eexp) * head_sc * 1.25
        r2 = (26.0 + 88.0 * (eu ** 0.78)) * head_sc * 1.25
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r1:.1f}" fill="none" '
            f'stroke="{DIVINE_BLUE}" stroke-width="{max(2.4, 11.0 * (1.0 - 0.5 * eu) * s):.1f}" stroke-opacity="{0.86 * efade:.3f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r2:.1f}" fill="none" '
            f'stroke="{IVORY}" stroke-width="{max(1.8, 6.0 * (1.0 - 0.4 * eu) * s):.1f}" stroke-opacity="{0.94 * efade:.3f}"/>'
        )
    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({roll_deg:.1f}) scale({head_sc:.4f})">')
    parts.append(
        f'<defs><linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="40%" stop-color="{STEEL}"/>'
        f'<stop offset="100%" stop-color="{STEEL_D}"/>'
        f'</linearGradient></defs>'
    )
    for ang_t in (-50, -25, 0, 25, 50):
        rt = math.radians(ang_t + 90)
        tx_e, ty_e = math.cos(rt) * 76.0, math.sin(rt) * 76.0 + 18.0
        parts.append(
            f'<path d="M0 24 Q{tx_e * 0.55:.1f} {ty_e * 0.55:.1f} {tx_e:.1f} {ty_e:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M0 24 Q{tx_e * 0.55:.1f} {ty_e * 0.55:.1f} {tx_e:.1f} {ty_e:.1f}" '
            f'fill="none" stroke="{CRIMSON}" stroke-width="5.6" stroke-linecap="round"/>'
        )
    bw = 46.0 + 18.0 * tz
    tip_y = -138.0 - 20.0 * (1.0 - tz)
    parts.append(
        f'<ellipse cx="0" cy="22" rx="{34 + 8 * tz:.1f}" ry="{20 + 7 * tz:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M{-bw * 0.45:.1f} 18 L{-bw:.1f} -44 Q{-bw * 0.72:.1f} {tip_y * 0.74:.1f} 0 {tip_y:.1f} '
        f'Q{bw * 0.72:.1f} {tip_y * 0.74:.1f} {bw:.1f} -44 L{bw * 0.45:.1f} 18 Q0 34 {-bw * 0.45:.1f} 18 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
        f'<path d="M0 20 V{tip_y + 12:.1f} Q{bw * 0.60:.1f} {tip_y * 0.74:.1f} {bw * 0.85:.1f} -44 L{bw * 0.36:.1f} 16 Z" '
        f'fill="{STEEL_D}" opacity="0.40" stroke="none"/>'
        f'<path d="M{-bw * 0.55:.1f} -36 Q{-bw * 0.45:.1f} -82 -4 {tip_y + 18:.1f}" '
        f'fill="none" stroke="{IVORY}" stroke-width="5.8" opacity="0.96" stroke-linecap="round"/>'
    )
    parts.append("</g></g>")
    return "".join(parts)


# --------------------------------------------------------------------------- MUSEUM-GRADE POLEARM ARSENAL (PARASHU, SHAKTI, ANKUSHA, HALA)
def _parashu_polearm_svg(cx=0.0, cy=0.0, screen_deg=0.0, sc=1.0, glow=0.0, mirror=False):
    """Museum-grade Parashu (Parashurama/Shiva battle-axe) with sculpted dual-tone metallic
    crescent blade, wide warm-ivory honed cutting bevel, gold damascene cheek filigree,
    lotus-carved jeweled socket collar, rear counter-spike, and braided crimson-gold silk haft wrap.

    Local coords (matching ch.PROPS['parashu']): grip at (0, 0), crown spike at (0, -356), butt at (0, +182).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    glow = _clamp01(_safe_num(glow))
    gid = _uid("prs")
    sx_m = -s if mirror else s
    parts = [f'<g class="fx-parashu" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({sx_m:.4f} {s:.4f})" pointer-events="none">']
    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="25%">'
        f'<stop offset="0%" stop-color="{STEEL_D}"/>'
        f'<stop offset="38%" stop-color="{STEEL}"/>'
        f'<stop offset="76%" stop-color="{STEEL_L}"/>'
        f'<stop offset="100%" stop-color="{IVORY}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_gd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{GOLD_L}"/>'
        f'<stop offset="48%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_D}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_wd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{WOOD_HI}"/>'
        f'<stop offset="46%" stop-color="#6a4224"/>'
        f'<stop offset="100%" stop-color="{WOOD_DARK}"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    if glow > 0.04:
        parts.append(
            f'<ellipse cx="76" cy="-248" rx="{96 * glow:.1f}" ry="{120 * glow:.1f}" '
            f'fill="{SOLAR_GOLD}" opacity="{0.26 * glow:.3f}" stroke="none"/>'
        )

    # 1. Hardwood battle-axe haft (-316 .. +146) + braided crimson-gold silk grip wrap + ferrules
    parts.append(
        f'<rect x="-11.5" y="-316" width="23" height="462" rx="7" fill="url(#{gid}_wd)" stroke="{INK}" stroke-width="7.5"/>'
        f'<line x1="-4.5" y1="-304" x2="-4.5" y2="136" stroke="{WOOD_HI}" stroke-width="3.8" opacity="0.72"/>'
    )
    parts.append(_braided_silk_wrap_svg(-68.0, 48.0, 13.5, silk_col=CRIMSON, gold_col=GOLD, step=16.0))
    parts.append(_chased_ferrule_svg(-78.0, 15.0, height=16.0, jewel=True, jewel_col=EMERALD))
    parts.append(_chased_ferrule_svg(58.0, 15.0, height=16.0, jewel=True, jewel_col=RUBY))
    parts.append(_chased_ferrule_svg(132.0, 14.5, height=16.0, jewel=False))
    # Fluted gold butt finial
    parts.append(
        f'<path d="M-12 142 H12 L0 184 Z" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="-2.5" y1="148" x2="-1" y2="174" stroke="{IVORY}" stroke-width="2.4" opacity="0.88"/>'
    )

    # 2. Rear forged steel counter-spike with gold collar base
    parts.append(
        f'<path d="M-14 -276 Q-58 -272 -84 -250 Q-56 -226 -14 -226 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="6.8" stroke-linejoin="round"/>'
        f'<path d="M-18 -250 L-74 -250" stroke="{STEEL_DEEP}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M-22 -264 Q-50 -261 -70 -252" fill="none" stroke="{IVORY}" stroke-width="3.0" opacity="0.90" stroke-linecap="round"/>'
    )

    # 3. Sweeping crescent Parashu battle-axe blade with dual-tone bevels & gold damascene filigree
    parts.append(
        f'<path d="M12 -306 Q126 -378 152 -258 Q160 -164 122 -140 Q100 -212 12 -192 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="7.8" stroke-linejoin="round"/>'
        # Inner sculpted shadow cheek near socket
        f'<path d="M16 -298 Q74 -322 92 -254 Q96 -198 76 -178 Q56 -208 16 -196 Z" '
        f'fill="{STEEL_D}" opacity="0.40" stroke="none"/>'
        # Wide honed cutting bevel band along outer crescent edge
        f'<path d="M108 -334 Q142 -298 147 -250 Q150 -180 122 -148 Q128 -204 120 -258 Q114 -298 94 -320 Z" '
        f'fill="{IVORY}" opacity="0.72" stroke="none"/>'
        # Engraved gold damascene lotus-scroll filigree along the blade cheek
        f'<path d="M26 -284 Q66 -302 82 -262 Q90 -230 68 -204 Q48 -196 26 -208" '
        f'fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M32 -272 Q60 -284 70 -256 Q74 -234 56 -216" '
        f'fill="none" stroke="{GOLD_L}" stroke-width="2.2" opacity="0.90" stroke-linecap="round"/>'
        f'<path d="M22 -250 H78" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/>'
        f'<circle cx="52" cy="-250" r="5.4" fill="{RUBY}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="50.5" cy="-251.5" r="1.8" fill="{IVORY}" opacity="0.92"/>'
        # Warm-ivory razor edge specular glint
        f'<path d="M114 -328 Q144 -292 146 -248 Q148 -188 124 -154" fill="none" '
        f'stroke="{IVORY}" stroke-width="4.8" opacity="0.96" stroke-linecap="round"/>'
    )

    # 4. Ornate lotus-carved golden socket collar + crown finial spike + ruby/emerald jewels
    parts.append(
        f'<path d="M-18 -314 L0 -362 L18 -314 Z" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="6.0" stroke-linejoin="round"/>'
        f'<line x1="-3" y1="-320" x2="-1" y2="-350" stroke="{IVORY}" stroke-width="2.6" opacity="0.90"/>'
        f'<rect x="-20" y="-312" width="40" height="126" rx="8" fill="url(#{gid}_gd)" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M-14 -300 H14 M-14 -200 H14" stroke="{GOLD_L}" stroke-width="3.2" stroke-linecap="round" opacity="0.88"/>'
        f'<circle cx="0" cy="-284" r="6.2" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-250" r="8.6" fill="{RUBY}" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle cx="-2.4" cy="-252.4" r="2.8" fill="{IVORY}" opacity="0.94"/>'
        f'<circle cx="0" cy="-216" r="6.2" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
    )
    parts.append(_lotus_collar_svg(0.0, -184.0, 26.0, 19.0, 28.0, central_col=RUBY, side_col=EMERALD))

    parts.append("</g>")
    return "".join(parts)


def _shakti_spear_svg(cx=0.0, cy=0.0, screen_deg=0.0, sc=1.0, glow=0.45, flame_phase=0.0):
    """Museum-grade Shakti Spear (Agni/Durga divine flame-lance) with dual-tone solar-gold &
    forged-steel leaf blade, curling golden flame-wing guards, lotus-carved jeweled collar,
    braided crimson-gold silk shaft wrap, and warm-ivory edge specular glints.

    Local coords (matching ch.PROPS['vahni_shakti']): grip at (0, 0), tip at (0, -482), butt at (0, +192).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    glow = _clamp01(_safe_num(glow, 0.45))
    flame_phase = _safe_num(flame_phase)
    gid = _uid("shk")
    parts = [f'<g class="fx-shakti-spear" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})" pointer-events="none">']
    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_bl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="30%" stop-color="{SOLAR_GOLD}"/>'
        f'<stop offset="65%" stop-color="{SOLAR_ORANGE}"/>'
        f'<stop offset="100%" stop-color="#9e361c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_wd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#c9794c"/>'
        f'<stop offset="50%" stop-color="#6e281a"/>'
        f'<stop offset="100%" stop-color="#3e160e"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    if glow > 0.04:
        parts.append(
            f'<defs><radialGradient id="{gid}_au" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{IVORY}" stop-opacity="{0.88 * glow:.3f}"/>'
            f'<stop offset="45%" stop-color="{SOLAR_GOLD}" stop-opacity="{0.52 * glow:.3f}"/>'
            f'<stop offset="100%" stop-color="{SOLAR_ORANGE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<ellipse cx="0" cy="-372" rx="{88 * glow + 24:.1f}" ry="{136 * glow + 24:.1f}" fill="url(#{gid}_au)" stroke="none"/>'
        )

    # 1. Deep rosewood shaft + braided crimson-gold silk grip wrap + chased ferrules
    parts.append(
        f'<rect x="-10" y="-294" width="20" height="450" rx="6.5" fill="url(#{gid}_wd)" stroke="{INK}" stroke-width="7.5"/>'
        f'<line x1="-3.5" y1="-282" x2="-3.5" y2="146" stroke="#d88a58" stroke-width="3.6" opacity="0.72"/>'
    )
    parts.append(_braided_silk_wrap_svg(-56.0, 56.0, 12.2, silk_col=CRIMSON, gold_col=GOLD, step=16.0))
    for idx_b, by in enumerate((-210, -68, 68, 138)):
        parts.append(_chased_ferrule_svg(by, 13.5, height=16.0, jewel=(idx_b in (0, 2)), jewel_col=EMERALD))
    parts.append(
        f'<path d="M-12 152 H12 L0 194 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
    )

    # 2. Curling golden flame-wing side guards flanking the spearhead base
    fl_s = math.sin(flame_phase * 6.0) * 5.0
    for sg in (-1, 1):
        parts.append(
            f'<path d="M{sg * 16} -286 Q{sg * 58} {-294 + fl_s:.1f} {sg * 66} {-352 - fl_s:.1f} '
            f'Q{sg * 42} -330 {sg * 34} -306 Q{sg * 24} -314 {sg * 14} -306 Z" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="5.6" stroke-linejoin="round"/>'
            f'<path d="M{sg * 22} -294 Q{sg * 48} -306 {sg * 56} {-342 - fl_s * 0.7:.1f}" '
            f'fill="none" stroke="{IVORY}" stroke-width="2.8" opacity="0.88" stroke-linecap="round"/>'
        )

    # 3. Sculpted dual-tone blazing Shakti leaf blade with forged steel inner fuller & gold filigree
    parts.append(
        f'<path d="M-22 -292 Q-46 -372 0 -484 Q46 -372 22 -292 Z" '
        f'fill="url(#{gid}_bl)" stroke="{INK}" stroke-width="8.2" stroke-linejoin="round"/>'
        f'<path d="M0 -298 V-474 Q32 -372 16 -298 Z" fill="#9e361c" opacity="0.34" stroke="none"/>'
        f'<path d="M-10 -312 Q-14 -372 0 -442 Q14 -372 10 -312 Z" fill="{STEEL_L}" opacity="0.46" stroke="{GOLD_DEEP}" stroke-width="2.4"/>'
        f'<line x1="0" y1="-306" x2="0" y2="-464" stroke="{IVORY}" stroke-width="4.2" stroke-linecap="round" opacity="0.92"/>'
        f'<path d="M-28 -350 Q-26 -406 -4 -466" fill="none" stroke="{IVORY}" stroke-width="4.8" opacity="0.96" stroke-linecap="round"/>'
    )

    # 4. Lotus-carved collar with ruby & flanking emerald jewels
    parts.append(_lotus_collar_svg(0.0, -284.0, 28.0, 20.0, 32.0, central_col=RUBY, side_col=EMERALD))
    parts.append("</g>")
    return "".join(parts)


def _ankusha_svg(cx=0.0, cy=0.0, screen_deg=0.0, sc=1.0, glow=0.0):
    """Museum-grade Ankusha (sacred elephant goad) with carved ivory-and-gold shaft, braided
    crimson-gold silk grip wrap, lotus-carved jeweled collar, sculpted dual-tone metallic crescent
    hook & pointed rear spur, gold spine filigree, and warm-ivory edge specular glints.

    Local coords (matching ch.PROPS['ankusha']): grip at (0, 0), hook arch at (+46, -248), butt at (0, +130).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    gid = _uid("ank")
    parts = [f'<g class="fx-ankusha" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})" pointer-events="none">']
    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_iv" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="52%" stop-color="#e8dcc2"/>'
        f'<stop offset="100%" stop-color="#b8a684"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="38%" stop-color="{STEEL}"/>'
        f'<stop offset="82%" stop-color="{STEEL_D}"/>'
        f'<stop offset="100%" stop-color="{STEEL_DEEP}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # 1. Carved warm-ivory shaft + braided crimson-gold silk grip wrap + chased gold rings
    parts.append(
        f'<rect x="-9.5" y="-176" width="19" height="296" rx="6" fill="url(#{gid}_iv)" stroke="{INK}" stroke-width="7"/>'
        f'<line x1="-3.5" y1="-166" x2="-3.5" y2="110" stroke="{IVORY}" stroke-width="3.2" opacity="0.88"/>'
    )
    parts.append(_braided_silk_wrap_svg(-42.0, 48.0, 11.8, silk_col=CRIMSON, gold_col=GOLD, step=15.0))
    for idx_b, by in enumerate((-124, -52, 58, 108)):
        parts.append(_chased_ferrule_svg(by, 12.8, height=14.0, jewel=(idx_b in (0, 2)), jewel_col=EMERALD))
    parts.append(
        f'<path d="M-11 116 H11 L0 144 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
    )

    # 2. Rear pointed metallic spur with bevel highlight
    parts.append(
        f'<path d="M-4 -206 Q-44 -220 -54 -188 Q-28 -192 -6 -178 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="6.2" stroke-linejoin="round"/>'
        f'<path d="M-10 -202 Q-34 -208 -44 -192" fill="none" stroke="{IVORY}" stroke-width="3.0" opacity="0.92" stroke-linecap="round"/>'
    )

    # 3. Sculpted dual-tone metallic crescent goad hook + top finial spike + gold spine filigree
    parts.append(
        f'<path d="M-6 -176 Q-12 -246 44 -254 Q84 -248 76 -202 Q58 -226 36 -218 Q14 -204 10 -174 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="7.2" stroke-linejoin="round"/>'
        # Inner shadow bevel
        f'<path d="M10 -178 Q16 -206 38 -216 Q56 -222 70 -208 Q64 -232 36 -234 Q6 -230 2 -180 Z" '
        f'fill="{STEEL_D}" opacity="0.44" stroke="none"/>'
        # Engraved gold filigree ridge along outer arch
        f'<path d="M2 -208 Q10 -240 46 -244 Q64 -242 70 -224" fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<path d="M4 -216 Q16 -242 48 -245" fill="none" stroke="{IVORY}" stroke-width="3.2" opacity="0.94" stroke-linecap="round"/>'
        # Pointed vertical goad crown spike
        f'<path d="M-10 -216 L0 -276 L10 -216 Z" fill="url(#{gid}_st)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="-2.5" y1="-224" x2="-0.5" y2="-264" stroke="{IVORY}" stroke-width="2.8" opacity="0.94" stroke-linecap="round"/>'
    )

    # 4. Lotus-carved jeweled gold collar (ruby centerpiece + flanking emerald jewels)
    parts.append(_lotus_collar_svg(0.0, -174.0, 24.0, 18.0, 28.0, central_col=RUBY, side_col=EMERALD))

    parts.append("</g>")
    return "".join(parts)


def _hala_svg(cx=0.0, cy=0.0, screen_deg=0.0, sc=1.0, glow=0.0):
    """Museum-grade Hala (Balarama / Varahi sacred war-plough) with rosewood shaft, braided
    crimson-gold silk grip wrap, lotus-carved collar with emerald & ruby jewels, sculpted
    dual-tone metallic curved ploughshare blade, gold filigree inlay, and warm-ivory edge glints.

    Local coords (matching ch.PROPS['hala']): grip at (0, 0), plough arch at (-100, -270), butt at (0, +138).
    """
    cx, cy = _safe_num(cx), _safe_num(cy)
    screen_deg = _safe_num(screen_deg)
    s = max(0.02, _safe_num(sc, 1.0))
    gid = _uid("hal")
    parts = [f'<g class="fx-hala" transform="translate({cx:.1f} {cy:.1f}) rotate({screen_deg:.2f}) scale({s:.4f})" pointer-events="none">']
    parts.append(
        f'<defs>'
        f'<linearGradient id="{gid}_st" x1="0%" y1="0%" x2="100%" y2="50%">'
        f'<stop offset="0%" stop-color="{IVORY}"/>'
        f'<stop offset="34%" stop-color="{STEEL_L}"/>'
        f'<stop offset="68%" stop-color="{STEEL}"/>'
        f'<stop offset="100%" stop-color="{STEEL_D}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_wd" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{WOOD_HI}"/>'
        f'<stop offset="48%" stop-color="#7a4826"/>'
        f'<stop offset="100%" stop-color="{WOOD_DARK}"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    # 1. Carved rosewood shaft + braided crimson-gold silk grip wrap + chased gold ferrules
    parts.append(
        f'<rect x="-9.5" y="-268" width="19" height="394" rx="6" fill="url(#{gid}_wd)" stroke="{INK}" stroke-width="7.4"/>'
        f'<line x1="-3.5" y1="-258" x2="-3.5" y2="116" stroke="{WOOD_HI}" stroke-width="3.6" opacity="0.72"/>'
    )
    parts.append(_braided_silk_wrap_svg(-56.0, 52.0, 12.0, silk_col=CRIMSON, gold_col=GOLD, step=16.0))
    for idx_b, by in enumerate((-134, -66, 62, 112)):
        parts.append(_chased_ferrule_svg(by, 13.0, height=15.0, jewel=(idx_b in (0, 2)), jewel_col=RUBY))
    parts.append(
        f'<path d="M-11 122 H11 L0 156 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.4" stroke-linejoin="round"/>'
    )

    # 2. Sculpted dual-tone metallic curved ploughshare blade with central ridge & gold filigree
    parts.append(
        f'<path d="M-6 -266 Q-98 -278 -104 -192 Q-108 -146 -62 -114 L-50 -144 Q-74 -176 -62 -208 Q-40 -228 -6 -226 Z" '
        f'fill="url(#{gid}_st)" stroke="{INK}" stroke-width="7.8" stroke-linejoin="round"/>'
        # Inner shadow bevel along concave curve
        f'<path d="M-10 -228 Q-44 -228 -64 -206 Q-76 -176 -54 -146 L-64 -130 Q-86 -166 -78 -206 Q-62 -242 -10 -240 Z" '
        f'fill="{STEEL_D}" opacity="0.44" stroke="none"/>'
        # Engraved gold filigree spine along ploughshare arch
        f'<path d="M-18 -252 Q-76 -254 -84 -194 Q-86 -164 -66 -140" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
        # Warm-ivory outer cutting edge specular glint
        f'<path d="M-24 -260 Q-92 -264 -96 -192 Q-98 -154 -66 -124" fill="none" stroke="{IVORY}" stroke-width="4.2" opacity="0.94" stroke-linecap="round"/>'
    )

    # 3. Crown gold cap & lotus-carved collar with emerald & ruby jewels
    parts.append(
        f'<path d="M-14 -270 Q0 -294 14 -270 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
    )
    parts.append(_lotus_collar_svg(0.0, -244.0, 24.0, 19.0, 32.0, central_col=EMERALD, side_col=RUBY))

    parts.append("</g>")
    return "".join(parts)


def polearm_asset_svg(kind, cx=0.0, cy=0.0, screen_deg=0.0, sc=1.0, **kw):
    """Standalone museum-grade SVG renderer for any polearm in the v69.0.0 arsenal:
    'trishula', 'vel', 'parashu', 'shakti', 'shakti_spear', 'ankusha', 'hala', 'bhala'."""
    k = str(kind or "trishula").strip().lower().replace("-", "_").replace(" ", "_")
    if k in ("trishula", "trident", "trishula_d"):
        return _trishula_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("vel", "vel_spear"):
        return _vel_spear_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("parashu", "battle_axe", "axe"):
        return _parashu_polearm_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("shakti", "shakti_spear", "vahni_shakti"):
        return _shakti_spear_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("ankusha", "goad"):
        return _ankusha_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("hala", "plough"):
        return _hala_svg(cx, cy, screen_deg, sc, **kw)
    if k in ("bhala", "spear", "lance"):
        return _bhala_spear_svg(cx, cy, screen_deg, sc, **kw)
    raise ValueError(f"Unknown polearm kind '{kind}'. Choose from: trishula, vel, parashu, shakti_spear, ankusha, hala, bhala")


# Register museum-grade polearms into crayon_human.PROPS (exact local grip origin (0, 0))
def _prop_trishula_v69(_f):
    return _trishula_svg(0.0, 42.0, 0.0, 0.72, glow=0.22, ribbon_dir=(1.0, 0.35), flutter_phase=0.25)


def _prop_vel_v69(_f):
    return _vel_spear_svg(0.0, 0.0, 0.0, 0.94, glow=0.20, pennant_wave=0.25, blazing=False)


def _prop_parashu_v69(_f):
    return _parashu_polearm_svg(0.0, 0.0, 0.0, 1.0, glow=0.0, mirror=False)


def _prop_parashu_mirrored_v69(_f):
    return _parashu_polearm_svg(0.0, 0.0, 0.0, 1.0, glow=0.0, mirror=True)


def _prop_shakti_spear_v69(_f):
    return _shakti_spear_svg(0.0, 0.0, 0.0, 1.0, glow=0.35, flame_phase=0.25)


def _prop_ankusha_v69(_f):
    return _ankusha_svg(0.0, 0.0, 0.0, 1.0, glow=0.0)


def _prop_hala_v69(_f):
    return _hala_svg(0.0, 0.0, 0.0, 1.0, glow=0.0)


def _prop_bhala_v69(_f):
    return _bhala_spear_svg(0.0, 0.0, 0.0, 0.78, tassel_lag_deg=8.0, tip_glow=0.15)


ch.PROPS.update({
    "trishula": _prop_trishula_v69,
    "trishula_d": _prop_trishula_v69,
    "trident": _prop_trishula_v69,
    "vel": _prop_vel_v69,
    "parashu": _prop_parashu_v69,
    "parashu_mirrored": _prop_parashu_mirrored_v69,
    "shakti": _prop_shakti_spear_v69,
    "shakti_spear": _prop_shakti_spear_v69,
    "vahni_shakti": _prop_shakti_spear_v69,
    "ankusha": _prop_ankusha_v69,
    "hala": _prop_hala_v69,
    "bhala": _prop_bhala_v69,
})


# --------------------------------------------------------------------------- SPECIALIZED POLEARM FX HELPERS
def _spin_blur_disc_svg(cx, cy, radius, spin_deg, intensity, sc=1.0, theme="divine"):
    """Luminous circular motion-blur disc for 360° Trishula (divine blue-gold) or Vel (solar gold-orange) twirl."""
    inten = _clamp01(intensity)
    if inten <= 0.02:
        return ""
    r = float(radius)
    gid = _uid("sbd")
    c_pri = SOLAR_GOLD if theme == "solar" else DIVINE_BLUE
    c_sec = SOLAR_ORANGE if theme == "solar" else SOLAR_GOLD
    c_hi = GOLD_L if theme == "solar" else DIVINE_BLUE_L
    parts = [f'<g class="fx-spin-disc" opacity="{inten:.3f}" pointer-events="none">']

    parts.append(
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="30%" stop-color="{c_pri}" stop-opacity="0"/>'
        f'<stop offset="68%" stop-color="{c_pri}" stop-opacity="0.24"/>'
        f'<stop offset="86%" stop-color="{c_sec}" stop-opacity="0.38"/>'
        f'<stop offset="96%" stop-color="#f7edd8" stop-opacity="0.52"/>'
        f'<stop offset="100%" stop-color="{c_pri}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.08:.1f}" fill="url(#{gid})"/>'
    )

    def _ring_crescent(r_ring, start_deg, sweep_deg, half_w, col, op):
        pts = []
        steps = 18
        for i in range(steps):
            a = math.radians(start_deg + sweep_deg * (i / float(steps - 1)))
            pts.append((cx + r_ring * math.sin(a), cy - r_ring * math.cos(a)))
        d = _tapered_arc_path(pts, max_half_w=half_w, tail_pow=1.1)
        return f'<path d="{d}" fill="{col}" fill-opacity="{op:.3f}" stroke="none"/>'

    parts.append(_ring_crescent(r * 0.94, spin_deg - 155.0, 160.0, 21.0 * sc, c_pri, 0.76))
    parts.append(_ring_crescent(r * 0.90, spin_deg - 120.0, 122.0, 12.5 * sc, "#f7edd8", 0.80))
    parts.append(_ring_crescent(r * 0.80, spin_deg + 50.0, 136.0, 16.0 * sc, c_sec, 0.72))
    parts.append(_ring_crescent(r * 0.76, spin_deg + 80.0, 102.0, 8.5 * sc, GOLD_L, 0.76))
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.60:.1f}" fill="none" '
        f'stroke="{c_sec}" stroke-width="{3.6 * sc:.1f}" stroke-opacity="0.62" '
        f'stroke-dasharray="{62 * sc:.1f} {26 * sc:.1f} {30 * sc:.1f} {20 * sc:.1f}" '
        f'transform="rotate({spin_deg * 0.7:.1f} {cx:.1f} {cy:.1f})"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.02:.1f}" fill="none" '
        f'stroke="{c_hi}" stroke-width="{2.6 * sc:.1f}" stroke-opacity="0.70" '
        f'stroke-dasharray="{92 * sc:.1f} {38 * sc:.1f}" '
        f'transform="rotate({spin_deg:.1f} {cx:.1f} {cy:.1f})"/>'
    )

    for i in range(10):
        ang = math.radians(spin_deg - i * 36.0)
        rr = r * (0.86 + 0.18 * (i % 3) * 0.5)
        sx = cx + rr * math.sin(ang)
        sy = cy - rr * math.cos(ang)
        col = SOLAR_GOLD if i % 2 == 0 else c_hi
        sz = (4.5 + (i % 3) * 1.8) * sc
        parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sz:.1f}" fill="{col}" opacity="0.90"/>')

    parts.append("</g>")
    return "".join(parts)


def _earth_lightning_shockwave_svg(cx, gy, t, scale=1.0):
    """Radial blue-gold lightning shockwaves, cracking stone fissures & flying rock slabs
    for `trishula_earth_plant`."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    fade = (1.0 - u) ** 1.08
    exp = 1.0 - (1.0 - u) ** 2.35
    sc = float(scale)
    parts = ['<g class="fx-earth-lightning" pointer-events="none">']

    # 1. Radiant ground impact flash pool
    if u < 0.42:
        cf = 1.0 - u / 0.42
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{(82 + 125 * exp) * sc:.1f}" ry="{(22 + 30 * exp) * sc:.1f}" '
            f'fill="{DIVINE_BLUE}" opacity="{0.46 * cf:.3f}"/>'
            f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{(44 + 62 * exp) * sc:.1f}" ry="{(12 + 16 * exp) * sc:.1f}" '
            f'fill="#f7edd8" opacity="{0.84 * cf:.3f}"/>'
        )

    # 2. Concentric elliptical blue-gold ground shockwave rings
    rx1 = (58.0 + 340.0 * exp) * sc
    ry1 = rx1 * 0.22
    rx2 = (38.0 + 235.0 * (u ** 0.72)) * sc
    ry2 = rx2 * 0.21
    rx3 = (24.0 + 148.0 * (u ** 0.65)) * sc
    ry3 = rx3 * 0.20
    sw1 = max(2.4, (14.5 * (1.0 - 0.58 * u)) * sc)
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" fill="none" '
        f'stroke="{DIVINE_BLUE}" stroke-width="{sw1:.1f}" stroke-opacity="{0.92 * fade:.3f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" fill="none" '
        f'stroke="{SOLAR_GOLD}" stroke-width="{max(2.0, sw1 * 0.74):.1f}" stroke-opacity="{0.90 * fade:.3f}" '
        f'stroke-dasharray="{36 * sc:.1f} {14 * sc:.1f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{rx3:.1f}" ry="{ry3:.1f}" fill="none" '
        f'stroke="#f7edd8" stroke-width="{max(1.5, sw1 * 0.44):.1f}" stroke-opacity="{0.94 * fade:.3f}"/>'
    )

    # 3. Bold cracking stone fissures radiating across the earth
    crack_fade = min(1.0, u * 4.5) * (1.0 - max(0.0, (u - 0.76) / 0.24) * 0.30)
    crack_angles = (-172, -152, -128, -100, -68, -42, -16, 12, 36, 146, 168)
    for idx, deg in enumerate(crack_angles):
        rad = math.radians(deg)
        reach = (64.0 + (idx % 3) * 42.0) * min(1.0, u * 3.0) * sc
        x1 = cx + math.cos(rad) * reach
        y1 = gy + math.sin(rad) * reach * 0.26
        xm = cx + math.cos(rad + 0.17) * reach * 0.54
        ym = gy + math.sin(rad + 0.17) * reach * 0.14
        parts.append(
            f'<path d="M{cx:.1f} {gy:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="#1c1118" stroke-width="{max(3.2, 6.4 * sc):.1f}" stroke-opacity="{0.90 * crack_fade:.3f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{cx:.1f} {gy:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="{DIVINE_BLUE_L if idx % 2 == 0 else SOLAR_GOLD}" '
            f'stroke-width="{max(1.4, 2.6 * sc):.1f}" stroke-opacity="{0.84 * fade:.3f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    # 4. Tall, dramatic forked radial blue-gold lightning bolts arcing outward & skyward!
    bolt_angles = (-168, -148, -126, -104, -76, -52, -30, -10)
    for idx, deg in enumerate(bolt_angles):
        rad = math.radians(deg)
        length = (125.0 + (idx % 3) * 62.0) * (0.48 + 0.72 * exp) * sc
        ca, sa = math.cos(rad), math.sin(rad)
        nx, ny = -sa, ca
        pts = [(cx, gy - 6.0 * sc)]
        for k in range(1, 6):
            ku = k / 5.0
            zig = (18.0 if (k + idx) % 2 == 0 else -18.0) * (1.0 - 0.32 * ku) * sc
            pts.append((cx + ca * length * ku + nx * zig, gy - 6.0 * sc + sa * length * ku * 0.88 + ny * zig))
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"L{p[0]:.1f} {p[1]:.1f}" for p in pts[1:])
        col_outer = DIVINE_BLUE if idx % 2 == 0 else SOLAR_GOLD
        parts.append(
            f'<path d="{d}" fill="none" stroke="{col_outer}" stroke-width="{max(3.0, 7.2 * (1.0 - 0.42 * u) * sc):.1f}" '
            f'stroke-opacity="{0.92 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#f7edd8" stroke-width="{max(1.3, 2.8 * (1.0 - 0.42 * u) * sc):.1f}" '
            f'stroke-opacity="{0.96 * fade:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        if idx % 2 == 0:
            bp = pts[2]
            fx_end = bp[0] + (ca * 42.0 - sa * 24.0) * sc
            fy_end = bp[1] + (sa * 42.0 + ca * 24.0) * sc
            parts.append(
                f'<path d="M{bp[0]:.1f} {bp[1]:.1f} L{fx_end:.1f} {fy_end:.1f}" fill="none" '
                f'stroke="{SOLAR_GOLD}" stroke-width="{max(1.8, 3.6 * sc):.1f}" stroke-opacity="{0.82 * fade:.3f}" stroke-linecap="round"/>'
            )

    # 5. Bold angular cracking stone slabs erupting upward and outward
    for i in range(14):
        side = -1.0 if i % 2 == 0 else 1.0
        k = (i // 2 + 1) / 7.0
        dx = side * (28.0 + 188.0 * k * exp) * sc
        arc_h = (68.0 + 122.0 * (1.0 - k * 0.42)) * math.sin(math.pi * min(1.0, u * 1.12)) * sc
        rx_p = cx + dx
        ry_p = gy - arc_h
        sz = (8.2 + (i % 3) * 4.5) * sc * (1.0 - 0.20 * u)
        rot = side * (u * 270.0 + i * 43.0)
        parts.append(
            f'<polygon points="0,{-sz:.1f} {sz * 0.96:.1f},{sz * 0.25:.1f} {sz * 0.35:.1f},{sz * 0.90:.1f} {-sz * 0.85:.1f},{sz * 0.58:.1f}" '
            f'transform="translate({rx_p:.1f} {ry_p:.1f}) rotate({rot:.1f})" '
            f'fill="#6b503e" stroke="{INK}" stroke-width="{max(1.5, 2.5 * sc):.1f}" opacity="{fade:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _vel_flight_streak_svg(x0, y0, x1, y1, flight_u, sc=1.0):
    """Blazing golden spear-flight plasma cone & trailing solar sparks for `vel_javelin_throw`."""
    fade = max(0.0, 1.0 - max(0.0, flight_u - 0.78) / 0.22)
    if fade <= 0.02:
        return ""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux

    pts = [(x0 + dx * (i / 7.0), y0 + dy * (i / 7.0)) for i in range(8)]
    d_outer = _tapered_arc_path(pts, max_half_w=32.0 * sc, tail_pow=1.12)
    d_mid = _tapered_arc_path(pts[1:], max_half_w=20.0 * sc, tail_pow=1.08)
    d_inner = _tapered_arc_path(pts[2:], max_half_w=10.5 * sc, tail_pow=1.0)

    parts = [f'<g class="fx-vel-streak" opacity="{fade:.3f}" pointer-events="none">']
    parts.append(
        f'<path d="{d_outer}" fill="{SOLAR_ORANGE}" fill-opacity="0.52"/>'
        f'<path d="{d_mid}" fill="{SOLAR_GOLD}" fill-opacity="0.72"/>'
        f'<path d="{d_inner}" fill="#f7edd8" fill-opacity="0.92"/>'
    )
    for off in (-22.0, -10.5, 10.5, 22.0):
        px0 = x0 + dx * 0.16 + nx * off * sc
        py0 = y0 + dy * 0.16 + ny * off * sc
        px1 = x1 + ux * 22.0 * sc + nx * (off * 0.30) * sc
        py1 = y1 + uy * 22.0 * sc + ny * (off * 0.30) * sc
        col = "#f7edd8" if abs(off) < 12 else SOLAR_GOLD
        parts.append(
            f'<line x1="{px0:.1f}" y1="{py0:.1f}" x2="{px1:.1f}" y2="{py1:.1f}" '
            f'stroke="{col}" stroke-width="{max(1.4, 2.8 * sc):.1f}" stroke-linecap="round" opacity="0.82"/>'
        )
    for i in range(10):
        eu = 0.12 + 0.78 * (i / 9.0)
        lat = (18.0 if i % 2 == 0 else -18.0) * (1.0 - eu * 0.45) * sc
        ex = x0 + dx * eu + nx * lat
        ey = y0 + dy * eu + ny * lat
        parts.append(
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{(3.0 + (i % 3) * 1.5) * sc:.1f}" '
            f'fill="{SOLAR_GOLD if i % 2 == 0 else "#f7edd8"}" opacity="0.92"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _pierced_air_ring_svg(cx, cy, facing, t, scale=1.0):
    """3D-foreshortened pierced-air sonic shockwave ring + Mach air cone for `bhala_sweep_thrust`."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    fd = 1.0 if facing >= 0 else -1.0
    fade = (1.0 - u) ** 1.12
    exp = 1.0 - (1.0 - u) ** 2.2
    sc = float(scale)

    parts = [f'<g class="fx-pierced-air" opacity="{fade:.3f}" pointer-events="none">']

    ry1 = (30.0 + 114.0 * exp) * sc
    rx1 = ry1 * 0.28
    cx1 = cx - fd * (22.0 + 38.0 * u) * sc
    sw1 = max(2.4, (11.5 * (1.0 - 0.56 * u)) * sc)

    ry2 = (18.0 + 68.0 * (u ** 0.78)) * sc
    rx2 = ry2 * 0.28
    cx2 = cx - fd * (52.0 + 58.0 * u) * sc

    parts.append(
        f'<ellipse cx="{cx1:.1f}" cy="{cy:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" fill="none" '
        f'stroke="{DIVINE_BLUE}" stroke-width="{sw1 * 1.15:.1f}" stroke-opacity="0.88"/>'
        f'<ellipse cx="{cx1:.1f}" cy="{cy:.1f}" rx="{rx1 * 0.92:.1f}" ry="{ry1 * 0.92:.1f}" fill="none" '
        f'stroke="#f7edd8" stroke-width="{max(1.8, sw1 * 0.52):.1f}" stroke-opacity="0.96"/>'
        f'<ellipse cx="{cx2:.1f}" cy="{cy:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" fill="none" '
        f'stroke="{SOLAR_GOLD}" stroke-width="{max(1.8, sw1 * 0.62):.1f}" stroke-opacity="0.82" '
        f'stroke-dasharray="{20 * sc:.1f} {10 * sc:.1f}"/>'
    )

    tip_x = cx + fd * 14.0 * sc
    for sg in (-1.0, 1.0):
        bx = tip_x - fd * (115.0 + 95.0 * exp) * sc
        by = cy + sg * (32.0 + 74.0 * exp) * sc
        parts.append(
            f'<line x1="{tip_x:.1f}" y1="{cy:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="#f7edd8" stroke-width="{max(1.6, 3.8 * (1.0 - 0.45 * u) * sc):.1f}" '
            f'stroke-linecap="round" stroke-opacity="0.90"/>'
            f'<line x1="{tip_x - fd * 18 * sc:.1f}" y1="{cy + sg * 7 * sc:.1f}" '
            f'x2="{bx - fd * 28 * sc:.1f}" y2="{by + sg * 14 * sc:.1f}" '
            f'stroke="{DIVINE_BLUE_L}" stroke-width="{max(1.3, 2.4 * sc):.1f}" '
            f'stroke-linecap="round" stroke-opacity="0.72"/>'
        )

    if u < 0.40:
        cf = 1.0 - u / 0.40
        parts.append(
            f'<circle cx="{tip_x:.1f}" cy="{cy:.1f}" r="{(24.0 + 30.0 * exp) * sc:.1f}" '
            f'fill="{DIVINE_BLUE_L}" opacity="{0.68 * cf:.3f}"/>'
            f'<circle cx="{tip_x:.1f}" cy="{cy:.1f}" r="{14.0 * sc:.1f}" fill="#f7edd8" opacity="{0.94 * cf:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


# --------------------------------------------------------------------------- STATE BUILDER
def _make_polearm_state(
    move, phase, facing, stage, arms, legs,
    dx=0.0, hip_h=520.0, jump_dy=0.0,
    tilt=0.0, lean=0.0, head_tilt=0.0, squash_amt=0.0,
    expression="stern", mouth="stern", brow_dy=0.0, eye_pop=None, gaze=None,
    hair_sway=0.0, cloth_sway=0.0, pallu_sway=0.0,
    near_arm_angles=(0.0, 10.0), far_arm_angles=(0.0, 10.0),
    hand_near_design=None, hand_far_design=None,
    weapon_spec=None, fx_spec=None, view="side",
):
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)
    sx, sy = anim.squash_stretch(squash_amt, max_delta=0.11)
    dy_ground = (540.0 - float(hip_h)) + float(jump_dy)
    if hand_near_design is None:
        _, _, _, hand_near_design = side_arm_joints_v9("near", fd, near_arm_angles[0], near_arm_angles[1])
    if hand_far_design is None:
        _, _, _, hand_far_design = side_arm_joints_v9("far", fd, far_arm_angles[0], far_arm_angles[1])
    return dict(
        move=move,
        view=nv,
        phase=round(float(phase), 4),
        t=round(float(phase), 4),
        facing=fd,
        stage=stage,
        arms=arms,
        legs=legs,
        dx=round(fd * float(dx), 2),
        dy=round(dy_ground, 2),
        hip_h=round(float(hip_h), 2),
        tilt=round(fd * float(tilt), 2),
        lean=round(fd * float(lean), 2),
        head_tilt=round(fd * float(head_tilt), 2),
        squash_x=sx,
        squash_y=sy,
        expression=expression,
        mouth=mouth,
        brow_dy=round(float(brow_dy), 2),
        eye_pop=eye_pop,
        gaze=gaze if gaze is not None else ((0.0, 0.0) if nv == "front" else (fd * 5.0, 0.0)),
        hair_sway=round(fd * float(hair_sway), 2),
        cloth_sway=round(fd * float(cloth_sway), 2),
        pallu_sway=round(fd * float(pallu_sway), 2),
        neck_sway=round(fd * float(cloth_sway) * 0.45, 2),
        jewel_sway=round(fd * float(hair_sway) * 0.75, 2),
        hand_near_design=hand_near_design,
        hand_far_design=hand_far_design,
        weapon_spec=weapon_spec or {},
        fx_spec=fx_spec or {},
    )


def _solve_front_or_tq_arms(view, fd, p_left, p_right, hand_l="fist", hand_r="fist",
                            sw_base=154.0, elbow_out_l=True, elbow_out_r=True):
    """Build front-view or 3/4-view Arm list + exact fist-center design coordinates."""
    if view == "three_quarter":
        sw_l = sw_base * (0.72 if -1 == fd else 0.94) - 6.0
        sw_r = sw_base * (0.72 if 1 == fd else 0.94) - 6.0
    else:
        sw_l = sw_base
        sw_r = sw_base
    ul_a, fl_a = front_arm_ik("L", p_left[0], p_left[1], sw=sw_l, elbow_out=elbow_out_l)
    ur_a, fr_a = front_arm_ik("R", p_right[0], p_right[1], sw=sw_r, elbow_out=elbow_out_r)
    _, _, _, f_l = front_arm_joints("L", ul_a, fl_a, sw=sw_l)
    _, _, _, f_r = front_arm_joints("R", ur_a, fr_a, sw=sw_r)
    arm_l = Arm("L", ul_a, fl_a, hand=hand_l, back=(view == "three_quarter" and fd < 0))
    arm_r = Arm("R", ur_a, fr_a, hand=hand_r, back=(view == "three_quarter" and fd > 0))
    arms = [arm_l, arm_r]
    # Convention: near = R (dominant weapon hand), far = L (guide hand)
    return arms, f_r, f_l, (ur_a, fr_a), (ul_a, fl_a)


# --------------------------------------------------------------------------- 6 POLEARM & SPEAR TECHNIQUES
def trishula_spin_flourish(phase, facing=1, view="side"):
    """Shiva/Durga continuous 360° two-handed staff twirl with circular golden-blue
    motion-blur disc, flowing damaru ribbons, and dramatic planted hero stop!"""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        # Front / 3-4 view: Heroic wide warrior stance twirling the Trishula in the frontal plane,
        # then planting it boldly upright at the warrior's right flank with radiant star glint!
        keys = [
            (0.00, dict(cx=60,  cy=1120, ang=28,   gr=-85, gl=85,  lt=20, ls=4, rt=20, rs=4, tilt=-3, lean=0, ht=0,  sq=0.00,  hair=3,   cloth=3,   expr="stern", mouth="stern")),
            (0.16, dict(cx=40,  cy=1090, ang=82,   gr=-66, gl=66,  lt=28, ls=6, rt=28, rs=6, tilt=-6, lean=-2, ht=-2, sq=-0.05, hair=10,  cloth=9,   expr="stern", mouth="mm"),    "in"),
            (0.44, dict(cx=25,  cy=1075, ang=236,  gr=-56, gl=56,  lt=34, ls=8, rt=34, rs=8, tilt=5,  lean=2,  ht=1,  sq=0.04,  hair=-16, cloth=-15, expr="angry", mouth="grit"),  "linear"),
            (0.68, dict(cx=85,  cy=1100, ang=368,  gr=-60, gl=70,  lt=36, ls=8, rt=36, rs=8, tilt=6,  lean=2,  ht=0,  sq=0.03,  hair=-18, cloth=-18, expr="angry", mouth="ah"),    "out"),
            (0.78, dict(cx=178, cy=1295, ang=362,  gr=8,   gl=155, lt=38, ls=8, rt=34, rs=6, tilt=3,  lean=1,  ht=-1, sq=-0.08, hair=-14, cloth=-12, expr="stern", mouth="grit"),  "in3"),
            (1.00, dict(cx=182, cy=1315, ang=360,  gr=26,  gl=178, lt=26, ls=5, rt=24, rs=5, tilt=1,  lean=0,  ht=-2, sq=0.00,  hair=-3,  cloth=-3,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        stage = (
            "coil" if u < 0.18 else
            "spin" if u < 0.74 else
            "plant_stop" if u < 0.88 else "hero_hold"
        )
        legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
        shaft_cx = DESIGN_HEAD_X + fd * k["cx"] * (0.95 if nv == "front" else 1.08)
        shaft_cy = k["cy"]
        if u >= 0.76:
            ground_design_y = DESIGN_GROUND_Y - (540.0 - hip_h)
            shaft_cy = ground_design_y - TRISHULA_BUTT_LEN * math.cos(math.radians(k["ang"]))
        p_r = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gr"])
        p_l = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gl"])
        # Keep right hand on right side / left hand on left side cleanly
        if p_l[0] > p_r[0] and u < 0.74:
            p_l, p_r = p_r, p_l
        arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r)

        spin_disc_int = math.sin(math.pi * _clamp01((u - 0.16) / 0.58)) ** 0.75 if 0.16 <= u <= 0.74 else 0.0
        plant_u = _clamp01((u - 0.76) / 0.24) if u >= 0.76 else -1.0
        tip_glint = math.sin(math.pi * _clamp01((u - 0.78) / 0.22)) if u >= 0.78 else 0.0
        ang_rad = math.radians(fd * k["ang"])
        rib_dir = (-fd * math.cos(ang_rad), -math.sin(ang_rad)) if 0.16 <= u <= 0.74 else (-fd * 0.88, 0.36)

        weapon_spec = dict(
            kind="trishula",
            center_design=(shaft_cx, shaft_cy),
            angle_deg=k["ang"],
            glow=0.40 + 0.56 * spin_disc_int + 0.50 * tip_glint,
            ribbon_dir=rib_dir,
            flutter_phase=u * 2.4,
            ribbon_speed=1.0 if 0.16 <= u <= 0.74 else 0.45,
            ribbon_spiral=1.0 * fd if 0.16 <= u <= 0.74 else 0.15 * fd,
            tip_glint=tip_glint,
            prong_lightning=0.0,
            grip_near=True,
            grip_far=True,
        )
        fx = dict(
            spin_disc_intensity=spin_disc_int,
            spin_disc_deg=fd * k["ang"],
            plant_dust_u=plant_u,
            plant_ring_u=_clamp01((u - 0.76) / 0.22) if u >= 0.76 else -1.0,
            speed_lines_intensity=0.42 * spin_disc_int,
            speed_lines_mode="radial",
        )
        return _make_polearm_state(
            "trishula_spin_flourish", u, fd, stage, arms, legs,
            dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=4.5 if stage in ("spin", "plant_stop") else 2.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
            near_arm_angles=ang_n, far_arm_angles=ang_f,
            hand_near_design=hn, hand_far_design=hf,
            weapon_spec=weapon_spec, fx_spec=fx, view=nv,
        )

    # SIDE VIEW (refined v9 two-handed grip alignment!)
    keys = [
        (0.00, dict(cx=120, cy=1140, ang=32,   gn=-95,  gf=95,  f_dx=92,  b_dx=-96,  hip=510, dx=0,   tilt=4,   lean=2,  ht=-2, sq=0.00,  fl=0.0,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.16, dict(cx=148, cy=1115, ang=76,   gn=-68,  gf=68,  f_dx=118, b_dx=-118, hip=482, dx=-16, tilt=-6,  lean=-3, ht=-4, sq=-0.05, fl=0.0,  hair=10,  cloth=9,   expr="stern", mouth="mm"),    "in"),
        (0.44, dict(cx=165, cy=1090, ang=234,  gn=-52,  gf=52,  f_dx=148, b_dx=-136, hip=476, dx=24,  tilt=8,   lean=4,  ht=1,  sq=0.04,  fl=0.08, hair=-18, cloth=-16, expr="angry", mouth="grit"),  "linear"),
        (0.68, dict(cx=175, cy=1110, ang=368,  gn=-64,  gf=74,  f_dx=168, b_dx=-145, hip=470, dx=52,  tilt=10,  lean=5,  ht=0,  sq=0.03,  fl=0.14, hair=-22, cloth=-20, expr="angry", mouth="ah"),    "out"),
        (0.78, dict(cx=205, cy=1290, ang=364,  gn=-8,   gf=165, f_dx=185, b_dx=-148, hip=456, dx=68,  tilt=6,   lean=3,  ht=-2, sq=-0.08, fl=0.0,  hair=-16, cloth=-14, expr="stern", mouth="grit"),  "in3"),
        (0.90, dict(cx=205, cy=1315, ang=363,  gn=24,   gf=185, f_dx=174, b_dx=-142, hip=484, dx=68,  tilt=2,   lean=1,  ht=-3, sq=0.015, fl=0.0,  hair=-6,  cloth=-5,  expr="stern", mouth="stern"), "out"),
        (1.00, dict(cx=205, cy=1322, ang=363,  gn=28,   gf=188, f_dx=170, b_dx=-140, hip=492, dx=68,  tilt=1,   lean=0,  ht=-3, sq=0.00,  fl=0.0,  hair=-2,  cloth=-2,  expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    stage = (
        "coil" if u < 0.18 else
        "spin" if u < 0.74 else
        "plant_stop" if u < 0.88 else "hero_hold"
    )

    shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
    shaft_cy = k["cy"]
    if u >= 0.76:
        ground_design_y = DESIGN_GROUND_Y - (540.0 - k["hip"])
        shaft_cy = ground_design_y - TRISHULA_BUTT_LEN * math.cos(math.radians(k["ang"]))

    p_near = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gn"])
    p_far = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gf"])
    u_n, f_n = side_arm_ik("near", fd, p_near[0], p_near[1])
    u_f, f_f = side_arm_ik("far", fd, p_far[0], p_far[1])

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"],
        back_foot=12 if 0.45 <= u <= 0.88 else 0,
    )

    spin_disc_int = math.sin(math.pi * _clamp01((u - 0.16) / 0.58)) ** 0.75 if 0.16 <= u <= 0.74 else 0.0
    plant_u = _clamp01((u - 0.76) / 0.24) if u >= 0.76 else -1.0
    tip_glint = math.sin(math.pi * _clamp01((u - 0.78) / 0.22)) if u >= 0.78 else 0.0

    ang_rad = math.radians(fd * k["ang"])
    if 0.16 <= u <= 0.74:
        rib_dx, rib_dy, rib_spd, rib_sp = -fd * math.cos(ang_rad), -math.sin(ang_rad), 1.0, 1.0 * fd
    else:
        rib_dx, rib_dy, rib_spd, rib_sp = -fd * 0.94, 0.34, 0.42, 0.15 * fd

    weapon_spec = dict(
        kind="trishula",
        center_design=(shaft_cx, shaft_cy),
        angle_deg=k["ang"],
        glow=0.38 + 0.56 * spin_disc_int + 0.48 * tip_glint,
        ribbon_dir=(rib_dx, rib_dy),
        flutter_phase=u * 2.4,
        ribbon_speed=rib_spd,
        ribbon_spiral=rib_sp,
        tip_glint=tip_glint,
        prong_lightning=0.0,
        grip_near=True,
        grip_far=True,
    )
    fx = dict(
        spin_disc_intensity=spin_disc_int,
        spin_disc_deg=fd * k["ang"],
        plant_dust_u=plant_u,
        plant_ring_u=_clamp01((u - 0.76) / 0.22) if u >= 0.76 else -1.0,
        speed_lines_intensity=0.40 * spin_disc_int,
        speed_lines_mode="radial",
    )

    return _make_polearm_state(
        "trishula_spin_flourish", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.5 if stage in ("spin", "plant_stop") else 2.0,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


def trishula_earth_plant(phase, facing=1, view="side"):
    """Raising the Trishula high overhead -> driving the shaft down into the earth
    with radial blue-gold lightning shockwaves, cracking stone, wide warrior stance & cloth!"""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        # Front / 3-4 view: Overhead Trishula ground-slam with radiating shockwave & wide warrior stance!
        keys = [
            (0.00, dict(cx=135, cy=1240, ang=6,   gr=-10,  gl=155, lt=22, ls=5, rt=22, rs=5, jdy=0,   tilt=0,  lean=0,  ht=0,  sq=0.00,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.24, dict(cx=35,  cy=845,  ang=-8,  gr=-185, gl=-10, lt=30, ls=6, rt=30, rs=6, jdy=-24, tilt=-4, lean=-2, ht=-6, sq=0.075,  hair=14,  cloth=14,  expr="angry", mouth="mm"),    "in"),
            (0.34, dict(cx=24,  cy=790,  ang=-5,  gr=-205, gl=-35, lt=32, ls=7, rt=32, rs=7, jdy=-36, tilt=-5, lean=-3, ht=-8, sq=0.09,   hair=18,  cloth=18,  expr="angry", mouth="grit"),  "out"),
            (0.46, dict(cx=148, cy=1120, ang=4,   gr=-80,  gl=95,  lt=40, ls=9, rt=40, rs=9, jdy=-6,  tilt=-4, lean=-2, ht=0,  sq=0.055,  hair=-18, cloth=-20, expr="angry", mouth="ah"),    "in3"),
            (0.54, dict(cx=194, cy=1295, ang=2,   gr=0,    gl=178, lt=46, ls=11, rt=46, rs=11, jdy=0, tilt=-5, lean=-2, ht=1,  sq=-0.10,  hair=-28, cloth=-28, expr="angry", mouth="grit"),  "in"),
            (0.76, dict(cx=194, cy=1295, ang=2,   gr=14,   gl=186, lt=42, ls=10, rt=42, rs=10, jdy=0, tilt=-4, lean=-2, ht=0,  sq=-0.035, hair=-22, cloth=-24, expr="angry", mouth="grit"),  "out"),
            (1.00, dict(cx=190, cy=1305, ang=1,   gr=26,   gl=194, lt=32, ls=7, rt=32, rs=7, jdy=0,   tilt=-2, lean=-1, ht=-1, sq=0.00,   hair=-10, cloth=-12, expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        stage = (
            "raise_overhead" if u < 0.34 else
            "drive_down" if u < 0.52 else
            "earth_impact" if u < 0.82 else "grounded_hold"
        )
        legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
        shaft_cx = DESIGN_HEAD_X + fd * k["cx"] * (1.0 if nv == "front" else 1.18)
        shaft_cy = k["cy"]
        eff_ang = k["ang"] - (k["tilt"] * 0.85 if u >= 0.48 else 0.0)
        if u >= 0.52:
            ground_design_y = DESIGN_GROUND_Y - (540.0 - hip_h) + 14.0
            shaft_cy = ground_design_y - TRISHULA_BUTT_LEN * math.cos(math.radians(eff_ang))

        p_r = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gr"])
        p_l = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gl"])
        arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r, elbow_out_l=True, elbow_out_r=True)

        slam_u = _clamp01((u - 0.52) / 0.46) if u >= 0.52 else -1.0
        drive_smear = math.sin(math.pi * _clamp01((u - 0.34) / 0.22)) if 0.34 <= u <= 0.56 else 0.0
        charge_glow = _clamp01((u - 0.14) / 0.22) if u < 0.52 else max(0.50, 1.0 - max(0.0, slam_u) * 0.40)
        rib_dir = (-fd * 0.28, -0.96) if 0.34 <= u < 0.52 else ((-fd * 0.94, -0.32) if u >= 0.52 else (-fd * 0.76, 0.64))

        weapon_spec = dict(
            kind="trishula",
            center_design=(shaft_cx, shaft_cy),
            angle_deg=eff_ang,
            glow=charge_glow,
            ribbon_dir=rib_dir,
            flutter_phase=u * 3.2,
            ribbon_speed=1.0 if u >= 0.34 else 0.55,
            ribbon_spiral=0.22 * fd,
            tip_glint=0.95 * (1.0 - slam_u * 0.40) if u >= 0.52 else 0.45 * charge_glow,
            prong_lightning=(0.98 * (1.0 - slam_u * 0.48) if u >= 0.52 else (0.58 * charge_glow if u >= 0.22 else 0.0)),
            grip_near=True,
            grip_far=True,
        )
        fx = dict(
            earth_lightning_u=slam_u,
            earth_impact_u=_clamp01((u - 0.52) / 0.26) if 0.52 <= u <= 0.78 else -1.0,
            vertical_drive_smear=drive_smear,
            speed_lines_intensity=(0.66 * drive_smear if drive_smear > 0.05 else (0.48 * (1.0 - slam_u) if 0.0 <= slam_u < 0.44 else 0.0)),
            speed_lines_mode="radial",
            camera_shake=(15.0 * (1.0 - slam_u / 0.32) if 0.0 <= slam_u <= 0.32 else 0.0),
        )
        return _make_polearm_state(
            "trishula_earth_plant", u, fd, stage, arms, legs,
            dx=0.0, hip_h=hip_h, jump_dy=k["jdy"],
            tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.5 if stage in ("drive_down", "earth_impact") else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.48,
            near_arm_angles=ang_n, far_arm_angles=ang_f,
            hand_near_design=hn, hand_far_design=hf,
            weapon_spec=weapon_spec, fx_spec=fx, view=nv,
        )

    # SIDE VIEW
    keys = [
        (0.00, dict(cx=145, cy=1250, ang=10,  gn=-20,  gf=155, f_dx=96,  b_dx=-98,  hip=510, dx=0,   jdy=0,   tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.20, dict(cx=98,  cy=940,  ang=-6,  gn=-215, gf=-30, f_dx=72,  b_dx=-118, hip=504, dx=-18, jdy=-18, tilt=-10, lean=-5, ht=-8,  sq=0.06,   fl=0.22, hair=14,  cloth=14,  expr="stern", mouth="mm"),    "in"),
        (0.32, dict(cx=92,  cy=860,  ang=-9,  gn=-240, gf=-55, f_dx=56,  b_dx=-126, hip=502, dx=-24, jdy=-32, tilt=-13, lean=-7, ht=-11, sq=0.085,  fl=0.28, hair=18,  cloth=18,  expr="angry", mouth="grit"),  "out"),
        (0.46, dict(cx=185, cy=1140, ang=5,   gn=-95,  gf=90,  f_dx=175, b_dx=-142, hip=456, dx=52,  jdy=-4,  tilt=12,  lean=6,  ht=2,   sq=0.055,  fl=0.06, hair=-20, cloth=-20, expr="angry", mouth="ah"),    "in3"),
        (0.54, dict(cx=242, cy=1305, ang=3,   gn=-10,  gf=175, f_dx=210, b_dx=-168, hip=422, dx=84,  jdy=0,   tilt=16,  lean=7,  ht=3,   sq=-0.10,  fl=0.0,  hair=-30, cloth=-28, expr="angry", mouth="grit"),  "in"),
        (0.76, dict(cx=242, cy=1305, ang=3,   gn=4,    gf=182, f_dx=202, b_dx=-162, hip=438, dx=82,  jdy=0,   tilt=12,  lean=5,  ht=1,   sq=-0.035, fl=0.0,  hair=-24, cloth=-26, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(cx=214, cy=1305, ang=2,   gn=22,   gf=192, f_dx=184, b_dx=-148, hip=472, dx=78,  jdy=0,   tilt=6,   lean=2,  ht=-2,  sq=0.00,   fl=0.0,  hair=-12, cloth=-14, expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    stage = (
        "raise_overhead" if u < 0.34 else
        "drive_down" if u < 0.52 else
        "earth_impact" if u < 0.82 else "grounded_hold"
    )

    shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
    shaft_cy = k["cy"]
    eff_ang = k["ang"] - (k["tilt"] * 0.92 if u >= 0.48 else 0.0)
    if u >= 0.52:
        ground_design_y = DESIGN_GROUND_Y - (540.0 - k["hip"]) + 16.0
        shaft_cy = ground_design_y - TRISHULA_BUTT_LEN * math.cos(math.radians(eff_ang))

    p_near = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gn"])
    p_far = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gf"])
    u_n, f_n = side_arm_ik("near", fd, p_near[0], p_near[1])
    u_f, f_f = side_arm_ik("far", fd, p_far[0], p_far[1])

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"],
        back_foot=16 if 0.48 <= u <= 0.86 else 0,
    )

    slam_u = _clamp01((u - 0.52) / 0.46) if u >= 0.52 else -1.0
    drive_smear = math.sin(math.pi * _clamp01((u - 0.34) / 0.22)) if 0.34 <= u <= 0.56 else 0.0
    charge_glow = _clamp01((u - 0.14) / 0.22) if u < 0.52 else max(0.45, 1.0 - max(0.0, slam_u) * 0.45)

    if 0.34 <= u < 0.52:
        rib_dir, rib_spd = (-fd * 0.26, -0.96), 1.0
    elif u >= 0.52:
        rib_dir, rib_spd = (-fd * 0.96, -0.26), 1.0 * (1.0 - 0.40 * slam_u)
    else:
        rib_dir, rib_spd = (-fd * 0.72, 0.68), 0.55

    weapon_spec = dict(
        kind="trishula",
        center_design=(shaft_cx, shaft_cy),
        angle_deg=eff_ang,
        glow=charge_glow,
        ribbon_dir=rib_dir,
        flutter_phase=u * 3.2,
        ribbon_speed=rib_spd,
        ribbon_spiral=0.18 * fd,
        tip_glint=0.92 * (1.0 - slam_u * 0.45) if u >= 0.52 else 0.42 * charge_glow,
        prong_lightning=(0.95 * (1.0 - slam_u * 0.55) if u >= 0.52 else (0.55 * charge_glow if u >= 0.22 else 0.0)),
        grip_near=True,
        grip_far=True,
    )
    fx = dict(
        earth_lightning_u=slam_u,
        earth_impact_u=_clamp01((u - 0.52) / 0.26) if 0.52 <= u <= 0.78 else -1.0,
        vertical_drive_smear=drive_smear,
        speed_lines_intensity=(0.62 * drive_smear if drive_smear > 0.05 else (0.42 * (1.0 - slam_u) if 0.0 <= slam_u < 0.42 else 0.0)),
        speed_lines_mode="radial",
        camera_shake=(15.0 * (1.0 - slam_u / 0.32) if 0.0 <= slam_u <= 0.32 else 0.0),
    )

    return _make_polearm_state(
        "trishula_earth_plant", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.5 if stage in ("drive_down", "earth_impact") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.48,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


def trishula_forward_thrust(phase, facing=1, view="side"):
    """Explosive two-handed Trishula forward thrust — in front/3-4 view, dramatically
    foreshortened trident prongs expand toward the viewer with concentric divine energy rings!"""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        keys = [
            (0.00, dict(rx=185, ry=1160, fx=25,  fy=1095, tz=0.12, roll=-12, lt=24, ls=5, rt=26, rs=6, tilt=-4, lean=-2, ht=-2, sq=-0.02, hair=4,   cloth=4,   expr="stern", mouth="stern")),
            (0.26, dict(rx=245, ry=1135, fx=65,  fy=1075, tz=0.06, roll=-18, lt=34, ls=8, rt=38, rs=9, tilt=-9, lean=-4, ht=-4, sq=-0.08, hair=14,  cloth=14,  expr="angry", mouth="mm"),    "in"),
            (0.46, dict(rx=176, ry=1210, fx=-82, fy=1172, tz=0.82, roll=-8,  lt=42, ls=10, rt=40, rs=9, tilt=5, lean=2,  ht=0,  sq=0.08,  hair=-22, cloth=-20, expr="angry", mouth="ah"),    "in3"),
            (0.62, dict(rx=168, ry=1216, fx=-104, fy=1182, tz=1.00, roll=-10, lt=44, ls=11, rt=42, rs=10, tilt=6, lean=3, ht=1,  sq=-0.06, hair=-26, cloth=-24, expr="angry", mouth="grit"),  "out"),
            (0.84, dict(rx=165, ry=1138, fx=18,  fy=1088, tz=0.45, roll=-4,  lt=32, ls=7, rt=32, rs=7, tilt=3,  lean=1,  ht=0,  sq=0.01,  hair=-10, cloth=-10, expr="stern", mouth="stern"), "inout"),
            (1.00, dict(rx=182, ry=1156, fx=28,  fy=1098, tz=0.18, roll=-10, lt=24, ls=5, rt=26, rs=6, tilt=0,  lean=0,  ht=-1, sq=0.00,  hair=-3,  cloth=-3,  expr="stern", mouth="stern"), "out"),
        ]
        k = _kf_dict(keys, u)
        stage = (
            "chamber" if u < 0.30 else
            "thrust_surge" if u < 0.52 else
            "prong_expansion" if u < 0.78 else "recover"
        )
        legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
        x_scale = 1.0 if nv == "front" else 1.25
        p_r = (DESIGN_HEAD_X + fd * k["rx"] * x_scale, k["ry"])
        p_l = (DESIGN_HEAD_X + fd * k["fx"] * x_scale, k["fy"])
        arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r, elbow_out_l=True, elbow_out_r=True)

        ring_u = _clamp01((u - 0.38) / 0.44) if 0.38 <= u <= 0.84 else -1.0
        weapon_spec = dict(
            kind="trishula_foreshortened",
            rear_design=hn,
            front_design=hf,
            thrust_z=k["tz"],
            roll_deg=fd * k["roll"],
            glow=0.48 + 0.52 * k["tz"],
            flutter_phase=u * 3.4,
            prong_lightning=0.92 * k["tz"],
            energy_ring_u=ring_u,
            grip_near=True,
            grip_far=True,
        )
        fx = dict(
            speed_lines_intensity=(0.76 * k["tz"] if u >= 0.36 else 0.0),
            speed_lines_mode="radial",
            camera_shake=(10.0 * (1.0 - abs(u - 0.56) / 0.16) if 0.42 <= u <= 0.70 else 0.0),
        )
        return _make_polearm_state(
            "trishula_forward_thrust", u, fd, stage, arms, legs,
            dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.5 if stage in ("thrust_surge", "prong_expansion") else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
            near_arm_angles=ang_n, far_arm_angles=ang_f,
            hand_near_design=hn, hand_far_design=hf,
            weapon_spec=weapon_spec, fx_spec=fx, view=nv,
        )

    # SIDE VIEW: Crisp two-handed horizontal Trishula lunge-thrust with divine shockwave ring!
    keys = [
        (0.00, dict(cx=60,  cy=1145, ang=76, gn=-165, gf=35,  f_dx=104, b_dx=-116, hip=490, dx=-20, tilt=2,   lean=1,  ht=-2, sq=0.00,  fl=0.0,  hair=4,   cloth=4,   expr="stern", mouth="stern")),
        (0.28, dict(cx=-22, cy=1138, ang=88, gn=-195, gf=18,  f_dx=68,  b_dx=-158, hip=448, dx=-46, tilt=-11, lean=-6, ht=-4, sq=-0.08, fl=0.12, hair=16,  cloth=15,  expr="angry", mouth="mm"),    "in"),
        (0.52, dict(cx=258, cy=1118, ang=90, gn=-248, gf=-36, f_dx=228, b_dx=-184, hip=424, dx=112, tilt=18,  lean=8,  ht=-2, sq=0.08,  fl=0.04, hair=-26, cloth=-24, expr="angry", mouth="ah"),    "in3"),
        (0.68, dict(cx=276, cy=1122, ang=90, gn=-256, gf=-44, f_dx=242, b_dx=-188, hip=422, dx=128, tilt=19,  lean=9,  ht=-2, sq=-0.06, fl=0.0,  hair=-22, cloth=-20, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(cx=110, cy=1162, ang=74, gn=-145, gf=52,  f_dx=126, b_dx=-112, hip=500, dx=60,  tilt=4,   lean=2,  ht=-2, sq=0.00,  fl=0.0,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    stage = "chamber" if u < 0.34 else ("thrust_surge" if u < 0.56 else ("prong_expansion" if u < 0.78 else "recover"))
    shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
    shaft_cy = k["cy"]
    eff_ang = k["ang"] - (k["tilt"] * 0.82 if 0.36 <= u <= 0.78 else 0.0)
    p_near = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gn"])
    p_far = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gf"])
    u_n, f_n = side_arm_ik("near", fd, p_near[0], p_near[1])
    u_f, f_f = side_arm_ik("far", fd, p_far[0], p_far[1])

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
    ]
    legs = cm.build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"], front_lift=k["fl"], back_foot=16 if 0.42 <= u <= 0.80 else 0)
    pierce_u = _clamp01((u - 0.48) / 0.34) if 0.48 <= u <= 0.82 else -1.0
    weapon_spec = dict(
        kind="trishula",
        center_design=(shaft_cx, shaft_cy),
        angle_deg=eff_ang,
        glow=0.52 + 0.48 * (1.0 - max(0.0, pierce_u)) if u >= 0.40 else 0.40,
        ribbon_dir=(-fd * 0.96, 0.24),
        flutter_phase=u * 3.5,
        ribbon_speed=1.0 if 0.38 <= u <= 0.76 else 0.45,
        ribbon_spiral=0.14 * fd,
        tip_glint=0.92 * (1.0 - pierce_u) if pierce_u >= 0.0 else 0.25,
        prong_lightning=0.90 * (1.0 - pierce_u * 0.6) if pierce_u >= 0.0 else 0.20,
        grip_near=True,
        grip_far=True,
    )
    fx = dict(
        pierce_ring_u=pierce_u,
        speed_lines_intensity=(0.76 * math.sin(math.pi * _clamp01((u - 0.40) / 0.34)) if 0.40 <= u <= 0.74 else 0.0),
        speed_lines_mode="horizontal",
    )
    return _make_polearm_state(
        "trishula_forward_thrust", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if stage in ("thrust_surge", "prong_expansion") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


def vel_javelin_throw(phase, facing=1, view="side"):
    """Kartikeya/Kaumari sacred Vel spear — classic javelin run-up lean, high sighting aim
    with front guide arm, explosive overhead forward release with blazing golden spear-flight
    streak (foreshortened launching toward viewer in front/3-4 view!)."""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        keys = [
            (0.00, dict(rx=225, ry=920,  lx=-210, ly=1030, tz=0.10, roll=-14, lt=22, ls=5, rt=26, rs=6, tilt=-6, lean=-3, ht=-3, sq=-0.02, hair=10,  cloth=10,  expr="stern", mouth="stern")),
            (0.30, dict(rx=265, ry=845,  lx=-240, ly=1005, tz=0.18, roll=-20, lt=34, ls=8, rt=38, rs=9, tilt=-10, lean=-5, ht=-5, sq=-0.07, hair=18, cloth=16,  expr="angry", mouth="grit"),  "in"),
            (0.46, dict(rx=138, ry=930,  lx=-165, ly=1160, tz=0.68, roll=4,   lt=40, ls=9, rt=36, rs=8, tilt=7,  lean=3,  ht=1,  sq=0.075, hair=-20, cloth=-18, expr="angry", mouth="ah"),    "in3"),
            (0.68, dict(rx=75,  ry=1120, lx=-180, ly=1185, tz=1.00, roll=8,   lt=38, ls=9, rt=34, rs=8, tilt=10, lean=4,  ht=2,  sq=-0.05, hair=-22, cloth=-20, expr="stern", mouth="grit"),  "out"),
            (1.00, dict(rx=145, ry=1150, lx=-160, ly=1150, tz=1.00, roll=8,   lt=26, ls=6, rt=26, rs=6, tilt=3,  lean=1,  ht=0,  sq=0.00,  hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        release_t = 0.46
        released = (u >= release_t)
        flight_u = _clamp01((u - release_t) / 0.46) if released else 0.0
        stage = (
            "runup_aim" if u < 0.32 else
            "whip_release" if u < 0.50 else
            "spear_flight" if u < 0.84 else "follow_through"
        )
        legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
        p_r = (DESIGN_HEAD_X + fd * k["rx"], k["ry"])
        p_l = (DESIGN_HEAD_X + fd * k["lx"], k["ly"])
        arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(
            nv, fd, p_l, p_r, hand_l="open", hand_r="open" if released else "fist"
        )
        # During flight, the Vel surges forward & slightly right toward the viewer!
        vel_rear = (hn[0] - fd * 28.0 * flight_u, hn[1] - 42.0 * flight_u)
        vel_front = (hn[0] + fd * (42.0 + 135.0 * flight_u), hn[1] - 32.0 - 48.0 * flight_u)
        weapon_spec = dict(
            kind="vel_foreshortened",
            released=released,
            flight_u=flight_u,
            rear_design=vel_rear,
            front_design=vel_front,
            thrust_z=k["tz"],
            roll_deg=fd * k["roll"],
            glow=0.45 + 0.55 * _clamp01(u / release_t) if not released else 1.0,
            pennant_wave=u * 3.8,
            energy_ring_u=flight_u if released else -1.0,
            blazing=released or u > 0.34,
            grip_near=(not released),
            grip_far=False,
        )
        fx = dict(
            speed_lines_intensity=(0.82 * (1.0 - 0.50 * flight_u) if released and flight_u < 0.88 else (0.36 * _clamp01((u - 0.30) / 0.16) if u >= 0.30 else 0.0)),
            speed_lines_mode="radial",
        )
        return _make_polearm_state(
            "vel_javelin_throw", u, fd, stage, arms, legs,
            dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=5.5 if stage in ("whip_release", "spear_flight") else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
            near_arm_angles=ang_n, far_arm_angles=ang_f,
            hand_near_design=hn, hand_far_design=hf,
            weapon_spec=weapon_spec, fx_spec=fx, view=nv,
        )

    # SIDE VIEW
    keys = [
        (0.00, dict(u_n=224, f_n=238, u_f=114, f_f=124, vel_ang=72, f_dx=86,  b_dx=-118, hip=494, dx=-48, jdy=-6,  tilt=-10, lean=-5, ht=-5, sq=-0.02,  fl=0.22, bl=0.0,  hair=12,  cloth=11,  expr="stern", mouth="stern")),
        (0.18, dict(u_n=232, f_n=246, u_f=120, f_f=128, vel_ang=70, f_dx=128, b_dx=-146, hip=480, dx=-14, jdy=-14, tilt=-15, lean=-8, ht=-7, sq=-0.04,  fl=0.34, bl=0.08, hair=18,  cloth=16,  expr="stern", mouth="mm"),    "in"),
        (0.30, dict(u_n=236, f_n=250, u_f=122, f_f=130, vel_ang=71, f_dx=192, b_dx=-164, hip=458, dx=28,  jdy=0,   tilt=-16, lean=-9, ht=-8, sq=-0.075, fl=0.04, bl=0.0,  hair=22,  cloth=20,  expr="angry", mouth="grit"),  "out"),
        (0.40, dict(u_n=184, f_n=196, u_f=36,  f_f=74,  vel_ang=77, f_dx=218, b_dx=-168, hip=456, dx=66,  jdy=0,   tilt=8,   lean=4,  ht=-2, sq=0.075,  fl=0.0,  bl=0.0,  hair=-16, cloth=-14, expr="angry", mouth="ah"),    "in3"),
        (0.46, dict(u_n=116, f_n=126, u_f=-26, f_f=14,  vel_ang=80, f_dx=224, b_dx=-172, hip=450, dx=88,  jdy=0,   tilt=18,  lean=8,  ht=2,  sq=0.06,   fl=0.0,  bl=0.0,  hair=-26, cloth=-24, expr="angry", mouth="ah"),    "out"),
        (0.64, dict(u_n=56,  f_n=74,  u_f=-42, f_f=-14, vel_ang=84, f_dx=218, b_dx=-166, hip=444, dx=100, jdy=0,   tilt=21,  lean=9,  ht=4,  sq=-0.055, fl=0.0,  bl=0.14, hair=-22, cloth=-20, expr="stern", mouth="grit"),  "out"),
        (0.84, dict(u_n=72,  f_n=90,  u_f=-18, f_f=24,  vel_ang=84, f_dx=192, b_dx=-146, hip=476, dx=94,  jdy=0,   tilt=10,  lean=5,  ht=0,  sq=0.01,   fl=0.0,  bl=0.0,  hair=-10, cloth=-9,  expr="stern", mouth="stern"), "inout"),
        (1.00, dict(u_n=60,  f_n=82,  u_f=18,  f_f=62,  vel_ang=84, f_dx=154, b_dx=-124, hip=498, dx=86,  jdy=0,   tilt=5,   lean=2,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    release_t = 0.46
    released = (u >= release_t)
    flight_u = _clamp01((u - release_t) / 0.46) if released else 0.0
    stage = (
        "runup_aim" if u < 0.32 else
        "whip_release" if u < 0.50 else
        "spear_flight" if u < 0.84 else "follow_through"
    )

    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="open", hold=None),
        cm.side_arm("near", fd, k["u_n"], k["f_n"], hand="open" if released else "fist", hold=None),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-10 if k["fl"] > 0.1 else 0,
        back_foot=22 if 0.44 <= u <= 0.86 else 0,
    )

    k_rel = _kf_dict(keys, release_t)
    _, _, _, w_rel = side_arm_joints_v9("near", fd, k_rel["u_n"], k_rel["f_n"])
    _, _, _, w_now = side_arm_joints_v9("near", fd, k["u_n"], k["f_n"])

    whip_pts = []
    whip_alpha = 0.0
    if 0.32 <= u <= 0.50:
        whip_alpha = 0.78 * math.sin(math.pi * _clamp01((u - 0.32) / 0.18))
        for j in range(8):
            tj = max(0.30, u - (7 - j) * 0.022)
            kj = _kf_dict(keys, tj)
            _, _, _, wj = side_arm_joints_v9("near", fd, kj["u_n"], kj["f_n"])
            whip_pts.append((wj, kj["tilt"], kj["dx"], 540.0 - kj["hip"] + kj["jdy"]))

    block_dust_u = _clamp01((u - 0.30) / 0.38) if u >= 0.30 else -1.0
    weapon_spec = dict(
        kind="vel",
        released=released,
        flight_u=flight_u,
        center_design=w_now,
        release_design=w_rel,
        release_tilt=k_rel["tilt"],
        release_dx=k_rel["dx"],
        release_dy=540.0 - k_rel["hip"],
        angle_deg=k["vel_ang"],
        glow=0.38 + 0.62 * _clamp01(u / release_t) if not released else 1.0,
        pennant_wave=u * 3.8,
        grip_near=(not released),
        grip_far=False,
    )
    fx = dict(
        whip_smear_pts=whip_pts,
        whip_smear_alpha=whip_alpha,
        release_burst_u=_clamp01((u - release_t) / 0.24) if release_t <= u <= release_t + 0.24 else -1.0,
        dust_foot="front" if block_dust_u >= 0.0 else None,
        dust_progress=block_dust_u,
        speed_lines_intensity=(
            0.80 * (1.0 - 0.52 * flight_u) if released and flight_u < 0.88
            else (0.38 * _clamp01((u - 0.30) / 0.16) if u >= 0.30 else 0.0)
        ),
        speed_lines_mode="horizontal",
    )

    return _make_polearm_state(
        "vel_javelin_throw", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if stage in ("whip_release", "spear_flight") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        hand_near_design=w_now,
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


def vel_spin_thrust(phase, facing=1, view="side"):
    """Kartikeya/Kaumari spinning Vel spear flourish -> explosive forward thrust!
    In front/3-4 view: blazing solar-gold 360° spin flourish (0.00-0.50) snapping into
    a dynamically foreshortened Vel spear thrust toward the viewer (0.50-1.00)!"""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        in_spin = (u < 0.50)
        if in_spin:
            # 0.00..0.50: Blazing solar 360° windmill Vel flourish across the front plane!
            keys = [
                (0.00, dict(cx=45, cy=1110, ang=35,  gr=-75, gl=75, lt=22, ls=5, rt=22, rs=5, tilt=-4, lean=-1, ht=0,  sq=0.00,  hair=4,   cloth=4,   expr="stern", mouth="stern")),
                (0.24, dict(cx=20, cy=1085, ang=215, gr=-55, gl=55, lt=34, ls=8, rt=34, rs=8, tilt=5,  lean=2,  ht=1,  sq=0.04,  hair=-16, cloth=-15, expr="angry", mouth="grit"), "linear"),
                (0.50, dict(cx=55, cy=1095, ang=378, gr=-68, gl=62, lt=36, ls=9, rt=38, rs=9, tilt=-6, lean=-3, ht=-2, sq=-0.06, hair=14,  cloth=14,  expr="angry", mouth="mm"),   "out"),
            ]
            k = _kf_dict(keys, u)
            legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
            shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
            shaft_cy = k["cy"]
            p_r = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gr"])
            p_l = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gl"])
            if p_l[0] > p_r[0]:
                p_l, p_r = p_r, p_l
            arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r)
            spin_int = math.sin(math.pi * _clamp01(u / 0.50)) ** 0.72
            weapon_spec = dict(
                kind="vel",
                released=False,
                center_design=(shaft_cx, shaft_cy),
                angle_deg=k["ang"],
                glow=0.55 + 0.45 * spin_int,
                pennant_wave=u * 5.2,
                blazing=True,
                grip_near=True,
                grip_far=True,
            )
            fx = dict(
                spin_disc_intensity=spin_int,
                spin_disc_deg=fd * k["ang"],
                spin_disc_theme="solar",
                speed_lines_intensity=0.44 * spin_int,
                speed_lines_mode="radial",
            )
            return _make_polearm_state(
                "vel_spin_thrust", u, fd, "spin_flourish", arms, legs,
                dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
                squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
                brow_dy=5.0, hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
                near_arm_angles=ang_n, far_arm_angles=ang_f,
                hand_near_design=hn, hand_far_design=hf,
                weapon_spec=weapon_spec, fx_spec=fx, view=nv,
            )
        else:
            # 0.50..1.00: Explosive foreshortened Vel thrust toward the viewer!
            keys = [
                (0.50, dict(rx=220, ry=1120, fx=45,  fy=1080, tz=0.18, roll=-14, lt=36, ls=9, rt=38, rs=9, tilt=-6, lean=-3, ht=-2, sq=-0.06, hair=14,  cloth=14,  expr="angry", mouth="mm")),
                (0.66, dict(rx=172, ry=1208, fx=-86, fy=1174, tz=0.92, roll=-8,  lt=44, ls=11, rt=42, rs=10, tilt=6, lean=2, ht=0,  sq=0.08,  hair=-24, cloth=-22, expr="angry", mouth="ah"),   "in3"),
                (0.78, dict(rx=164, ry=1214, fx=-102, fy=1182, tz=1.00, roll=-10, lt=44, ls=11, rt=42, rs=10, tilt=7, lean=3, ht=1,  sq=-0.05, hair=-22, cloth=-20, expr="angry", mouth="grit"), "out"),
                (1.00, dict(rx=175, ry=1138, fx=22,  fy=1092, tz=0.25, roll=-8,  lt=26, ls=6, rt=28, rs=6, tilt=1,  lean=0,  ht=-1, sq=0.00,  hair=-5,  cloth=-5,  expr="stern", mouth="stern"), "inout"),
            ]
            k = _kf_dict(keys, u)
            legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
            x_scale = 1.0 if nv == "front" else 1.24
            p_r = (DESIGN_HEAD_X + fd * k["rx"] * x_scale, k["ry"])
            p_l = (DESIGN_HEAD_X + fd * k["fx"] * x_scale, k["fy"])
            arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r)
            ring_u = _clamp01((u - 0.56) / 0.36) if 0.56 <= u <= 0.94 else -1.0
            weapon_spec = dict(
                kind="vel_foreshortened",
                released=False,
                rear_design=hn,
                front_design=hf,
                thrust_z=k["tz"],
                roll_deg=fd * k["roll"],
                glow=0.65 + 0.35 * k["tz"],
                pennant_wave=u * 5.2,
                energy_ring_u=ring_u,
                blazing=True,
                grip_near=True,
                grip_far=True,
            )
            fx = dict(
                speed_lines_intensity=0.78 * k["tz"],
                speed_lines_mode="radial",
                camera_shake=(9.0 * (1.0 - abs(u - 0.72) / 0.14) if 0.58 <= u <= 0.86 else 0.0),
            )
            return _make_polearm_state(
                "vel_spin_thrust", u, fd, "vel_thrust" if u < 0.86 else "recover", arms, legs,
                dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
                squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
                brow_dy=6.0 if u < 0.86 else 2.5,
                hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
                near_arm_angles=ang_n, far_arm_angles=ang_f,
                hand_near_design=hn, hand_far_design=hf,
                weapon_spec=weapon_spec, fx_spec=fx, view=nv,
            )

    # SIDE VIEW: 360° Vel flourish (0.00-0.48) -> explosive horizontal solar thrust (0.48-1.00)
    keys = [
        (0.00, dict(cx=115, cy=1135, ang=36,  gn=-85,  gf=75,  f_dx=96,  b_dx=-102, hip=504, dx=0,   tilt=3,   lean=1,  ht=-2, sq=0.00,  fl=0.0,  hair=4,   cloth=4,   expr="stern", mouth="stern")),
        (0.24, dict(cx=148, cy=1095, ang=220, gn=-58,  gf=58,  f_dx=142, b_dx=-136, hip=476, dx=22,  tilt=7,   lean=3,  ht=1,  sq=0.04,  fl=0.08, hair=-16, cloth=-15, expr="angry", mouth="grit"),  "linear"),
        (0.46, dict(cx=24,  cy=1136, ang=450, gn=-180, gf=24,  f_dx=72,  b_dx=-158, hip=452, dx=-28, tilt=-10, lean=-5, ht=-4, sq=-0.08, fl=0.12, hair=16,  cloth=15,  expr="angry", mouth="mm"),    "in"),
        (0.64, dict(cx=258, cy=1120, ang=450, gn=-232, gf=-28, f_dx=226, b_dx=-182, hip=428, dx=108, tilt=18,  lean=8,  ht=-2, sq=0.08,  fl=0.04, hair=-26, cloth=-24, expr="angry", mouth="ah"),    "in3"),
        (0.76, dict(cx=274, cy=1124, ang=450, gn=-242, gf=-36, f_dx=238, b_dx=-186, hip=426, dx=122, tilt=19,  lean=9,  ht=-2, sq=-0.06, fl=0.0,  hair=-22, cloth=-20, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(cx=112, cy=1158, ang=436, gn=-132, gf=52,  f_dx=126, b_dx=-112, hip=500, dx=62,  tilt=4,   lean=2,  ht=-2, sq=0.00,  fl=0.0,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    stage = "spin_flourish" if u < 0.48 else ("vel_thrust" if u < 0.84 else "recover")
    shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
    shaft_cy = k["cy"]
    eff_ang = k["ang"] - (k["tilt"] * 0.82 if 0.50 <= u <= 0.80 else 0.0)
    p_near = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gn"])
    p_far = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gf"])
    u_n, f_n = side_arm_ik("near", fd, p_near[0], p_near[1])
    u_f, f_f = side_arm_ik("far", fd, p_far[0], p_far[1])

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
    ]
    legs = cm.build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"], front_lift=k["fl"], back_foot=16 if 0.52 <= u <= 0.84 else 0)
    spin_int = math.sin(math.pi * _clamp01(u / 0.44)) ** 0.72 if u <= 0.44 else 0.0
    pierce_u = _clamp01((u - 0.58) / 0.30) if 0.58 <= u <= 0.88 else -1.0
    weapon_spec = dict(
        kind="vel",
        released=False,
        center_design=(shaft_cx, shaft_cy),
        angle_deg=eff_ang,
        glow=0.55 + 0.45 * max(spin_int, 1.0 - max(0.0, pierce_u)),
        pennant_wave=u * 5.2,
        blazing=(u >= 0.48 or spin_int > 0.35),
        grip_near=True,
        grip_far=True,
    )
    fx = dict(
        spin_disc_intensity=spin_int,
        spin_disc_deg=fd * eff_ang,
        spin_disc_theme="solar",
        pierce_ring_u=pierce_u,
        speed_lines_intensity=(0.76 * math.sin(math.pi * _clamp01((u - 0.50) / 0.32)) if 0.50 <= u <= 0.82 else 0.38 * spin_int),
        speed_lines_mode="horizontal" if u >= 0.50 else "radial",
    )
    return _make_polearm_state(
        "vel_spin_thrust", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if stage in ("spin_flourish", "vel_thrust") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


def bhala_sweep_thrust(phase, facing=1, view="side"):
    """Low two-handed sweeping polearm arc (kicking up ground dust) -> snap forward
    mid-level thrust with pierced-air shockwave ring!"""
    u = _clamp01(phase)
    fd = 1 if facing >= 0 else -1
    nv = _norm_view(view)

    if nv in ("front", "three_quarter"):
        if u < 0.46:
            # Low wide ground-sweeping arc across the foreground!
            keys = [
                (0.00, dict(cx=-65, cy=1285, ang=145, gr=-110, gl=80, lt=34, ls=8, rt=34, rs=8, tilt=-8, lean=-3, ht=-2, sq=-0.05, hair=8,   cloth=8,   expr="stern", mouth="stern")),
                (0.22, dict(cx=25,  cy=1318, ang=108, gr=-95,  gl=85, lt=42, ls=10, rt=42, rs=10, tilt=6, lean=3,  ht=1,  sq=-0.08, hair=-16, cloth=-16, expr="angry", mouth="grit"), "in"),
                (0.46, dict(cx=95,  cy=1210, ang=78,  gr=-115, gl=65, lt=36, ls=8, rt=38, rs=9, tilt=-6, lean=-3, ht=-3, sq=-0.06, hair=14,  cloth=14,  expr="stern", mouth="mm"),   "out"),
            ]
            k = _kf_dict(keys, u)
            legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
            shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
            shaft_cy = k["cy"]
            p_r = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gr"])
            p_l = _shaft_point(shaft_cx, shaft_cy, fd, k["ang"], k["gl"])
            if p_l[0] > p_r[0]:
                p_l, p_r = p_r, p_l
            arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r)
            sweep_dust_u = _clamp01((u - 0.08) / 0.34) if 0.08 <= u <= 0.42 else -1.0
            weapon_spec = dict(
                kind="bhala",
                center_design=(shaft_cx, shaft_cy),
                angle_deg=k["ang"],
                tassel_lag_deg=38.0 * fd,
                tip_glow=0.25,
                grip_near=True,
                grip_far=True,
            )
            fx = dict(sweep_dust_u=sweep_dust_u, speed_lines_intensity=0.35 if 0.12 <= u <= 0.36 else 0.0, speed_lines_mode="horizontal")
            return _make_polearm_state(
                "bhala_sweep_thrust", u, fd, "low_sweep" if u < 0.36 else "chamber", arms, legs,
                dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
                squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
                brow_dy=5.5, hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
                near_arm_angles=ang_n, far_arm_angles=ang_f,
                hand_near_design=hn, hand_far_design=hf,
                weapon_spec=weapon_spec, fx_spec=fx, view=nv,
            )
        else:
            # Explosive foreshortened Bhala thrust toward the viewer with sonic rings!
            keys = [
                (0.46, dict(rx=225, ry=1135, fx=45,  fy=1090, tz=0.14, roll=-12, lt=36, ls=8, rt=38, rs=9, tilt=-6, lean=-3, ht=-3, sq=-0.06, hair=14,  cloth=14,  expr="stern", mouth="mm")),
                (0.60, dict(rx=142, ry=1112, fx=-14, fy=1074, tz=0.92, roll=4,   lt=44, ls=11, rt=42, rs=10, tilt=7, lean=3, ht=1,  sq=0.08,  hair=-24, cloth=-22, expr="angry", mouth="ah"),   "in3"),
                (0.74, dict(rx=130, ry=1110, fx=-22, fy=1070, tz=1.00, roll=6,   lt=44, ls=11, rt=42, rs=10, tilt=8, lean=4, ht=2,  sq=-0.05, hair=-22, cloth=-20, expr="angry", mouth="grit"), "out"),
                (1.00, dict(rx=180, ry=1150, fx=28,  fy=1100, tz=0.22, roll=-8,  lt=24, ls=5, rt=26, rs=6, tilt=1,  lean=0,  ht=-1, sq=0.00,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
            ]
            k = _kf_dict(keys, u)
            legs, hip_h = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
            x_scale = 1.0 if nv == "front" else 1.24
            p_r = (DESIGN_HEAD_X + fd * k["rx"] * x_scale, k["ry"])
            p_l = (DESIGN_HEAD_X + fd * k["fx"] * x_scale, k["fy"])
            arms, hn, hf, ang_n, ang_f = _solve_front_or_tq_arms(nv, fd, p_l, p_r)
            ring_u = _clamp01((u - 0.54) / 0.34) if 0.54 <= u <= 0.88 else -1.0
            weapon_spec = dict(
                kind="bhala_foreshortened",
                rear_design=hn,
                front_design=hf,
                thrust_z=k["tz"],
                roll_deg=fd * k["roll"],
                energy_ring_u=ring_u,
                grip_near=True,
                grip_far=True,
            )
            fx = dict(speed_lines_intensity=0.74 * k["tz"], speed_lines_mode="radial")
            return _make_polearm_state(
                "bhala_sweep_thrust", u, fd, "snap_thrust" if u < 0.82 else "recover", arms, legs,
                dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
                squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
                brow_dy=6.0 if u < 0.82 else 2.5,
                hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
                near_arm_angles=ang_n, far_arm_angles=ang_f,
                hand_near_design=hn, hand_far_design=hf,
                weapon_spec=weapon_spec, fx_spec=fx, view=nv,
            )

    # SIDE VIEW
    keys = [
        (0.00, dict(cx=-35, cy=1295, ang=154, gn=-165, gf=42,  f_dx=108, b_dx=-122, hip=460, dx=-32, tilt=8,   lean=4,  ht=-2, sq=-0.04,  fl=0.0,  hair=6,   cloth=6,   expr="stern", mouth="stern")),
        (0.18, dict(cx=72,  cy=1338, ang=122, gn=-152, gf=56,  f_dx=158, b_dx=-146, hip=432, dx=10,  tilt=17,  lean=8,  ht=2,  sq=-0.075, fl=0.0,  hair=-16, cloth=-15, expr="angry", mouth="grit"),  "in"),
        (0.34, dict(cx=165, cy=1305, ang=98,  gn=-140, gf=68,  f_dx=186, b_dx=-152, hip=438, dx=40,  tilt=15,  lean=6,  ht=1,  sq=0.03,   fl=0.0,  hair=-22, cloth=-20, expr="angry", mouth="ah"),    "out"),
        (0.46, dict(cx=8,   cy=1145, ang=90,  gn=-185, gf=24,  f_dx=68,  b_dx=-162, hip=446, dx=-38, tilt=-10, lean=-6, ht=-4, sq=-0.085, fl=0.14, hair=16,  cloth=15,  expr="stern", mouth="mm"),    "in"),
        (0.58, dict(cx=265, cy=1132, ang=90,  gn=-235, gf=-28, f_dx=232, b_dx=-182, hip=426, dx=114, tilt=18,  lean=8,  ht=-2, sq=0.08,   fl=0.04, hair=-26, cloth=-24, expr="angry", mouth="ah"),    "in3"),
        (0.72, dict(cx=282, cy=1136, ang=90,  gn=-248, gf=-40, f_dx=244, b_dx=-188, hip=424, dx=132, tilt=19,  lean=9,  ht=-2, sq=-0.06,  fl=0.0,  hair=-22, cloth=-20, expr="angry", mouth="grit"),  "out"),
        (0.88, dict(cx=155, cy=1165, ang=84,  gn=-160, gf=42,  f_dx=168, b_dx=-138, hip=472, dx=84,  tilt=8,   lean=4,  ht=-1, sq=0.01,   fl=0.0,  hair=-8,  cloth=-8,  expr="stern", mouth="stern"), "inout"),
        (1.00, dict(cx=102, cy=1182, ang=76,  gn=-140, gf=58,  f_dx=120, b_dx=-112, hip=502, dx=62,  tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  hair=-2,  cloth=-2,  expr="stern", mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    stage = (
        "low_sweep" if u < 0.36 else
        "chamber" if u < 0.50 else
        "snap_thrust" if u < 0.78 else "recover"
    )

    shaft_cx = DESIGN_HEAD_X + fd * k["cx"]
    shaft_cy = k["cy"]
    eff_ang = k["ang"] - (k["tilt"] * 0.85 if 0.46 <= u <= 0.78 else 0.0)

    p_near = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gn"])
    p_far = _shaft_point(shaft_cx, shaft_cy, fd, eff_ang, k["gf"])
    u_n, f_n = side_arm_ik("near", fd, p_near[0], p_near[1])
    u_f, f_f = side_arm_ik("far", fd, p_far[0], p_far[1])

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"],
        back_foot=18 if 0.50 <= u <= 0.82 else 0,
    )

    sweep_pts = []
    sweep_alpha = 0.0
    if 0.06 <= u <= 0.38:
        sweep_alpha = 0.84 * math.sin(math.pi * _clamp01((u - 0.06) / 0.32))
        for j in range(8):
            tj = max(0.0, u - (7 - j) * 0.032)
            kj = _kf_dict(keys, tj)
            scx_j = DESIGN_HEAD_X + fd * kj["cx"]
            tip_j = _shaft_point(scx_j, kj["cy"], fd, kj["ang"], BHALA_TIP_LEN)
            sweep_pts.append((tip_j, kj["tilt"], kj["dx"], 540.0 - kj["hip"]))

    thrust_pts = []
    thrust_alpha = 0.0
    if 0.48 <= u <= 0.74:
        thrust_alpha = 0.84 * math.sin(math.pi * _clamp01((u - 0.48) / 0.26))
        for j in range(6):
            tj = max(0.46, u - (5 - j) * 0.025)
            kj = _kf_dict(keys, tj)
            scx_j = DESIGN_HEAD_X + fd * kj["cx"]
            ang_j = kj["ang"] - kj["tilt"] * 0.85
            tip_j = _shaft_point(scx_j, kj["cy"], fd, ang_j, BHALA_TIP_LEN)
            thrust_pts.append((tip_j, kj["tilt"], kj["dx"], 540.0 - kj["hip"]))

    sweep_dust_u = _clamp01((u - 0.08) / 0.36) if 0.08 <= u <= 0.44 else -1.0
    pierce_ring_u = _clamp01((u - 0.54) / 0.32) if 0.54 <= u <= 0.86 else -1.0
    launch_dust_u = _clamp01((u - 0.50) / 0.38) if u >= 0.50 else -1.0
    tassel_lag = 42.0 * fd if u < 0.38 else (-50.0 * fd if 0.50 <= u <= 0.78 else 12.0 * fd)

    weapon_spec = dict(
        kind="bhala",
        center_design=(shaft_cx, shaft_cy),
        angle_deg=eff_ang,
        tassel_lag_deg=tassel_lag,
        tip_glow=0.90 * (1.0 - pierce_ring_u) if pierce_ring_u >= 0.0 else 0.0,
        grip_near=True,
        grip_far=True,
    )
    fx = dict(
        sweep_smear_pts=sweep_pts,
        sweep_smear_alpha=sweep_alpha,
        thrust_smear_pts=thrust_pts,
        thrust_smear_alpha=thrust_alpha,
        sweep_dust_u=sweep_dust_u,
        pierce_ring_u=pierce_ring_u,
        dust_foot="back" if launch_dust_u >= 0.0 else None,
        dust_progress=launch_dust_u,
        speed_lines_intensity=(0.76 * math.sin(math.pi * _clamp01((u - 0.48) / 0.28)) if 0.48 <= u <= 0.76 else 0.0),
        speed_lines_mode="horizontal",
    )

    return _make_polearm_state(
        "bhala_sweep_thrust", u, fd, stage, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if stage in ("low_sweep", "snap_thrust") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_spec=weapon_spec, fx_spec=fx, view="side",
    )


MOVES = {
    "trishula_spin_flourish": trishula_spin_flourish,
    "trishula_earth_plant": trishula_earth_plant,
    "trishula_forward_thrust": trishula_forward_thrust,
    "vel_javelin_throw": vel_javelin_throw,
    "vel_spin_thrust": vel_spin_thrust,
    "bhala_sweep_thrust": bhala_sweep_thrust,
}


# --------------------------------------------------------------------------- FIGURE PRESETS & FRAME RENDERER
DEFAULT_SHIVA_SPEC = dict(
    gender="male",
    skin="blue",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#d98034",
    upper="bare",
    headwear=None,
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.62,
    trim=GOLD,
    face="oval",
)

DEFAULT_KARTIKEYA_SPEC = dict(
    gender="male",
    skin="fair",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#c83028",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.52,
    trim=GOLD,
    face="oval",
)

DEFAULT_WARRIOR_SPEC = dict(
    gender="male",
    skin="tan",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#b8382a",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.72,
    trim=GOLD,
    face="square",
)

_MOVE_DEFAULT_SPEC = {
    "trishula_spin_flourish": DEFAULT_SHIVA_SPEC,
    "trishula_earth_plant": DEFAULT_SHIVA_SPEC,
    "trishula_forward_thrust": DEFAULT_SHIVA_SPEC,
    "vel_javelin_throw": DEFAULT_KARTIKEYA_SPEC,
    "vel_spin_thrust": DEFAULT_KARTIKEYA_SPEC,
    "bhala_sweep_thrust": DEFAULT_WARRIOR_SPEC,
}


def render_polearm_fighter(state, px, gy, sc=0.38, figure_kwargs=None, uid="plm1", w=1280, h=720,
                           include_speed_lines=True):
    """Instantiate, place, wrap, and render figure + two-hand-locked polearm + specialized FX
    across `front`, `three_quarter`, and `side` views."""
    base_spec = _MOVE_DEFAULT_SPEC.get(state["move"], DEFAULT_WARRIOR_SPEC)
    spec = dict(base_spec)
    if figure_kwargs:
        spec.update(figure_kwargs)

    nv = _norm_view(state.get("view", spec.get("view", "side")))
    fd = state["facing"]
    eff_px = float(px) + state["dx"] * sc
    base_py = float(gy) - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * sc
    eff_py = base_py + state["dy"] * sc

    fig_kw = dict(spec)
    fig_kw.update(
        pose="stand",
        view=None if nv == "front" else nv,
        facing=fd,
        arms=state["arms"],
        legs=state["legs"],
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
    if state.get("eye_pop") is not None:
        fig_kw["eye_pop"] = state["eye_pop"]

    fig = Figure(uid, **fig_kw)
    fig.place(eff_px, eff_py, sc)
    wrapped = anim.wrap_squash_stretch(
        fig, eff_px, float(gy),
        sx=state["squash_x"], sy=state["squash_y"], deg=state["lean"],
    )
    fig_svg = wrapped.svg()
    skin_base = fig.sk.get("base", "#e0a878")

    def _to_scr(pt, upper=True):
        return cm.design_to_screen(
            pt, eff_px, eff_py, sc, float(gy),
            tilt_deg=state["tilt"], lean_deg=state["lean"],
            sx=state["squash_x"], sy=state["squash_y"], upper_body=upper,
        )

    # Exact post-instantiation hand anchor alignment matching Figure._arms / _arms_tq / _arms_side!
    hn_des = state["hand_near_design"]
    hf_des = state["hand_far_design"]
    if nv == "front":
        sw_eff = fig.sw - 8 if fig.sw != 148 else 140
        for a in fig.arms:
            _, E, W = a.joints(sw_eff)
            d_ef = math.hypot(W[0] - E[0], W[1] - E[1]) or 1.0
            fpt = (W[0] + FIST_GRIP_OFFSET * (W[0] - E[0]) / d_ef, W[1] + FIST_GRIP_OFFSET * (W[1] - E[1]) / d_ef)
            if a.sd > 0:
                hn_des = fpt
            else:
                hf_des = fpt
    elif nv == "three_quarter":
        for a in fig.arms:
            is_far = (a.sd == fd) or a.back
            sw_a = (fig.sw * (0.72 if is_far else 0.94)) - 6
            _, E, W = a.joints(sw_a)
            d_ef = math.hypot(W[0] - E[0], W[1] - E[1]) or 1.0
            fpt = (W[0] + FIST_GRIP_OFFSET * (W[0] - E[0]) / d_ef, W[1] + FIST_GRIP_OFFSET * (W[1] - E[1]) / d_ef)
            if a.sd > 0:
                hn_des = fpt
            else:
                hf_des = fpt
    else:
        bm = fig._body_metrics_side()
        for a in fig.arms:
            is_far = (a.sd == fd) or a.back
            u_a = (a.sd * a.upper) * fd
            f_a = max(u_a + 6.0, (a.sd * a.fore) * fd)
            _, _, _, fpt = side_arm_joints_v9("far" if is_far else "near", fd, u_a, f_a, ul=a.ul, fl=a.fl, dy=a.dy, db=bm["db"])
            if is_far:
                hf_des = fpt
            else:
                hn_des = fpt

    hn_scr = _to_scr(hn_des, upper=True)
    hf_scr = _to_scr(hf_des, upper=True)

    front_key = "R" if fd >= 0 else "L"
    back_key = "L" if fd >= 0 else "R"
    fl_d = state["legs"].get(front_key, {})
    bl_d = state["legs"].get(back_key, {})

    def _foot_x(ld, sd_sign=1):
        th = math.radians(ld.get("thigh", 0.0))
        sh = math.radians(ld.get("shin", 0.0))
        if nv == "side":
            dx_f = fd * (LEG_L1 * math.sin(th) + LEG_L2 * math.sin(sh))
        else:
            dx_f = sd_sign * (62.0 + LEG_L1 * math.sin(th) + LEG_L2 * math.sin(sh))
        return eff_px + dx_f * sc

    front_foot_scr = (_foot_x(fl_d, 1), float(gy))
    back_foot_scr = (_foot_x(bl_d, -1), float(gy))

    back_fx = []
    front_fx = []
    fx = state.get("fx_spec", {})
    ws = state.get("weapon_spec", {})
    fx_sc = sc / 0.38

    shadow_rx = (132.0 if nv != "side" else 112.0) * fx_sc
    back_fx.append(
        f'<ellipse cx="{eff_px:.1f}" cy="{gy + 4:.1f}" rx="{shadow_rx:.1f}" ry="{16.0 * fx_sc:.1f}" '
        f'fill="#1e1218" opacity="0.30"/>'
    )

    w_kind = ws.get("kind")
    w_cx, w_cy = hn_scr
    w_scr_deg = fd * float(ws.get("angle_deg", 0.0)) + state["tilt"] + state["lean"]
    tip_scr = hn_scr
    butt_scr = hn_scr

    if w_kind in ("trishula", "bhala"):
        c_des = ws["center_design"]
        ang_des = float(ws["angle_deg"])
        tip_len = TRISHULA_TIP_LEN if w_kind == "trishula" else BHALA_TIP_LEN
        butt_len = TRISHULA_BUTT_LEN if w_kind == "trishula" else BHALA_BUTT_LEN
        tip_des = _shaft_point(c_des[0], c_des[1], fd, ang_des, tip_len)
        butt_des = _shaft_point(c_des[0], c_des[1], fd, ang_des, -butt_len)
        w_cx, w_cy = _to_scr(c_des, upper=True)
        tip_scr = _to_scr(tip_des, upper=True)
        butt_scr = _to_scr(butt_des, upper=True)
        vx_s = tip_scr[0] - butt_scr[0]
        vy_s = tip_scr[1] - butt_scr[1]
        w_scr_deg = math.degrees(math.atan2(vx_s, -vy_s))

    elif w_kind in ("trishula_foreshortened", "vel_foreshortened", "bhala_foreshortened"):
        rear_s = _to_scr(ws.get("rear_design", hn_des), upper=True)
        front_s = _to_scr(ws.get("front_design", hf_des), upper=True)
        w_cx = 0.5 * (rear_s[0] + front_s[0])
        w_cy = 0.5 * (rear_s[1] + front_s[1])
        tip_scr = front_s
        butt_scr = rear_s
        w_scr_deg = math.degrees(math.atan2(front_s[0] - rear_s[0], -(front_s[1] - rear_s[1])))

    elif w_kind == "vel":
        if not ws.get("released"):
            c_des = ws["center_design"]
            ang_des = float(ws["angle_deg"])
            w_cx, w_cy = _to_scr(c_des, upper=True)
            tip_des = _shaft_point(c_des[0], c_des[1], fd, ang_des, VEL_TIP_LEN)
            butt_des = _shaft_point(c_des[0], c_des[1], fd, ang_des, -VEL_BUTT_LEN)
            tip_scr = _to_scr(tip_des, upper=True)
            butt_scr = _to_scr(butt_des, upper=True)
            w_scr_deg = math.degrees(math.atan2(tip_scr[0] - butt_scr[0], -(tip_scr[1] - butt_scr[1])))
        else:
            fu = float(ws["flight_u"])
            rel_px = float(px) + fd * ws["release_dx"] * sc
            rel_py = base_py + ws["release_dy"] * sc
            rel_scr = cm.design_to_screen(
                ws["release_design"], rel_px, rel_py, sc, float(gy),
                tilt_deg=fd * ws["release_tilt"], lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True,
            )
            travel_x = (55.0 + 640.0 * fu) * fx_sc * fd
            arc_y = (-56.0 * math.sin(math.pi * min(1.0, fu * 0.90)) - 14.0 * fu) * fx_sc
            w_cx = rel_scr[0] + travel_x
            w_cy = rel_scr[1] + arc_y
            vel_x = 640.0 * fd
            vel_y = -56.0 * 0.90 * math.pi * math.cos(math.pi * min(1.0, fu * 0.90)) - 14.0
            w_scr_deg = math.degrees(math.atan2(vel_x, -vel_y))
            rad_s = math.radians(w_scr_deg)
            tip_scr = (w_cx + VEL_TIP_LEN * sc * math.sin(rad_s), w_cy - VEL_TIP_LEN * sc * math.cos(rad_s))
            butt_scr = (w_cx - VEL_BUTT_LEN * sc * math.sin(rad_s), w_cy + VEL_BUTT_LEN * sc * math.cos(rad_s))

    if include_speed_lines and fx.get("speed_lines_intensity", 0.0) > 0.02:
        back_fx.append(
            shots.speed_lines(
                w=w, h=h,
                mode=fx.get("speed_lines_mode", "horizontal"),
                intensity=fx["speed_lines_intensity"],
                t=state["phase"],
                cx=tip_scr[0] if w_kind != "trishula" else w_cx,
                cy=tip_scr[1] if w_kind != "trishula" else w_cy,
                direction=fd,
                seed=17 if fd > 0 else 31,
            )
        )

    # 1. Circular motion-blur disc (Trishula divine blue-gold OR Vel solar gold-orange)
    if fx.get("spin_disc_intensity", 0.0) > 0.02:
        front_fx.append(
            _spin_blur_disc_svg(
                w_cx, w_cy,
                radius=(480.0 if w_kind == "vel" else 565.0) * sc,
                spin_deg=w_scr_deg,
                intensity=fx["spin_disc_intensity"],
                sc=fx_sc,
                theme=fx.get("spin_disc_theme", "divine"),
            )
        )

    # 2. Vertical downward drive motion-blur streaks for trishula_earth_plant
    if fx.get("vertical_drive_smear", 0.0) > 0.04:
        vd = fx["vertical_drive_smear"]
        for off_x, col_v, w_v in ((-30, DIVINE_BLUE, 16), (0, "#f7edd8", 20), (30, SOLAR_GOLD, 14)):
            x_s = w_cx + off_x * fx_sc
            y_top = tip_scr[1] - 110.0 * fx_sc
            y_bot = butt_scr[1] + 15.0 * fx_sc
            front_fx.append(
                f'<line x1="{x_s:.1f}" y1="{y_top:.1f}" x2="{x_s:.1f}" y2="{y_bot:.1f}" '
                f'stroke="{col_v}" stroke-width="{w_v * fx_sc:.1f}" stroke-linecap="round" '
                f'opacity="{0.52 * vd:.3f}"/>'
            )

    # 3. Vel overhead whip smear (before/at release)
    if fx.get("whip_smear_pts") and fx.get("whip_smear_alpha", 0.0) > 0.02:
        scr_pts = []
        for pt_j, tilt_j, dx_j, dy_j in fx["whip_smear_pts"]:
            px_j = float(px) + fd * dx_j * sc
            py_j = base_py + dy_j * sc
            scr_pts.append(
                cm.design_to_screen(pt_j, px_j, py_j, sc, float(gy), tilt_deg=fd * tilt_j, upper_body=True)
            )
        d_whip = _tapered_arc_path(scr_pts, max_half_w=17.0 * fx_sc)
        front_fx.append(
            shots.motion_smear(
                d_whip, color=SOLAR_GOLD, alpha=fx["whip_smear_alpha"],
                width=24.0 * fx_sc, edge_color="#f7edd8", speed_streaks=True,
            )
        )

    # 4. Vel blazing golden spear-flight streak (post-release in side view)
    if w_kind == "vel" and ws.get("released"):
        fu = float(ws["flight_u"])
        rel_px = float(px) + fd * ws["release_dx"] * sc
        rel_py = base_py + ws["release_dy"] * sc
        rel_scr = cm.design_to_screen(
            ws["release_design"], rel_px, rel_py, sc, float(gy),
            tilt_deg=fd * ws["release_tilt"], lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True,
        )
        trail_start_u = max(0.0, fu - 0.56)
        tx0 = rel_scr[0] + (55.0 + 640.0 * trail_start_u) * fx_sc * fd
        ty0 = rel_scr[1] + (-56.0 * math.sin(math.pi * min(1.0, trail_start_u * 0.90)) - 14.0 * trail_start_u) * fx_sc
        front_fx.append(_vel_flight_streak_svg(tx0, ty0, tip_scr[0], tip_scr[1], fu, sc=fx_sc))

        if fx.get("release_burst_u", -1.0) >= 0.0:
            front_fx.append(
                cm._spark_burst(
                    rel_scr[0] + fd * 24.0 * fx_sc, rel_scr[1],
                    fx["release_burst_u"], scale=1.22 * fx_sc,
                    color="#f5e5c2", accent=SOLAR_ORANGE, seed=11,
                )
            )

    # 5. Bhala low sweep & horizontal thrust smears
    for key_pts, key_a, col_s, hw_s in (
        ("sweep_smear_pts", "sweep_smear_alpha", "#f2d8a4", 28.0),
        ("thrust_smear_pts", "thrust_smear_alpha", "#dde2d6", 20.0),
    ):
        pts_d = fx.get(key_pts)
        if pts_d and fx.get(key_a, 0.0) > 0.02:
            scr_pts = []
            for pt_j, tilt_j, dx_j, dy_j in pts_d:
                px_j = float(px) + fd * dx_j * sc
                py_j = base_py + dy_j * sc
                scr_pts.append(
                    cm.design_to_screen(pt_j, px_j, py_j, sc, float(gy), tilt_deg=fd * tilt_j, upper_body=True)
                )
            scr_pts[-1] = tip_scr
            d_sm = _tapered_arc_path(scr_pts, max_half_w=hw_s * fx_sc)
            front_fx.append(
                shots.motion_smear(
                    d_sm, color=col_s, alpha=fx[key_a],
                    width=hw_s * 1.3 * fx_sc, edge_color="#f7edd8", speed_streaks=True,
                )
            )

    # 6. Render the dynamic 2.5D polearm itself!
    if w_kind == "trishula":
        front_fx.append(
            _trishula_svg(
                w_cx, w_cy, w_scr_deg, sc,
                glow=ws.get("glow", 0.0),
                ribbon_dir=ws.get("ribbon_dir", (-fd, 0.3)),
                flutter_phase=ws.get("flutter_phase", 0.0),
                ribbon_speed=ws.get("ribbon_speed", 0.0),
                ribbon_spiral=ws.get("ribbon_spiral", 0.0),
                tip_glint=ws.get("tip_glint", 0.0),
                prong_lightning=ws.get("prong_lightning", 0.0),
            )
        )
    elif w_kind == "trishula_foreshortened":
        rear_s = _to_scr(ws.get("rear_design", hn_des), upper=True)
        front_s = _to_scr(ws.get("front_design", hf_des), upper=True)
        front_fx.append(
            _trishula_foreshortened_svg(
                rear_s, front_s,
                thrust_z=ws.get("thrust_z", 0.7),
                sc=sc,
                roll_deg=ws.get("roll_deg", 0.0),
                glow=ws.get("glow", 0.85),
                flutter_phase=ws.get("flutter_phase", 0.0),
                prong_lightning=ws.get("prong_lightning", 0.8),
                energy_ring_u=ws.get("energy_ring_u", -1.0),
            )
        )
    elif w_kind == "vel":
        front_fx.append(
            _vel_spear_svg(
                w_cx, w_cy, w_scr_deg, sc,
                glow=ws.get("glow", 0.0),
                pennant_wave=ws.get("pennant_wave", 0.0),
                blazing=bool(ws.get("released") or ws.get("blazing")),
            )
        )
    elif w_kind == "vel_foreshortened":
        rear_s = _to_scr(ws.get("rear_design", hn_des), upper=True)
        front_s = _to_scr(ws.get("front_design", hf_des), upper=True)
        front_fx.append(
            _vel_foreshortened_svg(
                rear_s, front_s,
                thrust_z=ws.get("thrust_z", 0.75),
                sc=sc,
                roll_deg=ws.get("roll_deg", 0.0),
                glow=ws.get("glow", 0.90),
                pennant_wave=ws.get("pennant_wave", 0.0),
                energy_ring_u=ws.get("energy_ring_u", -1.0),
                blazing=bool(ws.get("blazing", True)),
            )
        )
    elif w_kind == "bhala":
        front_fx.append(
            _bhala_spear_svg(
                w_cx, w_cy, w_scr_deg, sc,
                tassel_lag_deg=ws.get("tassel_lag_deg", 0.0),
                tip_glow=ws.get("tip_glow", 0.0),
            )
        )
    elif w_kind == "bhala_foreshortened":
        rear_s = _to_scr(ws.get("rear_design", hn_des), upper=True)
        front_s = _to_scr(ws.get("front_design", hf_des), upper=True)
        front_fx.append(
            _bhala_foreshortened_svg(
                rear_s, front_s,
                thrust_z=ws.get("thrust_z", 0.75),
                sc=sc,
                roll_deg=ws.get("roll_deg", 0.0),
                energy_ring_u=ws.get("energy_ring_u", -1.0),
            )
        )

    # 7. Hand knuckle grip caps over shaft so BOTH hands authentically wrap around the polearm!
    if ws.get("grip_far"):
        front_fx.append(_hand_grip_cap_svg(hf_scr[0], hf_scr[1], w_scr_deg, skin_base, fx_sc, scale_mul=0.92))
    if ws.get("grip_near"):
        front_fx.append(_hand_grip_cap_svg(hn_scr[0], hn_scr[1], w_scr_deg, skin_base, fx_sc, scale_mul=1.0))

    # 8. Ground impact & dust FX
    if fx.get("plant_ring_u", -1.0) >= 0.0:
        pu = fx["plant_ring_u"]
        p_fade = (1.0 - pu) ** 1.15
        rx_p = (28.0 + 135.0 * (1.0 - (1.0 - pu) ** 2)) * fx_sc
        front_fx.append(
            f'<ellipse cx="{butt_scr[0]:.1f}" cy="{gy:.1f}" rx="{rx_p:.1f}" ry="{rx_p * 0.24:.1f}" '
            f'fill="none" stroke="{SOLAR_GOLD}" stroke-width="{max(2.0, 8.5 * (1.0 - 0.58 * pu) * fx_sc):.1f}" '
            f'stroke-opacity="{0.90 * p_fade:.3f}"/>'
            f'<ellipse cx="{butt_scr[0]:.1f}" cy="{gy:.1f}" rx="{rx_p * 0.72:.1f}" ry="{rx_p * 0.17:.1f}" '
            f'fill="none" stroke="{DIVINE_BLUE_L}" stroke-width="{max(1.4, 4.5 * (1.0 - 0.58 * pu) * fx_sc):.1f}" '
            f'stroke-opacity="{0.82 * p_fade:.3f}"/>'
        )
    if fx.get("plant_dust_u", -1.0) >= 0.0:
        pu = fx["plant_dust_u"]
        front_fx.append(shots.step_dust(butt_scr[0] - 14 * fx_sc, float(gy), direction=1, progress=pu, scale=1.35 * fx_sc, seed=5))
        front_fx.append(shots.step_dust(butt_scr[0] + 14 * fx_sc, float(gy), direction=-1, progress=pu, scale=1.35 * fx_sc, seed=11))

    if fx.get("earth_lightning_u", -1.0) >= 0.0:
        eu = fx["earth_lightning_u"]
        plant_x = butt_scr[0]
        front_fx.append(shots.step_dust(plant_x - 26 * fx_sc, float(gy), direction=1, progress=eu, scale=1.55 * fx_sc, seed=7))
        front_fx.append(shots.step_dust(plant_x + 26 * fx_sc, float(gy), direction=-1, progress=eu, scale=1.55 * fx_sc, seed=13))
        if fx.get("earth_impact_u", -1.0) >= 0.0:
            front_fx.append(
                shots.impact_frame(
                    w=w, h=h, cx=plant_x, cy=float(gy) - 18.0 * fx_sc,
                    t=fx["earth_impact_u"],
                    color=DIVINE_BLUE_L, accent=SOLAR_GOLD,
                    scale=0.64 * fx_sc, flash=(fx["earth_impact_u"] < 0.22), seed=21,
                )
            )
        front_fx.append(_earth_lightning_shockwave_svg(plant_x, float(gy), eu, scale=1.12 * fx_sc))

    if fx.get("sweep_dust_u", -1.0) >= 0.0:
        su = fx["sweep_dust_u"]
        front_fx.append(shots.step_dust(tip_scr[0] - fd * 24 * fx_sc, float(gy), direction=fd, progress=su, scale=1.75 * fx_sc, seed=4))
        front_fx.append(shots.step_dust(eff_px + fd * 42 * fx_sc, float(gy), direction=fd, progress=su, scale=1.40 * fx_sc, seed=15))

    if fx.get("pierce_ring_u", -1.0) >= 0.0:
        front_fx.append(_pierced_air_ring_svg(tip_scr[0], tip_scr[1], fd, fx["pierce_ring_u"], scale=1.18 * fx_sc))

    if fx.get("dust_foot") and fx.get("dust_progress", -1.0) >= 0.0:
        df_pt = front_foot_scr if fx["dust_foot"] == "front" else back_foot_scr
        dust_dir = fd if fx["dust_foot"] == "back" else -fd
        front_fx.append(
            shots.step_dust(
                df_pt[0], df_pt[1],
                direction=dust_dir,
                progress=fx["dust_progress"],
                scale=1.35 * fx_sc,
                seed=9 if fd > 0 else 23,
            )
        )

    return dict(
        fig_svg=fig_svg,
        back_fx="".join(back_fx),
        front_fx="".join(front_fx),
        anchors=dict(
            weapon_center=(w_cx, w_cy),
            weapon_tip=tip_scr,
            weapon_butt=butt_scr,
            hand_near=hn_scr,
            hand_far=hf_scr,
            front_foot=front_foot_scr,
            back_foot=back_foot_scr,
            root_x=eff_px,
            ground_y=float(gy),
            view=nv,
        ),
    )


def polearm_frame(
    move,
    phase,
    figure_kwargs=None,
    w=1280,
    h=720,
    facing=1,
    sc=0.38,
    bg=None,
    ground=0.88,
    px=None,
    palette="dusk",
    boil=0,
    view="side",
    **move_kw,
):
    """Render a complete standalone SVG frame for any polearm technique in `MOVES`
    in `view="side"` (default), `view="front"`, or `view="three_quarter"`."""
    if move not in MOVES:
        raise ValueError(f"Unknown polearm move '{move}'. Choose from: {tuple(MOVES)}")
    try:
        _ph = float(phase)
        phase = _ph if math.isfinite(_ph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5

    nv = _norm_view(view)
    W, H = int(w), int(h)
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    gy = H * float(ground)

    if px is None:
        if nv in ("front", "three_quarter"):
            px = W * 0.50
        elif move == "vel_javelin_throw":
            px = W * (0.31 if facing > 0 else 0.69)
        elif move in ("bhala_sweep_thrust", "trishula_forward_thrust", "vel_spin_thrust"):
            px = W * (0.38 if facing > 0 else 0.62)
        else:
            px = W * (0.45 if facing > 0 else 0.55)

    state = MOVES[move](phase, facing=facing, view=nv, **move_kw)
    res = render_polearm_fighter(
        state, px, gy, sc=eff_sc, figure_kwargs=figure_kwargs, uid=_uid("pf"), w=W, h=H
    )
    bg_svg = bg if bg is not None else cm.combat_backdrop(W, H, gy=gy, palette=palette)

    shake = state["fx_spec"].get("camera_shake", 0.0) * res_k
    inner = bg_svg + res["back_fx"] + res["fig_svg"] + res["front_fx"]
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=float(phase) * 12.0)
    return scene([], bg=inner, w=W, h=H, boil=boil)


USAGE_NOTES = """weapon_polearms.py (v69.0.0 Museum-Grade Polearms Arsenal)
- Upgraded museum-grade polearm renderers with sculpted dual-tone metallic bevels,
  lotus-carved collars with ruby/emerald jewels, braided crimson-gold silk shaft wraps,
  engraved gold filigree ridges, sacred tied Damaru & zari-trimmed ribbons on Trishula,
  and warm-ivory edge specular glints (strict warm grainy Shin-chan crayon palette).
- Supported polearms via `polearm_asset_svg(kind, ...)` and registered in `crayon_human.PROPS`:
  'trishula' ('trishula_d', 'trident'), 'vel', 'parashu' ('parashu_mirrored'),
  'shakti_spear' ('shakti', 'vahni_shakti'), 'ankusha', 'hala', and 'bhala'.
- All 6 choreography techniques in `MOVES` and `polearm_frame(...)` remain 100% backward
  compatible across view='side', 'three_quarter', and 'front' with NaN/Inf safety and
  unique per-call SVG gradient IDs.
"""
