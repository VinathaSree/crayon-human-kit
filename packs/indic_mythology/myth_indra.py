"""myth_indra.py: Indra's court in Amaravati (sources: Wikipedia Amaravati/Svarga, Drik Panchang, Puranic Encyclopaedia: Vaijayanta palace, Sudharma hall, Indrasana throne, diamond pillars, gold furniture, Nandana garden with Kalpavriksha). Throne carries ornament only (no faces)."""
import sys, os, math
import crayon_human as ch
from crayon_human import scene
from myth_vahana import INK
from myth_vahana import part, mix, GOLD, cloth
import myth_deva as md
BG = "#cfe4f2"

class Set:
    """a placed set piece: svg body in local coords (origin = ground centre), drawn with the crayon filter like the figures"""
    def __init__(s, body, x, y, sc=1.0): s.body, s.x, s.y, s.sc = body, x, y, sc
    def svg(s): return f'<g transform="translate({s.x} {s.y}) scale({s.sc})" filter="url(#crayon)" stroke="{INK}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{s.body}</g>'

def _ring_pt(cx, cy, rx, ry, a): return cx + rx * math.cos(a), cy - ry * math.sin(a)

def _gem_dot(cx, cy, r, col, sw=3):
    """jewel cabochon with subtle top-left specular shine"""
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{col}" stroke-width="{sw}"/><circle cx="{cx - r * .3:.0f}" cy="{cy - r * .3:.0f}" r="{max(1.5, r * .28):.1f}" fill="#fff8e8" opacity=".8" stroke="none"/>'

def indrasana(front=False):
    """Indrasana, four depth layers (ornament only, no faces): L0 torana arch ring with leaf rim, jewels and kalasha finial; L1 open arched back frame with gem row, royal bolster and lotus filigree; L2 three-step plinth with lotus petals and bead frieze; L3 seat base with arched panels and cushion. front=True returns only the front sheets (cushion lip with curved fringe, armrest scrolls) to draw AFTER the seated figure so Indra sits on the cushion. Seat top centre is at local y=-170. Origin = floor centre."""
    G1, G2, G3, GD = "#e8b838", "#d9a83a", "#b8862a", "#a8721c"
    if front:
        lip = part("M-208 -150 Q0 -136 208 -150 L214 -122 Q0 -106 -214 -122 Z", "#b83a2e", (-214, -150, 214, -106), shade=.25)
        lip += f'<path d="M-210 -124 Q0 -108 210 -124" fill="none" stroke="{GOLD}" stroke-width="9"/>'
        lip += f'<path d="M-204 -146 Q0 -132 204 -146" fill="none" stroke="#f7d87c" stroke-width="3.5" opacity=".75"/>'
        # Fringe tassels following the curved cushion lip
        fringe = ""
        for i in range(15):
            tx = -196 + i * 28
            sag = 8.0 * (1.0 - ((i - 7) / 7.5) ** 2)
            ty = -123 + sag
            fringe += f'<path d="M{tx} {ty:.0f} v20" stroke="{GOLD}" stroke-width="4"/><circle cx="{tx}" cy="{ty + 24:.0f}" r="5" fill="{GOLD if i % 2 == 0 else "#f7d87c"}" stroke-width="2"/>'
        lip += fringe
        arm = ""
        for sg in (-1, 1):
            # Carved lotus base + fluted armrest post + rich gold scroll volute
            arm += part(f"M{sg * 192} -146 L{sg * 192} -236 L{sg * 228} -236 L{sg * 228} -146 Z", G2, (-232, -236, 232, -146), shade=.26)
            arm += f'<path d="M{sg * 204} -152 V-230" stroke="#fff0bd" stroke-width="3.5" opacity=".55"/>'
            arm += part(f"M{sg * 184} -146 H{sg * 234} L{sg * 228} -162 H{sg * 190} Z", G1, (-236, -162, 236, -146), shade=.22)
            arm += f'<path d="M{sg * 210} -236 Q{sg * 210} -284 {sg * 254} -282 Q{sg * 284} -278 {sg * 276} -250 Q{sg * 268} -230 {sg * 246} -238" fill="none" stroke="{GD}" stroke-width="22"/><path d="M{sg * 210} -236 Q{sg * 210} -284 {sg * 254} -282 Q{sg * 284} -278 {sg * 276} -250 Q{sg * 268} -230 {sg * 246} -238" fill="none" stroke="{G1}" stroke-width="13"/><path d="M{sg * 212} -248 Q{sg * 214} -274 {sg * 248} -274" fill="none" stroke="#fff3c8" stroke-width="4.5" opacity=".8"/>'
            arm += _gem_dot(sg * 248, -254, 9.5, "#2f8f6a", 3) + _gem_dot(sg * 210, -192, 8.5, "#c0392b", 3)
        return lip + arm
    # L0 torana arch ring
    cx, cy, rx, ry, th = 0, -470, 300, 236, 40
    def arc(rx_, ry_, n=24, a0=0, a1=math.pi): return [_ring_pt(cx, cy, rx_, ry_, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    outer, inner = arc(rx, ry), arc(rx - th, ry - th)
    dd = f"M{-rx} -96 V{cy} " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in reversed(outer)) + f" L{rx} -96 H{rx - th} V{cy} " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in inner) + f" L{-rx + th} -96 Z"
    ring = pc(dd, G3, (-rx, -706, rx, -96), shade=.3, sw=7, rule=True)
    # Inner golden fillet highlight along the arch curve
    mid_arc = arc(rx - th * .5, ry - th * .5, 24)
    ring += f'<path d="M{-rx + th / 2} -100 V{cy} " fill="none" stroke="{G1}" stroke-width="5" opacity=".7"/>'
    ring += '<path d="M' + " L".join(f"{x:.0f} {y:.0f}" for x, y in mid_arc) + '" fill="none" stroke="#fff0bd" stroke-width="3.5" opacity=".55"/>'
    leaves = ""
    for i in range(1, 22):
        a = math.pi * i / 22; x0, y0 = _ring_pt(cx, cy, rx, ry, a); nx, ny = math.cos(a), -math.sin(a); k = 13
        bl, br = (x0 - ny * k, y0 + nx * k), (x0 + ny * k, y0 - nx * k); hh = 32
        leaves += f'<path d="M{bl[0]:.0f} {bl[1]:.0f} C{bl[0] + nx * hh:.0f} {bl[1] + ny * hh:.0f} {br[0] + nx * hh:.0f} {br[1] + ny * hh:.0f} {br[0]:.0f} {br[1]:.0f} Z" fill="{G1 if i % 2 else G2}" stroke-width="4.5"/>'
        leaves += f'<path d="M{x0:.0f} {y0:.0f} L{x0 + nx * hh * .55:.0f} {y0 + ny * hh * .55:.0f}" stroke="#fff0bd" stroke-width="2.5" opacity=".6"/>'
    jew = "".join(_gem_dot(_ring_pt(cx, cy, rx - th / 2, ry - th / 2, math.pi * k / 8)[0],
                           _ring_pt(cx, cy, rx - th / 2, ry - th / 2, math.pi * k / 8)[1],
                           10.5 if k == 4 else 7.5,
                           ["#c0392b", "#2f8f6a", "#4a6fa8", "#c0392b"][k % 4] if k != 4 else "#c0392b", 3.5) for k in range(1, 8))
    fin = (part("M-18 -704 Q0 -746 18 -704 Z", G1, (-18, -746, 18, -704), shade=.2)
           + part("M-28 -700 Q0 -724 28 -700 L24 -688 H-24 Z", "#c0392b", (-28, -724, 28, -688), shade=.25)
           + f'<circle cx="0" cy="-754" r="9" fill="{GOLD}" stroke-width="3"/><circle cx="-2" cy="-757" r="2.5" fill="#fff8dc" stroke="none"/>')
    # post capitals and lotus feet on the two torana legs
    legs = ""
    for sg in (-1, 1):
        xm = sg * (rx - th / 2)
        legs += "".join(pc(f"M{xm - 24 + i * 9.6:.0f} -468 Q{xm - 27 + i * 9.6 + 4.8:.0f} -442 {xm - 24 + (i + 1) * 9.6:.0f} -468 Z", G1 if i % 2 else G2, (xm - 28, -468, xm + 28, -440), sw=3.5, shade=.2) for i in range(5))
        legs += rect(xm - 30, -480, xm + 30, -466, G1, sw=5, shade=.3)
        legs += "".join(pc(f"M{xm - 26 + i * 10.4:.0f} -110 Q{xm - 28 + i * 10.4 + 5.2:.0f} -134 {xm - 26 + (i + 1) * 10.4:.0f} -110 Z", G1 if i % 2 else G2, (xm - 30, -134, xm + 30, -110), sw=3.5, shade=.2) for i in range(5))
        legs += "".join(_gem_dot(xm, -190 - 62 * k, 5.5, "#c0392b", 2.5) for k in range(4))
    # L1 open arched back frame with gem row, subtle golden filigree rays, and royal velvet bolster
    bx, by0, bh = 176, -150, 330
    filigree = f'<path d="M{-bx + 30} -150 V-280 Q0 -310 {bx - 30} -280 V-150 Z" fill="#9e2f26" opacity=".32" stroke="none"/>'
    filigree += f'<path d="M{-bx + 36} -276 Q0 -304 {bx - 36} -276" fill="none" stroke="{GOLD}" stroke-width="5" opacity=".75"/>'
    # Royal masnad bolster behind Indra's lower back
    bolster = (part("M-148 -170 Q-160 -206 -136 -234 H136 Q160 -206 148 -170 Z", "#a8322a", (-160, -234, 160, -170), shade=.26)
               + f'<path d="M-136 -222 Q0 -232 136 -222" fill="none" stroke="#f4d478" stroke-width="5" opacity=".8"/>'
               + f'<path d="M-140 -196 Q0 -204 140 -196" fill="none" stroke="{GOLD}" stroke-width="3.5" opacity=".55"/>'
               + "".join(f'<ellipse cx="{sg * 144}" cy="-202" rx="14" ry="26" fill="{G1}" stroke-width="4.5"/><circle cx="{sg * 144}" cy="-202" r="6" fill="#2f8f6a" stroke-width="2.5"/>' for sg in (-1, 1)))
    fd = f"M{-bx} {by0} V{-380} Q{-bx} {-500} 0 {-520} Q{bx} {-500} {bx} -380 V{by0} H{bx - 30} V-380 Q{bx - 30} -468 0 -488 Q{-bx + 30} -468 {-bx + 30} -380 V{by0} Z"
    frame = filigree + pc(fd, G1, (-bx, -520, bx, by0), shade=.25, sw=7, rule=True)
    frame += "".join(_gem_dot(_ring_pt(0, -380, bx - 15, 120, math.pi * k / 10)[0],
                              _ring_pt(0, -380, bx - 15, 120, math.pi * k / 10)[1] - 6,
                              6.2, ["#4a6fa8", "#c0392b"][k % 2], 3) for k in range(1, 10))
    frame += "".join(_gem_dot(sg * (bx - 15), -190 - 56 * k, 5.8, ["#2f8f6a", "#c0392b"][k % 2], 2.5) for sg in (-1, 1) for k in range(5))
    # L2 plinth: three steps, lotus petals on step 2, bead frieze on step 3, inlay gems + riser highlights
    p1 = part("M-318 0 L-298 -38 L298 -38 L318 0 Z", G3, (-318, -38, 318, 0), shade=.28) + '<path d="M-296 -34 H296" stroke="#f7dc88" stroke-width="3" opacity=".6"/>'
    p2 = part("M-286 -38 L-268 -72 L268 -72 L286 -38 Z", G2, (-286, -72, 286, -38), shade=.25) + '<path d="M-266 -68 H266" stroke="#f7dc88" stroke-width="3" opacity=".6"/>'
    p3 = part("M-256 -72 L-240 -102 L240 -102 L256 -72 Z", G1, (-256, -102, 256, -72), shade=.22) + '<path d="M-238 -98 H238" stroke="#fff3c8" stroke-width="3.5" opacity=".7"/>'
    pet = "".join(f'<path d="M{-270 + i * 36} -40 Q{-278 + i * 36} -58 {-252 + i * 36} -70 Q{-228 + i * 36} -58 {-234 + i * 36} -40 Z" fill="{"#e9b9bc" if i % 2 else "#f2d2cf"}" stroke-width="4"/>'
                  f'<path d="M{-252 + i * 36} -44 V-64" stroke="#fff4f2" stroke-width="2" opacity=".65"/>' for i in range(15))
    bead = "".join(_gem_dot(-224 + i * 28, -86, 5.2, ["#c0392b", "#2f8f6a", "#4a6fa8"][i % 3], 2.5) for i in range(17))
    inl = "".join(f'<path d="M{-290 + i * 58} -19 l10 -10 l10 10 l-10 10 Z" fill="{GOLD}" stroke-width="3"/>' for i in range(11))
    # L3 seat base with arched panels + cushion top (back half)
    base = part("M-210 -102 H210 V-150 H-210 Z", G2, (-210, -150, 210, -102), shade=.25)
    pan = "".join(f'<path d="M{x - 38} -108 V-130 Q{x - 38} -144 {x} -144 Q{x + 38} -144 {x + 38} -130 V-108 Z" fill="{GD}" stroke-width="4"/>' + _gem_dot(x, -124, 7.5, ["#c0392b", "#2f8f6a", "#c0392b"][j], 3) for j, x in enumerate((-120, 0, 120)))
    cush = (part("M-206 -152 Q-212 -182 -178 -176 Q0 -164 178 -176 Q212 -182 206 -152 Q0 -138 -206 -152 Z", "#c8453a", (-212, -182, 212, -138), shade=.2)
            + f'<path d="M-170 -166 Q0 -150 170 -166" fill="none" stroke="{GOLD}" stroke-width="4" opacity=".8"/>'
            + "".join(f'<circle cx="{x}" cy="{-160 + 10 * (x / 150) ** 2:.0f}" r="4" fill="{GOLD}" stroke="none"/>' for x in (-140, -70, 70, 140)))
    return ring + leaves + jew + fin + legs + frame + bolster + p1 + p2 + p3 + pet + bead + inl + base + pan + cush

