"""weapon_archery.py — Lane 12: Front-View + 3/4-View + Side-View Indian Archery & Celestial Astras.

Built on top of kit_v9.0.0_realistic_side_anatomy (`crayon_human`, `combat_motion`,
`myth_beings`, `myth_regalia`, `anim`, and `shots`).

4 Distinct Indian Archery & Celestial Astra Techniques — ALL working cleanly in
`view="front"`, `view="three_quarter"` (or `"3/4"`), AND `view="side"`:
  1. `rapid_arrow_volley(phase, facing=1, glow_color="#f2d17c", view="side")`:
     Arjuna / Rama rapid-fire archery — quick quiver-reach -> cheek-anchored draw ->
     crisp string-release recoil repeated smoothly, with 3 staggered glowing arrows
     streaking in side/3-4 view or erupting in a dramatic perspective multi-arrow fan
     volley toward the viewer in front view.
  2. `brahmastra_invoke(phase, facing=1, view="side", astra_kind="brahmastra")`:
     Iconic Puranic mantra invocation — holding the arrow near brow/lips as sacred
     golden mantra rings & lotus-head `Brahmastra` (or fiery `Agneyastra`) ignite ->
     full heavy bow flex with cheek-anchor lock & focused squinting eyes -> blazing
     solar-beam arrow launch (side/3-4 beam or point-on perspective surge toward viewer).
  3. `pashupata_summon(phase, facing=1, view="side")`:
     Summoning the emerald-Naga `Pashupata` trishula-arrow onto the bowstring with
     crackling silver-blue plasma lightning and Shiva crescent aura -> devastating launch
     (side/3-4 or point-on front-view cosmic trishula surge).
  4. `kneeling_snipe_shot(phase, facing=1, elev_deg=40.0, glow_color="#f2d17c", view="side")`:
     Grounded one-knee archery stance aiming 40 deg upward at an aerial target (flexing
     bow, taut V-string locked to cheek-anchored draw hand, upward streaking arrow & recoil)
     in side, 3/4, and front hero-kneel views.

Clean API (100% backward compatible):
  - `MOVES`: dict mapping move name -> state builder function(phase, facing=1, view="side", **kw)
  - `render_archer(state, px, gy, sc=0.38, ..., view=None)` -> dict of SVG layers & anchors
  - `archery_frame(move, phase, figure_kwargs=None, w=1280, h=720, ..., view="side")` -> complete SVG
"""

import itertools
import math
import os
import random
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

# Also allow importing from the base kit when run from a separate patch directory
_BASE_KIT_CANDIDATES = [
    # (portable self-contained kit path)
]
for _cand in _BASE_KIT_CANDIDATES:
    _cand_abs = os.path.abspath(_cand)
    if os.path.isdir(_cand_abs) and _cand_abs not in sys.path:
        sys.path.append(_cand_abs)

import anim
import combat_motion as cm
import crayon_human as ch
from crayon_human import Figure, scene
import myth_beings as mb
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

DESIGN_HEAD_X = cm.DESIGN_HEAD_X
DESIGN_HEAD_Y = cm.DESIGN_HEAD_Y
DESIGN_SHOULDER_Y = cm.DESIGN_SHOULDER_Y
DESIGN_GROUND_Y = cm.DESIGN_GROUND_Y
LEG_L1 = cm.LEG_L1
LEG_L2 = cm.LEG_L2
ARM_UL = cm.ARM_UL
ARM_FL = cm.ARM_FL

# v9 realistic side face cheek/jawline anchor reference (eye_y=748, nose_y=795, chin_y=892, jaw_x=628)
SIDE_CHEEK_ANCHOR_Y = 856.0


def _uid(prefix="arc"):
    return f"{prefix}_{next(_UID)}"


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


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
    return cm._ease(u, name)


def _kf_dict(keys, t):
    return cm._kf_dict(keys, t)


def _norm_view(view):
    """Normalize view parameter to 'front', 'three_quarter', or 'side'."""
    if view is None:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if vn in ("front", "f", "frontal", "straight"):
        return "front"
    if vn in ("3_4", "34", "three_quarter", "threequarter", "tq", "quarter"):
        return "three_quarter"
    return "side"


# --------------------------------------------------------------------------- EXACT MULTI-VIEW ARM IK & LEG KINEMATICS
def side_arm_ik(which, facing, target_pt, ul=ARM_UL, fl=ARM_FL, dy=0.0):
    """Exact 2-bone IK for crayon_human side-view arm returning (u_ang, f_ang) with f_ang >= u_ang + 6.5.
    Guarantees the rendered wrist lands precisely on `target_pt` in design space."""
    fd = 1 if facing >= 0 else -1
    is_far = (which == "far")
    sx = DESIGN_HEAD_X + (fd * 14.0 if is_far else -fd * 10.0)
    sy = DESIGN_SHOULDER_Y + float(dy)
    dx_f = fd * (float(target_pt[0]) - sx)
    dy_d = float(target_pt[1]) - sy

    d = math.hypot(dx_f, dy_d)
    max_d = ul + fl - 4.0
    min_d = abs(ul - fl) + 12.0
    if d > max_d:
        s = max_d / d
        dx_f *= s
        dy_d *= s
        d = max_d
    elif d < min_d:
        s = min_d / max(d, 1e-6)
        dx_f *= s
        dy_d *= s
        d = min_d

    cos_al = _clamp((ul * ul + d * d - fl * fl) / (2.0 * ul * d), -1.0, 1.0)
    al = math.acos(cos_al)
    phi = math.atan2(dx_f, dy_d)
    u_rad = phi - al
    ex_f = ul * math.sin(u_rad)
    ey_d = ul * math.cos(u_rad)
    f_rad = math.atan2(dx_f - ex_f, dy_d - ey_d)

    u_deg = math.degrees(u_rad)
    f_deg = math.degrees(f_rad)
    while f_deg < u_deg + 6.5:
        f_deg += 360.0
    while f_deg - u_deg > 350.0:
        f_deg -= 360.0
    if f_deg < u_deg + 6.5:
        f_deg = u_deg + 6.5
    return round(u_deg, 2), round(f_deg, 2)


def front_arm_ik(side, target_pt, ul=ARM_UL, fl=ARM_FL, sw=140.0, dy=0.0, elbow_out=1.0):
    """Exact 2-bone IK for crayon_human front/3-4 `Arm(side, upper, fore, ul, fl)` matching `Arm.joints(sw)`.

    `side`: 'L' (viewer's left, sd=-1) or 'R' (viewer's right, sd=+1).
    `elbow_out`: +1.0 bends elbow outward away from torso; -1.0 bends elbow downward/inward.
    Returns `(upper_deg, fore_deg)`.
    """
    sd = -1.0 if side == "L" else 1.0
    sx = 540.0 + sd * float(sw)
    sy = 985.0 + float(dy)
    dx_o = sd * (float(target_pt[0]) - sx)
    dy_d = float(target_pt[1]) - sy

    d = math.hypot(dx_o, dy_d)
    max_d = ul + fl - 3.0
    min_d = abs(ul - fl) + 10.0
    if d > max_d:
        s = max_d / d
        dx_o *= s
        dy_d *= s
        d = max_d
    elif d < min_d:
        s = min_d / max(d, 1e-6)
        dx_o *= s
        dy_d *= s
        d = min_d

    cos_al = _clamp((ul * ul + d * d - fl * fl) / (2.0 * ul * d), -1.0, 1.0)
    al = math.acos(cos_al)
    phi = math.atan2(dx_o, dy_d)
    # Pick candidate elbow solution that pushes elbow further outward (larger ex_o) when elbow_out > 0
    cand1 = phi + al
    cand2 = phi - al
    e1_x = ul * math.sin(cand1)
    e2_x = ul * math.sin(cand2)
    if elbow_out >= 0:
        u_rad = cand1 if e1_x >= e2_x else cand2
    else:
        u_rad = cand1 if e1_x <= e2_x else cand2

    ex_o = ul * math.sin(u_rad)
    ey_d = ul * math.cos(u_rad)
    f_rad = math.atan2(dx_o - ex_o, dy_d - ey_d)
    return round(math.degrees(u_rad), 2), round(math.degrees(f_rad), 2)


def front_arm_joints_design(side, upper_deg, fore_deg, ul=ARM_UL, fl=ARM_FL, sw=140.0, dy=0.0):
    """Exact design-space `(S, E, W)` matching `crayon_human.Arm.joints(sw)`."""
    sd = -1.0 if side == "L" else 1.0
    sx = 540.0 + sd * float(sw)
    sy = 985.0 + float(dy)
    ex = sx + sd * ul * math.sin(math.radians(upper_deg))
    ey = sy + ul * math.cos(math.radians(upper_deg))
    wx = ex + sd * fl * math.sin(math.radians(fore_deg))
    wy = ey + fl * math.cos(math.radians(fore_deg))
    return (sx, sy), (ex, ey), (wx, wy)


def _tq_sw(side, facing, build=1.0):
    """Exact shoulder half-width used by `crayon_human.Figure._arms_tq()`."""
    sd = -1 if side == "L" else 1
    fd = 1 if facing >= 0 else -1
    is_far = (sd == fd)
    sw = 148.0 * float(build)
    return (sw * (0.72 if is_far else 0.94)) - 6.0


def _horizontal_draw_ik(facing, bow_u, bow_f, pullback_dist):
    """Solve exact near-arm (u_ang, f_ang) so draw_hand sits at the EXACT same Y as bow_hand,
    keeping the bow dead vertical and the nocked arrow dead horizontal (cheek-anchored in v9)."""
    fd = 1 if facing >= 0 else -1
    _, _, bow_w = cm.arm_joints_design("far", facing, bow_u, bow_f)
    target = (bow_w[0] - fd * float(pullback_dist), bow_w[1])
    return side_arm_ik("near", facing, target)


def _cheek_anchor_bow_angles(facing, target_y=SIDE_CHEEK_ANCHOR_Y):
    """Compute side-view bow-arm (u_f, f_f) so bow_hand sits cleanly at `target_y` (v9 cheek/jawline height)."""
    # At u_f=106.0, f_f=112.5: y = 984 + 200*cos(106) + 198*cos(112.5) = 984 - 55.1 - 75.8 = 853.1
    dy = float(target_y) - 853.1
    delta = -dy * 0.145
    return round(106.0 + delta, 2), round(112.5 + delta, 2)


def build_kneeling_legs(facing, recoil=0.0):
    """Exact grounded one-knee archery stance legs for crayon_human._legs_side.

    Returns (legs_dict, hip_h) where:
      - Front leg is planted forward at ~90 deg knee bend with foot flat on ground `gy`.
      - Back knee rests directly on ground `gy`, with back shin trailing along the ground
        and back toes braced.
      - `hip_h` is exact vertical drop so both front foot and back knee touch `gy`.
    """
    front_th = 76.5 - 2.2 * recoil
    front_sh = -5.5 - 1.5 * recoil
    front_ay = 1310.0 + LEG_L1 * math.cos(math.radians(front_th)) + LEG_L2 * math.cos(math.radians(front_sh))

    back_th = -10.5 - 1.8 * recoil
    back_sh = -86.5
    front_leg = dict(thigh=round(front_th, 2), shin=round(front_sh, 2), lift=0.0, foot=0.0)
    back_leg = dict(thigh=round(back_th, 2), shin=round(back_sh, 2), lift=0.0, foot=74.0)

    hip_h = 540.0 - (1850.0 - front_ay)
    legs = {"R": front_leg, "L": back_leg} if facing >= 0 else {"L": front_leg, "R": back_leg}
    return legs, round(hip_h, 2)


def build_front_stance_legs(spread=14.0, crouch=0.0):
    """Grounded wide heroic front-view archery stance legs for `crayon_human._legs`.
    Returns `(legs_dict, hip_h)` keeping both feet cleanly grounded at `gy`."""
    th = float(spread) + 4.0 * float(crouch)
    sh = -float(spread) * 0.35 - 3.0 * float(crouch)
    ay = 1310.0 + LEG_L1 * math.cos(math.radians(th)) + LEG_L2 * math.cos(math.radians(sh))
    hip_h = 540.0 - (1850.0 - ay)
    legs = {
        "L": dict(thigh=round(th, 2), shin=round(sh, 2), lift=0.0),
        "R": dict(thigh=round(th, 2), shin=round(sh, 2), lift=0.0),
    }
    return legs, round(hip_h, 2)


# --------------------------------------------------------------------------- CUT-PAPER ARCHERY & ASTRA VISUAL HELPERS
def _back_quiver_svg(facing=1, arrows_visible=4, view="side"):
    """Museum-grade Indian Tunira (quiver) mounted on Figure's `back` layer in design space.
    Features chased temple-gold bands, lotus boss medallion, and multi-layered barbed feather fletching.
    Adapts cleanly across side, three_quarter, and front views."""
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1

    if v == "front":
        qx = DESIGN_HEAD_X + fd * 108.0
        qy = 990.0
        rot = fd * 28.0
    elif v == "three_quarter":
        qx = DESIGN_HEAD_X - fd * 88.0
        qy = 1020.0
        rot = -fd * 26.0
    else:
        qx = DESIGN_HEAD_X - fd * 62.0
        qy = 1045.0
        rot = -fd * 24.0

    gid_q = _uid("tun")
    parts = [
        f'<g transform="translate({qx:.1f} {qy:.1f}) rotate({rot:.1f})">',
        f'<defs><linearGradient id="{gid_q}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#6a2c1b"/>'
        f'<stop offset="35%" stop-color="#9e4c2e"/>'
        f'<stop offset="72%" stop-color="#7c3620"/>'
        f'<stop offset="100%" stop-color="#4e1e12"/>'
        f'</linearGradient></defs>',
    ]

    arrow_specs = [
        (-22, -166, "#d83c2c", "#f5e6ce"),
        (-8,  -182, "#f5e6ce", "#e0b44a"),
        (8,   -174, "#c8322c", "#f2d17c"),
        (20,  -160, "#e5b646", "#d83c2c"),
    ][: max(0, int(_safe_float(arrows_visible, 4)))]
    for ax, top_y, fcol, fcol2 in arrow_specs:
        parts.append(
            f'<line x1="{ax}" y1="-98" x2="{ax}" y2="{top_y}" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<line x1="{ax}" y1="-98" x2="{ax}" y2="{top_y}" stroke="#d69c48" stroke-width="5.5" stroke-linecap="round"/>'
            f'<line x1="{ax - 1.5:.1f}" y1="-98" x2="{ax - 1.5:.1f}" y2="{top_y}" stroke="#f4e0b8" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>'
            # Layered barbed vane feathers
            f'<path d="M{ax - 14} {top_y + 24} L{ax - 10} {top_y + 12} L{ax - 13} {top_y + 6} Q{ax} {top_y - 26} {ax + 13} {top_y + 6} '
            f'L{ax + 10} {top_y + 12} L{ax + 14} {top_y + 24} Q{ax} {top_y + 12} {ax - 14} {top_y + 24} Z" '
            f'fill="{fcol}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M{ax - 8} {top_y + 16} Q{ax} {top_y - 14} {ax + 8} {top_y + 16} Q{ax} {top_y + 8} {ax - 8} {top_y + 16} Z" '
            f'fill="{fcol2}" opacity="0.72" stroke="none"/>'
            f'<line x1="{ax}" y1="{top_y - 14}" x2="{ax}" y2="{top_y + 20}" stroke="{INK}" stroke-width="2.2" opacity="0.55"/>'
            # Gold silk nock wrap
            f'<rect x="{ax - 5}" y="{top_y + 20}" width="10" height="7" rx="2" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
        )

    parts.append(
        f'<path d="M-38 -104 L38 -104 L29 118 Q0 140 -29 118 Z" fill="url(#{gid_q})" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
        f'<path d="M-24 -94 L-18 110" fill="none" stroke="#d48c5c" stroke-width="7.5" stroke-linecap="round" opacity="0.58"/>'
        # Chased temple-gold upper, mid, and lower filigree bands
        f'<rect x="-40" y="-88" width="80" height="26" rx="5" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>'
        f'<line x1="-36" y1="-81" x2="36" y2="-81" stroke="{GOLD_L}" stroke-width="2.4" opacity="0.88"/>'
        f'<line x1="-36" y1="-69" x2="36" y2="-69" stroke="{GOLD_D}" stroke-width="2.4" opacity="0.85"/>'
        f'<rect x="-35" y="-12" width="70" height="16" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
        f'<line x1="-30" y1="-4" x2="30" y2="-4" stroke="{GOLD_D}" stroke-width="2.2" stroke-dasharray="5 5"/>'
        f'<rect x="-33" y="56" width="66" height="22" rx="5" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>'
        f'<line x1="-29" y1="63" x2="29" y2="63" stroke="{GOLD_L}" stroke-width="2.2" opacity="0.86"/>'
        # Embossed lotus ruby cabochon
        f'<circle cx="0" cy="-75" r="8.5" fill="{GOLD_L}" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="-75" r="5.6" fill="#d83c2c" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="-2" cy="-77" r="2.1" fill="#f7edd8" stroke="none"/>'
        # Gold tassel finial at base
        f'<circle cx="0" cy="132" r="9.5" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
        f'<circle cx="-2.5" cy="129.5" r="2.8" fill="#f7edd8" stroke="none"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _star_mote(x, y, r=6.0, col="#f6ead0", op=0.9):
    r2 = r * 0.28
    return (
        f'<path d="M{x:.1f} {y - r:.1f} Q{x + r2:.1f} {y - r2:.1f} {x + r:.1f} {y:.1f} '
        f'Q{x + r2:.1f} {y + r2:.1f} {x:.1f} {y + r:.1f} '
        f'Q{x - r2:.1f} {y + r2:.1f} {x - r:.1f} {y:.1f} '
        f'Q{x - r2:.1f} {y - r2:.1f} {x:.1f} {y - r:.1f} Z" fill="{col}" stroke="none" opacity="{op:.2f}"/>'
    )


def _mantra_rings_svg(cx, cy, t, radius=88.0, sc=1.0, intensity=1.0, palette="gold"):
    """Sacred rotating Vedic mantra rings with lotus petals and Devanagari-inspired rune beads."""
    if intensity <= 0.02:
        return ""
    r = radius * sc
    gid = _uid("mnt")
    if palette == "plasma":
        c_core, c_mid, c_edge = "#f5ebd8", "#80a7aa", "#62828c"
    elif palette == "fire":
        c_core, c_mid, c_edge = "#f5e6c4", "#e29232", "#d83c2c"
    else:
        c_core, c_mid, c_edge = "#f7edd8", "#f0c45a", "#d97834"

    rot1 = t * 140.0
    rot2 = -t * 95.0
    parts = [
        f'<g class="fx-mantra-rings" opacity="{_clamp01(intensity):.3f}" pointer-events="none">',
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{c_core}" stop-opacity="0.72"/>'
        f'<stop offset="52%" stop-color="{c_mid}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{c_edge}" stop-opacity="0"/>'
        f'</radialGradient></defs>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.38:.1f}" fill="url(#{gid})"/>',
    ]

    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot1:.1f})">')
    parts.append(
        f'<circle r="{r:.1f}" fill="none" stroke="{c_mid}" stroke-width="{3.4 * sc:.1f}" opacity="0.86"/>'
        f'<circle r="{r * 0.88:.1f}" fill="none" stroke="{c_core}" stroke-width="{1.8 * sc:.1f}" '
        f'stroke-dasharray="{5.0 * sc:.1f} {7.0 * sc:.1f}" opacity="0.92"/>'
    )
    n_petals = 12
    for i in range(n_petals):
        a = i * 2.0 * math.pi / n_petals
        a1, a2 = a - 0.19, a + 0.19
        px1, py1 = r * 0.88 * math.cos(a1), r * 0.88 * math.sin(a1)
        px2, py2 = r * 0.88 * math.cos(a2), r * 0.88 * math.sin(a2)
        tx, ty = r * 1.15 * math.cos(a), r * 1.15 * math.sin(a)
        parts.append(
            f'<path d="M{px1:.1f} {py1:.1f} Q{tx:.1f} {ty:.1f} {px2:.1f} {py2:.1f}" '
            f'fill="none" stroke="{c_core}" stroke-width="{2.2 * sc:.1f}" opacity="0.82"/>'
        )
    parts.append("</g>")

    parts.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot2:.1f})">')
    r_in = r * 0.64
    parts.append(
        f'<circle r="{r_in:.1f}" fill="none" stroke="{c_edge}" stroke-width="{2.8 * sc:.1f}" opacity="0.76"/>'
        f'<circle r="{r_in * 0.82:.1f}" fill="none" stroke="{c_core}" stroke-width="{1.6 * sc:.1f}" opacity="0.88"/>'
    )
    for i in range(8):
        a = i * math.pi / 4.0
        gx, gy = r_in * math.cos(a), r_in * math.sin(a)
        parts.append(
            f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{2.8 * sc:.1f}" fill="{c_core}" stroke="{c_edge}" stroke-width="{1.0 * sc:.1f}"/>'
        )
    parts.append("</g>")

    for i in range(6):
        a = i * math.pi / 3.0 + t * 2.1
        sr = (6.5 if i % 2 == 0 else 4.2) * sc
        parts.append(_star_mote(cx + r * 1.18 * math.cos(a), cy + r * 1.18 * math.sin(a), sr, c_core, 0.9))

    parts.append("</g>")
    return "".join(parts)


def _shiva_crescent_aura_svg(cx, cy, t, sc=1.0, intensity=1.0):
    """Luminous Shiva crescent-moon & cosmic indigo prabhamandala behind the archer during Pashupata summon."""
    if intensity <= 0.02:
        return ""
    gid = _uid("shv")
    r = 152.0 * sc
    pulse = 1.0 + 0.04 * math.sin(t * 14.0)
    parts = [
        f'<g class="fx-shiva-aura" opacity="{_clamp01(intensity):.3f}" pointer-events="none">',
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f2e9d6" stop-opacity="0.60"/>'
        f'<stop offset="42%" stop-color="#7299a0" stop-opacity="0.36"/>'
        f'<stop offset="76%" stop-color="#586d7c" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="#1a2468" stop-opacity="0"/>'
        f'</radialGradient></defs>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.48 * pulse:.1f}" fill="url(#{gid})"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.96:.1f}" fill="none" stroke="#82a9aa" '
        f'stroke-width="{3.4 * sc:.1f}" opacity="0.68"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.84:.1f}" fill="none" stroke="#ede6d6" '
        f'stroke-width="{2.2 * sc:.1f}" stroke-dasharray="{7 * sc:.1f} {10 * sc:.1f}" opacity="0.80"/>',
    ]
    # Prominent glowing waxing crescent moon crowning the aura cleanly above the archer's crown
    mcx, mcy = cx, cy - r * 0.88
    mr = 54.0 * sc
    cres_d = (
        f"M{mcx - mr * 0.94:.1f} {mcy - mr * 0.22:.1f} "
        f"A{mr:.1f} {mr:.1f} 0 1 0 {mcx + mr * 0.94:.1f} {mcy - mr * 0.22:.1f} "
        f"A{mr * 0.84:.1f} {mr * 0.68:.1f} 0 1 1 {mcx - mr * 0.94:.1f} {mcy - mr * 0.22:.1f} Z"
    )
    parts.append(
        f'<path d="{cres_d}" fill="#7fa6a9" opacity="0.52" stroke="#7fa6a9" stroke-width="{9.0 * sc:.1f}" stroke-linejoin="round"/>'
        f'<path d="{cres_d}" fill="#f7edd8" stroke="#87aeac" stroke-width="{2.4 * sc:.1f}" stroke-linejoin="round"/>'
    )
    for i in range(8):
        a = i * math.pi / 4.0 + t * 1.4
        parts.append(_star_mote(cx + r * 1.08 * math.cos(a), cy + r * 1.08 * math.sin(a), 5.8 * sc, "#f2e9d6", 0.88))
    parts.append("</g>")
    return "".join(parts)


def _plasma_lightning_svg(p0, p1, seed=1, sc=1.0, branches=2, intensity=1.0):
    """Crackling silver-blue plasma lightning bolt between p0 and p1 with white-hot core."""
    if intensity <= 0.02:
        return ""
    g = random.Random(int(seed))
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / dist, dx / dist
    segs = 6
    pts = [(x0, y0)]
    for i in range(1, segs):
        u = i / float(segs)
        jit = g.uniform(-1.0, 1.0) * min(24.0 * sc, dist * 0.16)
        pts.append((x0 + dx * u + nx * jit, y0 + dy * u + ny * jit))
    pts.append((x1, y1))

    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{px:.1f} {py:.1f}" for px, py in pts[1:])
    out = [
        f'<g opacity="{_clamp01(intensity):.3f}" pointer-events="none">',
        f'<path d="{d}" fill="none" stroke="#6b939c" stroke-width="{7.2 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.45"/>',
        f'<path d="{d}" fill="none" stroke="#b4ccc6" stroke-width="{3.6 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>',
        f'<path d="{d}" fill="none" stroke="#f7edd8" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.98"/>',
    ]
    for _ in range(branches):
        idx = g.randint(1, segs - 2)
        bx, by = pts[idx]
        ang = math.atan2(dy, dx) + g.uniform(-1.1, 1.1)
        blen = dist * g.uniform(0.18, 0.34)
        mx = bx + math.cos(ang) * blen * 0.5 + g.uniform(-8, 8) * sc
        my = by + math.sin(ang) * blen * 0.5 + g.uniform(-8, 8) * sc
        ex = bx + math.cos(ang) * blen
        ey = by + math.sin(ang) * blen
        bd = f"M{bx:.1f} {by:.1f} L{mx:.1f} {my:.1f} L{ex:.1f} {ey:.1f}"
        out.append(
            f'<path d="{bd}" fill="none" stroke="#7ea5a8" stroke-width="{3.4 * sc:.1f}" stroke-linecap="round" opacity="0.58"/>'
            f'<path d="{bd}" fill="none" stroke="#f7edd8" stroke-width="{1.3 * sc:.1f}" stroke-linecap="round" opacity="0.92"/>'
        )
    out.append("</g>")
    return "".join(out)


# --------------------------------------------------------------------------- MUSEUM-GRADE CELESTIAL BOWS & ARROWS CATALOG
_GANGEYA_SPEC = dict(
    deity="Bhishma Pitamaha",
    title="Gangeya Bow (Bhishma's Towering Ivory-Silver Patriarch Longbow)",
    limb_body="#c8c0ae",
    limb_hi="#e8e1cf",
    limb_inlay="#d6be7a",
    filigree="#f4ecd8",
    str_col="#f4ecd8",
    grip_col="#cab374",
    gem_col="#7c9294",
    tassel_col="#8c8474",
    glow_col="#e6d6a4",
    motif="ganga_waves",
    curve_style="longbow",
    tip_style="silvered_horn",
    limb_h_mult=1.20,
    limb_w_mult=1.04,
)

_ACHARYA_SPEC = dict(
    deity="Acharya Drona",
    title="Acharya Bow (Drona's Dark-Teak & Antique-Brass Guru Bow)",
    limb_body="#4e301d",
    limb_hi="#784d30",
    limb_inlay="#c49842",
    filigree="#dfc076",
    str_col="#efe2c6",
    grip_col="#b43428",
    gem_col="#8a4824",
    tassel_col="#a83228",
    glow_col="#d8b058",
    motif="guru_rudraksha",
    curve_style="guru_composite",
    tip_style="brass_rudraksha",
    limb_h_mult=0.98,
    limb_w_mult=0.96,
)

_RAUDRA_SPEC = dict(
    deity="Abhimanyu",
    title="Raudra Bow (Abhimanyu's Crescent-Recurved Saffron-Gold War Bow)",
    limb_body="#b83822",
    limb_hi="#e27a26",
    limb_inlay="#f2bc44",
    filigree="#f8e09e",
    str_col="#f7ecd4",
    grip_col="#e69228",
    gem_col="#d83c2c",
    tassel_col="#c83228",
    glow_col="#f2b844",
    motif="sun_crest_rings",
    curve_style="crescent_recurve",
    tip_style="sun_crest_tip",
    limb_h_mult=0.90,
    limb_w_mult=0.94,
)

CELESTIAL_BOWS = {
    "gandiva": dict(
        deity="Arjuna",
        title="Gandiva (Arjuna's Luminous Ivory-Gold Double-Recurve Bow)",
        limb_body="#d4c298",
        limb_hi="#f2e6c8",
        limb_inlay="#e8bc4e",
        filigree="#f7edd8",
        str_col="#f7edd8",
        grip_col="#e8bc4e",
        gem_col="#e0882c",
        tassel_col="#d44232",
        glow_col="#f4d478",
        motif="gandiva_solar",
        curve_style="double_recurve",
        tip_style="twin_lotus_horn",
        limb_h_mult=1.06,
        limb_w_mult=1.02,
    ),
    "vijaya": dict(
        deity="Karna",
        title="Vijaya (Karna's Burnished Solar-Vermilion & Antique-Gold Bow)",
        limb_body="#8c2d18",
        limb_hi="#c44a24",
        limb_inlay="#e6b03e",
        filigree="#f5d882",
        str_col="#f5e6c4",
        grip_col="#d89c32",
        gem_col="#d83c2c",
        tassel_col="#b82c22",
        glow_col="#e6922c",
        motif="surya_mantra",
        curve_style="war_recurve",
        tip_style="solar_flare",
        limb_h_mult=1.05,
        limb_w_mult=1.10,
    ),
    "kodanda": dict(
        deity="Rama",
        title="Kodanda (Rama's Tall Heroic Temple-Gold & Sandalwood Bow)",
        limb_body="#8a4b24",
        limb_hi="#c27a40",
        limb_inlay="#e8bc4e",
        filigree="#f5da88",
        str_col="#f7edd8",
        grip_col="#e5b646",
        gem_col="#c8322c",
        tassel_col="#c43028",
        glow_col="#f0c45a",
        motif="surya_lotus",
        curve_style="heroic_tall",
        tip_style="bell_tassel",
        limb_h_mult=1.14,
        limb_w_mult=1.00,
    ),
    "sharnga": dict(
        deity="Vishnu / Krishna",
        title="Sharnga (Vishnu's Horned Lotus-Gold & Warm-Jade Bow)",
        limb_body="#6a3e48",
        limb_hi="#9a6470",
        limb_inlay="#e8bc4e",
        jade_col="#3f8268",
        jade_hi="#62a488",
        filigree="#f5e2b2",
        str_col="#f7edd8",
        grip_col="#e5b646",
        gem_col="#3f8268",
        tassel_col="#d9862c",
        glow_col="#f2d17c",
        motif="kaustubha_chakra",
        curve_style="horned_composite",
        tip_style="chakra_finial",
        limb_h_mult=1.02,
        limb_w_mult=1.04,
    ),
    "pinaka": dict(
        deity="Shiva",
        title="Pinaka (Shiva's Massive Dark-Bronze & Copper-Gold Primordial Bow)",
        limb_body="#4a3324",
        limb_hi="#785238",
        limb_inlay="#c47c42",
        filigree="#e2a85c",
        str_col="#ebe0c8",
        grip_col="#a66838",
        gem_col="#d48842",
        tassel_col="#7c3824",
        glow_col="#d89852",
        motif="crescent_trishula",
        curve_style="primordial_heavy",
        tip_style="trident_prong",
        limb_h_mult=1.10,
        limb_w_mult=1.32,
    ),
    "gangeya_bow": dict(_GANGEYA_SPEC),
    "bhishma_bow": dict(_GANGEYA_SPEC, alias_of="gangeya_bow"),
    "acharya_bow": dict(_ACHARYA_SPEC),
    "drona_bow": dict(_ACHARYA_SPEC, alias_of="acharya_bow"),
    "raudra_bow": dict(_RAUDRA_SPEC),
    "abhimanyu_bow": dict(_RAUDRA_SPEC, alias_of="raudra_bow"),
    "shweta_bow": dict(
        deity="Commander Shweta",
        title="Shweta Bow (Commander Shweta's Sleek Pearl-Ivory & Pale-Gold Bow)",
        limb_body="#ddd2bc",
        limb_hi="#f4ece0",
        limb_inlay="#d8b664",
        filigree="#f6edd8",
        str_col="#f7f0de",
        grip_col="#d6b462",
        gem_col="#c87a48",
        tassel_col="#c8a45c",
        glow_col="#f0dc9c",
        motif="commander_chevron",
        curve_style="sleek_recurve",
        tip_style="spear_ivory",
        limb_h_mult=1.00,
        limb_w_mult=0.84,
    ),
    "uttara_bow": dict(
        deity="Uttara Kumara",
        title="Uttara Bow (Uttara Kumara's Royal Coral-Ochre & Gold Prince Bow)",
        limb_body="#b8543c",
        limb_hi="#de7c5a",
        limb_inlay="#e8b848",
        filigree="#f6dc8c",
        str_col="#f7edd8",
        grip_col="#e4b242",
        gem_col="#d44c44",
        tassel_col="#d8644c",
        glow_col="#f0c05e",
        motif="prince_lotus",
        curve_style="prince_composite",
        tip_style="lotus_bud",
        limb_h_mult=0.96,
        limb_w_mult=0.96,
    ),
    "pushpa_dhanush": dict(
        deity="Kama",
        title="Pushpa Dhanush (Kama's Sugarcane & Honeybee Bow)",
        limb_body="#3a7c52",
        limb_hi="#6ca87e",
        limb_inlay="#9ec28e",
        filigree="#e8bc4e",
        str_col="#e8bc4e",
        grip_col="#e86a76",
        gem_col="#f0a0a6",
        tassel_col="#e86a76",
        glow_col="#f0a0a6",
        motif="sugarcane_bees",
        curve_style="heroic_tall",
        tip_style="lotus_bud",
        limb_h_mult=1.00,
        limb_w_mult=0.98,
    ),
}

