"""myth_rk_scenes.py (v42.0.0): Raktabija battle scene suite in warm Shin-chan crayon finish.

Ported and elevated from v2.21.0 into v42.0.0 with 100% backward-compatible APIs:
  - indra_court(t, boil=0)         Full Sudharma court: Indrasana throne, Indra, Shachi, devas, rishis, dread pulse
  - gods_in_clouds(t, boil=0, pale=0.0) Six devas on mounts across drifting cloud banks, paling as clones multiply
  - matrika_parade(t, boil=0, speed=210) Seven mounted Matrikas riding across a scrolling battlefield with hoof dust
  - iron_tide(t, boil=0, speed=170) Clones marching across a scrolling battlefield in three atmospheric depth rows
  - kali_devour(t, boil=0, n_each=5) Kali's tongue unrolls and devours clones alternating sides with throat glow
  - weapon_spotlight(t, boil=0)    Aindri, Vaishnavi, Maheshvari, Kaumari lifting into golden temple spotlights
  - gods_exile(t, boil=0)          Five mounted devas driven into Himalayan exile with drifting mountain mist
  - chandika_leap(t, boil=0)       Chandika on Simha pouncing through clone ranks; crimson sparks rise and never land
  - kali_canopy(t, boil=0)         Cosmic Kali spreads her tongue canopy to intercept every falling blood-spark
  - final_blows(t, boil=0)         Chandika's final weapon barrage on Raktabija; Kali intercepts the falling drop
  - mothers_assault(t, boil=0)     Aindri, Vaishnavi, Kaumari & Varahi strike Raktabija; blood drops spawn clones
  - duel_side(t, boil=0, kind="hero") Side-view duel: Indra vs Shumbha ('hero') or Chandika vs Raktabija ('multiply')
  - three_things(t, boil=0)        Himalayan ridge scouts with three pattachitra numeral medallions
  - chapter_card(t, boil=0)        Devi Mahatmya Chapter 8 pattachitra title plate over battlefield dusk
  - aindri_gore(t, boil=0)         Aindri on Airavata charges and gores Raktabija with dust and blood-drop arc
  - scared_six(t, boil=0, ...)     3x2 pattachitra panel grid of six paling, sweating devas

All scene functions return full 1600x900 SVG strings (`t` in seconds, `boil` for crayon line-boil).
Strictly obeys the warm grainy Shin-chan crayon palette:
  - Zero pure black, zero pure white, zero neon RGB, zero cold cyan (175-205 deg S>0.55).
  - NaN/Inf-safe on all numeric inputs.
"""
from __future__ import annotations

import colorsys
import math
import os
import random
import re
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from crayon_human import scene
import myth_backdrops as mb
import myth_battle as bt
import myth_court_extra as ce
import myth_fx_motion as fx
import myth_indra as ind
import myth_shakti as sh
import myth_thrones as mt
import myth_vahana as mv
from myth_deva import deva

W, H = 1600, 900

# ------------------------------------------------------------------ Warm Shin-chan Crayon Palette Tokens
INK_SEPIA = "#2a1d14"       # Rich sepia-ink (replaces pure black)
INK_PLUM = "#2c191c"        # Warm dark plum-sepia for night shadows & mouth cavity
INK_UMBER = "#3a241c"       # Warm umber secondary ink
IVORY_WARM = "#faf2dc"      # Warm ivory (replaces pure white)
CREAM_GLINT = "#f6ebd0"     # Warm cream specular highlight
CLOUD_CREAM = "#f6efe2"     # Warm sunlit cloud base
CLOUD_LIGHT = "#f8f1e0"     # Warm bright cloud top
CLOUD_SHADE = "#e8dfd0"     # Warm shaded cloud
VERMILION = "#c84228"       # Warm vermilion (replaces neon red)
CRIMSON_DEEP = "#9b2a1c"    # Deep warm crimson
CRIMSON_DARK = "#6b1d16"    # Dark crimson-umber under-side
CRIMSON_INK = "#441714"     # Warm crimson-sepia outline
CORAL_WARM = "#dc6c54"      # Warm terracotta-coral highlight
PEACH_RIM = "#ebb096"       # Warm peach rim highlight
EMBER_GOLD = "#e6a64c"      # Warm golden ember
AMBER_SPARK = "#d86c36"     # Warm burnt-orange spark
GOLD_AURA = "#f0cf82"       # Warm divine gold spotlight
GOLD_TRIM = "#d9a441"       # Burnished pattachitra gold
DUST_OCHRE = "#d9b98a"      # Warm battlefield dust
PALE_VEIL = "#d6cec0"       # Warm parchment-ash paling veil
EXILE_MIST = "#948b84"      # Warm muted mountain exile veil
DEW_WARM = "#c8d6d8"        # Warm muted dew drop (zero cold cyan)
DEW_STROKE = "#6f868e"      # Warm muted slate stroke
NIGHT_TOP = "#421c2a"       # Warm cosmic plum-crimson glow
NIGHT_MID = "#281722"       # Warm cosmic mid-night
NIGHT_BOT = "#1e1218"       # Warm cosmic deep plum-umber
DRY_EARTH = "#2a1c1a"       # Warm scorched dry earth
FRAME_WOOD = "#5a3a24"      # Warm pattachitra wood border
FRAME_BG = "#5e402a"        # Warm umber panel backdrop

# ------------------------------------------------------------------ NaN / Inf Safe Numeric Helpers
def _safe_float(v: Any, default: float = 0.0, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        fv = float(v)
        if not math.isfinite(fv):
            fv = float(default)
    except (TypeError, ValueError):
        fv = float(default)
    if lo is not None and fv < lo:
        fv = lo
    if hi is not None and fv > hi:
        fv = hi
    return fv


def _safe_int(v: Any, default: int = 0, lo: Optional[int] = None, hi: Optional[int] = None) -> int:
    fv = _safe_float(v, float(default))
    iv = int(round(fv))
    if lo is not None and iv < lo:
        iv = lo
    if hi is not None and iv > hi:
        iv = hi
    return iv


def sm(u: Any) -> float:
    """NaN/Inf-safe smoothstep clamped to [0, 1]."""
    x = _safe_float(u, 0.0, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


# ------------------------------------------------------------------ Built-in Warm Crayon SVG Grader
_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def _grade_one_hex(h: str) -> str:
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.06 and v > 0.96:
        return IVORY_WARM
    if s < 0.12 and v < 0.08:
        return INK_SEPIA
    deg = hh * 360.0
    if 170.0 <= deg <= 210.0 and s > 0.45:
        hh = 212.0 / 360.0 if deg > 195.0 else 168.0 / 360.0
        s = min(s, 0.44)
        v = min(v, 0.84)
    elif 250.0 < deg < 305.0 and s > 0.62:
        s = min(s, 0.52)
    if s > 0.86 and v > 0.90:
        s = min(s, 0.78)
        v = min(v, 0.88)
    s = min(s, 0.82)
    v = max(min(v, 0.95), 0.10)
    rr, gg, bb = colorsys.hsv_to_rgb(hh, s, v)
    return "#%02x%02x%02x" % (int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255)))


def _grade_crayon_svg(svg: str) -> str:
    """Pulls external SVG hex colors into the warm grainy Shin-chan crayon palette."""
    if not svg:
        return ""
    return _HEX_RE.sub(lambda m: _grade_one_hex(m.group(1)), str(svg))


# ------------------------------------------------------------------ Backdrop Cache & Scroll Helpers
_c: Dict[str, str] = {}


def _bgc(k: str, f: Callable[[], str]) -> str:
    if k not in _c:
        _c[k] = f()
    return _c[k]


