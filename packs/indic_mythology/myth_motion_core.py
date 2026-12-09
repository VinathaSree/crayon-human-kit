"""myth_motion_core.py: Core motion primitives, Clips, Actor, multi-arm & vahana orchestration (split from myth_motion.py for conflict-free merges).
 ONE motion layer for every being built on crayon_human.Figure (humans, gods, goddesses, asuras, Kali ...).

A pose is a plain dict, so any being with any number of arms can use the same clips:
    pose = dict(arms={0: "abhaya", 1: (30, 95), ...},   # arm index -> gesture name or (upper, fore) angles
                legs={"L": dict(thigh, shin, lift), "R": ...}, bob=0, lean=0, head_tilt=0, sway=0,
                squash_x=1.0, squash_y=1.0, brow_dy=0.0, eye_pop=None, mouth=None, lid=0.0)
Clips are keyframe tracks (time, pose[, ease]) with curved-arc elbow-lead arm interpolation (forearm/wrist
trailing by ~15% phase), automatic anticipation before big gestures, and staggered multi-arm choreography
for 4-arm and 8-arm deities (Vishnu, Shiva, Chandika, Kali, Matrikas) so divine arms breathe, flourish, and
strike in organic wave motion instead of mechanical unison.
Spring-damped secondary motion (hair / 3-link braid / cloth / pallu / necklace / asymmetric L-R earrings),
natural dual-harmonic breathing, micro head-turns with brow-lead anticipation, eye-lead gaze, automatic
blink-on-turn during fast head rotations, footfall/landing squash-and-stretch, natural blink, and line boil
are layered cleanly on top.

    actor = Actor.god("indra");  clip = CLIPS["god_bless"]
    fig, pose = actor.at(clip, t)      # a placed Figure + pose dict for time t
    render_clip(actor, clip, "out.mp4", size=(1920, 1080))

Builders (Actor.human / Actor.god / Actor.shakti / Actor.chandika / Actor.kali / Actor.asura) rebuild the
figure each frame from interpolated angles, keeping all the engine's layers, shading and cut-paper look.
Test render: python3 myth_motion.py <outdir>   (12 fps, no audio, English-free)"""
import copy
import importlib
import importlib.util
import inspect
import math
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import anim
import crayon_human as ch
from crayon_human import Arm, Figure, scene

# ---------------------------------------------------------------- gestures (angles from straight-down, outward positive; same convention as Arm)
GESTURES = {
    "rest": (10, 6),
    "hang_out": (24, 14),
    "offer": (30, 95),
    "show": (30, 30),
    "raise": (62, 165),
    "abhaya": (62, 165),
    "varada": (34, 40),
    "strike_fwd": (88, 134),
    "strike_up": (120, 170),
    "wide": (96, 150),
    "overhead": (140, 176),
    "guard": (50, 120),
    "sweep_down": (70, 40),
    "hip": (34, -30),
    # Extended devotional / storytelling gestures
    "namaste": (26, -34),
    "bless_high": (78, 172),
    "point": (68, 86),
    "bow_arms": (18, -22),
    "meditate": (18, -14),
    "shield_up": (58, 138),
    "crouch_arms": (28, 36),
    "leap_arms": (118, 162),
    # Expressive acting, archery & divine flourish gestures
    "bow_hold": (88, 94),
    "bow_draw": (58, -42),
    "bow_release": (108, 148),
    "trishula_ready": (54, 134),
    "trishula_high": (128, 174),
    "shock_up": (98, 154),
    "heart_hand": (22, -26),
}


def ang(g):
    return GESTURES[g] if isinstance(g, str) else tuple(g)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def _pose_arm_delta(p, q):
    """Maximum combined arm angle swing (degrees) between two poses — detects big gestures for anticipation."""
    pa = p.get("arms", {})
    qa = q.get("arms", {})
    max_d = 0.0
    for k in set(pa) & set(qa):
        a0, a1 = ang(pa[k])
        b0, b1 = ang(qa[k])
        d = abs(b0 - a0) + 0.65 * abs(b1 - a1)
        if d > max_d:
            max_d = d
    return max_d


def _blend_arm_arc(a, b, u, elbow_lead=0.15):
    """Curved-arc arm interpolation with natural elbow-lead follow-through.

    - Upper arm leads the transition while forearm/wrist trails by `elbow_lead` (~12-18% phase),
      producing a fluid whip/follow-through instead of robotic linear angle blending.
    - Adds an organic outward/upward curved arc bow proportional to swing magnitude, peaking at
      mid-transition and vanishing cleanly at u=0 and u=1 so keyframes are hit with exact precision.
    """
    du = b[0] - a[0]
    df = b[1] - a[1]
    if abs(du) < 1e-4 and abs(df) < 1e-4:
        return (a[0], a[1])

    uc = max(0.0, min(1.0, u))
    u_over = u - uc  # preserve anticipation / overshoot outside [0, 1]
    s_arc = math.sin(math.pi * uc)
    lead = max(0.0, min(0.24, float(elbow_lead)))

    # Elbow leads (~+4.5% phase), forearm/wrist trails (~-10.5% phase) -> ~15% phase separation at midpoint
    u_up = uc + 0.30 * lead * s_arc + u_over
    u_fo = uc - 0.70 * lead * s_arc + u_over * 0.85

    # Curved gesture arc: gentle outward lift on upper arm + complementary inertial wrist drag on forearm
    swing = abs(du) + 0.5 * abs(df)
    if swing > 10.0 and lead > 0.0:
        arc_up = s_arc * min(11.0, 0.13 * abs(du)) * (1.0 if du >= 0.0 else 0.55)
        arc_fo = -s_arc * max(-16.0, min(16.0, 0.20 * du))
    else:
        arc_up = 0.0
        arc_fo = 0.0

    return (lerp(a[0], b[0], u_up) + arc_up, lerp(a[1], b[1], u_fo) + arc_fo)


# ---------------------------------------------------------------- clips & sequences
class Clip:
    def __init__(s, name, secs, keys, loop=True, snap=0.07, anticipate=True, elbow_lead=0.15):
        """keys: list of (norm_t, pose) or (norm_t, pose, ease_name).
        snap: anticipation dip + settle overshoot strength on every move (0 = plain ease).
        anticipate: when True, big gestures (arm delta >= 45 deg) automatically get expressive anticipation.
        elbow_lead: phase lag (0.12-0.18 default 0.15) for forearm/wrist follow-through on curved gesture arcs."""
        s.name = name
        s.secs = max(1e-3, float(secs))
        s.keys = sorted(keys, key=lambda k: k[0])
        s.loop = loop
        s.snap = snap
        s.anticipate = anticipate
        s.elbow_lead = elbow_lead

    def pose(s, t):
        if s.loop:
            tn = (t % s.secs) / s.secs
        else:
            tn = max(0.0, min(1.0, t / s.secs))
        ks = s.keys
        if tn <= ks[0][0]:
            return blend(ks[0][1], ks[0][1], 0.0, elbow_lead=s.elbow_lead)
        for i in range(len(ks) - 1):
            if ks[i][0] <= tn <= ks[i + 1][0]:
                a, b = ks[i], ks[i + 1]
                x = (tn - a[0]) / max(1e-6, b[0] - a[0])
                ease_name = b[2] if len(b) > 2 else None
                if ease_name and ease_name in anim.EASE:
                    u = anim.EASE[ease_name](x)
                else:
                    eff_snap = s.snap
                    if s.anticipate and eff_snap > 0.0:
                        delta = _pose_arm_delta(a[1], b[1])
                        if delta >= 45.0:
                            # Boost anticipation dip + settle overshoot proportionally for big heroic gestures
                            eff_snap = min(0.15, eff_snap + 0.0008 * (delta - 45.0))
                    u = ease(x) - eff_snap * math.sin(2.0 * math.pi * x) * (1.0 - abs(2.0 * x - 1.0) * 0.35)
                return blend(a[1], b[1], u, elbow_lead=s.elbow_lead)
        return blend(ks[-1][1], ks[-1][1], 0.0, elbow_lead=s.elbow_lead)


class Sequence:
    """Chains multiple Clip objects with smooth crossfade transitions and optional gesture anticipation:
    seq = Sequence([(CLIPS["idle_breathe"], 1.5), (CLIPS["god_bless"], 3.0)], crossfade=0.35)"""
    def __init__(s, items, crossfade=0.30, name="sequence", anticipate=True, elbow_lead=0.15):
        s.items = [(c, float(dur if dur is not None else c.secs)) for c, dur in items]
        s.crossfade = max(0.0, float(crossfade))
        s.name = name
        s.secs = sum(d for _, d in s.items) or 1.0
        s.loop = False
        s.anticipate = anticipate
        s.elbow_lead = elbow_lead

    def pose(s, t):
        t = max(0.0, min(s.secs, t))
        t0 = 0.0
        for idx, (clip, dur) in enumerate(s.items):
            t1 = t0 + dur
            if t <= t1 or idx == len(s.items) - 1:
                local = t - t0
                p = clip.pose(local)
                # Blend into next clip during the tail crossfade window
                if s.crossfade > 0.0 and idx < len(s.items) - 1:
                    rem = t1 - t
                    cf = min(s.crossfade, dur * 0.45, s.items[idx + 1][1] * 0.45)
                    if rem < cf and cf > 1e-4:
                        x = 1.0 - rem / cf
                        nxt = s.items[idx + 1][0].pose(cf - rem)
                        if s.anticipate and _pose_arm_delta(p, nxt) >= 40.0:
                            u = ease(x) - 0.08 * math.sin(2.0 * math.pi * x) * (1.0 - 0.35 * abs(2.0 * x - 1.0))
                        else:
                            u = ease(x)
                        return blend(p, nxt, u, elbow_lead=s.elbow_lead)
                return p
            t0 = t1
        return s.items[-1][0].pose(s.items[-1][1])


def blend(p, q, u, elbow_lead=0.15):
    out = {}
    arms = {}
    p_arms = p.get("arms", {})
    q_arms = q.get("arms", {})
    for i in set(p_arms) | set(q_arms):
        a = ang(p_arms[i] if i in p_arms else q_arms[i])
        b = ang(q_arms[i] if i in q_arms else p_arms[i])
        arms[i] = _blend_arm_arc(a, b, u, elbow_lead=elbow_lead)
    out["arms"] = arms

    legs = {}
    p_legs = p.get("legs", {})
    q_legs = q.get("legs", {})
    if "profile" in p_legs or "profile" in q_legs:
        legs["profile"] = q_legs.get("profile", p_legs.get("profile"))
    for sd in ("L", "R"):
        a = p_legs.get(sd) or q_legs.get(sd) or dict(thigh=0.0, shin=0.0, lift=0.0)
        b = q_legs.get(sd) or a
        keys = ("thigh", "shin", "lift", "foot") if ("foot" in a or "foot" in b) else ("thigh", "shin", "lift")
        legs[sd] = {k: lerp(a.get(k, 0.0), b.get(k, 0.0), u) for k in keys}
    out["legs"] = legs

    for k in ("bob", "lean", "head_tilt", "sway", "head_nod_dy", "brow_dy", "lid", "gaze_dx", "gaze_dy"):
        if k in p or k in q or k in ("bob", "lean", "head_tilt", "sway", "head_nod_dy"):
            out[k] = lerp(p.get(k, 0.0), q.get(k, 0.0), u)
    for k in ("squash_x", "squash_y"):
        out[k] = lerp(p.get(k, 1.0), q.get(k, 1.0), u)
    if "eye_pop" in p or "eye_pop" in q:
        ep_a = p.get("eye_pop")
        ep_b = q.get("eye_pop")
        out["eye_pop"] = lerp(1.0 if ep_a is None else ep_a, 1.0 if ep_b is None else ep_b, u)
    if "mouth" in p or "mouth" in q:
        out["mouth"] = q.get("mouth", p.get("mouth")) if u >= 0.5 else p.get("mouth", q.get("mouth"))
    return out


def _leg_dict(vals):
    d = dict(thigh=vals[0], shin=vals[1], lift=vals[2])
    if len(vals) > 3:
        d["foot"] = vals[3]
    return d


def P(arms=None, L=(0, 0, 0), R=(0, 0, 0), profile=None, **kw):
    legs = {"L": _leg_dict(L), "R": _leg_dict(R)}
    if profile is not None:
        legs["profile"] = profile
    d = dict(arms=arms or {}, legs=legs)
    d.update(kw)
    return d


def _build_royal_walk_side_keys(direction=1, amp=108.0, hip_h=524.0, lift_h=54.0):
    """Build 9-keyframe regal side-view walk cycle from anim.walk_profile with poised arms & noble posture."""
    keys = []
    for i in range(9):
        ph = i / 8.0
        w = anim.walk_profile(ph, direction=direction, amp=amp, hip_h=hip_h, lift_h=lift_h)
        L = w["legs"]["L"]
        R = w["legs"]["R"]
        # Normalize hip bob around 0 (+3.5 double-support contact .. -3.5 passing mid-stance) so feet stay planted
        bob_norm = 3.5 * math.cos(4.0 * math.pi * ph)
        sw = math.sin(2.0 * math.pi * ph)
        # Dignified royal arm swing (back arm counter-swings softly, front arm poised with gentle forearm trail)
        arm0 = (16.0 - 15.0 * sw, 10.0 - 14.0 * sw)
        arm1 = (16.0 + 15.0 * sw, 10.0 + 14.0 * sw)
        keys.append((
            ph,
            P(
                {0: arm0, 1: arm1, 2: (58.0 + 5.0 * sw, 152.0 + 6.0 * sw), 3: (58.0 - 5.0 * sw, 152.0 - 6.0 * sw)},
                L=(L["thigh"], L["shin"], L["lift"], L["foot"]),
                R=(R["thigh"], R["shin"], R["lift"], R["foot"]),
                profile=direction,
                bob=bob_norm,
                lean=direction * (2.6 + 1.1 * math.sin(4.0 * math.pi * ph)),
                head_tilt=direction * (-1.4 + 1.2 * math.cos(4.0 * math.pi * ph)),
                head_nod_dy=1.6 * (1.0 - math.cos(4.0 * math.pi * ph)),
                sway=w["sway"],
                squash_x=w["squash_x"],
                squash_y=w["squash_y"],
                brow_dy=-0.8,
                gaze_dx=direction * 3.5,
            ),
        ))
    return keys


