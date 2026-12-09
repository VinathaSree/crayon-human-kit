"""myth_ds_scenes.py - nine 2.5D cut-paper backdrops for the Devi Mahatmya Durga vs Shumbha episode.

Backdrops (default 1600x900, scalable to any w x h):
  ember_plain, asura_hall, ash_plateau, crag_night, firelight_close,
  golden_void, modern_room, broken_arms_ground, dawn_break.

Warm grainy Shin-chan crayon palette (zero pure black, zero pure white, zero neon,
zero cold cyan); run through crayon_finish.finish() when composing final frames.
All time/phase inputs are NaN/Inf-safe.
"""
import math
import os
import random
import sys
from typing import Any, Callable, Dict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from myth_backdrops import glow, haze, peaks, ridge, sky_grad, soft_cloud

try:
    from myth_ds_elements import INK, _stars
except Exception:
    INK = "#3a2430"

    def _stars(n: int, w: float, ymax: float, seed: int = 3, col: str = "#f8ecd4") -> str:
        out = []
        n_clamped = max(0, min(200, int(n)))
        for i in range(n_clamped):
            r = random.Random(seed * 100 + i)
            cx = r.uniform(12, max(24.0, w - 12))
            cy = r.uniform(10, max(20.0, ymax))
            rad = 1.2 + (i % 3) * 0.6
            op = 0.4 + (i % 4) * 0.13
            out.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" '
                f'fill="{col}" opacity="{op:.2f}" stroke="none"/>'
            )
        return "".join(out)


W, H = 1600, 900
SHADOW_COL = "#2a161c"
_UID_COUNTER = [0]


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except Exception:
        return default


def _safe_dim(w: Any, h: Any) -> tuple:
    wf = max(64.0, _safe_float(w, float(W)))
    hf = max(64.0, _safe_float(h, float(H)))
    return wf, hf


def _next_uid(prefix: str) -> str:
    _UID_COUNTER[0] += 1
    return f"{prefix}_{_UID_COUNTER[0]}"


def _wrap_scaled(inner: str, w: float, h: float) -> str:
    """Scale canonical 1600x900 artwork cleanly into target (w, h) with zero border clipping."""
    if abs(w - W) < 0.5 and abs(h - H) < 0.5:
        return inner
    sx = w / float(W)
    sy = h / float(H)
    return f'<g transform="scale({sx:.5f} {sy:.5f})">{inner}</g>'


def _flame(x, y, s, col="#d8782c", core="#f0c060", t=0.0, k=0):
    x = _safe_float(x, 0.0)
    y = _safe_float(y, 0.0)
    s = max(0.05, _safe_float(s, 1.0))
    t = _safe_float(t, 0.0)
    k = _safe_float(k, 0.0)
    sw = 6.0 * math.sin(t * 5.0 + k)
    sw2 = 3.5 * math.cos(t * 6.5 + k * 1.3)
    return (
        f'<path d="M{x - 26 * s:.1f} {y:.1f} '
        f'Q{x - 30 * s + sw:.1f} {y - 60 * s:.1f} {x + sw:.1f} {y - 130 * s:.1f} '
        f'Q{x + 34 * s + sw:.1f} {y - 50 * s:.1f} {x + 26 * s:.1f} {y:.1f} Z" '
        f'fill="{col}" stroke="{INK}" stroke-width="{max(2.0, 4.0 * min(1.4, s)):.1f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        f'<path d="M{x - 13 * s:.1f} {y:.1f} '
        f'Q{x - 13 * s + sw2:.1f} {y - 42 * s:.1f} {x + sw * 0.65:.1f} {y - 86 * s:.1f} '
        f'Q{x + 16 * s + sw2 * 0.5:.1f} {y - 38 * s:.1f} {x + 13 * s:.1f} {y:.1f} Z" '
        f'fill="{core}" stroke="none"/>'
        f'<ellipse cx="{x + sw * 0.3:.1f}" cy="{y - 22 * s:.1f}" '
        f'rx="{7 * s:.1f}" ry="{16 * s:.1f}" fill="#f8e8b0" opacity="0.7" stroke="none"/>'
    )