_STYLE_TO_BOW = {
    "gold": "kodanda",
    "solar": "gandiva",
    "fire": "vijaya",
    "plasma": "pinaka",
    "vishnu": "sharnga",
    "kama": "pushpa_dhanush",
    "bhishma": "gangeya_bow",
    "gangeya": "gangeya_bow",
    "drona": "acharya_bow",
    "acharya": "acharya_bow",
    "abhimanyu": "raudra_bow",
    "raudra": "raudra_bow",
    "shweta": "shweta_bow",
    "uttara": "uttara_bow",
}

CELESTIAL_ARROWS = {
    "broadhead": dict(title="Bhalla Golden Broadhead Arrow", head="broadhead", shaft="#c98e3a", fletch1="#c8322c", fletch2="#f5e6ce", glow="#f2d17c", accent="#d97834"),
    "crescent": dict(title="Ardhachandra Crescent Arrow", head="crescent", shaft="#d69c48", fletch1="#d83c2c", fletch2="#f2d17c", glow="#f2d17c", accent="#e29232"),
    "brahmastra": dict(title="Brahmastra Radiant Solar Lotus Arrow", head="brahmastra", shaft="#e5b646", fletch1="#f0c45a", fletch2="#f7edd8", glow="#f2d17c", accent="#d97834"),
    "pashupata": dict(title="Pashupata Emerald-Naga Trishula Arrow", head="pashupata", shaft="#8ca8a6", fletch1="#3e8e62", fletch2="#b4ccc6", glow="#89b0ae", accent="#62828c"),
    "agneyastra": dict(title="Agneyastra Flame-Barb Arrow", head="agneyastra", shaft="#c84b24", fletch1="#d83c2c", fletch2="#f0c45a", glow="#e29232", accent="#d83c2c"),
    "varunastra": dict(title="Varunastra Indigo-Jade Wave Trident Arrow", head="varunastra", shaft="#4b647d", fletch1="#3b4d70", fletch2="#78a898", glow="#78a898", accent="#3b4d70"),
    "indrastra": dict(title="Indrastra Forked Amber Lightning Arrow", head="indrastra", shaft="#d98c2b", fletch1="#eab644", fletch2="#f7edd8", glow="#f5d882", accent="#d98c2b"),
    "nagastra": dict(title="Nagastra Emerald-Gold Cobra-Head Arrow", head="nagastra", shaft="#3e8e62", fletch1="#2b6b46", fletch2="#e0b44a", glow="#5aa878", accent="#e0b44a"),
    "vayavyastra": dict(title="Vayavyastra Wind-Crescent Arrow", head="vayavyastra", shaft="#8ea89c", fletch1="#688278", fletch2="#e4ebe0", glow="#c4d4c8", accent="#688278"),
    "narayanastra": dict(title="Narayanastra Chakra-Crowned Arrow", head="narayanastra", shaft="#e5b646", fletch1="#c8322c", fletch2="#f7edd8", glow="#f2cf70", accent="#c8322c"),
    "pushpa_bana": dict(title="Pushpa Bana Five-Flower Arrow", head="pushpa_bana", shaft="#4d8f62", fletch1="#e86a76", fletch2="#f5c6c4", glow="#f0a0a6", accent="#e86a76"),
}


def _resolve_bow_profile(style="gold", bow_name=None):
    key = str(bow_name or "").strip().lower().replace("-", "_").replace(" ", "_")
    if key in CELESTIAL_BOWS:
        return key, CELESTIAL_BOWS[key]
    st_key = str(style or "gold").strip().lower().replace("-", "_").replace(" ", "_")
    if st_key in CELESTIAL_BOWS:
        return st_key, CELESTIAL_BOWS[st_key]
    mapped = _STYLE_TO_BOW.get(st_key, "kodanda")
    return mapped, CELESTIAL_BOWS[mapped]


def _bow_style_colors(style):
    _, prof = _resolve_bow_profile(style=style)
    return prof["limb_body"], prof["limb_inlay"], prof["str_col"], prof["grip_col"], prof["glow_col"]


def _qbez_pt_and_tan(p0, p1, p2, t):
    """Evaluate point and unit tangent angle (deg) on quadratic Bezier p0 -> p1 -> p2 at t."""
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    dx = 2.0 * u * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * u * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    ang = math.degrees(math.atan2(dy, dx))
    return (x, y), ang


def _cbez_pt_and_tan(p0, p1, p2, p3, t):
    """Evaluate point and tangent angle (deg) on cubic Bezier p0 -> p1 -> p2 -> p3 at t."""
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3.0 * (u ** 2) * t * p1[0] + 3.0 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3.0 * (u ** 2) * t * p1[1] + 3.0 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    dx = 3.0 * (u ** 2) * (p1[0] - p0[0]) + 6.0 * u * t * (p2[0] - p1[0]) + 3.0 * (t ** 2) * (p3[0] - p2[0])
    dy = 3.0 * (u ** 2) * (p1[1] - p0[1]) + 6.0 * u * t * (p2[1] - p1[1]) + 3.0 * (t ** 2) * (p3[1] - p2[1])
    ang = math.degrees(math.atan2(dy, dx))
    return (x, y), ang


def _limb_geometry_cubic(bx, by, ax, ay, px_u, py_u, limb_h, draw_amt, sc, prof):
    """Build per-bow unmistakable cubic Bezier limb silhouette (upper & lower limbs)."""
    cstyle = prof.get("curve_style", "heroic_tall")
    da = _clamp01(draw_amt)

    def _pt(fwd, up):
        return (bx + ax * fwd * sc + px_u * up, by + ay * fwd * sc + py_u * up)

    def _pt_dn(fwd, up):
        return (bx + ax * fwd * sc - px_u * up, by + ay * fwd * sc - py_u * up)

    if cstyle == "double_recurve":
        # Gandiva: luminous celestial S-wave double-recurve (bold belly -> inward reflex -> sweeping tips)
        f1, h1 = 50.0 - 9.0 * da, 0.34
        f2, h2 = -20.0 - 24.0 * da, 0.74
        ft = 6.0 - 38.0 * da
    elif cstyle == "longbow":
        # Gangeya / Bhishma: towering ancient patriarch D-longbow (noble tall arch, clean swept tips)
        f1, h1 = 22.0 - 4.0 * da, 0.36
        f2, h2 = 10.0 - 18.0 * da, 0.76
        ft = -26.0 - 40.0 * da
    elif cstyle == "crescent_recurve":
        # Raudra / Abhimanyu: agile deeply swept crescent-recurve war bow
        f1, h1 = 48.0 - 8.0 * da, 0.30
        f2, h2 = 22.0 - 20.0 * da, 0.72
        ft = -38.0 - 42.0 * da
    elif cstyle == "primordial_heavy":
        # Pinaka: massive thick mountain-arc primordial bow with broad shoulders
        f1, h1 = 42.0 - 6.0 * da, 0.42
        f2, h2 = 26.0 - 16.0 * da, 0.78
        ft = -20.0 - 34.0 * da
    elif cstyle == "horned_composite":
        # Sharnga: horned celestial composite bow (pinched reflex waist -> sweeping horn belly -> tips)
        f1, h1 = -8.0 - 4.0 * da, 0.22
        f2, h2 = 52.0 - 16.0 * da, 0.66
        ft = -22.0 - 38.0 * da
    elif cstyle == "war_recurve":
        # Vijaya: bold heavy solar war-recurve with muscular belly and sharp swept tips
        f1, h1 = 44.0 - 7.0 * da, 0.36
        f2, h2 = 18.0 - 18.0 * da, 0.72
        ft = -28.0 - 42.0 * da
    elif cstyle == "guru_composite":
        # Acharya / Drona: austere disciplined composite bow with taut straight mid-limbs
        f1, h1 = 28.0 - 5.0 * da, 0.32
        f2, h2 = 16.0 - 16.0 * da, 0.68
        ft = -20.0 - 38.0 * da
    elif cstyle == "sleek_recurve":
        # Shweta: sleek streamlined aerodynamic recurve commander bow
        f1, h1 = 38.0 - 6.0 * da, 0.34
        f2, h2 = 2.0 - 18.0 * da, 0.76
        ft = -14.0 - 38.0 * da
    elif cstyle == "prince_composite":
        # Uttara: graceful royal composite bow with balanced curving belly
        f1, h1 = 36.0 - 6.0 * da, 0.35
        f2, h2 = 12.0 - 18.0 * da, 0.74
        ft = -18.0 - 38.0 * da
    else:
        # Kodanda: tall heroic temple-gold & sandalwood bow
        f1, h1 = 36.0 - 6.0 * da, 0.36
        f2, h2 = 16.0 - 16.0 * da, 0.74
        ft = -18.0 - 40.0 * da

    c1_up = _pt(f1, limb_h * h1)
    c2_up = _pt(f2, limb_h * h2)
    tip_up = _pt(ft, limb_h)
    c1_dn = _pt_dn(f1, limb_h * h1)
    c2_dn = _pt_dn(f2, limb_h * h2)
    tip_dn = _pt_dn(ft, limb_h)
    return (c1_up, c2_up, tip_up), (c1_dn, c2_dn, tip_dn)


