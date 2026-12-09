"""weapon_blunt_vajra.py — Heavy Gada (Mace) & Vajra (Thunderbolt) Divine Weapon Mastery.

Built on top of kit_v9.0.0_realistic_side_anatomy (`crayon_human`, `combat_motion`, `myth_regalia`,
`anim`, and `shots`).

Full multi-angle support across `view="front"`, `view="three_quarter"`, AND `view="side"` (default `"side"`
for 100% backward compatibility), 10.00/10 warm crayon palette compliance, and 0 duplicate SVG IDs.

5 Distinct Heavy-Mace & Thunderbolt Techniques (all working in front, 3/4, and side views):
  1. gada_shoulder_to_swing(phase) : Iconic Hanuman/Bhima pose with golden Gada resting on the
                                     shoulder (two-handed in front/3-4) -> coiled hip twist ->
                                     sweeping 180-deg horizontal battering swing with heavy golden
                                     motion smear & trailing wind/dust.
  2. gada_ground_smash(phase)      : Two-handed overhead Gada raise -> crushing vertical ground-smash
                                     with symmetrical ground-shatter fissure cracks & flying stone
                                     debris hurtling toward the viewer (front/3-4) or forward crater (side).
  3. gada_windmill_whirl(phase)    : Continuous overhead/body mace windmill whirl generating a
                                     swirling golden wind vortex, circular blur arc, and ground dust ring.
  4. vajra_thunder_strike(phase)   : Indra raising the diamond Vajra skyward -> jagged forked
                                     sky-to-ground lightning bolt striking the Vajra with electric
                                     blue-white corona, flash vignette, and ground scorch sparks.
  5. vajra_hurl(phase)             : Coiled athletic windup -> hurling the crackling Vajra forward
                                     (straight toward the viewer in front/3-4 with foreshortened
                                     plasma tunnel & radial crackling lightning tendrils; across-frame in side).

Public API:
  - MOVES: dict mapping move names to pose/state builder functions
  - blunt_frame(move, phase, figure_kwargs=None, w=1280, h=720, ..., view="side") -> complete SVG string
"""

import itertools
import math
import os
import sys

# Ensure the base kit directory is importable whether this file is run from the patch folder or merged into the kit.
_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_CANDIDATE_DIRS = [
    _HERE,
    os.path.abspath(os.path.join(_HERE, "..", "..", "kit_v9.0.0_realistic_side_anatomy")),
]
for _d in _CANDIDATE_DIRS:
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)

import anim
import combat_motion as cm
import crayon_human as ch
from crayon_human import Arm, Figure, scene
import shots

try:
    import myth_regalia as rg  # noqa: F401  (registers gada_kaumodaki, gada_spiked, etc.)
except Exception:
    rg = None
try:
    import myth_shakti as _msh  # noqa: F401  (registers base gada, vajra before v69 museum upgrade)
except Exception:
    _msh = None
try:
    import myth_devi as _mdv  # noqa: F401  (registers base khatvanga, mudgara before v69 museum upgrade)
except Exception:
    _mdv = None

_UID = itertools.count(1)
INK = "#1f1840"
GOLD = "#e0b44a"
GOLD_L = "#f2dfc0"
GOLD_D = "#9c6b1c"
CYAN_CORE = "#f7edd8"
CYAN_BRIGHT = "#9dbeb8"
CYAN_MID = "#6b939c"
CYAN_DEEP = "#6c8f9a"


def _uid(prefix="bv"):
    return f"{prefix}_{next(_UID)}"


def _fin(val, default=0.0):
    """Return finite float or safe default (NaN/Inf guard)."""
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _clamp(v, lo, hi):
    fv = _fin(v, lo)
    return lo if fv < lo else (hi if fv > hi else fv)


def _clamp01(u):
    fv = _fin(u, 0.0)
    return 0.0 if fv <= 0.0 else (1.0 if fv >= 1.0 else fv)


def _hash01(n, seed=1):
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _normalize_view(view):
    if view is None:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if vn in ("front", "frontal", "forward"):
        return "front"
    if vn in ("three_quarter", "3_4", "34", "tq", "threequarter"):
        return "three_quarter"
    return "side"


def _default_gada_weapon():
    return "gada_kaumodaki" if "gada_kaumodaki" in ch.PROPS else "gada"


# --------------------------------------------------------------------------- CHARACTER PRESETS
DEFAULT_GADA_HERO_SPEC = dict(
    gender="male",
    skin="tan",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#e29530",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.85,
    trim=GOLD,
    face="square",
)

DEFAULT_INDRA_SPEC = dict(
    gender="male",
    skin="fair",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#4b5a6c",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.65,
    trim=GOLD,
    face="oval",
)


# --------------------------------------------------------------------------- FRONT & 3/4 KINEMATICS HELPERS
def _spec_shoulder_w(spec, view="front", side="R", facing=1):
    """Compute exact shoulder half-width matching crayon_human.Figure._arms / _arms_tq."""
    gender = spec.get("gender", "male")
    build = float(spec.get("build", 1.0))
    muscle = float(spec.get("muscle", 0.0))
    gp = max(0.0, muscle)
    gn = max(0.0, -muscle)
    sw = (126.0 * build if gender == "female" else 148.0 * build) * (1.0 + 0.15 * gp - 0.13 * gn)
    if view == "three_quarter":
        sd = -1 if side == "L" else 1
        fd = 1 if facing >= 0 else -1
        is_far = (sd == fd)
        return (sw * (0.72 if is_far else 0.94)) - 6.0
    return sw - 8.0 if abs(sw - 148.0) > 1e-3 else 140.0


def _front_arm_joints(side, upper_deg, fore_deg, sw=158.0, ul=200.0, fl=198.0, dy=0.0):
    """Exact (Shoulder, Elbow, Wrist) design coordinates matching crayon_human.Arm.joints."""
    sd = -1 if side == "L" else 1
    sx, sy = 540.0 + sd * sw, 985.0 + dy
    ex = sx + sd * ul * math.sin(math.radians(upper_deg))
    ey = sy + ul * math.cos(math.radians(upper_deg))
    wx = ex + sd * fl * math.sin(math.radians(fore_deg))
    wy = ey + fl * math.cos(math.radians(fore_deg))
    return (sx, sy), (ex, ey), (wx, wy)


def _front_arm_ik(side, tx, ty, sw=158.0, ul=200.0, fl=198.0, elbow_out=1.0, dy=0.0):
    """Analytic 2-bone IK returning (upper_deg, fore_deg) in Arm convention so wrist hits (tx, ty)."""
    sd = -1 if side == "L" else 1
    sx, sy = 540.0 + sd * sw, 985.0 + dy
    vx = (tx - sx) * sd
    vy = ty - sy
    raw_d = math.hypot(vx, vy)
    min_d = abs(ul - fl) + 10.0
    max_d = ul + fl - 4.0
    d = _clamp(raw_d, min_d, max_d)
    if raw_d > 1e-4 and abs(d - raw_d) > 1e-4:
        vx *= d / raw_d
        vy *= d / raw_d
    base = math.atan2(vx, vy)
    cos_a = _clamp((ul * ul + d * d - fl * fl) / (2.0 * ul * d), -1.0, 1.0)
    alpha = math.acos(cos_a)
    u_rad = base + float(elbow_out) * alpha
    ex_l = ul * math.sin(u_rad)
    ey_l = ul * math.cos(u_rad)
    f_rad = math.atan2(vx - ex_l, vy - ey_l)
    return math.degrees(u_rad), math.degrees(f_rad)


def _front_weapon_tip(wrist, hold_angle_deg, length=265.0, hold_dx=0.0, hold_dy=0.0):
    """Weapon tip design coordinates for front/3-4 prop transform: translate(W+d) rotate(hold_angle)."""
    rad = math.radians(hold_angle_deg)
    return (
        wrist[0] + hold_dx + length * math.sin(rad),
        wrist[1] + hold_dy - length * math.cos(rad),
    )


def _build_front_legs(stance_w=14.0, knee_bend=4.0, shift_deg=0.0, left_lift=0.0, right_lift=0.0):
    """Joint-angle legs dict for crayon_human front/3-4 standing poses."""
    return {
        "L": {
            "thigh": float(stance_w - shift_deg),
            "shin": float(-knee_bend - shift_deg * 0.45),
            "lift": float(_clamp01(left_lift)),
        },
        "R": {
            "thigh": float(stance_w + shift_deg),
            "shin": float(-knee_bend + shift_deg * 0.45),
            "lift": float(_clamp01(right_lift)),
        },
    }


def _make_front_state(move, t, facing, view, phase_name, arms, legs, *,
                      dx=0.0, dy=0.0, tilt=0.0, lean=0.0, head_tilt=0.0,
                      squash_amt=0.0, expression="stern", mouth="stern",
                      brow_dy=3.0, gaze=None, eye_pop=None,
                      hair_sway=0.0, cloth_sway=0.0, pallu_sway=0.0,
                      neck_sway=0.0, jewel_sway=0.0,
                      weapon_side="R", weapon_hold_deg=0.0, weapon_len=265.0,
                      weapon_hold_dx=0.0, weapon_hold_dy=0.0,
                      weapon_tip_override=None, fx_spec=None):
    """Build a CombatState dict compatible with both side and front/3-4 renderers."""
    fd = 1 if facing >= 0 else -1
    sw_r = 158.0 if view == "front" else (114.0 if fd > 0 else 150.0)
    sw_l = 158.0 if view == "front" else (150.0 if fd > 0 else 114.0)

    w_near = (540.0 + 158.0, 1280.0)
    w_far = (540.0 - 158.0, 1280.0)
    for a in arms:
        a_side = "R" if a.sd > 0 else "L"
        sw_a = sw_r if a_side == "R" else sw_l
        _, _, wpt = _front_arm_joints(a_side, a.upper, a.fore, sw=sw_a, ul=a.ul, fl=a.fl, dy=a.dy)
        if a_side == weapon_side:
            w_near = wpt
        else:
            w_far = wpt

    tip = (
        weapon_tip_override
        if weapon_tip_override is not None
        else _front_weapon_tip(w_near, weapon_hold_deg, length=weapon_len,
                               hold_dx=weapon_hold_dx, hold_dy=weapon_hold_dy)
    )
    sq_x = 1.0 - float(squash_amt)
    sq_y = 1.0 + float(squash_amt)

    return dict(
        move=move,
        t=float(t),
        facing=fd,
        view=view,
        phase_name=phase_name,
        arms=arms,
        legs=legs,
        dx=float(dx),
        dy=float(dy),
        tilt=float(tilt),
        lean=float(lean),
        head_tilt=float(head_tilt),
        squash_x=sq_x,
        squash_y=sq_y,
        expression=expression,
        mouth=mouth,
        brow_dy=float(brow_dy),
        gaze=gaze,
        eye_pop=eye_pop,
        hair_sway=float(hair_sway),
        cloth_sway=float(cloth_sway),
        pallu_sway=float(pallu_sway),
        neck_sway=float(neck_sway),
        jewel_sway=float(jewel_sway),
        weapon_side=weapon_side,
        weapon_hold_deg=float(weapon_hold_deg),
        weapon_len=float(weapon_len),
        weapon_tip_design=tip,
        hand_near_design=w_near,
        hand_far_design=w_far,
        fx_spec=dict(fx_spec or {}),
    )


def _render_front_or_tq_fighter(state, px, gy, sc=0.38, fighter_spec=None, uid="bvf",
                                w=1280, h=720, include_speed_lines=True):
    """Instantiate, place, wrap, and compute exact screen anchors + base FX for front / 3-4 fighters."""
    spec = dict(DEFAULT_GADA_HERO_SPEC)
    if fighter_spec:
        spec.update(fighter_spec)

    view = state.get("view", "front")
    fd = state["facing"]
    eff_px = float(px) + state["dx"] * sc
    base_py = float(gy) - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * sc
    eff_py = base_py + state["dy"] * sc

    fig_kw = dict(spec)
    fig_kw.update(
        pose="stand",
        view=view,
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

    # Recompute exact arm wrist & weapon tip anchors using this fighter's actual shoulder width
    w_side = state.get("weapon_side", "R")
    w_near_d = state["hand_near_design"]
    w_far_d = state["hand_far_design"]
    for a in state["arms"]:
        a_side = "R" if a.sd > 0 else "L"
        sw_a = _spec_shoulder_w(spec, view=view, side=a_side, facing=fd)
        _, _, wpt = _front_arm_joints(a_side, a.upper, a.fore, sw=sw_a, ul=a.ul, fl=a.fl, dy=a.dy)
        if a_side == w_side:
            w_near_d = wpt
        else:
            w_far_d = wpt

    tip_d = _front_weapon_tip(
        w_near_d, state.get("weapon_hold_deg", 0.0), length=state.get("weapon_len", 265.0),
    )

    def _to_scr(pt, upper=True):
        return cm.design_to_screen(
            pt, eff_px, eff_py, sc, float(gy),
            tilt_deg=state["tilt"], lean_deg=state["lean"],
            sx=state["squash_x"], sy=state["squash_y"], upper_body=upper,
        )

    tip_scr = _to_scr(tip_d, upper=True)
    hn_scr = _to_scr(w_near_d, upper=True)
    hf_scr = _to_scr(w_far_d, upper=True)
    chest_scr = _to_scr((540.0, 1060.0), upper=True)
    head_scr = _to_scr((540.0, 745.0), upper=True)

    legs_d = state.get("legs") or {}
    l_leg = legs_d.get("L", {})
    r_leg = legs_d.get("R", {})
    l_foot_x = eff_px - (62.0 + 290.0 * math.sin(math.radians(l_leg.get("thigh", 10.0)))
                         + 250.0 * math.sin(math.radians(l_leg.get("shin", -4.0)))) * sc
    r_foot_x = eff_px + (62.0 + 290.0 * math.sin(math.radians(r_leg.get("thigh", 10.0)))
                         + 250.0 * math.sin(math.radians(r_leg.get("shin", -4.0)))) * sc

    anchors = dict(
        weapon_tip=tip_scr,
        hand_near=hn_scr,
        hand_far=hf_scr,
        chest=chest_scr,
        head=head_scr,
        front_foot=(r_foot_x, float(gy)),
        back_foot=(l_foot_x, float(gy)),
        root_x=eff_px,
        ground_y=float(gy),
    )

    back_fx = []
    front_fx = []
    fx = state.get("fx_spec", {})
    fx_sc = sc / 0.38

    back_fx.append(
        f'<ellipse cx="{eff_px:.1f}" cy="{gy + 4:.1f}" rx="{118.0 * fx_sc:.1f}" ry="{18.0 * fx_sc:.1f}" '
        f'fill="#1e1218" opacity="0.30"/>'
    )

    if include_speed_lines and fx.get("speed_lines_intensity", 0.0) > 0.02:
        sl_cx = fx.get("speed_lines_cx", tip_scr[0])
        sl_cy = fx.get("speed_lines_cy", tip_scr[1])
        back_fx.append(
            shots.speed_lines(
                w=w, h=h,
                mode=fx.get("speed_lines_mode", "radial"),
                intensity=fx["speed_lines_intensity"],
                t=state["t"],
                cx=sl_cx, cy=sl_cy,
                direction=fd, seed=13 if fd > 0 else 29,
            )
        )

    smear_pts = fx.get("smear_pts")
    if smear_pts and fx.get("smear_alpha", 0.0) > 0.02:
        scr_pts = []
        for tip_j, tilt_j, dx_j, dy_j in smear_pts:
            px_j = float(px) + dx_j * sc
            py_j = base_py + dy_j * sc
            scr_pts.append(
                cm.design_to_screen(
                    tip_j, px_j, py_j, sc, float(gy),
                    tilt_deg=tilt_j, lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True,
                )
            )
        scr_pts[-1] = tip_scr
        crescent_d = cm._tapered_crescent_path(scr_pts, max_half_w=fx.get("smear_half_w", 28.0) * fx_sc)
        front_fx.append(
            shots.motion_smear(
                crescent_d,
                color=fx.get("smear_color", "#f1c864"),
                alpha=fx["smear_alpha"],
                width=fx.get("smear_half_w", 28.0) * 1.45 * fx_sc,
                edge_color=fx.get("smear_edge", "#f7edd8"),
                speed_streaks=True,
            )
        )

    if fx.get("dust_foot") and fx.get("dust_progress", -1.0) >= 0.0:
        dp = fx["dust_progress"]
        front_fx.append(
            shots.step_dust(r_foot_x, float(gy), direction=1, progress=dp, scale=1.25 * fx_sc, seed=11)
        )
        front_fx.append(
            shots.step_dust(l_foot_x, float(gy), direction=-1, progress=dp, scale=1.25 * fx_sc, seed=23)
        )

    return dict(
        fig_svg=fig_svg,
        back_fx="".join(back_fx),
        front_fx="".join(front_fx),
        anchors=anchors,
    )


# --------------------------------------------------------------------------- BACKDROPS
def storm_backdrop(w=1280, h=720, gy=None, flash_amt=0.0):
    """Dramatic celestial thundercloud battlefield backdrop for Indra's Vajra techniques (with 80px overscan)."""
    gy = float(gy if gy is not None else h * 0.89)
    hy = gy - h * 0.06
    ov = 80.0
    gid_sky = _uid("stsky")
    gid_glow = _uid("stglw")
    gid_gnd = _uid("stgnd")
    fl = _clamp01(flash_amt)

    sky_top = "#221a42" if fl < 0.35 else "#32284e"
    sky_mid = "#362d54" if fl < 0.35 else "#526474"
    sky_low = "#485b6e" if fl < 0.35 else "#6e919a"

    clouds = []
    cloud_specs = [
        (0.08, 0.09, 220, 68, "#2a2248"),
        (0.30, 0.06, 260, 76, "#2d2044"),
        (0.55, 0.08, 280, 82, "#282046"),
        (0.80, 0.07, 250, 74, "#2f2448"),
        (0.96, 0.11, 200, 64, "#261e44"),
        (0.20, 0.14, 185, 48, "#352d52"),
        (0.70, 0.13, 210, 52, "#33294d"),
    ]
    res_k = h / 720.0
    for cx_f, cy_f, rx, ry, col in cloud_specs:
        clouds.append(
            f'<ellipse cx="{w * cx_f:.1f}" cy="{h * cy_f:.1f}" rx="{rx * res_k:.1f}" ry="{ry * res_k:.1f}" '
            f'fill="{col}" opacity="0.90"/>'
        )
        if fl > 0.05:
            clouds.append(
                f'<ellipse cx="{w * cx_f:.1f}" cy="{h * cy_f + ry * 0.38 * res_k:.1f}" '
                f'rx="{rx * 0.84 * res_k:.1f}" ry="{ry * 0.32 * res_k:.1f}" '
                f'fill="#9dbeb8" opacity="{0.32 * fl:.3f}"/>'
            )

    return (
        f'<defs>'
        f'<linearGradient id="{gid_sky}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="56%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_low}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_glow}" cx="54%" cy="38%" r="55%">'
        f'<stop offset="0%" stop-color="#9abbb6" stop-opacity="{0.22 + 0.44 * fl:.3f}"/>'
        f'<stop offset="55%" stop-color="#648894" stop-opacity="{0.10 + 0.18 * fl:.3f}"/>'
        f'<stop offset="100%" stop-color="#1f1840" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_gnd}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#3e425c"/>'
        f'<stop offset="100%" stop-color="#1e2030"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_sky})"/>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_glow})"/>'
        + "".join(clouds)
        + f'<path d="M{-ov} {hy:.1f} Q{w*0.18:.1f} {hy - h*0.16:.1f} {w*0.36:.1f} {hy - h*0.04:.1f} '
        f'Q{w*0.56:.1f} {hy - h*0.19:.1f} {w*0.76:.1f} {hy - h*0.05:.1f} '
        f'Q{w*0.90:.1f} {hy - h*0.14:.1f} {w + ov} {hy - h*0.03:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" '
        f'fill="#2f2648" opacity="0.86"/>'
        f'<path d="M{-ov} {hy + h*0.02:.1f} Q{w*0.26:.1f} {hy - h*0.07:.1f} {w*0.52:.1f} {hy + h*0.01:.1f} '
        f'Q{w*0.78:.1f} {hy - h*0.08:.1f} {w + ov} {hy:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" '
        f'fill="#3a3454" opacity="0.90"/>'
        f'<rect x="{-ov}" y="{hy + h*0.02:.1f}" width="{w + 2 * ov}" height="{h - hy + ov:.1f}" fill="url(#{gid_gnd})"/>'
        f'<line x1="{-ov}" y1="{hy + h*0.02:.1f}" x2="{w + ov}" y2="{hy + h*0.02:.1f}" stroke="#121628" stroke-width="3" opacity="0.72"/>'
        f'<ellipse cx="{w*0.5:.1f}" cy="{gy + 8:.1f}" rx="{w*0.44:.1f}" ry="{h*0.032:.1f}" fill="#0c0e1c" opacity="0.34"/>'
    )


# --------------------------------------------------------------------------- CUSTOM FX HELPERS
def _wind_ribbons_svg(pts_list, color="#f3e1be", accent="#f0c462", alpha=0.78, scale=1.0):
    """Sweeping anime wind ribbons & air-shear streaks for heavy Gada swings."""
    if not pts_list or alpha <= 0.02:
        return ""
    sc = float(scale)
    parts = [f'<g class="fx-wind-ribbons" opacity="{_clamp01(alpha):.3f}" pointer-events="none">']
    for idx, pts in enumerate(pts_list):
        if len(pts) < 2:
            continue
        d = cm._tapered_crescent_path(pts, max_half_w=(9.5 - idx * 1.6) * sc)
        col = color if idx % 2 == 0 else accent
        parts.append(f'<path d="{d}" fill="{col}" fill-opacity="{0.86 - idx * 0.12:.2f}" stroke="none"/>')
        seg = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{x:.1f} {y:.1f}" for x, y in pts[1:])
        parts.append(
            f'<path d="{seg}" fill="none" stroke="#f7edd8" stroke-width="{max(1.3, (2.5 - idx * 0.35) * sc):.1f}" '
            f'stroke-opacity="0.68" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _vortex_helix_svg(cx, cy_top, gy, phase, scale=1.0, layer="front"):
    """2.5D split swirling golden wind vortex wrapping around a whirling Gada warrior."""
    sc = float(scale)
    is_front = (layer == "front")
    parts = [f'<g class="fx-gada-vortex-{layer}" pointer-events="none">']
    bands = [
        (0.10, 178.0, 28.0, 13.5, "#f1c868", 0.78),
        (0.32, 158.0, 26.0, 12.0, "#f2dfc0", 0.74),
        (0.54, 146.0, 24.0, 11.0, "#ecb446", 0.72),
        (0.76, 166.0, 28.0, 12.5, "#f2d48c", 0.78),
        (0.92, 184.0, 30.0, 10.5, "#f0c258", 0.68),
    ]
    h_span = max(80.0, gy - cy_top)
    for b_idx, (frac, rx0, ry0, sw0, col, op0) in enumerate(bands):
        scroll = (frac - phase * 0.85) % 1.0
        y_c = cy_top + scroll * h_span
        rx = (rx0 + 24.0 * math.sin(phase * 2.0 * math.pi + b_idx * 1.3)) * sc
        ry = ry0 * sc
        sw = sw0 * sc
        edge_fade = math.sin(math.pi * _clamp(scroll, 0.04, 0.96))
        op = op0 * (0.48 + 0.52 * edge_fade) * (0.88 if is_front else 0.58)

        a_start = (0.06 * math.pi) if is_front else (1.06 * math.pi)
        a_end = (0.94 * math.pi) if is_front else (1.94 * math.pi)
        tilt_y = -16.0 * sc if is_front else 16.0 * sc
        pts = []
        n_seg = 12
        for j in range(n_seg):
            u = j / float(n_seg - 1)
            ang = a_start + (a_end - a_start) * u
            px = cx + rx * math.cos(ang)
            py = y_c + ry * math.sin(ang) + tilt_y * (u - 0.5)
            pts.append((px, py))

        d_cres = cm._tapered_crescent_path(pts, max_half_w=sw * 0.66)
        parts.append(f'<path d="{d_cres}" fill="{col}" fill-opacity="{op:.3f}" stroke="none"/>')
        if is_front:
            line_d = f"M{pts[1][0]:.1f} {pts[1][1]:.1f}" + "".join(f" L{x:.1f} {y:.1f}" for x, y in pts[2:-1])
            parts.append(
                f'<path d="{line_d}" fill="none" stroke="#f7edd8" stroke-width="{max(1.3, 2.4 * sc):.1f}" '
                f'stroke-opacity="{op * 0.78:.3f}" stroke-linecap="round"/>'
            )
    parts.append("</g>")
    return "".join(parts)


def _ground_dust_ring_svg(cx, gy, phase, scale=1.0):
    """Swirling elliptical ground dust ring & orbiting dust puffs for Gada Windmill Whirl."""
    sc = float(scale)
    parts = ['<g class="fx-ground-dust-ring" pointer-events="none">']
    for k, (rx, ry, sw, col, op, dash) in enumerate([
        (185.0, 33.0, 9.5, "#e8cfa4", 0.66, "68 24 38 20"),
        (148.0, 25.0, 7.0, "#f2dfbc", 0.72, "52 18 28 16"),
        (220.0, 39.0, 5.5, "#c8a372", 0.52, "44 26 24 22"),
    ]):
        off = -phase * 280.0 * (1.0 if k % 2 == 0 else -0.8)
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{gy + 2.0 * sc:.1f}" rx="{rx * sc:.1f}" ry="{ry * sc:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw * sc:.1f}" stroke-opacity="{op:.2f}" '
            f'stroke-dasharray="{dash}" stroke-dashoffset="{off:.1f}" stroke-linecap="round"/>'
        )
    for i in range(8):
        ang = (2.0 * math.pi * i) / 8.0 + phase * 2.0 * math.pi
        px = cx + math.cos(ang) * 170.0 * sc
        py = gy + math.sin(ang) * 29.0 * sc - 4.0 * sc
        r_p = (13.5 + 7.5 * ((i % 3) / 2.0)) * sc * (0.78 + 0.28 * (0.5 + 0.5 * math.sin(ang)))
        op_p = 0.45 + 0.34 * (0.5 + 0.5 * math.sin(ang))
        parts.append(
            f'<g opacity="{op_p:.2f}">'
            f'<ellipse cx="{px:.1f}" cy="{py + 3.0 * sc:.1f}" rx="{r_p * 1.38:.1f}" ry="{r_p * 0.80:.1f}" '
            f'fill="#bfa074" stroke="none"/>'
            f'<ellipse cx="{px - 2.0 * sc:.1f}" cy="{py:.1f}" rx="{r_p * 1.18:.1f}" ry="{r_p * 0.70:.1f}" '
            f'fill="#f2dfc0" stroke="#7c5d3f" stroke-width="{max(1.2, 2.0 * sc):.1f}"/>'
            f'</g>'
        )
    parts.append("</g>")
    return "".join(parts)


def _front_ground_shatter_svg(cx, gy, progress, scale=1.0, symmetrical=True, seed=31):
    """Symmetrical perspective ground-shatter fissure cracks & flying stone debris toward the viewer!"""
    u = _clamp01(progress)
    if u <= 0.01:
        return ""
    sc = float(scale)
    grow = _clamp01(u / 0.24)
    fade = 1.0 - 0.26 * _clamp01((u - 0.72) / 0.28)
    gid = _uid("gshat")

    parts = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="48%" r="52%">'
        f'<stop offset="0%" stop-color="#f2dfc0" stop-opacity="{0.76 * fade:.3f}"/>'
        f'<stop offset="30%" stop-color="#ecb446" stop-opacity="{0.56 * fade:.3f}"/>'
        f'<stop offset="66%" stop-color="#4a3832" stop-opacity="{0.48 * fade:.3f}"/>'
        f'<stop offset="100%" stop-color="#2d2138" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<g class="fx-ground-shatter" pointer-events="none">'
    ]

    # Impact crater glow & concentric perspective shockwave rings
    ring_rx = (110.0 + 215.0 * grow) * sc
    ring_ry = (22.0 + 46.0 * grow) * sc
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{gy + 8.0 * sc:.1f}" rx="{ring_rx:.1f}" ry="{ring_ry:.1f}" fill="url(#{gid})"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy + 8.0 * sc:.1f}" rx="{ring_rx * 0.78:.1f}" ry="{ring_ry * 0.74:.1f}" '
        f'fill="none" stroke="#f1c864" stroke-width="{4.5 * sc:.1f}" stroke-opacity="{0.84 * fade:.3f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy + 8.0 * sc:.1f}" rx="{ring_rx * 1.18:.1f}" ry="{ring_ry * 1.12:.1f}" '
        f'fill="none" stroke="#f2dfc0" stroke-width="{2.8 * sc:.1f}" stroke-opacity="{0.64 * fade * (1.0 - 0.45 * u):.3f}" '
        f'stroke-dasharray="38 18 24 14"/>'
    )

    # Symmetrical perspective fissure cracks radiating left, right, and FORWARD toward the viewer!
    if symmetrical:
        crack_specs = [
            # (dx_f, dy_f_down, half_w_root, half_w_tip)
            (-365.0,  22.0, 9.5,  2.5),
            ( 365.0,  22.0, 9.5,  2.5),
            (-315.0,  72.0, 12.0, 3.8),
            ( 315.0,  72.0, 12.0, 3.8),
            (-195.0, 118.0, 14.5, 5.2),
            ( 195.0, 118.0, 14.5, 5.2),
            (   0.0, 132.0, 16.5, 6.5),
        ]
    else:
        crack_specs = [
            (-235.0,  20.0, 8.5,  2.2),
            ( 355.0,  30.0, 11.5, 3.4),
            (-205.0,  68.0, 10.5, 3.2),
            ( 295.0,  86.0, 13.5, 4.8),
            ( 110.0, 115.0, 14.5, 5.4),
        ]

    for c_idx, (dx_f, dy_f, hw0, hw1) in enumerate(crack_specs):
        pts = [(cx, gy + 4.0 * sc)]
        for s_i in range(1, 5):
            f_s = s_i / 5.0
            jx = (_hash01(c_idx * 17 + s_i * 7, seed) - 0.5) * 32.0 * sc * grow
            jy = (_hash01(c_idx * 19 + s_i * 11, seed + 5) - 0.5) * 14.0 * sc * grow
            pts.append((cx + dx_f * f_s * grow * sc + jx, gy + 4.0 * sc + dy_f * f_s * grow * sc + jy))
        pts.append((cx + dx_f * grow * sc, gy + 4.0 * sc + dy_f * grow * sc))

        # Build bold filled tapered chasm polygon so fissures read unmistakably at any resolution!
        left_edge = []
        right_edge = []
        n_p = len(pts)
        for j in range(n_p):
            fj = j / float(n_p - 1)
            hw = (hw0 * (1.0 - fj) + hw1 * fj) * sc
            p_prev = pts[max(0, j - 1)]
            p_next = pts[min(n_p - 1, j + 1)]
            tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            left_edge.append((pts[j][0] + nx * hw, pts[j][1] + ny * hw))
            right_edge.append((pts[j][0] - nx * hw, pts[j][1] - ny * hw))
        poly_pts = left_edge + list(reversed(right_edge))
        d_chasm = f"M{poly_pts[0][0]:.1f} {poly_pts[0][1]:.1f}" + "".join(f" L{x:.1f} {y:.1f}" for x, y in poly_pts[1:]) + " Z"
        d_core = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{x:.1f} {y:.1f}" for x, y in pts[1:])

        parts.append(
            f'<path d="{d_chasm}" fill="{INK}" fill-opacity="{0.94 * fade:.3f}" stroke="#4a3832" stroke-width="{2.2 * sc:.1f}"/>'
            f'<path d="{d_core}" fill="none" stroke="#e29534" stroke-width="{hw0 * 0.52 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.92 * fade:.3f}"/>'
            f'<path d="{d_core}" fill="none" stroke="#f2dfc0" stroke-width="{hw0 * 0.24 * sc:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.96 * fade:.3f}"/>'
        )
        # Branching secondary earth fracture off midpoint
        mx, my = pts[2]
        side_s = -1.0 if dx_f < 0 else (1.0 if dx_f > 0 else (1.0 if c_idx % 2 == 0 else -1.0))
        bx = mx + side_s * (58.0 + 36.0 * _hash01(c_idx, seed + 9)) * grow * sc
        by = my + (24.0 + 30.0 * _hash01(c_idx + 3, seed + 13)) * grow * sc
        parts.append(
            f'<path d="M{mx:.1f} {my:.1f} L{(mx+bx)*0.5:.1f} {(my+by)*0.5 + 5*sc:.1f} L{bx:.1f} {by:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{hw0 * 0.62 * sc:.1f}" stroke-linecap="round" opacity="{0.88 * fade:.3f}"/>'
            f'<path d="M{mx:.1f} {my:.1f} L{(mx+bx)*0.5:.1f} {(my+by)*0.5 + 5*sc:.1f} L{bx:.1f} {by:.1f}" '
            f'fill="none" stroke="#f1c864" stroke-width="{hw0 * 0.22 * sc:.1f}" stroke-linecap="round" opacity="{0.82 * fade:.3f}"/>'
        )

    # Bold faceted sandstone debris chunks hurtling outward AND zooming toward the viewer!
    debris_specs = [
        # (dir_x, arc_h, forward_z, base_r, rot_speed)
        (-1.18, 255.0, 1.15, 22.0, -240.0),
        ( 1.18, 255.0, 1.15, 22.0,  240.0),
        (-0.82, 310.0, 1.45, 25.0, -310.0),
        ( 0.82, 310.0, 1.45, 25.0,  310.0),
        (-0.46, 205.0, 1.85, 29.0, -190.0),
        ( 0.46, 205.0, 1.85, 29.0,  190.0),
        (-1.48, 165.0, 0.85, 19.0, -360.0),
        ( 1.48, 165.0, 0.85, 19.0,  360.0),
        (-1.05, 118.0, 1.55, 23.0, -280.0),
        ( 1.05, 118.0, 1.55, 23.0,  280.0),
        (-0.26, 340.0, 1.05, 17.0, -420.0),
        ( 0.26, 340.0, 1.05, 17.0,  420.0),
    ]
    rock_cols = ("#8c7058", "#6e5546", "#b39474", "#7a5e4b")
    for idx, (dir_x, arc_h, fwd_z, base_r, rot_spd) in enumerate(debris_specs):
        t_f = _clamp01(u * 1.12)
        rx_pos = cx + dir_x * (48.0 + 275.0 * t_f) * sc
        ry_pos = gy - math.sin(math.pi * min(0.95, t_f * 0.90)) * arc_h * sc + fwd_z * 68.0 * (t_f ** 1.25) * sc
        r_now = base_r * (0.62 + 1.08 * fwd_z * t_f) * sc
        rot = rot_spd * t_f + idx * 37.0
        op_r = _clamp01((1.0 - max(0.0, t_f - 0.80) / 0.20) * 0.98)
        col_main = rock_cols[idx % len(rock_cols)]
        tx_back = rx_pos - dir_x * 46.0 * sc * (0.45 + 0.55 * t_f)
        ty_back = ry_pos + (24.0 - 44.0 * (1.0 - t_f)) * sc
        parts.append(
            f'<line x1="{tx_back:.1f}" y1="{ty_back:.1f}" x2="{rx_pos:.1f}" y2="{ry_pos:.1f}" '
            f'stroke="#f0dec0" stroke-width="{max(2.4, r_now * 0.36):.1f}" stroke-linecap="round" '
            f'opacity="{0.56 * op_r:.3f}"/>'
        )
        poly = (
            f"M{-r_now * 0.98:.1f} {-r_now * 0.26:.1f} "
            f"L{-r_now * 0.30:.1f} {-r_now * 0.94:.1f} "
            f"L{r_now * 0.74:.1f} {-r_now * 0.68:.1f} "
            f"L{r_now * 1.04:.1f} {r_now * 0.20:.1f} "
            f"L{r_now * 0.36:.1f} {r_now * 0.90:.1f} "
            f"L{-r_now * 0.70:.1f} {r_now * 0.66:.1f} Z"
        )
        hl_poly = (
            f"M{-r_now * 0.78:.1f} {-r_now * 0.22:.1f} "
            f"L{-r_now * 0.24:.1f} {-r_now * 0.78:.1f} "
            f"L{r_now * 0.56:.1f} {-r_now * 0.54:.1f} "
            f"L{r_now * 0.12:.1f} {-r_now * 0.04:.1f} Z"
        )
        parts.append(
            f'<g transform="translate({rx_pos:.1f} {ry_pos:.1f}) rotate({rot:.1f})" opacity="{op_r:.3f}">'
            f'<path d="{poly}" fill="{col_main}" stroke="{INK}" stroke-width="{max(2.4, 3.6 * sc):.1f}" stroke-linejoin="round"/>'
            f'<path d="{hl_poly}" fill="#d9bc94" stroke="none" opacity="0.72"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def _front_horizontal_sweep_svg(cx, cy, u_sweep, facing=1, scale=1.0,
                                smear_color="#f1c864", smear_edge="#f7edd8", tip_scr=None):
    """Sweeping 2.5D horizontal foreshortened golden crescent smear anchored directly to the swinging Gada head!"""
    su = _clamp01(u_sweep)
    if su <= 0.01 or su >= 0.99:
        return ""
    sc = float(scale)
    fd = 1 if facing >= 0 else -1
    alpha = 0.92 * math.sin(math.pi * su)
    if alpha <= 0.02:
        return ""

    a_head = math.pi * (0.14 + 0.80 * su)
    a_tail = max(0.02 * math.pi, a_head - 0.66 * math.pi)
    rx = 285.0 * sc
    ry = 64.0 * sc

    pts = []
    n_seg = 14
    for j in range(n_seg):
        f = j / float(n_seg - 1)
        ang = a_tail + (a_head - a_tail) * f
        px = cx + fd * rx * math.cos(ang)
        py = cy + ry * math.sin(ang) - 18.0 * sc * math.cos(ang)
        pts.append((px, py))

    # Smoothly anchor the leading crescent tip directly onto the actual screen-space Gada head!
    if tip_scr is not None:
        dx_t = tip_scr[0] - pts[-1][0]
        dy_t = tip_scr[1] - pts[-1][1]
        pts = [(x + dx_t * ((j / float(n_seg - 1)) ** 1.4), y + dy_t * ((j / float(n_seg - 1)) ** 1.4))
               for j, (x, y) in enumerate(pts)]

    d_cres = cm._tapered_crescent_path(pts, max_half_w=46.0 * sc)
    parts = [
        shots.motion_smear(
            d_cres,
            color=smear_color,
            alpha=alpha,
            width=52.0 * sc,
            edge_color=smear_edge,
            speed_streaks=True,
        )
    ]
    ribbon_sets = [
        [(x, y - 34.0 * sc) for x, y in pts[2:]],
        [(x, y + 32.0 * sc) for x, y in pts[1:-1]],
    ]
    parts.append(_wind_ribbons_svg(ribbon_sets, color="#f4e4c2", accent="#eebc4e", alpha=alpha * 0.90, scale=sc))
    return "".join(parts)