def _pillar(x, top, bot, wd, col="#6a3a3a", cap="#c8983c"):
    x = _safe_float(x, 0.0)
    top = _safe_float(top, 100.0)
    bot = _safe_float(bot, 650.0)
    wd = max(8.0, _safe_float(wd, 46.0))
    mid_y = top + (bot - top) * 0.16
    return (
        f'<path d="M{x - wd:.1f} {bot:.1f} L{x - wd * 0.8:.1f} {top:.1f} '
        f'H{x + wd * 0.8:.1f} L{x + wd:.1f} {bot:.1f} Z" '
        f'fill="{col}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M{x + wd * 0.1:.1f} {top:.1f} H{x + wd * 0.8:.1f} '
        f'L{x + wd:.1f} {bot:.1f} H{x + wd * 0.25:.1f} Z" '
        f'fill="#2a1418" opacity="0.35" stroke="none"/>'
        f'<path d="M{x - wd * 0.72:.1f} {top + 6:.1f} L{x - wd * 0.88:.1f} {bot - 22:.1f}" '
        f'stroke="#b47864" stroke-width="3" opacity="0.35" stroke-linecap="round"/>'
        f'<rect x="{x - wd * 1.15:.1f}" y="{top - 30:.1f}" width="{wd * 2.3:.1f}" height="34" rx="4" '
        f'fill="{cap}" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="{x - wd * 0.96:.1f}" y="{mid_y:.1f}" width="{wd * 1.92:.1f}" height="14" rx="3" '
        f'fill="{cap}" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x - wd * 1.05:.1f}" y="{bot - 22:.1f}" width="{wd * 2.1:.1f}" height="26" rx="4" '
        f'fill="{cap}" stroke="{INK}" stroke-width="6"/>'
        + "".join(
            f'<path d="M{x + dx:.1f} {mid_y + 18:.1f} V{bot - 28:.1f}" '
            f'stroke="#2a1418" stroke-width="3" opacity="0.4" stroke-linecap="round"/>'
            for dx in (-wd * 0.4, 0.0, wd * 0.4)
        )
    )