def _lotus_tip_finial_svg(tx, ty, tip_ang_deg, sc, prof, is_top=True):
    """Bespoke mythological bow-tip finials tailored to each legendary warrior's weapon."""
    grip_col = prof["grip_col"]
    filigree = prof["filigree"]
    tassel_col = prof["tassel_col"]
    gem_col = prof["gem_col"]
    limb_hi = prof["limb_hi"]
    limb_body = prof["limb_body"]
    tip_style = prof.get("tip_style", "lotus_bud")
    is_pushpa = (prof.get("motif") == "sugarcane_bees")

    parts = []

    # Tip-specific hanging ornaments (bells, tassels, or none for sleek spear tips)
    if tip_style == "bell_tassel":
        # Kodanda (Rama): Twin hanging crimson-gold temple bell tassels!
        for b_off, b_len in ((-5.5, 25.0), (5.5, 31.0)):
            bx_t = tx + b_off * sc
            by_t = ty + b_len * sc
            parts.append(
                f'<path d="M{tx:.1f} {ty:.1f} Q{bx_t:.1f} {ty + b_len * 0.45 * sc:.1f} {bx_t:.1f} {by_t - 9.0 * sc:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="{3.6 * sc:.1f}" stroke-linecap="round"/>'
                f'<path d="M{tx:.1f} {ty:.1f} Q{bx_t:.1f} {ty + b_len * 0.45 * sc:.1f} {bx_t:.1f} {by_t - 9.0 * sc:.1f}" '
                f'fill="none" stroke="{tassel_col}" stroke-width="{2.0 * sc:.1f}" stroke-linecap="round"/>'
                # Sculpted brass temple bell (ghanta)
                f'<path d="M{bx_t - 4.8 * sc:.1f} {by_t - 2.0 * sc:.1f} Q{bx_t - 4.2 * sc:.1f} {by_t - 9.2 * sc:.1f} {bx_t:.1f} {by_t - 10.2 * sc:.1f} '
                f'Q{bx_t + 4.2 * sc:.1f} {by_t - 9.2 * sc:.1f} {bx_t + 4.8 * sc:.1f} {by_t - 2.0 * sc:.1f} Z" '
                f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}" stroke-linejoin="round"/>'
                f'<circle cx="{bx_t:.1f}" cy="{by_t - 1.2 * sc:.1f}" r="{1.9 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
                # Crimson-gold tassel fringe below bell
                f'<path d="M{bx_t - 3.6 * sc:.1f} {by_t + 0.5 * sc:.1f} L{bx_t:.1f} {by_t + 11.0 * sc:.1f} L{bx_t + 3.6 * sc:.1f} {by_t + 0.5 * sc:.1f} Z" '
                f'fill="{tassel_col}" stroke="{INK}" stroke-width="{1.2 * sc:.1f}" stroke-linejoin="round"/>'
                f'<line x1="{bx_t:.1f}" y1="{by_t + 1.0 * sc:.1f}" x2="{bx_t:.1f}" y2="{by_t + 9.2 * sc:.1f}" stroke="{filigree}" stroke-width="{1.1 * sc:.1f}"/>'
            )
    elif tip_style in ("lotus_bud", "solar_flare", "sun_crest_tip"):
        # Draped silk tassel hanging gracefully downward from tip nock
        t_len = (22.0 if tip_style == "lotus_bud" else 18.0) * sc
        sway = (4.5 if is_top else -3.8) * sc
        parts.append(
            f'<path d="M{tx:.1f} {ty:.1f} Q{tx + sway * 0.6:.1f} {ty + t_len * 0.52:.1f} {tx + sway:.1f} {ty + t_len:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{4.6 * sc:.1f}" stroke-linecap="round"/>'
            f'<path d="M{tx:.1f} {ty:.1f} Q{tx + sway * 0.6:.1f} {ty + t_len * 0.52:.1f} {tx + sway:.1f} {ty + t_len:.1f}" '
            f'fill="none" stroke="{tassel_col}" stroke-width="{2.6 * sc:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{tx + sway * 0.85:.1f}" cy="{ty + t_len * 0.82:.1f}" r="{2.9 * sc:.1f}" fill="{grip_col}" stroke="{INK}" stroke-width="{1.3 * sc:.1f}"/>'
            f'<path d="M{tx + sway * 0.85 - 3.2 * sc:.1f} {ty + t_len * 0.90:.1f} '
            f'L{tx + sway * 0.85:.1f} {ty + t_len * 1.22:.1f} '
            f'L{tx + sway * 0.85 + 3.2 * sc:.1f} {ty + t_len * 0.90:.1f} Z" '
            f'fill="{tassel_col}" stroke="{INK}" stroke-width="{1.1 * sc:.1f}" stroke-linejoin="round"/>'
        )

    # Tip finial head aligned to the limb tangent
    parts.append(f'<g transform="translate({tx:.1f} {ty:.1f}) rotate({tip_ang_deg:.1f})">')

    if tip_style == "twin_lotus_horn":
        # Gandiva (Arjuna): Twin curved golden lotus-horn tips + warm-gold glow ring!
        parts.append(
            f'<circle cx="{6.0 * sc:.1f}" cy="0" r="{13.5 * sc:.1f}" fill="{prof["glow_col"]}" opacity="0.24" stroke="none"/>'
            f'<rect x="{-5.2 * sc:.1f}" y="{-6.6 * sc:.1f}" width="{6.8 * sc:.1f}" height="{13.2 * sc:.1f}" rx="{2.2 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
            # Upper curved golden lotus-horn prong
            f'<path d="M{0.5 * sc:.1f} {-4.8 * sc:.1f} Q{10.5 * sc:.1f} {-13.5 * sc:.1f} {21.5 * sc:.1f} {-7.8 * sc:.1f} '
            f'Q{13.0 * sc:.1f} {-5.2 * sc:.1f} {6.5 * sc:.1f} {-1.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            # Lower curved golden lotus-horn prong
            f'<path d="M{0.5 * sc:.1f} {4.8 * sc:.1f} Q{10.5 * sc:.1f} {13.5 * sc:.1f} {21.5 * sc:.1f} {7.8 * sc:.1f} '
            f'Q{13.0 * sc:.1f} {5.2 * sc:.1f} {6.5 * sc:.1f} {1.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            # Central golden lotus-gem orb nestled between twin horns
            f'<circle cx="{8.5 * sc:.1f}" cy="0" r="{4.2 * sc:.1f}" fill="{grip_col}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}"/>'
            f'<circle cx="{8.5 * sc:.1f}" cy="0" r="{2.0 * sc:.1f}" fill="{gem_col}"/>'
        )
    elif tip_style == "trident_prong":
        # Pinaka (Shiva): Massive dark-bronze & copper-gold trident-pronged (Trishula) tips!
        parts.append(
            f'<rect x="{-6.0 * sc:.1f}" y="{-8.2 * sc:.1f}" width="{7.6 * sc:.1f}" height="{16.4 * sc:.1f}" rx="{2.2 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{2.2 * sc:.1f}"/>'
            # Side curved trident prongs
            f'<path d="M{1.0 * sc:.1f} {-5.2 * sc:.1f} Q{10.0 * sc:.1f} {-14.5 * sc:.1f} {20.5 * sc:.1f} {-9.5 * sc:.1f} '
            f'Q{12.5 * sc:.1f} {-6.2 * sc:.1f} {6.0 * sc:.1f} {-2.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{1.0 * sc:.1f} {5.2 * sc:.1f} Q{10.0 * sc:.1f} {14.5 * sc:.1f} {20.5 * sc:.1f} {9.5 * sc:.1f} '
            f'Q{12.5 * sc:.1f} {6.2 * sc:.1f} {6.0 * sc:.1f} {2.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}" stroke-linejoin="round"/>'
            # Central spear-like Trishula blade prong
            f'<path d="M{1.0 * sc:.1f} {-3.8 * sc:.1f} L{26.5 * sc:.1f} 0 L{1.0 * sc:.1f} {3.8 * sc:.1f} Z" '
            f'fill="{prof["limb_inlay"]}" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{3.0 * sc:.1f}" y1="0" x2="{21.0 * sc:.1f}" y2="0" stroke="{filigree}" stroke-width="{1.4 * sc:.1f}"/>'
        )
    elif tip_style == "chakra_finial":
        # Sharnga (Vishnu/Krishna): Golden spoked Sudarshana Chakra finial tips with warm-jade hub!
        jade_c = prof.get("jade_col", "#3f8268")
        parts.append(
            f'<rect x="{-5.0 * sc:.1f}" y="{-6.0 * sc:.1f}" width="{6.2 * sc:.1f}" height="{12.0 * sc:.1f}" rx="{2.0 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
        )
        cx_c = 10.5 * sc
        r_out = 9.8 * sc
        r_in = 6.2 * sc
        # 8 serrated golden chakra teeth
        teeth = []
        for ti in range(8):
            a0 = ti * math.pi / 4.0
            a1 = a0 + math.pi / 8.0
            teeth.append(f"{cx_c + math.cos(a0) * r_out:.1f},{math.sin(a0) * r_out:.1f}")
            teeth.append(f"{cx_c + math.cos(a1) * r_in:.1f},{math.sin(a1) * r_in:.1f}")
        parts.append(
            f'<polygon points="{" ".join(teeth)}" fill="{grip_col}" stroke="{INK}" stroke-width="{1.7 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{cx_c:.1f}" cy="0" r="{5.8 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}"/>'
            f'<circle cx="{cx_c:.1f}" cy="0" r="{3.2 * sc:.1f}" fill="{jade_c}" stroke="{INK}" stroke-width="{1.1 * sc:.1f}"/>'
            f'<circle cx="{cx_c - 0.8 * sc:.1f}" cy="{-0.8 * sc:.1f}" r="{1.0 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif tip_style == "silvered_horn":
        # Gangeya / Bhishma: Elongated ancient silvered-ivory curved horn tips
        parts.append(
            f'<rect x="{-5.4 * sc:.1f}" y="{-6.4 * sc:.1f}" width="{6.8 * sc:.1f}" height="{12.8 * sc:.1f}" rx="{2.0 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
            f'<path d="M{0.8 * sc:.1f} {-5.2 * sc:.1f} Q{12.0 * sc:.1f} {-6.2 * sc:.1f} {23.0 * sc:.1f} {-1.8 * sc:.1f} '
            f'Q{14.0 * sc:.1f} {5.4 * sc:.1f} {0.8 * sc:.1f} {5.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{3.0 * sc:.1f} {-2.2 * sc:.1f} Q{11.0 * sc:.1f} {-2.6 * sc:.1f} {18.5 * sc:.1f} {-1.2 * sc:.1f}" '
            f'fill="none" stroke="{limb_body}" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{5.5 * sc:.1f}" cy="0" r="{2.2 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
        )
    elif tip_style == "solar_flare":
        # Vijaya (Karna): Flared Surya sun-ray antique-gold tip with crimson ember jewel
        parts.append(
            f'<rect x="{-5.2 * sc:.1f}" y="{-6.8 * sc:.1f}" width="{6.6 * sc:.1f}" height="{13.6 * sc:.1f}" rx="{2.0 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
            f'<path d="M{0.5 * sc:.1f} {-6.2 * sc:.1f} L{13.0 * sc:.1f} {-10.5 * sc:.1f} L{10.5 * sc:.1f} {-4.2 * sc:.1f} '
            f'L{22.0 * sc:.1f} 0 L{10.5 * sc:.1f} {4.2 * sc:.1f} L{13.0 * sc:.1f} {10.5 * sc:.1f} L{0.5 * sc:.1f} {6.2 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{7.5 * sc:.1f}" cy="0" r="{3.1 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.1 * sc:.1f}"/>'
            f'<circle cx="{6.8 * sc:.1f}" cy="{-0.8 * sc:.1f}" r="{1.0 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif tip_style == "brass_rudraksha":
        # Acharya / Drona: Austere conical antique-brass guru tip caps
        parts.append(
            f'<rect x="{-4.8 * sc:.1f}" y="{-5.8 * sc:.1f}" width="{6.0 * sc:.1f}" height="{11.6 * sc:.1f}" rx="{1.6 * sc:.1f}" '
            f'fill="{prof["limb_inlay"]}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
            f'<path d="M{0.8 * sc:.1f} {-4.6 * sc:.1f} L{16.5 * sc:.1f} 0 L{0.8 * sc:.1f} {4.6 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{4.5 * sc:.1f}" y1="{-3.2 * sc:.1f}" x2="{4.5 * sc:.1f}" y2="{3.2 * sc:.1f}" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
        )
    elif tip_style == "sun_crest_tip":
        # Raudra / Abhimanyu: Agile crescent-hooked saffron-gold tip with sun-crest ring
        parts.append(
            f'<rect x="{-4.8 * sc:.1f}" y="{-5.6 * sc:.1f}" width="{5.8 * sc:.1f}" height="{11.2 * sc:.1f}" rx="{1.8 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}"/>'
            f'<circle cx="{7.5 * sc:.1f}" cy="0" r="{6.2 * sc:.1f}" fill="none" stroke="{filigree}" stroke-width="{2.4 * sc:.1f}"/>'
            f'<circle cx="{7.5 * sc:.1f}" cy="0" r="{6.2 * sc:.1f}" fill="none" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
            f'<path d="M{1.0 * sc:.1f} {-4.0 * sc:.1f} Q{12.0 * sc:.1f} {-5.0 * sc:.1f} {18.5 * sc:.1f} 0 '
            f'Q{12.0 * sc:.1f} {5.0 * sc:.1f} {1.0 * sc:.1f} {4.0 * sc:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{7.5 * sc:.1f}" cy="0" r="{2.5 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
        )
    elif tip_style == "spear_ivory":
        # Shweta: Sleek pointed pearl-ivory & pale-gold spearhead commander tip
        parts.append(
            f'<rect x="{-4.5 * sc:.1f}" y="{-5.0 * sc:.1f}" width="{5.4 * sc:.1f}" height="{10.0 * sc:.1f}" rx="{1.6 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.7 * sc:.1f}"/>'
            f'<path d="M{0.5 * sc:.1f} {-4.4 * sc:.1f} L{8.0 * sc:.1f} {-5.6 * sc:.1f} L{22.0 * sc:.1f} 0 '
            f'L{8.0 * sc:.1f} {5.6 * sc:.1f} L{0.5 * sc:.1f} {4.4 * sc:.1f} Z" '
            f'fill="{limb_hi}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{2.0 * sc:.1f}" y1="0" x2="{18.0 * sc:.1f}" y2="0" stroke="{grip_col}" stroke-width="{1.5 * sc:.1f}"/>'
        )
    else:
        # Kodanda, Uttara, Pushpa Dhanush: Carved 3-petal lotus-bud finial
        bud_fill = "#e86a76" if is_pushpa else (limb_hi if tip_style == "lotus_bud" and prof.get("motif") == "prince_lotus" else grip_col)
        bud_inner = "#f5c6c4" if is_pushpa else filigree
        parts.append(
            f'<rect x="{-4.8 * sc:.1f}" y="{-6.2 * sc:.1f}" width="{6.2 * sc:.1f}" height="{12.4 * sc:.1f}" rx="{2.0 * sc:.1f}" '
            f'fill="{grip_col}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
            f'<path d="M{0.5 * sc:.1f} {-5.2 * sc:.1f} Q{9.5 * sc:.1f} {-9.8 * sc:.1f} {13.5 * sc:.1f} {-3.2 * sc:.1f} '
            f'Q{7.5 * sc:.1f} {-1.8 * sc:.1f} {0.5 * sc:.1f} {-5.2 * sc:.1f} Z" '
            f'fill="{bud_fill}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{0.5 * sc:.1f} {5.2 * sc:.1f} Q{9.5 * sc:.1f} {9.8 * sc:.1f} {13.5 * sc:.1f} {3.2 * sc:.1f} '
            f'Q{7.5 * sc:.1f} {1.8 * sc:.1f} {0.5 * sc:.1f} {5.2 * sc:.1f} Z" '
            f'fill="{bud_fill}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{0.0:.1f} {-4.8 * sc:.1f} Q{10.5 * sc:.1f} {-4.4 * sc:.1f} {17.5 * sc:.1f} 0 '
            f'Q{10.5 * sc:.1f} {4.4 * sc:.1f} {0.0:.1f} {4.8 * sc:.1f} Z" '
            f'fill="{bud_inner}" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{5.2 * sc:.1f}" cy="0" r="{2.4 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
            f'<circle cx="{4.4 * sc:.1f}" cy="{-0.8 * sc:.1f}" r="{0.9 * sc:.1f}" fill="#f7edd8" stroke="none"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _limb_filigree_band_svg(px, py, tan_deg, sc, prof, band_w=7.5):
    """Chased filigree collar band & bespoke crest perpendicular to the bow limb."""
    grip_col = prof["grip_col"]
    filigree = prof["filigree"]
    gem_col = prof["gem_col"]
    motif = prof.get("motif", "surya_lotus")
    w_mult = prof.get("limb_w_mult", 1.0)
    hw = band_w * sc
    hh = 7.8 * sc * w_mult

    if motif == "sugarcane_bees":
        return (
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({tan_deg:.1f})">'
            f'<rect x="{-hw * 0.45:.1f}" y="{-hh:.1f}" width="{hw * 0.9:.1f}" height="{hh * 2.0:.1f}" rx="{2.2 * sc:.1f}" '
            f'fill="#2b633e" stroke="{INK}" stroke-width="{1.7 * sc:.1f}"/>'
            f'<line x1="0" y1="{-hh * 0.85:.1f}" x2="0" y2="{hh * 0.85:.1f}" stroke="#d2e2b6" stroke-width="{1.8 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{2.3 * sc:.1f}" fill="#f0a0a6" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
            f'</g>'
        )

    parts = [f'<g transform="translate({px:.1f} {py:.1f}) rotate({tan_deg:.1f})">']

    if motif == "surya_mantra":
        # Vijaya (Karna): serrated Surya-gold sun-ray fin crest
        parts.append(
            f'<path d="M{-hw * 0.72:.1f} {-hh:.1f} L{-hw * 0.25:.1f} {-hh - 5.6 * sc:.1f} '
            f'L{0.0:.1f} {-hh - 2.2 * sc:.1f} L{hw * 0.25:.1f} {-hh - 5.6 * sc:.1f} L{hw * 0.72:.1f} {-hh:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.3 * sc:.1f}" stroke-linejoin="round"/>'
        )
    elif motif == "gandiva_solar":
        # Gandiva (Arjuna): luminous warm-gold glow ring encircling the limb band!
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{hw * 1.15:.1f}" ry="{hh * 1.55:.1f}" fill="none" '
            f'stroke="{prof["glow_col"]}" stroke-width="{2.2 * sc:.1f}" opacity="0.62"/>'
            f'<circle cx="0" cy="{-hh - 2.8 * sc:.1f}" r="{3.4 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{1.3 * sc:.1f}"/>'
            f'<circle cx="0" cy="{-hh - 2.8 * sc:.1f}" r="{1.4 * sc:.1f}" fill="{gem_col}"/>'
        )
    elif motif == "crescent_trishula":
        # Pinaka (Shiva): rugged primordial bronze ridge plate
        parts.append(
            f'<path d="M{-hw * 0.82:.1f} {-hh:.1f} L0 {-hh - 5.4 * sc:.1f} L{hw * 0.82:.1f} {-hh:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}" stroke-linejoin="round"/>'
        )
    elif motif == "kaustubha_chakra":
        # Sharnga (Vishnu/Krishna): warm turquoise-jade diamond inlay boss & golden lotus crest
        jade_c = prof.get("jade_col", "#3f8268")
        parts.append(
            f'<path d="M{-hw * 0.58:.1f} {-hh:.1f} Q0 {-hh - 6.4 * sc:.1f} {hw * 0.58:.1f} {-hh:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.3 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="{-hh - 2.2 * sc:.1f}" r="{1.8 * sc:.1f}" fill="{jade_c}"/>'
        )
    elif motif == "sun_crest_rings":
        # Raudra (Abhimanyu): gleaming golden sun-crest ring around limb!
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{hw * 0.95:.1f}" ry="{hh * 1.50:.1f}" fill="none" '
            f'stroke="{filigree}" stroke-width="{2.4 * sc:.1f}"/>'
            f'<ellipse cx="0" cy="0" rx="{hw * 0.95:.1f}" ry="{hh * 1.50:.1f}" fill="none" '
            f'stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
        )
    elif motif == "ganga_waves":
        # Gangeya (Bhishma): pale-gold wave-crest collar
        parts.append(
            f'<path d="M{-hw * 0.70:.1f} {-hh:.1f} Q{-hw * 0.25:.1f} {-hh - 4.4 * sc:.1f} 0 {-hh - 1.5 * sc:.1f} '
            f'Q{hw * 0.25:.1f} {-hh - 4.4 * sc:.1f} {hw * 0.70:.1f} {-hh:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.2 * sc:.1f}" stroke-linejoin="round"/>'
        )
    elif motif == "commander_chevron":
        # Shweta: sleek pale-gold chevron rank band
        parts.append(
            f'<path d="M{-hw * 0.55:.1f} {-hh:.1f} L{hw * 0.25:.1f} 0 L{-hw * 0.55:.1f} {hh:.1f}" '
            f'fill="none" stroke="{grip_col}" stroke-width="{3.2 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif motif == "guru_rudraksha":
        # Acharya (Drona): austere antique-brass band without flashy crest
        pass
    else:
        # Kodanda / Uttara: carved lotus-scroll filigree arch
        parts.append(
            f'<path d="M{-hw * 0.62:.1f} {-hh:.1f} Q{-hw * 0.25:.1f} {-hh - 5.2 * sc:.1f} 0 {-hh - 2.0 * sc:.1f} '
            f'Q{hw * 0.25:.1f} {-hh - 5.2 * sc:.1f} {hw * 0.62:.1f} {-hh:.1f} Z" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.3 * sc:.1f}" stroke-linejoin="round"/>'
        )

    band_fill = prof["limb_inlay"] if motif == "guru_rudraksha" else grip_col
    parts.append(
        f'<rect x="{-hw * 0.58:.1f}" y="{-hh:.1f}" width="{hw * 1.16:.1f}" height="{hh * 2.0:.1f}" rx="{2.2 * sc:.1f}" '
        f'fill="{band_fill}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
        f'<line x1="{-hw * 0.24:.1f}" y1="{-hh * 0.84:.1f}" x2="{-hw * 0.24:.1f}" y2="{hh * 0.84:.1f}" '
        f'stroke="{filigree}" stroke-width="{1.5 * sc:.1f}" opacity="0.94"/>'
        f'<line x1="{hw * 0.24:.1f}" y1="{-hh * 0.84:.1f}" x2="{hw * 0.24:.1f}" y2="{hh * 0.84:.1f}" '
        f'stroke="{GOLD_D}" stroke-width="{1.3 * sc:.1f}" opacity="0.86"/>'
        f'<polygon points="0,{-3.3 * sc:.1f} {2.9 * sc:.1f},0 0,{3.3 * sc:.1f} {-2.9 * sc:.1f},0" '
        f'fill="{gem_col}" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
        f'<circle cx="{-0.6 * sc:.1f}" cy="{-0.8 * sc:.1f}" r="{0.9 * sc:.1f}" fill="#f7edd8" opacity="0.90"/>'
        f'</g>'
    )
    return "".join(parts)


def _bow_limb_carved_filigree_svg(p0, c1, c2, p3, sc, prof):
    """Engraved bespoke surface details along each curved bow limb (Ganga waves, gold mantras, warm-jade inlays, etc.)."""
    filigree = prof["filigree"]
    inlay = prof["limb_inlay"]
    motif = prof.get("motif", "surya_lotus")
    if motif == "sugarcane_bees":
        return ""
    parts = []
    for frac in (0.16, 0.39, 0.64, 0.86):
        (px, py), ang = _cbez_pt_and_tan(p0, c1, c2, p3, frac)
        parts.append(f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang:.1f})">')
        if motif == "ganga_waves":
            # Bhishma / Gangeya: flowing Ganga river-wave engravings
            parts.append(
                f'<path d="M{-9.0 * sc:.1f} {-1.8 * sc:.1f} Q{-4.5 * sc:.1f} {-5.2 * sc:.1f} 0 {-1.8 * sc:.1f} '
                f'Q{4.5 * sc:.1f} {1.6 * sc:.1f} {9.0 * sc:.1f} {-1.8 * sc:.1f}" '
                f'fill="none" stroke="{prof["gem_col"]}" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round"/>'
                f'<path d="M{-8.0 * sc:.1f} {2.2 * sc:.1f} Q{-3.5 * sc:.1f} {-1.0 * sc:.1f} 0 {2.2 * sc:.1f} '
                f'Q{4.0 * sc:.1f} {5.0 * sc:.1f} {8.0 * sc:.1f} {2.2 * sc:.1f}" '
                f'fill="none" stroke="{inlay}" stroke-width="{1.5 * sc:.1f}" stroke-linecap="round"/>'
            )
        elif motif == "surya_mantra":
            # Karna / Vijaya: engraved gold Vedic mantra calligraphy strokes (shirorekha + vertical glyphs)
            parts.append(
                f'<line x1="{-8.0 * sc:.1f}" y1="{-3.0 * sc:.1f}" x2="{8.0 * sc:.1f}" y2="{-3.0 * sc:.1f}" '
                f'stroke="{filigree}" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round"/>'
                f'<path d="M{-5.5 * sc:.1f} {-2.6 * sc:.1f} V{2.4 * sc:.1f} M{-1.5 * sc:.1f} {-2.6 * sc:.1f} Q-3.2 0.8 0 2.6 '
                f'M{2.8 * sc:.1f} {-2.6 * sc:.1f} V{2.4 * sc:.1f} M{6.0 * sc:.1f} {-2.6 * sc:.1f} L{4.8 * sc:.1f} {2.0 * sc:.1f}" '
                f'fill="none" stroke="{filigree}" stroke-width="{1.3 * sc:.1f}" stroke-linecap="round"/>'
            )
        elif motif == "kaustubha_chakra":
            # Vishnu / Sharnga: warm turquoise-jade & lotus-gold diamond inlays!
            jade_c = prof.get("jade_col", "#3f8268")
            jade_hi = prof.get("jade_hi", "#62a488")
            parts.append(
                f'<polygon points="{-7.5 * sc:.1f},0 0,{-4.2 * sc:.1f} {7.5 * sc:.1f},0 0,{4.2 * sc:.1f}" '
                f'fill="{jade_c}" stroke="{inlay}" stroke-width="{1.3 * sc:.1f}"/>'
                f'<polygon points="{-3.8 * sc:.1f},0 0,{-2.0 * sc:.1f} {3.8 * sc:.1f},0 0,{2.0 * sc:.1f}" '
                f'fill="{jade_hi}" stroke="none"/>'
            )
        elif motif == "crescent_trishula":
            # Shiva / Pinaka: hammered primordial bronze studs & copper runes
            parts.append(
                f'<line x1="{-6.0 * sc:.1f}" y1="{-4.0 * sc:.1f}" x2="{-6.0 * sc:.1f}" y2="{4.0 * sc:.1f}" stroke="{inlay}" stroke-width="{2.0 * sc:.1f}"/>'
                f'<circle cx="0" cy="0" r="{2.4 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
                f'<line x1="{6.0 * sc:.1f}" y1="{-4.0 * sc:.1f}" x2="{6.0 * sc:.1f}" y2="{4.0 * sc:.1f}" stroke="{inlay}" stroke-width="{2.0 * sc:.1f}"/>'
            )
        else:
            # S-scroll filigree vinework & micro-studs
            parts.append(
                f'<path d="M{-7.0 * sc:.1f} {-2.4 * sc:.1f} Q{-2.0 * sc:.1f} {-5.2 * sc:.1f} 0 0 '
                f'Q{2.0 * sc:.1f} {5.2 * sc:.1f} {7.0 * sc:.1f} {2.4 * sc:.1f}" '
                f'fill="none" stroke="{filigree}" stroke-width="{1.5 * sc:.1f}" stroke-linecap="round" opacity="0.92"/>'
                f'<circle cx="{-4.2 * sc:.1f}" cy="0" r="{1.3 * sc:.1f}" fill="{inlay}" stroke="{INK}" stroke-width="{0.6 * sc:.1f}"/>'
                f'<circle cx="{4.2 * sc:.1f}" cy="0" r="{1.3 * sc:.1f}" fill="{inlay}" stroke="{INK}" stroke-width="{0.6 * sc:.1f}"/>'
            )
        parts.append("</g>")
    return "".join(parts)


def _bow_riser_grip_svg(bx, by, grip_rot, sc, prof, gw_mult=1.0):
    """Carved grip wrap & bespoke central emblem tailored to each unique named Bow."""
    grip_col = prof["grip_col"]
    filigree = prof["filigree"]
    gem_col = prof["gem_col"]
    tassel_col = prof["tassel_col"]
    motif = prof.get("motif", "surya_lotus")
    w_mult = prof.get("limb_w_mult", 1.0)
    gw = 15.2 * sc * gw_mult * (0.5 + 0.5 * w_mult)
    gh = 42.0 * sc * gw_mult

    parts = [f'<g transform="translate({bx:.1f} {by:.1f}) rotate({grip_rot:.1f})">']

    # Gandiva: subtle warm-gold celestial glow rings behind riser
    if motif == "gandiva_solar":
        parts.append(
            f'<circle cx="0" cy="0" r="{26.0 * sc:.1f}" fill="{prof["glow_col"]}" opacity="0.18" stroke="none"/>'
            f'<circle cx="0" cy="0" r="{22.0 * sc:.1f}" fill="none" stroke="{prof["glow_col"]}" stroke-width="{1.8 * sc:.1f}" stroke-dasharray="{5.0 * sc:.1f} {4.0 * sc:.1f}" opacity="0.72"/>'
        )

    # Sculpted 3-petal lotus-crown grip wraps flaring symmetrically above & below riser
    if motif != "guru_rudraksha":
        for sgn in (-1.0, 1.0):
            y_base = sgn * gh * 0.46
            y_tip = sgn * gh * 0.86
            y_side = sgn * gh * 0.72
            parts.append(
                f'<path d="M{-gw * 0.56:.1f} {y_base:.1f} Q{-gw * 0.96:.1f} {y_side:.1f} {-gw * 0.44:.1f} {y_side:.1f} '
                f'Q{-gw * 0.20:.1f} {y_base:.1f} {-gw * 0.56:.1f} {y_base:.1f} Z" '
                f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{gw * 0.56:.1f} {y_base:.1f} Q{gw * 0.96:.1f} {y_side:.1f} {gw * 0.44:.1f} {y_side:.1f} '
                f'Q{gw * 0.20:.1f} {y_base:.1f} {gw * 0.56:.1f} {y_base:.1f} Z" '
                f'fill="{grip_col}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{-gw * 0.48:.1f} {y_base:.1f} Q0 {y_tip:.1f} {gw * 0.48:.1f} {y_base:.1f} Z" '
                f'fill="{filigree}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
                f'<line x1="0" y1="{y_base:.1f}" x2="0" y2="{y_tip * 0.92:.1f}" stroke="{GOLD_D}" stroke-width="{1.1 * sc:.1f}" opacity="0.80"/>'
            )

    # Main grip core
    parts.append(
        f'<rect x="{-gw * 0.54:.1f}" y="{-gh * 0.50:.1f}" width="{gw * 1.08:.1f}" height="{gh:.1f}" '
        f'rx="{4.4 * sc:.1f}" fill="{grip_col}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}"/>'
    )

    if motif == "gandiva_solar":
        # Gandiva: 3 luminous solar grip bands across the ivory-gold riser!
        for gy_off in (-gh * 0.28, 0.0, gh * 0.28):
            parts.append(
                f'<rect x="{-gw * 0.62:.1f}" y="{gy_off - 3.6 * sc:.1f}" width="{gw * 1.24:.1f}" height="{7.2 * sc:.1f}" rx="{2.2 * sc:.1f}" '
                f'fill="{filigree}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
                f'<line x1="{-gw * 0.46:.1f}" y1="{gy_off:.1f}" x2="{gw * 0.46:.1f}" y2="{gy_off:.1f}" '
                f'stroke="{gem_col}" stroke-width="{1.8 * sc:.1f}"/>'
            )
    elif motif == "guru_rudraksha":
        # Acharya Drona: Crimson silk crisscrossed grip wrap + antique-brass end caps + dangling Rudraksha tassel!
        for dy_w in (-0.36, -0.18, 0.0, 0.18, 0.36):
            y1 = gh * dy_w
            parts.append(
                f'<line x1="{-gw * 0.50:.1f}" y1="{y1 - 3.5 * sc:.1f}" x2="{gw * 0.50:.1f}" y2="{y1 + 3.5 * sc:.1f}" '
                f'stroke="#7a1c14" stroke-width="{2.0 * sc:.1f}" stroke-linecap="round"/>'
                f'<line x1="{gw * 0.50:.1f}" y1="{y1 - 3.5 * sc:.1f}" x2="{-gw * 0.50:.1f}" y2="{y1 + 3.5 * sc:.1f}" '
                f'stroke="#df6452" stroke-width="{1.5 * sc:.1f}" stroke-linecap="round" opacity="0.82"/>'
            )
        # Antique-brass collar caps
        parts.append(
            f'<rect x="{-gw * 0.60:.1f}" y="{-gh * 0.52:.1f}" width="{gw * 1.20:.1f}" height="{6.2 * sc:.1f}" rx="{1.8 * sc:.1f}" fill="{prof["limb_inlay"]}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
            f'<rect x="{-gw * 0.60:.1f}" y="{gh * 0.52 - 6.2 * sc:.1f}" width="{gw * 1.20:.1f}" height="{6.2 * sc:.1f}" rx="{1.8 * sc:.1f}" fill="{prof["limb_inlay"]}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
        )
        # Dangling Rudraksha bead tassel hanging off the lower-back of the grip!
        parts.append(
            f'<path d="M{-gw * 0.50:.1f} {gh * 0.34:.1f} Q{-gw * 1.35:.1f} {gh * 0.62:.1f} {-gw * 1.45:.1f} {gh * 1.15:.1f}" '
            f'fill="none" stroke="{tassel_col}" stroke-width="{2.4 * sc:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{-gw * 1.18:.1f}" cy="{gh * 0.62:.1f}" r="{4.2 * sc:.1f}" fill="#7c3e1d" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<circle cx="{-gw * 1.35:.1f}" cy="{gh * 0.84:.1f}" r="{4.4 * sc:.1f}" fill="#8a4824" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<circle cx="{-gw * 1.44:.1f}" cy="{gh * 1.08:.1f}" r="{4.6 * sc:.1f}" fill="#7c3e1d" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<path d="M{-gw * 1.44 - 3.8 * sc:.1f} {gh * 1.18:.1f} L{-gw * 1.44:.1f} {gh * 1.56:.1f} L{-gw * 1.44 + 3.8 * sc:.1f} {gh * 1.18:.1f} Z" '
            f'fill="{tassel_col}" stroke="{INK}" stroke-width="{1.2 * sc:.1f}" stroke-linejoin="round"/>'
        )
    else:
        # Woven silk & chased gold diamond-crisscross grip wrap
        parts.append(
            f'<path d="M{-gw * 0.46:.1f} {-gh * 0.36:.1f} L{gw * 0.46:.1f} {-gh * 0.16:.1f} '
            f'M{gw * 0.46:.1f} {-gh * 0.36:.1f} L{-gw * 0.46:.1f} {-gh * 0.16:.1f} '
            f'M{-gw * 0.46:.1f} {gh * 0.16:.1f} L{gw * 0.46:.1f} {gh * 0.36:.1f} '
            f'M{gw * 0.46:.1f} {gh * 0.16:.1f} L{-gw * 0.46:.1f} {gh * 0.36:.1f}" '
            f'stroke="{tassel_col}" stroke-width="{2.0 * sc:.1f}" stroke-linecap="round" opacity="0.86"/>'
            f'<line x1="{-gw * 0.46:.1f}" y1="{-gh * 0.44:.1f}" x2="{gw * 0.46:.1f}" y2="{-gh * 0.44:.1f}" stroke="{filigree}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<line x1="{-gw * 0.46:.1f}" y1="{gh * 0.44:.1f}" x2="{gw * 0.46:.1f}" y2="{gh * 0.44:.1f}" stroke="{filigree}" stroke-width="{1.4 * sc:.1f}"/>'
        )

    # Central bespoke emblem boss
    if motif == "crescent_trishula":
        # Pinaka (Shiva): Prominent ivory-gold crescent moon (Chandra) emblem on dark-bronze boss!
        parts.append(
            f'<circle cx="0" cy="0" r="{8.4 * sc:.1f}" fill="#3c281c" stroke="{INK}" stroke-width="{1.8 * sc:.1f}"/>'
            f'<path d="M{-5.8 * sc:.1f} {-3.2 * sc:.1f} A{6.4 * sc:.1f} {6.4 * sc:.1f} 0 1 0 {5.8 * sc:.1f} {-3.2 * sc:.1f} '
            f'A{4.8 * sc:.1f} {3.8 * sc:.1f} 0 1 1 {-5.8 * sc:.1f} {-3.2 * sc:.1f} Z" '
            f'fill="#f2e6ce" stroke="{INK}" stroke-width="{1.2 * sc:.1f}"/>'
            f'<circle cx="0" cy="{-1.6 * sc:.1f}" r="{2.5 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
        )
    elif motif == "surya_mantra":
        # Vijaya (Karna): Prominent radiant 12-ray Surya sun-disc grip boss!
        parts.append(f'<circle cx="0" cy="0" r="{12.5 * sc:.1f}" fill="{prof["glow_col"]}" opacity="0.28" stroke="none"/>')
        for si in range(12):
            sa = si * math.pi / 6.0
            r_end = (10.5 if si % 2 == 0 else 7.8) * sc
            parts.append(
                f'<line x1="{math.cos(sa) * 4.2 * sc:.1f}" y1="{math.sin(sa) * 4.2 * sc:.1f}" '
                f'x2="{math.cos(sa) * r_end:.1f}" y2="{math.sin(sa) * r_end:.1f}" '
                f'stroke="{filigree}" stroke-width="{1.7 * sc:.1f}" stroke-linecap="round"/>'
            )
        parts.append(
            f'<circle cx="0" cy="0" r="{6.6 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{3.8 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.1 * sc:.1f}"/>'
            f'<circle cx="{-1.1 * sc:.1f}" cy="{-1.1 * sc:.1f}" r="{1.2 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif motif == "kaustubha_chakra":
        # Sharnga (Vishnu/Krishna): Warm-jade & lotus-gold Kaustubha diamond medallion
        jade_c = prof.get("jade_col", "#3f8268")
        parts.append(
            f'<polygon points="0,{-7.8 * sc:.1f} {7.0 * sc:.1f},0 0,{7.8 * sc:.1f} {-7.0 * sc:.1f},0" '
            f'fill="{filigree}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-5.0 * sc:.1f} {4.4 * sc:.1f},0 0,{5.0 * sc:.1f} {-4.4 * sc:.1f},0" '
            f'fill="{jade_c}" stroke="{INK}" stroke-width="{1.0 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{-0.8 * sc:.1f}" cy="{-1.2 * sc:.1f}" r="{1.3 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif motif == "sun_crest_rings":
        # Raudra (Abhimanyu): Golden sun-crest halo ring boss
        parts.append(
            f'<circle cx="0" cy="0" r="{8.2 * sc:.1f}" fill="none" stroke="{filigree}" stroke-width="{2.4 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{5.0 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<circle cx="{-1.0 * sc:.1f}" cy="{-1.0 * sc:.1f}" r="{1.4 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif motif == "ganga_waves":
        # Gangeya (Bhishma): Ancient ivory-silver patriarch crest
        parts.append(
            f'<circle cx="0" cy="0" r="{6.6 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}"/>'
            f'<path d="M{-4.2 * sc:.1f} {0.5 * sc:.1f} Q{-2.0 * sc:.1f} {-2.5 * sc:.1f} 0 {0.5 * sc:.1f} Q{2.0 * sc:.1f} {3.5 * sc:.1f} {4.2 * sc:.1f} {0.5 * sc:.1f}" '
            f'fill="none" stroke="{gem_col}" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round"/>'
        )
    elif motif not in ("gandiva_solar", "guru_rudraksha"):
        # Kodanda, Shweta, Uttara: Royal lotus-bezel cabochon
        parts.append(
            f'<circle cx="0" cy="0" r="{5.8 * sc:.1f}" fill="{filigree}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{3.7 * sc:.1f}" fill="{gem_col}" stroke="{INK}" stroke-width="{1.2 * sc:.1f}"/>'
            f'<circle cx="{-1.1 * sc:.1f}" cy="{-1.1 * sc:.1f}" r="{1.3 * sc:.1f}" fill="#f7edd8" opacity="0.94"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _bowstring_harmonic_svg(tip_up, tip_dn, draw_hand, ax, ay, fd, draw_amt,
                            string_locked, vib_u, sc, prof, is_front=False, is_pushpa=False):
    """Render taut or post-release vibrating bowstring with multi-harmonic standing waves & nock tension ripples.

    Works cleanly across `side`, `three_quarter`, and `front` views with 0 pure white / 0 cold cyan.
    Returns `(svg_str, nock_pt)`.
    """
    str_col = prof["str_col"]
    glow_col = prof["glow_col"]
    filigree = prof["filigree"]
    dx_h, dy_h = float(draw_hand[0]), float(draw_hand[1])
    draw_amt = _clamp01(draw_amt)
    vib_u = _clamp01(vib_u)
    parts = []

    if string_locked:
        nock_pt = (dx_h, dy_h)
        glow_op = 0.36 + 0.30 * draw_amt
        # Outer luminous tension halo
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{glow_col}" stroke-width="{max(5.0, 9.2 * sc):.1f}" stroke-linejoin="round" opacity="{glow_op:.2f}"/>'
        )
        # Taut standing-wave harmonic shimmer hugging both string halves at mid-to-full draw
        if draw_amt > 0.22:
            h_amp = (2.6 + 4.4 * draw_amt) * sc
            h_op = 0.34 + 0.34 * draw_amt
            for seg_idx, (p0, p1) in enumerate(((tip_up, nock_pt), (nock_pt, tip_dn))):
                sx, sy = p1[0] - p0[0], p1[1] - p0[1]
                sl = math.hypot(sx, sy) or 1.0
                nx, ny = -sy / sl, sx / sl
                pts_a, pts_b = [], []
                n_steps = 8
                for k in range(n_steps + 1):
                    u = k / float(n_steps)
                    env = math.sin(math.pi * u)
                    w1 = math.sin(2.0 * math.pi * u + seg_idx * 1.4) * h_amp * env
                    w2 = -math.sin(3.0 * math.pi * u + seg_idx * 0.9) * (h_amp * 0.62) * env
                    bx0 = _lerp(p0[0], p1[0], u)
                    by0 = _lerp(p0[1], p1[1], u)
                    pts_a.append((bx0 + nx * w1, by0 + ny * w1))
                    pts_b.append((bx0 + nx * w2, by0 + ny * w2))
                da = f"M{pts_a[0][0]:.1f} {pts_a[0][1]:.1f}" + "".join(f" L{px:.1f} {py:.1f}" for px, py in pts_a[1:])
                db = f"M{pts_b[0][0]:.1f} {pts_b[0][1]:.1f}" + "".join(f" L{px:.1f} {py:.1f}" for px, py in pts_b[1:])
                parts.append(
                    f'<path d="{da}" fill="none" stroke="{filigree}" stroke-width="{max(1.2, 1.8 * sc):.1f}" opacity="{h_op:.2f}"/>'
                    f'<path d="{db}" fill="none" stroke="{glow_col}" stroke-width="{max(1.0, 1.4 * sc):.1f}" opacity="{h_op * 0.72:.2f}"/>'
                )
            # Subtle nock-tension ripple arcs radiating behind the draw hand
            r_t = (10.0 + 7.0 * draw_amt) * sc
            parts.append(
                f'<circle cx="{dx_h:.1f}" cy="{dy_h:.1f}" r="{r_t:.1f}" fill="none" stroke="{glow_col}" '
                f'stroke-width="{1.6 * sc:.1f}" stroke-dasharray="{4.5 * sc:.1f} {4.5 * sc:.1f}" opacity="{0.58 * draw_amt:.2f}"/>'
            )

        # Primary taut V-string (dark ink outline + warm cream/gold core)
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{max(2.9, 4.7 * sc):.1f}" stroke-linejoin="round"/>'
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{str_col}" stroke-width="{max(1.6, 2.7 * sc):.1f}" stroke-linejoin="round"/>'
        )
        if is_pushpa:
            for seg_p0, seg_p1 in ((tip_up, nock_pt), (nock_pt, tip_dn)):
                for bi in range(1, 5):
                    bu = bi / 5.0
                    bx_b = _lerp(seg_p0[0], seg_p1[0], bu)
                    by_b = _lerp(seg_p0[1], seg_p1[1], bu)
                    parts.append(
                        f'<circle cx="{bx_b:.1f}" cy="{by_b:.1f}" r="{2.4 * sc:.1f}" fill="#e5b646" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
                    )
    else:
        # Post-release damped multi-harmonic bowstring vibration (fundamental + 2nd + 3rd harmonic echo waves)
        sx = tip_dn[0] - tip_up[0]
        sy = tip_dn[1] - tip_up[1]
        sl = math.hypot(sx, sy) or 1.0
        # Normal direction perpendicular to bow chord (aligned with aim_vec or facing)
        nx, ny = (fd, 0.0) if is_front else (ax, ay)
        if math.hypot(nx, ny) < 0.05:
            nx, ny = -sy / sl, sx / sl
        else:
            nl = math.hypot(nx, ny)
            nx, ny = nx / nl, ny / nl

        damp = math.exp(-vib_u * 4.0) if vib_u > 0.0 else 0.0
        fund_amp = (math.sin(vib_u * 30.0) * damp * 19.0 * sc) if vib_u > 0.0 else 0.0
        mid_x = 0.5 * (tip_up[0] + tip_dn[0]) + nx * fund_amp
        mid_y = 0.5 * (tip_up[1] + tip_dn[1]) + ny * fund_amp
        nock_pt = (mid_x, mid_y)

        if vib_u > 0.005 and damp > 0.04:
            # Multi-harmonic ghost waves (2nd harmonic S-wave + opposite-phase fundamental envelope + 3rd harmonic shimmer)
            n_steps = 14
            h2_pts, h3_pts, env_pos, env_neg = [], [], [], []
            env_r = (14.5 * damp) * sc
            for k in range(n_steps + 1):
                u = k / float(n_steps)
                bx0 = _lerp(tip_up[0], tip_dn[0], u)
                by0 = _lerp(tip_up[1], tip_dn[1], u)
                s1 = math.sin(math.pi * u)
                s2 = math.sin(2.0 * math.pi * u) * math.cos(vib_u * 46.0) * damp * 11.5 * sc
                s3 = math.sin(3.0 * math.pi * u) * math.sin(vib_u * 64.0) * damp * 6.5 * sc
                h2_pts.append((bx0 + nx * s2, by0 + ny * s2))
                h3_pts.append((bx0 + nx * s3, by0 + ny * s3))
                env_pos.append((bx0 + nx * s1 * env_r, by0 + ny * s1 * env_r))
                env_neg.append((bx0 - nx * s1 * env_r, by0 - ny * s1 * env_r))

            def _poly_d(pts):
                return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{px:.1f} {py:.1f}" for px, py in pts[1:])

            parts.append(
                f'<path d="{_poly_d(env_pos)}" fill="none" stroke="{glow_col}" stroke-width="{max(2.2, 4.0 * sc):.1f}" opacity="{0.36 * damp:.2f}"/>'
                f'<path d="{_poly_d(env_neg)}" fill="none" stroke="{glow_col}" stroke-width="{max(2.2, 4.0 * sc):.1f}" opacity="{0.30 * damp:.2f}"/>'
                f'<path d="{_poly_d(h2_pts)}" fill="none" stroke="{filigree}" stroke-width="{max(1.5, 2.5 * sc):.1f}" opacity="{0.76 * damp:.2f}"/>'
                f'<path d="{_poly_d(h3_pts)}" fill="none" stroke="{str_col}" stroke-width="{max(1.1, 1.7 * sc):.1f}" opacity="{0.64 * damp:.2f}"/>'
            )
            # Acoustic twang-wave arcs rippling outward from bowstring midpoint
            cx_m = 0.5 * (tip_up[0] + tip_dn[0])
            cy_m = 0.5 * (tip_up[1] + tip_dn[1])
            for ring_k in (1.0, 1.75):
                rr = (10.0 + 20.0 * vib_u) * ring_k * sc
                parts.append(
                    f'<ellipse cx="{cx_m:.1f}" cy="{cy_m:.1f}" rx="{rr * 0.52:.1f}" ry="{rr:.1f}" '
                    f'fill="none" stroke="{filigree}" stroke-width="{max(1.0, 1.8 * sc):.1f}" opacity="{0.44 * damp / ring_k:.2f}"/>'
                )

        # Primary damped vibrating bowstring
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{mid_x:.1f} {mid_y:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{glow_col}" stroke-width="{max(4.4, 7.6 * sc):.1f}" opacity="{0.28 + 0.24 * damp:.2f}"/>'
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{mid_x:.1f} {mid_y:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{max(2.6, 4.1 * sc):.1f}"/>'
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{mid_x:.1f} {mid_y:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{str_col}" stroke-width="{max(1.6, 2.5 * sc):.1f}"/>'
        )
    return "".join(parts), nock_pt


def _render_dhanush_bow(bow_hand, draw_hand, facing, draw_amt, string_locked=True,
                        aim_vec=None, vib_u=0.0, scale=1.0, style="gold", bow_name=None):
    """Render a museum-grade flexing Indian Dhanush bow oriented perpendicular to `aim_vec` (side view).

    Supports all 10+ unique mythological bows (`gandiva`, `vijaya`, `kodanda`, `sharnga`, `pinaka`,
    `gangeya_bow`/`bhishma_bow`, `acharya_bow`/`drona_bow`, `raudra_bow`/`abhimanyu_bow`,
    `shweta_bow`, `uttara_bow`, `pushpa_dhanush`) with distinct silhouettes, tips, and warm-crayon palettes.
    """
    fd = 1.0 if facing >= 0 else -1.0
    sc = max(0.05, _safe_float(scale, 1.0))
    draw_amt = _clamp01(draw_amt)
    vib_u = _clamp01(vib_u)
    bx, by = _safe_float(bow_hand[0]), _safe_float(bow_hand[1])
    dx_h, dy_h = _safe_float(draw_hand[0]), _safe_float(draw_hand[1])

    if aim_vec is not None:
        al = math.hypot(_safe_float(aim_vec[0]), _safe_float(aim_vec[1])) or 1.0
        ax, ay = _safe_float(aim_vec[0]) / al, _safe_float(aim_vec[1]) / al
    elif string_locked and math.hypot(bx - dx_h, by - dy_h) > 14.0:
        vx, vy = bx - dx_h, by - dy_h
        vl = math.hypot(vx, vy) or 1.0
        ax, ay = vx / vl, vy / vl
    else:
        ax, ay = fd, 0.0

    px_u, py_u = ay * fd, -ax * fd
    aim_deg = math.degrees(math.atan2(ay, ax))

    bkey, prof = _resolve_bow_profile(style=style, bow_name=bow_name)
    limb_body = prof["limb_body"]
    limb_hi = prof["limb_hi"]
    limb_inlay = prof["limb_inlay"]
    filigree = prof["filigree"]
    is_pushpa = (bkey == "pushpa_dhanush")
    h_mult = prof.get("limb_h_mult", 1.0)
    w_mult = prof.get("limb_w_mult", 1.0)

    limb_h = 122.0 * sc * h_mult * (1.0 - 0.068 * draw_amt)
    (c1_up, c2_up, tip_up), (c1_dn, c2_dn, tip_dn) = _limb_geometry_cubic(
        bx, by, ax, ay, px_u, py_u, limb_h, draw_amt, sc, prof
    )

    parts = [f'<g class="fx-dhanush-bow fx-bow-{bkey}" pointer-events="none">']

    # 1. Taut / vibrating harmonic bowstring
    str_svg, nock_pt = _bowstring_harmonic_svg(
        tip_up, tip_dn, (dx_h, dy_h), ax, ay, fd, draw_amt,
        string_locked, vib_u, sc, prof, is_front=False, is_pushpa=is_pushpa,
    )
    parts.append(str_svg)

    # 2. Carved unique-silhouette bow limbs (multi-layer beveled spine + inlay + filigree dash)
    bow_d = (
        f"M{bx:.1f} {by:.1f} C{c1_up[0]:.1f} {c1_up[1]:.1f} {c2_up[0]:.1f} {c2_up[1]:.1f} {tip_up[0]:.1f} {tip_up[1]:.1f} "
        f"M{bx:.1f} {by:.1f} C{c1_dn[0]:.1f} {c1_dn[1]:.1f} {c2_dn[0]:.1f} {c2_dn[1]:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}"
    )
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK}" stroke-width="{18.5 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_body}" stroke-width="{12.6 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_hi}" stroke-width="{8.2 * w_mult * sc:.1f}" stroke-linecap="round" opacity="0.74"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_inlay}" stroke-width="{4.6 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{filigree}" stroke-width="{2.0 * w_mult * sc:.1f}" '
        f'stroke-dasharray="{8.0 * sc:.1f} {6.0 * sc:.1f}" stroke-linecap="round" opacity="0.92"/>'
    )

    # 3. Engraved bespoke limb surface motifs + chased filigree collar bands
    parts.append(_bow_limb_carved_filigree_svg((bx, by), c1_up, c2_up, tip_up, sc, prof))
    parts.append(_bow_limb_carved_filigree_svg((bx, by), c1_dn, c2_dn, tip_dn, sc, prof))
    for frac in (0.26, 0.52, 0.76):
        pt_u, ang_u = _cbez_pt_and_tan((bx, by), c1_up, c2_up, tip_up, frac)
        pt_d, ang_d = _cbez_pt_and_tan((bx, by), c1_dn, c2_dn, tip_dn, frac)
        bw = 7.8 if frac < 0.6 else 6.6
        parts.append(_limb_filigree_band_svg(pt_u[0], pt_u[1], ang_u, sc, prof, band_w=bw))
        parts.append(_limb_filigree_band_svg(pt_d[0], pt_d[1], ang_d, sc, prof, band_w=bw))

    # 4. Bespoke limb-tip finials (twin lotus-horns, tridents, chakras, bells, silvered horns, etc.)
    _, tip_u_ang = _cbez_pt_and_tan((bx, by), c1_up, c2_up, tip_up, 0.98)
    _, tip_d_ang = _cbez_pt_and_tan((bx, by), c1_dn, c2_dn, tip_dn, 0.98)
    parts.append(_lotus_tip_finial_svg(tip_up[0], tip_up[1], tip_u_ang, sc, prof, is_top=True))
    parts.append(_lotus_tip_finial_svg(tip_dn[0], tip_dn[1], tip_d_ang, sc, prof, is_top=False))

    # 5. Bespoke riser grip wrap & central emblem
    grip_rot = aim_deg if fd > 0 else aim_deg + 180.0
    parts.append(_bow_riser_grip_svg(bx, by, grip_rot, sc, prof, gw_mult=1.0))

    parts.append("</g>")
    return "".join(parts), dict(tip_up=tip_up, tip_dn=tip_dn, aim_vec=(ax, ay), aim_deg=aim_deg, nock_pt=nock_pt)


def _render_front_dhanush_bow(bow_hand, draw_hand, facing, draw_amt, string_locked=True,
                              elev_bias=0.0, vib_u=0.0, scale=1.0, style="gold", view="front", bow_name=None):
    """Render a museum-grade foreshortened Dhanush bow for `view='front'` or `view='three_quarter'`."""
    fd = 1.0 if facing >= 0 else -1.0
    sc = max(0.05, _safe_float(scale, 1.0))
    draw_amt = _clamp01(draw_amt)
    vib_u = _clamp01(vib_u)
    elev_bias = _safe_float(elev_bias, 0.0)
    bx, by = _safe_float(bow_hand[0]), _safe_float(bow_hand[1])
    dx_h, dy_h = _safe_float(draw_hand[0]), _safe_float(draw_hand[1])
    is_front = (_norm_view(view) == "front")

    bkey, prof = _resolve_bow_profile(style=style, bow_name=bow_name)
    limb_body = prof["limb_body"]
    limb_hi = prof["limb_hi"]
    limb_inlay = prof["limb_inlay"]
    filigree = prof["filigree"]
    h_mult = prof.get("limb_h_mult", 1.0)
    bw_mult = prof.get("limb_w_mult", 1.0)

    if is_front:
        cant_x = -fd * (12.0 + 6.0 * draw_amt) * sc
        limb_h = (134.0 * h_mult * (1.0 - 0.08 * draw_amt)) * sc
        recede_x = (dx_h - bx) * (0.14 + 0.16 * draw_amt)
        elev_shift = elev_bias * 24.0 * sc
        tip_up = (bx + cant_x + recede_x, by - limb_h - elev_shift * 0.45)
        tip_dn = (bx - cant_x * 0.65 + recede_x, by + limb_h - elev_shift * 0.25)
        out_dir = -fd
        c1_up = (bx + out_dir * (24.0 + 8.0 * draw_amt) * sc, by - limb_h * 0.36)
        c2_up = (bx + out_dir * (16.0 + 4.0 * draw_amt) * sc, by - limb_h * 0.72)
        c1_dn = (bx + out_dir * (22.0 + 7.0 * draw_amt) * sc, by + limb_h * 0.36)
        c2_dn = (bx + out_dir * (14.0 + 4.0 * draw_amt) * sc, by + limb_h * 0.72)
        aim_vec = (-fd * 0.18, -elev_bias * 0.45)
        aim_deg = math.degrees(math.atan2(aim_vec[1], aim_vec[0])) if math.hypot(*aim_vec) > 0.01 else 0.0
    else:
        vx = bx - dx_h
        vy = by - dy_h
        vl = math.hypot(vx, vy) or 1.0
        ax, ay = vx / vl, vy / vl
        if abs(elev_bias) > 0.01:
            el_r = math.radians(32.0 * elev_bias)
            ax = fd * math.cos(el_r) * 0.92
            ay = -math.sin(el_r)
            vl = math.hypot(ax, ay) or 1.0
            ax, ay = ax / vl, ay / vl
        px_u, py_u = ay * fd, -ax * fd
        limb_h = 126.0 * sc * h_mult * (1.0 - 0.075 * draw_amt)
        (c1_up, c2_up, tip_up), (c1_dn, c2_dn, tip_dn) = _limb_geometry_cubic(
            bx, by, ax, ay, px_u, py_u, limb_h, draw_amt, sc * 0.92, prof
        )
        aim_vec = (ax, ay)
        aim_deg = math.degrees(math.atan2(ay, ax))

    parts = [f'<g class="fx-dhanush-bow-persp fx-bow-{bkey}" pointer-events="none">']

    # 1. Taut / vibrating harmonic bowstring
    str_svg, nock_pt = _bowstring_harmonic_svg(
        tip_up, tip_dn, (dx_h, dy_h), aim_vec[0], aim_vec[1], fd, draw_amt,
        string_locked, vib_u, sc, prof, is_front=is_front, is_pushpa=(bkey == "pushpa_dhanush"),
    )
    parts.append(str_svg)

    # 2. Foreshortened carved bow limbs
    bow_d = (
        f"M{bx:.1f} {by:.1f} C{c1_up[0]:.1f} {c1_up[1]:.1f} {c2_up[0]:.1f} {c2_up[1]:.1f} {tip_up[0]:.1f} {tip_up[1]:.1f} "
        f"M{bx:.1f} {by:.1f} C{c1_dn[0]:.1f} {c1_dn[1]:.1f} {c2_dn[0]:.1f} {c2_dn[1]:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}"
    )
    w_mult = (1.15 if is_front else 1.08) * bw_mult
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK}" stroke-width="{18.5 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_body}" stroke-width="{12.4 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_hi}" stroke-width="{8.0 * w_mult * sc:.1f}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="{bow_d}" fill="none" stroke="{limb_inlay}" stroke-width="{4.8 * w_mult * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{filigree}" stroke-width="{2.0 * w_mult * sc:.1f}" '
        f'stroke-dasharray="{8.0 * sc:.1f} {6.0 * sc:.1f}" stroke-linecap="round" opacity="0.92"/>'
    )

    # 3. Engraved bespoke limb motifs + collar bands
    parts.append(_bow_limb_carved_filigree_svg((bx, by), c1_up, c2_up, tip_up, sc * (1.12 if is_front else 1.04) * 0.94, prof))
    parts.append(_bow_limb_carved_filigree_svg((bx, by), c1_dn, c2_dn, tip_dn, sc * (1.12 if is_front else 1.04) * 0.94, prof))
    for frac in (0.28, 0.56, 0.78):
        pt_u, ang_u = _cbez_pt_and_tan((bx, by), c1_up, c2_up, tip_up, frac)
        pt_d, ang_d = _cbez_pt_and_tan((bx, by), c1_dn, c2_dn, tip_dn, frac)
        parts.append(_limb_filigree_band_svg(pt_u[0], pt_u[1], ang_u, sc * (1.12 if is_front else 1.04) * 0.94, prof, band_w=7.4))
        parts.append(_limb_filigree_band_svg(pt_d[0], pt_d[1], ang_d, sc * (1.12 if is_front else 1.04) * 0.94, prof, band_w=7.4))

    # 4. Bespoke limb-tip finials
    _, tip_u_ang = _cbez_pt_and_tan((bx, by), c1_up, c2_up, tip_up, 0.98)
    _, tip_d_ang = _cbez_pt_and_tan((bx, by), c1_dn, c2_dn, tip_dn, 0.98)
    parts.append(_lotus_tip_finial_svg(tip_up[0], tip_up[1], tip_u_ang, sc, prof, is_top=True))
    parts.append(_lotus_tip_finial_svg(tip_dn[0], tip_dn[1], tip_d_ang, sc, prof, is_top=False))

    # 5. Prominent foreground riser grip
    grip_rot = (-fd * 6.0) if is_front else (aim_deg if fd > 0 else aim_deg + 180.0)
    parts.append(_bow_riser_grip_svg(bx, by, grip_rot, sc, prof, gw_mult=(1.12 if is_front else 1.02)))

    parts.append("</g>")
    return "".join(parts), dict(tip_up=tip_up, tip_dn=tip_dn, aim_vec=aim_vec, aim_deg=aim_deg, nock_pt=nock_pt)