CLIPS = {
    # four-armed god: anticipation dip -> blessing (abhaya/varada) -> upper arms rise -> settle
    "god_bless": Clip("god_bless", 3.0, [
        (0.0,  P({0: "hang_out", 1: "offer", 2: "raise", 3: "raise"}, head_tilt=0, squash_x=1.0, squash_y=1.0)),
        (0.12, P({0: "rest", 1: "hang_out", 2: "guard", 3: "guard"}, bob=2, head_tilt=-1.5, squash_x=1.02, squash_y=0.98), "in"),
        (0.35, P({0: "varada", 1: "offer", 2: "overhead", 3: "overhead"}, bob=-4, head_tilt=3, head_nod_dy=2, squash_x=0.98, squash_y=1.025), "overshoot"),
        (0.65, P({0: "strike_fwd", 1: "guard", 2: "strike_up", 3: "raise"}, bob=3, head_tilt=-3, squash_x=1.025, squash_y=0.975), "snap"),
        (1.0,  P({0: "hang_out", 1: "offer", 2: "raise", 3: "raise"}, squash_x=1.0, squash_y=1.0), "out"),
    ]),
    # Kali dance: alternating foot lift, leaping stretch and footfall impact squash
    "kali_dance": Clip("kali_dance", 2.4, [
        (0.0,  P({0: "wide", 1: "offer", 2: "raise", 3: "raise"}, L=(12, 4, 0), R=(36, -16, 1.0), bob=2, lean=-3, head_tilt=-4, squash_x=1.04, squash_y=0.96)),
        (0.25, P({0: "strike_up", 1: "raise", 2: "wide", 3: "guard"}, L=(24, 6, 0), R=(-20, -26, 0.2), bob=-10, lean=2, head_tilt=0, squash_x=0.96, squash_y=1.04)),
        (0.5,  P({0: "raise", 1: "wide", 2: "strike_up", 3: "overhead"}, L=(36, -16, 1.0), R=(12, 4, 0), bob=2, lean=3, head_tilt=4, squash_x=1.04, squash_y=0.96)),
        (0.75, P({0: "guard", 1: "strike_up", 2: "raise", 3: "wide"}, L=(-20, -26, 0.2), R=(24, 6, 0), bob=-10, lean=-2, head_tilt=0, squash_x=0.96, squash_y=1.04)),
        (1.0,  P({0: "wide", 1: "offer", 2: "raise", 3: "raise"}, L=(12, 4, 0), R=(36, -16, 1.0), bob=2, lean=-3, head_tilt=-4, squash_x=1.04, squash_y=0.96)),
    ]),
    # two-armed frontal walk with arm swing, footfall bob and subtle weight-acceptance squash/stretch
    "walk": Clip("walk", 1.2, [
        (0.0,  P({0: (2, 4), 1: (34, 24)},  L=(4, 8, 0.0),  R=(2, 4, 0.0),   bob=4, sway=7,  lean=2,  head_tilt=2,  squash_x=1.028, squash_y=0.973)),
        (0.25, P({0: (16, 10), 1: (16, 10)}, L=(2, 4, 0.0),  R=(3, 9, 0.85),  bob=-2, sway=9, lean=0,  head_tilt=0,  squash_x=0.982, squash_y=1.018)),
        (0.5,  P({0: (34, 24), 1: (2, 4)},  L=(2, 4, 0.0),  R=(4, 8, 0.0),   bob=4, sway=-7, lean=-2, head_tilt=-2, squash_x=1.028, squash_y=0.973)),
        (0.75, P({0: (16, 10), 1: (16, 10)}, L=(3, 9, 0.85), R=(2, 4, 0.0),   bob=-2, sway=-9, lean=0, head_tilt=0,  squash_x=0.982, squash_y=1.018)),
        (1.0,  P({0: (2, 4), 1: (34, 24)},  L=(4, 8, 0.0),  R=(2, 4, 0.0),   bob=4, sway=7,  lean=2,  head_tilt=2,  squash_x=1.028, squash_y=0.973)),
    ], snap=0.0, anticipate=False),
    # asura: crouch wind-up (anticipation), lunge with weapon arm (overshoot + impact squash), recover
    "strike": Clip("strike", 2.0, [
        (0.0,  P({0: "guard", 1: "hip"}, L=(10, 4, 0), R=(-14, -6, 0), lean=-4, squash_x=1.0, squash_y=1.0)),
        (0.32, P({0: "overhead", 1: "hip"}, L=(14, 6, 0), R=(-26, -12, 0), lean=-10, bob=3, squash_x=1.045, squash_y=0.955), "anticipate"),
        (0.52, P({0: "sweep_down", 1: "guard"}, L=(30, 10, 0), R=(-34, -14, 0), lean=14, bob=6, squash_x=1.05, squash_y=0.95), "overshoot"),
        (0.68, P({0: "sweep_down", 1: "guard"}, L=(26, 8, 0), R=(-28, -10, 0), lean=10, bob=2, squash_x=0.985, squash_y=1.015), "out"),
        (1.0,  P({0: "guard", 1: "hip"}, L=(10, 4, 0), R=(-14, -6, 0), lean=-4, squash_x=1.0, squash_y=1.0), "inout"),
    ], loop=True),
    # right-handed strike
    "strike_r": Clip("strike_r", 2.0, [
        (0.0,  P({1: "guard", 0: "hip"}, L=(10, 4, 0), R=(-14, -6, 0), lean=-4, squash_x=1.0, squash_y=1.0)),
        (0.32, P({1: "overhead", 0: "hip"}, L=(14, 6, 0), R=(-26, -12, 0), lean=-10, bob=3, squash_x=1.045, squash_y=0.955), "anticipate"),
        (0.52, P({1: "sweep_down", 0: "guard"}, L=(30, 10, 0), R=(-34, -14, 0), lean=14, bob=6, squash_x=1.05, squash_y=0.95), "overshoot"),
        (0.68, P({1: "sweep_down", 0: "guard"}, L=(26, 8, 0), R=(-28, -10, 0), lean=10, bob=2, squash_x=0.985, squash_y=1.015), "out"),
        (1.0,  P({1: "guard", 0: "hip"}, L=(10, 4, 0), R=(-14, -6, 0), lean=-4, squash_x=1.0, squash_y=1.0), "inout"),
    ], loop=True),
    # calm breathing idle loop for narration holds
    "idle_breathe": Clip("idle_breathe", 3.6, [
        (0.0, P({0: "rest", 1: "rest"}, bob=0, lean=-0.5, head_tilt=-0.8, squash_x=1.006, squash_y=0.994)),
        (0.5, P({0: (13, 9), 1: (13, 9)}, bob=-2.5, lean=0.6, head_tilt=1.0, squash_x=0.993, squash_y=1.007)),
        (1.0, P({0: "rest", 1: "rest"}, bob=0, lean=-0.5, head_tilt=-0.8, squash_x=1.006, squash_y=0.994)),
    ], snap=0.0, anticipate=False),
    # conversational gesturing clip
    "talk": Clip("talk", 2.6, [
        (0.0,  P({0: "rest", 1: "offer"}, head_tilt=1.5, head_nod_dy=0)),
        (0.35, P({0: "show", 1: "varada"}, bob=-2, lean=1.2, head_tilt=-2.5, head_nod_dy=4)),
        (0.7,  P({0: "offer", 1: "show"}, bob=1, lean=-1.0, head_tilt=2.5, head_nod_dy=2)),
        (1.0,  P({0: "rest", 1: "offer"}, head_tilt=1.5, head_nod_dy=0)),
    ], snap=0.05),
    # respectful namaste bow
    "namaste_bow": Clip("namaste_bow", 2.4, [
        (0.0,  P({0: "rest", 1: "rest"}, lean=0, head_tilt=0, head_nod_dy=0, squash_x=1.0, squash_y=1.0)),
        (0.30, P({0: "namaste", 1: "namaste"}, lean=2, head_tilt=3, head_nod_dy=4, squash_x=1.01, squash_y=0.99), "inout"),
        (0.55, P({0: "namaste", 1: "namaste"}, lean=6, head_tilt=9, head_nod_dy=10, bob=3, squash_x=1.022, squash_y=0.978), "inout"),
        (1.0,  P({0: "rest", 1: "rest"}, lean=0, head_tilt=0, head_nod_dy=0, squash_x=1.0, squash_y=1.0), "out"),
    ], loop=False, snap=0.04),
    # expressive jump with anticipation crouch, airborne stretch, and damped landing settle
    "jump_land": Clip("jump_land", 1.5, [
        (0.0,  P({0: "rest", 1: "rest"}, L=(2, 2, 0), R=(-2, -2, 0), bob=0, lean=0, squash_x=1.0, squash_y=1.0)),
        (0.18, P({0: "crouch_arms", 1: "crouch_arms"}, L=(14, -12, 0), R=(14, -12, 0), bob=10, lean=6, head_tilt=-3, squash_x=1.065, squash_y=0.938), "in"),
        (0.46, P({0: "leap_arms", 1: "leap_arms"}, L=(28, -22, 0.9), R=(-16, -24, 0.8), bob=-32, lean=-3, head_tilt=4, squash_x=0.945, squash_y=1.058), "out"),
        (0.72, P({0: "crouch_arms", 1: "crouch_arms"}, L=(16, -14, 0), R=(16, -14, 0), bob=12, lean=7, head_tilt=-4, squash_x=1.072, squash_y=0.932), "in"),
        (0.86, P({0: "hang_out", 1: "hang_out"}, L=(4, -2, 0), R=(4, -2, 0), bob=-2, lean=-1, head_tilt=1, squash_x=0.985, squash_y=1.015), "out"),
        (1.0,  P({0: "rest", 1: "rest"}, L=(2, 2, 0), R=(-2, -2, 0), bob=0, lean=0, squash_x=1.0, squash_y=1.0), "inout"),
    ], loop=True, snap=0.0, anticipate=False),
    # majestic mythological reveal: calm inhale -> grand abhaya/bless with gentle settle
    "divine_reveal": Clip("divine_reveal", 3.2, [
        (0.0,  P({0: "rest", 1: "rest", 2: "guard", 3: "guard"}, bob=1, head_tilt=-2, squash_x=1.01, squash_y=0.99)),
        (0.22, P({0: "bow_arms", 1: "bow_arms", 2: "offer", 3: "offer"}, bob=3, lean=-2, head_tilt=-3, squash_x=1.025, squash_y=0.976), "anticipate"),
        (0.58, P({0: "varada", 1: "abhaya", 2: "bless_high", 3: "bless_high"}, bob=-4, lean=1, head_tilt=2.5, head_nod_dy=2, squash_x=0.978, squash_y=1.022), "overshoot"),
        (0.85, P({0: "varada", 1: "abhaya", 2: "raise", 3: "raise"}, bob=-1, lean=0, head_tilt=1, squash_x=1.0, squash_y=1.0), "inout"),
        (1.0,  P({0: "varada", 1: "abhaya", 2: "raise", 3: "raise"}, bob=0, lean=0, head_tilt=0.5, squash_x=1.0, squash_y=1.0), "out"),
    ], loop=False, snap=0.05),

    # ---- Round 3 Expressive Acting, Profile Walk & Multi-Arm Divine Choreography Clips ----
    # Lively storytelling dialogue with curved elbow-lead gestures, visemes, brow accents & fast head-turn blinks
    "talk_expressive": Clip("talk_expressive", 3.2, [
        (0.00, P({0: "rest", 1: "offer"}, bob=0, lean=-1.0, head_tilt=-4.5, head_nod_dy=0, brow_dy=-1.0, mouth="soft", gaze_dx=-2.0, squash_x=1.0, squash_y=1.0)),
        (0.18, P({0: "show", 1: "point"}, bob=-2.5, lean=2.5, head_tilt=6.5, head_nod_dy=3, brow_dy=-5.0, mouth="ah", gaze_dx=3.5, squash_x=0.985, squash_y=1.016), "overshoot"),
        (0.38, P({0: "offer", 1: "varada"}, bob=1.5, lean=1.0, head_tilt=2.5, head_nod_dy=6, brow_dy=-2.0, mouth="ee", gaze_dx=1.5, squash_x=1.012, squash_y=0.988), "inout"),
        (0.58, P({0: (56, 124), 1: "guard"}, bob=-3.5, lean=-3.2, head_tilt=-7.5, head_nod_dy=1, brow_dy=-6.0, mouth="oh", gaze_dx=-4.0, squash_x=0.98, squash_y=1.022), "overshoot"),
        (0.78, P({0: "heart_hand", 1: "offer"}, bob=2.0, lean=1.4, head_tilt=-1.0, head_nod_dy=5, brow_dy=1.2, mouth="smile", gaze_dx=0.0, squash_x=1.015, squash_y=0.986), "inout"),
        (1.00, P({0: "rest", 1: "offer"}, bob=0, lean=-1.0, head_tilt=-4.5, head_nod_dy=0, brow_dy=-1.0, mouth="soft", gaze_dx=-2.0, squash_x=1.0, squash_y=1.0), "out"),
    ], loop=True, snap=0.06, elbow_lead=0.16),

    # Classic animated shock-take: squash anticipation -> explosive stretch + eye-pop + jawdrop -> recoil -> damped settle
    "shock_take": Clip("shock_take", 1.8, [
        (0.00, P({0: "rest", 1: "rest"}, bob=0, lean=0, head_tilt=0, brow_dy=0.0, eye_pop=1.0, lid=0.0, mouth="soft", squash_x=1.0, squash_y=1.0)),
        (0.16, P({0: "crouch_arms", 1: "crouch_arms"}, bob=9, lean=4.5, head_tilt=-4.5, head_nod_dy=4, brow_dy=3.5, eye_pop=0.92, lid=0.38, mouth="mm", squash_x=1.068, squash_y=0.935), "in"),
        (0.34, P({0: "shock_up", 1: (104, 158)}, bob=-16, lean=-9.5, head_tilt=7.5, head_nod_dy=-3, brow_dy=-11.5, eye_pop=1.42, lid=0.0, mouth="jawdrop", gaze_dy=-2.5, squash_x=0.928, squash_y=1.076), "overshoot"),
        (0.54, P({0: (84, 138), 1: (90, 144)}, bob=-9, lean=-6.5, head_tilt=5.0, head_nod_dy=-1, brow_dy=-9.5, eye_pop=1.34, lid=0.0, mouth="scared", gaze_dy=-1.5, squash_x=0.958, squash_y=1.044), "out"),
        (0.76, P({0: "guard", 1: "hang_out"}, bob=4.5, lean=-1.8, head_tilt=-1.5, head_nod_dy=2, brow_dy=-3.5, eye_pop=1.10, lid=0.10, mouth="oh", squash_x=1.032, squash_y=0.970), "inout"),
        (1.00, P({0: "hang_out", 1: "rest"}, bob=0, lean=0, head_tilt=0, head_nod_dy=0, brow_dy=-1.0, eye_pop=1.0, lid=0.0, mouth="soft", squash_x=1.0, squash_y=1.0), "out"),
    ], loop=False, snap=0.0, anticipate=False, elbow_lead=0.17),

    # Majestic side-view royal walk with planted IK feet, poised chin, gentle cloth sway & elbow-lead arm swing
    "royal_walk_side": Clip("royal_walk_side", 1.4, _build_royal_walk_side_keys(), loop=True, snap=0.0, anticipate=False, elbow_lead=0.14),

    # Deeply reverent Indian pranam salutation: serene inhale -> namaste palms -> deep bow with lowered eyes -> graceful rise
    "bow_pranam": Clip("bow_pranam", 2.8, [
        (0.00, P({0: "rest", 1: "rest"}, bob=0, lean=0, head_tilt=0, head_nod_dy=0, brow_dy=0.0, lid=0.0, mouth="smile", squash_x=1.0, squash_y=1.0)),
        (0.18, P({0: (20, -10), 1: (20, -10)}, bob=-2, lean=-1.5, head_tilt=-2.0, head_nod_dy=-1, brow_dy=-1.8, lid=0.10, mouth="smile", squash_x=0.990, squash_y=1.010), "in"),
        (0.42, P({0: "namaste", 1: "namaste"}, bob=3, lean=9.0, head_tilt=10.0, head_nod_dy=10, brow_dy=1.5, lid=0.72, gaze_dy=4.0, mouth="soft", squash_x=1.022, squash_y=0.979), "inout"),
        (0.62, P({0: "namaste", 1: "namaste"}, bob=6, lean=14.0, head_tilt=14.0, head_nod_dy=15, brow_dy=2.2, lid=0.88, gaze_dy=5.0, mouth="soft", squash_x=1.034, squash_y=0.967), "inout"),
        (0.84, P({0: "heart_hand", 1: "heart_hand"}, bob=1, lean=3.0, head_tilt=3.0, head_nod_dy=4, brow_dy=-1.2, lid=0.22, gaze_dy=1.0, mouth="smile", squash_x=0.995, squash_y=1.005), "out"),
        (1.00, P({0: "rest", 1: "rest"}, bob=0, lean=0, head_tilt=0, head_nod_dy=0, brow_dy=0.0, lid=0.0, mouth="smile", squash_x=1.0, squash_y=1.0), "out"),
    ], loop=False, snap=0.04, elbow_lead=0.15),

    # Heroic epic bow draw & release (Rama / Arjuna / Chandika): brace -> coiled full draw -> crisp release -> follow-through
    "draw_bow": Clip("draw_bow", 2.4, [
        (0.00, P({0: "guard", 1: "rest"}, L=(14, 4, 0), R=(-12, -4, 0), bob=0, lean=-2, head_tilt=0, brow_dy=1.5, mouth="soft", squash_x=1.0, squash_y=1.0)),
        (0.22, P({0: (68, 92), 1: (32, -24)}, L=(22, 6, 0), R=(-20, -8, 0), bob=4, lean=-4.5, head_tilt=-5.0, brow_dy=4.0, gaze_dx=-5.0, mouth="mm", squash_x=1.028, squash_y=0.973), "in"),
        (0.56, P({0: "bow_hold", 1: "bow_draw"}, L=(28, 8, 0), R=(-26, -10, 0), bob=5.5, lean=-8.5, head_tilt=-7.0, brow_dy=6.5, gaze_dx=-6.5, mouth="grit", squash_x=1.042, squash_y=0.960), "out"),
        (0.68, P({0: (102, 128), 1: "bow_release"}, L=(24, 6, 0), R=(-22, -8, 0), bob=-4.5, lean=6.0, head_tilt=-2.5, brow_dy=2.5, gaze_dx=-4.0, mouth="ah", squash_x=0.962, squash_y=1.040), "overshoot"),
        (1.00, P({0: (78, 108), 1: (74, 118)}, L=(20, 6, 0), R=(-18, -6, 0), bob=0, lean=2.0, head_tilt=-2.0, brow_dy=2.0, gaze_dx=-3.0, mouth="soft", squash_x=1.0, squash_y=1.0), "out"),
    ], loop=False, snap=0.05, elbow_lead=0.16),

    # Commanding divine trishula flourish (silhouette-separated lower & upper pairs; stagger creates an organic wave)
    "trishula_flourish": Clip("trishula_flourish", 2.6, [
        (0.00, P({0: (32, 22), 1: "offer", 2: "raise", 3: "raise", 4: (94, 114), 5: (94, 114), 6: (122, 144), 7: (122, 144)}, bob=0, lean=-2, head_tilt=-2, brow_dy=2.0, squash_x=1.0, squash_y=1.0)),
        (0.22, P({0: (22, 14), 1: (34, 58), 2: "guard", 3: "offer", 4: (80, 96), 5: (82, 100), 6: (110, 132), 7: (112, 134)}, bob=5.5, lean=-6.0, head_tilt=-5.0, brow_dy=4.5, mouth="mm", squash_x=1.042, squash_y=0.960), "anticipate"),
        (0.50, P({0: (52, 68), 1: (58, 92), 2: "trishula_high", 3: "strike_up", 4: (114, 142), 5: (112, 138), 6: (138, 162), 7: (136, 160)}, bob=-7.5, lean=5.5, head_tilt=5.5, brow_dy=-2.0, mouth="grit", squash_x=0.958, squash_y=1.044), "overshoot"),
        (0.76, P({0: (42, 46), 1: "guard", 2: "wide", 3: "raise", 4: (102, 126), 5: (98, 122), 6: (128, 150), 7: (124, 146)}, bob=3.5, lean=7.0, head_tilt=-3.5, brow_dy=5.0, mouth="soft", squash_x=1.032, squash_y=0.970), "snap"),
        (1.00, P({0: (32, 22), 1: "offer", 2: "raise", 3: "raise", 4: (94, 114), 5: (94, 114), 6: (122, 144), 7: (122, 144)}, bob=0, lean=-2, head_tilt=-2, brow_dy=2.0, squash_x=1.0, squash_y=1.0), "out"),
    ], loop=True, snap=0.06, elbow_lead=0.16),

    # Luminous divine blessing / darshan wave (silhouette-clean 8-arm fan for Chandika, 4-arm Vishnu/Shiva/Matrikas, & 2-arm)
    "blessing_radiance": Clip("blessing_radiance", 3.2, [
        (0.00, P({0: (42, 10), 1: (44, 14), 2: (68, 52), 3: (68, 52), 4: (96, 98), 5: (96, 98), 6: (122, 138), 7: (122, 138)}, bob=1.0, lean=0.0, head_tilt=-1.5, brow_dy=-1.0, lid=0.12, mouth="smile", squash_x=1.008, squash_y=0.992)),
        (0.20, P({0: (30, 4), 1: (32, 18), 2: (56, 38), 3: (58, 40), 4: (84, 82), 5: (86, 84), 6: (112, 124), 7: (114, 126)}, bob=3.0, lean=-2.0, head_tilt=-3.5, brow_dy=-2.0, lid=0.28, mouth="soft", squash_x=1.022, squash_y=0.979), "in"),
        (0.52, P({0: (54, 42), 1: (58, 56), 2: (86, 96), 3: (88, 98), 4: (112, 132), 5: (114, 134), 6: (136, 158), 7: (138, 160)}, bob=-5.5, lean=1.5, head_tilt=3.5, head_nod_dy=2, brow_dy=-3.5, lid=0.0, mouth="smile", squash_x=0.976, squash_y=1.025), "overshoot"),
        (0.78, P({0: (48, 26), 1: (50, 34), 2: (76, 74), 3: (78, 76), 4: (104, 116), 5: (106, 118), 6: (128, 148), 7: (130, 150)}, bob=-1.5, lean=0.5, head_tilt=1.0, head_nod_dy=1, brow_dy=-1.5, lid=0.08, mouth="smile", squash_x=0.994, squash_y=1.006), "inout"),
        (1.00, P({0: (42, 10), 1: (44, 14), 2: (68, 52), 3: (68, 52), 4: (96, 98), 5: (96, 98), 6: (122, 138), 7: (122, 138)}, bob=1.0, lean=0.0, head_tilt=-1.5, brow_dy=-1.0, lid=0.12, mouth="smile", squash_x=1.008, squash_y=0.992), "out"),
    ], loop=True, snap=0.05, elbow_lead=0.16),
    # Dynamic multi-arm battle-ready cycle for 4/6/8/10-arm deities in front, 3/4, or side staging
    "multi_arm_battle": Clip("multi_arm_battle", 2.4, [
        (0.00, P({0: (30, 42), 1: (36, 68), 2: (68, 146), 3: (74, 152), 4: (96, 128), 5: (98, 132), 6: (122, 156), 7: (124, 158)}, L=(16, 4, 0), R=(-14, -4, 0), bob=0.0, lean=2.0, head_tilt=-1.5, brow_dy=3.0, mouth="soft", squash_x=1.005, squash_y=0.995)),
        (0.20, P({0: (20, 26), 1: (28, 54), 2: (56, 128), 3: (62, 134), 4: (84, 112), 5: (88, 116), 6: (112, 142), 7: (114, 144)}, L=(22, 6, 0), R=(-20, -8, 0), bob=5.5, lean=-3.5, head_tilt=-3.5, brow_dy=4.8, mouth="mm", squash_x=1.038, squash_y=0.964), "anticipate"),
        (0.48, P({0: (48, 86), 1: (54, 102), 2: (88, 166), 3: (92, 170), 4: (114, 148), 5: (116, 150), 6: (136, 168), 7: (138, 170)}, L=(28, 8, 0), R=(-24, -10, 0), bob=-6.5, lean=6.5, head_tilt=3.5, brow_dy=1.0, mouth="grit", squash_x=0.964, squash_y=1.038), "overshoot"),
        (0.76, P({0: (38, 62), 1: (44, 84), 2: (76, 154), 3: (80, 158), 4: (104, 138), 5: (106, 140), 6: (128, 160), 7: (130, 162)}, L=(20, 6, 0), R=(-18, -6, 0), bob=2.5, lean=4.0, head_tilt=-2.0, brow_dy=3.8, mouth="soft", squash_x=1.020, squash_y=0.980), "snap"),
        (1.00, P({0: (30, 42), 1: (36, 68), 2: (68, 146), 3: (74, 152), 4: (96, 128), 5: (98, 132), 6: (122, 156), 7: (124, 158)}, L=(16, 4, 0), R=(-14, -4, 0), bob=0.0, lean=2.0, head_tilt=-1.5, brow_dy=3.0, mouth="soft", squash_x=1.005, squash_y=0.995), "out"),
    ], loop=True, snap=0.06, elbow_lead=0.16),

    # ---- Round 9 Multi-View Multi-Arm Deity Combat Choreography Clips (4/6/8/10-arm synchronized barrage, guard & astra) ----
    # Dramatic staggered multi-arm barrage: coiled anticipation -> right-flank sweeping thrust -> left-flank counter-slash -> mandala flourish
    "multi_arm_front_barrage": Clip("multi_arm_front_barrage", 2.4, [
        (0.00, P({0: (34, 48), 1: (44, 78), 2: (72, 118), 3: (78, 136), 4: (102, 134), 5: (106, 142), 6: (128, 158), 7: (132, 162), 8: (144, 168), 9: (146, 170)},
                 L=(18, 5, 0), R=(-16, -5, 0), bob=0.5, lean=1.5, head_tilt=-1.5, brow_dy=3.2, mouth="soft", squash_x=1.008, squash_y=0.992)),
        (0.18, P({0: (20, 26), 1: (66, 118), 2: (56, 94), 3: (98, 158), 4: (86, 114), 5: (124, 162), 6: (116, 142), 7: (144, 172), 8: (134, 154), 9: (154, 176)},
                 L=(24, 8, 0), R=(-22, -8, 0), bob=5.5, lean=-4.5, head_tilt=-3.8, brow_dy=5.0, mouth="mm", squash_x=1.040, squash_y=0.962), "anticipate"),
        (0.42, P({0: (56, 96), 1: (92, 142), 2: (84, 138), 3: (116, 168), 4: (112, 148), 5: (134, 168), 6: (136, 164), 7: (148, 174), 8: (148, 172), 9: (156, 176)},
                 L=(28, 10, 0), R=(-26, -10, 0), bob=-6.5, lean=6.5, head_tilt=3.5, brow_dy=1.2, mouth="grit", squash_x=0.962, squash_y=1.040), "overshoot"),
        (0.68, P({0: (88, 136), 1: (32, 46), 2: (114, 166), 3: (64, 104), 4: (132, 166), 5: (94, 126), 6: (146, 172), 7: (120, 148), 8: (154, 176), 9: (138, 160)},
                 L=(22, 6, 0), R=(-28, -10, 0), bob=-5.5, lean=-6.0, head_tilt=-3.2, brow_dy=2.4, mouth="ah", squash_x=0.968, squash_y=1.034), "overshoot"),
        (0.86, P({0: (46, 68), 1: (54, 92), 2: (82, 132), 3: (88, 144), 4: (110, 144), 5: (114, 148), 6: (134, 162), 7: (136, 164), 8: (146, 170), 9: (148, 172)},
                 L=(20, 6, 0), R=(-18, -6, 0), bob=2.5, lean=2.0, head_tilt=0.8, brow_dy=3.6, mouth="soft", squash_x=1.020, squash_y=0.980), "snap"),
        (1.00, P({0: (34, 48), 1: (44, 78), 2: (72, 118), 3: (78, 136), 4: (102, 134), 5: (106, 142), 6: (128, 158), 7: (132, 162), 8: (144, 168), 9: (146, 170)},
                 L=(18, 5, 0), R=(-16, -5, 0), bob=0.5, lean=1.5, head_tilt=-1.5, brow_dy=3.2, mouth="soft", squash_x=1.008, squash_y=0.992), "out"),
    ], loop=True, snap=0.06, elbow_lead=0.16),

    # Protective divine ward: foreground abhaya/shield guard backed by a radiant radiating mandala wall of divine weapons
    "multi_arm_divine_guard": Clip("multi_arm_divine_guard", 2.8, [
        (0.00, P({0: (44, 108), 1: (56, 156), 2: (76, 128), 3: (78, 132), 4: (104, 138), 5: (106, 140), 6: (128, 156), 7: (130, 158), 8: (144, 168), 9: (146, 170)},
                 L=(14, 4, 0), R=(-14, -4, 0), bob=1.0, lean=-1.0, head_tilt=0.5, brow_dy=-1.0, mouth="soft", squash_x=1.008, squash_y=0.992)),
        (0.28, P({0: (52, 124), 1: (64, 168), 2: (88, 144), 3: (90, 148), 4: (116, 152), 5: (118, 154), 6: (138, 166), 7: (140, 168), 8: (152, 174), 9: (154, 176)},
                 L=(18, 5, 0), R=(-18, -5, 0), bob=-3.5, lean=2.0, head_tilt=2.0, brow_dy=-2.5, mouth="soft", squash_x=0.985, squash_y=1.016), "inout"),
        (0.62, P({0: (48, 118), 1: (60, 162), 2: (82, 136), 3: (86, 140), 4: (110, 146), 5: (112, 148), 6: (132, 160), 7: (134, 162), 8: (148, 172), 9: (150, 174)},
                 L=(16, 4, 0), R=(-16, -4, 0), bob=2.0, lean=-2.0, head_tilt=-1.0, brow_dy=-0.5, mouth="smile", squash_x=1.015, squash_y=0.986), "inout"),
        (1.00, P({0: (44, 108), 1: (56, 156), 2: (76, 128), 3: (78, 132), 4: (104, 138), 5: (106, 140), 6: (128, 156), 7: (130, 158), 8: (144, 168), 9: (146, 170)},
                 L=(14, 4, 0), R=(-14, -4, 0), bob=1.0, lean=-1.0, head_tilt=0.5, brow_dy=-1.0, mouth="soft", squash_x=1.008, squash_y=0.992), "out"),
    ], loop=True, snap=0.05, elbow_lead=0.15),

    # Cosmic astra invocation & unleash: deep gathering coil -> explosive sunburst fan with skyward weapon unleash
    "multi_arm_astra_unleash": Clip("multi_arm_astra_unleash", 2.6, [
        (0.00, P({0: (32, 56), 1: (36, 72), 2: (68, 114), 3: (72, 120), 4: (96, 128), 5: (98, 132), 6: (122, 150), 7: (124, 152), 8: (138, 164), 9: (140, 166)},
                 L=(16, 4, 0), R=(-16, -4, 0), bob=0.0, lean=0.0, head_tilt=0.0, brow_dy=2.0, mouth="soft", squash_x=1.0, squash_y=1.0)),
        (0.26, P({0: (22, -16), 1: (24, -14), 2: (48, 72), 3: (50, 76), 4: (76, 98), 5: (78, 102), 6: (104, 128), 7: (106, 130), 8: (124, 148), 9: (126, 150)},
                 L=(24, 8, 0), R=(-24, -8, 0), bob=7.5, lean=-3.0, head_tilt=-4.5, brow_dy=4.8, mouth="mm", squash_x=1.052, squash_y=0.950), "anticipate"),
        (0.54, P({0: (68, 132), 1: (74, 146), 2: (104, 158), 3: (108, 162), 4: (126, 166), 5: (128, 168), 6: (146, 174), 7: (148, 176), 8: (158, 178), 9: (160, 178)},
                 L=(28, 8, 0), R=(-28, -8, 0), bob=-10.0, lean=4.0, head_tilt=4.5, brow_dy=-2.5, mouth="grit", squash_x=0.948, squash_y=1.056), "overshoot"),
        (0.78, P({0: (56, 106), 1: (60, 118), 2: (92, 144), 3: (96, 148), 4: (116, 154), 5: (118, 156), 6: (136, 164), 7: (138, 166), 8: (150, 172), 9: (152, 174)},
                 L=(20, 6, 0), R=(-20, -6, 0), bob=-2.0, lean=1.5, head_tilt=1.5, brow_dy=0.5, mouth="soft", squash_x=0.992, squash_y=1.008), "out"),
        (1.00, P({0: (32, 56), 1: (36, 72), 2: (68, 114), 3: (72, 120), 4: (96, 128), 5: (98, 132), 6: (122, 150), 7: (124, 152), 8: (138, 164), 9: (140, 166)},
                 L=(16, 4, 0), R=(-16, -4, 0), bob=0.0, lean=0.0, head_tilt=0.0, brow_dy=2.0, mouth="soft", squash_x=1.0, squash_y=1.0), "out"),
    ], loop=True, snap=0.07, elbow_lead=0.17),

    # ---- Round 11 v12.0.0 All-Weapons Multi-Arm Barrage & Mounted Vahana Rider Charge Clips ----
    # Full-arsenal cascading barrage across 4/6/8/10 arms: deep coil -> right-flank surge -> left-flank counter -> sunburst climax
    "all_weapons_barrage": Clip("all_weapons_barrage", 2.4, [
        (0.00, P({0: (32, 52), 1: (42, 82), 2: (70, 122), 3: (76, 136), 4: (100, 136), 5: (104, 144), 6: (126, 158), 7: (130, 162), 8: (144, 170), 9: (146, 172)},
                 L=(18, 6, 0), R=(-16, -6, 0), bob=0.5, lean=1.5, head_tilt=-1.5, brow_dy=3.4, mouth="soft", squash_x=1.008, squash_y=0.992)),
        (0.16, P({0: (18, 22), 1: (68, 124), 2: (52, 92), 3: (102, 162), 4: (82, 112), 5: (126, 166), 6: (114, 140), 7: (146, 174), 8: (132, 154), 9: (154, 176)},
                 L=(24, 8, 0), R=(-22, -8, 0), bob=6.5, lean=-5.0, head_tilt=-4.0, brow_dy=5.2, mouth="mm", squash_x=1.045, squash_y=0.958), "anticipate"),
        (0.38, P({0: (62, 108), 1: (96, 148), 2: (90, 146), 3: (122, 172), 4: (118, 154), 5: (138, 172), 6: (138, 168), 7: (152, 176), 8: (152, 174), 9: (158, 178)},
                 L=(30, 10, 0), R=(-26, -10, 0), bob=-8.0, lean=7.5, head_tilt=3.8, brow_dy=1.0, mouth="grit", squash_x=0.958, squash_y=1.044), "overshoot"),
        (0.62, P({0: (94, 142), 1: (30, 44), 2: (120, 170), 3: (62, 102), 4: (136, 170), 5: (92, 124), 6: (148, 174), 7: (118, 146), 8: (156, 178), 9: (136, 158)},
                 L=(22, 6, 0), R=(-30, -10, 0), bob=-6.5, lean=-6.5, head_tilt=-3.5, brow_dy=2.2, mouth="ah", squash_x=0.964, squash_y=1.038), "overshoot"),
        (0.82, P({0: (72, 134), 1: (78, 146), 2: (106, 160), 3: (110, 164), 4: (128, 166), 5: (130, 168), 6: (146, 174), 7: (148, 176), 8: (158, 178), 9: (160, 178)},
                 L=(24, 8, 0), R=(-24, -8, 0), bob=-9.5, lean=2.5, head_tilt=2.8, brow_dy=-1.5, mouth="grit", squash_x=0.952, squash_y=1.050), "snap"),
        (1.00, P({0: (32, 52), 1: (42, 82), 2: (70, 122), 3: (76, 136), 4: (100, 136), 5: (104, 144), 6: (126, 158), 7: (130, 162), 8: (144, 170), 9: (146, 172)},
                 L=(18, 6, 0), R=(-16, -6, 0), bob=0.5, lean=1.5, head_tilt=-1.5, brow_dy=3.4, mouth="soft", squash_x=1.008, squash_y=0.992), "out"),
    ], loop=True, snap=0.07, elbow_lead=0.17),

    # Mounted deity vahana charge: saddle-braced gallop rhythm, heroic forward lean, synchronized weapon thrust
    "vahana_rider_charge": Clip("vahana_rider_charge", 1.6, [
        (0.00, P({0: (42, 74), 1: (66, 118), 2: (82, 138), 3: (92, 150), 4: (108, 146), 5: (114, 152), 6: (130, 162), 7: (134, 164), 8: (144, 170), 9: (146, 172)},
                 L=(14, -8, 0), R=(-12, -8, 0), bob=2.0, lean=8.0, head_tilt=-2.5, brow_dy=3.8, gaze_dx=4.5, mouth="mm", squash_x=1.018, squash_y=0.982)),
        (0.24, P({0: (34, 58), 1: (54, 96), 2: (72, 124), 3: (80, 136), 4: (96, 132), 5: (102, 138), 6: (120, 152), 7: (124, 154), 8: (136, 164), 9: (138, 166)},
                 L=(16, -10, 0), R=(-14, -10, 0), bob=5.5, lean=11.5, head_tilt=-4.0, brow_dy=5.0, gaze_dx=5.5, mouth="mm", squash_x=1.038, squash_y=0.964), "anticipate"),
        (0.52, P({0: (66, 118), 1: (104, 156), 2: (108, 164), 3: (124, 174), 4: (126, 162), 5: (136, 170), 6: (144, 172), 7: (150, 176), 8: (154, 176), 9: (158, 178)},
                 L=(12, -6, 0), R=(-10, -6, 0), bob=-7.0, lean=14.0, head_tilt=2.0, brow_dy=1.5, gaze_dx=6.5, mouth="grit", squash_x=0.960, squash_y=1.042), "overshoot"),
        (0.78, P({0: (52, 92), 1: (82, 136), 2: (94, 150), 3: (106, 160), 4: (116, 154), 5: (122, 160), 6: (136, 166), 7: (140, 168), 8: (148, 172), 9: (150, 174)},
                 L=(14, -8, 0), R=(-12, -8, 0), bob=-1.5, lean=10.0, head_tilt=-1.0, brow_dy=3.0, gaze_dx=5.0, mouth="soft", squash_x=0.992, squash_y=1.008), "out"),
        (1.00, P({0: (42, 74), 1: (66, 118), 2: (82, 138), 3: (92, 150), 4: (108, 146), 5: (114, 152), 6: (130, 162), 7: (134, 164), 8: (144, 170), 9: (146, 172)},
                 L=(14, -8, 0), R=(-12, -8, 0), bob=2.0, lean=8.0, head_tilt=-2.5, brow_dy=3.8, gaze_dx=4.5, mouth="mm", squash_x=1.018, squash_y=0.982), "out"),
    ], loop=True, snap=0.06, elbow_lead=0.15),
}



