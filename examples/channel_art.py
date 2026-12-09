"""Channel art (generic mythology, no story): 800x800 profile pictures and a 2560x1440 banner.
python3 channel_art.py <outdir>"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from crayon_human import scene, Figure, Arm
import myth_gods as E, myth_beings as B, myth_ep2 as X
from myth_beings import P, L, gem, sheet, INK, GL, GD
from myth_gods import mix
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
DEFS = E.PAPER_DEFS + B.DEFS

def glow(cx, cy, r, col="#ffd27a", op=.8, uid="g"):
    return (f'<defs><radialGradient id="{uid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{uid})"/>')

def petal(cx, cy, ang, ln, wd, fill, sw=5):
    a = math.radians(ang); ux, uy = math.sin(a), -math.cos(a); px, py = -uy, ux
    tip = (cx + ux * ln, cy + uy * ln)
    c1 = (cx + ux * ln * .5 + px * wd, cy + uy * ln * .5 + py * wd); c2 = (cx + ux * ln * .5 - px * wd, cy + uy * ln * .5 - py * wd)
    d = f"M{cx:.0f} {cy:.0f} Q{c1[0]:.0f} {c1[1]:.0f} {tip[0]:.0f} {tip[1]:.0f} Q{c2[0]:.0f} {c2[1]:.0f} {cx:.0f} {cy:.0f} Z"
    vein = f'<path d="M{cx + ux * ln * .15:.0f} {cy + uy * ln * .15:.0f} L{cx + ux * ln * .8:.0f} {cy + uy * ln * .8:.0f}" stroke="{mix(fill, "#ffffff", .45)}" stroke-width="4" opacity=".7"/>'
    return P(d, fill, sw) + vein

def lotus(cx, cy, s=1.0):
    """layered lotus seen from slightly above: back row darkest, front row lightest, gold seed pod; cut-paper sheets"""
    k = lambda v: v * s
    back = "".join(petal(cx, cy, a, k(190), k(52), "#b65a6e") for a in (-75, -45, -15, 15, 45, 75))
    mid = "".join(petal(cx, cy + k(6), a, k(170), k(50), "#d98a92") for a in (-60, -30, 0, 30, 60))
    front = "".join(petal(cx, cy + k(14), a, k(140), k(48), "#f0b8b0") for a in (-95, -62, 62, 95))
    leaf = (P(f"M{cx - k(330):.0f} {cy + k(40):.0f} Q{cx:.0f} {cy + k(120):.0f} {cx + k(330):.0f} {cy + k(40):.0f} Q{cx:.0f} {cy + k(170):.0f} {cx - k(330):.0f} {cy + k(40):.0f} Z", "#5f8a5a", 6)
            + L(f"M{cx - k(300):.0f} {cy + k(56):.0f} Q{cx:.0f} {cy + k(118):.0f} {cx + k(300):.0f} {cy + k(56):.0f}", "#8fb57a", 5, .8))
    return sheet(leaf) + sheet(back) + sheet(mid) + sheet(front)

def flame(cx, base, h, t=0.0, uid="fl"):
    sw = 6 * math.sin(t * 7)
    lay = [(1.0, "#e8501c"), (.78, "#f59a2a"), (.55, "#ffd34d"), (.3, "#fff6d0")]
    o = glow(cx, base - h * .45, h * 1.6, "#ffcf6a", .7, uid)
    for f, c in lay:
        hh = h * f; ww = h * .32 * f
        o += f'<path d="M{cx - ww:.0f} {base:.0f} Q{cx - ww * 1.1:.0f} {base - hh * .5:.0f} {cx + sw * f:.0f} {base - hh:.0f} Q{cx + ww * 1.1:.0f} {base - hh * .5:.0f} {cx + ww:.0f} {base:.0f} Q{cx:.0f} {base + ww * .5:.0f} {cx - ww:.0f} {base:.0f} Z" fill="{c}" stroke="{INK if f == 1.0 else "none"}" stroke-width="4"/>'
    return o

def diya(cx, cy, s=1.0, t=0.0, uid="dy"):
    """clay oil lamp: terracotta bowl with a pinched spout, painted band, oil, wick and a layered flame"""
    k = lambda v: v * s
    bowl = P(f"M{cx - k(120):.0f} {cy:.0f} Q{cx - k(110):.0f} {cy + k(80):.0f} {cx:.0f} {cy + k(84):.0f} Q{cx + k(110):.0f} {cy + k(80):.0f} {cx + k(150):.0f} {cy - k(14):.0f} L{cx + k(118):.0f} {cy:.0f} Z", "#b8643a", 7)
    shade = f'<path d="M{cx - k(20):.0f} {cy + k(80):.0f} Q{cx + k(90):.0f} {cy + k(70):.0f} {cx + k(120):.0f} {cy + k(4):.0f} L{cx + k(150):.0f} {cy - k(14):.0f} Q{cx + k(110):.0f} {cy + k(80):.0f} {cx:.0f} {cy + k(84):.0f} Z" fill="#7a3a22" opacity=".55"/>'
    band = L(f"M{cx - k(108):.0f} {cy + k(30):.0f} Q{cx:.0f} {cy + k(50):.0f} {cx + k(116):.0f} {cy + k(22):.0f}", "#f2c14e", k(7)) + "".join(
        f'<circle cx="{cx + k(x):.0f}" cy="{cy + k(36 + 8 * (1 - (x / 110) ** 2)):.0f}" r="{k(6):.0f}" fill="#fff1b8" stroke="{INK}" stroke-width="2"/>' for x in (-80, -40, 0, 40, 80))
    rim = P(f"M{cx - k(120):.0f} {cy:.0f} Q{cx:.0f} {cy - k(30):.0f} {cx + k(150):.0f} {cy - k(14):.0f} Q{cx:.0f} {cy + k(26):.0f} {cx - k(120):.0f} {cy:.0f} Z", "#3a2418", 6)
    oil = f'<path d="M{cx - k(100):.0f} {cy:.0f} Q{cx:.0f} {cy - k(18):.0f} {cx + k(120):.0f} {cy - k(10):.0f} Q{cx:.0f} {cy + k(14):.0f} {cx - k(100):.0f} {cy:.0f} Z" fill="#d9a43a" opacity=".85"/>'
    hi = L(f"M{cx - k(96):.0f} {cy + k(12):.0f} Q{cx - k(86):.0f} {cy + k(50):.0f} {cx - k(46):.0f} {cy + k(66):.0f}", "#fff", k(7), .3)
    wick = L(f"M{cx + k(112):.0f} {cy - k(10):.0f} L{cx + k(128):.0f} {cy - k(30):.0f}", "#3a2418", k(6))
    shadow = f'<ellipse cx="{cx + k(14):.0f}" cy="{cy + k(92):.0f}" rx="{k(130):.0f}" ry="{k(14):.0f}" fill="#1a1030" opacity=".35"/>'
    return shadow + sheet(bowl + shade + band + rim + oil + hi + wick) + flame(cx + k(130), cy - k(28), k(120), t, uid)

def border_ring(cx, cy, r, uid="br", col="#7a2e2e", gold="#e2b040"):
    """Pattachitra-style round frame: maroon band with gold petal scallops and dots"""
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="{r * .14 + 8:.0f}"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{r * .14:.0f}"/>'
    n = 36
    for i in range(n):
        a = 2 * math.pi * i / n; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * .035:.0f}" ry="{r * .055:.0f}" fill="{gold}" stroke="{INK}" stroke-width="2" transform="rotate({math.degrees(a) + 90:.0f} {x:.0f} {y:.0f})"/>'
        a2 = a + math.pi / n; x2, y2 = cx + math.cos(a2) * r, cy + math.sin(a2) * r
        o += f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="{r * .012 + 2:.0f}" fill="#fff1b8"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="{r - r * .07 - 4:.0f}" fill="none" stroke="{gold}" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="{r + r * .07 + 4:.0f}" fill="none" stroke="{gold}" stroke-width="5"/>'
    return f'<g filter="url(#crayon)">{o}</g>'

def disc_bg(cx, cy, r, inner, uid):
    return f'<clipPath id="{uid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#{uid})">{inner}</g>'

def stars(W, H, n, seed=3, y1=None):
    g = random.Random(seed); y1 = y1 or H
    return "".join(f'<circle cx="{g.uniform(0, W):.0f}" cy="{g.uniform(0, y1):.0f}" r="{g.uniform(1.2, 3.2):.1f}" fill="#fff6d8" opacity="{g.uniform(.4, .9):.2f}"/>' for _ in range(n))

S = 800; C = 400; R = 330
outside = f'<rect width="{S}" height="{S}" fill="#2b2350"/>'
# ---------- P1: diya on a lotus in a night sky
inner = E.cosmos(S + 200, S + 200, 7, .45) + glow(C, 360, 300, "#ffcf6a", .45, "p1g") + lotus(C, 470, 1.05) + diya(C - 10, 400, .95, 0.4, "p1d")
open(f"{out}/profile_diya_lotus.svg", "w").write(scene([], bg=outside + DEFS + disc_bg(C, C, R, f'<g transform="translate(-100 -100)">{E.cosmos(S + 200, S + 200, 7, .45)}</g>' + glow(C, 360, 300, "#ffcf6a", .45, "p1g") + lotus(C, 520, 1.25) + diya(C - 70, 455, .95, 0.4, "p1d"), "c1") + border_ring(C, C, R + 26), w=S, h=S))

# ---------- P2: temple spire at dusk with a sun disc
sky = (f'<defs><linearGradient id="p2s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a4a7e"/><stop offset=".6" stop-color="#d98a5a"/><stop offset="1" stop-color="#f2c98a"/></linearGradient></defs>'
       f'<rect width="{S}" height="{S}" fill="url(#p2s)"/>' + stars(S, S, 40, 5, 260) + glow(C, 330, 260, "#fff1c0", .7, "p2g") + f'<circle cx="{C}" cy="330" r="120" fill="#fbe3a8" stroke="{INK}" stroke-width="5" opacity=".95"/>')
hills = X._ridge(S, 600, 60, "#a56a48", 3, .9) + X._ridge(S, 640, 40, "#7a4a34", 8)
temple = sheet(X.shikhara(C, 600, 230, 330, "#e2c48e", "#8a6a3a", "nagara")) + X.finial_flag(C, 252, "#e8501c", .3)
side = sheet(X.shikhara(C - 175, 640, 110, 150, "#d4b07a", "#7a5a30", "nagara")) + sheet(X.shikhara(C + 175, 640, 110, 150, "#d4b07a", "#7a5a30", "nagara"))
base = sheet(P(f"M{C - 150} 600 H{C + 150} V700 H{C - 150} Z", "#d8b880", 7) + P(f"M{C - 40} 700 V640 Q{C} 600 {C + 40} 640 V700 Z", "#3a2418", 6)) + flame(C, 690, 40, 0.2, "p2f")
steps = sheet("".join(P(f"M{C - 190 - 25 * i} {700 + 22 * i} H{C + 190 + 25 * i} V{722 + 22 * i} H{C - 190 - 25 * i} Z", mix("#d8b880", "#7a5a30", .15 * i), 5) for i in range(4)))
open(f"{out}/profile_temple_dusk.svg", "w").write(scene([], bg=outside + DEFS + disc_bg(C, C, R, sky + hills + side + temple + base + steps, "c2") + border_ring(C, C, R + 26), w=S, h=S))

# ---------- P3: the storyteller sage (original, generic): bust, lamp glow behind, palm-leaf manuscript
sage = Figure("ps", gender="male", pose="stand", skin="tan", hair="topknot", hair_color="#e8e4dc", beard="sage", build=1.0, upper="bare", lower="dhoti", lower_color="#c9b27c",
              trim="#8a6a2a", jewelry=("tilak", "beads"), expression="neutral", gaze=(0, 0), arms=[Arm("L", 14, -105, hand="namaste"), Arm("R", 14, -105, hand="namaste")])
sage.place(C, 285, .5)
skyp = f'<g transform="translate(-100 -100)">{E.cosmos(S + 200, S + 200, 4, .7)}</g>' + glow(C, 300, 330, "#ffcf6a", .55, "p3g")
desk = sheet(P(f"M{C - 290} 575 H{C + 290} L{C + 270} 820 H{C - 270} Z", "#8a5530", 7) + P(f"M{C - 300} 560 H{C + 300} V590 H{C - 300} Z", "#a86a3a", 6)
              + "".join(L(f"M{C - 250 + 100 * i} 620 Q{C - 200 + 100 * i} 650 {C - 250 + 100 * i} 700", "#e2b040", 5, .8) for i in range(6)))
leaves = sheet("".join(P(f"M{C - 210 + 6 * i} {528 + 8 * i} H{C + 210 + 6 * i} L{C + 216 + 6 * i} {548 + 8 * i} H{C - 204 + 6 * i} Z", mix("#e9cf8f", "#a8823e", .12 * i), 5) for i in range(3))
               + L(f"M{C - 180} 540 H{C + 190}", "#6a4a2a", 3, .8) + L(f"M{C - 180} 548 H{C + 130}", "#6a4a2a", 3, .6)
               + f'<circle cx="{C - 110}" cy="544" r="8" fill="#7a2e2e" stroke="{INK}" stroke-width="3"/><circle cx="{C + 110}" cy="544" r="8" fill="#7a2e2e" stroke="{INK}" stroke-width="3"/>')
leaves = desk + leaves
class Raw:
    def __init__(s, x): s.x = x
    def svg(s): return s.x
open(f"{out}/profile_storyteller.svg", "w").write(scene([Raw(disc_bg(C, C, R, skyp + sage.svg() + leaves + diya(C + 205, 515, .42, .5, "p3d"), "c3"))], bg=outside + DEFS, fg=border_ring(C, C, R + 26), w=S, h=S))

# ---------- Banner 2560x1440 (safe area for all devices: 1546x423 centred = x 507..2053, y 508..931)
BW, BH = 2560, 1440
sky = (f'<defs><linearGradient id="bs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e1a40"/><stop offset=".42" stop-color="#4a3c72"/>'
       f'<stop offset=".62" stop-color="#c47a5a"/><stop offset=".7" stop-color="#f0c08a"/><stop offset="1" stop-color="#f2d4a0"/></linearGradient></defs>'
       f'<rect width="{BW}" height="{BH}" fill="url(#bs)"/>' + stars(BW, BH, 260, 9, 700))
far = X._ridge(BW, 820, 120, "#8a6a8a", 21, .55) + X._ridge(BW, 860, 90, "#7a5470", 13, .7)
g = random.Random(4); temples = ""
spots = [(260, 240, 300, "nagara"), (560, 170, 250, "bhumija"), (760, 140, 200, "nagara"), (1800, 140, 200, "nagara"), (2000, 170, 250, "bhumija"), (2300, 240, 300, "nagara")]
for x, w, h, kd in spots:
    col = mix("#e2c48e", "#c49a6a", g.uniform(0, .4))
    temples += sheet(X.shikhara(x, 900, w, h, col, "#7a5a30", kd, rows=7) + P(f"M{x - w * .7:.0f} 900 H{x + w * .7:.0f} V960 H{x - w * .7:.0f} Z", mix(col, "#7a5a30", .2), 6))
    temples += X.finial_flag(x, 900 - h - (30 if kd == "nagara" else 18), "#e8501c", g.uniform(0, 3))
river = (f'<rect y="960" width="{BW}" height="200" fill="#4a5a86"/>' + "".join(
    f'<path d="M{g.uniform(0, BW):.0f} {g.uniform(975, 1150):.0f} h{g.uniform(30, 90):.0f}" stroke="#f2c98a" stroke-width="3" opacity=".5"/>' for _ in range(90)))
ghat = "".join(P(f"M0 {1140 + 40 * i} H{BW} V{1152 + 40 * i} H0 Z", mix("#e0bc84", "#7a5a30", .1 * i), 5) + P(f"M0 {1152 + 40 * i} H{BW} V{1180 + 40 * i} H0 Z", mix("#a07a48", "#4a3420", .1 * i), 5) for i in range(8))
lamps = "".join(diya(x, 878, .28, i * .7, f"bd{i}") for i, x in enumerate([540, 640, 860, 960, 1600, 1700, 1920, 2020]))
lamps += "".join(diya(x, 1125, .34, i * .5, f"bg{i}") for i, x in enumerate(range(120, 2560, 220)))
med_r = 168
medal = (glow(1280, 712, 420, "#ffcf6a", .5, "bm") + disc_bg(1280, 712, med_r, f'<g transform="translate(880 320)">{E.cosmos(800, 800, 7, .45)}</g>' + lotus(1280, 775, .58) + diya(1245, 735, .5, .3, "bmd"), "bmc")
         + border_ring(1280, 712, med_r + 14))
garl = "".join(L(f"M{1280 + sgn * 230} 640 Q{1280 + sgn * 420} {760} {1280 + sgn * 620} 640", "#e8902a", 16) + "".join(
    f'<circle cx="{1280 + sgn * (230 + 390 * u):.0f}" cy="{640 + 240 * u * (1 - u) * 2 * .5 + 0:.0f}" r="9" fill="#ffd34d" stroke="{INK}" stroke-width="2"/>' for u in [i / 12 for i in range(13)]) for sgn in (-1, 1))
banner = sky + far + temples + river + ghat + lamps + DEFS + garl + medal
open(f"{out}/banner.svg", "w").write(scene([], bg=banner, w=BW, h=BH))
print("written")
