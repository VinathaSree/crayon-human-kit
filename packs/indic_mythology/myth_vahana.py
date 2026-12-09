"""myth_vahana.py (v3.0): mounts (vahanas) of the goddesses and devas as richly layered 2.5D cut-paper side views
facing right: ground at y=0, centred x=0.
mount(name) -> Mount object usable in scene() like a Figure (place(x, y, scale)); `seat_point(name)` gives where the rider's hips sit (local coords).
Lion (Chandika/Durga, Narasimhi), Hamsa swan (Brahmani), Nandi bull (Maheshvari), Peacock (Kaumari),
Garuda (Vaishnavi), Mahisha buffalo (Varahi), Airavata elephant (Aindri), plus Ram, Gazelle, Antelope, Makara, Ratha, Pushpaka."""
import sys, os, math, re
from crayon_human import scene, GOLD, GOLD_D, RED, _q
from myth_gods import mix
import myth_shakti as sh
import birdseye_projection_core as bpc

INK = "#2a1d3a"
_n = [0]

def _nid(p="vh"):
    _n[0] += 1
    return f"{p}{_n[0]}"

def _safe_num(val, default=0.0):
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    return v if math.isfinite(v) else float(default)

def _safe_scale(val, default=1.0):
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    return v if (math.isfinite(v) and v > 0.0) else float(default)

def _is_three_quarter(view):
    v = str(view or "side").lower().strip().replace("-", "_")
    return v in ("three_quarter", "three_quarters", "3/4", "3q", "3_4")

def _apply_view_3q(svg_body, seat, view="side", sx=0.86, sy=1.02, skew=-4.2):
    """Apply subtle 2.5D three-quarter perspective foreshortening & depth differentiation while preserving y=0 ground contact."""
    if not _is_three_quarter(view):
        return svg_body, seat
    tf = f"scale({sx:.2f} {sy:.2f}) skewX({skew:.1f})"
    return f'<g data-view="three_quarter" transform="{tf}">{svg_body}</g>', (round(seat[0] * sx, 1), round(seat[1] * sy, 1))

def _lsh(d, dx=7, dy=9, op=0.22):
    """soft 2.5D cut-paper cast shadow beneath an overlapping sheet (fast, zero filter-clipping artifacts)"""
    if isinstance(d, (list, tuple)):
        return "".join(f'<path d="{s}" fill="#1a1030" stroke="none" opacity="{op}" transform="translate({dx} {dy})"/>' for s in d)
    return f'<path d="{d}" fill="#1a1030" stroke="none" opacity="{op}" transform="translate({dx} {dy})"/>'

def _sun_rim(d, col="#fff8dc", w=4.5, op=0.72):
    """delicate sunlit top-left 2.5D cut-paper rim highlight"""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'

def _tassel(x, y, col="#c83228", gd=GOLD, L=24):
    """ornate gold-capped silk tassel"""
    return (f'<path d="M{x:.0f} {y:.0f} v{L * .42:.0f}" stroke="{gd}" stroke-width="3.8"/>'
            f'<path d="M{x - 5.5:.0f} {y + L * .52:.0f} Q{x - 7:.0f} {y + L:.0f} {x:.0f} {y + L + 3:.0f} '
            f'Q{x + 7:.0f} {y + L:.0f} {x + 5.5:.0f} {y + L * .52:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M{x - 1.5:.0f} {y + L * .58:.0f} v{L * .38:.0f} M{x + 2:.0f} {y + L * .58:.0f} v{L * .34:.0f}" stroke="{mix(col, "#faf2dc", .4)}" stroke-width="1.4" opacity=".75"/>'
            f'<circle cx="{x:.0f}" cy="{y + L * .45:.0f}" r="5.2" fill="{gd}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{x - 1.5:.0f}" cy="{y + L * .45 - 1.5:.0f}" r="1.6" fill="#fff5c8" stroke="none"/>')


def _sanitize_prim_hex(val, default="#c88a3a"):
    if val is None or not isinstance(val, str):
        return default
    s = val.strip()
    if any(c in s for c in ('"', "'", "<", ">", "&", ";", " ")):
        return default
    import re as _re
    m = _re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if not m:
        return default
    hx = m.group(1)
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    import colorsys as _cs
    h, sat, v = _cs.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    if v < 0.08:
        return "#2a1d14"
    if v > 0.99 and sat < 0.02:
        return "#faf2dc"
    if sat > 0.92 and v > 0.95:
        sat, v = 0.76, 0.88
    if 175.0 <= h_deg <= 205.0 and sat > 0.55:
        h_deg, sat = 212.0, min(sat, 0.48)
    rr, gg, bb = _cs.hsv_to_rgb(h_deg / 360.0, sat, v)
    return f"#{int(round(rr * 255)):02x}{int(round(gg * 255)):02x}{int(round(bb * 255)):02x}"

def part(d, col, box, shade=.28, light=.35):
    col = _sanitize_prim_hex(col)
    """cut-paper piece: base sheet, soft top-left lit rim sheet, smooth vertical gradient bottom shade (no harsh rect band)"""
    cid = _nid("vh")
    gid = _nid("vg")
    x0, y0, x1, y1 = box
    dk = mix(col, "#1a1030", .52)
    lt = mix(col, "#faf2dc", .48)
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{dk}" stop-opacity="0"/>'
            f'<stop offset="56%" stop-color="{dk}" stop-opacity="0"/>'
            f'<stop offset="100%" stop-color="{dk}" stop-opacity="{min(0.85, shade * 1.35):.2f}"/>'
            f'</linearGradient></defs>'
            f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
            f'<path d="{d}" fill="{col}" stroke-width="8"/>'
            f'<g clip-path="url(#{cid})" stroke="none">'
            f'<path d="{d}" fill="{lt}" opacity="{light:.2f}" transform="translate(-8 -10)"/>'
            f'<rect x="{x0 - 20:.0f}" y="{y0 - 20:.0f}" width="{x1 - x0 + 40:.0f}" height="{y1 - y0 + 40:.0f}" fill="url(#{gid})"/>'
            f'</g>')

def circ(x, y, r, col):
    col = _sanitize_prim_hex(col)
    return part(f"M{x - r} {y} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z", col, (x - r, y - r, x + r, y + r))

EYES = dict(  # kind: (iris, iris_glow, pupil shape, sclera visible, lashes, brow)
    round=("#9a6228", "#e8b44c", "round", True, False, True),
    lion=("#d88c24", "#f5cf64", "round", True, False, True),
    bird=("#e8a21e", "#f6d468", "round", False, False, True),
    swan=("#3a243e", "#8a6882", "round", False, False, False),
    bull=("#6a3e1c", "#cf9240", "round", True, True, True),
    ele=("#643c1e", "#c88a3a", "round", True, True, True),
    ram=("#d9a030", "#f4d26a", "hslit", True, False, True),
    deer=("#4e2c18", "#b47840", "round", True, True, True),
    reptile=("#d8a828", "#f4dc74", "vslit", False, False, True),
    buffalo=("#52321c", "#b87a36", "round", True, True, True),
    horse=("#5c3418", "#c88638", "round", True, True, True),
    owl=("#e8a21e", "#f6d468", "round", False, False, True),
    boar=("#b86a1e", "#e8a846", "round", True, False, True),
    tortoise=("#9e8428", "#d8be56", "round", True, False, True),
)

def _v_fin(v, default=0.0, lo=None, hi=None):
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(fv):
        return float(default)
    if lo is not None and fv < lo:
        fv = float(lo)
    if hi is not None and fv > hi:
        fv = float(hi)
    return fv

def eye(x, y, r=7, kind="round", expr="noble"):
    """lifelike sculpted animal eye: warm-ivory sclera, upper lid cast shadow, sculpted warm-ink eyelids,
    amber/sepia iris with warm lower crescent glow, dark pupil, dual #faf2dc specular glints, lashes & expressive brow ridge"""
    x, y, r = _v_fin(x, 0.0), _v_fin(y, 0.0), _v_fin(r, 7.0, lo=1.0)
    ir, ir_hi, pu, sc, la, br = EYES.get(kind, EYES["round"])
    bg = "#f7eed6" if sc else mix(ir, "#221638", .52)
    lid_sh = mix(bg, "#4a3248", .38)
    ir_dk = mix(ir, "#1e1018", .48)
    lidded = kind in ("ele", "bull") or expr == "gentle"
    # Soft warm orbital socket shadow behind eye for lifelike anatomical inset
    top_arch = r * (1.14 if lidded else 1.32)
    o = (f'<ellipse cx="{x:.1f}" cy="{y + r * .04:.1f}" rx="{r * 1.78:.1f}" ry="{r * 1.24:.1f}" '
         f'fill="#3a2434" stroke="none" opacity=".18"/>')
    # Outer almond eye opening
    almond = (f"M{x - r * 1.58:.1f} {y + r * .14:.1f} Q{x:.1f} {y - top_arch:.1f} {x + r * 1.58:.1f} {y + r * .14:.1f} "
              f"Q{x:.1f} {y + r * 1.08:.1f} {x - r * 1.58:.1f} {y + r * .14:.1f} Z")
    o += f'<path d="{almond}" fill="{bg}" stroke="{INK}" stroke-width="{max(2.6, r * .46):.1f}"/>'
    # Soft upper-lid shadow cast onto sclera & top of iris for 2.5D depth
    lid_drop = r * (0.34 if lidded else 0.56)
    o += (f'<path d="M{x - r * 1.48:.1f} {y + r * .04:.1f} Q{x:.1f} {y - top_arch * .92:.1f} {x + r * 1.48:.1f} {y + r * .04:.1f} '
          f'Q{x:.1f} {y - lid_drop:.1f} {x - r * 1.48:.1f} {y + r * .04:.1f} Z" fill="{lid_sh}" stroke="none" opacity="{.66 if lidded else .56:.2f}"/>')
    # Sculpted amber/sepia iris with dark limbal ring, inner depth halo, radial sheen & warm lower crescent
    ix, iy = x + r * .12, y + r * .06
    ir_mid = mix(ir, ir_hi, .35)
    o += f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r * .92:.1f}" fill="{ir}" stroke="{ir_dk}" stroke-width="{max(1.8, r * .30):.1f}"/>'
    o += f'<circle cx="{ix:.1f}" cy="{iy + r * .06:.1f}" r="{r * .72:.1f}" fill="{ir_mid}" stroke="none" opacity=".52"/>'
    if kind in ("lion", "bird", "owl"):
        # Radiant warm-amber inner halo ring for lion, Garuda & owl eyes
        o += f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{r * .70:.1f}" fill="none" stroke="{ir_hi}" stroke-width="{max(1.7, r * .25):.1f}" opacity=".78"/>'
    o += f'<path d="M{ix - r * .62:.1f} {iy + r * .20:.1f} A{r * .68:.1f} {r * .68:.1f} 0 0 0 {ix + r * .62:.1f} {iy + r * .20:.1f}" fill="none" stroke="{ir_hi}" stroke-width="{max(2.1, r * .34):.1f}" opacity=".94" stroke-linecap="round"/>'
    # Species pupil (warm deep ink, never pure black)
    rx, ry = {"round": (r * .43, r * .43), "hslit": (r * .74, r * .18), "vslit": (r * .17, r * .76)}[pu]
    o += f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#1a1026" stroke="none"/>'
    # Crisp twin warm-ivory (#faf2dc) specular catchlights: primary teardrop-oval + secondary pinpoint
    o += f'<ellipse cx="{ix - r * .34:.1f}" cy="{iy - r * .34:.1f}" rx="{max(2.1, r * .33):.1f}" ry="{max(1.7, r * .26):.1f}" fill="#faf2dc" stroke="none" transform="rotate(-24 {ix - r * .34:.1f} {iy - r * .34:.1f})"/>'
    o += f'<circle cx="{ix + r * .34:.1f}" cy="{iy + r * .28:.1f}" r="{max(1.3, r * .18):.1f}" fill="#faf2dc" opacity=".92" stroke="none"/>'
    if kind in ("lion", "bird", "owl"):
        o += f'<circle cx="{ix + r * .28:.1f}" cy="{iy - r * .28:.1f}" r="{max(1.1, r * .13):.1f}" fill="#f7e4a4" opacity=".88" stroke="none"/>'
    # Delicate warm-ivory lower-lid bounce highlight & inner canthus accent
    o += f'<path d="M{x - r * .92:.1f} {y + r * .88:.1f} Q{x:.1f} {y + r * 1.18:.1f} {x + r * .92:.1f} {y + r * .88:.1f}" fill="none" stroke="#f7edd2" stroke-width="{max(1.3, r * .18):.1f}" opacity=".58" stroke-linecap="round"/>'
    # Sculpted warm-ink upper eyelid fold + delicate lower lid rim (deeper expressive hood for lidded eyes)
    o += f'<path d="M{x - r * 1.66:.1f} {y + r * .16:.1f} Q{x:.1f} {y - top_arch - r * .05:.1f} {x + r * 1.66:.1f} {y + r * .16:.1f}" fill="none" stroke="{INK}" stroke-width="{max(3.6, r * .68):.1f}" stroke-linecap="round"/>'
    if lidded:
        o += f'<path d="M{x - r * 1.48:.1f} {y - r * .38:.1f} Q{x:.1f} {y - top_arch - r * .44:.1f} {x + r * 1.48:.1f} {y - r * .38:.1f}" fill="none" stroke="{INK}" stroke-width="{max(2.2, r * .32):.1f}" opacity=".74" stroke-linecap="round"/>'
        o += f'<path d="M{x - r * 1.18:.1f} {y - r * .58:.1f} Q{x:.1f} {y - top_arch - r * .24:.1f} {x + r * 1.18:.1f} {y - r * .58:.1f}" fill="none" stroke="#faf2dc" stroke-width="{max(1.5, r * .20):.1f}" opacity=".62" stroke-linecap="round"/>'
    else:
        o += f'<path d="M{x - r * 1.34:.1f} {y - r * .46:.1f} Q{x:.1f} {y - r * 1.54:.1f} {x + r * 1.34:.1f} {y - r * .46:.1f}" fill="none" stroke="{INK}" stroke-width="{max(1.8, r * .26):.1f}" opacity=".60" stroke-linecap="round"/>'
    o += f'<path d="M{x - r * 1.24:.1f} {y + r * .44:.1f} Q{x:.1f} {y + r * 1.14:.1f} {x + r * 1.24:.1f} {y + r * .44:.1f}" fill="none" stroke="{INK}" stroke-width="{max(1.7, r * .25):.1f}" opacity=".66" stroke-linecap="round"/>'
    if la:
        o += "".join(
            f'<path d="M{x + r * dx:.1f} {y - r * (.76 - .10 * abs(dx)):.1f} q{r * lx * .5:.1f} {-r * .44:.1f} {r * lx:.1f} {-r * .68:.1f}" stroke="{INK}" stroke-width="{max(1.9, r * .26):.1f}" stroke-linecap="round" fill="none"/>'
            for dx, lx in ((-.95, -.40), (-.28, -.12), (.42, .16), (1.05, .44))
        )
    if br:
        if expr == "fierce":
            o += f'<path d="M{x - r * 1.76:.1f} {y - r * 1.72:.1f} Q{x:.1f} {y - r * 1.46:.1f} {x + r * 1.80:.1f} {y - r * .88:.1f}" fill="none" stroke="{INK}" stroke-width="{max(2.8, r * .46):.1f}" stroke-linecap="round" opacity=".82"/>'
        elif expr == "gentle":
            o += f'<path d="M{x - r * 1.68:.1f} {y - r * 1.26:.1f} Q{x:.1f} {y - r * 1.98:.1f} {x + r * 1.72:.1f} {y - r * 1.24:.1f}" fill="none" stroke="{INK}" stroke-width="{max(2.2, r * .36):.1f}" stroke-linecap="round" opacity=".68"/>'
        else:
            o += f'<path d="M{x - r * 1.72:.1f} {y - r * 1.42:.1f} Q{x:.1f} {y - r * 2.18:.1f} {x + r * 1.82:.1f} {y - r * 1.18:.1f}" fill="none" stroke="{INK}" stroke-width="{max(2.4, r * .40):.1f}" stroke-linecap="round" opacity=".72"/>'
    return o

def cloth(x0, y0, x1, y1, col, gd=GOLD):
    col = _sanitize_prim_hex(col, "#9e3028")
    gd = _sanitize_prim_hex(gd, GOLD)
    """ornate 2.5D royal caparison / saddle cloth: cast shadow onto flank, cushioned top bolster, brocade medallion,
    double gold border, gem-set scalloped hem and delicate gold tassels"""
    mx = (x0 + x1) / 2
    my = (y0 + y1) / 2
    w = x1 - x0
    h = y1 - y0
    d = f"M{x0} {y0} Q{mx:.0f} {y0 - 22} {x1} {y0} L{x1 + 10} {y1} Q{mx:.0f} {y1 + 22} {x0 - 10} {y1} Z"
    hi_gd = "#fff1b8"
    o = _lsh(d, 7, 10, .26)
    o += part(d, col, (x0 - 12, y0 - 24, x1 + 12, y1 + 24), shade=.32, light=.28)
    # Cushioned top saddle bolster for rider integration
    o += f'<path d="M{x0 + 6} {y0 - 2} Q{mx:.0f} {y0 - 22} {x1 - 6} {y0 - 2}" fill="none" stroke="{gd}" stroke-width="11" stroke-linecap="round"/>'
    o += f'<path d="M{x0 + 10} {y0 - 4} Q{mx:.0f} {y0 - 20} {x1 - 10} {y0 - 4}" fill="none" stroke="{hi_gd}" stroke-width="3.5" opacity=".75" stroke-linecap="round"/>'
    # Central brocade diamond medallion
    if h >= 72 and w >= 120:
        rx, ry = min(32, w * .22), min(26, h * .24)
        o += (f'<path d="M{mx - rx:.0f} {my:.0f} L{mx:.0f} {my - ry:.0f} L{mx + rx:.0f} {my:.0f} L{mx:.0f} {my + ry:.0f} Z" fill="{gd}" stroke="{INK}" stroke-width="3.5"/>'
              f'<path d="M{mx - rx * .62:.0f} {my:.0f} L{mx:.0f} {my - ry * .62:.0f} L{mx + rx * .62:.0f} {my:.0f} L{mx:.0f} {my + ry * .62:.0f} Z" fill="{mix(col, "#faf2dc", .22)}" stroke="{INK}" stroke-width="2"/>'
              f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="5.5" fill="{hi_gd}" stroke="{INK}" stroke-width="2"/>')
    # Double gold hem trim + lotus triangles + jewel dots
    o += f'<path d="M{x0 - 7} {y1 - 8} Q{mx:.0f} {y1 + 13} {x1 + 7} {y1 - 8}" fill="none" stroke="{gd}" stroke-width="9"/>'
    o += f'<path d="M{x0 - 5} {y1 - 19} Q{mx:.0f} {y1 + 2} {x1 + 5} {y1 - 19}" fill="none" stroke="{hi_gd}" stroke-width="3" opacity=".8"/>'
    n_tri = 5
    for i in range(n_tri):
        tx = x0 + 16 + i * (w - 32) / max(1, n_tri - 1)
        ty_off = 10 * math.sin(i / max(1, n_tri - 1) * math.pi)
        o += f'<path d="M{tx - 7:.0f} {y1 - 16 + ty_off:.0f} l7 -13 l7 13 z" fill="{gd}" stroke="{INK}" stroke-width="2.5"/>'
        jcol = ["#2f9e6a", "#e84a3c", "#3a84e0"][i % 3]
        o += f'<circle cx="{tx:.0f}" cy="{y1 - 4 + ty_off:.0f}" r="3.8" fill="{jcol}" stroke="{INK}" stroke-width="1.8"/><circle cx="{tx - 1.2:.0f}" cy="{y1 - 5.2 + ty_off:.0f}" r="1.2" fill="#faf2dc" stroke="none"/>'
    if h >= 72 and w >= 120:
        for fx_c, fy_c in ((x0 + 18, y0 + 20), (x1 - 18, y0 + 20), (x0 + 16, y1 - 34), (x1 - 16, y1 - 34)):
            o += f'<circle cx="{fx_c:.0f}" cy="{fy_c:.0f}" r="3.2" fill="{gd}" stroke="{INK}" stroke-width="1.5"/>'
    return o

def bulge(cx, cy, rx, ry, col, rot=0):
    col = _sanitize_prim_hex(col)
    """muscle mass (shoulder / haunch): inner contour arc + soft highlight, kept inside silhouette"""
    rx, ry = rx * .8, ry * .72
    return (f'<path d="M{cx - rx:.0f} {cy + ry * .5:.0f} A{rx:.0f} {ry:.0f} 0 0 1 {cx + rx * .7:.0f} {cy - ry * .75:.0f}" fill="none" stroke="{mix(col, "#2c1d12", .4)}" stroke-width="5" opacity=".55"/>'
            f'<path d="M{cx - rx * .6:.0f} {cy - ry * .2:.0f} A{rx * .7:.0f} {ry * .7:.0f} 0 0 1 {cx + rx * .2:.0f} {cy - ry * .7:.0f}" fill="none" stroke="{mix(col, "#faf2dc", .5)}" stroke-width="9" opacity=".5" stroke-linecap="round"/>')

def tube(pts, ws):
    """smooth tapered limb outline through joint points with a width at each joint (cut-paper limb)"""
    L, R = [], []
    for i, ((x, y), w) in enumerate(zip(pts, ws)):
        x0, y0 = pts[max(i - 1, 0)]; x1, y1 = pts[min(i + 1, len(pts) - 1)]
        dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n, dx / n
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    def side(P):
        d = ""
        for i in range(1, len(P)):
            mx, my = (P[i - 1][0] + P[i][0]) / 2, (P[i - 1][1] + P[i][1]) / 2
            d += f" Q{P[i - 1][0]:.0f} {P[i - 1][1]:.0f} {mx:.0f} {my:.0f}" if i > 1 else f" L{mx:.0f} {my:.0f}"
        return d + f" L{P[-1][0]:.0f} {P[-1][1]:.0f}"
    return f"M{L[0][0]:.0f} {L[0][1]:.0f}" + side(L) + f" L{R[-1][0]:.0f} {R[-1][1]:.0f}" + side(R[::-1]) + " Z"

def blg(x, col, w=1.0, top=-170, toe="#6a5a3a", webbed=False):
    """bird leg: feathered thigh cuff into a slender scaly tarsus (backward-bent hock) ending in 3 forward toes + back hallux (or webbed swan foot)"""
    pts = [(x, top), (x + 12 * w, -112), (x - 10 * w, -62), (x, -14)]
    o = part(tube(pts, [17 * w, 9.5 * w, 6.8 * w, 7.2 * w]), col, (x - 32, top, x + 32, 0), shade=.18, light=.25)
    # Subtle scaly rings along tarsus
    o += "".join(f'<path d="M{x - 6 * w:.0f} {y} h{11 * w:.0f}" stroke="{mix(col, "#2c1d12", .38)}" stroke-width="2.2" opacity=".55"/>' for y in (-50, -38, -26))
    if webbed:
        web_col = mix(col, "#c85a10", .25)
        o += (f'<path d="M{x - 10 * w:.0f} -14 Q{x - 26 * w:.0f} -2 {x - 36 * w:.0f} 4 Q{x - 12 * w:.0f} 2 {x + 10 * w:.0f} 8 Q{x + 28 * w:.0f} 2 {x + 48 * w:.0f} 4 Q{x + 24 * w:.0f} -10 {x + 8 * w:.0f} -14 Z" fill="{web_col}" stroke="{INK}" stroke-width="5"/>'
              f'<path d="M{x:.0f} -12 L{x - 30 * w:.0f} 3 M{x:.0f} -12 L{x + 10 * w:.0f} 6 M{x:.0f} -12 L{x + 42 * w:.0f} 3" stroke="{mix(toe, "#2c1d12", .25)}" stroke-width="3.5" fill="none"/>')
    else:
        for dx, dy in ((-32, 2), (16, 4), (38, 2), (24, -1)):
            o += f'<path d="M{x:.0f} -14 Q{x + dx * .55:.0f} {-8 + dy * .4:.0f} {x + dx:.0f} {dy}" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>'
            o += f'<path d="M{x:.0f} -14 Q{x + dx * .55:.0f} {-8 + dy * .4:.0f} {x + dx:.0f} {dy}" fill="none" stroke="{toe}" stroke-width="4.5" stroke-linecap="round"/>'
    return o

def leg(x, top, w, col, k=14, box_h=0, hoof=None, has_paw=True):
    """animal leg as a tapered tube through joints: hind legs (x<0) fold thigh-forward/hock-back, fore legs have a knee; hoof or paw at foot"""
    s = w / 40
    if x < 0:
        pts = [(x - 6, top + 40), (x + 36 * s, -180), (x - 16 * s, -100), (x - 4, -26)]; ws = [60 * s, 34 * s, 19 * s, 20 * s]
    else:
        pts = [(x - 2, top + 30), (x + 4 * s, -160), (x - 2, -86), (x + 2, -24)]; ws = [44 * s, 27 * s, 19 * s, 20 * s]
    fx = pts[-1][0]
    out = part(tube(pts, ws), col, (x - 60 * s, top, x + 60 * s, 0))
    if hoof:
        out += hoofp(fx, hoof, 22 * s, 32, 1.0)
    else:
        k = s * .9 + .1; dkc = mix(col, "#2c1d12", .35)
        out += (f'<path d="M{fx - 24 * k:.0f} -34 Q{fx - 30 * k:.0f} -2 {fx - 12 * k:.0f} 4 H{fx + 34 * k:.0f} Q{fx + 52 * k:.0f} 2 {fx + 48 * k:.0f} -14 Q{fx + 30 * k:.0f} -30 {fx + 14 * k:.0f} -36 Z" fill="{col}" stroke-width="6"/>'
                + "".join(f'<path d="M{fx + (14 + 11 * i) * k:.0f} -22 V2" stroke="{dkc}" stroke-width="3.5"/>' for i in range(3))
                + f'<path d="M{fx + 46 * k:.0f} -6 q8 2 10 8" fill="none" stroke="#fff6e0" stroke-width="4"/>')
    return out

def paw(x, y, ang, col, k=1.0, claws=True):
    """lion paw at (x, y) pointing along ang degrees: sculpted cushioned metacarpal pad, four rounded toe beans with sunlit highlights, toe splits, curved ivory claws"""
    pad_c = mix(col, "#5c2a1e", .52)
    hi_c = mix(col, "#fff5d6", .55)
    pad = f'<ellipse cx="{4 * k:.0f}" cy="0" rx="{14 * k:.0f}" ry="{16 * k:.0f}" fill="{pad_c}" stroke="{INK}" stroke-width="3" opacity=".78"/>'
    toes_s = "".join(
        f'<ellipse cx="{30 * k:.0f}" cy="{(i - 1.5) * 15 * k:.0f}" rx="{14 * k:.0f}" ry="{9.5 * k:.0f}" fill="{col}" stroke-width="5"/>'
        f'<ellipse cx="{29 * k:.0f}" cy="{(i - 1.5) * 15 * k - 2.5 * k:.0f}" rx="{7 * k:.0f}" ry="{3.5 * k:.0f}" fill="{hi_c}" stroke="none" opacity=".68"/>'
        f'<ellipse cx="{24 * k:.0f}" cy="{(i - 1.5) * 15 * k + 1.5 * k:.0f}" rx="{5.5 * k:.0f}" ry="{4 * k:.0f}" fill="{pad_c}" stroke="none" opacity=".55"/>'
        for i in range(4)
    )
    split = "".join(f'<path d="M{22 * k:.0f} {(i - 1) * 15 * k + 7 * k:.0f} h{22 * k:.0f}" stroke="{mix(col, "#2c1d12", .42)}" stroke-width="3.5"/>' for i in range(3))
    cl_s = "".join(f'<path d="M{40 * k:.0f} {(i - 1.5) * 15 * k:.0f} q{22 * k:.0f} {-2 * k:.0f} {26 * k:.0f} {10 * k:.0f} q{-14 * k:.0f} {-4 * k:.0f} {-26 * k:.0f} {-4 * k:.0f} Z" fill="#fff6e0" stroke-width="3.5"/>' for i in range(4)) if claws else ""
    return f'<g transform="translate({x} {y}) rotate({ang})"><path d="M-14 {-24 * k:.0f} Q{30 * k:.0f} {-30 * k:.0f} {38 * k:.0f} 0 Q{30 * k:.0f} {30 * k:.0f} -14 {24 * k:.0f} Z" fill="{col}" stroke-width="6"/>{pad}{toes_s}{split}{cl_s}</g>'

def U(shapes, col, box, shade=.28, light=.35, ol=11):
    col = _sanitize_prim_hex(col)
    """merged cut-paper silhouette: several shapes drawn as ONE sheet (ink outline pass under, colour pass over, no inner seams),
    with soft top-left rim light and smooth vertical gradient shade (eliminating harsh flat horizontal stripes)"""
    cid = _nid("vh")
    gid = _nid("ug")
    x0, y0, x1, y1 = box
    dk = mix(col, "#1a1030", .5)
    lt = mix(col, "#faf2dc", .46)
    outl = "".join(f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{ol}"/>' for d in shapes)
    fill = "".join(f'<path d="{d}" fill="{col}" stroke="none"/>' for d in shapes)
    clip = f'<clipPath id="{cid}">' + "".join(f'<path d="{d}"/>' for d in shapes) + '</clipPath>'
    lit = "".join(f'<path d="{d}" fill="{lt}" opacity="{light:.2f}" transform="translate(-8 -10)"/>' for d in shapes)
    grad = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{dk}" stop-opacity="0"/>'
            f'<stop offset="60%" stop-color="{dk}" stop-opacity="0"/>'
            f'<stop offset="100%" stop-color="{dk}" stop-opacity="{min(0.82, shade * 1.25):.2f}"/>'
            f'</linearGradient></defs>')
    return (grad + clip + outl + fill + f'<g clip-path="url(#{cid})" stroke="none">{lit}'
            f'<rect x="{x0 - 20:.0f}" y="{y0 - 20:.0f}" width="{x1 - x0 + 40:.0f}" height="{y1 - y0 + 40:.0f}" fill="url(#{gid})"/></g>'), cid

def cl(cid, inner):
    return f'<g clip-path="url(#{cid})" fill="none">{inner}</g>'

def _crayon_grain(strokes, col, op=0.34, w=3.0):
    """subtle hand-drawn warm crayon shading/fur strokes for storybook tactile depth"""
    return "".join(
        f'<path d="M{x:.0f} {y:.0f} q{dx * .5:.0f} {dy * .5 - 3:.0f} {dx:.0f} {dy:.0f}" '
        f'fill="none" stroke="{col}" stroke-width="{w:.1f}" opacity="{op:.2f}" stroke-linecap="round"/>'
        for x, y, dx, dy in strokes
    )

def _jhul(x0, y0, x1, y1, col="#b42c2a", gd=GOLD):
    """ornate royal silk jhul caparison: draped brocade sheet with zari diamond lattice,
    diamond-zari embroidery borders along hem & edges, cushioned top bolster, lotus medallion, and jeweled scalloped trim"""
    mx = (x0 + x1) / 2
    my = (y0 + y1) / 2
    w = x1 - x0
    h = y1 - y0
    hi_gd = "#f7e4a4"
    dk_c = mix(col, "#2c1018", .36)
    d = (f"M{x0} {y0} Q{mx:.0f} {y0 - 24} {x1} {y0} "
         f"C{x1 + 14} {y0 + h * .45:.0f} {x1 + 18} {y1 - 24:.0f} {x1 + 10} {y1} "
         f"Q{mx + w * .25:.0f} {y1 + 20} {mx:.0f} {y1 + 24} "
         f"Q{mx - w * .25:.0f} {y1 + 20} {x0 - 10} {y1} "
         f"C{x0 - 18} {y1 - 24:.0f} {x0 - 14} {y0 + h * .45:.0f} {x0} {y0} Z")
    cid = _nid("jh")
    o = _lsh(d, 8, 11, .28) + part(d, col, (x0 - 20, y0 - 26, x1 + 20, y1 + 28), shade=.34, light=.28)
    # Golden zari diamond brocade lattice with woven buti dots & subtle velvet drape shadows clipped inside jhul
    lat = (f'<path d="M{x0 - 4:.0f} {y0 + 14:.0f} Q{x0 + w * .12:.0f} {my:.0f} {x0 - 2:.0f} {y1 - 8:.0f} '
           f'M{x1 + 4:.0f} {y0 + 14:.0f} Q{x1 - w * .12:.0f} {my:.0f} {x1 + 2:.0f} {y1 - 8:.0f}" '
           f'stroke="{dk_c}" stroke-width="14" opacity=".26" stroke-linecap="round"/>')
    step = 28
    for i in range(-2, int(w // step) + 4):
        lx = x0 - 10 + i * step
        lat += f'<path d="M{lx:.0f} {y0 - 10:.0f} L{lx + h * .75:.0f} {y1 + 10:.0f} M{lx + h * .75:.0f} {y0 - 10:.0f} L{lx:.0f} {y1 + 10:.0f}" stroke="{gd}" stroke-width="2.0" opacity=".40"/>'
    for r_i in range(2):
        by = y0 + h * (0.28 + r_i * 0.42)
        for c_i in range(max(2, int(w // 38))):
            bx = x0 + 22 + c_i * (w - 44) / max(1, int(w // 38) - 1)
            if abs(bx - mx) > 36 or abs(by - (my - 6)) > 30:
                lat += f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="2.6" fill="{hi_gd}" stroke="none" opacity=".62"/>'
    o += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})" fill="none">{lat}</g>'
    # Cushioned gold bolster along spine
    o += f'<path d="M{x0 + 6} {y0 - 2} Q{mx:.0f} {y0 - 24} {x1 - 6} {y0 - 2}" fill="none" stroke="{gd}" stroke-width="12.5" stroke-linecap="round"/>'
    o += f'<path d="M{x0 + 10} {y0 - 4} Q{mx:.0f} {y0 - 22} {x1 - 10} {y0 - 4}" fill="none" stroke="{hi_gd}" stroke-width="4.0" opacity=".86" stroke-linecap="round"/>'
    # Ornate brocade inner frame with zari side diamonds
    o += (f'<path d="M{x0 + 16} {y0 + 16} Q{mx:.0f} {y0 + 2} {x1 - 16} {y0 + 16} '
          f'L{x1 - 10} {y1 - 30} Q{mx:.0f} {y1 - 12} {x0 + 10} {y1 - 30} Z" '
          f'fill="none" stroke="{gd}" stroke-width="3.8" opacity=".84"/>')
    for sy_f in (0.30, 0.52, 0.72):
        sy = y0 + h * sy_f
        for sx in (x0 + 6, x1 - 6):
            o += f'<path d="M{sx - 5:.0f} {sy:.0f} L{sx:.0f} {sy - 6:.0f} L{sx + 5:.0f} {sy:.0f} L{sx:.0f} {sy + 6:.0f} Z" fill="{gd}" stroke="{INK}" stroke-width="1.6"/>'
    # Central temple lotus medallion
    rx, ry = min(40, w * .24), min(32, h * .24)
    petals = "".join(
        f'<ellipse cx="{mx + rx * .62 * math.cos(math.radians(a)):.0f}" cy="{my - 6 + ry * .62 * math.sin(math.radians(a)):.0f}" '
        f'rx="8" ry="4.5" fill="{gd}" stroke="{INK}" stroke-width="1.8" '
        f'transform="rotate({a} {mx + rx * .62 * math.cos(math.radians(a)):.0f} {my - 6 + ry * .62 * math.sin(math.radians(a)):.0f})"/>'
        for a in range(0, 360, 45)
    )
    o += (f'<path d="M{mx - rx:.0f} {my - 6:.0f} L{mx:.0f} {my - 6 - ry:.0f} L{mx + rx:.0f} {my - 6:.0f} L{mx:.0f} {my - 6 + ry:.0f} Z" fill="{dk_c}" stroke="{gd}" stroke-width="4.5"/>'
          + petals
          + f'<circle cx="{mx:.0f}" cy="{my - 6:.0f}" r="12" fill="{gd}" stroke="{INK}" stroke-width="2.6"/>'
          + f'<circle cx="{mx:.0f}" cy="{my - 6:.0f}" r="6.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2"/>'
          + f'<circle cx="{mx - 2:.0f}" cy="{my - 8:.0f}" r="2.2" fill="#faf2dc" stroke="none"/>')
    # Rich double gold hem border + diamond-zari embroidery band + jewel studs
    o += f'<path d="M{x0 - 8} {y1 - 6} Q{mx:.0f} {y1 + 18} {x1 + 8} {y1 - 6}" fill="none" stroke="{gd}" stroke-width="11"/>'
    o += f'<path d="M{x0 - 6} {y1 - 21} Q{mx:.0f} {y1 + 3} {x1 + 6} {y1 - 21}" fill="none" stroke="{hi_gd}" stroke-width="3.6" opacity=".88"/>'
    n_arch = 7
    for i in range(n_arch):
        tx = x0 + 14 + i * (w - 28) / max(1, n_arch - 1)
        ty_off = 14 * math.sin(i / max(1, n_arch - 1) * math.pi)
        # Diamond-zari motif along hem border
        o += (f'<path d="M{tx - 8:.0f} {y1 - 15 + ty_off:.0f} L{tx:.0f} {y1 - 27 + ty_off:.0f} L{tx + 8:.0f} {y1 - 15 + ty_off:.0f} L{tx:.0f} {y1 - 4 + ty_off:.0f} Z" '
              f'fill="{gd}" stroke="{INK}" stroke-width="2.2"/>')
        jcol = ["#2f8f6a", "#c83228", "#3a7cc8"][i % 3]
        o += (f'<circle cx="{tx:.0f}" cy="{y1 - 15 + ty_off:.0f}" r="3.6" fill="{jcol}" stroke="{INK}" stroke-width="1.6"/>'
              f'<circle cx="{tx - 1.1:.0f}" cy="{y1 - 16.1 + ty_off:.0f}" r="1.2" fill="#faf2dc" stroke="none"/>')
    return o


def _jhul_front_cape(w=144, y_top=-442, y_bot=-336, col="#b82e2e", gd=GOLD, bell_sc=0.76):
    """2.5D frontal draped silk jhul saddle-cloth cape peeking over shoulders/back with diamond-zari embroidery border,
    cushioned gold bolster rim, jeweled studs, and hanging golden temple bells"""
    hi_gd = "#f7e4a4"
    d = (f"M{-w:.0f} {y_bot:.0f} Q{-w * .84:.0f} {y_top + 14:.0f} 0 {y_top:.0f} "
         f"Q{w * .84:.0f} {y_top + 14:.0f} {w:.0f} {y_bot:.0f} "
         f"Q{w * .72:.0f} {y_bot + 26:.0f} 0 {y_bot + 16:.0f} "
         f"Q{-w * .72:.0f} {y_bot + 26:.0f} {-w:.0f} {y_bot:.0f} Z")
    o = _lsh(d, 5, 8, .24) + part(d, col, (-w - 8, y_top - 8, w + 8, y_bot + 30), shade=.30, light=.28)
    # Cushioned gold spine bolster + outer zari trim
    o += f'<path d="M{-w + 8:.0f} {y_bot - 4:.0f} Q{-w * .80:.0f} {y_top + 20:.0f} 0 {y_top + 8:.0f} Q{w * .80:.0f} {y_top + 20:.0f} {w - 8:.0f} {y_bot - 4:.0f}" fill="none" stroke="{gd}" stroke-width="9.5" stroke-linecap="round"/>'
    o += f'<path d="M{-w + 14:.0f} {y_bot - 6:.0f} Q{-w * .76:.0f} {y_top + 24:.0f} 0 {y_top + 12:.0f} Q{w * .76:.0f} {y_top + 24:.0f} {w - 14:.0f} {y_bot - 6:.0f}" fill="none" stroke="{hi_gd}" stroke-width="3.0" opacity=".86" stroke-linecap="round"/>'
    # Diamond-zari border along both visible side drapes
    for sgn in (-1, 1):
        for k, (fx, fy) in enumerate(((0.88, 0.84), (0.76, 0.56), (0.58, 0.32))):
            dx = sgn * w * fx
            dy = y_top + (y_bot - y_top) * fy
            o += (f'<path d="M{dx - 7:.0f} {dy:.0f} L{dx:.0f} {dy - 9:.0f} L{dx + 7:.0f} {dy:.0f} L{dx:.0f} {dy + 9:.0f} Z" fill="{gd}" stroke="{INK}" stroke-width="2.0"/>'
                  f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="2.8" fill="{"#2f8f6a" if k % 2 == 0 else "#c83228"}" stroke="none"/>')
        o += _tbell(sgn * (w - 8), y_bot + 16, bell_sc)
        o += _tbell(sgn * (w * 0.78), y_bot + 24, bell_sc * 0.88)
    return o


def _hoof_anklet(x, y, w=22, gd=GOLD, bell=True, gem="#b83228"):
    """sculpted 2.5D golden anklet / hoof band (nupura) with embossed double rim, central cabochon jewel,
    warm #faf2dc highlight glint, and optional hanging golden ghungroo bell"""
    hi = "#faf2dc"
    dk_gd = mix(gd, "#4a2a08", .42)
    h = max(7.5, w * 0.34)
    o = (f'<path d="M{x - w:.1f} {y - h * .55:.1f} Q{x:.1f} {y + h * .55:.1f} {x + w:.1f} {y - h * .55:.1f} '
         f'L{x + w * 1.04:.1f} {y + h * .45:.1f} Q{x:.1f} {y + h * 1.55:.1f} {x - w * 1.04:.1f} {y + h * .45:.1f} Z" '
         f'fill="{gd}" stroke="{INK}" stroke-width="3.6"/>'
         f'<path d="M{x - w * .84:.1f} {y - h * .10:.1f} Q{x:.1f} {y + h * .78:.1f} {x + w * .84:.1f} {y - h * .10:.1f}" '
         f'fill="none" stroke="{hi}" stroke-width="2.6" opacity=".86" stroke-linecap="round"/>'
         f'<path d="M{x - w * .88:.1f} {y + h * .42:.1f} Q{x:.1f} {y + h * 1.24:.1f} {x + w * .88:.1f} {y + h * .42:.1f}" '
         f'fill="none" stroke="{dk_gd}" stroke-width="2.0" opacity=".68"/>'
         f'<circle cx="{x:.1f}" cy="{y + h * .46:.1f}" r="{max(3.6, w * .17):.1f}" fill="{gem}" stroke="{INK}" stroke-width="2.0"/>'
         f'<circle cx="{x - 1.2:.1f}" cy="{y + h * .46 - 1.2:.1f}" r="1.3" fill="{hi}" stroke="none"/>')
    if bell:
        o += (f'<circle cx="{x - w * .52:.1f}" cy="{y + h * 1.15:.1f}" r="{max(3.2, w * .14):.1f}" fill="{gd}" stroke="{INK}" stroke-width="1.8"/>'
              f'<circle cx="{x + w * .52:.1f}" cy="{y + h * 1.15:.1f}" r="{max(3.2, w * .14):.1f}" fill="{gd}" stroke="{INK}" stroke-width="1.8"/>')
    return o

def _rudraksha_bead(cx, cy, r=6.8):
    """textured sacred rudraksha bead in warm chestnut-umber with gold spacer caps, mukhi grooves & sunlit highlight"""
    return (f'<circle cx="{cx - r * .92:.1f}" cy="{cy:.1f}" r="{max(1.8, r * .28):.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{cx + r * .92:.1f}" cy="{cy:.1f}" r="{max(1.8, r * .28):.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.1f}" fill="#723d1f" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M{cx - r * .58:.0f} {cy - r * .52:.0f} q{r * .58:.0f} {r * .34:.0f} {r * 1.16:.0f} 0 '
            f'M{cx - r * .66:.0f} {cy + r * .24:.0f} q{r * .66:.0f} {r * .36:.0f} {r * 1.32:.0f} 0" '
            f'fill="none" stroke="#3e1b0a" stroke-width="1.7" opacity=".86"/>'
            f'<circle cx="{cx - r * .28:.0f}" cy="{cy - r * .30:.0f}" r="{max(1.5, r * .26):.1f}" fill="#c88c4e" stroke="none" opacity=".88"/>')

def _marigold_bloom(cx, cy, r=9.0, col="#e8941e"):
    """ruffled sacred marigold blossom with scalloped petal lobes, warm saffron heart & ivory-gold highlight"""
    hi = mix(col, "#faf2dc", .54)
    dk = mix(col, "#7c2c10", .42)
    pet = "".join(
        f'<circle cx="{cx + r * .58 * math.cos(math.radians(a)):.1f}" cy="{cy + r * .58 * math.sin(math.radians(a)):.1f}" '
        f'r="{r * .44:.1f}" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
        for a in range(0, 360, 60)
    )
    return (pet
            + f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * .78:.1f}" fill="{col}" stroke="none"/>'
            + f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * .50:.1f}" fill="{dk}" stroke="none" opacity=".56"/>'
            + f'<circle cx="{cx - r * .24:.0f}" cy="{cy - r * .26:.0f}" r="{r * .32:.1f}" fill="{hi}" stroke="none" opacity=".92"/>')

def _sacred_garland(pts, kind="mixed", bell_sc=0.0, bell_step=2):
    """draped rudraksha & marigold garland along curve points with optional hanging golden temple bells"""
    if len(pts) < 2:
        return ""
    path_d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f} " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in pts[1:])
    o = f'<path d="{path_d}" fill="none" stroke="#2f6e3e" stroke-width="6.5" stroke-linecap="round" opacity=".9"/>'
    mcols = ("#f0a420", "#de5a24", "#e8b428")
    for i, (x, y) in enumerate(pts):
        if kind == "rudraksha":
            o += _rudraksha_bead(x, y, 6.6)
        elif kind == "marigold":
            o += _marigold_bloom(x, y, 8.6, mcols[i % 3])
        else:
            if i % 2 == 0:
                o += _marigold_bloom(x, y, 8.4, mcols[(i // 2) % 3])
            else:
                o += _rudraksha_bead(x, y, 6.4)
        if bell_sc > 0 and bell_step > 0 and i % bell_step == 1 and 0 < i < len(pts) - 1:
            o += _tbell(x, y + 14, bell_sc)
    return o

def _lotus_ripple(cx=0, cy=8, rx=225, ry=24, show_pad=True):
    """warm sacred water ripple rings + floating olive-jade lotus pad & pink lotus bud (crayon-safe, zero cold cyan)"""
    o = (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#c6d0ba" opacity=".28" stroke="none"/>'
         f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx * .96:.0f}" ry="{ry * .92:.0f}" fill="none" stroke="#7c9c8c" stroke-width="3.6" opacity=".68"/>'
         f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx * .74:.0f}" ry="{ry * .68:.0f}" fill="none" stroke="#9ab29e" stroke-width="2.8" opacity=".62" stroke-dasharray="36 18"/>'
         f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx * .50:.0f}" ry="{ry * .46:.0f}" fill="none" stroke="#ece4cc" stroke-width="2.4" opacity=".76"/>')
    if show_pad:
        px, py = cx + rx * .62, cy - 2
        o += (f'<path d="M{px - 44:.0f} {py:.0f} C{px - 40:.0f} {py - 18:.0f} {px + 38:.0f} {py - 18:.0f} {px + 46:.0f} {py + 2:.0f} '
              f'C{px + 36:.0f} {py + 16:.0f} {px - 18:.0f} {py + 18:.0f} {px - 36:.0f} {py + 6:.0f} L{px - 10:.0f} {py + 1:.0f} Z" '
              f'fill="#3e7e52" stroke="{INK}" stroke-width="4"/>'
              f'<path d="M{px - 8:.0f} {py:.0f} L{px + 28:.0f} {py - 5:.0f} M{px - 8:.0f} {py:.0f} L{px + 22:.0f} {py + 7:.0f} M{px - 8:.0f} {py:.0f} L{px - 26:.0f} {py - 8:.0f}" '
              f'stroke="#7ab07e" stroke-width="2.2" opacity=".72"/>'
              f'<path d="M{px + 6:.0f} {py - 4:.0f} Q{px - 6:.0f} {py - 28:.0f} {px + 8:.0f} {py - 40:.0f} Q{px + 22:.0f} {py - 28:.0f} {px + 10:.0f} {py - 4:.0f} Z" fill="#e894ae" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M{px + 4:.0f} {py - 4:.0f} Q{px - 16:.0f} {py - 18:.0f} {px - 10:.0f} {py - 30:.0f} Q{px + 2:.0f} {py - 22:.0f} {px + 6:.0f} {py - 4:.0f} Z" fill="#f2b8ca" stroke="{INK}" stroke-width="2.6"/>'
              f'<path d="M{px + 12:.0f} {py - 4:.0f} Q{px + 28:.0f} {py - 18:.0f} {px + 24:.0f} {py - 30:.0f} Q{px + 12:.0f} {py - 22:.0f} {px + 10:.0f} {py - 4:.0f} Z" fill="#f2b8ca" stroke="{INK}" stroke-width="2.6"/>')
    return o

def _modak_pouch(x, y, sc=1.0):
    """ornate crimson-gold embroidered silk modak pouch with drawstring tassels and golden pleated modaks peeking out"""
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sc:.2f})">'
            # Peeking golden pleated modaks
            f'<path d="M-22 -22 Q-26 -48 -6 -62 Q12 -48 8 -22 Z" fill="#f2c458" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M-12 -52 Q-14 -36 -12 -24 M-6 -58 V-22 M0 -52 Q2 -36 0 -24" fill="none" stroke="#c48a24" stroke-width="2.2" opacity=".78"/>'
            f'<path d="M2 -20 Q0 -44 18 -56 Q34 -44 28 -20 Z" fill="#eab43e" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M12 -48 Q10 -34 12 -22 M18 -52 V-22" fill="none" stroke="#b87c1e" stroke-width="2.2" opacity=".78"/>'
            # Velvet drawstring pouch body
            f'<path d="M-28 -24 Q-44 8 -34 38 Q0 54 34 38 Q44 8 28 -24 Q0 -16 -28 -24 Z" fill="#b42c2a" stroke="{INK}" stroke-width="4.5"/>'
            f'<path d="M-24 -22 Q0 -14 24 -22" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M-26 12 Q0 28 26 12" fill="none" stroke="{GOLD}" stroke-width="4.5" opacity=".88"/>'
            f'<path d="M-12 2 L0 -10 L12 2 L0 14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="2" r="3.5" fill="#2f8f6a" stroke="{INK}" stroke-width="1.6"/>'
            f'<path d="M22 -20 Q36 -8 34 10" fill="none" stroke="{GOLD}" stroke-width="3.8"/>'
            f'<circle cx="34" cy="12" r="4.5" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
            f'</g>')

def lpaw(x, y, col, w=104, h=46):
    """side-view lion foot: articulated arched feline paw with sculpted wrist tendon and domed toe knuckles"""
    return (f"M{x} {y - h} C{x - 8} {y - h + 16} {x - 6} {y - 12} {x + 6} {y + 6} "
            f"Q{x + 24} {y + 10} {x + w * .52:.0f} {y + 9} "
            f"Q{x + w * .76:.0f} {y + 11} {x + w - 12} {y + 7} "
            f"Q{x + w + 10} {y + 4} {x + w + 8} {y - 12} "
            f"Q{x + w - 2} {y - 30} {x + w - 24} {y - 32} "
            f"Q{x + w - 42} {y - h + 2} {x + w - 56} {y - h - 4} Z")

def toes(x, y, w, col, claw=True):
    """articulated feline paw details: cushioned metacarpal pad, sculpted toe knuckles with sunlit domes, and curved ivory claws"""
    dk = mix(col, "#2c1d12", .46)
    pad_c = mix(col, "#5c2a1e", .54)
    hi_c = mix(col, "#fff6dc", .64)
    o = f'<path d="M{x + 10} {y + 3} Q{x + w * .48:.0f} {y - 6} {x + w * .92:.0f} {y + 3} Q{x + w * .48:.0f} {y + 10} {x + 10} {y + 3} Z" fill="{pad_c}" stroke="none" opacity=".54"/>'
    # Sculpted toe domes & deep knuckle divisions
    for idx, f in enumerate((.42, .64, .84)):
        tx = x + w * f
        o += (f'<path d="M{tx:.0f} {y - 26 + idx * 2} Q{tx + 6:.0f} {y - 11} {tx + 2:.0f} {y + 7}" stroke="{dk}" stroke-width="3.8" stroke-linecap="round"/>'
              f'<path d="M{tx - 15:.0f} {y - 22 + idx * 2} Q{tx - 8:.0f} {y - 30 + idx * 2} {tx - 1:.0f} {y - 21 + idx * 2}" stroke="{hi_c}" stroke-width="3.6" opacity=".78" stroke-linecap="round"/>')
    # Dewclaw nub at back of wrist
    o += f'<path d="M{x - 2} {y - 26} q-9 4 -8 11 q6 -3 10 -3 Z" fill="#fff5da" stroke="{INK}" stroke-width="2.4"/>'
    if claw:
        # Three crisp curved ivory claws emerging cleanly from articulated feline toe sheaths
        o += (f'<path d="M{x + w + 2} {y - 14} Q{x + w + 22} {y - 13} {x + w + 27} {y + 5} Q{x + w + 12} {y - 3} {x + w + 1} {y - 2} Z" fill="#fff8e4" stroke="{INK}" stroke-width="3.6"/>'
              f'<path d="M{x + w - 16} {y - 5} Q{x + w + 4} {y - 3} {x + w + 8} {y + 11} Q{x + w - 6} {y + 4} {x + w - 17} {y + 4} Z" fill="#fff4d6" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M{x + w - 36} {y - 1} Q{x + w - 20} {y + 1} {x + w - 16} {y + 12} Q{x + w - 27} {y + 6} {x + w - 37} {y + 6} Z" fill="#f6e8c2" stroke="{INK}" stroke-width="2.8"/>')
    return o

def blob(pts):
    """closed smooth outline: quadratic curves with points as controls through edge midpoints"""
    n = len(pts); mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    m0 = mid(pts[-1], pts[0]); d = f"M{m0[0]:.0f} {m0[1]:.0f}"
    for i in range(n):
        m = mid(pts[i], pts[(i + 1) % n]); d += f" Q{pts[i][0]:.0f} {pts[i][1]:.0f} {m[0]:.0f} {m[1]:.0f}"
    return d + " Z"

def fleg(x, top, wt, wc, hh=36):
    kn = top + (-hh - top) * .52
    return blob([(x - wt, top), (x - wt + 2, top), (x - wt * .75, kn - 40), (x - wc - 3, kn), (x - wc, kn + 20), (x - wc + 2, -hh), (x - wc + 2, -hh), (x + wc, -hh), (x + wc, -hh), (x + wc, kn + 20), (x + wc + 4, kn), (x + wt * .8, kn - 40), (x + wt, top), (x + wt, top)])

def hleg(x, top, wt, wc, hh=36):
    H = -top; hy = -.36 * H
    return blob([(x - wt - .12 * H, top + 10), (x + wt * .6, top - 4), (x + wt * .6, top - 4), (x + wt * .6 + .03 * H, -.62 * H), (x + wt * .5, -.5 * H), (x + wc + 2, hy + 10), (x + wc, hy + 30), (x + wc, -hh), (x + wc, -hh),
                 (x - wc, -hh), (x - wc, -hh), (x - wc - 2, hy + 24), (x - wc - .09 * H, hy), (x - wc - .07 * H, hy - 8), (x - wt * .8 - .03 * H, -.62 * H), (x - wt - .06 * H, -.86 * H)])

def hoofp(x, col, w=24, hh=40, k=1.0):
    """sculpted cloven hoof: angled front toe wall, dewclaw bump at back fetlock, coronet rim, glossy highlight & cleft"""
    hi = mix(col, "#faf2dc", .42)
    return (f'<path d="M{x - w * 1.05:.0f} {-hh - 8:.0f} l-8 10 l10 4 Z" fill="{col}" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M{x - w * .95:.0f} {-hh:.0f} Q{x:.0f} {-hh - 4:.0f} {x + w * .85:.0f} {-hh:.0f} '
            f'L{x + w * 1.18 * k:.0f} 2 Q{x:.0f} 5 {x - w * 1.05:.0f} 2 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M{x - w * .82:.0f} {-hh + 10:.0f} Q{x:.0f} {-hh + 7:.0f} {x + w * .78:.0f} {-hh + 10:.0f}" stroke="{hi}" stroke-width="3.5" opacity=".75" fill="none"/>'
            f'<path d="M{x + w * .15:.0f} {-hh + 12:.0f} L{x + w * .28:.0f} 2" stroke="#120c18" stroke-width="3.5" opacity=".6"/>')

def scal(cx, cy, rx, ry, n=12, amp=.2, a0=0, a1=360):
    """woolly scalloped outline: n bumps around an ellipse"""
    P = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    r = (rx + ry) / 2 * (2 * math.pi / n) * .5 * (1 + amp)
    d = f"M{P[0][0]:.0f} {P[0][1]:.0f}"
    for q in P[1:]: d += f" A{r:.0f} {r:.0f} 0 0 1 {q[0]:.0f} {q[1]:.0f}"
    return d + " Z"

def _shift_path(d, dx):
    out = []; cmd = ""; xi = 0
    for t in re.findall(r"[A-Za-z]|-?\d+\.?\d*", d):
        if t.isalpha(): cmd = t; xi = 0; out.append(t); continue
        v = float(t)
        if cmd in "MLCQ" and xi % 2 == 0: v += dx
        if cmd == "H": v += dx
        xi += 1; out.append(f"{v:g}")
    return " ".join(out)


# ======================================================================= LION (SIMHA)
def _lion_mane_layered(cx, cy, mane=("#c8742a", "#8e4a1c"), flare=1.0, wind=0.0):
    """3-tier sculpted golden-ochre Simha mane: outer burnt-umber shadow flames, mid copper-ochre layered tufts,
    and sunlit saffron-gold inner crown & chest ruff (replacing flat uniform spikes)"""
    m_mid, m_dk = mane
    m_deep = mix(m_dk, "#241008", .34)
    m_ochre = mix(m_mid, "#e4a438", .46)
    m_sun = mix(m_mid, "#ffe28a", .62)
    o = (f'<circle cx="{cx - 8:.0f}" cy="{cy + 10:.0f}" r="{136 * flare:.0f}" fill="#1a1030" opacity=".18" stroke="none"/>'
         f'<circle cx="{cx:.0f}" cy="{cy + 4:.0f}" r="{118 * flare:.0f}" fill="{m_dk}" stroke="{INK}" stroke-width="5.2"/>')
    # Tier 1: Outer sweeping flame-tuft locks (varied radii & wind-swept tips)
    n1 = 16
    for i in range(n1):
        a = -170 + i * (360.0 / n1)
        rad = math.radians(a)
        r_in = 84 * flare
        r_out = (164 + 16 * math.sin(i * 1.9) + (18 if 110 < a < 210 else 0)) * flare
        sw = -wind * 26 * (1.0 if math.cos(rad) < 0.2 else 0.4)
        ax0, ay0 = cx + r_in * math.cos(rad - 0.14), cy + r_in * math.sin(rad - 0.14)
        ax1, ay1 = cx + r_in * math.cos(rad + 0.14), cy + r_in * math.sin(rad + 0.14)
        tx = cx + r_out * math.cos(rad) + sw
        ty = cy + r_out * math.sin(rad) + (8 if a > 0 else -4)
        mx0 = cx + (r_in + r_out) * .54 * math.cos(rad - 0.12) + sw * .45
        my0 = cy + (r_in + r_out) * .54 * math.sin(rad - 0.12)
        mx1 = cx + (r_in + r_out) * .54 * math.cos(rad + 0.12) + sw * .45
        my1 = cy + (r_in + r_out) * .54 * math.sin(rad + 0.12)
        col_t = m_deep if i % 2 == 0 else m_dk
        o += (f'<path d="M{ax0:.0f} {ay0:.0f} Q{mx0:.0f} {my0:.0f} {tx:.0f} {ty:.0f} '
              f'Q{mx1:.0f} {my1:.0f} {ax1:.0f} {ay1:.0f} Z" fill="{col_t}" stroke="{INK}" stroke-width="5"/>')
    # Tier 2: Mid layered golden-ochre mane tufts
    n2 = 14
    for i in range(n2):
        a = -158 + i * (360.0 / n2)
        rad = math.radians(a)
        r_in = 72 * flare
        r_out = (138 + 12 * math.cos(i * 2.1)) * flare
        sw = -wind * 18
        ax0, ay0 = cx + r_in * math.cos(rad - 0.15), cy + r_in * math.sin(rad - 0.15)
        ax1, ay1 = cx + r_in * math.cos(rad + 0.15), cy + r_in * math.sin(rad + 0.15)
        tx = cx + r_out * math.cos(rad + 0.04) + sw
        ty = cy + r_out * math.sin(rad + 0.04)
        mx0 = cx + (r_in + r_out) * .52 * math.cos(rad - 0.08) + sw * .4
        my0 = cy + (r_in + r_out) * .52 * math.sin(rad - 0.08)
        mx1 = cx + (r_in + r_out) * .52 * math.cos(rad + 0.11) + sw * .4
        my1 = cy + (r_in + r_out) * .52 * math.sin(rad + 0.11)
        col_t = m_ochre if i % 2 == 0 else m_mid
        o += (f'<path d="M{ax0:.0f} {ay0:.0f} Q{mx0:.0f} {my0:.0f} {tx:.0f} {ty:.0f} '
              f'Q{mx1:.0f} {my1:.0f} {ax1:.0f} {ay1:.0f} Z" fill="{col_t}" stroke="{INK}" stroke-width="4.2"/>')
    # Lush cascading golden-ochre chest ruff
    o += part(f"M{cx - 98:.0f} {cy + 60:.0f} Q{cx - 66:.0f} {cy + 162:.0f} {cx - 6:.0f} {cy + 174:.0f} "
              f"Q{cx + 52:.0f} {cy + 158:.0f} {cx + 62:.0f} {cy + 78:.0f} Q{cx:.0f} {cy + 110:.0f} {cx - 98:.0f} {cy + 60:.0f} Z",
              m_ochre, (cx - 104, cy + 54, cx + 68, cy + 180), shade=.26, light=.38)
    o += "".join(
        f'<path d="M{cx - 64 + i * 26:.0f} {cy + 82:.0f} Q{cx - 58 + i * 26:.0f} {cy + 124:.0f} {cx - 70 + i * 26:.0f} {cy + 152:.0f}" '
        f'fill="none" stroke="{m_sun}" stroke-width="3.6" opacity=".78" stroke-linecap="round"/>'
        for i in range(5)
    )
    # Tier 3: Sunlit saffron-gold inner highlight locks
    for a in range(-155, 35, 22):
        rad = math.radians(a)
        x0, y0 = cx + 82 * math.cos(rad), cy + 84 * math.sin(rad)
        xm, ym = cx + 114 * math.cos(rad - 0.08), cy + 116 * math.sin(rad - 0.08)
        x1, y1 = cx + 136 * math.cos(rad), cy + 138 * math.sin(rad)
        o += f'<path d="M{x0:.0f} {y0:.0f} Q{xm:.0f} {ym:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="{m_sun}" stroke-width="4.0" opacity=".80" stroke-linecap="round"/>'
    return o

def _simha_head_sculpted(cx, cy, col="#d9a05a", mane=("#c8742a", "#8e4a1c"), pose="idle", view="front", sc=1.0):
    """Lifelike 2.5D sculpted Simha head with layered forehead/cheek mane tufts, expressive brow ridges,
    warm-ink eyelids, glowing amber irises with #faf2dc specular glints, sculpted nose leather & nostrils,
    plush whisker pads, and royal vermilion-gold tilak. Adapts cleanly across front, 3/4, and side views."""
    m_mid, m_dk = mane
    m_ochre = mix(m_mid, "#e4a438", .48)
    m_sun = mix(m_mid, "#f7dc84", .64)
    lt = mix(col, "#faf2dc", .46)
    sh = mix(col, "#3a1c0c", .38)
    dk = mix(col, "#2a140a", .48)
    cream = "#f4e2bc"
    roar = pose in ("roar", "attack")
    expr = "fierce" if pose in ("roar", "attack", "charge") else "noble"
    is_front = (view == "front")
    is_3q = _is_three_quarter(view)

    if is_front:
        # Symmetrical regal frontal Simha face framed by layered crown & cheek mane tufts
        crown_tufts = (
            f'<path d="M-46 -94 Q-24 -146 0 -132 Q24 -146 46 -94 Q20 -106 0 -92 Q-20 -106 -46 -94 Z" fill="{m_ochre}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-24 -98 Q0 -142 24 -98 Q0 -108 -24 -98 Z" fill="{m_sun}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M-98 -32 Q-128 -6 -112 42 Q-92 14 -76 22 Z M98 -32 Q128 -6 112 42 Q92 14 76 22 Z" fill="{m_mid}" stroke="{INK}" stroke-width="4.4"/>'
            f'<path d="M-66 70 Q-42 118 0 128 Q42 118 66 70 Q28 96 0 98 Q-28 96 -66 70 Z" fill="{m_ochre}" stroke="{INK}" stroke-width="4.4"/>'
        )
        ears = (
            f'<circle cx="-76" cy="-76" r="24" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<circle cx="76" cy="-76" r="24" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-86 -74 Q-76 -88 -66 -74 Q-76 -64 -86 -74 Z" fill="#c9886a" stroke="none"/>'
            f'<path d="M66 -74 Q76 -88 86 -74 Q76 -64 66 -74 Z" fill="#c9886a" stroke="none"/>'
            f'<path d="M-82 -68 q8 -6 16 0 M66 -68 q8 -6 16 0" stroke="{cream}" stroke-width="3.2" stroke-linecap="round"/>'
        )
        face_d = "M-84 -32 C-92 -82 -44 -106 0 -106 C44 -106 92 -82 84 -32 C94 18 76 66 44 86 C20 100 -20 100 -44 86 C-76 66 -94 18 -84 -32 Z"
        face = _lsh(face_d, 5, 7, .24) + part(face_d, col, (-96, -110, 96, 106), shade=.24, light=.38)
        planes = (
            f'<path d="M-64 -56 Q0 -82 64 -56" fill="none" stroke="{lt}" stroke-width="7.5" opacity=".64" stroke-linecap="round"/>'
            f'<path d="M-26 -74 Q0 -84 26 -74 M-18 -62 Q0 -69 18 -62" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".70" stroke-linecap="round"/>'
            # Fierce deeply sculpted feline brow ridges with furrowed glabella & sunlit upper crest
            f'<path d="M-74 -30 Q-40 -58 -8 -22 Q-36 -36 -68 -14 Z" fill="{sh}" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M74 -30 Q40 -58 8 -22 Q36 -36 68 -14 Z" fill="{sh}" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M-66 -38 Q-40 -54 -14 -28 M66 -38 Q40 -54 14 -28" fill="none" stroke="{lt}" stroke-width="4.0" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M-8 -38 Q0 -26 8 -38 M0 -44 V-24" fill="none" stroke="{dk}" stroke-width="3.4" opacity=".78" stroke-linecap="round"/>'
            # Sculpted nose bridge & cheekbones
            f'<path d="M-16 -20 L-20 20 M16 -20 L20 20" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".68"/>'
            f'<path d="M0 -18 V16" fill="none" stroke="{lt}" stroke-width="6.8" opacity=".66" stroke-linecap="round"/>'
            f'<path d="M-76 14 Q-62 36 -40 38 M76 14 Q62 36 40 38" fill="none" stroke="{sh}" stroke-width="4.4" opacity=".58" stroke-linecap="round"/>'
        )
        # Royal crimson-gold sacred forehead tilak
        tilak = (f'<path d="M0 -84 L7 -68 L0 -54 L-7 -68 Z" fill="#c83228" stroke="{INK}" stroke-width="2.2"/>'
                 f'<circle cx="0" cy="-68" r="2.6" fill="{GOLD}" stroke="none"/>')
        eyes = eye(-36, -10, 11.2, "lion", expr="fierce") + eye(36, -10, 11.2, "lion", expr="fierce")
        # Sculpted plush twin whisker pads, velvety nose leather with nostrils, expressive mouth
        muzzle = (
            f'<path d="M-56 34 Q-26 10 0 36 Q26 10 56 34 Q68 70 38 84 Q0 94 -38 84 Q-68 70 -56 34 Z" fill="{cream}" stroke="{INK}" stroke-width="5.2"/>'
            f'<ellipse cx="-28" cy="52" rx="22" ry="16" fill="{mix(cream, "#d4aa72", .32)}" stroke="{sh}" stroke-width="2.2" opacity=".72"/>'
            f'<ellipse cx="28" cy="52" rx="22" ry="16" fill="{mix(cream, "#d4aa72", .32)}" stroke="{sh}" stroke-width="2.2" opacity=".72"/>'
            f'<path d="M-46 40 Q-26 24 -6 40 M6 40 Q26 24 46 40" fill="none" stroke="#faf2dc" stroke-width="4.4" opacity=".88" stroke-linecap="round"/>'
            # Sculpted velvety nose leather + curved nostrils
            f'<path d="M-24 18 Q0 10 24 18 L14 40 Q0 48 -14 40 Z" fill="#a8443a" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-14 22 Q0 18 14 22" fill="none" stroke="#e49488" stroke-width="3.2" opacity=".84" stroke-linecap="round"/>'
            f'<ellipse cx="-9" cy="31" rx="4.2" ry="2.8" fill="#2a141a" stroke="none"/>'
            f'<ellipse cx="9" cy="31" rx="4.2" ry="2.8" fill="#2a141a" stroke="none"/>'
            f'<path d="M0 44 V58" stroke="{INK}" stroke-width="3.8" stroke-linecap="round"/>'
        )
        if roar:
            mouth = (
                f'<path d="M-40 58 Q0 72 40 58 Q30 104 0 108 Q-30 104 -40 58 Z" fill="#6e161e" stroke="{INK}" stroke-width="4.8"/>'
                f'<path d="M-18 82 Q0 98 18 82 Q0 92 -18 82 Z" fill="#d86062" stroke="none"/>'
                f'<path d="M-32 60 l7 22 l7 -20 M32 60 l-7 22 l-7 -20" fill="#faf2dc" stroke="{INK}" stroke-width="3.0"/>'
                f'<path d="M-22 96 l5 -14 l5 14 M22 96 l-5 -14 l-5 14" fill="#faf2dc" stroke="{INK}" stroke-width="2.6"/>'
            )
        else:
            mouth = (
                f'<path d="M-32 62 Q-14 70 0 58 Q14 70 32 62" fill="none" stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>'
                f'<path d="M-24 66 l5 12 l5 -10 M24 66 l-5 12 l-5 -10" fill="#faf2dc" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M-18 82 Q0 92 18 82" fill="none" stroke="{sh}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
            )
        whisk = (
            "".join(f'<circle cx="{wx}" cy="{wy}" r="2.7" fill="{dk}" stroke="none"/>'
                    for wx, wy in ((-38, 46), (-26, 48), (-16, 52), (-36, 57), (-24, 60),
                                   (38, 46), (26, 48), (16, 52), (36, 57), (24, 60)))
            + f'<path d="M-46 46 Q-84 38 -110 46 M-48 55 Q-86 56 -112 67 M-44 64 Q-78 73 -100 86 '
              f'M46 46 Q84 38 110 46 M48 55 Q86 56 112 67 M44 64 Q78 73 100 86" fill="none" stroke="{INK}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
            + f'<path d="M-46 44 Q-82 36 -104 43 M46 44 Q82 36 104 43" fill="none" stroke="#faf2dc" stroke-width="1.6" opacity=".62" stroke-linecap="round"/>'
        )
        inner = ears + face + crown_tufts + planes + tilak + muzzle + mouth + whisk + eyes
    else:
        # Turned 3/4 (or noble semi-profile side) Simha head facing right!
        off = 14 if is_3q else 24
        ears = (
            f'<circle cx="{28 + off * .4:.0f}" cy="-82" r="21" fill="{sh}" stroke="{INK}" stroke-width="5.2"/>'
            f'<circle cx="-54" cy="-76" r="24" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-64 -74 Q-54 -88 -44 -74 Q-54 -64 -64 -74 Z" fill="#c9886a" stroke="none"/>'
            f'<path d="M-60 -68 q8 -6 16 0" stroke="{cream}" stroke-width="3.0" stroke-linecap="round"/>'
        )
        face_d = (f"M-78 -36 C-82 -86 -26 -108 24 -102 C70 -96 96 -62 96 -14 "
                  f"C108 20 106 60 80 78 C46 98 -18 98 -54 78 C-84 56 -90 12 -78 -36 Z")
        face = _lsh(face_d, 6, 8, .24) + part(face_d, col, (-92, -110, 114, 104), shade=.24, light=.38)
        # Swept layered crown & cheek mane tufts framing the turned face
        tufts = (
            f'<path d="M-62 -76 Q-24 -132 16 -116 Q48 -130 66 -80 Q28 -96 -12 -84 Q-42 -92 -62 -76 Z" fill="{m_ochre}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-36 -82 Q4 -124 38 -86 Q4 -98 -36 -82 Z" fill="{m_sun}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M-84 -24 Q-118 10 -102 64 Q-76 38 -56 46 Q-78 16 -66 -18 Z" fill="{m_mid}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-64 62 Q-26 118 26 126 Q62 114 78 74 Q32 98 -16 94 Z" fill="{m_ochre}" stroke="{INK}" stroke-width="4.4"/>'
        )
        planes = (
            f'<path d="M-52 -58 Q12 -82 68 -56" fill="none" stroke="{lt}" stroke-width="7.5" opacity=".64" stroke-linecap="round"/>'
            f'<path d="M-12 -74 Q16 -82 44 -70 M-6 -62 Q18 -68 40 -58" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".70" stroke-linecap="round"/>'
            # Fierce deeply sculpted feline brow ridges (near + far) with furrowed glabella & sunlit crest
            f'<path d="M-50 -30 Q-8 -58 26 -22 Q-6 -36 -46 -14 Z" fill="{sh}" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M42 -28 Q72 -54 98 -24 Q72 -36 46 -16 Z" fill="{sh}" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M-42 -36 Q-8 -54 20 -28 M48 -34 Q72 -48 92 -28" fill="none" stroke="{lt}" stroke-width="3.8" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M26 -38 Q34 -26 42 -36 M34 -44 V-24" fill="none" stroke="{dk}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
            # Sculpted projecting nose bridge & cheek plane
            f'<path d="M22 -18 L34 22 M54 -18 L66 18" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".66"/>'
            f'<path d="M36 -16 L46 16" fill="none" stroke="{lt}" stroke-width="6.4" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M-60 16 Q-36 40 -6 42" fill="none" stroke="{sh}" stroke-width="4.6" opacity=".58" stroke-linecap="round"/>'
        )
        tilak = (f'<path d="M34 -82 L41 -66 L34 -52 L27 -66 Z" fill="#c83228" stroke="{INK}" stroke-width="2.2"/>'
                 f'<circle cx="34" cy="-66" r="2.5" fill="{GOLD}" stroke="none"/>')
        eyes = (eye(-6, -12, 11.6, "lion", expr="fierce")
                + (eye(68, -14, 9.0, "lion", expr="fierce") if is_3q else eye(68, -14, 8.0, "lion", expr="fierce")))
        # Projecting sculpted muzzle, plush whisker pads, velvety nose leather & nostrils
        muzzle = (
            f'<path d="M-14 34 Q24 8 56 32 Q84 12 104 36 Q114 70 86 84 Q44 96 4 84 Q-24 68 -14 34 Z" fill="{cream}" stroke="{INK}" stroke-width="5.2"/>'
            f'<ellipse cx="22" cy="52" rx="22" ry="16" fill="{mix(cream, "#d4aa72", .32)}" stroke="{sh}" stroke-width="2.2" opacity=".72"/>'
            f'<ellipse cx="82" cy="50" rx="16" ry="14" fill="{mix(cream, "#d4aa72", .28)}" stroke="{sh}" stroke-width="2.0" opacity=".68"/>'
            f'<path d="M0 38 Q22 22 46 38 M66 36 Q82 26 96 38" fill="none" stroke="#faf2dc" stroke-width="4.2" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M34 16 Q60 8 84 18 L72 40 Q56 48 42 40 Z" fill="#a8443a" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M44 21 Q60 16 74 22" fill="none" stroke="#e49488" stroke-width="3.2" opacity=".84" stroke-linecap="round"/>'
            f'<ellipse cx="49" cy="31" rx="4.4" ry="3.0" fill="#2a141a" stroke="none"/>'
            f'<ellipse cx="68" cy="31" rx="4.0" ry="2.8" fill="#2a141a" stroke="none"/>'
            f'<path d="M56 44 V58" stroke="{INK}" stroke-width="3.8" stroke-linecap="round"/>'
        )
        if roar:
            mouth = (
                f'<path d="M8 58 Q52 72 94 58 Q84 106 48 110 Q14 104 8 58 Z" fill="#6e161e" stroke="{INK}" stroke-width="4.8"/>'
                f'<path d="M30 82 Q52 100 72 82 Q52 94 30 82 Z" fill="#d86062" stroke="none"/>'
                f'<path d="M18 60 l7 22 l7 -20 M82 60 l-7 22 l-7 -20" fill="#faf2dc" stroke="{INK}" stroke-width="3.0"/>'
                f'<path d="M28 96 l5 -14 l5 14 M72 96 l-5 -14 l-5 14" fill="#faf2dc" stroke="{INK}" stroke-width="2.6"/>'
            )
        else:
            mouth = (
                f'<path d="M16 62 Q36 72 56 58 Q74 70 90 60" fill="none" stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>'
                f'<path d="M26 66 l5 13 l5 -11 M80 65 l-5 12 l-5 -10" fill="#faf2dc" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M28 84 Q52 94 74 82" fill="none" stroke="{sh}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
            )
        whisk = (
            "".join(f'<circle cx="{wx}" cy="{wy}" r="2.7" fill="{dk}" stroke="none"/>'
                    for wx, wy in ((8, 46), (20, 48), (30, 54), (10, 58), (22, 60), (78, 46), (88, 52), (82, 58)))
            + f'<path d="M0 46 Q-36 40 -66 50 M2 55 Q-36 58 -64 72 M8 64 Q-26 74 -50 86 '
              f'M94 46 Q124 38 144 45 M94 56 Q124 55 142 66" fill="none" stroke="{INK}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
            + f'<path d="M0 44 Q-34 38 -60 46 M94 44 Q120 36 138 42" fill="none" stroke="#faf2dc" stroke-width="1.6" opacity=".62" stroke-linecap="round"/>'
        )
        inner = ears + face + tufts + planes + tilak + muzzle + mouth + whisk + eyes

    return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.2f})">{inner}</g>'


def _lion_front(col="#d9a05a", mane=("#c8742a", "#8e4a1c"), pose="idle"):
    """heraldic frontal Simha silhouette: symmetrical 3-tier golden-ochre mane halo, lifelike sculpted lion face,
    diamond-zari jhul cape, layered marigold/rudraksha garland & bells, golden wrist anklets, planted clawed forepaws"""
    dk = mix(col, "#1a1030", .28); lt = mix(col, "#faf2dc", .48); shc = mix(col, "#2a1208", .36)
    flare = 1.12 if pose in ("roar", "attack") else 1.0
    # Curling tufted tail peeking behind right flank
    tail = (f'<path d="M88 -190 C158 -220 186 -310 148 -378" fill="none" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M88 -190 C158 -220 186 -310 148 -378" fill="none" stroke="{col}" stroke-width="18" stroke-linecap="round"/>'
            + part("M148 -372 Q186 -414 152 -464 Q116 -418 128 -374 Z", mane[1], (112, -468, 190, -368)))
    # Visible crimson-gold diamond-zari jhul saddle-cloth cape peeking behind shoulders
    sad_peek = _jhul_front_cape(138, -412, -310, "#b22e2e", GOLD, 0.74)
    # Seated/standing muscular hind haunches behind forelegs
    haunches, _ = U([blob([(-144, -180), (-154, -90), (-118, -14), (-64, -14), (-68, -170)]),
                     blob([(144, -180), (154, -90), (118, -14), (64, -14), (68, -170)])],
                    dk, (-160, -200, 160, 0), shade=.22, light=.18)
    # Broad muscular torso & planted forelegs
    torso = blob([(-118, -320), (0, -346), (118, -320), (126, -196), (78, -148), (0, -142), (-78, -148), (-126, -196)])
    lf = tube([(-84, -264), (-92, -162), (-86, -86), (-86, -24)], [44, 31, 22, 24])
    rf = tube([(84, -264), (92, -162), (86, -86), (86, -24)], [44, 31, 22, 24])
    if pose in ("roar", "attack"):
        rf = tube([(84, -264), (116, -210), (144, -146), (132, -96)], [44, 31, 22, 24])
    body, cid = U([torso, lf, rf], col, (-150, -354, 160, 0), shade=.24, light=.38)
    det = cl(cid,
        f'<path d="M-66 -268 Q0 -160 66 -268 Q46 -144 0 -142 Q-46 -144 -66 -268 Z" fill="#f7e6be" opacity=".58" stroke="none"/>'
        # Deep muscular pectoral cleft, deltoid shoulder swells & articulated foreleg tendons
        f'<path d="M-98 -276 Q-44 -218 0 -240 Q44 -218 98 -276 M0 -244 V-154" stroke="{shc}" stroke-width="5.8" opacity=".58" stroke-linecap="round"/>'
        f'<path d="M-86 -292 Q-46 -258 -14 -268 M86 -292 Q46 -258 14 -268" stroke="{lt}" stroke-width="7.5" opacity=".68" stroke-linecap="round"/>'
        f'<path d="M-100 -184 Q-88 -134 -88 -80 M100 -184 Q88 -134 88 -80" stroke="{shc}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
        f'<path d="M-78 -196 Q-76 -142 -78 -86 M78 -196 Q76 -142 78 -86" stroke="{lt}" stroke-width="6.0" opacity=".58" stroke-linecap="round"/>'
        + _crayon_grain([(-100, -230, 18, 22), (82, -230, -18, 22), (-96, -154, 14, 18), (82, -154, -14, 18)], shc, .42, 3.4)
        + f'<path d="M-84 -320 Q0 -336 84 -320" stroke="{lt}" stroke-width="8" opacity=".66" stroke-linecap="round"/>')
    # Frontal articulated clawed paws + sculpted golden wrist-anklets
    def _fpaw(px, py):
        p = f'<path d="M{px - 36} {py - 26} Q{px - 42} {py + 6} {px - 18} {py + 8} H{px + 18} Q{px + 42} {py + 6} {px + 36} {py - 26} Q{px} {py - 34} {px - 36} {py - 26} Z" fill="{col}" stroke="{INK}" stroke-width="6"/>'
        for dx in (-18, 0, 18):
            p += f'<path d="M{px + dx} {py - 20} v26" stroke="{shc}" stroke-width="3.4"/>'
        for dx in (-26, -8, 10, 26):
            p += f'<path d="M{px + dx - 3} {py + 2} q3 12 0 15 q6 -3 6 -15 Z" fill="#faf2dc" stroke="{INK}" stroke-width="2.4"/>'
        return p
    paws = _fpaw(-86, 0) + (_fpaw(132, -78) if pose in ("roar", "attack") else _fpaw(86, 0))
    ank = _hoof_anklet(-86, -42, 26, GOLD, bell=True, gem="#b83228") + (
        _hoof_anklet(132, -118, 24, GOLD, bell=True, gem="#b83228") if pose in ("roar", "attack")
        else _hoof_anklet(86, -42, 26, GOLD, bell=True, gem="#b83228")
    )
    # Royal crimson-gold chest harness (Y-breastplate straps + sunburst medallion) draped cleanly below mane ruff
    harness = (
        f'<path d="M-104 -232 Q-54 -192 0 -174 Q54 -192 104 -232" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
        f'<path d="M-104 -232 Q-54 -192 0 -174 Q54 -192 104 -232" fill="none" stroke="#9e2226" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M-102 -232 Q-52 -192 0 -174 Q52 -192 102 -232" fill="none" stroke="{GOLD}" stroke-width="6.2" stroke-dasharray="14 8" stroke-linecap="round"/>'
        f'<path d="M-102 -224 Q-52 -184 0 -166 Q52 -184 102 -224" fill="none" stroke="{GOLD}" stroke-width="3.0" opacity=".92"/>'
        f'<path d="M0 -172 V-138" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
        f'<path d="M0 -172 V-138" fill="none" stroke="#9e2226" stroke-width="10.5" stroke-linecap="round"/>'
        f'<path d="M0 -170 V-140" fill="none" stroke="{GOLD}" stroke-width="4.0" stroke-linecap="round"/>'
        # Embossed golden solar chest medallion
        f'<circle cx="0" cy="-174" r="20" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
        f'<circle cx="0" cy="-174" r="12.5" fill="#b82428" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-174" r="5.5" fill="#f7e4a4" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="-4" cy="-178" r="2.2" fill="#faf2dc" stroke="none"/>'
    )
    collar = (_sacred_garland([(-74 + i * 18.5, -224 + 34 * math.sin(i / 8 * math.pi)) for i in range(9)], kind="mixed", bell_sc=0.72, bell_step=2)
              + harness
              + _tbell(0, -144, 0.88))
    hy = -362 if pose == "roar" else -344
    mane_svg = _lion_mane_layered(0, hy, mane, flare=flare, wind=0.0)
    hd = _simha_head_sculpted(0, hy + 4, col=col, mane=mane, pose=pose, view="front", sc=1.08 if pose == "roar" else 1.04)
    return tail + sad_peek + haunches + body + det + paws + ank + mane_svg + collar + hd, (0, -434 if pose == "roar" else -426)


def _safe_crayon_hex(val, default="#d9a05a"):
    """Validate #RRGGBB and harmonize forbidden pure-black/white/neon/cold-cyan colors."""
    if not isinstance(val, str):
        return default
    st = val.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", st):
        return default
    r, g, b = int(st[1:3], 16), int(st[3:5], 16), int(st[5:7], 16)
    if (r <= 12 and g <= 12 and b <= 12) or (r >= 250 and g >= 250 and b >= 250):
        return default
    import colorsys as _cs
    h, sat, v = _cs.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if 170.0 <= h * 360.0 <= 210.0 and sat > 0.50:
        return default
    if sat > 0.92 and v > 0.92:
        return default
    return st.lower()

def lion(col="#d9a05a", mane=("#c8742a", "#8e4a1c"), step=0, leap=False, pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("lion_leap" if leap else "lion", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    col = _safe_crayon_hex(col, "#d9a05a")
    if isinstance(mane, (tuple, list)) and len(mane) >= 2:
        mane = (_safe_crayon_hex(mane[0], "#c8742a"), _safe_crayon_hex(mane[1], "#8e4a1c"))
    else:
        mane = ("#c8742a", "#8e4a1c")
    step = _v_fin(step, 0.0)
    if view == "front":
        return _lion_front(col, mane, pose=pose)
    is_3q = _is_three_quarter(view)
    if pose == "attack":
        leap = True
    dk = mix(col, "#1a1030", .30); lt = mix(col, "#faf2dc", .5); shc = mix(col, "#2a1208", .36)
    TORSO = ("M-272 -290 C-276 -350 -230 -392 -150 -394 C-80 -396 -30 -380 20 -380 C80 -380 130 -410 190 -404 C240 -398 262 -360 266 -300 "
             "C270 -230 250 -170 190 -146 C140 -130 100 -160 70 -190 C30 -222 -30 -234 -80 -226 C-120 -218 -150 -190 -190 -176 C-250 -180 -276 -230 -272 -290 Z")
    HIND = ("M-120 -350 C-90 -300 -80 -240 -100 -196 C-112 -160 -140 -130 -156 -92 L-152 -40 L-206 -38 L-212 -92 Q-224 -110 -240 -128 "
            "C-250 -150 -262 -168 -272 -196 C-300 -250 -292 -320 -250 -360 Z")
    FORE = ("M110 -330 C150 -300 205 -262 210 -200 C214 -150 206 -100 198 -66 L198 -40 L124 -40 L128 -72 C124 -110 108 -138 90 -166 "
            "C78 -190 84 -230 80 -270 Z")

    step_eff = step + (2 if pose == "charge" else 0)
    far_h = _shift_path(HIND, (88 if is_3q else 70) + 14 * step_eff)
    far_f = _shift_path(FORE, (-36 if is_3q else -64) - 14 * step_eff)
    far_h_paw = lpaw(-206 + (88 if is_3q else 70) + 14 * step_eff, 0, col)
    far_f_paw = lpaw(124 + (-36 if is_3q else -64) - 14 * step_eff, 0, col)
    far, _ = U([far_h, far_h_paw], dk, (-300, -380, 20, 10), shade=.18, light=.18)
    far2, _ = U([far_f, far_f_paw], dk, (0, -340, 280, 10), shade=.18, light=.18)

    tail = (f'<path d="M-262 -312 C-350 -330 -372 -400 -326 -452" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
            f'<path d="M-262 -312 C-350 -330 -372 -400 -326 -452" fill="none" stroke="{col}" stroke-width="23" stroke-linecap="round"/>'
            + part("M-326 -444 Q-372 -492 -330 -558 Q-284 -502 -300 -448 Z", mane[1], (-372, -558, -284, -440))
            + f'<path d="M-328 -466 Q-346 -506 -326 -538 M-314 -468 Q-322 -504 -310 -528" fill="none" stroke="{mix(mane[0], "#ffe086", .45)}" stroke-width="3.8" opacity=".8"/>')

    nh = lpaw(-206, 0, col)
    nf = lpaw(124, 0, col)
    body_shapes = [TORSO, HIND, nh] if pose == "roar" else [TORSO, HIND, FORE, nh, nf]
    bodysvg, cid = U(body_shapes, col, (-300, -410, 270, 10), shade=.22, light=.36)
    det = cl(cid,
        f'<path d="M-30 -218 Q60 -190 200 -170 L270 -150 V10 H-300 V-190 Q-180 -150 -90 -214 Z" fill="#f7e6be" opacity=".48" stroke="none"/>'
        f'<path d="M-250 -396 H260 V-362 Q0 -352 -250 -372 Z" fill="{mix(col, "#7a3a10", .5)}" opacity=".34" stroke="none"/>'
        f'<path d="M-150 -388 Q0 -374 150 -398" stroke="{lt}" stroke-width="9" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M-122 -346 C-96 -300 -84 -246 -104 -196 C-116 -160 -142 -130 -158 -94" stroke="{shc}" stroke-width="5.5" opacity=".65"/>'
        f'<path d="M-232 -140 Q-210 -100 -214 -92" stroke="{shc}" stroke-width="5" opacity=".5"/>'
        f'<path d="M-170 -250 Q-200 -200 -180 -170" stroke="{lt}" stroke-width="11" opacity=".48" stroke-linecap="round"/>'
        f'<path d="M96 -340 C60 -300 70 -220 84 -170" stroke="{shc}" stroke-width="6.0" opacity=".64"/>'
        f'<path d="M110 -352 Q160 -330 192 -270" stroke="{lt}" stroke-width="13" opacity=".56" stroke-linecap="round"/>'
        # Sculpted feline forearm triceps, carpal wrist tendon & hind gaskin muscle definition
        f'<path d="M138 -256 C168 -216 176 -160 156 -96" stroke="{shc}" stroke-width="4.8" opacity=".54" stroke-linecap="round"/>'
        f'<path d="M174 -244 C194 -200 194 -144 178 -86" stroke="{lt}" stroke-width="7.5" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M-238 -248 C-214 -216 -196 -170 -190 -106" stroke="{shc}" stroke-width="4.6" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M-30 -330 q10 40 -2 80 M10 -326 q12 36 2 72 M44 -322 q12 34 4 66" stroke="{shc}" stroke-width="4.2" opacity=".40"/>'
        f'<path d="M-82 -228 Q-30 -236 30 -222 Q60 -200 80 -192" stroke="{shc}" stroke-width="5.5" opacity=".65"/>'
        + _sun_rim("M-240 -358 C-210 -390 -130 -392 40 -378 C110 -378 160 -404 218 -394", "#fff4d0", 4.5, .78)
        + _sun_rim("M-254 -280 C-262 -220 -244 -176 -222 -140", "#fff4d0", 3.5, .60)
        + _crayon_grain([(-224, -294, 24, 14), (-196, -264, 24, 14), (-212, -222, 22, 12), (-154, -296, 22, 12),
                         (138, -294, 22, 14), (164, -242, 22, 14), (144, -190, 20, 12)], shc, .36, 3.0)
        + _crayon_grain([(-222, -298, 20, 11), (-194, -268, 20, 11), (140, -298, 18, 11), (166, -246, 18, 11)], lt, .50, 2.5)
        + toes(-206, 0, 104, col) + ("" if pose == "roar" else toes(124, 0, 104, col)))

    # Raised striking forepaw for roar pose (extended clearly forward with unsheathed claws)
    roar_leg = ""
    if pose == "roar":
        rpts = [(152, -234), (242, -168), (330, -182), (398, -228)]
        rsv, _ = U([tube(rpts, [44, 32, 24, 22])], col, (110, -290, 460, -130), shade=.20, light=.34)
        roar_leg = rsv + paw(408, -234, -32, col, 1.22, claws=True)

    # Royal crimson-gold jhul saddle-cloth with zari lattice, hanging golden bells & tassels + rudraksha/marigold chest collar
    sad = (_jhul(-108, -384, 76, -260, "#b22e2e")
           + "".join(_tbell(-88 + i * 40, -252 + 8 * math.sin(i / 4 * math.pi), 0.72) if i % 2 == 1 else _tassel(-88 + i * 40, -256 + 8 * math.sin(i / 4 * math.pi), "#b22e2e", GOLD, 22) for i in range(5)))
    # Royal crimson-gold chest harness: broad velvet breastplate strap linking saddle to chest boss + gold studs & garland
    harness_side = (
        f'<path d="M74 -364 Q156 -324 218 -244" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
        f'<path d="M74 -364 Q156 -324 218 -244" fill="none" stroke="#9e2226" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M76 -364 Q156 -324 216 -244" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-dasharray="13 8" stroke-linecap="round"/>'
        f'<path d="M76 -372 Q158 -332 220 -252" fill="none" stroke="{GOLD}" stroke-width="3.2" opacity=".92"/>'
        f'<path d="M72 -356 Q152 -316 212 -236" fill="none" stroke="{GOLD}" stroke-width="3.2" opacity=".92"/>'
        f'<path d="M138 -318 Q132 -258 98 -216" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M138 -318 Q132 -258 98 -216" fill="none" stroke="#9e2226" stroke-width="10" stroke-linecap="round"/>'
        f'<path d="M138 -318 Q132 -258 98 -216" fill="none" stroke="{GOLD}" stroke-width="3.5" stroke-dasharray="8 6"/>'
        f'<circle cx="152" cy="-308" r="16" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="152" cy="-308" r="9.5" fill="#b82428" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="149" cy="-311" r="2.8" fill="#faf2dc" stroke="none"/>'
    )
    collar = (harness_side
              + _sacred_garland([(128 + 18 * math.sin(i / 5 * math.pi), -364 + i * 26) for i in range(6)], kind="mixed", bell_sc=0.68, bell_step=3)
              + _tbell(136, -212, 0.88))

    hy_off = -24 if pose == "roar" else (18 if pose == "charge" else 0)
    hx_off = (16 if pose == "charge" else 0) - (14 if is_3q else 0)
    mane_layers = _lion_mane_layered(262 + hx_off, -326 + hy_off, mane, flare=(1.12 if is_3q else 1.0) * (1.08 if pose in ("roar", "charge") else 1.0), wind=0.8 if pose == "charge" else 0.15)
    rot_h = -14 if pose == "roar" else (8 if pose == "charge" else 0)
    sc_h = (1.08 if is_3q else 1.04) * (1.04 if pose == "roar" else 1.0)
    hd = (f'{mane_layers}'
          f'<g transform="translate({262 + hx_off} {-326 + hy_off}) rotate({rot_h})">'
          + _simha_head_sculpted(0, 4, col=col, mane=mane, pose=pose, view=("3/4" if is_3q else "side"), sc=sc_h)
          + '</g>')
    ank_l = _hoof_anklet(-178, -50, 26, GOLD, bell=True, gem="#b83228") + ("" if pose == "roar" else _hoof_anklet(162, -50, 28, GOLD, bell=True, gem="#b83228"))

    if leap:
        def fl(x0, cc, w, shade_=.16):
            pts = [(x0, -250), (x0 + 70, -190), (x0 + 160, -190), (x0 + 250, -226), (x0 + 296, -250)]
            sh_ = [tube(pts, [w * 1.7, w * 1.2, w * .9, w * .8, w * .72]), blob([(x0 - 50, -250), (x0, -310), (x0 + 60, -280), (x0 + 50, -200), (x0 - 20, -190)])]
            sv, _ = U(sh_, cc, (x0 - 60, -380, x0 + 360, -140), shade=shade_, light=.25)
            return sv + paw(pts[-1][0] + 2, pts[-1][1] - 2, -30, cc, 1.24) + f'<path d="M{x0 + 60} -230 Q{x0 + 110} -170 {x0 + 160} -214" fill="none" stroke="{shc}" stroke-width="4" opacity=".5"/>'
        def hl(x0, cc, w):
            pts = [(x0, -250), (x0 + 6, -180), (x0 - 70, -130), (x0 - 140, -80), (x0 - 190, -52)]
            sh_ = [tube(pts, [w * 2.3, w * 1.6, w * 1.0, w * .8, w * .72]), blob([(x0 - 110, -280), (x0 - 20, -320), (x0 + 50, -260), (x0 + 30, -170), (x0 - 70, -150), (x0 - 130, -200)])]
            sv, _ = U(sh_, cc, (x0 - 320, -380, x0 + 100, 0), shade=.16, light=.25)
            return sv + paw(pts[-1][0] - 4, pts[-1][1] + 2, 158, cc, 1.24) + f'<path d="M{x0 - 100} -260 Q{x0 - 40} -230 {x0 - 20} -170" fill="none" stroke="{shc}" stroke-width="5" opacity=".55"/>'
        T2, cid2 = U([blob([(-278, -300), (-262, -372), (-190, -404), (-100, -398), (-20, -386), (60, -392), (140, -420), (210, -410), (262, -350), (262, -262), (206, -190), (130, -176), (90, -232), (20, -272), (-70, -262), (-160, -214), (-250, -214)])], col, (-290, -430, 270, -170), shade=.22)
        det2 = cl(cid2, f'<path d="M-30 -226 Q60 -200 200 -180 L270 -160 V-100 H-300 V-190 Q-180 -150 -90 -220 Z" fill="#f6e2b4" opacity=".5" stroke="none"/><path d="M-250 -420 H260 V-384 Q0 -362 -250 -388 Z" fill="{mix(col, "#7a3a10", .5)}" opacity=".34" stroke="none"/>'
                   f'<path d="M-170 -392 Q-20 -380 150 -412" stroke="{lt}" stroke-width="9" opacity=".6" stroke-linecap="round"/><path d="M-30 -340 q10 40 -2 80 M10 -336 q12 36 2 72" stroke="{shc}" stroke-width="4" opacity=".4"/>')
        tl = (f'<path d="M-270 -320 C-330 -380 -420 -330 -400 -420 C-396 -470 -350 -500 -310 -470" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="M-270 -320 C-330 -380 -420 -330 -400 -420 C-396 -470 -350 -500 -310 -470" fill="none" stroke="{col}" stroke-width="23" stroke-linecap="round"/>'
              + part("M-322 -462 Q-340 -520 -296 -548 Q-262 -510 -290 -462 Z", mane[1], (-340, -548, -262, -460)))
        flow = "".join(f'<path d="M{200 - 40 * i} {-400 + 4 * i} Q{120 - 40 * i} {-470 + 18 * i} {50 - 40 * i} {-420 + 24 * i} Q{120 - 40 * i} {-420 + 14 * i} {190 - 40 * i} {-376} Z" fill="{mane[i % 2]}" stroke-width="5"/>' for i in range(4))
        return _apply_view_3q(f'<g transform="rotate(-13 -160 -20)">' + hl(-10, dk, 24) + fl(40, dk, 26) + tl + flow + hl(-120, col, 28) + T2 + det2 + collar + fl(150, col, 30) + hd + "</g>", (-30, -372), view)

    if pose == "charge":
        return _apply_view_3q(f'<g transform="rotate(7 0 -180)">' + far + far2 + tail + bodysvg + det + ank_l + sad + collar + hd + "</g>", (-14, -356), view)
    return _apply_view_3q(far + far2 + tail + bodysvg + det + ank_l + sad + collar + hd + roar_leg, (-20, -362), view, sx=0.84 if is_3q else 1.0, skew=-5.2 if is_3q else 0.0)

def simha(col="#d9a05a", mane=("#c8742a", "#8e4a1c"), step=0, leap=False, pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("lion_leap" if leap else "lion", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Alias for lion() — Durga/Chandika's hero Simha mount."""
    return lion(col=col, mane=mane, step=_v_fin(step, 0.0), leap=leap, pose=pose, view=view)


# ======================================================================= HAMSA (SWAN)
def _hamsa_front(saddle=True, pose="idle"):
    """frontal heraldic Hamsa swan: graceful subtle S-curved neck, 3-tier layered wing coverts, lotus-pad ripple, pearl-marigold garland & golden crown"""
    spread = 1.18 if pose in ("roar", "attack", "charge") else 1.0
    hgid = _nid("hhf")
    halo_ = (f'<defs><radialGradient id="{hgid}"><stop offset="0%" stop-color="#fff8d6" stop-opacity=".75"/>'
             f'<stop offset="55%" stop-color="#ffcf54" stop-opacity=".35"/><stop offset="100%" stop-color="#e8942a" stop-opacity="0"/></radialGradient></defs>'
             f'<circle cx="6" cy="-496" r="102" fill="url(#{hgid})" stroke="none"/>'
             f'<circle cx="6" cy="-496" r="70" fill="none" stroke="#ffcf6b" stroke-width="6.5" opacity=".88"/>')
    ripple = _lotus_ripple(0, 8, 215, 24, show_pad=True)
    legs = blg(-44, "#ef8c28", 1.06, top=-136, toe="#c86e1c", webbed=True) + blg(44, "#ef8c28", 1.06, top=-136, toe="#c86e1c", webbed=True)
    # 3-tier sculpted ivory wings with feathered primary tips & scalloped coverts
    def _fw(sgn):
        prim = "".join(
            f'<path d="M{sgn * (145 + i * 24) * spread:.0f} {-312 + i * 22:.0f} '
            f'Q{sgn * (238 + i * 20) * spread:.0f} {-346 + i * 28:.0f} {sgn * (284 - i * 8) * spread:.0f} {-292 + i * 32:.0f} '
            f'Q{sgn * (224 + i * 6) * spread:.0f} {-262 + i * 26:.0f} {sgn * (142 + i * 16) * spread:.0f} {-274 + i * 20:.0f} Z" '
            f'fill="#efe8d6" stroke="{INK}" stroke-width="4.5"/>'
            for i in range(4)
        )
        w1 = f"M{sgn * 54:.0f} -264 C{sgn * 144 * spread:.0f} -392 {sgn * 252 * spread:.0f} -348 {sgn * 268 * spread:.0f} -224 C{sgn * 204 * spread:.0f} -176 {sgn * 116 * spread:.0f} -178 {sgn * 62:.0f} -212 Z"
        w2 = f"M{sgn * 48:.0f} -252 C{sgn * 116 * spread:.0f} -336 {sgn * 202 * spread:.0f} -306 {sgn * 214 * spread:.0f} -220 C{sgn * 160 * spread:.0f} -190 {sgn * 98 * spread:.0f} -194 {sgn * 52:.0f} -216 Z"
        w3 = f"M{sgn * 46:.0f} -246 C{sgn * 94 * spread:.0f} -294 {sgn * 148 * spread:.0f} -278 {sgn * 156 * spread:.0f} -226 C{sgn * 118 * spread:.0f} -208 {sgn * 76 * spread:.0f} -210 {sgn * 48:.0f} -224 Z"
        cov_sc = "".join(f'<path d="M{sgn * (84 + k * 28) * spread:.0f} {-264 + r * 20:.0f} q{sgn * 12:.0f} 11 {sgn * 24:.0f} 0" fill="none" stroke="#cfc4ac" stroke-width="3.0" opacity=".78"/>' for r in range(2) for k in range(3))
        return prim + _lsh(w1, 6, 8, .18) + part(w1, "#f6f2e6", (-300, -400, 300, -170), shade=.22, light=.38) + part(w2, "#fbf8ee", (-240, -340, 240, -190), shade=.16, light=.36) + part(w3, "#faf2dc", (-180, -300, 180, -200), shade=.12, light=.34) + cov_sc
    wings = _fw(-1) + _fw(1)
    # Visible crimson-gold zari saddle bolster peeking behind shoulders
    sad_peek = (f'<path d="M-84 -286 Q0 -334 84 -286 L92 -238 Q0 -224 -92 -238 Z" fill="#b82e2e" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M-78 -284 Q0 -324 78 -284" fill="none" stroke="{GOLD}" stroke-width="8"/>') if saddle else ""
    # Sculpted rounded swan chest + graceful subtle S-curved neck + head
    neck_pts = [(0, -304), (-14, -366), (12, -432), (6, -492)]
    body, cid = U([blob([(-102, -238), (-78, -326), (0, -348), (78, -326), (102, -238), (82, -148), (0, -122), (-82, -148)]),
                   tube(neck_pts, [36, 25, 22, 22]),
                   blob([(-36, -502), (6, -544), (48, -502), (38, -464), (6, -456), (-26, -464)])],
                  "#fbf8ee", (-112, -550, 112, -118), shade=.20, light=.42)
    det = cl(cid,
        '<path d="M-66 -222 Q0 -142 66 -222" fill="none" stroke="#dcd3bc" stroke-width="4.5" opacity=".68"/>'
        '<path d="M-6 -356 Q-18 -406 8 -454" fill="none" stroke="#d4cab4" stroke-width="4.5" opacity=".58"/>'
        + _sun_rim("M-78 -260 Q-44 -328 0 -342", "#faf2dc", 4.0, .82)
        + "".join(f'<path d="M{-62 + k * 28} {-218 + r * 24} q12 12 24 0" stroke="#d2cab4" stroke-width="3.2" opacity=".66"/>' for r in range(3) for k in range(5)))
    neckl = "".join(f'<circle cx="{-44 + i * 18}" cy="{-332 + 16 * math.sin(i / 5 * math.pi):.0f}" r="{7.2 if i % 2 else 6.2}" fill="{"#fffaf0" if i % 2 else "#e8941e"}" stroke="{INK}" stroke-width="2.5"/>' for i in range(6)) + _tbell(0, -302, 0.72)
    crest = f'<path d="M-26 -528 L-16 -570 L-2 -536 L6 -580 L14 -536 L28 -570 L38 -528 Z" fill="#f0c24e" stroke="{INK}" stroke-width="5"/><circle cx="6" cy="-542" r="5.5" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
    beak = f'<path d="M-12 -486 Q6 -498 24 -486 L6 -446 Z" fill="#ee8a28" stroke="{INK}" stroke-width="4.8"/><circle cx="6" cy="-492" r="6" fill="{INK}" stroke="none"/>'
    eyes = eye(-14, -504, 6.2, "swan") + eye(26, -504, 6.2, "swan")
    return ripple + halo_ + legs + wings + sad_peek + body + det + neckl + crest + beak + eyes, (0, -330)

def hamsa(saddle=True, pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("hamsa", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose, saddle=saddle)
    if view == "front":
        return _hamsa_front(saddle=saddle, pose=pose)
    is_3q = _is_three_quarter(view)
    ripple = _lotus_ripple(0, 8, 240, 26, show_pad=True)
    # Far webbed leg + near webbed leg (proper webbed orange swan feet!)
    legs = blg(-24 if is_3q else -38, "#c86e1c", 1.05, top=-140, toe="#9a4e10", webbed=True) + blg(36 if is_3q else 32, "#ef8c28", 1.1, top=-140, toe="#c86e1c", webbed=True)
    # Far wing peeking behind back in 3/4 view for unmistakable 2.5D depth
    far_wing = ""
    if is_3q:
        fw_d = "M-148 -282 C-92 -414 48 -404 134 -336 C122 -286 78 -254 -14 -250 C-88 -248 -130 -258 -148 -282 Z"
        far_wing = _lsh(fw_d, 6, 8, .18) + part(fw_d, "#e8e0cc", (-156, -420, 142, -246), shade=.26, light=.24)
    # Layered rounded tail feathers
    tail = (part("M-220 -226 Q-324 -256 -356 -326 Q-294 -314 -240 -296 Z", "#efe8d6", (-356, -326, -220, -226), shade=.22)
            + part("M-218 -204 Q-306 -222 -334 -274 Q-278 -270 -230 -256 Z", "#fbf8ee", (-334, -274, -218, -204), shade=.18))
    # Merged graceful body + deeply S-curved neck + head silhouette
    neck_d = ("M96 -308 C178 -364 146 -444 176 -506 C192 -538 228 -544 246 -514 C254 -494 238 -466 226 -436 C244 -348 184 -246 156 -222 Z")
    _u, _c = U(["M-230 -230 Q-250 -330 -100 -340 Q60 -350 140 -300 Q220 -250 150 -160 Q60 -110 -100 -130 Q-210 -150 -230 -230 Z",
                neck_d,
                "M196 -534 Q204 -578 252 -566 L322 -538 Q332 -524 316 -516 L252 -502 Q206 -494 196 -534 Z"],
               "#fbf8ee", (-250, -580, 332, -110), shade=.20, light=.44)
    body = _u + cl(_c,
        '<path d="M60 -300 Q130 -340 154 -420 Q176 -380 196 -330 Q154 -280 100 -250 Z" fill="#efe8d4" stroke="none" opacity=".56"/>'
        '<path d="M-210 -170 Q0 -110 160 -180 V-100 H-250 Z" fill="#e6dec6" opacity=".50" stroke="none"/>'
        '<path d="M168 -476 C194 -444 216 -406 202 -356" stroke="#c8c0aa" stroke-width="5" opacity=".62"/>'
        + _sun_rim("M174 -470 C176 -522 214 -536 246 -518", "#faf2dc", 4.2, .86)
        + "".join(f'<path d="M{-150 + k * 34 + (r % 2) * 16} {-176 + r * 22} q14 12 28 0" stroke="#d2cab4" stroke-width="3" opacity=".62"/>' for r in range(2) for k in range(8)))

    # Sculpted 4-tier layered swan wing coverts (slotted primaries + outer + mid + scalloped shoulder coverts)
    w_rot = -22 if pose in ("roar", "attack", "charge") else 0
    w_prim = "".join(
        f'<path d="M{-144 - i * 16} {-236 - i * 10} Q{-218 - i * 14} {-262 - i * 14} {-246 - i * 10} {-222 - i * 8} Q{-198 - i * 10} {-206 - i * 6} {-140 - i * 12} {-214 - i * 6} Z" fill="#efe8d6" stroke="{INK}" stroke-width="4.2"/>'
        for i in range(4)
    )
    w_outer = "M-196 -246 C-150 -362 12 -356 112 -306 C136 -252 96 -192 12 -182 C-86 -170 -158 -196 -196 -246 Z"
    w_mid = "M-164 -248 C-110 -322 16 -318 86 -280 C100 -244 66 -210 8 -206 C-68 -202 -130 -216 -164 -248 Z"
    w_cov = "M-112 -256 C-66 -302 24 -300 72 -270 C66 -244 30 -230 -22 -230 C-68 -230 -98 -240 -112 -256 Z"
    wing_inner = (w_prim + _lsh(w_outer, 7, 10, .20)
                  + part(w_outer, "#f6f2e6", (-200, -364, 138, -178), shade=.22, light=.38)
                  + "".join(f'<path d="M{-152 + i * 36} {-218 + 6 * math.sin(i)} Q{-120 + i * 36} {-188} {-176 + i * 36} {-196}" fill="none" stroke="#c8bfa8" stroke-width="3.6" opacity=".78"/>' for i in range(6))
                  + _lsh(w_mid, 5, 6, .15) + part(w_mid, "#fbf8ee", (-166, -324, 102, -204), shade=.18, light=.36)
                  + "".join(f'<path d="M{-134 + i * 30} {-236 + 5 * math.cos(i)} q13 13 26 0" fill="none" stroke="#d0c6ae" stroke-width="3.2" opacity=".76"/>' for i in range(6))
                  + _lsh(w_cov, 4, 5, .14) + part(w_cov, "#faf2dc", (-114, -304, 74, -228), shade=.16, light=.36)
                  + _sun_rim("M-178 -254 C-136 -348 12 -346 98 -302", "#faf2dc", 4.8, .90)
                  + "".join(f'<path d="M{-106 + i * 26 + (r % 2) * 10} {-272 + r * 18} q11 14 22 0" fill="#f6f0de" stroke="#b8ae96" stroke-width="2.8" opacity=".86"/>'
                            f'<path d="M{-103 + i * 26 + (r % 2) * 10} {-274 + r * 18} q8 9 16 0" fill="none" stroke="#faf2dc" stroke-width="1.8" opacity=".82"/>'
                            for r in range(2) for i in range(5)))
    wing = f'<g transform="rotate({w_rot} 40 -260)">{wing_inner}</g>' if w_rot else wing_inner

    # Sculpted orange beak with dark knob & subtle specular line
    beak = (f'<path d="M254 -546 L338 -530 Q342 -522 334 -517 L254 -512 Z" fill="#ee8a28" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M260 -529 H328" stroke="#a85a1c" stroke-width="3"/>'
            f'<path d="M262 -540 L326 -528" stroke="#ffc684" stroke-width="3" opacity=".8"/>'
            f'<path d="M250 -548 Q260 -556 268 -544 Q258 -540 250 -544 Z" fill="{INK}" stroke="none"/>')

    crest_d = "M204 -552 L212 -596 L226 -560 L240 -604 L252 -560 L268 -592 L270 -552 Z"
    crest = _lsh(crest_d, 4, 5, .20) + f'<path d="{crest_d}" fill="#f0c24e" stroke="{INK}" stroke-width="5.5"/><circle cx="240" cy="-566" r="6" fill="#c0392b" stroke="{INK}" stroke-width="3"/>'
    neckl = (_sacred_garland([(176 + 8 * math.sin(i * .7) + i * 3, -418 + i * 15) for i in range(7)], kind="mixed", bell_sc=0.62, bell_step=3)
             + _tbell(196, -326, 0.68))
    sad = (_jhul(-114, -334, 74, -228, "#b82e2e")
           + "".join(_tbell(-94 + i * 44, -220 + 8 * math.sin(i / 4 * math.pi), 0.64) if i % 2 == 1 else _tassel(-94 + i * 44, -224 + 8 * math.sin(i / 4 * math.pi), "#b82e2e", GOLD, 20) for i in range(5))) if saddle else ""
    stalk = ('<path d="M318 -520 Q262 -504 236 -464 Q214 -404 150 -354" fill="none" stroke="#2a1d3a" stroke-width="10" stroke-linecap="round"/>'
             '<path d="M318 -520 Q262 -504 236 -464 Q214 -404 150 -354" fill="none" stroke="#4f9a5a" stroke-width="5" stroke-linecap="round"/>'
             '<path d="M232 -452 q-30 -6 -34 -30 q28 4 34 30 Z" fill="#4f9a5a" stroke-width="4"/>'
             '<path d="M318 -520 q22 -10 20 -34 q-24 6 -20 34 Z M318 -520 q-6 -26 8 -40 q12 20 -8 40 Z M318 -520 q-22 -18 -10 -34 q18 10 10 34 Z" fill="#f49ec0" stroke-width="3.5"/>')
    hgid = _nid("hh")
    halo_ = (f'<defs><radialGradient id="{hgid}"><stop offset="0%" stop-color="#fff8d6" stop-opacity=".75"/>'
             f'<stop offset="55%" stop-color="#ffcf54" stop-opacity=".35"/><stop offset="100%" stop-color="#e8942a" stop-opacity="0"/></radialGradient></defs>'
             f'<circle cx="240" cy="-526" r="106" fill="url(#{hgid})" stroke="none"/>'
             f'<circle cx="240" cy="-526" r="74" fill="none" stroke="#ffcf6b" stroke-width="7" opacity=".88"/>'
             f'<circle cx="240" cy="-526" r="64" fill="none" stroke="#fff6d0" stroke-width="2.8" stroke-dasharray="5 9" opacity=".88"/>')
    return _apply_view_3q(ripple + halo_ + far_wing + legs + tail + body + wing + sad + neckl + crest + beak + (stalk if saddle else "") + eye(244, -538, 7.5, "swan"), (-10, -330), view, sx=0.84 if is_3q else 1.0, skew=-4.6 if is_3q else 0.0)

# ======================================================================= BOVINE (NANDI & MAHISHA)
def _bovine(wh, hoof, hornc, nandi):
    """anatomically sculpted bull/buffalo body: barrel torso, muscular hump/shoulder, angled tapered hind legs with
    distinct stifle & hock, forelegs with carpal knee & slim cannon, deep sculpted dewlap folds, cloven hooves with dewclaws"""
    dk = mix(wh, "#1a1030", .28)
    lt = mix(wh, "#faf2dc", .55)
    TORSO = blob([(-254, -296), (-244, -372), (-170, -396), (-60, -392), (24, -402), (76, -438), (138, -428),
                  (196, -396), (244, -368), (260, -308), (248, -228), (206, -172), (146, -152), (86, -172),
                  (36, -198), (-64, -198), (-134, -180), (-202, -194), (-248, -234)])
    HEAD = blob([(220, -386), (272, -412), (332, -394), (368, -330), (374, -260), (344, -222), (294, -226), (248, -252), (224, -302)])
    # Deeper, sculptural muscular dewlap for Nandi sweeping from throat down to brisket
    DEW = (blob([(174, -278), (246, -254), (284, -206), (258, -148), (206, -138), (168, -176)]) if nandi
           else blob([(198, -278), (252, -248), (242, -196), (196, -198)]))
    HUMP = blob([(-34, -388), (4, -482), (78, -488), (122, -422), (86, -392)]) if nandi else blob([(2, -390), (46, -426), (118, -414), (136, -392)])

    far_fl = tube([(72, -304), (88, -214), (72, -134), (76, -72), (74, -40)], [38, 25, 17, 13, 15])
    far_hl = tube([(-102, -326), (-86, -242), (-128, -148), (-118, -82), (-116, -40)], [48, 32, 18, 13, 15])
    near_fl = tube([(150, -314), (168, -220), (150, -134), (154, -72), (152, -40)], [44, 28, 19, 14, 16])
    near_hl = tube([(-184, -336), (-166, -244), (-216, -148), (-204, -82), (-202, -40)], [56, 36, 20, 14, 16])

    far, _ = U([far_fl, far_hl], mix(wh, "#1a1030", .22), (-250, -340, 160, 0), shade=.14, light=.12)
    near, cid = U([TORSO, HEAD, DEW, HUMP, near_fl, near_hl], wh, (-270, -496, 380, 0), shade=.22, light=.38)
    hv = "".join(hoofp(x, hoof, 18, 42) for x in (74, -116, 152, -202))

    det = cl(cid,
        f'<path d="M-240 -400 H260 V-360 Q0 -350 -240 -362 Z" fill="{mix(wh, "#2a1d3a", .3)}" opacity=".22" stroke="none"/>'
        f'<path d="M-230 -350 C-206 -300 -196 -254 -176 -218" stroke="{dk}" stroke-width="5.5" opacity=".52"/>'
        f'<path d="M-196 -380 C-170 -330 -160 -280 -176 -230" stroke="{lt}" stroke-width="11" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M120 -398 C170 -358 188 -296 174 -216" stroke="{dk}" stroke-width="5.5" opacity=".52"/>'
        f'<path d="M110 -420 C160 -398 200 -358 214 -308" stroke="{lt}" stroke-width="11" opacity=".52" stroke-linecap="round"/>'
        f'<path d="M-64 -200 Q36 -190 120 -176" stroke="{dk}" stroke-width="5" opacity=".58"/>'
        f'<path d="M150 -330 Q196 -300 208 -250 M176 -350 Q226 -318 236 -262" stroke="{dk}" stroke-width="4.5" opacity=".46"/>'
        # Rich 3-fold sculptural muscular dewlap ridges + highlights
        f'<path d="M214 -268 Q254 -226 236 -156 M190 -256 Q226 -216 208 -150 M240 -250 Q272 -214 256 -166" stroke="{dk}" stroke-width="5.0" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M222 -260 Q254 -222 240 -164 M198 -248 Q226 -212 214 -158" stroke="{lt}" stroke-width="5.0" opacity=".68" stroke-linecap="round"/>'
        f'<path d="M56 -436 Q98 -460 140 -424" stroke="{lt}" stroke-width="10" opacity=".58" stroke-linecap="round"/>'
        + _sun_rim("M-230 -366 C-160 -396 -50 -392 12 -472 C48 -490 96 -458 134 -424", "#fff8e8" if nandi else "#b4bdd4", 4.5, .78 if nandi else .45)
        # Sculpted bovine cheekbone, nasal-bridge highlight, ribcage sweeps & carpal/hock tendon articulation
        + f'<path d="M270 -386 Q312 -368 344 -310" stroke="{lt}" stroke-width="7.0" opacity=".66" stroke-linecap="round"/>'
        + f'<path d="M254 -304 Q282 -280 314 -282" stroke="{dk}" stroke-width="4.4" opacity=".54" stroke-linecap="round"/>'
        + f'<path d="M-24 -328 q10 42 -2 86 M14 -322 q12 38 2 78 M52 -316 q12 34 4 70" stroke="{dk}" stroke-width="3.6" opacity=".34"/>'
        + f'<path d="M148 -216 Q162 -174 150 -132 M-186 -234 Q-208 -188 -206 -144" stroke="{lt}" stroke-width="6.0" opacity=".54" stroke-linecap="round"/>'
        + _crayon_grain([(-208, -310, 24, 12), (-182, -264, 24, 12), (132, -310, 22, 12), (156, -262, 22, 12)], dk, .36, 2.8)
        + f'<path d="M140 -136 Q152 -126 166 -136 M-220 -148 Q-204 -138 -190 -148" stroke="{dk}" stroke-width="4.6" opacity=".62"/>')
    return far, near, det, hv

def _tbell(bx, by, sc=1.0):
    """ornate chased golden temple bell (ghanta) with suspension loop, waist rib, warm-ivory specular & articulated clapper"""
    return (f'<g transform="translate({bx:.0f} {by:.0f}) scale({sc:.2f})">'
            f'<circle cx="0" cy="-12" r="4.8" fill="none" stroke="{INK}" stroke-width="3.4"/>'
            f'<circle cx="0" cy="-12" r="4.8" fill="none" stroke="{GOLD}" stroke-width="2.0"/>'
            f'<path d="M0 -8 v6" stroke="{GOLD}" stroke-width="4.2"/>'
            f'<path d="M-11 8 Q0 -12 11 8 L17 22 Q0 28 -17 22 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M-14 19 Q0 24 14 19" fill="none" stroke="#965e12" stroke-width="3.0" opacity=".82"/>'
            f'<path d="M-12 14 Q0 18 12 14" fill="none" stroke="#b87e18" stroke-width="2.4"/>'
            f'<path d="M-7 8 Q-3 -6 1 5" fill="none" stroke="#faf2dc" stroke-width="3.2" opacity=".92" stroke-linecap="round"/>'
            f'<circle cx="0" cy="26" r="4.8" fill="#c88a1e" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="-1.3" cy="24.8" r="1.4" fill="#faf2dc" stroke="none"/></g>')

def _nandi_front(pose="idle"):
    """iconic temple-sanctum frontal Nandi: symmetrical lyre-curved horns with ornate brass horn-caps (shringa-kalasha),
    sculpted brow & cheeks, sacred vibhuti Tripundra & vermilion tilak, diamond-zari jhul cape, muscular dewlap,
    layered rudraksha & marigold bell garlands, and sculpted golden hoof-bands"""
    wh = "#bcc2d2"; dk = mix(wh, "#1a1030", .28); lt = "#f4f2ec"
    head_y = 26 if pose in ("charge", "attack") else (-14 if pose == "roar" else 0)
    expr = "fierce" if pose in ("charge", "attack", "roar") else "noble"
    # Symmetrical lyre-curved horns firmly socketed into brow bosses with ornate brass horn-caps & tassels
    def _fhorn(sgn):
        return (f'<path d="M{sgn * 42} {-396 + head_y} C{sgn * 116} {-436 + head_y} {sgn * 138} {-514 + head_y} {sgn * 86} {-566 + head_y} '
                f'C{sgn * 102} {-512 + head_y} {sgn * 84} {-456 + head_y} {sgn * 32} {-424 + head_y} Z" fill="#7a685c" stroke="{INK}" stroke-width="6"/>'
                f'<path d="M{sgn * 54} {-410 + head_y} C{sgn * 104} {-446 + head_y} {sgn * 120} {-500 + head_y} {sgn * 92} {-538 + head_y}" fill="none" stroke="#cabaa8" stroke-width="3.8" opacity=".80" stroke-linecap="round"/>'
                f'<path d="M{sgn * 70} {-434 + head_y} l{sgn * 14} 12 M{sgn * 90} {-464 + head_y} l{sgn * 16} 8 M{sgn * 98} {-496 + head_y} l{sgn * 14} 4" stroke="#423228" stroke-width="2.6" opacity=".64"/>'
                # Sculpted burnished brass horn-tip cap (shringa-kalasha) with double chased collar & specular sheen
                f'<path d="M{sgn * 104} {-516 + head_y} C{sgn * 106} {-540 + head_y} {sgn * 97} {-556 + head_y} {sgn * 86} {-570 + head_y} '
                f'C{sgn * 90} {-550 + head_y} {sgn * 86} {-534 + head_y} {sgn * 81} {-522 + head_y} Z" fill="#d89e28" stroke="{INK}" stroke-width="3.8"/>'
                f'<path d="M{sgn * 96} {-522 + head_y} C{sgn * 98} {-538 + head_y} {sgn * 93} {-550 + head_y} {sgn * 87} {-560 + head_y}" fill="none" stroke="#f7e4a4" stroke-width="3.0" opacity=".88" stroke-linecap="round"/>'
                f'<path d="M{sgn * 79} {-522 + head_y} Q{sgn * 93} {-513 + head_y} {sgn * 107} {-517 + head_y}" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>'
                f'<path d="M{sgn * 79} {-522 + head_y} Q{sgn * 93} {-513 + head_y} {sgn * 107} {-517 + head_y}" fill="none" stroke="{GOLD}" stroke-width="5.6" stroke-linecap="round"/>'
                f'<path d="M{sgn * 83} {-533 + head_y} Q{sgn * 94} {-527 + head_y} {sgn * 103} {-531 + head_y}" fill="none" stroke="#9c6414" stroke-width="2.6" stroke-linecap="round"/>'
                f'<circle cx="{sgn * 86}" cy="{-572 + head_y}" r="6.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
                f'<circle cx="{sgn * 86 - sgn * 1.6:.1f}" cy="{-573.8 + head_y:.1f}" r="2.0" fill="#faf2dc" stroke="none"/>'
                # Base & mid embossed brass horn rings + delicate silk tassel
                f'<path d="M{sgn * 40} {-400 + head_y} Q{sgn * 54} {-416 + head_y} {sgn * 42} {-426 + head_y}" fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
                f'<path d="M{sgn * 84} {-454 + head_y} Q{sgn * 100} {-464 + head_y} {sgn * 108} {-450 + head_y}" fill="none" stroke="{GOLD}" stroke-width="7.0" stroke-linecap="round"/>'
                + _tassel(sgn * 104, -448 + head_y, "#c83228", GOLD, 18))
    horns = _fhorn(-1) + _fhorn(1)
    # Enriched crimson-gold diamond-zari jhul cape peeking behind hump & shoulders
    jh_peek = _jhul_front_cape(148, -446, -340, "#b82e2e", GOLD, 0.78)
    ears = (f'<path d="M-66 {-390 + head_y} Q-132 {-408 + head_y} -140 {-360 + head_y} Q-104 {-344 + head_y} -64 {-362 + head_y} Z" fill="{wh}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-76 {-384 + head_y} Q-118 {-394 + head_y} -124 {-364 + head_y} Q-98 {-356 + head_y} -72 {-368 + head_y} Z" fill="#e6bcb0" stroke="none"/>'
            f'<path d="M-84 {-376 + head_y} Q-104 {-378 + head_y} -114 {-366 + head_y}" fill="none" stroke="#c28e82" stroke-width="2.6" opacity=".68"/>'
            f'<path d="M66 {-390 + head_y} Q132 {-408 + head_y} 140 {-360 + head_y} Q104 {-344 + head_y} 64 {-362 + head_y} Z" fill="{wh}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M76 {-384 + head_y} Q118 {-394 + head_y} 124 {-364 + head_y} Q98 {-356 + head_y} 72 {-368 + head_y} Z" fill="#e6bcb0" stroke="none"/>'
            f'<path d="M84 {-376 + head_y} Q104 {-378 + head_y} 114 {-366 + head_y}" fill="none" stroke="#c28e82" stroke-width="2.6" opacity=".68"/>')
    hump = blob([(-76, -390), (0, -496), (76, -390), (54, -360), (-54, -360)])
    torso = blob([(-134, -340), (0, -374), (134, -340), (140, -210), (96, -152), (0, -138), (-96, -152), (-140, -210)])
    lf = tube([(-84, -264), (-92, -162), (-86, -86), (-86, -40)], [42, 28, 19, 16])
    rf = tube([(84, -264), (92, -162), (86, -86), (86, -40)], [42, 28, 19, 16])
    dew = blob([(-56, -280), (56, -280), (44, -138), (0, -118), (-44, -138)])
    head = blob([(-72, -404 + head_y), (0, -438 + head_y), (72, -404 + head_y), (64, -304 + head_y), (40, -258 + head_y), (-40, -258 + head_y), (-64, -304 + head_y)])
    body, cid = U([hump, torso, lf, rf, dew, head], wh, (-150, -504, 150, 0), shade=.22, light=.40)
    det = cl(cid,
        # Sculpted muscular pectoral cleft, deltoid shoulder swells, brisket & dewlap folds
        f'<path d="M-118 -276 Q-58 -216 0 -238 Q58 -216 118 -276" stroke="{dk}" stroke-width="6.2" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M-104 -296 Q-56 -258 -16 -268 M104 -296 Q56 -258 16 -268" stroke="{lt}" stroke-width="8.0" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M-126 -300 C-132 -254 -122 -208 -104 -180 M126 -300 C132 -254 122 -208 104 -180" stroke="{dk}" stroke-width="5.0" opacity=".54" stroke-linecap="round"/>'
        f'<path d="M-32 -254 Q-16 -192 0 -126 M32 -254 Q16 -192 0 -126 M0 -244 V-128" stroke="{dk}" stroke-width="4.8" opacity=".58" stroke-linecap="round"/>'
        f'<path d="M-14 -248 Q-4 -192 0 -138 M14 -248 Q4 -192 0 -138" stroke="{lt}" stroke-width="5.2" opacity=".74" stroke-linecap="round"/>'
        # Articulated foreleg carpal knees, shin tendons & sunlit front highlights
        f'<path d="M-104 -162 Q-88 -150 -74 -162 M74 -162 Q88 -150 104 -162" stroke="{dk}" stroke-width="4.6" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M-98 -144 V-82 M98 -144 V-82" stroke="{dk}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
        f'<path d="M-84 -192 V-86 M84 -192 V-86" stroke="{lt}" stroke-width="5.5" opacity=".66" stroke-linecap="round"/>'
        # Sunlit hump crown + sculpted cheekbone, jawline & brow-plane contour separating head cleanly from hump
        f'<path d="M-46 -430 Q0 -482 46 -430" stroke="{lt}" stroke-width="8.5" opacity=".68" stroke-linecap="round"/>'
        f'<path d="M-66 {-396 + head_y} Q0 {-430 + head_y} 66 {-396 + head_y}" stroke="{dk}" stroke-width="4.2" opacity=".52"/>'
        f'<path d="M-60 {-318 + head_y} Q-50 {-276 + head_y} -34 {-264 + head_y} M60 {-318 + head_y} Q50 {-276 + head_y} 34 {-264 + head_y}" stroke="{dk}" stroke-width="4.5" opacity=".56" stroke-linecap="round"/>'
        f'<path d="M-54 {-356 + head_y} Q-34 {-372 + head_y} -14 {-358 + head_y} M54 {-356 + head_y} Q34 {-372 + head_y} 14 {-358 + head_y}" stroke="{lt}" stroke-width="5.8" opacity=".80" stroke-linecap="round"/>'
        f'<path d="M0 {-358 + head_y} V{-306 + head_y}" stroke="{lt}" stroke-width="7.4" opacity=".68" stroke-linecap="round"/>'
        + _crayon_grain([(-112, -238, 22, 16), (90, -238, -22, 16), (-98, -124, 16, 12), (82, -124, -16, 12)], dk, .36, 2.8))
    hv = hoofp(-86, "#4a3a30", 19, 42) + hoofp(86, "#4a3a30", 19, 42)
    ank = _hoof_anklet(-86, -54, 22, GOLD, bell=True, gem="#c83228") + _hoof_anklet(86, -54, 22, GOLD, bell=True, gem="#c83228")
    # Layered rudraksha mala + sacred marigold garland + 5 golden temple bells across chest
    rudra_pts = [(-86 + i * 21.5, -282 + 38 * math.sin(i / 8 * math.pi)) for i in range(9)]
    mari_pts = [(-94 + i * 23.5, -268 + 56 * math.sin(i / 8 * math.pi)) for i in range(9)]
    garland = (_sacred_garland(rudra_pts, kind="rudraksha")
               + _sacred_garland(mari_pts, kind="marigold")
               + _tbell(-66, -238, 0.86) + _tbell(-32, -214, 0.96) + _tbell(0, -206, 1.08) + _tbell(32, -214, 0.96) + _tbell(66, -238, 0.86))
    # Sculpted velvety bovine muzzle with curved nostril flares, philtrum cleft & gentle mouth
    snout = (f'<path d="M-40 {-282 + head_y} C-42 {-308 + head_y} -20 {-316 + head_y} 0 {-314 + head_y} '
             f'C20 {-316 + head_y} 42 {-308 + head_y} 40 {-282 + head_y} C38 {-258 + head_y} 18 {-252 + head_y} 0 {-254 + head_y} '
             f'C-18 {-252 + head_y} -38 {-258 + head_y} -40 {-282 + head_y} Z" fill="#debcb0" stroke="{INK}" stroke-width="5.5"/>'
             f'<path d="M-26 {-298 + head_y} Q0 {-308 + head_y} 26 {-298 + head_y}" fill="none" stroke="#f7e4da" stroke-width="4.2" opacity=".86" stroke-linecap="round"/>'
             f'<path d="M-24 {-288 + head_y} Q-16 {-296 + head_y} -9 {-286 + head_y} Q-14 {-276 + head_y} -23 {-280 + head_y} Z" fill="#2a1c28" stroke="#8a5a52" stroke-width="1.8"/>'
             f'<path d="M24 {-288 + head_y} Q16 {-296 + head_y} 9 {-286 + head_y} Q14 {-276 + head_y} 23 {-280 + head_y} Z" fill="#2a1c28" stroke="#8a5a52" stroke-width="1.8"/>'
             f'<path d="M0 {-280 + head_y} V{-266 + head_y} M-18 {-266 + head_y} Q0 {-260 + head_y} 18 {-266 + head_y}" fill="none" stroke="{INK}" stroke-width="3.0" opacity=".76" stroke-linecap="round"/>')
    # Sacred Shaiva forehead Tripundra (3 curved vibhuti ash bands + gold-ringed kumkum bindu + chandan dot)
    tripundra = (f'<path d="M-32 {-394 + head_y} Q0 {-402 + head_y} 32 {-394 + head_y} '
                 f'M-35 {-383 + head_y} Q0 {-391 + head_y} 35 {-383 + head_y} '
                 f'M-30 {-372 + head_y} Q0 {-380 + head_y} 30 {-372 + head_y}" fill="none" stroke="#6c6478" stroke-width="7.2" opacity=".46" stroke-linecap="round"/>'
                 f'<path d="M-32 {-394 + head_y} Q0 {-402 + head_y} 32 {-394 + head_y} '
                 f'M-35 {-383 + head_y} Q0 {-391 + head_y} 35 {-383 + head_y} '
                 f'M-30 {-372 + head_y} Q0 {-380 + head_y} 30 {-372 + head_y}" fill="none" stroke="#faf2dc" stroke-width="4.4" stroke-linecap="round"/>'
                 f'<circle cx="0" cy="{-386 + head_y}" r="8.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
                 f'<circle cx="0" cy="{-386 + head_y}" r="5.6" fill="#c83228" stroke="none"/>'
                 f'<circle cx="-1.5" cy="{-387.5 + head_y}" r="1.6" fill="#faf2dc" stroke="none"/>')
    # Braided crimson-and-gold temple halter (browband, cheek straps, twisted noseband) + hanging brass bells
    halter = (
        # Browband & poll anchor below horns
        f'<path d="M-54 {-398 + head_y} Q0 {-410 + head_y} 54 {-398 + head_y}" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        f'<path d="M-54 {-398 + head_y} Q0 {-410 + head_y} 54 {-398 + head_y}" fill="none" stroke="#a62826" stroke-width="6.4" stroke-linecap="round"/>'
        f'<path d="M-52 {-398 + head_y} Q0 {-410 + head_y} 52 {-398 + head_y}" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-dasharray="7 6" stroke-linecap="round"/>'
        # Braided cheek straps descending from temples to muzzle rings
        f'<path d="M-58 {-394 + head_y} Q-56 {-346 + head_y} -44 {-304 + head_y} M58 {-394 + head_y} Q56 {-346 + head_y} 44 {-304 + head_y}" fill="none" stroke="{INK}" stroke-width="10.0" stroke-linecap="round"/>'
        f'<path d="M-58 {-394 + head_y} Q-56 {-346 + head_y} -44 {-304 + head_y} M58 {-394 + head_y} Q56 {-346 + head_y} 44 {-304 + head_y}" fill="none" stroke="#a62826" stroke-width="6.0" stroke-linecap="round"/>'
        f'<path d="M-58 {-392 + head_y} Q-56 {-346 + head_y} -44 {-304 + head_y} M58 {-392 + head_y} Q56 {-346 + head_y} 44 {-304 + head_y}" fill="none" stroke="{GOLD}" stroke-width="3.0" stroke-dasharray="6 6" stroke-linecap="round"/>'
        # Twisted braided noseband hugging upper muzzle
        f'<path d="M-44 {-304 + head_y} Q0 {-320 + head_y} 44 {-304 + head_y}" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
        f'<path d="M-44 {-304 + head_y} Q0 {-320 + head_y} 44 {-304 + head_y}" fill="none" stroke="#a62826" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="M-42 {-304 + head_y} Q0 {-320 + head_y} 42 {-304 + head_y}" fill="none" stroke="{GOLD}" stroke-width="3.4" stroke-dasharray="6 5" stroke-linecap="round"/>'
        # Brass halter cheek rings + hanging temple bells
        f'<circle cx="-44" cy="{-304 + head_y}" r="7.5" fill="none" stroke="{INK}" stroke-width="5.6"/>'
        f'<circle cx="-44" cy="{-304 + head_y}" r="7.5" fill="none" stroke="{GOLD}" stroke-width="3.2"/>'
        f'<circle cx="44" cy="{-304 + head_y}" r="7.5" fill="none" stroke="{INK}" stroke-width="5.6"/>'
        f'<circle cx="44" cy="{-304 + head_y}" r="7.5" fill="none" stroke="{GOLD}" stroke-width="3.2"/>'
        + _tbell(-48, -286 + head_y, 0.56) + _tbell(48, -286 + head_y, 0.56)
    )
    eye_expr = "fierce" if pose in ("charge", "attack", "roar") else "gentle"
    eyes = eye(-36, -342 + head_y, 11.8, "bull", expr=eye_expr) + eye(36, -342 + head_y, 11.8, "bull", expr=eye_expr)
    return jh_peek + horns + ears + body + det + hv + ank + garland + snout + halter + tripundra + eyes, (0, -474)

def nandi(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("nandi", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    if view == "front":
        return _nandi_front(pose=pose)
    is_3q = _is_three_quarter(view)
    expr = "fierce" if pose in ("charge", "attack", "roar") else "noble"
    wh = "#b8becf"   # luminous canon Nandi temple-stone alabaster-grey
    far, near, det, hv = _bovine(wh, "#4a3a30", "#6a5a50", True)
    # Graceful lyre-curved crescent horns (far + near) with ornate brass horn-caps (shringa-kalasha) & tassels
    horn_far = (f'<path d="M294 -398 C306 -466 346 -496 376 -472 C346 -454 328 -426 320 -394 Z" fill="#54463e" stroke="{INK}" stroke-width="5.8"/>'
                f'<path d="M348 -484 C362 -484 373 -480 380 -472 C368 -462 356 -455 346 -458 Z" fill="#d89e28" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M346 -482 Q346 -468 349 -458" fill="none" stroke="{GOLD}" stroke-width="4.6" stroke-linecap="round"/>'
                f'<circle cx="382" cy="-471" r="5.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="380.5" cy="-472.5" r="1.6" fill="#faf2dc" stroke="none"/>')
    horn = (f'<path d="M254 -396 C234 -468 272 -528 332 -524 C294 -482 286 -436 294 -398 Z" fill="#7a685c" stroke="{INK}" stroke-width="6.8"/>'
            f'<path d="M262 -408 C248 -454 274 -498 312 -512" fill="none" stroke="#c8b8a8" stroke-width="4.2" opacity=".82" stroke-linecap="round"/>'
            + "".join(f'<path d="M{254 + i * 3} {-416 - i * 16} l18 3" stroke="#3e3028" stroke-width="2.6" opacity=".62"/>' for i in range(5))
            # Sculpted burnished brass horn-tip cap (shringa-kalasha) + double chased collar + specular sheen + finial knop
            + f'<path d="M296 -520 C312 -528 326 -528 338 -524 C324 -510 314 -498 305 -486 Q296 -502 296 -520 Z" fill="#d89e28" stroke="{INK}" stroke-width="3.8"/>'
            + f'<path d="M304 -518 C314 -522 324 -522 332 -520" fill="none" stroke="#f7e4a4" stroke-width="3.0" opacity=".88" stroke-linecap="round"/>'
            + f'<path d="M295 -519 Q300 -503 307 -488" fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
            + f'<path d="M295 -519 Q300 -503 307 -488" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
            + f'<path d="M305 -518 Q309 -506 314 -495" fill="none" stroke="#9c6414" stroke-width="2.4" stroke-linecap="round"/>'
            + f'<circle cx="340" cy="-524" r="6.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
            + f'<circle cx="338" cy="-526" r="2.0" fill="#faf2dc" stroke="none"/>'
            + f'<path d="M256 -404 Q274 -394 292 -404" fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
            + f'<path d="M254 -448 Q272 -442 284 -448" fill="none" stroke="{GOLD}" stroke-width="6.2" stroke-linecap="round"/>'
            + _tassel(254, -446, "#c83228", GOLD, 18))
    # Sculpted velvety bovine snout with flared nostril & lip contour
    snout = (f'<ellipse cx="352" cy="-260" rx="28" ry="21" fill="#debcb0" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M334 -270 Q352 -278 368 -270" fill="none" stroke="#f7e4da" stroke-width="3.8" opacity=".84" stroke-linecap="round"/>'
             f'<path d="M342 -264 Q348 -270 355 -262 Q350 -254 342 -258 Z" fill="#2a1c28" stroke="#8a5a52" stroke-width="1.6"/>'
             f'<ellipse cx="364" cy="-261" rx="4.4" ry="3.4" fill="#2a1c28" stroke="none"/>'
             f'<path d="M336 -246 Q352 -242 368 -248" fill="none" stroke="{INK}" stroke-width="3.2" opacity=".74" stroke-linecap="round"/>')
    ear_d = "M244 -372 Q210 -400 198 -362 Q222 -350 246 -356 Z"
    ear = _lsh(ear_d, 5, 7, .22) + f'<path d="{ear_d}" fill="{wh}" stroke="{INK}" stroke-width="6"/><path d="M238 -368 Q216 -386 210 -364 Q224 -356 238 -360 Z" fill="#e8c0b4" stroke="none"/>'
    # Ornate temple bell garland (ghanta-mala) + rudraksha mala + marigold flower mala + jeweled breastband
    breastband = (f'<path d="M98 -388 Q174 -332 206 -222" fill="none" stroke="{INK}" stroke-width="16" opacity=".82"/>'
                  f'<path d="M98 -388 Q174 -332 206 -222" fill="none" stroke="{GOLD}" stroke-width="10"/>'
                  f'<path d="M102 -384 Q172 -330 202 -226" fill="none" stroke="#f7e4a4" stroke-width="3.0" opacity=".84"/>')
    rudra_mala = _sacred_garland([(248 - 14 * i, -320 + 13 * i + (4 if i % 2 else 0)) for i in range(8)], kind="rudraksha")
    garland = _sacred_garland([(260 - 15 * i, -302 + 13 * i + (6 if i % 2 else 0)) for i in range(8)], kind="marigold")
    bell = (_tbell(252, -278, 0.80) + _tbell(228, -244, 0.94) + _tbell(202, -214, 1.08)
            + _tbell(172, -208, 1.02) + _tbell(142, -224, 0.90) + _tbell(116, -252, 0.78))
    tail = (f'<path d="M-246 -330 Q-304 -300 -292 -198" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M-246 -330 Q-304 -300 -292 -198" fill="none" stroke="{wh}" stroke-width="10" stroke-linecap="round"/>'
            + part("M-292 -208 Q-314 -168 -290 -136 Q-268 -168 -280 -208 Z", "#4a3a30", (-314, -208, -268, -136)))
    # Full ornate crimson-gold jhul with diamond-zari embroidery border + hanging golden bells & tassels
    saddle = (_jhul(-98, -398, 104, -248, "#b82e2e")
              + "".join(_tbell(-82 + i * 26, -242 + 8 * math.sin(i / 7 * math.pi), 0.72) if i % 2 == 1 else _tassel(-82 + i * 26, -246 + 7 * math.sin(i / 7 * math.pi), "#b82e2e", GOLD, 26) for i in range(8)))
    # Sculpted golden hoof-bands on all four legs
    ank = (_hoof_anklet(74, -52, 18, GOLD, bell=False, gem="#c83228")
           + _hoof_anklet(-116, -52, 18, GOLD, bell=False, gem="#c83228")
           + _hoof_anklet(152, -54, 21, GOLD, bell=True, gem="#c83228")
           + _hoof_anklet(-202, -54, 21, GOLD, bell=True, gem="#c83228"))
    # Ornate Shaiva jeweled frontlet + sacred forehead Tripundra markings
    fr_d = "M296 -386 L326 -352 L296 -316 L268 -352 Z"
    frontlet = (_lsh(fr_d, 4, 6, .24)
                + f'<path d="{fr_d}" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/><path d="M296 -374 L314 -352 L296 -330 L278 -352 Z" fill="#f5d87a" stroke="{INK}" stroke-width="2.5"/>'
                + f'<path d="M284 -359 Q296 -363 308 -359 M282 -352 Q296 -356 310 -352 M284 -345 Q296 -349 308 -345" fill="none" stroke="#faf2dc" stroke-width="2.8" stroke-linecap="round"/>'
                + f'<circle cx="296" cy="-352" r="5.6" fill="#c83228" stroke="{INK}" stroke-width="2.2"/>'
                + f'<circle cx="294.5" cy="-353.5" r="1.6" fill="#faf2dc" stroke="none"/>'
                + f'<path d="M296 -316 v16" stroke="#c83228" stroke-width="5"/><path d="M290 -300 l6 -6 l6 6 l-6 20 z" fill="#c83228" stroke="{INK}" stroke-width="2.5"/>'
                + f'<path d="M268 -352 Q248 -376 234 -392 M326 -352 Q344 -346 356 -330" fill="none" stroke="{GOLD}" stroke-width="6.5"/>')
    # Braided crimson-and-gold halter straps around muzzle, cheek & poll + hanging brass temple bells
    halter_side = (
        # Poll & cheek braided strap
        f'<path d="M258 -394 Q286 -344 328 -282" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
        f'<path d="M258 -394 Q286 -344 328 -282" fill="none" stroke="#a62826" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="M258 -392 Q286 -344 328 -282" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-dasharray="7 6" stroke-linecap="round"/>'
        # Braided noseband curving over snout bridge
        f'<path d="M328 -282 Q350 -296 368 -284" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        f'<path d="M328 -282 Q350 -296 368 -284" fill="none" stroke="#a62826" stroke-width="6.4" stroke-linecap="round"/>'
        f'<path d="M328 -282 Q350 -296 368 -284" fill="none" stroke="{GOLD}" stroke-width="3.0" stroke-dasharray="6 5" stroke-linecap="round"/>'
        # Chin strap & brass cheek ring + hanging temple bells
        f'<path d="M284 -340 Q296 -296 326 -280" fill="none" stroke="#a62826" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="326" cy="-282" r="7.2" fill="none" stroke="{INK}" stroke-width="5.4"/>'
        f'<circle cx="326" cy="-282" r="7.2" fill="none" stroke="{GOLD}" stroke-width="3.0"/>'
        + _tbell(324, -264, 0.56) + _tbell(294, -304, 0.50)
    )
    eye_expr = "fierce" if pose in ("charge", "attack", "roar") else "gentle"
    nandi_eye = eye(330, -318, 12.6, "bull", expr=eye_expr) + (eye(362, -316, 7.8, "bull", expr=eye_expr) if is_3q else "")
    if pose in ("charge", "attack"):
        head_grp = f'<g transform="rotate(14 230 -320)">{horn_far}{horn}{ear}{snout}{halter_side}{frontlet}{nandi_eye}</g>'
        core = far + tail + near + det + hv + ank + breastband + saddle + rudra_mala + garland + bell + head_grp
        return _apply_view_3q(f'<g transform="translate(0 6) rotate(4 -190 0)">{core}</g>', (0, -396), view)
    core = far + tail + horn_far + near + det + hv + ank + breastband + saddle + horn + ear + snout + halter_side + rudra_mala + garland + bell + frontlet + nandi_eye
    if pose == "roar":
        return _apply_view_3q(f'<g transform="rotate(-4 -180 0)">{core}</g>', (0, -404), view)
    return _apply_view_3q(core, (0, -400), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)

def _mahisha_front(pose="idle"):
    """frontal Yama/Varahi Mahisha water-buffalo: broad muscular chest, wide sweeping ribbed crescent horns,
    gleaming golden nose ring, crimson-gold zari jhul trappings & hanging temple bells"""
    col = "#464c5e"; dk = mix(col, "#1a1030", .30); lt = "#828aa0"
    HC, HD = "#e8dcc2", "#8e7e62"
    # Wide sweeping ribbed water-buffalo horns curving outward & upward symmetrically
    def _mhorn(sgn):
        pts = [(sgn * 48, -398), (sgn * 118, -424), (sgn * 182, -412), (sgn * 214, -454), (sgn * 188, -504)]
        hd = tube(pts, [30, 26, 21, 14, 5])
        ribs = "".join(
            f'<path d="M{sgn * rx} {ry - 14} L{sgn * (rx - 4)} {ry + 14}" stroke="{HD}" stroke-width="3.4" opacity=".82"/>'
            for rx, ry in ((76, -408), (104, -418), (132, -422), (160, -416), (186, -428), (202, -456))
        )
        hi = f'<path d="M{sgn * 62} -412 C{sgn * 124} -434 {sgn * 178} -426 {sgn * 204} -462" fill="none" stroke="#faf2dc" stroke-width="4.2" opacity=".76" stroke-linecap="round"/>'
        ring = f'<path d="M{sgn * 54} -384 Q{sgn * 68} -404 {sgn * 56} -418" fill="none" stroke="{GOLD}" stroke-width="7"/>'
        return _lsh(hd, sgn * 5, 7, .22) + part(hd, HC, (-228, -516, 228, -370), shade=.24, light=.36) + ribs + hi + ring
    horns = _mhorn(-1) + _mhorn(1)
    # Crimson-gold jhul cape peeking over massive shoulders with hanging temple bells
    jh_peek = (f'<path d="M-174 -326 Q-140 -438 0 -462 Q140 -438 174 -326 Q122 -296 0 -304 Q-122 -296 -174 -326 Z" fill="#a82428" stroke="{INK}" stroke-width="5.5"/>'
               f'<path d="M-162 -330 Q0 -436 162 -330" fill="none" stroke="{GOLD}" stroke-width="9.5"/>'
               f'<path d="M-152 -320 Q0 -420 152 -320" fill="none" stroke="#fff1b8" stroke-width="3" opacity=".82"/>'
               + _tbell(-160, -308, 0.80) + _tbell(160, -308, 0.80))
    ears = (f'<path d="M-68 -378 Q-134 -396 -144 -352 Q-108 -334 -66 -352 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-76 -372 Q-118 -382 -124 -356 Q-100 -346 -74 -358 Z" fill="#7a6870" stroke="none"/>'
            f'<path d="M68 -378 Q134 -396 144 -352 Q108 -334 66 -352 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M76 -372 Q118 -382 124 -356 Q100 -346 74 -358 Z" fill="#7a6870" stroke="none"/>')
    # Broad muscular buffalo torso & heavy brisket chest
    hump = blob([(-90, -378), (0, -456), (90, -378), (66, -344), (-66, -344)])
    torso = blob([(-158, -330), (-118, -384), (0, -396), (118, -384), (158, -330), (164, -198), (112, -138), (0, -124), (-112, -138), (-164, -198)])
    lf = tube([(-96, -256), (-106, -158), (-98, -84), (-98, -40)], [48, 32, 21, 18])
    rf = tube([(96, -256), (106, -158), (98, -84), (98, -40)], [48, 32, 21, 18])
    head_y = 26 if pose in ("charge", "attack") else (-10 if pose == "roar" else 0)
    head = blob([(-76, -392 + head_y), (0, -424 + head_y), (76, -392 + head_y), (68, -296 + head_y), (44, -248 + head_y), (-44, -248 + head_y), (-68, -296 + head_y)])
    body, cid = U([hump, torso, lf, rf, head], col, (-176, -468, 176, 0), shade=.26, light=.34)
    det = cl(cid,
        # Broad muscular pectoral cleft & sculpted brisket folds
        f'<path d="M-116 -272 Q-52 -224 0 -248 Q52 -224 116 -272" stroke="{dk}" stroke-width="6.5" opacity=".68"/>'
        f'<path d="M0 -254 V-148" stroke="{dk}" stroke-width="5.5" opacity=".58"/>'
        f'<path d="M-98 -282 Q-52 -250 -14 -264 M98 -282 Q52 -250 14 -264" stroke="{lt}" stroke-width="7" opacity=".46" stroke-linecap="round"/>'
        f'<path d="M-66 -196 Q0 -168 66 -196 M-48 -164 Q0 -142 48 -164" stroke="{dk}" stroke-width="4.5" opacity=".52"/>'
        + _crayon_grain([(-112, -240, 26, 12), (86, -240, 26, 12), (-90, -184, 24, 10), (68, -184, 24, 10)], dk, .36, 3.0))
    hv = hoofp(-98, "#24242e", 21, 42) + hoofp(98, "#24242e", 21, 42)
    ank = _hoof_anklet(-98, -54, 23, GOLD, bell=True, gem="#b82428") + _hoof_anklet(98, -54, 23, GOLD, bell=True, gem="#b82428")
    # Crimson-gold jhul chest harness + golden temple bells
    chest_trap = (f'<path d="M-136 -278 Q0 -198 136 -278" fill="none" stroke="{INK}" stroke-width="18"/>'
                  f'<path d="M-136 -278 Q0 -198 136 -278" fill="none" stroke="#a82428" stroke-width="12"/>'
                  f'<path d="M-132 -278 Q0 -198 132 -278" fill="none" stroke="{GOLD}" stroke-width="5.5"/>'
                  f'<circle cx="0" cy="-238" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
                  f'<circle cx="0" cy="-238" r="7.5" fill="#a82428" stroke="{INK}" stroke-width="2"/>'
                  + _tbell(-76, -246, 0.84) + _tbell(-38, -220, 0.94) + _tbell(0, -212, 1.06) + _tbell(38, -220, 0.94) + _tbell(76, -246, 0.84))
    # Broad dark buffalo muzzle + gleaming ceremonial golden nose ring
    snout = (f'<ellipse cx="0" cy="{-268 + head_y}" rx="42" ry="26" fill="#262834" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M-26 {-280 + head_y} Q0 {-290 + head_y} 26 {-280 + head_y}" fill="none" stroke="#62687c" stroke-width="3.8" opacity=".78"/>'
             f'<ellipse cx="-16" cy="{-272 + head_y}" rx="6.2" ry="4.6" fill="#181622" stroke="#585e70" stroke-width="1.8"/>'
             f'<ellipse cx="16" cy="{-272 + head_y}" rx="6.2" ry="4.6" fill="#181622" stroke="#585e70" stroke-width="1.8"/>'
             # Prominent golden nose ring (nath) hanging from septum
             f'<circle cx="0" cy="{-244 + head_y}" r="18" fill="none" stroke="{INK}" stroke-width="10"/>'
             f'<circle cx="0" cy="{-244 + head_y}" r="18" fill="none" stroke="{GOLD}" stroke-width="5.8"/>'
             f'<path d="M-13 {-248 + head_y} A18 18 0 0 0 10 {-230 + head_y}" fill="none" stroke="#fff4c4" stroke-width="2.2" opacity=".86"/>')
    frontlet = (f'<path d="M0 {-404 + head_y} L22 {-378 + head_y} L0 {-350 + head_y} L-22 {-378 + head_y} Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
                f'<circle cx="0" cy="{-378 + head_y}" r="6.5" fill="#b82428" stroke="{INK}" stroke-width="2"/>')
    eyes = eye(-38, -334 + head_y, 10.0, "buffalo") + eye(38, -334 + head_y, 10.0, "buffalo")
    return jh_peek + horns + ears + body + det + hv + ank + chest_trap + snout + frontlet + eyes, (0, -424)

def mahisha(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("mahisha", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Yama & Varahi's Mahisha water-buffalo: broad muscular chest, wide sweeping ribbed horns, gleaming golden nose ring,
    crimson-gold zari jhul trappings with hanging temple bells across front, 3/4, and side views."""
    if view == "front":
        return _mahisha_front(pose=pose)
    is_3q = _is_three_quarter(view)
    col = "#464c5e"
    far, near, det, hv = _bovine(col, "#24242e", "#e8dcc0", False)
    HC, HD = "#eadec4", "#8e7e62"
    # Broad muscular buffalo brisket/chest bolster enhancement
    chest_mass = (f'<path d="M168 -304 C228 -296 276 -248 262 -176 C246 -138 192 -136 154 -168 Z" fill="{col}" stroke="{INK}" stroke-width="7"/>'
                  f'<path d="M188 -282 C228 -268 252 -224 236 -170" fill="none" stroke="#7c849a" stroke-width="6.5" opacity=".46" stroke-linecap="round"/>'
                  f'<path d="M174 -248 C210 -230 226 -194 210 -158" fill="none" stroke="#242836" stroke-width="5" opacity=".55"/>')
    # Wide sweeping ribbed water-buffalo horns (far + near) with carved transverse ribs & gold base collars
    pts_far = [(296, -378), (242, -432), (184, -442), (132, -412), (118, -366)]
    horn_far = (part(tube(pts_far, [28, 24, 19, 13, 4.5]), "#bfb39a", (98, -460, 314, -350), shade=.28, light=.18)
                + "".join(f'<path d="M{x} {y - 11} L{x - 4} {y + 11}" stroke="#7c6e54" stroke-width="3" opacity=".74"/>'
                          for x, y in ((256, -420), (222, -434), (186, -440), (154, -426))))
    pts_near = [(268, -374), (196, -414), (132, -404), (86, -356), (82, -294)]
    horn_near = (_lsh(tube(pts_near, [34, 30, 24, 15, 5.5]), 6, 8, .26)
                 + part(tube(pts_near, [34, 30, 24, 15, 5.5]), HC, (64, -438, 290, -276), shade=.24, light=.38)
                 + '<path d="M248 -384 C194 -416 138 -406 96 -360" fill="none" stroke="#faf2dc" stroke-width="4.5" opacity=".76" stroke-linecap="round"/>'
                 + "".join(f'<path d="M{x} {y - 15} L{x - 6} {y + 15}" stroke="{HD}" stroke-width="3.8" opacity=".84"/>'
                           for x, y in ((242, -390), (212, -404), (180, -408), (148, -400), (118, -382), (96, -352)))
                 + f'<path d="M254 -366 Q268 -382 282 -370" fill="none" stroke="{GOLD}" stroke-width="7"/>')
    # Dark buffalo snout + gleaming ceremonial golden nose ring
    snout = (f'<ellipse cx="352" cy="-248" rx="28" ry="21" fill="#262834" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M336 -258 Q352 -266 368 -256" fill="none" stroke="#62687c" stroke-width="3.6" opacity=".78"/>'
             f'<circle cx="342" cy="-250" r="4.5" fill="#8a8c9e" stroke="none"/><circle cx="360" cy="-250" r="4.5" fill="#8a8c9e" stroke="none"/>'
             # Prominent golden nose ring (nath)
             f'<circle cx="368" cy="-226" r="16" fill="none" stroke="{INK}" stroke-width="9.5"/>'
             f'<circle cx="368" cy="-226" r="16" fill="none" stroke="{GOLD}" stroke-width="5.5"/>'
             f'<path d="M358 -232 A16 16 0 0 0 376 -214" fill="none" stroke="#fff4c4" stroke-width="2.2" opacity=".88"/>')
    ear_d = "M244 -340 Q212 -368 204 -332 Q226 -318 246 -324 Z"
    ear = _lsh(ear_d, 5, 6, .24) + f'<path d="{ear_d}" fill="#646a7c" stroke="{INK}" stroke-width="6"/>'
    tail = (f'<path d="M-248 -330 Q-320 -300 -300 -198" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M-248 -330 Q-320 -300 -300 -198" fill="none" stroke="{col}" stroke-width="12" stroke-linecap="round"/>'
            + part("M-300 -208 Q-320 -168 -300 -136 Q-278 -168 -290 -208 Z", "#24242e", (-320, -208, -278, -136)))
    # Crimson-gold ceremonial breastband + temple bells
    breastband = (f'<path d="M98 -384 Q176 -328 214 -216" fill="none" stroke="{INK}" stroke-width="18" opacity=".86"/>'
                  f'<path d="M98 -384 Q176 -328 214 -216" fill="none" stroke="#a82428" stroke-width="12"/>'
                  f'<path d="M100 -382 Q174 -328 212 -218" fill="none" stroke="{GOLD}" stroke-width="5.2"/>'
                  + _tbell(212, -214, 0.98) + _tbell(176, -252, 0.84) + _tbell(142, -296, 0.76))
    # Full crimson-gold zari jhul trappings with hanging golden bells & tassels
    saddle = (_jhul(-98, -396, 108, -244, "#a82428")
              + "".join(_tbell(-82 + i * 26, -238 + 8 * math.sin(i / 7 * math.pi), 0.74) if i % 2 == 1
                        else _tassel(-82 + i * 26, -242 + 7 * math.sin(i / 7 * math.pi), "#a82428", GOLD, 26) for i in range(8)))
    frontlet = (f'<path d="M294 -374 L318 -346 L294 -318 L270 -346 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
                f'<circle cx="294" cy="-346" r="5.5" fill="#b82428" stroke="{INK}" stroke-width="2"/>')
    ank = (_hoof_anklet(74, -52, 18, GOLD, bell=False, gem="#b82428")
           + _hoof_anklet(-116, -52, 18, GOLD, bell=False, gem="#b82428")
           + _hoof_anklet(152, -54, 21, GOLD, bell=True, gem="#b82428")
           + _hoof_anklet(-202, -54, 21, GOLD, bell=True, gem="#b82428"))
    if pose in ("charge", "attack"):
        head_grp = f'<g transform="rotate(14 230 -320)">{horn_far}{horn_near}{ear}{snout}{frontlet}{eye(308, -308, 12, "buffalo")}</g>'
        core = far + tail + near + chest_mass + det + hv + ank + breastband + saddle + head_grp
        return _apply_view_3q(f'<g transform="translate(0 6) rotate(4 -190 0)">{core}</g>', (0, -386), view)
    core = far + tail + horn_far + near + chest_mass + det + hv + ank + breastband + saddle + horn_near + ear + snout + frontlet + eye(308, -308, 12, "buffalo")
    if pose == "roar":
        return _apply_view_3q(f'<g transform="rotate(-4 -180 0)">{core}</g>', (0, -392), view)
    return _apply_view_3q(core, (0, -388), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)


# ======================================================================= PEACOCK (MAYURA)
def _peacock_ocelli_defs():
    """warm crayon-compliant iridescent warm-gold/jade/emerald gradients for Mayura tail ocelli"""
    oc_f, oc_b, pgid = _nid("ocf"), _nid("ocb"), _nid("pf")
    defs = (f'<defs>'
            f'<radialGradient id="{oc_f}" cx="42%" cy="34%" r="66%">'
            f'<stop offset="0%" stop-color="#76c096"/><stop offset="44%" stop-color="#2e7458"/><stop offset="100%" stop-color="#1b4a3a"/></radialGradient>'
            f'<radialGradient id="{oc_b}" cx="42%" cy="34%" r="66%">'
            f'<stop offset="0%" stop-color="#58a27e"/><stop offset="52%" stop-color="#26624a"/><stop offset="100%" stop-color="#163c30"/></radialGradient>'
            f'<radialGradient id="{pgid}" cx="50%" cy="60%" r="56%">'
            f'<stop offset="0%" stop-color="#347658" stop-opacity=".22"/>'
            f'<stop offset="70%" stop-color="#2e6e58" stop-opacity=".08"/>'
            f'<stop offset="100%" stop-color="#2e6e58" stop-opacity="0"/></radialGradient>'
            f'</defs>')
    return defs, oc_f, oc_b, pgid

def _peacock_feather(x0, y0, ang, L_len, back, oc_f, oc_b, sc=0.78):
    """sculpted iridescent peacock tail feather with curved golden rachis, shimmering warm-gold/jade barbules, and multi-ringed ocellus"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    pt = lambda t: (x0 + L_len * t * ca - 14 * math.sin(t * 3.1) * sa, y0 - L_len * t * sa + 14 * math.sin(t * 3.1) * ca)
    fr_url = f"url(#{oc_b if back else oc_f})"
    bl, core, hi = ("#2e5478", "#1e2752", "#8ec4a2") if not back else ("#264264", "#182044", "#72a08a")
    # Lush shimmering warm-gold/jade/emerald feather barbules
    o = "".join(
        f'<path d="M{pt(t)[0]:.0f} {pt(t)[1]:.0f} q{(-14 * sa + 5 * ca):.0f} {(-14 * ca - 5 * sa):.0f} {(-28 * sa + 9 * ca):.0f} {(-28 * ca - 9 * sa):.0f} '
        f'M{pt(t)[0]:.0f} {pt(t)[1]:.0f} q{(14 * sa + 5 * ca):.0f} {(14 * ca - 5 * sa):.0f} {(28 * sa + 9 * ca):.0f} {(28 * ca - 9 * sa):.0f}" '
        f'fill="none" stroke="{["#4a9c68", "#dfb444", "#2e7458", "#c89634"][i % 4]}" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
        for i, t in enumerate([.10 + .048 * k for k in range(16)])
    )
    o += '<path d="M' + " L".join(f"{pt(t / 10)[0]:.0f} {pt(t / 10)[1]:.0f}" for t in range(0, 9)) + '" fill="none" stroke="#967230" stroke-width="5.0" stroke-linecap="round"/>'
    ex, ey = pt(.91)
    # Multi-ringed iridescent eye-spot (ocellus): jade halo -> sunlit warm-gold ring -> sapphire-teal -> indigo heart -> jade crescent -> cream pearl glint
    o += (f'<g transform="translate({ex:.0f} {ey:.0f}) rotate({90 - ang:.0f}) scale({sc:.2f})">'
          f'<ellipse rx="44" ry="60" fill="{fr_url}" stroke="{INK}" stroke-width="5.2"/>'
          f'<path d="M-36 -6 Q-32 -48 0 -56 Q28 -50 34 -14" fill="none" stroke="#f2cc62" stroke-width="4.8" opacity=".94" stroke-linecap="round"/>'
          f'<ellipse rx="33" ry="46" fill="#e2aa36" stroke="{INK}" stroke-width="3.0"/>'
          f'<ellipse cy="1" rx="27" ry="38" fill="#529e78" stroke="{INK}" stroke-width="2.2"/>'
          f'<ellipse cy="3" rx="21" ry="31" fill="{bl}" stroke="{INK}" stroke-width="2.6"/>'
          f'<path d="M0 -16 C13 -16 16 -2 13 12 C8 22 0 25 0 18 C0 25 -8 22 -13 12 C-16 -2 -13 -16 0 -16 Z" fill="{core}" stroke="{INK}" stroke-width="2.6"/>'
          f'<ellipse cx="-5" cy="-8" rx="6.5" ry="9.5" fill="{hi}" stroke="none" opacity=".94"/>'
          f'<circle cx="-7" cy="-12" r="3.0" fill="#fffaf0" stroke="none" opacity=".95"/>'
          f'<path d="M-16 15 Q0 29 16 15" fill="none" stroke="#f2cc62" stroke-width="2.8" opacity=".88" stroke-linecap="round"/></g>')
    return o

def _peacock_front(pose="idle"):
    """iconic frontal Mayura centered before a full symmetrical 180-degree radial warm-gold/jade ocelli display fan, winged shoulders & royal crest"""
    defs, oc_f, oc_b, pgid = _peacock_ocelli_defs()
    sc_f = 1.10 if pose in ("roar", "attack") else 1.0
    fan_bg = f'<circle cx="0" cy="-310" r="{385 * sc_f:.0f}" fill="url(#{pgid})" stroke="none"/>'
    # Symmetrical outer + inner iridescent radial fan
    fan_out = "".join(_peacock_feather(0, -240, 12 + i * 13.0, (396 + 22 * math.sin(i * .5)) * sc_f, True, oc_f, oc_b, 0.78) for i in range(13))
    fan_in = "".join(_peacock_feather(0, -240, 22 + i * 17.0, (298 + 16 * math.cos(i)) * sc_f, False, oc_f, oc_b, 0.76) for i in range(9))
    legs = blg(-38, "#cca668", 1.12, top=-162, toe="#9e7a44") + blg(38, "#cca668", 1.12, top=-162, toe="#9e7a44")
    # Layered folded wing shoulders peeking on both flanks for strong 2.5D frontal silhouette
    def _pw(sgn):
        wd = f"M{sgn * 62} -310 C{sgn * 134} -306 {sgn * 150} -232 {sgn * 116} -176 C{sgn * 88} -158 {sgn * 66} -174 {sgn * 58} -218 Z"
        return (_lsh(wd, 5, 7, .22)
                + part(wd, "#346e54", (-160, -320, 160, -150), shade=.22, light=.34)
                + "".join(f'<path d="M{sgn * (84 + k * 14)} {-276 + r * 24} q{sgn * 10} 10 {sgn * 20} 0" fill="none" stroke="#e2b84e" stroke-width="2.8" opacity=".86"/>' for r in range(3) for k in range(2)))
    wings = _pw(-1) + _pw(1)
    # Royal sapphire body & proud upright neck
    body, cid = U([blob([(-98, -240), (-78, -328), (0, -352), (78, -328), (98, -240), (76, -156), (0, -140), (-76, -156)]),
                   tube([(0, -310), (0, -408), (0, -482)], [40, 27, 25]),
                   blob([(-42, -488), (0, -530), (42, -488), (32, -454), (0, -448), (-32, -454)])],
                  "#344f7a", (-112, -534, 112, -136), shade=.22, light=.42)
    det = cl(cid,
        '<path d="M-64 -298 Q0 -160 64 -298 Q46 -146 0 -142 Q-46 -146 -64 -298 Z" fill="#486898" opacity=".90" stroke="none"/>'
        '<path d="M-34 -476 Q-18 -466 -6 -474 M34 -476 Q18 -466 6 -474" stroke="#f4f7fc" stroke-width="5.5" opacity=".9" stroke-linecap="round"/>'
        + "".join(f'<path d="M{-48 + k * 24} {-284 + r * 26} q10 12 20 0" stroke="#243a60" stroke-width="3.2" opacity=".76"/>' for r in range(4) for k in range(4))
        + "".join(f'<path d="M{-38 + k * 24} {-276 + r * 26} q8 8 16 0" stroke="#76c096" stroke-width="2.0" opacity=".46"/>' for r in range(3) for k in range(3)))
    neck_j = (f'<path d="M-36 -344 Q0 -318 36 -344" fill="none" stroke="{INK}" stroke-width="13"/>'
              f'<path d="M-36 -344 Q0 -318 36 -344" fill="none" stroke="{GOLD}" stroke-width="8"/>'
              f'<circle cx="0" cy="-326" r="6.5" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
              + _tbell(0, -304, 0.72))
    # Richer 7-plume golden-jade royal crest
    crest = "".join(
        f'<path d="M{-18 + 6 * i} -520 Q{-30 + 10 * i} -562 {-48 + 16 * i} {-584 - 6 * math.sin(i / 6 * math.pi):.0f}" fill="none" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<ellipse cx="{-48 + 16 * i}" cy="{-586 - 6 * math.sin(i / 6 * math.pi):.0f}" rx="8.0" ry="11.5" fill="#2e7458" stroke="{INK}" stroke-width="3.0"/>'
        f'<circle cx="{-48 + 16 * i}" cy="{-586 - 6 * math.sin(i / 6 * math.pi):.0f}" r="4.0" fill="#e8b83e" stroke="none"/>'
        f'<circle cx="{-48 + 16 * i}" cy="{-588 - 6 * math.sin(i / 6 * math.pi):.0f}" r="1.8" fill="#fff8e0" stroke="none"/>'
        for i in range(7)
    )
    beak = f'<path d="M-13 -476 L0 -444 L13 -476 Z" fill="#ecc458" stroke="{INK}" stroke-width="4.5"/><path d="M-6 -474 L0 -454" stroke="#fff6d0" stroke-width="2.2" opacity=".8"/>'
    eyes = eye(-19, -492, 6.2, "bird") + eye(19, -492, 6.2, "bird")
    return defs + fan_bg + legs + fan_out + fan_in + wings + body + det + neck_j + crest + beak + eyes, (0, -330)

def peacock(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("peacock", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    if view == "front":
        return _peacock_front(pose=pose)
    is_3q = _is_three_quarter(view)
    oc_defs, oc_f, oc_b, pgid = _peacock_ocelli_defs()
    fan_sc = 1.12 if pose in ("roar", "attack") else (0.86 if pose == "charge" else 1.0)
    fan_cx = -105 if is_3q else -160
    fan_bg = f'<circle cx="{fan_cx - 25}" cy="-340" r="{385 * fan_sc:.0f}" fill="url(#{pgid})" stroke="none"/>'
    # Fuller 3-layer iridescent peacock display fan (13 outer + 9 inner + 4 trailing plumes)
    fan = "".join(_peacock_feather(fan_cx, -250, (8 if is_3q else 10) + i * 13.8, (396 + 28 * math.sin(i * .55)) * fan_sc, True, oc_f, oc_b, 0.78) for i in range(13))
    eyes = "".join(_peacock_feather(fan_cx - 10, -250, (16 if is_3q else 18) + i * 17.2, (302 + 22 * math.cos(i)) * fan_sc, False, oc_f, oc_b, 0.78) for i in range(9))
    train = "".join(_peacock_feather(fan_cx - 30, -230, 184 + 7.5 * i, 344 - 18 * i, i % 2 == 0, oc_f, oc_b, 0.74) for i in range(4))

    legs = (blg(-12 if is_3q else -28, "#9c7c4a", 1.15, top=-168, toe="#7a5e34")
            + blg(44 if is_3q else 40, "#cca668", 1.18, top=-164, toe="#9e7a44")
            + f'<path d="M{-22 if is_3q else -38} -88 l-16 12 l18 2 Z" fill="#7a5e34" stroke="{INK}" stroke-width="3.5"/>'
            + f'<path d="M{34 if is_3q else 30} -88 l-16 12 l18 2 Z" fill="#9e7a44" stroke="{INK}" stroke-width="3.5"/>')

    # Far shoulder wing peeking in 3/4 view for 2.5D depth
    far_w = ""
    if is_3q:
        far_w = part("M74 -318 Q138 -324 166 -262 Q152 -210 108 -204 Q88 -254 74 -318 Z", "#265644", (68, -330, 174, -198), shade=.26, light=.20)

    bl = "#344f7a"
    ub, ucid = U([blob([(-204, -240), (-172, -312), (-90, -340), (20, -342), (100, -322), (156, -272), (136, -200), (72, -160), (-40, -148), (-140, -170)]),
                  blob([(92, -300), (122, -372), (112, -424), (130, -474), (168, -506), (204, -494), (186, -444), (178, -400), (192, -356), (176, -290)]),
                  blob([(146, -492), (172, -524), (214, -516), (256, -490), (262, -478), (236, -468), (196, -466), (160, -474)])],
                 bl, (-210, -530, 270, -140), shade=.22, light=.42)
    body = ub + cl(ucid,
        '<path d="M72 -330 Q150 -340 172 -270 Q152 -190 90 -176 Q40 -230 72 -330 Z" fill="#486898" opacity=".92" stroke="none"/>'
        + "".join(f'<path d="M{x} {y} q10 14 20 0" stroke="#243a60" stroke-width="3.5" opacity=".78"/>'
                  for y in (-300, -268, -236, -204) for x in (62 + 10 * ((y // 32) % 2), 96, 130))
        + '<path d="M118 -420 Q122 -460 160 -496" stroke="#7d9cc4" stroke-width="10" opacity=".72" stroke-linecap="round"/>'
        + '<path d="M-190 -250 Q-120 -330 20 -336" stroke="#346e54" stroke-width="11" opacity=".64" stroke-linecap="round"/>'
        + '<path d="M150 -466 Q190 -468 230 -480" stroke="#f4f7fc" stroke-width="9" opacity=".92" stroke-linecap="round"/>')

    # Rich 3-tier folded peacock wing with bronze-emerald-sapphire barred coverts
    w_d = "M-176 -262 Q-90 -338 56 -304 Q94 -268 32 -216 Q-82 -184 -176 -262 Z"
    w_c = "M-134 -266 Q-68 -314 38 -290 Q60 -266 18 -240 Q-62 -224 -134 -266 Z"
    w_rot = -18 if pose in ("roar", "attack") else 0
    wing_in = (_lsh(w_d, 7, 9, .24)
               + part(w_d, "#344c72", (-178, -340, 96, -184), shade=.22, light=.3)
               + "".join(f'<path d="M{-144 + i * 32} {-258 + 10 * math.sin(i)} q16 22 -2 46" fill="none" stroke="#82a0c2" stroke-width="3.8" opacity=".74"/>' for i in range(6))
               + '<path d="M-162 -238 Q-70 -198 32 -234" fill="none" stroke="#346e54" stroke-width="9" opacity=".82"/>'
                + _lsh(w_c, 4, 6, .18) + part(w_c, "#346e54", (-136, -316, 62, -224), shade=.20, light=.32)
                + "".join(f'<path d="M{-118 + i * 24 + (r % 2) * 10} {-282 + r * 18} q10 14 20 0" fill="{"#265844" if r == 0 else "#3e7e5e"}" stroke="#e2b84e" stroke-width="2.8" opacity=".92"/>'
                          f'<path d="M{-114 + i * 24 + (r % 2) * 10} {-284 + r * 18} q7 8 14 0" fill="none" stroke="#f7e4a4" stroke-width="1.8" opacity=".78"/>'
                          for r in range(2) for i in range(5))
                + _sun_rim("M-158 -268 Q-80 -330 46 -302", "#c8d8e0", 3.8, .72))
    wing = f'<g transform="rotate({w_rot} 20 -260)">{wing_in}</g>' if w_rot else wing_in

    # Royal zari saddle-cloth trim + golden collar with ruby & temple bell
    sad = (cloth(-104, -338, 36, -252, "#b42c2a")
           + _tbell(-76, -246, 0.62) + _tbell(-34, -240, 0.68) + _tbell(8, -246, 0.62))
    neck_j = (f'<path d="M126 -344 Q158 -332 184 -348" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              f'<circle cx="158" cy="-334" r="5.5" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
              + _tbell(164, -316, 0.60))
    # Golden-shafted royal crest with warm-gold/jade tear-drop tips
    crest = "".join(
        f'<path d="M{174 + 7 * i} -508 Q{166 + 15 * i} {-542 - 4 * i} {160 + 21 * i} {-566 - 7 * i}" fill="none" stroke="{GOLD}" stroke-width="4.6"/>'
        f'<ellipse cx="{160 + 21 * i}" cy="{-568 - 7 * i}" rx="8.8" ry="12.0" fill="#2e7458" stroke="{INK}" stroke-width="3.2" transform="rotate({-12 + 14 * i} {160 + 21 * i} {-568 - 7 * i})"/>'
        f'<circle cx="{160 + 21 * i}" cy="{-568 - 7 * i}" r="4.2" fill="#e8b83e" stroke="none"/>'
        f'<circle cx="{160 + 21 * i}" cy="{-570 - 7 * i}" r="1.8" fill="#fff8e0" stroke="none"/>'
        for i in range(6)
    )
    beak = ('<path d="M258 -470 Q302 -440 270 -400 Q248 -380 292 -350" fill="none" stroke="#2a3a22" stroke-width="14" stroke-linecap="round"/>'
            '<path d="M258 -470 Q302 -440 270 -400 Q248 -380 292 -350" fill="none" stroke="#6ea248" stroke-width="7.5" stroke-linecap="round"/>'
            '<circle cx="294" cy="-348" r="6" fill="#6ea248" stroke="#2a3a22" stroke-width="3"/>'
            '<path d="M244 -484 L288 -472 L244 -464 Z" fill="#ecc458" stroke-width="5"/>'
            '<path d="M168 -482 q16 -10 30 0" fill="none" stroke="#fffbf0" stroke-width="3"/>')
    core = oc_defs + legs + fan_bg + train + fan + eyes + far_w + body + wing + sad + neck_j + crest + beak + eye(204, -490, 6.5, "bird")
    if pose == "charge":
        return _apply_view_3q(f'<g transform="rotate(8 0 -200)">{core}</g>', (-24, -326), view)
    return _apply_view_3q(core, (-30, -330), view, sx=0.84 if is_3q else 1.0, skew=-4.4 if is_3q else 0.0)

def mayura(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("peacock", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Alias for peacock() — Kartikeya/Kaumari's hero Mayura mount."""
    return peacock(pose=pose, view=view)


# ======================================================================= GARUDA (REBUILT WINGS & LEGS)
def _garuda_feather_leaf(x, y, ang, L_len, w, col, tip_col=None):
    """aerodynamic curved raptor flight feather with tapered tip, central rachis quill, and warm sunlit leading rim"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    bend = 0.16 * L_len
    ex, ey = x + L_len * ca - bend * sa, y - L_len * sa - bend * ca
    nx, ny = -sa * w, -ca * w
    mx, my = x + L_len * .48 * ca, y - L_len * .48 * sa
    tx, ty = x + L_len * .80 * ca - bend * .42 * sa, y - L_len * .80 * sa - bend * .42 * ca
    d = (f"M{x:.0f} {y:.0f} Q{mx + nx:.0f} {my + ny:.0f} {tx + nx * .42:.0f} {ty + ny * .42:.0f} "
         f"Q{ex + nx * .10:.0f} {ey + ny * .10:.0f} {ex:.0f} {ey:.0f} "
         f"Q{tx - nx * .60:.0f} {ty - ny * .60:.0f} {mx - nx * .82:.0f} {my - ny * .82:.0f} Z")
    rim_c = tip_col or mix(col, "#fff3b8", .58)
    return (part(d, col, (min(x, ex) - w, min(y, ey) - w, max(x, ex) + w, max(y, ey) + w), shade=.24, light=.34)
            + f'<path d="M{x:.0f} {y:.0f} Q{mx:.0f} {my:.0f} {ex * .93 + x * .07:.0f} {ey * .93 + y * .07:.0f}" fill="none" stroke="{mix(col, "#1a1030", .44)}" stroke-width="2.6" opacity=".76"/>'
            + _sun_rim(f"M{mx + nx * .70:.0f} {my + ny * .70:.0f} Q{tx + nx * .32:.0f} {ty + ny * .32:.0f} {ex:.0f} {ey:.0f}", rim_c, 2.8, .82))

def _garuda_wing(ox, oy, sc_x, sc_y, rot, far=False):
    """anatomically arched eagle-king wing: 8 slotted crimson primaries, 7 terracotta-vermilion secondaries,
    6 terracotta-ochre greater coverts, 5 golden median coverts & scalloped golden-terracotta patagium"""
    gdk = "#a45818"
    c_pri = "#7a2018" if far else "#9e2418"
    c_sec = "#a83c20" if far else "#cc4824"
    c_tcov = "#b65a24" if far else "#d86e2a"
    c_gcov = "#c6881c" if far else "#e8a428"
    c_pat = "#cfa024" if far else "#f2bc34"
    q = ""
    # Tier 1: 8 long slotted primary flight feathers fanning cleanly from wrist
    for i in range(8):
        ang = 104 + i * 11.2
        L_len = 342 - i * 15
        px = -82 - i * 9
        py = -68 + i * 11
        q += _garuda_feather_leaf(px, py, ang, L_len, 28 - i * .7, c_pri)
    # Tier 2: 7 overlapping vermilion-terracotta secondary flight feathers
    for i in range(7):
        ang = 114 + i * 12.2
        L_len = 252 - i * 13
        px = -58 - i * 9
        py = -44 + i * 10
        q += _garuda_feather_leaf(px, py, ang, L_len, 24.5, c_sec)
    # Tier 3: 6 rich terracotta-amber greater covert feathers
    for i in range(6):
        ang = 121 + i * 12.8
        L_len = 192 - i * 10
        px = -42 - i * 9
        py = -30 + i * 9.5
        q += _garuda_feather_leaf(px, py, ang, L_len, 22.5, c_tcov, tip_col="#ffe4a4")
    # Tier 4: 5 golden median covert feathers bridging into patagium
    for i in range(5):
        ang = 128 + i * 13.5
        L_len = 138 - i * 8
        px = -26 - i * 9
        py = -18 + i * 8.5
        q += _garuda_feather_leaf(px, py, ang, L_len, 20.5, c_gcov, tip_col="#fff3c0")
    # Curved muscular golden wing arm / patagium with multi-row golden-terracotta scalloped lesser coverts
    arm_d = "M30 18 C-12 -86 -88 -140 -170 -124 C-138 -70 -106 -16 -58 18 C-20 40 12 32 30 18 Z"
    q += _lsh(arm_d, 6, 9, .24) + part(arm_d, c_pat, (-174, -144, 36, 42), shade=.22, light=.40)
    # Multi-tier terracotta-amber-gold scalloped covert layering with cast-shadow overlap & sunlit ivory-gold rims
    for r in range(4):
        sc_col = "#c85220" if r % 2 == 1 else "#f5d472"
        rim_c = "#f7e4a4" if r % 2 == 1 else "#faf2dc"
        for i in range(6):
            sx = -134 + i * 23 + (r % 2) * 10
            sy = -88 + r * 21 + i * 5
            q += (f'<path d="M{sx + 2} {sy + 4} q11 17 22 0" fill="#5e2410" stroke="none" opacity=".28"/>'
                  f'<path d="M{sx} {sy} q11 17 22 0 Q{sx + 11} {sy - 5} {sx} {sy} Z" fill="{sc_col}" stroke="{gdk}" stroke-width="2.8" opacity=".94"/>'
                  f'<path d="M{sx + 11} {sy - 1} v11" stroke="{gdk}" stroke-width="1.6" opacity=".62"/>'
                  f'<path d="M{sx + 3} {sy - 2} q8 10 16 0" fill="none" stroke="{rim_c}" stroke-width="2.0" opacity=".82"/>')
    q += f'<path d="M18 -4 C-22 -78 -86 -124 -156 -114" fill="none" stroke="#faf2dc" stroke-width="5.8" opacity=".86" stroke-linecap="round"/>'
    return f'<g transform="translate({ox} {oy}) rotate({rot}) scale({sc_x} {sc_y})">{q}</g>'

def _garuda_front(pose="idle"):
    """heraldic frontal Garuda: grand symmetrical multi-tier golden-terracotta outspread wings, fierce aquiline beak,
    royal Vaishnava kirita crown & golden ear-pendants, muscular feathered thighs & heavy curved eagle talons"""
    gold = "#ebb028"
    w_rot = -14 if pose in ("roar", "attack", "charge") else 0
    lw = _garuda_wing(-42, -320, 0.84, 0.88, 12 + w_rot, far=False)
    rw = _garuda_wing(42, -320, -0.84, 0.88, -12 - w_rot, far=False)
    # Muscular feathered legs & thick articulated scaly tarsi with curved raptor talons
    def _fleg(x):
        th = blob([(x - 42, -216), (x, -246), (x + 42, -216), (x + 34, -118), (x, -106), (x - 34, -118)])
        ta = tube([(x, -116), (x, -68), (x, -22)], [17, 13.5, 14.5])
        toes_shapes = [
            tube([(x - 4, -22), (x - 24, -10), (x - 36, 4)], [10, 8, 5.5]),
            tube([(x, -20), (x, -4), (x, 10)], [11, 8.5, 6]),
            tube([(x + 4, -22), (x + 24, -10), (x + 36, 4)], [10, 8, 5.5]),
        ]
        s1, _ = U([ta] + toes_shapes, "#e4a22a", (x - 44, -122, x + 44, 16), shade=.22, light=.32)
        scales = "".join(f'<path d="M{x - 10} {y} h20" stroke="#8a5610" stroke-width="2.5" opacity=".68"/>' for y in (-96, -82, -68, -42))
        s2, tcid = U([th], gold, (x - 46, -250, x + 46, -102), shade=.24, light=.36)
        th_f = cl(tcid, "".join(
            f'<path d="M{x - 32 + i * 20} {-216 + r * 28} q10 14 20 0" stroke="#a85a16" stroke-width="3.0" opacity=".80"/>'
            for r in range(3) for i in range(3)))
        ank = (f'<path d="M{x - 18} -54 Q{x} -45 {x + 18} -54" fill="none" stroke="{INK}" stroke-width="13"/>'
               f'<path d="M{x - 18} -54 Q{x} -45 {x + 18} -54" fill="none" stroke="{GOLD}" stroke-width="8"/>')
        claws = (f'<path d="M{x - 34} 2 q-14 4 -12 18 q10 -6 14 -12 Z" fill="#2a2232" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x - 4} 8 q0 14 4 18 q6 -6 6 -16 Z" fill="#2a2232" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x + 34} 2 q14 4 12 18 q-10 -6 -14 -12 Z" fill="#2a2232" stroke="{INK}" stroke-width="2.6"/>')
        return s1 + scales + claws + ank + s2 + th_f
    legs = _fleg(-50) + _fleg(50)
    torso, bcid = U([blob([(-96, -320), (-74, -400), (0, -418), (74, -400), (96, -320), (78, -204), (0, -168), (-78, -204)])],
                    gold, (-104, -422, 104, -164), shade=.22, light=.40)
    keel = cl(bcid,
        '<path d="M-64 -384 Q0 -408 64 -384 Q70 -266 0 -184 Q-70 -266 -64 -384 Z" fill="#f7de88" opacity=".92" stroke="none"/>'
        + "".join(f'<path d="M{-56 + k * 28 + (r % 2) * 8} {-350 + r * 30} q12 17 24 0" stroke="#b06218" stroke-width="3.2" opacity=".82"/>' for r in range(5) for k in range(4)))
    # Ceremonial crimson-gold crossed Vaishnava chest strap (baldric harness) with solar medallion
    chest_strap = (
        f'<path d="M-76 -356 Q-34 -310 0 -276 Q34 -310 76 -356" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
        f'<path d="M-76 -356 Q-34 -310 0 -276 Q34 -310 76 -356" fill="none" stroke="#9e2226" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-74 -356 Q-34 -310 0 -276 Q34 -310 74 -356" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-dasharray="11 7" stroke-linecap="round"/>'
        f'<path d="M-64 -232 Q0 -266 64 -232" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M-64 -232 Q0 -266 64 -232" fill="none" stroke="#9e2226" stroke-width="10" stroke-linecap="round"/>'
        f'<path d="M-62 -232 Q0 -266 62 -232" fill="none" stroke="{GOLD}" stroke-width="3.6"/>'
        f'<circle cx="0" cy="-276" r="17" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="0" cy="-276" r="10" fill="#c0392b" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="-3" cy="-279" r="2.6" fill="#faf2dc" stroke="none"/>'
    )
    neck, _ = U([blob([(-60, -376), (0, -404), (60, -376), (54, -328), (0, -308), (-54, -328)]),
                 blob([(-52, -462), (0, -508), (52, -462), (46, -392), (0, -384), (-46, -392)])],
                "#fbf8ee", (-66, -512, 66, -304), shade=.14, light=.36)
    # Layered cascading eagle neck hackles (2-tier pointed ivory & golden-ochre plumes with rachis shafts)
    hackles = "".join(
        f'<path d="M{hx - 12} {hy} Q{hx} {hy + 34} {hx + 12} {hy} Q{hx} {hy - 6} {hx - 12} {hy} Z" fill="{"#f4e8cc" if tier == 0 else "#f2cf6c"}" stroke="{INK}" stroke-width="3.0"/>'
        f'<path d="M{hx} {hy + 2} V{hy + 24}" stroke="{"#b89e72" if tier == 0 else "#b87a18"}" stroke-width="1.8" opacity=".76"/>'
        for tier, (hy, xs) in enumerate(((-366, (-46, -24, 0, 24, 46)), (-342, (-54, -32, -10, 10, 32, 54))))
        for hx in xs
    )
    garuda_mala = _sacred_garland([(-64 + i * 21.3, -334 + 34 * math.sin(i / 6 * math.pi)) for i in range(7)], kind="mixed", bell_sc=0.64, bell_step=2)
    collar = (chest_strap + garuda_mala + hackles
              + f'<path d="M-58 -350 Q0 -314 58 -350" fill="none" stroke="{INK}" stroke-width="17"/>'
              + f'<path d="M-58 -350 Q0 -314 58 -350" fill="none" stroke="{GOLD}" stroke-width="11"/>'
              + "".join(f'<circle cx="{-36 + i * 18}" cy="{-336 + 6 * math.cos((i - 2) * .7):.0f}" r="4.5" fill="{RED}" stroke="{INK}" stroke-width="2"/>' for i in range(5)))
    # Ornate golden Vaishnava ear-pendants (kundalas) on both sides
    def _ear_pend(sgn):
        ex = sgn * 50
        return (f'<circle cx="{ex}" cy="-426" r="10.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
                f'<circle cx="{ex}" cy="-426" r="4.8" fill="#c0392b" stroke="{INK}" stroke-width="1.8"/>'
                f'<path d="M{ex} -415 v14" stroke="{GOLD}" stroke-width="4.5"/>'
                f'<path d="M{ex - 7} -400 Q{ex} -382 {ex + 7} -400 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>')
    kundalas = _ear_pend(-1) + _ear_pend(1)
    # Multi-tier royal Vaishnava kirita crown with crimson silk backing & gem accents
    gcrown = (f'<path d="M-48 -488 Q-56 -534 -26 -548 L26 -548 Q56 -534 48 -488 Z" fill="#c83c24" stroke="{INK}" stroke-width="4.5"/>'
              f'<path d="M-46 -488 L-40 -548 L-20 -512 L0 -570 L20 -512 L40 -548 L46 -488 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/>'
              f'<path d="M-44 -492 H44" stroke="#fff3c0" stroke-width="4.2"/>'
              f'<circle cx="0" cy="-522" r="9.5" fill="#c0392b" stroke="{INK}" stroke-width="2.8"/>'
              f'<circle cx="-26" cy="-504" r="5.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.2"/>'
              f'<circle cx="26" cy="-504" r="5.5" fill="#3a7cc8" stroke="{INK}" stroke-width="2.2"/>'
              f'<circle cx="0" cy="-568" r="6" fill="#fff2b6" stroke="{INK}" stroke-width="2.4"/>')
    # Sculpted golden cere + fierce hooked central raptor beak with sunlit culmen ridge & lower-tip shadow
    cere = (f'<path d="M-25 -448 Q0 -468 25 -448 Q16 -435 0 -438 Q-16 -435 -25 -448 Z" fill="#f0b428" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-16 -454 Q0 -462 16 -454" fill="none" stroke="#faf2dc" stroke-width="2.6" opacity=".84" stroke-linecap="round"/>')
    beak = (f'<path d="M-22 -444 Q0 -458 22 -444 C20 -414 10 -392 0 -374 C-10 -392 -20 -414 -22 -444 Z" fill="#dc4824" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-16 -438 C-14 -412 -6 -392 0 -378 C-3 -396 -8 -416 -10 -438 Z" fill="#8e2412" stroke="none" opacity=".38"/>'
            f'<path d="M2 -446 C4 -424 3 -402 0 -384" fill="none" stroke="#f7d8a8" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="-8" cy="-444" r="3.2" fill="#5e1e10" stroke="none"/><circle cx="8" cy="-444" r="3.2" fill="#5e1e10" stroke="none"/>')
    # Fierce sculpted golden aquiline brow ridges overhanging glowing raptor eyes
    brows = (
        f'<path d="M-52 -474 Q-28 -480 -6 -454 Q-26 -460 -48 -460 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M52 -474 Q28 -480 6 -454 Q26 -460 48 -460 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M-46 -472 Q-26 -476 -10 -457 M46 -472 Q26 -476 10 -457" fill="none" stroke="#f7e4a4" stroke-width="3.0" opacity=".90" stroke-linecap="round"/>'
        f'<path d="M-46 -462 Q-26 -462 -8 -453 M46 -462 Q26 -462 8 -453" fill="none" stroke="#9e4a12" stroke-width="2.4" opacity=".82"/>'
    )
    eyes = eye(-26, -456, 9.4, "bird", expr="fierce") + eye(26, -456, 9.4, "bird", expr="fierce")
    return lw + rw + legs + torso + keel + neck + kundalas + collar + gcrown + brows + eyes + cere + beak, (0, -326)

def garuda(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("garuda", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Garuda in regal eagle-king form: sweeping anatomically arched raptor wings (layered slotted crimson primaries,
    vermilion secondaries, multi-tier terracotta-golden coverts), muscular feathered thighs & scaly tarsi with sharp curved talons,
    white feathered head & ruff, fierce aquiline hooked eagle beak, royal Vaishnava kirita crown & golden ear-pendants."""
    if view == "front":
        return _garuda_front(pose=pose)
    is_3q = _is_three_quarter(view)
    gold = "#ebb028"
    w_far_rot = 4 if pose in ("attack", "charge") else (26 if pose == "roar" else 16)
    w_near_rot = 16 if pose in ("attack", "charge") else (46 if pose == "roar" else 34)
    far_wing = _garuda_wing(-24, -342, 0.92, 0.92, w_far_rot, far=True)
    tail = "".join(_garuda_feather_leaf(-166, -220, 196 + 8 * i, 260 - 18 * i, 24, ["#9c2618", "#d64e26", "#ebb028"][i % 3]) for i in range(5))

    def legset(x, far, strike=False):
        c_th = "#c89226" if far else "#ebb028"
        c_tar = "#b87a1c" if far else "#e4a22a"
        th_d = blob([(x - 46, -246), (x + 6, -270), (x + 52, -240), (x + 58, -178), (x + 40, -122),
                     (x + 18, -108), (x + 4, -122), (x - 16, -108), (x - 40, -126), (x - 58, -186)])
        tars_d = tube([(x + 2, -122), (x - 4, -76), (x + 8, -26)], [18.5, 14, 15])
        toes_d = [
            tube([(x + 8, -26), (x + 48, -18), (x + 88, -7)], [12.5, 9.5, 6.8]),
            tube([(x + 8, -24), (x + 40, -4), (x + 72, 8)], [12.5, 9.5, 6.8]),
            tube([(x + 6, -26), (x + 26, 0), (x + 44, 12)], [10.5, 8.2, 6]),
            tube([(x + 4, -28), (x - 28, -12), (x - 54, -1)], [11.5, 9, 6.2]),
        ]
        sv, cid = U([th_d], c_th, (x - 66, -276, x + 66, -104), shade=.22, light=.36)
        sv += cl(cid, "".join(f'<path d="M{x - 46 + 22 * i + 10 * (j % 2)} {-230 + 34 * j} q10 15 20 0" stroke="#a65a14" stroke-width="3.4" opacity=".82"/>' for j in range(3) for i in range(4)))
        sv_t, _ = U([tars_d] + toes_d, c_tar, (x - 64, -128, x + 96, 18), shade=.22, light=.32)
        scales = "".join(f'<path d="M{x - 11} {y} h22" stroke="#8a5610" stroke-width="2.6" opacity=".68"/>' for y in (-98, -84, -70, -44))
        ank = (f'<path d="M{x - 17} -58 Q{x + 2} -48 {x + 20} -58" fill="none" stroke="{INK}" stroke-width="14"/>'
               f'<path d="M{x - 17} -58 Q{x + 2} -48 {x + 20} -58" fill="none" stroke="{GOLD}" stroke-width="8.5"/>')
        # Sharper muscular curved eagle talons
        claws = ""
        for tx, ty, d in ((84, -9, 1), (68, 6, 1), (40, 10, 1), (-50, -3, -1)):
            claws += (f'<path d="M{x + tx} {ty - 5} q{23 * d} 0 {26 * d} 22 q{-14 * d} -9 {-27 * d} -10 Z" fill="#2a2232" stroke="{INK}" stroke-width="3.2"/>'
                      f'<path d="M{x + tx + 3 * d} {ty - 3} q{13 * d} 2 {16 * d} 12" fill="none" stroke="#c8b8a4" stroke-width="2.2" opacity=".72"/>')
        out = sv_t + scales + ank + claws + sv
        if strike:
            return f'<g transform="rotate(-28 {x} -180)">{out}</g>'
        return out

    TORSO = blob([(-216, -230), (-166, -304), (-92, -370), (20, -410), (124, -398), (192, -334), (206, -254),
                  (174, -192), (120, -158), (66, -148), (-56, -162), (-142, -192)])
    body, bcid = U([TORSO], gold, (-220, -414, 214, -144), shade=.22, light=.38)
    chest_feathers = "".join(
        f'<path d="M{x} {y} Q{x + 14} {y + 22} {x + 28} {y} Q{x + 14} {y - 6} {x} {y} Z" fill="#fae496" stroke="#b87e18" stroke-width="2.8" opacity=".92"/>'
        f'<path d="M{x + 4} {y + 2} Q{x + 14} {y + 13} {x + 24} {y + 2}" fill="none" stroke="#fff9d8" stroke-width="2.2" opacity=".85"/>'
        for r_idx, y in enumerate((-352, -320, -288, -256, -224, -194))
        for x in (96 + 10 * (r_idx % 2), 128 + 10 * (r_idx % 2), 158 + 6 * (r_idx % 2))
    )
    flank_feathers = "".join(
        f'<path d="M{x} {y} q11 16 22 0" stroke="#a85816" stroke-width="3.2" opacity=".80"/>'
        f'<path d="M{x + 3} {y - 3} q8 10 16 0" stroke="#ffefc0" stroke-width="2.0" opacity=".64"/>'
        for y in (-360, -322, -284, -246, -208) for x in range(-124 + (y % 36), 88, 32)
    )
    keel = cl(bcid,
        '<path d="M88 -392 Q196 -336 194 -254 Q170 -182 98 -150 Q48 -236 88 -392 Z" fill="#f7de88" opacity=".94" stroke="none"/>'
        + chest_feathers + flank_feathers
        + _sun_rim("M106 -388 C166 -356 196 -296 184 -226", "#fffbe4", 4.5, .84))

    near_wing = _garuda_wing(-52, -314, 0.94, 0.90, w_near_rot, far=False)

    neck_sh = _lsh(blob([(76, -376), (140, -394), (204, -368), (196, -322), (140, -296), (92, -316)]), 6, 9, .22)
    neck, ncid = U([blob([(96, -390), (124, -450), (166, -510), (210, -548), (244, -536), (230, -476), (204, -408), (186, -346), (116, -344)]),
                    blob([(76, -378), (140, -396), (204, -370), (196, -324), (140, -298), (92, -318)])],
                   "#fbf8ee", (50, -550, 260, -280), shade=.14, light=.34)
    neck = neck_sh + neck + cl(ncid,
        "".join(f'<path d="M{72 + i * 26 + 12 * (j % 2)} {-298 - 30 * j + 6 * i} q11 15 22 0" stroke="#c8bfa8" stroke-width="3.2"/>' for j in range(4) for i in range(5))
        + '<path d="M216 -516 Q240 -456 222 -388" stroke="#e0d8c0" stroke-width="9" opacity=".68" stroke-linecap="round"/>')

    # Layered cascading neck hackles (2-tier overlapping ivory & golden-ochre raptor ruff plumes)
    hackles_side = "".join(
        f'<path d="M{hx - 14} {hy} Q{hx - 2} {hy + 38} {hx + 14} {hy + 4} Q{hx + 2} {hy - 8} {hx - 14} {hy} Z" '
        f'fill="{"#f4e8cc" if tier == 0 else "#f2cf6c"}" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M{hx} {hy + 2} L{hx - 2} {hy + 26}" stroke="{"#b89e72" if tier == 0 else "#b87a18"}" stroke-width="1.8" opacity=".78"/>'
        for tier, (hy, xs) in enumerate(((-366, (94, 122, 150, 178)), (-338, (86, 114, 142, 170, 194))))
        for hx in xs
    )
    # Ceremonial crimson-gold chest strap (angled baldric across Garuda's golden keel + solar medallion)
    chest_strap_side = (
        f'<path d="M74 -344 Q138 -314 196 -254" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
        f'<path d="M74 -344 Q138 -314 196 -254" fill="none" stroke="#9e2226" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M76 -344 Q138 -314 194 -254" fill="none" stroke="{GOLD}" stroke-width="5.6" stroke-dasharray="12 7" stroke-linecap="round"/>'
        f'<path d="M76 -352 Q140 -322 198 -262" fill="none" stroke="{GOLD}" stroke-width="2.8" opacity=".90"/>'
        f'<path d="M72 -336 Q134 -306 190 -246" fill="none" stroke="{GOLD}" stroke-width="2.8" opacity=".90"/>'
        f'<circle cx="152" cy="-296" r="16" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="152" cy="-296" r="9.5" fill="#c0392b" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="149" cy="-299" r="2.8" fill="#faf2dc" stroke="none"/>'
    )
    collar = (chest_strap_side + hackles_side
              + f'<path d="M104 -352 Q150 -326 200 -358" fill="none" stroke="{INK}" stroke-width="18"/>'
              + f'<path d="M104 -352 Q150 -326 200 -358" fill="none" stroke="{GOLD}" stroke-width="11"/>'
              + "".join(f'<circle cx="{118 + i * 20}" cy="{-344 + 5 * math.sin(i)}" r="4.8" fill="{RED}" stroke="{INK}" stroke-width="2"/>' for i in range(5)))

    # Sculpted fierce eagle-king head: sleek white head, aquiline hooked raptor beak with golden cere, fierce golden eye
    fh = part("M142 -396 Q142 -468 206 -478 Q254 -474 268 -436 Q262 -406 232 -396 Q190 -378 142 -396 Z", "#fbf8ee", (130, -482, 272, -376), shade=.14)
    cere = f'<path d="M242 -458 Q270 -460 278 -424 Q260 -414 244 -424 Z" fill="#f0b82c" stroke="{INK}" stroke-width="4.2"/>'
    # Pronounced sculpted aquiline hooked eagle beak
    ubeak = (part("M258 -456 C318 -456 346 -414 326 -344 C316 -332 304 -340 302 -360 C306 -392 284 -408 256 -410 Z", "#d84622", (254, -458, 346, -334), shade=.22, light=.38)
             + '<path d="M266 -448 C310 -446 326 -414 316 -364" fill="none" stroke="#ffc48c" stroke-width="3.6" opacity=".86" stroke-linecap="round"/>')
    lb_rot = 18 if pose == "roar" else 0
    lbeak = f'<g transform="rotate({lb_rot} 256 -404)">' + part("M254 -408 Q294 -404 302 -378 Q276 -384 254 -396 Z", "#f09e48", (252, -410, 304, -376), shade=.14) + '</g>'
    nose = '<ellipse cx="270" cy="-438" rx="7.5" ry="4.5" fill="#7a2a14" stroke-width="2.5"/><path d="M260 -422 Q292 -422 308 -390" fill="none" stroke="#7a2a14" stroke-width="3.4" opacity=".76"/>'
    # Fierce golden aquiline supraorbital brow ridge sweeping cleanly over raptor eye
    brow = (
        f'<path d="M176 -448 Q216 -476 260 -448 Q230 -454 186 -436 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
        f'<path d="M184 -449 Q218 -470 252 -449" fill="none" stroke="#f7e4a4" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
        f'<path d="M188 -438 Q222 -452 254 -445" fill="none" stroke="#9e4a12" stroke-width="2.8" opacity=".82"/>'
    )
    geye = eye(222, -434, 11.6, "bird", expr="fierce")
    # Richer tiered royal Vaishnava kirita crown + jeweled ear-pendant (makara-kundala)
    gcrown = (f'<path d="M148 -470 Q126 -544 186 -552 Q170 -502 190 -476 Z M168 -476 Q148 -528 198 -554 Q198 -510 208 -480 Z" fill="#d44424" stroke="{INK}" stroke-width="5"/>'
              f'<path d="M164 -470 L172 -528 L192 -492 L212 -548 L232 -492 L252 -524 L258 -470 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/>'
              f'<path d="M166 -474 H256" stroke="#fff3c0" stroke-width="4.2"/>'
              f'<circle cx="212" cy="-506" r="9" fill="#c0392b" stroke="{INK}" stroke-width="3"/><circle cx="182" cy="-488" r="5.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.4"/><circle cx="242" cy="-488" r="5.5" fill="#3a7cc8" stroke="{INK}" stroke-width="2.4"/>'
              f'<circle cx="212" cy="-548" r="6" fill="#fff2b6" stroke="{INK}" stroke-width="2.4"/>')
    gear = (f'<circle cx="174" cy="-416" r="11.5" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="174" cy="-416" r="5.2" fill="#c0392b" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M174 -404 v18" stroke="{GOLD}" stroke-width="5"/>'
            f'<path d="M166 -386 Q174 -364 182 -386 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="174" cy="-378" r="3" fill="#fff4c4" stroke="none"/>')
    hd = f'<g transform="translate(-44 88) scale(1.18)">{fh}{lbeak}{ubeak}{cere}{nose}{brow}{geye}{gcrown}{gear}</g>'

    tilt = 6 if pose in ("attack", "charge") else (-14 if pose == "roar" else -10)
    strike = pose in ("attack", "charge")
    core = (legset(62, True, strike=strike) + tail
            + f'<g transform="rotate({tilt} -20 -190)">' + far_wing + body + keel + '</g>'
            + legset(-24, False, strike=strike)
            + f'<g transform="rotate({tilt} -20 -190)">' + near_wing + neck + f'<g transform="translate(0 -50)">{hd}</g><g transform="translate(0 -28)">{collar}</g></g>')
    return _apply_view_3q(core, (-44, -326), view, sx=0.84 if is_3q else 1.0, skew=-5.2 if is_3q else 0.0)


# ======================================================================= AIRAVATA (FOUR-TUSKED ELEPHANT)
def _nettipattam_front(cx=0, cy=-510):
    """Authentic royal Kerala Nettipattam forehead tapestry for frontal Airavata:
    crimson velvet scalloped backing, embossed gold body, central Surya sunburst medallion,
    flanking Chandra crescents, concentric gold kumizh bead rows, royal painted tilak motifs, and silk tassels"""
    np_velvet = (f"M{cx - 78} {cy - 18} Q{cx} {cy - 98} {cx + 78} {cy - 18} "
                 f"Q{cx + 62} {cy + 50} {cx + 38} {cy + 116} Q{cx} {cy + 144} {cx - 38} {cy + 116} "
                 f"Q{cx - 62} {cy + 50} {cx - 78} {cy - 18} Z")
    np_gold = (f"M{cx - 68} {cy - 16} Q{cx} {cy - 88} {cx + 68} {cy - 16} "
               f"Q{cx + 54} {cy + 46} {cx + 32} {cy + 108} Q{cx} {cy + 132} {cx - 32} {cy + 108} "
               f"Q{cx - 54} {cy + 46} {cx - 68} {cy - 16} Z")
    o = (_lsh(np_velvet, 4, 8, .26)
         + f'<path d="{np_velvet}" fill="#9e2226" stroke="{INK}" stroke-width="5.2"/>'
         + f'<path d="{np_gold}" fill="{GOLD}" stroke="{INK}" stroke-width="4.6"/>'
         + f'<path d="M{cx - 58} {cy - 14} Q{cx} {cy - 76} {cx + 58} {cy - 14}" fill="none" stroke="#f7e4a4" stroke-width="3.6" opacity=".88" stroke-linecap="round"/>')
    # Central Surya sunburst boss with radiating embossed petals
    rays = "".join(
        f'<circle cx="{cx + 22 * math.cos(math.radians(a)):.1f}" cy="{cy - 8 + 22 * math.sin(math.radians(a)):.1f}" r="3.6" fill="#f7e4a4" stroke="{INK}" stroke-width="1.4"/>'
        for a in range(0, 360, 30)
    )
    o += (rays
          + f'<circle cx="{cx}" cy="{cy - 8}" r="18" fill="#f4cc54" stroke="{INK}" stroke-width="3.2"/>'
          + f'<circle cx="{cx}" cy="{cy - 8}" r="10.5" fill="#c83228" stroke="{INK}" stroke-width="2.2"/>'
          + f'<circle cx="{cx - 3}" cy="{cy - 11}" r="3.0" fill="#faf2dc" stroke="none"/>')
    # Flanking Chandra crescent bosses + jewel studs
    for sgn, jcol in ((-1, "#2f8f6a"), (1, "#3a7cc8")):
        o += (f'<circle cx="{cx + sgn * 34}" cy="{cy + 30}" r="12" fill="#f4cc54" stroke="{INK}" stroke-width="2.6"/>'
              + f'<circle cx="{cx + sgn * 34}" cy="{cy + 30}" r="6.8" fill="{jcol}" stroke="{INK}" stroke-width="1.8"/>'
              + f'<circle cx="{cx + sgn * 34 - 2}" cy="{cy + 28}" r="2.0" fill="#faf2dc" stroke="none"/>')
    # Lower royal painted tilak & embossed kumizh gold bead rows tapering down bridge of trunk
    for row, (ry, n_b, span) in enumerate(((cy + 62, 5, 36), (cy + 84, 4, 26), (cy + 104, 3, 16))):
        for k in range(n_b):
            bx = cx - span + k * (2 * span / max(1, n_b - 1))
            o += f'<circle cx="{bx:.1f}" cy="{ry:.1f}" r="4.6" fill="#f7e4a4" stroke="{INK}" stroke-width="1.8"/>'
    # Central lower ruby pendant + painted vermilion-gold tilak flame below nettipattam
    o += (f'<path d="M{cx} {cy + 40} L{cx + 12} {cy + 58} L{cx} {cy + 76} L{cx - 12} {cy + 58} Z" fill="#c83228" stroke="{INK}" stroke-width="2.4"/>'
          f'<circle cx="{cx}" cy="{cy + 58}" r="3.6" fill="#faf2dc" stroke="none"/>'
          # Royal ceremonial painted tilak & sandalwood-vermilion forehead motifs flanking temples
          f'<path d="M{cx - 88} {cy + 30} Q{cx - 74} {cy + 14} {cx - 60} {cy + 28} M{cx + 88} {cy + 30} Q{cx + 74} {cy + 14} {cx + 60} {cy + 28}" fill="none" stroke="#c83228" stroke-width="4.2" stroke-linecap="round"/>'
          f'<circle cx="{cx - 74}" cy="{cy + 18}" r="3.8" fill="{GOLD}" stroke="#c83228" stroke-width="1.8"/>'
          f'<circle cx="{cx + 74}" cy="{cy + 18}" r="3.8" fill="{GOLD}" stroke="#c83228" stroke-width="1.8"/>'
          + _tassel(cx - 66, cy + 22, "#c83228", GOLD, 24) + _tassel(cx + 66, cy + 22, "#c83228", GOLD, 24)
          + _tassel(cx - 44, cy + 88, "#c83228", GOLD, 20) + _tassel(cx + 44, cy + 88, "#c83228", GOLD, 20))
    return o


def _airavata_front(pose="idle"):
    """grand frontal temple Airavata: symmetrical fanned rose-lined ears, authentic Kerala Nettipattam forehead tapestry
    & royal painted tilak, expressive sculpted eyes, 4 upward-curving ivory tusks with gold bands, diamond-zari jhul
    with hanging bells, layered marigold/rudraksha garland, and sculpted golden pillar-leg anklets"""
    wh = "#eeeaf2"; dk = mix(wh, "#2a1d6a", .24); sd = mix(wh, "#1a1030", .34); pink = "#e6b8c6"
    expr = "fierce" if pose in ("roar", "attack", "charge") else "noble"
    # Broad fanned ears with warm pink cartilage folds & ceremonial painted ear dots
    def _fear(sgn):
        eo = f"M{sgn * 94} -478 C{sgn * 214} -582 {sgn * 292} -476 {sgn * 268} -362 C{sgn * 246} -282 {sgn * 168} -272 {sgn * 116} -336 Z"
        ei = f"M{sgn * 112} -456 C{sgn * 194} -530 {sgn * 248} -452 {sgn * 234} -372 C{sgn * 218} -314 {sgn * 166} -310 {sgn * 126} -356 Z"
        return (_lsh(eo, 5, 8, .20) + part(eo, mix(wh, "#7a6aa0", .10), (-300, -590, 300, -270), shade=.20, light=.34)
                + f'<path d="{ei}" fill="{pink}" opacity=".82" stroke="none"/>'
                + f'<path d="M{sgn * 124} -440 Q{sgn * 176} -414 {sgn * 224} -426 M{sgn * 124} -392 Q{sgn * 172} -376 {sgn * 216} -382" fill="none" stroke="#b07a8a" stroke-width="3.2" opacity=".68"/>'
                + _tassel(sgn * 122, -330, "#c83228", GOLD, 24))
    ears = _fear(-1) + _fear(1)
    # Enriched diamond-zari silk jhul cape visible across shoulders & flanks
    jh = _jhul_front_cape(174, -526, -342, "#b42c2a", GOLD, 0.80)
    # Pillar legs & broad domed body
    torso = blob([(-168, -360), (-124, -500), (0, -520), (124, -500), (168, -360), (154, -206), (0, -186), (-154, -206)])
    lf = blob([(-144, -260), (-150, -40), (-148, 6), (-56, 6), (-58, -40), (-58, -260)])
    rf = blob([(58, -260), (58, -40), (56, 6), (148, 6), (150, -40), (144, -260)])
    head = blob([(-118, -448), (-84, -568), (0, -594), (84, -568), (118, -448), (96, -342), (0, -318), (-96, -342)])
    body, cid = U([torso, lf, rf, head], wh, (-180, -600, 180, 12), shade=.22, light=.42)
    bdet = cl(cid,
        # Sculpted muscular elephant pillar-leg shin highlights, knee creases & broad pectoral swells
        "".join(f'<path d="M{cx - 42} {y} Q{cx} {y + 13} {cx + 42} {y}" stroke="{sd}" stroke-width="4.6" opacity=".56"/>' for cx in (-102, 102) for y in (-168, -146, -96))
        + f'<path d="M-112 -224 V-80 M112 -224 V-80" stroke="#faf2dc" stroke-width="8.0" opacity=".62" stroke-linecap="round"/>'
        + f'<path d="M-142 -260 Q-96 -222 -56 -246 M142 -260 Q96 -222 56 -246" stroke="{sd}" stroke-width="5.0" opacity=".52" stroke-linecap="round"/>'
        + f'<path d="M-98 -318 Q0 -254 98 -318" stroke="{sd}" stroke-width="4.8" opacity=".50"/>'
        # Sculpted elephant brow/cheek creases & tusk-sheath lip folds
        + f'<path d="M-104 -454 Q-76 -474 -48 -450 M104 -454 Q76 -474 48 -450" stroke="{sd}" stroke-width="4.8" opacity=".66" stroke-linecap="round"/>'
        + f'<path d="M-98 -414 Q-74 -404 -52 -416 M98 -414 Q74 -404 52 -416" stroke="{sd}" stroke-width="3.8" opacity=".54" stroke-linecap="round"/>'
        + f'<path d="M-64 -384 Q-48 -358 -54 -330 M64 -384 Q48 -358 54 -330" stroke="{sd}" stroke-width="4.5" opacity=".60" stroke-linecap="round"/>')
    # Draped flank jhul corner flaps visible in front of shoulders for crisp 2.5D depth
    jh_flanks = (
        f'<path d="M-168 -364 Q-148 -336 -122 -310 L-134 -270 Q-166 -292 -172 -334 Z" fill="#b42c2a" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M168 -364 Q148 -336 122 -310 L134 -270 Q166 -292 172 -334 Z" fill="#b42c2a" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-164 -344 L-132 -292 M164 -344 L132 -292" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        + _tbell(-150, -276, 0.78) + _tbell(150, -276, 0.78)
    )
    toes_ = "".join(f'<path d="M{cx + tx - 10} 5 Q{cx + tx} -20 {cx + tx + 10} 5 Z" fill="#efe4ca" stroke="{INK}" stroke-width="3.8"/>' for cx in (-102, 102) for tx in (-24, 0, 24))
    # Sculpted golden pillar-leg anklets (nupura) above toenails
    ank = _hoof_anklet(-102, -46, 44, GOLD, bell=True, gem="#2f8f6a") + _hoof_anklet(102, -46, 44, GOLD, bell=True, gem="#2f8f6a")
    # Layered rudraksha + marigold chest garlands draped below tusks with hanging golden temple bells
    garland = (_sacred_garland([(-124 + i * 31.0, -304 + 44 * math.sin(i / 8 * math.pi)) for i in range(9)], kind="rudraksha")
               + _sacred_garland([(-132 + i * 33.0, -284 + 62 * math.sin(i / 8 * math.pi)) for i in range(9)], kind="marigold", bell_sc=0.76, bell_step=2))
    # 4 gracefully upward-curving ivory tusks flanking the central trunk with carved multi-band gold tusk rings
    def _ftusk(sgn):
        return (f'<path d="M{sgn * 56} -358 C{sgn * 138} -334 {sgn * 192} -358 {sgn * 208} -426 C{sgn * 170} -378 {sgn * 124} -368 {sgn * 52} -386 Z" fill="#faf2dc" stroke="{INK}" stroke-width="5.5"/>'
                f'<path d="M{sgn * 68} -360 C{sgn * 134} -344 {sgn * 176} -360 {sgn * 194} -408" fill="none" stroke="#f7f0de" stroke-width="3.2" opacity=".90"/>'
                f'<path d="M{sgn * 48} -334 C{sgn * 118} -296 {sgn * 166} -312 {sgn * 180} -368 C{sgn * 146} -334 {sgn * 104} -330 {sgn * 44} -356 Z" fill="#efe2c2" stroke="{INK}" stroke-width="5.5"/>'
                # Upper tusk carved dual gold cuff rings + central ruby cabochon
                f'<path d="M{sgn * 94} -370 Q{sgn * 102} -356 {sgn * 98} -342 M{sgn * 114} -366 Q{sgn * 120} -354 {sgn * 116} -342" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
                f'<path d="M{sgn * 94} -370 Q{sgn * 102} -356 {sgn * 98} -342 M{sgn * 114} -366 Q{sgn * 120} -354 {sgn * 116} -342" fill="none" stroke="{GOLD}" stroke-width="6.8" stroke-linecap="round"/>'
                f'<path d="M{sgn * 104} -368 Q{sgn * 110} -355 {sgn * 107} -342" fill="none" stroke="#9e6214" stroke-width="2.6" stroke-linecap="round"/>'
                f'<circle cx="{sgn * 107}" cy="-355" r="4.2" fill="#c83228" stroke="{INK}" stroke-width="1.8"/>'
                f'<circle cx="{sgn * 107 - sgn * 1.1:.1f}" cy="-356.2" r="1.4" fill="#faf2dc" stroke="none"/>'
                # Lower tusk carved gold cuff ring + emerald cabochon
                f'<path d="M{sgn * 84} -338 Q{sgn * 90} -324 {sgn * 86} -312 M{sgn * 100} -333 Q{sgn * 106} -322 {sgn * 102} -310" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>'
                f'<path d="M{sgn * 84} -338 Q{sgn * 90} -324 {sgn * 86} -312 M{sgn * 100} -333 Q{sgn * 106} -322 {sgn * 102} -310" fill="none" stroke="{GOLD}" stroke-width="5.8" stroke-linecap="round"/>'
                f'<circle cx="{sgn * 94}" cy="-323" r="3.6" fill="#2f8f6a" stroke="{INK}" stroke-width="1.6"/>')
    tusks = _ftusk(-1) + _ftusk(1)
    # Central trunk (raised in roar/attack) with ceremonial painted tilak floral motif & sculpted tip nostrils
    if pose == "roar":
        tr_pts = [(0, -372), (10, -296), (34, -220), (88, -236), (114, -310), (96, -376)]
    else:
        tr_pts = [(0, -372), (0, -278), (4, -186), (14, -110), (36, -68), (64, -84)]
    trunk, tcid = U([tube(tr_pts, [48, 40, 32, 24, 18, 12])], wh, (-60, -400, 140, -50), shade=.20, light=.36)
    tr_rings = cl(tcid,
        "".join(f'<path d="M{px - 26} {py} Q{px} {py + 12} {px + 26} {py}" stroke="{sd}" stroke-width="3.8" opacity=".64"/>' for px, py in tr_pts[1:5])
        # Royal painted ceremonial vermilion-gold tilak lotus motif on trunk bridge
        + f'<path d="M-16 -344 Q0 -330 16 -344 M-12 -316 Q0 -304 12 -316" fill="none" stroke="#c83228" stroke-width="3.8" opacity=".82" stroke-linecap="round"/>'
        + f'<circle cx="0" cy="-326" r="5.5" fill="{GOLD}" stroke="#c83228" stroke-width="2.0"/>'
        + f'<path d="M-22 -260 Q0 -248 22 -260" fill="none" stroke="{GOLD}" stroke-width="7.0" opacity=".92"/>')
    # Crown crest atop nettipattam + expressive lidded noble eyes
    frontlet = (_nettipattam_front(0, -510)
                + f'<path d="M-24 -582 Q0 -618 24 -582 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
                + f'<circle cx="0" cy="-606" r="6.2" fill="#c83228" stroke="{INK}" stroke-width="2.2"/>'
                + f'<circle cx="-1.8" cy="-607.8" r="1.8" fill="#faf2dc" stroke="none"/>')
    ele_expr = "fierce" if pose in ("roar", "attack", "charge") else "gentle"
    eyes = (eye(-76, -432, 12.2, "ele", expr=ele_expr) + eye(76, -432, 12.2, "ele", expr=ele_expr)
            + f'<path d="M-100 -450 Q-76 -466 -52 -446 M100 -450 Q76 -466 52 -446" fill="none" stroke="{sd}" stroke-width="4.2" opacity=".72" stroke-linecap="round"/>')
    return ears + jh + body + bdet + jh_flanks + toes_ + ank + garland + tusks + trunk + tr_rings + frontlet + eyes, (0, -568)

def airavata(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("airavata", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Airavata: celestial milk-white lilac-toned elephant with FOUR gracefully upward-curving ivory tusks (2 far + 2 near with gold rings),
    sculpted pillar legs with knee creases & 3 arched forward toenails, prehensile ridged trunk, expressive almond eye & silk-lined ear folds,
    Kerala Netti-Pattam forehead armor, and lavish crimson-gold silk jhul caparison with zari brocade, bells & tassels"""
    if view == "front":
        return _airavata_front(pose=pose)
    wh = "#eeeaf2"; dk = mix(wh, "#2a1d6a", .24); sd = mix(wh, "#1a1030", .34); lt = "#faf2dc"
    pink = "#e6b8c6"
    TORSO = "M-288 -330 C-292 -454 -200 -510 -100 -512 L120 -512 C226 -506 282 -444 288 -340 C284 -244 252 -196 200 -188 L-200 -188 C-262 -198 -286 -260 -288 -330 Z"
    HIND = "M-290 -380 C-304 -290 -292 -232 -272 -198 C-262 -156 -264 -98 -260 -42 L-156 -42 C-156 -96 -166 -140 -144 -176 C-132 -202 -122 -240 -114 -300 L-120 -400 Z"
    FORE = "M102 -400 C110 -320 110 -248 118 -188 C122 -140 124 -88 120 -42 L222 -42 C220 -88 228 -140 232 -188 C246 -248 238 -330 228 -420 Z"
    foot = lambda cx, w=66: f"M{cx - w + 12} -106 C{cx - w + 8} -68 {cx - w - 4} -22 {cx - w + 10} 6 L{cx + w - 8} 6 C{cx + w + 6} -22 {cx + w - 8} -68 {cx + w - 12} -106 Z"
    HEAD = "M176 -440 C170 -534 262 -590 344 -554 C402 -528 424 -462 414 -398 C402 -330 336 -300 282 -332 C236 -354 196 -384 176 -440 Z"
    if pose == "roar":
        trunk_pts = [(366, -400), (424, -366), (484, -372), (528, -424), (524, -496), (486, -546), (452, -536)]
    elif pose in ("charge", "attack"):
        trunk_pts = [(366, -400), (416, -328), (434, -238), (410, -172), (374, -184), (376, -220)]
    else:
        trunk_pts = [(366, -400), (408, -316), (428, -214), (422, -116), (446, -54), (496, -52), (518, -94)]
    TRUNK = tube(trunk_pts, [56, 48, 39, 31, 24, 18, 12] if len(trunk_pts) == 7 else [56, 46, 36, 26, 20, 14])

    # Sculpted 4-tusk graceful UPWARD-SWEEPING ivory curve (2 far behind trunk)
    tusk_far = (f'<path d="M372 -368 C438 -336 510 -344 548 -414 C510 -366 446 -362 374 -398 Z" fill="#dcd0b2" stroke="{INK}" stroke-width="5.5"/>'
                f'<path d="M366 -336 C420 -304 478 -304 510 -362 C474 -326 426 -326 368 -364 Z" fill="#d2c4a4" stroke="{INK}" stroke-width="5.5"/>')

    far_dx_h, far_dx_f = 94, -88
    far, _ = U([_shift_path(HIND, far_dx_h), foot(-208 + far_dx_h)], mix(wh, "#2a1d6a", .30), (-200, -420, 0, 10), shade=.18, light=.14)
    far2, _ = U([_shift_path(FORE, far_dx_f), foot(171 + far_dx_f)], mix(wh, "#2a1d6a", .30), (0, -420, 200, 10), shade=.18, light=.14)
    body, cid = U([TORSO, HIND, FORE, foot(-208), foot(171), HEAD, TRUNK], wh, (-310, -594, 550, 10), shade=.22, light=.42)

    toe = ""
    for cx in (-208, 171):
        for tx in (-22, 6, 34):
            toe += f'<path d="M{cx + tx - 11} 5 Q{cx + tx} -22 {cx + tx + 11} 5 Z" fill="#efe4ca" stroke="{INK}" stroke-width="4"/>'
    for cx in (-208 + far_dx_h, 171 + far_dx_f):
        for tx in (-12, 14, 38):
            toe += f'<path d="M{cx + tx - 9} 5 Q{cx + tx} -18 {cx + tx + 9} 5 Z" fill="#cfc4b0" stroke="{INK}" stroke-width="3.5"/>'

    tx_end, ty_end = trunk_pts[-1]
    trunk_tip = f'<path d="M{tx_end - 6} {ty_end - 10} Q{tx_end + 12} {ty_end - 12} {tx_end + 6} {ty_end + 8} Q{tx_end - 2} {ty_end + 14} {tx_end - 10} {ty_end + 4}" fill="{wh}" stroke="{INK}" stroke-width="4.5"/>'

    det = cl(cid,
        f'<path d="M-300 -230 Q-120 -156 100 -222 Q200 -156 300 -240 V-150 H-300 Z" fill="{dk}" opacity=".38" stroke="none"/>'
        f'<path d="M-240 -444 Q-160 -498 -60 -498" stroke="{lt}" stroke-width="14" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M-284 -360 C-248 -300 -238 -270 -248 -210 M-122 -396 C-86 -330 -102 -250 -146 -190" stroke="{sd}" stroke-width="5.5" opacity=".55"/>'
        f'<path d="M-230 -440 C-188 -380 -178 -300 -198 -240" stroke="{lt}" stroke-width="11" opacity=".55" stroke-linecap="round"/>'
        f'<path d="M108 -420 C152 -380 190 -300 180 -210" stroke="{sd}" stroke-width="5.5" opacity=".55"/>'
        f'<path d="M114 -440 C144 -430 200 -400 220 -330" stroke="{lt}" stroke-width="11" opacity=".6" stroke-linecap="round"/>'
        # Deepened muscular shoulder/deltoid, elbow, stifle, knee & ankle skin-fold contours on elephant pillar legs
        + f'<path d="M-246 -286 Q-208 -254 -158 -278 M124 -296 Q172 -264 224 -294" stroke="{sd}" stroke-width="5.2" opacity=".54" stroke-linecap="round"/>'
        + f'<path d="M-244 -198 Q-234 -120 -232 -66 M140 -206 Q146 -124 144 -66" stroke="{lt}" stroke-width="9.0" opacity=".62" stroke-linecap="round"/>'
        + f'<path d="M-166 -208 Q-176 -124 -168 -68 M214 -216 Q216 -128 210 -68" stroke="{sd}" stroke-width="4.8" opacity=".46" stroke-linecap="round"/>'
        + "".join(f'<path d="M{cx - 48} {y} Q{cx} {y + 16} {cx + 48} {y}" stroke="{sd}" stroke-width="4.8" opacity=".60"/>' for cx in (-208, 171) for y in (-174, -154))
        + "".join(f'<path d="M{cx - 46} {y} Q{cx} {y + 11} {cx + 46} {y}" stroke="{sd}" stroke-width="3.8" opacity=".44"/>' for cx in (-208, 171) for y in (-106, -80))
        + f'<path d="M190 -482 Q250 -522 330 -522" stroke="{lt}" stroke-width="12" opacity=".76" stroke-linecap="round"/>'
        # Sculpted trunk-base tusk socket lip & prehensile trunk folds + sunlit anterior trunk ridge
        + f'<path d="M332 -404 Q354 -374 340 -332" stroke="{sd}" stroke-width="5.5" opacity=".62" stroke-linecap="round"/>'
        + ("".join(f'<path d="M{384 + 10 * i + (i * i)} {-380 + 46 * i} q{28 - 3 * i} 12 {42 - 5 * i} -4" stroke="{sd}" stroke-width="4.5" opacity=".72"/>' for i in range(7)) if pose == "idle" else "")
        + f'<path d="M362 -340 Q400 -230 394 -122" stroke="{lt}" stroke-width="9.5" opacity=".62" stroke-linecap="round"/>')

    # Sculpted silk-lined elephant ear with expressive layered pink cartilage folds & curled rim
    ear_o = "M258 -484 C196 -592 94 -542 84 -430 C82 -338 150 -288 216 -322 C250 -344 264 -400 258 -484 Z"
    ear_sh = _lsh(ear_o, 5, 9, .18)
    ear, ecid = U([ear_o], mix(wh, "#7a6aa0", .12), (80, -592, 270, -288), shade=.20, light=.34)
    ear_in = cl(ecid,
        f'<path d="M248 -450 C200 -540 124 -500 116 -430 C114 -364 160 -328 214 -348 C240 -366 248 -400 248 -450 Z" fill="{pink}" opacity=".84" stroke="none"/>'
        f'<path d="M246 -466 C198 -552 108 -514 98 -432" fill="none" stroke="#faf2dc" stroke-width="5" opacity=".72" stroke-linecap="round"/>'
        + "".join(f'<path d="M252 -470 Q{196 - 8 * i} {-420 + 16 * i} {130 + 6 * i} {-472 + 34 * i}" stroke="#b07a8a" stroke-width="3.2" opacity=".68"/>' for i in range(6)))

    # Sculpted near pair of gracefully UPWARD-SWEEPING ivory tusks (total = 4 tusks!) with golden filigree rings
    tusk = (f'<path d="M348 -364 C418 -324 496 -330 538 -404 C496 -354 432 -354 344 -398 Z" fill="#fff7e2" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M366 -362 C424 -338 480 -344 518 -388" fill="none" stroke="#faf2dc" stroke-width="3.8" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M342 -330 C400 -292 460 -292 496 -352 C456 -314 406 -316 338 -362 Z" fill="#f2e6c6" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M356 -326 C404 -304 446 -306 476 -338" fill="none" stroke="#fffbf0" stroke-width="3.2" opacity=".84" stroke-linecap="round"/>')
    # Carved multi-band gold tusk rings with recessed filigree grooves & cabochon gems (snugly wrapping near tusks)
    band = (
        # Upper tusk carved dual rings + ruby boss
        f'<path d="M354 -396 Q342 -372 348 -356 M414 -362 Q409 -344 416 -330 M428 -358 Q424 -342 430 -330" fill="none" stroke="{INK}" stroke-width="12.0" stroke-linecap="round"/>'
        f'<path d="M354 -396 Q342 -372 348 -356 M414 -362 Q409 -344 416 -330 M428 -358 Q424 -342 430 -330" fill="none" stroke="{GOLD}" stroke-width="7.4" stroke-linecap="round"/>'
        f'<path d="M421 -360 Q417 -343 423 -330" fill="none" stroke="#9e6214" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="420" cy="-346" r="4.6" fill="#c83228" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="418.8" cy="-347.2" r="1.4" fill="#faf2dc" stroke="none"/>'
        # Lower tusk carved gold cuff + emerald boss
        f'<path d="M396 -326 Q391 -310 398 -298 M409 -322 Q405 -308 411 -298" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        f'<path d="M396 -326 Q391 -310 398 -298 M409 -322 Q405 -308 411 -298" fill="none" stroke="{GOLD}" stroke-width="6.4" stroke-linecap="round"/>'
        f'<circle cx="403" cy="-311" r="4.0" fill="#2f8f6a" stroke="{INK}" stroke-width="1.6"/>'
    )
    trunk_band = ("".join(f'<path d="M{404 + 5 * i} {-340 + 46 * i} q28 12 40 -6" fill="none" stroke="{GOLD}" stroke-width="7.5"/>' for i in (0, 2, 4)) if pose == "idle" else "")

    # Authentic Kerala/temple jeweled Netti-Pattam forehead armor
    np_base = "M256 -534 C308 -584 388 -564 414 -482 C424 -434 422 -384 414 -348 C398 -364 386 -394 378 -424 C362 -458 326 -472 288 -484 C264 -494 248 -514 256 -534 Z"
    np_in = "M274 -528 C316 -568 378 -550 398 -482 C406 -444 406 -406 400 -378 C388 -406 374 -442 344 -462 C314 -480 282 -492 274 -528 Z"
    np_beads = "".join(
        f'<circle cx="{bx}" cy="{by}" r="4.2" fill="#fff7dc" stroke="{INK}" stroke-width="1.8"/>'
        for bx, by in ((276, -536), (298, -552), (324, -558), (352, -554), (376, -540), (394, -516), (406, -486), (412, -454), (414, -420), (412, -386))
    )
    np_tassels = (_tassel(264, -504, "#c83228", GOLD, 26)
                  + _tassel(294, -482, "#c83228", GOLD, 24)
                  + _tassel(386, -396, "#c83228", GOLD, 24)
                  + _tassel(412, -348, "#c83228", GOLD, 28))
    np_velv_s = "M248 -536 C304 -594 394 -572 420 -484 C430 -434 428 -382 418 -342 C398 -360 384 -392 374 -424 C358 -458 320 -474 282 -486 C256 -496 240 -516 248 -536 Z"
    np_rays_s = "".join(
        f'<circle cx="{342 + 21 * math.cos(math.radians(a)):.1f}" cy="{-516 + 21 * math.sin(math.radians(a)):.1f}" r="3.2" fill="#f7e4a4" stroke="{INK}" stroke-width="1.3"/>'
        for a in range(0, 360, 45)
    )
    frontlet = (_lsh(np_velv_s, 6, 9, .26)
                + f'<path d="{np_velv_s}" fill="#9e2226" stroke="{INK}" stroke-width="5.2"/>'
                + f'<path d="{np_base}" fill="{GOLD}" stroke="{INK}" stroke-width="5.2"/>'
                + f'<path d="{np_in}" fill="#e6a828" stroke="{INK}" stroke-width="3"/>'
                + _sun_rim("M268 -534 C314 -576 382 -558 406 -486", "#f7e4a4", 4.0, .90)
                + np_rays_s
                + f'<circle cx="342" cy="-516" r="16" fill="#f4cc54" stroke="{INK}" stroke-width="3.2"/>'
                + f'<circle cx="342" cy="-516" r="10" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/><circle cx="339" cy="-519" r="3" fill="#faf2dc" stroke="none"/>'
                + f'<circle cx="386" cy="-476" r="11" fill="#f4cc54" stroke="{INK}" stroke-width="2.8"/>'
                + f'<circle cx="386" cy="-476" r="6.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.2"/>'
                + f'<circle cx="300" cy="-514" r="9.5" fill="#f4cc54" stroke="{INK}" stroke-width="2.5"/>'
                + f'<circle cx="300" cy="-514" r="5.5" fill="#3a7cc8" stroke="{INK}" stroke-width="2"/>'
                + f'<path d="M392 -434 Q404 -416 404 -390" fill="none" stroke="#f7e4a4" stroke-width="3.5" opacity=".84"/>'
                + f'<circle cx="402" cy="-422" r="6.5" fill="#c0392b" stroke="{INK}" stroke-width="2.2"/>'
                + f'<path d="M262 -498 Q250 -454 248 -414" fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-dasharray="6 4"/>'
                + np_beads + np_tassels)
    earj = (f'<circle cx="248" cy="-410" r="11" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
            + _tassel(248, -398, "#c83228", GOLD, 36))

    # Lavish ornate silk jhul caparison with zari brocade, crupper strap, gold bells & pearl festoons
    clt = (_jhul(-136, -508, 134, -310, "#b42c2a")
           + f'<path d="M-126 -498 Q-204 -434 -220 -326" fill="none" stroke="{INK}" stroke-width="14" opacity=".78"/>'
           + f'<path d="M-126 -498 Q-204 -434 -220 -326" fill="none" stroke="{GOLD}" stroke-width="8"/>'
           + f'<path d="M126 -494 Q176 -436 184 -326" fill="none" stroke="{GOLD}" stroke-width="7.5" opacity=".88"/>')
    fringe = "".join(f'<path d="M{-128 + 14 * i} -306 v22" stroke="#e8c05c" stroke-width="3.8"/><circle cx="{-128 + 14 * i}" cy="-280" r="3.8" fill="#f0c858" stroke="{INK}" stroke-width="1.5"/>' for i in range(19))
    chain = "".join(
        f'<path d="M{-112 + 74 * i} -308 q37 38 74 0" fill="none" stroke="{GOLD}" stroke-width="5.5"/>'
        + _tbell(-75 + 74 * i, -284, 0.88)
        + _tassel(-112 + 74 * i, -304, "#b42c2a", GOLD, 24)
        for i in range(4)
    ) + _sacred_garland([(174 + 14 * i, -384 + 22 * i) for i in range(6)], kind="mixed", bell_sc=0.72, bell_step=2)
    tail = (f'<path d="M-290 -400 C-330 -340 -334 -280 -322 -200" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M-290 -400 C-330 -340 -334 -280 -322 -200" fill="none" stroke="{wh}" stroke-width="12" stroke-linecap="round"/>'
            + part("M-322 -204 Q-352 -176 -340 -126 Q-322 -150 -318 -116 Q-298 -156 -306 -204 Z", "#4a3a54", (-352, -204, -296, -116)))
    # Royal ceremonial painted tilak motif on cheek & trunk bridge + sculpted golden pillar-leg anklets
    painted_tilak = (f'<path d="M312 -404 Q336 -392 356 -406" fill="none" stroke="#c83228" stroke-width="4.2" opacity=".82" stroke-linecap="round"/>'
                     f'<circle cx="334" cy="-396" r="4.5" fill="{GOLD}" stroke="#c83228" stroke-width="1.8"/>'
                     f'<path d="M398 -358 Q416 -350 432 -362" fill="none" stroke="#c83228" stroke-width="4.0" opacity=".80" stroke-linecap="round"/>')
    ank_e = (_hoof_anklet(-208 + far_dx_h, -42, 42, GOLD, bell=False, gem="#2f8f6a")
             + _hoof_anklet(171 + far_dx_f, -42, 42, GOLD, bell=False, gem="#2f8f6a")
             + _hoof_anklet(-208, -44, 46, GOLD, bell=True, gem="#2f8f6a")
             + _hoof_anklet(171, -44, 46, GOLD, bell=True, gem="#2f8f6a"))
    expr_e = "fierce" if pose in ("roar", "attack", "charge") else "gentle"
    # Expressive deeply lidded elephant eye with sculpted warm upper lid hood & noble cheek fold
    ae = (eye(346, -440, 13.4, "ele", expr=expr_e)
          + f'<path d="M314 -464 Q346 -488 380 -458" fill="none" stroke="{sd}" stroke-width="5.6" opacity=".80" stroke-linecap="round"/>'
          + f'<path d="M320 -454 Q346 -472 372 -452" fill="none" stroke="#faf2dc" stroke-width="2.6" opacity=".68" stroke-linecap="round"/>'
          + f'<path d="M322 -420 Q346 -408 370 -422" fill="none" stroke="{sd}" stroke-width="4.0" opacity=".64" stroke-linecap="round"/>')

    ear_sc = 0.80 if pose == "roar" else 0.75
    core = (far + far2 + tail + tusk_far + body + det + trunk_tip + toe + ank_e + clt + fringe + chain
            + f'<g transform="translate(258 -440) scale({ear_sc:.2f}) translate(-258 440)">' + ear_sh + ear + ear_in + '</g>'
            + earj + trunk_band + painted_tilak + tusk + band
            + frontlet + ae)
    if pose == "charge":
        return _apply_view_3q(f'<g transform="rotate(6 0 -200)">{core}</g>', (-10, -502), view)
    return _apply_view_3q(core, (-10, -505), view)


MOUNTS = dict(lion=lion, narasimhi=lambda: lion("#e8c070", ("#a8501c", "#6a2a10"), 1),
              hamsa=hamsa, nandi=nandi, peacock=peacock, garuda=garuda, mahisha=mahisha, airavata=airavata)


# ======================================================================= HORSE, ARUNA & RATHA
def _hoof(p, q, c):
    a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return f'<g transform="translate({q[0]:.0f} {q[1]:.0f}) rotate({a:.0f})"><path d="M-6 -12 L22 -10 Q28 0 22 11 L-6 13 Z" fill="{c}" stroke="{INK}" stroke-width="4.5"/></g>'

POSES = dict(
    reach=([(72, -196), (140, -150), (205, -128), (258, -100)], [(-84, -204), (-160, -160), (-226, -110), (-286, -76)]),
    stride=([(72, -196), (136, -128), (160, -74), (178, -22)], [(-84, -204), (-130, -132), (-176, -70), (-196, -20)]),
    tuck=([(72, -196), (132, -134), (104, -96), (66, -66)], [(-84, -204), (-36, -140), (-90, -84), (-82, -34)]),
    lift=([(72, -196), (130, -150), (176, -168), (230, -150)], [(-84, -204), (-128, -140), (-120, -80), (-96, -34)]),
)

def horse(x=0, col="#c98a4a", mane="#4a2a18", shade=.0, pose="reach", cap="#b0382a"):
    """galloping horse in profile (Konark-style): sculpted barrel torso, muscular croup & shoulder, arched crest neck,
    refined equine head with jeweled bridle, flowing layered mane & tail, ornate caparison, articulated jointed legs"""
    col = _safe_crayon_hex(col, "#c98a4a")
    mane = _safe_crayon_hex(mane, "#4a2a18")
    cap = _safe_crayon_hex(cap, "#b0382a")
    x = _v_fin(x, 0.0); shade = _v_fin(shade, 0.0, lo=0.0, hi=1.0)
    c = mix(col, "#1a1030", shade); dk = mix(c, "#1a1030", .32); lt = mix(c, "#faf2dc", .38)
    fp, hp = POSES.get(pose, POSES["reach"])
    W_f = [32, 20, 13, 12]
    W_h = [38, 22, 13, 12]
    def lim(pts, cc, hc="#2a1d3a", is_fore=True):
        return (part(tube([(x + a, b) for a, b in pts], W_f if is_fore else W_h), cc, (x - 310, -250, x + 310, 10), shade=.18, light=.28)
                + _hoof((x + pts[-2][0], pts[-2][1]), (x + pts[-1][0], pts[-1][1]), hc))
    far = lim(fp[:1] + [(a + 14, b - 6) for a, b in fp[1:]], dk, is_fore=True) if pose != "tuck" else lim(fp, dk, is_fore=True)
    far += lim([(a + 10, b - 4) for a, b in hp], dk, is_fore=False)
    tail = (f'<path d="M{x - 102} -244 C{x - 186} -312 {x - 256} -266 {x - 278} -224 '
            f'Q{x - 216} -252 {x - 166} -226 C{x - 234} -220 {x - 272} -174 {x - 266} -154 '
            f'Q{x - 196} -190 {x - 114} -214 Z" fill="{mane}" stroke="{INK}" stroke-width="5.5"/>'
            + "".join(f'<path d="M{x - 106 - i * 24} {-240 + i * 7} Q{x - 186 - i * 18} {-266 + i * 22} {x - 244 + i * 6} {-206 + i * 15}" fill="none" stroke="{mix(mane, "#fff6dc", .34)}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>' for i in range(4)))
    body = part(f"M{x - 124} -242 C{x - 128} -294 {x - 68} -302 {x - 10} -282 C{x + 40} -268 {x + 82} -298 {x + 124} -288 C{x + 150} -278 {x + 148} -208 {x + 122} -162 C{x + 92} -132 {x + 28} -130 {x - 36} -144 C{x - 98} -156 {x - 122} -186 {x - 124} -242 Z",
                c, (x - 130, -306, x + 152, -126), shade=.22, light=.36)
    chest = (f'<path d="M{x + 116} -256 Q{x + 152} -204 {x + 98} -150" fill="none" stroke="{dk}" stroke-width="5.2" opacity=".55"/>'
             f'<path d="M{x - 42} -148 Q{x + 24} -130 {x + 76} -148" fill="none" stroke="{lt}" stroke-width="6" opacity=".62"/>'
             + _sun_rim(f"M{x - 108} -278 Q{x - 30} -294 {x + 88} -286", "#fff8dc", 3.6, .68))
    haunch = bulge(x - 84, -218, 74, 72, c) + bulge(x + 86, -224, 62, 68, c)
    neck = part(f"M{x + 74} -282 C{x + 112} -332 {x + 128} -382 {x + 136} -406 L{x + 202} -384 C{x + 194} -306 {x + 152} -232 {x + 130} -206 Z",
                c, (x + 70, -410, x + 206, -204), shade=.20, light=.34)
    head = part(f"M{x + 130} -404 Q{x + 166} -438 {x + 212} -408 C{x + 246} -378 {x + 266} -344 {x + 272} -324 Q{x + 274} -304 {x + 250} -308 Q{x + 216} -318 {x + 192} -344 Q{x + 168} -354 {x + 142} -370 Z",
                c, (x + 124, -440, x + 276, -300), shade=.18, light=.34)
    mn = (f'<path d="M{x + 134} -406 C{x + 74} -390 {x + 48} -314 {x + 48} -276 Q{x + 64} -312 {x + 82} -322 '
          f'Q{x + 54} -278 {x + 56} -238 Q{x + 92} -292 {x + 112} -308 Q{x + 106} -266 {x + 124} -226 '
          f'Q{x + 134} -298 {x + 158} -344 Z" fill="{mane}" stroke="{INK}" stroke-width="5.5"/>'
          + "".join(f'<path d="M{x + 130 - 6 * i} {-398 + 20 * i} Q{x + 92 - 8 * i} {-370 + 22 * i} {x + 68 - 4 * i} {-320 + 18 * i}" fill="none" stroke="{mix(mane, "#fff6dc", .34)}" stroke-width="3.2" opacity=".78" stroke-linecap="round"/>' for i in range(5)))
    plume = f'<path d="M{x + 166} -426 Q{x + 146} -472 {x + 170} -492 Q{x + 190} -464 {x + 186} -432 Z" fill="#d94a2a" stroke="{INK}" stroke-width="4.5"/><path d="M{x + 170} -434 Q{x + 166} -462 {x + 172} -480" fill="none" stroke="{GOLD}" stroke-width="3.5"/>'
    ear = part(f"M{x + 154} -412 L{x + 166} -454 L{x + 184} -414 Z", c, (x + 150, -456, x + 186, -410), shade=.12)
    brid = (f'<path d="M{x + 154} -404 Q{x + 188} -390 {x + 224} -398" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
            f'<path d="M{x + 196} -402 Q{x + 220} -360 {x + 248} -332" fill="none" stroke="#8a261e" stroke-width="8.0"/>'
            f'<path d="M{x + 196} -402 Q{x + 220} -360 {x + 248} -332" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-dasharray="8 7"/>'
            f'<path d="M{x + 160} -398 L{x + 196} -346" stroke="#8a261e" stroke-width="5.8" fill="none"/>'
            f'<circle cx="{x + 208}" cy="-396" r="6.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/><circle cx="{x + 208}" cy="-396" r="2.8" fill="#c83228" stroke="none"/>'
            f'<circle cx="{x + 248}" cy="-332" r="6.8" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>')
    # Flaring sculpted equine nostril with warm rose-terracotta inner crescent & expressive muzzle fold
    nostril = (f'<path d="M{x + 252} -324 Q{x + 260} -332 {x + 268} -322 Q{x + 264} -314 {x + 254} -318 Z" fill="#8e3c36" stroke="{INK}" stroke-width="2.8"/>'
               f'<ellipse cx="{x + 261}" cy="-322" rx="4.2" ry="2.8" fill="#24121c" stroke="none"/>'
               f'<path d="M{x + 250} -328 Q{x + 260} -336 {x + 270} -328" fill="none" stroke="{lt}" stroke-width="2.6" opacity=".80" stroke-linecap="round"/>'
               f'<path d="M{x + 236} -311 Q{x + 252} -308 {x + 266} -314" fill="none" stroke="{dk}" stroke-width="3.8" stroke-linecap="round"/>')
    capar = (_jhul(x - 44, -286, x + 70, -188, cap)
             + f'<path d="M{x + 108} -262 Q{x + 148} -210 {x + 104} -168" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
             + _sacred_garland([(x + 114 + 14 * math.sin(i / 4 * math.pi), -254 + i * 20) for i in range(5)], kind="mixed", bell_sc=0.62, bell_step=2))
    near = lim(fp, c, is_fore=True) + lim(hp, c, is_fore=False)
    return far + tail + body + haunch + chest + near + neck + mn + head + ear + brid + nostril + capar + plume + eye(x + 202, -378, 9.6, "horse", expr="fierce")

def _fetlock_tuft(x, y, col, sgn=1, sc=1.0):
    """feathered equine fetlock hair tuft draping cleanly above the hoof"""
    lt = mix(col, "#faf2dc", .52)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sgn * sc:.2f} {sc:.2f})">'
            f'<path d="M-12 -18 Q-28 -4 -22 14 Q-12 6 -8 18 Q-2 6 6 14 Q10 -4 4 -18 Z" fill="{col}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M-10 -12 Q-18 -2 -14 8 M-4 -10 Q-8 0 -4 10" fill="none" stroke="{lt}" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>'
            f'</g>')

def _ashva_front(col="#f4ede0", mane="#c8a878", pose="idle", cap="#b0382a"):
    """noble frontal hero Ashva / Uchchaihshravas stallion: arched muscular neck & chest, flowing layered mane,
    expressive bridled head with flaring sculpted nostrils, grand multi-plume forehead crest, diamond-zari jhul cape,
    layered marigold/rudraksha garland, feathered fetlocks, and sculpted golden hoof-bands"""
    dk = mix(col, "#1a1030", .26); lt = "#faf2dc"
    mn_dk = mix(mane, "#4a2c14", .32); mn_hi = mix(mane, "#faf2dc", .48)
    expr = "fierce" if pose in ("attack", "roar", "charge") else "noble"
    # Multi-layered flowing wind-swept mane cascading symmetrically on both sides of the arched neck
    def _fmane(sgn):
        return (f'<path d="M{sgn * 42} -436 C{sgn * 116} -406 {sgn * 134} -324 {sgn * 108} -244 '
                f'Q{sgn * 84} -272 {sgn * 66} -254 Q{sgn * 82} -310 {sgn * 44} -326 Z" fill="{mn_dk}" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M{sgn * 44} -446 C{sgn * 104} -412 {sgn * 116} -336 {sgn * 92} -266 '
                f'Q{sgn * 68} -294 {sgn * 46} -282 Z" fill="{mane}" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M{sgn * 54} -426 C{sgn * 94} -388 {sgn * 98} -332 {sgn * 80} -282 M{sgn * 64} -392 C{sgn * 92} -356 {sgn * 96} -310 {sgn * 86} -268" '
                f'fill="none" stroke="{mn_hi}" stroke-width="3.6" opacity=".84" stroke-linecap="round"/>')
    mn_bg = _fmane(-1) + _fmane(1)
    # Enriched diamond-zari royal jhul caparison cape peeking behind shoulders
    cap_bg = _jhul_front_cape(122, -372, -296, cap, GOLD, 0.72)
    torso = blob([(-108, -288), (-82, -348), (0, -366), (82, -348), (108, -288), (94, -180), (0, -152), (-94, -180)])
    if pose in ("attack", "roar"):
        lf = tube([(-64, -252), (-98, -196), (-82, -138), (-56, -104)], [30, 21, 15, 14])
        rf = tube([(64, -252), (98, -196), (82, -138), (56, -104)], [30, 21, 15, 14])
        hv = hoofp(-56, "#2a1d3a", 16, 22) + hoofp(56, "#2a1d3a", 16, 22)
        fet = _fetlock_tuft(-62, -110, mane, 1, 0.92) + _fetlock_tuft(62, -110, mane, -1, 0.92)
        ank = _hoof_anklet(-58, -126, 18, GOLD, bell=True, gem="#c83228") + _hoof_anklet(58, -126, 18, GOLD, bell=True, gem="#c83228")
    else:
        lf = tube([(-66, -252), (-72, -158), (-66, -84), (-66, -34)], [30, 20, 14, 14])
        rf = tube([(66, -252), (72, -158), (66, -84), (66, -34)], [30, 20, 14, 14])
        hv = hoofp(-66, "#2a1d3a", 17, 36) + hoofp(66, "#2a1d3a", 17, 36)
        fet = _fetlock_tuft(-66, -42, mane, 1, 1.0) + _fetlock_tuft(66, -42, mane, -1, 1.0)
        ank = _hoof_anklet(-66, -58, 19, GOLD, bell=True, gem="#c83228") + _hoof_anklet(66, -58, 19, GOLD, bell=True, gem="#c83228")
    neck = blob([(-54, -330), (-46, -438), (0, -464), (46, -438), (54, -330)])
    head = blob([(-48, -452), (0, -490), (48, -452), (35, -356), (24, -324), (-24, -324), (-35, -356)])
    body, cid = U([torso, lf, rf, neck, head], col, (-118, -496, 118, 0), shade=.20, light=.42)
    det = cl(cid,
        # Sculpted muscular equine pectoral cleft, facial bone planes & forehead blaze
        f'<path d="M-76 -284 Q-32 -236 0 -254 Q32 -236 76 -284 M0 -258 V-176" stroke="{dk}" stroke-width="5.2" opacity=".54"/>'
        f'<path d="M-66 -298 Q-34 -266 -12 -276 M66 -298 Q34 -266 12 -276" stroke="{lt}" stroke-width="7.5" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M0 -458 V-340" stroke="{lt}" stroke-width="11" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M-40 -410 Q-34 -374 -24 -356 M40 -410 Q34 -374 24 -356" stroke="{dk}" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>'
        f'<path d="M-24 -358 Q0 -344 24 -358" stroke="{dk}" stroke-width="3.6" opacity=".44"/>')
    ears = (f'<path d="M-36 -464 L-58 -520 L-14 -478 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-36 -472 L-49 -506 L-24 -480 Z" fill="#e6bfb2" stroke="none"/>'
            f'<path d="M36 -464 L58 -520 L14 -478 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M36 -472 L49 -506 L24 -480 Z" fill="#e6bfb2" stroke="none"/>')
    # Grand royal multi-feather forehead crest plume anchored by jeweled golden-crimson kalgi rosette
    kalgi_petals = "".join(
        f'<circle cx="{15.5 * math.cos(math.radians(a)):.1f}" cy="{-474 + 15.5 * math.sin(math.radians(a)):.1f}" r="4.4" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
        for a in range(0, 360, 45)
    )
    plume = (f'<path d="M-16 -480 Q-36 -542 -12 -564 Q-2 -526 -4 -482 Z" fill="#e87a24" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M16 -480 Q36 -542 12 -564 Q2 -526 4 -482 Z" fill="#e87a24" stroke="{INK}" stroke-width="4"/>'
             f'<path d="M-14 -480 Q0 -558 14 -574 Q22 -524 12 -480 Z" fill="#cc3a24" stroke="{INK}" stroke-width="4.6"/>'
             f'<path d="M-2 -486 Q4 -532 8 -558" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
             f'<path d="M-14 -476 Q-24 -454 -14 -440 Q-4 -456 0 -442 Q8 -458 16 -444 Q22 -458 12 -476 Z" fill="{mane}" stroke="{INK}" stroke-width="3.2"/>'
             + kalgi_petals
             + f'<circle cx="0" cy="-474" r="13.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.4"/>'
             + f'<circle cx="0" cy="-474" r="7.5" fill="#b82428" stroke="{INK}" stroke-width="2.0"/>'
             + f'<circle cx="-2.2" cy="-476.2" r="2.2" fill="#faf2dc" stroke="none"/>')
    # Jeweled royal breastplate collar + layered marigold/rudraksha garland & hanging golden bells
    breast = (f'<path d="M-92 -282 Q0 -212 92 -282" fill="none" stroke="{INK}" stroke-width="17"/>'
              f'<path d="M-92 -282 Q0 -212 92 -282" fill="none" stroke="{cap}" stroke-width="11"/>'
              f'<path d="M-88 -282 Q0 -212 88 -282" fill="none" stroke="{GOLD}" stroke-width="5.2"/>'
              + _sacred_garland([(-80 + i * 20, -262 + 46 * math.sin(i / 8 * math.pi)) for i in range(9)], kind="mixed", bell_sc=0.68, bell_step=2)
              + f'<circle cx="0" cy="-248" r="15" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>'
              + f'<circle cx="0" cy="-248" r="8" fill="{cap}" stroke="{INK}" stroke-width="2"/>'
              + _tbell(0, -222, 0.88))
    # Ornate arched crimson-gold royal bridle straps + chased golden snaffle bit rings + flaring sculpted nostrils
    brid = (f'<path d="M-44 -444 Q0 -422 44 -444" fill="none" stroke="{INK}" stroke-width="12.0" stroke-linecap="round"/>'
            f'<path d="M-44 -444 Q0 -422 44 -444" fill="none" stroke="#8a261e" stroke-width="7.8" stroke-linecap="round"/>'
            f'<path d="M-42 -444 Q0 -422 42 -444" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M-40 -440 Q-36 -394 -28 -354 M40 -440 Q36 -394 28 -354" fill="none" stroke="{INK}" stroke-width="10.2" stroke-linecap="round"/>'
            f'<path d="M-40 -440 Q-36 -394 -28 -354 M40 -440 Q36 -394 28 -354" fill="none" stroke="#8a261e" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M-40 -438 Q-36 -394 -28 -354 M40 -438 Q36 -394 28 -354" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-dasharray="7 5"/>'
            f'<path d="M-28 -356 Q0 -342 28 -356" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="M-28 -356 Q0 -342 28 -356" fill="none" stroke="#8a261e" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="M-26 -356 Q0 -342 26 -356" fill="none" stroke="{GOLD}" stroke-width="3.2"/>'
            f'<circle cx="0" cy="-433" r="8.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/><circle cx="0" cy="-433" r="4.0" fill="#c83228" stroke="none"/>'
            # Chased golden snaffle bit rings cleanly anchored at both mouth corners
            f'<circle cx="-28" cy="-346" r="8.8" fill="none" stroke="{INK}" stroke-width="6.4"/>'
            f'<circle cx="-28" cy="-346" r="8.8" fill="none" stroke="{GOLD}" stroke-width="3.8"/>'
            f'<circle cx="28" cy="-346" r="8.8" fill="none" stroke="{INK}" stroke-width="6.4"/>'
            f'<circle cx="28" cy="-346" r="8.8" fill="none" stroke="{GOLD}" stroke-width="3.8"/>'
            f'<path d="M-34 -340 Q-48 -310 -68 -286 M34 -340 Q48 -310 68 -286" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
            # Flaring sculpted equine nostrils with warm terracotta inner crescent & lip crease
            f'<path d="M-19 -342 Q-12 -350 -6 -340 Q-10 -333 -18 -336 Z" fill="#8e3c36" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M19 -342 Q12 -350 6 -340 Q10 -333 18 -336 Z" fill="#8e3c36" stroke="{INK}" stroke-width="2.4"/>'
            f'<ellipse cx="-12" cy="-340" rx="3.4" ry="2.4" fill="#24121c" stroke="none"/>'
            f'<ellipse cx="12" cy="-340" rx="3.4" ry="2.4" fill="#24121c" stroke="none"/>'
            f'<path d="M-14 -328 Q0 -323 14 -328" fill="none" stroke="{INK}" stroke-width="2.8" opacity=".76" stroke-linecap="round"/>')
    eyes = eye(-31, -422, 9.2, "horse", expr=expr) + eye(31, -422, 9.2, "horse", expr=expr)
    return cap_bg + mn_bg + ears + body + det + hv + fet + ank + breast + brid + plume + eyes, (0, -424)

def ashva(col="#f4ede0", mane="#c8a878", pose="idle", view="side", cap="#b0382a", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("ashva", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Hero Ashva (celestial Uchchaihshravas / royal warhorse stallion): arched muscular neck, flowing layered mane & tail,
    expressive bridled head with flaring nostrils & lifelike eyes, multi-feather forehead crest plume, feathered fetlocks,
    golden hoof-bands, layered marigold/rudraksha garland, and diamond-zari jhul caparison.
    Supports pose=idle|attack|roar|charge and view=front|3/4|side."""
    col = _safe_crayon_hex(col, "#f4ede0")
    mane = _safe_crayon_hex(mane, "#c8a878")
    cap = _safe_crayon_hex(cap, "#b0382a")
    if view == "front":
        return _ashva_front(col=col, mane=mane, pose=pose, cap=cap)
    is_3q = _is_three_quarter(view)
    if pose == "charge":
        return _apply_view_3q(f'<g transform="scale(1.18)">{horse(0, col=col, mane=mane, shade=0.0, pose="reach", cap=cap)}</g>', (0, -332), view)
    if pose in ("attack", "roar"):
        return _apply_view_3q(f'<g transform="translate(0 18) rotate(-24 -120 -60) scale(1.16)">{horse(0, col=col, mane=mane, shade=0.0, pose="lift", cap=cap)}</g>', (-24, -360), view)
    # Idle: noble collected standing celestial warhorse (Uchchaihshravas)
    c = col; dk = mix(c, "#1a1030", .26); lt = "#faf2dc"
    mn_dk = mix(mane, "#4a2c14", .32); mn_hi = mix(mane, "#faf2dc", .48)
    fp_n = [(118, -264), (132, -166), (124, -88), (134, -34)]
    fp_f = [(76, -264), (132, -196), (176, -158), (156, -84)]
    hp_n = [(-132, -274), (-118, -196), (-166, -112), (-154, -34)]
    hp_f = [(-76, -274), (-64, -196), (-106, -112), (-96, -34)]
    def _lim(pts, cc, is_fore=True, fet_col=None, with_ank=True):
        ws = [42, 26, 16.5, 15.5] if is_fore else [50, 29, 16.5, 15.5]
        fx, fy = pts[-1]
        fc = fet_col or mane
        ank_s = _hoof_anklet(fx - 2, fy - 24, 18, GOLD, bell=with_ank, gem="#c83228")
        return (part(tube(pts, ws), cc, (-220, -300, 220, 0), shade=.20, light=.30)
                + _hoof(pts[-2], pts[-1], "#2a1d3a")
                + _fetlock_tuft(fx - 10, fy - 12, fc, 1, 0.92)
                + ank_s)
    far = _lim(fp_f, dk, True, mn_dk, with_ank=False) + _lim(hp_f, dk, False, mn_dk, with_ank=False)
    # Lush multi-layered flowing celestial tail
    tail = (f'<path d="M-162 -316 C-256 -332 -290 -244 -280 -116 Q-252 -152 -236 -108 '
            f'Q-206 -178 -216 -242 Q-192 -276 -156 -286 Z" fill="{mn_dk}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M-162 -314 C-240 -318 -268 -236 -258 -134 Q-234 -162 -220 -132 Q-204 -192 -210 -246 Z" fill="{mane}" stroke="{INK}" stroke-width="5"/>'
            + "".join(f'<path d="M{-172 - i * 16} {-306 + i * 12} Q{-238 - i * 8} {-248 + i * 16} {-252 + i * 6} {-144 + i * 8}" fill="none" stroke="{mn_hi}" stroke-width="3.6" opacity=".82" stroke-linecap="round"/>' for i in range(4)))
    TORSO = blob([(-168, -304), (-156, -366), (-86, -382), (8, -368), (94, -386), (172, -366),
                  (202, -296), (172, -210), (96, -194), (6, -206), (-88, -198), (-154, -228)])
    # Powerfully arched muscular warhorse neck with proud crest
    NECK = blob([(88, -372), (132, -456), (164, -528), (244, -502), (234, -400), (190, -280)])
    HEAD = blob([(162, -522), (208, -562), (268, -526), (332, -454), (338, -426), (306, -408), (254, -426), (218, -458), (178, -476)])
    body, cid = U([TORSO, NECK, HEAD], c, (-180, -566, 344, -188), shade=.22, light=.42)
    det = cl(cid,
        bulge(-112, -284, 86, 84, c) + bulge(122, -292, 78, 82, c)
        + f'<path d="M138 -454 C166 -414 176 -356 160 -296" stroke="{dk}" stroke-width="5.5" opacity=".42"/>'
        # Sculpted equine cheek jowl & nose-bridge ridge
        + f'<path d="M214 -474 Q236 -454 252 -466 M262 -498 L314 -448" stroke="{dk}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
        + f'<path d="M266 -506 L316 -454" stroke="{lt}" stroke-width="5.2" opacity=".76" stroke-linecap="round"/>'
        + _sun_rim("M-144 -356 Q-30 -382 122 -384 C154 -452 174 -520 214 -552", "#faf2dc", 4.8, .84)
        + _crayon_grain([(-124, -306, 24, 14), (-96, -264, 22, 12), (108, -308, 22, 14), (144, -262, 22, 12)], dk, .32, 3.0))
    near = _lim(fp_n, c, True, mane, with_ank=True) + _lim(hp_n, c, False, mane, with_ank=True)
    # Flowing 2-tier layered wind-swept mane cascading down the arched neck + forelock
    mn_back = (f'<path d="M166 -524 C92 -504 54 -416 58 -346 Q82 -384 104 -396 Q70 -336 80 -286 '
               f'Q118 -348 142 -372 Q140 -330 164 -288 Q182 -382 204 -450 Z" fill="{mn_dk}" stroke="{INK}" stroke-width="5.8"/>')
    mn_front = (f'<path d="M170 -522 C110 -498 84 -420 88 -366 Q108 -398 126 -406 Q102 -360 108 -320 '
                f'Q140 -370 156 -388 Q156 -352 174 -318 Q184 -394 202 -452 Z" fill="{mane}" stroke="{INK}" stroke-width="5.2"/>'
                f'<path d="M214 -544 Q246 -548 264 -524 Q244 -528 228 -520 Z" fill="{mane}" stroke="{INK}" stroke-width="3.6"/>'
                + "".join(f'<path d="M{166 - 7 * i} {-514 + 24 * i} Q{116 - 9 * i} {-476 + 24 * i} {90 - 5 * i} {-414 + 22 * i}" fill="none" stroke="{mn_hi}" stroke-width="3.6" opacity=".86" stroke-linecap="round"/>' for i in range(6)))
    mn = mn_back + mn_front
    # Regal multi-feather forehead crest plume anchored by jeweled golden-crimson kalgi rosette
    kalgi_s_petals = "".join(
        f'<circle cx="{220 + 14.5 * math.cos(math.radians(a)):.1f}" cy="{-542 + 14.5 * math.sin(math.radians(a)):.1f}" r="4.0" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
        for a in range(0, 360, 45)
    )
    plume = (f'<path d="M204 -544 Q174 -596 196 -620 Q218 -592 218 -548 Z" fill="#e87a24" stroke="{INK}" stroke-width="4.2"/>'
             f'<path d="M210 -546 Q196 -608 228 -630 Q248 -590 234 -550 Z" fill="#cc3a24" stroke="{INK}" stroke-width="4.8"/>'
             f'<path d="M216 -554 Q216 -590 226 -614" fill="none" stroke="{GOLD}" stroke-width="3.8" stroke-linecap="round"/>'
             + kalgi_s_petals
             + f'<circle cx="220" cy="-542" r="12.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.4"/>'
             + f'<circle cx="220" cy="-542" r="6.8" fill="#b82428" stroke="{INK}" stroke-width="2.0"/>'
             + f'<circle cx="218" cy="-544" r="2.2" fill="#faf2dc" stroke="none"/>')
    ear = part("M194 -530 L208 -578 L230 -532 Z", c, (190, -580, 234, -528), shade=.14)
    # Royal arched bridle straps: crimson-gold browband, arched cheekpiece, cavesson noseband, throatlatch, chased golden bit ring & reins
    brid = (f'<path d="M192 -522 Q238 -496 286 -510" fill="none" stroke="{INK}" stroke-width="12.5" stroke-linecap="round"/>'
            f'<path d="M192 -522 Q238 -496 286 -510" fill="none" stroke="#8a261e" stroke-width="8.2" stroke-linecap="round"/>'
            f'<path d="M194 -522 Q238 -496 284 -510" fill="none" stroke="{GOLD}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M242 -512 Q272 -460 306 -422" fill="none" stroke="{INK}" stroke-width="12.0" stroke-linecap="round"/>'
            f'<path d="M242 -512 Q272 -460 306 -422" fill="none" stroke="#8a261e" stroke-width="8.0" stroke-linecap="round"/>'
            f'<path d="M242 -512 Q272 -460 306 -422" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-dasharray="9 6"/>'
            f'<path d="M198 -512 Q218 -476 244 -448 M274 -468 Q304 -464 322 -436" stroke="{INK}" stroke-width="9.5" fill="none" stroke-linecap="round"/>'
            f'<path d="M198 -512 Q218 -476 244 -448 M274 -468 Q304 -464 322 -436" stroke="#8a261e" stroke-width="6.0" fill="none" stroke-linecap="round"/>'
            f'<path d="M276 -468 Q304 -464 320 -438" stroke="{GOLD}" stroke-width="2.4" fill="none" stroke-dasharray="6 5"/>'
            f'<path d="M306 -422 Q242 -378 156 -356" fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
            f'<path d="M306 -422 Q242 -378 156 -356" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<circle cx="256" cy="-506" r="8.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/><circle cx="256" cy="-506" r="3.8" fill="#c83228" stroke="none"/>'
            f'<circle cx="282" cy="-468" r="5.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
            # Chased golden snaffle bit ring anchored cleanly at mouth corner
            f'<circle cx="306" cy="-422" r="10.5" fill="none" stroke="{INK}" stroke-width="7.2"/>'
            f'<circle cx="306" cy="-422" r="10.5" fill="none" stroke="{GOLD}" stroke-width="4.4"/>'
            f'<path d="M298 -427 A9 9 0 0 1 312 -429" fill="none" stroke="#faf2dc" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>')
    # Flaring sculpted equine nostril with warm rose-terracotta inner crescent & expressive muzzle crease
    nostril = (f'<path d="M310 -436 Q322 -446 332 -434 Q328 -422 314 -428 Z" fill="#8e3c36" stroke="{INK}" stroke-width="3.0"/>'
               f'<ellipse cx="322" cy="-433" rx="5.2" ry="3.4" fill="#24121c" stroke="none"/>'
               f'<path d="M308 -440 Q320 -450 334 -440" fill="none" stroke="{lt}" stroke-width="3.0" opacity=".82" stroke-linecap="round"/>'
               f'<path d="M294 -416 Q314 -412 330 -418" fill="none" stroke="{dk}" stroke-width="4.0" stroke-linecap="round"/>')
    # Ornate crimson-gold diamond-zari jhul caparison + jeweled breaststrap + layered marigold/rudraksha garland & bells
    capar = (_jhul(-88, -380, 92, -244, cap)
             + "".join(_tbell(-72 + i * 36, -238 + 8 * math.sin(i / 4 * math.pi), 0.72) if i % 2 == 1
                       else _tassel(-72 + i * 36, -242 + 8 * math.sin(i / 4 * math.pi), cap, GOLD, 24) for i in range(5))
             + f'<path d="M148 -342 Q200 -282 148 -220" fill="none" stroke="{INK}" stroke-width="15"/>'
             + f'<path d="M148 -342 Q200 -282 148 -220" fill="none" stroke="{GOLD}" stroke-width="9.5"/>'
             + _sacred_garland([(164 + 16 * math.sin(i / 5 * math.pi), -334 + i * 23) for i in range(6)], kind="mixed", bell_sc=0.68, bell_step=2))
    eq_eye = eye(248, -492, 10.6, "horse", expr="noble") + (eye(290, -478, 5.8, "horse", expr="noble") if is_3q else "")
    core = far + tail + body + det + near + mn + ear + brid + nostril + capar + plume + eq_eye
    return _apply_view_3q(core, (0, -374), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)

# ======================================================================= MUSHIKA (GANESHA'S ROYAL MOUSE)
def _mushika_front(pose="idle"):
    """charming royal frontal Mushika: sculpted rose-lined ears with cartilage folds, whiskers, seated crimson-gold zari saddle-blanket, modak pouch, articulated paws holding a golden modak"""
    fur = "#9c8272"; dk = mix(fur, "#1a1030", .28); lt = mix(fur, "#fff4e2", .44); belly = "#efe2cc"; pink = "#e4aeb6"
    # Sculpted ears with outer fur rim, rose pinna, cartilage fold & warm rim highlight
    def _mear(sgn):
        ex = sgn * 88
        return (f'<circle cx="{ex}" cy="-286" r="58" fill="{fur}" stroke="{INK}" stroke-width="6.5"/>'
                f'<path d="M{ex - sgn * 34} -332 A52 52 0 0 {1 if sgn > 0 else 0} {ex + sgn * 48} -282" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".76" stroke-linecap="round"/>'
                f'<circle cx="{ex - sgn * 3}" cy="-284" r="40" fill="{pink}" stroke="none"/>'
                f'<path d="M{ex - sgn * 22} -304 Q{ex + sgn * 10} -288 {ex - sgn * 6} -254" fill="none" stroke="#b67484" stroke-width="3.6" opacity=".76" stroke-linecap="round"/>'
                f'<path d="M{ex - sgn * 28} -272 Q{ex - sgn * 12} -266 {ex - sgn * 16} -250" fill="none" stroke="#9e5e6e" stroke-width="2.8" opacity=".62" stroke-linecap="round"/>')
    ears = _mear(-1) + _mear(1)
    # Visible seated crimson-gold diamond-zari jhul saddle-blanket + plush tufted royal velvet saddle cushion
    velvet_front = (
        f'<path d="M-86 -272 Q0 -312 86 -272 Q96 -248 76 -238 Q0 -256 -76 -238 Q-96 -248 -86 -272 Z" fill="#7c1d30" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-76 -268 Q0 -302 76 -268" fill="none" stroke="#b84a5e" stroke-width="4.2" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M-78 -244 Q0 -260 78 -244" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="-36" cy="-266" r="3.4" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="0" cy="-276" r="3.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="36" cy="-266" r="3.4" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
    )
    sad_peek = _jhul_front_cape(120, -288, -196, "#b82e2e", GOLD, 0.64) + velvet_front
    body, cid = U([blob([(-110, -148), (-90, -238), (0, -264), (90, -238), (110, -148), (94, -32), (0, -14), (-94, -32)]),
                   blob([(-76, -246), (0, -298), (76, -246), (56, -172), (0, -148), (-56, -172)])],
                  fur, (-120, -306, 120, -10), shade=.22, light=.38)
    det = cl(cid,
        f'<ellipse cx="0" cy="-102" rx="64" ry="78" fill="{belly}" stroke="none" opacity=".92"/>'
        + _crayon_grain([(-76, -142, 16, 10), (60, -142, -16, 10), (-64, -84, 14, 10), (50, -84, -14, 10)], dk, .34, 2.6))
    feet = (f'<ellipse cx="-58" cy="-8" rx="35" ry="14" fill="{pink}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-74 -10 v10 M-58 -10 v10 M-42 -10 v10" stroke="#9e5a6a" stroke-width="2.4"/>'
            f'<ellipse cx="58" cy="-8" rx="35" ry="14" fill="{pink}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M42 -10 v10 M58 -10 v10 M74 -10 v10" stroke="#9e5a6a" stroke-width="2.4"/>')
    # Ornate modak pouch slung at Mushika's hip
    pouch = _modak_pouch(88, -110, 0.72)
    modak = (f'<path d="M-28 -88 Q-32 -122 0 -144 Q32 -122 28 -88 Q0 -76 -28 -88 Z" fill="#f2c458" stroke="{INK}" stroke-width="4.5"/>'
             f'<path d="M-12 -130 Q-16 -104 -14 -86 M0 -138 V-84 M12 -130 Q16 -104 14 -86" fill="none" stroke="#c48a24" stroke-width="2.6" opacity=".75"/>')
    paws = (f'<ellipse cx="-32" cy="-104" rx="16" ry="12" fill="{pink}" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="32" cy="-104" rx="16" ry="12" fill="{pink}" stroke="{INK}" stroke-width="4"/>')
    # Sculpted plush cheek whisker pads + follicle dots + rosy nose + alert arched multi-strand whiskers
    pads = (f'<ellipse cx="-18" cy="-169" rx="16" ry="11" fill="{belly}" stroke="{dk}" stroke-width="2.4" opacity=".92"/>'
            f'<ellipse cx="18" cy="-169" rx="16" ry="11" fill="{belly}" stroke="{dk}" stroke-width="2.4" opacity=".92"/>'
            + "".join(f'<circle cx="{wx}" cy="{wy}" r="2.0" fill="{dk}" stroke="none"/>'
                      for wx, wy in ((-24, -172), (-16, -168), (-22, -164), (24, -172), (16, -168), (22, -164))))
    nose = (f'<ellipse cx="0" cy="-178" rx="14" ry="10" fill="#d87a8c" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-4" cy="-181" r="3.0" fill="#faf2dc" stroke="none"/>'
            f'<circle cx="-5" cy="-176" r="2.0" fill="#4a1e2a" stroke="none"/><circle cx="5" cy="-176" r="2.0" fill="#4a1e2a" stroke="none"/>')
    tilak_m = f'<path d="M0 -266 L6 -252 L0 -240 L-6 -252 Z" fill="#c83228" stroke="{INK}" stroke-width="2.0"/><circle cx="0" cy="-252" r="2.4" fill="{GOLD}" stroke="none"/>'
    whisk = (f'<path d="M-22 -175 Q-64 -202 -108 -194 M-22 -170 Q-66 -184 -114 -168 M-20 -165 Q-62 -162 -106 -140 M-18 -160 Q-54 -144 -90 -118 '
             f'M22 -175 Q64 -202 108 -194 M22 -170 Q66 -184 114 -168 M20 -165 Q62 -162 106 -140 M18 -160 Q54 -144 90 -118" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
             f'<path d="M-24 -177 Q-62 -200 -100 -192 M24 -177 Q62 -200 100 -192" fill="none" stroke="#faf2dc" stroke-width="1.5" opacity=".72" stroke-linecap="round"/>')
    collar = (f'<path d="M-62 -162 Q0 -130 62 -162" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              + _sacred_garland([(-54 + i * 18, -156 + 22 * math.sin(i / 6 * math.pi)) for i in range(7)], kind="mixed", bell_sc=0.58, bell_step=2)
              + _tbell(0, -134, 0.76))
    ank_m = _hoof_anklet(-58, -22, 18, GOLD, bell=False, gem="#c83228") + _hoof_anklet(58, -22, 18, GOLD, bell=False, gem="#c83228")
    eyes = eye(-34, -222, 10.2, "deer", expr="noble") + eye(34, -222, 10.2, "deer", expr="noble")
    return sad_peek + ears + body + det + feet + ank_m + collar + pouch + modak + paws + pads + nose + tilak_m + whisk + eyes, (0, -250)

def mushika(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("mushika", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Mushika (Ganesha's royal mouse vahana): velvety warm-taupe coat with cream belly, sculpted rose-lined ears,
    whisker pads & delicate whiskers, seated crimson-gold zari saddle-blanket with hanging bells, embroidered modak pouch, articulated paws & curled tail"""
    if view == "front":
        return _mushika_front(pose=pose)
    is_3q = _is_three_quarter(view)
    fur = "#9c8272"; dk = mix(fur, "#1a1030", .28); lt = mix(fur, "#fff4e2", .46); belly = "#efe2cc"; pink = "#e4aeb6"
    # Gracefully curled pink-taupe tail
    tail = (f'<path d="M-192 -118 C-276 -110 -318 -182 -284 -248 C-262 -288 -210 -276 -218 -236" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M-192 -118 C-276 -110 -318 -182 -284 -248 C-262 -288 -210 -276 -218 -236" fill="none" stroke="{pink}" stroke-width="13" stroke-linecap="round"/>')
    # Far sculpted ear behind head (shifted forward in 3/4 for unmistakable 3/4 silhouette)
    efx = 186 if is_3q else 156
    ear_far = (f'<circle cx="{efx}" cy="-296" r="54" fill="{mix(fur, "#1a1030", .16)}" stroke="{INK}" stroke-width="6"/>'
               f'<circle cx="{efx + 4}" cy="-294" r="36" fill="{mix(pink, "#4a2434", .18)}" stroke="none"/>'
               f'<path d="M{efx - 8} -308 Q{efx + 12} -294 {efx - 2} -272" fill="none" stroke="#8c5464" stroke-width="3.0" opacity=".68"/>')
    # Far feet
    far_ft = (f'<ellipse cx="-82" cy="-10" rx="44" ry="16" fill="{mix(pink, "#2a1828", .22)}" stroke="{INK}" stroke-width="5"/>'
              f'<ellipse cx="{116 if is_3q else 104}" cy="-10" rx="34" ry="14" fill="{mix(pink, "#2a1828", .22)}" stroke="{INK}" stroke-width="5"/>')
    # Plump storybook mouse torso + tapered snout head
    TORSO = blob([(-202, -126), (-184, -220), (-86, -264), (36, -264), (138, -226), (174, -142),
                  (146, -46), (56, -22), (-68, -24), (-166, -46)])
    HEAD = blob([(108, -214), (176, -254), (254, -214), (308, -162), (304, -138), (242, -122), (162, -122), (112, -156)])
    body, cid = U([TORSO, HEAD], fur, (-210, -274, 314, -18), shade=.22, light=.38)
    det = cl(cid,
        f'<path d="M-146 -68 Q0 -106 164 -68 L174 -10 H-180 Z" fill="{belly}" opacity=".90" stroke="none"/>'
        + _sun_rim("M-168 -206 C-112 -258 18 -264 134 -222", "#fff5e4", 4.2, .74)
        + _crayon_grain([(-144, -172, 22, 10), (-110, -140, 22, 10), (-64, -176, 20, 10), (72, -174, 20, 10)], dk, .36, 2.8))
    # Near sculpted rounded ear with inner cartilage folds & sunlit top rim
    ear_near = (_lsh("M116 -272 m-58 0 a58 58 0 1 0 116 0 a58 58 0 1 0 -116 0", 5, 7, .22)
                + f'<circle cx="116" cy="-272" r="58" fill="{fur}" stroke="{INK}" stroke-width="6.5"/>'
                + f'<path d="M74 -310 A52 52 0 0 1 154 -312" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".76" stroke-linecap="round"/>'
                + f'<circle cx="120" cy="-270" r="40" fill="{pink}" stroke="none"/>'
                + f'<path d="M102 -290 Q128 -272 110 -244" fill="none" stroke="#b67484" stroke-width="3.6" opacity=".78" stroke-linecap="round"/>'
                + f'<path d="M96 -268 Q110 -262 104 -248" fill="none" stroke="#9e5e6e" stroke-width="2.8" opacity=".64" stroke-linecap="round"/>')
    # Articulated near feet with toes
    near_ft = (f'<ellipse cx="-126" cy="-8" rx="48" ry="17" fill="{pink}" stroke="{INK}" stroke-width="5.5"/>'
               f'<path d="M-94 -12 h16 M-92 -4 h16" stroke="#9e5a6a" stroke-width="2.8"/>'
               f'<ellipse cx="144" cy="-10" rx="36" ry="15" fill="{pink}" stroke="{INK}" stroke-width="5.5"/>'
               f'<path d="M168 -14 h14 M168 -6 h14" stroke="#9e5a6a" stroke-width="2.8"/>')
    # Ornate seated crimson-gold zari saddle-blanket + plush tufted royal velvet saddle cushion + hanging bells
    velvet_cush = (
        f'<path d="M-98 -260 Q-20 -306 58 -260 Q68 -236 48 -228 Q-20 -244 -88 -228 Q-108 -236 -98 -260 Z" fill="#7c1d30" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-86 -258 Q-20 -296 46 -258" fill="none" stroke="#b84a5e" stroke-width="4.5" opacity=".78" stroke-linecap="round"/>'
        f'<path d="M-64 -264 L-42 -242 L-20 -266 L2 -242 L24 -264" fill="none" stroke="#52101e" stroke-width="2.4" opacity=".68"/>'
        f'<path d="M-90 -234 Q-20 -250 50 -234" fill="none" stroke="{GOLD}" stroke-width="5.6" stroke-linecap="round"/>'
        + "".join(f'<circle cx="{tx}" cy="{ty}" r="3.4" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
                  for tx, ty in ((-56, -254), (-20, -262), (16, -254)))
    )
    sad = (_jhul(-108, -264, 68, -154, "#b82e2e")
           + velvet_cush
           + "".join(_tbell(-90 + i * 38, -148 + 7 * math.sin(i / 4 * math.pi), 0.64) if i % 2 == 1 else _tassel(-90 + i * 38, -152 + 7 * math.sin(i / 4 * math.pi), "#b82e2e", GOLD, 20) for i in range(5)))
    pouch = _modak_pouch(-104, -124, 0.86)
    collar = (f'<path d="M106 -222 Q144 -168 128 -110" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              + _sacred_garland([(114 + 16 * math.sin(i / 4 * math.pi), -210 + i * 24) for i in range(5)], kind="mixed", bell_sc=0.58, bell_step=2)
              + _tbell(132, -104, 0.78))
    ank_ms = _hoof_anklet(-120, -24, 18, GOLD, bell=False, gem="#c83228") + _hoof_anklet(140, -24, 16, GOLD, bell=False, gem="#c83228")
    # Golden modak offered in front of Mushika
    modak = (f'<path d="M232 -6 Q226 -44 260 -68 Q294 -44 288 -6 Q260 6 232 -6 Z" fill="#f2c458" stroke="{INK}" stroke-width="4.5"/>'
             f'<path d="M246 -52 Q242 -26 244 -4 M260 -60 V-2 M274 -52 Q278 -26 276 -4" fill="none" stroke="#c48a24" stroke-width="2.5" opacity=".78"/>')
    # Sculpted cheek whisker pad with follicle dots + sacred tilak + alert arched whiskers + rosy nose with nostril
    pad = (f'<ellipse cx="278" cy="-144" rx="16" ry="11.5" fill="{belly}" stroke="{dk}" stroke-width="2.4" opacity=".92"/>'
           + "".join(f'<circle cx="{wx}" cy="{wy}" r="2.0" fill="{dk}" stroke="none"/>'
                     for wx, wy in ((272, -147), (281, -145), (275, -139))))
    tilak_ms = f'<path d="M246 -224 L254 -212 L246 -202 L238 -212 Z" fill="#c83228" stroke="{INK}" stroke-width="1.8"/><circle cx="246" cy="-212" r="2.2" fill="{GOLD}" stroke="none"/>'
    far_whisk = f'<path d="M304 -154 Q334 -178 358 -176 M306 -148 Q338 -160 362 -154" fill="none" stroke="{INK}" stroke-width="2.8" opacity=".78" stroke-linecap="round"/>' if is_3q else ""
    nose = (f'<ellipse cx="304" cy="-152" rx="14.5" ry="10.5" fill="#d87a8c" stroke="{INK}" stroke-width="4.5"/>'
            f'<circle cx="300" cy="-155" r="3.0" fill="#faf2dc" stroke="none"/>'
            f'<circle cx="307" cy="-150" r="2.2" fill="#4a1e2a" stroke="none"/>')
    whisk = (f'<path d="M284 -148 Q326 -172 360 -166 M284 -142 Q328 -148 362 -134 M280 -136 Q318 -124 348 -102 M276 -131 Q304 -108 326 -88" '
             f'fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
             f'<path d="M284 -150 Q324 -172 354 -166 M284 -144 Q324 -148 354 -136" fill="none" stroke="#faf2dc" stroke-width="1.5" opacity=".72" stroke-linecap="round"/>')
    far_eye = eye(264, -194, 7.8, "deer", expr="noble") if is_3q else ""
    core = tail + ear_far + far_ft + body + det + near_ft + ank_ms + sad + pouch + collar + ear_near + modak + far_whisk + pad + tilak_ms + nose + whisk + far_eye + eye(222, -196, 10.8, "deer", expr="noble")
    if pose in ("charge", "attack"):
        return _apply_view_3q(f'<g transform="rotate(8 0 -120)">{core}</g>', (-18, -258), view)
    if pose == "roar":
        return _apply_view_3q(f'<g transform="rotate(-10 -60 -100)">{core}</g>', (-18, -264), view)
    return _apply_view_3q(core, (-18, -262), view, sx=0.86 if is_3q else 1.0, skew=-4.6 if is_3q else 0.0)

def aruna():
    """Aruna, legless charioteer of Surya: vermilion torso, gold armlets, necklace & sacred thread, jewelled crown, dawn halo"""
    sk, sd = "#e8602a", "#c8481c"
    halo = '<circle cx="0" cy="-190" r="80" fill="#ffd98a" opacity=".42" stroke="none"/><circle cx="0" cy="-190" r="62" fill="none" stroke="#ffcf6b" stroke-width="6" opacity=".9"/>'
    torso = part("M-52 0 Q-70 -70 -52 -138 Q0 -156 52 -138 Q70 -70 52 0 Z", sk, (-70, -156, 70, 0), shade=.22)
    pecs = f'<path d="M-44 -108 Q-22 -88 0 -104 Q22 -88 44 -108" fill="none" stroke="{sd}" stroke-width="5"/><path d="M0 -104 V-40" stroke="{sd}" stroke-width="4" opacity=".6"/>' + "".join(f'<path d="M-18 {-86 + 20 * i} H18" stroke="{sd}" stroke-width="3.5" opacity=".5"/>' for i in range(3))
    thread = '<path d="M-44 -140 Q0 -70 40 -4" fill="none" stroke="#fff4e0" stroke-width="5"/>'
    wrap = part("M-62 -10 Q0 -38 62 -10 Q82 36 40 60 Q0 76 -40 60 Q-82 36 -62 -10 Z", "#e8a21e", (-82, -38, 82, 76), shade=.22) + "".join(f'<path d="M{-52 + i * 26} -4 Q{-58 + i * 26} 30 {-34 + i * 26} 62" fill="none" stroke="#a8721c" stroke-width="4"/>' for i in range(5)) + '<path d="M-66 -6 Q0 -34 66 -6" fill="none" stroke="#c0392b" stroke-width="9"/>'
    sh_l = part("M-66 -138 Q-86 -150 -80 -112 Q-60 -100 -44 -118 Z", sk, (-90, -152, -40, -98), shade=.15)
    arm_b = part(tube([(-48, -126), (-16, -78), (70, -100), (118, -118)], [17, 12, 10, 9]), sd, (-60, -140, 130, -70), shade=.15)
    arm_f = part(tube([(48, -128), (96, -92), (138, -112), (176, -132)], [18, 13, 11, 10]), sk, (40, -146, 190, -80), shade=.15) + f'<path d="M92 -96 q12 -14 22 4" fill="none" stroke="{GOLD}" stroke-width="9"/><path d="M60 -114 q10 -12 22 -2" fill="none" stroke="{GOLD}" stroke-width="9"/>'
    hands = f'<circle cx="176" cy="-132" r="13" fill="{sk}" stroke-width="5"/><circle cx="118" cy="-118" r="12" fill="{sd}" stroke-width="5"/><path d="M118 -118 L176 -132" stroke="#3a6a2a" stroke-width="6"/>'
    neck = part("M-18 -150 L18 -150 L16 -170 L-16 -170 Z", sd, (-20, -172, 20, -148), shade=.1)
    head = part("M-40 -176 Q-48 -244 0 -250 Q48 -244 40 -176 Q22 -150 0 -150 Q-22 -150 -40 -176 Z", sk, (-48, -252, 48, -148), shade=.15)
    cloth_ = '<path d="M-46 -214 Q-40 -270 0 -272 Q40 -270 46 -214 Q22 -236 0 -232 Q-22 -236 -46 -214 Z" fill="#c0392b" stroke-width="6"/><path d="M-42 -222 Q0 -250 42 -222" fill="none" stroke="#f4d880" stroke-width="4"/>'
    crown = f'<path d="M-34 -262 L-28 -300 L-14 -272 L0 -314 L14 -272 L28 -300 L34 -262 Z" fill="{GOLD}" stroke-width="6"/><circle cx="0" cy="-286" r="7" fill="#faf2dc" stroke-width="3"/><circle cx="-24" cy="-276" r="4.5" fill="#2f8f6a" stroke-width="2"/><circle cx="24" cy="-276" r="4.5" fill="#4fa3ff" stroke-width="2"/>'
    ears = f'<circle cx="-44" cy="-186" r="6" fill="{sd}" stroke-width="4"/><circle cx="44" cy="-186" r="6" fill="{sd}" stroke-width="4"/><circle cx="-44" cy="-170" r="7" fill="{GOLD}" stroke-width="3"/><circle cx="44" cy="-170" r="7" fill="{GOLD}" stroke-width="3"/>'
    face = ('<path d="M-30 -200 Q-18 -214 -6 -200 Q-18 -192 -30 -200 Z M6 -200 Q18 -214 30 -200 Q18 -192 6 -200 Z" fill="#faf2dc" stroke-width="4"/>'
            '<circle cx="-17" cy="-201" r="5" fill="#3a1a10" stroke="none"/><circle cx="17" cy="-201" r="5" fill="#3a1a10" stroke="none"/><circle cx="-15" cy="-203" r="1.8" fill="#faf2dc" stroke="none"/><circle cx="19" cy="-203" r="1.8" fill="#faf2dc" stroke="none"/>'
            '<path d="M-34 -214 Q-18 -226 -4 -214 M4 -214 Q18 -226 34 -214" fill="none" stroke-width="6"/><path d="M-2 -196 Q-5 -182 2 -180" fill="none" stroke-width="4"/>'
            '<path d="M-16 -166 Q0 -154 16 -166" fill="none" stroke="#7a1a14" stroke-width="5"/><path d="M-4 -170 Q0 -166 4 -170" fill="none" stroke="#faf2dc" stroke-width="3"/>')
    necklace = f'<path d="M-40 -146 Q0 -108 40 -146" fill="none" stroke="{GOLD}" stroke-width="11"/>' + "".join(f'<circle cx="{-26 + i * 13}" cy="{-120 + abs(i - 4) * -3:.0f}" r="4" fill="#c0392b" stroke-width="2"/>' for i in range(9))
    return halo + torso + pecs + thread + wrap + sh_l + arm_b + necklace + neck + ears + head + cloth_ + crown + face + arm_f + hands

def ratha(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("ratha", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Surya's chariot (seven horses and one twelve-spoked Konark wheel): carved lotus-panel car with cast shadows, Aruna, 7 galloping horses"""
    cols = ["#e8c070", "#c98a4a", "#f2ead6", "#8a5a3a", "#d9a05a", "#9a9aa6", "#6a4a3a"]
    poses = ["reach", "stride", "lift", "reach", "tuck", "stride", "reach"]
    caps = ["#b0382a", "#2e5c8a", "#b0382a", "#7a3a8a", "#2e5c8a", "#b0382a", "#2f8f6a"]
    order = [6, 4, 2, 0, 1, 3, 5]
    team = ""; rein = ""
    for z, k in enumerate(order):
        tx, ty, sc = 258 + z * 54, -300 - (6 - z) * 34 - 8, .55 + z * .022
        team += f'<g transform="translate({tx} {ty + 300}) scale({sc})">{horse(0, cols[k], "#3a2214", .09 * (6 - z) / 6 + (.0 if z > 2 else .1), poses[k], caps[k])}</g>'
        hx, hy = tx + 240 * sc, ty + 300 - 332 * sc
        rein += f'<path d="M{238 + z} {-492 + z * 3} Q{(238 + hx) / 2:.0f} {-440 + z * 6} {hx:.0f} {hy:.0f}" fill="none" stroke="#3a6a2a" stroke-width="4" opacity=".9"/>'
    R = 120; cx, cy = -70, -120
    wheel = (f'<circle cx="{cx + 8}" cy="{cy + 10}" r="{R}" fill="#1a1030" opacity=".24" stroke="none"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#7c4e24" stroke="{INK}" stroke-width="9"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{R - 22}" fill="#c98a4a" stroke="{INK}" stroke-width="6"/>'
             + "".join(f'<path d="M{cx} {cy} L{cx + (R - 22) * math.cos(i * .5236):.0f} {cy + (R - 22) * math.sin(i * .5236):.0f}" stroke="#5a3a1c" stroke-width="8"/><circle cx="{cx + (R - 46) * math.cos(i * .5236 + .26):.0f}" cy="{cy + (R - 46) * math.sin(i * .5236 + .26):.0f}" r="9" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>' for i in range(12))
             + f'<circle cx="{cx}" cy="{cy}" r="{R - 12}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="3 14" stroke-linecap="round"/>'
             + f'<circle cx="{cx}" cy="{cy}" r="32" fill="{GOLD}" stroke="{INK}" stroke-width="6.5"/><circle cx="{cx}" cy="{cy}" r="13" fill="#c0392b" stroke="{INK}" stroke-width="3.5"/>')
    car_d = "M-250 -236 L-250 -380 Q-250 -418 -210 -418 L120 -418 Q170 -418 184 -372 L226 -236 Q226 -204 190 -204 L-212 -204 Q-250 -204 -250 -236 Z"
    car = _lsh(car_d, 8, 10, .24) + part(car_d, "#a83226", (-260, -420, 240, -200), shade=.32, light=.28)
    # Carved temple arch panels along the chariot side
    panels = "".join(
        f'<path d="M{-218 + i * 74} -262 V-360 Q{-188 + i * 74} -384 {-158 + i * 74} -360 V-262 Z" fill="#82221a" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<circle cx="{-188 + i * 74}" cy="-314" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="3"/><circle cx="{-188 + i * 74}" cy="-314" r="6" fill="#e8582a" stroke="none"/>'
        for i in range(5)
    )
    frieze = "".join(f'<path d="M{-224 + i * 48} -226 q24 -46 48 0 z" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/><circle cx="{-200 + i * 48}" cy="-238" r="4.5" fill="#faf2dc" stroke="{INK}" stroke-width="2"/>' for i in range(9))
    trim = f'<path d="M-244 -394 L180 -394" stroke="{GOLD}" stroke-width="11"/><path d="M-248 -252 L222 -252" stroke="{GOLD}" stroke-width="9"/>'
    back = "".join(f'<path d="M{-230 + i * 30} -420 Q{-230 + i * 30 - 20} -500 {-230 + i * 30 + 14} -560 Q{-230 + i * 30 + 44} -500 {-230 + i * 30 + 28} -420 Z" fill="{["#e8a21e", "#f4d880"][i % 2]}" stroke="{INK}" stroke-width="5"/>' for i in range(4)) + f'<path d="M-236 -420 H-96" stroke="{GOLD}" stroke-width="10"/>'
    banner = f'<rect x="140" y="-640" width="9" height="230" fill="#8a5a2c" stroke="{INK}" stroke-width="5"/><path d="M149 -634 Q210 -660 262 -626 L246 -586 Q200 -604 149 -580 Z" fill="#e8a21e" stroke="{INK}" stroke-width="6"/><circle cx="196" cy="-614" r="14" fill="#d9482a" stroke="{INK}" stroke-width="4"/>'
    pole = '<path d="M176 -300 L360 -276" stroke="#5a3a1c" stroke-width="16"/><path d="M180 -318 L360 -300" stroke="#8a5a2c" stroke-width="9"/>'
    ar = f'<g transform="translate(86 -372) scale(.9)">{aruna()}</g>'
    return banner + team + pole + back + ar + car + panels + frieze + trim + wheel + rein, (-30, -420)


# ======================================================================= RAM (MESHA)
def _ram_front(pose="idle"):
    """frontal Agni's ram (Mesha): symmetrical deeply ridged spiral horns, woolly warm-ivory fleece tufts,
    fluffy wool crown, saffron-vermilion saddle cloth with hanging golden bells & neck bell collar"""
    wool, dk = "#f4ead2", "#3a2a24"; sw = mix(wool, "#7a6242", .42)
    # Saffron-vermilion saddle cloth peeking over woolly back with hanging bells
    sad_bg = (f'<path d="M-136 -318 Q-110 -398 0 -414 Q110 -398 136 -318 Q96 -292 0 -296 Q-96 -292 -136 -318 Z" fill="#d84e24" stroke="{INK}" stroke-width="5.2"/>'
              f'<path d="M-126 -322 Q0 -394 126 -322" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              + _tbell(-124, -306, 0.76) + _tbell(124, -306, 0.76))
    # Jointed dark front legs + cloven hooves
    lf = tube([(-66, -242), (-74, -154), (-68, -86), (-70, -40)], [32, 21, 14, 13])
    rf = tube([(66, -242), (74, -154), (68, -86), (70, -40)], [32, 21, 14, 13])
    legs, _ = U([lf, rf], dk, (-110, -250, 110, 0), shade=.16, light=.22)
    hv = hoofp(-70, "#241a20", 15, 40) + hoofp(70, "#241a20", 15, 40)
    # Lush woolly warm-ivory fleece cloud torso
    body, cid = U([scal(0, -278, 138, 108, 14, .24), scal(0, -324, 112, 76, 10, .24)],
                  wool, (-158, -412, 158, -158), shade=.22, light=.36)
    tufts = cl(cid, "".join(
        f'<path d="M{-104 + i * 44 + (r % 2) * 18} {-344 + r * 42} q18 -20 36 0 q-4 18 -18 18" stroke="{sw}" stroke-width="4.0" opacity=".76"/>'
        f'<path d="M{-100 + i * 44 + (r % 2) * 18} {-348 + r * 42} q14 -14 28 0" stroke="#fff8e4" stroke-width="2.6" opacity=".74"/>'
        for r in range(4) for i in range(5)))
    head_y = 20 if pose in ("charge", "attack") else (-8 if pose == "roar" else 0)
    # Deeply ridged symmetrical curling spiral horns framing the ram's head
    def _shorn(sgn):
        p = (f"M{sgn * 28} {-370 + head_y} C{sgn * 84} {-446 + head_y} {sgn * 176} {-418 + head_y} {sgn * 168} {-334 + head_y} "
             f"C{sgn * 162} {-276 + head_y} {sgn * 102} {-272 + head_y} {sgn * 96} {-320 + head_y} "
             f"C{sgn * 94} {-344 + head_y} {sgn * 118} {-348 + head_y} {sgn * 124} {-332 + head_y}")
        ribs = "".join(
            f'<path d="M{sgn * rx} {ry + head_y} l{sgn * dx} {dy}" stroke="#7e6840" stroke-width="3.6" opacity=".86"/>'
            for rx, ry, dx, dy in (
                (54, -402, -8, 18), (82, -422, -4, 20), (114, -424, 4, 20),
                (144, -410, 12, 16), (164, -382, 16, 8), (168, -346, 16, -2),
                (154, -308, 14, -12), (124, -290, 4, -16),
            )
        )
        return (f'<path d="{p}" fill="none" stroke="{INK}" stroke-width="38" stroke-linecap="round"/>'
                f'<path d="{p}" fill="none" stroke="#e4d0a0" stroke-width="26" stroke-linecap="round"/>'
                f'<path d="M{sgn * 38} {-382 + head_y} C{sgn * 88} {-438 + head_y} {sgn * 160} {-412 + head_y} {sgn * 160} {-342 + head_y}" '
                f'fill="none" stroke="#fff4d4" stroke-width="5.5" opacity=".76" stroke-linecap="round"/>'
                + ribs)
    horns = _shorn(-1) + _shorn(1)
    ears = (f'<path d="M-54 {-344 + head_y} Q-104 {-354 + head_y} -108 {-322 + head_y} Q-78 {-308 + head_y} -50 {-324 + head_y} Z" fill="{dk}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M54 {-344 + head_y} Q104 {-354 + head_y} 108 {-322 + head_y} Q78 {-308 + head_y} 50 {-324 + head_y} Z" fill="{dk}" stroke="{INK}" stroke-width="5"/>')
    # Saffron-gold neck collar + marigold/rudraksha garland + hanging golden temple bells + hoof anklets
    collar = (f'<path d="M-92 -260 Q0 -204 92 -260" fill="none" stroke="{INK}" stroke-width="15"/>'
              f'<path d="M-92 -260 Q0 -204 92 -260" fill="none" stroke="#d84e24" stroke-width="9"/>'
              f'<path d="M-88 -260 Q0 -204 88 -260" fill="none" stroke="{GOLD}" stroke-width="4.2"/>'
              + _sacred_garland([(-76 + i * 25.3, -248 + 34 * math.sin(i / 6 * math.pi)) for i in range(7)], kind="mixed")
              + _tbell(-52, -232, 0.78) + _tbell(0, -210, 0.96) + _tbell(52, -232, 0.78)
              + _hoof_anklet(-70, -52, 16, GOLD, bell=True, gem="#d84e24")
              + _hoof_anklet(70, -52, 16, GOLD, bell=True, gem="#d84e24"))
    head_d = blob([(-54, -366 + head_y), (0, -396 + head_y), (54, -366 + head_y), (44, -278 + head_y), (26, -244 + head_y), (-26, -244 + head_y), (-44, -278 + head_y)])
    head, _ = U([head_d], dk, (-62, -404 + head_y, 62, -238 + head_y), shade=.18, light=.34)
    # Fluffy wool crown tuft between horns + warm-ivory tufted goatee beard
    crown_tuft = part(scal(0, -384 + head_y, 44, 24, 7, .28), wool, (-50, -416 + head_y, 50, -352 + head_y), shade=.14, light=.36)
    beard = f'<path d="M-18 {-248 + head_y} Q-22 {-218 + head_y} -8 {-204 + head_y} Q0 {-218 + head_y} 4 {-198 + head_y} Q20 {-218 + head_y} 18 {-248 + head_y} Z" fill="{wool}" stroke="{INK}" stroke-width="4.2"/>'
    muzzle = (f'<ellipse cx="0" cy="{-262 + head_y}" rx="28" ry="18" fill="#6a4a40" stroke="{INK}" stroke-width="5"/>'
              f'<ellipse cx="-10" cy="{-264 + head_y}" rx="4.2" ry="3.2" fill="#221820" stroke="none"/>'
              f'<ellipse cx="10" cy="{-264 + head_y}" rx="4.2" ry="3.2" fill="#221820" stroke="none"/>')
    eyes = eye(-28, -326 + head_y, 8.8, "ram") + eye(28, -326 + head_y, 8.8, "ram")
    return sad_bg + legs + hv + body + tufts + collar + ears + horns + head + crown_tuft + beard + muzzle + eyes, (0, -396)

def ram(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("ram", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Agni's ram (Mesha): deeply ridged spiral horns (far + near), woolly warm-ivory fleece tufts,
    sculpted goatee beard, saffron-vermilion zari saddle cloth with hanging golden temple bells across front, 3/4, and side."""
    if view == "front":
        return _ram_front(pose=pose)
    is_3q = _is_three_quarter(view)
    wool, dk = "#f4ead2", "#3a2a24"; sw = mix(wool, "#7a6242", .42)
    farL, _ = U([tube([(82, -250), (96, -172), (82, -104), (88, -40)], [28, 19, 13, 12]),
                 tube([(-110, -250), (-148, -172), (-118, -102), (-124, -40)], [36, 22, 13, 12])],
                mix(dk, "#faf2dc", .14), (-200, -250, 120, 0), shade=.14, light=.12)
    fh = hoofp(88, "#221820", 14, 40) + hoofp(-124, "#221820", 14, 40)
    nearL, _ = U([tube([(150, -250), (166, -172), (150, -104), (158, -40)], [32, 21, 14, 13]),
                  tube([(-170, -250), (-212, -172), (-178, -102), (-184, -40)], [42, 25, 14, 13])],
                 dk, (-230, -250, 190, 0), shade=.16, light=.22)
    nh = hoofp(158, "#221820", 15, 40) + hoofp(-184, "#221820", 15, 40)

    body, cid = U([scal(0, -290, 244, 104, 16, .26), scal(-170, -290, 104, 102, 9, .26),
                   scal(160, -300, 104, 102, 9, .26), scal(210, -302, 64, 72, 7, .26)],
                  wool, (-256, -406, 276, -186), shade=.22, light=.36)
    tufts = cl(cid, "".join(
        f'<path d="M{-204 + i * 50} {-312 + 44 * r + 10 * (i % 2)} q22 -24 44 0 q-4 20 -22 20" stroke="{sw}" stroke-width="4.2" opacity=".76"/>'
        f'<path d="M{-198 + i * 50} {-316 + 44 * r + 10 * (i % 2)} q16 -16 32 0" stroke="#fff8e4" stroke-width="2.6" opacity=".74"/>'
        for i in range(9) for r in range(2)))

    # Far deeply ridged spiral horn
    horn_far = (f'<path d="M254 -356 C232 -424 280 -472 328 -448 C354 -432 344 -390 314 -388" fill="none" stroke="{INK}" stroke-width="32" stroke-linecap="round"/>'
                f'<path d="M254 -356 C232 -424 280 -472 328 -448 C354 -432 344 -390 314 -388" fill="none" stroke="#b8a478" stroke-width="21" stroke-linecap="round"/>'
                + "".join(f'<path d="M{x} {y} l{dx} {dy}" stroke="#78643e" stroke-width="3.0" opacity=".78"/>'
                          for x, y, dx, dy in ((248, -396, 16, 4), (264, -432, 12, 12), (296, -452, 2, 16), (326, -444, -10, 12))))
    head_d = blob([(196, -352), (252, -374), (304, -330), (316, -276), (292, -240), (250, -236), (214, -262), (196, -300)])
    head, _ = U([head_d], dk, (190, -382, 322, -230), shade=.18, light=.34)
    crown_tuft = part(scal(244, -372, 34, 20, 6, .26), wool, (206, -398, 282, -346), shade=.14, light=.36)
    muzzle = '<ellipse cx="298" cy="-262" rx="23" ry="18" fill="#6a4a40" stroke-width="5"/><circle cx="304" cy="-266" r="3.6" fill="#221820" stroke="none"/>'
    # Near deeply ridged spiral horn with dense carved ribs & bone-ivory highlight
    horn = (f'<path d="M222 -346 C164 -404 194 -480 266 -474 C320 -462 324 -394 280 -382 C252 -378 244 -412 264 -422" fill="none" stroke="{INK}" stroke-width="44" stroke-linecap="round"/>'
            f'<path d="M222 -346 C164 -404 194 -480 266 -474 C320 -462 324 -394 280 -382 C252 -378 244 -412 264 -422" fill="none" stroke="#e6d2a2" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M214 -368 C178 -414 204 -466 262 -466" fill="none" stroke="#fff6d8" stroke-width="6.5" opacity=".78" stroke-linecap="round"/>'
            + "".join(f'<path d="M{x} {y} l{dx} {dy}" stroke="#846c40" stroke-width="4.0" opacity=".88"/>'
                      for x, y, dx, dy in (
                          (198, -384, 20, 10), (186, -412, 22, 4), (192, -442, 20, -6),
                          (214, -464, 14, -14), (246, -474, 4, -18), (278, -470, -6, -16),
                          (302, -450, -14, -10), (312, -420, -16, -2), (300, -392, -12, 10),
                      )))
    ear = f'<path d="M206 -322 Q166 -336 160 -306 Q184 -292 212 -302 Z" fill="{dk}" stroke="{INK}" stroke-width="5.5"/><path d="M200 -320 Q176 -324 172 -308" stroke="#c88a8a" stroke-width="4" fill="none"/>'
    beard = f'<path d="M288 -246 Q308 -220 294 -196 Q284 -208 280 -192 Q268 -216 268 -244 Z" fill="{wool}" stroke="{INK}" stroke-width="4.5"/>'
    # Saffron-gold neck collar + marigold/rudraksha garland + hanging golden temple bells + hoof anklets
    bell = (f'<path d="M188 -278 Q218 -238 248 -244" fill="none" stroke="{INK}" stroke-width="14"/>'
            f'<path d="M188 -278 Q218 -238 248 -244" fill="none" stroke="#d84e24" stroke-width="8"/>'
            f'<path d="M190 -276 Q218 -238 246 -244" fill="none" stroke="{GOLD}" stroke-width="3.6"/>'
            + _sacred_garland([(188 + i * 12, -276 + 26 * math.sin(i / 5 * math.pi) + i * 5) for i in range(6)], kind="mixed")
            + _tbell(226, -240, 0.88) + _tbell(202, -256, 0.72)
            + _hoof_anklet(158, -52, 16, GOLD, bell=True, gem="#d84e24")
            + _hoof_anklet(-184, -52, 16, GOLD, bell=True, gem="#d84e24"))
    tail = f'<path d="M-236 -320 Q-274 -310 -266 -268 Q-244 -278 -226 -282 Z" fill="{wool}" stroke="{INK}" stroke-width="6"/>'
    # Saffron-vermilion zari saddle cloth with hanging golden temple bells
    saddle = (_jhul(-96, -394, 92, -264, "#d84e24")
              + "".join(_tbell(-80 + i * 32, -256 + 7 * math.sin(i / 5 * math.pi), 0.74) if i % 2 == 1
                        else _tassel(-80 + i * 32, -260 + 7 * math.sin(i / 5 * math.pi), "#d84e24", GOLD, 22) for i in range(6)))
    if pose in ("charge", "attack"):
        head_grp = f'<g transform="rotate(14 218 -310)">{horn_far}{_lsh(head_d, 6, 8, .22)}{head}{crown_tuft}{muzzle}{beard}{horn}{ear}{eye(264, -312, 9.5, "ram")}</g>'
        core = farL + fh + tail + nearL + nh + body + tufts + saddle + bell + head_grp
        return _apply_view_3q(f'<g transform="translate(0 6) rotate(4 -160 0)">{core}</g>', (-10, -382), view)
    core = farL + fh + tail + nearL + nh + body + tufts + saddle + horn_far + _lsh(head_d, 6, 8, .22) + head + crown_tuft + bell + muzzle + beard + horn + ear + eye(264, -312, 9.5, "ram")
    return _apply_view_3q(core, (-10, -385), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)


# ======================================================================= VARAHA (SACRED BOAR)
def _varaha_front(pose="idle"):
    """frontal sacred Varaha boar: sculpted porcine snout disc, twin upward-curving ivory tusks,
    spiked bristled mane crest, hammered warm-gold breastplate & crimson-gold zari jhul"""
    col = "#544038"; dk = mix(col, "#1a1030", .34); lt = "#8e7262"
    bristle = "#382620"; br_hi = "#b8884c"
    # Crimson-gold jhul peeking behind massive shoulders
    jh_bg = (f'<path d="M-150 -318 Q-122 -404 0 -420 Q122 -404 150 -318 Q106 -292 0 -298 Q-106 -292 -150 -318 Z" fill="#b42c26" stroke="{INK}" stroke-width="5.2"/>'
             f'<path d="M-140 -322 Q0 -398 140 -322" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
             + _tbell(-136, -304, 0.74) + _tbell(136, -304, 0.74))
    # Spiked bristled dorsal mane ridge crowning the shoulders & forehead
    mane_pts = "M-62 -384 L-48 -446 L-30 -424 L-16 -474 L0 -442 L16 -474 L30 -424 L48 -446 L62 -384 Z"
    mane_crest = (part(mane_pts, bristle, (-68, -480, 68, -380), shade=.22, light=.24)
                  + f'<path d="M-44 -434 L-34 -404 M-14 -458 L-8 -414 M14 -458 L8 -414 M44 -434 L34 -404" stroke="{br_hi}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>')
    ears = (f'<path d="M-64 -384 Q-118 -424 -120 -374 Q-94 -348 -60 -362 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-72 -380 Q-104 -404 -106 -374 Q-88 -360 -68 -368 Z" fill="#a87a70" stroke="none"/>'
            f'<path d="M64 -384 Q118 -424 120 -374 Q94 -348 60 -362 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M72 -380 Q104 -404 106 -374 Q88 -360 68 -368 Z" fill="#a87a70" stroke="none"/>')
    # Powerful barrel torso & sturdy muscular boar legs
    torso = blob([(-148, -306), (-116, -378), (0, -396), (116, -378), (148, -306), (144, -186), (96, -134), (0, -120), (-96, -134), (-144, -186)])
    lf = tube([(-84, -242), (-92, -152), (-86, -84), (-86, -40)], [42, 28, 19, 17])
    rf = tube([(84, -242), (92, -152), (86, -84), (86, -40)], [42, 28, 19, 17])
    head_y = 22 if pose in ("charge", "attack") else (-10 if pose == "roar" else 0)
    head = blob([(-76, -378 + head_y), (0, -412 + head_y), (76, -378 + head_y), (72, -282 + head_y), (44, -238 + head_y), (-44, -238 + head_y), (-72, -282 + head_y)])
    body, cid = U([torso, lf, rf, head], col, (-160, -420, 160, 0), shade=.26, light=.34)
    det = cl(cid,
        f'<path d="M-104 -268 Q-44 -226 0 -244 Q44 -226 104 -268" stroke="{dk}" stroke-width="5.5" opacity=".58"/>'
        f'<path d="M-92 -284 Q-44 -256 -12 -268 M92 -284 Q44 -256 12 -268" stroke="{lt}" stroke-width="6.5" opacity=".46" stroke-linecap="round"/>'
        + _crayon_grain([(-108, -220, 24, 10), (84, -220, 24, 10), (-82, -172, 22, 10), (62, -172, 22, 10)], dk, .36, 3.0))
    hv = hoofp(-86, "#281e1c", 19, 42) + hoofp(86, "#281e1c", 19, 42)
    ank = _hoof_anklet(-86, -54, 21, GOLD, bell=True, gem="#b82824") + _hoof_anklet(86, -54, 21, GOLD, bell=True, gem="#b82824")
    # Sculpted warm-gold royal breastplate (kavacha) strapped across broad chest
    bp_d = "M-112 -274 Q-56 -248 0 -258 Q56 -248 112 -274 L94 -188 Q0 -152 -94 -188 Z"
    breastplate = (_lsh(bp_d, 5, 8, .26)
                   + part(bp_d, "#e6ac2e", (-118, -280, 118, -148), shade=.24, light=.40)
                   + f'<path d="M-112 -274 L-126 -324 M112 -274 L126 -324" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/>'
                   + f'<path d="M-92 -254 Q0 -232 92 -254 M-82 -196 Q0 -166 82 -196" fill="none" stroke="#fff2bc" stroke-width="3.6" opacity=".82"/>'
                   + f'<circle cx="0" cy="-214" r="22" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
                   + f'<circle cx="0" cy="-214" r="11" fill="#b82824" stroke="{INK}" stroke-width="2.4"/>'
                   + f'<circle cx="-3" cy="-217" r="3.4" fill="#fff6d8" stroke="none"/>'
                   + _tbell(-58, -182, 0.78) + _tbell(0, -166, 0.90) + _tbell(58, -182, 0.78))
    # Sculpted porcine snout disc with nostrils & snout bridge creases
    snout = (f'<path d="M-28 {-302 + head_y} Q0 {-316 + head_y} 28 {-302 + head_y} M-24 {-290 + head_y} Q0 {-302 + head_y} 24 {-290 + head_y}" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".68"/>'
             f'<ellipse cx="0" cy="{-262 + head_y}" rx="42" ry="28" fill="#a8766c" stroke="{INK}" stroke-width="6"/>'
             f'<ellipse cx="0" cy="{-264 + head_y}" rx="34" ry="20" fill="#c28e82" stroke="none" opacity=".72"/>'
             f'<path d="M-24 {-276 + head_y} Q0 {-286 + head_y} 24 {-276 + head_y}" fill="none" stroke="#ebd0c4" stroke-width="3.8" opacity=".82"/>'
             f'<ellipse cx="-14" cy="{-262 + head_y}" rx="7.5" ry="10.5" fill="#2c1c1e" stroke="{INK}" stroke-width="2.2"/>'
             f'<ellipse cx="14" cy="{-262 + head_y}" rx="7.5" ry="10.5" fill="#2c1c1e" stroke="{INK}" stroke-width="2.2"/>')
    # Twin powerful upward-curving ivory tusks emerging cleanly from jaw cheeks (zero floating!)
    def _vtusk(sgn):
        td = (f"M{sgn * 34} {-248 + head_y} C{sgn * 84} {-246 + head_y} {sgn * 114} {-292 + head_y} {sgn * 102} {-344 + head_y} "
              f"C{sgn * 88} {-302 + head_y} {sgn * 66} {-276 + head_y} {sgn * 32} {-270 + head_y} Z")
        return (part(td, "#f6ebd2", (-120, -352 + head_y, 120, -236 + head_y), shade=.22, light=.40)
                + f'<path d="M{sgn * 46} {-254 + head_y} C{sgn * 82} {-262 + head_y} {sgn * 100} {-294 + head_y} {sgn * 98} {-332 + head_y}" fill="none" stroke="#fff9e8" stroke-width="3.6" opacity=".86" stroke-linecap="round"/>'
                + f'<path d="M{sgn * 36} {-252 + head_y} Q{sgn * 48} {-260 + head_y} {sgn * 38} {-270 + head_y}" fill="none" stroke="{GOLD}" stroke-width="5.5"/>')
    tusks = _vtusk(-1) + _vtusk(1)
    tilak = f'<path d="M-10 {-388 + head_y} L0 {-358 + head_y} L10 {-388 + head_y}" fill="none" stroke="#fff6d8" stroke-width="4.2" stroke-linecap="round"/><path d="M0 {-386 + head_y} V{-362 + head_y}" stroke="#d84228" stroke-width="4" stroke-linecap="round"/>'
    eyes = eye(-38, -334 + head_y, 9.2, "boar") + eye(38, -334 + head_y, 9.2, "boar")
    return jh_bg + mane_crest + ears + body + det + hv + ank + breastplate + snout + tusks + tilak + eyes, (0, -406)

def varaha(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("varaha", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Sacred Varaha boar: sculpted wedge snout & upturned nose disc, curved ivory tusks, bristled dorsal mane ridge,
    hammered warm-gold breastplate, crimson-gold zari jhul with hanging bells across front, 3/4, and side views."""
    if view == "front":
        return _varaha_front(pose=pose)
    is_3q = _is_three_quarter(view)
    col = "#544038"; dk = mix(col, "#1a1030", .34); lt = "#8e7262"
    bristle = "#382620"; br_hi = "#b8884c"
    # Sturdy muscular boar legs (far + near) with cloven hooves
    far_fl = tube([(82, -264), (96, -184), (82, -112), (88, -40)], [38, 25, 17, 15])
    far_hl = tube([(-108, -280), (-92, -200), (-128, -120), (-120, -40)], [46, 30, 17, 15])
    near_fl = tube([(148, -274), (164, -188), (150, -112), (156, -40)], [44, 28, 19, 16])
    near_hl = tube([(-176, -288), (-158, -204), (-198, -120), (-190, -40)], [52, 34, 19, 16])
    far, _ = U([far_fl, far_hl], mix(col, "#1a1030", .24), (-230, -300, 140, 0), shade=.14, light=.12)
    # Compact muscular boar body with high arched shoulders & long wedge snout
    TORSO = blob([(-236, -274), (-224, -342), (-148, -366), (-42, -372), (54, -404), (144, -412),
                  (216, -378), (244, -308), (232, -220), (186, -166), (112, -158), (24, -182),
                  (-84, -186), (-166, -172), (-226, -206)])
    HEAD = blob([(194, -396), (254, -408), (318, -368), (378, -312), (382, -266), (344, -242),
                 (284, -242), (232, -254), (196, -298)])
    near, cid = U([TORSO, HEAD, near_fl, near_hl], col, (-248, -424, 392, 0), shade=.26, light=.36)
    hv = "".join(hoofp(x, "#281e1c", 17, 42) for x in (88, -120, 156, -190))
    det = cl(cid,
        bulge(-154, -266, 78, 72, col) + bulge(134, -296, 86, 86, col)
        + f'<path d="M294 -352 Q314 -334 308 -314 M316 -336 Q336 -318 330 -298" stroke="{dk}" stroke-width="4.2" opacity=".62"/>'
        + _sun_rim("M-214 -336 C-136 -368 -20 -372 136 -406 C192 -404 252 -402 316 -364", "#c8a892", 4.2, .56)
        + _crayon_grain([(-184, -290, 26, 12), (-148, -248, 24, 10), (116, -304, 26, 14), (154, -256, 22, 12)], dk, .38, 3.0))
    # Fierce bristled dorsal mane ridge running from crown across high shoulders
    mane_d = ("M-96 -366 L-64 -404 L-40 -378 L-10 -424 L18 -396 L52 -448 L80 -416 L116 -466 L144 -428 "
              "L180 -468 L206 -424 L240 -448 L256 -402 L202 -384 L124 -398 L24 -368 Z")
    mane = (_lsh(mane_d, 5, 7, .24)
            + part(mane_d, bristle, (-104, -476, 264, -360), shade=.24, light=.24)
            + "".join(f'<path d="M{x} {y} l-16 28" stroke="{br_hi}" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
                      for x, y in ((232, -438), (182, -456), (120, -454), (56, -438), (-6, -416))))
    # Sculpted upturned boar snout disc
    snout = (f'<ellipse cx="378" cy="-286" rx="18" ry="26" fill="#a8766c" stroke="{INK}" stroke-width="6" transform="rotate(-12 378 -286)"/>'
             f'<ellipse cx="382" cy="-286" rx="10" ry="18" fill="#c49084" stroke="none" transform="rotate(-12 382 -286)"/>'
             f'<ellipse cx="381" cy="-292" rx="4.2" ry="6.5" fill="#2c1c1e" stroke="none"/>'
             f'<ellipse cx="377" cy="-276" rx="4.0" ry="6.0" fill="#2c1c1e" stroke="none"/>')
    # Far + near curved ivory tusks anchored cleanly in the jaw
    tusk_far = part("M332 -258 C368 -264 402 -298 408 -342 C386 -312 362 -288 328 -276 Z", "#ddd0b4", (324, -348, 414, -252), shade=.24, light=.22)
    tusk_near = (_lsh("M296 -250 C342 -252 382 -296 386 -356 C358 -314 334 -286 292 -274 Z", 5, 7, .24)
                 + part("M296 -250 C342 -252 382 -296 386 -356 C358 -314 334 -286 292 -274 Z", "#f6ebd2", (288, -362, 394, -244), shade=.22, light=.42)
                 + '<path d="M308 -258 C346 -266 372 -298 378 -342" fill="none" stroke="#fff9e8" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
                 + f'<path d="M294 -252 Q308 -262 296 -274" fill="none" stroke="{GOLD}" stroke-width="6"/>')
    ear_d = "M228 -382 Q196 -424 188 -378 Q210 -362 232 -368 Z"
    ear = _lsh(ear_d, 4, 6, .22) + f'<path d="{ear_d}" fill="{col}" stroke="{INK}" stroke-width="5.8"/><path d="M222 -378 Q202 -404 198 -378 Q212 -370 224 -372 Z" fill="#a87a70" stroke="none"/>'
    # Curled tufted boar tail
    tail = (f'<path d="M-230 -296 C-288 -318 -304 -264 -274 -248 C-256 -240 -254 -272 -272 -272" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-230 -296 C-288 -318 -304 -264 -274 -248 C-256 -240 -254 -272 -272 -272" fill="none" stroke="{col}" stroke-width="8.5" stroke-linecap="round"/>'
            + part("M-274 -252 Q-298 -228 -278 -206 Q-258 -226 -266 -252 Z", bristle, (-300, -256, -256, -204)))
    # Hammered warm-gold royal breastplate (kavacha) wrapping muscular chest & shoulder
    bp_d = "M128 -358 Q196 -344 244 -296 C254 -244 234 -188 186 -166 Q152 -224 128 -358 Z"
    breastplate = (_lsh(bp_d, 6, 8, .26)
                   + part(bp_d, "#e6ac2e", (122, -364, 256, -160), shade=.24, light=.40)
                   + f'<path d="M138 -342 Q194 -326 232 -284 M154 -268 Q198 -248 228 -216" fill="none" stroke="#fff2bc" stroke-width="3.8" opacity=".82"/>'
                   + f'<circle cx="196" cy="-258" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>'
                   + f'<circle cx="196" cy="-258" r="9" fill="#b82824" stroke="{INK}" stroke-width="2.2"/>'
                   + _tbell(226, -196, 0.88) + _tbell(192, -172, 0.96))
    saddle = (_jhul(-96, -378, 96, -240, "#b42c26")
              + "".join(_tbell(-80 + i * 32, -232 + 7 * math.sin(i / 5 * math.pi), 0.74) if i % 2 == 1
                        else _tassel(-80 + i * 32, -236 + 7 * math.sin(i / 5 * math.pi), "#b42c26", GOLD, 24) for i in range(6)))
    ank = (_hoof_anklet(88, -52, 17, GOLD, bell=False, gem="#b82824")
           + _hoof_anklet(-120, -52, 17, GOLD, bell=False, gem="#b82824")
           + _hoof_anklet(156, -54, 20, GOLD, bell=True, gem="#b82824")
           + _hoof_anklet(-190, -54, 20, GOLD, bell=True, gem="#b82824"))
    if pose in ("charge", "attack"):
        head_grp = f'<g transform="rotate(12 224 -310)">{tusk_far}{snout}{tusk_near}{ear}{eye(286, -338, 10.5, "boar")}</g>'
        core = far + tail + mane + near + det + hv + ank + saddle + breastplate + head_grp
        return _apply_view_3q(f'<g transform="translate(0 6) rotate(4 -170 0)">{core}</g>', (0, -378), view)
    core = far + tail + tusk_far + mane + near + det + hv + ank + saddle + breastplate + snout + tusk_near + ear + eye(286, -338, 10.5, "boar")
    return _apply_view_3q(core, (0, -380), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)


# ======================================================================= KURMA (SACRED COSMIC TORTOISE)
def _hex_scute(cx, cy, rx, ry, col, rim_col="#fff2be"):
    """domed hexagonal carapace scute plate with concentric growth-ring bevel and sunlit upper rim"""
    pts = [(cx + rx * math.cos(math.radians(60 * i)), cy + ry * math.sin(math.radians(60 * i))) for i in range(6)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    ipts = [(cx + rx * .64 * math.cos(math.radians(60 * i)), cy + ry * .64 * math.sin(math.radians(60 * i))) for i in range(6)]
    id_ = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in ipts) + " Z"
    hi = f"M{pts[3][0]:.1f} {pts[3][1]:.1f} L{pts[4][0]:.1f} {pts[4][1]:.1f} L{pts[5][0]:.1f} {pts[5][1]:.1f}"
    dk = mix(col, "#241812", .38)
    lt = mix(col, "#faf2dc", .30)
    return (f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="{id_}" fill="{lt}" stroke="{dk}" stroke-width="2.4" opacity=".82"/>'
            f'<path d="{hi}" fill="none" stroke="{rim_col}" stroke-width="3.0" opacity=".74" stroke-linecap="round"/>')

def _lotus_rim_band(x0, x1, y, n=11, h=30, arch=14):
    """ornate lotus-carved golden carapace rim (padma-pitha border) with sculpted petals & gem studs"""
    mx = (x0 + x1) / 2; w = x1 - x0
    o = f'<path d="M{x0 - 8} {y - 8} Q{mx:.0f} {y - 8 + arch} {x1 + 8} {y - 8} L{x1 + 12} {y + h - 6} Q{mx:.0f} {y + h + arch} {x0 - 12} {y + h - 6} Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/>'
    step = w / max(1, n)
    for i in range(n):
        px = x0 + (i + 0.5) * step
        dy = arch * math.sin((i + 0.5) / n * math.pi)
        pw = step * 0.48
        pcol = "#f4c848" if i % 2 == 0 else "#e29e2c"
        o += (f'<path d="M{px - pw:.1f} {y + dy - 4:.1f} Q{px:.1f} {y + dy + h + 4:.1f} {px + pw:.1f} {y + dy - 4:.1f} Q{px:.1f} {y + dy - 14:.1f} {px - pw:.1f} {y + dy - 4:.1f} Z" '
              f'fill="{pcol}" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M{px - pw * .5:.1f} {y + dy - 2:.1f} Q{px:.1f} {y + dy + h * .55:.1f} {px + pw * .5:.1f} {y + dy - 2:.1f}" fill="none" stroke="#fff4c4" stroke-width="2.0" opacity=".82"/>')
        if i % 2 == 0:
            jcol = ["#b82824", "#487c54", "#d86424"][(i // 2) % 3]
            o += f'<circle cx="{px:.1f}" cy="{y + dy + 6:.1f}" r="4.0" fill="{jcol}" stroke="{INK}" stroke-width="1.6"/>'
    o += f'<path d="M{x0 - 6} {y - 8} Q{mx:.0f} {y - 8 + arch} {x1 + 6} {y - 8}" fill="none" stroke="#fff4c4" stroke-width="3.6" opacity=".86"/>'
    return o

def _kurma_front(pose="idle"):
    """frontal sacred Kurma cosmic tortoise: high-domed hexagonal warm-amber & warm-sage-jade carapace,
    ornate lotus-carved golden rim, wise scaly tortoise head with Vaishnava tilak, sturdy clawed legs"""
    skin = "#6e8458"; skin_dk = mix(skin, "#1a1030", .32); skin_lt = "#a8bc8e"
    amber = "#d6942e"; amber_hi = "#e8ae42"; jade = "#4e7c58"; jade_hi = "#64946c"
    # Four sturdy clawed elephantine legs grounded at y=0
    def _kleg(x, far=False):
        c = skin_dk if far else skin
        ld = tube([(x, -138), (x + (8 if x > 0 else -8), -78), (x + (12 if x > 0 else -12), -26)], [42, 34, 30])
        s, _ = U([ld], c, (x - 56, -148, x + 56, 0), shade=.22, light=.30)
        fx = x + (12 if x > 0 else -12)
        claws = "".join(f'<path d="M{fx + dx} -22 Q{fx + dx} -2 {fx + dx + (3 if dx >= 0 else -3)} 0 Q{fx + dx + 8} -8 {fx + dx + 6} -22 Z" fill="#efe2c2" stroke="{INK}" stroke-width="3"/>' for dx in (-20, -4, 12))
        ank = f'<path d="M{fx - 30} -44 Q{fx} -34 {fx + 30} -44" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/>'
        return s + claws + ank
    legs = _kleg(-156, True) + _kleg(156, True) + _kleg(-118, False) + _kleg(118, False)
    # High-domed sacred carapace silhouette
    dome_d = "M-208 -134 C-212 -282 -124 -384 0 -388 C124 -384 212 -282 208 -134 Q0 -114 -208 -134 Z"
    dome, dcid = U([dome_d], "#5c7c56", (-216, -396, 216, -110), shade=.24, light=.34)
    # Interlocking hexagonal warm-amber & warm-sage-jade scutes clipped cleanly inside the dome
    scutes_inner = (
        _hex_scute(0, -342, 56, 36, amber_hi)
        + _hex_scute(-92, -304, 52, 34, jade_hi) + _hex_scute(92, -304, 52, 34, jade_hi)
        + _hex_scute(0, -264, 62, 40, jade)
        + _hex_scute(-108, -226, 56, 36, amber) + _hex_scute(108, -226, 56, 36, amber)
        + _hex_scute(-182, -214, 44, 32, jade_hi) + _hex_scute(182, -214, 44, 32, jade_hi)
        + _hex_scute(0, -184, 64, 38, amber_hi)
        + _hex_scute(-110, -156, 56, 32, jade) + _hex_scute(110, -156, 56, 32, jade)
        + _sun_rim("M-178 -244 C-140 -344 -60 -382 40 -380", "#fff4c8", 4.5, .74)
    )
    scutes = cl(dcid, scutes_inner)
    # Lotus-carved golden rim encircling lower carapace edge
    rim = _lotus_rim_band(-210, 210, -138, n=11, h=30, arch=14)
    # Cushioned royal lotus seat bolster on dome apex
    seat_pad = (f'<ellipse cx="0" cy="-384" rx="74" ry="18" fill="#b82c26" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M-64 -384 Q0 -368 64 -384" fill="none" stroke="{GOLD}" stroke-width="6.5"/>')
    # Wise sculpted tortoise head & scaly neck emerging front-center
    head_y = 14 if pose in ("charge", "attack") else (-10 if pose == "roar" else 0)
    neck_d = blob([(-44, -154), (44, -154), (50, -210 + head_y), (-50, -210 + head_y)])
    head_d = blob([(-58, -226 + head_y), (0, -258 + head_y), (58, -226 + head_y), (52, -166 + head_y), (0, -144 + head_y), (-52, -166 + head_y)])
    hd, hcid = U([neck_d, head_d], skin, (-66, -264 + head_y, 66, -138), shade=.20, light=.38)
    hd_det = cl(hcid,
        f'<path d="M-36 {-174 + head_y} Q0 {-158 + head_y} 36 {-174 + head_y}" stroke="{skin_dk}" stroke-width="4.2" opacity=".76"/>'
        f'<path d="M-28 {-240 + head_y} Q0 {-252 + head_y} 28 {-240 + head_y}" stroke="{skin_lt}" stroke-width="5.5" opacity=".72" stroke-linecap="round"/>')
    tilak = f'<path d="M-9 {-242 + head_y} L0 {-218 + head_y} L9 {-242 + head_y}" fill="none" stroke="#fff6d8" stroke-width="3.6" stroke-linecap="round"/><path d="M0 {-240 + head_y} V{-220 + head_y}" stroke="#d84228" stroke-width="3.4" stroke-linecap="round"/>'
    collar = f'<path d="M-48 -154 Q0 -132 48 -154" fill="none" stroke="{GOLD}" stroke-width="9"/>'
    eyes = eye(-28, -212 + head_y, 8.2, "tortoise") + eye(28, -212 + head_y, 8.2, "tortoise")
    nostrils = f'<circle cx="-9" cy="{-186 + head_y}" r="3.2" fill="{INK}" stroke="none"/><circle cx="9" cy="{-186 + head_y}" r="3.2" fill="{INK}" stroke="none"/>'
    return legs + seat_pad + dome + scutes + rim + collar + hd + hd_det + tilak + eyes + nostrils, (0, -390)

def kurma(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("kurma", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Sacred Kurma cosmic tortoise: domed hexagonal warm-amber & warm-sage-jade carapace scales,
    ornate lotus-carved golden rim, wise scaly tortoise head with Vaishnava tilak, and sturdy clawed legs
    across front, 3/4, and side views."""
    if view == "front":
        return _kurma_front(pose=pose)
    is_3q = _is_three_quarter(view)
    skin = "#6e8458"; skin_dk = mix(skin, "#1a1030", .32); skin_lt = "#a8bc8e"
    amber = "#d6942e"; amber_hi = "#e8ae42"; jade = "#4e7c58"; jade_hi = "#64946c"
    # Far & near sturdy elephantine tortoise legs with ivory claws & golden anklets
    def _sleg(x, far=False):
        c = skin_dk if far else skin
        ld = tube([(x, -142), (x + 12, -82), (x + 16, -24)], [46, 36, 32])
        s, lcid = U([ld], c, (x - 56, -152, x + 68, 0), shade=.22, light=.28)
        sc = cl(lcid, "".join(f'<path d="M{x - 16 + i * 16} {-104 + r * 26} q8 10 16 0" stroke="{skin_dk}" stroke-width="2.6" opacity=".62"/>' for r in range(3) for i in range(3)))
        claws = "".join(f'<path d="M{x + 22 + i * 12} {-18 + i * 3} q16 2 18 14 q-12 2 -20 -4 Z" fill="#efe2c2" stroke="{INK}" stroke-width="3.2"/>' for i in range(3))
        ank = f'<path d="M{x - 16} -46 Q{x + 16} -36 {x + 48} -46" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/>'
        return s + sc + claws + ank
    far_legs = _sleg(84, True) + _sleg(-136, True)
    near_legs = _sleg(144, False) + _sleg(-186, False)
    # Short tapered scaly tail
    tail = part("M-230 -138 Q-274 -128 -296 -104 Q-264 -96 -224 -116 Z", skin, (-302, -144, -220, -92), shade=.22, light=.28)
    # Graceful arched scaly neck & wise sculpted tortoise head
    head_rot = 12 if pose in ("charge", "attack") else (-10 if pose == "roar" else 0)
    neck_d = blob([(164, -172), (222, -198), (266, -248), (294, -236), (264, -168), (206, -124)])
    head_d = blob([(252, -256), (298, -288), (356, -276), (382, -240), (368, -206), (316, -198), (264, -214)])
    hd_u, hcid = U([neck_d, head_d], skin, (158, -296, 390, -118), shade=.20, light=.38)
    hd_det = cl(hcid,
        f'<path d="M312 -218 Q346 -214 374 -226" stroke="{skin_dk}" stroke-width="4.2" opacity=".78"/>'
        f'<path d="M214 -168 Q236 -156 248 -176 M236 -196 Q256 -184 268 -204" stroke="{skin_dk}" stroke-width="3.4" opacity=".62"/>'
        + _sun_rim("M264 -264 Q314 -286 364 -264", skin_lt, 4.0, .74))
    collar = (f'<path d="M188 -182 Q216 -150 228 -126" fill="none" stroke="{INK}" stroke-width="14"/>'
              f'<path d="M188 -182 Q216 -150 228 -126" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              + _tbell(236, -126, 0.80))
    head_grp = (f'<g transform="rotate({head_rot} 214 -164)">{hd_u}{hd_det}{collar}'
                f'<circle cx="364" cy="-244" r="4" fill="{INK}" stroke="none"/>'
                + eye(324, -252, 9.2, "tortoise") + '</g>')
    # Monumental domed sacred carapace
    dome_d = "M-246 -136 C-246 -288 -144 -392 0 -398 C144 -392 238 -286 236 -136 Q0 -116 -246 -136 Z"
    dome, dcid = U([dome_d], "#5c7c56", (-254, -406, 244, -112), shade=.24, light=.34)
    # Interlocking hexagonal warm-amber & warm-sage-jade scute grid clipped cleanly to dome
    scutes_inner = (
        _hex_scute(-72, -350, 56, 36, jade_hi) + _hex_scute(64, -350, 56, 36, jade_hi)
        + _hex_scute(-4, -334, 60, 38, amber_hi)
        + _hex_scute(-144, -284, 58, 36, amber) + _hex_scute(-4, -264, 66, 40, jade) + _hex_scute(136, -284, 58, 36, amber)
        + _hex_scute(-206, -214, 52, 34, jade_hi) + _hex_scute(-84, -206, 62, 38, amber_hi) + _hex_scute(76, -206, 62, 38, amber_hi) + _hex_scute(198, -214, 52, 34, jade_hi)
        + _hex_scute(-154, -148, 58, 34, jade) + _hex_scute(-4, -146, 64, 34, jade_hi) + _hex_scute(144, -148, 58, 34, jade)
        + _sun_rim("M-206 -252 C-156 -354 -64 -392 56 -388", "#fff4c8", 4.8, .78)
    )
    scutes = cl(dcid, scutes_inner)
    # Ornate lotus-carved golden carapace rim
    rim = _lotus_rim_band(-248, 238, -138, n=12, h=30, arch=14)
    # Royal crimson-gold lotus cushion saddle bolster on dome apex
    seat_pad = (f'<path d="M-86 -386 Q0 -414 86 -386 L74 -364 Q0 -350 -74 -364 Z" fill="#b82c26" stroke="{INK}" stroke-width="5.2"/>'
                f'<path d="M-80 -384 Q0 -408 80 -384" fill="none" stroke="{GOLD}" stroke-width="8"/>'
                f'<path d="M-74 -368 Q0 -354 74 -368" fill="none" stroke="{GOLD}" stroke-width="6"/>')
    core = far_legs + tail + head_grp + seat_pad + dome + scutes + rim + near_legs
    return _apply_view_3q(core, (0, -396), view, sx=0.84 if is_3q else 1.0, skew=-4.8 if is_3q else 0.0)


# ======================================================================= DEER (GAZELLE & BLACKBUCK)
def _deer_front(kind="gazelle", pose="idle"):
    """Graceful frontal Mriga (gazelle) or Krishnasara (blackbuck/antelope) with symmetrical ringed horns, slender legs & ornate saddle."""
    bk = kind in ("antelope", "krishnasara", "blackbuck")
    col, belly = ("#6a4a34", "#f6f0e4") if bk else ("#d6a66a", "#f6f0e4")
    dkc = mix(col, "#1a1030", .30)
    hind_l = tube([(-66, -296), (-86, -184), (-78, -42)], [26, 15, 10])
    hind_r = tube([(66, -296), (86, -184), (78, -42)], [26, 15, 10])
    hind_svg, _ = U([hind_l, hind_r], dkc, (-105, -310, 105, 0), shade=.16, light=.12)
    torso = blob([(-76, -326), (-58, -384), (0, -398), (58, -384), (76, -326), (62, -238), (0, -218), (-62, -238)])
    lf = tube([(-46, -284), (-52, -172), (-48, -42)], [22, 14, 9])
    rf = tube([(46, -284), (52, -172), (48, -42)], [22, 14, 9])
    neck = blob([(-34, -366), (-28, -478), (0, -504), (28, -478), (34, -366)])
    head = blob([(-38, -506), (0, -540), (38, -506), (26, -422), (14, -398), (-14, -398), (-26, -422)])
    body, cid = U([torso, lf, rf, neck, head], col, (-90, -550, 90, 0), shade=.16, light=.36)
    det = cl(
        cid,
        f'<path d="M-38 -320 Q0 -238 38 -320 Q24 -226 0 -220 Q-24 -226 -38 -320 Z" fill="{belly}" opacity=".94" stroke="none"/>'
        f'<path d="M-16 -466 Q0 -408 16 -466" fill="none" stroke="{belly}" stroke-width="10" opacity=".88" stroke-linecap="round"/>',
    )
    hv = hoofp(-78, "#2a1d3a", 11, 38) + hoofp(78, "#2a1d3a", 11, 38) + hoofp(-48, "#2a1d3a", 12, 40) + hoofp(48, "#2a1d3a", 12, 40)
    ears = (
        f'<path d="M-34 -516 Q-78 -546 -84 -506 Q-56 -492 -30 -502 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-40 -514 Q-68 -530 -72 -508" fill="none" stroke="#e8b8a8" stroke-width="3.6"/>'
        f'<path d="M34 -516 Q78 -546 84 -506 Q56 -492 30 -502 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M40 -514 Q68 -530 72 -508" fill="none" stroke="#e8b8a8" stroke-width="3.6"/>'
    )
    horns = ""
    for sg in (-1, 1):
        if bk:
            sp = [(sg * 16, -534), (sg * 38, -584), (sg * 26, -634), (sg * 56, -682), (sg * 46, -728)]
            horns += f'<path d="{tube(sp, [9.5, 8.5, 7.5, 5.5, 2.8])}" fill="#2c2c3c" stroke="{INK}" stroke-width="4.8"/>'
        else:
            sp = [(sg * 16, -534), (sg * 42, -582), (sg * 48, -638), (sg * 28, -682)]
            horns += f'<path d="{tube(sp, [10, 8.5, 6.8, 3.2])}" fill="#3c3c48" stroke="{INK}" stroke-width="4.8"/>'
    ring = (
        f'<ellipse cx="-20" cy="-488" rx="14" ry="11" fill="none" stroke="{belly}" stroke-width="4.5" opacity=".9"/>'
        f'<ellipse cx="20" cy="-488" rx="14" ry="11" fill="none" stroke="{belly}" stroke-width="4.5" opacity=".9"/>'
    ) if bk else ""
    sad_col = "#2e5c8a" if bk else "#4c8260"
    sad = f'<path d="M-74 -356 Q0 -392 74 -356 L80 -308 Q0 -294 -80 -308 Z" fill="{sad_col}" stroke="{INK}" stroke-width="5.2"/><path d="M-66 -352 Q0 -384 66 -352" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    neck_j = f'<path d="M-42 -346 Q0 -314 42 -346" fill="none" stroke="{GOLD}" stroke-width="7"/>'
    muz = f'<ellipse cx="0" cy="-412" rx="13" ry="9" fill="{INK}" stroke="none"/>'
    ey = eye(-20, -488, 8.5, "deer") + eye(20, -488, 8.5, "deer")
    k = .86
    return f'<g transform="scale({k})">' + hind_svg + sad + ears + horns + body + det + hv + neck_j + ring + muz + ey + "</g>", (0, -412)


def deer(kind="gazelle", pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana(kind, view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """slender hoofed mount: gazelle (Vayu) or blackbuck/antelope (Chandra). Both horns (far + near ringed spirals),
    tapered jointed legs with delicate cloven hooves, smooth coat shading, breastband & ornate saddle cloth"""
    if view == "front":
        return _deer_front(kind=kind, pose=pose)
    bk = kind in ("antelope", "krishnasara", "blackbuck")
    col, belly = ("#6a4a34", "#f6f0e4") if bk else ("#d6a66a", "#f6f0e4")
    dkc = mix(col, "#1a1030", .30)
    farS, _ = U([tube([(70, -380), (88, -250), (74, -150), (84, -44)], [24, 15, 10, 9]),
                 tube([(-90, -380), (-138, -278), (-102, -168), (-110, -44)], [36, 20, 11, 9])],
                dkc, (-200, -420, 100, 0), shade=.14, light=.12)
    hv = hoofp(84, "#2a1d3a", 12, 40) + hoofp(-110, "#2a1d3a", 12, 40) + hoofp(148, "#2a1d3a", 13, 40) + hoofp(-176, "#2a1d3a", 13, 40)
    TORSO = blob([(-215, -380), (-200, -440), (-140, -462), (-40, -450), (40, -452), (120, -470), (172, -440), (176, -390), (150, -340), (110, -322), (40, -336), (-40, -344), (-120, -336), (-190, -330)])
    NECK = blob([(60, -440), (110, -480), (160, -540), (186, -610), (214, -640), (240, -630), (222, -560), (208, -480), (186, -400), (130, -340)])
    HEAD = blob([(186, -626), (196, -664), (236, -676), (276, -650), (330, -612), (338, -592), (318, -584), (262, -594), (216, -592)])
    body, cid = U([TORSO, NECK, HEAD,
                   tube([(130, -380), (150, -250), (134, -150), (148, -44)], [26, 16, 10, 9]),
                   tube([(-150, -380), (-208, -288), (-164, -168), (-176, -44)], [40, 22, 11, 9])],
                  col, (-230, -690, 340, 0), shade=.14, light=.36)
    det = cl(cid,
        f'<path d="M-96 -344 Q-20 -326 84 -344 Q126 -352 148 -378 Q128 -324 84 -322 Q-20 -318 -96 -332 Z" fill="{belly}" opacity=".95" stroke="none"/>'
        + (f'<path d="M-230 -470 H200 V-420 Q0 -400 -230 -420 Z" fill="#2a1d1a" opacity=".46" stroke="none"/>' if bk else f'<path d="M-200 -394 Q-100 -382 20 -386" stroke="#7a4a24" stroke-width="10" opacity=".56"/>')
        + f'<path d="M236 -640 Q290 -626 332 -598" stroke="{belly}" stroke-width="14" opacity=".9"/>'
        + f'<path d="M-186 -430 C-160 -400 -140 -380 -128 -350 M80 -450 C110 -420 126 -380 120 -340" stroke="{dkc}" stroke-width="5" opacity=".52"/>'
        + f'<path d="M-150 -440 Q-100 -460 -40 -440" stroke="{mix(col, "#faf2dc", .5)}" stroke-width="10" opacity=".58" stroke-linecap="round"/>'
        + f'<path d="M150 -560 Q190 -600 210 -640" stroke="{mix(col, "#faf2dc", .45)}" stroke-width="9" opacity=".5" stroke-linecap="round"/>')
    muz = f'<ellipse cx="332" cy="-596" rx="12" ry="9" fill="{INK}" stroke-width="4"/>'
    ear = f'<path d="M206 -664 Q168 -690 158 -656 Q184 -644 208 -652 Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/><path d="M198 -662 Q178 -672 172 -656" fill="none" stroke="#e8b8a8" stroke-width="4"/>'
    if bk:
        sp = [(226, -676), (202, -724), (236, -770), (208, -816), (234, -856)]
        sp_far = [(x + 22, y + 6) for x, y in sp]
        horn_far = f'<path d="{tube(sp_far, [8.5, 7.5, 6.5, 5, 2.5])}" fill="#1a1a28" stroke="{INK}" stroke-width="4"/>'
        horn = f'<path d="{tube(sp, [10, 9, 8, 6, 3])}" fill="#2c2c3c" stroke="{INK}" stroke-width="5"/>' + "".join(
            f'<path d="M{sp[i][0] - 10 + 3 * i} {sp[i][1] - 14} l22 8" stroke="#9292a4" stroke-width="3.2"/>'
            f'<path d="M{(sp[i][0] + sp[i + 1][0]) / 2 - 9:.0f} {(sp[i][1] + sp[i + 1][1]) / 2:.0f} l20 7" stroke="#9292a4" stroke-width="3.2"/>' for i in range(4))
        ring = f'<ellipse cx="248" cy="-656" rx="26" ry="16" fill="none" stroke="{belly}" stroke-width="6" opacity=".9"/>'
    else:
        sp = [(228, -676), (200, -720), (214, -784), (254, -820)]
        sp_far = [(x + 22, y + 6) for x, y in sp]
        horn_far = f'<path d="{tube(sp_far, [9.5, 8.5, 7, 3.5])}" fill="#262630" stroke="{INK}" stroke-width="4"/>'
        horn = f'<path d="{tube(sp, [11, 10, 8, 4])}" fill="#3c3c48" stroke="{INK}" stroke-width="5"/>' + "".join(
            f'<path d="M{sp[0][0] - 14 + 2 * i} {-690 - 20 * i} l24 4" stroke="#9292a0" stroke-width="3.2"/>' for i in range(4))
        ring = ""
    tail = f'<path d="M-210 -420 Q-240 -410 -236 -378 Q-218 -392 -204 -394 Z" fill="{belly}" stroke="{INK}" stroke-width="5.5"/>'
    neck_j = f'<path d="M138 -454 Q174 -434 202 -454" fill="none" stroke="{GOLD}" stroke-width="7"/>'
    sad = cloth(-74, -454, 74, -376, "#2e5c8a" if bk else "#4c8260")
    k = .86
    out = f'<g transform="scale({k})">' + farS + hv + tail + horn_far + body + det + neck_j + sad + muz + ear + ring + horn + eye(266, -644, 9.5, "deer") + "</g>"
    return _apply_view_3q(out, (0, -385), view)


# ======================================================================= MAKARA (REBUILT SEA-MONSTER)
def _makara_front(pose="idle"):
    """Heraldic frontal Varuna/Ganga's Makara: heroic scale, curled volute trunk snout, gleaming golden scales, prominent finned tail behind, zari cobalt saddle & bells."""
    c1, c2, gd = "#2e7e5c", "#ecd690", "#eba624"; dk = mix(c1, "#1a1030", .32); jade_hi = "#64b494"
    # Prominent curling golden-jade finned tail rising behind the torso
    tail_peek = (
        part("M46 -324 C104 -404 176 -458 152 -512 C110 -478 78 -426 32 -356 Z", gd, (20, -520, 180, -320), shade=.22)
        + part("M16 -344 C38 -432 88 -488 52 -522 C22 -484 6 -428 -8 -356 Z", "#f4c048", (-16, -528, 96, -340), shade=.18)
        + part("M-46 -324 C-102 -398 -164 -444 -140 -494 C-102 -464 -74 -416 -32 -352 Z", "#d89824", (-170, -502, -24, -320), shade=.24)
        + '<path d="M56 -356 Q102 -424 134 -482 M20 -366 Q38 -434 46 -496 M-54 -352 Q-94 -412 -122 -468" fill="none" stroke="#8e5a10" stroke-width="3.6" opacity=".76"/>'
    )
    torso = blob([(-152, -264), (-118, -352), (0, -376), (118, -352), (152, -264), (132, -148), (0, -120), (-132, -148)])
    lf = tube([(-118, -220), (-170, -152), (-184, -84)], [42, 30, 24])
    rf = tube([(118, -220), (170, -152), (184, -84)], [42, 30, 24])
    body_u, bcid = U([torso, lf, rf], dk, (-208, -386, 208, -68), shade=.20, light=.26)
    belly = cl(bcid,
        f'<path d="M-84 -198 Q0 -138 84 -198 L74 -118 H-74 Z" fill="{c2}" opacity=".92" stroke="none"/>'
        + "".join(f'<path d="M{-62 + i * 30} -186 v52" stroke="#b8983c" stroke-width="2.8" opacity=".68"/>' for i in range(5))
        + "".join(f'<path d="M{-112 + i * 44} {-312 + r * 30} q20 18 40 0" stroke="{gd}" stroke-width="3.2" opacity=".74"/>' for r in range(2) for i in range(5)))
    claws = "".join(
        f'<path d="M{sg * 176:.0f} -88 l{sg * 20:.0f} -4 M{sg * 180:.0f} -80 l{sg * 20:.0f} 6 M{sg * 170:.0f} -74 l{sg * 14:.0f} 12" stroke="#fff6e0" stroke-width="5.2" stroke-linecap="round"/>'
        for sg in (-1, 1)
    )
    sad = _jhul_front_cape(116, -384, -276, "#244c8e", GOLD, 0.74)
    fins = (
        part("M-126 -282 Q-214 -336 -204 -230 Q-160 -238 -126 -244 Z", gd, (-220, -342, -118, -224), shade=.22)
        + part("M126 -282 Q214 -336 204 -230 Q160 -238 126 -244 Z", gd, (118, -342, 220, -224), shade=.22)
        + '<path d="M-136 -266 L-194 -292 M-136 -254 L-196 -254 M136 -266 L194 -292 M136 -254 L196 -254" stroke="#8e5a10" stroke-width="3.0" opacity=".76"/>'
    )
    head_u, hcid = U([blob([(-132, -246), (-96, -326), (0, -344), (96, -326), (132, -246), (104, -162), (-104, -162)])], c1, (-140, -352, 140, -154), shade=.22, light=.38)
    head_scales = cl(hcid,
        "".join(f'<path d="M{-82 + i * 32 + 10 * (r % 2)} {-312 + r * 24} q14 13 28 0" stroke="{gd}" stroke-width="3.0" opacity=".78"/>' for r in range(3) for i in range(5))
        + f'<path d="M-92 -278 Q-62 -306 -34 -282 M92 -278 Q62 -306 34 -282" stroke="{jade_hi}" stroke-width="4.5" opacity=".72"/>')
    # Sculpted upward-curling volute snout with golden nasal rings
    snout_u, scid = U([tube([(0, -296), (0, -366), (26, -422), (0, -456), (-22, -438)], [34, 25, 19, 13, 9])], c1, (-50, -468, 56, -288), shade=.18, light=.36)
    snout_det = cl(scid, "".join(f'<path d="M{-20 + i * 3} {-326 - i * 28} Q{6 + i * 2} {-318 - i * 28} {24 + i * 2} {-328 - i * 28}" stroke="{gd}" stroke-width="3.6" opacity=".82"/>' for i in range(4)))
    jaw_o = 34 if pose in ("roar", "attack") else 14
    maw = (
        f'<path d="M-102 -180 Q0 -192 102 -180 Q106 {-134 + jaw_o} 86 {-110 + jaw_o} Q0 {-86 + jaw_o} -86 {-110 + jaw_o} Q-106 {-134 + jaw_o} -102 -180 Z" fill="#7a1a24" stroke="{INK}" stroke-width="5.5"/>'
        + "".join(f'<path d="M{-74 + i * 29} -180 l9 22 l9 -22" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(6))
        + "".join(f'<path d="M{-60 + i * 29} {-110 + jaw_o} l9 -22 l9 22" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(5))
    )
    tusks = (
        f'<path d="M-84 -178 Q-108 -136 -82 -106 Q-74 -136 -64 -162 Z" fill="#fff6e0" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M84 -178 Q108 -136 82 -106 Q74 -136 64 -162 Z" fill="#fff6e0" stroke="{INK}" stroke-width="4.5"/>'
    )
    # Sculpted golden brow ridges, flared nostrils on curled volute snout, marigold/rudraksha collar & wrist anklets
    mk_brow = (f'<path d="M-98 -282 Q-64 -314 -30 -280 M98 -282 Q64 -314 30 -280" fill="none" stroke="{gd}" stroke-width="7.5" stroke-linecap="round"/>'
               f'<ellipse cx="-14" cy="-312" rx="4.5" ry="3.2" fill="#1a1026" stroke="{gd}" stroke-width="1.8"/>'
               f'<ellipse cx="14" cy="-312" rx="4.5" ry="3.2" fill="#1a1026" stroke="{gd}" stroke-width="1.8"/>')
    mk_garland = _sacred_garland([(-98 + i * 24.5, -186 + 34 * math.sin(i / 8 * math.pi)) for i in range(9)], kind="mixed", bell_sc=0.66, bell_step=2)
    mk_ank = _hoof_anklet(-174, -104, 24, GOLD, bell=True, gem="#2f8f6a") + _hoof_anklet(174, -104, 24, GOLD, bell=True, gem="#2f8f6a")
    expr_mk = "fierce" if pose in ("roar", "attack", "charge") else "noble"
    eyes = eye(-64, -264, 12.6, "reptile", expr=expr_mk) + eye(64, -264, 12.6, "reptile", expr=expr_mk)
    return '<g transform="translate(0 70)">' + tail_peek + body_u + belly + claws + mk_ank + sad + fins + mk_garland + maw + head_u + head_scales + snout_u + snout_det + mk_brow + tusks + eyes + "</g>", (0, -342)


def makara(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("makara", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Varuna/Ganga's makara: crocodile jaws with fangs, ornate curled volute snout with golden rings, sculpted jade-and-gold scales,
    ridged golden-cream belly, floriated finned tail, swept golden dorsal crest, zari cobalt saddle with bells, clawed webbed feet"""
    if view == "front":
        return _makara_front(pose=pose)
    is_3q = _is_three_quarter(view)
    c1, c2, gd = "#2e7e5c", "#ecd690", "#eba624"; dk = mix(c1, "#1a1030", .32); lt = mix(c1, "#faf2dc", .46); jade_hi = "#64b494"
    BODY = blob([(-190, -250), (-150, -318), (-80, -346), (20, -350), (110, -346), (200, -340), (230, -290), (200, -216), (120, -186), (20, -176), (-80, -186), (-160, -210)])
    HEADU = blob([(190, -352), (260, -392), (350, -396), (420, -366), (440, -330), (440, -292), (330, -288), (230, -290), (196, -300)])
    TAIL = tube([(-150, -250), (-232, -262), (-304, -304), (-342, -372), (-326, -442), (-280, -472), (-246, -452)], [60, 46, 34, 26, 20, 14, 9])
    # Deeper curled volute elephant-trunk snout
    SNOUT = tube([(396, -356), (458, -384), (506, -432), (506, -492), (468, -522), (442, -498)], [42, 32, 24, 18, 13, 8])
    def legs(dx):
        return [tube([(130 + dx, -250), (96 + dx, -178), (146 + dx, -122), (154 + dx, -80)], [52, 38, 27, 25]),
                tube([(-90 + dx, -250), (-50 + dx, -178), (-122 + dx, -122), (-118 + dx, -80)], [56, 42, 27, 25])]
    def claw_paw(x):
        return f"M{x - 36} -112 Q{x - 42} -64 {x - 14} -62 L{x + 56} -62 Q{x + 84} -66 {x + 78} -86 Q{x + 56} -110 {x + 28} -112 Z"

    far_dx = -34 if is_3q else -54
    farS, _ = U(legs(far_dx) + [claw_paw(154 + far_dx), claw_paw(-118 + far_dx)], dk, (-240, -250, 160, -60), shade=.16, light=.12)

    # Swept curved golden dorsal crest spines
    fin = "".join(
        part(f"M{-144 + i * 50} -336 Q{-136 + i * 50} {-406 - 14 * math.sin(i * .7):.0f} {-162 + i * 50} {-436 - 14 * math.sin(i * .7):.0f} Q{-108 + i * 50} {-398 - 10 * math.sin(i * .7):.0f} {-94 + i * 50} -338 Z",
             gd, (-170 + i * 50, -454, -90 + i * 50, -330), shade=.22, light=.36)
        for i in range(6)
    )
    # Multi-lobed temple-art floriated golden-jade finned tail
    fin2 = (part("M-338 -416 C-404 -456 -418 -532 -372 -560 C-344 -520 -336 -482 -308 -446 Z", gd, (-418, -560, -304, -416), shade=.22)
            + part("M-296 -466 C-306 -540 -250 -576 -214 -550 C-240 -508 -246 -478 -250 -450 Z", "#f4c048", (-308, -576, -212, -448), shade=.18)
            + part("M-320 -448 C-366 -514 -334 -576 -292 -574 C-296 -526 -298 -490 -286 -458 Z", jade_hi, (-368, -578, -284, -446), shade=.20)
            + '<path d="M-330 -446 Q-366 -496 -370 -542 M-308 -458 Q-324 -514 -300 -558 M-282 -466 Q-266 -516 -232 -538" fill="none" stroke="#8e5a10" stroke-width="3.6" opacity=".78"/>')

    body, cid = U([BODY] + legs(0) + [TAIL, SNOUT, HEADU, claw_paw(148), claw_paw(-100)], c1, (-350, -530, 524, -60), shade=.22, light=.38)
    # Clipped golden-cream belly + gleaming warm-gold & jade overlapping scales (0 cold cyan!)
    det = cl(cid,
        f'<path d="M-132 -224 Q20 -192 162 -224 Q146 -188 86 -178 Q20 -172 -58 -180 Q-112 -188 -132 -224 Z" fill="{c2}" opacity=".95" stroke="none"/>'
        + "".join(f'<path d="M{x} -206 Q{x + 4} -192 {x} -178" stroke="#b8983c" stroke-width="3.0"/>' for x in range(-104, 136, 26))
        + "".join(f'<path d="M{-170 + i * 40 + 20 * (r % 2)} {-322 + 32 * r} q20 18 40 0" stroke="{dk}" stroke-width="3.8" opacity=".68"/>'
                  f'<path d="M{-164 + i * 40 + 20 * (r % 2)} {-326 + 32 * r} q14 12 28 0" stroke="{gd if (i + r) % 2 == 0 else jade_hi}" stroke-width="2.6" opacity=".74"/>'
                  for i in range(10) for r in range(3))
        + "".join(f'<path d="M{-250 - 20 * i} {-268 - 18 * i} q18 14 36 -4" stroke="{gd}" stroke-width="3.2" opacity=".72"/>' for i in range(5))
        + f'<path d="M-140 -330 Q0 -358 190 -338" stroke="{lt}" stroke-width="10" opacity=".62" stroke-linecap="round"/>'
        + "".join(f'<path d="M{410 + 16 * i} {-374 - 22 * i} q24 12 36 -6" stroke="{gd}" stroke-width="4.0" opacity=".78"/>' for i in range(4))
        + f'<path d="M210 -380 Q230 -320 214 -290 M120 -330 C160 -300 160 -240 130 -200 M-130 -300 C-180 -280 -176 -220 -160 -190" stroke="{dk}" stroke-width="5" opacity=".56"/>')

    mouth = f'<path d="M226 -292 L446 -294 L436 -270 L250 -252 Z" fill="#7a1a24" stroke="{INK}" stroke-width="5"/>' + "".join(f'<path d="M{262 + 28 * i} -291 l9 24 l9 -24" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(6))
    jaw, _ = U([blob([(236, -276), (300, -234), (396, -240), (446, -276), (448, -294), (330, -278)])], mix(c1, "#faf2dc", .12), (230, -300, 450, -230), shade=.2, light=.3)
    jt = "".join(f'<path d="M{276 + 26 * i} -258 l8 -22 l8 22" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(5))
    tusk = f'<path d="M372 -296 Q340 -250 372 -214 Q376 -246 392 -270 Z" fill="#fff6e0" stroke="{INK}" stroke-width="5"/>'
    far_tusk = f'<path d="M424 -294 Q404 -258 424 -230 Q432 -256 440 -276 Z" fill="#efe2c2" stroke="{INK}" stroke-width="4.2"/>' if is_3q else ""
    far_eye = eye(392, -346, 8.2, "reptile") if is_3q else ""
    crest = part("M250 -386 Q220 -464 276 -480 Q282 -430 316 -396 Z", gd, (220, -480, 316, -386)) + part("M214 -366 Q176 -430 216 -462 Q232 -420 262 -384 Z", "#c8742a", (176, -462, 262, -366))
    brow = (f'<path d="M294 -356 Q336 -396 386 -364" fill="none" stroke="{dk}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M300 -362 Q336 -392 378 -368" fill="none" stroke="{gd}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<ellipse cx="424" cy="-370" rx="6.0" ry="4.0" fill="#1a1026" stroke="{gd}" stroke-width="2.0"/>')
    saddle = (_jhul(-78, -354, 88, -266, "#244c8e")
              + _tbell(-52, -260, 0.68) + _tbell(6, -252, 0.74) + _tbell(62, -260, 0.68)
              + _sacred_garland([(146 + 14 * math.sin(i / 4 * math.pi), -324 + i * 24) for i in range(5)], kind="mixed", bell_sc=0.64, bell_step=2))
    mk_s_ank = _hoof_anklet(152, -102, 24, GOLD, bell=True, gem="#2f8f6a") + _hoof_anklet(-114, -102, 24, GOLD, bell=True, gem="#2f8f6a")
    cw = ("".join(f'<path d="M{x + 74} {-100 + 16 * i} q16 {2 + 4 * i} 20 16 q-12 -6 -22 -6 Z" fill="#faf2dc" stroke="{INK}" stroke-width="3.5"/>' for x in (148, -100) for i in range(3))
          + "".join(f'<path d="M{x + 18} -66 V-100 M{x + 44} -66 V-100" stroke="{dk}" stroke-width="3.5"/>' for x in (148, -100)))
    expr_mks = "fierce" if pose in ("roar", "attack", "charge") else "noble"
    out = '<g transform="translate(0 70)">' + fin2 + fin + farS + body + det + cw + mk_s_ank + far_tusk + mouth + jaw + jt + tusk + brow + crest + saddle + far_eye + eye(340, -344, 12.2, "reptile", expr=expr_mks) + '</g>'
    return _apply_view_3q(out, (0, -282), view, sx=0.84 if is_3q else 1.0, skew=-5.0 if is_3q else 0.0)


# ======================================================================= ULUKA (LAKSHMI'S SACRED OWL)
def _uluka_front(pose="idle"):
    """iconic frontal Uluka (Lakshmi's sacred owl): prominent tufted brow feathers, luminous warm amber eyes in heart-shaped cream facial disc,
    layered chestnut/ochre wing feathers, lotus-crimson zari collar & hanging golden bells, perched talons"""
    ochre, chest, cream, dk = "#c89658", "#8e5c32", "#f6ebd2", "#5a361a"
    spread = 1.24 if pose in ("roar", "attack", "charge") else 1.0
    # Layered wing feathers flanking torso (folded gracefully or spread in alert pose)
    def _uw(sgn):
        if spread > 1.05:
            w1 = f"M{sgn * 66} -270 C{sgn * 166} -372 {sgn * 258} -312 {sgn * 252} -202 C{sgn * 194} -162 {sgn * 124} -168 {sgn * 74} -204 Z"
            w2 = f"M{sgn * 60} -258 C{sgn * 134} -324 {sgn * 204} -282 {sgn * 198} -206 C{sgn * 150} -182 {sgn * 100} -184 {sgn * 66} -208 Z"
        else:
            w1 = f"M{sgn * 68} -286 C{sgn * 144} -272 {sgn * 158} -154 {sgn * 112} -74 C{sgn * 84} -62 {sgn * 66} -96 {sgn * 64} -176 Z"
            w2 = f"M{sgn * 64} -266 C{sgn * 124} -248 {sgn * 134} -160 {sgn * 98} -106 C{sgn * 78} -102 {sgn * 64} -136 {sgn * 62} -184 Z"
        bars = "".join(f'<path d="M{sgn * (84 + k * 14):.0f} {-226 + r * 28:.0f} q{sgn * 12:.0f} 12 {sgn * 24:.0f} 0" fill="none" stroke="{cream}" stroke-width="3.0" opacity=".76"/>' for r in range(4) for k in range(2))
        return _lsh(w1, 5, 8, .22) + part(w1, chest, (-270, -380, 270, -60), shade=.26, light=.30) + part(w2, ochre, (-220, -330, 220, -96), shade=.20, light=.34) + bars
    wings = _uw(-1) + _uw(1)
    # Feathered owl legs & gripping golden talons grounded cleanly at y=0
    def _uleg(x):
        th = part(f"M{x - 24} -112 Q{x} -126 {x + 24} -112 L{x + 18} -34 Q{x} -24 {x - 18} -34 Z", cream, (x - 26, -128, x + 26, -22), shade=.16, light=.32)
        toes_ = "".join(
            f'<path d="M{x + d * 8} -30 Q{x + d * 18} -10 {x + d * 24} 2" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M{x + d * 8} -30 Q{x + d * 18} -10 {x + d * 24} 2" fill="none" stroke="#d89c30" stroke-width="5" stroke-linecap="round"/>'
            for d in (-1, 0, 1)
        )
        return toes_ + th
    legs = _uleg(-42) + _uleg(42)
    # Plump feathered owl torso & rounded head
    torso = blob([(-102, -196), (-86, -296), (0, -326), (86, -296), (102, -196), (84, -84), (0, -56), (-84, -84)])
    head = blob([(-88, -346), (-66, -424), (0, -442), (66, -424), (88, -346), (72, -282), (0, -268), (-72, -282)])
    body, cid = U([torso, head], ochre, (-110, -450, 110, -50), shade=.22, light=.38)
    det = cl(cid,
        f'<ellipse cx="0" cy="-178" rx="70" ry="102" fill="{cream}" opacity=".94" stroke="none"/>'
        + "".join(f'<path d="M{-46 + k * 24 + (r % 2) * 10} {-246 + r * 26} q10 14 20 0" stroke="{chest}" stroke-width="3.2" opacity=".78"/>' for r in range(6) for k in range(4))
        + _sun_rim("M-74 -290 Q0 -324 74 -290", "#fff7e2", 3.6, .74))
    # Prominent tufted brow feathers (V-shaped feathered ear-tufts!)
    tufts = (
        part("M-32 -424 Q-64 -476 -92 -498 Q-78 -446 -72 -404 Z", chest, (-98, -504, -26, -398), shade=.20, light=.34)
        + part("M32 -424 Q64 -476 92 -498 Q78 -446 72 -404 Z", chest, (26, -504, 98, -398), shade=.20, light=.34)
        + f'<path d="M-40 -422 Q-64 -462 -82 -484 M40 -422 Q64 -462 82 -484" fill="none" stroke="{cream}" stroke-width="3.6" opacity=".82" stroke-linecap="round"/>'
    )
    # Heart-shaped cream facial disc with warm chestnut rim
    disc = (f'<path d="M0 -376 C-18 -414 -72 -412 -74 -356 C-76 -308 -34 -286 0 -296 C34 -286 76 -308 74 -356 C72 -412 18 -414 0 -376 Z" '
            f'fill="{cream}" stroke="{chest}" stroke-width="5.2"/>'
            f'<path d="M-56 -394 L-6 -372 L0 -352 L6 -372 L56 -394" fill="none" stroke="{dk}" stroke-width="4.2" stroke-linecap="round"/>')
    # Sculpted luminous warm amber owl eyes with upper-lid shadow, golden lower crescent & twin #faf2dc catchlights
    def _owl_eye(ex, ey, er):
        return (f'<circle cx="{ex}" cy="{ey}" r="{er + 2}" fill="#4a2c1e" stroke="none" opacity=".24"/>'
                f'<circle cx="{ex}" cy="{ey}" r="{er}" fill="#f0b830" stroke="{INK}" stroke-width="4.4"/>'
                f'<circle cx="{ex}" cy="{ey}" r="{er * .74:.1f}" fill="#d88618" stroke="none" opacity=".48"/>'
                f'<path d="M{ex - er * .86:.1f} {ey - er * .22:.1f} A{er:.1f} {er:.1f} 0 0 1 {ex + er * .86:.1f} {ey - er * .22:.1f} Q{ex} {ey - er * .42:.1f} {ex - er * .86:.1f} {ey - er * .22:.1f} Z" fill="#6a3a18" stroke="none" opacity=".36"/>'
                f'<path d="M{ex - er * .64:.1f} {ey + er * .28:.1f} A{er * .68:.1f} {er * .68:.1f} 0 0 0 {ex + er * .64:.1f} {ey + er * .28:.1f}" fill="none" stroke="#f7e4a4" stroke-width="3.0" opacity=".92" stroke-linecap="round"/>'
                f'<circle cx="{ex}" cy="{ey}" r="{er * .44:.1f}" fill="#1a1026" stroke="none"/>'
                f'<ellipse cx="{ex - er * .28:.1f}" cy="{ey - er * .30:.1f}" rx="{er * .24:.1f}" ry="{er * .18:.1f}" fill="#faf2dc" stroke="none" transform="rotate(-24 {ex - er * .28:.1f} {ey - er * .30:.1f})"/>'
                f'<circle cx="{ex + er * .30:.1f}" cy="{ey + er * .26:.1f}" r="{er * .11:.1f}" fill="#faf2dc" stroke="none" opacity=".90"/>')
    eyes = _owl_eye(-34, -354, 20) + _owl_eye(34, -354, 20)
    beak = f'<path d="M-12 -338 Q0 -348 12 -338 L0 -306 Z" fill="#e29c26" stroke="{INK}" stroke-width="4.4"/><path d="M-4 -336 L0 -316" stroke="#fff4cc" stroke-width="2.2" opacity=".78"/>'
    # Sacred Lakshmi lotus-crimson & gold zari collar with hanging temple bells
    collar = (f'<path d="M-74 -282 Q0 -244 74 -282 L64 -248 Q0 -224 -64 -248 Z" fill="#b82e2e" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M-68 -276 Q0 -242 68 -276" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
              + _tbell(-40, -242, 0.62) + _tbell(0, -230, 0.74) + _tbell(40, -242, 0.62))
    return legs + wings + tufts + body + det + collar + disc + eyes + beak, (0, -322)

def uluka(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("uluka", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Uluka (Lakshmi's sacred owl vahana): prominent tufted brow feathers, glowing warm amber eyes in heart-shaped facial disc,
    3-tier layered chestnut/ochre wing feathers, barred fanned tail, lotus-crimson zari mini saddle-cloth & hanging golden bells"""
    if view == "front":
        return _uluka_front(pose=pose)
    is_3q = _is_three_quarter(view)
    ochre, chest, cream, dk = "#c89658", "#8e5c32", "#f6ebd2", "#5a361a"
    # Fanned barred tail feathers
    tail = "".join(
        part(f"M{-112 - i * 10} {-138 + i * 8} Q{-196 - i * 10} {-104 + i * 24} {-214 - i * 6} {-58 + i * 22} Q{-156 - i * 8} {-74 + i * 16} {-98 - i * 8} {-112 + i * 8} Z",
             [chest, ochre, "#a87442"][i % 3], (-226, -148, -90, -20), shade=.22, light=.28)
        for i in range(4)
    )
    # Feathered owl legs & gripping golden talons grounded cleanly at y=0
    def _sleg(x, far=False):
        c_t = "#b27c24" if far else "#d89c30"
        c_f = "#dfd2b4" if far else cream
        th = part(f"M{x - 24} -118 Q{x} -132 {x + 24} -118 L{x + 16} -32 Q{x} -24 {x - 16} -32 Z", c_f, (x - 28, -134, x + 28, -22), shade=.18, light=.30)
        toes_ = "".join(
            f'<path d="M{x} -28 Q{x + dx * .55:.0f} -12 {x + dx:.0f} {dy}" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M{x} -28 Q{x + dx * .55:.0f} -12 {x + dx:.0f} {dy}" fill="none" stroke="{c_t}" stroke-width="5" stroke-linecap="round"/>'
            for dx, dy in ((-26, 2), (16, 4), (36, 2))
        )
        return toes_ + th
    legs = _sleg(-22 if is_3q else -34, far=True) + _sleg(28, far=False)
    # Far wing peeking in 3/4 view for 2.5D depth
    far_wing = ""
    if is_3q:
        fw_d = "M36 -302 C108 -314 148 -238 118 -154 C88 -136 58 -172 44 -236 Z"
        far_wing = _lsh(fw_d, 5, 7, .20) + part(fw_d, "#764a26", (30, -320, 154, -132), shade=.26, light=.20)
    # Upright sculpted owl torso + rounded owl head
    TORSO = blob([(-138, -172), (-118, -264), (-44, -326), (56, -334), (126, -276), (134, -184), (96, -104), (18, -76), (-74, -88)])
    HEAD = blob([(-20, -342), (12, -424), (88, -448), (156, -412), (162, -336), (112, -288), (22, -296)])
    body, cid = U([TORSO, HEAD], ochre, (-146, -456, 170, -70), shade=.22, light=.38)
    det = cl(cid,
        f'<ellipse cx="66" cy="-206" rx="68" ry="104" fill="{cream}" opacity=".94" stroke="none"/>'
        + "".join(f'<path d="M{20 + k * 24 + (r % 2) * 10} {-276 + r * 26} q10 13 20 0" stroke="{chest}" stroke-width="3.2" opacity=".78"/>' for r in range(6) for k in range(4))
        + _sun_rim("M-112 -256 C-56 -324 38 -334 114 -282", "#fff7e2", 4.0, .74))
    # Prominent tufted brow feathers (far + near ear-tufts)
    tufts = (
        part("M116 -436 Q146 -484 176 -496 Q158 -446 144 -412 Z", dk, (112, -502, 182, -408), shade=.24, light=.24)
        + part("M42 -432 Q12 -482 -20 -498 Q0 -444 18 -406 Z", chest, (-26, -504, 48, -402), shade=.20, light=.34)
        + f'<path d="M36 -430 Q12 -466 -8 -484 M124 -434 Q146 -466 164 -482" fill="none" stroke="{cream}" stroke-width="3.6" opacity=".82" stroke-linecap="round"/>'
    )
    # 3-tier layered wing feathers (barred primaries, chestnut secondaries, warm-ochre scalloped coverts)
    w_rot = -20 if pose in ("roar", "attack", "charge") else 0
    w_outer = "M-126 -248 C-74 -332 48 -322 86 -252 C92 -164 30 -92 -68 -86 C-122 -96 -144 -176 -126 -248 Z"
    w_mid = "M-104 -250 C-56 -312 36 -306 66 -248 C68 -182 22 -130 -52 -128 C-98 -134 -116 -196 -104 -250 Z"
    w_cov = "M-78 -258 C-40 -298 22 -296 48 -254 C44 -212 12 -184 -38 -184 C-72 -188 -86 -222 -78 -258 Z"
    wing_in = (_lsh(w_outer, 6, 9, .24)
               + part(w_outer, chest, (-148, -336, 96, -82), shade=.26, light=.30)
               + "".join(f'<path d="M{-104 + i * 26} {-138 + i * 8} q14 14 26 2" fill="none" stroke="{cream}" stroke-width="3.2" opacity=".76"/>' for i in range(5))
               + _lsh(w_mid, 4, 6, .16) + part(w_mid, ochre, (-120, -316, 72, -124), shade=.20, light=.34)
               + "".join(f'<path d="M{-86 + i * 24} {-184 + (i % 2) * 8} q11 13 22 0" fill="none" stroke="{dk}" stroke-width="3.0" opacity=".74"/>' for i in range(5))
               + part(w_cov, "#dcb67a", (-90, -302, 54, -180), shade=.14, light=.36)
               + "".join(f'<path d="M{-64 + i * 22} -238 q10 12 20 0" fill="none" stroke="{chest}" stroke-width="2.8" opacity=".76"/>' for i in range(4)))
    wing = f'<g transform="rotate({w_rot} 10 -260)">{wing_in}</g>' if w_rot else wing_in
    # Heart-shaped facial disc, glowing warm amber eye(s), hooked golden beak
    disc = (f'<ellipse cx="104" cy="-362" rx="52" ry="50" fill="{cream}" stroke="{chest}" stroke-width="4.8"/>'
            f'<path d="M62 -390 Q104 -368 148 -390" fill="none" stroke="{dk}" stroke-width="4.2" stroke-linecap="round"/>')
    near_eye = (f'<circle cx="108" cy="-366" r="20" fill="#4a2c1e" stroke="none" opacity=".24"/>'
                f'<circle cx="108" cy="-366" r="18" fill="#f0b830" stroke="{INK}" stroke-width="4.4"/>'
                f'<circle cx="108" cy="-366" r="13" fill="#d88618" stroke="none" opacity=".48"/>'
                f'<path d="M92 -370 A18 18 0 0 1 124 -370 Q108 -374 92 -370 Z" fill="#6a3a18" stroke="none" opacity=".36"/>'
                f'<path d="M96 -361 A13 13 0 0 0 120 -361" fill="none" stroke="#f7e4a4" stroke-width="2.8" opacity=".92" stroke-linecap="round"/>'
                f'<circle cx="110" cy="-366" r="7.8" fill="#1a1026" stroke="none"/>'
                f'<ellipse cx="103" cy="-372" rx="4.4" ry="3.2" fill="#faf2dc" stroke="none" transform="rotate(-24 103 -372)"/>'
                f'<circle cx="115" cy="-360" r="2.0" fill="#faf2dc" stroke="none" opacity=".90"/>')
    far_eye = (f'<circle cx="148" cy="-364" r="13" fill="#f0b830" stroke="{INK}" stroke-width="3.6"/>'
               f'<circle cx="150" cy="-364" r="5.5" fill="#1a1026" stroke="none"/>'
               f'<circle cx="146" cy="-368" r="2.4" fill="#fff8e0" stroke="none"/>') if is_3q else ""
    beak = f'<path d="M138 -356 Q164 -352 174 -332 Q154 -330 136 -336 Z" fill="#e29c26" stroke="{INK}" stroke-width="4.5"/><path d="M142 -350 Q158 -346 164 -338" fill="none" stroke="#fff4cc" stroke-width="2.2" opacity=".78"/>'
    # Sacred Lakshmi lotus-crimson zari mini saddle-cloth & hanging bells
    sad = (cloth(-84, -324, 34, -242, "#b82e2e")
           + _tbell(-60, -236, 0.60) + _tbell(-24, -230, 0.66) + _tbell(12, -236, 0.60))
    collar = f'<path d="M24 -304 Q84 -276 136 -306" fill="none" stroke="{GOLD}" stroke-width="7.5"/>' + _tbell(92, -278, 0.64)
    core = tail + legs + far_wing + tufts + body + det + wing + sad + collar + disc + far_eye + near_eye + beak
    return _apply_view_3q(core, (-24, -322), view, sx=0.86 if is_3q else 1.0, skew=-4.4 if is_3q else 0.0)

MOUNTS.update(lion_leap=lambda pose="idle", view="side": lion(leap=True, pose=pose, view=view), ram=ram, mesha=ram, varaha=varaha, kurma=kurma, gazelle=lambda pose="idle", view="side": deer("gazelle", pose=pose, view=view), antelope=lambda pose="idle", view="side": deer("antelope", pose=pose, view=view), makara=makara, ratha=ratha, mushika=mushika, ashva=ashva, uluka=uluka)
_MOUNT_ALIASES = dict(simha="lion", mayura="peacock", owl="uluka", lakshmi_owl="uluka", uchchaihshravas="ashva", boar="varaha", tortoise="kurma", turtle="kurma")
VNAME0 = dict(lion_leap="Simha (leaping)", ram="Mesha (ram)", mesha="Mesha (Agni's ram)", varaha="Varaha (sacred boar)", kurma="Kurma (cosmic tortoise)", gazelle="Mriga (gazelle)", antelope="Krishnasara (blackbuck)", makara="Makara", ratha="Ratha (7 horses)", mushika="Mushika (mouse)", ashva="Ashva (stallion)", uluka="Uluka (owl)")
RIDE_D = dict(indra="airavata", surya="ratha", chandra="antelope", agni="ram", vayu="gazelle", varuna="makara", yama="mahisha")



# ======================================================================= UNIFIED OVERHEAD VAHANA ARCHETYPES (40-60 DEG)
OVERHEAD_ARCHETYPES = ("avian", "quadruped", "aquatic")

OVERHEAD_VAHANA_SPECS = {
    # --- AVIAN OVERHEAD ---
    "garuda": dict(
        archetype="avian",
        body_col="#d89238",
        body_dk="#9c541c",
        wing_col="#c96b28",
        wing_cov="#e6ad4a",
        tip_col="#8c361a",
        tail_col="#c96b28",
        head_col="#f4ead6",
        beak_col="#e09a28",
        crest_col="#d89c36",
        jhul_col="#b83228",
        span_y=288.0,
        body_rx=112.0,
        body_ry=54.0,
        neck_len=78.0,
        tail_len=132.0,
        tail_spread=0.88,
        n_primaries=8,
        default_alt=95.0,
    ),
    "hamsa": dict(
        archetype="avian",
        body_col="#f4ead6",
        body_dk="#d6c5a4",
        wing_col="#faf2dc",
        wing_cov="#ede0c2",
        tip_col="#cbb896",
        tail_col="#f2e6cc",
        head_col="#faf2dc",
        beak_col="#e28c30",
        crest_col="#d89c36",
        jhul_col="#c84a54",
        span_y=232.0,
        body_rx=104.0,
        body_ry=52.0,
        neck_len=112.0,
        tail_len=104.0,
        tail_spread=0.72,
        n_primaries=7,
        default_alt=78.0,
    ),
    "peacock": dict(
        archetype="avian",
        body_col="#2e6b58",
        body_dk="#1f4c40",
        wing_col="#3a7c62",
        wing_cov="#c89438",
        tip_col="#295248",
        tail_col="#2e7054",
        head_col="#2f5278",
        beak_col="#d89c36",
        crest_col="#e8b848",
        jhul_col="#b83228",
        span_y=252.0,
        body_rx=96.0,
        body_ry=48.0,
        neck_len=92.0,
        tail_len=205.0,
        tail_spread=1.35,
        n_primaries=7,
        ocelli=True,
        default_alt=68.0,
    ),
    "uluka": dict(
        archetype="avian",
        body_col="#d6bd94",
        body_dk="#8e6c46",
        wing_col="#c9ab7e",
        wing_cov="#e8d6b4",
        tip_col="#6f5032",
        tail_col="#b8986c",
        head_col="#f0e2c4",
        beak_col="#d89628",
        crest_col="#7d5a38",
        jhul_col="#b42c2a",
        span_y=238.0,
        body_rx=94.0,
        body_ry=58.0,
        neck_len=46.0,
        tail_len=98.0,
        tail_spread=0.78,
        n_primaries=8,
        owl_disc=True,
        default_alt=86.0,
    ),
    "pushpaka": dict(
        archetype="avian",
        body_col="#e6b03c",
        body_dk="#b87d24",
        wing_col="#faf2dc",
        wing_cov="#ede0c2",
        tip_col="#cbb896",
        tail_col="#f2e6cc",
        head_col="#faf2dc",
        beak_col="#e28c30",
        crest_col="#d89c36",
        jhul_col="#c0392b",
        span_y=240.0,
        body_rx=135.0,
        body_ry=78.0,
        neck_len=90.0,
        tail_len=110.0,
        tail_spread=0.75,
        n_primaries=7,
        is_vimana=True,
        default_alt=110.0,
    ),
    # --- QUADRUPED OVERHEAD ---
    "lion": dict(
        archetype="quadruped",
        body_col="#d9a05a",
        body_dk="#a86a2c",
        mane_col="#c8742a",
        mane_dk="#7e3f18",
        jhul_col="#b42c2a",
        body_rx=144.0,
        body_ry=66.0,
        head_rx=52.0,
        head_ry=46.0,
        feature="mane",
        tail_style="tuft",
        foot_kind="paw",
        default_alt=0.0,
    ),
    "narasimhi": dict(
        archetype="quadruped",
        body_col="#e8c070",
        body_dk="#b88438",
        mane_col="#a8501c",
        mane_dk="#6a2a10",
        jhul_col="#b42c2a",
        body_rx=144.0,
        body_ry=66.0,
        head_rx=52.0,
        head_ry=46.0,
        feature="mane",
        tail_style="tuft",
        foot_kind="paw",
        default_alt=0.0,
    ),
    "lion_leap": dict(
        archetype="quadruped",
        body_col="#d9a05a",
        body_dk="#a86a2c",
        mane_col="#c8742a",
        mane_dk="#7e3f18",
        jhul_col="#b42c2a",
        body_rx=150.0,
        body_ry=64.0,
        head_rx=52.0,
        head_ry=46.0,
        feature="mane",
        tail_style="tuft",
        foot_kind="paw",
        default_alt=28.0,
    ),
    "nandi": dict(
        archetype="quadruped",
        body_col="#efe4cc",
        body_dk="#c8b896",
        mane_col="#d8c8a8",
        mane_dk="#8c7a5c",
        jhul_col="#b82e2e",
        body_rx=154.0,
        body_ry=74.0,
        head_rx=48.0,
        head_ry=40.0,
        feature="bull_horns",
        tail_style="tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "airavata": dict(
        archetype="quadruped",
        body_col="#ede3ce",
        body_dk="#c4b59a",
        mane_col="#d8c8ae",
        mane_dk="#9a8b72",
        jhul_col="#a82a2e",
        body_rx=176.0,
        body_ry=96.0,
        head_rx=66.0,
        head_ry=60.0,
        feature="tusks_ears",
        tail_style="short_tuft",
        foot_kind="pillar",
        default_alt=0.0,
    ),
    "ashva": dict(
        archetype="quadruped",
        body_col="#f0e5ce",
        body_dk="#c8b492",
        mane_col="#c8a062",
        mane_dk="#8a6234",
        jhul_col="#b0382a",
        body_rx=152.0,
        body_ry=58.0,
        head_rx=46.0,
        head_ry=30.0,
        feature="horse_mane",
        tail_style="flowing",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "mushika": dict(
        archetype="quadruped",
        body_col="#a89078",
        body_dk="#745e4a",
        mane_col="#c8a890",
        mane_dk="#644c3c",
        jhul_col="#b83228",
        body_rx=116.0,
        body_ry=68.0,
        head_rx=46.0,
        head_ry=38.0,
        feature="mouse_ears",
        tail_style="whip",
        foot_kind="paw",
        default_alt=0.0,
    ),
    "varaha": dict(
        archetype="quadruped",
        body_col="#6f5848",
        body_dk="#46342a",
        mane_col="#4e3828",
        mane_dk="#322218",
        jhul_col="#b42c2a",
        body_rx=150.0,
        body_ry=76.0,
        head_rx=54.0,
        head_ry=42.0,
        feature="boar_tusks",
        tail_style="curl",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "ram": dict(
        archetype="quadruped",
        body_col="#f0e2c2",
        body_dk="#c8b082",
        mane_col="#e0c28c",
        mane_dk="#a88048",
        jhul_col="#c84228",
        body_rx=136.0,
        body_ry=68.0,
        head_rx=46.0,
        head_ry=38.0,
        feature="ram_horns",
        tail_style="short_tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "mesha": dict(
        archetype="quadruped",
        body_col="#f0e2c2",
        body_dk="#c8b082",
        mane_col="#e0c28c",
        mane_dk="#a88048",
        jhul_col="#c84228",
        body_rx=136.0,
        body_ry=68.0,
        head_rx=46.0,
        head_ry=38.0,
        feature="ram_horns",
        tail_style="short_tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "mahisha": dict(
        archetype="quadruped",
        body_col="#54484e",
        body_dk="#362c32",
        mane_col="#3c3036",
        mane_dk="#2a1d24",
        jhul_col="#9e2a28",
        body_rx=160.0,
        body_ry=78.0,
        head_rx=52.0,
        head_ry=44.0,
        feature="buffalo_horns",
        tail_style="tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "gazelle": dict(
        archetype="quadruped",
        body_col="#cfa068",
        body_dk="#986a38",
        mane_col="#b07c44",
        mane_dk="#724c24",
        jhul_col="#385572",
        body_rx=132.0,
        body_ry=50.0,
        head_rx=40.0,
        head_ry=26.0,
        feature="deer_horns",
        tail_style="short_tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "antelope": dict(
        archetype="quadruped",
        body_col="#6d5444",
        body_dk="#463228",
        mane_col="#584034",
        mane_dk="#36241c",
        jhul_col="#385572",
        body_rx=134.0,
        body_ry=50.0,
        head_rx=40.0,
        head_ry=26.0,
        feature="deer_horns",
        tail_style="short_tuft",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    "ratha": dict(
        archetype="quadruped",
        body_col="#d89c36",
        body_dk="#9e681e",
        mane_col="#c87828",
        mane_dk="#7e4218",
        jhul_col="#c0392b",
        body_rx=150.0,
        body_ry=82.0,
        head_rx=44.0,
        head_ry=30.0,
        feature="ratha_chariot",
        tail_style="flowing",
        foot_kind="hoof",
        default_alt=0.0,
    ),
    # --- AQUATIC / SERPENTINE OVERHEAD ---
    "makara": dict(
        archetype="aquatic",
        body_col="#3f7a5e",
        body_dk="#275240",
        scale_col="#589474",
        scale_hi="#d89c36",
        jhul_col="#b83228",
        body_rx=172.0,
        body_ry=56.0,
        is_tortoise=False,
        default_alt=0.0,
    ),
    "kurma": dict(
        archetype="aquatic",
        body_col="#4a7a5c",
        body_dk="#2d523c",
        scale_col="#c89238",
        scale_hi="#e8b852",
        jhul_col="#b83228",
        body_rx=156.0,
        body_ry=118.0,
        is_tortoise=True,
        default_alt=0.0,
    ),
}


def _is_overhead_view(view="side", camera_pitch_deg=None):
    """Return True when view or camera_pitch_deg requests a 40-60 deg overhead projection."""
    return bpc.is_birdseye_view(view=view, camera_pitch_deg=camera_pitch_deg)


def _resolve_overhead_pitch(view="side", camera_pitch_deg=None, default=50.0):
    """Resolve finite downward camera pitch in [0, 85] degrees via birdseye_projection_core."""
    return bpc.pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=default)


def _overhead_bell(x, y, sc=0.72, swing_deg=0.0):
    """Compact overhead golden temple bell with subtle phase swing."""
    sw = _v_fin(swing_deg, 0.0, -28.0, 28.0)
    sc = _v_fin(sc, 0.72, 0.25, 2.0)
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({sw:.1f}) scale({sc:.2f})">'
        f'<path d="M0 -3 v7" stroke="{GOLD}" stroke-width="3.6"/>'
        f'<path d="M-8 12 Q0 -1 8 12 L11 21 Q0 26 -11 21 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M-4 11 Q-1 5 2 11" fill="none" stroke="#f6e6c4" stroke-width="2.2" opacity=".82"/>'
        f'<circle cx="0" cy="24" r="3.2" fill="#a8721c" stroke="{INK}" stroke-width="1.8"/>'
        f'</g>'
    )


def _overhead_zari_jhul(cam, cx3, cy3, cz3, rx3, ry3, col="#b42c2a", gd=GOLD, phase=0.0, n_bells=6):
    """3D-projected ornate zari jhul saddle-cloth draped across an overhead Vahana back with hanging bells."""
    col = _sanitize_prim_hex(col, "#b42c2a")
    gd = _sanitize_prim_hex(gd, GOLD)
    hi_gd = "#f6d47a"
    dk_c = mix(col, "#2a1d14", 0.34)
    w_rad = 2.0 * math.pi * (_v_fin(phase, 0.0) % 1.0)

    # Bilaterally draped rounded diamond/cushion cloth in 3D space
    pts = []
    n_seg = 16
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        ca, sa = math.cos(a), math.sin(a)
        # Slightly pinched waist and draped side flaps (lower z on outer flanks)
        px3 = cx3 + rx3 * ca
        py3 = cy3 + ry3 * sa
        drape_z = cz3 - (18.0 * abs(sa) ** 1.4)
        pts.append(cam.project(px3, py3, drape_z))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    box = (min(xs), min(ys), max(xs), max(ys))

    o = _lsh(d, 5, 7, 0.24) + part(d, col, box, shade=0.30, light=0.26)
    cid = _nid("ojh")
    # Zari diamond lattice inside jhul
    lat_lines = []
    for k in (-2, -1, 0, 1, 2):
        f_k = k * 0.36
        p1 = cam.project(cx3 - rx3 * 0.92, cy3 + ry3 * f_k, cz3 - 8.0)
        p2 = cam.project(cx3 + rx3 * 0.92, cy3 + ry3 * (f_k + 0.55), cz3 - 8.0)
        p3 = cam.project(cx3 + rx3 * 0.92, cy3 + ry3 * (f_k - 0.55), cz3 - 8.0)
        lat_lines.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}" stroke="{gd}" stroke-width="2.0" opacity=".44"/>')
        lat_lines.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p3[0]:.1f} {p3[1]:.1f}" stroke="{gd}" stroke-width="2.0" opacity=".44"/>')
    o += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})" fill="none">{"".join(lat_lines)}</g>'
    # Double gold hem trim
    o += f'<path d="{d}" fill="none" stroke="{gd}" stroke-width="5.5"/>'
    # Inner gold zari frame
    in_pts = []
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        ca, sa = math.cos(a), math.sin(a)
        in_pts.append(cam.project(cx3 + rx3 * 0.78 * ca, cy3 + ry3 * 0.78 * sa, cz3 - 10.0 * abs(sa)))
    d_in = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in in_pts) + " Z"
    o += f'<path d="{d_in}" fill="none" stroke="{hi_gd}" stroke-width="2.4" opacity=".82"/>'
    # Central dorsal lotus medallion & bolster seat cushion
    mcx, mcy = cam.project(cx3, cy3, cz3 + 4.0)
    mrx, mry = cam.ellipse_radii(rx3 * 0.34, ry3 * 0.34, cz3 + 4.0)
    o += (
        f'<ellipse cx="{mcx:.1f}" cy="{mcy:.1f}" rx="{max(10.0, mrx):.1f}" ry="{max(7.0, mry):.1f}" '
        f'fill="{dk_c}" stroke="{gd}" stroke-width="3.6"/>'
        f'<ellipse cx="{mcx:.1f}" cy="{mcy:.1f}" rx="{max(5.5, mrx * 0.54):.1f}" ry="{max(4.0, mry * 0.54):.1f}" '
        f'fill="{gd}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="{mcx:.1f}" cy="{mcy:.1f}" r="4.0" fill="#4a7a64" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="{mcx - 1.2:.1f}" cy="{mcy - 1.2:.1f}" r="1.4" fill="#faf2dc" stroke="none"/>'
    )
    # Hanging golden temple bells along both visible flanks
    n_side = max(2, int(n_bells) // 2)
    for sgn in (-1.0, 1.0):
        for i in range(n_side):
            frac = -0.62 + 1.24 * (i / max(1, n_side - 1))
            bx, by = cam.project(cx3 + rx3 * frac, cy3 + sgn * ry3 * 0.96, cz3 - 18.0)
            swing = 9.0 * math.sin(w_rad - i * 0.55 + sgn * 0.4)
            o += _overhead_bell(bx, by, sc=0.62, swing_deg=swing)
    return o


def _overhead_avian(species, pitch_deg=50.0, phase=0.0, bank_deg=0.0, pose="idle", altitude_px=None, saddle=True):
    """Archetype 1: Avian Overhead (Garuda, Hamsa, Mayura, Uluka, Pushpaka).
    Swept bilateral wingspan, feather-tip lag, tail-feather fan, crested head, altitude shadow."""
    sp = OVERHEAD_VAHANA_SPECS.get(species, OVERHEAD_VAHANA_SPECS["garuda"])
    pitch = _resolve_overhead_pitch(camera_pitch_deg=pitch_deg, default=50.0)
    p = _v_fin(phase, 0.0) % 1.0
    bank = _v_fin(bank_deg, 0.0, -32.0, 32.0)
    alt = _v_fin(altitude_px, sp.get("default_alt", 85.0), 0.0, 600.0)
    w_rad = 2.0 * math.pi * p
    flap = math.sin(w_rad)
    tip_lag = math.sin(w_rad - 0.15 * 2.0 * math.pi)
    bob_z = -10.0 * flap

    cx0, cy0 = 0.0, -210.0
    cam = bpc.PitchCamera(pitch_deg=pitch, bank_deg=bank, cx=cx0, cy=cy0, scale=1.0)
    # 1. Altitude shadow via bpc.project_altitude_shadow
    sh_info = bpc.project_altitude_shadow(cx0, cy0, altitude_px=alt, pitch_deg=pitch, radius_x=172.0)
    sh_col = bpc.BIRDSEYE_PALETTE["shadow_plum"]
    sh_op = max(0.11, min(0.36, sh_info["opacity"]))
    shadow_svg = (
        f'<g opacity="{sh_op:.3f}" stroke="none">'
        f'<ellipse cx="{sh_info["sx"]:.1f}" cy="{sh_info["sy"]:.1f}" '
        f'rx="{sh_info["rx"] * 0.72:.1f}" ry="{sh_info["ry"] * 0.56:.1f}" fill="{sh_col}"/>'
        f'<ellipse cx="{sh_info["sx"] - 14.0:.1f}" cy="{sh_info["sy"]:.1f}" '
        f'rx="{sh_info["rx"] * 0.34:.1f}" ry="{sh_info["ry"] * 1.38:.1f}" fill="{sh_col}" opacity="0.72"/>'
        f'</g>'
    )

    body_col = _sanitize_prim_hex(sp["body_col"], "#d89238")
    body_dk = _sanitize_prim_hex(sp["body_dk"], "#9c541c")
    wing_col = _sanitize_prim_hex(sp["wing_col"], "#c96b28")
    wing_cov = _sanitize_prim_hex(sp["wing_cov"], "#e6ad4a")
    tip_col = _sanitize_prim_hex(sp["tip_col"], "#8c361a")
    tail_col = _sanitize_prim_hex(sp["tail_col"], "#c96b28")
    head_col = _sanitize_prim_hex(sp["head_col"], "#f4ead6")
    beak_col = _sanitize_prim_hex(sp["beak_col"], "#e09a28")
    crest_col = _sanitize_prim_hex(sp["crest_col"], "#d89c36")
    jhul_col = _sanitize_prim_hex(sp["jhul_col"], "#b83228")

    # 2. Tail-feather fan behind (-x3)
    tail_len = sp["tail_len"]
    spread = sp["tail_spread"] * (1.0 + 0.14 * math.sin(w_rad - 0.4))
    n_tail = 11 if sp.get("ocelli") else 7
    tail_svg = ""
    for i in range(n_tail):
        t_u = (i / max(1, n_tail - 1)) * 2.0 - 1.0  # -1..1
        ang = t_u * 0.62 * spread
        r_len = tail_len * (1.0 - 0.14 * abs(t_u))
        bx, by = cam.project(-sp["body_rx"] * 0.72, t_u * 18.0, 14.0 + bob_z)
        tx3 = -sp["body_rx"] * 0.72 - r_len * math.cos(ang)
        ty3 = t_u * 18.0 + r_len * math.sin(ang) * 1.15
        tz3 = 12.0 + bob_z - 8.0 * abs(t_u) + 6.0 * tip_lag
        tx, ty = cam.project(tx3, ty3, tz3)
        mx, my = (bx + tx) * 0.5, (by + ty) * 0.5
        dx, dy = tx - bx, ty - by
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        fw = 16.0 if sp.get("ocelli") else 13.5
        fcol = tail_col if i % 2 == 0 else mix(tail_col, wing_cov, 0.28)
        fd = (
            f"M{bx:.1f} {by:.1f} Q{mx + nx * fw:.1f} {my + ny * fw:.1f} {tx:.1f} {ty:.1f} "
            f"Q{mx - nx * fw:.1f} {my - ny * fw:.1f} {bx:.1f} {by:.1f} Z"
        )
        tail_svg += f'<path d="{fd}" fill="{fcol}" stroke="{INK}" stroke-width="3.6"/>'
        tail_svg += f'<path d="M{bx:.1f} {by:.1f} L{tx:.1f} {ty:.1f}" stroke="{mix(fcol, "#faf2dc", 0.45)}" stroke-width="1.8" opacity=".68"/>'
        if sp.get("ocelli"):
            ox = bx + (tx - bx) * 0.84
            oy = by + (ty - by) * 0.84
            tail_svg += (
                f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="12.5" ry="9.5" fill="#d89c36" stroke="{INK}" stroke-width="2.2"/>'
                f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="8.0" ry="6.2" fill="#4a7a64" stroke="none"/>'
                f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="4.4" ry="3.4" fill="#385572" stroke="none"/>'
                f'<circle cx="{ox - 1.5:.1f}" cy="{oy - 1.2:.1f}" r="1.6" fill="#faf2dc" stroke="none"/>'
            )

    # 3. Bilateral swept wingspan with 3-tier covert layering & feather-tip lag
    def _build_wing(side_sign):
        span_y = sp["span_y"]
        n_pri = sp.get("n_primaries", 7)
        root_x, root_y = 24.0, side_sign * (sp["body_ry"] * 0.65)
        elbow_x, elbow_y = 48.0, side_sign * (span_y * 0.44)
        wrist_x, wrist_y = 64.0, side_sign * (span_y * 0.78)
        tip_x, tip_y = -18.0, side_sign * span_y
        # Vertical wingbeat + tip phase lag
        z_root = 24.0 + bob_z
        z_elbow = 28.0 + bob_z + 28.0 * flap
        z_wrist = 26.0 + bob_z + 52.0 * flap
        z_tip = 20.0 + bob_z + 64.0 * tip_lag

        p_root = cam.project(root_x, root_y, z_root)
        p_elbow = cam.project(elbow_x, elbow_y, z_elbow)
        p_wrist = cam.project(wrist_x, wrist_y, z_wrist)
        p_tip = cam.project(tip_x, tip_y, z_tip)
        p_trail_mid = cam.project(-58.0, side_sign * (span_y * 0.50), z_elbow - 10.0)
        p_trail_root = cam.project(-72.0, side_sign * (sp["body_ry"] * 0.55), z_root - 6.0)

        w_out = ""
        # Slotted primary flight feathers sweeping smoothly along the trailing edge with tip lag
        for k in range(n_pri):
            u = k / max(1, n_pri - 1)
            bx3 = root_x * (1.0 - u) + wrist_x * u - 18.0 * (1.0 - u)
            by3 = side_sign * (span_y * (0.28 + 0.64 * u))
            bz3 = z_elbow + (z_wrist - z_elbow) * u - 3.0
            # Sweep smoothly outward & backward into a cohesive eagle/peacock pinion fan
            sweep_back = 108.0 - 18.0 * u
            sweep_out = 18.0 + 68.0 * (u ** 1.35)
            tx3 = bx3 - sweep_back
            ty3 = by3 + side_sign * sweep_out
            tz3 = bz3 + 22.0 * tip_lag * (0.35 + 0.65 * u)
            pb = cam.project(bx3, by3, bz3)
            pt = cam.project(tx3, ty3, tz3)
            mx, my = (pb[0] + pt[0]) * 0.5, (pb[1] + pt[1]) * 0.5
            dx, dy = pt[0] - pb[0], pt[1] - pb[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            fw = 17.0 - 3.2 * u
            fcol = tip_col if k >= n_pri - 3 else wing_col
            fd = (
                f"M{pb[0]:.1f} {pb[1]:.1f} Q{mx + nx * fw:.1f} {my + ny * fw:.1f} {pt[0]:.1f} {pt[1]:.1f} "
                f"Q{mx - nx * fw:.1f} {my - ny * fw:.1f} {pb[0]:.1f} {pb[1]:.1f} Z"
            )
            w_out += f'<path d="{fd}" fill="{fcol}" stroke="{INK}" stroke-width="3.4"/>'
            w_out += f'<path d="M{pb[0]:.1f} {pb[1]:.1f} L{pt[0]:.1f} {pt[1]:.1f}" stroke="{mix(fcol, "#faf2dc", 0.42)}" stroke-width="1.6" opacity=".62"/>'

        # Main wing membrane & secondary covert sheet
        wing_d = (
            f"M{p_root[0]:.1f} {p_root[1]:.1f} "
            f"Q{p_elbow[0]:.1f} {p_elbow[1]:.1f} {p_wrist[0]:.1f} {p_wrist[1]:.1f} "
            f"Q{(p_wrist[0] + p_tip[0]) * 0.5:.1f} {(p_wrist[1] + p_tip[1]) * 0.5:.1f} {p_tip[0]:.1f} {p_tip[1]:.1f} "
            f"Q{p_trail_mid[0]:.1f} {p_trail_mid[1]:.1f} {p_trail_root[0]:.1f} {p_trail_root[1]:.1f} Z"
        )
        wxs = [p_root[0], p_elbow[0], p_wrist[0], p_tip[0], p_trail_mid[0], p_trail_root[0]]
        wys = [p_root[1], p_elbow[1], p_wrist[1], p_tip[1], p_trail_mid[1], p_trail_root[1]]
        w_out += part(wing_d, wing_col, (min(wxs), min(wys), max(wxs), max(wys)), shade=0.26, light=0.30)

        # Tier-2 sunlit shoulder coverts (scalloped feather arcs)
        p_cov_mid = cam.project(16.0, side_sign * (span_y * 0.46), z_elbow + 4.0)
        p_cov_out = cam.project(22.0, side_sign * (span_y * 0.72), z_wrist + 3.0)
        p_cov_back = cam.project(-28.0, side_sign * (span_y * 0.36), z_root + 2.0)
        cov_d = (
            f"M{p_root[0]:.1f} {p_root[1]:.1f} Q{p_elbow[0]:.1f} {p_elbow[1]:.1f} {p_cov_out[0]:.1f} {p_cov_out[1]:.1f} "
            f"Q{p_cov_mid[0]:.1f} {p_cov_mid[1]:.1f} {p_cov_back[0]:.1f} {p_cov_back[1]:.1f} Z"
        )
        w_out += f'<path d="{cov_d}" fill="{wing_cov}" stroke="{INK}" stroke-width="4.0"/>'
        # Leading-edge warm-ivory sunlit rim highlight
        w_out += f'<path d="M{p_root[0]:.1f} {p_root[1]:.1f} Q{p_elbow[0]:.1f} {p_elbow[1]:.1f} {p_wrist[0]:.1f} {p_wrist[1]:.1f}" fill="none" stroke="#faf2dc" stroke-width="4.2" opacity=".72" stroke-linecap="round"/>'
        return w_out

    # Depth order wings by camera y3 (far wing -1 first, near wing +1 second)
    wings_far = _build_wing(-1.0)
    wings_near = _build_wing(1.0)

    # 4. Sculpted dorsal torso
    brx, bry = sp["body_rx"], sp["body_ry"]
    bpts = [cam.project(brx * math.cos(a), bry * math.sin(a), 26.0 + bob_z - 8.0 * abs(math.sin(a))) for a in [2.0 * math.pi * i / 16 for i in range(16)]]
    body_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in bpts) + " Z"
    bxs = [q[0] for q in bpts]
    bys = [q[1] for q in bpts]
    torso_svg = _lsh(body_d, 5, 7, 0.22) + part(body_d, body_col, (min(bxs), min(bys), max(bxs), max(bys)), shade=0.28, light=0.32)
    # Dorsal ridge highlight
    sp0 = cam.project(-brx * 0.65, 0.0, 34.0 + bob_z)
    sp1 = cam.project(brx * 0.65, 0.0, 36.0 + bob_z)
    torso_svg += f'<path d="M{sp0[0]:.1f} {sp0[1]:.1f} L{sp1[0]:.1f} {sp1[1]:.1f}" stroke="{mix(body_col, "#faf2dc", 0.52)}" stroke-width="6.0" opacity=".55" stroke-linecap="round"/>'

    # 5. Ornate saddle / zari jhul on dorsal back
    saddle_svg = ""
    if sp.get("is_vimana"):
        # Pushpaka golden lotus-pavilion roof over swan deck
        vcx, vcy = cam.project(0.0, 0.0, 42.0 + bob_z)
        vrx, vry = cam.ellipse_radii(118.0, 74.0, 42.0 + bob_z)
        saddle_svg += (
            f'<ellipse cx="{vcx:.1f}" cy="{vcy:.1f}" rx="{vrx:.1f}" ry="{vry:.1f}" fill="#e6b03c" stroke="{INK}" stroke-width="5.5"/>'
            f'<ellipse cx="{vcx:.1f}" cy="{vcy:.1f}" rx="{vrx * 0.72:.1f}" ry="{vry * 0.72:.1f}" fill="#c0392b" stroke="{GOLD}" stroke-width="4.2"/>'
            f'<circle cx="{vcx:.1f}" cy="{vcy - 8.0:.1f}" r="18.0" fill="#f6d47a" stroke="{INK}" stroke-width="3.6"/>'
        )
    elif saddle:
        saddle_svg = _overhead_zari_jhul(cam, -6.0, 0.0, 36.0 + bob_z, brx * 0.56, bry * 0.88, col=jhul_col, phase=p, n_bells=4)

    # 6. Crested head & neck extending forward (+x3)
    nlen = sp["neck_len"]
    p_n0 = cam.project(brx * 0.68, 0.0, 28.0 + bob_z)
    p_n1 = cam.project(brx * 0.68 + nlen * 0.55, 0.0, 44.0 + bob_z)
    p_hd = cam.project(brx * 0.68 + nlen, 0.0, 52.0 + bob_z)
    neck_svg = (
        f'<path d="M{p_n0[0]:.1f} {p_n0[1]:.1f} Q{p_n1[0]:.1f} {p_n1[1]:.1f} {p_hd[0]:.1f} {p_hd[1]:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="36" stroke-linecap="round"/>'
        f'<path d="M{p_n0[0]:.1f} {p_n0[1]:.1f} Q{p_n1[0]:.1f} {p_n1[1]:.1f} {p_hd[0]:.1f} {p_hd[1]:.1f}" '
        f'fill="none" stroke="{head_col}" stroke-width="25" stroke-linecap="round"/>'
    )
    # Golden neck collar
    p_col = cam.project(brx * 0.78, 0.0, 34.0 + bob_z)
    neck_svg += f'<ellipse cx="{p_col[0]:.1f}" cy="{p_col[1]:.1f}" rx="12" ry="18" fill="none" stroke="{GOLD}" stroke-width="6"/>'
    # Head + beak + crest
    hrx, hry = cam.ellipse_radii(34.0 if not sp.get("owl_disc") else 40.0, 26.0 if not sp.get("owl_disc") else 36.0, 52.0 + bob_z)
    p_bk_tip = cam.project(brx * 0.68 + nlen + 46.0, 0.0, 48.0 + bob_z)
    p_bk_l = cam.project(brx * 0.68 + nlen + 16.0, -14.0, 52.0 + bob_z)
    p_bk_r = cam.project(brx * 0.68 + nlen + 16.0, 14.0, 52.0 + bob_z)
    head_svg = (
        f'<path d="M{p_bk_l[0]:.1f} {p_bk_l[1]:.1f} Q{p_bk_tip[0]:.1f} {p_bk_tip[1] - 4.0:.1f} {p_bk_tip[0]:.1f} {p_bk_tip[1]:.1f} '
        f'Q{p_bk_tip[0] - 8.0:.1f} {p_bk_tip[1] + 6.0:.1f} {p_bk_r[0]:.1f} {p_bk_r[1]:.1f} Z" fill="{beak_col}" stroke="{INK}" stroke-width="4.2"/>'
        f'<ellipse cx="{p_hd[0]:.1f}" cy="{p_hd[1]:.1f}" rx="{max(16.0, hrx):.1f}" ry="{max(12.0, hry):.1f}" fill="{head_col}" stroke="{INK}" stroke-width="5.2"/>'
    )
    # Eyes (bilateral overhead glint)
    for esgn in (-1.0, 1.0):
        ex, ey = cam.project(brx * 0.68 + nlen + 10.0, esgn * 15.0, 56.0 + bob_z)
        head_svg += (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="5.5" fill="#e8a21e" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{ex + 1.0:.1f}" cy="{ey:.1f}" r="2.6" fill="#2a1d14" stroke="none"/>'
            f'<circle cx="{ex - 1.2:.1f}" cy="{ey - 1.4:.1f}" r="1.4" fill="#faf2dc" stroke="none"/>'
        )
    # Species crest / crown
    if sp.get("owl_disc"):
        for esgn in (-1.0, 1.0):
            t0 = cam.project(brx * 0.68 + nlen - 6.0, esgn * 22.0, 58.0 + bob_z)
            t1 = cam.project(brx * 0.68 + nlen - 30.0, esgn * 36.0, 68.0 + bob_z)
            head_svg += f'<path d="M{t0[0]:.1f} {t0[1]:.1f} L{t1[0]:.1f} {t1[1]:.1f}" stroke="{crest_col}" stroke-width="7.5" stroke-linecap="round"/>'
    else:
        for ci in (-1, 0, 1):
            c0 = cam.project(brx * 0.68 + nlen - 8.0, ci * 8.0, 58.0 + bob_z)
            c1 = cam.project(brx * 0.68 + nlen - 34.0 - (6.0 if ci == 0 else 0.0), ci * 18.0, 74.0 + bob_z)
            head_svg += (
                f'<path d="M{c0[0]:.1f} {c0[1]:.1f} L{c1[0]:.1f} {c1[1]:.1f}" stroke="{crest_col}" stroke-width="4.5" stroke-linecap="round"/>'
                f'<circle cx="{c1[0]:.1f}" cy="{c1[1]:.1f}" r="5.0" fill="{crest_col}" stroke="{INK}" stroke-width="2.2"/>'
            )

    seat_xy = cam.project(-6.0, 0.0, 42.0 + bob_z)
    svg_body = (
        f'<g data-view="overhead" data-archetype="avian" data-species="{species}" data-pitch="{pitch:.1f}">'
        + shadow_svg + tail_svg + wings_far + torso_svg + wings_near + saddle_svg + neck_svg + head_svg
        + '</g>'
    )
    return svg_body, (round(seat_xy[0], 1), round(seat_xy[1], 1))


def _overhead_quadruped(species, pitch_deg=50.0, phase=0.0, bank_deg=0.0, pose="idle", altitude_px=None):
    """Archetype 2: Quadruped Overhead (Nandi, Simha, Airavata, Ashva, Mushika, Varaha, Mesha, Mahisha, Gazelle, Antelope, Ratha).
    Dorsal spine, horns/tusks/mane, zari jhul saddle-cloth, hanging bells, coordinated 4-leg gait sway."""
    sp = OVERHEAD_VAHANA_SPECS.get(species, OVERHEAD_VAHANA_SPECS["lion"])
    pitch = _resolve_overhead_pitch(camera_pitch_deg=pitch_deg, default=50.0)
    p = _v_fin(phase, 0.0) % 1.0
    bank = _v_fin(bank_deg, 0.0, -28.0, 28.0)
    alt = _v_fin(altitude_px, sp.get("default_alt", 0.0), 0.0, 600.0)
    w_rad = 2.0 * math.pi * p
    sway_y = 10.0 * math.sin(w_rad)
    bob_z = 6.0 * abs(math.sin(w_rad))

    cx0, cy0 = 0.0, -185.0
    cam = bpc.PitchCamera(pitch_deg=pitch, bank_deg=bank, cx=cx0, cy=cy0, scale=1.0)

    # 1. Ground / altitude shadow via bpc.project_altitude_shadow
    sh_info = bpc.project_altitude_shadow(cx0, cy0, altitude_px=alt, pitch_deg=pitch, radius_x=sp["body_rx"] * 1.15)
    sh_col = bpc.BIRDSEYE_PALETTE["shadow_umber"]
    shadow_svg = (
        f'<ellipse cx="{sh_info["sx"]:.1f}" cy="{sh_info["sy"] + 16.0:.1f}" '
        f'rx="{sh_info["rx"]:.1f}" ry="{sh_info["ry"]:.1f}" '
        f'fill="{sh_col}" opacity="{max(0.14, min(0.36, sh_info["opacity"])):.3f}" stroke="none"/>'
    )

    body_col = _sanitize_prim_hex(sp["body_col"], "#d9a05a")
    body_dk = _sanitize_prim_hex(sp["body_dk"], "#a86a2c")
    mane_col = _sanitize_prim_hex(sp["mane_col"], "#c8742a")
    mane_dk = _sanitize_prim_hex(sp["mane_dk"], "#7e3f18")
    jhul_col = _sanitize_prim_hex(sp["jhul_col"], "#b42c2a")
    brx, bry = sp["body_rx"], sp["body_ry"]
    feat = sp.get("feature", "mane")

    # 2. Coordinated 4-leg gait sway (far pair y3<0, near pair y3>0)
    leg_phases = (0.0, 0.50, 0.25, 0.75)  # FL, FR, HL, HR
    leg_anchors = (
        (brx * 0.56, -bry * 0.82),
        (brx * 0.56, bry * 0.82),
        (-brx * 0.58, -bry * 0.80),
        (-brx * 0.58, bry * 0.80),
    )
    legs_far = ""
    legs_near = ""
    stride_amp = 32.0 if pose != "idle" else 22.0
    for idx, ((lx, ly), lp) in enumerate(zip(leg_anchors, leg_phases)):
        lw = 2.0 * math.pi * ((p + lp) % 1.0)
        sx_step = stride_amp * math.sin(lw)
        lift_z = max(0.0, 18.0 * math.cos(lw))
        p_hip = cam.project(lx, ly + sway_y * 0.4, 24.0 + bob_z)
        p_foot = cam.project(lx + sx_step, ly * 1.18 + sway_y * 0.2, lift_z)
        lcol = body_dk if ly < 0 else body_col
        foot_w = 24.0 if sp.get("foot_kind") == "pillar" else 16.0
        lsvg = (
            f'<path d="M{p_hip[0]:.1f} {p_hip[1]:.1f} L{p_foot[0]:.1f} {p_foot[1]:.1f}" '
            f'stroke="{INK}" stroke-width="{foot_w + 9:.1f}" stroke-linecap="round"/>'
            f'<path d="M{p_hip[0]:.1f} {p_hip[1]:.1f} L{p_foot[0]:.1f} {p_foot[1]:.1f}" '
            f'stroke="{lcol}" stroke-width="{foot_w:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{p_foot[0]:.1f}" cy="{p_foot[1]:.1f}" r="{foot_w * 0.54:.1f}" fill="{mix(lcol, "#2a1d14", 0.35)}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="{p_foot[0]:.1f}" cy="{p_foot[1]:.1f}" r="{foot_w * 0.36:.1f}" fill="none" stroke="{GOLD}" stroke-width="2.4"/>'
        )
        if ly < 0:
            legs_far += lsvg
        else:
            legs_near += lsvg

    # 3. Tail with sinusoidal whip behind (-x3)
    tail_style = sp.get("tail_style", "tuft")
    t0 = cam.project(-brx * 0.92, sway_y * 0.5, 32.0 + bob_z)
    t1 = cam.project(-brx * 1.32, sway_y * 0.8 + 26.0 * math.sin(w_rad - 0.6), 22.0 + bob_z)
    t2 = cam.project(-brx * (1.72 if tail_style in ("whip", "flowing") else 1.56), -24.0 * math.sin(w_rad - 1.1), 16.0 + bob_z)
    tw = 16.0 if tail_style == "flowing" else (9.0 if tail_style == "whip" else 11.0)
    tcol = mane_col if tail_style == "flowing" else body_col
    tail_svg = (
        f'<path d="M{t0[0]:.1f} {t0[1]:.1f} Q{t1[0]:.1f} {t1[1]:.1f} {t2[0]:.1f} {t2[1]:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="{tw + 7:.1f}" stroke-linecap="round"/>'
        f'<path d="M{t0[0]:.1f} {t0[1]:.1f} Q{t1[0]:.1f} {t1[1]:.1f} {t2[0]:.1f} {t2[1]:.1f}" '
        f'fill="none" stroke="{tcol}" stroke-width="{tw:.1f}" stroke-linecap="round"/>'
    )
    if tail_style in ("tuft", "short_tuft"):
        tail_svg += f'<ellipse cx="{t2[0]:.1f}" cy="{t2[1]:.1f}" rx="15" ry="10" fill="{mane_dk}" stroke="{INK}" stroke-width="3.6"/>'

    # 4. Sculpted dorsal torso & spine
    bpts = []
    for i in range(18):
        a = 2.0 * math.pi * i / 18
        ca, sa = math.cos(a), math.sin(a)
        # Subtle muscular shoulder/haunch swell
        swell = 1.0 + 0.08 * math.cos(2.0 * a)
        px3 = brx * ca
        py3 = bry * sa * swell + sway_y * (0.4 + 0.4 * ca)
        pz3 = 36.0 + bob_z - 12.0 * abs(sa)
        bpts.append(cam.project(px3, py3, pz3))
    body_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in bpts) + " Z"
    bxs = [q[0] for q in bpts]
    bys = [q[1] for q in bpts]
    torso_svg = _lsh(body_d, 6, 8, 0.24) + part(body_d, body_col, (min(bxs), min(bys), max(bxs), max(bys)), shade=0.30, light=0.30)
    # Dorsal spine highlight ridge
    s_a = cam.project(-brx * 0.76, sway_y * 0.2, 46.0 + bob_z)
    s_m = cam.project(0.0, sway_y * 0.5, 50.0 + bob_z)
    s_b = cam.project(brx * 0.76, sway_y * 0.8, 48.0 + bob_z)
    torso_svg += f'<path d="M{s_a[0]:.1f} {s_a[1]:.1f} Q{s_m[0]:.1f} {s_m[1]:.1f} {s_b[0]:.1f} {s_b[1]:.1f}" fill="none" stroke="{mix(body_col, "#faf2dc", 0.48)}" stroke-width="7.5" opacity=".56" stroke-linecap="round"/>'
    # Nandi sacred zebu shoulder hump
    if feat == "bull_horns":
        h_c = cam.project(brx * 0.42, sway_y * 0.65, 58.0 + bob_z)
        hrx_h, hry_h = cam.ellipse_radii(34.0, 28.0, 58.0 + bob_z)
        torso_svg += f'<ellipse cx="{h_c[0]:.1f}" cy="{h_c[1]:.1f}" rx="{hrx_h:.1f}" ry="{hry_h:.1f}" fill="{mix(body_col, "#faf2dc", 0.25)}" stroke="{INK}" stroke-width="4.5"/>'

    # 5. Zari jhul saddle-cloth & hanging bells
    jhul_svg = _overhead_zari_jhul(cam, -8.0, sway_y * 0.45, 48.0 + bob_z, brx * 0.56, bry * 0.96, col=jhul_col, phase=p, n_bells=6)
    if feat == "mouse_ears":
        # Mushika embroidered modak pouch beside saddle
        mp_x, mp_y = cam.project(-42.0, bry * 0.72 + sway_y * 0.3, 44.0 + bob_z)
        jhul_svg += _modak_pouch(mp_x, mp_y, sc=0.52)
    elif feat == "ratha_chariot":
        # Overhead golden chariot canopy frame & twin chariot wheels
        for wsgn in (-1.0, 1.0):
            wx, wy = cam.project(-18.0, wsgn * (bry + 24.0), 22.0)
            jhul_svg += f'<ellipse cx="{wx:.1f}" cy="{wy:.1f}" rx="42" ry="12" fill="{GOLD}" stroke="{INK}" stroke-width="4.8"/>'

    # 6. Head + species-specific horns / tusks / mane / ears
    hx3 = brx * 0.96 + sp["head_rx"] * 0.45
    hy3 = sway_y * 0.85
    hz3 = 48.0 + bob_z
    ph = cam.project(hx3, hy3, hz3)
    hrx, hry = cam.ellipse_radii(sp["head_rx"], sp["head_ry"], hz3)

    head_back = ""
    head_front = ""
    # Mane (Simha / Narasimhi)
    if feat == "mane":
        m_c = cam.project(brx * 0.78, sway_y * 0.75, 46.0 + bob_z)
        for mi in range(14):
            ma = 2.0 * math.pi * mi / 14.0
            r_out = 78.0 + 10.0 * math.sin(mi * 2.1)
            mp0 = cam.project(brx * 0.78 + 38.0 * math.cos(ma - 0.18), sway_y * 0.75 + 38.0 * math.sin(ma - 0.18), 44.0 + bob_z)
            mp1 = cam.project(brx * 0.78 + r_out * math.cos(ma), sway_y * 0.75 + r_out * math.sin(ma), 48.0 + bob_z)
            mp2 = cam.project(brx * 0.78 + 38.0 * math.cos(ma + 0.18), sway_y * 0.75 + 38.0 * math.sin(ma + 0.18), 44.0 + bob_z)
            mcol = mane_dk if mi % 2 == 0 else mane_col
            head_back += f'<path d="M{mp0[0]:.1f} {mp0[1]:.1f} Q{mp1[0]:.1f} {mp1[1]:.1f} {mp2[0]:.1f} {mp2[1]:.1f} Z" fill="{mcol}" stroke="{INK}" stroke-width="3.6"/>'
    # Airavata fanning ears + 4 curved ivory tusks + trunk + golden nettipattam
    elif feat == "tusks_ears":
        ear_flap = 8.0 * math.sin(w_rad)
        for sgn in (-1.0, 1.0):
            e0 = cam.project(hx3 - 18.0, hy3 + sgn * 36.0, hz3 + 4.0)
            e1 = cam.project(hx3 - 48.0, hy3 + sgn * (112.0 + ear_flap), hz3 + 8.0)
            e2 = cam.project(hx3 + 12.0, hy3 + sgn * (96.0 + ear_flap), hz3 - 2.0)
            head_back += (
                f'<path d="M{e0[0]:.1f} {e0[1]:.1f} Q{e1[0]:.1f} {e1[1]:.1f} {e2[0]:.1f} {e2[1]:.1f} Z" '
                f'fill="{body_col}" stroke="{INK}" stroke-width="4.8"/>'
                f'<path d="M{e0[0]:.1f} {e0[1]:.1f} Q{(e1[0] + e2[0]) * 0.5:.1f} {(e1[1] + e2[1]) * 0.5:.1f} {e2[0]:.1f} {e2[1]:.1f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="3.2" opacity=".82"/>'
            )
            # Twin tusks per side (4 tusks total!)
            for t_idx, (t_off, t_len) in enumerate(((16.0, 72.0), (28.0, 56.0))):
                tk0 = cam.project(hx3 + 28.0, hy3 + sgn * t_off, hz3 - 10.0)
                tk1 = cam.project(hx3 + 28.0 + t_len * 0.65, hy3 + sgn * (t_off + 16.0), hz3 - 6.0)
                tk2 = cam.project(hx3 + 28.0 + t_len, hy3 + sgn * (t_off + 6.0), hz3 + 10.0)
                head_back += (
                    f'<path d="M{tk0[0]:.1f} {tk0[1]:.1f} Q{tk1[0]:.1f} {tk1[1]:.1f} {tk2[0]:.1f} {tk2[1]:.1f}" '
                    f'fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
                    f'<path d="M{tk0[0]:.1f} {tk0[1]:.1f} Q{tk1[0]:.1f} {tk1[1]:.1f} {tk2[0]:.1f} {tk2[1]:.1f}" '
                    f'fill="none" stroke="#faf2dc" stroke-width="8.5" stroke-linecap="round"/>'
                )
        # Curving trunk
        tr0 = cam.project(hx3 + 44.0, hy3, hz3 - 6.0)
        tr1 = cam.project(hx3 + 98.0, hy3 + 10.0 * math.sin(w_rad), hz3 - 18.0)
        tr2 = cam.project(hx3 + 116.0, hy3 + 24.0 * math.sin(w_rad), hz3 - 4.0)
        head_front += (
            f'<path d="M{tr0[0]:.1f} {tr0[1]:.1f} Q{tr1[0]:.1f} {tr1[1]:.1f} {tr2[0]:.1f} {tr2[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M{tr0[0]:.1f} {tr0[1]:.1f} Q{tr1[0]:.1f} {tr1[1]:.1f} {tr2[0]:.1f} {tr2[1]:.1f}" '
            f'fill="none" stroke="{body_col}" stroke-width="19" stroke-linecap="round"/>'
        )
        # Golden nettipattam forehead plate
        np_p = cam.project(hx3 + 14.0, hy3, hz3 + 14.0)
        head_front += (
            f'<ellipse cx="{np_p[0]:.1f}" cy="{np_p[1]:.1f}" rx="20" ry="14" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="{np_p[0]:.1f}" cy="{np_p[1]:.1f}" r="5.0" fill="#c84228" stroke="{INK}" stroke-width="1.8"/>'
        )
    # Horns (Nandi, Mahisha, Mesha/Ram, Gazelle/Antelope)
    elif feat in ("bull_horns", "buffalo_horns", "ram_horns", "deer_horns"):
        h_span = 98.0 if feat == "buffalo_horns" else (74.0 if feat == "bull_horns" else 64.0)
        h_col = "#4a3832" if feat in ("buffalo_horns", "deer_horns") else ("#d8a448" if feat == "ram_horns" else "#e8d6b4")
        for sgn in (-1.0, 1.0):
            hn0 = cam.project(hx3 - 8.0, hy3 + sgn * 18.0, hz3 + 10.0)
            hn1 = cam.project(hx3 - (22.0 if feat == "buffalo_horns" else 4.0), hy3 + sgn * h_span, hz3 + 18.0)
            hn2 = cam.project(hx3 + (34.0 if feat != "ram_horns" else -16.0), hy3 + sgn * (h_span * 0.72), hz3 + 26.0)
            head_front += (
                f'<path d="M{hn0[0]:.1f} {hn0[1]:.1f} Q{hn1[0]:.1f} {hn1[1]:.1f} {hn2[0]:.1f} {hn2[1]:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                f'<path d="M{hn0[0]:.1f} {hn0[1]:.1f} Q{hn1[0]:.1f} {hn1[1]:.1f} {hn2[0]:.1f} {hn2[1]:.1f}" '
                f'fill="none" stroke="{h_col}" stroke-width="10" stroke-linecap="round"/>'
                f'<circle cx="{hn2[0]:.1f}" cy="{hn2[1]:.1f}" r="4.5" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
            )
    # Mushika large rounded mouse ears + whiskers
    elif feat == "mouse_ears":
        for sgn in (-1.0, 1.0):
            ec = cam.project(hx3 - 14.0, hy3 + sgn * 42.0, hz3 + 12.0)
            head_front += (
                f'<circle cx="{ec[0]:.1f}" cy="{ec[1]:.1f}" r="22" fill="{body_col}" stroke="{INK}" stroke-width="4.4"/>'
                f'<circle cx="{ec[0] + 2.0:.1f}" cy="{ec[1]:.1f}" r="13" fill="#e4a6a0" stroke="none"/>'
            )
            for wi in (-1, 0, 1):
                w0 = cam.project(hx3 + 30.0, hy3 + sgn * 14.0, hz3 - 4.0)
                w1 = cam.project(hx3 + 58.0 + wi * 8.0, hy3 + sgn * (54.0 + wi * 10.0), hz3 - 8.0)
                head_front += f'<path d="M{w0[0]:.1f} {w0[1]:.1f} L{w1[0]:.1f} {w1[1]:.1f}" stroke="{INK}" stroke-width="2.2" opacity=".78"/>'
    # Varaha tusks + bristled dorsal crest
    elif feat == "boar_tusks":
        for sgn in (-1.0, 1.0):
            tk0 = cam.project(hx3 + 22.0, hy3 + sgn * 18.0, hz3 - 4.0)
            tk1 = cam.project(hx3 + 56.0, hy3 + sgn * 42.0, hz3 + 12.0)
            head_front += (
                f'<path d="M{tk0[0]:.1f} {tk0[1]:.1f} Q{tk1[0]:.1f} {tk1[1]:.1f} {tk1[0] - 6.0:.1f} {tk1[1] - 10.0:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
                f'<path d="M{tk0[0]:.1f} {tk0[1]:.1f} Q{tk1[0]:.1f} {tk1[1]:.1f} {tk1[0] - 6.0:.1f} {tk1[1] - 10.0:.1f}" '
                f'fill="none" stroke="#faf2dc" stroke-width="7.5" stroke-linecap="round"/>'
            )
    # Ashva / Ratha flowing dorsal mane ribbon
    elif feat in ("horse_mane", "ratha_chariot"):
        mn0 = cam.project(brx * 0.45, sway_y * 0.55, 52.0 + bob_z)
        mn1 = cam.project(brx * 0.85, sway_y * 0.78 + 14.0 * math.sin(w_rad), 56.0 + bob_z)
        mn2 = cam.project(hx3 - 6.0, hy3 + 6.0, hz3 + 12.0)
        head_front += (
            f'<path d="M{mn0[0]:.1f} {mn0[1]:.1f} Q{mn1[0]:.1f} {mn1[1]:.1f} {mn2[0]:.1f} {mn2[1]:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M{mn0[0]:.1f} {mn0[1]:.1f} Q{mn1[0]:.1f} {mn1[1]:.1f} {mn2[0]:.1f} {mn2[1]:.1f}" '
            f'fill="none" stroke="{mane_col}" stroke-width="11" stroke-linecap="round"/>'
        )

    head_core = (
        f'<ellipse cx="{ph[0]:.1f}" cy="{ph[1]:.1f}" rx="{max(18.0, hrx):.1f}" ry="{max(14.0, hry):.1f}" '
        f'fill="{body_col}" stroke="{INK}" stroke-width="5.2"/>'
        f'<ellipse cx="{ph[0] - 4.0:.1f}" cy="{ph[1] - 3.0:.1f}" rx="{max(9.0, hrx * 0.54):.1f}" ry="{max(6.0, hry * 0.48):.1f}" '
        f'fill="{mix(body_col, "#faf2dc", 0.34)}" stroke="none" opacity=".55"/>'
    )
    # Overhead expressive eyes + sacred tilak
    for esgn in (-1.0, 1.0):
        ex, ey = cam.project(hx3 + sp["head_rx"] * 0.25, hy3 + esgn * sp["head_ry"] * 0.48, hz3 + 8.0)
        head_core += (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="5.0" fill="#d89228" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{ex + 0.8:.1f}" cy="{ey:.1f}" r="2.4" fill="#2a1d14" stroke="none"/>'
            f'<circle cx="{ex - 1.0:.1f}" cy="{ey - 1.2:.1f}" r="1.2" fill="#faf2dc" stroke="none"/>'
        )

    seat_xy = cam.project(-8.0, sway_y * 0.45, 56.0 + bob_z)
    svg_body = (
        f'<g data-view="overhead" data-archetype="quadruped" data-species="{species}" data-pitch="{pitch:.1f}">'
        + shadow_svg + tail_svg + legs_far + torso_svg + legs_near + jhul_svg + head_back + head_core + head_front
        + '</g>'
    )
    return svg_body, (round(seat_xy[0], 1), round(seat_xy[1], 1))


def _overhead_aquatic(species, pitch_deg=50.0, phase=0.0, bank_deg=0.0, pose="idle", altitude_px=0.0):
    """Archetype 3: Aquatic / Serpentine Overhead (Makara, Kurma).
    Sinusoidal dorsal wave, golden-jade scales/carapace, finned tail, warm-jade/parchment wake ripples."""
    sp = OVERHEAD_VAHANA_SPECS.get(species, OVERHEAD_VAHANA_SPECS["makara"])
    pitch = _resolve_overhead_pitch(camera_pitch_deg=pitch_deg, default=50.0)
    p = _v_fin(phase, 0.0) % 1.0
    bank = _v_fin(bank_deg, 0.0, -24.0, 24.0)
    alt = _v_fin(altitude_px, 0.0, 0.0, 400.0)
    w_rad = 2.0 * math.pi * p

    cx0, cy0 = 0.0, -185.0
    cam = bpc.PitchCamera(pitch_deg=pitch, bank_deg=bank, cx=cx0, cy=cy0, scale=1.0)

    body_col = _sanitize_prim_hex(sp["body_col"], "#3f7a5e")
    body_dk = _sanitize_prim_hex(sp["body_dk"], "#275240")
    scale_col = _sanitize_prim_hex(sp["scale_col"], "#589474")
    scale_hi = _sanitize_prim_hex(sp["scale_hi"], "#d89c36")
    jhul_col = _sanitize_prim_hex(sp["jhul_col"], "#b83228")

    # 1. Warm-jade & parchment water wake ripples + subsurface shadow (zero cold cyan!)
    sh_info = bpc.project_altitude_shadow(cx0, cy0, altitude_px=alt, pitch_deg=pitch, radius_x=185.0)
    r_pulse = 1.0 + 0.05 * math.sin(w_rad)
    wake_svg = (
        f'<ellipse cx="{sh_info["sx"]:.1f}" cy="{sh_info["sy"]:.1f}" rx="{sh_info["rx"] * 1.18 * r_pulse:.1f}" ry="{sh_info["ry"] * 1.18 * r_pulse:.1f}" '
        f'fill="#6b8f7a" opacity=".22" stroke="none"/>'
        f'<ellipse cx="{sh_info["sx"]:.1f}" cy="{sh_info["sy"]:.1f}" rx="{sh_info["rx"] * 1.08 * r_pulse:.1f}" ry="{sh_info["ry"] * 1.08 * r_pulse:.1f}" '
        f'fill="none" stroke="#8aa892" stroke-width="3.4" opacity=".62" stroke-dasharray="32 16"/>'
        f'<ellipse cx="{sh_info["sx"]:.1f}" cy="{sh_info["sy"]:.1f}" rx="{sh_info["rx"] * 0.88:.1f}" ry="{sh_info["ry"] * 0.88:.1f}" '
        f'fill="none" stroke="#f4ead6" stroke-width="2.6" opacity=".68"/>'
    )

    if sp.get("is_tortoise"):
        # --- KURMA (Cosmic Sacred Tortoise Overhead) ---
        brx, bry = sp["body_rx"], sp["body_ry"]
        sway = 6.0 * math.sin(w_rad)
        # 4 paddling/striding tortoise flippers
        flippers = ""
        for idx, (fx, fy, fp) in enumerate(((brx * 0.62, -bry * 0.68, 0.0), (brx * 0.62, bry * 0.68, 0.5), (-brx * 0.62, -bry * 0.66, 0.25), (-brx * 0.62, bry * 0.66, 0.75))):
            fw = 2.0 * math.pi * ((p + fp) % 1.0)
            p0 = cam.project(fx, fy, 12.0)
            p1 = cam.project(fx + 26.0 * math.sin(fw), fy * 1.38, 6.0)
            flippers += (
                f'<path d="M{p0[0]:.1f} {p0[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f}" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
                f'<path d="M{p0[0]:.1f} {p0[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f}" stroke="{body_col}" stroke-width="24" stroke-linecap="round"/>'
            )
        # Short tail + crested tortoise head
        pt0 = cam.project(-brx * 0.92, 0.0, 12.0)
        pt1 = cam.project(-brx * 1.24, 10.0 * math.sin(w_rad), 8.0)
        tail_svg = f'<path d="M{pt0[0]:.1f} {pt0[1]:.1f} L{pt1[0]:.1f} {pt1[1]:.1f}" stroke="{INK}" stroke-width="18" stroke-linecap="round"/><path d="M{pt0[0]:.1f} {pt0[1]:.1f} L{pt1[0]:.1f} {pt1[1]:.1f}" stroke="{body_col}" stroke-width="11" stroke-linecap="round"/>'
        ph0 = cam.project(brx * 0.88, 0.0, 18.0)
        ph1 = cam.project(brx * 1.34, sway, 24.0)
        head_svg = (
            f'<path d="M{ph0[0]:.1f} {ph0[1]:.1f} L{ph1[0]:.1f} {ph1[1]:.1f}" stroke="{INK}" stroke-width="36" stroke-linecap="round"/>'
            f'<path d="M{ph0[0]:.1f} {ph0[1]:.1f} L{ph1[0]:.1f} {ph1[1]:.1f}" stroke="{body_col}" stroke-width="26" stroke-linecap="round"/>'
            f'<ellipse cx="{ph1[0]:.1f}" cy="{ph1[1]:.1f}" rx="28" ry="20" fill="{body_col}" stroke="{INK}" stroke-width="4.8"/>'
            f'<circle cx="{ph1[0] + 6:.1f}" cy="{ph1[1] - 7:.1f}" r="4.2" fill="#e8b848" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{ph1[0] + 6:.1f}" cy="{ph1[1] + 7:.1f}" r="4.2" fill="#e8b848" stroke="{INK}" stroke-width="1.8"/>'
        )
        # Domed golden-jade hexagonal carapace
        cpts = [cam.project(brx * math.cos(a), bry * math.sin(a), 22.0) for a in [2.0 * math.pi * i / 18 for i in range(18)]]
        cd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in cpts) + " Z"
        cxs, cys = [q[0] for q in cpts], [q[1] for q in cpts]
        shell_svg = _lsh(cd, 6, 8, 0.25) + part(cd, body_dk, (min(cxs), min(cys), max(cxs), max(cys)), shade=0.28, light=0.28)
        shell_svg += f'<path d="{cd}" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        # Hexagonal golden-jade scutes on dome
        scute_coords = ((-76, 0, 42), (0, 0, 48), (76, 0, 42), (-40, -56, 36), (40, -56, 36), (-40, 56, 36), (40, 56, 36))
        for sx3, sy3, sr in scute_coords:
            sz3 = 52.0 - 0.16 * math.hypot(sx3 * 0.7, sy3)
            hpts = [cam.project(sx3 + sr * math.cos(math.radians(60 * k)), sy3 + sr * 0.85 * math.sin(math.radians(60 * k)), sz3) for k in range(6)]
            hd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in hpts) + " Z"
            sc_c = scale_col if sy3 == 0 else body_col
            shell_svg += f'<path d="{hd}" fill="{sc_c}" stroke="{scale_hi}" stroke-width="3.2"/>'
        # Lotus-rimmed padma-pitha saddle on dome apex
        saddle_svg = _overhead_zari_jhul(cam, 0.0, 0.0, 58.0, 62.0, 52.0, col=jhul_col, phase=p, n_bells=4)
        seat_xy = cam.project(0.0, 0.0, 64.0)
        svg_body = (
            f'<g data-view="overhead" data-archetype="aquatic" data-species="{species}" data-pitch="{pitch:.1f}">'
            + wake_svg + flippers + tail_svg + head_svg + shell_svg + saddle_svg
            + '</g>'
        )
        return svg_body, (round(seat_xy[0], 1), round(seat_xy[1], 1))

    # --- MAKARA (Sinusoidal Serpentine Aquatic Overhead) ---
    # 7-point sinusoidal dorsal spine from snout (+165) to tail base (-165)
    seg_xs = (150.0, 96.0, 40.0, -18.0, -78.0, -134.0, -186.0)
    seg_ws = (36.0, 54.0, 58.0, 50.0, 40.0, 28.0, 16.0)
    spine_3d = []
    for i, sx3 in enumerate(seg_xs):
        amp = 10.0 + i * 7.5
        sy3 = amp * math.sin(w_rad - i * 0.68)
        sz3 = 26.0 + 4.0 * math.cos(w_rad - i * 0.68)
        spine_3d.append((sx3, sy3, sz3))

    # 4 paddling webbed flippers
    flippers = ""
    for idx, (seg_i, sgn, fp) in enumerate(((1, -1.0, 0.0), (1, 1.0, 0.5), (4, -1.0, 0.25), (4, 1.0, 0.75))):
        sx3, sy3, sz3 = spine_3d[seg_i]
        fw = 2.0 * math.pi * ((p + fp) % 1.0)
        p0 = cam.project(sx3, sy3 + sgn * 28.0, sz3 - 8.0)
        p1 = cam.project(sx3 - 20.0 + 24.0 * math.sin(fw), sy3 + sgn * 84.0, sz3 - 14.0)
        p2 = cam.project(sx3 - 42.0 + 18.0 * math.sin(fw), sy3 + sgn * 68.0, sz3 - 14.0)
        flippers += f'<path d="M{p0[0]:.1f} {p0[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} Z" fill="{body_dk}" stroke="{INK}" stroke-width="4.2"/>'

    # Swishing 3-lobed finned tail lagging behind dorsal wave
    tx3, ty3, tz3 = spine_3d[-1]
    t_lag = 36.0 * math.sin(w_rad - 4.4)
    p_tb = cam.project(tx3, ty3, tz3)
    p_tl = cam.project(tx3 - 82.0, ty3 - 56.0 + t_lag, tz3 + 4.0)
    p_tm = cam.project(tx3 - 96.0, ty3 + t_lag * 1.1, tz3 + 6.0)
    p_tr = cam.project(tx3 - 82.0, ty3 + 56.0 + t_lag, tz3 + 4.0)
    tail_svg = (
        f'<path d="M{p_tb[0]:.1f} {p_tb[1]:.1f} Q{p_tl[0]:.1f} {p_tl[1]:.1f} {p_tm[0]:.1f} {p_tm[1]:.1f} '
        f'Q{p_tr[0]:.1f} {p_tr[1]:.1f} {p_tb[0]:.1f} {p_tb[1]:.1f} Z" fill="{scale_col}" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M{p_tb[0]:.1f} {p_tb[1]:.1f} L{p_tl[0]:.1f} {p_tl[1]:.1f} M{p_tb[0]:.1f} {p_tb[1]:.1f} L{p_tm[0]:.1f} {p_tm[1]:.1f} M{p_tb[0]:.1f} {p_tb[1]:.1f} L{p_tr[0]:.1f} {p_tr[1]:.1f}" '
        f'stroke="{scale_hi}" stroke-width="2.8" opacity=".82"/>'
    )

    # Undulating serpentine dorsal body polygon
    left_pts, right_pts = [], []
    for (sx3, sy3, sz3), sw in zip(spine_3d, seg_ws):
        left_pts.append(cam.project(sx3, sy3 - sw, sz3 - 6.0))
        right_pts.append(cam.project(sx3, sy3 + sw, sz3 - 6.0))
    body_pts = left_pts + right_pts[::-1]
    body_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in body_pts) + " Z"
    bxs, bys = [q[0] for q in body_pts], [q[1] for q in body_pts]
    torso_svg = _lsh(body_d, 6, 8, 0.24) + part(body_d, body_col, (min(bxs), min(bys), max(bxs), max(bys)), shade=0.28, light=0.28)

    # Golden-jade overlapping dorsal scales along undulating spine
    scales_svg = ""
    for i in range(len(spine_3d) - 1):
        sx3, sy3, sz3 = spine_3d[i]
        sw = seg_ws[i] * 0.56
        sc_p = cam.project(sx3, sy3, sz3 + 6.0)
        srx, sry = cam.ellipse_radii(20.0, sw, sz3 + 6.0)
        scales_svg += (
            f'<ellipse cx="{sc_p[0]:.1f}" cy="{sc_p[1]:.1f}" rx="{max(8.0, srx):.1f}" ry="{max(6.0, sry):.1f}" '
            f'fill="{scale_col}" stroke="{scale_hi}" stroke-width="2.8"/>'
        )

    # Curled aquatic snout & fierce head
    hx3, hy3, hz3 = spine_3d[0]
    p_hd = cam.project(hx3, hy3, hz3 + 6.0)
    p_sn1 = cam.project(hx3 + 56.0, hy3 + 6.0 * math.sin(w_rad), hz3 + 12.0)
    p_sn2 = cam.project(hx3 + 74.0, hy3 - 10.0, hz3 + 26.0)
    head_svg = (
        f'<ellipse cx="{p_hd[0]:.1f}" cy="{p_hd[1]:.1f}" rx="34" ry="26" fill="{body_col}" stroke="{INK}" stroke-width="5.0"/>'
        f'<path d="M{p_hd[0] + 18:.1f} {p_hd[1]:.1f} Q{p_sn1[0]:.1f} {p_sn1[1]:.1f} {p_sn2[0]:.1f} {p_sn2[1]:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
        f'<path d="M{p_hd[0] + 18:.1f} {p_hd[1]:.1f} Q{p_sn1[0]:.1f} {p_sn1[1]:.1f} {p_sn2[0]:.1f} {p_sn2[1]:.1f}" '
        f'fill="none" stroke="{scale_col}" stroke-width="12" stroke-linecap="round"/>'
        f'<circle cx="{p_sn2[0]:.1f}" cy="{p_sn2[1]:.1f}" r="6.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
    )
    for esgn in (-1.0, 1.0):
        ex, ey = cam.project(hx3 + 6.0, hy3 + esgn * 18.0, hz3 + 14.0)
        head_svg += (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="5.5" fill="#e8b838" stroke="{INK}" stroke-width="2.2"/>'
            f'<ellipse cx="{ex + 0.6:.1f}" cy="{ey:.1f}" rx="1.8" ry="4.0" fill="#2a1d14" stroke="none"/>'
            f'<circle cx="{ex - 1.2:.1f}" cy="{ey - 1.4:.1f}" r="1.3" fill="#faf2dc" stroke="none"/>'
        )

    # Ornate lotus-crimson saddle cushion at spine segment 2
    s2x, s2y, s2z = spine_3d[2]
    saddle_svg = _overhead_zari_jhul(cam, s2x, s2y, s2z + 10.0, 56.0, 48.0, col=jhul_col, phase=p, n_bells=4)
    seat_xy = cam.project(s2x, s2y, s2z + 18.0)

    svg_body = (
        f'<g data-view="overhead" data-archetype="aquatic" data-species="{species}" data-pitch="{pitch:.1f}">'
        + wake_svg + flippers + tail_svg + torso_svg + scales_svg + saddle_svg + head_svg
        + '</g>'
    )
    return svg_body, (round(seat_xy[0], 1), round(seat_xy[1], 1))


def render_overhead_vahana(
    name,
    view="birdseye_60",
    camera_pitch_deg=None,
    phase=0.0,
    bank_deg=0.0,
    pose="idle",
    altitude_px=None,
    saddle=True,
):
    """Unified 40-60 deg overhead Vahana renderer across ALL 19+ mounts via 3 reusable archetypes:
    Avian Overhead, Quadruped Overhead, and Aquatic/Serpentine Overhead."""
    key = str(name or "lion").strip().lower()
    canon = _MOUNT_ALIASES.get(key, key)
    if canon not in OVERHEAD_VAHANA_SPECS:
        canon = "lion"
    pitch = _resolve_overhead_pitch(view=view, camera_pitch_deg=camera_pitch_deg, default=50.0)
    arch = OVERHEAD_VAHANA_SPECS[canon]["archetype"]
    if arch == "avian":
        return _overhead_avian(canon, pitch_deg=pitch, phase=phase, bank_deg=bank_deg, pose=pose, altitude_px=altitude_px, saddle=saddle)
    if arch == "aquatic":
        return _overhead_aquatic(canon, pitch_deg=pitch, phase=phase, bank_deg=bank_deg, pose=pose, altitude_px=altitude_px)
    return _overhead_quadruped(canon, pitch_deg=pitch, phase=phase, bank_deg=bank_deg, pose=pose, altitude_px=altitude_px)


# ======================================================================= MOUNT CLASS & SHEETS
_GROUND_SH = dict(
    lion=(0, 8, 255, 22), narasimhi=(0, 8, 255, 22), lion_leap=(10, 42, 235, 16),
    hamsa=(0, 8, 195, 18), nandi=(0, 8, 255, 22), mahisha=(0, 8, 255, 22),
    peacock=(-25, 8, 210, 18), garuda=(0, 8, 195, 18), airavata=(10, 10, 290, 24),
    ram=(0, 8, 230, 20), gazelle=(0, 8, 200, 16), antelope=(0, 8, 200, 16),
    makara=(20, 12, 270, 22), ratha=(140, 10, 390, 24),
    mushika=(10, 6, 195, 16), ashva=(10, 8, 230, 20),
    uluka=(0, 8, 175, 16),
    mesha=(0, 8, 230, 20),
    varaha=(10, 8, 255, 22),
    kurma=(0, 8, 255, 22),
)

class Mount:
    def __init__(s, name, pose="idle", view="side", camera_pitch_deg=None, phase=0.0, bank_deg=0.0, altitude_px=None):
        if not isinstance(name, str) or not name.strip():
            valid = sorted(set(MOUNTS.keys()) | set(_MOUNT_ALIASES.keys()))
            raise ValueError(f"Unknown mount name {name!r}; expected one of: {', '.join(valid)}")
        key = name.strip()
        canon = _MOUNT_ALIASES.get(key, _MOUNT_ALIASES.get(key.lower(), key))
        if canon not in MOUNTS and canon.lower() in MOUNTS:
            canon = canon.lower()
        if canon not in MOUNTS:
            valid = sorted(set(MOUNTS.keys()) | set(_MOUNT_ALIASES.keys()))
            raise ValueError(f"Unknown mount name {name!r}; expected one of: {', '.join(valid)}")
        s.name = canon
        s.pose = pose
        s.view = view
        s.camera_pitch_deg = _resolve_overhead_pitch(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0) if _is_overhead_view(view, camera_pitch_deg) else None
        s.is_overhead = _is_overhead_view(view, camera_pitch_deg)
        s.archetype = OVERHEAD_VAHANA_SPECS.get(canon, {}).get("archetype", "quadruped")
        if s.is_overhead:
            s.svg_body, s.seat = render_overhead_vahana(
                canon,
                view=view,
                camera_pitch_deg=camera_pitch_deg,
                phase=phase,
                bank_deg=bank_deg,
                pose=pose,
                altitude_px=altitude_px,
            )
        else:
            fn = MOUNTS[canon]
            if pose != "idle" or view != "side":
                try:
                    s.svg_body, s.seat = fn(pose=pose, view=view)
                except TypeError:
                    s.svg_body, s.seat = fn()
            else:
                s.svg_body, s.seat = fn()
        s.px = s.py = 0.0
        s.ps = 1.0
    def place(s, x, y, scale=1.0, flip=False):
        s.px = _safe_num(x, 0.0)
        s.py = _safe_num(y, 0.0)
        s.ps = _safe_scale(scale, 1.0)
        s.pf = bool(flip)
        return s
    def svg(s):
        px = _safe_num(getattr(s, "px", 0.0), 0.0)
        py = _safe_num(getattr(s, "py", 0.0), 0.0)
        ps = _safe_scale(getattr(s, "ps", 1.0), 1.0)
        sx = -ps if getattr(s, "pf", False) else ps
        gsh = ""
        if s.name in _GROUND_SH and not getattr(s, "is_overhead", False):
            gx, gy, rx, ry = _GROUND_SH[s.name]
            op1, op2 = (.13, .10) if s.name == "lion_leap" else (.20, .14)
            gsh = (f'<ellipse cx="{gx}" cy="{gy}" rx="{rx}" ry="{ry}" fill="#1a1030" opacity="{op1}" stroke="none"/>'
                   f'<ellipse cx="{gx}" cy="{gy}" rx="{rx * .72:.0f}" ry="{ry * .58:.0f}" fill="#1a1030" opacity="{op2}" stroke="none"/>')
        return (f'<g transform="translate({px} {py}) scale({sx} {ps})" filter="url(#crayon)" stroke="{INK}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{gsh}{s.svg_body}</g>')


RIDE = dict(chandika="lion", brahmani="hamsa", maheshvari="nandi", kaumari="peacock", vaishnavi="garuda", varahi="mahisha", narasimhi="narasimhi", aindri="airavata")
VNAME = dict(lion="Simha (lion)", hamsa="Hamsa (swan)", nandi="Nandi (bull)", peacock="Mayura (peacock)", garuda="Garuda", mahisha="Mahisha (buffalo)", narasimhi="Narasimhi lion (pale)", airavata="Airavata (elephant)")
VNAME.update(VNAME0)

def sheet(out, name="vahana_elements.svg"):
    figs = []
    cols = 4
    rows = (len(MOUNTS) + cols - 1) // cols
    w, h = 1200, rows * 290 + 40
    for i, n in enumerate(MOUNTS):
        sc = .17 if n in ("ratha", "pushpaka") else .21
        m = Mount(n); m.place(160 + (i % cols) * 290, 240 + (i // cols) * 285, sc); figs.append(m)
    lab = [(160 + (i % cols) * 290, 240 + (i // cols) * 285 + 40, 21, VNAME[n]) for i, n in enumerate(MOUNTS)]
    open(os.path.join(out, name), "w").write(scene(figs, bg=f'<rect width="{w}" height="{h}" fill="#ead9b8"/>', w=w, h=h, labels=lab))

_RIDE_ALIASES = dict(
    durga="lion",
    parvati="lion",
    chamunda="lion",
    lakshmi="garuda",
    saraswati="hamsa",
    indrani="airavata",
    maheshwari="nandi",
)

def mounted(goddess, x, y, m=.34, f=.165, em="calm", rider_uid=None):
    """goddess seated (lalitasana-style) ON her mount's back: returns [mount, figure]; (x, y) = ground point under mount centre"""
    valid_sh = getattr(sh, "NAMES", RIDE)
    gkey = goddess.strip().lower() if isinstance(goddess, str) else ""
    if not gkey or (gkey not in RIDE and gkey not in _RIDE_ALIASES and gkey not in valid_sh):
        valid = sorted(set(RIDE.keys()) | set(_RIDE_ALIASES.keys()) | set(valid_sh.keys()))
        raise ValueError(f"Unknown rider/goddess name {goddess!r}; expected one of: {', '.join(valid)}")
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    m = _safe_scale(m, 0.34)
    f = _safe_scale(f, 0.165)
    uid = _nid("mr") if not rider_uid else rider_uid
    mount_name = RIDE.get(gkey) or _RIDE_ALIASES.get(gkey, "lion")
    mt = Mount(mount_name).place(x, y, m)
    sx, sy = mt.seat
    fg = sh.shakti(gkey, uid=uid, em=em, pose="seat")
    fg.place(x + sx * m, y + sy * m - 530 * f, f)
    return [mt, fg]

def mounted_sheet(out, name="mounted_elements.svg", cols=3):
    objs, lab = [], []
    for i, g in enumerate(RIDE):
        cx, cy = 270 + (i % cols) * 370, 400 + (i // cols) * 450
        objs += mounted(g, cx, cy, .4, .19)
        lab.append((cx, cy + 42, 24, sh.NAMES[g])); lab.append((cx, cy + 70, 18, "on " + VNAME[RIDE[g]]))
    h = 450 * ((len(RIDE) + cols - 1) // cols) + 80
    open(os.path.join(out, name), "w").write(scene(objs, bg=f'<rect width="1250" height="{h}" fill="#ead9b8"/>', w=1250, h=h, labels=lab))
    return h

def mounted_deva(god, x, y, m=.34, f=.136, em="calm", rider_uid=None):
    """a deva seated on his mount (Indra-Airavata, Surya-ratha, Chandra-antelope, Agni-ram, Vayu-gazelle, Varuna-makara, Yama-buffalo, Kubera-pushpaka)"""
    if not isinstance(god, str) or not god.strip() or god.strip() not in RIDE_D:
        valid = sorted(RIDE_D.keys())
        raise ValueError(f"Unknown rider/deva name {god!r}; expected one of: {', '.join(valid)}")
    gkey = god.strip()
    x = _safe_num(x, 0.0)
    y = _safe_num(y, 0.0)
    m = _safe_scale(m, 0.34)
    f = _safe_scale(f, 0.136)
    uid = _nid("md") if not rider_uid else rider_uid
    import myth_deva as dv
    if RIDE_D[gkey] == "ratha": m, f = m * .62, f * .85
    mt = Mount(RIDE_D[gkey]).place(x, y, m); sx, sy = mt.seat
    try:
        fg = dv.deva(gkey, uid=uid, em=em, pose="seat")
    except TypeError:
        fg = dv.deva(gkey, uid=uid, em=em)
    fg.place(x + sx * m, y + sy * m - 530 * f, f)
    return [mt, fg]

def mounted_deva_sheet(out, name="mounted_devas.svg", cols=3):
    objs, lab = [], []
    for i, g in enumerate(RIDE_D):
        cx, cy = 270 + (i % cols) * 370, 400 + (i // cols) * 450
        objs += mounted_deva(g, cx, cy, .4, .16)
        lab.append((cx, cy + 42, 24, g.capitalize())); lab.append((cx, cy + 70, 18, "on " + VNAME[RIDE_D[g]]))
    h = 450 * ((len(RIDE_D) + cols - 1) // cols) + 80
    open(os.path.join(out, name), "w").write(scene(objs, bg=f'<rect width="1250" height="{h}" fill="#ead9b8"/>', w=1250, h=h, labels=lab))
    return h

class _Lean:
    def __init__(s, fig, px, py, deg):
        s.fig = fig
        s.px = _safe_num(px, 0.0)
        s.py = _safe_num(py, 0.0)
        s.deg = _safe_num(deg, 0.0)
    def svg(s):
        return f'<g transform="rotate({_safe_num(s.deg, 0.0)} {_safe_num(s.px, 0.0)} {_safe_num(s.py, 0.0)})">{s.fig.svg()}</g>'

def mounted_fight(goddess="chandika", x=450, y=560, m=.9, f=.44, em="angry", lean=16, rider_uid=None):
    valid_sh = getattr(sh, "NAMES", RIDE)
    if not isinstance(goddess, str) or not goddess.strip() or goddess.strip() not in valid_sh:
        raise ValueError(f"Unknown rider/goddess name {goddess!r}; expected one of: {', '.join(sorted(valid_sh.keys()))}")
    gkey = goddess.strip()
    x = _safe_num(x, 450.0)
    y = _safe_num(y, 560.0)
    m = _safe_scale(m, 0.9)
    f = _safe_scale(f, 0.44)
    lean = _safe_num(lean, 16.0)
    uid = _nid("mf") if not rider_uid else rider_uid
    mt = Mount("lion_leap").place(x, y, m); sx, sy = mt.seat
    fg = sh.shakti(gkey, uid=uid, em=em, pose="seat"); px, py = x + sx * m + 10, y + sy * m + 10
    fg.place(px, py - 530 * f, f)
    return [mt, _Lean(fg, px, py, lean)]


# ======================================================================= PUSHPAKA VIMANA (KUBERA)
def pushpaka(pose="idle", view="side", camera_pitch_deg=None):
    if _is_overhead_view(view, camera_pitch_deg):
        return render_overhead_vahana("pushpaka", view=view, camera_pitch_deg=camera_pitch_deg, pose=pose)
    """Pushpaka vimana of Kubera: golden gem-studded aerial palace on clouds with lotus-petal hull, two-storey
    carved pavilion, jali screens, crystal arches, lotus ponds, tiered shikhara roofs, and four canon swans in harness."""
    G1, G2, G3 = "#f2c44e", "#e8b838", "#c8922a"
    def clipped(d, inner, box):
        cid = _nid("vh")
        return f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})" stroke-width="3">{inner}</g>'
    def pillar(x, y0, y1, w=11):
        o = part(f"M{x - w} {y1} L{x - w + 2} {y0} L{x + w - 2} {y0} L{x + w} {y1} Z", "#e0a838", (x - w, y0, x + w, y1), shade=.3)
        o += f'<path d="M{x - w * .35:.0f} {y0 + 8} V{y1 - 10}" stroke="#fff0bd" stroke-width="3" opacity=".7"/>'
        o += part(f"M{x - w - 7} {y1} L{x - w - 3} {y1 - 12} L{x + w + 3} {y1 - 12} L{x + w + 7} {y1} Z", G3, (x - w - 7, y1 - 12, x + w + 7, y1), shade=.2)
        o += part(f"M{x - w - 9} {y0 + 2} Q{x} {y0 + 24} {x + w + 9} {y0 + 2} L{x + w + 5} {y0 - 10} L{x - w - 5} {y0 - 10} Z", G1, (x - w - 9, y0 - 10, x + w + 9, y0 + 20), shade=.15)
        o += f'<path d="M{x - w} {(y0 + y1) / 2:.0f} H{x + w} M{x - w + 1} {(y0 + y1) / 2 + 12:.0f} H{x + w - 1}" stroke="{GOLD}" stroke-width="3.5"/>'
        return o
    def jali(x0, x1, y0, y1):
        d = f"M{x0} {y1} V{y0 + 10} Q{(x0 + x1) / 2:.0f} {y0 - 12} {x1} {y0 + 10} V{y1} Z"
        lat = "".join(f'<path d="M{x0 + i * 14} {y0 - 12} l{(y1 - y0 + 24) * .6:.0f} {y1 - y0 + 24} M{x0 + i * 14 + 120} {y0 - 12} l{-(y1 - y0 + 24) * .6:.0f} {y1 - y0 + 24}" stroke="#ffe9a8" stroke-width="3.2"/>' for i in range(-6, 12))
        return part(d, "#9c5e24", (x0, y0, x1, y1), shade=.2) + clipped(d, lat, (x0, y0, x1, y1)) + f'<path d="{d}" fill="none" stroke-width="5"/>'
    def arch(x0, x1, y0, y1):
        d = f"M{x0} {y1} V{y0 + 18} Q{(x0 + x1) / 2:.0f} {y0 - 18} {x1} {y0 + 18} V{y1} Z"
        return (f'<path d="{d}" fill="#8a5420" stroke-width="7"/>' + f'<path d="M{x0 + 5} {y1} V{y0 + 20} Q{(x0 + x1) / 2:.0f} {y0 - 8} {x1 - 5} {y0 + 20} V{y1} Z" fill="#bfe4f4" stroke-width="3"/>'
                + f'<path d="M{x0 + 10} {y1 - 6} V{y0 + 26}" stroke="#faf2dc" stroke-width="3.5" opacity=".85"/><path d="M{(x0 + x1) / 2:.0f} {y0 + 2} V{y1}" stroke="{GOLD}" stroke-width="3"/>'
                + f'<path d="M{x0 - 3} {y0 + 22} Q{(x0 + x1) / 2:.0f} {y0 - 24} {x1 + 3} {y0 + 22}" fill="none" stroke="{GOLD}" stroke-width="5"/><circle cx="{(x0 + x1) / 2:.0f}" cy="{y0 - 14}" r="5" fill="#c0392b" stroke-width="2.5"/>')
    def swag(xa, xb, y, sag=18, n=5):
        o = f'<path d="M{xa} {y} Q{(xa + xb) / 2:.0f} {y + sag * 2} {xb} {y}" fill="none" stroke="#2f8f6a" stroke-width="5"/>'
        for i in range(1, n):
            t = i / n; px = xa + (xb - xa) * t; py = y + 2 * sag * t * (1 - t)
            o += f'<circle cx="{px:.0f}" cy="{py + 3:.0f}" r="5.5" fill="{["#ff9a2a", "#d8452a", "#ffd04a"][i % 3]}" stroke-width="2.5"/>'
        return o
    def eave(x0, x1, y, h, col):
        n = max(3, int((x1 - x0) // 22)); sc = "".join(f" q{(x1 - x0) / n / 2:.1f} 10 {(x1 - x0) / n:.1f} 0" for _ in range(n))
        d = f"M{x0 - 12} {y} L{x0 + 14} {y - h} L{x1 - 14} {y - h} L{x1 + 12} {y} L{x1 + 12} {y + 6} L{x0 - 12} {y + 6} Z"
        return _lsh(d, 6, 9, .22) + part(d, col, (x0 - 12, y - h, x1 + 12, y + 8), shade=.25) + f'<path d="M{x0 - 12} {y + 6}{sc}" fill="none" stroke="{GOLD}" stroke-width="5"/>'
    def spire(x, y, wd, hts):
        o = ""; cx = x
        for k, h in enumerate(hts):
            w = wd * (1 - k * .26)
            o += part(f"M{cx - w} {y} Q{cx - w * .9:.0f} {y - h * .6:.0f} {cx - w * .55:.0f} {y - h} L{cx + w * .55:.0f} {y - h} Q{cx + w * .9:.0f} {y - h * .6:.0f} {cx + w} {y} Z", [G1, G2, "#d9a028", G1][k % 4], (cx - w, y - h, cx + w, y), shade=.25)
            o += f'<path d="M{cx - w * .8:.0f} {y - h * .45:.0f} H{cx + w * .8:.0f}" stroke="{GOLD}" stroke-width="3.5"/>'
            y -= h * .86
        return o + f'<ellipse cx="{cx}" cy="{y + 2}" rx="{wd * .32:.0f}" ry="7" fill="{GOLD}" stroke-width="4"/><path d="M{cx} {y - 4} V{y - 24}" stroke-width="5"/><path d="M{cx} {y - 24} q-8 -8 0 -18 q8 10 0 18 z" fill="#c0392b" stroke-width="3"/>'

    c0 = '<path d="M-390 4 Q-440 -40 -380 -80 Q-350 -140 -280 -112 Q-250 -170 -170 -130 Q-100 -178 -30 -124 Q60 -160 120 -104 Q210 -134 250 -80 Q340 -70 330 -10 Q350 30 290 34 L-330 40 Z" fill="#c9d6e8" stroke-width="6"/>'
    cloud = '<path d="M-330 10 Q-400 -10 -350 -60 Q-340 -112 -270 -100 Q-240 -150 -160 -112 Q-90 -152 -30 -100 Q60 -142 110 -90 Q190 -122 222 -70 Q310 -60 272 0 Q296 34 230 32 Q50 62 -150 42 Q-300 52 -330 10 Z" fill="#f6f2e6" stroke-width="7"/>'
    cl_hi = '<path d="M-300 -30 Q-290 -70 -240 -66 M-120 -78 Q-70 -110 -20 -80 M130 -66 Q170 -90 214 -56" fill="none" stroke="#faf2dc" stroke-width="9" opacity=".8" stroke-linecap="round"/><path d="M-250 22 Q-190 4 -130 28 M20 32 Q80 12 150 30 M-330 -6 Q-300 12 -270 8" fill="none" stroke="#d3cbb6" stroke-width="7"/>'
    st = "".join(part(f"M{-258 - i * 24} {-150 + i * 20} h-24 v20 h24 Z", [G1, G2][i % 2], (-282 - i * 24, -150 + i * 20, -258 - i * 24, -130 + i * 20), shade=.2) for i in range(6))
    stair = st + f'<path d="M-262 -202 L-410 -30" stroke="{GOLD}" stroke-width="9"/>' + "".join(f'<path d="M{-262 - i * 24 - 10} {-150 + i * 20 - 4} v-50" stroke-width="6" stroke="#b8821c"/><circle cx="{-262 - i * 24 - 10}" cy="{-206 + i * 20}" r="6" fill="{GOLD}" stroke-width="3"/>' for i in range(0, 6, 2))
    hd = "M-282 -158 Q-286 -86 -200 -70 L170 -70 Q280 -80 336 -214 Q322 -172 270 -158 Z"
    hull = _lsh(hd, 7, 10, .24) + part(hd, G2, (-286, -214, 336, -70), shade=.3)
    pet = ""
    for r, col in ((1, "#f8c8d0"), (0, "#f4a8b8")):
        for i in range(10):
            x = -250 + i * 55 + r * 27
            if x > 230: continue
            pet += f'<path d="M{x - 26} {-132 + r * -4} Q{x - 30} {-100 + r * 8} {x} {-76 + r * 6} Q{x + 30} {-100 + r * 8} {x + 26} {-132 + r * -4} Z" fill="{col}" stroke-width="4.5"/><path d="M{x} {-124} V{-92 + r * 8}" stroke="#d87890" stroke-width="3" opacity=".7"/>'
    gems = f'<path d="M-282 -152 H270" stroke="{GOLD}" stroke-width="12"/>' + "".join(f'<circle cx="{-258 + i * 44}" cy="-152" r="8" fill="{["#c0392b", "#2f8f6a", "#4fa3ff"][i % 3]}" stroke-width="3"/>' for i in range(13))
    hull = hull + clipped(hd, pet, (-286, -214, 336, -70)) + f'<path d="{hd}" fill="none" stroke-width="7"/>' + gems + '<circle cx="324" cy="-214" r="10" fill="#f8c8d0" stroke-width="4"/>'
    bx0, bx1, ly0, ly1 = -220, 210, -272, -150
    low = part(f"M{bx0} {ly1} V{ly0} H{bx1} V{ly1} Z", "#c8922a", (bx0, ly0, bx1, ly1), shade=.3)
    xs = [bx0 + i * (bx1 - bx0) / 6 for i in range(7)]
    for i in range(6):
        a, b = xs[i] + 16, xs[i + 1] - 16
        low += jali(a, b, ly0 + 24, ly1 - 6) if i in (0, 5) else arch(a, b, ly0 + 22, ly1 - 6)
    low += "".join(swag(xs[i] + 4, xs[i + 1] - 4, ly0 + 12, 14, 4) for i in range(6)) + "".join(pillar(x, ly0 + 6, ly1) for x in xs)
    low += f'<path d="M{bx0 - 18} {ly0 + 2} H{bx1 + 18}" stroke="{GOLD}" stroke-width="12"/>' + "".join(f'<circle cx="{bx0 + 6 + i * 28}" cy="{ly0 + 2}" r="4.5" fill="#c0392b" stroke-width="2"/>' for i in range(15))
    roofL = eave(bx0 - 30, bx1 + 30, ly0 - 2, 30, "#e0a838")
    def pond(x0, x1, y):
        o = part(f"M{x0} {y} L{x1} {y} L{x1 - 8} {y + 16} L{x0 + 8} {y + 16} Z", G3, (x0, y, x1, y + 16), shade=.2)
        o += f'<ellipse cx="{(x0 + x1) / 2:.0f}" cy="{y}" rx="{(x1 - x0) / 2:.0f}" ry="8" fill="#6bb6d8" stroke-width="5"/><ellipse cx="{(x0 + x1) / 2 - 6:.0f}" cy="{y - 1}" rx="{(x1 - x0) / 3:.0f}" ry="4" fill="#9ed4ea" stroke="none"/>'
        for k in range(2):
            lx = x0 + 14 + k * (x1 - x0 - 28) * .8
            o += f'<ellipse cx="{lx:.0f}" cy="{y + 1}" rx="13" ry="5" fill="#3f9a5a" stroke-width="3"/>'
        mx = (x0 + x1) / 2
        o += f'<path d="M{mx} {y} V{y - 26}" stroke="#2f7a4a" stroke-width="4"/>' + "".join(f'<path d="M{mx} {y - 22} Q{mx + k * 14} {y - 40} {mx + k * 7} {y - 50} Q{mx + k * 2} {y - 40} {mx} {y - 22} Z" fill="{["#f8c8d0", "#f4a8b8", "#fbd8de"][abs(int(k)) % 3]}" stroke-width="3"/>' for k in (-2, -1, 1, 2)) + f'<circle cx="{mx}" cy="{y - 30}" r="4" fill="#ffd04a" stroke-width="2"/>'
        return o
    ponds = pond(-214, -146, ly0 - 34) + pond(146, 214, ly0 - 34)
    ux0, ux1, uy0, uy1 = -140, 130, -404, -302
    up = part(f"M{ux0} {uy1} V{uy0} H{ux1} V{uy1} Z", "#c8922a", (ux0, uy0, ux1, uy1), shade=.3)
    uxs = [ux0 + i * (ux1 - ux0) / 4 for i in range(5)]
    for i in range(4):
        a, b = uxs[i] + 15, uxs[i + 1] - 15
        up += arch(a, b, uy0 + 22, uy1 - 6) if i % 3 != 0 else jali(a, b, uy0 + 24, uy1 - 6)
    up += "".join(swag(uxs[i] + 4, uxs[i + 1] - 4, uy0 + 10, 12, 4) for i in range(4)) + "".join(pillar(x, uy0 + 4, uy1, 10) for x in uxs)
    up += f'<path d="M{ux0 - 14} {uy0} H{ux1 + 14}" stroke="{GOLD}" stroke-width="11"/>'
    roofU = eave(ux0 - 6, ux1 + 6, uy0 - 2, 34, "#e8b838") + eave(ux0 + 20, ux1 - 20, uy0 - 34, 32, "#d9a028")
    towers = spire(0, uy0 - 62, 78, [44, 40, 36])
    corner = spire(-246, ly0 - 30, 30, [34, 30]) + spire(238, ly0 - 30, 30, [34, 30])
    pennant = '<path d="M0 -548 q-34 -14 -70 2 q8 10 0 20 q34 -14 70 -2 Z" fill="#c0392b" stroke-width="4"/>'
    yoke = f'<path d="M322 -208 Q380 -214 430 -236" stroke="#8a5a2c" stroke-width="9" fill="none"/><path d="M322 -208 Q380 -214 430 -236" stroke="{GOLD}" stroke-width="4" fill="none"/>'
    swans = ""; reins = ""
    pos = [(520, -262, .34, 1), (650, -292, .33, 1), (440, -168, .4, 0), (580, -205, .4, 0)]
    for (sx, sy, sc, far) in sorted(pos, key=lambda p: -p[3]):
        hb, _hs = hamsa(saddle=False)
        swans += f'<g transform="translate({sx} {sy}) scale({sc})">{hb}</g>'
        reins += f'<path d="M430 -236 Q{(430 + sx) / 2:.0f} {(sy - 260) / 2 - 20:.0f} {sx + 60 * sc:.0f} {sy - 230 * sc:.0f}" fill="none" stroke="{GOLD if not far else "#c8a040"}" stroke-width="4"/>'
    return ('<g transform="translate(-150 0)">' + c0 + swans + reins + yoke + cloud + cl_hi + '<ellipse cx="-10" cy="-62" rx="290" ry="16" fill="#b8c4d8" opacity=".55" stroke="none"/>' + stair + hull + low + roofL + ponds + up + roofU + towers + corner + pennant + '</g>'), (0, -380)

MOUNTS["pushpaka"] = pushpaka
VNAME["pushpaka"] = "Pushpaka (Kubera)"
RIDE_D["kubera"] = "pushpaka"


USAGE_NOTES = {
    "when_to_use": (
        "Use myth_vahana.py (v66 Track D) for sacred deity mounts (Mayura, Mushika, Hamsa, Makara, Uluka, "
        "Airavata, Nandi, Simha, Garuda, Ashva/Uchchaihshravas, Mahisha, Mesha, Varaha, Kurma, "
        "Mriga, Ratha, Pushpaka) with full front, 3/4, and side parity: deeper lifelike head/muzzle/beak shading, "
        "sculpted expressive eyes with orbital shading and twin warm-ivory (#faf2dc) catchlights, multi-tier feathered "
        "wing-covert layering (Garuda, Hamsa, Mayura, Uluka), muscular chest/shoulder/leg contours (Nandi, Simha, "
        "Airavata, Ashva, Varaha, Mesha, Mahisha), ornate diamond-zari jhul saddle-cloths with woven butis, chased "
        "hanging golden temple bells, scalloped marigold & gold-capped rudraksha garlands, sculpted hoof-bands, and "
        "strict warm grainy Shin-chan crayon palette compliance."
    ),
    "avoid_when": (
        "Avoid using static Mount() poses alone for continuous multi-frame flight cycles or "
        "gallop stride loops; pair with vahana_motion.py or animal_motion.py for continuous "
        "wingbeat/gallop kinematics."
    ),
    "recommended_views": ["front", "3/4", "side", "high_angle_40", "birdseye_60"],
    "overhead_archetypes": {
        "avian": "Garuda, Hamsa, Mayura/Peacock, Uluka, Pushpaka — swept bilateral wingspan, feather-tip phase lag, tail-feather fan, crested head, and bpc.project_altitude_shadow.",
        "quadruped": "Nandi, Simha/Narasimhi, Airavata, Ashva, Mushika, Varaha, Mesha/Ram, Mahisha, Gazelle, Antelope, Ratha — dorsal spine, horns/tusks/mane, zari jhul saddle-cloth, hanging bells, and coordinated 4-leg gait sway.",
        "aquatic": "Makara, Kurma — sinusoidal dorsal wave, golden-jade scales/hexagonal carapace, finned tail/flippers, and warm-jade parchment wake ripples.",
    },
    "vahanas": {
        "mayura": {
            "when_to_use": "Kartikeya/Kaumari heroic arrivals, ocelli fan displays, and regal forest or celestial reveals.",
            "avoid_when": "Tightly cropped indoor dialogue where the full 180-degree ocelli fan crowds other actors.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "hamsa": {
            "when_to_use": "Saraswati and Brahmani serene lake, lotus-pond, and celestial wisdom scenes.",
            "avoid_when": "Gritty dark battlefield dust frames where ivory plumage loses contrast.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "makara": {
            "when_to_use": "Varuna and Ganga river, ocean-surge, and aquatic guardian reveals.",
            "avoid_when": "Arid desert or fire-realm scenes unrelated to water.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "uluka": {
            "when_to_use": "Lakshmi nocturnal blessings, twilight temple reveals, and serene auspicious vigils.",
            "avoid_when": "Harsh midday battlefield charges.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "airavata": {
            "when_to_use": "Indra royal processions, storm-cloud descents, and grand temple-regalia establishing shots showcasing the jeweled golden nettipattam plate, carved multi-band tusk rings, and expressive lidded eyes.",
            "avoid_when": "Cramped interior rooms where four-tusked scale clips adjacent speakers.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "nandi": {
            "when_to_use": "Shiva/Maheshvari Kailasha court scenes, sanctum guardianship, and devotional frames featuring gentle expressive eyes, burnished brass horn-tip caps, and braided crimson-gold halter with hanging bells.",
            "avoid_when": "High-altitude flying sequences.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "simha": {
            "when_to_use": "Durga/Chandika heroic stances, roars, leaps, and Devi Mahatmyam battle openings featuring fierce sculpted brow ridges, warm-amber eye catchlights, plush whisker pads, and royal crimson-gold chest harness.",
            "avoid_when": "Quiet comedic domestic beats.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "garuda": {
            "when_to_use": "Vishnu/Vaishnavi celestial descents, aerial rescues, and regal golden-terracotta wing displays with fierce golden aquiline brow, layered neck hackles, and ceremonial crimson-gold chest strap.",
            "avoid_when": "Low-ceiling indoor dialogue where full wingspan crowds adjacent characters.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "ashva": {
            "when_to_use": "Uchchaihshravas celestial arrivals, Surya/royal cavalry stances, and heroic mounted charges with arched crimson-gold bridle straps, chased golden bit ring, and jeweled forehead kalgi rosette.",
            "avoid_when": "Deep underwater or cramped interior chambers.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "mushika": {
            "when_to_use": "Ganesha auspicious openings, playful devotional beats, and temple courtyard scenes featuring alert arched whiskers, plush tufted velvet saddle cushion, and embroidered modak pouch.",
            "avoid_when": "Towering cosmic warfare wide shots where small scale gets lost.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "mahisha": {
            "when_to_use": "Yama and Varahi solemn arrival frames, formidable buffalo charges, and ceremonial jhul regalia shots.",
            "avoid_when": "Light-hearted playful forest vignettes.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "mesha": {
            "when_to_use": "Agni fire-altar reveals, yajna blessings, and warm saffron-vermilion devotional scenes.",
            "avoid_when": "Deep ocean or aquatic storm sequences.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "varaha": {
            "when_to_use": "Cosmic rescue legends, steadfast earth-lifting stances, and armored royal boar guardian shots.",
            "avoid_when": "Aerial cloud-palace flight scenes.",
            "recommended_views": ["front", "3/4", "side"],
        },
        "kurma": {
            "when_to_use": "Samudra Manthan cosmic-foundation scenes, Yamuna river guardianship, and serene lotus-rimmed tortoise reveals.",
            "avoid_when": "High-speed aerial chases.",
            "recommended_views": ["front", "3/4", "side"],
        },
    },
}

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    sheet(sys.argv[1])