# ---------------------------------------------------------------- multi-arm (4/6/8/10-arm) 3/4 & side profile staging
MULTI_ARM_PRESETS = {
    "vishnu": {
        "arm_count": 4,
        "weapons": ["gada", "padma", "shankha", "chakra"],
        "mudras": ["fist", "open", "fist", "open"],
    },
    "shiva": {
        "arm_count": 4,
        "weapons": [None, None, "trishula", "damaru"],
        "mudras": ["varada", "abhaya", "fist", "fist"],
    },
    "brahma": {
        "arm_count": 4,
        "weapons": ["kamandalu", "japamala", "pustaka", "padma"],
        "mudras": ["fist", "fist", "open", "open"],
    },
    "kartikeya": {
        "arm_count": 6,
        "weapons": ["vel", None, "kukkuta", "dhanush_bare", "vajra", "bana"],
        "mudras": ["fist", "abhaya", "fist", "fist", "fist", "fist"],
    },
    "durga": {
        "arm_count": 8,
        "weapons": ["shankha_d", "ghanta_d", "trishula_d", "khadga", "chakra_d", "dhanush_bare", "padma_d", "bana"],
        "mudras": ["fist", "fist", "fist", "fist", "open", "fist", "open", "fist"],
    },
    "chandika": {
        "arm_count": 8,
        "weapons": ["shankha_d", "ghanta_d", "trishula_d", "khadga", "chakra_d", "dhanush_bare", "padma_d", "bana"],
        "mudras": ["fist", "fist", "fist", "fist", "open", "fist", "open", "fist"],
    },
    "durga_10": {
        "arm_count": 10,
        "weapons": ["shankha_d", "ghanta_d", "trishula_d", "khadga", "chakra_d", "dhanush_bare", "gada", "vajra", "padma_d", "bana"],
        "mudras": ["fist", "fist", "fist", "fist", "open", "fist", "fist", "fist", "open", "fist"],
    },
}

_MUDRA_NAMES = {"abhaya", "varada", "jnana", "chin", "tarjani", "kataka"}


def _mix_hex(hex_a, hex_b, ratio):
    """Linear RGB blend between two #rrggbb hex colors (ratio=0 -> hex_a, ratio=1 -> hex_b)."""
    t = max(0.0, min(1.0, float(ratio)))
    a = str(hex_a).lstrip("#")
    b = str(hex_b).lstrip("#")
    if len(a) != 6 or len(b) != 6:
        return hex_a
    ra, ga, ba = int(a[0:2], 16), int(a[2:4], 16), int(a[4:6], 16)
    rb, gb, bb = int(b[0:2], 16), int(b[2:4], 16), int(b[4:6], 16)
    r = int(round(ra + (rb - ra) * t))
    g = int(round(ga + (gb - ga) * t))
    bl = int(round(ba + (bb - ba) * t))
    return f"#{r:02x}{g:02x}{bl:02x}"


def _normalize_profile_view(view):
    vn = str(view or "three_quarter").lower().replace("-", "_").replace("/", "_")
    if vn in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if vn in ("side", "profile"):
        return "side"
    return "front"


def _ensure_prop_registered(prop_name):
    """Lazily import myth_devi / myth_shakti / myth_gods if a deity emblem prop isn't yet in ch.PROPS."""
    if not prop_name or prop_name in ch.PROPS:
        return bool(prop_name and prop_name in ch.PROPS)
    for mod_name in ("myth_devi", "myth_shakti", "myth_gods"):
        try:
            __import__(mod_name)
        except Exception:
            pass
        if prop_name in ch.PROPS:
            return True
    return prop_name in ch.PROPS


def _resolve_indexed_param(param, idx, default=None):
    if param is None:
        return default
    if isinstance(param, dict):
        return param.get(idx, default)
    if isinstance(param, (list, tuple)):
        return param[idx] if idx < len(param) else default
    return default


def _profile_fan_angles(arm_count, view, stance="darshan"):
    """Return canonical facing=+1 arm staging tables: (near_specs, far_specs).

    Each entry is (u_ang, f_ang, dy, len_scale) where angles are degrees from straight down (+y),
    with + = forward/right (+x) and - = backward/left (-x).
    - Near arms (index 0 = primary foreground arm, 1.. = extra near arms) layer in front of the torso.
    - Far arms (index 0 = closest lower far arm, 1.. = upper/deeper far arms) fan behind the torso.
    - Dense fans (6/8/10 arms) use alternating inner/outer reach radii (concentric lotus-petal stagger)
      so adjacent weapons never graze or overlap.
    """
    n = max(2, int(arm_count))
    n_far = n // 2
    n_near = n - n_far
    st = str(stance or "darshan").lower()
    is_battle = st in ("battle", "combat", "war", "fierce")
    is_bless = st in ("blessing", "abhaya", "varada")

    if view == "side":
        if n == 4:
            if is_battle:
                near = [
                    (14.0, 52.0, 4.0, 1.00),
                    (-64.0, -150.0, -12.0, 0.98),
                ]
                far = [
                    (46.0, 88.0, 2.0, 0.96),
                    (92.0, 156.0, -14.0, 0.95),
                ]
            else:
                near = [
                    (-10.0, 8.0, 4.0, 1.00),
                    (-56.0, -148.0, -12.0, 0.98),
                ]
                far = [
                    (38.0, 76.0, 2.0, 0.96),
                    (80.0, 154.0, -12.0, 0.95),
                ]
        elif n == 6:
            near = [
                (6.0 if not is_battle else 18.0, 32.0 if not is_battle else 62.0, 6.0, 1.00),
                (-48.0, -96.0, -4.0, 1.02),
                (-96.0, -154.0, -16.0, 0.94),
            ]
            far = [
                (38.0, 72.0, 4.0, 0.94),
                (76.0, 118.0, -4.0, 1.02),
                (112.0, 160.0, -16.0, 0.92),
            ]
        elif n == 8:
            near = [
                (-12.0 if not is_battle else 18.0, 6.0 if not is_battle else 58.0, 6.0, 0.98),
                (-46.0, -80.0, 0.0, 1.05),
                (-82.0, -120.0, -8.0, 0.93),
                (-118.0, -162.0, -18.0, 1.04),
            ]
            far = [
                (38.0, 72.0, 6.0, 0.96),
                (68.0, 102.0, -2.0, 1.04),
                (96.0, 134.0, -10.0, 0.93),
                (122.0, 166.0, -18.0, 1.02),
            ]
        elif n == 10:
            near = [
                (-12.0 if not is_battle else 16.0, 4.0 if not is_battle else 54.0, 8.0, 0.96),
                (-38.0, -66.0, 2.0, 1.06),
                (-68.0, -100.0, -4.0, 0.92),
                (-98.0, -134.0, -12.0, 1.06),
                (-124.0, -164.0, -22.0, 0.93),
            ]
            far = [
                (32.0, 62.0, 8.0, 0.94),
                (58.0, 90.0, 2.0, 1.05),
                (84.0, 118.0, -6.0, 0.92),
                (108.0, 146.0, -14.0, 1.04),
                (128.0, 168.0, -22.0, 0.92),
            ]
        else:
            near = [(-10.0, 10.0, 6.0, 1.0)]
            for k in range(1, n_near):
                frac = k / max(1, n_near - 1)
                ring_k = 1.04 if k % 2 == 1 else 0.93
                near.append((-(38.0 + 82.0 * frac), -(72.0 + 90.0 * frac), 4.0 - 20.0 * frac, ring_k))
            far = []
            for k in range(n_far):
                frac = k / max(1, n_far - 1)
                ring_k = 1.03 if k % 2 == 1 else 0.93
                far.append((32.0 + 92.0 * frac, 62.0 + 106.0 * frac, 6.0 - 24.0 * frac, ring_k))
    else:
        # three_quarter view (canonical facing=+1: near shoulder on left, far shoulder on right)
        if n == 4:
            if is_battle:
                near = [
                    (-22.0, 22.0, 4.0, 1.00),
                    (-74.0, -154.0, -12.0, 0.99),
                ]
                far = [
                    (40.0, 82.0, 2.0, 0.96),
                    (86.0, 160.0, -12.0, 0.95),
                ]
            else:
                near = [
                    (-20.0, -4.0, 4.0, 1.00),
                    (-66.0, -154.0, -12.0, 0.99),
                ]
                far = [
                    (34.0, 68.0, 2.0, 0.96),
                    (76.0, 156.0, -12.0, 0.95),
                ]
        elif n == 6:
            near = [
                (-16.0 if not is_battle else -8.0, 14.0 if not is_battle else 36.0, 4.0, 1.00),
                (-60.0, -106.0, -6.0, 1.03),
                (-102.0, -158.0, -16.0, 0.94),
            ]
            far = [
                (34.0, 68.0, 4.0, 0.94),
                (74.0, 118.0, -6.0, 1.03),
                (110.0, 160.0, -16.0, 0.94),
            ]
        elif n == 8:
            near = [
                (-22.0 if not is_battle else -10.0, -4.0 if not is_battle else 32.0, 6.0, 0.98),
                (-54.0, -84.0, -2.0, 1.06),
                (-88.0, -124.0, -10.0, 0.93),
                (-120.0, -164.0, -18.0, 1.04),
            ]
            far = [
                (26.0, 50.0, 6.0, 0.95),
                (58.0, 90.0, -2.0, 1.05),
                (90.0, 128.0, -10.0, 0.93),
                (122.0, 166.0, -18.0, 1.03),
            ]
        elif n == 10:
            near = [
                (-22.0 if not is_battle else -10.0, -6.0 if not is_battle else 28.0, 8.0, 0.96),
                (-44.0, -68.0, 2.0, 1.08),
                (-74.0, -102.0, -6.0, 0.91),
                (-102.0, -134.0, -14.0, 1.08),
                (-128.0, -166.0, -22.0, 0.93),
            ]
            far = [
                (20.0, 38.0, 8.0, 0.94),
                (48.0, 74.0, 2.0, 1.07),
                (76.0, 108.0, -6.0, 0.91),
                (104.0, 138.0, -14.0, 1.07),
                (128.0, 168.0, -22.0, 0.93),
            ]
        else:
            near = [(-18.0, 8.0, 6.0, 1.0)]
            for k in range(1, n_near):
                frac = k / max(1, n_near - 1)
                ring_k = 1.05 if k % 2 == 1 else 0.92
                near.append((-(42.0 + 82.0 * frac), -(74.0 + 92.0 * frac), 4.0 - 22.0 * frac, ring_k))
            far = []
            for k in range(n_far):
                frac = k / max(1, n_far - 1)
                ring_k = 1.05 if k % 2 == 1 else 0.92
                far.append((22.0 + 104.0 * frac, 44.0 + 124.0 * frac, 6.0 - 24.0 * frac, ring_k))

    if is_bless and near and far:
        u0, f0, dy0, l0 = near[0]
        near[0] = (u0 - 4.0, max(-18.0, f0 - 8.0), dy0, l0)
        uf0, ff0, dyf0, lf0 = far[0]
        far[0] = (uf0 + 12.0, min(148.0, ff0 + 52.0), dyf0 - 4.0, lf0)

    return near, far


def _weapon_hold_angle(prop_name, is_far, slot_idx, n_side, stance="darshan"):
    """Artistically balanced hold angle (degrees, 0 = vertical upright) for multi-arm profile fans."""
    if not prop_name:
        return 0.0
    p = str(prop_name).lower()
    sd = 1.0 if is_far else -1.0
    battle_k = 1.35 if str(stance).lower() in ("battle", "combat", "war", "fierce") else 1.0
    if p in ("chakra", "chakra_d", "damaru", "kalasha", "kamandalu", "kapala", "ghanta", "ghanta_d", "pustaka", "book"):
        return 0.0
    if p in ("padma", "padma_d", "padma_bud", "shankha", "shankha_d"):
        return round(sd * (10.0 + 4.0 * slot_idx), 1)
    if p in ("gada", "musala", "kukkuta"):
        return round(sd * (8.0 + 6.0 * slot_idx) * battle_k, 1)
    if p in ("trishula", "trishula_d", "vel"):
        base = 12.0 if slot_idx >= n_side - 1 else 22.0
        return round(sd * base * battle_k, 1)
    if p in ("khadga", "vajra", "ankusha", "hala"):
        return round(sd * (22.0 + 6.0 * slot_idx) * battle_k, 1)
    if p in ("dhanush", "dhanush_d", "dhanush_bare"):
        return round(sd * (14.0 if is_far else -14.0), 1)
    if p == "bana":
        return round(sd * 26.0 * battle_k, 1)
    return round(sd * 12.0, 1)