def ember_plain(w=W, h=H, t=0.0):
    """Blood-orange war dusk over a flat plain: distant ridges, low war haze, smoke columns,
    broken chariot wheel and leaning spears; embers and smoke drift with t."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    hz = int(H * 0.60)
    uid = _next_uid("dep")
    o = sky_grad(W, H, [(0, "#4a2024"), (0.45, "#8e3a30"), (0.75, "#c8683c"), (1, "#e8a860")], uid)
    o += glow(1100, hz - 24, 400, "#f6c478", 6, 0.28)
    o += ridge(W, hz - 44, 82, "#5c2e38", 17, n=10, sw=3, rim_col="#d88052")
    o += haze(W, hz - 70, 90, "#e89860", 0.22, f"{uid}hz")
    o += ridge(W, hz - 10, 60, "#6a3a40", 5, n=12, sw=4, rim_col="#e89860")
    for x, hh in ((300, 330), (760, 400), (1260, 350)):
        rr = random.Random(x)
        for k in range(14):
            f = k / 13.0
            cx_ = x + 70 * f * f + 24 * math.sin(t * 0.7 + k * 0.9 + x) * f + rr.uniform(-14, 14)
            cy_ = hz - 6 - f * hh
            o += (
                f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" '
                f'rx="{20 + 62 * f + rr.uniform(0, 14):.1f}" ry="{16 + 28 * f:.1f}" '
                f'fill="#3a2428" opacity="{0.50 - 0.30 * f:.2f}" stroke="none"/>'
            )
    o += (
        f'<path d="M-8 {hz + 10} H{W + 8} V{H + 8} H-8 Z" fill="#7a4a3c" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M-8 {hz + 90} Q{W * 0.4:.1f} {hz + 60} {W + 8} {hz + 100} V{H + 8} H-8 Z" '
        f'fill="#6a3e34" stroke="{INK}" stroke-width="5"/>'
    )
    wx, wy = 520, hz + 150
    o += f'<ellipse cx="{wx + 12}" cy="{wy + 68}" rx="86" ry="18" fill="{SHADOW_COL}" opacity="0.32" stroke="none"/>'
    o += (
        f'<g transform="translate({wx} {wy}) rotate(-12)">'
        f'<circle r="76" fill="#5a3a2c" stroke="{INK}" stroke-width="8"/>'
        f'<circle r="52" fill="#7a5238" stroke="{INK}" stroke-width="5"/>'
        f'<circle r="14" fill="#c8983c" stroke="{INK}" stroke-width="4"/>'
        + "".join(
            f'<path d="M0 0 L{52 * math.cos(math.radians(a)):.1f} {52 * math.sin(math.radians(a)):.1f}" '
            f'stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
            for a in range(0, 360, 45)
        )
        + "</g>"
    )
    for sx, sy, rot in ((1020, hz + 170, 18), (1100, hz + 160, 10), (1230, hz + 180, -14)):
        o += (
            f'<ellipse cx="{sx}" cy="{sy + 4}" rx="28" ry="8" fill="{SHADOW_COL}" opacity="0.28" stroke="none"/>'
            f'<g transform="translate({sx} {sy}) rotate({rot})">'
            f'<line y1="0" y2="-210" stroke="#3a2418" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M0 -210 l-12 -10 l12 -40 l12 40 Z" fill="#9a9096" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f"</g>"
        )
    for k in range(22):
        r = random.Random(k)
        ex = (r.uniform(20, W - 20) + t * 22) % W
        ey = (r.uniform(hz - 200, H - 12) - t * 40 * (0.5 + r.random())) % H
        rad = 2.0 + r.random() * 2.2
        o += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{rad:.1f}" fill="#f0b858" opacity="0.78" stroke="none"/>'
    return _wrap_scaled(o, tw, th)


def asura_hall(w=W, h=H, t=0.0):
    """Shumbha's court: plum wall with warm arch cornice, four gold-capped pillars, perspective
    flagstone floor, two braziers with flickering flames & smoke wisps, and hanging banners."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    fl = int(H * 0.72)
    o = (
        f'<rect width="{W}" height="{H}" fill="#3a1e2c"/>'
        f'<rect y="{fl - 440}" width="{W}" height="440" fill="#54283a"/>'
        f'<rect y="{fl - 458}" width="{W}" height="24" fill="#c8983c" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M0 {fl - 434} H{W}" stroke="#7a3e48" stroke-width="4" opacity="0.6"/>'
    )
    o += glow(300, fl - 200, 320, "#d87840", 5, 0.16) + glow(1300, fl - 200, 320, "#d87840", 5, 0.16)
    o += "".join(
        f'<path d="M{x} {fl - 420} h130 v170 l-65 56 l-65 -56 Z" fill="#a8322a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="M{x + 14} {fl - 406} h102 v148 l-51 42 l-51 -42 Z" fill="none" stroke="#e8b040" stroke-width="3" opacity="0.65"/>'
        f'<circle cx="{x + 65}" cy="{fl - 340}" r="18" fill="#e8b040" stroke="{INK}" stroke-width="3"/>'
        for x in (330, 740, 1150)
    )
    o += f'<path d="M-8 {fl} H{W + 8} V{H + 8} H-8 Z" fill="#6a3a34" stroke="{INK}" stroke-width="6"/>'
    o += (
        f'<ellipse cx="300" cy="{fl + 95}" rx="190" ry="38" fill="#d88a48" opacity="0.16" stroke="none"/>'
        f'<ellipse cx="1300" cy="{fl + 95}" rx="190" ry="38" fill="#d88a48" opacity="0.16" stroke="none"/>'
    )
    for k in range(1, 8):
        y = fl + (H - fl) * (k / 7.0) ** 1.6
        o += f'<path d="M0 {y:.1f} H{W}" stroke="#3a1c20" stroke-width="3" opacity="0.5"/>'
    for k in range(-8, 9):
        o += f'<path d="M{W / 2 + k * 40:.1f} {fl} L{W / 2 + k * 190:.1f} {H}" stroke="#3a1c20" stroke-width="3" opacity="0.45"/>'
    for x, tp, wd in ((140, fl - 460, 56), (560, fl - 420, 46), (1040, fl - 420, 46), (1460, fl - 460, 56)):
        o += _pillar(x, tp, fl + (6 if wd > 50 else 0), wd)
    for bx in (300, 1300):
        for s_idx in range(3):
            sy_wisp = fl - 125 - s_idx * 42
            sx_wisp = bx + 12 * math.sin(t * 2.4 + bx + s_idx)
            o += (
                f'<ellipse cx="{sx_wisp:.1f}" cy="{sy_wisp:.1f}" rx="{22 + s_idx * 10}" ry="{12 + s_idx * 4}" '
                f'fill="#4a2c38" opacity="{0.26 - s_idx * 0.06:.2f}" stroke="none"/>'
            )
        o += (
            f'<ellipse cx="{bx}" cy="{fl + 72}" rx="54" ry="12" fill="{SHADOW_COL}" opacity="0.32" stroke="none"/>'
            f'<path d="M{bx - 40} {fl + 70} L{bx - 24} {fl + 10} H{bx + 24} L{bx + 40} {fl + 70} Z" '
            f'fill="#c8983c" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            + _flame(bx, fl + 10, 1.1, t=t, k=bx)
        )
    o += glow(300, fl - 40, 260, "#f0a050", 6, 0.22) + glow(1300, fl - 40, 260, "#f0a050", 6, 0.22)
    return _wrap_scaled(o, tw, th)


