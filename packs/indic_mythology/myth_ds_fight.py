"""myth_ds_fight.py - front-view fight choreography for Devi Mahatmya (Durga vs the Asuras).

Uses the kit's native combat motion instead of translating a static figure:
  * Durga / multi-arm Devis: multi_arm_combat combos via durga(combat_combo=, combat_phase=)
  * Asuras: front_pose_engine stances (forward_lunge_strike, overhead_cleave_ready, cross_arm_block, ...)
  * Body physics: step-in drive on attack, forward lean, damped hit recoil with bounce (fx.Rot about feet)
  * broken(): weapon snaps at impact - real prop split into spinning halves under gravity with splinter flash
  * impact(): warm cream-and-gold crayon clash star + shockwave ring (never covers a face)
  * projectile(): parabolic spinning weapon flight with optional warm motion arc trail

Pure function of time (t), NaN/Inf-safe, and strictly warm Shin-chan crayon palette compliant.
"""
import math
from typing import Any, Dict, Iterable, Optional, Sequence, Tuple

import crayon_human as ch
import multi_arm_combat as mac
import myth_asura as asu
import myth_devi as md
import myth_fx_motion as fx
from crayon_human import PROPS

INK = "#2a1a20"
_MULTI_ARM_DEVIS = {"durga", "kali", "chamunda", "chandika"}
_n = [0]


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except Exception:
        return default


def e3(u: float) -> float:
    u = max(0.0, min(1.0, _safe_float(u, 0.0)))
    return u * u * (3.0 - 2.0 * u)


def seg(t: float, a: float, b: float) -> float:
    t = _safe_float(t, 0.0)
    a = _safe_float(a, 0.0)
    b = _safe_float(b, a + 1.0)
    return max(0.0, min(1.0, (t - a) / max(1e-6, b - a)))


def build(
    kind: str,
    uid: str,
    em: str = "angry",
    move: Optional[str] = None,
    ph: float = 0.5,
    hide: bool = False,
    view: str = "front",
    facing: int = 1,
):
    """Build a Durga/Devi or Asura figure configured with a combat combo or front_pose.

    move: None | asura front_pose name | for Durga/multi-arm Devis a multi_arm_combat combo name.
    """
    ph = max(0.0, min(1.0, _safe_float(ph, 0.5)))
    facing = -1 if _safe_float(facing, 1.0) < 0 else 1

    if kind == "durga" or (hasattr(md, kind) and not hasattr(asu, kind)):
        fn = getattr(md, kind, md.durga)
        kw: Dict[str, Any] = {}
        if move:
            if kind in _MULTI_ARM_DEVIS:
                kw["combat_combo"] = move
                kw["combat_phase"] = ph
            else:
                kw["front_pose"] = move
                kw["front_pose_phase"] = ph
        if hide:
            kw["hide_hand_weapon"] = True
        if view != "front":
            kw["view"] = view
            kw["facing"] = facing
        return fn(uid, em=em, **kw)

    fn = getattr(asu, kind, asu.shumbha)
    kw = dict(front_pose=move, front_pose_phase=ph) if move else {}
    if hide:
        kw["hide_hand_weapon"] = True
    if view != "front":
        kw["view"] = view
        kw["facing"] = facing
    return fn(uid, em=em, **kw)


def active(moves: Sequence[Tuple[float, float, str]], t: float) -> Tuple[Optional[str], float]:
    """moves: [(t0, t1, name)] -> (name, phase) of the move running at t, else (None, 0.0)."""
    t = _safe_float(t, 0.0)
    for a, b, n in moves:
        af = _safe_float(a, 0.0)
        bf = _safe_float(b, af)
        if bf > af and af <= t < bf:
            return n, max(0.0, min(1.0, (t - af) / max(1e-6, bf - af)))
    return None, 0.0


def recoil(hits: Iterable[float], t: float, kick: float = 70.0, tilt: float = 12.0) -> Tuple[float, float]:
    """hits: [times]. Returns (dx, deg) - snap back on impact, settle with damped bounce over ~0.9s."""
    t = _safe_float(t, 0.0)
    kick = _safe_float(kick, 70.0)
    tilt = _safe_float(tilt, 12.0)
    dx = deg = 0.0
    for h in hits:
        d = t - _safe_float(h, -999.0)
        if 0.0 <= d < 0.9:
            k = math.exp(-d * 3.4) * math.cos(d * 9.0)
            dx += kick * k
            deg += tilt * k
    return dx, deg