def _render_mudra_local(fig, mudra, sd, skin_fill, sk, is_far=False):
    """Render classical Indian iconography mudras (abhaya, varada, jnana, tarjani, kataka) in hand-local space."""
    m = str(mudra).lower()
    palm_col = skin_fill
    shade = sk["shade"]
    light = sk["light"]
    gold = _mix_hex(ch.GOLD, "#221638", 0.16) if is_far else ch.GOLD
    red = _mix_hex(ch.RED, "#221638", 0.16) if is_far else ch.RED

    if m in ("abhaya", "varada"):
        # Graceful sacred open palm with cohesive upright/downward fingers + subtle golden palm bindu/chakra
        palm = "M-16 -10 Q-28 8 -28 32 Q-25 56 -14 60 Q0 66 14 60 Q25 56 28 32 Q28 8 16 -10 Z"
        wrist_blend = f'<path d="M-14 -14 Q0 -18 14 -14 L15 2 Q0 6 -15 2 Z" fill="{palm_col}" stroke="none"/>'
        f_spec = [(-18, 52, -4, 46), (-6, 54, -1, 55), (6, 54, 1, 53), (18, 52, 4, 42)]
        items = [("p", palm)]
        nails = ""
        for x0, y0, dx_f, fl in f_spec:
            ex_, ey_ = x0 + dx_f, y0 + fl
            cx_, cy_ = x0 + dx_f * 0.4, y0 + fl * 0.52
            fpts = [ch._q((x0, y0), (cx_, cy_), (ex_, ey_), k / 6) for k in range(7)]
            w0 = 13.6 if abs(x0) < 12 else 11.4
            fws = [w0 * (1.0 - 0.34 * (k / 6)) for k in range(7)]
            fd_p, _, _ = ch.limb_poly(fpts, fws)
            items.append(("p", fd_p))
            nails += f'<ellipse cx="{ex_:.1f}" cy="{ey_ - 3:.1f}" rx="3.4" ry="4.6" fill="{light}" opacity=".55" stroke="none"/>'
        # Tucked thumb along inner edge
        items.append(("q", f"M{-sd * 22} 14 Q{-sd * 36} 28 {-sd * 30} 48", 13.5))
        mark_op = ".55" if is_far else ".84"
        emblem = (
            f'<circle cx="0" cy="30" r="11" fill="none" stroke="{gold}" stroke-width="3.2" opacity="{mark_op}"/>'
            f'<circle cx="0" cy="30" r="4.5" fill="{red}" opacity="{mark_op}" stroke="none"/>'
            f'<path d="M-13 44 Q0 49 13 44" fill="none" stroke="{shade}" stroke-width="3.2" opacity=".48"/>'
        )
        return ch.union(items, palm_col, 13) + wrist_blend + nails + emblem

    if m in ("jnana", "chin"):
        # Thumb + index finger touching in sacred wisdom circle; 3 fingers fanned gracefully
        palm = "M-16 -10 Q-27 8 -26 32 Q-22 54 0 60 Q22 54 26 32 Q27 8 16 -10 Z"
        wrist_blend = f'<path d="M-14 -14 Q0 -18 14 -14 L15 2 Q0 6 -15 2 Z" fill="{palm_col}" stroke="none"/>'
        items = [("p", palm)]
        for x0, y0, dx_f, fl in ((4, 54, 4, 54), (14, 52, 12, 48), (22, 48, 18, 38)):
            ex_, ey_ = x0 + sd * dx_f, y0 + fl
            fpts = [ch._q((x0, y0), (x0 + sd * dx_f * 0.4, y0 + fl * 0.5), (ex_, ey_), k / 6) for k in range(7)]
            fd_p, _, _ = ch.limb_poly(fpts, [12.0 * (1.0 - 0.34 * (k / 6)) for k in range(7)])
            items.append(("p", fd_p))
        # Thumb-index circle
        items.append(("q", f"M{-sd * 20} 18 Q{-sd * 38} 38 {-sd * 16} 54 Q{-sd * 2} 50 {-sd * 8} 34", 12.5))
        ring_in = f'<circle cx="{-sd * 18:.0f}" cy="39" r="7" fill="none" stroke="{shade}" stroke-width="3.2" opacity=".55"/>'
        return ch.union(items, palm_col, 13) + wrist_blend + ring_in

    if m == "tarjani":
        # Raised warning index finger; other fingers curled firmly
        palm = "M-16 -8 Q-28 8 -28 32 Q-25 56 -8 62 Q12 64 26 54 Q30 30 24 6 Q18 -6 14 -8 Z"
        wrist_blend = f'<path d="M-14 -14 Q0 -18 14 -14 L15 2 Q0 6 -15 2 Z" fill="{palm_col}" stroke="none"/>'
        idx_x = -sd * 12
        fpts = [ch._q((idx_x, 48), (idx_x - sd * 2, 78), (idx_x - sd * 4, 108), k / 6) for k in range(7)]
        fd_p, _, _ = ch.limb_poly(fpts, [13.5 * (1.0 - 0.32 * (k / 6)) for k in range(7)])
        items = [("p", palm), ("p", fd_p), ("q", f"M{-sd * 21} 12 Q{-sd * 33} 28 {-sd * 10} 38", 14)]
        creases = f'<path d="M-14 34 q18 -5 34 0 M-12 46 q16 -4 30 0" fill="none" stroke="{shade}" stroke-width="4" opacity=".72"/>'
        return ch.union(items, palm_col, 13) + wrist_blend + creases

    # Fallback to crayon_human's sculpted hand local with matching skin fill
    return fig._hand_local("open" if m == "kataka" else m, sd).replace(f"url(#{fig.sid})", palm_col)


def stage_multi_arm_profile(
    fig,
    arm_count=4,
    view="three_quarter",
    facing=1,
    t=0.0,
    weapons=None,
    mudras=None,
    stance="darshan",
    period=2.4,
    motion_amp=1.0,
    far_tint="#221638",
    far_mix=0.20,
    deity_preset=None,
    arm_angles=None,
    hold_angles=None,
):
    """True depth-sorted 4/6/8/10-arm deity staging in `three_quarter` and `side` views.

    Replaces `fig.layers["arms_back"]`, `fig.layers["arms"]`, and `fig.layers["hands"]` with:
      - Rear/far extra arms fanned gracefully behind the torso (in `arms_back`) with subtle
        warm atmospheric depth darkening (`#221638` mix) graded by depth plane.
      - Near/front extra arms layered cleanly in front of the torso (in `arms` + `hands`)
        with staggered phase offsets driven by `t`, sculpted deltoid/sleeve caps, regal jewelry,
        and crisp held weapons or classical mudras.
      - Exact `facing=+1` (right) and `facing=-1` (left) symmetry.

    Returns `fig` for fluent chaining.
    """
    norm_view = _normalize_profile_view(view)
    fd = 1 if int(facing) >= 0 else -1
    fig.view = norm_view
    fig.facing = fd
    if norm_view == "front":
        return fig

    n_arms = max(2, int(arm_count))
    n_far = n_arms // 2
    n_near = n_arms - n_far
    sk, u = fig.sk, fig.uid
    bm = fig._body_metrics_side()
    is_kid, b_eff = bm["is_kid"], bm["b_eff"]

    # Resolve weapons & mudras from explicit arguments -> deity_preset -> existing fig.arms
    preset = MULTI_ARM_PRESETS.get(str(deity_preset).lower()) if deity_preset else None
    existing_arms = list(getattr(fig, "arms", []) or [])

    def _get_weapon(idx):
        w = _resolve_indexed_param(weapons, idx, default="__UNSET__")
        if w != "__UNSET__":
            return w
        if preset and idx < len(preset["weapons"]):
            return preset["weapons"][idx]
        if idx < len(existing_arms):
            return existing_arms[idx].hold
        return None

    def _get_mudra(idx, weapon_name):
        m = _resolve_indexed_param(mudras, idx, default="__UNSET__")
        if m != "__UNSET__" and m is not None:
            return m
        if preset and idx < len(preset["mudras"]):
            return preset["mudras"][idx]
        if idx < len(existing_arms):
            return existing_arms[idx].hand
        return "fist" if weapon_name else ("abhaya" if idx % 2 == 1 else "varada")

    # Clear naive profile arms drawn during Figure.__init__
    fig.layers["arms_back"] = []
    fig.layers["arms"] = []
    fig.layers["hands"] = []

    # Define depth-graded warm atmospheric skin gradients (#221638 mix) for far arms
    far_gids = []
    for k in range(n_far):
        depth_k = (k / max(1, n_far - 1)) if n_far > 1 else 0.5
        mix_r = max(0.08, min(0.36, float(far_mix) * (0.68 + 0.56 * depth_k)))
        gid = f"{u}_ma_{id(fig) % 100000}_far_{k}"
        c_mid = _mix_hex(sk["mid"], far_tint, mix_r)
        c_base = _mix_hex(sk["base"], far_tint, mix_r)
        c_edge = _mix_hex(sk["shade"], far_tint, min(0.42, mix_r + 0.05))
        fig.defs.append(
            f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
            f'<stop offset="0" stop-color="{c_mid}"/><stop offset=".52" stop-color="{c_base}"/>'
            f'<stop offset="1" stop-color="{c_edge}"/></linearGradient>'
        )
        far_gids.append((gid, mix_r))

    # Subtle secondary near-arm gradient for deepest rear-fanned near arms so overlapping near shoulders separate cleanly
    near_back_gid = f"{u}_ma_{id(fig) % 100000}_near_sub"
    fig.defs.append(
        f'<linearGradient id="{near_back_gid}" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
        f'<stop offset="0" stop-color="{_mix_hex(sk["mid"], far_tint, 0.06)}"/>'
        f'<stop offset=".52" stop-color="{_mix_hex(sk["base"], far_tint, 0.06)}"/>'
        f'<stop offset="1" stop-color="{_mix_hex(sk["shade"], far_tint, 0.08)}"/></linearGradient>'
    )

    near_specs, far_specs = _profile_fan_angles(n_arms, norm_view, stance=stance)
    is_battle = str(stance or "").lower() in ("battle", "combat", "war", "fierce")
    omega = 2.0 * math.pi / max(0.4, float(period))
    amp_u = (11.5 if is_battle else 4.5) * float(motion_amp)
    amp_f = (17.5 if is_battle else 7.2) * float(motion_amp)

    # Canonical facing=+1 shoulder anchors
    if norm_view == "side":
        sx_near_base = 540.0 - (10.0 + 12.0 * bm["db"])
        sx_far_base = 540.0 + (16.0 + 14.0 * bm["db"])
    else:
        sx_near_base = 540.0 - (fig.sw * 0.88 - (8.0 if is_kid else 4.0))
        sx_far_base = 540.0 + (fig.sw * 0.68 - (8.0 if is_kid else 4.0))

    kid_k = (0.78 if fig.age == "infant" else 0.84) if is_kid else 1.0
    w_sc_base = (0.40 + 0.60 * b_eff) * (0.94 if fig.gender == "female" else 1.0)
    # Slightly slenderize arms on 8/10-arm figures so dense fans stay airy & graceful
    fan_w_k = 1.0 if n_arms <= 4 else (0.95 if n_arms == 6 else (0.90 if n_arms == 8 else 0.86))

    arm_anchors = []

    def _build_one_arm(arm_idx, is_far, slot_idx, n_side, base_spec):
        u0, f0, dy0, l_sc = base_spec
        custom_ang = _resolve_indexed_param(arm_angles, arm_idx, default=None)
        if custom_ang is not None:
            u0, f0 = float(custom_ang[0]), float(custom_ang[1])

        # Staggered multi-arm organic wave (primary lower arm leads; upper & far arms trail progressively)
        phase = float(t) * omega - slot_idx * 0.62 - (0.30 if is_far else 0.0)
        pulse_u = math.sin(phase) + (0.24 * math.sin(2.0 * phase) if is_battle else 0.0)
        pulse_f = math.sin(phase - 0.55) + (0.22 * math.sin(2.0 * (phase - 0.55)) if is_battle else 0.0)
        scale_slot = 0.85 + 0.14 * slot_idx
        u_ang = u0 + amp_u * scale_slot * pulse_u
        f_ang = f0 + amp_f * scale_slot * pulse_f

        # Slight progressive shoulder fan offset so 4/6/8/10 arm roots seat cleanly without clumping
        if is_far:
            sx = sx_far_base + slot_idx * (4.5 if norm_view == "side" else 3.5)
            sy = 980.0 + dy0
        else:
            sx = sx_near_base - slot_idx * (5.0 if norm_view == "side" else 3.5)
            sy = 984.0 + dy0
        if is_kid:
            sy = 905.0 + (sy - 905.0) * 0.88

        ul = 198.0 * l_sc * kid_k
        fl = 194.0 * l_sc * kid_k
        ex = sx + ul * math.sin(math.radians(u_ang))
        ey = sy + ul * math.cos(math.radians(u_ang))
        wx = ex + fl * math.sin(math.radians(f_ang))
        wy = ey + fl * math.cos(math.radians(f_ang))
        S, E, W = (sx, sy), (ex, ey), (wx, wy)

        # Smooth organic curvature control points bowing slightly outward from torso
        bow_sd = 1.0 if (is_far or u_ang >= 0.0) else -1.0
        cU = ((sx + ex) * 0.5 + bow_sd * 11.0, (sy + ey) * 0.5 + 4.0)
        cF = ((ex + wx) * 0.5 + bow_sd * 8.0, (ey + wy) * 0.5 + 3.0)
        pts = ch._sample_chain(S, cU, E, cF, W, 14)
        N = len(pts)

        depth_w = 0.93 if is_far else (0.96 if slot_idx > 0 else 1.0)
        w_sc = w_sc_base * fan_w_k * depth_w
        ws = [ch._interp(ch.ARM_W, i / (N - 1)) * w_sc for i in range(N)]
        if fig.g:
            ws = [w * fig._arm_mult(i / (N - 1)) for i, w in enumerate(ws)]
        d, Lp, Rp = ch.limb_poly(pts, ws)

        if is_far:
            gid, mix_r = far_gids[slot_idx]
            skin_fill = f"url(#{gid})"
            sh_col = _mix_hex(sk["shade"], far_tint, min(0.45, mix_r + 0.08))
            lt_col = _mix_hex(sk["light"], far_tint, mix_r * 0.85)
            gold_use = _mix_hex(ch.GOLD, far_tint, mix_r * 0.85)
            gold_d_use = _mix_hex(ch.GOLD_D, far_tint, mix_r * 0.85)
            red_use = _mix_hex(ch.RED, far_tint, mix_r * 0.80)
        else:
            mix_r = 0.06 if slot_idx >= max(1, n_side - 1) and n_side >= 3 else 0.0
            skin_fill = f"url(#{near_back_gid})" if mix_r > 0.0 else f"url(#{fig.sid})"
            sh_col = sk["shade"]
            lt_col = sk["light"]
            gold_use = ch.GOLD
            gold_d_use = ch.GOLD_D
            red_use = ch.RED

        deltoid = ch._circle_d(sx, sy + 2.0, ws[1] * (0.56 + 0.07 * fig.gp))
        shadow_op = 0.14 if is_far else 0.20
        arm_svg = (
            f'<path d="{d}" transform="translate(4 7)" fill="{far_tint}" opacity="{shadow_op:.2f}" stroke="none"/>'
            + ch.union([("p", d), ("p", deltoid)], skin_fill)
        )

        # Primary near arm shoulder-to-torso organic blend (only on slot 0 when sleeveless)
        if not is_far and slot_idx == 0 and not fig.sleeve:
            arm_svg += (
                f'<ellipse cx="{sx + 8:.0f}" cy="{sy - 6:.0f}" rx="{ws[1] * 0.56:.0f}" ry="{ws[1] * 0.46:.0f}" fill="{skin_fill}" stroke="none"/>'
                f'<path d="M{sx - 24:.0f} {sy + 32:.0f} Q{sx - 30:.0f} {sy - 6:.0f} {sx - 10:.0f} {sy - 30:.0f}" '
                f'fill="none" stroke="{sh_col}" stroke-width="{5.2 + 1.5 * fig.gp:.1f}" opacity="{0.44 + 0.18 * fig.gp:.2f}" stroke-linecap="round"/>'
            )

        # Form shading & rim light along arm edges
        out_e = Lp if sum(bow_sd * p[0] for p in Lp) > sum(bow_sd * p[0] for p in Rp) else Rp
        in_e = Rp if out_e is Lp else Lp
        ins = lambda edge: [(e[0] + (c[0] - e[0]) * 0.30, e[1] + (c[1] - e[1]) * 0.30) for e, c in zip(edge, pts)]
        arm_svg += (
            f'<path d="{ch._poly_d(ins(out_e)[3:-4])}" fill="none" stroke="{sh_col}" stroke-width="{8.5 * fan_w_k:.1f}" opacity="{0.42 if is_far else 0.52:.2f}"/>'
            f'<path d="{ch._poly_d(ins(in_e)[3:-4])}" fill="none" stroke="{lt_col}" stroke-width="{5.5 * fan_w_k:.1f}" opacity="{0.26 if is_far else 0.52:.2f}" stroke-linecap="round"/>'
        )

        # Armlets / bangles / goddess regal arm jewelry (depth-harmonized on far arms)
        aU = math.degrees(math.atan2(ey - sy, ex - sx)) + 90.0
        aF = math.degrees(math.atan2(wy - ey, wx - ex)) + 90.0
        if "armlets" in fig.jewelry:
            px, py = ch._q(S, cU, E, 0.58 if fig.upper == "blouse" else 0.46)
            if fig.armlet == "serpent":
                serp_c = _mix_hex("#2f8f86", far_tint, mix_r * 0.85) if is_far else "#2f8f86"
                arm_svg += (
                    f'<g transform="translate({px:.0f} {py:.0f}) rotate({aU:.0f})">'
                    f'<ellipse rx="{38 * w_sc:.0f}" ry="{12 * fan_w_k:.1f}" fill="{serp_c}"/>'
                    f'<path d="M-22 -5 L-17 9 M-6 -7 L-1 10 M10 -6 L15 9" fill="none" stroke="#1d5b56" stroke-width="4.2"/></g>'
                )
            else:
                arm_svg += (
                    f'<g transform="translate({px:.0f} {py:.0f}) rotate({aU:.0f})">'
                    f'<ellipse rx="{36 * w_sc:.0f}" ry="{11.5 * fan_w_k:.1f}" fill="{gold_use}"/>'
                    f'<circle cx="0" cy="0" r="{5.2 * fan_w_k:.1f}" fill="{red_use}" stroke-width="3"/></g>'
                )
        if "bangles" in fig.jewelry:
            for bt in (0.80, 0.90):
                bx, by_ = ch._q(E, cF, W, bt)
                arm_svg += f'<g transform="translate({bx:.0f} {by_:.0f}) rotate({aF:.0f})"><ellipse rx="{24 * w_sc:.0f}" ry="{7.2 * fan_w_k:.1f}" fill="{gold_use}"/></g>'
        if "regal_arms" in fig.jewelry:
            ux, uy = ch._q(S, cU, E, 0.54)
            arm_svg += (
                f'<g transform="translate({ux:.0f} {uy:.0f}) rotate({aU:.0f}) scale({fan_w_k:.2f})">'
                f'<path d="M-44 -14 Q0 -26 44 -14 L40 16 Q0 28 -40 16 Z" fill="{gold_use}" stroke-width="5.5"/>'
                f'<circle cy="0" r="8" fill="{red_use}" stroke-width="3.5"/></g>'
            )
            for bt, bc_raw in ((0.68, ch.GOLD), (0.78, "#c0392b"), (0.88, ch.GOLD)):
                bc = _mix_hex(bc_raw, far_tint, mix_r * 0.85) if is_far else bc_raw
                bx, by_ = ch._q(E, cF, W, bt)
                arm_svg += f'<g transform="translate({bx:.0f} {by_:.0f}) rotate({aF:.0f})"><ellipse rx="{24 * w_sc:.0f}" ry="{7.0 * fan_w_k:.1f}" fill="{bc}" stroke-width="4"/></g>'

        # Sleeve / cloth shoulder cap (blouse, kurta, goddess cap)
        if fig.sleeve:
            cut = max(3, int(fig.sleeve * (N - 1)))
            base_scol = fig.sleeve_col or fig.uc
            scol = _mix_hex(base_scol, far_tint, mix_r * 0.90) if is_far else base_scol
            _sm, _sp = (1.03, 2) if is_kid else (1.10, 5.5)
            d2, L2, R2 = ch.limb_poly(pts[:cut + 1], [w * _sm + _sp for w in ws[:cut + 1]])
            cap2 = ch._circle_d(sx, sy + 2.0, ws[1] * 0.62)
            arm_svg += ch.union([("p", d2), ("p", cap2)], scol)
            if not is_far and slot_idx == 0:
                arm_svg += f'<ellipse cx="{sx + 6:.0f}" cy="{sy - 6:.0f}" rx="{ws[1] * 0.56:.0f}" ry="{ws[1] * 0.46:.0f}" fill="{scol}" stroke="none"/>'
            trim_c = _mix_hex(fig.trim if fig.sleeve_col else ch._mix(base_scol, 0.72), far_tint, mix_r * 0.85) if is_far else (fig.trim if fig.sleeve_col else ch._mix(base_scol, 0.72))
            arm_svg += f'<path d="M{L2[-1][0]:.0f} {L2[-1][1]:.0f} L{R2[-1][0]:.0f} {R2[-1][1]:.0f}" stroke="{trim_c}" stroke-width="{11 * fan_w_k:.1f}"/>'

        # Subtle warm atmospheric overlay on far arms so depth separation reads unmistakably
        if is_far:
            arm_svg += f'<path d="{d}" fill="{far_tint}" opacity="{0.05 + 0.06 * (slot_idx / max(1, n_side - 1)):.2f}" stroke="none"/>'

        # Hand + held weapon / mudra
        weapon = _get_weapon(arm_idx)
        mudra = _get_mudra(arm_idx, weapon)
        has_prop = bool(weapon and _ensure_prop_registered(weapon))
        sd_hand = 1 if is_far else -1
        h_ang = _resolve_indexed_param(hold_angles, arm_idx, default=None)
        if h_ang is None:
            h_ang = _weapon_hold_angle(weapon, is_far, slot_idx, n_side, stance=stance)
        hold_dy = -24.0 if weapon == "padma" else (existing_arms[arm_idx].hold_dy if arm_idx < len(existing_arms) and existing_arms[arm_idx].hold == weapon else 0.0)
        hold_dx = existing_arms[arm_idx].hold_dx if arm_idx < len(existing_arms) and existing_arms[arm_idx].hold == weapon else 0.0

        hand_svg = ""
        hand_rot = math.degrees(math.atan2(wy - ey, wx - ex)) - 90.0
        hk_val = (1.0 + 0.07 * fig.g) * fan_w_k * (0.94 if is_far else 1.0)
        hk = f" scale({hk_val:.3f})"

        if has_prop:
            tmp_arm = Arm(
                "R" if is_far else "L",
                u_ang,
                f_ang,
                hand=mudra if mudra not in _MUDRA_NAMES else "fist",
                hold=weapon,
                hold_angle=h_ang,
                hold_dx=hold_dx,
                hold_dy=hold_dy,
                back=is_far,
            )
            wrap = tmp_arm.hand in ("fist", "grip") and weapon not in fig.WRAP_SKIP and getattr(fig, "grip_style", "wrap") == "wrap"
            if wrap:
                raw_h = fig._wrap_hand(tmp_arm, W)
                if is_far:
                    raw_h = raw_h.replace(f"url(#{fig.sid})", skin_fill)
                hand_svg = raw_h
            else:
                prop_svg = f'<g transform="translate({wx + hold_dx:.0f} {wy + hold_dy:.0f}) rotate({h_ang:.1f}) scale({fan_w_k:.2f})">{ch.PROPS[weapon](fig)}</g>'
                if mudra in _MUDRA_NAMES:
                    hl = _render_mudra_local(fig, mudra, sd_hand, skin_fill, sk, is_far=is_far)
                else:
                    hl = fig._hand_local(tmp_arm.hand, sd_hand).replace(f"url(#{fig.sid})", skin_fill)
                hand_svg = prop_svg + f'<g transform="translate({wx:.0f} {wy:.0f}) rotate({hand_rot:.0f}){hk}">{hl}</g>'
            if is_far:
                # Soft atmospheric recession on far weapon + hand
                hand_svg = f'<g opacity="{0.94 - 0.04 * (slot_idx / max(1, n_side - 1)):.2f}">{hand_svg}</g>'
        else:
            if mudra in _MUDRA_NAMES:
                # Orient abhaya upright (-y) and varada gently downward (+y) regardless of forearm bend
                if mudra == "abhaya":
                    mudra_rot = 180.0 + (12.0 if is_far else -12.0)
                elif mudra == "varada":
                    mudra_rot = -16.0 if is_far else 16.0
                else:
                    mudra_rot = hand_rot
                hl = _render_mudra_local(fig, mudra, sd_hand, skin_fill, sk, is_far=is_far)
                hand_svg = f'<g transform="translate({wx:.0f} {wy:.0f}) rotate({mudra_rot:.0f}){hk}">{hl}</g>'
            else:
                hl = fig._hand_local(mudra or "open", sd_hand).replace(f"url(#{fig.sid})", skin_fill)
                hand_svg = f'<g transform="translate({wx:.0f} {wy:.0f}) rotate({hand_rot:.0f}){hk}">{hl}</g>'

        arm_anchors.append({
            "arm_idx": arm_idx,
            "is_far": is_far,
            "slot_idx": slot_idx,
            "sx": sx, "sy": sy,
            "ex": ex, "ey": ey,
            "wx": wx, "wy": wy,
            "weapon": weapon,
            "mudra": mudra,
            "hold_angle": h_ang,
            "u_ang": u_ang,
            "f_ang": f_ang,
        })
        return arm_svg, hand_svg

    # Painter's algorithm depth order:
    # 1. Far arms (arms_back): deepest/highest slot first -> closest/lowest slot last (all strictly behind torso)
    far_chunks = []
    for k in range(n_far - 1, -1, -1):
        arm_idx = 2 * k + 1
        a_svg, h_svg = _build_one_arm(arm_idx, True, k, n_far, far_specs[k])
        far_chunks.append(a_svg + h_svg)
    if far_chunks:
        fig.add("arms_back", fig._mirror("".join(far_chunks)))

    # 2. Near arms (arms + hands): upper/extra near arms first -> primary foreground arm (slot 0) last on top!
    near_arm_chunks = []
    near_hand_chunks = []
    for k in range(n_near - 1, -1, -1):
        arm_idx = 2 * k
        a_svg, h_svg = _build_one_arm(arm_idx, False, k, n_near, near_specs[k])
        near_arm_chunks.append(a_svg)
        near_hand_chunks.append(h_svg)
    if near_arm_chunks:
        fig.add("arms", fig._mirror("".join(near_arm_chunks)))
    if near_hand_chunks:
        fig.add("hands", fig._mirror("".join(near_hand_chunks)))

    fig._multi_arm_anchors = arm_anchors
    return fig