def _museum_arrow_svg(tail_x, tail_y, angle_deg, length=168.0, sc=1.0, glowing=True,
                      arrow_kind="broadhead", glow_color="#f2d17c"):
    """Museum-grade Indian celestial arrow with barbed multi-layered feather fletching,
    temple-gold filigree shaft collars, and beveled broadhead or Ardhachandra crescent arrowhead."""
    tx, ty = _safe_float(tail_x), _safe_float(tail_y)
    ang = _safe_float(angle_deg)
    ln = max(40.0, _safe_float(length, 168.0))
    sc = max(0.05, _safe_float(sc, 1.0))
    ak = str(arrow_kind or "broadhead").strip().lower()
    spec = CELESTIAL_ARROWS.get(ak, CELESTIAL_ARROWS["broadhead"])
    shaft_c = spec["shaft"]
    f1 = spec["fletch1"]
    f2 = spec["fletch2"]
    gcol = glow_color or spec["glow"]
    head_t = spec["head"]
    gid = _uid("arrg")

    parts = [
        f'<g transform="translate({tx:.1f} {ty:.1f}) rotate({ang:.2f})" pointer-events="none">',
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{GOLD_D}"/>'
        f'<stop offset="45%" stop-color="{GOLD}"/>'
        f'<stop offset="82%" stop-color="{GOLD_L}"/>'
        f'<stop offset="100%" stop-color="#f7edd8"/>'
        f'</linearGradient></defs>',
    ]
    if glowing:
        parts.append(
            f'<line x1="4" y1="0" x2="{ln + 12 * sc:.1f}" y2="0" stroke="{gcol}" '
            f'stroke-width="{13.5 * sc:.1f}" stroke-linecap="round" opacity="0.34"/>'
        )

    # 1. Layered barbed feather fletching (upper + lower crimson/ivory plumes + gold nock wrap)
    fl_len = 34.0 * sc
    fl_h = 11.5 * sc
    for sgn in (-1.0, 1.0):
        parts.append(
            f'<path d="M{2 * sc:.1f} {sgn * 2.0 * sc:.1f} '
            f'L{fl_len * 0.25:.1f} {sgn * fl_h:.1f} '
            f'L{fl_len * 0.45:.1f} {sgn * fl_h * 0.80:.1f} '
            f'L{fl_len * 0.62:.1f} {sgn * fl_h * 0.96:.1f} '
            f'L{fl_len:.1f} {sgn * 2.2 * sc:.1f} Z" '
            f'fill="{f1}" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{6 * sc:.1f} {sgn * 2.2 * sc:.1f} '
            f'L{fl_len * 0.36:.1f} {sgn * fl_h * 0.62:.1f} '
            f'L{fl_len * 0.84:.1f} {sgn * 2.2 * sc:.1f} Z" '
            f'fill="{f2}" opacity="0.80" stroke="none"/>'
        )
    # Gold nock cap & silk binding
    parts.append(
        f'<rect x="{-2 * sc:.1f}" y="{-3.8 * sc:.1f}" width="{8 * sc:.1f}" height="{7.6 * sc:.1f}" rx="{2.0 * sc:.1f}" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="{1.7 * sc:.1f}"/>'
    )

    # 2. Tapered golden shaft + chased temple-gold filigree collar bands
    shaft_end = ln - 18.0 * sc
    parts.append(
        f'<line x1="{4 * sc:.1f}" y1="0" x2="{shaft_end:.1f}" y2="0" stroke="{INK}" stroke-width="{7.2 * sc:.1f}" stroke-linecap="round"/>'
        f'<line x1="{4 * sc:.1f}" y1="0" x2="{shaft_end:.1f}" y2="0" stroke="{shaft_c}" stroke-width="{4.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<line x1="{6 * sc:.1f}" y1="{-1.0 * sc:.1f}" x2="{shaft_end:.1f}" y2="{-1.0 * sc:.1f}" stroke="#f7edd8" stroke-width="{1.4 * sc:.1f}" opacity="0.78"/>'
    )
    for frac in (0.34, 0.78):
        cx_b = shaft_end * frac
        parts.append(
            f'<rect x="{cx_b - 3.5 * sc:.1f}" y="{-4.2 * sc:.1f}" width="{7.0 * sc:.1f}" height="{8.4 * sc:.1f}" rx="{1.5 * sc:.1f}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="{1.5 * sc:.1f}"/>'
        )

    # 3. Arrowhead socket collar + beveled golden broadhead OR Ardhachandra crescent blade
    hx = shaft_end
    parts.append(
        f'<rect x="{hx - 4.0 * sc:.1f}" y="{-5.0 * sc:.1f}" width="{8.5 * sc:.1f}" height="{10.0 * sc:.1f}" rx="{2.0 * sc:.1f}" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}"/>'
        f'<circle cx="{hx:.1f}" cy="0" r="{2.2 * sc:.1f}" fill="#d83c2c" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
    )
    if head_t == "agneyastra":
        # Agneyastra: swept jagged multi-tongue flame barb + glowing ember spear core
        gid_f = _uid("agnh")
        tip_x = hx + 38.0 * sc
        parts.append(
            f'<defs><linearGradient id="{gid_f}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#c8322c"/><stop offset="52%" stop-color="#e29232"/><stop offset="100%" stop-color="#f7edd8"/>'
            f'</linearGradient></defs>'
            # Swept flame-barb aura behind head
            f'<path d="M{hx - 14 * sc:.1f} {-9 * sc:.1f} Q{hx + 4 * sc:.1f} {-20 * sc:.1f} {hx + 18 * sc:.1f} {-11 * sc:.1f} '
            f'L{tip_x + 6 * sc:.1f} 0 L{hx + 18 * sc:.1f} {11 * sc:.1f} Q{hx + 4 * sc:.1f} {20 * sc:.1f} {hx - 14 * sc:.1f} {9 * sc:.1f} Z" '
            f'fill="#e29232" opacity="0.34"/>'
            # Outer jagged multi-tongue crimson-amber flame barbs
            f'<path d="M{hx + 2 * sc:.1f} {-5 * sc:.1f} L{hx - 5 * sc:.1f} {-14 * sc:.1f} L{hx + 11 * sc:.1f} {-11 * sc:.1f} '
            f'L{hx + 8 * sc:.1f} {-18 * sc:.1f} L{hx + 22 * sc:.1f} {-8 * sc:.1f} L{tip_x:.1f} 0 '
            f'L{hx + 22 * sc:.1f} {8 * sc:.1f} L{hx + 8 * sc:.1f} {18 * sc:.1f} L{hx + 11 * sc:.1f} {11 * sc:.1f} '
            f'L{hx - 5 * sc:.1f} {14 * sc:.1f} L{hx + 2 * sc:.1f} {5 * sc:.1f} Z" '
            f'fill="url(#{gid_f})" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            # Inner blazing warm-cream flame spear
            f'<path d="M{hx + 5 * sc:.1f} {-3.2 * sc:.1f} L{hx + 16 * sc:.1f} {-6.2 * sc:.1f} L{tip_x - 4 * sc:.1f} 0 '
            f'L{hx + 16 * sc:.1f} {6.2 * sc:.1f} L{hx + 5 * sc:.1f} {3.2 * sc:.1f} Z" fill="#f7edd8" opacity="0.90"/>'
            # Trailing flame ember sparks
            f'<circle cx="{hx - 16 * sc:.1f}" cy="{-8 * sc:.1f}" r="{2.4 * sc:.1f}" fill="#f0c45a" opacity="0.88"/>'
            f'<circle cx="{hx - 24 * sc:.1f}" cy="{7 * sc:.1f}" r="{2.0 * sc:.1f}" fill="#d83c2c" opacity="0.82"/>'
        )
    elif head_t == "varunastra":
        # Varunastra: indigo-slate & warm jade wave trident-tip (ZERO cold cyan!)
        gid_v = _uid("varh")
        tip_x = hx + 39.0 * sc
        parts.append(
            f'<defs><linearGradient id="{gid_v}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#3b4d70"/><stop offset="55%" stop-color="#4c8274"/><stop offset="100%" stop-color="#d4dfd6"/>'
            f'</linearGradient></defs>'
            # Soft jade-slate wave mist glow
            f'<ellipse cx="{hx + 18 * sc:.1f}" cy="0" rx="{24 * sc:.1f}" ry="{16 * sc:.1f}" fill="#78a898" opacity="0.28"/>'
            # Upper & lower curling ocean-wave trident prongs
            f'<path d="M{hx + 3 * sc:.1f} {-4.5 * sc:.1f} Q{hx + 10 * sc:.1f} {-19 * sc:.1f} {hx + 27 * sc:.1f} {-13 * sc:.1f} '
            f'Q{hx + 20 * sc:.1f} {-11 * sc:.1f} {hx + 14 * sc:.1f} {-5 * sc:.1f} Z" '
            f'fill="url(#{gid_v})" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 3 * sc:.1f} {4.5 * sc:.1f} Q{hx + 10 * sc:.1f} {19 * sc:.1f} {hx + 27 * sc:.1f} {13 * sc:.1f} '
            f'Q{hx + 20 * sc:.1f} {11 * sc:.1f} {hx + 14 * sc:.1f} {5 * sc:.1f} Z" '
            f'fill="url(#{gid_v})" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            # Central hydro-spear trident tip
            f'<path d="M{hx + 4 * sc:.1f} {-4.2 * sc:.1f} L{hx + 18 * sc:.1f} {-6.2 * sc:.1f} L{tip_x:.1f} 0 '
            f'L{hx + 18 * sc:.1f} {6.2 * sc:.1f} L{hx + 4 * sc:.1f} {4.2 * sc:.1f} Z" '
            f'fill="url(#{gid_v})" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            f'<line x1="{hx + 7 * sc:.1f}" y1="0" x2="{tip_x - 3 * sc:.1f}" y2="0" stroke="#f2ebd8" stroke-width="{1.8 * sc:.1f}" opacity="0.90"/>'
            # Jade wave-mist droplets trailing the collar
            f'<circle cx="{hx - 12 * sc:.1f}" cy="{-10 * sc:.1f}" r="{2.4 * sc:.1f}" fill="#a6c4b8" stroke="{INK}" stroke-width="{0.8 * sc:.1f}"/>'
            f'<circle cx="{hx - 20 * sc:.1f}" cy="{9 * sc:.1f}" r="{2.1 * sc:.1f}" fill="#78a898" stroke="{INK}" stroke-width="{0.8 * sc:.1f}"/>'
        )
    elif head_t == "indrastra":
        # Indrastra: forked amber vajra-lightning barb with crackling golden arcs
        gid_i = _uid("indh")
        tip_x = hx + 40.0 * sc
        parts.append(
            f'<defs><linearGradient id="{gid_i}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#d98c2b"/><stop offset="55%" stop-color="#f5d882"/><stop offset="100%" stop-color="#f7edd8"/>'
            f'</linearGradient></defs>'
            f'<ellipse cx="{hx + 18 * sc:.1f}" cy="0" rx="{25 * sc:.1f}" ry="{15 * sc:.1f}" fill="#f5d882" opacity="0.32"/>'
            # Upper & lower jagged forked lightning prongs
            f'<path d="M{hx + 3 * sc:.1f} {-4 * sc:.1f} L{hx + 12 * sc:.1f} {-14 * sc:.1f} L{hx + 17 * sc:.1f} {-9 * sc:.1f} '
            f'L{hx + 30 * sc:.1f} {-13 * sc:.1f} L{hx + 21 * sc:.1f} {-4 * sc:.1f} L{tip_x:.1f} 0 '
            f'L{hx + 21 * sc:.1f} {4 * sc:.1f} L{hx + 30 * sc:.1f} {13 * sc:.1f} L{hx + 17 * sc:.1f} {9 * sc:.1f} '
            f'L{hx + 12 * sc:.1f} {14 * sc:.1f} L{hx + 3 * sc:.1f} {4 * sc:.1f} Z" '
            f'fill="url(#{gid_i})" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            # Bright warm-cream lightning spine
            f'<path d="M{hx + 5 * sc:.1f} 0 L{hx + 14 * sc:.1f} {-3.0 * sc:.1f} L{hx + 22 * sc:.1f} {2.6 * sc:.1f} L{tip_x - 3 * sc:.1f} 0" '
            f'fill="none" stroke="#f7edd8" stroke-width="{2.0 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
            # Crackling amber micro-sparks
            f'<path d="M{hx - 14 * sc:.1f} {-6 * sc:.1f} L{hx - 6 * sc:.1f} {-13 * sc:.1f} L{hx + 2 * sc:.1f} {-9 * sc:.1f}" '
            f'fill="none" stroke="#f5d882" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round"/>'
            f'<path d="M{hx - 16 * sc:.1f} {7 * sc:.1f} L{hx - 8 * sc:.1f} {13 * sc:.1f} L{hx + 1 * sc:.1f} {9 * sc:.1f}" '
            f'fill="none" stroke="#f5d882" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round"/>'
        )
    elif head_t == "nagastra":
        # Nagastra: emerald-gold flared cobra-head tip with glowing ruby eyes & forked golden tongue
        gid_n = _uid("nagh")
        tip_x = hx + 38.0 * sc
        parts.append(
            f'<defs><linearGradient id="{gid_n}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#2b6b46"/><stop offset="58%" stop-color="#5aa878"/><stop offset="100%" stop-color="#e0b44a"/>'
            f'</linearGradient></defs>'
            # Coiled emerald-gold aura around cobra collar
            f'<ellipse cx="{hx + 15 * sc:.1f}" cy="0" rx="{22 * sc:.1f}" ry="{16 * sc:.1f}" fill="#5aa878" opacity="0.26"/>'
            # Forked golden cobra tongue extending ahead of snout
            f'<path d="M{hx + 25 * sc:.1f} 0 L{tip_x - 5 * sc:.1f} 0 L{tip_x:.1f} {-4.2 * sc:.1f} '
            f'M{tip_x - 5 * sc:.1f} 0 L{tip_x:.1f} {4.2 * sc:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{3.4 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{hx + 25 * sc:.1f} 0 L{tip_x - 5 * sc:.1f} 0 L{tip_x:.1f} {-4.2 * sc:.1f} '
            f'M{tip_x - 5 * sc:.1f} 0 L{tip_x:.1f} {4.2 * sc:.1f}" '
            f'fill="none" stroke="#e0b44a" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
            # Flared jeweled emerald cobra hood
            f'<path d="M{hx + 1 * sc:.1f} {-4.8 * sc:.1f} Q{hx + 9 * sc:.1f} {-17.5 * sc:.1f} {hx + 22 * sc:.1f} {-9.5 * sc:.1f} '
            f'L{hx + 29 * sc:.1f} 0 L{hx + 22 * sc:.1f} {9.5 * sc:.1f} Q{hx + 9 * sc:.1f} {17.5 * sc:.1f} {hx + 1 * sc:.1f} {4.8 * sc:.1f} Z" '
            f'fill="url(#{gid_n})" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            # Golden spectacle hood markings
            f'<path d="M{hx + 7 * sc:.1f} {-7.5 * sc:.1f} Q{hx + 13 * sc:.1f} {-11.0 * sc:.1f} {hx + 17 * sc:.1f} {-5.2 * sc:.1f}" '
            f'fill="none" stroke="#f4e4bc" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round"/>'
            f'<path d="M{hx + 7 * sc:.1f} {7.5 * sc:.1f} Q{hx + 13 * sc:.1f} {11.0 * sc:.1f} {hx + 17 * sc:.1f} {5.2 * sc:.1f}" '
            f'fill="none" stroke="#f4e4bc" stroke-width="{1.6 * sc:.1f}" stroke-linecap="round"/>'
            # Twin glowing ruby cobra eyes
            f'<circle cx="{hx + 19.5 * sc:.1f}" cy="{-4.2 * sc:.1f}" r="{2.2 * sc:.1f}" fill="#d83c2c" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
            f'<circle cx="{hx + 19.5 * sc:.1f}" cy="{4.2 * sc:.1f}" r="{2.2 * sc:.1f}" fill="#d83c2c" stroke="{INK}" stroke-width="{0.9 * sc:.1f}"/>'
            f'<circle cx="{hx + 20.1 * sc:.1f}" cy="{-4.6 * sc:.1f}" r="{0.8 * sc:.1f}" fill="#f7edd8"/>'
            f'<circle cx="{hx + 20.1 * sc:.1f}" cy="{3.8 * sc:.1f}" r="{0.8 * sc:.1f}" fill="#f7edd8"/>'
        )
    elif head_t == "brahmastra":
        # Brahmastra: radiant multi-petal solar lotus crown + faceted golden diamond spearpoint
        gid_b = _uid("brhh")
        tip_x = hx + 40.0 * sc
        parts.append(
            f'<defs><radialGradient id="{gid_b}" cx="55%" cy="50%" r="55%">'
            f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.90"/>'
            f'<stop offset="55%" stop-color="#f0c45a" stop-opacity="0.46"/>'
            f'<stop offset="100%" stop-color="#d97834" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{hx + 18 * sc:.1f}" cy="0" r="{26 * sc:.1f}" fill="url(#{gid_b})"/>'
            # Flaring golden solar lotus crown petals around the collar
            f'<path d="M{hx + 2 * sc:.1f} {-4 * sc:.1f} Q{hx + 8 * sc:.1f} {-19 * sc:.1f} {hx + 20 * sc:.1f} {-13 * sc:.1f} '
            f'Q{hx + 14 * sc:.1f} {-6 * sc:.1f} {hx + 6 * sc:.1f} {-3 * sc:.1f} Z" '
            f'fill="#f0c45a" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 2 * sc:.1f} {4 * sc:.1f} Q{hx + 8 * sc:.1f} {19 * sc:.1f} {hx + 20 * sc:.1f} {13 * sc:.1f} '
            f'Q{hx + 14 * sc:.1f} {6 * sc:.1f} {hx + 6 * sc:.1f} {3 * sc:.1f} Z" '
            f'fill="#f0c45a" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
            # Secondary inner warm-saffron lotus petals
            f'<path d="M{hx + 6 * sc:.1f} {-4 * sc:.1f} Q{hx + 16 * sc:.1f} {-14 * sc:.1f} {hx + 27 * sc:.1f} {-7 * sc:.1f} '
            f'Q{hx + 19 * sc:.1f} {-3 * sc:.1f} {hx + 9 * sc:.1f} {-2 * sc:.1f} Z" '
            f'fill="#f5df9c" stroke="{INK}" stroke-width="{1.6 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 6 * sc:.1f} {4 * sc:.1f} Q{hx + 16 * sc:.1f} {14 * sc:.1f} {hx + 27 * sc:.1f} {7 * sc:.1f} '
            f'Q{hx + 19 * sc:.1f} {3 * sc:.1f} {hx + 9 * sc:.1f} {2 * sc:.1f} Z" '
            f'fill="#f5df9c" stroke="{INK}" stroke-width="{1.6 * sc:.1f}" stroke-linejoin="round"/>'
            # Radiant diamond spearpoint
            f'<path d="M{hx + 6 * sc:.1f} {-5 * sc:.1f} L{hx + 18 * sc:.1f} {-8 * sc:.1f} L{tip_x:.1f} 0 '
            f'L{hx + 18 * sc:.1f} {8 * sc:.1f} L{hx + 6 * sc:.1f} {5 * sc:.1f} Z" '
            f'fill="url(#{gid})" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="{hx + 9 * sc:.1f},0 {hx + 18 * sc:.1f},{-6.4 * sc:.1f} {tip_x - 2 * sc:.1f},0" fill="#f7edd8" opacity="0.88"/>'
            f'<circle cx="{hx + 14 * sc:.1f}" cy="0" r="{3.2 * sc:.1f}" fill="#f7edd8" stroke="#d97834" stroke-width="{1.1 * sc:.1f}"/>'
        )
    elif head_t == "vayavyastra":
        # Vayavyastra: swept aerodynamic wind-crescent blade tip + swirling gale-wisp rings
        gid_w = _uid("vayh")
        tip_x = hx + 36.0 * sc
        parts.append(
            f'<defs><linearGradient id="{gid_w}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="#688278"/><stop offset="55%" stop-color="#c4d4c8"/><stop offset="100%" stop-color="#f7edd8"/>'
            f'</linearGradient></defs>'
            # Swirling wind-wisp curves hugging the tip
            f'<path d="M{hx - 18 * sc:.1f} {-10 * sc:.1f} Q{hx + 2 * sc:.1f} {-18 * sc:.1f} {hx + 22 * sc:.1f} {-13 * sc:.1f}" '
            f'fill="none" stroke="#e4ebe0" stroke-width="{2.0 * sc:.1f}" stroke-linecap="round" opacity="0.82"/>'
            f'<path d="M{hx - 14 * sc:.1f} {11 * sc:.1f} Q{hx + 4 * sc:.1f} {18 * sc:.1f} {hx + 22 * sc:.1f} {13 * sc:.1f}" '
            f'fill="none" stroke="#c4d4c8" stroke-width="{1.8 * sc:.1f}" stroke-linecap="round" opacity="0.76"/>'
            # Swept double wind-crescent crescent-wing blade
            f'<path d="M{hx + 3 * sc:.1f} {-4.5 * sc:.1f} Q{hx + 14 * sc:.1f} {-20 * sc:.1f} {hx + 32 * sc:.1f} {-13.5 * sc:.1f} '
            f'Q{hx + 21 * sc:.1f} {-5 * sc:.1f} {tip_x:.1f} 0 Q{hx + 21 * sc:.1f} {5 * sc:.1f} {hx + 32 * sc:.1f} {13.5 * sc:.1f} '
            f'Q{hx + 14 * sc:.1f} {20 * sc:.1f} {hx + 3 * sc:.1f} {4.5 * sc:.1f} Z" '
            f'fill="url(#{gid_w})" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 12 * sc:.1f} {-9.5 * sc:.1f} Q{hx + 21 * sc:.1f} {-6 * sc:.1f} {tip_x - 3 * sc:.1f} 0 '
            f'Q{hx + 21 * sc:.1f} {6 * sc:.1f} {hx + 12 * sc:.1f} {9.5 * sc:.1f}" '
            f'fill="none" stroke="#f7edd8" stroke-width="{1.7 * sc:.1f}" opacity="0.90"/>'
        )
    elif head_t == "crescent":
        # Ardhachandra razor-curved crescent golden arrowhead
        parts.append(
            f'<path d="M{hx + 3 * sc:.1f} {-4.5 * sc:.1f} '
            f'Q{hx + 16 * sc:.1f} {-18.5 * sc:.1f} {hx + 29 * sc:.1f} {-14.0 * sc:.1f} '
            f'Q{hx + 18 * sc:.1f} 0 {hx + 29 * sc:.1f} {14.0 * sc:.1f} '
            f'Q{hx + 16 * sc:.1f} {18.5 * sc:.1f} {hx + 3 * sc:.1f} {4.5 * sc:.1f} Z" '
            f'fill="url(#{gid})" stroke="{INK}" stroke-width="{2.3 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 18 * sc:.1f} {-11 * sc:.1f} Q{hx + 12 * sc:.1f} 0 {hx + 18 * sc:.1f} {11 * sc:.1f}" '
            f'fill="none" stroke="#f7edd8" stroke-width="{1.8 * sc:.1f}" opacity="0.88"/>'
        )
    elif head_t == "pushpa_bana":
        # Blooming 5-petal rose-lotus warhead for Kama's Pushpa Bana
        parts.append(
            f'<path d="M{hx + 2 * sc:.1f} {-5 * sc:.1f} Q{hx + 16 * sc:.1f} {-16 * sc:.1f} {hx + 28 * sc:.1f} 0 '
            f'Q{hx + 16 * sc:.1f} {16 * sc:.1f} {hx + 2 * sc:.1f} {5 * sc:.1f} Z" '
            f'fill="#e86a76" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{hx + 6 * sc:.1f} {-3 * sc:.1f} Q{hx + 16 * sc:.1f} {-8 * sc:.1f} {hx + 24 * sc:.1f} 0 '
            f'Q{hx + 16 * sc:.1f} {8 * sc:.1f} {hx + 6 * sc:.1f} {3 * sc:.1f} Z" '
            f'fill="#f5c6c4" stroke="none"/>'
        )
    else:
        # Faceted beveled temple-gold broadhead (Bhalla) with bright upper plane & burnished lower plane
        tip_x = hx + 29.0 * sc
        parts.append(
            f'<path d="M{hx + 2 * sc:.1f} {-3.5 * sc:.1f} L{hx + 8 * sc:.1f} {-11.5 * sc:.1f} '
            f'L{tip_x:.1f} 0 L{hx + 8 * sc:.1f} {11.5 * sc:.1f} L{hx + 2 * sc:.1f} {3.5 * sc:.1f} Z" '
            f'fill="url(#{gid})" stroke="{INK}" stroke-width="{2.3 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="{hx + 3 * sc:.1f},0 {hx + 8 * sc:.1f},{-10.5 * sc:.1f} {tip_x:.1f},0" fill="#f7edd8" opacity="0.72"/>'
            f'<polygon points="{hx + 3 * sc:.1f},0 {hx + 8 * sc:.1f},{10.5 * sc:.1f} {tip_x:.1f},0" fill="{GOLD_D}" opacity="0.48"/>'
            f'<line x1="{hx + 3 * sc:.1f}" y1="0" x2="{tip_x - 2 * sc:.1f}" y2="0" stroke="{INK}" stroke-width="{1.4 * sc:.1f}" opacity="0.65"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def render_celestial_bow(bow_name="kodanda", cx=0.0, cy=0.0, angle_deg=0.0, scale=1.0,
                         draw_amt=0.35, facing=1, string_locked=True, vib_u=0.0):
    """Render any of the unique mythological Celestial Bows standalone at `(cx, cy)`.
    Supported names: 'gandiva', 'vijaya', 'kodanda', 'sharnga', 'pinaka', 'gangeya_bow'/'bhishma_bow',
    'acharya_bow'/'drona_bow', 'raudra_bow'/'abhimanyu_bow', 'shweta_bow', 'uttara_bow', 'pushpa_dhanush'."""
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(scale, 1.0))
    ang = _safe_float(angle_deg, 0.0)
    da = _clamp01(draw_amt)
    vu = _clamp01(vib_u)
    fd = 1 if facing >= 0 else -1
    rad = math.radians(ang)
    ax, ay = fd * math.cos(rad), fd * math.sin(rad)
    draw_hand = (cx - ax * (42.0 + 78.0 * da) * sc, cy - ay * (42.0 + 78.0 * da) * sc)
    svg_s, _ = _render_dhanush_bow(
        bow_hand=(cx, cy), draw_hand=draw_hand, facing=fd, draw_amt=da,
        string_locked=string_locked, aim_vec=(ax, ay), vib_u=vu, scale=sc, bow_name=bow_name,
    )
    return svg_s


