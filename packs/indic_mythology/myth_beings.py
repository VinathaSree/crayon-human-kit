"""myth_beings.py (v3.0): museum-grade 2.5D cut-paper divine beings, battle avatars, and astras:
Varaha, Narasimha, Shesha/Naga, Makara, Hamsa, Brahmastra, Pashupata, Ketaki.
Each is built from layered cut-paper sheets: far parts darker, soft cast shadows between overlapping sheets,
smooth gradient shading, delicate sunlit rim highlights, fine fur/feather/scale brushwork, luminous multi-layered
energy halos, rich ornaments on top, dynamic combat poses (idle | attack | roar | strike), and crisp crayon ink outlines."""
import math, random
from crayon_human import GOLD, GOLD_D, RED

INK = "#2a1d3a"
GL, GD, GH = "#f2c14e", "#b8862a", "#fff1b8"        # gold light / dark / highlight
_gid = [0]

def _uid(prefix="mb"):
    _gid[0] += 1
    return f"{prefix}{_gid[0]}"

def _fin(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _clamp01(v):
    fv = _fin(v, 0.0)
    return max(0.0, min(1.0, fv))

def _pose_norm(pose):
    p = (pose or "idle").strip().lower()
    if p in ("attack", "strike", "roar", "idle"):
        return p
    return "idle"

def P(d, fill, sw=6, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'

def L(d, col, w, op=1):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'

def _lsh(d, dx=7, dy=9, op=0.22):
    """soft 2.5D cut-paper cast shadow beneath an overlapping sheet"""
    return f'<path d="{d}" fill="#1a1030" stroke="none" opacity="{op}" transform="translate({dx} {dy})"/>'

def _sun_rim(d, col="#fff7dc", w=3.5, op=0.78):
    """delicate sunlit top-left cut-paper rim highlight"""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'

def _star(x, y, r=6, col="#fff9dc", op=0.9):
    """4-point celestial sparkle mote"""
    r2 = r * 0.28
    return (f'<path d="M{x:.1f} {y - r:.1f} Q{x + r2:.1f} {y - r2:.1f} {x + r:.1f} {y:.1f} '
            f'Q{x + r2:.1f} {y + r2:.1f} {x:.1f} {y + r:.1f} '
            f'Q{x - r2:.1f} {y + r2:.1f} {x - r:.1f} {y:.1f} '
            f'Q{x - r2:.1f} {y - r2:.1f} {x:.1f} {y - r:.1f} Z" fill="{col}" stroke="none" opacity="{op:.2f}"/>')

def _slash_arcs(x0, y0, cx, cy, x1, y1, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7d8",
                count=3, spread=24, phase=0.5):
    """painterly tapered crescent combat slash blades (claws, tusks, fangs, wing-strikes) in warm crayon palette"""
    p = _clamp01(phase)
    boost = 0.78 + 0.36 * math.sin(p * math.pi)
    out = ""
    vx, vy = x1 - x0, y1 - y0
    vl = max(1.0, math.hypot(vx, vy))
    nx, ny = -vy / vl, vx / vl
    for k in range(count):
        off = (k - (count - 1) * 0.5) * spread
        ax0, ay0 = x0 + nx * off, y0 + ny * off
        acx, acy = cx + nx * (off * 1.18), cy + ny * (off * 1.18)
        ax1, ay1 = x1 + nx * (off * 0.85), y1 + ny * (off * 0.85)
        w_out = (16.5 - k * 1.8) * boost
        w_mid = (9.6 - k * 1.0) * boost
        w_core = (4.0 - k * 0.4) * boost
        # Outer glowing crescent blade
        bx1, by1 = acx + nx * (w_out * 1.15), acy + ny * (w_out * 1.15)
        ix1, iy1 = acx - nx * (w_out * 0.45), acy - ny * (w_out * 0.45)
        cres_out = f"M{ax0:.1f} {ay0:.1f} Q{bx1:.1f} {by1:.1f} {ax1:.1f} {ay1:.1f} Q{ix1:.1f} {iy1:.1f} {ax0:.1f} {ay0:.1f} Z"
        out += f'<path d="{cres_out}" fill="{col_outer}" stroke="none" opacity="{min(0.75, 0.56 * boost):.2f}"/>'
        # Mid golden crescent blade
        bx2, by2 = acx + nx * (w_mid * 0.95), acy + ny * (w_mid * 0.95)
        ix2, iy2 = acx - nx * (w_mid * 0.35), acy - ny * (w_mid * 0.35)
        cres_mid = f"M{ax0:.1f} {ay0:.1f} Q{bx2:.1f} {by2:.1f} {ax1:.1f} {ay1:.1f} Q{ix2:.1f} {iy2:.1f} {ax0:.1f} {ay0:.1f} Z"
        out += f'<path d="{cres_mid}" fill="{col_mid}" stroke="none" opacity="{min(0.95, 0.88 * boost):.2f}"/>'
        # Crisp bright ivory-gold core streak
        bx3, by3 = acx + nx * (w_core * 0.85), acy + ny * (w_core * 0.85)
        ix3, iy3 = acx - nx * (w_core * 0.25), acy - ny * (w_core * 0.25)
        cres_core = f"M{ax0:.1f} {ay0:.1f} Q{bx3:.1f} {by3:.1f} {ax1:.1f} {ay1:.1f} Q{ix3:.1f} {iy3:.1f} {ax0:.1f} {ay0:.1f} Z"
        out += f'<path d="{cres_core}" fill="{col_core}" stroke="none" opacity="{min(0.98, 0.96 * boost):.2f}"/>'
    return out

def _roar_waves(cx, cy, ang_deg=0.0, r_max=175, col_outer="#d96a22", col_mid="#f2c14e", col_core="#fff7dc", phase=0.5):
    """directional sonic roar shockwave arcs + radial energy ticks"""
    p = _clamp01(phase)
    rad0 = math.radians(ang_deg)
    spread = math.radians(38 + 10 * p)
    out = ""
    for k in range(3):
        frac = 0.42 + k * 0.27 + 0.08 * math.sin(p * math.pi)
        r = r_max * frac
        a1, a2 = rad0 - spread, rad0 + spread
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        op = max(0.28, 0.86 - k * 0.22)
        arc = f"M{x1:.1f} {y1:.1f} A{r:.1f} {r:.1f} 0 0 1 {x2:.1f} {y2:.1f}"
        out += L(arc, col_outer, 11.5 - k * 2.2, op * 0.55)
        out += L(arc, col_mid, 6.2 - k * 1.1, op * 0.88)
        out += L(arc, col_core, 2.4, op)
    for k in range(5):
        a = rad0 + (k - 2) * (spread * 0.48)
        r0 = r_max * 0.32
        r1 = r_max * (0.98 if k % 2 == 0 else 0.78)
        out += L(f"M{cx + r0 * math.cos(a):.1f} {cy + r0 * math.sin(a):.1f} "
                 f"L{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}",
                 col_core if k % 2 == 0 else col_mid, 3.2 if k % 2 == 0 else 2.2, 0.72)
    return out

def _impact_sparks(cx, cy, r=70, n=8, seed=11, col="#fff5d2", col2="#e8942e"):
    """dynamic 4-point celestial sparkles & diamond ember shards for combat strikes"""
    rng = random.Random(seed)
    out = ""
    for i in range(n):
        a = i * 2 * math.pi / n + rng.uniform(-0.22, 0.22)
        dist = r * rng.uniform(0.45, 1.05)
        sx, sy = cx + dist * math.cos(a), cy + dist * math.sin(a)
        if i % 2 == 0:
            out += _star(sx, sy, rng.uniform(5.5, 9.5), col, rng.uniform(0.76, 0.95))
        else:
            sz = rng.uniform(4.5, 8.0)
            out += (f'<path d="M{sx:.1f} {sy - sz:.1f} L{sx + sz * 0.65:.1f} {sy:.1f} '
                    f'L{sx:.1f} {sy + sz:.1f} L{sx - sz * 0.65:.1f} {sy:.1f} Z" '
                    f'fill="{col2}" stroke="{INK}" stroke-width="1.6" opacity="0.88"/>')
    return out

def _water_spray(cx, cy, ang_deg=-25.0, spread=95, col_foam="#f7f4e8", col_teal="#4c9aa6", seed=17, phase=0.5):
    """stylized Indian folk-art curling wave crests & water droplet arcs"""
    rng = random.Random(seed)
    p = _clamp01(phase)
    rad0 = math.radians(ang_deg)
    out = ""
    for i in range(5):
        a = rad0 + math.radians((i - 2) * 18 + rng.uniform(-4, 4))
        dist = (spread * 0.58 + i * 11) * (0.85 + 0.25 * math.sin(p * math.pi))
        ex, ey = cx + dist * math.cos(a), cy + dist * math.sin(a)
        mx, my = cx + dist * 0.52 * math.cos(a - 0.24), cy + dist * 0.52 * math.sin(a - 0.24)
        out += L(f"M{cx:.1f} {cy:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}", col_teal, 8.5 - i * 0.6, 0.78)
        out += L(f"M{cx:.1f} {cy:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}", col_foam, 3.6, 0.92)
        out += (f'<circle cx="{ex + 9 * math.cos(a):.1f}" cy="{ey + 9 * math.sin(a):.1f}" '
                f'r="{rng.uniform(4.5, 7.2):.1f}" fill="{col_foam}" stroke="{col_teal}" stroke-width="2.4" opacity="0.94"/>')
    return out

def _aura_prabha(cx, cy, r, c_core="#fff8d6", c_mid="#f0ba42", c_edge="#d97222", rays=24, petals=12):
    """luminous multi-layered divine prabhamandala halo with radial glow, scalloped lotus ring, rays & sparkles"""
    aid = _uid("prb")
    o = (f'<defs><radialGradient id="{aid}">'
         f'<stop offset="0%" stop-color="{c_core}" stop-opacity=".82"/>'
         f'<stop offset="48%" stop-color="{c_mid}" stop-opacity=".46"/>'
         f'<stop offset="78%" stop-color="{c_edge}" stop-opacity=".18"/>'
         f'<stop offset="100%" stop-color="{c_edge}" stop-opacity="0"/>'
         f'</radialGradient></defs>'
         f'<g opacity=".96">'
         f'<circle cx="{cx}" cy="{cy}" r="{r * 1.12:.0f}" fill="url(#{aid})" stroke="none"/>')
    for i in range(rays):
        a = i * 2 * math.pi / rays
        r0 = r * 0.42
        r1 = r * (1.02 if i % 2 == 0 else 0.84)
        o += (f'<path d="M{cx + r0 * math.cos(a):.0f} {cy + r0 * math.sin(a):.0f} '
              f'L{cx + r1 * math.cos(a):.0f} {cy + r1 * math.sin(a):.0f}" '
              f'stroke="{c_core if i % 2 == 0 else c_mid}" stroke-width="{3.8 if i % 2 == 0 else 2.2}" '
              f'stroke-linecap="round" opacity="{0.65 if i % 2 == 0 else 0.48}"/>')
    pr = r * 0.72
    for i in range(petals):
        a = i * 2 * math.pi / petals
        a1, a2 = a - math.pi / petals * 0.72, a + math.pi / petals * 0.72
        px1, py1 = cx + pr * math.cos(a1), cy + pr * math.sin(a1)
        px2, py2 = cx + pr * math.cos(a2), cy + pr * math.sin(a2)
        tx, ty = cx + (pr + r * 0.14) * math.cos(a), cy + (pr + r * 0.14) * math.sin(a)
        o += f'<path d="M{px1:.0f} {py1:.0f} Q{tx:.0f} {ty:.0f} {px2:.0f} {py2:.0f}" fill="none" stroke="{c_mid}" stroke-width="4.2" opacity=".78"/>'
    o += (f'<circle cx="{cx}" cy="{cy}" r="{r * 0.76:.0f}" fill="none" stroke="{c_mid}" stroke-width="7.5" opacity=".88"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r * 0.76:.0f}" fill="none" stroke="{c_core}" stroke-width="2.5" opacity=".9"/>'
          f'<circle cx="{cx}" cy="{cy}" r="{r * 0.65:.0f}" fill="none" stroke="{c_core}" stroke-width="3" stroke-dasharray="5 9" opacity=".85"/>')
    for i in range(6):
        a = i * math.pi / 3 + 0.35
        o += _star(cx + r * 0.94 * math.cos(a), cy + r * 0.94 * math.sin(a), 7.5 if i % 2 == 0 else 5.2, c_core, 0.9)
    o += '</g>'
    return o

def gem(x, y, r, col=RED):
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + 3:.1f}" fill="{GD}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" stroke="none"/>'
            f'<circle cx="{x + r * .18:.1f}" cy="{y + r * .22:.1f}" r="{max(1.2, r * .45):.1f}" fill="#1a1030" opacity=".25" stroke="none"/>'
            f'<circle cx="{x - r * .32:.1f}" cy="{y - r * .32:.1f}" r="{max(1.5, r * .32):.1f}" fill="#fffaf0" opacity=".88" stroke="none"/>')

def pearls(pts, r=5):
    return "".join(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff8e6" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{x - r * .28:.1f}" cy="{y - r * .28:.1f}" r="{max(1.2, r * .34):.1f}" fill="#fffaf0" stroke="none"/>'
        for x, y in pts
    )

def curve(p0, c, p1, n):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])
            for u in [i / max(1, n - 1) for i in range(n)]]

SHADOW = (
    '<filter id="pd2" x="-30%" y="-30%" width="160%" height="160%">'
    '<feOffset in="SourceAlpha" dx="8" dy="11" result="o"/>'
    '<feGaussianBlur in="o" stdDeviation="5" result="b"/>'
    '<feFlood flood-color="#1a1030" flood-opacity=".38"/>'
    '<feComposite in2="b" operator="in" result="s"/>'
    '<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
)

def sheet(svg):
    return f'<g filter="url(#pd2)"><g filter="url(#crayon)">{svg}</g></g>'

DEFS = f'<defs>{SHADOW}</defs>'



# ======================================================================= VIEW & REGALIA HELPERS (Track C2)
def _view_norm(view, default="front"):
    v = (view or default).strip().lower().replace("-", "_").replace(" ", "_")
    if v in ("3/4", "three_quarter", "3_4", "34", "threequarter"):
        return "3/4"
    if v in ("side", "profile", "left", "right"):
        return "side"
    if v in ("front", "frontal", "face"):
        return "front"
    return default


def _regalia_tilak(cx, cy, scale=1.0, tilt_deg=0.0, style="vaishnava"):
    """Crisp sacred forehead tilak (Urdhva Pundra or royal jewel-bindi) aligned cleanly to head angle."""
    if style == "yaksha":
        body = (f'<path d="M-9 -4 Q0 -11 9 -4 Q0 4 -9 -4 Z" fill="#fff8e6" stroke="{INK}" stroke-width="1.8"/>'
                f'<circle cx="0" cy="-4" r="3.4" fill="#d83a2a" stroke="{INK}" stroke-width="1.2"/>'
                f'<circle cx="-1" cy="-5" r="1.1" fill="#fff8e6"/>')
    else:
        body = (f'<path d="M-8 -16 L-5 10 Q0 14 5 10 L8 -16" fill="none" stroke="#fff9ee" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M0 -13 L0 9" stroke="#d83a2a" stroke-width="3.0" stroke-linecap="round"/>'
                f'<circle cx="0" cy="11" r="2.2" fill="#d83a2a"/>')
    return f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt_deg:.1f}) scale({scale:.2f})">{body}</g>'


def _regalia_yajnopavita(x0, y0, x1, y1, cx, cy):
    """Triple-strand sacred Yajnopavita thread draped cleanly across torso with golden Brahma-granthi knot."""
    d1 = f"M{x0:.1f} {y0:.1f} Q{cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}"
    d2 = f"M{x0 + 5:.1f} {y0 + 2:.1f} Q{cx + 5:.1f} {cy + 2:.1f} {x1 + 4:.1f} {y1 - 2:.1f}"
    kx, ky = (x0 + 2 * cx + x1) * 0.25, (y0 + 2 * cy + y1) * 0.25
    return (L(d1, INK, 8.2, 0.72)
            + L(d1, "#fff8e4", 4.8, 0.96)
            + L(d2, GL, 2.2, 0.90)
            + f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="4.0" fill="{GL}" stroke="{INK}" stroke-width="1.8"/>'
            + f'<circle cx="{kx - 1:.1f}" cy="{ky - 1:.1f}" r="1.4" fill="{GH}" stroke="none"/>')


def _regalia_necklaces(cx, cy, w=54, drop=28, view="front", gem_col=RED, extra_gem="#2f8a5c"):
    """Layered royal necklaces: kantha gold torque + pearl-strand hara + jeweled pendant, perspective-matched."""
    vw = _view_norm(view, "front")
    shift = 0.0 if vw == "front" else (w * 0.22 if vw == "3/4" else w * 0.34)
    w_l = w if vw == "front" else (w * 0.86 if vw == "3/4" else w * 0.52)
    w_r = w if vw == "front" else (w * 0.72 if vw == "3/4" else w * 0.44)
    x0, x1 = cx - w_l + shift * 0.2, cx + w_r + shift * 0.2
    mx = cx + shift
    # Kantha upper gold torque
    d_kantha = f"M{x0:.1f} {cy:.1f} Q{mx:.1f} {cy + drop * 0.72:.1f} {x1:.1f} {cy:.1f}"
    out = (L(d_kantha, INK, 13.5, 0.88)
           + L(d_kantha, GL, 8.2, 1.0)
           + L(d_kantha, GH, 2.6, 0.84))
    # Lower pearl-strand hara
    p0 = (x0 + 6, cy + 4)
    pc = (mx, cy + drop * 1.48)
    p1 = (x1 - 6, cy + 4)
    n_p = 9 if vw == "front" else (7 if vw == "3/4" else 5)
    out += pearls(curve(p0, pc, p1, n_p), 3.6)
    # Central medallion & flanking gems
    py_mid = cy + drop * 0.38
    py_low = cy + drop * 0.76
    out += gem(mx, py_mid, 6.2, gem_col)
    if vw != "side":
        out += gem(mx - w * 0.34, py_mid - 4, 3.8, extra_gem)
        out += gem(mx + w * 0.34, py_mid - 4, 3.8, "#2f6fd0")
    out += (P(f"M{mx - 7:.1f} {py_low - 2:.1f} L{mx:.1f} {py_low + 13:.1f} L{mx + 7:.1f} {py_low - 2:.1f} Z", GL, 2.4)
            + gem(mx, py_low, 4.8, gem_col))
    return out


def _regalia_kamarbandh(cx, cy, rx=58, h=18, view="front", gem_col=RED, festoons=True):
    """Ornate jeweled Kamarbandh waist belt with beaded borders and hanging golden festoons."""
    vw = _view_norm(view, "front")
    shift = 0.0 if vw == "front" else (rx * 0.18 if vw == "3/4" else rx * 0.28)
    d = (f"M{cx - rx:.1f} {cy - h * 0.5:.1f} Q{cx + shift:.1f} {cy - h * 0.12:.1f} {cx + rx:.1f} {cy - h * 0.5:.1f} "
         f"L{cx + rx * 0.96:.1f} {cy + h * 0.5:.1f} Q{cx + shift:.1f} {cy + h * 0.88:.1f} {cx - rx * 0.96:.1f} {cy + h * 0.5:.1f} Z")
    out = _lsh(d, 3, 5, 0.20) + P(d, GL, 4.0)
    out += L(f"M{cx - rx * 0.92:.1f} {cy - h * 0.32:.1f} Q{cx + shift:.1f} {cy + h * 0.04:.1f} {cx + rx * 0.92:.1f} {cy - h * 0.32:.1f}", GH, 2.4, 0.88)
    out += L(f"M{cx - rx * 0.90:.1f} {cy + h * 0.32:.1f} Q{cx + shift:.1f} {cy + h * 0.68:.1f} {cx + rx * 0.90:.1f} {cy + h * 0.32:.1f}", GD, 2.6, 0.82)
    out += gem(cx + shift, cy + h * 0.18, 6.2, gem_col)
    if vw != "side":
        out += gem(cx + shift - rx * 0.52, cy + 1, 4.0, "#2f8a5c")
        out += gem(cx + shift + rx * 0.52, cy + 1, 4.0, "#2f6fd0")
    else:
        out += gem(cx - rx * 0.42, cy + 1, 3.8, "#2f8a5c")
    if festoons:
        n_f = 5 if vw == "front" else (4 if vw == "3/4" else 3)
        for k in range(n_f):
            u = (k / max(1, n_f - 1) - 0.5) * 1.55
            fx = cx + u * rx * 0.82
            fy = cy + h * 0.58 + (1.0 - abs(u) * 0.5) * 4
            out += (f'<path d="M{fx:.1f} {fy:.1f} v9" stroke="{GD}" stroke-width="2.6"/>'
                    f'<circle cx="{fx:.1f}" cy="{fy + 11:.1f}" r="3.4" fill="{GL}" stroke="{INK}" stroke-width="1.5"/>')
    return out


def _regalia_pitambara_pleats(cx, cy, w=62, h=82, fill_url="#a82a24", fall_col="#d64538", view="front", border_col=GL):
    """Richly pleated Pitambara / dhoti wrap with shaded vertical folds, gold brocade hem, and pleated sash fall."""
    vw = _view_norm(view, "front")
    shift = 0.0 if vw == "front" else (w * 0.20 if vw == "3/4" else w * 0.30)
    top_l, top_r = cx - w, cx + w
    bot_l, bot_r = cx - w * 1.18, cx + w * 1.18
    if vw == "side":
        top_l, top_r = cx - w * 0.72, cx + w * 0.78
        bot_l, bot_r = cx - w * 0.88, cx + w * 0.94
    wrap_d = (f"M{top_l:.1f} {cy:.1f} Q{cx + shift:.1f} {cy - 8:.1f} {top_r:.1f} {cy:.1f} "
              f"L{bot_r:.1f} {cy + h:.1f} Q{cx + shift + w * 0.45:.1f} {cy + h + 16:.1f} {cx + shift:.1f} {cy + h - 4:.1f} "
              f"Q{cx + shift - w * 0.45:.1f} {cy + h + 16:.1f} {bot_l:.1f} {cy + h:.1f} Z")
    out = _lsh(wrap_d, 5, 7, 0.24) + P(wrap_d, fill_url, 5.2)
    # Pleat lines
    for frac in (-0.65, -0.32, 0.32, 0.65):
        px0 = cx + frac * w * (0.65 if vw == "side" else 0.85)
        px1 = px0 + frac * 10
        out += L(f"M{px0:.1f} {cy + 10:.1f} Q{(px0 + px1) * 0.5:.1f} {cy + h * 0.55:.1f} {px1:.1f} {cy + h - 8:.1f}", INK, 2.2, 0.34)
    # Gold brocade hem
    hem_d = (f"M{bot_l + 6:.1f} {cy + h - 7:.1f} Q{cx + shift - w * 0.45:.1f} {cy + h + 9:.1f} {cx + shift:.1f} {cy + h - 10:.1f} "
             f"Q{cx + shift + w * 0.45:.1f} {cy + h + 9:.1f} {bot_r - 6:.1f} {cy + h - 7:.1f}")
    out += L(hem_d, border_col, 7.2, 0.96) + L(hem_d, GH, 2.2, 0.84)
    # Central/side cascading pleated sash fall (kachcha)
    fx = cx + shift
    fw = 17 if vw == "front" else (15 if vw == "3/4" else 13)
    fall_d = f"M{fx - fw:.1f} {cy + 8:.1f} L{fx + fw:.1f} {cy + 8:.1f} L{fx + fw * 1.45:.1f} {cy + h + 20:.1f} Q{fx:.1f} {cy + h + 34:.1f} {fx - fw * 1.45:.1f} {cy + h + 20:.1f} Z"
    out += _lsh(fall_d, 3, 5, 0.18) + P(fall_d, fall_col, 4.0)
    out += L(f"M{fx - fw * 0.45:.1f} {cy + 14:.1f} L{fx - fw * 0.65:.1f} {cy + h + 18:.1f} "
             f"M{fx + fw * 0.45:.1f} {cy + 14:.1f} L{fx + fw * 0.65:.1f} {cy + h + 18:.1f}", INK, 2.0, 0.32)
    out += L(f"M{fx - fw * 1.15:.1f} {cy + h + 15:.1f} Q{fx:.1f} {cy + h + 27:.1f} {fx + fw * 1.15:.1f} {cy + h + 15:.1f}", border_col, 5.5, 0.95)
    return out


def _regalia_armlet(px, py, ang_deg=0.0, scale=1.0, gem_col=RED):
    """Ornate golden Keyura armlet with lotus-crest peak and ruby/emerald gem."""
    body = (P("M-18 -6 Q0 -16 18 -6 L16 8 Q0 14 -16 8 Z", GL, 3.6)
            + P("M-8 -8 L0 -20 L8 -8 Z", GL, 2.8)
            + L("M-14 -2 Q0 -7 14 -2", GH, 2.0, 0.85)
            + gem(0, -1, 4.0, gem_col))
    return f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang_deg:.1f}) scale({scale:.2f})">{body}</g>'


def _regalia_bangle(px, py, ang_deg=0.0, scale=1.0):
    """Stacked golden Kankana wrist bangles with sunlit highlight rim."""
    body = (L("M-14 -4 Q0 2 14 -4", INK, 9.5, 0.9)
            + L("M-14 -4 Q0 2 14 -4", GL, 5.5, 1.0)
            + L("M-14 4 Q0 10 14 4", INK, 9.0, 0.9)
            + L("M-14 4 Q0 10 14 4", GL, 5.0, 1.0)
            + L("M-11 -5 Q0 0 11 -5", GH, 1.8, 0.88))
    return f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang_deg:.1f}) scale({scale:.2f})">{body}</g>'


def _regalia_anklet(px, py, w=28, scale=1.0):
    """Jeweled Nupura anklet with hanging golden ghungroo bells."""
    hw = w * 0.5
    body = (L(f"M{-hw:.1f} 0 Q0 7 {hw:.1f} 0", INK, 11.5, 0.92)
            + L(f"M{-hw:.1f} 0 Q0 7 {hw:.1f} 0", GL, 6.5, 1.0)
            + L(f"M{-hw * 0.78:.1f} -1.5 Q0 4 {hw * 0.78:.1f} -1.5", GH, 2.0, 0.86)
            + "".join(f'<circle cx="{-hw * 0.68 + k * (hw * 0.45):.1f}" cy="{8 + (2 if k in (1, 2) else 0)}" r="3.0" fill="{GL}" stroke="{INK}" stroke-width="1.4"/>' for k in range(4)))
    return f'<g transform="translate({px:.1f} {py:.1f}) scale({scale:.2f})">{body}</g>'


def _nagamani_jewel(cx, cy, r=6.8, col=RED):
    """Luminous Nagamani serpent crest jewel with soft warm aura, sculpted bezel, and specular glint."""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.15:.1f}" fill="#f2c14e" opacity="0.28" stroke="none"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.45:.1f}" fill="#fff3be" opacity="0.45" stroke="none"/>'
            + gem(cx, cy, r, col)
            + _star(cx - r * 0.45, cy - r * 0.55, r * 0.65, "#fff8dc", 0.92))