def scroll_bg(svg: str, off: float, W: int = W, H: int = H) -> str:
    """Seamless horizontal scroll using non-mirrored overlapped tiles with soft horizontal edge-blend."""
    off_s = _safe_float(off, 0.0)
    w_i = max(64, _safe_int(W, 1600))
    h_i = max(64, _safe_int(H, 900))
    blend = max(64, min(w_i // 3, int(round(w_i * 0.18))))
    P = max(64, w_i - blend)
    o = off_s % P
    # Deterministic short tag per backdrop length so multiple scrolls never collide
    tag = f"sb{abs(hash((len(svg), w_i, h_i))) % 100000}"
    b_pct = 100.0 * blend / float(w_i)
    defs = (
        f'<defs>'
        f'<g id="{tag}_t">{svg}</g>'
        f'<linearGradient id="{tag}_lg" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{IVORY_WARM}" stop-opacity="0"/>'
        f'<stop offset="{b_pct:.2f}%" stop-color="{IVORY_WARM}" stop-opacity="1"/>'
        f'<stop offset="100%" stop-color="{IVORY_WARM}" stop-opacity="1"/>'
        f'</linearGradient>'
        f'<mask id="{tag}_m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w_i}" height="{h_i}">'
        f'<rect x="0" y="0" width="{w_i}" height="{h_i}" fill="url(#{tag}_lg)"/>'
        f'</mask>'
        f'<mask id="{tag}_m0" maskUnits="userSpaceOnUse" x="0" y="0" width="{w_i}" height="{h_i}">'
        f'<rect x="0" y="0" width="{w_i}" height="{h_i}" fill="{IVORY_WARM}"/>'
        f'</mask>'
        f'</defs>'
    )
    # All tiles are non-mirrored (scale 1 1) and crossfade smoothly across the overlap band [P, W]
    tiles = (
        f'<g transform="translate(0 0)" mask="url(#{tag}_m0)"><use href="#{tag}_t"/></g>'
        f'<g transform="translate({P} 0)" mask="url(#{tag}_m)"><use href="#{tag}_t"/></g>'
        f'<g transform="translate({2 * P} 0)" mask="url(#{tag}_m)"><use href="#{tag}_t"/></g>'
    )
    return f'{defs}<g transform="translate({-o:.1f} 0)">{tiles}</g>'


def _bgsvg(k: str, f: Callable[[], str]) -> str:
    return _bgc(k, f)


def _bk(t: float, i: int = 0, per: float = 3.3) -> float:
    """Blink amount 0..1: quick close every ~per seconds, offset per figure."""
    ts = _safe_float(t, 0.0)
    ps = max(0.2, _safe_float(per, 3.3))
    u = ((ts + i * 1.13) % ps) / ps
    return max(0.0, 1.0 - abs(u - 0.5) / 0.018) if abs(u - 0.5) < 0.018 else 0.0


def _dust(t: float, y_base: int = 820, count: int = 9, op: float = 0.18) -> str:
    ts = _safe_float(t, 0.0)
    return "".join(
        f'<ellipse cx="{(i * 211 - 260 * ts) % 1800 - 100:.0f}" cy="{y_base + (i * 37) % 70}" '
        f'rx="{72 + i % 3 * 22}" ry="{11 + i % 2 * 5}" fill="{DUST_OCHRE}" opacity="{op:.2f}" stroke="none"/>'
        for i in range(count)
    )


def _blood_spawn_fx(bx: float, gy: float, b: float) -> str:
    """Clear warm-crayon blood-drop impact & clone-birth visual rings (0 <= b < 0.85)."""
    if b < 0.0 or b >= 0.85:
        return ""
    u = min(1.0, b / 0.65)
    fade = max(0.0, 1.0 - b / 0.85)
    rx1 = 26.0 + 130.0 * u
    ry1 = 6.0 + 26.0 * u
    rx2 = 16.0 + 78.0 * u
    ry2 = 4.0 + 16.0 * u
    col_h = 220.0 * sm(b / 0.35) * (1.0 - 0.6 * sm((b - 0.35) / 0.5))
    parts = [
        f'<ellipse cx="{bx:.0f}" cy="{gy:.0f}" rx="{rx1:.0f}" ry="{ry1:.0f}" fill="none" '
        f'stroke="{VERMILION}" stroke-width="{max(1.5, 5.2 * fade):.1f}" opacity="{0.82 * fade:.2f}"/>',
        f'<ellipse cx="{bx:.0f}" cy="{gy:.0f}" rx="{rx2:.0f}" ry="{ry2:.0f}" fill="{CRIMSON_DEEP}" '
        f'opacity="{0.36 * fade:.2f}" stroke="{EMBER_GOLD}" stroke-width="{max(1.0, 2.4 * fade):.1f}"/>',
    ]
    if col_h > 8.0:
        parts.append(
            f'<ellipse cx="{bx:.0f}" cy="{gy - col_h * 0.45:.0f}" rx="{26 + 14 * (1 - fade):.0f}" '
            f'ry="{col_h * 0.55:.0f}" fill="{VERMILION}" opacity="{0.22 * fade:.2f}" stroke="none"/>'
        )
    for k in range(5):
        ang = -math.pi * (0.15 + 0.175 * k)
        dist = 18.0 + 68.0 * u * (0.8 + 0.2 * (k % 2))
        px = bx + dist * math.cos(ang)
        py = gy - abs(dist * math.sin(ang)) * 1.15
        parts.append(
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{max(1.4, 4.2 * fade):.1f}" '
            f'fill="{EMBER_GOLD if k % 2 else VERMILION}" opacity="{0.88 * fade:.2f}" stroke="none"/>'
        )
    return "".join(parts)


def _warm_blood_drop(x: float, y: float, s: float = 1.2, fall: float = 0.55) -> str:
    """High-clarity warm vermilion/crimson falling blood drop with subtle specular & motion pearls."""
    xs = _safe_float(x, 800.0)
    ys = _safe_float(y, 500.0)
    ss = max(0.4, _safe_float(s, 1.2))
    fs = _safe_float(fall, 0.55, 0.0, 1.2)
    L = 28.0 * ss
    Wd = 11.5 * ss
    st = 1.0 + fs * 0.48
    return (
        f'<g transform="translate({xs:.1f} {ys:.1f}) scale(1 {st:.2f})">'
        f'<circle cx="0" cy="{-L - 8 * ss:.1f}" r="{2.8 * ss:.1f}" fill="{VERMILION}" stroke="{CRIMSON_INK}" stroke-width="1.2" opacity="0.82"/>'
        f'<circle cx="0" cy="{-L - 17 * ss:.1f}" r="{1.6 * ss:.1f}" fill="{AMBER_SPARK}" stroke="none" opacity="0.62"/>'
        f'<path d="M0 {-L:.1f} Q{Wd * 1.12:.1f} {-L * 0.08:.1f} {Wd * 0.88:.1f} {L * 0.14:.1f} '
        f'Q0 {L * 0.68:.1f} {-Wd * 0.88:.1f} {L * 0.14:.1f} Q{-Wd * 1.12:.1f} {-L * 0.08:.1f} 0 {-L:.1f} Z" '
        f'fill="{VERMILION}" stroke="{CRIMSON_INK}" stroke-width="{max(1.8, 2.5 * ss):.1f}" stroke-linejoin="round"/>'
        f'<path d="M{-Wd * 0.42:.1f} {L * 0.06:.1f} Q{-Wd * 0.48:.1f} {-L * 0.26:.1f} {-Wd * 0.08:.1f} {-L * 0.48:.1f}" '
        f'fill="none" stroke="{PEACH_RIM}" stroke-width="{max(1.5, 2.4 * ss):.1f}" opacity="0.85" stroke-linecap="round"/>'
        f'<circle cx="{-Wd * 0.24:.1f}" cy="{L * 0.24:.1f}" r="{max(1.3, 2.1 * ss):.1f}" fill="{CREAM_GLINT}" stroke="none" opacity="0.82"/>'
        f'</g>'
    )


def _bez(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    u: float,
) -> Tuple[float, float]:
    uu = _safe_float(u, 0.0, 0.0, 1.0)
    a0 = (1.0 - uu) ** 3
    a1 = 3.0 * uu * (1.0 - uu) ** 2
    a2 = 3.0 * uu * uu * (1.0 - uu)
    a3 = uu ** 3
    return (
        a0 * p0[0] + a1 * p1[0] + a2 * p2[0] + a3 * p3[0],
        a0 * p0[1] + a1 * p1[1] + a2 * p2[1] + a3 * p3[1],
    )


def _tongue_svg(pts: Sequence[Tuple[float, float]], w0: float, w1: float, t: float, wet: bool = True) -> str:
    """Layered warm-crayon tongue: sepia-crimson outline, dark under-side, vermilion body, highlight, groove, papillae, warm glints."""
    n = len(pts)
    if n < 2:
        return ""
    L: List[Tuple[float, float]] = []
    R: List[Tuple[float, float]] = []
    C: List[Tuple[float, float, float]] = []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        d = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / d, dx / d
        u = i / (n - 1)
        cap = 1.0 if u < 0.86 else math.sqrt(max(0.0, 1.0 - ((u - 0.86) / 0.14) ** 2)) * 0.95 + 0.05
        w = (w0 + (w1 - w0) * u) * cap / 2.0
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
        C.append((nx, ny, w))
    P = lambda A: " L".join(f"{px:.1f} {py:.1f}" for px, py in A)
    body = "M" + P(L + R[::-1]) + " Z"
    band_d = (
        "M"
        + P([(pts[i][0] - C[i][0] * C[i][2] * 0.35, pts[i][1] - C[i][1] * C[i][2] * 0.35) for i in range(n)])
        + " L"
        + P(R[::-1])
        + " Z"
    )
    band_l = (
        "M"
        + P(L)
        + " L"
        + P([(pts[i][0] + C[i][0] * C[i][2] * 0.38, pts[i][1] + C[i][1] * C[i][2] * 0.38) for i in range(n - 1, -1, -1)])
        + " Z"
    )
    band_m = (
        "M"
        + P([(pts[i][0] + C[i][0] * C[i][2] * 0.05, pts[i][1] + C[i][1] * C[i][2] * 0.05) for i in range(n)])
        + " L"
        + P([(pts[i][0] - C[i][0] * C[i][2] * 0.55, pts[i][1] - C[i][1] * C[i][2] * 0.55) for i in range(n - 1, -1, -1)])
        + " Z"
    )
    groove = "M" + P(pts[: max(2, int(n * 0.9))])
    rim = "M" + P([(pts[i][0] + C[i][0] * C[i][2] * 0.86, pts[i][1] + C[i][1] * C[i][2] * 0.86) for i in range(1, max(2, int(n * 0.88)))])
    dots = "".join(
        f'<circle cx="{pts[i][0] + C[i][0] * C[i][2] * ((j % 3) - 1) * 0.45:.1f}" '
        f'cy="{pts[i][1] + C[i][1] * C[i][2] * ((j % 3) - 1) * 0.45:.1f}" '
        f'r="{2.2 + (j % 2):.1f}" fill="{CORAL_WARM}" opacity="0.55" stroke="none"/>'
        for j, i in enumerate(range(2, int(n * 0.85), 2))
    )
    glint = ""
    if wet and n > 6:
        glint = "".join(
            f'<path d="M{pts[i][0] + C[i][0] * C[i][2] * 0.5:.1f} {pts[i][1] + C[i][1] * C[i][2] * 0.5:.1f} '
            f'L{pts[i + 2][0] + C[i + 2][0] * C[i + 2][2] * 0.5:.1f} {pts[i + 2][1] + C[i + 2][1] * C[i + 2][2] * 0.5:.1f}" '
            f'stroke="{CREAM_GLINT}" stroke-width="3.5" stroke-linecap="round" opacity="0.70" fill="none"/>'
            for i in range(4, int(n * 0.8), 7)
            if i + 2 < n
        )
    return (
        f'<path d="{body}" fill="{VERMILION}" stroke="{CRIMSON_INK}" stroke-width="7" stroke-linejoin="round" filter="url(#crayon)"/>'
        f'<path d="{band_m}" fill="{CRIMSON_DEEP}" opacity="0.52" stroke="none"/>'
        f'<path d="{band_d}" fill="{CRIMSON_DARK}" opacity="0.62" stroke="none"/>'
        f'<path d="{band_l}" fill="{CORAL_WARM}" opacity="0.55" stroke="none"/>'
        f'<path d="{rim}" fill="none" stroke="{PEACH_RIM}" stroke-width="2.5" opacity="0.55" stroke-linecap="round"/>'
        f'<path d="{groove}" fill="none" stroke="{CRIMSON_INK}" stroke-width="3.5" opacity="0.72" stroke-linecap="round"/>'
        f"{dots}{glint}"
    )


# ------------------------------------------------------------------ 1. Indra's court
def indra_court(t: float, boil: int = 0) -> str:
    """Full Sudharma court: Indrasana throne, Indra, Shachi, devas on thrones, crowd, chauri bearers, warm dread pulse."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    fy = int(H * 0.72)
    TS, TY = 0.86, fy + 150
    seat_y = TY - 170 * TS + 5
    bgc = _bgc("sud", lambda: ind.sudharma_bg(W, H))
    crowd, chauri = ce.court_crowd(W, H, split=True)
    sit = 1.2 * math.sin(ts * 1.4)
    indra = deva("indra", pose="seat", blink=_bk(ts, 0))
    indra.place(800, seat_y - 735 * 0.34 + sit * 0.4, 0.34)
    shachi = sh.shakti("aindri", pose="seat", blink=_bk(ts, 2))
    shachi.place(1190, 718 - 98 * 0.86 + 4 - 735 * 0.26, 0.26)
    stool = ind.Set(ind.stool_body(), 1190, 718, 0.86)
    pairs = []
    for n, x, base, sc in sorted(
        (("yama", 180, 775, 0.15), ("vayu", 468, 770, 0.15), ("agni", 335, 846, 0.18), ("varuna", 1335, 846, 0.18)),
        key=lambda q: q[2],
    ):
        pairs += mt.seated_on_throne(n, x, base + 34, sc)
    items = (
        [ind.Set(ind.kalpavriksha(), 150, fy + 120, 0.6), ind.Set(ind.kalpavriksha(), 1450, fy + 120, 0.6)]
        + crowd
        + [ind.Set(ind.indrasana(), 800, TY, TS), stool]
        + pairs
        + [indra, shachi, ind.Set(ind.indrasana(front=True), 800, TY, TS)]
        + chauri
    )
    k = 0.5 + 0.5 * math.sin(ts * 2.2)
    vign = 0.10 + 0.12 * k * sm(ts / 6.0)
    court_glow = (
        f'<ellipse cx="800" cy="430" rx="420" ry="250" fill="{GOLD_AURA}" opacity="{0.10 + 0.04 * (1 - k):.2f}" stroke="none"/>'
    )
    fg = (
        f'<defs><radialGradient id="dread" cx="50%" cy="55%" r="75%">'
        f'<stop offset="0.45" stop-color="{INK_PLUM}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{INK_PLUM}" stop-opacity="{vign + 0.24:.2f}"/>'
        f'</radialGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#dread)" stroke="none"/>'
    )
    return scene(items, bg=bgc + court_glow, w=W, h=H, boil=bs, fg=fg)


# ------------------------------------------------------------------ 2. gods in the clouds
_GOD_ACT = {
    "agni": "wave_greet",
    "indra": "point_dramatic",
    "vayu": "wave_greet",
    "varuna": "namaste_deep",
    "yama": "point_dramatic",
    "surya": "namaste_deep",
}


def _gesturing_deva(g: str, x: float, y: float, m: float, t: float, i: int) -> List[Any]:
    """Seated deva performing a human_actions gesture on his mount."""
    try:
        import canon_pose_hook as cph
        import human_actions as ha
        import myth_deva as dv

        u = 0.5 + 0.5 * math.sin(t * 1.4 + i * 1.3)
        d = getattr(ha, _GOD_ACT[g])(u)
        d = {k: v for k, v in d.items() if k in ("arms", "head_tilt", "head_nod_dy", "expression")}
        ride = mv.RIDE_D[g]
        mm = m * (0.62 if ride == "ratha" else 1.0)
        mt_obj = mv.Mount(ride).place(x, y, mm)
        sx, sy = mt_obj.seat
        ff = m * 0.4 * (0.85 if ride == "ratha" else 1.0)
        fg = cph.build_canon_with_pose(dv.deva, d, name=g, em="calm", pose="seat", blink=_bk(t, i))
        fg.place(x + sx * mm, y + sy * mm - 530 * ff, ff)
        return [mt_obj, fg]
    except Exception:
        return mv.mounted_deva(g, x, y, m=m, f=m * 0.4)


def gods_in_clouds(t: float, boil: int = 0, pale: float = 0.0) -> str:
    """Six devas on their mounts across drifting cloud banks, paling as the clones multiply."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    ps = _safe_float(pale, 0.0, 0.0, 1.0)
    sky = mb.sky_grad(W, H, [(0, "#8fa8bf"), (0.55, "#dfd5c3"), (1, "#f0d9b0")], "gic")
    far = "".join(
        mb.soft_cloud((x0 + 60 * ts * s) % (W + 400) - 200, y, rw, rh, c, op=0.72)
        for x0, y, rw, rh, c, s in (
            (100, 120, 190, 38, CLOUD_CREAM, 0.5),
            (700, 80, 240, 44, CLOUD_CREAM, 0.4),
            (1250, 160, 200, 36, CLOUD_LIGHT, 0.6),
            (420, 230, 170, 30, CLOUD_SHADE, 0.7),
        )
    )
    banks = ""
    objs: List[Any] = []
    spec = (
        ("surya", 225, 555, 0.29),
        ("agni", 560, 635, 0.33),
        ("indra", 820, 575, 0.35),
        ("vayu", 1090, 645, 0.33),
        ("varuna", 1320, 565, 0.31),
        ("yama", 425, 785, 0.29),
    )
    for i, (g, x, y, m) in enumerate(spec):
        bob = 5.0 * math.sin(ts * 1.3 + i * 1.7)
        banks += mb.soft_cloud(
            x + (85 if g == "surya" else 0),
            y + 28,
            (295 if g == "surya" else 190 * m / 0.3 * 0.8),
            34,
            CLOUD_LIGHT,
            op=0.94,
        )
        if g == "surya":
            mt_ = mv.Mount("ratha").place(x, y + bob, m * 0.95)
            sx, sy = mt_.seat
            fg_ = deva("surya", pose="seat", blink=_bk(ts, i))
            fg_.place(x + sx * m * 0.95, y + bob + sy * m * 0.95 - 530 * m * 0.4, m * 0.4)
            objs += [mt_, fg_]
        else:
            objs += _gesturing_deva(g, x, y + bob, m, ts, i)
    near = "".join(
        mb.soft_cloud((x0 - 80 * ts * s) % (W + 500) - 250, y, rw, rh, IVORY_WARM, op=0.84)
        for x0, y, rw, rh, s in ((300, 895, 330, 58, 0.8), (1100, 905, 380, 66, 1.0))
    )
    veil = f'<rect width="{W}" height="{H}" fill="{PALE_VEIL}" opacity="{0.30 * ps:.2f}" stroke="none"/>'
    return scene(objs, bg=sky + far + banks, w=W, h=H, boil=bs, fg=near + veil)


# ------------------------------------------------------------------ 3. matrikas riding in
def matrika_parade(t: float, boil: int = 0, speed: float = 210.0) -> str:
    """Seven mounted Matrikas riding across a scrolling battlefield with parallax depth and hoof dust."""
    import vahana_motion as vm

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    sp_v = _safe_float(speed, 210.0, 0.0, 1200.0)
    bgs = _bgc("bf_plain", lambda: bt.battlefield(W, H, "plain"))
    base = scroll_bg(bgs, sp_v * 0.35 * ts)
    spec = (
        ("chandika", "simha", "gallop"),
        ("brahmani", "hamsa", "wingbeat"),
        ("maheshvari", "nandi", "gallop"),
        ("kaumari", "peacock", "wingbeat"),
        ("vaishnavi", "garuda", "wingbeat"),
        ("varahi", "mahisha", "gallop"),
        ("narasimhi", "simha", "gallop"),
    )
    slots = [
        (0, 230, 605, 0.35),
        (1, 600, 605, 0.35),
        (2, 975, 605, 0.35),
        (3, 1340, 605, 0.35),
        (4, 390, 785, 0.48),
        (5, 800, 785, 0.48),
        (6, 1210, 785, 0.48),
    ]
    back_out = ""
    front_out = ""
    for i, x, y, ms in slots:
        rider, sp, gait = spec[i]
        ph = (ts * (1.5 if gait == "gallop" else 2.2) + i * 0.17) % 1.0
        dx = 8.0 * math.sin(ts * 2.0 + i)
        sh_svg = (
            f'<ellipse cx="{x + dx:.0f}" cy="{y + 16:.0f}" rx="{125 * ms:.0f}" ry="{18 * ms:.0f}" '
            f'fill="{INK_SEPIA}" opacity="0.26" stroke="none"/>'
        )
        try:
            objs, _info = vm.mounted_motion_frame(
                sp,
                rider,
                ph,
                gait,
                x=x + dx,
                y=y,
                mount_scale=ms,
                view="three_quarter",
                em="angry" if i == 0 else "calm",
                rider_uid=f"pr{i}",
            )
            chunk = sh_svg + "".join(o.svg() if hasattr(o, "svg") else str(o) for o in objs)
        except Exception:
            objs = mv.mounted(rider, x + dx, y, m=ms * 0.5, f=ms * 0.24)
            chunk = sh_svg + "".join(o.svg() if hasattr(o, "svg") else str(o) for o in objs)
        if i < 4:
            back_out += chunk
        else:
            front_out += chunk
    mid_haze = f'<rect x="0" y="540" width="{W}" height="210" fill="{DUST_OCHRE}" opacity="0.14" stroke="none"/>'
    hoof_dust = _dust(ts * 1.25, y_base=795, count=10, op=0.22)
    return scene([], bg=base, w=W, h=H, boil=bs, fg=_grade_crayon_svg(back_out + mid_haze + front_out) + hoof_dust)


# ------------------------------------------------------------------ 4. iron tide
_IRON_TIDE_MASTERS: Dict[str, List[List[str]]] = {}


def _build_iron_tide_masters(view: str) -> List[List[str]]:
    """Build 6 armor/weapon-varied Raktabija clone archetypes x 4 marching stride phases in side or 3/4 view."""
    if view in _IRON_TIDE_MASTERS:
        return _IRON_TIDE_MASTERS[view]
    from crayon_human import Arm as A
    import myth_asura as asu
    import myth_devi as md

    holds = [("mudgara", -8), ("khadga", -10), ("bhala", -10), ("dhal", -4), ("khadga", -12), ("mudgara", -8)]
    palettes = [
        None,
        asu.SPECS["soldier_spear"]["armor"],
        asu.SPECS["soldier_sword"]["armor"],
        dict(bz="#8a4a3a", bd="#5a2a24", bl="#d99a7a", ir="#5a4a6a", crest="#445a68", crest_l="#72969e"),
        dict(bz="#5a7a6a", bd="#2e4a3e", bl="#a8c8b0", ir="#8a8fa0", crest="#dca23a", crest_l="#f0c670"),
        dict(bz="#c8a24a", bd="#7a5a1c", bl="#f4e0a0", ir="#3a3a4a", crest="#6a2a8a", crest_l="#9470a6"),
    ]
    vw_arg = "side" if view == "side" else "three_quarter"
    out_ms: List[List[str]] = []
    for i, (h_wpn, ang) in enumerate(holds):
        frames: List[str] = []
        for p_idx in range(4):
            stride_ph = p_idx / 4.0
            w = stride_ph * 2.0 * math.pi
            s = math.sin(w)
            c = math.cos(w)
            if view == "side":
                l_th = 26.0 * s
                r_th = -26.0 * s
                legs = {
                    "profile": 1,
                    "L": {"thigh": round(l_th, 1), "shin": round(l_th - (26.0 * max(0.0, -s) + 12.0 * max(0.0, c)), 1), "foot": round(-14.0 * s, 1), "lift": round(0.24 * max(0.0, c), 2)},
                    "R": {"thigh": round(r_th, 1), "shin": round(r_th - (26.0 * max(0.0, s) + 12.0 * max(0.0, -c)), 1), "foot": round(14.0 * s, 1), "lift": round(0.24 * max(0.0, -c), 2)},
                }
                L = A("L", round(-(22.0 - 15.0 * s), 1), round(-(52.0 - 11.0 * s), 1), hand="fist", hold="dhal" if (h_wpn == "dhal" or i == 3) else None, hold_dy=-4)
                R = A("R", round(30.0 + 16.0 * s, 1), round(64.0 + 13.0 * s, 1), hand="fist", hold=h_wpn if h_wpn != "dhal" else "khadga", hold_dy=-6, hold_angle=round(ang + 10.0 * s, 1))
            else:
                legs = {
                    "L": {"thigh": round(6.0 + 22.0 * s, 1), "shin": round(-6.0 - 20.0 * max(0.0, -s), 1), "foot": round(-12.0 * s, 1), "lift": round(0.22 * max(0.0, s), 2)},
                    "R": {"thigh": round(6.0 - 22.0 * s, 1), "shin": round(-6.0 - 20.0 * max(0.0, s), 1), "foot": round(12.0 * s, 1), "lift": round(0.22 * max(0.0, -s), 2)},
                }
                L = A("L", round(28.0 - 12.0 * s, 1), round(12.0 + 10.0 * s, 1), hand="fist", hold="dhal" if (h_wpn == "dhal" or i == 3) else None, hold_dy=-4)
                R = A("R", round(30.0 + 14.0 * s, 1), round(34.0 - 12.0 * s, 1), hand="fist", hold=h_wpn if h_wpn != "dhal" else "khadga", hold_dy=-6, hold_angle=round(ang - 12.0 * s, 1))

            f = md.raktabija(
                f"it_{view[0]}{i}_{p_idx}",
                "angry",
                arms=[L, R],
                legs=legs,
                view=vw_arg,
                facing=1,
                cloth_sway=round(7.0 * s, 1),
                halo=False,
                beard=["handlebar", None, "goatee", "full", None, "handlebar"][i],
                face=["square", "round", "oval", "square", "long", "round"][i],
                build=[1.26, 1.14, 1.22, 1.34, 1.18, 1.26][i],
                hair=["short", "short", "baldhead", "short", "short", "baldhead"][i],
            )
            if palettes[i]:
                asu._recolor(f, palettes[i])
            if i in (2, 4):
                asu._horn(f, "#4a3030", 0.7)
            f.place(540, 1800, 1.0)
            frames.append(_grade_crayon_svg(f.svg()))
        out_ms.append(frames)
    _IRON_TIDE_MASTERS[view] = out_ms
    return out_ms


def iron_tide(t: float, boil: int = 0, speed: float = 170.0) -> str:
    """Raktabija clones marching across a scrolling battlefield in dynamic side/3/4 stride silhouettes."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    sp_v = _safe_float(speed, 170.0, 0.0, 1200.0)
    ms_side = _build_iron_tide_masters("side")
    ms_tq = _build_iron_tide_masters("3/4")
    bgs = _bgc("bf_plain", lambda: bt.battlefield(W, H, "plain"))
    base = scroll_bg(bgs, sp_v * 0.3 * ts)
    g = random.Random(11)
    # Back & mid ranks march in crisp side profile (archetypes 0..2); foreground vanguard charges in 3/4 stride (archetypes 3..5)
    rows = (
        (0.105, 646, 13, 0.16, "its", (0, 1, 2)),
        (0.160, 742, 9, 0.12, "its", (0, 1, 2)),
        (0.235, 850, 6, 0.0, "itq", (3, 4, 5)),
    )
    used_defs: Dict[str, str] = {}
    out = ""
    for r, (s, y0, n, haze_op, pref, arch_pool) in enumerate(rows):
        sp = sp_v * (0.55 + 0.45 * r)
        per = (W + 320) / n * 1.0
        for i in range(n):
            ph = g.uniform(0, 6.28318)
            k = g.choice(arch_pool)
            jit = g.uniform(-24, 24)
            yy = y0 + g.uniform(-8, 8)
            x = (i * per + jit - sp * ts) % (W + 320) - 160
            cycle = (ts * 1.85 + ph / 6.28318) % 1.0
            pose = int(cycle * 4.0) % 4
            def_id = f"{pref}_{k}_{pose}"
            if def_id not in used_defs:
                used_defs[def_id] = ms_side[k][pose] if pref == "its" else ms_tq[k][pose]
            bob = abs(math.sin(cycle * 2.0 * math.pi)) * 8.0 * s * 3.0
            lean = -4.2 - 1.5 * math.sin(cycle * 2.0 * math.pi)
            out += f'<ellipse cx="{x:.0f}" cy="{yy + 4:.0f}" rx="{155 * s:.0f}" ry="{20 * s:.0f}" fill="{INK_SEPIA}" opacity="0.30" stroke="none"/>'
            out += (
                f'<g transform="translate({x:.0f} {yy - bob:.1f}) rotate({lean:.1f}) '
                f'scale({-s:.3f} {s:.3f}) translate(-540 -2915)"><use href="#{def_id}"/></g>'
            )
        if haze_op > 0:
            out += f'<rect x="0" y="{y0 - 90}" width="{W}" height="150" fill="{DUST_OCHRE}" opacity="{haze_op:.2f}" stroke="none"/>'
    # Rising warm crimson-gold embers signifying blood-born multiplication
    embers = ""
    for j in range(18):
        gj = random.Random(410 + j)
        ex = (gj.uniform(80, 1540) - 45 * ts) % W
        u = (ts * 0.4 + gj.uniform(0, 1.0)) % 1.0
        ey = 830 - 320 * u
        embers += (
            f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{3.2 * (1 - u) + 1.1:.1f}" '
            f'fill="{VERMILION if j % 3 else EMBER_GOLD}" opacity="{0.75 * (1 - u):.2f}" stroke="none"/>'
        )
    dust = _dust(ts)
    defs = "<defs>" + "".join(f'<g id="{did}">{dsvg}</g>' for did, dsvg in used_defs.items()) + "</defs>"
    return scene([], bg=base, w=W, h=H, boil=bs).replace("</svg>", f"{defs}{out}{embers}{dust}</svg>")


# ------------------------------------------------------------------ 5. Kali's tongue devours the clones
def kali_devour(t: float, boil: int = 0, n_each: int = 5) -> str:
    """Kali opens her mouth, her tongue unrolls to the ground, lashes out alternating sides, lifts and devours clones."""
    import myth_devi as md

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    ne = _safe_int(n_each, 5, 1, 10)
    if not fx._ms:
        fx._ms.extend(fx.clone_masters())
    ms = fx._ms
    s = 0.47
    gy = 852
    kx = 800
    cl = []
    g = random.Random(4)
    for j in range(ne):
        for sd in (1, -1):
            x = kx + sd * (155 + j * 106)
            cl.append(dict(x=x, k=g.randrange(6), ph=g.uniform(0, 6.28), y=gy - 6 + g.uniform(-5, 5), side=sd))
    T0, GROW, C = 1.0, 2.2, 0.86
    for i, c in enumerate(cl):
        c["t0"] = T0 + GROW + i * C
        c["tg"] = c["t0"] + (0.30 if i else 0.0)
        c["te"] = c["tg"] + 0.50
    t_end = cl[-1]["te"]
    gulp = sum(max(0.0, 1.0 - abs(ts - c["te"]) / 0.22) for c in cl)
    ky = gy - 1150 * s - 4.0 * abs(math.sin(ts * 1.6)) - 3.0 * gulp
    lean = 0.0
    for c in cl:
        d_ = 1 if c["x"] > kx else -1
        if c["t0"] <= ts < c["tg"] and ts >= cl[0]["t0"]:
            lean = 3.2 * d_ * math.sin(math.pi * 0.5 * (ts - c["t0"]) / max(0.01, c["tg"] - c["t0"]))
        elif c["tg"] <= ts < c["te"]:
            lean = 3.2 * d_ * (1.0 - (ts - c["tg"]) / (c["te"] - c["tg"])) * 0.8
    lean += -2.0 * sm((ts - T0 + 0.2) / 0.8) * (1.0 - sm((ts - T0 - 1.0) / 1.2))
    k = md.kali("kd", em="angry")
    k.place(kx, ky, s)
    mx0, my0 = kx, ky + 139 * s + 6
    a_ = math.radians(lean)
    dx_, dy_ = mx0 - kx, my0 - gy
    mouth = (kx + dx_ * math.cos(a_) - dy_ * math.sin(a_), gy + dx_ * math.sin(a_) + dy_ * math.cos(a_))
    kobj = fx.Rot(k, kx, gy, lean)
    bgs = fx._bg("night")
    kali_aura = (
        f'<defs><radialGradient id="kdaura" cx="50%" cy="48%" r="48%">'
        f'<stop offset="0" stop-color="{VERMILION}" stop-opacity="0.22"/>'
        f'<stop offset="0.55" stop-color="{CRIMSON_DARK}" stop-opacity="0.12"/>'
        f'<stop offset="1" stop-color="{INK_PLUM}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<ellipse cx="{kx}" cy="{gy - 300}" rx="340" ry="340" fill="url(#kdaura)" stroke="none"/>'
    )
    mo = sm((ts - T0 + 0.2) / 0.8) * (1.0 - sm((ts - t_end - 0.6) / 0.8))
    tip = None
    curl = 0.0
    arc = 0.0
    if T0 <= ts < cl[0]["t0"]:
        u = sm((ts - T0) / GROW)
        c = cl[0]
        tx, ty = c["x"] - 40 * c["side"], c["y"] - 30
        tip = (mouth[0] + (tx - mouth[0]) * u, mouth[1] + (ty - mouth[1]) * u)
        arc = 80.0 * math.sin(math.pi * u) + 60.0 * (1.0 - u)
    else:
        for c in cl:
            if c["t0"] <= ts < c["te"]:
                tx, ty = c["x"], c["y"] - 125
                if ts < c["tg"]:
                    u = 1.0 - (1.0 - (ts - c["t0"]) / max(0.01, c["tg"] - c["t0"])) ** 3
                    tip = (mouth[0] + (tx - mouth[0]) * u, mouth[1] + (ty - mouth[1]) * u)
                    arc = 40.0 * math.sin(math.pi * u)
                else:
                    r = (ts - c["tg"]) / (c["te"] - c["tg"])
                    r2 = r * r * (3.0 - 2.0 * r)
                    tip = (
                        tx + (mouth[0] - tx) * r2,
                        ty + (mouth[1] + 30 - ty) * r2 - 70.0 * math.sin(math.pi * r2),
                    )
                    curl = 1.0
                    arc = 0.0
                break
    tongue = ""
    shadow = ""
    if tip is not None and mo > 0.05:
        dx, dy = tip[0] - mouth[0], tip[1] - mouth[1]
        ln = math.hypot(dx, dy)
        p1 = (mouth[0] + dx * 0.12, mouth[1] + max(40.0, abs(dy) * 0.45))
        p2 = (mouth[0] + dx * 0.7, mouth[1] + dy * 0.75 - arc)
        pts = []
        for i in range(41):
            u = i / 40.0
            x, y = _bez(mouth, p1, p2, tip, u)
            wv = 9.0 * math.sin(u * 9.0 - ts * 9.0) * math.sin(math.pi * u) * min(1.0, ln / 300.0)
            pts.append((x + wv * 0.6, y + wv))
        if curl:
            for i in range(33, 41):
                a = (i - 32) / 8.0
                pts[i] = (
                    pts[i][0] + 22.0 * math.sin(a * 3.0) * (1 if tip[0] > kx else -1),
                    pts[i][1] - 26.0 * a * a,
                )
        if ln > 24.0:
            tongue = _tongue_svg(pts, 56, 28, ts)
            sh_op = 0.28 * min(1.0, (tip[1] - 600.0) / 200.0 if tip[1] > 600.0 else 0.0)
            shadow = f'<ellipse cx="{tip[0]:.0f}" cy="{gy + 6:.0f}" rx="{70 * min(1.0, ln / 300.0):.0f}" ry="10" fill="{INK_SEPIA}" opacity="{sh_op:.2f}" stroke="none"/>'
    defs = "<defs>" + "".join(f'<g id="kdm{kk}_{p}">{ms[kk][p]}</g>' for kk in range(6) for p in (0, 1)) + "</defs>"
    out = ""
    front = ""
    for c in cl:
        if ts >= c["te"]:
            continue
        flip = -1 if c["x"] > kx else 1
        panic = max(0.0, min(1.0, (ts - (T0 + 1.2)) / 1.5))
        pose = 1 if math.sin(ts * (6 + 8 * panic) + c["ph"]) > 0 else 0
        if ts >= c["tg"]:
            r = (ts - c["tg"]) / (c["te"] - c["tg"])
            r2 = r * r * (3.0 - 2.0 * r)
            tx, ty = c["x"], c["y"] - 125
            cx = tx + (mouth[0] - tx) * r2
            cy = ty + (mouth[1] + 30 - ty) * r2 - 70.0 * math.sin(math.pi * r2) + 60.0 * (1.0 - r2)
            sc = 0.2 * (1.0 - 0.92 * max(0.0, (r - 0.55) / 0.45) ** 1.2)
            rot = 28.0 * math.sin(r * 14.0) * (1.0 - r)
            sq = 1.0 + 0.12 * math.sin(r * 18.0)
            out += (
                f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({rot:.1f}) '
                f'scale({sc * flip * (1.0 / sq):.3f} {sc * sq:.3f}) translate(-540 -{2915 - 330})">'
                f'<use href="#kdm{c["k"]}_{pose}"/></g>'
            )
            if r < 0.6:
                front += (
                    f'<ellipse cx="{cx:.0f}" cy="{cy - 78 * sc / 0.2:.0f}" rx="{22 * sc / 0.2:.0f}" ry="{7 * sc / 0.2:.0f}" '
                    f'fill="none" stroke="{CRIMSON_INK}" stroke-width="{16 * sc / 0.2 + 6:.0f}" stroke-linecap="round"/>'
                    f'<ellipse cx="{cx:.0f}" cy="{cy - 78 * sc / 0.2:.0f}" rx="{22 * sc / 0.2:.0f}" ry="{7 * sc / 0.2:.0f}" '
                    f'fill="none" stroke="{VERMILION}" stroke-width="{16 * sc / 0.2:.0f}" stroke-linecap="round"/>'
                )
            if r < 0.3:
                for q in range(7):
                    ang = q * 0.9 + c["ph"]
                    dd = 40.0 * r / 0.3 * (1.0 + (q % 3) * 0.4)
                    front += (
                        f'<circle cx="{c["x"] + dd * math.cos(ang):.0f}" '
                        f'cy="{c["y"] - 125 - dd * abs(math.sin(ang)) * 1.2 + 30 * (r / 0.3) ** 2:.0f}" '
                        f'r="{4.0 - 2.5 * r / 0.3:.1f}" fill="{CRIMSON_DEEP}" stroke="none"/>'
                    )
        else:
            bob = abs(math.sin(ts * (5 + 6 * panic) + c["ph"])) * (5 + 6 * panic)
            cl_lean = -flip * 7.0 * panic
            jx = 4.0 * panic * math.sin(ts * 17 + c["ph"])
            out += f'<ellipse cx="{c["x"]:.0f}" cy="{c["y"] + 4:.0f}" rx="36" ry="7" fill="{INK_SEPIA}" opacity="0.32" stroke="none"/>'
            out += (
                f'<g transform="translate({c["x"] + jx:.0f} {c["y"] - bob:.1f}) rotate({cl_lean:.1f}) '
                f'scale({0.2 * flip:.3f} 0.2) translate(-540 -2915)"><use href="#kdm{c["k"]}_{pose}"/></g>'
            )
    my = mouth[1] - 6
    mouth_svg = ""
    if mo > 0.03:
        rx, ry = 13.0 + 14.0 * mo, 4.0 + 20.0 * mo
        mx = mouth[0]
        jaw = (
            f'<path d="M{mx - rx * 1.05:.0f} {my + ry * 0.9:.0f} Q{mx:.0f} {my + ry * 2.5 + 6 * mo:.0f} '
            f'{mx + rx * 1.05:.0f} {my + ry * 0.9:.0f} Q{mx:.0f} {my + ry * 1.7:.0f} '
            f'{mx - rx * 1.05:.0f} {my + ry * 0.9:.0f} Z" fill="#3d4978" stroke="{INK_PLUM}" stroke-width="4" filter="url(#crayon)"/>'
            f'<path d="M{mx - rx * 0.8:.0f} {my + ry * 1.35:.0f} Q{mx:.0f} {my + ry * 1.7:.0f} '
            f'{mx + rx * 0.8:.0f} {my + ry * 1.35:.0f}" fill="none" stroke="{CRIMSON_DEEP}" stroke-width="3.5" opacity="0.82"/>'
        )
        mouth_svg = jaw + (
            f'<ellipse cx="{mx:.0f}" cy="{my + ry * 0.5:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
            f'fill="{INK_PLUM}" stroke="{CRIMSON_INK}" stroke-width="4" filter="url(#crayon)"/>'
            f'<path d="M{mx - rx * 0.7:.0f} {my + 1:.0f} l{rx * 0.22:.0f} {ry * 0.55:.0f} l{rx * 0.22:.0f} {-ry * 0.5:.0f} Z '
            f'M{mx + rx * 0.7:.0f} {my + 1:.0f} l{-rx * 0.22:.0f} {ry * 0.55:.0f} l{-rx * 0.22:.0f} {-ry * 0.5:.0f} Z" '
            f'fill="{IVORY_WARM}" stroke="{INK_UMBER}" stroke-width="2"/>'
        )
    glow = (
        f'<ellipse cx="{kx}" cy="{mouth[1] + 46:.0f}" rx="{44 + 30 * gulp:.0f}" ry="{36 + 24 * gulp:.0f}" '
        f'fill="{VERMILION}" opacity="{min(0.48, 0.08 + 0.40 * gulp):.2f}" stroke="none"/>'
    )
    svg = scene([kobj], bg=bgs + kali_aura, w=W, h=H, boil=bs)
    return svg.replace("</svg>", f"{defs}{out}{shadow}{glow}{mouth_svg}{tongue}{front}</svg>")


# ------------------------------------------------------------------ 6. weapon spotlight
def weapon_spotlight(t: float, boil: int = 0) -> str:
    """Aindri, Vaishnavi, Maheshvari, Kaumari stand in a warm temple niche row; each lifts into a golden spotlight."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    names = ("aindri", "vaishnavi", "maheshvari", "kaumari")
    cues = (4.0, 4.9, 5.8, 6.6)
    bg = _bgc("sud", lambda: ind.sudharma_bg(W, H))
    objs: List[Any] = []
    fg = ""
    xs = (330, 640, 960, 1270)
    cur = max([i for i, c in enumerate(cues) if ts >= c] + [-1])
    for i, n in enumerate(names):
        act = sm((ts - cues[i]) / 0.5) * (1.0 - sm((ts - cues[i] - 1.0) / 0.4))
        s = 0.42 + 0.08 * act
        f = sh.shakti(n, em="angry" if act > 0.5 else "calm", pose="stand", blink=_bk(ts, i))
        f.place(xs[i], 855 - 1150 * s - 5.0 * act * math.sin(ts * 6.0), s)
        objs.append(f)
        if act > 0.02:
            fg += (
                f'<polygon points="{xs[i] - 90},0 {xs[i] + 90},0 {xs[i] + 200},880 {xs[i] - 200},880" '
                f'fill="{GOLD_AURA}" opacity="{0.14 * act:.2f}" stroke="none"/>'
                f'<ellipse cx="{xs[i]}" cy="{855 - 1150 * s * 0.58:.0f}" rx="{165 + 35 * act:.0f}" ry="360" '
                f'fill="{GOLD_AURA}" opacity="{0.18 * act:.2f}" stroke="none"/>'
                f'<ellipse cx="{xs[i]}" cy="856" rx="{130 + 30 * act:.0f}" ry="24" '
                f'fill="{EMBER_GOLD}" opacity="{0.26 * act:.2f}" stroke="none"/>'
            )
    dim = f'<rect width="{W}" height="{H}" fill="{INK_SEPIA}" opacity="{0.36 if cur >= 0 else 0.14:.2f}" stroke="none"/>'
    return scene(objs, bg=bg + dim, w=W, h=H, boil=bs, fg=fg)


# ------------------------------------------------------------------ 7. gods driven into exile
def gods_exile(t: float, boil: int = 0) -> str:
    """Five mounted devas retreating across the scrolling Himalayan foothills."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    bgs = _bgc("him", lambda: mb.himalaya_ganga(W, H))
    base = scroll_bg(bgs, 70.0 * ts)
    objs: List[Any] = []
    spec = (
        ("indra", 250, 715, 0.29),
        ("agni", 545, 735, 0.29),
        ("vayu", 820, 700, 0.28),
        ("varuna", 1110, 740, 0.29),
        ("yama", 1370, 710, 0.27),
    )
    for i, (g, x, y, m) in enumerate(spec):
        bob = 5.0 * abs(math.sin(ts * 2.4 + i))
        objs += mv.mounted_deva(g, x, y - bob, m=m, f=m * 0.4)
    mist = "".join(
        mb.soft_cloud((x0 - 55 * ts * s) % (W + 460) - 230, y, rw, rh, CLOUD_SHADE, op=0.42)
        for x0, y, rw, rh, s in ((260, 845, 340, 48, 0.7), (980, 865, 380, 54, 1.0))
    )
    veil = f'<rect width="{W}" height="{H}" fill="{EXILE_MIST}" opacity="0.22" stroke="none"/>'
    return scene(objs, bg=base, w=W, h=H, boil=bs, fg=mist + veil)


# ------------------------------------------------------------------ 8. Chandika leaps through the ranks
def chandika_leap(t: float, boil: int = 0) -> str:
    """Chandika on Simha roars and pounces through Raktabija clones; crimson sparks rise and never land."""
    import vahana_motion as vm

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    if not fx._ms:
        fx._ms.extend(fx.clone_masters())
    ms = fx._ms
    bgs = _bgc("bf_plain", lambda: bt.battlefield(W, H, "plain"))
    base = scroll_bg(bgs, 120.0 * ts)
    defs = "<defs>" + "".join(f'<g id="clm{k}_{p}">{ms[k][p]}</g>' for k in range(6) for p in (0, 1)) + "</defs>"
    g = random.Random(9)
    out = ""
    sparks = ""
    for i in range(16):
        x = (i * 130 + 60 - 200 * ts) % 1900 - 150
        yy = 790 + g.uniform(-30, 30)
        ph = g.uniform(0, 6.28)
        k = g.randrange(6)
        s_ = 0.17 + 0.02 * (i % 3)
        pose = 1 if math.sin(ts * 8 + ph) > 0 else 0
        out += f'<ellipse cx="{x:.0f}" cy="{yy + 4:.0f}" rx="32" ry="6" fill="{INK_SEPIA}" opacity="0.30" stroke="none"/>'
        out += f'<g transform="translate({x:.0f} {yy:.0f}) scale({-s_:.3f} {s_:.3f}) translate(-540 -2915)"><use href="#clm{k}_{pose}"/></g>'
    for j in range(46):
        gj = random.Random(100 + j)
        x0 = gj.uniform(220, 1440)
        ph = gj.uniform(0, 3.0)
        u = (ts * 0.55 + ph) % 1.0
        sx = x0 + 60.0 * math.sin(u * 5.0 + j)
        sy = 760.0 - 420.0 * u - 60.0 * u * u
        sparks += (
            f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{4.5 * (1 - u) + 1.2:.1f}" '
            f'fill="{VERMILION if j % 3 else EMBER_GOLD}" opacity="{0.90 * (1 - u):.2f}" stroke="none"/>'
        )
    ph = (ts % 3.2) / 3.2
    x = 760.0 + 65.0 * math.sin(ts * 1.1)
    if ph < 0.22:
        g_svg = str(
            vm.mounted_combat_frame(
                "simha", "chandika", "lion_roar", ph / 0.22, "three_quarter", 1, W, H, standalone=False, x=0, y=0, em="angry"
            )
        )
    else:
        g_svg = str(
            vm.mounted_combat_frame(
                "simha", "chandika", "pounce_maul", ph, "three_quarter", 1, W, H, standalone=False, x=0, y=0, em="angry"
            )
        )
    trail = (
        f'<path d="M{x - 240:.0f} 720 Q{x - 90:.0f} 560 {x + 40:.0f} 610" fill="none" '
        f'stroke="{EMBER_GOLD}" stroke-width="14" stroke-linecap="round" opacity="0.28"/>'
        f'<path d="M{x - 210:.0f} 748 Q{x - 70:.0f} 605 {x + 55:.0f} 645" fill="none" '
        f'stroke="{VERMILION}" stroke-width="8" stroke-linecap="round" opacity="0.24"/>'
    )
    sh_lion = f'<ellipse cx="{x:.0f}" cy="842" rx="180" ry="26" fill="{INK_SEPIA}" opacity="0.30" stroke="none"/>'
    grp = f'{sh_lion}<g transform="translate({x:.0f} 832) scale(0.98)">{g_svg}</g>'
    return scene([], bg=base + defs + out, w=W, h=H, boil=bs, fg=trail + _grade_crayon_svg(grp) + sparks)


def _leap_compose(fs: Sequence[Any], base: str, boil: int, defs: str, out: str, sparks: str, trail: str) -> str:
    return scene(fs, bg=base + defs + out, w=W, h=H, boil=_safe_int(boil, 0, 0, 8), fg=trail + sparks)


# ------------------------------------------------------------------ 9. Kali canopy
def kali_canopy(t: float, boil: int = 0) -> str:
    """Kali expands into a cosmic presence; her vast tongue canopy intercepts every falling blood-spark above dry earth."""
    import myth_devi as md

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    s = 0.51
    gy = 870
    kx = 310
    k = md.kali("kcn", em="angry")
    ky = gy - 1150 * s - 5.0 * math.sin(ts * 1.3)
    k.place(kx, ky, s)
    mouth = (kx, ky + 139 * s + 6)
    cosmos = (
        f'<defs><radialGradient id="cc" cx="28%" cy="36%" r="90%">'
        f'<stop offset="0" stop-color="{NIGHT_TOP}"/>'
        f'<stop offset="0.58" stop-color="{NIGHT_MID}"/>'
        f'<stop offset="1" stop-color="{NIGHT_BOT}"/>'
        f'</radialGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#cc)"/>'
        + "".join(
            f'<circle cx="{(i * 137) % W}" cy="{(i * 71) % 520}" r="{1.0 + i % 3 * 0.6:.1f}" '
            f'fill="{IVORY_WARM if i % 3 else GOLD_AURA}" opacity="{0.35 + 0.30 * math.sin(ts * 2 + i):.2f}"/>'
            for i in range(60)
        )
    )
    ext = sm(ts / 2.2)
    p0 = mouth
    p1 = (mouth[0] + 165, mouth[1] + 185)
    p2 = (710, 635 + 8 * math.sin(ts * 2.0))
    p3 = (mouth[0] + 125 + 1010 * ext, 685 + 14 * math.sin(ts * 2.4 + 1.0))
    pts = []
    for i in range(61):
        u = i / 60.0
        x, y = _bez(p0, p1, p2, p3, u)
        wv = 10.0 * math.sin(u * 8.0 - ts * 5.0) * math.sin(math.pi * u)
        pts.append((x, y + wv))
    tongue = _tongue_svg(pts, 78, 56, ts)
    sp = ""
    flashes = ""
    for j in range(40):
        gj = random.Random(300 + j)
        x0 = gj.uniform(540, 1490)
        t0 = gj.uniform(0.0, 3.0)
        dur = gj.uniform(1.4, 2.4)
        u = ((ts - t0) / dur) % 1.0 if ts > t0 else None
        if u is None or ext < 0.35:
            continue
        nearest = min(pts, key=lambda p: abs(p[0] - x0))
        yt = nearest[1] - 22 if abs(nearest[0] - x0) <= 45 else 710
        sy = -20.0 + (yt + 20.0) * u * u
        if u < 0.97:
            sp += (
                f'<path d="M{x0:.0f} {sy:.0f} v-26" stroke="{AMBER_SPARK}" stroke-width="3.2" stroke-linecap="round" opacity="0.58"/>'
                f'<ellipse cx="{x0:.0f}" cy="{sy:.0f}" rx="4.5" ry="6.8" fill="{VERMILION}" stroke="{CRIMSON_INK}" stroke-width="1.2" opacity="0.95"/>'
            )
        if u > 0.88:
            fu = (u - 0.88) / 0.12
            flashes += (
                f'<circle cx="{x0:.0f}" cy="{yt:.0f}" r="{10 + 30 * fu:.0f}" fill="none" '
                f'stroke="{EMBER_GOLD}" stroke-width="2.5" opacity="{max(0.0, 0.72 * (1 - fu)):.2f}"/>'
                f'<circle cx="{x0:.0f}" cy="{yt:.0f}" r="{6 + 14 * fu:.0f}" fill="{AMBER_SPARK}" '
                f'opacity="{max(0.0, 0.55 * (1 - fu)):.2f}" stroke="none"/>'
            )
    # Cracked dry earth beneath tongue canopy showing zero drops reach the ground
    cracks = "".join(
        f'<path d="M{110 + i * 165} 788 l{22 + (i % 3) * 14} 28 l{-16} 34 l{28} 32" '
        f'fill="none" stroke="#5e3e2c" stroke-width="2.8" opacity="0.70" stroke-linecap="round"/>'
        for i in range(9)
    )
    dry = f'<rect x="0" y="762" width="{W}" height="{H - 762}" fill="{DRY_EARTH}" opacity="0.72" stroke="none"/>{cracks}'
    svg = scene([k], bg=cosmos + dry, w=W, h=H, boil=bs)
    return svg.replace("</svg>", f"{sp}{tongue}{flashes}</svg>")


# ------------------------------------------------------------------ 10. Chandika's final blows; Kali intercepts the last spark
def final_blows(t: float, boil: int = 0) -> str:
    """Chandika unleashes her final barrage on Raktabija; Kali intercepts the falling blood-drop mid-air."""
    import myth_devi as md

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    bgs = fx._bg("night")
    gy = 842
    sc = 0.48
    r = md.raktabija("rkf", em="angry", blink=_bk(ts, 3))
    stag = 12.0 * math.sin(min(1.0, (ts % 3.0) / 0.3) * math.pi) * (1 if ts < 9.0 else 0)
    rx_pos = 1120 + stag - (60 if ts > 9.0 else 0)
    r.place(rx_pos, gy - 1150 * sc, sc)
    _u = (ts % 3.0) / 3.0 if ts < 9.0 else 0.0
    c = sh.shakti(
        "chandika",
        em="angry",
        pose="stand",
        combat_combo="all_weapons_barrage",
        combat_phase=min(1.0, max(0.0, (_u - 0.1) / 0.5)) if ts < 9.0 else 0.0,
        blink=_bk(ts, 1),
    )
    lunge = 28.0 * math.sin(math.pi * min(1.0, (ts % 3.0) / 0.6)) if ts < 9.0 else 0.0
    c.place(415 + lunge, gy - 1150 * sc, sc)
    k = md.kali("kfn", em="calm", blink=_bk(ts, 4))
    k.place(775, gy - 1150 * 0.42, 0.42)
    fg = ""
    k_i = int(ts // 3.0) if ts < 9.0 else 3
    u = (ts % 3.0) if ts < 9.0 else 0.0
    cols = (IVORY_WARM, GOLD_AURA, CREAM_GLINT)
    n = min(max(0, k_i), 2)
    if ts < 9.0 and 0.15 < u < 0.75:
        v = (u - 0.15) / 0.6
        fg += bt.weapon_trail(
            [(555 + lunge, 555), (700 + lunge, 515 - 20 * n), (865, 555 + 10 * n), (1035, 595)],
            cols[n],
            24,
            v,
        )
    if ts < 9.0 and 0.5 < u < 1.4:
        fg += bt.spark_clash(1035, 595, 1.2, (u - 0.5) / 0.9, ang=10)
    if ts < 9.0 and u > 0.6:
        v = (u - 0.6) / 2.2
        dx = 1035.0 - 135.0 * v
        dy = 615.0 + 115.0 * v - 60.0 * math.sin(v * math.pi)
        # Curved trajectory guide showing the drop arcing toward Kali
        fg += (
            f'<path d="M1035 615 Q960 560 {dx:.0f} {dy:.0f}" fill="none" '
            f'stroke="{VERMILION}" stroke-width="2.5" stroke-dasharray="6 8" opacity="0.48"/>'
        )
        fg += _warm_blood_drop(dx, dy, 1.35, fall=0.6)
        if v > 0.50:
            f2 = sm((v - 0.50) / 0.25) * (1.0 - sm((v - 0.85) / 0.15))
            mp = (775.0, gy - 1150 * 0.42 + 139 * 0.42 + 4)
            tip_x = mp[0] + (dx - mp[0]) * f2
            tip_y = mp[1] + (dy - mp[1]) * f2
            pts = [_bez(mp, (mp[0] + 45, mp[1] + 28), (dx - 75, dy - 28), (tip_x, tip_y), i / 24.0) for i in range(25)]
            if f2 > 0.08:
                fg += _tongue_svg(pts, 26, 14, ts)
                if f2 > 0.72:
                    fg += f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="{18 * f2:.0f}" fill="none" stroke="{EMBER_GOLD}" stroke-width="3" opacity="0.72"/>'
    return scene([c, k, r], bg=bgs, w=W, h=H, boil=bs, fg=_grade_crayon_svg(fg))


# ------------------------------------------------------------------ 11. the mothers attack together
def mothers_assault(t: float, boil: int = 0) -> str:
    """Aindri, Vaishnavi, Kaumari & Varahi strike Raktabija; every hit spills blood that ignites a new clone."""
    import myth_devi as md
    import weapon_blunt_vajra as wb
    import weapon_chakra as wc
    import weapon_polearms as wp

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    if not fx._ms:
        fx._ms.extend(fx.clone_masters())
    gy = 842
    tx, ty = 1320, 455
    bgs = fx._bg("plain")
    hits = (1.5, 3.6, 6.0, 8.3)
    objs: List[Any] = []
    fg = ""
    fl_win = {"aindri": (0.6, 2.7, "vajra"), "vaishnavi": (2.8, 4.9, "chakra_d"), "kaumari": (5.2, 7.3, "vel")}
    for gi, (n, x, hit_t) in enumerate((("aindri", 175, 1.5), ("vaishnavi", 495, 3.6), ("kaumari", 815, 6.0))):
        s = 0.36
        a0, a1, wn = fl_win[n]
        f = sh.shakti(n, em="angry", pose="stand", hide_hand_weapon=(wn if a0 <= ts <= a1 else None), blink=_bk(ts, gi))
        lunge = 18.0 * math.sin(math.pi * max(0.0, min(1.0, (ts - hit_t + 0.9) / 0.8)))
        f.place(x + lunge, gy - 1150 * s, s)
        objs.append(f)
    u = max(0.0, min(1.0, (ts - 7.0) / 1.3))
    vx = -250.0 + 1280.0 * u * u if ts > 7.0 else -400.0
    if 7.0 < ts < 9.6:
        objs += mv.mounted("varahi", vx, 895, m=0.76, f=0.37, em="angry")
    st = sum(14.0 * math.sin(math.pi * max(0.0, min(1.0, (ts - h) / 0.5))) * (1 if 0 <= ts - h < 0.5 else 0) for h in hits)
    r = md.raktabija("mar", em="angry", blink=_bk(ts, 5))
    r.place(tx + st, gy - 1150 * 0.48, 0.48)
    objs.append(fx.Rot(r, tx + st, gy, -5.0 * st / 14.0 if st else 0.0))

    def _flight(t0: float, th: float, tr: float, hx: float, hy: float, arc: float) -> Optional[Tuple[float, float, float, bool]]:
        if ts < t0 or ts > tr:
            return None
        if ts <= th:
            v = sm((ts - t0) / (th - t0))
            out_dir = True
        else:
            v = 1.0 - sm((ts - th) / (tr - th))
            out_dir = False
        return hx + (tx - 60 - hx) * v, hy + (ty - hy) * v - arc * math.sin(math.pi * v), v, out_dir

    f_v = _flight(0.6, 1.5, 2.7, 175 + 70, gy - 285, 90)
    if f_v:
        fg += wb._diamond_vajra_svg(f_v[0], f_v[1], ts * 500, 0.5, glowing=True)
        if 1.5 < ts < 1.9:
            pts = wb._jagged_bolt_points(tx - 60 + 160 * (ts - 1.5), -20, tx - 60, ty, 12, 40, seed=int(ts * 24))
            fg += wb._bolt_svg(pts, alpha=1.0 - (ts - 1.5) / 0.4)
    f_c = _flight(2.8, 3.6, 4.9, 495 + 70, gy - 285, 120)
    if f_c:
        fg += wc.spinning_chakra(f_c[0], f_c[1], 62, ts * 900, spin_speed=1.2, glow=1.0, uid=f"mac{int(ts * 12)}")
    f_k = _flight(5.2, 6.0, 7.3, 815 + 70, gy - 285, 40)
    if f_k:
        ang = 90 if f_k[3] else 270
        fg += wp._vel_spear_svg(f_k[0], f_k[1], ang, 0.34, glow=1.0, pennant_wave=ts * 20, blazing=True)
    defs = "<defs>" + "".join(f'<g id="mam{kk}_{p}">{fx._ms[kk][p]}</g>' for kk in range(6) for p in (0, 1)) + "</defs>"
    for i, h in enumerate(hits):
        if h < ts < h + 0.6:
            fg += bt.spark_clash(tx - 40, ty, 1.5, (ts - h) / 0.6, ang=10 + 20 * i)
        if h + 0.1 < ts:
            bx = tx - 90 - 92 * i
            a = ts - h
            if a < 0.5:
                du = a / 0.5
                dx = tx - 45 - 28 * i + (bx - (tx - 45 - 28 * i)) * du
                dy = ty + 55 + (gy - ty - 55) * (du * du)
                fg += _warm_blood_drop(dx, dy, 1.35, fall=0.65)
            else:
                b = a - 0.5
                sp = sm(b / 0.7)
                fg += _blood_spawn_fx(bx, gy, b)
                fg += (
                    f'<ellipse cx="{bx:.0f}" cy="{gy + 4:.0f}" rx="{36 * max(0.2, sp):.0f}" ry="7" fill="{INK_SEPIA}" opacity="0.30" stroke="none"/>'
                    f'<g transform="translate({bx:.0f} {gy:.0f}) scale({-0.2:.3f} {0.2 * max(0.05, sp):.3f}) translate(-540 -2915)">'
                    f'<use href="#mam{(i * 2) % 6}_{1 if math.sin(ts * 8 + i) > 0 else 0}"/></g>'
                )
    fgx = _grade_crayon_svg(fg)
    svg = scene(objs, bg=bgs, w=W, h=H, boil=bs, fg="")
    return svg.replace("</svg>", f"{defs}{fgx}</svg>")


# ------------------------------------------------------------------ 12. duel_side
def _side(maker: Callable[..., Any], facing: int, **kw: Any) -> Any:
    return maker(view="side", facing=facing, **kw)


def duel_side(t: float, boil: int = 0, kind: str = "hero") -> str:
    """Two fighters on a scrolling battlefield: Indra vs Shumbha ('hero') or Chandika vs Raktabija ('multiply')."""
    import combat_front_fx as cf
    import front_pose_engine as fpe
    import myth_asura as asu
    import myth_devi as md
    import weapon_blunt_vajra as wb

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    kd = str(kind or "hero").strip().lower()
    if kd not in ("hero", "multiply"):
        kd = "hero"
    if not fx._ms:
        fx._ms.extend(fx.clone_masters())
    gy = 832
    P = 2.7 if kd == "hero" else 2.9
    bgs = _bgc("bf_plain", lambda: bt.battlefield(W, H, "plain"))
    base = scroll_bg(bgs, 70.0 * ts)
    u = (ts % P) / P
    k = int(ts // P)
    wind = sm(u / 0.35) * (1.0 - sm((u - 0.35) / 0.1))
    lunge = sm((u - 0.35) / 0.1) * (1.0 - sm((u - 0.55) / 0.45))
    hero_s = 0.48
    foe_s = 0.48 if kd == "hero" else 0.52
    if u < 0.12:
        pa, pha, pb, phb = "heroic_guard", u / 0.12, "heroic_guard", u / 0.12
    elif u < 0.38:
        pa, pha, pb, phb = "overhead_cleave_ready", (u - 0.12) / 0.26, "heroic_guard", 0.5
    elif u < 0.62:
        pa, pha, pb, phb = "forward_lunge_strike", (u - 0.38) / 0.24, "cross_arm_block", (u - 0.38) / 0.24
    else:
        pa, pha, pb, phb = "heroic_guard", (u - 0.62) / 0.38, "low_sweep_crouch", (u - 0.62) / 0.38
    pha = max(0.0, min(1.0, pha))
    phb = max(0.0, min(1.0, phb))
    if kd == "hero":
        hero = fpe.pose_canon_figure(lambda **k_: deva("indra", **k_), pa, pha)
        foe = fpe.pose_canon_figure(lambda **k_: asu.asura("shumbha", "sh", "angry", **k_), pb, phb)
    else:
        hero = fpe.pose_canon_figure(lambda **k_: sh.shakti("chandika", em="angry", pose="stand", **k_), pa, pha)
        foe = fpe.pose_canon_figure(lambda **k_: md.raktabija("rk", em="angry", **k_), pb, phb)
    hx = 540.0 - 28.0 * wind + 48.0 * lunge
    fx_ = 1040.0 + 82.0 * sm((u - 0.45) / 0.3) * (1.0 - sm((u - 0.8) / 0.2)) * (1.0 if kd == "hero" else 0.4)
    hero.place(hx, gy - 1150 * hero_s, hero_s)
    foe.place(fx_, gy - 1150 * foe_s, foe_s)
    ho = fx.Rot(hero, hx, gy, -6.0 * wind + 5.0 * lunge, 1, 1)
    fo = fx.Rot(foe, fx_, gy, 9.0 * sm((u - 0.45) / 0.2) * (1.0 - sm((u - 0.7) / 0.3)), 1, 1)
    fg = ""
    defs = "<defs>" + "".join(f'<g id="dsm{kk}_{p}">{fx._ms[kk][p]}</g>' for kk in range(6) for p in (0, 1)) + "</defs>"
    if 0.42 < u < 0.75:
        a = (u - 0.42) / 0.33
        cx, cy = (hx + fx_) / 2.0 + 35.0, gy - 330.0
        fg += cf.front_impact_burst(cx, cy, a, 1.3)
        if kd == "multiply":
            fg += cf.front_slash_arc(cx - 40, cy - 30, a, -30, 1.3)
            fg += (
                f'<path d="M{hx + 125:.0f} {gy - 415:.0f} Q{cx:.0f} {cy - 165:.0f} {fx_ - 20:.0f} {gy - 250:.0f}" '
                f'fill="none" stroke="{CREAM_GLINT}" stroke-width="{16 * (1 - a):.1f}" stroke-linecap="round" opacity="{0.85 * (1 - a):.2f}"/>'
            )
        else:
            pts = wb._jagged_bolt_points(cx + 120 - 150 * a, -20, cx, cy, 12, 46, seed=int(ts * 24))
            fg += wb._bolt_svg(pts, alpha=1.0 - a)
    if kd == "multiply" and u > 0.5:
        a = (u - 0.5) / 0.5
        bx = max(240.0, fx_ - 95.0 - 115.0 * (k % 3))
        sp = sm((a - 0.35) / 0.5)
        if a < 0.35:
            du = a / 0.35
            fg += _warm_blood_drop(fx_ - 40 + (bx - (fx_ - 40)) * du, gy - 260 + 252 * (du * du), 1.35, fall=0.65)
        else:
            fg += _blood_spawn_fx(bx, gy, (a - 0.35) * 1.3)
        for j in range(k % 3 + 1):
            cxj = min(1455.0, fx_ + 135.0 + 115.0 * j) if j < k % 3 else bx
            s_ = 0.28 * (sp if j == k % 3 else 1.0)
            fg += (
                f'<ellipse cx="{cxj:.0f}" cy="{gy + 4:.0f}" rx="{42 * max(0.15, s_) / 0.28:.0f}" ry="7" fill="{INK_SEPIA}" opacity="0.28" stroke="none"/>'
                f'<g transform="translate({cxj:.0f} {gy:.0f}) scale({-max(0.02, s_):.3f} {max(0.02, s_):.3f}) translate(-540 -2915)">'
                f'<use href="#dsm{(k + j * 2) % 6}_{1 if math.sin(ts * 8 + j) > 0 else 0}"/></g>'
            )
    svg = scene([ho, fo], bg=base, w=W, h=H, boil=bs, fg="")
    return svg.replace("</svg>", f"{defs}{_grade_crayon_svg(fg)}</svg>")


# ------------------------------------------------------------------ 13. three_things
def three_things(t: float, boil: int = 0) -> str:
    """Himalayan foothills scroll slowly, asura scouts cross the ridge, three pattachitra numerals arrive in turn."""
    import myth_asura as asu

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    bgs = _bgc("bg_him", lambda: mb.himalaya_ganga(W, H) if hasattr(mb, "himalaya_ganga") else "")
    base = scroll_bg(bgs, 40.0 * ts)
    objs: List[Any] = []
    for i in range(4):
        x = (i * 520 - 60 * ts) % 2200 - 300
        s = 0.34
        bob = 5.0 * abs(math.sin(ts * 5.0 + i))
        f = asu.asura(("shumbha", "nishumbha")[i % 2], f"m{i}", "angry")
        f.place(x, 810 - 1150 * s - bob, s)
        objs.append(fx.Rot(f, x, 810, 2.4 * math.sin(ts * 5.0 + i), 1, 1))
    nums = ""
    for i, (t0, n) in enumerate(((5.4, "1"), (6.6, "2"), (7.8, "3"))):
        a = sm((ts - t0) / 0.45)
        if a <= 0:
            continue
        cx = 520 + 280 * i
        cy = 190 + 20 * (1.0 - a)
        nums += (
            f'<g opacity="{a:.2f}" transform="translate({cx} {cy:.1f}) scale({0.8 + 0.2 * a:.2f})">'
            f'<circle r="62" fill="{INK_PLUM}" stroke="{INK_SEPIA}" stroke-width="5"/>'
            f'<circle r="52" fill="none" stroke="{GOLD_TRIM}" stroke-width="3"/>'
            f'<text y="22" font-family="DejaVu Serif, Georgia, serif" font-size="68" font-weight="700" '
            f'fill="{IVORY_WARM}" text-anchor="middle">{n}</text></g>'
        )
    return scene(objs, bg=base, w=W, h=H, boil=bs, fg=nums)


# ------------------------------------------------------------------ 14. chapter_card
def chapter_card(t: float, boil: int = 0) -> str:
    """DEVI MAHATMYA, Chapter 8: pattachitra title plate over battlefield dusk."""
    import myth_cards as mc

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    bgs = _bgc("bf_plain", lambda: bt.battlefield(W, H, "plain"))
    base = scroll_bg(bgs, 30.0 * ts)
    a = sm(ts / 0.6)
    glow = f'<ellipse cx="800" cy="360" rx="460" ry="280" fill="{GOLD_AURA}" opacity="{0.18 * a:.2f}" stroke="none"/>'
    plate = (
        f'<g opacity="{a:.2f}" transform="translate(0 {20 * (1 - a):.1f})">'
        f'{mc.lotus8(800, 300, 190)}'
        f'{mc.label(800, 600, "DEVI MAHATMYA", "Chapter 8 · The battle with Raktabija", 760)}</g>'
    )
    return scene([], bg=base + glow, w=W, h=H, boil=bs, fg=_grade_crayon_svg(plate))


# ------------------------------------------------------------------ 15. Aindri's Airavata gores Raktabija
def aindri_gore(t: float, boil: int = 0) -> str:
    """Aindri on Airavata trumpets and charges to gore Raktabija, spilling blood."""
    import combat_front_fx as cf
    import myth_devi as md
    import vahana_motion as vm

    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    P = 3.0
    ph = (ts % P) / P
    u = sm((ph - 0.45) / 0.12) * (1.0 - sm((ph - 0.62) / 0.3))
    if ph < 0.2:
        g = str(
            vm.mounted_combat_frame(
                "airavata", "aindri", "elephant_trumpet", ph / 0.2, "three_quarter", 1, W, H, standalone=False, x=0, y=0, em="angry"
            )
        )
    else:
        g = str(
            vm.mounted_combat_frame(
                "airavata", "aindri", "tusk_gore_charge", ph, "three_quarter", 1, W, H, standalone=False, x=0, y=0, em="angry"
            )
        )
    ax = 425.0 + 135.0 * sm(ph / 0.5) * (1.0 - sm((ph - 0.7) / 0.3))
    grp = f'<g transform="translate({ax:.0f} 832) scale(1.20)">{g}</g>'
    r = md.raktabija("rk", em="angry", blink=_bk(ts, 2))
    rx = 1185.0 + 95.0 * u
    r.place(rx, 835 - 1150 * 0.52, 0.52)
    ro = fx.Rot(r, rx, 835, -9.0 * u, 1, 1)
    f = _dust(ts * 1.1, y_base=815, count=6, op=0.18)
    if 0.46 < ph < 0.75:
        f += cf.front_impact_burst(1005 + 55 * u, 595, (ph - 0.46) / 0.29, 1.4)
    if 0.55 < ph < 0.95:
        du = (ph - 0.55) / 0.4
        f += _warm_blood_drop(1075 + 20 * du, 635 + 195 * (du * du), 1.4, fall=0.7)
    return scene([ro], bg=fx._bg("plain") + _grade_crayon_svg(grp), w=W, h=H, boil=bs, fg=_grade_crayon_svg(f))


# ------------------------------------------------------------------ 16. six scared faces
def scared_six(
    t: float,
    boil: int = 0,
    order: Sequence[str] = ("surya", "agni", "indra", "vayu", "varuna", "yama"),
    t0: float = 0.2,
    gap: float = 0.5,
    fs: float = 0.7,
    fy: float = 268.0,
) -> str:
    """3x2 grid: each god's face in his own pattachitra paper panel, popping in, paling and sweating."""
    ts = _safe_float(t, 0.0)
    bs = _safe_int(boil, 0, 0, 8)
    t0s = _safe_float(t0, 0.2)
    gaps = max(0.05, _safe_float(gap, 0.5))
    fss = _safe_float(fs, 0.7, 0.2, 1.5)
    fys = _safe_float(fy, 268.0, 50.0, 500.0)
    PW, PH, G = 500, 390, 20
    X0 = (W - (3 * PW + 2 * G)) // 2
    Y0 = 14
    tint = {
        "surya": "#e9c58a",
        "agni": "#e8a874",
        "indra": "#c9d4dd",
        "vayu": "#cfdcd0",
        "varuna": "#c2cfd4",
        "yama": "#c8b3a6",
    }
    out = ""
    for i, g in enumerate(list(order)[:6]):
        px = X0 + (i % 3) * (PW + G)
        py = Y0 + (i // 3) * (PH + G)
        a = max(0.0, min(1.0, (ts - t0s - i * gaps) / 0.28))
        if a <= 0:
            continue
        pop = 1.0 - (1.0 - a) ** 3
        sc = 0.86 + 0.14 * pop
        pale = max(0.0, min(1.0, (ts - t0s - i * gaps - 0.1) / 0.9))
        shake = 3.2 * math.sin(ts * 38.0 + i * 2.0) * pale
        f = deva(g, uid=f"sx{i}", em="scared", blink=_bk(ts, i))
        cx = PW / 2.0 + shake
        f.place(cx, fys + (745 - 760) * fss, fss)
        sky = (
            f'<defs><linearGradient id="sxg{i}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{tint.get(g, CLOUD_SHADE)}"/>'
            f'<stop offset="1" stop-color="#f3e6c8"/></linearGradient></defs>'
            f'<rect width="{PW}" height="{PH}" fill="url(#sxg{i})"/>'
        )
        cloud = mb.soft_cloud(90, PH - 30, 190, 42, CLOUD_LIGHT, op=0.9) + mb.soft_cloud(
            PW - 70, PH - 10, 200, 46, CLOUD_LIGHT, op=0.9
        )
        inner = scene([f], bg=sky + cloud, w=PW, h=PH, boil=bs)
        veil = f'<rect width="{PW}" height="{PH}" fill="{PALE_VEIL}" opacity="{0.34 * pale:.2f}" stroke="none"/>'
        sweat = "".join(
            f'<path d="M{cx + dx:.0f} {fys - 70 + 90 * ((ts * 1.3 + k) % 1):.0f} q-7 12 0 20 q7 -8 0 -20z" '
            f'fill="{DEW_WARM}" stroke="{DEW_STROKE}" stroke-width="1.5" '
            f'opacity="{pale * (1 - ((ts * 1.3 + k) % 1)):.2f}"/>'
            for k, dx in ((0.0, -105), (0.45, 112))
        )
        out += (
            f'<g transform="translate({px + PW / 2 * (1 - sc):.1f} {py + PH / 2 * (1 - sc):.1f}) scale({sc:.3f})">'
            f'<clipPath id="spc{i}"><rect width="{PW}" height="{PH}" rx="16"/></clipPath>'
            f'<g clip-path="url(#spc{i})">{inner}{veil}{sweat}</g>'
            f'<rect width="{PW}" height="{PH}" rx="16" fill="none" stroke="{FRAME_WOOD}" stroke-width="7"/>'
            f'<rect x="7" y="7" width="{PW - 14}" height="{PH - 14}" rx="11" fill="none" stroke="{GOLD_TRIM}" stroke-width="2.5"/></g>'
        )
    return scene([], bg=f'<rect width="{W}" height="{H}" fill="{FRAME_BG}"/>', w=W, h=H, boil=0, fg=out)


# ------------------------------------------------------------------ Unified Frame Dispatcher & Catalog
def frame(fn: Callable[..., str], t: float, boil: int = 0, **k: Any) -> str:
    """Render any myth_rk_scenes scene function at time `t` with crayon line-boil index `boil`."""
    return fn(_safe_float(t, 0.0), _safe_int(boil, 0, 0, 8), **k)


SCENES: Dict[str, Callable[..., str]] = {
    "indra_court": indra_court,
    "gods_in_clouds": gods_in_clouds,
    "matrika_parade": matrika_parade,
    "iron_tide": iron_tide,
    "kali_devour": kali_devour,
    "weapon_spotlight": weapon_spotlight,
    "gods_exile": gods_exile,
    "chandika_leap": chandika_leap,
    "kali_canopy": kali_canopy,
    "final_blows": final_blows,
    "mothers_assault": mothers_assault,
    "duel_side": duel_side,
    "three_things": three_things,
    "chapter_card": chapter_card,
    "aindri_gore": aindri_gore,
    "scared_six": scared_six,
}

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "indra_court": {
        "when_to_use": "Opening Sudharma court establishing shot before the asura threat escalates.",
        "duration_hint_s": (4.0, 9.0),
        "characters": ["indra", "shachi", "yama", "vayu", "agni", "varuna", "court_crowd"],
        "palette_mood": "Warm golden palace with pulsing sepia-plum dread vignette.",
        "avoid_when": "Mid-battle rapid cuts where throne-room stillness breaks momentum.",
    },
    "gods_in_clouds": {
        "when_to_use": "Cutaway showing six mounted devas watching the Raktabija battle unfold from heaven.",
        "duration_hint_s": (3.0, 7.0),
        "characters": ["surya", "agni", "indra", "vayu", "varuna", "yama"],
        "palette_mood": "Warm cream cloud banks with adjustable `pale` (0..1) dread veil.",
        "avoid_when": "Close-up reaction beats (use `scared_six` instead).",
    },
    "matrika_parade": {
        "when_to_use": "Heroic entrance of the seven mounted Matrikas charging onto the battlefield.",
        "duration_hint_s": (3.0, 6.0),
        "characters": ["chandika", "brahmani", "maheshvari", "kaumari", "vaishnavi", "varahi", "narasimhi"],
        "palette_mood": "Warm ochre battlefield with parallax dust haze and hoof dust.",
        "avoid_when": "Close-up weapon introductions (use `weapon_spotlight`).",
    },
    "iron_tide": {
        "when_to_use": "Overwhelming Raktabija clone army marching across three depth rows.",
        "duration_hint_s": (2.5, 6.0),
        "characters": ["raktabija_clones"],
        "palette_mood": "Dusty ochre battlefield with warm vermilion/gold rising blood-embers.",
        "avoid_when": "Showing the exact moment a single blood drop spawns a clone (use `mothers_assault` or `duel_side`).",
    },
    "kali_devour": {
        "when_to_use": "Climax beat where Kali's tongue unrolls, lashes out alternating sides, and devours clones.",
        "duration_hint_s": (6.0, 13.0),
        "characters": ["kali", "raktabija_clones"],
        "palette_mood": "Warm cosmic plum-sepia night with vermilion-crimson tongue and warm throat glow.",
        "avoid_when": "Before Kali emerges from Durga's brow (use `raktabija_scenes.brow_birth` first).",
    },
    "weapon_spotlight": {
        "when_to_use": "Narrated roll-call of Aindri, Vaishnavi, Maheshvari, and Kaumari lifting signature weapons.",
        "duration_hint_s": (4.0, 8.5),
        "characters": ["aindri", "vaishnavi", "maheshvari", "kaumari"],
        "palette_mood": "Dimmed warm sepia temple hall with golden spotlight beams.",
        "avoid_when": "Active combat exchanges (use `mothers_assault`).",
    },
    "gods_exile": {
        "when_to_use": "Somber narration beat when the devas are driven from heaven into the Himalayan foothills.",
        "duration_hint_s": (3.0, 6.0),
        "characters": ["indra", "agni", "vayu", "varuna", "yama"],
        "palette_mood": "Muted warm mountain mist over scrolling Himalaya-Ganga backdrop.",
        "avoid_when": "Triumphant scenes.",
    },
    "chandika_leap": {
        "when_to_use": "High-energy battle beat of Chandika on Simha pouncing through clones as sparks fly upward.",
        "duration_hint_s": (3.0, 6.5),
        "characters": ["chandika", "simha", "raktabija_clones"],
        "palette_mood": "Warm battlefield with golden/vermilion pounce trails and rising sparks.",
        "avoid_when": "Static dialogue beats.",
    },
    "kali_canopy": {
        "when_to_use": "Iconic mythological beat: Kali spreads her vast tongue as a canopy so zero blood reaches earth.",
        "duration_hint_s": (3.0, 7.0),
        "characters": ["kali"],
        "palette_mood": "Warm deep plum-umber cosmos, ivory stars, vermilion tongue canopy, cracked dry earth.",
        "avoid_when": "Early battle before Kali's counter-strategy is revealed.",
    },
    "final_blows": {
        "when_to_use": "Decisive triple-weapon barrage by Chandika on Raktabija while Kali catches the falling blood drop.",
        "duration_hint_s": (3.0, 9.0),
        "characters": ["chandika", "kali", "raktabija"],
        "palette_mood": "Night battlefield with warm ivory/gold weapon trails and vermilion blood-catch arc.",
        "avoid_when": "Solo deity shots.",
    },
    "mothers_assault": {
        "when_to_use": "Escalation montage: Aindri, Vaishnavi, Kaumari & Varahi strike Raktabija and trigger clone spawns.",
        "duration_hint_s": (4.0, 9.5),
        "characters": ["aindri", "vaishnavi", "kaumari", "varahi", "raktabija", "raktabija_clones"],
        "palette_mood": "Warm battlefield with flying divine weapons and vermilion/gold clone-birth shockwaves.",
        "avoid_when": "Short <2s clips (weapon flight cues span 0.6s-8.3s).",
    },
    "duel_side": {
        "when_to_use": "Side-view heroic clash: `kind='hero'` (Indra vs Shumbha) or `kind='multiply'` (Chandika vs Raktabija).",
        "duration_hint_s": (2.7, 6.0),
        "characters": ["indra", "shumbha", "chandika", "raktabija"],
        "palette_mood": "Scrolling warm battlefield with impact bursts and clone-multiplication ripples.",
        "avoid_when": "Large crowd panoramas.",
    },
    "three_things": {
        "when_to_use": "Hook/narration beat ('three things you need to know') with pattachitra numbered medallions.",
        "duration_hint_s": (5.0, 9.0),
        "characters": ["shumbha", "nishumbha"],
        "palette_mood": "Scrolling Himalayan backdrop with sepia-plum & burnished gold medallions.",
        "avoid_when": "Pure silent action cuts.",
    },
    "chapter_card": {
        "when_to_use": "Episode/chapter title card ('DEVI MAHATMYA · Chapter 8 · The battle with Raktabija').",
        "duration_hint_s": (2.5, 4.5),
        "characters": [],
        "palette_mood": "Warm battlefield dusk with golden lotus medallion and pattachitra plaque.",
        "avoid_when": "Mid-action transitions.",
    },
    "aindri_gore": {
        "when_to_use": "Aindri riding Airavata charging and goring Raktabija with tusk-impact FX and blood drop.",
        "duration_hint_s": (2.5, 4.0),
        "characters": ["aindri", "airavata", "raktabija"],
        "palette_mood": "Warm battlefield with dust puffs, impact burst, and falling vermilion blood drop.",
        "avoid_when": "Calm exposition.",
    },
    "scared_six": {
        "when_to_use": "3x2 pattachitra reaction grid of six devas paling and sweating as clones overwhelm the field.",
        "duration_hint_s": (3.0, 6.0),
        "characters": ["surya", "agni", "indra", "vayu", "varuna", "yama"],
        "palette_mood": "Warm umber & gold pattachitra frames with parchment paling veil and warm muted dew drops.",
        "avoid_when": "Wide establishing shots.",
    },
}

__all__ = [
    "W",
    "H",
    "SCENES",
    "USAGE_NOTES",
    "sm",
    "scroll_bg",
    "frame",
    "indra_court",
    "gods_in_clouds",
    "matrika_parade",
    "iron_tide",
    "kali_devour",
    "weapon_spotlight",
    "gods_exile",
    "chandika_leap",
    "kali_canopy",
    "final_blows",
    "mothers_assault",
    "duel_side",
    "three_things",
    "chapter_card",
    "aindri_gore",
    "scared_six",
]