def ash_plateau(w=W, h=H, t=0.0):
    """Dust settled: pale rose-cream dawn, flat cracked plateau, low far hills, half-buried shield
    & leaning spear, and a thin warm haze that drifts with t."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    hz = int(H * 0.55)
    uid = _next_uid("dap")
    o = sky_grad(W, H, [(0, "#b8a0a0"), (0.5, "#e0c0a8"), (1, "#f0dcb4")], uid)
    o += glow(800, hz, 420, "#f6e8c2", 6, 0.35)
    o += ridge(W, hz - 6, 36, "#b89a94", 3, n=14, sw=3, rim_col="#f2dcc0")
    o += haze(W, hz - 45, 70, "#f2e2c4", 0.28, f"{uid}hz")
    o += f'<path d="M-8 {hz} H{W + 8} V{H + 8} H-8 Z" fill="#c8a888" stroke="{INK}" stroke-width="5"/>'
    r = random.Random(4)
    for _ in range(18):
        x = r.uniform(40, W - 40)
        y = r.uniform(hz + 40, H - 24)
        L = r.uniform(60, 180)
        dx1, dy1 = L * 0.4, r.uniform(-12, 14)
        dx2, dy2 = L * 0.3, r.uniform(-8, 12)
        dx3, dy3 = L * 0.3, r.uniform(-8, 8)
        o += (
            f'<path d="M{x:.1f} {y:.1f} l{dx1:.1f} {dy1:.1f} l{dx2:.1f} {dy2:.1f} l{dx3:.1f} {dy3:.1f}" '
            f'fill="none" stroke="#6a4a40" stroke-width="3.5" opacity="0.55" stroke-linecap="round"/>'
        )
    o += (
        f'<path d="M980 {hz} L1040 {hz - 70} H1250 L1300 {hz} Z" fill="#a8847c" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="M1250 {hz - 70} L1300 {hz} H1180 Z" fill="#6a4a44" opacity="0.4" stroke="none"/>'
    )
    for sx, sy, sr in ((260, 740, 70), (430, 800, 40), (1180, 760, 90), (1400, 820, 48)):
        o += (
            f'<ellipse cx="{sx + 16}" cy="{sy + sr * 0.5:.1f}" rx="{sr * 1.2:.1f}" ry="{sr * 0.26:.1f}" '
            f'fill="{SHADOW_COL}" opacity="0.25" stroke="none"/>'
            f'<path d="M{sx - sr} {sy + sr * 0.4:.1f} Q{sx - sr * 0.9:.1f} {sy - sr * 0.6:.1f} {sx} {sy - sr * 0.7:.1f} '
            f'Q{sx + sr * 0.9:.1f} {sy - sr * 0.4:.1f} {sx + sr} {sy + sr * 0.4:.1f} Z" '
            f'fill="#9a7a6c" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M{sx - sr * 0.6:.1f} {sy - sr * 0.1:.1f} Q{sx:.1f} {sy - sr * 0.6:.1f} {sx + sr * 0.5:.1f} {sy - sr * 0.3:.1f}" '
            f'fill="none" stroke="#e8d0b0" stroke-width="4" opacity="0.7" stroke-linecap="round"/>'
        )
    # Half-buried dented bronze shield rim
    o += (
        f'<path d="M555 {hz + 218} A58 30 0 0 1 671 {hz + 218} Z" fill="#9a7248" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<circle cx="613" cy="{hz + 204}" r="10" fill="#d8aa58" stroke="{INK}" stroke-width="3"/>'
    )
    o += (
        f'<g transform="translate(760 {hz + 190}) rotate(72)">'
        f'<line y1="0" y2="-190" stroke="#3a2418" stroke-width="7" stroke-linecap="round"/>'
        f'<path d="M0 -190 l-10 -8 l10 -34 l10 34 Z" fill="#9a9096" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        f"</g>"
    )
    for k in range(3):
        xx = (t * 30 + k * 600) % (W + 800) - 400
        o += f'<ellipse cx="{xx:.1f}" cy="{hz + 60 + k * 90}" rx="420" ry="36" fill="#f5e6c8" opacity="0.25" stroke="none"/>'
    return _wrap_scaled(o, tw, th)


def crag_night(w=W, h=H, t=0.0):
    """Shumbha's crag: plum night, big low moon with halo rings, jagged spires on both sides,
    distant misty ridge, and smoke curling up the centre chasm."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    uid = _next_uid("dcn")
    o = sky_grad(W, H, [(0, "#1e1424"), (0.6, "#4a2a3c"), (1, "#9a5a4a")], uid) + _stars(42, W, 360, 11)
    o += (
        glow(1120, 220, 270, "#f0d090", 6, 0.35)
        + '<circle cx="1120" cy="220" r="108" fill="none" stroke="#e8c88c" stroke-width="2.5" opacity="0.25"/>'
        + '<circle cx="1120" cy="220" r="82" fill="#f0dca8" stroke="#3a2430" stroke-width="5"/>'
        + '<circle cx="1096" cy="200" r="16" fill="#d8bc88" opacity="0.7" stroke="none"/>'
        + '<circle cx="1148" cy="244" r="11" fill="#d8bc88" opacity="0.7" stroke="none"/>'
    )
    o += ridge(W, int(H * 0.68), 90, "#4a3044", 21, n=9, sw=4, rim_col="#c88868")
    o += haze(W, int(H * 0.58), 110, "#9a6058", 0.20, f"{uid}hz")
    L = f"M-20 {H + 10} L-20 260 L40 180 L120 300 L170 120 L260 360 L340 470 L420 560 L470 {H + 10} Z"
    R = f"M{W + 20} {H + 10} L{W + 20} 220 L{W - 50} 150 L{W - 130} 330 L{W - 210} 100 L{W - 300} 400 L{W - 400} 520 L{W - 500} {H + 10} Z"
    for p_ in (L, R):
        o += f'<path d="{p_}" fill="#2e1c30" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    o += (
        '<path d="M170 120 L260 360 L215 330 Z M120 300 L170 120 L150 250 Z" fill="#6a3c44" opacity="0.8" stroke="none"/>'
        + f'<path d="M{W - 210} 100 L{W - 300} 400 L{W - 250} 360 Z M{W - 130} 330 L{W - 210} 100 L{W - 180} 250 Z" fill="#6a3c44" opacity="0.8" stroke="none"/>'
        + '<path d="M170 120 L260 360 L340 470" fill="none" stroke="#e0b078" stroke-width="3.5" opacity="0.45" stroke-linecap="round"/>'
    )
    o += f'<path d="M420 {H + 8} Q600 {H - 120} 800 {H - 90} Q1000 {H - 120} {W - 460} {H + 8} Z" fill="#2a1822" stroke="{INK}" stroke-width="6"/>'
    for k in range(8):
        cx_ = 800 + 40 * math.sin(t * 1.2 + k) - k * 6
        cy_ = H - 120 - k * 52
        o += f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{60 + k * 14}" ry="{34 + k * 3}" fill="#6a5060" opacity="{0.40 - k * 0.035:.2f}" stroke="none"/>'
    return _wrap_scaled(o, tw, th)