def kalpavriksha():
    """Kalpavriksha, wish-fulfilling tree of Nandana, cut-paper: carved golden lotus planter base, forked golden trunk with bark strips, three leaf-cloud clusters each built from three outlined layers of pointed leaves (dark back, mid, light front) in muted jade greens, glowing hanging jewel strands (gold cap, bead, drop), blossoms. Crown half-width about 215. Origin = foot."""
    DK, MD, LT = "#3f6b58", "#5a8c6e", "#86b490"
    # Carved lotus-rimmed golden planter plinth grounding the tree on the palace floor
    planter = (ell(0, 6, 118, 18, "#6b3f14", .22)
               + part("M-104 4 L-92 -22 H92 L104 4 Z", "#b8862a", (-104, -22, 104, 4), shade=.28)
               + part("M-96 -22 L-84 -38 H84 L96 -22 Z", "#e8b838", (-96, -38, 96, -22), shade=.22)
               + "".join(f'<path d="M{-76 + i * 22} -22 Q{-65 + i * 22} -36 {-54 + i * 22} -22 Z" fill="{"#e9b9bc" if i % 2 else "#f5d8d4"}" stroke-width="3"/>' for i in range(7))
               + '<ellipse cx="0" cy="-36" rx="76" ry="9" fill="#5a7a48" stroke-width="4"/>')
    tr = part("M-38 -28 Q-30 -100 -26 -190 L26 -190 Q30 -100 38 -28 Z", "#b8862a", (-40, -190, 40, -28), shade=.3) + "".join(f'<path d="M{x} -32 Q{x * .8:.0f} -100 {x * .6:.0f} -184" fill="none" stroke="#8a5f1c" stroke-width="4" opacity=".75"/>' for x in (-14, 8, 22))
    root = '<path d="M-36 -30 Q-56 -26 -72 -32 M36 -30 Q56 -26 72 -32" fill="none" stroke-width="14"/><path d="M-36 -30 Q-56 -26 -72 -32 M36 -30 Q56 -26 72 -32" fill="none" stroke="#b8862a" stroke-width="7"/>'
    forks = "".join(f'<path d="M0 -170 Q{sg * 40} -230 {sg * 110} -262" fill="none" stroke-width="30"/><path d="M0 -170 Q{sg * 40} -230 {sg * 110} -262" fill="none" stroke="#b8862a" stroke-width="18"/>' for sg in (-1, 1)) + '<path d="M0 -170 V-290" fill="none" stroke-width="30"/><path d="M0 -170 V-290" fill="none" stroke="#b8862a" stroke-width="18"/>'
    def leaf(a, L, W, col, sw=4.5):
        return f'<path transform="rotate({a:.0f})" d="M0 0 Q{W:.0f} {-L * .5:.0f} 0 {-L:.0f} Q{-W:.0f} {-L * .5:.0f} 0 0 Z" fill="{col}" stroke-width="{sw}"/>'
    def cluster(cx, cy, R, cols=(DK, MD, LT)):
        o = f'<g transform="translate({cx} {cy})">'
        o += f'<ellipse rx="{R * .8:.0f}" ry="{R * .62:.0f}" fill="{cols[0]}" stroke="none"/>'
        for L, W, n, ph, col in ((R, R * .2, 13, 0, cols[0]), (R * .82, R * .19, 12, 15, cols[1]), (R * .6, R * .17, 10, 8, cols[2])):
            o += "".join(f'<g transform="scale(1 .78)">{leaf(ph + i * 360 / n, L, W, col)}</g>' for i in range(n))
        o += f'<ellipse cx="{-R * .12:.0f}" cy="{-R * .14:.0f}" rx="{R * .28:.0f}" ry="{R * .2:.0f}" fill="#e2f2dc" opacity=".58" stroke="none"/></g>'
        return o
    cl = cluster(-100, -292, 124) + cluster(100, -292, 124) + cluster(0, -360, 140)
    jew = ""
    for x, y0, ln, c in ((-150, -250, 70, "#c0392b"), (-60, -235, 96, "#4a6fa8"), (40, -240, 80, "#c0392b"), (150, -250, 64, "#e8b838"), (100, -232, 112, "#4a6fa8"), (-100, -236, 60, "#e8b838")):
        # Subtle warm celestial shimmer behind each hanging wish-jewel
        jew += f'<circle cx="{x}" cy="{y0 + ln + 10}" r="18" fill="#ffe9a8" opacity=".32" stroke="none"/>'
        jew += f'<path d="M{x} {y0} v{ln}" stroke-width="3.5"/><circle cx="{x}" cy="{y0 + 6}" r="5" fill="{GOLD}" stroke-width="2.5"/><path d="M{x} {y0 + ln} l-9 -8 l9 -12 l9 12 Z" transform="translate(0 20)" fill="{c}" stroke-width="3.5"/><circle cx="{x - 2}" cy="{y0 + ln + 8}" r="2.2" fill="#fff8e8" opacity=".85" stroke="none"/><circle cx="{x}" cy="{y0 + ln * .5:.0f}" r="5" fill="#fff3d0" stroke-width="2.5"/>'
    blos = "".join(f'<g transform="translate({x} {y})">' + "".join(f'<ellipse cx="{11 * math.cos(a):.0f}" cy="{11 * math.sin(a):.0f}" rx="8" ry="5" transform="rotate({math.degrees(a):.0f} {11 * math.cos(a):.0f} {11 * math.sin(a):.0f})" fill="#f6cad0" stroke-width="3"/>' for a in [k * 1.2566 for k in range(5)]) + f'<circle r="4.5" fill="#ffd98a" stroke-width="2"/></g>' for x, y in ((-60, -380), (58, -352), (-142, -318), (150, -318), (4, -450), (-18, -306), (92, -296)))
    return planter + root + tr + forks + cl + jew + blos

# ---------------------------------------------------------------- backdrop: cut-paper pieces in the figures' crayon style
_bn = [0]
WALL, CREAM, OCH, GOLD2, TERRA, JADE, SKY, DIA = "#f3e4b8", "#fbf3dc", "#d9a028", "#e8b838", "#b4472f", "#4f9a7e", "#a6c9dc", "#e4eef2"
def pc(d, col, box, shade=.22, light=.3, sw=7, rule=False, lit=True):
    """backdrop paper piece: ink-outlined sheet + lit offset sheet (top-left) + shade band (bottom), like part() but with stroke width and even-odd holes"""
    _bn[0] += 1; cid = f"bg{_bn[0]}"; x0, y0, x1, y1 = box; r = ' clip-rule="evenodd" fill-rule="evenodd"' if rule else ''
    o = f'<clipPath id="{cid}"><path d="{d}"{r}/></clipPath><path d="{d}" fill="{col}" stroke-width="{sw}"{r}/>'
    o += f'<g clip-path="url(#{cid})" stroke="none">'
    if lit: o += f'<path d="{d}" fill="{mix(col, "#ffffff", .45)}" opacity="{light}" transform="translate(-8 -10)"{r}/>'
    return o + f'<rect x="{x0}" y="{y1 - (y1 - y0) * .36:.0f}" width="{x1 - x0}" height="{(y1 - y0):.0f}" fill="{mix(col, "#221638", .45)}" opacity="{shade}"/></g>'
def rect(x0, y0, x1, y1, col, **k): return pc(f"M{x0:.0f} {y0:.0f} H{x1:.0f} V{y1:.0f} H{x0:.0f} Z", col, (x0, y0, x1, y1), **k)
def ell(cx, cy, rx, ry, col, op=1.0): return f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{col}" opacity="{op}" stroke="none"/>'
def cloud(x0, x1, y, hgt, col, sw=6, n=5):
    """scalloped paper cloud bank: round bumps on a flat base"""
    st = (x1 - x0) / n; d = f"M{x0:.0f} {y + 26}"
    d += f" L{x0:.0f} {y}"
    for i in range(n):
        a, b = x0 + i * st, x0 + (i + 1) * st; k = hgt * (1.0 if i % 2 else .72)
        d += f" C{a - st * .1:.0f} {y - k:.0f} {b + st * .1:.0f} {y - k:.0f} {b:.0f} {y}"
    d += f" L{x1:.0f} {y + 26} Z"
    return pc(d, col, (x0, y - hgt, x1, y + 26), shade=.16, sw=sw)

def tower(cx, base, w, ntier, col, roof, sw=6, win="#9fc3d4", detail=True):
    """tiered shikhara tower: stacked storeys with ledge slabs and arched windows, ogee spire, amalaka disc, kalash finial and pennant"""
    o = ""; y = base; k = w / 90
    for i in range(ntier):
        cw = w * (1 - .15 * i); h = (74 if i == 0 else 54) * k * (.92 ** i)
        o += rect(cx - cw / 2, y - h, cx + cw / 2, y, col, sw=sw)
        if detail:
            nw = 3 if cw > 70 * k else 2
            for j in range(nw):
                wx = cx - cw / 2 + cw * (j + .5) / nw
                o += f'<path d="M{wx - 6 * k:.0f} {y - h * .25:.0f} V{y - h * .62:.0f} q{6 * k:.0f} {-12 * k:.0f} {12 * k:.0f} 0 V{y - h * .25:.0f} Z" fill="{win}" stroke-width="{max(3, sw * .5):.0f}"/>'
        y -= h
        o += rect(cx - cw / 2 - 7 * k, y - 9 * k, cx + cw / 2 + 7 * k, y, roof, sw=sw, shade=.3)
        y -= 9 * k
    cw = w * (1 - .15 * ntier) * .92; hh = w * .95
    o += pc(f"M{cx - cw / 2:.0f} {y:.0f} Q{cx - cw * .5:.0f} {y - hh * .6:.0f} {cx - cw * .08:.0f} {y - hh:.0f} L{cx + cw * .08:.0f} {y - hh:.0f} Q{cx + cw * .5:.0f} {y - hh * .6:.0f} {cx + cw / 2:.0f} {y:.0f} Z", roof, (cx - cw / 2, y - hh, cx + cw / 2, y), sw=sw)
    ty = y - hh
    o += pc(f"M{cx - 11 * k:.0f} {ty + 2:.0f} a{11 * k:.0f} {6 * k:.0f} 0 1 1 {22 * k:.0f} 0 Z", GOLD2, (cx - 11 * k, ty - 8 * k, cx + 11 * k, ty + 2), sw=max(3, sw * .6))
    o += f'<path d="M{cx:.0f} {ty - 8 * k:.0f} v{-26 * k:.0f}" stroke-width="{max(3, sw * .6):.0f}"/><circle cx="{cx:.0f}" cy="{ty - 38 * k:.0f}" r="{8 * k:.0f}" fill="{GOLD2}" stroke-width="{max(3, sw * .6):.0f}"/>'
    o += f'<path d="M{cx:.0f} {ty - 46 * k:.0f} v{-20 * k:.0f}" stroke-width="{max(3, sw * .5):.0f}"/><path d="M{cx:.0f} {ty - 64 * k:.0f} l{26 * k:.0f} {5 * k:.0f} l{-26 * k:.0f} {8 * k:.0f} Z" fill="{TERRA}" stroke-width="{max(3, sw * .5):.0f}"/>'
    return o

def dome_hall(cx, base, w, col, roof, sw=6, win="#9fc3d4"):
    """Vaijayanta-like palace block: arcaded body, drum and onion dome with kalash, two small corner domelets"""
    k = w / 140; o = rect(cx - w / 2, base - 70 * k, cx + w / 2, base, col, sw=sw)
    for j in range(4):
        wx = cx - w / 2 + w * (j + .5) / 4
        o += f'<path d="M{wx - 9 * k:.0f} {base - 8 * k:.0f} V{base - 40 * k:.0f} q{9 * k:.0f} {-18 * k:.0f} {18 * k:.0f} 0 V{base - 8 * k:.0f} Z" fill="{win}" stroke-width="{max(3, sw * .5):.0f}"/>'
    o += rect(cx - w * .56, base - 82 * k, cx + w * .56, base - 70 * k, roof, sw=sw, shade=.3)
    for sx in (-.38, .38):
        o += pc(f"M{cx + sx * w - 20 * k:.0f} {base - 82 * k:.0f} a{20 * k:.0f} {22 * k:.0f} 0 0 1 {40 * k:.0f} 0 Z", roof, (cx + sx * w - 20 * k, base - 106 * k, cx + sx * w + 20 * k, base - 82 * k), sw=sw)
        o += f'<path d="M{cx + sx * w:.0f} {base - 104 * k:.0f} v{-16 * k:.0f}" stroke-width="{max(3, sw * .5):.0f}"/><circle cx="{cx + sx * w:.0f}" cy="{base - 124 * k:.0f}" r="{5 * k:.0f}" fill="{GOLD2}" stroke-width="{max(2.5, sw * .4):.0f}"/>'
    o += rect(cx - 30 * k, base - 112 * k, cx + 30 * k, base - 82 * k, col, sw=sw)
    o += pc(f"M{cx - 38 * k:.0f} {base - 112 * k:.0f} C{cx - 46 * k:.0f} {base - 160 * k:.0f} {cx - 10 * k:.0f} {base - 170 * k:.0f} {cx:.0f} {base - 196 * k:.0f} C{cx + 10 * k:.0f} {base - 170 * k:.0f} {cx + 46 * k:.0f} {base - 160 * k:.0f} {cx + 38 * k:.0f} {base - 112 * k:.0f} Z", roof, (cx - 46 * k, base - 196 * k, cx + 46 * k, base - 112 * k), sw=sw)
    o += f'<path d="M{cx - 22 * k:.0f} {base - 126 * k:.0f} Q{cx - 26 * k:.0f} {base - 158 * k:.0f} {cx - 6 * k:.0f} {base - 184 * k:.0f}" fill="none" stroke="#fff0c8" stroke-width="{max(2, 4 * k):.1f}" opacity=".65"/>'
    o += f'<path d="M{cx:.0f} {base - 194 * k:.0f} v{-22 * k:.0f}" stroke-width="{max(3, sw * .5):.0f}"/><circle cx="{cx:.0f}" cy="{base - 222 * k:.0f}" r="{7 * k:.0f}" fill="{GOLD2}" stroke-width="{max(3, sw * .5):.0f}"/>'
    return o

def lamp(x, y, sc=1.0):
    """hanging gold lamp: chain links, lotus bowl (2 paper layers), flame; glow = warm stacked translucent paper discs"""
    glow = ell(0, 64, 134, 118, "#ffe49a", .15) + ell(0, 64, 102, 92, "#ffe9a8", .24) + ell(0, 64, 72, 64, "#fff2bc", .32) + ell(0, 62, 44, 40, "#fff8d8", .46)
    chain = "".join(f'<ellipse cx="0" cy="{-56 + 14 * i}" rx="5" ry="8" fill="none" stroke-width="4"/>' for i in range(4))
    bowl = pc("M-34 0 Q-38 42 0 52 Q38 42 34 0 Z", GOLD2, (-38, 0, 38, 52), shade=.3, sw=6) + pc("M-42 -2 Q0 -20 42 -2 L34 8 Q0 -4 -34 8 Z", OCH, (-42, -20, 42, 8), shade=.25, sw=5) + f'<path d="M0 52 v12" stroke-width="5"/><circle cx="0" cy="68" r="6" fill="{GOLD2}" stroke-width="3.5"/>'
    flame = f'<path d="M0 -6 Q-17 -28 0 -52 Q17 -28 0 -6 Z" fill="#f0902a" stroke-width="4"/><path d="M0 -10 Q-7 -24 0 -38 Q7 -24 0 -10 Z" fill="#fff0b0" stroke="none"/>'
    return f'<g transform="translate({x} {y}) scale({sc})">{glow}{chain}{bowl}{flame}</g>'