def fighter(
    kind: str,
    uid: str,
    x: float,
    gy: float,
    sc: float,
    t: float,
    moves: Sequence[Tuple[float, float, str]],
    hits: Iterable[float] = (),
    side: int = 1,
    step: float = 110.0,
    lean: float = 7.0,
    hide: bool = False,
    idle: Optional[str] = None,
    em: str = "angry",
    sway: float = 2.5,
    kick: float = 70.0,
    tilt: float = 12.0,
):
    """One placed fighter with step-in drive, lean, idle breathing bob, and hit recoil.

    side=+1 stands on the right (drives left); side=-1 stands on the left (drives right).
    """
    x = _safe_float(x, 800.0)
    gy = _safe_float(gy, 820.0)
    sc = max(0.05, _safe_float(sc, 0.5))
    t = _safe_float(t, 0.0)
    side = -1 if _safe_float(side, 1.0) < 0 else 1
    step = _safe_float(step, 110.0)
    lean = _safe_float(lean, 7.0)
    sway = _safe_float(sway, 2.5)

    mv, ph = active(moves, t)
    if mv is None and idle:
        mv, ph = idle, (math.sin(t * 2.2) + 1.0) * 0.5
    f = build(kind, uid, em, mv, ph, hide)

    drive = 0.0
    for a, b, _n_mv in moves:
        af = _safe_float(a, 0.0)
        bf = _safe_float(b, af)
        if bf > af and af <= t < bf:
            u = max(0.0, min(1.0, (t - af) / max(1e-6, bf - af)))
            drive = math.sin(math.pi * (u ** 0.8))

    dx, dg = recoil(hits, t, kick, tilt)
    bob = sway * math.sin(t * 2.6 + x)
    px = x - side * (step * drive) + side * dx
    f.place(px, gy - 1150.0 * sc - bob, sc)
    deg = -side * (lean * drive) + side * dg
    return fx.Rot(f, px, gy, deg, 1, 1) if abs(deg) > 0.05 else f