def render_celestial_arrow(arrow_kind="broadhead", x=0.0, y=0.0, angle_deg=0.0, length=180.0,
                           scale=1.0, glowing=True):
    """Render any museum-grade Celestial or Elemental Astra Arrow standalone from `(x, y)`."""
    ak = str(arrow_kind or "broadhead").strip().lower()
    if ak == "pashupata":
        return _astra_arrow_svg(ak, (_safe_float(x), _safe_float(y)), _safe_float(angle_deg), sc=_safe_float(scale, 1.0))
    return _museum_arrow_svg(x, y, angle_deg, length=length, sc=scale, glowing=glowing, arrow_kind=ak)


def _point_on_arrowhead_svg(tip_pt, tail_pt, kind="arrow", sc=1.0, t=0.0, draw_amt=1.0,
                            glow_color="#f2d17c", head_scale=1.0, show_rings=True):
    """Iconic museum-grade front-view point-on glowing arrowhead aimed directly at the viewer!

    Renders:
      1. Multi-layered barbed feather fletching tucked behind the cheek-anchored draw hand (`tail_pt`).
      2. Foreshortened tapered golden shaft with filigree collar rings connecting `tail_pt` -> `tip_pt`.
      3. Concentric rotating aura / Vedic mantra rings around the point-on tip.
      4. Multi-faceted jewel-inlaid point-on warhead (`arrow`, `brahmastra`, `agneyastra`, or `pashupata`).
    """
    tx, ty = _safe_float(tip_pt[0]), _safe_float(tip_pt[1])
    nx, ny = _safe_float(tail_pt[0]), _safe_float(tail_pt[1])
    sc = max(0.05, _safe_float(sc, 1.0))
    hs = sc * max(0.1, _safe_float(head_scale, 1.0))
    draw_amt = _clamp01(draw_amt)
    t = _safe_float(t, 0.0)
    gid = _uid("poh")

    if kind == "pashupata":
        pal, c_core, c_mid, c_rim, c_blade = "plasma", "#f7edd8", "#89b0ae", "#62828c", "#6ca87e"
    elif kind == "agneyastra":
        pal, c_core, c_mid, c_rim, c_blade = "fire", "#f7edd8", "#e29232", "#d83c2c", "#f0c45a"
    elif kind == "varunastra":
        pal, c_core, c_mid, c_rim, c_blade = "plasma", "#f2ebd8", "#78a898", "#3b4d70", "#4c8274"
    elif kind == "indrastra":
        pal, c_core, c_mid, c_rim, c_blade = "gold", "#f7edd8", "#f5d882", "#d98c2b", "#eab644"
    elif kind == "nagastra":
        pal, c_core, c_mid, c_rim, c_blade = "gold", "#f4e4bc", "#5aa878", "#2b6b46", "#3e8e62"
    elif kind == "vayavyastra":
        pal, c_core, c_mid, c_rim, c_blade = "plasma", "#f7edd8", "#c4d4c8", "#688278", "#8ea89c"
    elif kind == "brahmastra":
        pal, c_core, c_mid, c_rim, c_blade = "gold", "#f7edd8", "#f0c45a", "#d97834", "#f2d17c"
    else:
        pal, c_core, c_mid, c_rim, c_blade = "gold", "#f6ead0", glow_color, "#dc8c34", GOLD

    parts = ['<g class="fx-point-on-arrow" pointer-events="none">']

    # 1. Multi-layered feathered fletching peeking around the nock at the draw hand
    for dy_f, col_f, col_in in ((-14.0, "#c8322c", "#f5e6ce"), (0.0, "#f5e6ce", "#e5b646"), (14.0, "#c8322c", "#f2d17c")):
        parts.append(
            f'<path d="M{nx:.1f} {ny:.1f} Q{nx + (nx - tx) * 0.18:.1f} {ny + dy_f * sc:.1f} '
            f'{nx + (nx - tx) * 0.34:.1f} {ny + dy_f * 1.22 * sc:.1f} '
            f'Q{nx + (nx - tx) * 0.12:.1f} {ny + dy_f * 0.38 * sc:.1f} {nx:.1f} {ny:.1f} Z" '
            f'fill="{col_f}" stroke="{INK}" stroke-width="{1.7 * sc:.1f}" opacity="0.94"/>'
            f'<path d="M{nx:.1f} {ny:.1f} Q{nx + (nx - tx) * 0.12:.1f} {ny + dy_f * 0.65 * sc:.1f} '
            f'{nx + (nx - tx) * 0.22:.1f} {ny + dy_f * 0.78 * sc:.1f} Z" '
            f'fill="{col_in}" opacity="0.72" stroke="none"/>'
        )

    # 2. Foreshortened tapered shaft receding from point-on tip back to cheek-anchored nock
    dx, dy = tx - nx, ty - ny
    dist = math.hypot(dx, dy) or 1.0
    px, py = -dy / dist, dx / dist
    w_tail = 3.4 * sc
    w_tip = 7.8 * hs
    shaft_d = (
        f"M{nx + px * w_tail:.1f} {ny + py * w_tail:.1f} "
        f"L{tx + px * w_tip:.1f} {ty + py * w_tip:.1f} "
        f"L{tx - px * w_tip:.1f} {ty - py * w_tip:.1f} "
        f"L{nx - px * w_tail:.1f} {ny - py * w_tail:.1f} Z"
    )
    shaft_fill = "#aec8c2" if kind == "pashupata" else ("#f0c45a" if kind in ("brahmastra", "agneyastra") else "#d69c48")
    parts.append(
        f'<path d="{shaft_d}" fill="{shaft_fill}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'<line x1="{nx:.1f}" y1="{ny:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" '
        f'stroke="{c_core}" stroke-width="{2.3 * sc:.1f}" stroke-linecap="round" opacity="0.90"/>'
    )
    # Chased gold collar ring midway along foreshortened shaft
    mx_s, my_s = _lerp(nx, tx, 0.55), _lerp(ny, ty, 0.55)
    parts.append(
        f'<circle cx="{mx_s:.1f}" cy="{my_s:.1f}" r="{4.8 * sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
    )

    # 3. Concentric glowing aura / Vedic mantra rings centered on the point-on arrowhead
    if show_rings and (draw_amt > 0.25 or kind != "arrow"):
        ring_int = _clamp01(0.45 + 0.55 * draw_amt)
        if kind in ("brahmastra", "agneyastra", "pashupata"):
            parts.append(
                _mantra_rings_svg(tx, ty, t * 1.9, radius=64.0 * head_scale, sc=sc, intensity=0.92 * ring_int, palette=pal)
            )
        else:
            r_out = 36.0 * hs
            parts.append(
                f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="{c_core}" stop-opacity="0.84"/>'
                f'<stop offset="55%" stop-color="{c_mid}" stop-opacity="0.40"/>'
                f'<stop offset="100%" stop-color="{c_rim}" stop-opacity="0"/>'
                f'</radialGradient></defs>'
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_out * 1.55:.1f}" fill="url(#{gid})" opacity="{ring_int:.2f}"/>'
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_out:.1f}" fill="none" stroke="{c_mid}" '
                f'stroke-width="{2.6 * sc:.1f}" opacity="{0.78 * ring_int:.2f}"/>'
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_out * 0.66:.1f}" fill="none" stroke="{c_core}" '
                f'stroke-width="{1.7 * sc:.1f}" stroke-dasharray="{4 * sc:.1f} {5 * sc:.1f}" opacity="{0.90 * ring_int:.2f}"/>'
            )

    # 4. Point-on multi-faceted jewel-inlaid warhead aimed directly at the camera
    parts.append(f'<g transform="translate({tx:.1f} {ty:.1f})">')
    if kind == "brahmastra":
        r_pet = 28.0 * hs
        for i in range(8):
            ang = i * 45.0 + t * 28.0
            parts.append(
                f'<g transform="rotate({ang:.1f})">'
                f'<path d="M0 {-r_pet * 0.24:.1f} Q{r_pet * 0.36:.1f} {-r_pet * 0.68:.1f} 0 {-r_pet:.1f} '
                f'Q{-r_pet * 0.36:.1f} {-r_pet * 0.68:.1f} 0 {-r_pet * 0.24:.1f} Z" '
                f'fill="{c_mid if i % 2 == 0 else c_blade}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}" stroke-linejoin="round"/>'
                f'<line x1="0" y1="{-r_pet * 0.32:.1f}" x2="0" y2="{-r_pet * 0.86:.1f}" stroke="#f7edd8" stroke-width="{1.2 * sc:.1f}" opacity="0.82"/>'
                f'</g>'
            )
        r_c = 14.5 * hs
        parts.append(
            f'<polygon points="0,{-r_c:.1f} {r_c:.1f},0 0,{r_c:.1f} {-r_c:.1f},0" '
            f'fill="{c_core}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{6.4 * hs:.1f}" fill="#f7edd8" stroke="{GOLD}" stroke-width="{1.5 * sc:.1f}"/>'
        )
    elif kind == "agneyastra":
        r_fl = 30.0 * hs
        for i in range(6):
            ang = i * 60.0 + t * 42.0
            parts.append(
                f'<g transform="rotate({ang:.1f})">'
                f'<path d="M0 {-r_fl * 0.22:.1f} Q{r_fl * 0.44:.1f} {-r_fl * 0.60:.1f} {r_fl * 0.08:.1f} {-r_fl:.1f} '
                f'Q{-r_fl * 0.36:.1f} {-r_fl * 0.64:.1f} 0 {-r_fl * 0.22:.1f} Z" '
                f'fill="{c_rim if i % 2 == 0 else c_mid}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}" stroke-linejoin="round"/>'
                f'</g>'
            )
        r_c = 13.5 * hs
        parts.append(
            f'<polygon points="0,{-r_c * 1.15:.1f} {r_c * 0.85:.1f},0 0,{r_c * 1.15:.1f} {-r_c * 0.85:.1f},0" '
            f'fill="{c_core}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{6.0 * hs:.1f}" fill="#f7edd8"/>'
        )
    elif kind == "pashupata":
        r_t = 27.0 * hs
        # Coiled golden-banded emerald Naga collar ring
        parts.append(
            f'<circle cx="0" cy="0" r="{r_t * 0.74:.1f}" fill="none" stroke="{INK}" stroke-width="{8.0 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{r_t * 0.74:.1f}" fill="none" stroke="#2f8556" stroke-width="{5.2 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{r_t * 0.74:.1f}" fill="none" stroke="{GOLD}" stroke-width="{2.8 * sc:.1f}" stroke-dasharray="{4.5 * sc:.1f} {6.5 * sc:.1f}"/>'
        )
        # Beveled curved Trishula side prongs with temple-gold collars
        parts.append(
            f'<path d="M{-r_t * 0.46:.1f} {r_t * 0.36:.1f} Q{-r_t * 1.18:.1f} {0:.1f} {-r_t * 0.82:.1f} {-r_t * 1.02:.1f} '
            f'Q{-r_t * 0.56:.1f} {-r_t * 0.35:.1f} {-r_t * 0.24:.1f} {r_t * 0.16:.1f} Z" '
            f'fill="#b4ccc6" stroke="{INK}" stroke-width="{2.3 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{r_t * 0.46:.1f} {r_t * 0.36:.1f} Q{r_t * 1.18:.1f} {0:.1f} {r_t * 0.82:.1f} {-r_t * 1.02:.1f} '
            f'Q{r_t * 0.56:.1f} {-r_t * 0.35:.1f} {r_t * 0.24:.1f} {r_t * 0.16:.1f} Z" '
            f'fill="#b4ccc6" stroke="{INK}" stroke-width="{2.3 * sc:.1f}" stroke-linejoin="round"/>'
            # Central faceted diamond trishula point aimed straight at viewer
            f'<polygon points="0,{-r_t * 1.18:.1f} {r_t * 0.48:.1f},0 0,{r_t * 0.82:.1f} {-r_t * 0.48:.1f},0" '
            f'fill="#f2e9d6" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-r_t * 1.14:.1f} {r_t * 0.44:.1f},0 0,0" fill="#f7edd8" opacity="0.88"/>'
            f'<polygon points="0,{r_t * 0.78:.1f} {-r_t * 0.44:.1f},0 0,0" fill="#62828c" opacity="0.48"/>'
            f'<circle cx="0" cy="0" r="{6.6 * hs:.1f}" fill="#f7edd8" stroke="{GOLD}" stroke-width="{1.6 * sc:.1f}"/>'
        )
    elif kind == "varunastra":
        r_v = 26.0 * hs
        parts.append(
            f'<path d="M{-r_v * 0.45:.1f} {r_v * 0.25:.1f} Q{-r_v * 1.15:.1f} {-r_v * 0.15:.1f} {-r_v * 0.72:.1f} {-r_v * 0.96:.1f} '
            f'Q{-r_v * 0.42:.1f} {-r_v * 0.40:.1f} {-r_v * 0.20:.1f} {r_v * 0.12:.1f} Z" '
            f'fill="#4c8274" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{r_v * 0.45:.1f} {r_v * 0.25:.1f} Q{r_v * 1.15:.1f} {-r_v * 0.15:.1f} {r_v * 0.72:.1f} {-r_v * 0.96:.1f} '
            f'Q{r_v * 0.42:.1f} {-r_v * 0.40:.1f} {r_v * 0.20:.1f} {r_v * 0.12:.1f} Z" '
            f'fill="#4c8274" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-r_v * 1.12:.1f} {r_v * 0.50:.1f},0 0,{r_v * 0.85:.1f} {-r_v * 0.50:.1f},0" '
            f'fill="#3b4d70" stroke="{INK}" stroke-width="{2.4 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-r_v * 1.06:.1f} {r_v * 0.44:.1f},0 0,0" fill="#d4dfd6" opacity="0.84"/>'
            f'<circle cx="0" cy="0" r="{5.8 * hs:.1f}" fill="#f2ebd8" stroke="#78a898" stroke-width="{1.5 * sc:.1f}"/>'
        )
    elif kind == "indrastra":
        r_i = 27.0 * hs
        for ang_f in (-35.0, 35.0, 145.0, -145.0):
            parts.append(
                f'<g transform="rotate({ang_f:.1f})">'
                f'<path d="M0 {-r_i * 0.20:.1f} L{r_i * 0.22:.1f} {-r_i * 0.58:.1f} L{-r_i * 0.08:.1f} {-r_i * 0.64:.1f} '
                f'L{r_i * 0.10:.1f} {-r_i * 1.06:.1f} L{-r_i * 0.24:.1f} {-r_i * 0.52:.1f} L0 {-r_i * 0.20:.1f} Z" '
                f'fill="#eab644" stroke="{INK}" stroke-width="{1.9 * sc:.1f}" stroke-linejoin="round"/>'
                f'</g>'
            )
        parts.append(
            f'<polygon points="0,{-r_i * 0.86:.1f} {r_i * 0.62:.1f},0 0,{r_i * 0.86:.1f} {-r_i * 0.62:.1f},0" '
            f'fill="#f5d882" stroke="{INK}" stroke-width="{2.5 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{6.2 * hs:.1f}" fill="#f7edd8" stroke="#d98c2b" stroke-width="{1.5 * sc:.1f}"/>'
        )
    elif kind == "nagastra":
        r_n = 25.0 * hs
        parts.append(
            f'<path d="M0 {-r_n * 1.05:.1f} Q{r_n * 1.12:.1f} {-r_n * 0.52:.1f} {r_n * 0.78:.1f} {r_n * 0.58:.1f} '
            f'Q0 {r_n * 0.96:.1f} {-r_n * 0.78:.1f} {r_n * 0.58:.1f} Q{-r_n * 1.12:.1f} {-r_n * 0.52:.1f} 0 {-r_n * 1.05:.1f} Z" '
            f'fill="#3e8e62" stroke="{INK}" stroke-width="{2.4 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="{-r_n * 0.34:.1f}" cy="{-r_n * 0.14:.1f}" r="{3.2 * hs:.1f}" fill="#d83c2c" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
            f'<circle cx="{r_n * 0.34:.1f}" cy="{-r_n * 0.14:.1f}" r="{3.2 * hs:.1f}" fill="#d83c2c" stroke="{INK}" stroke-width="{1.0 * sc:.1f}"/>'
            f'<circle cx="0" cy="{r_n * 0.18:.1f}" r="{5.2 * hs:.1f}" fill="#e0b44a" stroke="{INK}" stroke-width="{1.4 * sc:.1f}"/>'
            f'<circle cx="0" cy="{r_n * 0.18:.1f}" r="{2.4 * hs:.1f}" fill="#f7edd8"/>'
        )
    elif kind == "vayavyastra":
        r_w = 26.0 * hs
        parts.append(
            f'<path d="M{-r_w * 0.95:.1f} {-r_w * 0.45:.1f} Q0 {-r_w * 1.15:.1f} {r_w * 0.95:.1f} {-r_w * 0.45:.1f} '
            f'Q0 {-r_w * 0.45:.1f} {-r_w * 0.95:.1f} {-r_w * 0.45:.1f} Z" '
            f'fill="#c4d4c8" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{-r_w * 0.95:.1f} {r_w * 0.45:.1f} Q0 {r_w * 1.15:.1f} {r_w * 0.95:.1f} {r_w * 0.45:.1f} '
            f'Q0 {r_w * 0.45:.1f} {-r_w * 0.95:.1f} {r_w * 0.45:.1f} Z" '
            f'fill="#8ea89c" stroke="{INK}" stroke-width="{2.1 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-r_w * 0.68:.1f} {r_w * 0.56:.1f},0 0,{r_w * 0.68:.1f} {-r_w * 0.56:.1f},0" '
            f'fill="#e4ebe0" stroke="{INK}" stroke-width="{2.2 * sc:.1f}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="{5.0 * hs:.1f}" fill="#f7edd8" stroke="#688278" stroke-width="{1.3 * sc:.1f}"/>'
        )
    else:
        r_a = 18.5 * hs
        parts.append(
            f'<polygon points="0,{-r_a * 1.22:.1f} {r_a * 0.96:.1f},0 0,{r_a * 1.22:.1f} {-r_a * 0.96:.1f},0" '
            f'fill="{c_blade}" stroke="{INK}" stroke-width="{2.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="0,{-r_a * 1.22:.1f} {r_a * 0.96:.1f},0 0,0" fill="{c_core}" opacity="0.86"/>'
            f'<polygon points="0,{r_a * 1.22:.1f} {-r_a * 0.96:.1f},0 0,0" fill="{GOLD_D}" opacity="0.55"/>'
            f'<line x1="0" y1="{-r_a * 1.14:.1f}" x2="0" y2="{r_a * 1.14:.1f}" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
            f'<line x1="{-r_a * 0.90:.1f}" y1="0" x2="{r_a * 0.90:.1f}" y2="0" stroke="{INK}" stroke-width="{1.6 * sc:.1f}"/>'
            f'<circle cx="0" cy="0" r="{5.2 * hs:.1f}" fill="#f7edd8" stroke="{GOLD}" stroke-width="{1.3 * sc:.1f}"/>'
        )

    if draw_amt > 0.35:
        for i in range(4):
            a = i * math.pi * 0.5 + t * 2.4 + 0.4
            parts.append(_star_mote(math.cos(a) * 28.0 * hs, math.sin(a) * 28.0 * hs, 4.8 * sc, c_core, 0.92))
    parts.append("</g></g>")
    return "".join(parts)


def _front_fan_volley_arrows_svg(origin_pt, flying_arrows, facing=1, sc=1.0, glow_color="#f2d17c",
                                 t=0.0, view="front", arrow_kind="broadhead"):
    """Front-view / 3/4-view multi-arrow perspective fan volley bursting outward toward the viewer!"""
    if not flying_arrows:
        return ""
    ox, oy = float(origin_pt[0]), float(origin_pt[1])
    fd = 1.0 if facing >= 0 else -1.0
    is_front = (_norm_view(view) == "front")
    parts = ['<g class="fx-front-fan-volley" pointer-events="none">']

    # Fan lanes: spread cleanly outward left/center/right in front view, or forward-diagonal fan in 3/4 view
    fan_vectors_front = [
        (-0.88, -0.26),
        ( 0.02, -0.06),
        ( 0.88, -0.22),
        (-0.48,  0.34),
        ( 0.52,  0.32),
    ]
    fan_vectors_tq = [
        (fd * 0.95, -0.24),
        (fd * 0.98, -0.02),
        (fd * 0.92,  0.22),
    ]

    for fa in flying_arrows:
        fu = _clamp01(fa["flight_u"])
        if fu >= 0.99:
            continue
        idx = int(fa.get("id", 0))
        if is_front:
            # In front view, each volley shot fires a crisp balanced perspective fan outward toward viewer!
            sub_lanes = [idx % 3, (idx + 2) % 5] if len(flying_arrows) >= 2 else [0, 1, 2]
            for lane in sub_lanes:
                vx, vy = fan_vectors_front[lane % len(fan_vectors_front)]
                dist = (36.0 + 360.0 * (fu ** 0.85)) * sc
                tip = (ox + vx * dist, oy + vy * dist)
                tail = (ox + vx * max(0.0, dist - 78.0 * sc * (1.0 + 0.6 * fu)),
                        oy + vy * max(0.0, dist - 78.0 * sc * (1.0 + 0.6 * fu)))
                fade = max(0.0, 1.0 - max(0.0, fu - 0.78) / 0.22)
                persp_scale = 0.88 + 1.35 * fu
                # Perspective luminous streak cone from bow grip -> arrow tip
                tpts = [
                    (ox + vx * max(0.0, dist - 210.0 * sc), oy + vy * max(0.0, dist - 210.0 * sc)),
                    tail,
                    tip,
                ]
                ak = str(arrow_kind or "broadhead").strip().lower()
                sp_fa = CELESTIAL_ARROWS.get(ak, CELESTIAL_ARROWS["broadhead"])
                eff_g = sp_fa.get("glow", glow_color) if ak != "broadhead" else (glow_color or sp_fa["glow"])
                poh_kind = ak if ak in ("agneyastra", "varunastra", "indrastra", "nagastra", "brahmastra", "vayavyastra", "pashupata") else "arrow"
                parts.append(
                    shots.motion_smear(
                        cm._tapered_crescent_path(tpts, max_half_w=(9.0 + 9.0 * fu) * sc),
                        color=eff_g,
                        alpha=0.72 * fade,
                        width=14.0 * sc,
                        edge_color="#f7edd8",
                        speed_streaks=True,
                    )
                )
                parts.append(
                    _spiral_slipstream_wisps_svg(
                        tpts[0], tip, phase=fu + lane * 0.25, sc=sc * 0.85,
                        glow_color=eff_g, accent_color="#f7edd8", alpha=0.76 * fade, turns=1.6,
                    )
                )
                parts.append(
                    _fletching_motion_blur_svg(
                        tail, (vx, vy), sc=sc * 0.82,
                        f1=sp_fa["fletch1"], f2=sp_fa["fletch2"], alpha=0.72 * fade,
                    )
                )
                parts.append(
                    f'<g opacity="{fade:.3f}">'
                    + _point_on_arrowhead_svg(
                        tip, tail, kind=poh_kind, sc=sc, t=t + lane * 0.3,
                        draw_amt=0.75, glow_color=eff_g, head_scale=persp_scale, show_rings=(fu < 0.55),
                    )
                    + "</g>"
                )
        else:
            vx, vy = fan_vectors_tq[idx % len(fan_vectors_tq)]
            vl = math.hypot(vx, vy) or 1.0
            av = (vx / vl, vy / vl)
            parts.append(
                _streaking_arrow_svg(
                    origin_pt=origin_pt, aim_vec=av, flight_u=fu,
                    sc=1.06 * sc, glow_color=glow_color, travel_max=560.0, arrow_len=156.0,
                    arrow_kind=arrow_kind,
                )
            )

        if fu < 0.26:
            parts.append(
                cm._spark_burst(
                    ox, oy, fu / 0.26, scale=0.88 * sc,
                    color="#f5e6c4", accent="#e5a036", seed=int(fu * 100) + idx * 13 + 7,
                )
            )
    parts.append("</g>")
    return "".join(parts)


def _front_astra_launch_svg(origin_pt, kind, flight_u, sc=1.0, t=0.0, w=1280, h=720,
                            facing=1, view="front", elev_bias=0.0):
    """Blazing perspective Astra launch straight toward the viewer (front view) or diagonally out (3/4 view)."""
    fu = _clamp01(flight_u)
    ox, oy = float(origin_pt[0]), float(origin_pt[1])
    fd = 1.0 if facing >= 0 else -1.0
    is_front = (_norm_view(view) == "front")
    fade = max(0.0, 1.0 - max(0.0, fu - 0.76) / 0.24)
    if fade <= 0.02:
        return ""

    if kind == "pashupata":
        pal, c_core, c_mid, c_edge = "plasma", "#f7edd8", "#89b0ae", "#62828c"
    elif kind == "agneyastra":
        pal, c_core, c_mid, c_edge = "fire", "#f7edd8", "#e29232", "#d83c2c"
    else:
        pal, c_core, c_mid, c_edge = "gold", "#f7edd8", "#f1cf70", "#d67432"

    parts = [f'<g class="fx-front-astra-launch" opacity="{fade:.3f}" pointer-events="none">']

    if is_front:
        # Expanding perspective beam cone & concentric shockwave rings rushing straight at the camera!
        gid = _uid("flb")
        cone_r = (52.0 + 290.0 * (fu ** 0.78)) * sc
        tip_x = ox - fd * 18.0 * fu * sc
        tip_y = oy - float(elev_bias) * 180.0 * fu * sc
        parts.append(
            f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{c_core}" stop-opacity="0.92"/>'
            f'<stop offset="45%" stop-color="{c_mid}" stop-opacity="0.58"/>'
            f'<stop offset="100%" stop-color="{c_edge}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{cone_r:.1f}" fill="url(#{gid})"/>'
        )
        # Expanding sonic/mantra shockwave rings
        for k_r in (0.48, 0.78, 1.05):
            rr = cone_r * k_r
            parts.append(
                f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{rr:.1f}" fill="none" '
                f'stroke="{c_core if k_r < 0.6 else c_mid}" stroke-width="{(4.2 - k_r * 2.0) * sc:.1f}" '
                f'opacity="{max(0.15, 0.88 - k_r * 0.45):.2f}"/>'
            )
        if kind == "pashupata":
            l_seed = int(t * 28) + 41
            for i in range(4):
                ang = i * math.pi * 0.5 + 0.35 + t * 1.5
                p_edge = (tip_x + math.cos(ang) * cone_r * 0.92, tip_y + math.sin(ang) * cone_r * 0.92)
                parts.append(_plasma_lightning_svg((tip_x, tip_y), p_edge, seed=l_seed + i * 19, sc=sc, branches=2, intensity=0.92))
        # Point-on Astra arrowhead expanding dramatically toward the viewer
        persp_s = 1.15 + 1.85 * (fu ** 0.85)
        tail_pt = (ox + fd * 14.0 * sc, oy + 6.0 * sc)
        parts.append(
            _point_on_arrowhead_svg(
                (tip_x, tip_y), tail_pt, kind=kind, sc=sc, t=t * 2.2,
                draw_amt=1.0, head_scale=persp_s, show_rings=True,
            )
        )
    else:
        # Three-quarter diagonal launch beam + scaling Astra arrow
        ax = fd * 0.94
        ay = -0.14 - float(elev_bias) * 0.36
        al = math.hypot(ax, ay) or 1.0
        ax, ay = ax / al, ay / al
        travel = (32.0 + 620.0 * fu) * sc
        p_tail = (ox + ax * travel, oy + ay * travel)
        p_head = (p_tail[0] + ax * 185.0 * sc, p_tail[1] + ay * 185.0 * sc)
        beam_start = (ox + ax * max(0.0, travel - 420.0 * sc), oy + ay * max(0.0, travel - 420.0 * sc))
        parts.append(
            _solar_beam_trail_svg(
                beam_start[0], beam_start[1], p_head[0], p_head[1],
                sc=1.14 * sc, alpha=0.94 * fade,
                palette="plasma" if kind == "pashupata" else "solar",
            )
        )
        if kind == "pashupata":
            parts.append(
                _plasma_lightning_svg(beam_start, p_head, seed=int(t * 28) + 89, sc=1.05 * sc, branches=3, intensity=0.94)
            )
        parts.append(
            _spiral_slipstream_wisps_svg(
                beam_start, p_head, phase=fu, sc=1.18 * sc,
                glow_color=c_mid, accent_color=c_core, alpha=0.88 * fade, turns=2.6,
            )
        )
        parts.append(
            _fletching_motion_blur_svg(
                p_tail, (ax, ay), sc=1.12 * sc,
                f1=c_edge, f2=c_core, alpha=0.82 * fade,
            )
        )
        aim_deg = math.degrees(math.atan2(ay, ax))
        parts.append(
            _astra_arrow_svg(
                "pashupata" if kind == "pashupata" else "brahmastra",
                p_tail, aim_deg, sc=(1.04 + 0.25 * fu) * sc, t=t,
            )
        )

    parts.append("</g>")
    return "".join(parts)


def _astra_arrow_svg(kind, tail_pt, angle_deg, sc=1.0, t=0.0, glow_scale=1.0):
    """Render `myth_beings.brahmastra` or `myth_beings.pashupata` anchored precisely by its nock at `tail_pt`."""
    ln = 420.0
    s = 0.44 * float(sc) * float(glow_scale)
    uid = _uid("bs" if kind != "pashupata" else "pp")
    if kind == "pashupata":
        raw = mb.pashupata(0, 0, 0, LN=ln, t=t, uid=uid)
    else:
        raw = mb.brahmastra(0, 0, 0, LN=ln, t=t, uid=uid)
    shift_x = ln * 0.5
    return (
        f'<g transform="translate({tail_pt[0]:.1f} {tail_pt[1]:.1f}) rotate({angle_deg:.2f}) '
        f'scale({s:.4f}) translate({shift_x:.1f} 0)">{raw}</g>'
    )


def _solar_beam_trail_svg(x0, y0, x1, y1, sc=1.0, alpha=1.0, palette="solar"):
    """Blazing multi-layered energy beam corridor (solar gold or cosmic plasma) behind a launched Astra."""
    if alpha <= 0.03:
        return ""
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 12.0:
        return ""
    ang = math.degrees(math.atan2(dy, dx))
    gid = _uid("bm")
    if palette == "plasma":
        c0, c1, c2 = "#f7edd8", "#89b0ae", "#648690"
    elif palette == "fire":
        c0, c1, c2 = "#f7edd8", "#e29232", "#d83c2c"
    else:
        c0, c1, c2 = "#f7edd8", "#f1cf70", "#d67432"

    w_outer = 44.0 * sc
    w_mid = 24.0 * sc
    w_core = 10.0 * sc
    return (
        f'<g transform="translate({x0:.1f} {y0:.1f}) rotate({ang:.2f})" opacity="{_clamp01(alpha):.3f}" pointer-events="none">'
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{c2}" stop-opacity="0"/>'
        f'<stop offset="28%" stop-color="{c1}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{c0}" stop-opacity="0.96"/>'
        f'</linearGradient></defs>'
        f'<path d="M0 0 L{dist:.1f} {-w_outer:.1f} L{dist + 28 * sc:.1f} 0 L{dist:.1f} {w_outer:.1f} Z" fill="url(#{gid})" opacity="0.52"/>'
        f'<path d="M0 0 L{dist:.1f} {-w_mid:.1f} L{dist + 20 * sc:.1f} 0 L{dist:.1f} {w_mid:.1f} Z" fill="url(#{gid})" opacity="0.82"/>'
        f'<path d="M{dist * 0.12:.1f} 0 L{dist:.1f} {-w_core:.1f} L{dist + 12 * sc:.1f} 0 L{dist:.1f} {w_core:.1f} Z" fill="#f7edd8" opacity="0.95"/>'
        f'</g>'
    )