def pillar(x, w, y0, y1, D=DIA, sw=7):
    """diamond pillar, carved: fluted shaft (alternating paper strips), gold necking bands, inverted-lotus capital, abacus and scroll brackets, lotus-petal base on a stepped plinth"""
    h = w / 2; o = pc(f"M{x - h:.0f} {y1 - 26:.0f} L{x - h + 3:.0f} {y0 + 30:.0f} L{x + h - 3:.0f} {y0 + 30:.0f} L{x + h:.0f} {y1 - 26:.0f} Z", D, (x - h, y0 + 30, x + h, y1 - 26), shade=.2, sw=sw)
    n = 5; fw = w / n
    o += "".join(f'<rect x="{x - h + i * fw + 1:.0f}" y="{y0 + 34:.0f}" width="{fw - 2:.0f}" height="{y1 - y0 - 64:.0f}" fill="{mix(D, "#7a98a8", .22)}" opacity=".55" stroke="none"/>' for i in range(1, n, 2))
    o += f'<rect x="{x - h * .78:.0f}" y="{y0 + 40:.0f}" width="{max(3, w * .07):.0f}" height="{y1 - y0 - 90:.0f}" fill="#ffffff" opacity=".82" stroke="none"/>'
    for yy in (y0 + 52, y0 + (y1 - y0) * .5, y1 - 52):
        o += rect(x - h * 1.08, yy - w * .08, x + h * 1.08, yy + w * .08, GOLD2, sw=max(4, sw * .7), shade=.28)
        o += f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{max(3, w * .038):.0f}" fill="{TERRA}" stroke="none"/><circle cx="{x - 1:.0f}" cy="{yy - 1:.0f}" r="{max(1, w * .014):.1f}" fill="#fff3d0" stroke="none"/>'
    # inverted lotus capital
    pet = "".join(pc(f"M{x - h * 1.05 + i * w * 2.1 / 5:.0f} {y0 + 30:.0f} Q{x - h * 1.1 + (i + .5) * w * 2.1 / 5:.0f} {y0 + 30 + w * .55:.0f} {x - h * 1.05 + (i + 1) * w * 2.1 / 5:.0f} {y0 + 30:.0f} Z", GOLD2 if i % 2 else OCH, (x - h * 1.1, y0 + 30, x + h * 1.1, y0 + 30 + w * .55), shade=.2, sw=max(4, sw * .6)) for i in range(5))
    o += pet
    o += rect(x - w * .62, y0 + 8, x + w * .62, y0 + 30, OCH, sw=sw, shade=.3)
    o += rect(x - w * .8, y0 - 14, x + w * .8, y0 + 8, GOLD2, sw=sw, shade=.28)
    o += "".join(f'<rect x="{x - w * .74 + i * w * 1.48 / 9:.0f}" y="{y0 - 8}" width="{w * .09:.0f}" height="9" fill="{OCH}" stroke="none"/>' for i in range(9))
    for sg in (-1, 1):   # scroll volutes at the abacus ends
        vx, vy, vr = x + sg * w * .66, y0 + 20, max(5, w * .12)
        o += f'<circle cx="{vx:.0f}" cy="{vy:.0f}" r="{vr:.0f}" fill="{GOLD2}" stroke-width="{max(3, sw * .6):.0f}"/><path d="M{vx:.0f} {vy:.0f} m{-vr * .55:.0f} 0 a{vr * .55:.0f} {vr * .55:.0f} 0 1 1 {vr * 1.1:.0f} 0 a{vr * .3:.0f} {vr * .3:.0f} 0 1 1 {-vr * .6:.0f} 0" fill="none" stroke-width="{max(2, sw * .4):.0f}"/>'
    by = y0 + 30 + w * .3 + 9
    o += rect(x - h * 1.06, by - w * .06, x + h * 1.06, by + w * .06, GOLD2, sw=max(4, sw * .6), shade=.3)
    o += "".join(f'<circle cx="{x - h * .85 + i * h * 1.7 / 6:.0f}" cy="{by:.0f}" r="{max(2.5, w * .032):.0f}" fill="{TERRA if i % 2 else "#fff0bd"}" stroke="none"/>' for i in range(7))
    # lotus-petal base + plinth
    bp = "".join(pc(f"M{x - h * 1.1 + i * w * 2.2 / 5:.0f} {y1 - 24:.0f} Q{x - h * 1.15 + (i + .5) * w * 2.2 / 5:.0f} {y1 - 24 - w * .5:.0f} {x - h * 1.1 + (i + 1) * w * 2.2 / 5:.0f} {y1 - 24:.0f} Z", GOLD2 if i % 2 else OCH, (x - h * 1.1, y1 - 24 - w * .5, x + h * 1.1, y1 - 24), shade=.2, sw=max(4, sw * .6)) for i in range(5))
    o += bp + rect(x - w * .6, y1 - 26, x + w * .6, y1 - 10, GOLD2, sw=sw, shade=.3) + rect(x - w * .72, y1 - 12, x + w * .72, y1, OCH, sw=sw, shade=.3)
    return o

def jali(x0, y0, x1, y1, col=TERRA):
    """arched stone-lattice window: frame, sky-tone back sheet, diamond lattice of paper bars"""
    cx = (x0 + x1) / 2; r = (x1 - x0) / 2; d = f"M{x0} {y1} V{y0 + r} Q{x0} {y0} {cx} {y0 - r * .35:.0f} Q{x1} {y0} {x1} {y0 + r} V{y1} Z"
    o = pc(d, GOLD2, (x0 - 8, y0 - 20, x1 + 8, y1), sw=7) + pc(f"M{x0 + 10} {y1 - 8} V{y0 + r} Q{x0 + 10} {y0 + 10} {cx} {y0 + 2:.0f} Q{x1 - 10} {y0 + 10} {x1 - 10} {y0 + r} V{y1 - 8} Z", "#bcd6de", (x0, y0, x1, y1), shade=.12, light=.2, sw=5)
    _bn[0] += 1; cid = f"bg{_bn[0]}"
    o += f'<clipPath id="{cid}"><path d="M{x0 + 12} {y1 - 10} V{y0 + r} Q{x0 + 12} {y0 + 12} {cx} {y0 + 4:.0f} Q{x1 - 12} {y0 + 12} {x1 - 12} {y0 + r} V{y1 - 10} Z"/></clipPath><g clip-path="url(#{cid})" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="butt">'
    st = (x1 - x0) / 3
    o += "".join(f'<path d="M{x0 + i * st:.0f} {y0 - 20} L{x0 + i * st + (y1 - y0 + 40):.0f} {y1 + 20}"/><path d="M{x1 - i * st:.0f} {y0 - 20} L{x1 - i * st - (y1 - y0 + 40):.0f} {y1 + 20}"/>' for i in range(-3, 6))
    return o + '</g>' + f'<circle cx="{cx:.0f}" cy="{y0 + r * .5:.0f}" r="5" fill="{GOLD2}" stroke-width="3"/>'

def festoon(a, b, y, sag):
    """marigold garland: ink-outlined beads along a sagging curve, alternating orange and pale petals, with tassel"""
    o = ""; n = max(6, int(abs(b - a) / 22)); mx = (a + b) / 2
    for i in range(n + 1):
        t = i / n; xx = (1 - t) ** 2 * a + 2 * t * (1 - t) * mx + t * t * b; yy = (1 - t) ** 2 * y + 2 * t * (1 - t) * (y + 2 * sag) + t * t * y
        o += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="9" fill="{"#e8802a" if i % 2 else "#f2c04a"}" stroke-width="4.5"/>'
    return o + f'<path d="M{mx} {y + sag + 8} v18" stroke-width="4"/><circle cx="{mx}" cy="{y + sag + 34}" r="7" fill="{TERRA}" stroke-width="4"/>'

def floor_shadow(x, y, w, L=170, d=34, op=.2):
    """soft cast shadow of a vertical pillar on the floor (light from top-left): two stacked flat paper shapes, wide faint + narrow dark"""
    o = ""
    for k, (s, a) in enumerate(((1.0, op * .6), (.62, op))):
        ww = w * .5 * s
        o += f'<path d="M{x - ww:.0f} {y} L{x + ww:.0f} {y} L{x + ww + L * s * .9:.0f} {y + d} L{x - ww + L * s * .9:.0f} {y + d} Z" fill="#6b3f14" opacity="{a}" stroke="none"/>'
    return o

def sudharma_bg(w=1600, h=900):
    """Sudharma / Pushkaramalini hall (Mahabharata Sabha Parva 7: sun-splendour, storeyed, diamond pillars, gold furniture, Amaravati towers on clouds). Drawn as ink-outlined cut-paper in the crayon filter, in depth layers: sky strips and sun discs / far haze skyline / near skyline / clouds / wall with arches & keystones / upper arcade / ceiling / celestial golden light shafts / far-mid-near pillars with cast shadows / floor and carpet."""
    fy = int(h * .72); SW = 'stroke-linecap="round" stroke-linejoin="round"'
    def G(body, sw=7): return f'<g filter="url(#crayon)" stroke="{INK}" stroke-width="{sw}" {SW}>{body}</g>'
    arch = lambda x, aw, top: f"M{x - aw / 2} {fy - 40} V{top + aw / 2} Q{x} {top - 60} {x + aw / 2} {top + aw / 2} V{fy - 40} Z"
    ARCHES = ((430, 250, 150), (800, 300, 150), (1170, 250, 150))
    # 1 sky: four stacked paper strips with wavy edges, sun-splendour discs
    def strip(y0, y1, col, wav=7):
        d = f"M0 {y0}"
        for i in range(8): d += f" Q{i * 200 + 100} {y0 + (wav if i % 2 else -wav)} {i * 200 + 200} {y0}"
        return pc(d + f" V{y1} H0 Z", col, (0, y0, w, y1), shade=.08, light=.18, sw=5)
    sky = strip(0, 300, "#9ec4da") + strip(190, 420, "#b9d8e6") + strip(360, 520, "#d5dfc9") + strip(470, 700, "#eac89a")
    rays = "".join(f'<path d="M{800 + 215 * math.cos(a - .05):.0f} {320 + 215 * math.sin(a - .05):.0f} L{800 + 360 * math.cos(a):.0f} {320 + 360 * math.sin(a):.0f} L{800 + 215 * math.cos(a + .05):.0f} {320 + 215 * math.sin(a + .05):.0f} Z" fill="#f6d884" opacity=".52" stroke="none"/>' for a in [k * math.pi / 14 for k in range(28)])
    sky += rays + ell(800, 320, 245, 245, "#f2c862", .55) + ell(800, 320, 190, 190, "#f8dc8e", .82) + ell(800, 320, 134, 134, "#fdeeb8", .95) + ell(800, 320, 82, 82, "#fff9e2", 1.0)
    # 2 far haze skyline (pale, small), 3 near skyline (full colour), clouds between
    PALE = lambda c, t: mix(c, "#c9dbe4", t)
    far = "".join(tower(x, 560, 54, 3, PALE("#f0cc70", .55), PALE("#d9a028", .5), sw=4, win=PALE("#9fc3d4", .3), detail=False) for x in (330, 440, 540, 1075, 1185, 1280)) + dome_hall(1100, 560, 90, PALE("#f0cc70", .5), PALE("#b4472f", .55), sw=4)
    mid = tower(372, 590, 76, 4, PALE("#f0cc70", .25), PALE("#d9a028", .2), sw=5) + tower(520, 590, 66, 3, PALE("#f0cc70", .25), PALE("#b4472f", .3), sw=5) + tower(1060, 590, 70, 3, PALE("#f0cc70", .25), PALE("#d9a028", .2), sw=5) + tower(1290, 590, 74, 4, PALE("#f0cc70", .25), PALE("#b4472f", .3), sw=5) + tower(660, 590, 60, 3, PALE("#f0cc70", .25), PALE("#d9a028", .2), sw=5) + tower(950, 590, 60, 3, PALE("#f0cc70", .25), PALE("#d9a028", .2), sw=5)
    haze = (f'<rect x="0" y="455" width="{w}" height="85" fill="#f7eed0" opacity=".46" stroke="none"/>'
            f'<rect x="0" y="545" width="{w}" height="75" fill="#f8efc8" opacity=".52" stroke="none"/>')
    nearr = dome_hall(470, 628, 150, "#f2cf78", TERRA, sw=6) + tower(1218, 628, 96, 5, "#f2cf78", OCH, sw=6) + tower(366, 628, 88, 5, "#f2cf78", TERRA, sw=6) + dome_hall(1100, 628, 120, "#f2cf78", OCH, sw=6)
    banners = "".join(f'<path d="M{x} {y} v-40" stroke-width="4"/><path d="M{x} {y - 40} l30 8 l-30 10 Z" fill="{c}" stroke-width="3.5"/>' for x, y, c in ((300, 500, TERRA), (580, 490, JADE), (1020, 500, TERRA), (1316, 490, JADE)))
    clouds = cloud(260, 600, 600, 46, "#fbf6e6", n=5) + cloud(1000, 1340, 600, 46, "#fbf6e6", n=5) + cloud(600, 1000, 612, 38, "#f6efd8", n=6)
    back = G(sky, 5) + G(far, 4) + haze + G(mid, 5) + G(nearr + banners, 6) + G(clouds, 6)
    # 4 wall with arch holes (even-odd), arch mouldings, carved lotus keystones, sills with balustrade, dado
    wd = f"M0 {fy} V98 H{w} V{fy} Z " + " ".join(arch(x, aw, t) for x, aw, t in ARCHES)
    wall = pc(wd, WALL, (0, 98, w, fy), shade=.14, rule=True, sw=7)
    mould = "".join(f'<path d="{arch(x, aw + 16, t - 8).replace(f"V{fy - 40} Z", f"V{fy - 40}")}" fill="none" stroke-width="26"/><path d="{arch(x, aw + 16, t - 8).replace(f"V{fy - 40} Z", f"V{fy - 40}")}" fill="none" stroke="{GOLD2}" stroke-width="15"/><path d="{arch(x, aw + 4, t - 4).replace(f"V{fy - 40} Z", f"V{fy - 40}")}" fill="none" stroke="#fff0bd" stroke-width="4" opacity=".75"/>' for x, aw, t in ARCHES)
    # Carved lotus keystones at the apex of each arch
    keys = "".join(pc(f"M{x - 22} {t + 36} Q{x} {t + 4} {x + 22} {t + 36} L{x + 14} {t + 54} H{x - 14} Z", TERRA, (x - 22, t + 4, x + 22, t + 54), sw=5)
                   + _gem_dot(x, t + 36, 6.5, GOLD2, 3) for x, aw, t in ARCHES)
    # Spandrel lotus medallions on the wall piers
    spandrels = "".join(f'<circle cx="{sx}" cy="204" r="14" fill="{GOLD2}" stroke-width="4"/><circle cx="{sx}" cy="204" r="6" fill="{TERRA}" stroke-width="2.5"/>' for sx in (260, 608, 992, 1340))
    sill = ""
    for x, aw, t in ARCHES:
        x0, x1 = x - aw / 2 - 6, x + aw / 2 + 6
        sill += "".join(pc(f"M{bx - 7:.0f} {fy - 44} q-4 -10 0 -18 q-3 -10 4 -16 q7 6 4 16 q4 8 0 18 Z", DIA, (bx - 10, fy - 78, bx + 10, fy - 44), shade=.2, sw=4) for bx in [x0 + 14 + i * (x1 - x0 - 28) / 9 for i in range(10)])
        sill += rect(x0, fy - 86, x1, fy - 70, GOLD2, sw=6, shade=.3) + rect(x0 - 8, fy - 46, x1 + 8, fy - 28, OCH, sw=6, shade=.3)
    dado = rect(0, fy - 26, w, fy, TERRA, sw=6, shade=.3) + "".join(f'<circle cx="{x}" cy="{fy - 13}" r="6" fill="{GOLD2}" stroke-width="3"/>' for x in range(30, w, 70))
    # upper storey: small arched windows along the wall above the arches (storeyed hall)
    upper = rect(0, 100, w, 112, OCH, sw=5, shade=.2)
    for x in range(40, w, 80):
        upper += f'<path d="M{x - 17} 168 V148 Q{x - 17} 132 {x} 132 Q{x + 17} 132 {x + 17} 148 V168 Z" fill="#a9c9d6" stroke-width="5"/><path d="M{x} 134 V168" stroke="{GOLD2}" stroke-width="5"/>'
    upper += rect(0, 168, w, 178, GOLD2, sw=5, shade=.3)
    # jali screens on the outer wall, above the trees
    jal = jali(112, 215, 206, 410) + jali(1394, 215, 1488, 410)
    mid_wall = G(wall + mould + keys + spandrels + sill + dado + upper, 7)
    # 5 ceiling: coffered panels with lotus rosettes, beam with terracotta frieze, dentil cornice + ambient occlusion shadow
    ceil = rect(0, -10, w, 58, "#a8702a", sw=6, shade=.25)
    for x in range(0, w, 100):
        ceil += rect(x + 10, 4, x + 90, 46, "#d9a43a", sw=5, shade=.25)
        ceil += f'<path d="M{x + 14} 8 H{x + 86}" stroke="#fff0bd" stroke-width="3" opacity=".55"/>'
        ceil += f'<circle cx="{x + 50}" cy="25" r="11" fill="#f6d680" stroke-width="4"/><circle cx="{x + 50}" cy="25" r="5" fill="{TERRA}" stroke-width="3"/>'
    ceil += rect(0, 56, w, 82, GOLD2, sw=6, shade=.3) + "".join(f'<path d="M{x} 62 q20 -8 40 0 v10 q-20 8 -40 0 Z" fill="{TERRA}" stroke-width="4"/>' for x in range(20, w, 90))
    ceil += rect(0, 80, w, 98, "#b9802c", sw=6, shade=.35)
    ceil_ao = f'<rect x="0" y="98" width="{w}" height="18" fill="#5e3a12" opacity=".16" stroke="none"/>'
    ceil_g = G(ceil, 7) + ceil_ao
    gar = G("".join(festoon(a, b, 106, 30) for a, b in ((20, 330), (330, 620), (980, 1270), (1270, 1580))), 5)
    # 6 pillars: far (thin, paler, thinner ink) / mid / near; wall shadows then pillars, plus floor cast shadows
    FAR, MID, NEAR = (300, 560, 1040, 1300), (215, 1385), (74, 1526)
    wsh = "".join(f'<rect x="{x + w2 / 2:.0f}" y="100" width="{w2 * .55:.0f}" height="{yb - 100}" fill="#8a6a30" opacity=".16" stroke="none"/>' for xs, w2, yb in ((FAR, 46, fy), (MID, 70, fy + 24), (NEAR, 100, fy + 70)) for x in xs)
    fsh = "".join(floor_shadow(x, yb, w2 * .9, L, d, op) for xs, w2, yb, L, d, op in ((FAR, 46, fy, 110, 22, .26), (MID, 70, fy + 24, 150, 30, .32), (NEAR, 100, fy + 70, 200, 40, .36)) for x in xs)
    pf = G("".join(pillar(x, 46, 116, fy, mix(DIA, "#d9c89a", .25), sw=5) for x in FAR), 5)
    pm = G("".join(pillar(x, 70, 108, fy + 24) for x in MID), 7)
    pn = G("".join(pillar(x, 100, 106, fy + 70) for x in NEAR), 8)
    lamps = G("".join(lamp(x, 100, s) for x, s in ((150, 1.0), (470, .8), (1130, .8), (1450, 1.0))), 6)
    # 7 floor: perspective paper bands, skirting, carpet with diamond trim, contact shadows, celestial golden light shafts
    ys = [fy + (h - fy) * (k / 7) ** 1.7 for k in range(8)]
    bands = "".join(f'<path d="M0 {ys[k]:.0f} H{w} V{ys[k + 1] + 2:.0f} H0 Z" fill="{["#e0d2b4", "#d4c4a4"][k % 2]}" stroke-width="5"/>' for k in range(7))
    lines = "".join(f'<path d="M{x} {fy} L{(x - w / 2) * 2.6 + w / 2:.0f} {h}" stroke="#9a8460" stroke-width="5" opacity=".45"/>' for x in range(0, w + 1, 160))
    def medal(cx, cy, r, ky=.24):
        o = f'<g transform="translate({cx} {cy}) scale(1 {ky})">' + f'<circle r="{r}" fill="#e8dcc0" stroke="{GOLD2}" stroke-width="{max(5, r * .09):.0f}"/><circle r="{r * .86:.0f}" fill="none" stroke="#b9945a" stroke-width="3" stroke-dasharray="3 9"/>'
        o += "".join(f'<path transform="rotate({k * 45})" d="M0 {-r * .16:.0f} Q{r * .24:.0f} {-r * .5:.0f} 0 {-r * .8:.0f} Q{-r * .24:.0f} {-r * .5:.0f} 0 {-r * .16:.0f} Z" fill="{["#d89a8a", "#e8b838"][k % 2]}" stroke-width="{max(3, r * .05):.0f}"/>' for k in range(8))
        return o + f'<circle r="{r * .15:.0f}" fill="{TERRA}" stroke-width="3"/></g>'
    inlay = "".join(f'<path d="M0 {ys[k]:.0f} H{w}" stroke="{GOLD2}" stroke-width="{7 + k}" opacity=".85"/>' for k in (2, 5)) + "".join(medal(cx2, cy2, r2) for cx2, cy2, r2 in ((150, 872, 110), (1450, 872, 110), (470, 716, 62), (1130, 716, 62)))
    skirt = rect(0, fy - 2, w, fy + 12, OCH, sw=6, shade=.35)
    carpet = (f'<path d="M700 {fy + 30} L900 {fy + 30} L1160 {h + 10} L440 {h + 10} Z" fill="{TERRA}" stroke-width="7"/><path d="M716 {fy + 42} L884 {fy + 42} L1126 {h + 10} L474 {h + 10} Z" fill="none" stroke="{GOLD2}" stroke-width="9"/><path d="M724 {fy + 52} L876 {fy + 52} L1100 {h + 10} L500 {h + 10} Z" fill="#9a3a28" stroke="none" opacity=".6"/>'
              + "".join(f'<ellipse cx="800" cy="{y}" rx="{rx}" ry="{ry}" fill="{GOLD2}" stroke-width="4.5"/><ellipse cx="800" cy="{y}" rx="{rx * .62:.0f}" ry="{ry * .62:.0f}" fill="{TERRA}" stroke-width="3.5"/><ellipse cx="800" cy="{y}" rx="{rx * .24:.0f}" ry="{ry * .24:.0f}" fill="#f6d680" stroke="none"/>' for y, rx, ry in ((fy + 84, 40, 9), (fy + 146, 64, 15), (fy + 232, 98, 24))))
    cs = "".join(ell(cx2, cy2, rx2, ry2, "#6b3f14", .22) + ell(cx2 + 6, cy2 + 2, rx2 * .66, ry2 * .6, "#6b3f14", .12) for cx2, cy2, rx2, ry2 in ((130, 772, 120, 20), (1500, 772, 120, 20), (418, 856, 90, 14), (556, 806, 80, 12), (1346, 856, 90, 14), (270, 806, 80, 12), (1200, 726, 120, 14), (810, 800, 330, 26)))
    pools = "".join(ell(px, py, rx2, ry2, "#fff3c8", .32) + ell(px, py, rx2 * .6, ry2 * .6, "#fff9e2", .38) for px, py, rx2, ry2 in ((190, 790, 130, 20), (500, 700, 120, 18), (800, 720, 220, 24), (1100, 700, 120, 18), (1420, 800, 130, 20)))
    # Celestial golden sunbeams streaming through the 3 great arches onto the Sudharma floor
    _bn[0] += 1; _sb = f"sb_c_{_bn[0]}"
    sunbeams = (f'<defs><linearGradient id="{_sb}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d0" stop-opacity=".28"/><stop offset=".65" stop-color="#ffe89c" stop-opacity=".14"/><stop offset="1" stop-color="#ffe89c" stop-opacity="0"/></linearGradient></defs>'
                f'<path d="M680 180 L920 180 L1060 {fy + 140} L540 {fy + 140} Z" fill="url(#{_sb})" stroke="none"/>'
                f'<path d="M350 200 L510 200 L600 {fy + 90} L280 {fy + 90} Z" fill="url(#{_sb})" opacity=".65" stroke="none"/>'
                f'<path d="M1090 200 L1250 200 L1320 {fy + 90} L1000 {fy + 90} Z" fill="url(#{_sb})" opacity=".65" stroke="none"/>'
                + "".join(f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="#fff8dc" opacity=".55" stroke="none"/>'
                          for mx, my, mr in ((720, 280, 3.2), (860, 250, 2.8), (780, 360, 2.5), (650, 420, 3.0), (940, 410, 2.6), (440, 320, 2.4), (1160, 330, 2.4), (740, 500, 2.2), (875, 490, 2.8))))
    floor = G(bands + lines + inlay, 5) + pools + cs + G(skirt, 6) + G(carpet, 7)
    return back + mid_wall + G(jal, 7) + ceil_g + gar + wsh + floor + fsh + pf + sunbeams + lamps + pm + pn