def _jagged_bolt_points(x0, y0, x1, y1, segments=11, jitter=26.0, seed=1):
    """Generate deterministic jagged lightning polyline points from (x0, y0) to (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / dist, dx / dist
    pts = [(x0, y0)]
    for i in range(1, segments):
        u = i / float(segments)
        env = math.sin(math.pi * u)
        r = (_hash01(i * 13 + 7, seed) - 0.5) * 2.0
        off = r * jitter * env
        pts.append((x0 + dx * u + nx * off, y0 + dy * u + ny * off))
    pts.append((x1, y1))
    return pts


def _bolt_svg(pts, core_w=5.5, glow_w=18.0, outer_w=34.0, alpha=1.0,
              core_col="#f7edd8", mid_col="#89b0ae", outer_col="#6f949c"):
    """Multi-layered crisp electric lightning bolt (outer blue glow -> cyan halo -> pure white core)."""
    if len(pts) < 2 or alpha <= 0.02:
        return ""
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f" L{x:.1f} {y:.1f}" for x, y in pts[1:])
    op = _clamp01(alpha)
    return (
        f'<g opacity="{op:.3f}" pointer-events="none" stroke-linecap="round" stroke-linejoin="round" fill="none">'
        f'<path d="{d}" stroke="{outer_col}" stroke-width="{outer_w:.1f}" stroke-opacity="0.36"/>'
        f'<path d="{d}" stroke="{mid_col}" stroke-width="{glow_w:.1f}" stroke-opacity="0.76"/>'
        f'<path d="{d}" stroke="{core_col}" stroke-width="{core_w:.1f}" stroke-opacity="0.99"/>'
        f'</g>'
    )


def _electric_corona_svg(cx, cy, radius, intensity, phase, scale=1.0, seed=11):
    """Pulsing electric blue-white corona aura + jagged plasma arcs around the Vajra."""
    inten = _clamp01(intensity)
    if inten <= 0.02:
        return ""
    sc = float(scale)
    r = float(radius) * sc
    gid = _uid("vcor")
    tick = int(math.floor(phase * 24.0))
    parts = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{0.96 * inten:.3f}"/>'
        f'<stop offset="30%" stop-color="#9fc0ba" stop-opacity="{0.78 * inten:.3f}"/>'
        f'<stop offset="65%" stop-color="#6a909a" stop-opacity="{0.38 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="#54707c" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<g class="fx-vajra-corona" pointer-events="none">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.48:.1f}" fill="url(#{gid})"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.42:.1f}" fill="#f7edd8" opacity="{0.90 * inten:.3f}"/>'
    ]
    n_arcs = 6
    for i in range(n_arcs):
        ang = (2.0 * math.pi * i) / n_arcs + (_hash01(i + tick * 7, seed) - 0.5) * 0.55
        reach = r * (0.85 + 0.58 * _hash01(i * 3 + tick, seed + 3))
        x1 = cx + math.cos(ang) * reach
        y1 = cy + math.sin(ang) * reach
        pts = _jagged_bolt_points(cx, cy, x1, y1, segments=5, jitter=11.0 * sc, seed=seed + i * 19 + tick)
        parts.append(
            _bolt_svg(pts, core_w=2.4 * sc, glow_w=7.5 * sc, outer_w=14.0 * sc, alpha=0.92 * inten)
        )
    parts.append("</g>")
    return "".join(parts)


def _flash_vignette_svg(w, h, cx, cy, intensity):
    """Dramatic storm flash vignette: blinding cyan-white core wash + high-contrast dark storm edges."""
    inten = _clamp01(intensity)
    if inten <= 0.02:
        return ""
    gid_f = _uid("vfl")
    gid_v = _uid("vvg")
    fx_p = _clamp(cx / max(1.0, w) * 100.0, 15.0, 85.0)
    fy_p = _clamp(cy / max(1.0, h) * 100.0, 10.0, 70.0)
    return (
        f'<defs>'
        f'<radialGradient id="{gid_f}" cx="{fx_p:.1f}%" cy="{fy_p:.1f}%" r="56%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{0.46 * inten:.3f}"/>'
        f'<stop offset="34%" stop-color="#89b0ae" stop-opacity="{0.24 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="#5c7a86" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_v}" cx="50%" cy="48%" r="72%">'
        f'<stop offset="48%" stop-color="#221638" stop-opacity="0"/>'
        f'<stop offset="82%" stop-color="#060a1e" stop-opacity="{0.42 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="#1f1840" stop-opacity="{0.74 * inten:.3f}"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<g class="fx-flash-vignette" pointer-events="none">'
        f'<rect x="-80" y="-80" width="{w + 160}" height="{h + 160}" fill="url(#{gid_f})"/>'
        f'<rect x="-80" y="-80" width="{w + 160}" height="{h + 160}" fill="url(#{gid_v})"/>'
        f'</g>'
    )


def _ground_scorch_sparks_svg(cx, gy, intensity, phase, scale=1.0, seed=17):
    """Glowing charred scorch ring, jagged earth cracks, and leaping electric sparks at ground level."""
    inten = _clamp01(intensity)
    if inten <= 0.02:
        return ""
    sc = float(scale)
    tick = int(math.floor(phase * 20.0))
    gid = _uid("gscr")
    parts = [
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{0.88 * inten:.3f}"/>'
        f'<stop offset="35%" stop-color="#86adac" stop-opacity="{0.64 * inten:.3f}"/>'
        f'<stop offset="70%" stop-color="#2e2446" stop-opacity="{0.55 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="#0e1224" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<g class="fx-ground-scorch" pointer-events="none">'
        f'<ellipse cx="{cx:.1f}" cy="{gy + 2.0 * sc:.1f}" rx="{205.0 * sc:.1f}" ry="{33.0 * sc:.1f}" fill="url(#{gid})"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy + 2.0 * sc:.1f}" rx="{142.0 * sc:.1f}" ry="{21.0 * sc:.1f}" '
        f'fill="none" stroke="#89b0ae" stroke-width="{3.4 * sc:.1f}" stroke-opacity="{0.80 * inten:.3f}"/>'
    ]
    for idx, deg in enumerate((-165, -135, -95, -50, -18, 18, 52, 138, 166)):
        rad = math.radians(deg)
        reach = (80.0 + (idx % 3) * 36.0) * sc
        x1 = cx + math.cos(rad) * reach
        y1 = gy + math.sin(rad) * reach * 0.24
        xm = cx + math.cos(rad + 0.16) * reach * 0.52
        ym = gy + math.sin(rad + 0.16) * reach * 0.12
        parts.append(
            f'<path d="M{cx:.1f} {gy:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="#231b40" stroke-width="{3.8 * sc:.1f}" stroke-opacity="{0.78 * inten:.3f}" stroke-linecap="round"/>'
            f'<path d="M{cx:.1f} {gy:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="#89b0ae" stroke-width="{1.7 * sc:.1f}" stroke-opacity="{0.85 * inten:.3f}" stroke-linecap="round"/>'
        )
    for i in range(16):
        r1 = _hash01(i * 5 + 1, seed + tick % 4)
        r2 = _hash01(i * 5 + 2, seed)
        side = -1.0 if i % 2 == 0 else 1.0
        sx = cx + side * (24.0 + 178.0 * r1) * sc
        sy = gy - (14.0 + 102.0 * r2 * (0.45 + 0.55 * inten)) * sc
        lx = side * (11.0 + 19.0 * r2) * sc
        ly = -(15.0 + 24.0 * r1) * sc
        col = "#f7edd8" if i % 3 == 0 else ("#89b0ae" if i % 3 == 1 else "#f2d17c")
        parts.append(
            f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + lx:.1f}" y2="{sy + ly:.1f}" '
            f'stroke="{col}" stroke-width="{max(1.6, 3.1 * sc):.1f}" stroke-linecap="round" '
            f'opacity="{0.92 * inten:.3f}"/>'
            f'<circle cx="{sx + lx:.1f}" cy="{sy + ly:.1f}" r="{2.5 * sc:.1f}" fill="#f7edd8" '
            f'opacity="{0.88 * inten:.3f}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _diamond_vajra_svg(cx, cy, rot_deg, scale=1.0, glowing=True):
    """Museum-grade spinning diamond-and-gold Indra Vajra with faceted bronze/gold prongs,
    sculpted double-lotus waist, and crackling warm-amber core veins."""
    cx = _fin(cx, 0.0)
    cy = _fin(cy, 0.0)
    rot_deg = _fin(rot_deg, 0.0)
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    gid = _uid("dvj")
    aura = ""
    if glowing:
        aura = (
            f'<radialGradient id="{gid}_au" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.92"/>'
            f'<stop offset="36%" stop-color="#e8b640" stop-opacity="0.58"/>'
            f'<stop offset="68%" stop-color="#dc8436" stop-opacity="0.26"/>'
            f'<stop offset="100%" stop-color="#5a4636" stop-opacity="0"/>'
            f'</radialGradient>'
        )
    defs = (
        f'<defs>{aura}'
        f'<linearGradient id="{gid}_gl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="28%" stop-color="#e0b44a"/>'
        f'<stop offset="56%" stop-color="#f7edd8"/>'
        f'<stop offset="82%" stop-color="#b87e24"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_br" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#f2d486"/>'
        f'<stop offset="45%" stop-color="#c98f32"/>'
        f'<stop offset="100%" stop-color="#6b4226"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid}_gem" cx="36%" cy="34%" r="66%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="35%" stop-color="#e29530"/>'
        f'<stop offset="76%" stop-color="#b82e2e"/>'
        f'<stop offset="100%" stop-color="#6b0a14"/>'
        f'</radialGradient>'
        f'</defs>'
    )
    aura_el = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{82.0 * sc:.1f}" fill="url(#{gid}_au)"/>' if glowing else ""

    prongs = []
    veins = []
    for sy in (-1, 1):
        # Inner depth-shaded bronze prongs (behind outer prongs)
        for dx in (-1, 1):
            prongs.append(
                f'<path d="M{dx * 6 * sc:.1f} {sy * 13 * sc:.1f} '
                f'Q{dx * 21 * sc:.1f} {sy * 40 * sc:.1f} {dx * 7 * sc:.1f} {sy * 68 * sc:.1f} '
                f'Q{dx * 13 * sc:.1f} {sy * 40 * sc:.1f} {dx * 3 * sc:.1f} {sy * 15 * sc:.1f} Z" '
                f'fill="#9c6b1c" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            )
        # Outer faceted gold/bronze curved prongs
        for dx in (-1, 1):
            prongs.append(
                f'<path d="M{dx * 9 * sc:.1f} {sy * 12 * sc:.1f} '
                f'Q{dx * 36 * sc:.1f} {sy * 40 * sc:.1f} {dx * 10 * sc:.1f} {sy * 74 * sc:.1f} '
                f'Q{dx * 22 * sc:.1f} {sy * 40 * sc:.1f} {dx * 4.5 * sc:.1f} {sy * 15 * sc:.1f} Z" '
                f'fill="url(#{gid}_br)" stroke="{INK}" stroke-width="{2.5 * sc:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{dx * 11 * sc:.1f} {sy * 17 * sc:.1f} '
                f'Q{dx * 28 * sc:.1f} {sy * 40 * sc:.1f} {dx * 12 * sc:.1f} {sy * 66 * sc:.1f}" '
                f'fill="none" stroke="#f7edd8" stroke-width="{1.6 * sc:.1f}" opacity="0.88" stroke-linecap="round"/>'
                f'<path d="M{dx * 8 * sc:.1f} {sy * 20 * sc:.1f} '
                f'Q{dx * 21 * sc:.1f} {sy * 41 * sc:.1f} {dx * 9 * sc:.1f} {sy * 64 * sc:.1f}" '
                f'fill="none" stroke="#61380c" stroke-width="{1.1 * sc:.1f}" opacity="0.72"/>'
            )
        # Crackling warm-amber core veins arcing along central spine & prongs
        veins.append(
            f'<path d="M0 {sy * 18 * sc:.1f} L{3.2 * sc:.1f} {sy * 34 * sc:.1f} '
            f'L{-2.8 * sc:.1f} {sy * 52 * sc:.1f} L{2.0 * sc:.1f} {sy * 69 * sc:.1f} L0 {sy * 84 * sc:.1f}" '
            f'fill="none" stroke="#e29530" stroke-width="{2.4 * sc:.1f}" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="M0 {sy * 18 * sc:.1f} L{3.2 * sc:.1f} {sy * 34 * sc:.1f} '
            f'L{-2.8 * sc:.1f} {sy * 52 * sc:.1f} L{2.0 * sc:.1f} {sy * 69 * sc:.1f} L0 {sy * 84 * sc:.1f}" '
            f'fill="none" stroke="#f7edd8" stroke-width="{1.1 * sc:.1f}" stroke-linecap="round" opacity="0.95"/>'
        )

    # Faceted central diamond spears (left lit facet + right bronze bevel)
    spears = (
        f'<path d="M{-6 * sc:.1f} {-66 * sc:.1f} L0 {-94 * sc:.1f} L{6 * sc:.1f} {-66 * sc:.1f} '
        f'L{5.5 * sc:.1f} {-13 * sc:.1f} H{-5.5 * sc:.1f} Z '
        f'M{-6 * sc:.1f} {66 * sc:.1f} L0 {94 * sc:.1f} L{6 * sc:.1f} {66 * sc:.1f} '
        f'L{5.5 * sc:.1f} {13 * sc:.1f} H{-5.5 * sc:.1f} Z" '
        f'fill="url(#{gid}_gl)" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'<path d="M0 {-92 * sc:.1f} L{5.5 * sc:.1f} {-66 * sc:.1f} L{5 * sc:.1f} {-14 * sc:.1f} L0 {-14 * sc:.1f} Z '
        f'M0 {92 * sc:.1f} L{5.5 * sc:.1f} {66 * sc:.1f} L{5 * sc:.1f} {14 * sc:.1f} L0 {14 * sc:.1f} Z" '
        f'fill="#9c6b1c" opacity="0.45"/>'
        f'<line x1="0" y1="{-90 * sc:.1f}" x2="0" y2="{-14 * sc:.1f}" stroke="#f7edd8" stroke-width="{1.2 * sc:.1f}" opacity="0.85"/>'
        f'<line x1="0" y1="{90 * sc:.1f}" x2="0" y2="{14 * sc:.1f}" stroke="#f7edd8" stroke-width="{1.2 * sc:.1f}" opacity="0.85"/>'
    )

    # Sculpted double-lotus central waist grip & jeweled thunder core
    waist = (
        f'<path d="M{-14 * sc:.1f} {-12 * sc:.1f} Q{-7 * sc:.1f} {-20 * sc:.1f} 0 {-15 * sc:.1f} '
        f'Q{7 * sc:.1f} {-20 * sc:.1f} {14 * sc:.1f} {-12 * sc:.1f} Z" fill="#f2d486" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
        f'<path d="M{-14 * sc:.1f} {12 * sc:.1f} Q{-7 * sc:.1f} {20 * sc:.1f} 0 {15 * sc:.1f} '
        f'Q{7 * sc:.1f} {20 * sc:.1f} {14 * sc:.1f} {12 * sc:.1f} Z" fill="#f2d486" stroke="{INK}" stroke-width="{1.9 * sc:.1f}"/>'
        f'<ellipse rx="{16.5 * sc:.1f}" ry="{13 * sc:.1f}" fill="url(#{gid}_gl)" stroke="{INK}" stroke-width="{2.6 * sc:.1f}"/>'
        f'<line x1="{-13 * sc:.1f}" y1="{-4 * sc:.1f}" x2="{13 * sc:.1f}" y2="{-4 * sc:.1f}" stroke="#7c4e12" stroke-width="{1.8 * sc:.1f}"/>'
        f'<line x1="{-13 * sc:.1f}" y1="{4 * sc:.1f}" x2="{13 * sc:.1f}" y2="{4 * sc:.1f}" stroke="#7c4e12" stroke-width="{1.8 * sc:.1f}"/>'
        f'<circle r="{7.2 * sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{1.8 * sc:.1f}"/>'
        f'<circle r="{5.0 * sc:.1f}" fill="url(#{gid}_gem)" stroke="{INK}" stroke-width="{1.2 * sc:.1f}"/>'
        f'<circle cx="{-1.6 * sc:.1f}" cy="{-1.6 * sc:.1f}" r="{1.8 * sc:.1f}" fill="#f7edd8" stroke="none"/>'
    )

    return (
        f'<g class="fx-diamond-vajra" pointer-events="none">{defs}{aura_el}'
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_deg:.1f})">'
        + "".join(prongs)
        + spears
        + "".join(veins)
        + waist
        + '</g></g>'
    )


def _front_vajra_camera_strike_svg(launch_pt, vx, vy, fu, phase, spin_deg, scale=1.0, facing=1):
    """Foreshortened forward crackling Vajra lightning strike hurtling STRAIGHT TOWARD THE VIEWER!"""
    sc = float(scale)
    tick = int(math.floor(phase * 24.0))
    lx, ly = launch_pt
    parts = ['<g class="fx-vajra-camera-strike" pointer-events="none">']

    # Perspective electric shock rings expanding from Indra's hand toward the approaching Vajra
    for r_idx in range(4):
        frac = (r_idx + 1) / 4.5
        rx_c = lx + (vx - lx) * frac
        ry_c = ly + (vy - ly) * frac
        rad = (24.0 + 115.0 * (frac ** 1.35) * (0.55 + 0.65 * fu)) * sc
        op_ring = (0.28 + 0.50 * frac) * (1.0 - 0.18 * fu)
        parts.append(
            f'<ellipse cx="{rx_c:.1f}" cy="{ry_c:.1f}" rx="{rad:.1f}" ry="{rad * 0.72:.1f}" '
            f'fill="none" stroke="#89b0ae" stroke-width="{(2.4 + 2.8 * frac) * sc:.1f}" '
            f'stroke-opacity="{op_ring:.3f}" stroke-dasharray="28 14 16 12"/>'
        )

    # Core lightning beam connecting Indra's hand to the approaching Vajra
    beam_pts = _jagged_bolt_points(lx, ly, vx, vy, segments=8, jitter=22.0 * sc, seed=173 + tick)
    parts.append(
        _bolt_svg(beam_pts, core_w=6.5 * sc, glow_w=19.0 * sc, outer_w=38.0 * sc, alpha=0.95)
    )

    # 8 crackling radial lightning tendrils bursting outward toward the viewer & frame edges!
    n_tendrils = 8
    for i in range(n_tendrils):
        ang = (2.0 * math.pi * i) / n_tendrils + 0.22 + (_hash01(i + tick * 5, 191) - 0.5) * 0.26
        reach = (155.0 + 165.0 * fu + 45.0 * _hash01(i * 3 + tick, 197)) * sc
        tx1 = vx + math.cos(ang) * reach
        ty1 = vy + math.sin(ang) * reach * 0.82
        t_pts = _jagged_bolt_points(vx, vy, tx1, ty1, segments=7, jitter=26.0 * sc, seed=211 + i * 19 + tick)
        parts.append(
            _bolt_svg(
                t_pts,
                core_w=(3.8 + 1.8 * fu) * sc,
                glow_w=(11.5 + 5.0 * fu) * sc,
                outer_w=(24.0 + 9.0 * fu) * sc,
                alpha=0.92,
            )
        )

    # Blazing corona + foreshortened growing spinning diamond Vajra!
    vajra_sc = (0.90 + 1.18 * (fu ** 0.85)) * sc
    parts.append(_electric_corona_svg(vx, vy, radius=58.0 + 34.0 * fu, intensity=0.96, phase=phase, scale=sc, seed=107))
    parts.append(_diamond_vajra_svg(vx, vy, rot_deg=facing * spin_deg, scale=vajra_sc, glowing=True))
    parts.append("</g>")
    return "".join(parts)


# --------------------------------------------------------------------------- 5 HEAVY GADA & VAJRA MOVES
def gada_shoulder_to_swing(phase, facing=1, weapon=None, smear_color="#f1c864", smear_edge="#f7edd8",
                           view="side"):
    """Iconic Hanuman/Bhima pose: golden Gada resting on the shoulder (two-handed in front/3-4) ->
    coiled hip twist -> sweeping 180-deg horizontal battering swing with heavy golden motion smear & dust."""
    u = _clamp01(phase)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    wep = weapon or _default_gada_weapon()

    if v in ("front", "three_quarter"):
        # Primary weapon arm on viewer's right (R) when facing=+1, left (L) when facing=-1
        w_side = "R" if fd >= 0 else "L"
        a_side = "L" if fd >= 0 else "R"
        sw_w = 158.0 if v == "front" else (114.0 if (w_side == "R") == (fd > 0) else 150.0)
        sw_a = 158.0 if v == "front" else (150.0 if (w_side == "R") == (fd > 0) else 114.0)

        # Front / 3-4 two-handed shoulder rest -> wide coil -> 180-deg horizontal sweep across viewer -> settle
        keys = [
            (0.00, dict(u_w=34,  f_w=-138, h_deg=32,   tilt=-2,  lean=-1, dx=0,   dy=0,  st_w=17, kb=6,  sh=0,   sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.20, dict(u_w=32,  f_w=-140, h_deg=34,   tilt=-3,  lean=-1, dx=4,   dy=4,  st_w=18, kb=7,  sh=2,   sq=-0.01, hair=4,   cloth=3,   expr="stern", mouth="mm"),    "inout"),
            (0.38, dict(u_w=82,  f_w=72,   h_deg=86,   tilt=9,   lean=5,  dx=36,  dy=26, st_w=22, kb=14, sh=10,  sq=-0.06, hair=16,  cloth=14,  expr="stern", mouth="grit"),  "in"),
            (0.54, dict(u_w=-26, f_w=-82,  h_deg=-18,  tilt=-6,  lean=-4, dx=-18, dy=34, st_w=24, kb=16, sh=-6,  sq=0.05,  hair=-22, cloth=-18, expr="angry", mouth="ah"),    "in3"),
            (0.68, dict(u_w=-78, f_w=-108, h_deg=-102, tilt=-13, lean=-7, dx=-54, dy=30, st_w=23, kb=15, sh=-12, sq=-0.06, hair=-26, cloth=-22, expr="angry", mouth="ah"),    "out3"),
            (0.84, dict(u_w=-68, f_w=-102, h_deg=-108, tilt=-10, lean=-5, dx=-44, dy=22, st_w=20, kb=12, sh=-9,  sq=-0.03, hair=-14, cloth=-12, expr="angry", mouth="grit"),  "out"),
            (1.00, dict(u_w=-20, f_w=-94,  h_deg=-48,  tilt=-4,  lean=-2, dx=-18, dy=8,  st_w=16, kb=6,  sh=-3,  sq=0.00,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        st_phase = (
            "shoulder_rest" if u < 0.24 else
            "coil" if u < 0.44 else
            "swing" if u < 0.74 else
            "follow_through"
        )
        h_deg = fd * k["h_deg"]
        _, _, w_pt = _front_arm_joints(w_side, k["u_w"], k["f_w"], sw=sw_w)
        # Assisting hand locks onto lower Gada shaft (44 design units toward pommel from primary grip!)
        rad = math.radians(h_deg)
        assist_tx = w_pt[0] - 44.0 * math.sin(rad)
        assist_ty = w_pt[1] + 44.0 * math.cos(rad)
        u_a, f_a = _front_arm_ik(a_side, assist_tx, assist_ty, sw=sw_a, elbow_out=1.0)

        arm_w = Arm(w_side, k["u_w"], k["f_w"], hand="fist", hold=wep, hold_angle=h_deg)
        arm_a = Arm(a_side, u_a, f_a, hand="fist", hold=None)
        arms = [arm_a, arm_w] if w_side == "R" else [arm_w, arm_a]
        legs = _build_front_legs(stance_w=k["st_w"], knee_bend=k["kb"], shift_deg=fd * k["sh"])

        sweep_u = _clamp01((u - 0.42) / 0.34) if 0.42 <= u <= 0.78 else -1.0
        impact_u = _clamp01((u - 0.56) / 0.26) if 0.56 <= u <= 0.82 else -1.0
        dust_prog = _clamp01((u - 0.44) / 0.46) if u >= 0.44 else -1.0
        fx = dict(
            front_horizontal_sweep=True,
            front_sweep_u=sweep_u,
            smear_color=smear_color,
            smear_edge=smear_edge,
            swing_impact_u=impact_u,
            dust_foot="both" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
            speed_lines_intensity=(0.58 * math.sin(math.pi * _clamp01((u - 0.44) / 0.30)) if 0.44 <= u <= 0.74 else 0.0),
            speed_lines_mode="horizontal",
        )
        return _make_front_state(
            "gada_shoulder_to_swing", u, fd, v, st_phase, arms, legs,
            dx=fd * k["dx"], dy=k["dy"], tilt=fd * k["tilt"], lean=fd * k["lean"],
            head_tilt=fd * (k["tilt"] * 0.28), squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.0 if st_phase == "swing" else 2.5,
            hair_sway=fd * k["hair"], cloth_sway=fd * k["cloth"], pallu_sway=fd * k["cloth"] * 1.3,
            weapon_side=w_side, weapon_hold_deg=h_deg, weapon_len=275.0, fx_spec=fx,
        )

    # --- SIDE VIEW (100% preserved) ---
    keys = [
        (0.00, dict(u_n=16,  f_n=138, h_deg=-68,  u_f=24,  f_f=74,  f_dx=88,  b_dx=-96,  hip=514, dx=0,   tilt=-2,  lean=-1, ht=0,  sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.18, dict(u_n=14,  f_n=136, h_deg=-70,  u_f=28,  f_f=80,  f_dx=92,  b_dx=-98,  hip=510, dx=-4,  tilt=-3,  lean=-2, ht=0,  sq=-0.01,  fl=0.0,  bl=0.0, hair=4,   cloth=3,   expr="stern", mouth="mm"),    "inout"),
        (0.38, dict(u_n=-52, f_n=-22, h_deg=-120, u_f=68,  f_f=112, f_dx=50,  b_dx=-152, hip=456, dx=-48, tilt=-16, lean=-8, ht=-6, sq=-0.08,  fl=0.16, bl=0.0, hair=20,  cloth=18,  expr="stern", mouth="grit"),  "in"),
        (0.52, dict(u_n=36,  f_n=58,  h_deg=18,   u_f=14,  f_f=44,  f_dx=168, b_dx=-162, hip=446, dx=44,  tilt=10,  lean=5,  ht=2,  sq=0.065,  fl=0.10, bl=0.0, hair=-20, cloth=-18, expr="angry", mouth="ah"),    "in3"),
        (0.64, dict(u_n=104, f_n=116, h_deg=92,   u_f=-34, f_f=-12, f_dx=218, b_dx=-172, hip=434, dx=118, tilt=21,  lean=10, ht=5,  sq=-0.075, fl=0.0,  bl=0.0, hair=-28, cloth=-24, expr="angry", mouth="ah"),    "out3"),
        (0.78, dict(u_n=96,  f_n=110, h_deg=114,  u_f=-40, f_f=-18, f_dx=210, b_dx=-166, hip=444, dx=112, tilt=17,  lean=8,  ht=3,  sq=-0.035, fl=0.0,  bl=0.0, hair=-16, cloth=-14, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(u_n=62,  f_n=106, h_deg=56,   u_f=16,  f_f=62,  f_dx=142, b_dx=-122, hip=492, dx=74,  tilt=6,   lean=3,  ht=0,  sq=0.00,   fl=0.0,  bl=0.0, hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
    ]
    k = cm._kf_dict(keys, u)
    st_phase = (
        "shoulder_rest" if u < 0.22 else
        "coil" if u < 0.44 else
        "swing" if u < 0.74 else
        "follow_through"
    )

    rest_blend = _clamp01(1.0 - max(0.0, u - 0.16) / 0.14)
    h_dy = -16.0 * rest_blend
    h_dx = -54.0 * rest_blend

    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="fist" if u < 0.44 else "open", hold=None),
        cm.side_arm(
            "near", fd, k["u_n"], k["f_n"], hand="fist", hold=wep,
            hold_deg=k["h_deg"], hold_dx=h_dx, hold_dy=h_dy,
        ),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-10 if k["fl"] > 0.08 else 0,
        back_foot=16 if 0.46 <= u <= 0.84 else 0,
    )

    smear_pts = []
    smear_alpha = 0.0
    if 0.44 <= u <= 0.80:
        smear_alpha = 0.88 * math.sin(math.pi * _clamp01((u - 0.44) / 0.36))
        for j in range(11):
            tj = max(0.36, u - (10 - j) * 0.028)
            kj = cm._kf_dict(keys, tj)
            _, _, wj = cm.arm_joints_design("near", fd, kj["u_n"], kj["f_n"])
            tip_j = cm.weapon_tip_design(wj, fd, kj["h_deg"], length=265.0)
            smear_pts.append((tip_j, kj["tilt"], kj["dx"], 540.0 - kj["hip"]))

    dust_prog = _clamp01((u - 0.46) / 0.48) if u >= 0.46 else -1.0
    impact_u = _clamp01((u - 0.58) / 0.26) if 0.58 <= u <= 0.84 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=38.0,
        swing_wind_alpha=(0.86 * math.sin(math.pi * _clamp01((u - 0.46) / 0.36)) if 0.46 <= u <= 0.82 else 0.0),
        swing_impact_u=impact_u,
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
        back_dust_progress=_clamp01((u - 0.42) / 0.44) if u >= 0.42 else -1.0,
        speed_lines_intensity=(0.62 * math.sin(math.pi * _clamp01((u - 0.44) / 0.28)) if 0.44 <= u <= 0.72 else 0.0),
        speed_lines_mode="horizontal",
    )

    return cm._make_state(
        "gada_shoulder_to_swing", u, fd, st_phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if st_phase == "swing" else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=275.0, weapon_which="near", fx_spec=fx,
    )


def gada_ground_smash(phase, facing=1, weapon=None, smear_color="#f1c864", smear_edge="#f7edd8",
                      view="side"):
    """Two-handed overhead Gada raise -> crushing vertical ground-smash with symmetrical
    ground-shatter fissure cracks & flying stone debris hurtling toward the viewer!"""
    u = _clamp01(phase)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    wep = weapon or _default_gada_weapon()

    if v in ("front", "three_quarter"):
        w_side = "R" if fd >= 0 else "L"
        a_side = "L" if fd >= 0 else "R"
        sw_w = 158.0 if v == "front" else (114.0 if (w_side == "R") == (fd > 0) else 150.0)
        sw_a = 158.0 if v == "front" else (150.0 if (w_side == "R") == (fd > 0) else 114.0)

        # Target primary wrist path in design space:
        # 0.00..0.28: Raised high overhead (x~548, y~675, h_deg~10) -> mace gleaming above crown!
        # 0.28..0.50: Explosive downward overhead slam -> wrists drive low in front (x~542, y~1385, h_deg~178)!
        # 0.50..0.78: Ground shatter impact! Mace head crushes earth at center-front!
        # 0.78..1.00: Heroic low braced follow-through over shattered ground.
        keys = [
            (0.00, dict(wx=668, wy=752,  h_deg=26,  dy=0,   st_w=17, kb=6,  tilt=-2, lean=-1, sq=0.00,  hair=4,   cloth=4,   expr="stern", mouth="stern")),
            (0.24, dict(wx=682, wy=706,  h_deg=34,  dy=-10, st_w=21, kb=10, tilt=-4, lean=-2, sq=0.05,  hair=14,  cloth=12,  expr="angry", mouth="grit"),  "in"),
            (0.42, dict(wx=568, wy=1020, h_deg=96,  dy=18,  st_w=24, kb=15, tilt=4,  lean=2,  sq=0.07,  hair=-20, cloth=-18, expr="angry", mouth="ah"),    "in3"),
            (0.52, dict(wx=544, wy=1358, h_deg=178, dy=52,  st_w=28, kb=20, tilt=6,  lean=3,  sq=-0.09, hair=-28, cloth=-24, expr="angry", mouth="ah"),    "out3"),
            (0.76, dict(wx=544, wy=1364, h_deg=180, dy=54,  st_w=28, kb=20, tilt=5,  lean=2,  sq=-0.05, hair=-16, cloth=-14, expr="angry", mouth="grit"),  "out"),
            (1.00, dict(wx=552, wy=1312, h_deg=174, dy=34,  st_w=24, kb=15, tilt=3,  lean=1,  sq=-0.02, hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        st_phase = (
            "raise" if u < 0.30 else
            "slam_down" if u < 0.50 else
            "shatter_impact" if u < 0.80 else
            "settle"
        )
        x_bias = 0.0 if v == "front" else fd * 38.0
        wx = 540.0 + (k["wx"] - 540.0) * fd + x_bias
        wy = k["wy"]
        h_deg = fd * k["h_deg"]

        eo_w = 1.0
        u_w, f_w = _front_arm_ik(w_side, wx, wy, sw=sw_w, elbow_out=eo_w)
        rad = math.radians(h_deg)
        ax = wx - 46.0 * math.sin(rad)
        ay = wy + 46.0 * math.cos(rad)
        eo_a = -1.0 if ay < 900.0 else 1.0
        u_a, f_a = _front_arm_ik(a_side, ax, ay, sw=sw_a, elbow_out=eo_a)

        arm_w = Arm(w_side, u_w, f_w, hand="fist", hold=wep, hold_angle=h_deg)
        arm_a = Arm(a_side, u_a, f_a, hand="fist", hold=None)
        arms = [arm_a, arm_w] if w_side == "R" else [arm_w, arm_a]
        legs = _build_front_legs(stance_w=k["st_w"], knee_bend=k["kb"], shift_deg=0.0 if v == "front" else fd * 5.0)

        # Vertical overhead-to-ground golden smear during downward slam
        smear_pts = []
        smear_alpha = 0.0
        if 0.30 <= u <= 0.62:
            smear_alpha = 0.88 * math.sin(math.pi * _clamp01((u - 0.30) / 0.32))
            for j in range(10):
                tj = max(0.22, u - (9 - j) * 0.025)
                kj = cm._kf_dict(keys, tj)
                wx_j = 540.0 + (kj["wx"] - 540.0) * fd + x_bias
                tip_j = _front_weapon_tip((wx_j, kj["wy"]), fd * kj["h_deg"], length=265.0)
                smear_pts.append((tip_j, fd * kj["tilt"], 0.0, kj["dy"]))

        shatter_u = _clamp01((u - 0.50) / 0.48) if u >= 0.50 else -1.0
        impact_u = _clamp01((u - 0.50) / 0.28) if 0.50 <= u <= 0.78 else -1.0
        fx = dict(
            smear_pts=smear_pts,
            smear_alpha=smear_alpha,
            smear_color=smear_color,
            smear_edge=smear_edge,
            smear_half_w=36.0,
            front_ground_shatter=True,
            shatter_progress=shatter_u,
            shatter_symmetrical=(v == "front"),
            smash_impact_u=impact_u,
            dust_foot="both" if shatter_u >= 0.0 else None,
            dust_progress=shatter_u,
            speed_lines_intensity=(0.64 * math.sin(math.pi * _clamp01((u - 0.34) / 0.34)) if 0.34 <= u <= 0.68 else 0.0),
            speed_lines_mode="radial",
        )
        return _make_front_state(
            "gada_ground_smash", u, fd, v, st_phase, arms, legs,
            dx=0.0, dy=k["dy"], tilt=fd * k["tilt"], lean=fd * k["lean"],
            head_tilt=0.0, squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=7.0 if st_phase in ("slam_down", "shatter_impact") else 3.0,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
            weapon_side=w_side, weapon_hold_deg=h_deg, weapon_len=275.0, fx_spec=fx,
        )

    # --- SIDE VIEW overhead Gada ground-smash ---
    keys = [
        (0.00, dict(u_n=128, f_n=152, h_deg=-18, u_f=120, f_f=144, f_dx=96,  b_dx=-104, hip=504, dx=0,   tilt=-4,  lean=-2, ht=-6, sq=0.00,  fl=0.0,  bl=0.0, hair=4,   cloth=4,   expr="stern", mouth="stern")),
        (0.26, dict(u_n=154, f_n=172, h_deg=-42, u_f=146, f_f=166, f_dx=84,  b_dx=-126, hip=488, dx=-18, tilt=-12, lean=-6, ht=-10,sq=0.05,  fl=0.14, bl=0.0, hair=18,  cloth=16,  expr="angry", mouth="grit"),  "in"),
        (0.44, dict(u_n=82,  f_n=96,  h_deg=72,  u_f=74,  f_f=90,  f_dx=178, b_dx=-156, hip=456, dx=48,  tilt=12,  lean=6,  ht=2,  sq=0.07,  fl=0.06, bl=0.0, hair=-22, cloth=-18, expr="angry", mouth="ah"),    "in3"),
        (0.54, dict(u_n=30,  f_n=42,  h_deg=148, u_f=24,  f_f=36,  f_dx=214, b_dx=-170, hip=430, dx=88,  tilt=22,  lean=10, ht=6,  sq=-0.09, fl=0.0,  bl=0.0, hair=-28, cloth=-24, expr="angry", mouth="ah"),    "out3"),
        (0.78, dict(u_n=28,  f_n=40,  h_deg=150, u_f=22,  f_f=34,  f_dx=212, b_dx=-168, hip=434, dx=86,  tilt=19,  lean=8,  ht=4,  sq=-0.04, fl=0.0,  bl=0.0, hair=-16, cloth=-14, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(u_n=44,  f_n=68,  h_deg=132, u_f=36,  f_f=60,  f_dx=168, b_dx=-138, hip=472, dx=62,  tilt=10,  lean=4,  ht=1,  sq=0.00,  fl=0.0,  bl=0.0, hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
    ]
    k = cm._kf_dict(keys, u)
    st_phase = (
        "raise" if u < 0.30 else
        "slam_down" if u < 0.50 else
        "shatter_impact" if u < 0.80 else
        "settle"
    )
    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="fist", hold=None),
        cm.side_arm("near", fd, k["u_n"], k["f_n"], hand="fist", hold=wep, hold_deg=k["h_deg"]),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        back_foot=14 if u >= 0.46 else 0,
    )
    smear_pts = []
    smear_alpha = 0.0
    if 0.30 <= u <= 0.62:
        smear_alpha = 0.88 * math.sin(math.pi * _clamp01((u - 0.30) / 0.32))
        for j in range(10):
            tj = max(0.24, u - (9 - j) * 0.025)
            kj = cm._kf_dict(keys, tj)
            _, _, wj = cm.arm_joints_design("near", fd, kj["u_n"], kj["f_n"])
            tip_j = cm.weapon_tip_design(wj, fd, kj["h_deg"], length=265.0)
            smear_pts.append((tip_j, kj["tilt"], kj["dx"], 540.0 - kj["hip"]))

    shatter_u = _clamp01((u - 0.52) / 0.46) if u >= 0.52 else -1.0
    impact_u = _clamp01((u - 0.52) / 0.26) if 0.52 <= u <= 0.78 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=38.0,
        front_ground_shatter=True,
        shatter_progress=shatter_u,
        shatter_symmetrical=False,
        smash_impact_u=impact_u,
        ground_slam_u=shatter_u,
        impact_u=impact_u,
        speed_lines_intensity=(0.62 * math.sin(math.pi * _clamp01((u - 0.36) / 0.32)) if 0.36 <= u <= 0.68 else 0.0),
        speed_lines_mode="radial",
    )
    return cm._make_state(
        "gada_ground_smash", u, fd, st_phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.5 if st_phase in ("slam_down", "shatter_impact") else 3.0,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=275.0, weapon_which="near", fx_spec=fx,
    )


def gada_windmill_whirl(phase, facing=1, weapon=None, turns=1.0,
                        smear_color="#f0c662", smear_edge="#f7edd8", view="side"):
    """Continuous overhead/body mace windmill whirl generating a swirling golden wind vortex,
    circular blur arc, and ground dust ring."""
    u = _clamp01(phase)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    wep = weapon or _default_gada_weapon()
    theta = 2.0 * math.pi * u * float(turns)

    if v in ("front", "three_quarter"):
        w_side = "R" if fd >= 0 else "L"
        a_side = "L" if fd >= 0 else "R"
        sw_w = 158.0 if v == "front" else (114.0 if (w_side == "R") == (fd > 0) else 150.0)

        def _whirl_front(uu):
            th = 2.0 * math.pi * uu * float(turns)
            u_w = 104.0 + 22.0 * math.sin(th)
            f_w = u_w + 18.0 + 14.0 * math.cos(th)
            h_deg = fd * 360.0 * uu * float(turns)
            tilt = fd * 7.0 * math.sin(th)
            dx = fd * 14.0 * math.sin(th)
            dy = 20.0 + 10.0 * math.cos(2.0 * th)
            return u_w, f_w, h_deg, tilt, dx, dy

        u_w, f_w, h_deg, tilt, dx, dy = _whirl_front(u)
        u_a = 48.0 + 18.0 * math.cos(theta)
        f_a = 22.0 + 16.0 * math.sin(theta)
        arm_w = Arm(w_side, u_w, f_w, hand="fist", hold=wep, hold_angle=h_deg)
        arm_a = Arm(a_side, u_a, f_a, hand="fist", hold=None)
        arms = [arm_a, arm_w] if w_side == "R" else [arm_w, arm_a]
        legs = _build_front_legs(stance_w=20.0, knee_bend=12.0, shift_deg=fd * 4.0 * math.sin(theta))

        blur_pts = []
        n_arc = 16
        arc_span = 0.64 / max(0.5, float(turns))
        for j in range(n_arc):
            uj = u - (n_arc - 1 - j) * (arc_span / float(n_arc - 1))
            uw_j, fw_j, hd_j, ti_j, dx_j, dy_j = _whirl_front(uj)
            _, _, wj = _front_arm_joints(w_side, uw_j, fw_j, sw=sw_w)
            tip_j = _front_weapon_tip(wj, hd_j, length=265.0)
            blur_pts.append((tip_j, ti_j, dx_j, dy_j))

        fx = dict(
            smear_pts=blur_pts,
            smear_alpha=0.86,
            smear_color=smear_color,
            smear_edge=smear_edge,
            smear_half_w=34.0,
            windmill_vortex=True,
            windmill_phase=u,
            ground_dust_ring=True,
            speed_lines_intensity=0.38,
            speed_lines_mode="radial",
        )
        return _make_front_state(
            "gada_windmill_whirl", u, fd, v, "whirl", arms, legs,
            dx=dx, dy=dy, tilt=tilt, lean=tilt * 0.45, head_tilt=-3.0 * math.sin(theta),
            squash_amt=-0.04 * math.cos(2.0 * theta), expression="angry", mouth="grit",
            brow_dy=5.5,
            hair_sway=-22.0 * math.cos(theta), cloth_sway=-18.0 * math.cos(theta),
            pallu_sway=-24.0 * math.cos(theta),
            weapon_side=w_side, weapon_hold_deg=h_deg, weapon_len=265.0, fx_spec=fx,
        )

    # --- SIDE VIEW (100% preserved) ---
    def _whirl_pose(uu):
        th = 2.0 * math.pi * uu * float(turns)
        u_n = 76.0 + 26.0 * math.sin(th)
        f_n = u_n + 24.0 + 16.0 * math.cos(th)
        h_deg = 360.0 * uu * float(turns)
        tilt = 8.0 * math.sin(th)
        lean = 4.0 * math.sin(th)
        hip = 472.0 + 14.0 * math.cos(2.0 * th)
        dx = 12.0 * math.sin(th)
        return u_n, f_n, h_deg, tilt, lean, hip, dx

    u_n, f_n, h_deg, tilt, lean, hip, dx = _whirl_pose(u)
    u_f = -26.0 + 16.0 * math.cos(theta)
    f_f = 16.0 + 18.0 * math.cos(theta)
    sq = -0.045 * math.cos(2.0 * theta)
    hair_sw = -22.0 * math.cos(theta) - 8.0 * math.sin(theta)
    cloth_sw = -18.0 * math.cos(theta) - 6.0 * math.sin(theta)

    arms = [
        cm.side_arm("far", fd, u_f, f_f, hand="fist", hold=None),
        cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=wep, hold_deg=h_deg),
    ]
    legs = cm.build_side_legs(
        fd, 146.0 + 12.0 * math.sin(theta), -146.0 + 12.0 * math.sin(theta),
        hip_h=hip, front_foot=0, back_foot=8 if math.sin(theta) > 0 else 0,
    )

    blur_pts = []
    n_arc = 16
    arc_span = 0.64 / max(0.5, float(turns))
    for j in range(n_arc):
        uj = u - (n_arc - 1 - j) * (arc_span / float(n_arc - 1))
        un_j, fn_j, hd_j, ti_j, _, hip_j, dx_j = _whirl_pose(uj)
        _, _, wj = cm.arm_joints_design("near", fd, un_j, fn_j)
        tip_j = cm.weapon_tip_design(wj, fd, hd_j, length=265.0)
        blur_pts.append((tip_j, ti_j, dx_j, 540.0 - hip_j))

    fx = dict(
        smear_pts=blur_pts,
        smear_alpha=0.86,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=34.0,
        windmill_vortex=True,
        windmill_phase=u,
        ground_dust_ring=True,
        speed_lines_intensity=0.38,
        speed_lines_mode="radial",
    )

    return cm._make_state(
        "gada_windmill_whirl", u, fd, "whirl", arms, legs,
        dx=dx, hip_h=hip, tilt=tilt, lean=lean, head_tilt=-3.0 * math.sin(theta),
        squash_amt=sq, expression="angry", mouth="grit",
        brow_dy=5.5,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.35,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        weapon_hold_deg=h_deg, weapon_len=265.0, weapon_which="near", fx_spec=fx,
    )


def vajra_thunder_strike(phase, facing=1, weapon="vajra", view="side"):
    """Indra raising the diamond Vajra skyward -> jagged forked sky-to-ground lightning bolt
    striking the Vajra with electric blue-white corona, flash vignette, and ground scorch sparks."""
    u = _clamp01(phase)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1

    if u < 0.28:
        strike_i = 0.0
    elif u < 0.38:
        strike_i = (u - 0.28) / 0.10
    elif u < 0.58:
        strike_i = 1.0
    elif u < 0.82:
        strike_i = 1.0 - (u - 0.58) / 0.24
    else:
        strike_i = 0.0

    corona_i = (
        0.42 * _clamp01((u - 0.08) / 0.22) if u < 0.30 else
        max(strike_i, 0.48 * (1.0 - _clamp01((u - 0.65) / 0.35)))
    )
    flash_i = strike_i * (1.0 if 0.34 <= u <= 0.56 else 0.55)
    scorch_i = _clamp01((u - 0.34) / 0.12) * (1.0 - 0.35 * _clamp01((u - 0.72) / 0.28)) if u >= 0.34 else 0.0
    st_phase = "raise" if u < 0.30 else ("strike" if u < 0.68 else "afterglow")

    if v in ("front", "three_quarter"):
        w_side = "R" if fd >= 0 else "L"
        a_side = "L" if fd >= 0 else "R"

        # Commanding front/3-4 Indra sky-summon: weapon arm raised high & outward clear of kirita crown;
        # off-hand extended outward in open storm-command gesture!
        keys = [
            (0.00, dict(u_w=54,  f_w=112, h_deg=18, u_a=30,  f_a=56,  dy=0,  st_w=13, kb=4,  tilt=0,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.24, dict(u_w=134, f_w=156, h_deg=14, u_a=64,  f_a=88,  dy=6,  st_w=17, kb=8,  tilt=-2, sq=0.04,  hair=10,  cloth=9,   expr="stern", mouth="mm"),    "in"),
            (0.36, dict(u_w=146, f_w=166, h_deg=12, u_a=78,  f_a=106, dy=18, st_w=21, kb=12, tilt=-3, sq=-0.06, hair=-22, cloth=-20, expr="angry", mouth="ah"),    "out3"),
            (0.52, dict(u_w=148, f_w=168, h_deg=10, u_a=82,  f_a=112, dy=22, st_w=22, kb=13, tilt=-4, sq=-0.07, hair=-28, cloth=-25, expr="angry", mouth="ah"),    "inout"),
            (0.72, dict(u_w=140, f_w=160, h_deg=14, u_a=70,  f_a=96,  dy=14, st_w=19, kb=10, tilt=-2, sq=-0.03, hair=-16, cloth=-15, expr="angry", mouth="grit"),  "out"),
            (1.00, dict(u_w=126, f_w=148, h_deg=18, u_a=54,  f_a=78,  dy=6,  st_w=15, kb=6,  tilt=-1, sq=0.00,  hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        h_deg = fd * k["h_deg"]
        arm_w = Arm(w_side, k["u_w"], k["f_w"], hand="fist", hold=weapon, hold_angle=h_deg)
        arm_a = Arm(a_side, k["u_a"], k["f_a"], hand="open", hold=None)
        arms = [arm_a, arm_w] if w_side == "R" else [arm_w, arm_a]
        legs = _build_front_legs(stance_w=k["st_w"], knee_bend=k["kb"], shift_deg=0.0 if v == "front" else fd * 4.0)

        fx = dict(
            vajra_thunder_strike=True,
            thunder_front_mode=(v == "front"),
            strike_intensity=strike_i,
            corona_intensity=corona_i,
            flash_intensity=flash_i,
            scorch_intensity=scorch_i,
            thunder_phase=u,
            speed_lines_intensity=0.48 * strike_i,
            speed_lines_mode="radial",
        )
        return _make_front_state(
            "vajra_thunder_strike", u, fd, v, st_phase, arms, legs,
            dx=0.0, dy=k["dy"], tilt=fd * k["tilt"], lean=fd * k["tilt"] * 0.4,
            head_tilt=0.0, squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.5 if st_phase == "strike" else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
            weapon_side=w_side, weapon_hold_deg=h_deg, weapon_len=240.0, fx_spec=fx,
        )

    # --- SIDE VIEW (100% preserved) ---
    keys = [
        (0.00, dict(u_n=54,  f_n=112, h_deg=24, u_f=34,  f_f=84,  f_dx=96,  b_dx=-100, hip=506, dx=0,   tilt=2,   lean=1,  ht=-2,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.24, dict(u_n=132, f_n=148, h_deg=20, u_f=-18, f_f=24,  f_dx=126, b_dx=-126, hip=482, dx=6,   tilt=-4,  lean=-2, ht=-8,  sq=0.04,  hair=10,  cloth=9,   expr="stern", mouth="mm"),    "in"),
        (0.36, dict(u_n=142, f_n=158, h_deg=16, u_f=-34, f_f=12,  f_dx=148, b_dx=-144, hip=462, dx=10,  tilt=-6,  lean=-3, ht=-11, sq=-0.06, hair=-22, cloth=-20, expr="angry", mouth="ah"),    "out3"),
        (0.52, dict(u_n=145, f_n=161, h_deg=15, u_f=-38, f_f=8,   f_dx=154, b_dx=-150, hip=454, dx=12,  tilt=-7,  lean=-3, ht=-12, sq=-0.08, hair=-28, cloth=-25, expr="angry", mouth="ah"),    "inout"),
        (0.72, dict(u_n=138, f_n=154, h_deg=18, u_f=-26, f_f=20,  f_dx=142, b_dx=-138, hip=470, dx=8,   tilt=-4,  lean=-2, ht=-8,  sq=-0.03, hair=-16, cloth=-15, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(u_n=124, f_n=144, h_deg=22, u_f=-12, f_f=36,  f_dx=124, b_dx=-122, hip=488, dx=4,   tilt=-2,  lean=-1, ht=-4,  sq=0.00,  hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
    ]
    k = cm._kf_dict(keys, u)
    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="open", hold=None),
        cm.side_arm("near", fd, k["u_n"], k["f_n"], hand="fist", hold=weapon, hold_deg=k["h_deg"]),
    ]
    legs = cm.build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"])

    fx = dict(
        vajra_thunder_strike=True,
        strike_intensity=strike_i,
        corona_intensity=corona_i,
        flash_intensity=flash_i,
        scorch_intensity=scorch_i,
        thunder_phase=u,
        speed_lines_intensity=0.48 * strike_i,
        speed_lines_mode="radial",
    )

    return cm._make_state(
        "vajra_thunder_strike", u, fd, st_phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.5 if st_phase == "strike" else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=250.0, weapon_which="near", fx_spec=fx,
    )


def vajra_hurl(phase, facing=1, weapon="vajra", view="side"):
    """Coiled athletic windup -> hurling the crackling Vajra forward in a spinning electric
    plasma arc (straight toward the viewer in front/3-4, or across-frame in side)."""
    u = _clamp01(phase)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    launched = (u >= 0.46)
    flight_u = _clamp01((u - 0.46) / 0.54) if launched else 0.0
    st_phase = "windup" if u < 0.40 else ("release" if u < 0.54 else "flight")

    if v in ("front", "three_quarter"):
        w_side = "R" if fd >= 0 else "L"
        a_side = "L" if fd >= 0 else "R"

        # Front / 3-4 windup -> explosive forward hurl STRAIGHT TOWARD THE VIEWER!
        keys = [
            (0.00, dict(u_w=46,  f_w=92,  h_deg=24,  u_a=38,  f_a=72,  dy=0,  st_w=14, kb=5,  tilt=0,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.24, dict(u_w=118, f_w=142, h_deg=44,  u_a=56,  f_a=96,  dy=14, st_w=19, kb=11, tilt=6,  sq=-0.05, hair=14,  cloth=12,  expr="stern", mouth="mm"),    "in"),
            (0.38, dict(u_w=132, f_w=154, h_deg=56,  u_a=68,  f_a=110, dy=22, st_w=22, kb=14, tilt=9,  sq=-0.07, hair=20,  cloth=18,  expr="angry", mouth="grit"),  "out"),
            (0.48, dict(u_w=34,  f_w=12,  h_deg=8,   u_a=84,  f_a=62,  dy=28, st_w=24, kb=16, tilt=-6, sq=0.07,  hair=-24, cloth=-21, expr="angry", mouth="ah"),    "in3"),
            (0.68, dict(u_w=64,  f_w=32,  h_deg=12,  u_a=92,  f_a=74,  dy=26, st_w=23, kb=15, tilt=-5, sq=-0.03, hair=-16, cloth=-14, expr="angry", mouth="grit"),  "out"),
            (1.00, dict(u_w=38,  f_w=26,  h_deg=12,  u_a=52,  f_a=66,  dy=10, st_w=17, kb=8,  tilt=-2, sq=0.00,  hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        h_deg = fd * k["h_deg"]
        arm_w = Arm(
            w_side, k["u_w"], k["f_w"],
            hand="open" if launched else "fist",
            hold=None if launched else weapon,
            hold_angle=h_deg,
        )
        arm_a = Arm(a_side, k["u_a"], k["f_a"], hand="open", hold=None)
        arms = [arm_a, arm_w] if w_side == "R" else [arm_w, arm_a]
        legs = _build_front_legs(stance_w=k["st_w"], knee_bend=k["kb"], shift_deg=0.0 if v == "front" else fd * 6.0)

        dust_prog = _clamp01((u - 0.42) / 0.40) if u >= 0.42 else -1.0
        fx = dict(
            vajra_hurl_active=True,
            vajra_camera_strike=True,
            vajra_view=v,
            vajra_launched=launched,
            vajra_flight_u=flight_u,
            vajra_phase=u,
            vajra_spin_deg=flight_u * 1080.0,
            charge_intensity=(_clamp01(u / 0.44) if not launched else 0.0),
            dust_foot="both" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
            speed_lines_intensity=(0.68 * (1.0 - 0.35 * flight_u) if launched and flight_u < 0.92 else 0.0),
            speed_lines_mode="radial",
        )
        return _make_front_state(
            "vajra_hurl", u, fd, v, st_phase, arms, legs,
            dx=0.0, dy=k["dy"], tilt=fd * k["tilt"], lean=fd * k["tilt"] * 0.45,
            head_tilt=0.0, squash_amt=k["sq"],
            expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.0 if st_phase in ("release", "flight") else 2.5,
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
            weapon_side=w_side, weapon_hold_deg=h_deg, weapon_len=240.0, fx_spec=fx,
        )

    # --- SIDE VIEW (100% preserved) ---
    keys = [
        (0.00, dict(u_n=36,  f_n=96,  h_deg=18,  u_f=52,  f_f=96,  f_dx=92,  b_dx=-96,  hip=508, dx=0,   tilt=2,   lean=1,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.24, dict(u_n=-38, f_n=12,  h_deg=-52, u_f=78,  f_f=104, f_dx=66,  b_dx=-138, hip=476, dx=-32, tilt=-12, lean=-6, ht=-4, sq=-0.055, fl=0.12, bl=0.0, hair=14,  cloth=12,  expr="stern", mouth="mm"),    "in"),
        (0.38, dict(u_n=-58, f_n=-22, h_deg=-74, u_f=90,  f_f=106, f_dx=52,  b_dx=-156, hip=458, dx=-48, tilt=-17, lean=-9, ht=-6, sq=-0.08,  fl=0.18, bl=0.0, hair=20,  cloth=18,  expr="angry", mouth="grit"),  "out"),
        (0.48, dict(u_n=108, f_n=120, h_deg=82,  u_f=-18, f_f=14,  f_dx=206, b_dx=-168, hip=442, dx=86,  tilt=19,  lean=9,  ht=3,  sq=0.075,  fl=0.04, bl=0.0, hair=-24, cloth=-21, expr="angry", mouth="ah"),    "in3"),
        (0.66, dict(u_n=96,  f_n=110, h_deg=92,  u_f=-36, f_f=-10, f_dx=214, b_dx=-172, hip=446, dx=94,  tilt=16,  lean=7,  ht=2,  sq=-0.03,  fl=0.0,  bl=0.0, hair=-16, cloth=-14, expr="angry", mouth="grit"),  "out"),
        (1.00, dict(u_n=68,  f_n=102, h_deg=60,  u_f=12,  f_f=52,  f_dx=148, b_dx=-126, hip=488, dx=62,  tilt=6,   lean=3,  ht=0,  sq=0.00,   fl=0.0,  bl=0.0, hair=-4,  cloth=-4,  expr="stern", mouth="stern"), "inout"),
    ]
    k = cm._kf_dict(keys, u)
    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="open", hold=None),
        cm.side_arm(
            "near", fd, k["u_n"], k["f_n"],
            hand="open" if launched else "fist",
            hold=None if launched else weapon,
            hold_deg=k["h_deg"],
        ),
    ]
    legs = cm.build_side_legs(
        fd, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-10 if k["fl"] > 0.08 else 0,
        back_foot=18 if u >= 0.44 else 0,
    )

    dust_prog = _clamp01((u - 0.42) / 0.40) if u >= 0.42 else -1.0
    fx = dict(
        vajra_hurl_active=True,
        vajra_launched=launched,
        vajra_flight_u=flight_u,
        vajra_phase=u,
        vajra_spin_deg=flight_u * 1080.0,
        charge_intensity=(_clamp01(u / 0.44) if not launched else 0.0),
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
        speed_lines_intensity=(0.66 * (1.0 - 0.55 * flight_u) if launched and flight_u < 0.85 else 0.0),
        speed_lines_mode="horizontal",
    )

    return cm._make_state(
        "vajra_hurl", u, fd, st_phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if st_phase in ("release", "flight") else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=245.0, weapon_which="near", fx_spec=fx,
    )


MOVES = {
    "gada_shoulder_to_swing": gada_shoulder_to_swing,
    "gada_ground_smash": gada_ground_smash,
    "gada_windmill_whirl": gada_windmill_whirl,
    "vajra_thunder_strike": vajra_thunder_strike,
    "vajra_hurl": vajra_hurl,
}


# --------------------------------------------------------------------------- COMPOSITOR & PUBLIC FRAME API
def _render_blunt_fx(state, px, gy, sc, w, h, res):
    """Build custom back_fx, front_fx, and overlay_fx layers for all 5 heavy Gada & Vajra moves."""
    fx = state.get("fx_spec", {})
    fd = state["facing"]
    fx_sc = sc / 0.38
    anc = res["anchors"]
    tip_scr = anc["weapon_tip"]
    hn_scr = anc["hand_near"]
    chest_scr = anc["chest"]
    head_scr = anc["head"]
    root_x = anc["root_x"]

    extra_back = []
    extra_front = []
    overlay_fx = []

    # --- 1A. Front/3-4 Horizontal Sweep FX (Gada Shoulder-to-Swing)
    if fx.get("front_horizontal_sweep") and fx.get("front_sweep_u", -1.0) >= 0.0:
        extra_front.append(
            _front_horizontal_sweep_svg(
                chest_scr[0], chest_scr[1] + 24.0 * fx_sc,
                fx["front_sweep_u"], facing=fd, scale=fx_sc,
                smear_color=fx.get("smear_color", "#f1c864"),
                smear_edge=fx.get("smear_edge", "#f7edd8"),
                tip_scr=tip_scr,
            )
        )

    # --- 1B. Side Gada Shoulder-to-Swing wind ribbons & back-foot dust
    if fx.get("swing_wind_alpha", 0.0) > 0.02 and fx.get("smear_pts"):
        wa = fx["swing_wind_alpha"]
        base_py = float(gy) - (cm.DESIGN_GROUND_Y - cm.DESIGN_HEAD_Y) * sc
        scr_pts = []
        for tip_j, tilt_j, dx_j, dy_j in fx["smear_pts"]:
            px_j = float(px) + fd * dx_j * sc
            py_j = base_py + dy_j * sc
            scr_pts.append(
                cm.design_to_screen(
                    tip_j, px_j, py_j, sc, float(gy),
                    tilt_deg=fd * tilt_j, lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True,
                )
            )
        scr_pts[-1] = tip_scr
        ribbon_sets = [
            [(x - fd * 12.0 * fx_sc, y - 26.0 * fx_sc) for x, y in scr_pts[1:]],
            [(x - fd * 18.0 * fx_sc, y + 28.0 * fx_sc) for x, y in scr_pts[2:]],
            [(x - fd * 30.0 * fx_sc, y + 4.0 * fx_sc) for x, y in scr_pts[:-1]],
        ]
        extra_front.append(_wind_ribbons_svg(ribbon_sets, color="#f4e4c2", accent="#eebc4e", alpha=wa, scale=fx_sc))

    if fx.get("back_dust_progress", -1.0) >= 0.0:
        bf_pt = anc["back_foot"]
        extra_front.append(
            shots.step_dust(
                bf_pt[0], bf_pt[1],
                direction=-fd,
                progress=fx["back_dust_progress"],
                scale=1.45 * fx_sc,
                seed=31 if fd > 0 else 43,
            )
        )

    if fx.get("swing_impact_u", -1.0) >= 0.0:
        iu = fx["swing_impact_u"]
        extra_front.append(
            shots.impact_frame(
                w=w, h=h, cx=tip_scr[0], cy=tip_scr[1],
                t=iu, color="#f5e5c2", accent="#e29534",
                scale=0.38 * fx_sc, flash=(iu < 0.22), seed=21,
            )
        )
        extra_front.append(
            cm._spark_burst(
                tip_scr[0], tip_scr[1], iu,
                scale=1.18 * fx_sc, color="#f5e6c8", accent="#e8a638", seed=27,
            )
        )

    # --- 2. Gada Ground Smash: symmetrical perspective ground-shatter fissures & flying stone debris!
    if fx.get("front_ground_shatter") and fx.get("shatter_progress", -1.0) >= 0.0:
        su = fx["shatter_progress"]
        is_sym = bool(fx.get("shatter_symmetrical", True))
        slam_x = root_x if is_sym else tip_scr[0]
        extra_front.append(
            _front_ground_shatter_svg(slam_x, float(gy), su, scale=fx_sc, symmetrical=is_sym, seed=37)
        )
        extra_front.append(
            shots.step_dust(slam_x - 36.0 * fx_sc, float(gy), direction=-1, progress=su, scale=1.65 * fx_sc, seed=41)
        )
        extra_front.append(
            shots.step_dust(slam_x + 36.0 * fx_sc, float(gy), direction=1, progress=su, scale=1.65 * fx_sc, seed=47)
        )
        if fx.get("smash_impact_u", -1.0) >= 0.0:
            iu = fx["smash_impact_u"]
            extra_front.append(
                shots.impact_frame(
                    w=w, h=h, cx=slam_x, cy=float(gy) - 18.0 * fx_sc,
                    t=iu, color="#f2dfc0", accent="#e29534",
                    scale=0.44 * fx_sc, flash=(iu < 0.16), seed=51,
                )
            )
            extra_front.append(
                cm._spark_burst(
                    slam_x, float(gy) - 14.0 * fx_sc, iu,
                    scale=1.28 * fx_sc, color="#f5e6c8", accent="#ecb446", seed=57,
                )
            )

    # --- 3. Gada Windmill Whirl: 2.5D split golden wind vortex + ground dust ring + tangential sparks
    if fx.get("windmill_vortex"):
        _wp_raw = fx.get("windmill_phase", 0.0)
        wp = float(_wp_raw) if isinstance(_wp_raw, (int, float)) and math.isfinite(float(_wp_raw)) else 0.5
        cy_top = head_scr[1] - 68.0 * fx_sc
        extra_back.append(_vortex_helix_svg(root_x, cy_top, float(gy), wp, scale=fx_sc, layer="back"))
        extra_front.append(_vortex_helix_svg(root_x, cy_top, float(gy), wp, scale=fx_sc, layer="front"))
        if fx.get("ground_dust_ring"):
            extra_front.append(_ground_dust_ring_svg(root_x, float(gy), wp, scale=fx_sc))
        extra_front.append(
            cm._spark_burst(
                tip_scr[0], tip_scr[1], (wp * 3.0) % 1.0,
                scale=0.72 * fx_sc, color="#f5e7ca", accent="#eaaf3e", seed=int(wp * 16) + 5,
            )
        )

    # --- 4. Vajra Thunder Strike: sky-to-ground forked lightning, blue-white corona, flash vignette, ground scorch sparks
    if fx.get("vajra_thunder_strike"):
        _tp_raw = fx.get("thunder_phase", 0.0)
        tp = float(_tp_raw) if isinstance(_tp_raw, (int, float)) and math.isfinite(float(_tp_raw)) else 0.5
        si = fx.get("strike_intensity", 0.0)
        ci = fx.get("corona_intensity", 0.0)
        fi = fx.get("flash_intensity", 0.0)
        sci = fx.get("scorch_intensity", 0.0)
        is_front_th = bool(fx.get("thunder_front_mode", False))
        tick = int(math.floor(tp * 22.0))

        if sci > 0.02:
            extra_front.append(_ground_scorch_sparks_svg(root_x, float(gy), sci, tp, scale=fx_sc, seed=19))

        if si > 0.02:
            sky_x = tip_scr[0] + (0.0 if is_front_th else fd * 62.0 * fx_sc)
            sky_y = -24.0
            main_pts = _jagged_bolt_points(
                sky_x, sky_y, tip_scr[0], tip_scr[1],
                segments=10, jitter=38.0 * fx_sc, seed=41 + tick,
            )
            extra_front.append(
                _bolt_svg(
                    main_pts,
                    core_w=9.0 * fx_sc, glow_w=26.0 * fx_sc, outer_w=52.0 * fx_sc,
                    alpha=si,
                )
            )
            for b_idx, (seg_i, dx_f, dy_f) in enumerate([
                (2, -195.0, 155.0),
                (4,  185.0, 130.0),
                (6, -145.0, 115.0),
                (7,  130.0,  90.0),
            ]):
                bx0, by0 = main_pts[min(seg_i, len(main_pts) - 2)]
                fork_pts = _jagged_bolt_points(
                    bx0, by0, bx0 + dx_f * fx_sc, by0 + dy_f * fx_sc,
                    segments=6, jitter=24.0 * fx_sc, seed=71 + b_idx * 13 + tick,
                )
                extra_front.append(
                    _bolt_svg(
                        fork_pts,
                        core_w=4.4 * fx_sc, glow_w=13.5 * fx_sc, outer_w=28.0 * fx_sc,
                        alpha=si * 0.90,
                    )
                )
            g_offsets = (-210.0, 210.0) if is_front_th else (195.0 * fd, -145.0 * fd)
            for g_idx, g_dx in enumerate(g_offsets):
                g_pts = _jagged_bolt_points(
                    tip_scr[0], tip_scr[1],
                    root_x + g_dx * fx_sc, float(gy),
                    segments=9, jitter=34.0 * fx_sc, seed=103 + g_idx * 29 + tick,
                )
                extra_front.append(
                    _bolt_svg(
                        g_pts,
                        core_w=(5.6 if g_idx == 0 else 4.6) * fx_sc,
                        glow_w=(17.0 if g_idx == 0 else 14.0) * fx_sc,
                        outer_w=(34.0 if g_idx == 0 else 28.0) * fx_sc,
                        alpha=si * (0.94 if g_idx == 0 else 0.86),
                    )
                )

        if ci > 0.02:
            extra_front.append(
                _electric_corona_svg(tip_scr[0], tip_scr[1], radius=72.0, intensity=ci, phase=tp, scale=fx_sc, seed=13)
            )

        if fi > 0.02:
            overlay_fx.append(_flash_vignette_svg(w, h, tip_scr[0], tip_scr[1], fi))

    # --- 5. Vajra Hurl: charging corona -> forward camera lightning strike (front/3-4) OR across-screen flight (side)
    if fx.get("vajra_hurl_active"):
        _vp_raw = fx.get("vajra_phase", 0.0)
        vp = float(_vp_raw) if isinstance(_vp_raw, (int, float)) and math.isfinite(float(_vp_raw)) else 0.5
        tick = int(math.floor(vp * 24.0))
        if not fx.get("vajra_launched"):
            ch_i = fx.get("charge_intensity", 0.0)
            if ch_i > 0.05:
                extra_front.append(
                    _electric_corona_svg(tip_scr[0], tip_scr[1], radius=52.0, intensity=ch_i * 0.94, phase=vp, scale=fx_sc, seed=53)
                )
        elif fx.get("vajra_camera_strike"):
            fu = fx.get("vajra_flight_u", 0.0)
            v_mode = fx.get("vajra_view", "front")
            launch_x, launch_y = hn_scr[0], hn_scr[1]
            # Target sweeps forward toward camera center-lower-front (keeping Indra's face 100% clear!)
            x_drift = (fd * 175.0 * fu if v_mode == "three_quarter" else fd * 96.0 * fu) * fx_sc
            vx = launch_x + x_drift
            vy = launch_y + (48.0 * fu - math.sin(math.pi * fu) * 26.0) * fx_sc
            extra_front.append(
                _front_vajra_camera_strike_svg(
                    (launch_x, launch_y), vx, vy, fu, vp,
                    spin_deg=fx.get("vajra_spin_deg", 0.0), scale=fx_sc, facing=fd,
                )
            )
            if fu < 0.36:
                extra_front.append(
                    shots.impact_frame(
                        w=w, h=h, cx=launch_x, cy=launch_y,
                        t=fu / 0.36, color="#efe8d6", accent="#6b939c",
                        scale=0.48 * fx_sc, flash=(fu < 0.14), seed=61,
                    )
                )
            overlay_fx.append(_flash_vignette_svg(w, h, vx, vy, 0.55 * math.sin(math.pi * _clamp01(fu))))
        else:
            fu = fx.get("vajra_flight_u", 0.0)
            launch_x = hn_scr[0] + fd * 28.0 * fx_sc
            launch_y = hn_scr[1] - 18.0 * fx_sc
            travel = (36.0 + 585.0 * (fu ** 0.88)) * fx_sc
            vx = launch_x + fd * travel
            vy = launch_y - math.sin(math.pi * fu) * 84.0 * fx_sc - 12.0 * fu * fx_sc

            trail_pts = []
            n_tr = 11
            for j in range(n_tr):
                fj = max(0.0, fu - (n_tr - 1 - j) * 0.055)
                dj = (36.0 + 585.0 * (fj ** 0.88)) * fx_sc
                xj = launch_x + fd * dj
                yj = launch_y - math.sin(math.pi * fj) * 84.0 * fx_sc - 12.0 * fj * fx_sc
                trail_pts.append((xj, yj))

            plasma_d = cm._tapered_crescent_path(trail_pts, max_half_w=28.0 * fx_sc)
            extra_front.append(
                shots.motion_smear(
                    plasma_d,
                    color="#7aa2a6",
                    alpha=0.86 * (1.0 - 0.18 * fu),
                    width=34.0 * fx_sc,
                    edge_color="#f7edd8",
                    speed_streaks=True,
                )
            )
            inner_d = cm._tapered_crescent_path(trail_pts, max_half_w=12.0 * fx_sc)
            extra_front.append(f'<path d="{inner_d}" fill="#f7edd8" fill-opacity="{0.88 * (1.0 - 0.22 * fu):.3f}" stroke="none"/>')

            for t_idx in range(6):
                back_dist = (82.0 + t_idx * 52.0) * fx_sc
                spread_y = ((t_idx - 2.5) * 30.0 + (_hash01(t_idx + tick, 89) - 0.5) * 28.0) * fx_sc
                tx1 = vx - fd * back_dist
                ty1 = vy + spread_y
                t_pts = _jagged_bolt_points(
                    vx, vy, tx1, ty1,
                    segments=6, jitter=18.0 * fx_sc, seed=131 + t_idx * 17 + tick,
                )
                extra_front.append(
                    _bolt_svg(
                        t_pts,
                        core_w=3.2 * fx_sc, glow_w=9.8 * fx_sc, outer_w=20.0 * fx_sc,
                        alpha=0.92 * (1.0 - 0.14 * fu),
                    )
                )

            if fu < 0.34:
                extra_front.append(
                    shots.impact_frame(
                        w=w, h=h, cx=launch_x, cy=launch_y,
                        t=fu / 0.34, color="#efe8d6", accent="#6b939c",
                        scale=0.46 * fx_sc, flash=(fu < 0.14), seed=61,
                    )
                )

            extra_front.append(
                _electric_corona_svg(vx, vy, radius=48.0, intensity=0.90, phase=vp, scale=fx_sc, seed=97)
            )
            extra_front.append(
                _diamond_vajra_svg(vx, vy, rot_deg=fd * fx.get("vajra_spin_deg", 0.0), scale=1.08 * fx_sc, glowing=True)
            )

    return "".join(extra_back), "".join(extra_front), "".join(overlay_fx)


def blunt_frame(move, phase, figure_kwargs=None, w=1280, h=720, facing=1, sc=None,
                bg=None, ground=None, px=None, palette=None, boil=0, view="side", **move_kw):
    """Render a complete standalone SVG frame for any heavy Gada or Vajra move in `MOVES`.

    Parameters
    ----------
    move : str
        One of 'gada_shoulder_to_swing', 'gada_ground_smash', 'gada_windmill_whirl',
        'vajra_thunder_strike', 'vajra_hurl'.
    phase : float
        Normalized animation phase in [0.0, 1.0].
    figure_kwargs : dict | None
        Optional overrides merged onto the move's default warrior/deity Figure spec.
    w, h : int
        Output SVG viewport dimensions (default 1280x720).
    facing : int
        +1 (facing right) or -1 (facing left).
    sc : float | None
        Base figure scale at 720p (scales proportionally with `h`).
    bg : str | None
        Optional custom SVG backdrop string (defaults to dusk battlefield for Gada, storm sky for Vajra).
    ground : float | None
        Normalized ground Y position.
    px : float | None
        Optional horizontal anchor X in pixels.
    palette : str | None
        Optional backdrop palette override ('dusk', 'dawn', 'night', 'storm').
    boil : int
        Optional line-boil seed for crayon_human.scene.
    view : str
        Camera angle: 'side' (default, 100% backward compatible), 'front', or 'three_quarter'.
    """
    if move not in MOVES:
        raise ValueError(f"Unknown move '{move}'. Choose from: {tuple(MOVES)}")
    try:
        _ph = float(phase)
        phase = _ph if math.isfinite(_ph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5

    v = _normalize_view(view)
    W, H = int(w), int(h)
    res_k = H / 720.0
    if sc is None:
        if move == "vajra_thunder_strike":
            base_sc = 0.34
        elif move == "gada_ground_smash" and v in ("front", "three_quarter"):
            base_sc = 0.34
        else:
            base_sc = 0.38
    else:
        base_sc = float(sc)
    eff_sc = base_sc * res_k

    if ground is None:
        if move == "vajra_thunder_strike":
            eff_ground = 0.90
        elif move == "gada_ground_smash" and v in ("front", "three_quarter"):
            eff_ground = 0.84
        else:
            eff_ground = 0.88
    else:
        eff_ground = float(ground)
    gy = H * eff_ground
    fd = 1 if facing >= 0 else -1

    is_vajra = move.startswith("vajra_")
    if px is None:
        if v in ("front", "three_quarter"):
            if move == "vajra_hurl" and v == "three_quarter":
                px = W * (0.44 if fd > 0 else 0.56)
            else:
                px = W * 0.50
        else:
            if move == "vajra_hurl":
                px = W * (0.25 if fd > 0 else 0.75)
            elif move == "gada_shoulder_to_swing":
                px = W * (0.43 if fd > 0 else 0.57)
            elif move == "gada_ground_smash":
                px = W * (0.44 if fd > 0 else 0.56)
            elif move == "vajra_thunder_strike":
                px = W * (0.46 if fd > 0 else 0.54)
            else:
                px = W * 0.50

    state = MOVES[move](phase, facing=fd, view=v, **move_kw)

    spec = dict(DEFAULT_INDRA_SPEC if is_vajra else DEFAULT_GADA_HERO_SPEC)
    if figure_kwargs:
        spec.update(figure_kwargs)
    spec.pop("view", None)

    fig_uid = _uid("bvf")
    if v in ("front", "three_quarter"):
        res = _render_front_or_tq_fighter(state, px, gy, sc=eff_sc, fighter_spec=spec, uid=fig_uid, w=W, h=H)
    else:
        res = cm.render_fighter(state, px, gy, sc=eff_sc, fighter_spec=spec, uid=fig_uid, w=W, h=H)

    extra_back, extra_front, overlay_fx = _render_blunt_fx(state, px, gy, eff_sc, W, H, res)

    if bg is not None:
        bg_svg = bg
    elif palette == "storm" or (palette is None and is_vajra):
        fl_amt = state["fx_spec"].get("flash_intensity", 0.0)
        bg_svg = storm_backdrop(W, H, gy=gy, flash_amt=fl_amt)
    else:
        bg_svg = cm.combat_backdrop(W, H, gy=gy, palette=palette or "dusk")

    shake = 0.0
    fx = state["fx_spec"]
    if fx.get("vajra_thunder_strike") and fx.get("strike_intensity", 0.0) > 0.55:
        shake = 11.0 * res_k * fx["strike_intensity"]
    elif 0.0 <= fx.get("smash_impact_u", -1.0) <= 0.45:
        shake = 12.0 * res_k * (1.0 - fx["smash_impact_u"] / 0.45)
    elif 0.0 <= fx.get("swing_impact_u", -1.0) <= 0.35:
        shake = 9.0 * res_k * (1.0 - fx["swing_impact_u"] / 0.35)

    inner = (
        bg_svg
        + res["back_fx"] + extra_back
        + res["fig_svg"]
        + res["front_fx"] + extra_front
    )
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=float(phase) * 14.0)
    inner = inner + overlay_fx
    return scene([], bg=inner, w=W, h=H, boil=boil)


# ===========================================================================
# MUSEUM-GRADE BLUNT & THUNDER WEAPONS (v69.0.0)
# Warm grainy Shin-chan crayon palette: 0 pure black, 0 pure white, 0 neon, 0 cold cyan
# ===========================================================================

def _kundan_gem(cx, cy, r, fill_mid, fill_deep, fill_hi="#f7edd8", bezel=GOLD, ink=INK, uid_prefix="kg"):
    """Beaded gold kundan bezel with faceted cabochon gem and warm-ivory specular glint."""
    cx, cy, r = _fin(cx, 0.0), _fin(cy, 0.0), max(1.5, _fin(r, 6.0))
    gid = _uid(uid_prefix)
    br = r * 1.32
    sw = max(1.4, r * 0.24)
    return (
        f'<defs><radialGradient id="{gid}" cx="36%" cy="32%" r="68%">'
        f'<stop offset="0%" stop-color="{fill_hi}"/>'
        f'<stop offset="30%" stop-color="{fill_mid}"/>'
        f'<stop offset="78%" stop-color="{fill_deep}"/>'
        f'<stop offset="100%" stop-color="#3a2518"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{br:.1f}" fill="{bezel}" stroke="{ink}" stroke-width="{sw:.1f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{gid})" stroke="{ink}" stroke-width="{max(1.0, sw * 0.72):.1f}"/>'
        f'<ellipse cx="{cx - r * 0.28:.1f}" cy="{cy - r * 0.28:.1f}" rx="{max(1.0, r * 0.34):.1f}" ry="{max(0.8, r * 0.22):.1f}" '
        f'transform="rotate(-28 {cx - r * 0.28:.1f} {cy - r * 0.28:.1f})" fill="{fill_hi}" opacity="0.92" stroke="none"/>'
    )


def _collar_ring(y, half_w=19.0, half_h=9.0, metal_grad_id="", ink=INK, gem_col="#b82e2e"):
    """Engraved beveled gold/bronze shaft collar ring with beaded lips & central inset stud."""
    y, hw, hh = _fin(y, 0.0), _fin(half_w, 19.0), _fin(half_h, 9.0)
    fill_str = f"url(#{metal_grad_id})" if metal_grad_id else GOLD
    return (
        f'<rect x="{-hw:.1f}" y="{y - hh:.1f}" width="{hw * 2:.1f}" height="{hh * 2:.1f}" rx="{hh * 0.48:.1f}" '
        f'fill="{fill_str}" stroke="{ink}" stroke-width="4.2"/>'
        f'<line x1="{-hw + 4:.1f}" y1="{y - hh * 0.42:.1f}" x2="{hw - 4:.1f}" y2="{y - hh * 0.42:.1f}" '
        f'stroke="#f7edd8" stroke-width="2.1" opacity="0.82" stroke-linecap="round"/>'
        f'<line x1="{-hw + 4:.1f}" y1="{y + hh * 0.45:.1f}" x2="{hw - 4:.1f}" y2="{y + hh * 0.45:.1f}" '
        f'stroke="#61380c" stroke-width="2.2" opacity="0.78" stroke-linecap="round"/>'
        f'<circle cx="0" cy="{y:.1f}" r="{max(3.2, hh * 0.44):.1f}" fill="{gem_col}" stroke="{ink}" stroke-width="1.8"/>'
        f'<circle cx="{-1.2:.1f}" cy="{y - 1.2:.1f}" r="1.4" fill="#f7edd8" stroke="none"/>'
    )


def gada_kaumodaki_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Museum-grade Kaumodaki Gada (Vishnu's royal mace): sculpted 7-lobe fluted lotus-ribbed
    mace head, ornate multi-tiered kalasha finial crown, chased equatorial jewel belt, upturned
    lotus-petal neck collar with crimson silk tassels, engraved gold collar rings, diamond-quilted
    jeweled grip band, and flared lotus pommel."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("gkm")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#8c5a18"/>'
        f'<stop offset="26%" stop-color="#e8b640"/>'
        f'<stop offset="48%" stop-color="#f7edd8"/>'
        f'<stop offset="74%" stop-color="#d4a038"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_head" x1="0%" y1="10%" x2="100%" y2="85%">'
        f'<stop offset="0%" stop-color="#f5e6c4"/>'
        f'<stop offset="28%" stop-color="#e8b640"/>'
        f'<stop offset="62%" stop-color="#c98f32"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_rib_l" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="45%" stop-color="#e8c05c"/>'
        f'<stop offset="100%" stop-color="#9c6b1c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_rib_r" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#e0b44a"/>'
        f'<stop offset="60%" stop-color="#9c6b1c"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_belt" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="24%" stop-color="#e8b640"/>'
        f'<stop offset="50%" stop-color="#f7edd8"/>'
        f'<stop offset="76%" stop-color="#c98f32"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grip" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#5a1c1c"/>'
        f'<stop offset="35%" stop-color="#9e3b2e"/>'
        f'<stop offset="65%" stop-color="#7c3228"/>'
        f'<stop offset="100%" stop-color="#3a161c"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts = [defs]

    # 1. Tapered fluted royal golden shaft
    parts.append(
        f'<path d="M-13 -128 L13 -128 L10 132 L-10 132 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="-4.5" y1="-118" x2="-3.5" y2="122" stroke="#f7edd8" stroke-width="3.2" opacity="0.82" stroke-linecap="round"/>'
        f'<line x1="5.5" y1="-118" x2="4.2" y2="122" stroke="#61380c" stroke-width="2.4" opacity="0.65"/>'
    )

    # 2. Diamond-quilted crimson jeweled grip band (y = -48 to +12)
    parts.append(
        f'<rect x="-13.5" y="-48" width="27" height="60" rx="5" fill="url(#{u}_grip)" stroke="{INK}" stroke-width="4.4"/>'
        + "".join(
            f'<path d="M-12 {yg} L0 {yg + 10} L12 {yg} L0 {yg - 10} Z" fill="none" stroke="#e8b640" stroke-width="2.1" opacity="0.88"/>'
            f'<circle cx="0" cy="{yg}" r="2.2" fill="#f2d486" stroke="none"/>'
            for yg in (-36, -18, 0)
        )
    )

    # 3. Engraved gold collar rings with inset rubies
    parts.append(
        _collar_ring(-54, 21.0, 8.5, f"{u}_belt", INK, "#b82e2e")
        + _collar_ring(18, 20.0, 8.5, f"{u}_belt", INK, "#b82e2e")
        + _collar_ring(98, 19.0, 8.0, f"{u}_belt", INK, "#3a7d56")
    )

    # 4. Flared lotus-petal royal pommel with faceted ruby tip
    parts.append(
        f'<path d="M-16 128 L16 128 L34 142 Q0 174 -34 142 Z" fill="url(#{u}_belt)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-24 142 Q0 156 24 142" fill="none" stroke="#f7edd8" stroke-width="2.6" opacity="0.82"/>'
        f'<path d="M-10 132 Q-18 148 -24 142 M10 132 Q18 148 24 142 M0 132 V160" fill="none" stroke="#7c4e12" stroke-width="2.4" opacity="0.78"/>'
        + _kundan_gem(0, 164, 5.5, "#d6453a", "#6b0a14", uid_prefix=f"{u}_pg")
    )

    # 5. Ceremonial crimson silk tassels hanging from neck collar
    sw_t = _clamp(_fin(tassel_sway, 0.0), -18.0, 18.0)
    parts.append(
        f'<g class="kaumodaki-tassels">'
        f'<path d="M-12 -118 Q{-28 + sw_t * 0.5:.1f} -96 {-24 + sw_t:.1f} -72 M-6 -118 Q{-16 + sw_t * 0.4:.1f} -92 {-14 + sw_t * 0.8:.1f} -68" fill="none" stroke="#b82e2e" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M12 -118 Q{28 + sw_t * 0.5:.1f} -96 {24 + sw_t:.1f} -72 M6 -118 Q{16 + sw_t * 0.4:.1f} -92 {14 + sw_t * 0.8:.1f} -68" fill="none" stroke="#b82e2e" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="M-11 -116 Q{-24 + sw_t * 0.5:.1f} -96 {-21 + sw_t:.1f} -74 M11 -116 Q{24 + sw_t * 0.5:.1f} -96 {21 + sw_t:.1f} -74" fill="none" stroke="#e8b640" stroke-width="1.6" stroke-linecap="round" opacity="0.85"/>'
        f'<circle cx="{-24 + sw_t:.1f}" cy="-71" r="3.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="{-14 + sw_t * 0.8:.1f}" cy="-67" r="3.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="{24 + sw_t:.1f}" cy="-71" r="3.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="{14 + sw_t * 0.8:.1f}" cy="-67" r="3.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'</g>'
    )

    # 6. Sculpted 7-lobe fluted lotus-ribbed royal mace head
    parts.append(
        # Outer sculpted silhouette
        f'<path d="M0 -304 Q-78 -274 -76 -214 Q-74 -150 -28 -118 L28 -118 Q74 -150 76 -214 Q78 -274 0 -304 Z" '
        f'fill="url(#{u}_head)" stroke="{INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        # Individual sculpted convex flutes (left-lit, center-crowned, right-shaded)
        f'<path d="M0 -302 Q-64 -264 -62 -214 Q-60 -158 -22 -120 L-10 -120 Q-34 -160 -34 -214 Q-34 -266 0 -302 Z" '
        f'fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="2.6" opacity="0.92"/>'
        f'<path d="M0 -302 Q-34 -266 -34 -214 Q-34 -160 -10 -120 L10 -120 Q34 -160 34 -214 Q34 -266 0 -302 Z" '
        f'fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="2.8" opacity="0.96"/>'
        f'<path d="M0 -302 Q34 -266 34 -214 Q34 -160 10 -120 L22 -120 Q60 -158 62 -214 Q64 -264 0 -302 Z" '
        f'fill="url(#{u}_rib_r)" stroke="{INK}" stroke-width="2.6" opacity="0.90"/>'
        # Crisp warm-ivory specular flute ridges & warm-ink crevice bevels
        f'<path d="M-4 -294 Q-52 -254 -50 -214 Q-48 -164 -16 -126" fill="none" stroke="#f7edd8" stroke-width="3.8" opacity="0.88" stroke-linecap="round"/>'
        f'<path d="M-2 -294 Q-19 -254 -18 -214 Q-17 -164 -4 -126" fill="none" stroke="#f7edd8" stroke-width="3.2" opacity="0.85" stroke-linecap="round"/>'
        f'<path d="M2 -294 Q19 -254 18 -214 Q17 -164 4 -126" fill="none" stroke="#61380c" stroke-width="2.6" opacity="0.62" stroke-linecap="round"/>'
        f'<path d="M4 -294 Q52 -254 50 -214 Q48 -164 16 -126" fill="none" stroke="#4d2c18" stroke-width="2.8" opacity="0.66" stroke-linecap="round"/>'
    )

    # 7. Sculpted double-tier lotus-petal crown at neck & apex of mace head
    neck_petals = "".join(
        f'<path d="M{xx - 10} -118 Q{xx} -144 {xx + 10} -118 Q{xx} -110 {xx - 10} -118 Z" '
        f'fill="#f2d486" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<line x1="{xx}" y1="-118" x2="{xx}" y2="-134" stroke="#9c6b1c" stroke-width="1.6" opacity="0.75"/>'
        for xx in (-22, -11, 0, 11, 22)
    )
    apex_petals = "".join(
        f'<path d="M{xx - 9} -296 Q{xx} -274 {xx + 9} -296 Z" '
        f'fill="#f2d486" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        for xx in (-18, -6, 6, 18)
    )
    parts.append(neck_petals + apex_petals)

    # 8. Chased equatorial royal gold belt with kundan ruby, emerald & amber cabochons
    parts.append(
        f'<path d="M-75 -224 Q0 -200 75 -224 L74 -202 Q0 -178 -74 -202 Z" '
        f'fill="url(#{u}_belt)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-72 -221 Q0 -198 72 -221" fill="none" stroke="#f7edd8" stroke-width="2.5" opacity="0.86"/>'
        f'<path d="M-71 -205 Q0 -182 71 -205" fill="none" stroke="#61380c" stroke-width="2.5" opacity="0.76"/>'
        + "".join(
            f'<circle cx="{bx}" cy="{-212 + (1.0 - abs(bx)/75.0)*10:.1f}" r="2.3" fill="#f7edd8" stroke="{INK}" stroke-width="0.9"/>'
            for bx in (-62, -20, 20, 62)
        )
        + _kundan_gem(-42, -206, 7.2, "#549c6e", "#2d5c42", uid_prefix=f"{u}_gl")
        + _kundan_gem(42, -206, 7.2, "#549c6e", "#2d5c42", uid_prefix=f"{u}_gr")
        + _kundan_gem(0, -200, 12.2, "#d6453a", "#6b0a14", uid_prefix=f"{u}_gc")
    )

    # 9. Ornate multi-tiered lotus-kalasha finial crown
    parts.append(
        f'<path d="M-22 -298 Q0 -310 22 -298 L16 -312 Q0 -318 -16 -312 Z" fill="url(#{u}_belt)" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-12 -312 Q-16 -326 0 -354 Q16 -326 12 -312 Z" fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-5 -316 Q-6 -330 -1 -348" fill="none" stroke="#f7edd8" stroke-width="2.4" opacity="0.88" stroke-linecap="round"/>'
        + _kundan_gem(0, -358, 6.8, "#6888ad", "#2d4060", uid_prefix=f"{u}_fc")
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-gada-kaumodaki" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-gada-kaumodaki">{body}</g>'


def gada_hero_svg(f=None, scale=1.0, uid=None):
    """Museum-grade Bhima / Hanuman heavy war Gada: massive sculpted fluted golden-bronze
    lotus-ribbed head, embossed battle belt with kundan ruby, ornate lotus finial crown,
    rosewood-and-gold collared shaft, jeweled crimson grip wrap, and heavy lotus pommel."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("ghr")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_wood" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#4d2c18"/>'
        f'<stop offset="32%" stop-color="#8c5a32"/>'
        f'<stop offset="60%" stop-color="#a87042"/>'
        f'<stop offset="100%" stop-color="#3a2518"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_gold" x1="0%" y1="8%" x2="100%" y2="88%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="28%" stop-color="#e8b640"/>'
        f'<stop offset="68%" stop-color="#b87e24"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_band" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="30%" stop-color="#e8c05c"/>'
        f'<stop offset="52%" stop-color="#f7edd8"/>'
        f'<stop offset="76%" stop-color="#b87e24"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts = [defs]
    # Tapered rosewood shaft with bronze bevel & jeweled crimson grip
    parts.append(
        f'<path d="M-12 -156 L12 -156 L9 114 L-9 114 Z" fill="url(#{u}_wood)" stroke="{INK}" stroke-width="6.0" stroke-linejoin="round"/>'
        f'<line x1="-4" y1="-144" x2="-3" y2="104" stroke="#c98f32" stroke-width="2.4" opacity="0.58"/>'
        f'<rect x="-12" y="-36" width="24" height="58" rx="4" fill="#7c3228" stroke="{INK}" stroke-width="4.2"/>'
        + "".join(
            f'<path d="M-11 {yg} L11 {yg + 9} M11 {yg} L-11 {yg + 9}" stroke="#e8b640" stroke-width="2.2" opacity="0.86"/>'
            for yg in (-28, -14, 0, 12)
        )
        + _collar_ring(-138, 18.0, 7.5, f"{u}_band", INK, "#e29530")
        + _collar_ring(-42, 18.5, 7.5, f"{u}_band", INK, "#b82e2e")
        + _collar_ring(28, 17.5, 7.5, f"{u}_band", INK, "#b82e2e")
        + _collar_ring(92, 17.0, 7.0, f"{u}_band", INK, "#e29530")
    )

    # Heavy flared lotus-dome pommel
    parts.append(
        f'<path d="M-15 110 L15 110 L28 124 Q0 152 -28 124 Z" fill="url(#{u}_band)" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M-18 124 Q0 136 18 124" fill="none" stroke="#f7edd8" stroke-width="2.4" opacity="0.84"/>'
    )

    # Massive heroic 7-lobe fluted lotus-ribbed golden mace head
    parts.append(
        f'<path d="M-18 -148 Q-68 -184 -62 -254 Q-54 -316 0 -328 Q54 -316 62 -254 Q68 -184 18 -148 Z" '
        f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="7.2" stroke-linejoin="round"/>'
        # Sculpted ribs
        f'<path d="M0 -326 Q-44 -296 -42 -246 Q-40 -190 -12 -150" fill="none" stroke="#7c4e12" stroke-width="4.4" opacity="0.85"/>'
        f'<path d="M0 -326 Q-18 -296 -17 -246 Q-16 -190 -4 -150" fill="none" stroke="#7c4e12" stroke-width="3.6" opacity="0.78"/>'
        f'<path d="M0 -326 Q18 -296 17 -246 Q16 -190 4 -150" fill="none" stroke="#61380c" stroke-width="3.8" opacity="0.82"/>'
        f'<path d="M0 -326 Q44 -296 42 -246 Q40 -190 12 -150" fill="none" stroke="#4d2c18" stroke-width="4.4" opacity="0.85"/>'
        # Warm-ivory specular flute highlights
        f'<path d="M-4 -316 Q-50 -284 -48 -244 Q-46 -194 -16 -158" fill="none" stroke="#f7edd8" stroke-width="4.2" opacity="0.86" stroke-linecap="round"/>'
        f'<path d="M-2 -316 Q-24 -286 -23 -244 Q-22 -196 -6 -158" fill="none" stroke="#f7edd8" stroke-width="3.0" opacity="0.80" stroke-linecap="round"/>'
    )

    # Sculpted lotus neck collar & embossed equatorial battle band
    parts.append(
        "".join(
            f'<path d="M{xx - 9} -148 Q{xx} -170 {xx + 9} -148 Z" fill="#f2d486" stroke="{INK}" stroke-width="2.6"/>'
            for xx in (-18, -6, 6, 18)
        )
        + f'<path d="M-61 -252 Q0 -230 61 -252 L60 -232 Q0 -210 -60 -232 Z" '
          f'fill="url(#{u}_band)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        + f'<path d="M-57 -248 Q0 -227 57 -248" fill="none" stroke="#f7edd8" stroke-width="2.4" opacity="0.84"/>'
        + _kundan_gem(0, -231, 10.5, "#d6453a", "#6b0a14", uid_prefix=f"{u}_rg")
        + _kundan_gem(-34, -238, 6.2, "#e29530", "#7c4e12", uid_prefix=f"{u}_al")
        + _kundan_gem(34, -238, 6.2, "#e29530", "#7c4e12", uid_prefix=f"{u}_ar")
    )

    # Ornate lotus-bud finial crown
    parts.append(
        f'<path d="M-18 -324 Q0 -334 18 -324 L12 -336 Q0 -342 -12 -336 Z" fill="url(#{u}_band)" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-9 -336 Q-12 -348 0 -366 Q12 -348 9 -336 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.2"/>'
        + _kundan_gem(0, -342, 5.2, "#d6453a", "#6b0a14", uid_prefix=f"{u}_fg")
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-gada-hero" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-gada-hero">{body}</g>'


def gada_spiked_svg(f=None, scale=1.0, uid=None):
    """Museum-grade Spiked Asura Gada: forged warm-slate & burnished-bronze fluted war-globe,
    10 faceted pyramidal steel-bronze spikes with specular bevels, hammered bronze equatorial
    band with rivets, spiked demon-crown finial, leather-wrapped haft with engraved bronze collars."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("gsp")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#3a2518"/>'
        f'<stop offset="34%" stop-color="#6b4226"/>'
        f'<stop offset="68%" stop-color="#5a4636"/>'
        f'<stop offset="100%" stop-color="#2d2138"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_iron" cx="34%" cy="30%" r="68%">'
        f'<stop offset="0%" stop-color="#b5aa9c"/>'
        f'<stop offset="32%" stop-color="#756c6a"/>'
        f'<stop offset="72%" stop-color="#4c454c"/>'
        f'<stop offset="100%" stop-color="#2d2634"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_brz" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#61380c"/>'
        f'<stop offset="32%" stop-color="#c98f32"/>'
        f'<stop offset="56%" stop-color="#f2d486"/>'
        f'<stop offset="82%" stop-color="#9c6b1c"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts = [defs]

    # 1. Heavy bronze-strapped war haft with studded leather grip
    parts.append(
        f'<path d="M-13 -150 L13 -150 L11 132 L-11 132 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="-5" y1="-140" x2="-4" y2="122" stroke="#9a7e5c" stroke-width="2.6" opacity="0.55"/>'
        # Crimson-dark leather grip band with bronze diamond studs
        f'<rect x="-14" y="-38" width="28" height="68" rx="4" fill="#4d2424" stroke="{INK}" stroke-width="4.2"/>'
        + "".join(
            f'<path d="M-12 {yg} L12 {yg + 11} M12 {yg} L-12 {yg + 11}" stroke="#c98f32" stroke-width="2.0" opacity="0.78"/>'
            for yg in (-30, -14, 2, 16)
        )
        + _collar_ring(-124, 20.0, 8.0, f"{u}_brz", INK, "#dc8436")
        + _collar_ring(-44, 20.0, 8.0, f"{u}_brz", INK, "#b82e2e")
        + _collar_ring(36, 19.5, 8.0, f"{u}_brz", INK, "#b82e2e")
        + _collar_ring(102, 18.5, 7.5, f"{u}_brz", INK, "#dc8436")
    )

    # 2. Flanged iron-and-bronze war pommel with lower spike
    parts.append(
        f'<path d="M-16 130 L16 130 L30 144 Q0 174 -30 144 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M-6 158 L0 174 L6 158 Z" fill="#a89d90" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )

    # 3. 10 Radial faceted pyramidal spikes (behind globe rim)
    spikes = []
    for deg in (0, 36, 72, 108, 144, 216, 252, 288, 324):
        sp_h = 38.0 if deg == 0 else 30.0
        sp_w = 12.5 if deg == 0 else 10.5
        spikes.append(
            f'<g transform="translate(0 -204) rotate({deg}) translate(0 -56)">'
            # Bronze flanged spike collar base
            f'<rect x="{-sp_w * 1.1:.1f}" y="-4" width="{sp_w * 2.2:.1f}" height="8" rx="2.5" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="2.6"/>'
            # Left lit bevel facet
            f'<path d="M{-sp_w:.1f} -2 L0 {-sp_h:.1f} L0 -2 Z" fill="#c8beae" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            # Right shadow bevel facet
            f'<path d="M0 -2 L0 {-sp_h:.1f} L{sp_w:.1f} -2 Z" fill="#474046" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            # Warm-ivory specular cutting edge
            f'<line x1="{-sp_w * 0.58:.1f}" y1="-6" x2="-1" y2="{-sp_h + 5:.1f}" stroke="#f7edd8" stroke-width="1.8" opacity="0.85" stroke-linecap="round"/>'
            f'</g>'
        )
    parts.append("".join(spikes))

    # 4. Sculpted fluted forged-iron war globe
    parts.append(
        f'<circle cx="0" cy="-204" r="60" fill="url(#{u}_iron)" stroke="{INK}" stroke-width="7.2"/>'
        # Fluted vertical forged ribs
        f'<path d="M0 -263 Q-36 -204 0 -145 M0 -263 Q36 -204 0 -145 M0 -263 V-145" '
        f'fill="none" stroke="#2d2634" stroke-width="4.2" opacity="0.80"/>'
        f'<path d="M-2 -258 Q-38 -204 -4 -150" fill="none" stroke="#d9d0c0" stroke-width="4.4" opacity="0.72" stroke-linecap="round"/>'
        f'<path d="M-40 -238 Q-24 -256 -4 -258" fill="none" stroke="#f2dfc0" stroke-width="4.6" opacity="0.78" stroke-linecap="round"/>'
        # Forged bronze equatorial reinforcing band with rivets
        f'<path d="M-59 -212 Q0 -188 59 -212 L59 -196 Q0 -172 -59 -196 Z" '
        f'fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-55 -208 Q0 -186 55 -208" fill="none" stroke="#f7edd8" stroke-width="2.0" opacity="0.82"/>'
    )

    # 5. Sculpted bronze neck collar gripping the war globe
    parts.append(
        f'<path d="M-24 -144 Q0 -158 24 -144 L18 -134 Q0 -142 -18 -134 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.0"/>'
    )

    # 6. 5 Foreground-facing faceted pyramidal bosses (3D spikes pointing toward viewer)
    boss_pts = ((-28, -228, 10.5), (28, -228, 10.5), (-26, -178, 9.5), (26, -178, 9.5), (0, -200, 12.5))
    for bx, by, br in boss_pts:
        parts.append(
            f'<circle cx="{bx}" cy="{by}" r="{br * 1.18:.1f}" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="2.4"/>'
            f'<polygon points="{bx},{by - br:.1f} {bx - br:.1f},{by} {bx},{by + br:.1f} {bx + br:.1f},{by}" '
            f'fill="#a89d90" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<polygon points="{bx},{by - br:.1f} {bx - br:.1f},{by} {bx},{by}" fill="#f2dfc0" opacity="0.86" stroke="none"/>'
            f'<polygon points="{bx},{by} {bx + br:.1f},{by} {bx},{by + br:.1f}" fill="#362e38" opacity="0.82" stroke="none"/>'
        )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-gada-spiked" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-gada-spiked">{body}</g>'


def vajra_indra_svg(f=None, scale=1.0, uid=None, crackling=True):
    """Museum-grade Indra's Double-Pronged Vajra (Thunderbolt): faceted bronze/gold outer & inner
    curved prongs emerging from sculpted lotus jaws, chiseled diamond-cut central spears,
    crackling warm-amber core veins, double-lotus Padma-Pitha waist with kundan ruby core,
    and seamlessly joined ceremonial lower grip haft."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("vjr")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_gl" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="28%" stop-color="#e8b640"/>'
        f'<stop offset="52%" stop-color="#f7edd8"/>'
        f'<stop offset="78%" stop-color="#b87e24"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_br" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#f5e6c4"/>'
        f'<stop offset="35%" stop-color="#e0b44a"/>'
        f'<stop offset="74%" stop-color="#9c6b1c"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grip" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#4d2c18"/>'
        f'<stop offset="36%" stop-color="#8c5a32"/>'
        f'<stop offset="68%" stop-color="#6b4226"/>'
        f'<stop offset="100%" stop-color="#3a2518"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.52"/>'
        f'<stop offset="45%" stop-color="#e29530" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#dc8436" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    parts = [defs]

    # Seamless ceremonial lower haft joined via lotus ferrule (for hand grip at y=0)
    parts.append(
        f'<path d="M-8 14 L8 14 L7 108 L-7 108 Z" fill="url(#{u}_grip)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-7 48 L7 56 M7 48 L-7 56 M-7 66 L7 74 M7 66 L-7 74 M-7 84 L7 92 M7 84 L-7 92" '
        f'stroke="#e8b640" stroke-width="2.0" opacity="0.82"/>'
        + _collar_ring(38, 12.5, 6.0, f"{u}_gl", INK, "#e29530")
        + _collar_ring(106, 13.5, 6.5, f"{u}_gl", INK, "#b82e2e")
        + f'<path d="M-10 112 Q0 128 10 112 Z" fill="url(#{u}_gl)" stroke="{INK}" stroke-width="3.6"/>'
    )

    # Main Vajra assembly centered at y = -130
    inner = []
    if crackling:
        inner.append(f'<ellipse cx="0" cy="0" rx="68" ry="158" fill="url(#{u}_aura)" stroke="none"/>')

    for sy in (-1, 1):
        # Inner depth-shaded bronze prong pair (giving 3D 4-prong volume)
        for dx in (-1, 1):
            inner.append(
                f'<path d="M{dx * 10} {sy * 26} Q{dx * 38} {sy * 78} {dx * 12} {sy * 130} '
                f'Q{dx * 24} {sy * 78} {dx * 6} {sy * 30} Z" '
                f'fill="#8c5a18" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            )
        # Outer faceted gold/bronze prongs with dual-plane bevel shading
        for dx in (-1, 1):
            inner.append(
                f'<path d="M{dx * 17} {sy * 24} Q{dx * 66} {sy * 76} {dx * 19} {sy * 136} '
                f'Q{dx * 40} {sy * 76} {dx * 9} {sy * 30} Z" '
                f'fill="url(#{u}_br)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
                # Warm-ivory outer facet highlight
                f'<path d="M{dx * 20} {sy * 34} Q{dx * 54} {sy * 76} {dx * 22} {sy * 124}" '
                f'fill="none" stroke="#f7edd8" stroke-width="3.2" opacity="0.88" stroke-linecap="round"/>'
                # Warm-ink inner bevel facet groove
                f'<path d="M{dx * 14} {sy * 36} Q{dx * 42} {sy * 76} {dx * 16} {sy * 120}" '
                f'fill="none" stroke="#61380c" stroke-width="2.2" opacity="0.72" stroke-linecap="round"/>'
            )

    # Central faceted diamond-cut spear blades (top & bottom)
    inner.append(
        f'<path d="M-11 -122 L0 -174 L11 -122 L10 -24 H-10 Z M-11 122 L0 174 L11 122 L10 24 H-10 Z" '
        f'fill="url(#{u}_gl)" stroke="{INK}" stroke-width="5.6" stroke-linejoin="round"/>'
        # Right-half darker bevel plane for 4-sided diamond cut
        f'<path d="M0 -170 L10 -122 L9 -26 H0 Z M0 170 L10 122 L9 26 H0 Z" fill="#9c6b1c" opacity="0.46" stroke="none"/>'
        f'<line x1="0" y1="-166" x2="0" y2="-26" stroke="#f7edd8" stroke-width="2.4" opacity="0.88"/>'
        f'<line x1="0" y1="166" x2="0" y2="26" stroke="#f7edd8" stroke-width="2.4" opacity="0.88"/>'
    )

    # Crackling warm-amber core veins coursing along spine & bridging inner prongs
    if crackling:
        for sy in (-1, 1):
            inner.append(
                f'<path d="M0 {sy * 30} L6 {sy * 56} L-5 {sy * 86} L5 {sy * 116} L-2 {sy * 142} L0 {sy * 162}" '
                f'fill="none" stroke="#e29530" stroke-width="4.2" stroke-linecap="round" opacity="0.86"/>'
                f'<path d="M0 {sy * 30} L6 {sy * 56} L-5 {sy * 86} L5 {sy * 116} L-2 {sy * 142} L0 {sy * 162}" '
                f'fill="none" stroke="#f7edd8" stroke-width="1.8" stroke-linecap="round" opacity="0.96"/>'
                f'<path d="M-32 {sy * 76} L-14 {sy * 82} L0 {sy * 74} L15 {sy * 84} L32 {sy * 76}" '
                f'fill="none" stroke="#e29530" stroke-width="3.0" stroke-linecap="round" opacity="0.78"/>'
                f'<path d="M-32 {sy * 76} L-14 {sy * 82} L0 {sy * 74} L15 {sy * 84} L32 {sy * 76}" '
                f'fill="none" stroke="#f7edd8" stroke-width="1.3" stroke-linecap="round" opacity="0.92"/>'
            )

    # Sculpted double-lotus Padma-Pitha central waist & jeweled thunder core
    for sy in (-1, 1):
        inner.append(
            f'<path d="M-28 {sy * 22} Q-14 {sy * 38} 0 {sy * 26} Q14 {sy * 38} 28 {sy * 22} '
            f'L22 {sy * 14} H-22 Z" fill="#f2d486" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<line x1="-12" y1="{sy * 18}" x2="-14" y2="{sy * 29}" stroke="#9c6b1c" stroke-width="1.8"/>'
            f'<line x1="12" y1="{sy * 18}" x2="14" y2="{sy * 29}" stroke="#9c6b1c" stroke-width="1.8"/>'
        )
    inner.append(
        f'<ellipse rx="30" ry="22" fill="url(#{u}_gl)" stroke="{INK}" stroke-width="5.6"/>'
        f'<path d="M-26 -7 H26 M-26 7 H26" stroke="#7c4e12" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M-24 -11 H24" stroke="#f7edd8" stroke-width="2.0" opacity="0.82" stroke-linecap="round"/>'
        + _kundan_gem(0, 0, 9.2, "#e29530", "#8c1d24", uid_prefix=f"{u}_core")
    )

    parts.append(f'<g transform="translate(0 -130)">{"".join(inner)}</g>')
    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-vajra-indra" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-vajra-indra">{body}</g>'


def khatvanga_svg(f=None, scale=1.0, uid=None):
    """Museum-grade Khatvanga tantric staff: carved ivory cranium with warm-ink anatomical bevel
    shading & gold brow diadem, lotus-petal collar, fluttering crimson-gold silk streamers,
    faceted miniature trishula finial, and gold-collared jeweled haft."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("kht")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_wood" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#3a2518"/>'
        f'<stop offset="35%" stop-color="#6b4226"/>'
        f'<stop offset="72%" stop-color="#5a3620"/>'
        f'<stop offset="100%" stop-color="#2d2138"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="36%" stop-color="#e8b640"/>'
        f'<stop offset="56%" stop-color="#f7edd8"/>'
        f'<stop offset="100%" stop-color="#61380c"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_bone" cx="35%" cy="32%" r="70%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="55%" stop-color="#efe4cc"/>'
        f'<stop offset="100%" stop-color="#c8b496"/>'
        f'</radialGradient>'
        f'</defs>'
    )
    parts = [defs]
    # Shaft + crimson jeweled grip + gold collar rings
    parts.append(
        f'<rect x="-8" y="-256" width="16" height="340" rx="5" fill="url(#{u}_wood)" stroke="{INK}" stroke-width="5.6"/>'
        f'<line x1="-3" y1="-246" x2="-3" y2="74" stroke="#a87042" stroke-width="2.8" opacity="0.65"/>'
        f'<rect x="-9" y="-56" width="18" height="62" rx="4" fill="#7c3228" stroke="{INK}" stroke-width="3.6"/>'
        + "".join(_collar_ring(y, 13.0, 5.5, f"{u}_gold", INK, "#b82e2e") for y in (-220, -140, -60, 12, 74))
    )
    # Fluttering crimson silk streamers with gold trim
    parts.append(
        f'<path d="M-8 -240 Q-50 -214 -30 -156 Q-22 -136 -38 -118" fill="none" stroke="#9e3b2e" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="M-8 -240 Q-48 -214 -29 -156" fill="none" stroke="#e8b640" stroke-width="2.0" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="M8 -240 Q52 -210 36 -150 Q28 -130 44 -112" fill="none" stroke="#9e3b2e" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="M8 -240 Q50 -210 35 -150" fill="none" stroke="#e8b640" stroke-width="2.0" stroke-linecap="round" opacity="0.82"/>'
    )
    # Sculpted lotus-petal gold collar beneath cranium
    parts.append(
        f'<rect x="-20" y="-262" width="40" height="18" rx="6" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.8"/>'
        + "".join(
            f'<path d="M{xx - 7} -244 Q{xx} -232 {xx + 7} -244 Z" fill="#f2d486" stroke="{INK}" stroke-width="2.2"/>'
            for xx in (-12, 0, 12)
        )
    )
    # Carved ivory cranium with warm-ink shading & gold brow diadem
    parts.append(
        f'<path d="M-29 -268 Q-35 -320 0 -330 Q35 -320 29 -268 Q18 -252 0 -252 Q-18 -252 -29 -268 Z" '
        f'fill="url(#{u}_bone)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<path d="M-20 -278 Q-23 -312 -4 -322" fill="none" stroke="#f7edd8" stroke-width="4.2" opacity="0.86" stroke-linecap="round"/>'
        f'<path d="M-27 -308 Q0 -300 27 -308" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
        + _kundan_gem(0, -304, 4.4, "#d6453a", "#6b0a14", uid_prefix=f"{u}_bd")
        + f'<ellipse cx="-11" cy="-291" rx="6.8" ry="7.6" fill="{INK}" stroke="none"/>'
          f'<ellipse cx="11" cy="-291" rx="6.8" ry="7.6" fill="{INK}" stroke="none"/>'
          f'<path d="M-3.5 -277 L0 -285 L3.5 -277 Z" fill="{INK}" stroke="none"/>'
          f'<path d="M-13 -264 h26 M-7 -268 v8 M0 -268 v8 M7 -268 v8" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
    )
    # Faceted miniature trishula finial crown
    parts.append(
        f'<path d="M-22 -338 Q-20 -318 0 -325 Q20 -318 22 -338" fill="none" stroke="url(#{u}_gold)" stroke-width="6.2" stroke-linecap="round"/>'
        f'<path d="M-5 -328 L0 -374 L5 -328 Z" fill="#d9d0c0" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M-21 -336 L-25 -362 L-14 -340 Z M21 -336 L25 -362 L14 -340 Z" fill="#c8beae" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        + _kundan_gem(0, -326, 4.6, "#e29530", "#7c4e12", uid_prefix=f"{u}_tf")
    )
    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-khatvanga" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-khatvanga">{body}</g>'


def mudgara_svg(f=None, scale=1.0, uid=None):
    """Museum-grade Mudgara war-mallet/mace (drawn at 1.6x matching myth_devi.mudgara anchor):
    chiseled faceted warm-iron & bronze octagonal head, engraved bronze reinforcing straps,
    8 faceted pyramidal spikes, ornate crown spike, and gold-bronze collared jeweled haft."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0))) * 1.6
    u = uid or _uid("mdg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_wood" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#3a2518"/>'
        f'<stop offset="38%" stop-color="#7a4e2c"/>'
        f'<stop offset="100%" stop-color="#2d2138"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_brz" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#61380c"/>'
        f'<stop offset="40%" stop-color="#d4a038"/>'
        f'<stop offset="60%" stop-color="#f2d486"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    spikes = "".join(
        f'<g transform="translate(0 -170) rotate({a}) translate(0 -52)">'
        f'<path d="M-11 0 L0 -32 L0 0 Z" fill="#c8beae" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M0 0 L0 -32 L11 0 Z" fill="#474046" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'</g>'
        for a in range(0, 360, 45)
    )
    parts = [
        defs,
        f'<rect x="-10" y="-130" width="20" height="194" rx="5" fill="url(#{u}_wood)" stroke="{INK}" stroke-width="6.0"/>',
        _collar_ring(-104, 14.5, 6.0, f"{u}_brz", INK, "#dc8436"),
        _collar_ring(-20, 14.5, 6.0, f"{u}_brz", INK, "#b82e2e"),
        _collar_ring(24, 14.0, 6.0, f"{u}_brz", INK, "#b82e2e"),
        f'<path d="M-15 62 L15 62 L20 74 Q0 88 -20 74 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.4"/>',
        spikes,
        # Chiseled faceted octagonal war-mallet head
        f'<path d="M-54 -170 L-35 -225 L35 -225 L54 -170 L35 -115 L-35 -115 Z" fill="#5d5552" stroke="{INK}" stroke-width="6.8" stroke-linejoin="round"/>',
        # Lit left bevel planes
        f'<path d="M-54 -170 L-35 -225 L0 -225 L-18 -170 L0 -115 L-35 -115 Z" fill="#8a7f76" opacity="0.72" stroke="none"/>',
        # Shaded right bevel planes
        f'<path d="M54 -170 L35 -225 L18 -170 L35 -115 Z" fill="#362e38" opacity="0.68" stroke="none"/>',
        # Warm-ivory bevel highlight
        f'<path d="M-32 -220 L-48 -170 L-32 -120" fill="none" stroke="#f2dfc0" stroke-width="4.6" opacity="0.82" stroke-linecap="round"/>',
        # Engraved bronze cross-straps & central medallion
        f'<path d="M-34 -222 L34 -118 M34 -222 L-34 -118" stroke="url(#{u}_brz)" stroke-width="6.2" stroke-linecap="round"/>',
        f'<path d="M-34 -222 L34 -118 M34 -222 L-34 -118" stroke="{INK}" stroke-width="1.6" opacity="0.65"/>',
        _kundan_gem(0, -170, 9.5, "#e29530", "#8c1d24", uid_prefix=f"{u}_c"),
    ]
    return f'<g class="weapon-mudgara" transform="scale({sc:.4f})">{"".join(parts)}</g>'


# ===========================================================================
# DIVERSE INDIAN GADA / MACE ARSENAL (v70.0.0)
# 7 Iconic, Visually Unmistakable Variants with Clean (0, 0) Grip Anchors
# Warm grainy Shin-chan crayon palette: 0 pure black, 0 pure white, 0 neon, 0 cold cyan
# ===========================================================================

def bhima_lohagada_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Bhima's Lohagada: massive heavy dark iron-bronze war-gada with 6 thick riveted flanges,
    hammered bronze equatorial & crown bands, reinforced iron-oak haft, riveted war-grip,
    and heavy hexagonal iron-bronze counterweight pommel. Grip anchor at (0, 0)."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("blg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#2b2732"/>'
        f'<stop offset="30%" stop-color="#585258"/>'
        f'<stop offset="56%" stop-color="#78706e"/>'
        f'<stop offset="82%" stop-color="#3e3942"/>'
        f'<stop offset="100%" stop-color="#241e2b"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_iron" x1="0%" y1="8%" x2="100%" y2="88%">'
        f'<stop offset="0%" stop-color="#a49a90"/>'
        f'<stop offset="28%" stop-color="#68605e"/>'
        f'<stop offset="68%" stop-color="#3e3942"/>'
        f'<stop offset="100%" stop-color="#241e2b"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_flange_l" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#cdc3b6"/>'
        f'<stop offset="45%" stop-color="#78706e"/>'
        f'<stop offset="100%" stop-color="#3a353c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_flange_r" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#68605e"/>'
        f'<stop offset="55%" stop-color="#3e3942"/>'
        f'<stop offset="100%" stop-color="#241e2b"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_brz" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#593514"/>'
        f'<stop offset="28%" stop-color="#c98f32"/>'
        f'<stop offset="52%" stop-color="#edd08a"/>'
        f'<stop offset="78%" stop-color="#8c581c"/>'
        f'<stop offset="100%" stop-color="#472814"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grip" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#331c18"/>'
        f'<stop offset="38%" stop-color="#6b3b28"/>'
        f'<stop offset="72%" stop-color="#47271c"/>'
        f'<stop offset="100%" stop-color="#2b1918"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Extra-thick forged iron-core war shaft
    parts.append(
        f'<path d="M-16 -136 L16 -136 L13 128 L-13 128 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="6.4" stroke-linejoin="round"/>'
        f'<line x1="-6" y1="-126" x2="-4.5" y2="118" stroke="#b5aa9c" stroke-width="3.2" opacity="0.65" stroke-linecap="round"/>'
        f'<line x1="7" y1="-126" x2="5.5" y2="118" stroke="#241e2b" stroke-width="2.6" opacity="0.72"/>'
        # Wrapped dark war-leather grip centered at (0, 0)
        f'<rect x="-16.5" y="-44" width="33" height="84" rx="4" fill="url(#{u}_grip)" stroke="{INK}" stroke-width="4.6"/>'
        + "".join(
            f'<path d="M-15 {yg} Q0 {yg + 7} 15 {yg}" fill="none" stroke="#a87042" stroke-width="2.8" opacity="0.76"/>'
            f'<path d="M-15 {yg + 3} Q0 {yg + 10} 15 {yg + 3}" fill="none" stroke="#2b1918" stroke-width="2.0" opacity="0.72"/>'
            for yg in (-36, -22, -8, 6, 20, 32)
        )
        # Riveted hammered bronze collars
        + _collar_ring(-124, 24.0, 9.5, f"{u}_brz", INK, "#585258")
        + _collar_ring(-52, 23.0, 9.0, f"{u}_brz", INK, "#8c581c")
        + _collar_ring(48, 22.0, 9.0, f"{u}_brz", INK, "#8c581c")
        + _collar_ring(106, 21.0, 8.5, f"{u}_brz", INK, "#585258")
    )

    # 2. Heavy iron-bronze hexagonal counterweight pommel
    parts.append(
        f'<path d="M-20 124 L20 124 L36 144 L22 168 L-22 168 L-36 144 Z" fill="url(#{u}_iron)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<path d="M-20 124 L-36 144 L-22 168 L-6 168 L-14 144 Z" fill="#8f8680" opacity="0.58" stroke="none"/>'
        f'<path d="M-32 144 H32" stroke="url(#{u}_brz)" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M-32 144 H32" stroke="{INK}" stroke-width="1.8" opacity="0.72"/>'
        + "".join(
            f'<circle cx="{rx}" cy="144" r="3.0" fill="#edd08a" stroke="{INK}" stroke-width="1.4"/>'
            for rx in (-22, 0, 22)
        )
        + f'<path d="M-10 168 L0 178 L10 168 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
    )

    # 3. Massive broad forged iron core barrel-head + thick protruding riveted flanges
    parts.append(
        # Outer heavy forged iron silhouette (broader & weightier than Kaumodaki)
        f'<path d="M-32 -130 Q-84 -162 -82 -224 Q-80 -286 -26 -314 L26 -314 Q80 -286 82 -224 Q84 -162 32 -130 Z" '
        f'fill="url(#{u}_iron)" stroke="{INK}" stroke-width="7.4" stroke-linejoin="round"/>'
        # Protruding left & right riveted battle flanges
        f'<path d="M-64 -286 L-86 -264 L-88 -190 L-62 -152 L-50 -158 L-68 -194 L-68 -258 L-50 -280 Z" '
        f'fill="url(#{u}_flange_l)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M64 -286 L86 -264 L88 -190 L62 -152 L50 -158 L68 -194 L68 -258 L50 -280 Z" '
        f'fill="url(#{u}_flange_r)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        # Thick interior riveted vertical flanges (front-left, center, front-right)
        f'<path d="M-38 -304 Q-58 -224 -36 -136 L-22 -136 Q-40 -224 -22 -304 Z" '
        f'fill="url(#{u}_flange_l)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M-10 -312 L10 -312 L12 -132 L-12 -132 Z" '
        f'fill="url(#{u}_flange_l)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        f'<path d="M38 -304 Q58 -224 36 -136 L22 -136 Q40 -224 22 -304 Z" '
        f'fill="url(#{u}_flange_r)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        # Crisp warm-ivory metallic edge glints on flanges
        f'<path d="M-78 -258 L-80 -196" stroke="#f2dfc0" stroke-width="3.2" opacity="0.78" stroke-linecap="round"/>'
        f'<path d="M-33 -294 Q-48 -224 -30 -144" fill="none" stroke="#f2dfc0" stroke-width="3.0" opacity="0.76" stroke-linecap="round"/>'
        f'<line x1="-5" y1="-304" x2="-5" y2="-140" stroke="#f2dfc0" stroke-width="3.4" opacity="0.80" stroke-linecap="round"/>'
    )

    # 4. Double hammered bronze battle bands (upper & equatorial) with heavy forged rivets
    parts.append(
        # Lower/neck heavy bronze collar flange
        f'<path d="M-38 -134 Q0 -118 38 -134 L34 -116 Q0 -104 -34 -116 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        # Equatorial hammered bronze war-band
        f'<path d="M-82 -236 Q0 -212 82 -236 L82 -208 Q0 -184 -82 -208 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-78 -232 Q0 -209 78 -232" fill="none" stroke="#f5e6c4" stroke-width="2.6" opacity="0.82"/>'
        f'<path d="M-78 -212 Q0 -189 78 -212" fill="none" stroke="#472814" stroke-width="2.8" opacity="0.78"/>'
        # Upper crown bronze reinforcing band
        f'<path d="M-54 -292 Q0 -276 54 -292 L50 -276 Q0 -260 -50 -276 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        + "".join(
            f'<circle cx="{rx}" cy="{-218 + (1.0 - abs(rx)/82.0) * 14:.1f}" r="4.6" fill="#edd08a" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{rx - 1.2:.1f}" cy="{-219.2 + (1.0 - abs(rx)/82.0) * 14:.1f}" r="1.5" fill="#f7edd8" stroke="none"/>'
            for rx in (-66, -38, -14, 14, 38, 66)
        )
        + "".join(
            f'<circle cx="{rx}" cy="{-281 + (1.0 - abs(rx)/54.0) * 8:.1f}" r="3.4" fill="#edd08a" stroke="{INK}" stroke-width="1.6"/>'
            for rx in (-36, 0, 36)
        )
        # Flange rivet studs above & below belt
        + "".join(
            f'<circle cx="{rx}" cy="{ry}" r="3.0" fill="#c98f32" stroke="{INK}" stroke-width="1.4"/>'
            for rx in (-36, 0, 36) for ry in (-254, -172)
        )
    )

    # 5. Heavy domed iron-bronze war finial with forged crown spike
    parts.append(
        f'<path d="M-30 -312 Q0 -334 30 -312 L22 -328 Q0 -340 -22 -328 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-12 -328 L0 -362 L12 -328 Z" fill="url(#{u}_flange_l)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<line x1="-2" y1="-332" x2="-1" y2="-354" stroke="#f7edd8" stroke-width="2.2" opacity="0.86" stroke-linecap="round"/>'
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-bhima-lohagada" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-bhima-lohagada">{body}</g>'


def hanuman_suvarnagada_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Hanuman's Suvarnagada: radiant saffron-gold ribbed temple-gada with sacred sindoor
    center emblem, stepped temple-shikhara finial, braided vermilion silk grip wrap at (0, 0),
    and fluttering vermilion-saffron silk tassel with golden bells."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    sw_t = _clamp(_fin(tassel_sway, 0.0), -24.0, 24.0)
    u = uid or _uid("hsg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#8f3e10"/>'
        f'<stop offset="28%" stop-color="#e68c28"/>'
        f'<stop offset="52%" stop-color="#f7d47c"/>'
        f'<stop offset="78%" stop-color="#c9661a"/>'
        f'<stop offset="100%" stop-color="#6b2e0e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_head" x1="0%" y1="8%" x2="100%" y2="88%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="22%" stop-color="#f5c65c"/>'
        f'<stop offset="58%" stop-color="#e68c28"/>'
        f'<stop offset="86%" stop-color="#b85416"/>'
        f'<stop offset="100%" stop-color="#6b2e0e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_rib_l" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="40%" stop-color="#f5c65c"/>'
        f'<stop offset="100%" stop-color="#c9661a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_rib_r" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#e68c28"/>'
        f'<stop offset="60%" stop-color="#a64a12"/>'
        f'<stop offset="100%" stop-color="#5c280c"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_silk" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#8a1e1c"/>'
        f'<stop offset="35%" stop-color="#d4422a"/>'
        f'<stop offset="65%" stop-color="#b82e24"/>'
        f'<stop offset="100%" stop-color="#631618"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Fluttering vermilion-and-saffron silk banner tassel behind shaft (attached at upper neck collar)
    parts.append(
        f'<g class="hanuman-silk-tassel">'
        # Main broad fluttering vermilion silk streamer
        f'<path d="M12 -118 Q{54 + sw_t * 0.6:.1f} -92 {46 + sw_t:.1f} -44 Q{40 + sw_t * 1.15:.1f} -8 {62 + sw_t * 1.35:.1f} 26 '
        f'L{44 + sw_t * 1.25:.1f} 32 Q{26 + sw_t * 0.9:.1f} -6 {30 + sw_t * 0.75:.1f} -44 Q{34 + sw_t * 0.4:.1f} -86 8 -110 Z" '
        f'fill="#c43828" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        # Golden border stripe along fluttering silk
        f'<path d="M11 -115 Q{46 + sw_t * 0.55:.1f} -88 {39 + sw_t * 0.9:.1f} -44 Q{34 + sw_t * 1.05:.1f} -8 {53 + sw_t * 1.28:.1f} 26" '
        f'fill="none" stroke="#f5c65c" stroke-width="2.6" stroke-linecap="round" opacity="0.92"/>'
        # Secondary left saffron ribbon tail
        f'<path d="M-12 -118 Q{-44 + sw_t * 0.5:.1f} -96 {-36 + sw_t * 0.85:.1f} -58 Q{-30 + sw_t:.1f} -36 {-44 + sw_t * 1.15:.1f} -18 '
        f'L{-32 + sw_t * 1.05:.1f} -14 Q{-20 + sw_t * 0.8:.1f} -36 {-24 + sw_t * 0.65:.1f} -58 Q{-28 + sw_t * 0.35:.1f} -90 -8 -110 Z" '
        f'fill="#e68c28" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Golden tassel bells at ribbon tips
        f'<circle cx="{53 + sw_t * 1.3:.1f}" cy="31" r="5.0" fill="#f5c65c" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="{-38 + sw_t * 1.1:.1f}" cy="-14" r="4.4" fill="#f5c65c" stroke="{INK}" stroke-width="2.0"/>'
        f'</g>'
    )

    # 2. Radiant saffron-gold shaft + braided vermilion silk grip wrap centered at (0, 0)
    parts.append(
        f'<path d="M-13 -130 L13 -130 L10.5 130 L-10.5 130 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="-4.5" y1="-120" x2="-3.5" y2="120" stroke="#f7edd8" stroke-width="3.0" opacity="0.82" stroke-linecap="round"/>'
        # Braided vermilion silk grip wrap (y = -48 to +42)
        f'<rect x="-14.5" y="-48" width="29" height="90" rx="5" fill="url(#{u}_silk)" stroke="{INK}" stroke-width="4.4"/>'
        + "".join(
            f'<path d="M-13 {yg} L13 {yg + 14} M13 {yg} L-13 {yg + 14}" stroke="#f5c65c" stroke-width="2.8" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M-13 {yg + 2} L13 {yg + 16}" stroke="#8a1e1c" stroke-width="1.5" opacity="0.72"/>'
            f'<circle cx="0" cy="{yg + 7}" r="2.2" fill="#f7edd8" stroke="none"/>'
            for yg in (-42, -26, -10, 6, 22)
        )
        # Saffron-gold temple collar rings
        + _collar_ring(-118, 21.0, 8.5, f"{u}_shaft", INK, "#c43828")
        + _collar_ring(-54, 20.5, 8.0, f"{u}_shaft", INK, "#c43828")
        + _collar_ring(48, 20.0, 8.0, f"{u}_shaft", INK, "#c43828")
        + _collar_ring(106, 18.5, 7.5, f"{u}_shaft", INK, "#e68c28")
    )

    # 3. Temple lotus-bell saffron pommel with dangling vermilion mini-tassel
    parts.append(
        f'<path d="M-16 126 L16 126 L30 142 Q0 168 -30 142 Z" fill="url(#{u}_head)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-20 142 Q0 154 20 142" fill="none" stroke="#f7edd8" stroke-width="2.4" opacity="0.86"/>'
        f'<circle cx="0" cy="166" r="5.5" fill="#c43828" stroke="{INK}" stroke-width="2.2"/>'
    )

    # 4. Radiant saffron-gold deeply ribbed temple-domed mace head
    parts.append(
        # Broad scalloped temple-dome silhouette
        f'<path d="M0 -308 Q-80 -280 -78 -216 Q-76 -152 -26 -122 L26 -122 Q76 -152 78 -216 Q80 -280 0 -308 Z" '
        f'fill="url(#{u}_head)" stroke="{INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        # Deeply sculpted temple-melon ribs (5 bold convex lobes)
        f'<path d="M0 -306 Q-62 -268 -60 -216 Q-58 -160 -20 -124 L-9 -124 Q-32 -164 -32 -216 Q-32 -268 0 -306 Z" '
        f'fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="2.8" opacity="0.94"/>'
        f'<path d="M0 -306 Q-32 -268 -32 -216 Q-32 -164 -9 -124 L9 -124 Q32 -164 32 -216 Q32 -268 0 -306 Z" '
        f'fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="3.0" opacity="0.98"/>'
        f'<path d="M0 -306 Q32 -268 32 -216 Q32 -164 9 -124 L20 -124 Q58 -160 60 -216 Q62 -268 0 -306 Z" '
        f'fill="url(#{u}_rib_r)" stroke="{INK}" stroke-width="2.8" opacity="0.92"/>'
        # Radiant sun-gold specular ridges
        f'<path d="M-4 -296 Q-50 -258 -48 -216 Q-46 -166 -15 -130" fill="none" stroke="#f7edd8" stroke-width="4.2" opacity="0.90" stroke-linecap="round"/>'
        f'<path d="M-2 -296 Q-18 -258 -17 -216 Q-16 -166 -4 -130" fill="none" stroke="#f7edd8" stroke-width="3.4" opacity="0.88" stroke-linecap="round"/>'
        # Temple lotus-petal collar at neck
        + "".join(
            f'<path d="M{xx - 10} -122 Q{xx} -148 {xx + 10} -122 Q{xx} -114 {xx - 10} -122 Z" '
            f'fill="#f5c65c" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
            for xx in (-22, -11, 0, 11, 22)
        )
    )

    # 5. Embossed saffron-vermilion temple arch belt + sacred sindoor solar medallion
    parts.append(
        f'<path d="M-77 -226 Q0 -202 77 -226 L76 -202 Q0 -178 -76 -202 Z" fill="url(#{u}_silk)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-74 -223 Q0 -200 74 -223" fill="none" stroke="#f5c65c" stroke-width="3.2" opacity="0.92"/>'
        f'<path d="M-73 -205 Q0 -182 73 -205" fill="none" stroke="#f5c65c" stroke-width="3.0" opacity="0.90"/>'
        # Sacred golden sun-burst rosette & sindoor tilak emblem at center
        f'<circle cx="0" cy="-203" r="18" fill="#f5c65c" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="0" cy="-203" r="12.5" fill="#c43828" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-4.5 -210 Q0 -198 4.5 -210 M0 -212 V-194" fill="none" stroke="#f7edd8" stroke-width="2.8" stroke-linecap="round"/>'
        + _kundan_gem(-44, -208, 6.2, "#f0b248", "#8f3e10", uid_prefix=f"{u}_sl")
        + _kundan_gem(44, -208, 6.2, "#f0b248", "#8f3e10", uid_prefix=f"{u}_sr")
    )

    # 6. Stepped temple-shikhara kalasha finial crown
    parts.append(
        f'<path d="M-28 -302 Q0 -314 28 -302 L22 -316 Q0 -322 -22 -316 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-18 -316 L18 -316 L12 -330 L-12 -330 Z" fill="#f5c65c" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M-10 -330 Q-14 -344 0 -366 Q14 -344 10 -330 Z" fill="url(#{u}_rib_l)" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-368" r="5.0" fill="#c43828" stroke="{INK}" stroke-width="2.2"/>'
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-hanuman-suvarnagada" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-hanuman-suvarnagada">{body}</g>'


def duryodhana_vajragada_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Duryodhana's Vajragada: Royal Kaurava octagonal faceted steel-and-gold war-mace
    with crisp angular bevel planes, diamond-studded golden ridges, faceted royal spire finial,
    royal Hastinapura crimson velvet grip at (0, 0), and octagonal steel-gold pommel."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("dvg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_steel" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#464854"/>'
        f'<stop offset="28%" stop-color="#9c9ea6"/>'
        f'<stop offset="50%" stop-color="#ddd8cc"/>'
        f'<stop offset="76%" stop-color="#6c707c"/>'
        f'<stop offset="100%" stop-color="#353744"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#7c4e12"/>'
        f'<stop offset="30%" stop-color="#e8b640"/>'
        f'<stop offset="52%" stop-color="#f7edd8"/>'
        f'<stop offset="78%" stop-color="#b87e24"/>'
        f'<stop offset="100%" stop-color="#4d2c18"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_crim" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#4d1218"/>'
        f'<stop offset="36%" stop-color="#a82830"/>'
        f'<stop offset="68%" stop-color="#841c24"/>'
        f'<stop offset="100%" stop-color="#381018"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Faceted octagonal steel-and-gold shaft + royal crimson grip at (0, 0)
    parts.append(
        f'<path d="M-13 -134 L13 -134 L10.5 130 L-10.5 130 Z" fill="url(#{u}_steel)" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
        f'<line x1="0" y1="-128" x2="0" y2="124" stroke="#f7edd8" stroke-width="2.6" opacity="0.72"/>'
        # Royal crimson velvet grip with golden Kaurava chevron bands
        f'<rect x="-14" y="-48" width="28" height="90" rx="3" fill="url(#{u}_crim)" stroke="{INK}" stroke-width="4.4"/>'
        + "".join(
            f'<path d="M-13 {yg} L0 {yg + 9} L13 {yg}" fill="none" stroke="#e8b640" stroke-width="2.6" stroke-linejoin="round"/>'
            for yg in (-38, -22, -6, 10, 26)
        )
        # Sharp beveled gold-and-steel collars
        + _collar_ring(-124, 21.0, 8.0, f"{u}_gold", INK, "#f7edd8")
        + _collar_ring(-54, 20.5, 8.0, f"{u}_gold", INK, "#a82830")
        + _collar_ring(48, 20.0, 8.0, f"{u}_gold", INK, "#a82830")
        + _collar_ring(106, 18.5, 7.5, f"{u}_gold", INK, "#f7edd8")
    )

    # 2. Octagonal faceted steel-and-gold royal pommel
    parts.append(
        f'<path d="M-16 128 L16 128 L30 144 L16 164 L-16 164 L-30 144 Z" fill="url(#{u}_steel)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-16 128 L-30 144 L-16 164 L0 164 L-8 144 L0 128 Z" fill="#ccc7bc" opacity="0.55" stroke="none"/>'
        f'<path d="M-26 144 L0 156 L26 144 L0 132 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<polygon points="0,160 -7,172 0,180 7,172" fill="#f7edd8" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    )

    # 3. Crisp octagonal faceted steel-and-gold geometric mace head
    parts.append(
        # Bold angular 8-sided silhouette
        f'<polygon points="0,-312 -52,-282 -76,-216 -52,-152 -24,-128 24,-128 52,-152 76,-216 52,-282" '
        f'fill="url(#{u}_steel)" stroke="{INK}" stroke-width="7.0" stroke-linejoin="round"/>'
        # Individual crisp geometric steel bevel planes (left-lit, center-bright, right-shaded)
        f'<polygon points="0,-310 -50,-280 -73,-216 -50,-154 -22,-130 -12,-130 -32,-158 -40,-216 -30,-276" '
        f'fill="#b8b7bc" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<polygon points="0,-310 -30,-276 -40,-216 -32,-158 -12,-130 12,-130 32,-158 40,-216 30,-276" '
        f'fill="#dcd6c8" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<polygon points="0,-310 30,-276 40,-216 32,-158 12,-130 22,-130 50,-154 73,-216 50,-280" '
        f'fill="#565966" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        # Center vertical facet split (left light, right medium)
        f'<polygon points="0,-310 30,-276 40,-216 32,-158 12,-130 0,-130" fill="#9a9ca4" opacity="0.58" stroke="none"/>'
        # Crisp golden edge-ribs tracing the octagonal ridges
        f'<path d="M0 -310 L-30 -276 L-40 -216 L-32 -158 L-12 -130" fill="none" stroke="url(#{u}_gold)" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<path d="M0 -310 L30 -276 L40 -216 L32 -158 L12 -130" fill="none" stroke="url(#{u}_gold)" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<path d="M0 -310 L0 -130" fill="none" stroke="url(#{u}_gold)" stroke-width="5.2"/>'
        # Horizontal octagonal equatorial royal gold band
        f'<path d="M-75 -224 L-40 -208 L0 -204 L40 -208 L75 -224 L75 -208 L40 -192 L0 -188 L-40 -192 L-75 -208 Z" '
        f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        # Faceted royal crown neck collar
        f'<polygon points="-28,-128 -16,-142 0,-136 16,-142 28,-128 20,-118 -20,-118" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
    )

    # 4. Diamond-studded ridges (faceted champagne-ivory lozenge diamonds on ridges & belt)
    diamond_pts = (
        (-36, -246, 6.2), (36, -246, 6.2),
        (-36, -180, 5.8), (36, -180, 5.8),
        (0, -256, 7.2), (0, -168, 6.6),
        (-56, -212, 6.0), (56, -212, 6.0),
    )
    for dx, dy, dr in diamond_pts:
        parts.append(
            f'<polygon points="{dx},{dy - dr * 1.25:.1f} {dx - dr * 0.95:.1f},{dy} {dx},{dy + dr * 1.25:.1f} {dx + dr * 0.95:.1f},{dy}" '
            f'fill="#f7edd8" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<polygon points="{dx},{dy} {dx + dr * 0.95:.1f},{dy} {dx},{dy + dr * 1.25:.1f}" fill="#c4beb2" stroke="none"/>'
        )
    # Central royal crimson-and-diamond emblem
    parts.append(
        f'<polygon points="0,-212 -14,-196 0,-180 14,-196" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<polygon points="0,-206 -9,-196 0,-186 9,-196" fill="#a82830" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<polygon points="0,-202 -4,-196 0,-190 4,-196" fill="#f7edd8" stroke="none"/>'
    )

    # 5. Faceted royal Kaurava steel-and-gold diamond spire finial
    parts.append(
        f'<polygon points="-22,-306 0,-318 22,-306 14,-322 -14,-322" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        f'<polygon points="-10,-322 0,-368 10,-322" fill="#ddd8cc" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<polygon points="0,-368 10,-322 0,-322" fill="#6c707c" stroke="none"/>'
        f'<line x1="0" y1="-362" x2="0" y2="-324" stroke="#f7edd8" stroke-width="2.0"/>'
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-duryodhana-vajragada" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-duryodhana-vajragada">{body}</g>'


def asura_kantaka_gada_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Asura Kantaka Gada: spiked crimson-iron Asura war-mace bristling with 2.5D faceted
    pyramidal spikes, fierce sculpted Kirtimukha demon-mask collar beneath the war-globe,
    studded iron-crimson haft with grip anchor at (0, 0), and vicious spiked war-pommel."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("akg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_shaft" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#2c1820"/>'
        f'<stop offset="34%" stop-color="#5c282c"/>'
        f'<stop offset="68%" stop-color="#442028"/>'
        f'<stop offset="100%" stop-color="#22141e"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_ciron" cx="34%" cy="30%" r="68%">'
        f'<stop offset="0%" stop-color="#b85a4e"/>'
        f'<stop offset="30%" stop-color="#7c2d2e"/>'
        f'<stop offset="70%" stop-color="#4a1e26"/>'
        f'<stop offset="100%" stop-color="#26141e"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_brz" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#543014"/>'
        f'<stop offset="32%" stop-color="#c98f32"/>'
        f'<stop offset="56%" stop-color="#edd08a"/>'
        f'<stop offset="82%" stop-color="#8c581c"/>'
        f'<stop offset="100%" stop-color="#3d2212"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Crimson-iron war shaft + studded dark leather grip at (0, 0)
    parts.append(
        f'<path d="M-13 -128 L13 -128 L11 130 L-11 130 Z" fill="url(#{u}_shaft)" stroke="{INK}" stroke-width="6.0" stroke-linejoin="round"/>'
        f'<line x1="-4.5" y1="-118" x2="-3.5" y2="120" stroke="#9e4438" stroke-width="2.6" opacity="0.62"/>'
        f'<rect x="-14.5" y="-42" width="29" height="82" rx="4" fill="#3a161c" stroke="{INK}" stroke-width="4.4"/>'
        + "".join(
            f'<path d="M-13 {yg} L13 {yg + 12} M13 {yg} L-13 {yg + 12}" stroke="#c98f32" stroke-width="2.0" opacity="0.80"/>'
            f'<circle cx="0" cy="{yg + 6}" r="2.6" fill="#edd08a" stroke="{INK}" stroke-width="1.1"/>'
            for yg in (-36, -20, -4, 12, 24)
        )
        + _collar_ring(-50, 20.5, 8.0, f"{u}_brz", INK, "#9e3c36")
        + _collar_ring(46, 20.0, 8.0, f"{u}_brz", INK, "#9e3c36")
        + _collar_ring(106, 18.5, 7.5, f"{u}_brz", INK, "#e29530")
    )

    # 2. Spiked crimson-iron war pommel
    parts.append(
        f'<path d="M-16 128 L16 128 L30 144 Q0 166 -30 144 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M-8 156 L0 180 L8 156 Z" fill="#d8cfc0" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M0 156 L0 180 L8 156 Z" fill="#584e52" stroke="none"/>'
    )

    # 3. 9 Radial 2.5D beveled pyramidal spikes around crimson-iron war globe
    spikes = []
    for deg in (0, 38, 76, 114, 148, 212, 246, 284, 322):
        sp_h = 44.0 if deg == 0 else 33.0
        sp_w = 13.0 if deg == 0 else 10.5
        spikes.append(
            f'<g transform="translate(0 -226) rotate({deg}) translate(0 -58)">'
            f'<rect x="{-sp_w * 1.12:.1f}" y="-4" width="{sp_w * 2.24:.1f}" height="8" rx="2" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M{-sp_w:.1f} -2 L0 {-sp_h:.1f} L0 -2 Z" fill="#dfd5c4" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M0 -2 L0 {-sp_h:.1f} L{sp_w:.1f} -2 Z" fill="#4d3238" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<line x1="{-sp_w * 0.55:.1f}" y1="-6" x2="-1" y2="{-sp_h + 6:.1f}" stroke="#f7edd8" stroke-width="1.8" opacity="0.88" stroke-linecap="round"/>'
            f'</g>'
        )
    parts.append("".join(spikes))

    # 4. Fluted crimson-iron war-globe with bronze spiked equator band
    parts.append(
        f'<circle cx="0" cy="-226" r="61" fill="url(#{u}_ciron)" stroke="{INK}" stroke-width="7.2"/>'
        f'<path d="M0 -286 Q-36 -226 0 -166 M0 -286 Q36 -226 0 -166 M0 -286 V-166" fill="none" stroke="#2c1820" stroke-width="4.2" opacity="0.84"/>'
        f'<path d="M-3 -280 Q-38 -226 -4 -172" fill="none" stroke="#d8806c" stroke-width="4.2" opacity="0.62" stroke-linecap="round"/>'
        f'<path d="M-60 -234 Q0 -210 60 -234 L60 -216 Q0 -192 -60 -216 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        f'<path d="M-56 -230 Q0 -208 56 -230" fill="none" stroke="#f5e6c4" stroke-width="2.2" opacity="0.82"/>'
    )

    # 5. 5 Foreground 3D pyramidal boss spikes pointing out of globe
    for bx, by, br in ((-28, -252, 10.5), (28, -252, 10.5), (-28, -198, 9.5), (28, -198, 9.5), (0, -222, 13.0)):
        parts.append(
            f'<circle cx="{bx}" cy="{by}" r="{br * 1.18:.1f}" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="2.4"/>'
            f'<polygon points="{bx},{by - br:.1f} {bx - br:.1f},{by} {bx},{by + br:.1f} {bx + br:.1f},{by}" '
            f'fill="#c8beae" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<polygon points="{bx},{by - br:.1f} {bx - br:.1f},{by} {bx},{by}" fill="#f7edd8" opacity="0.88" stroke="none"/>'
            f'<polygon points="{bx},{by} {bx + br:.1f},{by} {bx},{by + br:.1f}" fill="#3a2028" opacity="0.84" stroke="none"/>'
        )

    # 6. Fierce sculpted Kirtimukha demon-mask collar gripping the neck (y = -170 to -118)
    parts.append(
        f'<g class="kirtimukha-collar">'
        # Curved bronze horns & flared lion-mane ears
        f'<path d="M-24 -158 Q-44 -172 -42 -148 Q-36 -136 -24 -140 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M24 -158 Q44 -172 42 -148 Q36 -136 24 -140 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        # Sculpted bronze Kirtimukha face shield
        f'<path d="M-28 -160 Q0 -174 28 -160 L26 -134 Q0 -116 -26 -134 Z" fill="url(#{u}_brz)" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        # Furrowed fierce brow ridge
        f'<path d="M-22 -154 Q-10 -146 0 -152 Q10 -146 22 -154" fill="none" stroke="{INK}" stroke-width="3.8" stroke-linecap="round"/>'
        # Glowing amber demon eyes
        f'<ellipse cx="-11" cy="-145" rx="5.5" ry="4.0" fill="#e89c30" stroke="{INK}" stroke-width="2.0"/>'
        f'<ellipse cx="11" cy="-145" rx="5.5" ry="4.0" fill="#e89c30" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-11" cy="-145" r="2.0" fill="#f7edd8" stroke="none"/>'
        f'<circle cx="11" cy="-145" r="2.0" fill="#f7edd8" stroke="none"/>'
        # Snarling jaw & curved ivory fangs clamping the shaft
        f'<path d="M-16 -134 Q0 -126 16 -134 Q0 -138 -16 -134 Z" fill="#4a161c" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-14 -135 L-11 -123 L-7 -133 Z M14 -135 L11 -123 L7 -133 Z" fill="#f7edd8" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'</g>'
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-asura-kantaka-gada" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-asura-kantaka-gada">{body}</g>'


def kubera_ratnagada_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Kubera's Ratnagada: ornate emerald-jade & antique-gold jeweled ceremonial mace
    with carved jade fluted urn head, antique-gold filigree cage ribs, navaratna kundan jewels,
    jeweled emerald-gold kalasha finial, emerald-velvet grip at (0, 0), and jade-gold pommel."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    u = uid or _uid("krg")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_gold" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#6b4412"/>'
        f'<stop offset="28%" stop-color="#d4a23c"/>'
        f'<stop offset="52%" stop-color="#f5e6c4"/>'
        f'<stop offset="78%" stop-color="#a67422"/>'
        f'<stop offset="100%" stop-color="#4d2c12"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_jade" x1="0%" y1="10%" x2="100%" y2="88%">'
        f'<stop offset="0%" stop-color="#a8d2b0"/>'
        f'<stop offset="26%" stop-color="#468c64"/>'
        f'<stop offset="68%" stop-color="#2d6448"/>'
        f'<stop offset="100%" stop-color="#1b3d2e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_jade_l" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#b8dcc0"/>'
        f'<stop offset="48%" stop-color="#468c64"/>'
        f'<stop offset="100%" stop-color="#24503a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_grip" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#1b3d2e"/>'
        f'<stop offset="38%" stop-color="#357452"/>'
        f'<stop offset="70%" stop-color="#24503a"/>'
        f'<stop offset="100%" stop-color="#173026"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Filigree antique-gold shaft + emerald-velvet jeweled grip at (0, 0)
    parts.append(
        f'<path d="M-12 -130 L12 -130 L10 130 L-10 130 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<line x1="-4" y1="-120" x2="-3" y2="120" stroke="#f7edd8" stroke-width="2.8" opacity="0.80" stroke-linecap="round"/>'
        # Emerald velvet grip with antique-gold diamond filigree & pearl studs
        f'<rect x="-13.5" y="-46" width="27" height="86" rx="5" fill="url(#{u}_grip)" stroke="{INK}" stroke-width="4.4"/>'
        + "".join(
            f'<path d="M-12 {yg} L0 {yg + 11} L12 {yg} L0 {yg - 11} Z" fill="none" stroke="#ebd07c" stroke-width="2.0" opacity="0.90"/>'
            f'<circle cx="0" cy="{yg}" r="2.6" fill="#f5ead4" stroke="{INK}" stroke-width="0.9"/>'
            for yg in (-34, -14, 6, 26)
        )
        # Pearl-beaded antique-gold collars with emerald/ruby jewels
        + _collar_ring(-120, 20.5, 8.5, f"{u}_gold", INK, "#468c64")
        + _collar_ring(-52, 20.0, 8.0, f"{u}_gold", INK, "#c93b34")
        + _collar_ring(46, 19.5, 8.0, f"{u}_gold", INK, "#c93b34")
        + _collar_ring(104, 18.5, 7.5, f"{u}_gold", INK, "#468c64")
    )

    # 2. Ornate emerald-jade & antique-gold lotus pommel
    parts.append(
        f'<path d="M-16 126 L16 126 L32 142 Q0 172 -32 142 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M-22 142 Q0 162 22 142 Q0 134 -22 142 Z" fill="url(#{u}_jade)" stroke="{INK}" stroke-width="2.6"/>'
        + _kundan_gem(0, 166, 6.2, "#468c64", "#1b3d2e", uid_prefix=f"{u}_pj")
    )

    # 3. Carved emerald-jade fluted treasure-urn mace head with antique-gold filigree cage
    parts.append(
        # Sculpted emerald-jade urn silhouette (elegant treasure-kalasha contour)
        f'<path d="M0 -306 Q-74 -282 -74 -218 Q-72 -154 -26 -122 L26 -122 Q72 -154 74 -218 Q74 -282 0 -306 Z" '
        f'fill="url(#{u}_jade)" stroke="{INK}" stroke-width="6.8" stroke-linejoin="round"/>'
        # Carved jade center lobe & luminous jade specular sheen
        f'<path d="M0 -304 Q-32 -266 -32 -218 Q-32 -164 -10 -124 L10 -124 Q32 -164 32 -218 Q32 -266 0 -304 Z" '
        f'fill="url(#{u}_jade_l)" stroke="{INK}" stroke-width="2.6"/>'
        f'<path d="M-4 -294 Q-54 -256 -52 -218 Q-50 -168 -16 -130" fill="none" stroke="#c8e6cc" stroke-width="4.4" opacity="0.72" stroke-linecap="round"/>'
        f'<path d="M-2 -294 Q-19 -256 -18 -218 Q-17 -168 -4 -130" fill="none" stroke="#f5ead4" stroke-width="3.2" opacity="0.78" stroke-linecap="round"/>'
        # Ornate antique-gold filigree cage ribs embracing the jade head
        f'<path d="M0 -304 Q-62 -266 -60 -218 Q-58 -160 -20 -124" fill="none" stroke="url(#{u}_gold)" stroke-width="6.2" stroke-linecap="round"/>'
        f'<path d="M0 -304 Q-32 -266 -32 -218 Q-32 -164 -10 -124" fill="none" stroke="url(#{u}_gold)" stroke-width="5.6" stroke-linecap="round"/>'
        f'<path d="M0 -304 Q32 -266 32 -218 Q32 -164 10 -124" fill="none" stroke="url(#{u}_gold)" stroke-width="5.6" stroke-linecap="round"/>'
        f'<path d="M0 -304 Q62 -266 60 -218 Q58 -160 20 -124" fill="none" stroke="url(#{u}_gold)" stroke-width="6.2" stroke-linecap="round"/>'
        # Upturned antique-gold lotus calyx at neck & scalloped crown
        + "".join(
            f'<path d="M{xx - 10} -122 Q{xx} -150 {xx + 10} -122 Q{xx} -114 {xx - 10} -122 Z" '
            f'fill="url(#{u}_gold)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
            for xx in (-22, -11, 0, 11, 22)
        )
    )

    # 4. Jeweled Navaratna equatorial antique-gold filigree belt (pearl, ruby, emerald, sapphire, topaz)
    parts.append(
        f'<path d="M-74 -228 Q0 -204 74 -228 L73 -204 Q0 -180 -73 -204 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-70 -224 Q0 -202 70 -224" fill="none" stroke="#f7edd8" stroke-width="2.4" opacity="0.86"/>'
        # Pearl beading along top and bottom rim of belt
        + "".join(
            f'<circle cx="{bx}" cy="{-223 + (1.0 - abs(bx)/74.0)*12:.1f}" r="2.6" fill="#f5ead4" stroke="{INK}" stroke-width="0.9"/>'
            f'<circle cx="{bx}" cy="{-205 + (1.0 - abs(bx)/74.0)*12:.1f}" r="2.6" fill="#f5ead4" stroke="{INK}" stroke-width="0.9"/>'
            for bx in (-58, -24, 24, 58)
        )
        # Navaratna kundan gems
        + _kundan_gem(-42, -210, 7.2, "#c93b34", "#6b1218", uid_prefix=f"{u}_nr")
        + _kundan_gem(42, -210, 7.2, "#527296", "#263854", uid_prefix=f"{u}_ns")
        + _kundan_gem(0, -204, 12.2, "#468c64", "#1b3d2e", uid_prefix=f"{u}_ne")
        + _kundan_gem(0, -258, 7.5, "#e29a32", "#7c4e12", uid_prefix=f"{u}_nt")
    )

    # 5. Jewel-crowned antique-gold & emerald-jade kalasha treasure finial
    parts.append(
        f'<path d="M-24 -300 Q0 -314 24 -300 L16 -316 Q0 -322 -16 -316 Z" fill="url(#{u}_gold)" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-12 -316 Q-18 -332 0 -358 Q18 -332 12 -316 Z" fill="url(#{u}_jade_l)" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        + _kundan_gem(0, -360, 7.0, "#c93b34", "#6b1218", uid_prefix=f"{u}_fk")
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-kubera-ratnagada" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-kubera-ratnagada">{body}</g>'


def shiva_khatvanga_svg(f=None, scale=1.0, uid=None, tassel_sway=0.0):
    """Shiva's Sacred Khatvanga: Shaiva ascetic staff-mace in carved sandalwood & ash-bronze
    with sacred vibhuti-striped lotus-club head, bold Trishula (trident) & Chandrashekhara
    (crescent moon) finial, tied hourglass Damaru drum with fluttering saffron-crimson tassels,
    rudraksha-beaded collars, and woven saffron grip at (0, 0)."""
    sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    sw_t = _clamp(_fin(tassel_sway, 0.0), -22.0, 22.0)
    u = uid or _uid("skv")
    defs = (
        f'<defs>'
        f'<linearGradient id="{u}_wood" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#3d2418"/>'
        f'<stop offset="32%" stop-color="#8c5a32"/>'
        f'<stop offset="58%" stop-color="#b57d50"/>'
        f'<stop offset="100%" stop-color="#2d1a14"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_ash" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#4e4a52"/>'
        f'<stop offset="32%" stop-color="#bab4ac"/>'
        f'<stop offset="55%" stop-color="#f2ece0"/>'
        f'<stop offset="82%" stop-color="#7c767a"/>'
        f'<stop offset="100%" stop-color="#38343e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_cop" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#6b3812"/>'
        f'<stop offset="32%" stop-color="#d48a34"/>'
        f'<stop offset="54%" stop-color="#f2d486"/>'
        f'<stop offset="82%" stop-color="#9e5a1e"/>'
        f'<stop offset="100%" stop-color="#4d2610"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    parts = [defs]

    # 1. Carved sacred sandalwood staff-mace haft + saffron-cotton grip wrap at (0, 0)
    parts.append(
        f'<path d="M-10.5 -186 L10.5 -186 L9 138 L-9 138 Z" fill="url(#{u}_wood)" stroke="{INK}" stroke-width="5.6" stroke-linejoin="round"/>'
        f'<line x1="-3.5" y1="-176" x2="-3" y2="128" stroke="#d4a26c" stroke-width="2.6" opacity="0.65" stroke-linecap="round"/>'
        # Woven saffron ascetic cloth grip wrap at (0, 0)
        f'<rect x="-12" y="-44" width="24" height="84" rx="4" fill="#c44428" stroke="{INK}" stroke-width="4.2"/>'
        + "".join(
            f'<path d="M-11 {yg} Q0 {yg + 6} 11 {yg}" fill="none" stroke="#f2b852" stroke-width="2.4" opacity="0.88"/>'
            for yg in (-36, -22, -8, 6, 20, 32)
        )
        # Rudraksha bead rings & copper-gold collars
        + _collar_ring(-50, 17.5, 7.0, f"{u}_cop", INK, "#6b3812")
        + _collar_ring(46, 17.0, 7.0, f"{u}_cop", INK, "#6b3812")
        + _collar_ring(112, 16.0, 6.5, f"{u}_cop", INK, "#c44428")
        # Rudraksha prayer beads ringing the upper & lower grip collars
        + "".join(
            f'<circle cx="{bx}" cy="-61" r="4.2" fill="#7c4224" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{bx}" cy="57" r="4.0" fill="#7c4224" stroke="{INK}" stroke-width="1.6"/>'
            for bx in (-12, -4, 4, 12)
        )
    )

    # 2. Tapered sacred ash-bronze & copper ferrule pommel
    parts.append(
        f'<path d="M-13 136 L13 136 L18 150 L0 174 L-18 150 Z" fill="url(#{u}_cop)" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        f'<line x1="0" y1="142" x2="0" y2="166" stroke="#f7edd8" stroke-width="2.0" opacity="0.80"/>'
    )

    # 3. Tied Damaru (sacred hourglass drum) with fluttering saffron-crimson tassels (y = -172..-118)
    parts.append(
        f'<g class="shiva-damaru-tassels">'
        # Fluttering sacred saffron-crimson cloth streamers knotted beneath the mace head
        f'<path d="M-10 -158 Q{-52 + sw_t * 0.5:.1f} -132 {-42 + sw_t:.1f} -78 Q{-36 + sw_t * 1.15:.1f} -52 {-52 + sw_t * 1.3:.1f} -32" '
        f'fill="none" stroke="#c44428" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M-10 -158 Q{-50 + sw_t * 0.5:.1f} -132 {-40 + sw_t:.1f} -78" fill="none" stroke="#f2b852" stroke-width="2.2" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M10 -158 Q{54 + sw_t * 0.55:.1f} -128 {46 + sw_t:.1f} -74 Q{40 + sw_t * 1.15:.1f} -48 {56 + sw_t * 1.3:.1f} -28" '
        f'fill="none" stroke="#e28230" stroke-width="6.6" stroke-linecap="round"/>'
        f'<path d="M10 -158 Q{52 + sw_t * 0.55:.1f} -128 {44 + sw_t:.1f} -74" fill="none" stroke="#f7edd8" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>'
        # Hourglass Damaru drum tied horizontally across the upper collar
        f'<g transform="translate(0 -158) rotate({-8.0 + sw_t * 0.25:.1f})">'
        f'<path d="M-38 -16 L-8 -5 L8 -5 L38 -16 L38 16 L8 5 L-8 5 L-38 16 Z" fill="url(#{u}_cop)" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        f'<ellipse cx="-38" cy="0" rx="5.5" ry="16" fill="#eadbc0" stroke="{INK}" stroke-width="3.2"/>'
        f'<ellipse cx="38" cy="0" rx="5.5" ry="16" fill="#eadbc0" stroke="{INK}" stroke-width="3.2"/>'
        # Criss-cross lacing cords on Damaru
        f'<path d="M-34 -12 L-10 -4 M-34 12 L-10 4 M34 -12 L10 -4 M34 12 L10 4" stroke="#f7edd8" stroke-width="1.6" opacity="0.85"/>'
        # Knotted striker cords & beads hanging from Damaru waist
        f'<path d="M0 5 Q{-14 + sw_t * 0.3:.1f} 20 {-22 + sw_t * 0.4:.1f} 30 M0 5 Q{14 + sw_t * 0.3:.1f} 20 {22 + sw_t * 0.4:.1f} 30" '
        f'fill="none" stroke="#c44428" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="{-22 + sw_t * 0.4:.1f}" cy="31" r="4.0" fill="#f2d486" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="{22 + sw_t * 0.4:.1f}" cy="31" r="4.0" fill="#f2d486" stroke="{INK}" stroke-width="1.8"/>'
        f'<rect x="-9" y="-8" width="18" height="16" rx="3" fill="#c44428" stroke="{INK}" stroke-width="2.6"/>'
        f'</g>'
        f'</g>'
    )

    # 4. Sacred ash-bronze & lotus-petal clubbed mace head with Tripundra (3 vibhuti stripes)
    parts.append(
        # Sculpted lotus-bulb mace head (y = -268 to -182)
        f'<path d="M0 -272 Q-46 -256 -44 -222 Q-42 -192 -18 -180 L18 -180 Q42 -192 44 -222 Q46 -256 0 -272 Z" '
        f'fill="url(#{u}_ash)" stroke="{INK}" stroke-width="6.2" stroke-linejoin="round"/>'
        # Left highlight sheen
        f'<path d="M-6 -262 Q-34 -244 -32 -220 Q-30 -198 -12 -186" fill="none" stroke="#f7edd8" stroke-width="4.2" opacity="0.86" stroke-linecap="round"/>'
        # Copper-gold lotus calyx at base of mace head
        + "".join(
            f'<path d="M{xx - 8} -180 Q{xx} -198 {xx + 8} -180 Q{xx} -174 {xx - 8} -180 Z" '
            f'fill="url(#{u}_cop)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            for xx in (-14, 0, 14)
        )
        # Sacred Tripundra (three horizontal vibhuti ash stripes + crimson bindu)
        + f'<path d="M-24 -236 Q0 -231 24 -236 M-26 -226 Q0 -221 26 -226 M-24 -216 Q0 -211 24 -216" '
          f'fill="none" stroke="#f7edd8" stroke-width="4.2" stroke-linecap="round"/>'
          f'<path d="M-24 -236 Q0 -231 24 -236 M-26 -226 Q0 -221 26 -226 M-24 -216 Q0 -211 24 -216" '
          f'fill="none" stroke="{INK}" stroke-width="1.2" opacity="0.45" stroke-linecap="round"/>'
          f'<circle cx="0" cy="-224" r="5.0" fill="#c43828" stroke="{INK}" stroke-width="1.8"/>'
    )

    # 5. Bold Trishula (Trident) & Chandrashekhara (Crescent Moon) Finial Crown (y = -270..-372)
    parts.append(
        # Copper-gold crown seat
        f'<path d="M-20 -268 Q0 -280 20 -268 L14 -282 Q0 -288 -14 -282 Z" fill="url(#{u}_cop)" stroke="{INK}" stroke-width="3.8"/>'
        # Luminous warm-ivory Crescent Moon (Chandrashekhara) cradling the trident base
        f'<path d="M-46 -324 Q-34 -276 0 -276 Q34 -276 46 -324 Q28 -294 0 -294 Q-28 -294 -46 -324 Z" fill="#f7edd8" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        # Outer curved trident prongs (faceted warm silver-ash)
        f'<path d="M-12 -284 Q-44 -296 -46 -336 L-56 -354 L-32 -334 Q-28 -304 -6 -292 Z" fill="url(#{u}_ash)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M12 -284 Q44 -296 46 -336 L56 -354 L32 -334 Q28 -304 6 -292 Z" fill="url(#{u}_ash)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        # Central spear blade of Trishula
        f'<path d="M-10 -286 L0 -372 L10 -286 Z" fill="url(#{u}_ash)" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M0 -372 L10 -286 L0 -286 Z" fill="#6b666e" opacity="0.52" stroke="none"/>'
        f'<line x1="0" y1="-364" x2="0" y2="-290" stroke="#f7edd8" stroke-width="2.4" opacity="0.90"/>'
        + _kundan_gem(0, -286, 5.4, "#e28230", "#7c2e14", uid_prefix=f"{u}_tc")
    )

    body = "".join(parts)
    if abs(sc - 1.0) > 1e-4:
        return f'<g class="weapon-shiva-khatvanga" transform="scale({sc:.4f})">{body}</g>'
    return f'<g class="weapon-shiva-khatvanga">{body}</g>'


GADA_VARIANTS = {
    "kaumodaki": {
        "builder": gada_kaumodaki_svg,
        "label": "Kaumodaki",
        "subtitle": "7-Lobe Celestial Lotus",
        "primary_wielder": "VISHNU",
        "wielders": ("Vishnu", "Krishna", "Narayana", "Varaha"),
        "prop_key": "gada_kaumodaki",
        "accent": "#c98f32",
        "badge_bg": "#9c6b1c",
    },
    "bhima_lohagada": {
        "builder": bhima_lohagada_svg,
        "label": "Lohagada",
        "subtitle": "Riveted Iron-Bronze",
        "primary_wielder": "BHIMA",
        "wielders": ("Bhima", "Balarama", "Ghatotkacha"),
        "prop_key": "bhima_lohagada",
        "accent": "#585258",
        "badge_bg": "#4a434a",
    },
    "hanuman_suvarnagada": {
        "builder": hanuman_suvarnagada_svg,
        "label": "Suvarnagada",
        "subtitle": "Saffron Temple Ribbed",
        "primary_wielder": "HANUMAN",
        "wielders": ("Hanuman", "Sugriva", "Vali", "Jambavan"),
        "prop_key": "hanuman_suvarnagada",
        "accent": "#d45424",
        "badge_bg": "#b8441c",
    },
    "duryodhana_vajragada": {
        "builder": duryodhana_vajragada_svg,
        "label": "Vajragada",
        "subtitle": "Octagonal Steel-Gold",
        "primary_wielder": "DURYODHANA",
        "wielders": ("Duryodhana", "Dushasana", "Jarasandha", "Shalya"),
        "prop_key": "duryodhana_vajragada",
        "accent": "#7c222a",
        "badge_bg": "#7c222a",
    },
    "asura_kantaka_gada": {
        "builder": asura_kantaka_gada_svg,
        "label": "Kantaka Gada",
        "subtitle": "Kirtimukha Spiked Iron",
        "primary_wielder": "ASURA",
        "wielders": ("Ravana", "Kumbhakarna", "Mahishasura", "Hiranyaksha", "Raktabija"),
        "prop_key": "asura_kantaka_gada",
        "accent": "#6b242c",
        "badge_bg": "#5c1c24",
    },
    "kubera_ratnagada": {
        "builder": kubera_ratnagada_svg,
        "label": "Ratnagada",
        "subtitle": "Emerald-Jade Filigree",
        "primary_wielder": "KUBERA",
        "wielders": ("Kubera", "Yaksha Guardians", "Manibhadra"),
        "prop_key": "kubera_ratnagada",
        "accent": "#2d6448",
        "badge_bg": "#265840",
    },
    "shiva_khatvanga": {
        "builder": shiva_khatvanga_svg,
        "label": "Khatvanga",
        "subtitle": "Trishula &amp; Damaru Staff",
        "primary_wielder": "SHIVA",
        "wielders": ("Shiva", "Kala Bhairava", "Virabhadra", "Shiva Ganas"),
        "prop_key": "shiva_khatvanga",
        "accent": "#7c4224",
        "badge_bg": "#6e381c",
    },
}

_GADA_VARIANT_ALIASES = {
    "vishnu": "kaumodaki",
    "gada_kaumodaki": "kaumodaki",
    "bhima": "bhima_lohagada",
    "lohagada": "bhima_lohagada",
    "gada_bhima": "bhima_lohagada",
    "hanuman": "hanuman_suvarnagada",
    "suvarnagada": "hanuman_suvarnagada",
    "gada_hanuman": "hanuman_suvarnagada",
    "duryodhana": "duryodhana_vajragada",
    "vajragada": "duryodhana_vajragada",
    "gada_duryodhana": "duryodhana_vajragada",
    "asura": "asura_kantaka_gada",
    "kantaka": "asura_kantaka_gada",
    "kantaka_gada": "asura_kantaka_gada",
    "gada_asura": "asura_kantaka_gada",
    "gada_spiked": "asura_kantaka_gada",
    "kubera": "kubera_ratnagada",
    "ratnagada": "kubera_ratnagada",
    "gada_kubera": "kubera_ratnagada",
    "shiva": "shiva_khatvanga",
    "khatvanga": "shiva_khatvanga",
}


def get_gada_variant(variant="kaumodaki", scale=1.0, uid=None, f=None, tassel_sway=0.0, **kwargs):
    """Unified dispatcher returning the SVG <g> for any of the 7 Indian Gada/Mace variants.

    All variants share a clean (0, 0) grip anchor and strict warm-crayon palette compliance.
    Sanitizes NaN/Inf inputs safely and resolves character/short aliases automatically.
    """
    key = str(variant or "kaumodaki").strip().lower().replace("-", "_").replace(" ", "_")
    canon = key if key in GADA_VARIANTS else _GADA_VARIANT_ALIASES.get(key, "kaumodaki")
    builder = GADA_VARIANTS[canon]["builder"]
    safe_sc = max(0.05, min(20.0, _fin(scale, 1.0)))
    safe_sway = _clamp(_fin(tassel_sway, 0.0), -24.0, 24.0)
    return builder(f=f, scale=safe_sc, uid=uid, tassel_sway=safe_sway)


def render_gada_arsenal_sheet(width=1280, height=720, tassel_sway=0.0):
    """Render a museum-grade 1280x720 showcase sheet displaying all 7 distinct Indian Gada
    variants side-by-side, cleanly labeled with deity badges, unified (0, 0) grip baseline,
    and zero overlap or clipping."""
    w = max(320, int(round(_fin(width, 1280))))
    h = max(180, int(round(_fin(height, 720))))
    sway = _clamp(_fin(tassel_sway, 0.0), -20.0, 20.0)
    u = _uid("gas")

    # Design coordinate system is 1280x720 scaled cleanly via viewBox
    W, H = 1280.0, 720.0
    ordered_keys = (
        "kaumodaki",
        "bhima_lohagada",
        "hanuman_suvarnagada",
        "duryodhana_vajragada",
        "asura_kantaka_gada",
        "kubera_ratnagada",
        "shiva_khatvanga",
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {int(W)} {int(H)}">',
        f'<defs>'
        f'<linearGradient id="{u}_bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f5ead4"/>'
        f'<stop offset="100%" stop-color="#e8d6b4"/>'
        f'</linearGradient>'
        f'<radialGradient id="{u}_spot" cx="50%" cy="42%" r="54%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="0.95"/>'
        f'<stop offset="68%" stop-color="#efe0c2" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="#e5d0aa" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>',
        # Outer warm parchment exhibition board
        f'<rect width="{int(W)}" height="{int(H)}" fill="url(#{u}_bg)"/>',
        f'<rect x="12" y="12" width="{int(W - 24)}" height="{int(H - 24)}" rx="14" fill="none" stroke="#8c6234" stroke-width="3.2"/>',
        f'<rect x="18" y="18" width="{int(W - 36)}" height="{int(H - 36)}" rx="10" fill="none" stroke="#c9a268" stroke-width="1.4"/>',
        # Header title block
        f'<text x="{W * 0.5:.1f}" y="48" text-anchor="middle" font-family="DejaVu Serif, Georgia, serif" '
        f'font-size="25" font-weight="bold" fill="#2d2138" letter-spacing="0.8">DIVERSE INDIAN GADA / MACE ARSENAL (7 VARIANTS)</text>',
        f'<text x="{W * 0.5:.1f}" y="70" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        f'font-size="13" fill="#5e432c">Shastra Vidya Museum Plate • Warm-Crayon 2.5D Craft • Unified (0, 0) Grip Anchor Baseline</text>',
    ]

    n_cards = len(ordered_keys)
    margin_x = 26.0
    gap_x = 10.0
    card_w = (W - 2.0 * margin_x - (n_cards - 1) * gap_x) / float(n_cards)  # ~166.9px
    card_y = 86.0
    card_h = 608.0
    anchor_y = 468.0
    wep_sc = 0.72

    # Subtle continuous grip-anchor reference line across all 7 cards
    parts.append(
        f'<line x1="{margin_x - 4:.1f}" y1="{anchor_y:.1f}" x2="{W - margin_x + 4:.1f}" y2="{anchor_y:.1f}" '
        f'stroke="#b88d52" stroke-width="1.4" stroke-dasharray="6 5" opacity="0.62"/>'
    )

    for idx, key in enumerate(ordered_keys):
        meta = GADA_VARIANTS[key]
        x0 = margin_x + idx * (card_w + gap_x)
        cx = x0 + card_w * 0.5
        accent = meta["accent"]
        badge_bg = meta["badge_bg"]

        # Card container + spotlight + subtle baseline tick
        parts.append(
            f'<g class="gada-card-{key}">'
            f'<rect x="{x0:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="10" '
            f'fill="#f7edd8" stroke="{accent}" stroke-width="2.4"/>'
            f'<rect x="{x0 + 4:.1f}" y="{card_y + 4:.1f}" width="{card_w - 8:.1f}" height="{card_h - 8:.1f}" rx="7" '
            f'fill="url(#{u}_spot)" stroke="none"/>'
            # Top deity badge pill
            f'<rect x="{cx - 64:.1f}" y="{card_y + 10:.1f}" width="128" height="22" rx="11" fill="{badge_bg}" stroke="{INK}" stroke-width="1.4"/>'
            f'<text x="{cx:.1f}" y="{card_y + 25.5:.1f}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
            f'font-size="11.5" font-weight="bold" fill="#f7edd8" letter-spacing="0.9">{meta["primary_wielder"]}</text>'
            # Variant display name
            f'<text x="{cx:.1f}" y="{card_y + 52:.1f}" text-anchor="middle" font-family="DejaVu Serif, Georgia, serif" '
            f'font-size="16" font-weight="bold" fill="#2d2138">{meta["label"]}</text>'
            # Subtle divider under header
            f'<line x1="{x0 + 16:.1f}" y1="{card_y + 62:.1f}" x2="{x0 + card_w - 16:.1f}" y2="{card_y + 62:.1f}" '
            f'stroke="{accent}" stroke-width="1.2" opacity="0.45"/>'
            # Grip anchor crosshair tick behind grip
            f'<line x1="{x0 + 10:.1f}" y1="{anchor_y:.1f}" x2="{x0 + card_w - 10:.1f}" y2="{anchor_y:.1f}" '
            f'stroke="#b88d52" stroke-width="1.2" stroke-dasharray="4 4" opacity="0.55"/>'
            # Render the Gada upright, anchored cleanly at (cx, anchor_y)
            f'<g transform="translate({cx:.1f} {anchor_y:.1f})">'
            + get_gada_variant(key, scale=wep_sc, uid=f"{u}_{idx}", tassel_sway=sway)
            + f'</g>'
            # Footer caption divider & labels
            f'<line x1="{x0 + 14:.1f}" y1="{card_y + card_h - 54:.1f}" x2="{x0 + card_w - 14:.1f}" y2="{card_y + card_h - 54:.1f}" '
            f'stroke="{accent}" stroke-width="1.2" opacity="0.45"/>'
            f'<text x="{cx:.1f}" y="{card_y + card_h - 33:.1f}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
            f'font-size="11.5" font-weight="bold" fill="#3a2518">{meta["subtitle"]}</text>'
            f'<text x="{cx:.1f}" y="{card_y + card_h - 14:.1f}" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" '
            f'font-size="9.5" fill="#6b5036">{key}</text>'
            f'</g>'
        )

    parts.append('</svg>')
    return "".join(parts)


def register_museum_blunt_props():
    """Register all v69/v70 museum-grade blunt & thunder weapons into crayon_human.PROPS."""
    ch.PROPS["gada_kaumodaki"] = gada_kaumodaki_svg
    ch.PROPS["kaumodaki"] = gada_kaumodaki_svg
    ch.PROPS["gada"] = gada_hero_svg
    ch.PROPS["gada_bhima"] = bhima_lohagada_svg
    ch.PROPS["bhima_lohagada"] = bhima_lohagada_svg
    ch.PROPS["gada_hanuman"] = hanuman_suvarnagada_svg
    ch.PROPS["hanuman_suvarnagada"] = hanuman_suvarnagada_svg
    ch.PROPS["gada_duryodhana"] = duryodhana_vajragada_svg
    ch.PROPS["duryodhana_vajragada"] = duryodhana_vajragada_svg
    ch.PROPS["gada_spiked"] = gada_spiked_svg
    ch.PROPS["gada_asura"] = asura_kantaka_gada_svg
    ch.PROPS["asura_kantaka_gada"] = asura_kantaka_gada_svg
    ch.PROPS["gada_kubera"] = kubera_ratnagada_svg
    ch.PROPS["kubera_ratnagada"] = kubera_ratnagada_svg
    ch.PROPS["shiva_khatvanga"] = shiva_khatvanga_svg
    ch.PROPS["vajra"] = vajra_indra_svg
    ch.PROPS["indra_vajra"] = vajra_indra_svg
    ch.PROPS["khatvanga"] = khatvanga_svg
    ch.PROPS["mudgara"] = mudgara_svg


register_museum_blunt_props()

USAGE_NOTES = """weapon_blunt_vajra.py (v70.0.0 Diverse Indian Gada / Mace Arsenal & Thunder Weapons)
- Unified 7-Variant Indian Gada Dispatcher:
  * get_gada_variant(variant="kaumodaki", scale=1.0, uid=None, tassel_sway=0.0) -> SVG <g> with (0, 0) grip anchor
  * GADA_VARIANTS dict (metadata, builders, recommended wielders)
  * render_gada_arsenal_sheet(width=1280, height=720) -> 7-variant museum plate SVG
- Recommended Character Mapping (all auto-registered in crayon_human.PROPS on import):
  1. kaumodaki            -> Vishnu, Krishna, Narayana, Varaha (7-lobe fluted celestial golden lotus-gada, lotus-petal crown, ruby-gold collar)
  2. bhima_lohagada       -> Bhima, Balarama, Ghatotkacha (massive heavy dark iron-bronze war-gada, thick riveted flanges, hammered bronze bands, heavy pommel)
  3. hanuman_suvarnagada  -> Hanuman, Sugriva, Vali, Jambavan (radiant saffron-gold ribbed temple-gada, braided vermilion silk grip wrap, fluttering silk tassel)
  4. duryodhana_vajragada -> Duryodhana, Dushasana, Jarasandha, Shalya (royal Kaurava octagonal faceted steel-and-gold war-mace, diamond-studded ridges, crimson grip)
  5. asura_kantaka_gada   -> Ravana, Kumbhakarna, Mahishasura, Hiranyaksha, Raktabija (spiked crimson-iron Asura war-mace, pyramidal spikes, fierce Kirtimukha collar)
  6. kubera_ratnagada     -> Kubera, Yaksha Guardians, Manibhadra (ornate emerald-jade & antique-gold jeweled ceremonial mace)
  7. shiva_khatvanga      -> Shiva, Kala Bhairava, Virabhadra, Shiva Ganas (sacred staff-mace crowned with trident/crescent finial and tied damaru tassels)
- Legacy museum-grade prop builders preserved 100% backward-compatible:
  * gada_hero_svg() -> PROPS['gada'], gada_spiked_svg() -> PROPS['gada_spiked'],
    vajra_indra_svg() -> PROPS['vajra'] / PROPS['indra_vajra'], khatvanga_svg() -> PROPS['khatvanga'], mudgara_svg() -> PROPS['mudgara']
- 100% backward compatible with MOVES and blunt_frame(move, phase, ..., view='side'|'front'|'three_quarter').
- Strict warm crayon palette compliance (10.00/10, 0 pure black/white, 0 neon, 0 cold cyan), NaN/Inf safe, 0 duplicate SVG IDs.
"""