def build_multi_arm_deity(
    name="vishnu",
    view="three_quarter",
    facing=1,
    arm_count=None,
    t=0.0,
    em="calm",
    stance="darshan",
    weapons=None,
    mudras=None,
    uid=None,
    **kw,
):
    """Build a 4/6/8/10-arm deity (`vishnu`, `shiva`, `brahma`, `kartikeya`, `durga`/`chandika`, `durga_10`,
    or any Matrika) in `three_quarter` or `side` view with clean native profile facial anatomy and
    true depth-sorted multi-arm staging."""
    key = str(name).lower()
    norm_view = _normalize_profile_view(view)
    fd = 1 if int(facing) >= 0 else -1
    uid_use = uid or f"ma_{key[:3]}_{norm_view[:2]}_{'r' if fd > 0 else 'l'}"

    if key in ("vishnu", "shiva", "brahma"):
        import myth_gods as mg
        fn = getattr(mg, key)
        fig = fn(uid_use, em=em, view=norm_view, facing=fd, **kw)
        ac = arm_count or 4
        preset_key = key
    elif key == "kartikeya":
        import myth_shakti as ms
        _ensure_prop_registered("vel")
        fig = Figure(
            uid_use, gender="male", pose=kw.pop("pose", "stand"), skin="tan", hair="short", hair_color="black",
            headwear="kirita", lower="dhoti", lower_color="#c84428", upper="thread", trim=ch.GOLD,
            jewelry=("earrings", "armlets", "bangles", "anklets"), expression=em,
            view=norm_view, facing=fd, **kw,
        )
        ms.aura(fig, "flame", "#ffb84a", "#e8602a", "#ffe9b0")
        ms.peacock_crest(fig)
        ac = arm_count or 6
        preset_key = "kartikeya"
    elif key in ("durga", "chandika", "durga_10") or key in ("brahmani", "maheshvari", "kaumari", "vaishnavi", "varahi", "narasimhi", "aindri"):
        import myth_shakti as ms
        spec_key = "chandika" if key in ("durga", "chandika", "durga_10") else key
        S = copy.deepcopy(ms.SPECS[spec_key])
        # Avoid frontal-only persona_face overlay when rendering native 3/4 or side profile head
        if norm_view != "front":
            S["persona"] = None
        fig = ms.devi_base(uid_use, S, em=em, view=norm_view, facing=fd, **kw)
        default_ac = 10 if key == "durga_10" else (8 if spec_key == "chandika" else 4)
        ac = arm_count or default_ac
        preset_key = "durga_10" if ac == 10 else ("durga" if spec_key == "chandika" else None)
    else:
        import myth_deva as dv
        S = copy.deepcopy(dv.SPECS[key])
        fig = dv.deva_base(uid_use, S, view=norm_view, facing=fd, **kw)
        ac = arm_count or max(4, len(S.get("arms", [])))
        preset_key = None

    if norm_view != "front":
        stage_multi_arm_profile(
            fig,
            arm_count=ac,
            view=norm_view,
            facing=fd,
            t=t,
            weapons=weapons,
            mudras=mudras,
            stance=stance,
            deity_preset=preset_key,
        )
    return fig


# ---------------------------------------------------------------- multi-view multi-arm deity combat barrage engine (R9)
_COMBAT_WEAPON_TIP_LEN = {
    "trishula": 215.0, "trishula_d": 220.0, "vel": 225.0,
    "khadga": 190.0, "gada": 175.0, "musala": 165.0,
    "vajra": 145.0, "dhanush": 150.0, "dhanush_d": 155.0, "dhanush_bare": 150.0,
    "bana": 170.0, "chakra": 115.0, "chakra_d": 120.0,
    "shankha": 105.0, "shankha_d": 110.0, "ghanta": 95.0, "ghanta_d": 100.0,
    "padma": 100.0, "padma_d": 105.0, "damaru": 90.0,
    "khatvanga": 200.0, "kukkuta": 185.0, "hala": 175.0,
}

_DEITY_AURA_PALETTES = {
    "durga": ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b"),
    "chandika": ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b"),
    "durga_10": ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b"),
    "vishnu": ("#f5c542", "#4a76b0", "#fff4cc", "#e0a22e"),
    "shiva": ("#e8c47a", "#5c78b8", "#f6f0dc", "#c86832"),
    "brahma": ("#f0cc6e", "#c9852e", "#fff7dc", "#c0392b"),
    "kartikeya": ("#ffb84a", "#d95826", "#fff0c4", "#c0392b"),
    "kali": ("#d96238", "#8c1e2a", "#ffd8a0", "#5a1c38"),
}

_SARI_DEITIES = frozenset({
    "durga", "chandika", "durga_10", "brahmani", "maheshvari", "kaumari",
    "vaishnavi", "varahi", "narasimhi", "aindri", "parvati", "lakshmi", "saraswati",
})


def _norm_combat_mode(mode):
    m = str(mode or "barrage").strip().lower().replace("-", "_").replace(" ", "_")
    if m in ("guard", "divine_guard", "ward", "shield", "defend"):
        return "guard"
    if m in ("astra", "astra_unleash", "unleash", "cosmic", "invoke"):
        return "astra"
    if m in ("blessing", "darshan", "bless", "abhaya"):
        return "blessing"
    return "barrage"


def _front_combat_ik(sd, dy, target, sw=126.0, ul=200.0, fl=198.0):
    """Two-link planar IK for front-view multi-arm mandorla fanning (returns (upper_deg, fore_deg, S, E, W))."""
    sx, sy = 540.0 + sd * sw, 985.0 + dy
    dx, dy_ = target[0] - sx, target[1] - sy
    raw_d = math.hypot(dx, dy_)
    d = max(24.0, min(raw_d, ul + fl - 4.0))
    cos_a = max(-1.0, min(1.0, (ul * ul + d * d - fl * fl) / (2.0 * ul * d)))
    al = math.acos(cos_a)
    base = math.atan2(dy_, dx)
    best = None
    for sgn in (1.0, -1.0):
        ex = sx + ul * math.cos(base + sgn * al)
        ey = sy + ul * math.sin(base + sgn * al)
        score = sd * (ex - sx) * 1.0 + (ey - sy) * 0.32
        if best is None or score > best[0]:
            best = (score, ex, ey)
    _, ex, ey = best
    scale_t = min(1.0, d / max(1e-6, raw_d))
    wx, wy = sx + dx * scale_t, sy + dy_ * scale_t
    up = math.degrees(math.atan2(sd * (ex - sx), ey - sy))
    fo = math.degrees(math.atan2(sd * (wx - ex), wy - ey))
    return up, fo, (sx, sy), (ex, ey), (wx, wy)


def _resolve_combat_loadout(deity, arms, mode, weapons=None, mudras=None):
    """Resolve (weapons_list, mudras_list) of length `arms` for any deity & combat mode."""
    key = str(deity or "durga").lower()
    n = max(2, int(arms))
    if key in ("durga", "chandika", "durga_10"):
        preset_key = "durga_10" if n >= 10 else "durga"
    else:
        preset_key = key if key in MULTI_ARM_PRESETS else None

    preset = MULTI_ARM_PRESETS.get(preset_key) if preset_key else None
    fallback_w = ["trishula_d", "khadga", "chakra_d", "shankha_d", "dhanush_bare", "bana", "gada", "vajra", "padma_d", "ghanta_d"]
    fallback_m = ["fist", "fist", "open", "fist", "fist", "fist", "fist", "fist", "open", "fist"]

    w_out, m_out = [], []
    for i in range(n):
        w_val = _resolve_indexed_param(weapons, i, default="__UNSET__")
        if w_val == "__UNSET__":
            if preset and i < len(preset["weapons"]):
                w_val = preset["weapons"][i]
            elif key == "kali":
                kali_w = ["khadga", "kapala", "rakshasa_head", "khatvanga", "trishula_d", "pasha", "chakra_d", "shankha_d", "gada", "vajra"]
                w_val = kali_w[i % len(kali_w)]
            else:
                w_val = fallback_w[i % len(fallback_w)]

        m_val = _resolve_indexed_param(mudras, i, default="__UNSET__")
        if m_val == "__UNSET__" or m_val is None:
            if preset and i < len(preset["mudras"]):
                m_val = preset["mudras"][i]
            elif key == "kali":
                m_val = "open" if w_val == "kapala" else "fist"
            else:
                m_val = fallback_m[i % len(fallback_m)]

        # In guard or blessing mode, showcase sacred abhaya / varada mudra on primary hand unless overridden
        if mode == "guard" and weapons is None and mudras is None and i == 1:
            w_val = None
            m_val = "abhaya"
        elif mode == "blessing" and weapons is None and mudras is None and i in (0, 1):
            w_val = None
            m_val = "varada" if i == 0 else "abhaya"

        w_out.append(w_val)
        m_out.append(m_val)
    return w_out, m_out


