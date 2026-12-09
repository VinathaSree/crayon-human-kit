"""combat_motion.py — Martial Arts & Divine Fighting Choreography for Indian Mythology 2D Animation.

Built on top of crayon_human (native view="side" & view="three_quarter"), anim, myth_regalia,
and shots (motion_smear, impact_frame, speed_lines, step_dust).

Core capabilities:
  1. Full 3-Phase Combat Moves (Anticipation -> Strike + Smear/Impact -> Follow-Through & Recover):
       - sword_slash        : high-to-low diagonal cleave with tapered crescent motion_smear & step-in lunge
       - trishula_thrust    : coiled back-weight anticipation -> explosive horizontal forward lunge + speed lines + shockwave
       - gada_smash         : two-handed overhead windup -> ground-slam crater shockwave + dust eruption
       - shield_block       : braced stance + knockback squash + metallic spark burst on impact
       - bow_draw_and_loose : profile archery stance, flexing bow + V-string + nocked arrow -> glowing release + arrow streak
       - chakra_throw       : spinning Sudarshana-style golden discus windup -> launch with luminous tapered trail
       - dodge_stepback     : agile evasive backstep, leaning torso, trailing cloth/hair, heel dust skid
       - knockback_hit      : expressive impact recoil, arcing torso, trailing hair/cloth, sliding skid dust
  2. Two-Fighter Duel Choreographer (`duel_frame(exchange, t, ...)`):
       - Synced side-facing exchanges ("sword_clash", "trishula_vs_shield", "trishula_vs_dodge",
         "gada_clash", "arrow_shot", "chakra_duel") with exact frame-locked clash sparks,
         shots.impact_frame(), shots.motion_smear(), shots.speed_lines(), shots.step_dust(),
         and overscan-safe camera impact shake.
  3. Full Multi-View Support (`view="side" | "three_quarter" | "front"`):
       - Every combat move (`MOVES` / `COMBAT_MOVES`, `combat_frame(..., view="side")`) and every duel
         (`duel_frame(..., view="side")`, `duel_exchange_frame(..., view="side")`) supports `side` (default),
         `three_quarter` (depth-sorted angled martial stances), and `front` (camera-facing foreshortened
         strikes, shoulder-twist body language, dynamic footwork width, warm crayon perspective rings).
  4. Round 9 Synchronized 2-Fighter Duel Choreography (`duel_exchange_frame(style, t, w=1280, h=720, ...)`
     + `DUEL_EXCHANGES` registry):
       - `sword_clash_parry`    : attacker lunges -> defender parries with blazing spark lock -> pushback recoil
       - `mace_shockwave_duel`  : heavy gada overhead smash -> ground shockwave & dust cloud -> opponent leaps clear
       - `dodge_counter_strike` : low duck/lean dodge under incoming high swing -> crisp rising counter-strike
  5. Round 12 Canon Multi-Arm & Armored Asura Duels:
       - `combat_frame(..., canon_actor=None, combat_combo=None)`
       - `duel_frame(..., canon_a=None, canon_b=None, combo_a=None, combo_b=None)`
       - `duel_exchange_frame(..., canon_a=None, canon_b=None, combo_a=None, combo_b=None)`
       Renders actual canon deities & armored asuras (Chandika, Durga, Kali, Indra, Shiva, Vishnu,
       Raktabija, Mahisha, Shumbha, Nishumbha, etc.) with dynamic swinging arms & weapons via
       `multi_arm_combat` (when `combat_combo`/`combo_a`/`combo_b` is given) or `front_pose_engine`
       + view-accurate combat retargeting, synchronized weapon-tip clash flashes, and intact
       side-view armour & proportional crowns across `front`, `three_quarter`, and `side` views.
  6. Round 20 Unarmed Bare-Hand Malla-Yuddha Duels:
       - 3 unarmed exchanges in `DUEL_EXCHANGES`: `fist_exchange_combo`, `palm_shockwave_duel`,
         and `malla_wrestling_clash`.
       - Optional `unarmed: bool = False` on `combat_frame(...)`, `duel_frame(...)`, and
         `duel_exchange_frame(...)`: passes `hide_hand_weapon=True` to canon builders and
         delegates cleanly to `fist_fight_combat.fist_fight_frame(...)` when available.
  7. Round 24 Cinema-Grade Duel Fluidity & Kinematic Choreography (Kit v27.0.0):
       - Graceful `kinematic_motion_core` integration (with exact inline fallbacks) upgrading
         attack/clash phase ramps to anticipation pullback -> blazing strike snap -> damped
         recoil follow-through.
       - Peak-clash (`t ~ 0.45..0.58`) layered warm-crayon weapon clash sparks & tapered
         crescent slash smear arcs anchored to opposing weapon pivots.
       - Anti-clipping attacker/defender weight-shift recoil separation across `side`,
         `three_quarter` (`3/4`), and `front` views with universal view normalization.
"""

import inspect
import itertools
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import anim
import crayon_human as ch
from crayon_human import Arm, Figure, scene
import shots

# Register extended weapons from myth_regalia if available
try:
    import myth_regalia as rg  # noqa: F401
except Exception:
    rg = None

# Optional cinema-grade kinematic physics core (Kit v26+/v27+) with inline fallbacks
try:
    import kinematic_motion_core as _kmc
except Exception:
    _kmc = None

_UID = itertools.count(1)
INK = "#1f1840"
GOLD = "#e0b44a"
GOLD_L = "#fff3c0"
GOLD_D = "#9c6b1c"
WARM_CREAM = "#fff7e2"
WARM_GOLD = "#ffe28a"
WARM_AMBER = "#e89238"
WARM_TERRACOTTA = "#d46a34"
WARM_SKY = "#d4e8f4"
WARM_SLATE = "#6f95bd"

SUPPORTED_VIEWS = ("side", "three_quarter", "front")
UNARMED_DUEL_EXCHANGES = (
    "fist_exchange_combo",
    "palm_shockwave_duel",
    "malla_wrestling_clash",
)


def _normalize_view(view="side"):
    """Normalize view aliases ('front', '3/4', 'side', etc.) into canonical 'side', 'three_quarter', or 'front'."""
    if view is None:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    if vn in ("front", "frontal", "face", "camera", "front_view"):
        return "front"
    if vn in ("three_quarter", "threequarter", "3_4", "34", "tq", "angled", "three_quarters"):
        return "three_quarter"
    if vn in ("side", "profile", "lateral", "side_view"):
        return "side"
    return "side"


def _uid(prefix="cmb"):
    return f"{prefix}_{next(_UID)}"


def _clamp(v, lo, hi):
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(lo)
    if not math.isfinite(fv):
        return float(hi) if fv > 0 else float(lo)
    return float(lo) if fv < lo else (float(hi) if fv > hi else fv)


def _clamp01(u):
    try:
        fu = float(u)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(fu) or fu <= 0.0:
        return 0.0
    if fu >= 1.0:
        return 1.0
    return fu


def _lerp(a, b, u):
    fa = _safe_float(a, 0.0)
    fb = _safe_float(b, fa)
    fu = _safe_float(u, 0.0)
    return fa + (fb - fa) * fu


def _kmc_anticipation_snap_follow(phase, antic_end=0.22, strike_peak=0.52,
                                  antic_depth=-0.22, overshoot=1.12):
    """Anticipation pullback -> blazing strike snap -> damped recoil follow-through.

    Delegates to `kinematic_motion_core.anticipation_snap_follow` when available,
    falling back to an identical analytical curve otherwise.
    """
    if _kmc is not None and hasattr(_kmc, "anticipation_snap_follow"):
        try:
            return float(_kmc.anticipation_snap_follow(
                phase, antic_end=antic_end, strike_peak=strike_peak,
                antic_depth=antic_depth, overshoot=overshoot,
            ))
        except Exception:
            pass
    t = _clamp01(float(phase))
    a_end = _clamp(float(antic_end), 0.02, 0.85)
    s_peak = _clamp(float(strike_peak), a_end + 0.04, 0.96)
    a_depth = float(antic_depth)
    o_shoot = float(overshoot)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if t <= a_end:
        u = t / a_end
        return a_depth * (0.5 - 0.5 * math.cos(math.pi * u))
    if t <= s_peak:
        u = (t - a_end) / (s_peak - a_end)
        up = u ** 2.25
        vp = (1.0 - u) ** 2.25
        return a_depth + (o_shoot - a_depth) * (up / (up + vp))
    u = (t - s_peak) / (1.0 - s_peak)
    damped = math.exp(-4.2 * u) * math.cos(1.5 * math.pi * u) * (1.0 - u * u)
    return 1.0 + (o_shoot - 1.0) * damped


def _kmc_squash_stretch_factors(phase, peak_t=0.5, amount=0.14):
    """Volume-preserving squash-and-stretch `(sx, sy)` via kinematic_motion_core or inline fallback."""
    if _kmc is not None and hasattr(_kmc, "squash_stretch_factors"):
        try:
            return _kmc.squash_stretch_factors(phase=phase, peak_t=peak_t, amount=amount)
        except Exception:
            pass
    t = _clamp01(float(phase))
    pt = _clamp(float(peak_t), 0.01, 0.99)
    amt = _clamp(float(amount), -0.65, 1.50)
    if t <= 0.0 or t >= 1.0 or abs(amt) < 1e-12:
        return (1.0, 1.0)
    u = (t / pt) if t <= pt else ((1.0 - t) / (1.0 - pt))
    s = math.sin(0.5 * math.pi * u)
    sy = 1.0 + amt * (s * s)
    return (1.0 / sy, sy)


def _kmc_motion_smear_arc(pivot_xy, radius, start_deg, end_deg, thickness=22.0,
                          fill="#f3c75f", stroke="#c46b28", uid=None):
    """Tapered warm-crayon crescent slash smear arc via kinematic_motion_core or inline fallback."""
    gid = uid or _uid("kmc_smr")
    if _kmc is not None and hasattr(_kmc, "motion_smear_arc"):
        try:
            return _kmc.motion_smear_arc(
                pivot_xy=pivot_xy, radius=radius, start_deg=start_deg, end_deg=end_deg,
                thickness=thickness, fill=fill, stroke=stroke, uid=gid,
            )
        except Exception:
            pass
    px, py = float(pivot_xy[0]), float(pivot_xy[1])
    r = max(8.0, float(radius))
    thick = max(3.0, float(thickness))
    a0 = math.radians(float(start_deg))
    a1 = math.radians(float(end_deg))
    da = a1 - a0
    if abs(da) < 1e-4:
        da = math.radians(48.0)
        a1 = a0 + da
    pts = []
    for i in range(13):
        u = i / 12.0
        ang = a0 + da * u
        pts.append((px + r * math.cos(ang), py + r * math.sin(ang)))
    d = _tapered_crescent_path(pts, max_half_w=0.55 * thick)
    grad_id = f"{gid}_g"
    return (
        f'<g id="{gid}" class="fx-kmc-smear-fallback" pointer-events="none">'
        f'<defs><linearGradient id="{grad_id}" gradientUnits="userSpaceOnUse" '
        f'x1="{pts[0][0]:.1f}" y1="{pts[0][1]:.1f}" x2="{pts[-1][0]:.1f}" y2="{pts[-1][1]:.1f}">'
        f'<stop offset="0%" stop-color="{WARM_AMBER}" stop-opacity="0.16"/>'
        f'<stop offset="55%" stop-color="{fill}" stop-opacity="0.82"/>'
        f'<stop offset="100%" stop-color="{WARM_CREAM}" stop-opacity="0.95"/>'
        f'</linearGradient></defs>'
        f'<path d="{d}" fill="url(#{grad_id})" stroke="{stroke}" stroke-width="2.0" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g>'
    )


def _kinematic_clash_progress(u, t0, t1):
    """Map linear window [t0, t1] through a snappy impact-and-damped-recoil kinematic curve."""
    raw = _clamp01((float(u) - float(t0)) / max(1e-5, float(t1) - float(t0)))
    if raw <= 0.0:
        return 0.0
    if raw >= 1.0:
        return 1.0
    # Fast explosive rise on impact, smooth damped settle on recoil
    snapped = _kmc_anticipation_snap_follow(
        raw, antic_end=0.06, strike_peak=0.38, antic_depth=-0.02, overshoot=1.04,
    )
    return _clamp01(0.32 * raw + 0.68 * _clamp01(snapped))


def _kinematic_decay(raw_u):
    """Damped harmonic recoil decay (replaces flat linear `1.0 - u` falloff for shake/intensity)."""
    u = _clamp01(raw_u)
    if u <= 0.0:
        return 1.0
    if u >= 1.0:
        return 0.0
    return max(0.0, math.exp(-2.8 * u) * (1.0 - u * u) * (1.0 + 0.14 * math.cos(2.2 * math.pi * u)))


def _ease(u, name="inout"):
    u = _clamp01(u)
    if name == "antic_snap":
        return _clamp(_kmc_anticipation_snap_follow(u, antic_end=0.22, strike_peak=0.56, antic_depth=-0.18, overshoot=1.09), -0.25, 1.15)
    if name == "snap":
        return _clamp(_kmc_anticipation_snap_follow(u, antic_end=0.10, strike_peak=0.52, antic_depth=-0.08, overshoot=1.07), -0.15, 1.12)
    if name == "recoil":
        return _clamp(_kmc_anticipation_snap_follow(u, antic_end=0.08, strike_peak=0.44, antic_depth=-0.04, overshoot=1.10), -0.10, 1.14)
    fn = anim.EASE.get(name)
    if fn is not None:
        return fn(u)
    return u * u * (3.0 - 2.0 * u)


def _kf_dict(keys, t):
    """Evaluate a piecewise-eased dict keyframe track [(t, dict[, ease]), ...]."""
    t = _clamp01(t)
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


def _safe_float(v, default=0.0):
    """Return finite float(v) or `default` on NaN/Inf/None/TypeError."""
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(default)
    return fv if math.isfinite(fv) else float(default)


def _whip_kinematics(keys, u, u_key="u_n", f_key="f_n", h_key="h_deg",
                     lag_fore=0.048, lag_wrist=0.078, whip_gain=1.0,
                     min_elbow_gap=6.5, enforce_gap=True):
    """Cinema-grade shoulder-elbow-wrist whip lag & overshoot kinematics.

    Evaluates the upper arm at current phase `u`, lets the forearm trail behind
    by `lag_fore` during acceleration and snap past on deceleration, and applies
    secondary wrist/weapon-tip whip lag (`lag_wrist`) for organic S-curve arcs.
    Returns `(u_ang, f_ang, h_deg, ang_vel)` with full NaN/Inf safety.
    """
    u_c = _clamp01(u)
    k_now = _kf_dict(keys, u_c)
    k_prev = _kf_dict(keys, _clamp01(u_c - 0.035))
    k_next = _kf_dict(keys, _clamp01(u_c + 0.035))
    k_fore = _kf_dict(keys, _clamp01(u_c - float(lag_fore)))
    k_wrist = _kf_dict(keys, _clamp01(u_c - float(lag_wrist)))

    u_now = _safe_float(k_now.get(u_key, 0.0))
    f_now = _safe_float(k_now.get(f_key, u_now + min_elbow_gap))
    h_now = _safe_float(k_now.get(h_key, 0.0)) if h_key else 0.0

    # Central-difference shoulder angular velocity & acceleration
    u_prev = _safe_float(k_prev.get(u_key, u_now))
    u_next = _safe_float(k_next.get(u_key, u_now))
    ang_vel = (u_next - u_prev) / 0.07
    ang_acc = (u_next - 2.0 * u_now + u_prev) / (0.035 * 0.035)

    # Forearm trails during rapid swing, snaps through with crisp overshoot on deceleration
    f_lag = _safe_float(k_fore.get(f_key, f_now))
    g = _clamp(whip_gain, 0.0, 1.5)
    f_whip = _lerp(f_now, f_lag, 0.34 * g) - _clamp(ang_acc * 0.0012 * g, -10.0, 10.0)
    if enforce_gap:
        f_whip = max(u_now + float(min_elbow_gap), f_whip)

    # Wrist / weapon tip lags behind forearm during windup and whips ahead through peak strike
    if h_key:
        h_lag = _safe_float(k_wrist.get(h_key, h_now))
        h_whip = _lerp(h_now, h_lag, 0.38 * g) + _clamp(ang_vel * 0.018 * g, -16.0, 16.0)
    else:
        h_whip = 0.0

    return round(u_now, 2), round(f_whip, 2), round(h_whip, 2), round(ang_vel, 2)


def _secondary_billow_lag(keys, u, base_hair=0.0, base_cloth=0.0, lag_t=0.068, gain=1.0):
    """Velocity-driven billowing hair & cloth follow-through lag with damped harmonic tail."""
    u_c = _clamp01(u)
    k_now = _kf_dict(keys, u_c)
    k_lag = _kf_dict(keys, _clamp01(u_c - float(lag_t)))
    k_prev = _kf_dict(keys, _clamp01(u_c - 0.04))

    dx_now = _safe_float(k_now.get("dx", 0.0))
    dx_prev = _safe_float(k_prev.get("dx", dx_now))
    tilt_now = _safe_float(k_now.get("tilt", 0.0))
    tilt_prev = _safe_float(k_prev.get("tilt", tilt_now))

    # Forward surge pushes hair/cloth backward (-); backward recoil whips them forward (+)
    vx = (dx_now - dx_prev) / 0.04
    vt = (tilt_now - tilt_prev) / 0.04
    drag = _clamp((-vx * 0.022 - vt * 0.075) * float(gain), -14.0, 14.0)
    ripple = 2.4 * float(gain) * math.sin(u_c * 3.5 * math.pi) * math.sin(math.pi * u_c)

    lag_hair = _safe_float(k_lag.get("hair", base_hair))
    lag_cloth = _safe_float(k_lag.get("cloth", base_cloth))
    hair_out = _clamp(_lerp(_safe_float(base_hair), lag_hair, 0.32) + drag + ripple, -36.0, 36.0)
    cloth_out = _clamp(_lerp(_safe_float(base_cloth), lag_cloth, 0.36) + drag * 0.92 + ripple * 0.85, -34.0, 34.0)
    return round(hair_out, 2), round(cloth_out, 2)


def _kmc_cloth_billow_ribbon(chest_pt, hip_pt, cloth_sway, facing=1, sc=0.38, phase=0.5, view="side"):
    """Warm-crayon billowing uttariya/sash follow-through ribbon driven by combat velocity."""
    sway = _safe_float(cloth_sway, 0.0)
    if abs(sway) < 13.5:
        return ""
    fd = 1 if facing >= 0 else -1
    fx_sc = max(0.35, float(sc) / 0.38)
    u = _clamp01(phase)
    # Anchor near upper waist/shoulder trailing edge so it never occludes the face or weapon
    ax = hip_pt[0] - fd * (18.0 if view != "front" else 28.0) * fx_sc
    ay = 0.45 * chest_pt[1] + 0.55 * hip_pt[1]
    trail_dir = -1.0 if sway < 0 else 1.0
    if view == "front":
        trail_dir = -float(fd) if sway < 0 else float(fd)
    length = _clamp(abs(sway) * 3.1, 34.0, 96.0) * fx_sc
    amp = _clamp(abs(sway) * 0.38, 6.0, 16.0) * fx_sc
    op = _clamp((abs(sway) - 13.5) / 18.0, 0.20, 0.68)

    if _kmc is not None and hasattr(_kmc, "secondary_cloth_ribbon"):
        try:
            rib = _kmc.secondary_cloth_ribbon(
                anchor_xy=(ax, ay),
                length=length,
                phase=u,
                wind_x=trail_dir * 0.92,
                amp=amp,
                thickness=12.0 * fx_sc,
                fill=WARM_AMBER,
                stroke=INK,
                uid=_uid("cmb_rib"),
            )
            return f'<g class="fx-combat-cloth-lag" opacity="{op:.3f}" pointer-events="none">{rib}</g>'
        except Exception:
            pass

    # Warm-crayon inline tapered billowing sash fallback
    x0, y0 = ax, ay
    x1 = x0 + trail_dir * length * 0.42
    y1 = y0 - amp * 0.65 + math.sin(u * 4.0 * math.pi) * amp * 0.35
    x2 = x0 + trail_dir * length * 0.78
    y2 = y0 + amp * 0.55 - math.cos(u * 4.0 * math.pi) * amp * 0.25
    x3 = x0 + trail_dir * length
    y3 = y0 - amp * 0.20
    w0 = 7.5 * fx_sc
    w1 = 11.0 * fx_sc
    d = (
        f"M{x0:.1f} {y0 - w0 * 0.5:.1f} "
        f"Q{x1:.1f} {y1 - w1:.1f} {x2:.1f} {y2 - w0 * 0.6:.1f} "
        f"L{x3:.1f} {y3:.1f} "
        f"Q{x2:.1f} {y2 + w0 * 0.8:.1f} {x1:.1f} {y1 + w1 * 0.7:.1f} "
        f"L{x0:.1f} {y0 + w0 * 0.6:.1f} Z"
    )
    return (
        f'<g class="fx-combat-cloth-lag" opacity="{op:.3f}" pointer-events="none">'
        f'<path d="{d}" fill="{WARM_AMBER}" stroke="{INK}" stroke-width="{2.2 * fx_sc:.1f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f'<path d="M{x0:.1f} {y0:.1f} Q{x1:.1f} {y1:.1f} {x3:.1f} {y3:.1f}" fill="none" '
        f'stroke="{WARM_GOLD}" stroke-width="{2.0 * fx_sc:.1f}" stroke-linecap="round" opacity="0.72"/>'
        f'</g>'
    )


# --------------------------------------------------------------------------- EXACT SIDE-VIEW KINEMATICS
DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 745.0
DESIGN_SHOULDER_Y = 984.0
DESIGN_HIP_Y = 1310.0
DESIGN_TILT_PIVOT = (540.0, 1230.0)
DESIGN_GROUND_Y = 1898.0  # ay=1850 + foot_offset=24 + sole_bottom=24
LEG_L1 = 290.0
LEG_L2 = 250.0
ARM_UL = 200.0
ARM_FL = 198.0


def side_leg_ik(dx_fwd, hip_h=534.0, lift=0.0, foot_deg=0.0, L1=LEG_L1, L2=LEG_L2):
    """2-bone IK for crayon_human side-view legs (view='side', no 'profile' key).

    `dx_fwd`: horizontal foot offset in design units (+ = forward toward facing, - = back).
    `hip_h`: vertical distance from hip (y=1310) to ankle (standing straight ~540, deep lunge ~440).
    Returns dict(thigh, shin, lift, foot) with knee naturally bending forward (thigh >= shin).
    """
    eff_h = max(210.0, float(hip_h) - float(lift) * 105.0)
    d = math.hypot(dx_fwd, eff_h)
    max_d = L1 + L2 - 2.0
    min_d = abs(L1 - L2) + 8.0
    if d > max_d:
        scale = max_d / d
        dx_fwd *= scale
        eff_h *= scale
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


def build_side_legs(facing, front_dx, back_dx, hip_h=528.0, front_lift=0.0, back_lift=0.0,
                    front_foot=0.0, back_foot=0.0):
    """Assign front/back combat stance legs cleanly to L/R for crayon_human._legs_side."""
    front_leg = side_leg_ik(front_dx, hip_h=hip_h, lift=front_lift, foot_deg=front_foot)
    back_leg = side_leg_ik(back_dx, hip_h=hip_h, lift=back_lift, foot_deg=back_foot)
    if facing >= 0:
        return {"R": front_leg, "L": back_leg}
    return {"L": front_leg, "R": back_leg}


def side_arm(which, facing, u_ang, f_ang, hand="fist", hold=None, hold_deg=0.0,
             dy=0.0, hold_dx=0.0, hold_dy=0.0, ul=ARM_UL, fl=ARM_FL):
    """Build a crayon_human.Arm for view='side' using facing-relative angles.

    `u_ang`: upper-arm angle from straight down (+y), positive toward facing direction
             (0=down, 90=forward, 180=up, 215=overhead-back, -45=back-down).
    `f_ang`: forearm angle, automatically clamped >= u_ang + 6.5 deg for natural elbow bend.
    `hold_deg`: weapon rotation (0=straight UP, +90=straight FORWARD, +135=forward-down, -45=cocked back).
    """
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


def arm_joints_design(which, facing, u_ang, f_ang, ul=ARM_UL, fl=ARM_FL, dy=0.0):
    """Exact (shoulder, elbow, wrist) coordinates in Figure design space matching _arms_side()."""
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


def weapon_tip_design(wrist, facing, hold_deg, length=340.0, hold_dx=0.0, hold_dy=0.0):
    """Exact weapon tip coordinate in design space for a prop anchored at `wrist` pointing along -y at 0 deg."""
    fd = 1 if facing >= 0 else -1
    wx = wrist[0] + fd * hold_dx
    wy = wrist[1] + hold_dy
    ang_rad = math.radians(fd * float(hold_deg))
    tx = wx + length * math.sin(ang_rad)
    ty = wy - length * math.cos(ang_rad)
    return (tx, ty)


def design_to_screen(pt, px, py, sc, gy, tilt_deg=0.0, lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True):
    """Exact forward transform from Figure design space -> final SVG screen coordinates."""
    x, y = float(pt[0]), float(pt[1])
    if upper_body and abs(tilt_deg) > 1e-3:
        tx0, ty0 = DESIGN_TILT_PIVOT
        rad = math.radians(tilt_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx0, dy0 = x - tx0, y - ty0
        x = tx0 + dx0 * c - dy0 * s
        y = ty0 + dx0 * s + dy0 * c
    x = px + (x - DESIGN_HEAD_X) * sc
    y = py + (y - DESIGN_HEAD_Y) * sc
    dx1 = (x - px) * sx
    dy1 = (y - gy) * sy
    if abs(lean_deg) > 1e-3:
        rad = math.radians(lean_deg)
        c, s = math.cos(rad), math.sin(rad)
        dx1, dy1 = dx1 * c - dy1 * s, dx1 * s + dy1 * c
    return (px + dx1, gy + dy1)


# --------------------------------------------------------------------------- MULTI-VIEW KINEMATICS (FRONT & 3/4)
def build_front_legs(left_thigh=16.0, left_shin=-8.0, right_thigh=16.0, right_shin=-8.0,
                     left_lift=0.0, right_lift=0.0):
    """Build dynamic wide-stance / kicking front-view legs for crayon_human._legs (view='front').

    Returns `(legs_dict, ground_dy)` where `ground_dy` vertically shifts the Figure in design space
    so the lowest planted foot sits flush on the ground line (y=1850 ankle baseline).
    """
    l_lift = _clamp(float(left_lift), 0.0, 1.0)
    r_lift = _clamp(float(right_lift), 0.0, 1.0)
    legs = {
        "L": dict(thigh=round(float(left_thigh), 2), shin=round(float(left_shin), 2), lift=round(l_lift, 3)),
        "R": dict(thigh=round(float(right_thigh), 2), shin=round(float(right_shin), 2), lift=round(r_lift, 3)),
    }
    def _ankle_y(th, sh, lft):
        ky = 1310.0 + LEG_L1 * math.cos(math.radians(th)) - lft * 75.0
        return ky + LEG_L2 * math.cos(math.radians(sh)) - lft * 44.0

    ay_l = _ankle_y(left_thigh, left_shin, l_lift)
    ay_r = _ankle_y(right_thigh, right_shin, r_lift)
    ay_planted = max(ay_l, ay_r)
    ground_dy = 1850.0 - ay_planted
    return legs, round(ground_dy, 2)


def front_arm(side, u_ang, f_ang, hand="fist", hold=None, hold_deg=0.0,
              dy=0.0, hold_dx=0.0, hold_dy=0.0, ul=ARM_UL, fl=ARM_FL, back=False):
    """Build a crayon_human.Arm for view='front' with optional foreshortened ul/fl and depth sorting."""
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
        back=bool(back),
    )


def tq_arm(which, facing, u_ang, f_ang, hand="fist", hold=None, hold_deg=0.0,
           dy=0.0, hold_dx=0.0, hold_dy=0.0, ul=ARM_UL, fl=ARM_FL):
    """Build a depth-sorted crayon_human.Arm for view='three_quarter' using facing-relative angles.

    Near arm (`which='near'`) renders in foreground (`arms`); far arm (`which='far'`) renders
    behind torso (`arms_back`) with shaded skin for crisp 3/4 depth clarity.
    """
    return side_arm(
        which, facing, u_ang, f_ang,
        hand=hand, hold=hold, hold_deg=hold_deg,
        dy=dy, hold_dx=hold_dx, hold_dy=hold_dy, ul=ul, fl=fl,
    )


def arm_joints_design_view(which, facing, u_ang, f_ang, view="side", ul=ARM_UL, fl=ARM_FL,
                           dy=0.0, sw=148.0, side_override=None):
    """Exact (shoulder, elbow, wrist) design-space joints matching crayon_human across all 3 views."""
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    if v == "side":
        return arm_joints_design(which, fd, u_ang, f_ang, ul=ul, fl=fl, dy=dy)
    if v == "three_quarter":
        is_far = (which == "far")
        sd = fd if is_far else -fd
        sw_a = sw * (0.72 if is_far else 0.94) - 6.0
        sx = DESIGN_HEAD_X + sd * sw_a
        sy = 985.0 + float(dy)
        f_safe = max(float(u_ang) + 6.5, float(f_ang))
        a_u = (-1.0 if not is_far else 1.0) * float(u_ang)
        a_f = (-1.0 if not is_far else 1.0) * f_safe
        ex = sx + sd * ul * math.sin(math.radians(a_u))
        ey = sy + ul * math.cos(math.radians(a_u))
        wx = ex + sd * fl * math.sin(math.radians(a_f))
        wy = ey + fl * math.cos(math.radians(a_f))
        return (sx, sy), (ex, ey), (wx, wy)
    # Front view: side_override is 'L' or 'R'; default maps near -> 'R' if fd>=0 else 'L'
    if side_override in ("L", "R"):
        sd = -1 if side_override == "L" else 1
    else:
        is_near = (which == "near")
        sd = (1 if is_near else -1) if fd >= 0 else (-1 if is_near else 1)
    sw_f = sw - 8.0 if abs(sw - 148.0) > 1e-3 else 140.0
    sx = DESIGN_HEAD_X + sd * sw_f
    sy = 985.0 + float(dy)
    ex = sx + sd * ul * math.sin(math.radians(float(u_ang)))
    ey = sy + ul * math.cos(math.radians(float(u_ang)))
    wx = ex + sd * fl * math.sin(math.radians(float(f_ang)))
    wy = ey + fl * math.cos(math.radians(float(f_ang)))
    return (sx, sy), (ex, ey), (wx, wy)


def weapon_tip_design_view(wrist, facing, hold_deg, view="side", length=340.0, hold_dx=0.0, hold_dy=0.0):
    """Exact weapon tip coordinate in design space across side, three_quarter, and front views."""
    v = _normalize_view(view)
    if v == "front":
        wx = wrist[0] + float(hold_dx)
        wy = wrist[1] + float(hold_dy)
        ang_rad = math.radians(float(hold_deg))
        return (wx + length * math.sin(ang_rad), wy - length * math.cos(ang_rad))
    return weapon_tip_design(wrist, facing, hold_deg, length=length, hold_dx=hold_dx, hold_dy=hold_dy)


def _solve_two_hand_grip_arm(which, facing, primary_wrist, hold_deg, view="side",
                             grip_offset=44.0, ul=ARM_UL, fl=ARM_FL, dy=0.0,
                             sw=148.0, side_override=None):
    """Exact 2-bone analytical arm IK locking a secondary fist onto a weapon shaft.

    Computes the secondary grip point `grip_offset` design units toward the pommel (+y
    in weapon local space) from `primary_wrist` and solves `(u_ang, f_ang, eff_ul, eff_fl)`
    matching `crayon_human` across `side`, `three_quarter`, and `front` views.
    NaN/Inf-safe with gentle reach clamping so the second fist never floats off the handle.
    """
    v = _normalize_view(view)
    fd = 1 if _safe_float(facing, 1.0) >= 0 else -1
    wx = _safe_float(primary_wrist[0], DESIGN_HEAD_X)
    wy = _safe_float(primary_wrist[1], DESIGN_SHOULDER_Y + 120.0)
    hd = _safe_float(hold_deg, 0.0)
    off = _safe_float(grip_offset, 44.0)
    u_len = max(80.0, _safe_float(ul, ARM_UL))
    f_len = max(80.0, _safe_float(fl, ARM_FL))
    dy_f = _safe_float(dy, 0.0)
    sw_f = _safe_float(sw, 148.0)

    # Target point on weapon handle toward pommel (+y in weapon local coords)
    ang_rad = math.radians(hd if v == "front" else fd * hd)
    tx = wx - off * math.sin(ang_rad)
    ty = wy + off * math.cos(ang_rad)

    if v == "side":
        is_far = (which == "far")
        sx = DESIGN_HEAD_X + (fd * 14.0 if is_far else -fd * 10.0)
        sy = DESIGN_SHOULDER_Y + dy_f
        sd = fd
    elif v == "three_quarter":
        is_far = (which == "far")
        sd = fd if is_far else -fd
        sw_a = sw_f * (0.72 if is_far else 0.94) - 6.0
        sx = DESIGN_HEAD_X + sd * sw_a
        sy = 985.0 + dy_f
        sd = fd  # facing-relative angles for side_arm/tq_arm
    else:
        if side_override in ("L", "R"):
            sd = -1 if side_override == "L" else 1
        else:
            is_near = (which == "near")
            sd = (1 if is_near else -1) if fd >= 0 else (-1 if is_near else 1)
        sx = DESIGN_HEAD_X + sd * (sw_f - 8.0 if abs(sw_f - 148.0) > 1e-3 else 140.0)
        sy = 985.0 + dy_f

    dx = sd * (tx - sx)
    dy_t = ty - sy
    d = math.hypot(dx, dy_t)
    max_reach = u_len + f_len - 4.0
    if d > max_reach:
        # Allow gentle anatomical foreshortening extension (up to +18%) in 3/4 or front so fists stay locked
        ext = min(1.18, (d + 4.0) / (u_len + f_len))
        u_len *= ext
        f_len *= ext
        max_reach = u_len + f_len - 4.0
        if d > max_reach:
            scale = max_reach / max(1e-6, d)
            dx *= scale
            dy_t *= scale
            d = max_reach
    min_reach = abs(u_len - f_len) + 12.0
    if d < min_reach:
        d = min_reach

    cos_al = _clamp((u_len * u_len + d * d - f_len * f_len) / max(1e-6, 2.0 * u_len * d), -1.0, 1.0)
    al = math.acos(cos_al)
    phi = math.atan2(dx, dy_t)

    if v == "front":
        # Pick outward-bowing elbow (larger sin(u) pushes elbow away from torso centerline)
        u_a = phi + al
        u_b = phi - al
        u_rad = u_a if math.sin(u_a) >= math.sin(u_b) else u_b
        ex = u_len * math.sin(u_rad)
        ey = u_len * math.cos(u_rad)
        f_rad = math.atan2(dx - ex, dy_t - ey)
        return (round(math.degrees(u_rad), 2), round(math.degrees(f_rad), 2),
                round(u_len, 1), round(f_len, 1))

    # Side & 3/4: natural anatomical elbow bend (f_deg >= u_deg + 6.5)
    u_rad = phi - al
    ex = u_len * math.sin(u_rad)
    ey = u_len * math.cos(u_rad)
    f_rad = math.atan2(dx - ex, dy_t - ey)
    u_deg = math.degrees(u_rad)
    f_deg = math.degrees(f_rad)
    # Unwrap overhead-back angles into continuous [u_deg + 6.5, u_deg + 170] range
    while f_deg < u_deg + 6.5:
        f_deg += 360.0
    while f_deg > u_deg + 185.0:
        f_deg -= 360.0
    if f_deg < u_deg + 6.5:
        f_deg = u_deg + 6.5
    return (round(u_deg, 2), round(f_deg, 2), round(u_len, 1), round(f_len, 1))


# --------------------------------------------------------------------------- WARM CRAYON FRONT PERSPECTIVE FX
def _front_perspective_rings(cx, cy, t, scale=1.0, color=WARM_GOLD, accent=WARM_AMBER,
                             tilt_deg=0.0, seed=7):
    """Warm crayon concentric perspective shock/impact rings & radial velocity ticks for front-facing strikes.

    Strictly uses warm crayon / ochre / parchment palette (zero pure-black or neon RGBs).
    """
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    sc = float(scale)
    fade = math.sin(math.pi * u) ** 0.65 * (1.0 - 0.35 * u)
    exp = 1.0 - (1.0 - u) ** 2.2
    gid = _uid("fpr")
    parts = [
        f'<g class="fx-front-perspective-rings" opacity="{fade:.3f}" pointer-events="none">'
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.72"/>'
        f'<stop offset="48%" stop-color="{color}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt_deg:.1f})">'
        f'<ellipse cx="0" cy="0" rx="{(44.0 + 52.0 * exp) * sc:.1f}" ry="{(36.0 + 42.0 * exp) * sc:.1f}" fill="url(#{gid})"/>'
    ]
    # 3 staggered concentric crayon rings giving forward-projection depth
    ring_specs = (
        (24.0 + 78.0 * exp, 0.84, 5.2, color, 0.88, ""),
        (16.0 + 54.0 * (u ** 0.78), 0.80, 3.6, accent, 0.78, f' stroke-dasharray="{18.0 * sc:.1f} {9.0 * sc:.1f}"'),
        (36.0 + 104.0 * (u ** 0.68), 0.86, 2.4, WARM_CREAM, 0.62, f' stroke-dasharray="{12.0 * sc:.1f} {14.0 * sc:.1f}"'),
    )
    for r0, aspect, sw0, col, op, dash in ring_specs:
        rx = r0 * sc
        ry = r0 * aspect * sc
        sw = max(1.4, sw0 * (1.0 - 0.45 * u) * sc)
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-opacity="{op:.3f}"{dash}/>'
        )
    # 10 radial warm velocity ticks radiating outward toward camera
    for i in range(10):
        h1 = math.sin(i * 83.7 + seed * 37.3) * 43758.5453
        r1 = h1 - math.floor(h1)
        ang = (2.0 * math.pi * i) / 10.0 + (r1 - 0.5) * 0.22
        ca, sa = math.cos(ang), math.sin(ang)
        d0 = (26.0 + 48.0 * exp) * sc
        d1 = d0 + (22.0 + 26.0 * r1) * (1.0 - 0.35 * u) * sc
        col = WARM_CREAM if i % 3 == 0 else (color if i % 3 == 1 else accent)
        parts.append(
            f'<line x1="{ca * d0:.1f}" y1="{sa * d0 * 0.84:.1f}" '
            f'x2="{ca * d1:.1f}" y2="{sa * d1 * 0.84:.1f}" '
            f'stroke="{col}" stroke-width="{max(1.5, 3.2 * sc):.1f}" stroke-linecap="round"/>'
        )
    parts.append("</g></g>")
    return "".join(parts)


def _foreshortened_fist_svg(cx, cy, t, skin_dict, scale=1.0, side=1, glow_color=WARM_GOLD):
    """Foreshortened enlarged martial-arts fist projecting toward the camera with warm crayon shading."""
    u = _clamp01(t)
    if u <= 0.02:
        return ""
    pop = math.sin(math.pi * _clamp01(u)) ** 0.55
    sc = float(scale) * (0.82 + 0.52 * pop)
    sd = 1.0 if side >= 0 else -1.0
    base = skin_dict.get("base", "#e0a878")
    light = skin_dict.get("light", "#f4cba5")
    shade = skin_dict.get("shade", "#b3744a")
    gid = _uid("ffist")

    # Warm perspective rings behind the enlarged fist
    rings = _front_perspective_rings(cx, cy, u, scale=scale * 1.15, color=glow_color, accent=WARM_AMBER, seed=13)
    return (
        f'{rings}'
        f'<g class="fx-foreshortened-fist" transform="translate({cx:.1f} {cy:.1f}) rotate({sd * -8.0:.1f}) scale({sd * sc:.3f} {sc:.3f})" pointer-events="none">'
        f'<defs><radialGradient id="{gid}" cx="38%" cy="34%" r="65%">'
        f'<stop offset="0%" stop-color="{light}"/>'
        f'<stop offset="58%" stop-color="{base}"/>'
        f'<stop offset="100%" stop-color="{shade}"/>'
        f'</radialGradient></defs>'
        # Foreshortened forearm cone receding smoothly behind fist
        f'<path d="M-18 6 L-36 30 Q-18 42 4 30 L12 10 Z" fill="{shade}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        # Wrist cuff / golden martial bangle behind fist
        f'<ellipse cx="-14" cy="18" rx="22" ry="11" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
        f'<ellipse cx="-14" cy="16" rx="14" ry="5.5" fill="{WARM_GOLD}" opacity="0.72"/>'
        # Bold foreshortened fist silhouette
        f'<path d="M-26 -16 Q-32 -30 -10 -32 L18 -30 Q34 -26 34 -6 Q36 14 24 24 Q6 32 -18 26 Q-32 18 -30 -2 Z" '
        f'fill="url(#{gid})" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        # Four curled knuckles facing camera
        f'<path d="M-16 -24 Q-13 -10 -15 6 M-3 -26 Q0 -10 -2 8 M10 -24 Q13 -8 11 8 M22 -18 Q24 -6 21 8" '
        f'fill="none" stroke="{shade}" stroke-width="3.0" stroke-linecap="round" opacity="0.82"/>'
        # Thumb tucked firmly across lower knuckles
        f'<path d="M-24 6 Q-4 0 14 10 Q18 19 6 23 Q-14 25 -24 15 Z" '
        f'fill="{base}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
        # Warm specular highlight along top knuckle ridge
        f'<path d="M-16 -22 Q4 -28 20 -18" fill="none" stroke="{light}" stroke-width="4.2" stroke-linecap="round" opacity="0.80"/>'
        f'</g>'
    )


def _foreshortened_kick_svg(cx, cy, t, skin_dict, scale=1.0, side=1, glow_color=WARM_GOLD):
    """Foreshortened forward-projecting martial-arts foot/knee strike toward camera with warm crayon arcs."""
    u = _clamp01(t)
    if u <= 0.02:
        return ""
    pop = math.sin(math.pi * _clamp01(u)) ** 0.55
    sc = float(scale) * (0.84 + 0.48 * pop)
    sd = 1.0 if side >= 0 else -1.0
    base = skin_dict.get("base", "#e0a878")
    light = skin_dict.get("light", "#f4cba5")
    shade = skin_dict.get("shade", "#b3744a")
    gid = _uid("fkick")

    rings = _front_perspective_rings(cx, cy, u, scale=scale * 1.25, color=glow_color, accent=WARM_TERRACOTTA, tilt_deg=sd * -12.0, seed=23)
    # Sweeping golden crescent arc rising from floor to kicking foot
    arc_pts = [
        (cx - sd * 48.0 * scale, cy + 95.0 * scale),
        (cx - sd * 24.0 * scale, cy + 56.0 * scale),
        (cx - sd * 6.0 * scale, cy + 20.0 * scale),
        (cx + sd * 6.0 * scale, cy - 8.0 * scale),
    ]
    arc_d = _tapered_crescent_path(arc_pts, max_half_w=16.0 * scale)
    arc_svg = shots.motion_smear(arc_d, color=glow_color, alpha=0.72 * pop, width=22.0 * scale, edge_color=WARM_CREAM, speed_streaks=True)
    return (
        f'{arc_svg}{rings}'
        f'<g class="fx-foreshortened-kick" transform="translate({cx:.1f} {cy:.1f}) rotate({sd * -14.0:.1f}) scale({sd * sc:.3f} {sc:.3f})" pointer-events="none">'
        f'<defs><radialGradient id="{gid}" cx="45%" cy="28%" r="68%">'
        f'<stop offset="0%" stop-color="{light}"/>'
        f'<stop offset="56%" stop-color="{base}"/>'
        f'<stop offset="100%" stop-color="{shade}"/>'
        f'</radialGradient></defs>'
        # Foreshortened shin tapering back toward knee + golden anklet
        f'<path d="M-16 18 L-28 46 Q-8 54 12 44 L16 18 Z" fill="{shade}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<ellipse cx="-4" cy="30" rx="20" ry="8.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
        # Sculpted foreshortened foot silhouette (narrower heel at bottom, wider ball & toes at top)
        f'<path d="M-24 -16 C-28 -32 -8 -40 12 -36 C28 -32 34 -16 26 2 C20 16 14 28 0 30 C-14 30 -20 18 -22 4 C-24 -4 -24 -10 -24 -16 Z" '
        f'fill="url(#{gid})" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        # 5 distinct sculpted toes along upper ridge
        f'<ellipse cx="-14" cy="-26" rx="7.5" ry="9" fill="{light}" stroke="{INK}" stroke-width="2.6"/>'
        f'<ellipse cx="-2" cy="-29" rx="6.2" ry="8" fill="{light}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="9" cy="-27" rx="5.8" ry="7.5" fill="{base}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="18" cy="-23" rx="5.2" ry="6.8" fill="{base}" stroke="{INK}" stroke-width="2.3"/>'
        f'<ellipse cx="25" cy="-16" rx="4.6" ry="5.8" fill="{shade}" stroke="{INK}" stroke-width="2.2"/>'
        # Ball-of-foot highlight & arch contour
        f'<ellipse cx="2" cy="-8" rx="16" ry="9" fill="{light}" opacity="0.48"/>'
        f'<path d="M-12 6 Q0 16 12 8" fill="none" stroke="{shade}" stroke-width="3.2" stroke-linecap="round" opacity="0.65"/>'
        f'</g>'
    )


def _front_dynamic_bow_svg(bow_hand, draw_hand, facing, draw_amt, released, arrow_flight,
                           scale=1.0, glow_color=WARM_GOLD):
    """Foreshortened front-view Indian Dhanush bow, taut V-string, and camera-aimed glowing arrow."""
    sc = float(scale)
    bx, by = bow_hand
    dx_h, dy_h = draw_hand
    # Outward aim direction points from draw_hand THROUGH bow_hand!
    out_dir = -1.0 if bx <= dx_h else 1.0

    limb_h = 112.0 * sc
    flex_in = out_dir * (-14.0 - 26.0 * draw_amt) * sc
    tip_up = (bx + flex_in, by - limb_h * (1.0 - 0.06 * draw_amt))
    tip_dn = (bx + flex_in, by + limb_h * (1.0 - 0.06 * draw_amt))
    ctrl_up = (bx + out_dir * (24.0 - 5.0 * draw_amt) * sc, by - limb_h * 0.54)
    ctrl_dn = (bx + out_dir * (24.0 - 5.0 * draw_amt) * sc, by + limb_h * 0.54)
    fd = out_dir

    parts = ['<g class="fx-front-dynamic-bow" pointer-events="none">']
    # Bowstring
    if not released:
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{max(2.6, 4.2 * sc):.1f}" stroke-linejoin="round"/>'
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{dx_h:.1f} {dy_h:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{WARM_CREAM}" stroke-width="{max(1.5, 2.4 * sc):.1f}" stroke-linejoin="round"/>'
        )
    else:
        vib = math.sin(arrow_flight * 26.0) * math.exp(-arrow_flight * 4.5) * 14.0 * sc
        mx = 0.5 * (tip_up[0] + tip_dn[0]) + vib
        my = 0.5 * (tip_up[1] + tip_dn[1])
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{mx:.1f} {my:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{WARM_CREAM}" stroke-width="{max(1.6, 2.6 * sc):.1f}"/>'
        )

    # Ornate Dhanush limbs
    bow_d = (
        f"M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{ctrl_up[0]:.1f} {ctrl_up[1]:.1f} {bx:.1f} {by:.1f} "
        f"Q{ctrl_dn[0]:.1f} {ctrl_dn[1]:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}"
    )
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK}" stroke-width="{15.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="#8a441e" stroke-width="{10.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{GOLD}" stroke-width="{4.4 * sc:.1f}" stroke-linecap="round"/>'
        f'<rect x="{bx - 6.0 * sc:.1f}" y="{by - 14.0 * sc:.1f}" width="{12.0 * sc:.1f}" height="{28.0 * sc:.1f}" '
        f'rx="{4.0 * sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}"/>'
    )

    # Foreshortened arrow aimed along exact draw_hand -> bow_hand sightline
    if not released:
        avx, avy = bx - dx_h, by - dy_h
        avl = math.hypot(avx, avy) or 1.0
        ux_a, uy_a = avx / avl, avy / avl
        tip_x = bx + ux_a * 28.0 * sc
        tip_y = by + uy_a * 28.0 * sc
        ang_a = math.degrees(math.atan2(uy_a, ux_a))
        parts.append(
            f'<line x1="{dx_h:.1f}" y1="{dy_h:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" '
            f'stroke="{INK}" stroke-width="{6.4 * sc:.1f}" stroke-linecap="round"/>'
            f'<line x1="{dx_h:.1f}" y1="{dy_h:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" '
            f'stroke="#c88d42" stroke-width="{3.4 * sc:.1f}" stroke-linecap="round"/>'
            f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({ang_a:.2f})">'
            f'<polygon points="{18.0 * sc:.1f},0 {-10.0 * sc:.1f},{-11.0 * sc:.1f} '
            f'{-2.0 * sc:.1f},0 {-10.0 * sc:.1f},{11.0 * sc:.1f}" '
            f'fill="{WARM_CREAM}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
            f'</g>'
        )
        if draw_amt > 0.45:
            g_op = _clamp01((draw_amt - 0.45) / 0.55)
            gx = tip_x + ux_a * 10.0 * sc
            gy_a = tip_y + uy_a * 10.0 * sc
            parts.append(
                f'<circle cx="{gx:.1f}" cy="{gy_a:.1f}" r="{(18.0 + 14.0 * g_op) * sc:.1f}" '
                f'fill="{glow_color}" opacity="{0.48 * g_op:.3f}"/>'
                f'<circle cx="{gx:.1f}" cy="{gy_a:.1f}" r="{8.0 * sc:.1f}" '
                f'fill="{WARM_CREAM}" opacity="{0.82 * g_op:.3f}"/>'
            )
    else:
        # Arrow bursts forward toward camera with perspective scaling & warm shock rings!
        persp_sc = sc * (1.0 + 1.35 * arrow_flight)
        ax = bx + fd * (24.0 + 115.0 * arrow_flight) * sc
        ay = by + (-8.0 + 26.0 * arrow_flight) * sc
        parts.append(_front_perspective_rings(bx + fd * 14.0 * sc, by, arrow_flight, scale=sc * 1.15, color=glow_color, accent=WARM_AMBER, seed=5))
        if arrow_flight < 0.88:
            parts.append(
                f'<polygon points="{ax + fd * 22.0 * persp_sc:.1f},{ay:.1f} '
                f'{ax - fd * 14.0 * persp_sc:.1f},{ay - 15.0 * persp_sc:.1f} '
                f'{ax - fd * 4.0 * persp_sc:.1f},{ay:.1f} '
                f'{ax - fd * 14.0 * persp_sc:.1f},{ay + 15.0 * persp_sc:.1f}" '
                f'fill="{WARM_CREAM}" stroke="{INK}" stroke-width="{2.8 * sc:.1f}" stroke-linejoin="round"/>'
                f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{12.0 * persp_sc:.1f}" fill="{glow_color}" opacity="{0.55 * (1.0 - arrow_flight):.3f}"/>'
            )
    parts.append("</g>")
    return "".join(parts)


# --------------------------------------------------------------------------- CUSTOM COMBAT FX HELPERS
def _tapered_crescent_path(pts, max_half_w=24.0):
    """Convert an ordered polyline of screen points (tail -> leading tip) into a razor-sharp
    closed anime crescent/wedge path (`... Z`) so shots.motion_smear() renders a sleek tapered arc
    instead of a blunt round-capped tube!"""
    n = len(pts)
    if n < 2:
        return ""
    left_pts = []
    right_pts = []
    for i, (x, y) in enumerate(pts):
        u = i / float(n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        # Razor needle at tail (u=0), wide sweeping blade near u=0.82, crisp tapered tip at u=1.0
        profile = (u ** 1.35) * (1.0 - 0.58 * max(0.0, (u - 0.78) / 0.22) ** 1.4)
        hw = max_half_w * profile
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))

    def _smooth_seg(plist):
        s = ""
        for i in range(1, len(plist) - 1):
            mx = 0.5 * (plist[i][0] + plist[i + 1][0])
            my = 0.5 * (plist[i][1] + plist[i + 1][1])
            s += f" Q{plist[i][0]:.1f} {plist[i][1]:.1f} {mx:.1f} {my:.1f}"
        return s

    rp = right_pts[::-1]
    d = (
        f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        + _smooth_seg(left_pts)
        + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
        + _smooth_seg(rp)
        + f" L{pts[0][0]:.1f} {pts[0][1]:.1f} Z"
    )
    return d


def _spark_burst(cx, cy, t, scale=1.0, color="#fff6d6", accent="#ff9e2c", seed=1):
    """Crisp metallic clash sparks & hot directional streaks for sword/shield/mace impacts."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.98:
        return ""
    fade = (1.0 - u) ** 1.35
    exp = 1.0 - (1.0 - u) ** 2.2
    sc = float(scale)
    parts = [f'<g class="fx-clash-sparks" opacity="{fade:.3f}" pointer-events="none">']
    if u < 0.45:
        cf = 1.0 - u / 0.45
        r_core = (28.0 + 34.0 * exp) * sc
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_core:.1f}" fill="{accent}" opacity="{0.55 * cf:.3f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_core * 0.58:.1f}" fill="#fff7e2" opacity="{0.92 * cf:.3f}"/>'
        )
    for i in range(12):
        h1 = math.sin(i * 91.7 + seed * 43.1) * 43758.5453
        r1 = h1 - math.floor(h1)
        h2 = math.sin(i * 157.3 + seed * 19.7) * 43758.5453
        r2 = h2 - math.floor(h2)
        ang = (2.0 * math.pi * i) / 12.0 + (r1 - 0.5) * 0.35
        ca, sa = math.cos(ang), math.sin(ang)
        dist = (18.0 + (75.0 + 95.0 * r2) * exp) * sc
        length = (16.0 + 26.0 * r1) * (1.0 - 0.45 * u) * sc
        x1 = cx + ca * dist
        y1 = cy + sa * dist
        x0 = cx + ca * max(2.0, dist - length)
        y0 = cy + sa * max(2.0, dist - length)
        col = "#fff7e2" if i % 3 == 0 else (color if i % 3 == 1 else accent)
        sw = max(1.4, (3.8 - 1.8 * u) * sc)
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _ground_crater_shockwave(cx, gy, t, scale=1.0, color="#ffe8a8", accent="#ff8c2e"):
    """Elliptical ground-slam shockwave ring, crack lines, and radial pebble debris for Gada Smash."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    fade = (1.0 - u) ** 1.15
    exp = 1.0 - (1.0 - u) ** 2.3
    sc = float(scale)
    parts = ['<g class="fx-ground-slam" pointer-events="none">']

    rx1 = (45.0 + 250.0 * exp) * sc
    ry1 = rx1 * 0.24
    rx2 = (28.0 + 165.0 * (u ** 0.72)) * sc
    ry2 = rx2 * 0.22
    sw1 = max(2.0, (13.0 * (1.0 - 0.65 * u)) * sc)
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" fill="none" '
        f'stroke="{color}" stroke-width="{sw1:.1f}" stroke-opacity="{0.88 * fade:.3f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{gy:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" fill="none" '
        f'stroke="{accent}" stroke-width="{max(1.5, sw1 * 0.6):.1f}" stroke-opacity="{0.82 * fade:.3f}" '
        f'stroke-dasharray="{28 * sc:.1f} {12 * sc:.1f}"/>'
    )

    crack_fade = min(1.0, u * 4.0) * (1.0 - max(0.0, (u - 0.55) / 0.45) * 0.45)
    crack_angles = (-165, -142, -118, -62, -38, -15, 16, 42, 138, 164)
    for idx, deg in enumerate(crack_angles):
        rad = math.radians(deg)
        reach = (42.0 + (idx % 3) * 28.0) * min(1.0, u * 3.2) * sc
        x1 = cx + math.cos(rad) * reach
        y1 = gy + math.sin(rad) * reach * 0.28
        xm = cx + math.cos(rad + 0.14) * reach * 0.52
        ym = gy + math.sin(rad + 0.14) * reach * 0.14
        parts.append(
            f'<path d="M{cx:.1f} {gy:.1f} L{xm:.1f} {ym:.1f} L{x1:.1f} {y1:.1f}" fill="none" '
            f'stroke="#2b1b14" stroke-width="{max(1.8, 3.6 * sc):.1f}" stroke-opacity="{0.78 * crack_fade:.3f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    for i in range(10):
        side = -1.0 if i % 2 == 0 else 1.0
        k = (i // 2 + 1) / 5.0
        dx = side * (26.0 + 135.0 * k * exp) * sc
        arc_h = (55.0 + 95.0 * (1.0 - k * 0.45)) * math.sin(math.pi * min(1.0, u * 1.15)) * sc
        rx_p = cx + dx
        ry_p = gy - arc_h
        sz = (5.5 + (i % 3) * 3.2) * sc * (1.0 - 0.25 * u)
        rot = side * (u * 240.0 + i * 35.0)
        parts.append(
            f'<polygon points="0,{-sz:.1f} {sz * 0.85:.1f},{sz * 0.3:.1f} {-sz * 0.75:.1f},{sz * 0.65:.1f}" '
            f'transform="translate({rx_p:.1f} {ry_p:.1f}) rotate({rot:.1f})" '
            f'fill="#6b4b32" stroke="{INK}" stroke-width="{max(1.2, 2.0 * sc):.1f}" opacity="{fade:.3f}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _dynamic_bow_and_arrow_svg(bow_hand, draw_hand, facing, draw_amt, released, arrow_flight,
                               scale=1.0, glow_color="#ffe27a"):
    """Render an expressive, physically flexing Indian recurve Dhanush bow, taut V-bowstring,
    and nocked/released luminous arrow in screen coordinates."""
    fd = 1.0 if facing >= 0 else -1.0
    sc = float(scale)
    bx, by = bow_hand
    dx_h, dy_h = draw_hand

    # Keep nock point cleanly on the string-draw side behind bow hand and clamp aim cone to +/-14 deg
    if not released:
        min_back = 18.0 * sc
        if fd * (bx - dx_h) < min_back:
            dx_h = bx - fd * min_back
        max_dy = max(14.0 * sc, abs(bx - dx_h) * 0.25)
        dy_h = _clamp(dy_h, by - max_dy, by + max_dy)

    aim_x, aim_y = fd, -0.02
    if not released and math.hypot(bx - dx_h, by - dy_h) > 12.0:
        vx, vy = bx - dx_h, by - dy_h
        vl = math.hypot(vx, vy) or 1.0
        aim_x, aim_y = vx / vl, vy / vl
    aim_deg = math.degrees(math.atan2(aim_y, aim_x))

    limb_h = 114.0 * sc
    flex_back = (14.0 + 36.0 * draw_amt) * sc
    tip_up = (bx - fd * flex_back, by - limb_h * (1.0 - 0.06 * draw_amt))
    tip_dn = (bx - fd * flex_back, by + limb_h * (1.0 - 0.06 * draw_amt))
    ctrl_up = (bx + fd * (26.0 - 6.0 * draw_amt) * sc, by - limb_h * 0.56)
    ctrl_dn = (bx + fd * (26.0 - 6.0 * draw_amt) * sc, by + limb_h * 0.56)

    parts = ['<g class="fx-dynamic-bow" pointer-events="none">']

    # 1. Bowstring
    if not released:
        sx_n, sy_n = dx_h, dy_h
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{sx_n:.1f} {sy_n:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="{max(2.6, 4.4 * sc):.1f}" stroke-linejoin="round"/>'
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} L{sx_n:.1f} {sy_n:.1f} L{tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="#fff7dc" stroke-width="{max(1.5, 2.5 * sc):.1f}" stroke-linejoin="round"/>'
        )
    else:
        vib = math.sin(arrow_flight * 28.0) * math.exp(-arrow_flight * 5.0) * 16.0 * sc * fd
        mid_x = 0.5 * (tip_up[0] + tip_dn[0]) + vib
        mid_y = 0.5 * (tip_up[1] + tip_dn[1])
        parts.append(
            f'<path d="M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{mid_x:.1f} {mid_y:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}" '
            f'fill="none" stroke="#fff7dc" stroke-width="{max(1.6, 2.8 * sc):.1f}"/>'
        )

    # 2. Ornate gold-and-horn Indian Dhanush limbs
    bow_d = (f"M{tip_up[0]:.1f} {tip_up[1]:.1f} Q{ctrl_up[0]:.1f} {ctrl_up[1]:.1f} {bx:.1f} {by:.1f} "
             f"Q{ctrl_dn[0]:.1f} {ctrl_dn[1]:.1f} {tip_dn[0]:.1f} {tip_dn[1]:.1f}")
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK}" stroke-width="{16.0 * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="#8a441e" stroke-width="{10.5 * sc:.1f}" stroke-linecap="round"/>'
        f'<path d="{bow_d}" fill="none" stroke="{GOLD}" stroke-width="{4.5 * sc:.1f}" stroke-linecap="round"/>'
    )
    for tx, ty in (tip_up, tip_dn):
        parts.append(
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{5.5 * sc:.1f}" fill="{GOLD}" '
            f'stroke="{INK}" stroke-width="{2.2 * sc:.1f}"/>'
        )
    parts.append(
        f'<rect x="{bx - 6.5 * sc:.1f}" y="{by - 15.0 * sc:.1f}" width="{13.0 * sc:.1f}" height="{30.0 * sc:.1f}" '
        f'rx="{4.0 * sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{2.8 * sc:.1f}"/>'
    )

    # 3. Nocked arrow (pre-release) OR glowing streaking arrow (post-release)
    arrow_len = 168.0 * sc
    if not released:
        ax0, ay0 = dx_h, dy_h
        ax1 = ax0 + aim_x * arrow_len
        ay1 = ay0 + aim_y * arrow_len
        if draw_amt > 0.45:
            g_op = _clamp01((draw_amt - 0.45) / 0.55)
            parts.append(
                f'<circle cx="{ax1:.1f}" cy="{ay1:.1f}" r="{(16.0 + 18.0 * g_op) * sc:.1f}" '
                f'fill="{glow_color}" opacity="{0.44 * g_op:.3f}"/>'
                f'<circle cx="{ax1:.1f}" cy="{ay1:.1f}" r="{9.0 * sc:.1f}" '
                f'fill="#fff7e2" opacity="{0.78 * g_op:.3f}"/>'
            )
        parts.append(_arrow_body_svg(ax0, ay0, aim_deg, arrow_len, sc, glowing=(draw_amt > 0.6)))
    else:
        travel = (35.0 + 780.0 * arrow_flight) * sc
        ax0 = bx + aim_x * travel
        ay0 = by + aim_y * travel
        trail_len = (165.0 + 275.0 * min(1.0, arrow_flight * 2.2)) * sc
        tx0 = bx + aim_x * max(0.0, travel - trail_len)
        ty0 = by + aim_y * max(0.0, travel - trail_len)
        fade_tr = max(0.0, 1.0 - max(0.0, arrow_flight - 0.65) / 0.35)
        if fade_tr > 0.05:
            tpts = [
                (tx0, ty0),
                (0.5 * (tx0 + ax0), 0.5 * (ty0 + ay0)),
                (ax0 + aim_x * arrow_len * 0.85, ay0 + aim_y * arrow_len * 0.85),
            ]
            parts.append(
                shots.motion_smear(
                    _tapered_crescent_path(tpts, max_half_w=13.0 * sc),
                    color=glow_color,
                    alpha=0.72 * fade_tr,
                    width=20.0 * sc,
                    edge_color="#fff7e2",
                    speed_streaks=True,
                )
            )
        if arrow_flight < 0.35:
            parts.append(_spark_burst(bx + fd * 24.0 * sc, by, arrow_flight / 0.35, scale=0.88 * sc,
                                      color="#fff7d0", accent="#ffaa2e", seed=3))
        if arrow_flight < 0.96:
            parts.append(_arrow_body_svg(ax0, ay0, aim_deg, arrow_len, sc, glowing=True))

    parts.append("</g>")
    return "".join(parts)


def _arrow_body_svg(x0, y0, angle_deg, length, sc=1.0, glowing=False):
    """Crisp cut-paper Indian Bana arrow anchored at tail (x0, y0) pointing along +x rotated by angle_deg."""
    tip_col = "#fff8d6" if glowing else "#e4eaf6"
    glow_ring = (
        f'<ellipse cx="{length:.1f}" cy="0" rx="{24.0 * sc:.1f}" ry="{10.0 * sc:.1f}" '
        f'fill="#ffd86b" opacity="0.65" stroke="none"/>'
        if glowing else ""
    )
    return (
        f'<g transform="translate({x0:.1f} {y0:.1f}) rotate({angle_deg:.2f})">'
        f'{glow_ring}'
        f'<path d="M0 0 L{18 * sc:.1f} {-10 * sc:.1f} L{34 * sc:.1f} {-8 * sc:.1f} L{20 * sc:.1f} 0 '
        f'L{34 * sc:.1f} {8 * sc:.1f} L{18 * sc:.1f} {10 * sc:.1f} Z" fill="#e04632" '
        f'stroke="{INK}" stroke-width="{2.2 * sc:.1f}"/>'
        f'<line x1="0" y1="0" x2="{length - 12 * sc:.1f}" y2="0" stroke="{INK}" stroke-width="{6.2 * sc:.1f}" stroke-linecap="round"/>'
        f'<line x1="0" y1="0" x2="{length - 12 * sc:.1f}" y2="0" stroke="#c88d42" stroke-width="{3.2 * sc:.1f}" stroke-linecap="round"/>'
        f'<polygon points="{length + 14 * sc:.1f},0 {length - 18 * sc:.1f},{-10 * sc:.1f} '
        f'{length - 10 * sc:.1f},0 {length - 18 * sc:.1f},{10 * sc:.1f}" '
        f'fill="{tip_col}" stroke="{INK}" stroke-width="{2.6 * sc:.1f}" stroke-linejoin="round"/>'
        f'</g>'
    )


def _spinning_chakra_svg(cx, cy, spin_deg, radius=38.0, glowing=True):
    """Luminous spinning Sudarshana Chakra discus with serrated golden teeth & radiant aura."""
    r = float(radius)
    gid = _uid("chk")
    teeth = [
        f'<polygon points="{-r * 0.14:.1f},{-r * 0.78:.1f} 0,{-r * 1.15:.1f} {r * 0.14:.1f},{-r * 0.78:.1f}" '
        f'transform="rotate({i * 22.5:.1f})" fill="#ffd65a" stroke="{INK}" stroke-width="{max(1.4, r * 0.055):.1f}"/>'
        for i in range(16)
    ]
    spokes = "".join(
        f'<line x1="0" y1="0" x2="0" y2="{-r * 0.72:.1f}" transform="rotate({i * 45})" '
        f'stroke="{GOLD_D}" stroke-width="{max(1.5, r * 0.075):.1f}"/>'
        for i in range(8)
    )
    aura = ""
    if glowing:
        aura = (
            f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fff7e2" stop-opacity="0.92"/>'
            f'<stop offset="48%" stop-color="#ffd85a" stop-opacity="0.55"/>'
            f'<stop offset="100%" stop-color="#ff8a1e" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.85:.1f}" fill="url(#{gid})"/>'
        )
    return (
        f'<g class="fx-chakra" pointer-events="none">{aura}'
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({spin_deg:.1f})">'
        f'{"".join(teeth)}'
        f'<circle r="{r * 0.84:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{max(2.0, r * 0.085):.1f}"/>'
        f'<circle r="{r * 0.62:.1f}" fill="#fff1b0" stroke="{GOLD_D}" stroke-width="{max(1.4, r * 0.06):.1f}"/>'
        f'{spokes}'
        f'<circle r="{r * 0.24:.1f}" fill="#e8372f" stroke="{INK}" stroke-width="{max(1.5, r * 0.06):.1f}"/>'
        f'<circle r="{r * 0.10:.1f}" fill="#fff7e2" stroke="none"/>'
        f'</g></g>'
    )


def _dhal_shield_svg(cx, cy, shield_deg=0.0, facing=1, view="side", scale=1.0, elbow_pt=None):
    """Warm-crayon Indian Dhal round shield anchored cleanly OVER the shield fist with inner arm-strap.

    Avoids the `_wrap_hand` inversion defect (where fingers render on top of the outer shield boss):
    the fist grips the rear strap behind the domed shield face, while foreshortening adapts cleanly
    across `front` (full circular face), `three_quarter` (0.72x elliptical dome), and `side` (0.48x
    defensive profile with visible leather enarmes strap to the forearm).
    """
    v = _normalize_view(view)
    fd = 1.0 if _safe_float(facing, 1.0) >= 0 else -1.0
    sc = max(0.3, _safe_float(scale, 1.0))
    deg = _safe_float(shield_deg, 0.0)
    r_y = 46.0 * sc
    if v == "front":
        r_x = 45.0 * sc
        rot_deg = deg * 0.55
    elif v == "three_quarter":
        r_x = 33.0 * sc
        rot_deg = fd * (deg - 8.0)
    else:
        r_x = 22.0 * sc
        rot_deg = fd * (deg - 10.0)

    gid = _uid("dhal")
    parts = [f'<g class="fx-dhal-shield" pointer-events="none">']

    # Subtle leather forearm strap (enarmes) anchoring shield back to forearm when elbow is known
    if elbow_pt is not None and v in ("side", "three_quarter"):
        ex, ey = _safe_float(elbow_pt[0], cx - fd * 28.0 * sc), _safe_float(elbow_pt[1], cy + 20.0 * sc)
        # Mid-forearm strap anchor near wrist
        sx_st = cx + (ex - cx) * 0.30
        sy_st = cy + (ey - cy) * 0.30
        parts.append(
            f'<line x1="{sx_st:.1f}" y1="{sy_st:.1f}" x2="{cx:.1f}" y2="{cy:.1f}" '
            f'stroke="{INK}" stroke-width="{11.5 * sc:.1f}" stroke-linecap="round"/>'
            f'<line x1="{sx_st:.1f}" y1="{sy_st:.1f}" x2="{cx:.1f}" y2="{cy:.1f}" '
            f'stroke="#6e3a22" stroke-width="{6.5 * sc:.1f}" stroke-linecap="round"/>'
        )

    parts.append(
        f'<defs><radialGradient id="{gid}" cx="38%" cy="34%" r="68%">'
        f'<stop offset="0%" stop-color="#a8643c"/>'
        f'<stop offset="56%" stop-color="#7b442a"/>'
        f'<stop offset="100%" stop-color="#4e2919"/>'
        f'</radialGradient></defs>'
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_deg:.2f})">'
    )
    # Rim thickness edge behind main face in side/3-4 views
    if v in ("side", "three_quarter"):
        edge_dx = -fd * (6.5 if v == "side" else 4.5) * sc
        parts.append(
            f'<ellipse cx="{edge_dx:.1f}" cy="0" rx="{r_x:.1f}" ry="{r_y:.1f}" '
            f'fill="#4a2617" stroke="{INK}" stroke-width="{3.4 * sc:.1f}"/>'
        )
    # Main domed hide face + hammered gold rim
    parts.append(
        f'<ellipse cx="0" cy="0" rx="{r_x:.1f}" ry="{r_y:.1f}" '
        f'fill="url(#{gid})" stroke="{INK}" stroke-width="{3.8 * sc:.1f}"/>'
        f'<ellipse cx="0" cy="0" rx="{r_x * 0.87:.1f}" ry="{r_y * 0.87:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="{3.2 * sc:.1f}"/>'
        f'<ellipse cx="0" cy="0" rx="{r_x * 0.72:.1f}" ry="{r_y * 0.72:.1f}" '
        f'fill="none" stroke="{GOLD_D}" stroke-width="{1.6 * sc:.1f}" opacity="0.72"/>'
    )
    # Four traditional Indian Dhal brass bosses (katori) + warm highlight glint
    boss_shift = fd * (r_x * 0.16 if v != "front" else 0.0)
    boss_r = max(3.6, 6.2 * sc)
    boss_rx = boss_r * (0.72 if v == "side" else (0.86 if v == "three_quarter" else 1.0))
    for bx_k, by_k in ((-0.36, -0.34), (0.36, -0.34), (-0.36, 0.34), (0.36, 0.34)):
        bx_p = boss_shift + bx_k * r_x
        by_p = by_k * r_y
        parts.append(
            f'<ellipse cx="{bx_p:.1f}" cy="{by_p:.1f}" rx="{boss_rx:.1f}" ry="{boss_r:.1f}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
            f'<circle cx="{bx_p - boss_rx * 0.25:.1f}" cy="{by_p - boss_r * 0.25:.1f}" '
            f'r="{boss_r * 0.30:.1f}" fill="{GOLD_L}" stroke="none"/>'
        )
    # Center boss / crescent medallion
    parts.append(
        f'<ellipse cx="{boss_shift:.1f}" cy="0" rx="{boss_rx * 1.15:.1f}" ry="{boss_r * 1.15:.1f}" '
        f'fill="{WARM_GOLD}" stroke="{INK}" stroke-width="{2.2 * sc:.1f}"/>'
        f'<path d="M{boss_shift - r_x * 0.22:.1f} {-r_y * 0.56:.1f} Q{boss_shift:.1f} {-r_y * 0.42:.1f} '
        f'{boss_shift + r_x * 0.22:.1f} {-r_y * 0.56:.1f}" fill="none" stroke="{GOLD_L}" '
        f'stroke-width="{2.2 * sc:.1f}" stroke-linecap="round" opacity="0.86"/>'
        f'</g></g>'
    )
    return "".join(parts)


# --------------------------------------------------------------------------- 3-PHASE COMBAT MOVES
def _tq_legs_ground_dy(legs):
    """Exact vertical ground offset matching crayon_human._legs_tq ankle height (baseline y=1850)."""
    if not isinstance(legs, dict):
        return 0.0
    ays = []
    for k in ("L", "R"):
        sp = legs.get(k) or {}
        th = math.radians(_safe_float(sp.get("thigh", 0.0), 0.0))
        sh = math.radians(_safe_float(sp.get("shin", 0.0), 0.0))
        lft = _clamp(_safe_float(sp.get("lift", 0.0), 0.0), 0.0, 1.0)
        ky = 1310.0 + LEG_L1 * math.cos(th) - lft * 62.0
        ay = ky + LEG_L2 * math.cos(sh) - lft * 38.0
        ays.append(ay)
    if not ays:
        return 0.0
    return round(1850.0 - max(ays), 2)


def _chaikin_smooth(pts, passes=1):
    """Corner-cutting Chaikin smoothing preserving exact start and end points."""
    if not pts or len(pts) < 3:
        return list(pts or [])
    cur = [(float(p[0]), float(p[1])) for p in pts]
    for _ in range(max(1, int(passes))):
        nxt = [cur[0]]
        for i in range(len(cur) - 1):
            x0, y0 = cur[i]
            x1, y1 = cur[i + 1]
            nxt.append((0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1))
            nxt.append((0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1))
        nxt.append(cur[-1])
        cur = nxt
    return cur


_SAREE_LOWER_KEYS = frozenset({"sari", "royal_sari", "lehenga", "ghagra", "skirt"})
_FEMALE_CANON_TOKENS = (
    "chandika", "durga", "kali", "devi", "parvati", "lakshmi",
    "saraswati", "sita", "radha", "draupadi", "shakti", "chamunda", "kaushiki",
)


def _is_saree_garment(spec, canon_actor=None):
    """Detect female saree/lehenga/skirt combatants for dignified stance & drape framing."""
    if isinstance(spec, dict):
        low = str(spec.get("lower") or "").strip().lower()
        if low in _SAREE_LOWER_KEYS:
            return True
        if str(spec.get("gender") or "").strip().lower() == "female" and low in ("", "none", "sari", "dhoti"):
            return True
    if canon_actor is not None:
        cname = str(getattr(canon_actor, "__name__", canon_actor)).strip().lower()
        if any(tok in cname for tok in _FEMALE_CANON_TOKENS):
            return True
    return False


def _apply_saree_safe_framing(state, spec, view, canon_actor=None):
    """Return a shallow-copied CombatState with clean drape shear restraint & saree-safe lunge framing.

    - Prevents extreme `skewX` lower-garment shear (stiff diagonal ironing-board hem) on both sarees
      (clamped to +/-6.5 deg) and dhotis (clamped to +/-12.0 deg), while preserving flowing pallu & hair.
    - For saree combatants in deep lunges, moderates extreme leg stride separation and re-grounds
      feet cleanly so the saree hem drapes naturally over both legs with zero stiff hem clipping.
    """
    st = dict(state)
    v = _normalize_view(view)
    is_saree = _is_saree_garment(spec, canon_actor=canon_actor)

    raw_cs = _safe_float(st.get("cloth_sway", 0.0), 0.0)
    raw_ps = _safe_float(st.get("pallu_sway", 0.0), 0.0)
    if is_saree:
        st["cloth_sway"] = round(_clamp(raw_cs * 0.24, -6.5, 6.5), 2)
        st["pallu_sway"] = round(_clamp(raw_ps * 0.78, -18.0, 18.0), 2)
    else:
        st["cloth_sway"] = round(_clamp(raw_cs * 0.48, -12.0, 12.0), 2)
        st["pallu_sway"] = round(_clamp(raw_ps * 0.85, -22.0, 22.0), 2)

    if is_saree and isinstance(st.get("legs"), dict) and canon_actor is None:
        new_legs = {}
        if v == "front":
            for side_k, ld in st["legs"].items():
                d2 = dict(ld)
                d2["thigh"] = round(_clamp(_safe_float(d2.get("thigh", 16.0), 16.0), -14.0, 23.0), 2)
                d2["shin"] = round(_clamp(_safe_float(d2.get("shin", -8.0), -8.0), -13.0, 12.0), 2)
                new_legs[side_k] = d2
            l_d = new_legs.get("L", {})
            r_d = new_legs.get("R", {})
            _, g_dy = build_front_legs(
                l_d.get("thigh", 16.0), l_d.get("shin", -8.0),
                r_d.get("thigh", 16.0), r_d.get("shin", -8.0),
                left_lift=l_d.get("lift", 0.0), right_lift=r_d.get("lift", 0.0),
            )
            st["legs"] = new_legs
            st["dy"] = round(g_dy + _safe_float(st.get("jump_dy", 0.0), 0.0), 2)
        else:
            # Side & 3/4: refine deep lunge angles so front & back legs stay cleanly framed under saree drape
            for side_k, ld in st["legs"].items():
                d2 = dict(ld)
                th = _safe_float(d2.get("thigh", 0.0), 0.0)
                sh = _safe_float(d2.get("shin", 0.0), 0.0)
                d2["thigh"] = round(_clamp(th * 0.78, -22.0, 36.0), 2)
                d2["shin"] = round(_clamp(sh * 0.80, -34.0, 18.0), 2)
                d2["lift"] = round(_clamp(_safe_float(d2.get("lift", 0.0), 0.0) * 0.75, 0.0, 0.32), 3)
                new_legs[side_k] = d2
            st["legs"] = new_legs
            if v == "three_quarter":
                st["dy"] = round(_tq_legs_ground_dy(new_legs) + _safe_float(st.get("jump_dy", 0.0), 0.0), 2)
            else:
                ays = []
                for ld in new_legs.values():
                    th_r = math.radians(ld["thigh"])
                    sh_r = math.radians(ld["shin"])
                    lft = ld["lift"]
                    ky = 1310.0 + LEG_L1 * math.cos(th_r) - lft * 62.0
                    ay = ky + LEG_L2 * math.cos(sh_r) - lft * 42.0
                    ays.append(ay)
                st["dy"] = round((1850.0 - max(ays)) + _safe_float(st.get("jump_dy", 0.0), 0.0), 2)
    return st


def _restrain_fx_away_from_head(pt, head_scr, fx_sc, min_rx=68.0, min_ry=96.0):
    """Push an FX anchor gently outside the protected face+crown ellipse so faces & crowns stay crisp."""
    hx = float(head_scr[0])
    hy = float(head_scr[1]) - 26.0 * float(fx_sc)
    rx = max(12.0, float(min_rx) * float(fx_sc))
    ry = max(16.0, float(min_ry) * float(fx_sc))
    dx = float(pt[0]) - hx
    dy = float(pt[1]) - hy
    norm = math.hypot(dx / rx, dy / ry)
    if norm >= 1.0:
        return (float(pt[0]), float(pt[1]))
    if norm < 1e-4:
        return (hx + rx * 1.15, hy + ry * 0.35)
    push = 1.06 / norm
    return (hx + dx * push, hy + dy * push)


def _trim_smear_outside_head(scr_pts, head_scr, fx_sc):
    """Keep weapon-tip smear arcs strictly clear of the face and crown silhouette."""
    if not scr_pts or len(scr_pts) < 3:
        return list(scr_pts or [])
    hx = float(head_scr[0])
    hy = float(head_scr[1]) - 48.0 * float(fx_sc)
    rx = 76.0 * float(fx_sc)
    ry = 126.0 * float(fx_sc)

    def _inside_head(p):
        return math.hypot((p[0] - hx) / rx, (p[1] - hy) / ry) < 1.0

    # Trim leading tail points that sweep through the crown/face, keeping at least 3 tip-side points
    start_idx = 0
    for idx in range(len(scr_pts) - 3):
        if _inside_head(scr_pts[idx]):
            start_idx = idx + 1
    trimmed = list(scr_pts[start_idx:])
    out = []
    for i, p in enumerate(trimmed):
        if i < len(trimmed) - 1 and _inside_head(p):
            out.append(_restrain_fx_away_from_head(p, (head_scr[0], head_scr[1] - 22.0 * float(fx_sc)), fx_sc, min_rx=76.0, min_ry=126.0))
        else:
            out.append(p)
    return out


def _make_state(move, t, facing, phase, arms, legs, dx=0.0, hip_h=528.0, jump_dy=0.0,
                tilt=0.0, lean=0.0, head_tilt=0.0, squash_amt=0.0,
                expression="stern", mouth="stern", brow_dy=0.0, eye_pop=None, gaze=None,
                hair_sway=0.0, cloth_sway=0.0, pallu_sway=0.0,
                near_arm_angles=(0.0, 10.0), far_arm_angles=(0.0, 10.0),
                weapon_hold_deg=0.0, weapon_len=340.0, weapon_which="near",
                fx_spec=None, view="side", front_legs_dy=None,
                near_ul=ARM_UL, near_fl=ARM_FL, far_ul=ARM_UL, far_fl=ARM_FL,
                near_dy=0.0, far_dy=0.0, near_side=None, far_side=None):
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    sx, sy = anim.squash_stretch(squash_amt, max_delta=0.11)
    if v == "side":
        dy_ground = (540.0 - float(hip_h)) + float(jump_dy)
    elif v == "three_quarter":
        dy_ground = _tq_legs_ground_dy(legs) + float(jump_dy)
    else:
        dy_ground = (float(front_legs_dy) if front_legs_dy is not None else 0.0) + float(jump_dy)
    _, e_near, w_near = arm_joints_design_view(
        "near", fd, near_arm_angles[0], near_arm_angles[1], view=v,
        ul=near_ul, fl=near_fl, dy=near_dy, side_override=near_side,
    )
    _, e_far, w_far = arm_joints_design_view(
        "far", fd, far_arm_angles[0], far_arm_angles[1], view=v,
        ul=far_ul, fl=far_fl, dy=far_dy, side_override=far_side,
    )
    w_active = w_near if weapon_which == "near" else w_far
    tip_d = weapon_tip_design_view(w_active, fd, weapon_hold_deg, view=v, length=weapon_len)
    return dict(
        move=move,
        t=round(float(t), 4),
        view=v,
        facing=fd,
        phase=phase,
        arms=arms,
        legs=legs,
        dx=round(fd * float(dx), 2),
        dy=round(dy_ground, 2),
        jump_dy=round(float(jump_dy), 2),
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
        gaze=gaze if gaze is not None else (fd * 5.0, 0.0),
        hair_sway=round(fd * float(hair_sway), 2),
        cloth_sway=round(fd * float(cloth_sway), 2),
        pallu_sway=round(fd * float(pallu_sway), 2),
        neck_sway=round(fd * float(cloth_sway) * 0.45, 2),
        jewel_sway=round(fd * float(hair_sway) * 0.75, 2),
        hand_near_design=w_near,
        hand_far_design=w_far,
        elbow_near_design=e_near,
        elbow_far_design=e_far,
        weapon_tip_design=tip_d,
        weapon_hold_deg=weapon_hold_deg,
        weapon_len=weapon_len,
        fx_spec=fx_spec or {},
    )


def sword_slash(t, facing=1, weapon="khadga_straight", offhand=None, smear_color="#fff0b8",
                smear_edge="#fff7e2", view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _sword_slash_front(t, facing=facing, weapon=weapon, offhand=offhand, smear_color=smear_color, smear_edge=smear_edge)
    """High-to-low diagonal sword cleave with S-curve anticipation coil, shoulder-elbow-wrist whip lag,
    grounded front-knee lunge weight transfer, impact squash, and billowing cloth/hair follow-through."""
    u = _clamp01(t)
    keys = [
        (0.00, dict(u_n=52,  f_n=108, h_deg=32,   u_f=28,  f_f=74,  f_dx=88,  b_dx=-96,  hip=510, dx=0,   tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.28, dict(u_n=212, f_n=238, h_deg=-58,  u_f=68,  f_f=122, f_dx=38,  b_dx=-144, hip=464, dx=-46, tilt=-16, lean=-8, ht=-9, sq=-0.075, fl=0.22, bl=0.0, hair=18,  cloth=16,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.42, dict(u_n=112, f_n=142, h_deg=54,   u_f=6,   f_f=44,  f_dx=188, b_dx=-156, hip=452, dx=68,  tilt=14,  lean=7,  ht=3,  sq=0.075,  fl=0.18, bl=0.0, hair=-22, cloth=-20, expr="angry", mouth="grit"),  "snap"),
        (0.54, dict(u_n=28,  f_n=48,  h_deg=138,  u_f=-42, f_f=-18, f_dx=232, b_dx=-176, hip=426, dx=128, tilt=22,  lean=10, ht=7,  sq=-0.085, fl=0.0,  bl=0.0, hair=-28, cloth=-25, expr="angry", mouth="ah"),    "out3"),
        (0.72, dict(u_n=16,  f_n=36,  h_deg=148,  u_f=-46, f_f=-20, f_dx=220, b_dx=-168, hip=438, dx=120, tilt=17,  lean=8,  ht=5,  sq=-0.035, fl=0.0,  bl=0.0, hair=-18, cloth=-16, expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(u_n=52,  f_n=108, h_deg=32,   u_f=28,  f_f=74,  f_dx=88,  b_dx=-96,  hip=510, dx=18,  tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    u_n, f_n, h_deg, _vel = _whip_kinematics(keys, u, "u_n", "f_n", "h_deg", lag_fore=0.048, lag_wrist=0.078, whip_gain=1.05)
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.068, gain=1.05)
    phase = ("anticipation" if u < 0.30 else
             "strike" if u < 0.56 else
             "follow_through" if u < 0.78 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="fist" if offhand else "open", hold=offhand, hold_deg=15),
        side_arm("near", facing, u_n, f_n, hand="fist", hold=weapon, hold_deg=h_deg),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-12 if k["fl"] > 0.08 else 0,
        back_foot=18 if 0.36 < u < 0.80 else 0,
    )

    smear_pts_design = []
    smear_alpha = 0.0
    if 0.35 <= u <= 0.61:
        smear_alpha = 0.78 * math.sin(math.pi * _clamp01((u - 0.35) / 0.26))
        t_tail = max(0.33, u - 0.115)
        for j in range(9):
            tj = t_tail + (u - t_tail) * (j / 8.0)
            kj = _kf_dict(keys, tj)
            un_j, fn_j, hd_j, _ = _whip_kinematics(keys, tj, "u_n", "f_n", "h_deg", lag_fore=0.048, lag_wrist=0.078, whip_gain=1.05)
            _, _, wj = arm_joints_design_view("near", facing, un_j, fn_j, view=v)
            tip_j = weapon_tip_design_view(wj, facing, hd_j, view=v, length=365.0)
            lj = build_side_legs(facing, kj["f_dx"], kj["b_dx"], hip_h=kj["hip"], front_lift=kj["fl"], back_lift=kj["bl"])
            dy_j = _tq_legs_ground_dy(lj) if v == "three_quarter" else (540.0 - kj["hip"])
            smear_pts_design.append((tip_j, kj["tilt"], kj["dx"], dy_j))

    dust_prog = _clamp01((u - 0.42) / 0.44) if u >= 0.42 else -1.0
    fx = dict(
        smear_pts=smear_pts_design,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=21.0,
        whip_accent=True,
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
        speed_lines_intensity=(0.36 * math.sin(math.pi * (u - 0.32) / 0.26) if 0.32 <= u <= 0.58 else 0.0),
        speed_lines_mode="horizontal",
    )

    return _make_state(
        "sword_slash", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if phase == "strike" else 2.5,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.32,
        near_arm_angles=(u_n, f_n), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=h_deg, weapon_len=365.0, weapon_which="near", fx_spec=fx, view=v,
    )


def trishula_thrust(t, facing=1, weapon="trishula", smear_color="#d4e8f4", smear_edge="#fff7e2", view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _trishula_thrust_front(t, facing=facing, weapon=weapon, smear_color=smear_color, smear_edge=smear_edge)
    """Coiled back-weight S-curve anticipation -> explosive horizontal chest-level Trishula lunge
    with forearm punch-through whip, grounded front-knee weight shift, crisp horizontal smear, and shockwave."""
    u = _clamp01(t)
    # Note: h_deg is tilt-compensated (90 - tilt) during strike so the trident drives DEAD HORIZONTAL at chest height!
    keys = [
        (0.00, dict(u_n=32,  f_n=84,  h_deg=82, u_f=56,  f_f=98,  f_dx=92,  b_dx=-96,  hip=508, dx=0,   tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.30, dict(u_n=-20, f_n=78,  h_deg=86, u_f=80,  f_f=118, f_dx=36,  b_dx=-162, hip=444, dx=-66, tilt=-14, lean=-8, ht=-6, sq=-0.09,  fl=0.16, bl=0.0, hair=20,  cloth=18,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.46, dict(u_n=98,  f_n=112, h_deg=69, u_f=-14, f_f=20,  f_dx=238, b_dx=-184, hip=424, dx=144, tilt=20,  lean=9,  ht=-2, sq=0.085,  fl=0.06, bl=0.0, hair=-28, cloth=-26, expr="angry", mouth="ah"),    "snap"),
        (0.56, dict(u_n=104, f_n=116, h_deg=67, u_f=-38, f_f=-14, f_dx=252, b_dx=-192, hip=418, dx=162, tilt=21,  lean=10, ht=-2, sq=-0.07,  fl=0.0,  bl=0.0, hair=-25, cloth=-23, expr="angry", mouth="grit"),  "out"),
        (0.76, dict(u_n=86,  f_n=100, h_deg=74, u_f=-20, f_f=12,  f_dx=224, b_dx=-172, hip=442, dx=140, tilt=14,  lean=6,  ht=-1, sq=-0.025, fl=0.0,  bl=0.0, hair=-13, cloth=-12, expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(u_n=32,  f_n=84,  h_deg=82, u_f=56,  f_f=98,  f_dx=92,  b_dx=-96,  hip=508, dx=24,  tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    u_n, f_n, h_deg, _vel = _whip_kinematics(keys, u, "u_n", "f_n", "h_deg", lag_fore=0.038, lag_wrist=0.055, whip_gain=0.85)
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.065, gain=1.08)
    phase = ("anticipation" if u < 0.32 else
             "strike" if u < 0.56 else
             "follow_through" if u < 0.78 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
        side_arm("near", facing, u_n, f_n, hand="fist", hold=weapon, hold_deg=h_deg),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-10 if k["fl"] > 0.06 else 0,
        back_foot=24 if 0.34 <= u <= 0.80 else 0,
    )

    smear_pts = []
    smear_alpha = 0.0
    if 0.35 <= u <= 0.61:
        smear_alpha = 0.76 * math.sin(math.pi * _clamp01((u - 0.35) / 0.26))
        _, _, w_cur = arm_joints_design_view("near", facing, u_n, f_n, view=v)
        tip_cur = weapon_tip_design_view(w_cur, facing, h_deg, view=v, length=435.0)
        dy_cur = _tq_legs_ground_dy(legs) if v == "three_quarter" else (540.0 - k["hip"])
        if v == "three_quarter":
            vx_s = tip_cur[0] - w_cur[0]
            vy_s = tip_cur[1] - w_cur[1]
            vlen = max(1.0, math.hypot(vx_s, vy_s))
            ux_s, uy_s = vx_s / vlen, vy_s / vlen
            trail_len = 290.0 * math.sin(math.pi * _clamp01((u - 0.35) / 0.26))
            for j in range(7):
                frac = (6 - j) / 6.0
                pt_j = (tip_cur[0] - ux_s * trail_len * frac, tip_cur[1] - uy_s * trail_len * frac)
                smear_pts.append((pt_j, k["tilt"], k["dx"], dy_cur))
        else:
            for j in range(7):
                tj = max(0.32, u - (6 - j) * 0.020)
                kj = _kf_dict(keys, tj)
                un_j, fn_j, hd_j, _ = _whip_kinematics(keys, tj, "u_n", "f_n", "h_deg", lag_fore=0.038, lag_wrist=0.055, whip_gain=0.85)
                _, _, wj = arm_joints_design_view("near", facing, un_j, fn_j, view=v)
                tip_j = weapon_tip_design_view(wj, facing, hd_j, view=v, length=435.0)
                smear_pts.append((tip_j, kj["tilt"], kj["dx"], 540.0 - kj["hip"]))

    impact_u = _clamp01((u - 0.44) / 0.30) if 0.44 <= u <= 0.74 else -1.0
    dust_prog = _clamp01((u - 0.34) / 0.45) if u >= 0.34 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=15.0,
        smear_same_frame=(v == "three_quarter"),
        whip_accent=True,
        speed_lines_intensity=(0.38 * math.sin(math.pi * (u - 0.33) / 0.25) if 0.33 <= u <= 0.58 else 0.0),
        speed_lines_mode="horizontal",
        thrust_shockwave_u=impact_u,
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )

    return _make_state(
        "trishula_thrust", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if phase == "strike" else 2.5,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.35,
        near_arm_angles=(u_n, f_n), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=h_deg, weapon_len=435.0, weapon_which="near", fx_spec=fx, view=v,
    )


def gada_smash(t, facing=1, weapon="gada", smear_color="#ffd670", smear_edge="#fff9e2", view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _gada_smash_front(t, facing=facing, weapon=weapon, smear_color=smear_color, smear_edge=smear_edge)
    """Heavy two-handed overhead mace windup -> whip-cleave ground-slam impact shockwave + dust eruption."""
    u = _clamp01(t)
    # Windup swings mace clearly behind & above crown (u_n=222..234, h_deg=-76..-88) for crisp silhouette!
    keys = [
        (0.00, dict(u_n=48,  f_n=96,  h_deg=24,  u_f=54,  f_f=102, f_dx=88,  b_dx=-92,  hip=508, dx=0,   jdy=0,   tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.24, dict(u_n=220, f_n=240, h_deg=-74, u_f=224, f_f=244, f_dx=54,  b_dx=-122, hip=488, dx=-30, jdy=-18, tilt=-13, lean=-6, ht=-10, sq=0.065,  fl=0.24, bl=0.0, hair=18,  cloth=16,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.36, dict(u_n=232, f_n=252, h_deg=-88, u_f=236, f_f=256, f_dx=42,  b_dx=-132, hip=482, dx=-40, jdy=-28, tilt=-17, lean=-9, ht=-12, sq=0.085,  fl=0.30, bl=0.0, hair=24,  cloth=20,  expr="angry", mouth="grit"),  "out"),
        (0.50, dict(u_n=112, f_n=136, h_deg=56,  u_f=116, f_f=140, f_dx=184, b_dx=-146, hip=452, dx=72,  jdy=0,   tilt=16,  lean=8,  ht=5,   sq=0.065,  fl=0.06, bl=0.0, hair=-26, cloth=-22, expr="angry", mouth="ah"),    "snap"),
        (0.58, dict(u_n=38,  f_n=56,  h_deg=138, u_f=44,  f_f=62,  f_dx=222, b_dx=-172, hip=408, dx=118, jdy=0,   tilt=26,  lean=12, ht=10,  sq=-0.105, fl=0.0,  bl=0.0, hair=-30, cloth=-26, expr="angry", mouth="grit"),  "in"),
        (0.76, dict(u_n=36,  f_n=54,  h_deg=140, u_f=42,  f_f=60,  f_dx=214, b_dx=-166, hip=422, dx=112, jdy=0,   tilt=21,  lean=10, ht=7,   sq=-0.045, fl=0.0,  bl=0.0, hair=-16, cloth=-14, expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(u_n=48,  f_n=96,  h_deg=24,  u_f=54,  f_f=102, f_dx=88,  b_dx=-92,  hip=508, dx=22,  jdy=0,   tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    u_n, f_n, h_deg, _vel = _whip_kinematics(keys, u, "u_n", "f_n", "h_deg", lag_fore=0.052, lag_wrist=0.082, whip_gain=1.08)
    _, _, w_near_g = arm_joints_design_view("near", facing, u_n, f_n, view=v)
    u_f, f_f, far_ul_g, far_fl_g = _solve_two_hand_grip_arm(
        "far", facing, w_near_g, h_deg, view=v, grip_offset=44.0,
    )
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.070, gain=1.08)
    phase = ("anticipation" if u < 0.38 else
             "strike" if u < 0.56 else
             "impact" if u < 0.72 else
             "follow_through" if u < 0.84 else "recover")

    arms = [
        side_arm("far", facing, u_f, f_f, hand="fist", hold=None, ul=far_ul_g, fl=far_fl_g),
        side_arm("near", facing, u_n, f_n, hand="fist", hold=weapon, hold_deg=h_deg),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-14 if k["fl"] > 0.10 else 0,
        back_foot=22 if 0.48 <= u <= 0.82 else 0,
    )

    smear_pts = []
    smear_alpha = 0.0
    if 0.41 <= u <= 0.62:
        smear_alpha = 0.78 * math.sin(math.pi * _clamp01((u - 0.41) / 0.21))
        t_tail = max(0.38, u - 0.12)
        for j in range(9):
            tj = t_tail + (u - t_tail) * (j / 8.0)
            kj = _kf_dict(keys, tj)
            un_j, fn_j, hd_j, _ = _whip_kinematics(keys, tj, "u_n", "f_n", "h_deg", lag_fore=0.052, lag_wrist=0.082, whip_gain=1.08)
            _, _, wj = arm_joints_design_view("near", facing, un_j, fn_j, view=v)
            tip_j = weapon_tip_design_view(wj, facing, hd_j, view=v, length=315.0)
            lj = build_side_legs(facing, kj["f_dx"], kj["b_dx"], hip_h=kj["hip"], front_lift=kj["fl"], back_lift=kj["bl"])
            dy_j = (_tq_legs_ground_dy(lj) + kj["jdy"]) if v == "three_quarter" else (540.0 - kj["hip"] + kj["jdy"])
            smear_pts.append((tip_j, kj["tilt"], kj["dx"], dy_j))

    slam_u = _clamp01((u - 0.56) / 0.38) if 0.56 <= u <= 0.94 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=24.0,
        whip_accent=True,
        ground_slam_u=slam_u,
        impact_u=_clamp01((u - 0.56) / 0.26) if 0.56 <= u <= 0.82 else -1.0,
        speed_lines_intensity=(0.36 * math.sin(math.pi * (u - 0.42) / 0.20) if 0.42 <= u <= 0.62 else 0.0),
        speed_lines_mode="radial",
    )

    return _make_state(
        "gada_smash", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.5 if phase in ("strike", "impact") else 2.5,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.32,
        near_arm_angles=(u_n, f_n), far_arm_angles=(u_f, f_f),
        far_ul=far_ul_g, far_fl=far_fl_g,
        weapon_hold_deg=h_deg, weapon_len=315.0, weapon_which="near", fx_spec=fx, view=v,
    )


def shield_block(t, facing=1, shield="dhal", weapon="khadga", impact_t=0.48, view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _shield_block_front(t, facing=facing, shield=shield, weapon=weapon, impact_t=impact_t)
    """Braced defensive shield guard -> deep grounded impact compression squash, forearm recoil lag,
    metallic sparks + skid dust + billowing cloth/hair -> counter-ready."""
    u = _clamp01(t)
    it = _clamp(impact_t, 0.25, 0.65)
    keys = [
        (0.00,                 dict(u_n=34,  f_n=96,  h_deg=18,  u_f=44, f_f=114, s_deg=0,   f_dx=96,  b_dx=-96,  hip=504, dx=0,   tilt=4,   lean=2,  ht=-2, sq=0.00,   hair=0,  cloth=0,  expr="stern", mouth="stern")),
        (it - 0.14,            dict(u_n=8,   f_n=66,  h_deg=-14, u_f=72, f_f=144, s_deg=10,  f_dx=146, b_dx=-136, hip=458, dx=18,  tilt=12,  lean=6,  ht=3,  sq=-0.045, hair=-8, cloth=-8, expr="stern", mouth="grit"),  "antic_snap"),
        (it,                   dict(u_n=-18, f_n=34,  h_deg=-28, u_f=60, f_f=148, s_deg=-10, f_dx=172, b_dx=-162, hip=420, dx=-30, tilt=-13, lean=-9, ht=-7, sq=-0.105, hair=22, cloth=20, expr="angry", mouth="grit"),  "snap"),
        (it + 0.14,            dict(u_n=-12, f_n=42,  h_deg=-22, u_f=56, f_f=140, s_deg=-6,  f_dx=164, b_dx=-170, hip=430, dx=-52, tilt=-10, lean=-8, ht=-5, sq=-0.065, hair=19, cloth=17, expr="angry", mouth="grit"),  "recoil"),
        (min(0.92, it + 0.34), dict(u_n=28,  f_n=84,  h_deg=12,  u_f=56, f_f=126, s_deg=4,   f_dx=120, b_dx=-120, hip=484, dx=-24, tilt=3,   lean=2,  ht=-1, sq=0.02,   hair=5,  cloth=4,  expr="stern", mouth="stern"), "inout"),
        (1.00,                 dict(u_n=34,  f_n=96,  h_deg=18,  u_f=44, f_f=114, s_deg=0,   f_dx=96,  b_dx=-96,  hip=504, dx=-14, tilt=4,   lean=2,  ht=-2, sq=0.00,   hair=0,  cloth=0,  expr="stern", mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    u_sh, f_sh, s_deg, _ = _whip_kinematics(keys, u, "u_f", "f_f", "s_deg", lag_fore=0.036, lag_wrist=0.055, whip_gain=0.82)
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.062, gain=1.08)
    phase = ("anticipation" if u < it - 0.04 else
             "impact" if u < it + 0.16 else
             "follow_through" if u < it + 0.34 else "recover")

    use_dyn_shield = bool(shield)
    arms = [
        side_arm("far", facing, k["u_n"], k["f_n"], hand="fist" if weapon else "open", hold=weapon, hold_deg=k["h_deg"]),
        side_arm("near", facing, u_sh, f_sh, hand="fist", hold=None if use_dyn_shield else shield, hold_deg=s_deg),
    ]
    legs = build_side_legs(facing, k["f_dx"], k["b_dx"], hip_h=k["hip"], front_foot=-11 if it <= u < it + 0.28 else 0)

    spark_u = _clamp01((u - it) / 0.28) if it <= u <= it + 0.28 else -1.0
    dust_prog = _clamp01((u - it) / 0.36) if u >= it else -1.0
    fx = dict(
        dynamic_shield=use_dyn_shield,
        shield_deg=s_deg,
        shield_spark_u=spark_u,
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )

    return _make_state(
        "shield_block", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if phase == "impact" else 2.5,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.28,
        near_arm_angles=(u_sh, f_sh), far_arm_angles=(k["u_n"], k["f_n"]),
        weapon_hold_deg=s_deg, weapon_len=85.0, weapon_which="near", fx_spec=fx, view=v,
    )


def bow_draw_and_loose(t, facing=1, glow_color="#ffe27a", view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _bow_draw_and_loose_front(t, facing=facing, glow_color=glow_color)
    """Profile archery stance: raise & brace -> full tension draw (elbow high back, hand by cheek,
    flexing bow + V-string + glowing nocked arrow) -> crisp release + streaking arrow + shoulder-high follow-through!"""
    u = _clamp01(t)
    keys = [
        (0.00, dict(u_f=76,  f_f=92,  u_n=10,  f_n=104, draw=0.08, f_dx=100, b_dx=-105, hip=514, dx=0,   tilt=2,   lean=1,  ht=0,  sq=0.00,   fl=0.0,  bl=0.0, hair=0,   cloth=0,   expr="stern", mouth="stern")),
        (0.18, dict(u_f=88,  f_f=96,  u_n=-18, f_n=108, draw=0.38, f_dx=126, b_dx=-126, hip=496, dx=4,   tilt=-3,  lean=-1, ht=-2, sq=-0.025, fl=0.08, bl=0.0, hair=4,   cloth=3,   expr="stern", mouth="mm"),    "antic_snap"),
        (0.46, dict(u_f=93,  f_f=99,  u_n=-50, f_n=112, draw=0.95, f_dx=152, b_dx=-148, hip=482, dx=-12, tilt=-7,  lean=-4, ht=-4, sq=-0.055, fl=0.0,  bl=0.0, hair=12,  cloth=9,   expr="stern", mouth="grit"),  "out"),
        (0.56, dict(u_f=94,  f_f=100, u_n=-58, f_n=114, draw=1.00, f_dx=156, b_dx=-152, hip=478, dx=-14, tilt=-8,  lean=-5, ht=-5, sq=-0.060, fl=0.0,  bl=0.0, hair=14,  cloth=10,  expr="angry", mouth="grit"),  "inout"),
        (0.64, dict(u_f=106, f_f=114, u_n=-88, f_n=-76, draw=0.00, f_dx=150, b_dx=-146, hip=490, dx=-22, tilt=-11, lean=-6, ht=-2, sq=0.065,  fl=0.0,  bl=0.0, hair=-18, cloth=-15, expr="angry", mouth="ah"),    "snap"),
        (0.80, dict(u_f=98,  f_f=108, u_n=-72, f_n=-60, draw=0.00, f_dx=138, b_dx=-136, hip=498, dx=-16, tilt=-5,  lean=-2, ht=-1, sq=0.015,  fl=0.0,  bl=0.0, hair=-9,  cloth=-7,  expr="stern", mouth="stern"), "recoil"),
        (1.00, dict(u_f=82,  f_f=96,  u_n=20,  f_n=62,  draw=0.00, f_dx=110, b_dx=-110, hip=512, dx=-4,  tilt=0,   lean=0,  ht=0,  sq=0.00,   fl=0.0,  bl=0.0, hair=0,   cloth=0,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    u_n, f_n, _, _ = _whip_kinematics(keys, u, "u_n", "f_n", None, lag_fore=0.036, whip_gain=0.78)
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.060, gain=1.0)
    released = (u >= 0.58)
    arrow_flight = _clamp01((u - 0.58) / 0.36) if released else 0.0
    phase = ("anticipation" if u < 0.58 else
             "strike" if u < 0.72 else
             "follow_through" if u < 0.88 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="fist", hold=None),
        side_arm("near", facing, u_n, f_n, hand="open" if released else "fist", hold=None),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-8 if 0.56 <= u <= 0.76 else 0,
        back_foot=14 if 0.38 <= u <= 0.78 else 0,
    )

    fx = dict(
        dynamic_bow=True,
        bow_draw_amt=k["draw"],
        bow_released=released,
        arrow_flight=arrow_flight,
        glow_color=glow_color,
        speed_lines_intensity=(0.36 * (1.0 - arrow_flight) if released and arrow_flight < 0.65 else 0.0),
        speed_lines_mode="horizontal",
    )

    return _make_state(
        "bow_draw_and_loose", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.5 if k["draw"] > 0.5 else 2.0,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.25,
        near_arm_angles=(u_n, f_n), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=90.0, weapon_len=160.0, weapon_which="far", fx_spec=fx, view=v,
    )


def chakra_throw(t, facing=1, glow_color="#ffd85a", view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _chakra_throw_front(t, facing=facing, glow_color=glow_color)
    """Spinning Sudarshana-style golden discus windup -> whip-arm launch with luminous tapered flight trail."""
    u = _clamp01(t)
    keys = [
        (0.00, dict(u_n=58,  f_n=122, u_f=34,  f_f=86,  f_dx=88,  b_dx=-92,  hip=514, dx=0,   tilt=2,   lean=1,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0, hair=0,   cloth=0,   expr="stern", mouth="stern")),
        (0.32, dict(u_n=-64, f_n=-12, u_f=78,  f_f=112, f_dx=54,  b_dx=-148, hip=472, dx=-40, tilt=-16, lean=-9, ht=-6, sq=-0.068, fl=0.16, bl=0.0, hair=18,  cloth=15,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.50, dict(u_n=96,  f_n=108, u_f=-18, f_f=22,  f_dx=204, b_dx=-158, hip=452, dx=86,  tilt=18,  lean=9,  ht=2,  sq=0.072,  fl=0.0,  bl=0.0, hair=-22, cloth=-19, expr="angry", mouth="ah"),    "snap"),
        (0.70, dict(u_n=120, f_n=136, u_f=-34, f_f=8,   f_dx=192, b_dx=-150, hip=468, dx=78,  tilt=12,  lean=5,  ht=0,  sq=-0.025, fl=0.0,  bl=0.0, hair=-13, cloth=-11, expr="stern", mouth="stern"), "recoil"),
        (1.00, dict(u_n=48,  f_n=112, u_f=34,  f_f=86,  f_dx=88,  b_dx=-92,  hip=514, dx=16,  tilt=2,   lean=1,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0, hair=0,   cloth=0,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    u_n, f_n, _, _ = _whip_kinematics(keys, u, "u_n", "f_n", None, lag_fore=0.044, whip_gain=0.96)
    hair_sw, cloth_sw = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.064, gain=1.04)
    launched = (u >= 0.48)
    flight_u = _clamp01((u - 0.48) / 0.48) if launched else 0.0
    phase = ("anticipation" if u < 0.34 else
             "strike" if u < 0.56 else
             "follow_through" if u < 0.78 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
        side_arm("near", facing, u_n, f_n, hand="open", hold=None),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-10 if k["fl"] > 0.06 else 0,
        back_foot=20 if 0.38 <= u <= 0.78 else 0,
    )

    fx = dict(
        chakra_active=True,
        chakra_launched=launched,
        chakra_flight_u=flight_u,
        chakra_spin_deg=u * 1620.0,
        glow_color=glow_color,
        speed_lines_intensity=(0.36 * (1.0 - flight_u) if launched and flight_u < 0.6 else 0.0),
        speed_lines_mode="horizontal",
    )

    return _make_state(
        "chakra_throw", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.5 if phase == "strike" else 2.0,
        hair_sway=hair_sw, cloth_sway=cloth_sw, pallu_sway=cloth_sw * 1.32,
        near_arm_angles=(u_n, f_n), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=90.0, weapon_len=120.0, weapon_which="near", fx_spec=fx, view=v,
    )


def dodge_stepback(t, facing=1, weapon=None, dodge_t=0.45, view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _dodge_stepback_front(t, facing=facing, weapon=weapon, dodge_t=dodge_t)
    """Expressive agile evasive step-back: quick crouch -> springy backward hop/lean -> heel skid dust & trailing hair/cloth."""
    u = _clamp01(t)
    dt = _clamp(dodge_t, 0.25, 0.65)
    keys = [
        (0.00,                 dict(u_n=44, f_n=104, h_deg=24,  u_f=36, f_f=92,  f_dx=90,  b_dx=-90,  hip=510, dx=0,    jdy=0,   tilt=4,   lean=2,   ht=-2, sq=0.00,  fl=0.0,  bl=0.0,  hair=0,  cloth=0,  expr="stern",     mouth="stern")),
        (dt - 0.12,            dict(u_n=24, f_n=92,  h_deg=10,  u_f=56, f_f=116, f_dx=110, b_dx=-110, hip=458, dx=-22,  jdy=0,   tilt=8,   lean=4,   ht=-4, sq=-0.07, fl=0.0,  bl=0.0,  hair=-6, cloth=-6, expr="surprised", mouth="mm"),    "in"),
        (dt + 0.04,            dict(u_n=62, f_n=126, h_deg=-18, u_f=78, f_f=138, f_dx=65,  b_dx=-168, hip=452, dx=-148, jdy=-38, tilt=-19, lean=-12, ht=-8, sq=0.075, fl=0.42, bl=0.18, hair=26, cloth=22, expr="surprised", mouth="oh"),    "out3"),
        (dt + 0.20,            dict(u_n=48, f_n=112, h_deg=6,   u_f=64, f_f=122, f_dx=142, b_dx=-156, hip=440, dx=-190, jdy=0,   tilt=-12, lean=-8,  ht=-4, sq=-0.08, fl=0.0,  bl=0.0,  hair=22, cloth=19, expr="stern",     mouth="grit"),  "in"),
        (min(0.92, dt + 0.38), dict(u_n=42, f_n=102, h_deg=20,  u_f=44, f_f=100, f_dx=106, b_dx=-108, hip=496, dx=-172, jdy=0,   tilt=2,   lean=1,   ht=-2, sq=0.02,  fl=0.0,  bl=0.0,  hair=6,  cloth=5,  expr="stern",     mouth="stern"), "inout"),
        (1.00,                 dict(u_n=44, f_n=104, h_deg=24,  u_f=36, f_f=92,  f_dx=95,  b_dx=-95,  hip=508, dx=-162, jdy=0,   tilt=4,   lean=2,   ht=-2, sq=0.00,  fl=0.0,  bl=0.0,  hair=0,  cloth=0,  expr="stern",     mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < dt - 0.04 else
             "strike" if u < dt + 0.16 else
             "follow_through" if u < dt + 0.34 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
        side_arm("near", facing, k["u_n"], k["f_n"], hand="fist" if weapon else "open", hold=weapon, hold_deg=k["h_deg"]),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-16 if k["fl"] > 0.15 else (-10 if u >= dt + 0.14 else 0),
    )

    dust_prog = _clamp01((u - (dt + 0.14)) / 0.34) if u >= dt + 0.14 else -1.0
    fx = dict(
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )

    return _make_state(
        "dodge_stepback", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=-4.0 if phase == "strike" else 1.5,
        eye_pop=1.18 if phase == "strike" else None,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=310.0, weapon_which="near", fx_spec=fx, view=v,
    )


def knockback_hit(t, facing=1, weapon=None, hit_t=0.46, view="side"):
    v = _normalize_view(view)
    if v == "front":
        return _knockback_hit_front(t, facing=facing, weapon=weapon, hit_t=hit_t)
    """Expressive hit recoil: impact hunch -> violent backward torso whip, flailing arms, trailing cloth/hair, skid dust."""
    u = _clamp01(t)
    ht0 = _clamp(hit_t, 0.25, 0.65)
    keys = [
        (0.00,                  dict(u_n=40, f_n=98,  h_deg=22,  u_f=36,  f_f=90,  f_dx=92,  b_dx=-92,  hip=508, dx=0,    jdy=0,   tilt=3,   lean=2,   ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, hair=0,  cloth=0,  expr="stern",  mouth="stern")),
        (ht0 - 0.04,            dict(u_n=42, f_n=100, h_deg=20,  u_f=38,  f_f=94,  f_dx=94,  b_dx=-94,  hip=504, dx=0,    jdy=0,   tilt=4,   lean=2,   ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, hair=0,  cloth=0,  expr="stern",  mouth="stern"), "inout"),
        (ht0 + 0.04,            dict(u_n=86, f_n=138, h_deg=-38, u_f=106, f_f=156, f_dx=80,  b_dx=-124, hip=466, dx=-58,  jdy=-18, tilt=-22, lean=-14, ht=-18, sq=-0.105, fl=0.28, bl=0.0, hair=28, cloth=24, expr="scared", mouth="jawdrop"), "out3"),
        (ht0 + 0.20,            dict(u_n=58, f_n=118, h_deg=-18, u_f=74,  f_f=134, f_dx=148, b_dx=-168, hip=434, dx=-165, jdy=0,   tilt=-16, lean=-11, ht=-12, sq=-0.075, fl=0.0,  bl=0.0, hair=24, cloth=20, expr="angry",  mouth="grit"),  "out"),
        (min(0.92, ht0 + 0.38), dict(u_n=34, f_n=90,  h_deg=14,  u_f=42,  f_f=96,  f_dx=118, b_dx=-128, hip=478, dx=-175, jdy=0,   tilt=-2,  lean=-2,  ht=-3,  sq=0.02,   fl=0.0,  bl=0.0, hair=8,  cloth=7,  expr="angry",  mouth="grit"),  "inout"),
        (1.00,                  dict(u_n=40, f_n=98,  h_deg=22,  u_f=36,  f_f=90,  f_dx=96,  b_dx=-96,  hip=504, dx=-168, jdy=0,   tilt=3,   lean=1,   ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, hair=2,  cloth=2,  expr="stern",  mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < ht0 else
             "impact" if u < ht0 + 0.18 else
             "follow_through" if u < ht0 + 0.36 else "recover")

    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"], hand="open", hold=None),
        side_arm("near", facing, k["u_n"], k["f_n"], hand="fist" if weapon else "open", hold=weapon, hold_deg=k["h_deg"]),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k["fl"], back_lift=k["bl"],
        front_foot=-14 if u >= ht0 else 0,
    )

    dust_prog = _clamp01((u - ht0) / 0.40) if u >= ht0 else -1.0
    fx = dict(
        hit_spark_u=_clamp01((u - ht0) / 0.24) if ht0 <= u <= ht0 + 0.24 else -1.0,
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )

    return _make_state(
        "knockback_hit", u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=-5.0 if phase == "impact" else 3.0,
        eye_pop=1.28 if phase == "impact" else None,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=310.0, weapon_which="near", fx_spec=fx, view=v,
    )




# --------------------------------------------------------------------------- FRONT-VIEW BESPOKE CHOREOGRAPHY
def _sword_slash_front(t, facing=1, weapon="khadga_straight", offhand=None,
                       smear_color="#fff0b8", smear_edge=WARM_CREAM):
    """Front-view diagonal sword cleave across the camera with S-curve coil, whip lag & sweeping crescent smear."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    # Angles in front view: + = outward from body, 180 = straight up, - = across chest!
    keys = [
        (0.00, dict(uw=52,  fw=94,  hd=28,   ulw=195, flw=192, uo=34,  fo=74,  ulo=195, flo=190, lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=0,   tilt=-3, lean=-2, ht=0,  sq=0.00,   dyw=-4,  dyo=4,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.28, dict(uw=164, fw=178, hd=-44,  ulw=182, flw=170, uo=62,  fo=-68, ulo=178, flo=168, lt=22, ls=-11, rt=14, rs=-6,  ll=0.0,  rl=0.16, dx=-22, tilt=-13,lean=-7, ht=-6, sq=-0.07,  dyw=-16, dyo=10,  hair=18,  cloth=16,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.44, dict(uw=60,  fw=-48, hd=-78,  ulw=154, flw=142, uo=78,  fo=106, ulo=186, flo=182, lt=29, ls=-14, rt=26, rs=-13, ll=0.0,  rl=0.0,  dx=20,  tilt=11, lean=6,  ht=4,  sq=0.07,   dyw=4,   dyo=-9,  hair=-22, cloth=-20, expr="angry", mouth="ah"),    "snap"),
        (0.56, dict(uw=-24, fw=-78, hd=-114, ulw=168, flw=162, uo=94,  fo=124, ulo=190, flo=186, lt=32, ls=-16, rt=28, rs=-14, ll=0.0,  rl=0.0,  dx=34,  tilt=15, lean=8,  ht=6,  sq=-0.08,  dyw=10,  dyo=-11, hair=-26, cloth=-23, expr="angry", mouth="grit"),  "out3"),
        (0.76, dict(uw=14,  fw=42,  hd=-42,  ulw=180, flw=176, uo=72,  fo=100, ulo=190, flo=186, lt=24, ls=-12, rt=22, rs=-10, ll=0.0,  rl=0.0,  dx=22,  tilt=8,  lean=4,  ht=2,  sq=-0.025, dyw=4,   dyo=-4,  hair=-14, cloth=-12, expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(uw=52,  fw=94,  hd=24,   ulw=195, flw=192, uo=34,  fo=74,  ulo=195, flo=190, lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=4,   tilt=-3, lean=-2, ht=0,  sq=0.00,   dyw=-4,  dyo=4,   hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    _uw_w, _fw_w, _hd_w, _ = _whip_kinematics(keys, u, "uw", "fw", "hd", lag_fore=0.044, lag_wrist=0.072, whip_gain=0.90, enforce_gap=False)
    k["uw"], k["fw"], k["hd"] = _uw_w, _fw_w, _hd_w
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.065, gain=1.05)
    phase = ("anticipation" if u < 0.30 else
             "strike" if u < 0.56 else
             "follow_through" if u < 0.78 else "recover")
    hd_eff = fd * k["hd"]
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"], left_lift=k["ll"], right_lift=k["rl"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="fist" if offhand else "open", hold=offhand,
                  hold_deg=-fd * 18.0, dy=k["dyo"], ul=k["ulo"], fl=k["flo"], back=(u >= 0.38)),
        front_arm(w_side, k["uw"], k["fw"], hand="fist", hold=weapon,
                  hold_deg=hd_eff, dy=k["dyw"], ul=k["ulw"], fl=k["flw"], back=False),
    ]
    smear_pts = []
    smear_alpha = 0.0
    if 0.34 <= u <= 0.61:
        smear_alpha = 0.76 * math.sin(math.pi * _clamp01((u - 0.34) / 0.27))
        t_tail = max(0.31, u - 0.115)
        for j in range(9):
            tj = t_tail + (u - t_tail) * (j / 8.0)
            kj = _kf_dict(keys, tj)
            uw_j, fw_j, hd_j, _ = _whip_kinematics(keys, tj, "uw", "fw", "hd", lag_fore=0.044, lag_wrist=0.072, whip_gain=0.90, enforce_gap=False)
            _, _, wj = arm_joints_design_view("near", fd, uw_j, fw_j, view="front",
                                              ul=kj["ulw"], fl=kj["flw"], dy=kj["dyw"], side_override=w_side)
            tip_j = weapon_tip_design_view(wj, fd, fd * hd_j, view="front", length=350.0)
            _, gdy_j = build_front_legs(kj["lt"], kj["ls"], kj["rt"], kj["rs"], kj["ll"], kj["rl"])
            smear_pts.append((tip_j, kj["tilt"], kj["dx"], gdy_j))

    ring_u = _clamp01((u - 0.38) / 0.28) if 0.38 <= u <= 0.66 else -1.0
    dust_prog = _clamp01((u - 0.44) / 0.40) if u >= 0.44 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=21.0,
        whip_accent=True,
        front_rings_u=ring_u,
        front_rings_anchor="weapon_tip",
        front_rings_color=smear_color,
        front_rings_accent=WARM_AMBER,
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
        speed_lines_intensity=(0.34 * math.sin(math.pi * (u - 0.32) / 0.26) if 0.32 <= u <= 0.58 else 0.0),
        speed_lines_mode="radial",
    )
    return _make_state(
        "sword_slash", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=500.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if phase == "strike" else 2.5, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=hd_eff, weapon_len=350.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["ulw"], near_fl=k["flw"], far_ul=k["ulo"], far_fl=k["flo"],
        near_dy=k["dyw"], far_dy=k["dyo"], near_side=w_side, far_side=o_side,
    )


def _trishula_thrust_front(t, facing=1, weapon="trishula", smear_color=WARM_SKY, smear_edge=WARM_CREAM):
    """Front-view explosive Trishula thrust directly toward the camera with foreshortened arm & warm shock rings."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    keys = [
        (0.00, dict(uw=42,  fw=84,  hd=18,  ulw=192, flw=188, uo=38,  fo=82,  ulo=190, flo=185, lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=0,   tilt=-2, lean=-1, ht=0,  sq=0.00,   dyw=0,   dyo=0,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.30, dict(uw=88,  fw=122, hd=52,  ulw=198, flw=192, uo=48,  fo=-50, ulo=176, flo=162, lt=23, ls=-11, rt=14, rs=-6,  ll=0.0,  rl=0.18, dx=-24, tilt=-13,lean=-7, ht=-4, sq=-0.082, dyw=12,  dyo=-12, hair=16,  cloth=14,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.46, dict(uw=62,  fw=24,  hd=22,  ulw=138, flw=112, uo=82,  fo=116, ulo=184, flo=176, lt=29, ls=-14, rt=26, rs=-13, ll=0.0,  rl=0.0,  dx=14,  tilt=9,  lean=5,  ht=2,  sq=0.085,  dyw=-16, dyo=10,  hair=-24, cloth=-20, expr="angry", mouth="ah"),    "snap"),
        (0.58, dict(uw=66,  fw=28,  hd=26,  ulw=132, flw=106, uo=88,  fo=124, ulo=188, flo=180, lt=31, ls=-15, rt=28, rs=-14, ll=0.0,  rl=0.0,  dx=18,  tilt=10, lean=5,  ht=3,  sq=-0.058, dyw=-16, dyo=10,  hair=-21, cloth=-18, expr="angry", mouth="grit"),  "out"),
        (0.78, dict(uw=50,  fw=76,  hd=24,  ulw=168, flw=160, uo=62,  fo=96,  ulo=190, flo=184, lt=24, ls=-12, rt=22, rs=-10, ll=0.0,  rl=0.0,  dx=8,   tilt=5,  lean=2,  ht=1,  sq=-0.022, dyw=-6,  dyo=4,   hair=-10, cloth=-9,  expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(uw=42,  fw=84,  hd=18,  ulw=192, flw=188, uo=38,  fo=82,  ulo=190, flo=185, lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=2,   tilt=-2, lean=-1, ht=0,  sq=0.00,   dyw=0,   dyo=0,   hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    _uw_t, _fw_t, _hd_t, _ = _whip_kinematics(keys, u, "uw", "fw", "hd", lag_fore=0.036, lag_wrist=0.056, whip_gain=0.82, enforce_gap=False)
    k["uw"], k["fw"], k["hd"] = _uw_t, _fw_t, _hd_t
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.062, gain=1.02)
    phase = ("anticipation" if u < 0.32 else
             "strike" if u < 0.58 else
             "follow_through" if u < 0.78 else "recover")
    hd_eff = fd * k["hd"]
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"], left_lift=k["ll"], right_lift=k["rl"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="open", hold=None, dy=k["dyo"],
                  ul=k["ulo"], fl=k["flo"], back=(u >= 0.40)),
        front_arm(w_side, k["uw"], k["fw"], hand="fist", hold=weapon, hold_deg=hd_eff,
                  dy=k["dyw"], ul=k["ulw"], fl=k["flw"], back=(u < 0.32)),
    ]
    ring_u = _clamp01((u - 0.40) / 0.34) if 0.40 <= u <= 0.74 else -1.0
    dust_prog = _clamp01((u - 0.36) / 0.42) if u >= 0.36 else -1.0
    fx = dict(
        front_rings_u=ring_u,
        front_rings_anchor="weapon_tip",
        front_rings_color=smear_color,
        front_rings_accent=WARM_SLATE,
        speed_lines_intensity=(0.36 * math.sin(math.pi * (u - 0.34) / 0.28) if 0.34 <= u <= 0.62 else 0.0),
        speed_lines_mode="radial",
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )
    return _make_state(
        "trishula_thrust", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=480.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if phase == "strike" else 2.5, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=hd_eff, weapon_len=380.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["ulw"], near_fl=k["flw"], far_ul=k["ulo"], far_fl=k["flo"],
        near_dy=k["dyw"], far_dy=k["dyo"], near_side=w_side, far_side=o_side,
    )


def _gada_smash_front(t, facing=1, weapon="gada", smear_color="#ffd670", smear_edge=WARM_CREAM):
    """Front-view two-handed overhead Gada windup -> crushing forward ground slam with crater shockwave,
    clean convergent two-hand grip silhouette, wide grounded horse-stance lunge, and impact squash."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    # Convergent centerline two-hand grip: primary fist drives centerline arc & off-hand locks via 2-bone IK
    keys = [
        (0.00, dict(uw=26,  fw=-76, hd=10,  ulw=186, flw=182, lt=18, ls=-9,  rt=18, rs=-9,  jdy=0,   tilt=0,  lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern")),
        (0.28, dict(uw=132, fw=-112,hd=14,  ulw=174, flw=168, lt=16, ls=-8,  rt=16, rs=-8,  jdy=-12, tilt=-2, lean=-1, ht=-5, sq=0.075,  hair=18,  cloth=14,  expr="angry", mouth="grit"),  "antic_snap"),
        (0.48, dict(uw=26,  fw=-76, hd=148, ulw=168, flw=172, lt=27, ls=-13, rt=27, rs=-13, jdy=0,   tilt=3,  lean=1,  ht=4,  sq=0.06,   hair=-22, cloth=-16, expr="angry", mouth="ah"),    "snap"),
        (0.58, dict(uw=18,  fw=-78, hd=162, ulw=176, flw=182, lt=31, ls=-15, rt=31, rs=-15, jdy=0,   tilt=4,  lean=2,  ht=7,  sq=-0.105, hair=-24, cloth=-18, expr="angry", mouth="grit"),  "in"),
        (0.76, dict(uw=22,  fw=-72, hd=154, ulw=176, flw=178, lt=26, ls=-13, rt=26, rs=-13, jdy=0,   tilt=3,  lean=1,  ht=4,  sq=-0.042, hair=-13, cloth=-10, expr="stern", mouth="grit"),  "recoil"),
        (1.00, dict(uw=20,  fw=-68, hd=16,  ulw=186, flw=182, lt=18, ls=-9,  rt=18, rs=-9,  jdy=0,   tilt=0,  lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    _uw_g, _fw_g, _hd_g, _ = _whip_kinematics(keys, u, "uw", "fw", "hd", lag_fore=0.040, lag_wrist=0.064, whip_gain=0.86, enforce_gap=False)
    k["uw"], k["fw"], k["hd"] = _uw_g, _fw_g, _hd_g
    hd_eff = fd * k["hd"]
    _, _, w_prim_g = arm_joints_design_view(
        "near", fd, k["uw"], k["fw"], view="front", ul=k["ulw"], fl=k["flw"], side_override=w_side,
    )
    uo_ik, fo_ik, ulo_ik, flo_ik = _solve_two_hand_grip_arm(
        "far", fd, w_prim_g, hd_eff, view="front", grip_offset=42.0,
        ul=k["ulw"], fl=k["flw"], dy=4.0, side_override=o_side,
    )
    k["uo"], k["fo"], k["ulo"], k["flo"] = uo_ik, fo_ik, ulo_ik, flo_ik
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.064, gain=0.95)
    phase = ("anticipation" if u < 0.36 else
             "strike" if u < 0.56 else
             "impact" if u < 0.72 else
             "follow_through" if u < 0.84 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="fist", hold=None, dy=4.0, ul=k["ulo"], fl=k["flo"], back=False),
        front_arm(w_side, k["uw"], k["fw"], hand="fist", hold=weapon, hold_deg=hd_eff, hold_dx=0.0, ul=k["ulw"], fl=k["flw"], back=False),
    ]
    slam_u = _clamp01((u - 0.56) / 0.38) if 0.56 <= u <= 0.94 else -1.0
    ring_u = _clamp01((u - 0.54) / 0.30) if 0.54 <= u <= 0.84 else -1.0
    fx = dict(
        ground_slam_u=slam_u,
        impact_u=_clamp01((u - 0.56) / 0.26) if 0.56 <= u <= 0.82 else -1.0,
        front_rings_u=ring_u,
        front_rings_anchor="ground_center",
        front_rings_color=smear_color,
        front_rings_accent=WARM_TERRACOTTA,
        speed_lines_intensity=(0.30 * math.sin(math.pi * (u - 0.42) / 0.20) if 0.42 <= u <= 0.62 else 0.0),
        speed_lines_mode="radial",
    )
    return _make_state(
        "gada_smash", u, fd, phase, arms, legs,
        dx=0.0, hip_h=480.0, jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.5 if phase in ("strike", "impact") else 2.5, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=hd_eff, weapon_len=300.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["ulw"], near_fl=k["flw"], far_ul=k["ulo"], far_fl=k["flo"],
        near_side=w_side, far_side=o_side,
    )


def _shield_block_front(t, facing=1, shield="dhal", weapon="khadga", impact_t=0.48):
    """Front-view braced shield guard: shield thrust toward camera across torso + metallic spark & shock rings."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    # Place shield on the side facing the incoming threat (L when facing left into attacker on left; L when facing camera-right)
    s_side = "L"
    w_side = "R"
    it = _clamp(impact_t, 0.25, 0.65)
    keys = [
        (0.00,                 dict(us=30,  fs=-108,sdg=0,   uls=156, fls=132, uw=42, fw=92,  hd=22,  ulw=192, flw=186, lt=18, ls=-9,  rt=18, rs=-9,  dx=0,   tilt=0,  lean=0,  ht=0,  sq=0.00,   dyw=0,  dys=-8,  hair=0,  cloth=0,  expr="stern", mouth="stern")),
        (it - 0.14,            dict(us=24,  fs=-122,sdg=10,  uls=144, fls=120, uw=68, fw=128, hd=-18, ulw=186, flw=176, lt=26, ls=-13, rt=24, rs=-12, dx=8,   tilt=-7, lean=-4, ht=-2, sq=-0.045, dyw=8,  dys=-12, hair=-8, cloth=-7, expr="stern", mouth="grit"),  "antic_snap"),
        (it,                   dict(us=18,  fs=-130,sdg=-8,  uls=134, fls=110, uw=80, fw=140, hd=-30, ulw=182, flw=172, lt=30, ls=-15, rt=28, rs=-14, dx=-12, tilt=-12,lean=-6, ht=-5, sq=-0.105, dyw=12, dys=-14, hair=18, cloth=15, expr="angry", mouth="grit"),  "snap"),
        (it + 0.16,            dict(us=22,  fs=-122,sdg=-4,  uls=142, fls=116, uw=72, fw=130, hd=-22, ulw=184, flw=174, lt=28, ls=-14, rt=26, rs=-13, dx=-15, tilt=-8, lean=-4, ht=-3, sq=-0.06,  dyw=8,  dys=-10, hair=13, cloth=11, expr="angry", mouth="grit"),  "recoil"),
        (min(0.92, it + 0.34), dict(us=28,  fs=-112,sdg=2,   uls=152, fls=128, uw=48, fw=100, hd=14,  ulw=190, flw=184, lt=20, ls=-10, rt=20, rs=-10, dx=-6,  tilt=-2, lean=-1, ht=-1, sq=0.02,   dyw=2,  dys=-8,  hair=4,  cloth=3,  expr="stern", mouth="stern"), "inout"),
        (1.00,                 dict(us=30,  fs=-108,sdg=0,   uls=156, fls=132, uw=42, fw=92,  hd=22,  ulw=192, flw=186, lt=18, ls=-9,  rt=18, rs=-9,  dx=-4,  tilt=0,  lean=0,  ht=0,  sq=0.00,   dyw=0,  dys=-8,  hair=0,  cloth=0,  expr="stern", mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    _us_s, _fs_s, _sdg_s, _ = _whip_kinematics(keys, u, "us", "fs", "sdg", lag_fore=0.034, lag_wrist=0.052, whip_gain=0.78, enforce_gap=False)
    k["us"], k["fs"], k["sdg"] = _us_s, _fs_s, _sdg_s
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.058, gain=1.0)
    phase = ("anticipation" if u < it - 0.04 else
             "impact" if u < it + 0.16 else
             "follow_through" if u < it + 0.34 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
    use_dyn_shield = bool(shield)
    arms = [
        front_arm(w_side, k["uw"], k["fw"], hand="fist" if weapon else "open", hold=weapon,
                  hold_deg=fd * k["hd"], dy=k["dyw"], ul=k["ulw"], fl=k["flw"], back=True),
        front_arm(s_side, k["us"], k["fs"], hand="fist", hold=None if use_dyn_shield else shield,
                  hold_deg=fd * k["sdg"], dy=k["dys"], ul=k["uls"], fl=k["fls"], back=False),
    ]
    spark_u = _clamp01((u - it) / 0.28) if it <= u <= it + 0.28 else -1.0
    dust_prog = _clamp01((u - it) / 0.36) if u >= it else -1.0
    fx = dict(
        dynamic_shield=use_dyn_shield,
        shield_deg=fd * k["sdg"],
        shield_spark_u=spark_u,
        front_rings_u=spark_u,
        front_rings_anchor="hand_near",
        front_rings_color=WARM_GOLD,
        front_rings_accent=WARM_AMBER,
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )
    return _make_state(
        "shield_block", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=480.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=5.5 if phase == "impact" else 2.5, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.2,
        near_arm_angles=(k["us"], k["fs"]), far_arm_angles=(k["uw"], k["fw"]),
        weapon_hold_deg=fd * k["sdg"], weapon_len=85.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["uls"], near_fl=k["fls"], far_ul=k["ulw"], far_fl=k["flw"],
        near_dy=k["dys"], far_dy=k["dyw"], near_side=s_side, far_side=w_side,
    )


def _bow_draw_and_loose_front(t, facing=1, glow_color=WARM_GOLD):
    """Front-view heroic archer draw & loose aimed directly toward the camera with perspective bow."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    b_side = "L" if fd >= 0 else "R"
    d_side = "R" if fd >= 0 else "L"
    keys = [
        (0.00, dict(ub=42, fb=76,  ulb=180, flb=172, ud=38, fdg=78,   uld=190, fld=184, draw=0.00, lt=16, ls=-8,  rt=16, rs=-8,  tilt=0,  lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern")),
        (0.24, dict(ub=66, fb=72,  ulb=148, flb=128, ud=64, fdg=-126, uld=178, fld=160, draw=0.45, lt=22, ls=-11, rt=20, rs=-10, tilt=-4, lean=-2, ht=-2, sq=-0.032, hair=5,   cloth=4,   expr="stern", mouth="mm"),    "antic_snap"),
        (0.54, dict(ub=74, fb=68,  ulb=136, flb=116, ud=78, fdg=-144, uld=172, fld=152, draw=1.00, lt=26, ls=-13, rt=24, rs=-12, tilt=-8, lean=-4, ht=-4, sq=-0.058, hair=12,  cloth=9,   expr="angry", mouth="grit"),  "inout"),
        (0.64, dict(ub=86, fb=90,  ulb=150, flb=134, ud=100,fdg=120,  uld=186, fld=178, draw=0.00, lt=26, ls=-13, rt=24, rs=-12, tilt=-10,lean=-5, ht=-2, sq=0.064,  hair=-16, cloth=-13, expr="angry", mouth="ah"),    "snap"),
        (0.84, dict(ub=76, fb=84,  ulb=160, flb=146, ud=82, fdg=102,  uld=188, fld=180, draw=0.00, lt=22, ls=-11, rt=20, rs=-10, tilt=-4, lean=-2, ht=-1, sq=0.015,  hair=-7,  cloth=-5,  expr="stern", mouth="stern"), "recoil"),
        (1.00, dict(ub=42, fb=76,  ulb=180, flb=172, ud=38, fdg=78,   uld=190, fld=184, draw=0.00, lt=16, ls=-8,  rt=16, rs=-8,  tilt=0,  lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    _ud_b, _fd_b, _, _ = _whip_kinematics(keys, u, "ud", "fdg", None, lag_fore=0.036, whip_gain=0.76, enforce_gap=False)
    k["ud"], k["fdg"] = _ud_b, _fd_b
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.058, gain=0.95)
    released = (u >= 0.58)
    arrow_flight = _clamp01((u - 0.58) / 0.36) if released else 0.0
    phase = ("anticipation" if u < 0.58 else
             "strike" if u < 0.72 else
             "follow_through" if u < 0.88 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
    arms = [
        front_arm(d_side, k["ud"], k["fdg"], hand="open" if released else "fist", hold=None,
                  dy=-6, ul=k["uld"], fl=k["fld"], back=released),
        front_arm(b_side, k["ub"], k["fb"], hand="fist", hold=None,
                  dy=-8, ul=k["ulb"], fl=k["flb"], back=False),
    ]
    fx = dict(
        dynamic_bow=True,
        bow_draw_amt=k["draw"],
        bow_released=released,
        arrow_flight=arrow_flight,
        glow_color=glow_color,
        speed_lines_intensity=(0.34 * (1.0 - arrow_flight) if released and arrow_flight < 0.65 else 0.0),
        speed_lines_mode="radial",
    )
    return _make_state(
        "bow_draw_and_loose", u, fd, phase, arms, legs,
        dx=0.0, hip_h=498.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.5 if k["draw"] > 0.5 else 2.0, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.2,
        near_arm_angles=(k["ud"], k["fdg"]), far_arm_angles=(k["ub"], k["fb"]),
        weapon_hold_deg=0.0, weapon_len=140.0, weapon_which="far", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["uld"], near_fl=k["fld"], far_ul=k["ulb"], far_fl=k["flb"],
        near_dy=-6.0, far_dy=-8.0, near_side=d_side, far_side=b_side,
    )


def _chakra_throw_front(t, facing=1, glow_color="#ffd85a"):
    """Front-view Sudarshana Chakra whip-launch zooming toward the camera with golden perspective trail."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    keys = [
        (0.00, dict(uw=56,  fw=112, ulw=192, flw=186, uo=38, fo=82,  lt=16, ls=-8,  rt=16, rs=-8,  tilt=0,   lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern")),
        (0.32, dict(uw=112, fw=146, ulw=196, flw=188, uo=60, fo=-54, lt=23, ls=-11, rt=16, rs=-8,  tilt=-13, lean=-7, ht=-5, sq=-0.066, hair=18,  cloth=15,  expr="stern", mouth="mm"),    "antic_snap"),
        (0.50, dict(uw=64,  fw=18,  ulw=136, flw=114, uo=86, fo=118, lt=29, ls=-14, rt=26, rs=-13, tilt=11,  lean=6,  ht=3,  sq=0.074,  hair=-22, cloth=-19, expr="angry", mouth="ah"),    "snap"),
        (0.72, dict(uw=18,  fw=-68, ulw=156, flw=142, uo=70, fo=98,  lt=24, ls=-12, rt=22, rs=-11, tilt=8,   lean=4,  ht=1,  sq=-0.024, hair=-11, cloth=-9,  expr="stern", mouth="stern"), "recoil"),
        (1.00, dict(uw=56,  fw=112, ulw=192, flw=186, uo=38, fo=82,  lt=16, ls=-8,  rt=16, rs=-8,  tilt=0,   lean=0,  ht=0,  sq=0.00,   hair=0,   cloth=0,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    _uw_c, _fw_c, _, _ = _whip_kinematics(keys, u, "uw", "fw", None, lag_fore=0.042, whip_gain=0.88, enforce_gap=False)
    k["uw"], k["fw"] = _uw_c, _fw_c
    k["hair"], k["cloth"] = _secondary_billow_lag(keys, u, k["hair"], k["cloth"], lag_t=0.060, gain=1.0)
    launched = (u >= 0.48)
    flight_u = _clamp01((u - 0.48) / 0.48) if launched else 0.0
    phase = ("anticipation" if u < 0.34 else
             "strike" if u < 0.56 else
             "follow_through" if u < 0.78 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="open", hold=None, back=(u >= 0.42)),
        front_arm(w_side, k["uw"], k["fw"], hand="open", hold=None, ul=k["ulw"], fl=k["flw"], back=False),
    ]
    fx = dict(
        chakra_active=True,
        chakra_launched=launched,
        chakra_flight_u=flight_u,
        chakra_spin_deg=u * 1620.0,
        glow_color=glow_color,
        front_rings_u=(flight_u if launched and flight_u < 0.65 else -1.0),
        front_rings_anchor="hand_near",
        front_rings_color=glow_color,
        front_rings_accent=WARM_AMBER,
        speed_lines_intensity=(0.34 * (1.0 - flight_u) if launched and flight_u < 0.60 else 0.0),
        speed_lines_mode="radial",
    )
    return _make_state(
        "chakra_throw", u, fd, phase, arms, legs,
        dx=0.0, hip_h=496.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=4.5 if phase == "strike" else 2.0, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=0.0, weapon_len=120.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy,
        near_ul=k["ulw"], near_fl=k["flw"], near_side=w_side, far_side=o_side,
    )


def _dodge_stepback_front(t, facing=1, weapon=None, dodge_t=0.45):
    """Front-view agile evasive slip & wide-step hop with shoulder twist, trailing cloth, and skid dust."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    dt = _clamp(dodge_t, 0.25, 0.65)
    keys = [
        (0.00,                 dict(uw=42, fw=94,  hd=20,  uo=36, fo=86,  lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=0,   jdy=0,   tilt=0,   lean=0,   ht=0,  sq=0.00,  hair=0,  cloth=0,  expr="stern",     mouth="stern")),
        (dt - 0.12,            dict(uw=54, fw=114, hd=10,  uo=52, fo=108, lt=24, ls=-12, rt=24, rs=-12, ll=0.0,  rl=0.0,  dx=-12, jdy=0,   tilt=-8,  lean=-4,  ht=-3, sq=-0.07, hair=-6, cloth=-6, expr="surprised", mouth="mm"),    "in"),
        (dt + 0.04,            dict(uw=88, fw=142, hd=-22, uo=94, fo=148, lt=32, ls=-14, rt=18, rs=-6,  ll=0.14, rl=0.44, dx=-74, jdy=-36, tilt=-18, lean=-11, ht=-8, sq=0.075, hair=24, cloth=22, expr="surprised", mouth="oh"),    "out3"),
        (dt + 0.20,            dict(uw=62, fw=118, hd=4,   uo=68, fo=122, lt=30, ls=-15, rt=28, rs=-14, ll=0.0,  rl=0.0,  dx=-96, jdy=0,   tilt=-12, lean=-7,  ht=-4, sq=-0.08, hair=20, cloth=18, expr="stern",     mouth="grit"),  "in"),
        (min(0.92, dt + 0.38), dict(uw=44, fw=98,  hd=18,  uo=42, fo=94,  lt=20, ls=-10, rt=20, rs=-10, ll=0.0,  rl=0.0,  dx=-84, jdy=0,   tilt=-2,  lean=-1,  ht=-1, sq=0.02,  hair=6,  cloth=5,  expr="stern",     mouth="stern"), "inout"),
        (1.00,                 dict(uw=42, fw=94,  hd=20,  uo=36, fo=86,  lt=18, ls=-9,  rt=18, rs=-9,  ll=0.0,  rl=0.0,  dx=-78, jdy=0,   tilt=0,   lean=0,   ht=0,  sq=0.00,  hair=0,  cloth=0,  expr="stern",     mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < dt - 0.04 else
             "strike" if u < dt + 0.16 else
             "follow_through" if u < dt + 0.34 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"], left_lift=k["ll"], right_lift=k["rl"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="open", hold=None, back=False),
        front_arm(w_side, k["uw"], k["fw"], hand="fist" if weapon else "open", hold=weapon, hold_deg=fd * k["hd"], back=False),
    ]
    dust_prog = _clamp01((u - (dt + 0.14)) / 0.34) if u >= dt + 0.14 else -1.0
    fx = dict(dust_foot="front" if dust_prog >= 0.0 else None, dust_progress=dust_prog)
    return _make_state(
        "dodge_stepback", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=488.0, jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=-4.0 if phase == "strike" else 1.5,
        eye_pop=1.18 if phase == "strike" else None, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.35,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=fd * k["hd"], weapon_len=300.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy, near_side=w_side, far_side=o_side,
    )


def _knockback_hit_front(t, facing=1, weapon=None, hit_t=0.46):
    """Front-view expressive hit recoil: arms flung wide, torso whipped back, warm chest impact burst."""
    u = _clamp01(t)
    fd = 1 if facing >= 0 else -1
    w_side = "R" if fd >= 0 else "L"
    o_side = "L" if fd >= 0 else "R"
    ht0 = _clamp(hit_t, 0.25, 0.65)
    keys = [
        (0.00,                  dict(uw=40,  fw=92,  hd=20,  uo=38,  fo=88,  lt=16, ls=-8,  rt=16, rs=-8,  ll=0.0,  rl=0.0,  dx=0,   jdy=0,   tilt=0,   lean=0,   ht=0,   sq=0.00,   hair=0,  cloth=0,  expr="stern",  mouth="stern")),
        (ht0 - 0.04,            dict(uw=42,  fw=94,  hd=18,  uo=40,  fo=90,  lt=18, ls=-9,  rt=18, rs=-9,  ll=0.0,  rl=0.0,  dx=0,   jdy=0,   tilt=0,   lean=0,   ht=0,   sq=0.00,   hair=0,  cloth=0,  expr="stern",  mouth="stern"), "inout"),
        (ht0 + 0.04,            dict(uw=112, fw=152, hd=-38, uo=118, fo=158, lt=26, ls=-12, rt=22, rs=-8,  ll=0.0,  rl=0.32, dx=-26, jdy=-18, tilt=-16, lean=-10, ht=-14, sq=-0.105, hair=26, cloth=22, expr="scared", mouth="jawdrop"), "out3"),
        (ht0 + 0.20,            dict(uw=78,  fw=122, hd=-16, uo=84,  fo=128, lt=30, ls=-15, rt=28, rs=-14, ll=0.0,  rl=0.0,  dx=-48, jdy=0,   tilt=-12, lean=-8,  ht=-9,  sq=-0.07,  hair=20, cloth=18, expr="angry",  mouth="grit"),  "out"),
        (min(0.92, ht0 + 0.38), dict(uw=46,  fw=96,  hd=12,  uo=44,  fo=94,  lt=22, ls=-11, rt=22, rs=-11, ll=0.0,  rl=0.0,  dx=-44, jdy=0,   tilt=-2,  lean=-1,  ht=-2,  sq=0.02,   hair=6,  cloth=5,  expr="angry",  mouth="grit"),  "inout"),
        (1.00,                  dict(uw=40,  fw=92,  hd=20,  uo=38,  fo=88,  lt=18, ls=-9,  rt=18, rs=-9,  ll=0.0,  rl=0.0,  dx=-40, jdy=0,   tilt=0,   lean=0,   ht=0,   sq=0.00,   hair=0,  cloth=0,  expr="stern",  mouth="stern"), "out"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < ht0 else
             "impact" if u < ht0 + 0.18 else
             "follow_through" if u < ht0 + 0.36 else "recover")
    legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"], left_lift=k["ll"], right_lift=k["rl"])
    arms = [
        front_arm(o_side, k["uo"], k["fo"], hand="open", hold=None, back=False),
        front_arm(w_side, k["uw"], k["fw"], hand="fist" if weapon else "open", hold=weapon, hold_deg=fd * k["hd"], back=False),
    ]
    hit_u = _clamp01((u - ht0) / 0.24) if ht0 <= u <= ht0 + 0.24 else -1.0
    dust_prog = _clamp01((u - ht0) / 0.40) if u >= ht0 else -1.0
    fx = dict(
        hit_spark_u=hit_u,
        front_rings_u=hit_u,
        front_rings_anchor="chest",
        front_rings_color=WARM_GOLD,
        front_rings_accent=WARM_TERRACOTTA,
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )
    return _make_state(
        "knockback_hit", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=488.0, jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=-5.0 if phase == "impact" else 3.0,
        eye_pop=1.28 if phase == "impact" else None, gaze=(0.0, 0.0),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.4,
        near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
        weapon_hold_deg=fd * k["hd"], weapon_len=300.0, weapon_which="near", fx_spec=fx,
        view="front", front_legs_dy=g_dy, near_side=w_side, far_side=o_side,
    )


def martial_punch(t, facing=1, smear_color="#ffe8a8", smear_edge=WARM_CREAM, view="side"):
    """Explosive martial-arts straight punch (Vajra Mushti):
    - side / three_quarter: coiled chamber -> full-extension straight fist lunge + tapered smear + shockwave.
    - front: shoulder-twist chamber -> foreshortened forward-projecting fist toward camera + warm perspective rings!
    """
    u = _clamp01(t)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    if v == "front":
        w_side = "R" if fd >= 0 else "L"
        o_side = "L" if fd >= 0 else "R"
        keys = [
            (0.00, dict(uw=38, fw=-54, ulw=180, flw=166, uo=44, fo=-62, ulo=182, flo=170, lt=18, ls=-9,  rt=18, rs=-9,  dx=0,   tilt=-2, lean=-1, ht=0,  sq=0.00,  dyw=0,   dyo=0,   hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.28, dict(uw=68, fw=-84, ulw=186, flw=168, uo=32, fo=-36, ulo=150, flo=132, lt=24, ls=-12, rt=16, rs=-8,  dx=-14, tilt=-12,lean=-6, ht=-4, sq=-0.07, dyw=10,  dyo=-10, hair=14,  cloth=12,  expr="stern", mouth="mm"),    "in"),
            (0.46, dict(uw=10, fw=-36, ulw=114, flw=86,  uo=68, fo=-96, ulo=176, flo=158, lt=30, ls=-15, rt=28, rs=-14, dx=12,  tilt=12, lean=6,  ht=3,  sq=0.08,  dyw=-12, dyo=10,  hair=-22, cloth=-19, expr="angry", mouth="ah"),    "in3"),
            (0.58, dict(uw=8,  fw=-42, ulw=106, flw=80,  uo=74, fo=-104,ulo=180, flo=162, lt=30, ls=-15, rt=28, rs=-14, dx=14,  tilt=14, lean=7,  ht=4,  sq=-0.06, dyw=-14, dyo=12,  hair=-20, cloth=-17, expr="angry", mouth="grit"),  "out"),
            (0.78, dict(uw=26, fw=-48, ulw=154, flw=138, uo=56, fo=-78, ulo=182, flo=168, lt=24, ls=-12, rt=22, rs=-11, dx=8,   tilt=6,  lean=3,  ht=1,  sq=-0.02, dyw=-4,  dyo=4,   hair=-10, cloth=-8,  expr="stern", mouth="grit"),  "out"),
            (1.00, dict(uw=38, fw=-54, ulw=180, flw=166, uo=44, fo=-62, ulo=182, flo=170, lt=18, ls=-9,  rt=18, rs=-9,  dx=2,   tilt=-2, lean=-1, ht=0,  sq=0.00,  dyw=2,   dyo=0,   hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        phase = ("anticipation" if u < 0.30 else
                 "strike" if u < 0.58 else
                 "follow_through" if u < 0.78 else "recover")
        legs, g_dy = build_front_legs(k["lt"], k["ls"], k["rt"], k["rs"])
        arms = [
            front_arm(o_side, k["uo"], k["fo"], hand="fist", hold=None, dy=k["dyo"],
                      ul=k["ulo"], fl=k["flo"], back=(u >= 0.38)),
            front_arm(w_side, k["uw"], k["fw"], hand="fist", hold=None, dy=k["dyw"],
                      ul=k["ulw"], fl=k["flw"], back=(u < 0.32)),
        ]
        fist_u = _clamp01((u - 0.38) / 0.34) if 0.38 <= u <= 0.72 else -1.0
        dust_prog = _clamp01((u - 0.36) / 0.40) if u >= 0.36 else -1.0
        fx = dict(
            foreshortened_fist_u=fist_u,
            foreshortened_side=fd,
            glow_color=smear_color,
            speed_lines_intensity=(0.72 * math.sin(math.pi * (u - 0.34) / 0.28) if 0.34 <= u <= 0.62 else 0.0),
            speed_lines_mode="radial",
            dust_foot="back" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
        )
        return _make_state(
            "martial_punch", u, fd, phase, arms, legs,
            dx=k["dx"], hip_h=488.0, tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.0 if phase == "strike" else 2.5, gaze=(0.0, 0.0),
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
            near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
            weapon_hold_deg=0.0, weapon_len=60.0, weapon_which="near", fx_spec=fx,
            view="front", front_legs_dy=g_dy,
            near_ul=k["ulw"], near_fl=k["flw"], far_ul=k["ulo"], far_fl=k["flo"],
            near_dy=k["dyw"], far_dy=k["dyo"], near_side=w_side, far_side=o_side,
        )

    # Side & Three-Quarter punch choreography
    keys = [
        (0.00, dict(u_n=28,  f_n=108, u_f=52,  f_f=122, f_dx=92,  b_dx=-96,  hip=506, dx=0,   tilt=4,   lean=2,  ht=-2, sq=0.00,  fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.28, dict(u_n=-42, f_n=68,  u_f=78,  f_f=128, f_dx=58,  b_dx=-146, hip=462, dx=-44, tilt=-12, lean=-6, ht=-4, sq=-0.08, fl=0.10, bl=0.0, hair=16,  cloth=14,  expr="stern", mouth="mm"),    "in"),
        (0.46, dict(u_n=94,  f_n=104, u_f=-26, f_f=56,  f_dx=214, b_dx=-168, hip=442, dx=114, tilt=16,  lean=8,  ht=2,  sq=0.08,  fl=0.0,  bl=0.0, hair=-24, cloth=-21, expr="angry", mouth="ah"),    "in3"),
        (0.58, dict(u_n=98,  f_n=108, u_f=-34, f_f=48,  f_dx=222, b_dx=-174, hip=438, dx=126, tilt=18,  lean=9,  ht=3,  sq=-0.06, fl=0.0,  bl=0.0, hair=-22, cloth=-19, expr="angry", mouth="grit"),  "out"),
        (0.78, dict(u_n=76,  f_n=96,  u_f=-10, f_f=72,  f_dx=180, b_dx=-148, hip=468, dx=98,  tilt=10,  lean=5,  ht=0,  sq=-0.02, fl=0.0,  bl=0.0, hair=-10, cloth=-9,  expr="stern", mouth="grit"),  "out"),
        (1.00, dict(u_n=28,  f_n=108, u_f=52,  f_f=122, f_dx=92,  b_dx=-96,  hip=506, dx=18,  tilt=4,   lean=2,  ht=-2, sq=0.00,  fl=0.0,  bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < 0.30 else
             "strike" if u < 0.58 else
             "follow_through" if u < 0.78 else "recover")
    arms = [
        side_arm("far", fd, k["u_f"], k["f_f"], hand="fist", hold=None),
        side_arm("near", fd, k["u_n"], k["f_n"], hand="fist", hold=None),
    ]
    legs = build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"], front_lift=k["fl"], back_lift=k["bl"],
                           back_foot=16 if 0.36 <= u <= 0.76 else 0)
    smear_pts = []
    smear_alpha = 0.0
    if 0.32 <= u <= 0.58:
        smear_alpha = 0.80 * math.sin(math.pi * _clamp01((u - 0.32) / 0.26))
        for j in range(6):
            tj = max(0.28, u - (5 - j) * 0.028)
            kj = _kf_dict(keys, tj)
            _, _, wj = arm_joints_design_view("near", fd, kj["u_n"], kj["f_n"], view=v)
            smear_pts.append((wj, kj["tilt"], kj["dx"], 0.0 if v == "three_quarter" else (540.0 - kj["hip"])))
    ring_u = _clamp01((u - 0.42) / 0.28) if 0.42 <= u <= 0.70 else -1.0
    dust_prog = _clamp01((u - 0.34) / 0.42) if u >= 0.34 else -1.0
    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=20.0,
        front_rings_u=ring_u,
        front_rings_anchor="hand_near",
        front_rings_color=smear_color,
        front_rings_accent=WARM_AMBER,
        speed_lines_intensity=(0.68 * math.sin(math.pi * (u - 0.32) / 0.26) if 0.32 <= u <= 0.58 else 0.0),
        speed_lines_mode="horizontal",
        dust_foot="back" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )
    return _make_state(
        "martial_punch", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if phase == "strike" else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.25,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=90.0, weapon_len=45.0, weapon_which="near", fx_spec=fx, view=v,
    )


def martial_kick(t, facing=1, smear_color="#ffe8a8", smear_edge=WARM_CREAM, view="side"):
    """Dynamic martial-arts snap/front kick across all 3 views:
    - front: lifted chamber -> foreshortened forward-projecting foot/knee strike toward camera + warm shock rings!
    - side / three_quarter: high-knee chamber -> snapping extended kick + golden arc smear + balance guard arms.
    """
    u = _clamp01(t)
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    if v == "front":
        k_side = "R" if fd >= 0 else "L"
        p_side = "L" if fd >= 0 else "R"
        keys = [
            (0.00, dict(uw=42, fw=-56, uo=42, fo=-56, pt=16, ps=-8,  kt=16, ks=-8,  kl=0.00, dx=0,   jdy=0,   tilt=0,   lean=0,  ht=0,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
            (0.28, dict(uw=58, fw=-84, uo=46, fo=-72, pt=12, ps=-4,  kt=24, ks=-28, kl=0.58, dx=-10, jdy=-10, tilt=-8,  lean=-5, ht=-3, sq=-0.05, hair=12,  cloth=10,  expr="stern", mouth="mm"),    "in"),
            (0.48, dict(uw=88, fw=114, uo=42, fo=-96, pt=14, ps=-6,  kt=10, ks=-8,  kl=0.88, dx=10,  jdy=-18, tilt=-14, lean=-8, ht=3,  sq=0.075, hair=-22, cloth=-20, expr="angry", mouth="ah"),    "in3"),
            (0.60, dict(uw=92, fw=120, uo=44, fo=-98, pt=14, ps=-6,  kt=12, ks=-10, kl=0.84, dx=12,  jdy=-14, tilt=-12, lean=-7, ht=2,  sq=-0.04, hair=-18, cloth=-16, expr="angry", mouth="grit"),  "out"),
            (0.80, dict(uw=56, fw=-68, uo=46, fo=-72, pt=18, ps=-9,  kt=20, ks=-12, kl=0.22, dx=6,   jdy=0,   tilt=-4,  lean=-2, ht=0,  sq=-0.03, hair=-8,  cloth=-7,  expr="stern", mouth="grit"),  "out"),
            (1.00, dict(uw=42, fw=-56, uo=42, fo=-56, pt=16, ps=-8,  kt=16, ks=-8,  kl=0.00, dx=0,   jdy=0,   tilt=0,   lean=0,  ht=0,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
        ]
        k = _kf_dict(keys, u)
        phase = ("anticipation" if u < 0.30 else
                 "strike" if u < 0.60 else
                 "follow_through" if u < 0.80 else "recover")
        if k_side == "R":
            legs, g_dy = build_front_legs(k["pt"], k["ps"], k["kt"], k["ks"], left_lift=0.0, right_lift=k["kl"])
        else:
            legs, g_dy = build_front_legs(k["kt"], k["ks"], k["pt"], k["ps"], left_lift=k["kl"], right_lift=0.0)
        arms = [
            front_arm(p_side, k["uo"], k["fo"], hand="fist", hold=None, dy=-6, back=False),
            front_arm(k_side, k["uw"], k["fw"], hand="fist", hold=None, dy=6, back=(u >= 0.42)),
        ]
        kick_u = _clamp01((u - 0.38) / 0.34) if 0.38 <= u <= 0.72 else -1.0
        dust_prog = _clamp01((u - 0.74) / 0.26) if u >= 0.74 else -1.0
        fx = dict(
            foreshortened_kick_u=kick_u,
            foreshortened_side=fd,
            glow_color=smear_color,
            speed_lines_intensity=(0.66 * math.sin(math.pi * (u - 0.36) / 0.28) if 0.36 <= u <= 0.64 else 0.0),
            speed_lines_mode="radial",
            dust_foot="front" if dust_prog >= 0.0 else None,
            dust_progress=dust_prog,
        )
        return _make_state(
            "martial_kick", u, fd, phase, arms, legs,
            dx=k["dx"], hip_h=496.0, jump_dy=k["jdy"],
            tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
            squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
            brow_dy=6.0 if phase == "strike" else 2.5, gaze=(0.0, 0.0),
            hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
            near_arm_angles=(k["uw"], k["fw"]), far_arm_angles=(k["uo"], k["fo"]),
            weapon_hold_deg=0.0, weapon_len=60.0, weapon_which="near", fx_spec=fx,
            view="front", front_legs_dy=g_dy, near_side=k_side, far_side=p_side,
        )

    # Side & Three-Quarter kick choreography
    keys = [
        (0.00, dict(u_n=36,  f_n=112, u_f=48, f_f=118, f_dx=86,  b_dx=-90,  hip=512, dx=0,   jdy=0,   tilt=2,   lean=1,   ht=-2, sq=0.00,  fl=0.00, bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.28, dict(u_n=54,  f_n=124, u_f=62, f_f=126, f_dx=145, b_dx=-64,  hip=486, dx=10,  jdy=-12, tilt=-8,  lean=-5,  ht=-4, sq=-0.05, fl=0.68, bl=0.0, hair=14,  cloth=12,  expr="stern", mouth="mm"),    "in"),
        (0.48, dict(u_n=-24, f_n=52,  u_f=72, f_f=128, f_dx=340, b_dx=-56,  hip=478, dx=48,  jdy=-22, tilt=-20, lean=-12, ht=6,  sq=0.075, fl=0.92, bl=0.0, hair=-24, cloth=-22, expr="angry", mouth="ah"),    "in3"),
        (0.60, dict(u_n=-32, f_n=44,  u_f=76, f_f=130, f_dx=350, b_dx=-58,  hip=478, dx=56,  jdy=-16, tilt=-18, lean=-10, ht=5,  sq=-0.04, fl=0.86, bl=0.0, hair=-20, cloth=-18, expr="angry", mouth="grit"),  "out"),
        (0.80, dict(u_n=28,  f_n=98,  u_f=52, f_f=116, f_dx=130, b_dx=-88,  hip=492, dx=32,  jdy=0,   tilt=-2,  lean=-1,  ht=0,  sq=-0.04, fl=0.12, bl=0.0, hair=-8,  cloth=-7,  expr="stern", mouth="grit"),  "out"),
        (1.00, dict(u_n=36,  f_n=112, u_f=48, f_f=118, f_dx=86,  b_dx=-90,  hip=512, dx=16,  jdy=0,   tilt=2,   lean=1,   ht=-2, sq=0.00,  fl=0.00, bl=0.0, hair=2,   cloth=2,   expr="stern", mouth="stern"), "inout"),
    ]
    k = _kf_dict(keys, u)
    phase = ("anticipation" if u < 0.30 else
             "strike" if u < 0.60 else
             "follow_through" if u < 0.80 else "recover")
    arms = [
        side_arm("far", fd, k["u_f"], k["f_f"], hand="fist", hold=None),
        side_arm("near", fd, k["u_n"], k["f_n"], hand="fist", hold=None),
    ]
    legs = build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"], front_lift=k["fl"], back_lift=k["bl"],
                           front_foot=-22 if k["fl"] > 0.3 else 0)
    ring_u = _clamp01((u - 0.42) / 0.30) if 0.42 <= u <= 0.72 else -1.0
    dust_prog = _clamp01((u - 0.76) / 0.24) if u >= 0.76 else -1.0
    fx = dict(
        front_rings_u=ring_u,
        front_rings_anchor="kick_point",
        front_rings_color=smear_color,
        front_rings_accent=WARM_TERRACOTTA,
        speed_lines_intensity=(0.64 * math.sin(math.pi * (u - 0.36) / 0.26) if 0.36 <= u <= 0.62 else 0.0),
        speed_lines_mode="horizontal",
        dust_foot="front" if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
    )
    return _make_state(
        "martial_kick", u, fd, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k["jdy"],
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=6.0 if phase == "strike" else 2.5,
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.3,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=90.0, weapon_len=60.0, weapon_which="near", fx_spec=fx, view=v,
    )


MOVES = {
    "sword_slash": sword_slash,
    "trishula_thrust": trishula_thrust,
    "gada_smash": gada_smash,
    "shield_block": shield_block,
    "bow_draw_and_loose": bow_draw_and_loose,
    "chakra_throw": chakra_throw,
    "dodge_stepback": dodge_stepback,
    "knockback_hit": knockback_hit,
    "martial_punch": martial_punch,
    "martial_kick": martial_kick,
}
COMBAT_MOVES = MOVES


# --------------------------------------------------------------------------- FIGHTER PRESETS & RENDERING
DEFAULT_HERO_SPEC = dict(
    gender="male",
    skin="tan",
    hair="long",
    hair_color="black",
    lower="dhoti",
    lower_color="#e8942e",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.65,
    trim=GOLD,
    face="oval",
)

DEFAULT_RIVAL_SPEC = dict(
    gender="male",
    skin="brown",
    hair="long",
    hair_color="black",
    beard="short",
    lower="dhoti",
    lower_color="#9c2d2d",
    upper="bare",
    headwear=None,
    jewelry=("earrings", "armlets", "bangles"),
    muscle=0.80,
    trim="#d8a84a",
    face="square",
)

DEFAULT_ARCHER_SPEC = dict(
    gender="male",
    skin="blue",
    hair="topknot",
    hair_color="black",
    lower="dhoti",
    lower_color="#f0c846",
    upper="bare",
    headwear="kirita",
    jewelry=("earrings", "armlets", "bangles", "anklets"),
    muscle=0.55,
    trim=GOLD,
    face="oval",
)


def combat_backdrop(w=1280, h=720, gy=None, palette="dusk"):
    """Rich storybook Indian epic battlefield backdrop with 80px camera-shake overscan on all 4 edges."""
    gy = float(gy if gy is not None else h * 0.88)
    gid_sky = _uid("csky")
    gid_sun = _uid("csun")
    gid_gnd = _uid("cgnd")
    if palette == "dawn":
        c0, c1, c2 = "#392e5c", "#c86c58", "#f4c88c"
        hill1, hill2 = "#543b5c", "#744e5c"
        g0, g1 = "#c8955c", "#7d522e"
    elif palette == "night":
        c0, c1, c2 = "#10162c", "#24325c", "#4b5b88"
        hill1, hill2 = "#18213e", "#253154"
        g0, g1 = "#4a435a", "#262133"
    else:
        c0, c1, c2 = "#2d2248", "#a84c44", "#f0b468"
        hill1, hill2 = "#4a2c44", "#6b3e46"
        g0, g1 = "#c99254", "#7a4c28"

    hy = gy - h * 0.06
    ov = 80.0
    return (
        f'<defs>'
        f'<linearGradient id="{gid_sky}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{c0}"/>'
        f'<stop offset="52%" stop-color="{c1}"/>'
        f'<stop offset="100%" stop-color="{c2}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_sun}" cx="50%" cy="62%" r="48%">'
        f'<stop offset="0%" stop-color="#fff4cc" stop-opacity="0.72"/>'
        f'<stop offset="42%" stop-color="#ffb85c" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#ffb85c" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid_gnd}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{g0}"/>'
        f'<stop offset="100%" stop-color="{g1}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_sky})"/>'
        f'<rect x="{-ov}" y="{-ov}" width="{w + 2 * ov}" height="{h + 2 * ov}" fill="url(#{gid_sun})"/>'
        f'<path d="M{-ov} {hy:.1f} Q{w*0.18:.1f} {hy - h*0.18:.1f} {w*0.36:.1f} {hy - h*0.05:.1f} '
        f'Q{w*0.54:.1f} {hy - h*0.21:.1f} {w*0.74:.1f} {hy - h*0.06:.1f} '
        f'Q{w*0.88:.1f} {hy - h*0.16:.1f} {w + ov} {hy - h*0.04:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" fill="{hill1}" opacity="0.75"/>'
        f'<path d="M{-ov} {hy + h*0.02:.1f} Q{w*0.24:.1f} {hy - h*0.09:.1f} {w*0.50:.1f} {hy + h*0.01:.1f} '
        f'Q{w*0.76:.1f} {hy - h*0.10:.1f} {w + ov} {hy:.1f} L{w + ov} {gy:.1f} L{-ov} {gy:.1f} Z" fill="{hill2}" opacity="0.82"/>'
        f'<rect x="{-ov}" y="{hy + h*0.02:.1f}" width="{w + 2 * ov}" height="{h - hy + ov:.1f}" fill="url(#{gid_gnd})"/>'
        f'<line x1="{-ov}" y1="{hy + h*0.02:.1f}" x2="{w + ov}" y2="{hy + h*0.02:.1f}" stroke="#4a2c1c" stroke-width="3" opacity="0.55"/>'
        f'<ellipse cx="{w*0.5:.1f}" cy="{gy + 8:.1f}" rx="{w*0.44:.1f}" ry="{h*0.032:.1f}" fill="#3d2214" opacity="0.22"/>'
    )



# --------------------------------------------------------------------------- CANON MULTI-ARM & ARMORED ASURA DUEL ENGINE
_MOVE_TO_FRONT_POSE = {
    "sword_slash": "forward_lunge_strike",
    "sword_clash_parry_atk": "forward_lunge_strike",
    "dodge_counter_atk": "forward_lunge_strike",
    "trishula_thrust": "forward_lunge_strike",
    "martial_punch": "forward_lunge_strike",
    "martial_kick": "forward_lunge_strike",
    "gada_smash": "overhead_cleave_ready",
    "mace_shockwave_atk": "overhead_cleave_ready",
    "shield_block": "cross_arm_block",
    "sword_clash_parry_def": "cross_arm_block",
    "dodge_stepback": "low_sweep_crouch",
    "mace_shockwave_def": "low_sweep_crouch",
    "dodge_counter_def": "low_sweep_crouch",
    "bow_draw_and_loose": "archer_front_aim",
    "chakra_throw": "divine_wrath_roar",
    "knockback_hit": "divine_wrath_roar",
}

_SHIELD_HOLD_KEYS = ("dhal", "maha_dhal", "shield", "kavacha")
_CANON_SAFE_SPEC_KEYS = frozenset({
    "helm", "wf", "stance", "aura", "expression", "em", "mouth",
    "brow_dy", "gaze", "lid", "eye_pop", "mouth_open", "scale_factor",
})


def _move_to_front_pose(move_name):
    """Map a combat_motion move name to the closest front_pose_engine combat stance."""
    if not move_name:
        return "heroic_guard"
    key = str(move_name).strip().lower().replace("-", "_").replace(" ", "_")
    return _MOVE_TO_FRONT_POSE.get(key, "heroic_guard")


def resolve_canon_actor(canon_actor):
    """Resolve a canon character name (or callable builder) to `(canonical_name, builder_fn)`.

    Supports all canon deities & armored asuras across `myth_devi`, `myth_indra`, `myth_gods`,
    `myth_asura`, `myth_shakti`, `myth_deva`, and `myth_kubera`.
    """
    if callable(canon_actor):
        return getattr(canon_actor, "__name__", "custom_canon"), canon_actor

    key = str(canon_actor or "").strip().lower().replace("-", "_").replace(" ", "_")
    if not key:
        raise ValueError("canon_actor must be a non-empty canon character name or callable builder.")

    aliases = {
        "chamunda": "kali",
        "mahadeva": "shiva",
        "narayana": "vishnu",
        "mahishasura": "mahisha",
        "asura": "asura_warrior",
    }
    key = aliases.get(key, key)

    try:
        import myth_devi
        devi_map = {
            "chandika": myth_devi.chandika,
            "durga": myth_devi.durga,
            "kali": myth_devi.kali,
            "parvati": myth_devi.parvati,
            "lakshmi": myth_devi.lakshmi,
            "saraswati": myth_devi.saraswati,
            "raktabija": myth_devi.raktabija,
        }
        if key in devi_map:
            return key, devi_map[key]
    except Exception:
        pass

    if key == "indra":
        import myth_indra
        return "indra", myth_indra.indra

    try:
        import myth_gods
        god_map = {
            "brahma": myth_gods.brahma,
            "vishnu": myth_gods.vishnu,
            "shiva": myth_gods.shiva,
            "krishna": myth_gods.krishna,
            "rama": myth_gods.rama,
            "hanuman": myth_gods.hanuman,
            "ganesha": myth_gods.ganesha,
            "narada": myth_gods.narada,
        }
        if key in god_map:
            return key, god_map[key]
    except Exception:
        pass

    try:
        import myth_asura
        asura_map = {
            "mahisha": myth_asura.mahisha,
            "shumbha": myth_asura.shumbha,
            "nishumbha": myth_asura.nishumbha,
            "asura_warrior": myth_asura.asura_warrior,
        }
        if key in asura_map:
            return key, asura_map[key]
        if key in getattr(myth_asura, "SPECS", {}):
            def _asura_wrapper(uid=None, em="angry", view="front", facing=1,
                               front_pose=None, front_pose_phase=0.5, _k=key, **o):
                return myth_asura.asura(
                    _k, uid=uid, em=em, view=_normalize_view(view), facing=facing,
                    front_pose=front_pose, front_pose_phase=front_pose_phase, **o,
                )
            _asura_wrapper.__name__ = key
            return key, _asura_wrapper
    except Exception:
        pass

    try:
        import myth_shakti
        if key in getattr(myth_shakti, "SPECS", {}):
            def _shakti_wrapper(uid=None, em="calm", arms=None, view="front", facing=1,
                                front_pose=None, front_pose_phase=0.5,
                                combat_combo=None, combat_phase=0.5, arm_swings=None, _k=key, **o):
                return myth_shakti.shakti(
                    _k, uid=uid or _k[:3], em=em, arms=arms, view=_normalize_view(view), facing=facing,
                    front_pose=front_pose, front_pose_phase=front_pose_phase,
                    combat_combo=combat_combo, combat_phase=combat_phase,
                    arm_swings=arm_swings, **o,
                )
            _shakti_wrapper.__name__ = key
            return key, _shakti_wrapper
    except Exception:
        pass

    try:
        import myth_deva
        if key in getattr(myth_deva, "SPECS", {}):
            def _deva_wrapper(uid=None, em="calm", view="front", facing=1, _k=key, **o):
                return myth_deva.deva(_k, uid=uid or _k[:3], em=em, view=_normalize_view(view), facing=facing, **o)
            _deva_wrapper.__name__ = key
            return key, _deva_wrapper
    except Exception:
        pass

    try:
        import myth_kubera
        if key == "kubera" and hasattr(myth_kubera, "kubera"):
            return "kubera", myth_kubera.kubera
    except Exception:
        pass

    try:
        import kit_registry as _kr
        _fn = _kr.get_character(key)
        if callable(_fn):
            return key, _fn
    except Exception:
        pass
    raise ValueError(
        f"Unknown canon_actor {canon_actor!r}. Supported actors include: "
        "chandika, durga, kali, indra, shiva, vishnu, brahma, krishna, rama, hanuman, ganesha, "
        "raktabija, mahisha, shumbha, nishumbha, dhumralochana, chanda, munda, asura_warrior."
    )


def _filter_canon_kwargs(builder, kwargs):
    """Filter kwargs safely against a canon builder's signature."""
    sig = inspect.signature(builder)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return dict(kwargs)
    return {k: v for k, v in kwargs.items() if k in sig.parameters}


def _retarget_two_arm_canon_weapons(state_arms, base_arms, move_name="", facing=1):
    """Transfer a 2-arm canon warrior/asura's authentic weapons (e.g. Raktabija's mudgara,
    Mahisha's maha_khadga + maha_dhal) onto combat_motion's dynamic swinging side/3/4 arms."""
    if not state_arms:
        return list(base_arms or [])

    canon_weapons = [a for a in (base_arms or []) if getattr(a, "hold", None)]
    shield_arm = next(
        (a for a in canon_weapons if any(t in str(a.hold).lower() for t in _SHIELD_HOLD_KEYS)),
        None,
    )
    primary_arm = next((a for a in canon_weapons if a is not shield_arm), None)
    if primary_arm is None and shield_arm is not None:
        primary_arm = shield_arm
        shield_arm = None

    mv = str(move_name or "").lower()
    is_block = ("shield" in mv) or ("block" in mv)

    out = []
    for a in state_arms:
        side = "L" if a.sd < 0 else "R"
        is_back = bool(getattr(a, "back", False))
        new_hold = a.hold
        new_hand = a.hand
        new_hdx = float(a.hold_dx)
        new_hdy = float(a.hold_dy)
        new_hang = float(a.hold_angle)

        new_upper = float(a.upper)
        new_fore = float(a.fore)
        fd = 1 if facing >= 0 else -1

        if not is_back:
            # Foreground (near) combat arm
            if is_block and shield_arm is not None:
                new_hold = shield_arm.hold
                new_hand = "fist"
                new_hdx = float(shield_arm.hold_dx)
                new_hdy = float(shield_arm.hold_dy)
            elif primary_arm is not None:
                new_hold = primary_arm.hold
                new_hand = "fist"
                new_hdx = float(primary_arm.hold_dx)
                new_hdy = float(primary_arm.hold_dy)
                if is_block and shield_arm is None:
                    # Shieldless heavy warrior (e.g. Raktabija): swing iron mace/weapon FORWARD into active clash!
                    # (side_arm('near') uses mult=-1.0 for both facings because side flips L/R)
                    new_upper = round(-1.0 * 78.0, 2)
                    new_fore = round(-1.0 * 116.0, 2)
                    new_hang = round(fd * 44.0, 1)
                elif any(t in str(new_hold).lower() for t in ("mudgara", "gada")):
                    new_hang = round(new_hang * 0.88, 1)
        else:
            # Far / offhand arm
            if is_block and shield_arm is not None and primary_arm is not None:
                # Shield + sword warrior (e.g. Mahisha): elevate counter-strike blade visibly above/behind shoulder!
                new_hold = primary_arm.hold
                new_hand = "fist"
                new_hdx = float(primary_arm.hold_dx)
                new_hdy = float(primary_arm.hold_dy)
                mult = 1.0 if fd > 0 else -1.0
                new_upper = round(mult * (-58.0), 2)
                new_fore = round(mult * (-128.0), 2)
                new_hang = round(-fd * 28.0, 1)
            elif is_block and shield_arm is None:
                # Shieldless warrior's free offhand stays in braced guard
                new_hold = None
                new_hand = "fist"
            elif shield_arm is not None:
                new_hold = shield_arm.hold
                new_hand = "fist"
                new_hdx = float(shield_arm.hold_dx)
                new_hdy = float(shield_arm.hold_dy)
            else:
                new_hold = None
                new_hand = "fist" if a.hand in ("fist", "grip") else a.hand

        out.append(Arm(
            side=side,
            upper=new_upper,
            fore=new_fore,
            ul=float(a.ul),
            fl=float(a.fl),
            hand=new_hand,
            hold=new_hold,
            hold_angle=new_hang,
            dy=float(a.dy),
            hold_dx=new_hdx,
            hold_dy=new_hdy,
            back=is_back,
        ))
    return out


def _canon_lead_weapon_anchor(fig, view="side", facing=1):
    """Compute exact design-space `(wrist_pt, tip_pt)` of the canon figure's most forward-reaching
    weapon arm toward `facing` so clash sparks lock accurately onto actual canon weapons."""
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    arms = list(getattr(fig, "arms", []) or [])
    sw = float(getattr(fig, "sw", 140.0))
    if not arms:
        return (DESIGN_HEAD_X + fd * 180.0, 1020.0), (DESIGN_HEAD_X + fd * 340.0, 960.0)

    try:
        import multi_arm_combat as mac
    except Exception:
        mac = None

    best_score = -1e9
    best_pair = None
    for a in arms:
        hold = getattr(a, "hold", None)
        if not hold:
            continue
        if mac is not None:
            cat = mac.classify_weapon(hold)
            S, E, W = mac._arm_joints_for_view(a, sw=sw, view=v, facing=fd)
            tx, ty, _ = mac._weapon_tip_point(a, E, W, cat, view=v)
            tip = (tx, ty)
        else:
            _, _, W = a.joints(sw)
            rad = math.radians(float(a.hold_angle))
            tip = (W[0] + 220.0 * math.sin(rad), W[1] - 220.0 * math.cos(rad))

        # Favor foreground arms extending toward `facing`, and offensive weapons over pure emblems
        fwd_reach = (tip[0] - DESIGN_HEAD_X) * fd
        bonus = 0.0
        hl = str(hold).lower()
        if any(t in hl for t in ("trishula", "khadga", "sword", "mudgara", "gada", "vajra", "parashu", "bhala", "pattisha")):
            bonus += 140.0
        elif any(t in hl for t in ("dhal", "shield")):
            bonus += 70.0
        if not getattr(a, "back", False):
            bonus += 60.0
        score = fwd_reach + bonus
        if score > best_score:
            best_score = score
            best_pair = (W, tip)

    if best_pair is None:
        # Unarmed / weapon-hidden canon figure: pick the most forward-reaching foreground arm
        best_unarmed = None
        best_u_score = -1e9
        for a in arms:
            if mac is not None:
                _, _, W = mac._arm_joints_for_view(a, sw=sw, view=v, facing=fd)
            else:
                _, _, W = a.joints(sw)
            u_score = (W[0] - DESIGN_HEAD_X) * fd + (60.0 if not getattr(a, "back", False) else 0.0)
            if u_score > best_u_score:
                best_u_score = u_score
                best_unarmed = (W, (W[0] + fd * 72.0, W[1] - 24.0))
        if best_unarmed is not None:
            return best_unarmed
        a0 = arms[0]
        _, _, W = a0.joints(sw)
        return W, (W[0] + fd * 120.0, W[1] - 60.0)
    return best_pair


def _clone_arm_unarmed(a, default_hand="fist"):
    """Clone a crayon_human.Arm with held weapon stripped while preserving hand posture."""
    side = "L" if getattr(a, "sd", -1) < 0 else "R"
    cur_hand = getattr(a, "hand", None) or default_hand
    if getattr(a, "hold", None) is not None and cur_hand not in ("fist", "open", "flat"):
        cur_hand = default_hand
    return Arm(
        side=side,
        upper=getattr(a, "upper", 10),
        fore=getattr(a, "fore", 6),
        ul=getattr(a, "ul", ARM_UL),
        fl=getattr(a, "fl", ARM_FL),
        hand=cur_hand,
        hold=None,
        hold_angle=0.0,
        dy=getattr(a, "dy", 0.0),
        hold_dy=0.0,
        hold_dx=0.0,
        back=getattr(a, "back", False),
    )


def _strip_arm_weapons(arms, default_hand="fist"):
    """Strip all held weapons from a list of Arms cleanly for unarmed Malla-Yuddha combat."""
    if not arms:
        return []
    out = list(arms)
    try:
        import canon_pose_hook as _cph
        if hasattr(_cph, "hide_weapon_on_arms"):
            stripped = _cph.hide_weapon_on_arms(out, True)
            if stripped is not None:
                out = list(stripped)
    except Exception:
        pass
    return [_clone_arm_unarmed(a, default_hand=default_hand) for a in out]


def _strip_state_weapons(state, default_hand="fist"):
    """Return a shallow copy of a CombatState dict with all weapons removed for bare-hand combat."""
    if not isinstance(state, dict):
        return state
    st = dict(state)
    if st.get("arms"):
        st["arms"] = _strip_arm_weapons(st["arms"], default_hand=default_hand)
    if isinstance(st.get("fx_spec"), dict):
        fx = dict(st["fx_spec"])
        fx["dynamic_bow"] = False
        fx["dynamic_shield"] = False
        fx["chakra_active"] = False
        fx["shield_spark_u"] = -1.0
        st["fx_spec"] = fx
    return st


def _lazy_fist_fight_combat():
    """Lazy-import `fist_fight_combat` (graceful None if not installed)."""
    try:
        import fist_fight_combat as _ffc
        return _ffc
    except Exception:
        return None


def _try_delegate_fist_fight_frame(exchange, t, w=1280, h=720, left_spec=None, right_spec=None,
                                   sc=0.36, bg=None, ground=0.88, palette="dusk",
                                   camera_shake=True, boil=0, view="side",
                                   canon_a=None, canon_b=None, combo_a=None, combo_b=None,
                                   anime_fx=False, anime_element="agni_fire"):
    """Delegate cleanly to `fist_fight_combat.fist_fight_frame(...)` when available."""
    ffc = _lazy_fist_fight_combat()
    if ffc is None:
        return None
    fn = getattr(ffc, "fist_fight_frame", None)
    if not callable(fn):
        return None
    try:
        sig = inspect.signature(fn)
        params = list(sig.parameters.values())
        param_names = {p.name for p in params}
        has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params)

        all_kw = {
            "exchange": exchange,
            "style": exchange,
            "duel": exchange,
            "move": exchange,
            "t": t,
            "phase": t,
            "w": int(w),
            "h": int(h),
            "size": (int(w), int(h)),
            "left_spec": left_spec,
            "right_spec": right_spec,
            "sc": sc,
            "bg": bg,
            "ground": ground,
            "palette": palette,
            "camera_shake": camera_shake,
            "boil": boil,
            "view": _normalize_view(view),
            "canon_a": canon_a,
            "canon_b": canon_b,
            "actor_a": canon_a,
            "actor_b": canon_b,
            "fighter_a": canon_a,
            "fighter_b": canon_b,
            "combo_a": combo_a,
            "combo_b": combo_b,
            "anime_fx": anime_fx,
            "anime_element": anime_element,
            "hide_hand_weapon": True,
            "unarmed": True,
        }
        # Only pass arguments actually accepted by fist_fight_frame
        call_kw = {}
        for k, v in all_kw.items():
            if k in param_names:
                call_kw[k] = v
        # Avoid passing duplicate aliases if has_varkw is True; keep canonical keys
        if has_varkw:
            for k in ("w", "h", "size", "left_spec", "right_spec", "sc", "bg", "ground",
                      "palette", "camera_shake", "boil", "view", "canon_a", "canon_b",
                      "anime_fx", "anime_element"):
                if k not in call_kw:
                    call_kw[k] = all_kw[k]
        # Ensure required positional args without defaults are satisfied
        pos_args = []
        for p in params:
            if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD):
                if p.name in call_kw:
                    continue
                if p.default is inspect.Parameter.empty:
                    if len(pos_args) == 0:
                        pos_args.append(exchange)
                    elif len(pos_args) == 1:
                        pos_args.append(t)
        out = fn(*pos_args, **call_kw)
        if isinstance(out, str) and "<svg" in out:
            return out
    except Exception:
        return None
    return None


def _build_canon_fighter(canon_actor, state, uid, view="side", facing=1,
                         combat_combo=None, fighter_spec=None, unarmed=False):
    """Instantiate a canon deity or armored asura Figure posed dynamically for combat_motion.

    - Uses `multi_arm_combat` when `combat_combo` is specified (either via the builder's native
      `combat_combo` hook or directly via `multi_arm_combat.apply_all_weapon_combat`).
    - Otherwise uses `front_pose_engine` (for front views & multi-arm deities) or weapon-preserving
      combat-state arm retargeting (for 2-arm armored asuras in side & 3/4 views).
    - Preserves intact side-view & 3/4 armour, horns, helms, and proportional crowns.
    Returns `(fig, extra_design_fx_list)`.
    """
    v = _normalize_view(view)
    fd = 1 if facing >= 0 else -1
    u = _clamp01(state.get("t", 0.5))
    actor_name, builder = resolve_canon_actor(canon_actor)

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    supports_combo = ("combat_combo" in params)
    supports_front_pose = ("front_pose" in params)
    supports_arms = ("arms" in params) or has_varkw
    supports_replace_arms = ("replace_arms" in params)

    # Probe base arms & shoulder width cleanly (never mutating caller state)
    probe_kw = _filter_canon_kwargs(builder, {"uid": f"{uid}_prb", "view": v, "facing": fd})
    probe_fig = builder(**probe_kw)
    base_arms = list(getattr(probe_fig, "arms", []) or [])
    n_arms = len(base_arms)
    sw = float(getattr(probe_fig, "sw", 140.0))

    build_kw = {
        "uid": uid,
        "view": v,
        "facing": fd,
        "em": state.get("expression", "angry"),
        "tilt": state.get("tilt", 0.0),
        "head_tilt": state.get("head_tilt", 0.0),
        "hair_sway": state.get("hair_sway", 0.0),
        "cloth_sway": state.get("cloth_sway", 0.0),
        "pallu_sway": state.get("pallu_sway", 0.0),
        "neck_sway": state.get("neck_sway", 0.0),
        "jewel_sway": state.get("jewel_sway", 0.0),
    }
    if unarmed:
        build_kw["hide_hand_weapon"] = True

    # Preserve side-view & 3/4 lunging legs from combat_motion so stances stay grounded & athletic
    if v in ("side", "three_quarter") and state.get("legs"):
        build_kw["legs"] = state["legs"]

    extra_design_fx = []

    if combat_combo is not None:
        if supports_combo:
            build_kw["combat_combo"] = combat_combo
            build_kw["combat_phase"] = u
            # In side view, keep explicit side-view combat legs & dynamic torso tilt
            if v == "side" and state.get("legs"):
                build_kw["legs"] = state["legs"]
        else:
            import multi_arm_combat as mac
            posed_arms, fx_list = mac.apply_all_weapon_combat(
                base_arms, combo=combat_combo, phase=u, view=v, facing=fd, sw=sw,
            )
            if unarmed:
                posed_arms = _strip_arm_weapons(posed_arms)
            if supports_arms:
                build_kw["arms"] = posed_arms
                if supports_replace_arms:
                    build_kw["replace_arms"] = True
            extra_design_fx.extend(fx_list or [])
    else:
        move_key = str(state.get("move") or "").strip().lower()
        _MOVE_WEAPON_TARGETS = {
            "trishula_thrust": (("trishul", "trishula", "shula", "spear", "lance"), "thrust"),
            "trishula_vs_shield": (("trishul", "trishula", "shula", "spear", "lance"), "thrust"),
            "sword_slash": (("khadga", "sword", "talwar", "blade", "asi", "chandrahasa"), "slash"),
            "gada_smash": (("gada", "mace", "parashu", "axe", "club", "mudgara"), "overhead_strike"),
        }
        selected_weapon_arms = None
        if n_arms > 2 and (not unarmed) and supports_arms and move_key in _MOVE_WEAPON_TARGETS:
            w_tokens, sac_move = _MOVE_WEAPON_TARGETS[move_key]
            target_idx = None
            for idx_a, arm_a in enumerate(base_arms):
                h_str = str(getattr(arm_a, "hold", None) or "").lower()
                if h_str and any(tok in h_str for tok in w_tokens):
                    target_idx = idx_a
                    break
            if target_idx is not None:
                try:
                    import selective_arm_control as _sac
                    sac_view = "3/4" if v == "three_quarter" else v
                    guard_arms = _sac._build_neutral_guard_arms(
                        base_arms, view=sac_view, facing=fd, sw=sw, unarmed=False,
                    )
                    act_arm = _sac._animate_single_weapon_arm(
                        base_arms[target_idx], move=sac_move, phase=u, view=sac_view, facing=fd,
                    )
                    act_arm = _sac._clone_arm(act_arm, back=False, hold=getattr(base_arms[target_idx], "hold", None))
                    guard_arms[target_idx] = act_arm
                    selected_weapon_arms = guard_arms
                except Exception:
                    selected_weapon_arms = None

        mapped_pose = _move_to_front_pose(state.get("move"))
        has_shield = any(
            getattr(a, "hold", None) and any(t in str(a.hold).lower() for t in _SHIELD_HOLD_KEYS)
            for a in base_arms
        )
        if v == "front" and mapped_pose == "cross_arm_block" and not has_shield:
            mapped_pose = "overhead_cleave_ready"
        if selected_weapon_arms is not None:
            build_kw["arms"] = selected_weapon_arms
            if supports_replace_arms:
                build_kw["replace_arms"] = True
            if v == "front":
                build_kw.pop("legs", None)
        elif v == "front":
            # Full front-view dynamic stance via front_pose_engine
            if supports_front_pose:
                build_kw["front_pose"] = mapped_pose
                build_kw["front_pose_phase"] = u
                # Let front_pose_engine's calibrated wide grounded legs & tilt lead in front view
                build_kw.pop("legs", None)
                build_kw.pop("tilt", None)
                build_kw.pop("head_tilt", None)
            else:
                import front_pose_engine as fpe
                fig = fpe.pose_canon_figure(
                    builder, mapped_pose, phase=u, view=v, facing=fd, uid=uid,
                )
                if unarmed and getattr(fig, "arms", None):
                    fig.arms = _strip_arm_weapons(fig.arms)
                return fig, extra_design_fx
        elif n_arms <= 2 and state.get("arms") and supports_arms:
            # 2-arm armored asuras & warriors in side / 3/4 view:
            # In unarmed mode, preserve bare-hand combat_motion arms; otherwise retarget authentic canon weapons!
            if unarmed:
                build_kw["arms"] = _strip_arm_weapons(state["arms"])
            else:
                retargeted = _retarget_two_arm_canon_weapons(
                    state["arms"], base_arms, move_name=state.get("move", ""), facing=fd,
                )
                build_kw["arms"] = retargeted
            if supports_replace_arms:
                build_kw["replace_arms"] = True
        else:
            # Multi-arm deity without explicit combat_combo in side / 3/4 view:
            # Pose dynamically via front_pose_engine while keeping side/3/4 combat legs!
            if supports_front_pose:
                build_kw["front_pose"] = mapped_pose
                build_kw["front_pose_phase"] = u
                if v == "side" and state.get("legs"):
                    build_kw["legs"] = state["legs"]
            else:
                import front_pose_engine as fpe
                fig = fpe.pose_canon_figure(
                    builder, mapped_pose, phase=u, view=v, facing=fd, uid=uid,
                )
                if unarmed and getattr(fig, "arms", None):
                    fig.arms = _strip_arm_weapons(fig.arms)
                return fig, extra_design_fx

    # Forward only explicit safe user overrides (never overwriting canon skin/armor/crown)
    if fighter_spec:
        for k, val in fighter_spec.items():
            if k in _CANON_SAFE_SPEC_KEYS:
                build_kw[k] = val

    fig = builder(**_filter_canon_kwargs(builder, build_kw))
    if unarmed and getattr(fig, "arms", None):
        if any(getattr(a, "hold", None) is not None for a in fig.arms):
            fig.arms = _strip_arm_weapons(fig.arms)
    return fig, extra_design_fx

def render_fighter(state, px, gy, sc=0.38, fighter_spec=None, uid="f1", w=1280, h=720,
                   include_speed_lines=True, canon_actor=None, combat_combo=None, unarmed=False):
    """Instantiate, place, wrap, and generate per-fighter FX for a CombatState dict.

    When `canon_actor` is provided (e.g. `"chandika"`, `"raktabija"`, `"indra"`, `"mahisha"`,
    or a callable builder), renders the authentic canon deity or armored asura with dynamic
    swinging arms & weapons (`multi_arm_combat` when `combat_combo` is set, or `front_pose_engine`
    / weapon-preserving combat retargeting otherwise).
    """
    if uid is None or uid == "f1":
        uid = _uid("f")

    spec = dict(DEFAULT_HERO_SPEC)
    if fighter_spec:
        spec.update(fighter_spec)

    is_canon = canon_actor is not None
    if unarmed and not is_canon:
        state = _strip_state_weapons(state)
    fd = state["facing"]
    v = _normalize_view(state.get("view", "side"))
    state = _apply_saree_safe_framing(state, spec, v, canon_actor=canon_actor)

    # Slightly temper extreme dx travel on wide multi-arm canon figures in front view so they stay cleanly framed
    dx_mul = 0.35 if (is_canon and v == "front") else (0.72 if is_canon else 1.0)
    dy_mul = 0.35 if (is_canon and v == "front") else 1.0
    eff_px = float(px) + state["dx"] * sc * dx_mul
    base_py = float(gy) - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * sc
    eff_py = base_py + state["dy"] * sc * dy_mul

    canon_design_fx = []
    if is_canon:
        fig, canon_design_fx = _build_canon_fighter(
            canon_actor, state, uid=uid, view=v, facing=fd,
            combat_combo=combat_combo, fighter_spec=fighter_spec,
            unarmed=unarmed,
        )
        # Re-ground canon figure vertically if front-view wide stance shortened leg height
        if v == "front" and isinstance(getattr(fig, "legs", None), dict):
            try:
                import front_pose_engine as fpe
                gm = fpe._figure_ground_metrics(fig.legs)
                eff_py = base_py + gm["dy_ground"] * sc
            except Exception:
                pass
        fig.place(eff_px, eff_py, sc)
        # Gentle squash-stretch & lean for canon figures so crowns & armor stay crisp
        sq_x = 1.0 + (state["squash_x"] - 1.0) * 0.45
        sq_y = 1.0 + (state["squash_y"] - 1.0) * 0.45
        lean_deg = state["lean"] * (0.25 if v == "front" else 0.55)
        wrapped = anim.wrap_squash_stretch(
            fig, eff_px, float(gy),
            sx=sq_x, sy=sq_y, deg=lean_deg,
        )
        fig_svg = wrapped.svg()
        eff_tilt = float(getattr(fig, "tilt", 0.0) or 0.0)
    else:
        fig_kw = dict(spec)
        fig_kw.update(
            pose="stand",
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

        fig = Figure(uid, **fig_kw)
        fig.place(eff_px, eff_py, sc)
        sq_x, sq_y, lean_deg = state["squash_x"], state["squash_y"], state["lean"]
        wrapped = anim.wrap_squash_stretch(
            fig, eff_px, float(gy),
            sx=sq_x, sy=sq_y, deg=lean_deg,
        )
        fig_svg = wrapped.svg()
        eff_tilt = state["tilt"]

    def _to_scr(pt, upper=True):
        return design_to_screen(
            pt, eff_px, eff_py, sc, float(gy),
            tilt_deg=eff_tilt, lean_deg=lean_deg,
            sx=sq_x, sy=sq_y, upper_body=upper,
        )

    if is_canon:
        c_wrist, c_tip = _canon_lead_weapon_anchor(fig, view=v, facing=fd)
        tip_scr = _to_scr(c_tip, upper=True)
        hn_scr = _to_scr(c_wrist, upper=True)
        hf_scr = _to_scr(state["hand_far_design"], upper=True)
    else:
        tip_scr = _to_scr(state["weapon_tip_design"], upper=True)
        hn_scr = _to_scr(state["hand_near_design"], upper=True)
        hf_scr = _to_scr(state["hand_far_design"], upper=True)
    en_scr = _to_scr(state["elbow_near_design"], upper=True) if "elbow_near_design" in state else None
    ef_scr = _to_scr(state["elbow_far_design"], upper=True) if "elbow_far_design" in state else None
    chest_scr = _to_scr((540.0 + fd * 30.0, 1060.0), upper=True)
    head_scr = _to_scr((540.0, 745.0), upper=True)

    front_key = "R" if fd >= 0 else "L"
    back_key = "L" if fd >= 0 else "R"
    fl_d = state["legs"].get(front_key, {})
    bl_d = state["legs"].get(back_key, {})

    def _foot_x(ld, side_sign=1):
        th = math.radians(ld.get("thigh", 0.0))
        sh = math.radians(ld.get("shin", 0.0))
        if v == "front":
            lift = ld.get("lift", 0.0)
            dx_f = side_sign * (62.0 + LEG_L1 * math.sin(th) * (1.0 - 0.25 * lift) + LEG_L2 * math.sin(sh))
            return eff_px + dx_f * sc
        if v == "three_quarter":
            hx_off = side_sign * 45.0
            dx_f = hx_off + fd * (LEG_L1 * math.sin(th) * 0.82 + LEG_L2 * math.sin(sh) * 0.82) + side_sign * 10.0
            return eff_px + dx_f * sc
        dx_f = fd * (LEG_L1 * math.sin(th) + LEG_L2 * math.sin(sh))
        return eff_px + dx_f * sc

    front_foot_scr = (_foot_x(fl_d, 1 if fd >= 0 else -1), float(gy))
    back_foot_scr = (_foot_x(bl_d, -1 if fd >= 0 else 1), float(gy))
    kick_pt_scr = (
        eff_px + fd * (44.0 if v == "front" else 148.0) * (sc / 0.38),
        float(gy) - (176.0 if v == "front" else 148.0) * (sc / 0.38),
    )

    anchors = dict(
        weapon_tip=tip_scr,
        hand_near=hn_scr,
        hand_far=hf_scr,
        chest=chest_scr,
        head=head_scr,
        front_foot=front_foot_scr,
        back_foot=back_foot_scr,
        root_x=eff_px,
        ground_y=float(gy),
    )

    back_fx = []
    front_fx = []
    fx = state.get("fx_spec", {})
    fx_sc = sc / 0.38

    _alt = max(0.0, -_safe_float(state.get("jump_dy", 0.0), 0.0))
    _sh_k = _clamp(1.0 - _alt / 520.0, 0.42, 1.0)
    # Weight-shifted ground-contact shadow spanning the actual planted combat stance
    _stance_span = abs(front_foot_scr[0] - back_foot_scr[0])
    _stance_mid_x = 0.5 * (front_foot_scr[0] + back_foot_scr[0])
    _lean_bias = _clamp(_safe_float(lean_deg, 0.0) / 24.0, -0.45, 0.45)
    _sh_cx = _lerp(eff_px, _stance_mid_x, 0.58) + _lean_bias * 24.0 * fx_sc
    _sh_rx = _clamp(max(106.0 * fx_sc, 0.56 * _stance_span + 44.0 * fx_sc), 88.0 * fx_sc, 178.0 * fx_sc) * _sh_k
    _sh_ry = 16.5 * fx_sc * _sh_k
    back_fx.append(
        f'<g class="fx-combat-ground-shadow" pointer-events="none">'
        f'<ellipse cx="{_sh_cx:.1f}" cy="{gy + 5:.1f}" rx="{_sh_rx * 1.12:.1f}" '
        f'ry="{_sh_ry * 1.18:.1f}" fill="#2e1f1c" opacity="{0.18 * _sh_k:.3f}"/>'
        f'<ellipse cx="{_sh_cx:.1f}" cy="{gy + 4:.1f}" rx="{_sh_rx:.1f}" '
        f'ry="{_sh_ry:.1f}" fill="#23171a" opacity="{0.32 * _sh_k:.3f}"/>'
        f'</g>'
    )

    # Billowing cloth/sash velocity-lag ribbon behind non-canon fighters during high-speed strikes/recoils
    if not is_canon and abs(_safe_float(state.get("cloth_sway", 0.0))) >= 13.5:
        _hip_scr = _to_scr((DESIGN_HEAD_X, DESIGN_HIP_Y), upper=False)
        _rib_svg = _kmc_cloth_billow_ribbon(
            chest_scr, _hip_scr, state.get("cloth_sway", 0.0),
            facing=fd, sc=sc, phase=state.get("t", 0.5), view=v,
        )
        if _rib_svg:
            back_fx.append(_rib_svg)

    if include_speed_lines and fx.get("speed_lines_intensity", 0.0) > 0.02:
        sl_int = _clamp(fx["speed_lines_intensity"], 0.0, 0.38)
        sl_pt = _restrain_fx_away_from_head(tip_scr, head_scr, fx_sc, min_rx=84.0, min_ry=112.0)
        back_fx.append(
            shots.speed_lines(
                w=w, h=h,
                mode=fx.get("speed_lines_mode", "horizontal"),
                intensity=sl_int,
                t=state["t"],
                cx=sl_pt[0], cy=sl_pt[1],
                direction=fd, seed=11 if fd > 0 else 23,
            )
        )

    # Tapered anime crescent motion smear (smooth, kink-free, and strictly clear of face & crown!)
    smear_pts = fx.get("smear_pts")
    if (not (is_canon and (combat_combo is not None or v == "front"))) and smear_pts and fx.get("smear_alpha", 0.0) > 0.02:
        scr_pts = []
        n_sp = max(1, len(smear_pts) - 1)
        same_frame_sm = bool(fx.get("smear_same_frame", False))
        for idx_s, (tip_j, tilt_j, dx_j, dy_j) in enumerate(smear_pts):
            w_end = 1.0 if same_frame_sm else (idx_s / float(n_sp))
            px_j = float(px) + fd * dx_j * sc
            py_j = base_py + dy_j * sc
            scr_pts.append(
                design_to_screen(
                    tip_j, px_j, py_j, sc, float(gy),
                    tilt_deg=fd * tilt_j,
                    lean_deg=lean_deg * w_end,
                    sx=_lerp(1.0, sq_x, w_end),
                    sy=_lerp(1.0, sq_y, w_end),
                    upper_body=True,
                )
            )
        scr_pts[-1] = tip_scr
        scr_pts = _trim_smear_outside_head(scr_pts, head_scr, fx_sc)
        scr_pts = _chaikin_smooth(scr_pts, passes=1)
        if len(scr_pts) >= 3:
            sm_hw = min(24.0, float(fx.get("smear_half_w", 21.0))) * fx_sc
            sm_a = _clamp(fx["smear_alpha"], 0.0, 0.80)
            crescent_d = _tapered_crescent_path(scr_pts, max_half_w=sm_hw)
            front_fx.append(
                shots.motion_smear(
                    crescent_d,
                    color=fx.get("smear_color", "#fff2cc"),
                    alpha=sm_a,
                    width=sm_hw * 1.32,
                    edge_color=fx.get("smear_edge", "#fff7e2"),
                    speed_streaks=True,
                )
            )
            if fx.get("whip_accent") and len(scr_pts) >= 4:
                inner_d = _tapered_crescent_path(scr_pts[1:], max_half_w=sm_hw * 0.38)
                front_fx.append(
                    f'<path d="{inner_d}" fill="{WARM_CREAM}" opacity="{min(0.76, sm_a * 0.82):.3f}" '
                    f'stroke="{WARM_AMBER}" stroke-width="{1.5 * fx_sc:.1f}" stroke-linejoin="round" pointer-events="none"/>'
                )

    if fx.get("dust_foot") and fx.get("dust_progress", -1.0) >= 0.0:
        df_pt = front_foot_scr if fx["dust_foot"] == "front" else back_foot_scr
        dust_dir = fd if state["move"] in ("sword_slash", "trishula_thrust") else -fd
        front_fx.append(
            shots.step_dust(
                df_pt[0], df_pt[1],
                direction=dust_dir,
                progress=fx["dust_progress"],
                scale=1.25 * fx_sc,
                seed=7 if fd > 0 else 19,
            )
        )

    if fx.get("thrust_shockwave_u", -1.0) >= 0.0:
        ts_pt = _restrain_fx_away_from_head(
            (tip_scr[0] + fd * 14.0 * fx_sc, tip_scr[1]),
            head_scr, fx_sc, min_rx=74.0, min_ry=102.0,
        )
        front_fx.append(
            shots.impact_frame(
                w=w, h=h, cx=ts_pt[0], cy=ts_pt[1],
                t=fx["thrust_shockwave_u"],
                color=WARM_CREAM, accent=WARM_GOLD,
                scale=0.46 * fx_sc, flash=(fx["thrust_shockwave_u"] < 0.16), seed=5,
            )
        )

    # Gada ground slam crater locked directly to mace head X!
    if fx.get("ground_slam_u", -1.0) >= 0.0:
        su = fx["ground_slam_u"]
        slam_x = tip_scr[0]
        front_fx.append(_ground_crater_shockwave(slam_x, float(gy), su, scale=1.05 * fx_sc))
        front_fx.append(shots.step_dust(slam_x - 22 * fx_sc, float(gy), direction=1, progress=su, scale=1.55 * fx_sc, seed=3))
        front_fx.append(shots.step_dust(slam_x + 22 * fx_sc, float(gy), direction=-1, progress=su, scale=1.55 * fx_sc, seed=9))
        if fx.get("impact_u", -1.0) >= 0.0:
            front_fx.append(
                shots.impact_frame(
                    w=w, h=h, cx=slam_x, cy=float(gy) - 18.0 * fx_sc,
                    t=fx["impact_u"],
                    color="#fff2c2", accent="#ff8e2b",
                    scale=0.78 * fx_sc, flash=(fx["impact_u"] < 0.25), seed=13,
                )
            )

    if fx.get("dynamic_shield"):
        front_fx.append(
            _dhal_shield_svg(
                hn_scr[0], hn_scr[1],
                shield_deg=fx.get("shield_deg", 0.0),
                facing=fd, view=v, scale=1.02 * fx_sc,
                elbow_pt=en_scr,
            )
        )

    if fx.get("shield_spark_u", -1.0) >= 0.0:
        sp_pt = _restrain_fx_away_from_head(
            (hn_scr[0] + fd * 28.0 * fx_sc, hn_scr[1]),
            head_scr, fx_sc, min_rx=72.0, min_ry=100.0,
        )
        front_fx.append(
            _spark_burst(
                sp_pt[0], sp_pt[1],
                fx["shield_spark_u"], scale=1.08 * fx_sc, seed=17,
            )
        )

    if fx.get("hit_spark_u", -1.0) >= 0.0:
        hs_pt = _restrain_fx_away_from_head(
            (chest_scr[0] + fd * 22.0 * fx_sc, chest_scr[1]),
            head_scr, fx_sc, min_rx=70.0, min_ry=98.0,
        )
        front_fx.append(
            _spark_burst(
                hs_pt[0], hs_pt[1],
                fx["hit_spark_u"], scale=1.04 * fx_sc, color="#ffe2b8", accent="#e86f38", seed=29,
            )
        )

    # Warm crayon front-view perspective impact rings & foreshortened fist/kick strikes
    if fx.get("front_rings_u", -1.0) >= 0.0:
        r_anc_key = fx.get("front_rings_anchor", "hand_near")
        if r_anc_key == "weapon_tip":
            r_pt = tip_scr
        elif r_anc_key == "chest":
            r_pt = chest_scr
        elif r_anc_key == "ground_center":
            r_pt = (eff_px, float(gy) - 24.0 * fx_sc)
        elif r_anc_key == "kick_point":
            r_pt = kick_pt_scr
        else:
            r_pt = hn_scr
        r_pt = _restrain_fx_away_from_head(r_pt, head_scr, fx_sc, min_rx=74.0, min_ry=104.0)
        front_fx.append(
            _front_perspective_rings(
                r_pt[0], r_pt[1], fx["front_rings_u"],
                scale=0.92 * fx_sc,
                color=fx.get("front_rings_color", WARM_GOLD),
                accent=fx.get("front_rings_accent", WARM_AMBER),
                seed=19 if fd > 0 else 29,
            )
        )

    if fx.get("foreshortened_fist_u", -1.0) >= 0.0:
        sk_ref = getattr(fig, "sk", None) or (ch.SKINS.get(spec.get("skin", "tan"), ch.SKINS["tan"]) if isinstance(spec.get("skin", "tan"), str) else spec.get("skin", ch.SKINS["tan"]))
        front_fx.append(
            _foreshortened_fist_svg(
                hn_scr[0] + fd * 10.0 * fx_sc, hn_scr[1] - 6.0 * fx_sc,
                fx["foreshortened_fist_u"], sk_ref,
                scale=1.12 * fx_sc, side=fx.get("foreshortened_side", fd),
                glow_color=fx.get("glow_color", WARM_GOLD),
            )
        )

    if fx.get("foreshortened_kick_u", -1.0) >= 0.0:
        sk_ref = getattr(fig, "sk", None) or (ch.SKINS.get(spec.get("skin", "tan"), ch.SKINS["tan"]) if isinstance(spec.get("skin", "tan"), str) else spec.get("skin", ch.SKINS["tan"]))
        front_fx.append(
            _foreshortened_kick_svg(
                kick_pt_scr[0], kick_pt_scr[1],
                fx["foreshortened_kick_u"], sk_ref,
                scale=1.15 * fx_sc, side=fx.get("foreshortened_side", fd),
                glow_color=fx.get("glow_color", WARM_GOLD),
            )
        )

    if fx.get("dynamic_bow"):
        if v == "front":
            front_fx.append(
                _front_dynamic_bow_svg(
                    bow_hand=hf_scr,
                    draw_hand=hn_scr,
                    facing=fd,
                    draw_amt=fx["bow_draw_amt"],
                    released=fx["bow_released"],
                    arrow_flight=fx["arrow_flight"],
                    scale=1.02 * fx_sc,
                    glow_color=fx.get("glow_color", WARM_GOLD),
                )
            )
        else:
            front_fx.append(
                _dynamic_bow_and_arrow_svg(
                    bow_hand=hf_scr,
                    draw_hand=hn_scr,
                    facing=fd,
                    draw_amt=fx["bow_draw_amt"],
                    released=fx["bow_released"],
                    arrow_flight=fx["arrow_flight"],
                    scale=1.05 * fx_sc,
                    glow_color=fx.get("glow_color", "#ffe27a"),
                )
            )

    if fx.get("chakra_active"):
        # Compute forearm-aligned fingertip pivot so chakra sits directly on open palm/index finger
        if en_scr is not None:
            fvx, fvy = hn_scr[0] - en_scr[0], hn_scr[1] - en_scr[1]
            fvl = math.hypot(fvx, fvy) or 1.0
            fux, fuy = fvx / fvl, fvy / fvl
        else:
            fux, fuy = float(fd), -0.35
        piv_x = hn_scr[0] + fux * 16.0 * fx_sc
        piv_y = hn_scr[1] + fuy * 16.0 * fx_sc
        if not fx["chakra_launched"]:
            front_fx.append(_spinning_chakra_svg(piv_x, piv_y, fx["chakra_spin_deg"], radius=34.0 * fx_sc, glowing=True))
        elif v == "front":
            fu = fx["chakra_flight_u"]
            cx_c = piv_x + fd * (115.0 * fu) * fx_sc
            cy_c = piv_y + 34.0 * fu * fx_sc
            rad_c = (34.0 + 34.0 * fu) * fx_sc
            trail_pts = [
                (piv_x + fd * (115.0 * max(0.0, fu - (5 - j) * 0.08)) * fx_sc,
                 piv_y + 34.0 * max(0.0, fu - (5 - j) * 0.08) * fx_sc)
                for j in range(6)
            ]
            front_fx.append(
                shots.motion_smear(
                    _tapered_crescent_path(trail_pts, max_half_w=20.0 * fx_sc),
                    color=fx.get("glow_color", "#ffd85a"),
                    alpha=0.72 * (1.0 - 0.30 * fu),
                    width=26.0 * fx_sc,
                    edge_color=WARM_CREAM,
                    speed_streaks=True,
                )
            )
            front_fx.append(_spinning_chakra_svg(cx_c, cy_c, fx["chakra_spin_deg"], radius=rad_c, glowing=True))
        else:
            fu = fx["chakra_flight_u"]
            dist = (720.0 * fu) * fx_sc
            cx_c = piv_x + fd * dist
            cy_c = piv_y - math.sin(math.pi * fu) * 42.0 * fx_sc
            trail_pts = []
            for j in range(7):
                fj = max(0.0, fu - (6 - j) * 0.055)
                dj = (720.0 * fj) * fx_sc
                trail_pts.append((piv_x + fd * dj, piv_y - math.sin(math.pi * fj) * 42.0 * fx_sc))
            front_fx.append(
                shots.motion_smear(
                    _tapered_crescent_path(trail_pts, max_half_w=16.0 * fx_sc),
                    color=fx.get("glow_color", "#ffd85a"),
                    alpha=0.76 * (1.0 - 0.32 * fu),
                    width=24.0 * fx_sc,
                    edge_color="#fff7e2",
                    speed_streaks=True,
                )
            )
            front_fx.append(_spinning_chakra_svg(cx_c, cy_c, fx["chakra_spin_deg"], radius=36.0 * fx_sc, glowing=True))

    if is_canon and canon_design_fx:
        sx_fig = -fig.ps if getattr(fig, "pf", False) else fig.ps
        tilt_tf = f" rotate({eff_tilt:.2f} {DESIGN_TILT_PIVOT[0]:.1f} {DESIGN_TILT_PIVOT[1]:.1f})" if abs(eff_tilt) > 1e-3 else ""
        front_fx.append(
            f'<g data-layer="canon_weapon_fx" '
            f'transform="translate({fig.px:.2f} {fig.py:.2f}) scale({sx_fig:.4f} {fig.ps:.4f}) '
            f'translate({-DESIGN_HEAD_X:.1f} {-DESIGN_HEAD_Y:.1f}){tilt_tf}">'
            + "".join(canon_design_fx)
            + "</g>"
        )

    return dict(
        fig_svg=fig_svg,
        back_fx="".join(back_fx),
        front_fx="".join(front_fx),
        anchors=anchors,
    )



# --------------------------------------------------------------------------- OPT-IN ANIME FX ENGINE BRIDGE (v16.0.0)
_ANIME_CLASH_TONE_MAP = {
    "agni_fire": "gold_vermilion",
    "fire": "gold_vermilion",
    "vajra_lightning": "vajra_amber",
    "lightning": "vajra_amber",
    "shakti_crimson": "shakti_crimson",
    "crimson": "shakti_crimson",
    "lotus_wind": "gold_vermilion",
}

_ANIME_SPEED_TONE_MAP = {
    "agni_fire": "crimson",
    "fire": "crimson",
    "vajra_lightning": "gold",
    "lightning": "gold",
    "shakti_crimson": "crimson",
    "crimson": "crimson",
    "lotus_wind": "ink",
}


def _lazy_anime_fx_engine():
    """Lazy-import `anime_fx_engine` (graceful no-op returning None if absent)."""
    try:
        import anime_fx_engine as _afx
        return _afx
    except Exception:
        return None


def _call_anime_fx(fn, kwargs_by_name):
    """Invoke an `anime_fx_engine` function safely by matching its accepted signature."""
    if fn is None:
        return ""
    try:
        sig = inspect.signature(fn)
        params = sig.parameters
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        if has_var_kw:
            call_kw = dict(kwargs_by_name)
        else:
            call_kw = {k: v for k, v in kwargs_by_name.items() if k in params}
        out = fn(**call_kw)
        return out if isinstance(out, str) else ""
    except Exception:
        return ""


def _clip_anime_border(svg_frag, w, h, margin=10.0, rx=6.0):
    """Clip an anime FX SVG fragment strictly inside the frame border."""
    if not svg_frag:
        return ""
    cid = _uid("afx_bclip")
    m = max(4.0, float(margin))
    cw = max(1.0, float(w) - 2.0 * m)
    ch_h = max(1.0, float(h) - 2.0 * m)
    return (
        f'<g class="fx-anime-border-clipped" pointer-events="none">'
        f'<defs><clipPath id="{cid}">'
        f'<rect x="{m:.1f}" y="{m:.1f}" width="{cw:.1f}" height="{ch_h:.1f}" rx="{float(rx):.1f}"/>'
        f'</clipPath></defs>'
        f'<g clip-path="url(#{cid})">{svg_frag}</g>'
        f'</g>'
    )


def _render_anime_combat_fx(phase, w, h, gy, res_k, attacker_anchors, clash_pt,
                            ground_cx, facing=1, anime_element="agni_fire"):
    """Layer opt-in dramatic anime FX from `anime_fx_engine` for combat and duel frames.

    Phase windows:
      - Wind-up / swing (`0.20 <= phase <= 0.65`): `elemental_smear_arc` along attacker's weapon arc.
      - Impact window (`0.46 <= phase <= 0.62`): `weapon_clash_sparks` at clash point +
        `ground_shockwave_debris` below combatants.
      - Peak strike (`0.48 <= phase <= 0.54`): subtle `speed_lines_radial` around frame perimeter
        (clipped strictly inside the frame border).
    """
    afx = _lazy_anime_fx_engine()
    if afx is None:
        return dict(back_fx="", front_fx="")

    p = _clamp01(phase)
    fd = 1.0 if facing >= 0 else -1.0
    elem = str(anime_element or "agni_fire").strip().lower()
    clash_tone = _ANIME_CLASH_TONE_MAP.get(elem, "gold_vermilion")
    speed_tone = _ANIME_SPEED_TONE_MAP.get(elem, "ink")

    back_parts = []
    front_parts = []

    # 1. Wind-up / swing (0.20 <= phase <= 0.65): stylized elemental_smear_arc along attacker's weapon arc
    if 0.20 <= p <= 0.65:
        smear_fn = getattr(afx, "elemental_smear_arc", None)
        if smear_fn is not None and attacker_anchors:
            smear_u = _clamp01((p - 0.20) / 0.45)
            hn = attacker_anchors.get("hand_near", (w * 0.42, h * 0.50))
            tp = attacker_anchors.get("weapon_tip", (w * 0.56, h * 0.44))
            radius = max(72.0 * res_k, math.hypot(tp[0] - hn[0], tp[1] - hn[1]))
            tip_ang = math.atan2(tp[1] - hn[1], tp[0] - hn[0])
            start_ang = tip_ang - fd * math.radians(86.0)
            x0 = hn[0] + math.cos(start_ang) * radius
            y0 = hn[1] + math.sin(start_ang) * radius
            x1, y1 = tp[0], tp[1]
            frag = _call_anime_fx(smear_fn, {
                "x0": x0,
                "y0": y0,
                "x1": x1,
                "y1": y1,
                "t": smear_u,
                "element": elem,
                "width": 42.0 * res_k,
                "curve": 0.35 * fd,
                "uid": _uid("afx_smr"),
            })
            if frag:
                front_parts.append(frag)

    # 2. Impact window (0.46 <= phase <= 0.62): weapon_clash_sparks + ground_shockwave_debris
    if 0.46 <= p <= 0.62:
        imp_u = _clamp01((p - 0.46) / 0.16)
        sparks_fn = getattr(afx, "weapon_clash_sparks", None)
        if sparks_fn is not None and clash_pt is not None:
            frag = _call_anime_fx(sparks_fn, {
                "cx": float(clash_pt[0]),
                "cy": float(clash_pt[1]),
                "t": imp_u,
                "scale": 1.05 * res_k,
                "tone": clash_tone,
                "uid": _uid("afx_cls"),
            })
            if frag:
                front_parts.append(frag)

        debris_fn = getattr(afx, "ground_shockwave_debris", None)
        if debris_fn is not None:
            frag = _call_anime_fx(debris_fn, {
                "cx": float(ground_cx),
                "cy": float(gy),
                "t": imp_u,
                "scale": 1.0 * res_k,
                "tone": "sandstone",
                "uid": _uid("afx_shk"),
            })
            if frag:
                front_parts.append(frag)

    # 3. Peak strike (0.48 <= phase <= 0.54): subtle speed_lines_radial clipped inside border
    if 0.48 <= p <= 0.54:
        speed_fn = getattr(afx, "speed_lines_radial", None)
        if speed_fn is not None:
            peak_u = _clamp01((p - 0.48) / 0.06)
            focus = clash_pt if clash_pt is not None else (w * 0.5, h * 0.48)
            subtle_int = 0.44 * (0.65 + 0.35 * math.sin(math.pi * peak_u))
            frag = _call_anime_fx(speed_fn, {
                "w": int(w),
                "h": int(h),
                "cx": float(focus[0]),
                "cy": float(focus[1]),
                "t": peak_u,
                "intensity": subtle_int,
                "tone": speed_tone,
                "caption_safe_y": 0.86,
                "uid": _uid("afx_spd"),
            })
            if frag:
                back_parts.append(_clip_anime_border(frag, w, h, margin=10.0 * res_k, rx=6.0 * res_k))

    return dict(back_fx="".join(back_parts), front_fx="".join(front_parts))


def combat_frame(move_name, t, facing=1, fighter_spec=None, size=(1280, 720), sc=0.38,
                 bg=None, ground=0.88, px=None, palette="dusk", boil=0, view="side",
                 canon_actor=None, combat_combo=None, anime_fx=False, anime_element="agni_fire",
                 unarmed=False, **move_kw):
    """Render a complete standalone SVG frame for any single combat move in `MOVES` / `COMBAT_MOVES`.

    Supports `view="side"` (default), `view="three_quarter"`, and `view="front"`.
    When `canon_actor` is given (e.g. `"chandika"`, `"indra"`, `"raktabija"`, `"mahisha"`),
    renders the actual canon deity or armored asura with dynamic swinging arms & weapons
    (using `multi_arm_combat` when `combat_combo` is set, or `front_pose_engine` otherwise).
    """
    try:
        _fc = float(facing)
        facing = -1 if (math.isfinite(_fc) and _fc < 0) else 1
    except (TypeError, ValueError):
        facing = 1
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = min(W / 1280.0, H / 720.0)
    eff_sc = float(sc) * res_k
    gy = H * float(ground)
    if px is None:
        if v == "front":
            px = W * 0.50
        else:
            px = W * (0.34 if move_name in ("bow_draw_and_loose", "chakra_throw") and facing > 0 else
                      0.66 if move_name in ("bow_draw_and_loose", "chakra_throw") and facing < 0 else
                      0.46 if facing > 0 else 0.54)

    if move_name not in MOVES:
        raise ValueError(f"Unknown combat move {move_name!r}. Valid moves: {sorted(MOVES.keys())}")
    t = _clamp01(t)
    fn = MOVES[move_name]
    state = fn(t, facing=facing, view=v, **move_kw)
    spec = fighter_spec
    if spec is None and canon_actor is None and move_name == "bow_draw_and_loose":
        spec = DEFAULT_ARCHER_SPEC

    if unarmed and canon_actor is None:
        state = _strip_state_weapons(state)
    res = render_fighter(
        state, px, gy, sc=eff_sc, fighter_spec=spec, uid="cf1", w=W, h=H,
        canon_actor=canon_actor, combat_combo=combat_combo, unarmed=unarmed,
    )
    bg_svg = bg if bg is not None else combat_backdrop(W, H, gy=gy, palette=palette)

    shake = 0.0
    slam_u = state["fx_spec"].get("ground_slam_u", -1.0)
    if 0.0 <= slam_u <= 0.32:
        shake = 14.0 * res_k * (1.0 - slam_u / 0.32)

    afx_back, afx_front = "", ""
    if anime_fx:
        afx_layers = _render_anime_combat_fx(
            phase=_clamp01(t), w=W, h=H, gy=gy, res_k=res_k,
            attacker_anchors=res["anchors"],
            clash_pt=res["anchors"]["weapon_tip"],
            ground_cx=res["anchors"]["root_x"],
            facing=facing,
            anime_element=anime_element,
        )
        afx_back = afx_layers["back_fx"]
        afx_front = afx_layers["front_fx"]

    inner = bg_svg + afx_back + res["back_fx"] + res["fig_svg"] + res["front_fx"] + afx_front
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=t * 10.0)
    return scene([], bg=inner, w=W, h=H, boil=boil)


# --------------------------------------------------------------------------- SYNCHRONIZED DUEL FX HELPERS
def _blade_spark_lock(cx, cy, t, scale=1.0, color="#fff6d6", accent="#ff9e2c", seed=7):
    """Blazing steel-on-steel spark lock for synchronized sword parry clashes.

    Keeps the crossed blades and warrior faces crisp and readable while emitting
    a hot white-gold core, cross-glint rays, pulsing shock ring, and crackling friction sparks.
    """
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    sc = float(scale)
    gid = _uid("spkl")
    pulse = 0.82 + 0.18 * math.sin(u * 26.0)
    env = math.sin(math.pi * _clamp01(u)) ** 0.55
    parts = [f'<g class="fx-blade-spark-lock" opacity="{env:.3f}" pointer-events="none">']

    # Soft luminous radial halo (non-obscuring)
    r_glow = (58.0 + 18.0 * pulse) * sc
    parts.append(
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff7e2" stop-opacity="0.95"/>'
        f'<stop offset="32%" stop-color="{color}" stop-opacity="0.72"/>'
        f'<stop offset="68%" stop-color="{accent}" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_glow:.1f}" fill="url(#{gid})"/>'
    )

    # Crisp thin shock-ring expanding on initial lock
    if u < 0.65:
        ru = u / 0.65
        ring_r = (24.0 + 78.0 * (1.0 - (1.0 - ru) ** 2.0)) * sc
        ring_op = (1.0 - ru) * 0.78
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{ring_r:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{max(1.5, 4.2 * (1.0 - 0.5 * ru) * sc):.1f}" '
            f'stroke-opacity="{ring_op:.3f}"/>'
        )

    # 4-point blazing star glint centered on crossed steel
    ray_l = (48.0 + 20.0 * pulse) * sc
    ray_w = 5.5 * sc
    for rot in (0.0, 90.0, 45.0, 135.0):
        rl = ray_l if rot in (0.0, 90.0) else ray_l * 0.62
        rw = ray_w if rot in (0.0, 90.0) else ray_w * 0.68
        parts.append(
            f'<polygon points="0,{-rl:.1f} {rw:.1f},0 0,{rl:.1f} {-rw:.1f},0" '
            f'transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})" '
            f'fill="#fff7e2" opacity="0.90"/>'
        )

    # 16 dancing directional friction sparks spraying upward and outward
    for i in range(16):
        h1 = math.sin(i * 73.1 + seed * 31.7) * 43758.5453
        r1 = h1 - math.floor(h1)
        h2 = math.sin(i * 139.3 + seed * 17.3) * 43758.5453
        r2 = h2 - math.floor(h2)
        cycle = (u * 1.65 + r1) % 1.0
        ang = (2.0 * math.pi * i) / 16.0 + (r2 - 0.5) * 0.28
        # Slight upward bias for rising hot sparks
        ca = math.cos(ang)
        sa = math.sin(ang) - 0.18
        dist = (18.0 + (62.0 + 74.0 * r2) * (cycle ** 0.72)) * sc
        slen = (14.0 + 22.0 * r1) * (1.0 - 0.48 * cycle) * sc
        x1 = cx + ca * dist
        y1 = cy + sa * dist
        x0 = cx + ca * max(3.0, dist - slen)
        y0 = cy + sa * max(3.0, dist - slen)
        col = "#fff7e2" if i % 3 == 0 else (color if i % 3 == 1 else accent)
        sw = max(1.4, (3.4 - 1.5 * cycle) * sc)
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" '
            f'stroke-opacity="{(1.0 - cycle * 0.78):.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _duel_dust_cloud(cx, gy, t, direction=1, scale=1.0, seed=11):
    """Billowing warm sandstone-ochre ground dust cloud rolling outward from a heavy impact."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    sc = float(scale)
    d = 1.0 if direction >= 0 else -1.0
    fade = (1.0 - u) ** 1.05
    exp = 1.0 - (1.0 - u) ** 2.1
    parts = [f'<g class="fx-duel-dust-cloud" opacity="{fade:.3f}" pointer-events="none">']

    puffs = (
        (0.18, 0.04, 30.0, "#e6c998"),
        (0.42, 0.14, 38.0, "#d4a46a"),
        (0.68, 0.24, 34.0, "#e6c998"),
        (0.92, 0.12, 26.0, "#b8844c"),
        (1.12, 0.05, 20.0, "#d4a46a"),
    )
    for i, (x_k, y_k, r0, col) in enumerate(puffs):
        h1 = math.sin(i * 61.3 + seed * 29.1) * 43758.5453
        r1 = h1 - math.floor(h1)
        px = cx + d * (24.0 + 235.0 * x_k * exp + 14.0 * r1) * sc
        py = gy - (12.0 + 82.0 * y_k * (0.45 + 0.55 * exp) + 12.0 * u) * sc
        rx = r0 * (0.72 + 0.78 * exp) * sc
        ry = rx * (0.64 + 0.10 * r1)
        parts.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{col}" stroke="#7a5230" stroke-width="{max(1.2, 2.2 * sc):.1f}" '
            f'fill-opacity="{0.76 - 0.18 * (i / 5.0):.3f}" stroke-opacity="0.48"/>'
        )
    parts.append("</g>")
    return "".join(parts)


# --------------------------------------------------------------------------- SYNCHRONIZED 2-FIGHTER CHOREOGRAPHIES
def _build_sync_fighter_state(move_name, u, facing, keys, weapon, offhand=None,
                              weapon_len=350.0, smear_window=None, smear_color="#fff4d0",
                              smear_edge="#fff7e2", smear_half_w=22.0,
                              dust_window=None, dust_foot="front", dust_dir_sign=1,
                              ground_slam_t=None, hit_spark_t=None, view="side"):
    """Shared keyframe evaluator for synchronized 2-fighter duel actors across side & 3/4 views."""
    v = _normalize_view(view)
    k = _kf_dict(keys, u)
    phase = k.get("phase", "strike")
    arms = [
        side_arm("far", facing, k["u_f"], k["f_f"],
                 hand="fist" if offhand else k.get("f_hand", "open"),
                 hold=offhand, hold_deg=k.get("fh_deg", 15.0)),
        side_arm("near", facing, k["u_n"], k["f_n"],
                 hand="fist" if weapon else k.get("n_hand", "open"),
                 hold=weapon, hold_deg=k["h_deg"]),
    ]
    legs = build_side_legs(
        facing, k["f_dx"], k["b_dx"], hip_h=k["hip"],
        front_lift=k.get("fl", 0.0), back_lift=k.get("bl", 0.0),
        front_foot=k.get("ffoot", 0.0), back_foot=k.get("bfoot", 0.0),
    )

    smear_pts = []
    smear_alpha = 0.0
    if smear_window is not None:
        s0, s1 = smear_window
        if s0 <= u <= s1:
            smear_alpha = 0.82 * math.sin(math.pi * _clamp01((u - s0) / max(1e-4, s1 - s0)))
            for j in range(8):
                tj = max(s0 - 0.06, u - (7 - j) * 0.024)
                kj = _kf_dict(keys, tj)
                _, _, wj = arm_joints_design_view("near", facing, kj["u_n"], kj["f_n"], view=v)
                tip_j = weapon_tip_design_view(wj, facing, kj["h_deg"], view=v, length=weapon_len)
                smear_pts.append((tip_j, kj["tilt"], kj["dx"], kj.get("jdy", 0.0) if v == "three_quarter" else (540.0 - kj["hip"] + kj.get("jdy", 0.0))))

    dust_prog = -1.0
    if dust_window is not None:
        d0, d1 = dust_window
        if d0 <= u <= d1:
            dust_prog = _clamp01((u - d0) / max(1e-4, d1 - d0))

    slam_u = -1.0
    impact_u = -1.0
    if ground_slam_t is not None and u >= ground_slam_t:
        slam_u = _clamp01((u - ground_slam_t) / 0.44)
        if slam_u >= 0.99:
            slam_u = -1.0
        if u <= ground_slam_t + 0.24:
            impact_u = _clamp01((u - ground_slam_t) / 0.24)

    hit_u = -1.0
    if hit_spark_t is not None and hit_spark_t <= u <= hit_spark_t + 0.24:
        hit_u = _clamp01((u - hit_spark_t) / 0.24)

    fx = dict(
        smear_pts=smear_pts,
        smear_alpha=smear_alpha,
        smear_color=smear_color,
        smear_edge=smear_edge,
        smear_half_w=smear_half_w,
        dust_foot=dust_foot if dust_prog >= 0.0 else None,
        dust_progress=dust_prog,
        ground_slam_u=slam_u,
        impact_u=impact_u,
        hit_spark_u=hit_u,
    )

    return _make_state(
        move_name, u, facing, phase, arms, legs,
        dx=k["dx"], hip_h=k["hip"], jump_dy=k.get("jdy", 0.0),
        tilt=k["tilt"], lean=k["lean"], head_tilt=k["ht"],
        squash_amt=k["sq"], expression=k["expr"], mouth=k["mouth"],
        brow_dy=k.get("brow", 3.5),
        eye_pop=k.get("epop", None),
        hair_sway=k["hair"], cloth_sway=k["cloth"], pallu_sway=k["cloth"] * 1.28,
        near_arm_angles=(k["u_n"], k["f_n"]), far_arm_angles=(k["u_f"], k["f_f"]),
        weapon_hold_deg=k["h_deg"], weapon_len=weapon_len, weapon_which="near",
        fx_spec=fx, view=v,
    )


def _seg_intersect_or_mid(a0, a1, b0, b1):
    """Return exact intersection point of segments a0-a1 and b0-b1 if they cross (or near-cross),
    else midpoint of their 58% blade centers."""
    ax, ay = a0
    bx, by = a1
    cx, cy = b0
    dx, dy = b1
    r_x, r_y = bx - ax, by - ay
    s_x, s_y = dx - cx, dy - cy
    denom = r_x * s_y - r_y * s_x
    if abs(denom) > 1e-4:
        t = ((cx - ax) * s_y - (cy - ay) * s_x) / denom
        u = ((cx - ax) * r_y - (cy - ay) * r_x) / denom
        if -0.15 <= t <= 1.15 and -0.15 <= u <= 1.15:
            tc = _clamp01(t)
            return (ax + tc * r_x, ay + tc * r_y)
    am = (ax + 0.58 * r_x, ay + 0.58 * r_y)
    bm = (cx + 0.58 * s_x, cy + 0.58 * s_y)
    return (0.5 * (am[0] + bm[0]), 0.5 * (am[1] + bm[1]))


def _apply_duel_recoil_separation(st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=1.0,
                                  view="side", clash_center=0.50, recoil_peak=0.68,
                                  antic_pull=16.0, recoil_push=26.0, is_canon=False,
                                  is_grapple=False):
    """Apply cinema-grade anticipation pullback, anti-clipping clash clearance, and damped recoil separation.

    Ensures fighters telegraph weight during anticipation (`u < 0.28`), lock weapons cleanly
    at peak clash (`u ~ 0.45..0.58`) without stiffly clipping torsos through each other, and
    separate cleanly on damped recoil follow-through (`u > 0.56`) across `side`, `three_quarter`,
    and `front` views.
    """
    v = _normalize_view(view)
    t = _clamp01(u)

    # 1. Kinematic anticipation pullback -> strike snap -> damped recoil curve
    kin = _kmc_anticipation_snap_follow(
        t, antic_end=0.22, strike_peak=clash_center, antic_depth=-0.24, overshoot=1.10,
    )
    # Negative kin during anticipation pulls fighters slightly back into coiled weight
    antic_shift = max(0.0, -kin) * float(antic_pull) * 3.0
    # Smooth recoil weight-shift pushback peaking after clash_center and damping cleanly
    recoil_shift = 0.0
    recoil_tilt = 0.0
    if t > clash_center + 0.03:
        ru = _clamp01((t - (clash_center + 0.03)) / max(0.08, 0.96 - clash_center))
        recoil_env = math.sin(math.pi * (ru ** 0.72)) * _kinematic_decay(ru * 0.55)
        recoil_shift = float(recoil_push) * recoil_env
        recoil_tilt = 3.8 * recoil_env

    # Apply subtle anticipation coil & recoil weight-shift symmetrically (left moves -x, right moves +x)
    outward_l = antic_shift + recoil_shift
    outward_r = antic_shift + recoil_shift * 1.12
    st_l["dx"] = round(float(st_l.get("dx", 0.0)) - outward_l, 2)
    st_r["dx"] = round(float(st_r.get("dx", 0.0)) + outward_r, 2)
    if recoil_tilt > 0.05:
        st_l["tilt"] = round(float(st_l.get("tilt", 0.0)) - recoil_tilt, 2)
        st_r["tilt"] = round(float(st_r.get("tilt", 0.0)) + recoil_tilt * 1.08, 2)

    # 2. Strict anti-clipping minimum torso separation guard in screen coordinates
    eff_lx = float(lx) + float(st_l.get("dx", 0.0)) * float(sc_l)
    eff_rx = float(rx) + float(st_r.get("dx", 0.0)) * float(sc_r)
    cur_gap = eff_rx - eff_lx
    avg_sc = max(0.08, 0.5 * (float(sc_l) + float(sc_r)))
    if is_grapple:
        min_gap = max(128.0 * res_k, 360.0 * avg_sc)
    elif is_canon:
        min_gap = max(230.0 * res_k, 610.0 * avg_sc) if v == "front" else max(205.0 * res_k, 560.0 * avg_sc)
    elif v == "front":
        min_gap = max(205.0 * res_k, 540.0 * avg_sc)
    elif v == "three_quarter":
        min_gap = max(190.0 * res_k, 515.0 * avg_sc)
    else:
        min_gap = max(180.0 * res_k, 495.0 * avg_sc)

    if cur_gap < min_gap:
        deficit = (min_gap - cur_gap) * 0.5
        st_l["dx"] = round(float(st_l.get("dx", 0.0)) - deficit / max(0.08, float(sc_l)), 2)
        st_r["dx"] = round(float(st_r.get("dx", 0.0)) + deficit / max(0.08, float(sc_r)), 2)


def _peak_clash_smear_and_sparks(clash_pt, l_hn, l_tp, r_hn, r_tp, u, res_k=1.0,
                                 view="side", t_start=0.43, t_end=0.61,
                                 color="#fff6d6", accent="#e89238",
                                 include_arcs=True, seed=23):
    """Cinema-grade weapon clash sparks & tapered warm-crayon slash smear arcs at peak clash (t ~ 0.45..0.58).

    Uses `kinematic_motion_core.motion_smear_arc` (with inline warm-crayon fallback) and unique
    `_uid(...)` SVG IDs. 100% compliant with the warm-crayon parchment palette.
    """
    t = _clamp01(u)
    if t < t_start or t > t_end:
        return ""
    local_u = _clamp01((t - t_start) / max(1e-5, t_end - t_start))
    # Sharp peak across t ~ 0.45..0.58 with smooth anticipation/damped tail
    env = math.sin(math.pi * local_u) ** 0.55
    if env <= 0.03:
        return ""

    cx, cy = float(clash_pt[0]), float(clash_pt[1])
    sc = float(res_k)
    v = _normalize_view(view)
    parts = [f'<g class="fx-peak-clash-cinema" opacity="{env:.3f}" pointer-events="none">']

    # 1. Dual tapered warm-crayon slash smear arcs converging into the clash point
    if include_arcs and l_hn is not None and l_tp is not None:
        rad_l = _clamp(math.hypot(cx - l_hn[0], cy - l_hn[1]), 68.0 * sc, 210.0 * sc)
        ang_l = math.degrees(math.atan2(cy - l_hn[1], cx - l_hn[0]))
        sweep_l = 74.0 if v != "front" else 64.0
        parts.append(
            _kmc_motion_smear_arc(
                pivot_xy=l_hn, radius=rad_l,
                start_deg=ang_l - sweep_l, end_deg=ang_l + 8.0,
                thickness=20.0 * sc * (0.72 + 0.28 * env),
                fill="#f3c75f", stroke="#c46b28", uid=_uid("pcs_smr_l"),
            )
        )
    if include_arcs and r_hn is not None and r_tp is not None:
        rad_r = _clamp(math.hypot(cx - r_hn[0], cy - r_hn[1]), 64.0 * sc, 200.0 * sc)
        ang_r = math.degrees(math.atan2(cy - r_hn[1], cx - r_hn[0]))
        sweep_r = 62.0 if v != "front" else 56.0
        parts.append(
            _kmc_motion_smear_arc(
                pivot_xy=r_hn, radius=rad_r,
                start_deg=ang_r + sweep_r, end_deg=ang_r - 8.0,
                thickness=17.0 * sc * (0.72 + 0.28 * env),
                fill=WARM_GOLD, stroke=WARM_TERRACOTTA, uid=_uid("pcs_smr_r"),
            )
        )

    # 2. Hot butter-cream clash core, warm gold cross-glint, & anisotropic friction sparks
    gid = _uid("pcs_glow")
    pulse = 0.86 + 0.14 * math.sin(local_u * 22.0)
    r_core = (42.0 + 18.0 * pulse) * sc
    parts.append(
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.94"/>'
        f'<stop offset="36%" stop-color="{color}" stop-opacity="0.68"/>'
        f'<stop offset="72%" stop-color="{accent}" stop-opacity="0.30"/>'
        f'<stop offset="100%" stop-color="{WARM_TERRACOTTA}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_core:.1f}" fill="url(#{gid})"/>'
    )

    # Expanding warm-crayon impact ring
    ring_r = (22.0 + 68.0 * (1.0 - (1.0 - local_u) ** 2.4)) * sc
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{ring_r:.1f}" fill="none" '
        f'stroke="{WARM_GOLD}" stroke-width="{max(1.6, 4.2 * (1.0 - 0.45 * local_u) * sc):.1f}" '
        f'stroke-dasharray="{18.0 * sc:.1f} {9.0 * sc:.1f}" stroke-opacity="{0.82 * env:.3f}"/>'
    )

    # Crisp 4-point star glint at blade contact
    glint_l = (40.0 + 22.0 * pulse) * sc
    glint_w = 4.6 * sc
    for rot in (0.0, 90.0, 45.0, 135.0):
        rl = glint_l if rot in (0.0, 90.0) else glint_l * 0.58
        rw = glint_w if rot in (0.0, 90.0) else glint_w * 0.65
        parts.append(
            f'<polygon points="0,{-rl:.1f} {rw:.1f},0 0,{rl:.1f} {-rw:.1f},0" '
            f'transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})" '
            f'fill="{WARM_CREAM}" opacity="0.90"/>'
        )

    # 14 directional warm-crayon clash sparks (upward/outward spray)
    exp = 1.0 - (1.0 - local_u) ** 2.3
    for i in range(14):
        h1 = math.sin(i * 79.3 + seed * 37.1) * 43758.5453
        r1 = h1 - math.floor(h1)
        h2 = math.sin(i * 149.7 + seed * 19.3) * 43758.5453
        r2 = h2 - math.floor(h2)
        ang = (2.0 * math.pi * i) / 14.0 + (r1 - 0.5) * 0.26
        ca = math.cos(ang)
        sa = math.sin(ang) - 0.22
        dist = (16.0 + (58.0 + 78.0 * r2) * exp) * sc
        slen = (14.0 + 24.0 * r1) * (1.0 - 0.42 * local_u) * sc
        x1 = cx + ca * dist
        y1 = cy + sa * dist
        x0 = cx + ca * max(2.5, dist - slen)
        y0 = cy + sa * max(2.5, dist - slen)
        col = WARM_CREAM if i % 3 == 0 else (WARM_GOLD if i % 3 == 1 else accent)
        sw = max(1.4, (3.4 - 1.4 * local_u) * sc)
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _duel_sword_clash_parry(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side", canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=False):
    """Synchronized Exchange 1: Attacker lunges -> Defender parries with blazing spark lock -> Pushback recoil!"""
    v = _normalize_view(view)
    if v == "front":
        if canon_a is not None or canon_b is not None:
            lx, rx = W * 0.29, W * 0.72
            gy_l, gy_r = gy + 6.0 * res_k, gy - 4.0 * res_k
            sc_l, sc_r = eff_sc * 0.96, eff_sc * 0.96
            v_l, v_r = "front", "front"
        else:
            lx, rx = W * 0.33, W * 0.63
            gy_l, gy_r = gy + 16.0 * res_k, gy - 10.0 * res_k
            sc_l, sc_r = eff_sc * 1.05, eff_sc * 0.98
            v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = W * 0.32, W * 0.68
        gy_l, gy_r = gy + 10.0 * res_k, gy - 12.0 * res_k
        sc_l, sc_r = eff_sc * 1.03, eff_sc * 0.97
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = W * 0.33, W * 0.67
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"
    tremor = math.sin(u * 82.0) * 1.8 if 0.36 <= u <= 0.60 else 0.0

    # Left Attacker (Hero, facing=+1): coil -> explosive lunge cleave -> high-diagonal X-cross blade lock -> recoil
    l_keys = [
        (0.00, dict(u_n=56,  f_n=104, h_deg=32,  u_f=28,  f_f=72,  f_dx=86,  b_dx=-94,  hip=512, dx=0,   jdy=0, tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="anticipation")),
        (0.18, dict(u_n=196, f_n=216, h_deg=-44, u_f=62,  f_f=110, f_dx=48,  b_dx=-136, hip=478, dx=-34, jdy=0, tilt=-11, lean=-6, ht=-7, sq=-0.065, fl=0.16, bl=0.0, ffoot=-8,  bfoot=0,  hair=15,  cloth=13,  expr="stern", mouth="mm",    brow=4.0, phase="anticipation"), "in"),
        (0.30, dict(u_n=148, f_n=162, h_deg=14,  u_f=18,  f_f=48,  f_dx=172, b_dx=-148, hip=460, dx=86,  jdy=0, tilt=11,  lean=5,  ht=1,  sq=0.06,   fl=0.14, bl=0.0, ffoot=-6,  bfoot=12, hair=-19, cloth=-17, expr="angry", mouth="ah",    brow=5.5, phase="strike"),       "in3"),
        (0.38, dict(u_n=118, f_n=132, h_deg=36,  u_f=-22, f_f=4,   f_dx=214, b_dx=-168, hip=442, dx=148, jdy=0, tilt=14,  lean=6,  ht=2,  sq=-0.07,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-22, cloth=-19, expr="angry", mouth="grit",  brow=6.5, phase="clash_lock"),   "out"),
        (0.58, dict(u_n=114, f_n=128, h_deg=39,  u_f=-28, f_f=-4,  f_dx=218, b_dx=-172, hip=436, dx=156, jdy=0, tilt=16,  lean=7,  ht=3,  sq=-0.075, fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-18, cloth=-16, expr="angry", mouth="grit",  brow=6.5, phase="clash_lock"),   "inout"),
        (0.72, dict(u_n=136, f_n=160, h_deg=-18, u_f=48,  f_f=96,  f_dx=146, b_dx=-156, hip=456, dx=40,  jdy=0, tilt=-11, lean=-7, ht=-6, sq=-0.055, fl=0.12, bl=0.0, ffoot=-12, bfoot=0,  hair=22,  cloth=20,  expr="angry", mouth="grit",  brow=5.0, phase="recoil"),       "out3"),
        (0.86, dict(u_n=76,  f_n=118, h_deg=18,  u_f=34,  f_f=84,  f_dx=112, b_dx=-118, hip=492, dx=18,  jdy=0, tilt=-2,  lean=-1, ht=-2, sq=0.015,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=8,   cloth=7,   expr="stern", mouth="stern", brow=3.0, phase="recover"),      "inout"),
        (1.00, dict(u_n=56,  f_n=104, h_deg=32,  u_f=28,  f_f=72,  f_dx=92,  b_dx=-96,  hip=510, dx=14,  jdy=0, tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="recover"),      "out"),
    ]

    # Right Defender (Rival, facing=-1): guard -> step-in upward-diagonal parry crossing Hero blade in a crisp X -> shove & recoil
    r_keys = [
        (0.00, dict(u_n=48,  f_n=98,  h_deg=26,  u_f=32,  f_f=80,  f_dx=92,  b_dx=-94,  hip=510, dx=0,   jdy=0, tilt=3,   lean=1,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="anticipation")),
        (0.20, dict(u_n=68,  f_n=116, h_deg=22,  u_f=44,  f_f=96,  f_dx=126, b_dx=-118, hip=474, dx=28,  jdy=0, tilt=5,   lean=2,  ht=-1, sq=-0.04,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=6,  hair=-6,  cloth=-5,  expr="stern", mouth="grit",  brow=4.0, phase="anticipation"), "in"),
        (0.30, dict(u_n=102, f_n=128, h_deg=38,  u_f=52,  f_f=108, f_dx=168, b_dx=-146, hip=452, dx=62,  jdy=0, tilt=-2,  lean=-1, ht=-3, sq=-0.06,  fl=0.0,  bl=0.0, ffoot=-4,  bfoot=12, hair=10,  cloth=9,   expr="angry", mouth="grit",  brow=5.5, phase="parry"),        "in"),
        (0.38, dict(u_n=108, f_n=126, h_deg=44,  u_f=42,  f_f=104, f_dx=192, b_dx=-166, hip=434, dx=74,  jdy=0, tilt=-8,  lean=-5, ht=-4, sq=-0.09,  fl=0.0,  bl=0.0, ffoot=-8,  bfoot=14, hair=20,  cloth=18,  expr="angry", mouth="grit",  brow=6.5, phase="clash_lock"),   "out"),
        (0.58, dict(u_n=112, f_n=128, h_deg=42,  u_f=46,  f_f=106, f_dx=196, b_dx=-170, hip=430, dx=82,  jdy=0, tilt=-6,  lean=-4, ht=-3, sq=-0.08,  fl=0.0,  bl=0.0, ffoot=-8,  bfoot=14, hair=16,  cloth=14,  expr="angry", mouth="grit",  brow=6.5, phase="clash_lock"),   "inout"),
        (0.72, dict(u_n=68,  f_n=112, h_deg=8,   u_f=64,  f_f=118, f_dx=154, b_dx=-162, hip=450, dx=-52, jdy=0, tilt=-13, lean=-8, ht=-6, sq=-0.065, fl=0.10, bl=0.0, ffoot=-14, bfoot=0,  hair=24,  cloth=21,  expr="angry", mouth="grit",  brow=5.0, phase="recoil"),       "out3"),
        (0.86, dict(u_n=54,  f_n=102, h_deg=22,  u_f=38,  f_f=88,  f_dx=114, b_dx=-116, hip=490, dx=-32, jdy=0, tilt=-2,  lean=-1, ht=-2, sq=0.015,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=8,   cloth=7,   expr="stern", mouth="stern", brow=3.0, phase="recover"),      "inout"),
        (1.00, dict(u_n=48,  f_n=98,  h_deg=26,  u_f=32,  f_f=80,  f_dx=94,  b_dx=-96,  hip=508, dx=-24, jdy=0, tilt=3,   lean=1,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="recover"),      "out"),
    ]

    r_blade = "khadga_broad" if "khadga_broad" in ch.PROPS else "khadga_straight"
    st_l = _build_sync_fighter_state(
        "sword_clash_parry_atk", u, +1, l_keys, weapon="khadga_straight", weapon_len=360.0,
        smear_window=(0.22, 0.40), smear_color="#fff4d0", smear_edge=WARM_CREAM, smear_half_w=22.0,
        dust_window=(0.62, 0.90), dust_foot="front", view=v_l,
    )
    if v_r == "front":
        st_r = _shield_block_front(u, facing=-1, shield=r_blade, weapon=None, impact_t=0.40)
        st_r["fx_spec"]["shield_spark_u"] = -1.0
        st_r["fx_spec"]["front_rings_u"] = -1.0
    else:
        st_r = _build_sync_fighter_state(
            "sword_clash_parry_def", u, -1, r_keys, weapon=r_blade, weapon_len=350.0,
            smear_window=(0.24, 0.39), smear_color="#ffe8a8", smear_edge=WARM_CREAM, smear_half_w=16.0,
            dust_window=(0.62, 0.90), dust_foot="front", view=v_r,
        )
    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.48, antic_pull=16.0, recoil_push=28.0,
        is_canon=(canon_a is not None or canon_b is not None),
    )
    if abs(tremor) > 0.01:
        st_l["dx"] = round(st_l["dx"] + tremor, 2)
        st_r["dx"] = round(st_r["dx"] - tremor, 2)

    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dsp_l", w=W, h=H, include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=unarmed)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dsp_r", w=W, h=H, include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=unarmed)

    # Exact line-segment intersection of the two crossed steel blades!
    l_hn, l_tp = res_l["anchors"]["hand_near"], res_l["anchors"]["weapon_tip"]
    r_hn, r_tp = res_r["anchors"]["hand_near"], res_r["anchors"]["weapon_tip"]
    clash_pt = _seg_intersect_or_mid(l_hn, l_tp, r_hn, r_tp)

    lock_u = _kinematic_clash_progress(u, 0.35, 0.66) if 0.35 <= u <= 0.66 else -1.0
    extra_fx = ""
    if lock_u >= 0.0:
        extra_fx = _blade_spark_lock(
            clash_pt[0], clash_pt[1], lock_u, scale=1.22 * res_k,
            color="#fff6d6", accent="#e89238", seed=17,
        )
        if v in ("front", "three_quarter"):
            extra_fx += _front_perspective_rings(
                clash_pt[0], clash_pt[1], lock_u, scale=1.12 * res_k,
                color=WARM_GOLD, accent=WARM_AMBER, seed=21,
            )
    extra_fx += _peak_clash_smear_and_sparks(
        clash_pt, l_hn, l_tp, r_hn, r_tp, u, res_k=res_k, view=v,
        t_start=0.43, t_end=0.61, color="#fff6d6", accent=WARM_AMBER,
        include_arcs=(not unarmed), seed=19,
    )
    if 0.60 <= u <= 0.78:
        brk_u = _kinematic_clash_progress(u, 0.60, 0.78)
        extra_fx += _spark_burst(
            clash_pt[0], clash_pt[1], brk_u, scale=1.05 * res_k,
            color="#fff6d6", accent="#e89238", seed=29,
        )

    speed_int = (0.58 * math.sin(math.pi * _kinematic_clash_progress(u, 0.24, 0.46)) if 0.24 <= u <= 0.46 else
                 0.38 * math.sin(math.pi * _kinematic_clash_progress(u, 0.60, 0.78)) if 0.60 <= u <= 0.78 else 0.0)
    shake = 14.0 * res_k * _kinematic_decay((u - 0.36) / 0.18) if 0.36 <= u <= 0.54 else 0.0

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="horizontal", speed_int=speed_int, shake=shake,
    )


def _duel_mace_shockwave(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side", canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=False):
    """Synchronized Exchange 2: Heavy gada overhead smash -> ground shockwave & dust cloud -> opponent leaps clear!"""
    v = _normalize_view(view)
    if v == "front":
        lx, rx = W * 0.28, W * 0.69
        gy_l, gy_r = gy + 16.0 * res_k, gy - 12.0 * res_k
        sc_l, sc_r = eff_sc * 1.05, eff_sc * 0.96
        v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = W * 0.29, W * 0.69
        gy_l, gy_r = gy + 10.0 * res_k, gy - 12.0 * res_k
        sc_l, sc_r = eff_sc * 1.03, eff_sc * 0.96
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = W * 0.29, W * 0.68
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"

    # Left Warrior (Heavy Gada Smash, facing=+1)
    l_keys = [
        (0.00, dict(u_n=48,  f_n=96,  h_deg=24,  u_f=54,  f_f=102, f_dx=88,  b_dx=-92,  hip=508, dx=0,   jdy=0,   tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,  bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, f_hand="fist", phase="anticipation")),
        (0.24, dict(u_n=218, f_n=234, h_deg=-70, u_f=222, f_f=238, f_dx=54,  b_dx=-118, hip=490, dx=-26, jdy=-16, tilt=-12, lean=-6, ht=-9,  sq=0.065,  fl=0.22, bl=0.0, ffoot=-8, bfoot=0,  hair=18,  cloth=15,  expr="stern", mouth="mm",    brow=4.0, f_hand="fist", phase="anticipation"), "in"),
        (0.34, dict(u_n=230, f_n=246, h_deg=-84, u_f=234, f_f=250, f_dx=44,  b_dx=-126, hip=486, dx=-32, jdy=-24, tilt=-16, lean=-8, ht=-11, sq=0.085,  fl=0.28, bl=0.0, ffoot=-10,bfoot=0,  hair=22,  cloth=18,  expr="angry", mouth="grit",  brow=5.5, f_hand="fist", phase="anticipation"), "out"),
        (0.44, dict(u_n=116, f_n=128, h_deg=66,  u_f=120, f_f=132, f_dx=172, b_dx=-140, hip=458, dx=62,  jdy=0,   tilt=14,  lean=7,  ht=4,   sq=0.055,  fl=0.05, bl=0.0, ffoot=0,  bfoot=12, hair=-24, cloth=-20, expr="angry", mouth="ah",    brow=6.5, f_hand="fist", phase="strike"),       "in3"),
        (0.50, dict(u_n=42,  f_n=56,  h_deg=134, u_f=48,  f_f=62,  f_dx=208, b_dx=-164, hip=416, dx=106, jdy=0,   tilt=24,  lean=11, ht=9,   sq=-0.095, fl=0.0,  bl=0.0, ffoot=0,  bfoot=18, hair=-28, cloth=-24, expr="angry", mouth="grit",  brow=6.5, f_hand="fist", phase="impact"),       "in"),
        (0.72, dict(u_n=40,  f_n=54,  h_deg=136, u_f=46,  f_f=60,  f_dx=200, b_dx=-158, hip=426, dx=102, jdy=0,   tilt=20,  lean=9,  ht=7,   sq=-0.04,  fl=0.0,  bl=0.0, ffoot=0,  bfoot=14, hair=-14, cloth=-12, expr="stern", mouth="grit",  brow=4.5, f_hand="fist", phase="follow_through"),"out"),
        (1.00, dict(u_n=48,  f_n=96,  h_deg=24,  u_f=54,  f_f=102, f_dx=88,  b_dx=-92,  hip=508, dx=24,  jdy=0,   tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,  bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, f_hand="fist", phase="recover"),      "inout"),
    ]

    # Right Opponent (Agile Leap Clear over shockwave, facing=-1)
    r_keys = [
        (0.00, dict(u_n=46,  f_n=102, h_deg=24,  u_f=34,  f_f=86,  f_dx=92,  b_dx=-92,  hip=510, dx=0,    jdy=0,    tilt=3,   lean=2,   ht=-2, sq=0.00,   fl=0.0,  bl=0.0,  ffoot=0,   bfoot=0,   hair=2,  cloth=2,  expr="stern",     mouth="stern", brow=2.5, phase="anticipation")),
        (0.32, dict(u_n=12,  f_n=76,  h_deg=6,   u_f=56,  f_f=116, f_dx=130, b_dx=-130, hip=426, dx=-6,   jdy=0,    tilt=12,  lean=5,   ht=-6, sq=-0.075, fl=0.0,  bl=0.0,  ffoot=0,   bfoot=8,   hair=4,  cloth=5,  expr="surprised", mouth="grit",  brow=-1.5, phase="coil"), "in"),
        (0.40, dict(u_n=-18, f_n=52,  h_deg=-12, u_f=62,  f_f=124, f_dx=134, b_dx=-138, hip=396, dx=-18,  jdy=0,    tilt=14,  lean=6,   ht=-8, sq=-0.095, fl=0.0,  bl=0.0,  ffoot=0,   bfoot=10,  hair=8,  cloth=10, expr="surprised", mouth="grit",  brow=-2.0,epop=1.12, phase="coil"), "in"),
        (0.52, dict(u_n=76,  f_n=132, h_deg=-26, u_f=112, f_f=156, f_dx=92,  b_dx=-136, hip=446, dx=-82,  jdy=-178, tilt=-8,  lean=-6,  ht=4,  sq=0.09,   fl=0.62, bl=0.38, ffoot=-20, bfoot=18,  hair=24, cloth=22, expr="surprised", mouth="oh",    brow=-3.5,epop=1.18, phase="leap"), "out3"),
        (0.64, dict(u_n=98,  f_n=148, h_deg=-32, u_f=126, f_f=168, f_dx=118, b_dx=-114, hip=420, dx=-136, jdy=-272, tilt=12,  lean=-4,  ht=8,  sq=0.04,   fl=0.78, bl=0.58, ffoot=-16, bfoot=22,  hair=28, cloth=26, expr="stern",     mouth="grit",  brow=3.0, phase="apex"),         "inout"),
        (0.76, dict(u_n=62,  f_n=118, h_deg=4,   u_f=72,  f_f=126, f_dx=128, b_dx=-126, hip=456, dx=-176, jdy=-118, tilt=4,   lean=-2,  ht=4,  sq=0.055,  fl=0.36, bl=0.18, ffoot=-8,  bfoot=10,  hair=20, cloth=18, expr="stern",     mouth="grit",  brow=3.5, phase="descend"),      "in"),
        (0.85, dict(u_n=36,  f_n=94,  h_deg=18,  u_f=52,  f_f=108, f_dx=148, b_dx=-146, hip=426, dx=-196, jdy=0,    tilt=12,  lean=4,   ht=-4, sq=-0.09,  fl=0.0,  bl=0.0,  ffoot=0,   bfoot=0,   hair=14, cloth=12, expr="angry",     mouth="grit",  brow=4.5, phase="land"),         "in"),
        (1.00, dict(u_n=46,  f_n=102, h_deg=24,  u_f=34,  f_f=86,  f_dx=96,  b_dx=-96,  hip=508, dx=-184, jdy=0,    tilt=3,   lean=1,   ht=-2, sq=0.00,   fl=0.0,  bl=0.0,  ffoot=0,   bfoot=0,   hair=2,  cloth=2,  expr="stern",     mouth="stern", brow=2.5, phase="recover"),      "out"),
    ]

    gada_prop = "gada_kaumodaki" if "gada_kaumodaki" in ch.PROPS else "gada"
    st_l = _build_sync_fighter_state(
        "mace_shockwave_atk", u, +1, l_keys, weapon=gada_prop, weapon_len=315.0,
        smear_window=(0.35, 0.52), smear_color="#ffd86b", smear_edge="#fff4d0", smear_half_w=28.0,
        ground_slam_t=0.48, view=v_l,
    )
    if v_r == "front":
        st_r = _dodge_stepback_front(u, facing=-1, weapon="khadga", dodge_t=0.50)
    else:
        st_r = _build_sync_fighter_state(
            "mace_shockwave_def", u, -1, r_keys, weapon="khadga", weapon_len=320.0,
            dust_window=(0.83, 0.98), dust_foot="front", view=v_r,
        )

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.50, antic_pull=14.0, recoil_push=24.0,
        is_canon=(canon_a is not None or canon_b is not None),
    )
    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dms_l", w=W, h=H, include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=unarmed)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dms_r", w=W, h=H, include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=unarmed)

    slam_x = res_l["anchors"]["weapon_tip"][0]
    clash_pt = (slam_x, gy - 20.0 * res_k)

    extra_fx = _peak_clash_smear_and_sparks(
        clash_pt, res_l["anchors"]["hand_near"], res_l["anchors"]["weapon_tip"],
        None, None, u, res_k=res_k, view=v, t_start=0.44, t_end=0.60,
        color="#ffe8a8", accent=WARM_AMBER, include_arcs=(not unarmed), seed=27,
    )
    if 0.48 <= u <= 0.94:
        wave_u = _kinematic_clash_progress(u, 0.48, 0.94)
        # Rolling dust clouds racing both right (under the leaping opponent) and left!
        extra_fx += _duel_dust_cloud(slam_x, gy, wave_u, direction=+1, scale=1.42 * res_k, seed=11)
        extra_fx += _duel_dust_cloud(slam_x, gy, wave_u, direction=-1, scale=0.82 * res_k, seed=23)
        # Expanding golden-amber shockwave crest arc racing rightward beneath the leaping rival
        if wave_u < 0.88:
            crest_x = slam_x + (55.0 + 440.0 * (wave_u ** 0.75)) * res_k
            crest_h = (52.0 + 38.0 * math.sin(math.pi * wave_u)) * res_k
            crest_op = (1.0 - wave_u / 0.88) * 0.82
            extra_fx += (
                f'<path d="M{crest_x - 36.0 * res_k:.1f} {gy:.1f} '
                f'Q{crest_x + 12.0 * res_k:.1f} {gy - crest_h * 0.55:.1f} {crest_x - 6.0 * res_k:.1f} {gy - crest_h:.1f}" '
                f'fill="none" stroke="#ffe8a8" stroke-width="{max(2.0, 7.5 * (1.0 - 0.45 * wave_u) * res_k):.1f}" '
                f'stroke-linecap="round" stroke-opacity="{crest_op:.3f}"/>'
                f'<path d="M{crest_x - 52.0 * res_k:.1f} {gy:.1f} '
                f'Q{crest_x - 8.0 * res_k:.1f} {gy - crest_h * 0.42:.1f} {crest_x - 24.0 * res_k:.1f} {gy - crest_h * 0.72:.1f}" '
                f'fill="none" stroke="#ff8c2e" stroke-width="{max(1.5, 4.8 * (1.0 - 0.45 * wave_u) * res_k):.1f}" '
                f'stroke-linecap="round" stroke-opacity="{crest_op * 0.85:.3f}"/>'
            )

    speed_int = 0.64 * math.sin(math.pi * _kinematic_clash_progress(u, 0.38, 0.62)) if 0.38 <= u <= 0.62 else 0.0
    shake = 18.0 * res_k * _kinematic_decay((u - 0.48) / 0.18) if 0.48 <= u <= 0.66 else 0.0

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="radial", speed_int=speed_int, shake=shake,
    )


def _duel_dodge_counter_strike(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side", canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=False):
    """Synchronized Exchange 3: Low duck/lean dodge under incoming high swing -> crisp rising counter-strike!"""
    v = _normalize_view(view)
    is_canon = (canon_a is not None or canon_b is not None)
    if v == "front":
        lx, rx = W * 0.31, W * 0.66
        gy_l, gy_r = gy + 16.0 * res_k, gy - 10.0 * res_k
        sc_l, sc_r = eff_sc * 1.05, eff_sc * 0.97
        v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = (W * 0.275, W * 0.725) if is_canon else (W * 0.33, W * 0.67)
        gy_l, gy_r = gy + 10.0 * res_k, gy - 12.0 * res_k
        sc_l, sc_r = eff_sc * 1.03, eff_sc * 0.97
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = (W * 0.285, W * 0.715) if is_canon else (W * 0.34, W * 0.65)
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"

    # Left Attacker (facing=+1): high head-level horizontal slash cleanly ABOVE ducking defender -> startled recoil!
    l_keys = [
        (0.00, dict(u_n=54,  f_n=104, h_deg=34,  u_f=32,  f_f=78,  f_dx=88,  b_dx=-92,  hip=512, dx=0,   jdy=0,   tilt=4,   lean=2,   ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern",     mouth="stern",   brow=2.5, phase="anticipation")),
        (0.18, dict(u_n=166, f_n=194, h_deg=-42, u_f=68,  f_f=112, f_dx=54,  b_dx=-136, hip=488, dx=-34, jdy=0,   tilt=-12, lean=-6,  ht=-6,  sq=-0.055, fl=0.14, bl=0.0, ffoot=-8,  bfoot=0,  hair=16,  cloth=14,  expr="angry",     mouth="mm",      brow=4.5, phase="anticipation"), "in"),
        (0.32, dict(u_n=142, f_n=154, h_deg=54,  u_f=18,  f_f=48,  f_dx=178, b_dx=-148, hip=478, dx=84,  jdy=0,   tilt=8,   lean=3,   ht=1,   sq=0.06,   fl=0.12, bl=0.0, ffoot=-6,  bfoot=12, hair=-20, cloth=-18, expr="angry",     mouth="ah",      brow=6.0, phase="high_swing"),   "in3"),
        (0.44, dict(u_n=134, f_n=146, h_deg=68,  u_f=-26, f_f=-6,  f_dx=210, b_dx=-164, hip=472, dx=130, jdy=0,   tilt=12,  lean=5,   ht=2,   sq=-0.035, fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-24, cloth=-21, expr="angry",     mouth="grit",    brow=6.0, phase="whiff"),        "out"),
        (0.56, dict(u_n=118, f_n=132, h_deg=76,  u_f=-32, f_f=-10, f_dx=204, b_dx=-160, hip=472, dx=118, jdy=0,   tilt=14,  lean=6,   ht=3,   sq=-0.02,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=14, hair=-14, cloth=-12, expr="surprised", mouth="oh",      brow=-2.0,epop=1.15, phase="open"),   "out"),
        (0.68, dict(u_n=148, f_n=176, h_deg=-34, u_f=96,  f_f=142, f_dx=118, b_dx=-146, hip=462, dx=18,  jdy=-14, tilt=-20, lean=-12, ht=-15, sq=-0.095, fl=0.22, bl=0.0, ffoot=-14, bfoot=0,  hair=26,  cloth=23,  expr="scared",    mouth="jawdrop", brow=-4.5,epop=1.26, phase="countered"),"out3"),
        (0.82, dict(u_n=82,  f_n=126, h_deg=-10, u_f=58,  f_f=112, f_dx=148, b_dx=-162, hip=446, dx=-36, jdy=0,   tilt=-12, lean=-8,  ht=-8,  sq=-0.055, fl=0.0,  bl=0.0, ffoot=-10, bfoot=0,  hair=18,  cloth=16,  expr="angry",     mouth="grit",    brow=5.0, phase="recoil"),       "out"),
        (1.00, dict(u_n=54,  f_n=104, h_deg=34,  u_f=32,  f_f=78,  f_dx=94,  b_dx=-96,  hip=508, dx=-26, jdy=0,   tilt=3,   lean=1,   ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern",     mouth="stern",   brow=2.5, phase="recover"),      "inout"),
    ]

    # Right Defender (facing=-1): deep sleek low duck/lean cleanly under high blade -> explosive forward-driving rising counter!
    r_keys = [
        (0.00, dict(u_n=48,  f_n=100, h_deg=28,  u_f=34,  f_f=84,  f_dx=90,  b_dx=-92,  hip=510, dx=0,   jdy=0, tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="anticipation")),
        (0.22, dict(u_n=24,  f_n=82,  h_deg=76,  u_f=40,  f_f=92,  f_dx=142, b_dx=-138, hip=410, dx=16,  jdy=0, tilt=18,  lean=7,  ht=-12, sq=-0.07,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=10, hair=-10, cloth=-9,  expr="stern", mouth="mm",    brow=3.5, phase="duck_in"),      "in"),
        (0.38, dict(u_n=10,  f_n=64,  h_deg=122, u_f=20,  f_f=72,  f_dx=198, b_dx=-188, hip=306, dx=36,  jdy=0, tilt=34,  lean=13, ht=-22, sq=-0.11,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-22, cloth=-20, expr="stern", mouth="grit",  brow=5.0, phase="low_duck"),     "out"),
        (0.48, dict(u_n=14,  f_n=68,  h_deg=118, u_f=18,  f_f=70,  f_dx=202, b_dx=-190, hip=314, dx=48,  jdy=0, tilt=32,  lean=12, ht=-20, sq=-0.10,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-18, cloth=-17, expr="angry", mouth="grit",  brow=5.5, phase="low_duck"),     "inout"),
        (0.60, dict(u_n=88,  f_n=106, h_deg=72,  u_f=-18, f_f=14,  f_dx=204, b_dx=-162, hip=446, dx=124, jdy=0, tilt=18,  lean=8,  ht=-4,  sq=0.085,  fl=0.06, bl=0.0, ffoot=0,   bfoot=16, hair=-24, cloth=-22, expr="angry", mouth="ah",    brow=6.5, phase="counter_rise"), "in3"),
        (0.68, dict(u_n=138, f_n=154, h_deg=34,  u_f=-34, f_f=-10, f_dx=218, b_dx=-168, hip=466, dx=156, jdy=0, tilt=14,  lean=6,  ht=-3,  sq=0.065,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-22, cloth=-20, expr="angry", mouth="grit",  brow=6.5, phase="counter_peak"), "out3"),
        (0.84, dict(u_n=146, f_n=164, h_deg=20,  u_f=-22, f_f=12,  f_dx=174, b_dx=-144, hip=498, dx=132, jdy=0, tilt=4,   lean=2,  ht=-2,  sq=0.015,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=-10, cloth=-9,  expr="stern", mouth="stern", brow=3.5, phase="follow_through"),"out"),
        (1.00, dict(u_n=48,  f_n=100, h_deg=28,  u_f=34,  f_f=84,  f_dx=96,  b_dx=-96,  hip=510, dx=48,  jdy=0, tilt=3,   lean=1,  ht=-2,  sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=2.5, phase="recover"),      "inout"),
    ]

    l_blade = "khadga_broad" if "khadga_broad" in ch.PROPS else "khadga_straight"
    st_l = _build_sync_fighter_state(
        "dodge_counter_atk", u, +1, l_keys, weapon=l_blade, weapon_len=360.0,
        smear_window=(0.24, 0.48), smear_color="#ffe8a8", smear_edge=WARM_CREAM, smear_half_w=20.0,
        dust_window=(0.66, 0.92), dust_foot="front", view=v_l,
    )
    if v_r == "front":
        st_r = _sword_slash_front(u, facing=-1, weapon="khadga_straight") if u >= 0.50 else _dodge_stepback_front(u, facing=-1, weapon="khadga_straight", dodge_t=0.40)
    else:
        st_r = _build_sync_fighter_state(
            "dodge_counter_def", u, -1, r_keys, weapon="khadga_straight", weapon_len=365.0,
            smear_window=(0.52, 0.74), smear_color="#fff6d6", smear_edge=WARM_CREAM, smear_half_w=24.0,
            dust_window=(0.54, 0.80), dust_foot="back", view=v_r,
        )

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.62, antic_pull=18.0 if is_canon else 14.0,
        recoil_push=32.0 if is_canon else 26.0,
        is_canon=is_canon,
    )
    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="ddc_l", w=W, h=H, include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=unarmed)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="ddc_r", w=W, h=H, include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=unarmed)

    r_tp = res_r["anchors"]["weapon_tip"]
    l_ch = res_l["anchors"]["chest"]
    clash_pt = (0.55 * r_tp[0] + 0.45 * l_ch[0], 0.55 * r_tp[1] + 0.45 * l_ch[1])

    extra_fx = _peak_clash_smear_and_sparks(
        clash_pt, res_l["anchors"]["hand_near"], res_l["anchors"]["weapon_tip"],
        res_r["anchors"]["hand_near"], r_tp, u, res_k=res_k, view=v,
        t_start=0.52, t_end=0.72, color="#fff6d6", accent=WARM_AMBER,
        include_arcs=(not unarmed), seed=33,
    )
    if 0.62 <= u <= 0.84:
        cu = _kinematic_clash_progress(u, 0.62, 0.84)
        extra_fx += _spark_burst(
            clash_pt[0], clash_pt[1], cu, scale=1.28 * res_k,
            color="#fff6d6", accent="#ff9e2c", seed=31,
        )
        if cu < 0.58:
            su = cu / 0.58
            s_len = (74.0 + 48.0 * su) * res_k
            s_op = (1.0 - su) * 0.92
            extra_fx += (
                f'<line x1="{clash_pt[0] + s_len * 0.65:.1f}" y1="{clash_pt[1] + s_len * 0.55:.1f}" '
                f'x2="{clash_pt[0] - s_len * 0.65:.1f}" y2="{clash_pt[1] - s_len * 0.55:.1f}" '
                f'stroke="#fff7e2" stroke-width="{max(2.0, 6.5 * (1.0 - 0.5 * su) * res_k):.1f}" '
                f'stroke-linecap="round" stroke-opacity="{s_op:.3f}"/>'
            )

    speed_int = (0.46 * math.sin(math.pi * _kinematic_clash_progress(u, 0.26, 0.46)) if 0.26 <= u <= 0.46 else
                 0.66 * math.sin(math.pi * _kinematic_clash_progress(u, 0.54, 0.76)) if 0.54 <= u <= 0.76 else 0.0)
    shake = 13.0 * res_k * _kinematic_decay((u - 0.63) / 0.16) if 0.63 <= u <= 0.79 else 0.0

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="horizontal", speed_int=speed_int, shake=shake,
    )


def _palm_prana_clash_fx(cx, cy, t, scale=1.0, color=WARM_GOLD, accent=WARM_AMBER, seed=19):
    """Celestial golden-amber open-palm prana shockwave clash (warm crayon palette, zero neon)."""
    u = _clamp01(t)
    if u <= 0.0 or u >= 0.99:
        return ""
    sc = float(scale)
    gid = _uid("prana")
    pulse = 0.84 + 0.16 * math.sin(u * 24.0)
    env = math.sin(math.pi * u) ** 0.52
    exp = 1.0 - (1.0 - u) ** 2.1
    parts = [f'<g class="fx-palm-prana-clash" opacity="{env:.3f}" pointer-events="none">']

    r_glow = (62.0 + 34.0 * pulse) * sc
    parts.append(
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{WARM_CREAM}" stop-opacity="0.92"/>'
        f'<stop offset="38%" stop-color="{color}" stop-opacity="0.62"/>'
        f'<stop offset="72%" stop-color="{accent}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{WARM_TERRACOTTA}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_glow:.1f}" fill="url(#{gid})"/>'
    )

    # Vertical pressure wave lens between opposing open palms
    lens_rx = (16.0 + 22.0 * pulse) * sc
    lens_ry = (58.0 + 62.0 * exp) * sc
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{lens_rx:.1f}" ry="{lens_ry:.1f}" '
        f'fill="none" stroke="{WARM_CREAM}" stroke-width="{max(2.0, 5.2 * sc):.1f}" stroke-opacity="0.88"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{lens_rx * 1.9:.1f}" ry="{lens_ry * 1.22:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{max(1.6, 3.6 * sc):.1f}" '
        f'stroke-dasharray="{20.0 * sc:.1f} {10.0 * sc:.1f}" stroke-opacity="0.82"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{(36.0 + 96.0 * exp) * sc:.1f}" ry="{(44.0 + 108.0 * exp) * sc:.1f}" '
        f'fill="none" stroke="{accent}" stroke-width="{max(1.4, 2.8 * sc):.1f}" '
        f'stroke-dasharray="{14.0 * sc:.1f} {12.0 * sc:.1f}" stroke-opacity="{0.74 * (1.0 - 0.35 * u):.3f}"/>'
    )

    # 12 radial warm prana energy streaks bursting from the palm collision
    for i in range(12):
        h1 = math.sin(i * 67.3 + seed * 29.7) * 43758.5453
        r1 = h1 - math.floor(h1)
        ang = (2.0 * math.pi * i) / 12.0 + (r1 - 0.5) * 0.20
        ca, sa = math.cos(ang), math.sin(ang)
        d0 = (20.0 + 36.0 * exp) * sc
        d1 = d0 + (26.0 + 44.0 * r1) * (1.0 - 0.30 * u) * sc
        col = WARM_CREAM if i % 3 == 0 else (color if i % 3 == 1 else accent)
        parts.append(
            f'<line x1="{cx + ca * d0:.1f}" y1="{cy + sa * d0:.1f}" '
            f'x2="{cx + ca * d1:.1f}" y2="{cy + sa * d1:.1f}" '
            f'stroke="{col}" stroke-width="{max(1.5, 3.4 * sc):.1f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _duel_fist_exchange_combo(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side",
                              canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=True):
    """Unarmed Exchange 1: Alternating bare-fist punch & counter exchange (Malla-Yuddha Mushti)."""
    v = _normalize_view(view)
    if v == "front":
        if canon_a is not None or canon_b is not None:
            lx, rx = W * 0.30, W * 0.70
            gy_l, gy_r = gy + 6.0 * res_k, gy - 4.0 * res_k
            sc_l, sc_r = eff_sc * 0.96, eff_sc * 0.96
            v_l, v_r = "front", "front"
        else:
            lx, rx = W * 0.33, W * 0.64
            gy_l, gy_r = gy + 14.0 * res_k, gy - 10.0 * res_k
            sc_l, sc_r = eff_sc * 1.04, eff_sc * 0.98
            v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = W * 0.34, W * 0.66
        gy_l, gy_r = gy + 10.0 * res_k, gy - 10.0 * res_k
        sc_l, sc_r = eff_sc * 1.02, eff_sc * 0.97
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = W * 0.35, W * 0.65
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"

    # Left Fighter (facing=+1): guard -> snapping lead jab -> heavy cross -> absorbs/slips counter -> guard
    l_keys = [
        (0.00, dict(u_n=34,  f_n=114, h_deg=90, u_f=52,  f_f=126, f_dx=92,  b_dx=-96,  hip=504, dx=0,   jdy=0, tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=3.0, n_hand="fist", f_hand="fist", phase="guard")),
        (0.18, dict(u_n=-28, f_n=76,  h_deg=90, u_f=86,  f_f=112, f_dx=142, b_dx=-118, hip=478, dx=34,  jdy=0, tilt=10,  lean=5,  ht=1,  sq=0.04,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=-12, cloth=-10, expr="angry", mouth="grit",  brow=5.0, n_hand="fist", f_hand="fist", phase="jab_feint"), "in"),
        (0.36, dict(u_n=96,  f_n=106, h_deg=90, u_f=-30, f_f=52,  f_dx=214, b_dx=-164, hip=442, dx=118, jdy=0, tilt=18,  lean=8,  ht=3,  sq=0.08,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-24, cloth=-21, expr="angry", mouth="ah",    brow=6.5, n_hand="fist", f_hand="fist", phase="cross_strike"), "in3"),
        (0.48, dict(u_n=90,  f_n=102, h_deg=90, u_f=-22, f_f=58,  f_dx=206, b_dx=-158, hip=448, dx=110, jdy=0, tilt=15,  lean=7,  ht=2,  sq=-0.05,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=14, hair=-18, cloth=-15, expr="angry", mouth="grit",  brow=6.0, n_hand="fist", f_hand="fist", phase="cross_hold"), "out"),
        (0.64, dict(u_n=48,  f_n=124, h_deg=90, u_f=56,  f_f=130, f_dx=132, b_dx=-148, hip=458, dx=22,  jdy=0, tilt=-14, lean=-8, ht=-7, sq=-0.08,  fl=0.10, bl=0.0, ffoot=-10, bfoot=0,  hair=22,  cloth=20,  expr="angry", mouth="grit",  brow=5.5, n_hand="fist", f_hand="fist", phase="counter_hit"), "out3"),
        (0.82, dict(u_n=38,  f_n=118, h_deg=90, u_f=54,  f_f=126, f_dx=104, b_dx=-108, hip=488, dx=12,  jdy=0, tilt=-2,  lean=-1, ht=-2, sq=0.01,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=8,   cloth=7,   expr="stern", mouth="stern", brow=3.5, n_hand="fist", f_hand="fist", phase="recover"), "inout"),
        (1.00, dict(u_n=34,  f_n=114, h_deg=90, u_f=52,  f_f=126, f_dx=92,  b_dx=-96,  hip=504, dx=6,   jdy=0, tilt=4,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=3.0, n_hand="fist", f_hand="fist", phase="guard_reset"), "out"),
    ]

    # Right Fighter (facing=-1): high guard -> absorbs cross -> ducks/coils -> explosive counter hook -> guard
    r_keys = [
        (0.00, dict(u_n=36,  f_n=118, h_deg=90, u_f=54,  f_f=128, f_dx=92,  b_dx=-96,  hip=504, dx=0,   jdy=0, tilt=3,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=3.0, n_hand="fist", f_hand="fist", phase="guard")),
        (0.22, dict(u_n=54,  f_n=136, h_deg=90, u_f=62,  f_f=138, f_dx=118, b_dx=-118, hip=476, dx=-10, jdy=0, tilt=-4,  lean=-2, ht=-3, sq=-0.05,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=6,  hair=8,   cloth=7,   expr="stern", mouth="grit",  brow=4.5, n_hand="fist", f_hand="fist", phase="parry_guard"), "in"),
        (0.38, dict(u_n=46,  f_n=132, h_deg=90, u_f=58,  f_f=134, f_dx=148, b_dx=-146, hip=434, dx=-34, jdy=0, tilt=-11, lean=-6, ht=-6, sq=-0.085, fl=0.0,  bl=0.0, ffoot=-6,  bfoot=12, hair=18,  cloth=16,  expr="angry", mouth="grit",  brow=6.0, n_hand="fist", f_hand="fist", phase="slip_brace"), "out"),
        (0.50, dict(u_n=-36, f_n=68,  h_deg=90, u_f=74,  f_f=126, f_dx=134, b_dx=-152, hip=446, dx=-22, jdy=0, tilt=-8,  lean=-4, ht=-3, sq=-0.06,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=10, hair=14,  cloth=12,  expr="angry", mouth="mm",    brow=5.5, n_hand="fist", f_hand="fist", phase="counter_coil"), "in"),
        (0.64, dict(u_n=102, f_n=114, h_deg=90, u_f=-28, f_f=54,  f_dx=218, b_dx=-168, hip=440, dx=114, jdy=0, tilt=18,  lean=8,  ht=2,  sq=0.085,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-24, cloth=-22, expr="angry", mouth="ah",    brow=6.5, n_hand="fist", f_hand="fist", phase="counter_hook"), "in3"),
        (0.80, dict(u_n=74,  f_n=108, h_deg=90, u_f=10,  f_f=86,  f_dx=156, b_dx=-136, hip=472, dx=56,  jdy=0, tilt=8,   lean=4,  ht=0,  sq=-0.02,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=-10, cloth=-8,  expr="stern", mouth="grit",  brow=4.5, n_hand="fist", f_hand="fist", phase="follow_through"), "out"),
        (1.00, dict(u_n=36,  f_n=118, h_deg=90, u_f=54,  f_f=128, f_dx=92,  b_dx=-96,  hip=504, dx=8,   jdy=0, tilt=3,   lean=2,  ht=-2, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=3.0, n_hand="fist", f_hand="fist", phase="guard_reset"), "inout"),
    ]

    st_l = _build_sync_fighter_state(
        "fist_exchange_atk", u, +1, l_keys, weapon=None, offhand=None, weapon_len=48.0,
        smear_window=(0.24, 0.44), smear_color="#ffe8a8", smear_edge=WARM_CREAM, smear_half_w=20.0,
        dust_window=(0.28, 0.56), dust_foot="back", view=v_l,
    )
    if v_r == "front":
        st_r = martial_punch(u, facing=-1, view="front")
    else:
        st_r = _build_sync_fighter_state(
            "fist_exchange_def", u, -1, r_keys, weapon=None, offhand=None, weapon_len=48.0,
            smear_window=(0.54, 0.72), smear_color=WARM_GOLD, smear_edge=WARM_CREAM, smear_half_w=22.0,
            dust_window=(0.56, 0.84), dust_foot="back", view=v_r,
        )

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.46, antic_pull=12.0, recoil_push=22.0,
        is_canon=(canon_a is not None or canon_b is not None),
    )
    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dfec_l", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=True)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dfec_r", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=True)

    # Impact anchors switch from left cross (u < 0.52) to right counter-hook (u >= 0.52)
    if u < 0.52:
        pt_a = res_l["anchors"]["hand_near"]
        pt_b = res_r["anchors"]["chest"]
    else:
        pt_a = res_r["anchors"]["hand_near"]
        pt_b = res_l["anchors"]["chest"]
    clash_pt = (0.55 * pt_a[0] + 0.45 * pt_b[0], 0.55 * pt_a[1] + 0.45 * pt_b[1])

    extra_fx = ""
    if 0.32 <= u <= 0.50:
        cu = _clamp01((u - 0.32) / 0.18)
        extra_fx += _front_perspective_rings(clash_pt[0], clash_pt[1], cu, scale=1.08 * res_k, color=WARM_GOLD, accent=WARM_AMBER, seed=17)
        extra_fx += _spark_burst(clash_pt[0], clash_pt[1], cu, scale=0.95 * res_k, color="#fff6d6", accent=WARM_AMBER, seed=19)
    if 0.60 <= u <= 0.80:
        cu = _clamp01((u - 0.60) / 0.20)
        extra_fx += _front_perspective_rings(clash_pt[0], clash_pt[1], cu, scale=1.18 * res_k, color=WARM_GOLD, accent=WARM_TERRACOTTA, seed=29)
        extra_fx += _spark_burst(clash_pt[0], clash_pt[1], cu, scale=1.08 * res_k, color="#fff6d6", accent=WARM_TERRACOTTA, seed=31)

    speed_int = (0.56 * math.sin(math.pi * _clamp01((u - 0.26) / 0.20)) if 0.26 <= u <= 0.46 else
                 0.64 * math.sin(math.pi * _clamp01((u - 0.54) / 0.22)) if 0.54 <= u <= 0.76 else 0.0)
    shake = (12.0 * res_k * (1.0 - (u - 0.34) / 0.14) if 0.34 <= u <= 0.48 else
             14.0 * res_k * (1.0 - (u - 0.62) / 0.15) if 0.62 <= u <= 0.77 else 0.0)

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="horizontal", speed_int=speed_int, shake=shake,
    )


def _duel_palm_shockwave_duel(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side",
                              canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=True):
    """Unarmed Exchange 2: Celestial open-palm shockwave clash with golden prana rings."""
    v = _normalize_view(view)
    if v == "front":
        if canon_a is not None or canon_b is not None:
            lx, rx = W * 0.29, W * 0.71
            gy_l, gy_r = gy + 6.0 * res_k, gy - 4.0 * res_k
            sc_l, sc_r = eff_sc * 0.96, eff_sc * 0.96
            v_l, v_r = "front", "front"
        else:
            lx, rx = W * 0.32, W * 0.65
            gy_l, gy_r = gy + 14.0 * res_k, gy - 10.0 * res_k
            sc_l, sc_r = eff_sc * 1.04, eff_sc * 0.98
            v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = W * 0.33, W * 0.67
        gy_l, gy_r = gy + 10.0 * res_k, gy - 10.0 * res_k
        sc_l, sc_r = eff_sc * 1.02, eff_sc * 0.97
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = W * 0.34, W * 0.66
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"

    tremor = math.sin(u * 78.0) * 2.0 if 0.42 <= u <= 0.68 else 0.0

    # Symmetric celestial twin-palm prana charge -> explosive thrust -> deadlock -> pushback recoil
    palm_keys = [
        (0.00, dict(u_n=28,  f_n=104, h_deg=90, u_f=36,  f_f=112, f_dx=94,  b_dx=-96,  hip=502, dx=0,   jdy=0, tilt=2,   lean=1,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=2,   cloth=2,   expr="stern", mouth="stern", brow=3.0, n_hand="open", f_hand="open", phase="prana_charge")),
        (0.22, dict(u_n=-34, f_n=76,  h_deg=90, u_f=-24, f_f=84,  f_dx=126, b_dx=-138, hip=448, dx=-26, jdy=0, tilt=-8,  lean=-4, ht=-3, sq=-0.075, fl=0.0,  bl=0.0, ffoot=0,   bfoot=10, hair=14,  cloth=12,  expr="stern", mouth="mm",    brow=4.5, n_hand="open", f_hand="open", phase="prana_charge"), "in"),
        (0.38, dict(u_n=92,  f_n=104, h_deg=90, u_f=84,  f_f=98,  f_dx=206, b_dx=-168, hip=434, dx=92,  jdy=0, tilt=16,  lean=7,  ht=2,  sq=0.07,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=16, hair=-24, cloth=-22, expr="angry", mouth="ah",    brow=6.5, n_hand="open", f_hand="open", phase="twin_palm_thrust"), "in3"),
        (0.64, dict(u_n=94,  f_n=106, h_deg=90, u_f=86,  f_f=100, f_dx=214, b_dx=-176, hip=426, dx=98,  jdy=0, tilt=18,  lean=8,  ht=3,  sq=-0.065, fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-22, cloth=-20, expr="angry", mouth="grit",  brow=6.5, n_hand="open", f_hand="open", phase="shockwave_deadlock"), "inout"),
        (0.80, dict(u_n=58,  f_n=116, h_deg=90, u_f=48,  f_f=112, f_dx=148, b_dx=-156, hip=456, dx=-34, jdy=0, tilt=-12, lean=-7, ht=-5, sq=-0.06,  fl=0.08, bl=0.0, ffoot=-12, bfoot=0,  hair=22,  cloth=20,  expr="angry", mouth="grit",  brow=5.0, n_hand="open", f_hand="open", phase="pushback_recoil"), "out3"),
        (1.00, dict(u_n=28,  f_n=104, h_deg=90, u_f=36,  f_f=112, f_dx=96,  b_dx=-98,  hip=502, dx=-18, jdy=0, tilt=2,   lean=1,  ht=-1, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=0,  hair=4,   cloth=4,   expr="stern", mouth="stern", brow=3.0, n_hand="open", f_hand="open", phase="pushback_recover"), "out"),
    ]

    st_l = _build_sync_fighter_state(
        "palm_shockwave_l", u, +1, palm_keys, weapon=None, offhand=None, weapon_len=52.0,
        smear_window=(0.26, 0.44), smear_color=WARM_GOLD, smear_edge=WARM_CREAM, smear_half_w=24.0,
        dust_window=(0.66, 0.94), dust_foot="front", view=v_l,
    )
    if v_r == "front":
        st_r = martial_punch(u, facing=-1, view="front")
        st_r = _strip_state_weapons(st_r, default_hand="open")
    else:
        st_r = _build_sync_fighter_state(
            "palm_shockwave_r", u, -1, palm_keys, weapon=None, offhand=None, weapon_len=52.0,
            smear_window=(0.26, 0.44), smear_color=WARM_GOLD, smear_edge=WARM_CREAM, smear_half_w=24.0,
            dust_window=(0.66, 0.94), dust_foot="front", view=v_r,
        )
    if abs(tremor) > 0.01:
        st_l["dx"] = round(st_l["dx"] + tremor, 2)
        st_r["dx"] = round(st_r["dx"] - tremor, 2)

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.50, antic_pull=14.0, recoil_push=28.0,
        is_canon=(canon_a is not None or canon_b is not None),
    )
    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dpsd_l", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=True)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dpsd_r", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=True)

    l_hn, r_hn = res_l["anchors"]["hand_near"], res_r["anchors"]["hand_near"]
    clash_pt = (0.5 * (l_hn[0] + r_hn[0]), 0.5 * (l_hn[1] + r_hn[1]))

    extra_fx = ""
    if 0.36 <= u <= 0.78:
        pu = _clamp01((u - 0.36) / 0.42)
        extra_fx += _palm_prana_clash_fx(clash_pt[0], clash_pt[1], pu, scale=1.18 * res_k, color=WARM_GOLD, accent=WARM_AMBER, seed=23)
        extra_fx += _duel_dust_cloud(clash_pt[0], gy, pu, direction=+1, scale=1.15 * res_k, seed=13)
        extra_fx += _duel_dust_cloud(clash_pt[0], gy, pu, direction=-1, scale=1.15 * res_k, seed=29)
    if 0.64 <= u <= 0.82:
        bu = _clamp01((u - 0.64) / 0.18)
        extra_fx += _front_perspective_rings(clash_pt[0], clash_pt[1], bu, scale=1.32 * res_k, color=WARM_GOLD, accent=WARM_TERRACOTTA, seed=37)

    speed_int = 0.68 * math.sin(math.pi * _clamp01((u - 0.30) / 0.36)) if 0.30 <= u <= 0.66 else 0.0
    shake = 16.0 * res_k * (1.0 - (u - 0.38) / 0.24) if 0.38 <= u <= 0.62 else 0.0

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="radial", speed_int=speed_int, shake=shake,
    )


def _duel_malla_wrestling_clash(u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view="side",
                                canon_a=None, canon_b=None, combo_a=None, combo_b=None, unarmed=True):
    """Unarmed Exchange 3: Classic Indian Malla-Yuddha bare-hand grapple & power shove."""
    v = _normalize_view(view)
    if v == "front":
        if canon_a is not None or canon_b is not None:
            lx, rx = W * 0.31, W * 0.69
            gy_l, gy_r = gy + 6.0 * res_k, gy - 4.0 * res_k
            sc_l, sc_r = eff_sc * 0.96, eff_sc * 0.96
            v_l, v_r = "front", "front"
        else:
            lx, rx = W * 0.35, W * 0.63
            gy_l, gy_r = gy + 14.0 * res_k, gy - 10.0 * res_k
            sc_l, sc_r = eff_sc * 1.04, eff_sc * 0.98
            v_l, v_r = "three_quarter", "front"
    elif v == "three_quarter":
        lx, rx = W * 0.35, W * 0.65
        gy_l, gy_r = gy + 10.0 * res_k, gy - 10.0 * res_k
        sc_l, sc_r = eff_sc * 1.02, eff_sc * 0.97
        v_l, v_r = "three_quarter", "three_quarter"
    else:
        lx, rx = W * 0.36, W * 0.64
        gy_l, gy_r = gy, gy
        sc_l, sc_r = eff_sc, eff_sc
        v_l, v_r = "side", "side"

    tremor = math.sin(u * 68.0) * 1.6 if 0.36 <= u <= 0.62 else 0.0

    # Left Malla Wrestler (facing=+1): low akhara stance -> lunge collar-tie lock -> explosive power shove!
    l_keys = [
        (0.00, dict(u_n=32,  f_n=86,  h_deg=90, u_f=44,  f_f=98,  f_dx=136, b_dx=-136, hip=434, dx=0,   jdy=0, tilt=14,  lean=5,  ht=-6, sq=-0.04,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=2,   cloth=2,   expr="stern", mouth="grit",  brow=4.0, n_hand="open", f_hand="open", phase="low_akhara_stance")),
        (0.22, dict(u_n=68,  f_n=104, h_deg=90, u_f=76,  f_f=112, f_dx=178, b_dx=-154, hip=414, dx=68,  jdy=0, tilt=20,  lean=8,  ht=-8, sq=-0.06,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=14, hair=-14, cloth=-12, expr="angry", mouth="grit",  brow=5.5, n_hand="open", f_hand="open", phase="grapple_entry"), "in"),
        (0.38, dict(u_n=84,  f_n=116, h_deg=90, u_f=92,  f_f=124, f_dx=204, b_dx=-176, hip=404, dx=112, jdy=0, tilt=24,  lean=10, ht=-9, sq=-0.085, fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-18, cloth=-16, expr="angry", mouth="grit",  brow=6.5, n_hand="open", f_hand="open", phase="collar_tie_lock"), "out"),
        (0.60, dict(u_n=86,  f_n=118, h_deg=90, u_f=94,  f_f=126, f_dx=210, b_dx=-182, hip=398, dx=122, jdy=0, tilt=26,  lean=11, ht=-9, sq=-0.09,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-16, cloth=-15, expr="angry", mouth="grit",  brow=6.5, n_hand="open", f_hand="open", phase="collar_tie_lock"), "inout"),
        (0.74, dict(u_n=96,  f_n=106, h_deg=90, u_f=90,  f_f=102, f_dx=222, b_dx=-174, hip=432, dx=148, jdy=0, tilt=20,  lean=9,  ht=2,  sq=0.08,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-24, cloth=-22, expr="angry", mouth="ah",    brow=6.5, n_hand="open", f_hand="open", phase="power_shove_break"), "in3"),
        (0.88, dict(u_n=62,  f_n=102, h_deg=90, u_f=58,  f_f=104, f_dx=164, b_dx=-144, hip=462, dx=114, jdy=0, tilt=12,  lean=5,  ht=-3, sq=0.01,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=-8,  cloth=-7,  expr="stern", mouth="grit",  brow=4.5, n_hand="open", f_hand="open", phase="follow_through"), "out"),
        (1.00, dict(u_n=32,  f_n=86,  h_deg=90, u_f=44,  f_f=98,  f_dx=136, b_dx=-136, hip=438, dx=84,  jdy=0, tilt=14,  lean=5,  ht=-6, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=2,   cloth=2,   expr="stern", mouth="grit",  brow=4.0, n_hand="open", f_hand="open", phase="stance_recover"), "inout"),
    ]

    # Right Malla Wrestler (facing=-1): low akhara stance -> heavy counter-grapple -> shoved back with heel skid!
    r_keys = [
        (0.00, dict(u_n=34,  f_n=88,  h_deg=90, u_f=46,  f_f=100, f_dx=136, b_dx=-136, hip=434, dx=0,   jdy=0, tilt=14,  lean=5,  ht=-6, sq=-0.04,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=2,   cloth=2,   expr="stern", mouth="grit",  brow=4.0, n_hand="open", f_hand="open", phase="low_akhara_stance")),
        (0.22, dict(u_n=66,  f_n=102, h_deg=90, u_f=74,  f_f=110, f_dx=176, b_dx=-154, hip=414, dx=62,  jdy=0, tilt=20,  lean=8,  ht=-8, sq=-0.06,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=14, hair=-12, cloth=-11, expr="angry", mouth="grit",  brow=5.5, n_hand="open", f_hand="open", phase="grapple_entry"), "in"),
        (0.38, dict(u_n=82,  f_n=116, h_deg=90, u_f=90,  f_f=122, f_dx=204, b_dx=-176, hip=404, dx=102, jdy=0, tilt=24,  lean=10, ht=-9, sq=-0.085, fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-16, cloth=-15, expr="angry", mouth="grit",  brow=6.5, n_hand="open", f_hand="open", phase="collar_tie_lock"), "out"),
        (0.60, dict(u_n=80,  f_n=114, h_deg=90, u_f=86,  f_f=120, f_dx=206, b_dx=-178, hip=402, dx=94,  jdy=0, tilt=22,  lean=9,  ht=-8, sq=-0.09,  fl=0.0,  bl=0.0, ffoot=0,   bfoot=18, hair=-14, cloth=-13, expr="angry", mouth="grit",  brow=6.5, n_hand="open", f_hand="open", phase="collar_tie_lock"), "inout"),
        (0.76, dict(u_n=112, f_n=148, h_deg=90, u_f=96,  f_f=138, f_dx=146, b_dx=-168, hip=446, dx=-58, jdy=0, tilt=-18, lean=-11,ht=-10,sq=-0.085, fl=0.14, bl=0.0, ffoot=-16, bfoot=0,  hair=26,  cloth=24,  expr="angry", mouth="grit",  brow=5.5, n_hand="open", f_hand="open", phase="shoved_back"), "out3"),
        (0.88, dict(u_n=54,  f_n=104, h_deg=90, u_f=60,  f_f=112, f_dx=154, b_dx=-150, hip=456, dx=-72, jdy=0, tilt=-6,  lean=-3, ht=-5, sq=-0.03,  fl=0.0,  bl=0.0, ffoot=-8,  bfoot=0,  hair=14,  cloth=12,  expr="angry", mouth="grit",  brow=5.0, n_hand="open", f_hand="open", phase="brace_slide"), "out"),
        (1.00, dict(u_n=34,  f_n=88,  h_deg=90, u_f=46,  f_f=100, f_dx=136, b_dx=-136, hip=438, dx=-64, jdy=0, tilt=14,  lean=5,  ht=-6, sq=0.00,   fl=0.0,  bl=0.0, ffoot=0,   bfoot=8,  hair=2,   cloth=2,   expr="stern", mouth="grit",  brow=4.0, n_hand="open", f_hand="open", phase="stance_recover"), "inout"),
    ]

    st_l = _build_sync_fighter_state(
        "malla_wrestling_l", u, +1, l_keys, weapon=None, offhand=None, weapon_len=48.0,
        dust_window=(0.34, 0.80), dust_foot="back", view=v_l,
    )
    if v_r == "front":
        st_r = knockback_hit(u, facing=-1, weapon=None, hit_t=0.68, view="front")
        st_r = _strip_state_weapons(st_r, default_hand="open")
    else:
        st_r = _build_sync_fighter_state(
            "malla_wrestling_r", u, -1, r_keys, weapon=None, offhand=None, weapon_len=48.0,
            dust_window=(0.66, 0.94), dust_foot="front", view=v_r,
        )
    if abs(tremor) > 0.01:
        st_l["dx"] = round(st_l["dx"] + tremor, 2)
        st_r["dx"] = round(st_r["dx"] - tremor, 2)

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.62, antic_pull=10.0, recoil_push=26.0,
        is_canon=(canon_a is not None or canon_b is not None), is_grapple=True,
    )
    res_l = render_fighter(st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dmwc_l", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=True)
    res_r = render_fighter(st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dmwc_r", w=W, h=H,
                           include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=True)

    l_hn, r_hn = res_l["anchors"]["hand_near"], res_r["anchors"]["hand_near"]
    clash_pt = (0.5 * (l_hn[0] + r_hn[0]), 0.5 * (l_hn[1] + r_hn[1]))

    extra_fx = ""
    if 0.34 <= u <= 0.68:
        gu = _clamp01((u - 0.34) / 0.34)
        extra_fx += _duel_dust_cloud(clash_pt[0], gy, gu, direction=+1, scale=0.95 * res_k, seed=17)
        extra_fx += _duel_dust_cloud(clash_pt[0], gy, gu, direction=-1, scale=0.95 * res_k, seed=31)
    if 0.62 <= u <= 0.86:
        su = _clamp01((u - 0.62) / 0.24)
        extra_fx += _front_perspective_rings(clash_pt[0], clash_pt[1], su, scale=1.22 * res_k, color=WARM_GOLD, accent=WARM_TERRACOTTA, seed=41)
        extra_fx += _spark_burst(clash_pt[0], clash_pt[1], su, scale=0.98 * res_k, color="#fff6d6", accent=WARM_AMBER, seed=43)
        extra_fx += _duel_dust_cloud(res_r["anchors"]["root_x"], gy, su, direction=+1, scale=1.25 * res_k, seed=47)

    speed_int = 0.58 * math.sin(math.pi * _clamp01((u - 0.62) / 0.20)) if 0.62 <= u <= 0.82 else 0.0
    shake = 14.0 * res_k * (1.0 - (u - 0.64) / 0.16) if 0.64 <= u <= 0.80 else 0.0

    return dict(
        res_l=res_l, res_r=res_r, extra_fx=extra_fx, clash_pt=clash_pt,
        speed_mode="horizontal", speed_int=speed_int, shake=shake,
    )


_SYNC_DUEL_BUILDERS = {
    "sword_clash_parry": _duel_sword_clash_parry,
    "mace_shockwave_duel": _duel_mace_shockwave,
    "dodge_counter_strike": _duel_dodge_counter_strike,
    "fist_exchange_combo": _duel_fist_exchange_combo,
    "palm_shockwave_duel": _duel_palm_shockwave_duel,
    "malla_wrestling_clash": _duel_malla_wrestling_clash,
}


# --------------------------------------------------------------------------- TWO-FIGHTER DUEL CHOREOGRAPHER & REGISTRY
DUEL_EXCHANGES = {
    "sword_clash_parry": {
        "title": "Sword Clash & Parry Lock",
        "synchronized": True,
        "phases": ("anticipation_lunge", "parry_spark_lock", "pushback_recoil", "guard_recover"),
        "weapons": ("khadga_straight", "khadga_broad"),
        "summary": "Attacker lunges -> defender parries with blazing spark lock -> pushback recoil.",
    },
    "mace_shockwave_duel": {
        "title": "Mace Shockwave & Aerial Vault",
        "synchronized": True,
        "phases": ("overhead_windup", "ground_smash_shockwave", "aerial_leap_clear", "landing_standoff"),
        "weapons": ("gada_kaumodaki", "khadga"),
        "summary": "Heavy gada overhead smash -> ground shockwave & dust cloud -> opponent leaps clear.",
    },
    "dodge_counter_strike": {
        "title": "Low Duck Dodge & Rising Counter",
        "synchronized": True,
        "phases": ("high_incoming_swing", "low_duck_dodge", "rising_counter_strike", "recoil_finish"),
        "weapons": ("khadga_broad", "khadga_straight"),
        "summary": "Low duck/lean dodge under incoming high swing -> crisp rising counter-strike.",
    },
    "sword_clash": {
        "title": "Sword Slash vs Shield Block",
        "synchronized": False,
        "phases": ("anticipation", "strike_block", "follow_through", "recover"),
        "weapons": ("khadga_straight", "dhal"),
        "summary": "High-to-low diagonal sword cleave against braced shield block.",
    },
    "trishula_vs_shield": {
        "title": "Trishula Thrust vs Shield",
        "synchronized": False,
        "phases": ("coil", "thrust_impact", "recoil", "recover"),
        "weapons": ("trishula", "dhal"),
        "summary": "Horizontal Trishula lunge met by braced shield block.",
    },
    "trishula_vs_dodge": {
        "title": "Trishula Thrust vs Stepback Dodge",
        "synchronized": False,
        "phases": ("coil", "thrust_evade", "follow_through", "recover"),
        "weapons": ("trishula", "khadga"),
        "summary": "Explosive Trishula thrust evaded by agile backward step-hop.",
    },
    "gada_clash": {
        "title": "Dual Gada Smash Clash",
        "synchronized": False,
        "phases": ("windup", "double_slam", "shockwave", "recover"),
        "weapons": ("gada", "gada_spiked"),
        "summary": "Twin heavy two-handed overhead mace smashes colliding.",
    },
    "arrow_shot": {
        "title": "Dhanush Arrow Shot vs Shield",
        "synchronized": False,
        "phases": ("draw", "release_flight", "shield_impact", "recover"),
        "weapons": ("dhanush", "dhal"),
        "summary": "Profile recurve bow draw and glowing arrow loose against shield guard.",
    },
    "chakra_duel": {
        "title": "Sudarshana Chakra Throw vs Dodge",
        "synchronized": False,
        "phases": ("windup", "chakra_launch", "evade", "recover"),
        "weapons": ("chakra", "khadga"),
        "summary": "Spinning golden discus launch evaded by agile backward leap.",
    },
    "fist_exchange_combo": {
        "title": "Bare-Fist Combo & Counter Exchange",
        "synchronized": True,
        "unarmed": True,
        "phases": ("jab_feint", "cross_strike", "slip_counter_hook", "guard_reset"),
        "weapons": (),
        "summary": "Alternating bare-fist punch & counter exchange with martial-arts footwork and shock-ring impacts.",
    },
    "palm_shockwave_duel": {
        "title": "Celestial Open-Palm Shockwave Clash",
        "synchronized": True,
        "unarmed": True,
        "phases": ("prana_charge", "twin_palm_thrust", "shockwave_deadlock", "pushback_recover"),
        "weapons": (),
        "summary": "Celestial open-palm shockwave clash radiating golden prana rings and sandstone dust ripples.",
    },
    "malla_wrestling_clash": {
        "title": "Malla-Yuddha Bare-Hand Grapple & Shove",
        "synchronized": True,
        "unarmed": True,
        "phases": ("low_akhara_stance", "collar_tie_lock", "power_shove_break", "stance_recover"),
        "weapons": (),
        "summary": "Classic Indian Malla-Yuddha bare-hand grapple & power shove with low akhara stance and dust burst.",
    },
}


def duel_exchange_frame(style, t, w=1280, h=720, left_spec=None, right_spec=None, sc=0.36,
                        bg=None, ground=0.88, palette="dusk", camera_shake=True, boil=0, view="side",
                        canon_a=None, canon_b=None, combo_a=None, combo_b=None,
                        anime_fx=False, anime_element="agni_fire", unarmed=False):
    """Render a synchronized 2-fighter duel exchange frame (`w x h` SVG) from `DUEL_EXCHANGES`.

    Supports the 3 Round 9 synchronized duel choreographies:
      - `sword_clash_parry`    (attacker lunges -> defender parries with blazing spark lock -> pushback recoil)
      - `mace_shockwave_duel`  (heavy gada overhead smash -> ground shockwave & dust cloud -> opponent leaps clear)
      - `dodge_counter_strike` (low duck/lean dodge under incoming swing -> crisp rising counter-strike)
    as well as all 6 legacy exchanges in `DUEL_EXCHANGES` and Round 12 canon duels (`canon_a`, `canon_b`,
    `combo_a`, `combo_b`) for 100% backward compatibility.
    """
    v = _normalize_view(view)
    ex = str(style).lower().strip()
    eff_unarmed = bool(unarmed) or (ex in UNARMED_DUEL_EXCHANGES)
    if ex in UNARMED_DUEL_EXCHANGES:
        delegated = _try_delegate_fist_fight_frame(
            ex, t, w=w, h=h, left_spec=left_spec, right_spec=right_spec, sc=sc,
            bg=bg, ground=ground, palette=palette, camera_shake=camera_shake, boil=boil, view=v,
            canon_a=canon_a, canon_b=canon_b, combo_a=combo_a, combo_b=combo_b,
            anime_fx=anime_fx, anime_element=anime_element,
        )
        if delegated is not None:
            return delegated
    if ex not in _SYNC_DUEL_BUILDERS:
        return duel_frame(
            ex, t, left_spec=left_spec, right_spec=right_spec, size=(int(w), int(h)),
            sc=sc, bg=bg, ground=ground, palette=palette, camera_shake=camera_shake, boil=boil, view=v,
            canon_a=canon_a, canon_b=canon_b, combo_a=combo_a, combo_b=combo_b,
            anime_fx=anime_fx, anime_element=anime_element, unarmed=eff_unarmed,
        )

    W, H = int(w), int(h)
    res_k = min(W / 1280.0, H / 720.0)
    eff_sc = float(sc) * res_k
    gy = H * float(ground)
    u = _clamp01(t)

    l_spec = left_spec if canon_a is not None else dict(DEFAULT_HERO_SPEC)
    if canon_a is None and left_spec:
        l_spec.update(left_spec)
    r_spec = right_spec if canon_b is not None else dict(DEFAULT_RIVAL_SPEC)
    if canon_b is None and right_spec:
        r_spec.update(right_spec)

    out = _SYNC_DUEL_BUILDERS[ex](
        u, W, H, gy, res_k, eff_sc, l_spec, r_spec, view=v,
        canon_a=canon_a, canon_b=canon_b, combo_a=combo_a, combo_b=combo_b,
        unarmed=eff_unarmed,
    )
    res_l = out["res_l"]
    res_r = out["res_r"]
    clash_pt = out["clash_pt"]

    bg_svg = bg if bg is not None else combat_backdrop(W, H, gy=gy, palette=palette)
    speed_svg = ""
    if out["speed_int"] > 0.02:
        speed_svg = shots.speed_lines(
            w=W, h=H, mode=out["speed_mode"], intensity=out["speed_int"], t=u,
            cx=clash_pt[0], cy=clash_pt[1], direction=1, seed=41,
        )

    afx_back, afx_front = "", ""
    if anime_fx:
        afx_layers = _render_anime_combat_fx(
            phase=u, w=W, h=H, gy=gy, res_k=res_k,
            attacker_anchors=res_l["anchors"],
            clash_pt=clash_pt,
            ground_cx=0.5 * (res_l["anchors"]["root_x"] + res_r["anchors"]["root_x"]),
            facing=1,
            anime_element=anime_element,
        )
        afx_back = afx_layers["back_fx"]
        afx_front = afx_layers["front_fx"]

    inner = (
        bg_svg
        + speed_svg
        + afx_back
        + res_l["back_fx"] + res_r["back_fx"]
        + res_r["fig_svg"] + res_l["fig_svg"]
        + res_r["front_fx"] + res_l["front_fx"]
        + out["extra_fx"]
        + afx_front
    )
    shake = out["shake"] if camera_shake else 0.0
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=u * 12.0)
    return scene([], bg=inner, w=W, h=H, boil=boil)


def duel_frame(exchange, t, left_spec=None, right_spec=None, size=(1280, 720), sc=0.36,
               bg=None, ground=0.88, palette="dusk", camera_shake=True, boil=0, view="side",
               canon_a=None, canon_b=None, combo_a=None, combo_b=None,
               anime_fx=False, anime_element="agni_fire", unarmed=False):
    """Choreograph two fighters across synced combat exchanges in `view="side"` (default),
    `view="three_quarter"` (2.5D angled clash), or `view="front"` (heroic front showdown)
    with frame-locked clash sparks, perspective shock rings, smears, speed lines, step dust, and recoil.

    When `canon_a` / `canon_b` are provided (e.g. `canon_a="chandika", canon_b="raktabija"` or
    `canon_a="indra", canon_b="mahisha"`), renders the actual canon deities & armored asuras with
    dynamic swinging arms & weapons (`multi_arm_combat` when `combo_a`/`combo_b` is given, or
    `front_pose_engine` / weapon-preserving combat retargeting otherwise), synchronized clash flashes,
    and intact side-view armour & proportional crowns across `front`, `three_quarter`, and `side` views.
    """
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = min(W / 1280.0, H / 720.0)
    eff_sc = float(sc) * res_k
    gy = H * float(ground)
    u = _clamp01(t)

    ex = str(exchange).lower().strip()
    eff_unarmed = bool(unarmed) or (ex in UNARMED_DUEL_EXCHANGES)
    if ex in _SYNC_DUEL_BUILDERS:
        return duel_exchange_frame(
            ex, t, w=W, h=H, left_spec=left_spec, right_spec=right_spec,
            sc=sc, bg=bg, ground=ground, palette=palette, camera_shake=camera_shake, boil=boil, view=v,
            canon_a=canon_a, canon_b=canon_b, combo_a=combo_a, combo_b=combo_b,
            anime_fx=anime_fx, anime_element=anime_element, unarmed=eff_unarmed,
        )
    if ex == "sword_vs_shield":
        ex = "sword_clash"

    is_canon_duel = (canon_a is not None) or (canon_b is not None)
    l_spec = left_spec if canon_a is not None else dict(DEFAULT_HERO_SPEC)
    if canon_a is None and left_spec:
        l_spec.update(left_spec)
    r_spec = right_spec if canon_b is not None else dict(DEFAULT_RIVAL_SPEC)
    if canon_b is None and right_spec:
        r_spec.update(right_spec)

    clash_u = -1.0
    clash_col = ("#fff4d6", "#ff9e3d")
    clash_scale = 0.85
    speed_mode = "horizontal"
    speed_int = 0.0

    if v == "front":
        if is_canon_duel:
            v_l, v_r = "front", "front"
            gy_l, gy_r = gy + 6.0 * res_k, gy - 4.0 * res_k
            sc_l, sc_r = eff_sc * 0.96, eff_sc * 0.96
        else:
            v_l, v_r = "three_quarter", "front"
            gy_l, gy_r = gy + 16.0 * res_k, gy - 10.0 * res_k
            sc_l, sc_r = eff_sc * 1.06, eff_sc * 0.98
    elif v == "three_quarter":
        v_l, v_r = "three_quarter", "three_quarter"
        gy_l, gy_r = gy + 8.0 * res_k, gy - 10.0 * res_k
        sc_l, sc_r = (eff_sc * 0.98, eff_sc * 0.94) if is_canon_duel else (eff_sc * 1.03, eff_sc * 0.97)
    else:
        v_l, v_r = "side", "side"
        gy_l, gy_r = gy, gy
        sc_l, sc_r = (eff_sc * 0.98, eff_sc * 0.98) if is_canon_duel else (eff_sc, eff_sc)

    if ex == "sword_clash":
        lx, rx = (W * 0.34, W * 0.62) if v == "front" else ((W * 0.32, W * 0.66) if v == "three_quarter" else (W * 0.34, W * 0.65))
        st_l = sword_slash(u, facing=+1, weapon="khadga_straight", view=v_l)
        st_r = shield_block(u, facing=-1, shield="dhal", weapon="khadga", impact_t=0.48, view=v_r)
        clash_u = _kinematic_clash_progress(u, 0.45, 0.76) if 0.45 <= u <= 0.76 else -1.0
        clash_col = ("#fff6d2", "#e89238")
        speed_int = 0.50 * math.sin(math.pi * _kinematic_clash_progress(u, 0.34, 0.58)) if 0.34 <= u <= 0.58 else 0.0

    elif ex == "trishula_vs_shield":
        lx, rx = W * 0.31, W * 0.67
        st_l = trishula_thrust(u, facing=+1, weapon="trishula", view=v_l)
        st_r = shield_block(u, facing=-1, shield="dhal", weapon="khadga", impact_t=0.46, view=v_r)
        st_l["fx_spec"]["thrust_shockwave_u"] = -1.0
        clash_u = _kinematic_clash_progress(u, 0.44, 0.76) if 0.44 <= u <= 0.76 else -1.0
        clash_col = ("#e8f0f6", "#6f95bd")
        clash_scale = 0.92
        speed_int = 0.70 * math.sin(math.pi * _kinematic_clash_progress(u, 0.32, 0.56)) if 0.32 <= u <= 0.56 else 0.0

    elif ex == "trishula_vs_dodge":
        lx, rx = W * 0.29, W * 0.64
        st_l = trishula_thrust(u, facing=+1, weapon="trishula", view=v_l)
        st_r = dodge_stepback(u, facing=-1, weapon="khadga", dodge_t=0.44, view=v_r)
        speed_int = 0.72 * math.sin(math.pi * _kinematic_clash_progress(u, 0.32, 0.58)) if 0.32 <= u <= 0.58 else 0.0

    elif ex == "gada_clash":
        lx, rx = W * 0.33, W * 0.67
        st_l = gada_smash(u, facing=+1, weapon="gada", view=v_l)
        st_r = gada_smash(u, facing=-1, weapon="gada_spiked" if "gada_spiked" in ch.PROPS else "gada", view=v_r)
        st_r["fx_spec"]["impact_u"] = -1.0
        clash_u = _kinematic_clash_progress(u, 0.50, 0.86) if 0.50 <= u <= 0.86 else -1.0
        clash_col = ("#fff2be", "#e88428")
        clash_scale = 1.05
        speed_mode = "radial"
        speed_int = 0.65 * math.sin(math.pi * _kinematic_clash_progress(u, 0.42, 0.68)) if 0.42 <= u <= 0.68 else 0.0

    elif ex == "arrow_shot":
        lx, rx = W * 0.22, W * 0.78
        if left_spec is None:
            l_spec = dict(DEFAULT_ARCHER_SPEC)
        st_l = bow_draw_and_loose(u, facing=+1, view=v_l)
        st_r = shield_block(u, facing=-1, shield="dhal", weapon="khadga", impact_t=0.72, view=v_r)
        clash_u = _kinematic_clash_progress(u, 0.70, 0.96) if 0.70 <= u <= 0.96 else -1.0
        clash_col = ("#fff5c4", "#e89a2e")
        clash_scale = 0.82
        speed_int = 0.60 * math.sin(math.pi * _kinematic_clash_progress(u, 0.58, 0.80)) if 0.58 <= u <= 0.80 else 0.0

    elif ex == "chakra_duel":
        lx, rx = W * 0.24, W * 0.76
        if left_spec is None:
            l_spec = dict(DEFAULT_ARCHER_SPEC)
        st_l = chakra_throw(u, facing=+1, view=v_l)
        st_r = dodge_stepback(u, facing=-1, weapon="khadga", dodge_t=0.62, view=v_r)
        speed_int = 0.58 * math.sin(math.pi * _kinematic_clash_progress(u, 0.48, 0.76)) if 0.48 <= u <= 0.76 else 0.0

    else:
        raise ValueError(f"Unknown duel exchange '{exchange}'. Choose from: {sorted(DUEL_EXCHANGES.keys())}")

    if is_canon_duel:
        if isinstance(st_r, dict) and isinstance(st_r.get("fx_spec"), dict):
            st_r["fx_spec"]["shield_spark_u"] = -1.0
        if v == "front":
            lx, rx = W * 0.27, W * 0.73
        elif v == "three_quarter":
            lx, rx = W * 0.28, W * 0.72
        else:
            lx, rx = W * 0.29, W * 0.71
        # Keep divine clashes luminous & warm-crayon compliant (golden-amber lightning for Indra/Devi)
        if ex == "trishula_vs_shield" and str(canon_a or "").strip().lower() in ("indra", "chandika", "durga", "vishnu"):
            clash_col = ("#fff4cc", "#e8a838")

    if eff_unarmed:
        if canon_a is None:
            st_l = _strip_state_weapons(st_l)
        if canon_b is None:
            st_r = _strip_state_weapons(st_r)

    _apply_duel_recoil_separation(
        st_l, st_r, lx, rx, sc_l, sc_r, u, res_k=res_k, view=v,
        clash_center=0.50 if ex not in ("arrow_shot", "chakra_duel") else 0.70,
        antic_pull=15.0 if ex not in ("arrow_shot", "chakra_duel") else 8.0,
        recoil_push=26.0 if ex not in ("arrow_shot", "chakra_duel") else 14.0,
        is_canon=is_canon_duel,
    )
    res_l = render_fighter(
        st_l, lx, gy_l, sc=sc_l, fighter_spec=l_spec, uid="dl", w=W, h=H,
        include_speed_lines=False, canon_actor=canon_a, combat_combo=combo_a, unarmed=eff_unarmed,
    )
    res_r = render_fighter(
        st_r, rx, gy_r, sc=sc_r, fighter_spec=r_spec, uid="dr", w=W, h=H,
        include_speed_lines=False, canon_actor=canon_b, combat_combo=combo_b, unarmed=eff_unarmed,
    )

    if is_canon_duel:
        pt_a = res_l["anchors"]["weapon_tip"]
        pt_b = res_r["anchors"]["weapon_tip"] if ex not in ("sword_clash", "trishula_vs_shield", "arrow_shot") else (
            0.5 * (res_r["anchors"]["hand_near"][0] + res_r["anchors"]["weapon_tip"][0]),
            0.5 * (res_r["anchors"]["hand_near"][1] + res_r["anchors"]["weapon_tip"][1]),
        )
        # Lock clash point cleanly into the open corridor between both fighters' faces & weapons
        root_mid_x = 0.5 * (res_l["anchors"]["root_x"] + res_r["anchors"]["root_x"])
        cx_raw = 0.42 * (0.5 * (pt_a[0] + pt_b[0])) + 0.58 * root_mid_x
        cy_raw = 0.5 * (pt_a[1] + pt_b[1])
        lo_x = res_l["anchors"]["root_x"] + 165.0 * res_k
        hi_x = res_r["anchors"]["root_x"] - 165.0 * res_k
        if lo_x > hi_x:
            lo_x = hi_x = root_mid_x
        clash_pt = (
            _clamp(cx_raw, lo_x, hi_x),
            _clamp(cy_raw, H * 0.38, H * 0.56),
        )
        # Keep clash starburst crisp & jewel-like so neither fighter's face or armor is occluded
        clash_scale = min(clash_scale, 0.52)
        if clash_u < 0.0 and 0.38 <= u <= 0.74:
            clash_u = _clamp01((u - 0.38) / 0.36)
    elif ex in ("sword_clash", "trishula_vs_shield", "arrow_shot"):
        pt_a = res_l["anchors"]["weapon_tip"]
        pt_b = res_r["anchors"]["hand_near"]
        clash_pt = (0.5 * (pt_a[0] + pt_b[0]) if ex != "arrow_shot" else pt_b[0] - 18.0 * res_k,
                    0.5 * (pt_a[1] + pt_b[1]) if ex != "arrow_shot" else pt_b[1])
    else:
        pt_a = res_l["anchors"]["weapon_tip"]
        pt_b = res_r["anchors"]["weapon_tip"]
        clash_pt = (0.5 * (pt_a[0] + pt_b[0]), 0.5 * (pt_a[1] + pt_b[1]))

    bg_svg = bg if bg is not None else combat_backdrop(W, H, gy=gy, palette=palette)
    speed_svg = ""
    if speed_int > 0.02:
        speed_svg = shots.speed_lines(
            w=W, h=H, mode=speed_mode, intensity=speed_int, t=u,
            cx=clash_pt[0], cy=clash_pt[1], direction=1, seed=41,
        )

    impact_svg = ""
    if ex in ("sword_clash", "trishula_vs_shield", "gada_clash"):
        impact_svg += _peak_clash_smear_and_sparks(
            clash_pt, res_l["anchors"]["hand_near"], res_l["anchors"]["weapon_tip"],
            res_r["anchors"]["hand_near"], res_r["anchors"]["weapon_tip"],
            u, res_k=res_k, view=v,
            t_start=0.44 if ex != "gada_clash" else 0.46,
            t_end=0.60 if ex != "gada_clash" else 0.62,
            color=clash_col[0], accent=clash_col[1],
            include_arcs=(not eff_unarmed), seed=41,
        )
    if clash_u >= 0.0:
        impact_svg += (
            shots.impact_frame(
                w=W, h=H, cx=clash_pt[0], cy=clash_pt[1],
                t=clash_u, color=clash_col[0], accent=clash_col[1],
                scale=clash_scale * res_k, flash=(clash_u < 0.28), seed=19,
            )
            + _spark_burst(
                clash_pt[0], clash_pt[1], clash_u,
                scale=(0.86 if is_canon_duel else 1.35) * res_k, color=clash_col[0], accent=clash_col[1], seed=37,
            )
            + (_front_perspective_rings(
                clash_pt[0], clash_pt[1], clash_u,
                scale=(0.74 if is_canon_duel else 1.18) * res_k, color=clash_col[0], accent=clash_col[1], seed=43,
            ) if v in ("front", "three_quarter") else "")
        )

    shake = 0.0
    if camera_shake and 0.0 <= clash_u <= 0.40:
        shake = 16.0 * res_k * _kinematic_decay(clash_u / 0.40)

    afx_back, afx_front = "", ""
    if anime_fx:
        afx_layers = _render_anime_combat_fx(
            phase=u, w=W, h=H, gy=gy, res_k=res_k,
            attacker_anchors=res_l["anchors"],
            clash_pt=clash_pt,
            ground_cx=0.5 * (res_l["anchors"]["root_x"] + res_r["anchors"]["root_x"]),
            facing=1,
            anime_element=anime_element,
        )
        afx_back = afx_layers["back_fx"]
        afx_front = afx_layers["front_fx"]

    inner = (
        bg_svg
        + speed_svg
        + afx_back
        + res_l["back_fx"] + res_r["back_fx"]
        + res_r["fig_svg"] + res_l["fig_svg"]
        + res_r["front_fx"] + res_l["front_fx"]
        + impact_svg
        + afx_front
    )
    if shake > 0.2:
        inner = shots.camera_wrap(inner, w=W, h=H, zoom=1.04, shake=shake, t=u * 12.0)
    return scene([], bg=inner, w=W, h=H, boil=boil)


# --------------------------------------------------------------------------- PRODUCTION USAGE NOTES
USAGE_NOTES = {
    "module": "combat_motion.py",
    "version": "v49.0.0",
    "summary": (
        "Track A core melee, weapon, and two-fighter duel choreography engine with fluid martial "
        "weight-transfer & kinetic chains (anticipation coil, torso/hip counter-torque, grounded "
        "foot pivot & exact 3/4 foot grounding, damped follow-through settle, Chaikin-smoothed "
        "weapon-tip motion arcs), saree-safe stance & drape framing, and head/crown-safe FX "
        "silhouette restraint across front, 3/4 (three_quarter), and side views."
    ),
    "kinematic_upgrades": {
        "whip_lag": (
            "_whip_kinematics() drives shoulder-elbow-wrist kinetic chains with antic_snap/snap/recoil "
            "easing across all 6 core actions (sword_slash, trishula_thrust, gada_smash, "
            "bow_draw_and_loose, shield_block, chakra_throw) in front, 3/4, and side views."
        ),
        "weight_shift_and_grounding": (
            "Exact 3/4 ankle grounding (_tq_legs_ground_dy + _legs_tq ankle-X tracking), grounded "
            "front/rear foot pivots, convergent front-view two-handed gada grip, and dynamic "
            "weight-shifted ground-contact shadows."
        ),
        "saree_safe_framing": (
            "_apply_saree_safe_framing() keeps female saree combatants dignified with clean leg/drape "
            "separation during lunges (cloth_sway clamped +/-6.5 deg, moderated stride splay, "
            "flowing pallu) and prevents rigid diagonal hem shear on dhotis (+/-12.0 deg)."
        ),
        "silhouette_fx_restraint": (
            "_trim_smear_outside_head(), _chaikin_smooth(), and _restrain_fx_away_from_head() keep "
            "weapon smears, shockwaves, sparks, perspective rings, and speed lines (<=0.38) cleanly "
            "framed without ever obscuring faces or crowns."
        ),
    },
    "supported_views": ["side", "three_quarter", "front"],
    "core_moves": sorted(MOVES.keys()),
    "duel_exchanges": sorted(DUEL_EXCHANGES.keys()),
    "safety_guarantees": {
        "phase_safety": "All phase/angle/offset inputs pass through _clamp01/_clamp/_safe_float (NaN/Inf safe).",
        "palette": "100% warm grainy Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan).",
        "backward_compatibility": "100% preserved signatures and return keys across MOVES, combat_frame, duel_frame, duel_exchange_frame.",
    },
    "quick_examples": [
        "combat_frame('sword_slash', t=0.46, view='side', size=(1280, 720))",
        "combat_frame('trishula_thrust', t=0.48, view='3/4', size=(1280, 720))",
        "combat_frame('gada_smash', t=0.56, view='front', size=(1280, 720))",
        "combat_frame('shield_block', t=0.50, view='side', size=(1280, 720))",
        "duel_exchange_frame('sword_clash_parry', t=0.50, view='side')",
    ],
}