def _is_overhead_arm(a):
    """Detect front_pose_engine overhead cleave arms (upper ~ -189 deg / +170 deg raising wrists above crown)."""
    ang = a.upper % 360.0
    if ang > 180.0:
        ang -= 360.0
    return abs(ang) > 115.0


def _is_cross_block_arms(aL, aR):
    """Detect X-block across chest where both forearms cross past midline (upper ~ -26, fore ~ -143)."""
    return aL.upper < -10.0 and aR.upper < -10.0 and aL.fore < -110.0 and aR.fore < -110.0


def _indra_hold_angle_vajra(a, pose_name=None, is_cross=False):
    """Compute a natural dynamic Vajra grip angle for Indra's front-left combat arm."""
    if pose_name == "overhead_cleave_ready" or _is_overhead_arm(a):
        return -18
    if pose_name == "cross_arm_block" or is_cross:
        return 36
    if pose_name == "forward_lunge_strike":
        return -28
    if pose_name == "divine_wrath_roar":
        return -22
    if pose_name == "low_sweep_crouch":
        return -34
    if pose_name == "archer_front_aim":
        return -18
    if pose_name == "victory_salute":
        return -16
    if a.fore < 0:
        return -24
    return -12


def _indra_hold_angle_ankusha(a, pose_name=None, is_cross=False):
    """Compute a natural dynamic Ankusha grip angle for Indra's front-right combat arm."""
    if pose_name == "victory_salute" or (a.upper > 135 and a.fore > 140):
        return 14
    if pose_name == "overhead_cleave_ready" or _is_overhead_arm(a):
        return 18
    if pose_name == "cross_arm_block" or is_cross:
        return -36
    if pose_name == "forward_lunge_strike" or a.ul < 155:
        return 34
    if pose_name == "divine_wrath_roar":
        return 22
    if pose_name == "low_sweep_crouch":
        return 16
    if pose_name == "archer_front_aim":
        return -16
    if a.fore < 0:
        return 22
    return 18


def _indra_default_arms(S, view="front", facing=1):
    """Build Indra's 4 sacred arms (Vajra, Ankusha, Nila Padma, open blessing hand) with clean multi-view staging."""
    import myth_shakti as sh
    if view == "side":
        fd = 1 if facing >= 0 else -1
        near_side = "L" if fd > 0 else "R"
        far_side = "R" if fd > 0 else "L"
        # In crayon_human._arms_side: u_ang = (a.sd * a.upper) * fd, f_ang = max(u_ang + 6, (a.sd * a.fore) * fd).
        # Near arm has a.sd * fd == -1, so negating upper/fore yields positive forward angles.
        # Far arm has a.sd * fd == +1, so positive upper/fore yields positive forward angles.
        # Generous angular separation between all 4 arms + props, 100% mirror-symmetric for facing=1|-1.
        return [
            ch.Arm(near_side, -8, -46, ul=198, fl=194, hand="fist", hold="vajra",
                   hold_angle=32 * fd, dy=4, back=False),
            ch.Arm(far_side, 52, 118, ul=198, fl=194, hand="fist", hold="ankusha",
                   hold_angle=12 * fd, dy=-6, back=False),
            ch.Arm(near_side, 44, 36, ul=192, fl=188, hand="fist", hold="nila_padma",
                   hold_angle=-18 * fd, dy=-10, back=True),
            ch.Arm(far_side, 92, 162, ul=192, fl=186, hand="open", hold=None,
                   hold_angle=0, dy=-16, back=True),
        ]
    return sh._arms(S["arms"])


def _merge_indra_arms(override_arms, S, view="front", facing=1, pose_name=None):
    """Apply 2-arm combat overrides (e.g. from front_pose_engine) onto Indra's 4 sacred arms without losing Vajra/Ankusha/Lotus."""
    if not override_arms:
        return _indra_default_arms(S, view=view, facing=facing)
    if len(override_arms) >= 4:
        return list(override_arms)

    base = _indra_default_arms(S, view="front", facing=facing)
    aL = next((a for a in override_arms if getattr(a, "sd", -1) < 0), None)
    aR = next((a for a in override_arms if getattr(a, "sd", 1) > 0), None)
    if aL is None:
        aL = base[0]
    if aR is None:
        aR = base[1]

    is_cross = _is_cross_block_arms(aL, aR)
    is_ovh = (pose_name == "overhead_cleave_ready") or (_is_overhead_arm(aL) and _is_overhead_arm(aR))
    is_lunge_r = (pose_name == "forward_lunge_strike") or (aR.ul < 155 and not is_cross and not is_ovh)

    if is_ovh:
        # Clear Indra's tall Kirita-mukuta crown so both fists, Vajra, and Ankusha gleam cleanly above/beside the crown!
        front_L = ch.Arm(
            "L", 136, 174, ul=236, fl=228, hand="fist", hold="vajra",
            hold_angle=-18, dy=aL.dy, back=False,
        )
        front_R = ch.Arm(
            "R", 136, 174, ul=236, fl=228, hand="fist", hold="ankusha",
            hold_angle=18, dy=aR.dy, back=False,
        )
    else:
        # Front-Left combat arm preserves Indra's Vajra
        front_L = ch.Arm(
            "L", aL.upper, aL.fore, ul=aL.ul, fl=aL.fl,
            hand="fist", hold="vajra",
            hold_angle=_indra_hold_angle_vajra(aL, pose_name, is_cross=is_cross),
            dy=aL.dy, hold_dx=aL.hold_dx, hold_dy=aL.hold_dy, back=False,
        )
        # Front-Right combat arm preserves Indra's Ankusha (with clean chin clearance on foreshortened lunge thrust)
        r_dx = aR.hold_dx + (18 if is_lunge_r else 0)
        r_dy = aR.hold_dy + (14 if is_lunge_r else 0)
        r_fore = aR.fore + (16 if is_lunge_r and aR.fore < -140 else 0)
        front_R = ch.Arm(
            "R", aR.upper, r_fore, ul=aR.ul, fl=aR.fl,
            hand="fist", hold="ankusha",
            hold_angle=_indra_hold_angle_ankusha(aR, pose_name, is_cross=is_cross),
            dy=aR.dy, hold_dx=r_dx, hold_dy=r_dy, back=False,
        )

    # Back-Left (Nila Padma) & Back-Right (open hand) flare cleanly out of the way of raised front arms
    if is_ovh or _is_overhead_arm(aL):
        back_L = ch.Arm("L", 82, 108, ul=196, fl=190, hand="fist", hold="nila_padma",
                        hold_angle=-28, dy=-10, back=True)
    else:
        back_L = ch.Arm("L", 78, 154, ul=196, fl=192, hand="fist", hold="nila_padma",
                        hold_angle=-14, dy=-14, back=True)

    if is_ovh or _is_overhead_arm(aR) or pose_name == "victory_salute" or (aR.upper > 135 and aR.fore > 140):
        back_R = ch.Arm("R", 82, 108, ul=196, fl=190, hand="open", hold=None,
                        hold_angle=0, dy=-10, back=True)
    else:
        back_R = ch.Arm("R", 78, 154, ul=196, fl=192, hand="open", hold=None,
                        hold_angle=0, dy=-14, back=True)

    return [front_L, front_R, back_L, back_R]