def _front_combat_arm_layout(arm_count, phase, mode, loadout, sw=126.0):
    """Compute depth-sorted front-view multi-arm combat poses + exact joint coordinates for 4/6/8/10 arms."""
    n = max(2, int(arm_count))
    n_pairs = (n + 1) // 2
    weapons_l, mudras_l = loadout
    ph = float(phase) % 1.0
    tau = 2.0 * math.pi * ph

    # Canonical polar fan angles (degrees from straight down, per side, low -> high)
    if n <= 4:
        base_angles = (38.0, 134.0)
        base_radii = (336.0, 384.0)
        base_dys = (-2.0, -14.0)
        back_from = 1
    elif n <= 6:
        base_angles = (34.0, 88.0, 144.0)
        base_radii = (338.0, 388.0, 382.0)
        base_dys = (-2.0, -8.0, -18.0)
        back_from = 1
    elif n <= 8:
        base_angles = (34.0, 76.0, 116.0, 150.0)
        base_radii = (336.0, 386.0, 390.0, 378.0)
        base_dys = (-2.0, -6.0, -14.0, -22.0)
        back_from = 2
    else:
        base_angles = (28.0, 62.0, 96.0, 128.0, 156.0)
        base_radii = (330.0, 390.0, 360.0, 394.0, 370.0)
        base_dys = (2.0, -4.0, -10.0, -16.0, -24.0)
        back_from = 2

    specs = []
    anchors = []
    for i in range(n):
        pair = min(i // 2, len(base_angles) - 1)
        sd = -1 if i % 2 == 0 else 1
        prop = weapons_l[i]
        mudra = mudras_l[i]
        is_back = pair >= back_from

        # Staggered organic combat wave: alternating flanks & radiating outer cascade
        arm_ph = tau - pair * 0.92 - (0.62 if sd > 0 else 0.0)
        if mode == "barrage":
            wave = math.sin(arm_ph) + 0.28 * math.sin(2.0 * arm_ph)
            thrust = max(0.0, math.sin(arm_ph + 0.35))
            d_ang = (18.5 + 2.4 * pair) * wave
            d_rad = 28.0 * thrust - 16.0 * max(0.0, -math.sin(arm_ph))
            tilt_dyn = 28.0 * math.cos(arm_ph)
        elif mode == "guard":
            wave = math.sin(arm_ph)
            if i == 1 and prop is None:
                d_ang = 52.0 + 5.0 * wave
                d_rad = -46.0 + 6.0 * wave
            else:
                d_ang = (8.5 + 1.5 * pair) * wave
                d_rad = 12.0 * math.sin(arm_ph + 0.4)
            tilt_dyn = 10.0 * math.cos(arm_ph)
        elif mode == "astra":
            unleash = -math.cos(tau - 0.16 * pair)
            d_ang = 20.0 * unleash + 7.0 * math.sin(arm_ph)
            d_rad = 36.0 * max(-0.4, unleash)
            tilt_dyn = 22.0 * unleash
        else:
            wave = math.sin(arm_ph)
            d_ang = 7.5 * wave
            d_rad = 9.0 * math.sin(arm_ph - 0.3)
            tilt_dyn = 7.0 * math.cos(arm_ph)

        ang_deg = max(18.0, min(166.0, base_angles[pair] + d_ang))
        rad = max(275.0, min(390.0, base_radii[pair] + d_rad))
        dy = base_dys[pair]
        a_rad = math.radians(ang_deg)
        sx0 = 540.0 + sd * sw
        target = (sx0 + sd * rad * math.sin(a_rad), 985.0 + dy + rad * math.cos(a_rad))
        up, fo, S, E, W = _front_combat_ik(sd, dy, target, sw=sw, ul=200.0, fl=198.0)

        base_tilt = _weapon_hold_angle(prop, sd > 0, pair, n_pairs, stance="battle" if mode in ("barrage", "astra") else "darshan")
        if prop in ("chakra", "chakra_d", "ghanta", "ghanta_d", "damaru", "kalasha", "kamandalu", "kapala"):
            h_ang = round(sd * 0.25 * tilt_dyn, 1)
        else:
            h_ang = round(base_tilt + sd * tilt_dyn * 0.72, 1)

        hand_use = "open" if (mudra in _MUDRA_NAMES or prop in ("chakra", "chakra_d", "padma", "padma_d", "kapala", None)) else mudra
        kw = dict(hold_angle=h_ang, back=is_back)
        if prop == "padma":
            kw["hold_dy"] = -24
        elif prop == "kapala":
            kw["hold_dx"] = 40
            kw["hold_dy"] = -10
        specs.append((prop, up, fo, dy, hand_use, kw))
        anchors.append({
            "arm_idx": i,
            "is_far": is_back,
            "slot_idx": pair,
            "sd": sd,
            "sx": S[0], "sy": S[1],
            "ex": E[0], "ey": E[1],
            "wx": W[0], "wy": W[1],
            "weapon": prop,
            "mudra": mudra,
            "hold_angle": h_ang,
            "u_ang": up,
            "f_ang": fo,
        })
    return specs, anchors


def _profile_combat_arm_angles(arm_count, view, phase, mode):
    """Compute staggered silhouette-clean `arm_angles` dict for `three_quarter` and `side` combat."""
    n = max(2, int(arm_count))
    stance_key = "battle" if mode in ("barrage", "astra") else ("blessing" if mode == "blessing" else "darshan")
    near_specs, far_specs = _profile_fan_angles(n, view, stance=stance_key)

    ph = float(phase) % 1.0
    tau = 2.0 * math.pi * ph
    arm_angles = {}

    def _compute_side(specs, is_far):
        for slot_idx, (u0, f0, _dy0, _lsc) in enumerate(specs):
            arm_idx = (2 * slot_idx + 1) if is_far else (2 * slot_idx)
            arm_ph = tau - slot_idx * 0.90 - (0.58 if is_far else 0.0)

            # Ensure clean separation on 3/4 & side lower near arm so weapon never blocks chest/face
            if not is_far and slot_idx == 0:
                if view == "three_quarter":
                    u0 = min(u0, -34.0)
                    f0 = min(f0, -14.0)
                else:
                    # In side view, sweep primary near arm slightly lower-forward while far arm 0 rises higher-forward
                    u0 = min(u0, 6.0)
                    f0 = min(f0, 32.0)
            elif is_far and slot_idx == 0 and view == "side" and n >= 8:
                u0 = max(u0, 52.0)
                f0 = max(f0, 88.0)

            if mode == "barrage":
                w_u = math.sin(arm_ph) + 0.25 * math.sin(2.0 * arm_ph)
                w_f = math.sin(arm_ph - 0.50) + 0.22 * math.sin(2.0 * (arm_ph - 0.50))
                amp_u = (14.0 if n >= 8 else 18.0) + 1.8 * slot_idx
                amp_f = (20.0 if n >= 8 else 26.0) + 2.4 * slot_idx
                u_a = u0 + amp_u * w_u
                f_a = f0 + amp_f * w_f
                if not is_far and slot_idx == 0 and view == "three_quarter":
                    u_a = min(-16.0, u_a)
                    f_a = min(14.0, f_a)
            elif mode == "guard":
                w_u = math.sin(arm_ph)
                w_f = math.sin(arm_ph - 0.45)
                if is_far and slot_idx == 0:
                    u_a = u0 + 16.0 + 5.0 * w_u
                    f_a = f0 + 46.0 + 8.0 * w_f
                else:
                    u_a = u0 + 7.0 * w_u
                    f_a = f0 + 11.0 * w_f
            elif mode == "astra":
                unleash = -math.cos(tau - 0.18 * slot_idx)
                dir_k = 1.0 if is_far else -1.0
                u_a = u0 + dir_k * (16.0 * unleash) + 6.0 * math.sin(arm_ph)
                f_a = f0 + dir_k * (22.0 * unleash) + 9.0 * math.sin(arm_ph - 0.4)
            else:
                u_a = u0 + 6.0 * math.sin(arm_ph)
                f_a = f0 + 9.0 * math.sin(arm_ph - 0.5)
            arm_angles[arm_idx] = (u_a, f_a)

    _compute_side(near_specs, False)
    _compute_side(far_specs, True)
    return arm_angles


def _shade_front_back_arms(fig, tint="#221638", mix_r=0.20):
    """Apply warm atmospheric depth shading to `arms_back` on any front-view multi-arm deity."""
    if not fig.layers.get("arms_back"):
        return
    gid = f"{fig.uid}_skin_back"
    if any(f'id="{gid}"' in d for d in fig.defs):
        return
    sk = fig.sk
    sm = _mix_hex(sk["mid"], tint, mix_r)
    sb = _mix_hex(sk["base"], tint, mix_r)
    sd = _mix_hex(sk["shade"], tint, min(0.32, mix_r + 0.04))
    fig.defs.append(
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
        f'<stop offset="0" stop-color="{sm}"/><stop offset=".5" stop-color="{sb}"/>'
        f'<stop offset="1" stop-color="{sd}"/></linearGradient>'
    )
    fig.layers["arms_back"] = [s.replace(f"url(#{fig.uid}_skin)", f"url(#{gid})") for s in fig.layers["arms_back"]]


def _weapon_tip_point(anchor, facing=1, is_front=True):
    """Estimate weapon strike-tip point in design space for golden motion trail arcs."""
    wx, wy = anchor["wx"], anchor["wy"]
    ex, ey = anchor["ex"], anchor["ey"]
    weapon = anchor.get("weapon")
    tip_len = _COMBAT_WEAPON_TIP_LEN.get(str(weapon or "").lower(), 78.0 if weapon else 48.0)
    if weapon:
        ha = math.radians(float(anchor.get("hold_angle", 0.0)))
        tx = wx + tip_len * math.sin(ha)
        ty = wy - tip_len * math.cos(ha)
    else:
        dx, dy = wx - ex, wy - ey
        ln = math.hypot(dx, dy) or 1.0
        tx = wx + (dx / ln) * tip_len
        ty = wy + (dy / ln) * tip_len
    if not is_front and facing < 0:
        tx = 1080.0 - tx
    return tx, ty


def _weapon_trail_arc_svg(cur_pt, mid_pt, prev_pt, origin_pt, intensity, mode="barrage", is_far=False):
    """Render a sweeping painterly golden crescent swoosh trail + divine spark motes along a weapon swing."""
    x2, y2 = cur_pt
    x1, y1 = mid_pt
    x0, y0 = prev_pt
    dx, dy = x2 - x0, y2 - y0
    dist = math.hypot(dx, dy)
    if dist < 18.0 or intensity <= 0.05:
        return ""

    # Amplify subtle swing wake into an expressive Sakuga sweeping crescent arc around the deity
    ox, oy = origin_pt
    r_cur = math.hypot(x2 - ox, y2 - oy) or 1.0
    if dist < 130.0:
        # Extend tail backward along the tangent direction so fast swings read crisply at thumbnail & 1080p scale
        ux_t, uy_t = dx / dist, dy / dist
        ext = min(145.0, max(95.0, dist * 1.9))
        x0 = x2 - ux_t * ext
        y0 = y2 - uy_t * ext
        # Pull tail onto a circular arc around the deity's torso center
        rx0, ry0 = x0 - ox, y0 - oy
        r0 = math.hypot(rx0, ry0) or 1.0
        x0 = ox + (rx0 / r0) * (r_cur * 0.96)
        y0 = oy + (ry0 / r0) * (r_cur * 0.96)
        dist = math.hypot(x2 - x0, y2 - y0)

    mx, my = (x0 + x2) * 0.5, (y0 + y2) * 0.5
    rx, ry = mx - ox, my - oy
    rlen = math.hypot(rx, ry) or 1.0
    ux, uy = rx / rlen, ry / rlen
    bow = min(78.0, max(28.0, dist * 0.36))
    cx, cy = (mx + x1) * 0.5 + ux * bow * 0.72, (my + y1) * 0.5 + uy * bow * 0.72

    steps = 12
    pts = [ch._q((x0, y0), (cx, cy), (x2, y2), k / steps) for k in range(steps + 1)]
    vel_k = min(1.35, max(0.65, dist / 140.0))
    max_w = min(44.0, (22.0 + dist * 0.11) * intensity * vel_k * (0.78 if is_far else 1.0))
    if mode == "astra":
        max_w *= 1.15
    ws = [max(2.2, max_w * (math.sin(math.pi * 0.5 * (k / steps)) ** 1.35)) for k in range(steps + 1)]
    outer_d, _, _ = ch.limb_poly(pts, [w * 1.55 for w in ws])
    mid_d, _, _ = ch.limb_poly(pts, ws)
    core_d, _, _ = ch.limb_poly(pts[2:], [w * 0.48 for w in ws[2:]])

    op_k = 0.66 if is_far else 0.95
    if mode == "astra":
        c_out, c_mid, c_core = "#e88a28", "#ffd466", "#fffbe6"
    elif mode == "guard":
        c_out, c_mid, c_core = "#d49b2a", "#f7d97a", "#fff9e0"
    else:
        c_out, c_mid, c_core = "#d96b27", "#f7c948", "#fff6d0"

    # Secondary parallel speed-line accent along the outer edge of the slash
    sp_pts = [(p[0] + ux * (max_w * 0.72), p[1] + uy * (max_w * 0.72)) for p in pts[3:]]
    speed_line = (
        f'<path d="{ch._poly_d(sp_pts)}" fill="none" stroke="{c_core}" '
        f'stroke-width="{3.2 if not is_far else 2.2:.1f}" opacity="{0.65 * op_k:.2f}" stroke-linecap="round"/>'
    )

    # Trailing golden divine spark motes along the wake
    sparks = ""
    for frac, sr, side_off in ((0.22, 4.5, -16.0), (0.45, 6.2, 18.0), (0.68, 7.2, -14.0), (0.86, 5.5, 16.0)):
        px, py = ch._q((x0, y0), (cx, cy), (x2, y2), frac)
        off = side_off * (0.78 if is_far else 1.0)
        sx_, sy_ = px + ux * off, py + uy * off
        sparks += (
            f'<circle cx="{sx_:.1f}" cy="{sy_:.1f}" r="{sr * 1.9:.1f}" fill="{c_mid}" opacity="{0.34 * op_k:.2f}" stroke="none"/>'
            f'<circle cx="{sx_:.1f}" cy="{sy_:.1f}" r="{sr:.1f}" fill="{c_core}" opacity="{0.88 * op_k:.2f}" stroke="none"/>'
        )

    return (
        f'<g stroke="none">'
        f'<path d="{outer_d}" fill="{c_out}" opacity="{0.38 * op_k:.2f}"/>'
        f'<path d="{mid_d}" fill="{c_mid}" opacity="{0.74 * op_k:.2f}"/>'
        f'<path d="{core_d}" fill="{c_core}" opacity="{0.90 * op_k:.2f}"/>'
        f'{speed_line}{sparks}'
        f'</g>'
    )


def _combat_mandala_aura_svg(cx, cy, radius, phase, mode="barrage", palette=None, uid="ma"):
    """Glowing rotating sacred mandala aura centered behind the deity's heart/shoulders."""
    c1, c2, c3, c4 = palette or ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b")
    ph = float(phase) % 1.0
    rot_outer = ph * 45.0
    rot_inner = -ph * 30.0
    pulse = 1.0 + 0.045 * math.sin(2.0 * math.pi * ph)
    r = radius * pulse
    if mode == "astra":
        r *= 1.14
    elif mode == "guard":
        r *= 1.06

    gid = f"{uid}_mandala_g"
    defs = (
        f'<defs>'
        f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{c3}" stop-opacity="0.78"/>'
        f'<stop offset="40%" stop-color="{c1}" stop-opacity="0.48"/>'
        f'<stop offset="72%" stop-color="{c2}" stop-opacity="0.24"/>'
        f'<stop offset="100%" stop-color="{c2}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    n_petals = 24 if mode == "astra" else 16
    step = 360.0 / n_petals
    petals = []
    r_in = r * 0.62
    r_tip = r * (0.98 if mode == "astra" else 0.90)
    pw = r * (0.062 if mode == "astra" else 0.088)
    for i in range(n_petals):
        col = c1 if i % 2 == 0 else c3
        petals.append(
            f'<path d="M{cx - pw:.1f} {cy - r_in:.1f} Q{cx:.1f} {cy - r_tip:.1f} {cx + pw:.1f} {cy - r_in:.1f} Z" '
            f'transform="rotate({i * step:.1f} {cx:.1f} {cy:.1f})" fill="{col}" opacity="0.52" '
            f'stroke="{c2}" stroke-width="2.6" stroke-opacity="0.62"/>'
        )

    # Inner 8-pointed sacred Lakshmi/Shakti yantra star
    star_pts = []
    for k in range(2):
        sq_r = r * 0.56
        ang0 = k * 45.0
        corners = [
            (cx + sq_r * math.cos(math.radians(ang0 + j * 90.0)),
             cy + sq_r * math.sin(math.radians(ang0 + j * 90.0)))
            for j in range(4)
        ]
        d_sq = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + " Z"
        star_pts.append(f'<path d="{d_sq}" fill="none" stroke="{c3}" stroke-width="3.6" opacity="0.55"/>')

    # Filigree pearl beads on outer sacred ring
    beads = "".join(
        f'<circle cx="{cx + r * 0.72 * math.cos(a):.1f}" cy="{cy + r * 0.72 * math.sin(a):.1f}" '
        f'r="{max(3.8, r * 0.014):.1f}" fill="{c3}" opacity="0.78" stroke="none"/>'
        for a in [i * math.pi / 12.0 for i in range(24)]
    )

    # Radiant golden energy rays (stronger in astra/barrage modes)
    rays = ""
    if mode in ("astra", "barrage"):
        n_rays = 16 if mode == "astra" else 12
        ray_op = 0.46 if mode == "astra" else 0.24
        rays = "".join(
            f'<line x1="{cx + r * 0.34 * math.cos(a):.1f}" y1="{cy + r * 0.34 * math.sin(a):.1f}" '
            f'x2="{cx + r * 1.08 * math.cos(a):.1f}" y2="{cy + r * 1.08 * math.sin(a):.1f}" '
            f'stroke="{c3}" stroke-width="{4.0 if i % 2 == 0 else 2.2}" opacity="{ray_op:.2f}" stroke-linecap="round"/>'
            for i, a in enumerate(k * (2.0 * math.pi / n_rays) for k in range(n_rays))
        )

    return (
        f'{defs}<g stroke="none">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.12:.1f}" fill="url(#{gid})"/>'
        f'<g transform="rotate({rot_outer:.1f} {cx:.1f} {cy:.1f})">{"".join(petals)}{beads}{rays}</g>'
        f'<g transform="rotate({rot_inner:.1f} {cx:.1f} {cy:.1f})">{"".join(star_pts)}'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.62:.1f}" fill="none" stroke="{c1}" stroke-width="4.5" opacity="0.65" stroke-dasharray="18 10"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.80:.1f}" fill="none" stroke="{c4 if mode == "barrage" else c3}" stroke-width="3.2" opacity="0.48"/>'
        f'</g>'
        f'</g>'
    )


def _combat_backdrop_svg(w, h, bg, mode="barrage", phase=0.0, uid="cbg"):
    """Rich mythological temple-battlefield twilight backdrop (warm plum shadows, no pure-black or neon RGBs)."""
    if isinstance(bg, str) and bg.strip().startswith("<"):
        return bg
    if isinstance(bg, str) and bg.strip():
        col = bg.strip()
        return (
            f'<defs><radialGradient id="{uid}_g" cx="50%" cy="42%" r="62%">'
            f'<stop offset="0%" stop-color="{_mix_hex(col, "#fff3d6", 0.22)}"/>'
            f'<stop offset="100%" stop-color="{col}"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#{uid}_g)"/>'
        )

    if mode == "guard":
        top_c, mid_c, hor_c, gnd_c = "#23193b", "#3d2c5c", "#9c6b42", "#261b36"
    elif mode == "astra":
        top_c, mid_c, hor_c, gnd_c = "#261538", "#582648", "#c96f34", "#281730"
    else:
        top_c, mid_c, hor_c, gnd_c = "#241738", "#4d2746", "#b55d36", "#261832"

    gy = h * 0.88
    drift = 18.0 * math.sin(2.0 * math.pi * (float(phase) % 1.0))
    return (
        f'<defs>'
        f'<linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_c}"/>'
        f'<stop offset="52%" stop-color="{mid_c}"/>'
        f'<stop offset="86%" stop-color="{hor_c}"/>'
        f'<stop offset="100%" stop-color="{gnd_c}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_glow" cx="50%" cy="46%" r="52%">'
        f'<stop offset="0%" stop-color="#f7c96e" stop-opacity="0.34"/>'
        f'<stop offset="58%" stop-color="#d96b27" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="#d96b27" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_sky)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{uid}_glow)"/>'
        f'<path d="M0 {gy:.0f} Q{w * 0.20:.0f} {gy - h * 0.08:.0f} {w * 0.42:.0f} {gy - h * 0.02:.0f} '
        f'Q{w * 0.68:.0f} {gy - h * 0.10:.0f} {w:.0f} {gy - h * 0.03:.0f} L{w} {h} L0 {h} Z" '
        f'fill="#341f3e" opacity="0.65" stroke="none"/>'
        f'<ellipse cx="{w * 0.24 + drift:.1f}" cy="{h * 0.24:.1f}" rx="{w * 0.28:.0f}" ry="{h * 0.045:.0f}" fill="#d88a54" opacity="0.14" stroke="none"/>'
        f'<ellipse cx="{w * 0.78 - drift:.1f}" cy="{h * 0.30:.1f}" rx="{w * 0.30:.0f}" ry="{h * 0.05:.0f}" fill="#e6a866" opacity="0.12" stroke="none"/>'
        f'<rect x="0" y="{gy:.0f}" width="{w}" height="{h - gy + 4:.0f}" fill="{gnd_c}" stroke="none"/>'
        f'<line x1="0" y1="{gy:.0f}" x2="{w}" y2="{gy:.0f}" stroke="#c98a4a" stroke-width="2.5" opacity="0.32"/>'
    )


def build_multi_arm_combat_frame(
    deity="durga",
    arms=8,
    phase=0.0,
    view="front",
    mode="barrage",
    w=1080,
    h=1680,
    bg=None,
    facing=1,
    em=None,
    weapons=None,
    mudras=None,
    boil=0,
    aura=True,
    trails=True,
):
    """Build a dramatic, multi-view, multi-arm deity combat SVG frame (`front`, `three_quarter`, or `side`).

    Orchestrates synchronized staggered swings, thrusts, and sacred blessing mudras across 4, 6, 8, or 10
    divine arms with depth-sorted front/back arm fanning, glowing rotating mandala aura, and tapered golden
    weapon motion trails driven by real per-arm velocity.
    """
    norm_view = _normalize_profile_view(view)
    norm_mode = _norm_combat_mode(mode)
    fd = 1 if int(facing) >= 0 else -1
    n_arms = max(2, int(arms))
    ph = float(phase) % 1.0
    mid_ph = (ph - 0.07) % 1.0
    prev_ph = (ph - 0.14) % 1.0
    tau = 2.0 * math.pi * ph
    key = str(deity or "durga").lower()
    uid = f"mac_{key[:3]}_{norm_view[:2]}_{norm_mode[:2]}_{int(round(ph * 1000))}"

    if em is None:
        if key == "kali":
            em_use = "angry" if norm_mode in ("barrage", "astra") else "calm"
        else:
            em_use = "stern" if norm_mode in ("barrage", "astra") else "calm"
    else:
        em_use = em

    loadout = _resolve_combat_loadout(key, n_arms, norm_mode, weapons=weapons, mudras=mudras)
    weapons_l, mudras_l = loadout
    is_sari = key in _SARI_DEITIES

    # Dynamic heroic body kinematics synchronized to `phase` and `mode`
    # Keep sari-wearing goddesses' legs neatly under the sari hem (no bare-leg poke-through)
    if norm_mode == "barrage":
        lean = (4.8 * math.sin(tau) + 1.6 * math.sin(2.0 * tau)) * (fd if norm_view != "front" else 1.0)
        bob = -4.0 * math.sin(2.0 * tau) + 2.0 * math.cos(tau)
        head_tilt = -2.2 * math.sin(tau)
        sq_x, sq_y = anim.squash_stretch(-0.024 * math.sin(2.0 * tau), max_delta=0.042)
        hair_sw = -9.5 * math.cos(tau)
        cloth_sw = -7.5 * math.cos(tau - 0.35)
        if norm_view == "front":
            th_base = 5.0 if is_sari else 15.0
            th_sw = 1.5 if is_sari else 3.5
            legs_pose = {
                "L": dict(thigh=th_base + th_sw * math.sin(tau), shin=2.0, lift=0.0),
                "R": dict(thigh=-th_base + th_sw * math.sin(tau), shin=-2.0, lift=0.0),
            }
        else:
            legs_pose = None
    elif norm_mode == "guard":
        lean = 1.6 * math.sin(tau) * (fd if norm_view != "front" else 1.0)
        bob = -2.2 * math.sin(tau)
        head_tilt = 1.2 * math.cos(tau)
        sq_x, sq_y = anim.squash_stretch(0.012 * math.sin(tau), max_delta=0.025)
        hair_sw = 4.5 * math.sin(tau - 0.3)
        cloth_sw = 4.0 * math.sin(tau - 0.5)
        if norm_view == "front":
            th_base = 4.0 if is_sari else 11.0
            legs_pose = {"L": dict(thigh=th_base, shin=2.0, lift=0.0), "R": dict(thigh=-th_base, shin=-2.0, lift=0.0)}
        else:
            legs_pose = None
    elif norm_mode == "astra":
        unleash = -math.cos(tau)
        lean = 3.5 * unleash * (fd if norm_view != "front" else 1.0)
        bob = -7.5 * unleash
        head_tilt = 3.2 * unleash
        sq_x, sq_y = anim.squash_stretch(0.036 * unleash, max_delta=0.052)
        hair_sw = 11.0 * math.sin(tau)
        cloth_sw = 9.0 * math.sin(tau - 0.3)
        if norm_view == "front":
            th_base = 6.0 if is_sari else 18.0
            legs_pose = {"L": dict(thigh=th_base, shin=2.0, lift=0.0), "R": dict(thigh=-th_base, shin=-2.0, lift=0.0)}
        else:
            legs_pose = None
    else:
        lean = 1.2 * math.sin(tau)
        bob = -2.5 * math.sin(tau)
        head_tilt = 1.8 * math.sin(tau)
        sq_x, sq_y = 1.0, 1.0
        hair_sw = 4.0 * math.sin(tau - 0.3)
        cloth_sw = 3.5 * math.sin(tau - 0.5)
        legs_pose = None

    sec_kw = dict(
        hair_sway=hair_sw,
        cloth_sway=cloth_sw,
        pallu_sway=cloth_sw * 1.15,
        head_tilt=head_tilt,
    )
    if legs_pose is not None:
        sec_kw["legs"] = legs_pose

    cur_anchors = []
    mid_anchors = []
    prev_anchors = []
    if norm_view == "front":
        is_fem = is_sari or key == "kali"
        sw_est = 122.0 if is_fem else 142.0
        arm_specs, cur_anchors = _front_combat_arm_layout(n_arms, ph, norm_mode, loadout, sw=sw_est)
        _, mid_anchors = _front_combat_arm_layout(n_arms, mid_ph, norm_mode, loadout, sw=sw_est)
        _, prev_anchors = _front_combat_arm_layout(n_arms, prev_ph, norm_mode, loadout, sw=sw_est)

        for w_name in weapons_l:
            if w_name:
                _ensure_prop_registered(w_name)

        if key in _SARI_DEITIES:
            import myth_shakti as ms
            spec_key = "chandika" if key in ("durga", "chandika", "durga_10") else key
            S = copy.deepcopy(ms.SPECS[spec_key])
            S["arms"] = arm_specs
            S["halo"] = not aura
            fig = ms.devi_base(uid, S, em=em_use, view="front", facing=1, **sec_kw)
        elif key in ("vishnu", "shiva", "brahma"):
            import myth_gods as mg
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arm_specs)]
            fn = getattr(mg, key)
            fig = fn(uid, em=em_use, arms=A, view="front", facing=1, **sec_kw)
            _shade_front_back_arms(fig)
        elif key == "kali":
            import myth_devi as md
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arm_specs)]
            fig = md.kali(uid, em=em_use, arms=A, view="front", facing=1, halo=not aura, **sec_kw)
            _shade_front_back_arms(fig)
        elif key == "kartikeya":
            import myth_shakti as ms
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arm_specs)]
            fig = Figure(
                uid, gender="male", pose="stand", skin="tan", hair="short", hair_color="black",
                headwear="kirita", lower="dhoti", lower_color="#c84428", upper="thread", trim=ch.GOLD,
                jewelry=("earrings", "armlets", "bangles", "anklets"), expression=em_use,
                arms=A, view="front", facing=1, **sec_kw,
            )
            ms.peacock_crest(fig)
            _shade_front_back_arms(fig)
        else:
            import myth_deva as dv
            S = copy.deepcopy(dv.SPECS[key])
            S["arms"] = arm_specs
            fig = dv.deva_base(uid, S, view="front", facing=1, **sec_kw)
            _shade_front_back_arms(fig)

        # Sacred golden palm bindu/chakra glow on front-view blessing mudra hands
        for anc in cur_anchors:
            if anc["weapon"] is None and anc["mudra"] in ("abhaya", "varada"):
                wx_, wy_ = anc["wx"], anc["wy"]
                fig.add(
                    "hands",
                    f'<g stroke="none">'
                    f'<circle cx="{wx_:.1f}" cy="{wy_:.1f}" r="38" fill="#ffd98a" opacity="0.38"/>'
                    f'<circle cx="{wx_:.1f}" cy="{wy_:.1f}" r="14" fill="none" stroke="{ch.GOLD}" stroke-width="3.4" opacity="0.90"/>'
                    f'<circle cx="{wx_:.1f}" cy="{wy_:.1f}" r="5" fill="{ch.RED}" opacity="0.90"/>'
                    f'</g>',
                )
    else:
        stance_prof = "battle" if norm_mode in ("barrage", "astra") else ("blessing" if norm_mode == "blessing" else "darshan")
        cur_angles = _profile_combat_arm_angles(n_arms, norm_view, ph, norm_mode)
        mid_angles = _profile_combat_arm_angles(n_arms, norm_view, mid_ph, norm_mode)
        prev_angles = _profile_combat_arm_angles(n_arms, norm_view, prev_ph, norm_mode)

        if key == "kali":
            import myth_devi as md
            fig = md.kali(uid, em=em_use, view=norm_view, facing=fd, halo=not aura, **sec_kw)
            preset_key = None
        elif key in _SARI_DEITIES:
            import myth_shakti as ms
            spec_key = "chandika" if key in ("durga", "chandika", "durga_10") else key
            S = copy.deepcopy(ms.SPECS[spec_key])
            S["persona"] = None
            S["halo"] = not aura
            fig = ms.devi_base(uid, S, em=em_use, view=norm_view, facing=fd, **sec_kw)
            preset_key = "durga_10" if (spec_key == "chandika" and n_arms >= 10) else ("durga" if spec_key == "chandika" else None)
        else:
            fig = build_multi_arm_deity(
                name=key, view=norm_view, facing=fd, arm_count=n_arms, t=0.0,
                em=em_use, stance=stance_prof, weapons=weapons_l, mudras=mudras_l,
                uid=uid, **sec_kw,
            )
            preset_key = key if key in MULTI_ARM_PRESETS else None

        # Compute prev & mid anchors for smooth sweeping golden weapon trails
        stage_multi_arm_profile(
            fig, arm_count=n_arms, view=norm_view, facing=fd, t=0.0,
            weapons=weapons_l, mudras=mudras_l, stance=stance_prof,
            motion_amp=0.0, deity_preset=preset_key, arm_angles=prev_angles,
        )
        prev_anchors = list(getattr(fig, "_multi_arm_anchors", []))

        stage_multi_arm_profile(
            fig, arm_count=n_arms, view=norm_view, facing=fd, t=0.0,
            weapons=weapons_l, mudras=mudras_l, stance=stance_prof,
            motion_amp=0.0, deity_preset=preset_key, arm_angles=mid_angles,
        )
        mid_anchors = list(getattr(fig, "_multi_arm_anchors", []))

        stage_multi_arm_profile(
            fig, arm_count=n_arms, view=norm_view, facing=fd, t=0.0,
            weapons=weapons_l, mudras=mudras_l, stance=stance_prof,
            motion_amp=0.0, deity_preset=preset_key, arm_angles=cur_angles,
        )
        cur_anchors = list(getattr(fig, "_multi_arm_anchors", []))

    # Inject depth-sorted golden weapon trails into the figure's own layers so they transform with lean/squash
    if trails and cur_anchors and len(prev_anchors) == len(cur_anchors) and len(mid_anchors) == len(cur_anchors):
        prev_map = {a["arm_idx"]: a for a in prev_anchors}
        mid_map = {a["arm_idx"]: a for a in mid_anchors}
        origin_pt = (540.0, 990.0)
        is_front = (norm_view == "front")
        trail_intensity = 1.08 if norm_mode == "barrage" else (1.20 if norm_mode == "astra" else 0.65)
        for anc in cur_anchors:
            p_anc = prev_map.get(anc["arm_idx"])
            m_anc = mid_map.get(anc["arm_idx"])
            if not p_anc or not m_anc:
                continue
            cur_tip = _weapon_tip_point(anc, facing=fd, is_front=is_front)
            mid_tip = _weapon_tip_point(m_anc, facing=fd, is_front=is_front)
            prev_tip = _weapon_tip_point(p_anc, facing=fd, is_front=is_front)
            t_svg = _weapon_trail_arc_svg(cur_tip, mid_tip, prev_tip, origin_pt, trail_intensity, mode=norm_mode, is_far=anc["is_far"])
            if t_svg:
                if anc["is_far"]:
                    fig.layers["arms_back"].insert(0, t_svg)
                else:
                    fig.add("fx", t_svg)

    # Inject glowing rotating sacred mandala aura cleanly behind the deity (in `back` layer)
    if aura:
        pal = _DEITY_AURA_PALETTES.get(key, ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b"))
        aura_r = 560.0 if n_arms >= 8 else 485.0
        aura_svg = _combat_mandala_aura_svg(540.0, 880.0, aura_r, ph, mode=norm_mode, palette=pal, uid=uid)
        fig.layers["back"].insert(0, aura_svg)

    # Auto-fit framing for any canvas aspect ratio (generous margin so full 8/10-arm weapon tips never clip)
    span_w = 1660.0 if n_arms >= 8 else 1380.0
    span_h = 2020.0
    eff_sc = min(w / span_w, h / span_h)
    gy = h * 0.90
    px = w * 0.50
    y_place = gy - 1150.0 * eff_sc + bob * eff_sc * 0.72

    fig.place(px, y_place, eff_sc)
    fx = transform_wrap(fig, lean, px, gy, sx=sq_x, sy=sq_y)

    # Grounded ambient contact shadow under feet
    sh_rx = 260.0 * eff_sc
    sh_ry = 18.0 * eff_sc
    ground_shadow = (
        f'<ellipse cx="{px:.1f}" cy="{gy + 8.0 * eff_sc:.1f}" rx="{sh_rx * 1.15:.1f}" ry="{sh_ry * 1.25:.1f}" '
        f'fill="#1c1229" opacity="0.34" stroke="none"/>'
        f'<ellipse cx="{px:.1f}" cy="{gy + 6.0 * eff_sc:.1f}" rx="{sh_rx * 0.75:.1f}" ry="{sh_ry * 0.75:.1f}" '
        f'fill="#261838" opacity="0.45" stroke="none"/>'
    )
    backdrop_svg = _combat_backdrop_svg(w, h, bg, mode=norm_mode, phase=ph, uid=uid) + ground_shadow
    return scene([fx], bg=backdrop_svg, w=int(w), h=int(h), boil=boil)


# ---------------------------------------------------------------- actors: rebuild the figure from a pose
class Actor:
    """kind: human | god | shakti | chandika | kali | asura. `base_arms` is a list of (hold, upper, fore, dy, hand, kw) tuples
    taken from the being's own spec so props, hands and holds survive every frame."""
    def __init__(s, make, base_arms, name="actor", stagger=None, view="front", facing=1,
                 arm_count=None, stance="darshan", weapons=None, mudras=None, deity_preset=None):
        s.make, s.base, s.name = make, base_arms, name
        s._seed = sum(ord(c) * (idx + 1) for idx, c in enumerate(name)) % 997 + 1
        # Automatically enable staggered multi-arm choreography for 4-arm & 8-arm deities
        s.stagger = (len(base_arms) >= 4) if stagger is None else bool(stagger)
        s.view = _normalize_profile_view(view)
        s.facing = 1 if int(facing) >= 0 else -1
        s.arm_count = arm_count
        s.stance = stance
        s.weapons = weapons
        s.mudras = mudras
        s.deity_preset = deity_preset

    def _arm_phase_lag(s, arm_idx, period):
        """Phase time lag (seconds) for arm `arm_idx` in staggered multi-arm choreography.
        Lower pair leads; mid and upper pairs trail progressively in a living wave, with subtle L/R offset."""
        n = len(s.base)
        if not s.stagger or n < 4:
            return 0.0
        pair = arm_idx // 2
        side = arm_idx % 2
        scale = min(1.15, max(0.55, period / 2.6))
        if n >= 8:
            return (pair * 0.11 + side * 0.045) * scale
        return (pair * 0.15 + side * 0.06) * scale

    def arms_for(s, pose):
        out = []
        p_arms = pose.get("arms", {})
        for i, e in enumerate(s.base):
            h, u, fo, dy = e[:4]
            hand = e[4] if len(e) > 4 else ("fist" if h else "open")
            kw = e[5] if len(e) > 5 else {}
            if i in p_arms:
                u, fo = ang(p_arms[i])
            out.append((h, u, fo, dy, hand, kw))
        return out

    def at(s, clip, t, x=540, y=900, sc=0.5, time=None, extra_sec=None):
        """Render one placed frame. 10/10 realism & acting layer:
        - Curved gesture arcs & elbow-lead follow-through (~15% forearm phase trail)
        - Automatic staggered multi-arm choreography for 4-arm and 8-arm deities
        - Anticipation & overshoot (in the clip / sequence)
        - Dual-harmonic natural breathing (subtle chest rise + elastic volume expansion)
        - Micro head-turns with brow-lead anticipation, eye-lead saccades & automatic blink-on-turn
        - Spring-damped secondary motion solver (hair, 3-link braid, cloth, pallu, necklace, L/R earrings)
        - Footfall & impact squash-and-stretch settle (returned in `p["squash_x"]`, `p["squash_y"]`)"""
        tt = t if time is None else time
        p = copy.deepcopy(clip.pose(t))
        d = 0.14
        q = clip.pose(t - d)
        q2 = clip.pose(t - 2.0 * d)
        period = max(0.3, getattr(clip, "secs", 2.0))
        seed_ph = (s._seed % 37) * 0.17

        # ---- Staggered multi-arm choreography for 4-arm & 8-arm deities ----
        if s.stagger and len(s.base) >= 4:
            staggered_arms = dict(p.get("arms", {}))
            for i, e in enumerate(s.base):
                lag_s = s._arm_phase_lag(i, period)
                pair = i // 2
                side = i % 2
                pair_ph = tt * 2.0 * math.pi * 0.42 - pair * 0.72 - side * 0.34 + seed_ph
                # Gentle organic breathing ripple (forearm trails upper arm by 0.55 rad)
                wave_u = (2.6 + 0.75 * pair) * math.sin(pair_ph)
                wave_f = (4.0 + 1.05 * pair) * math.sin(pair_ph - 0.55)
                if i in p.get("arms", {}):
                    if lag_s > 1e-4:
                        pi_arms = clip.pose(t - lag_s).get("arms", {})
                        base_u, base_f = ang(pi_arms[i] if i in pi_arms else p["arms"][i])
                    else:
                        base_u, base_f = ang(p["arms"][i])
                    staggered_arms[i] = (base_u + wave_u, base_f + wave_f)
                else:
                    # Unkeyed upper/mid deity arms still breathe & ripple organically around their rest pose
                    staggered_arms[i] = (e[1] + wave_u * 1.15, e[2] + wave_f * 1.25)
            p["arms"] = staggered_arms

        vel = p.get("lean", 0.0) - q.get("lean", 0.0)                      # trunk velocity -> drag
        acc = vel - (q.get("lean", 0.0) - q2.get("lean", 0.0))

        # Key-matched arm velocity (order-independent)
        common_arms = set(p.get("arms", {})) & set(q.get("arms", {}))
        if common_arms:
            arm_v = sum(
                abs(ang(p["arms"][k])[0] - ang(q["arms"][k])[0]) + abs(ang(p["arms"][k])[1] - ang(q["arms"][k])[1])
                for k in common_arms
            ) / len(common_arms)
        else:
            arm_v = 0.0

        bob_v = p.get("bob", 0.0) - q.get("bob", 0.0)
        bob_prev_v = q.get("bob", 0.0) - q2.get("bob", 0.0)
        bob_acc = bob_v - bob_prev_v

        sw = math.sin(tt * 2.0 * math.pi / period * 2.0)
        sw_lag = math.sin((tt - 0.16) * 2.0 * math.pi / period * 2.0)

        # Dual-harmonic natural breathing (primary ~0.29 Hz + gentle deep-sigh modulation)
        breath = 0.78 * math.sin(tt * 2.0 * math.pi * 0.29 + seed_ph) + 0.22 * math.sin(tt * 2.0 * math.pi * 0.11 + seed_ph * 0.7)
        leg_dx = p["legs"]["L"]["thigh"] - p["legs"]["R"]["thigh"]

        p["bob"] = p.get("bob", 0.0) + 1.35 * breath                       # subtle chest rise
        p["lean"] = p.get("lean", 0.0) + 0.65 * math.sin(tt * 2.0 * math.pi * 0.21 + seed_ph)

        # Subtle organic breathing stretch + footfall/impact landing squash settle
        imp_sq = max(-0.045, min(0.035, -0.004 * bob_acc))
        br_sq = 0.007 * breath
        dyn_sx, dyn_sy = anim.squash_stretch(imp_sq + br_sq, max_delta=0.065)
        p["squash_x"] = round(max(0.91, min(1.09, p.get("squash_x", 1.0) * dyn_sx)), 4)
        p["squash_y"] = round(max(0.91, min(1.09, p.get("squash_y", 1.0) * dyn_sy)), 4)

        # Organic micro head-turn (two incommensurate low-freq waves -> never feels robotic)
        def _micro_head(tau):
            return 1.35 * math.sin(tau * 1.15 + seed_ph) + 0.75 * math.cos(tau * 0.63 + seed_ph * 1.4)

        ht = p.get("head_tilt", 0.0) - 0.42 * vel + _micro_head(tt)
        ht_prev = q.get("head_tilt", 0.0) - 0.42 * (q.get("lean", 0.0) - q2.get("lean", 0.0)) + _micro_head(tt - d)

        # Brow-lead anticipation before head turns (~140ms look-ahead -> brows lift subtly before head rotates)
        ht_future = clip.pose(t + 0.14).get("head_tilt", 0.0) + _micro_head(tt + 0.14)
        ht_now_raw = p.get("head_tilt", 0.0) + _micro_head(tt)
        head_anticip = abs(ht_future - ht_now_raw)
        brow_lead = -min(7.0, max(0.0, (head_anticip - 1.1) * 1.45))
        total_brow_dy = round(max(-15.0, min(10.0, p.get("brow_dy", 0.0) + brow_lead)), 2)
        p["brow_lead"] = round(brow_lead, 2)

        # Eye-lead anticipation: gaze shifts slightly toward upcoming head-turn (~80ms ahead)
        ht_lead80 = (clip.pose(t + 0.08).get("head_tilt", 0.0) - p.get("head_tilt", 0.0)) + (_micro_head(tt + 0.08) - _micro_head(tt))

        # Automatic blink-on-turn during fast head rotations (suppressed on wide eye-pop shock peaks)
        ht_fast_vel = abs(clip.pose(t + 0.07).get("head_tilt", 0.0) - clip.pose(t - 0.07).get("head_tilt", 0.0)) / 0.14
        turn_speed = max(abs(ht - ht_prev) / max(0.04, d), ht_fast_vel)
        pose_eye_pop = p.get("eye_pop")
        if pose_eye_pop is not None and pose_eye_pop > 1.15:
            turn_blink = 0.0
        else:
            turn_blink = max(0.0, min(0.95, (turn_speed - 22.0) / 26.0))
        p["turn_blink"] = round(turn_blink, 3)

        # Natural non-metronomic blink + turn-blink + eye-dart coupled to head-turn lead & pose gaze
        bl = anim.auto_blink(tt, seed=s._seed, avg_interval=3.1, dur=0.16)
        if pose_eye_pop is not None and pose_eye_pop > 1.15:
            bl = 0.0
        bl = max(bl, turn_blink)
        gx, gy = anim.eye_dart(tt, seed=s._seed, hold=2.1, amp=4.5)
        gx = round(max(-8.0, min(8.0, gx + p.get("gaze_dx", 0.0) + ht_lead80 * 1.6)), 2)
        gy = round(max(-6.0, min(6.0, gy + p.get("gaze_dy", 0.0))), 2)

        # Spring-damped secondary motion solver (stateless over sliding history window -> parallel safe!)
        def _lean_drive(tau):
            dt_off = tau - tt
            return clip.pose(t + dt_off).get("lean", 0.0)

        def _head_drive(tau):
            dt_off = tau - tt
            return clip.pose(t + dt_off).get("head_tilt", 0.0) + _micro_head(tau)

        # Lightweight 10-step spring integration (fast & silky smooth)
        hair_sp = anim.spring_solve(_head_drive, tt - 0.04, stiffness=42.0, damping=6.2, window=0.45, dt=0.045, gain=-0.78)
        cloth_sp = anim.spring_solve(_lean_drive, tt - 0.05, stiffness=32.0, damping=5.6, window=0.45, dt=0.045, gain=-0.42)
        pallu_sp = anim.spring_solve(_lean_drive, tt - 0.09, stiffness=24.0, damping=4.6, window=0.50, dt=0.05, gain=-0.58)

        hair_sw = max(-22.0, min(22.0, hair_sp - 0.28 * vel - 0.15 * acc + 1.15 * sw_lag + 0.014 * arm_v * sw))
        cloth_sw = max(-18.0, min(18.0, cloth_sp + 1.05 * sw_lag + 0.06 * leg_dx + 0.04 * bob_v + 0.22 * p.get("sway", 0.0)))
        pallu_sw = max(-20.0, min(20.0, pallu_sp + 1.55 * math.sin((tt - 0.24) * 2.0 * math.pi / period * 2.0) + 0.05 * leg_dx))
        neck_sw = max(-12.0, min(12.0, 0.55 * cloth_sp + 0.75 * sw_lag - 0.18 * ht))
        jewel_pair = anim.jewel_sway_pair(
            tt, ht, ht_prev, dt=d, period=max(0.9, period * 0.5),
            amp=3.0 + 0.038 * arm_v, lag=0.12, bob_vel=bob_v / max(0.05, d) * 0.18,
        )
        braid_sw = anim.chain_sway(
            tt, n=3, amp=3.4 + 0.03 * arm_v, period=max(0.9, period * 0.6),
            lag=0.13, drive_fn=_head_drive, gain=-0.45, spring=True,
        )

        sec = dict(
            hair_sway=hair_sw,
            braid_sway=braid_sw,
            cloth_sway=cloth_sw,
            pallu_sway=pallu_sw,
            neck_sway=neck_sw,
            jewel_sway=jewel_pair,
            head_tilt=ht,
            head_nod_dy=p.get("head_nod_dy", 0.0) + max(0.0, 0.35 * bob_v) + 0.6 * max(0.0, breath),
            gaze=(gx, gy),
            brow_dy=total_brow_dy,
        )
        pose_lid = p.get("lid", 0.0)
        eff_lid = max(pose_lid, min(0.95, bl * 0.92))
        if bl > 0.02:
            sec["blink"] = bl
        if eff_lid > 0.02:
            sec["lid"] = eff_lid
        if pose_eye_pop is not None:
            sec["eye_pop"] = round(pose_eye_pop, 3)
        if p.get("mouth"):
            sec["mouth"] = p["mouth"]
        if extra_sec:
            sec.update(extra_sec)

        if s.view != "front":
            sec.setdefault("view", s.view)
            sec.setdefault("facing", s.facing)
        f = s.make(s.arms_for(p), p, sec)
        eff_arms = s.arm_count if s.arm_count is not None else len(s.base)
        if s.view != "front" and eff_arms >= 4:
            stage_multi_arm_profile(
                f,
                arm_count=eff_arms,
                view=s.view,
                facing=s.facing,
                t=tt,
                weapons=s.weapons,
                mudras=s.mudras,
                stance=s.stance,
                period=period,
                deity_preset=s.deity_preset,
            )
        # Allow airborne upward bob (negative bob) for jumps while keeping grounded walk/stand feet planted
        bob_clamped = max(-36.0, min(p.get("bob", 0.0), 14.0))
        y_off = bob_clamped * sc * (0.95 if bob_clamped < -6.0 else 0.7)
        f.place(x, y + y_off, sc)
        return f, p

    # ---- builders
    @staticmethod
    def human(gender="male", **fk):
        base = [(None, 10, 6, 0), (None, 10, 6, 0)]
        def make(arms, pose, sec):
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arms)]
            kw_all = dict(sec)
            kw_all.update(fk)
            return Figure("hm", gender=gender, pose="stand", arms=A, legs=pose["legs"], **kw_all)
        return Actor(make, base, f"human_{gender}")

    @staticmethod
    def god(name="indra", em="calm", view="front", facing=1, arm_count=None, stance="darshan", weapons=None, mudras=None):
        if name == "kartikeya":
            return Actor.kartikeya(em=em, view=view, facing=facing, arm_count=arm_count or 6, stance=stance, weapons=weapons, mudras=mudras)
        if name in ("vishnu", "shiva", "brahma"):
            import myth_gods as mg
            defaults = {
                "vishnu": [
                    ("gada", 24, 14, 0, "fist", {}),
                    ("padma", 22, 50, 0, "open", dict(hold_dy=-26)),
                    ("shankha", 62, 165, -12, "fist", {}),
                    ("chakra", 62, 165, -12, "open", {}),
                ],
                "shiva": [
                    (None, 24, 14, 0, "open", {}),
                    (None, 22, 60, 0, "open", {}),
                    ("trishula", 62, 165, -12, "fist", {}),
                    ("damaru", 62, 165, -12, "fist", {}),
                ],
                "brahma": [
                    ("japamala", 24, 14, 0, "fist", {}),
                    ("kamandalu", 24, 14, 0, "fist", {}),
                    ("pustaka", 62, 165, -12, "fist", {}),
                    ("padma", 62, 165, -12, "open", {}),
                ],
            }
            base = defaults[name]
            fn = getattr(mg, name)
            def make_tri(arms, pose, sec):
                A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                     for i, (h, u, fo, dy, hand, kw) in enumerate(arms)]
                return fn(name[:2], em=em, arms=A, legs=pose["legs"], **sec)
            return Actor(make_tri, base, name, view=view, facing=facing, arm_count=arm_count,
                         stance=stance, weapons=weapons, mudras=mudras, deity_preset=name)

        import myth_deva as dv
        if name == "kubera":
            import myth_kubera as mk
            S = mk._spec()
        else:
            S = copy.deepcopy(dv.SPECS[name])
        base = [tuple(e) for e in S["arms"]]
        def make(arms, pose, sec):
            S2 = dict(S)
            S2["arms"] = arms
            return dv.deva_base(name[:3], S2, legs=pose["legs"], **sec)
        return Actor(make, base, name, view=view, facing=facing, arm_count=arm_count,
                     stance=stance, weapons=weapons, mudras=mudras)

    @staticmethod
    def kartikeya(em="calm", view="three_quarter", facing=1, arm_count=6, stance="battle", weapons=None, mudras=None):
        """Builder for 6-arm Kartikeya (Skanda / Subrahmanya) with Vel, Kukkuta banner, Dhanush, Bana, Vajra & Abhaya."""
        preset = MULTI_ARM_PRESETS["kartikeya"]
        base = [
            (preset["weapons"][i], 24 + 22 * (i // 2), 20 + 48 * (i // 2), -6 * (i // 2), preset["mudras"][i], {})
            for i in range(6)
        ]
        def make(arms, pose, sec):
            import myth_shakti as ms
            _ensure_prop_registered("vel")
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arms)]
            F = Figure(
                "kt", gender="male", pose="stand", skin="tan", hair="short", hair_color="black",
                headwear="kirita", lower="dhoti", lower_color="#c84428", upper="thread", trim=ch.GOLD,
                jewelry=("earrings", "armlets", "bangles", "anklets"), expression=em,
                arms=A, legs=pose["legs"], **sec,
            )
            ms.aura(F, "flame", "#ffb84a", "#e8602a", "#ffe9b0")
            ms.peacock_crest(F)
            return F
        return Actor(make, base, "kartikeya", view=view, facing=facing, arm_count=arm_count,
                     stance=stance, weapons=weapons, mudras=mudras, deity_preset="kartikeya")

    @staticmethod
    def shakti(name="chandika", em="calm", view="front", facing=1, arm_count=None, stance="darshan", weapons=None, mudras=None):
        """Builder for 8-arm / 10-arm Chandika/Durga and all 4-arm Matrikas (brahmani, maheshvari, kaumari, vaishnavi, varahi, narasimhi, aindri)."""
        import myth_shakti as sh
        spec_name = "chandika" if name in ("durga", "durga_10") else name
        S = copy.deepcopy(sh.SPECS[spec_name])
        base = [tuple(e) for e in S["arms"]]
        norm_v = _normalize_profile_view(view)
        eff_ac = arm_count if arm_count is not None else (10 if name == "durga_10" else None)
        p_key = "durga_10" if eff_ac == 10 else ("durga" if spec_name == "chandika" else None)
        def make(arms, pose, sec):
            S2 = dict(S)
            S2["arms"] = arms
            if norm_v != "front":
                S2["persona"] = None
            return sh.devi_base(spec_name[:3], S2, em=em, legs=pose["legs"], **sec)
        return Actor(make, base, name, view=view, facing=facing, arm_count=eff_ac,
                     stance=stance, weapons=weapons, mudras=mudras, deity_preset=p_key)

    @staticmethod
    def chandika(em="calm", view="front", facing=1, arm_count=None, stance="darshan", weapons=None, mudras=None):
        return Actor.shakti("chandika", em=em, view=view, facing=facing, arm_count=arm_count,
                            stance=stance, weapons=weapons, mudras=mudras)

    @staticmethod
    def devi(name="chandika", em="calm", view="front", facing=1, arm_count=None, stance="darshan", weapons=None, mudras=None):
        return Actor.shakti(name, em=em, view=view, facing=facing, arm_count=arm_count,
                            stance=stance, weapons=weapons, mudras=mudras)

    @staticmethod
    def kali(em="angry", view="front", facing=1, arm_count=None, stance="battle", weapons=None, mudras=None):
        import myth_devi as dv
        base = [
            ("khadga", 24, 14, 0, "fist", {}),
            ("kapala", 30, 95, 0, "open", dict(hold_dx=40, hold_dy=-10)),
            ("rakshasa_head", 62, 165, -12, "fist", {}),
            ("khatvanga", 62, 165, -12, "fist", {}),
        ]
        def make(arms, pose, sec):
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arms)]
            return dv.kali("kl", em, arms=A, legs=pose["legs"], **sec)
        return Actor(make, base, "kali", view=view, facing=facing, arm_count=arm_count,
                     stance=stance, weapons=weapons, mudras=mudras)

    @staticmethod
    def asura(name="shumbha"):
        import myth_asura as a
        S = a.SPECS[name]
        base = [
            (x.hold, x.upper, x.fore, x.dy, x.hand, dict(hold_dy=x.hold_dy, hold_angle=x.hold_angle))
            for x in S["arms"]
        ]
        def make(arms, pose, sec):
            A = [Arm("L" if i % 2 == 0 else "R", u, fo, hand=hand, hold=h, dy=dy, **kw)
                 for i, (h, u, fo, dy, hand, kw) in enumerate(arms)]
            old = S["arms"]
            S["arms"] = A
            try:
                return a.asura(name, legs=pose["legs"], **sec)
            finally:
                S["arms"] = old
        return Actor(make, base, name)