def _fletching_motion_blur_svg(tail_pt, aim_vec, sc=1.0, f1="#c8322c", f2="#f5e6ce", alpha=1.0):
    """Feathered fletching motion-blur afterimages & speed whiskers trailing behind a streaking arrow."""
    alpha = _clamp01(alpha)
    if alpha <= 0.04:
        return ""
    tx, ty = _safe_float(tail_pt[0]), _safe_float(tail_pt[1])
    ax, ay = _safe_float(aim_vec[0], 1.0), _safe_float(aim_vec[1], 0.0)
    ang = math.degrees(math.atan2(ay, ax))
    sc = max(0.05, _safe_float(sc, 1.0))
    parts = [f'<g transform="translate({tx:.1f} {ty:.1f}) rotate({ang:.2f})" opacity="{alpha:.3f}" pointer-events="none">']
    for k, (shift, stretch, op) in enumerate(((-14.0, 1.35, 0.46), (-32.0, 1.75, 0.30), (-54.0, 2.15, 0.16))):
        fl_l = 32.0 * stretch * sc
        fl_h = (11.2 - k * 1.4) * sc
        col = f1 if k % 2 == 0 else f2
        for sgn in (-1.0, 1.0):
            parts.append(
                f'<path d="M{shift * sc - fl_l * 0.65:.1f} {sgn * 1.8 * sc:.1f} '
                f'Q{shift * sc - fl_l * 0.22:.1f} {sgn * fl_h:.1f} {shift * sc + 8 * sc:.1f} {sgn * 2.2 * sc:.1f} Z" '
                f'fill="{col}" opacity="{op:.2f}"/>'
            )
    # Fine warm-cream fletching speed whiskers
    for wy, wl in ((-9.5, 68.0), (9.5, 68.0), (-5.2, 92.0), (5.2, 92.0)):
        parts.append(
            f'<line x1="{-wl * sc:.1f}" y1="{wy * sc:.1f}" x2="{6.0 * sc:.1f}" y2="{wy * sc:.1f}" '
            f'stroke="#f7edd8" stroke-width="{1.4 * sc:.1f}" stroke-linecap="round" opacity="0.48"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _spiral_slipstream_wisps_svg(p0, p1, phase=0.0, sc=1.0, glow_color="#f2d17c",
                                 accent_color="#f7edd8", alpha=1.0, turns=2.2):
    """Helical spiral slipstream wind-ribbons wrapping gracefully around a flying arrow corridor."""
    alpha = _clamp01(alpha)
    if alpha <= 0.04:
        return ""
    x0, y0 = _safe_float(p0[0]), _safe_float(p0[1])
    x1, y1 = _safe_float(p1[0]), _safe_float(p1[1])
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 18.0:
        return ""
    sc = max(0.05, _safe_float(sc, 1.0))
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    ph = _safe_float(phase, 0.0) * 10.0
    n_pts = 20
    amp_max = min(19.0 * sc, dist * 0.14)
    wisp_a, wisp_b = [], []
    for k in range(n_pts + 1):
        u = k / float(n_pts)
        # Taper amplitude smoothly from narrow tail wake to bold swirl near arrowhead
        env = math.sin(math.pi * (0.12 + 0.82 * u)) * (0.35 + 0.75 * u)
        ang_w = u * turns * 2.0 * math.pi - ph
        off_a = math.sin(ang_w) * amp_max * env
        off_b = math.sin(ang_w + math.pi) * amp_max * 0.78 * env
        bx = x0 + ux * (dist * u)
        by = y0 + uy * (dist * u)
        wisp_a.append((bx + nx * off_a, by + ny * off_a))
        wisp_b.append((bx + nx * off_b, by + ny * off_b))

    def _d(pts):
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{px:.1f} {py:.1f}" for px, py in pts[1:])

    return (
        f'<g class="fx-spiral-slipstream" opacity="{alpha:.3f}" pointer-events="none">'
        f'<path d="{_d(wisp_a)}" fill="none" stroke="{glow_color}" stroke-width="{3.8 * sc:.1f}" stroke-linecap="round" opacity="0.54"/>'
        f'<path d="{_d(wisp_a)}" fill="none" stroke="{accent_color}" stroke-width="{1.7 * sc:.1f}" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="{_d(wisp_b)}" fill="none" stroke="{glow_color}" stroke-width="{2.4 * sc:.1f}" stroke-linecap="round" opacity="0.46"/>'
        f'</g>'
    )


def render_arrow_clash_sparks(cx, cy, t=0.5, sc=1.0, left_astra="broadhead", right_astra="agneyastra",
                              view="side", seed=42):
    """Cinematic tip-to-tip spark burst for dual-archer arrow exchanges across `front`, `3/4`, and `side` views.

    Blends the warm-crayon elemental palettes of `left_astra` and `right_astra` into dual shockwave rings,
    a blazing 8-point starburst diamond, directional spark needles, and curved ricochet embers.
    """
    cx, cy = _safe_float(cx), _safe_float(cy)
    sc = max(0.05, _safe_float(sc, 1.0))
    u = _clamp01(t)
    v = _norm_view(view)
    g = random.Random(int(_safe_float(seed, 42)))

    sp_l = CELESTIAL_ARROWS.get(str(left_astra or "broadhead").strip().lower(), CELESTIAL_ARROWS["broadhead"])
    sp_r = CELESTIAL_ARROWS.get(str(right_astra or "agneyastra").strip().lower(), CELESTIAL_ARROWS["agneyastra"])
    col_l = sp_l.get("glow", "#f2d17c")
    acc_l = sp_l.get("accent", "#d97834")
    col_r = sp_r.get("glow", "#e29232")
    acc_r = sp_r.get("accent", "#d83c2c")

    fade = max(0.0, 1.0 - max(0.0, u - 0.72) / 0.28)
    if fade <= 0.02:
        return ""

    gid_c = _uid("cls")
    pulse = 0.75 + 0.45 * math.sin(min(1.0, u * 1.4) * math.pi)
    r_core = (36.0 + 34.0 * u) * sc * pulse
    parts = [
        f'<g class="fx-arrow-clash-sparks" opacity="{fade:.3f}" pointer-events="none">',
        f'<defs><radialGradient id="{gid_c}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.96"/>'
        f'<stop offset="38%" stop-color="{col_l}" stop-opacity="0.62"/>'
        f'<stop offset="72%" stop-color="{col_r}" stop-opacity="0.32"/>'
        f'<stop offset="100%" stop-color="{acc_r}" stop-opacity="0"/>'
        f'</radialGradient></defs>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_core * 1.65:.1f}" fill="url(#{gid_c})"/>',
    ]

    # Dual expanding shockwave rings (vertical ellipse in side/3-4 clash plane, circular in front view)
    rx_mult = 0.96 if v == "front" else (0.52 if v == "three_quarter" else 0.36)
    for rk, col_ring in ((0.72, col_l), (1.12, col_r)):
        rr = r_core * rk * (0.75 + 0.65 * u)
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rr * rx_mult:.1f}" ry="{rr:.1f}" '
            f'fill="none" stroke="{col_ring}" stroke-width="{(3.4 - rk) * sc:.1f}" opacity="{0.82 * fade:.2f}"/>'
        )

    # 8-point blazing starburst diamond at exact tip-to-tip contact point
    star_r = (26.0 + 18.0 * pulse) * sc
    for i in range(8):
        ang = i * math.pi / 4.0 + u * 0.45
        rl = star_r * (1.28 if i % 2 == 0 else 0.76)
        rw = (5.2 if i % 2 == 0 else 3.2) * sc
        px, py = -math.sin(ang) * rw, math.cos(ang) * rw
        tx, ty = cx + math.cos(ang) * rl, cy + math.sin(ang) * rl
        col_s = "#f7edd8" if i % 2 == 0 else (col_l if i % 4 == 1 else col_r)
        parts.append(
            f'<polygon points="{cx + px:.1f},{cy + py:.1f} {tx:.1f},{ty:.1f} {cx - px:.1f},{cy - py:.1f}" '
            f'fill="{col_s}" opacity="0.92"/>'
        )

    # Directional high-velocity spark needles & curved ricochet ember arcs
    n_sparks = 14
    for i in range(n_sparks):
        base_a = (i / float(n_sparks)) * 2.0 * math.pi + g.uniform(-0.18, 0.18)
        d0 = (14.0 + g.uniform(4.0, 20.0) + 46.0 * u) * sc
        d1 = d0 + g.uniform(20.0, 44.0) * sc
        x0, y0 = cx + math.cos(base_a) * d0, cy + math.sin(base_a) * d0
        x1, y1 = cx + math.cos(base_a) * d1, cy + math.sin(base_a) * d1
        # Slight upward/downward curl for dynamic ricochet energy
        mx = 0.5 * (x0 + x1) - math.sin(base_a) * g.uniform(-9.0, 9.0) * sc
        my = 0.5 * (y0 + y1) + math.cos(base_a) * g.uniform(-9.0, 9.0) * sc
        scol = col_l if math.cos(base_a) < 0 else col_r
        acol = acc_l if math.cos(base_a) < 0 else acc_r
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{acol}" stroke-width="{3.6 * sc:.1f}" stroke-linecap="round" opacity="0.65"/>'
            f'<path d="M{x0:.1f} {y0:.1f} Q{mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="#f7edd8" stroke-width="{1.5 * sc:.1f}" stroke-linecap="round" opacity="0.95"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{2.4 * sc:.1f}" fill="{scol}" opacity="0.92"/>'
        )

    # Crisp hot warm-cream clash core
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{9.5 * sc * pulse:.1f}" fill="#f7edd8" stroke="{col_l}" stroke-width="{2.2 * sc:.1f}"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _streaking_arrow_svg(origin_pt, aim_vec, flight_u, sc=1.0, glow_color="#f2d17c",
                         travel_max=720.0, arrow_len=164.0, arrow_kind="broadhead"):
    """Render a glowing elemental arrow streaking along `aim_vec` with feathered fletching motion-blur,
    spiral slipstream wisps, tapered luminous trail, and launch sparks."""
    fu = _clamp01(flight_u)
    sc = max(0.05, _safe_float(sc, 1.0))
    ax, ay = _safe_float(aim_vec[0], 1.0), _safe_float(aim_vec[1], 0.0)
    aim_deg = math.degrees(math.atan2(ay, ax))
    travel = (28.0 + _safe_float(travel_max, 720.0) * fu) * sc
    p_tail = (_safe_float(origin_pt[0]) + ax * travel, _safe_float(origin_pt[1]) + ay * travel)

    ak = str(arrow_kind or "broadhead").strip().lower()
    spec = CELESTIAL_ARROWS.get(ak, CELESTIAL_ARROWS["broadhead"])
    eff_glow = spec.get("glow", glow_color) if ak != "broadhead" else (glow_color or spec["glow"])
    eff_acc = spec.get("accent", "#f7edd8")

    trail_len = (150.0 + 250.0 * min(1.0, fu * 2.4)) * sc
    t_start = max(0.0, travel - trail_len)
    p_tr0 = (_safe_float(origin_pt[0]) + ax * t_start, _safe_float(origin_pt[1]) + ay * t_start)
    p_head = (p_tail[0] + ax * arrow_len * sc * 0.92, p_tail[1] + ay * arrow_len * sc * 0.92)
    fade = max(0.0, 1.0 - max(0.0, fu - 0.78) / 0.22)

    parts = []
    if fade > 0.04:
        tpts = [
            p_tr0,
            (0.5 * (p_tr0[0] + p_tail[0]), 0.5 * (p_tr0[1] + p_tail[1])),
            p_head,
        ]
        parts.append(
            shots.motion_smear(
                cm._tapered_crescent_path(tpts, max_half_w=12.5 * sc),
                color=eff_glow,
                alpha=0.76 * fade,
                width=19.0 * sc,
                edge_color="#f7edd8",
                speed_streaks=True,
            )
        )
        # Spiral slipstream wind-ribbons wrapping around the streaking arrow corridor
        parts.append(
            _spiral_slipstream_wisps_svg(
                p_tr0, p_head, phase=fu, sc=sc,
                glow_color=eff_glow, accent_color="#f7edd8", alpha=0.84 * fade,
            )
        )
        # Feathered fletching motion-blur trailing behind the nock
        parts.append(
            _fletching_motion_blur_svg(
                p_tail, (ax, ay), sc=sc,
                f1=spec["fletch1"], f2=spec["fletch2"], alpha=0.86 * fade,
            )
        )
    if fu < 0.28:
        parts.append(
            cm._spark_burst(
                _safe_float(origin_pt[0]) + ax * 20.0 * sc, _safe_float(origin_pt[1]) + ay * 20.0 * sc,
                fu / 0.28, scale=0.82 * sc, color="#f5e6c4", accent=eff_acc, seed=int(fu * 100) + 5,
            )
        )
    if fu < 0.98:
        parts.append(
            _museum_arrow_svg(
                p_tail[0], p_tail[1], aim_deg, arrow_len * sc, sc=sc,
                glowing=True, arrow_kind=ak, glow_color=eff_glow,
            )
        )
    return "".join(parts)


# --------------------------------------------------------------------------- MULTI-VIEW ARM BUILDER HELPER
def _build_front_or_tq_arms(view, facing, bow_target, draw_target, bow_hand_type="fist",
                            draw_hand_type="fist", bow_ul=None, bow_fl=None, draw_elbow_out=1.0):
    """Build exact `crayon_human.Arm` list + exact design-space `(bow_w, draw_w)` for front or 3/4 view."""
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1

    if v == "front":
        # Bow arm is viewer's left ('L') when facing>=0, mirrored when facing<0
        bow_side = "L" if fd >= 0 else "R"
        draw_side = "R" if fd >= 0 else "L"
        ul_b = float(bow_ul) if bow_ul is not None else 154.0
        fl_b = float(bow_fl) if bow_fl is not None else 148.0
        sw_b, sw_d = 140.0, 140.0
        u_b, f_b = front_arm_ik(bow_side, bow_target, ul=ul_b, fl=fl_b, sw=sw_b, elbow_out=1.0)
        u_d, f_d = front_arm_ik(draw_side, draw_target, ul=ARM_UL, fl=ARM_FL, sw=sw_d, elbow_out=draw_elbow_out)
        _, _, w_bow = front_arm_joints_design(bow_side, u_b, f_b, ul=ul_b, fl=fl_b, sw=sw_b)
        _, _, w_draw = front_arm_joints_design(draw_side, u_d, f_d, ul=ARM_UL, fl=ARM_FL, sw=sw_d)
        arms = [
            ch.Arm(draw_side, u_d, f_d, ul=ARM_UL, fl=ARM_FL, hand=draw_hand_type, back=False),
            ch.Arm(bow_side, u_b, f_b, ul=ul_b, fl=fl_b, hand=bow_hand_type, back=False),
        ]
        return arms, w_bow, w_draw, (u_b, f_b), (u_d, f_d)
    else:
        # Three-quarter view: far arm holds bow forward, near arm pulls string to 3/4 cheek
        bow_side = "R" if fd >= 0 else "L"
        draw_side = "L" if fd >= 0 else "R"
        ul_b = float(bow_ul) if bow_ul is not None else 186.0
        fl_b = float(bow_fl) if bow_fl is not None else 182.0
        sw_b = _tq_sw(bow_side, fd)
        sw_d = _tq_sw(draw_side, fd)
        u_b, f_b = front_arm_ik(bow_side, bow_target, ul=ul_b, fl=fl_b, sw=sw_b, elbow_out=1.0)
        u_d, f_d = front_arm_ik(draw_side, draw_target, ul=ARM_UL, fl=ARM_FL, sw=sw_d, elbow_out=draw_elbow_out)
        _, _, w_bow = front_arm_joints_design(bow_side, u_b, f_b, ul=ul_b, fl=fl_b, sw=sw_b)
        _, _, w_draw = front_arm_joints_design(draw_side, u_d, f_d, ul=ARM_UL, fl=ARM_FL, sw=sw_d)
        arms = [
            ch.Arm(bow_side, u_b, f_b, ul=ul_b, fl=fl_b, hand=bow_hand_type, back=True),
            ch.Arm(draw_side, u_d, f_d, ul=ARM_UL, fl=ARM_FL, hand=draw_hand_type, back=False),
        ]
        return arms, w_bow, w_draw, (u_b, f_b), (u_d, f_d)


def _finalize_view_state(st, view, bow_w, draw_w, lid=None, pose="stand"):
    """Attach view metadata, exact front/3-4 hand design anchors, and eye-squint lid to a combat state dict."""
    st["view"] = _norm_view(view)
    st["pose"] = pose
    if lid is not None:
        st["lid"] = float(lid)
    if bow_w is not None:
        st["hand_far_design"] = (float(bow_w[0]), float(bow_w[1]))
    if draw_w is not None:
        st["hand_near_design"] = (float(draw_w[0]), float(draw_w[1]))
    return st