def _indra_kirita_side_tq(F, S):
    """Proportionally calibrated Kirita-mukuta crown and Sahasraksha eye band for Indra in 3/4 and side views."""
    vw = getattr(F, "view", "front")
    g1 = S.get("crown", "#e8c05c")
    g2 = "#d9a83a"
    gd = "#9c6b1c"
    gl = "#fff3c0"
    ruby = "#c8382c"
    emer = "#2f8f6a"
    saph = "#4a6fa8"

    if vw == "side":
        # Seated proportionally on Indra's side cranium with unified tall Kirita height matching front & 3/4 (~y=342 finial)
        crown = (
            f'<path d="M432 638 Q532 612 630 644 L624 600 Q532 572 440 598 Z" fill="{g1}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M442 604 Q532 580 620 606" fill="none" stroke="{gl}" stroke-width="3.5" opacity=".78"/>'
            f'<path d="M454 598 L610 598 L588 486 Q532 466 476 486 Z" fill="{g1}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M476 486 Q532 470 588 486" fill="none" stroke="{gd}" stroke-width="5.5"/>'
            f'<path d="M466 590 L486 494" fill="none" stroke="{gl}" stroke-width="4" opacity=".62"/>'
            f'<path d="M484 486 L580 486 L562 396 Q532 380 502 396 Z" fill="{g2}" stroke="{INK}" stroke-width="6.5"/>'
            f'<path d="M502 396 Q532 384 562 396" fill="none" stroke="{gd}" stroke-width="5"/>'
            f'<path d="M494 480 L508 402" fill="none" stroke="{gl}" stroke-width="3.5" opacity=".58"/>'
            f'<path d="M532 350 L548 396 L516 396 Z" fill="{g1}" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="532" cy="342" r="10.5" fill="{ruby}" stroke="{INK}" stroke-width="4.5"/>'
            f'<circle cx="529" cy="339" r="2.8" fill="#fff8e8" stroke="none"/>'
            + _gem_dot(544, 542, 10.5, emer, 3.8)
            + _gem_dot(540, 442, 9.0, saph, 3.5)
            + _gem_dot(546, 592, 11.5, ruby, 4.0)
            + _gem_dot(488, 608, 6.5, ruby, 2.8)
            + _gem_dot(596, 614, 6.5, ruby, 2.8)
            + "".join(
                f'<g transform="translate({ex} {ey})">'
                f'<path d="M-10 0 Q0 -7.5 10 0 Q0 7.5 -10 0 Z" fill="#fffaf0" stroke="{INK}" stroke-width="2.6"/>'
                f'<circle r="3.4" fill="{INK}" stroke="none"/></g>'
                for ex, ey in ((472, 622), (532, 616), (590, 625))
            )
        )
        F.add("headwear", md._flip(F, crown))
        return

    if vw == "three_quarter":
        raw_k = ch.KIRITA(F)
        eyes_tq = "".join(
            f'<g transform="translate({466 + i * 44} {618 - 6 * math.sin(i * 0.65):.1f})">'
            f'<path d="M-10.5 0 Q0 -8.5 10.5 0 Q0 8.5 -10.5 0 Z" fill="#fffaf0" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle r="3.5" fill="{INK}" stroke="none"/></g>'
            for i in range(4)
        )
        crown_tq = f'<g transform="translate(546 636) scale(0.88 0.98) translate(-540 -636)">{raw_k}</g>{eyes_tq}'
        F.add("headwear", md._flip(F, crown_tq))


def _indra_side_moustache(F, S):
    """Bold, crisp royal handlebar moustache for Indra in side profile."""
    hc = S.get("hair", "#2b2220")
    lt_b = "#5a4640"
    hm = F._head_metrics_side()
    jx = hm["jaw_x"]
    my = hm["chin_y"] - 42.0
    mx = jx - 1.0
    stache = (
        f'<path d="M{jx + 11:.1f} {my - 13:.1f} '
        f'Q{mx - 10:.1f} {my - 26:.1f} {mx - 42:.1f} {my - 4:.1f} '
        f'Q{mx - 62:.1f} {my + 10:.1f} {mx - 74:.1f} {my - 14:.1f} '
        f'Q{mx - 66:.1f} {my - 26:.1f} {mx - 54:.1f} {my - 18:.1f} '
        f'Q{mx - 60:.1f} {my - 10:.1f} {mx - 52:.1f} {my - 6:.1f} '
        f'Q{mx - 36:.1f} {my + 14:.1f} {mx - 8:.1f} {my + 2:.1f} '
        f'Q{jx + 4:.1f} {my + 1:.1f} {jx + 11:.1f} {my - 3:.1f} Z" '
        f'fill="{hc}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M{mx + 1:.1f} {my - 10:.1f} Q{mx - 22:.1f} {my - 14:.1f} {mx - 48:.1f} {my - 3:.1f}" '
        f'fill="none" stroke="{lt_b}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
    )
    F.add("face", md._flip(F, stache))