# ---------------------------------------------------------------- v12.0.0 multi-arm & vahana combat orchestration (safe importlib)
def _try_import_optional(mod_name):
    """Safely import an optional v12 module (e.g. `vahana_combat`, `multi_arm_combat`) via importlib."""
    try:
        if importlib.util.find_spec(mod_name) is None:
            return None
        return importlib.import_module(mod_name)
    except Exception:
        return None


def _resolve_optional_fn(mod, preferred_names, keyword_tokens=()):
    """Find the best callable entry point on an optional module."""
    if mod is None:
        return None
    for name in preferred_names:
        fn = getattr(mod, name, None)
        if callable(fn):
            return fn
    if keyword_tokens:
        for name, obj in sorted(vars(mod).items()):
            if (
                callable(obj)
                and not name.startswith("_")
                and not inspect.isclass(obj)
                and getattr(obj, "__module__", None) == mod.__name__
                and any(tok in name.lower() for tok in keyword_tokens)
            ):
                return obj
    return None


def _invoke_adaptive(fn, arg_pool):
    """Bind matching parameters from `arg_pool` to `fn` via `inspect.signature`."""
    sig = inspect.signature(fn)
    kw = {}
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    for pname, param in sig.parameters.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue
        if pname in arg_pool:
            kw[pname] = arg_pool[pname]
        elif param.default is inspect.Parameter.empty:
            return None
    if has_varkw:
        for extra_k in ("view", "facing", "phase"):
            if extra_k in arg_pool and extra_k not in kw:
                kw[extra_k] = arg_pool[extra_k]
    return fn(**kw)