def firelight_close(w=W, h=H, t=0.0):
    """Crimson firelight for roar close-ups: dark plum vignette, hot red-ochre centre glow,
    layered flame tongues along the bottom, and rising embers."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    o = (
        f'<rect width="{W}" height="{H}" fill="#2a121c"/>'
        + glow(W / 2, H * 0.50, 760, "#c8482c", 7, 0.55)
        + glow(W / 2, H * 0.55, 420, "#f0a050", 6, 0.35)
    )
    # Back-row softer crimson flames for depth
    for k in range(10):
        x = 90 + k * 158
        o += _flame(x, H + 18, 2.5 + (k % 2) * 0.45, col="#a83624", core="#dc7a34", t=t * 0.85, k=k + 11)
    # Front-row bright ochre-gold flames
    for k in range(12):
        x = 60 + k * 134 + (k % 2) * 30
        o += _flame(x, H + 14, 2.0 + (k % 3) * 0.45, t=t, k=k)
    for k in range(26):
        r = random.Random(k + 5)
        ex = (r.uniform(20, W - 20) + 20 * math.sin(t + k)) % W
        ey = (r.uniform(0, H) - t * 60 * (0.4 + r.random())) % H
        o += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{2 + r.random() * 3:.1f}" fill="#f4c068" opacity="0.82" stroke="none"/>'
    return _wrap_scaled(o, tw, th)


def golden_void(w=W, h=H, t=0.0):
    """Serene halo space: deep plum-indigo, breathing amber glow, concentric mandala rings,
    and counter-rotating twelve-petal lotus outlines for calm/inner-strength beats."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    cx, cy = W / 2.0, H * 0.48
    pulse = 1.0 + 0.04 * math.sin(t * 2.2)
    o = (
        f'<rect width="{W}" height="{H}" fill="#24182c"/>'
        + glow(cx, cy, 700 * pulse, "#c88848", 7, 0.34)
        + _stars(28, W, H, 13, "#f0d8a8")
    )
    for i, rr in enumerate((120, 220, 330, 450, 580)):
        dash = ' stroke-dasharray="10 14"' if i % 2 else ""
        o += (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr * pulse:.1f}" fill="none" '
            f'stroke="#e0b060" stroke-width="{4.0 - i * 0.5:.1f}" opacity="{0.60 - i * 0.08:.2f}"{dash}/>'
        )
    # Outer 12-petal slow clockwise ring
    for k in range(12):
        a = math.radians(k * 30 + t * 6)
        o += (
            f'<path d="M{cx + 130 * math.cos(a):.1f} {cy + 130 * math.sin(a):.1f} '
            f'L{cx + 230 * math.cos(a - 0.12):.1f} {cy + 230 * math.sin(a - 0.12):.1f} '
            f'L{cx + 330 * math.cos(a):.1f} {cy + 330 * math.sin(a):.1f} '
            f'L{cx + 230 * math.cos(a + 0.12):.1f} {cy + 230 * math.sin(a + 0.12):.1f} Z" '
            f'fill="#e0b060" opacity="0.15" stroke="#e0b060" stroke-width="2" stroke-linejoin="round"/>'
            f'<circle cx="{cx + 344 * math.cos(a):.1f}" cy="{cy + 344 * math.sin(a):.1f}" r="4.5" '
            f'fill="#f2d492" opacity="0.55" stroke="none"/>'
        )
    # Inner 8-petal counter-rotating lotus ring
    for k in range(8):
        a = math.radians(k * 45 - t * 8)
        o += (
            f'<path d="M{cx + 68 * math.cos(a):.1f} {cy + 68 * math.sin(a):.1f} '
            f'L{cx + 118 * math.cos(a - 0.16):.1f} {cy + 118 * math.sin(a - 0.16):.1f} '
            f'L{cx + 168 * math.cos(a):.1f} {cy + 168 * math.sin(a):.1f} '
            f'L{cx + 118 * math.cos(a + 0.16):.1f} {cy + 118 * math.sin(a + 0.16):.1f} Z" '
            f'fill="#f0c878" opacity="0.16" stroke="#f0c878" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    return _wrap_scaled(o, tw, th)


def modern_room(w=W, h=H, t=0.0):
    """Evening room for the viewer figure: big window with warm dusk gradient & city lights,
    glowing lamp, wooden floor, woven rug, framed art, shelf, and potted plant."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    fl = int(H * 0.72)
    uid = _next_uid("dmr")
    o = (
        f'<defs><linearGradient id="{uid}sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#4a3058"/>'
        f'<stop offset="55%" stop-color="#b05a5a"/>'
        f'<stop offset="100%" stop-color="#e8a060"/>'
        f"</linearGradient></defs>"
        f'<rect width="{W}" height="{H}" fill="#6a4a4a"/>'
        f'<rect y="{fl}" width="{W}" height="{H - fl}" fill="#8a5a3c" stroke="{INK}" stroke-width="6"/>'
    )
    o += "".join(
        f'<path d="M0 {fl + k * 40} H{W}" stroke="#5a3828" stroke-width="3" opacity="0.5"/>'
        for k in range(1, 5)
    )
    # Framed warm mountain print on left wall for balanced composition
    o += (
        f'<rect x="210" y="185" width="210" height="150" rx="4" fill="#c8983c" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="226" y="201" width="178" height="118" fill="#e8c898" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M226 319 L280 250 L330 285 L370 236 L404 319 Z" fill="#8a5850" stroke="none"/>'
        f'<circle cx="352" cy="232" r="14" fill="#f4d088" stroke="none"/>'
    )
    # Window with warm dusk gradient sky & city skyline with warm lit windows
    o += f'<rect x="990" y="130" width="480" height="450" fill="url(#{uid}sky)" stroke="{INK}" stroke-width="10"/>'
    for k in range(7):
        bx = 1002 + k * 65
        bh = 110 + (k * 37 % 90)
        by = 580 - bh
        o += f'<rect x="{bx}" y="{by}" width="54" height="{bh}" fill="#3a2438" stroke="{INK}" stroke-width="3"/>'
        for wy in range(by + 18, 560, 26):
            if (k + wy) % 3 != 0:
                o += f'<rect x="{bx + 12}" y="{wy}" width="10" height="12" fill="#f2ca78" opacity="0.75" stroke="none"/>'
            if (k * 2 + wy) % 4 != 0:
                o += f'<rect x="{bx + 32}" y="{wy}" width="10" height="12" fill="#e8a858" opacity="0.65" stroke="none"/>'
    o += (
        f'<path d="M1230 130 V580 M990 355 H1470" stroke="{INK}" stroke-width="10"/>'
        f'<path d="M982 580 H1478" stroke="#c8983c" stroke-width="12" stroke-linecap="round"/>'
    )
    o += glow(1230, 350, 380, "#f0b068", 6, 0.20)
    o += (
        f'<ellipse cx="800" cy="{fl + 130}" rx="420" ry="70" fill="#a8483c" stroke="{INK}" stroke-width="6"/>'
        f'<ellipse cx="800" cy="{fl + 130}" rx="320" ry="48" fill="none" stroke="#e0b060" stroke-width="5" stroke-dasharray="14 12"/>'
    )
    o += (
        f'<rect x="150" y="{fl - 40}" width="190" height="14" rx="3" fill="#5a3a28" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="170" y="{fl - 120}" width="60" height="80" rx="3" fill="#3a5a4a" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="246" y="{fl - 100}" width="70" height="60" rx="3" fill="#a8322a" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M110 {fl + 40} L130 {fl - 200} M130 {fl + 40} L130 {fl - 150}" stroke="#3a2c1c" stroke-width="8" stroke-linecap="round"/>'
    )
    # Floor lamp shifted slightly inward (1488) so lampshade has generous right margin
    lamp_flicker = 0.28 + 0.03 * math.sin(t * 2.5)
    o += (
        f'<rect x="1482" y="{fl - 190}" width="14" height="190" fill="#3a2c1c" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M1452 {fl - 190} H1526 L1512 {fl - 250} H1466 Z" fill="#f4d890" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + glow(1489, fl - 220, 200, "#f6d896", 6, lamp_flicker)
    )
    o += (
        f'<rect x="1352" y="{fl + 20}" width="96" height="26" rx="4" fill="#6a4a30" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M1372 {fl + 20} q-20 -60 10 -100 q30 40 10 100 M1412 {fl + 20} q10 -70 40 -80 q-4 60 -30 80" '
        f'fill="#5a8a50" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    )
    return _wrap_scaled(o, tw, th)


def broken_arms_ground(w=W, h=H, t=0.0):
    """Ground-level strip for the weapons-turn-to-dust beat: dusty ochre earth, snapped club,
    split mace head, bent chakra scar, cracked shield, and dust puffs that rise with t."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    uid = _next_uid("dba")
    o = sky_grad(W, H, [(0, "#8a5a50"), (0.4, "#c88a60"), (1, "#e8b878")], uid)
    o += ridge(W, 520, 44, "#9e6e58", 9, n=11, sw=3, rim_col="#eab880")
    o += haze(W, 470, 95, "#e8c088", 0.28, f"{uid}hz")
    o += f'<path d="M-8 560 Q{W * 0.3:.1f} 520 {W * 0.6:.1f} 560 T{W + 8} 540 V{H + 8} H-8 Z" fill="#9a6a48" stroke="{INK}" stroke-width="6"/>'
    # Snapped wooden club with ground shadow
    o += f'<ellipse cx="445" cy="728" rx="165" ry="20" fill="{SHADOW_COL}" opacity="0.26" stroke="none"/>'
    o += (
        f'<g transform="translate(520 690) rotate(-8)">'
        f'<rect x="-230" y="-18" width="250" height="36" rx="6" fill="#6a4a34" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M20 -18 l40 12 l-24 14 l30 14 l-46 6 Z" fill="#6a4a34" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f"</g>"
    )
    # Split iron mace head with ground shadow
    o += f'<ellipse cx="964" cy="786" rx="84" ry="18" fill="{SHADOW_COL}" opacity="0.28" stroke="none"/>'
    o += (
        f'<g transform="translate(960 720)">'
        f'<circle r="64" fill="#5c5866" stroke="{INK}" stroke-width="7"/>'
        f'<path d="M-10 -64 L6 -20 L-16 8 L4 64" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
        + "".join(
            f'<path d="M{64 * math.cos(math.radians(a)):.1f} {64 * math.sin(math.radians(a)):.1f} '
            f'l{26 * math.cos(math.radians(a)):.1f} {26 * math.sin(math.radians(a)):.1f}" '
            f'stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            for a in range(0, 360, 45)
        )
        + "</g>"
    )
    # Chakra impact scar in earth
    o += (
        '<path d="M1180 640 Q1300 600 1420 660" fill="none" stroke="#5a3a2c" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M1180 640 Q1300 600 1420 660" fill="none" stroke="#c8a070" stroke-width="4" opacity="0.6" stroke-linecap="round"/>'
    )
    for k in range(10):
        r = random.Random(k + 3)
        x = r.uniform(110, W - 110)
        yy = 650 + r.uniform(0, 140) - (t * 30 * (0.3 + r.random())) % 120
        o += (
            f'<ellipse cx="{x:.1f}" cy="{yy:.1f}" rx="{r.uniform(60, 120):.1f}" ry="{r.uniform(16, 30):.1f}" '
            f'fill="#f0d8a8" opacity="0.30" stroke="none"/>'
        )
    return _wrap_scaled(o, tw, th)


def dawn_break(w=W, h=H, t=0.0):
    """Storm cloud sea parting: dark plum clouds on both sides, gold sun low in the gap with
    fanned rays, sunlit horizon hills, and drifting dawn motes; the clouds-tear beat."""
    tw, th = _safe_dim(w, h)
    t = _safe_float(t, 0.0)
    uid = _next_uid("ddb")
    o = sky_grad(W, H, [(0, "#4a2a3a"), (0.5, "#c8785a"), (1, "#f0c878")], uid) + glow(W / 2, H * 0.62, 520, "#f6e6b0", 7, 0.50)
    o += "".join(
        f'<path d="M{W / 2:.1f} {H * 0.62:.1f} '
        f'L{W / 2 + 1200 * math.cos(math.radians(a)):.1f} {H * 0.62 + 1200 * math.sin(math.radians(a)):.1f} '
        f'L{W / 2 + 1200 * math.cos(math.radians(a + 5)):.1f} {H * 0.62 + 1200 * math.sin(math.radians(a + 5)):.1f} Z" '
        f'fill="#f8e8b8" opacity="0.14" stroke="none"/>'
        for a in range(200, 340, 12)
    )
    o += f'<circle cx="{W / 2:.1f}" cy="{H * 0.62:.1f}" r="90" fill="#f8ecc4" stroke="#e8a858" stroke-width="5"/>'
    gap = 260.0 + 120.0 * max(0.0, min(1.0, t / 2.5))
    o += soft_cloud(W / 2 - gap - 340, 260, 420, 130, "#3a2230", "#8a5a5a", 0.95, lit_bottom=False)
    o += soft_cloud(W / 2 + gap + 340, 300, 440, 140, "#3a2230", "#8a5a5a", 0.95, lit_bottom=False)
    o += soft_cloud(W / 2 - gap - 160, 520, 380, 100, "#5a3040", "#b07a6a", 0.95, lit_bottom=True)
    o += soft_cloud(W / 2 + gap + 160, 540, 400, 100, "#5a3040", "#b07a6a", 0.95, lit_bottom=True)
    o += ridge(W, H - 150, 48, "#8c5c4a", 7, n=12, sw=3, rim_col="#f2ca82")
    o += f'<path d="M-8 {H - 120} Q{W * 0.5:.1f} {H - 170} {W + 8} {H - 120} V{H + 8} H-8 Z" fill="#c8985c" stroke="{INK}" stroke-width="5"/>'
    for k in range(14):
        r = random.Random(k + 31)
        mx = (r.uniform(120, W - 120) + t * 18) % W
        my = r.uniform(220, H - 180) - (t * 16) % 80
        o += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{1.8 + r.random() * 2.0:.1f}" fill="#f8e8b8" opacity="0.6" stroke="none"/>'
    return _wrap_scaled(o, tw, th)


ALL: Dict[str, Callable[..., str]] = dict(
    ember_plain=ember_plain,
    asura_hall=asura_hall,
    ash_plateau=ash_plateau,
    crag_night=crag_night,
    firelight_close=firelight_close,
    golden_void=golden_void,
    modern_room=modern_room,
    broken_arms_ground=broken_arms_ground,
    dawn_break=dawn_break,
)

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Devi Mahatmya Durga vs Shumbha & Nishumbha episode backdrops (9 distinct 2.5D cut-paper "
        "settings: ember_plain, asura_hall, ash_plateau, crag_night, firelight_close, golden_void, "
        "modern_room, broken_arms_ground, dawn_break) so 30-beat narratives maintain fresh visual variety."
    ),
    "avoid_when": (
        "Standalone character turntables or clean parchment technical sheets where a neutral "
        "cream backdrop is preferred."
    ),
    "best_camera": "16:9 widescreen (1600x900 native or 1280x720 scaled); supports subtle t-driven drift.",
    "recommended_duration_sec": "2.5 - 6.0s per beat with continuous t animation.",
    "palette_contract": (
        "Warm grainy Shin-chan crayon palette: zero pure black, zero pure white, "
        "zero neon RGB, zero cold cyan; warm plum-sepia ink (#3a2430) and warm shadow (#2a161c)."
    ),
    "key_functions": list(ALL.keys()),
}

__all__ = [
    "W",
    "H",
    "INK",
    "ALL",
    "USAGE_NOTES",
    "ember_plain",
    "asura_hall",
    "ash_plateau",
    "crag_night",
    "firelight_close",
    "golden_void",
    "modern_room",
    "broken_arms_ground",
    "dawn_break",
]