def wrist(
    kind: str,
    uid: str,
    x: float,
    gy: float,
    sc: float,
    t: float,
    moves: Sequence[Tuple[float, float, str]],
    hide: bool = False,
    side: int = 1,
    step: float = 110.0,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Canvas position of (weapon_wrist, weapon_tip) - anchor point when a weapon snaps or fires."""
    x = _safe_float(x, 800.0)
    gy = _safe_float(gy, 820.0)
    sc = max(0.05, _safe_float(sc, 0.5))
    t = _safe_float(t, 0.0)
    side = -1 if _safe_float(side, 1.0) < 0 else 1
    step = _safe_float(step, 110.0)

    mv, ph = active(moves, t)
    f = build(kind, uid, "angry", mv, ph, hide)
    drive = 0.0
    for a, b, _n_mv in moves:
        af = _safe_float(a, 0.0)
        bf = _safe_float(b, af)
        if bf > af and af <= t < bf:
            u = max(0.0, min(1.0, (t - af) / max(1e-6, bf - af)))
            drive = math.sin(math.pi * (u ** 0.8))
    f.place(x - side * step * drive, gy - 1150.0 * sc, sc)
    for a in getattr(f, "arms", ()):
        if getattr(a, "hold", None):
            try:
                r = mac.compute_weapon_tip_world(a, fig=f, in_canvas=True)
                cw = r.get("canvas_wrist")
                ct = r.get("canvas_tip")
                if (
                    cw and ct
                    and all(math.isfinite(float(v)) for v in (cw[0], cw[1], ct[0], ct[1]))
                ):
                    return (float(cw[0]), float(cw[1])), (float(ct[0]), float(ct[1]))
            except Exception:
                pass
    return (x, gy - 600.0 * sc), (x, gy - 900.0 * sc)


def _prop(name: str, scale: float) -> str:
    scale = max(0.05, _safe_float(scale, 0.5))
    fn = PROPS.get(name)
    if fn is None:
        # Clean warm-crayon fallback shaft if prop name is unrecognized
        g = (
            '<rect x="-14" y="-520" width="28" height="540" rx="8" fill="#8a5a38"/>'
            '<path d="M-24 -520 L0 -610 L24 -520 Z" fill="#c8983c"/>'
        )
    else:
        try:
            g = fn(None)
        except Exception:
            g = fn(type("F", (), {"sk": {}, "g": 0})())
    return (
        f'<g stroke="{INK}" stroke-linejoin="round" stroke-linecap="round" '
        f'transform="scale({scale:.4f})">{g}</g>'
    )


def broken(
    name: str,
    x: float,
    y: float,
    scale: float,
    t: float,
    ang: float = 0.0,
    cut: float = -300.0,
    vx: Tuple[float, float] = (-160.0, 220.0),
    vy: Tuple[float, float] = (-380.0, -240.0),
    spin: Tuple[float, float] = (-200.0, 260.0),
    life: float = 2.4,
) -> str:
    """A weapon broken in two at `cut` (prop units, tip is negative y). t = seconds since snap.

    Halves depart with distinct velocities, spin, fall under gravity, and fade cleanly near `life`.
    """
    t = _safe_float(t, -1.0)
    life = max(0.05, _safe_float(life, 2.4))
    if t < 0.0 or t > life:
        return ""
    x = _safe_float(x, 0.0)
    y = _safe_float(y, 0.0)
    scale = max(0.05, _safe_float(scale, 0.5))
    ang = _safe_float(ang, 0.0)
    cut = _safe_float(cut, -300.0)

    _n[0] += 1
    cid = f"brk{_n[0]}"
    body = name if isinstance(name, str) and name.startswith("<") else _prop(name, scale)
    out = []
    # Brief warm splinter flash right at the snap moment
    if t < 0.28:
        u_s = t / 0.28
        op_s = max(0.0, 1.0 - u_s)
        spl = "".join(
            f'<line x1="{math.cos(a) * (10 + 48 * u_s):.1f}" y1="{math.sin(a) * (10 + 48 * u_s):.1f}" '
            f'x2="{math.cos(a) * (24 + 78 * u_s):.1f}" y2="{math.sin(a) * (24 + 78 * u_s):.1f}" '
            f'stroke="#f0c868" stroke-width="{4.5 * op_s:.1f}" stroke-linecap="round"/>'
            for a in (0.4, 1.3, 2.5, 3.6, 4.9, 5.8)
        )
        out.append(f'<g transform="translate({x:.1f} {y:.1f})" opacity="{op_s:.2f}">{spl}</g>')

    for i, (v, s_) in enumerate((((vx[0], vy[0]), spin[0]), ((vx[1], vy[1] * 0.45), spin[1]))):
        vx_i = _safe_float(v[0], 0.0)
        vy_i = _safe_float(v[1], -200.0)
        sp_i = _safe_float(s_, 0.0)
        px = x + vx_i * t
        py = y + vy_i * t + 620.0 * t * t
        r = ang + sp_i * t
        rect = (
            f'<rect x="-900" y="-1400" width="1800" height="{max(1.0, 1400.0 + cut):.1f}"/>'
            if i == 0
            else f'<rect x="-900" y="{cut:.1f}" width="1800" height="1400"/>'
        )
        a = max(0.0, min(1.0, (life - t) / 0.5))
        out.append(
            f'<g opacity="{a:.2f}" transform="translate({px:.1f} {py:.1f}) rotate({r:.1f})">'
            f'<defs><clipPath id="{cid}{i}">{rect}</clipPath></defs>'
            f'<g clip-path="url(#{cid}{i})">{body}</g></g>'
        )
    return "".join(out)


def impact(x: float, y: float, t: float, scale: float = 1.0, life: float = 0.35) -> str:
    """Warm cream-and-gold crayon spark star + shockwave ring where two weapons clash."""
    t = _safe_float(t, -1.0)
    life = max(0.05, _safe_float(life, 0.35))
    if t < 0.0 or t > life:
        return ""
    x = _safe_float(x, 0.0)
    y = _safe_float(y, 0.0)
    scale = max(0.1, _safe_float(scale, 1.0))
    u = max(0.0, min(1.0, t / life))
    r = 26.0 * scale * (0.4 + u)
    op = max(0.0, 1.0 - u)
    ring = (
        f'<circle r="{r * 1.45:.1f}" fill="none" stroke="#e8a848" '
        f'stroke-width="{max(1.0, 4.5 * scale * op):.1f}" opacity="{op * 0.75:.2f}"/>'
    )
    rays = "".join(
        f'<path d="M0 0 L{math.cos(a) * r * (2.2 if idx % 2 == 0 else 1.45):.1f} '
        f'{math.sin(a) * r * (2.2 if idx % 2 == 0 else 1.45):.1f}" '
        f'stroke="{("#f0d890" if idx % 2 == 0 else "#e09840")}" '
        f'stroke-width="{max(1.0, 7.0 * scale * op):.1f}" stroke-linecap="round"/>'
        for idx, a in enumerate(i * math.pi / 4.0 + 0.3 for i in range(8))
    )
    return (
        f'<g transform="translate({x:.1f} {y:.1f})" opacity="{op:.2f}">'
        f'{ring}{rays}'
        f'<circle r="{r * 0.55:.1f}" fill="#f8ebc0" stroke="#e0a840" stroke-width="{max(1.5, 4.0 * scale):.1f}"/>'
        f"</g>"
    )


def projectile(
    name: str,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    u: float,
    scale: float,
    spins: float = 2.0,
    arc: float = 120.0,
    wob: float = 0.0,
    trail: bool = True,
) -> str:
    """A weapon flying along a parabolic arc from (x0, y0) to (x1, y1); u in [0, 1]."""
    x0 = _safe_float(x0, 0.0)
    y0 = _safe_float(y0, 0.0)
    x1 = _safe_float(x1, 0.0)
    y1 = _safe_float(y1, 0.0)
    u = max(0.0, min(1.0, _safe_float(u, 0.5)))
    scale = max(0.05, _safe_float(scale, 0.5))
    spins = _safe_float(spins, 2.0)
    arc = _safe_float(arc, 120.0)
    wob = _safe_float(wob, 0.0)

    x = x0 + (x1 - x0) * u
    y = y0 + (y1 - y0) * u - arc * math.sin(math.pi * u)

    trail_svg = ""
    if trail and u > 0.04:
        pts = []
        for k in range(5):
            uk = max(0.0, u - 0.14 * (4 - k) / 4.0)
            tx = x0 + (x1 - x0) * uk
            ty = y0 + (y1 - y0) * uk - arc * math.sin(math.pi * uk)
            pts.append(f"{tx:.1f} {ty:.1f}")
        d_str = "M" + " L".join(pts)
        trail_svg = (
            f'<path d="{d_str}" fill="none" stroke="#f0c868" '
            f'stroke-width="{max(3.0, 12.0 * scale):.1f}" opacity="0.45" stroke-linecap="round"/>'
            f'<path d="{d_str}" fill="none" stroke="#f8e8b8" '
            f'stroke-width="{max(1.5, 5.0 * scale):.1f}" opacity="0.55" stroke-linecap="round"/>'
        )
    return (
        f'{trail_svg}<g transform="translate({x:.1f} {y:.1f}) rotate({360.0 * spins * u + wob:.1f})">'
        f"{_prop(name, scale)}</g>"
    )


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Front-view Devi Mahatmya duel choreography (Durga / Kali / Chamunda vs Shumbha, "
        "Nishumbha, Chanda, Munda, Dhumralochana) combining native multi_arm_combat combos, "
        "front_pose_engine stances, foot-pivoted recoil, mid-air weapon snaps, clash sparks, "
        "and parabolic weapon throws."
    ),
    "avoid_when": (
        "Side-view or 3/4-view cinematic combat sequences (use myth_ds_v25.layer instead)."
    ),
    "best_camera": "1600x900 widescreen front two-shot; keep clash sparks between torsos, never over faces.",
    "recommended_duration_sec": "1.5 - 4.0s per duel exchange at 24fps.",
    "palette_contract": (
        "Warm grainy Shin-chan crayon palette: warm plum-sepia ink (#2a1a20), cream-gold clash sparks "
        "(#f8ebc0 / #f0d890 / #e0a840), zero pure black/white/neon/cold cyan."
    ),
    "key_functions": ["build", "active", "recoil", "fighter", "wrist", "broken", "impact", "projectile"],
}

__all__ = [
    "INK",
    "USAGE_NOTES",
    "e3",
    "seg",
    "build",
    "active",
    "recoil",
    "fighter",
    "wrist",
    "broken",
    "impact",
    "projectile",
]
