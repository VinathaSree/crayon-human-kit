"""
anim.py - keyframes, easing, spring-damped secondary motion physics, squash-and-stretch,
multi-script discrete & continuous co-articulated lip-sync, episode BeatSequencer / channel
compositing, walk/run/jump/sit cycles, smooth multi-gait blending (`gait_blend`),
head-turn transitions (`head_turn_view`), anime hit-stop speed ramps (`speed_ramp_curve`), impact camera shake (`camera_shake_impact`), organic blink & breathing cycles, and a cached multi-backend
(cairosvg + Chrome workers) clip renderer for crayon_human figures.

    tl = Timeline()
    tl.key("arm_up", [(0, 0), (0.5, 1, "back"), (2, 1), (2.4, 0, "inout")])      # (time, value[, ease into this key])
    v = tl.at("arm_up", t)                                                        # value at time t
    visemes = lipsync("namaste dosto", t0=1.0)                                    # [(t, 'ah'|'oh'|'ee'|'mm'), ...]
    legs, bob, tilt = walk_legs(phase)                                            # Figure(legs=legs); phase 0..1 = two steps
    render_clip(frame_fn, duration=5, fps=12, out="clip.mp4", size=SIZE_1080P)    # frame_fn(t, boil) -> full scene svg string

Rule of thumb: draw on twos (12 fps) and change `boil` every 2 frames for the hand-drawn line boil.
"""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Standard output resolutions (standing rule: prefer 1080p for final videos; 720p for fast previews)
SIZE_720P = (1280, 720)
SIZE_1080P = (1920, 1080)
SIZE_VERTICAL = (1080, 1920)


# ------------------------------------------------------------------ easing curves
def _clamp01(u):
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else u)


def _ease_bounce(u):
    u = _clamp01(u)
    if u < 1.0 / 2.75:
        return 7.5625 * u * u
    if u < 2.0 / 2.75:
        u -= 1.5 / 2.75
        return 7.5625 * u * u + 0.75
    if u < 2.5 / 2.75:
        u -= 2.25 / 2.75
        return 7.5625 * u * u + 0.9375
    u -= 2.625 / 2.75
    return 7.5625 * u * u + 0.984375


def _ease_spring(u):
    u = _clamp01(u)
    if u <= 0.0 or u >= 1.0:
        return u
    return 1.0 - math.exp(-6.0 * u) * math.cos(2.5 * math.pi * u)


def _ease_anticipate(u):
    """Pulls slightly backward before accelerating forward (Disney anticipation)."""
    u = _clamp01(u)
    s = 1.70158
    return u * u * ((s + 1.0) * u - s)


def _ease_anticipate_overshoot(u):
    """Expressive gesture curve: crisp wind-up pullback, fast arc, gentle overshoot settle."""
    u = _clamp01(u)
    s = 1.70158 * 1.25
    if u < 0.5:
        x = 2.0 * u
        return 0.5 * (x * x * ((s + 1.0) * x - s))
    x = 2.0 * u - 2.0
    return 0.5 * (x * x * ((s + 1.0) * x + s) + 2.0)


def _ease_snap(u):
    """Smoothstep with subtle anticipation dip at start and gentle settle overshoot at end."""
    u = _clamp01(u)
    base = u * u * (3.0 - 2.0 * u)
    return base - 0.11 * math.sin(2.0 * math.pi * u) * (1.0 - abs(2.0 * u - 1.0) * 0.35)


EASE = {
    "linear": lambda u: _clamp01(u),
    "in": lambda u: _clamp01(u) ** 2,
    "out": lambda u: 1.0 - (1.0 - _clamp01(u)) ** 2,
    "inout": lambda u: (lambda x: x * x * (3.0 - 2.0 * x))(_clamp01(u)),
    "in3": lambda u: _clamp01(u) ** 3,
    "out3": lambda u: 1.0 - (1.0 - _clamp01(u)) ** 3,
    "inout3": lambda u: (lambda x: 4.0 * x * x * x if x < 0.5 else 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0)(_clamp01(u)),
    "back": lambda u: (lambda x: 1.0 + 2.2 * (x - 1.0) ** 3 + 1.2 * (x - 1.0) ** 2)(_clamp01(u)),  # overshoots then settles
    "overshoot": lambda u: (lambda x: 1.0 + 2.70158 * (x - 1.0) ** 3 + 1.70158 * (x - 1.0) ** 2)(_clamp01(u)),
    "anticipate": _ease_anticipate,
    "anticipate_overshoot": _ease_anticipate_overshoot,
    "snap": _ease_snap,
    "bounce": _ease_bounce,
    "spring": _ease_spring,
    "hold": lambda u: 0.0 if u < 1.0 else 1.0,
}


class Timeline:
    def __init__(s):
        s.tr = {}

    def key(s, name, keys):
        parsed = [(k[0], k[1], k[2] if len(k) > 2 else "inout") for k in keys]
        parsed.sort(key=lambda item: item[0])
        s.tr[name] = parsed
        return s

    def hold(s, name, t0, t1, val, ease_in="inout"):
        """Convenience: add or extend a track with a flat hold from t0 to t1."""
        ks = list(s.tr.get(name, []))
        ks.append((t0, val, ease_in))
        ks.append((t1, val, "hold"))
        return s.key(name, ks)

    def at(s, name, t, default=0.0, loop=False):
        ks = s.tr.get(name)
        if not ks:
            return default
        if loop and len(ks) >= 2:
            span = ks[-1][0] - ks[0][0]
            if span > 0:
                t = ks[0][0] + ((t - ks[0][0]) % span)
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, v0, _), (t1, v1, e) in zip(ks, ks[1:]):
            if t <= t1:
                fn = EASE.get(e, EASE["inout"])
                return v0 + (v1 - v0) * fn((t - t0) / ((t1 - t0) or 1.0))
        return ks[-1][1]

    def vel(s, name, t, dt=1.0 / 24.0, default=0.0, loop=False):
        """Central finite-difference velocity of track `name` at time `t`."""
        dt = max(1e-4, dt)
        return (s.at(name, t + dt * 0.5, default, loop) - s.at(name, t - dt * 0.5, default, loop)) / dt

    def acc(s, name, t, dt=1.0 / 24.0, default=0.0, loop=False):
        """Second-order finite-difference acceleration of track `name` at time `t`."""
        dt = max(1e-4, dt)
        v1 = s.vel(name, t + dt * 0.5, dt, default, loop)
        v0 = s.vel(name, t - dt * 0.5, dt, default, loop)
        return (v1 - v0) / dt


# ------------------------------------------------------------------ combat speed-ramp (hit-stop) & impact camera shake
def _hann_dip_integral(x, h, w):
    """Exact closed-form antiderivative of the raised-cosine dip kernel on [h - w, h + w]."""
    a = h - w
    b = h + w
    if x <= a:
        return 0.0
    if x >= b:
        return w
    return 0.5 * (x - a) + (w / (2.0 * math.pi)) * math.sin(math.pi * (x - h) / w)


def speed_ramp_curve(t, hit_t=0.5, slow_span=0.14, slow_factor=0.22):
    """Anime-style hit-stop slow-motion time-warp curve mapping normalized `t` in [0, 1] -> [0, 1].

    Uses an exact analytical integral of a C1-smooth raised-cosine velocity dip centered at `hit_t`
    with half-width `slow_span`, compressing instantaneous speed to `slow_factor` right at weapon
    impact while subtly accelerating approach and follow-through so endpoints `f(0)=0` and `f(1)=1`
    are preserved identically with strict monotonicity.

    Parameters
    ----------
    t : float
        Normalized timeline progress in [0.0, 1.0].
    hit_t : float
        Normalized impact instant in [0.0, 1.0] where slow-motion peaks (default 0.5).
    slow_span : float
        Half-width of the hit-stop slowdown window in normalized time (default 0.14).
    slow_factor : float
        Relative speed floor at `t == hit_t` in [0.0, 1.0] (0.22 = dramatic ~4.5x slowdown;
        0.0 = true freeze-frame hit-stop; 1.0 = linear pass-through).
    """
    u = float(t)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    sf = _clamp01(float(slow_factor))
    w = max(0.0, float(slow_span))
    if w <= 1e-6 or sf >= 1.0 - 1e-9:
        return u
    h = _clamp01(float(hit_t))
    dip_0 = _hann_dip_integral(0.0, h, w)
    dip_1 = _hann_dip_integral(1.0, h, w)
    dip_u = _hann_dip_integral(u, h, w)
    drop = 1.0 - sf
    total = 1.0 - drop * (dip_1 - dip_0)
    if total <= 1e-9:
        return u
    return _clamp01((u - drop * (dip_u - dip_0)) / total)


def camera_shake_impact(t, impact_t=0.5, decay=0.25, intensity=14.0, seed=1):
    """Deterministic damped multi-harmonic impact camera shake `(dx, dy, rot_deg)` at time `t`.

    Returns `(0.0, 0.0, 0.0)` before `impact_t`, snaps into a punchy high-energy jolt right at
    `t == impact_t`, and decays exponentially with time constant `decay` so combat clashes feel
    visceral yet settle cleanly back to rest. Stateless and safe for parallel frame rendering.

    Parameters
    ----------
    t : float
        Current time (seconds or normalized clip time, matching `impact_t` and `decay` units).
    impact_t : float
        Time when the weapon clash / impact triggers (default 0.5).
    decay : float
        Exponential decay time constant (default 0.25).
    intensity : float
        Peak translational displacement scale in pixels (default 14.0; rotational roll scales
        proportionally at ~0.12 deg/px).
    seed : int
        Deterministic phase seed to vary consecutive strikes (default 1).
    """
    amp0 = float(intensity)
    dt = float(t) - float(impact_t)
    if dt < 0.0 or amp0 <= 0.0:
        return (0.0, 0.0, 0.0)
    eff_decay = max(1e-4, float(decay))
    env = math.exp(-dt / eff_decay)
    if env < 1e-4:
        return (0.0, 0.0, 0.0)
    ph = (float(seed) - 1.0) * 1.6180339
    amp = amp0 * env
    dx = amp * (
        0.62 * math.cos(dt * 68.0 + 0.35 + ph)
        + 0.28 * math.sin(dt * 113.0 + 1.10 + ph * 1.7)
        + 0.10 * math.cos(dt * 179.0 + ph * 2.3)
    )
    dy = amp * (
        0.58 * math.sin(dt * 74.0 + 0.90 + ph * 1.3)
        + 0.30 * math.cos(dt * 127.0 + 0.40 + ph * 0.8)
        + 0.12 * math.sin(dt * 193.0 + ph * 2.1)
    )
    rot_deg = amp * 0.12 * (
        0.65 * math.sin(dt * 54.0 + 0.60 + ph * 1.1)
        + 0.35 * math.cos(dt * 97.0 + 1.40 + ph * 1.9)
    )
    return (round(dx, 2), round(dy, 2), round(rot_deg, 3))


# ------------------------------------------------------------------ squash-and-stretch & jump physics
def squash_stretch(amount, max_delta=0.08):
    """Volume-preserving squash-and-stretch pair `(sx, sy)` around 1.0.
    `amount > 0` stretches vertically (sy > 1, sx < 1); `amount < 0` squashes (sy < 1, sx > 1).
    Clamped to `±max_delta` so crayon figures stay organic and never look rubbery."""
    d = max(-max_delta, min(max_delta, float(amount)))
    sy = 1.0 + d
    sx = 1.0 / max(0.75, sy)
    return (round(sx, 4), round(sy, 4))


def footfall_squash(phase, intensity=0.032):
    """Subtle volume-preserving `(squash_x, squash_y)` keyed to walk/run footfalls.
    Compresses gently on weight-acceptance right after contact (phase ~0.04, 0.54)
    and stretches subtly on push-off / mid-passing (phase ~0.26, 0.76)."""
    p = phase % 1.0
    # Shifted double-frequency wave: trough right after heel strike, crest on push-off
    w = -math.cos(4.0 * math.pi * (p - 0.04))
    # Add sharper impact dip at foot contact (0.04 and 0.54)
    d1 = min(abs(p - 0.04), abs(p - 1.04))
    d2 = abs(p - 0.54)
    impact = math.exp(-((min(d1, d2) / 0.075) ** 2))
    amt = intensity * (0.55 * w - 0.75 * impact)
    return squash_stretch(amt, max_delta=max(0.06, intensity * 1.8))


def jump_arc(t, t0=0.0, dur=0.85, height=130.0, antic_frac=0.18, land_frac=0.22):
    """Complete 3-phase jump trajectory with anticipation crouch, airborne stretch, and damped landing settle.
    Returns dict(dy, squash_x, squash_y, lean, phase_name) where `dy <= 0` is upward displacement."""
    dur = max(0.15, float(dur))
    u = (t - t0) / dur
    if u <= 0.0 or u >= 1.0:
        return dict(dy=0.0, squash_x=1.0, squash_y=1.0, lean=0.0, phase_name="rest")

    air_start = max(0.05, min(0.35, antic_frac))
    air_end = max(air_start + 0.25, min(0.92, 1.0 - land_frac))

    if u < air_start:
        # Phase 1: anticipation crouch before takeoff
        k = u / air_start
        crouch = math.sin(math.pi * k)
        sx, sy = squash_stretch(-0.075 * crouch, max_delta=0.085)
        return dict(dy=14.0 * crouch, squash_x=sx, squash_y=sy, lean=5.5 * crouch, phase_name="anticipation")

    if u <= air_end:
        # Phase 2: parabolic airborne flight with takeoff/descent stretch & apex float
        k = (u - air_start) / (air_end - air_start)
        arc = 4.0 * k * (1.0 - k)  # 0 -> 1 -> 0
        # Stretch most at takeoff (k~0.1) and landing entry (k~0.9), neutral at apex (k=0.5)
        vel_mag = abs(1.0 - 2.0 * k)
        sx, sy = squash_stretch(0.065 * vel_mag, max_delta=0.08)
        lean = 4.0 * (1.0 - 2.0 * k)
        return dict(dy=-height * arc, squash_x=sx, squash_y=sy, lean=lean, phase_name="airborne")

    # Phase 3: damped elastic landing squash + settle
    k = (u - air_end) / max(1e-4, 1.0 - air_end)
    # Rapid compression peaking near k=0.18, then damped bounce back to 1.0
    ring = -math.exp(-5.5 * k) * math.sin(math.pi * min(1.0, k * 2.4))
    if k > 0.42:
        ring = 0.28 * math.exp(-6.0 * (k - 0.42)) * math.sin(math.pi * (k - 0.42) * 3.0)
    sx, sy = squash_stretch(0.085 * ring, max_delta=0.09)
    dy = max(0.0, -16.0 * ring)
    return dict(dy=dy, squash_x=sx, squash_y=sy, lean=4.5 * max(0.0, -ring), phase_name="landing")


class _TransformWrap:
    """Pivots a placed Figure around ground contact `(px, py)` for lean + volume-preserving squash-and-stretch."""
    def __init__(s, fig, px, py, deg=0.0, sx=1.0, sy=1.0):
        s.fig = fig
        s.px = float(px)
        s.py = float(py)
        s.deg = float(deg)
        s.sx = float(sx)
        s.sy = float(sy)

    def svg(s):
        if abs(s.deg) < 0.05 and abs(s.sx - 1.0) < 1e-3 and abs(s.sy - 1.0) < 1e-3:
            return s.fig.svg()
        parts = [f"translate({s.px:.1f} {s.py:.1f})"]
        if abs(s.deg) >= 0.05:
            parts.append(f"rotate({s.deg:.2f})")
        if abs(s.sx - 1.0) >= 1e-3 or abs(s.sy - 1.0) >= 1e-3:
            parts.append(f"scale({s.sx:.4f} {s.sy:.4f})")
        parts.append(f"translate({-s.px:.1f} {-s.py:.1f})")
        return f'<g transform="{" ".join(parts)}">{s.fig.svg()}</g>'


def wrap_squash_stretch(fig, px, py, sx=1.0, sy=1.0, deg=0.0):
    """Wrap a placed Figure with ground-anchored squash-and-stretch and optional lean rotation."""
    if abs(deg) < 0.05 and abs(sx - 1.0) < 1e-3 and abs(sy - 1.0) < 1e-3:
        return fig
    return _TransformWrap(fig, px, py, deg=deg, sx=sx, sy=sy)


# ------------------------------------------------------------------ spring-damped secondary motion solver
class SpringDamper:
    """Stateful second-order damped harmonic oscillator for sequential secondary-motion simulation."""
    def __init__(s, stiffness=48.0, damping=7.5, value=0.0, velocity=0.0):
        s.k = float(stiffness)
        s.c = float(damping)
        s.x = float(value)
        s.v = float(velocity)

    def reset(s, value=0.0, velocity=0.0):
        s.x = float(value)
        s.v = float(velocity)
        return s

    def step(s, target, dt=1.0 / 24.0):
        dt = max(1e-4, float(dt))
        # Sub-step for unconditional stability even with stiff springs
        steps = max(1, int(math.ceil(dt / 0.016)))
        h = dt / steps
        tgt = float(target)
        for _ in range(steps):
            acc = s.k * (tgt - s.x) - s.c * s.v
            s.v += acc * h
            s.x += s.v * h
        return s.x