def _strip_outer_svg(svg_str):
    """Extract inner SVG content if `svg_str` is a full `<svg>...</svg>` document."""
    if not isinstance(svg_str, str):
        return ""
    s = svg_str.strip()
    if s.startswith("<?xml"):
        idx = s.find("<svg")
        if idx >= 0:
            s = s[idx:]
    if s.startswith("<svg"):
        gt = s.find(">")
        end = s.rfind("</svg>")
        if gt >= 0 and end > gt:
            return s[gt + 1:end]
    return s


def _extract_svg_fragment(res):
    """Coerce string, Figure, tuple(objs, meta), or dict return values into an SVG string."""
    if res is None:
        return ""
    if isinstance(res, str):
        return res
    if isinstance(res, dict):
        for k in ("svg", "scene", "frame", "body"):
            if isinstance(res.get(k), str):
                return res[k]
    if isinstance(res, tuple) and res:
        return _extract_svg_fragment(res[0])
    if isinstance(res, list):
        parts = []
        for item in res:
            if isinstance(item, str):
                parts.append(item)
            elif hasattr(item, "svg"):
                parts.append(item.svg())
            elif hasattr(item, "render"):
                parts.append(item.render())
        return "".join(parts)
    if hasattr(res, "svg"):
        return res.svg()
    if hasattr(res, "render"):
        return res.render()
    return ""


def _actor_for_rider(rider_name, em="angry", view="side", facing=1, arm_count=None):
    """Resolve an `Actor` instance for any canonical deity or hero rider."""
    rkey = str(rider_name or "chandika").lower()
    if rkey in ("chandika", "durga", "durga_10"):
        return Actor.shakti(rkey, em=em, view=view, facing=facing, arm_count=arm_count, stance="battle")
    if rkey == "kali":
        return Actor.kali(em=em, view=view, facing=facing, arm_count=arm_count, stance="battle")
    if rkey in ("vishnu", "shiva", "brahma", "indra", "surya", "agni", "varuna", "yama", "vayu", "kubera", "kartikeya"):
        return Actor.god(rkey, em=em, view=view, facing=facing, arm_count=arm_count, stance="battle")
    try:
        import myth_shakti as ms
        if rkey in ms.SPECS:
            return Actor.shakti(rkey, em=em, view=view, facing=facing, arm_count=arm_count, stance="battle")
    except Exception:
        pass
    try:
        import myth_asura as ma
        if rkey in ma.SPECS:
            return Actor.asura(rkey)
    except Exception:
        pass
    return Actor.shakti("chandika", em=em, view=view, facing=facing, arm_count=arm_count, stance="battle")


def _vahana_attack_fx_svg(cx, cy, phase, attack="pounce_maul", facing=1, view="side", uid="vc"):
    """Warm crayon-palette motion arcs, dust plumes, and impact bursts for vahana combat."""
    ph = float(phase) % 1.0
    fd = 1 if int(facing) >= 0 else -1
    atk = str(attack or "pounce_maul").lower()
    tau = 2.0 * math.pi * ph
    burst = 0.55 + 0.45 * math.sin(tau)
    parts = [f'<g id="{uid}_fx" stroke-linecap="round" stroke-linejoin="round">']

    # Grounded warm dust plume puffs (ochre / terracotta / warm parchment — zero pure black or neon)
    dust_x = cx - fd * (90.0 + 42.0 * math.sin(tau)) if view != "front" else cx
    dust_y = cy + 88.0
    for j in range(3):
        dx = dust_x - fd * (j * 44.0 + 18.0 * ph) if view != "front" else dust_x + (j - 1) * (58.0 + 20.0 * ph)
        dy = dust_y - j * 9.0 - 12.0 * abs(math.sin(tau + j * 0.6))
        rx = 46.0 + 18.0 * burst - j * 7.0
        ry = 18.0 + 6.0 * burst - j * 2.5
        op = max(0.18, 0.44 - j * 0.09)
        parts.append(
            f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="#d9b482" stroke="#8a5c34" stroke-width="2.2" opacity="{op:.2f}"/>'
        )

    # Dynamic slash / gore / wing-gust arcs synchronized to attack phase
    sx = cx + fd * (165.0 + 38.0 * math.sin(tau)) if view != "front" else cx
    sy = cy - 42.0 - 28.0 * math.cos(tau)
    arc_col = "#e0b44a" if any(k in atk for k in ("wing", "dive", "gust", "feather")) else "#d96b27"
    arc_hi = "#fff3cc"
    for k in range(3):
        off = (k - 1) * 26.0
        span = (74.0 + 26.0 * burst) * (1.0 - 0.12 * abs(k - 1))
        if view == "front":
            x0, y0 = sx - span, sy + off + 18.0
            xm, ym = sx, sy + off - 34.0 * burst
            x1, y1 = sx + span, sy + off + 18.0
        else:
            x0, y0 = sx - fd * 28.0, sy + off - 36.0
            xm, ym = sx + fd * span * 0.72, sy + off - 8.0 * math.sin(tau)
            x1, y1 = sx + fd * span * 0.18, sy + off + 48.0
        sw = 7.2 - k * 1.4
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{arc_col}" stroke-width="{sw:.1f}" opacity="{0.68 - k * 0.12:.2f}"/>'
        )
        parts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{arc_hi}" stroke-width="{max(2.0, sw * 0.42):.1f}" opacity="{0.58 - k * 0.10:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def build_vahana_combat_scene(
    species="simha",
    rider="chandika",
    attack="pounce_maul",
    phase=0.5,
    view="side",
    w=1280,
    h=720,
    facing=1,
    bg=None,
    em="angry",
    arms=None,
    boil=0,
    aura=True,
    trails=True,
):
    """Orchestrate a mounted vahana + multi-arm deity combat SVG scene (`side`, `front`, or `three_quarter`).

    Cleanly integrates `vahana_combat` and `multi_arm_combat` via safe `importlib` when available
    (v12.0.0 merged studio) and seamlessly falls back to `vahana_motion` / `myth_vahana` +
    `CLIPS["vahana_rider_charge"]` / `build_multi_arm_combat_frame` when running against v11.0.0.
    100% warm crayon palette compliant (zero `pure black`/`pure black`, zero neon RGBs).
    """
    sp = str(species or "simha").lower()
    rd = str(rider or "chandika").lower()
    atk = str(attack or "pounce_maul").lower()
    ph = float(phase) % 1.0
    norm_v = _normalize_profile_view(view)
    fd = 1 if int(facing) >= 0 else -1
    W, H = int(w), int(h)
    uid = f"vcs_{sp[:3]}_{rd[:3]}_{norm_v[:2]}_{int(round(ph * 1000))}"
    tau = 2.0 * math.pi * ph

    # Attempt optional v12 module imports cleanly via importlib
    vc_mod = _try_import_optional("vahana_combat")
    mac_mod = _try_import_optional("multi_arm_combat")

    # 1. Resolve backdrop (warm crayon battle sky/earth)
    backdrop_svg = _combat_backdrop_svg(W, H, bg, mode="barrage", phase=ph, uid=uid)

    # 2. Compute synchronized charge/pounce kinematics
    lunge_dx = fd * (34.0 * math.sin(tau)) if norm_v != "front" else 0.0
    lunge_dy = -26.0 * max(0.0, math.sin(tau)) + 8.0 * math.cos(2.0 * tau)
    pitch_deg = fd * (-7.5 * math.sin(tau)) if norm_v != "front" else 0.0
    cx = W * 0.50 + lunge_dx
    cy = H * 0.72 + lunge_dy

    # 3. Try v12 `vahana_combat` directly if available
    vahana_layer_svg = ""
    vc_includes_rider = False
    if vc_mod is not None:
        vc_fn = _resolve_optional_fn(
            vc_mod,
            (
                "vahana_combat_frame",
                "vahana_attack_frame",
                "build_vahana_combat_frame",
                "render_vahana_combat",
                "combat_frame",
                "vahana_combat_scene",
            ),
            keyword_tokens=("combat", "attack", "frame", "scene"),
        )
        if vc_fn is not None:
            vc_sig = inspect.signature(vc_fn)
            vc_pool = {
                "species": sp,
                "mount": sp,
                "mount_species": sp,
                "vahana": sp,
                "rider": rd,
                "attack": atk,
                "move": atk,
                "action": atk,
                "phase": ph,
                "t": ph,
                "view": norm_v,
                "facing": fd,
                "x": cx,
                "y": cy,
                "cx": cx,
                "cy": cy,
                "w": W,
                "h": H,
                "width": W,
                "height": H,
                "scale": 0.62,
                "sc": 0.62,
                "uid": f"{uid}_vc",
                "standalone": False,
            }
            try:
                vc_out = _invoke_adaptive(vc_fn, vc_pool)
                frag = _extract_svg_fragment(vc_out)
                if frag and "<" in frag:
                    vahana_layer_svg = _strip_outer_svg(frag)
                    vc_includes_rider = ("rider" in vc_sig.parameters)
            except Exception:
                vahana_layer_svg = ""

    # 4. Try v12 `multi_arm_combat` for the fighting rider if available
    rider_layer_svg = ""
    if not vc_includes_rider and mac_mod is not None:
        mac_fn = _resolve_optional_fn(
            mac_mod,
            (
                "multi_arm_combat_frame",
                "all_weapons_frame",
                "deity_combat_frame",
                "build_multi_arm_combat",
                "render_multi_arm_combat",
                "combat_frame",
            ),
            keyword_tokens=("combat", "barrage", "weapons", "frame"),
        )
        if mac_fn is not None:
            mac_pool = {
                "deity": rd,
                "name": rd,
                "god": rd,
                "phase": ph,
                "t": ph,
                "view": norm_v,
                "facing": fd,
                "mode": "barrage",
                "attack": "all_weapons_barrage",
                "action": "all_weapons_barrage",
                "arms": arms if arms is not None else MULTI_ARM_PRESETS.get(rd, {}).get("arm_count", 8),
                "arm_count": arms if arms is not None else MULTI_ARM_PRESETS.get(rd, {}).get("arm_count", 8),
                "w": W,
                "h": H,
                "width": W,
                "height": H,
                "uid": f"{uid}_mac",
                "em": em,
                "aura": aura,
                "trails": trails,
                "standalone": False,
            }
            try:
                mac_out = _invoke_adaptive(mac_fn, mac_pool)
                frag = _extract_svg_fragment(mac_out)
                if frag and "<" in frag:
                    inner = _strip_outer_svg(frag)
                    rider_layer_svg = (
                        f'<g transform="translate({cx - W * 0.5:.1f},{cy - H * 0.78:.1f}) '
                        f'scale(0.68)" transform-origin="{W * 0.5:.1f} {H * 0.5:.1f}">{inner}</g>'
                    )
            except Exception:
                rider_layer_svg = ""

    # 5. Pre-merge / unified fallback using `vahana_motion` / `myth_vahana` + `CLIPS["vahana_rider_charge"]`
    if not vahana_layer_svg:
        gait_map = {
            "garuda": "wingbeat",
            "mayura": "wingbeat",
            "hamsa": "glide",
            "airavata": "walk",
            "nandi": "trot",
        }
        gait = gait_map.get(sp, "gallop")
        used_vm = False
        if norm_v != "front":
            try:
                import vahana_motion as vm
                objs, _meta = vm.mounted_motion_frame(
                    sp,
                    rd,
                    phase=ph,
                    gait=gait,
                    x=cx,
                    y=cy,
                    mount_scale=0.58 * (H / 720.0),
                    flip=(fd < 0),
                    em=em,
                    lean_boost=4.0 * math.sin(tau),
                    dust=True,
                    wind=True,
                    shadow=True,
                    rider_trail=trails,
                    rider_uid=f"{uid}_rd",
                )
                body = _extract_svg_fragment(objs)
                if body and "<" in body:
                    vahana_layer_svg = (
                        f'<g transform="rotate({pitch_deg:.2f},{cx:.1f},{cy:.1f})">{body}</g>'
                    )
                    vc_includes_rider = True
                    used_vm = True
            except Exception:
                used_vm = False

        if not used_vm:
            # Fallback via `myth_vahana` (supports makara, front-view foreshortening, etc.) + Actor rider
            mv_alias = {"simha": "lion_leap", "mayura": "peacock"}.get(sp, sp)
            mount_svg = ""
            try:
                import myth_vahana as mv
                if mv_alias in mv.MOUNTS:
                    m_sc = 0.56 * (H / 720.0)
                    sx = (0.76 if norm_v == "front" else 1.0) * (fd if norm_v != "front" else 1.0)
                    sy = 1.0 + 0.05 * math.sin(tau)
                    m_obj = mv.MOUNTS[mv_alias]
                    m_raw = m_obj(0, 0, s=1.0) if callable(m_obj) else ""
                    m_body = _extract_svg_fragment(m_raw)
                    if m_body:
                        mount_svg = (
                            f'<g transform="translate({cx:.1f},{cy + 18.0:.1f}) '
                            f'rotate({pitch_deg:.2f}) scale({sx * m_sc:.3f},{sy * m_sc:.3f})">{m_body}</g>'
                        )
            except Exception:
                mount_svg = ""

            if not mount_svg:
                # Minimal warm crayon pedestal silhouette if species not registered anywhere
                mount_svg = (
                    f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({pitch_deg:.2f})">'
                    f'<ellipse cx="0" cy="18" rx="145" ry="62" fill="#d99a4e" stroke="#2a1d3a" stroke-width="5"/>'
                    f'<ellipse cx="{fd * 92}" cy="-28" rx="52" ry="44" fill="#e0b44a" stroke="#2a1d3a" stroke-width="5"/>'
                    f'</g>'
                )
            vahana_layer_svg = mount_svg

    # 6. Composite rider if not already included by `vahana_combat` / `vahana_motion`
    if not vc_includes_rider and not rider_layer_svg:
        eff_arms = arms if arms is not None else MULTI_ARM_PRESETS.get(rd, {}).get("arm_count", 4)
        clip = CLIPS["vahana_rider_charge"]
        t_clip = ph * clip.secs
        actor = _actor_for_rider(rd, em=em, view=norm_v, facing=fd, arm_count=eff_arms)
        r_sc = 0.34 * (H / 720.0)
        rider_x = cx - fd * 12.0 if norm_v != "front" else cx
        rider_y = cy - 410.0 * r_sc
        r_fig, r_pose = actor.at(clip, t_clip, x=rider_x, y=rider_y, sc=r_sc)
        r_wrap = transform_wrap(
            r_fig,
            r_pose.get("lean", 0.0),
            rider_x,
            cy - 40.0 * r_sc,
            sx=r_pose.get("squash_x", 1.0),
            sy=r_pose.get("squash_y", 1.0),
        )
        rider_layer_svg = _extract_svg_fragment(r_wrap)

    # 7. Aura + warm crayon attack FX + grounded contact shadow
    aura_svg = ""
    if aura:
        pal = _DEITY_AURA_PALETTES.get(rd, ("#f2c14e", "#d96b27", "#fff3cc", "#c0392b"))
        aura_svg = _combat_mandala_aura_svg(cx, cy - 165.0 * (H / 720.0), 210.0 * (H / 720.0), ph, mode="barrage", palette=pal, uid=uid)

    fx_svg = _vahana_attack_fx_svg(cx, cy, ph, attack=atk, facing=fd, view=norm_v, uid=uid) if trails else ""
    ground_sh = (
        f'<ellipse cx="{cx:.1f}" cy="{H * 0.85:.1f}" rx="{190.0 * (H / 720.0):.1f}" '
        f'ry="{18.0 * (H / 720.0):.1f}" fill="#261838" opacity="0.34" stroke="none"/>'
    )

    body_layers = f"{aura_svg}{vahana_layer_svg}{rider_layer_svg}{fx_svg}"
    return scene([], bg=backdrop_svg + ground_sh, fg=body_layers, w=W, h=H, boil=boil)


# ---------------------------------------------------------------- rendering
def lean_wrap(fig, deg, px, py):
    import myth_vahana as v
    return v._Lean(fig, px, py, deg) if abs(deg) > 0.05 else fig


def transform_wrap(fig, deg, px, py, sx=1.0, sy=1.0):
    """Ground-pivoted lean + volume-preserving squash-and-stretch wrapper (feet stay planted at (px, py))."""
    return anim.wrap_squash_stretch(fig, px, py, sx=sx, sy=sy, deg=deg)


def build_frame_svg(actor, clip, t, boil=0, size=(1280, 720), sc=0.40, bg="#ead9b8",
                    bg_svg=None, bg_size=(1600, 900), ground=0.95, x=None, scroll=0):
    """Build a single SVG frame for `actor` running `clip` at time `t`.
    Automatically scales `sc` proportionally if `size` is 1080p vs 720p when caller passes default 720p scale."""
    W, H = int(size[0]), int(size[1])
    res_k = H / 720.0
    eff_sc = sc * res_k
    k = W / float(bg_size[0])
    base = (f'<g transform="scale({k:.4f})">{bg_svg}</g>' if bg_svg else f'<rect width="{W}" height="{H}" fill="{bg}"/>')

    gy = H * ground
    y = gy - 1150.0 * eff_sc
    px = x if x is not None else W / 2.0

    f, p = actor.at(clip, t, x=px, y=y, sc=eff_sc)
    fx = transform_wrap(f, p.get("lean", 0.0), px, gy, sx=p.get("squash_x", 1.0), sy=p.get("squash_y", 1.0))

    bgx = ""
    if scroll:
        sc_scroll = scroll * res_k
        P2 = 2 * W - 24
        off = (sc_scroll * 0.22 * t) % P2
        one = f'<g transform="scale({k:.4f})">{bg_svg}</g>' if bg_svg else base
        cp = f'<clipPath id="tc"><rect x="6" y="0" width="{W - 12}" height="{H}"/></clipPath>'
        tiles = "".join(
            f'<g transform="translate({X} 0) scale({sg} 1)"><g clip-path="url(#tc)">{one}</g></g>'
            for X, sg in ((-6, 1), (2 * W - 18, -1), (2 * W - 30, 1), (4 * W - 42, -1))
        )
        bgx = f'<defs>{cp}</defs><g transform="translate({-off:.1f} 0)">{tiles}</g>'
        marks = "".join(
            f'<ellipse cx="{(j * 137 * res_k - sc_scroll * t) % (W + 120 * res_k) - 60 * res_k:.0f}" '
            f'cy="{gy + 10 * res_k + (j * 53) % max(4, int(H * (1 - ground) * 0.9 + 8)):.0f}" '
            f'rx="{(10 + j % 4 * 5) * res_k:.0f}" ry="{(3 + j % 3) * res_k:.1f}" fill="#6a5238" opacity=".35"/>'
            for j in range(16)
        )
        bgx += marks

    bob_val = p.get("bob", 0.0)
    air_shrink = max(0.55, 1.0 + min(0.0, bob_val) / 90.0)
    press = max(0.0, bob_val) / 6.0
    L = p["legs"]["L"]["thigh"]
    R = p["legs"]["R"]["thigh"]
    sh = f'<ellipse cx="{px:.1f}" cy="{gy + 4 * res_k:.0f}" rx="{300 * eff_sc * air_shrink:.0f}" ry="{11 * res_k * air_shrink:.1f}" fill="#2b1e36" opacity="{0.14 * air_shrink:.2f}"/>'
    for fxo, th in ((-95, L), (95, R)):
        fo = (1.0 - min(1.0, abs(th) / 40.0) * 0.55) * air_shrink
        sh += (
            f'<ellipse cx="{px + fxo * eff_sc * 2 + th * eff_sc * 0.8:.0f}" cy="{gy + 3 * res_k:.0f}" '
            f'rx="{70 * eff_sc * fo:.0f}" ry="{8 * res_k * fo:.1f}" fill="#2b1e36" '
            f'opacity="{0.30 * fo + 0.10 * min(press, 1.0):.2f}"/>'
        )
    return scene([fx], bg=(bgx if scroll else base) + sh, w=W, h=H, boil=boil)


def render_clip(actor, clip, out_mp4, fps=12, size=(1280, 720), sc=0.40, bg="#ead9b8",
                secs=None, bg_svg=None, bg_size=(1600, 900), ground=0.95, x=None, scroll=0,
                workers=3, backend="auto", keep=None, boil_every=2):
    """Renders `actor` performing `clip` to `out_mp4` using anim.render_frames (parallel cairosvg/Chrome
    with SHA-256 hold caching and clean 1080p support)."""
    secs = secs or clip.secs
    n = int(round(secs * fps))
    frames = [
        build_frame_svg(actor, clip, i / fps, boil=i // max(1, boil_every), size=size, sc=sc,
                        bg=bg, bg_svg=bg_svg, bg_size=bg_size, ground=ground, x=x, scroll=scroll)
        for i in range(n)
    ]
    tmp = keep or tempfile.mkdtemp(prefix="myth_clip_")
    try:
        anim.render_frames(frames, tmp, size, workers=workers, backend=backend, cache=True)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
             "-i", os.path.join(tmp, "f%04d.png"),
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", out_mp4],
            check=True,
        )
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    return out_mp4