def _indra_side_cloth_and_eyes(F, S, gd, gl):
    """Fitted royal blue uttariya sash, jeweled waistband, and Sahasraksha shoulder eyes for Indra in side view."""
    sa = S["sash"]
    band = "M494 932 Q548 926 584 946 Q632 1044 612 1236 Q586 1252 558 1246 Q558 1086 494 932 Z"
    upper_svg = (
        f'<path d="{band}" transform="translate(5 8)" fill="#221638" opacity=".22" stroke="none"/>'
        f'<path d="{band}" fill="{sa}" stroke="{INK}" stroke-width="7"/>'
        f'<path d="M498 936 Q562 1084 562 1242" fill="none" stroke="{gd}" stroke-width="8"/>'
        f'<path d="M580 950 Q624 1046 606 1228" fill="none" stroke="{mix(sa, "#ffffff", .42)}" stroke-width="4.5" opacity=".72"/>'
        f'<path d="M542 1018 Q574 1082 582 1156" fill="none" stroke="{mix(sa, "#221638", .35)}" stroke-width="3.5" opacity=".45"/>'
        f'<path d="M598 1240 Q616 1304 604 1368 L572 1356 Q582 1300 570 1248 Z" fill="{sa}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M574 1360 L606 1372" stroke="{gd}" stroke-width="7"/>'
        + "".join(f'<circle cx="{536 + i * 13}" cy="{968 + i * 44}" r="4.5" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(5))
    )
    chest_eyes = "".join(
        f'<g transform="translate({ex} {ey})">'
        f'<path d="M-10.5 0 Q0 -7.5 10.5 0 Q0 7.5 -10.5 0 Z" fill="#fffaf0" stroke="{INK}" stroke-width="2.6"/>'
        f'<circle r="3.4" fill="{INK}" stroke="none"/></g>'
        for ex, ey in ((596, 1002), (602, 1038))
    )
    F.add("upper", md._flip(F, upper_svg + chest_eyes))

    gems = ""
    for i in range(5):
        gx = 462 + i * 34
        gy = 1262 + 6 * (1 - abs(i - 2) / 2.2)
        gcol = ["#c0392b", S.get("gem", "#4a6fa8")][i % 2]
        gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="6.5" fill="{gcol}" stroke-width="3.5"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2" fill="#fff8e8" opacity=".85" stroke="none"/>'
    gem_c = S.get("gem", "#4a6fa8")
    buckle = f'<ellipse cx="576" cy="1268" rx="14" ry="18" fill="{gd}" stroke="{INK}" stroke-width="4.5"/><circle cx="577" cy="1268" r="6" fill="{gem_c}" stroke="{INK}" stroke-width="2.5"/><circle cx="575" cy="1265" r="2" fill="#fff8e8" stroke="none" opacity=".88"/>'
    lower_svg = (
        f'<path d="M444 1244 Q530 1278 616 1244 L616 1280 Q530 1314 444 1280 Z" fill="#221638" opacity=".18" stroke="none"/>'
        f'<path d="M444 1238 Q530 1272 616 1238 L616 1272 Q530 1306 444 1272 Z" fill="{gd}" stroke="{INK}" stroke-width="7"/>'
        f'<path d="M450 1246 Q530 1282 610 1246" fill="none" stroke="{gl}" stroke-width="3.5" opacity=".85"/>'
        + gems + buckle
        + f'<path d="M558 1284 Q556 1364 578 1412 Q600 1364 594 1282 Z" fill="{sa}" stroke="{INK}" stroke-width="5.5"/>'
    )
    F.add("lower2", md._flip(F, lower_svg))


def _indra_tq_cloth_and_eyes(F, S, gd, gl):
    """Fitted royal blue uttariya sash, jeweled waistband, and Sahasraksha shoulder eyes for Indra in 3/4 view."""
    sa = S["sash"]
    band = "M418 936 Q466 922 500 932 Q594 1024 648 1218 Q626 1240 604 1248 Q536 1090 418 936 Z"
    upper_svg = (
        f'<path d="{band}" transform="translate(6 9)" fill="#221638" opacity=".24" stroke="none"/>'
        f'<path d="{band}" fill="{sa}" stroke="{INK}" stroke-width="7.5"/>'
        f'<path d="M424 940 Q536 1090 606 1244" fill="none" stroke="{gd}" stroke-width="8.5"/>'
        f'<path d="M498 936 Q592 1032 642 1210" fill="none" stroke="{mix(sa, "#ffffff", .4)}" stroke-width="5" opacity=".68"/>'
        f'<path d="M628 1232 Q648 1298 636 1364 L604 1350 Q616 1298 604 1250 Z" fill="{sa}" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M606 1358 L638 1372" stroke="{gd}" stroke-width="7.5"/>'
        + "".join(f'<circle cx="{474 + i * 22}" cy="{960 + i * 36 + (i * i) * .5:.0f}" r="4.8" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(6))
    )
    up_tq = "".join(
        f'<g transform="translate({sx} {1012 + dy})">'
        f'<path d="M-11 0 Q0 -8 11 0 Q0 8 -11 0 Z" fill="#fffaf0" stroke="{INK}" stroke-width="2.8"/>'
        f'<circle r="3.6" fill="{INK}" stroke="none"/></g>'
        for sx in (432, 624) for dy in (0, 38)
    )
    F.add("upper", md._flip(F, upper_svg + up_tq))

    gems = ""
    for i in range(6):
        gx = 426 + i * 41
        gy = 1262 + 10 * (1 - abs(i - 2.5) / 2.8)
        gcol = ["#c0392b", S.get("gem", "#4a6fa8")][i % 2]
        gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="7" fill="{gcol}" stroke-width="3.8"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2.1" fill="#fff8e8" opacity=".85" stroke="none"/>'
    gem_c = S.get("gem", "#4a6fa8")
    buckle = f'<ellipse cx="554" cy="1272" rx="18" ry="20" fill="{gd}" stroke="{INK}" stroke-width="5"/><circle cx="554" cy="1272" r="7.5" fill="{gem_c}" stroke="{INK}" stroke-width="2.8"/><circle cx="551" cy="1269" r="2.2" fill="#fff8e8" stroke="none" opacity=".88"/>'
    lower_svg = (
        f'<path d="M406 1244 Q534 1288 656 1244 L656 1282 Q534 1326 406 1282 Z" fill="#221638" opacity=".18" stroke="none"/>'
        f'<path d="M406 1236 Q534 1280 656 1236 L656 1272 Q534 1316 406 1272 Z" fill="{gd}" stroke="{INK}" stroke-width="7.5"/>'
        f'<path d="M414 1246 Q534 1290 648 1246" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".85"/>'
        + gems + buckle
        + f'<path d="M534 1288 Q528 1376 554 1426 Q580 1376 572 1288 Z" fill="{sa}" stroke="{INK}" stroke-width="6"/>'
    )
    F.add("lower2", md._flip(F, lower_svg))


def _indra_front_combat_cloth(F, S, gd, gl):
    """Front-view royal sash, jeweled waistband, and crouch-fitted fishtail pleat for dynamic leg stances (no floating static hem)."""
    sa, dh = S["sash"], S["dhoti"]
    dk, lt = mix(dh, "#221638", .35), mix(dh, "#ffffff", .4)
    band = "M424 934 Q470 920 500 930 Q600 1020 664 1218 Q640 1240 616 1250 Q540 1090 424 934 Z"
    F.add("upper",
          f'<path d="{band}" transform="translate(6 10)" fill="#221638" opacity=".24" stroke="none"/>'
          f'<path d="{band}" fill="{sa}" stroke-width="8"/>'
          f'<path d="M430 938 Q540 1090 618 1246" fill="none" stroke="{gd}" stroke-width="9"/>'
          f'<path d="M498 934 Q598 1030 656 1210" fill="none" stroke="{mix(sa, "#ffffff", .4)}" stroke-width="5" opacity=".68"/>'
          f'<path d="M560 1000 Q600 1060 624 1120 M520 1000 Q560 1070 592 1130" fill="none" stroke="{mix(sa, "#221638", .35)}" stroke-width="4" opacity=".5"/>'
          f'<path d="M640 1232 Q664 1300 650 1368 L616 1352 Q630 1300 616 1252 Z" fill="{sa}" stroke-width="6"/><path d="M618 1360 L652 1376" stroke="{gd}" stroke-width="8"/>'
          + "".join(f'<circle cx="{478 + i * 24}" cy="{958 + i * 36 + (i * i) * .6:.0f}" r="5" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(6)))

    gems = ""
    for i in range(7):
        gx = 422 + i * 39
        gy = 1262 + 11 * (1 - abs(i - 3) / 3)
        gcol = ["#c0392b", S.get("gem", "#4a6fa8")][i % 2]
        gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="7.5" fill="{gcol}" stroke-width="4"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2.2" fill="#fff8e8" opacity=".85" stroke="none"/>'

    # Fit fishtail pleat bottom dynamically to the knee-bend height so it never hangs below crouched dhoti
    lg = F.legs or {}
    th_max = max(abs(float(lg.get("L", {}).get("thigh", 0))), abs(float(lg.get("R", {}).get("thigh", 0))))
    y_bot = int(1740 - min(135.0, th_max * 2.7))
    pts = f"M492 1290 L588 1290 L608 {y_bot} " + "".join(
        f"L{608 - (i + 1) * 28.0:.0f} {y_bot + (18 if i % 2 == 0 else -4)} " for i in range(7)
    ) + f"L472 {y_bot} Z"
    fishtail = (
        f'<path d="{pts}" fill="{lt}" stroke-width="7"/>'
        + "".join(f'<path d="M{500 + i * 15} 1300 Q{496 + i * 16} {(1300 + y_bot) // 2} {472 + i * 20} {y_bot - 8}" fill="none" stroke="{dk}" stroke-width="4" opacity=".55"/>' for i in range(7))
        + f'<path d="M472 {y_bot - 4} L608 {y_bot - 4}" stroke="{gd}" stroke-width="9"/>'
    )

    gem_c = S.get("gem", "#4a6fa8")
    buckle = f'<ellipse cx="540" cy="1274" rx="20" ry="22" fill="{gd}" stroke-width="5.2"/><circle cx="540" cy="1274" r="8.5" fill="{gem_c}" stroke-width="3"/><circle cx="537" cy="1271" r="2.4" fill="#fff8e8" stroke="none" opacity=".88"/>'
    F.add("lower2",
          f'<path d="M398 1244 Q540 1292 682 1244 L682 1284 Q540 1332 398 1284 Z" fill="#221638" opacity=".18" stroke="none"/>'
          f'<path d="M398 1236 Q540 1284 682 1236 L682 1274 Q540 1322 398 1274 Z" fill="{gd}" stroke-width="8"/>'
          f'<path d="M406 1246 Q540 1296 674 1246" fill="none" stroke="{gl}" stroke-width="4" opacity=".85"/>'
          + gems + buckle
          + f'<path d="M520 1290 Q512 1380 540 1430 Q568 1380 560 1290 Z" fill="{sa}" stroke-width="6"/>'
          + ("" if F.pose == "seat" else fishtail))



# ---- Indra 4-Arm All-Weapon Combat Engine (v12: delegates to multi_arm_combat.apply_all_weapon_combat with self-contained fallback)
_INDRA_PROP_LEN = {"vajra": 220, "ankusha": 225, "nila_padma": 150}


def _copy_indra_arm(a, **upd):
    return ch.Arm(
        side=upd.get("side", "L" if a.sd < 0 else "R"),
        upper=upd.get("upper", a.upper),
        fore=upd.get("fore", a.fore),
        ul=upd.get("ul", a.ul),
        fl=upd.get("fl", a.fl),
        hand=upd.get("hand", a.hand),
        hold=upd.get("hold", a.hold),
        hold_angle=upd.get("hold_angle", a.hold_angle),
        dy=upd.get("dy", a.dy),
        hold_dy=upd.get("hold_dy", a.hold_dy),
        hold_dx=upd.get("hold_dx", a.hold_dx),
        back=upd.get("back", a.back),
    )


def _delegate_indra_multi_arm(arms, combat_combo, combat_phase, arm_swings, view, facing):
    """Delegate to multi_arm_combat.apply_all_weapon_combat when available; return (arms, body_defaults, fx_svg) or None."""
    try:
        import inspect
        import multi_arm_combat as _mac
        fn = getattr(_mac, "apply_all_weapon_combat", None)
        if not callable(fn):
            return None
        sig = inspect.signature(fn)
        params = sig.parameters
        cand = {
            "arms": arms,
            "combo": combat_combo,
            "combat_combo": combat_combo,
            "phase": combat_phase,
            "combat_phase": combat_phase,
            "arm_swings": arm_swings,
            "view": view,
            "facing": facing,
            "deity": "indra",
            "character": "indra",
        }
        kw = {k: v for k, v in cand.items() if k in params}
        if not kw and any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()):
            kw = dict(arms=arms, combo=combat_combo, phase=combat_phase, arm_swings=arm_swings, view=view, facing=facing, deity="indra")
        res = fn(**kw)
        if res is None:
            return None
        if isinstance(res, dict) and res.get("arms"):
            return (list(res["arms"]), dict(res.get("body") or res.get("body_defaults") or {}), res.get("fx") or res.get("fx_svg"))
        if isinstance(res, tuple):
            if len(res) == 2:
                r_arms, sec = res
                if isinstance(sec, dict):
                    return (list(r_arms), dict(sec), None)
                return (list(r_arms), {}, sec)
            if len(res) >= 3:
                return (list(res[0]), dict(res[1] or {}), res[2])
        if isinstance(res, list) and res:
            return (list(res), {}, None)
    except Exception:
        return None
    return None


def _indra_arm_joints_view(a, view="front", facing=1, sw=148, db=0.1):
    """Compute exact (S, E, W) wrist coordinates matching crayon_human._arms/_arms_tq/_arms_side."""
    fd = 1 if facing >= 0 else -1
    if view == "side":
        is_far = (a.sd == fd) or a.back
        sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
        sy = 982.0 + a.dy
        u_ang = (a.sd * a.upper) * fd
        f_ang = max(u_ang + 6.0, (a.sd * a.fore) * fd)
        ex = sx + fd * a.ul * math.sin(math.radians(u_ang))
        ey = sy + a.ul * math.cos(math.radians(u_ang))
        wx = ex + fd * a.fl * math.sin(math.radians(f_ang))
        wy = ey + a.fl * math.cos(math.radians(f_ang))
        return (sx, sy), (ex, ey), (wx, wy)
    if view == "three_quarter":
        is_far = (a.sd == fd) or a.back
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        return a.joints(sw_a)
    return a.joints(sw - 8 if sw != 148 else 140)


def _indra_weapon_tip(W, a):
    """Compute held weapon tip (tx, ty) and length L from wrist W and hold_angle."""
    L = _INDRA_PROP_LEN.get(a.hold, 80) if a.hold else 55
    rad = math.radians(a.hold_angle)
    gx = W[0] + a.hold_dx
    gy = W[1] + a.hold_dy
    return (gx + L * math.sin(rad), gy - L * math.cos(rad)), L


def _guard_indra_face_clearance(arms, view="front", facing=1):
    """Guarantee zero occlusion of Indra's face, Sahasraksha eyes, moustache, and Kirita-mukuta crown."""
    fd = 1 if facing >= 0 else -1
    fcx = 540.0 + (18.0 * fd if view == "side" else (8.0 * fd if view == "three_quarter" else 0.0))
    fcy = 735.0
    frx = 152.0 if view == "side" else 146.0
    fry = 175.0
    out = []
    for a in arms:
        cur = _copy_indra_arm(a)
        for _ in range(6):
            _, _, W = _indra_arm_joints_view(cur, view=view, facing=fd)
            tip, _ = _indra_weapon_tip(W, cur)
            mid = ((W[0] + tip[0]) * 0.5, (W[1] + tip[1]) * 0.5)
            vals = [((px - fcx) / frx) ** 2 + ((py - fcy) / fry) ** 2 for px, py in (W, mid, tip)]
            if min(vals) >= 1.04:
                break
            if view == "side":
                u_ang = (cur.sd * cur.upper) * fd
                if u_ang >= 0:
                    cur = _copy_indra_arm(cur, hold_angle=round(cur.hold_angle + 12.0 * fd, 1))
                else:
                    cur = _copy_indra_arm(cur, hold_angle=round(cur.hold_angle - 12.0 * fd, 1))
            else:
                sd = cur.sd
                cur = _copy_indra_arm(
                    cur,
                    upper=round(max(36.0, min(148.0, cur.upper + 8.0)), 1),
                    hold_angle=round(cur.hold_angle + sd * 12.0, 1),
                )
        out.append(cur)
    return out


def _apply_indra_arm_swings(arms, arm_swings):
    """Apply optional per-arm swing overrides (dict by index/weapon or list/tuple)."""
    if not arm_swings:
        return arms
    out = []
    for idx, a in enumerate(arms):
        sw = None
        if isinstance(arm_swings, dict):
            if idx in arm_swings:
                sw = arm_swings[idx]
            elif a.hold and a.hold in arm_swings:
                sw = arm_swings[a.hold]
        elif isinstance(arm_swings, (list, tuple)) and idx < len(arm_swings):
            sw = arm_swings[idx]
        if sw is None:
            out.append(a)
            continue
        if isinstance(sw, (int, float)):
            v = max(-1.5, min(1.5, float(sw)))
            out.append(_copy_indra_arm(
                a,
                upper=round(a.upper + v * 22.0, 1),
                fore=round(a.fore + v * 28.0, 1),
                hold_angle=round(a.hold_angle + a.sd * v * 18.0, 1),
            ))
        elif isinstance(sw, (list, tuple)):
            du = float(sw[0]) if len(sw) > 0 else 0.0
            df = float(sw[1]) if len(sw) > 1 else 0.0
            dh = float(sw[2]) if len(sw) > 2 else 0.0
            out.append(_copy_indra_arm(a, upper=round(a.upper + du, 1), fore=round(a.fore + df, 1), hold_angle=round(a.hold_angle + dh, 1)))
        elif isinstance(sw, dict):
            upd = {}
            if "swing" in sw:
                v = float(sw["swing"])
                upd["upper"] = round(a.upper + v * 22.0, 1)
                upd["fore"] = round(a.fore + v * 28.0, 1)
                upd["hold_angle"] = round(a.hold_angle + a.sd * v * 18.0, 1)
            for fld in ("upper", "fore", "hold_angle", "dy", "ul", "fl"):
                if fld in sw:
                    upd[fld] = round(float(sw[fld]), 1)
            for fld in ("du", "df", "dh"):
                if fld in sw:
                    tgt = {"du": "upper", "df": "fore", "dh": "hold_angle"}[fld]
                    upd[tgt] = round(upd.get(tgt, getattr(a, tgt)) + float(sw[fld]), 1)
            out.append(_copy_indra_arm(a, **upd))
        else:
            out.append(a)
    return out


def _indra_all_weapon_combat(S, combo="all_weapons_barrage", phase=0.5, arm_swings=None, view="front", facing=1):
    """Build Indra's 4-arm simultaneous all-weapon fighting pose (Vajra thunderbolt thrust + Ankusha hook sweep + Nila Padma radiance + warrior guard)."""
    cname = str(combo or "all_weapons_barrage").strip().lower().replace("-", "_").replace(" ", "_")
    fd = 1 if facing >= 0 else -1
    ph = float(phase)
    wave = math.sin((ph - 0.5) * math.pi * 2.0)
    body_defaults = {}

    if cname in ("raudra_final_strike", "raudra", "final_strike"):
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 6.0 * fd
        body_defaults["head_tilt"] = 2.5 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 24, "knee": 16}, "R": {"thigh": -24, "knee": 14}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 22, "knee": 12}, "R": {"thigh": 18, "knee": 10}}
    elif cname in ("divine_whirlwind_slash", "whirlwind_slash", "whirlwind"):
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 5.0 * fd
        body_defaults["head_tilt"] = 2.0 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 22, "knee": 16}, "R": {"thigh": -22, "knee": 14}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 18, "knee": 10}, "R": {"thigh": 18, "knee": 10}}
    elif cname in ("defensive_mandala_ward", "guardian_ward", "ward"):
        body_defaults["expression"] = "stern"
        body_defaults["tilt"] = 2.0 * fd
        if view != "side":
            body_defaults["legs"] = {"L": {"thigh": 16, "knee": 10}, "R": {"thigh": 16, "knee": 10}}
    else:
        # all_weapons_barrage
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 4.5 * fd
        body_defaults["head_tilt"] = 2.0 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 20, "knee": 14}, "R": {"thigh": -20, "knee": 12}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 18, "knee": 10}, "R": {"thigh": 18, "knee": 10}}

    if view == "side":
        near_side = "L" if fd > 0 else "R"
        far_side = "R" if fd > 0 else "L"
        def _side_arm(sd_name, target_u, target_f, hold_p, hold_a, hand_t, dy_v, back_f, ul_v=200, fl_v=196):
            sd_num = -1 if sd_name == "L" else 1
            f_use = max(target_u + 10.0, target_f)
            return ch.Arm(
                sd_name, round(target_u * sd_num * fd, 1), round(f_use * sd_num * fd, 1),
                ul=ul_v, fl=fl_v, hand=hand_t, hold=hold_p,
                hold_angle=round(hold_a * fd, 1), dy=dy_v, back=back_f,
            )
        if cname in ("raudra_final_strike", "raudra", "final_strike"):
            arms = [
                _side_arm(near_side, 86 + 10 * wave, 114 + 8 * wave, "vajra", 64, "fist", -2, False, 208, 204),
                _side_arm(far_side, 44 - 8 * wave, 82 - 8 * wave, "ankusha", 48, "fist", 4, False, 202, 198),
                _side_arm(near_side, -78 + 6 * wave, -48 + 6 * wave, "nila_padma", -42, "fist", -12, True, 194, 190),
                _side_arm(far_side, -134 - 6 * wave, -104 - 6 * wave, None, 0, "open", -16, True, 194, 188),
            ]
        else:
            arms = [
                _side_arm(near_side, 76 + 10 * wave, 108 + 10 * wave, "vajra", 56, "fist", 0, False, 204, 200),
                _side_arm(far_side, 38 - 8 * wave, 74 - 8 * wave, "ankusha", 42, "fist", 4, False, 200, 196),
                _side_arm(near_side, -66 + 8 * wave, -38 + 8 * wave, "nila_padma", -36, "fist", -10, True, 194, 190),
                _side_arm(far_side, -126 - 6 * wave, -96 - 6 * wave, None, 0, "open", -16, True, 194, 188),
            ]
    elif view == "three_quarter":
        if cname in ("raudra_final_strike", "raudra", "final_strike"):
            # Dramatic 3/4 Raudra Final Strike: Vajra surges high-outward in a climactic thunderbolt cleave,
            # Ankusha sweeps low-wide in fierce counter-arc, Nila Padma radiates high-left, warrior guard flares high-right!
            arms = [
                ch.Arm("L", round(94 + 8 * wave, 1), round(128 + 8 * wave, 1), ul=214, fl=210, hand="fist", hold="vajra", hold_angle=round(-64 - 6 * wave, 1), dy=-6, back=False),
                ch.Arm("R", round(44 - 6 * wave, 1), round(76 - 8 * wave, 1), ul=208, fl=204, hand="fist", hold="ankusha", hold_angle=round(56 + 6 * wave, 1), dy=6, back=False),
                ch.Arm("L", round(126 + 5 * wave, 1), round(160 + 5 * wave, 1), ul=198, fl=194, hand="fist", hold="nila_padma", hold_angle=round(-26 - 4 * wave, 1), dy=-16, back=True),
                ch.Arm("R", round(112 - 5 * wave, 1), round(148 - 5 * wave, 1), ul=198, fl=194, hand="open", hold=None, hold_angle=0, dy=-14, back=True),
            ]
        else:
            arms = [
                ch.Arm("L", round(68 + 10 * wave, 1), round(106 + 12 * wave, 1), ul=204, fl=200, hand="fist", hold="vajra", hold_angle=round(-46 - 8 * wave, 1), dy=0, back=False),
                ch.Arm("R", round(58 - 8 * wave, 1), round(96 - 10 * wave, 1), ul=202, fl=198, hand="fist", hold="ankusha", hold_angle=round(42 + 8 * wave, 1), dy=2, back=False),
                ch.Arm("L", round(110 + 6 * wave, 1), round(150 + 6 * wave, 1), ul=196, fl=192, hand="fist", hold="nila_padma", hold_angle=round(-24 - 4 * wave, 1), dy=-14, back=True),
                ch.Arm("R", round(108 - 6 * wave, 1), round(148 - 6 * wave, 1), ul=196, fl=192, hand="open", hold=None, hold_angle=0, dy=-14, back=True),
            ]
    else:
        # front view: all 4 arms dynamically separated and actively fighting simultaneously
        if cname in ("raudra_final_strike", "raudra", "final_strike"):
            arms = [
                ch.Arm("L", round(78 + 10 * wave, 1), round(118 + 10 * wave, 1), ul=208, fl=204, hand="fist", hold="vajra", hold_angle=round(-56 - 8 * wave, 1), dy=-2, back=False),
                ch.Arm("R", round(64 - 8 * wave, 1), round(106 - 10 * wave, 1), ul=204, fl=200, hand="fist", hold="ankusha", hold_angle=round(48 + 8 * wave, 1), dy=2, back=False),
                ch.Arm("L", round(118 + 6 * wave, 1), round(154 + 6 * wave, 1), ul=198, fl=194, hand="fist", hold="nila_padma", hold_angle=round(-28 - 4 * wave, 1), dy=-16, back=True),
                ch.Arm("R", round(118 - 6 * wave, 1), round(154 - 6 * wave, 1), ul=198, fl=194, hand="open", hold=None, hold_angle=0, dy=-16, back=True),
            ]
        elif cname in ("divine_whirlwind_slash", "whirlwind_slash", "whirlwind"):
            arms = [
                ch.Arm("L", round(86 + 12 * wave, 1), round(128 + 12 * wave, 1), ul=204, fl=200, hand="fist", hold="vajra", hold_angle=round(-62 - 8 * wave, 1), dy=-2, back=False),
                ch.Arm("R", round(48 - 10 * wave, 1), round(86 - 12 * wave, 1), ul=204, fl=200, hand="fist", hold="ankusha", hold_angle=round(52 + 8 * wave, 1), dy=4, back=False),
                ch.Arm("L", round(116 + 8 * wave, 1), round(152 + 8 * wave, 1), ul=196, fl=192, hand="fist", hold="nila_padma", hold_angle=round(-30, 1), dy=-16, back=True),
                ch.Arm("R", round(110 - 8 * wave, 1), round(146 - 8 * wave, 1), ul=196, fl=192, hand="open", hold=None, hold_angle=0, dy=-16, back=True),
            ]
        elif cname in ("defensive_mandala_ward", "guardian_ward", "ward"):
            arms = [
                ch.Arm("L", 52, 92, ul=200, fl=196, hand="fist", hold="vajra", hold_angle=-28, dy=0, back=False),
                ch.Arm("R", 52, 92, ul=200, fl=196, hand="fist", hold="ankusha", hold_angle=28, dy=0, back=False),
                ch.Arm("L", 104, 148, ul=196, fl=192, hand="fist", hold="nila_padma", hold_angle=-20, dy=-14, back=True),
                ch.Arm("R", 104, 148, ul=196, fl=192, hand="open", hold=None, hold_angle=0, dy=-14, back=True),
            ]
        else:
            # all_weapons_barrage front: crackling Vajra thrust + Ankusha hook sweep + Nila Padma radiance + warrior guard
            arms = [
                ch.Arm("L", round(66 + 10 * wave, 1), round(106 + 12 * wave, 1), ul=206, fl=202, hand="fist", hold="vajra", hold_angle=round(-46 - 8 * wave, 1), dy=0, back=False),
                ch.Arm("R", round(58 - 8 * wave, 1), round(98 - 10 * wave, 1), ul=204, fl=200, hand="fist", hold="ankusha", hold_angle=round(44 + 8 * wave, 1), dy=2, back=False),
                ch.Arm("L", round(112 + 6 * wave, 1), round(152 + 6 * wave, 1), ul=198, fl=194, hand="fist", hold="nila_padma", hold_angle=round(-24 - 4 * wave, 1), dy=-14, back=True),
                ch.Arm("R", round(112 - 6 * wave, 1), round(152 - 6 * wave, 1), ul=198, fl=194, hand="open", hold=None, hold_angle=0, dy=-14, back=True),
            ]

    arms = _apply_indra_arm_swings(arms, arm_swings)
    arms = _guard_indra_face_clearance(arms, view=view, facing=fd)
    return arms, body_defaults