def spring_solve(drive_fn, t, stiffness=48.0, damping=7.5, window=0.65, dt=1.0 / 60.0, gain=1.0, clamp=None):
    """Stateless, frame-order-independent spring-damped solver for parallel rendering.
    Integrates `x'' + damping*x' + stiffness*(x - gain*drive_fn(tau)) = 0` over `[t - window, t]`
    so sudden stops, head turns, and footfall impacts whip and ring smoothly to rest."""
    steps = max(4, int(round(window / max(1e-3, dt))))
    h = window / steps
    t_start = t - window
    x = gain * float(drive_fn(t_start))
    v = 0.0
    k = float(stiffness)
    c = float(damping)
    for i in range(1, steps + 1):
        tau = t_start + i * h
        tgt = gain * float(drive_fn(tau))
        # Semi-implicit Euler (symplectic, stable, zero phase drift)
        acc = k * (tgt - x) - c * v
        v += acc * h
        x += v * h
    if clamp is not None:
        lo, hi = -abs(clamp), abs(clamp)
        x = max(lo, min(hi, x))
    return x


def follow(fn, t, lag=0.14, gain=-1.1, damping=0.0, spring=False):
    """Follow-through: returns gain * fn(t - lag), optionally blended with velocity drag
    when damping > 0, or solved via true spring-damped physics when spring=True."""
    if spring:
        return spring_solve(fn, t - lag * 0.35, stiffness=42.0, damping=6.2 + damping * 6.0, gain=gain)
    base = gain * fn(t - lag)
    if damping > 0.0:
        dt = 0.04
        vel = (fn(t - lag * 0.5) - fn(t - lag * 0.5 - dt)) / dt
        base += gain * damping * vel * 0.06
    return base


def jewel_sway(t, head_tilt=0.0, prev_tilt=0.0, dt=1.0 / 24.0, period=1.1, amp=6.0, lag=0.12, bob_vel=0.0):
    """Earring swing in degrees for Figure(jewel_sway=...): damped pendulum that lags the head
    (swings opposite to head angular velocity) plus subtle walking/breathing and footfall bounce sway."""
    dt = max(1e-4, dt)
    vel = (head_tilt - prev_tilt) / dt
    w = 2.0 * math.pi * (t - lag) / max(0.1, period)
    pend = amp * (math.sin(w) + 0.18 * math.sin(2.0 * w - 0.5))
    bob_kick = 0.22 * bob_vel * math.cos(w * 0.5)
    return max(-26.0, min(26.0, -0.55 * vel * lag + pend + bob_kick))


def jewel_sway_pair(t, head_tilt=0.0, prev_tilt=0.0, dt=1.0 / 24.0, period=1.1, amp=6.0, lag=0.12, bob_vel=0.0):
    """L/R earring swing tuple (left_deg, right_deg) with realistic phase/amplitude asymmetry (I102)."""
    L = jewel_sway(t, head_tilt, prev_tilt, dt=dt, period=period, amp=amp, lag=lag, bob_vel=bob_vel)
    R = jewel_sway(t, head_tilt, prev_tilt, dt=dt, period=period * 1.09, amp=amp * 0.84, lag=lag + 0.22, bob_vel=-bob_vel * 0.85)
    return (L, R)


def chain_sway(t, n=3, amp=7.0, period=1.25, lag=0.14, drive_fn=None, gain=-0.85, spring=False):
    """Multi-segment lagged swing angles for braids, ponytails, and pallu tails (I50/I74).
    When `drive_fn(t)` is provided (e.g. head_tilt or body lean), each downstream segment
    lags further and amplifies slightly like a real flexible whip/braid."""
    out = []
    p = max(0.1, period)
    for i in range(n):
        mult = 1.0 + 0.28 * i
        ti = t - i * lag
        base = amp * mult * math.sin(2.0 * math.pi * ti / p)
        if drive_fn is not None:
            if spring:
                # Downstream braid segments have progressively softer stiffness -> realistic whip
                stiff = max(16.0, 52.0 - 12.0 * i)
                damp = max(3.8, 7.2 - 1.0 * i)
                drv = spring_solve(drive_fn, ti, stiffness=stiff, damping=damp, window=0.55, gain=gain * mult)
            else:
                drv = gain * mult * drive_fn(ti)
            base = base * 0.45 + drv
        out.append(max(-32.0, min(32.0, base)))
    return tuple(out)


def secondary_motion(t, head_tilt_fn=None, lean_fn=None, phase=None, dt=1.0 / 24.0, amp=1.0, spring=True):
    """Unified phase-lagged secondary motion bundle ready to unpack into Figure(**sec).
    Uses a smooth spring-damped harmonic solver by default (`spring=True`) with material-tuned
    stiffness/damping for hair, 3-link braids, dhoti/sari cloth, silk pallus, necklaces, and L/R earrings."""
    ht = head_tilt_fn(t) if head_tilt_fn else 0.0
    ht_prev = head_tilt_fn(t - dt) if head_tilt_fn else 0.0
    ln = lean_fn(t) if lean_fn else 0.0
    ln_prev = lean_fn(t - dt) if lean_fn else 0.0
    ln_vel = (ln - ln_prev) / max(1e-4, dt)

    period = 1.15
    ph_t = phase if phase is not None else (t / period)
    sw1 = math.sin(2.0 * math.pi * (ph_t - 0.14))
    sw2 = math.sin(2.0 * math.pi * (ph_t - 0.24))

    h_drive = head_tilt_fn if head_tilt_fn else (lambda u: 1.5 * math.sin(2.0 * math.pi * u / 1.4))
    if spring:
        hair_drv = spring_solve(h_drive, t - 0.05, stiffness=44.0, damping=6.4, window=0.55, gain=-0.95)
        hair_sw = max(-24.0, min(24.0, (hair_drv + 2.2 * sw1) * amp))
        braid_sw = chain_sway(t, n=3, amp=5.5 * amp, period=period, lag=0.13, drive_fn=head_tilt_fn, gain=-0.78 * amp, spring=True)
        if lean_fn is not None:
            cloth_drv = spring_solve(lean_fn, t - 0.06, stiffness=34.0, damping=5.8, window=0.55, gain=-0.45)
            pallu_drv = spring_solve(lean_fn, t - 0.10, stiffness=24.0, damping=4.5, window=0.60, gain=-0.62)
        else:
            cloth_drv = -0.12 * ln_vel
            pallu_drv = -0.16 * ln_vel - 0.35 * ln
        cloth_sw = max(-18.0, min(18.0, (4.2 * sw1 + 1.1 * math.sin(4.0 * math.pi * ph_t) + cloth_drv) * amp))
        pallu_sw = max(-20.0, min(20.0, (5.2 * sw2 + pallu_drv) * amp))
        neck_sw = max(-14.0, min(14.0, (3.2 * sw1 + cloth_drv * 0.55 - 0.25 * ht) * amp))
    else:
        hair_sw = max(-24.0, min(24.0, (follow(h_drive, t, lag=0.14, gain=-0.95, damping=0.25) + 2.2 * sw1) * amp))
        braid_sw = chain_sway(t, n=3, amp=5.5 * amp, period=period, lag=0.13, drive_fn=head_tilt_fn, gain=-0.75 * amp)
        cloth_sw = max(-18.0, min(18.0, (4.2 * sw1 + 1.1 * math.sin(4.0 * math.pi * ph_t) - 0.12 * ln_vel) * amp))
        pallu_sw = max(-20.0, min(20.0, (5.2 * sw2 - 0.16 * ln_vel - 0.35 * ln) * amp))
        neck_sw = max(-14.0, min(14.0, (3.2 * sw1 - 0.10 * ln_vel - 0.25 * ht) * amp))

    jewel_sw = jewel_sway_pair(t, ht, ht_prev, dt=dt, period=period, amp=5.2 * amp, lag=0.12)
    nod_dy = max(-6.0, min(12.0, 2.0 * abs(math.sin(2.0 * math.pi * ph_t)) * amp))
    return dict(
        hair_sway=hair_sw,
        braid_sway=braid_sw,
        cloth_sway=cloth_sw,
        pallu_sway=pallu_sw,
        neck_sway=neck_sw,
        jewel_sway=jewel_sw,
        head_nod_dy=nod_dy,
    )


# ------------------------------------------------------------------ face, blink, eye-dart, lip-sync
def eye_dart(t, seed=1, hold=1.7, amp=7.0, saccade_dur=0.09):
    """Smooth stepped gaze offset (gx, gy) with natural rapid ~90ms saccades between dialogue holds (I10)."""
    hold = max(0.25, hold)
    pattern = [
        (0.0, 0.0),
        (amp, -1.5),
        (0.0, 1.0),
        (-amp * 0.85, 0.0),
        (amp * 0.5, -2.5),
        (-amp * 0.4, 1.2),
        (0.0, 0.0),
    ]
    idx_f = t / hold
    step = int(math.floor(idx_f))
    local_t = (idx_f - step) * hold
    cur = pattern[(step + seed * 13) % len(pattern)]
    prev = pattern[(step - 1 + seed * 13) % len(pattern)]
    if local_t < saccade_dur and step > 0:
        u = local_t / max(1e-4, saccade_dur)
        k = u * u * (3.0 - 2.0 * u)
        gx = prev[0] + (cur[0] - prev[0]) * k
        gy = prev[1] + (cur[1] - prev[1]) * k
    else:
        # tiny organic micro-drift during hold
        drift = math.sin(t * 2.1 + seed) * 0.35
        gx, gy = cur[0] + drift, cur[1] + math.cos(t * 1.7 + seed) * 0.2
    return (round(gx, 2), round(gy, 2))


def head_nod(t, t0=0.0, dur=0.55, amp=11.0):
    """Neck-coupled nod returning (head_tilt_deg, head_nod_dy) with subtle anticipation & downward dip at peak (I13)."""
    u = (t - t0) / max(0.05, dur)
    if u < 0.0 or u > 1.0:
        return (0.0, 0.0)
    s = math.sin(math.pi * u)
    # subtle upward anticipation in first 18%, then smooth nod dip
    anti = -0.15 * math.sin(math.pi * u / 0.18) if u < 0.18 else 0.0
    tilt = amp * (s * math.cos(math.pi * u * 0.5) + anti)
    dy = 14.0 * (s ** 2) + 2.5 * anti
    return (tilt, dy)


def pose_blend(arms_a, arms_b, u, ease="inout", anticipate=0.0):
    """Smoothly interpolates two matching lists of crayon_human.Arm objects with ease u in [0, 1] (I27/I63).
    When `anticipate > 0` (e.g., 0.12), pulls slightly opposite before sweeping into big gestures."""
    from crayon_human import Arm
    u_c = _clamp01(u)
    k = EASE.get(ease, EASE["inout"])(u_c)
    if anticipate and 0.0 < u_c < 1.0:
        k -= float(anticipate) * math.sin(2.0 * math.pi * u_c) * (1.0 - 0.5 * u_c)
    out = []
    for a, b in zip(arms_a, arms_b):
        side = "L" if a.sd == -1 else "R"
        out.append(Arm(
            side=side,
            upper=a.upper + (b.upper - a.upper) * k,
            fore=a.fore + (b.fore - a.fore) * k,
            ul=a.ul + (b.ul - a.ul) * k,
            fl=a.fl + (b.fl - a.fl) * k,
            hand=b.hand if u_c >= 0.5 else a.hand,
            hold=b.hold if u_c >= 0.5 else a.hold,
            dy=a.dy + (b.dy - a.dy) * k,
        ))
    return out


def sway(t, period=1.0, amp=3.0, lag=0.0):
    """Cloth sway in degrees for Figure(cloth_sway=...): hem swings behind the walk cycle."""
    return amp * math.sin(2.0 * math.pi * (t - lag) / max(0.05, period))


def pulse(t, t0, dur=0.16):
    """Natural asymmetric blink curve 0 -> 1 -> 0 around t0 (fast 35% close, brief hold, smooth 65% open)."""
    dur = max(0.02, dur)
    u = (t - t0) / dur
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < 0.35:
        x = u / 0.35
        return 1.0 - (1.0 - x) ** 2
    if u < 0.45:
        return 1.0
    x = (u - 0.45) / 0.55
    return (1.0 - x) ** 2


def auto_blink(t, seed=1, avg_interval=3.2, dur=0.16, double_chance=0.22):
    """Deterministic natural non-metronomic blink schedule (0..1) with occasional realistic double-blinks."""
    if t < 0.0:
        return 0.0
    slot = int(t / max(0.8, avg_interval))
    val = 0.0
    for k in (slot - 1, slot, slot + 1):
        if k < 0:
            continue
        # deterministic pseudo-random hash per slot + seed
        h = math.sin((k * 127.1 + seed * 311.7)) * 43758.5453
        frac = h - math.floor(h)
        h2 = math.sin((k * 269.5 + seed * 183.3)) * 43758.5453
        frac2 = h2 - math.floor(h2)
        t_blink = (k + 0.18 + 0.64 * frac) * avg_interval
        val = max(val, pulse(t, t_blink, dur))
        if frac2 < double_chance:
            val = max(val, pulse(t, t_blink + dur + 0.11, dur * 0.85))
    return val


def _hash01(x):
    """Deterministic pseudo-random float in [0, 1) from scalar seed/index."""
    v = math.sin(float(x)) * 43758.5453123
    return v - math.floor(v)


