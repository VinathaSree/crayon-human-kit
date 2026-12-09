"""
human_actions.py - Everyday, Devotional, Locomotion & Dramatic Human Movement Library for crayon_human.

Refined for kit_v27.0.0_fluid_combat_and_pose_dynamics_studio (crayon_human, anim, propslib).
Provides episode-ready human, devotional, and grounded locomotion actions with anatomical 2-bone
arm/leg IK, arm-leg counter-swing & vertical stride bob, graceful wrist-lag follow-through,
subtle breathing chest rise, expressive faces, custom devotional/everyday props & FX, and
seamless front / 3/4 / side view support:

Devotional & Mythological Actions:
  1. namaste_deep(u)      - Palms join cleanly at chest -> respectful head/torso bow -> gentle rise
  2. aarti_circle(phase)  - Glowing brass diya lamp (animated flame + warm radial light pool) in clockwise aarti arc
  3. offer_flowers(u)     - Scooping marigold/lotus petals -> arcing shower of falling petals with drift
  4. meditate_breathe(t)  - Lotus seated pose with rhythmic chest rise, peaceful mudra pulse & soft aura
  5. prostrate_pranam(u)  - Smooth kneel -> reverent forward bow -> settle

Everyday & Storytelling Actions:
  6. point_dramatic(u)    - Pull-back anticipation -> crisp extended pointing arm + leaning torso + focused gaze
  7. wave_greet(phase)    - Warm elbow-lead friendly hand wave with smiling tilt & blink
  8. pick_up_object(u)    - Knee-bend crouch -> reach down -> lift brass kalasha with weight anticipation & settle
  9. laugh_hearty(phase)  - Head tilted back, rhythmic shoulder bounce, open laughing mouth, happy arc eyes
 10. cry_wipe_tears(phase)- Hand rising to cheek, trembling shoulders, animated falling teardrop & sad brows
 11. sit_stand_chair(u)   - Smooth side/3-4 sit-down and stand-up with weight shift on carved wooden pidha/chair
 12. step_up_stairs(phase)- Climbing/stepping up onto a carved temple plinth/step with grounded foot placement

Mythological & Devotional Storytelling Actions (v9.1 / Round 9):
 13. sit_padmasana_chant(t)       - Seated lotus chanting with rhythmic breathing, gentle hand mudra sway & subtle mantra shimmer
 14. pour_abhishekam(u)           - Tilting sacred brass kalasha pot pouring a shimmering milk/water stream onto a sacred lingam/basin
 15. blow_shankha(u)              - Raising sacred conch to lips with puffed cheeks & expanding golden sound rings
 16. play_bansuri(phase)          - Graceful cross-legged/standing flute pose with gentle head sway & floating musical notes
 17. draw_sword_salute(u)         - Unsheathing Indian khadga cleanly from waist scabbard into a heroic warrior salute
 18. kneel_receive_blessing(u)    - Respectful kneel with bowed head, cupped/joined palms & descending golden blessing radiance

Clean API:
    from human_actions import ACTIONS, action_frame
    svg = action_frame("aarti_circle", t=0.25, figure_kwargs=dict(gender="female", view="3/4"), w=1080, h=1440)
"""
import functools
import inspect
import math
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import anim
import crayon_human as ch
from crayon_human import Arm, Figure, OUT, GOLD, GOLD_D, RED, scene


# --------------------------------------------------------------------------- view & math helpers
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
    return a + (b - a) * u


def _smoothstep(u):
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _norm_view(view):
    if view is None:
        return "front"
    v = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile"):
        return "side"
    return "front"


def _arm_ik_front(side, tx, ty, sw=140.0, ul=200.0, fl=198.0, dy=0.0, prefer="down"):
    """Anatomical 2-bone arm IK for front & 3/4 views matching crayon_human.Arm.joints(sw).
    Evaluates both IK branches and picks the natural solution:
      prefer='down' -> elbow hangs naturally lower (larger ey) and outward
      prefer='out'  -> elbow flares outward (larger outward ex)
    Returns (upper_deg, fore_deg) in Arm's outward-positive angle convention."""
    sd = -1.0 if side == "L" else 1.0
    sx = 540.0 + sd * sw
    sy = 985.0 + dy
    dx = (tx - sx) * sd  # positive = outward from body
    dy_v = ty - sy       # positive = downward
    d = math.hypot(dx, dy_v)
    d = max(abs(ul - fl) + 6.0, min(ul + fl - 2.0, d))
    cos_a = max(-1.0, min(1.0, (ul * ul + d * d - fl * fl) / (2.0 * ul * d)))
    alpha = math.acos(cos_a)
    phi = math.atan2(dx, dy_v)

    cands = []
    for th in (phi + alpha, phi - alpha):
        ex = sx + sd * ul * math.sin(th)
        ey = sy + ul * math.cos(th)
        fore = math.atan2((tx - ex) * sd, ty - ey)
        out_x = (ex - sx) * sd
        cands.append((th, fore, ey, out_x))

    if prefer == "out":
        best = max(cands, key=lambda c: c[3] + 0.25 * c[2])
    else:
        # Natural human arm: prefer lower elbow (larger ey) with outward tie-breaker
        # and strong penalty against elbows crossing deep inside the torso
        best = max(
            cands,
            key=lambda c: c[2] + 0.35 * c[3] - 2.5 * max(0.0, -c[3] - 55.0),
        )
    return round(math.degrees(best[0]), 2), round(math.degrees(best[1]), 2)


def _arm_ik_side(side, tx, ty, facing=1, ul=200.0, fl=198.0, dy=0.0, is_far=False):
    """2-bone arm IK for side view matching crayon_human.Figure._arms_side() (non-profile mode).
    Elbow flexes naturally forward (f_ang >= u_ang + 6 deg).
    Returns (upper_deg, fore_deg) ready for Arm(side, upper, fore)."""
    sd = -1.0 if side == "L" else 1.0
    fd = 1.0 if facing >= 0 else -1.0
    sx = 540.0 + (fd * 14.0 if is_far else -fd * 14.0)
    sy = 982.0 + dy
    dx_f = (tx - sx) * fd  # positive = forward in facing direction
    dy_v = ty - sy         # positive = downward
    d = math.hypot(dx_f, dy_v)
    d = max(abs(ul - fl) + 6.0, min(ul + fl - 2.0, d))
    cos_a = max(-1.0, min(1.0, (ul * ul + d * d - fl * fl) / (2.0 * ul * d)))
    alpha = math.acos(cos_a)
    phi = math.atan2(dx_f, dy_v)
    # Elbow bends back/down so forearm swings forward/upward naturally (f_ang >= u_ang)
    u_ang = math.degrees(phi - alpha)
    ex = sx + fd * ul * math.sin(math.radians(u_ang))
    ey = sy + ul * math.cos(math.radians(u_ang))
    f_ang = math.degrees(math.atan2((tx - ex) * fd, ty - ey))
    while f_ang < u_ang - 180.0:
        f_ang += 360.0
    if f_ang < u_ang + 6.0:
        f_ang = u_ang + 6.0
    sign = sd * fd
    return round(u_ang / sign, 2), round(f_ang / sign, 2)


def _side_arm(side, u_fwd, f_fwd, facing=1, **kw):
    """Create an Arm for side view using intuitive forward-positive degrees (0=down, +90=forward, +180=up)."""
    sd = -1.0 if side == "L" else 1.0
    fd = 1.0 if facing >= 0 else -1.0
    sign = sd * fd
    f_eff = max(u_fwd + 6.0, f_fwd)
    return Arm(side, round(u_fwd / sign, 2), round(f_eff / sign, 2), **kw)


def _wrist_pos(arm, view="front", facing=1, sw=140.0):
    """Compute exact wrist (wx, wy) and elbow (ex, ey) in Figure design space matching crayon_human rendering."""
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    if v == "side":
        is_far = (arm.sd == fd) or arm.back
        sx = 540.0 + (fd * 14.0 if is_far else -fd * 14.0)
        sy = 982.0 + arm.dy
        u_ang = (arm.sd * arm.upper) * fd
        f_ang = max(u_ang + 6.0, (arm.sd * arm.fore) * fd)
        ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
        ey = sy + arm.ul * math.cos(math.radians(u_ang))
        wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
        wy = ey + arm.fl * math.cos(math.radians(f_ang))
        return (wx, wy), (ex, ey)
    if v == "three_quarter":
        is_far = (arm.sd == fd) or arm.back
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        _, E, W = arm.joints(sw_a)
        return W, E
    _, E, W = arm.joints(sw - 8.0 if sw != 148.0 else 140.0)
    return W, E


def _design_to_world(dx, dy, fig_x, fig_y, sc, px, py, lean=0.0, sx=1.0, sy=1.0):
    """Transform a point (dx, dy) from Figure design space into canvas world coordinates,
    including Figure.place(fig_x, fig_y, sc) and ground-pivoted lean + squash-and-stretch."""
    wx = fig_x + (dx - 540.0) * sc
    wy = fig_y + (dy - 745.0) * sc
    rx = (wx - px) * sx
    ry = (wy - py) * sy
    if abs(lean) >= 0.05:
        rad = math.radians(lean)
        c, s = math.cos(rad), math.sin(rad)
        rx, ry = rx * c - ry * s, rx * s + ry * c
    return px + rx, py + ry


def _sw_for(figure_kwargs):
    fk = figure_kwargs or {}
    gender = fk.get("gender", "male")
    raw_build = fk.get("build", 1.0)
    if isinstance(raw_build, bool):
        build = 1.0
    else:
        try:
            fb = float(raw_build)
            build = fb if (math.isfinite(fb) and fb > 0.0) else 1.0
        except (TypeError, ValueError):
            build = 1.0
    return (126.0 if gender == "female" else 148.0) * build


_UID_CLEAN_RE = re.compile(r"[^A-Za-z0-9_-]+")


def _sanitize_svg_uid(uid, default="ha"):
    """Return a clean, XML-safe SVG ID prefix with zero whitespace or invalid characters."""
    cleaned = _UID_CLEAN_RE.sub("_", str(uid or "").strip()).strip("_")
    if not cleaned:
        return default
    if not cleaned[0].isalpha():
        cleaned = f"{default}_{cleaned}"
    return cleaned


def _devotional_breath(u, cycles=1.0, phase_offset=0.0, chest_amp=3.4, shoulder_amp=4.0, sq_amp=0.012):
    """Compute subtle organic breathing chest rise for devotional poses.
    Returns (breath_01, chest_bob_dy, shoulder_dy, breath_sq)."""
    b = 0.5 - 0.5 * math.cos(2.0 * math.pi * (float(u) * cycles + phase_offset))
    chest_bob_dy = -chest_amp * b
    shoulder_dy = -shoulder_amp * b
    breath_sq = sq_amp * (b - 0.45)
    return b, chest_bob_dy, shoulder_dy, breath_sq


def _apply_wrist_lag_front(u_deg, f_deg, vel, lag_deg=9.0):
    """Apply graceful forearm/wrist-lag follow-through in front & 3/4 outward-positive convention."""
    return round(float(u_deg), 2), round(float(f_deg) - float(lag_deg) * float(vel), 2)


def _apply_wrist_lag_side(side, u_deg, f_deg, vel, facing=1, lag_deg=9.0):
    """Apply graceful forearm/wrist-lag follow-through in side-view Arm convention while
    preserving natural forward elbow flexion (f_fwd >= u_fwd + 6 deg)."""
    sd = -1.0 if side == "L" else 1.0
    fd = 1.0 if facing >= 0 else -1.0
    sign = sd * fd
    u_fwd = float(u_deg) * sign
    f_fwd = float(f_deg) * sign - float(lag_deg) * float(vel)
    if f_fwd < u_fwd + 6.0:
        f_fwd = u_fwd + 6.0
    return round(u_fwd / sign, 2), round(f_fwd / sign, 2)



# --------------------------------------------------------------------------- custom devotional & everyday SVG props/FX
def _svg_brass_diya_thali(cx, cy, sc, phase, flame_lag_x=0.0, uid="diya"):
    """Ornate hammered brass aarti thali & glowing diya with animated flickering flame + warm radial light pool."""
    flick1 = math.sin(2.0 * math.pi * phase * 3.0)
    flick2 = math.cos(2.0 * math.pi * phase * 5.0 + 0.7)
    tip_dx = (flame_lag_x * 16.0 + 4.5 * flick1) * sc
    flame_h = (68.0 + 8.0 * flick2) * sc
    glow_r = (280.0 + 24.0 * flick1) * sc
    core_r = (122.0 + 10.0 * flick2) * sc
    fx = cx
    fy = cy - 46.0 * sc

    defs = (
        f'<radialGradient id="{uid}_pool" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fff8d6" stop-opacity=".75"/>'
        f'<stop offset=".26" stop-color="#ffd25a" stop-opacity=".48"/>'
        f'<stop offset=".60" stop-color="#ff962e" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{uid}_core" cx="50%" cy="55%" r="50%">'
        f'<stop offset="0" stop-color="#fffaf0" stop-opacity=".95"/>'
        f'<stop offset=".45" stop-color="#ffe57f" stop-opacity=".68"/>'
        f'<stop offset="1" stop-color="#ff8c1a" stop-opacity="0"/></radialGradient>'
    )
    pool = (
        f'<circle cx="{fx:.1f}" cy="{fy - flame_h * 0.35:.1f}" r="{glow_r:.1f}" fill="url(#{uid}_pool)" stroke="none"/>'
        f'<circle cx="{fx:.1f}" cy="{fy - flame_h * 0.35:.1f}" r="{core_r:.1f}" fill="url(#{uid}_core)" stroke="none"/>'
    )
    rays = ""
    for k in range(8):
        ang = k * math.pi / 4.0 + phase * math.pi * 0.5
        r0 = 42.0 * sc
        r1 = (80.0 + 15.0 * math.sin(phase * 6.0 * math.pi + k)) * sc
        x0, y0 = fx + math.cos(ang) * r0, fy - flame_h * 0.35 + math.sin(ang) * r0
        x1, y1 = fx + math.cos(ang) * r1, fy - flame_h * 0.35 + math.sin(ang) * r1
        rays += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#ffe89e" stroke-width="{3.4 * sc:.1f}" stroke-linecap="round" opacity=".56"/>'

    s = sc
    thali = (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        '<ellipse cx="0" cy="4" rx="48" ry="11" fill="#221638" opacity=".24" stroke="none"/>'
        '<ellipse cx="0" cy="-6" rx="84" ry="18" fill="#c28b2c" stroke-width="6.5"/>'
        '<ellipse cx="0" cy="-11" rx="80" ry="15" fill="#ebb94e" stroke-width="5.5"/>'
        '<ellipse cx="0" cy="-12" rx="62" ry="10" fill="#f7d67e" stroke="none"/>'
        '<path d="M-64 -10 Q-20 -2 40 -7" fill="none" stroke="#fff6d1" stroke-width="4" opacity=".82"/>'
        '<circle cx="-46" cy="-15" r="8.5" fill="#d93829" stroke-width="3.5"/>'
        '<circle cx="-48" cy="-17" r="2.6" fill="#ff9e8a" stroke="none"/>'
        '<circle cx="44" cy="-14" r="9.5" fill="#f28c18" stroke-width="3.5"/>'
        '<circle cx="44" cy="-14" r="4.5" fill="#ffd24c" stroke="none"/>'
        '<circle cx="28" cy="-9" r="6" fill="#e85a82" stroke-width="3"/>'
        '<path d="M-36 -26 Q-34 -4 0 -4 Q34 -4 38 -26 Q20 -36 0 -36 Q-22 -36 -36 -26 Z" fill="#c98e2a" stroke-width="6"/>'
        '<path d="M-32 -26 Q0 -14 34 -26 Q22 -14 0 -10 Q-22 -14 -32 -26 Z" fill="#9a6414" opacity=".52" stroke="none"/>'
        '<ellipse cx="0" cy="-27" rx="34" ry="10" fill="#f3c556" stroke-width="5"/>'
        '<ellipse cx="0" cy="-27" rx="24" ry="6.5" fill="#e08b22" stroke="none"/>'
        '<path d="M-24 -20 Q-6 -12 18 -18" fill="none" stroke="#fff4c4" stroke-width="4" opacity=".85"/>'
        '<path d="M0 -28 Q2 -38 0 -46" fill="none" stroke="#4a2e16" stroke-width="5"/>'
        '</g>'
    )
    fw = 23.0 * sc
    flame = (
        f'<path d="M{fx:.1f} {fy + 4*sc:.1f} '
        f'C{fx - fw*1.15:.1f} {fy - flame_h*0.28:.1f} {fx - fw*0.72 + tip_dx*0.5:.1f} {fy - flame_h*0.76:.1f} {fx + tip_dx:.1f} {fy - flame_h:.1f} '
        f'C{fx + fw*0.72 + tip_dx*0.5:.1f} {fy - flame_h*0.76:.1f} {fx + fw*1.15:.1f} {fy - flame_h*0.28:.1f} {fx:.1f} {fy + 4*sc:.1f} Z" '
        f'fill="#ff881a" stroke="#d94e14" stroke-width="{2.8*sc:.1f}" opacity=".95"/>'
        f'<path d="M{fx:.1f} {fy + 1*sc:.1f} '
        f'C{fx - fw*0.72:.1f} {fy - flame_h*0.25:.1f} {fx - fw*0.44 + tip_dx*0.45:.1f} {fy - flame_h*0.64:.1f} {fx + tip_dx*0.78:.1f} {fy - flame_h*0.80:.1f} '
        f'C{fx + fw*0.44 + tip_dx*0.45:.1f} {fy - flame_h*0.64:.1f} {fx + fw*0.72:.1f} {fy - flame_h*0.25:.1f} {fx:.1f} {fy + 1*sc:.1f} Z" '
        f'fill="#ffd84a" stroke="none"/>'
        f'<path d="M{fx:.1f} {fy - 2*sc:.1f} '
        f'C{fx - fw*0.36:.1f} {fy - flame_h*0.20:.1f} {fx - fw*0.22 + tip_dx*0.25:.1f} {fy - flame_h*0.44:.1f} {fx + tip_dx*0.4:.1f} {fy - flame_h*0.54:.1f} '
        f'C{fx + fw*0.22 + tip_dx*0.25:.1f} {fy - flame_h*0.44:.1f} {fx + fw*0.36:.1f} {fy - flame_h*0.20:.1f} {fx:.1f} {fy - 2*sc:.1f} Z" '
        f'fill="#fffdf0" stroke="none"/>'
    )
    return defs, thali + pool + rays + flame


def _svg_flower_cluster(cx, cy, sc):
    """Generous cupped handful of vibrant marigold & pink lotus blooms."""
    s = sc * 1.18
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        '<ellipse cx="0" cy="6" rx="52" ry="22" fill="#e06f10" stroke-width="5.5"/>'
        '<circle cx="-28" cy="-8" r="18" fill="#e9a142" stroke-width="4.5"/>'
        '<circle cx="-28" cy="-8" r="9" fill="#ffe05c" stroke="none"/>'
        '<circle cx="26" cy="-10" r="17" fill="#e99542" stroke-width="4.5"/>'
        '<circle cx="26" cy="-10" r="8" fill="#ffe266" stroke="none"/>'
        '<path d="M0 -42 Q18 -24 14 -4 Q0 6 -14 -4 Q-18 -24 0 -42 Z" fill="#e84b82" stroke-width="4.8"/>'
        '<path d="M-30 -26 Q-10 -20 -4 -2 Q-18 8 -30 -26 Z" fill="#f578a4" stroke-width="4.2"/>'
        '<path d="M30 -26 Q10 -20 4 -2 Q18 8 30 -26 Z" fill="#f578a4" stroke-width="4.2"/>'
        '<circle cx="0" cy="-14" r="6.5" fill="#ffe46b" stroke="none"/>'
        '</g>'
    )


def _svg_petal_shower(ox, oy, u_toss, sc, facing=1, view="front"):
    """Arcing shower of 22 lush marigold & lotus petals with sinusoidal air-drift & golden sparkles."""
    if u_toss <= 0.0:
        return ""
    fd = 1.0 if facing >= 0 else -1.0
    v = _norm_view(view)
    out = []
    colors = ("#e99942", "#f5a618", "#e84b82", "#ff9e1c", "#f478a4", "#ffc824")
    for i in range(22):
        delay = (i % 6) * 0.025
        tau = max(0.0, u_toss - delay)
        if tau <= 0.0:
            continue
        spread = ((i * 37 % 21) - 10.0) / 10.0  # -1..1
        if v == "side":
            vx = fd * (185.0 + 165.0 * (0.5 + 0.5 * spread))
        elif v == "three_quarter":
            vx = fd * (115.0 + 195.0 * spread)
        else:
            vx = 340.0 * spread
        vy0 = -(380.0 + 150.0 * math.sin(i * 1.7 + 0.6))
        grav = 720.0
        flutter = 36.0 * math.sin(tau * 10.5 + i * 1.6) * min(1.0, tau * 2.4)
        px = ox + (vx * tau + flutter) * sc
        py = oy + (vy0 * tau + 0.5 * grav * tau * tau) * sc
        rot = (i * 43.0 + tau * (220.0 if i % 2 == 0 else -195.0)) % 360.0
        col = colors[i % len(colors)]
        hi = "#fff5c2" if col in ("#e99942", "#f5a618", "#ff9e1c", "#ffc824") else "#ffd6e8"
        op = max(0.0, min(1.0, 1.40 - tau * 0.85))
        sz = (23.0 + (i % 3) * 5.5) * sc
        out.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot:.1f})" opacity="{op:.2f}">'
            f'<path d="M0 {-sz:.1f} Q{sz*0.82:.1f} {-sz*0.16:.1f} 0 {sz*0.95:.1f} Q{-sz*0.82:.1f} {-sz*0.16:.1f} 0 {-sz:.1f} Z" '
            f'fill="{col}" stroke="{OUT}" stroke-width="{4.0*sc:.1f}"/>'
            f'<path d="M{-sz*0.18:.1f} {-sz*0.48:.1f} Q0 0 {-sz*0.08:.1f} {sz*0.45:.1f}" fill="none" stroke="{hi}" stroke-width="{3.0*sc:.1f}" opacity=".82"/>'
            f'</g>'
        )
        if i % 3 == 0:
            sx = px + 22.0 * sc * math.cos(i + tau * 6.0)
            sy = py - 18.0 * sc * math.sin(i + tau * 6.0)
            r_sp = (8.5 + 3.5 * math.sin(tau * 14.0 + i)) * sc
            out.append(
                f'<path d="M{sx:.1f} {sy-r_sp:.1f} Q{sx:.1f} {sy:.1f} {sx+r_sp:.1f} {sy:.1f} '
                f'Q{sx:.1f} {sy:.1f} {sx:.1f} {sy+r_sp:.1f} Q{sx:.1f} {sy:.1f} {sx-r_sp:.1f} {sy:.1f} '
                f'Q{sx:.1f} {sy:.1f} {sx:.1f} {sy-r_sp:.1f} Z" fill="#fff099" stroke="#d98b16" stroke-width="{1.5*sc:.1f}" opacity="{op*0.9:.2f}"/>'
            )
    return "".join(out)


def _svg_meditation_aura(cx, cy, t, sc, uid="med"):
    """Soft pulsing golden-saffron & lotus meditation aura + drifting prana motes."""
    breath = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 4.0)
    r_outer = (340.0 + 38.0 * breath) * sc
    r_mid = (218.0 + 24.0 * breath) * sc
    r_halo = (138.0 + 11.0 * breath) * sc
    defs = (
        f'<radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fff8d6" stop-opacity="{0.58 + 0.14*breath:.2f}"/>'
        f'<stop offset=".42" stop-color="#ffd56b" stop-opacity="{0.36 + 0.10*breath:.2f}"/>'
        f'<stop offset=".78" stop-color="#f59e42" stop-opacity="{0.15 + 0.06*breath:.2f}"/>'
        f'<stop offset="1" stop-color="#f59e42" stop-opacity="0"/></radialGradient>'
    )
    petals = []
    for k in range(12):
        ang = k * 30.0 + t * 5.0
        petals.append(
            f'<ellipse cx="0" cy="{-r_halo*0.88:.1f}" rx="{r_halo*0.18:.1f}" ry="{r_halo*0.36:.1f}" '
            f'fill="#ffe89c" fill-opacity="{0.24 + 0.10*breath:.2f}" stroke="#e0b44a" stroke-width="{2.2*sc:.1f}" '
            f'stroke-opacity="{0.38 + 0.12*breath:.2f}" transform="rotate({ang:.1f})"/>'
        )
    motes = []
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0) + t * 0.45
        rm = (188.0 + 48.0 * math.sin(t * 1.1 + k * 1.3)) * sc
        mx = cx + math.cos(ang) * rm
        my = cy + math.sin(ang) * rm * 0.85 - ((t * 18.0 + k * 35.0) % 90.0) * sc
        mr = (5.0 + 2.2 * math.sin(t * 2.5 + k)) * sc
        motes.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="#fff6cc" opacity="{0.48 + 0.35*breath:.2f}" stroke="none"/>')

    bg_fx = (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_outer:.1f}" fill="url(#{uid}_aura)" stroke="none"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_mid:.1f}" fill="none" stroke="#f0c259" stroke-width="{3.0*sc:.1f}" stroke-dasharray="{12*sc:.1f} {10*sc:.1f}" opacity="{0.32 + 0.14*breath:.2f}"/>'
        f'<g transform="translate({cx:.1f} {cy - 45*sc:.1f})">{"".join(petals)}</g>'
        + "".join(motes)
    )
    return defs, bg_fx


def _svg_brass_kalasha(cx, cy, sc, grounded=True):
    """Ornate hammered brass kalasha / water pot with red/gold sacred waist band."""
    s = sc
    shadow = '<ellipse cx="0" cy="48" rx="56" ry="12" fill="#2b2142" opacity=".22" stroke="none"/>' if grounded else ''
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        + shadow +
        '<path d="M-32 -34 C-66 -12 -64 38 -28 46 L28 46 C64 38 66 -12 32 -34 Z" fill="#d99a2e" stroke-width="7"/>'
        '<path d="M12 -32 C54 -10 56 34 24 42 L4 42 C26 24 26 -8 12 -32 Z" fill="#a86d16" opacity=".46" stroke="none"/>'
        '<path d="M-38 -14 Q-44 12 -24 32" fill="none" stroke="#fff0b8" stroke-width="7.5" opacity=".76"/>'
        '<path d="M-54 6 Q0 20 54 6" fill="none" stroke="#d93829" stroke-width="9"/>'
        '<path d="M-50 6 Q0 18 50 6" fill="none" stroke="#ffe27a" stroke-width="3.5" stroke-dasharray="6 8"/>'
        '<path d="M-28 -34 Q-20 -46 -32 -58 L32 -58 Q20 -46 28 -34 Z" fill="#e8b243" stroke-width="6.5"/>'
        '<ellipse cx="0" cy="-58" rx="34" ry="9" fill="#f7d478" stroke-width="5.5"/>'
        '<ellipse cx="0" cy="-58" rx="22" ry="5" fill="#9a6414" stroke="none"/>'
        '</g>'
    )


def _svg_wooden_chair(seat_x, ground_y, sc, facing=1, view="side"):
    """Warm carved Indian teak wooden chair / pidha-asana drawn behind the character."""
    fd = 1.0 if facing >= 0 else -1.0
    s = sc
    seat_y = ground_y - 318.0 * s
    back_x = seat_x - fd * 96.0 * s
    front_x = seat_x + fd * 92.0 * s
    if _norm_view(view) == "front":
        return (
            f'<g stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
            f'<ellipse cx="{seat_x:.1f}" cy="{ground_y + 10*s:.1f}" rx="{165*s:.1f}" ry="{18*s:.1f}" fill="#2b2142" opacity=".18" stroke="none"/>'
            f'<rect x="{seat_x - 140*s:.1f}" y="{seat_y - 250*s:.1f}" width="{280*s:.1f}" height="{255*s:.1f}" rx="{18*s:.1f}" fill="#8a5228" stroke-width="{7*s:.1f}"/>'
            f'<rect x="{seat_x - 116*s:.1f}" y="{seat_y - 226*s:.1f}" width="{232*s:.1f}" height="{200*s:.1f}" rx="{12*s:.1f}" fill="#a66734" stroke-width="{5*s:.1f}"/>'
            f'<rect x="{seat_x - 155*s:.1f}" y="{seat_y:.1f}" width="{310*s:.1f}" height="{32*s:.1f}" rx="{10*s:.1f}" fill="#b8743b" stroke-width="{7*s:.1f}"/>'
            f'<rect x="{seat_x - 132*s:.1f}" y="{seat_y + 30*s:.1f}" width="{26*s:.1f}" height="{ground_y - seat_y - 24*s:.1f}" rx="{6*s:.1f}" fill="#7c4720" stroke-width="{6*s:.1f}"/>'
            f'<rect x="{seat_x + 106*s:.1f}" y="{seat_y + 30*s:.1f}" width="{26*s:.1f}" height="{ground_y - seat_y - 24*s:.1f}" rx="{6*s:.1f}" fill="#7c4720" stroke-width="{6*s:.1f}"/>'
            f'</g>'
        )
    leg_h = ground_y - seat_y - 18.0 * s
    return (
        f'<g stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        f'<ellipse cx="{seat_x:.1f}" cy="{ground_y + 8*s:.1f}" rx="{135*s:.1f}" ry="{16*s:.1f}" fill="#2b2142" opacity=".18" stroke="none"/>'
        f'<rect x="{back_x + fd*18*s - 12*s:.1f}" y="{seat_y + 20*s:.1f}" width="{24*s:.1f}" height="{leg_h:.1f}" rx="{6*s:.1f}" fill="#6e3e1c" stroke-width="{5.5*s:.1f}"/>'
        f'<rect x="{front_x - fd*18*s - 12*s:.1f}" y="{seat_y + 20*s:.1f}" width="{24*s:.1f}" height="{leg_h:.1f}" rx="{6*s:.1f}" fill="#6e3e1c" stroke-width="{5.5*s:.1f}"/>'
        f'<rect x="{back_x - 16*s:.1f}" y="{seat_y - 285*s:.1f}" width="{32*s:.1f}" height="{295*s:.1f}" rx="{10*s:.1f}" fill="#9c5e2d" stroke-width="{7*s:.1f}"/>'
        f'<circle cx="{back_x:.1f}" cy="{seat_y - 294*s:.1f}" r="{18*s:.1f}" fill="#e0b44a" stroke-width="{5.5*s:.1f}"/>'
        f'<line x1="{back_x:.1f}" y1="{ground_y - 95*s:.1f}" x2="{front_x:.1f}" y2="{ground_y - 95*s:.1f}" stroke="#7c4720" stroke-width="{16*s:.1f}"/>'
        f'<rect x="{min(back_x, front_x) - 18*s:.1f}" y="{seat_y - 14*s:.1f}" width="{abs(front_x - back_x) + 36*s:.1f}" height="{22*s:.1f}" rx="{10*s:.1f}" fill="#c94632" stroke-width="{5.5*s:.1f}"/>'
        f'<rect x="{min(back_x, front_x) - 22*s:.1f}" y="{seat_y:.1f}" width="{abs(front_x - back_x) + 44*s:.1f}" height="{32*s:.1f}" rx="{9*s:.1f}" fill="#b8743b" stroke-width="{7*s:.1f}"/>'
        f'<line x1="{min(back_x, front_x) - 8*s:.1f}" y1="{seat_y + 9*s:.1f}" x2="{max(back_x, front_x) + 8*s:.1f}" y2="{seat_y + 9*s:.1f}" stroke="#e3a86b" stroke-width="{4.5*s:.1f}" opacity=".75"/>'
        f'<rect x="{back_x - 14*s:.1f}" y="{seat_y + 24*s:.1f}" width="{28*s:.1f}" height="{leg_h:.1f}" rx="{6*s:.1f}" fill="#8c5328" stroke-width="{6.5*s:.1f}"/>'
        f'<rect x="{front_x - 14*s:.1f}" y="{seat_y + 24*s:.1f}" width="{28*s:.1f}" height="{leg_h:.1f}" rx="{6*s:.1f}" fill="#8c5328" stroke-width="{6.5*s:.1f}"/>'
        f'</g>'
    )


def _svg_temple_steps(cx, ground_y, sc, facing=1, w=1080):
    """Carved sandstone temple plinth & two steps for step_up_stairs."""
    fd = 1.0 if facing >= 0 else -1.0
    s = sc
    step_h = 108.0 * s
    x_step1 = cx + fd * 12.0 * s
    x_step2 = cx + fd * 175.0 * s
    if fd > 0:
        r1 = f'<rect x="{x_step1:.1f}" y="{ground_y - step_h:.1f}" width="{w - x_step1 + 20:.1f}" height="{step_h + 12*s:.1f}" fill="#d8be96" stroke="{OUT}" stroke-width="{6.5*s:.1f}"/>'
        r2 = f'<rect x="{x_step2:.1f}" y="{ground_y - 2*step_h:.1f}" width="{w - x_step2 + 20:.1f}" height="{step_h + 6*s:.1f}" fill="#cfb184" stroke="{OUT}" stroke-width="{6.5*s:.1f}"/>'
        lip1 = f'<line x1="{x_step1 + 6*s:.1f}" y1="{ground_y - step_h + 8*s:.1f}" x2="{w:.1f}" y2="{ground_y - step_h + 8*s:.1f}" stroke="#f2e2c4" stroke-width="{5*s:.1f}" opacity=".75"/>'
        lip2 = f'<line x1="{x_step2 + 6*s:.1f}" y1="{ground_y - 2*step_h + 8*s:.1f}" x2="{w:.1f}" y2="{ground_y - 2*step_h + 8*s:.1f}" stroke="#f2e2c4" stroke-width="{5*s:.1f}" opacity=".75"/>'
        carve = (
            f'<path d="M{x_step1 + 28*s:.1f} {ground_y - step_h*0.48:.1f} q{22*s:.1f} {-16*s:.1f} {44*s:.1f} 0 q{22*s:.1f} {16*s:.1f} {44*s:.1f} 0" '
            f'fill="none" stroke="#9e7f52" stroke-width="{4.5*s:.1f}" opacity=".65"/>'
        )
    else:
        r1 = f'<rect x="-20" y="{ground_y - step_h:.1f}" width="{x_step1 + 20:.1f}" height="{step_h + 12*s:.1f}" fill="#d8be96" stroke="{OUT}" stroke-width="{6.5*s:.1f}"/>'
        r2 = f'<rect x="-20" y="{ground_y - 2*step_h:.1f}" width="{x_step2 + 20:.1f}" height="{step_h + 6*s:.1f}" fill="#cfb184" stroke="{OUT}" stroke-width="{6.5*s:.1f}"/>'
        lip1 = f'<line x1="0" y1="{ground_y - step_h + 8*s:.1f}" x2="{x_step1 - 6*s:.1f}" y2="{ground_y - step_h + 8*s:.1f}" stroke="#f2e2c4" stroke-width="{5*s:.1f}" opacity=".75"/>'
        lip2 = f'<line x1="0" y1="{ground_y - 2*step_h + 8*s:.1f}" x2="{x_step2 - 6*s:.1f}" y2="{ground_y - 2*step_h + 8*s:.1f}" stroke="#f2e2c4" stroke-width="{5*s:.1f}" opacity=".75"/>'
        carve = ""
    ground_line = f'<line x1="0" y1="{ground_y + 10*s:.1f}" x2="{w}" y2="{ground_y + 10*s:.1f}" stroke="#a88c62" stroke-width="{5*s:.1f}" opacity=".55"/>'
    return ground_line + r2 + lip2 + r1 + lip1 + carve


def _svg_teardrops(eye_l, eye_r, phase, sc, facing=1, view="front"):
    """Animated luminous teardrops rolling down the cheeks and detaching into falling droplets."""
    p1 = phase % 1.0
    p2 = (phase + 0.45) % 1.0
    fd = 1.0 if facing >= 0 else -1.0
    v = _norm_view(view)
    out = []

    sources = [(eye_l, p1)] if v == "side" else [(eye_l, p1), (eye_r, p2)]
    for idx, ((ex, ey), p) in enumerate(sources):
        # Glistening tear well along lower eyelid
        out.append(f'<ellipse cx="{ex:.1f}" cy="{ey + 5*sc:.1f}" rx="{14*sc:.1f}" ry="{5.5*sc:.1f}" fill="#9cc4e2" opacity=".78" stroke="none"/>')
        # Main falling teardrop
        drop_y = ey + (14.0 + 230.0 * (p ** 1.38)) * sc
        drift_x = (math.sin(p * 6.0 + idx) * 5.0 + (fd * 8.0 if v != "front" else (-6.0 if idx == 0 else 6.0))) * sc
        drop_x = ex + drift_x
        r = (14.5 - 3.0 * p) * sc
        op = max(0.0, min(0.98, 1.25 - p * 0.85))
        out.append(
            f'<g opacity="{op:.2f}">'
            f'<path d="M{drop_x:.1f} {drop_y - r*1.75:.1f} '
            f'Q{drop_x + r*1.08:.1f} {drop_y + r*0.18:.1f} {drop_x:.1f} {drop_y + r*1.18:.1f} '
            f'Q{drop_x - r*1.08:.1f} {drop_y + r*0.18:.1f} {drop_x:.1f} {drop_y - r*1.75:.1f} Z" '
            f'fill="#88b8dc" stroke="#3b5c7a" stroke-width="{3.2*sc:.1f}"/>'
            f'<ellipse cx="{drop_x - r*0.28:.1f}" cy="{drop_y + r*0.12:.1f}" rx="{r*0.28:.1f}" ry="{r*0.46:.1f}" fill="#fffaf0" stroke="none" opacity=".92"/>'
            f'</g>'
        )
    return "".join(out)


def _svg_point_emphasis(tip_x, tip_y, intensity, sc, facing=1):
    """Dramatic anime/folk-art emphasis burst lines radiating from the pointing hand."""
    if intensity <= 0.05:
        return ""
    fd = 1.0 if facing >= 0 else -1.0
    out = []
    for ang_deg, r0, r1 in ((-32, 26, 76), (-10, 32, 96), (11, 32, 92), (32, 26, 74)):
        rad = math.radians(ang_deg)
        x0 = tip_x + fd * math.cos(rad) * r0 * sc
        y0 = tip_y + math.sin(rad) * r0 * sc
        x1 = tip_x + fd * math.cos(rad) * r1 * sc
        y1 = tip_y + math.sin(rad) * r1 * sc
        out.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="#d94426" stroke-width="{6.2*sc:.1f}" stroke-linecap="round" opacity="{0.86*intensity:.2f}"/>'
        )
    return "".join(out)


def _svg_laugh_lines(hx, hy, phase, sc):
    """Joyful curved comic mirth accents dancing near the temples during laugh_hearty."""
    pulse = 0.55 + 0.45 * abs(math.sin(2.0 * math.pi * phase * 3.0))
    out = []
    for sd in (-1, 1):
        bx = hx + sd * 142.0 * sc
        by = hy - 38.0 * sc
        for dy_o, L in ((-24, 38), (4, 48), (32, 34)):
            x0, y0 = bx, by + dy_o * sc
            x1, y1 = bx + sd * L * sc, by + (dy_o - 12) * sc
            out.append(
                f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                f'stroke="#d97a16" stroke-width="{5.8*sc:.1f}" stroke-linecap="round" opacity="{0.82*pulse:.2f}"/>'
            )
    return "".join(out)


def _svg_side_namaste_palms(wx, wy, sc, sk):
    """Clean side-view joined palms silhouette at the wrists when view=='side'."""
    s = sc
    return (
        f'<g transform="translate({wx:.1f} {wy:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M-12 20 Q-22 -14 -8 -66 Q2 -96 14 -72 Q26 -24 14 22 Q0 32 -12 20 Z" fill="{sk["mid"]}" stroke-width="7"/>'
        f'<path d="M2 -72 Q8 -24 2 18" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".72"/>'
        f'<path d="M-8 -54 Q-12 -18 -6 10" fill="none" stroke="{sk["light"]}" stroke-width="5" opacity=".62"/>'
        f'</g>'
    )



def _svg_padmasana_chant_fx(cx, cy, mx, my, ground_y, t, sc, view="front", facing=1, uid="pch"):
    """Seated lotus chanting FX: carved silk/kusha asana mat, warm lotus halo, mantra wave arcs & shimmer."""
    fd = 1.0 if facing >= 0 else -1.0
    v = _norm_view(view)
    breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * t / 3.6)
    chant = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 0.9)
    r_outer = (325.0 + 34.0 * breath) * sc
    r_ring = (178.0 + 18.0 * breath) * sc

    defs = (
        f'<radialGradient id="{uid}_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fffbe0" stop-opacity="{0.56 + 0.14*breath:.2f}"/>'
        f'<stop offset=".45" stop-color="#ffe27a" stop-opacity="{0.32 + 0.10*breath:.2f}"/>'
        f'<stop offset=".80" stop-color="#e8a13a" stop-opacity="{0.14 + 0.05*breath:.2f}"/>'
        f'<stop offset="1" stop-color="#e8a13a" stop-opacity="0"/></radialGradient>'
    )

    # Grounded crimson-and-gold devotional asana mat
    mat_rx = (255.0 if v != "side" else 205.0) * sc
    mat_ry = 34.0 * sc
    mat_y = ground_y - 4.0 * sc
    asana = (
        f'<g stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        f'<ellipse cx="{cx:.1f}" cy="{mat_y + 12*sc:.1f}" rx="{mat_rx*1.06:.1f}" ry="{mat_ry*1.02:.1f}" fill="#2b1e36" opacity=".18" stroke="none"/>'
        f'<ellipse cx="{cx:.1f}" cy="{mat_y:.1f}" rx="{mat_rx:.1f}" ry="{mat_ry:.1f}" fill="#c0392b" stroke-width="{6.0*sc:.1f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{mat_y - 3*sc:.1f}" rx="{mat_rx*0.88:.1f}" ry="{mat_ry*0.76:.1f}" fill="none" stroke="#e0b44a" stroke-width="{4.5*sc:.1f}" stroke-dasharray="{14*sc:.1f} {8*sc:.1f}"/>'
        f'<ellipse cx="{cx:.1f}" cy="{mat_y - 4*sc:.1f}" rx="{mat_rx*0.74:.1f}" ry="{mat_ry*0.58:.1f}" fill="#8e2a22" opacity=".32" stroke="none"/>'
        f'</g>'
    )

    # Soft golden lotus petals behind head/torso
    petals = []
    for k in range(12):
        ang = k * 30.0 + t * 4.5
        petals.append(
            f'<ellipse cx="0" cy="{-r_ring*0.80:.1f}" rx="{r_ring*0.16:.1f}" ry="{r_ring*0.32:.1f}" '
            f'fill="#fff4ca" fill-opacity="{0.22 + 0.10*breath:.2f}" stroke="#e0b44a" stroke-width="{2.0*sc:.1f}" '
            f'stroke-opacity="{0.36 + 0.12*breath:.2f}" transform="rotate({ang:.1f})"/>'
        )

    bg_fx = (
        f'<circle cx="{cx:.1f}" cy="{cy - 40*sc:.1f}" r="{r_outer:.1f}" fill="url(#{uid}_halo)" stroke="none"/>'
        f'<g transform="translate({cx:.1f} {cy - 75*sc:.1f})">{"".join(petals)}</g>'
        + asana
    )

    # Foreground: subtle mantra shimmer waves & ascending prana sparks around mouth/heart
    fg_parts = []
    for k in range(3):
        kp = (t * 0.55 + k * 0.33) % 1.0
        rad = (36.0 + 135.0 * kp) * sc
        op = max(0.0, (1.0 - kp) * (0.48 + 0.24 * chant))
        if v == "side":
            x0 = mx + fd * rad * 0.45
            y0 = my - rad * 0.65
            x1 = mx + fd * rad * 1.15
            y1 = my
            x2 = mx + fd * rad * 0.45
            y2 = my + rad * 0.65
            fg_parts.append(
                f'<path d="M{x0:.1f} {y0:.1f} Q{x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f}" '
                f'fill="none" stroke="#e8a13a" stroke-width="{(5.4 - 2.0*kp)*sc:.1f}" stroke-linecap="round" opacity="{op*0.85:.2f}"/>'
                f'<path d="M{x0:.1f} {y0:.1f} Q{x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f}" '
                f'fill="none" stroke="#fffbe0" stroke-width="{(2.4 - 0.8*kp)*sc:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
            )
        else:
            fg_parts.append(
                f'<ellipse cx="{mx:.1f}" cy="{my - 18*kp*sc:.1f}" rx="{rad:.1f}" ry="{rad*0.42:.1f}" '
                f'fill="none" stroke="#e8a13a" stroke-width="{(4.4 - 1.5*kp)*sc:.1f}" stroke-dasharray="{12*sc:.1f} {8*sc:.1f}" opacity="{op*0.92:.2f}"/>'
            )

    # Stylized sacred Om-inspired golden resonance glyph medallions floating gently
    for idx, (ox_off, oy_off, ph_off) in enumerate(((-150.0, -95.0, 0.0), (155.0, -115.0, 0.45), (0.0, -210.0, 0.72))):
        if v == "side":
            gx = mx + fd * (115.0 + idx * 52.0) * sc
            gy = my + (-75.0 - idx * 45.0 + 14.0 * math.sin(t * 2.2 + idx)) * sc
        else:
            gx = cx + ox_off * sc
            gy = cy + (oy_off - 16.0 * math.sin(t * 2.0 + ph_off * 6.28)) * sc
        gs = (0.94 + 0.14 * math.sin(t * 2.4 + idx)) * sc
        gop = 0.68 + 0.26 * (0.5 + 0.5 * math.sin(t * 2.2 + idx * 1.7))
        fg_parts.append(
            f'<g transform="translate({gx:.1f} {gy:.1f}) scale({gs:.3f})" opacity="{gop:.2f}">'
            f'<circle cx="0" cy="0" r="26" fill="#fff4ca" fill-opacity=".58" stroke="#c8962c" stroke-width="3.0"/>'
            f'<path d="M-10 -6 C-2 -14 8 -8 2 0 C10 4 8 15 -4 14 C-12 13 -14 6 -10 2 M3 -1 C12 -3 16 4 12 11 M-6 -14 Q2 -10 10 -14" '
            f'fill="none" stroke="#9c6b1c" stroke-width="4.0" stroke-linecap="round"/>'
            f'<circle cx="2" cy="-18" r="2.8" fill="#c0392b" stroke="none"/>'
            f'</g>'
        )

    # Rising golden prana sparkles
    for k in range(8):
        kp = (t * 0.35 + k * 0.125) % 1.0
        sx_o = ((k * 53 % 19) - 9.0) * 26.0
        if v == "side":
            px = cx + fd * (80.0 + (k % 4) * 42.0) * sc
        else:
            px = cx + sx_o * sc
        py = (cy + 140.0 * sc) - kp * 340.0 * sc
        sr = (6.5 + 3.0 * math.sin(t * 4.0 + k)) * sc
        sop = math.sin(math.pi * kp) * 0.82
        fg_parts.append(
            f'<path d="M{px:.1f} {py-sr:.1f} Q{px:.1f} {py:.1f} {px+sr:.1f} {py:.1f} '
            f'Q{px:.1f} {py:.1f} {px:.1f} {py+sr:.1f} Q{px:.1f} {py:.1f} {px-sr:.1f} {py:.1f} '
            f'Q{px:.1f} {py:.1f} {px:.1f} {py-sr:.1f} Z" fill="#fffbe0" stroke="#e0b44a" stroke-width="{1.2*sc:.1f}" opacity="{sop:.2f}"/>'
        )

    return defs, bg_fx, "".join(fg_parts)


def _svg_abhishekam_pour(kx, ky, tilt_deg, pour_intensity, ground_y, sc, facing=1, view="3/4", phase=0.5, uid="abh"):
    """Tilted sacred brass kalasha pouring a shimmering milk/water stream onto a carved Shiva Lingam / brass basin."""
    fd = 1.0 if facing >= 0 else -1.0
    v = _norm_view(view)
    s = sc

    defs = (
        f'<linearGradient id="{uid}_stream" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fffaf0" stop-opacity=".96"/>'
        f'<stop offset=".55" stop-color="#e2ecff" stop-opacity=".88"/>'
        f'<stop offset="1" stop-color="#b8dce8" stop-opacity=".76"/></linearGradient>'
        f'<radialGradient id="{uid}_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fffbe0" stop-opacity=".62"/>'
        f'<stop offset=".55" stop-color="#ffe27a" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
    )

    # Calculate kalasha spout position in world space after rotation
    # Kalasha mouth is at local (0, -58) before tilt; tilt rotates clockwise for fd > 0
    rad = math.radians(tilt_deg)
    # Local rim edge on the pouring side:
    rim_lx = fd * 26.0
    rim_ly = -56.0
    spout_x = kx + (rim_lx * math.cos(rad) - rim_ly * math.sin(rad)) * s
    spout_y = ky + (rim_lx * math.sin(rad) + rim_ly * math.cos(rad)) * s

    # Target sacred stone Shivling + carved brass abhishekam basin on ground_y
    target_x = spout_x + fd * (68.0 if v != "front" else 42.0) * s
    target_y = ground_y - 124.0 * s
    basin_y = ground_y - 8.0 * s

    # Sacred lingam & brass basin in background/foreground layer
    lingam_svg = (
        f'<g transform="translate({target_x:.1f} {basin_y:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        f'<ellipse cx="0" cy="10" rx="116" ry="20" fill="#2b1e36" opacity=".20" stroke="none"/>'
        # Hammered brass abhishekam thali / yoni peetham
        f'<ellipse cx="0" cy="-4" rx="108" ry="24" fill="#c8a04a" stroke-width="6.5"/>'
        f'<ellipse cx="0" cy="-10" rx="96" ry="19" fill="#e8c05c" stroke-width="5"/>'
        f'<ellipse cx="0" cy="-10" rx="78" ry="13" fill="#e2ecff" opacity=".78" stroke="none"/>'
        # Dark granite yoni pedestal
        f'<path d="M-64 -16 Q-72 -44 -48 -50 L48 -50 Q72 -44 64 -16 Z" fill="#5d4466" stroke-width="6"/>'
        f'<ellipse cx="0" cy="-50" rx="54" ry="13" fill="#8f9ab0" stroke-width="5.5"/>'
        # Sacred Lingam pillar
        f'<path d="M-34 -50 L-34 -116 C-34 -152 34 -152 34 -116 L34 -50 Z" fill="#2a1f45" stroke-width="6.5"/>'
        f'<path d="M-20 -60 L-20 -114 C-20 -134 -6 -138 -2 -134" fill="none" stroke="#8f9ab0" stroke-width="6.5" opacity=".55"/>'
        # Tripundra (three sacred sandal/ash lines) & vermilion tilak dot
        f'<path d="M-20 -112 Q0 -106 20 -112 M-22 -100 Q0 -94 22 -100 M-18 -88 Q0 -82 18 -88" fill="none" stroke="#fffaf0" stroke-width="4.2" opacity=".92"/>'
        f'<circle cx="0" cy="-100" r="4.8" fill="#e8372f" stroke="none"/>'
        f'</g>'
    )

    # Tilted brass kalasha with sacred mango leaves & vermilion thread
    kalasha_svg = (
        f'<g transform="translate({kx:.1f} {ky:.1f}) rotate({tilt_deg:.1f}) scale({s:.4f})" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        # Subtle mango leaf peeking from rim
        f'<path d="M{-fd*18:.1f} -56 Q{-fd*46:.1f} -84 {-fd*32:.1f} -106 Q{-fd*10:.1f} -88 {-fd*6:.1f} -56 Z" fill="#4a6a4a" stroke-width="4.5"/>'
        # Kalasha body
        f'<path d="M-34 -34 C-68 -10 -66 40 -30 48 L30 48 C66 40 68 -10 34 -34 Z" fill="#d99a2e" stroke-width="7"/>'
        f'<path d="M12 -32 C54 -8 56 36 24 44 L4 44 C26 24 26 -8 12 -32 Z" fill="#9c6b1c" opacity=".46" stroke="none"/>'
        f'<path d="M-40 -14 Q-46 12 -24 34" fill="none" stroke="#fff3c0" stroke-width="7.5" opacity=".80"/>'
        f'<path d="M-56 6 Q0 22 56 6" fill="none" stroke="#c0392b" stroke-width="9.5"/>'
        f'<path d="M-52 6 Q0 20 52 6" fill="none" stroke="#ffe27a" stroke-width="3.6" stroke-dasharray="6 8"/>'
        # Neck & flared rim
        f'<path d="M-30 -34 Q-20 -46 -34 -58 L34 -58 Q20 -46 30 -34 Z" fill="#e8b243" stroke-width="6.5"/>'
        f'<ellipse cx="0" cy="-58" rx="35" ry="9.5" fill="#f7d478" stroke-width="5.5"/>'
        f'<ellipse cx="0" cy="-58" rx="24" ry="5.5" fill="#fffaf0" opacity=".85" stroke="none"/>'
        f'</g>'
    )

    stream_svg = ""
    if pour_intensity > 0.06:
        wob = 5.5 * math.sin(phase * 14.0) * s
        ctrl_x = spout_x + fd * 58.0 * s + wob
        ctrl_y = spout_y + 42.0 * s
        sw_top = (14.0 * pour_intensity) * s
        sw_bot = (22.0 * pour_intensity) * s
        op = min(0.96, 0.35 + 0.65 * pour_intensity)
        # Main shimmering milk/sacred-water parabolic ribbon
        stream_svg += (
            f'<g opacity="{op:.2f}">'
            f'<circle cx="{target_x:.1f}" cy="{target_y:.1f}" r="{120*s:.1f}" fill="url(#{uid}_glow)" stroke="none"/>'
            f'<path d="M{spout_x - sw_top*0.5:.1f} {spout_y:.1f} '
            f'Q{ctrl_x - sw_top*0.6:.1f} {ctrl_y:.1f} {target_x - sw_bot*0.45:.1f} {target_y + 10*s:.1f} '
            f'L{target_x + sw_bot*0.45:.1f} {target_y + 10*s:.1f} '
            f'Q{ctrl_x + sw_top*0.7:.1f} {ctrl_y - 4*s:.1f} {spout_x + sw_top*0.5:.1f} {spout_y:.1f} Z" '
            f'fill="url(#{uid}_stream)" stroke="#6a9ed6" stroke-width="{3.4*s:.1f}"/>'
            # Bright inner milk highlight ribbon
            f'<path d="M{spout_x:.1f} {spout_y + 2*s:.1f} Q{ctrl_x:.1f} {ctrl_y:.1f} {target_x:.1f} {target_y + 14*s:.1f}" '
            f'fill="none" stroke="#fffaf0" stroke-width="{6.5*pour_intensity*s:.1f}" stroke-linecap="round" opacity=".95"/>'
            # Cascading sheen down the sides of the lingam
            f'<path d="M{target_x - 24*s:.1f} {target_y + 22*s:.1f} Q{target_x - 32*s:.1f} {target_y + 68*s:.1f} {target_x - 26*s:.1f} {basin_y - 16*s:.1f}" '
            f'fill="none" stroke="#fffaf0" stroke-width="{5.2*s:.1f}" stroke-linecap="round" opacity=".78"/>'
            f'<path d="M{target_x + 22*s:.1f} {target_y + 24*s:.1f} Q{target_x + 30*s:.1f} {target_y + 68*s:.1f} {target_x + 24*s:.1f} {basin_y - 16*s:.1f}" '
            f'fill="none" stroke="#e2ecff" stroke-width="{4.8*s:.1f}" stroke-linecap="round" opacity=".75"/>'
        )
        # Crown splash droplets & golden shimmer ripples
        for k in range(6):
            ang = -155.0 + k * 26.0
            rad_d = math.radians(ang)
            dist = (24.0 + 22.0 * ((phase * 3.0 + k * 0.21) % 1.0)) * s
            dx_d = target_x + math.cos(rad_d) * dist
            dy_d = target_y + 6.0 * s + math.sin(rad_d) * dist * 0.72
            r_d = (4.2 + (k % 2) * 1.8) * s
            stream_svg += f'<circle cx="{dx_d:.1f}" cy="{dy_d:.1f}" r="{r_d:.1f}" fill="#fffaf0" stroke="#b8dce8" stroke-width="{1.4*s:.1f}"/>'
        for r_idx in range(2):
            rp = (phase * 2.2 + r_idx * 0.5) % 1.0
            rx = (34.0 + 44.0 * rp) * s
            ry = (7.5 + 8.0 * rp) * s
            rop = (1.0 - rp) * 0.78 * pour_intensity
            stream_svg += (
                f'<ellipse cx="{target_x:.1f}" cy="{basin_y - 10*s:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="#fffaf0" stroke-width="{3.0*s:.1f}" opacity="{rop:.2f}"/>'
            )
        # Devotional golden sparkles along the stream
        for k in range(4):
            t_sp = (phase * 1.8 + k * 0.25) % 1.0
            spx = (1 - t_sp) ** 2 * spout_x + 2 * (1 - t_sp) * t_sp * ctrl_x + t_sp ** 2 * target_x + (14.0 if k % 2 == 0 else -14.0) * s
            spy = (1 - t_sp) ** 2 * spout_y + 2 * (1 - t_sp) * t_sp * ctrl_y + t_sp ** 2 * target_y
            sr = (6.5 + 2.5 * math.sin(phase * 10.0 + k)) * s
            stream_svg += (
                f'<path d="M{spx:.1f} {spy-sr:.1f} Q{spx:.1f} {spy:.1f} {spx+sr:.1f} {spy:.1f} '
                f'Q{spx:.1f} {spy:.1f} {spx:.1f} {spy+sr:.1f} Q{spx:.1f} {spy:.1f} {spx-sr:.1f} {spy:.1f} '
                f'Q{spx:.1f} {spy:.1f} {spx:.1f} {spy-sr:.1f} Z" fill="#fffbe0" stroke="#e0b44a" stroke-width="{1.2*s:.1f}"/>'
            )
        stream_svg += '</g>'

    return defs, lingam_svg, stream_svg + kalasha_svg


def _svg_shankha_blow(mx, my, cheek_pts, conch_angle_deg, blow_intensity, sc, facing=1, view="3/4", sk=None, uid="shk"):
    """Puffed cheeks overlay + sacred ivory/gold Panchajanya shankha at lips + expanding golden sound rings."""
    fd = 1.0 if facing >= 0 else -1.0
    v = _norm_view(view)
    s = sc
    sk = sk or {"mid": "#e0a878", "light": "#f6d3b4", "shade": "#b3744a"}

    defs = (
        f'<radialGradient id="{uid}_sonic" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fffbe0" stop-opacity="{0.58*blow_intensity:.2f}"/>'
        f'<stop offset=".48" stop-color="#ffe27a" stop-opacity="{0.34*blow_intensity:.2f}"/>'
        f'<stop offset="1" stop-color="#e8a13a" stop-opacity="0"/></radialGradient>'
    )

    parts = []
    # 1. Puffed cheeks contour (visible while blowing)
    if blow_intensity > 0.12:
        puff = min(1.0, blow_intensity)
        for (cx_p, cy_p, side_sgn) in cheek_pts:
            rx_p = (26.0 + 7.0 * puff) * s
            ry_p = (21.0 + 6.0 * puff) * s
            parts.append(
                f'<g opacity="{0.90*puff:.2f}">'
                f'<ellipse cx="{cx_p:.1f}" cy="{cy_p:.1f}" rx="{rx_p:.1f}" ry="{ry_p:.1f}" fill="{sk["mid"]}" stroke="none"/>'
                f'<ellipse cx="{cx_p - side_sgn*4*s:.1f}" cy="{cy_p - 4*s:.1f}" rx="{rx_p*0.62:.1f}" ry="{ry_p*0.56:.1f}" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
                f'<path d="M{cx_p + side_sgn*rx_p*0.25:.1f} {cy_p - ry_p*0.62:.1f} '
                f'Q{cx_p + side_sgn*rx_p*1.05:.1f} {cy_p:.1f} {cx_p + side_sgn*rx_p*0.20:.1f} {cy_p + ry_p*0.72:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="{4.6*s:.1f}" stroke-linecap="round"/>'
                f'<path d="M{cx_p - side_sgn*rx_p*0.30:.1f} {cy_p + ry_p*0.35:.1f} Q{cx_p:.1f} {cy_p + ry_p*0.76:.1f} {cx_p + side_sgn*rx_p*0.42:.1f} {cy_p + ry_p*0.42:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{3.8*s:.1f}" opacity=".55" stroke-linecap="round"/>'
                f'</g>'
            )

    # 2. Sacred Panchajanya Shankha (conch) anchored at lips (mx, my) extending in fd direction
    # Local coords: (0,0) = golden mouthpiece at lips, extending +x along conch axis (flipped by fd)
    parts.append(
        f'<g transform="translate({mx:.1f} {my:.1f}) rotate({conch_angle_deg:.1f}) scale({fd*s*1.15:.4f} {s*1.15:.4f})" '
        f'stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        # Golden mouthpiece collar
        f'<rect x="-6" y="-13" width="22" height="26" rx="5" fill="#e0b44a" stroke-width="5.5"/>'
        # Main swelling ivory conch body
        f'<path d="M14 -14 C46 -44 96 -58 134 -34 C156 -20 162 4 148 26 C132 52 94 56 54 38 C32 28 20 16 14 14 Z" '
        f'fill="#fffaf0" stroke-width="6.5"/>'
        # Warm parchment lower belly shading
        f'<path d="M22 8 C54 36 106 46 142 20 C130 46 92 52 54 36 C34 26 24 16 22 8 Z" fill="#efe2c6" stroke="none"/>'
        # Spiraled apex whorl at the outer end
        f'<path d="M136 -30 C166 -24 182 -6 176 12 C170 26 154 26 148 14" fill="#f4ead6" stroke-width="5.5"/>'
        f'<path d="M150 -14 C164 -10 166 4 156 10" fill="none" stroke="{OUT}" stroke-width="4.2"/>'
        # Sculpted conch spiral ridges & warm ivory highlight
        f'<path d="M44 -34 Q68 -8 58 34 M78 -44 Q102 -8 90 42 M112 -40 Q130 -6 120 34" fill="none" stroke="#c8a666" stroke-width="4.2" opacity=".78"/>'
        f'<path d="M36 -22 Q76 -40 120 -26" fill="none" stroke="#fffbe0" stroke-width="7.5" opacity=".88"/>'
        # Temple-gold ornate filigree band & crimson sacred dot
        f'<path d="M58 -40 Q74 -6 66 39" fill="none" stroke="#e0b44a" stroke-width="8.5"/>'
        f'<path d="M58 -40 Q74 -6 66 39" fill="none" stroke="{OUT}" stroke-width="2.4" opacity=".6"/>'
        f'<circle cx="96" cy="-4" r="7" fill="#c0392b" stroke-width="3"/>'
        f'<circle cx="96" cy="-4" r="2.6" fill="#ffe27a" stroke="none"/>'
        f'</g>'
    )

    # 3. Expanding golden sound rings from the conch bell
    if blow_intensity > 0.08:
        rad_c = math.radians(conch_angle_deg)
        bell_dist = 158.0 * s
        bx = mx + fd * math.cos(rad_c) * bell_dist
        by = my + fd * math.sin(rad_c) * bell_dist
        dir_x = fd * math.cos(rad_c)
        dir_y = fd * math.sin(rad_c)
        perp_x, perp_y = -dir_y, dir_x

        parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{155*s:.1f}" fill="url(#{uid}_sonic)" stroke="none"/>')
        for k in range(4):
            prog = ((blow_intensity * 1.45) + k * 0.25) % 1.0
            dist_k = (22.0 + 185.0 * prog) * s
            arc_h = (36.0 + 108.0 * prog) * s
            cx_k = bx + dir_x * dist_k
            cy_k = by + dir_y * dist_k
            p0x, p0y = cx_k - perp_x * arc_h - dir_x * 18.0 * s, cy_k - perp_y * arc_h - dir_y * 18.0 * s
            p2x, p2y = cx_k + perp_x * arc_h - dir_x * 18.0 * s, cy_k + perp_y * arc_h - dir_y * 18.0 * s
            ctrl_x, ctrl_y = cx_k + dir_x * (36.0 * (0.5 + prog)) * s, cy_k + dir_y * (36.0 * (0.5 + prog)) * s
            op = max(0.0, (1.0 - prog * 0.68) * min(1.0, blow_intensity * 1.35))
            col = "#fffbe0" if k % 2 == 0 else "#ffe27a"
            sw_r = (8.2 - 3.0 * prog) * s
            parts.append(
                f'<path d="M{p0x:.1f} {p0y:.1f} Q{ctrl_x:.1f} {ctrl_y:.1f} {p2x:.1f} {p2y:.1f}" '
                f'fill="none" stroke="#e87a24" stroke-width="{sw_r + 5.0*s:.1f}" stroke-linecap="round" opacity="{op*0.62:.2f}"/>'
                f'<path d="M{p0x:.1f} {p0y:.1f} Q{ctrl_x:.1f} {ctrl_y:.1f} {p2x:.1f} {p2y:.1f}" '
                f'fill="none" stroke="#e0b44a" stroke-width="{sw_r + 2.2*s:.1f}" stroke-linecap="round" opacity="{op*0.88:.2f}"/>'
                f'<path d="M{p0x:.1f} {p0y:.1f} Q{ctrl_x:.1f} {ctrl_y:.1f} {p2x:.1f} {p2y:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw_r*0.62:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
            )
        # Golden sonic sparkles radiating out
        for k in range(5):
            ang_sp = math.radians(-38.0 + k * 19.0)
            ca, sa = math.cos(ang_sp), math.sin(ang_sp)
            vx = dir_x * ca - dir_y * sa
            vy = dir_x * sa + dir_y * ca
            d_sp = (75.0 + 95.0 * ((blow_intensity + k * 0.19) % 1.0)) * s
            spx, spy = bx + vx * d_sp, by + vy * d_sp
            sr = (8.0 + (k % 2) * 3.5) * s
            parts.append(
                f'<path d="M{spx:.1f} {spy-sr:.1f} Q{spx:.1f} {spy:.1f} {spx+sr:.1f} {spy:.1f} '
                f'Q{spx:.1f} {spy:.1f} {spx:.1f} {spy+sr:.1f} Q{spx:.1f} {spy:.1f} {spx-sr:.1f} {spy:.1f} '
                f'Q{spx:.1f} {spy:.1f} {spx:.1f} {spy-sr:.1f} Z" fill="#fffbe0" stroke="#e0b44a" stroke-width="{1.5*s:.1f}" opacity="{0.88*min(1.0, blow_intensity):.2f}"/>'
            )

    return defs, "".join(parts)


def _svg_bansuri_and_notes(mx, my, flute_angle_deg, phase, sc, facing=1, view="3/4", uid="ban"):
    """Golden bamboo bansuri flute anchored at lips with peacock-tassel accent & floating musical notes."""
    fd = 1.0 if facing >= 0 else -1.0
    s = sc

    defs = (
        f'<linearGradient id="{uid}_bamboo" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fff3c0"/>'
        f'<stop offset=".45" stop-color="#e8c05c"/>'
        f'<stop offset="1" stop-color="#9c6b1c"/></linearGradient>'
    )

    # Flute drawn from local x=-46 (tail end) through x=0 (blow hole at lips) to x=+265 (far tip with tassel)
    tassel_sway = 14.0 * math.sin(2.0 * math.pi * phase)
    flute_svg = (
        f'<g transform="translate({mx:.1f} {my:.1f}) rotate({flute_angle_deg:.1f}) scale({fd*s:.4f} {s:.4f})" '
        f'stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        # Main bamboo shaft
        f'<rect x="-48" y="-11" width="318" height="22" rx="10" fill="url(#{uid}_bamboo)" stroke-width="5.2"/>'
        # Specular top ridge
        f'<line x1="-38" y1="-5" x2="256" y2="-5" stroke="#fffbe0" stroke-width="3.6" opacity=".82"/>'
        # Vermilion & peacock-teal decorative silk binding bands
        f'<rect x="-32" y="-12" width="14" height="24" rx="3" fill="#c0392b" stroke-width="3.5"/>'
        f'<rect x="28" y="-12" width="12" height="24" rx="3" fill="#c0392b" stroke-width="3.5"/>'
        f'<rect x="42" y="-11.5" width="7" height="23" rx="2" fill="#2f8f86" stroke-width="2.5"/>'
        f'<rect x="228" y="-12" width="14" height="24" rx="3" fill="#c0392b" stroke-width="3.5"/>'
        f'<rect x="244" y="-11.5" width="8" height="23" rx="2" fill="#2f8f86" stroke-width="2.5"/>'
        # 6 finger holes cleanly spaced along the shaft
        f'<circle cx="76" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        f'<circle cx="102" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        f'<circle cx="128" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        f'<circle cx="158" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        f'<circle cx="184" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        f'<circle cx="210" cy="1" r="4.2" fill="#2a1f45" stroke="none"/>'
        # Graceful dangling crimson silk tassel & golden bead at far tip
        f'<path d="M262 10 Q{266 + tassel_sway*0.4:.1f} 34 {260 + tassel_sway:.1f} 58" fill="none" stroke="#e0b44a" stroke-width="4.5"/>'
        f'<circle cx="{262 + tassel_sway*0.5:.1f}" cy="34" r="6" fill="#e0b44a" stroke-width="3"/>'
        f'<path d="M{260 + tassel_sway*0.6:.1f} 40 L{248 + tassel_sway:.1f} 78 Q{262 + tassel_sway:.1f} 84 {274 + tassel_sway:.1f} 76 Z" fill="#c0392b" stroke-width="3.8"/>'
        f'</g>'
    )

    # Floating golden musical notes drifting upward from the flute
    rad_f = math.radians(flute_angle_deg)
    mid_x = mx + fd * math.cos(rad_f) * 145.0 * s
    mid_y = my + fd * math.sin(rad_f) * 145.0 * s
    notes_svg = []
    note_specs = (
        (0.0,  -35.0, -75.0, True,  "#e8b838"),
        (0.28,  45.0, -115.0, False, "#e87a24"),
        (0.55, 115.0, -68.0, True,  "#2f8f86"),
        (0.80,  15.0, -165.0, False, "#e0b44a"),
    )
    # Delicate golden melody ribbon swirl
    sw_off = 18.0 * math.sin(2.0 * math.pi * phase) * s
    notes_svg.append(
        f'<path d="M{mid_x - fd*20*s:.1f} {mid_y - 25*s:.1f} '
        f'C{mid_x + fd*35*s:.1f} {mid_y - 95*s + sw_off:.1f} {mid_x + fd*110*s:.1f} {mid_y - 55*s - sw_off:.1f} {mid_x + fd*165*s:.1f} {mid_y - 145*s:.1f}" '
        f'fill="none" stroke="#e8a13a" stroke-width="{4.4*s:.1f}" stroke-dasharray="{10*s:.1f} {8*s:.1f}" stroke-linecap="round" opacity=".82"/>'
    )

    for idx, (ph0, dx_n, dy_n, beamed, col) in enumerate(note_specs):
        p_n = (phase + ph0) % 1.0
        nx = mid_x + fd * (dx_n + 26.0 * math.sin(2.0 * math.pi * p_n + idx)) * s
        ny = mid_y + (dy_n - 58.0 * p_n) * s
        ns = (1.06 + 0.18 * math.sin(math.pi * p_n)) * s
        op = max(0.22, min(0.96, math.sin(math.pi * p_n) * 1.35))
        if beamed:
            notes_svg.append(
                f'<g transform="translate({nx:.1f} {ny:.1f}) scale({ns:.3f})" opacity="{op:.2f}" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
                f'<ellipse cx="-14" cy="14" rx="11" ry="8" transform="rotate(-22 -14 14)" fill="{col}" stroke-width="3.6"/>'
                f'<ellipse cx="16" cy="8" rx="11" ry="8" transform="rotate(-22 16 8)" fill="{col}" stroke-width="3.6"/>'
                f'<path d="M-4 12 L-4 -26 L26 -32 L26 6" fill="none" stroke="{OUT}" stroke-width="5.2"/>'
                f'<path d="M-4 -26 L26 -32" fill="none" stroke="{col}" stroke-width="6.5"/>'
                f'</g>'
            )
        else:
            notes_svg.append(
                f'<g transform="translate({nx:.1f} {ny:.1f}) scale({ns:.3f})" opacity="{op:.2f}" stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
                f'<ellipse cx="0" cy="14" rx="11.5" ry="8.2" transform="rotate(-22 0 14)" fill="{col}" stroke-width="3.6"/>'
                f'<path d="M10 12 L10 -28 C22 -24 28 -14 22 -4" fill="none" stroke="{OUT}" stroke-width="5.2"/>'
                f'<path d="M10 -26 C20 -22 25 -14 21 -6" fill="none" stroke="{col}" stroke-width="3.5"/>'
                f'</g>'
            )

    return defs, flute_svg + "".join(notes_svg)


def _svg_khadga_salute(wx, wy, blade_angle_deg, draw_u, hip_x, hip_y, sc, facing=1, view="3/4", uid="khg"):
    """Ornate waist scabbard + gleaming curved Indian khadga sword + heroic draw slash trail & salute glint."""
    fd = 1.0 if facing >= 0 else -1.0
    s = sc

    defs = (
        f'<linearGradient id="{uid}_steel" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#fffaf0"/>'
        f'<stop offset=".45" stop-color="#c9cedc"/>'
        f'<stop offset="1" stop-color="#8f9ab0"/></linearGradient>'
        f'<radialGradient id="{uid}_glint" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fffbe0" stop-opacity=".95"/>'
        f'<stop offset=".45" stop-color="#ffe27a" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
    )

    # Crimson & temple-gold scabbard at the warrior's hip
    scab_ang = (-56.0 if fd > 0 else 56.0) if _norm_view(view) != "front" else -42.0
    scabbard_svg = (
        f'<g transform="translate({hip_x:.1f} {hip_y:.1f}) rotate({scab_ang:.1f}) scale({s:.4f})" '
        f'stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M-16 0 L-12 248 Q0 278 16 250 L16 0 Z" fill="#c0392b" stroke-width="6"/>'
        f'<path d="M2 0 L4 252 Q12 260 15 246 L15 0 Z" fill="#8e2a22" opacity=".48" stroke="none"/>'
        # Gold throat & chape fittings
        f'<rect x="-20" y="-8" width="40" height="28" rx="5" fill="#e0b44a" stroke-width="5.5"/>'
        f'<rect x="-16" y="102" width="32" height="16" rx="3" fill="#e0b44a" stroke-width="4.5"/>'
        f'<path d="M-13 218 L-11 250 Q0 278 15 250 L15 218 Z" fill="#e0b44a" stroke-width="5.5"/>'
        f'</g>'
    )

    # Gleaming curved Indian Khadga sword anchored at wrist (wx, wy)
    # Local coords: (0,0) = grip center; blade extends upward along -y!
    blade_svg = (
        f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({blade_angle_deg:.1f}) scale({s*1.12:.4f})" '
        f'stroke="{OUT}" stroke-linecap="round" stroke-linejoin="round">'
        # Pommel & wrapped crimson/gold hilt
        f'<circle cx="0" cy="46" r="14" fill="#e0b44a" stroke-width="5.5"/>'
        f'<circle cx="0" cy="46" r="5" fill="#c0392b" stroke="none"/>'
        f'<rect x="-9" y="-12" width="18" height="50" rx="5" fill="#8e2a22" stroke-width="5"/>'
        f'<path d="M-9 2 L9 10 M-9 16 L9 24" fill="none" stroke="#e0b44a" stroke-width="3.5"/>'
        # Curved lotus-wing gold crossguard
        f'<path d="M-46 -8 Q-24 -26 0 -16 Q24 -26 46 -8 Q26 -2 0 -4 Q-26 -2 -46 -8 Z" fill="#e0b44a" stroke-width="5.5"/>'
        f'<circle cx="0" cy="-12" r="5.5" fill="#c0392b" stroke-width="2.5"/>'
        # Broad gracefully curved khadga steel blade
        f'<path d="M-16 -16 C-20 -115 -16 -225 4 -335 C22 -295 30 -215 24 -120 C22 -72 18 -38 14 -16 Z" '
        f'fill="url(#{uid}_steel)" stroke-width="6.5"/>'
        # Fuller groove & razor specular edge
        f'<path d="M0 -34 C-2 -118 2 -204 8 -282" fill="none" stroke="#8f9ab0" stroke-width="4.2" opacity=".78"/>'
        f'<path d="M-11 -26 C-14 -116 -10 -214 5 -316" fill="none" stroke="#fffaf0" stroke-width="4.8" opacity=".92"/>'
        f'</g>'
    )

    # Sweeping golden-ivory unsheathe slash arc during mid-draw (0.24 < draw_u < 0.72)
    fx_svg = ""
    if 0.24 < draw_u < 0.72:
        k_arc = math.sin(math.pi * (draw_u - 0.24) / 0.48)
        fx_svg += (
            f'<path d="M{hip_x:.1f} {hip_y - 30*s:.1f} Q{wx - fd*120*s:.1f} {wy - 140*s:.1f} {wx + fd*35*s:.1f} {wy - 295*s:.1f}" '
            f'fill="none" stroke="#fff3c0" stroke-width="{16.0*k_arc*s:.1f}" stroke-linecap="round" opacity="{0.68*k_arc:.2f}"/>'
            f'<path d="M{hip_x:.1f} {hip_y - 30*s:.1f} Q{wx - fd*110*s:.1f} {wy - 130*s:.1f} {wx + fd*30*s:.1f} {wy - 285*s:.1f}" '
            f'fill="none" stroke="#ffe27a" stroke-width="{6.5*k_arc*s:.1f}" stroke-linecap="round" opacity="{0.88*k_arc:.2f}"/>'
        )

    # Crisp 4-point heroic metallic glint star during salute (draw_u >= 0.60)
    if draw_u >= 0.60:
        k_gl = math.sin(math.pi * min(1.0, (draw_u - 0.60) / 0.40))
        rad_b = math.radians(blade_angle_deg)
        # Point 215px up the blade along local -y
        gx = wx + math.sin(rad_b) * 215.0 * s
        gy = wy - math.cos(rad_b) * 215.0 * s
        gr = (28.0 + 18.0 * k_gl) * s
        fx_svg += (
            f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{gr*1.6:.1f}" fill="url(#{uid}_glint)" stroke="none"/>'
            f'<path d="M{gx:.1f} {gy-gr:.1f} Q{gx:.1f} {gy:.1f} {gx+gr:.1f} {gy:.1f} '
            f'Q{gx:.1f} {gy:.1f} {gx:.1f} {gy+gr:.1f} Q{gx:.1f} {gy:.1f} {gx-gr:.1f} {gy:.1f} '
            f'Q{gx:.1f} {gy:.1f} {gx:.1f} {gy-gr:.1f} Z" fill="#fffaf0" stroke="#e0b44a" stroke-width="{2.0*s:.1f}" opacity="{0.65 + 0.35*k_gl:.2f}"/>'
        )

    return defs, scabbard_svg if _norm_view(view) == "side" else "", ("" if _norm_view(view) == "side" else scabbard_svg) + fx_svg + blade_svg


def _svg_blessing_radiance(hx, hy, wx, wy, k_bless, sc, facing=1, view="3/4", sk=None, uid="bls"):
    """Descending golden blessing light shafts, warm crown halo & drifting blessing motes for kneel_receive_blessing."""
    s = sc
    kb = _clamp01(k_bless)
    defs = (
        f'<linearGradient id="{uid}_beam" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#ffe27a" stop-opacity="{0.70*kb:.2f}"/>'
        f'<stop offset=".55" stop-color="#e8c05c" stop-opacity="{0.36*kb:.2f}"/>'
        f'<stop offset="1" stop-color="#e8a13a" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="{uid}_crown" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fffbe0" stop-opacity="{0.65*kb:.2f}"/>'
        f'<stop offset=".50" stop-color="#ffe27a" stop-opacity="{0.28*kb:.2f}"/>'
        f'<stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
    )

    bg_fx = ""
    fg_fx = ""
    if kb > 0.08:
        top_y = max(0.0, hy - 560.0 * s)
        # Wide descending blessing beam fanning onto the bowed head
        bg_fx += (
            f'<polygon points="{hx - 95*s:.1f},{top_y:.1f} {hx + 95*s:.1f},{top_y:.1f} '
            f'{hx + 270*s:.1f},{hy + 220*s:.1f} {hx - 270*s:.1f},{hy + 220*s:.1f}" '
            f'fill="url(#{uid}_beam)" stroke="none"/>'
            f'<polygon points="{hx - 42*s:.1f},{top_y:.1f} {hx + 42*s:.1f},{top_y:.1f} '
            f'{hx + 135*s:.1f},{hy + 170*s:.1f} {hx - 135*s:.1f},{hy + 170*s:.1f}" '
            f'fill="url(#{uid}_beam)" stroke="none" opacity=".78"/>'
            f'<circle cx="{hx:.1f}" cy="{hy - 20*s:.1f}" r="{165*s:.1f}" fill="url(#{uid}_crown)" stroke="none"/>'
        )
        # Drifting golden blessing motes cascading gently downward
        for k in range(9):
            ox = ((k * 47 % 17) - 8.0) * 28.0 * s
            oy = (-260.0 + ((k * 61 + kb * 190.0) % 340.0)) * s
            mr = (5.5 + (k % 3) * 2.2) * s
            op = (0.45 + 0.45 * math.sin(k * 1.4 + kb * 3.14)) * kb
            fg_fx += (
                f'<path d="M{hx+ox:.1f} {hy+oy-mr:.1f} Q{hx+ox:.1f} {hy+oy:.1f} {hx+ox+mr:.1f} {hy+oy:.1f} '
                f'Q{hx+ox:.1f} {hy+oy:.1f} {hx+ox:.1f} {hy+oy+mr:.1f} Q{hx+ox:.1f} {hy+oy:.1f} {hx+ox-mr:.1f} {hy+oy:.1f} '
                f'Q{hx+ox:.1f} {hy+oy:.1f} {hx+ox:.1f} {hy+oy-mr:.1f} Z" '
                f'fill="#fffbe0" stroke="#e0b44a" stroke-width="{1.2*s:.1f}" opacity="{op:.2f}"/>'
            )

    if _norm_view(view) == "side" and sk is not None:
        fg_fx += _svg_side_namaste_palms(wx, wy, s, sk)

    return defs, bg_fx, fg_fx


def _svg_abhaya_palm_radiance(px, py, phase, sc, facing=1, view="front", uid="abh_m"):
    """Soft warm-gold divine palm radiance halo for Abhaya Mudra (bless_abhaya).
    Seamless periodic pulse across phase in [0.0, 1.0] (0.0 == 1.0), warm Shin-chan crayon palette."""
    p = _safe_t(phase) % 1.0
    s = float(sc) if (isinstance(sc, (int, float)) and math.isfinite(sc) and sc > 0.0) else 1.0
    pulse = 0.5 - 0.5 * math.cos(2.0 * math.pi * p)
    shimmer = 0.5 + 0.5 * math.sin(2.0 * math.pi * p)

    r_outer = (152.0 + 22.0 * pulse) * s
    r_mid = (84.0 + 11.0 * pulse) * s
    r_inner = (36.0 + 6.0 * pulse) * s

    defs = (
        f'<radialGradient id="{uid}_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="#fff8d6" stop-opacity="{0.58 + 0.16 * pulse:.2f}"/>'
        f'<stop offset=".34" stop-color="#f6d47a" stop-opacity="{0.42 + 0.14 * pulse:.2f}"/>'
        f'<stop offset=".70" stop-color="#e8a838" stop-opacity="{0.18 + 0.08 * pulse:.2f}"/>'
        f'<stop offset="1" stop-color="#e8a838" stop-opacity="0"/></radialGradient>'
    )

    rays = []
    for k in range(8):
        ang = math.radians(k * 45.0 + p * 45.0)
        r0 = (48.0 + 4.0 * pulse) * s
        r1 = (88.0 + 14.0 * pulse + 5.0 * math.sin(2.0 * math.pi * p + k * 0.7854)) * s
        x0 = px + math.cos(ang) * r0
        y0 = py + math.sin(ang) * r0
        x1 = px + math.cos(ang) * r1
        y1 = py + math.sin(ang) * r1
        rays.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="#f6d47a" stroke-width="{3.0 * s:.1f}" stroke-linecap="round" '
            f'opacity="{0.36 + 0.20 * pulse:.2f}"/>'
        )

    motes = []
    for k in range(6):
        ang = 2.0 * math.pi * (p + k / 6.0)
        rm = (64.0 + 18.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * p + k * 1.0472))) * s
        mx = px + math.cos(ang) * rm
        my = py + math.sin(ang) * rm
        mr = (4.2 + 1.8 * shimmer) * s
        motes.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
            f'fill="#fff8d6" stroke="#e8a838" stroke-width="{1.0 * s:.1f}" '
            f'opacity="{0.46 + 0.28 * pulse:.2f}"/>'
        )

    fg_fx = (
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_outer:.1f}" fill="url(#{uid}_halo)" stroke="none"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_mid:.1f}" fill="none" stroke="#e8a838" '
        f'stroke-width="{2.6 * s:.1f}" stroke-dasharray="{10.0 * s:.1f} {8.0 * s:.1f}" '
        f'opacity="{0.34 + 0.18 * pulse:.2f}"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_inner:.1f}" fill="#f6d47a" '
        f'opacity="{0.22 + 0.12 * pulse:.2f}" stroke="none"/>'
        + "".join(rays)
        + "".join(motes)
    )
    return defs, fg_fx


# Register custom props into crayon_human.PROPS for direct Arm(hold=...) use as well
def _prop_aarti_diya(fig):
    return (
        '<ellipse cx="0" cy="-6" rx="74" ry="16" fill="#ebb94e" stroke-width="6"/>'
        '<path d="M-30 -24 Q-28 -4 0 -4 Q28 -4 32 -24 Q16 -34 0 -34 Q-18 -34 -30 -24 Z" fill="#c98e2a" stroke-width="6"/>'
        '<ellipse cx="0" cy="-25" rx="28" ry="8" fill="#f3c556" stroke-width="4.5"/>'
        '<path d="M0 -28 C-16 -46 -10 -76 0 -92 C10 -76 16 -46 0 -28 Z" fill="#ff881a" stroke="#d94e14" stroke-width="3"/>'
        '<path d="M0 -30 C-9 -44 -6 -64 0 -76 C6 -64 9 -44 0 -30 Z" fill="#ffd84a" stroke="none"/>'
    )


def _prop_brass_kalasha(fig):
    return (
        '<path d="M-30 22 C-62 42 -60 90 -26 98 L26 98 C60 90 62 42 30 22 Z" fill="#d99a2e" stroke-width="7"/>'
        '<path d="M-50 60 Q0 72 50 60" fill="none" stroke="#d93829" stroke-width="8"/>'
        '<path d="M-26 22 Q-18 10 -30 -2 L30 -2 Q18 10 26 22 Z" fill="#e8b243" stroke-width="6"/>'
        '<ellipse cx="0" cy="-2" rx="32" ry="8" fill="#f7d478" stroke-width="5"/>'
    )


if hasattr(ch, "PROPS"):
    ch.PROPS.setdefault("aarti_diya", _prop_aarti_diya)
    ch.PROPS.setdefault("brass_kalasha", _prop_brass_kalasha)


# ===========================================================================
# 12 HUMAN ACTIONS
# ===========================================================================


# ===========================================================================
# CANON ACTOR COMPATIBILITY & MULTI-ARM RETARGETING ENGINE (v14.0)
# ===========================================================================
_DUP_KW_RE = re.compile(r"multiple values for keyword argument ['\"]([A-Za-z0-9_]+)['\"]")
_UNEXP_KW_RE = re.compile(r"unexpected keyword argument ['\"]([A-Za-z0-9_]+)['\"]")

# Canonical actor name -> (module_name, function_name, optional_first_arg)
CANON_ACTOR_ALIASES = {
    "shiva": ("myth_gods", "shiva", None),
    "vishnu": ("myth_gods", "vishnu", None),
    "brahma": ("myth_gods", "brahma", None),
    "rama": ("myth_gods", "rama", None),
    "krishna": ("myth_gods", "krishna", None),
    "hanuman": ("myth_gods", "hanuman", None),
    "ganesha": ("myth_gods", "ganesha", None),
    "narada": ("myth_gods", "narada", None),
    "chandika": ("myth_devi", "chandika", None),
    "durga": ("myth_devi", "durga", None),
    "kali": ("myth_devi", "kali", None),
    "chamunda": ("myth_devi", "kali", None),
    "parvati": ("myth_devi", "parvati", None),
    "lakshmi": ("myth_devi", "lakshmi", None),
    "saraswati": ("myth_devi", "saraswati", None),
    "raktabija": ("myth_devi", "raktabija", None),
    "indra": ("myth_indra", "indra", None),
    "brahmani": ("myth_shakti", "shakti", "brahmani"),
    "maheshvari": ("myth_shakti", "shakti", "maheshvari"),
    "kaumari": ("myth_shakti", "shakti", "kaumari"),
    "vaishnavi": ("myth_shakti", "shakti", "vaishnavi"),
    "varahi": ("myth_shakti", "shakti", "varahi"),
    "narasimhi": ("myth_shakti", "shakti", "narasimhi"),
    "aindri": ("myth_shakti", "shakti", "aindri"),
    "mahisha": ("myth_asura", "mahisha", None),
    "shumbha": ("myth_asura", "shumbha", None),
    "nishumbha": ("myth_asura", "nishumbha", None),
}

_CANON_SW_HINTS = {
    "shiva": 148.0,
    "vishnu": 148.0,
    "brahma": 159.84,
    "rama": 156.88,
    "krishna": 148.0,
    "hanuman": 191.67,
    "ganesha": 183.52,
    "narada": 142.08,
    "chandika": 126.0,
    "durga": 126.0,
    "kali": 113.4,
    "chamunda": 113.4,
    "parvati": 126.0,
    "lakshmi": 126.0,
    "saraswati": 126.0,
    "raktabija": 192.4,
    "indra": 162.8,
    "brahmani": 126.0,
    "maheshvari": 126.0,
    "kaumari": 126.0,
    "vaishnavi": 126.0,
    "varahi": 126.0,
    "narasimhi": 126.0,
    "aindri": 126.0,
}

# Props cleared from extra upper arms when the primary arms already wield that prop in the action
_ACTION_DEDUP_PROPS = {
    "blow_shankha": {"shankha", "shankha_d"},
    "shankha": {"shankha", "shankha_d"},
    "play_bansuri": {"bansuri"},
    "pour_abhishekam": {"kalasha", "kamandalu"},
    "pick_up_object": {"kalasha", "kamandalu"},
    "draw_sword_salute": {"khadga", "khadga_straight"},
}

_CANON_TEMPLATE_CACHE = {}


def _clone_arm(arm, **updates):
    """Return an independent shallow copy of a crayon_human.Arm with optional field overrides."""
    side = updates.pop("side", "L" if getattr(arm, "sd", -1) < 0 else "R")
    kw = dict(
        upper=float(arm.upper),
        fore=float(arm.fore),
        ul=float(arm.ul),
        fl=float(arm.fl),
        hand=arm.hand,
        hold=arm.hold,
        hold_angle=float(arm.hold_angle),
        dy=float(arm.dy),
        hold_dy=float(arm.hold_dy),
        hold_dx=float(arm.hold_dx),
        back=bool(getattr(arm, "back", False)),
    )
    kw.update(updates)
    return Arm(side, **kw)


def resolve_canon_actor(canon_actor):
    """Resolve a canon actor string alias or callable builder to (actor_name, builder_fn)."""
    if canon_actor is None:
        return None, None
    if callable(canon_actor):
        raw_name = getattr(canon_actor, "__name__", None)
        if not raw_name and hasattr(canon_actor, "func"):
            raw_name = getattr(canon_actor.func, "__name__", None)
        name = str(raw_name or "custom").strip().lower()
        return name, canon_actor
    key = re.sub(r"[\s\-]+", "_", str(canon_actor).strip().lower())
    if key not in CANON_ACTOR_ALIASES:
        try:
            import kit_registry as _kr
            _fn = _kr.get_character(key)
            if callable(_fn):
                return key, _fn
        except Exception:
            pass
        valid = ", ".join(sorted(CANON_ACTOR_ALIASES))
        raise ValueError(f"Unknown canon_actor {canon_actor!r}. Valid names: {valid} (or pass any callable builder).")
    mod_name, fn_name, first_arg = CANON_ACTOR_ALIASES[key]
    mod = __import__(mod_name, fromlist=[fn_name])
    fn = getattr(mod, fn_name)
    if first_arg is not None:
        fn = functools.partial(fn, first_arg)
    return key, fn


def _canon_actor_sw(canon_actor, default=140.0):
    """Return the calibrated shoulder half-width for a canon actor."""
    if canon_actor is None:
        return float(default)
    if isinstance(canon_actor, str):
        key = re.sub(r"[\s\-]+", "_", canon_actor.strip().lower())
        if key in _CANON_SW_HINTS:
            return _CANON_SW_HINTS[key]
    _, _, sw = _get_canon_template_info(canon_actor, view="front", facing=1)
    return float(sw)


def _get_canon_template_info(canon_actor, view="front", facing=1):
    """Return (actor_name, base_arms_list, sw) for a canon actor, cached for speed."""
    name, builder_fn = resolve_canon_actor(canon_actor)
    v = _norm_view(view)
    fd = 1 if int(facing) >= 0 else -1
    cache_key = (name if isinstance(canon_actor, str) else id(canon_actor), v, fd)
    if cache_key in _CANON_TEMPLATE_CACHE:
        cached_name, cached_arms, cached_sw = _CANON_TEMPLATE_CACHE[cache_key]
        return cached_name, [_clone_arm(a) for a in cached_arms], cached_sw

    if isinstance(builder_fn, type) and issubclass(builder_fn, Figure):
        fig = builder_fn("_ha_tpl", view=v, facing=fd)
    else:
        sig = inspect.signature(builder_fn)
        params = sig.parameters
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        kw = {}
        if has_var_kw or "view" in params:
            kw["view"] = v
        if has_var_kw or "facing" in params:
            kw["facing"] = fd
        fig = builder_fn(**kw)

    target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", None)
    base_arms = [_clone_arm(a) for a in getattr(target_fig, "arms", [])] if target_fig is not None else []
    sw = float(getattr(target_fig, "sw", _CANON_SW_HINTS.get(name, 140.0))) if target_fig is not None else 140.0
    _CANON_TEMPLATE_CACHE[cache_key] = (name, [_clone_arm(a) for a in base_arms], sw)
    return name, base_arms, sw


def retarget_canon_arms(canon_arms, action_arms, action_name="", view="front", facing=1):
    """Retarget a canon deity's arm rig so the primary front pair performs the action cleanly
    while extra upper arms (4-arm Vishnu/Shiva/Indra or 8-arm Chandika/Durga) stay gracefully
    posed behind (back=True) with zero prop duplication or occlusion."""
    v = _norm_view(view)
    fd = 1 if int(facing) >= 0 else -1
    act = str(action_name or "").strip().lower()
    dedup_props = _ACTION_DEDUP_PROPS.get(act, set())

    # 1. Primary front pair performs the action cleanly (preserving side-view far/near layering)
    primary = []
    for a in action_arms:
        primary.append(_clone_arm(
            a,
            back=(bool(a.back) if v == "side" else False),
        ))

    if not canon_arms or len(canon_arms) <= 2:
        return primary

    # 2. Extra upper/mandorla arms stay gracefully posed behind (back=True)
    extras = []
    extra_src = list(canon_arms[2:])
    is_eight_plus = len(canon_arms) >= 6

    # Detect whether primary right/left arms extend wide/high so extra arms clear them crisply
    p_by_side = {("L" if a.sd < 0 else "R"): a for a in primary}
    p_l = p_by_side.get("L")
    p_r = p_by_side.get("R")

    for idx, ca in enumerate(extra_src):
        side = "L" if ca.sd < 0 else "R"
        hold = ca.hold
        hand = ca.hand
        hold_angle = float(ca.hold_angle)
        hold_dx = float(ca.hold_dx)
        hold_dy = float(ca.hold_dy)
        if hold and str(hold).lower() in dedup_props:
            hold = None
            hand = "open"
            hold_angle = 0.0
            hold_dx = 0.0
            hold_dy = 0.0

        u_new = float(ca.upper)
        f_new = float(ca.fore)
        dy_new = float(ca.dy)

        if v == "side":
            # In side profile, gracefully tuck extra upper arms behind the back/shoulder so the
            # foreground devotional or dramatic action reads with 100% clarity.
            tier = idx // 2
            is_near_side = (ca.sd * fd < 0)
            sign = ca.sd * fd
            u_fwd = -28.0 - 14.0 * tier + (8.0 if is_near_side else -6.0)
            f_fwd = max(u_fwd + 18.0, 118.0 + 14.0 * tier)
            u_new = round(u_fwd / sign, 2)
            f_new = round(f_fwd / sign, 2)
            dy_new = round(-14.0 - 5.0 * tier, 1)
        elif is_eight_plus:
            # 8/10-arm goddess mandorla: keep clean radial fan on arms_back, lifting lowest back tier slightly
            tier = idx // 2
            if tier == 0:
                u_new = max(72.0, min(110.0, u_new + 12.0))
                f_new = max(104.0, min(145.0, f_new + 12.0))
                dy_new = min(dy_new, -10.0)
            else:
                u_new = max(92.0, min(156.0, u_new + 4.0))
                f_new = max(118.0, min(172.0, f_new + 4.0))
        else:
            # 4-arm deities (Shiva, Vishnu, Indra, Brahma, Ganesha, Lakshmi, Kali, Saraswati):
            # Keep upper sacred arms gracefully raised behind shoulders, framing the head/crown.
            p_same = p_l if side == "L" else p_r
            if act == "point_dramatic" and side == "R":
                # Clear the extended pointing right arm cleanly above it
                u_new = max(84.0, min(104.0, max(u_new, 86.0)))
                f_new = max(154.0, min(172.0, max(f_new, 162.0)))
                dy_new = min(dy_new, -18.0)
            elif act in ("blow_shankha", "shankha", "play_bansuri"):
                # Frame the conch/flute hands cleanly outside shoulders; lift facing-side upper arm
                # (e.g. Vishnu's Sudarshana Chakra) high above the conch bell & acoustic rings!
                facing_side = "R" if fd > 0 else "L"
                if v == "three_quarter" and side == facing_side:
                    u_new = 122.0
                    f_new = 158.0
                    dy_new = -26.0
                else:
                    u_new = max(74.0, min(92.0, max(u_new, 76.0)))
                    f_new = max(154.0, min(170.0, max(f_new, 160.0)))
                    dy_new = min(dy_new, -16.0)
            elif act == "bless_abhaya":
                if side == "R":
                    u_new = max(84.0, min(104.0, max(u_new, 86.0)))
                    f_new = max(154.0, min(172.0, max(f_new, 162.0)))
                    dy_new = min(dy_new, -18.0)
                else:
                    u_new = max(68.0, min(86.0, max(u_new, 72.0)))
                    f_new = max(154.0, min(170.0, max(f_new, 160.0)))
                    dy_new = min(dy_new, -14.0)
            elif act in ("aarti_circle", "wave_greet", "draw_sword_salute") and side == "R":
                u_new = max(78.0, min(98.0, max(u_new, 80.0)))
                f_new = max(154.0, min(170.0, max(f_new, 162.0)))
                dy_new = min(dy_new, -16.0)
            elif act in ("namaste_deep", "meditate_breathe", "sit_padmasana_chant", "kneel_receive_blessing"):
                # Balanced devotional symmetry behind the joined/mudra front hands
                u_new = max(66.0, min(84.0, max(u_new, 70.0)))
                f_new = max(154.0, min(168.0, max(f_new, 160.0)))
                dy_new = min(dy_new, -14.0)
            else:
                u_new = max(66.0, min(96.0, max(u_new, 70.0)))
                f_new = max(150.0, min(170.0, max(f_new, 158.0)))
                dy_new = min(dy_new, -14.0)
            if p_same is not None and p_same.upper > 95.0:
                u_new = max(u_new, 86.0)

        extras.append(_clone_arm(
            ca,
            upper=round(u_new, 2),
            fore=round(f_new, 2),
            dy=round(dy_new, 1),
            hand=hand,
            hold=hold,
            hold_angle=round(hold_angle, 1),
            hold_dx=hold_dx,
            hold_dy=hold_dy,
            back=True,
        ))

    return primary + extras


def _repose_figure_arms(fig, posed_arms):
    """Replace only Figure._arms() layer entries with posed_arms, preserving back shading & overlays."""
    if fig is None or not hasattr(fig, "layers") or not hasattr(fig, "_arms"):
        return

    old_ab = list(fig.layers.get("arms_back", []))
    old_a = list(fig.layers.get("arms", []))
    old_h = list(fig.layers.get("hands", []))
    skin_back_ref = f"url(#{fig.uid}_skin_back)"
    skin_ref = f"url(#{fig.uid}_skin)"
    had_back_shade = any(skin_back_ref in chunk for chunk in old_ab)

    # Measure original chunk counts emitted by fig._arms()
    fig.layers["arms_back"] = []
    fig.layers["arms"] = []
    fig.layers["hands"] = []
    fig._arms()
    n_ab = len(fig.layers["arms_back"])
    n_a = len(fig.layers["arms"])
    n_h = len(fig.layers["hands"])

    tail_ab = old_ab[n_ab:]
    tail_a = old_a[n_a:]
    tail_h = old_h[n_h:]

    # Rebuild arm & hand layers with the retargeted arms
    fig.layers["arms_back"] = []
    fig.layers["arms"] = []
    fig.layers["hands"] = []
    fig.arms = list(posed_arms)
    fig._arms()

    if had_back_shade and fig.layers["arms_back"]:
        fig.layers["arms_back"] = [chunk.replace(skin_ref, skin_back_ref) for chunk in fig.layers["arms_back"]]

    if tail_ab:
        fig.layers["arms_back"].extend(tail_ab)
    if tail_a:
        fig.layers["arms"].extend(tail_a)
    if tail_h:
        fig.layers["hands"].extend(tail_h)


def _apply_canon_to_state(state, canon_actor, view="front", facing=1):
    """Attach canon multi-arm retargeting onto an action builder state dict when canon_actor is set."""
    if canon_actor is None:
        return state
    primary_arms = list(state["arms"])
    _, canon_arms, _ = _get_canon_template_info(canon_actor, view=view, facing=facing)
    state["primary_arms"] = primary_arms
    state["arms"] = retarget_canon_arms(
        canon_arms,
        primary_arms,
        action_name=state.get("action", ""),
        view=view,
        facing=facing,
    )
    state["canon_actor"] = canon_actor
    return state


def _build_canon_actor(canon_actor, uid, raw_view, facing, state, fk):
    """Instantiate a canon actor builder safely without duplicate-arms or kwarg collisions."""
    _, builder_fn = resolve_canon_actor(canon_actor)
    user_kw = dict(fk or {})
    user_kw.pop("canon_actor", None)
    user_kw.pop("arms", None)

    pose_cur = state.get("pose", "stand")
    if isinstance(builder_fn, type) and issubclass(builder_fn, Figure):
        call_kw = dict(
            view=raw_view,
            facing=facing,
            pose=pose_cur,
            arms=state["arms"],
        )
        if state.get("legs") is not None:
            call_kw["legs"] = state["legs"]
        for k in (
            "expression", "eyes", "mouth", "lid", "blink", "gaze", "brow_dy",
            "head_tilt", "head_nod_dy", "hair_sway", "cloth_sway", "pallu_sway",
            "neck_sway", "jewel_sway",
        ):
            if k in state and state[k] is not None:
                call_kw[k] = state[k]
        call_kw.update(user_kw)
        return builder_fn(uid, **call_kw)

    sig = inspect.signature(builder_fn)
    params = sig.parameters
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    injected = {}
    if "uid" not in user_kw and (has_var_kw or "uid" in params):
        injected["uid"] = uid
    if "view" not in user_kw and (has_var_kw or "view" in params):
        injected["view"] = raw_view
    if "facing" not in user_kw and (has_var_kw or "facing" in params):
        injected["facing"] = facing
    if "pose" not in user_kw and (has_var_kw or "pose" in params):
        injected["pose"] = pose_cur
    if state.get("legs") is not None and "legs" not in user_kw and (has_var_kw or "legs" in params):
        injected["legs"] = state["legs"]

    expr = state.get("expression")
    if expr is not None and "em" not in user_kw and "expression" not in user_kw:
        if "em" in params:
            injected["em"] = expr
        elif has_var_kw or "expression" in params:
            injected["expression"] = expr

    for k in (
        "eyes", "mouth", "lid", "blink", "gaze", "brow_dy",
        "head_tilt", "head_nod_dy", "hair_sway", "cloth_sway", "pallu_sway",
        "neck_sway", "jewel_sway",
    ):
        if k in state and state[k] is not None and k not in user_kw:
            if has_var_kw or k in params:
                injected[k] = state[k]

    for _ in range(len(injected) + len(user_kw) + 2):
        call_kw = dict(injected)
        call_kw.update(user_kw)
        try:
            return builder_fn(**call_kw)
        except TypeError as exc:
            msg = str(exc)
            m = _DUP_KW_RE.search(msg) or _UNEXP_KW_RE.search(msg)
            if m:
                bad_k = m.group(1)
                if bad_k in injected:
                    injected.pop(bad_k, None)
                    continue
                if bad_k in user_kw:
                    user_kw.pop(bad_k, None)
                    continue
            raise
    return builder_fn(**user_kw)


# 1. NAMASTE DEEP (Devotional)
def namaste_deep(u, view="front", facing=1, sw=140.0, canon_actor=None):
    """Palms join cleanly at chest -> respectful head/torso bow -> gentle rise.
    u in [0, 1] (one-shot devotional salutation)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.28:
        k_join = _smoothstep(u / 0.28)
        k_bow = 0.0
    elif u < 0.64:
        k_join = 1.0
        k_bow = math.sin(math.pi * 0.5 * ((u - 0.28) / 0.36)) ** 1.15
    elif u < 0.86:
        k_join = 1.0
        k_bow = math.cos(math.pi * 0.5 * ((u - 0.64) / 0.22)) ** 1.15
    else:
        k_join = 1.0 - 0.35 * _smoothstep((u - 0.86) / 0.14)
        k_bow = 0.0

    inhale = math.sin(math.pi * min(1.0, u / 0.24)) if u < 0.24 else 0.0
    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(u, cycles=1.0, chest_amp=3.2, shoulder_amp=3.8, sq_amp=0.011)
    join_vel = math.sin(math.pi * (u / 0.28)) if u < 0.28 else (-0.55 * math.sin(math.pi * ((u - 0.86) / 0.14)) if u >= 0.86 else 0.0)
    k_bow_lag = _clamp01(k_bow * 0.88 + 0.12 * math.sin(math.pi * _clamp01((u - 0.34) / 0.54)))

    bob = -5.0 * inhale + 18.0 * k_bow + chest_bob
    lean = fd * (14.5 * k_bow - 1.5 * inhale) if v != "front" else (2.8 * k_bow)
    head_tilt = (fd * 14.0 if v != "front" else 8.0) * k_bow - 1.8 * inhale
    head_nod_dy = 24.0 * k_bow - 2.0 * inhale - 1.4 * breath_b
    lid = 0.12 * k_join + 0.78 * k_bow
    gaze = (fd * 3.0 if v != "front" else 0.0, round(6.0 * k_bow, 2))
    sx, sy = anim.squash_stretch(0.015 * inhale - 0.032 * k_bow + breath_sq, max_delta=0.05)

    if v == "side":
        tx = 540.0 + fd * (118.0 + 18.0 * k_bow)
        ty = 1096.0 + 14.0 * k_bow + sh_breath_dy * 0.55
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        u_near, f_near = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=sh_breath_dy, is_far=False)
        u_far, f_far = _arm_ik_side(far_sd, tx + fd * 6.0, ty - 2.0, facing=facing, dy=sh_breath_dy, is_far=True)
        u0_n, f0_n = (-4.0 / ((-1.0 if fd > 0 else 1.0) * fd), 12.0 / ((-1.0 if fd > 0 else 1.0) * fd))
        u0_f, f0_f = (10.0 / ((1.0 if fd > 0 else -1.0) * fd), 22.0 / ((1.0 if fd > 0 else -1.0) * fd))
        u_n_cur, f_n_cur = _apply_wrist_lag_side(
            near_sd, _lerp(u0_n, u_near, k_join), _lerp(f0_n, f_near, k_join),
            vel=join_vel, facing=facing, lag_deg=11.0,
        )
        u_f_cur, f_f_cur = _apply_wrist_lag_side(
            far_sd, _lerp(u0_f, u_far, k_join), _lerp(f0_f, f_far, k_join),
            vel=join_vel, facing=facing, lag_deg=10.0,
        )
        hand_m = "none" if k_join >= 0.65 else ("flat" if k_join > 0.45 else "rest")
        arms = [
            Arm(far_sd, u_f_cur, f_f_cur, hand=hand_m, dy=round(sh_breath_dy, 2), back=True),
            Arm(near_sd, u_n_cur, f_n_cur, hand=hand_m, dy=round(sh_breath_dy, 2), back=False),
        ]
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        uL_t, fL_t = _arm_ik_front("L", 522.0, 1104.0 + sh_breath_dy * 0.55, sw=sw_eff, dy=sh_breath_dy, prefer="down")
        uR_t, fR_t = _arm_ik_front("R", 558.0, 1104.0 + sh_breath_dy * 0.55, sw=sw_eff, dy=sh_breath_dy, prefer="down")
        arc = math.sin(math.pi * k_join) * 14.0
        k_fore_lag = _clamp01(k_join - 0.11 * math.sin(math.pi * k_join))
        uL, fL = _apply_wrist_lag_front(_lerp(10.0, uL_t, k_join) + arc, _lerp(6.0, fL_t, k_fore_lag), vel=join_vel, lag_deg=6.5)
        uR, fR = _apply_wrist_lag_front(_lerp(10.0, uR_t, k_join) + arc, _lerp(6.0, fR_t, k_fore_lag), vel=join_vel, lag_deg=6.5)
        hand_m = "namaste" if k_join >= 0.72 else ("flat" if k_join >= 0.35 else "rest")
        arms = [
            Arm("L", uL, fL, hand=hand_m, dy=round(sh_breath_dy, 2)),
            Arm("R", uR, fR, hand=hand_m, dy=round(sh_breath_dy, 2)),
        ]

    # Note: omit "profile" key in side-view legs so _arms_side retains full elbow articulation!
    legs = None
    if v == "side":
        hip_h = 540.0 - 16.0 * k_bow
        th, sh = anim._leg_ik(8.0 * k_bow, hip_h)
        legs = {
            "L": dict(thigh=round(th, 2), shin=round(sh, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th - 3.0, 2), shin=round(sh - 2.0, 2), foot=0.0, lift=0.0),
        }

    return _apply_canon_to_state(dict(
        action="namaste_deep",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="smile" if k_bow < 0.5 else "soft",
        lid=round(lid, 3),
        gaze=gaze,
        brow_dy=round(-1.5 * inhale + 2.0 * k_bow - 0.6 * breath_b, 2),
        hair_sway=round(-fd * 9.2 * k_bow_lag, 2),
        cloth_sway=round(-fd * 5.6 * k_bow_lag, 2),
        pallu_sway=round(-fd * 10.2 * k_bow_lag, 2),
        neck_sway=round(-fd * 4.8 * k_bow_lag, 2),
        jewel_sway=(round(-6.5 * k_bow_lag, 2), round(-5.4 * k_bow_lag, 2)),
        fx_hook=("namaste_glow", dict(intensity=k_bow, k_join=k_join, side_palms=(v == "side" and k_join >= 0.65))),
    ), canon_actor, view=view, facing=facing)


namaste = namaste_deep


# 2. AARTI CIRCLE (Devotional)
def _safe_t(val, default=0.0):
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def aarti_circle(phase, view="front", facing=1, sw=140.0, canon_actor=None):
    """Holding a glowing brass diya lamp (animated flame + warm radial light pool) traced in a smooth clockwise circular aarti arc.
    phase in [0, 1] (cyclic)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    # Clockwise circle: theta = 2*pi*p - pi/2 (0=top, 0.25=right, 0.5=bottom, 0.75=left)
    theta = 2.0 * math.pi * p - 0.5 * math.pi
    ct, st = math.cos(theta), math.sin(theta)
    vel_x = -math.sin(theta)
    vel_y = math.cos(theta)
    # Graceful wrist-lag phase trailing the clockwise shoulder/elbow sweep
    theta_lag = theta - 0.24
    ct_lag, st_lag = math.cos(theta_lag), math.sin(theta_lag)
    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(p, cycles=1.0, phase_offset=0.15, chest_amp=2.6, shoulder_amp=3.4, sq_amp=0.010)

    if v == "side":
        cx_a = 540.0 + fd * 175.0
        cy_a = 1045.0 + sh_breath_dy * 0.5
        tx = cx_a + fd * 58.0 * ct_lag
        ty = cy_a + 92.0 * st_lag
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=sh_breath_dy, is_far=False)
        u_n, f_n = _apply_wrist_lag_side(near_sd, u_n, f_n, vel=vel_y, facing=facing, lag_deg=7.5)
        u_f_fwd = -6.0 + 2.0 * ct_lag
        f_f_fwd = 28.0 + 3.5 * ct_lag + 3.0 * st_lag
        arms = [
            _side_arm(far_sd, u_f_fwd, f_f_fwd, facing=facing, ul=194.0, fl=168.0, hand="flat", dy=round(sh_breath_dy, 2), back=True),
            Arm(near_sd, u_n, f_n, hand="open", dy=round(sh_breath_dy, 2), back=False),
        ]
        diya_arm_idx = 1
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        if v == "three_quarter":
            cx_a = 540.0 + fd * 110.0
            rx_a, ry_a = 72.0, 90.0
        else:
            cx_a = 595.0
            rx_a, ry_a = 78.0, 90.0
        cy_a = 1048.0 + sh_breath_dy * 0.5
        tx = cx_a + rx_a * ct_lag
        ty = cy_a + ry_a * st_lag
        # Natural elbow-down IK with graceful wrist-lag follow-through on the circular sweep
        uR, fR = _arm_ik_front("R", tx, ty, sw=sw_eff, dy=sh_breath_dy, prefer="down")
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=vel_x * 0.75 + vel_y * 0.35, lag_deg=7.2)
        uL, fL = _arm_ik_front("L", 495.0 + 5.0 * ct_lag, 1132.0 + 6.0 * st_lag, sw=sw_eff, dy=sh_breath_dy, prefer="down")
        arms = [
            Arm("L", uL, fL, hand="flat", dy=round(sh_breath_dy, 2)),
            Arm("R", uR, fR, hand="open", dy=round(sh_breath_dy, 2)),
        ]
        diya_arm_idx = 1

    bob = -3.5 * st + chest_bob
    lean = 2.6 * ct if v == "front" else fd * (2.5 + 2.2 * ct)
    head_tilt = 3.2 * ct_lag
    head_nod_dy = 3.0 * (0.5 + 0.5 * st) - 1.2 * breath_b
    sx, sy = anim.squash_stretch(0.012 * (-st) + breath_sq, max_delta=0.032)
    bl = anim.pulse(p, 0.72, 0.14)

    return _apply_canon_to_state(dict(
        action="aarti_circle",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="smile",
        mouth="smile",
        lid=round(0.14 + 0.75 * bl, 3),
        blink=round(bl, 3),
        gaze=(round((fd * 5.0 if v != "front" else 3.5) + 2.5 * ct, 2), round(2.5 * st, 2)),
        brow_dy=round(-1.2 - 0.8 * (-st), 2),
        hair_sway=round(-5.5 * math.sin(theta - 0.5), 2),
        cloth_sway=round(-4.2 * math.sin(theta - 0.4), 2),
        pallu_sway=round(-7.0 * math.sin(theta - 0.65), 2),
        neck_sway=round(-3.5 * math.sin(theta - 0.4), 2),
        jewel_sway=(-4.5 * ct, -3.8 * ct),
        fx_hook=("aarti_diya", dict(phase=p, arm_idx=diya_arm_idx, flame_lag_x=-vel_x)),
    ), canon_actor, view=view, facing=facing)


# 3. OFFER FLOWERS (Devotional)
def offer_flowers(u, view="front", facing=1, sw=140.0, canon_actor=None):
    """Scooping marigold/lotus petals -> arcing shower of falling petals with drift.
    u in [0, 1] (one-shot devotional offering)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.24:
        k_scoop = _smoothstep(u / 0.24)
        k_toss = 0.0
        k_settle = 0.0
    elif u < 0.52:
        k_scoop = 1.0 - _smoothstep((u - 0.24) / 0.28)
        k_toss = anim.EASE["overshoot"]((u - 0.24) / 0.28)
        k_settle = 0.0
    else:
        k_scoop = 0.0
        k_toss = 1.0 - 0.18 * _smoothstep((u - 0.52) / 0.48)
        k_settle = _smoothstep((u - 0.52) / 0.48)

    u_shower = max(0.0, (u - 0.22) / 0.78)
    bob = 12.0 * k_scoop - 9.0 * max(0.0, k_toss - 0.3 * k_settle)
    lean = (fd * (-3.5 * k_scoop + 8.5 * k_toss * (1.0 - 0.45 * k_settle))) if v != "front" else (2.0 * math.sin(math.pi * u))
    head_tilt = -4.0 * k_scoop + 5.0 * k_toss * (1.0 - 0.4 * k_settle)
    head_nod_dy = 7.0 * k_scoop - 4.0 * k_toss * (1.0 - 0.5 * k_settle)
    sx, sy = anim.squash_stretch(-0.035 * k_scoop + 0.032 * k_toss * (1.0 - 0.7 * k_settle), max_delta=0.05)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx_scoop, ty_scoop = 540.0 + fd * 125.0, 1215.0
        tx_toss, ty_toss = 540.0 + fd * 245.0, 940.0 + 38.0 * k_settle
        t_b = _clamp01(k_toss)
        tx = _lerp(tx_scoop, tx_toss, t_b)
        ty = _lerp(ty_scoop, ty_toss, t_b)
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 14.0, ty - 14.0, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="open", back=True),
            Arm(near_sd, u_n, f_n, hand="open", back=False),
        ]
        origin_d = (tx + fd * 10.0, ty - 22.0)
    else:
        # Clean, graceful direct-angle sweep from cupped waist scoop to wide open upward offering!
        t_b = _clamp01(k_toss)
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        uL0, fL0 = _arm_ik_front("L", 506.0, 1210.0, sw=sw_eff, prefer="down")
        uR0, fR0 = _arm_ik_front("R", 574.0, 1210.0, sw=sw_eff, prefer="down")
        # Open joyful offering pose: elbows comfortably down/out, forearms sweeping up & wide!
        u_open = 66.0 - 12.0 * k_settle
        f_open = 132.0 - 24.0 * k_settle
        # Elbow-lead curve during toss
        u_lead = _clamp01(t_b + 0.08 * math.sin(math.pi * t_b))
        f_lag = _clamp01(t_b - 0.10 * math.sin(math.pi * t_b))
        arms = [
            Arm("L", _lerp(uL0, u_open, u_lead), _lerp(fL0, f_open, f_lag), hand="open"),
            Arm("R", _lerp(uR0, u_open, u_lead), _lerp(fR0, f_open, f_lag), hand="open"),
        ]
        origin_d = (540.0, _lerp(1195.0, 965.0, min(1.0, t_b * 1.15)))

    return _apply_canon_to_state(dict(
        action="offer_flowers",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="joy" if u >= 0.30 else "smile",
        mouth="smile" if u < 0.32 else "grin",
        lid=0.08 if u < 0.24 else 0.0,
        gaze=(fd * 4.0 if v != "front" else 0.0, round(4.0 * k_scoop - 4.5 * k_toss, 2)),
        brow_dy=round(-3.5 * k_toss, 2),
        hair_sway=round(-fd * 9.0 * k_toss * (1.0 - 0.4 * k_settle), 2),
        cloth_sway=round(-fd * 6.0 * k_toss, 2),
        pallu_sway=round(-fd * 11.0 * k_toss, 2),
        neck_sway=round(-fd * 4.0 * k_toss, 2),
        jewel_sway=(6.5 * k_toss, 5.5 * k_toss),
        fx_hook=("offer_flowers", dict(u=u, u_shower=u_shower, origin_d=origin_d, has_scoop=(u < 0.23))),
    ), canon_actor, view=view, facing=facing)



# ===========================================================================
# BEYOND-10/10 SEATED MEDITATION (DHYANA MUDRA LAP HANDS & ASANA GROUNDING)
# ===========================================================================
_DHYANA_SKIN_DEFAULT = {
    "base": "#e2ac7e",
    "mid": "#e8b68a",
    "light": "#f7d9ba",
    "shade": "#b6774d",
    "edge": "#c98b5f",
}

_DHYANA_CANON_PRESETS = {
    "sita": dict(
        gender="female",
        skin="fair",
        hair="braid",
        lower="royal_sari",
        lower_color="#e09a38",
        upper="blouse",
        upper_color="#c83832",
        jewelry=("earrings", "bangles", "anklets", "necklace"),
    ),
    "valmiki": dict(
        gender="male",
        skin="tan",
        hair="jata",
        hair_color="#d6cec0",
        beard="sage",
        lower="dhoti",
        lower_color="#e89442",
        upper="shawl",
        upper_color="#d4722a",
        jewelry=("mala", "bangles"),
    ),
    "rishi": dict(
        gender="male",
        skin="tan",
        hair="jata",
        hair_color="#d6cec0",
        beard="sage",
        lower="dhoti",
        lower_color="#e89442",
        upper="shawl",
        upper_color="#d4722a",
        jewelry=("mala", "bangles"),
    ),
    "sage": dict(
        gender="male",
        skin="tan",
        hair="jata",
        hair_color="#d8d0c2",
        beard="sage",
        lower="dhoti",
        lower_color="#e69a48",
        upper="shawl",
        upper_color="#cf6f28",
        jewelry=("mala", "bangles"),
    ),
}

_SEATED_MEDITATION_ACTIONS = (
    "meditate_breathe",
    "sit_padmasana_chant",
    "meditate",
    "dhyana",
    "padmasana",
    "sukhasana",
    "sit_cross_legged",
)


def _safe_float_finite(val, default=0.0):
    if isinstance(val, bool) or val is None:
        return float(default)
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _resolve_skin_palette(skin):
    if isinstance(skin, dict):
        out = dict(_DHYANA_SKIN_DEFAULT)
        for k in ("base", "mid", "light", "shade", "edge"):
            if k in skin and isinstance(skin[k], str) and skin[k]:
                out[k] = skin[k]
        return out
    if isinstance(skin, str):
        sk_map = getattr(ch, "SKINS", None) or {}
        if skin in sk_map and isinstance(sk_map[skin], dict):
            return dict(sk_map[skin])
    return dict(_DHYANA_SKIN_DEFAULT)


def _dhyana_lap_anchor(view="front", facing=1, arm_dy=0.0):
    """Design-space (cx, cy) where cupped Dhyana Mudra hands rest on the crossed lap/heels."""
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    if v == "side":
        return (540.0 + fd * 56.0, 1344.0 + arm_dy * 0.45)
    if v == "three_quarter":
        return (540.0 + fd * 14.0, 1344.0 + arm_dy * 0.45)
    return (540.0, 1344.0 + arm_dy * 0.45)


def _dhyana_lap_arm_poses(view="front", facing=1, sw=140.0, breath=0.5, mudra="dhyana_lap", sway=0.0):
    """Anatomical 2-bone arm IK for serene seated meditation across front, 3/4, and side views.
    Keeps shoulders relaxed, elbows gently tucked beside the waist (never stiffly jutting out),
    and forearms flowing seamlessly into the cupped hands resting on the lap."""
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    sw = _safe_float_finite(sw, 140.0)
    breath = _clamp01(_safe_float_finite(breath, 0.5))
    sway = _safe_float_finite(sway, 0.0)
    arm_dy = -4.2 * breath
    mudra_k = str(mudra or "dhyana_lap").strip().lower()

    if mudra_k in ("gyana", "chin", "jnana", "knees"):
        # Classic knee-resting Jnana/Chin mudra
        if v == "side":
            near_sd = "L" if fd > 0 else "R"
            far_sd = "R" if fd > 0 else "L"
            tx = 540.0 + fd * (132.0 + 4.0 * sway)
            ty = 1368.0 - 4.0 * breath
            u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=arm_dy, is_far=False)
            u_f, f_f = _arm_ik_side(far_sd, tx + fd * 10.0, ty - 4.0, facing=facing, dy=arm_dy, is_far=True)
            return [
                Arm(far_sd, u_f, f_f, hand="open", dy=arm_dy, back=True),
                Arm(near_sd, u_n, f_n, hand="open", dy=arm_dy, back=False),
            ], arm_dy
        u_a = 16.0 + 2.2 * breath + 1.2 * sway
        f_a = 12.0 - 1.5 * breath
        return [
            Arm("L", u_a, f_a, hand="open", dy=arm_dy),
            Arm("R", u_a, f_a, hand="open", dy=arm_dy),
        ], arm_dy

    cx, cy = _dhyana_lap_anchor(v, facing=facing, arm_dy=arm_dy)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        # Near wrist enters back-edge of cupped lap hands; far wrist tucks gently behind
        tx_n = cx - fd * 18.0 + fd * 2.0 * sway
        ty_n = cy + 2.0 - 2.0 * breath
        tx_f = cx - fd * 8.0 + fd * 2.0 * sway
        ty_f = cy - 4.0 - 2.0 * breath
        u_n, f_n = _arm_ik_side(near_sd, tx_n, ty_n, facing=facing, dy=arm_dy, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx_f, ty_f, facing=facing, dy=arm_dy, is_far=True)
        return [
            Arm(far_sd, u_f, f_f, hand="dhyana", dy=arm_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="dhyana", dy=arm_dy, back=False),
        ], arm_dy

    if v == "three_quarter":
        # Match crayon_human._arms_tq exact shoulder offsets: far=sw*0.72-6, near=sw*0.94-6
        sw_near = max(72.0, sw * 0.94 - 6.0)
        sw_far = max(62.0, sw * 0.72 - 6.0)
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx_near = cx - fd * 56.0
        ty_near = cy + 2.0 - 1.5 * breath
        tx_far = cx + fd * 44.0
        ty_far = cy - 4.0 - 1.5 * breath
        u_n, f_n = _arm_ik_front(near_sd, tx_near, ty_near, sw=sw_near, dy=arm_dy, prefer="down")
        u_f, f_f = _arm_ik_front(far_sd, tx_far, ty_far, sw=sw_far, dy=arm_dy, prefer="down")
        # Gentle inward elbow softening so elbows rest calmly beside waist
        u_n = min(u_n, 14.5)
        u_f = min(u_f, 18.5)
        if near_sd == "L":
            return [
                Arm("L", u_n + 0.8 * sway, f_n - 0.6 * sway, hand="dhyana", dy=arm_dy),
                Arm("R", u_f - 0.8 * sway, f_f + 0.6 * sway, hand="dhyana", dy=arm_dy),
            ], arm_dy
        return [
            Arm("L", u_f + 0.8 * sway, f_f - 0.6 * sway, hand="dhyana", dy=arm_dy),
            Arm("R", u_n - 0.8 * sway, f_n + 0.6 * sway, hand="dhyana", dy=arm_dy),
        ], arm_dy

    # Front view: symmetrical relaxed shoulders & softly tucked elbows beside waist
    tx_l = cx - 60.0
    tx_r = cx + 60.0
    ty = cy + 1.0 - 1.5 * breath
    u_l, f_l = _arm_ik_front("L", tx_l, ty, sw=sw, dy=arm_dy, prefer="down")
    u_r, f_r = _arm_ik_front("R", tx_r, ty, sw=sw, dy=arm_dy, prefer="down")
    return [
        Arm("L", u_l + 0.6 * sway, f_l - 0.5 * sway, hand="dhyana", dy=arm_dy),
        Arm("R", u_r - 0.6 * sway, f_r + 0.5 * sway, hand="dhyana", dy=arm_dy),
    ], arm_dy


def render_dhyana_lap_hands_svg(
    cx=540.0,
    cy=1344.0,
    view="front",
    facing=1,
    skin=None,
    scale=1.0,
    phase=0.5,
    jewelry=("bangles",),
    rudraksha=False,
    uid="dhy",
    include_wrist_ornaments=True,
):
    """Render anatomically sculpted Dhyana Mudra (hands-in-hands on the lap) SVG.

    Features:
      - Cupped right palm resting softly inside the upturned left palm on the lap
      - Both thumb tips gently touching to form the sacred meditation oval
      - Four delicately curled, organically tapered fingers per hand with warm-ink creases
      - Soft palm warmth, cast inter-hand shadow, and grounded lap contact shadow
      - Optional wrist gold bangles and/or rudraksha meditation beads
      - Perspective-true geometry across front, 3/4, and side views
    """
    cx = _safe_float_finite(cx, 540.0)
    cy = _safe_float_finite(cy, 1344.0)
    sc = max(0.15, _safe_float_finite(scale, 1.0))
    ph = _clamp01(_safe_float_finite(phase, 0.5))
    v = _norm_view(view)
    fd = 1.0 if _safe_float_finite(facing, 1.0) >= 0 else -1.0
    sk = _resolve_skin_palette(skin)
    u = _sanitize_svg_uid(uid, default="dhy")

    breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * ph)
    micro_y = -1.6 * breath
    jew_set = set(jewelry) if isinstance(jewelry, (list, tuple, set)) else set()
    has_bangles = bool(include_wrist_ornaments) and (("bangles" in jew_set) or ("regal_arms" in jew_set))
    has_rudraksha = bool(include_wrist_ornaments) and (bool(rudraksha) or ("rudraksha" in jew_set))

    # Local warm gradients (unique per uid, strictly warm crayon palette)
    palm_grad_id = f"{u}_palmG"
    far_grad_id = f"{u}_farG"
    warm_glow_id = f"{u}_warmG"
    defs_svg = (
        f'<defs>'
        f'<linearGradient id="{palm_grad_id}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="56%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="100%" stop-color="{sk["edge"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{far_grad_id}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="62%" stop-color="{sk["edge"]}"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{warm_glow_id}" cx="50%" cy="44%" r="54%">'
        f'<stop offset="0%" stop-color="{sk["light"]}" stop-opacity="0.46"/>'
        f'<stop offset="68%" stop-color="{sk["shade"]}" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    def _wrist_ornament(wx, wy, tilt_deg, r_scale=1.0):
        out = ""
        if has_bangles:
            rx = 16.5 * r_scale
            ry = 5.4 * r_scale
            out += (
                f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({tilt_deg:.1f})">'
                f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="{GOLD}" stroke="{OUT}" stroke-width="3.6"/>'
                f'<path d="M{-rx*0.65:.1f} {-ry*0.2:.1f} Q0 {-ry*0.9:.1f} {rx*0.65:.1f} {-ry*0.2:.1f}" '
                f'fill="none" stroke="#f7e4a8" stroke-width="2.2" stroke-linecap="round" opacity="0.82"/>'
                f'</g>'
            )
        if has_rudraksha:
            bx_off = -6.0 if tilt_deg < 0 else 6.0
            beads = ""
            for bi in range(-2, 3):
                bx = bi * 6.2 * r_scale
                by = (bi * bi) * 0.45 * r_scale
                beads += (
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{4.4*r_scale:.1f}" fill="#7a4427" stroke="{OUT}" stroke-width="2.4"/>'
                    f'<circle cx="{bx-1.1:.1f}" cy="{by-1.1:.1f}" r="{1.5*r_scale:.1f}" fill="#b87b4e" stroke="none" opacity="0.78"/>'
                )
            out += f'<g transform="translate({wx + bx_off:.1f} {wy - 5.5:.1f}) rotate({tilt_deg:.1f})">{beads}</g>'
        return out

    if v == "side":
        # True side-profile Dhyana Mudra resting peacefully on the crossed lap/thighs
        # Canonical facing=+1 (looking right); mirrored cleanly for facing=-1
        body = (
            # Grounded lap shadow directly under the cupped hands
            f'<ellipse cx="14" cy="24" rx="52" ry="13" fill="#3a241b" opacity="0.24" stroke="none"/>'
            # Far wrist & subtle back edge of lower (left) upturned palm
            f'<path d="M-24 -6 Q-6 -2 12 2 L36 6 Q52 8 50 18 Q44 26 22 26 L-12 24 Q-28 20 -30 8 Z" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            # Lower (left) palm curled fingertips peeking cleanly at the front
            f'<path d="M36 4 Q54 0 58 8 Q60 15 46 18 Q36 19 30 14" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M32 13 Q50 11 54 18 Q55 24 41 26 Q31 26 26 22" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.4" stroke-linejoin="round"/>'
            # Soft cast shadow separating lower left palm and upper right cupped palm
            f'<path d="M-12 10 Q14 18 42 12" fill="none" stroke="#3a241b" stroke-width="6.5" opacity="0.26" stroke-linecap="round"/>'
            # Upper (right) cupped palm resting softly INSIDE the lower palm
            f'<path d="M-28 -4 C-16 -12 4 -10 22 -4 C36 0 46 2 44 10 C42 17 26 20 8 19 C-10 18 -24 14 -30 6 Z" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.4" stroke-linejoin="round"/>'
            # Inner palm subsurface warmth & delicate palm crease
            f'<ellipse cx="8" cy="4" rx="22" ry="7.5" fill="url(#{warm_glow_id})" stroke="none"/>'
            f'<path d="M-10 5 Q10 12 32 7" fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M-6 -2 Q12 3 28 -1" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity="0.68" stroke-linecap="round"/>'
            # Curled upper fingers gently layered in profile
            f'<path d="M28 -2 Q44 -5 48 2 Q49 8 36 10" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M34 3 Q46 2 48 8 Q47 13 35 14" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
            # Far thumb arching gracefully upward-forward to meet near thumb at apex
            f'<path d="M-12 -10 C-4 -24 8 -32 18 -26 C22 -23 20 -16 14 -15 C6 -14 -2 -8 -6 -4" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>'
            # Near thumb arching smoothly from wrist/thenar mound to touch far thumb tip-to-tip
            f'<path d="M-20 -4 C-12 -20 2 -32 15 -28 C21 -26 21 -18 14 -16 C4 -14 -4 -6 -10 2 Z" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            # Subtle thumb highlight & sacred touching-tip seam
            f'<path d="M-12 -12 C-5 -22 4 -27 12 -25" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity="0.76" stroke-linecap="round"/>'
            f'<ellipse cx="15" cy="-23" rx="3.4" ry="2.2" fill="{sk["light"]}" opacity="0.72" stroke="none"/>'
            # Wrist ornament on near wrist entry
            + _wrist_ornament(-24.0, 2.0, 68.0, r_scale=0.92)
        )
        inner = f'<g transform="scale({fd:.0f} 1)">{body}</g>'

    elif v == "three_quarter":
        # 3/4-view perspective cupped hands-in-hands on lap (canonical facing=+1, mirrored for -1)
        body = (
            # Grounded warm-sepia contact shadow on lap folds
            f'<ellipse cx="2" cy="28" rx="76" ry="19" fill="#3a241b" opacity="0.24" stroke="none"/>'
            # Far wrist & lower upturned left-cradle palm (slightly deeper far-skin tone)
            f'<path d="M-60 2 C-56 -14 -24 -18 14 -16 C44 -14 60 -6 62 10 C64 25 42 34 6 34 C-32 34 -62 22 -60 2 Z" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="5.4" stroke-linejoin="round"/>'
            # Lower hand's 4 delicately curled fingers peeking softly toward far side
            f'<path d="M40 -8 C56 -10 68 -4 67 3 C66 9 54 10 40 7" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M42 2 C59 1 71 7 69 14 C67 20 53 20 39 17" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M38 13 C54 13 65 18 62 24 C59 29 46 29 33 26" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M28 22 C42 23 51 27 48 32 C45 35 34 35 22 32" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.0" stroke-linecap="round"/>'
            # Cast shadow of upper hand resting inside lower hand
            f'<path d="M-40 12 Q4 26 46 12" fill="none" stroke="#3a241b" stroke-width="8.5" opacity="0.22" stroke-linecap="round"/>'
            # Upper cupped palm nestled softly inside lower palm
            f'<path d="M-54 -2 C-44 -18 -14 -20 18 -18 C42 -16 54 -8 52 4 C50 18 28 24 -2 24 C-32 24 -56 14 -54 -2 Z" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.4" stroke-linejoin="round"/>'
            # Inner cupped palm warmth & subtle anatomical palm creases
            f'<ellipse cx="0" cy="2" rx="34" ry="12" fill="url(#{warm_glow_id})" stroke="none"/>'
            f'<path d="M-28 4 Q0 14 30 3" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M-22 -4 Q2 4 24 -4" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity="0.46" stroke-linecap="round"/>'
            # Upper hand's 4 gracefully curled fingers resting across the inner palm toward near side
            f'<path d="M-24 -10 C-44 -12 -62 -6 -62 1 C-62 7 -46 9 -26 6" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M-26 0 C-48 -1 -66 5 -65 12 C-64 18 -46 19 -25 16" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M-22 10 C-42 10 -58 15 -56 21 C-54 26 -38 27 -20 23" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M-14 19 C-30 20 -43 24 -40 29 C-37 33 -24 33 -10 29" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>'
            # Soft fingertip highlights on curled fingers
            f'<g fill="{sk["light"]}" stroke="none" opacity="0.72">'
            f'<ellipse cx="-55" cy="0" rx="4.4" ry="2.4"/><ellipse cx="-58" cy="11" rx="4.6" ry="2.5"/>'
            f'<ellipse cx="-49" cy="20" rx="4.0" ry="2.2"/><ellipse cx="60" cy="13" rx="4.0" ry="2.2"/>'
            f'</g>'
            # Sacred meditation oval: far thumb + near thumb arching softly to touch tip-to-tip
            f'<path d="M44 -10 C38 -28 22 -40 6 -37 C1 -36 1 -28 7 -27 C19 -26 28 -17 32 -4" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M-46 -4 C-38 -26 -16 -41 2 -38 C8 -37 8 -28 1 -27 C-13 -25 -26 -14 -32 0" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            # Gentle thumb-tip contact seam & soft highlights
            f'<path d="M-34 -14 C-24 -28 -10 -35 0 -34" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity="0.78" stroke-linecap="round"/>'
            f'<path d="M32 -16 C25 -28 16 -34 8 -33" fill="none" stroke="{sk["light"]}" stroke-width="2.6" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M4 -37 Q5 -32 4 -28" fill="none" stroke="{OUT}" stroke-width="2.8" opacity="0.72" stroke-linecap="round"/>'
            # Subtle wrist bangles / rudraksha at both wrist entries
            + _wrist_ornament(50.0, -6.0, 32.0, r_scale=0.82)
            + _wrist_ornament(-58.0, -2.0, -34.0, r_scale=0.92)
        )
        inner = f'<g transform="scale({fd:.0f} 1)">{body}</g>'

    else:
        # Front view: symmetrical, serene cupped right palm resting softly inside upturned left palm
        # Both thumb tips gently touching to form the sacred meditation oval
        body = (
            # Soft warm-sepia grounded contact shadow on the lap/heels
            f'<ellipse cx="0" cy="30" rx="84" ry="20" fill="#3a241b" opacity="0.24" stroke="none"/>'
            # Wrist-entry blends so forearms merge smoothly with no hard seam
            f'<path d="M-74 -6 Q-56 -12 -44 -2 L-48 20 Q-62 24 -76 14 Z" fill="url(#{far_grad_id})" stroke="none"/>'
            f'<path d="M74 -8 Q56 -14 44 -4 L48 18 Q62 22 76 12 Z" fill="url(#{palm_grad_id})" stroke="none"/>'
            # 1. Lower (Left) Upturned Cupped Palm cradling from viewer-left across to viewer-right
            f'<path d="M-66 4 C-64 -14 -34 -20 4 -18 C42 -16 66 -8 68 10 C70 28 44 38 0 38 C-44 38 -68 24 -66 4 Z" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
            # Lower palm's 4 delicately curled fingers extending softly toward viewer-right
            f'<path d="M40 -10 C59 -12 73 -6 72 2 C71 8 56 10 40 7" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M42 1 C63 0 77 6 75 14 C73 20 56 21 39 18" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M38 13 C58 13 70 19 67 26 C64 31 48 31 33 27" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.3" stroke-linecap="round"/>'
            f'<path d="M28 24 C45 25 55 29 52 34 C49 38 35 38 22 34" fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="4.0" stroke-linecap="round"/>'
            # Soft cast shadow from upper right hand onto lower left palm (unmistakable hands-in-hands depth!)
            f'<path d="M-46 14 Q0 30 48 14" fill="none" stroke="#3a241b" stroke-width="9.5" opacity="0.22" stroke-linecap="round"/>'
            # 2. Upper (Right) Cupped Palm resting softly INSIDE the upturned left palm
            f'<path d="M-56 -2 C-52 -18 -24 -22 8 -20 C40 -18 62 -10 60 4 C58 20 32 26 0 26 C-34 26 -60 16 -56 -2 Z" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
            # Inner cupped palm subsurface warmth, hollow shading & delicate palm creases
            f'<ellipse cx="2" cy="2" rx="38" ry="13" fill="url(#{warm_glow_id})" stroke="none"/>'
            f'<path d="M-32 4 Q0 16 34 4" fill="none" stroke="{sk["shade"]}" stroke-width="3.4" opacity="0.60" stroke-linecap="round"/>'
            f'<path d="M-24 -5 Q2 4 28 -5" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M-16 14 Q2 20 20 14" fill="none" stroke="{sk["light"]}" stroke-width="2.8" opacity="0.52" stroke-linecap="round"/>'
            # Upper right hand's 4 gracefully curled fingers resting inside the left palm toward viewer-left
            f'<path d="M-28 -11 C-48 -13 -66 -7 -66 0 C-66 6 -50 9 -30 6" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M-30 0 C-53 -1 -72 5 -70 13 C-68 19 -49 20 -28 17" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M-26 11 C-47 11 -64 16 -61 23 C-58 28 -41 29 -22 25" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.3" stroke-linecap="round"/>'
            f'<path d="M-16 21 C-34 22 -47 26 -44 31 C-41 35 -26 35 -12 31" fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="4.0" stroke-linecap="round"/>'
            # Warm-ink knuckle creases & soft fingertip highlights on both hands
            f'<g stroke="{sk["shade"]}" stroke-width="2.1" opacity="0.50" fill="none" stroke-linecap="round">'
            f'<path d="M-46 -5 Q-44 0 -46 4 M-49 6 Q-47 11 -49 15 M-44 17 Q-42 21 -44 24"/>'
            f'<path d="M52 -4 Q50 1 52 5 M55 7 Q53 12 55 16 M50 18 Q48 22 50 25"/>'
            f'</g>'
            f'<g fill="{sk["light"]}" stroke="none" opacity="0.74">'
            f'<ellipse cx="-59" cy="-1" rx="4.6" ry="2.4"/><ellipse cx="-63" cy="11" rx="4.8" ry="2.5"/>'
            f'<ellipse cx="-54" cy="21" rx="4.2" ry="2.2"/>'
            f'<ellipse cx="65" cy="1" rx="4.4" ry="2.3"/><ellipse cx="68" cy="12" rx="4.6" ry="2.4"/>'
            f'<ellipse cx="60" cy="23" rx="4.0" ry="2.1"/>'
            f'</g>'
            # 3. Sacred Meditation Oval: Left & Right Thumbs arching gently to meet tip-to-tip
            f'<path d="M-50 -6 C-42 -28 -20 -42 -2 -39 C3 -38 3 -29 -3 -28 C-17 -26 -30 -15 -36 -1" '
            f'fill="url(#{far_grad_id})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M50 -7 C42 -29 20 -42 2 -39 C-3 -38 -3 -29 3 -28 C17 -26 30 -15 36 -2" '
            f'fill="url(#{palm_grad_id})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            # Soft thumb rim highlights & delicate central tip-to-tip contact crease
            f'<path d="M-38 -15 C-28 -30 -14 -36 -4 -35" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity="0.76" stroke-linecap="round"/>'
            f'<path d="M38 -16 C28 -30 14 -36 4 -35" fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity="0.82" stroke-linecap="round"/>'
            f'<path d="M0 -39 Q0.4 -34 0 -29" fill="none" stroke="{OUT}" stroke-width="2.8" opacity="0.75" stroke-linecap="round"/>'
            # Subtle wrist bangles / rudraksha bracelets at both wrist entries
            + _wrist_ornament(-64.0, -2.0, -34.0, r_scale=0.92)
            + _wrist_ornament(64.0, -2.0, 34.0, r_scale=0.92)
        )
        inner = body

    return (
        f'<g class="dhyana-lap-hands" transform="translate({cx:.1f} {cy + micro_y:.1f}) scale({sc:.4f})">'
        f'{defs_svg}{inner}</g>'
    )


def render_meditation_asana_svg(
    cx=540.0,
    cy=1488.0,
    style="tiger_skin",
    view="front",
    facing=1,
    scale=1.0,
    uid="asn",
):
    """Render a grounded meditation seat/mat (tiger_skin, deerskin, lotus/padma_pitha, kusha, or shadow-only)
    in the warm grainy Shin-chan crayon palette."""
    cx = _safe_float_finite(cx, 540.0)
    cy = _safe_float_finite(cy, 1488.0)
    sc = max(0.15, _safe_float_finite(scale, 1.0))
    v = _norm_view(view)
    fd = 1.0 if _safe_float_finite(facing, 1.0) >= 0 else -1.0
    u = _sanitize_svg_uid(uid, default="asn")
    st = str(style or "none").strip().lower().replace("-", "_").replace(" ", "_")

    # View-aware footprint width
    rx_base = 248.0 if v == "side" else (292.0 if v == "three_quarter" else 318.0)
    ry_base = 38.0 if v == "side" else 44.0

    # Warm-sepia grounded ambient occlusion shadow beneath hips/knees
    ao_shadow = (
        f'<ellipse cx="0" cy="14" rx="{rx_base * 0.94:.1f}" ry="{ry_base * 0.62:.1f}" fill="#3a241b" opacity="0.22" stroke="none"/>'
        f'<ellipse cx="0" cy="8" rx="{rx_base * 0.76:.1f}" ry="{ry_base * 0.42:.1f}" fill="#2b1e36" opacity="0.18" stroke="none"/>'
    )

    if st in ("none", "shadow", "false", "0", ""):
        return f'<g class="meditation-asana" transform="translate({cx:.1f} {cy:.1f}) scale({sc:.4f})">{ao_shadow}</g>'

    if st in ("tiger_skin", "vyaghracharma", "tiger"):
        # Warm amber-ochre tiger pelt with organic warm-sepia stripes & scalloped fur edge
        rx, ry = rx_base, ry_base
        mat_svg = (
            f'<defs><linearGradient id="{u}_tgG" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="#f0b65a"/>'
            f'<stop offset="55%" stop-color="#df8c34"/>'
            f'<stop offset="100%" stop-color="#bc681e"/>'
            f'</linearGradient></defs>'
            f'<ellipse cx="0" cy="18" rx="{rx*1.04:.1f}" ry="{ry*0.72:.1f}" fill="#3a241b" opacity="0.24" stroke="none"/>'
            # Scalloped warm pelt silhouette
            f'<path d="M{-rx:.1f} 4 C{-rx*0.92:.1f} {-ry*0.78:.1f} {-rx*0.42:.1f} {-ry*0.92:.1f} 0 {-ry*0.86:.1f} '
            f'C{rx*0.42:.1f} {-ry*0.92:.1f} {rx*0.92:.1f} {-ry*0.78:.1f} {rx:.1f} 4 '
            f'C{rx*1.04:.1f} {ry*0.58:.1f} {rx*0.64:.1f} {ry*0.86:.1f} {rx*0.18:.1f} {ry*0.80:.1f} '
            f'Q0 {ry*0.96:.1f} {-rx*0.18:.1f} {ry*0.80:.1f} '
            f'C{-rx*0.64:.1f} {ry*0.86:.1f} {-rx*1.04:.1f} {ry*0.58:.1f} {-rx:.1f} 4 Z" '
            f'fill="url(#{u}_tgG)" stroke="{OUT}" stroke-width="6.2" stroke-linejoin="round"/>'
            # Soft cream-ochre inner belly fur edge
            f'<path d="M{-rx*0.82:.1f} 12 Q0 {ry*0.66:.1f} {rx*0.82:.1f} 12" fill="none" stroke="#f5d494" stroke-width="7.0" opacity="0.65" stroke-linecap="round"/>'
            # Organic warm-sepia tiger stripes
            f'<g fill="#3a2318" opacity="0.82" stroke="none">'
            f'<path d="M{-rx*0.78:.1f} -10 Q{-rx*0.64:.1f} 2 {-rx*0.72:.1f} 16 Q{-rx*0.58:.1f} 4 {-rx*0.66:.1f} -12 Z"/>'
            f'<path d="M{-rx*0.52:.1f} -18 Q{-rx*0.40:.1f} -2 {-rx*0.46:.1f} 20 Q{-rx*0.33:.1f} 2 {-rx*0.40:.1f} -20 Z"/>'
            f'<path d="M{-rx*0.24:.1f} -14 Q{-rx*0.14:.1f} 4 {-rx*0.20:.1f} 24 Q{-rx*0.08:.1f} 6 {-rx*0.13:.1f} -16 Z"/>'
            f'<path d="M{rx*0.24:.1f} -14 Q{rx*0.14:.1f} 4 {rx*0.20:.1f} 24 Q{rx*0.08:.1f} 6 {rx*0.13:.1f} -16 Z"/>'
            f'<path d="M{rx*0.52:.1f} -18 Q{rx*0.40:.1f} -2 {rx*0.46:.1f} 20 Q{rx*0.33:.1f} 2 {rx*0.40:.1f} -20 Z"/>'
            f'<path d="M{rx*0.78:.1f} -10 Q{rx*0.64:.1f} 2 {rx*0.72:.1f} 16 Q{rx*0.58:.1f} 4 {rx*0.66:.1f} -12 Z"/>'
            f'</g>'
            + ao_shadow
        )
    elif st in ("deerskin", "krishnajina", "deer", "mriga"):
        rx, ry = rx_base * 0.96, ry_base * 0.94
        mat_svg = (
            f'<defs><linearGradient id="{u}_drG" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="#e5be8c"/>'
            f'<stop offset="58%" stop-color="#c9935d"/>'
            f'<stop offset="100%" stop-color="#a16c3c"/>'
            f'</linearGradient></defs>'
            f'<ellipse cx="0" cy="18" rx="{rx*1.03:.1f}" ry="{ry*0.70:.1f}" fill="#3a241b" opacity="0.22" stroke="none"/>'
            f'<path d="M{-rx:.1f} 2 C{-rx*0.88:.1f} {-ry*0.84:.1f} {-rx*0.36:.1f} {-ry*0.92:.1f} 0 {-ry*0.84:.1f} '
            f'C{rx*0.36:.1f} {-ry*0.92:.1f} {rx*0.88:.1f} {-ry*0.84:.1f} {rx:.1f} 2 '
            f'C{rx*0.98:.1f} {ry*0.68:.1f} {rx*0.52:.1f} {ry*0.88:.1f} 0 {ry*0.82:.1f} '
            f'C{-rx*0.52:.1f} {ry*0.88:.1f} {-rx*0.98:.1f} {ry*0.68:.1f} {-rx:.1f} 2 Z" '
            f'fill="url(#{u}_drG)" stroke="{OUT}" stroke-width="6.0" stroke-linejoin="round"/>'
            f'<g fill="#f2dfc0" opacity="0.72" stroke="none">'
            f'<ellipse cx="{-rx*0.66:.1f}" cy="4" rx="11" ry="5.5"/>'
            f'<ellipse cx="{-rx*0.44:.1f}" cy="12" rx="9" ry="4.5"/>'
            f'<ellipse cx="{-rx*0.24:.1f}" cy="18" rx="8" ry="4"/>'
            f'<ellipse cx="{rx*0.28:.1f}" cy="16" rx="9" ry="4.5"/>'
            f'<ellipse cx="{rx*0.52:.1f}" cy="10" rx="11" ry="5.5"/>'
            f'<ellipse cx="{rx*0.70:.1f}" cy="2" rx="8.5" ry="4.2"/>'
            f'</g>'
            + ao_shadow
        )
    elif st in ("lotus", "padma", "padma_pitha", "lotus_seat"):
        # Sculpted warm rose-terracotta & cream-gold carved lotus seat (padma-pitha)
        rx, ry = rx_base * 0.96, ry_base * 1.15
        petals = []
        for idx, px in enumerate((-0.78, -0.52, -0.26, 0.0, 0.26, 0.52, 0.78)):
            x0 = px * rx
            pw = rx * 0.23
            ph = ry * (0.96 if abs(px) < 0.35 else 0.80)
            petals.append(
                f'<path d="M{x0 - pw:.1f} 2 Q{x0 - pw*0.55:.1f} {ph:.1f} {x0:.1f} {ph*1.08:.1f} '
                f'Q{x0 + pw*0.55:.1f} {ph:.1f} {x0 + pw:.1f} 2 Q{x0:.1f} {-ph*0.28:.1f} {x0 - pw:.1f} 2 Z" '
                f'fill="url(#{u}_ltG)" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M{x0:.1f} 4 L{x0:.1f} {ph*0.78:.1f}" stroke="#f5c6b8" stroke-width="3.2" opacity="0.62" stroke-linecap="round"/>'
            )
        mat_svg = (
            f'<defs><linearGradient id="{u}_ltG" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="#f3b3a6"/>'
            f'<stop offset="52%" stop-color="#df7b72"/>'
            f'<stop offset="100%" stop-color="#be5650"/>'
            f'</linearGradient></defs>'
            f'<ellipse cx="0" cy="30" rx="{rx*0.96:.1f}" ry="{ry*0.58:.1f}" fill="#3a241b" opacity="0.24" stroke="none"/>'
            f'<ellipse cx="0" cy="2" rx="{rx*0.88:.1f}" ry="{ry*0.64:.1f}" fill="{GOLD}" stroke="{OUT}" stroke-width="5.4"/>'
            + "".join(petals)
            + f'<ellipse cx="0" cy="0" rx="{rx*0.72:.1f}" ry="{ry*0.36:.1f}" fill="#f0c869" stroke="{OUT}" stroke-width="4.2"/>'
            + ao_shadow
        )
    else:
        # Woven golden-straw kusha grass meditation mat
        rx, ry = rx_base * 0.94, ry_base * 0.88
        mat_svg = (
            f'<ellipse cx="0" cy="16" rx="{rx*1.02:.1f}" ry="{ry*0.68:.1f}" fill="#3a241b" opacity="0.22" stroke="none"/>'
            f'<rect x="{-rx:.1f}" y="{-ry*0.72:.1f}" width="{rx*2:.1f}" height="{ry*1.48:.1f}" rx="20" '
            f'fill="#d6b66a" stroke="{OUT}" stroke-width="6.0"/>'
            f'<rect x="{-rx*0.92:.1f}" y="{-ry*0.52:.1f}" width="{rx*1.84:.1f}" height="{ry*1.08:.1f}" rx="12" '
            f'fill="none" stroke="#9e7a36" stroke-width="3.6" opacity="0.65"/>'
            f'<path d="M{-rx*0.86:.1f} 0 H{rx*0.86:.1f} M{-rx*0.82:.1f} 12 H{rx*0.82:.1f}" '
            f'stroke="#ead394" stroke-width="3.0" opacity="0.62" stroke-linecap="round"/>'
            + ao_shadow
        )

    return (
        f'<g class="meditation-asana" transform="translate({cx:.1f} {cy:.1f}) scale({fd * sc:.4f} {sc:.4f})">'
        f'{mat_svg}</g>'
    )


def _apply_dhyana_seated_polish(
    fig,
    state,
    view="front",
    facing=1,
    seat_style="padmasana",
    include_asana=None,
    mudra="dhyana_lap",
    phase=0.5,
    uid="dhy",
):
    """Upgrade a seated meditation Figure in-place:
      1. Strip crayon_human's legacy _dhyana() blob from hands/arms_back (preserving back-arm props)
      2. Ground the seated hips/knees with warm-sepia AO shadow + optional asana seat
      3. Add sculpted lap cloth folds & subtle upturned lotus sole warmth under the hands
      4. Inject anatomically sculpted cupped Dhyana Mudra hands synced to torso breath
    """
    if fig is None or not hasattr(fig, "layers"):
        return
    v = _norm_view(view)
    fd = 1.0 if _safe_float_finite(facing, 1.0) >= 0 else -1.0
    u = _sanitize_svg_uid(uid, default="dhy")
    mudra_k = str(mudra or "dhyana_lap").strip().lower()

    # 1. Remove legacy _dhyana() hamburger marker without touching any divine back-arm props
    for lay_k in ("hands", "arms_back"):
        lst = fig.layers.get(lay_k)
        if lst:
            fig.layers[lay_k] = [
                seg for seg in lst
                if 'cx="540" cy="1340" rx="116" ry="40"' not in seg
            ]

    # 2. Grounded warm-sepia AO contact shadow + optional asana mat in 'back' layer
    asana_cx = 540.0 + (fd * 34.0 if v == "side" else (fd * 14.0 if v == "three_quarter" else 0.0))
    asana_svg = render_meditation_asana_svg(
        cx=asana_cx,
        cy=1492.0,
        style=include_asana or "none",
        view=v,
        facing=facing,
        scale=1.0,
        uid=f"{u}_asn",
    )
    back_list = fig.layers.setdefault("back", [])
    back_list.insert(0, asana_svg)

    # 3. Sculpted lap cloth drape folds & soft under-hand shadow pocket
    sk = _resolve_skin_palette(getattr(fig, "sk", None))
    arm_dy = 0.0
    for a in getattr(fig, "arms", []) or []:
        if getattr(a, "hand", "") == "dhyana":
            arm_dy = _safe_float_finite(getattr(a, "dy", 0.0), 0.0)
            break
    lap_cx, lap_cy = _dhyana_lap_anchor(v, facing=facing, arm_dy=arm_dy)

    lap_folds = ""
    if v == "side":
        lap_folds = (
            f'<g class="dhyana-lap-folds" transform="translate({lap_cx:.1f} {lap_cy + 14:.1f}) scale({fd:.0f} 1)">'
            f'<path d="M-42 6 Q-4 20 48 10" fill="none" stroke="#3a241b" stroke-width="5.2" opacity="0.22" stroke-linecap="round"/>'
            f'<path d="M-36 20 Q6 32 58 22" fill="none" stroke="#f7eedb" stroke-width="3.4" opacity="0.34" stroke-linecap="round"/>'
            f'</g>'
        )
    elif v == "three_quarter":
        lap_folds = (
            f'<g class="dhyana-lap-folds" transform="translate({lap_cx:.1f} {lap_cy + 14:.1f}) scale({fd:.0f} 1)">'
            f'<path d="M-92 8 Q0 32 84 10" fill="none" stroke="#3a241b" stroke-width="5.8" opacity="0.22" stroke-linecap="round"/>'
            f'<path d="M-76 24 Q2 42 74 22" fill="none" stroke="#f7eedb" stroke-width="3.6" opacity="0.32" stroke-linecap="round"/>'
            f'</g>'
        )
    else:
        lap_folds = (
            f'<g class="dhyana-lap-folds" transform="translate({lap_cx:.1f} {lap_cy + 14:.1f})">'
            f'<path d="M-104 8 Q0 34 104 8" fill="none" stroke="#3a241b" stroke-width="6.0" opacity="0.22" stroke-linecap="round"/>'
            f'<path d="M-86 24 Q0 44 86 24" fill="none" stroke="#f7eedb" stroke-width="3.8" opacity="0.34" stroke-linecap="round"/>'
            f'</g>'
        )
    if str(seat_style or "padmasana").strip().lower() == "padmasana" and v == "front":
        # Subtle warm-rose lotus sole blush on upturned Padmasana soles
        lap_folds += (
            f'<g class="padmasana-sole-blush" stroke="none" opacity="0.24">'
            f'<ellipse cx="436" cy="1410" rx="28" ry="12" transform="rotate(14 436 1410)" fill="#df8a78"/>'
            f'<ellipse cx="644" cy="1410" rx="28" ry="12" transform="rotate(-14 644 1410)" fill="#df8a78"/>'
            f'</g>'
        )
    fig.layers.setdefault("lower2", []).append(lap_folds)

    # 4. Inject sculpted cupped Dhyana Mudra hands into 'hands' layer
    if mudra_k not in ("gyana", "chin", "jnana", "knees"):
        fig_jew = getattr(fig, "jewelry", ()) or ()
        is_rudra = ("rudraksha" in fig_jew) or ("shiva" in u.lower()) or ("rishi" in u.lower()) or ("valmiki" in u.lower())
        _hand_sc = 1.14 if v == "side" else 1.04
        hands_svg = render_dhyana_lap_hands_svg(
            cx=lap_cx,
            cy=lap_cy,
            view=v,
            facing=facing,
            skin=sk,
            scale=_hand_sc,
            phase=phase,
            jewelry=fig_jew,
            rudraksha=is_rudra,
            uid=f"{u}_dlh",
            include_wrist_ornaments=False,
        )
        fig.layers.setdefault("hands", []).append(hands_svg)


# 4. MEDITATE BREATHE (Devotional)
def meditate_breathe(t, view="front", facing=1, sw=140.0, canon_actor=None, seat_style="padmasana"):
    """Lotus (Padmasana) or easy cross-legged (Sukhasana) seated pose with grounded pelvis, rhythmic chest rise, peaceful mudra pulse, and soft aura.
    t in seconds (cyclic, 4.0s deep yogic breath cycle)."""
    t = _safe_t(t)
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    period = 4.0
    ph = 2.0 * math.pi * (t / period)
    breath = 0.5 - 0.5 * math.cos(ph)
    sub_pulse = 0.5 + 0.5 * math.sin(ph * 2.0 - 0.4)

    # Keep seated pelvis & knees grounded on the mat (bob=0.0); chest rise comes from ground-pivoted squash_y + arm_dy + head_nod_dy
    bob = 0.0
    sx, sy = anim.squash_stretch(0.026 * (breath - 0.35), max_delta=0.036)
    head_tilt = 1.4 * math.sin(ph * 0.5)
    head_nod_dy = -3.0 * breath

    arms, arm_dy = _dhyana_lap_arm_poses(
        view=v, facing=facing, sw=sw, breath=breath, mudra="dhyana_lap", sway=0.0,
    )

    _seat_legs = {"seat_style": seat_style} if seat_style and seat_style != "padmasana" else None
    return _apply_canon_to_state(dict(
        action="meditate_breathe",
        arms=arms,
        legs=_seat_legs,
        pose="seat",
        bob=round(bob, 2),
        dx=0.0,
        lean=0.0,
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        eyes="closed",
        mouth="soft",
        lid=1.0,
        gaze=(0.0, 2.0),
        brow_dy=round(-1.2 * breath, 2),
        hair_sway=round(1.8 * math.sin(ph - 0.6), 2),
        cloth_sway=round(1.2 * math.sin(ph - 0.5), 2),
        pallu_sway=round(2.4 * math.sin(ph - 0.7), 2),
        neck_sway=round(1.0 * math.sin(ph - 0.5), 2),
        jewel_sway=(1.5 * breath, 1.2 * breath),
        fx_hook=("meditate_aura", dict(t=t, breath=breath, sub_pulse=sub_pulse, phase=(t / period) % 1.0, seat_style=seat_style)),
    ), canon_actor, view=view, facing=facing)


# 5. PROSTRATE PRANAM (Devotional)
def prostrate_pranam(u, view="side", facing=1, sw=140.0, canon_actor=None):
    """Smooth kneel -> reverent forward bow -> settle.
    u in [0, 1] (one-shot humble prostration / pranam)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.38:
        ku = u / 0.38
        ks = anim.kneel_stand(ku, from_pose="stand", to_pose="kneel", direction=int(fd))
        pose = ks["pose"]
        bob = ks["dy"]
        lean = ks["lean"] if v != "front" else 2.5 * math.sin(math.pi * ku)
        head_nod_dy = ks["head_nod_dy"]
        head_tilt = (fd * 8.0 if v != "front" else 4.0) * ku
        sx, sy = ks["squash_x"], ks["squash_y"]
        if v == "side" and ks["legs"] is not None:
            # Strip "profile" so _arms_side keeps full elbow control
            legs = {
                "L": dict(thigh=round(fd * ks["legs"]["L"]["thigh"], 2), shin=round(fd * ks["legs"]["L"]["shin"], 2), foot=ks["legs"]["L"]["foot"], lift=0.0),
                "R": dict(thigh=round(fd * ks["legs"]["R"]["thigh"], 2), shin=round(fd * ks["legs"]["R"]["shin"], 2), foot=ks["legs"]["R"]["foot"], lift=0.0),
            }
        else:
            legs = None
        k_bow = 0.0
    else:
        pose = "kneel"
        legs = None
        bu = _clamp01((u - 0.38) / 0.40)
        k_bow = _smoothstep(bu)
        settle = math.sin(math.pi * max(0.0, (u - 0.78) / 0.22)) * 0.015 if u >= 0.78 else 0.0
        bob = 155.0 + 48.0 * k_bow + 4.0 * settle
        lean = (fd * (34.0 * k_bow)) if v != "front" else (5.0 * k_bow)
        head_nod_dy = 12.0 + 22.0 * k_bow
        head_tilt = (fd * (8.0 + 16.0 * k_bow)) if v != "front" else (10.0 * k_bow)
        sx, sy = anim.squash_stretch(-0.042 * k_bow - settle, max_delta=0.06)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * _lerp(105.0, 205.0, k_bow)
        ty = _lerp(1110.0, 1265.0, k_bow)
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 10.0, ty - 6.0, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="flat", back=True),
            Arm(near_sd, u_n, f_n, hand="flat", back=False),
        ]
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        if k_bow < 0.25:
            uL, fL = _arm_ik_front("L", 522.0, 1104.0, sw=sw_eff, prefer="down")
            uR, fR = _arm_ik_front("R", 558.0, 1104.0, sw=sw_eff, prefer="down")
            arms = [Arm("L", uL, fL, hand="namaste"), Arm("R", uR, fR, hand="namaste")]
        else:
            kb = (k_bow - 0.25) / 0.75
            uL, fL = _arm_ik_front("L", _lerp(520.0, 445.0, kb), _lerp(1105.0, 1340.0, kb), sw=sw_eff, prefer="down")
            uR, fR = _arm_ik_front("R", _lerp(560.0, 635.0, kb), _lerp(1105.0, 1340.0, kb), sw=sw_eff, prefer="down")
            arms = [Arm("L", uL, fL, hand="flat"), Arm("R", uR, fR, hand="flat")]

    return _apply_canon_to_state(dict(
        action="prostrate_pranam",
        arms=arms,
        legs=legs,
        pose=pose,
        bob=round(bob, 2),
        dx=round(-fd * 38.0 * k_bow, 2) if v != "front" else 0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="soft",
        lid=round(0.25 + 0.72 * min(1.0, u * 1.6), 3),
        gaze=(fd * 3.0 if v != "front" else 0.0, 6.0),
        brow_dy=1.5,
        hair_sway=round(-fd * 14.0 * k_bow, 2),
        cloth_sway=round(-fd * 8.0 * k_bow, 2),
        pallu_sway=round(-fd * 14.0 * k_bow, 2),
        neck_sway=round(-fd * 6.0 * k_bow, 2),
        jewel_sway=(-8.0 * k_bow, -7.0 * k_bow),
        fx_hook=None,
    ), canon_actor, view=view, facing=facing)


# 6. POINT DRAMATIC (Everyday / Storytelling)
def point_dramatic(u, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Pull-back anticipation -> crisp extended pointing arm + leaning torso + focused gaze.
    u in [0, 1] (one-shot dramatic accusation/direction)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.26:
        k_ant = math.sin(math.pi * 0.5 * (u / 0.26))
        k_ext = 0.0
        peak_fx = 0.0
    elif u < 0.52:
        t_s = (u - 0.26) / 0.26
        k_ant = 1.0 - _smoothstep(t_s)
        k_ext = anim.EASE["overshoot"](t_s)
        peak_fx = math.sin(math.pi * _clamp01((t_s - 0.30) / 0.70)) if t_s > 0.30 else 0.0
    else:
        k_ant = 0.0
        k_ext = 1.0 + 0.02 * math.sin((u - 0.52) * 14.0) * math.exp(-4.0 * (u - 0.52))
        peak_fx = max(0.0, 1.0 - (u - 0.52) / 0.36)

    bob = 11.0 * k_ant - 5.0 * min(1.0, k_ext)
    lean = fd * (-8.5 * k_ant + 10.5 * k_ext) if v != "front" else (-4.5 * k_ant + 6.0 * k_ext)
    head_tilt = fd * (-5.5 * k_ant + 3.5 * k_ext)
    head_nod_dy = 4.0 * k_ant - 2.0 * min(1.0, k_ext)
    sx, sy = anim.squash_stretch(-0.048 * k_ant + 0.036 * min(1.0, k_ext) * (1.0 - 0.6 * max(0.0, (u - 0.52) / 0.48)), max_delta=0.06)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx_ant, ty_ant = 540.0 + fd * 40.0, 1020.0
        tx_ext, ty_ext = 540.0 + fd * 355.0, 950.0
        tx = _lerp(tx_ant, tx_ext, _clamp01(k_ext))
        ty = _lerp(ty_ant, ty_ext, _clamp01(k_ext))
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, 540.0 - fd * (40.0 + 30.0 * _clamp01(k_ext)), 1265.0, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="fist", back=True),
            Arm(near_sd, u_n, f_n, hand="open" if k_ext > 0.35 else "fist", back=False),
        ]
        point_arm_idx = 1
    else:
        t_e = _clamp01(k_ext)
        # Keep pointing hand cleanly framed inside canvas with dynamic heroic angle!
        uR = _lerp(14.0 - 18.0 * k_ant, 76.0, t_e)
        fR = _lerp(-18.0 - 52.0 * k_ant, 86.0, t_e)
        uL = _lerp(12.0, 34.0, t_e)
        fL = _lerp(6.0, -38.0, t_e)
        arms = [
            Arm("L", uL, fL, hand="fist"),
            Arm("R", uR, fR, hand="open" if k_ext > 0.35 else "fist", ul=188, fl=184),
        ]
        point_arm_idx = 1

    legs = None
    if v == "side":
        stride = 55.0 * _clamp01(k_ext)
        th_f, sh_f = anim._leg_ik(stride, 520.0)
        th_b, sh_b = anim._leg_ik(-stride * 0.9, 525.0)
        legs = {
            "L": dict(thigh=round(th_f, 2), shin=round(sh_f, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th_b, 2), shin=round(sh_b, 2), foot=round(10.0 * _clamp01(k_ext), 2), lift=0.0),
        }

    # Shift figure slightly back so the dramatic extended pointing hand & burst lines stay 100% in frame!
    dx_shift = -fd * 92.0 * _clamp01(k_ext) - fd * 12.0 * k_ant
    return _apply_canon_to_state(dict(
        action="point_dramatic",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx_shift, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="stern",
        mouth="ah" if (0.36 <= u <= 0.68) else "stern",
        lid=0.0,
        gaze=(round(fd * (4.0 + 7.5 * _clamp01(k_ext)), 2), -1.0),
        brow_dy=round(4.5 * _clamp01(k_ext) + 2.0 * k_ant, 2),
        hair_sway=round(-fd * (14.0 * _clamp01(k_ext) - 8.0 * k_ant), 2),
        cloth_sway=round(-fd * 9.5 * _clamp01(k_ext), 2),
        pallu_sway=round(-fd * 15.0 * _clamp01(k_ext), 2),
        neck_sway=round(-fd * 6.0 * _clamp01(k_ext), 2),
        jewel_sway=(-9.0 * _clamp01(k_ext), -7.5 * _clamp01(k_ext)),
        fx_hook=("point_dramatic", dict(arm_idx=point_arm_idx, intensity=peak_fx)),
    ), canon_actor, view=view, facing=facing)


# 7. WAVE GREET (Everyday)
def wave_greet(phase, view="front", facing=1, sw=140.0, canon_actor=None):
    """Warm elbow-lead friendly hand wave with smiling tilt & blink.
    phase in [0, 1] (cyclic, 2 friendly waves per cycle)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    w_up = math.sin(2.0 * math.pi * p * 2.0)
    w_fo = math.sin(2.0 * math.pi * (p * 2.0 - 0.14))

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        u_fwd = 72.0 + 9.0 * w_up
        f_fwd = 148.0 + 26.0 * w_fo
        arms = [
            _side_arm(far_sd, 8.0, 22.0, facing=facing, hand="rest", back=True),
            _side_arm(near_sd, u_fwd, f_fwd, facing=facing, hand="open", back=False),
        ]
    else:
        uR = 104.0 + 10.0 * w_up
        fR = 162.0 + 28.0 * w_fo
        uL = 14.0 - 3.0 * w_up
        fL = 6.0 - 4.0 * w_fo
        arms = [Arm("L", uL, fL, hand="rest"), Arm("R", uR, fR, hand="open")]

    bob = -4.5 * abs(w_up)
    lean = -3.2 - 2.2 * w_up if v != "side" else fd * (2.5 + 1.8 * w_up)
    head_tilt = -6.5 + 4.2 * w_fo
    head_nod_dy = 2.5 * (1.0 - abs(w_up))
    bl = anim.pulse(p, 0.58, 0.14)
    sx, sy = anim.squash_stretch(0.018 * abs(w_up), max_delta=0.035)

    return _apply_canon_to_state(dict(
        action="wave_greet",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="joy",
        mouth="smile",
        lid=round(0.88 * bl, 3),
        blink=round(bl, 3),
        gaze=(round(fd * 3.0 if v != "front" else 1.5 * w_up, 2), -1.0),
        brow_dy=round(-3.0 - 1.5 * abs(w_up), 2),
        hair_sway=round(-5.0 * w_fo, 2),
        cloth_sway=round(-3.5 * w_fo, 2),
        pallu_sway=round(-6.5 * w_fo, 2),
        neck_sway=round(-3.0 * w_fo, 2),
        jewel_sway=(-6.0 * w_fo, -5.0 * w_fo),
        fx_hook=None,
    ), canon_actor, view=view, facing=facing)


# 8. PICK UP OBJECT (Everyday)
def pick_up_object(u, view="side", facing=1, sw=140.0, canon_actor=None):
    """Knee-bend crouch -> reach down -> lift brass kalasha with weight anticipation & settle.
    u in [0, 1] (one-shot)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.34:
        k_crouch = _smoothstep(u / 0.34)
        k_lift = 0.0
        weight_dip = 0.0
    elif u < 0.48:
        k_crouch = 1.0
        k_lift = 0.0
        weight_dip = math.sin(math.pi * ((u - 0.34) / 0.14))
    elif u < 0.84:
        t_l = (u - 0.48) / 0.36
        k_crouch = 1.0 - _smoothstep(t_l)
        k_lift = _smoothstep(t_l)
        weight_dip = 0.0
    else:
        t_s = (u - 0.84) / 0.16
        k_crouch = 0.0
        k_lift = 1.0
        weight_dip = 0.18 * math.sin(math.pi * t_s)

    held = (u >= 0.40)
    crouch_dy = 205.0 * k_crouch + 14.0 * weight_dip
    bob = crouch_dy
    lean = (fd * (22.0 * k_crouch + 5.0 * weight_dip - 3.0 * k_lift * (1.0 - k_crouch))) if v != "front" else (4.0 * k_crouch)
    head_tilt = (fd * (12.0 * k_crouch - 3.0 * k_lift)) if v != "front" else (5.0 * k_crouch)
    head_nod_dy = 14.0 * k_crouch
    sx, sy = anim.squash_stretch(-0.055 * k_crouch - 0.032 * weight_dip + 0.030 * math.sin(math.pi * k_lift), max_delta=0.07)

    # Omit "profile" key in side-view legs so _arms_side retains full forward elbow IK!
    hip_h = max(310.0, 535.0 - crouch_dy)
    if v == "side":
        th_l, sh_l = anim._leg_ik(42.0 * k_crouch, hip_h)
        th_r, sh_r = anim._leg_ik(-36.0 * k_crouch, hip_h)
        legs = {
            "L": dict(thigh=round(th_l, 2), shin=round(sh_l, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th_r, 2), shin=round(sh_r, 2), foot=round(14.0 * k_crouch, 2), lift=0.0),
        }
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx_reach = 540.0 + fd * _lerp(95.0, 178.0, k_crouch)
        ty_reach = _lerp(1290.0, 1345.0, k_crouch)
        if held:
            tx_hold = 540.0 + fd * 145.0
            ty_hold = 1175.0
            tx = _lerp(tx_reach, tx_hold, k_lift)
            ty = _lerp(ty_reach, ty_hold, k_lift)
        else:
            tx, ty = tx_reach, ty_reach
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, is_far=False)
        tx_f = 540.0 + fd * _lerp(35.0, 135.0, k_lift)
        ty_f = _lerp(1310.0, 1185.0, k_lift)
        u_f, f_f = _arm_ik_side(far_sd, tx_f, ty_f, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="grip" if held else "rest", back=True),
            Arm(near_sd, u_n, f_n, hand="grip" if held else "open", back=False),
        ]
        grab_arm_idx = 1
    else:
        bend = 26.0 * k_crouch
        legs = {
            "L": dict(thigh=round(4.0 + bend, 2), shin=round(-2.0 - bend * 0.88, 2), lift=0.0),
            "R": dict(thigh=round(4.0 + bend, 2), shin=round(-2.0 - bend * 0.88, 2), lift=0.0),
        }
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        if not held:
            tx = _lerp(660.0, 620.0, k_crouch)
            ty = _lerp(1320.0, 1365.0, k_crouch)
        else:
            tx = _lerp(620.0, 588.0, k_lift)
            ty = _lerp(1365.0, 1170.0, k_lift)
        uR, fR = _arm_ik_front("R", tx, ty, sw=sw_eff, prefer="down")
        uL, fL = _arm_ik_front("L", _lerp(425.0, 488.0, k_lift), _lerp(1310.0, 1182.0, k_lift), sw=sw_eff, prefer="down")
        arms = [
            Arm("L", uL, fL, hand="grip" if k_lift > 0.5 else "rest"),
            Arm("R", uR, fR, hand="grip" if held else "open"),
        ]
        grab_arm_idx = 1

    return _apply_canon_to_state(dict(
        action="pick_up_object",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm" if not held else "smile",
        mouth="mm" if weight_dip > 0.35 else "smile",
        lid=0.12 * k_crouch,
        gaze=(fd * 4.0 if v != "front" else 2.5, round(6.5 * k_crouch, 2)),
        brow_dy=round(2.5 * weight_dip - 1.5 * k_lift, 2),
        hair_sway=round(-fd * 10.0 * k_crouch, 2),
        cloth_sway=round(-fd * 6.0 * k_crouch, 2),
        pallu_sway=round(-fd * 11.0 * k_crouch, 2),
        neck_sway=round(-fd * 5.0 * k_crouch, 2),
        jewel_sway=(-6.0 * k_crouch, -5.0 * k_crouch),
        fx_hook=("pick_up_kalasha", dict(held=held, arm_idx=grab_arm_idx, k_crouch=k_crouch, k_lift=k_lift)),
    ), canon_actor, view=view, facing=facing)


# 9. LAUGH HEARTY (Everyday)
def laugh_hearty(phase, view="front", facing=1, sw=140.0, canon_actor=None):
    """Head tilted back, rhythmic shoulder bounce, open laughing mouth, happy arc eyes.
    phase in [0, 1] (cyclic, 3 hearty ha-ha-ha bounces per cycle)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    # Expressive rhythmic ha-ha-ha bursts with big readable shoulder/head bounce
    ha = abs(math.sin(3.0 * math.pi * p))
    ha_lag = abs(math.sin(3.0 * math.pi * (p - 0.06)))
    big = 0.5 + 0.5 * math.sin(2.0 * math.pi * p)

    bob = -14.0 * ha
    lean = -fd * (7.5 + 5.5 * ha) if v != "front" else (4.2 * math.sin(2.0 * math.pi * p))
    head_tilt = (-fd * (12.0 + 9.0 * ha)) if v != "front" else (-6.0 - 9.0 * ha)
    head_nod_dy = -10.0 * ha
    sh_dy = -22.0 * ha
    sx, sy = anim.squash_stretch(0.045 * (ha - 0.45), max_delta=0.06)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        u_n, f_n = _arm_ik_side(near_sd, 540.0 + fd * (92.0 + 16.0 * ha_lag), 1185.0 - 18.0 * ha_lag, facing=facing, dy=sh_dy, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, 540.0 + fd * (115.0 + 20.0 * ha), 1120.0 - 24.0 * ha, facing=facing, dy=sh_dy, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="open", dy=sh_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="open", dy=sh_dy, back=False),
        ]
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        # Left hand holds laughing belly, Right arm swings out cheerfully with rhythmic bounce!
        uL, fL = _arm_ik_front("L", 495.0, 1215.0 - 18.0 * ha_lag, sw=sw_eff, dy=sh_dy, prefer="down")
        uR = 46.0 + 18.0 * ha
        fR = 112.0 + 26.0 * ha_lag
        arms = [
            Arm("L", uL, fL, hand="flat", dy=sh_dy),
            Arm("R", uR, fR, hand="open", dy=sh_dy),
        ]

    return _apply_canon_to_state(dict(
        action="laugh_hearty",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="laugh",
        eyes="arc",
        mouth="laugh" if ha > 0.22 else "grin",
        lid=0.0,
        gaze=(0.0, -2.0),
        brow_dy=round(-4.5 - 3.5 * ha, 2),
        hair_sway=round(9.5 * ha_lag * (1 if big > 0.5 else -1), 2),
        cloth_sway=round(5.0 * math.sin(6.0 * math.pi * p), 2),
        pallu_sway=round(9.0 * math.sin(6.0 * math.pi * p - 0.4), 2),
        neck_sway=round(4.5 * ha_lag, 2),
        jewel_sway=(10.0 * ha, -9.5 * ha),
        fx_hook=("laugh_lines", dict(phase=p)),
    ), canon_actor, view=view, facing=facing)


# 10. CRY WIPE TEARS (Everyday / Dramatic)
def cry_wipe_tears(phase, view="front", facing=1, sw=140.0, canon_actor=None):
    """Hand rising to cheek, trembling shoulders, animated falling teardrop & sad brows.
    phase in [0, 1] (cyclic)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    # Rhythmic sobbing shoulder tremble + catch-breath chest rise + wrist-lag cheek wipe arc
    sob = math.sin(2.0 * math.pi * p * 4.0)
    wipe = 0.5 - 0.5 * math.cos(2.0 * math.pi * p)  # 0 -> 1 -> 0 smooth wipe
    wipe_lag = 0.5 - 0.5 * math.cos(2.0 * math.pi * (p - 0.06))
    wipe_vel = math.sin(2.0 * math.pi * p)
    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(p, cycles=2.0, chest_amp=3.0, shoulder_amp=3.6, sq_amp=0.011)
    tremble_dy = round(9.5 * abs(sob) + 4.0 + sh_breath_dy, 2)
    bob = 8.0 + 5.5 * abs(sob) + chest_bob
    lean = fd * (5.5 + 2.2 * abs(sob)) if v != "front" else (-2.5 + 1.5 * sob)
    head_tilt = (fd * (7.0 + 2.5 * sob)) if v != "front" else (-8.5 + 2.8 * sob)
    head_nod_dy = 9.0 + 4.0 * abs(sob) - 1.5 * breath_b
    sx, sy = anim.squash_stretch(-0.028 - 0.018 * abs(sob) + breath_sq, max_delta=0.055)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * (94.0 - 16.0 * wipe_lag)
        ty = 890.0 - 78.0 * wipe_lag + 4.0 * sob
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=tremble_dy, is_far=False)
        u_n, f_n = _apply_wrist_lag_side(near_sd, u_n, f_n, vel=wipe_vel, facing=facing, lag_deg=8.0)
        u_f, f_f = _arm_ik_side(far_sd, 540.0 + fd * 72.0, 1185.0, facing=facing, dy=tremble_dy, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="flat", dy=tremble_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="flat", dy=tremble_dy, back=False),
        ]
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        # Direct smooth angles (zero IK branch flip): elbow leads gently while wrist/forearm lingers softly at cheek
        uR = 24.0 + 14.0 * wipe
        fR = -124.0 - 30.0 * wipe_lag + 2.5 * sob
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=wipe_vel, lag_deg=6.5)
        uL, fL = _arm_ik_front("L", 492.0, 1152.0, sw=sw_eff, dy=tremble_dy, prefer="down")
        arms = [
            Arm("L", uL, fL, hand="flat", dy=tremble_dy),
            Arm("R", uR, fR, hand="flat", dy=tremble_dy),
        ]

    return _apply_canon_to_state(dict(
        action="cry_wipe_tears",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="sad",
        mouth="wobble" if abs(sob) > 0.40 else "sad",
        lid=0.46,
        gaze=(0.0, 5.5),
        brow_dy=round(2.5 + 1.4 * abs(sob), 2),
        hair_sway=round(3.5 * sob, 2),
        cloth_sway=round(2.5 * sob, 2),
        pallu_sway=round(4.5 * sob, 2),
        neck_sway=round(2.5 * sob, 2),
        jewel_sway=(4.2 * sob, -4.2 * sob),
        fx_hook=("teardrops", dict(phase=p)),
    ), canon_actor, view=view, facing=facing)


# 11. SIT STAND CHAIR (Everyday)
def sit_stand_chair(u, view="side", facing=1, sw=140.0, mode="cycle", canon_actor=None):
    """Smooth side/3-4 sit-down and stand-up with weight shift on a carved wooden chair.
    u in [0, 1]. mode='cycle' (sit 0->0.44, hold 0.44->0.56, stand 0.56->1.0) | 'sit' | 'stand'."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if mode == "sit":
        t_sit = _smoothstep(u)
        shift_bell = math.sin(math.pi * u)
    elif mode == "stand":
        t_sit = 1.0 - _smoothstep(u)
        shift_bell = math.sin(math.pi * u)
    else:
        if u < 0.44:
            k = u / 0.44
            t_sit = _smoothstep(k)
            shift_bell = math.sin(math.pi * k)
        elif u < 0.56:
            t_sit = 1.0
            shift_bell = 0.0
        else:
            k = (u - 0.56) / 0.44
            t_sit = 1.0 - _smoothstep(k)
            shift_bell = math.sin(math.pi * k)

    bob = 212.0 * t_sit
    dx = -fd * 78.0 * t_sit if v != "front" else 0.0
    lean = (fd * (16.5 * shift_bell - 2.0 * t_sit)) if v != "front" else (2.5 * shift_bell)
    head_tilt = fd * (4.5 * shift_bell)
    head_nod_dy = 7.0 * shift_bell
    sx, sy = anim.squash_stretch(-0.042 * shift_bell - 0.015 * t_sit, max_delta=0.06)

    hip_h = 538.0 - bob
    if v == "side":
        foot_dx_f = 128.0 * t_sit + 10.0
        foot_dx_b = 104.0 * t_sit - 8.0
        th_l, sh_l = anim._leg_ik(foot_dx_f, hip_h)
        th_r, sh_r = anim._leg_ik(foot_dx_b, hip_h)
        # Omit "profile" key so _arms_side keeps full elbow articulation!
        legs = {
            "L": dict(thigh=round(th_l, 2), shin=round(sh_l, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th_r, 2), shin=round(sh_r, 2), foot=0.0, lift=0.0),
        }
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * (48.0 + 105.0 * t_sit + 28.0 * shift_bell)
        ty = 1315.0 - 55.0 * t_sit - 25.0 * shift_bell
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 12.0, ty - 6.0, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="rest", back=True),
            Arm(near_sd, u_n, f_n, hand="rest", back=False),
        ]
    else:
        bend = 28.0 * t_sit
        legs = {
            "L": dict(thigh=round(4.0 + bend, 2), shin=round(-2.0 - bend * 0.9, 2), lift=0.0),
            "R": dict(thigh=round(4.0 + bend, 2), shin=round(-2.0 - bend * 0.9, 2), lift=0.0),
        }
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        uL, fL = _arm_ik_front("L", _lerp(412.0, 465.0, t_sit), _lerp(1330.0, 1255.0, t_sit), sw=sw_eff, prefer="down")
        uR, fR = _arm_ik_front("R", _lerp(668.0, 615.0, t_sit), _lerp(1330.0, 1255.0, t_sit), sw=sw_eff, prefer="down")
        arms = [Arm("L", uL, fL, hand="rest"), Arm("R", uR, fR, hand="rest")]

    return _apply_canon_to_state(dict(
        action="sit_stand_chair",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="smile",
        lid=0.0,
        gaze=(fd * 4.0 if v != "front" else 0.0, round(2.5 * shift_bell, 2)),
        brow_dy=0.0,
        hair_sway=round(-fd * 8.0 * shift_bell, 2),
        cloth_sway=round(-fd * 5.0 * shift_bell, 2),
        pallu_sway=round(-fd * 9.0 * shift_bell, 2),
        neck_sway=round(-fd * 4.0 * shift_bell, 2),
        jewel_sway=(-5.0 * shift_bell, -4.0 * shift_bell),
        fx_hook=("wooden_chair", dict(t_sit=t_sit)),
    ), canon_actor, view=view, facing=facing)


# 12. STEP UP STAIRS (Everyday / Devotional temple plinth)
def step_up_stairs(phase, view="side", facing=1, sw=140.0, canon_actor=None):
    """Climbing/stepping up onto a carved temple plinth/step with grounded foot placement.
    phase in [0, 1] (one full climb step up onto the plinth)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    step_h = 108.0
    if p < 0.38:
        k_lead = _smoothstep(p / 0.38)
        body_rise = 0.0
        body_dx = 22.0 * k_lead
        l_dx = _lerp(-18.0, 118.0, k_lead)
        l_y = step_h * k_lead + 55.0 * math.sin(math.pi * k_lead)
        l_lift = 0.55 * math.sin(math.pi * k_lead)
        r_dx = -28.0 - 14.0 * k_lead
        r_y = 0.0
        r_lift = 0.0
        r_pitch = 8.0 * k_lead
        l_pitch = -10.0 * math.sin(math.pi * k_lead)
        lean_amt = 5.5 + 4.5 * k_lead
    elif p < 0.72:
        k_rise = _smoothstep((p - 0.38) / 0.34)
        body_rise = step_h * k_rise
        body_dx = _lerp(22.0, 120.0, k_rise)
        l_dx = 140.0 - body_dx
        l_y = step_h - body_rise
        l_lift = 0.0
        l_pitch = 0.0
        r_dx = _lerp(-42.0, -76.0, k_rise)
        r_y = _lerp(0.0, 28.0, max(0.0, (k_rise - 0.55) / 0.45)) - body_rise
        r_lift = 0.25 * max(0.0, (k_rise - 0.55) / 0.45)
        r_pitch = 24.0 * k_rise
        lean_amt = 10.0 - 3.5 * k_rise
    else:
        k_trail = _smoothstep((p - 0.72) / 0.28)
        body_rise = step_h
        body_dx = _lerp(120.0, 148.0, k_trail)
        l_dx = 140.0 - body_dx
        l_y = 0.0
        l_lift = 0.0
        l_pitch = 0.0
        r_dx = _lerp(-76.0, 16.0, k_trail)
        r_y = _lerp(-80.0, 0.0, k_trail) + 46.0 * math.sin(math.pi * k_trail)
        r_lift = 0.48 * math.sin(math.pi * k_trail)
        r_pitch = 16.0 * (1.0 - k_trail)
        lean_amt = 6.5 - 4.0 * k_trail

    hip_h = 524.0
    th_l, sh_l = anim._leg_ik(l_dx, max(295.0, hip_h - l_y))
    th_r, sh_r = anim._leg_ik(r_dx, max(295.0, hip_h - r_y))

    # Natural arm-leg counter-swing with forearm/wrist lag (opposite arm drives forward as lead leg climbs)
    sw_arm = math.sin(2.0 * math.pi * p)
    sw_arm_lag = math.sin(2.0 * math.pi * (p - 0.08))
    stride_bob = 5.5 * (0.5 + 0.5 * math.cos(4.0 * math.pi * p))

    if v == "side":
        legs = {
            "L": dict(thigh=round(th_l, 2), shin=round(sh_l, 2), foot=round(l_pitch, 2), lift=round(l_lift, 3)),
            "R": dict(thigh=round(th_r, 2), shin=round(sh_r, 2), foot=round(r_pitch, 2), lift=round(r_lift, 3)),
        }
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        # Counter-swing: far arm swings opposite near leg, with forearm lag on recovery
        arms = [
            _side_arm(far_sd, 12.0 + 26.0 * sw_arm, 42.0 + 30.0 * sw_arm_lag, facing=facing, hand="rest", back=True),
            _side_arm(near_sd, 12.0 - 24.0 * sw_arm, 42.0 - 26.0 * sw_arm_lag, facing=facing, hand="rest", back=False),
        ]
    else:
        legs = {
            "L": dict(thigh=round(4.0 + 18.0 * l_lift, 2), shin=round(-2.0 - 12.0 * l_lift, 2), lift=round(l_lift, 3)),
            "R": dict(thigh=round(4.0 + 18.0 * r_lift, 2), shin=round(-2.0 - 12.0 * r_lift, 2), lift=round(r_lift, 3)),
        }
        arms = [
            Arm("L", round(16.0 - 15.0 * sw_arm, 2), round(12.0 - 14.0 * sw_arm_lag, 2), hand="rest"),
            Arm("R", round(16.0 + 15.0 * sw_arm, 2), round(12.0 + 14.0 * sw_arm_lag, 2), hand="rest"),
        ]

    bob = -body_rise - 6.0 * math.sin(2.0 * math.pi * p) + stride_bob
    sx, sy = anim.squash_stretch(0.025 * math.sin(2.0 * math.pi * p) - 0.018 * (0.5 + 0.5 * math.cos(4.0 * math.pi * p)), max_delta=0.05)

    return _apply_canon_to_state(dict(
        action="step_up_stairs",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=round(fd * body_dx, 2) if v != "front" else 0.0,
        lean=round(fd * lean_amt, 2) if v != "front" else round(2.5 * math.sin(2.0 * math.pi * p), 2),
        head_tilt=round(fd * (-1.5 + 2.0 * math.cos(2.0 * math.pi * p)), 2),
        head_nod_dy=round(3.0 * abs(math.sin(2.0 * math.pi * p)), 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="smile",
        lid=0.0,
        gaze=(fd * 4.5 if v != "front" else 0.0, 2.0 if p < 0.35 else -1.0),
        brow_dy=0.0,
        hair_sway=round(-fd * (5.0 + 5.0 * math.sin(2.0 * math.pi * p)), 2),
        cloth_sway=round(-fd * 5.0 * math.sin(2.0 * math.pi * p), 2),
        pallu_sway=round(-fd * 8.5 * math.sin(2.0 * math.pi * p - 0.3), 2),
        neck_sway=round(-fd * 3.5 * math.sin(2.0 * math.pi * p), 2),
        jewel_sway=(-4.5 * math.sin(2.0 * math.pi * p), -3.5 * math.sin(2.0 * math.pi * p)),
        fx_hook=("temple_steps", dict(body_dx=body_dx, body_rise=body_rise)),
    ), canon_actor, view=view, facing=facing)



# 13. SIT PADMASANA CHANT (Mythological / Devotional)
def sit_padmasana_chant(t, view="front", facing=1, sw=140.0, canon_actor=None, seat_style="padmasana"):
    """Seated lotus chanting with grounded pelvis, rhythmic breathing, gentle hand mudra sway & subtle mantra shimmer.
    t in seconds (cyclic, 3.6s mantra breath & syllable cadence)."""
    t = _safe_t(t)
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    period = 3.6
    ph = 2.0 * math.pi * (t / period)
    breath = 0.5 - 0.5 * math.cos(ph)
    chant_wave = 0.5 + 0.5 * math.sin(2.0 * math.pi * (t / 0.9))
    mudra_sway = math.sin(ph * 0.5)

    # Grounded seated pelvis (bob=0.0); breath expansion pivots cleanly from the ground contact plane
    bob = 0.0
    sx, sy = anim.squash_stretch(0.024 * (breath - 0.35), max_delta=0.034)
    head_tilt = 2.2 * mudra_sway
    head_nod_dy = -2.5 * breath + 2.0 * chant_wave
    arms, arm_dy = _dhyana_lap_arm_poses(
        view=v, facing=facing, sw=sw, breath=breath, mudra="dhyana_lap", sway=mudra_sway * 0.5,
    )

    # Soft chanting mouth cycle ("oh" -> "ah" -> "mm")
    mouth_cur = "oh" if chant_wave > 0.62 else ("ah" if chant_wave > 0.30 else "mm")

    _seat_legs = {"seat_style": seat_style} if seat_style and seat_style != "padmasana" else None
    return _apply_canon_to_state(dict(
        action="sit_padmasana_chant",
        arms=arms,
        legs=_seat_legs,
        pose="seat",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(1.2 * mudra_sway, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        eyes="closed",
        mouth=mouth_cur,
        lid=1.0,
        gaze=(0.0, 2.0),
        brow_dy=round(-1.5 * breath, 2),
        hair_sway=round(2.0 * math.sin(ph - 0.5), 2),
        cloth_sway=round(1.5 * math.sin(ph - 0.4), 2),
        pallu_sway=round(2.8 * math.sin(ph - 0.6), 2),
        neck_sway=round(1.2 * math.sin(ph - 0.4), 2),
        jewel_sway=(1.8 * breath, 1.5 * breath),
        fx_hook=("padmasana_chant", dict(t=t, breath=breath, chant=chant_wave)),
    ), canon_actor, view=view, facing=facing)


# 14. POUR ABHISHEKAM (Mythological / Devotional)
def pour_abhishekam(u, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Tilting sacred brass kalasha pot pouring a shimmering milk/water stream onto a sacred lingam/basin.
    u in [0, 1] (one-shot devotional abhishekam pouring arc)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.22:
        k_lift = _smoothstep(u / 0.22)
        k_pour = 0.0
    elif u < 0.84:
        k_lift = 1.0
        k_pour = _smoothstep(min(1.0, (u - 0.22) / 0.20))
    else:
        k_lift = 1.0
        k_pour = 1.0 - 0.72 * _smoothstep((u - 0.84) / 0.16)

    tilt_deg = fd * (60.0 * k_pour) if v != "front" else (56.0 * k_pour)
    bob = -4.0 * k_lift + 8.0 * k_pour
    lean = (fd * (8.5 * k_pour)) if v != "front" else (3.5 * k_pour)
    head_tilt = (fd * (8.0 * k_pour)) if v != "front" else (5.0 * k_pour)
    head_nod_dy = 9.0 * k_pour
    sx, sy = anim.squash_stretch(0.015 * k_lift - 0.022 * k_pour, max_delta=0.04)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * _lerp(135.0, 210.0, k_lift)
        ty = _lerp(1165.0, 1025.0, k_lift) + 12.0 * k_pour
        u_n, f_n = _arm_ik_side(near_sd, tx - fd * 12.0, ty + 18.0, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 18.0, ty - 14.0, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="grip", back=True),
            Arm(near_sd, u_n, f_n, hand="grip", back=False),
        ]
        kalasha_d = (tx + fd * 14.0, ty - 6.0)
        dx_shift = -fd * 72.0
    elif v == "three_quarter":
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        tx = 540.0 + fd * _lerp(95.0, 165.0, k_lift)
        ty = _lerp(1155.0, 1028.0, k_lift) + 10.0 * k_pour
        uL, fL = _arm_ik_front("L", tx - fd * 28.0, ty + 16.0, sw=sw_eff, prefer="down")
        uR, fR = _arm_ik_front("R", tx + fd * 24.0, ty - 10.0, sw=sw_eff, prefer="down")
        arms = [Arm("L", uL, fL, hand="grip"), Arm("R", uR, fR, hand="grip")]
        kalasha_d = (tx + fd * 6.0, ty - 4.0)
        dx_shift = -fd * 62.0
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        tx = _lerp(560.0, 598.0, k_lift)
        ty = _lerp(1155.0, 1044.0, k_lift) + 10.0 * k_pour
        uL, fL = _arm_ik_front("L", tx - 38.0, ty + 20.0, sw=sw_eff, prefer="down")
        uR, fR = _arm_ik_front("R", tx + 34.0, ty + 4.0, sw=sw_eff, prefer="down")
        arms = [Arm("L", uL, fL, hand="grip"), Arm("R", uR, fR, hand="grip")]
        kalasha_d = (tx + 6.0, ty - 6.0)
        dx_shift = -54.0

    return _apply_canon_to_state(dict(
        action="pour_abhishekam",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx_shift, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="serene",
        lid=round(0.24 + 0.28 * k_pour, 3),
        gaze=(round(fd * 5.0 if v != "front" else 4.5, 2), round(4.5 * k_pour, 2)),
        brow_dy=round(-1.0 * k_lift, 2),
        hair_sway=round(-fd * 5.5 * k_pour, 2),
        cloth_sway=round(-fd * 4.0 * k_pour, 2),
        pallu_sway=round(-fd * 7.5 * k_pour, 2),
        neck_sway=round(-fd * 3.0 * k_pour, 2),
        jewel_sway=(-4.0 * k_pour, -3.5 * k_pour),
        fx_hook=("abhishekam_pour", dict(kalasha_d=kalasha_d, tilt_deg=tilt_deg, pour_intensity=k_pour, phase=u)),
    ), canon_actor, view=view, facing=facing)


# 15. BLOW SHANKHA (Mythological / Devotional)
def blow_shankha(u, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Raising sacred conch to lips with puffed cheeks & expanding golden sound rings.
    u in [0, 1] (one-shot heroic conch call)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.22:
        k_raise = _smoothstep(u / 0.22)
        k_blow = 0.0
        inhale = math.sin(math.pi * (u / 0.22))
    elif u < 0.86:
        k_raise = 1.0
        k_blow = _smoothstep(min(1.0, (u - 0.22) / 0.14))
        inhale = 0.0
    else:
        k_raise = 1.0 - 0.14 * _smoothstep((u - 0.86) / 0.14)
        k_blow = 1.0 - 0.65 * _smoothstep((u - 0.86) / 0.14)
        inhale = 0.0

    # Subtle heroic vibration + deep diaphragmatic breathing chest rise + wrist-lag conch lift
    vib = math.sin(u * 38.0) * 1.5 * k_blow
    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(u, cycles=1.0, chest_amp=3.4, shoulder_amp=4.4, sq_amp=0.013)
    sh_dy = round(-5.5 * inhale - 2.6 * k_blow + sh_breath_dy * 0.65, 2)
    raise_vel = math.sin(math.pi * (u / 0.22)) if u < 0.22 else (-0.5 * math.sin(math.pi * ((u - 0.86) / 0.14)) if u >= 0.86 else 0.0)
    bob = -8.0 * inhale - 5.0 * k_blow + chest_bob * 0.75
    lean = (fd * (-6.5 * k_blow - 3.0 * inhale)) if v != "front" else (-2.5 * k_blow)
    head_tilt = (fd * (-10.0 * k_blow - 4.0 * inhale)) if v != "front" else (-4.5 * k_blow)
    head_nod_dy = -6.0 * k_blow - 1.5 * breath_b
    sx, sy = anim.squash_stretch(0.032 * inhale + 0.025 * k_blow + breath_sq, max_delta=0.055)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * _lerp(115.0, 152.0, k_raise)
        ty = _lerp(1065.0, 858.0, k_raise) + vib + sh_dy * 0.45
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=sh_dy, is_far=False)
        u_n, f_n = _apply_wrist_lag_side(near_sd, u_n, f_n, vel=raise_vel, facing=facing, lag_deg=9.5)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 34.0, ty - 6.0, facing=facing, dy=sh_dy, is_far=True)
        u_f, f_f = _apply_wrist_lag_side(far_sd, u_f, f_f, vel=raise_vel, facing=facing, lag_deg=8.5)
        arms = [
            Arm(far_sd, u_f, f_f, hand="grip", dy=sh_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="grip", dy=sh_dy, back=False),
        ]
        mouth_d = (540.0 + fd * 92.0, 835.0)
        conch_ang = -fd * (14.0 + 4.0 * raise_vel)
        dx_shift = -fd * 76.0
    elif v == "three_quarter":
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        tx = 540.0 + fd * _lerp(70.0, 102.0, k_raise)
        ty = _lerp(1055.0, 852.0, k_raise) + vib + sh_dy * 0.45
        uL, fL = _arm_ik_front("L", tx - fd * 22.0, ty + 14.0, sw=sw_eff, dy=sh_dy, prefer="out")
        uR, fR = _arm_ik_front("R", tx + fd * 26.0, ty - 4.0, sw=sw_eff, dy=sh_dy, prefer="out")
        uL, fL = _apply_wrist_lag_front(uL, fL, vel=raise_vel, lag_deg=7.5)
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=raise_vel, lag_deg=8.0)
        arms = [Arm("L", uL, fL, hand="grip", dy=sh_dy), Arm("R", uR, fR, hand="grip", dy=sh_dy)]
        mouth_d = (540.0 + fd * 34.0, 844.0)
        conch_ang = -fd * (15.0 + 4.0 * raise_vel)
        dx_shift = -fd * 66.0
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        ty = _lerp(1060.0, 858.0, k_raise) + vib + sh_dy * 0.45
        uL, fL = _arm_ik_front("L", 516.0, ty + 12.0, sw=sw_eff, dy=sh_dy, prefer="out")
        uR, fR = _arm_ik_front("R", 596.0, ty - 4.0, sw=sw_eff, dy=sh_dy, prefer="out")
        uL, fL = _apply_wrist_lag_front(uL, fL, vel=raise_vel, lag_deg=7.0)
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=raise_vel, lag_deg=7.5)
        arms = [Arm("L", uL, fL, hand="grip", dy=sh_dy), Arm("R", uR, fR, hand="grip", dy=sh_dy)]
        mouth_d = (540.0, 848.0)
        conch_ang = -(16.0 + 4.0 * raise_vel)
        dx_shift = -58.0

    # Interpolate conch anchor from chest to lips during raise
    conch_d = (
        _lerp(mouth_d[0] + fd * 20.0, mouth_d[0], k_raise),
        _lerp(mouth_d[1] + 185.0, mouth_d[1], k_raise),
    )

    return _apply_canon_to_state(dict(
        action="blow_shankha",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx_shift, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="stern",
        mouth="whistle" if k_blow > 0.25 else "oh",
        lid=round(0.22 * k_blow, 3),
        gaze=(round(fd * 5.0 if v != "front" else 2.5, 2), -2.0),
        brow_dy=round(3.5 * k_blow - 2.0 * inhale, 2),
        hair_sway=round(-fd * (8.0 * k_blow + 2.0 * vib), 2),
        cloth_sway=round(-fd * 5.5 * k_blow, 2),
        pallu_sway=round(-fd * 10.5 * k_blow, 2),
        neck_sway=round(-fd * 4.0 * k_blow, 2),
        jewel_sway=(-6.0 * k_blow, -5.0 * k_blow),
        fx_hook=("blow_shankha", dict(conch_d=conch_d, conch_ang=conch_ang, blow_intensity=k_blow * (0.7 + 0.3 * u))),
    ), canon_actor, view=view, facing=facing)


shankha = blow_shankha


# 16. PLAY BANSURI (Mythological / Devotional)
def play_bansuri(phase, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Graceful cross-legged/standing flute pose with gentle head sway & floating musical notes.
    phase in [0, 1] (cyclic lyrical melody)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    sway = math.sin(2.0 * math.pi * p)
    sway2 = math.cos(2.0 * math.pi * p)
    bob = -4.5 * abs(sway)
    lean = (fd * (3.0 + 2.8 * sway)) if v != "front" else (4.2 * sway)
    head_tilt = (8.5 + 4.0 * sway) if fd > 0 else (-8.5 + 4.0 * sway)
    head_nod_dy = 3.0 + 2.5 * sway2
    sx, sy = anim.squash_stretch(0.014 * sway2, max_delta=0.03)
    flute_ang = (13.0 + 3.2 * sway) if fd > 0 else (-13.0 + 3.2 * sway)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        mouth_d = (540.0 + fd * 92.0, 835.0)
        # Hands positioned along the extended bansuri shaft
        tx1 = mouth_d[0] + fd * 76.0
        ty1 = mouth_d[1] + 24.0 + 4.0 * sway
        tx2 = mouth_d[0] + fd * 165.0
        ty2 = mouth_d[1] + 44.0 + 5.0 * sway
        u_n, f_n = _arm_ik_side(near_sd, tx1, ty1, facing=facing, is_far=False)
        u_f, f_f = _arm_ik_side(far_sd, tx2, ty2, facing=facing, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="open", back=True),
            Arm(near_sd, u_n, f_n, hand="open", back=False),
        ]
        # Graceful relaxed cross-legged standing stance in side view
        th_l, sh_l = anim._leg_ik(24.0, 535.0)
        th_r, sh_r = anim._leg_ik(-18.0, 535.0)
        legs = {
            "L": dict(thigh=round(th_l, 2), shin=round(sh_l, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th_r, 2), shin=round(sh_r, 2), foot=12.0, lift=0.0),
        }
        dx_shift = -fd * 52.0
    elif v == "three_quarter":
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        mouth_d = (540.0 + fd * 30.0, 845.0)
        tx1 = mouth_d[0] + fd * 72.0
        ty1 = mouth_d[1] + 22.0 + 4.0 * sway
        tx2 = mouth_d[0] + fd * 158.0
        ty2 = mouth_d[1] + 42.0 + 5.0 * sway
        if fd > 0:
            uL, fL = _arm_ik_front("L", tx1, ty1, sw=sw_eff, prefer="out")
            uR, fR = _arm_ik_front("R", tx2, ty2, sw=sw_eff, prefer="out")
        else:
            uR, fR = _arm_ik_front("R", tx1, ty1, sw=sw_eff, prefer="out")
            uL, fL = _arm_ik_front("L", tx2, ty2, sw=sw_eff, prefer="out")
        arms = [Arm("L", uL, fL, hand="open"), Arm("R", uR, fR, hand="open")]
        # Graceful Tribhanga cross-legged hint
        legs = {
            "L": dict(thigh=4.0, shin=-2.0, lift=0.0),
            "R": dict(thigh=-14.0, shin=16.0, lift=0.04),
        }
        dx_shift = -fd * 46.0
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        mouth_d = (540.0, 848.0)
        tx1, ty1 = 608.0, 870.0 + 4.0 * sway
        tx2, ty2 = 696.0, 892.0 + 5.0 * sway
        uL, fL = _arm_ik_front("L", tx1, ty1, sw=sw_eff, prefer="out")
        uR, fR = _arm_ik_front("R", tx2, ty2, sw=sw_eff, prefer="out")
        arms = [Arm("L", uL, fL, hand="open"), Arm("R", uR, fR, hand="open")]
        legs = {
            "L": dict(thigh=4.0, shin=-2.0, lift=0.0),
            "R": dict(thigh=-16.0, shin=18.0, lift=0.04),
        }
        dx_shift = -44.0

    return _apply_canon_to_state(dict(
        action="play_bansuri",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx_shift, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="smile",
        mouth="serene",
        lid=round(0.42 + 0.14 * abs(sway), 3),
        gaze=(round(fd * 4.5 if v != "front" else 3.0, 2), 2.5),
        brow_dy=round(-1.8 - 1.0 * abs(sway), 2),
        hair_sway=round(-6.5 * math.sin(2.0 * math.pi * (p - 0.12)), 2),
        cloth_sway=round(-4.5 * math.sin(2.0 * math.pi * (p - 0.10)), 2),
        pallu_sway=round(-8.5 * math.sin(2.0 * math.pi * (p - 0.16)), 2),
        neck_sway=round(-3.5 * sway, 2),
        jewel_sway=(-5.5 * sway, -4.5 * sway),
        fx_hook=("bansuri_notes", dict(mouth_d=mouth_d, flute_ang=flute_ang, phase=p)),
    ), canon_actor, view=view, facing=facing)


# 17. DRAW SWORD SALUTE (Mythological / Heroic Warrior)
def draw_sword_salute(u, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Unsheathing Indian khadga cleanly from waist scabbard into a heroic warrior salute.
    u in [0, 1] (one-shot heroic warrior draw & salute)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.24:
        k_coil = _smoothstep(u / 0.24)
        k_draw = 0.0
    elif u < 0.64:
        t_d = (u - 0.24) / 0.40
        k_coil = 1.0 - _smoothstep(t_d)
        k_draw = anim.EASE["overshoot"](t_d)
    else:
        k_coil = 0.0
        k_draw = 1.0 + 0.015 * math.sin((u - 0.64) * 14.0) * math.exp(-4.0 * (u - 0.64))

    kd = _clamp01(k_draw)
    # Wrist-lag velocity during fast unsheathe sweep + damped harmonic salute tip settle
    draw_vel = math.sin(math.pi * ((u - 0.24) / 0.40)) if (0.24 <= u < 0.64) else 0.0
    tip_settle = math.sin((u - 0.64) * 16.0) * math.exp(-4.5 * (u - 0.64)) if u >= 0.64 else 0.0
    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(u, cycles=1.0, phase_offset=0.25, chest_amp=2.8, shoulder_amp=3.4, sq_amp=0.011)
    sh_dy = round(sh_breath_dy * (0.4 + 0.6 * kd), 2)

    bob = 14.0 * k_coil - 6.0 * kd + chest_bob * 0.75
    lean = (fd * (-6.0 * k_coil + 5.5 * kd)) if v != "front" else (-3.0 * k_coil + 2.0 * kd)
    head_tilt = (fd * (-3.5 * k_coil + 2.0 * kd)) if v != "front" else (-2.5 * k_coil)
    head_nod_dy = 5.0 * k_coil - 3.0 * kd - 1.2 * breath_b
    sx, sy = anim.squash_stretch(-0.045 * k_coil + 0.032 * kd * (1.0 - 0.5 * max(0.0, (u - 0.64) / 0.36)) + breath_sq, max_delta=0.06)

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        hip_d = (540.0 - fd * 28.0, 1295.0)
        # Sword hand starts at hip hilt, sweeps forward & upright into heroic salute with wrist-lag whip
        tx_0, ty_0 = 540.0 - fd * 12.0, 1270.0
        tx_1, ty_1 = 540.0 + fd * 188.0, 1004.0
        tx = _lerp(tx_0, tx_1, kd)
        ty = _lerp(ty_0, ty_1, kd) - 65.0 * math.sin(math.pi * kd) + sh_dy * 0.5
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=sh_dy, is_far=False)
        u_n, f_n = _apply_wrist_lag_side(near_sd, u_n, f_n, vel=draw_vel - 0.35 * tip_settle, facing=facing, lag_deg=11.5)
        u_f, f_f = _arm_ik_side(far_sd, hip_d[0] + fd * 18.0, hip_d[1] - 10.0, facing=facing, dy=sh_dy, is_far=True)
        arms = [
            Arm(far_sd, u_f, f_f, hand="grip", dy=sh_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="grip", dy=sh_dy, back=False),
        ]
        sword_arm_idx = 1
        blade_ang = _lerp(fd * 118.0, fd * 12.0, kd) + fd * (14.0 * draw_vel - 5.5 * tip_settle)
        th_f, sh_f = anim._leg_ik(48.0 * kd, 524.0)
        th_b, sh_b = anim._leg_ik(-44.0 * kd, 526.0)
        legs = {
            "L": dict(thigh=round(th_f, 2), shin=round(sh_f, 2), foot=0.0, lift=0.0),
            "R": dict(thigh=round(th_b, 2), shin=round(sh_b, 2), foot=round(8.0 * kd, 2), lift=0.0),
        }
        dx_shift = -fd * 36.0 * kd
    elif v == "three_quarter":
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        hip_d = (540.0 - fd * 76.0, 1292.0)
        tx = _lerp(hip_d[0] + fd * 24.0, 540.0 + fd * 172.0, kd)
        ty = _lerp(1268.0, 1002.0, kd) - 58.0 * math.sin(math.pi * kd) + sh_dy * 0.5
        uR, fR = _arm_ik_front("R", tx, ty, sw=sw_eff, dy=sh_dy, prefer="down")
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=draw_vel - 0.35 * tip_settle, lag_deg=10.5)
        uL, fL = _arm_ik_front("L", hip_d[0] + fd * 8.0, hip_d[1] - 8.0, sw=sw_eff, dy=sh_dy, prefer="down")
        arms = [Arm("L", uL, fL, hand="grip", dy=sh_dy), Arm("R", uR, fR, hand="grip", dy=sh_dy)]
        sword_arm_idx = 1
        blade_ang = _lerp(-125.0, 15.0 * fd, kd) - fd * (15.0 * draw_vel - 5.5 * tip_settle)
        legs = None
        dx_shift = -fd * 24.0 * kd
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        hip_d = (432.0, 1294.0)
        tx = _lerp(468.0, 636.0, kd)
        ty = _lerp(1265.0, 1006.0, kd) - 56.0 * math.sin(math.pi * kd) + sh_dy * 0.5
        uR, fR = _arm_ik_front("R", tx, ty, sw=sw_eff, dy=sh_dy, prefer="down")
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=draw_vel - 0.35 * tip_settle, lag_deg=10.0)
        uL, fL = _arm_ik_front("L", 442.0, 1284.0, sw=sw_eff, dy=sh_dy, prefer="down")
        arms = [Arm("L", uL, fL, hand="grip", dy=sh_dy), Arm("R", uR, fR, hand="grip", dy=sh_dy)]
        sword_arm_idx = 1
        blade_ang = _lerp(-132.0, 14.0, kd) - (14.0 * draw_vel - 5.5 * tip_settle)
        legs = None
        dx_shift = 0.0

    return _apply_canon_to_state(dict(
        action="draw_sword_salute",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=round(dx_shift, 2),
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="stern",
        mouth="stern",
        lid=0.0,
        gaze=(round(fd * 5.0 if v != "front" else 1.5, 2), -1.5),
        brow_dy=round(3.8 * kd + 2.0 * k_coil, 2),
        hair_sway=round(-fd * (11.0 * kd - 5.0 * k_coil), 2),
        cloth_sway=round(-fd * 7.5 * kd, 2),
        pallu_sway=round(-fd * 12.0 * kd, 2),
        neck_sway=round(-fd * 4.5 * kd, 2),
        jewel_sway=(-7.0 * kd, -6.0 * kd),
        fx_hook=("khadga_salute", dict(arm_idx=sword_arm_idx, blade_ang=blade_ang, draw_u=u, hip_d=hip_d)),
    ), canon_actor, view=view, facing=facing)


# 18. KNEEL RECEIVE BLESSING (Mythological / Devotional)
def kneel_receive_blessing(u, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Respectful kneel with bowed head, cupped/joined palms & descending golden blessing radiance.
    u in [0, 1] (one-shot humble kneeling blessing reception)."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(u)
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    if u < 0.30:
        ku = u / 0.30
        ks = anim.kneel_stand(ku, from_pose="stand", to_pose="kneel", direction=int(fd))
        pose = ks["pose"]
        bob = ks["dy"]
        lean = ks["lean"] if v != "front" else 2.0 * ku
        head_nod_dy = ks["head_nod_dy"] + 8.0 * ku
        head_tilt = (fd * 9.0 if v != "front" else 5.0) * ku
        sx, sy = ks["squash_x"], ks["squash_y"]
        if v == "side" and ks["legs"] is not None:
            legs = {
                "L": dict(thigh=round(fd * ks["legs"]["L"]["thigh"], 2), shin=round(fd * ks["legs"]["L"]["shin"], 2), foot=ks["legs"]["L"]["foot"], lift=0.0),
                "R": dict(thigh=round(fd * ks["legs"]["R"]["thigh"], 2), shin=round(fd * ks["legs"]["R"]["shin"], 2), foot=ks["legs"]["R"]["foot"], lift=0.0),
            }
        else:
            legs = None
        k_bow = 0.25 * ku
        k_bless = 0.0
    else:
        pose = "kneel"
        legs = None
        bu = _clamp01((u - 0.30) / 0.35)
        k_bow = 0.25 + 0.75 * _smoothstep(bu)
        k_bless = _smoothstep(_clamp01((u - 0.34) / 0.42))
        breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(max(0.0, (u - 0.30) / 0.70), cycles=1.0, chest_amp=3.4, shoulder_amp=4.0, sq_amp=0.011)
        bob = 155.0 + 14.0 * k_bow + chest_bob
        lean = (fd * (12.5 * k_bow)) if v == "side" else ((fd * 5.5 * k_bow) if v == "three_quarter" else (2.0 * k_bow))
        head_nod_dy = 10.0 + 18.0 * k_bow - 1.5 * breath_b
        head_tilt = (fd * (9.0 + 11.0 * k_bow)) if v != "front" else (8.5 * k_bow)
        sx, sy = anim.squash_stretch(-0.028 * k_bow + breath_sq, max_delta=0.048)

    if u < 0.30:
        breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(u, cycles=1.0, chest_amp=2.0, shoulder_amp=2.6, sq_amp=0.008)
    sh_dy = round(sh_breath_dy, 2)
    kneel_vel = math.sin(math.pi * (u / 0.30)) if u < 0.30 else (0.45 * math.sin(math.pi * _clamp01((u - 0.30) / 0.35)))

    if v == "side":
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        tx = 540.0 + fd * (118.0 + 16.0 * k_bow)
        ty = 1085.0 + 12.0 * k_bow + sh_dy * 0.55
        u_n, f_n = _arm_ik_side(near_sd, tx, ty, facing=facing, dy=sh_dy, is_far=False)
        u_n, f_n = _apply_wrist_lag_side(near_sd, u_n, f_n, vel=kneel_vel, facing=facing, lag_deg=8.5)
        u_f, f_f = _arm_ik_side(far_sd, tx + fd * 8.0, ty - 3.0, facing=facing, dy=sh_dy, is_far=True)
        u_f, f_f = _apply_wrist_lag_side(far_sd, u_f, f_f, vel=kneel_vel, facing=facing, lag_deg=7.5)
        arms = [
            Arm(far_sd, u_f, f_f, hand="none", dy=sh_dy, back=True),
            Arm(near_sd, u_n, f_n, hand="none", dy=sh_dy, back=False),
        ]
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        uL, fL = _arm_ik_front("L", 522.0, 1098.0 + 8.0 * k_bow + sh_dy * 0.55, sw=sw_eff, dy=sh_dy, prefer="down")
        uR, fR = _arm_ik_front("R", 558.0, 1098.0 + 8.0 * k_bow + sh_dy * 0.55, sw=sw_eff, dy=sh_dy, prefer="down")
        uL, fL = _apply_wrist_lag_front(uL, fL, vel=kneel_vel, lag_deg=6.0)
        uR, fR = _apply_wrist_lag_front(uR, fR, vel=kneel_vel, lag_deg=6.0)
        arms = [Arm("L", uL, fL, hand="namaste", dy=sh_dy), Arm("R", uR, fR, hand="namaste", dy=sh_dy)]

    return _apply_canon_to_state(dict(
        action="kneel_receive_blessing",
        arms=arms,
        legs=legs,
        pose=pose,
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="serene",
        lid=round(0.35 + 0.62 * k_bow, 3),
        gaze=(fd * 3.0 if v != "front" else 0.0, 6.0),
        brow_dy=round(-1.2 * k_bless, 2),
        hair_sway=round(-fd * 8.0 * k_bow, 2),
        cloth_sway=round(-fd * 5.0 * k_bow, 2),
        pallu_sway=round(-fd * 9.0 * k_bow, 2),
        neck_sway=round(-fd * 4.0 * k_bow, 2),
        jewel_sway=(-5.5 * k_bow, -4.5 * k_bow),
        fx_hook=("blessing_radiance", dict(k_bless=k_bless)),
    ), canon_actor, view=view, facing=facing)



def bless_abhaya(t, view="front", facing=1, sw=140.0, canon_actor=None):
    """Broadcast devotional Abhaya Mudra blessing pose: right arm raised smoothly to chest/shoulder
    height with open blessing palm facing forward/outward, warm-gold pulsing palm radiance halo,
    left arm relaxed at hip / gentle Varada gesture, and serene breathing micro-motion.
    t in [0.0, 1.0] (seamless cyclic loop, t=0.0 == t=1.0)."""
    try:
        sw_f = float(sw)
        sw = sw_f if (math.isfinite(sw_f) and sw_f > 0.0) else 140.0
    except (TypeError, ValueError):
        sw = 140.0
    if canon_actor is not None and abs(sw - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(t) % 1.0
    v = _norm_view(view)
    try:
        ffac = float(facing)
        fd = 1.0 if (not math.isfinite(ffac) or ffac >= 0.0) else -1.0
    except (TypeError, ValueError):
        fd = 1.0
    fac_i = 1 if fd >= 0.0 else -1

    breath_b, chest_bob, sh_breath_dy, breath_sq = _devotional_breath(
        p, cycles=1.0, phase_offset=0.0, chest_amp=3.2, shoulder_amp=3.8, sq_amp=0.011
    )
    micro_sway = math.sin(2.0 * math.pi * p)
    sh_dy = round(sh_breath_dy, 2)

    if v == "side":
        # Right arm raised smoothly to chest/shoulder height in Abhaya Mudra facing outward;
        # Left arm relaxed at hip / gentle Varada gesture.
        r_is_far = (fd > 0.0)
        tx_r = 540.0 + fd * (158.0 + 5.0 * breath_b)
        ty_r = 950.0 - 6.0 * breath_b + sh_dy * 0.5
        uR, fR = _arm_ik_side("R", tx_r, ty_r, facing=fac_i, dy=sh_dy, is_far=r_is_far)
        r_arm = Arm("R", uR, fR, hand="open", dy=sh_dy, back=r_is_far)
        l_arm = _side_arm(
            "L",
            round(-8.0 + 2.5 * breath_b, 2),
            round(10.0 + 3.5 * breath_b, 2),
            facing=fac_i,
            hand="open",
            dy=sh_dy,
            back=(not r_is_far),
        )
        if r_is_far:
            arms = [r_arm, l_arm]
            abhaya_idx = 0
        else:
            arms = [l_arm, r_arm]
            abhaya_idx = 1
    elif v == "three_quarter":
        sw_r = (sw * (0.72 if fd > 0.0 else 0.94)) - 6.0
        tx_r = 540.0 + sw_r + (72.0 if fd > 0.0 else 80.0) + 3.0 * micro_sway
        ty_r = 976.0 - 6.0 * breath_b + sh_dy * 0.5
        uR, fR = _arm_ik_front("R", tx_r, ty_r, sw=sw_r, dy=sh_dy, prefer="down")
        uL = round(16.0 + 2.2 * breath_b, 2)
        fL = round(10.0 + 3.2 * breath_b - 1.5 * micro_sway, 2)
        arms = [
            Arm("L", uL, fL, hand="open", dy=sh_dy),
            Arm("R", uR, fR, hand="open", dy=sh_dy),
        ]
        abhaya_idx = 1
    else:
        sw_eff = sw - 8.0 if sw != 148.0 else 140.0
        tx_r = 540.0 + sw_eff + 70.0 + 3.2 * micro_sway
        ty_r = 974.0 - 6.0 * breath_b + sh_dy * 0.5
        uR, fR = _arm_ik_front("R", tx_r, ty_r, sw=sw_eff, dy=sh_dy, prefer="down")
        uL = round(18.0 + 2.2 * breath_b, 2)
        fL = round(12.0 + 3.4 * breath_b - 1.6 * micro_sway, 2)
        arms = [
            Arm("L", uL, fL, hand="open", dy=sh_dy),
            Arm("R", uR, fR, hand="open", dy=sh_dy),
        ]
        abhaya_idx = 1

    sx, sy = anim.squash_stretch(breath_sq, max_delta=0.025)
    lean = (fd * 1.4 if v != "front" else 0.0) + 0.8 * micro_sway
    head_tilt = (fd * 2.2 if v != "front" else -2.5) + 1.8 * micro_sway
    head_nod_dy = 2.0 + 3.2 * breath_b

    return _apply_canon_to_state(dict(
        action="bless_abhaya",
        arms=arms,
        legs=None,
        pose="stand",
        bob=round(chest_bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(head_tilt, 2),
        head_nod_dy=round(head_nod_dy, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        mouth="serene",
        lid=round(0.18 + 0.08 * breath_b, 3),
        gaze=(round(fd * 2.5 if v != "front" else 0.0, 2), round(1.0 + 0.8 * breath_b, 2)),
        brow_dy=round(-1.2 - 0.8 * breath_b, 2),
        hair_sway=round(-fd * 2.0 + 2.2 * micro_sway, 2),
        cloth_sway=round(-fd * 1.5 + 1.8 * micro_sway, 2),
        pallu_sway=round(-fd * 3.0 + 3.4 * micro_sway, 2),
        neck_sway=round(-fd * 1.0 + 1.4 * micro_sway, 2),
        jewel_sway=(round(1.6 * micro_sway, 2), round(1.2 * breath_b, 2)),
        fx_hook=("abhaya_radiance", dict(arm_idx=abhaya_idx, phase=p)),
    ), canon_actor, view=view, facing=fac_i)


# ---------------------------------------------------------------------------
# GROUNDED LOCOMOTION CYCLES (Kit v27.0.0: walk, run, march)
# ---------------------------------------------------------------------------
def _locomotion_stride(phase, style="walk", view="side", facing=1, sw=140.0, canon_actor=None):
    """Grounded, weighted locomotion cycle with natural arm-leg counter-swing, forearm/wrist lag,
    and double-frequency vertical stride bob across front, 3/4, and side views."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(phase) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    # Style tuning: stride reach, swing clearance, arm counter-swing arc, vertical bob & forward lean
    if style == "run":
        stride_x = 132.0
        lift_h = 96.0
        bob_amp = 22.0
        lean_base = 13.5
        arm_u_amp = 46.0
        arm_f_base = 68.0
        arm_f_amp = 32.0
        lag_phase = 0.09
        sq_amp = 0.042
        expr = "determined"
        mouth_cur = "ah"
    elif style == "march":
        stride_x = 104.0
        lift_h = 84.0
        bob_amp = 13.5
        lean_base = 3.5
        arm_u_amp = 36.0
        arm_f_base = 44.0
        arm_f_amp = 26.0
        lag_phase = 0.08
        sq_amp = 0.028
        expr = "stern"
        mouth_cur = "stern"
    else:  # "walk"
        stride_x = 124.0
        lift_h = 64.0
        bob_amp = 14.5
        lean_base = 6.2
        arm_u_amp = 38.0
        arm_f_base = 28.0
        arm_f_amp = 28.0
        lag_phase = 0.09
        sq_amp = 0.026
        expr = "calm"
        mouth_cur = "smile"

    ph = 2.0 * math.pi * p
    sw_l = math.sin(ph)                         # +1 = Left leg forward
    sw_r = -sw_l                                # +1 = Right leg forward (anti-phase)
    # Subtle vertical stride bob: lowest at contact (p=0, 0.5), highest at passing (p=0.25, 0.75)
    contact_dip = 0.5 + 0.5 * math.cos(4.0 * math.pi * p)
    bob = bob_amp * (contact_dip - 0.35)
    # Volume-preserving squash on foot-strike contact, gentle stretch on push-off passing
    sx, sy = anim.squash_stretch(sq_amp * (0.45 - contact_dip), max_delta=0.055)

    # Phase-lagged forearm/wrist follow-through on opposite-side arm counter-swing
    arm_l_sw = -sw_l                            # Left arm opposes Left leg
    arm_r_sw = -sw_r                            # Right arm opposes Right leg
    arm_l_lag = -math.sin(2.0 * math.pi * (p - lag_phase))
    arm_r_lag = -arm_l_lag

    # Grounded swing foot clearance (parabolic lift during forward swing)
    l_swing = max(0.0, math.cos(ph))
    r_swing = max(0.0, -math.cos(ph))
    l_lift = round((lift_h / 120.0) * (l_swing ** 1.2), 3)
    r_lift = round((lift_h / 120.0) * (r_swing ** 1.2), 3)

    if v == "side":
        hip_h = 528.0 - 0.45 * bob_amp * contact_dip
        l_dx = stride_x * sw_l
        r_dx = stride_x * sw_r
        l_y = lift_h * (l_swing ** 1.15)
        r_y = lift_h * (r_swing ** 1.15)
        th_l, sh_l = anim._leg_ik(l_dx, max(320.0, hip_h - l_y))
        th_r, sh_r = anim._leg_ik(r_dx, max(320.0, hip_h - r_y))
        # Natural heel-strike (negative pitch forward) -> flat stance -> toe-off (positive pitch back)
        l_pitch = -16.0 * max(0.0, sw_l) + 22.0 * max(0.0, -sw_l)
        r_pitch = -16.0 * max(0.0, sw_r) + 22.0 * max(0.0, -sw_r)
        legs = {
            "L": dict(thigh=round(th_l, 2), shin=round(sh_l, 2), foot=round(l_pitch, 2), lift=l_lift),
            "R": dict(thigh=round(th_r, 2), shin=round(sh_r, 2), foot=round(r_pitch, 2), lift=r_lift),
        }
        near_sd = "L" if fd > 0 else "R"
        far_sd = "R" if fd > 0 else "L"
        near_sw = arm_l_sw if near_sd == "L" else arm_r_sw
        far_sw = arm_r_sw if near_sd == "L" else arm_l_sw
        near_lag = arm_l_lag if near_sd == "L" else arm_r_lag
        far_lag = arm_r_lag if near_sd == "L" else arm_l_lag

        if style == "walk":
            # Natural 2.5D side-walk silhouette: trailing backswing extends cleanly behind the torso
            # (nearly straight trailing elbow on backswing, soft natural flexion on forward swing)
            # so the far (back) arm reads clearly at mid-stride (t=0.25 / 0.75) rather than hiding behind the chest.
            u_near_fwd = 2.0 + 40.0 * near_sw
            near_bend = 10.0 + 22.0 * (0.5 + 0.5 * near_sw) + 6.0 * max(0.0, near_lag)
            f_near_fwd = max(u_near_fwd + 10.0, u_near_fwd + near_bend)
            u_far_fwd = 30.0 * far_sw
            far_bend = 11.0 + 20.0 * (0.5 + 0.5 * far_sw) + 5.0 * max(0.0, far_lag)
            f_far_fwd = max(u_far_fwd + 10.0, u_far_fwd + far_bend)
        else:
            u_near_fwd = 5.0 + arm_u_amp * near_sw
            f_near_fwd = max(u_near_fwd + 10.0, arm_f_base + arm_f_amp * near_lag + 16.0 * max(0.0, near_sw))
            u_far_fwd = 5.0 + arm_u_amp * far_sw
            f_far_fwd = max(u_far_fwd + 10.0, arm_f_base + arm_f_amp * far_lag + 16.0 * max(0.0, far_sw))
        hand_m = "fist" if style in ("run", "march") else "rest"
        arms = [
            _side_arm(far_sd, u_far_fwd, f_far_fwd, facing=facing, hand=hand_m, back=True),
            _side_arm(near_sd, u_near_fwd, f_near_fwd, facing=facing, hand=hand_m, back=False),
        ]
        lean = fd * (lean_base + 2.2 * (contact_dip - 0.5))
    elif v == "three_quarter":
        # Clean 3/4 perspective stride with foreshortened sw_l leg asymmetry & counter-swinging arms
        l_stride_lift = round(max(l_lift, (lift_h / 120.0) * 0.72 * max(0.0, sw_l)), 3)
        r_stride_lift = round(max(r_lift, (lift_h / 120.0) * 0.72 * max(0.0, sw_r)), 3)
        legs = {
            "L": dict(
                thigh=round(4.0 + 18.0 * l_stride_lift + 12.0 * sw_l, 2),
                shin=round(-2.0 - 16.0 * l_stride_lift - 10.0 * max(0.0, sw_l), 2),
                lift=l_stride_lift,
            ),
            "R": dict(
                thigh=round(4.0 + 18.0 * r_stride_lift + 12.0 * sw_r, 2),
                shin=round(-2.0 - 16.0 * r_stride_lift - 10.0 * max(0.0, sw_r), 2),
                lift=r_stride_lift,
            ),
        }
        hand_m = "fist" if style in ("run", "march") else "rest"
        uL = 14.0 + (arm_u_amp * 0.45) * arm_l_sw
        fL = arm_f_base * 0.65 + (arm_f_amp * 0.55) * arm_l_lag - 10.0 * max(0.0, arm_l_sw)
        uR = 14.0 + (arm_u_amp * 0.45) * arm_r_sw
        fR = arm_f_base * 0.65 + (arm_f_amp * 0.55) * arm_r_lag - 10.0 * max(0.0, arm_r_sw)
        arms = [
            Arm("L", round(uL, 2), round(fL, 2), hand=hand_m),
            Arm("R", round(uR, 2), round(fR, 2), hand=hand_m),
        ]
        lean = fd * (lean_base * 0.65) + 2.4 * sw_l
    else:
        # Front-view grounded stride with foreshortened sw_l leg asymmetry, hip sway & arm counter-swing
        l_stride_lift = round(max(l_lift, (lift_h / 120.0) * 0.72 * max(0.0, sw_l)), 3)
        r_stride_lift = round(max(r_lift, (lift_h / 120.0) * 0.72 * max(0.0, sw_r)), 3)
        legs = {
            "L": dict(
                thigh=round(4.0 + 16.0 * l_stride_lift + 10.0 * sw_l, 2),
                shin=round(-2.0 - 14.0 * l_stride_lift - 8.0 * max(0.0, sw_l), 2),
                lift=l_stride_lift,
            ),
            "R": dict(
                thigh=round(4.0 + 16.0 * r_stride_lift + 10.0 * sw_r, 2),
                shin=round(-2.0 - 14.0 * r_stride_lift - 8.0 * max(0.0, sw_r), 2),
                lift=r_stride_lift,
            ),
        }
        hand_m = "fist" if style in ("run", "march") else "rest"
        uL = 14.0 + (arm_u_amp * 0.40) * arm_l_sw
        fL = arm_f_base * 0.65 + (arm_f_amp * 0.45) * arm_l_lag
        uR = 14.0 + (arm_u_amp * 0.40) * arm_r_sw
        fR = arm_f_base * 0.65 + (arm_f_amp * 0.45) * arm_r_lag
        arms = [
            Arm("L", round(uL, 2), round(fL, 2), hand=hand_m),
            Arm("R", round(uR, 2), round(fR, 2), hand=hand_m),
        ]
        lean = 2.8 * sw_l

    sway_lag = math.sin(2.0 * math.pi * (p - 0.14))
    head_nod_dy = round(3.8 * (0.5 + 0.5 * math.cos(4.0 * math.pi * (p - 0.06))), 2)
    head_tilt = round(fd * (-1.4 + 2.2 * sway_lag) if v != "front" else 2.2 * sway_lag, 2)
    trail_mul = 1.65 if style == "run" else (1.15 if style == "march" else 1.0)

    return _apply_canon_to_state(dict(
        action=style,
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(bob, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=head_tilt,
        head_nod_dy=head_nod_dy,
        squash_x=sx,
        squash_y=sy,
        expression=expr,
        mouth=mouth_cur,
        lid=0.0,
        gaze=(round(fd * 4.5 if v != "front" else 0.0, 2), 0.0),
        brow_dy=round(1.5 if style == "run" else 0.0, 2),
        hair_sway=round(-fd * (5.5 * trail_mul + 5.5 * sway_lag), 2),
        cloth_sway=round(-fd * (4.0 * trail_mul + 4.5 * sway_lag), 2),
        pallu_sway=round(-fd * (8.0 * trail_mul + 7.5 * math.sin(2.0 * math.pi * (p - 0.18))), 2),
        neck_sway=round(-fd * (3.0 * trail_mul + 3.0 * sway_lag), 2),
        jewel_sway=(round(-5.0 * trail_mul * sway_lag, 2), round(-4.2 * trail_mul * sway_lag, 2)),
        fx_hook=None,
    ), canon_actor, view=view, facing=facing)


def walk(phase, view="side", facing=1, sw=140.0, canon_actor=None):
    """Grounded walking cycle with natural arm-leg counter-swing, wrist lag & vertical stride bob."""
    return _locomotion_stride(_safe_t(phase), style="walk", view=view, facing=facing, sw=sw, canon_actor=canon_actor)


def run(phase, view="side", facing=1, sw=140.0, canon_actor=None):
    """Dynamic running cycle with energetic arm-leg counter-swing, forward drive & stride bob."""
    return _locomotion_stride(_safe_t(phase), style="run", view=view, facing=facing, sw=sw, canon_actor=canon_actor)


def march(phase, view="side", facing=1, sw=140.0, canon_actor=None):
    """Dignified marching cycle with crisp high-knee lift, arm-leg counter-swing & weighted foot-plant bob."""
    return _locomotion_stride(_safe_t(phase), style="march", view=view, facing=facing, sw=sw, canon_actor=canon_actor)



# ---------------------------------------------------------------------------
# SAREE-AWARE FEMALE KICK, MARTIAL STANCE & ATHLETIC LEG-LIFT ENGINE (v41.0)
# ---------------------------------------------------------------------------
_SAREE_LOWER_GARMENTS = frozenset({"sari", "royal_sari", "lehenga", "ghagra"})
_SAREE_ACTION_NAMES = frozenset({"saree_kick", "martial_kick", "martial_stance", "saree_leap"})


def _saree_mix_hex(hex_col, factor):
    """Warm crayon-safe hex color scaler clamped strictly away from pure black and pure white."""
    s = str(hex_col or "#c83832").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        s = "c83832"
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except ValueError:
        r, g, b = 200, 56, 50
    r = max(28, min(244, int(round(r * factor))))
    g = max(22, min(240, int(round(g * factor))))
    b = max(24, min(236, int(round(b * factor))))
    return f"#{r:02x}{g:02x}{b:02x}"


def _is_saree_female(fig, figure_kwargs=None):
    """Return True when fig represents a female character wearing a saree/lehenga/ghagra."""
    if fig is None or not hasattr(fig, "layers"):
        return False
    gender = str(getattr(fig, "gender", "") or "").strip().lower()
    if gender != "female":
        return False
    fk = figure_kwargs or {}
    cands = [
        getattr(fig, "lower", None),
        getattr(fig, "_ge_lower", None),
        fk.get("lower"),
    ]
    for c in cands:
        if str(c or "").strip().lower() in _SAREE_LOWER_GARMENTS:
            return True
    return False


def _svg_zari_stroke(d, trim=GOLD, w=11.0, out_w=19.0):
    """Render a warm Shin-chan crayon golden zari hem sweep with plum-charcoal outline and warm sheen."""
    tr = trim or GOLD
    return (
        f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{out_w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="{tr}" stroke-width="{w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="#f6df96" stroke-width="{max(2.4, w * 0.28):.1f}" '
        f'opacity=".74" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _compute_fig_leg_joints(fig, view="side", facing=1):
    """Compute exact hip/knee/ankle design-space coordinates matching crayon_human.Figure legs."""
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    lg = getattr(fig, "legs", None) or {}
    is_kid = getattr(fig, "age", "adult") in ("child", "infant")
    hy0 = 1396.0 if is_kid else 1310.0
    tl, sl = (242.0, 208.0) if is_kid else (290.0, 250.0)
    out = {}

    if v == "side":
        far_sd = int(fd)
        prof = lg.get("profile", 0)
        for sd in (-1, 1):
            key = "L" if sd == -1 else "R"
            is_far = (sd == far_sd)
            sp = lg.get(key, {})
            lift = float(sp.get("lift", 0.0) or 0.0)
            hx = 540.0 + (fd * 10.0 if is_far else -fd * 6.0)
            if prof:
                th_d = float(sp.get("thigh", 0.0))
                sh_d = float(sp.get("shin", 0.0))
                th, sh = math.radians(th_d), math.radians(sh_d)
                kx = hx + tl * math.sin(th)
                ky = hy0 + tl * math.cos(th)
                ax = kx + sl * math.sin(sh)
                ay = ky + sl * math.cos(sh)
            elif lg:
                th_d = float(sp.get("thigh", 4.0 if not is_far else -4.0))
                sh_d = float(sp.get("shin", -2.0 if not is_far else -6.0))
                th, sh = math.radians(th_d), math.radians(sh_d)
                kx = hx + fd * tl * math.sin(th)
                ky = hy0 + tl * math.cos(th) - lift * 65.0
                ax = kx + fd * sl * math.sin(sh)
                ay = ky + sl * math.cos(sh) - lift * 40.0
            else:
                th_d, sh_d = (4.0, -2.0) if is_far else (-4.0, -4.0)
                kx = hx + (fd * 22.0 if is_far else -fd * 2.0)
                ky = 1600.0
                ax = hx + (fd * 12.0 if is_far else -fd * 12.0)
                ay = 1850.0
            out[key] = dict(sd=sd, is_far=is_far, hx=hx, hy=hy0, kx=kx, ky=ky, ax=ax, ay=ay, lift=lift, thigh=th_d, shin=sh_d)
    elif v == "three_quarter":
        far_sd = int(fd)
        b_eff = float(getattr(fig, "build", 1.0) or 1.0)
        for sd in (-1, 1):
            key = "L" if sd == -1 else "R"
            is_far = (sd == far_sd)
            sp = lg.get(key, {})
            lift = float(sp.get("lift", 0.0) or 0.0)
            hx = 540.0 + sd * (42.0 if is_far else 48.0) * (0.55 + 0.45 * b_eff)
            if lg and ("thigh" in sp or "shin" in sp):
                th_d = float(sp.get("thigh", 0.0))
                sh_d = float(sp.get("shin", 0.0))
                th, sh = math.radians(th_d), math.radians(sh_d)
                kx = hx + fd * tl * math.sin(th) * 0.82 + sd * 10.0
                ky = hy0 + tl * math.cos(th) - lift * 62.0
                ax = kx + fd * sl * math.sin(sh) * 0.82
                ay = ky + sl * math.cos(sh) - lift * 38.0
            else:
                th_d, sh_d = 0.0, 0.0
                kx = 540.0 + sd * (54.0 if is_far else 56.0) + fd * 12.0
                ky = 1600.0
                ax = 540.0 + sd * (50.0 if is_far else 52.0) + fd * 12.0
                ay = 1850.0
            out[key] = dict(sd=sd, is_far=is_far, hx=hx, hy=hy0, kx=kx, ky=ky, ax=ax, ay=ay, lift=lift, thigh=th_d, shin=sh_d)
    else:
        hip_dx = 62.0
        for sd in (-1, 1):
            key = "L" if sd == -1 else "R"
            sp = lg.get(key, {})
            lift = float(sp.get("lift", 0.0) or 0.0)
            hx = 540.0 + sd * hip_dx
            if lg:
                th_d = float(sp.get("thigh", 2.0))
                sh_d = float(sp.get("shin", -1.0))
                th, sh = math.radians(th_d), math.radians(sh_d)
                kx = hx + sd * tl * math.sin(th) * (1.0 - 0.25 * lift)
                ky = hy0 + tl * math.cos(th) - lift * 75.0
                ax = kx + sd * sl * math.sin(sh)
                ay = ky + sl * math.cos(sh) - lift * 44.0
            else:
                th_d, sh_d = 2.0, -1.0
                kx = 540.0 + sd * 72.0
                ky = 1600.0
                ax = 540.0 + sd * 66.0
                ay = 1850.0
            out[key] = dict(sd=sd, is_far=False, hx=hx, hy=hy0, kx=kx, ky=ky, ax=ax, ay=ay, lift=lift, thigh=th_d, shin=sh_d)
    return out


def _svg_trailing_pallu(view, facing, part_amt, pallu_sway, lc, dark, deep, lite, tr):
    """Graceful wind-whipped trailing pallu silk ribbon with golden zari border & fringe tassels."""
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    sway = max(-36.0, min(36.0, float(pallu_sway or 0.0)))

    if v == "side":
        tdir = -fd
        sx, sy = 540.0 + tdir * 32.0, 978.0
    elif v == "three_quarter":
        tdir = -fd
        sx, sy = 540.0 + tdir * 84.0, 976.0
    else:
        tdir = -1.0 if sway <= 0.0 else 1.0
        sx, sy = 540.0 + tdir * 96.0, 978.0

    reach = 225.0 + 135.0 * part_amt + abs(sway) * 2.2
    lift_y = 26.0 + 52.0 * part_amt
    # Upper and lower S-curve rails of the trailing pallu ribbon
    p1x, p1y = sx + tdir * reach * 0.36, sy + 72.0 - lift_y * 0.35
    p2x, p2y = sx + tdir * reach * 0.74, sy + 148.0 - lift_y * 0.95
    ex, ey = sx + tdir * reach, sy + 206.0 - lift_y * 0.65

    q1x, q1y = sx + tdir * reach * 0.34, sy + 144.0 - lift_y * 0.15
    q2x, q2y = sx + tdir * reach * 0.70, sy + 232.0 - lift_y * 0.65
    bx, by = sx + tdir * (reach - 24.0), sy + 292.0 - lift_y * 0.35

    ribbon = (
        f"M{sx:.1f} {sy:.1f} "
        f"C{p1x:.1f} {p1y:.1f} {p2x:.1f} {p2y:.1f} {ex:.1f} {ey:.1f} "
        f"Q{(ex + bx) * 0.5 + tdir * 16:.1f} {(ey + by) * 0.5 + 8:.1f} {bx:.1f} {by:.1f} "
        f"C{q2x:.1f} {q2y:.1f} {q1x:.1f} {q1y:.1f} {sx:.1f} {sy + 68:.1f} Z"
    )
    top_edge = f"M{sx:.1f} {sy + 6:.1f} C{p1x:.1f} {p1y + 6:.1f} {p2x:.1f} {p2y + 6:.1f} {ex:.1f} {ey + 4:.1f}"
    bot_edge = f"M{sx:.1f} {sy + 60:.1f} C{q1x:.1f} {q1y - 6:.1f} {q2x:.1f} {q2y - 6:.1f} {bx:.1f} {by - 5:.1f}"
    mid_pleat = (
        f"M{sx:.1f} {sy + 32:.1f} "
        f"C{(p1x + q1x) * 0.5:.1f} {(p1y + q1y) * 0.5:.1f} "
        f"{(p2x + q2x) * 0.5:.1f} {(p2y + q2y) * 0.5:.1f} "
        f"{(ex + bx) * 0.5:.1f} {(ey + by) * 0.5:.1f}"
    )
    end_band = (
        f"M{ex - tdir * 12:.1f} {ey + 5:.1f} "
        f"Q{(ex + bx) * 0.5 + tdir * 2:.1f} {(ey + by) * 0.5 + 6:.1f} "
        f"{bx - tdir * 10:.1f} {by - 4:.1f}"
    )
    # Delicate golden fringe tassels at trailing tip
    tassels = []
    for ti in range(5):
        u_t = (ti + 0.5) / 5.0
        tx0 = _lerp(ex, bx, u_t) + tdir * 4.0
        ty0 = _lerp(ey, by, u_t) + 2.0
        tx1 = tx0 + tdir * (22.0 + 4.0 * (ti % 2))
        ty1 = ty0 + 14.0 + 3.0 * u_t
        tassels.append(
            f'<path d="M{tx0:.1f} {ty0:.1f} Q{(tx0+tx1)*0.5:.1f} {ty0+5:.1f} {tx1:.1f} {ty1:.1f}" '
            f'fill="none" stroke="{tr}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="{tx1:.1f}" cy="{ty1:.1f}" r="3.4" fill="#f6df96" stroke="{OUT}" stroke-width="2.0"/>'
        )
    return (
        f'<g class="saree-trailing-pallu">'
        f'<path d="{ribbon}" transform="translate({tdir * 5:.1f} 9)" fill="#2b1e36" opacity=".14" stroke="none"/>'
        f'<path d="{ribbon}" fill="{lc}" stroke="{OUT}" stroke-width="6.5"/>'
        f'<path d="{mid_pleat}" fill="none" stroke="{dark}" stroke-width="11.0" opacity=".34" stroke-linecap="round"/>'
        f'<path d="{mid_pleat}" fill="none" stroke="{lite}" stroke-width="4.5" opacity=".52" stroke-linecap="round"/>'
        f'<path d="{top_edge}" fill="none" stroke="{tr}" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="{top_edge}" fill="none" stroke="#f6df96" stroke-width="2.4" opacity=".72" stroke-linecap="round"/>'
        f'<path d="{bot_edge}" fill="none" stroke="{tr}" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="{end_band}" fill="none" stroke="{OUT}" stroke-width="16.0" stroke-linecap="round"/>'
        f'<path d="{end_band}" fill="none" stroke="{tr}" stroke-width="10.0" stroke-linecap="round"/>'
        f'<path d="{end_band}" fill="none" stroke="#f6df96" stroke-width="2.8" opacity=".78" stroke-linecap="round"/>'
        f'{"".join(tassels)}'
        f'</g>'
    )


def _apply_saree_action_drape(fig, state, view="side", facing=1, act_key="", figure_kwargs=None):
    """Replace rigid skirt tube on saree-clad female characters during kick, martial stance,
    leap, and dynamic leg-lift actions with gracefully parted billowing pleats, golden zari hem sweep,
    grounded standing-leg drape, and trailing pallu accent across side, 3/4, and front views."""
    if not _is_saree_female(fig, figure_kwargs):
        return False
    if state.get("pose", "stand") in ("seat", "kneel"):
        return False

    joints = _compute_fig_leg_joints(fig, view=view, facing=facing)
    jL, jR = joints["L"], joints["R"]
    score_L = jL["lift"] * 100.0 + abs(jL["thigh"]) * 1.15
    score_R = jR["lift"] * 100.0 + abs(jR["thigh"]) * 1.15
    kick_j, stand_j = (jL, jR) if score_L >= score_R else (jR, jL)

    max_lift = max(jL["lift"], jR["lift"])
    max_th = max(abs(jL["thigh"]), abs(jR["thigh"]))
    th_spread = abs(jL["thigh"] - jR["thigh"])
    is_martial = act_key in _SAREE_ACTION_NAMES
    if not is_martial and max_lift < 0.26 and max_th < 24.0 and th_spread < 24.0:
        return False

    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    part_amt = _clamp01(max(0.42 if is_martial else 0.0, kick_j["lift"] * 1.12, abs(kick_j["thigh"]) / 68.0))

    lc = getattr(fig, "lc", "#c83832") or "#c83832"
    tr = getattr(fig, "trim", GOLD) or GOLD
    dark = _saree_mix_hex(lc, 0.72)
    deep = _saree_mix_hex(lc, 0.56)
    lite = _saree_mix_hex(lc, 1.26)
    uid = getattr(fig, "uid", "sr")
    lower_kind = str(getattr(fig, "lower", "sari") or "sari").strip().lower()
    is_royal = lower_kind == "royal_sari" or len(fig.layers.get("lower2", [])) >= 4

    # Waist anchors matching Figure's exact waist width in side, 3/4, and front
    wy = 1226.0
    if v == "side" and hasattr(fig, "_body_metrics_side"):
        bm = fig._body_metrics_side()
        xl_w_raw = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 2.0
        xr0_raw = max(bm["hip_x"], bm["waist_x"]) + 2.0
        wx_back = 540.0 - fd * (540.0 - xl_w_raw)
        wx_front = 540.0 + fd * (xr0_raw - 540.0)
        wx_l, wx_r = min(wx_back, wx_front), max(wx_back, wx_front)
    elif v == "three_quarter":
        wb = max(getattr(fig, "bw", 136.0) * 0.86, getattr(fig, "ww", 118.0) * 0.88)
        wx_l, wx_r = 540.0 - wb, 540.0 + wb
    else:
        wb = max(getattr(fig, "ww", 112.0) * 0.96, 108.0)
        wx_l, wx_r = 540.0 - wb, 540.0 + wb
    wx_c = (wx_l + wx_r) * 0.5

    # Horizontal direction of kicking leg relative to center
    k_dx = kick_j["kx"] - wx_c
    kdir = 1.0 if k_dx >= 0.0 else -1.0
    if abs(k_dx) < 12.0:
        kdir = fd if v != "front" else float(kick_j["sd"])

    # Standing-leg grounded hem coordinates (stops cleanly just above ankle/anklet)
    st_hem_y = max(1640.0, min(1824.0, stand_j["ay"] - 14.0))
    st_ax = stand_j["ax"]
    st_kx = stand_j["kx"]
    st_ky = stand_j["ky"]
    st_half_w = 72.0 if v == "side" else (78.0 if v == "three_quarter" else 80.0)
    st_out_x = st_ax - kdir * (st_half_w + 18.0 * part_amt)
    st_in_x = st_ax + kdir * (st_half_w * 0.72)
    st_mid_x = (st_out_x + st_in_x) * 0.5

    # 1) Grounded standing-leg drape silhouette
    waist_st_out = wx_l if kdir > 0 else wx_r
    waist_st_in = wx_r if kdir > 0 else wx_l
    st_body = (
        f"M{waist_st_out:.1f} {wy:.1f} "
        f"L{waist_st_in:.1f} {wy:.1f} "
        f"C{waist_st_in + kdir * 16:.1f} {wy + 170:.1f} {st_in_x + kdir * 12:.1f} {st_ky + 40:.1f} {st_in_x:.1f} {st_hem_y - 8:.1f} "
        f"Q{st_mid_x:.1f} {st_hem_y + 26:.1f} {st_out_x:.1f} {st_hem_y:.1f} "
        f"C{st_out_x - kdir * 10:.1f} {st_ky + 10:.1f} {waist_st_out - kdir * 26:.1f} {wy + 165:.1f} {waist_st_out:.1f} {wy:.1f} Z"
    )
    st_hem_d = (
        f"M{st_out_x + kdir * 3:.1f} {st_hem_y - 12:.1f} "
        f"Q{st_mid_x:.1f} {st_hem_y + 14:.1f} {st_in_x - kdir * 3:.1f} {st_hem_y - 18:.1f}"
    )

    # Standing-leg vertical nivi pleats
    st_pleats = []
    for pu in (0.24, 0.48, 0.72):
        px0 = _lerp(waist_st_out, waist_st_in, pu)
        px1 = _lerp(st_out_x, st_in_x, pu)
        pcx = _lerp(px0, px1, 0.45) - kdir * 8.0
        pcy = _lerp(wy + 30.0, st_hem_y - 20.0, 0.52)
        st_pleats.append(
            f'<path d="M{px0:.1f} {wy + 24:.1f} Q{pcx:.1f} {pcy:.1f} {px1:.1f} {st_hem_y - 22:.1f}" '
            f'fill="none" stroke="{dark}" stroke-width="8.5" opacity=".34" stroke-linecap="round"/>'
            f'<path d="M{px0:.1f} {wy + 24:.1f} Q{pcx:.1f} {pcy:.1f} {px1:.1f} {st_hem_y - 22:.1f}" '
            f'fill="none" stroke="{deep}" stroke-width="4.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{px0 + 5:.1f} {wy + 24:.1f} Q{pcx + 5:.1f} {pcy:.1f} {px1 + 5:.1f} {st_hem_y - 22:.1f}" '
            f'fill="none" stroke="{lite}" stroke-width="3.6" opacity=".58" stroke-linecap="round"/>'
        )

    # 2) Parted & billowing kick-leg saree sweep (wraps thigh & upper knee, parts cleanly before lower shin/foot)
    kx, ky = kick_j["kx"], kick_j["ky"]
    ax, ay = kick_j["ax"], kick_j["ay"]
    # Wrap point ~22% down the shin so lower shin, anklet & kicking foot emerge cleanly unobstructed
    wrap_t = 0.20 + 0.08 * (1.0 - part_amt)
    wx_wrap = _lerp(kx, ax, wrap_t)
    wy_wrap = _lerp(ky, ay, wrap_t) - 24.0
    # Billowing silk corner hanging dynamically below & slightly trailing the raised knee
    billow_drop = 86.0 + 48.0 * part_amt
    cloth_lag = max(-18.0, min(18.0, float(state.get("cloth_sway", 0.0) or 0.0)))
    billow_x = wx_wrap - kdir * (24.0 + 26.0 * part_amt) + cloth_lag * 1.1
    billow_y = min(st_hem_y - 36.0, max(ky + 52.0, wy_wrap + billow_drop))
    # Inner hem anchor where the parted silk meets the lower center pleats between legs
    center_hem_x = _lerp(st_in_x, wx_c + kdir * 26.0, 0.42)
    center_hem_y = min(st_hem_y - 10.0, max(billow_y + 38.0, 1665.0 - 45.0 * part_amt))
    # Upper thigh drape control point
    thigh_ctrl_x = _lerp(waist_st_in, kx, 0.56) + kdir * 12.0
    thigh_ctrl_y = _lerp(wy + 34.0, ky - 42.0, 0.55)

    # Inner shadow fold visible inside the parting gap for 2.5D cloth depth
    gap_shadow = (
        f"M{wx_c:.1f} {wy + 70:.1f} "
        f"Q{kx - kdir * 34:.1f} {ky + 26:.1f} {billow_x - kdir * 10:.1f} {billow_y + 12:.1f} "
        f"Q{(billow_x + center_hem_x) * 0.5:.1f} {center_hem_y + 18:.1f} {center_hem_x - kdir * 18:.1f} {center_hem_y + 10:.1f} "
        f"L{wx_c - kdir * 14:.1f} {wy + 160:.1f} Z"
    )

    billow_body = (
        f"M{wx_c - kdir * 18:.1f} {wy:.1f} "
        f"L{waist_st_in:.1f} {wy:.1f} "
        f"Q{thigh_ctrl_x:.1f} {thigh_ctrl_y:.1f} {wx_wrap:.1f} {wy_wrap:.1f} "
        f"Q{wx_wrap + kdir * 18:.1f} {(wy_wrap + billow_y) * 0.52:.1f} {billow_x:.1f} {billow_y:.1f} "
        f"C{(billow_x + center_hem_x) * 0.5 + kdir * 26:.1f} {billow_y + 42:.1f} "
        f"{center_hem_x + kdir * 42:.1f} {center_hem_y + 18:.1f} {center_hem_x:.1f} {center_hem_y:.1f} "
        f"Q{wx_c - kdir * 12:.1f} {(wy + center_hem_y) * 0.52:.1f} {wx_c - kdir * 18:.1f} {wy:.1f} Z"
    )

    # Sweeping golden zari border along the parted & billowing hem arc
    billow_zari_d = (
        f"M{wx_wrap - kdir * 4:.1f} {wy_wrap + 4:.1f} "
        f"Q{wx_wrap + kdir * 12:.1f} {(wy_wrap + billow_y) * 0.52:.1f} {billow_x - kdir * 3:.1f} {billow_y - 4:.1f} "
        f"C{(billow_x + center_hem_x) * 0.5 + kdir * 20:.1f} {billow_y + 32:.1f} "
        f"{center_hem_x + kdir * 34:.1f} {center_hem_y + 8:.1f} {center_hem_x + kdir * 2:.1f} {center_hem_y - 10:.1f}"
    )

    # Radiating dynamic nivi pleats fanning from waist across the billowing raised-leg silk
    billow_pleats = []
    pleat_targets = [
        (0.86, _lerp(wx_wrap, billow_x, 0.22), _lerp(wy_wrap, billow_y, 0.22) + 8.0),
        (0.64, _lerp(wx_wrap, billow_x, 0.68), _lerp(wy_wrap, billow_y, 0.68) - 2.0),
        (0.42, _lerp(billow_x, center_hem_x, 0.42), _lerp(billow_y, center_hem_y, 0.42) + 6.0),
        (0.22, _lerp(billow_x, center_hem_x, 0.78), _lerp(billow_y, center_hem_y, 0.78) - 6.0),
    ]
    for wu, tx, ty in pleat_targets:
        px0 = _lerp(wx_c - kdir * 10.0, waist_st_in - kdir * 4.0, wu)
        py0 = wy + 22.0
        cx = _lerp(px0, tx, 0.48) + kdir * 14.0
        cy = _lerp(py0, ty, 0.42) - 10.0
        billow_pleats.append(
            f'<path d="M{px0:.1f} {py0:.1f} Q{cx:.1f} {cy:.1f} {tx:.1f} {ty:.1f}" '
            f'fill="none" stroke="{dark}" stroke-width="8.0" opacity=".32" stroke-linecap="round"/>'
            f'<path d="M{px0:.1f} {py0:.1f} Q{cx:.1f} {cy:.1f} {tx:.1f} {ty:.1f}" '
            f'fill="none" stroke="{deep}" stroke-width="4.2" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M{px0:.1f} {py0 + 5:.1f} Q{cx:.1f} {cy + 5:.1f} {tx:.1f} {ty + 5:.1f}" '
            f'fill="none" stroke="{lite}" stroke-width="3.8" opacity=".62" stroke-linecap="round"/>'
        )

    # Subtle golden zari butti motifs for royal_sari / canon goddess sarees
    butti_svg = ""
    if is_royal:
        dots = []
        for bu, bv in ((0.35, 0.35), (0.62, 0.44), (0.48, 0.66), (0.76, 0.62), (0.28, 0.72)):
            bx_d = _lerp(wx_c, billow_x, bu) + kdir * (10.0 * bv)
            by_d = _lerp(wy + 70.0, billow_y - 24.0, bv)
            dots.append(f'<circle cx="{bx_d:.1f}" cy="{by_d:.1f}" r="4.6" fill="#f3d27a" stroke="none" opacity=".72"/>')
        for su, sv in ((0.32, 0.40), (0.65, 0.56), (0.44, 0.76)):
            sx_d = _lerp(st_out_x + kdir * 22.0, st_in_x - kdir * 18.0, su)
            sy_d = _lerp(wy + 120.0, st_hem_y - 70.0, sv)
            dots.append(f'<circle cx="{sx_d:.1f}" cy="{sy_d:.1f}" r="4.6" fill="#f3d27a" stroke="none" opacity=".66"/>')
        butti_svg = "".join(dots)

    # 3) Ornate golden waist kamarbandh belt
    belt_d = f"M{wx_l - 8:.1f} {wy + 5:.1f} Q{wx_c:.1f} {wy + 17:.1f} {wx_r + 8:.1f} {wy + 5:.1f}"
    belt_hi = f"M{wx_l - 2:.1f} {wy + 1:.1f} Q{wx_c:.1f} {wy + 12:.1f} {wx_r + 2:.1f} {wy + 1:.1f}"
    gem_x = wx_c + (fd * (wx_r - wx_l) * 0.24 if v == "side" else (fd * 14.0 if v == "three_quarter" else 0.0))
    belt_svg = (
        f'<path d="{belt_d}" fill="none" stroke="{OUT}" stroke-width="25" stroke-linecap="round"/>'
        f'<path d="{belt_d}" fill="none" stroke="{tr}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="{belt_hi}" fill="none" stroke="#fff4ca" stroke-width="3.0" opacity=".72" stroke-linecap="round"/>'
        f'<ellipse cx="{gem_x:.1f}" cy="{wy + 10:.1f}" rx="8.5" ry="11.5" fill="{RED}" stroke="{OUT}" stroke-width="4.2"/>'
        f'<circle cx="{gem_x - 2.0:.1f}" cy="{wy + 7:.1f}" r="2.6" fill="#f6df96" stroke="none" opacity=".82"/>'
    )

    saree_lower_svg = (
        f'<g class="saree-action-drape">'
        # Standing-leg drape
        f'<path d="{st_body}" transform="translate(4 8)" fill="#2b1e36" opacity=".16" stroke="none"/>'
        f'<path d="{st_body}" fill="{lc}" stroke="{OUT}" stroke-width="7.2"/>'
        f'<clipPath id="{uid}_stClip"><path d="{st_body}"/></clipPath>'
        f'<g clip-path="url(#{uid}_stClip)">'
        f'<path d="M{waist_st_out - kdir * 16:.1f} {wy:.1f} L{waist_st_out + kdir * 42:.1f} {wy:.1f} '
        f'L{st_out_x + kdir * 46:.1f} {st_hem_y + 20:.1f} L{st_out_x - kdir * 18:.1f} {st_hem_y + 20:.1f} Z" '
        f'fill="{dark}" opacity=".42" stroke="none"/>'
        f'{"".join(st_pleats)}'
        f'</g>'
        f'{_svg_zari_stroke(st_hem_d, tr, w=11.0, out_w=19.0)}'
        # Inner parting shadow fold
        f'<path d="{gap_shadow}" fill="{deep}" stroke="{OUT}" stroke-width="4.5" opacity=".82"/>'
        # Parted & billowing kick-leg silk panel
        f'<path d="{billow_body}" transform="translate({kdir * 4:.1f} 8)" fill="#2b1e36" opacity=".16" stroke="none"/>'
        f'<path d="{billow_body}" fill="{lc}" stroke="{OUT}" stroke-width="7.2"/>'
        f'<clipPath id="{uid}_blClip"><path d="{billow_body}"/></clipPath>'
        f'<g clip-path="url(#{uid}_blClip)">'
        f'<path d="M{wx_c - kdir * 18:.1f} {wy:.1f} L{waist_st_in + kdir * 14:.1f} {wy:.1f} '
        f'L{waist_st_in + kdir * 14:.1f} {wy + 74:.1f} Q{wx_c:.1f} {wy + 94:.1f} {wx_c - kdir * 18:.1f} {wy + 70:.1f} Z" '
        f'fill="{dark}" opacity=".32" stroke="none"/>'
        f'{"".join(billow_pleats)}'
        f'{butti_svg}'
        f'</g>'
        f'{_svg_zari_stroke(billow_zari_d, tr, w=11.5, out_w=20.0)}'
        f'{belt_svg}'
        f'</g>'
    )

    fig.layers["lower2"] = [saree_lower_svg]
    # Prevent Figure.svg() from applying rigid skewX over our anatomically leg-locked drape
    if hasattr(fig, "cloth_sway"):
        fig.cloth_sway = 0.0

    # Replace stiff royal_sari static back bar (preserving any divine halo chunks) and add flowing trailing pallu
    if lower_kind == "royal_sari" and "back" in fig.layers:
        is_halo = getattr(fig, "_is_halo_chunk", None)
        fig.layers["back"] = [
            c for c in fig.layers["back"]
            if (callable(is_halo) and is_halo(c)) or ("halo" in c.lower())
        ]
    pallu_svg = _svg_trailing_pallu(
        view=v,
        facing=facing,
        part_amt=part_amt,
        pallu_sway=state.get("pallu_sway", -fd * 14.0),
        lc=lc,
        dark=dark,
        deep=deep,
        lite=lite,
        tr=tr,
    )
    if "back" in fig.layers:
        fig.layers["back"].append(pallu_svg)
    return True


def _svg_kick_whoosh(kx, ky, ax, ay, intensity, sc, facing=1, view="side"):
    """Warm Shin-chan crayon golden-amber kinetic arc trailing a martial kick (zero neon/cyan)."""
    inten = _clamp01(intensity)
    if inten < 0.12:
        return ""
    fd = 1.0 if facing >= 0 else -1.0
    dx, dy = ax - kx, ay - ky
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    tip_x, tip_y = ax + ux * 26.0 * sc, ay + uy * 26.0 * sc
    arc1 = (
        f"M{kx + fd * 12 * sc:.1f} {ky + 58 * sc:.1f} "
        f"Q{(kx + tip_x) * 0.5 + fd * 28 * sc:.1f} {(ky + tip_y) * 0.5 + 42 * sc:.1f} "
        f"{tip_x:.1f} {tip_y:.1f}"
    )
    arc2 = (
        f"M{kx + fd * 24 * sc:.1f} {ky + 78 * sc:.1f} "
        f"Q{(kx + tip_x) * 0.5 + fd * 38 * sc:.1f} {(ky + tip_y) * 0.5 + 62 * sc:.1f} "
        f"{tip_x - ux * 18 * sc:.1f} {tip_y + 18 * sc:.1f}"
    )
    return (
        f'<g class="kick-whoosh" opacity="{0.68 * inten:.2f}" stroke-linecap="round">'
        f'<path d="{arc1}" fill="none" stroke="#e8b85a" stroke-width="{7.2 * sc:.1f}"/>'
        f'<path d="{arc1}" fill="none" stroke="#f7e2a4" stroke-width="{3.0 * sc:.1f}"/>'
        f'<path d="{arc2}" fill="none" stroke="#d48c32" stroke-width="{4.5 * sc:.1f}" opacity=".76"/>'
        f'</g>'
    )


def _saree_kick_core(u, view="side", facing=1, sw=140.0, canon_actor=None, kick_style="front_snap"):
    """Balanced martial kick cycle (chamber -> crisp high kick -> controlled retraction) with
    saree-aware pleat parting, poised guard arms, and trailing pallu dynamics across side, 3/4, front."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(_safe_t(u))
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    is_warrior = (kick_style == "high_warrior")

    # 3-phase timing: 0..0.24 chamber -> 0.24..0.56 extension -> 0.56..1.00 retract & settle
    if u < 0.24:
        k_ch = _smoothstep(u / 0.24)
        k_ext = 0.0
        k_vel = 0.65 * math.sin(math.pi * (u / 0.24))
    elif u < 0.56:
        k_ch = 1.0
        k_ext = _smoothstep((u - 0.24) / 0.32)
        k_vel = math.sin(math.pi * ((u - 0.24) / 0.32))
    else:
        r_u = _smoothstep((u - 0.56) / 0.44)
        k_ext = 1.0 - _smoothstep(min(1.0, (u - 0.56) / 0.28))
        k_ch = 1.0 - r_u
        k_vel = -0.55 * math.sin(math.pi * r_u)

    peak_th = (86.0 if is_warrior else 76.0)
    peak_sh = (90.0 if is_warrior else 78.0)
    peak_lift = (0.90 if is_warrior else 0.82)

    # Interpolate kicking leg: stance -> chamber (high knee, tucked shin) -> crisp extension
    ch_th = 58.0 * k_ch
    ch_sh = -32.0 * k_ch
    ch_lift = 0.62 * k_ch

    k_th = _lerp(ch_th, peak_th, k_ext)
    k_sh = _lerp(ch_sh, peak_sh, k_ext)
    k_lift = _lerp(ch_lift, peak_lift, k_ext)
    k_foot = -24.0 * k_ext + 10.0 * k_ch * (1.0 - k_ext)

    if v == "side":
        # Near leg kicks cleanly in foreground; far leg stays rooted & braced
        near_key = "L" if fd > 0 else "R"
        far_key = "R" if fd > 0 else "L"
        legs = {
            near_key: dict(thigh=round(k_th, 2), shin=round(k_sh, 2), foot=round(k_foot, 2), lift=round(k_lift, 3)),
            far_key:  dict(thigh=round(-8.0 - 4.0 * k_ext, 2), shin=round(-12.0 - 3.0 * k_ext, 2), foot=6.0, lift=0.0),
        }
        # Poised martial guard arms: front arm guards high, rear arm counterbalances
        u_front = _lerp(24.0, 56.0 if is_warrior else 48.0, k_ch) + 14.0 * k_ext
        f_front = max(u_front + 18.0, _lerp(86.0, 128.0 if is_warrior else 118.0, k_ch) + 12.0 * k_ext)
        u_back = _lerp(-18.0, -44.0 if is_warrior else -36.0, k_ext)
        f_back = max(u_back + 14.0, _lerp(26.0, 8.0, k_ext))
        arms = [
            _side_arm(far_key, u_front, f_front, facing=facing, hand="fist" if is_warrior else "open", back=True),
            _side_arm(near_key, u_back, f_back, facing=facing, hand="fist", back=False),
        ]
        lean = -fd * (4.5 * k_ch + (4.2 if is_warrior else 3.2) * k_ext)
    elif v == "three_quarter":
        # Forward-facing leg kicks out cleanly into 3/4 space; rear leg stays grounded
        kick_key = "R" if fd > 0 else "L"
        stand_key = "L" if fd > 0 else "R"
        legs = {
            kick_key:  dict(thigh=round(k_th * 0.96, 2), shin=round(k_sh * 0.94, 2), foot=round(k_foot, 2), lift=round(k_lift, 3)),
            stand_key: dict(thigh=round(-6.0 - 4.0 * k_ext, 2), shin=round(-8.0 - 3.0 * k_ext, 2), foot=4.0, lift=0.0),
        }
        # Poised martial guard (crisp bent-elbow front guard + balanced rear chamber arm)
        u_lead = 26.0 + 22.0 * k_ch + 10.0 * k_ext
        f_lead = 96.0 + 34.0 * k_ch + 8.0 * k_ext
        u_rear = 18.0 + 18.0 * k_ext
        f_rear = -28.0 - 22.0 * k_ch
        if fd > 0:
            arms = [
                Arm("L", round(u_rear, 2), round(f_rear, 2), hand="fist"),
                Arm("R", round(u_lead, 2), round(f_lead, 2), hand="fist" if is_warrior else "open"),
            ]
        else:
            arms = [
                Arm("L", round(u_lead, 2), round(f_lead, 2), hand="fist" if is_warrior else "open"),
                Arm("R", round(u_rear, 2), round(f_rear, 2), hand="fist"),
            ]
        lean = -fd * (3.5 * k_ch + 3.2 * k_ext)
    else:
        # Front view: poised side/crescent kick on right leg (or left when facing=-1)
        kick_key = "R" if fd > 0 else "L"
        stand_key = "L" if fd > 0 else "R"
        legs = {
            kick_key:  dict(thigh=round(k_th * 0.90, 2), shin=round(k_sh * 0.94, 2), foot=round(k_foot, 2), lift=round(k_lift, 3)),
            stand_key: dict(thigh=round(6.0 + 3.0 * k_ext, 2), shin=round(-4.0 - 2.0 * k_ext, 2), foot=0.0, lift=0.0),
        }
        u_k = 24.0 + 22.0 * k_ext
        f_k = 92.0 + 32.0 * k_ch
        u_s = 22.0 + 20.0 * k_ch + 8.0 * k_ext
        f_s = -26.0 - 20.0 * k_ch
        if fd > 0:
            arms = [
                Arm("L", round(u_s, 2), round(f_s, 2), hand="fist"),
                Arm("R", round(u_k, 2), round(f_k, 2), hand="fist" if is_warrior else "open"),
            ]
        else:
            arms = [
                Arm("L", round(u_k, 2), round(f_k, 2), hand="fist" if is_warrior else "open"),
                Arm("R", round(u_s, 2), round(f_s, 2), hand="fist"),
            ]
        lean = -fd * (3.0 * k_ch + 2.8 * k_ext)

    bob = round(-14.0 * k_ext + 8.0 * k_ch * (1.0 - k_ext), 2)
    sx, sy = anim.squash_stretch(0.035 * k_ext - 0.025 * k_ch * (1.0 - k_ext), max_delta=0.045)
    act_name = "martial_kick" if is_warrior else "saree_kick"

    return _apply_canon_to_state(dict(
        action=act_name,
        arms=arms,
        legs=legs,
        pose="stand",
        bob=bob,
        dx=round(fd * 14.0 * k_ext, 2),
        lean=round(lean, 2),
        head_tilt=round(fd * (2.5 * k_ext), 2),
        head_nod_dy=round(-2.5 * k_ext, 2),
        squash_x=sx,
        squash_y=sy,
        expression="fierce" if (is_warrior and k_ext > 0.35) else "determined",
        mouth="shout" if (is_warrior and k_ext > 0.45) else "stern",
        lid=0.0,
        gaze=(round(fd * 5.5, 2), round(-1.5 * k_ext, 2)),
        brow_dy=round(2.4 * max(k_ch, k_ext), 2),
        hair_sway=round(-fd * (8.0 * k_ch + 14.0 * k_ext + 5.0 * k_vel), 2),
        cloth_sway=round(-fd * (6.0 * k_ch + 12.0 * k_ext), 2),
        pallu_sway=round(-fd * (12.0 * k_ch + 18.0 * k_ext + 6.0 * k_vel), 2),
        neck_sway=round(-fd * (3.5 * k_ext), 2),
        jewel_sway=(round(-7.5 * k_ext, 2), round(-6.0 * k_ext, 2)),
        fx_hook=("saree_kick_arc", dict(intensity=round(k_ext * (1.0 if k_ext > 0.25 else 0.0), 3))),
    ), canon_actor, view=view, facing=facing)


def saree_kick(u, view="side", facing=1, sw=140.0, canon_actor=None, kick_style="front_snap"):
    """Graceful saree-aware martial kick (chamber -> high snap kick -> settle) with parted pleats,
    golden zari hem sweep, balanced torso, and trailing pallu across side, 3/4, and front views."""
    return _saree_kick_core(u, view=view, facing=facing, sw=sw, canon_actor=canon_actor, kick_style=kick_style)


def martial_kick(u, view="side", facing=1, sw=140.0, canon_actor=None):
    """Heroic warrior high martial kick supporting both saree-clad goddesses/women (Durga, Parvati,
    Chandika, generic female) and male warriors across side, 3/4, and front views."""
    return _saree_kick_core(u, view=view, facing=facing, sw=sw, canon_actor=canon_actor, kick_style="high_warrior")


def martial_stance(t, view="3/4", facing=1, sw=140.0, canon_actor=None):
    """Grounded, breathing athletic martial stance with poised lead-knee lift, balanced torso,
    guard arms, and graceful saree pleat parting across side, 3/4, and front views."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    p = _safe_t(t) % 1.0
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0
    b, chest_dy, sh_dy, b_sq = _devotional_breath(p, cycles=1.0, chest_amp=4.2, shoulder_amp=4.5, sq_amp=0.016)
    pulse = math.sin(2.0 * math.pi * p)

    lead_th = 42.0 + 4.5 * pulse
    lead_sh = -14.0 + 3.0 * pulse
    lead_lift = 0.42 + 0.04 * pulse

    if v == "side":
        near_key = "L" if fd > 0 else "R"
        far_key = "R" if fd > 0 else "L"
        legs = {
            near_key: dict(thigh=round(lead_th, 2), shin=round(lead_sh, 2), foot=-8.0, lift=round(lead_lift, 3)),
            far_key:  dict(thigh=-18.0, shin=-20.0, foot=10.0, lift=0.0),
        }
        arms = [
            _side_arm(far_key, 48.0 + 4.0 * pulse, 118.0 + 5.0 * pulse, facing=facing, hand="open", back=True, dy=sh_dy),
            _side_arm(near_key, -16.0 - 3.0 * pulse, 52.0 + 4.0 * pulse, facing=facing, hand="fist", back=False, dy=sh_dy),
        ]
        lean = fd * (3.2 + 0.8 * pulse)
    elif v == "three_quarter":
        lead_key = "R" if fd > 0 else "L"
        rear_key = "L" if fd > 0 else "R"
        legs = {
            lead_key: dict(thigh=round(lead_th, 2), shin=round(lead_sh, 2), foot=-6.0, lift=round(lead_lift, 3)),
            rear_key: dict(thigh=-14.0, shin=-16.0, foot=6.0, lift=0.0),
        }
        arms = [
            Arm("L", round(30.0 + 3.0 * pulse, 2), round(76.0 + 4.0 * pulse, 2), hand="fist", dy=sh_dy),
            Arm("R", round(46.0 + 4.0 * pulse, 2), round(88.0 + 5.0 * pulse, 2), hand="open", dy=sh_dy),
        ]
        lean = fd * (2.4 + 0.6 * pulse)
    else:
        lead_key = "R" if fd > 0 else "L"
        rear_key = "L" if fd > 0 else "R"
        legs = {
            lead_key: dict(thigh=round(lead_th * 0.92, 2), shin=round(lead_sh, 2), foot=-4.0, lift=round(lead_lift, 3)),
            rear_key: dict(thigh=12.0, shin=-6.0, foot=0.0, lift=0.0),
        }
        arms = [
            Arm("L", round(34.0 + 3.0 * pulse, 2), round(82.0 + 4.0 * pulse, 2), hand="fist", dy=sh_dy),
            Arm("R", round(44.0 + 4.0 * pulse, 2), round(88.0 + 4.0 * pulse, 2), hand="open", dy=sh_dy),
        ]
        lean = -fd * (1.8 + 0.5 * pulse)

    sx, sy = anim.squash_stretch(b_sq, max_delta=0.03)
    return _apply_canon_to_state(dict(
        action="martial_stance",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=round(10.0 + chest_dy, 2),
        dx=0.0,
        lean=round(lean, 2),
        head_tilt=round(fd * (1.2 + 0.9 * pulse), 2),
        head_nod_dy=round(chest_dy * 0.45, 2),
        squash_x=sx,
        squash_y=sy,
        expression="determined",
        mouth="stern",
        lid=0.0,
        gaze=(round(fd * 5.0, 2), 0.0),
        brow_dy=1.6,
        hair_sway=round(-fd * (5.5 + 3.5 * math.sin(2.0 * math.pi * (p - 0.14))), 2),
        cloth_sway=round(-fd * (4.5 + 2.8 * pulse), 2),
        pallu_sway=round(-fd * (11.0 + 5.5 * math.sin(2.0 * math.pi * (p - 0.18))), 2),
        neck_sway=round(-fd * 2.5, 2),
        jewel_sway=(round(-3.5 * pulse, 2), round(-2.8 * pulse, 2)),
        fx_hook=None,
    ), canon_actor, view=view, facing=facing)


def saree_leap(u, view="side", facing=1, sw=140.0, canon_actor=None):
    """Dynamic athletic leap with high front knee-lift, trailing rear leg, billowing parted saree
    pleats, golden zari hem sweep, and wind-whipped trailing pallu across side, 3/4, and front views."""
    if canon_actor is not None and abs(float(sw) - 140.0) < 1e-6:
        sw = _canon_actor_sw(canon_actor, default=sw)
    u = _clamp01(_safe_t(u))
    v = _norm_view(view)
    fd = 1.0 if facing >= 0 else -1.0

    # 0..0.20 crouch -> 0.20..0.78 airborne parabolic arc -> 0.78..1.00 cushioned landing
    if u < 0.20:
        crouch = _smoothstep(u / 0.20)
        air = 0.0
    elif u < 0.78:
        crouch = 0.0
        air = math.sin(math.pi * ((u - 0.20) / 0.58))
    else:
        crouch = math.sin(math.pi * ((u - 0.78) / 0.22)) * 0.82
        air = 0.0

    bob = round(-78.0 * air + 40.0 * crouch, 2)
    f_th = 68.0 * air + 26.0 * crouch
    f_sh = -14.0 * air - 28.0 * crouch
    f_lift = 0.86 * air + 0.18 * crouch
    b_th = -38.0 * air - 12.0 * crouch
    b_sh = -58.0 * air - 16.0 * crouch
    b_lift = 0.42 * air

    if v == "side":
        near_key = "L" if fd > 0 else "R"
        far_key = "R" if fd > 0 else "L"
        legs = {
            near_key: dict(thigh=round(f_th, 2), shin=round(f_sh, 2), foot=round(-18.0 * air, 2), lift=round(f_lift, 3)),
            far_key:  dict(thigh=round(b_th, 2), shin=round(b_sh, 2), foot=round(24.0 * air, 2), lift=round(b_lift, 3)),
        }
        arms = [
            _side_arm(far_key, _lerp(-20.0, 74.0, air), _lerp(24.0, 124.0, air), facing=facing, hand="open", back=True),
            _side_arm(near_key, _lerp(16.0, -48.0, air), _lerp(42.0, 12.0, air), facing=facing, hand="open", back=False),
        ]
        lean = fd * (9.5 * air + 7.0 * crouch)
    elif v == "three_quarter":
        lead_key = "R" if fd > 0 else "L"
        rear_key = "L" if fd > 0 else "R"
        legs = {
            lead_key: dict(thigh=round(f_th * 0.94, 2), shin=round(f_sh, 2), foot=round(-14.0 * air, 2), lift=round(f_lift, 3)),
            rear_key: dict(thigh=round(b_th * 0.85, 2), shin=round(b_sh * 0.85, 2), foot=round(18.0 * air, 2), lift=round(b_lift, 3)),
        }
        arms = [
            Arm("L", round(24.0 + 42.0 * air, 2), round(48.0 + 44.0 * air, 2), hand="open"),
            Arm("R", round(36.0 + 48.0 * air, 2), round(56.0 + 50.0 * air, 2), hand="open"),
        ]
        lean = fd * (6.5 * air + 5.0 * crouch)
    else:
        lead_key = "R" if fd > 0 else "L"
        rear_key = "L" if fd > 0 else "R"
        legs = {
            lead_key: dict(thigh=round(f_th * 0.86, 2), shin=round(f_sh, 2), foot=round(-12.0 * air, 2), lift=round(f_lift, 3)),
            rear_key: dict(thigh=round(14.0 + 16.0 * air, 2), shin=round(-12.0 - 18.0 * air, 2), foot=round(12.0 * air, 2), lift=round(b_lift, 3)),
        }
        arms = [
            Arm("L", round(28.0 + 48.0 * air, 2), round(52.0 + 48.0 * air, 2), hand="open"),
            Arm("R", round(28.0 + 48.0 * air, 2), round(52.0 + 48.0 * air, 2), hand="open"),
        ]
        lean = -fd * (3.5 * air)

    sx, sy = anim.squash_stretch(0.055 * air - 0.060 * crouch, max_delta=0.065)
    return _apply_canon_to_state(dict(
        action="saree_leap",
        arms=arms,
        legs=legs,
        pose="stand",
        bob=bob,
        dx=round(fd * 24.0 * air, 2),
        lean=round(lean, 2),
        head_tilt=round(fd * (3.2 * air), 2),
        head_nod_dy=round(-4.0 * air + 4.0 * crouch, 2),
        squash_x=sx,
        squash_y=sy,
        expression="determined",
        mouth="ah" if air > 0.35 else "smile",
        lid=0.0,
        gaze=(round(fd * 5.0, 2), round(-2.0 * air, 2)),
        brow_dy=round(2.0 * air, 2),
        hair_sway=round(-fd * (18.0 * air + 4.0 * crouch), 2),
        cloth_sway=round(-fd * (14.0 * air), 2),
        pallu_sway=round(-fd * (24.0 * air + 6.0 * crouch), 2),
        neck_sway=round(-fd * 5.0 * air, 2),
        jewel_sway=(round(-9.0 * air, 2), round(-7.5 * air, 2)),
        fx_hook=None,
    ), canon_actor, view=view, facing=facing)


# ===========================================================================
# REGISTRY & UNIFIED FRAME RENDERER
# ===========================================================================
ACTIONS = {
    "namaste_deep": namaste_deep,
    "aarti_circle": aarti_circle,
    "offer_flowers": offer_flowers,
    "meditate_breathe": meditate_breathe,
    "meditate": meditate_breathe,
    "dhyana": meditate_breathe,
    "padmasana": meditate_breathe,
    "sukhasana": lambda t, view="front", facing=1, sw=140.0, canon_actor=None: meditate_breathe(
        t, view=view, facing=facing, sw=sw, canon_actor=canon_actor, seat_style="sukhasana"
    ),
    "sit_cross_legged": lambda t, view="front", facing=1, sw=140.0, canon_actor=None: meditate_breathe(
        t, view=view, facing=facing, sw=sw, canon_actor=canon_actor, seat_style="sukhasana"
    ),
    "prostrate_pranam": prostrate_pranam,
    "point_dramatic": point_dramatic,
    "wave_greet": wave_greet,
    "pick_up_object": pick_up_object,
    "laugh_hearty": laugh_hearty,
    "cry_wipe_tears": cry_wipe_tears,
    "sit_stand_chair": sit_stand_chair,
    "step_up_stairs": step_up_stairs,
    "sit_padmasana_chant": sit_padmasana_chant,
    "pour_abhishekam": pour_abhishekam,
    "blow_shankha": blow_shankha,
    "shankha": blow_shankha,
    "play_bansuri": play_bansuri,
    "draw_sword_salute": draw_sword_salute,
    "kneel_receive_blessing": kneel_receive_blessing,
    "bless_abhaya": bless_abhaya,
    "namaste": namaste_deep,
    "walk": walk,
    "run": run,
    "march": march,
    "saree_kick": saree_kick,
    "martial_kick": martial_kick,
    "martial_stance": martial_stance,
    "saree_leap": saree_leap,
}

ACTIONS_META = {
    "namaste_deep":     dict(category="devotional", kind="oneshot", default_view="front"),
    "aarti_circle":     dict(category="devotional", kind="cycle",   default_view="front"),
    "offer_flowers":    dict(category="devotional", kind="oneshot", default_view="front"),
    "meditate_breathe": dict(category="devotional", kind="cycle",   default_view="front"),
    "meditate":         dict(category="devotional", kind="cycle",   default_view="front"),
    "dhyana":           dict(category="devotional", kind="cycle",   default_view="front"),
    "padmasana":        dict(category="devotional", kind="cycle",   default_view="front"),
    "sukhasana":        dict(category="devotional", kind="cycle",   default_view="front"),
    "sit_cross_legged": dict(category="devotional", kind="cycle",   default_view="front"),
    "prostrate_pranam": dict(category="devotional", kind="oneshot", default_view="side"),
    "point_dramatic":   dict(category="everyday",   kind="oneshot", default_view="3/4"),
    "wave_greet":       dict(category="everyday",   kind="cycle",   default_view="front"),
    "pick_up_object":   dict(category="everyday",   kind="oneshot", default_view="side"),
    "laugh_hearty":     dict(category="everyday",   kind="cycle",   default_view="front"),
    "cry_wipe_tears":   dict(category="everyday",   kind="cycle",   default_view="front"),
    "sit_stand_chair":  dict(category="everyday",   kind="oneshot", default_view="side"),
    "step_up_stairs":         dict(category="everyday",     kind="cycle",   default_view="side"),
    "sit_padmasana_chant":    dict(category="mythological", kind="cycle",   default_view="front"),
    "pour_abhishekam":        dict(category="mythological", kind="oneshot", default_view="3/4"),
    "blow_shankha":           dict(category="mythological", kind="oneshot", default_view="3/4"),
    "shankha":                dict(category="mythological", kind="oneshot", default_view="3/4"),
    "play_bansuri":           dict(category="mythological", kind="cycle",   default_view="3/4"),
    "draw_sword_salute":      dict(category="mythological", kind="oneshot", default_view="3/4"),
    "kneel_receive_blessing": dict(category="mythological", kind="oneshot", default_view="3/4"),
    "bless_abhaya":           dict(category="devotional",   kind="cycle",   default_view="front"),
    "namaste":                dict(category="devotional",   kind="oneshot", default_view="front"),
    "walk":                   dict(category="locomotion",   kind="cycle",   default_view="side"),
    "run":                    dict(category="locomotion",   kind="cycle",   default_view="side"),
    "march":                  dict(category="locomotion",   kind="cycle",   default_view="side"),
    "saree_kick":             dict(category="martial",      kind="oneshot", default_view="side"),
    "martial_kick":           dict(category="martial",      kind="oneshot", default_view="side"),
    "martial_stance":         dict(category="martial",      kind="cycle",   default_view="3/4"),
    "saree_leap":             dict(category="martial",      kind="oneshot", default_view="side"),
}


def action_frame(action_name, t, figure_kwargs=None, w=1080, h=1440, bg="#f5ead4",
                 sc=None, x=None, y=None, boil=0, uid="ha", canon_actor=None,
                 flip=False, **action_kwargs):
    """Render a complete SVG frame for any registered action in front, 3/4, or side view.

    Supports both generic `crayon_human.Figure` (default, `canon_actor=None`) and any canon
    mythology actor (`canon_actor="shiva" | "vishnu" | "parvati" | "indra" | "chandika" |
    "durga" | "rama" | "krishna" | "lakshmi" | "hanuman" | "raktabija"` or any callable builder).
    """
    uid = _sanitize_svg_uid(uid, default="ha")
    if isinstance(w, bool):
        w = 1080
    else:
        try:
            fw = float(w)
            w = max(16, int(round(fw))) if math.isfinite(fw) else 1080
        except (TypeError, ValueError):
            w = 1080
    if isinstance(h, bool):
        h = 1440
    else:
        try:
            fh = float(h)
            h = max(16, int(round(fh))) if math.isfinite(fh) else 1440
        except (TypeError, ValueError):
            h = 1440
    if isinstance(boil, bool):
        boil = 0
    else:
        try:
            fboil = float(boil)
            boil = int(fboil) if math.isfinite(fboil) else 0
        except (TypeError, ValueError):
            boil = 0
    try:
        ft = float(t)
        t = ft if math.isfinite(ft) else 0.0
    except (TypeError, ValueError):
        t = 0.0
    if sc is not None:
        try:
            fsc = float(sc)
            sc = fsc if (math.isfinite(fsc) and fsc > 0.0) else None
        except (TypeError, ValueError):
            sc = None
    if x is not None:
        try:
            fx_in = float(x)
            x = fx_in if math.isfinite(fx_in) else None
        except (TypeError, ValueError):
            x = None
    if y is not None:
        try:
            fy_in = float(y)
            y = fy_in if math.isfinite(fy_in) else None
        except (TypeError, ValueError):
            y = None
    act_key = re.sub(r"[\s\-]+", "_", str(action_name).strip().lower())
    if act_key not in ACTIONS:
        raise KeyError(f"Unknown action {action_name!r}. Available: {sorted(ACTIONS)}")

    fk = dict(figure_kwargs or {})
    if canon_actor is None and "canon_actor" in fk:
        canon_actor = fk.pop("canon_actor")
    else:
        fk.pop("canon_actor", None)
    fk_flip = fk.pop("flip", None)
    eff_flip = bool(flip) or bool(fk_flip)
    if "build" in fk:
        raw_b = fk["build"]
        if isinstance(raw_b, bool):
            fk["build"] = 1.0
        else:
            try:
                fb = float(raw_b)
                fk["build"] = fb if (math.isfinite(fb) and fb > 0.0) else 1.0
            except (TypeError, ValueError):
                fk["build"] = 1.0

    meta = ACTIONS_META[act_key]
    raw_view = fk.get("view", meta["default_view"])
    v = _norm_view(raw_view)
    raw_facing = fk.get("facing", 1)
    if isinstance(raw_facing, bool) or raw_facing is None:
        facing = 1
    else:
        try:
            ffac = float(raw_facing)
            facing = (1 if ffac >= 0 else -1) if math.isfinite(ffac) else 1
        except (TypeError, ValueError):
            facing = 1
    fd = 1.0 if facing >= 0 else -1.0

    if canon_actor is not None:
        sw = _canon_actor_sw(canon_actor, default=_sw_for(fk))
    else:
        sw = _sw_for(fk)

    # Compute base 2-arm action state (retargeting onto canon multi-arm rig happens after canon build)
    state = ACTIONS[act_key](t, view=raw_view, facing=facing, sw=sw, **action_kwargs)
    primary_arms = list(state["arms"])

    if canon_actor is not None:
        eff_sc = float(sc) if sc is not None else (h / 1820.0)
    else:
        eff_sc = float(sc) if sc is not None else (h / 1620.0)
    ground_y = h * 0.90
    base_x = float(x) if x is not None else (w * 0.50)
    pose_cur = state.get("pose", "stand")
    if pose_cur == "seat":
        base_y = float(y) if y is not None else (ground_y - 760.0 * eff_sc)
    elif pose_cur == "kneel":
        base_y = float(y) if y is not None else (ground_y - 775.0 * eff_sc)
    else:
        base_y = float(y) if y is not None else (ground_y - 1150.0 * eff_sc)

    extra_canon_dx = 0.0
    if canon_actor is not None and x is None:
        if act_key == "point_dramatic":
            extra_canon_dx = -fd * 78.0
        elif act_key in ("blow_shankha", "shankha"):
            extra_canon_dx = -fd * 36.0
    fig_x = base_x + (state.get("dx", 0.0) + extra_canon_dx) * eff_sc
    fig_y = base_y + state.get("bob", 0.0) * eff_sc
    if act_key in ("prostrate_pranam", "kneel_receive_blessing") and pose_cur == "kneel":
        fig_y = (ground_y - 775.0 * eff_sc) + max(0.0, state.get("bob", 155.0) - 155.0) * eff_sc

    builder_defs_svg = ""
    if canon_actor is not None:
        fig = _build_canon_actor(canon_actor, uid, raw_view, facing, state, fk)
        if isinstance(fig, tuple):
            if len(fig) >= 2 and isinstance(fig[1], str) and fig[1]:
                builder_defs_svg = fig[1]
            fig = fig[0] if len(fig) >= 1 else ""
        target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", None)
        if target_fig is not None and hasattr(target_fig, "arms"):
            actual_sw = float(getattr(target_fig, "sw", sw))
            if abs(actual_sw - sw) > 1.0:
                sw = actual_sw
                state = ACTIONS[act_key](t, view=raw_view, facing=facing, sw=sw, **action_kwargs)
                primary_arms = list(state["arms"])
            posed_arms = retarget_canon_arms(
                target_fig.arms,
                primary_arms,
                action_name=act_key,
                view=v,
                facing=facing,
            )
            _repose_figure_arms(target_fig, posed_arms)
            fig_sk = getattr(target_fig, "sk", {"mid": "#e0a878", "light": "#f6d3b4", "shade": "#b3744a"})
        else:
            fig_sk = getattr(fig, "sk", {"mid": "#e0a878", "light": "#f6d3b4", "shade": "#b3744a"})
    else:
        if act_key in ("saree_kick", "saree_leap"):
            fig_params = dict(
                gender="female",
                skin="tan",
                hair="braid",
                lower="sari",
                lower_color="#c83832",
                upper="blouse",
                upper_color="#e09a38",
                jewelry=("earrings", "bangles", "anklets"),
            )
        else:
            fig_params = dict(
                gender="male",
                skin="tan",
                hair="short",
                lower="dhoti",
                lower_color="#f5ecd8",
                upper="kurta",
                upper_color="#e07a32",
                jewelry=("earrings", "bangles"),
            )
        fig_params.update(fk)
        fig_params["view"] = raw_view
        fig_params["facing"] = facing
        fig_params["pose"] = pose_cur
        fig_params["arms"] = primary_arms
        if state.get("legs") is not None:
            fig_params["legs"] = state["legs"]
        for k in (
            "expression", "eyes", "mouth", "lid", "blink", "gaze", "brow_dy",
            "head_tilt", "head_nod_dy", "hair_sway", "cloth_sway", "pallu_sway",
            "neck_sway", "jewel_sway",
        ):
            if k in state and state[k] is not None:
                fig_params[k] = state[k]

        fig = Figure(uid, **fig_params)
        fig_sk = fig.sk

    if isinstance(fig, tuple):
        if len(fig) >= 2 and isinstance(fig[1], str) and fig[1]:
            builder_defs_svg += fig[1]
        fig = fig[0] if len(fig) >= 1 else ""
    _saree_target = fig if hasattr(fig, "layers") else getattr(fig, "main", None)
    if _saree_target is not None and hasattr(_saree_target, "layers"):
        _apply_saree_action_drape(_saree_target, state, view=v, facing=facing, act_key=act_key, figure_kwargs=fk)
        if act_key in _SEATED_MEDITATION_ACTIONS:
            _ss_cur = action_kwargs.get("seat_style") or (
                state.get("legs", {}).get("seat_style") if isinstance(state.get("legs"), dict) else "padmasana"
            )
            _asana_cur = action_kwargs.get("include_asana")
            _ph_cur = (t / 4.0) % 1.0 if math.isfinite(t) else 0.5
            _apply_dhyana_seated_polish(
                _saree_target,
                state,
                view=v,
                facing=facing,
                seat_style=_ss_cur or "padmasana",
                include_asana=_asana_cur,
                mudra=action_kwargs.get("mudra", "dhyana_lap"),
                phase=_ph_cur,
                uid=uid,
            )
    if fig is None:
        fig = ""
    if isinstance(fig, str):
        _raw_svg = fig
        _raw_sc = eff_sc * 1.35
        _raw_sx = -_raw_sc if eff_flip else _raw_sc
        _raw_ty = ground_y - 185.0 * _raw_sc

        class _RawSvgActor:
            def __init__(self, content):
                self._content = content

            def svg(self):
                return self._content

        fig = _RawSvgActor(
            f'<g transform="translate({fig_x:.1f} {_raw_ty:.1f}) scale({_raw_sx:.4f} {_raw_sc:.4f}) '
            f'translate(-540 -460)">{_raw_svg}</g>'
        )
    else:
        try:
            fig.place(fig_x, fig_y, eff_sc, flip=eff_flip)
        except TypeError:
            fig.place(fig_x, fig_y, eff_sc)

    lean = state.get("lean", 0.0)
    sq_x = state.get("squash_x", 1.0)
    sq_y = state.get("squash_y", 1.0)
    pivot_x = fig_x
    pivot_y = ground_y
    wrapped = anim.wrap_squash_stretch(fig, pivot_x, pivot_y, sx=sq_x, sy=sq_y, deg=lean)

    bg_svg = bg if str(bg).lstrip().startswith("<") else f'<rect width="{w}" height="{h}" fill="{bg}"/>'
    if not str(bg).lstrip().startswith("<"):
        bg_svg += f'<rect x="0" y="{ground_y + 10*eff_sc:.1f}" width="{w}" height="{h - ground_y:.1f}" fill="#2b1e36" opacity=".04"/>'

    extra_defs = ""
    if builder_defs_svg:
        _bds = builder_defs_svg.strip()
        if _bds.startswith("<defs") and _bds.endswith("</defs>"):
            bg_svg = _bds + bg_svg
        else:
            extra_defs += builder_defs_svg
    fg_svg = ""
    fx_hook = state.get("fx_hook")

    if fx_hook:
        hook_name, hdata = fx_hook
        if hook_name == "aarti_diya":
            arm = primary_arms[hdata["arm_idx"]]
            W_d, _ = _wrist_pos(arm, view=v, facing=facing, sw=sw)
            wx, wy = _design_to_world(W_d[0], W_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            d_defs, d_fg = _svg_brass_diya_thali(wx, wy, eff_sc, hdata["phase"], hdata["flame_lag_x"], uid=f"{uid}_diya")
            extra_defs += d_defs
            fg_svg += d_fg

        elif hook_name == "namaste_glow":
            if hdata.get("side_palms"):
                arm = primary_arms[-1]
                W_d, _ = _wrist_pos(arm, view=v, facing=facing, sw=sw)
                wx, wy = _design_to_world(W_d[0], W_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
                fg_svg += _svg_side_namaste_palms(wx, wy, eff_sc, fig_sk)
            inten = hdata.get("intensity", 0.0)
            if inten > 0.15:
                gx, gy = _design_to_world(540.0 + (fd * 115.0 if v == "side" else 0.0), 1030.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
                extra_defs += (
                    f'<radialGradient id="{uid}_nglow" cx="50%" cy="50%" r="50%">'
                    f'<stop offset="0" stop-color="#fff7d1" stop-opacity="{0.42*inten:.2f}"/>'
                    f'<stop offset="1" stop-color="#ffd25a" stop-opacity="0"/></radialGradient>'
                )
                fg_svg += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{150*eff_sc:.1f}" fill="url(#{uid}_nglow)" stroke="none"/>'

        elif hook_name == "offer_flowers":
            od = hdata["origin_d"]
            ox, oy = _design_to_world(od[0], od[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            if hdata["has_scoop"]:
                fg_svg += _svg_flower_cluster(ox, oy, eff_sc)
            if hdata["u_shower"] > 0.0:
                sx0, sy0 = _design_to_world(
                    540.0 + (fd * 220.0 if v == "side" else 0.0), 965.0,
                    fig_x, base_y, eff_sc, pivot_x, pivot_y, 0.0, 1.0, 1.0,
                )
                fg_svg += _svg_petal_shower(sx0, sy0, hdata["u_shower"], eff_sc, facing=facing, view=v)

        elif hook_name == "meditate_aura":
            ax, ay = _design_to_world(540.0, 1020.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            a_defs, a_bg = _svg_meditation_aura(ax, ay, hdata["t"], eff_sc, uid=f"{uid}_med")
            extra_defs += a_defs
            bg_svg += a_bg
            bp = _clamp01(_safe_float_finite(hdata.get("breath", 0.5), 0.5))
            # Soft warm-gold prana breath radiance centered gently at the crown/mudra (never a hard ring over fingers)
            cx_p, cy_p = _dhyana_lap_anchor(v, facing=facing, arm_dy=0.0)
            mx, my = _design_to_world(cx_p, cy_p - 16.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            extra_defs += (
                f'<radialGradient id="{uid}_pranaG" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="#fff4cc" stop-opacity="{0.26 + 0.16*bp:.2f}"/>'
                f'<stop offset="55%" stop-color="#f2c45a" stop-opacity="{0.10 + 0.08*bp:.2f}"/>'
                f'<stop offset="100%" stop-color="#e8b84b" stop-opacity="0"/>'
                f'</radialGradient>'
            )
            fg_svg += (
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{(92 + 16*bp)*eff_sc:.1f}" '
                f'fill="url(#{uid}_pranaG)" stroke="none"/>'
            )

        elif hook_name == "point_dramatic":
            arm = primary_arms[hdata["arm_idx"]]
            W_d, E_d = _wrist_pos(arm, view=v, facing=facing, sw=sw)
            dx_a, dy_a = W_d[0] - E_d[0], W_d[1] - E_d[1]
            L_a = math.hypot(dx_a, dy_a) or 1.0
            tip_d = (W_d[0] + dx_a / L_a * 88.0, W_d[1] + dy_a / L_a * 88.0)
            tx, ty = _design_to_world(tip_d[0], tip_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            fg_svg += _svg_point_emphasis(tx, ty, hdata["intensity"], eff_sc, facing=facing)

        elif hook_name == "pick_up_kalasha":
            if hdata["held"]:
                arm = primary_arms[hdata["arm_idx"]]
                W_d, _ = _wrist_pos(arm, view=v, facing=facing, sw=sw)
                kx, ky = _design_to_world(W_d[0], W_d[1] + 52.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
                fg_svg += _svg_brass_kalasha(kx, ky, eff_sc, grounded=False)
            else:
                gx = base_x + (fd * 195.0 if v == "side" else 85.0) * eff_sc
                gy = ground_y - 36.0 * eff_sc
                fg_svg += _svg_brass_kalasha(gx, gy, eff_sc, grounded=True)

        elif hook_name == "laugh_lines":
            hx, hy = _design_to_world(540.0, 745.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            fg_svg += _svg_laugh_lines(hx, hy, hdata["phase"], eff_sc)

        elif hook_name == "teardrops":
            el_d = (540.0 + (fd * 65.5 if v == "side" else (-48.0 if v == "front" else fd * 28.0)), 766.0 if v == "side" else 774.0)
            er_d = (540.0 + (fd * 65.5 if v == "side" else (48.0 if v == "front" else fd * 62.0)), 766.0 if v == "side" else 774.0)
            el_w = _design_to_world(el_d[0], el_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            er_w = _design_to_world(er_d[0], er_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            fg_svg += _svg_teardrops(el_w, er_w, hdata["phase"], eff_sc, facing=facing, view=v)

        elif hook_name == "wooden_chair":
            chair_x = base_x - (fd * 92.0 if v != "front" else 0.0) * eff_sc
            bg_svg += _svg_wooden_chair(chair_x, ground_y, eff_sc, facing=facing, view=v)

        elif hook_name == "temple_steps":
            bg_svg += _svg_temple_steps(base_x, ground_y, eff_sc, facing=facing, w=w)

        elif hook_name == "padmasana_chant":
            ax, ay = _design_to_world(540.0, 1020.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            md = (540.0 + (fd * 92.0 if v == "side" else (fd * 28.0 if v == "three_quarter" else 0.0)), 836.0 if v == "side" else 846.0)
            mx, my = _design_to_world(md[0], md[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            p_defs, p_bg, p_fg = _svg_padmasana_chant_fx(ax, ay, mx, my, ground_y, hdata["t"], eff_sc, view=v, facing=facing, uid=f"{uid}_pch")
            extra_defs += p_defs
            bg_svg += p_bg
            fg_svg += p_fg

        elif hook_name == "abhishekam_pour":
            kd = hdata["kalasha_d"]
            kx, ky = _design_to_world(kd[0], kd[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            a_defs, a_bg, a_fg = _svg_abhishekam_pour(
                kx, ky, hdata["tilt_deg"], hdata["pour_intensity"], ground_y, eff_sc,
                facing=facing, view=v, phase=hdata["phase"], uid=f"{uid}_abh",
            )
            extra_defs += a_defs
            bg_svg += a_bg
            fg_svg += a_fg

        elif hook_name == "blow_shankha":
            cd = hdata["conch_d"]
            cx_s, cy_s = _design_to_world(cd[0], cd[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            if v == "side":
                c_pts_d = [(540.0 + fd * 64.0, 818.0, fd)]
            elif v == "three_quarter":
                c_pts_d = [(540.0 - fd * 28.0, 818.0, -fd), (540.0 + fd * 66.0, 814.0, fd)]
            else:
                c_pts_d = [(484.0, 818.0, -1.0), (596.0, 818.0, 1.0)]
            c_pts_w = [
                (*_design_to_world(px, py, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y), sgn)
                for (px, py, sgn) in c_pts_d
            ]
            s_defs, s_fg = _svg_shankha_blow(
                cx_s, cy_s, c_pts_w, hdata["conch_ang"], hdata["blow_intensity"], eff_sc,
                facing=facing, view=v, sk=fig_sk, uid=f"{uid}_shk",
            )
            extra_defs += s_defs
            fg_svg += s_fg

        elif hook_name == "bansuri_notes":
            md = hdata["mouth_d"]
            mx, my = _design_to_world(md[0], md[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            b_defs, b_fg = _svg_bansuri_and_notes(
                mx, my, hdata["flute_ang"], hdata["phase"], eff_sc,
                facing=facing, view=v, uid=f"{uid}_ban",
            )
            extra_defs += b_defs
            fg_svg += b_fg

        elif hook_name == "khadga_salute":
            arm = primary_arms[hdata["arm_idx"]]
            W_d, _ = _wrist_pos(arm, view=v, facing=facing, sw=sw)
            wx, wy = _design_to_world(W_d[0], W_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            hd = hdata["hip_d"]
            hx, hy = _design_to_world(hd[0], hd[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            k_defs, k_bg, k_fg = _svg_khadga_salute(
                wx, wy, hdata["blade_ang"], hdata["draw_u"], hx, hy, eff_sc,
                facing=facing, view=v, uid=f"{uid}_khg",
            )
            extra_defs += k_defs
            bg_svg += k_bg
            fg_svg += k_fg

        elif hook_name == "blessing_radiance":
            hx, hy = _design_to_world(540.0, 745.0, fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            arm = primary_arms[-1]
            W_d, _ = _wrist_pos(arm, view=v, facing=facing, sw=sw)
            wx, wy = _design_to_world(W_d[0], W_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            bl_defs, bl_bg, bl_fg = _svg_blessing_radiance(
                hx, hy, wx, wy, hdata["k_bless"], eff_sc,
                facing=facing, view=v, sk=fig_sk, uid=f"{uid}_bls",
            )
            extra_defs += bl_defs
            bg_svg += bl_bg
            fg_svg += bl_fg

        elif hook_name == "abhaya_radiance":
            arm = primary_arms[hdata["arm_idx"]]
            W_d, E_d = _wrist_pos(arm, view=v, facing=facing, sw=sw)
            dx_a, dy_a = W_d[0] - E_d[0], W_d[1] - E_d[1]
            L_a = math.hypot(dx_a, dy_a) or 1.0
            palm_d = (W_d[0] + dx_a / L_a * 36.0, W_d[1] + dy_a / L_a * 36.0)
            px_w, py_w = _design_to_world(palm_d[0], palm_d[1], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
            ab_defs, ab_fg = _svg_abhaya_palm_radiance(
                px_w, py_w, hdata["phase"], eff_sc,
                facing=facing, view=v, uid=f"{uid}_abh_m",
            )
            extra_defs += ab_defs
            fg_svg += ab_fg

        elif hook_name == "saree_kick_arc":
            inten = float(hdata.get("intensity", 0.0) or 0.0)
            if inten > 0.12 and _saree_target is not None and hasattr(_saree_target, "layers"):
                _jts = _compute_fig_leg_joints(_saree_target, view=v, facing=facing)
                _kj = _jts["L"] if (_jts["L"]["lift"] * 100.0 + abs(_jts["L"]["thigh"])) >= (_jts["R"]["lift"] * 100.0 + abs(_jts["R"]["thigh"])) else _jts["R"]
                kx_w, ky_w = _design_to_world(_kj["kx"], _kj["ky"], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
                ax_w, ay_w = _design_to_world(_kj["ax"], _kj["ay"], fig_x, fig_y, eff_sc, pivot_x, pivot_y, lean, sq_x, sq_y)
                fg_svg += _svg_kick_whoosh(kx_w, ky_w, ax_w, ay_w, inten, eff_sc, facing=facing, view=v)

    if extra_defs:
        bg_svg = f"<defs>{extra_defs}</defs>" + bg_svg

    return scene([wrapped], bg=bg_svg, w=w, h=h, boil=boil, fg=fg_svg)




def dhyana_meditation_frame(
    canon="shiva",
    seat_style="padmasana",
    mudra="dhyana_lap",
    phase=0.5,
    view="front",
    width=1280,
    height=720,
    include_asana="tiger_skin",
    uid=None,
    bg="#f5ead4",
    facing=1,
    include_aura=True,
    boil=0,
    figure_kwargs=None,
    sc=None,
    x=None,
    y=None,
    flip=False,
):
    """Render a broadcast-grade seated meditation SVG frame with anatomically sculpted
    Dhyana Mudra (hands-in-hands on the lap), Padmasana/Sukhasana leg grounding, optional
    asana seat (tiger_skin, deerskin, lotus/padma_pitha, kusha, or None), and subtle
    living prana breath micro-motion.

    Supports canon actors ("shiva", "vishnu", "rama", "sita", "durga", "valmiki"/"rishi"/"sage",
    or any CANON_ACTOR_ALIASES entry) AND generic Figure (canon=None or canon="figure" with
    figure_kwargs) across "front", "3/4", and "side" views with zero border clipping.
    """
    w = max(64, int(round(_safe_float_finite(width, 1280.0))))
    h = max(64, int(round(_safe_float_finite(height, 720.0))))
    ph = _safe_float_finite(phase, 0.5) % 1.0
    v = _norm_view(view)
    raw_view = "3/4" if v == "three_quarter" else v
    fac = 1 if _safe_float_finite(facing, 1.0) >= 0 else -1
    ss = str(seat_style or "padmasana").strip().lower()
    if ss not in ("padmasana", "sukhasana"):
        ss = "padmasana"
    mudra_k = str(mudra or "dhyana_lap").strip().lower()
    u = _sanitize_svg_uid(uid or f"dhy_{str(canon or 'fig')}_{v}", default="dhy")

    canon_key = None
    fk = dict(figure_kwargs or {})
    if isinstance(canon, str):
        ck = canon.strip().lower().replace("-", "_").replace(" ", "_")
        if ck in ("", "none", "figure", "generic"):
            canon_key = None
        elif ck in _DHYANA_CANON_PRESETS:
            preset = dict(_DHYANA_CANON_PRESETS[ck])
            preset.update(fk)
            fk = preset
            canon_key = None
        else:
            canon_key = ck
    elif callable(canon):
        canon_key = canon

    fk["view"] = raw_view
    fk["facing"] = fac

    # Compute zero-clipping full-body seated framing for any aspect ratio
    if sc is not None:
        eff_sc = max(0.05, _safe_float_finite(sc, h / 1420.0))
    else:
        # Seated deities with tall jata/crowns/trishulas span ~1420 design units vertically
        div_h = 1540.0 if canon_key is not None else 1380.0
        eff_sc = min(h / div_h, w / (1120.0 if v == "front" else 1020.0))

    ground_y = h * 0.905
    base_x = _safe_float_finite(x, w * 0.50) if x is not None else (w * 0.50)
    base_y = _safe_float_finite(y, ground_y - 760.0 * eff_sc) if y is not None else (ground_y - 760.0 * eff_sc)

    sw = _canon_actor_sw(canon_key, default=_sw_for(fk)) if canon_key is not None else _sw_for(fk)
    t_sec = ph * 4.0
    breath = 0.5 - 0.5 * math.cos(2.0 * math.pi * ph)
    sub_pulse = 0.5 + 0.5 * math.sin(4.0 * math.pi * ph - 0.4)
    sx, sy = anim.squash_stretch(0.024 * (breath - 0.35), max_delta=0.032)

    arms, arm_dy = _dhyana_lap_arm_poses(
        view=v, facing=fac, sw=sw, breath=breath, mudra=mudra_k, sway=0.0,
    )
    state = dict(
        action="meditate_breathe",
        arms=arms,
        legs={"seat_style": ss} if ss != "padmasana" else None,
        pose="seat",
        bob=0.0,
        dx=0.0,
        lean=0.0,
        head_tilt=round(1.1 * math.sin(math.pi * ph), 2),
        head_nod_dy=round(-2.6 * breath, 2),
        squash_x=sx,
        squash_y=sy,
        expression="calm",
        eyes="closed",
        mouth="soft",
        lid=1.0,
        gaze=(0.0, 2.0),
        brow_dy=round(-1.1 * breath, 2),
        hair_sway=round(1.5 * math.sin(2.0 * math.pi * ph - 0.6), 2),
        cloth_sway=round(1.0 * math.sin(2.0 * math.pi * ph - 0.5), 2),
        pallu_sway=round(2.0 * math.sin(2.0 * math.pi * ph - 0.7), 2),
        neck_sway=round(0.8 * math.sin(2.0 * math.pi * ph - 0.5), 2),
        jewel_sway=(1.2 * breath, 1.0 * breath),
    )

    builder_defs_svg = ""
    if canon_key is not None:
        fig = _build_canon_actor(canon_key, u, raw_view, fac, state, fk)
        if isinstance(fig, tuple):
            if len(fig) >= 2 and isinstance(fig[1], str) and fig[1]:
                builder_defs_svg = fig[1]
            fig = fig[0] if len(fig) >= 1 else ""
        target_fig = fig if hasattr(fig, "arms") else getattr(fig, "main", None)
        if target_fig is not None and hasattr(target_fig, "arms"):
            actual_sw = float(getattr(target_fig, "sw", sw))
            if abs(actual_sw - sw) > 1.0:
                sw = actual_sw
                arms, arm_dy = _dhyana_lap_arm_poses(
                    view=v, facing=fac, sw=sw, breath=breath, mudra=mudra_k, sway=0.0,
                )
            posed_arms = retarget_canon_arms(
                target_fig.arms,
                arms,
                action_name="meditate_breathe",
                view=v,
                facing=fac,
            )
            _repose_figure_arms(target_fig, posed_arms)
    else:
        fig_params = dict(
            gender="male",
            skin="tan",
            hair="short",
            lower="dhoti",
            lower_color="#f5ecd8",
            upper="kurta",
            upper_color="#e07a32",
            jewelry=("earrings", "bangles"),
        )
        fig_params.update(fk)
        fig_params["view"] = raw_view
        fig_params["facing"] = fac
        fig_params["pose"] = "seat"
        fig_params["arms"] = arms
        if state.get("legs") is not None:
            fig_params["legs"] = state["legs"]
        for k in (
            "expression", "eyes", "mouth", "lid", "blink", "gaze", "brow_dy",
            "head_tilt", "head_nod_dy", "hair_sway", "cloth_sway", "pallu_sway",
            "neck_sway", "jewel_sway",
        ):
            if k in state and state[k] is not None:
                fig_params[k] = state[k]
        fig = Figure(u, **fig_params)

    target_fig = fig if hasattr(fig, "layers") else getattr(fig, "main", None)
    if target_fig is not None and hasattr(target_fig, "layers"):
        _apply_dhyana_seated_polish(
            target_fig,
            state,
            view=v,
            facing=fac,
            seat_style=ss,
            include_asana=include_asana,
            mudra=mudra_k,
            phase=ph,
            uid=u,
        )

    try:
        fig.place(base_x, base_y, eff_sc, flip=bool(flip))
    except TypeError:
        fig.place(base_x, base_y, eff_sc)

    wrapped = anim.wrap_squash_stretch(fig, base_x, ground_y, sx=sx, sy=sy, deg=0.0)

    bg_svg = bg if str(bg).lstrip().startswith("<") else f'<rect width="{w}" height="{h}" fill="{bg}"/>'
    if not str(bg).lstrip().startswith("<"):
        bg_svg += f'<rect x="0" y="{ground_y + 10*eff_sc:.1f}" width="{w}" height="{max(0.0, h - ground_y):.1f}" fill="#3a241b" opacity="0.05"/>'

    extra_defs = ""
    if builder_defs_svg:
        _bds = builder_defs_svg.strip()
        if _bds.startswith("<defs") and _bds.endswith("</defs>"):
            bg_svg = _bds + bg_svg
        else:
            extra_defs += builder_defs_svg

    fg_svg = ""
    if include_aura:
        ax, ay = _design_to_world(540.0, 960.0, base_x, base_y, eff_sc, base_x, ground_y, 0.0, sx, sy)
        a_defs, a_bg = _svg_meditation_aura(ax, ay, t_sec, eff_sc, uid=f"{u}_med")
        extra_defs += a_defs
        bg_svg += a_bg
        cx_p, cy_p = _dhyana_lap_anchor(v, facing=fac, arm_dy=arm_dy)
        mx, my = _design_to_world(cx_p, cy_p - 16.0, base_x, base_y, eff_sc, base_x, ground_y, 0.0, sx, sy)
        extra_defs += (
            f'<radialGradient id="{u}_pranaG" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fff4cc" stop-opacity="{0.24 + 0.14*breath:.2f}"/>'
            f'<stop offset="55%" stop-color="#f2c45a" stop-opacity="{0.09 + 0.07*breath:.2f}"/>'
            f'<stop offset="100%" stop-color="#e8b84b" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        fg_svg += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{(86 + 14*breath)*eff_sc:.1f}" fill="url(#{u}_pranaG)" stroke="none"/>'

    if extra_defs:
        bg_svg = f"<defs>{extra_defs}</defs>" + bg_svg

    return scene([wrapped], bg=bg_svg, w=w, h=h, boil=int(_safe_float_finite(boil, 0)), fg=fg_svg)


SEATED_LEG_USAGE_NOTES = {
    "padmasana": {
        "name": "Padmasana (Full Lotus Seated Pose)",
        "views": ("front", "3/4", "side"),
        "when_to_use": (
            "Deep meditation (tapasya), mantra chanting, yogic breathing, divine throne/Kailasha scenes "
            "(Shiva, Vishnu, Brahma, Rishis, Devi in serene dhyana), and calm narrative storytelling beats "
            "requiring symmetrical poise and upturned sculpted lotus feet resting on opposite thighs."
        ),
        "when_to_avoid": (
            "Avoid during active combat, sudden startled reactions, casual village/household conversations, "
            "or rapid get-up transitions where tightly locked lotus legs would look stiff or physically implausible."
        ),
        "actions": ("meditate_breathe", "sit_padmasana_chant", "meditate", "dhyana", "padmasana", "sukhasana", "sit_cross_legged"),
    },
    "sukhasana": {
        "name": "Sukhasana (Easy Cross-Legged Pose)",
        "views": ("front", "3/4", "side"),
        "when_to_use": (
            "Relaxed storytelling, gurukul teaching, family/ashram meals, village councils, listening to a sage, "
            "or informal seated rest where feet tuck naturally beneath the opposite shins/knees rather than locking on top."
        ),
        "when_to_avoid": (
            "Avoid for formal iconic tapasya/dhyana deity portraits (where Padmasana is canonically expected) "
            "or active standing/locomotion beats."
        ),
        "actions": ("meditate_breathe", "sit_padmasana_chant", "meditate", "dhyana", "padmasana", "sukhasana", "sit_cross_legged"),
    },
    "kneel": {
        "name": "Kneel (Vajrasana / Humble Devotional Kneel)",
        "views": ("front", "3/4", "side"),
        "when_to_use": (
            "Receiving a divine boon or blessing, humble pranam/prostration transitions, offering abhishekam "
            "or flowers at an altar, and moments of surrender, reverence, or solemn oath-taking."
        ),
        "when_to_avoid": (
            "Avoid for extended multi-minute meditation cycles (prefer Padmasana/Sukhasana) or heroic combat stances "
            "where full leg mobility is required."
        ),
        "actions": ("kneel_receive_blessing", "prostrate_pranam"),
    },
    "walk": {
        "name": "Walk (Grounded Locomotion Cycle)",
        "views": ("side", "3/4", "front"),
        "when_to_use": (
            "Calm travel, forest exile journeys (Vanavas), temple processions, approaching a sage or court, "
            "and dialogue-in-motion beats with natural heel-strike, flat stance, toe-off, and arm-leg counter-swing."
        ),
        "when_to_avoid": (
            "Avoid during urgent battlefield charges, chase sequences (use run), or stationary devotional/seated beats "
            "where foot-sliding would break grounding."
        ),
        "actions": ("walk", "march"),
    },
    "run": {
        "name": "Run (Dynamic High-Drive Sprint Cycle)",
        "views": ("side", "3/4", "front"),
        "when_to_use": (
            "Urgent rescue dashes, battlefield charges, fleeing danger, pursuit sequences, and high-energy "
            "action cuts requiring pronounced forward lean, high knee lift, and brisk arm-leg counter-drive."
        ),
        "when_to_avoid": (
            "Avoid for serene divine entrances, elderly/fragile characters, formal royal court processions "
            "(use walk or march), or tight close-up dialogue where rapid vertical stride bob distracts from facial acting."
        ),
        "actions": ("run",),
    },
}

USAGE_NOTES = {
    "saree_kick": {
        "name": "Saree Kick (Graceful Saree-Aware Martial Snap Kick)",
        "views": ("side", "3/4", "front"),
        "garments": ("sari", "royal_sari", "lehenga", "ghagra"),
        "when_to_use": (
            "Female heroes, goddesses (Durga, Parvati, Chandika, Draupadi, Sita), or generic saree-clad "
            "female characters performing a poised front or side snap kick. Automatically parts and billows "
            "the saree pleats around the raised knee/upper shin with a golden zari hem sweep, keeps the "
            "lower shin/anklet/foot unobstructed, grounds the standing-leg drape, and trails a dynamic pallu."
        ),
        "when_to_avoid": (
            "Avoid for calm devotional scenes, seated meditation, or slow dignified processions where high "
            "athletic leg-lifts break the mood."
        ),
        "actions": ("saree_kick",),
    },
    "martial_kick": {
        "name": "Martial Kick (Heroic Warrior High Kick — Saree-Aware & Unisex)",
        "views": ("side", "3/4", "front"),
        "garments": ("sari", "royal_sari", "lehenga", "ghagra", "dhoti", "trousers"),
        "when_to_use": (
            "Climactic Shakti/Durga battlefield duels, demon-slaying action beats, and heroic high-arc kicks. "
            "For female characters in sari/royal_sari/lehenga/ghagra, automatically parts pleats with a golden "
            "zari hem sweep and trailing pallu; for male warriors, preserves standard dhoti/trouser rendering."
        ),
        "when_to_avoid": (
            "Avoid in tight close-up dialogue shots or seated/kneeling beats."
        ),
        "actions": ("martial_kick",),
    },
    "martial_stance": {
        "name": "Martial Stance (Balanced Athletic Guard with Saree Pleat Parting)",
        "views": ("3/4", "side", "front"),
        "garments": ("sari", "royal_sari", "lehenga", "ghagra", "dhoti", "trousers"),
        "when_to_use": (
            "Pre-strike readiness, tense confrontation holds, breathing warrior idle loops, and defensive guard "
            "poses where the lead knee is lifted/forward and the upper torso stays upright and balanced."
        ),
        "when_to_avoid": (
            "Avoid for casual village conversations or relaxed rest beats (prefer walk or meditate_breathe)."
        ),
        "actions": ("martial_stance",),
    },
    "saree_leap": {
        "name": "Saree Leap (Airborne High-Knee Athletic Leap)",
        "views": ("side", "3/4", "front"),
        "garments": ("sari", "royal_sari", "lehenga", "ghagra"),
        "when_to_use": (
            "Heroic leaps across battlefields, temple steps, or obstacles with dramatic high-knee lift, "
            "cushioned landing squash-stretch, billowing parted saree pleats, golden zari hem, and wind-whipped pallu."
        ),
        "when_to_avoid": (
            "Avoid for grounded walking/marching beats or calm devotional storytelling."
        ),
        "actions": ("saree_leap",),
    },
    "saree_dynamic_locomotion": {
        "name": "Automatic Saree-Aware Pleat Parting on Run & Step-Up",
        "views": ("side", "3/4", "front"),
        "garments": ("sari", "royal_sari", "lehenga", "ghagra"),
        "when_to_use": (
            "Whenever any female character in sari, royal_sari, lehenga, or ghagra executes run, step_up_stairs, "
            "or any standing action with significant knee/leg lift, human_actions.action_frame automatically "
            "replaces rigid skirt tubes with parted billowing pleats, golden zari hem, and trailing pallu."
        ),
        "when_to_avoid": (
            "Automatically bypassed for male characters, non-saree garments, and seated/kneeling poses."
        ),
        "actions": ("run", "step_up_stairs", "march"),
    },
    "dhyana_meditation": {
        "name": "Seated Meditation (Padmasana / Sukhasana) with Anatomical Dhyana Mudra Lap Hands",
        "views": ("front", "3/4", "side"),
        "when_to_use": (
            "Deep tapasya, serene yogic dhyana, mantra contemplation, divine Kailasha/ashram meditation "
            "(Shiva, Vishnu, Rama, Sita, Durga, Valmiki/Rishis, or generic Figure) where cupped right palm "
            "rests softly inside the upturned left palm on the lap with thumb tips gently touching in the "
            "sacred oval, relaxed tucked elbows, grounded warm-sepia contact shadow, and optional asana mat "
            "(tiger_skin, deerskin, lotus, kusha)."
        ),
        "when_to_avoid": (
            "Avoid during active combat, locomotion, or startled/high-energy reaction beats."
        ),
        "actions": ("meditate_breathe", "sit_padmasana_chant", "meditate", "dhyana", "padmasana", "sukhasana", "sit_cross_legged"),
        "helpers": ("render_dhyana_lap_hands_svg", "render_meditation_asana_svg", "dhyana_meditation_frame"),
    },
    "seated_and_locomotion": SEATED_LEG_USAGE_NOTES,
}

__all__ = [
    "ACTIONS",
    "ACTIONS_META",
    "SEATED_LEG_USAGE_NOTES",
    "USAGE_NOTES",
    "action_frame",
    "CANON_ACTOR_ALIASES",
    "resolve_canon_actor",
    "retarget_canon_arms",
    "namaste_deep",
    "aarti_circle",
    "offer_flowers",
    "meditate_breathe",
    "prostrate_pranam",
    "point_dramatic",
    "wave_greet",
    "pick_up_object",
    "laugh_hearty",
    "cry_wipe_tears",
    "sit_stand_chair",
    "step_up_stairs",
    "sit_padmasana_chant",
    "pour_abhishekam",
    "blow_shankha",
    "shankha",
    "play_bansuri",
    "draw_sword_salute",
    "kneel_receive_blessing",
    "bless_abhaya",
    "namaste",
    "walk",
    "run",
    "march",
    "saree_kick",
    "martial_kick",
    "martial_stance",
    "saree_leap",
    "render_dhyana_lap_hands_svg",
    "render_meditation_asana_svg",
    "dhyana_meditation_frame",
]