def _indra_arc_path(cx, cy, r_in, r_out, a0_deg, a1_deg, steps=10):
    """Tapered crescent motion-arc path in warm crayon style."""
    pts_o, pts_i = [], []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        taper = math.sin(t * math.pi)
        ro = r_in + (r_out - r_in) * (0.22 + 0.78 * taper)
        ri = r_in + (r_out - r_in) * (0.14 * (1.0 - taper))
        pts_o.append((cx + ro * math.cos(ang), cy + ro * math.sin(ang)))
        pts_i.append((cx + ri * math.cos(ang), cy + ri * math.sin(ang)))
    pts = pts_o + pts_i[::-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def _indra_lightning_bolt(x0, y0, x1, y1, jag=20.0, segs=4):
    """Build a crisp jagged polyline from (x0,y0) to (x1,y1) for warm celestial thunderbolt arcs."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(x0, y0)]
    for k in range(1, segs):
        t = k / segs
        sgn = 1.0 if k % 2 == 1 else -1.0
        amp = jag * math.sin(t * math.pi)
        pts.append((x0 + dx * t + nx * sgn * amp, y0 + dy * t + ny * sgn * amp))
    pts.append((x1, y1))
    return " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)


def _render_indra_weapon_fx(F, arms, combo="all_weapons_barrage", phase=0.5):
    """Render warm-crayon crackling Vajra thunderbolts, Ankusha hook sweep, Nila Padma lotus radiance, and warrior guard rings."""
    vw = getattr(F, "view", "front")
    fd = getattr(F, "facing", 1)
    cname = str(combo or "all_weapons_barrage").strip().lower().replace("-", "_").replace(" ", "_")
    sw = getattr(F, "sw", 148)
    db = (getattr(F, "build", 1.1) - 1.0) * 1.0
    intense = cname in ("raudra_final_strike", "raudra", "final_strike")

    back_fx = []
    front_fx = []

    # Subtle combo-level storm-gold kinetic arc behind Indra (never occludes face or crown)
    if intense:
        for r_in, r_out, a0, a1, col, op in (
            (340, 405, -168, -14, "#4a88c2", 0.44),
            (356, 412, -155, -26, "#f4c84a", 0.56),
            (318, 350, -142, -38, "#fff4cc", 0.62),
        ):
            back_fx.append(f'<path d="{_indra_arc_path(540, 1000, r_in, r_out, a0, a1, 14)}" fill="{col}" opacity="{op:.2f}" stroke="none"/>')
    else:
        for r_in, r_out, a0, a1, col, op in (
            (344, 384, -166, -110, "#4a88c2", 0.40),
            (344, 384, -70, -14, "#f4c84a", 0.48),
        ):
            back_fx.append(f'<path d="{_indra_arc_path(540, 1005, r_in, r_out, a0, a1, 12)}" fill="{col}" opacity="{op:.2f}" stroke="none"/>')

    for a in arms:
        _, _, W = _indra_arm_joints_view(a, view=vw, facing=fd, sw=sw, db=db)
        tip, L = _indra_weapon_tip(W, a)
        wx, wy = W
        tx, ty = tip
        dx, dy = tx - wx, ty - wy
        ang_deg = math.degrees(math.atan2(dy, dx))
        ux, uy = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        is_back = a.back or (vw in ("side", "three_quarter") and a.sd == fd)
        bucket = back_fx if is_back else front_fx

        if a.hold == "vajra":
            # Crackling Vajra thunderbolt thrust: warm celestial-gold & sky-cerulean forked lightning + radiant burst
            r_glow = 84 if intense else 64
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_glow}" fill="#ffe68a" opacity=".40" stroke="none"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_glow * 0.58:.1f}" fill="#fff4cc" opacity=".68" stroke="none"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_glow + 16}" fill="none" stroke="#4a88c2" stroke-width="6.5" stroke-dasharray="26 16" opacity=".68"/>')
            # Multi-forked crackling thunderbolts radiating outward from Vajra tip
            fork_specs = (
                (0, 210 if intense else 155, 24, 15, 6.5),
                (-32, 165 if intense else 120, 20, 12, 5.0),
                (32, 165 if intense else 120, 20, 12, 5.0),
                (-68, 124 if intense else 92, 16, 9, 4.0),
                (68, 124 if intense else 92, 16, 9, 4.0),
            )
            for da, blen, jag, sw_out, sw_in in fork_specs:
                fa = math.radians(ang_deg + da)
                bx1 = tx + blen * math.cos(fa)
                by1 = ty + blen * math.sin(fa)
                pts = _indra_lightning_bolt(tx, ty, bx1, by1, jag=jag, segs=4)
                bucket.append(f'<polyline points="{pts}" fill="none" stroke="#4a88c2" stroke-width="{sw_out + 4}" stroke-linejoin="round" stroke-linecap="round" opacity=".68"/>')
                bucket.append(f'<polyline points="{pts}" fill="none" stroke="#f4c84a" stroke-width="{sw_out}" stroke-linejoin="round" stroke-linecap="round" opacity=".92"/>')
                bucket.append(f'<polyline points="{pts}" fill="none" stroke="#fff4cc" stroke-width="{sw_in}" stroke-linejoin="round" stroke-linecap="round"/>')
            # Thrusting motion crescent behind Vajra
            d_v = _indra_arc_path(wx, wy, L * 0.68, L * 1.12, ang_deg - 40, ang_deg + 36, 10)
            bucket.append(f'<path d="{d_v}" fill="#f4c84a" opacity=".52" stroke="none"/>')

        elif a.hold == "ankusha":
            # Ankusha hook sweep: bold warm-gold & burnt-amber kinetic hook-sweep crescent
            d1 = _indra_arc_path(wx, wy, L * 0.64, L * 1.16, ang_deg - 58, ang_deg + 28, 12)
            d2 = _indra_arc_path(wx, wy, L * 0.82, L * 1.08, ang_deg - 42, ang_deg + 16, 10)
            bucket.append(f'<path d="{d1}" fill="#d46a38" opacity=".58" stroke="none"/>')
            bucket.append(f'<path d="{d2}" fill="#ffe68a" opacity=".82" stroke="none"/>')
            # Crisp glint star at the Ankusha iron hook
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="18" fill="#fff4cc" opacity=".72" stroke="none"/>')
            bucket.append(f'<path d="M{tx - 24:.1f} {ty:.1f} H{tx + 24:.1f} M{tx:.1f} {ty - 24:.1f} V{ty + 24:.1f}" stroke="#f4c84a" stroke-width="5" stroke-linecap="round" opacity=".88"/>')

        elif a.hold == "nila_padma":
            # Nila Padma lotus radiance: celestial cerulean-gold concentric lotus halo ripples & petals
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="62" fill="#cfe8fa" opacity=".46" stroke="none"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="82" fill="none" stroke="#4a88c2" stroke-width="6.5" stroke-dasharray="22 14" opacity=".72"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="102" fill="none" stroke="#f4c84a" stroke-width="4.5" stroke-dasharray="16 18" opacity=".62"/>')
            for k in range(6):
                pa = math.radians(k * 60 + 15)
                px = tx + 68 * math.cos(pa)
                py = ty + 68 * math.sin(pa)
                bucket.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="9" ry="5" transform="rotate({k * 60 + 15} {px:.1f} {py:.1f})" fill="#7ab0dc" opacity=".76" stroke="none"/>')

        else:
            # Warrior guard (open back-right palm): radiant golden abhaya/warrior guard energy rings
            gx, gy = wx + ux * 14, wy + uy * 14
            bucket.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="58" fill="#ffe68a" opacity=".46" stroke="none"/>')
            bucket.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="76" fill="none" stroke="#e8a21e" stroke-width="8.5" stroke-dasharray="28 14" opacity=".88"/>')
            bucket.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="98" fill="none" stroke="#f4c84a" stroke-width="5.5" stroke-dasharray="20 16" opacity=".72"/>')
            bucket.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="36" fill="none" stroke="#fff4cc" stroke-width="4" opacity=".82"/>')

    if back_fx:
        F.add("back", '<g stroke="none">' + "".join(back_fx) + "</g>")
    if front_fx:
        F.add("arms", '<g stroke="none">' + "".join(front_fx) + "</g>")



# ---------------------------------------------------------------- universal canon pose hook (v14.0, Lane 09)
_POSE_GESTURES_HOOK = {
    "rest": (10, 6), "hang_out": (24, 14), "offer": (30, 95), "show": (30, 30),
    "raise": (62, 165), "abhaya": (62, 165), "varada": (34, 40),
    "strike_fwd": (88, 134), "strike_up": (120, 170), "wide": (96, 150),
    "overhead": (140, 176), "guard": (50, 120), "sweep_down": (70, 40),
    "hip": (34, -30), "namaste": (26, -34), "bless_high": (78, 172),
    "point": (68, 86), "bow_arms": (18, -22), "meditate": (18, -14),
    "shield_up": (58, 138), "crouch_arms": (28, 36), "leap_arms": (118, 162),
    "bow_hold": (88, 94), "bow_draw": (58, -42), "bow_release": (108, 148),
    "trishula_ready": (54, 134), "trishula_high": (128, 174),
    "shock_up": (98, 154), "heart_hand": (22, -26),
}

_VISEME_MAP_HOOK = {
    "ah": ("ah", 0.74, 1.02),
    "oh": ("oh", 0.58, 0.78),
    "o": ("oh", 0.58, 0.78),
    "ee": ("ee", 0.42, 1.16),
    "mm": ("smile", 0.00, 0.92),
    "closed": ("smile", 0.00, 0.92),
    "rest": ("smile", 0.00, 0.92),
    "grit": ("ee", 0.32, 1.08),
    "smile": ("smile", 0.00, 1.00),
    "roar": ("roar", 0.92, 1.12),
    "shout": ("roar", 0.92, 1.12),
    "gasp": ("gasp", 0.68, 0.88),
    "open": ("ah", 0.65, 1.00),
    "frown": ("frown", 0.12, 0.94),
}

_FIGURE_POSE_KEYS_HOOK = {
    "legs", "tilt", "head_tilt", "head_nod_dy", "blink", "lid", "brow_dy",
    "eye_pop", "gaze", "mouth", "mouth_open", "mouth_width",
    "hair_sway", "cloth_sway", "jewel_sway", "pallu_sway", "neck_sway",
    "braid_sway", "pose", "stance", "arm_overrides", "leg_overrides",
}


def _norm_weapon_token_hook(tok):
    s = str(tok or "").strip().lower()
    for suf in ("_d", "_bare"):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[:-len(suf)]
    return s


def _clone_arm_hook(a, **upd):
    from crayon_human import Arm as _Arm
    return _Arm(
        side=upd.get("side", ("L" if getattr(a, "sd", -1) < 0 else "R")),
        upper=upd.get("upper", a.upper),
        fore=upd.get("fore", a.fore),
        ul=upd.get("ul", a.ul),
        fl=upd.get("fl", a.fl),
        hand=upd.get("hand", a.hand),
        hold=upd.get("hold", a.hold) if "hold" in upd else a.hold,
        hold_angle=upd.get("hold_angle", a.hold_angle),
        dy=upd.get("dy", a.dy),
        hold_dy=upd.get("hold_dy", a.hold_dy),
        hold_dx=upd.get("hold_dx", a.hold_dx),
        back=upd.get("back", a.back),
    )


def _apply_arm_entry_hook(base_arm, val):
    from crayon_human import Arm as _Arm
    if isinstance(val, _Arm):
        if val.hold is None and base_arm.hold is not None:
            return _clone_arm_hook(
                val, hold=base_arm.hold, hold_angle=base_arm.hold_angle,
                hold_dy=base_arm.hold_dy, hold_dx=base_arm.hold_dx,
            )
        return val
    if isinstance(val, str):
        u, f = _POSE_GESTURES_HOOK.get(val, (base_arm.upper, base_arm.fore))
        return _clone_arm_hook(base_arm, upper=u, fore=f)
    if isinstance(val, (tuple, list)) and len(val) >= 2:
        return _clone_arm_hook(base_arm, upper=float(val[0]), fore=float(val[1]))
    if isinstance(val, dict):
        upd = {}
        for k in ("side", "upper", "fore", "ul", "fl", "hand", "hold", "hold_angle", "dy", "hold_dy", "hold_dx", "back"):
            if k in val:
                upd[k] = val[k]
        return _clone_arm_hook(base_arm, **upd)
    return base_arm


def _hide_weapons_on_arms_hook(arms, hide_hand_weapon):
    if hide_hand_weapon is None or hide_hand_weapon is False:
        return arms
    out = [_clone_arm_hook(a) for a in arms]
    if hide_hand_weapon is True:
        return [
            _clone_arm_hook(a, hold=None, hand=("open" if a.hold is not None and a.hand == "fist" else a.hand))
            for a in out
        ]
    tokens = list(hide_hand_weapon) if isinstance(hide_hand_weapon, (list, tuple, set)) else [hide_hand_weapon]
    for tok in tokens:
        if isinstance(tok, bool):
            continue
        if isinstance(tok, int):
            if 0 <= tok < len(out):
                a = out[tok]
                out[tok] = _clone_arm_hook(a, hold=None, hand=("open" if a.hold is not None and a.hand == "fist" else a.hand))
        elif isinstance(tok, str):
            t_up = tok.strip().upper()
            if t_up in ("L", "R"):
                for i, a in enumerate(out):
                    if ("L" if getattr(a, "sd", -1) < 0 else "R") == t_up and a.hold is not None:
                        out[i] = _clone_arm_hook(a, hold=None, hand=("open" if a.hand == "fist" else a.hand))
            else:
                t_norm = _norm_weapon_token_hook(tok)
                for i, a in enumerate(out):
                    if a.hold is not None and (str(a.hold).lower() == tok.strip().lower() or _norm_weapon_token_hook(a.hold) == t_norm):
                        out[i] = _clone_arm_hook(a, hold=None, hand=("open" if a.hand == "fist" else a.hand))
    return out


def _apply_universal_pose_hook(arms, em, kw, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None):
    """Apply universal pose_dict, hide_hand_weapon, blink, and viseme overrides.

    Delegates to `canon_pose_hook` when present (Lane 01), with a complete built-in
    fallback so all canon builders work identically before and after Lane 01 merges.
    """
    kw = dict(kw)
    arms_out = [_clone_arm_hook(a) for a in arms] if arms else []
    em_out = em

    # Optional delegation to canon_pose_hook (Lane 01) when available
    try:
        import canon_pose_hook as _cph
        import inspect as _insp
        for _fn_name in ("apply_pose_hook", "apply_canon_pose", "resolve_canon_pose", "apply_pose_dict", "canon_pose_kwargs"):
            _fn = getattr(_cph, _fn_name, None)
            if callable(_fn):
                _sig = _insp.signature(_fn)
                _pool = dict(
                    arms=arms_out, default_arms=arms_out, em=em_out, expression=em_out,
                    kw=kw, kwargs=kw, pose_dict=pose_dict, pose=pose_dict,
                    hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
                )
                _call_kw = {k: v for k, v in _pool.items() if k in _sig.parameters}
                _res = _fn(**_call_kw)
                if isinstance(_res, dict):
                    if "arms" in _res and isinstance(_res["arms"], (list, tuple)):
                        arms_out = list(_res["arms"])
                    if "expression" in _res and _res["expression"]:
                        em_out = _res["expression"]
                    for _k, _v in _res.items():
                        if _k in _FIGURE_POSE_KEYS_HOOK and _v is not None:
                            kw[_k] = _v
                elif isinstance(_res, tuple) and len(_res) == 3:
                    _r_arms, _r_em, _r_kw = _res
                    if isinstance(_r_arms, (list, tuple)):
                        arms_out = list(_r_arms)
                    if _r_em:
                        em_out = _r_em
                    if isinstance(_r_kw, dict):
                        kw.update({k: v for k, v in _r_kw.items() if k in _FIGURE_POSE_KEYS_HOOK and v is not None})
                break
    except Exception:
        pass

    # Built-in fallback & normalization (guarantees consistent behavior even before Lane 01 merges)
    if isinstance(pose_dict, dict):
        kw.setdefault("pose_dict", pose_dict)
        p_arms = pose_dict.get("arms")
        if isinstance(p_arms, dict):
            for k, val in p_arms.items():
                if isinstance(k, int) or (isinstance(k, str) and k.isdigit()):
                    idx = int(k)
                    if 0 <= idx < len(arms_out):
                        arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)
                elif isinstance(k, str) and k.upper() in ("L", "R"):
                    side_k = k.upper()
                    for idx, a in enumerate(arms_out):
                        if ("L" if getattr(a, "sd", -1) < 0 else "R") == side_k:
                            arms_out[idx] = _apply_arm_entry_hook(a, val)
                            break
        elif isinstance(p_arms, (list, tuple)):
            for idx, val in enumerate(p_arms):
                if idx < len(arms_out):
                    arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)

        if "lean" in pose_dict and pose_dict["lean"] is not None and "tilt" not in pose_dict:
            kw.setdefault("tilt", float(pose_dict["lean"]))
        if ("gaze_dx" in pose_dict or "gaze_dy" in pose_dict) and "gaze" not in pose_dict:
            kw.setdefault("gaze", (float(pose_dict.get("gaze_dx", 0.0)), float(pose_dict.get("gaze_dy", 0.0))))
        for fk in _FIGURE_POSE_KEYS_HOOK:
            if fk in pose_dict and pose_dict[fk] is not None:
                kw[fk] = pose_dict[fk]
        if pose_dict.get("expression"):
            em_out = pose_dict["expression"]
        elif pose_dict.get("em"):
            em_out = pose_dict["em"]
        if hide_hand_weapon is None and "hide_hand_weapon" in pose_dict:
            hide_hand_weapon = pose_dict["hide_hand_weapon"]
        if blink is None and "blink" in pose_dict:
            blink = pose_dict["blink"]
        if viseme is None and "viseme" in pose_dict:
            viseme = pose_dict["viseme"]

    if blink is not None:
        bval = 1.0 if blink is True else (0.0 if blink is False else max(0.0, min(1.0, float(blink))))
        kw["blink"] = bval
        if bval > 0.02:
            kw["lid"] = max(float(kw.get("lid") or 0.0), min(0.95, bval * 0.92))

    if viseme is not None:
        if isinstance(viseme, dict):
            vname = str(viseme.get("viseme") or viseme.get("mouth") or viseme.get("shape") or "ah").strip().lower()
            m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
            kw["mouth"] = viseme.get("mouth", m_shape)
            kw["mouth_open"] = float(viseme.get("mouth_open", m_open))
            kw["mouth_width"] = float(viseme.get("mouth_width", m_width))
        else:
            vname = str(viseme).strip().lower()
            m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
            kw["mouth"] = m_shape
            kw["mouth_open"] = m_open
            kw["mouth_width"] = m_width

    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        arms_out = _hide_weapons_on_arms_hook(arms_out, hide_hand_weapon)

    return arms_out, em_out, kw


def indra(uid="ind", em="calm", view="front", facing=None, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Indra (King of the Devas) with full front_pose_engine kinematics, 4-arm all-weapon combat,
    duplicate-kwarg-safe overrides, and calibrated 3/4 & side-view crown, handlebar moustache, royal uttariya sash, and 4-arm staging.

    Supports:
      - combat_combo: all-weapon 4-arm combat presets ('all_weapons_barrage', 'raudra_final_strike', 'divine_whirlwind_slash', 'defensive_mandala_ward')
      - combat_phase: float in [0, 1] for combat cycle interpolation (default 0.5)
      - arm_swings: optional per-arm swing overrides (dict by arm index or weapon name, or list)
      - front_pose: any of the 8 front_pose_engine stances (e.g. 'forward_lunge_strike', 'overhead_cleave_ready')
      - front_pose_phase: float in [0, 1] for pose interpolation (default 0.5)
      - **front_pose_engine.front_pose_params(...): seamlessly merges arms/legs/tilt/expression onto Indra's 4-arm rig
      - view='front'|'three_quarter'|'side', facing=1|-1
    """
    view, facing = ch.parse_view_and_facing(view, facing)
    import myth_shakti as sh
    S = md.SPECS["indra"]
    gd, gl = S.get("trim", GOLD), "#fff3c0"

    # 1. Merge optional front_pose_engine stance params (caller kwargs in `o` take priority)
    merged = {}
    if front_pose is not None:
        import front_pose_engine as fpe
        merged.update(fpe.front_pose_params(front_pose, phase=front_pose_phase))
    merged.update(o)

    # Resolve view & facing cleanly (avoiding duplicate kwarg errors if present in merged)
    vw_raw = merged.pop("view", view)
    _vn = str(vw_raw).lower().replace("-", "_").replace("/", "_")
    if _vn in ("3_4", "34", "three_quarter", "threequarter"):
        vw = "three_quarter"
    elif _vn in ("side", "profile"):
        vw = "side"
    else:
        vw = "front"
    fd = 1 if merged.pop("facing", facing) >= 0 else -1

    merged.pop("halo", None)
    merged.pop("aura", None)
    pose_val = merged.pop("pose", "stand")
    override_arms = merged.pop("arms", None)
    expr_override = merged.pop("expression", None)

    # Resolve arms: apply front_pose_engine / custom arm overrides onto Indra's 4 sacred arms
    if override_arms is not None:
        arms_final = _merge_indra_arms(override_arms, S, view=vw, facing=fd, pose_name=front_pose)
    else:
        arms_final = _indra_default_arms(S, view=vw, facing=fd)

    # Apply all-weapon 4-arm combat choreography when combat_combo or arm_swings is specified
    _combat_active = (combat_combo is not None) or (arm_swings is not None)
    _delegated_fx = None
    if _combat_active:
        _del = _delegate_indra_multi_arm(arms_final, combat_combo, combat_phase, arm_swings, view=vw, facing=fd)
        if _del is not None:
            arms_final, _c_body, _delegated_fx = _del
            arms_final = _guard_indra_face_clearance(arms_final, view=vw, facing=fd)
        else:
            arms_final, _c_body = _indra_all_weapon_combat(
                S, combo=combat_combo, phase=combat_phase, arm_swings=arm_swings, view=vw, facing=fd,
            )
        for _bk, _bv in _c_body.items():
            if _bk == "expression":
                if expr_override is None and em == "calm":
                    expr_override = _bv
            else:
                merged.setdefault(_bk, _bv)

    # Expression precedence: explicit non-calm `em` > `expression` from front_pose/combat/o > `em`
    if em != "calm":
        expr_final = em
    elif expr_override is not None:
        expr_final = expr_override
    else:
        expr_final = em

    # Universal canon pose hook (pose_dict, hide_hand_weapon, blink, viseme)
    if pose_dict is not None or hide_hand_weapon is not None or blink is not None or viseme is not None:
        arms_final, expr_final, merged = _apply_universal_pose_hook(
            arms_final, expr_final, merged,
            pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        )
        pose_val = merged.pop("pose", pose_val)

    # Pop any Figure kwargs that Indra's spec defines as defaults so caller overrides never cause TypeError
    skin_val = merged.pop("skin", sh.mkskin(S["skin"]))
    hair_val = merged.pop("hair", S.get("hairstyle", "short"))
    hair_col = merged.pop("hair_color", S.get("hair", "#2b2220"))
    beard_default = None if vw == "side" else S.get("beard")
    beard_val = merged.pop("beard", beard_default)
    face_val = merged.pop("face", S.get("face", "square"))
    nose_val = merged.pop("nose_style", S.get("nose", "classic"))
    eye_val = merged.pop("eye_style", S.get("eyes", "almond"))
    build_val = merged.pop("build", S.get("build", 1.1))
    hw_default = "kirita" if vw == "front" else None
    hw_val = merged.pop("headwear", hw_default)
    hw_col = merged.pop("headwear_color", S.get("crown"))
    lower_val = merged.pop("lower", "dhoti")
    lower_col = merged.pop("lower_color", S["dhoti"])
    trim_val = merged.pop("trim", gd)
    upper_val = merged.pop("upper", "bare")
    jew_val = merged.pop("jewelry", ("earrings", "armlets", "bangles", "necklace"))
    pat_val = merged.pop("pattern", S.get("pattern"))

    F = ch.Figure(
        uid, gender="male", pose=pose_val, skin=skin_val, hair=hair_val, hair_color=hair_col,
        beard=beard_val, face=face_val, nose_style=nose_val, eye_style=eye_val, build=build_val,
        headwear=hw_val, headwear_color=hw_col, lower=lower_val, lower_color=lower_col, trim=trim_val,
        upper=upper_val, jewelry=jew_val, expression=expr_final, pattern=pat_val,
        arms=arms_final, view=vw, facing=fd, **merged,
    )

    # Cloth, dhoti style, crown/moustache polish, Sahasraksha eyes, tilak, and lightning aura
    if vw == "side":
        _indra_side_cloth_and_eyes(F, S, gd, gl)
        if F.pose != "seat":
            md._dstyle(F, S, gd, gl)
        if hw_val is None:
            _indra_kirita_side_tq(F, S)
        if beard_val is None:
            _indra_side_moustache(F, S)
    elif vw == "three_quarter":
        _indra_tq_cloth_and_eyes(F, S, gd, gl)
        if F.pose != "seat":
            md._dstyle(F, S, gd, gl)
        if hw_val is None:
            _indra_kirita_side_tq(F, S)
    else:
        if F.legs is not None:
            _indra_front_combat_cloth(F, S, gd, gl)
        else:
            md._cloth(F, S, gd, gl)
            if F.pose != "seat":
                md._dstyle(F, S, gd, gl)
        for fn in S.get("extras", ()):
            fn(F)

    if S.get("tilak"):
        F.add("face", md._tilak(S["tilak"], 718, view=F.view, facing=F.facing))
    if bool(halo if aura is None else aura):
        sh.aura(F, *S["aura"])
    if _combat_active:
        if _delegated_fx:
            F.add("back", _delegated_fx)
        else:
            _render_indra_weapon_fx(F, arms_final, combo=combat_combo, phase=combat_phase)
    return F

def court(out, thrones=False, view="front", facing=1):
    """thrones=True seats the attending devas (Agni, Vayu, Yama, Varuna) on small golden thrones (myth_thrones) instead of the floor. Optional view/facing pass-through for Indra."""
    w, h = 1600, 900
    from myth_deva import deva
    import myth_shakti as sh
    fy = int(h * .72)
    bg = sudharma_bg(w, h)
    TS, TY = .86, fy + 150                      # throne scale / floor; seat top is local y=-170 -> world TY-170*TS
    seat_y = TY - 170 * TS + 5                   # figure base sits 5 px into the cushion
    ind = deva("indra", pose="seat", view=view, facing=facing); ind.place(800, seat_y - 735 * .34, .34)
    shachi = sh.shakti("aindri", pose="seat"); shachi.place(1190, 718 - 98 * .86 + 4 - 735 * .26 + 0, .26)
    stool = Set(stool_body(), 1190, 718, .86)
    pairs = []
    spots = (("yama", 180, 775, .15), ("vayu", 468, 770, .15), ("agni", 335, 846, .18), ("varuna", 1335, 846, .18)) if thrones else (("agni", 400, 850, .22), ("vayu", 540, 800, .2), ("varuna", 1330, 850, .22), ("yama", 255, 800, .2))
    for n, x, base, sc in sorted(spots, key=lambda t: t[2]):
        if thrones:
            import myth_thrones as mt
            pairs += mt.seated_on_throne(n, x, base + 34, sc)      # back-to-front: each throne then its god, so near thrones cover far ones
        else:
            d = deva(n, pose="seat"); d.place(x, base - 735 * sc, sc); pairs.append(d)
    items = [Set(kalpavriksha(), 150, fy + 120, .6), Set(kalpavriksha(), 1450, fy + 120, .6), Set(indrasana(), 800, TY, TS), stool] + pairs + [ind, shachi, Set(indrasana(front=True), 800, TY, TS)]
    svg = scene(items, bg=bg, w=w, h=h)
    open(os.path.join(out, "indra_court.svg"), "w").write(svg)
    return svg

def stool_body():
    """Shachi's footed gilded stool: lotus-petal foot, waisted gold column with gem studs, red tasselled cushion. Seat top centre at local y=-98."""
    return (ell(0, 6, 108, 15, "#6b3f14", .22)
            + part("M-96 0 L-84 -22 L84 -22 L96 0 Z", "#b8862a", (-96, -22, 96, 0), shade=.28)
            + part("M-70 -22 Q-56 -44 -30 -48 L30 -48 Q56 -44 70 -22 Z", "#d9a83a", (-70, -48, 70, -22), shade=.25)
            + "".join(f'<path d="M{-66 + i * 22} -22 Q{-70 + i * 22} -34 {-55 + i * 22} -40 Q{-40 + i * 22} -34 {-44 + i * 22} -22 Z" fill="{"#e9b9bc" if i % 2 else "#f2d2cf"}" stroke-width="3.5"/>' for i in range(7))
            + part("M-92 -48 H92 L84 -66 H-84 Z", "#e8b838", (-92, -66, 92, -48), shade=.25)
            + "".join(_gem_dot(gx, -57, 4.2, ["#c0392b", "#2f8f6a", "#4a6fa8"][k % 3], 2) for k, gx in enumerate((-56, -28, 0, 28, 56)))
            + part("M-86 -66 Q-92 -98 -60 -94 Q0 -86 60 -94 Q92 -98 86 -66 Q0 -54 -86 -66 Z", "#c8453a", (-92, -98, 92, -54), shade=.2)
            + f'<path d="M-84 -62 Q0 -50 84 -62" fill="none" stroke="{GOLD}" stroke-width="6"/>'
            + "".join(f'<path d="M{x} {-58 + 4 * (1 - (x / 70) ** 2):.0f} v10" stroke="{GOLD}" stroke-width="3"/><circle cx="{x}" cy="{-47 + 4 * (1 - (x / 70) ** 2):.0f}" r="4" fill="{GOLD}" stroke-width="2"/>' for x in (-60, -30, 0, 30, 60)))

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); court(sys.argv[1], thrones=len(sys.argv) > 2 and sys.argv[2] == "thrones")