def _scalloped_scales_row(x0, y0, x1, y1, n=6, r=9.5, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=0.0):
    """Row of overlapping scalloped golden scales along a quadratic arc."""
    out = ""
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5 + bend
    pts = curve((x0, y0), (mx, my), (x1, y1), n)
    for k, (sx, sy) in enumerate(pts):
        col = fill_a if k % 2 == 0 else fill_b
        out += (f'<path d="M{sx - r:.1f} {sy - r * 0.35:.1f} Q{sx:.1f} {sy + r * 1.15:.1f} {sx + r:.1f} {sy - r * 0.35:.1f} '
                f'Q{sx:.1f} {sy - r * 0.85:.1f} {sx - r:.1f} {sy - r * 0.35:.1f} Z" '
                f'fill="{col}" stroke="{INK}" stroke-width="2.0" opacity="0.92"/>'
                f'<path d="M{sx - r * 0.55:.1f} {sy - r * 0.25:.1f} Q{sx:.1f} {sy + r * 0.55:.1f} {sx + r * 0.55:.1f} {sy - r * 0.25:.1f}" '
                f'fill="none" stroke="{hi}" stroke-width="1.6" opacity="0.76"/>')
    return out


# ======================================================================= VARAHA
def varaha(x=540, y=460, s=1, dig=0.0, t=0.0, face=1, halo=True, pose="idle", phase=0.5, view="side"):
    x, y, s, dig, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(dig, 0.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """the divine boar (Varaha Avatar): anatomically sculpted layered body across side, 3/4, and front views.
    Features sweeping warm-ivory tusks with golden root cuffs, sculpted boar snout, royal Kirita crown seated cleanly
    on the brow, Urdhva Pundra tilak, layered pearl-and-gold necklaces, Yajnopavita & Vanamala garland,
    ornate Kamarbandh & pleated crimson-gold caparison/pitambara, golden leg armlets, bangles & bell anklets,
    and luminous prabhamandala halo. Default view='side' preserves 100% backward compatibility."""
    pm = _pose_norm(pose)
    vw = _view_norm(view, "side")
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    b, bl, bd, bdd = "#5a76a6", "#8eaad6", "#3d5582", "#273859"
    g = random.Random(5)
    gid = _uid("vr")
    o = (f'<defs>'
         f'<linearGradient id="{gid}b" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{bl}"/><stop offset="22%" stop-color="{b}"/>'
         f'<stop offset="76%" stop-color="{b}"/><stop offset="100%" stop-color="{bd}"/></linearGradient>'
         f'<linearGradient id="{gid}c" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#cc4444"/><stop offset="65%" stop-color="#a62c2c"/>'
         f'<stop offset="100%" stop-color="#781d1d"/></linearGradient>'
         f'</defs>')

    if vw == "front":
        # Heroic frontal Varaha view
        if halo:
            o += _aura_prabha(0, -108, 168 if (is_strike or is_roar) else 154, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#d97222", rays=24, petals=12)
        body = ""
        # Broad muscular hind/shoulder silhouette
        body += P("M-128 -36 C-152 -118 -84 -152 0 -154 C84 -152 152 -118 128 -36 C144 38 112 88 0 92 C-112 88 -144 38 -128 -36 Z", f"url(#{gid}b)", 8)
        body += _sun_rim("M-104 -116 Q0 -148 104 -116", "#dce8fc", 4.0, 0.72)
        # Frontal bristle mane crest behind crown
        for k in range(-5, 6):
            bx = k * 16
            bh = 34 - abs(k) * 3.5
            body += P(f"M{bx - 10} -132 Q{bx} {-138 - bh:.0f} {bx + 10} -132 Z", bdd if k % 2 == 0 else bd, 2.8)
        # Forelegs with golden armlets, bangles & anklets
        for sx in (-1, 1):
            lx = sx * 76
            leg_d = f"M{lx - 28} 18 C{lx - 34} 68 {lx - 26} 118 {lx - 20} 152 L{lx + 20} 152 C{lx + 26} 118 {lx + 34} 68 {lx + 28} 18 Z"
            body += _lsh(leg_d, 5, 7, 0.18) + P(leg_d, f"url(#{gid}b)", 6.5)
            body += P(f"M{lx - 20} 148 L{lx + 20} 148 L{lx + 24} 174 Q{lx} 178 {lx - 24} 174 Z", "#2a2433", 4.5)
            body += L(f"M{lx} 152 L{lx} 174", "#120d1a", 3.5, 0.9)
            body += _regalia_armlet(lx, 46, 0, 0.92)
            body += _regalia_bangle(lx, 114, 0, 0.92)
            body += _regalia_anklet(lx, 142, 36, 1.0)
        # Sacred Yajnopavita, pleated crimson-gold pitambara apron & Kamarbandh
        body += _regalia_pitambara_pleats(0, 26, 68, 74, f"url(#{gid}c)", "#d64538", view="front")
        body += _regalia_kamarbandh(0, 24, 72, 18, view="front", gem_col=RED)
        body += _regalia_yajnopavita(-68, -72, 60, 22, -4, -18)
        body += _regalia_necklaces(0, -64, 62, 34, view="front", gem_col=RED)
        # Vanamala garland arc
        pts_v = curve((-84, -46), (0, 62), (84, -46), 11)
        body += "".join(
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="8.2" fill="{["#f08fb4", "#f2d24d", "#fff8e6", "#e66b5a"][k % 4]}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="2.6" fill="{GD}"/>'
            for k, (px, py) in enumerate(pts_v)
        )
        # Sculpted frontal boar head
        hd = ""
        for sx in (-1, 1):
            hd += P(f"M{sx * 54} -124 L{sx * 88} -176 L{sx * 82} -106 Z", bd, 5.5)
            hd += P(f"M{sx * 60} -124 L{sx * 80} -160 L{sx * 76} -112 Z", "#9a7488", 0)
        face_d = "M-68 -124 C-72 -168 72 -168 68 -124 C74 -78 52 -42 0 -36 C-52 -42 -74 -78 -68 -124 Z"
        hd += _lsh(face_d, 5, 8, 0.22) + P(face_d, f"url(#{gid}b)", 7)
        hd += _sun_rim("M-52 -146 Q0 -164 52 -146", "#dce8fc", 3.5, 0.78)
        # Fierce glowing eyes + brows
        for sx in (-1, 1):
            hd += (f'<path d="M{sx * 16} -118 Q{sx * 34} -132 {sx * 52} -118 Q{sx * 34} -106 {sx * 16} -118 Z" fill="#fff6dc" stroke="{INK}" stroke-width="3.8"/>'
                   f'<circle cx="{sx * 34}" cy="-118" r="6.8" fill="#e68a24" stroke="{INK}" stroke-width="2.2"/>'
                   f'<circle cx="{sx * 34}" cy="-118" r="3.4" fill="{INK}"/>'
                   f'<circle cx="{sx * 32}" cy="-120" r="1.9" fill="#fffaf0"/>'
                   + L(f"M{sx * 14} -128 L{sx * 34} -138 L{sx * 56} -128", INK, 5.2))
        hd += _regalia_tilak(0, -134, scale=0.95)
        # Sculpted central boar snout
        snout_d = "M-32 -84 Q0 -96 32 -84 Q42 -56 26 -42 Q0 -36 -26 -42 Q-42 -56 -32 -84 Z"
        hd += P(snout_d, "#7c6074", 5.5) + L("M-20 -78 Q0 -86 20 -78", "#d8bccb", 3.8, 0.85)
        hd += f'<ellipse cx="-12" cy="-62" rx="5.5" ry="7.5" fill="{INK}"/><ellipse cx="12" cy="-62" rx="5.5" ry="7.5" fill="{INK}"/>'
        # Twin grand sweeping ivory tusks with golden root cuffs
        for sx in (-1, 1):
            t_d = f"M{sx * 24} -44 C{sx * 64} -30 {sx * 102} -64 {sx * 112} -126 C{sx * 88} -76 {sx * 60} -56 {sx * 30} -60 Z"
            hd += _lsh(t_d, sx * 4, 6, 0.20) + P(t_d, "#fff7e2", 5.0)
            hd += _sun_rim(f"M{sx * 34} -58 C{sx * 66} -54 {sx * 92} -74 {sx * 106} -118", "#fffdf2", 2.8, 0.92)
            hd += L(f"M{sx * 38} -58 Q{sx * 44} -48 {sx * 36} -40", GL, 6.5, 0.95)
        # Royal Kirita crown seated cleanly on brow
        cr_d = "M-44 -156 L-40 -196 L-22 -180 L0 -220 L22 -180 L40 -196 L44 -156 Q0 -164 -44 -156 Z"
        hd += _lsh(cr_d, 4, 6, 0.24) + P(cr_d, GL, 4.8) + L("M-42 -160 H42", GD, 5.0)
        hd += _sun_rim("M-36 -190 L-22 -176 L0 -212 L22 -176", "#fff8d4", 2.8, 0.9)
        hd += gem(0, -178, 6.8, RED) + gem(-24, -170, 4.4, "#2f8a5c") + gem(24, -170, 4.4, "#2f6fd0")
        body += hd
        o += body
        gsh = '<ellipse cx="0" cy="180" rx="170" ry="16" fill="#1a1030" opacity=".20"/>'
        return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{gsh + sheet(o)}</g>'

    if vw == "3/4":
        # Sculpted 3/4 Varaha view (foreshortened heroic stance turned toward viewer-right)
        if halo:
            o += _aura_prabha(124, -104, 164 if (is_strike or is_roar) else 150, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#d97222", rays=24, petals=12)
        body = ""
        # Far legs (darker)
        for lx, py, is_h in ((-92, 42, True), (58, 42, False)):
            body += P(f"M{lx - 26} {py - 56} C{lx - 36} {py + 4} {lx - 24} {py + 64} {lx - 16} {py + 112} L{lx + 14} {py + 112} C{lx + 26} {py + 60} {lx + 34} {py - 4} {lx + 24} {py - 56} Z", bd, 5.5)
            body += P(f"M{lx - 18} {py + 108} L{lx + 16} {py + 108} L{lx + 20} {py + 132} Q{lx} {py + 136} {lx - 20} {py + 132} Z", "#231e2c", 4.2)
        # Curled tail
        body += (L("M-158 -24 C-198 -34 -206 -76 -184 -88 C-168 -96 -164 -76 -178 -68", INK, 12)
                 + L("M-158 -24 C-198 -34 -206 -76 -184 -88 C-168 -96 -164 -76 -178 -68", bd, 6.5))
        # Bristle dorsal ridge
        for i in range(14):
            u = i / 13.0
            px = -132 + i * 18.5
            py = -114 - 22 * math.sin(u * math.pi)
            h_b = 28 + 14 * math.exp(-((u - 0.72) / 0.26) ** 2)
            body += P(f"M{px - 10} {py + 10:.0f} Q{px - 10} {py - h_b * 0.6:.0f} {px - 16} {py - h_b:.0f} Q{px + 4} {py - h_b * 0.4:.0f} {px + 10} {py + 10:.0f} Z", bdd if i % 2 == 0 else bd, 2.6)
        # Foreshortened 3/4 muscular boar torso
        torso_d = ("M-162 -14 C-166 -112 -82 -144 4 -146 C84 -146 154 -116 176 -66 "
                   "C196 -20 188 42 152 74 C106 96 -10 92 -98 88 C-152 84 -164 48 -162 -14 Z")
        body += P(torso_d, f"url(#{gid}b)", 8.5)
        body += _sun_rim("M-136 -94 C-86 -136 16 -144 134 -106", "#e2eeff", 3.8, 0.72)
        # Pleated crimson-gold caparison + Kamarbandh girth + Yajnopavita
        cloth_d = "M-92 -128 Q-4 -148 76 -124 L94 12 Q-2 36 -102 12 Z"
        body += _lsh(cloth_d, 7, 9, 0.26) + P(cloth_d, f"url(#{gid}c)", 5.5)
        for fx in (-62, -24, 18, 56):
            body += L(f"M{fx} -118 Q{fx - 6} -54 {fx - 4} 6", INK, 2.2, 0.30)
        body += L("M-86 -116 Q-4 -134 72 -112", GL, 8.5) + L("M-96 2 Q-2 26 88 2", GL, 9.0)
        body += P("M-34 -68 L0 -98 L34 -68 L0 -38 Z", GL, 3.6) + gem(0, -68, 7.2, "#2f6fd0")
        body += "".join(
            f'<path d="M{-84 + k * 34} {14 + 5 * math.sin(k):.0f} v16" stroke="{GD}" stroke-width="3.4"/>'
            f'<circle cx="{-84 + k * 34}" cy="{32 + 5 * math.sin(k):.0f}" r="5.4" fill="{GL}" stroke="{INK}" stroke-width="2"/>'
            for k in range(6)
        )
        # Kamarbandh chest/girth strap + Yajnopavita
        body += _regalia_kamarbandh(10, 44, 96, 16, view="3/4", gem_col=RED, festoons=False)
        body += _regalia_yajnopavita(68, -118, 128, 38, 122, -40)
        # Near legs with keyura, bangles, anklets
        for lx, py in ((-116, 44), (92, 44)):
            leg_d = f"M{lx - 32} {py - 64} C{lx - 46} {py - 8} {lx - 32} {py + 46} {lx - 18} {py + 112} L{lx + 14} {py + 112} C{lx + 26} {py + 52} {lx + 38} {py - 8} {lx + 28} {py - 64} Z"
            body += _lsh(leg_d, 5, 7, 0.18) + P(leg_d, f"url(#{gid}b)", 6.5)
            body += P(f"M{lx - 20} {py + 108} L{lx + 18} {py + 108} L{lx + 24} {py + 134} Q{lx} {py + 138} {lx - 22} {py + 134} Z", "#2a2433", 4.8)
            body += L(f"M{lx + 2} {py + 112} L{lx + 4} {py + 135}", "#120d1a", 3.5, 0.9)
            body += _regalia_armlet(lx, py - 10, 0, 0.95)
            body += _regalia_bangle(lx, py + 72, 0, 0.92)
            body += _regalia_anklet(lx, py + 100, 36, 1.0)
        # Sculpted 3/4 Varaha Head
        hd = ""
        # Far ear + far sweeping tusk
        hd += P("M176 -126 L198 -182 L216 -116 Z", bdd, 4.8)
        hd += P("M238 14 C274 8 302 -20 318 -64 C292 -24 270 -6 242 -2 Z", "#e6d8ba", 4.4)
        # Head volume turned 3/4
        head_d = "M108 -124 C158 -154 228 -128 256 -70 L282 -14 C286 24 252 46 206 44 C150 42 108 14 102 -46 C98 -82 100 -106 108 -124 Z"
        hd += _lsh(head_d, -4, 8, 0.22) + P(head_d, f"url(#{gid}b)", 7.5)
        hd += _sun_rim("M128 -124 C174 -140 226 -118 252 -66", "#e4f0ff", 3.4, 0.76)
        # Sculpted 3/4 snout with dual nostrils
        snout_d = "M248 -24 Q282 -20 288 8 Q288 38 258 44 Q232 40 232 10 Q232 -18 248 -24 Z"
        hd += P(snout_d, "#7c6074", 5.5) + L("M246 -12 Q264 -18 278 -8", "#d8bccb", 4.0, 0.88)
        hd += f'<ellipse cx="250" cy="10" rx="5.2" ry="7.2" fill="{INK}"/><ellipse cx="272" cy="14" rx="5.0" ry="7.0" fill="{INK}"/>'
        # Near sweeping warm-ivory tusk with golden cuff
        near_tusk = "M204 28 C252 54 298 18 316 -58 C286 2 252 24 218 14 Z"
        hd += _lsh(near_tusk, 4, 6, 0.20) + P(near_tusk, "#fff7e2", 5.2)
        hd += _sun_rim("M218 16 C254 20 284 0 306 -46", "#fffdf2", 3.2, 0.94)
        hd += L("M232 16 Q236 28 226 38", GL, 6.5, 0.95)
        # Near ear (behind crown edge, zero clipping)
        hd += P("M110 -120 L122 -182 L156 -118 Z", bd, 5.5) + P("M122 -124 L128 -162 L146 -122 Z", "#9a7488", 0)
        # Both fierce glowing eyes (near full, far foreshortened)
        hd += (f'<path d="M168 -70 Q188 -86 208 -70 Q188 -56 168 -70 Z" fill="#fff6dc" stroke="{INK}" stroke-width="4.2"/>'
               f'<circle cx="190" cy="-70" r="7.5" fill="#e68a24" stroke="{INK}" stroke-width="2.4"/>'
               f'<circle cx="191" cy="-70" r="3.8" fill="{INK}"/><circle cx="188" cy="-72" r="2.2" fill="#fffaf0"/>'
               + L("M164 -84 L190 -92 L214 -82", INK, 5.4))
        hd += (f'<path d="M224 -66 Q238 -78 250 -64 Q238 -54 224 -66 Z" fill="#fff6dc" stroke="{INK}" stroke-width="3.6"/>'
               f'<circle cx="238" cy="-65" r="5.5" fill="#e68a24" stroke="{INK}" stroke-width="2.0"/>'
               f'<circle cx="239" cy="-65" r="2.8" fill="{INK}"/>'
               + L("M222 -78 L238 -84 L252 -74", INK, 4.4))
        # Crisp Urdhva Pundra tilak seated between eyes
        hd += _regalia_tilak(216, -86, scale=0.88, tilt_deg=8)
        # Royal Kirita crown seated cleanly on brow ridge
        cr_d = "M148 -126 L154 -168 L172 -152 L192 -192 L212 -152 L228 -168 L232 -124 Q190 -134 148 -126 Z"
        hd += _lsh(cr_d, 4, 6, 0.24) + P(cr_d, GL, 4.8) + L("M150 -130 Q190 -138 230 -128", GD, 5.2)
        hd += _sun_rim("M156 -162 L172 -148 L192 -184 L212 -148", "#fff8d4", 3.0, 0.90)
        hd += gem(192, -148, 6.4, RED) + gem(168, -140, 4.2, "#2f8a5c") + gem(214, -140, 4.2, "#2f6fd0")
        # Layered pearl-and-gold collar necklaces + vanamala garland
        hd += _regalia_necklaces(148, -16, 46, 26, view="3/4", gem_col=RED)
        pts_v = curve((112, -88), (154, 48), (124, 34), 10)
        hd += "".join(
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="8.2" fill="{["#f08fb4", "#f2d24d", "#fff8e6", "#e66b5a"][k % 4]}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="2.6" fill="{GD}"/>'
            for k, (px, py) in enumerate(pts_v)
        )
        body += hd
        o += body
        if is_strike:
            o += _slash_arcs(276, 40, 366, -44, 314, -186, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7d8", count=3, spread=20, phase=ph_v)
        elif is_roar:
            o += _roar_waves(286, -32, ang_deg=-18.0, r_max=158, col_outer="#d96a22", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        gsh = '<ellipse cx="10" cy="176" rx="215" ry="18" fill="#1a1030" opacity=".20"/>'
        return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{gsh + sheet(o)}</g>'

    # ── SIDE VIEW (default; Track C2 upgraded facial sculpting & regalia parity) ──
    if halo:
        h_r = 166 if (is_strike or is_roar) else 154
        h_y = -118 if is_strike else (-112 if is_roar else -98)
        o += _aura_prabha(244, h_y, h_r, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#d97222", rays=24, petals=12)

    def leg(px, py, ph, near, is_hind):
        c, cl, cd = (b, bl, bd) if near else (bd, b, bdd)
        sw = 14 * math.sin(t * 9 + ph) if dig < .5 else 5 * math.sin(t * 14 + ph)
        leg_rot = 0.0
        leg_dy = 0.0
        if is_strike:
            if not is_hind and near:
                leg_rot = -28.0 - 10.0 * ph_v
                leg_dy = -14.0
                sw = 18.0
            elif not is_hind and not near:
                leg_rot = -12.0
                sw = 10.0
            elif is_hind:
                leg_rot = 14.0 if near else 8.0
                sw = -10.0
        elif is_roar:
            if not is_hind:
                leg_rot = -10.0 if near else -5.0
                sw = 10.0
            else:
                leg_rot = 8.0
                sw = -8.0

        if is_hind:
            upper_d = (f"M{px - 42} {py - 72} C{px - 62} {py - 18} {px - 52} {py + 30} {px - 22} {py + 52} "
                       f"L{px + 14} {py + 48} C{px + 42} {py + 26} {px + 50} {py - 28} {px + 28} {py - 72} "
                       f"Q{px - 6} {py - 84} {px - 42} {py - 72} Z")
            shin_d = (f"M{px - 22} {py + 40} Q{px - 32 + sw * .4:.0f} {py + 68} {px - 18 + sw:.0f} {py + 114} "
                      f"L{px + 10 + sw:.0f} {py + 114} Q{px + 14 + sw * .4:.0f} {py + 74} {px + 16} {py + 40} Z")
        else:
            upper_d = (f"M{px - 34} {py - 68} C{px - 48} {py - 16} {px - 36} {py + 32} {px - 18} {py + 50} "
                       f"L{px + 16} {py + 50} C{px + 38} {py + 28} {px + 46} {py - 24} {px + 28} {py - 68} "
                       f"Q{px - 2} {py - 80} {px - 34} {py - 68} Z")
            shin_d = (f"M{px - 18} {py + 40} Q{px - 14 + sw * .4:.0f} {py + 76} {px - 14 + sw:.0f} {py + 114} "
                      f"L{px + 12 + sw:.0f} {py + 114} Q{px + 20 + sw * .3:.0f} {py + 74} {px + 18} {py + 40} Z")

        hx = px + sw
        hoof = (P(f"M{hx - 20:.0f} {py + 106} L{hx - 12:.0f} {py + 114} L{hx - 22:.0f} {py + 118} Z", "#231e2c", 3.5)
                + P(f"M{hx - 16:.0f} {py + 109} Q{hx - 2:.0f} {py + 107} {hx + 14:.0f} {py + 109} "
                    f"L{hx + 22:.0f} {py + 134} Q{hx + 2:.0f} {py + 137} {hx - 18:.0f} {py + 134} Z", "#2a2433", 5)
                + L(f"M{hx + 2:.0f} {py + 112} L{hx + 4:.0f} {py + 135}", "#120d1a", 4, .9)
                + L(f"M{hx - 12:.0f} {py + 116} Q{hx + 2:.0f} {py + 114} {hx + 14:.0f} {py + 116}", "#827896", 3.5, .78)
                + _sun_rim(f"M{hx - 10:.0f} {py + 112} L{hx - 12:.0f} {py + 128}", "#b8aed0", 2.2, .55))

        regalia_leg = ""
        if near:
            # Upper leg keyura armlet + shin kankana bangle + bell nupura anklet
            regalia_leg += _regalia_armlet(px - 2, py + 12, 0, 0.96, gem_col=RED)
            regalia_leg += _regalia_bangle(hx - 2, py + 76, 0, 0.88)
            regalia_leg += _regalia_anklet(hx - 1, py + 99, 34, 1.0)

        muscle_hi = L(f"M{px + 22} {py - 46} Q{px + 30} {py + 2} {px + 12} {py + 38}", cl, 7, .58)
        muscle_rim = _sun_rim(f"M{px - 24} {py - 60} C{px - 42} {py - 20} {px - 38} {py + 16} {px - 20} {py + 40}", "#d4e4ff", 3.0, .62) if near else ""
        muscle_sh = L(f"M{px - 30} {py - 32} Q{px - 36} {py + 12} {px - 18} {py + 44}", cd, 6, .55)
        fur_t = "".join(L(f"M{px - 18 + k * 14} {py - 28 + k * 18} q8 10 4 20", cd, 2.5, .42) for k in range(3)) if near else ""
        sh_under = _lsh(upper_d, 6, 8, .18) if near else ""
        seg = sh_under + P(shin_d, c, 6) + P(upper_d, c, 7) + muscle_hi + muscle_rim + muscle_sh + fur_t + hoof + regalia_leg
        if abs(leg_rot) > 0.1 or abs(leg_dy) > 0.1:
            return f'<g transform="translate(0 {leg_dy:.1f}) rotate({leg_rot:.1f} {px} {py - 38})">{seg}</g>'
        return seg

    body_svg = ""
    body_svg += leg(-112, 42, 0, False, True) + leg(122, 42, 2, False, False)

    body_svg += (L("M-208 -34 C-258 -42 -268 -88 -244 -102 C-226 -112 -218 -90 -234 -80", INK, 13)
                 + L("M-208 -34 C-258 -42 -268 -88 -244 -102 C-226 -112 -218 -90 -234 -80", bd, 7)
                 + _sun_rim("M-212 -38 C-252 -46 -262 -82 -244 -98", "#9eb8e0", 2.5, .65)
                 + P("M-236 -84 Q-262 -108 -248 -138 Q-234 -114 -222 -130 Q-222 -102 -212 -110 Q-220 -90 -232 -80 Z", bdd, 4)
                 + L("M-244 -126 Q-238 -102 -234 -88", "#8eaad6", 2.8, .7))

    crest_scale = 1.28 if (is_strike or is_roar) else 1.0
    for row, (col, tip_c, dy, h_base) in enumerate((
        (bdd, "#54709e", -6, 36),
        (bd, "#8aa6d4", 1, 25),
        ("#6e8bb8", "#cfe0ff", 8, 16),
    )):
        for i in range(19):
            u = i / 18.0
            px = -176 + i * 20.5 + row * 4
            arch = math.sin(u * math.pi)
            crest_boost = (1.0 + 0.55 * math.exp(-((u - 0.72) / 0.28) ** 2)) * crest_scale
            h = h_base * crest_boost
            py = -116 - 25 * arch + dy
            sweep = -14 - 10 * u + g.uniform(-2.5, 2.5)
            tip_x = px + sweep
            tip_y = py - h + g.uniform(-2.5, 2.5)
            body_svg += P(f"M{px - 12} {py + 12} Q{px - 10 + sweep * .3:.0f} {py - h * .65:.0f} {tip_x:.0f} {tip_y:.0f} "
                          f"Q{px + 6 + sweep * .15:.0f} {py - h * .38:.0f} {px + 13} {py + 12} Z", col, 2.8)
            if row in (0, 2) and i % 2 == 0:
                body_svg += L(f"M{px - 4:.0f} {py - h * .25:.0f} Q{px - 6 + sweep * .4:.0f} {py - h * .62:.0f} {tip_x + 2:.0f} {tip_y + 3:.0f}", tip_c, 2.2, .72)

    torso_d = ("M-214 -16 C-220 -116 -120 -146 -40 -148 C50 -152 140 -138 196 -104 "
               "C242 -76 250 -20 242 28 C230 82 150 94 70 90 C-10 86 -64 82 -128 86 "
               "C-194 86 -214 54 -214 -16 Z")
    body_svg += P(torso_d, f"url(#{gid}b)", 9)
    body_svg += L("M-164 -116 Q-20 -146 146 -116", "#b2c8ea", 11, .55)
    body_svg += _sun_rim("M-182 -96 C-140 -138 -30 -148 166 -114", "#e2eeff", 4.0, .72)
    body_svg += P("M-206 24 Q-100 76 130 72 Q216 64 236 16 Q224 78 134 88 L-126 86 Q-196 80 -206 24 Z", bl, 0, 'opacity=".42"')
    body_svg += L("M-196 -34 C-178 -98 -116 -114 -88 -60 C-74 -24 -94 34 -138 66", bd, 6, .55)
    body_svg += L("M-178 -62 Q-140 -96 -106 -74", "#b4ccf0", 8, .52)
    body_svg += L("M100 -126 C158 -110 202 -64 198 6 C192 42 156 58 118 46", bd, 6, .48)
    body_svg += L("M126 -108 Q174 -76 184 -24", "#b4ccf0", 9, .50)
    for fx, fy, dx, dy in (
        (-168, -48, 22, 10), (-150, -30, 24, 14), (-132, -8, 22, 14), (-148, 18, 24, 12),
        (-178, -14, 18, 14), (126, -68, 22, 12), (144, -44, 24, 14), (160, -14, 22, 14),
        (134, 16, 20, 12), (176, -42, 18, 14),
    ):
        body_svg += L(f"M{fx} {fy} q{dx * .55:.0f} {dy * .4:.0f} {dx} {dy}", bdd, 2.8, .38)
        body_svg += L(f"M{fx + 2} {fy - 3} q{dx * .5:.0f} {dy * .35:.0f} {dx * .85:.0f} {dy * .85:.0f}", "#9ab6e0", 1.8, .32)

    # Ornate pleated crimson-gold caparison / pitambara cloth + Kamarbandh belly strap
    cloth_d = "M-112 -134 Q-10 -154 92 -132 L114 4 Q0 32 -122 8 Z"
    body_svg += _lsh(cloth_d, 8, 11, .28)
    body_svg += P(cloth_d, f"url(#{gid}c)", 6)
    for px_p in (-78, -42, 42, 76):
        body_svg += L(f"M{px_p} -124 Q{px_p - 6} -60 {px_p - 2} 0", INK, 2.2, 0.30)
    body_svg += L("M-104 -120 Q-10 -140 86 -118", GL, 9) + L("M-104 -120 Q-10 -140 86 -118", GH, 3.5, .88)
    body_svg += L("M-114 -4 Q0 24 106 -6", GL, 10) + L("M-114 -4 Q0 24 106 -6", GH, 3, .80)
    body_svg += P("M-40 -74 L0 -110 L40 -74 L0 -38 Z", GL, 4) + P("M-26 -74 L0 -96 L26 -74 L0 -52 Z", "#d84838", 2.5) + gem(0, -74, 8.5, "#2f6fd0")
    for cx_d, cy_d in ((-74, -92), (62, -92), (-80, -34), (68, -34)):
        body_svg += f'<circle cx="{cx_d}" cy="{cy_d}" r="4.5" fill="{GL}" stroke="{INK}" stroke-width="1.8"/><circle cx="{cx_d}" cy="{cy_d}" r="1.8" fill="{GH}" stroke="none"/>'
    body_svg += "".join(gem(-86 + k * 42, -6 + 9 * math.sin(k * .9), 5.5, ["#2f8a5c", RED, "#2f6fd0"][k % 3]) for k in range(5))
    body_svg += "".join(
        f'<path d="M{-108 + k * 42} {8 + 7 * math.sin(k * .9):.0f} v20" stroke="{GD}" stroke-width="4"/>'
        f'<path d="M{-113 + k * 42} {34 + 7 * math.sin(k * .9):.0f} l5 14 l5 -14 Z" fill="#c83228" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="{-108 + k * 42}" cy="{31 + 7 * math.sin(k * .9):.0f}" r="6.5" fill="{GL}" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="{-110 + k * 42}" cy="{29 + 7 * math.sin(k * .9):.0f}" r="2.2" fill="{GH}" stroke="none"/>'
        for k in range(6)
    )
    # Ornate Kamarbandh belly-girth band & Yajnopavita sacred thread across shoulder
    body_svg += _regalia_kamarbandh(-4, 62, 114, 15, view="side", gem_col=RED, festoons=False)
    body_svg += L("M98 -116 Q162 -56 140 48", INK, 16, .85) + L("M98 -116 Q162 -56 140 48", GL, 10) + L("M98 -116 Q162 -56 140 48", GH, 3, .75)
    body_svg += _regalia_yajnopavita(86, -124, 154, 46, 148, -42)

    if is_strike:
        hr = -20.0 - 12.0 * ph_v
    elif is_roar:
        hr = -18.0 - 8.0 * ph_v
    else:
        hr = 28.0 * dig

    # ── Track C2 Sculpted Side-Profile Varaha Head ──
    hd = ""
    hd += P("M212 -118 L230 -174 L254 -112 Z", bdd, 5)
    # Grand far sweeping ivory tusk
    far_tusk = "M328 24 C374 22 414 -10 432 -68 C396 -12 366 6 332 6 Z" if is_strike else "M328 24 C368 20 400 -4 416 -48 C386 -8 362 6 332 6 Z"
    hd += P(far_tusk, "#e2d4b4", 4.5)

    if is_roar or is_strike:
        jaw_open = 18 if is_roar else 10
        hd += P(f"M254 32 Q314 {38 + jaw_open} 364 {54 + jaw_open} Q332 {80 + jaw_open} 266 {66 + jaw_open} Q238 52 254 32 Z", bd, 5.5)
        hd += P(f"M274 38 Q318 {42 + jaw_open * .8:.0f} 352 {54 + jaw_open * .8:.0f} Q322 {66 + jaw_open * .7:.0f} 274 {56 + jaw_open * .6:.0f} Z", "#7c2628", 3)
        hd += P(f"M288 {46 + jaw_open * .5:.0f} Q322 {50 + jaw_open * .75:.0f} 342 {56 + jaw_open * .65:.0f} Q318 {62 + jaw_open * .6:.0f} 288 {54 + jaw_open * .5:.0f} Z", "#c64c46", 0)
        hd += P(f"M330 {50 + jaw_open * .7:.0f} L342 {36 + jaw_open * .3:.0f} L348 {54 + jaw_open * .7:.0f} Z", "#fff7e2", 2.8)

    # Sculpted boar skull with defined brow ridge, contoured nasal bridge & jaw
    head_d = ("M162 -118 C218 -140 278 -124 316 -78 C342 -50 364 -32 390 -16 "
              "C400 18 386 44 352 48 L260 44 C202 36 168 2 162 -46 Z")
    hd += _lsh(head_d, -6, 10, .24)
    hd += P(head_d, f"url(#{gid}b)", 8)
    hd += L("M202 -116 Q268 -118 320 -66", "#b2c8ea", 7.5, .58)
    hd += _sun_rim("M196 -120 Q268 -128 328 -68 L382 -16", "#e4f0ff", 3.6, .78)
    hd += L("M296 -44 Q332 -32 356 -12", bd, 4.2, 0.52)  # sculpted snout bridge contour
    hd += P("M238 -16 Q304 -6 346 28 L340 44 L264 38 Q220 30 198 8 Z", bl, 0, 'opacity=".42"')

    # Sculpted cheek bristle ruff
    hd += P("M220 22 Q196 48 226 48 Q214 62 246 48 Q260 42 256 26 Z", bd, 4.2)
    hd += L("M222 32 Q212 42 224 44 M236 34 Q228 48 242 44", "#9eb8e2", 2.4, .70)
    # Sculpted boar snout rhinarium with beveled rim & deep nostrils
    hd += P("M366 -18 Q402 -12 406 18 Q406 48 372 50 Q350 46 352 16 Q354 -12 366 -18 Z", "#7c6074", 6)
    hd += L("M362 -4 Q378 -12 394 0", "#dfb8ca", 4.5, .88)
    hd += L("M360 36 Q378 44 394 34", "#4e384a", 3.5, 0.72)
    hd += f'<ellipse cx="368" cy="16" rx="5.5" ry="7.8" fill="{INK}"/><ellipse cx="388" cy="22" rx="5.5" ry="7.8" fill="{INK}"/>'

    # Grand sweeping near warm-ivory tusk with sculpted curve & ornate gold root cuff
    near_tusk = "M292 36 C348 68 408 26 436 -64 C396 8 352 30 310 18 Z" if is_strike else "M294 36 C344 62 398 26 420 -48 C388 8 348 28 310 18 Z"
    if is_strike:
        hd += L("M312 36 C358 48 400 14 428 -58", "#f2c14e", 14, 0.52)
    hd += _lsh(near_tusk, 4, 6, 0.22)
    hd += P(near_tusk, "#fff7e2", 5.5)
    hd += L("M314 30 C350 38 384 14 402 -24", "#d8c498", 3.6, .85)
    hd += _sun_rim("M308 20 C344 24 384 2 418 -52" if is_strike else "M308 20 C342 24 378 4 404 -38", "#fffdf2", 3.4, .95)
    hd += P("M314 14 Q328 24 316 42 L306 38 Q316 24 306 14 Z", GL, 3.0) + gem(315, 28, 3.2, RED)
    hd += P("M276 32 Q294 46 290 60 Q278 48 268 34 Z", "#f4ead0", 4)

    # Near ear seated cleanly behind crown (zero overlap with crown!)
    hd += _lsh("M174 -116 L186 -184 L220 -112 Z", 6, 8, .22)
    hd += P("M174 -116 L186 -184 L220 -112 Z", bd, 6) + P("M186 -120 L192 -162 L210 -116 Z", "#9a7488", 0)
    hd += _sun_rim("M179 -122 L189 -176", "#b8cef0", 2.8, .7)

    # Fierce glowing amber-gold eye under sculpted brow
    iris_c = "#e89224" if (is_strike or is_roar) else "#c86e1e"
    hd += (f'<circle cx="272" cy="-65" r="18" fill="#f2c14e" opacity="0.22" stroke="none"/>'
           f'<path d="M248 -64 Q268 -84 290 -64 Q268 -48 248 -64 Z" fill="#fff6dc" stroke="{INK}" stroke-width="4.5"/>'
           f'<circle cx="272" cy="-65" r="8.5" fill="{iris_c}" stroke="{INK}" stroke-width="2.5"/>'
           f'<circle cx="273" cy="-65" r="4.5" fill="{INK}"/>'
           f'<circle cx="270" cy="-68" r="2.6" fill="#fffaf0"/>'
           + L("M242 -78 Q268 -94 294 -76" if not (is_strike or is_roar) else "M240 -84 L270 -74 L298 -82", INK, 6.2)
           + L("M252 -49 Q270 -44 288 -52", bd, 3.5, .75))

    # Crisp Urdhva Pundra tilak angled naturally on brow
    hd += _regalia_tilak(300, -74, scale=0.92, tilt_deg=-10)

    # Royal Kirita crown seated cleanly on brow ahead of ear (zero ear clipping!)
    crown_d = "M220 -118 L224 -164 L242 -148 L262 -192 L282 -148 L298 -164 L302 -114 Q262 -124 220 -118 Z"
    hd += _lsh(crown_d, 5, 7, .24)
    hd += P(crown_d, GL, 5) + L("M222 -122 Q262 -128 300 -118", GD, 6)
    hd += _sun_rim("M226 -158 L242 -144 L262 -184 L282 -144", "#fff8d4", 3.2, .90)
    hd += gem(262, -144, 6.8, RED) + gem(238, -134, 4.5, "#2f8a5c") + gem(284, -132, 4.5, "#2f6fd0")

    # Vanamala flower garland + layered pearl-and-gold collar necklaces
    pts = curve((168, -104), (218, 52), (176, 26), 13)
    hd += "".join(
        f'<circle cx="{px:.0f}" cy="{py:.0f}" r="9.5" fill="{["#f08fb4", "#f2d24d", "#fff8e6", "#e66b5a"][k % 4]}" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="{px:.0f}" cy="{py:.0f}" r="3.2" fill="{GD}"/>'
        for k, (px, py) in enumerate(pts)
    )
    hd += L("M164 -98 Q188 -34 174 8", INK, 16, .85) + L("M164 -98 Q188 -34 174 8", GL, 10) + L("M164 -98 Q188 -34 174 8", GH, 2.8, 0.85)
    hd += pearls(curve((164, -92), (188, -36), (174, 2), 8), 4.2) + gem(182, -36, 5.5, RED)
    body_svg += f'<g transform="rotate({hr:.1f} 200 -40)">{hd}</g>'

    body_svg += leg(-148, 42, 3, True, True) + leg(148, 42, 1, True, False)

    if is_strike:
        pitch = -11.0 - 5.0 * ph_v
        o += f'<g transform="translate(12 -14) rotate({pitch:.1f} -110 80)">{body_svg}</g>'
        o += _slash_arcs(346, 52, 466, -54, 404, -222, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7d8", count=3, spread=24, phase=ph_v)
        o += _impact_sparks(428, -138, r=78, n=9, seed=31, col="#fff7dc", col2="#e8942e")
        gg = random.Random(21)
        for _ in range(9):
            cx_c, cy_c, r_c = gg.uniform(-190, 220), gg.uniform(135, 178), gg.uniform(6, 13)
            o += P(f"M{cx_c - r_c:.0f} {cy_c:.0f} l{r_c * .6:.0f} {-r_c:.0f} l{r_c * 1.1:.0f} {r_c * .35:.0f} l{-r_c * .4:.0f} {r_c:.0f} Z",
                   gg.choice(["#6a4a3a", "#7d5a44", "#54403a", "#8a684a"]), 2.8)
    elif is_roar:
        o += f'<g transform="rotate({-7.0 - 3.0 * ph_v:.1f} -100 90)">{body_svg}</g>'
        o += _roar_waves(378, -42, ang_deg=-22.0, r_max=170, col_outer="#d96a22", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _impact_sparks(410, -72, r=58, n=7, seed=41, col="#fff7dc", col2="#e8942e")
    else:
        o += body_svg

    if dig > .3:
        gg = random.Random(int(t * 12))
        for _ in range(14):
            cx, cy, r = 384 + gg.uniform(-35, 95), 55 + gg.uniform(-75, 45), gg.uniform(6, 15)
            o += P(f"M{cx - r:.0f} {cy:.0f} l{r * .6:.0f} {-r:.0f} l{r * 1.2:.0f} {r * .3:.0f} l{-r * .4:.0f} {r:.0f} Z",
                   gg.choice(["#6a4a3a", "#7d5a44", "#54403a", "#8a684a"]), 3)

    gsh = '<ellipse cx="20" cy="176" rx="255" ry="20" fill="#1a1030" opacity=".20"/><ellipse cx="20" cy="176" rx="195" ry="11" fill="#1a1030" opacity=".16"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


# ======================================================================= NARASIMHA
def narasimha(x=540, y=460, s=1, t=0.0, face=1, halo=True, pose="idle", phase=0.5, view="front"):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Lord Narasimha (Ugra-Narasimha avatar): museum-grade 2.5D cut-paper half-man, half-lion battle deity
    with full front, 3/4, and side view parity. Features lush 3-tier golden-amber flame-mane, sculpted leonine snout,
    fierce warm-ivory fangs, glowing amber eyes, sacred Urdhva Pundra tilak, Kirita tiara, muscular torso,
    layered necklaces, Yajnopavita sacred thread, ornate Kamarbandh, pleated Pitambara dhoti, golden armlets,
    bangles & bell anklets, 4 arms (Sudarshana Chakra, Panchajanya Shankha, twin golden claw paws), and halo."""
    pm = _pose_norm(pose)
    vw = _view_norm(view, "front")
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    skin, skin_l, skin_d, skin_dd = "#df9a48", "#f4c278", "#b56f28", "#824916"
    mane_dk, mane_mid, mane_lt = "#8a3618", "#cc6022", "#eda436"
    dhoti_l, dhoti_m, dhoti_d = "#d64538", "#a82a24", "#721a18"
    gid = _uid("nr")
    o = (f'<defs>'
         f'<linearGradient id="{gid}sk" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{skin_l}"/><stop offset="42%" stop-color="{skin}"/>'
         f'<stop offset="100%" stop-color="{skin_d}"/></linearGradient>'
         f'<linearGradient id="{gid}dh" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{dhoti_l}"/><stop offset="65%" stop-color="{dhoti_m}"/>'
         f'<stop offset="100%" stop-color="{dhoti_d}"/></linearGradient>'
         f'<radialGradient id="{gid}cl">'
         f'<stop offset="0%" stop-color="#fffbe4" stop-opacity=".95"/>'
         f'<stop offset="48%" stop-color="#f2c14e" stop-opacity=".62"/>'
         f'<stop offset="100%" stop-color="#d97222" stop-opacity="0"/></radialGradient>'
         f'</defs>')

    if halo:
        h_r = 182 if (is_strike or is_roar) else 158
        h_x = 14 if (is_strike or vw == "3/4") else (20 if vw == "side" else 0)
        h_y = -118 if is_strike else -128
        o += _aura_prabha(h_x, h_y, h_r, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#d96a22", rays=24, petals=12)

    def claw_paw(px, py, rot_deg, glow=False, scale_p=1.0):
        pw = ""
        if glow:
            pw += f'<circle cx="30" cy="2" r="46" fill="url(#{gid}cl)"/>'
        pw += P("M-18 -17 Q10 -25 28 -12 Q35 4 24 19 Q4 25 -18 15 Z", skin, 5)
        pw += _sun_rim("M-12 -15 Q8 -21 22 -11", "#fbe0aa", 2.5, 0.8)
        for k, (cy_c, ang_c, ln_c) in enumerate(((-14, -20, 38), (-4, -5, 48), (6, 8, 46), (15, 22, 36))):
            rad = math.radians(ang_c)
            tx, ty = 22 + ln_c * math.cos(rad), cy_c + ln_c * math.sin(rad)
            cx_c, cy_m = 22 + ln_c * 0.52 * math.cos(rad - 0.18), cy_c + ln_c * 0.52 * math.sin(rad - 0.18)
            claw_d = f"M18 {cy_c - 5.0:.1f} Q{cx_c:.1f} {cy_m - 4.5:.1f} {tx:.1f} {ty:.1f} Q{cx_c:.1f} {cy_m + 3.8:.1f} 18 {cy_c + 5.0:.1f} Z"
            if glow:
                pw += L(f"M20 {cy_c:.1f} Q{cx_c:.1f} {cy_m:.1f} {tx:.1f} {ty:.1f}", "#f2c14e", 12, 0.58)
            pw += P(claw_d, "#fff7d6" if glow else "#f7ebd0", 3.2)
            pw += _sun_rim(f"M22 {cy_c - 1.5:.1f} Q{cx_c:.1f} {cy_m - 1.5:.1f} {tx - 2:.1f} {ty:.1f}", "#fffdf2", 2.2, 0.95)
        pw += _regalia_bangle(-18, 0, 90, 1.15)
        pw += gem(-18, 0, 4.2, RED)
        return f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot_deg:.1f}) scale({scale_p:.2f})">{pw}</g>'

    def chakra_emblem(cx, cy, r=38):
        ch = (f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="url(#{gid}cl)" opacity="0.82"/>'
              f'<circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="#e8942e" opacity="0.22"/>')
        # 16 sculpted curved flame-serrated Sudarshana blades with dual-tone bevels & ivory glints
        for i in range(16):
            a = i * math.pi / 8.0 + t * 2.5
            x1, y1 = cx + r * 0.76 * math.cos(a - 0.08), cy + r * 0.76 * math.sin(a - 0.08)
            x2, y2 = cx + (r + 17) * math.cos(a + 0.16), cy + (r + 17) * math.sin(a + 0.16)
            x3, y3 = cx + r * 0.76 * math.cos(a + 0.24), cy + r * 0.76 * math.sin(a + 0.24)
            xm, ym = cx + r * 0.80 * math.cos(a + 0.08), cy + r * 0.80 * math.sin(a + 0.08)
            ch += P(f"M{x1:.1f} {y1:.1f} Q{cx + (r + 9) * math.cos(a - 0.02):.1f} {cy + (r + 9) * math.sin(a - 0.02):.1f} {x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} Z", GL, 2.4)
            ch += f'<path d="M{xm:.1f} {ym:.1f} L{x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f} Z" fill="{GD}" opacity="0.48"/>'
        # Concentric gilded beveled rim + beaded pearl ring
        ch += (f'<circle cx="{cx}" cy="{cy}" r="{r * 0.82:.1f}" fill="{GL}" stroke="{INK}" stroke-width="4.2"/>'
               f'<circle cx="{cx}" cy="{cy}" r="{r * 0.66:.1f}" fill="#b87c22" stroke="{INK}" stroke-width="2.6"/>')
        for i in range(8):
            a = i * math.pi / 4.0 + t * 2.5
            px, py = cx + r * 0.74 * math.cos(a), cy + r * 0.74 * math.sin(a)
            ch += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="#f7e9c6" stroke="{INK}" stroke-width="1.2"/>'
            # 8 sculpted lotus hub petals
            lx1, ly1 = cx + r * 0.24 * math.cos(a - 0.28), cy + r * 0.24 * math.sin(a - 0.28)
            lxt, lyt = cx + r * 0.56 * math.cos(a), cy + r * 0.56 * math.sin(a)
            lx2, ly2 = cx + r * 0.24 * math.cos(a + 0.28), cy + r * 0.24 * math.sin(a + 0.28)
            ch += P(f"M{lx1:.1f} {ly1:.1f} Q{lxt:.1f} {lyt:.1f} {lx2:.1f} {ly2:.1f} Z", "#c83a28", 1.8)
        # Warm-ivory rim arc + faceted ruby & gold radiant core
        ch += _sun_rim(f"M{cx - r * 0.62:.1f} {cy - r * 0.36:.1f} A{r * 0.72:.1f} {r * 0.72:.1f} 0 0 1 {cx + r * 0.36:.1f} {cy - r * 0.62:.1f}", "#f7e9c6", 2.8, 0.92)
        ch += (f'<circle cx="{cx}" cy="{cy}" r="{r * 0.28:.1f}" fill="{GL}" stroke="{INK}" stroke-width="2.6"/>'
               + gem(cx, cy, r * 0.16, RED))
        return ch

    def shankha_emblem(cx, cy):
        return (f'<circle cx="{cx}" cy="{cy}" r="46" fill="url(#{gid}cl)" opacity="0.72"/>'
                # Sculpted spiral Panchajanya ivory conch with warm ochre shadow volume
                + P(f"M{cx - 4} {cy + 36} C{cx - 32} {cy + 16} {cx - 34} {cy - 20} {cx - 6} {cy - 36} "
                    f"L{cx + 2} {cy - 48} L{cx + 10} {cy - 34} C{cx + 32} {cy - 22} {cx + 32} {cy + 10} {cx + 8} {cy + 28} "
                    f"Q{cx + 2} {cy + 38} {cx - 4} {cy + 36} Z", "#f7edd6", 4.6)
                + f'<path d="M{cx + 2} {cy - 44} L{cx + 10} {cy - 34} C{cx + 30} {cy - 22} {cx + 30} {cy + 10} {cx + 8} {cy + 28} Q{cx + 2} {cy + 36} {cx - 2} {cy + 35} Z" fill="#d8c096" opacity="0.44"/>'
                # Deep rose-cream inner spiral aperture
                + P(f"M{cx - 2} {cy - 18} C{cx + 18} {cy - 14} {cx + 20} {cy + 10} {cx + 2} {cy + 20} "
                    f"C{cx - 8} {cy + 10} {cx - 10} {cy - 8} {cx - 2} {cy - 18} Z", "#e4ba9c", 2.8)
                + L(f"M{cx - 22} {cy - 16} Q{cx - 4} {cy - 26} {cx + 14} {cy - 20} "
                    f"M{cx - 24} {cy + 2} Q{cx - 8} {cy - 8} {cx + 6} {cy - 2} "
                    f"M{cx - 18} {cy + 16} Q{cx - 4} {cy + 10} {cx + 6} {cy + 14}", "#b8905e", 3.0, 0.88)
                # Chased golden lotus mouth mount, apex finial & ruby gem
                + P(f"M{cx - 14} {cy - 32} Q{cx + 2} {cy - 42} {cx + 16} {cy - 30} Q{cx + 2} {cy - 24} {cx - 14} {cy - 32} Z", GL, 2.8)
                + P(f"M{cx - 6} {cy - 44} L{cx + 2} {cy - 54} L{cx + 8} {cy - 42} Z", GL, 2.4)
                + gem(cx + 1, cy - 33, 4.2, RED)
                + _sun_rim(f"M{cx - 24} {cy + 10} C{cx - 28} {cy - 12} {cx - 16} {cy - 28} {cx - 2} {cy - 36}", "#faf4e4", 2.8, 0.92))

    def _draw_lion_mane(mcx, mcy, view_mode="front", flare=1.0):
        """3-tier sculpted golden-amber flame-mane matched to front, 3/4, or side view."""
        rng_m = random.Random(19)
        m_out = ""
        for tier, (col, hi_c, n_t, r_in, r_out) in enumerate((
            (mane_dk, "#c65820", 16, 46, 128 * flare),
            (mane_mid, "#f2b244", 14, 40, 106 * flare),
            (mane_lt, "#fff2bc", 12, 34, 84 * flare),
        )):
            for i in range(n_t):
                a = i * 2 * math.pi / n_t + tier * 0.19
                ca, sa = math.cos(a), math.sin(a)
                # For 3/4 and side, sweep back-facing mane locks longer and pull front-face locks tighter so snout shines!
                if view_mode == "side":
                    if ca > 0.35 and -0.45 < sa < 0.55:
                        continue  # keep profile snout & brow unobstructed
                    sweep_bias = 1.24 if ca < -0.15 else 0.86
                    curl = -0.26 if sa < 0 else 0.24
                elif view_mode == "3/4":
                    if ca > 0.55 and -0.25 < sa < 0.45:
                        continue
                    sweep_bias = 1.16 if ca < -0.10 else 0.90
                    curl = -0.20 if (i % 2 == 0) else 0.16
                else:
                    sweep_bias = 1.0
                    curl = 0.16 if (i % 2 == 0) else -0.14
                half_w = math.pi / n_t * 0.96
                a1, a2 = a - half_w, a + half_w
                r_tip = r_out * sweep_bias * rng_m.uniform(0.92, 1.10)
                bx1, by1 = mcx + r_in * math.cos(a1), mcy + r_in * math.sin(a1)
                bx2, by2 = mcx + r_in * math.cos(a2), mcy + r_in * math.sin(a2)
                r_mid = (r_in + r_tip) * 0.56
                c1x, c1y = mcx + r_mid * math.cos(a - half_w * 0.65 + curl * 0.35), mcy + r_mid * math.sin(a - half_w * 0.65 + curl * 0.35)
                c2x, c2y = mcx + r_mid * math.cos(a + half_w * 0.65 + curl * 0.35), mcy + r_mid * math.sin(a + half_w * 0.65 + curl * 0.35)
                tx, ty = mcx + r_tip * math.cos(a + curl), mcy + r_tip * math.sin(a + curl)
                td = f"M{bx1:.1f} {by1:.1f} Q{c1x:.1f} {c1y:.1f} {tx:.1f} {ty:.1f} Q{c2x:.1f} {c2y:.1f} {bx2:.1f} {by2:.1f} Z"
                m_out += P(td, col, 3.2 if tier == 0 else 2.5)
                if i % 2 == 0:
                    m_out += L(f"M{mcx + (r_in + 10) * ca:.1f} {mcy + (r_in + 10) * sa:.1f} Q{(c1x + c2x) * 0.5:.1f} {(c1y + c2y) * 0.5:.1f} {tx:.1f} {ty:.1f}", hi_c, 2.5, 0.82)
        return m_out

    def _draw_lion_head_34():
        """Fierce sculpted 3/4 Narasimha lion head with projecting snout, ivory fangs, glowing eyes & tilak."""
        hd = ""
        # Far ear + near ear
        hd += P("M34 -160 Q54 -184 36 -188 Q20 -178 22 -156 Z", skin_d, 4.2)
        hd += P("M-46 -156 Q-64 -182 -38 -186 Q-22 -176 -26 -152 Z", skin_d, 4.5) + P("M-44 -162 Q-52 -176 -38 -178 Q-30 -168 -32 -158 Z", "#9a5248", 0)
        # Sculpted 3/4 cranium + cheek bone
        face_d = "M-48 -134 C-52 -176 46 -178 58 -138 C68 -106 58 -76 24 -68 C-26 -68 -54 -96 -48 -134 Z"
        hd += _lsh(face_d, 5, 7, 0.22) + P(face_d, f"url(#{gid}sk)", 6)
        hd += _sun_rim("M-38 -154 Q8 -172 48 -148", "#fde4b0", 3.5, 0.80)
        # Projecting sculpted 3/4 leonine snout / muzzle
        muzzle_d = "M4 -116 C28 -124 62 -118 76 -104 C82 -92 70 -80 46 -80 L4 -82 C-8 -88 -8 -108 4 -116 Z"
        hd += _lsh(muzzle_d, 3, 5, 0.18) + P(muzzle_d, skin_l, 4.5)
        hd += _sun_rim("M12 -114 Q42 -120 68 -104", "#fff0cc", 2.6, 0.84)
        # Sculpted dark velvet feline nose
        hd += P("M54 -116 Q68 -120 76 -110 L62 -98 Q52 -106 54 -116 Z", "#3d2224", 3.4)
        hd += L("M58 -114 Q66 -115 72 -110", "#84585c", 2.0, 0.75)
        # Whisker pad dimples
        for wx, wy in ((22, -96), (34, -94), (44, -92)):
            hd += f'<circle cx="{wx}" cy="{wy}" r="1.8" fill="{skin_dd}" opacity="0.65"/>'
        # Fierce roaring/snarling jaw + curved warm-ivory upper & lower fangs
        mouth_h = 34 if is_roar else (28 if is_strike else 18)
        hd += P(f"M6 -86 Q38 -90 66 -84 Q60 {-80 + mouth_h} 28 {-74 + mouth_h} Q4 {-80 + mouth_h} 6 -86 Z", "#6e1c22", 4.5)
        hd += P(f"M16 {-80 + mouth_h * 0.42:.0f} Q36 {-76 + mouth_h * 0.92:.0f} 54 {-80 + mouth_h * 0.45:.0f} Q36 {-70 + mouth_h * 0.82:.0f} 16 {-80 + mouth_h * 0.42:.0f} Z", "#cc4440", 0)
        # Upper fangs (near + far)
        hd += P("M16 -86 L24 -64 L32 -86 Z", "#fff8e6", 2.8) + P("M50 -86 L56 -66 L62 -86 Z", "#fff8e6", 2.6)
        # Lower fangs
        hd += P(f"M20 {-78 + mouth_h} L26 {-92 + mouth_h} L32 {-78 + mouth_h} Z", "#fff8e6", 2.4)
        hd += P(f"M44 {-78 + mouth_h} L50 {-90 + mouth_h} L56 {-78 + mouth_h} Z", "#fff8e6", 2.2)
        # Glowing golden-amber eyes (near full, far foreshortened)
        hd += (f'<circle cx="14" cy="-133" r="15" fill="#f2c14e" opacity="0.24" stroke="none"/>'
               f'<path d="M-4 -132 Q14 -146 32 -134 Q14 -120 -4 -132 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.8"/>'
               f'<circle cx="16" cy="-133" r="6.8" fill="#e68a22" stroke="{INK}" stroke-width="2.0"/>'
               f'<circle cx="17" cy="-133" r="3.2" fill="{INK}"/><circle cx="14" cy="-135" r="1.9" fill="#fffaf0"/>'
               + L("M-6 -142 L16 -150 L36 -140", INK, 5.2))
        hd += (f'<path d="M40 -132 Q51 -142 62 -132 Q51 -122 40 -132 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.4"/>'
               f'<circle cx="52" cy="-132" r="5.2" fill="#e68a22" stroke="{INK}" stroke-width="1.8"/>'
               f'<circle cx="53" cy="-132" r="2.5" fill="{INK}"/>'
               + L("M38 -140 L52 -146 L64 -138", INK, 4.4))
        # Sacred Urdhva Pundra tilak on 3/4 forehead
        hd += _regalia_tilak(34, -148, scale=0.88, tilt_deg=6)
        # Royal Kirita tiara angled cleanly on 3/4 brow
        tiara_d = "M-30 -164 L-24 -198 L-6 -184 L14 -218 L32 -184 L46 -196 L48 -162 Q10 -172 -30 -164 Z"
        hd += _lsh(tiara_d, 4, 6, 0.22) + P(tiara_d, GL, 4.5)
        hd += _sun_rim("M-22 -192 L-6 -180 L14 -212 L32 -180", "#fff9dc", 2.8, 0.90)
        hd += gem(14, -180, 6.2, RED) + gem(-8, -174, 4.0, "#2f8a5c") + gem(34, -174, 4.0, "#2f6fd0")
        return hd

    def _draw_lion_head_side():
        """Fierce sculpted Side-Profile Narasimha lion head with projecting muzzle, ivory fangs, glowing eye & tilak."""
        hd = ""
        # Rounded lion ear seated cleanly behind crown
        hd += P("M-32 -154 Q-48 -182 -22 -186 Q-6 -176 -12 -152 Z", skin_d, 4.5) + P("M-30 -160 Q-38 -174 -22 -176 Q-14 -168 -18 -158 Z", "#9a5248", 0)
        # Side-profile cranium & jaw
        head_d = ("M-44 -132 C-46 -176 34 -180 56 -144 C70 -126 84 -116 94 -102 "
                  "C98 -88 86 -76 62 -76 L24 -74 C-16 -72 -44 -96 -44 -132 Z")
        hd += _lsh(head_d, 4, 7, 0.22) + P(head_d, f"url(#{gid}sk)", 6.2)
        hd += _sun_rim("M-32 -156 Q16 -174 54 -144 L86 -106", "#fde4b0", 3.4, 0.82)
        # Sculpted profile muzzle highlight + dark velvet nose tip
        hd += P("M42 -118 C64 -122 86 -112 94 -98 C94 -84 78 -76 54 -78 L36 -84 Z", skin_l, 4.0)
        hd += P("M76 -114 Q90 -116 96 -104 L82 -94 Q72 -104 76 -114 Z", "#3d2224", 3.4)
        # Open fierce roaring/snarling lower jaw + warm-ivory fangs
        mouth_h = 34 if is_roar else (26 if is_strike else 18)
        hd += P(f"M28 -80 Q62 -82 88 -78 Q78 {-68 + mouth_h} 44 {-62 + mouth_h} Q20 {-68 + mouth_h} 28 -80 Z", "#6e1c22", 4.5)
        hd += P(f"M24 {-66 + mouth_h} Q56 {-60 + mouth_h} 82 {-66 + mouth_h} Q64 {-50 + mouth_h} 26 {-54 + mouth_h} Z", skin, 4.2)
        hd += P(f"M38 {-72 + mouth_h * 0.5:.0f} Q58 {-68 + mouth_h * 0.85:.0f} 74 {-72 + mouth_h * 0.55:.0f} Q56 {-62 + mouth_h * 0.8:.0f} 38 {-72 + mouth_h * 0.5:.0f} Z", "#cc4440", 0)
        # Sharp curved warm-ivory upper & lower fangs in side profile
        hd += P("M68 -80 L76 -58 L84 -78 Z", "#fff8e6", 2.8) + P("M48 -80 L54 -64 L60 -80 Z", "#fff8e6", 2.4)
        hd += P(f"M62 {-66 + mouth_h} L70 {-82 + mouth_h} L76 {-66 + mouth_h} Z", "#fff8e6", 2.6)
        # Fierce glowing profile eye under strong brow ridge
        hd += (f'<circle cx="38" cy="-134" r="16" fill="#f2c14e" opacity="0.26" stroke="none"/>'
               f'<path d="M20 -134 Q38 -148 56 -134 Q38 -122 20 -134 Z" fill="#fff7dc" stroke="{INK}" stroke-width="4.0"/>'
               f'<circle cx="42" cy="-134" r="7.0" fill="#e68a22" stroke="{INK}" stroke-width="2.2"/>'
               f'<circle cx="43" cy="-134" r="3.4" fill="{INK}"/><circle cx="40" cy="-136" r="2.0" fill="#fffaf0"/>'
               + L("M16 -144 L40 -152 L62 -140", INK, 5.5))
        # Sacred tilak on profile forehead
        hd += _regalia_tilak(56, -142, scale=0.84, tilt_deg=-14)
        # Royal Kirita tiara seated cleanly on brow ahead of ear
        tiara_d = "M-12 -162 L-6 -198 L12 -184 L30 -218 L46 -184 L60 -196 L60 -156 Q24 -168 -12 -162 Z"
        hd += _lsh(tiara_d, 4, 6, 0.22) + P(tiara_d, GL, 4.5)
        hd += _sun_rim("M-4 -192 L12 -180 L30 -212 L46 -180", "#fff9dc", 2.8, 0.90)
        hd += gem(30, -178, 6.0, RED) + gem(8, -172, 4.0, "#2f8a5c") + gem(48, -170, 3.8, "#2f6fd0")
        return hd

    fig = ""
    mane_flare = (1.16 + 0.08 * ph_v) if (is_strike or is_roar) else 1.0

    if vw in ("3/4", "side"):
        is_side = (vw == "side")
        # Flowing trailing crimson-gold angavastra scarf behind body
        sc_tail = f"M-36 -54 C-118 -46 -172 14 -206 84 Q-154 88 -106 36 C-76 6 -52 -16 -32 -32 Z"
        fig += _lsh(sc_tail, 6, 8, 0.20) + P(sc_tail, dhoti_m, 4.5) + L("M-38 -46 C-114 -38 -164 18 -196 80", GL, 5.2, 0.92)
        # Far upper arm holding Sudarshana Chakra
        u_rot_far = -22 if is_strike else (-26 if is_roar else -10)
        ua_far = (P("M-26 -48 C-78 -72 -114 -108 -132 -148 L-106 -156 C-90 -116 -60 -86 -16 -68 Z", skin_d, 5.5)
                  + _regalia_armlet(-76, -98, 42, 0.85)
                  + _regalia_bangle(-116, -142, 65, 0.82)
                  + P("M-134 -148 Q-146 -168 -128 -180 Q-108 -180 -104 -156 Z", skin_d, 4.2)
                  + chakra_emblem(-140, -190, 34))
        fig += f'<g transform="rotate({u_rot_far} -26 -48)">{ua_far}</g>'
        # Far lower clawed arm (reaching forward-right in 3/4 or side)
        arm_far_lo = (P("M28 -44 C78 -36 120 -12 142 20 L118 36 C96 10 62 -10 18 -18 Z", skin_d, 5.8)
                      + _regalia_armlet(68, -22, 22, 0.88)
                      + claw_paw(146, 30, 18 - 10 * ph_v if is_strike else 24, glow=(is_strike or is_roar), scale_p=0.96))
        fig += arm_far_lo
        # Muscular striding legs with gold bell anklets
        back_leg = (P("M-24 54 C-66 96 -88 138 -96 182 L-60 184 C-52 144 -34 108 -4 78 Z", skin_d, 6)
                    + P("M-104 176 Q-112 190 -92 196 L-52 192 Q-52 178 -68 176 Z", skin_d, 4.5)
                    + _regalia_anklet(-76, 174, 34, 0.96))
        front_leg = (P("M16 54 C54 94 76 136 82 182 L46 184 C40 144 22 108 -2 78 Z", skin, 6.5)
                     + P("M42 176 Q66 178 96 188 L90 198 Q54 196 38 186 Z", skin, 5)
                     + _regalia_anklet(64, 174, 34, 1.0))
        fig += back_leg + front_leg
        # Pleated Pitambara dhoti + ornate Kamarbandh waist belt
        fig += _regalia_pitambara_pleats(4, 32, 54 if is_side else 60, 76, f"url(#{gid}dh)", "#d64538", view=vw)
        fig += _regalia_kamarbandh(4, 32, 54 if is_side else 62, 18, view=vw, gem_col=RED)
        # Turned muscular torso
        if is_side:
            torso_d = "M-46 -64 C-54 -14 -44 16 -36 34 L48 34 C62 12 68 -18 52 -64 C30 -84 -24 -84 -46 -64 Z"
        else:
            torso_d = "M-64 -62 C-72 -12 -56 16 -46 34 L54 34 C68 14 78 -14 68 -62 C44 -86 -40 -86 -64 -62 Z"
        fig += _lsh(torso_d, 6, 9, 0.22) + P(torso_d, f"url(#{gid}sk)", 7)
        fig += L("M-24 -36 Q14 -16 48 -32", skin_dd, 4.5, 0.62)
        fig += L("M-18 -48 Q16 -56 44 -44", skin_l, 6.0, 0.56)
        # Sacred Yajnopavita + layered pearl-and-gold necklaces
        fig += _regalia_yajnopavita(-36 if is_side else -48, -64, 42, 26, 8, -18)
        fig += _regalia_necklaces(8 if is_side else 4, -62, 46 if is_side else 54, 28, view=vw, gem_col=RED)
        # Near upper arm holding Panchajanya Shankha (cleanly separated behind near shoulder)
        u_rot_near = 18 if is_strike else (24 if is_roar else 10)
        ua_near = (P("M32 -48 C82 -70 118 -104 134 -146 L108 -154 C92 -114 64 -84 20 -66 Z", skin, 5.5)
                   + _regalia_armlet(76, -96, -42, 0.88)
                   + _regalia_bangle(118, -140, -65, 0.85)
                   + P("M136 -146 Q148 -166 130 -178 Q110 -178 106 -154 Z", skin, 4.5)
                   + shankha_emblem(142, -188))
        fig += f'<g transform="rotate({u_rot_near} 32 -48)">{ua_near}</g>'
        # 3-Tier golden-amber flame-mane + Sculpted 3/4 or Side Lion Head
        fig += _draw_lion_mane(-4 if is_side else 2, -118, view_mode=vw, flare=mane_flare)
        head_rot = -10 if is_roar else (8 if is_strike else 0)
        hd_svg = _draw_lion_head_side() if is_side else _draw_lion_head_34()
        fig += f'<g transform="rotate({head_rot} 4 -122)">{hd_svg}</g>'
        # Near foreground muscular clawed arm with Keyura armlet & Kankana bangles
        if is_strike:
            arm_near = (P("M-44 -42 C8 -20 74 0 148 30 L126 56 C52 24 -10 8 -62 -12 Z", skin, 6.5)
                        + L("M-32 -30 Q44 -2 136 34", skin_l, 5.5, 0.55)
                        + _regalia_armlet(-16, -24, 22, 1.05)
                        + claw_paw(156, 44, 22 - 12 * ph_v, glow=True, scale_p=1.14))
        else:
            arm_near = (P("M-40 -44 C-74 -16 -84 22 -68 58 L-42 50 C-54 22 -48 -4 -22 -22 Z", skin, 6.5)
                        + _regalia_armlet(-58, -12, -22, 1.02)
                        + claw_paw(-56, 62, 118, glow=is_roar, scale_p=1.02))
        fig += arm_near
    else:
        # ── FRONT VIEW (100% backward compatible + Track C2 regalia parity!) ──
        scarf_sweep = 48 if is_strike else (24 if is_roar else 0)
        sc1 = f"M-62 -54 C{-135 - scarf_sweep} -44 {-185 - scarf_sweep} 10 {-218 - scarf_sweep} 78 Q{-164 - scarf_sweep} 82 {-114 - scarf_sweep * .5:.0f} 32 C-92 8 -68 -16 -52 -32 Z"
        sc2 = f"M56 -48 C118 -24 162 28 192 84 Q152 86 112 40 C86 12 68 -10 48 -24 Z"
        fig += _lsh(sc1, 6, 8, 0.20) + P(sc1, dhoti_m, 4.5) + L(f"M-64 -46 C{-132 - scarf_sweep} -36 {-176 - scarf_sweep} 14 {-208 - scarf_sweep} 74", GL, 5, 0.9)
        if not is_strike:
            fig += _lsh(sc2, 6, 8, 0.20) + P(sc2, dhoti_m, 4.5) + L("M56 -40 C114 -18 156 30 184 80", GL, 5, 0.9)

        u_rot_l = -18 if is_strike else (-26 if is_roar else -8)
        u_rot_r = 22 if is_strike else (28 if is_roar else 10)
        ua_l = (P("M-54 -44 C-102 -66 -134 -102 -148 -144 L-122 -152 C-106 -112 -82 -84 -42 -66 Z", skin_d, 5.5)
                + _regalia_armlet(-98, -94, 42, 0.86)
                + P("M-150 -144 Q-162 -164 -144 -176 Q-124 -176 -120 -152 Z", skin_d, 4.5)
                + chakra_emblem(-156, -186, 34))
        ua_r = (P("M54 -44 C102 -66 134 -102 148 -144 L122 -152 C106 -112 82 -84 42 -66 Z", skin_d, 5.5)
                + _regalia_armlet(98, -94, -42, 0.86)
                + P("M150 -144 Q162 -164 144 -176 Q124 -176 120 -152 Z", skin_d, 4.5)
                + shankha_emblem(156, -186))
        fig += f'<g transform="rotate({u_rot_l} -54 -44)">{ua_l}</g>'
        fig += f'<g transform="rotate({u_rot_r} 54 -44)">{ua_r}</g>'

        if is_strike:
            back_leg = (P("M-32 48 C-86 78 -134 114 -168 156 L-138 172 C-102 134 -62 104 -14 78 Z", skin_d, 6)
                        + P("M-176 150 Q-196 164 -180 182 L-134 176 Q-130 158 -146 150 Z", skin_d, 4.5)
                        + _regalia_anklet(-152, 158, 32, 0.95))
            front_leg = (P("M14 48 C76 62 114 96 106 146 L72 156 C72 118 48 94 -4 80 Z", skin, 6.5)
                         + P("M68 148 Q100 154 124 168 L110 186 Q74 186 58 168 Z", skin, 5)
                         + L("M54 96 Q84 112 88 142", skin_l, 6, 0.55)
                         + _regalia_anklet(88, 148, 34, 1.0))
        elif is_roar:
            back_leg = (P("M-34 52 C-74 90 -96 132 -106 178 L-68 182 C-58 142 -42 106 -10 78 Z", skin_d, 6)
                        + P("M-118 172 Q-128 188 -108 194 L-64 190 Q-62 176 -78 172 Z", skin_d, 4.5)
                        + _regalia_anklet(-86, 174, 34, 0.96))
            front_leg = (P("M24 52 C68 88 94 132 106 178 L68 182 C56 142 38 106 6 78 Z", skin, 6.5)
                         + P("M64 172 Q88 176 118 188 L112 198 Q74 196 58 186 Z", skin, 5)
                         + _regalia_anklet(86, 174, 34, 1.0))
        else:
            back_leg = (P("M-32 54 C-62 96 -74 138 -78 182 L-42 184 C-38 144 -28 108 -6 78 Z", skin_d, 6)
                        + P("M-88 176 Q-96 190 -78 196 L-38 192 Q-38 178 -52 176 Z", skin_d, 4.5)
                        + _regalia_anklet(-60, 176, 34, 0.98))
            front_leg = (P("M24 54 C58 96 74 138 78 182 L42 184 C36 144 24 108 4 78 Z", skin, 6.5)
                         + P("M38 176 Q60 178 88 188 L82 198 Q48 196 34 186 Z", skin, 5)
                         + _regalia_anklet(60, 176, 34, 1.0))
        fig += back_leg + front_leg

        fig += _regalia_pitambara_pleats(0, 32, 62, 76, f"url(#{gid}dh)", "#d64538", view="front")
        fig += _regalia_kamarbandh(0, 32, 62, 18, view="front", gem_col=RED)

        if is_strike:
            arm_far_hi = (P("M42 -58 C94 -76 142 -78 182 -56 L168 -28 C128 -44 88 -42 42 -28 Z", skin_d, 6)
                          + claw_paw(186, -42, -16 + 8 * ph_v, glow=True, scale_p=1.06))
            fig += arm_far_hi

        torso_d = "M-78 -62 C-86 -10 -70 16 -54 34 L54 34 C70 16 86 -10 78 -62 C52 -86 -52 -86 -78 -62 Z"
        fig += _lsh(torso_d, 6, 9, 0.22) + P(torso_d, f"url(#{gid}sk)", 7)
        fig += L("M-58 -36 Q-26 -14 -4 -28 Q26 -14 58 -36", skin_dd, 4.5, 0.65)
        fig += L("M-46 -48 Q-24 -54 -6 -44 M6 -44 Q24 -54 46 -48", skin_l, 6, 0.55)
        fig += L("M0 -24 L0 20 M-28 -4 Q0 4 28 -4 M-24 12 Q0 20 24 12", skin_d, 3.5, 0.52)
        fig += _regalia_yajnopavita(-56, -64, 46, 26, -4, -18)
        fig += _regalia_necklaces(0, -64, 54, 28, view="front", gem_col=RED)

        fig += _draw_lion_mane(4 if is_strike else 0, -118, view_mode="front", flare=mane_flare)

        head_rot = -10 if is_roar else (10 if is_strike else 0)
        hd = ""
        hd += P("M-54 -158 Q-68 -184 -42 -186 Q-28 -176 -34 -154 Z", skin_d, 4.5) + P("M-50 -164 Q-56 -178 -42 -178 Q-36 -170 -38 -160 Z", "#9a5248", 0)
        hd += P("M54 -158 Q68 -184 42 -186 Q28 -176 34 -154 Z", skin_d, 4.5) + P("M50 -164 Q56 -178 42 -178 Q36 -170 38 -160 Z", "#9a5248", 0)
        face_d = "M-56 -136 C-58 -176 58 -176 56 -136 C60 -100 44 -72 0 -66 C-44 -72 -60 -100 -56 -136 Z"
        hd += _lsh(face_d, 5, 7, 0.22) + P(face_d, f"url(#{gid}sk)", 6)
        hd += _sun_rim("M-46 -152 Q0 -170 46 -152", "#fde4b0", 3.5, 0.78)
        hd += P("M-34 -108 Q-16 -122 0 -114 Q16 -122 34 -108 Q36 -90 16 -86 L-16 -86 Q-36 -90 -34 -108 Z", skin_l, 4)
        hd += P("M-14 -120 Q0 -126 14 -120 L0 -106 Z", "#3d2224", 3.5)
        mouth_h = 34 if is_roar else (26 if is_strike else 14)
        hd += P(f"M-26 -90 Q0 -96 26 -90 Q22 {-86 + mouth_h} 0 {-80 + mouth_h} Q-22 {-86 + mouth_h} -26 -90 Z", "#6e1c22", 4.5)
        hd += P(f"M-14 {-84 + mouth_h * .45:.0f} Q0 {-80 + mouth_h * .95:.0f} 14 {-84 + mouth_h * .45:.0f} Q0 {-74 + mouth_h * .85:.0f} -14 {-84 + mouth_h * .45:.0f} Z", "#cc4440", 0)
        hd += P("M-20 -90 L-14 -72 L-8 -90 Z", "#fff8e6", 2.8) + P("M20 -90 L14 -72 L8 -90 Z", "#fff8e6", 2.8)
        if is_roar or is_strike:
            hd += P(f"M-16 {-84 + mouth_h} L-11 {-96 + mouth_h} L-6 {-84 + mouth_h} Z", "#fff8e6", 2.4)
            hd += P(f"M16 {-84 + mouth_h} L11 {-96 + mouth_h} L6 {-84 + mouth_h} Z", "#fff8e6", 2.4)
        for sx in (-1, 1):
            hd += (f'<circle cx="{sx * 24}" cy="-133" r="14" fill="#f2c14e" opacity="0.22" stroke="none"/>'
                   f'<path d="M{sx * 10} -132 Q{sx * 24} -144 {sx * 38} -134 Q{sx * 24} -122 {sx * 10} -132 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.8"/>'
                   f'<circle cx="{sx * 24}" cy="-133" r="6.5" fill="#e68a22" stroke="{INK}" stroke-width="2"/>'
                   f'<circle cx="{sx * 24}" cy="-133" r="3.2" fill="{INK}"/>'
                   f'<circle cx="{sx * 22}" cy="-135" r="1.8" fill="#fffaf0"/>'
                   + L(f"M{sx * 8} -138 L{sx * 24} -148 L{sx * 42} -142", INK, 5.2))
        hd += _regalia_tilak(0, -146, scale=0.95)
        tiara_d = "M-38 -166 L-34 -198 L-18 -184 L0 -216 L18 -184 L34 -198 L38 -166 Q0 -174 -38 -166 Z"
        hd += _lsh(tiara_d, 4, 6, 0.22) + P(tiara_d, GL, 4.5) + _sun_rim("M-32 -192 L-18 -180 L0 -210 L18 -180", "#fff9dc", 2.6, 0.9)
        hd += gem(0, -182, 6.0, RED) + gem(-20, -176, 4.0, "#2f8a5c") + gem(20, -176, 4.0, "#2f6fd0")
        fig += f'<g transform="rotate({head_rot} 0 -122)">{hd}</g>'

        if is_strike:
            arm_near = (P("M-64 -44 C-10 -22 64 -4 146 28 L124 54 C46 22 -24 6 -82 -14 Z", skin, 6.5)
                        + L("M-52 -32 Q36 -4 134 32", skin_l, 6, 0.55)
                        + _regalia_armlet(-56, -32, 20, 1.05)
                        + claw_paw(154, 42, 22 - 12 * ph_v, glow=True, scale_p=1.18))
            fig += arm_near
        elif is_roar:
            arm_l = (P("M-70 -48 C-122 -42 -154 -14 -164 26 L-132 36 C-122 8 -98 -12 -58 -16 Z", skin, 6.5)
                     + _regalia_armlet(-106, -26, -32, 0.96)
                     + claw_paw(-156, 36, 152, glow=True, scale_p=1.08))
            arm_r = (P("M70 -48 C122 -42 154 -14 164 26 L132 36 C122 8 98 -12 58 -16 Z", skin, 6.5)
                     + _regalia_armlet(106, -26, 32, 0.96)
                     + claw_paw(156, 36, 28, glow=True, scale_p=1.08))
            fig += arm_l + arm_r
        else:
            arm_l = (P("M-68 -48 C-104 -26 -118 14 -104 54 L-74 48 C-84 18 -74 -6 -48 -20 Z", skin, 6.5)
                     + _regalia_armlet(-88, -14, -22, 0.95)
                     + claw_paw(-90, 58, 128, glow=False, scale_p=1.0))
            arm_r = (P("M68 -48 C104 -26 118 14 104 54 L74 48 C84 18 74 -6 48 -20 Z", skin, 6.5)
                     + _regalia_armlet(88, -14, 22, 0.95)
                     + claw_paw(90, 58, 52, glow=False, scale_p=1.0))
            fig += arm_l + arm_r

    if is_strike:
        o += f'<g transform="translate(-26 -12) rotate({13.0 + 4.0 * ph_v:.1f} 0 40)">{fig}</g>'
        o += _slash_arcs(136, -124, 266, -12, 186, 146, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff8dc", count=3, spread=24, phase=ph_v)
        o += _impact_sparks(238, 12, r=84, n=10, seed=53, col="#fff7dc", col2="#e8942e")
    elif is_roar:
        o += f'<g transform="translate(0 -8)">{fig}</g>'
        o += _roar_waves(0, -108, ang_deg=-90.0, r_max=195, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _roar_waves(0, -108, ang_deg=-25.0, r_max=175, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _roar_waves(0, -108, ang_deg=-155.0, r_max=175, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _impact_sparks(0, -130, r=125, n=10, seed=67, col="#fff7dc", col2="#e8942e")
    else:
        o += fig

    gsh = '<ellipse cx="0" cy="196" rx="190" ry="18" fill="#1a1030" opacity=".20"/><ellipse cx="0" cy="196" rx="135" ry="10" fill="#1a1030" opacity=".16"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


# ======================================================================= SHESHA / NAGA
def shesha(x=540, y=460, s=1, t=0.0, face=1, halo=True, pose="idle", phase=0.5, hoods=7, view="front", palette="cosmic"):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Adishesha / Multi-hooded Cosmic Naga: museum-grade 2.5D cut-paper serpent deity across front, 3/4, and side views.
    Features multi-hood flared king-cobra canopies (1-7 hoods) with radiant Nagamani crest jewels, scalloped golden scales,
    warm-ivory fangs & forked crimson tongues, layered golden neck-torques, Yajnopavita draped on coils, ornate Kamarbandh
    coil clasps, pleated crimson-gold sash drapery, and luminous prabhamandala halo.
    `palette="cosmic"` renders Lord Vishnu's radiant celestial ivory-sapphire Ananta Shesha (default 7 hoods);
    `palette="forest"` renders an emerald-jade Naga."""
    pm = _pose_norm(pose)
    vw = _view_norm(view, "front")
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"
    n_hoods = max(1, min(7, int(hoods)))

    if str(palette or "cosmic").strip().lower() == "forest":
        sc_l, sc_m, sc_d, sc_dd = "#588074", "#3c5a56", "#293f3e", "#1d2e32"
        rim_warm = "#a4c8b4"
        belly_l, belly_d = "#efd294", "#c4984c"
    else:
        # Celestial Ananta Shesha: radiant pearl-sapphire dorsal scales & luminous golden-ivory ventral ribs
        sc_l, sc_m, sc_d, sc_dd = "#cfd9ea", "#8ea4c8", "#506890", "#2f4162"
        rim_warm = "#f4e6c2"
        belly_l, belly_d = "#f4df9e", "#c99b44"
    gid = _uid("sh")
    o = (f'<defs>'
         f'<linearGradient id="{gid}s" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{sc_l}"/><stop offset="48%" stop-color="{sc_m}"/>'
         f'<stop offset="100%" stop-color="{sc_d}"/></linearGradient>'
         f'<linearGradient id="{gid}b" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#faf0d4"/><stop offset="55%" stop-color="{belly_l}"/>'
         f'<stop offset="100%" stop-color="{belly_d}"/></linearGradient>'
         f'</defs>')

    if halo:
        h_r = 188 if (is_strike or is_roar) else 164
        h_x = 22 if (is_strike or vw == "3/4") else (36 if vw == "side" else 0)
        o += _aura_prabha(h_x, -116, h_r, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#c87a24", rays=24, petals=12)

    def cobra_hood(hx, hy, rot_deg, scale_h=1.0, lunge=False, depth_dark=False, view_mode="front", is_center=False):
        c_fill = sc_d if depth_dark else f"url(#{gid}s)"
        ch = ""
        w_f = 1.16 if is_roar else (1.08 if lunge else 1.0)
        if view_mode == "side":
            # Sweeping side-profile flared king-cobra hood with golden scalloped dorsal scales & projecting cobra jaw
            hood_d = (f"M-22 66 C-62 28 -68 -48 -14 -88 C18 -96 42 -62 34 -16 C28 24 14 52 -4 66 Z")
            ch += _lsh(hood_d, 6, 8, 0.24) + P(hood_d, c_fill, 5.2)
            # Ventral ribbed hood flare facing right
            in_d = "M-4 58 C18 24 24 -26 6 -58 C24 -42 32 10 10 56 Z"
            ch += P(in_d, f"url(#{gid}b)", 3.2)
            for ry in (-28, -12, 4, 20, 36):
                ch += L(f"M2 {ry} Q14 {ry + 4} 22 {ry}", belly_d, 2.2, 0.78)
            # Scalloped golden dorsal scales curving along outer hood
            ch += _scalloped_scales_row(-42, 22, -22, -62, n=5, r=8.5, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=-14)
            ch += _sun_rim("M-48 8 C-56 -32 -38 -72 -12 -84", rim_warm, 2.8, 0.80)
            # Sculpted side-profile cobra head & jaw
            head_d = "M-14 -48 C-8 -72 34 -70 50 -48 C56 -38 48 -28 28 -28 L-8 -30 Z"
            ch += P(head_d, sc_m if not depth_dark else sc_d, 4.4)
            # Open fangs & crimson forked tongue
            jaw_drop = 22 if (lunge or is_roar) else 10
            ch += P(f"M10 -30 L48 -28 Q42 {-22 + jaw_drop} 14 {-22 + jaw_drop} Z", "#721c24", 3.0)
            ch += P("M34 -28 L40 -12 L44 -28 Z", "#fff8e6", 2.2)
            t_len = 46 + 14 * ph_v if (lunge or is_roar) else 26
            ch += L(f"M42 -22 Q{42 + t_len * 0.5:.1f} {-20 + 4 * math.sin(t * 14):.1f} {42 + t_len * 0.78:.1f} -18", "#d6322c", 3.6, 0.96)
            ch += L(f"M{42 + t_len * 0.78:.1f} -18 L{42 + t_len:.1f} -26 M{42 + t_len * 0.78:.1f} -18 L{42 + t_len:.1f} -10", "#e84838", 2.8, 0.96)
            # Glowing amber profile eye
            ch += (f'<path d="M12 -48 Q24 -56 36 -48 Q24 -40 12 -48 Z" fill="#fff6d4" stroke="{INK}" stroke-width="2.4"/>'
                   f'<circle cx="26" cy="-48" r="3.8" fill="#e68a22"/><circle cx="27" cy="-48" r="1.8" fill="{INK}"/>')
            # Golden cobra crown + radiant Nagamani jewel
            ch += P("M-4 -64 L2 -80 L12 -72 L22 -80 L24 -64 Z", GL, 2.6) + _nagamani_jewel(11, -66, 5.6 if is_center else 4.6, RED if is_center else "#2f8a5c")
            # Golden neck torque collar
            ch += L("M-18 46 Q4 54 16 44", INK, 9.5, 0.88) + L("M-18 46 Q4 54 16 44", GL, 5.4, 1.0)
        elif view_mode == "3/4":
            # Turned 3/4 flared king-cobra hood with asymmetric canopy, scalloped golden scales & radiant Nagamani
            hood_d = (f"M{-22 * w_f:.1f} 64 C{-64 * w_f:.1f} 24 {-68 * w_f:.1f} -50 -6 -88 "
                      f"C{52 * w_f:.1f} -56 {54 * w_f:.1f} 20 {18 * w_f:.1f} 64 Z")
            ch += _lsh(hood_d, 6, 8, 0.24) + P(hood_d, c_fill, 5.2)
            in_d = f"M{-10 * w_f:.1f} 56 C{-32 * w_f:.1f} 22 {-32 * w_f:.1f} -32 8 -60 C{42 * w_f:.1f} -34 {40 * w_f:.1f} 20 {16 * w_f:.1f} 56 Z"
            ch += P(in_d, f"url(#{gid}b)", 3.4)
            for ry in (-32, -16, 0, 16, 32, 46):
                rw = 26 - abs(ry) * 0.38
                ch += L(f"M{6 - rw * 0.85:.1f} {ry} Q10 {ry + 6} {6 + rw:.1f} {ry}", belly_d, 2.4, 0.74)
            # Scalloped golden scales along the prominent outer-left dorsal hood rim
            ch += _scalloped_scales_row(-44 * w_f, 18, -22 * w_f, -60, n=5, r=8.2, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=-12)
            ch += _sun_rim(f"M{-48 * w_f:.1f} -10 C{-52 * w_f:.1f} -46 -26 -72 -4 -82", rim_warm, 2.8, 0.78)
            ch += L(f"M{-34 * w_f:.1f} -8 Q{-20 * w_f:.1f} -22 {-10 * w_f:.1f} -6 M{34 * w_f:.1f} -8 Q{24 * w_f:.1f} -20 {18 * w_f:.1f} -6", GL, 3.2, 0.88)
            # Turned 3/4 cobra head
            head_d = "M-16 -36 C-18 -66 36 -66 36 -34 C36 -14 24 -2 10 4 C-6 -2 -14 -14 -16 -36 Z"
            ch += P(head_d, sc_m if not depth_dark else sc_d, 4.5)
            if lunge or is_roar:
                jaw_d = "M-6 -12 Q12 -18 28 -12 Q26 16 12 24 Q-4 16 -6 -12 Z"
                ch += P(jaw_d, "#721c24", 3.4)
                ch += P("M0 -10 L4 8 L8 -10 Z", "#fff8e6", 2.2) + P("M22 -10 L18 8 L14 -10 Z", "#fff8e6", 2.2)
                t_len = 48 + 14 * ph_v if lunge else 38 + 10 * ph_v
                t_wig = 5 * math.sin(t * 14 + rot_deg)
                ch += L(f"M12 8 Q{12 + t_wig:.1f} {10 + t_len * 0.5:.1f} {14 + t_wig * 0.6:.1f} {8 + t_len * 0.76:.1f}", "#d6322c", 4.2, 0.96)
                ch += L(f"M{14 + t_wig * 0.6:.1f} {8 + t_len * 0.76:.1f} L{4 + t_wig * 0.6:.1f} {8 + t_len:.1f} "
                        f"M{14 + t_wig * 0.6:.1f} {8 + t_len * 0.76:.1f} L{24 + t_wig * 0.6:.1f} {8 + t_len:.1f}", "#e84838", 3.2, 0.96)
            else:
                ch += P("M2 -6 L5 6 L8 -6 Z", "#fff8e6", 1.8) + P("M18 -6 L15 6 L12 -6 Z", "#fff8e6", 1.8)
                ch += L("M12 2 L14 22 M14 22 L7 30 M14 22 L21 30", "#c8322c", 2.8, 0.92)
            # Both glowing amber eyes (near larger, far foreshortened)
            ch += (f'<path d="M-4 -34 Q6 -42 15 -34 Q6 -28 -4 -34 Z" fill="#fff6d4" stroke="{INK}" stroke-width="2.4"/>'
                   f'<circle cx="6" cy="-34" r="3.6" fill="#e68a22"/><circle cx="7" cy="-34" r="1.6" fill="{INK}"/>'
                   f'<path d="M20 -34 Q27 -40 34 -34 Q27 -28 20 -34 Z" fill="#fff6d4" stroke="{INK}" stroke-width="2.2"/>'
                   f'<circle cx="27" cy="-34" r="3.0" fill="#e68a22"/><circle cx="28" cy="-34" r="1.4" fill="{INK}"/>')
            # Golden cobra crown + radiant Nagamani jewel
            ch += P("M-4 -58 L0 -76 L10 -66 L20 -76 L24 -58 Z", GL, 2.8) + _nagamani_jewel(10, -58, 5.8 if is_center else 4.8, RED if is_center else "#2f8a5c")
            # Golden neck torque collar
            ch += L("M-18 52 Q6 62 22 50", INK, 10.0, 0.88) + L("M-18 52 Q6 62 22 50", GL, 5.8, 1.0)
        else:
            # Elevated Front hood (100% backward compatible + scalloped golden scales & Nagamani)
            hood_d = (f"M{-20 * w_f:.1f} 64 C{-58 * w_f:.1f} 26 {-64 * w_f:.1f} -48 0 -86 "
                      f"C{64 * w_f:.1f} -48 {58 * w_f:.1f} 26 {20 * w_f:.1f} 64 Z")
            ch += _lsh(hood_d, 6, 8, 0.24) + P(hood_d, c_fill, 5.5)
            in_d = f"M{-14 * w_f:.1f} 56 C{-40 * w_f:.1f} 22 {-42 * w_f:.1f} -30 0 -58 C{42 * w_f:.1f} -30 {40 * w_f:.1f} 22 {14 * w_f:.1f} 56 Z"
            ch += P(in_d, f"url(#{gid}b)", 3.5)
            for ry in (-32, -16, 0, 16, 32, 46):
                rw = 28 - abs(ry) * 0.42
                ch += L(f"M{-rw:.1f} {ry} Q0 {ry + 6} {rw:.1f} {ry}", belly_d, 2.5, 0.72)
            ch += _scalloped_scales_row(-42 * w_f, 10, -24 * w_f, -54, n=4, r=7.2, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=-8)
            ch += _scalloped_scales_row(42 * w_f, 10, 24 * w_f, -54, n=4, r=7.2, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=-8)
            ch += _sun_rim(f"M{-46 * w_f:.1f} -12 C{-48 * w_f:.1f} -46 -22 -70 0 -80", rim_warm, 3.0, 0.76)
            ch += L(f"M{-36 * w_f:.1f} -8 Q{-24 * w_f:.1f} -22 {-16 * w_f:.1f} -6 M{36 * w_f:.1f} -8 Q{24 * w_f:.1f} -22 {16 * w_f:.1f} -6", GL, 3.2, 0.85)
            head_d = "M-24 -34 C-28 -64 28 -64 24 -34 C22 -14 14 -2 0 4 C-14 -2 -22 -14 -24 -34 Z"
            ch += P(head_d, sc_m if not depth_dark else sc_d, 4.5)
            if lunge or is_roar:
                jaw_d = "M-16 -12 Q0 -18 16 -12 Q14 16 0 24 Q-14 16 -16 -12 Z"
                ch += P(jaw_d, "#721c24", 3.5)
                ch += P("M-12 -10 L-8 8 L-4 -10 Z", "#fff8e6", 2.2) + P("M12 -10 L8 8 L4 -10 Z", "#fff8e6", 2.2)
                t_len = 52 + 16 * ph_v if lunge else 40 + 10 * ph_v
                t_wiggle = 6 * math.sin(t * 14 + rot_deg)
                ch += L(f"M0 8 Q{t_wiggle:.1f} {10 + t_len * 0.5:.1f} {t_wiggle * 0.6:.1f} {8 + t_len * 0.76:.1f}", "#d6322c", 4.5, 0.96)
                ch += L(f"M{t_wiggle * 0.6:.1f} {8 + t_len * 0.76:.1f} L{t_wiggle * 0.6 - 12:.1f} {8 + t_len:.1f} "
                        f"M{t_wiggle * 0.6:.1f} {8 + t_len * 0.76:.1f} L{t_wiggle * 0.6 + 12:.1f} {8 + t_len:.1f}", "#e84838", 3.5, 0.96)
            else:
                ch += L("M0 2 L0 22 M0 22 L-6 30 M0 22 L6 30", "#c8322c", 2.8, 0.9)
            for sx in (-1, 1):
                ch += (f'<path d="M{sx * 5} -34 Q{sx * 13} -42 {sx * 20} -34 Q{sx * 13} -28 {sx * 5} -34 Z" fill="#fff6d4" stroke="{INK}" stroke-width="2.4"/>'
                       f'<circle cx="{sx * 13}" cy="-34" r="3.4" fill="#e68a22"/><circle cx="{sx * 13}" cy="-34" r="1.6" fill="{INK}"/>')
            ch += P("M-12 -58 L-8 -74 L0 -66 L8 -74 L12 -58 Z", GL, 2.8) + _nagamani_jewel(0, -56, 5.6 if is_center else 4.6, RED if is_center else "#2f8a5c")
            ch += L("M-18 52 Q0 60 18 52", INK, 9.5, 0.88) + L("M-18 52 Q0 60 18 52", GL, 5.5, 1.0)
        return f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({rot_deg:.1f}) scale({scale_h:.2f})">{ch}</g>'

    # Fan all hoods cleanly with staggered height & perspective separation
    hood_specs = []
    for i in range(n_hoods):
        u = 0.0 if n_hoods == 1 else (i / (n_hoods - 1) - 0.5) * 2.0  # -1..1
        dist_c = abs(u)
        if vw == "side":
            hx = 26 + u * 86 + (28 if is_strike else 0)
            hy = -168 + dist_c * 34 - u * 18
            rot = 16 + u * 16 + (12 if is_strike else 0)
            sc_h = 0.98 - dist_c * 0.14
        elif vw == "3/4":
            hx = 18 + u * 124 + (24 * ph_v if is_strike else 0)
            hy = -166 + dist_c * 40 - u * 10
            rot = 10 + u * 22 + (14 if is_strike else 0)
            sc_h = 0.98 - dist_c * 0.15
        elif is_strike:
            hx = 24 + u * 142 + (32 * ph_v if u >= 0 else 10 * ph_v)
            hy = -176 + dist_c * 46 + (34 if u > 0.3 else (14 if u >= 0 else 6))
            rot = 26 + u * 24 + 8 * ph_v
            sc_h = 0.96 - dist_c * 0.16
        elif is_roar:
            hx = u * 150
            hy = -174 + dist_c * 44
            rot = u * 34
            sc_h = 1.02 - dist_c * 0.15
        else:
            hx = u * 124
            hy = -156 + dist_c * 38
            rot = u * 24
            sc_h = 0.96 - dist_c * 0.15
        hood_specs.append((dist_c, u, hx, hy, rot, sc_h))

    # Depth-sort back-to-front cleanly
    if vw == "side":
        hood_specs.sort(key=lambda item: item[1])  # back-left to front-right
    else:
        hood_specs.sort(key=lambda item: (-item[0], item[1]))

    coil_compress = 14 if is_strike else 0
    c_back = f"M-168 {46 + coil_compress} C-198 {-22 + coil_compress} 198 {-22 + coil_compress} 168 {46 + coil_compress} C148 {96 + coil_compress} -148 {96 + coil_compress} -168 {46 + coil_compress} Z"
    o += _lsh(c_back, 6, 9, 0.22) + P(c_back, sc_d, 7)

    for dist_c, u, hx, hy, rot, sc_h in hood_specs:
        sx0 = (-24 + u * 52) if vw == "side" else (u * 62)
        sy0 = 26 + coil_compress
        ctrl_x = (sx0 - 72) if vw == "side" else (sx0 - (62 if is_strike else (-u * 38 if vw == "front" else 28 - u * 24)))
        ctrl_y = (sy0 + hy) * 0.50
        neck_d = f"M{sx0:.1f} {sy0:.1f} Q{ctrl_x:.1f} {ctrl_y:.1f} {hx:.1f} {hy + 32:.1f}"
        o += L(neck_d, INK, 40 * sc_h, 0.95)
        o += L(neck_d, sc_d if dist_c > 0.6 else sc_m, 28 * sc_h, 1.0)
        o += L(neck_d, belly_l, 11 * sc_h, 0.85)
        o += cobra_hood(hx, hy, rot, scale_h=sc_h, lunge=is_strike, depth_dark=(dist_c > 0.65), view_mode=vw, is_center=(dist_c < 0.25))

    # Layered coils with scalloped golden dorsal scales + ornate Kamarbandh clasps + Yajnopavita + Pitambara sash
    for idx, (rx, ry, cy_c, col_c) in enumerate((
        (196, 52, 74 + coil_compress * 0.6, f"url(#{gid}s)"),
        (222, 56, 122, f"url(#{gid}s)"),
    )):
        cd = f"M{-rx} {cy_c:.0f} C{-rx} {cy_c - ry:.0f} {rx} {cy_c - ry:.0f} {rx} {cy_c:.0f} C{rx} {cy_c + ry:.0f} {-rx} {cy_c + ry:.0f} {-rx} {cy_c:.0f} Z"
        o += _lsh(cd, 7, 10, 0.26) + P(cd, col_c, 7.5)
        bd_p = f"M{-rx * 0.88:.0f} {cy_c + 6:.0f} Q0 {cy_c + ry * 0.92:.0f} {rx * 0.88:.0f} {cy_c + 6:.0f} Q0 {cy_c + ry * 0.42:.0f} {-rx * 0.88:.0f} {cy_c + 6:.0f} Z"
        o += P(bd_p, f"url(#{gid}b)", 3.5)
        for k in range(-6, 7):
            bx = k * (rx * 0.12)
            o += L(f"M{bx:.0f} {cy_c + 18:.0f} L{bx:.0f} {cy_c + ry * 0.72:.0f}", belly_d, 2.2, 0.68)
        o += _sun_rim(f"M{-rx * 0.76:.0f} {cy_c - ry * 0.56:.0f} Q0 {cy_c - ry * 0.92:.0f} {rx * 0.76:.0f} {cy_c - ry * 0.56:.0f}", rim_warm, 4.0, 0.76)
        # Scalloped golden scale row along each coil crest
        o += _scalloped_scales_row(-rx * 0.68, cy_c - ry * 0.28, rx * 0.68, cy_c - ry * 0.28, n=9, r=9.2, fill_a="#e8b848", fill_b="#c98e2c", hi="#fff1b8", bend=-8)
        for bx in (-rx * 0.46, rx * 0.46):
            o += L(f"M{bx:.0f} {cy_c - ry * 0.68:.0f} Q{bx + 8:.0f} {cy_c:.0f} {bx:.0f} {cy_c + ry * 0.68:.0f}", INK, 15, 0.85)
            o += L(f"M{bx:.0f} {cy_c - ry * 0.68:.0f} Q{bx + 8:.0f} {cy_c:.0f} {bx:.0f} {cy_c + ry * 0.68:.0f}", GL, 9.5)
            o += gem(bx + 4, cy_c, 5.2, RED if idx == 0 else "#2f8a5c")

    # Sacred Regalia on upper coil: Yajnopavita tucked cleanly beneath Pitambara sash, Kamarbandh clasp & layered necklace
    o += _regalia_yajnopavita(-58, 22, 58, 62, 2, 52)
    o += _regalia_pitambara_pleats(12 if vw != "front" else 0, 58, 54, 42, "#a82a24", "#d64538", view=vw)
    o += _regalia_kamarbandh(12 if vw != "front" else 0, 58, 60, 16, view=vw, gem_col=RED, festoons=True)
    o += _regalia_necklaces(12 if vw != "front" else 0, 18, 50, 20, view=vw, gem_col=RED)

    tail_d = "M-196 146 C-246 138 -258 96 -232 84 C-212 76 -204 98 -220 110 C-230 118 -216 134 -188 134 Z"
    o += P(tail_d, sc_m, 5) + _sun_rim("M-236 122 C-248 106 -242 90 -226 88", rim_warm, 2.4, 0.72)

    if is_strike:
        o += _slash_arcs(212, -162, 306, -54, 246, 68, col_outer="#2e8c78", col_mid="#f2c14e", col_core="#fff7d8", count=3, spread=20, phase=ph_v)
        o += _impact_sparks(278, -46, r=74, n=9, seed=73, col="#fff7dc", col2="#e8942e")
    elif is_roar:
        o += _roar_waves(0, -162, ang_deg=-90.0, r_max=190, col_outer="#2e8c78", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _impact_sparks(0, -176, r=120, n=8, seed=79, col="#fff7dc", col2="#f2c14e")

    gsh = '<ellipse cx="0" cy="182" rx="236" ry="18" fill="#1a1030" opacity=".20"/><ellipse cx="0" cy="182" rx="176" ry="10" fill="#1a1030" opacity=".16"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


def naga(x=540, y=460, s=1, t=0.0, face=1, halo=True, pose="idle", phase=0.5, hoods=5, view="front"):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Multi-hooded emerald-jade forest/Patala Naga (distinct from 7-hood celestial Ananta Shesha)."""
    return shesha(x, y, s=s, t=t, face=face, halo=halo, pose=pose, phase=phase, hoods=hoods, view=view, palette="forest")


# ======================================================================= GARUDA (Track C2)
def garuda(x=540, y=460, s=1, t=0.0, face=1, halo=True, pose="idle", phase=0.5, view="front"):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Garuda (Divine Eagle-King & Vahana of Lord Vishnu): museum-grade 2.5D cut-paper winged mythic being
    with full front, 3/4, and side view parity. Features sculpted hooked golden aquiline beak, fierce glowing
    amber eagle eyes, Urdhva Pundra tilak, Kirita crown with swept feather crest, lush 3-tier crimson-and-gold
    layered wings, muscular golden-ochre torso, layered pearl-and-gold necklaces, Yajnopavita sacred thread,
    ornate Kamarbandh, pleated Pitambara dhoti, golden armlets, bangles & anklets above eagle-taloned feet."""
    pm = _pose_norm(pose)
    vw = _view_norm(view, "front")
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    sk_l, sk_m, sk_d = "#f6cc7e", "#e2a246", "#b87424"
    wg_l, wg_m, wg_d = "#d84836", "#a82a24", "#741c18"
    beak_l, beak_d = "#f5c44c", "#c6881e"
    gid = _uid("gr")
    o = (f'<defs>'
         f'<linearGradient id="{gid}sk" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{sk_l}"/><stop offset="48%" stop-color="{sk_m}"/>'
         f'<stop offset="100%" stop-color="{sk_d}"/></linearGradient>'
         f'<linearGradient id="{gid}wg" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{wg_l}"/><stop offset="58%" stop-color="{wg_m}"/>'
         f'<stop offset="100%" stop-color="{wg_d}"/></linearGradient>'
         f'</defs>')

    if halo:
        o += _aura_prabha(12 if vw != "front" else 0, -118, 166 if (is_strike or is_roar) else 150, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#d96a22", rays=24, petals=12)

    def _garuda_wing(side_sign=-1, near=True, flare_deg=0.0):
        c1, c2, c3 = (wg_l, wg_m, GL) if near else (wg_m, wg_d, GD)
        wq = ""
        # 7 splayed primary flight feathers with golden tips
        for i in range(7):
            ang = -156 + i * 11.5
            lw = 224 - i * 14
            rad = math.radians(ang)
            ex, ey = lw * math.cos(rad), lw * math.sin(rad)
            nx, ny = -math.sin(rad), math.cos(rad)
            mx, my = ex * 0.52, ey * 0.52
            fw = 20 - i * 0.8
            fd = f"M0 0 Q{mx + nx * fw:.0f} {my + ny * fw:.0f} {ex:.0f} {ey:.0f} Q{mx - nx * fw * 0.8:.0f} {my - ny * fw * 0.8:.0f} 0 0 Z"
            wq += P(fd, c2 if i % 2 else c1, 3.8)
            wq += L(f"M0 0 Q{mx:.0f} {my:.0f} {ex * 0.92:.0f} {ey * 0.92:.0f}", c3, 2.2, 0.80)
        # Sculpted wing covert shoulder arch
        arm_d = "M12 6 C-26 -64 -84 -144 -166 -168 C-146 -112 -134 -56 -96 -22 C-58 8 -14 14 12 6 Z"
        wq += _lsh(arm_d, 4, 6, 0.20) + P(arm_d, f"url(#{gid}wg)" if near else wg_d, 5.0)
        # Golden scalloped covert rows
        wq += _scalloped_scales_row(-22, -26, -124, -124, n=5, r=9.5, fill_a=GL, fill_b="#d8962a", hi=GH, bend=-16)
        wq += L("M4 -6 C-36 -68 -88 -134 -156 -158", GL, 5.5, 0.92)
        ox = -38 if side_sign < 0 else 38
        if vw == "side":
            ox = -18 if near else 12
        sx_sc = 1.0 if side_sign < 0 else -1.0
        rot = flare_deg + (10 * math.sin(t * 7) if not is_strike else -16 * ph_v)
        return f'<g transform="translate({ox} -44) scale({sx_sc:.2f} 1) rotate({rot:.1f})">{wq}</g>'

    fig = ""
    # Wings placed cleanly behind torso (far wing first, near wing behind/beside shoulder)
    if vw == "side":
        fig += _garuda_wing(-1, near=False, flare_deg=-18)
        fig += _garuda_wing(-1, near=True, flare_deg=4)
    elif vw == "3/4":
        fig += _garuda_wing(1, near=False, flare_deg=-8)
        fig += _garuda_wing(-1, near=True, flare_deg=6)
    else:
        fig += _garuda_wing(-1, near=True, flare_deg=0)
        fig += _garuda_wing(1, near=True, flare_deg=0)

    # Muscular legs + golden eagle-taloned feet + Nupura anklets
    def _talon_foot(fx, fy, near=True):
        fc = beak_l if near else beak_d
        return (P(f"M{fx - 14} {fy} L{fx + 14} {fy} L{fx + 32} {fy + 14} L{fx + 10} {fy + 12} L{fx + 18} {fy + 22} L{fx - 4} {fy + 14} L{fx - 22} {fy + 16} Z", fc, 3.8)
                + P(f"M{fx + 28} {fy + 12} L{fx + 38} {fy + 18} L{fx + 24} {fy + 16} Z", "#fff7e2", 2.0))

    if vw == "front":
        fig += P("M-32 54 C-56 96 -66 138 -68 180 L-36 182 C-32 142 -24 108 -6 78 Z", sk_d, 5.8) + _talon_foot(-52, 180, False) + _regalia_anklet(-52, 174, 32, 0.96)
        fig += P("M24 54 C52 96 64 138 68 180 L36 182 C32 142 22 108 4 78 Z", sk_m, 6.0) + _talon_foot(52, 180, True) + _regalia_anklet(52, 174, 32, 1.0)
    else:
        fig += P("M-20 54 C-54 96 -74 138 -78 180 L-44 182 C-38 142 -22 108 0 78 Z", sk_d, 5.8) + _talon_foot(-58, 180, False) + _regalia_anklet(-60, 174, 32, 0.96)
        fig += P("M14 54 C44 96 60 138 66 180 L34 182 C28 142 14 108 -4 78 Z", sk_m, 6.0) + _talon_foot(50, 180, True) + _regalia_anklet(50, 174, 32, 1.0)

    # Pleated crimson-gold Pitambara dhoti + Kamarbandh
    fig += _regalia_pitambara_pleats(4 if vw != "front" else 0, 32, 50 if vw == "side" else 58, 76, f"url(#{gid}wg)", "#d84836", view=vw)
    fig += _regalia_kamarbandh(4 if vw != "front" else 0, 32, 50 if vw == "side" else 58, 18, view=vw, gem_col=RED)

    # Heroic humanoid torso
    if vw == "side":
        torso_d = "M-40 -62 C-48 -14 -40 16 -32 34 L42 34 C54 14 60 -16 46 -62 C26 -82 -20 -82 -40 -62 Z"
    elif vw == "3/4":
        torso_d = "M-58 -62 C-66 -12 -52 16 -42 34 L48 34 C60 14 68 -14 60 -62 C38 -84 -36 -84 -58 -62 Z"
    else:
        torso_d = "M-68 -62 C-76 -12 -60 16 -48 34 L48 34 C60 16 76 -12 68 -62 C44 -84 -44 -84 -68 -62 Z"
    fig += _lsh(torso_d, 5, 8, 0.22) + P(torso_d, f"url(#{gid}sk)", 6.5)
    fig += L("M-32 -36 Q0 -18 32 -36" if vw == "front" else "M-20 -36 Q12 -18 42 -32", sk_d, 4.0, 0.58)
    # Sacred Yajnopavita + layered pearl-and-gold necklaces
    fig += _regalia_yajnopavita(-34 if vw == "side" else -46, -62, 38, 26, 4, -18)
    fig += _regalia_necklaces(6 if vw != "front" else 0, -60, 44 if vw == "side" else 50, 26, view=vw, gem_col=RED)

    # Sculpted Garuda Head (front / 3/4 / side) with curved golden aquiline beak, glowing eyes, tilak & Kirita crown
    hd = ""
    if vw == "side":
        # Swept feathered crest plumes behind crown
        hd += P("M-36 -146 C-68 -164 -84 -144 -72 -124 C-56 -134 -44 -130 -30 -124 Z", wg_l, 3.8)
        hd += P("M-32 -134 C-62 -142 -74 -120 -58 -106 C-46 -116 -36 -114 -24 -112 Z", GL, 3.4)
        # Profile cranium
        hd += P("M-36 -124 C-38 -166 28 -168 44 -134 C48 -104 34 -78 4 -76 C-24 -76 -38 -96 -36 -124 Z", f"url(#{gid}sk)", 5.8)
        # Sculpted curved golden aquiline beak projecting cleanly forward-right!
        beak_u = "M34 -134 C68 -136 96 -118 100 -88 C84 -102 64 -100 34 -100 Z"
        beak_l = "M34 -100 L76 -94 Q64 -82 32 -86 Z"
        hd += _lsh(beak_u, 3, 4, 0.16) + P(beak_l, beak_d, 3.2) + P(beak_u, "#f6c94c", 3.6)
        hd += _sun_rim("M42 -128 C68 -128 86 -116 92 -98", "#fff9dc", 2.8, 0.94)
        hd += f'<ellipse cx="52" cy="-118" rx="3.4" ry="2.0" fill="{INK}"/>'
        # Fierce glowing amber eagle eye
        hd += (f'<circle cx="22" cy="-128" r="14" fill="#f2c14e" opacity="0.26" stroke="none"/>'
               f'<path d="M6 -128 Q22 -142 38 -128 Q22 -118 6 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.8"/>'
               f'<circle cx="24" cy="-128" r="6.4" fill="#e68a22" stroke="{INK}" stroke-width="2.0"/>'
               f'<circle cx="25" cy="-128" r="3.0" fill="{INK}"/><circle cx="22" cy="-130" r="1.8" fill="#fffaf0"/>'
               + L("M2 -138 L24 -146 L44 -136", INK, 5.0))
        hd += _regalia_tilak(36, -138, scale=0.80, tilt_deg=-12)
        # Royal Kirita crown
        cr_d = "M-22 -152 L-16 -190 L2 -176 L18 -216 L34 -176 L46 -188 L46 -148 Q12 -160 -22 -152 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_d, GL, 4.4) + _sun_rim("M-14 -184 L2 -172 L18 -208 L34 -172", "#fff9dc", 2.6, 0.9)
        hd += gem(18, -172, 5.8, RED) + gem(-2, -164, 3.8, "#2f8a5c") + gem(36, -162, 3.8, "#2f6fd0")
    elif vw == "3/4":
        hd += P("M-46 -140 C-74 -154 -84 -134 -68 -116 C-54 -126 -42 -124 -32 -120 Z", wg_l, 3.6)
        hd += P("M-42 -128 C-44 -168 38 -170 46 -130 C50 -98 34 -74 4 -72 C-28 -74 -44 -96 -42 -128 Z", f"url(#{gid}sk)", 5.8)
        # Sculpted 3/4 curved golden aquiline beak
        beak_u = "M18 -124 C46 -128 74 -112 80 -88 C64 -98 44 -98 16 -96 Z"
        beak_l = "M18 -96 L56 -92 Q48 -80 18 -84 Z"
        hd += P(beak_l, beak_d, 3.8) + P(beak_u, beak_l, 4.6) + _sun_rim("M26 -120 C48 -122 68 -110 74 -96", "#fff9dc", 2.5, 0.90)
        # Both glowing amber eagle eyes
        hd += (f'<path d="M-8 -128 Q8 -140 22 -128 Q8 -118 -8 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.6"/>'
               f'<circle cx="9" cy="-128" r="5.8" fill="#e68a22" stroke="{INK}" stroke-width="1.8"/><circle cx="10" cy="-128" r="2.8" fill="{INK}"/>'
               + L("M-10 -138 L9 -146 L24 -136", INK, 4.6))
        hd += (f'<path d="M30 -128 Q40 -138 48 -128 Q40 -118 30 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.2"/>'
               f'<circle cx="40" cy="-128" r="4.6" fill="#e68a22"/><circle cx="41" cy="-128" r="2.2" fill="{INK}"/>')
        hd += _regalia_tilak(24, -142, scale=0.84, tilt_deg=6)
        cr_d = "M-32 -154 L-26 -192 L-8 -178 L10 -216 L28 -178 L42 -190 L44 -152 Q6 -162 -32 -154 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_d, GL, 4.4) + gem(10, -174, 5.8, RED) + gem(-12, -166, 3.8, "#2f8a5c") + gem(30, -166, 3.8, "#2f6fd0")
    else:
        hd += P("M-46 -128 C-48 -168 48 -168 46 -128 C50 -96 34 -74 0 -70 C-34 -74 -50 -96 -46 -128 Z", f"url(#{gid}sk)", 5.8)
        for sx in (-1, 1):
            hd += (f'<path d="M{sx * 10} -128 Q{sx * 22} -140 {sx * 36} -128 Q{sx * 22} -118 {sx * 10} -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.6"/>'
                   f'<circle cx="{sx * 23}" cy="-128" r="5.8" fill="#e68a22" stroke="{INK}" stroke-width="1.8"/><circle cx="{sx * 23}" cy="-128" r="2.8" fill="{INK}"/>'
                   + L(f"M{sx * 8} -138 L{sx * 23} -146 L{sx * 38} -136", INK, 4.6))
        hd += P("M-16 -112 Q0 -124 16 -112 L0 -80 Z", beak_l, 4.4) + L("M0 -116 L0 -86", beak_d, 2.5, 0.75)
        hd += _regalia_tilak(0, -144, scale=0.88)
        cr_d = "M-36 -154 L-32 -190 L-16 -176 L0 -214 L16 -176 L32 -190 L36 -154 Q0 -164 -36 -154 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_d, GL, 4.4) + gem(0, -174, 5.8, RED) + gem(-18, -166, 3.8, "#2f8a5c") + gem(18, -166, 3.8, "#2f6fd0")
    fig += hd

    # Heroic arms (in Anjali/noble guard or striking stance) with Keyura armlets & Kankana bangles
    if vw == "side":
        arm_f = (P("M-10 -44 C14 -14 48 2 84 -10 L76 14 C36 26 -2 6 -28 -22 Z", sk_m, 5.8)
                 + _regalia_armlet(-4, -22, 26, 0.98) + _regalia_bangle(66, 2, 76, 0.92)
                 + P("M74 -12 Q96 -14 100 2 Q94 18 74 14 Z", sk_m, 4.2))
        fig += arm_f
    elif vw == "3/4":
        arm_far = P("M44 -46 C76 -22 86 12 72 44 L48 36 C60 12 52 -10 28 -24 Z", sk_d, 5.4) + _regalia_armlet(62, -16, 28, 0.90) + _regalia_bangle(64, 30, 12, 0.86)
        arm_near = P("M-48 -46 C-76 -16 -72 22 -42 48 L-22 34 C-46 14 -48 -8 -28 -26 Z", sk_m, 5.8) + _regalia_armlet(-54, -14, -20, 0.96) + _regalia_bangle(-38, 34, -36, 0.92)
        fig += arm_far + arm_near
    else:
        for sx in (-1, 1):
            fig += (P(f"M{sx * 58} -48 C{sx * 92} -24 {sx * 100} 14 {sx * 82} 50 L{sx * 58} 42 C{sx * 72} 14 {sx * 64} -8 {sx * 42} -24 Z", sk_m, 5.8)
                    + _regalia_armlet(sx * 78, -14, sx * 20, 0.94)
                    + _regalia_bangle(sx * 72, 38, sx * 12, 0.90)
                    + P(f"M{sx * 62} 42 Q{sx * 74} 64 {sx * 86} 48 Z", sk_m, 4.0))

    if is_strike:
        o += f'<g transform="rotate({10.0 + 4.0 * ph_v:.1f} 0 40)">{fig}</g>'
        o += _slash_arcs(104, -108, 212, -12, 148, 108, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff8dc", count=3, spread=20, phase=ph_v)
    elif is_roar:
        o += fig + _roar_waves(88 if vw != "front" else 0, -112, ang_deg=-15.0 if vw != "front" else -90.0, r_max=156, col_outer="#d96820", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
    else:
        o += fig

    gsh = '<ellipse cx="0" cy="196" rx="184" ry="16" fill="#1a1030" opacity=".20"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


# ======================================================================= YAKSHA (Track C2)
def yaksha(x=540, y=460, s=1, t=0.0, face=1, halo=True, pose="idle", phase=0.5, view="front"):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Yaksha (Celestial Forest & Treasure Guardian of Kubera's Court): museum-grade 2.5D cut-paper mythic being
    with full front, 3/4, and side view parity. Features sculpted noble-fierce face with pointed celestial ears,
    heavy golden kundala ear-rings, subtle warm-ivory side fangs, glowing amber eyes, royal Karanda-Kirita crown,
    robust golden-sandalwood build, layered pearl & emerald necklaces, Yajnopavita sacred thread, ornate Udara-bandha
    & Kamarbandh, pleated emerald-gold Pitambara dhoti, golden armlets, bangles, anklets & jeweled golden Gada (mace)."""
    pm = _pose_norm(pose)
    vw = _view_norm(view, "front")
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    sk_l, sk_m, sk_d = "#e8c488", "#cca060", "#9c7238"
    dh_l, dh_m, dh_d = "#3e9c6c", "#2b7852", "#1d543a"
    gid = _uid("yk")
    o = (f'<defs>'
         f'<linearGradient id="{gid}sk" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{sk_l}"/><stop offset="48%" stop-color="{sk_m}"/>'
         f'<stop offset="100%" stop-color="{sk_d}"/></linearGradient>'
         f'<linearGradient id="{gid}dh" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{dh_l}"/><stop offset="60%" stop-color="{dh_m}"/>'
         f'<stop offset="100%" stop-color="{dh_d}"/></linearGradient>'
         f'</defs>')

    if halo:
        o += _aura_prabha(10 if vw != "front" else 0, -118, 152, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#5a9a58", rays=20, petals=10)

    def _golden_gada(gx, gy, rot_deg=-18.0):
        # Museum-grade royal Yaksha Gada: fluted melon-ribbed gilded sphere, lotus-petal collar, emerald-and-ruby equatorial belt, spire finial, diamond-wrapped haft & bell pommel
        gd = (
            # Tapered mahogany-and-gold diamond-wrapped haft seated cleanly at grip (0, 0)
            P("M-7 26 L7 26 L10 -104 L-10 -104 Z", "#6a321e", 4.0)
            + "".join(L(f"M-7 {yy} L7 {yy + 12} M7 {yy} L-7 {yy + 12}", GL, 2.4, 0.92) for yy in (-88, -64, -40, -16, 8))
            + "".join(P(f"M-11 {yy - 4} H11 V{yy + 4} H-11 Z", GL, 2.6) for yy in (-96, -32, 22))
            # Sculpted bell pommel & emerald-gold silk tassel
            + P("M-15 26 Q0 44 15 26 Z", GL, 3.4)
            + L("M0 -98 Q-12 -74 -10 -54 M0 -98 Q12 -74 10 -54 M0 -98 V-50", "#2f8a5c", 3.2, 0.92)
            # Fluted royal melon-ribbed mace head with dual-tone bronze-gold bevel
            + P("M0 -184 Q-44 -168 -44 -136 Q-44 -106 -16 -94 L16 -94 Q44 -106 44 -136 Q44 -168 0 -184 Z", GL, 5.0)
            + '<path d="M0 -182 Q42 -166 42 -136 Q42 -108 15 -95 L0 -95 Z" fill="#a8741e" opacity="0.46"/>'
            # Carved melon fluting grooves & warm-ivory specular ridge highlights
            + "".join(L(f"M0 -182 Q{dx} -136 {dx * .42:.1f} -96", GD, 2.8, 0.86) for dx in (-36, -18, 18, 36))
            + "".join(_sun_rim(f"M-1 -176 Q{dx} -136 {dx * .44:.1f} -100", "#f7e9c6", 2.4, 0.90) for dx in (-32, -14))
            + L("M0 -182 V-96", GD, 2.6, 0.82)
            # Equatorial gem-set gold belt & lotus petal neck collar
            + L("M-42 -136 Q0 -122 42 -136", GD, 4.6, 0.92)
            + _sun_rim("M-38 -140 Q0 -127 38 -140", "#f7e9c6", 2.0, 0.88)
            + "".join(P(f"M{xx - 6} -96 Q{xx} -109 {xx + 6} -96 Z", "#f5de96", 2.0) for xx in (-12, 0, 12))
            # Central faceted emerald + flanking rubies + stepped lotus spire finial
            + gem(0, -134, 7.6, "#2f8a5c")
            + gem(-24, -132, 4.4, RED)
            + gem(24, -132, 4.4, RED)
            + P("M-11 -182 L0 -212 L11 -182 Z", GL, 3.6)
            + _sun_rim("M-4 -185 L-1 -206", "#f7e9c6", 2.0, 0.92)
            + gem(0, -214, 4.0, RED)
        )
        return f'<g transform="translate({gx:.1f} {gy:.1f}) rotate({rot_deg:.1f})">{gd}</g>'

    fig = ""
    # Flowing emerald-gold angavastra scarf behind shoulders
    sc_b = "M-44 -54 C-112 -42 -156 16 -184 82 Q-138 86 -94 34 C-68 6 -48 -18 -34 -34 Z"
    fig += _lsh(sc_b, 5, 7, 0.18) + P(sc_b, dh_m, 4.2) + L("M-46 -46 C-108 -36 -148 20 -174 78", GL, 4.6, 0.90)

    # Sturdy heroic legs + Nupura bell anklets
    if vw == "front":
        fig += (P("M-38 56 C-62 96 -72 138 -74 180 L-38 182 C-34 142 -26 108 -8 78 Z", sk_d, 6.0)
                + P("M-84 176 Q-92 190 -72 196 L-34 192 Q-34 178 -48 176 Z", sk_d, 4.5) + _regalia_anklet(-56, 174, 34, 0.96))
        fig += (P("M28 56 C56 96 68 138 72 180 L36 182 C32 142 22 108 4 78 Z", sk_m, 6.2)
                + P("M34 176 Q58 178 86 188 L80 198 Q46 196 32 186 Z", sk_m, 4.8) + _regalia_anklet(56, 174, 34, 1.0))
    else:
        fig += (P("M-24 56 C-56 96 -74 138 -80 180 L-44 182 C-38 142 -22 108 -2 78 Z", sk_d, 6.0)
                + P("M-88 176 Q-96 190 -76 196 L-38 192 Q-38 178 -54 176 Z", sk_d, 4.5) + _regalia_anklet(-62, 174, 34, 0.96))
        fig += (P("M16 56 C48 96 66 138 70 180 L34 182 C28 142 14 108 -4 78 Z", sk_m, 6.2)
                + P("M32 176 Q56 178 84 188 L78 198 Q44 196 28 186 Z", sk_m, 4.8) + _regalia_anklet(54, 174, 34, 1.0))

    # Pleated emerald-gold Pitambara dhoti + ornate Kamarbandh waist belt
    fig += _regalia_pitambara_pleats(4 if vw != "front" else 0, 34, 56 if vw == "side" else 64, 76, f"url(#{gid}dh)", "#3e9c6c", view=vw)
    fig += _regalia_kamarbandh(4 if vw != "front" else 0, 34, 56 if vw == "side" else 64, 18, view=vw, gem_col="#2f8a5c")

    # Robust noble Yaksha torso with Udara-bandha belly band
    if vw == "side":
        torso_d = "M-48 -62 C-56 -12 -46 18 -38 36 L52 36 C68 14 72 -18 54 -62 C32 -84 -24 -84 -48 -62 Z"
    elif vw == "3/4":
        torso_d = "M-66 -62 C-74 -10 -60 18 -50 36 L56 36 C70 14 78 -14 68 -62 C44 -84 -42 -84 -66 -62 Z"
    else:
        torso_d = "M-76 -62 C-84 -10 -68 18 -56 36 L56 36 C68 18 84 -10 76 -62 C50 -84 -50 -84 -76 -62 Z"
    fig += _lsh(torso_d, 6, 8, 0.22) + P(torso_d, f"url(#{gid}sk)", 6.8)
    # Udara-bandha decorative golden belly band
    ub_w = 50 if vw == "side" else 62
    fig += L(f"M{-ub_w} -2 Q{8 if vw != 'front' else 0} 8 {ub_w} -2", INK, 11.5, 0.85) + L(f"M{-ub_w} -2 Q{8 if vw != 'front' else 0} 8 {ub_w} -2", GL, 6.5, 1.0)
    fig += gem(8 if vw != "front" else 0, 3, 4.8, RED)
    # Sacred Yajnopavita + layered pearl & emerald necklaces
    fig += _regalia_yajnopavita(-38 if vw == "side" else -52, -62, 44, 28, 6, -18)
    fig += _regalia_necklaces(8 if vw != "front" else 0, -60, 48 if vw == "side" else 56, 28, view=vw, gem_col="#2f8a5c", extra_gem=RED)

    # Sculpted Yaksha Head (front / 3/4 / side): pointed celestial ears + heavy gold kundalas + subtle side fangs + Karanda-Kirita crown
    hd = ""
    if vw == "side":
        # Sculpted side-profile head with noble nose, subtle ivory fang & strong jaw
        head_d = ("M-40 -128 C-42 -170 28 -172 46 -138 C56 -126 62 -116 56 -108 "
                  "C60 -98 54 -84 36 -78 C4 -74 -38 -94 -40 -128 Z")
        hd += _lsh(head_d, 4, 6, 0.20) + P(head_d, f"url(#{gid}sk)", 5.8)
        hd += _sun_rim("M-26 -154 Q18 -168 44 -136", "#faecd0", 3.0, 0.80)
        # Pointed celestial ear + heavy golden kundala hoop
        hd += P("M-20 -132 L-46 -146 L-32 -118 Q-22 -116 -16 -124 Z", sk_d, 4.0)
        hd += f'<circle cx="-26" cy="-106" r="10.5" fill="none" stroke="{INK}" stroke-width="6.5"/><circle cx="-26" cy="-106" r="10.5" fill="none" stroke="{GL}" stroke-width="3.8"/>'
        hd += gem(-26, -96, 3.6, "#2f8a5c")
        # Expressive mustache, noble mouth & subtle warm-ivory fang
        hd += L("M30 -96 Q44 -102 56 -96", "#3d2620", 4.5, 0.90)
        hd += L("M30 -88 Q42 -84 52 -88", "#6e2624", 3.4, 0.90)
        hd += P("M44 -90 L48 -78 L52 -88 Z", "#fff8e6", 2.0)
        # Glowing amber profile eye & noble brow
        hd += (f'<path d="M16 -128 Q30 -138 44 -128 Q30 -118 16 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.6"/>'
               f'<circle cx="32" cy="-128" r="5.6" fill="#d97a22" stroke="{INK}" stroke-width="1.8"/><circle cx="33" cy="-128" r="2.6" fill="{INK}"/><circle cx="30" cy="-130" r="1.6" fill="#fffaf0"/>'
               + L("M14 -138 Q30 -146 48 -136", INK, 4.6))
        hd += _regalia_tilak(42, -138, scale=0.84, tilt_deg=-10, style="yaksha")
        # Ornate jeweled Karanda-Kirita crown
        cr_d = "M-32 -150 Q10 -160 48 -148 L44 -176 Q10 -184 -28 -176 Z"
        cr_top = "M-18 -176 L0 -212 L18 -176 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_top, GL, 4.2) + P(cr_d, GL, 4.5) + gem(12, -164, 6.2, "#2f8a5c") + gem(-12, -162, 4.0, RED) + gem(34, -162, 4.0, RED)
    elif vw == "3/4":
        # Pointed celestial ears (near + far) + kundalas
        hd += P("M44 -132 L64 -144 L54 -118 Z", sk_d, 3.6)
        hd += P("M-46 -132 L-72 -146 L-56 -116 Z", sk_d, 4.2)
        hd += f'<circle cx="-54" cy="-104" r="10" fill="none" stroke="{INK}" stroke-width="6"/><circle cx="-54" cy="-104" r="10" fill="none" stroke="{GL}" stroke-width="3.6"/>'
        hd += P("M-48 -128 C-50 -170 46 -170 48 -128 C52 -94 34 -72 4 -70 C-30 -72 -50 -94 -48 -128 Z", f"url(#{gid}sk)", 5.8)
        hd += L("M-6 -96 Q14 -104 34 -96", "#3d2620", 4.6, 0.90)
        hd += L("M-2 -86 Q14 -80 30 -86", "#6e2624", 3.4, 0.90)
        hd += P("M0 -88 L4 -76 L8 -86 Z", "#fff8e6", 2.0) + P("M22 -88 L26 -76 L30 -86 Z", "#fff8e6", 2.0)
        hd += (f'<path d="M-16 -128 Q-2 -138 12 -128 Q-2 -118 -16 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.4"/>'
               f'<circle cx="0" cy="-128" r="5.4" fill="#d97a22" stroke="{INK}" stroke-width="1.8"/><circle cx="1" cy="-128" r="2.6" fill="{INK}"/>'
               f'<path d="M22 -128 Q32 -136 42 -128 Q32 -118 22 -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.2"/>'
               f'<circle cx="33" cy="-128" r="4.5" fill="#d97a22"/><circle cx="34" cy="-128" r="2.2" fill="{INK}"/>'
               + L("M-18 -138 Q-2 -146 14 -138 M20 -138 Q32 -144 44 -136", INK, 4.2))
        hd += _regalia_tilak(16, -142, scale=0.88, style="yaksha")
        cr_d = "M-40 -152 Q6 -162 46 -150 L42 -178 Q6 -186 -36 -178 Z"
        cr_top = "M-20 -178 L4 -214 L26 -178 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_top, GL, 4.2) + P(cr_d, GL, 4.5) + gem(6, -166, 6.4, "#2f8a5c") + gem(-18, -164, 4.0, RED) + gem(28, -164, 4.0, RED)
    else:
        for sx in (-1, 1):
            hd += P(f"M{sx * 48} -132 L{sx * 74} -146 L{sx * 58} -116 Z", sk_d, 4.2)
            hd += f'<circle cx="{sx * 56}" cy="-104" r="10" fill="none" stroke="{INK}" stroke-width="6"/><circle cx="{sx * 56}" cy="-104" r="10" fill="none" stroke="{GL}" stroke-width="3.6"/>'
        hd += P("M-52 -128 C-54 -170 54 -170 52 -128 C56 -94 38 -72 0 -68 C-38 -72 -56 -94 -52 -128 Z", f"url(#{gid}sk)", 5.8)
        hd += L("M-22 -96 Q0 -104 22 -96", "#3d2620", 4.6, 0.90) + L("M-16 -86 Q0 -80 16 -86", "#6e2624", 3.4, 0.90)
        hd += P("M-16 -88 L-12 -76 L-8 -86 Z", "#fff8e6", 2.0) + P("M16 -88 L12 -76 L8 -86 Z", "#fff8e6", 2.0)
        for sx in (-1, 1):
            hd += (f'<path d="M{sx * 10} -128 Q{sx * 24} -138 {sx * 38} -128 Q{sx * 24} -118 {sx * 10} -128 Z" fill="#fff7dc" stroke="{INK}" stroke-width="3.4"/>'
                   f'<circle cx="{sx * 24}" cy="-128" r="5.4" fill="#d97a22" stroke="{INK}" stroke-width="1.8"/><circle cx="{sx * 24}" cy="-128" r="2.6" fill="{INK}"/>'
                   + L(f"M{sx * 8} -138 Q{sx * 24} -146 {sx * 40} -138", INK, 4.4))
        hd += _regalia_tilak(0, -142, scale=0.92, style="yaksha")
        cr_d = "M-44 -152 Q0 -162 44 -152 L40 -178 Q0 -186 -40 -178 Z"
        cr_top = "M-22 -178 L0 -214 L22 -178 Z"
        hd += _lsh(cr_d, 4, 6, 0.22) + P(cr_top, GL, 4.2) + P(cr_d, GL, 4.5) + gem(0, -166, 6.4, "#2f8a5c") + gem(-22, -164, 4.0, RED) + gem(22, -164, 4.0, RED)
    fig += hd

    # Muscular arms + Keyura armlets + Kankana bangles + Golden Gada (mace)
    if vw == "side":
        arm_n = (P("M-12 -42 C18 -14 54 0 92 -10 L84 16 C42 26 2 8 -30 -20 Z", sk_m, 6.0)
                 + _regalia_armlet(-4, -22, 26, 1.0) + _regalia_bangle(72, 2, 78, 0.94)
                 + _golden_gada(90, 4, rot_deg=34 if is_strike else 22)
                 + P("M78 -10 Q98 -12 100 4 Q94 18 76 14 Z", sk_m, 4.2))
        fig += arm_n
    elif vw == "3/4":
        fig += (P("M46 -46 C80 -22 92 14 78 46 L54 38 C64 14 56 -10 30 -24 Z", sk_d, 5.6)
                + _regalia_armlet(66, -16, 26, 0.92) + _regalia_bangle(68, 32, 12, 0.88)
                + _golden_gada(74, 44, rot_deg=18 if is_strike else -16))
        fig += (P("M-52 -46 C-80 -16 -76 22 -46 50 L-26 36 C-50 14 -52 -8 -32 -26 Z", sk_m, 6.0)
                + _regalia_armlet(-58, -14, -20, 0.98) + _regalia_bangle(-42, 36, -34, 0.92))
    else:
        fig += (P("M-64 -48 C-98 -24 -106 16 -88 52 L-62 44 C-76 16 -68 -8 -44 -24 Z", sk_m, 6.0)
                + _regalia_armlet(-84, -14, -22, 0.96) + _regalia_bangle(-76, 40, -14, 0.92))
        fig += (P("M64 -48 C98 -24 106 16 88 52 L62 44 C76 16 68 -8 44 -24 Z", sk_m, 6.0)
                + _regalia_armlet(84, -14, 22, 0.96) + _regalia_bangle(76, 40, 14, 0.92)
                + _golden_gada(82, 48, rot_deg=20 if is_strike else 14))

    if is_strike:
        o += f'<g transform="rotate({9.0 + 4.0 * ph_v:.1f} 0 40)">{fig}</g>'
        o += _slash_arcs(96, -124, 206, -24, 142, 92, col_outer="#d97222", col_mid="#f2c14e", col_core="#fff8dc", count=3, spread=20, phase=ph_v)
    elif is_roar:
        o += fig + _roar_waves(76 if vw != "front" else 0, -112, ang_deg=-15.0 if vw != "front" else -90.0, r_max=150, col_outer="#d97222", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
    else:
        o += fig

    gsh = '<ellipse cx="0" cy="196" rx="184" ry="16" fill="#1a1030" opacity=".20"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'

# ======================================================================= MAKARA
def makara(x=540, y=460, s=1, t=0.0, face=1, halo=False, pose="idle", phase=0.5):
    x, y, s, t, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(t, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Makara (mythic aquatic guardian beast of Varuna & Ganga): museum-grade 2.5D cut-paper creature combining
    armored crocodilian jaws, organic curled elephantine trunk snout, swept golden stag/ram horns, clawed aquatic forelegs,
    spiny dorsal fins, and a lush swirling foliate lotus-scroll tail.
    Supports pose='idle' | 'attack' | 'strike' (snapping jaws lunge with water-spray) | 'roar' (tidal surge roar)."""
    pm = _pose_norm(pose)
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    tl, tm, td, tdd = "#58a4ac", "#3b6e68", "#284e4a", "#1c3835"
    bl_l, bl_d = "#efd28e", "#c49646"
    gid = _uid("mk")
    o = (f'<defs>'
         f'<linearGradient id="{gid}t" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{tl}"/><stop offset="48%" stop-color="{tm}"/>'
         f'<stop offset="100%" stop-color="{td}"/></linearGradient>'
         f'<linearGradient id="{gid}b" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#faf0d4"/><stop offset="60%" stop-color="{bl_l}"/>'
         f'<stop offset="100%" stop-color="{bl_d}"/></linearGradient>'
         f'</defs>')

    if halo:
        o += _aura_prabha(168, -76, 136, c_core="#fff8d4", c_mid="#f0ba42", c_edge="#4c9aa6", rays=18, petals=10)

    body = ""

    body += (P("M82 32 C108 66 132 94 126 122 L102 128 C98 100 80 76 58 48 Z", td, 5.5)
             + P("M100 120 L144 126 L132 138 L94 134 Z", td, 4))

    # Classic Indian temple Makara swirling foliate lotus-scroll tail (kept cleanly above waterline!)
    tail_d = ("M-120 -6 C-184 -42 -244 -16 -248 44 C-250 96 -196 116 -158 84 "
              "C-132 62 -144 26 -174 34 C-192 38 -192 62 -176 66 "
              "C-198 74 -212 44 -194 22 C-174 -2 -132 18 -110 42 Z")
    body += _lsh(tail_d, 6, 9, 0.22) + P(tail_d, f"url(#{gid}t)", 6.5)
    for fd_p, col_f in (
        ("M-208 -18 C-238 -56 -214 -102 -174 -92 C-152 -86 -156 -62 -174 -66 C-188 -70 -190 -46 -172 -26 Z", tm),
        ("M-246 32 C-278 14 -282 -26 -254 -44 C-234 -56 -222 -36 -238 -24 C-248 -16 -238 4 -226 12 Z", tl),
        ("M-182 96 C-208 118 -182 136 -148 124 C-130 118 -136 98 -152 104 Z", td),
    ):
        body += P(fd_p, col_f, 4.5)
    body += L("M-134 6 C-184 -24 -226 -4 -230 44 C-232 78 -192 94 -166 72", GL, 5.5, 0.88)
    body += _sun_rim("M-138 -4 C-186 -34 -232 -12 -236 40", "#b8eaec", 3.0, 0.78)

    # Swept spiny dorsal fins along back
    fin_boost = 1.26 if (is_roar or is_strike) else 1.0
    for i in range(7):
        fx = -108 + i * 32
        fy = -58 - 18 * math.sin(i * 0.45)
        fh = (34 + 14 * math.sin(i * 0.6)) * fin_boost
        body += P(f"M{fx - 14} {fy + 10:.0f} Q{fx - 16} {fy - fh * 0.6:.0f} {fx - 26} {fy - fh:.0f} "
                  f"Q{fx} {fy - fh * 0.48:.0f} {fx + 14} {fy + 10:.0f} Z", "#c84434" if i % 2 == 0 else GL, 3.8)
        body += _sun_rim(f"M{fx - 12} {fy:.0f} Q{fx - 16} {fy - fh * 0.55:.0f} {fx - 23} {fy - fh + 4:.0f}", "#fff2cc", 2.0, 0.75)

    torso_d = ("M-136 16 C-134 -56 -48 -84 44 -76 C108 -70 156 -44 176 -6 "
               "C186 32 156 68 94 74 C22 82 -68 78 -136 44 Z")
    body += _lsh(torso_d, 7, 10, 0.24) + P(torso_d, f"url(#{gid}t)", 7.5)
    belly_d = "M-112 38 C-48 72 48 74 134 52 C112 74 26 84 -54 74 C-92 68 -114 54 -112 38 Z"
    body += P(belly_d, f"url(#{gid}b)", 4)
    for k in range(7):
        bx = -84 + k * 32
        body += L(f"M{bx} 52 L{bx - 6} 72", bl_d, 2.8, 0.75)
    for r_idx in range(2):
        for k in range(6):
            sx = -88 + k * 36 + r_idx * 16
            sy = -36 + r_idx * 30
            body += f'<path d="M{sx} {sy - 10} L{sx + 13} {sy} L{sx} {sy + 10} L{sx - 13} {sy} Z" fill="{tl if r_idx == 0 else td}" stroke="{tdd}" stroke-width="2" opacity="0.65"/>'
    body += _sun_rim("M-114 -34 C-54 -76 48 -78 148 -38", "#b4eaec", 4.2, 0.78)
    body += L("M116 -62 Q156 -8 130 62", INK, 16, 0.85) + L("M116 -62 Q156 -8 130 62", GL, 10) + gem(144, 0, 6.5, RED)

    leg_rot = -24 if is_strike else (-14 if is_roar else 0)
    near_leg = (P("M42 20 C68 58 88 94 74 128 L46 132 C52 98 38 72 16 42 Z", tm, 6)
                + P("M44 122 Q74 120 102 132 L88 144 Q62 142 38 134 Z", tm, 4.5)
                + P("M94 128 L112 126 L102 136 Z M84 134 L100 138 L88 144 Z", "#fff7e2", 2.5)
                + L("M48 112 Q64 118 78 112", GL, 7.5))
    body += f'<g transform="rotate({leg_rot} 42 32)">{near_leg}</g>'

    if is_strike:
        jaw_ang = 26.0 + 18.0 * math.sin(ph_v * math.pi)
        head_rot = -8.0
    elif is_roar:
        jaw_ang = 42.0 + 8.0 * ph_v
        head_rot = -28.0
    else:
        jaw_ang = 10.0
        head_rot = 0.0

    hd = ""
    hd += P("M148 -58 C126 -114 82 -128 56 -96 C82 -106 108 -96 122 -58 Z", "#d6b874", 4.5)
    hd += P("M164 -62 C154 -128 112 -152 78 -118 C108 -124 134 -106 140 -60 Z", "#f4df9e", 5)
    hd += _sun_rim("M154 -72 C144 -122 112 -140 88 -118", "#fffbe4", 2.6, 0.88)
    hd += L("M138 -76 Q152 -82 158 -70 M130 -96 Q142 -102 148 -90", GD, 4.5)

    hd += P(f"M166 -2 L286 {-6 - jaw_ang * 0.45:.0f} Q248 24 274 {28 + jaw_ang * 0.6:.0f} L164 36 Z", "#741c24", 4.5)
    hd += P(f"M184 18 Q224 {12 + jaw_ang * 0.25:.0f} 252 {22 + jaw_ang * 0.35:.0f} Q224 {34 + jaw_ang * 0.35:.0f} 182 28 Z", "#cc4440", 0)

    lj = (P("M162 18 L286 24 Q298 38 278 48 L166 44 Q146 34 162 18 Z", f"url(#{gid}t)", 6)
          + P("M174 34 L274 38 L268 46 L174 42 Z", bl_l, 0)
          + "".join(P(f"M{184 + k * 21} 20 L{191 + k * 21} {4 if k % 2 == 0 else 8} L{198 + k * 21} 21 Z", "#fff7e2", 2.6) for k in range(5)))
    hd += f'<g transform="rotate({jaw_ang * 0.65:.1f} 166 24)">{lj}</g>'

    # Sculpted upper jaw seamlessly flowing into a tapered, fleshy curled elephantine trunk snout!
    uj = ""
    uj_d = ("M136 -54 C168 -74 224 -64 268 -36 C284 -28 308 -42 316 -72 "
            "C322 -96 296 -112 280 -96 C268 -84 282 -68 292 -76 "
            "C294 -80 288 -86 294 -86 C302 -86 300 -68 286 -62 "
            "C298 -32 296 2 272 8 L164 6 C140 -6 132 -32 136 -54 Z")
    uj += _lsh(uj_d, 5, 7, 0.22) + P(uj_d, f"url(#{gid}t)", 6.5)
    uj += _sun_rim("M152 -56 C184 -68 228 -58 268 -34", "#b8eaec", 3.2, 0.8)
    uj += L("M276 -38 Q296 -52 304 -74", "#8cd4d8", 3.0, 0.72)
    uj += "".join(P(f"M{178 + k * 22} 5 L{185 + k * 22} {24 if k % 2 == 0 else 19} L{193 + k * 22} 5 Z", "#fff7e2", 2.8) for k in range(5))
    uj += gem(206, -50, 6.0, RED) + L("M192 -48 Q206 -62 220 -48", GL, 4)
    uj += (f'<path d="M174 -34 Q192 -48 212 -34 Q192 -20 174 -34 Z" fill="#fff6d4" stroke="{INK}" stroke-width="3.8"/>'
           f'<circle cx="195" cy="-34" r="6.8" fill="#e68a22" stroke="{INK}" stroke-width="2"/>'
           f'<circle cx="196" cy="-34" r="3.2" fill="{INK}"/>'
           f'<circle cx="193" cy="-36" r="1.8" fill="#fffaf0"/>'
           + L("M168 -44 L194 -52 L218 -42", INK, 5.2))
    hd += f'<g transform="rotate({-jaw_ang * 0.48:.1f} 166 -8)">{uj}</g>'

    body += f'<g transform="rotate({head_rot:.1f} 144 -10)">{hd}</g>'

    # Layered turquoise & foam-cream curling water waves at waterline (cleanly framing Makara)
    waves = (P("M-246 130 Q-198 102 -152 126 Q-106 100 -60 126 Q-14 100 34 126 Q82 100 130 126 Q178 102 226 126 Q248 140 232 156 L-240 156 Z", "#3e648c", 4.5, 'opacity="0.92"')
             + P("M-212 142 Q-172 118 -132 138 Q-92 116 -48 138 Q-4 116 42 138 Q88 116 136 138 Q182 118 216 138 L210 154 L-214 154 Z", "#52a2ae", 3.2, 'opacity="0.82"')
             + L("M-232 132 Q-196 112 -154 132 Q-108 110 -62 132 Q-16 110 34 132 Q82 110 130 132 Q178 112 220 132", "#f6f3e8", 4.8, 0.94))

    if is_strike:
        o += f'<g transform="translate(-14 -12) rotate({-6.0 - 4.0 * ph_v:.1f} 0 40)">{body}</g>'
        o += waves
        o += _slash_arcs(266, -78, 344, 2, 272, 96, col_outer="#d97222", col_mid="#f2c14e", col_core="#fff7d8", count=3, spread=18, phase=ph_v)
        o += _water_spray(246, 54, ang_deg=-22, spread=114, col_foam="#f7f4e8", col_teal="#4c9aa6", seed=83, phase=ph_v)
        o += _impact_sparks(302, 10, r=70, n=8, seed=89, col="#fff7dc", col2="#f2c14e")
    elif is_roar:
        o += f'<g transform="translate(0 -20) rotate({-14.0 - 4.0 * ph_v:.1f} -40 70)">{body}</g>'
        o += waves
        o += _roar_waves(268, -78, ang_deg=-34, r_max=168, col_outer="#3e648c", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
        o += _water_spray(196, 84, ang_deg=-42, spread=105, col_foam="#f7f4e8", col_teal="#4c9aa6", seed=97, phase=ph_v)
    else:
        o += body + waves

    gsh = '<ellipse cx="0" cy="162" rx="242" ry="16" fill="#1a1030" opacity=".18"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


# ======================================================================= HAMSA
def hamsa(x=540, y=460, s=1, flap=0.0, face=1, halo=True, pose="idle", phase=0.5, t=0.0):
    x, y, s, flap, phase = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(flap, 0.0), _fin(phase, 0.5)
    face = -1 if _fin(face, 1.0) < 0 else 1
    """Brahma's divine gander: anatomically swept layered wings (curved leading arm, 3 scalloped covert tiers with
    cast shadows, gracefully splayed primaries with shafts & barb brushwork), sculpted rounded tail fan, smooth body plumage,
    gold crest crown, pearl-and-ruby necklace, ornate red-gold saddle cloth, webbed feet tucked, luminous lotus halo.
    Supports pose='idle' | 'attack' | 'strike' (diving celestial wing-strike) | 'roar' (wings-flared divine call)."""
    pm = _pose_norm(pose)
    ph_v = _clamp01(phase)
    is_strike = pm in ("attack", "strike")
    is_roar = pm == "roar"

    w, wm, ws, wd = "#fffdf7", "#f2ece0", "#dcd3c0", "#bfb5a0"
    eff_flap = (0.75 + 0.35 * math.sin(ph_v * math.pi)) if is_strike else (0.95 if is_roar else flap)
    fa = 42 * eff_flap
    gid = _uid("hm")
    o = (f'<defs>'
         f'<linearGradient id="{gid}w" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fffdf8"/><stop offset="62%" stop-color="{w}"/>'
         f'<stop offset="100%" stop-color="{ws}"/></linearGradient>'
         f'<linearGradient id="{gid}c" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#cc4444"/><stop offset="100%" stop-color="#8a2222"/></linearGradient>'
         f'</defs>')

    if halo:
        o += _aura_prabha(192, -200, 108 if (is_strike or is_roar) else 96, c_core="#fff9dc", c_mid="#f0ba42", c_edge="#d97a24", rays=16, petals=10)

    def wing(near):
        c1, c2, c3 = (w, wm, ws) if near else (ws, wd, "#a89f8c")
        rot = fa if near else -fa * .72
        ox = 0 if near else 28
        oy = 0 if near else -10
        q = ""
        for i in range(8):
            ang = -172 + i * 9.5
            Lw = 265 - i * 15
            rad = math.radians(ang)
            ex, ey = Lw * math.cos(rad), Lw * math.sin(rad)
            nx, ny = -math.sin(rad), math.cos(rad)
            mx, my = ex * .52, ey * .52
            fw = 24 - i * 0.9
            fd = f"M0 0 Q{mx + nx * fw:.0f} {my + ny * fw:.0f} {ex:.0f} {ey:.0f} Q{mx - nx * fw * .85:.0f} {my - ny * fw * .85:.0f} 0 0 Z"
            q += P(fd, c3 if i % 2 else c2, 4) + L(f"M0 0 Q{mx:.0f} {my:.0f} {ex * .92:.0f} {ey * .92:.0f}", wd, 2, .65)
            if near:
                q += _sun_rim(f"M{ex * .42 + nx * fw * .55:.0f} {ey * .42 + ny * fw * .55:.0f} Q{ex * .72 + nx * fw * .32:.0f} {ey * .72 + ny * fw * .32:.0f} {ex * .95:.0f} {ey * .95:.0f}", "#fffdf8", 2.4, .82)
        arm_d = "M10 4 C-34 -72 -96 -166 -188 -196 C-166 -136 -152 -74 -116 -34 C-74 6 -22 14 10 4 Z"
        q += _lsh(arm_d, 5, 7, .20)
        q += P(arm_d, c1, 5.5)
        f_ink = "#9e9482" if near else "#847a6a"
        for r in range(3):
            cnt = 5 - r
            for k in range(cnt):
                u = (k + 0.35) / max(1, cnt)
                px = -26 - u * (126 - r * 20)
                py = -20 - u * (124 - r * 16) + r * 16
                q += (f'<path d="M{px - 18:.0f} {py - 4:.0f} Q{px - 2:.0f} {py + 22:.0f} {px + 16:.0f} {py + 4:.0f}" '
                      f'fill="{c2 if r % 2 else c1}" stroke="{f_ink}" stroke-width="3.2" stroke-linecap="round"/>')
        q += L("M0 -6 C-46 -78 -104 -152 -176 -184", GL, 6, .88) + _sun_rim("M-6 -10 C-50 -80 -106 -150 -172 -180", "#fffbe4", 3.0, .9)
        return f'<g transform="translate({-18 + ox} {-38 + oy}) rotate({rot:.1f})">{q}</g>'

    body_svg = ""
    body_svg += wing(False)

    for k in range(4):
        ang = -22 + k * 15
        body_svg += (f'<g transform="translate(-162 12) rotate({ang})">'
                     + P("M0 0 Q-56 -22 -104 -4 Q-62 20 0 8 Z", ws if k % 2 else wm, 4)
                     + L("M-8 2 L-88 -2", wd, 2, .65)
                     + _sun_rim("M-18 -6 Q-56 -16 -92 -4", "#fffdf8", 2.0, .72) + '</g>')

    body_d = "M-178 10 C-206 -46 -136 -66 -46 -72 C34 -78 106 -52 134 -18 C156 10 132 54 74 72 C-8 94 -128 82 -178 10 Z"
    body_svg += P(body_d, f"url(#{gid}w)", 8)
    for r in range(3):
        for k in range(7 - r):
            px, py = -132 + k * 32 + r * 14, -18 + r * 22
            body_svg += L(f"M{px - 13} {py} Q{px} {py + 12} {px + 13} {py}", wd, 2.8, .65)
    body_svg += _sun_rim("M-136 -54 Q-20 -74 96 -40", "#fffdf8", 5.5, .85)

    sad_d = "M-92 -62 Q-20 -76 52 -58 L62 16 Q-10 36 -98 14 Z"
    body_svg += _lsh(sad_d, 6, 9, .24)
    body_svg += P(sad_d, f"url(#{gid}c)", 5)
    body_svg += L("M-88 -54 Q-20 -68 48 -52", GL, 7.5) + _sun_rim("M-84 -56 Q-20 -70 44 -54", GH, 2.6, .88)
    body_svg += L("M-94 10 Q-10 30 58 12", GL, 8)
    body_svg += P("M-32 -42 L-12 -58 L8 -42 L-12 -18 Z", GL, 3) + gem(-12, -38, 6, "#2f9e6a")
    body_svg += "".join(
        f'<path d="M{-88 + k * 29} {24 + 5 * math.sin(k):.0f} l-3 9 l6 0 Z" fill="#c83228" stroke="none"/>'
        f'<circle cx="{-88 + k * 29}" cy="{23 + 5 * math.sin(k):.0f}" r="5" fill="{GL}" stroke="{INK}" stroke-width="2"/>'
        for k in range(6)
    )

    body_svg += wing(True)

    if abs(eff_flap) < .25:
        body_svg += (P("M-26 70 Q-34 94 -52 104 Q-36 106 -24 114 Q-14 104 -4 110 Q-6 92 -12 72 Z", "#e88424", 4)
                     + L("M-22 76 L-44 102 M-20 76 L-24 110 M-16 76 L-8 106", "#b85a10", 2.5, .8))

    neck_d = "M96 -34 C156 -64 134 -146 138 -182 C142 -214 184 -226 216 -208 C228 -200 226 -178 206 -174 C188 -178 178 -192 164 -182 C152 -156 172 -114 176 -74 C180 -28 148 2 118 22 Z"
    body_svg += _lsh(neck_d, 6, 8, .18)
    body_svg += P(neck_d, f"url(#{gid}w)", 7.5)
    body_svg += L("M154 -150 Q150 -108 168 -66", ws, 8, .7) + _sun_rim("M142 -184 C144 -138 152 -96 146 -56", "#fffdf8", 4.5, .85)

    if is_roar or is_strike:
        body_svg += (P("M212 -198 Q244 -204 276 -194 Q266 -180 212 -180 Z", "#f08a24", 5)
                     + P("M212 -176 L266 -164 Q256 -156 212 -166 Z", "#d8721c", 4.5)
                     + P("M212 -182 L258 -172 L212 -170 Z", "#9a2a24", 0))
    else:
        body_svg += (P("M212 -198 Q242 -196 274 -182 Q268 -170 212 -170 Z", "#f08a24", 5)
                     + P("M212 -183 L264 -180 L212 -174 Z", "#c86212", 0))
    body_svg += (P("M210 -202 Q220 -208 226 -196 Q216 -192 210 -196 Z", "#2a1d3a", 2.5)
                 + _sun_rim("M222 -193 Q246 -190 266 -183", "#ffd89c", 3.0, .88))

    body_svg += (f'<ellipse cx="192" cy="-196" rx="9" ry="7.5" fill="#fff4e0" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="194" cy="-196" r="5.5" fill="{INK}"/><circle cx="192" cy="-198" r="2.2" fill="#fffaf0"/>'
                 + L("M180 -208 Q194 -215 208 -204", INK, 3.5))

    cr_d = "M166 -214 L168 -242 L180 -228 L192 -252 L204 -228 L214 -240 L216 -212 Q192 -220 166 -214 Z"
    body_svg += _lsh(cr_d, 4, 5, .22)
    body_svg += P(cr_d, GL, 4) + L("M170 -216 Q192 -222 212 -214", GD, 3.5) + _sun_rim("M170 -238 L180 -226 L192 -248", "#fff9dc", 2.4, .88) + gem(192, -228, 4.5, RED)

    body_svg += pearls(curve((134, -120), (160, -88), (174, -120), 9), 4.5)
    body_svg += gem(158, -95, 7, RED) + P("M151 -84 L158 -68 L165 -84 Z", GL, 2.5)

    if is_strike:
        o += f'<g transform="rotate({14.0 + 4.0 * ph_v:.1f} 0 0)">{body_svg}</g>'
        o += _slash_arcs(214, -226, 314, -152, 274, -64, col_outer="#d97a24", col_mid="#f2c14e", col_core="#fff8dc", count=3, spread=18, phase=ph_v)
        o += _impact_sparks(288, -148, r=62, n=7, seed=101, col="#fff7dc", col2="#f2c14e")
    elif is_roar:
        o += f'<g transform="rotate({-8.0:.1f} 0 0)">{body_svg}</g>'
        o += _roar_waves(272, -178, ang_deg=-10.0, r_max=150, col_outer="#d97a24", col_mid="#f2c14e", col_core="#fff7dc", phase=ph_v)
    else:
        o += body_svg

    gsh = '<ellipse cx="-10" cy="140" rx="205" ry="15" fill="#1a1030" opacity=".16"/>'
    o = gsh + sheet(o)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{o}</g>'


# ======================================================================= WEAPONS
def _flame_wrap(L_len, col, t, n=7, amp=26):
    out = ""
    for i in range(n):
        x0 = -L_len * .5 + i * L_len / n
        ph = t * 18 + i * 1.3
        a1 = amp + 10 * math.sin(ph)
        a2 = amp + 10 * math.cos(ph)
        out += P(f"M{x0:.0f} 0 C{x0 - 22:.0f} {-a1:.0f} {x0 - 48:.0f} {-a1 * .9:.0f} {x0 - 76:.0f} {-amp * .45:.0f} Q{x0 - 40:.0f} -5 {x0:.0f} 0 Z", col, 0, 'opacity=".78"')
        out += P(f"M{x0:.0f} 0 C{x0 - 22:.0f} {a2:.0f} {x0 - 48:.0f} {a2 * .9:.0f} {x0 - 76:.0f} {amp * .45:.0f} Q{x0 - 40:.0f} 5 {x0:.0f} 0 Z", col, 0, 'opacity=".65"')
    return out



_MB_AUTO_UID = [0]
def _mb_uid(uid, prefix="mb"):
    if uid is not None and str(uid).strip():
        return str(uid).strip()
    _MB_AUTO_UID[0] += 1
    return f"{prefix}_{_MB_AUTO_UID[0]}"

def _mb_fin(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else default
    except (TypeError, ValueError):
        return default

def brahmastra(x, y, ang, LN=420, t=0.0, uid="bs", pose="idle", phase=0.5):
    t = 0.0 if not (isinstance(t, (int, float)) and math.isfinite(t)) else float(t)
    """Brahma's weapon: engraved golden arrow; head = multi-layered lotus-bud blade with sculpted petals & ruby heart,
    curved lotus-collar shaft bands, curved feathered fletching with barbs, braided solar energy ribbons,
    golden-crimson flame wrap, and luminous multi-layered solar-mandala energy halo.
    Supports optional pose='idle' | 'attack' | 'strike' | 'roar' for amplified Mach-cone solar strike flare."""
    x = _mb_fin(x, 0.0)
    y = _mb_fin(y, 0.0)
    ang = _mb_fin(ang, 0.0)
    t = _mb_fin(t, 0.0)
    uid = _mb_uid(uid, 'bs')
    pm = _pose_norm(pose)
    ph_v = _clamp01(phase)
    hx = LN * .45
    cx_h = LN * .54
    o = (f'<defs>'
         f'<radialGradient id="{uid}"><stop offset="0" stop-color="#fffbe4" stop-opacity=".96"/>'
         f'<stop offset=".38" stop-color="#f5ce66" stop-opacity=".62"/>'
         f'<stop offset=".72" stop-color="#e4802a" stop-opacity=".26"/>'
         f'<stop offset="1" stop-color="#d85820" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="{uid}c"><stop offset="0" stop-color="#fffdf4" stop-opacity=".95"/>'
         f'<stop offset=".45" stop-color="#f7de7e" stop-opacity=".58"/>'
         f'<stop offset="1" stop-color="#e89432" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="{uid}s" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{GH}"/><stop offset="45%" stop-color="{GL}"/><stop offset="100%" stop-color="{GD}"/></linearGradient>'
         f'</defs>')
    o += f'<ellipse cx="{LN * .28:.0f}" cy="0" rx="{LN * .82:.0f}" ry="108" fill="url(#{uid})"/>'
    o += f'<circle cx="{cx_h:.0f}" cy="0" r="136" fill="url(#{uid}c)"/>'

    o += (f'<circle cx="{cx_h:.0f}" cy="0" r="108" fill="none" stroke="#f0c454" stroke-width="4.5" opacity=".72"/>'
          f'<circle cx="{cx_h:.0f}" cy="0" r="94" fill="none" stroke="#fff7d4" stroke-width="2.5" stroke-dasharray="6 9" opacity=".88"/>'
          f'<circle cx="{cx_h:.0f}" cy="0" r="72" fill="none" stroke="#e69436" stroke-width="3.2" opacity=".65"/>')
    for i in range(12):
        a = i * math.pi / 6
        a1, a2 = a - 0.19, a + 0.19
        px1, py1 = cx_h + 76 * math.cos(a1), 76 * math.sin(a1)
        px2, py2 = cx_h + 76 * math.cos(a2), 76 * math.sin(a2)
        tx, ty = cx_h + 100 * math.cos(a), 100 * math.sin(a)
        o += f'<path d="M{px1:.0f} {py1:.0f} Q{tx:.0f} {ty:.0f} {px2:.0f} {py2:.0f}" fill="none" stroke="#f5dc84" stroke-width="3" opacity=".76"/>'
    for i in range(20):
        a = i * math.pi / 10
        r_ray = 148 if i % 2 == 0 else 104
        o += L(f"M{cx_h:.0f} 0 L{cx_h + r_ray * math.cos(a):.0f} {r_ray * math.sin(a):.0f}", "#fff2b0" if i % 2 == 0 else "#f0be4a", 4.5 if i % 2 == 0 else 2.5, .68)

    o += _flame_wrap(LN * .92, "#de5d28", t, 7, 32) + _flame_wrap(LN * .76, "#f2c64c", t + .3, 6, 20)
    rib1 = f"M{-LN * .44:.0f} -22 C{-LN * .22:.0f} -58 {LN * .02:.0f} 48 {LN * .24:.0f} -36 C{LN * .36:.0f} -62 {LN * .48:.0f} -26 {LN * .58:.0f} 0"
    rib2 = f"M{-LN * .44:.0f} 22 C{-LN * .20:.0f} 56 {LN * .04:.0f} -48 {LN * .26:.0f} 34 C{LN * .38:.0f} 60 {LN * .48:.0f} 24 {LN * .58:.0f} 0"
    o += L(rib1, "#e89836", 7.5, .42) + L(rib1, "#fff8d4", 2.8, .85)
    o += L(rib2, "#e89836", 7.5, .42) + L(rib2, "#fff8d4", 2.8, .85)

    o += P(f"M{-LN * .5:.0f} -9 L{LN * .46:.0f} -8 L{LN * .46:.0f} 8 L{-LN * .5:.0f} 9 Z", f"url(#{uid}s)", 5)
    o += L(f"M{-LN * .48:.0f} -3.5 L{LN * .44:.0f} -3.5", "#fffdf4", 3, .82)

    for k in range(5):
        bx = -LN * .35 + k * LN * .17
        o += P(f"M{bx - 10:.0f} -12 Q{bx:.0f} -17 {bx + 10:.0f} -12 Q{bx + 6:.0f} 0 {bx + 10:.0f} 12 Q{bx:.0f} 17 {bx - 10:.0f} 12 Q{bx - 6:.0f} 0 {bx - 10:.0f} -12 Z", GL, 3.5)
        o += f'<path d="M{bx:.0f} -11 Q{bx + 6:.0f} 0 {bx:.0f} 11 Q{bx - 6:.0f} 0 {bx:.0f} -11 Z" fill="#f08fb4" stroke="{INK}" stroke-width="1.8"/>'

    for k, c in enumerate(("#b82c24", "#fff6e0", "#d44234")):
        fx = -LN * .5 + k * 21
        top_f = f"M{fx:.0f} -4 Q{fx - 26:.0f} -36 {fx - 56:.0f} -44 Q{fx - 32:.0f} -44 {fx - 12:.0f} -36 Q{fx + 10:.0f} -20 {fx + 24:.0f} -4 Z"
        bot_f = f"M{fx:.0f} 4 Q{fx - 26:.0f} 36 {fx - 56:.0f} 44 Q{fx - 32:.0f} 44 {fx - 12:.0f} 36 Q{fx + 10:.0f} 20 {fx + 24:.0f} 4 Z"
        o += P(top_f, c, 4) + P(bot_f, c, 4)
        o += L(f"M{fx - 14:.0f} -16 L{fx - 36:.0f} -34 M{fx - 14:.0f} 16 L{fx - 36:.0f} 34", INK, 2, .35)
        o += _sun_rim(f"M{fx - 4:.0f} -9 Q{fx - 24:.0f} -32 {fx - 46:.0f} -40", "#fff4cc", 2.0, .65)
    o += P(f"M{-LN * .5 - 32:.0f} -9 Q{-LN * .5 - 16:.0f} -4 {-LN * .5 - 8:.0f} 0 Q{-LN * .5 - 16:.0f} 4 {-LN * .5 - 32:.0f} 9 Q{-LN * .5 - 22:.0f} 0 {-LN * .5 - 32:.0f} -9 Z", GL, 3.5)

    outer_p = f"M{hx - 4:.0f} -46 C{hx + 34:.0f} -44 {hx + 66:.0f} -28 {hx + 84:.0f} -12 L{hx + 24:.0f} 0 L{hx + 84:.0f} 12 C{hx + 66:.0f} 28 {hx + 34:.0f} 44 {hx - 4:.0f} 46 Q{hx + 14:.0f} 0 {hx - 4:.0f} -46 Z"
    mid_p = f"M{hx - 6:.0f} -32 C{hx + 44:.0f} -34 {hx + 94:.0f} -16 {hx + 128:.0f} 0 C{hx + 94:.0f} 16 {hx + 44:.0f} 34 {hx - 6:.0f} 32 Q{hx + 14:.0f} 0 {hx - 6:.0f} -32 Z"
    in_p = f"M{hx + 12:.0f} -17 C{hx + 52:.0f} -17 {hx + 86:.0f} -8 {hx + 110:.0f} 0 C{hx + 86:.0f} 8 {hx + 52:.0f} 17 {hx + 12:.0f} 17 Q{hx + 24:.0f} 0 {hx + 12:.0f} -17 Z"
    o += _lsh(outer_p, 5, 7, .22) + P(outer_p, "#e09828", 5)
    o += _lsh(mid_p, 4, 6, .20) + P(mid_p, f"url(#{uid}s)", 5.5)
    o += P(in_p, GH, 3)
    o += _sun_rim(f"M{hx + 4:.0f} -26 C{hx + 46:.0f} -26 {hx + 88:.0f} -12 {hx + 118:.0f} -2", "#fffdf4", 3.0, .92)
    o += L(f"M{hx + 6:.0f} 0 L{hx + 120:.0f} 0", GD, 3) + gem(hx + 4, 0, 9.5, RED)

    if pm != "idle":
        o += _roar_waves(hx + 78, 0, ang_deg=0.0, r_max=136, col_outer="#de5d28", col_mid="#f2c14e", col_core="#fff8d4", phase=ph_v)
        o += _impact_sparks(hx + 122, 0, r=68, n=8, seed=111, col="#fff8d4", col2="#e8942e")

    for sx, sy, sr in (
        (cx_h + 112, -46, 8.5), (cx_h + 98, 56, 7.0), (cx_h - 46, -86, 7.5),
        (cx_h - 32, 88, 6.5), (LN * .06, -54, 6.0), (-LN * .22, 48, 5.5),
    ):
        o += _star(sx, sy, sr, "#fff8d4", 0.92)
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.1f})">{sheet(o)}</g>'


def pashupata(x, y, ang, LN=420, t=0.0, uid="pp", pose="idle", phase=0.5):
    t = 0.0 if not (isinstance(t, (int, float)) and math.isfinite(t)) else float(t)
    """Shiva's weapon: ash-silver arrow; head = sculpted Trishula (three sweeping prongs) with crescent moon guard,
    shaft wound by a smooth sinusoidal emerald Naga serpent with iridescent scales and textured Rudraksha bead bands,
    ash-white & ice-blue feathered fletching, blue-white fire, branching lightning, and luminous cosmic energy halo.
    Supports optional pose='idle' | 'attack' | 'strike' | 'roar' for amplified trident lightning shock-cone."""
    x = _mb_fin(x, 0.0)
    y = _mb_fin(y, 0.0)
    ang = _mb_fin(ang, 0.0)
    t = _mb_fin(t, 0.0)
    uid = _mb_uid(uid, 'pp')
    pm = _pose_norm(pose)
    ph_v = _clamp01(phase)
    hx = LN * .45
    cx_h = LN * .54
    o = (f'<defs>'
         f'<radialGradient id="{uid}"><stop offset="0" stop-color="#f4fbff" stop-opacity=".96"/>'
         f'<stop offset=".40" stop-color="#68b6ee" stop-opacity=".60"/>'
         f'<stop offset=".74" stop-color="#3c62d4" stop-opacity=".24"/>'
         f'<stop offset="1" stop-color="#2c3e9e" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="{uid}c"><stop offset="0" stop-color="#f8fcff" stop-opacity=".96"/>'
         f'<stop offset=".45" stop-color="#8cd0f2" stop-opacity=".56"/>'
         f'<stop offset="1" stop-color="#3b6ae0" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="{uid}s" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#f6faff"/><stop offset="50%" stop-color="#a8b4ca"/><stop offset="100%" stop-color="#6a758c"/></linearGradient>'
         f'</defs>')
    o += f'<ellipse cx="{LN * .28:.0f}" cy="0" rx="{LN * .82:.0f}" ry="108" fill="url(#{uid})"/>'
    o += f'<circle cx="{cx_h:.0f}" cy="0" r="136" fill="url(#{uid}c)"/>'

    o += (f'<circle cx="{cx_h:.0f}" cy="0" r="106" fill="none" stroke="#6ec0f0" stroke-width="4.2" opacity=".72"/>'
          f'<circle cx="{cx_h:.0f}" cy="0" r="92" fill="none" stroke="#f0faff" stroke-width="2.5" stroke-dasharray="7 9" opacity=".88"/>'
          f'<circle cx="{cx_h:.0f}" cy="0" r="70" fill="none" stroke="#4680e6" stroke-width="3.2" opacity=".68"/>'
          f'<path d="M{cx_h - 42:.0f} -76 A86 86 0 0 1 {cx_h - 42:.0f} 76" fill="none" stroke="#d8f2ff" stroke-width="5.5" stroke-linecap="round" opacity=".78"/>')

    g = random.Random(int(t * 10) + 7)
    for idx in range(7):
        px = LN * .44 + g.uniform(-95, 75)
        py = 0
        d = f"M{px:.0f} {py}"
        sgn = -1 if idx % 2 == 0 else 1
        bx_mid, by_mid = px, py
        for _j in range(4):
            px += g.uniform(-24, 18)
            py += sgn * g.uniform(14, 28)
            d += f" L{px:.0f} {py:.0f}"
            if _j == 1:
                bx_mid, by_mid = px, py
        o += L(d, "#489ee8", 8.5, .44) + L(d, "#b8e2f8", 4.5, .82) + L(d, "#f8fcff", 2.0, .98)
        d_fork = f"M{bx_mid:.0f} {by_mid:.0f} L{bx_mid + g.uniform(-26, 26):.0f} {by_mid + sgn * g.uniform(12, 24):.0f} L{bx_mid + g.uniform(-38, 38):.0f} {by_mid + sgn * g.uniform(28, 42):.0f}"
        o += L(d_fork, "#74bee8", 4.5, .52) + L(d_fork, "#f8fcff", 1.8, .9)

    o += _flame_wrap(LN * .92, "#3d7fd4", t, 7, 32) + _flame_wrap(LN * .76, "#a8d8f2", t + .3, 6, 20)
    wisp1 = f"M{-LN * .42:.0f} -20 C{-LN * .18:.0f} -54 {LN * .06:.0f} 44 {LN * .28:.0f} -34 C{LN * .40:.0f} -58 {LN * .50:.0f} -22 {cx_h:.0f} 0"
    wisp2 = f"M{-LN * .42:.0f} 20 C{-LN * .16:.0f} 52 {LN * .08:.0f} -44 {LN * .30:.0f} 32 C{LN * .42:.0f} 56 {LN * .50:.0f} 22 {cx_h:.0f} 0"
    o += L(wisp1, "#5ca8ea", 6.5, .42) + L(wisp1, "#eef9ff", 2.4, .85)
    o += L(wisp2, "#5ca8ea", 6.5, .42) + L(wisp2, "#eef9ff", 2.4, .85)

    o += P(f"M{-LN * .5:.0f} -9 L{LN * .46:.0f} -8 L{LN * .46:.0f} 8 L{-LN * .5:.0f} 9 Z", f"url(#{uid}s)", 5)
    o += L(f"M{-LN * .48:.0f} -3.5 L{LN * .44:.0f} -3.5", "#f8fcff", 3, .85)

    for k in range(4):
        bx = -LN * .33 + k * LN * .20
        for j in range(3):
            cx = bx + j * 12
            o += (f'<circle cx="{cx:.0f}" cy="0" r="9.5" fill="#8b3a1e" stroke="{INK}" stroke-width="3"/>'
                  + L(f"M{cx - 4:.0f} -6 Q{cx:.0f} 0 {cx - 4:.0f} 6 M{cx + 4:.0f} -6 Q{cx:.0f} 0 {cx + 4:.0f} 6", "#541e0c", 2, .85)
                  + f'<circle cx="{cx - 3:.0f}" cy="-3" r="2.2" fill="#e8a482" opacity=".72" stroke="none"/>')

    sx0, sx1 = -LN * .36, LN * .34
    waves = 4
    wlen = (sx1 - sx0) / waves
    sd_path = f"M{sx0:.0f} 0"
    for i in range(waves):
        xa = sx0 + i * wlen
        xm = xa + wlen * .5
        xb = xa + wlen
        sd_path += f" Q{xa + wlen * .25:.0f} -26 {xm:.0f} 0 Q{xa + wlen * .75:.0f} 26 {xb:.0f} 0"
    o += L(sd_path, INK, 15) + L(sd_path, "#2f8262", 9) + L(sd_path, "#7ce0b4", 3.2, .82)
    for i in range(waves):
        xa = sx0 + i * wlen
        for dx_f, dy_f in ((0.25, -13), (0.75, 13)):
            o += f'<circle cx="{xa + wlen * dx_f:.0f}" cy="{dy_f}" r="2.4" fill="#c8f2e4" opacity=".82" stroke="none"/>'
    ex = sx1
    tg_ext = 18 if pm != "idle" else 0
    o += (L(f"M{ex + 32:.0f} 0 L{ex + 46 + tg_ext:.0f} -5 M{ex + 38:.0f} 0 L{ex + 46 + tg_ext:.0f} 5", "#e03a3a", 2.8, .95)
          + P(f"M{ex - 2:.0f} -11 Q{ex + 24:.0f} -15 {ex + 34:.0f} 0 Q{ex + 24:.0f} 15 {ex - 2:.0f} 11 Q{ex + 4:.0f} 0 {ex - 2:.0f} -11 Z", "#358f6c", 4)
          + _sun_rim(f"M{ex + 4:.0f} -9 Q{ex + 20:.0f} -11 {ex + 30:.0f} -2", "#a8f2d4", 2.2, .8)
          + f'<circle cx="{ex + 18:.0f}" cy="-4.5" r="3.2" fill="#f2d24d" stroke="{INK}" stroke-width="1.2"/>')

    for k, c in enumerate(("#e8eef8", "#6fa2e0", "#f4f8ff")):
        fx = -LN * .5 + k * 21
        top_f = f"M{fx:.0f} -4 Q{fx - 26:.0f} -36 {fx - 56:.0f} -44 Q{fx - 32:.0f} -44 {fx - 12:.0f} -36 Q{fx + 10:.0f} -20 {fx + 24:.0f} -4 Z"
        bot_f = f"M{fx:.0f} 4 Q{fx - 26:.0f} 36 {fx - 56:.0f} 44 Q{fx - 32:.0f} 44 {fx - 12:.0f} 36 Q{fx + 10:.0f} 20 {fx + 24:.0f} 4 Z"
        o += P(top_f, c, 4) + P(bot_f, c, 4)
        o += L(f"M{fx - 14:.0f} -16 L{fx - 36:.0f} -34 M{fx - 14:.0f} 16 L{fx - 36:.0f} 34", INK, 2, .35)
        o += _sun_rim(f"M{fx - 4:.0f} -9 Q{fx - 24:.0f} -32 {fx - 46:.0f} -40", "#f8fcff", 2.0, .75)

    cres_d = f"M{hx - 10:.0f} -46 Q{hx + 28:.0f} 0 {hx - 10:.0f} 46 Q{hx + 8:.0f} 0 {hx - 10:.0f} -46 Z"
    top_pr = f"M{hx:.0f} -14 Q{hx + 20:.0f} -44 {hx + 66:.0f} -38 Q{hx + 94:.0f} -34 {hx + 102:.0f} -24 Q{hx + 76:.0f} -22 {hx + 52:.0f} -24 Q{hx + 24:.0f} -26 {hx + 12:.0f} -8 Z"
    bot_pr = f"M{hx:.0f} 14 Q{hx + 20:.0f} 44 {hx + 66:.0f} 38 Q{hx + 94:.0f} 34 {hx + 102:.0f} 24 Q{hx + 76:.0f} 22 {hx + 52:.0f} 24 Q{hx + 24:.0f} 26 {hx + 12:.0f} 8 Z"
    mid_pr = f"M{hx:.0f} -11 L{hx + 108:.0f} -14 L{hx + 150:.0f} 0 L{hx + 108:.0f} 14 L{hx:.0f} 11 Z"

    o += _lsh(cres_d, 5, 6, .22) + P(cres_d, "#e2eaf6", 5) + _sun_rim(f"M{hx - 6:.0f} -38 Q{hx + 18:.0f} -4 {hx - 6:.0f} 36", "#f8fcff", 2.4, .85)
    o += P(top_pr, "#e6eef9", 5) + P(bot_pr, "#dce6f4", 5)
    o += _sun_rim(f"M{hx + 10:.0f} -20 Q{hx + 28:.0f} -40 {hx + 88:.0f} -30", "#f8fcff", 2.6, .9)
    o += _lsh(mid_pr, 4, 6, .20) + P(mid_pr, f"url(#{uid}s)", 5.5)
    o += L(f"M{hx + 8:.0f} 0 L{hx + 140:.0f} 0", "#7a92b8", 3) + _sun_rim(f"M{hx + 14:.0f} -6 L{hx + 132:.0f} -3", "#f8fcff", 3.0, .92)
    o += gem(hx, 0, 9.5, "#2f6fd0")

    if pm != "idle":
        o += _roar_waves(hx + 86, 0, ang_deg=0.0, r_max=142, col_outer="#3d7fd4", col_mid="#8cd0f2", col_core="#f8fcff", phase=ph_v)
        o += _impact_sparks(hx + 138, 0, r=72, n=8, seed=121, col="#eef9ff", col2="#6ec0f0")

    for sx, sy, sr in (
        (cx_h + 114, -48, 8.5), (cx_h + 102, 54, 7.2), (cx_h - 48, -88, 7.5),
        (cx_h - 36, 86, 6.5), (LN * .08, -56, 6.0), (-LN * .20, 50, 5.5),
    ):
        o += _star(sx, sy, sr, "#eef9ff", 0.94)
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.1f})">{sheet(o)}</g>'


# ======================================================================= KETAKI
def ketaki_plant(x, y, s=1, glow=0.0, t=0.0, wilt=0.0):
    x, y, s, glow, t, wilt = _fin(x, 540.0), _fin(y, 460.0), _fin(s, 1.0), _fin(glow, 0.0), _fin(t, 0.0), _fin(wilt, 0.0)
    """Ketaki (screwpine) flower: spray of long creamy papery bracts with soft 2.5D cast shadows, sunlit rim highlights
    and curled tips, around a richly textured golden pollen spike (catkin); saw-tooth pandanus leaves at the base,
    drifting fragrance sparkles. wilt 0..1 greys and droops it (for the curse)."""
    cream, crm2, edge = ("#faf2d8", "#f0e2b6", "#d4bf88") if wilt < .5 else ("#d8d0c0", "#c6beb0", "#9e9686")
    lcol, lhi, ldk = ("#5c8a38", "#9ec86a", "#385a20") if wilt < .5 else ("#7a8268", "#9ca48a", "#525846")
    gid = _uid("kt")
    o = ""
    if glow > 0:
        o += (f'<defs><radialGradient id="{gid}g"><stop offset="0" stop-color="#fff9d8" stop-opacity="{.82 * glow:.2f}"/>'
              f'<stop offset=".55" stop-color="#f5df96" stop-opacity="{.35 * glow:.2f}"/>'
              f'<stop offset="1" stop-color="#fff6cc" stop-opacity="0"/></radialGradient></defs>'
              f'<circle cx="0" cy="-165" r="{245 + 10 * math.sin(t * 4):.0f}" fill="url(#{gid}g)"/>')

    for a, ln in ((-62, 215), (58, 205), (-40, 242), (38, 222)):
        rad = math.radians(a)
        tx, ty = ln * math.sin(rad), -ln * math.cos(rad)
        d = f"M-14 0 Q{tx * .32 - 26:.0f} {ty * .55:.0f} {tx:.0f} {ty:.0f} Q{tx * .32 + 28:.0f} {ty * .5:.0f} 16 0 Z"
        o += _lsh(d, 5, 7, .18) + P(d, lcol, 4.5)
        o += L(f"M0 0 Q{tx * .32:.0f} {ty * .52:.0f} {tx * .95:.0f} {ty * .95:.0f}", lhi, 4, .85)
        o += L(f"M-8 0 Q{tx * .3 - 18:.0f} {ty * .54:.0f} {tx * .88:.0f} {ty * .88:.0f}", ldk, 3.5, .5)
        if wilt < .5:
            o += _sun_rim(f"M{-10 if a < 0 else 8} -6 Q{tx * .32 - (16 if a < 0 else -16):.0f} {ty * .52:.0f} {tx * .86:.0f} {ty * .86:.0f}", "#d6f2a6", 2.2, .65)
        for k in range(1, 6):
            u = k / 6.5
            px, py = tx * u * .82 + (-14 if a < 0 else 14) * (1 - u), ty * u * .86
            sgn = -1 if a < 0 else 1
            o += L(f"M{px:.0f} {py:.0f} l{sgn * 8:.0f} -6", ldk, 2.5, .75)

    o += P("M-10 0 Q-12 -58 -6 -112 L6 -112 Q12 -58 10 0 Z", "#729446" if wilt < .5 else "#7c846c", 5)

    droop = 42 * wilt
    for a, ln, c in ((-50, 182, crm2), (48, 178, crm2), (-30, 234, cream), (30, 228, cream), (-11, 258, cream), (12, 248, crm2)):
        a2 = a + (droop if a > 0 else -droop) * .62
        d = (f"M-11 0 Q-34 {-ln * .55:.0f} -6 {-ln + 16:.0f} "
             f"Q4 {-ln - 10:.0f} 17 {-ln + 4:.0f} Q10 {-ln + 30:.0f} 8 {-ln + 30:.0f} "
             f"Q23 {-ln * .5:.0f} 11 0 Z")
        o += (f'<g transform="translate(0 -100) rotate({a2:.1f})">'
              + _lsh(d, 5, 6, .16) + P(d, c, 4)
              + L(f"M0 -6 Q-7 {-ln * .5:.0f} -2 {-ln + 26:.0f}", edge, 3, .9)
              + _sun_rim(f"M-12 -10 Q-28 {-ln * .5:.0f} -8 {-ln + 24:.0f}", "#fffdf8" if wilt < .5 else "#ece8dc", 4.2, .78)
              + L(f"M10 -10 Q18 {-ln * .5:.0f} 12 {-ln + 30:.0f}", edge, 4.5, .5) + '</g>')

    cat_d = "M-15 -100 Q-23 -192 0 -254 Q23 -192 15 -100 Z"
    o += _lsh(cat_d, 5, 6, .20)
    o += P(cat_d, "#f5d466" if wilt < .5 else "#cbbd8a", 5)
    g = random.Random(3)
    pcols = ["#d6a424", "#e8bd3a", "#fff3b0"] if wilt < .5 else ["#9e9472", "#b4aa86", "#dcd4b4"]
    o += "".join(
        f'<circle cx="{g.uniform(-11, 11):.0f}" cy="{-108 - i * 5.2:.0f}" r="{g.uniform(1.8, 3.4):.1f}" fill="{g.choice(pcols)}"/>'
        for i in range(26)
    )
    o += _sun_rim("M-6 -110 Q-12 -182 -2 -238", "#fffbe0" if wilt < .5 else "#e8e2cc", 4.2, .85)

    if wilt < .5:
        for k in range(7):
            u = (t * .3 + k / 7) % 1
            sx = 44 * math.sin(k * 2 + t) + (k - 3.0) * 26
            sy = -255 - 148 * u
            o += _star(sx, sy, 6.5 if k % 2 == 0 else 4.5, "#fff8d8", (1 - u) * .92)

    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})">{sheet(o)}</g>'