# --------------------------------------------------------------------------- 4 ARCHERY & CELESTIAL ASTRA MOVES
def rapid_arrow_volley(phase, facing=1, glow_color="#f2d17c", view="side"):
    """Arjuna/Rama rapid-fire archery: quick quiver-reach -> cheek-anchored draw -> loose
    repeated smoothly with 3 staggered glowing arrows (or front-view multi-arrow fan volley)."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1

    # Shot timing shared across all 3 views
    in_draw_1 = (0.08 <= u < 0.20)
    in_draw_2 = (0.38 <= u < 0.49)
    in_draw_3 = (0.67 <= u < 0.78)
    string_locked = in_draw_1 or in_draw_2 or in_draw_3

    shot_releases = [
        (0.20, 0.85, -2.8),
        (0.49, 0.68,  0.0),
        (0.78, 0.50,  2.8),
    ]
    flying_arrows = []
    latest_vib = 0.0
    speed_int = 0.0
    for idx, (t_rel, dur, elev_deg) in enumerate(shot_releases):
        if u >= t_rel:
            fu = (u - t_rel) / dur
            if fu <= 1.0:
                flying_arrows.append(dict(id=idx, flight_u=fu, elev_deg=elev_deg))
            if u - t_rel < 0.14:
                latest_vib = max(latest_vib, (u - t_rel) / 0.14)
                speed_int = max(speed_int, 0.58 * (1.0 - (u - t_rel) / 0.14))

    quiver_reach = (u < 0.08) or (0.28 <= u < 0.38) or (0.57 <= u < 0.67)
    phase_lbl = ("quiver_reach" if quiver_reach else "draw" if string_locked else "loose")
    arrows_left = 4 if u < 0.08 else (3 if u < 0.38 else (2 if u < 0.67 else 1))

    if v == "side":
        # v9 cheek-anchor alignment: bow arm raised cleanly to cheekbone/jawline height (y~854)
        u_f_nock, f_f_nock = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y + 4.0)
        u_f_full, f_f_full = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y)
        u_n_nock, f_n_nock = _horizontal_draw_ik(facing, u_f_nock, f_f_nock, 155.0)
        u_n_full, f_n_full = _horizontal_draw_ik(facing, u_f_full, f_f_full, 308.0)

        keys = [
            # Shot 1: quiver -> nock -> full cheek-anchored draw -> loose
            (0.00, dict(u_f=101,      f_f=108,      u_n=-104,     f_n=126,      draw=0.00, f_dx=126, b_dx=-128, hip=494, dx=-4,  tilt=-3, lean=-1, ht=-2, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.08, dict(u_f=u_f_nock, f_f=f_f_nock, u_n=u_n_nock, f_n=f_n_nock, draw=0.25, f_dx=136, b_dx=-136, hip=488, dx=4,   tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=2,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.19, dict(u_f=u_f_full, f_f=f_f_full, u_n=u_n_full, f_n=f_n_full, draw=1.00, f_dx=146, b_dx=-144, hip=482, dx=-10, tilt=-4, lean=-2, ht=-3, sq=-0.05,  hair=11,  cloth=9,   expr="angry", mouth="grit"),  "out"),
            (0.24, dict(u_f=112,      f_f=120,      u_n=-86,      f_n=-70,      draw=0.00, f_dx=142, b_dx=-140, hip=490, dx=-16, tilt=-7, lean=-3, ht=-2, sq=0.055,  hair=-14, cloth=-12, expr="angry", mouth="ah"),    "out3"),
            # Shot 2
            (0.32, dict(u_f=101,      f_f=108,      u_n=-106,     f_n=126,      draw=0.00, f_dx=132, b_dx=-132, hip=492, dx=-6,  tilt=-3, lean=-1, ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.39, dict(u_f=u_f_nock, f_f=f_f_nock, u_n=u_n_nock, f_n=f_n_nock, draw=0.28, f_dx=138, b_dx=-138, hip=486, dx=2,   tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=2,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.48, dict(u_f=u_f_full, f_f=f_f_full, u_n=u_n_full, f_n=f_n_full, draw=1.00, f_dx=148, b_dx=-146, hip=480, dx=-12, tilt=-4, lean=-2, ht=-3, sq=-0.055, hair=12,  cloth=10,  expr="angry", mouth="grit"),  "out"),
            (0.53, dict(u_f=113,      f_f=121,      u_n=-88,      f_n=-72,      draw=0.00, f_dx=144, b_dx=-142, hip=490, dx=-18, tilt=-8, lean=-3, ht=-2, sq=0.06,   hair=-16, cloth=-14, expr="angry", mouth="ah"),    "out3"),
            # Shot 3
            (0.61, dict(u_f=101,      f_f=108,      u_n=-106,     f_n=126,      draw=0.00, f_dx=134, b_dx=-134, hip=492, dx=-6,  tilt=-3, lean=-1, ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.68, dict(u_f=u_f_nock, f_f=f_f_nock, u_n=u_n_nock, f_n=f_n_nock, draw=0.30, f_dx=140, b_dx=-140, hip=486, dx=2,   tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=2,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.77, dict(u_f=u_f_full, f_f=f_f_full, u_n=u_n_full, f_n=f_n_full, draw=1.00, f_dx=150, b_dx=-148, hip=478, dx=-14, tilt=-4, lean=-2, ht=-3, sq=-0.06,  hair=13,  cloth=11,  expr="angry", mouth="grit"),  "out"),
            (0.83, dict(u_f=114,      f_f=122,      u_n=-90,      f_n=-74,      draw=0.00, f_dx=144, b_dx=-142, hip=490, dx=-20, tilt=-8, lean=-4, ht=-2, sq=0.065,  hair=-17, cloth=-15, expr="angry", mouth="ah"),    "out3"),
            (1.00, dict(u_f=105,      f_f=112,      u_n=-74,      f_n=-58,      draw=0.00, f_dx=134, b_dx=-134, hip=498, dx=-12, tilt=-3, lean=-1, ht=-1, sq=0.00,   hair=-6,  cloth=-5,  expr="stern", mouth="stern"), "out"),
        ]
        k = _kf_dict(keys, u)
        draw_amt = k["draw"] if string_locked else 0.0
        arms = [
            cm.side_arm("far", facing, k["u_f"], k["f_f"], hand="fist", hold=None),
            cm.side_arm("near", facing, k["u_n"], k["f_n"], hand="fist" if (string_locked or quiver_reach) else "open", hold=None),
        ]
        legs = cm.build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"])
        fx = dict(
            archery_mode="rapid_volley",
            show_quiver=True,
            arrows_left=arrows_left,
            string_locked=string_locked,
            draw_amt=draw_amt,
            quiver_arrow_in_hand=quiver_reach,
            flying_arrows=flying_arrows,
            vib_u=latest_vib,
            glow_color=glow_color,
            bow_style="gold",
            speed_lines_intensity=speed_int,
            speed_lines_mode="horizontal",
        )
        st = cm._make_state(
            "rapid_arrow_volley", u, facing, phase_lbl, arms, legs,
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=4.5 if (string_locked or speed_int > 0.1) else 2.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
            near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
            weapon_hold_deg=90.0, weapon_len=160.0, weapon_which="far", fx_spec=fx,
        )
        return _finalize_view_state(st, "side", None, None, lid=0.22 if string_locked else 0.0)

    # Front & Three-Quarter rapid volley kinematics
    if v == "front":
        # Bow hand forward slightly left of center; draw hand cycles quiver -> cheek -> outward recoil snap
        keys = [
            (0.00, dict(bx=-92,  by=884, dx_h=132, dy_h=752, draw=0.00, spread=14, tilt=2,  lean=1,  ht=-2, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.08, dict(bx=-84,  by=878, dx_h=22,  dy_h=868, draw=0.28, spread=15, tilt=1,  lean=0,  ht=-1, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.19, dict(bx=-78,  by=876, dx_h=74,  dy_h=858, draw=1.00, spread=17, tilt=-2, lean=-1, ht=-2, sq=-0.05,  hair=11,  cloth=9,   expr="angry", mouth="grit"),  "out"),
            (0.24, dict(bx=-128, by=836, dx_h=222, dy_h=814, draw=0.00, spread=16, tilt=-5, lean=-3, ht=1,  sq=0.055,  hair=-14, cloth=-12, expr="angry", mouth="ah"),    "out3"),
            (0.32, dict(bx=-90,  by=882, dx_h=134, dy_h=750, draw=0.00, spread=14, tilt=2,  lean=1,  ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.39, dict(bx=-84,  by=878, dx_h=24,  dy_h=868, draw=0.30, spread=15, tilt=1,  lean=0,  ht=-1, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.48, dict(bx=-78,  by=876, dx_h=76,  dy_h=858, draw=1.00, spread=17, tilt=-2, lean=-1, ht=-2, sq=-0.055, hair=12,  cloth=10,  expr="angry", mouth="grit"),  "out"),
            (0.53, dict(bx=-132, by=834, dx_h=226, dy_h=810, draw=0.00, spread=16, tilt=-6, lean=-3, ht=1,  sq=0.06,   hair=-16, cloth=-14, expr="angry", mouth="ah"),    "out3"),
            (0.61, dict(bx=-90,  by=882, dx_h=134, dy_h=750, draw=0.00, spread=14, tilt=2,  lean=1,  ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.68, dict(bx=-84,  by=878, dx_h=24,  dy_h=868, draw=0.32, spread=15, tilt=1,  lean=0,  ht=-1, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.77, dict(bx=-78,  by=876, dx_h=78,  dy_h=858, draw=1.00, spread=18, tilt=-3, lean=-1, ht=-2, sq=-0.06,  hair=13,  cloth=11,  expr="angry", mouth="grit"),  "out"),
            (0.83, dict(bx=-136, by=832, dx_h=232, dy_h=806, draw=0.00, spread=16, tilt=-6, lean=-3, ht=1,  sq=0.065,  hair=-17, cloth=-15, expr="angry", mouth="ah"),    "out3"),
            (1.00, dict(bx=-96,  by=870, dx_h=168, dy_h=854, draw=0.00, spread=14, tilt=-1, lean=0,  ht=0,  sq=0.00,   hair=-5,  cloth=-4,  expr="stern", mouth="stern"), "out"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs, hip_h = build_front_stance_legs(spread=k["spread"], crouch=0.35 if string_locked else 0.1)
        gaze = (-fd * 5.0, 2.0) if string_locked else (0.0, 0.0)
        lid = 0.40 if string_locked else (0.20 if speed_int > 0.1 else 0.0)
    else:
        # Three-quarter view: bow arm reaches forward-right, draw hand cycles quiver -> 3/4 cheek -> back snap
        keys = [
            (0.00, dict(bx=265, by=864, dx_h=-112, dy_h=772, draw=0.00, tilt=-2, lean=-1, ht=-2, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.08, dict(bx=285, by=856, dx_h=120,  dy_h=856, draw=0.28, tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.19, dict(bx=295, by=852, dx_h=28,   dy_h=852, draw=1.00, tilt=-4, lean=-2, ht=-3, sq=-0.05,  hair=11,  cloth=9,   expr="angry", mouth="grit"),  "out"),
            (0.24, dict(bx=310, by=826, dx_h=-158, dy_h=820, draw=0.00, tilt=-7, lean=-3, ht=-1, sq=0.055,  hair=-14, cloth=-12, expr="angry", mouth="ah"),    "out3"),
            (0.32, dict(bx=268, by=862, dx_h=-112, dy_h=770, draw=0.00, tilt=-2, lean=-1, ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.39, dict(bx=285, by=856, dx_h=120,  dy_h=856, draw=0.30, tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.48, dict(bx=295, by=852, dx_h=26,   dy_h=852, draw=1.00, tilt=-4, lean=-2, ht=-3, sq=-0.055, hair=12,  cloth=10,  expr="angry", mouth="grit"),  "out"),
            (0.53, dict(bx=312, by=824, dx_h=-162, dy_h=818, draw=0.00, tilt=-7, lean=-3, ht=-1, sq=0.06,   hair=-16, cloth=-14, expr="angry", mouth="ah"),    "out3"),
            (0.61, dict(bx=268, by=862, dx_h=-112, dy_h=770, draw=0.00, tilt=-2, lean=-1, ht=-2, sq=-0.02,  hair=7,   cloth=6,   expr="stern", mouth="mm"),    "inout"),
            (0.68, dict(bx=285, by=856, dx_h=120,  dy_h=856, draw=0.32, tilt=-2, lean=-1, ht=-2, sq=-0.03,  hair=3,   cloth=2,   expr="stern", mouth="stern"), "in"),
            (0.77, dict(bx=295, by=852, dx_h=24,   dy_h=852, draw=1.00, tilt=-4, lean=-2, ht=-3, sq=-0.06,  hair=13,  cloth=11,  expr="angry", mouth="grit"),  "out"),
            (0.83, dict(bx=314, by=822, dx_h=-166, dy_h=816, draw=0.00, tilt=-8, lean=-3, ht=-1, sq=0.065,  hair=-17, cloth=-15, expr="angry", mouth="ah"),    "out3"),
            (1.00, dict(bx=282, by=854, dx_h=-118, dy_h=860, draw=0.00, tilt=-3, lean=-1, ht=0,  sq=0.00,   hair=-5,  cloth=-4,  expr="stern", mouth="stern"), "out"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs = None
        hip_h = 540.0
        gaze = (fd * 5.0, 1.0)
        lid = 0.34 if string_locked else (0.18 if speed_int > 0.1 else 0.0)

    draw_amt = k["draw"] if string_locked else 0.0
    arms, w_bow, w_draw, f_ang, n_ang = _build_front_or_tq_arms(
        v, facing, bow_t, draw_t,
        bow_hand_type="fist",
        draw_hand_type="fist" if (string_locked or quiver_reach) else "open",
    )
    fx = dict(
        archery_mode="rapid_volley",
        show_quiver=True,
        arrows_left=arrows_left,
        string_locked=string_locked,
        draw_amt=draw_amt,
        quiver_arrow_in_hand=quiver_reach,
        flying_arrows=flying_arrows,
        vib_u=latest_vib,
        glow_color=glow_color,
        bow_style="gold",
        speed_lines_intensity=speed_int,
        speed_lines_mode="radial" if v == "front" else "horizontal",
    )
    st = cm._make_state(
        "rapid_arrow_volley", u, facing, phase_lbl, arms, legs,
        dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.2 if (string_locked or speed_int > 0.1) else 2.2,
        gaze=gaze,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=n_ang, far_arm_angles=f_ang,
        weapon_hold_deg=90.0, weapon_len=160.0, weapon_which="far", fx_spec=fx,
    )
    return _finalize_view_state(st, v, w_bow, w_draw, lid=lid)


def brahmastra_invoke(phase, facing=1, view="side", astra_kind="brahmastra"):
    """Iconic Puranic mantra invocation: holding arrow near brow/lips as sacred golden mantra rings
    & lotus-head Brahmastra (or fiery Agneyastra) ignite -> full heavy cheek-anchored bow flex ->
    blazing solar-beam arrow launch (side, 3/4, or front point-on perspective surge)."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    ak = "agneyastra" if str(astra_kind).lower().startswith("agn") else "brahmastra"
    bow_style = "fire" if ak == "agneyastra" else "solar"

    mantra_phase = (u < 0.37)
    released = (u >= 0.65)
    string_locked = (0.40 <= u < 0.65)
    flight_u = _clamp01((u - 0.65) / 0.33) if released else 0.0
    mantra_int = _clamp01(u / 0.24) if u < 0.37 else (max(0.0, 1.0 - (u - 0.37) / 0.14) if u < 0.51 else 0.0)
    draw_glow = _clamp01((u - 0.42) / 0.22) if (0.42 <= u < 0.65) else 0.0
    phase_lbl = ("invoke" if mantra_phase else "draw" if not released else "launch")

    if v == "side":
        # Exact IK for brow/lips mantra hold (cleanly in front of v9 lips/chin so face & eyes stay unobstructed!)
        u_mantra, f_mantra = side_arm_ik("near", facing, (DESIGN_HEAD_X + fd * 144.0, 816.0))
        # Exact cheek-anchored horizontal draw IK aligned to v9 realistic side face (y~856)
        u_f_nock, f_f_nock = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y + 4.0)
        u_f_mid,  f_f_mid  = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y + 1.0)
        u_f_full, f_f_full = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y)
        u_n_nock, f_n_nock = _horizontal_draw_ik(facing, u_f_nock, f_f_nock, 158.0)
        u_n_mid,  f_n_mid  = _horizontal_draw_ik(facing, u_f_mid,  f_f_mid,  290.0)
        u_n_full, f_n_full = _horizontal_draw_ik(facing, u_f_full, f_f_full, 318.0)

        keys = [
            # Beat 1: Sacred mantra invocation near brow/lips
            (0.00, dict(u_f=62,       f_f=92,       u_n=u_mantra, f_n=f_mantra, draw=0.00, f_dx=104, b_dx=-108, hip=514, dx=0,   tilt=-2,  lean=-1, ht=4,  sq=0.00,   hair=3,   cloth=3,   expr="calm",  mouth="mm")),
            (0.18, dict(u_f=66,       f_f=96,       u_n=u_mantra, f_n=f_mantra, draw=0.00, f_dx=108, b_dx=-112, hip=510, dx=0,   tilt=-3,  lean=-1, ht=5,  sq=-0.015, hair=8,   cloth=7,   expr="calm",  mouth="oh"),    "inout"),
            (0.32, dict(u_f=78,       f_f=100,      u_n=u_mantra, f_n=f_mantra, draw=0.00, f_dx=116, b_dx=-118, hip=504, dx=2,   tilt=-2,  lean=-1, ht=2,  sq=-0.02,  hair=11,  cloth=10,  expr="stern", mouth="oh"),    "inout"),
            # Beat 2: Nock Brahmastra onto string & heavy full cheek-anchored bow flex
            (0.42, dict(u_f=u_f_nock, f_f=f_f_nock, u_n=u_n_nock, f_n=f_n_nock, draw=0.28, f_dx=136, b_dx=-136, hip=490, dx=4,   tilt=-2,  lean=-1, ht=-2, sq=-0.035, hair=6,   cloth=5,   expr="stern", mouth="stern"), "in"),
            (0.54, dict(u_f=u_f_mid,  f_f=f_f_mid,  u_n=u_n_mid,  f_n=f_n_mid,  draw=0.92, f_dx=154, b_dx=-152, hip=474, dx=-12, tilt=-4,  lean=-2, ht=-3, sq=-0.065, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.64, dict(u_f=u_f_full, f_f=f_f_full, u_n=u_n_full, f_n=f_n_full, draw=1.00, f_dx=158, b_dx=-156, hip=470, dx=-16, tilt=-5,  lean=-2, ht=-4, sq=-0.075, hair=20,  cloth=17,  expr="angry", mouth="grit"),  "inout"),
            # Beat 3: Blazing solar-beam launch & authoritative recoil
            (0.71, dict(u_f=116,      f_f=124,      u_n=-90,      f_n=-74,      draw=0.00, f_dx=152, b_dx=-150, hip=482, dx=-26, tilt=-9,  lean=-4, ht=-2, sq=0.075,  hair=-22, cloth=-19, expr="angry", mouth="ah"),    "out3"),
            (0.86, dict(u_f=110,      f_f=118,      u_n=-78,      f_n=-62,      draw=0.00, f_dx=142, b_dx=-142, hip=492, dx=-20, tilt=-5,  lean=-2, ht=-1, sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(u_f=103,      f_f=111,      u_n=-66,      f_n=-50,      draw=0.00, f_dx=132, b_dx=-132, hip=502, dx=-14, tilt=-2,  lean=-1, ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        draw_amt = k["draw"] if string_locked else 0.0
        arms = [
            cm.side_arm("far", facing, k["u_f"], k["f_f"], hand="fist", hold=None),
            cm.side_arm("near", facing, k["u_n"], k["f_n"], hand="open" if released else "fist", hold=None),
        ]
        legs = cm.build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"])
        fx = dict(
            archery_mode="brahmastra",
            astra_kind=ak,
            mantra_phase=mantra_phase,
            mantra_intensity=mantra_int,
            draw_glow=draw_glow,
            string_locked=string_locked,
            draw_amt=draw_amt,
            released=released,
            flight_u=flight_u,
            vib_u=_clamp01((u - 0.65) / 0.24) if released else 0.0,
            bow_style=bow_style,
            speed_lines_intensity=(0.82 * (1.0 - flight_u * 0.8) if released and flight_u < 0.85 else 0.0),
            speed_lines_mode="horizontal",
            impact_u=_clamp01((u - 0.65) / 0.24) if (0.65 <= u <= 0.89) else -1.0,
        )
        st = cm._make_state(
            "brahmastra_invoke", u, facing, phase_lbl, arms, legs,
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=5.0 if (draw_amt > 0.4 or released) else 1.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
            near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
            weapon_hold_deg=90.0, weapon_len=180.0, weapon_which="far", fx_spec=fx,
        )
        return _finalize_view_state(st, "side", None, None, lid=0.26 if string_locked else (0.55 if mantra_phase else 0.0))

    # Front & Three-Quarter Brahmastra / Agneyastra invocation -> full draw -> launch
    if v == "front":
        keys = [
            # Beat 1: Reverent mantra invocation holding igniting Astra near lips/chin
            (0.00, dict(bx=-138, by=958, dx_h=54,  dy_h=836, draw=0.00, spread=12, tilt=0,  lean=0,  ht=3,  sq=0.00,   hair=3,   cloth=3,   expr="calm",  mouth="mm")),
            (0.18, dict(bx=-134, by=948, dx_h=52,  dy_h=830, draw=0.00, spread=12, tilt=-1, lean=0,  ht=4,  sq=-0.015, hair=8,   cloth=7,   expr="calm",  mouth="oh"),    "inout"),
            (0.32, dict(bx=-116, by=920, dx_h=48,  dy_h=832, draw=0.00, spread=13, tilt=-1, lean=0,  ht=1,  sq=-0.02,  hair=11,  cloth=10,  expr="stern", mouth="oh"),    "inout"),
            # Beat 2: Iconic front-view aim directly at viewer — bow arm left-of-face so BOTH squinting eyes shine clearly!
            (0.42, dict(bx=-84,  by=880, dx_h=20,  dy_h=866, draw=0.28, spread=15, tilt=-1, lean=0,  ht=-1, sq=-0.035, hair=6,   cloth=5,   expr="stern", mouth="stern"), "in"),
            (0.54, dict(bx=-78,  by=876, dx_h=72,  dy_h=858, draw=0.92, spread=17, tilt=-2, lean=-1, ht=-2, sq=-0.065, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.64, dict(bx=-76,  by=874, dx_h=76,  dy_h=856, draw=1.00, spread=18, tilt=-3, lean=-1, ht=-2, sq=-0.075, hair=20,  cloth=17,  expr="angry", mouth="grit"),  "inout"),
            # Beat 3: Point-on solar beam launch & crisp bowstring recoil!
            (0.71, dict(bx=-136, by=830, dx_h=232, dy_h=806, draw=0.00, spread=17, tilt=-7, lean=-3, ht=1,  sq=0.075,  hair=-22, cloth=-19, expr="angry", mouth="ah"),    "out3"),
            (0.86, dict(bx=-112, by=848, dx_h=196, dy_h=834, draw=0.00, spread=15, tilt=-4, lean=-2, ht=0,  sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=-92,  by=870, dx_h=162, dy_h=866, draw=0.00, spread=14, tilt=-1, lean=0,  ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs, hip_h = build_front_stance_legs(spread=k["spread"], crouch=0.45 if string_locked else 0.12)
        gaze = (-fd * 5.0, 2.5) if string_locked else (0.0, 2.0 if mantra_phase else 0.0)
        lid = 0.62 if mantra_phase else (0.42 if string_locked else 0.12)
    else:
        keys = [
            (0.00, dict(bx=218, by=945, dx_h=86,   dy_h=826, draw=0.00, tilt=-2, lean=-1, ht=3,  sq=0.00,   hair=3,   cloth=3,   expr="calm",  mouth="mm")),
            (0.18, dict(bx=225, by=936, dx_h=88,   dy_h=820, draw=0.00, tilt=-2, lean=-1, ht=4,  sq=-0.015, hair=8,   cloth=7,   expr="calm",  mouth="oh"),    "inout"),
            (0.32, dict(bx=245, by=910, dx_h=90,   dy_h=822, draw=0.00, tilt=-2, lean=-1, ht=1,  sq=-0.02,  hair=11,  cloth=10,  expr="stern", mouth="oh"),    "inout"),
            (0.42, dict(bx=286, by=856, dx_h=118,  dy_h=854, draw=0.28, tilt=-2, lean=-1, ht=-2, sq=-0.035, hair=6,   cloth=5,   expr="stern", mouth="stern"), "in"),
            (0.54, dict(bx=296, by=852, dx_h=30,   dy_h=850, draw=0.92, tilt=-4, lean=-2, ht=-3, sq=-0.065, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.64, dict(bx=298, by=850, dx_h=22,   dy_h=848, draw=1.00, tilt=-5, lean=-2, ht=-3, sq=-0.075, hair=20,  cloth=17,  expr="angry", mouth="grit"),  "inout"),
            (0.71, dict(bx=316, by=820, dx_h=-168, dy_h=814, draw=0.00, tilt=-8, lean=-4, ht=-1, sq=0.075,  hair=-22, cloth=-19, expr="angry", mouth="ah"),    "out3"),
            (0.86, dict(bx=302, by=838, dx_h=-134, dy_h=836, draw=0.00, tilt=-4, lean=-2, ht=0,  sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=282, by=858, dx_h=-106, dy_h=866, draw=0.00, tilt=-2, lean=-1, ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs = None
        hip_h = 540.0
        gaze = (fd * 5.0, 1.5)
        lid = 0.56 if mantra_phase else (0.36 if string_locked else 0.10)

    draw_amt = k["draw"] if string_locked else 0.0
    arms, w_bow, w_draw, f_ang, n_ang = _build_front_or_tq_arms(
        v, facing, bow_t, draw_t,
        bow_hand_type="fist",
        draw_hand_type="open" if released else "fist",
    )
    fx = dict(
        archery_mode="brahmastra",
        astra_kind=ak,
        mantra_phase=mantra_phase,
        mantra_intensity=mantra_int,
        draw_glow=draw_glow,
        string_locked=string_locked,
        draw_amt=draw_amt,
        released=released,
        flight_u=flight_u,
        vib_u=_clamp01((u - 0.65) / 0.24) if released else 0.0,
        bow_style=bow_style,
        speed_lines_intensity=(0.86 * (1.0 - flight_u * 0.78) if released and flight_u < 0.85 else 0.0),
        speed_lines_mode="radial" if v == "front" else "horizontal",
        impact_u=_clamp01((u - 0.65) / 0.24) if (0.65 <= u <= 0.89) else -1.0,
    )
    st = cm._make_state(
        "brahmastra_invoke", u, facing, phase_lbl, arms, legs,
        dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if (draw_amt > 0.35 or released) else 1.8,
        gaze=gaze,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=n_ang, far_arm_angles=f_ang,
        weapon_hold_deg=90.0, weapon_len=180.0, weapon_which="far", fx_spec=fx,
    )
    return _finalize_view_state(st, v, w_bow, w_draw, lid=lid)


def pashupata_summon(phase, facing=1, view="side"):
    """Summoning the emerald-Naga Pashupata trishula-arrow onto the bowstring with crackling
    silver-blue plasma lightning and Shiva crescent aura -> devastating launch (side, 3/4, front)."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1

    released = (u >= 0.58)
    string_locked = (0.14 <= u < 0.58)
    flight_u = _clamp01((u - 0.58) / 0.38) if released else 0.0
    aura_int = _clamp01(0.45 + u / 0.22) if u < 0.65 else max(0.32, 1.0 - (u - 0.65) / 0.45)
    summon_alpha = _clamp01((u - 0.04) / 0.20) if u < 0.24 else 1.0
    phase_lbl = ("summon" if u < 0.28 else "draw" if not released else "launch")

    if v == "side":
        # v9 cheek-anchor alignment (y~856)
        u_f_sum,  f_f_sum  = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y + 6.0)
        u_f_mid,  f_f_mid  = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y + 2.0)
        u_f_full, f_f_full = _cheek_anchor_bow_angles(facing, SIDE_CHEEK_ANCHOR_Y)
        u_n_summon, f_n_summon = _horizontal_draw_ik(facing, u_f_sum,  f_f_sum,  155.0)
        u_n_mid,    f_n_mid    = _horizontal_draw_ik(facing, u_f_mid,  f_f_mid,  275.0)
        u_n_full,   f_n_full   = _horizontal_draw_ik(facing, u_f_full, f_f_full, 318.0)

        keys = [
            (0.00, dict(u_f=u_f_sum - 3, f_f=f_f_sum - 2, u_n=u_n_summon, f_n=f_n_summon, draw=0.00, f_dx=126, b_dx=-128, hip=496, dx=0,   tilt=-2,  lean=-1, ht=-2, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.18, dict(u_f=u_f_sum,     f_f=f_f_sum,     u_n=u_n_summon, f_n=f_n_summon, draw=0.22, f_dx=142, b_dx=-142, hip=484, dx=4,   tilt=-3,  lean=-1, ht=-2, sq=-0.04,  hair=12,  cloth=10,  expr="stern", mouth="grit"),  "in"),
            (0.36, dict(u_f=u_f_mid,     f_f=f_f_mid,     u_n=u_n_mid,    f_n=f_n_mid,    draw=0.72, f_dx=154, b_dx=-152, hip=472, dx=-8,  tilt=-4,  lean=-2, ht=-3, sq=-0.055, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.56, dict(u_f=u_f_full,    f_f=f_f_full,    u_n=u_n_full,   f_n=f_n_full,   draw=1.00, f_dx=162, b_dx=-160, hip=466, dx=-16, tilt=-5,  lean=-2, ht=-4, sq=-0.075, hair=22,  cloth=18,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(u_f=116,         f_f=124,         u_n=-92,        f_n=-76,        draw=0.00, f_dx=156, b_dx=-154, hip=480, dx=-28, tilt=-10, lean=-4, ht=-2, sq=0.08,   hair=-24, cloth=-21, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(u_f=110,         f_f=118,         u_n=-78,        f_n=-64,        draw=0.00, f_dx=146, b_dx=-144, hip=490, dx=-22, tilt=-5,  lean=-2, ht=-1, sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(u_f=103,         f_f=111,         u_n=-64,        f_n=-48,        draw=0.00, f_dx=134, b_dx=-134, hip=500, dx=-14, tilt=-2,  lean=-1, ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        draw_amt = k["draw"] if string_locked else 0.0
        arms = [
            cm.side_arm("far", facing, k["u_f"], k["f_f"], hand="fist", hold=None),
            cm.side_arm("near", facing, k["u_n"], k["f_n"], hand="open" if released else "fist", hold=None),
        ]
        legs = cm.build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"])
        fx = dict(
            archery_mode="pashupata",
            astra_kind="pashupata",
            shiva_aura_intensity=aura_int,
            summon_alpha=summon_alpha,
            string_locked=string_locked,
            draw_amt=draw_amt,
            released=released,
            flight_u=flight_u,
            vib_u=_clamp01((u - 0.58) / 0.26) if released else 0.0,
            bow_style="plasma",
            speed_lines_intensity=(0.80 * (1.0 - flight_u * 0.78) if released and flight_u < 0.85 else 0.0),
            speed_lines_mode="horizontal",
            impact_u=_clamp01((u - 0.58) / 0.26) if (0.58 <= u <= 0.84) else -1.0,
        )
        st = cm._make_state(
            "pashupata_summon", u, facing, phase_lbl, arms, legs,
            dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=5.5 if (draw_amt > 0.35 or released) else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
            near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
            weapon_hold_deg=90.0, weapon_len=180.0, weapon_which="far", fx_spec=fx,
        )
        return _finalize_view_state(st, "side", None, None, lid=0.28 if string_locked else 0.0)

    # Front & Three-Quarter Pashupata Summon
    if v == "front":
        keys = [
            (0.00, dict(bx=-92,  by=884, dx_h=16,  dy_h=868, draw=0.00, spread=14, tilt=0,  lean=0,  ht=-1, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.18, dict(bx=-84,  by=880, dx_h=32,  dy_h=864, draw=0.24, spread=15, tilt=-1, lean=0,  ht=-1, sq=-0.04,  hair=12,  cloth=10,  expr="stern", mouth="grit"),  "in"),
            (0.36, dict(bx=-78,  by=876, dx_h=64,  dy_h=860, draw=0.74, spread=17, tilt=-2, lean=-1, ht=-2, sq=-0.055, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.56, dict(bx=-76,  by=874, dx_h=76,  dy_h=856, draw=1.00, spread=18, tilt=-3, lean=-1, ht=-2, sq=-0.075, hair=22,  cloth=18,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(bx=-138, by=828, dx_h=234, dy_h=804, draw=0.00, spread=17, tilt=-7, lean=-3, ht=1,  sq=0.08,   hair=-24, cloth=-21, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(bx=-112, by=848, dx_h=196, dy_h=832, draw=0.00, spread=15, tilt=-4, lean=-2, ht=0,  sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=-92,  by=870, dx_h=160, dy_h=864, draw=0.00, spread=14, tilt=-1, lean=0,  ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs, hip_h = build_front_stance_legs(spread=k["spread"], crouch=0.45 if string_locked else 0.14)
        gaze = (-fd * 5.0, 2.5) if string_locked else (0.0, 0.0)
        lid = 0.42 if string_locked else 0.16
    else:
        keys = [
            (0.00, dict(bx=278, by=860, dx_h=126,  dy_h=858, draw=0.00, tilt=-2, lean=-1, ht=-2, sq=-0.02,  hair=6,   cloth=5,   expr="stern", mouth="mm")),
            (0.18, dict(bx=288, by=856, dx_h=102,  dy_h=854, draw=0.24, tilt=-3, lean=-1, ht=-2, sq=-0.04,  hair=12,  cloth=10,  expr="stern", mouth="grit"),  "in"),
            (0.36, dict(bx=295, by=852, dx_h=44,   dy_h=850, draw=0.74, tilt=-4, lean=-2, ht=-3, sq=-0.055, hair=16,  cloth=14,  expr="angry", mouth="grit"),  "out"),
            (0.56, dict(bx=298, by=850, dx_h=22,   dy_h=848, draw=1.00, tilt=-5, lean=-2, ht=-3, sq=-0.075, hair=22,  cloth=18,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(bx=318, by=818, dx_h=-170, dy_h=812, draw=0.00, tilt=-8, lean=-4, ht=-1, sq=0.08,   hair=-24, cloth=-21, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(bx=300, by=838, dx_h=-134, dy_h=836, draw=0.00, tilt=-4, lean=-2, ht=0,  sq=0.02,   hair=-12, cloth=-10, expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=282, by=858, dx_h=-104, dy_h=866, draw=0.00, tilt=-2, lean=-1, ht=0,  sq=0.00,   hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs = None
        hip_h = 540.0
        gaze = (fd * 5.0, 1.5)
        lid = 0.36 if string_locked else 0.14

    draw_amt = k["draw"] if string_locked else 0.0
    arms, w_bow, w_draw, f_ang, n_ang = _build_front_or_tq_arms(
        v, facing, bow_t, draw_t,
        bow_hand_type="fist",
        draw_hand_type="open" if released else "fist",
    )
    fx = dict(
        archery_mode="pashupata",
        astra_kind="pashupata",
        shiva_aura_intensity=aura_int,
        summon_alpha=summon_alpha,
        string_locked=string_locked,
        draw_amt=draw_amt,
        released=released,
        flight_u=flight_u,
        vib_u=_clamp01((u - 0.58) / 0.26) if released else 0.0,
        bow_style="plasma",
        speed_lines_intensity=(0.84 * (1.0 - flight_u * 0.76) if released and flight_u < 0.85 else 0.0),
        speed_lines_mode="radial" if v == "front" else "horizontal",
        impact_u=_clamp01((u - 0.58) / 0.26) if (0.58 <= u <= 0.84) else -1.0,
    )
    st = cm._make_state(
        "pashupata_summon", u, facing, phase_lbl, arms, legs,
        dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if (draw_amt > 0.35 or released) else 2.5,
        gaze=gaze,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        near_arm_angles=n_ang, far_arm_angles=f_ang,
        weapon_hold_deg=90.0, weapon_len=180.0, weapon_which="far", fx_spec=fx,
    )
    return _finalize_view_state(st, v, w_bow, w_draw, lid=lid)


def kneeling_snipe_shot(phase, facing=1, elev_deg=40.0, glow_color="#f2d17c", view="side"):
    """Grounded one-knee archery stance aiming 40 deg upward at an aerial target:
    flexing bow, taut V-string locked to cheek-anchored draw hand, upward streaking arrow & recoil
    (side, 3/4, and front hero-kneel views)."""
    u = _clamp01(phase)
    v = _norm_view(view)
    fd = 1 if facing >= 0 else -1
    el = float(elev_deg)
    el_rad = math.radians(el)
    aim_dx = fd * math.cos(el_rad)
    aim_dy = -math.sin(el_rad)

    released = (u >= 0.58)
    string_locked = not released
    flight_u = _clamp01((u - 0.58) / 0.38) if released else 0.0
    phase_lbl = ("aim" if u < 0.25 else "draw" if not released else "loose")
    dust_prog = _clamp01((u - 0.58) / 0.34) if released else -1.0

    if v == "side":
        # Raised aim line so full draw anchors cleanly to v9 jawline/cheek (~y=868) while aiming 40 deg up!
        u_f_aim = 96.0 + el
        f_f_aim = 102.5 + el
        _, _, bow_w_design = cm.arm_joints_design("far", facing, u_f_aim, f_f_aim)

        u_n_brace, f_n_brace = side_arm_ik("near", facing, (bow_w_design[0] - aim_dx * 145.0, bow_w_design[1] - aim_dy * 145.0))
        u_n_mid,   f_n_mid   = side_arm_ik("near", facing, (bow_w_design[0] - aim_dx * 228.0, bow_w_design[1] - aim_dy * 228.0))
        u_n_full,  f_n_full  = side_arm_ik("near", facing, (bow_w_design[0] - aim_dx * 278.0, bow_w_design[1] - aim_dy * 278.0))

        keys = [
            (0.00, dict(u_f=u_f_aim - 16, f_f=f_f_aim - 12, u_n=u_n_brace, f_n=f_n_brace, draw=0.10, rec=0.00, dx=0,   tilt=-2,  lean=-1, ht=-14, sq=0.00,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.18, dict(u_f=u_f_aim,      f_f=f_f_aim,      u_n=u_n_mid,   f_n=f_n_mid,   draw=0.45, rec=0.00, dx=0,   tilt=-5,  lean=-2, ht=-22, sq=-0.025, hair=6,   cloth=5,   expr="stern", mouth="mm"),    "in"),
            (0.44, dict(u_f=u_f_aim,      f_f=f_f_aim,      u_n=u_n_full,  f_n=f_n_full,  draw=0.96, rec=0.00, dx=-4,  tilt=-8,  lean=-3, ht=-26, sq=-0.045, hair=11,  cloth=9,   expr="stern", mouth="grit"),  "out"),
            (0.56, dict(u_f=u_f_aim,      f_f=f_f_aim,      u_n=u_n_full,  f_n=f_n_full,  draw=1.00, rec=0.00, dx=-6,  tilt=-9,  lean=-4, ht=-28, sq=-0.055, hair=13,  cloth=11,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(u_f=u_f_aim + 8,  f_f=f_f_aim + 10, u_n=-72,       f_n=-58,       draw=0.00, rec=1.00, dx=-14, tilt=-13, lean=-5, ht=-22, sq=0.055,  hair=-16, cloth=-13, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(u_f=u_f_aim + 4,  f_f=f_f_aim + 6,  u_n=-56,       f_n=-42,       draw=0.00, rec=0.45, dx=-10, tilt=-8,  lean=-3, ht=-20, sq=0.015,  hair=-7,  cloth=-6,  expr="stern", mouth="stern"), "out"),
            (1.00, dict(u_f=u_f_aim - 4,  f_f=f_f_aim,      u_n=-28,       f_n=-10,       draw=0.00, rec=0.00, dx=-4,  tilt=-5,  lean=-2, ht=-16, sq=0.00,   hair=-2,  cloth=-2,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        draw_amt = k["draw"] if string_locked else 0.0
        arms = [
            cm.side_arm("far", facing, k["u_f"], k["f_f"], hand="fist", hold=None),
            cm.side_arm("near", facing, k["u_n"], k["f_n"], hand="open" if released else "fist", hold=None),
        ]
        legs, hip_h = build_kneeling_legs(facing, recoil=k["rec"])
        fx = dict(
            archery_mode="kneeling_snipe",
            show_quiver=True,
            arrows_left=3 if not released else 2,
            kneeling=True,
            elev_deg=el,
            string_locked=string_locked,
            draw_amt=draw_amt,
            released=released,
            flight_u=flight_u,
            vib_u=_clamp01((u - 0.58) / 0.26) if released else 0.0,
            glow_color=glow_color,
            bow_style="gold",
            dust_progress=dust_prog,
            speed_lines_intensity=(0.54 * (1.0 - flight_u) if released and flight_u < 0.65 else 0.0),
            speed_lines_mode="radial",
        )
        st = cm._make_state(
            "kneeling_snipe_shot", u, facing, phase_lbl, arms, legs,
            dx=k["dx"], hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=4.5 if draw_amt > 0.5 else 2.0,
            gaze=(fd * 6.0, -7.0),
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
            near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
            weapon_hold_deg=90.0 - el, weapon_len=160.0, weapon_which="far", fx_spec=fx,
        )
        return _finalize_view_state(st, "side", None, None, lid=0.25 if string_locked else 0.0)

    # Front & Three-Quarter Kneeling Snipe Shot (aiming upward-and-toward viewer)
    if v == "front":
        keys = [
            (0.00, dict(bx=-98,  by=842, dx_h=22,  dy_h=864, draw=0.12, tilt=0,  lean=0,  ht=-6,  sq=0.00,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.18, dict(bx=-92,  by=822, dx_h=48,  dy_h=860, draw=0.48, tilt=-1, lean=0,  ht=-9,  sq=-0.025, hair=6,   cloth=5,   expr="stern", mouth="mm"),    "in"),
            (0.44, dict(bx=-88,  by=808, dx_h=72,  dy_h=856, draw=0.96, tilt=-2, lean=-1, ht=-11, sq=-0.045, hair=11,  cloth=9,   expr="stern", mouth="grit"),  "out"),
            (0.56, dict(bx=-86,  by=804, dx_h=76,  dy_h=854, draw=1.00, tilt=-3, lean=-1, ht=-12, sq=-0.055, hair=13,  cloth=11,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(bx=-136, by=774, dx_h=224, dy_h=824, draw=0.00, tilt=-6, lean=-3, ht=-8,  sq=0.055,  hair=-16, cloth=-13, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(bx=-114, by=796, dx_h=188, dy_h=844, draw=0.00, tilt=-3, lean=-1, ht=-6,  sq=0.015,  hair=-7,  cloth=-6,  expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=-96,  by=820, dx_h=156, dy_h=866, draw=0.00, tilt=-1, lean=0,  ht=-4,  sq=0.00,   hair=-2,  cloth=-2,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        # Grounded front kneeling pose (`pose="kneel"`, knees at y=1500 -> hip_h drops figure cleanly to ground)
        legs = None
        hip_h = 152.0
        pose_use = "kneel"
        gaze = (-fd * 4.5, -5.5)
        lid = 0.36 if string_locked else 0.10
    else:
        keys = [
            (0.00, dict(bx=236, by=758, dx_h=102,  dy_h=856, draw=0.12, tilt=-2, lean=-1, ht=-10, sq=0.00,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.18, dict(bx=244, by=734, dx_h=62,   dy_h=854, draw=0.48, tilt=-4, lean=-2, ht=-15, sq=-0.025, hair=6,   cloth=5,   expr="stern", mouth="mm"),    "in"),
            (0.44, dict(bx=248, by=722, dx_h=28,   dy_h=852, draw=0.96, tilt=-6, lean=-3, ht=-18, sq=-0.045, hair=11,  cloth=9,   expr="stern", mouth="grit"),  "out"),
            (0.56, dict(bx=250, by=718, dx_h=22,   dy_h=850, draw=1.00, tilt=-7, lean=-3, ht=-19, sq=-0.055, hair=13,  cloth=11,  expr="angry", mouth="grit"),  "inout"),
            (0.64, dict(bx=272, by=696, dx_h=-156, dy_h=826, draw=0.00, tilt=-10,lean=-4, ht=-14, sq=0.055,  hair=-16, cloth=-13, expr="angry", mouth="ah"),    "out3"),
            (0.82, dict(bx=260, by=716, dx_h=-122, dy_h=844, draw=0.00, tilt=-6, lean=-2, ht=-12, sq=0.015,  hair=-7,  cloth=-6,  expr="stern", mouth="stern"), "out"),
            (1.00, dict(bx=246, by=742, dx_h=-96,  dy_h=864, draw=0.00, tilt=-4, lean=-1, ht=-10, sq=0.00,   hair=-2,  cloth=-2,  expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        bow_t = (540.0 + fd * k["bx"], k["by"])
        draw_t = (540.0 + fd * k["dx_h"], k["dy_h"])
        legs = None
        hip_h = 152.0
        pose_use = "kneel"
        gaze = (fd * 5.5, -6.5)
        lid = 0.32 if string_locked else 0.08

    draw_amt = k["draw"] if string_locked else 0.0
    arms, w_bow, w_draw, f_ang, n_ang = _build_front_or_tq_arms(
        v, facing, bow_t, draw_t,
        bow_hand_type="fist",
        draw_hand_type="open" if released else "fist",
    )
    fx = dict(
        archery_mode="kneeling_snipe",
        show_quiver=True,
        arrows_left=3 if not released else 2,
        kneeling=True,
        elev_deg=el,
        string_locked=string_locked,
        draw_amt=draw_amt,
        released=released,
        flight_u=flight_u,
        vib_u=_clamp01((u - 0.58) / 0.26) if released else 0.0,
        glow_color=glow_color,
        bow_style="gold",
        dust_progress=dust_prog,
        speed_lines_intensity=(0.56 * (1.0 - flight_u) if released and flight_u < 0.65 else 0.0),
        speed_lines_mode="radial",
    )
    st = cm._make_state(
        "kneeling_snipe_shot", u, facing, phase_lbl, arms, legs,
        dx=0.0, hip_h=hip_h, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.8 if draw_amt > 0.5 else 2.2,
        gaze=gaze,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=n_ang, far_arm_angles=f_ang,
        weapon_hold_deg=90.0 - el, weapon_len=160.0, weapon_which="far", fx_spec=fx,
    )
    return _finalize_view_state(st, v, w_bow, w_draw, lid=lid, pose=pose_use)


MOVES = {
    "rapid_arrow_volley": rapid_arrow_volley,
    "brahmastra_invoke": brahmastra_invoke,
    "pashupata_summon": pashupata_summon,
    "kneeling_snipe_shot": kneeling_snipe_shot,
}


# --------------------------------------------------------------------------- RENDERER & CLEAN PUBLIC API
DEFAULT_ARCHER_SPEC = dict(cm.DEFAULT_ARCHER_SPEC)

_MOVE_DEFAULT_PALETTE = {
    "rapid_arrow_volley": "dusk",
    "brahmastra_invoke": "dawn",
    "pashupata_summon": "night",
    "kneeling_snipe_shot": "dusk",
}


def render_archer(state, px, gy, sc=0.38, figure_kwargs=None, uid="arc1", w=1280, h=720,
                  include_speed_lines=True, view=None):
    """Instantiate, place, wrap, and render all archery bows, strings, astras, and FX for a state dict
    across `side`, `three_quarter`, and `front` views."""
    spec = dict(DEFAULT_ARCHER_SPEC)
    if figure_kwargs:
        spec.update(figure_kwargs)

    v = _norm_view(view if view is not None else state.get("view", "side"))
    fd = state["facing"]
    eff_px = float(px) + state["dx"] * sc
    base_py = float(gy) - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * sc
    eff_py = base_py + state["dy"] * sc

    fig_kw = dict(spec)
    fig_kw.update(
        pose=state.get("pose", "stand"),
        view=v,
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
    if state.get("lid") is not None and state["lid"] > 0.01:
        fig_kw["lid"] = state["lid"]

    fx = state.get("fx_spec", {})
    fig = Figure(uid, **fig_kw)

    if fx.get("show_quiver"):
        fig.add("back", _back_quiver_svg(facing=fd, arrows_visible=fx.get("arrows_left", 4), view=v))

    fig.place(eff_px, eff_py, sc)
    wrapped = anim.wrap_squash_stretch(
        fig, eff_px, float(gy),
        sx=state["squash_x"], sy=state["squash_y"], deg=state["lean"],
    )
    fig_svg = wrapped.svg()

    def _to_scr(pt, upper=True):
        return cm.design_to_screen(
            pt, eff_px, eff_py, sc, float(gy),
            tilt_deg=state["tilt"], lean_deg=state["lean"],
            sx=state["squash_x"], sy=state["squash_y"], upper_body=upper,
        )

    hn_scr = _to_scr(state["hand_near_design"], upper=True)
    hf_scr = _to_scr(state["hand_far_design"], upper=True)
    head_scr = _to_scr((DESIGN_HEAD_X, DESIGN_HEAD_Y), upper=True)
    chest_scr = _to_scr((DESIGN_HEAD_X + (0.0 if v == "front" else fd * 24.0), 1050.0), upper=True)

    fx_sc = sc / 0.38
    back_fx = []
    front_fx = []

    if fx.get("kneeling"):
        back_fx.append(
            f'<ellipse cx="{eff_px + (0.0 if v == "front" else fd * 12.0 * fx_sc):.1f}" cy="{gy + 5:.1f}" '
            f'rx="{(126.0 if v == "front" else 138.0) * fx_sc:.1f}" ry="{18.0 * fx_sc:.1f}" fill="#1e1218" opacity="0.34"/>'
        )
    else:
        back_fx.append(
            f'<ellipse cx="{eff_px:.1f}" cy="{gy + 4:.1f}" '
            f'rx="{112.0 * fx_sc:.1f}" ry="{16.0 * fx_sc:.1f}" fill="#1e1218" opacity="0.30"/>'
        )

    if include_speed_lines and fx.get("speed_lines_intensity", 0.0) > 0.02:
        back_fx.append(
            shots.speed_lines(
                w=w, h=h,
                mode=fx.get("speed_lines_mode", "radial" if v == "front" else "horizontal"),
                intensity=fx["speed_lines_intensity"],
                t=state["t"],
                cx=hf_scr[0], cy=hf_scr[1],
                direction=fd, seed=17 if fd > 0 else 31,
            )
        )

    mode = fx.get("archery_mode", "")
    u_t = state["t"]
    is_persp = (v in ("front", "three_quarter"))

    # ------------------------------------------------------------------ 1. RAPID ARROW VOLLEY
    if mode == "rapid_volley":
        if not is_persp:
            bow_svg, geom = _render_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], aim_vec=(fd, 0.0),
                vib_u=fx["vib_u"], scale=1.06 * fx_sc, style=fx.get("bow_style", "gold"), bow_name=fx.get("bow_name"),
            )
            front_fx.append(bow_svg)
            if fx["string_locked"]:
                ax, ay = geom["aim_vec"]
                arrow_len = 166.0 * 1.06 * fx_sc
                tip_x = hn_scr[0] + ax * arrow_len
                tip_y = hn_scr[1] + ay * arrow_len
                if fx["draw_amt"] > 0.45:
                    g_op = _clamp01((fx["draw_amt"] - 0.45) / 0.55)
                    front_fx.append(
                        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(14.0 + 16.0 * g_op) * fx_sc:.1f}" '
                        f'fill="{fx["glow_color"]}" opacity="{0.48 * g_op:.3f}"/>'
                        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{7.5 * fx_sc:.1f}" '
                        f'fill="#f7edd8" opacity="{0.82 * g_op:.3f}"/>'
                    )
                front_fx.append(
                    _museum_arrow_svg(hn_scr[0], hn_scr[1], geom["aim_deg"], arrow_len, sc=1.06 * fx_sc, glowing=(fx["draw_amt"] > 0.55), arrow_kind=fx.get("arrow_kind", "broadhead"), glow_color=fx.get("glow_color", "#f2d17c"))
                )
            elif fx.get("quiver_arrow_in_hand"):
                q_ang = -58.0 if fd > 0 else -122.0
                front_fx.append(
                    _museum_arrow_svg(hn_scr[0] - fd * 12.0 * fx_sc, hn_scr[1] + 10.0 * fx_sc, q_ang, 125.0 * fx_sc, sc=0.92 * fx_sc, glowing=False, arrow_kind=fx.get("arrow_kind", "broadhead"))
                )
            for fa in fx.get("flying_arrows", []):
                el_r = math.radians(fa["elev_deg"])
                av = (fd * math.cos(el_r), math.sin(el_r))
                front_fx.append(
                    _streaking_arrow_svg(
                        origin_pt=hf_scr, aim_vec=av, flight_u=fa["flight_u"],
                        sc=1.04 * fx_sc, glow_color=fx["glow_color"], travel_max=680.0, arrow_len=164.0,
                        arrow_kind=fx.get("arrow_kind", "broadhead"),
                    )
                )
        else:
            bow_svg, geom = _render_front_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], vib_u=fx["vib_u"],
                scale=1.08 * fx_sc, style=fx.get("bow_style", "gold"), view=v, bow_name=fx.get("bow_name"),
            )
            front_fx.append(bow_svg)
            if fx["string_locked"]:
                if v == "front":
                    tip_pt = (hf_scr[0] - fd * 20.0 * fx_sc, hf_scr[1] + 2.0 * fx_sc)
                    _rv_ak = str(fx.get("arrow_kind", "broadhead")).strip().lower()
                    _rv_poh = _rv_ak if _rv_ak in ("agneyastra", "varunastra", "indrastra", "nagastra", "brahmastra", "vayavyastra", "pashupata") else "arrow"
                    front_fx.append(
                        _point_on_arrowhead_svg(
                            tip_pt, hn_scr, kind=_rv_poh, sc=1.04 * fx_sc, t=u_t,
                            draw_amt=fx["draw_amt"], glow_color=fx["glow_color"],
                            head_scale=1.0 + 0.25 * fx["draw_amt"], show_rings=True,
                        )
                    )
                else:
                    ax, ay = geom["aim_vec"]
                    arrow_len = 152.0 * 1.06 * fx_sc
                    front_fx.append(
                        _museum_arrow_svg(hn_scr[0], hn_scr[1], geom["aim_deg"], arrow_len, sc=1.04 * fx_sc, glowing=(fx["draw_amt"] > 0.45), arrow_kind=fx.get("arrow_kind", "broadhead"), glow_color=fx.get("glow_color", "#f2d17c"))
                    )
            elif fx.get("quiver_arrow_in_hand"):
                q_ang = -112.0 if (v == "front" and fd > 0) else (-68.0 if fd > 0 else -112.0)
                front_fx.append(
                    _museum_arrow_svg(hn_scr[0], hn_scr[1] + 6.0 * fx_sc, q_ang, 110.0 * fx_sc, sc=0.90 * fx_sc, glowing=False, arrow_kind=fx.get("arrow_kind", "broadhead"))
                )
            if fx.get("flying_arrows"):
                front_fx.append(
                    _front_fan_volley_arrows_svg(
                        hf_scr, fx["flying_arrows"], facing=fd, sc=1.04 * fx_sc,
                        glow_color=fx["glow_color"], t=u_t, view=v,
                        arrow_kind=fx.get("arrow_kind", "broadhead"),
                    )
                )

    # ------------------------------------------------------------------ 2. BRAHMASTRA / AGNEYASTRA INVOKE
    elif mode == "brahmastra":
        ak = fx.get("astra_kind", "brahmastra")
        ring_pal = "fire" if ak == "agneyastra" else "gold"
        if fx["mantra_intensity"] > 0.05 or fx["draw_glow"] > 0.05:
            aura_r = (114.0 + 44.0 * max(fx["mantra_intensity"], fx["draw_glow"])) * fx_sc
            back_fx.append(
                _mantra_rings_svg(
                    head_scr[0] + (0.0 if v == "front" else fd * 18.0 * fx_sc),
                    head_scr[1] + 14.0 * fx_sc,
                    u_t, radius=aura_r / fx_sc, sc=fx_sc,
                    intensity=0.74 * max(fx["mantra_intensity"], fx["draw_glow"]),
                    palette=ring_pal,
                )
            )

        if not is_persp:
            bow_svg, geom = _render_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"],
                aim_vec=(fd, -0.05 if fx["mantra_phase"] else 0.0),
                vib_u=fx["vib_u"], scale=1.10 * fx_sc, style=fx.get("bow_style", "solar"), bow_name=fx.get("bow_name"),
            )
            front_fx.append(bow_svg)
            if fx["mantra_phase"]:
                inv_ang = -14.0 if fd > 0 else 194.0
                rad_i = math.radians(inv_ang)
                tail_pt = (hn_scr[0] - math.cos(rad_i) * 28.0 * fx_sc, hn_scr[1] - math.sin(rad_i) * 28.0 * fx_sc)
                head_pt = (tail_pt[0] + math.cos(rad_i) * 188.0 * fx_sc, tail_pt[1] + math.sin(rad_i) * 188.0 * fx_sc)
                front_fx.append(
                    _mantra_rings_svg(
                        head_pt[0], head_pt[1], u_t * 1.4,
                        radius=58.0 + 22.0 * fx["mantra_intensity"], sc=fx_sc,
                        intensity=0.95 * fx["mantra_intensity"], palette=ring_pal,
                    )
                )
                front_fx.append(
                    _astra_arrow_svg(ak, tail_pt, inv_ang, sc=0.95 * fx_sc, t=u_t,
                                     glow_scale=0.88 + 0.14 * fx["mantra_intensity"])
                )
            elif not fx["released"]:
                ax, ay = geom["aim_vec"]
                tip_pt = (hn_scr[0] + ax * 205.0 * fx_sc, hn_scr[1] + ay * 205.0 * fx_sc)
                if fx["draw_glow"] > 0.05:
                    front_fx.append(
                        _mantra_rings_svg(
                            tip_pt[0], tip_pt[1], u_t * 2.2,
                            radius=68.0, sc=fx_sc, intensity=0.92 * fx["draw_glow"], palette=ring_pal,
                        )
                    )
                front_fx.append(_astra_arrow_svg(ak, hn_scr, geom["aim_deg"], sc=1.06 * fx_sc, t=u_t))
            else:
                fu = fx["flight_u"]
                ax, ay = (fd, 0.0)
                travel = (36.0 + 780.0 * fu) * fx_sc
                p_tail = (hf_scr[0] + ax * travel, hf_scr[1] + ay * travel)
                p_head = (p_tail[0] + ax * 195.0 * fx_sc, p_tail[1] + ay * 195.0 * fx_sc)
                beam_start = (hf_scr[0] + ax * max(0.0, travel - 460.0 * fx_sc), hf_scr[1])
                fade = max(0.0, 1.0 - max(0.0, fu - 0.72) / 0.28)
                front_fx.append(_solar_beam_trail_svg(beam_start[0], beam_start[1], p_head[0], p_head[1],
                                                      sc=1.18 * fx_sc, alpha=0.95 * fade,
                                                      palette="fire" if ak == "agneyastra" else "solar"))
                front_fx.append(_spiral_slipstream_wisps_svg(beam_start, p_head, phase=fu, sc=1.22 * fx_sc,
                                                             glow_color="#e29232" if ak == "agneyastra" else "#f0c45a",
                                                             accent_color="#f7edd8", alpha=0.88 * fade, turns=2.8))
                front_fx.append(_fletching_motion_blur_svg(p_tail, (ax, ay), sc=1.15 * fx_sc,
                                                           f1="#d83c2c" if ak == "agneyastra" else "#f0c45a",
                                                           f2="#f7edd8", alpha=0.84 * fade))
                if fx.get("impact_u", -1.0) >= 0.0:
                    front_fx.append(
                        shots.impact_frame(
                            w=w, h=h, cx=hf_scr[0] + fd * 24.0 * fx_sc, cy=hf_scr[1],
                            t=fx["impact_u"], color="#f5e6c4", accent="#e29232",
                            scale=0.68 * fx_sc, flash=(fx["impact_u"] < 0.24), seed=19,
                        )
                    )
                if fu < 0.96:
                    front_fx.append(
                        _astra_arrow_svg(ak, p_tail, 0.0 if fd > 0 else 180.0, sc=1.12 * fx_sc, t=u_t)
                    )
        else:
            bow_svg, geom = _render_front_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], vib_u=fx["vib_u"],
                scale=1.10 * fx_sc, style=fx.get("bow_style", "solar"), bow_name=fx.get("bow_name"), view=v,
            )
            front_fx.append(bow_svg)
            if fx["mantra_phase"]:
                # Reverent mantra hold near lips/chin with glowing Astra & mantra rings
                inv_ang = -16.0 if fd > 0 else 196.0
                rad_i = math.radians(inv_ang)
                tail_pt = (hn_scr[0] - math.cos(rad_i) * 42.0 * fx_sc, hn_scr[1] - math.sin(rad_i) * 42.0 * fx_sc)
                head_pt = (tail_pt[0] + math.cos(rad_i) * 165.0 * fx_sc, tail_pt[1] + math.sin(rad_i) * 165.0 * fx_sc)
                front_fx.append(
                    _mantra_rings_svg(
                        head_pt[0], head_pt[1], u_t * 1.4,
                        radius=58.0 + 20.0 * fx["mantra_intensity"], sc=fx_sc,
                        intensity=0.95 * fx["mantra_intensity"], palette=ring_pal,
                    )
                )
                front_fx.append(
                    _astra_arrow_svg(ak, tail_pt, inv_ang, sc=0.88 * fx_sc, t=u_t,
                                     glow_scale=0.88 + 0.14 * fx["mantra_intensity"])
                )
            elif not fx["released"]:
                if v == "front":
                    tip_pt = (hf_scr[0] - fd * 22.0 * fx_sc, hf_scr[1] + 2.0 * fx_sc)
                    front_fx.append(
                        _point_on_arrowhead_svg(
                            tip_pt, hn_scr, kind=ak, sc=1.08 * fx_sc, t=u_t,
                            draw_amt=fx["draw_amt"], head_scale=1.12 + 0.30 * fx["draw_amt"], show_rings=True,
                        )
                    )
                else:
                    ax, ay = geom["aim_vec"]
                    tip_pt = (hn_scr[0] + ax * 188.0 * fx_sc, hn_scr[1] + ay * 188.0 * fx_sc)
                    if fx["draw_glow"] > 0.05:
                        front_fx.append(
                            _mantra_rings_svg(
                                tip_pt[0], tip_pt[1], u_t * 2.2,
                                radius=66.0, sc=fx_sc, intensity=0.92 * fx["draw_glow"], palette=ring_pal,
                            )
                        )
                    front_fx.append(_astra_arrow_svg(ak, hn_scr, geom["aim_deg"], sc=1.02 * fx_sc, t=u_t))
            else:
                if fx.get("impact_u", -1.0) >= 0.0:
                    front_fx.append(
                        shots.impact_frame(
                            w=w, h=h, cx=hf_scr[0], cy=hf_scr[1],
                            t=fx["impact_u"], color="#f5e6c4", accent="#e29232",
                            scale=0.72 * fx_sc, flash=(fx["impact_u"] < 0.24), seed=19,
                        )
                    )
                front_fx.append(
                    _front_astra_launch_svg(hf_scr, ak, fx["flight_u"], sc=1.08 * fx_sc, t=u_t, w=w, h=h, facing=fd, view=v)
                )

    # ------------------------------------------------------------------ 3. PASHUPATA SUMMON
    elif mode == "pashupata":
        back_fx.append(
            _shiva_crescent_aura_svg(
                chest_scr[0] - (0.0 if v == "front" else fd * 10.0 * fx_sc),
                head_scr[1] + 20.0 * fx_sc,
                u_t, sc=fx_sc, intensity=fx["shiva_aura_intensity"],
            )
        )

        if not is_persp:
            bow_svg, geom = _render_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], aim_vec=(fd, 0.0),
                vib_u=fx["vib_u"], scale=1.10 * fx_sc, style=fx.get("bow_style", "plasma"), bow_name=fx.get("bow_name"),
            )
            front_fx.append(bow_svg)
            if not fx["released"]:
                ax, ay = geom["aim_vec"]
                tail_pt = hn_scr if fx["string_locked"] else (hf_scr[0] - fd * 105.0 * fx_sc, hf_scr[1])
                tip_pt = (tail_pt[0] + ax * 215.0 * fx_sc, tail_pt[1] + ay * 215.0 * fx_sc)
                l_seed = int(u_t * 24) + 11
                front_fx.append(_plasma_lightning_svg(geom["tip_up"], tip_pt, seed=l_seed, sc=fx_sc, branches=2, intensity=0.92))
                front_fx.append(_plasma_lightning_svg(geom["tip_dn"], tip_pt, seed=l_seed + 37, sc=fx_sc, branches=2, intensity=0.92))
                if fx["draw_amt"] > 0.35:
                    front_fx.append(_plasma_lightning_svg(hn_scr, hf_scr, seed=l_seed + 71, sc=fx_sc, branches=1, intensity=0.80))
                s_op = fx["summon_alpha"]
                if s_op > 0.05:
                    front_fx.append(
                        f'<g opacity="{s_op:.3f}">'
                        + _mantra_rings_svg(tip_pt[0], tip_pt[1], u_t * 2.0, radius=62.0, sc=fx_sc,
                                            intensity=0.85 * s_op, palette="plasma")
                        + _astra_arrow_svg("pashupata", tail_pt, geom["aim_deg"], sc=1.06 * fx_sc, t=u_t)
                        + "</g>"
                    )
            else:
                fu = fx["flight_u"]
                ax, ay = (fd, 0.0)
                travel = (36.0 + 790.0 * fu) * fx_sc
                p_tail = (hf_scr[0] + ax * travel, hf_scr[1] + ay * travel)
                p_head = (p_tail[0] + ax * 205.0 * fx_sc, p_tail[1] + ay * 205.0 * fx_sc)
                beam_start = (hf_scr[0] + ax * max(0.0, travel - 470.0 * fx_sc), hf_scr[1])
                fade = max(0.0, 1.0 - max(0.0, fu - 0.72) / 0.28)
                front_fx.append(_solar_beam_trail_svg(beam_start[0], beam_start[1], p_head[0], p_head[1],
                                                      sc=1.18 * fx_sc, alpha=0.94 * fade, palette="plasma"))
                l_seed = int(u_t * 30) + 101
                front_fx.append(_plasma_lightning_svg(beam_start, p_head, seed=l_seed, sc=1.1 * fx_sc, branches=3, intensity=0.95 * fade))
                if fx.get("impact_u", -1.0) >= 0.0:
                    front_fx.append(
                        shots.impact_frame(
                            w=w, h=h, cx=hf_scr[0] + fd * 24.0 * fx_sc, cy=hf_scr[1],
                            t=fx["impact_u"], color="#f2e9d6", accent="#6e969e",
                            scale=0.72 * fx_sc, flash=(fx["impact_u"] < 0.24), seed=23,
                        )
                    )
                if fu < 0.96:
                    front_fx.append(
                        _astra_arrow_svg("pashupata", p_tail, 0.0 if fd > 0 else 180.0, sc=1.12 * fx_sc, t=u_t)
                    )
        else:
            bow_svg, geom = _render_front_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], vib_u=fx["vib_u"],
                scale=1.10 * fx_sc, style=fx.get("bow_style", "plasma"), bow_name=fx.get("bow_name"), view=v,
            )
            front_fx.append(bow_svg)
            if not fx["released"]:
                l_seed = int(u_t * 24) + 11
                if v == "front":
                    tip_pt = (hf_scr[0] - fd * 22.0 * fx_sc, hf_scr[1] + 2.0 * fx_sc)
                    front_fx.append(_plasma_lightning_svg(geom["tip_up"], tip_pt, seed=l_seed, sc=fx_sc, branches=2, intensity=0.92))
                    front_fx.append(_plasma_lightning_svg(geom["tip_dn"], tip_pt, seed=l_seed + 37, sc=fx_sc, branches=2, intensity=0.92))
                    s_op = fx["summon_alpha"]
                    if s_op > 0.05:
                        front_fx.append(
                            f'<g opacity="{s_op:.3f}">'
                            + _point_on_arrowhead_svg(
                                tip_pt, hn_scr, kind="pashupata", sc=1.08 * fx_sc, t=u_t,
                                draw_amt=fx["draw_amt"], head_scale=1.12 + 0.30 * fx["draw_amt"], show_rings=True,
                            )
                            + "</g>"
                        )
                else:
                    ax, ay = geom["aim_vec"]
                    tail_pt = hn_scr if fx["string_locked"] else (hf_scr[0] - fd * 95.0 * fx_sc, hf_scr[1])
                    tip_pt = (tail_pt[0] + ax * 195.0 * fx_sc, tail_pt[1] + ay * 195.0 * fx_sc)
                    front_fx.append(_plasma_lightning_svg(geom["tip_up"], tip_pt, seed=l_seed, sc=fx_sc, branches=2, intensity=0.92))
                    front_fx.append(_plasma_lightning_svg(geom["tip_dn"], tip_pt, seed=l_seed + 37, sc=fx_sc, branches=2, intensity=0.92))
                    s_op = fx["summon_alpha"]
                    if s_op > 0.05:
                        front_fx.append(
                            f'<g opacity="{s_op:.3f}">'
                            + _mantra_rings_svg(tip_pt[0], tip_pt[1], u_t * 2.0, radius=60.0, sc=fx_sc,
                                                intensity=0.85 * s_op, palette="plasma")
                            + _astra_arrow_svg("pashupata", tail_pt, geom["aim_deg"], sc=1.02 * fx_sc, t=u_t)
                            + "</g>"
                        )
            else:
                if fx.get("impact_u", -1.0) >= 0.0:
                    front_fx.append(
                        shots.impact_frame(
                            w=w, h=h, cx=hf_scr[0], cy=hf_scr[1],
                            t=fx["impact_u"], color="#f2e9d6", accent="#6e969e",
                            scale=0.74 * fx_sc, flash=(fx["impact_u"] < 0.24), seed=23,
                        )
                    )
                front_fx.append(
                    _front_astra_launch_svg(hf_scr, "pashupata", fx["flight_u"], sc=1.08 * fx_sc, t=u_t, w=w, h=h, facing=fd, view=v)
                )

    # ------------------------------------------------------------------ 4. KNEELING SNIPE SHOT (40 DEG UP)
    elif mode == "kneeling_snipe":
        el_rad = math.radians(fx.get("elev_deg", 40.0))
        aim_up = (fd * math.cos(el_rad), -math.sin(el_rad))
        if not is_persp:
            bow_svg, geom = _render_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], aim_vec=aim_up,
                vib_u=fx["vib_u"], scale=1.06 * fx_sc, style=fx.get("bow_style", "gold"), bow_name=fx.get("bow_name"),
            )
            front_fx.append(bow_svg)
            if not fx["released"]:
                ax, ay = geom["aim_vec"]
                arrow_len = 172.0 * 1.06 * fx_sc
                tip_x = hn_scr[0] + ax * arrow_len
                tip_y = hn_scr[1] + ay * arrow_len
                if fx["draw_amt"] > 0.45:
                    g_op = _clamp01((fx["draw_amt"] - 0.45) / 0.55)
                    front_fx.append(
                        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{(14.0 + 16.0 * g_op) * fx_sc:.1f}" '
                        f'fill="{fx["glow_color"]}" opacity="{0.48 * g_op:.3f}"/>'
                        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{8.0 * fx_sc:.1f}" '
                        f'fill="#f7edd8" opacity="{0.82 * g_op:.3f}"/>'
                    )
                front_fx.append(
                    _museum_arrow_svg(hn_scr[0], hn_scr[1], geom["aim_deg"], arrow_len, sc=1.06 * fx_sc, glowing=(fx["draw_amt"] > 0.55), arrow_kind=fx.get("arrow_kind", "broadhead"), glow_color=fx.get("glow_color", "#f2d17c"))
                )
            else:
                front_fx.append(
                    _streaking_arrow_svg(
                        origin_pt=hf_scr, aim_vec=aim_up, flight_u=fx["flight_u"],
                        sc=1.06 * fx_sc, glow_color=fx["glow_color"], travel_max=470.0, arrow_len=168.0,
                        arrow_kind=fx.get("arrow_kind", "broadhead"),
                    )
                )
        else:
            bow_svg, geom = _render_front_dhanush_bow(
                bow_hand=hf_scr, draw_hand=hn_scr, facing=fd, draw_amt=fx["draw_amt"],
                string_locked=fx["string_locked"], elev_bias=0.85,
                vib_u=fx["vib_u"], scale=1.06 * fx_sc, style=fx.get("bow_style", "gold"), bow_name=fx.get("bow_name"), view=v,
            )
            front_fx.append(bow_svg)
            if not fx["released"]:
                if v == "front":
                    tip_pt = (hf_scr[0] - fd * 20.0 * fx_sc, hf_scr[1] - 24.0 * fx_sc)
                    front_fx.append(
                        _point_on_arrowhead_svg(
                            tip_pt, hn_scr, kind="arrow", sc=1.04 * fx_sc, t=u_t,
                            draw_amt=fx["draw_amt"], glow_color=fx["glow_color"],
                            head_scale=1.05 + 0.25 * fx["draw_amt"], show_rings=True,
                        )
                    )
                else:
                    ax, ay = geom["aim_vec"]
                    arrow_len = 160.0 * 1.06 * fx_sc
                    front_fx.append(
                        _museum_arrow_svg(hn_scr[0], hn_scr[1], geom["aim_deg"], arrow_len, sc=1.04 * fx_sc, glowing=(fx["draw_amt"] > 0.45), arrow_kind=fx.get("arrow_kind", "broadhead"), glow_color=fx.get("glow_color", "#f2d17c"))
                    )
            else:
                if v == "front":
                    fu = fx["flight_u"]
                    up_vec = (-fd * 0.22, -0.96)
                    dist = (30.0 + 320.0 * (fu ** 0.85)) * fx_sc
                    tip_pt = (hf_scr[0] + up_vec[0] * dist, hf_scr[1] + up_vec[1] * dist)
                    tail_pt = (hf_scr[0] + up_vec[0] * max(0.0, dist - 74.0 * fx_sc),
                               hf_scr[1] + up_vec[1] * max(0.0, dist - 74.0 * fx_sc))
                    fade = max(0.0, 1.0 - max(0.0, fu - 0.78) / 0.22)
                    front_fx.append(
                        shots.motion_smear(
                            cm._tapered_crescent_path([hf_scr, tail_pt, tip_pt], max_half_w=(10.0 + 8.0 * fu) * fx_sc),
                            color=fx["glow_color"], alpha=0.76 * fade, width=16.0 * fx_sc,
                            edge_color="#f7edd8", speed_streaks=True,
                        )
                    )
                    front_fx.append(
                        f'<g opacity="{fade:.3f}">'
                        + _point_on_arrowhead_svg(
                            tip_pt, tail_pt, kind="arrow", sc=1.04 * fx_sc, t=u_t,
                            draw_amt=0.9, glow_color=fx["glow_color"],
                            head_scale=1.0 + 1.15 * fu, show_rings=(fu < 0.6),
                        )
                        + "</g>"
                    )
                else:
                    front_fx.append(
                        _streaking_arrow_svg(
                            origin_pt=hf_scr, aim_vec=geom["aim_vec"], flight_u=fx["flight_u"],
                            sc=1.06 * fx_sc, glow_color=fx["glow_color"], travel_max=450.0, arrow_len=162.0,
                            arrow_kind=fx.get("arrow_kind", "broadhead"),
                        )
                    )

        if fx.get("released") and fx.get("dust_progress", -1.0) >= 0.0:
            front_fx.append(
                shots.step_dust(
                    eff_px - (0.0 if v == "front" else fd * 24.0 * fx_sc), float(gy),
                    direction=-fd, progress=fx["dust_progress"],
                    scale=1.15 * fx_sc, seed=13 if fd > 0 else 29,
                )
            )

    if fx.get("clash_pt") is not None:
        cp = fx["clash_pt"]
        front_fx.append(
            render_arrow_clash_sparks(
                cp[0], cp[1], t=fx.get("clash_t", u_t), sc=fx_sc,
                left_astra=fx.get("arrow_kind", "broadhead"),
                right_astra=fx.get("clash_astra", "agneyastra"),
                view=v, seed=int(fx.get("clash_seed", 42)),
            )
        )

    return dict(
        fig_svg=fig_svg,
        back_fx="".join(back_fx),
        front_fx="".join(front_fx),
        anchors=dict(hand_near=hn_scr, hand_far=hf_scr, head=head_scr, chest=chest_scr,
                     root_x=eff_px, ground_y=float(gy)),
    )


def archery_frame(move, phase, figure_kwargs=None, w=1280, h=720, facing=1, sc=0.38,
                  bg=None, ground=0.88, px=None, palette=None, boil=0, view="side", **move_kw):
    """Render a complete standalone SVG frame for any archery move in `MOVES` across
    `view='side'` (default, 100% backward compatible), `view='three_quarter'`, and `view='front'`."""
    if move not in MOVES:
        raise ValueError(f"Unknown archery move '{move}'. Valid moves: {sorted(MOVES)}")
    try:
        _ph = float(phase)
        phase = _ph if math.isfinite(_ph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5

    v = _norm_view(view)
    W, H = int(w), int(h)
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    gy = H * float(ground)

    if px is None:
        if v == "front":
            px = W * 0.50
        elif v == "three_quarter":
            px = W * (0.36 if facing > 0 else 0.64)
        else:
            px = W * (0.29 if facing > 0 else 0.71)

    pal = palette if palette is not None else _MOVE_DEFAULT_PALETTE.get(move, "dusk")
    bow_name = move_kw.pop("bow_name", None)
    arrow_kind = move_kw.pop("arrow_kind", None)
    state = MOVES[move](phase, facing=facing, view=v, **move_kw)
    if bow_name is not None:
        state["fx_spec"]["bow_name"] = bow_name
    if arrow_kind is not None:
        state["fx_spec"]["arrow_kind"] = arrow_kind
    res = render_archer(state, px, gy, sc=eff_sc, figure_kwargs=figure_kwargs, uid=_uid("af"), w=W, h=H, view=v)
    bg_svg = bg if bg is not None else cm.combat_backdrop(W, H, gy=gy, palette=pal)

    shake = 0.0
    imp_u = state["fx_spec"].get("impact_u", -1.0)
    if 0.0 <= imp_u <= 0.35:
        shake = 10.0 * res_k * (1.0 - imp_u / 0.35)

    inner = mb.DEFS + bg_svg + res["back_fx"] + res["fig_svg"] + res["front_fx"]
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.03, shake=shake, t=float(phase) * 12.0)
    return scene([], bg=inner, w=W, h=H, boil=boil)


USAGE_NOTES = """weapon_archery.py (v79.0.0 Ornate Celestial Archery, Elemental Astras & Cinematic Flight FX):
- 100% backward compatible with `MOVES`, `render_archer(...)`, and `archery_frame(...)` across `view="side"`, `"three_quarter"`, and `"front"`.
- 6 Named Ornate Celestial Bows (`CELESTIAL_BOWS`) with carved golden limb filigree vinework, bespoke collar crests, 3-petal lotus grip wraps, and taut/vibrating multi-harmonic bowstring waves (`vib_u` supported in `render_celestial_bow(...)` and live moves):
    1. `kodanda` (Rama) — royal sandalwood & temple-gold recurve limbs, carved lotus-scroll filigree, Surya-lotus grip wrap.
    2. `gandiva` (Arjuna) — Agni-forged radiant gold limbs, twin-wheel filigree crests & double-wheel riser medallion.
    3. `vijaya` (Karna) — Surya-gold & copper-bronze war bow, serrated sun-ray limb crests, 8-spoked solar medallion.
    4. `pinaka` (Shiva) — cosmic mountain-bronze & slate-silver limbs, mountain-ridge armor notches, waxing crescent & third-eye riser.
    5. `sharnga` (Vishnu) — horn-lacquer & burnished gold limbs, lotus-petal filigree bosses, Kaustubha diamond ruby riser.
    6. `pushpa_dhanush` (Kama) — jointed emerald sugarcane limbs, blooming lotus-bud tips, golden honeybee bowstring.
- 6 Distinct Elemental Arrowheads & Glow Trails (`CELESTIAL_ARROWS`, supported in side, 3/4, and front point-on views):
    * `agneyastra` (swept multi-tongue flame barb), `varunastra` (indigo-slate/jade wave trident-tip — ZERO cold cyan),
      `indrastra` (forked amber lightning barb), `nagastra` (emerald-gold flared cobra-head tip),
      `brahmastra` (radiant solar lotus tip), `vayavyastra` (aerodynamic wind-crescent tip),
      plus `broadhead`, `crescent`, `pashupata`, `narayanastra`, and `pushpa_bana`.
- Cinematic Flight Streaks & Dual-Archer Exchanges:
    * Feathered fletching motion-blur (`_fletching_motion_blur_svg`) and helical spiral slipstream wisps (`_spiral_slipstream_wisps_svg`) on streaking arrows & Astra launches.
    * Tip-to-tip spark bursts (`render_arrow_clash_sparks(cx, cy, t, sc, left_astra, right_astra, view, seed)`) or `fx_spec["clash_pt"]` for dual-archer arrow exchanges across `front`, `3/4`, and `side` views.
- Warm grainy Shin-chan crayon palette compliant (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan), NaN/Inf safe, and unique SVG IDs.
"""