def _blink_envelope(u):
    """Asymmetric organic eyelid curve: crisp 32% close, 10% hold, soft 58% open."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < 0.32:
        x = u / 0.32
        return 1.0 - (1.0 - x) ** 2.2
    if u < 0.42:
        return 1.0
    x = (u - 0.42) / 0.58
    return (1.0 - x) ** 1.85


def organic_blink(t, seed=0, avg_interval=3.4, dur=0.16, double_chance=0.28, micro_chance=0.12):
    """Natural non-robotic blink curve in [0.0, 1.0] with jittered irregular intervals,
    realistic double-blinks, and occasional subtle half-blink flutters for living idle shots.
    Stateless & deterministic for parallel rendering."""
    t = float(t)
    if t < 0.0:
        return 0.0
    interval = max(0.85, float(avg_interval))
    base_dur = max(0.06, float(dur))
    s = float(seed)

    slot = int(t / interval)
    val = 0.0
    for k in (slot - 1, slot, slot + 1):
        if k < 0:
            continue
        # Irregular jittered timing within slot (avoids metronomic cadence)
        r_pos = _hash01(k * 127.1 + s * 311.7 + 19.3)
        r_var = _hash01(k * 211.3 + s * 157.9 + 7.1)
        r_dbl = _hash01(k * 269.5 + s * 183.3 + 41.7)
        r_mic = _hash01(k * 349.1 + s * 97.7 + 63.2)

        # Bell-shaped jitter around center of slot (0.14 .. 0.86 of interval)
        jitter = 0.14 + 0.72 * (0.5 * r_pos + 0.5 * r_var)
        t_blink = (k + jitter) * interval
        d1 = base_dur * (0.88 + 0.28 * r_var)

        # Primary blink (full closure)
        u1 = (t - t_blink) / d1
        val = max(val, _blink_envelope(u1))

        # Natural double-blink: crisp second blink ~0.11..0.16s after primary
        if r_dbl < double_chance:
            gap = 0.11 + 0.05 * _hash01(k * 419.7 + s * 53.1)
            d2 = d1 * (0.76 + 0.12 * r_var)
            amp2 = 0.90 + 0.10 * _hash01(k * 521.3 + s * 71.9)
            u2 = (t - (t_blink + d1 + gap)) / d2
            val = max(val, amp2 * _blink_envelope(u2))
        elif r_mic < micro_chance:
            # Subtle micro-flutter / pensive half-blink later in the hold
            t_mic = t_blink + d1 + 0.45 + 0.55 * r_pos
            d_mic = base_dur * 0.78
            u_mic = (t - t_mic) / d_mic
            val = max(val, 0.42 * _blink_envelope(u_mic))

    return round(_clamp01(val), 4)


def breathing_cycle(t, rate=0.35, amp=1.0, phase_offset=0.0):
    """Organic asymmetric chest/shoulder breathing cycle for living idle shots.
    `rate`: breaths per second (default 0.35 Hz ~ 21 breaths/min, period ~2.86s).
    Features natural ~42% inhale, gentle ~8% apex hold, slower ~42% exhale, and ~8% rest pause.
    Returns dict(phase, chest_scale, chest_dy, shoulder_dy, head_nod_dy,
                 squash_x, squash_y, arm_dy, cloth_sway, rate)."""
    rate = max(0.05, float(rate))
    amp = max(0.0, float(amp))
    p = (float(t) * rate + float(phase_offset)) % 1.0

    # Asymmetric organic respiratory envelope in [0..1]
    if p < 0.42:
        # Smooth inhale (slight ease-in, fuller expansion near top)
        u = p / 0.42
        breath = 0.5 * (1.0 - math.cos(math.pi * (u ** 0.92)))
    elif p < 0.50:
        # Gentle apex fullness hold
        u = (p - 0.42) / 0.08
        breath = 1.0 - 0.02 * (u * u)
    elif p < 0.92:
        # Relaxed slower exhale
        u = (p - 0.50) / 0.42
        breath = 0.98 * (0.5 * (1.0 + math.cos(math.pi * (u ** 1.08))))
    else:
        # Brief restful bottom pause
        breath = 0.0

    # Lagged phase for subtle head & cloth follow-through (~8% cycle lag)
    p_lag = (p - 0.08) % 1.0
    if p_lag < 0.42:
        breath_lag = 0.5 * (1.0 - math.cos(math.pi * (p_lag / 0.42)))
    elif p_lag < 0.50:
        breath_lag = 1.0
    elif p_lag < 0.92:
        breath_lag = 0.5 * (1.0 + math.cos(math.pi * ((p_lag - 0.50) / 0.42)))
    else:
        breath_lag = 0.0

    # Subtle physiological secondary drift so consecutive breaths feel organic, not robotic
    mod = 1.0 + 0.08 * math.sin(2.0 * math.pi * float(t) * rate * 0.27)
    eff = breath * amp * mod
    eff_lag = breath_lag * amp * mod

    chest_scale = 1.0 + 0.018 * eff
    chest_dy = -3.4 * eff
    shoulder_dy = -2.8 * eff
    head_nod_dy = -1.3 * eff_lag + 0.35 * amp
    arm_dy = -2.2 * eff_lag
    cloth_sway = 1.15 * (eff_lag - 0.45 * amp)
    sx, sy = squash_stretch(0.011 * (eff - 0.35 * amp), max_delta=0.025)

    return dict(
        phase=round(_clamp01(breath), 4),
        chest_scale=round(chest_scale, 5),
        chest_dy=round(chest_dy, 3),
        shoulder_dy=round(shoulder_dy, 3),
        head_nod_dy=round(head_nod_dy, 3),
        squash_x=sx,
        squash_y=sy,
        arm_dy=round(arm_dy, 3),
        cloth_sway=round(cloth_sway, 3),
        rate=round(rate, 4),
    )


# Multi-script Indian phonetic groups for lip-sync (9 Indic scripts: Devanagari, Telugu, Kannada, Tamil, Malayalam, Bengali/Assamese, Gujarati, Odia, Gurmukhi)
_INDIC_AH = "अआा" "అఆా" "ಅಆಾ" "அஆா" "അആാ" "অআা" "અઆા" "ଅଆା" "ਅਆਾ"
_INDIC_EE = "इईएऐिीेै" "ఇఈఎఏఐిీెేై" "ಇಈಎಏಐಿೀೆೇೈ" "இஈஎஏஐிீெேை" "ഇഈഎഏഐിീെേൈ" "ইঈএঐিীেৈ" "ઇઈએઐિીેૈ" "ଇଈଏଐିୀେୈ" "ਇਈਏਐਿੀੇੈ"
_INDIC_OH = "उऊओऔुूोौ" "ఉఊఒఓఔుూొోౌ" "ಉಊಒಓಔುೂೊೋೌ" "உஊஒஓஔுூொோௌ" "ഉഊഒഓഔുൂൊോൗ" "উঊওঔুূোৌ" "ઉઊઓઔુૂોૌ" "ଉଊଓଔুૂୋୌ" "ਉਊਓਔੁੂੋੌ"
_INDIC_MM = "पफबभमव" "పఫబభమవ" "ಪಫಬಭಮವ" "பமவ" "പഫബഭമവ" "পফবভমবৱ" "પફબભમવ" "ପଫବଭମଵ" "ਪਫਬਭਮਵ"
_INDIC_VIRAMA = "्్್்്্્୍੍"
_INDIC_MATRAS = _INDIC_AH + _INDIC_EE + _INDIC_OH


def lipsync(text, t0=0.0, cps=11.0, rich=False):
    """Phoneme-aware lip-sync for Latin/English and 11+ regional Indian scripts
    (Devanagari, Telugu, Kannada, Tamil, Malayalam, Bengali, Gujarati, Odia).
    Maps vowels -> ah/oh/ee, bilabials -> mm, pauses on punctuation, and paces consonants
    naturally so speech cadence matches real speaking speed.
    Returns [(time, viseme), ...]."""
    out, t = [], t0
    step = 1.0 / max(1.0, cps)
    s = text.lower()
    i = 0
    n = len(s)
    prev_v = None
    while i < n:
        ch = s[i]
        # Digraphs first
        dig = s[i:i + 2]
        if dig in ("oo", "ou", "au"):
            v, dt = "oh", step * 1.15
            i += 2
        elif dig in ("ee", "ea", "ai", "ei"):
            v, dt = "ee", step * 1.15
            i += 2
        elif dig in ("aa", "ah"):
            v, dt = "ah", step * 1.2
            i += 2
        elif ch in "aä" or ch in _INDIC_AH:
            v, dt = "ah", step
            i += 1
        elif ch in "eiy" or ch in _INDIC_EE:
            v, dt = "ee", step
            i += 1
        elif ch in "ou" or ch in _INDIC_OH:
            v, dt = "oh", step
            i += 1
        elif ch in "bmpvw" or ch in _INDIC_MM:
            v, dt = "mm", step * 0.85
            i += 1
        elif ch in "szfx" and rich:
            v, dt = "grit", step * 0.75
            i += 1
        elif ch in ",;":
            v, dt = "mm", step * 1.6
            i += 1
        elif ch in ".!?।—":
            v, dt = "mm", step * 2.4
            i += 1
        elif ch == " ":
            v, dt = "mm", step * 0.75
            i += 1
        elif ch.isalpha():
            # Indic abugida consonants carry an inherent 'a' vowel unless followed by a virama/matra
            if 0x0900 <= ord(ch) <= 0x0D7F:
                nxt = s[i + 1] if i + 1 < n else ""
                if nxt not in _INDIC_VIRAMA and nxt not in _INDIC_MATRAS:
                    if prev_v != "ah":
                        out.append((round(t, 4), "ah"))
                        prev_v = "ah"
                    t += step * 0.75
                    i += 1
                    continue
            # Non-bilabial consonants advance time slightly (prevents words finishing too fast)
            t += step * 0.45
            i += 1
            continue
        else:
            i += 1
            continue
        # Avoid back-to-back duplicate "mm" unless separated by real time
        if v == "mm" and prev_v == "mm" and out:
            t += dt * 0.5
            continue
        out.append((round(t, 4), v))
        prev_v = v
        t += dt
    return out


def lipsync_from_words(words, default_cps=11.0, rich=False):
    """Generate time-aligned visemes directly from a words.json list:
    [{"word": "namaste", "start": 0.4, "end": 0.95}, ...] (I68)."""
    out = []
    for item in words:
        w = str(item.get("word", "")).strip()
        if not w:
            continue
        t0 = float(item.get("start", 0.0))
        t1 = float(item.get("end", t0 + max(0.12, len(w) / default_cps)))
        dur = max(0.06, t1 - t0)
        # estimate cps to fit the word cleanly inside [t0, t1]
        raw = lipsync(w, t0=0.0, cps=default_cps, rich=rich)
        if not raw:
            out.append((round(t0, 4), "ah"))
        else:
            span = max(1e-3, raw[-1][0] + 1.0 / default_cps)
            scale = dur / span
            for tt, v in raw:
                out.append((round(t0 + tt * scale, 4), v))
        out.append((round(t1, 4), "mm"))
    return out


def viseme_at(seq, t, default="smile"):
    cur = default
    for tt, v in seq:
        if tt <= t:
            cur = v
        else:
            break
    if seq and t > seq[-1][0] + 0.14:
        return default
    return cur


# ------------------------------------------------------------------ continuous co-articulated lip-sync
# Articulatory targets: (mouth_open [0..1], mouth_width [0.65..1.35], jaw_drop_px)
_VISEME_TARGETS = {
    "ah": (0.86, 1.04, 14.0),
    "oh": (0.64, 0.68, 10.5),
    "ee": (0.44, 1.32, 6.2),
    "mm": (0.04, 0.94, 0.5),
    "grit": (0.28, 1.24, 3.8),
    "sil": (0.0, 1.00, 0.0),
}
_INDIC_LONG_VOWELS = set("आाईीऊूओोऔौ" "ఆాఈీఊూఓోఔౌ" "ಆಾಈೀಊೂಓೋಔೌ" "ஆாஈீஊூஓோஔௌ" "ആാഈീഊൂഓോഔൗ" "আাঈীঊূওোঔৌ" "આાઈીઊૂઓોઔૌ" "ଆାଈୀଊୂଓୋଔୌ" "ਆਾਈੀਊੂਓੋਔੌ")
_LIPSYNC_SEG_CACHE = {}
_LIPSYNC_SEG_CACHE_MAX = 64


def _hann_cdf(u, h):
    """Exact analytical CDF of normalized raised-cosine (Hann) kernel on [-h, h]."""
    if u <= -h:
        return 0.0
    if u >= h:
        return 1.0
    r = u / h
    return 0.5 * (1.0 + r + math.sin(math.pi * r) / math.pi)


def _text_to_speech_segments(text, t0=0.0, cps=11.0):
    """Parse raw text (Latin/English + 9 Indic scripts) into timed speech segments:
    [(t_start, t_end, viseme, stress), ...], omitting silence pauses so the convolution
    envelope naturally closes to exact 0.0 on commas, periods, and inter-word pauses."""
    segs = []
    t = float(t0)
    step = 1.0 / max(1.0, float(cps))
    s = str(text or "").lower()
    i = 0
    n = len(s)
    word_start = True

    while i < n:
        ch = s[i]
        dig = s[i:i + 2]
        v = None
        dt = 0.0
        stress = 1.0

        if dig in ("oo", "ou", "au"):
            v, dt, stress = "oh", step * 1.18, 1.12
            i += 2
        elif dig in ("ee", "ea", "ai", "ei"):
            v, dt, stress = "ee", step * 1.18, 1.10
            i += 2
        elif dig in ("aa", "ah"):
            v, dt, stress = "ah", step * 1.24, 1.14
            i += 2
        elif ch in "aä" or ch in _INDIC_AH:
            v = "ah"
            dt = step * (1.14 if ch in _INDIC_LONG_VOWELS else 1.0)
            stress = 1.12 if (ch in _INDIC_LONG_VOWELS or word_start) else 1.0
            i += 1
        elif ch in "eiy" or ch in _INDIC_EE:
            v = "ee"
            dt = step * (1.12 if ch in _INDIC_LONG_VOWELS else 1.0)
            stress = 1.08 if (ch in _INDIC_LONG_VOWELS or word_start) else 0.96
            i += 1
        elif ch in "ou" or ch in _INDIC_OH:
            v = "oh"
            dt = step * (1.14 if ch in _INDIC_LONG_VOWELS else 1.0)
            stress = 1.10 if (ch in _INDIC_LONG_VOWELS or word_start) else 0.98
            i += 1
        elif ch in "bmpvw" or ch in _INDIC_MM:
            v, dt, stress = "mm", step * 0.78, 0.0
            i += 1
        elif ch in ",;":
            # Natural clause pause (dips cleanly toward silence)
            t += max(0.16, step * 1.9)
            word_start = True
            i += 1
            continue
        elif ch in ".!?।—":
            # Full sentence silence closure (reaches exact 0.0)
            t += max(0.28, step * 3.1)
            word_start = True
            i += 1
            continue
        elif ch.isspace():
            t += step * 0.65
            word_start = True
            i += 1
            continue
        elif ch.isalpha():
            # Indic abugida consonants carry an inherent 'a' vowel unless followed by a virama/matra
            if 0x0900 <= ord(ch) <= 0x0D7F:
                nxt = s[i + 1] if i + 1 < n else ""
                if nxt not in _INDIC_VIRAMA and nxt not in _INDIC_MATRAS:
                    v = "ah"
                    dt = step * 0.78
                    stress = 1.04 if word_start else 0.92
                    i += 1
                else:
                    # Consonant preceding explicit matra/virama: brief articulatory onset
                    t += step * 0.28
                    i += 1
                    continue
            else:
                t += step * 0.42
                i += 1
                continue
        else:
            i += 1
            continue

        if v is not None and dt > 0.0:
            segs.append((t, t + dt, v, stress))
            t += dt
            word_start = False

    return segs, t


def _words_to_speech_segments(words, t0=0.0, cps=11.0):
    """Build timed speech segments from a words.json array:
    [{"word": "namaste", "start": 0.4, "end": 0.95}, ...]."""
    segs = []
    max_end = float(t0)
    offset = float(t0)
    for item in words:
        if not isinstance(item, dict):
            continue
        raw_w = str(item.get("word", item.get("text", ""))).strip()
        if not raw_w:
            continue
        ws = float(item.get("start", item.get("t0", 0.0))) + offset
        we = float(item.get("end", item.get("t1", ws + max(0.12, len(raw_w) / max(1.0, cps))))) + offset
        dur = max(0.05, we - ws)
        # Strip trailing punctuation from active vocal span so punctuation pauses breathe naturally
        clean_w = raw_w.rstrip(",;.!?।—")
        if not clean_w:
            max_end = max(max_end, we)
            continue
        local_segs, local_end = _text_to_speech_segments(clean_w, t0=0.0, cps=cps)
        if not local_segs:
            segs.append((ws, we, "ah", 1.0))
        else:
            span = max(1e-4, local_end)
            scale = dur / span
            for a, b, v, st in local_segs:
                segs.append((ws + a * scale, ws + b * scale, v, st))
        max_end = max(max_end, we)
    segs.sort(key=lambda item: item[0])
    return segs, max_end


def _viseme_pairs_to_segments(pairs, cps=11.0):
    """Convert precomputed [(t, viseme), ...] sequence into continuous segments."""
    segs = []
    step = 1.0 / max(1.0, float(cps))
    valid = [(float(tt), str(v)) for tt, v in pairs]
    if not valid:
        return [], 0.0
    for idx, (tt, v) in enumerate(valid):
        nxt_t = valid[idx + 1][0] if idx + 1 < len(valid) else (tt + step)
        dur = max(0.02, min(nxt_t - tt, step * 1.8))
        if v == "sil":
            continue
        stress = 1.0 if v in ("ah", "oh", "ee") else 0.0
        segs.append((tt, tt + dur, v, stress))
    return segs, valid[-1][0] + step


def _resolve_speech_segments(text_or_words, t0=0.0, cps=11.0):
    """Cached segment resolver supporting raw str, words.json list/dict, or [(t, v)] pairs."""
    if text_or_words is None:
        return [], float(t0)
    if isinstance(text_or_words, dict) and "words" in text_or_words:
        text_or_words = text_or_words["words"]

    cache_key = None
    if isinstance(text_or_words, str):
        cache_key = ("str", text_or_words, float(t0), float(cps))
    elif isinstance(text_or_words, (list, tuple)):
        if not text_or_words:
            return [], float(t0)
        first = text_or_words[0]
        if isinstance(first, dict):
            sig = tuple(
                (str(d.get("word", d.get("text", ""))), float(d.get("start", d.get("t0", 0.0))), float(d.get("end", d.get("t1", 0.0))))
                for d in text_or_words if isinstance(d, dict)
            )
            cache_key = ("words", sig, float(t0), float(cps))
        elif isinstance(first, (list, tuple)) and len(first) == 2:
            sig = tuple((float(p[0]), str(p[1])) for p in text_or_words)
            cache_key = ("pairs", sig, float(cps))

    if cache_key is not None and cache_key in _LIPSYNC_SEG_CACHE:
        return _LIPSYNC_SEG_CACHE[cache_key]

    if isinstance(text_or_words, str):
        res = _text_to_speech_segments(text_or_words, t0=t0, cps=cps)
    elif isinstance(text_or_words, (list, tuple)) and isinstance(text_or_words[0], dict):
        res = _words_to_speech_segments(text_or_words, t0=t0, cps=cps)
    elif isinstance(text_or_words, (list, tuple)) and len(text_or_words[0]) == 2:
        res = _viseme_pairs_to_segments(text_or_words, cps=cps)
    else:
        res = ([], float(t0))

    if cache_key is not None:
        if len(_LIPSYNC_SEG_CACHE) >= _LIPSYNC_SEG_CACHE_MAX:
            _LIPSYNC_SEG_CACHE.clear()
        _LIPSYNC_SEG_CACHE[cache_key] = res
    return res


def lipsync_continuous(text_or_words, t, t0=0.0, cps=11.0, smooth_ms=55.0):
    """Continuous C1/C2-smooth co-articulated lip-sync using raised-cosine (Hann) envelopes.

    Supports:
      - Raw text strings in English/Latin + all 9 Indic scripts (Devanagari, Telugu, Kannada,
        Tamil, Malayalam, Bengali/Assamese, Gujarati, Odia, Gurmukhi).
      - `words.json` word-timestamp arrays (`[{"word": ..., "start": ..., "end": ...}, ...]`).
      - Precomputed `(t, viseme)` lists from `lipsync()` / `lipsync_from_words()`.

    Returns:
      {
        "mouth_open": 0.0..1.0,       # exact 0.0 in silence & full pauses
        "mouth_width": 0.65..1.35,    # narrow on 'oh', wide on 'ee', 1.0 in silence
        "mouth": "ah"|"oh"|"ee"|"mm", # dominant viseme for Figure(mouth=...)
        "jaw_drop": px,               # smooth vertical jaw displacement in design px
        "brow_dy": px,                # subtle prosodic brow lift (-px) on vocal stress
        "head_nod_dy": px,            # subtle lagged speech-cadence head nod (+px)
      }
    """
    segs, _ = _resolve_speech_segments(text_or_words, t0=t0, cps=cps)
    if not segs:
        return dict(mouth_open=0.0, mouth_width=1.0, mouth="mm", jaw_drop=0.0, brow_dy=0.0, head_nod_dy=0.0)

    t = float(t)
    # Raised-cosine half-width h = 2 * smooth_ms (in seconds) guarantees C2 smoothness and
    # bounded single-frame mouth_open delta (<0.32 at 24 fps for default smooth_ms=55.0).
    h = max(0.025, float(smooth_ms) * 2.0 / 1000.0)
    h_pros = h * 1.45
    t_nod = t - 0.025  # subtle 25ms speech-cadence follow lag on head nod

    # Fast exact silence exit when outside all active segments + prosody margins
    if t <= segs[0][0] - h_pros - 0.03 or t >= segs[-1][1] + h_pros + 0.03:
        return dict(mouth_open=0.0, mouth_width=1.0, mouth="mm", jaw_drop=0.0, brow_dy=0.0, head_nod_dy=0.0)

    w_total = 0.0
    m_open = 0.0
    m_width_num = 0.0
    jaw = 0.0
    v_weights = {"ah": 0.0, "oh": 0.0, "ee": 0.0, "mm": 0.0}
    brow_energy = 0.0
    nod_energy = 0.0

    for a, b, vis, stress in segs:
        # Early out once past the prosody support window
        if a > t + h_pros + 0.03:
            break
        if b < t - h_pros - 0.03:
            continue

        # Articulatory mouth/jaw envelope
        if b > t - h and a < t + h:
            w = _hann_cdf(t - a, h) - _hann_cdf(t - b, h)
            if w > 0.0:
                t_open, t_width, t_jaw = _VISEME_TARGETS.get(vis, _VISEME_TARGETS["ah"])
                w_total += w
                m_open += w * t_open * (0.94 + 0.08 * stress if vis in ("ah", "oh", "ee") else 1.0)
                m_width_num += w * t_width
                jaw += w * t_jaw * (0.94 + 0.08 * stress if vis in ("ah", "oh", "ee") else 1.0)
                v_key = vis if vis in v_weights else "ee"
                v_weights[v_key] += w

        # Prosodic brow & head-nod envelopes (smoother than jaw so face stays organic)
        if stress > 0.0:
            t_open = _VISEME_TARGETS.get(vis, _VISEME_TARGETS["ah"])[0]
            if b > t - h_pros and a < t + h_pros:
                wb = _hann_cdf(t - a, h_pros) - _hann_cdf(t - b, h_pros)
                if wb > 0.0:
                    brow_energy += wb * t_open * stress
            if b > t_nod - h_pros and a < t_nod + h_pros:
                wn = _hann_cdf(t_nod - a, h_pros) - _hann_cdf(t_nod - b, h_pros)
                if wn > 0.0:
                    nod_energy += wn * t_open * stress

    # Silence weight fills the remainder so mouth_width glides smoothly back to 1.0 in pauses
    w_sil = max(0.0, 1.0 - w_total)
    mouth_width = m_width_num + w_sil * 1.0

    # Clamp to guaranteed bounds and snap sub-1e-6 numerical dust to exact 0.0
    mouth_open = 0.0 if m_open < 1e-6 else min(1.0, m_open)
    mouth_width = max(0.65, min(1.35, mouth_width))
    jaw_drop = 0.0 if jaw < 1e-6 else min(18.0, jaw)
    brow_dy = 0.0 if brow_energy < 1e-6 else max(-6.5, -5.2 * min(1.25, brow_energy))
    head_nod_dy = 0.0 if nod_energy < 1e-6 else min(5.5, 4.2 * min(1.25, nod_energy))

    if mouth_open < 0.12:
        mouth = "mm"
    else:
        best_v = max(("ah", "oh", "ee"), key=lambda k: v_weights[k])
        if v_weights[best_v] <= 1e-6:
            mouth = "oh" if mouth_width < 0.85 else ("ee" if mouth_width > 1.15 else "ah")
        else:
            mouth = best_v

    return dict(
        mouth_open=round(mouth_open, 4),
        mouth_width=round(mouth_width, 4),
        mouth=mouth,
        jaw_drop=round(jaw_drop, 3),
        brow_dy=round(brow_dy, 3),
        head_nod_dy=round(head_nod_dy, 3),
    )


# ------------------------------------------------------------------ episode beat movement sequencer & channel compositing
_NEUTRAL_ONE_KEYS = frozenset({"squash_x", "squash_y", "scale_x", "mouth_width", "eye_pop"})
_DEFAULT_ADDITIVE_KEYS = frozenset({"head_nod_dy", "brow_dy"})


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_arm_list(v):
    return (
        isinstance(v, list)
        and len(v) > 0
        and hasattr(v[0], "upper")
        and hasattr(v[0], "fore")
        and hasattr(v[0], "sd")
    )


def _neutral_for(key, sample):
    if key in _NEUTRAL_ONE_KEYS and _is_num(sample):
        return 1.0
    if _is_num(sample):
        return 0.0
    if isinstance(sample, (tuple, list)) and sample and all(_is_num(x) for x in sample):
        return type(sample)(0.0 for _ in sample)
    return sample


def _blend_values(a, b, w):
    """Smoothly interpolate two channel values (scalars, tuples, legs/arms dicts, Arm lists, discrete)."""
    w = _clamp01(float(w))
    if w <= 0.0:
        return a
    if w >= 1.0:
        return b
    if isinstance(a, bool) or isinstance(b, bool):
        return b if w >= 0.5 else a
    if _is_num(a) and _is_num(b):
        return round(a + (b - a) * w, 4)
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)) and len(a) == len(b):
        if _is_arm_list(a) and _is_arm_list(b):
            return pose_blend(a, b, w, ease="linear")
        if a and all(_is_num(x) for x in a) and all(_is_num(y) for y in b):
            return type(a)(round(x + (y - x) * w, 4) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        out = {}
        for k in a:
            if k in b:
                out[k] = _blend_values(a[k], b[k], w)
            else:
                out[k] = a[k]
        for k in b:
            if k not in a:
                out[k] = b[k]
        return out
    return b if w >= 0.5 else a


def _add_values(base, delta, w, key=None):
    """Additively layer `delta` onto `base` scaled by weight `w`."""
    w = _clamp01(float(w))
    if w <= 0.0:
        return base
    if key in _NEUTRAL_ONE_KEYS and _is_num(base) and _is_num(delta):
        return round(base * (1.0 + (delta - 1.0) * w), 4)
    if _is_num(base) and _is_num(delta):
        return round(base + delta * w, 4)
    if (
        isinstance(base, (tuple, list))
        and isinstance(delta, (tuple, list))
        and len(base) == len(delta)
        and base
        and all(_is_num(x) for x in base)
        and all(_is_num(y) for y in delta)
    ):
        return type(base)(round(x + y * w, 4) for x, y in zip(base, delta))
    return _blend_values(base, delta, w)


def combine_channels(*layers, modes=None):
    """Composite multiple animation channel dicts cleanly with smooth weights and blend modes.

    Each entry in `layers` may be:
      - `dict`: channel values with weight=1.0, mode="override"
      - `(dict, weight)`: channel values blended by `weight` in [0, 1], mode="override"
      - `(dict, weight, mode)`: mode in ("override", "add")

    `modes`: optional dict mapping specific key names (e.g. `{"head_nod_dy": "add", "brow_dy": "add"}`)
    to force additive or override compositing per attribute.
    """
    out = {}
    key_modes = dict(modes) if modes else {}

    for layer in layers:
        if layer is None:
            continue
        if isinstance(layer, dict):
            ch, w, mode = layer, 1.0, "override"
        elif isinstance(layer, (tuple, list)):
            if len(layer) == 2:
                ch, w, mode = layer[0], float(layer[1]), "override"
            elif len(layer) >= 3:
                ch, w, mode = layer[0], float(layer[1]), str(layer[2])
            else:
                continue
        else:
            continue

        if not ch or w <= 0.0:
            continue
        w = _clamp01(w)

        for k, val in ch.items():
            if val is None:
                continue
            eff_mode = key_modes.get(k, mode)
            if k not in out:
                if w >= 1.0:
                    out[k] = val
                elif eff_mode == "add":
                    neutral = _neutral_for(k, val)
                    out[k] = _add_values(neutral, val, w, key=k)
                else:
                    neutral = _neutral_for(k, val)
                    out[k] = _blend_values(neutral, val, w)
            else:
                if eff_mode == "add":
                    out[k] = _add_values(out[k], val, w, key=k)
                else:
                    out[k] = _blend_values(out[k], val, w)

    return out


def _raised_cosine(u):
    u = _clamp01(u)
    return 0.5 * (1.0 - math.cos(math.pi * u))


class BeatSequencer:
    """Episode beat movement & speech sequencer with C1-smooth raised-cosine crossfades.

    Layers concurrent episode channels (default priority order:
    `locomotion -> action -> speech -> secondary`) across shot timestamps so characters can
    walk/run, perform upper-body combat/acting gestures, speak with co-articulated lip-sync,
    and carry spring-damped secondary cloth/hair/jewels simultaneously with zero popping.
    """

    DEFAULT_ORDER = ("locomotion", "action", "speech", "secondary")

    def __init__(self, channel_order=None, additive_keys=None):
        self._order = list(channel_order) if channel_order is not None else list(self.DEFAULT_ORDER)
        self._channels = {c: [] for c in self._order}
        self._additive_keys = set(_DEFAULT_ADDITIVE_KEYS if additive_keys is None else additive_keys)

    def add(self, channel, t0, t1, source, fade_in=0.25, fade_out=0.25,
            weight=1.0, mode="override", ease="cosine", name=None):
        """Schedule a movement/speech/action beat on `channel` over `[t0, t1]`.
        `source` is either a callable `fn(t) -> dict` or a static pose/channel dict."""
        if channel not in self._channels:
            self._channels[channel] = []
            self._order.append(channel)
        t0 = float(t0)
        t1 = max(t0, float(t1))
        beat = dict(
            t0=t0,
            t1=t1,
            source=source,
            fade_in=max(0.0, float(fade_in)),
            fade_out=max(0.0, float(fade_out)),
            weight=_clamp01(float(weight)),
            mode=str(mode),
            ease=str(ease),
            name=name,
        )
        self._channels[channel].append(beat)
        return self

    def add_speech(self, text_or_words, t0=0.0, t1=None, cps=11.0, smooth_ms=55.0,
                   fade_in=0.08, fade_out=0.12, channel="speech", weight=1.0, mode="override", name=None):
        """Convenience: schedule a continuous co-articulated speech beat on `channel`."""
        segs, end_t = _resolve_speech_segments(text_or_words, t0=t0, cps=cps)
        margin = max(0.05, float(smooth_ms) * 2.5 / 1000.0)
        eff_t0 = max(0.0, float(t0) - margin) if segs else float(t0)
        eff_t1 = float(t1) if t1 is not None else (end_t + margin)
        return self.add(
            channel=channel,
            t0=eff_t0,
            t1=max(eff_t0, eff_t1),
            source=lambda t: lipsync_continuous(text_or_words, t, t0=t0, cps=cps, smooth_ms=smooth_ms),
            fade_in=fade_in,
            fade_out=fade_out,
            weight=weight,
            mode=mode,
            name=name or "speech",
        )

    def add_secondary(self, t0, t1, head_tilt_fn=None, lean_fn=None, phase_fn=None,
                      amp=1.0, spring=True, fade_in=0.20, fade_out=0.20,
                      channel="secondary", weight=1.0, mode="override", name=None):
        """Convenience: schedule spring-damped secondary cloth/hair/braid/jewel motion on `channel`."""
        return self.add(
            channel=channel,
            t0=t0,
            t1=t1,
            source=lambda t: secondary_motion(
                t,
                head_tilt_fn=head_tilt_fn,
                lean_fn=lean_fn,
                phase=phase_fn(t) if callable(phase_fn) else None,
                amp=amp,
                spring=spring,
            ),
            fade_in=fade_in,
            fade_out=fade_out,
            weight=weight,
            mode=mode,
            name=name or "secondary",
        )

    @property
    def duration(self):
        mx = 0.0
        for beats in self._channels.values():
            for b in beats:
                if b["t1"] > mx:
                    mx = b["t1"]
        return mx

    def _envelope(self, beat, t):
        t0, t1 = beat["t0"], beat["t1"]
        if t < t0 or t > t1:
            return 0.0
        dur = t1 - t0
        if dur <= 1e-9:
            return 1.0 if abs(t - t0) <= 1e-9 else 0.0

        fi = min(beat["fade_in"], dur * 0.5 if beat["fade_in"] + beat["fade_out"] > dur else beat["fade_in"])
        fo = min(beat["fade_out"], dur - fi)
        ease_name = beat["ease"]
        ease_fn = _raised_cosine if ease_name in ("cosine", "raised_cosine") else EASE.get(ease_name, _raised_cosine)

        env = 1.0
        if fi > 1e-6 and t < t0 + fi:
            env = min(env, ease_fn((t - t0) / fi))
        if fo > 1e-6 and t > t1 - fo:
            env = min(env, ease_fn((t1 - t) / fo))
        return _clamp01(env)

    @staticmethod
    def _eval_source(source, t):
        if callable(source):
            res = source(t)
            return res if isinstance(res, dict) else {}
        return dict(source) if isinstance(source, dict) else {}

    def channel_at(self, channel, t):
        """Evaluate a single channel at time `t`, crossfading overlapping beats cleanly.
        Returns `(merged_dict, effective_weight, dominant_mode)` or `None` if inactive."""
        beats = self._channels.get(channel)
        if not beats:
            return None
        active = []
        for b in beats:
            env = self._envelope(b, t)
            w = env * b["weight"]
            if w > 1e-6:
                active.append((b, w))
        if not active:
            return None

        if len(active) == 1:
            b, w = active[0]
            return (self._eval_source(b["source"], t), min(1.0, w), b["mode"])

        # Normalize overlapping beats on the same channel so crossfades never dip or pop
        b0, w0 = active[0]
        acc = self._eval_source(b0["source"], t)
        acc_w = w0
        best_b, best_w = b0, w0

        for b, w in active[1:]:
            d = self._eval_source(b["source"], t)
            frac = w / (acc_w + w)
            acc = combine_channels((acc, 1.0, "override"), (d, frac, "override"))
            acc_w += w
            if w > best_w:
                best_b, best_w = b, w

        return (acc, min(1.0, acc_w), best_b["mode"])

    def at(self, t, base=None):
        """Evaluate and composite all active channels at timestamp `t` into one pose/control dict."""
        layers = []
        if base:
            layers.append((dict(base), 1.0, "override"))

        for idx, ch_name in enumerate(self._order):
            res = self.channel_at(ch_name, t)
            if res is None:
                continue
            ch_dict, w, mode = res
            if idx == 0 and not base:
                # First active base channel sets initial pose cleanly
                layers.append((ch_dict, w, mode))
            else:
                layers.append((ch_dict, w, mode))

        key_modes = {k: "add" for k in self._additive_keys}
        # Only apply additive_keys when compositing layers after the first layer
        if len(layers) <= 1:
            return combine_channels(*layers)

        out = combine_channels(layers[0])
        for layer in layers[1:]:
            out = combine_channels((out, 1.0, "override"), layer, modes=key_modes)
        return out



# ------------------------------------------------------------------ walk, run, turn, kneel/sit locomotion engine
GAIT_STYLES = {
    "neutral": dict(
        stride_scale=1.00, amp=120.0, hip_h=516.0, lift_h=64.0,
        bob_amp=8.0, lean_base=2.5, lean_amp=1.3,
        arm_base=10.0, arm_amp=18.0, elbow_bias=18.0, elbow_amp=16.0, wrist_amp=12.0,
        heel_deg=18.0, toe_deg=24.0, flat_start=0.22, flat_end=0.74,
        squash_int=0.030, head_nod_amp=2.2, twist_amp=5.0, sway_amp=3.2,
    ),
    "royal": dict(
        stride_scale=1.10, amp=132.0, hip_h=528.0, lift_h=54.0,
        bob_amp=3.2, lean_base=-1.5, lean_amp=0.5,
        arm_base=6.0, arm_amp=10.5, elbow_bias=12.0, elbow_amp=8.0, wrist_amp=6.0,
        heel_deg=14.0, toe_deg=20.0, flat_start=0.20, flat_end=0.76,
        squash_int=0.014, head_nod_amp=0.8, twist_amp=3.0, sway_amp=2.2,
    ),
    "sneak": dict(
        stride_scale=0.76, amp=91.2, hip_h=454.0, lift_h=94.0,
        bob_amp=-4.5, lean_base=11.5, lean_amp=2.6,
        arm_base=22.0, arm_amp=11.0, elbow_bias=52.0, elbow_amp=12.0, wrist_amp=14.0,
        heel_deg=-5.0, toe_deg=26.0, flat_start=0.24, flat_end=0.72,
        squash_int=0.026, head_nod_amp=1.8, twist_amp=7.0, sway_amp=2.4,
    ),
    "heroic": dict(
        stride_scale=1.16, amp=139.2, hip_h=510.0, lift_h=80.0,
        bob_amp=10.5, lean_base=4.8, lean_amp=1.9,
        arm_base=14.0, arm_amp=28.0, elbow_bias=24.0, elbow_amp=22.0, wrist_amp=14.0,
        heel_deg=22.0, toe_deg=30.0, flat_start=0.20, flat_end=0.72,
        squash_int=0.042, head_nod_amp=2.8, twist_amp=8.5, sway_amp=4.4,
    ),
    "elder": dict(
        stride_scale=0.58, amp=69.6, hip_h=494.0, lift_h=26.0,
        bob_amp=4.5, lean_base=9.0, lean_amp=1.6,
        arm_base=8.0, arm_amp=7.5, elbow_bias=30.0, elbow_amp=7.0, wrist_amp=5.0,
        heel_deg=7.0, toe_deg=11.0, flat_start=0.18, flat_end=0.78,
        squash_int=0.018, head_nod_amp=3.2, twist_amp=2.5, sway_amp=1.8,
    ),
    "child": dict(
        stride_scale=0.78, amp=93.6, hip_h=504.0, lift_h=86.0,
        bob_amp=13.5, lean_base=4.2, lean_amp=2.6,
        arm_base=16.0, arm_amp=30.0, elbow_bias=32.0, elbow_amp=24.0, wrist_amp=18.0,
        heel_deg=20.0, toe_deg=28.0, flat_start=0.20, flat_end=0.70,
        squash_int=0.048, head_nod_amp=4.0, twist_amp=7.5, sway_amp=4.8,
    ),
    "march": dict(
        stride_scale=1.06, amp=128.0, hip_h=522.0, lift_h=112.0,
        bob_amp=6.5, lean_base=0.8, lean_amp=0.8,
        arm_base=14.0, arm_amp=34.0, elbow_bias=16.0, elbow_amp=12.0, wrist_amp=8.0,
        heel_deg=20.0, toe_deg=26.0, flat_start=0.20, flat_end=0.74,
        squash_int=0.032, head_nod_amp=1.4, twist_amp=6.5, sway_amp=3.4,
    ),
    "royal_stride": dict(
        stride_scale=1.10, amp=132.0, hip_h=528.0, lift_h=54.0,
        bob_amp=3.2, lean_base=-1.5, lean_amp=0.5,
        arm_base=6.0, arm_amp=10.5, elbow_bias=12.0, elbow_amp=8.0, wrist_amp=6.0,
        heel_deg=14.0, toe_deg=20.0, flat_start=0.20, flat_end=0.76,
        squash_int=0.014, head_nod_amp=0.8, twist_amp=3.0, sway_amp=2.2,
    ),
}

_VIEW_YAW = {
    "front": 0.0,
    "3/4": 45.0,
    "3/4_r": 45.0,
    "three_quarter_r": 45.0,
    "three_quarter": 45.0,
    "side": 90.0,
    "side_r": 90.0,
    "profile": 90.0,
    "profile_r": 90.0,
    "right": 90.0,
    "3/4_l": -45.0,
    "three_quarter_l": -45.0,
    "side_l": -90.0,
    "profile_l": -90.0,
    "left": -90.0,
    "back_3/4_r": 135.0,
    "back_3/4_l": -135.0,
    "back": 180.0,
}


def _smoothstep(u):
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def walk_legs(phase, stride=1.0):
    """phase 0..1 = one full cycle (two steps). Frontal view with realistic weight bounce:
    contact-down / passing-up double-frequency bob, knee bend on lift, and hip tilt.
    Returns (legs dict for Figure(legs=...), body bob in design units, torso tilt degrees)."""
    a = math.sin(2.0 * math.pi * phase)
    lL = max(0.0, a) ** 0.85
    lR = max(0.0, -a) ** 0.85
    # Double-frequency vertical bob: lowest on contact (phase 0, 0.5), highest at passing (0.25, 0.75)
    bob = -11.0 * abs(a) + 3.0 * math.cos(4.0 * math.pi * phase)
    legs = {
        "L": dict(thigh=2.0 + 8.5 * a * stride, shin=-1.0 - 5.5 * a * stride - 4.0 * lL * stride, lift=lL),
        "R": dict(thigh=2.0 - 8.5 * a * stride, shin=-1.0 + 5.5 * a * stride - 4.0 * lR * stride, lift=lR),
    }
    return legs, bob, 2.0 * a


def _leg_ik(dx, h, L1=290.0, L2=250.0):
    """2-bone leg IK: foot at (dx, h) below hip (design units, +dx = walking direction).
    Knee bends toward the walking direction. Returns (thigh, shin) absolute degrees from straight down."""
    d = min(math.hypot(dx, h), L1 + L2 - 1.0)
    d = max(abs(L1 - L2) + 1.0, d)
    al = math.acos(max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d))))
    ph = math.atan2(dx, h)
    th = ph + al                       # knee forward
    kx, ky = L1 * math.sin(th), L1 * math.cos(th)
    sh = math.atan2(dx - kx, h - ky)
    return math.degrees(th), math.degrees(sh)


def _foot_roll_compensation(pitch_deg, r_heel=66.0, r_toe=58.0, ry=25.0):
    """Exact ankle (dx_comp, lf_comp) so the lowest sole contact point (heel for pitch<0,
    ball/toe for pitch>0) stays locked on the ground plane with zero slide or penetration."""
    th = math.radians(pitch_deg)
    c, s = math.cos(th), math.sin(th)
    if pitch_deg < 0.0:
        rx = -r_heel
    elif pitch_deg > 0.0:
        rx = r_toe
    else:
        return 0.0, 0.0
    dx_comp = -(rx * (c - 1.0) - ry * s)
    lf_comp = max(0.0, rx * s + ry * (c - 1.0))
    return dx_comp, lf_comp


def _arm_overlap(phase, direction, arm_base, arm_amp, elbow_bias, elbow_amp, wrist_amp,
                 elbow_lag=0.13, wrist_lag=0.22):
    """Contra-lateral arm swing with phase-delayed forearm/elbow and wrist follow-through.
    When Left leg is forward (phase=0), Right arm swings forward and Left arm swings back.
    Returns dict with Arm()-ready angles (arm_L, arm_R, elbow_L, elbow_R, wrist_L, wrist_R)
    plus backward-compatible (arm, arm_opp)."""
    d = 1.0 if direction >= 0 else -1.0
    # Forward-local upper-arm swing (+ = walking direction, - = trailing)
    # At phase=0 (L heel strike): R arm forward (+cos), L arm back (-cos)
    c_u = math.cos(2.0 * math.pi * phase)
    c_e = math.cos(2.0 * math.pi * (phase - elbow_lag))
    c_w = math.cos(2.0 * math.pi * (phase - wrist_lag))

    # Forward-local angles (+ = forward in walking direction)
    # Slight backward bias on back-swing so trailing arm separates cleanly from torso silhouette
    r_up_fwd = arm_base * 0.12 + arm_amp * c_u
    l_up_fwd = arm_base * 0.12 - arm_amp * c_u

    # Elbows bend crisply on forward swing and relax naturally on back swing (Disney overlap)
    r_fwd_k = 0.5 + 0.5 * c_e
    l_fwd_k = 0.5 - 0.5 * c_e
    r_el_fwd = r_up_fwd + max(4.0, elbow_bias * (0.35 + 0.65 * r_fwd_k) + elbow_amp * r_fwd_k)
    l_el_fwd = l_up_fwd + max(4.0, elbow_bias * (0.35 + 0.65 * l_fwd_k) + elbow_amp * l_fwd_k)

    # Wrists lag further behind forearms for soft Disney/anime overlap
    r_wr_fwd = r_el_fwd + wrist_amp * c_w
    l_wr_fwd = l_el_fwd - wrist_amp * c_w

    # Convert to crayon_human.Arm sign convention:
    # Arm("R", ...) has sd=+1 (+ = right); Arm("L", ...) has sd=-1 (+ = left)
    arm_R = round(d * r_up_fwd, 2)
    arm_L = round(-d * l_up_fwd, 2)
    elbow_R = round(d * r_el_fwd, 2)
    elbow_L = round(-d * l_el_fwd, 2)
    wrist_R = round(d * r_wr_fwd, 2)
    wrist_L = round(-d * l_wr_fwd, 2)

    # Backward-compatible scalar arm/arm_opp (matches legacy walk_profile convention)
    sw = math.sin(2.0 * math.pi * phase)
    arm_legacy = d * (arm_base + arm_amp * sw)
    arm_opp_legacy = d * (arm_base - arm_amp * sw)

    return dict(
        arm=round(arm_legacy, 2),
        arm_opp=round(arm_opp_legacy, 2),
        arm_L=arm_L,
        arm_R=arm_R,
        elbow_L=elbow_L,
        elbow_R=elbow_R,
        wrist_L=wrist_L,
        wrist_R=wrist_R,
    )


def walk_arms(wp, direction=1, hand="rest", ul=200, fl=198):
    """Build ready-to-render `[Arm('L', ...), Arm('R', ...)]` from a `walk_profile()` or `run_profile()` dict,
    using phase-delayed elbow follow-through and automatic near/far depth layering (`back=True` for far arm)."""
    from crayon_human import Arm
    d = 1 if direction >= 0 else -1
    return [
        Arm("L", wp["arm_L"], wp["elbow_L"], ul=ul, fl=fl, hand=hand, back=(d > 0)),
        Arm("R", wp["arm_R"], wp["elbow_R"], ul=ul, fl=fl, hand=hand, back=(d < 0)),
    ]


def walk_profile(phase, direction=1, amp=None, hip_h=None, lift_h=None, style="neutral"):
    """SIDE walk with zero-slide 3-phase foot-roll IK (heel_strike -> flat_plant -> toe_off),
    gait personalities, phase-delayed arm/elbow/wrist follow-through, pelvic/shoulder counter-rotation,
    head lag, and footfall squash-and-stretch.
    phase 0..1 = one cycle (two steps). direction +1 = right, -1 = left.
    style: 'neutral' | 'royal' | 'sneak' | 'heroic' | 'elder' | 'child'.
    Preserves 100% backward compatibility when `style` is omitted.
    Travel body by `walk_speed(phase_rate, amp=amp, style=style)` for zero foot sliding."""
    cfg = GAIT_STYLES.get(style, GAIT_STYLES["neutral"])
    d = 1 if direction >= 0 else -1
    eff_amp = float(cfg["amp"] if amp is None else amp)
    eff_hip_h = float(cfg["hip_h"] if hip_h is None else hip_h)
    eff_lift_h = float(cfg["lift_h"] if lift_h is None else lift_h)

    heel_deg = cfg["heel_deg"]
    toe_deg = cfg["toe_deg"]
    flat_start = cfg["flat_start"]
    flat_end = cfg["flat_end"]

    # Boundary compensations so swing connects with C0/C1 continuity to stance
    dx_hs, lf_hs = _foot_roll_compensation(-heel_deg)
    dx_to, lf_to = _foot_roll_compensation(toe_deg)

    def foot(p):
        p = p % 1.0
        if p < 0.5:
            # STANCE PHASE: zero-slide ground-locked roll (heel_strike -> flat_plant -> toe_off)
            u = p / 0.5
            dx_ground = eff_amp * (1.0 - 2.0 * u)
            if u < flat_start:
                k = _smoothstep(u / max(1e-4, flat_start))
                pitch = -heel_deg * (1.0 - k)
                stage = "heel_strike"
                toe_bend = 0.0
            elif u <= flat_end:
                pitch = 0.0
                stage = "flat_plant"
                toe_bend = 0.0
            else:
                k = _smoothstep((u - flat_end) / max(1e-4, 1.0 - flat_end))
                pitch = toe_deg * k
                stage = "toe_off"
                toe_bend = k
            dx_c, lf_c = _foot_roll_compensation(pitch)
            roll_meta = dict(
                stage=stage,
                angle=round(pitch, 2),
                toe_bend=round(toe_bend, 3),
                heel_lift=round(lf_c if pitch > 0.0 else 0.0, 2),
                ground_contact=True,
                contact_x=round(dx_ground, 2),
            )
            return dx_ground + dx_c, lf_c, pitch, 0.0, roll_meta

        # SWING PHASE: smooth passing arc with trailing toe follow-through & heel-strike anticipation
        u = (p - 0.5) / 0.5
        e = _smoothstep(u)
        dx_start = -eff_amp + dx_to
        dx_end = eff_amp + dx_hs
        dx = dx_start + (dx_end - dx_start) * e

        # Asymmetric passing lift peaking slightly before mid-swing (u ~ 0.44) for crisp toe clearance
        arc = (math.sin(math.pi * u) ** 0.85) * (1.0 + 0.14 * math.sin(2.0 * math.pi * u))
        lf_base = lf_to * (1.0 - e) + lf_hs * e
        lf = lf_base + eff_lift_h * max(0.0, arc)

        # Foot pitch smoothly transitions from +toe_deg (trailing drag) through neutral to -heel_deg (anticipation)
        if u < 0.35:
            k = _smoothstep(u / 0.35)
            pitch = toe_deg * (1.0 - 0.72 * k)
        else:
            k = _smoothstep((u - 0.35) / 0.65)
            pitch = (toe_deg * 0.28) * (1.0 - k) + (-heel_deg) * k

        lift_norm = _clamp01((lf - lf_base) / max(1.0, eff_lift_h)) * 0.62
        roll_meta = dict(
            stage="swing",
            angle=round(pitch, 2),
            toe_bend=round(max(0.0, 0.35 * (1.0 - u)), 3),
            heel_lift=round(lf, 2),
            ground_contact=False,
            contact_x=round(dx, 2),
        )
        return dx, lf, pitch, lift_norm, roll_meta

    out = {}
    for name, off in (("L", 0.0), ("R", 0.5)):
        out[name] = foot((phase + off) % 1.0)

    # Double-frequency vertical bob: lowest slightly after contact (weight acceptance), highest at passing
    hbob = -cfg["bob_amp"] * math.cos(4.0 * math.pi * (phase - 0.06))
    h = eff_hip_h + hbob

    legs = {"profile": d}
    foot_roll_bundle = {}
    for name, (dx, lf, pitch, lift_norm, roll_meta) in out.items():
        th, sh = _leg_ik(dx, h - lf)
        legs[name] = dict(
            thigh=round(d * th, 2),
            shin=round(d * sh, 2),
            foot=round(pitch, 2),
            lift=round(lift_norm, 3),
            foot_roll=roll_meta,
        )
        foot_roll_bundle[name] = roll_meta

    sw_lag = math.sin(2.0 * math.pi * (phase - 0.14))
    tilt = d * (cfg["lean_base"] + cfg["lean_amp"] * math.sin(4.0 * math.pi * phase))
    sx, sy = footfall_squash(phase, intensity=cfg["squash_int"])

    # Overlapping arm follow-through (upper + elbow + wrist)
    arms_data = _arm_overlap(
        phase, d,
        cfg["arm_base"], cfg["arm_amp"],
        cfg["elbow_bias"], cfg["elbow_amp"], cfg["wrist_amp"],
    )

    # Pelvic/shoulder counter-rotation & phase-lagged head stabilization
    torso_twist = round(-d * cfg["twist_amp"] * math.cos(2.0 * math.pi * phase), 2)
    head_lag = round(d * (cfg["lean_base"] * 0.25 + cfg["lean_amp"] * 0.65 * math.sin(4.0 * math.pi * (phase - 0.12))
                          - 0.22 * cfg["twist_amp"] * math.cos(2.0 * math.pi * (phase - 0.14))), 2)

    return dict(
        legs=legs,
        bob=round(eff_hip_h - 540.0 + hbob, 2),
        arm=arms_data["arm"],
        arm_opp=arms_data["arm_opp"],
        arm_L=arms_data["arm_L"],
        arm_R=arms_data["arm_R"],
        elbow_L=arms_data["elbow_L"],
        elbow_R=arms_data["elbow_R"],
        wrist_L=arms_data["wrist_L"],
        wrist_R=arms_data["wrist_R"],
        tilt=round(tilt, 2),
        torso_twist=torso_twist,
        head_lag=head_lag,
        sway=round(-d * cfg["sway_amp"] * sw_lag, 2),
        pallu_sway=round(-d * (cfg["sway_amp"] * 1.35 + cfg["sway_amp"] * 1.05 * sw_lag), 2),
        head_nod_dy=round(cfg["head_nod_amp"] * (1.0 - math.cos(4.0 * math.pi * (phase - 0.08))), 2),
        squash_x=sx,
        squash_y=sy,
        foot_roll=foot_roll_bundle,
        style=style,
        stride_per_cycle=round(4.0 * eff_amp, 2),
    )


def run_profile(phase, direction=1, amp=165.0, hip_h=488.0, lift_h=125.0):
    """Energetic side-view run cycle with TRUE airborne flight phase (both feet clear ground),
    zero-slide contact foot-roll IK, forward sprint lean, phase-delayed pumping elbows/wrists,
    pelvic/shoulder counter-rotation, and expressive impact squash-and-stretch."""
    d = 1 if direction >= 0 else -1
    eff_amp = float(amp)
    eff_hip_h = float(hip_h)
    eff_lift_h = float(lift_h)

    stance_frac = 0.36  # 36% ground contact per foot -> two 14% airborne flight phases!
    heel_deg = 12.0     # midfoot/slight-heel strike for running
    toe_deg = 34.0      # powerful plantarflexion push-off
    dx_hs, lf_hs = _foot_roll_compensation(-heel_deg)
    dx_to, lf_to = _foot_roll_compensation(toe_deg)

    # Half-cycle phase in [0, 0.5): stance is [0, stance_frac], flight is [stance_frac, 0.5)
    p_half = phase % 0.5
    in_flight = p_half >= stance_frac
    if in_flight:
        u_fl = (p_half - stance_frac) / max(1e-4, 0.5 - stance_frac)
        flight_h = 46.0 * (4.0 * u_fl * (1.0 - u_fl))
        hbob_st = 6.0 * math.cos(math.pi * u_fl)
    else:
        u_st = p_half / stance_frac
        flight_h = 0.0
        # Weight compression lowest at u_st ~ 0.42, rising cleanly into takeoff at u_st = 1.0
        hbob_st = -18.0 * math.sin(math.pi * u_st) + 6.0 * (2.0 * u_st - 1.0)

    h_ik = eff_hip_h + hbob_st

    def foot(p):
        p = p % 1.0
        if p < stance_frac:
            u = p / stance_frac
            dx_ground = eff_amp * (1.0 - 2.0 * u)
            if u < 0.18:
                k = _smoothstep(u / 0.18)
                pitch = -heel_deg * (1.0 - k)
                stage = "heel_strike"
                toe_bend = 0.0
            elif u <= 0.62:
                pitch = 0.0
                stage = "flat_plant"
                toe_bend = 0.0
            else:
                k = _smoothstep((u - 0.62) / 0.38)
                pitch = toe_deg * k
                stage = "toe_off"
                toe_bend = k
            dx_c, lf_c = _foot_roll_compensation(pitch)
            roll_meta = dict(
                stage=stage,
                angle=round(pitch, 2),
                toe_bend=round(toe_bend, 3),
                heel_lift=round(lf_c if pitch > 0.0 else 0.0, 2),
                ground_contact=True,
                contact_x=round(dx_ground, 2),
            )
            return dx_ground + dx_c, lf_c, pitch, 0.0, roll_meta

        # SWING / AIRBORNE PHASE
        u = (p - stance_frac) / (1.0 - stance_frac)
        e = _smoothstep(u)
        dx_start = -eff_amp + dx_to
        dx_end = eff_amp + dx_hs
        dx = dx_start + (dx_end - dx_start) * e

        # High heel-kick recovery early in swing, driving knee forward late in swing
        arc = (math.sin(math.pi * u) ** 0.78) * (1.0 + 0.18 * math.sin(2.0 * math.pi * u))
        lf_base = lf_to * (1.0 - e) + lf_hs * e
        lf = lf_base + eff_lift_h * max(0.0, arc)

        if u < 0.32:
            k = _smoothstep(u / 0.32)
            pitch = toe_deg * (1.0 - 0.65 * k)
        else:
            k = _smoothstep((u - 0.32) / 0.68)
            pitch = (toe_deg * 0.35) * (1.0 - k) + (-heel_deg) * k

        lift_norm = _clamp01((lf - lf_base) / max(1.0, eff_lift_h)) * 0.85
        roll_meta = dict(
            stage="flight" if in_flight else "swing",
            angle=round(pitch, 2),
            toe_bend=round(max(0.0, 0.4 * (1.0 - u)), 3),
            heel_lift=round(lf + flight_h, 2),
            ground_contact=False,
            contact_x=round(dx, 2),
        )
        return dx, lf, pitch, lift_norm, roll_meta

    out = {}
    for name, off in (("L", 0.0), ("R", 0.5)):
        out[name] = foot((phase + off) % 1.0)

    legs = {"profile": d}
    foot_roll_bundle = {}
    for name, (dx, lf, pitch, lift_norm, roll_meta) in out.items():
        th, sh = _leg_ik(dx, h_ik - lf)
        legs[name] = dict(
            thigh=round(d * th, 2),
            shin=round(d * sh, 2),
            foot=round(pitch, 2),
            lift=round(max(lift_norm, 0.22 if in_flight else 0.0), 3),
            foot_roll=roll_meta,
        )
        foot_roll_bundle[name] = roll_meta

    # Strong pumping runner arms with ~75-95 deg bent elbows & lagged wrists
    arms_data = _arm_overlap(
        phase, d,
        arm_base=12.0, arm_amp=42.0,
        elbow_bias=46.0, elbow_amp=28.0, wrist_amp=16.0,
        elbow_lag=0.11, wrist_lag=0.20,
    )

    tilt = d * (10.5 + 2.6 * math.sin(4.0 * math.pi * phase))
    torso_twist = round(-d * 10.5 * math.cos(2.0 * math.pi * phase), 2)
    head_lag = round(d * (3.0 + 1.8 * math.sin(4.0 * math.pi * (phase - 0.12))), 2)
    sw_lag = math.sin(2.0 * math.pi * (phase - 0.12))

    # Squash on landing/compression, stretch on flight launch
    sq_amt = 0.048 * (flight_h / 46.0) if in_flight else -0.052 * math.sin(math.pi * (p_half / stance_frac))
    sx, sy = squash_stretch(sq_amt, max_delta=0.075)

    stride_per_cycle = round(2.0 * eff_amp / stance_frac, 2)

    return dict(
        legs=legs,
        bob=round(eff_hip_h - 540.0 + hbob_st + flight_h, 2),
        arm=arms_data["arm"],
        arm_opp=arms_data["arm_opp"],
        arm_L=arms_data["arm_L"],
        arm_R=arms_data["arm_R"],
        elbow_L=arms_data["elbow_L"],
        elbow_R=arms_data["elbow_R"],
        wrist_L=arms_data["wrist_L"],
        wrist_R=arms_data["wrist_R"],
        tilt=round(tilt, 2),
        torso_twist=torso_twist,
        head_lag=head_lag,
        sway=round(-d * (5.5 + 4.0 * sw_lag), 2),
        pallu_sway=round(-d * (8.5 + 5.5 * sw_lag), 2),
        head_nod_dy=round(3.6 * (1.0 - math.cos(4.0 * math.pi * (phase - 0.08))), 2),
        squash_x=sx,
        squash_y=sy,
        foot_roll=foot_roll_bundle,
        flight=in_flight,
        flight_height=round(flight_h, 2),
        style="run",
        stride_per_cycle=stride_per_cycle,
    )


GAIT_NAMES = ("idle", "walk", "run", "sprint", "sneak", "march", "royal_stride")

_GAIT_ALIASES = {
    "idle": "idle",
    "stand": "idle",
    "rest": "idle",
    "walk": "walk",
    "neutral": "walk",
    "run": "run",
    "jog": "run",
    "sprint": "sprint",
    "dash": "sprint",
    "sneak": "sneak",
    "stealth": "sneak",
    "march": "march",
    "royal_stride": "royal_stride",
    "royal": "royal_stride",
    "heroic": "heroic",
    "elder": "elder",
    "child": "child",
}


def _eval_gait_state(gait_name, phase, direction=1):
    """Evaluate raw continuous foot/hip/arm/torso kinematics for any named locomotion gait.
    Used by `gait_blend()` so any pair of gaits blends smoothly via exact 2-bone leg IK."""
    d = 1 if direction >= 0 else -1
    key = _GAIT_ALIASES.get(str(gait_name).strip().lower().replace(" ", "_"), "walk")
    ph = float(phase)

    if key == "idle":
        eff_hip_h = 534.0
        hbob = -1.6 * math.cos(2.0 * math.pi * ph)
        h_ik = eff_hip_h + hbob
        # Subtle relaxed stance separation so feet sit naturally on ground without overlap
        sw = math.sin(2.0 * math.pi * ph)
        feet = {
            "L": (20.0 + 1.5 * sw, 0.0, 0.0, 0.0, True, "flat_plant"),
            "R": (-20.0 + 1.5 * sw, 0.0, 0.0, 0.0, True, "flat_plant"),
        }
        arms_data = _arm_overlap(
            ph, d,
            arm_base=3.0, arm_amp=2.2,
            elbow_bias=9.0, elbow_amp=2.5, wrist_amp=1.5,
        )
        sq_amt = 0.007 * math.sin(2.0 * math.pi * ph)
        return dict(
            feet=feet,
            h_ik=h_ik,
            flight_h=0.0,
            in_flight=False,
            bob=eff_hip_h - 540.0 + hbob,
            arms=arms_data,
            tilt=d * (0.4 + 0.35 * sw),
            torso_twist=-d * 0.8 * math.cos(2.0 * math.pi * ph),
            head_lag=d * 0.25 * sw,
            sway=-d * 0.9 * math.sin(2.0 * math.pi * (ph - 0.14)),
            pallu_sway=-d * 1.4 * math.sin(2.0 * math.pi * (ph - 0.18)),
            head_nod_dy=0.6 * (1.0 - math.cos(2.0 * math.pi * (ph - 0.08))),
            sq_amt=sq_amt,
            stride_per_cycle=0.0,
            name="idle",
        )

    if key in ("run", "sprint"):
        if key == "sprint":
            eff_amp = 205.0
            eff_hip_h = 468.0
            eff_lift_h = 158.0
            stance_frac = 0.28
            flight_amp = 66.0
            heel_deg = 6.0
            toe_deg = 40.0
            lean_base, lean_amp = 17.5, 3.4
            arm_base, arm_amp = 16.0, 56.0
            elbow_bias, elbow_amp, wrist_amp = 62.0, 34.0, 20.0
            twist_amp = 13.5
            sway_base, sway_amp = 7.5, 5.4
            nod_amp = 4.6
            sq_fl, sq_st = 0.062, -0.068
        else:
            eff_amp = 165.0
            eff_hip_h = 488.0
            eff_lift_h = 125.0
            stance_frac = 0.36
            flight_amp = 46.0
            heel_deg = 12.0
            toe_deg = 34.0
            lean_base, lean_amp = 10.5, 2.6
            arm_base, arm_amp = 12.0, 42.0
            elbow_bias, elbow_amp, wrist_amp = 46.0, 28.0, 16.0
            twist_amp = 10.5
            sway_base, sway_amp = 5.5, 4.0
            nod_amp = 3.6
            sq_fl, sq_st = 0.048, -0.052

        dx_hs, lf_hs = _foot_roll_compensation(-heel_deg)
        dx_to, lf_to = _foot_roll_compensation(toe_deg)
        p_half = ph % 0.5
        in_flight = p_half >= stance_frac
        if in_flight:
            u_fl = (p_half - stance_frac) / max(1e-4, 0.5 - stance_frac)
            flight_h = flight_amp * (4.0 * u_fl * (1.0 - u_fl))
            hbob_st = 6.0 * math.cos(math.pi * u_fl)
        else:
            u_st = p_half / stance_frac
            flight_h = 0.0
            hbob_st = -18.0 * math.sin(math.pi * u_st) + 6.0 * (2.0 * u_st - 1.0)
        h_ik = eff_hip_h + hbob_st

        def _run_foot(p):
            p = p % 1.0
            if p < stance_frac:
                u = p / stance_frac
                dx_ground = eff_amp * (1.0 - 2.0 * u)
                if u < 0.18:
                    k = _smoothstep(u / 0.18)
                    pitch = -heel_deg * (1.0 - k)
                    stage = "heel_strike"
                elif u <= 0.62:
                    pitch = 0.0
                    stage = "flat_plant"
                else:
                    k = _smoothstep((u - 0.62) / 0.38)
                    pitch = toe_deg * k
                    stage = "toe_off"
                dx_c, lf_c = _foot_roll_compensation(pitch)
                return dx_ground + dx_c, lf_c, pitch, 0.0, True, stage

            u = (p - stance_frac) / (1.0 - stance_frac)
            e = _smoothstep(u)
            dx = (-eff_amp + dx_to) + ((eff_amp + dx_hs) - (-eff_amp + dx_to)) * e
            arc = (math.sin(math.pi * u) ** 0.78) * (1.0 + 0.18 * math.sin(2.0 * math.pi * u))
            lf_base = lf_to * (1.0 - e) + lf_hs * e
            lf = lf_base + eff_lift_h * max(0.0, arc)
            if u < 0.32:
                k = _smoothstep(u / 0.32)
                pitch = toe_deg * (1.0 - 0.65 * k)
            else:
                k = _smoothstep((u - 0.32) / 0.68)
                pitch = (toe_deg * 0.35) * (1.0 - k) + (-heel_deg) * k
            lift_norm = max(_clamp01((lf - lf_base) / max(1.0, eff_lift_h)) * 0.85, 0.22 if in_flight else 0.0)
            return dx, lf, pitch, lift_norm, False, ("flight" if in_flight else "swing")

        feet = {
            "L": _run_foot(ph % 1.0),
            "R": _run_foot((ph + 0.5) % 1.0),
        }
        arms_data = _arm_overlap(
            ph, d,
            arm_base=arm_base, arm_amp=arm_amp,
            elbow_bias=elbow_bias, elbow_amp=elbow_amp, wrist_amp=wrist_amp,
            elbow_lag=0.11, wrist_lag=0.20,
        )
        sw_lag = math.sin(2.0 * math.pi * (ph - 0.12))
        sq_amt = sq_fl * (flight_h / max(1.0, flight_amp)) if in_flight else sq_st * math.sin(math.pi * (p_half / stance_frac))
        return dict(
            feet=feet,
            h_ik=h_ik,
            flight_h=flight_h,
            in_flight=in_flight,
            bob=eff_hip_h - 540.0 + hbob_st + flight_h,
            arms=arms_data,
            tilt=d * (lean_base + lean_amp * math.sin(4.0 * math.pi * ph)),
            torso_twist=-d * twist_amp * math.cos(2.0 * math.pi * ph),
            head_lag=d * (lean_base * 0.28 + lean_amp * 0.68 * math.sin(4.0 * math.pi * (ph - 0.12))),
            sway=-d * (sway_base + sway_amp * sw_lag),
            pallu_sway=-d * (sway_base * 1.55 + sway_amp * 1.38 * sw_lag),
            head_nod_dy=nod_amp * (1.0 - math.cos(4.0 * math.pi * (ph - 0.08))),
            sq_amt=sq_amt,
            stride_per_cycle=2.0 * eff_amp / stance_frac,
            name=key,
        )

    # Walk-family gaits: walk (neutral), sneak, march, royal_stride, heroic, elder, child
    style_key = "neutral" if key == "walk" else key
    cfg = GAIT_STYLES.get(style_key, GAIT_STYLES["neutral"])
    eff_amp = float(cfg["amp"])
    eff_hip_h = float(cfg["hip_h"])
    eff_lift_h = float(cfg["lift_h"])
    heel_deg = cfg["heel_deg"]
    toe_deg = cfg["toe_deg"]
    flat_start = cfg["flat_start"]
    flat_end = cfg["flat_end"]
    dx_hs, lf_hs = _foot_roll_compensation(-heel_deg)
    dx_to, lf_to = _foot_roll_compensation(toe_deg)

    def _walk_foot(p):
        p = p % 1.0
        if p < 0.5:
            u = p / 0.5
            dx_ground = eff_amp * (1.0 - 2.0 * u)
            if u < flat_start:
                k = _smoothstep(u / max(1e-4, flat_start))
                pitch = -heel_deg * (1.0 - k)
                stage = "heel_strike"
            elif u <= flat_end:
                pitch = 0.0
                stage = "flat_plant"
            else:
                k = _smoothstep((u - flat_end) / max(1e-4, 1.0 - flat_end))
                pitch = toe_deg * k
                stage = "toe_off"
            dx_c, lf_c = _foot_roll_compensation(pitch)
            return dx_ground + dx_c, lf_c, pitch, 0.0, True, stage

        u = (p - 0.5) / 0.5
        e = _smoothstep(u)
        dx = (-eff_amp + dx_to) + ((eff_amp + dx_hs) - (-eff_amp + dx_to)) * e
        arc = (math.sin(math.pi * u) ** 0.85) * (1.0 + 0.14 * math.sin(2.0 * math.pi * u))
        lf_base = lf_to * (1.0 - e) + lf_hs * e
        lf = lf_base + eff_lift_h * max(0.0, arc)
        if u < 0.35:
            k = _smoothstep(u / 0.35)
            pitch = toe_deg * (1.0 - 0.72 * k)
        else:
            k = _smoothstep((u - 0.35) / 0.65)
            pitch = (toe_deg * 0.28) * (1.0 - k) + (-heel_deg) * k
        lift_norm = _clamp01((lf - lf_base) / max(1.0, eff_lift_h)) * 0.62
        return dx, lf, pitch, lift_norm, False, "swing"

    feet = {
        "L": _walk_foot(ph % 1.0),
        "R": _walk_foot((ph + 0.5) % 1.0),
    }
    hbob = -cfg["bob_amp"] * math.cos(4.0 * math.pi * (ph - 0.06))
    h_ik = eff_hip_h + hbob
    arms_data = _arm_overlap(
        ph, d,
        cfg["arm_base"], cfg["arm_amp"],
        cfg["elbow_bias"], cfg["elbow_amp"], cfg["wrist_amp"],
    )
    sw_lag = math.sin(2.0 * math.pi * (ph - 0.14))
    p_mod = ph % 1.0
    w_sq = -math.cos(4.0 * math.pi * (p_mod - 0.04))
    d1 = min(abs(p_mod - 0.04), abs(p_mod - 1.04))
    d2 = abs(p_mod - 0.54)
    impact = math.exp(-((min(d1, d2) / 0.075) ** 2))
    sq_amt = cfg["squash_int"] * (0.55 * w_sq - 0.75 * impact)

    return dict(
        feet=feet,
        h_ik=h_ik,
        flight_h=0.0,
        in_flight=False,
        bob=eff_hip_h - 540.0 + hbob,
        arms=arms_data,
        tilt=d * (cfg["lean_base"] + cfg["lean_amp"] * math.sin(4.0 * math.pi * ph)),
        torso_twist=-d * cfg["twist_amp"] * math.cos(2.0 * math.pi * ph),
        head_lag=d * (cfg["lean_base"] * 0.25 + cfg["lean_amp"] * 0.65 * math.sin(4.0 * math.pi * (ph - 0.12))
                      - 0.22 * cfg["twist_amp"] * math.cos(2.0 * math.pi * (ph - 0.14))),
        sway=-d * cfg["sway_amp"] * sw_lag,
        pallu_sway=-d * (cfg["sway_amp"] * 1.35 + cfg["sway_amp"] * 1.05 * sw_lag),
        head_nod_dy=cfg["head_nod_amp"] * (1.0 - math.cos(4.0 * math.pi * (ph - 0.08))),
        sq_amt=sq_amt,
        stride_per_cycle=4.0 * eff_amp,
        name=key,
    )


def gait_blend(gait_a, gait_b, u, phase=0.0, direction=1, ease="inout"):
    """Smoothly blend any two locomotion gaits (`idle`, `walk`, `run`, `sprint`, `sneak`,
    `march`, `royal_stride`, plus aliases `neutral`/`royal`/`heroic`/`elder`/`child`)
    across `u in [0..1]` with natural torso lean, arm-swing, vertical bounce, and exact
    2-bone leg IK interpolation so characters accelerate/decelerate with zero snap.

    Returns a `walk_profile()`/`run_profile()`-compatible dict ready for `Figure(legs=...)`,
    `walk_arms(gb, direction=...)`, and `wrap_squash_stretch(...)`."""
    d = 1 if direction >= 0 else -1
    u_c = _clamp01(float(u))
    ease_fn = EASE.get(ease, _smoothstep)
    k = _clamp01(ease_fn(u_c))

    sa = _eval_gait_state(gait_a, phase, direction=d)
    sb = _eval_gait_state(gait_b, phase, direction=d)

    def _lerp(va, vb):
        return va + (vb - va) * k

    h_ik = _lerp(sa["h_ik"], sb["h_ik"])
    flight_h = _lerp(sa["flight_h"], sb["flight_h"])
    in_flight = (flight_h > 4.0) or (sb["in_flight"] if k >= 0.5 else sa["in_flight"])

    legs = {"profile": d}
    foot_roll_bundle = {}
    for name in ("L", "R"):
        dx_a, lf_a, pit_a, ln_a, gc_a, st_a = sa["feet"][name]
        dx_b, lf_b, pit_b, ln_b, gc_b, st_b = sb["feet"][name]
        dx = _lerp(dx_a, dx_b)
        lf = _lerp(lf_a, lf_b)
        pitch = _lerp(pit_a, pit_b)
        lift_norm = _lerp(ln_a, ln_b)
        gc = (gc_b if k >= 0.5 else gc_a) and (lf < 2.5) and (flight_h < 2.5)
        stage = st_b if k >= 0.5 else st_a
        if not gc and stage in ("heel_strike", "flat_plant", "toe_off"):
            stage = "flight" if flight_h > 4.0 else "swing"

        th, sh = _leg_ik(dx, h_ik - lf)
        roll_meta = dict(
            stage=stage,
            angle=round(pitch, 2),
            toe_bend=round(_clamp01(pitch / 34.0) if pitch > 0.0 else 0.0, 3),
            heel_lift=round(lf + flight_h, 2),
            ground_contact=gc,
            contact_x=round(dx, 2),
        )
        legs[name] = dict(
            thigh=round(d * th, 2),
            shin=round(d * sh, 2),
            foot=round(pitch, 2),
            lift=round(lift_norm, 3),
            foot_roll=roll_meta,
        )
        foot_roll_bundle[name] = roll_meta

    aa, ab = sa["arms"], sb["arms"]
    sx, sy = squash_stretch(_lerp(sa["sq_amt"], sb["sq_amt"]), max_delta=0.085)

    return dict(
        legs=legs,
        bob=round(_lerp(sa["bob"], sb["bob"]), 2),
        arm=round(_lerp(aa["arm"], ab["arm"]), 2),
        arm_opp=round(_lerp(aa["arm_opp"], ab["arm_opp"]), 2),
        arm_L=round(_lerp(aa["arm_L"], ab["arm_L"]), 2),
        arm_R=round(_lerp(aa["arm_R"], ab["arm_R"]), 2),
        elbow_L=round(_lerp(aa["elbow_L"], ab["elbow_L"]), 2),
        elbow_R=round(_lerp(aa["elbow_R"], ab["elbow_R"]), 2),
        wrist_L=round(_lerp(aa["wrist_L"], ab["wrist_L"]), 2),
        wrist_R=round(_lerp(aa["wrist_R"], ab["wrist_R"]), 2),
        tilt=round(_lerp(sa["tilt"], sb["tilt"]), 2),
        torso_twist=round(_lerp(sa["torso_twist"], sb["torso_twist"]), 2),
        head_lag=round(_lerp(sa["head_lag"], sb["head_lag"]), 2),
        sway=round(_lerp(sa["sway"], sb["sway"]), 2),
        pallu_sway=round(_lerp(sa["pallu_sway"], sb["pallu_sway"]), 2),
        head_nod_dy=round(_lerp(sa["head_nod_dy"], sb["head_nod_dy"]), 2),
        squash_x=sx,
        squash_y=sy,
        foot_roll=foot_roll_bundle,
        flight=in_flight,
        flight_height=round(flight_h, 2),
        stride_per_cycle=round(_lerp(sa["stride_per_cycle"], sb["stride_per_cycle"]), 2),
        gait_a=sa["name"],
        gait_b=sb["name"],
        blend=round(k, 4),
        style=sb["name"] if k >= 0.5 else sa["name"],
    )


def _resolve_view_yaw(view):
    if isinstance(view, (int, float)):
        return float(view)
    key = str(view).strip().lower().replace(" ", "_")
    if key in _VIEW_YAW:
        return _VIEW_YAW[key]
    return 0.0


def _yaw_to_view_name(yaw):
    a = abs(yaw)
    if a < 22.5:
        return "front"
    if a < 67.5:
        return "3/4_R" if yaw > 0 else "3/4_L"
    if a < 112.5:
        return "side_R" if yaw > 0 else "side_L"
    if a < 157.5:
        return "back_3/4_R" if yaw > 0 else "back_3/4_L"
    return "back"


def turn_around(t, t0=0.0, dur=0.65, from_view="front", to_view="side_R",
                ease="snap", blink_on_turn=True):
    """Smooth eased front <-> 3/4 <-> side turnaround interpolation with head-lead,
    body follow-through, weight-shift dip, secondary hair/cloth lag, and automatic blink-on-turn!
    Views: 'front', '3/4_R'/'3/4', 'side_R'/'side', '3/4_L', 'side_L', 'back' (or yaw degrees).
    Returns dict(yaw, head_yaw, view, profile, flip, scale_x, gaze, blink, head_tilt,
                 head_nod_dy, tilt, dy, hair_sway, cloth_sway, pallu_sway, squash_x, squash_y, u)."""
    dur = max(0.08, float(dur))
    y0 = _resolve_view_yaw(from_view)
    y1 = _resolve_view_yaw(to_view)
    delta = y1 - y0
    # Shortest angular path
    while delta > 180.0:
        delta -= 360.0
    while delta < -180.0:
        delta += 360.0
    turn_dir = 1.0 if delta >= 0.0 else -1.0
    turn_mag = abs(delta)

    u = _clamp01((t - t0) / dur)
    ease_fn = EASE.get(ease, _ease_snap)

    # Head leads torso by ~10% of turn duration; torso follows; hair/cloth lag behind
    u_head = _clamp01((u * 1.12))
    u_body = u
    u_lag = _clamp01((u - 0.14) / 0.86) if u > 0.14 else 0.0

    k_head = ease_fn(u_head)
    k_body = ease_fn(u_body)
    k_lag = EASE["inout"](u_lag)

    head_yaw = y0 + delta * k_head
    yaw = y0 + delta * k_body
    lag_yaw = y0 + delta * k_lag

    # Angular velocity proxy for dynamic lean, sway, and blink
    bell = math.sin(math.pi * u) if (0.0 < u < 1.0) else 0.0
    mag_scale = min(1.0, turn_mag / 90.0)

    # Automatic blink-on-turn: peaks through the fastest mid-turn sweep (Disney classic!)
    if blink_on_turn and turn_mag >= 15.0 and 0.0 < u < 1.0:
        blink_peak = min(1.0, 0.45 + 0.55 * (turn_mag / 45.0))
        blink = round(blink_peak * pulse(u, 0.24, 0.34), 3)
    else:
        blink = 0.0

    # Subtle foreshortening scale_x: 1.0 at front (0 deg), ~0.86 at side (+/-90 deg), plus tiny mid-turn squeeze
    cos_y = abs(math.cos(math.radians(yaw)))
    scale_x = round((0.86 + 0.14 * cos_y) * (1.0 - 0.045 * bell * mag_scale), 4)

    # Eyes lead the turn strongly toward target direction
    gaze_x = round(max(-16.0, min(16.0, (head_yaw / 90.0) * 14.0 + turn_dir * 4.5 * bell * mag_scale)), 2)
    gaze_y = round(1.8 * bell * mag_scale, 2)

    # Arc dip on head & subtle weight-shift vertical dip during pivot
    head_nod_dy = round(9.0 * bell * mag_scale, 2)
    head_tilt = round(-turn_dir * 5.5 * bell * mag_scale, 2)
    tilt = round(turn_dir * 4.2 * bell * mag_scale, 2)
    dy = round(12.0 * (bell ** 1.3) * mag_scale, 2)

    # Lagged hair/cloth whip opposite to turn velocity
    whip = (yaw - lag_yaw) / max(15.0, turn_mag) if turn_mag > 1.0 else 0.0
    hair_sway = round(-turn_dir * 16.0 * abs(whip) * mag_scale, 2)
    cloth_sway = round(-turn_dir * 9.5 * abs(whip) * mag_scale, 2)
    pallu_sway = round(-turn_dir * 14.0 * abs(whip) * mag_scale, 2)

    sx, sy = squash_stretch(-0.032 * bell * mag_scale, max_delta=0.05)

    # Profile flag for crayon_human Figure(legs={"profile": ...})
    if abs(yaw) >= 62.0 and abs(yaw) <= 120.0:
        prof = 1 if yaw > 0 else -1
    else:
        prof = 0

    return dict(
        yaw=round(yaw, 2),
        head_yaw=round(head_yaw, 2),
        view=_yaw_to_view_name(yaw),
        profile=prof,
        flip=(yaw < -18.0),
        scale_x=scale_x,
        gaze=(gaze_x, gaze_y),
        blink=blink,
        head_tilt=head_tilt,
        head_nod_dy=head_nod_dy,
        tilt=tilt,
        dy=dy,
        hair_sway=hair_sway,
        cloth_sway=cloth_sway,
        pallu_sway=pallu_sway,
        squash_x=sx,
        squash_y=sy,
        u=round(u, 4),
    )


class HeadTurnKeyframe(tuple):
    """4-tuple `(view, facing, head_tilt, gaze_dx)` with rich natural turn attributes
    (`.blink`, `.head_nod_dy`, `.gaze`, `.yaw`, `.scale_x`, `.hair_sway`, `.cloth_sway`, `.u`)
    and `.to_figure_kwargs()` for direct `Figure(**kf.to_figure_kwargs())` rendering."""


    def __new__(cls, view, facing, head_tilt, gaze_dx, *, gaze_dy=0.0, blink=0.0,
                head_nod_dy=0.0, yaw=0.0, scale_x=1.0, hair_sway=0.0, cloth_sway=0.0, u=0.0):
        obj = super().__new__(cls, (view, facing, head_tilt, gaze_dx))
        obj.view = view
        obj.facing = facing
        obj.head_tilt = head_tilt
        obj.gaze_dx = gaze_dx
        obj.gaze_dy = gaze_dy
        obj.blink = blink
        obj.head_nod_dy = head_nod_dy
        obj.yaw = yaw
        obj.scale_x = scale_x
        obj.hair_sway = hair_sway
        obj.cloth_sway = cloth_sway
        obj.u = u
        return obj

    @property
    def gaze(self):
        return (self.gaze_dx, self.gaze_dy)

    def to_figure_kwargs(self):
        return dict(
            view=self.view,
            facing=self.facing,
            head_tilt=self.head_tilt,
            gaze=(self.gaze_dx, self.gaze_dy),
            blink=self.blink,
            head_nod_dy=self.head_nod_dy,
        )


def _canonical_turn_yaw(view, facing=1):
    """Map view name (`front`, `three_quarter`/`3/4`, `side`/`profile`, or `*_l`/`*_r`) to signed yaw."""
    d = 1.0 if facing >= 0 else -1.0
    if isinstance(view, (int, float)):
        return float(view)
    key = str(view).strip().lower().replace(" ", "_")
    if key == "front":
        return 0.0
    if key in ("three_quarter", "3/4", "quarter"):
        return 45.0 * d
    if key in ("side", "profile"):
        return 90.0 * d
    if key in ("three_quarter_r", "3/4_r"):
        return 45.0
    if key in ("three_quarter_l", "3/4_l"):
        return -45.0
    if key in ("side_r", "profile_r", "right"):
        return 90.0
    if key in ("side_l", "profile_l", "left"):
        return -90.0
    return _resolve_view_yaw(key)


def head_turn_view(u, start_view="front", end_view="side", facing=1, ease="snap", blink_on_turn=True):
    """Smooth `front -> three_quarter -> side` (or reverse/left-right) head-turn keyframe across `u in [0..1]`.
    Features eye-lead gaze anticipation, natural curved head-tilt arc, subtle downward head-nod arc,
    and an automatic natural mid-turn blink that masks the discrete view swap.

    Returns a `HeadTurnKeyframe` 4-tuple `(view, facing, head_tilt, gaze_dx)` that unpacks cleanly
    AND exposes `.blink`, `.head_nod_dy`, `.gaze`, `.yaw`, `.scale_x`, `.hair_sway`, `.cloth_sway`,
    `.u`, and `.to_figure_kwargs()`."""
    d_default = 1 if facing >= 0 else -1
    u_c = _clamp01(float(u))
    y0 = _canonical_turn_yaw(start_view, d_default)
    y1 = _canonical_turn_yaw(end_view, d_default)
    delta = y1 - y0
    while delta > 180.0:
        delta -= 360.0
    while delta < -180.0:
        delta += 360.0

    turn_dir = 1.0 if delta >= 0.0 else -1.0
    turn_mag = abs(delta)
    mag_scale = min(1.0, turn_mag / 90.0)

    ease_fn = EASE.get(ease, _ease_snap)
    k = _clamp01(ease_fn(u_c))
    yaw = y0 + delta * k

    # Discrete crayon_human Figure(view=...) state
    ay = abs(yaw)
    if ay < 24.0:
        view = "front"
    elif ay < 66.0:
        view = "three_quarter"
    else:
        view = "side"

    out_facing = 1 if yaw > 1e-3 else (-1 if yaw < -1e-3 else d_default)

    # Smooth arc bell curve peaking mid-turn (0 at endpoints u=0 and u=1)
    bell = math.sin(math.pi * u_c) if (0.0 < u_c < 1.0) else 0.0

    # Natural curved head-tilt dip into the turn (settles cleanly to 0 at endpoints)
    head_tilt = round(-turn_dir * 5.4 * bell * mag_scale, 2)

    # Eyes lead the head turn! Ramp up early (peaks near u~0.35), then relax cleanly into target view
    lead_env = math.sin(math.pi * (u_c ** 0.72)) if (0.0 < u_c < 1.0) else 0.0
    gaze_dx = round(max(-10.0, min(10.0, turn_dir * 9.0 * lead_env * mag_scale)), 2)
    gaze_dy = round(1.6 * bell * mag_scale, 2)

    # Natural mid-turn blink right across the view transition (peaks ~u=0.45..0.52)
    if blink_on_turn and turn_mag >= 15.0 and 0.0 < u_c < 1.0:
        blink_peak = min(1.0, 0.55 + 0.45 * (turn_mag / 45.0))
        blink = round(blink_peak * _blink_envelope((u_c - 0.30) / 0.36), 3)
    else:
        blink = 0.0

    # Subtle U-arc dip & secondary hair/cloth lag
    head_nod_dy = round(6.5 * bell * mag_scale, 2)
    cos_y = abs(math.cos(math.radians(yaw)))
    scale_x = round((0.90 + 0.10 * cos_y) * (1.0 - 0.03 * bell * mag_scale), 4)
    u_lag = _clamp01((u_c - 0.14) / 0.86) if u_c > 0.14 else 0.0
    lag_yaw = y0 + delta * EASE["inout"](u_lag)
    whip = (yaw - lag_yaw) / max(15.0, turn_mag) if turn_mag > 1.0 else 0.0
    hair_sway = round(-turn_dir * 14.0 * abs(whip) * mag_scale, 2)
    cloth_sway = round(-turn_dir * 7.5 * abs(whip) * mag_scale, 2)

    return HeadTurnKeyframe(
        view=view,
        facing=out_facing,
        head_tilt=head_tilt,
        gaze_dx=gaze_dx,
        gaze_dy=gaze_dy,
        blink=blink,
        head_nod_dy=head_nod_dy,
        yaw=round(yaw, 2),
        scale_x=scale_x,
        hair_sway=hair_sway,
        cloth_sway=cloth_sway,
        u=round(u_c, 4),
    )


def sit_stand(u, from_pose="stand", to_pose="seat"):
    """Smooth transition parameters between standing and seated poses (u in 0..1) (I62).
    Returns dict(pose, dy, lean, knee_bend, squash_x, squash_y) with anticipation lean & settle."""
    u = _clamp01(u)
    k = _ease_snap(u)
    sitting_down = (from_pose == "stand" and to_pose != "stand")
    t_val = k if sitting_down else (1.0 - k)
    # Forward anticipation lean peaks mid-transition
    lean = 12.0 * math.sin(math.pi * u)
    dy = 125.0 * t_val
    pose = to_pose if u >= 0.55 else from_pose
    # Gentle settle squash when landing on seat or rising into stand
    sq_amt = -0.04 * math.sin(math.pi * u) if sitting_down else 0.035 * math.sin(math.pi * u)
    sx, sy = squash_stretch(sq_amt, max_delta=0.05)
    return dict(pose=pose, dy=dy, lean=lean, knee_bend=t_val, squash_x=sx, squash_y=sy)


def kneel_stand(u, from_pose="stand", to_pose="kneel", direction=1):
    """Smooth 3-phase devotional kneel <-> stand transition (u in 0..1) with anticipation,
    deep knee-drop IK legs during descent/rise, forward balance lean, reverent head dip,
    and damped landing settle.
    Returns dict(pose, dy, lean, knee_bend, head_nod_dy, squash_x, squash_y, legs, phase_name, u)."""
    u = _clamp01(u)
    d = 1 if direction >= 0 else -1
    kneeling_down = (from_pose == "stand" and to_pose == "kneel")
    k = _ease_snap(u)
    t_val = _clamp01(k if kneeling_down else (1.0 - k))

    if u < 0.22:
        phase_name = "anticipation" if kneeling_down else "push_off"
    elif u < 0.76:
        phase_name = "descent" if kneeling_down else "ascent"
    else:
        phase_name = "settle"

    # Forward balance lean peaks mid-transition, eases back to serene upright posture
    lean = d * (14.5 * math.sin(math.pi * u))
    dy = round(155.0 * t_val, 2)
    head_nod_dy = round(8.5 * math.sin(math.pi * u) + (3.5 * t_val if kneeling_down else 0.0), 2)

    # Switch Figure pose cleanly near bottom of kneel
    pose = to_pose if (u >= 0.72 if kneeling_down else u >= 0.28) else from_pose

    # IK legs while in stand pose so knees visibly bend down/up smoothly
    if pose == "stand":
        hip_h_cur = 540.0 - dy
        th_l, sh_l = _leg_ik(28.0 * t_val, hip_h_cur)
        th_r, sh_r = _leg_ik(-44.0 * t_val, max(260.0, hip_h_cur - 8.0 * t_val))
        legs = {
            "profile": d,
            "L": dict(thigh=round(d * th_l, 2), shin=round(d * sh_l, 2), foot=round(6.0 * t_val, 2), lift=0.0),
            "R": dict(thigh=round(d * th_r, 2), shin=round(d * sh_r, 2), foot=round(24.0 * t_val, 2), lift=0.0),
        }
    else:
        legs = None

    # Damped squash on knee touchdown / stretch on rising drive
    if kneeling_down:
        sq_amt = -0.055 * math.exp(-((u - 0.76) / 0.14) ** 2) - 0.02 * math.sin(math.pi * u)
    else:
        sq_amt = -0.035 * math.exp(-((u - 0.16) / 0.12) ** 2) + 0.042 * math.sin(math.pi * u)
    sx, sy = squash_stretch(sq_amt, max_delta=0.065)

    return dict(
        pose=pose,
        dy=dy,
        lean=round(lean, 2),
        knee_bend=round(t_val, 4),
        head_nod_dy=head_nod_dy,
        squash_x=sx,
        squash_y=sy,
        legs=legs,
        phase_name=phase_name,
        u=round(u, 4),
    )


def walk_speed(phase_rate, amp=None, style="neutral"):
    """Design units per second the body must travel so planted feet do not slide.
    When `amp` is omitted, uses the stride amplitude of `style` ('neutral' = 120.0 -> 4*120*phase_rate).
    100% backward compatible with `walk_speed(phase_rate, amp=120.0)`."""
    if amp is None:
        cfg = GAIT_STYLES.get(style, GAIT_STYLES["neutral"])
        eff_amp = float(cfg["amp"])
    else:
        eff_amp = float(amp)
    return 4.0 * eff_amp * phase_rate


def run_speed(phase_rate, amp=165.0, stance_frac=0.36):
    """Design units per second the body must travel in `run_profile()` so contact feet do not slide."""
    return (2.0 * float(amp) / max(0.1, float(stance_frac))) * phase_rate


# ------------------------------------------------------------------ SVG 1080p viewport scaling
_SVG_OPEN_RE = re.compile(r"<svg\b([^>]*)>", re.IGNORECASE)
_ATTR_W_RE = re.compile(r'\bwidth="([0-9.]+)"')
_ATTR_H_RE = re.compile(r'\bheight="([0-9.]+)"')
_ATTR_VB_RE = re.compile(r'\bviewBox="([^"]+)"')


def scale_svg_viewport(svg, size):
    """Safely updates root <svg> width/height to `size=(W, H)` while preserving existing viewBox
    (or synthesizing one from original width/height) so 720p/900p scenes render crisply at 1080p."""
    W, H = int(size[0]), int(size[1])
    m = _SVG_OPEN_RE.search(svg)
    if not m:
        return svg
    attrs = m.group(1)
    wm = _ATTR_W_RE.search(attrs)
    hm = _ATTR_H_RE.search(attrs)
    vbm = _ATTR_VB_RE.search(attrs)
    new_attrs = attrs
    if not vbm and wm and hm:
        new_attrs += f' viewBox="0 0 {wm.group(1)} {hm.group(1)}"'
    if wm:
        new_attrs = _ATTR_W_RE.sub(f'width="{W}"', new_attrs, count=1)
    else:
        new_attrs += f' width="{W}"'
    if hm:
        new_attrs = _ATTR_H_RE.sub(f'height="{H}"', new_attrs, count=1)
    else:
        new_attrs += f' height="{H}"'
    return svg[:m.start(1)] + new_attrs + svg[m.end(1):]


# ------------------------------------------------------------------ rendering (cairosvg fast path + Chrome workers + hash hold caching)
def _has_cairosvg():
    try:
        import cairosvg  # noqa: F401
        return True
    except Exception:
        return False


def _render_one_cairo(args):
    svg_path, png_path, w, h = args
    import cairosvg
    with open(svg_path, "rb") as f:
        data = f.read()
    cairosvg.svg2png(bytestring=data, write_to=png_path, output_width=int(w), output_height=int(h))
    return png_path


def _worker(jobfile):
    jobs, (w, h) = json.load(open(jobfile))
    from playwright.sync_api import sync_playwright
    chrome_bin = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    launch_kw = {"args": ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]}
    if chrome_bin:
        launch_kw["executable_path"] = chrome_bin
    with sync_playwright() as p:
        b = p.chromium.launch(**launch_kw)
        pg = b.new_page(viewport={"width": int(w), "height": int(h)})
        for svg_path, png_path in jobs:
            try:
                pg.goto("file://" + svg_path, timeout=15000)
                pg.wait_for_timeout(40)
                pg.screenshot(path=png_path, timeout=15000)
            except Exception as e:
                print("frame failed", svg_path, e, flush=True)
        b.close()


def _link_or_copy(src, dst):
    if os.path.abspath(src) == os.path.abspath(dst):
        return
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def _render_batch_cairo(unique_jobs, size, workers):
    w, h = int(size[0]), int(size[1])
    tasks = [(sp, pp, w, h) for sp, pp in unique_jobs]
    if len(tasks) <= 2 or workers <= 1:
        for t in tasks:
            _render_one_cairo(t)
        return
    # ProcessPoolExecutor gives true multi-core parallelism for cairosvg
    max_w = max(1, min(workers, len(tasks), os.cpu_count() or 2))
    try:
        with ProcessPoolExecutor(max_workers=max_w) as ex:
            futs = [ex.submit(_render_one_cairo, t) for t in tasks]
            for f in as_completed(futs):
                f.result()
    except Exception:
        # Fallback to threads if process spawning is restricted
        with ThreadPoolExecutor(max_workers=max_w) as ex:
            futs = [ex.submit(_render_one_cairo, t) for t in tasks]
            for f in as_completed(futs):
                f.result()


def _render_batch_chrome(unique_jobs, outdir, size, workers, timeout=60):
    for attempt in range(2):
        todo = [j for j in unique_jobs if not os.path.exists(j[1])]
        if not todo:
            break
        procs = []
        for k in range(min(workers, len(todo))):
            jf = os.path.join(outdir, f"_jobs{k}.json")
            with open(jf, "w") as f:
                json.dump([todo[k::workers], list(size)], f)
            procs.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "--worker", jf]))
        for pr in procs:
            try:
                pr.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                pr.kill()
                pr.wait()


def render_frames(frames, outdir, size, workers=3, backend="auto", cache=True):
    """frames: list of svg strings, or dict {index: svg} to re-render only some frames -> outdir/f0000.png ...
    Features:
      - SHA-256 content-hash deduplication & hold caching (identical frames render once and hardlink/copy).
      - Persistent ledger (`_frame_cache.json`) in `outdir` so partial re-renders skip unchanged frames.
      - Multi-backend: `backend="auto"` uses fast parallel cairosvg when available (falling back to Chrome),
        or `backend="chrome"` / `backend="cairosvg"` explicitly.
      - Clean 1080p viewport scaling via `scale_svg_viewport`.
    """
    outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)
    W, H = int(size[0]), int(size[1])
    items = list(frames.items() if isinstance(frames, dict) else enumerate(frames))

    cache_path = os.path.join(outdir, "_frame_cache.json")
    disk_cache = {}
    if cache and os.path.exists(cache_path):
        try:
            disk_cache = json.load(open(cache_path))
        except Exception:
            disk_cache = {}

    hash_to_png = {}
    unique_jobs = []
    frame_targets = []  # (svg_hash, png_path)

    for i, raw_svg in items:
        svg = scale_svg_viewport(raw_svg, (W, H))
        hkey = hashlib.sha256(f"{W}x{H}:".encode("ascii") + svg.encode("utf-8")).hexdigest()[:20]
        sp = os.path.join(outdir, f"f{i:04d}.svg")
        pp = os.path.join(outdir, f"f{i:04d}.png")
        frame_targets.append((hkey, pp))

        # 1. Check in-batch deduplication (holds / on-twos)
        if cache and hkey in hash_to_png:
            continue

        # 2. Check persistent disk cache (unchanged frame from prior run)
        cached_png = disk_cache.get(hkey)
        if cache and cached_png and os.path.exists(cached_png):
            hash_to_png[hkey] = cached_png
            if os.path.abspath(cached_png) != os.path.abspath(pp):
                _link_or_copy(cached_png, pp)
            continue

        # 3. Only write .svg if missing or changed (fixes mtime invalidation bug)
        write_svg = True
        if os.path.exists(sp):
            try:
                if open(sp, "r", encoding="utf-8").read() == svg:
                    write_svg = False
            except Exception:
                pass
        if write_svg:
            with open(sp, "w", encoding="utf-8") as f:
                f.write(svg)

        # Ensure stale png is removed before rendering
        if os.path.exists(pp):
            os.remove(pp)
        hash_to_png[hkey] = pp
        unique_jobs.append((sp, pp))

    if unique_jobs:
        use_cairo = (backend == "cairosvg") or (backend == "auto" and _has_cairosvg())
        if use_cairo:
            _render_batch_cairo(unique_jobs, (W, H), workers)
        else:
            _render_batch_chrome(unique_jobs, outdir, (W, H), workers)
            # Automatic fallback to cairosvg if Chrome failed or timed out
            still_missing = [j for j in unique_jobs if not os.path.exists(j[1])]
            if still_missing and _has_cairosvg():
                _render_batch_cairo(still_missing, (W, H), workers)

    # Materialize deduplicated / held frames
    for hkey, pp in frame_targets:
        src = hash_to_png.get(hkey)
        if src and os.path.exists(src):
            if not os.path.exists(pp) or os.path.abspath(src) != os.path.abspath(pp):
                _link_or_copy(src, pp)
            disk_cache[hkey] = pp

    if cache:
        try:
            with open(cache_path, "w") as f:
                json.dump(disk_cache, f)
        except Exception:
            pass

    missing = [pp for _, pp in frame_targets if not os.path.exists(pp)]
    if missing:
        raise RuntimeError(f"{len(missing)} frames failed, e.g. {missing[0]}")


def render_clip(frame_fn, duration, fps, out, size=(1280, 720), boil_every=2, workers=3,
                keep=None, scale=None, backend="auto", cache=True):
    """frame_fn(t, boil) -> svg string. Writes frames to a temp dir, encodes H.264.
    `size`: output frame resolution (e.g. SIZE_1080P=(1920,1080) or SIZE_720P=(1280,720)).
    `scale=(w,h)`: optional ffmpeg downscale. `backend`: 'auto'|'cairosvg'|'chrome'."""
    n = int(round(duration * fps))
    frames = [frame_fn(i / fps, i // max(1, boil_every)) for i in range(n)]
    tmp = keep or tempfile.mkdtemp(prefix="clip_")
    try:
        render_frames(frames, tmp, size, workers=workers, backend=backend, cache=cache)
        vf = f"scale={scale[0]}:{scale[1]}," if scale else ""
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
             "-i", os.path.join(tmp, "f%04d.png"),
             "-vf", vf + "format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", out],
            check=True,
        )
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
    return n


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "--worker":
    _worker(sys.argv[2])
